/*
 * The flash: Wi-Fi settings, and the one gate for every write. Not run on hardware yet.
 *
 * A write to the flash stops all code that is not in RAM, on both cores. So it is only allowed
 * while the board is off. esp_partition_write(), _write_raw() and _erase_range() are the only way
 * from NVS to the flash, and the linker sends all three through store.c (--wrap). The gate is open
 * in two cases: during the start, before the sampling task takes commands, and while the
 * connection task works on a command that the sampling task has checked in state OFF or LOCKED.
 * The sampling task takes no other command until that is finished, so the state cannot change.
 */
#pragma once

#include <stdbool.h>
#include <stdint.h>

#include "neu_net.h"

typedef struct {
    char own_password[NEU_PASSWORD_SIZE]; /* "" = not made yet */
    bool join;
    char name[NEU_NAME_SIZE], password[NEU_PASSWORD_SIZE]; /* the network to join */
} store_wifi_t;

bool store_start(void);
void store_load(store_wifi_t *wifi);
bool store_save(const store_wifi_t *wifi);
bool store_test(void); /* writes a number and reads it back */

void store_gate(bool open);
uint32_t store_refused(void); /* writes that came while the gate was closed. Must stay 0 */
