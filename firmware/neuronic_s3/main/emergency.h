#pragma once
#include <stdbool.h>

bool emergency_start(void);
void emergency_off(void);
/* Which ways of emergency.c switched off before this start, "" = none. Also proves on the emulator
 * that each of them really runs. */
const char *emergency_last(void);
