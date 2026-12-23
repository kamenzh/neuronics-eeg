/* Pulse source for BENCH Test A4: one pin, high = supply on, low pulses made by the RMT. */
#include "driver/gpio.h"
#include "driver/rmt_tx.h"
#include "driver/usb_serial_jtag.h"
#include "esp_rom_gpio.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "soc/gpio_sig_map.h"

#include <stdio.h>
#include <string.h>

#include "pulser.h"

static rmt_channel_handle_t channel;
static rmt_encoder_handle_t encoder;

/* Sends symbols and waits. The line rests high afterwards. All symbols are in the RMT memory
   before it starts, so no interrupt or task can change the timing. */
static bool send(const rmt_symbol_word_t *symbols, size_t count)
{
    const rmt_transmit_config_t cfg = {.loop_count = 0, .flags.eot_level = 1};
    return rmt_transmit(channel, encoder, symbols, count * sizeof *symbols, &cfg) == ESP_OK &&
           rmt_tx_wait_all_done(channel, 300) == ESP_OK;
}

static bool low_pulse(uint32_t ticks)
{
    static rmt_symbol_word_t symbols[PL_MAX_HALVES / 2];
    uint16_t halves[PL_MAX_HALVES];
    size_t n = pl_split(ticks, halves);
    for (size_t i = 0; i < n; i += 2) {
        symbols[i / 2] = (rmt_symbol_word_t){
            .duration0 = halves[i], .level0 = 0, .duration1 = halves[i + 1], .level1 = 0};
    }
    return n && send(symbols, n / 2);
}

/* Takes the pin away from the RMT and drives it high as a plain output. */
static void pin_high(void)
{
    gpio_set_level(PL_GPIO, 1);
    gpio_set_direction(PL_GPIO, GPIO_MODE_OUTPUT);
    esp_rom_gpio_connect_out_signal(PL_GPIO, SIG_GPIO_OUT_IDX, false, false);
    gpio_hold_dis(PL_GPIO);
}

static bool start_rmt(void)
{
    static const rmt_symbol_word_t rest = {
        .duration0 = 40, .level0 = 1, .duration1 = 40, .level1 = 1};
    const rmt_tx_channel_config_t cfg = {
        .gpio_num = PL_GPIO,
        .clk_src = RMT_CLK_SRC_APB,     /* synchronous to the APB, erratum RMT-897 */
        .resolution_hz = PL_TICK_HZ,
        .mem_block_symbols = PL_MEM_SYMBOLS,
        .trans_queue_depth = 1,
        .flags.init_level = 1,
    };
    const rmt_copy_encoder_config_t copy = {};

    /* The pad is frozen high while the RMT takes it over. The driver sets the rest level of the
       channel without handing it to the RMT clock, so it counts only after a first
       transmission. */
    if (gpio_hold_en(PL_GPIO) != ESP_OK ||
        rmt_new_tx_channel(&cfg, &channel) != ESP_OK ||
        rmt_new_copy_encoder(&copy, &encoder) != ESP_OK ||
        rmt_enable(channel) != ESP_OK ||
        !send(&rest, 1)) {
        return false;
    }
    return gpio_hold_dis(PL_GPIO) == ESP_OK;
}

/* Queues a line without waiting. */
static int queue_line(const char *text, TickType_t wait)
{
    char line[PL_MSG + 2];
    int n = snprintf(line, sizeof line, "%s\r\n", text);
    return usb_serial_jtag_write_bytes(line, n, wait) == n;
}

/* True only if the computer took the line. */
static bool say(const char *text)
{
    return usb_serial_jtag_is_connected() && queue_line(text, pdMS_TO_TICKS(100)) &&
           usb_serial_jtag_wait_tx_done(pdMS_TO_TICKS(200)) == ESP_OK;
}

/* The person cannot see the shots any more: end the job. The output is already high. */
static void lost(pl_t *p)
{
    if (pl_abort(p)) {
        queue_line("STOPPED: the computer did not take a line. The last SHOT line may not "
                   "have been fired. Start again.", 0);
    }
}

void app_main(void)
{
    /* The bootloader hook drives the pin high already. Repeat it, without any low moment. */
    gpio_set_level(PL_GPIO, 1);
    gpio_set_direction(PL_GPIO, GPIO_MODE_OUTPUT);

    usb_serial_jtag_driver_config_t usb = USB_SERIAL_JTAG_DRIVER_CONFIG_DEFAULT();
    usb.rx_buffer_size = 1024;
    usb.tx_buffer_size = 2048;
    ESP_ERROR_CHECK(usb_serial_jtag_driver_install(&usb));

    static pl_t p;
    static char msg[PL_MSG];
    pl_init(&p);
    if (!start_rmt()) {
        p.fault = true;
        pin_high();
    }
    queue_line(p.fault ? "ERR output fault: press RESET" : "OK bench_pulser ready, try HELP", 0);

    for (;;) {
        uint8_t in[64];
        int n = usb_serial_jtag_read_bytes(in, sizeof in, 1);
        if (!usb_serial_jtag_is_connected()) {
            lost(&p);
            continue;
        }
        for (int i = 0; i < n; i++) {
            if (pl_byte(&p, in[i], msg) && !say(msg)) {
                lost(&p);
            }
        }
        uint32_t ticks;
        if (!pl_due(&p, esp_timer_get_time(), &ticks, msg)) {
            continue;
        }
        if (!say(msg)) {        /* no pulse that the person was not told about */
            lost(&p);
            continue;
        }
        int64_t start = esp_timer_get_time();
        if (!low_pulse(ticks)) {
            p.fault = true;
            pin_high();
            pl_abort(&p);
            say("ERR output fault: press RESET");
            continue;
        }
        pl_fired(&p, start, msg);
        if (msg[0] && !say(msg)) {
            lost(&p);
        }
    }
}
