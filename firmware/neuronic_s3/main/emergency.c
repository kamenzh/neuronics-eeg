/*
 * IF_EN and START go low before the chip restarts, whatever the reason (SPEC P5). Not run on
 * hardware yet. This file is in RAM (linker.lf). What forces it, read in ESP-IDF v5.5.7:
 *
 *  panicHandler              interrupt watchdog, cache error, debug exceptions, and the level 4
 *                            handler (esp_system/port/soc/esp32s3/highint_hdl.S)
 *  xt_unhandled_exception    every other exception: abort(), failed assert, bad address, illegal
 *                            instruction, end-of-stack watchpoint, stack canary, and the task
 *                            watchdog with panic (esp_system/task_wdt/task_wdt.c)
 *  esp_task_wdt_isr_user_handler   task watchdog, some microseconds earlier
 *  brown-out callback        before the restart that the brown-out interrupt makes
 *  esp_restart               before all shutdown handlers. A handler of our own would come too
 *                            late: Wi-Fi registers one, and the newest runs first (esp_system.c)
 *
 * The functions of ESP-IDF are wrapped by the linker (--wrap in CMakeLists.txt). No code runs at all
 * when the RTC watchdog, a clock glitch, EN or a loss of power resets the chip. Then the reset
 * itself makes the pins inputs, and the resistors on the board pull IF_EN low.
 */
#include "emergency.h"

#include <string.h>

#include "esp_attr.h"
#include "esp_brownout.h"
#include "esp_system.h"
#include "esp_task_wdt.h"

#if CONFIG_NEU_QEMU
#define neu_pins_emergency() ((void)0) /* no pins on the emulator */
#else
#include "safe_pins.h"
#endif

void __real_panicHandler(void *frame);
void __real_xt_unhandled_exception(void *frame);
void __wrap_panicHandler(void *frame);
void __wrap_xt_unhandled_exception(void *frame);
void __real_esp_restart(void) __attribute__((noreturn));
void __wrap_esp_restart(void) __attribute__((noreturn));

/* Kept in the RTC memory over a restart: which ways were taken. */
#define MAGIC 0x4E455500u
enum { PANIC = 1, EXCEPTION = 2, WATCHDOG = 4, RESTART = 8, OTHER = 16 };
static RTC_NOINIT_ATTR uint32_t s_ways;
static char s_last[80];

static inline __attribute__((always_inline)) void off(uint32_t way)
{
    neu_pins_emergency();
    s_ways |= way;
}

void emergency_off(void)
{
    off(OTHER);
}

void __wrap_panicHandler(void *frame)
{
    off(PANIC);
    __real_panicHandler(frame);
}

void __wrap_xt_unhandled_exception(void *frame)
{
    off(EXCEPTION);
    __real_xt_unhandled_exception(frame);
}

void __wrap_esp_restart(void)
{
    off(RESTART);
    __real_esp_restart();
}

void esp_task_wdt_isr_user_handler(void)
{
    off(WATCHDOG);
}

bool emergency_start(void)
{
    static const char *const names[] = {"panic ", "exception ", "watchdog ", "restart ", "supply "};
    const uint32_t ways = (s_ways & ~0xFFu) == MAGIC ? s_ways : 0u; /* random after power on */
    for (unsigned i = 0; i < 5u; ++i) {
        if ((ways >> i & 1u) != 0u) {
            strcat(s_last, names[i]);
        }
    }
    s_ways = MAGIC;
#if CONFIG_ESP_BROWNOUT_DET
    return esp_brownout_register_callback(emergency_off) == ESP_OK;
#else
    return true;
#endif
}

const char *emergency_last(void)
{
    return s_last;
}
