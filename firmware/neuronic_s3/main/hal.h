/*
 * neu_hal_t for the ESP32-S3 (hal.c) or for the board model on the emulator (qemu_board.c).
 * All functions except neu_hal_boot belong to the sampling task on core 1.
 */
#pragma once

#include "neuronic_hal.h"

typedef enum { HAL_NOT_TESTED = 0, HAL_OK, HAL_FAIL } hal_result_t;

typedef struct {
    hal_result_t pins;     /* outputs read back in the safe state */
    hal_result_t run_ok;   /* RUN_OK reads low: nothing connected, or IF_EN low */
    hal_result_t clock;    /* capture clock against the system clock */
    hal_result_t capture;  /* edges made inside the chip, all three channels */
    hal_result_t fast_off; /* the level 5 interrupt */
    hal_result_t spi;      /* a transfer inside the chip, pins disconnected */
    uint32_t capture_error_ticks, fast_off_ns, spi_us;
} hal_self_test_t;

typedef struct {
    uint32_t edge_late_ticks;  /* longest time from an edge to its interrupt */
    uint32_t run_ok_off_ns;    /* last fall of RUN_OK: time from the edge to IF_EN low. 0 = none yet */
    uint32_t run_ok_late_ns;   /* same, the longest one */
} hal_report_t;

/* On core 1, before everything else. False: this chip cannot work, reason in neu_hal_problem. */
bool neu_hal_boot(neu_hal_t *hal);
extern const char *neu_hal_problem;

uint64_t neu_hal_now(void);     /* any task, both cores */
void neu_hal_self_test(hal_self_test_t *result); /* only in state OFF */
hal_report_t neu_hal_report(void);
/* The core may be busy for minutes (SPITEST). This lets the idle task run at least every 200 ms,
 * because the task watchdog needs it. */
void neu_hal_breathe(void);
/* Bench help of the emulator. False: no such command. */
bool neu_hal_line(const char *line, size_t length);
