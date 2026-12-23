/* The wire to the computer: USB Serial/JTAG, or UART0 on the emulator. Nothing here waits. */
#pragma once

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

bool usb_start(void);
size_t usb_read(uint8_t *out, size_t size);
/* All or nothing. False: no room, try again later. */
bool usb_write(const uint8_t *data, size_t length);
bool usb_connected(void); /* a computer is at the other end of the cable */
bool usb_all_sent(void);  /* the computer has taken everything */
