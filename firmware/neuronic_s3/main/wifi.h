/*
 * The radio. neu_net.h decides what it does, this only does it. All functions belong to the
 * connection task. On the emulator qemu_net.c takes the place of wifi.c.
 */
#pragma once

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#define WIFI_TCP_PORT 5299

/* Starts the radio. At the very first start it makes the password with the hardware generator
 * while the radio is on. Before the sampling task begins, because it may write to the flash. */
bool wifi_start(uint32_t now_ms);
bool wifi_works(void);
void wifi_poll(uint32_t now_ms); /* events and time limits */
bool wifi_changed(void);         /* true once after every change of the network */
void wifi_radio_off(void);
void wifi_radio_on(uint32_t now_ms);

/* New settings, saved. Only while the flash gate is open. False: not saved, nothing changed. */
bool wifi_use_own(uint32_t now_ms);
bool wifi_use_network(const char *name, const char *password, uint32_t now_ms);

/* {"mode":"normal","network":"own",...}, never with a password. mode is the traffic pattern.
 * with_name: also the name of the network it joins. Only for USB: whatever goes over TCP lands in
 * recordings, and people share those. */
size_t wifi_status(const char *mode, bool with_name, char *out, size_t size);
/* "name" "password" address, for WIFI SHOW over USB only. */
size_t wifi_show(char *out, size_t size);
