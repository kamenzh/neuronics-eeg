/* Logic of the Test A4 pulse source. Plain C, no ESP headers, so it is tested on the PC. */
#pragma once

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#define PL_GPIO 4                   /* output, high = supply on */
#define PL_TICK_HZ 40000000u        /* one tick = 25 ns */
#define PL_NS_PER_TICK 25u
#define PL_MIN_NS 20000u            /* 20 us */
#define PL_MAX_NS 100000000u        /* 100 ms */
#define PL_SCOPE_NS 1000u           /* 1 us, the shortest pulse. Only SCOPE: into a scope, not the interrupter */
#define PL_T0_MIN_NS 70000u         /* a sweep reaches t0 - 50 us, which must be 20 us or more */
#define PL_T0_MAX_NS 99900000u      /* a sweep reaches t0 + 100 us */
#define PL_MAX_HALF 32767u          /* longest duration in one half of an RMT symbol */
#define PL_MEM_SYMBOLS 96           /* two RMT memory blocks: the longest pulse fits, no refill */
#define PL_MAX_HALVES 124
#define PL_PERIOD_US 1000000        /* one shot per second */
#define PL_REPEAT_MAX 1000u
#define PL_MSG 256
#define PL_LINE 64

typedef enum { PL_IDLE, PL_RUNNING, PL_PAUSED } pl_state_t;

typedef struct {
    pl_state_t state;
    uint32_t t0;            /* ticks, 0 = not set */
    int sweep;              /* index of the sweep, or -1 for PULSE, REPEAT and SCOPE */
    const char *name;
    uint32_t custom;        /* ticks of PULSE, REPEAT and SCOPE */
    uint32_t done, total;   /* shots */
    int64_t not_before_us;  /* earliest time of the next shot */
    bool fault;             /* the output hardware failed: no more shots */
    char line[PL_LINE];
    size_t len;
    bool bad;               /* the line being received is too long or not printable */
} pl_t;

void pl_init(pl_t *p);

/* One received byte. Returns true when it ended a line; answer[PL_MSG] is then to be printed. */
bool pl_byte(pl_t *p, uint8_t byte, char *answer);

/* True when a shot is due: msg[PL_MSG] must be printed first, then the low pulse of *ticks made. */
bool pl_due(const pl_t *p, int64_t now_us, uint32_t *ticks, char *msg);

/* Call after the pulse, with the time it began. msg[PL_MSG] is empty or a line to print. */
void pl_fired(pl_t *p, int64_t start_us, char *msg);

/* Ends a running or paused job and drops a half received line. True if a job was ended. */
bool pl_abort(pl_t *p);

uint32_t pl_ticks_from_ns(uint32_t ns);

/* Splits a pulse into an even number of durations of 1..PL_MAX_HALF ticks. 0 = out of range. */
size_t pl_split(uint32_t ticks, uint16_t halves[PL_MAX_HALVES]);
