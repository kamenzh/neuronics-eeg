/*
 * Start of the firmware for the Neuronic A0.8 board on the ESP32-S3-Zero.
 * NOT RUN ON HARDWARE YET. Bench use only. Never connect electrodes to people or animals: the
 * boards have no isolation.
 *
 *  1. boot loader hook: safe pins                         bootloader_components/safe_pins
 *  2. safe pins again, emergency switch-off               safe_pins.h, emergency.c
 *  3. core 1: capture, RUN_OK interrupt, SPI              sampler.c, hal.c
 *  4. settings, radio, password at the first start        store.c, wifi.c
 *  5. flash gate closes, the core begins                  sampler_go()
 *  6. core 0: USB, TCP, commands, sending                 connection.c
 */
#include "esp_netif.h"
#include "esp_random.h"
#include "esp_system.h"
#include "esp_timer.h"

#include "connection.h"
#include "emergency.h"
#include "sampler.h"
#include "sdkconfig.h"
#include "store.h"
#include "usb.h"
#include "wifi.h"
#if !CONFIG_NEU_QEMU
#include "safe_pins.h"
#endif

static const char *reset_reason(void)
{
    switch (esp_reset_reason()) {
    case ESP_RST_POWERON: return "power on";
    case ESP_RST_EXT: return "reset pin";
    case ESP_RST_SW: return "restart by command";
    case ESP_RST_PANIC: return "crash";
    case ESP_RST_INT_WDT: return "interrupt watchdog";
    case ESP_RST_TASK_WDT: return "task watchdog";
    case ESP_RST_WDT: return "other watchdog";
    case ESP_RST_BROWNOUT: return "supply voltage too low";
    case ESP_RST_USB: return "USB";
    default: return "unknown";
    }
}

void app_main(void)
{
#if !CONFIG_NEU_QEMU
    neu_pins_all_safe();
#endif
    const bool safe = emergency_start();
    (void)neu_usb_start(); /* TCP works without it */
    const bool sampling = safe && sampler_start();
    if (!safe) {
        neu_hal_problem = "the emergency switch-off cannot be set up";
    }
    (void)store_start(); /* without it the settings are lost at every start, and SELFTEST says so */
    const bool network = esp_netif_init() == ESP_OK;
    if (network) {
        (void)wifi_start((uint32_t)(esp_timer_get_time() / 1000)); /* USB works without it */
    }
    if (sampling) {
        sampler_go(esp_random(), reset_reason()); /* random, because the radio is on */
    } else {
        store_gate(false);
        emergency_off();
    }
    if (!network || !connection_start(sampling)) {
        /* Nobody could ever stop a recording. Better a restart than a silent module. */
        esp_restart();
    }
}
