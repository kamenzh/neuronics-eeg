#include "usb.h"

#include "sdkconfig.h"

#define ROOM 4096

#if CONFIG_NEU_QEMU
#include <string.h>

#include "driver/uart.h"
#include "esp_timer.h"

/* If nobody has sent anything 20 s after the start, this session plays by itself. So a run that only
 * writes the serial output to a file also shows something: tools/qemu_session.py --log. */
static const struct { uint8_t after_s; const char *line; } s_script[] = {
    {20, "HELLO\n"}, {0, "SELFTEST\n"}, {1, "WAKE\n"}, {5, "START\n"}, {2, "QEMU RUN_OK\n"}, {6, "STOP\n"},
    {1, "SLEEP\n"}, {1, "QEMU ONE BOARD\n"}, {0, "WAKE\n"}, {5, "START\n"}, {2, "STOP\n"}, {1, "SLEEP\n"},
    {1, "SIM START\n"}, {2, "SIM STOP\n"}, {1, "HELLO\n"},
};
static bool s_somebody;
static unsigned s_step;
static int64_t s_last_us;

bool neu_usb_start(void)
{
    return uart_driver_install(UART_NUM_0, 1024, ROOM, 0, NULL, 0) == ESP_OK &&
           uart_set_baudrate(UART_NUM_0, 2000000) == ESP_OK;
}

size_t neu_usb_read(uint8_t *out, size_t size)
{
    const int n = uart_read_bytes(UART_NUM_0, out, size, 0);
    if (n > 0) {
        s_somebody = true;
        return (size_t)n;
    }
    const unsigned steps = sizeof(s_script) / sizeof(s_script[0]);
    if (s_somebody || s_step > steps) {
        return 0;
    }
    const int64_t now = esp_timer_get_time();
    if (s_step == steps) {
        static const char end[] = "\nQEMU SCRIPT OVER\n";
        if (now - s_last_us > 1000000) {
            ++s_step;
            (void)uart_write_bytes(UART_NUM_0, end, sizeof(end) - 1u);
        }
        return 0;
    }
    if (now - s_last_us < (int64_t)s_script[s_step].after_s * 1000000) {
        return 0;
    }
    s_last_us = now;
    const size_t length = strlen(s_script[s_step].line);
    memcpy(out, s_script[s_step++].line, length);
    return length;
}

bool neu_usb_write(const uint8_t *data, size_t length)
{
    size_t room = 0;
    return uart_get_tx_buffer_free_size(UART_NUM_0, &room) == ESP_OK && room >= length + 16u &&
           uart_write_bytes(UART_NUM_0, data, length) == (int)length;
}

bool neu_usb_connected(void) { return true; }
bool neu_usb_all_sent(void) { return uart_wait_tx_done(UART_NUM_0, 0) == ESP_OK; }

#else
#include "driver/usb_serial_jtag.h"

/* What esp_driver_usb_serial_jtag/src/usb_serial_jtag.c does (v5.5.7): a write goes whole into its
 * ring buffer or not at all. The interrupt moves it to the hardware, 64 bytes at a time, when the
 * computer has fetched the 64 before. So nothing here can hang without a computer. Received bytes
 * that do not fit into the ring buffer are dropped: 2 KB are more than all command lines that can
 * wait, and the PC program waits for each reply. */
bool neu_usb_start(void)
{
    usb_serial_jtag_driver_config_t config = {.tx_buffer_size = ROOM, .rx_buffer_size = 2048};
    return usb_serial_jtag_driver_install(&config) == ESP_OK;
}

size_t neu_usb_read(uint8_t *out, size_t size)
{
    const int n = usb_serial_jtag_read_bytes(out, size, 0);
    return n > 0 ? (size_t)n : 0u;
}

bool neu_usb_write(const uint8_t *data, size_t length)
{
    return usb_serial_jtag_write_bytes(data, length, 0) == (int)length;
}

bool neu_usb_connected(void) { return usb_serial_jtag_is_connected(); }
bool neu_usb_all_sent(void) { return usb_serial_jtag_wait_tx_done(0) == ESP_OK; }
#endif
