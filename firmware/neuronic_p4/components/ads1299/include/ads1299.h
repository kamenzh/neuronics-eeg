#ifndef ADS1299_H
#define ADS1299_H

/* ESP32-P4 implementation of the portable stack HAL (neuronic_stack.h).
 *
 * GPIO numbers come from Kconfig (main/Kconfig.projbuild) and default to the A0.7 J11 map
 * in hardware-a0.7/interface-a07.json. SPI2 is attached to SCLK/MOSI/MISO as IF_EN is
 * raised, only while every CS is driven high, and released whenever the core returns those
 * pins to GPIO, so no SPI peripheral drives the J11 lines in the boot state. A transfer
 * without an attached bus fails. CS lines are plain GPIOs driven by the core; the SPI
 * device uses no hardware CS. */

#include "neuronic_stack.h"

#include "esp_err.h"

#include <stdint.h>

typedef void (*ads1299_log_fn_t)(const char *text);

/* Fills hal and creates the DRDY event queue. Changes no pin: call
 * neuronic_stack_boot_pins() next, as early in app_main as possible. */
esp_err_t ads1299_hal_init(neuronic_hal_t *hal, uint32_t sclk_hz, ads1299_log_fn_t log);

#endif
