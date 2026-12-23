/* Drives the output high (supply on) in the first C code after a reset, long before the app.
   The latch is set before the output is enabled, so there is no low moment. */
#include "esp_rom_gpio.h"
#include "hal/gpio_ll.h"
#include "soc/gpio_sig_map.h"
#include "soc/io_mux_reg.h"

#include "pulser.h"

void bootloader_hooks_include(void)
{
}

void bootloader_before_init(void)
{
    gpio_ll_set_level(&GPIO, PL_GPIO, 1);
    gpio_ll_func_sel(&GPIO, PL_GPIO, PIN_FUNC_GPIO);
    /* After a crash the pin may still be routed to the RMT: route it back to the latch. */
    esp_rom_gpio_connect_out_signal(PL_GPIO, SIG_GPIO_OUT_IDX, false, false);
    gpio_ll_output_enable(&GPIO, PL_GPIO);
}
