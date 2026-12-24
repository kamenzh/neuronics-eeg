#pragma once
#include <stdbool.h>
#include <stddef.h>

#include "hal.h"

/* Finishes the self-test that the sampling task has begun and writes the APP text. True if no line
 * says FAIL. Only in state OFF: it writes to the flash. */
bool self_test(const hal_self_test_t *hardware, char *out, size_t size);
