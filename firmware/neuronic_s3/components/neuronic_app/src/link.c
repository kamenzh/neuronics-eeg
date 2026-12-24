#include "neu_link.h"

#include <inttypes.h>
#include <stdio.h>

#include "neuronic_hal.h"

#define TICKS_PER_MS (1000u * (uint64_t)NEU_TICKS_PER_US)

bool neu_client_claim(neu_client_t *c, neu_link_t link, uint32_t now_ms)
{
    if (c->owner == NEU_LINK_NONE) {
        c->owner = link;
        c->moved_ms = now_ms;
    }
    return c->owner == link;
}

bool neu_client_check(neu_client_t *c, bool connected, bool waiting, bool moved, uint32_t now_ms)
{
    if (c->owner == NEU_LINK_NONE) {
        return false;
    }
    if (moved || !waiting) {
        c->moved_ms = now_ms;
    }
    const uint32_t limit = c->owner == NEU_LINK_USB ? NEU_USB_STUCK_MS : NEU_TCP_STUCK_MS;
    if (connected && now_ms - c->moved_ms < limit) {
        return false;
    }
    c->owner = NEU_LINK_NONE;
    return true;
}

void neu_pattern_begin(neu_pattern_t *p, neu_wifi_mode_t mode, uint32_t seconds, uint64_t now)
{
    *p = (neu_pattern_t){.active = true, .mode = mode, .from = now, .seconds = seconds};
}

bool neu_pattern_over(const neu_pattern_t *p, uint64_t now)
{
    return p->active && now - p->from >= p->seconds * 1000u * TICKS_PER_MS;
}

void neu_pattern_end(neu_pattern_t *p, uint64_t now)
{
    p->active = false;
    p->to = now > p->from ? now : p->from;
}

neu_send_t neu_pattern_turn(const neu_pattern_t *p, uint64_t now)
{
    if (!p->active) {
        return NEU_SEND_DATA;
    }
    const uint64_t ms = (now - p->from) / TICKS_PER_MS;
    switch (p->mode) {
    case NEU_WIFI_IDLE:
        return ms % NEU_IDLE_EVERY_MS < NEU_IDLE_SEND_MS ? NEU_SEND_DATA : NEU_SEND_NOTHING;
    case NEU_WIFI_CONTINUOUS:
        return NEU_SEND_FILL;
    case NEU_WIFI_BURST:
        return ms % NEU_BURST_EVERY_MS < NEU_BURST_SEND_MS ? NEU_SEND_FILL : NEU_SEND_NOTHING;
    default:
        return NEU_SEND_DATA; /* radio off, but the computer is on the USB cable */
    }
}

size_t neu_pattern_json(const neu_pattern_t *p, char *out, size_t size)
{
    static const char *const names[] = {"off", "idle", "continuous", "burst"};
    const char *name = (unsigned)p->mode < 4u ? names[p->mode] : "?";
    const int n = p->active
        ? snprintf(out, size, "{\"wifi\":{\"mode\":\"%s\",\"from_ticks\":%" PRIu64 "}}", name, p->from)
        : snprintf(out, size, "{\"wifi\":{\"mode\":\"%s\",\"from_ticks\":%" PRIu64 ",\"to_ticks\":%" PRIu64 "}}",
                   name, p->from, p->to);
    return n > 0 && (size_t)n < size ? (size_t)n : 0u;
}
