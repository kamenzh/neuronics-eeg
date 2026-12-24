/* A simple scripted board for the unit tests of the core. NOT the full simulator: that one is
 * written by someone else. It contains only what these tests need, and it counts every broken
 * rule in `broken`. The whole state is in one struct, so a test can copy it and go back. */
#pragma once

#include "neu_core.h"

#define FAKE_EVENTS 256u

typedef struct {
    bool fitted, rdatac, reset_done;
    uint8_t reg[24];
    uint64_t conversion;     /* time of the next DRDY edge, 0 = none */
    uint32_t edges;          /* edges since START */
    uint64_t last_edge;
    uint64_t cs_high_at;
    int32_t value[6];
} fake_chip_t;

typedef struct {
    uint64_t t;
    bool pin[NEU_PIN_COUNT];
    bool supplies;           /* the board could say RUN_OK */
    uint64_t ready_after;    /* RUN_OK rises this long after IF_EN, ticks */
    uint64_t if_en_since;
    bool latch;
    uint64_t latch_ticks;
    uint32_t armed;
    neu_edge_event_t event[FAKE_EVENTS];
    uint32_t event_in, event_out;
    uint32_t lost[NEU_EDGE_COUNT];
    fake_chip_t chip[2];
    uint64_t pwdn_since, reset_low_since, reset_high_since, last_clock, last_cs_high;
    uint64_t reference_since; /* first CONFIG3 after the reset */

    /* script */
    int32_t ppm;             /* error of the board clock against the capture clock */
    int32_t skew;            /* the expansion is later by this */
    uint32_t bad_edge;       /* number of the edge that gets the change, 0 = none */
    uint32_t bad_chip;       /* 0 or 1, 2 = both */
    int32_t bad_shift;       /* this edge and all later ones move, in ticks */
    bool bad_missing;        /* this edge does not come */
    bool bad_double;         /* this edge comes twice */
    bool bad_lost;           /* this edge comes, but the capture has no room for it */
    uint8_t status_xor[3];   /* changes the status word from bad_edge on */
    uint64_t call;           /* number of HAL calls so far */
    uint64_t fail_at_call;   /* RUN_OK falls just before this call */
    bool fail_no_edge;       /* ... and the interrupt misses it */
    uint64_t fail_at_time;   /* RUN_OK falls at the first call after this time, 0 = never */
    uint64_t fell_at;
    uint32_t fall_sleep_us;  /* ... and the task sleeps from this moment on */
    uint32_t spi_count, spi_error_at, flip_at; /* transfer number for an error or a wrong bit */
    uint32_t stall_at;       /* before this transfer the task sleeps */
    uint32_t stall_us;
    uint64_t sleep_at_call;  /* before this HAL call the task sleeps for stall_us */
    bool start_when_asleep;  /* level of START then */
    uint32_t edges_at_stop;  /* of chip 0, when START went low */
    uint8_t open_miso;       /* what a read gives if no chip drives the line */
    bool run_ok_stuck, start_stuck, falling_point_bad;
    bool marker_moves;       /* GPIO1 of the base changes with every read */
    uint8_t wrong_write_reg; /* this register of this chip takes a wrong bit, 0 = none */
    unsigned wrong_write_chip;
    uint32_t falling_reads;  /* transfers with the sampling point at the falling edge */

    uint32_t broken;         /* rules broken */
    const char *broken_text;
    uint32_t raised;         /* how often IF_EN went high */
} fake_t;

void fake_init(fake_t *f, unsigned boards);
neu_hal_t fake_hal(fake_t *f);
void fake_run_ok_falls(fake_t *f);
void fake_edge(fake_t *f, neu_edge_t source); /* a disturbance on this line */
void fake_advance(fake_t *f, uint64_t ticks);
