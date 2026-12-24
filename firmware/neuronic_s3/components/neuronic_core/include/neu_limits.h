/*
 * Every limit of the core, with its source or calculation. Not run on hardware yet.
 *
 * Sources: BENCH = software/tests/contract/BENCH.md, DS = TI SBAS499C (ADS1299), SPEC = docs/SPEC.md.
 * tCLK = 1 / 2.048 MHz = 488.28 ns = 39.0625 ticks of 12.5 ns.
 */
#pragma once

#include "neuronic_hal.h"

#define NEU_US(us) ((uint64_t)(us) * NEU_TICKS_PER_US)
#define NEU_MS(ms) NEU_US((uint64_t)(ms) * 1000u)

/* ---- Start, BENCH C3 ---- */
#define NEU_RUN_OK_TIMEOUT_MS 1000u  /* C3.2: up to 1 s */
#define NEU_RUN_OK_STABLE_MS 35u     /* C3.2: 35 ms without a fall */
#define NEU_VCAP_WAIT_MS 10000u      /* C3.3: VCAP1 needs up to 9.7 s. There is no way to shorten it */
#define NEU_RESET_LOW_US 20u         /* C3.4: 10 us. DS table 30: 2 tCLK = 1 us */
#define NEU_RESET_WAIT_US 100u       /* C3.4: 50 us. DS 9.4.2: 18 tCLK = 8.8 us */
#define NEU_REFERENCE_WAIT_MS 1000u  /* C3.6: 1 s. DS 7.5: 150 ms */
_Static_assert(NEU_VCAP_WAIT_MS >= 10000u, "S1: never shorter than 10 s");
_Static_assert(NEU_RESET_LOW_US >= 10u && NEU_RESET_WAIT_US >= 50u, "BENCH C3.4");

/* ---- SPI, BENCH E6 and DS 7.6 ---- */
#define NEU_SPI_HZ 1000000u          /* BENCH C4: no other speed is released */
/* SPEC B2: the SPI hardware of the ESP32-S3 always samples half a clock after the falling edge.
 * So that is the point for all normal traffic. Only SPITEST ID also reads at the falling edge. */
#define NEU_SAMPLE_NORMAL NEU_SAMPLE_HALF_CLOCK_LATER
#define NEU_CS_SETUP_US 1u          /* DS tCSSC 6 ns, plus up to 80 ns difference of the lines */
#define NEU_CS_HOLD_US 3u            /* E6: last clock edge to CS high. DS tSCCS 4 tCLK = 1.95 us */
#define NEU_CS_HIGH_US 2u            /* E6: same chip again. Also covers 1 us between two chips */
#define NEU_DRDY_QUIET_US 3u         /* E6: no clock edge this close to a DRDY edge */
#define NEU_FRAME_BYTES 21u          /* 24 status bits + 6 x 24 bits, DS 9.4.4.2 */
/* One read: 168 us for 168 bits + 1 + 3 + 2 us pauses = 174 us, plus 26 us for the driver. */
#define NEU_READ_BUDGET_US 200u

/* ---- DRDY ---- */
#define NEU_SAMPLE_RATE 250u
#define NEU_PERIOD_TICKS 320000u     /* DS table 13: 8192 tCLK = 4000 us */
#define NEU_SETTLE_TICKS 1280352u    /* DS table 7: 32777 tCLK = 16004.4 us from START to the first edge */
/* The first edge counts from START, which has only a software time. +/-50 us is generous. */
#define NEU_FIRST_EDGE_LIMIT_TICKS (50u * NEU_TICKS_PER_US)
#define NEU_EDGE_TIMEOUT_TICKS (50u * NEU_TICKS_PER_US) /* SPEC A3, BENCH rule 2: stop after 50 us */
/* BENCH E5: 1.5 us including the error of the time stamp. 1.5 us = 120 ticks, and each of the
 * two time stamps can be wrong by one tick: 120 - 2 = 118. */
#define NEU_SKEW_LIMIT_TICKS 118u
/* A period is checked twice (SPEC A4). One lost master clock is 39 ticks.
 *  1. Against 4000 us. Board oscillator +/-50 ppm (the fitted SiT8008 is better), crystal of the
 *     module +/-40 ppm assumed (no value is published for the ESP32-S3-Zero): 90 ppm of 320000
 *     = 28.8 ticks, plus 2 ticks for two time stamps = 30.8. Limit 32 (100 ppm).
 *     Alone this could hide a lost clock: +29 - 39 = -10 ticks.
 *  2. Against the quiet period: the mean of three periods in the start sequence, measured
 *     without any SPI. The error of the crystals drops out. What remains: 2 ticks for the time
 *     stamps, 1 for the mean, and the drift of both crystals since the start, 9.6 ticks if they
 *     move 30 ppm against each other. So a good period is at most 13 off, one with a lost clock
 *     at least 39 - 13 = 26. Limit half way between 0 and 39: 19 ticks = 238 ns.
 *     This also finds an SPI line that adds a false clock in every period, always at the same
 *     place. A mean of the periods just before would contain that error and hide it. */
#define NEU_PERIOD_LIMIT_TICKS 32u
#define NEU_PERIOD_STEP_TICKS 19u

/* ---- Hold-back, BENCH "rules for the recorder" 4 ---- */
#define NEU_HOLD_US 20000u           /* at least 16.05 ms, use 20 ms */
#define NEU_DISTURBED_US 16050u      /* a supply fault may have disturbed the samples of this time before it */
#define NEU_HOLD_SLOTS 8u            /* 20 ms / 4 ms = 5, +1 for the clocks, +1 being read, +1 spare */
/* After START low the running conversion ends: at most 16.0 ms if it was the first one
 * (DS 9.4.5, table 7), else 4 ms. 20.1 ms also completes the hold-back of the last sample. */
#define NEU_DRAIN_US 20100u
/* START low less than 16 tCLK before an edge allows one more conversion (DS table 8): 2 edges. */
#define NEU_DRAIN_EDGES_MAX 2u

/* ---- Supply measurement, SPEC S1 and BENCH E3 ---- */
/* DS 9.4.1.1: settled on the fourth edge after a step. These four are not read at all: they give
 * the three quiet periods. */
#define NEU_SUPPLY_SKIP 4u
#define NEU_SUPPLY_AVERAGE 16u
/* BENCH section 2: 4.890 to 5.110 V and 3.224 to 3.376 V, widened by 5 %. The 2 % of the chip's
 * own reading (DS 7.5) is only a typical value, and its reference may be 1 % off (BENCH C3.7).
 * This limit locks the board, so it must never refuse a good one. It finds only gross errors:
 * the meter at TP5 and TP6 decides (BENCH E3), and the board watches its supplies itself. */
#define NEU_AVDD_MIN_MV 4646u
#define NEU_AVDD_MAX_MV 5365u
#define NEU_DVDD_MIN_MV 3063u
#define NEU_DVDD_MAX_MV 3545u

/* ---- Faults ---- */
#define NEU_REST_MS 250u             /* SPEC F2, BENCH F: at least 250 ms */
#define NEU_RESTARTS_MAX 3u          /* SPEC F2 */
/* RUN_OK reads low but the interrupt has not reported yet: give it this long. */
#define NEU_LATCH_GRACE_US 50u
/* After another fault: wait this long for a fall of RUN_OK. BENCH C6: it falls within 10 us after
 * the supply fault. The recording has already ended, so waiting costs nothing. Also in the start
 * sequence: a wrong ID there needs a person, a supply that failed for a moment does not. */
#define NEU_CAUSE_WAIT_US 20u

/* ---- Bench functions ---- */
#define NEU_SPITEST_ROUNDS_DEFAULT 100000u /* BENCH C4.1 */
#define NEU_SPITEST_ROUNDS_MAX 1000000u
#define NEU_SPITEST_REPORT 1000u
#define NEU_IDTEST_READS 100u
#define NEU_BIAS_ARM_MS 30000u

/* ---- Housekeeping ---- */
#define NEU_WAIT_SLICE_US 1000u      /* one call of neu_core_step() waits this long at most in a pause */
#define NEU_STATS_MS 1000u
/* The counters only grow, so STATS can wait. With the radio off for a minute (SPEC C4b) STATS would
 * otherwise take the place of BEGIN and CONFIG after a new start. */
#define NEU_STATS_NOTES_MAX 4u
_Static_assert(NEU_HOLD_US >= 16050u && NEU_DRAIN_US > NEU_HOLD_US, "BENCH rule 4");
_Static_assert(NEU_HOLD_US / 4000u + 3u <= NEU_HOLD_SLOTS, "hold-back ring too small");
