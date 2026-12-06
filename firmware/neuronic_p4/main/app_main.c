#include "ads1299.h"
#include "neuronic_core.h"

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
#include "freertos/semphr.h"
#include "freertos/task.h"
#include "lwip/inet.h"
#include "lwip/sockets.h"
#include "nvs_flash.h"

#include <stdarg.h>
#include <stdlib.h>
#include <stdio.h>
#include <string.h>

#define APP_TAG "neuronic"
#define UART_PORT UART_NUM_0
#define UART_BAUD 921600
#define UART_RX_BUFFER 1024
#define UART_TX_BUFFER 2048
#define UART_LINE_MAX 96
#define DRDY_EVENT_QUEUE_LENGTH 512
#define TX_BATCH_FRAMES 10
/* Never 0 ticks: vTaskDelay(0) only yields to equal priority and starves IDLE. */
#define TX_IDLE_TICKS (pdMS_TO_TICKS(1) > 0 ? pdMS_TO_TICKS(1) : 1)
#define LOG_TEXT_MAX 256
#define TCP_PORT 5299
#define WIFI_CONNECTED_BIT BIT0

#define PIN_REJECTED(pin) \
    ((pin) == 6 || (pin) == 7 || (pin) == 8 || \
     ((pin) >= 14 && (pin) <= 19) || \
     ((pin) >= 24 && (pin) <= 27) || \
     ((pin) >= 34 && (pin) <= 48) || (pin) == 53 || (pin) == 54)

_Static_assert(!PIN_REJECTED(CONFIG_NEURONIC_GPIO_SCLK), "SCLK GPIO is reserved");
_Static_assert(!PIN_REJECTED(CONFIG_NEURONIC_GPIO_MOSI), "MOSI GPIO is reserved");
_Static_assert(!PIN_REJECTED(CONFIG_NEURONIC_GPIO_MISO), "MISO GPIO is reserved");
_Static_assert(!PIN_REJECTED(CONFIG_NEURONIC_GPIO_CS_N), "CS_N GPIO is reserved");
_Static_assert(!PIN_REJECTED(CONFIG_NEURONIC_GPIO_DRDY_N), "DRDY_N GPIO is reserved");
_Static_assert(!PIN_REJECTED(CONFIG_NEURONIC_GPIO_RESET_N), "RESET_N GPIO is reserved");
_Static_assert(!PIN_REJECTED(CONFIG_NEURONIC_GPIO_START), "START GPIO is reserved");
_Static_assert(!PIN_REJECTED(CONFIG_NEURONIC_GPIO_PWDN_N), "PWDN_N GPIO is reserved");
_Static_assert(!PIN_REJECTED(CONFIG_NEURONIC_GPIO_IF_EN), "IF_EN GPIO is reserved");
_Static_assert(CONFIG_NEURONIC_GPIO_SCLK != CONFIG_NEURONIC_GPIO_MOSI &&
               CONFIG_NEURONIC_GPIO_SCLK != CONFIG_NEURONIC_GPIO_MISO &&
               CONFIG_NEURONIC_GPIO_SCLK != CONFIG_NEURONIC_GPIO_CS_N &&
               CONFIG_NEURONIC_GPIO_SCLK != CONFIG_NEURONIC_GPIO_DRDY_N &&
               CONFIG_NEURONIC_GPIO_SCLK != CONFIG_NEURONIC_GPIO_RESET_N &&
               CONFIG_NEURONIC_GPIO_SCLK != CONFIG_NEURONIC_GPIO_START &&
               CONFIG_NEURONIC_GPIO_SCLK != CONFIG_NEURONIC_GPIO_PWDN_N &&
               CONFIG_NEURONIC_GPIO_SCLK != CONFIG_NEURONIC_GPIO_IF_EN &&
               CONFIG_NEURONIC_GPIO_MOSI != CONFIG_NEURONIC_GPIO_MISO &&
               CONFIG_NEURONIC_GPIO_MOSI != CONFIG_NEURONIC_GPIO_CS_N &&
               CONFIG_NEURONIC_GPIO_MOSI != CONFIG_NEURONIC_GPIO_DRDY_N &&
               CONFIG_NEURONIC_GPIO_MOSI != CONFIG_NEURONIC_GPIO_RESET_N &&
               CONFIG_NEURONIC_GPIO_MOSI != CONFIG_NEURONIC_GPIO_START &&
               CONFIG_NEURONIC_GPIO_MOSI != CONFIG_NEURONIC_GPIO_PWDN_N &&
               CONFIG_NEURONIC_GPIO_MOSI != CONFIG_NEURONIC_GPIO_IF_EN &&
               CONFIG_NEURONIC_GPIO_MISO != CONFIG_NEURONIC_GPIO_CS_N &&
               CONFIG_NEURONIC_GPIO_MISO != CONFIG_NEURONIC_GPIO_DRDY_N &&
               CONFIG_NEURONIC_GPIO_MISO != CONFIG_NEURONIC_GPIO_RESET_N &&
               CONFIG_NEURONIC_GPIO_MISO != CONFIG_NEURONIC_GPIO_START &&
               CONFIG_NEURONIC_GPIO_MISO != CONFIG_NEURONIC_GPIO_PWDN_N &&
               CONFIG_NEURONIC_GPIO_MISO != CONFIG_NEURONIC_GPIO_IF_EN &&
               CONFIG_NEURONIC_GPIO_CS_N != CONFIG_NEURONIC_GPIO_DRDY_N &&
               CONFIG_NEURONIC_GPIO_CS_N != CONFIG_NEURONIC_GPIO_RESET_N &&
               CONFIG_NEURONIC_GPIO_CS_N != CONFIG_NEURONIC_GPIO_START &&
               CONFIG_NEURONIC_GPIO_CS_N != CONFIG_NEURONIC_GPIO_PWDN_N &&
               CONFIG_NEURONIC_GPIO_CS_N != CONFIG_NEURONIC_GPIO_IF_EN &&
               CONFIG_NEURONIC_GPIO_DRDY_N != CONFIG_NEURONIC_GPIO_RESET_N &&
               CONFIG_NEURONIC_GPIO_DRDY_N != CONFIG_NEURONIC_GPIO_START &&
               CONFIG_NEURONIC_GPIO_DRDY_N != CONFIG_NEURONIC_GPIO_PWDN_N &&
               CONFIG_NEURONIC_GPIO_DRDY_N != CONFIG_NEURONIC_GPIO_IF_EN &&
               CONFIG_NEURONIC_GPIO_RESET_N != CONFIG_NEURONIC_GPIO_START &&
               CONFIG_NEURONIC_GPIO_RESET_N != CONFIG_NEURONIC_GPIO_PWDN_N &&
               CONFIG_NEURONIC_GPIO_RESET_N != CONFIG_NEURONIC_GPIO_IF_EN &&
               CONFIG_NEURONIC_GPIO_START != CONFIG_NEURONIC_GPIO_PWDN_N &&
               CONFIG_NEURONIC_GPIO_START != CONFIG_NEURONIC_GPIO_IF_EN &&
               CONFIG_NEURONIC_GPIO_PWDN_N != CONFIG_NEURONIC_GPIO_IF_EN,
               "J11 GPIO assignments must be distinct");

typedef struct {
    uint32_t index;
    uint64_t timestamp_us;
    bool stop_marker;
} drdy_event_t;

typedef struct {
    _Atomic uint32_t drdy_isr_count;
    _Atomic uint32_t frames_read;
    _Atomic uint32_t frames_sent;
    _Atomic uint32_t queue_drops;
    _Atomic uint32_t late_reads;
    _Atomic uint32_t status_errors;
    _Atomic uint32_t spi_errors;
    _Atomic uint32_t tx_errors;
} counters_t;

static neuronic_ring_t s_frames;
static QueueHandle_t s_drdy_queue;
static SemaphoreHandle_t s_tx_mutex;
static SemaphoreHandle_t s_command_mutex;
static SemaphoreHandle_t s_acquisition_drained;
static SemaphoreHandle_t s_transmit_drained;
static EventGroupHandle_t s_wifi_events;
static counters_t s_counters;
static _Atomic bool s_running;
static _Atomic bool s_awake;
static _Atomic bool s_mode_valid;
static _Atomic bool s_drdy_queue_recovery;
static _Atomic bool s_tx_drain_requested;
static _Atomic uint32_t s_session_id;
static uint32_t s_sclk_hz = 1000000u;
static int64_t s_boot_time_us;
static int s_tcp_client = -1;
static uint8_t s_registers[24];
static uint8_t s_tx_packet[NEURONIC_PACKET_MAX_SIZE]; /* guarded by s_tx_mutex */

static bool send_packet(uint8_t type, const uint8_t *payload, uint16_t payload_len);
static void process_command_line(const char *line);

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

static void reply_text(const char *text)
{
    const size_t length = strlen(text);
    if (length <= NEURONIC_PACKET_MAX_PAYLOAD) {
        (void)send_packet(NEURONIC_TYPE_TEXT, (const uint8_t *)text, (uint16_t)length);
    }
}

static bool send_packet(uint8_t type, const uint8_t *payload, uint16_t payload_len)
{
    if (s_tx_mutex == NULL ||
        xSemaphoreTake(s_tx_mutex, pdMS_TO_TICKS(100)) != pdTRUE) {
        return false;
    }
    /* Encode into one static buffer under the mutex. A 1 KB packet buffer on the
     * stack of every task that logs would overflow small system-task stacks. */
    const size_t packet_len = neuronic_packet_encode(type,
                                                      payload,
                                                      payload_len,
                                                      s_tx_packet,
                                                      sizeof(s_tx_packet));
    bool sent = false;
    if (packet_len != 0u) {
        const int uart_result = uart_write_bytes(UART_PORT, s_tx_packet, packet_len);
        sent = uart_result == (int)packet_len;
#if CONFIG_NEURONIC_WIFI_TCP
        if (s_tcp_client >= 0 && !tcp_send_packet(s_tcp_client, s_tx_packet, packet_len)) {
            sent = false;
        }
#endif
    }
    xSemaphoreGive(s_tx_mutex);
    return sent;
}

static int packet_log_vprintf(const char *format, va_list args)
{
    if (xPortInIsrContext()) {
        return 0; /* the TX mutex cannot be taken from an interrupt */
    }
    char text[LOG_TEXT_MAX]; /* longer log lines are truncated */
    const int written = vsnprintf(text, sizeof(text), format, args);
    if (written <= 0) {
        return written;
    }
    const size_t length = (size_t)written < sizeof(text) ? (size_t)written : sizeof(text) - 1u;
    (void)send_packet(NEURONIC_TYPE_TEXT, (const uint8_t *)text, (uint16_t)length);
    return written;
}

static void send_hello(void)
{
    char json[512];
    const int length = snprintf(
        json,
        sizeof(json),
        "{\"protocol\":1,\"fw_version\":\"%s\",\"git_sha\":\"%s\","
        "\"idf_version\":\"%s\",\"board\":\"ESP32-P4-WIFI6-DB\","
        "\"afe\":\"Neuronic A0.5\",\"pins\":{\"sclk\":%d,\"mosi\":%d,"
        "\"miso\":%d,\"cs_n\":%d,\"drdy_n\":%d,\"reset_n\":%d,"
        "\"start\":%d,\"pwdn_n\":%d,\"if_en\":%d},"
        "\"sclk_hz\":%lu,\"vcap1_wait_ms\":%d,\"bench_only\":true,"
        "\"notice\":\"NEURONIC A0.5 BENCH ONLY - NO BODY CONNECTION\"}",
        CONFIG_NEURONIC_FW_VERSION,
        CONFIG_NEURONIC_GIT_SHA,
        esp_get_idf_version(),
        CONFIG_NEURONIC_GPIO_SCLK,
        CONFIG_NEURONIC_GPIO_MOSI,
        CONFIG_NEURONIC_GPIO_MISO,
        CONFIG_NEURONIC_GPIO_CS_N,
        CONFIG_NEURONIC_GPIO_DRDY_N,
        CONFIG_NEURONIC_GPIO_RESET_N,
        CONFIG_NEURONIC_GPIO_START,
        CONFIG_NEURONIC_GPIO_PWDN_N,
        CONFIG_NEURONIC_GPIO_IF_EN,
        (unsigned long)s_sclk_hz,
        CONFIG_NEURONIC_VCAP1_WAIT_MS);
    if (length > 0 && (size_t)length < sizeof(json)) {
        (void)send_packet(NEURONIC_TYPE_HELLO, (const uint8_t *)json, (uint16_t)length);
    }
}

static neuronic_stats_t snapshot_stats(void)
{
    neuronic_stats_t stats = {
        .session_id = atomic_load(&s_session_id),
        .uptime_us = (uint64_t)(esp_timer_get_time() - s_boot_time_us),
        .drdy_isr_count = atomic_load(&s_counters.drdy_isr_count),
        .frames_read = atomic_load(&s_counters.frames_read),
        .frames_sent = atomic_load(&s_counters.frames_sent),
        .queue_drops = atomic_load(&s_counters.queue_drops),
        .late_reads = atomic_load(&s_counters.late_reads),
        .status_errors = atomic_load(&s_counters.status_errors),
        .spi_errors = atomic_load(&s_counters.spi_errors),
        .tx_errors = atomic_load(&s_counters.tx_errors),
        .queue_depth = neuronic_ring_depth(&s_frames),
        .queue_capacity = NEURONIC_RING_CAPACITY,
        .battery_mv = -1
    };
    return stats;
}

static void send_stats(void)
{
    const neuronic_stats_t stats = snapshot_stats();
    uint8_t payload[NEURONIC_STATS_PAYLOAD_SIZE];
    neuronic_stats_encode(&stats, payload);
    (void)send_packet(NEURONIC_TYPE_STATS, payload, sizeof(payload));
}

static bool read_register_dump(uint8_t registers[24])
{
    if (ads1299_read_registers(0x00, registers, 24) != ESP_OK) {
        return false;
    }
    uint8_t payload[NEURONIC_REGDUMP_PAYLOAD_SIZE];
    neuronic_regdump_encode(atomic_load(&s_session_id), registers, payload);
    return send_packet(NEURONIC_TYPE_REGDUMP, payload, sizeof(payload));
}

static void IRAM_ATTR drdy_isr(void *argument)
{
    (void)argument;
    const uint64_t timestamp_us = (uint64_t)esp_timer_get_time();
    const uint32_t index = atomic_fetch_add_explicit(&s_counters.drdy_isr_count,
                                                      1u,
                                                      memory_order_relaxed) +
                           1u;
    const drdy_event_t event = {
        .index = index,
        .timestamp_us = timestamp_us,
        .stop_marker = false
    };
    BaseType_t higher_priority_task_woken = pdFALSE;
    if (xQueueSendFromISR(s_drdy_queue, &event, &higher_priority_task_woken) != pdTRUE) {
        atomic_fetch_add_explicit(&s_counters.queue_drops, 1u, memory_order_relaxed);
        atomic_store_explicit(&s_drdy_queue_recovery, true, memory_order_relaxed);
    }
    if (higher_priority_task_woken == pdTRUE) {
        portYIELD_FROM_ISR();
    }
}

static void acquisition_task(void *argument)
{
    (void)argument;
    drdy_event_t event;
    for (;;) {
        if (xQueueReceive(s_drdy_queue, &event, portMAX_DELAY) != pdTRUE) {
            continue;
        }
        if (event.stop_marker) {
            xSemaphoreGive(s_acquisition_drained);
            continue;
        }
        if (!atomic_load(&s_running)) {
            continue;
        }
        neuronic_frame_t frame = {
            .drdy_index = event.index,
            .t_us = event.timestamp_us,
            .flags = 0u,
            .session_id = atomic_load(&s_session_id)
        };
        if (atomic_exchange_explicit(&s_drdy_queue_recovery, false, memory_order_relaxed)) {
            frame.flags |= NEURONIC_FLAG_QUEUE_RECOVERED;
        }
        const esp_err_t error = ads1299_read_frame(frame.raw);
        const uint32_t after = atomic_load_explicit(&s_counters.drdy_isr_count,
                                                     memory_order_relaxed);
        if (error != ESP_OK) {
            /* Log only the first failure per session: logging waits for the TX
             * mutex and this task must keep up with DRDY. STATS has the count. */
            if (atomic_fetch_add(&s_counters.spi_errors, 1u) == 0u) {
                ESP_LOGE(APP_TAG, "ADS1299 frame read failed (%d)", error);
            }
            continue;
        }
        atomic_fetch_add(&s_counters.frames_read, 1u);
        /* The ADS1299 output register always holds the newest conversion. If any
         * DRDY arrived after the one that queued this event (a backlog or a DRDY
         * during the read), the bytes may belong to a later conversion. */
        if (after != event.index) {
            frame.flags |= NEURONIC_FLAG_LATE;
            atomic_fetch_add(&s_counters.late_reads, 1u);
        }
        if ((frame.raw[0] & 0xF0u) != 0xC0u) {
            frame.flags |= NEURONIC_FLAG_STATUS_BAD;
            atomic_fetch_add(&s_counters.status_errors, 1u);
        }
        if (!neuronic_ring_push(&s_frames, &frame)) {
            atomic_fetch_add(&s_counters.queue_drops, 1u);
        }
    }
}

static bool send_data_batch(const neuronic_frame_t *frames, uint8_t count)
{
    if (count == 0u || count > NEURONIC_DATA_MAX_FRAMES) {
        return false;
    }
    uint8_t payload[6u + NEURONIC_DATA_MAX_FRAMES * NEURONIC_FRAME_WIRE_SIZE];
    neuronic_write_u32_le(payload, frames[0].session_id);
    payload[4] = count;
    payload[5] = 0u;
    for (uint8_t i = 0; i < count; ++i) {
        neuronic_frame_encode(&frames[i], payload + 6u + i * NEURONIC_FRAME_WIRE_SIZE);
    }
    if (!send_packet(NEURONIC_TYPE_DATA,
                     payload,
                     (uint16_t)(6u + count * NEURONIC_FRAME_WIRE_SIZE))) {
        atomic_fetch_add(&s_counters.tx_errors, 1u);
        return false;
    }
    atomic_fetch_add(&s_counters.frames_sent, count);
    return true;
}

static void transmit_task(void *argument)
{
    (void)argument;
    neuronic_frame_t batch[TX_BATCH_FRAMES];
    uint8_t count = 0u;
    TickType_t last_send = xTaskGetTickCount();
    for (;;) {
        neuronic_frame_t frame;
        if (neuronic_ring_pop(&s_frames, &frame)) {
            if (count != 0u && frame.session_id != batch[0].session_id) {
                (void)send_data_batch(batch, count);
                count = 0u;
                last_send = xTaskGetTickCount();
            }
            batch[count++] = frame;
            if (count == TX_BATCH_FRAMES) {
                (void)send_data_batch(batch, count);
                count = 0u;
                last_send = xTaskGetTickCount();
            }
        } else {
            if (count != 0u &&
                (!atomic_load(&s_running) ||
                 (xTaskGetTickCount() - last_send) >= pdMS_TO_TICKS(10))) {
                (void)send_data_batch(batch, count);
                count = 0u;
                last_send = xTaskGetTickCount();
            }
            if (!atomic_load(&s_running) &&
                atomic_load(&s_tx_drain_requested) &&
                neuronic_ring_depth(&s_frames) == 0u) {
                xSemaphoreGive(s_transmit_drained);
            }
            vTaskDelay(TX_IDLE_TICKS);
        }
    }
}

static void stats_task(void *argument)
{
    (void)argument;
    for (;;) {
        vTaskDelay(pdMS_TO_TICKS(1000));
        if (atomic_load(&s_running)) {
            send_stats();
        }
    }
}

static void reset_session_counters(void)
{
    atomic_store(&s_counters.drdy_isr_count, 0u);
    atomic_store(&s_counters.frames_read, 0u);
    atomic_store(&s_counters.frames_sent, 0u);
    atomic_store(&s_counters.queue_drops, 0u);
    atomic_store(&s_counters.late_reads, 0u);
    atomic_store(&s_counters.status_errors, 0u);
    atomic_store(&s_counters.spi_errors, 0u);
    atomic_store(&s_counters.tx_errors, 0u);
    atomic_store(&s_drdy_queue_recovery, false);
    atomic_store(&s_tx_drain_requested, false);
    atomic_store(&s_session_id, esp_random());
    (void)xSemaphoreTake(s_acquisition_drained, 0);
    (void)xSemaphoreTake(s_transmit_drained, 0);
    (void)xQueueReset(s_drdy_queue);
    /* Do not re-initialise the ring here: the transmit task may be inside
     * neuronic_ring_pop(). Frames left by a failed STOP keep their session_id. */
}

static bool apply_mode(neuronic_mode_t mode)
{
    if (!neuronic_mode_config(mode, s_registers)) {
        return false;
    }
    if (ads1299_write_registers(0x01, &s_registers[0x01], 1) != ESP_OK ||
        ads1299_write_registers(0x02, &s_registers[0x02], 1) != ESP_OK ||
        ads1299_write_registers(0x03, &s_registers[0x03], 1) != ESP_OK) {
        return false;
    }
    vTaskDelay(pdMS_TO_TICKS(150));
    if (ads1299_write_registers(0x04, &s_registers[0x04], 1) != ESP_OK ||
        ads1299_write_registers(0x05, &s_registers[0x05], 8) != ESP_OK ||
        ads1299_write_registers(0x0D, &s_registers[0x0D], 5) != ESP_OK ||
        ads1299_write_registers(0x14, &s_registers[0x14], 4) != ESP_OK) {
        return false;
    }

    uint8_t readback[24];
    if (ads1299_read_registers(0x00, readback, sizeof(readback)) != ESP_OK) {
        return false;
    }
    for (size_t i = 1u; i < sizeof(readback); ++i) {
        const uint8_t mask = neuronic_register_readback_masks[i];
        if (((readback[i] ^ s_registers[i]) & mask) != 0u) {
            memcpy(s_registers, readback, sizeof(s_registers));
            (void)read_register_dump(readback);
            return false;
        }
    }
    return true;
}

static bool start_acquisition(void)
{
    if (!atomic_load(&s_awake) || !atomic_load(&s_mode_valid) ||
        atomic_load(&s_running)) {
        return false;
    }
    reset_session_counters();
    /* Mark running before the first DRDY can fire so no early event is discarded. */
    atomic_store(&s_running, true);
    if (ads1299_send_command(0x10) != ESP_OK ||
        ads1299_enable_drdy_isr(drdy_isr, NULL) != ESP_OK ||
        gpio_set_level(CONFIG_NEURONIC_GPIO_START, 1) != ESP_OK) {
        (void)ads1299_disable_drdy_isr();
        (void)gpio_set_level(CONFIG_NEURONIC_GPIO_START, 0);
        atomic_store(&s_running, false);
        return false;
    }
    return true;
}

static bool stop_acquisition(void)
{
    if (!atomic_load(&s_running)) {
        return false;
    }
    const esp_err_t start_error = gpio_set_level(CONFIG_NEURONIC_GPIO_START, 0);
    const esp_err_t interrupt_error = ads1299_disable_drdy_isr();
    if (start_error != ESP_OK || interrupt_error != ESP_OK) {
        atomic_store(&s_running, false);
        return false;
    }

    const drdy_event_t stop_marker = {.stop_marker = true};
    if (xQueueSend(s_drdy_queue, &stop_marker, pdMS_TO_TICKS(5000)) != pdTRUE ||
        xSemaphoreTake(s_acquisition_drained, pdMS_TO_TICKS(5000)) != pdTRUE) {
        atomic_store(&s_running, false);
        return false;
    }
    if (ads1299_send_command(0x11) != ESP_OK) {
        atomic_store(&s_running, false);
        return false;
    }
    atomic_store(&s_tx_drain_requested, true);
    atomic_store(&s_running, false);
    if (xSemaphoreTake(s_transmit_drained, pdMS_TO_TICKS(5000)) != pdTRUE) {
        atomic_store(&s_tx_drain_requested, false);
        return false;
    }
    atomic_store(&s_tx_drain_requested, false);
    send_stats();
    return true;
}

static void process_command_line(const char *line)
{
    neuronic_command_t command;
    if (!neuronic_parse_command(line, &command)) {
        reply_text("ERR");
        return;
    }
    if (s_command_mutex != NULL &&
        xSemaphoreTake(s_command_mutex, portMAX_DELAY) != pdTRUE) {
        reply_text("ERR");
        return;
    }

    char response[96];
    switch (command.kind) {
    case NEURONIC_CMD_HELLO:
        send_hello();
        (void)snprintf(response, sizeof(response), "OK HELLO");
        break;
    case NEURONIC_CMD_WAKE: {
        if (atomic_load(&s_awake)) {
            (void)snprintf(response, sizeof(response), "ERR WAKE BUSY");
            break;
        }
        uint8_t id = 0u;
        const esp_err_t error = ads1299_wake(CONFIG_NEURONIC_VCAP1_WAIT_MS, &id);
        if (error != ESP_OK || (id & 0x1Fu) != 0x1Eu) {
            (void)ads1299_set_boot_state();
            atomic_store(&s_awake, false);
            atomic_store(&s_mode_valid, false);
            (void)snprintf(response,
                           sizeof(response),
                           "ERR WAKE %s",
                           error == ESP_OK ? "ID" : "SPI");
            break;
        }
        atomic_store(&s_awake, true);
        atomic_store(&s_mode_valid, false);
        (void)read_register_dump(s_registers);
        (void)snprintf(response, sizeof(response), "OK WAKE");
        break;
    }
    case NEURONIC_CMD_MODE:
        if (!atomic_load(&s_awake)) {
            (void)snprintf(response, sizeof(response), "ERR MODE BUSY");
        } else if (atomic_load(&s_running)) {
            (void)snprintf(response, sizeof(response), "ERR MODE BUSY");
        } else if (!apply_mode(command.mode)) {
            (void)snprintf(response, sizeof(response), "ERR MODE READBACK");
            (void)read_register_dump(s_registers);
        } else {
            atomic_store(&s_mode_valid, true);
            (void)snprintf(response, sizeof(response), "OK MODE");
        }
        break;
    case NEURONIC_CMD_START:
        if (atomic_load(&s_running)) {
            (void)snprintf(response, sizeof(response), "ERR START BUSY");
        } else if (!atomic_load(&s_awake) || !atomic_load(&s_mode_valid)) {
            (void)snprintf(response, sizeof(response), "ERR START BUSY");
        } else if (!start_acquisition()) {
            (void)snprintf(response, sizeof(response), "ERR START IO");
        } else {
            (void)snprintf(response, sizeof(response), "OK START");
        }
        break;
    case NEURONIC_CMD_STOP:
        if (!atomic_load(&s_running)) {
            (void)snprintf(response, sizeof(response), "ERR STOP BUSY");
        } else if (!stop_acquisition()) {
            (void)snprintf(response, sizeof(response), "ERR STOP IO");
        } else {
            (void)snprintf(response, sizeof(response), "OK STOP");
        }
        break;
    case NEURONIC_CMD_SLEEP:
        if (atomic_load(&s_running) && !stop_acquisition()) {
            (void)snprintf(response, sizeof(response), "ERR SLEEP STOP");
        } else if (ads1299_sleep() != ESP_OK) {
            (void)snprintf(response, sizeof(response), "ERR SLEEP IO");
        } else {
            atomic_store(&s_awake, false);
            atomic_store(&s_mode_valid, false);
            (void)snprintf(response, sizeof(response), "OK SLEEP");
        }
        break;
    case NEURONIC_CMD_REGDUMP:
        /* RREG is invalid in RDATAC mode and would collide with frame reads. */
        if (!atomic_load(&s_awake) || atomic_load(&s_running)) {
            (void)snprintf(response, sizeof(response), "ERR REGDUMP BUSY");
        } else if (!read_register_dump(s_registers)) {
            (void)snprintf(response, sizeof(response), "ERR REGDUMP SPI");
        } else {
            (void)snprintf(response, sizeof(response), "OK REGDUMP");
        }
        break;
    case NEURONIC_CMD_STATS:
        send_stats();
        (void)snprintf(response, sizeof(response), "OK STATS");
        break;
    case NEURONIC_CMD_SCLK:
        if (atomic_load(&s_running)) {
            (void)snprintf(response, sizeof(response), "ERR SCLK BUSY");
        } else if (ads1299_set_sclk(command.sclk_hz) != ESP_OK) {
            (void)snprintf(response, sizeof(response), "ERR SCLK IO");
        } else {
            s_sclk_hz = command.sclk_hz;
            (void)snprintf(response, sizeof(response), "OK SCLK");
        }
        break;
    default:
        (void)snprintf(response, sizeof(response), "ERR");
        break;
    }

    reply_text(response);
    if (s_command_mutex != NULL) {
        xSemaphoreGive(s_command_mutex);
    }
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
static void wifi_event_handler(void *argument,
                               esp_event_base_t event_base,
                               int32_t event_id,
                               void *event_data)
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
        reply_text("ERR WIFI SSID");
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
    if (esp_netif_init() != ESP_OK ||
        esp_event_loop_create_default() != ESP_OK) {
        ESP_LOGE(APP_TAG, "network stack initialization failed");
        return false;
    }
    esp_netif_create_default_wifi_sta();
    s_wifi_events = xEventGroupCreate();
    if (s_wifi_events == NULL) {
        return false;
    }
    if (esp_event_handler_register(WIFI_EVENT,
                                   ESP_EVENT_ANY_ID,
                                   wifi_event_handler,
                                   NULL) != ESP_OK ||
        esp_event_handler_register(IP_EVENT,
                                   IP_EVENT_STA_GOT_IP,
                                   wifi_event_handler,
                                   NULL) != ESP_OK) {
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
    strlcpy((char *)station.sta.password,
            CONFIG_NEURONIC_WIFI_PASSWORD,
            sizeof(station.sta.password));
    station.sta.threshold.authmode = WIFI_AUTH_WPA2_PSK;
    if (esp_wifi_set_mode(WIFI_MODE_STA) != ESP_OK ||
        esp_wifi_set_config(WIFI_IF_STA, &station) != ESP_OK ||
        esp_wifi_start() != ESP_OK) {
        ESP_LOGE(APP_TAG, "Wi-Fi station startup failed");
        return false;
    }
    (void)esp_wifi_connect();
    const EventBits_t bits = xEventGroupWaitBits(s_wifi_events,
                                                  WIFI_CONNECTED_BIT,
                                                  pdFALSE,
                                                  pdFALSE,
                                                  pdMS_TO_TICKS(30000));
    return (bits & WIFI_CONNECTED_BIT) != 0;
}

static void tcp_server_task(void *argument)
{
    (void)argument;
    if (!wifi_connect()) {
        reply_text("ERR WIFI CONNECT");
        vTaskDelete(NULL);
        return;
    }
    const int server = socket(AF_INET, SOCK_STREAM, IPPROTO_IP);
    if (server < 0) {
        reply_text("ERR TCP SOCKET");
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
    if (bind(server, (const struct sockaddr *)&address, sizeof(address)) != 0 ||
        listen(server, 1) != 0) {
        (void)close(server);
        reply_text("ERR TCP BIND");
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
        if (xSemaphoreTake(s_tx_mutex, portMAX_DELAY) == pdTRUE) {
            s_tcp_client = client;
            xSemaphoreGive(s_tx_mutex);
        }
        send_hello();
        char line[UART_LINE_MAX];
        size_t length = 0u;
        uint8_t buffer[64];
        for (;;) {
            const int received = recv(client, buffer, sizeof(buffer), 0);
            if (received <= 0) {
                break;
            }
            for (int i = 0; i < received; ++i) {
                feed_command_byte(line, &length, buffer[i]);
            }
        }
        if (xSemaphoreTake(s_tx_mutex, portMAX_DELAY) == pdTRUE) {
            s_tcp_client = -1;
            xSemaphoreGive(s_tx_mutex);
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
    s_tx_mutex = xSemaphoreCreateMutex();
    s_command_mutex = xSemaphoreCreateMutex();
    s_acquisition_drained = xSemaphoreCreateBinary();
    s_transmit_drained = xSemaphoreCreateBinary();
    s_drdy_queue = xQueueCreate(DRDY_EVENT_QUEUE_LENGTH, sizeof(drdy_event_t));
    if (s_tx_mutex == NULL || s_command_mutex == NULL ||
        s_acquisition_drained == NULL || s_transmit_drained == NULL ||
        s_drdy_queue == NULL) {
        abort();
    }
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

    ESP_LOGI(APP_TAG, "NEURONIC A0.5 BENCH ONLY - NO BODY CONNECTION");
    ESP_ERROR_CHECK(ads1299_init(s_sclk_hz));
    ESP_ERROR_CHECK(ads1299_set_boot_state());
    s_boot_time_us = esp_timer_get_time();

    int acquisition_core = 1;
#if defined(CONFIG_ESP_WIFI_TASK_CORE_ID) && CONFIG_ESP_WIFI_TASK_CORE_ID == 1
    acquisition_core = 0;
#endif
    check_task_result(xTaskCreatePinnedToCore(acquisition_task,
                                               "ads_acquire",
                                               4096,
                                               NULL,
                                               configMAX_PRIORITIES - 2,
                                               NULL,
                                               acquisition_core));
    check_task_result(xTaskCreate(transmit_task, "frame_tx", 4096, NULL, 5, NULL));
    check_task_result(xTaskCreate(stats_task, "stats", 3072, NULL, 4, NULL));
    check_task_result(xTaskCreate(uart_command_task, "uart_cmd", 3072, NULL, 6, NULL));
#if CONFIG_NEURONIC_WIFI_TCP
    check_task_result(xTaskCreate(tcp_server_task, "tcp_server", 6144, NULL, 5, NULL));
#endif
    send_hello();
}
