/*
 * The fastest way from the fall of RUN_OK to IF_EN low: an interrupt of level 5 on core 1, written
 * in assembly (fast_off.S). No critical section of ESP-IDF or FreeRTOS holds it back, they mask
 * levels up to 3 only. It writes a small table of registers: START low, IF_EN low, interrupt
 * acknowledged. The table is in RAM, so the emulator and the self-test can use the same code.
 */
#pragma once

#include <stdint.h>

#define NEU_FAST_OFF_WRITES 3

typedef struct {
    uint32_t saved[2];  /* registers a2 and a3 while the interrupt runs */
    uint32_t cycles;    /* CPU cycle counter of core 1 after the second write (IF_EN) */
    uint32_t count;     /* how often it ran */
    struct { uint32_t address, value; } write[NEU_FAST_OFF_WRITES];
} neu_fast_off_t;

extern volatile neu_fast_off_t neu_fast_off; /* changed by the interrupt */
