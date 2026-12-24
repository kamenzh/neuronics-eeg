#pragma once
#include <stdbool.h>

/* The connection task on core 0: USB, TCP, one client, commands of the ESP32 part, sending.
 * sampling: false if the sampling hardware does not work. Then it only says so. */
bool connection_start(bool sampling);
