/*
 * Boundary between the portable A0.8 core and the outside world.
 *
 * Two implementations: the ESP32-S3 (main/) and the simulated board (test_host/).
 * The core uses nothing else: no ESP-IDF header, no global clock, no allocation.
 * Not run on hardware yet.
 */
#pragma once

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/* Signals by function. The GPIO numbers live in one table of the ESP32-S3 HAL. */
typedef enum {
    NEU_PIN_IF_EN = 0, /* output, high = board buffers on */
    NEU_PIN_CS1_N,     /* output, base */
    NEU_PIN_CS2_N,     /* output, expansion */
    NEU_PIN_RESET_N,   /* output */
    NEU_PIN_PWDN_N,    /* output */
    NEU_PIN_START,     /* output */
    NEU_PIN_RUN_OK,    /* input, high = supplies and master clock good */
    NEU_PIN_DRDY1_N,   /* input */
    NEU_PIN_DRDY2_N,   /* input */
    NEU_PIN_COUNT
} neu_pin_t;

/* One tick of the capture clock. All time stamps of edges use it, extended to 64 bits. */
#define NEU_TICKS_PER_US 80u

typedef enum {
    NEU_EDGE_DRDY1_FALL = 0,
    NEU_EDGE_DRDY2_FALL,
    NEU_EDGE_RUN_OK_FALL,
    NEU_EDGE_COUNT
} neu_edge_t;

typedef struct {
    neu_edge_t source;
    uint64_t ticks; /* hardware time stamp, never a software one */
} neu_edge_event_t;

typedef enum {
    NEU_SAMPLE_FALLING_EDGE = 0, /* only for SPITEST ID (BENCH C4.2): RREG of one register, 3 bytes */
    NEU_SAMPLE_HALF_CLOCK_LATER  /* all normal traffic: the ESP32-S3 always samples here (SPEC B2) */
} neu_sample_point_t;

typedef enum {
    NEU_HAL_OK = 0,
    NEU_HAL_ERR_SPI,
    NEU_HAL_ERR_TIMEOUT,
    NEU_HAL_ERR_STATE /* refused, for example SPI while IF_EN is low */
} neu_hal_err_t;

typedef struct neu_hal {
    void *ctx;

    /* Time in capture ticks, same time base as neu_edge_event_t. */
    uint64_t (*now_ticks)(void *ctx);
    /* Returns not before the given time has passed. */
    void (*delay_us)(void *ctx, uint32_t us);

    void (*pin_write)(void *ctx, neu_pin_t pin, bool level);
    bool (*pin_read)(void *ctx, neu_pin_t pin);

    /* Mode 1, 1 MHz, MSB first, full duplex. tx and rx are never NULL, length is 1 to 26.
     * Must check fault_latched right before the first clock edge and refuse then, and must have
     * its own time limit. Chip select is NOT touched here: the core
     * drives it with pin_write and keeps the pauses. Returns after the last clock edge. */
    neu_hal_err_t (*spi_transfer)(void *ctx, const uint8_t *tx, uint8_t *rx, size_t length,
                                  neu_sample_point_t point);

    /* Bit n of the mask is neu_edge_t n. Arming clears older events of that source, and nothing of
     * the other sources. A disarmed RUN_OK gives no event, no latch and no change of pins: the
     * core disarms it before it switches IF_EN off on purpose. */
    /* DRDY may be high for only 1.95 us before it falls (4 tCLK, if the sample before was not read:
     * the start measures the period like that). No filter may swallow such a pulse. */
    void (*capture_arm)(void *ctx, uint32_t mask);
    void (*capture_disarm)(void *ctx, uint32_t mask);
    /* Oldest event first. False when none is waiting. */
    bool (*capture_pop)(void *ctx, neu_edge_event_t *event);
    /* Waits at most timeout_us, but not shorter: the core waits only 50 us for the second edge of
     * a pair, so an RTOS tick is too coarse. False on timeout. */
    bool (*capture_wait)(void *ctx, neu_edge_event_t *event, uint32_t timeout_us);
    /* Edges that came but were lost before capture_pop, since the last arm. */
    uint32_t (*capture_lost)(void *ctx, neu_edge_t source);

    /* From the RUN_OK interrupt the HAL has already forced START and IF_EN low.
     * True until the core clears it. While true, pin_write must refuse IF_EN high, and should
     * refuse START high too. ticks is the time stamp of the edge. */
    bool (*fault_latched)(void *ctx, uint64_t *ticks);
    void (*fault_clear)(void *ctx);
} neu_hal_t;

#ifdef __cplusplus
}
#endif
