/*
 * The safe state of all pins (SPEC P1 to P4). Used by the boot loader hook and by the app.
 * Inline and without any call, so the emergency part also works while the flash is busy.
 * Not run on hardware yet.
 */
#pragma once

#include "hal/gpio_ll.h"
#include "neu_pins.h"
#include "soc/io_mux_reg.h"

#define NEU_ALWAYS_INLINE static inline __attribute__((always_inline))

/* IF_EN low switches the buffers of the board off, START low stops the conversions. One register
 * write per pin, and the write itself changes only this one pin. */
NEU_ALWAYS_INLINE void neu_pins_emergency(void)
{
    gpio_ll_set_level(&GPIO, NEU_GPIO_IF_EN, 0);
    gpio_ll_set_level(&GPIO, NEU_GPIO_START, 0);
}

/* Order of SPEC P3: levels, then direction, then drive strength, pulls and filters. */
NEU_ALWAYS_INLINE void neu_pins_all_safe(void)
{
    static const struct { uint8_t gpio, level; } out[] = {
        {NEU_GPIO_IF_EN, 0}, {NEU_GPIO_START, 0}, {NEU_GPIO_CS1_N, 1}, {NEU_GPIO_CS2_N, 1},
        {NEU_GPIO_RESET_N, 0}, {NEU_GPIO_PWDN_N, 0}, {NEU_GPIO_SCLK, 0}, {NEU_GPIO_MOSI, 0},
    };
    static const uint8_t in[] = {NEU_GPIO_RUN_OK, NEU_GPIO_DRDY1_N, NEU_GPIO_DRDY2_N, NEU_GPIO_MISO};

    neu_pins_emergency();
    for (unsigned i = 0; i < sizeof(out) / sizeof(out[0]); ++i) {
        gpio_ll_set_level(&GPIO, out[i].gpio, out[i].level);
    }
    for (unsigned i = 0; i < sizeof(out) / sizeof(out[0]); ++i) {
        gpio_ll_matrix_out_default(&GPIO, out[i].gpio); /* back from the SPI hardware to the level above */
        gpio_ll_od_disable(&GPIO, out[i].gpio);
        gpio_ll_func_sel(&GPIO, out[i].gpio, PIN_FUNC_GPIO);
        gpio_ll_output_enable(&GPIO, out[i].gpio);
    }
    for (unsigned i = 0; i < sizeof(out) / sizeof(out[0]); ++i) {
        gpio_ll_set_drive_capability(&GPIO, out[i].gpio, GPIO_DRIVE_CAP_0);
        gpio_ll_pullup_dis(&GPIO, out[i].gpio);
        gpio_ll_pulldown_dis(&GPIO, out[i].gpio);
    }
    for (unsigned i = 0; i < sizeof(in); ++i) {
        gpio_ll_output_disable(&GPIO, in[i]);
        gpio_ll_matrix_out_default(&GPIO, in[i]);
        gpio_ll_func_sel(&GPIO, in[i], PIN_FUNC_GPIO);
        gpio_ll_pullup_dis(&GPIO, in[i]);
        gpio_ll_pulldown_en(&GPIO, in[i]);
        gpio_ll_input_enable(&GPIO, in[i]);
        if (in[i] != NEU_GPIO_MISO) {
            gpio_ll_pin_filter_enable(&GPIO, in[i]); /* ignores pulses shorter than two clocks of 80 MHz */
        }
    }
}
