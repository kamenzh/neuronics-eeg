/* Shared by the source files of the core. Not for users. */
#pragma once

#include "neu_core.h"

#define SLOTS 2u

static inline bool fitted(const neu_core_t *c, unsigned index) { return ((c->boards >> index) & 1u) != 0u; }
static inline uint64_t now(const neu_core_t *c) { return c->hal->now_ticks(c->hal->ctx); }
static inline void pause_us(const neu_core_t *c, uint32_t us) { c->hal->delay_us(c->hal->ctx, us); }
static inline void pin(const neu_core_t *c, neu_pin_t p, bool level) { c->hal->pin_write(c->hal->ctx, p, level); }
static inline void count(uint32_t *counter, uint32_t n)
{
    *counter = n > UINT32_MAX - *counter ? UINT32_MAX : *counter + n;
}

/* Remembers a fault. The first one stays. Always returns false. */
bool neu_fail(neu_core_t *c, neu_fault_t code, uint32_t detail, uint64_t ticks);

/* ---- board.c: SPI and registers. All return false after neu_fail(). ---- */
bool neu_run_ok(neu_core_t *c); /* RUN_OK is high and never fell */
void neu_pins_off(neu_core_t *c);
bool neu_send(neu_core_t *c, unsigned index, uint8_t opcode);
bool neu_read_registers(neu_core_t *c, unsigned index, uint8_t start, uint8_t *out, uint8_t n,
                        neu_sample_point_t point);
bool neu_write_registers(neu_core_t *c, unsigned index, uint8_t start, const uint8_t *values, uint8_t n);
bool neu_read_frame(neu_core_t *c, unsigned index, uint8_t out[NEU_FRAME_BYTES]);
bool neu_identify(neu_core_t *c);
bool neu_configure(neu_core_t *c, neu_input_t input); /* writes and reads back every board */
bool neu_verify(neu_core_t *c, neu_input_t input);    /* only reads back */

/* ---- sampling.c ---- */
bool neu_conversions_start(neu_core_t *c);
void neu_conversions_stop(neu_core_t *c);
/* False while waiting or after neu_fail(). */
bool neu_conversions_ended(neu_core_t *c);
/* Waits for one checked edge of each fitted chip. Reads nothing. */
bool neu_take_edges(neu_core_t *c, uint64_t edge[2]);
bool neu_take_sample(neu_core_t *c, neu_sample_t *sample);

enum { ADS_RDATAC = 0x10, ADS_SDATAC = 0x11, ADS_RREG = 0x20, ADS_WREG = 0x40 };
