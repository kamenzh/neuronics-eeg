/*
 * neu_hal_t on the ESP32-S3: pins, time stamps, the RUN_OK shut-off and SPI. Not run on hardware
 * yet. Every statement about ESP-IDF was read in the source of v5.5.7. Paths are in components/.
 *
 * Everything here runs on core 1. The file is in RAM (linker.lf), so it works while the flash is
 * busy.
 */
#include "hal.h"

#include <string.h>

#include <xtensa/xtruntime.h>

#include "driver/mcpwm_cap.h"
#include "driver/spi_master.h"
#include "esp_attr.h"
#include "esp_cpu.h"
#include "esp_intr_alloc.h"
#include "esp_private/spi_common_internal.h"
#include "esp_private/systimer.h"
#include "esp_rom_gpio.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "hal/mcpwm_ll.h"
#include "hal/spi_ll.h"
#include "hal/systimer_hal.h"
#include "soc/gpio_sig_map.h"
#include "soc/interrupts.h"
#include "soc/systimer_struct.h"

#include "fast_off.h"
#include "neu_limits.h"
#include "neu_protocol.h"
#include "neu_queue.h"
#include "safe_pins.h"

#define CPU_MHZ CONFIG_ESP_DEFAULT_CPU_FREQ_MHZ
#define CYCLES_PER_TICK (CPU_MHZ / NEU_TICKS_PER_US)
#define RUN_OK_BIT (1u << NEU_GPIO_RUN_OK)
#define ALL_EDGES ((1u << NEU_EDGE_COUNT) - 1u)
#define SPIN_LIMIT_US 1000u   /* shorter waits do not leave the CPU */
#define BREATHE_TICKS 200u

_Static_assert(CPU_MHZ == 240 && configTICK_RATE_HZ == 1000, "times below");
_Static_assert(offsetof(neu_fast_off_t, cycles) == 8 && offsetof(neu_fast_off_t, count) == 12 &&
               offsetof(neu_fast_off_t, write) == 16, "fast_off.S uses these numbers");

const char *neu_hal_problem = "";

/* ---- State. All of it is static: nothing is allocated after the start. ---- */

DRAM_ATTR volatile neu_fast_off_t neu_fast_off = {
    .write = {{GPIO_OUT_W1TC_REG, 1u << NEU_GPIO_START}, /* START first, SPEC F1 */
              {GPIO_OUT_W1TC_REG, 1u << NEU_GPIO_IF_EN},
              {GPIO_STATUS_W1TC_REG, RUN_OK_BIT}},
};
static uint32_t s_off_seen;          /* neu_fast_off.count when RUN_OK was armed */
static volatile bool s_fault;
static volatile uint64_t s_fault_ticks;
static neu_edges_t s_edges;
static uint32_t s_capture_offset;    /* capture counter minus low half of neu_hal_now() */
/* Ready from the first instruction: sending needs the time even if neu_hal_boot() was never reached. esp_timer
 * has opened the clock gate of this timer before app_main. */
static systimer_hal_context_t s_timer = {.dev = &SYSTIMER};
static TaskHandle_t s_task;
static volatile bool s_sleeping;     /* the task waits for an edge */
static TickType_t s_slept;           /* last time when the idle task could run */
static hal_report_t s_report;
static mcpwm_cap_channel_handle_t s_channels[NEU_EDGE_COUNT];

/* ---- Time ---- */

/* The system timer counts 16 MHz from the 40 MHz crystal, the capture timer 80 MHz from the PLL
 * that is locked to the same crystal. So 1 count = exactly 5 ticks, for ever. The timer has 52
 * bits. systimer_hal is in RAM (hal/linker.lf) and may be used on both cores and in interrupts. */
uint64_t neu_hal_now(void)
{
    return systimer_hal_get_counter_value(&s_timer, SYSTIMER_COUNTER_ESPTIMER) * 5u;
}

static uint64_t now_ticks(void *ctx)
{
    (void)ctx;
    return neu_hal_now();
}

static mcpwm_dev_t *const s_mcpwm = MCPWM_LL_GET_HW(0);

/* Right for an interrupt that is up to 26 s late, also over the overflow after 53.7 s. */
NEU_ALWAYS_INLINE uint64_t captured_ticks(unsigned channel, uint64_t now)
{
    return neu_extend32(now, mcpwm_ll_capture_get_value(s_mcpwm, (int)channel) - s_capture_offset);
}

/* Puts both clocks side by side with a capture made by software. The best of 16 tries counts. Its
 * error is at most half of the time around it, well below 1 us, and constant. It moves neu_hal_now()
 * against the edges, but never two edges against each other. */
static uint32_t find_offset(uint32_t *error)
{
    uint32_t offset = 0;
    *error = UINT32_MAX;
    for (unsigned i = 0; i < 16u; ++i) {
        const unsigned level = XTOS_SET_INTLEVEL(5);
        const uint64_t before = neu_hal_now();
        mcpwm_ll_trigger_soft_capture(s_mcpwm, 0);
        const uint64_t after = neu_hal_now();
        XTOS_RESTORE_INTLEVEL(level);
        const uint32_t width = (uint32_t)(after - before);
        if (width < *error) {
            *error = width;
            offset = mcpwm_ll_capture_get_value(s_mcpwm, 0) - (uint32_t)(before + width / 2u);
        }
    }
    mcpwm_ll_intr_clear_status(s_mcpwm, MCPWM_LL_EVENT_CAPTURE(0));
    return offset;
}

/* ---- Edges ---- */

/* Level 3 on core 1. The level 5 interrupt has already switched off when RUN_OK fell. This one
 * does it again in case the other never came, and adds the hardware time stamp. */
static void capture_isr(void *unused)
{
    (void)unused;
    const uint32_t status = mcpwm_ll_intr_get_status(s_mcpwm);
    if ((status & MCPWM_LL_EVENT_CAPTURE(NEU_EDGE_RUN_OK_FALL)) != 0u) {
        gpio_ll_set_level(&GPIO, NEU_GPIO_START, 0);
        gpio_ll_set_level(&GPIO, NEU_GPIO_IF_EN, 0);
    }
    mcpwm_ll_intr_clear_status(s_mcpwm, status);
    const uint32_t cycles = esp_cpu_get_cycle_count();
    const uint64_t now = neu_hal_now();

    uint64_t ticks[NEU_EDGE_COUNT] = {0};
    uint32_t left = 0;
    for (unsigned i = 0; i < NEU_EDGE_COUNT; ++i) {
        if ((status & MCPWM_LL_EVENT_CAPTURE(i)) != 0u) {
            ticks[i] = captured_ticks(i, now);
            left |= 1u << i;
        }
    }
    while (left != 0u) { /* oldest first */
        unsigned first = NEU_EDGE_COUNT;
        for (unsigned i = 0; i < NEU_EDGE_COUNT; ++i) {
            if ((left >> i & 1u) != 0u && (first == NEU_EDGE_COUNT || ticks[i] < ticks[first])) {
                first = i;
            }
        }
        left &= ~(1u << first);
        if (!neu_edges_put(&s_edges, (neu_edge_t)first, ticks[first])) {
            continue;
        }
        if (first == NEU_EDGE_RUN_OK_FALL) {
            /* IF_EN went low at neu_fast_off.cycles. Without the fast interrupt: just now. */
            const bool fast = neu_fast_off.count != s_off_seen;
            const uint64_t off = fast ? now - (cycles - neu_fast_off.cycles) / CYCLES_PER_TICK : now;
            s_report.run_ok_off_ns = off > ticks[first] ? (uint32_t)(off - ticks[first]) * 25u / 2u : 1u;
            if (s_report.run_ok_off_ns > s_report.run_ok_late_ns) {
                s_report.run_ok_late_ns = s_report.run_ok_off_ns;
            }
            if (!s_fault) {
                s_fault_ticks = ticks[first];
                s_fault = true;
            }
        } else if (now > ticks[first] && now - ticks[first] > s_report.edge_late_ticks) {
            s_report.edge_late_ticks = (uint32_t)(now - ticks[first]);
        }
    }
    if (s_sleeping) {
        BaseType_t woken = pdFALSE;
        vTaskNotifyGiveFromISR(s_task, &woken);
        portYIELD_FROM_ISR(woken);
    }
}

static uint32_t events_of(uint32_t mask)
{
    uint32_t events = 0;
    for (unsigned i = 0; i < NEU_EDGE_COUNT; ++i) {
        events |= (mask >> i & 1u) != 0u ? MCPWM_LL_EVENT_CAPTURE(i) : 0u;
    }
    return events;
}

static void capture_disarm(void *ctx, uint32_t mask)
{
    (void)ctx;
    if ((mask >> NEU_EDGE_RUN_OK_FALL & 1u) != 0u) {
        gpio_ll_intr_disable(&GPIO, NEU_GPIO_RUN_OK);
    }
    mcpwm_ll_intr_enable(s_mcpwm, events_of(mask), false); /* the interrupt never writes this register */
    neu_edges_disarm(&s_edges, mask);
}

static void capture_arm(void *ctx, uint32_t mask)
{
    capture_disarm(ctx, mask);
    mcpwm_ll_intr_clear_status(s_mcpwm, events_of(mask));
    neu_edges_arm(&s_edges, mask, neu_hal_now());
    mcpwm_ll_intr_enable(s_mcpwm, events_of(mask), true);
    if ((mask >> NEU_EDGE_RUN_OK_FALL & 1u) != 0u) {
        s_off_seen = neu_fast_off.count;
        gpio_ll_clear_intr_status(&GPIO, RUN_OK_BIT);
        gpio_ll_intr_enable_on_core(&GPIO, 1, NEU_GPIO_RUN_OK);
    }
}

static bool capture_pop(void *ctx, neu_edge_event_t *event)
{
    (void)ctx;
    return neu_edges_pop(&s_edges, event);
}

static uint32_t capture_lost(void *ctx, neu_edge_t source)
{
    (void)ctx;
    return neu_edges_lost(&s_edges, source);
}

/* ---- Waiting ---- */

static void spin_us(uint32_t us) /* at most 17 s */
{
    const uint32_t start = esp_cpu_get_cycle_count();
    while (esp_cpu_get_cycle_count() - start < us * CPU_MHZ) {
    }
}

/* Not before the time has passed. From 1 ms on the task sleeps, and then it can be up to 1 ms
 * longer: the core uses such pauses only where longer does no harm. */
static void delay_us(void *ctx, uint32_t us)
{
    (void)ctx;
    if (us < SPIN_LIMIT_US) {
        spin_us(us);
        return;
    }
    vTaskDelay((us + 999u) / 1000u + 1u); /* n ticks last between n-1 and n ms */
    s_slept = xTaskGetTickCount();
}

/* Sleeps while more than 2 ms are left. An edge wakes the task at once, by its interrupt and not
 * by the 1 ms tick. The last part is waited for with the CPU, so the end is exact. While recording
 * about 2 to 3 ms of every 4 ms are left for the idle task and its watchdog. */
static bool capture_wait(void *ctx, neu_edge_event_t *event, uint32_t timeout_us)
{
    const uint64_t end = neu_hal_now() + (uint64_t)timeout_us * NEU_TICKS_PER_US;
    for (;;) {
        if (capture_pop(ctx, event)) {
            return true;
        }
        const uint64_t now = neu_hal_now();
        if (now >= end) {
            return false;
        }
        const uint32_t ms = (uint32_t)((end - now) / (1000u * NEU_TICKS_PER_US));
        if (ms < 2u) {
            continue;
        }
        (void)ulTaskNotifyTake(pdTRUE, 0); /* forget old ones */
        s_sleeping = true;
        if (!capture_pop(ctx, event)) { /* an edge just before s_sleeping gave no signal */
            (void)ulTaskNotifyTake(pdTRUE, ms - 1u);
            s_sleeping = false;
            s_slept = xTaskGetTickCount();
            continue;
        }
        s_sleeping = false;
        return true;
    }
}

void neu_hal_breathe(void)
{
    if (xTaskGetTickCount() - s_slept > BREATHE_TICKS) {
        vTaskDelay(2);
        s_slept = xTaskGetTickCount();
    }
}

/* ---- Pins and the latch ---- */

static DRAM_ATTR const uint8_t gpio_of[NEU_PIN_COUNT] = {
    [NEU_PIN_IF_EN] = NEU_GPIO_IF_EN, [NEU_PIN_CS1_N] = NEU_GPIO_CS1_N, [NEU_PIN_CS2_N] = NEU_GPIO_CS2_N,
    [NEU_PIN_RESET_N] = NEU_GPIO_RESET_N, [NEU_PIN_PWDN_N] = NEU_GPIO_PWDN_N, [NEU_PIN_START] = NEU_GPIO_START,
    [NEU_PIN_RUN_OK] = NEU_GPIO_RUN_OK, [NEU_PIN_DRDY1_N] = NEU_GPIO_DRDY1_N, [NEU_PIN_DRDY2_N] = NEU_GPIO_DRDY2_N,
};

NEU_ALWAYS_INLINE bool run_ok_fell(void)
{
    return s_fault || neu_fast_off.count != s_off_seen;
}

static void pin_write(void *ctx, neu_pin_t pin, bool level)
{
    (void)ctx;
    if ((unsigned)pin > NEU_PIN_START) {
        return; /* inputs */
    }
    if (!level || (pin != NEU_PIN_IF_EN && pin != NEU_PIN_START)) {
        gpio_ll_set_level(&GPIO, gpio_of[pin], level);
        return;
    }
    /* No interrupt at all between the look at the latch and the write, for some 20 instructions.
     * Otherwise RUN_OK could fall in between, and this write would switch IF_EN on again. */
    const unsigned before = XTOS_SET_INTLEVEL(5);
    if (!run_ok_fell()) {
        gpio_ll_set_level(&GPIO, gpio_of[pin], 1);
    }
    XTOS_RESTORE_INTLEVEL(before);
}

static bool pin_read(void *ctx, neu_pin_t pin)
{
    (void)ctx;
    return (unsigned)pin < NEU_PIN_COUNT && gpio_ll_get_level(&GPIO, gpio_of[pin]) != 0;
}

static bool fault_latched(void *ctx, uint64_t *ticks)
{
    (void)ctx;
    if (!run_ok_fell()) {
        return false;
    }
    /* The fast interrupt came, the time stamp follows within some microseconds. */
    for (unsigned i = 0; i < 5u && !s_fault; ++i) {
        spin_us(1);
    }
    if (!s_fault) { /* the pulse was too short for the capture hardware */
        s_fault_ticks = neu_hal_now();
        s_fault = true;
    }
    *ticks = s_fault_ticks;
    return true;
}

static void fault_clear(void *ctx)
{
    (void)ctx;
    s_off_seen = neu_fast_off.count;
    s_fault = false;
}

/* ---- SPI ----
 * The driver of ESP-IDF sets the hardware up once and then owns nothing any more: this file starts
 * every transfer itself. So the latch can be checked one instruction before the start, and the
 * time limit is ours. The registers are those that the driver uses for a polling transfer without
 * DMA (hal/spi_hal_iram.c: spi_hal_setup_trans, spi_hal_push_tx_buffer, spi_hal_user_start).
 *
 * No clock edge while IF_EN is high except in a transfer: SCLK only moves after cmd.usr = 1
 * (spi_ll_user_start), and that is written in one place below. The other registers, also the mode,
 * are taken over by cmd.update without a clock. SCLK rests low in mode 0 and in mode 1
 * (ck_idle_edge = 0 in both, hal/esp32s3/include/hal/spi_ll.h). */

static spi_dev_t *const s_spi = SPI_LL_GET_HW(SPI2_HOST);

static neu_hal_err_t transfer(const uint8_t *tx, uint8_t *rx, size_t length, uint8_t mode, bool board)
{
    uint32_t words[(2u + NEU_REG_COUNT + 3u) / 4u] = {0};
    if (length == 0u || length > sizeof(words)) {
        return NEU_HAL_ERR_SPI;
    }
    if (spi_ll_get_running_cmd(s_spi) != 0u) {
        return NEU_HAL_ERR_SPI; /* the last one never ended */
    }
    memcpy(words, tx, length);
    spi_ll_master_set_mode(s_spi, mode);
    spi_ll_set_mosi_bitlen(s_spi, length * 8u); /* same register for both directions */
    spi_ll_write_buffer(s_spi, (const uint8_t *)words, length * 8u);
    spi_ll_clear_int_stat(s_spi);
    spi_ll_apply_config(s_spi);

    const unsigned before = XTOS_SET_INTLEVEL(5);
    if (board && (run_ok_fell() || (GPIO.out >> NEU_GPIO_IF_EN & 1u) == 0u)) {
        XTOS_RESTORE_INTLEVEL(before);
        return NEU_HAL_ERR_STATE;
    }
    spi_ll_user_start(s_spi);
    XTOS_RESTORE_INTLEVEL(before);

    const uint32_t start = esp_cpu_get_cycle_count();
    const uint32_t limit = ((uint32_t)length * 8u + 50u) * CPU_MHZ;
    while (!spi_ll_usr_is_done(s_spi)) {
        if (esp_cpu_get_cycle_count() - start > limit) {
            return NEU_HAL_ERR_TIMEOUT;
        }
    }
    spi_ll_read_buffer(s_spi, (uint8_t *)words, length * 8u);
    memcpy(rx, words, length);
    return NEU_HAL_OK;
}

static neu_hal_err_t spi_transfer(void *ctx, const uint8_t *tx, uint8_t *rx, size_t length, neu_sample_point_t point)
{
    (void)ctx;
    if (point == NEU_SAMPLE_HALF_CLOCK_LATER) {
        return transfer(tx, rx, length, 1, true);
    }
    /* SPEC B2, only for RREG of one register: both opcodes in mode 1, the answer byte in mode 0.
     * The hardware samples half a clock late in every mode, and in mode 0 that is the falling
     * edge. MOSI is 0 all the time in the last byte. */
    if (length != 3u) {
        return NEU_HAL_ERR_SPI;
    }
    const neu_hal_err_t error = transfer(tx, rx, 2, 1, true);
    return error != NEU_HAL_OK ? error : transfer(tx + 2, rx + 2, 1, 0, true);
}

/* SCLK and MOSI: from the SPI hardware, or low from the output register. */
static void spi_connect(bool connect)
{
    if (connect) {
        esp_rom_gpio_connect_out_signal(NEU_GPIO_SCLK, FSPICLK_OUT_IDX, false, false);
        esp_rom_gpio_connect_out_signal(NEU_GPIO_MOSI, FSPID_OUT_IDX, false, false);
        esp_rom_gpio_connect_in_signal(NEU_GPIO_MISO, FSPIQ_IN_IDX, false);
    } else {
        gpio_ll_matrix_out_default(&GPIO, NEU_GPIO_SCLK);
        gpio_ll_matrix_out_default(&GPIO, NEU_GPIO_MOSI);
    }
}

/* Runs a transfer inside the chip: the pins rest low, and MISO is a fixed 1 or 0. */
static bool spi_inside(uint32_t *us)
{
    static const uint8_t pattern[26] = {0xA5, 0x5A, 0xFF, 0x00, 0x0F};
    uint8_t got[26];
    bool good = true;
    spi_connect(false);
    for (unsigned high = 0; high < 2u; ++high) {
        esp_rom_gpio_connect_in_signal(high != 0u ? GPIO_MATRIX_CONST_ONE_INPUT : GPIO_MATRIX_CONST_ZERO_INPUT,
                                       FSPIQ_IN_IDX, false);
        const uint32_t start = esp_cpu_get_cycle_count();
        good = transfer(pattern, got, sizeof(got), 1, false) == NEU_HAL_OK && good;
        *us = (esp_cpu_get_cycle_count() - start) / CPU_MHZ;
        for (unsigned i = 0; i < sizeof(got); ++i) {
            good = good && got[i] == (high != 0u ? 0xFFu : 0x00u);
        }
        good = good && *us >= 207u && *us < 230u; /* 208 bits at 1 MHz */
    }
    spi_connect(true);
    return good;
}

static bool spi_start(void)
{
    /* spi_bus_initialize connects the pins at once, before the hardware is set up. IF_EN is low
     * then, so no edge can reach a board, and the pins go back to low right after it. */
    const spi_bus_config_t bus = {
        .mosi_io_num = NEU_GPIO_MOSI, .miso_io_num = NEU_GPIO_MISO, .sclk_io_num = NEU_GPIO_SCLK,
        .quadwp_io_num = -1, .quadhd_io_num = -1, .data4_io_num = -1, .data5_io_num = -1,
        .data6_io_num = -1, .data7_io_num = -1, .max_transfer_sz = 64,
        .flags = SPICOMMON_BUSFLAG_MASTER, .isr_cpu_id = ESP_INTR_CPU_AFFINITY_1,
    };
    const spi_device_interface_config_t device = {
        .mode = 1, .clock_speed_hz = NEU_SPI_HZ, .spics_io_num = -1, .queue_size = 1,
    };
    spi_device_handle_t handle;
    if (spi_bus_initialize(SPI2_HOST, &bus, SPI_DMA_DISABLED) != ESP_OK) {
        return false;
    }
    spi_connect(false);
    /* The driver makes MISO an output of the quad mode, too (gpspi/spi_common.c). It would only
     * drive in dual or quad transfers, but it must never. */
    gpio_ll_output_disable(&GPIO, NEU_GPIO_MISO);
    gpio_ll_matrix_out_default(&GPIO, NEU_GPIO_MISO);
    gpio_ll_pulldown_en(&GPIO, NEU_GPIO_MISO);
    gpio_ll_set_drive_capability(&GPIO, NEU_GPIO_SCLK, GPIO_DRIVE_CAP_0);
    gpio_ll_set_drive_capability(&GPIO, NEU_GPIO_MOSI, GPIO_DRIVE_CAP_0);

    /* One transfer by the driver sets every register for mode 1 without DMA. The bus stays ours. */
    WORD_ALIGNED_ATTR uint8_t tx[28] = {0};
    WORD_ALIGNED_ATTR uint8_t rx[28];
    spi_transaction_t first = {.length = 26u * 8u, .tx_buffer = tx, .rx_buffer = rx};
    if (spi_bus_add_device(SPI2_HOST, &device, &handle) != ESP_OK ||
        spi_device_acquire_bus(handle, portMAX_DELAY) != ESP_OK ||
        spi_device_polling_transmit(handle, &first) != ESP_OK) {
        return false;
    }
    uint32_t us = 0;
    return spi_inside(&us);
}

/* ---- Start ---- */

static bool capture_start(void)
{
    static const int gpio[NEU_EDGE_COUNT] = {NEU_GPIO_DRDY1_N, NEU_GPIO_DRDY2_N, NEU_GPIO_RUN_OK};
    const mcpwm_capture_timer_config_t timer_config = {.group_id = 0, .clk_src = MCPWM_CAPTURE_CLK_SRC_APB};
    mcpwm_cap_timer_handle_t timer;
    uint32_t hz = 0;
    if (mcpwm_new_capture_timer(&timer_config, &timer) != ESP_OK ||
        mcpwm_capture_timer_get_resolution(timer, &hz) != ESP_OK || hz != NEU_TICKS_PER_US * 1000000u) {
        return false;
    }
    /* The driver gives channel 0, 1, 2 in this order (mcpwm_cap.c). Without pull_down = true it
     * would switch the pull-down of the pin off. */
    for (unsigned i = 0; i < NEU_EDGE_COUNT; ++i) {
        const mcpwm_capture_channel_config_t config = {
            .gpio_num = gpio[i], .prescale = 1, .flags = {.neg_edge = true, .pull_down = true},
        };
        if (mcpwm_new_capture_channel(timer, &config, &s_channels[i]) != ESP_OK ||
            mcpwm_capture_channel_enable(s_channels[i]) != ESP_OK) {
            return false;
        }
    }
    if (mcpwm_capture_timer_enable(timer) != ESP_OK || mcpwm_capture_timer_start(timer) != ESP_OK) {
        return false;
    }
    mcpwm_ll_intr_enable(s_mcpwm, UINT32_MAX, false);
    mcpwm_ll_intr_clear_status(s_mcpwm, UINT32_MAX);
    uint32_t error = 0;
    s_capture_offset = find_offset(&error);
    if (error > 10u * NEU_TICKS_PER_US) {
        return false;
    }
    gpio_ll_intr_disable(&GPIO, NEU_GPIO_RUN_OK);
    gpio_ll_set_intr_type(&GPIO, NEU_GPIO_RUN_OK, GPIO_INTR_NEGEDGE);
    gpio_ll_clear_intr_status(&GPIO, RUN_OK_BIT);
    return esp_intr_alloc(ETS_PWM0_INTR_SOURCE, ESP_INTR_FLAG_LEVEL3 | ESP_INTR_FLAG_IRAM, capture_isr, NULL,
                          NULL) == ESP_OK &&
           /* Levels above 3 take no C function (esp_hw_support/intr_alloc.c): fast_off.S is linked in. */
           esp_intr_alloc(ETS_GPIO_INTR_SOURCE, ESP_INTR_FLAG_LEVEL5 | ESP_INTR_FLAG_IRAM, NULL, NULL, NULL) == ESP_OK;
}

bool neu_hal_boot(neu_hal_t *hal)
{
    neu_pins_all_safe();
    s_task = xTaskGetCurrentTaskHandle();
    if (xPortGetCoreID() != 1) {
        neu_hal_problem = "sampling task is not on core 1";
        return false;
    }
    if (!capture_start()) {
        neu_hal_problem = "capture hardware does not start";
        return false;
    }
    if (!spi_start()) {
        neu_hal_problem = "SPI hardware does not work";
        return false;
    }
    *hal = (neu_hal_t){
        .now_ticks = now_ticks, .delay_us = delay_us, .pin_write = pin_write, .pin_read = pin_read,
        .spi_transfer = spi_transfer, .capture_arm = capture_arm, .capture_disarm = capture_disarm,
        .capture_pop = capture_pop, .capture_wait = capture_wait, .capture_lost = capture_lost,
        .fault_latched = fault_latched, .fault_clear = fault_clear,
    };
    return true;
}

hal_report_t neu_hal_report(void) { return s_report; }

bool neu_hal_line(const char *line, size_t length)
{
    (void)line;
    (void)length;
    return false;
}

/* ---- Self-test, state OFF. No pin moves. ---- */

static bool pins_are_safe(void)
{
    static const struct { uint8_t gpio, level; } out[] = {
        {NEU_GPIO_IF_EN, 0}, {NEU_GPIO_START, 0}, {NEU_GPIO_RESET_N, 0}, {NEU_GPIO_PWDN_N, 0},
        {NEU_GPIO_CS1_N, 1}, {NEU_GPIO_CS2_N, 1}, {NEU_GPIO_SCLK, 0}, {NEU_GPIO_MOSI, 0},
    };
    bool good = true;
    for (unsigned i = 0; i < sizeof(out) / sizeof(out[0]); ++i) {
        gpio_drive_cap_t drive = GPIO_DRIVE_CAP_MAX;
        gpio_ll_get_drive_capability(&GPIO, out[i].gpio, &drive);
        gpio_ll_input_enable(&GPIO, out[i].gpio); /* so that the real level of the pin can be read */
        esp_rom_delay_us(1);
        good = good && gpio_ll_get_level(&GPIO, out[i].gpio) == out[i].level &&
               (GPIO.enable >> out[i].gpio & 1u) != 0u && drive == GPIO_DRIVE_CAP_0;
        gpio_ll_input_disable(&GPIO, out[i].gpio);
    }
    const uint32_t inputs = 1u << NEU_GPIO_RUN_OK | 1u << NEU_GPIO_DRDY1_N | 1u << NEU_GPIO_DRDY2_N | 1u << NEU_GPIO_MISO;
    return good && (GPIO.enable & inputs) == 0u;
}

void neu_hal_self_test(hal_self_test_t *r)
{
    static const uint8_t signal[NEU_EDGE_COUNT] = {PWM0_CAP0_IN_IDX, PWM0_CAP1_IN_IDX, PWM0_CAP2_IN_IDX};
    static const uint8_t gpio[NEU_EDGE_COUNT] = {NEU_GPIO_DRDY1_N, NEU_GPIO_DRDY2_N, NEU_GPIO_RUN_OK};
    memset(r, 0, sizeof(*r));
    r->pins = pins_are_safe() ? HAL_OK : HAL_FAIL;
    r->run_ok = gpio_ll_get_level(&GPIO, NEU_GPIO_RUN_OK) == 0 ? HAL_OK : HAL_FAIL;

    /* The two clocks may not have moved against each other since the start. */
    uint32_t error = 0;
    const int32_t moved = (int32_t)(find_offset(&error) - s_capture_offset);
    r->clock = moved >= -80 && moved <= 80 ? HAL_OK : HAL_FAIL;

    /* A falling edge on every capture input, made in the GPIO matrix. The pads are disconnected
     * from the capture meanwhile. The whole way is used: hardware, interrupt, queue. */
    for (unsigned i = 0; i < NEU_EDGE_COUNT; ++i) {
        esp_rom_gpio_connect_in_signal(GPIO_MATRIX_CONST_ONE_INPUT, signal[i], false);
    }
    spin_us(5);
    capture_arm(NULL, ALL_EDGES);
    r->capture = HAL_OK;
    for (unsigned i = 0; i < NEU_EDGE_COUNT; ++i) {
        const uint64_t before = neu_hal_now();
        esp_rom_gpio_connect_in_signal(GPIO_MATRIX_CONST_ZERO_INPUT, signal[i], false);
        const uint64_t after = neu_hal_now();
        neu_edge_event_t event;
        if (!capture_wait(NULL, &event, 3000) || event.source != (neu_edge_t)i) {
            r->capture = HAL_FAIL;
            break;
        }
        const uint64_t wrong = event.ticks < before ? before - event.ticks : event.ticks > after ? event.ticks - after : 0u;
        r->capture_error_ticks = wrong > r->capture_error_ticks ? (uint32_t)wrong : r->capture_error_ticks;
        r->capture = wrong > 2u * NEU_TICKS_PER_US ? HAL_FAIL : r->capture;
    }
    uint64_t ticks = 0;
    if (r->capture == HAL_OK && !fault_latched(NULL, &ticks)) {
        r->capture = HAL_FAIL; /* the fall of RUN_OK must be latched */
    }
    capture_disarm(NULL, ALL_EDGES);
    for (unsigned i = 0; i < NEU_EDGE_COUNT; ++i) {
        esp_rom_gpio_connect_in_signal(gpio[i], signal[i], false);
    }

    /* The level 5 interrupt, raised by software in the GPIO block. IF_EN is low and stays low. If
     * it does not come this proves nothing, because only a real edge is what counts. */
    const uint32_t count = neu_fast_off.count;
    gpio_ll_clear_intr_status(&GPIO, RUN_OK_BIT);
    gpio_ll_intr_enable_on_core(&GPIO, 1, NEU_GPIO_RUN_OK);
    const uint32_t start = esp_cpu_get_cycle_count();
    GPIO.status_w1ts = RUN_OK_BIT;
    spin_us(20);
    gpio_ll_intr_disable(&GPIO, NEU_GPIO_RUN_OK);
    gpio_ll_clear_intr_status(&GPIO, RUN_OK_BIT);
    if (neu_fast_off.count != count) {
        r->fast_off = HAL_OK;
        r->fast_off_ns = (neu_fast_off.cycles - start) * 1000u / CPU_MHZ;
    }
    fault_clear(NULL);
    s_report = (hal_report_t){0}; /* the edges above are no real ones */

    r->spi = spi_inside(&r->spi_us) ? HAL_OK : HAL_FAIL;
    mcpwm_ll_intr_clear_status(s_mcpwm, UINT32_MAX);
}
