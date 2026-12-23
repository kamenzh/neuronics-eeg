/*
 * hal.h for the emulator (tools/qemu_session.py). The board is the model of test_host/sim. The core,
 * both CPUs, FreeRTOS, the tasks and the connection are the real ones. The peripherals of the chip
 * (capture, SPI, pins, Wi-Fi) are not: the emulator has none of them.
 *
 * Time is the time of the model. It runs SPEED times as fast as the clock on the wall, and slower
 * when the computer cannot keep up.
 */
#include "hal.h"

#include <stdlib.h>
#include <string.h>

#include "esp_intr_alloc.h"
#include "esp_task_wdt.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "hal/timer_ll.h"
#include "soc/interrupts.h"
#include "soc/timer_group_reg.h"

#include "../test_host/sim/sim_board.h"
#include "fast_off.h"

#define SPEED 4
#define BREATHE_TICKS 200u

const char *neu_hal_problem = "";

static sim_board_t s_board;
static neu_hal_t s_model;
static portMUX_TYPE s_lock = portMUX_INITIALIZER_UNLOCKED;
static uint64_t s_now;       /* model time for the other core */
static int64_t s_start_us;   /* wall clock at model time 0 */
static TickType_t s_slept;
static uint32_t s_fast_off_cycles; /* 0 = it did not run */

/* ---- The level 5 interrupt of fast_off.S, with memory words in place of the pins ---- */

static volatile uint32_t s_word[2];
volatile neu_fast_off_t neu_fast_off = {
    .write = {{(uint32_t)&s_word[0], 11}, {(uint32_t)&s_word[1], 22}, {TIMG_INT_CLR_TIMERS_REG(1), TIMG_T0_INT_CLR}},
};

/* A timer raises it inside a critical section: that must not hold it back. */
static bool fast_off_runs(void)
{
    if (esp_intr_alloc(ETS_TG1_T0_LEVEL_INTR_SOURCE, ESP_INTR_FLAG_LEVEL5 | ESP_INTR_FLAG_IRAM, NULL, NULL, NULL) != ESP_OK) {
        return false;
    }
    portMUX_TYPE lock = portMUX_INITIALIZER_UNLOCKED;
    timg_dev_t *const timer = TIMER_LL_GET_HW(1);
    const uint32_t before = esp_cpu_get_cycle_count();
    portENTER_CRITICAL(&lock);
    timer_ll_set_clock_source(1, 0, GPTIMER_CLK_SRC_DEFAULT);
    timer_ll_enable_clock(1, 0, true);
    timer_ll_set_clock_prescale(timer, 0, 80);
    timer_ll_set_count_direction(timer, 0, GPTIMER_COUNT_UP);
    timer_ll_set_reload_value(timer, 0, 0);
    timer_ll_trigger_soft_reload(timer, 0);
    timer_ll_set_alarm_value(timer, 0, 100);
    timer_ll_enable_alarm(timer, 0, true);
    timer_ll_enable_intr(timer, TIMER_LL_EVENT_ALARM(0), true);
    timer_ll_enable_counter(timer, 0, true);
    while (neu_fast_off.count == 0u && esp_cpu_get_cycle_count() - before < 24000000u) {
    }
    const bool inside = neu_fast_off.count == 1u;
    timer_ll_enable_counter(timer, 0, false);
    timer_ll_enable_intr(timer, TIMER_LL_EVENT_ALARM(0), false);
    portEXIT_CRITICAL(&lock);
    s_fast_off_cycles = neu_fast_off.cycles - before;
    return inside && s_word[0] == 11u && s_word[1] == 22u && neu_fast_off.count == 1u;
}

/* ---- Time ---- */

static void keep_pace(void)
{
    portENTER_CRITICAL(&s_lock);
    s_now = s_board.now_ticks;
    portEXIT_CRITICAL(&s_lock);
    const int64_t ahead = (int64_t)(s_board.now_ticks / NEU_TICKS_PER_US) / SPEED - (esp_timer_get_time() - s_start_us);
    if (ahead < -100000) {
        s_start_us -= ahead; /* too slow: the model takes its time */
    } else if (ahead >= 2000) {
        vTaskDelay((TickType_t)(ahead / 1000));
        s_slept = xTaskGetTickCount();
    }
}

uint64_t neu_hal_now(void)
{
    portENTER_CRITICAL(&s_lock);
    const uint64_t now = s_now;
    portEXIT_CRITICAL(&s_lock);
    return now;
}

void neu_hal_breathe(void)
{
    if (xTaskGetTickCount() - s_slept > BREATHE_TICKS) {
        vTaskDelay(2);
        s_slept = xTaskGetTickCount();
    }
}

static void delay_us(void *ctx, uint32_t us)
{
    s_model.delay_us(ctx, us);
    keep_pace();
}

static bool capture_wait(void *ctx, neu_edge_event_t *event, uint32_t timeout_us)
{
    const bool got = s_model.capture_wait(ctx, event, timeout_us);
    keep_pace();
    return got;
}

static void new_board(bool two)
{
    sim_config_t config;
    sim_config_default(&config);
    config.has_expansion = two;
    config.initial_ticks = s_board.now_ticks;
    sim_board_init(&s_board, &config);
}

bool neu_hal_boot(neu_hal_t *hal)
{
    if (!fast_off_runs()) {
        neu_hal_problem = "the level 5 interrupt does not run";
        return false;
    }
    new_board(true);
    sim_board_hal(&s_board, &s_model);
    s_start_us = esp_timer_get_time();
    *hal = s_model;
    hal->delay_us = delay_us;
    hal->capture_wait = capture_wait;
    return true;
}

void neu_hal_self_test(hal_self_test_t *result)
{
    memset(result, 0, sizeof(*result)); /* HAL_NOT_TESTED: the emulator has none of it */
    result->fast_off = HAL_OK; /* else the start would have failed */
    result->fast_off_ns = s_fast_off_cycles;
}

hal_report_t neu_hal_report(void) { return (hal_report_t){0}; }

/* ---- Lines of the test script ---- */

/* Goes a little over the end of the stack. The emulator has no watchpoint, so the check at the next
 * task switch must find it. The chip has both. */
static int use_stack(int n)
{
    volatile char big[128];
    big[0] = (char)n;
    if ((uint8_t *)big > pxTaskGetStackStart(NULL)) {
        return use_stack(n + 1) + big[0];
    }
    vTaskDelay(1);
    return big[0];
}

static volatile uint32_t s_bad_address = 4;

bool neu_hal_line(const char *line, size_t length)
{
    char text[32] = "";
    if (length < 5u || length >= sizeof(text) || memcmp(line, "QEMU ", 5) != 0) {
        return false;
    }
    memcpy(text, line + 5, length - 5u);
    if (strcmp(text, "RUN_OK") == 0) {
        const sim_fault_t fault = {.at_ticks = s_board.now_ticks, .duration_ticks = 100000u * NEU_TICKS_PER_US,
                                   .kind = SIM_FAULT_RUN_OK_WIRE_OPEN};
        (void)sim_board_schedule_fault(&s_board, &fault);
    } else if (strcmp(text, "ONE BOARD") == 0) { /* only in state OFF */
        new_board(false);
    } else if (strcmp(text, "ABORT") == 0) {
        abort();
    } else if (strcmp(text, "STACK") == 0) {
        (void)use_stack(0);
    } else if (strcmp(text, "ADDRESS") == 0) {
        *(volatile int *)s_bad_address = 1;
    } else if (strcmp(text, "WATCHDOG") == 0) {
        /* The emulator does not run the watchdogs. This takes the way of task_wdt_isr(). */
        esp_task_wdt_isr_user_handler();
        abort();
    } else if (strcmp(text, "BREAK") == 0) { /* a debug exception goes to panicHandler, as the interrupt watchdog does */
        __asm__ volatile("break 1, 15");
    }
    return true;
}
