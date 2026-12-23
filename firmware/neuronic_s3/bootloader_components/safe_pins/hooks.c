/* Safe pins in the first C code after every reset, long before the app (SPEC P3, P5).
 * A restart by software does not reset the outputs of the ESP32-S3: esp_restart_noos() resets the
 * two CPUs and some peripherals, but not the GPIO block. So IF_EN could still be high here. */
#include "safe_pins.h"

void bootloader_hooks_include(void)
{
}

void bootloader_before_init(void)
{
    neu_pins_all_safe();
}
