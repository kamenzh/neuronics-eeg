/* Paired DRDY edges, their checks, and the two reads. The strictest file of the firmware. */
#include "internal.h"

#include <string.h>

static uint32_t armed_mask(const neu_core_t *c)
{
    return 1u << NEU_EDGE_DRDY1_FALL | (c->boards == 3u ? 1u << NEU_EDGE_DRDY2_FALL : 0u);
}

bool neu_conversions_start(neu_core_t *c)
{
    for (unsigned b = 0; b < SLOTS; ++b) {
        if (fitted(c, b) && !neu_send(c, b, ADS_RDATAC)) {
            return false;
        }
    }
    memset(&c->acq, 0, sizeof(c->acq));
    memset(c->stats.period_min, 0, sizeof(c->stats.period_min));
    memset(c->stats.period_max, 0, sizeof(c->stats.period_max));
    c->stats.skew_max = 0;
    c->stats.read_end_max = 0;
    /* Not RUN_OK: arming clears older events, and a fall just now must not get lost. */
    c->hal->capture_arm(c->hal->ctx, armed_mask(c));
    if (!neu_run_ok(c)) {
        return false;
    }
    c->acq.on = true;
    c->acq.start_before = now(c);
    pin(c, NEU_PIN_START, true);
    c->acq.start_after = now(c);
    /* If RUN_OK fell between the check and the write, START is high again now. IF_EN is low
     * already, and the fault path sets START low. */
    return neu_run_ok(c);
}

void neu_conversions_stop(neu_core_t *c)
{
    pin(c, NEU_PIN_START, false);
    c->acq.draining = true;
    c->acq.stopped = now(c);
    c->deadline = c->acq.stopped + NEU_US(NEU_DRAIN_US);
}

static uint32_t edge_slot(neu_edge_t source) { return source == NEU_EDGE_DRDY1_FALL ? 1u : 2u; }

bool neu_conversions_ended(neu_core_t *c)
{
    neu_edge_event_t event;
    for (unsigned i = 0; i < 64u && c->hal->capture_pop(c->hal->ctx, &event); ++i) {
        if (event.source == NEU_EDGE_RUN_OK_FALL) {
            return neu_fail(c, NEU_FAULT_RUN_OK_FELL, 0, event.ticks);
        }
        /* An edge that was already waiting in the queue says nothing about the stop. */
        if (event.ticks > c->acq.stopped &&
            ++c->acq.drain_edges[edge_slot(event.source) - 1u] > NEU_DRAIN_EDGES_MAX) {
            return neu_fail(c, NEU_FAULT_EDGE_AFTER_STOP, edge_slot(event.source), event.ticks);
        }
    }
    if (!neu_run_ok(c)) {
        return false;
    }
    const uint64_t time = now(c);
    if (time < c->deadline) {
        const uint64_t left = (c->deadline - time) / NEU_TICKS_PER_US + 1u;
        pause_us(c, left < NEU_WAIT_SLICE_US ? (uint32_t)left : NEU_WAIT_SLICE_US);
        return false;
    }
    c->hal->capture_disarm(c->hal->ctx, armed_mask(c));
    c->acq.on = false;
    /* RDATAC off, so that registers can be read again. */
    for (unsigned b = 0; b < SLOTS; ++b) {
        if (fitted(c, b) && !neu_send(c, b, ADS_SDATAC)) {
            return false;
        }
    }
    return true;
}

/* Next event until the given time. An event that waits in the queue counts even if we are late:
 * its own time stamp decides later. */
static bool next_event(neu_core_t *c, neu_edge_event_t *event, uint64_t until)
{
    for (unsigned i = 0; i < 1000u; ++i) {
        if (c->hal->capture_pop(c->hal->ctx, event)) {
            return true;
        }
        const uint64_t time = now(c);
        if (time >= until) {
            return false;
        }
        const uint32_t us = (uint32_t)((until - time) / NEU_TICKS_PER_US) + 1u;
        if (c->hal->capture_wait(c->hal->ctx, event, us)) {
            return true;
        }
    }
    return false;
}

/* Checks one DRDY edge against START or against the edges before it. */
static bool check_edge(neu_core_t *c, unsigned b, uint64_t ticks)
{
    const uint32_t slot = b + 1u;
    if (!c->acq.have_edge) {
        if (ticks + NEU_FIRST_EDGE_LIMIT_TICKS < c->acq.start_before + NEU_SETTLE_TICKS) {
            count(&c->stats.edges_extra, 1);
            return neu_fail(c, NEU_FAULT_EDGE_EXTRA, slot, ticks);
        }
        if (ticks > c->acq.start_after + NEU_SETTLE_TICKS + NEU_FIRST_EDGE_LIMIT_TICKS) {
            count(&c->stats.edges_missing, 1);
            return neu_fail(c, NEU_FAULT_EDGE_MISSING, slot, ticks);
        }
        return true;
    }
    const uint64_t last = c->acq.last[b];
    if (ticks < last + NEU_PERIOD_TICKS / 2u) { /* also an edge that comes twice or goes back in time */
        count(&c->stats.edges_extra, 1);
        return neu_fail(c, NEU_FAULT_EDGE_EXTRA, slot, ticks);
    }
    const uint64_t period = ticks - last;
    if (period > NEU_PERIOD_TICKS + NEU_EDGE_TIMEOUT_TICKS) {
        count(&c->stats.edges_missing, 1);
        return neu_fail(c, NEU_FAULT_EDGE_MISSING, slot, last + NEU_PERIOD_TICKS);
    }
    const uint32_t p = (uint32_t)period;
    if (c->stats.period_min[b] == 0u || p < c->stats.period_min[b]) {
        c->stats.period_min[b] = p;
    }
    if (p > c->stats.period_max[b]) {
        c->stats.period_max[b] = p;
    }
    bool good = p >= NEU_PERIOD_TICKS - NEU_PERIOD_LIMIT_TICKS && p <= NEU_PERIOD_TICKS + NEU_PERIOD_LIMIT_TICKS;
    /* Compare with the mean of n periods before, without a division: |p - span/n| > limit. */
    const uint32_t edges = c->acq.history_count < NEU_PERIOD_HISTORY ? c->acq.history_count : NEU_PERIOD_HISTORY;
    if (good && edges >= 2u) {
        const int64_t n = (int64_t)edges - 1;
        const uint64_t oldest = c->acq.history[b][(c->acq.history_count - edges) % NEU_PERIOD_HISTORY];
        const int64_t difference = (int64_t)p * n - (int64_t)(last - oldest);
        const int64_t limit = (int64_t)NEU_PERIOD_STEP_TICKS * n;
        good = difference <= limit && difference >= -limit;
    }
    if (!good) {
        count(&c->stats.period_errors, 1);
        return neu_fail(c, NEU_FAULT_PERIOD, slot << 24 | p, last);
    }
    return true;
}

/* One new edge of each fitted chip. */
static bool take_edges(neu_core_t *c, uint64_t edge[2])
{
    const bool pair = c->boards == 3u;
    neu_edge_event_t event;
    const uint64_t expected = c->acq.have_edge ? c->acq.last[0] + NEU_PERIOD_TICKS
                                               : c->acq.start_after + NEU_SETTLE_TICKS;
    if (!next_event(c, &event, expected + NEU_EDGE_TIMEOUT_TICKS)) {
        if (!neu_run_ok(c)) {
            return false; /* the real reason */
        }
        count(&c->stats.edges_missing, 1);
        return neu_fail(c, NEU_FAULT_EDGE_MISSING, pair ? 0u : 1u, expected);
    }
    bool have[2] = {false, false};
    for (unsigned i = 0;; ++i) {
        if (event.source == NEU_EDGE_RUN_OK_FALL) {
            return neu_fail(c, NEU_FAULT_RUN_OK_FELL, 0, event.ticks);
        }
        const unsigned b = event.source == NEU_EDGE_DRDY1_FALL ? 0u : 1u;
        if (have[b] || !fitted(c, b)) {
            count(&c->stats.edges_extra, 1);
            return neu_fail(c, NEU_FAULT_EDGE_EXTRA, b + 1u, event.ticks);
        }
        if (!check_edge(c, b, event.ticks)) {
            return false;
        }
        have[b] = true;
        edge[b] = event.ticks;
        if (!pair || i == 1u) {
            break;
        }
        const uint64_t first = event.ticks;
        const uint64_t until = first + NEU_EDGE_TIMEOUT_TICKS;
        const bool got = next_event(c, &event, until);
        if (!got && !neu_run_ok(c)) {
            return false;
        }
        if (!got || (event.source != NEU_EDGE_RUN_OK_FALL && event.ticks > until)) {
            count(&c->stats.edges_missing, 1);
            return neu_fail(c, NEU_FAULT_EDGE_SECOND_MISSING, 2u - b, first);
        }
    }
    for (unsigned b = 0; b < SLOTS; ++b) {
        const uint32_t lost = fitted(c, b) ? c->hal->capture_lost(c->hal->ctx, (neu_edge_t)b) : 0u;
        if (lost != 0u) {
            count(&c->stats.edges_lost, lost);
            return neu_fail(c, NEU_FAULT_EDGE_LOST, lost, edge[0]);
        }
    }
    if (pair) {
        const uint64_t skew = edge[0] > edge[1] ? edge[0] - edge[1] : edge[1] - edge[0];
        if (skew > c->stats.skew_max) {
            c->stats.skew_max = (uint32_t)skew; /* below 50 us here */
        }
        if (skew > NEU_SKEW_LIMIT_TICKS) {
            count(&c->stats.skew_errors, 1);
            return neu_fail(c, NEU_FAULT_SKEW, (uint32_t)skew, edge[0] < edge[1] ? edge[0] : edge[1]);
        }
    }
    for (unsigned b = 0; b < SLOTS; ++b) {
        c->acq.last[b] = edge[b];
        c->acq.history[b][c->acq.history_count % NEU_PERIOD_HISTORY] = edge[b];
    }
    c->acq.history_count++;
    if (c->acq.history_count == 2u * NEU_PERIOD_HISTORY) {
        c->acq.history_count = NEU_PERIOD_HISTORY; /* same place in the ring, never overflows */
    }
    c->acq.have_edge = true;
    return true;
}

static bool late(neu_core_t *c, uint64_t ticks)
{
    count(&c->stats.reads_late, 1);
    return neu_fail(c, NEU_FAULT_READ_LATE, 0, ticks);
}

/* Status word, SPEC A6 and A6b. The bytes themselves are never changed. */
static bool check_status(neu_core_t *c, unsigned b, const uint8_t *raw, uint64_t ticks)
{
    const uint32_t slot = b + 1u;
    const uint8_t gpio = (uint8_t)(raw[2] << 4);
    if ((raw[0] & 0xF0u) != 0xC0u) {
        count(&c->stats.status_errors, 1);
        return neu_fail(c, NEU_FAULT_STATUS_PREFIX, slot << 8 | raw[0], ticks);
    }
    if (neu_gpio_slot(gpio) != slot) {
        count(&c->stats.status_errors, 1);
        return neu_fail(c, NEU_FAULT_STATUS_SLOT, slot << 8 | raw[2], ticks);
    }
    if (!neu_gpio_power_good(gpio)) {
        count(&c->stats.power_faults, 1);
        return neu_fail(c, NEU_FAULT_BOARD_POWER, slot, ticks);
    }
    return true;
}

bool neu_take_sample(neu_core_t *c, neu_sample_t *sample)
{
    memset(sample, 0, sizeof(*sample));
    if (!neu_run_ok(c) || !take_edges(c, sample->edge)) {
        return false;
    }
    const bool pair = c->boards == 3u;
    const uint64_t first = pair && sample->edge[1] < sample->edge[0] ? sample->edge[1] : sample->edge[0];
    /* The next edge cannot come before this. The clock must be silent 3 us earlier. */
    const uint64_t silent = first + NEU_PERIOD_TICKS - NEU_PERIOD_LIMIT_TICKS - NEU_US(NEU_DRDY_QUIET_US);

    pause_us(c, NEU_DRDY_QUIET_US); /* both edges are in the past, so this is 3 us after the later one */
    for (unsigned b = 0; b < SLOTS; ++b) {
        if (!fitted(c, b)) {
            continue;
        }
        if (now(c) + NEU_US(NEU_READ_BUDGET_US) > silent) {
            return late(c, first);
        }
        if (!neu_read_frame(c, b, sample->raw[b])) {
            return false;
        }
    }
    const uint64_t end = now(c);
    if (end > silent) {
        return late(c, first);
    }
    if (end - first > c->stats.read_end_max) {
        c->stats.read_end_max = (uint32_t)(end - first);
    }
    for (unsigned b = 0; b < SLOTS; ++b) {
        if (fitted(c, b) && !check_status(c, b, sample->raw[b], first)) {
            return false;
        }
    }
    if (pair && ((sample->raw[0][2] ^ sample->raw[1][2]) & 1u) != 0u) {
        count(&c->stats.marker_differs, 1);
    }
    return true;
}
