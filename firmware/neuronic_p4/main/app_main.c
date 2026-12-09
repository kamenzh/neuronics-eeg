/* Neuronic ESP32-P4 bench firmware: A0.7 ADS1299-6 stack (1-3 modules) and A0.5.
 *
 * Task layout (firmware/A0_7_FIRMWARE.md):
 * - stack_task (high priority, pinned) owns the portable stack core. It runs every command
 *   that touches the bus and, while running, reads one frame per DRDY, checks it, and
 *   pushes it to the frame ring. Nothing else touches SPI or the J11 GPIOs.
 * - frame_tx is the only task that writes to UART or TCP. It sends queued control packets
 *   (log lines, HELLO, STATS, MVDD, REGDUMP, command replies) and batches frames from the
 *   ring into protocol v3 DATA packets. stack_task only enqueues, never waits on a lock or
 *   a socket, and drops (and counts) telemetry when the control queue is full.
 * - uart_cmd / tcp_server parse command lines and hand them to stack_task.
 *
 * BENCH ONLY: electrodes stay off people on this unqualified assembly. Bias and lead-off
 * stay off; no command can enable them. */

#include "ads1299.h"
#include "neuronic_core.h"
#include "neuronic_stack.h"

#include "driver/uart.h"
#include "esp_attr.h"
#include "esp_check.h"
#include "esp_event.h"
#include "esp_log.h"
#include "esp_netif.h"
#include "esp_random.h"
#include "esp_system.h"
#include "esp_timer.h"
#include "esp_wifi.h"
#include "freertos/FreeRTOS.h"
#include "freertos/event_groups.h"
#include "freertos/queue.h"
#include "freertos/ringbuf.h"
#include "freertos/semphr.h"
#include "freertos/task.h"
#include "lwip/inet.h"
#include "lwip/sockets.h"
#include "nvs_flash.h"

#include <errno.h>
#include <stdarg.h>
#include <stdatomic.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define APP_TAG "neuronic"
#define BENCH_NOTICE "NEURONIC BENCH ONLY - NO BODY CONNECTION; electrodes stay off people"
#define UART_PORT UART_NUM_0
#define UART_BAUD 921600
#define UART_RX_BUFFER 1024
#define UART_TX_BUFFER 4096
#define UART_LINE_MAX 96
#define COMMAND_QUEUE_LENGTH 2
#define RESPONSE_MAX 96
#define TX_FLUSH_MS 10
/* Never 0 ticks: vTaskDelay(0) only yields to equal priority and starves IDLE. */
#define TX_IDLE_TICKS (pdMS_TO_TICKS(1) > 0 ? pdMS_TO_TICKS(1) : 1)
#define TX_DRAIN_TIMEOUT_MS 5000
#define STATS_INTERVAL_US 1000000
#define LOG_TEXT_MAX 256
#define CONTROL_BUFFER_BYTES 16384 /* queued control packets: type byte + payload each */
#define REPLY_ENQUEUE_MS 1000      /* command tasks may wait for queue space; stack_task never */
#define TCP_PORT 5299
#define WIFI_CONNECTED_BIT BIT0

/* GPIOs the P4 module or the board already uses (unchanged from milestone 1). */
#define PIN_REJECTED(pin) \
    ((pin) == 6 || (pin) == 7 || (pin) == 8 || \
     ((pin) >= 14 && (pin) <= 19) || \
     ((pin) >= 24 && (pin) <= 27) || \
     ((pin) >= 34 && (pin) <= 48) || (pin) == 53 || (pin) == 54)

_Static_assert(!PIN_REJECTED(CONFIG_NEURONIC_GPIO_SCLK), "SCLK GPIO is reserved");
_Static_assert(!PIN_REJECTED(CONFIG_NEURONIC_GPIO_MOSI), "MOSI GPIO is reserved");
_Static_assert(!PIN_REJECTED(CONFIG_NEURONIC_GPIO_MISO), "MISO GPIO is reserved");
_Static_assert(!PIN_REJECTED(CONFIG_NEURONIC_GPIO_CS1_N), "CS1_N GPIO is reserved");
_Static_assert(!PIN_REJECTED(CONFIG_NEURONIC_GPIO_CS2_N), "CS2_N GPIO is reserved");
_Static_assert(!PIN_REJECTED(CONFIG_NEURONIC_GPIO_CS3_N), "CS3_N GPIO is reserved");
_Static_assert(!PIN_REJECTED(CONFIG_NEURONIC_GPIO_DRDY_N), "DRDY_N GPIO is reserved");
_Static_assert(!PIN_REJECTED(CONFIG_NEURONIC_GPIO_RESET_N), "RESET_N GPIO is reserved");
_Static_assert(!PIN_REJECTED(CONFIG_NEURONIC_GPIO_START), "START GPIO is reserved");
_Static_assert(!PIN_REJECTED(CONFIG_NEURONIC_GPIO_PWDN_N), "PWDN_N GPIO is reserved");
_Static_assert(!PIN_REJECTED(CONFIG_NEURONIC_GPIO_IF_EN), "IF_EN GPIO is reserved");

/* Distinct pins: the sum of the bits equals their OR only if no two pins coincide. */
#define PIN_BIT(pin) (1ULL << (pin))
#define J11_PINS(op) \
    (PIN_BIT(CONFIG_NEURONIC_GPIO_SCLK) op PIN_BIT(CONFIG_NEURONIC_GPIO_MOSI) op \
     PIN_BIT(CONFIG_NEURONIC_GPIO_MISO) op PIN_BIT(CONFIG_NEURONIC_GPIO_CS1_N) op \
     PIN_BIT(CONFIG_NEURONIC_GPIO_CS2_N) op PIN_BIT(CONFIG_NEURONIC_GPIO_CS3_N) op \
     PIN_BIT(CONFIG_NEURONIC_GPIO_DRDY_N) op PIN_BIT(CONFIG_NEURONIC_GPIO_RESET_N) op \
     PIN_BIT(CONFIG_NEURONIC_GPIO_START) op PIN_BIT(CONFIG_NEURONIC_GPIO_PWDN_N) op \
     PIN_BIT(CONFIG_NEURONIC_GPIO_IF_EN))
_Static_assert(J11_PINS(+) == J11_PINS(|), "J11 GPIO assignments must be distinct");
_Static_assert(CONFIG_NEURONIC_SCLK_HZ <= CONFIG_NEURONIC_SCLK_MAX_HZ, "initial SCLK above the cap");

typedef struct {
    neuronic_command_t command;
    char *response; /* NULL: no reply line (HELLO on a new TCP connection) */
    size_t response_size;
} command_request_t;

static neuronic_hal_t s_hal;
static neuronic_stack_t s_stack; /* owned by stack_task after boot */
static neuronic_ring_t s_frames;
static QueueHandle_t s_command_queue;
static SemaphoreHandle_t s_command_done;
static SemaphoreHandle_t s_command_mutex;
static SemaphoreHandle_t s_transmit_drained;
static RingbufHandle_t s_control; /* control packets for frame_tx: type byte + payload */
static _Atomic bool s_running;
static _Atomic bool s_tx_drain_requested;
static _Atomic uint32_t s_frames_sent;
static _Atomic uint32_t s_tx_errors;
static int64_t s_boot_time_us;
#if CONFIG_NEURONIC_WIFI_TCP
static EventGroupHandle_t s_wifi_events;
static SemaphoreHandle_t s_tcp_mutex; /* frame_tx and tcp_server only, never stack_task */
static int s_tcp_client = -1;         /* guarded by s_tcp_mutex */
#endif
static uint8_t s_tx_packet[NEURONIC_PACKET_MAX_SIZE]; /* frame_tx only */

/* Queue one control packet for frame_tx. stack_task and the log hook pass wait 0: a full
 * queue drops the packet and counts it in tx_errors instead of stalling sampling. */
static bool enqueue_packet(uint8_t type, const uint8_t *payload, uint16_t payload_len, TickType_t wait)
{
    if (s_control == NULL || payload_len > NEURONIC_PACKET_MAX_PAYLOAD) {
        return false;
    }
    /* Reserve the item in the ring and fill it in place: no copy on the caller's stack, so
     * the log hook stays safe on small system-task stacks. */
    void *item = NULL;
    if (xRingbufferSendAcquire(s_control, &item, 1u + (size_t)payload_len, wait) != pdTRUE || item == NULL) {
        atomic_fetch_add(&s_tx_errors, 1u);
        return false;
    }
    uint8_t *bytes = item;
    bytes[0] = type;
    if (payload_len != 0u) {
        memcpy(bytes + 1, payload, payload_len);
    }
    return xRingbufferSendComplete(s_control, item) == pdTRUE;
}

#if CONFIG_NEURONIC_WIFI_TCP
static bool tcp_send_packet(int socket, const uint8_t *packet, size_t length)
{
    size_t sent = 0u;
    while (sent < length) {
        const int result = send(socket, packet + sent, length - sent, 0);
        if (result <= 0) {
            return false;
        }
        sent += (size_t)result;
    }
    return true;
}
#endif

/* frame_tx only. Returns whether UART took the whole packet. A TCP send failure (including
 * the 50 ms send timeout of a stalled client) counts a tx_error and disconnects that client
 * instead of stalling every later packet. */
static bool transmit_packet(uint8_t type, const uint8_t *payload, uint16_t payload_len)
{
    const size_t packet_len =
        neuronic_packet_encode(type, payload, payload_len, s_tx_packet, sizeof(s_tx_packet));
    if (packet_len == 0u) {
        return false;
    }
    const bool uart_ok = uart_write_bytes(UART_PORT, s_tx_packet, packet_len) == (int)packet_len;
#if CONFIG_NEURONIC_WIFI_TCP
    if (xSemaphoreTake(s_tcp_mutex, portMAX_DELAY) == pdTRUE) {
        if (s_tcp_client >= 0 && !tcp_send_packet(s_tcp_client, s_tx_packet, packet_len)) {
            (void)shutdown(s_tcp_client, SHUT_RDWR); /* tcp_server sees recv() end and closes */
            s_tcp_client = -1;
            atomic_fetch_add(&s_tx_errors, 1u);
        }
        xSemaphoreGive(s_tcp_mutex);
    }
#endif
    return uart_ok;
}

static void reply_text(const char *text)
{
    const size_t length = strlen(text);
    if (length <= NEURONIC_PACKET_MAX_PAYLOAD) {
        (void)enqueue_packet(NEURONIC_TYPE_TEXT, (const uint8_t *)text, (uint16_t)length,
                             pdMS_TO_TICKS(REPLY_ENQUEUE_MS));
    }
}

static int packet_log_vprintf(const char *format, va_list args)
{
    if (xPortInIsrContext()) {
        return 0; /* log lines from an interrupt are not forwarded */
    }
    char text[LOG_TEXT_MAX]; /* longer log lines are truncated */
    const int written = vsnprintf(text, sizeof(text), format, args);
    if (written <= 0) {
        return written;
    }
    const size_t length = (size_t)written < sizeof(text) ? (size_t)written : sizeof(text) - 1u;
    (void)enqueue_packet(NEURONIC_TYPE_TEXT, (const uint8_t *)text, (uint16_t)length, 0);
    return written;
}

/* Stack core messages become ESP-IDF log lines ("I (t) neuronic: ..."), so the recorder
 * never mistakes them for a command reply. */
static void stack_log(const char *text)
{
    ESP_LOGI(APP_TAG, "%s", text);
}

/* stack_task may wait for control-queue space only while it is not sampling. */
static TickType_t control_wait(void)
{
    return s_stack.state == NEURONIC_STACK_RUNNING ? 0 : pdMS_TO_TICKS(REPLY_ENQUEUE_MS);
}

static void on_mvdd(void *user, const neuronic_mvdd_report_t *report)
{
    (void)user;
    uint8_t payload[NEURONIC_V3_MVDD_MAX_PAYLOAD];
    const size_t length = neuronic_v3_mvdd_encode(report, payload);
    if (length != 0u) {
        (void)enqueue_packet(NEURONIC_TYPE_MVDD, payload, (uint16_t)length, control_wait());
    }
}

static const char *state_name(neuronic_stack_state_t state)
{
    switch (state) {
    case NEURONIC_STACK_READY:
        return "READY";
    case NEURONIC_STACK_RUNNING:
        return "RUNNING";
    case NEURONIC_STACK_FAULTED:
        return "FAULTED";
    default:
        return "OFF";
    }
}

/* HELLO (protocol v3, firmware/PROTOCOL.md). Called only before the tasks start or from
 * stack_task, so it reads a consistent stack state. */
static void send_hello(void)
{
    static char json[NEURONIC_PACKET_MAX_PAYLOAD];
    const neuronic_stack_t *s = &s_stack;
    const bool known = s->variant != NEURONIC_VARIANT_NONE;
    char slots[160] = "";
    size_t used = 0u;
    for (uint8_t slot = 1; slot <= NEURONIC_MAX_SLOTS && known; ++slot) {
        if ((s->slot_bitmap & (1u << (slot - 1u))) == 0u) {
            continue;
        }
        const uint8_t id = s->slot[slot - 1u].id;
        const int n = snprintf(slots + used,
                               sizeof(slots) - used,
                               "%s{\"slot\":%u,\"id\":\"0x%02X\",\"rev_id\":%u}",
                               used ? "," : "",
                               (unsigned)slot,
                               (unsigned)id,
                               (unsigned)(id >> 5));
        if (n < 0 || (size_t)n >= sizeof(slots) - used) {
            break;
        }
        used += (size_t)n;
    }
    const int length = snprintf(
        json,
        sizeof(json),
        "{\"protocol\":3,\"fw_version\":\"%s\",\"git_sha\":\"%s\",\"idf_version\":\"%s\","
        "\"board\":\"ESP32-P4-WIFI6-DB\",\"state\":\"%s\",\"variant\":%s%s%s,"
        "\"modules\":%u,\"slot_bitmap\":%u,\"slots\":[%s],"
        "\"pins\":{\"sclk\":%d,\"mosi\":%d,\"miso\":%d,\"cs1_n\":%d,\"cs2_n\":%d,\"cs3_n\":%d,"
        "\"drdy_n\":%d,\"reset_n\":%d,\"start\":%d,\"pwdn_n\":%d,\"if_en\":%d},"
        "\"sclk_hz\":%lu,\"sclk_max_hz\":%lu,\"rate_sps\":%u,"
        "\"vcap1_wait_ms\":%lu,\"ref_settle_ms\":%lu,\"startup_rule\":\"c-prime\","
        "\"bench_internal_clock\":%s,\"bias\":\"off\",\"lead_off\":\"off\","
        "\"bench_only\":true,\"notice\":\"%s\","
        "\"before_wake\":\"close SW1 (battery) before WAKE\"}",
        CONFIG_NEURONIC_FW_VERSION,
        CONFIG_NEURONIC_GIT_SHA,
        esp_get_idf_version(),
        state_name(s->state),
        known ? "\"" : "",
        known ? neuronic_variant_name(s->variant) : "null",
        known ? "\"" : "",
        known ? (unsigned)neuronic_slot_count(s->slot_bitmap) : 0u,
        known ? (unsigned)s->slot_bitmap : 0u,
        slots,
        CONFIG_NEURONIC_GPIO_SCLK,
        CONFIG_NEURONIC_GPIO_MOSI,
        CONFIG_NEURONIC_GPIO_MISO,
        CONFIG_NEURONIC_GPIO_CS1_N,
        CONFIG_NEURONIC_GPIO_CS2_N,
        CONFIG_NEURONIC_GPIO_CS3_N,
        CONFIG_NEURONIC_GPIO_DRDY_N,
        CONFIG_NEURONIC_GPIO_RESET_N,
        CONFIG_NEURONIC_GPIO_START,
        CONFIG_NEURONIC_GPIO_PWDN_N,
        CONFIG_NEURONIC_GPIO_IF_EN,
        (unsigned long)s->cfg.sclk_hz,
        (unsigned long)s->cfg.sclk_max_hz,
        (unsigned)s->cfg.rate_sps,
        (unsigned long)s->cfg.vcap1_wait_ms,
        (unsigned long)s->cfg.ref_settle_ms,
        s->cfg.bench_internal_clock ? "true" : "false",
        BENCH_NOTICE);
    if (length > 0 && (size_t)length < sizeof(json)) {
        (void)enqueue_packet(NEURONIC_TYPE_HELLO, (const uint8_t *)json, (uint16_t)length, control_wait());
    }
}

/* STATS v3: the core's counters plus the transport's. stack_task only. drdy_isr_count is
 * the core's count of acquisition edges (MVDD-check edges excluded, firmware/PROTOCOL.md). */
static void send_stats(void)
{
    neuronic_stats_v3_t stats = s_stack.stats;
    stats.base.session_id = s_stack.session_id;
    stats.base.uptime_us = (uint64_t)(esp_timer_get_time() - s_boot_time_us);
    stats.base.frames_sent = atomic_load(&s_frames_sent);
    stats.base.tx_errors = atomic_load(&s_tx_errors);
    stats.base.queue_depth = neuronic_ring_depth(&s_frames);
    stats.base.queue_capacity = NEURONIC_RING_CAPACITY;
    stats.base.battery_mv = -1;
    stats.variant = (uint8_t)s_stack.variant;
    stats.slot_bitmap = s_stack.slot_bitmap;
    uint8_t payload[NEURONIC_V3_STATS_PAYLOAD_SIZE];
    neuronic_v3_stats_encode(&stats, payload);
    (void)enqueue_packet(NEURONIC_TYPE_STATS, payload, sizeof(payload), control_wait());
}

static neuronic_result_t send_regdumps(void)
{
    for (uint8_t slot = 1; slot <= NEURONIC_MAX_SLOTS; ++slot) {
        if ((s_stack.slot_bitmap & (1u << (slot - 1u))) == 0u) {
            continue;
        }
        uint8_t registers[NEURONIC_REGISTER_COUNT];
        const neuronic_result_t r = neuronic_stack_regdump(&s_stack, slot, registers);
        if (r != NEURONIC_OK) {
            return r;
        }
        uint8_t payload[NEURONIC_V3_REGDUMP_PAYLOAD_SIZE];
        neuronic_v3_regdump_encode(s_stack.session_id, s_stack.stats.epoch, slot, registers, payload);
        (void)enqueue_packet(NEURONIC_TYPE_REGDUMP, payload, sizeof(payload), control_wait());
    }
    return NEURONIC_OK;
}

static const char *error_word(neuronic_result_t r)
{
    switch (r) {
    case NEURONIC_ERR_STATE:
        return "BUSY";
    case NEURONIC_ERR_ARG:
        return "RANGE";
    default:
        return neuronic_result_name(r);
    }
}

/* "OK <CMD>" or "ERR <CMD> <reason>"; the reason words are listed in firmware/PROTOCOL.md. */
static void result_reply(char *response, size_t size, const char *name, neuronic_result_t r)
{
    if (r == NEURONIC_OK) {
        (void)snprintf(response, size, "OK %s", name);
    } else {
        (void)snprintf(response, size, "ERR %s %s", name, error_word(r));
    }
}

/* Wait until frame_tx has sent every frame of the stopped session. */
static bool drain_transmit(void)
{
    (void)xSemaphoreTake(s_transmit_drained, 0);
    atomic_store(&s_tx_drain_requested, true);
    const bool drained = xSemaphoreTake(s_transmit_drained, pdMS_TO_TICKS(TX_DRAIN_TIMEOUT_MS)) == pdTRUE;
    atomic_store(&s_tx_drain_requested, false);
    return drained;
}

static neuronic_result_t stop_session(void)
{
    const neuronic_result_t r = neuronic_stack_stop(&s_stack, &s_frames);
    atomic_store(&s_running, false);
    if (!drain_transmit()) {
        ESP_LOGW(APP_TAG, "frame queue not drained within %d ms", TX_DRAIN_TIMEOUT_MS);
    }
    send_stats();
    return r;
}

static uint32_t new_session_id(uint32_t previous)
{
    uint32_t id;
    do {
        id = esp_random();
    } while (id == 0u || id == previous);
    return id;
}

static void handle_command(const command_request_t *request)
{
    char scratch[RESPONSE_MAX];
    char *response = request->response != NULL ? request->response : scratch;
    const size_t size = request->response != NULL ? request->response_size : sizeof(scratch);
    const neuronic_command_t *command = &request->command;
    neuronic_result_t r = NEURONIC_OK;

    switch (command->kind) {
    case NEURONIC_CMD_HELLO:
        send_hello();
        (void)snprintf(response, size, "OK HELLO");
        break;
    case NEURONIC_CMD_WAKE:
        if (s_stack.state == NEURONIC_STACK_READY || s_stack.state == NEURONIC_STACK_RUNNING) {
            (void)snprintf(response, size, "ERR WAKE BUSY");
            break;
        }
        /* Rule (c'): about 2 x VCAP1 wait + reference settle + MVDD (several seconds). */
        r = neuronic_stack_wake(&s_stack);
        if (r == NEURONIC_OK) {
            r = send_regdumps();
        }
        if (r == NEURONIC_OK) {
            (void)snprintf(response,
                           size,
                           "OK WAKE %s N=%u SLOTS=0x%02X",
                           neuronic_variant_name(s_stack.variant),
                           (unsigned)neuronic_slot_count(s_stack.slot_bitmap),
                           (unsigned)s_stack.slot_bitmap);
        } else {
            (void)snprintf(response, size, "ERR WAKE %s", error_word(r));
        }
        break;
    case NEURONIC_CMD_MODE:
        result_reply(response, size, "MODE", neuronic_stack_apply_mode(&s_stack, command->mode));
        break;
    case NEURONIC_CMD_RATE:
        result_reply(response, size, "RATE", neuronic_stack_set_rate(&s_stack, command->rate_sps));
        break;
    case NEURONIC_CMD_SCLK:
        result_reply(response, size, "SCLK", neuronic_stack_set_sclk(&s_stack, command->sclk_hz));
        break;
    case NEURONIC_CMD_START: {
        if (s_stack.state != NEURONIC_STACK_READY) {
            (void)snprintf(response, size, "ERR START BUSY");
            break;
        }
        r = neuronic_stack_start_check(&s_stack);
        if (r == NEURONIC_OK) {
            /* A START that passes its preconditions begins a new session ID even if its
             * MVDD check then fails, so reset the transport counters here, before the MVDD
             * packet is queued. A refused START keeps the previous session's STATS. The ring
             * was drained when the previous session ended; forget an overflow from it. */
            atomic_store(&s_frames_sent, 0u);
            atomic_store(&s_tx_errors, 0u);
            neuronic_ring_clear_recovery(&s_frames);
            r = neuronic_stack_start(&s_stack, new_session_id(s_stack.session_id));
        }
        if (r == NEURONIC_OK) {
            atomic_store(&s_running, true);
            (void)snprintf(response, size, "OK START");
        } else {
            (void)snprintf(response, size, "ERR START %s", error_word(r));
        }
        break;
    }
    case NEURONIC_CMD_STOP:
        if (s_stack.state != NEURONIC_STACK_RUNNING) {
            (void)snprintf(response, size, "ERR STOP BUSY");
            break;
        }
        result_reply(response, size, "STOP", stop_session());
        break;
    case NEURONIC_CMD_SLEEP:
        if (s_stack.state == NEURONIC_STACK_RUNNING) {
            (void)stop_session();
        }
        neuronic_stack_sleep(&s_stack); /* IF_EN low, every J11 output in its boot state */
        (void)snprintf(response, size, "OK SLEEP");
        break;
    case NEURONIC_CMD_REGDUMP:
        /* RREG is invalid in RDATAC mode and would collide with frame reads. */
        if (s_stack.state != NEURONIC_STACK_READY) {
            (void)snprintf(response, size, "ERR REGDUMP BUSY");
            break;
        }
        result_reply(response, size, "REGDUMP", send_regdumps());
        break;
    case NEURONIC_CMD_STATS:
        send_stats();
        (void)snprintf(response, size, "OK STATS");
        break;
    default:
        (void)snprintf(response, size, "ERR");
        break;
    }
    if (request->response != NULL) {
        xSemaphoreGive(s_command_done);
    }
}

static void stack_task(void *argument)
{
    (void)argument;
    command_request_t request;
    int64_t next_stats_us = 0;
    for (;;) {
        if (s_stack.state != NEURONIC_STACK_RUNNING) {
            if (xQueueReceive(s_command_queue, &request, portMAX_DELAY) == pdTRUE) {
                handle_command(&request);
            }
            continue;
        }
        /* Commands are taken between frames; a step waits at most 1.5 sample periods. */
        if (xQueueReceive(s_command_queue, &request, 0) == pdTRUE) {
            handle_command(&request);
            continue;
        }
        const neuronic_step_t step = neuronic_stack_step(&s_stack, &s_frames);
        if (step == NEURONIC_STEP_FAILED) {
            atomic_store(&s_running, false);
            ESP_LOGE(APP_TAG, "stack lost during acquisition; IF_EN low until the next WAKE");
            /* Every frame of the session goes out before the FAULTED STATS. */
            if (!drain_transmit()) {
                ESP_LOGW(APP_TAG, "frame queue not drained within %d ms", TX_DRAIN_TIMEOUT_MS);
            }
            send_stats();
            continue;
        }
        const int64_t now = esp_timer_get_time();
        if (now >= next_stats_us) {
            send_stats();
            next_stats_us = now + STATS_INTERVAL_US;
        }
    }
}

static bool same_packet(const neuronic_frame_t *a, const neuronic_frame_t *b)
{
    return a->session_id == b->session_id && a->epoch == b->epoch && a->variant == b->variant &&
           a->slot_bitmap == b->slot_bitmap && a->device_bytes == b->device_bytes;
}

/* frames_sent counts frames UART accepted; a TCP failure is a separate tx_error. */
static void send_data_batch(const neuronic_frame_t *frames, uint8_t count)
{
    static uint8_t payload[NEURONIC_PACKET_MAX_PAYLOAD]; /* frame_tx only */
    const size_t length = neuronic_v3_data_encode(frames, count, payload, sizeof(payload));
    if (length == 0u || !transmit_packet(NEURONIC_TYPE_DATA, payload, (uint16_t)length)) {
        atomic_fetch_add(&s_tx_errors, 1u);
        return;
    }
    atomic_fetch_add(&s_frames_sent, count);
}

/* frame_tx only: send at most one queued control packet. */
static bool transmit_control(void)
{
    size_t size = 0u;
    uint8_t *item = xRingbufferReceive(s_control, &size, 0);
    if (item == NULL) {
        return false;
    }
    if (size < 1u || size > 1u + NEURONIC_PACKET_MAX_PAYLOAD ||
        !transmit_packet(item[0], item + 1, (uint16_t)(size - 1u))) {
        atomic_fetch_add(&s_tx_errors, 1u);
    }
    vRingbufferReturnItem(s_control, item);
    return true;
}

static void transmit_task(void *argument)
{
    (void)argument;
    static neuronic_frame_t batch[32]; /* >= the 29-frame N = 1 limit */
    uint8_t count = 0u;
    uint8_t limit = 1u;
    TickType_t last_send = xTaskGetTickCount();
    for (;;) {
        /* Control packets and frames alternate, so neither can starve the other. */
        const bool sent_control = transmit_control();
        neuronic_frame_t frame;
        if (neuronic_ring_pop(&s_frames, &frame)) {
            /* One DATA packet never mixes sessions, epochs or layouts. */
            if (count != 0u && !same_packet(&frame, &batch[0])) {
                send_data_batch(batch, count);
                count = 0u;
                last_send = xTaskGetTickCount();
            }
            if (count == 0u) {
                limit = neuronic_v3_data_max_frames(frame.slot_bitmap, frame.device_bytes);
                limit = limit == 0u || limit > 32u ? 1u : limit;
            }
            batch[count++] = frame;
            if (count >= limit) {
                send_data_batch(batch, count);
                count = 0u;
                last_send = xTaskGetTickCount();
            }
            continue;
        }
        if (count != 0u && (!atomic_load(&s_running) ||
                            (xTaskGetTickCount() - last_send) >= pdMS_TO_TICKS(TX_FLUSH_MS))) {
            send_data_batch(batch, count);
            count = 0u;
            last_send = xTaskGetTickCount();
        }
        if (!atomic_load(&s_running) && atomic_load(&s_tx_drain_requested) && count == 0u &&
            neuronic_ring_depth(&s_frames) == 0u) {
            xSemaphoreGive(s_transmit_drained);
        }
        if (!sent_control) {
            vTaskDelay(TX_IDLE_TICKS);
        }
    }
}

static void submit_command(const neuronic_command_t *command, bool reply)
{
    char response[RESPONSE_MAX];
    command_request_t request = {
        .command = *command,
        .response = reply ? response : NULL,
        .response_size = sizeof(response)
    };
    if (xSemaphoreTake(s_command_mutex, portMAX_DELAY) != pdTRUE) {
        return;
    }
    if (xQueueSend(s_command_queue, &request, portMAX_DELAY) == pdTRUE && reply) {
        (void)xSemaphoreTake(s_command_done, portMAX_DELAY);
        reply_text(response);
    }
    xSemaphoreGive(s_command_mutex);
}

static void process_command_line(const char *line)
{
    neuronic_command_t command;
    if (!neuronic_parse_command(line, &command)) {
        reply_text("ERR");
        return;
    }
    submit_command(&command, true);
}

static void feed_command_byte(char *line, size_t *length, uint8_t byte)
{
    if (byte == '\n') {
        line[*length] = '\0';
        process_command_line(line);
        *length = 0u;
        return;
    }
    if (byte == '\r') {
        return;
    }
    if (*length + 1u >= UART_LINE_MAX) {
        *length = 0u;
        reply_text("ERR");
        return;
    }
    line[(*length)++] = (char)byte;
}

static void uart_command_task(void *argument)
{
    (void)argument;
    char line[UART_LINE_MAX];
    size_t length = 0u;
    uint8_t byte;
    for (;;) {
        const int received = uart_read_bytes(UART_PORT, &byte, 1u, pdMS_TO_TICKS(100));
        if (received == 1) {
            feed_command_byte(line, &length, byte);
        }
    }
}

#if CONFIG_NEURONIC_WIFI_TCP
static void wifi_event_handler(void *argument, esp_event_base_t event_base, int32_t event_id, void *event_data)
{
    (void)argument;
    (void)event_data;
    if (event_base == WIFI_EVENT && event_id == WIFI_EVENT_STA_DISCONNECTED) {
        xEventGroupClearBits(s_wifi_events, WIFI_CONNECTED_BIT);
        (void)esp_wifi_connect();
    } else if (event_base == IP_EVENT && event_id == IP_EVENT_STA_GOT_IP) {
        xEventGroupSetBits(s_wifi_events, WIFI_CONNECTED_BIT);
    }
}

static bool wifi_connect(void)
{
    if (CONFIG_NEURONIC_WIFI_SSID[0] == '\0') {
        ESP_LOGE(APP_TAG, "Wi-Fi SSID is empty");
        return false;
    }
    esp_err_t error = nvs_flash_init();
    if (error == ESP_ERR_NVS_NO_FREE_PAGES || error == ESP_ERR_NVS_NEW_VERSION_FOUND) {
        if (nvs_flash_erase() != ESP_OK) {
            ESP_LOGE(APP_TAG, "NVS erase failed");
            return false;
        }
        error = nvs_flash_init();
    }
    if (error != ESP_OK) {
        return false;
    }
    if (esp_netif_init() != ESP_OK || esp_event_loop_create_default() != ESP_OK) {
        ESP_LOGE(APP_TAG, "network stack initialization failed");
        return false;
    }
    esp_netif_create_default_wifi_sta();
    s_wifi_events = xEventGroupCreate();
    if (s_wifi_events == NULL) {
        return false;
    }
    if (esp_event_handler_register(WIFI_EVENT, ESP_EVENT_ANY_ID, wifi_event_handler, NULL) != ESP_OK ||
        esp_event_handler_register(IP_EVENT, IP_EVENT_STA_GOT_IP, wifi_event_handler, NULL) != ESP_OK) {
        ESP_LOGE(APP_TAG, "network event registration failed");
        return false;
    }
    wifi_init_config_t wifi_config = WIFI_INIT_CONFIG_DEFAULT();
    if (esp_wifi_init(&wifi_config) != ESP_OK) {
        ESP_LOGE(APP_TAG, "Wi-Fi initialization failed");
        return false;
    }
    wifi_config_t station = {0};
    strlcpy((char *)station.sta.ssid, CONFIG_NEURONIC_WIFI_SSID, sizeof(station.sta.ssid));
    strlcpy((char *)station.sta.password, CONFIG_NEURONIC_WIFI_PASSWORD, sizeof(station.sta.password));
    station.sta.threshold.authmode = WIFI_AUTH_WPA2_PSK;
    if (esp_wifi_set_mode(WIFI_MODE_STA) != ESP_OK || esp_wifi_set_config(WIFI_IF_STA, &station) != ESP_OK ||
        esp_wifi_start() != ESP_OK) {
        ESP_LOGE(APP_TAG, "Wi-Fi station startup failed");
        return false;
    }
    (void)esp_wifi_connect();
    const EventBits_t bits =
        xEventGroupWaitBits(s_wifi_events, WIFI_CONNECTED_BIT, pdFALSE, pdFALSE, pdMS_TO_TICKS(30000));
    return (bits & WIFI_CONNECTED_BIT) != 0;
}

static void tcp_server_task(void *argument)
{
    (void)argument;
    if (!wifi_connect()) {
        ESP_LOGE(APP_TAG, "Wi-Fi connection failed; TCP transport disabled");
        vTaskDelete(NULL);
        return;
    }
    const int server = socket(AF_INET, SOCK_STREAM, IPPROTO_IP);
    if (server < 0) {
        ESP_LOGE(APP_TAG, "TCP socket failed");
        vTaskDelete(NULL);
        return;
    }
    const int reuse = 1;
    (void)setsockopt(server, SOL_SOCKET, SO_REUSEADDR, &reuse, sizeof(reuse));
    const struct sockaddr_in address = {
        .sin_family = AF_INET,
        .sin_port = htons(TCP_PORT),
        .sin_addr.s_addr = htonl(INADDR_ANY)
    };
    if (bind(server, (const struct sockaddr *)&address, sizeof(address)) != 0 || listen(server, 1) != 0) {
        (void)close(server);
        ESP_LOGE(APP_TAG, "TCP bind failed");
        vTaskDelete(NULL);
        return;
    }
    ESP_LOGI(APP_TAG, "TCP protocol server listening on port %d", TCP_PORT);
    for (;;) {
        const int client = accept(server, NULL, NULL);
        if (client < 0) {
            continue;
        }
        const struct timeval timeout = {.tv_sec = 0, .tv_usec = 50000};
        (void)setsockopt(client, SOL_SOCKET, SO_SNDTIMEO, &timeout, sizeof(timeout));
        /* recv() wakes every 250 ms, so a client frame_tx dropped is closed even if its
         * cross-task shutdown() does not wake a blocked recv() [assumed for esp-lwip]. */
        const struct timeval receive_poll = {.tv_sec = 0, .tv_usec = 250000};
        (void)setsockopt(client, SOL_SOCKET, SO_RCVTIMEO, &receive_poll, sizeof(receive_poll));
        if (xSemaphoreTake(s_tcp_mutex, portMAX_DELAY) == pdTRUE) {
            s_tcp_client = client;
            xSemaphoreGive(s_tcp_mutex);
        }
        /* Greet the new client through stack_task so HELLO reflects the current state. */
        const neuronic_command_t hello = {.kind = NEURONIC_CMD_HELLO};
        submit_command(&hello, false);
        char line[UART_LINE_MAX];
        size_t length = 0u;
        uint8_t buffer[64];
        for (;;) {
            const int received = recv(client, buffer, sizeof(buffer), 0);
            if (received < 0 && (errno == EAGAIN || errno == EWOULDBLOCK)) {
                bool dropped = false;
                if (xSemaphoreTake(s_tcp_mutex, portMAX_DELAY) == pdTRUE) {
                    dropped = s_tcp_client != client; /* frame_tx gave up on it */
                    xSemaphoreGive(s_tcp_mutex);
                }
                if (dropped) {
                    break;
                }
                continue;
            }
            if (received <= 0) {
                break;
            }
            for (int i = 0; i < received; ++i) {
                feed_command_byte(line, &length, buffer[i]);
            }
        }
        /* frame_tx may already have cleared it after a send failure. */
        if (xSemaphoreTake(s_tcp_mutex, portMAX_DELAY) == pdTRUE) {
            if (s_tcp_client == client) {
                s_tcp_client = -1;
            }
            xSemaphoreGive(s_tcp_mutex);
        }
        (void)shutdown(client, SHUT_RDWR);
        (void)close(client);
    }
}
#endif

static void check_task_result(BaseType_t result)
{
    if (result != pdPASS) {
        ESP_LOGE(APP_TAG, "failed to create task");
        abort();
    }
}

void app_main(void)
{
    /* Step 1 of the start-up sequence, before anything else: IF_EN low, every J11 output
     * in its boot state, GPIO49 an input with pull-up (firmware/A0_7_FIRMWARE.md §1.4). */
    const neuronic_stack_config_t config = {
        .vcap1_wait_ms = CONFIG_NEURONIC_VCAP1_WAIT_MS,
        .ref_settle_ms = CONFIG_NEURONIC_REF_SETTLE_MS,
        .recovery_probe_wait_ms = CONFIG_NEURONIC_RECOVERY_PROBE_WAIT_MS,
        .recovery_wait_ms = CONFIG_NEURONIC_RECOVERY_WAIT_MS,
        .recovery_attempts = CONFIG_NEURONIC_RECOVERY_ATTEMPTS,
        .period_tolerance_ppm = CONFIG_NEURONIC_PERIOD_TOLERANCE_PPM,
        .sclk_hz = CONFIG_NEURONIC_SCLK_HZ,
        .sclk_max_hz = CONFIG_NEURONIC_SCLK_MAX_HZ,
        .rate_sps = 250u,
#if CONFIG_NEURONIC_BENCH_INTERNAL_CLOCK
        .bench_internal_clock = true,
#else
        .bench_internal_clock = false,
#endif
    };
    ESP_ERROR_CHECK(ads1299_hal_init(&s_hal, CONFIG_NEURONIC_SCLK_HZ, stack_log));
    neuronic_stack_init(&s_stack, &s_hal, &config);
    s_stack.on_mvdd = on_mvdd;
    const neuronic_result_t boot = neuronic_stack_boot_pins(&s_stack);
    s_boot_time_us = esp_timer_get_time();

    s_control = xRingbufferCreate(CONTROL_BUFFER_BYTES, RINGBUF_TYPE_NOSPLIT);
    s_command_mutex = xSemaphoreCreateMutex();
    s_command_done = xSemaphoreCreateBinary();
    s_transmit_drained = xSemaphoreCreateBinary();
    s_command_queue = xQueueCreate(COMMAND_QUEUE_LENGTH, sizeof(command_request_t));
    if (s_control == NULL || s_command_mutex == NULL || s_command_done == NULL ||
        s_transmit_drained == NULL || s_command_queue == NULL) {
        abort();
    }
#if CONFIG_NEURONIC_WIFI_TCP
    s_tcp_mutex = xSemaphoreCreateMutex();
    if (s_tcp_mutex == NULL) {
        abort();
    }
#endif
    neuronic_ring_init(&s_frames);

    const uart_config_t uart_config = {
        .baud_rate = UART_BAUD,
        .data_bits = UART_DATA_8_BITS,
        .parity = UART_PARITY_DISABLE,
        .stop_bits = UART_STOP_BITS_1,
        .flow_ctrl = UART_HW_FLOWCTRL_DISABLE,
        .source_clk = UART_SCLK_DEFAULT
    };
    ESP_ERROR_CHECK(uart_driver_install(UART_PORT, UART_RX_BUFFER, UART_TX_BUFFER, 0, NULL, 0));
    ESP_ERROR_CHECK(uart_param_config(UART_PORT, &uart_config));
    ESP_ERROR_CHECK(uart_set_pin(UART_PORT, 37 /* U0TXD */, 38 /* U0RXD */, UART_PIN_NO_CHANGE, UART_PIN_NO_CHANGE));
    esp_log_set_vprintf(packet_log_vprintf);

    ESP_LOGW(APP_TAG, "%s", BENCH_NOTICE);
    if (boot != NEURONIC_OK) {
        ESP_LOGE(APP_TAG, "boot pin configuration failed (%s); IF_EN held low", neuronic_result_name(boot));
    }
#if CONFIG_NEURONIC_BENCH_INTERNAL_CLOCK
    ESP_LOGW(APP_TAG, "bench internal-clock build: base module only, flagged in STATS");
#endif
    send_hello();

    int acquisition_core = 1;
#if defined(CONFIG_ESP_WIFI_TASK_CORE_ID) && CONFIG_ESP_WIFI_TASK_CORE_ID == 1
    acquisition_core = 0;
#endif
    check_task_result(xTaskCreatePinnedToCore(
        stack_task, "ads_stack", 6144, NULL, configMAX_PRIORITIES - 2, NULL, acquisition_core));
    check_task_result(xTaskCreate(transmit_task, "frame_tx", 4096, NULL, 5, NULL));
    check_task_result(xTaskCreate(uart_command_task, "uart_cmd", 4096, NULL, 6, NULL));
#if CONFIG_NEURONIC_WIFI_TCP
    check_task_result(xTaskCreate(tcp_server_task, "tcp_server", 6144, NULL, 5, NULL));
#endif
}
