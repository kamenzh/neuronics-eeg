/* State machine, recordings, faults and commands. */
#include "internal.h"

#include <stdio.h>
#include <string.h>

/* ---- Names ---- */

const char *neu_state_name(neu_state_t state)
{
    static const char *const names[] = {"OFF", "STARTING", "READY", "RUNNING", "STOPPING",
                                        "TESTING", "MEASURING", "REST", "LOCKED", "SIM"};
    return (unsigned)state <= NEU_STATE_SIM ? names[state] : "?";
}

typedef struct {
    neu_fault_t code;
    bool restarts;
    const char *text;
} fault_info_t;

static const fault_info_t *fault_info(neu_fault_t fault)
{
    static const fault_info_t table[] = {
        {NEU_FAULT_RUN_OK_FELL, true, "RUN_OK fell. A supply or the clock of the board failed, or a wire came off."},
        {NEU_FAULT_RUN_OK_LOW, true, "RUN_OK is low and nobody saw when it fell. Throw this recording away."},
        {NEU_FAULT_RUN_OK_TIMEOUT, true, "The board is not ready. Check the EEG supply, the RUN_OK wire and, with one board, the wire in J18."},
        {NEU_FAULT_RUN_OK_STUCK, false, "RUN_OK is high although IF_EN is low. Check the RUN_OK wire."},
        {NEU_FAULT_BOARD_POWER, true, "One board reports bad supplies."},
        {NEU_FAULT_BOARD_POWER_START, false, "One board reports bad supplies. Measure TP5 and TP6."},
        {NEU_FAULT_NO_ANSWER, false, "The ADC of the base does not answer. Check the ribbon."},
        {NEU_FAULT_WRONG_ID, false, "The chip is not an ADS1299-6 or the SPI lines are disturbed. With one board alone, try WAKE 1."},
        {NEU_FAULT_ID_UNSTABLE, false, "Two reads of the ID differ. The SPI lines are disturbed. With one board alone, try WAKE 1."},
        {NEU_FAULT_WRONG_SLOT, false, "The slot code does not fit. Base and expansion are exchanged or a strap is wrong."},
        {NEU_FAULT_BOARD_COUNT, false, "The number of boards is not the expected one."},
        {NEU_FAULT_GPIO_NOT_INPUT, false, "A GPIO pin of the ADC is an output. The reset did not work."},
        {NEU_FAULT_READBACK, false, "A register reads back wrong. The SPI lines are disturbed."},
        {NEU_FAULT_WRITE_REFUSED, false, "The firmware tried to write a forbidden register value. This is an error in the firmware."},
        {NEU_FAULT_SUPPLY_RANGE, false, "The ADC measured a supply outside the limits. Measure TP5 and TP6."},
        {NEU_FAULT_SPI_ERROR, true, "The SPI driver reported an error."},
        {NEU_FAULT_READ_LATE, true, "The controller was too slow for one sample."},
        {NEU_FAULT_EDGE_MISSING, true, "No DRDY edge came in time."},
        {NEU_FAULT_EDGE_SECOND_MISSING, true, "Only one of the two boards had a DRDY edge."},
        {NEU_FAULT_EDGE_EXTRA, true, "A DRDY edge came too early."},
        {NEU_FAULT_SKEW, true, "The two boards are not in step."},
        {NEU_FAULT_PERIOD, true, "The time between two samples is wrong. A master clock was lost or added."},
        {NEU_FAULT_EDGE_LOST, true, "The controller lost DRDY edges."},
        {NEU_FAULT_EDGE_AFTER_STOP, true, "The ADC does not stop. Check the START line."},
        {NEU_FAULT_STATUS_PREFIX, true, "A sample had a wrong status word."},
        {NEU_FAULT_STATUS_SLOT, true, "A sample had a wrong slot code."},
        {NEU_FAULT_INDEX_LIMIT, false, "The recording reached its longest length."},
        {NEU_FAULT_INTERNAL, false, "Impossible state in the firmware. This is an error in the firmware."},
    };
    for (size_t i = 0; i < sizeof(table) / sizeof(table[0]); ++i) {
        if (table[i].code == fault) {
            return &table[i];
        }
    }
    return NULL;
}

const char *neu_fault_text(neu_fault_t fault)
{
    const fault_info_t *info = fault_info(fault);
    return info != NULL ? info->text : "No fault.";
}

bool neu_fault_restarts(neu_fault_t fault)
{
    const fault_info_t *info = fault_info(fault);
    return info != NULL && info->restarts;
}

/* ---- Packets ---- */

static void put(neu_core_t *c, uint8_t type, const void *body, size_t length)
{
    const uint8_t flags = c->state == NEU_STATE_SIM ? NEU_FLAG_SYNTHETIC : 0u;
    (void)neu_stream_put_note(c->stream, type, flags, c->rec.session, c->rec.epoch, body, length);
}

static void put_state(neu_core_t *c, bool will_restart)
{
    static const uint32_t normal_ms[] = {0, NEU_REST_MS, NEU_RUN_OK_TIMEOUT_MS, NEU_RUN_OK_STABLE_MS,
                                         NEU_VCAP_WAIT_MS, 0, 0, NEU_REFERENCE_WAIT_MS, 120, 0};
    const neu_state_packet_t packet = {
        .ticks = now(c), .state = (uint8_t)c->state, .step = (uint8_t)c->step,
        .fault = (uint16_t)c->last_fault, .restarts = c->restarts, .will_restart = will_restart,
        .boards = c->boards, .detail = c->fault.detail,
        .expected_ms = c->state == NEU_STATE_STARTING ? normal_ms[c->step]
                       : c->state == NEU_STATE_REST   ? NEU_REST_MS : 0u,
    };
    uint8_t body[NEU_STATE_BODY];
    put(c, NEU_PKT_STATE, body, neu_state_encode(&packet, body));
}

static void go(neu_core_t *c, neu_state_t state, neu_step_t step)
{
    c->state = state;
    c->step = step;
    put_state(c, state == NEU_STATE_REST);
}

static void put_config(neu_core_t *c)
{
    for (unsigned b = 0; b < SLOTS; ++b) {
        if (fitted(c, b)) {
            neu_config_packet_t packet = {.slot = (uint8_t)(b + 1u)};
            memcpy(packet.registers, c->board[b].registers, NEU_REG_COUNT);
            uint8_t body[NEU_CONFIG_BODY];
            put(c, NEU_PKT_CONFIG, body, neu_config_encode(&packet, body));
        }
    }
}

static void put_stats(neu_core_t *c)
{
    neu_stats_t *s = &c->stats;
    s->now = now(c);
    s->state = (uint8_t)c->state;
    s->step = (uint8_t)c->step;
    s->boards = c->boards;
    s->restarts = c->restarts;
    s->last_fault = (uint16_t)c->last_fault;
    s->samples_unsent = atomic_load_explicit(&c->stream->unsent, memory_order_relaxed);
    s->control_lost = c->stream->notes_lost;
    s->queue_depth = neu_stream_depth(c->stream);
    s->queue_size = c->stream->size;
    s->queue_max = c->stream->depth_max;
    uint8_t body[NEU_STATS_BODY];
    put(c, NEU_PKT_STATS, body, neu_stats_encode(s, body));
}

static void put_text(neu_core_t *c, uint8_t type, const char *text)
{
    const size_t length = strlen(text);
    put(c, type, text, length < NEU_NOTE_BODY_MAX ? length : NEU_NOTE_BODY_MAX);
}

/* A string for JSON: anything that would need an escape becomes '_'. */
static void clean(char *out, size_t size, const char *in)
{
    size_t n = 0;
    for (; in != NULL && in[n] != '\0' && n + 1u < size; ++n) {
        const char ch = in[n];
        out[n] = ch >= ' ' && ch <= '~' && ch != '"' && ch != '\\' ? ch : '_';
    }
    out[n] = '\0';
}

static void put_hello(neu_core_t *c)
{
    char version[24], git[48], reason[32];
    clean(version, sizeof(version), c->build.version);
    clean(git, sizeof(git), c->build.git);
    clean(reason, sizeof(reason), c->build.reset_reason);
    (void)snprintf(c->text, sizeof(c->text),
                   "{\"protocol\":4,\"firmware\":\"%s\",\"git\":\"%s\",\"dirty\":%s,\"build\":\"%s\","
                   "\"reset_reason\":\"%s\",\"boot_id\":%lu,\"state\":\"%s\",\"boards\":%u,\"sps\":%u,"
                   "\"spi_hz\":%lu,\"ticks_per_us\":%u,\"queue_seconds\":%lu,\"synthetic\":%s,\"hardware_tested\":false,"
                   "\"notice\":\"Bench only. Never connect electrodes to people or animals.\"}",
                   version, git, c->build.dirty ? "true" : "false", c->build.debug ? "debug" : "release",
                   reason, (unsigned long)c->stream->boot_id, neu_state_name(c->state), c->boards,
                   NEU_SAMPLE_RATE, (unsigned long)NEU_SPI_HZ, NEU_TICKS_PER_US,
                   (unsigned long)(c->stream->size / NEU_SAMPLE_RATE), c->state == NEU_STATE_SIM ? "true" : "false");
    put_text(c, NEU_PKT_HELLO, c->text);
}

/* ---- Recordings ---- */

static void begin_recording(neu_core_t *c, uint64_t start)
{
    if (c->rec.new_session) {
        c->rec.session++;
        c->rec.epoch = 0;
    } else {
        c->rec.epoch++;
    }
    c->rec.new_session = false;
    c->rec.active = true;
    c->rec.start = start;
    c->rec.next_index = 0;
    c->rec.good = c->rec.discarded = c->rec.lost = 0;
    c->rec.last_good = NEU_INDEX_NONE;
    c->rec.last_good_edge = 0;
    c->rec.hold_first = c->rec.hold_count = 0;
    count(&c->stats.recordings, 1);

    const neu_begin_t packet = {
        .start = start, .boards = c->boards, .mode = (uint8_t)c->input.mode, .gain = c->input.gain,
        .bias = c->bias, .rate = NEU_SAMPLE_RATE, .hold_us = NEU_HOLD_US,
        .previous_fault = c->rec.epoch != 0u ? (uint16_t)c->last_fault : 0u,
    };
    uint8_t body[NEU_BEGIN_BODY];
    put(c, NEU_PKT_BEGIN, body, neu_begin_encode(&packet, body));
}

/* The sample is only held back here. It becomes good in release(). */
static bool hold(neu_core_t *c, neu_sample_t *sample)
{
    if (c->rec.hold_count == NEU_HOLD_SLOTS) {
        return neu_fail(c, NEU_FAULT_INTERNAL, 1, now(c));
    }
    sample->index = c->rec.next_index;
    sample->session = c->rec.session;
    sample->epoch = c->rec.epoch;
    sample->flags = c->state == NEU_STATE_SIM ? NEU_FLAG_SYNTHETIC : 0u;
    sample->boards = c->boards;
    sample->mode = (uint8_t)c->input.mode;
    sample->gain = c->input.gain;
    sample->bias = c->bias;
    c->rec.hold[(c->rec.hold_first + c->rec.hold_count) % NEU_HOLD_SLOTS] = *sample;
    c->rec.hold_count++;
    c->rec.next_index++;
    count(&c->stats.samples_read, 1);
    /* GPIO1, the marker line, SPEC A6b: only reported. */
    if (c->boards == 3u && ((sample->raw[0][2] ^ sample->raw[1][2]) & 1u) != 0u) {
        count(&c->stats.marker_differs, 1);
    }
    return true;
}

/* time must be read before the caller checked for faults: only then is it certain that nothing
 * happened until then. */
static void release(neu_core_t *c, uint64_t time)
{
    while (c->rec.hold_count != 0u) {
        const neu_sample_t *s = &c->rec.hold[c->rec.hold_first];
        const uint64_t edge = s->edge[0] > s->edge[1] ? s->edge[0] : s->edge[1];
        if (time < edge + NEU_US(NEU_HOLD_US)) {
            return;
        }
        c->rec.good++;
        c->rec.last_good = s->index;
        c->rec.last_good_edge = edge;
        count(&c->stats.samples_good, 1);
        if (!neu_stream_put_sample(c->stream, s)) {
            c->rec.lost++;
            count(&c->stats.samples_lost, 1);
        }
        c->rec.hold_first = (c->rec.hold_first + 1u) % NEU_HOLD_SLOTS;
        c->rec.hold_count--;
    }
}

static void end_recording(neu_core_t *c, neu_fault_t cause, uint32_t detail, uint64_t end, bool start_unknown)
{
    if (!c->rec.active) {
        return;
    }
    c->rec.active = false;
    c->rec.discarded = c->rec.hold_count;
    count(&c->stats.samples_discarded, c->rec.hold_count);
    c->rec.hold_count = 0;
    /* Released samples are 20 ms old and were checked then. If a fault still began before one
     * of them, or if nobody knows when it began, nothing of the recording can be trusted. */
    const uint64_t disturbed = cause == NEU_FAULT_RUN_OK_FELL ? NEU_US(NEU_DISTURBED_US) : 0u;
    const bool invalid = start_unknown || (cause != NEU_FAULT_NONE && c->rec.good != 0u &&
                                           end < c->rec.last_good_edge + disturbed);
    const neu_end_t packet = {
        .cause = (uint16_t)cause, .flags = invalid ? NEU_END_ALL_INVALID : 0u, .start = c->rec.start,
        .end = end, .read = c->rec.next_index, .good = c->rec.good, .discarded = c->rec.discarded,
        .lost = c->rec.lost, .last_good = c->rec.last_good, .detail = detail,
    };
    uint8_t body[NEU_END_BODY];
    put(c, NEU_PKT_END, body, neu_end_encode(&packet, body));
}

/* ---- Off and faults ---- */

static void put_test(neu_core_t *c, neu_test_progress_t progress)
{
    c->test.progress = (uint8_t)progress;
    uint8_t body[NEU_SPITEST_BODY];
    put(c, NEU_PKT_SPITEST, body, neu_spitest_encode(&c->test, body));
}

static void switch_off(neu_core_t *c)
{
    /* First, because IF_EN low pulls RUN_OK low, and that is no fault. */
    c->hal->capture_disarm(c->hal->ctx, (1u << NEU_EDGE_COUNT) - 1u);
    neu_pins_off(c);
    c->hal->fault_clear(c->hal->ctx); /* nothing is armed and IF_EN is low */
    c->safe_since = now(c);
    c->bias = NEU_BIAS_OFF;
    c->bias_armed = NEU_BIAS_OFF;
    c->acq.on = false;
}

void neu_core_emergency_off(neu_core_t *c)
{
    switch_off(c);
}

static void turn_off(neu_core_t *c)
{
    switch_off(c);
    c->record_when_ready = false;
    c->off_after_stop = false;
    c->fault = (neu_pending_fault_t){0};
    go(c, NEU_STATE_OFF, NEU_STEP_NONE);
}

static void handle_fault(neu_core_t *c)
{
    if (c->fault.code == NEU_FAULT_NONE) {
        return;
    }
    /* If RUN_OK fell as well, that is the reason and not the consequence. A failing supply can
     * disturb DRDY or the status word some microseconds before RUN_OK falls, so wait for it.
     * RUN_OK_LOW stays: an edge after it is a loose wire, and does not tell when it began. */
    uint64_t ticks = 0;
    if (c->fault.code != NEU_FAULT_RUN_OK_FELL && c->fault.code != NEU_FAULT_RUN_OK_LOW) {
        pause_us(c, NEU_CAUSE_WAIT_US);
        if (c->hal->fault_latched(c->hal->ctx, &ticks)) {
            c->fault = (neu_pending_fault_t){NEU_FAULT_RUN_OK_FELL, 0, ticks, false};
        }
    }
    switch_off(c);

    const neu_pending_fault_t f = c->fault;
    count(&c->stats.faults, 1);
    if (f.code == NEU_FAULT_RUN_OK_FELL || f.code == NEU_FAULT_RUN_OK_LOW) {
        count(&c->stats.run_ok_falls, 1);
    } else if (f.code == NEU_FAULT_SPI_ERROR) {
        count(&c->stats.spi_errors, 1);
    } else if (f.code == NEU_FAULT_BOARD_POWER_START) {
        count(&c->stats.power_faults, 1);
    }
    c->last_fault = f.code;
    const bool was_running = c->state == NEU_STATE_RUNNING;
    end_recording(c, f.code, f.detail, f.ticks, f.start_unknown);
    if (c->state == NEU_STATE_TESTING) {
        put_test(c, NEU_TEST_FAULT);
    }
    put_text(c, NEU_PKT_LOG, neu_fault_text(f.code));

    /* A recording goes on as a new one only if the user did not want to stop. */
    c->record_when_ready = was_running || (c->state == NEU_STATE_STARTING && c->record_when_ready);
    if (c->off_after_stop) {
        c->off_after_stop = false;
        c->record_when_ready = false;
        go(c, NEU_STATE_OFF, NEU_STEP_NONE);
    } else if (neu_fault_restarts(f.code) && c->restarts < NEU_RESTARTS_MAX) {
        go(c, NEU_STATE_REST, NEU_STEP_NONE);
    } else {
        c->record_when_ready = false;
        go(c, NEU_STATE_LOCKED, NEU_STEP_NONE);
        put_text(c, NEU_PKT_LOG, neu_fault_restarts(f.code)
                                     ? "Off after three new starts. Find the cause, then send WAKE."
                                     : "Off. Find the cause, then send WAKE.");
    }
    c->fault = (neu_pending_fault_t){0};
}

/* ---- Start sequence, BENCH C3 ---- */

static void pause_until(neu_core_t *c, uint64_t time)
{
    const uint64_t t = now(c);
    if (t < time) {
        const uint64_t us = (time - t) / NEU_TICKS_PER_US + 1u;
        pause_us(c, us < NEU_WAIT_SLICE_US ? (uint32_t)us : NEU_WAIT_SLICE_US);
    }
}

/* Empties the event queue while no conversion runs. DRDY may move during power-up. */
static bool drop_edges(neu_core_t *c)
{
    neu_edge_event_t event;
    for (unsigned i = 0; i < 64u && c->hal->capture_pop(c->hal->ctx, &event); ++i) {
        if (event.source == NEU_EDGE_RUN_OK_FALL) {
            return neu_fail(c, NEU_FAULT_RUN_OK_FELL, 0, event.ticks);
        }
    }
    return true;
}

/* True when the pause of this step is over and RUN_OK never fell. */
static bool pause_over(neu_core_t *c)
{
    if (!drop_edges(c) || !neu_run_ok(c)) {
        return false;
    }
    if (now(c) >= c->deadline) {
        return true;
    }
    pause_until(c, c->deadline);
    return false;
}

static void next_step(neu_core_t *c, neu_step_t step, uint32_t wait_ms)
{
    c->deadline = now(c) + NEU_MS(wait_ms);
    go(c, NEU_STATE_STARTING, step);
}

static void start_up(neu_core_t *c)
{
    c->boards = 0;
    memset(c->board, 0, sizeof(c->board));
    memset(c->quiet_period, 0, sizeof(c->quiet_period));
    next_step(c, NEU_STEP_PINS, 0);
}

static bool start_supply(neu_core_t *c, uint8_t reason)
{
    memset(&c->supply, 0, sizeof(c->supply));
    c->supply.reason = reason;
    return neu_conversions_start(c);
}

static uint16_t millivolts(int64_t sum, int64_t samples, int64_t factor)
{
    /* DS 9.5.1: code x 4500 mV / 2^23 at gain 1. */
    const int64_t mv = sum <= 0 ? 0 : (sum * factor * 4500 / samples + (1 << 22)) >> 23;
    return mv > UINT16_MAX ? UINT16_MAX : (uint16_t)mv;
}

/* True if inside the limits, sends SUPPLY in any case. */
static bool judge_supply(neu_core_t *c)
{
    neu_supply_t p = {.reason = c->supply.reason, .boards = c->boards, .averaged = NEU_SUPPLY_AVERAGE};
    for (unsigned b = 0; b < SLOTS; ++b) {
        if (!fitted(c, b)) {
            continue;
        }
        const int64_t *sum = c->supply.sum[b];
        bool good = true;
        for (unsigned i = 0; i < 6u; ++i) {
            /* Channels 3 and 4 see DVDD/4, the others AVDD/2 (DS 9.3.1.1.4). Each one must fit. */
            const bool dvdd = i == 2u || i == 3u;
            const uint16_t mv = millivolts(sum[i], NEU_SUPPLY_AVERAGE, dvdd ? 4 : 2);
            good = good && mv >= (dvdd ? NEU_DVDD_MIN_MV : NEU_AVDD_MIN_MV) &&
                   mv <= (dvdd ? NEU_DVDD_MAX_MV : NEU_AVDD_MAX_MV);
            p.board[b].code[i] = (int32_t)(sum[i] / (int64_t)NEU_SUPPLY_AVERAGE);
        }
        p.board[b].avdd_mv = millivolts(sum[0] + sum[1] + sum[4] + sum[5], 4 * NEU_SUPPLY_AVERAGE, 2);
        p.board[b].dvdd_mv = millivolts(sum[2] + sum[3], 2 * NEU_SUPPLY_AVERAGE, 4);
        if (!good) {
            p.outside |= (uint8_t)(1u << b);
        }
    }
    uint8_t body[NEU_SUPPLY_BODY];
    put(c, NEU_PKT_SUPPLY, body, neu_supply_encode(&p, body));
    return p.outside == 0u || neu_fail(c, NEU_FAULT_SUPPLY_RANGE, p.outside, now(c));
}

/* The first edges of the supply measurement: no SPI, so that nothing can disturb the master clock.
 * They give the period that all later ones are compared with. Never true: more is to come. */
static bool quiet_edge(neu_core_t *c)
{
    uint64_t edge[2] = {0, 0};
    if (!neu_take_edges(c, edge)) {
        return false;
    }
    if (c->supply.count++ == 0u) {
        memcpy(c->supply.first_edge, edge, sizeof(edge));
    }
    if (c->supply.count == NEU_SUPPLY_SKIP) {
        for (unsigned b = 0; b < SLOTS; ++b) {
            if (fitted(c, b)) {
                if (c->stats.period_max[b] - c->stats.period_min[b] > NEU_PERIOD_STEP_TICKS) {
                    count(&c->stats.period_errors, 1);
                    return neu_fail(c, NEU_FAULT_PERIOD, (b + 1u) << 24 | c->stats.period_max[b], edge[b]);
                }
                c->quiet_period[b] = (uint32_t)((edge[b] - c->supply.first_edge[b] + 1u) / (NEU_SUPPLY_SKIP - 1u));
            }
        }
    }
    return false;
}

/* One piece of the supply measurement. True when it is finished and good. */
static bool measure_supply(neu_core_t *c)
{
    if (c->acq.draining) {
        return neu_conversions_ended(c) && judge_supply(c);
    }
    if (c->supply.count < NEU_SUPPLY_SKIP) {
        return quiet_edge(c);
    }
    neu_sample_t sample;
    if (!neu_take_sample(c, &sample)) {
        return false;
    }
    c->supply.count++;
    for (unsigned b = 0; b < SLOTS; ++b) {
        for (unsigned i = 0; i < 6u; ++i) {
            c->supply.sum[b][i] += neu_code24(&sample.raw[b][3u + 3u * i]);
        }
    }
    if (c->supply.count == NEU_SUPPLY_SKIP + NEU_SUPPLY_AVERAGE) {
        neu_conversions_stop(c);
    }
    return false;
}

static const neu_input_t supply_input = {NEU_MODE_SUPPLY, 1};

static void start_recording(neu_core_t *c)
{
    /* Nothing may have changed since the configuration was written. */
    if (!neu_verify(c, c->input) || !neu_conversions_start(c)) {
        return;
    }
    begin_recording(c, c->acq.start_before);
    put_config(c);
    go(c, NEU_STATE_RUNNING, NEU_STEP_NONE);
}

static void starting(neu_core_t *c)
{
    switch (c->step) {
    case NEU_STEP_PINS:
        if (now(c) < c->safe_since + NEU_MS(NEU_REST_MS)) {
            pause_until(c, c->safe_since + NEU_MS(NEU_REST_MS));
            return;
        }
        neu_pins_off(c);
        if (c->hal->pin_read(c->hal->ctx, NEU_PIN_RUN_OK)) {
            (void)neu_fail(c, NEU_FAULT_RUN_OK_STUCK, 0, now(c));
            return;
        }
        c->hal->capture_arm(c->hal->ctx, (1u << NEU_EDGE_COUNT) - 1u);
        pin(c, NEU_PIN_IF_EN, true);
        next_step(c, NEU_STEP_WAIT_RUN_OK, NEU_RUN_OK_TIMEOUT_MS);
        return;

    case NEU_STEP_WAIT_RUN_OK: {
        /* Low is normal here, but a fall is not. */
        uint64_t ticks = 0;
        if (c->hal->fault_latched(c->hal->ctx, &ticks)) {
            (void)neu_fail(c, NEU_FAULT_RUN_OK_FELL, 0, ticks);
        } else if (!drop_edges(c)) {
            return;
        } else if (c->hal->pin_read(c->hal->ctx, NEU_PIN_RUN_OK)) {
            next_step(c, NEU_STEP_RUN_OK_STABLE, NEU_RUN_OK_STABLE_MS);
        } else if (now(c) >= c->deadline) {
            (void)neu_fail(c, NEU_FAULT_RUN_OK_TIMEOUT, 0, now(c));
        } else {
            pause_until(c, c->deadline);
        }
        return;
    }

    case NEU_STEP_RUN_OK_STABLE:
        if (pause_over(c)) {
            pin(c, NEU_PIN_PWDN_N, true);
            pin(c, NEU_PIN_RESET_N, true);
            next_step(c, NEU_STEP_WAIT_VCAP, NEU_VCAP_WAIT_MS);
        }
        return;

    case NEU_STEP_WAIT_VCAP:
        if (pause_over(c)) {
            next_step(c, NEU_STEP_RESET, 0);
        }
        return;

    case NEU_STEP_RESET:
        pin(c, NEU_PIN_RESET_N, false);
        pause_us(c, NEU_RESET_LOW_US);
        pin(c, NEU_PIN_RESET_N, true);
        pause_us(c, NEU_RESET_WAIT_US);
        if (neu_identify(c)) {
            next_step(c, NEU_STEP_CONFIG, 0);
        }
        return;

    case NEU_STEP_CONFIG:
        /* Already with the inputs of the supply measurement, so that they settle, too. */
        if (neu_configure(c, supply_input)) {
            next_step(c, NEU_STEP_WAIT_REFERENCE, NEU_REFERENCE_WAIT_MS);
        }
        return;

    case NEU_STEP_WAIT_REFERENCE:
        if (pause_over(c) && start_supply(c, 0)) {
            go(c, NEU_STATE_STARTING, NEU_STEP_SUPPLY);
        }
        return;

    case NEU_STEP_SUPPLY:
        if (measure_supply(c)) {
            next_step(c, NEU_STEP_FINAL_CONFIG, 0);
        }
        return;

    case NEU_STEP_FINAL_CONFIG:
        if (!neu_configure(c, c->input)) {
            return;
        }
        if (c->record_when_ready) {
            c->record_when_ready = false;
            start_recording(c);
            /* A fault right here must not forget that the user wants a recording. */
            c->record_when_ready = c->fault.code != NEU_FAULT_NONE;
        } else {
            go(c, NEU_STATE_READY, NEU_STEP_NONE);
            put_config(c);
        }
        return;

    default:
        (void)neu_fail(c, NEU_FAULT_INTERNAL, 2, now(c));
    }
}

/* ---- Running ---- */

/* Reads and checks the next sample, and lets those out that are old enough. */
static bool record_one(neu_core_t *c)
{
    neu_sample_t sample;
    if (!neu_take_sample(c, &sample) || !hold(c, &sample)) {
        return false;
    }
    const uint64_t time = now(c);
    if (!neu_run_ok(c)) {
        return false;
    }
    release(c, time);
    return true;
}

static void running(neu_core_t *c)
{
    if (record_one(c) && c->rec.next_index == NEU_INDEX_NONE) {
        (void)neu_fail(c, NEU_FAULT_INDEX_LIMIT, 0, now(c));
    }
}

/* One more sample is read before START goes low. Its checks find everything that went wrong while
 * the command was waiting: a dead clock, lost edges, samples that were overwritten. */
static void stopping(neu_core_t *c)
{
    if (!c->acq.draining) {
        if (record_one(c)) {
            neu_conversions_stop(c);
            c->rec.end = now(c);
        }
        return;
    }
    if (!neu_conversions_ended(c)) {
        return;
    }
    /* Every sample is older than the hold-back now, however long the task was held up. */
    const uint64_t time = now(c);
    if (!neu_run_ok(c)) {
        return;
    }
    release(c, time);
    end_recording(c, NEU_FAULT_NONE, 0, c->rec.end, false);
    if (c->off_after_stop) {
        turn_off(c);
    } else {
        go(c, NEU_STATE_READY, NEU_STEP_NONE);
    }
}

/* ---- SPI tests, BENCH C4 ---- */

static void end_test(neu_core_t *c, neu_test_progress_t progress)
{
    if (neu_configure(c, c->input)) {
        put_test(c, progress);
        go(c, NEU_STATE_READY, NEU_STEP_NONE);
    }
}

static void note_wrong(neu_core_t *c, unsigned b, uint8_t address, uint8_t expected, uint8_t read)
{
    if (c->test.first_slot == 0u) {
        c->test.first_slot = (uint8_t)(b + 1u);
        c->test.first_round = c->test.rounds_done;
        c->test.first_register = address;
        c->test.first_expected = expected;
        c->test.first_read = read;
    }
}

/* CH7SET and CH8SET do not exist on this chip, but what they gave once they must always give. */
static uint8_t test_mask(uint8_t address)
{
    return address == NEU_REG_ID || address == NEU_REG_CH7SET || address == NEU_REG_CH8SET
               ? 0xFF : neu_register_mask(address);
}

static bool is_channel(uint8_t address) { return address >= NEU_REG_CH1SET && address < NEU_REG_CH7SET; }

static bool test_round(neu_core_t *c, unsigned b)
{
    uint8_t expected[NEU_REG_COUNT];
    uint8_t read[NEU_REG_COUNT];
    memcpy(expected, c->board[b].registers, sizeof(expected));
    for (uint8_t i = 0; i < 6u; ++i) {
        expected[NEU_REG_CH1SET + i] = neu_test_pattern(c->test.rounds_done, i);
    }
    if (!neu_write_registers(c, b, NEU_REG_CH1SET, &expected[NEU_REG_CH1SET], 6) ||
        !neu_read_registers(c, b, 0, read, NEU_REG_COUNT, NEU_SAMPLE_NORMAL)) {
        return false;
    }
    uint32_t wrong = 0;
    bool config_wrong = false;
    for (uint8_t a = 0; a < NEU_REG_COUNT; ++a) {
        const uint8_t mask = test_mask(a);
        const uint8_t difference = (uint8_t)((read[a] ^ expected[a]) & mask);
        c->test.bits[b] += (unsigned)__builtin_popcount(mask);
        if (difference != 0u) {
            wrong += (unsigned)__builtin_popcount(difference);
            note_wrong(c, b, a, expected[a], read[a]);
            config_wrong = config_wrong || !is_channel(a);
        }
    }
    if (wrong != 0u) {
        count(&c->test.wrong_bits[b], wrong);
        count(&c->test.wrong_rounds[b], 1);
    }
    if (!config_wrong) {
        return true;
    }
    /* Read once more. If a register outside the channels is really changed, then BIAS or the
     * clock settings may be wrong: stop at once. Otherwise only the read was disturbed. */
    if (!neu_read_registers(c, b, 0, read, NEU_REG_COUNT, NEU_SAMPLE_NORMAL)) {
        return false;
    }
    for (uint8_t a = 0; a < NEU_REG_COUNT; ++a) {
        if (!is_channel(a) && ((read[a] ^ expected[a]) & test_mask(a)) != 0u) {
            return neu_fail(c, NEU_FAULT_READBACK, (uint32_t)(b + 1u) << 16 | (uint32_t)a << 8 | read[a], now(c));
        }
    }
    return true;
}

static void testing(neu_core_t *c)
{
    if (!drop_edges(c)) {
        return;
    }
    for (unsigned b = 0; b < SLOTS; ++b) {
        if (fitted(c, b) && !test_round(c, b)) {
            return;
        }
    }
    c->test.rounds_done++;
    if (c->test.rounds_done == c->test.rounds_wanted) {
        end_test(c, NEU_TEST_FINISHED);
    } else if (c->test.rounds_done % NEU_SPITEST_REPORT == 0u) {
        put_test(c, NEU_TEST_RUNNING);
    }
}

static void start_test(neu_core_t *c, uint8_t kind, uint32_t rounds)
{
    memset(&c->test, 0, sizeof(c->test));
    c->test.kind = kind;
    c->test.boards = c->boards;
    c->test.rounds_wanted = rounds;
}

static bool test_id(neu_core_t *c)
{
    start_test(c, 2, NEU_IDTEST_READS);
    for (; c->test.rounds_done < NEU_IDTEST_READS; c->test.rounds_done++) {
        for (unsigned b = 0; b < SLOTS; ++b) {
            const uint32_t wrong_before = c->test.wrong_bits[b];
            for (unsigned late = 0; fitted(c, b) && late < 2u; ++late) {
                uint8_t id = 0;
                if (!neu_read_registers(c, b, NEU_REG_ID, &id, 1,
                                        late != 0u ? NEU_SAMPLE_HALF_CLOCK_LATER : NEU_SAMPLE_FALLING_EDGE)) {
                    put_test(c, NEU_TEST_FAULT);
                    return false;
                }
                const uint8_t difference = id ^ c->board[b].id;
                c->test.bits[b] += 8u;
                if (difference == 0u) {
                    (late != 0u ? c->test.id_good_late : c->test.id_good)[b]++;
                } else {
                    note_wrong(c, b, NEU_REG_ID, c->board[b].id, id);
                    count(&c->test.wrong_bits[b], (unsigned)__builtin_popcount(difference));
                }
            }
            count(&c->test.wrong_rounds[b], c->test.wrong_bits[b] != wrong_before ? 1u : 0u);
        }
    }
    put_test(c, NEU_TEST_FINISHED);
    return true;
}

/* ---- Synthetic source. Touches no pin and no SPI. ---- */

static void start_sim(neu_core_t *c, uint8_t boards)
{
    c->boards = boards;
    c->restarts = 0;
    c->last_fault = NEU_FAULT_NONE;
    c->rec.new_session = true;
    c->state = NEU_STATE_SIM; /* before the packets, so that they are marked */
    begin_recording(c, now(c));
    put_state(c, false);
    put_text(c, NEU_PKT_LOG, "SYNTHETIC data. This is not a measurement.");
}

static void simulating(neu_core_t *c)
{
    const uint64_t edge = c->rec.start + (uint64_t)(c->rec.next_index + 1u) * NEU_PERIOD_TICKS;
    if (now(c) < edge) {
        pause_until(c, edge);
        return;
    }
    neu_sample_t s;
    memset(&s, 0, sizeof(s));
    for (unsigned b = 0; b < SLOTS; ++b) {
        if (!fitted(c, b)) {
            continue;
        }
        s.edge[b] = edge + 4u * b;
        memcpy(s.raw[b], "SYN", 3); /* a real status word starts with 1100, 'S' is 0101 */
        for (unsigned i = 0; i < 6u; ++i) {
            /* PROTOCOL.md, DATA: triangle with as many Hz as the number of the channel */
            const uint32_t channel = 6u * b + i + 1u;
            const uint32_t p = (uint32_t)((uint64_t)c->rec.next_index * channel % 250u);
            const uint32_t code = (uint32_t)(((int32_t)(p < 125u ? p : 250u - p) - 62) * 18);
            s.raw[b][3u + 3u * i] = (uint8_t)(code >> 16);
            s.raw[b][4u + 3u * i] = (uint8_t)(code >> 8);
            s.raw[b][5u + 3u * i] = (uint8_t)code;
        }
    }
    /* Late by more than 4 ms: the samples come faster until they have caught up. */
    if (hold(c, &s)) {
        release(c, now(c));
        if (c->rec.next_index == NEU_INDEX_NONE) {
            (void)neu_fail(c, NEU_FAULT_INDEX_LIMIT, 0, now(c));
        }
    }
}

static void stop_sim(neu_core_t *c)
{
    release(c, UINT64_MAX);
    end_recording(c, NEU_FAULT_NONE, 0, now(c), false);
    c->boards = 0;
    go(c, NEU_STATE_OFF, NEU_STEP_NONE);
}

/* ---- Main step ---- */

bool neu_core_init(neu_core_t *c, const neu_hal_t *hal, neu_stream_t *stream, const neu_build_t *build)
{
    if (hal == NULL || stream == NULL || stream->samples == NULL || build == NULL || hal->now_ticks == NULL ||
        hal->delay_us == NULL || hal->pin_write == NULL || hal->pin_read == NULL || hal->spi_transfer == NULL ||
        hal->capture_arm == NULL || hal->capture_disarm == NULL || hal->capture_pop == NULL ||
        hal->capture_wait == NULL || hal->capture_lost == NULL || hal->fault_latched == NULL ||
        hal->fault_clear == NULL) {
        return false;
    }
    memset(c, 0, sizeof(*c));
    c->hal = hal;
    c->stream = stream;
    c->build = *build;
    c->stream->build_flags = build->debug ? NEU_FLAG_DEBUG_BUILD : 0u;
    c->input = (neu_input_t){NEU_MODE_NORMAL, 12};
    switch_off(c);
    c->next_stats = c->safe_since + NEU_MS(NEU_STATS_MS);
    put_hello(c);
    go(c, NEU_STATE_OFF, NEU_STEP_NONE);
    return true;
}

void neu_core_step(neu_core_t *c)
{
    switch (c->state) {
    case NEU_STATE_OFF:
    case NEU_STATE_LOCKED:
        pause_us(c, NEU_WAIT_SLICE_US);
        break;
    case NEU_STATE_STARTING:
        starting(c);
        break;
    case NEU_STATE_READY:
        c->deadline = UINT64_MAX;
        (void)pause_over(c);
        break;
    case NEU_STATE_RUNNING:
        running(c);
        break;
    case NEU_STATE_STOPPING:
        stopping(c);
        break;
    case NEU_STATE_TESTING:
        testing(c);
        break;
    case NEU_STATE_MEASURING:
        if (measure_supply(c) && neu_configure(c, c->input)) {
            go(c, NEU_STATE_READY, NEU_STEP_NONE);
        }
        break;
    case NEU_STATE_REST:
        if (now(c) < c->safe_since + NEU_MS(NEU_REST_MS)) {
            pause_until(c, c->safe_since + NEU_MS(NEU_REST_MS));
        } else {
            c->restarts++;
            start_up(c);
        }
        break;
    case NEU_STATE_SIM:
        simulating(c);
        break;
    default:
        (void)neu_fail(c, NEU_FAULT_INTERNAL, 3, now(c));
    }
    handle_fault(c);
    if (now(c) >= c->next_stats) {
        c->next_stats = now(c) + NEU_MS(NEU_STATS_MS);
        if (neu_stream_notes(c->stream) < NEU_STATS_NOTES_MAX) {
            put_stats(c);
        }
    }
}

/* ---- Commands ---- */

static void reply(neu_core_t *c, neu_command_kind_t kind, const char *problem)
{
    const char *name = neu_command_name(kind);
    if (problem == NULL) {
        (void)snprintf(c->text, sizeof(c->text), "OK %s", name);
    } else {
        count(&c->stats.commands_refused, 1);
        (void)snprintf(c->text, sizeof(c->text), "ERR %s %s", name, problem);
    }
    put_text(c, NEU_PKT_REPLY, c->text);
}

/* Is the command possible in this state? */
static bool state_fits(const neu_core_t *c, neu_command_kind_t kind)
{
    const bool off = c->state == NEU_STATE_OFF;
    const bool ready = c->state == NEU_STATE_READY;
    const bool locked = c->state == NEU_STATE_LOCKED;
    switch (kind) {
    case NEU_CMD_WAKE:
    case NEU_CMD_REBOOT:
        return off || locked;
    case NEU_CMD_MODE:
        return off || ready || locked;
    case NEU_CMD_START:
    case NEU_CMD_REGDUMP:
    case NEU_CMD_SUPPLY:
    case NEU_CMD_SPITEST:
    case NEU_CMD_SPITEST_ID:
    case NEU_CMD_BIAS_ARM:
    case NEU_CMD_BIAS_ON:
    case NEU_CMD_BIAS_OFF:
        return ready;
    case NEU_CMD_SIM_START:
    case NEU_CMD_SELFTEST:
    case NEU_CMD_WIFI_AP:
    case NEU_CMD_WIFI_JOIN:
        return off;
    case NEU_CMD_SIM_STOP:
        return c->state == NEU_STATE_SIM;
    default:
        return true;
    }
}

static void stop(neu_core_t *c)
{
    switch (c->state) {
    case NEU_STATE_RUNNING:
        go(c, NEU_STATE_STOPPING, NEU_STEP_NONE);
        break;
    case NEU_STATE_REST:
        turn_off(c);
        break;
    case NEU_STATE_STARTING:
        c->record_when_ready = false;
        break;
    case NEU_STATE_TESTING:
        end_test(c, NEU_TEST_STOPPED);
        break;
    case NEU_STATE_SIM:
        stop_sim(c);
        break;
    default:
        break;
    }
}

static void sleep_now(neu_core_t *c)
{
    if (c->state == NEU_STATE_RUNNING || c->state == NEU_STATE_STOPPING) {
        c->off_after_stop = true;
        if (c->state == NEU_STATE_RUNNING) {
            go(c, NEU_STATE_STOPPING, NEU_STEP_NONE);
        }
    } else if (c->state == NEU_STATE_SIM) {
        stop_sim(c);
    } else {
        if (c->state == NEU_STATE_TESTING) {
            put_test(c, NEU_TEST_STOPPED);
        }
        turn_off(c);
    }
}

/* Sets BIAS and writes the registers. If that fails, the fault path switches everything off. */
static void set_bias(neu_core_t *c, uint8_t bias)
{
    c->bias = bias;
    if (neu_configure(c, c->input)) {
        put_config(c);
    }
}

bool neu_core_line(neu_core_t *c, const char *line, size_t length, bool from_usb, neu_command_t *app)
{
    neu_command_t cmd;
    const neu_parse_t parsed = neu_command_parse(line, length, &cmd);
    if (parsed == NEU_PARSE_EMPTY) {
        return false;
    }
    /* Anything but these two between the steps cancels BIAS ARM, also a line with an error. */
    const uint8_t armed = c->bias_armed;
    if (parsed != NEU_PARSE_OK || (cmd.kind != NEU_CMD_HELLO && cmd.kind != NEU_CMD_STATS)) {
        c->bias_armed = NEU_BIAS_OFF;
    }
    if (parsed != NEU_PARSE_OK) {
        reply(c, parsed == NEU_PARSE_UNKNOWN ? NEU_CMD_NONE : cmd.kind,
              parsed == NEU_PARSE_UNKNOWN ? "UNKNOWN" : "RANGE");
        return false;
    }
    const bool usb_only = cmd.kind == NEU_CMD_WIFI_SHOW || cmd.kind == NEU_CMD_WIFI_AP ||
                          cmd.kind == NEU_CMD_WIFI_JOIN;
    if (usb_only && !from_usb) {
        reply(c, cmd.kind, "LINK");
        return false;
    }
    if (!state_fits(c, cmd.kind)) {
        reply(c, cmd.kind, "STATE");
        return false;
    }
    if (c->bias != NEU_BIAS_OFF && (cmd.kind == NEU_CMD_SUPPLY || cmd.kind == NEU_CMD_SPITEST ||
                                    cmd.kind == NEU_CMD_SPITEST_ID)) {
        reply(c, cmd.kind, "BIAS");
        return false;
    }
    if (neu_command_is_for_app(cmd.kind)) {
        *app = cmd;
        return true;
    }

    switch (cmd.kind) {
    case NEU_CMD_HELLO:
        put_hello(c);
        break;
    case NEU_CMD_STATS:
        put_stats(c);
        break;
    case NEU_CMD_WAKE:
        c->restarts = 0;
        c->last_fault = NEU_FAULT_NONE;
        c->record_when_ready = false;
        c->boards_wanted = cmd.number == 2u ? 3u : (uint8_t)cmd.number;
        start_up(c);
        break;
    case NEU_CMD_SLEEP:
        sleep_now(c);
        break;
    case NEU_CMD_STOP:
    case NEU_CMD_SIM_STOP:
        stop(c);
        break;
    case NEU_CMD_MODE:
        c->input = cmd.input;
        if (c->state == NEU_STATE_READY && neu_configure(c, c->input)) {
            put_config(c);
        }
        break;
    case NEU_CMD_START:
        c->restarts = 0;
        c->last_fault = NEU_FAULT_NONE;
        c->rec.new_session = true;
        start_recording(c);
        break;
    case NEU_CMD_REGDUMP:
        if (neu_verify(c, c->input)) {
            put_config(c);
        }
        break;
    case NEU_CMD_SUPPLY:
        if (neu_configure(c, supply_input) && start_supply(c, 1)) {
            go(c, NEU_STATE_MEASURING, NEU_STEP_NONE);
        }
        break;
    case NEU_CMD_SPITEST:
        start_test(c, 1, cmd.number);
        go(c, NEU_STATE_TESTING, NEU_STEP_NONE);
        break;
    case NEU_CMD_SPITEST_ID:
        (void)test_id(c);
        break;
    case NEU_CMD_BIAS_ARM:
        c->bias_armed = cmd.pairs;
        c->bias_until = now(c) + NEU_MS(NEU_BIAS_ARM_MS);
        /* Different every time, so that a script cannot simply repeat it. */
        c->bias_code = 1000u + (c->stream->boot_id % 9000u + ++c->bias_count * 7919u) % 9000u;
        (void)snprintf(c->text, sizeof(c->text), "OK BIAS ARM %u CODE %lu", cmd.pairs, (unsigned long)c->bias_code);
        put_text(c, NEU_PKT_REPLY, c->text);
        return false;
    case NEU_CMD_BIAS_ON:
        if (armed == NEU_BIAS_OFF || armed != cmd.pairs || cmd.number != c->bias_code || now(c) > c->bias_until) {
            reply(c, cmd.kind, "CODE");
            return false;
        }
        set_bias(c, cmd.pairs);
        break;
    case NEU_CMD_BIAS_OFF:
        set_bias(c, NEU_BIAS_OFF);
        break;
    case NEU_CMD_SIM_START:
        start_sim(c, cmd.number == 1u ? 1u : 3u);
        break;
    default:
        break;
    }

    if (c->fault.code != NEU_FAULT_NONE) {
        handle_fault(c);
        char problem[16];
        (void)snprintf(problem, sizeof(problem), "FAULT %u", (unsigned)c->last_fault);
        reply(c, cmd.kind, problem);
    } else {
        reply(c, cmd.kind, NULL);
    }
    return false;
}
