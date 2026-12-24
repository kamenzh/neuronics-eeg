/*
 * Two queues without locks. Each has exactly one writer and one reader, and nobody ever waits.
 *  - DRDY and RUN_OK edges: from the capture interrupt to the sampling task.
 *  - Command lines: from the connection task to the sampling task.
 * Plain C, tested on a PC. Not run on hardware yet.
 */
#pragma once

#include <stdatomic.h>

#include "neu_command.h"
#include "neuronic_hal.h"

#ifdef __cplusplus
extern "C" {
#endif

/* 64 edges are 128 ms with two boards. The sampling task empties the queue every 4 ms. */
#define NEU_EDGE_SLOTS 64u

typedef struct {
    neu_edge_event_t slots[NEU_EDGE_SLOTS];
    _Atomic uint32_t in, out;             /* free-running, the size is a power of two */
    _Atomic uint32_t armed;               /* bit n = neu_edge_t n */
    _Atomic uint32_t lost[NEU_EDGE_COUNT];
    uint64_t since[NEU_EDGE_COUNT];       /* time of arming, only changed while disarmed */
} neu_edges_t;

/* Reader side. arm: edges of these sources that are older than now are forgotten, others stay. */
void neu_edges_arm(neu_edges_t *q, uint32_t mask, uint64_t now);
void neu_edges_disarm(neu_edges_t *q, uint32_t mask);
bool neu_edges_pop(neu_edges_t *q, neu_edge_event_t *event);
uint32_t neu_edges_lost(const neu_edges_t *q, neu_edge_t source); /* since the last arm */
/* Writer side. True if the edge counts: its source is armed and it is not older than that. Also
 * true if the queue is full, then the loss is counted. */
bool neu_edges_put(neu_edges_t *q, neu_edge_t source, uint64_t ticks);

#define NEU_LINE_SLOTS 4u

typedef struct {
    struct {
        char text[NEU_LINE_MAX];
        uint8_t length;
        bool from_usb;
    } slots[NEU_LINE_SLOTS];
    _Atomic uint32_t in, out;
} neu_lines_t;

bool neu_lines_full(const neu_lines_t *q);
/* False if full or too long. Then nothing was taken. */
bool neu_lines_put(neu_lines_t *q, const char *text, size_t length, bool from_usb);
/* text needs NEU_LINE_MAX bytes. The copy in the queue is wiped: it can hold a password. */
bool neu_lines_pop(neu_lines_t *q, char *text, size_t *length, bool *from_usb);

/* memset that the compiler must not leave out. For passwords. */
void neu_wipe(void *data, size_t length);

#ifdef __cplusplus
}
#endif
