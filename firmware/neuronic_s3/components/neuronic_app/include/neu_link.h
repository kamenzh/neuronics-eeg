/*
 * Who controls the device, and when the sending task may send. Plain C without any network call,
 * tested on a PC. Not run on hardware yet.
 */
#pragma once

#include "neu_command.h"

#ifdef __cplusplus
extern "C" {
#endif

/* ---- One client (SPEC C2). A new one never throws out a working one. ---- */

typedef enum { NEU_LINK_NONE = 0, NEU_LINK_USB, NEU_LINK_TCP } neu_link_t;

/* The computer takes no byte for this long: it is gone. On USB there is data at least once per
 * second (STATS), so a closed program is noticed after about 4 s. */
#define NEU_USB_STUCK_MS 3000u
#define NEU_TCP_STUCK_MS 10000u
/* A silent TCP connection (module out of reach) is ended by keep-alive: 2 s + 3 x 1 s. */
#define NEU_TCP_KEEP_IDLE_S 2
#define NEU_TCP_KEEP_INTERVAL_S 1
#define NEU_TCP_KEEP_COUNT 3

typedef struct {
    neu_link_t owner;
    uint32_t moved_ms; /* last time when bytes went out or nothing had to go */
} neu_client_t;

/* True if link controls the device now: it already did, or nobody did. */
bool neu_client_claim(neu_client_t *c, neu_link_t link, uint32_t now_ms);
/* Call again and again. waiting: bytes wait for the computer. moved: some went out since the last
 * call. connected: false if the cable or the connection is gone. Returns true when the owner is
 * dead. Then nobody owns the device any more. */
bool neu_client_check(neu_client_t *c, bool connected, bool waiting, bool moved, uint32_t now_ms);

/* ---- Traffic patterns for Test G3 ---- */

#define NEU_IDLE_EVERY_MS 2000u /* the PC program takes 5 s without a byte for a lost connection */
#define NEU_IDLE_SEND_MS 50u
#define NEU_BURST_EVERY_MS 500u
#define NEU_BURST_SEND_MS 100u

typedef struct {
    bool active;
    neu_wifi_mode_t mode;
    uint64_t from, to; /* ticks */
    uint32_t seconds;
} neu_pattern_t;

typedef enum {
    NEU_SEND_NOTHING = 0,
    NEU_SEND_DATA, /* what is waiting */
    NEU_SEND_FILL  /* what is waiting, and filler packets when nothing is */
} neu_send_t;

void neu_pattern_begin(neu_pattern_t *p, neu_wifi_mode_t mode, uint32_t seconds, uint64_t now);
bool neu_pattern_over(const neu_pattern_t *p, uint64_t now);
void neu_pattern_end(neu_pattern_t *p, uint64_t now);
neu_send_t neu_pattern_turn(const neu_pattern_t *p, uint64_t now);

/* {"wifi":{"mode":...}} with to_ticks only when the pattern has ended. */
size_t neu_pattern_json(const neu_pattern_t *p, char *out, size_t size);

#ifdef __cplusplus
}
#endif
