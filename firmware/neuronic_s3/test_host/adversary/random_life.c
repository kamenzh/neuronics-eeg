/*
 * Adversarial randomized lifecycle test ("random_life") for Neuronic A0.8 core
 * running against the independent board + ADS1299-6 software model (sim/).
 *
 * Written strictly from SPEC.md, BENCH.md, PROTOCOL.md, DECISIONS.md and MODEL.md.
 * Simulation only. Nothing here has run on real hardware.
 *
 * Usage:
 *   random_life.exe [--seed S] [--runs R] [--steps N] [--verbose]
 */
#include <inttypes.h>
#include <math.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "neu_core.h"
#include "../sim/sim_board.h"

#define MS_TICKS           UINT64_C(80000)
#define US_TICKS           UINT64_C(80)
#define DISTURBED_TICKS    (UINT64_C(16050) * US_TICKS)
#define STREAM_STORE_SIZE  2048u
#define EVENT_RING_SIZE    32u
#define TRUTH_RING_SIZE    512u
#define TRUTH_RUNS_MAX     16u
#define MAX_SEEN_REC_KEYS  4096u

/* --------------------------------------------------------------------------
 * Deterministic 64-bit PRNG (SplitMix64) so every seed reproduces bit-for-bit
 * -------------------------------------------------------------------------- */
typedef struct {
    uint64_t state;
} rng_t;

static uint64_t rng_next(rng_t *r) {
    uint64_t z = (r->state += UINT64_C(0x9E3779B97F4A7C15));
    z = (z ^ (z >> 30)) * UINT64_C(0xBF58476D1CE4E5B9);
    z = (z ^ (z >> 27)) * UINT64_C(0x94D049BB133111EB);
    return z ^ (z >> 31);
}

static uint32_t rng_u32(rng_t *r, uint32_t bound) {
    if (bound <= 1u) {
        return 0u;
    }
    return (uint32_t)(rng_next(r) % bound);
}

static int32_t rng_range(rng_t *r, int32_t lo, int32_t hi) {
    if (hi <= lo) {
        return lo;
    }
    return lo + (int32_t)rng_u32(r, (uint32_t)(hi - lo + 1));
}

/* --------------------------------------------------------------------------
 * Event ring buffer (prints last 20 events on any failure)
 * -------------------------------------------------------------------------- */
typedef struct {
    char lines[EVENT_RING_SIZE][160];
    uint32_t head;
    uint32_t count;
} event_log_t;

static void elog_add(event_log_t *el, uint64_t step, uint64_t ticks, const char *fmt, ...) {
    char msg[120];
    va_list ap;
    va_start(ap, fmt);
    (void)vsnprintf(msg, sizeof(msg), fmt, ap);
    va_end(ap);
    uint32_t slot = el->head % EVENT_RING_SIZE;
    (void)snprintf(el->lines[slot], sizeof(el->lines[slot]),
                   "[step=%" PRIu64 " t=%" PRIu64 "us] %s",
                   step, ticks / US_TICKS, msg);
    el->head++;
    if (el->count < EVENT_RING_SIZE) {
        el->count++;
    }
}

static void elog_dump_last20(const event_log_t *el) {
    uint32_t show = el->count < 20u ? el->count : 20u;
    uint32_t start = el->head - show;
    fprintf(stderr, "--- Last %u events ---\n", show);
    for (uint32_t i = 0u; i < show; ++i) {
        fprintf(stderr, "  %2u: %s\n", i + 1u, el->lines[(start + i) % EVENT_RING_SIZE]);
    }
}

/* --------------------------------------------------------------------------
 * Model conversion ground-truth record
 * -------------------------------------------------------------------------- */
typedef struct {
    bool valid;
    uint64_t sample_idx;
    uint64_t drdy_ticks;
    bool drdy_seen;
    uint8_t frame[SIM_FRAME_BYTES];
    int32_t fresh_codes[SIM_NUM_CHANNELS];
    bool stale_active;
} truth_sample_t;

typedef struct {
    bool valid;
    uint64_t start_ticks;
    bool bias_authorized;
    uint8_t bias_auth_pairs;
    bool had_stale;
    bool had_bitflip;
    bool supply_fault_known;
    uint64_t earliest_supply_fault;
    bool run_fault_known;
    uint64_t earliest_run_fault;
    bool had_stall;
    bool gpio2_fault_known;
    uint64_t earliest_gpio2_fault;
    truth_sample_t samples[SIM_MAX_CHIPS][TRUTH_RING_SIZE];
} truth_run_t;

typedef struct {
    uint32_t boot_id;
    uint32_t session;
    uint16_t epoch;
} rec_key_t;

/* --------------------------------------------------------------------------
 * External observer state (knows ONLY the outside: HAL boundary, model state,
 * commands sent, packets decoded)
 * -------------------------------------------------------------------------- */
typedef struct {
    /* Under test */
    sim_board_t board;
    neu_hal_t raw_hal;
    neu_hal_t wrapped_hal;
    neu_stream_t stream;
    neu_core_t core;
    neu_sample_t store[STREAM_STORE_SIZE];
    neu_decoder_t decoder;
    neu_line_t line_buf;

    /* Run parameters */
    uint64_t seed;
    uint32_t run_idx;
    uint64_t step;
    unsigned board_count; /* 1 or 2 */
    bool verbose;
    bool failed;
    char fail_reason[256];
    event_log_t elog;

    /* Model truth tracking (ring of conversion runs so paused readers still match!) */
    uint64_t seen_sample_count[SIM_MAX_CHIPS];
    uint64_t last_seen_drdy[SIM_MAX_CHIPS];
    truth_run_t truth_runs[TRUTH_RUNS_MAX];
    uint32_t cur_truth_run;
    int32_t rec_truth_run;
    bool start_was_high;

    /* Violation tracking */
    size_t checked_violations;
    bool fault_allows_clk_off;
    bool clock_died; /* since the last switch-off: a chip without its clock misses commands */
    bool fault_allows_drdy_pause;

    /* Fault tracking for 16.05 ms rule and persistent-fault IF_EN check */
    bool rec_fault_known;
    uint64_t rec_earliest_fault_ticks;
    bool rec_decision29_stale;
    bool rec_decision29_bitflip;
    uint64_t last_fault_inject_ticks;
    bool persistent_fault_active;
    sim_fault_kind_t persistent_fault_kind;
    uint64_t persistent_fault_since;

    /* BIAS authorization tracking (external to core!) */
    bool bias_armed;
    uint8_t bias_armed_pairs;
    uint32_t bias_armed_code;
    uint64_t bias_armed_at;
    bool bias_authorized;
    uint8_t bias_auth_pairs;

    /* Packet stream & recording invariant tracking */
    bool have_seq;
    uint32_t expected_seq;
    uint32_t last_notes_lost;
    bool notes_were_lost;

    /* Active recording tracking */
    bool rec_open;
    rec_key_t rec_key;
    bool rec_synthetic;
    neu_begin_t rec_begin;
    uint32_t rec_configs_seen;
    uint32_t rec_data_samples;
    uint32_t rec_last_sample_idx;
    bool rec_have_sample;
    uint64_t rec_max_good_edge[2];
    bool rec_notes_lost_during;
    uint32_t total_begins;
    uint32_t total_ends;
    uint32_t seen_keys_count;
    rec_key_t seen_keys[MAX_SEEN_REC_KEYS];

    /* STATS monotonicity tracking */
    bool have_stats;
    neu_stats_t prev_stats;

    /* Reply tracking */
    uint32_t replies_since_cmd;
    char last_reply[NEU_NOTE_BODY_MAX + 1u];
    uint8_t last_state_pkt_state;
    uint8_t last_state_pkt_restarts;
    uint16_t last_state_pkt_fault;

    /* Slow/stopped reader mode */
    bool reader_stopped;
    uint32_t reader_min_samples;

    /* IF_EN rest duration tracking */
    bool prev_if_en;
    uint64_t if_en_fell_at;
    bool if_en_fell_on_fault;
    uint32_t auto_restarts_since_wake;
    bool expecting_locked;

    /* Coverage counters across all 10 states */
    uint64_t state_steps[10];
    uint64_t state_faults[10];
    uint64_t state_cmds[10];
    uint64_t total_stalls;
    uint64_t total_samples_checked;
} harness_t;

static harness_t H;

static void fail_now(const char *fmt, ...) {
    if (H.failed) {
        return;
    }
    H.failed = true;
    va_list ap;
    va_start(ap, fmt);
    (void)vsnprintf(H.fail_reason, sizeof(H.fail_reason), fmt, ap);
    va_end(ap);
    fprintf(stderr, "\nFAIL [seed=%" PRIu64 " run=%u step=%" PRIu64 " boards=%u t=%" PRIu64 "us state=%s]: %s\n",
            H.seed, H.run_idx, H.step, H.board_count, H.board.now_ticks / US_TICKS,
            neu_state_name(H.core.state), H.fail_reason);
    elog_dump_last20(&H.elog);
}

/* --------------------------------------------------------------------------
 * Deterministic per-channel ramp signal
 * -------------------------------------------------------------------------- */
static int32_t ramp_base_code(unsigned chip, unsigned ch) {
    int32_t mag = 5000 * (int32_t)(chip * 6u + ch + 1u);
    return (ch & 1u) ? -mag : mag;
}

static int32_t ramp_step_code(unsigned chip, unsigned ch) {
    return (int32_t)((chip + 1u) * (ch + 2u) * 3u);
}

/* Synthetic triangle formula from PROTOCOL.md */
static int32_t synthetic_expected_code(unsigned ch1_to_12, uint32_t index) {
    uint32_t p = (index * ch1_to_12) % 250u;
    uint32_t v = (p < 125u) ? p : (250u - p);
    return ((int32_t)v - 62) * 18;
}

/* --------------------------------------------------------------------------
 * Model polling & HAL wrapper
 * -------------------------------------------------------------------------- */
static void obs_poll_model(void) {
    sim_board_t *b = &H.board;

    /* Detect IF_EN transitions from outside */
    bool cur_if_en = b->host_out[NEU_PIN_IF_EN];
    if (H.prev_if_en && !cur_if_en) {
        H.if_en_fell_at = b->now_ticks;
        if (b->fault_is_latched) {
            H.if_en_fell_on_fault = true;
        }
        /* Whenever IF_EN goes low, chips power down / BIAS must be off. */
        H.bias_authorized = false;
        H.bias_armed = false;
    } else if (!H.prev_if_en && cur_if_en) {
        /* If IF_EN rose after a fault (without WAKE), verify rest >= 250 ms */
        if (H.if_en_fell_on_fault) {
            uint64_t rest = b->now_ticks - H.if_en_fell_at;
            if (rest < UINT64_C(250) * MS_TICKS) {
                fail_now("IF_EN rose only %" PRIu64 " us after fault (< 250 ms SPEC F2)",
                         rest / US_TICKS);
            }
            H.if_en_fell_on_fault = false;
        }
    }
    H.prev_if_en = cur_if_en;

    /* Detect conversions starting/completing in the board model */
    bool cur_start = b->bus.start;
    if (!H.start_was_high && cur_start) {
        H.cur_truth_run = (H.cur_truth_run + 1u) % TRUTH_RUNS_MAX;
        truth_run_t *tr = &H.truth_runs[H.cur_truth_run];
        memset(tr, 0, sizeof(*tr));
        tr->valid = true;
        tr->start_ticks = b->now_ticks;
        tr->bias_authorized = H.bias_authorized;
        tr->bias_auth_pairs = H.bias_auth_pairs;
        tr->earliest_supply_fault = UINT64_MAX;
        tr->earliest_run_fault = UINT64_MAX;
        tr->earliest_gpio2_fault = UINT64_MAX;
        tr->had_stale = b->chips[0].stale_data_en || b->chips[1].stale_data_en;
        tr->had_bitflip = b->chips[0].bit_flip_armed || b->chips[1].bit_flip_armed;
        for (size_t fi = 0u; fi < b->fault_count; ++fi) {
            if (!b->faults[fi].done) {
                if (b->faults[fi].kind == SIM_FAULT_STALE_DATA) {
                    tr->had_stale = true;
                } else if (b->faults[fi].kind == SIM_FAULT_BIT_FLIP) {
                    tr->had_bitflip = true;
                }
            }
        }
        for (unsigned c = 0u; c < SIM_MAX_CHIPS; ++c) {
            H.seen_sample_count[c] = 0u;
            H.last_seen_drdy[c] = 0u;
        }
    }
    H.start_was_high = cur_start;

    truth_run_t *tr = &H.truth_runs[H.cur_truth_run];
    for (unsigned c = 0u; c < H.board_count; ++c) {
        const sim_chip_t *chip = &b->chips[c];
        if (chip->sample_count < H.seen_sample_count[c]) {
            H.seen_sample_count[c] = 0u;
        }
        while (H.seen_sample_count[c] < chip->sample_count) {
            uint64_t idx = H.seen_sample_count[c];
            truth_sample_t *ts = &tr->samples[c][idx % TRUTH_RING_SIZE];
            ts->valid = true;
            ts->sample_idx = idx;
            ts->stale_active = chip->stale_data_en;
            if (idx + 1u == chip->sample_count) {
                memcpy(ts->frame, chip->latest_frame, SIM_FRAME_BYTES);
                if (chip->drdy_delayed_pending) {
                    ts->drdy_ticks = chip->drdy_delayed_at_ticks;
                    ts->drdy_seen = false;
                } else if (chip->has_last_drdy) {
                    ts->drdy_ticks = chip->last_drdy_ticks;
                    ts->drdy_seen = true;
                } else {
                    ts->drdy_ticks = b->now_ticks;
                    ts->drdy_seen = false;
                }
            }
            /* Compute fresh expected channel codes from model formula */
            uint64_t conv_clk = chip->conv_start_clks + UINT64_C(32777) + idx * UINT64_C(8192);
            for (uint8_t ch = 0u; ch < SIM_NUM_CHANNELS; ++ch) {
                ts->fresh_codes[ch] = sim_expected_channel_code(b, (uint8_t)c, ch, idx, conv_clk);
            }
            H.seen_sample_count[c]++;
        }
        /* If a delayed DRDY just fired, update the latest sample's drdy_ticks */
        if (chip->has_last_drdy && chip->last_drdy_ticks != H.last_seen_drdy[c]) {
            H.last_seen_drdy[c] = chip->last_drdy_ticks;
            if (chip->sample_count > 0u) {
                uint64_t idx = chip->sample_count - 1u;
                truth_sample_t *ts = &tr->samples[c][idx % TRUTH_RING_SIZE];
                if (ts->valid && ts->sample_idx == idx && !ts->drdy_seen) {
                    ts->drdy_ticks = chip->last_drdy_ticks;
                    ts->drdy_seen = true;
                }
            }
        }
    }

    if (!b->host_out[NEU_PIN_IF_EN]) {
        H.clock_died = false;
    }
    /* Check for newly recorded model rule violations */
    size_t vcnt = sim_board_violation_count(b);
    while (H.checked_violations < vcnt) {
        const sim_violation_t *v = sim_board_violation_get(b, H.checked_violations);
        H.checked_violations++;
        bool excused = false;
        /* Only specific timing/clock violations caused directly by an injected fault are excusable */
        if (H.fault_allows_clk_off &&
            (v->kind == SIM_VIOL_SPI_CLK_OFF ||
             v->kind == SIM_VIOL_PAUSE_SCLK_TO_CS_HIGH ||
             v->kind == SIM_VIOL_PAUSE_BEFORE_DRDY ||
             v->kind == SIM_VIOL_PAUSE_AFTER_DRDY)) {
            excused = true;
        }
        /* Direct CLK_STOP (clock stopped while RUN_OK stays high) prevents tPOR from counting
         * 2^18 master clocks during a 10 s start wait; core cannot know until SPI fails. */
        if (b->clk_stop_fault &&
            (v->kind == SIM_VIOL_EARLY_RESET ||
             v->kind == SIM_VIOL_SPI_BEFORE_POWERUP)) {
            excused = true;
        }
        /* A chip that missed SDATAC takes the next commands for something else. The core finds out by
         * reading back what it wrote. */
        if (H.clock_died && (v->kind == SIM_VIOL_CMD_DECODE_VIOLATION || v->kind == SIM_VIOL_SPI_TOO_LONG)) {
            excused = true;
        }
        if (H.fault_allows_drdy_pause &&
            (v->kind == SIM_VIOL_PAUSE_BEFORE_DRDY ||
             v->kind == SIM_VIOL_PAUSE_AFTER_DRDY)) {
            excused = true;
        }
        if (!excused) {
            fail_now("Board model rule violation: %s (chip=%u addr=0x%02X val=0x%02X: %s)",
                     sim_violation_kind_name(v->kind), v->chip, v->addr, v->value, v->reason);
        }
    }
}

static uint64_t wrap_now_ticks(void *ctx) {
    (void)ctx;
    uint64_t t = H.raw_hal.now_ticks(H.raw_hal.ctx);
    obs_poll_model();
    return t;
}

static void wrap_delay_us(void *ctx, uint32_t us) {
    (void)ctx;
    /* Advance in <= 1 ms chunks so our observer catches every 4 ms conversion */
    uint32_t rem = us;
    while (rem > 0u) {
        uint32_t chunk = rem > 1000u ? 1000u : rem;
        H.raw_hal.delay_us(H.raw_hal.ctx, chunk);
        obs_poll_model();
        rem -= chunk;
    }
}

static void wrap_pin_write(void *ctx, neu_pin_t pin, bool level) {
    (void)ctx;
    H.raw_hal.pin_write(H.raw_hal.ctx, pin, level);
    obs_poll_model();
}

static bool wrap_pin_read(void *ctx, neu_pin_t pin) {
    (void)ctx;
    bool v = H.raw_hal.pin_read(H.raw_hal.ctx, pin);
    obs_poll_model();
    return v;
}

static neu_hal_err_t wrap_spi_transfer(void *ctx, const uint8_t *tx, uint8_t *rx,
                                       size_t length, neu_sample_point_t point) {
    (void)ctx;
    neu_hal_err_t err = H.raw_hal.spi_transfer(H.raw_hal.ctx, tx, rx, length, point);
    obs_poll_model();
    return err;
}

static void wrap_capture_arm(void *ctx, uint32_t mask) {
    (void)ctx;
    H.raw_hal.capture_arm(H.raw_hal.ctx, mask);
    obs_poll_model();
}

static void wrap_capture_disarm(void *ctx, uint32_t mask) {
    (void)ctx;
    H.raw_hal.capture_disarm(H.raw_hal.ctx, mask);
    obs_poll_model();
}

static bool wrap_capture_pop(void *ctx, neu_edge_event_t *ev) {
    (void)ctx;
    bool ok = H.raw_hal.capture_pop(H.raw_hal.ctx, ev);
    obs_poll_model();
    return ok;
}

static bool wrap_capture_wait(void *ctx, neu_edge_event_t *ev, uint32_t timeout_us) {
    (void)ctx;
    bool ok = H.raw_hal.capture_wait(H.raw_hal.ctx, ev, timeout_us);
    obs_poll_model();
    return ok;
}

static uint32_t wrap_capture_lost(void *ctx, neu_edge_t src) {
    (void)ctx;
    return H.raw_hal.capture_lost(H.raw_hal.ctx, src);
}

static bool wrap_fault_latched(void *ctx, uint64_t *ticks) {
    (void)ctx;
    bool v = H.raw_hal.fault_latched(H.raw_hal.ctx, ticks);
    obs_poll_model();
    return v;
}

static void wrap_fault_clear(void *ctx) {
    (void)ctx;
    H.raw_hal.fault_clear(H.raw_hal.ctx);
    obs_poll_model();
}

static void init_wrapped_hal(void) {
    sim_board_hal(&H.board, &H.raw_hal);
    H.wrapped_hal.ctx = &H;
    H.wrapped_hal.now_ticks = wrap_now_ticks;
    H.wrapped_hal.delay_us = wrap_delay_us;
    H.wrapped_hal.pin_write = wrap_pin_write;
    H.wrapped_hal.pin_read = wrap_pin_read;
    H.wrapped_hal.spi_transfer = wrap_spi_transfer;
    H.wrapped_hal.capture_arm = wrap_capture_arm;
    H.wrapped_hal.capture_disarm = wrap_capture_disarm;
    H.wrapped_hal.capture_pop = wrap_capture_pop;
    H.wrapped_hal.capture_wait = wrap_capture_wait;
    H.wrapped_hal.capture_lost = wrap_capture_lost;
    H.wrapped_hal.fault_latched = wrap_fault_latched;
    H.wrapped_hal.fault_clear = wrap_fault_clear;
}

/* --------------------------------------------------------------------------
 * Check BIAS hardware registers from outside
 * -------------------------------------------------------------------------- */
static uint8_t pairs_to_sense_mask(uint8_t pairs) {
    switch (pairs) {
        case 0u: return 0x00u;
        case 1u: return 0x01u;
        case 2u: return 0x03u;
        case 3u: return 0x07u;
        case 6u: return 0x3Fu;
        default: return 0x00u;
    }
}

static void check_bias_invariant(void) {
    /* Expire arm window if > 30 s elapsed */
    if (H.bias_armed && (H.board.now_ticks - H.bias_armed_at) > UINT64_C(30000) * MS_TICKS) {
        H.bias_armed = false;
    }
    /* Expansion must NEVER have BIAS enabled */
    if (H.board_count == 2u) {
        uint8_t cfg3 = sim_board_chip_reg(&H.board, 1u, SIM_REG_CONFIG3);
        uint8_t sp = sim_board_chip_reg(&H.board, 1u, SIM_REG_BIAS_SENSP);
        uint8_t sn = sim_board_chip_reg(&H.board, 1u, SIM_REG_BIAS_SENSN);
        if ((cfg3 & 0x14u) != 0u || sp != 0u || sn != 0u) {
            fail_now("BIAS enabled on expansion! CONFIG3=0x%02X SENSP=0x%02X SENSN=0x%02X",
                     cfg3, sp, sn);
        }
    }
    /* Base: BIAS must be off unless both steps were given */
    uint8_t bcfg3 = sim_board_chip_reg(&H.board, 0u, SIM_REG_CONFIG3);
    uint8_t bsp = sim_board_chip_reg(&H.board, 0u, SIM_REG_BIAS_SENSP);
    uint8_t bsn = sim_board_chip_reg(&H.board, 0u, SIM_REG_BIAS_SENSN);
    if (!H.bias_authorized) {
        if (H.board.chips[0].powered_up && !H.board.chips[0].in_reset_pin &&
            ((bcfg3 & 0x04u) != 0u || bsp != 0u || bsn != 0u)) {
            fail_now("BIAS active on base without 2-step authorization! CONFIG3=0x%02X SENSP=0x%02X SENSN=0x%02X",
                     bcfg3, bsp, bsn);
        }
    } else if (H.board.chips[0].powered_up && !H.board.chips[0].in_reset_pin) {
        uint8_t want_mask = pairs_to_sense_mask(H.bias_auth_pairs);
        if ((bcfg3 & 0x04u) == 0u || bsp != want_mask || bsn != want_mask) {
            fail_now("Authorized BIAS (%u pairs) missing on base! CONFIG3=0x%02X SENSP=0x%02X SENSN=0x%02X",
                     H.bias_auth_pairs, bcfg3, bsp, bsn);
        }
    }
}

/* --------------------------------------------------------------------------
 * Packet decoder callback: enforces all PROTOCOL.md and SPEC invariants
 * -------------------------------------------------------------------------- */
static bool key_eq(rec_key_t a, rec_key_t b) {
    return a.boot_id == b.boot_id && a.session == b.session && a.epoch == b.epoch;
}

static void check_stats_monotonic(const neu_stats_t *st) {
    if (H.have_stats) {
        const neu_stats_t *p = &H.prev_stats;
        if (st->samples_read < p->samples_read ||
            st->samples_good < p->samples_good ||
            st->samples_discarded < p->samples_discarded ||
            st->edges_lost < p->edges_lost ||
            st->samples_lost < p->samples_lost ||
            st->control_lost < p->control_lost ||
            st->faults < p->faults ||
            st->recordings < p->recordings ||
            st->commands_refused < p->commands_refused) {
            fail_now("STATS counter decreased! read %u->%u good %u->%u disc %u->%u faults %u->%u",
                     p->samples_read, st->samples_read, p->samples_good, st->samples_good,
                     p->samples_discarded, st->samples_discarded, p->faults, st->faults);
        }
    }
    if (st->samples_good + st->samples_discarded > st->samples_read) {
        fail_now("STATS good(%u)+discarded(%u) > read(%u)",
                 st->samples_good, st->samples_discarded, st->samples_read);
    }
    H.prev_stats = *st;
    H.have_stats = true;
}

static void on_packet(void *user, uint8_t type, const neu_common_t *common,
                      const uint8_t *body, size_t length) {
    (void)user;
    if (H.failed) {
        return;
    }

    /* Check packet_seq without gap */
    if (!H.have_seq) {
        if (common->packet_seq != 0u) {
            fail_now("First packet_seq=%u (expected 0)", common->packet_seq);
        }
        H.have_seq = true;
        H.expected_seq = 1u;
    } else {
        if (common->packet_seq != H.expected_seq) {
            fail_now("packet_seq gap: expected %u, got %u (type=0x%02X)",
                     H.expected_seq, common->packet_seq, type);
        }
        H.expected_seq++;
    }

    rec_key_t k = {common->boot_id, common->session, common->epoch};

    switch (type) {
    case NEU_PKT_BEGIN: {
        neu_begin_t beg;
        if (!neu_begin_decode(body, length, &beg)) {
            fail_now("Failed to decode BEGIN packet");
            return;
        }
        if (H.rec_open && !H.rec_notes_lost_during) {
            fail_now("BEGIN arrived while previous recording (s=%u e=%u) had no END!",
                     H.rec_key.session, H.rec_key.epoch);
            return;
        }
        /* Recording keys must never repeat */
        for (uint32_t i = 0u; i < H.seen_keys_count; ++i) {
            if (key_eq(H.seen_keys[i], k)) {
                fail_now("Duplicate recording key (boot=%u session=%u epoch=%u)",
                         k.boot_id, k.session, k.epoch);
                return;
            }
        }
        if (H.seen_keys_count < MAX_SEEN_REC_KEYS) {
            H.seen_keys[H.seen_keys_count++] = k;
        }
        if (common->session == 0u) {
            fail_now("BEGIN has session=0");
            return;
        }
        bool is_syn = (common->flags & NEU_FLAG_SYNTHETIC) != 0u;
        H.rec_truth_run = -1;
        if (!is_syn) {
            uint64_t best_diff = UINT64_C(5) * MS_TICKS;
            for (uint32_t ti = 0u; ti < TRUTH_RUNS_MAX; ++ti) {
                if (!H.truth_runs[ti].valid) {
                    continue;
                }
                uint64_t st = H.truth_runs[ti].start_ticks;
                uint64_t diff = (st >= beg.start) ? (st - beg.start) : (beg.start - st);
                if (diff < best_diff) {
                    best_diff = diff;
                    H.rec_truth_run = (int32_t)ti;
                }
            }
            bool want_bias = (H.rec_truth_run >= 0) ? H.truth_runs[H.rec_truth_run].bias_authorized : H.bias_authorized;
            uint8_t want_pairs = (H.rec_truth_run >= 0) ? H.truth_runs[H.rec_truth_run].bias_auth_pairs : H.bias_auth_pairs;
            if (!want_bias && beg.bias != NEU_BIAS_OFF) {
                fail_now("BEGIN reports bias=%u when BIAS not authorized", beg.bias);
                return;
            }
            if (want_bias && beg.bias != want_pairs) {
                fail_now("BEGIN reports bias=%u, expected %u", beg.bias, want_pairs);
                return;
            }
        }
        H.rec_open = true;
        H.rec_key = k;
        H.rec_synthetic = is_syn;
        H.rec_begin = beg;
        H.rec_configs_seen = 0u;
        H.rec_data_samples = 0u;
        H.rec_last_sample_idx = 0u;
        H.rec_have_sample = false;
        H.rec_max_good_edge[0] = 0u;
        H.rec_max_good_edge[1] = 0u;
        H.rec_notes_lost_during = false;
        H.rec_fault_known = false;
        H.rec_earliest_fault_ticks = UINT64_MAX;
        H.rec_decision29_stale = H.board.chips[0].stale_data_en || H.board.chips[1].stale_data_en;
        H.rec_decision29_bitflip = H.board.chips[0].bit_flip_armed || H.board.chips[1].bit_flip_armed;
        for (size_t fi = 0u; fi < H.board.fault_count; ++fi) {
            if (!H.board.faults[fi].done) {
                if (H.board.faults[fi].kind == SIM_FAULT_STALE_DATA) {
                    H.rec_decision29_stale = true;
                } else if (H.board.faults[fi].kind == SIM_FAULT_BIT_FLIP && H.board.faults[fi].param_u32 >= 3u) {
                    H.rec_decision29_bitflip = true;
                }
            }
        }
        H.total_begins++;
        elog_add(&H.elog, H.step, H.board.now_ticks,
                 "PKT BEGIN s=%u e=%u boards=%u mode=%u gain=%u bias=%u syn=%u",
                 k.session, k.epoch, beg.boards, beg.mode, beg.gain, beg.bias, (unsigned)is_syn);
        break;
    }

    case NEU_PKT_CONFIG: {
        neu_config_packet_t cfg;
        if (!neu_config_decode(body, length, &cfg)) {
            fail_now("Failed to decode CONFIG packet");
            return;
        }
        if (H.rec_open && key_eq(H.rec_key, k)) {
            if (H.rec_have_sample) {
                fail_now("CONFIG arrived AFTER first DATA of recording s=%u e=%u",
                         k.session, k.epoch);
                return;
            }
            H.rec_configs_seen++;
        }
        break;
    }

    case NEU_PKT_DATA: {
        static neu_sample_t samples[30];
        int n = neu_data_decode(common, body, length, samples, 30);
        if (n <= 0) {
            fail_now("Failed to decode DATA packet (n=%d)", n);
            return;
        }
        if (!H.rec_open) {
            if (!H.notes_were_lost) {
                fail_now("DATA arrived with no open BEGIN (s=%u e=%u)", k.session, k.epoch);
                return;
            }
            break;
        }
        if (!key_eq(H.rec_key, k)) {
            fail_now("DATA key (s=%u e=%u) != open BEGIN (s=%u e=%u)",
                     k.session, k.epoch, H.rec_key.session, H.rec_key.epoch);
            return;
        }
        bool is_syn = (common->flags & NEU_FLAG_SYNTHETIC) != 0u;
        if (is_syn != H.rec_synthetic) {
            fail_now("DATA SYNTHETIC flag (%u) != BEGIN (%u)", (unsigned)is_syn, (unsigned)H.rec_synthetic);
            return;
        }
        if (!is_syn && !H.rec_notes_lost_during) {
            unsigned expected_cfgs = (H.rec_begin.boards == 3u) ? 2u : 1u;
            if (H.rec_configs_seen < expected_cfgs) {
                fail_now("DATA arrived before all %u CONFIG packets (only saw %u)",
                         expected_cfgs, H.rec_configs_seen);
                return;
            }
        }

        unsigned nboards = (samples[0].boards == 3u) ? 2u : 1u;
        for (int i = 0; i < n; ++i) {
            const neu_sample_t *s = &samples[i];
            if (s->boards != H.rec_begin.boards || s->mode != H.rec_begin.mode ||
                s->gain != H.rec_begin.gain || s->bias != H.rec_begin.bias) {
                fail_now("DATA metadata mismatch vs BEGIN (boards %u/%u mode %u/%u gain %u/%u bias %u/%u)",
                         s->boards, H.rec_begin.boards, s->mode, H.rec_begin.mode,
                         s->gain, H.rec_begin.gain, s->bias, H.rec_begin.bias);
                return;
            }
            if (H.rec_have_sample && s->index <= H.rec_last_sample_idx) {
                fail_now("DATA sample index did not advance: prev=%u cur=%u",
                         H.rec_last_sample_idx, s->index);
                return;
            }
            H.rec_have_sample = true;
            H.rec_last_sample_idx = s->index;
            H.rec_data_samples++;
            H.total_samples_checked++;

            if (is_syn) {
                for (unsigned b = 0u; b < nboards; ++b) {
                    if (s->raw[b][0] != 0x53u || s->raw[b][1] != 0x59u || s->raw[b][2] != 0x4Eu) {
                        fail_now("Synthetic sample %u board %u bad status %02X%02X%02X",
                                 s->index, b, s->raw[b][0], s->raw[b][1], s->raw[b][2]);
                        return;
                    }
                    for (unsigned ch = 0u; ch < 6u; ++ch) {
                        int32_t got = neu_code24(&s->raw[b][3u + 3u * ch]);
                        int32_t exp = synthetic_expected_code(b * 6u + ch + 1u, s->index);
                        if (got != exp) {
                            fail_now("Synthetic sample %u b=%u ch=%u got=%d exp=%d",
                                     s->index, b, ch, (int)got, (int)exp);
                            return;
                        }
                    }
                }
            } else {
                /* Real board model sample verification */
                for (unsigned b = 0u; b < nboards; ++b) {
                    if (s->edge[b] > H.rec_max_good_edge[b]) {
                        H.rec_max_good_edge[b] = s->edge[b];
                    }
                    /* Check status prefix & slot & PG_LOCAL */
                    uint8_t st0 = s->raw[b][0];
                    uint8_t st2 = s->raw[b][2];
                    if ((st0 >> 4) != 0x0Cu) {
                        fail_now("Good sample %u b=%u bad status prefix 0x%02X", s->index, b, st0);
                        return;
                    }
                    uint8_t want_slot = (b == 0u) ? 1u : 2u;
                    if (((st2 >> 2) & 0x03u) != want_slot) {
                        fail_now("Good sample %u b=%u bad slot %u (want %u)",
                                 s->index, b, (st2 >> 2) & 0x03u, want_slot);
                        return;
                    }
                    if (((st2 >> 1) & 0x01u) != 1u) {
                        fail_now("Good sample %u b=%u has GPIO2(PG_LOCAL)=0!", s->index, b);
                        return;
                    }

                    /* Compare against model conversion ground truth */
                    if (H.rec_truth_run >= 0) {
                        const truth_run_t *tr = &H.truth_runs[H.rec_truth_run];
                        const truth_sample_t *ts = &tr->samples[b][s->index % TRUTH_RING_SIZE];
                        if (ts->valid && ts->sample_idx == s->index) {
                            if (ts->drdy_seen && s->edge[b] != ts->drdy_ticks) {
                                fail_now("Sample %u b=%u edge %" PRIu64 " != model DRDY %" PRIu64,
                                         s->index, b, s->edge[b], ts->drdy_ticks);
                                return;
                            }
                            if (!tr->had_bitflip &&
                                memcmp(s->raw[b], ts->frame, SIM_FRAME_BYTES) != 0) {
                                fail_now("Sample %u b=%u raw bytes differ from model latest_frame (no bit-flip fault!)",
                                         s->index, b);
                                return;
                            }
                            if (!tr->had_bitflip && !tr->had_stale && !ts->stale_active) {
                                for (unsigned ch = 0u; ch < 6u; ++ch) {
                                    int32_t got = neu_code24(&s->raw[b][3u + 3u * ch]);
                                    if (got != ts->fresh_codes[ch]) {
                                        fail_now("Sample %u b=%u ch=%u got=%d != fresh model=%d",
                                                 s->index, b, ch, (int)got, (int)ts->fresh_codes[ch]);
                                        return;
                                    }
                                }
                            }
                        }
                    }

                    /* 16.05 ms disturbance rule checked immediately too (in case END never marks ALL_INVALID) */
                    if (H.rec_fault_known &&
                        s->edge[b] + DISTURBED_TICKS > H.rec_earliest_fault_ticks) {
                        /* Will verify ALL_INVALID on END; record if we're not allowed to leak */
                    }
                }
            }
        }
        break;
    }

    case NEU_PKT_END: {
        neu_end_t end;
        if (!neu_end_decode(body, length, &end)) {
            fail_now("Failed to decode END packet");
            return;
        }
        if (!H.rec_open) {
            if (!H.notes_were_lost) {
                fail_now("END arrived with no matching BEGIN (s=%u e=%u cause=%u)",
                         k.session, k.epoch, end.cause);
                return;
            }
            break;
        }
        if (!key_eq(H.rec_key, k)) {
            fail_now("END key (s=%u e=%u) != open BEGIN (s=%u e=%u)",
                     k.session, k.epoch, H.rec_key.session, H.rec_key.epoch);
            return;
        }
        /* Sums: read = good + discarded; DATA = good - lost */
        if (end.read != end.good + end.discarded) {
            fail_now("END sum mismatch: read=%u != good=%u + discarded=%u",
                     end.read, end.good, end.discarded);
            return;
        }
        if (end.good < end.lost) {
            fail_now("END good=%u < lost=%u", end.good, end.lost);
            return;
        }
        if (H.rec_data_samples != end.good - end.lost) {
            fail_now("END DATA count mismatch: got %u DATA samples != good(%u) - lost(%u) = %u",
                     H.rec_data_samples, end.good, end.lost, end.good - end.lost);
            return;
        }
        if (end.good == 0u && end.last_good != NEU_INDEX_NONE) {
            fail_now("END good=0 but last_good=0x%08X", end.last_good);
            return;
        }
        if (end.good > 0u && end.last_good != end.good - 1u) {
            fail_now("END good=%u but last_good=%u", end.good, end.last_good);
            return;
        }

        /* 16.05 ms rule: if NOT ALL_INVALID, no good sample may lie < 16.05 ms before true fault start */
        bool all_invalid = (end.flags & NEU_END_ALL_INVALID) != 0u;
        bool tr_fault_known = false;
        uint64_t tr_fault_ticks = UINT64_MAX;
        if (H.rec_truth_run >= 0) {
            const truth_run_t *tr = &H.truth_runs[H.rec_truth_run];
            if (tr->supply_fault_known) {
                tr_fault_known = true;
                tr_fault_ticks = tr->earliest_supply_fault;
            }
            if (tr->run_fault_known && (end.cause != 0u || tr->earliest_run_fault < end.end)) {
                if (!tr_fault_known || tr->earliest_run_fault < tr_fault_ticks) {
                    tr_fault_known = true;
                    tr_fault_ticks = tr->earliest_run_fault;
                }
            }
            if (tr->gpio2_fault_known && !tr->had_stale && (end.cause != 0u || tr->earliest_gpio2_fault < end.end)) {
                if (!tr_fault_known || tr->earliest_gpio2_fault < tr_fault_ticks) {
                    tr_fault_known = true;
                    tr_fault_ticks = tr->earliest_gpio2_fault;
                }
            }
        }
        if (!H.rec_synthetic && !all_invalid && tr_fault_known && H.rec_have_sample) {
            unsigned nboards = (H.rec_begin.boards == 3u) ? 2u : 1u;
            for (unsigned b = 0u; b < nboards; ++b) {
                /* A clock fault between the last sample and START low cannot be seen and does no harm:
                 * then no sample may be younger than the fault, and START must go low within 4 ms. */
                const bool clean = end.cause == 0u && !H.truth_runs[H.rec_truth_run].supply_fault_known;
                if (clean ? H.rec_max_good_edge[b] > tr_fault_ticks || end.end > tr_fault_ticks + UINT64_C(4) * MS_TICKS
                          : H.rec_max_good_edge[b] + DISTURBED_TICKS > tr_fault_ticks) {
                    int64_t margin_us = ((int64_t)tr_fault_ticks -
                                         (int64_t)H.rec_max_good_edge[b]) / (int64_t)US_TICKS;
                    fail_now("Good sample leaked < 16.05 ms before true fault start! "
                             "b=%u sample_edge=%" PRIu64 " fault_start=%" PRIu64 " gap=%" PRId64 " us (cause=%u)",
                             b, H.rec_max_good_edge[b], tr_fault_ticks, margin_us, end.cause);
                    return;
                }
            }
        }
        if (end.cause != 0u) {
            H.bias_authorized = false;
            H.bias_armed = false;
        }
        H.rec_open = false;
        H.total_ends++;
        elog_add(&H.elog, H.step, H.board.now_ticks,
                 "PKT END s=%u e=%u cause=%u flags=%u read=%u good=%u disc=%u lost=%u",
                 k.session, k.epoch, end.cause, end.flags, end.read, end.good, end.discarded, end.lost);
        break;
    }

    case NEU_PKT_STATS: {
        neu_stats_t st;
        if (!neu_stats_decode(body, length, &st)) {
            fail_now("Failed to decode STATS packet");
            return;
        }
        check_stats_monotonic(&st);
        break;
    }

    case NEU_PKT_STATE: {
        neu_state_packet_t st;
        if (!neu_state_decode(body, length, &st)) {
            fail_now("Failed to decode STATE packet");
            return;
        }
        H.last_state_pkt_state = st.state;
        H.last_state_pkt_restarts = st.restarts;
        H.last_state_pkt_fault = st.fault;
        if (st.state == NEU_STATE_REST || st.state == NEU_STATE_LOCKED ||
            st.state == NEU_STATE_STARTING || st.state == NEU_STATE_OFF) {
            H.bias_authorized = false;
            H.bias_armed = false;
        }
        break;
    }

    case NEU_PKT_REPLY: {
        size_t n = length < NEU_NOTE_BODY_MAX ? length : NEU_NOTE_BODY_MAX;
        memcpy(H.last_reply, body, n);
        H.last_reply[n] = '\0';
        H.replies_since_cmd++;
        break;
    }

    case NEU_PKT_SUPPLY: {
        neu_supply_t sup;
        if (!neu_supply_decode(body, length, &sup)) {
            fail_now("Failed to decode SUPPLY packet");
        }
        break;
    }

    case NEU_PKT_SPITEST: {
        neu_spitest_t sp;
        if (!neu_spitest_decode(body, length, &sp)) {
            fail_now("Failed to decode SPITEST packet");
        }
        break;
    }

    default:
        break;
    }
}

static void drain_stream(bool force_all) {
    if (H.reader_stopped && !force_all) {
        return;
    }
    static uint8_t pkt[NEU_PACKET_MAX];
    uint32_t min_s = force_all ? 1u : H.reader_min_samples;
    size_t n;
    while ((n = neu_stream_read(&H.stream, pkt, sizeof(pkt), min_s)) != 0u) {
        neu_decoder_feed(&H.decoder, pkt, n, on_packet, NULL);
        if (H.failed) {
            return;
        }
    }
}

static void track_notes_lost(void) {
    if (H.stream.notes_lost != H.last_notes_lost) {
        H.last_notes_lost = H.stream.notes_lost;
        H.notes_were_lost = true;
        if (H.rec_open) {
            H.rec_notes_lost_during = true;
        }
    }
}

/* --------------------------------------------------------------------------
 * Send a command line and update external BIAS authorization model
 * -------------------------------------------------------------------------- */
static void send_cmd(const char *line, size_t len, bool from_usb, bool expect_reply_check) {
    neu_command_t app;
    H.replies_since_cmd = 0u;
    H.last_reply[0] = '\0';
    bool is_app = neu_core_line(&H.core, line, len, from_usb, &app);
    track_notes_lost();

    /* Check if line is empty */
    bool empty = true;
    for (size_t i = 0u; i < len; ++i) {
        if (line[i] != ' ' && line[i] != '\t') {
            empty = false;
            break;
        }
    }

    if (!H.reader_stopped) {
        drain_stream(true);
    }
    if (H.failed) {
        return;
    }

    if (expect_reply_check && !H.reader_stopped && !H.notes_were_lost) {
        if (empty) {
            if (H.replies_since_cmd != 0u || is_app) {
                fail_now("Empty line produced reply=%u app=%u", H.replies_since_cmd, (unsigned)is_app);
            }
        } else if (!is_app) {
            if (H.replies_since_cmd != 1u) {
                fail_now("Non-empty core line got %u replies (expected 1)", H.replies_since_cmd);
            }
        } else {
            if (H.replies_since_cmd != 0u) {
                fail_now("App command returned true AND sent %u replies", H.replies_since_cmd);
            }
        }
    }

    /* A stopped reader does not see the reply to BIAS OFF. */
    if (H.reader_stopped && H.core.state == NEU_STATE_READY && len == 8u && memcmp(line, "BIAS OFF", 8) == 0) {
        H.bias_authorized = false;
        H.bias_armed = false;
    }

    /* Track BIAS two-step authorization from outside */
    if (!empty && !is_app && H.replies_since_cmd == 1u) {
        if (strncmp(H.last_reply, "OK BIAS ARM ", 12) == 0) {
            unsigned pairs = 0u;
            unsigned long code = 0u;
            if (sscanf(H.last_reply + 12, "%u CODE %lu", &pairs, &code) == 2) {
                H.bias_armed = true;
                H.bias_armed_pairs = (uint8_t)pairs;
                H.bias_armed_code = (uint32_t)code;
                H.bias_armed_at = H.board.now_ticks;
            }
        } else if (strncmp(H.last_reply, "OK BIAS ON", 10) == 0) {
            if (!H.bias_armed) {
                fail_now("Core accepted BIAS ON without prior BIAS ARM! reply='%s'", H.last_reply);
            } else if ((H.board.now_ticks - H.bias_armed_at) > UINT64_C(30000) * MS_TICKS + UINT64_C(1000) * US_TICKS) {
                fail_now("Core accepted BIAS ON after 30 s arm window expired!");
            } else {
                H.bias_authorized = true;
                H.bias_auth_pairs = H.bias_armed_pairs;
                H.bias_armed = false;
            }
        } else if (strncmp(H.last_reply, "OK BIAS OFF", 11) == 0 ||
                   strncmp(H.last_reply, "OK WAKE", 7) == 0) {
            H.bias_authorized = false;
            H.bias_armed = false;
        } else if (strncmp(H.last_reply, "OK SLEEP", 8) == 0) {
            /* SLEEP ends a recording properly (STOPPING for 20.1 ms) before OFF/IF_EN low;
             * obs_poll_model clears bias_authorized as soon as IF_EN goes low or state enters OFF. */
            H.bias_armed = false;
            if (!H.board.host_out[NEU_PIN_IF_EN]) {
                H.bias_authorized = false;
            }
        } else if (strncmp(H.last_reply, "OK HELLO", 8) != 0 &&
                   strncmp(H.last_reply, "OK STATS", 8) != 0) {
            /* PROTOCOL.md: Any other command in between except HELLO and STATS cancels BIAS ARM */
            H.bias_armed = false;
        }
    }
}

static void send_str(const char *s, bool from_usb) {
    elog_add(&H.elog, H.step, H.board.now_ticks, "CMD(%s): %.60s", from_usb ? "USB" : "TCP", s);
    send_cmd(s, strlen(s), from_usb, true);
}

/* --------------------------------------------------------------------------
 * Step core once, guard against zero-tick spin, check invariants
 * -------------------------------------------------------------------------- */
static void step_core_once(void) {
    uint64_t before = H.board.now_ticks;
    neu_core_step(&H.core);
    if (H.board.now_ticks == before) {
        sim_board_advance_to(&H.board, before + UINT64_C(500) * US_TICKS);
    }
    obs_poll_model();
    track_notes_lost();
    drain_stream(false);
    if (!H.failed) {
        check_bias_invariant();
    }
}

/* Simulate the sampling task being held up for `hold_ms` ms (up to 50 ms) */
static void simulate_task_stall(uint32_t hold_us) {
    if (H.core.state == NEU_STATE_RUNNING && H.truth_runs[H.cur_truth_run].valid) {
        H.truth_runs[H.cur_truth_run].had_stall = true;
    }
    elog_add(&H.elog, H.step, H.board.now_ticks, "STALL task held up for %u us", hold_us);
    uint64_t target = H.board.now_ticks + (uint64_t)hold_us * US_TICKS;
    while (H.board.now_ticks < target && !H.failed) {
        uint64_t next = H.board.now_ticks + UINT64_C(1000) * US_TICKS;
        if (next > target) {
            next = target;
        }
        sim_board_advance_to(&H.board, next);
        obs_poll_model();
    }
}

/* --------------------------------------------------------------------------
 * Fault injection helpers
 * -------------------------------------------------------------------------- */
/* One added and one lost clock inside the same conversion cancel: the period is right again and no
 * timing check can see them (docs/DECISIONS.md). Such pairs are not injected. */
static bool cancels_last_pulse(const sim_fault_t *f) {
    static sim_fault_kind_t last_kind;
    static uint64_t last_ticks;
    if (f->kind != SIM_FAULT_CLK_ADD_PULSE && f->kind != SIM_FAULT_CLK_DROP_PULSE) {
        return false;
    }
    const uint64_t apart = f->at_ticks > last_ticks ? f->at_ticks - last_ticks : last_ticks - f->at_ticks;
    if (f->kind != last_kind && last_ticks != 0u && apart < UINT64_C(5) * MS_TICKS) {
        return true;
    }
    last_kind = f->kind;
    last_ticks = f->at_ticks;
    return false;
}

static void record_fault_timing(const sim_fault_t *f) {
    uint64_t t = f->at_ticks < H.board.now_ticks ? H.board.now_ticks : f->at_ticks;
    H.last_fault_inject_ticks = t;
    if (f->kind == SIM_FAULT_CLK_STOP) {
        H.clock_died = true;
    }

    switch (f->kind) {
    case SIM_FAULT_SUPPLY_FAIL_BASE:
    case SIM_FAULT_SUPPLY_FAIL_EXP:
    case SIM_FAULT_CLK_STOP:
    case SIM_FAULT_MISSING_CHIP:
        H.fault_allows_clk_off = true;
        break;
    case SIM_FAULT_DRDY_DOUBLED:
    case SIM_FAULT_DRDY_LATE:
    case SIM_FAULT_DRDY_SKEW:
        H.fault_allows_drdy_pause = true;
        break;
    default:
        break;
    }

    /* Update recording fault knowledge on the active truth_run */
    truth_run_t *tr = &H.truth_runs[H.cur_truth_run];
    if (tr->valid && (H.core.state == NEU_STATE_RUNNING || H.core.state == NEU_STATE_STOPPING)) {
        if (f->kind == SIM_FAULT_STALE_DATA) {
            tr->had_stale = true;
        } else if (f->kind == SIM_FAULT_BIT_FLIP) {
            tr->had_bitflip = true;
        } else if (f->kind == SIM_FAULT_MARKER_LOW) {
            /* SPEC A6b: GPIO1 is marker only, NOT a fault */
        } else if (f->kind == SIM_FAULT_SUPPLY_FAIL_BASE ||
                   f->kind == SIM_FAULT_SUPPLY_FAIL_EXP ||
                   f->kind == SIM_FAULT_RUN_OK_WIRE_OPEN ||
                   f->kind == SIM_FAULT_RUN_OK_BOUNCE) {
            if (!tr->supply_fault_known || t < tr->earliest_supply_fault) {
                tr->supply_fault_known = true;
                tr->earliest_supply_fault = t;
            }
        } else if (H.core.state == NEU_STATE_RUNNING &&
                   (f->kind == SIM_FAULT_CLK_STOP ||
                    (f->kind == SIM_FAULT_MISSING_CHIP && (f->chip_mask & H.core.boards) != 0u) ||
                    ((f->kind == SIM_FAULT_CLK_ADD_PULSE || f->kind == SIM_FAULT_CLK_DROP_PULSE) &&
                     H.core.acq.have_edge))) {
            /* Decision 2: a clock pulse added/dropped between START and the first edge is not found
             * and does not affect sample values. */
            if (!tr->run_fault_known || t < tr->earliest_run_fault) {
                tr->run_fault_known = true;
                tr->earliest_run_fault = t;
            }
        } else if (H.core.state == NEU_STATE_RUNNING && f->kind == SIM_FAULT_GPIO2_PG_LOW &&
                   (f->chip_mask & H.core.boards) != 0u) { /* a board outside the recording is not read */
            if (!tr->gpio2_fault_known || t < tr->earliest_gpio2_fault) {
                tr->gpio2_fault_known = true;
                tr->earliest_gpio2_fault = t;
            }
        }
    }
}

static void inject_random_fault(rng_t *rng, bool persistent) {
    static const sim_fault_kind_t all_kinds[] = {
        SIM_FAULT_SUPPLY_FAIL_BASE,
        SIM_FAULT_SUPPLY_FAIL_EXP,
        SIM_FAULT_RUN_OK_WIRE_OPEN,
        SIM_FAULT_RUN_OK_BOUNCE,
        SIM_FAULT_CLK_STOP,
        SIM_FAULT_CLK_ADD_PULSE,
        SIM_FAULT_CLK_DROP_PULSE,
        SIM_FAULT_DRDY_MISSING,
        SIM_FAULT_DRDY_DOUBLED,
        SIM_FAULT_DRDY_LATE,
        SIM_FAULT_DRDY_SKEW,
        SIM_FAULT_STALE_DATA,
        SIM_FAULT_WRONG_ID,
        SIM_FAULT_WRONG_SLOT_CODE,
        SIM_FAULT_MISSING_CHIP,
        SIM_FAULT_STUCK_MISO,
        SIM_FAULT_BIT_FLIP,
        SIM_FAULT_LOST_CAPTURE,
        SIM_FAULT_SPI_ERROR,
        SIM_FAULT_GPIO2_PG_LOW,
        SIM_FAULT_MARKER_LOW,
    };
    const uint32_t n_kinds = (uint32_t)(sizeof(all_kinds) / sizeof(all_kinds[0]));
    sim_fault_kind_t kind = all_kinds[rng_u32(rng, n_kinds)];

    /* Skip expansion-only faults on a 1-board system */
    if (H.board_count == 1u && kind == SIM_FAULT_SUPPLY_FAIL_EXP) {
        kind = SIM_FAULT_SUPPLY_FAIL_BASE;
    }

    sim_fault_t f;
    memset(&f, 0, sizeof(f));
    f.kind = kind;
    f.at_ticks = H.board.now_ticks + (uint64_t)rng_u32(rng, 4000u) * US_TICKS;
    f.chip_mask = (H.board_count == 2u) ? (uint8_t)(1u + rng_u32(rng, 3u)) : 1u;

    uint64_t dur_ms = persistent ? UINT64_C(0) : (uint64_t)(20u + rng_u32(rng, 180u));

    switch (kind) {
    case SIM_FAULT_SUPPLY_FAIL_BASE:
    case SIM_FAULT_SUPPLY_FAIL_EXP:
    case SIM_FAULT_RUN_OK_WIRE_OPEN:
    case SIM_FAULT_CLK_STOP:
    case SIM_FAULT_GPIO2_PG_LOW:
    case SIM_FAULT_MARKER_LOW:
        f.duration_ticks = dur_ms * MS_TICKS;
        break;
    case SIM_FAULT_RUN_OK_BOUNCE:
        f.param_u32 = 1u + rng_u32(rng, 5u);
        f.param_ticks = (uint64_t)(5u + rng_u32(rng, 50u)) * US_TICKS;
        f.param2_ticks = (uint64_t)(5u + rng_u32(rng, 50u)) * US_TICKS;
        break;
    case SIM_FAULT_CLK_ADD_PULSE:
    case SIM_FAULT_CLK_DROP_PULSE:
        f.param_u32 = 1u + rng_u32(rng, 3u);
        break;
    case SIM_FAULT_DRDY_MISSING:
        f.param_u32 = 1u + rng_u32(rng, 2u);
        break;
    case SIM_FAULT_DRDY_DOUBLED:
        f.param_ticks = (uint64_t)(10u + rng_u32(rng, 1500u)) * US_TICKS;
        break;
    case SIM_FAULT_DRDY_LATE:
        f.param_u32 = 1u;
        f.param_ticks = (uint64_t)(160u + rng_u32(rng, 4000u)); /* >= 2 us so it's a real skew/period fault */
        break;
    case SIM_FAULT_DRDY_SKEW:
        f.param_u32 = persistent ? 0u : 2u;
        f.param_ticks = UINT64_C(200); /* 2.5 us > 1.5 us */
        break;
    case SIM_FAULT_STALE_DATA:
        f.param_u32 = 1u + rng_u32(rng, 3u);
        break;
    case SIM_FAULT_WRONG_ID:
        f.param_u8 = (uint8_t)(rng_u32(rng, 256u) & 0xE0u); /* invalid low 5 bits */
        break;
    case SIM_FAULT_WRONG_SLOT_CODE:
        f.param_u8 = (f.chip_mask == 1u) ? 0x0Bu : 0x07u;
        break;
    case SIM_FAULT_MISSING_CHIP:
        /* Persistent in sim_board until cleared */
        break;
    case SIM_FAULT_STUCK_MISO:
        f.param_u8 = rng_u32(rng, 2u) ? 0xFFu : 0x00u;
        f.duration_ticks = dur_ms * MS_TICKS;
        break;
    case SIM_FAULT_BIT_FLIP:
        f.param_u32 = rng_u32(rng, 21u); /* status (0..2) or channel (3..20) */
        f.param_u8 = (uint8_t)rng_u32(rng, 8u);
        break;
    case SIM_FAULT_LOST_CAPTURE:
        f.param_u32 = 1u;
        f.param_u8 = (uint8_t)(H.board_count == 2u ? rng_u32(rng, 2u) : 0u);
        break;
    case SIM_FAULT_SPI_ERROR:
        f.param_u32 = 1u;
        f.param_u8 = rng_u32(rng, 2u) ? (uint8_t)NEU_HAL_ERR_SPI : (uint8_t)NEU_HAL_ERR_TIMEOUT;
        break;
    default:
        break;
    }

    if (!cancels_last_pulse(&f) && sim_board_schedule_fault(&H.board, &f)) {
        record_fault_timing(&f);
        elog_add(&H.elog, H.step, H.board.now_ticks,
                 "FAULT kind=%d mask=%u dur=%" PRIu64 "ms at=+%" PRIu64 "us",
                 (int)f.kind, f.chip_mask, f.duration_ticks / MS_TICKS,
                 (f.at_ticks > H.board.now_ticks ? (f.at_ticks - H.board.now_ticks) : UINT64_C(0)) / US_TICKS);
    }
}

/* --------------------------------------------------------------------------
 * Random command & random byte generator (good + bad arguments + fuzz bytes)
 * -------------------------------------------------------------------------- */
static void send_random_command(rng_t *rng) {
    bool from_usb = rng_u32(rng, 2u) != 0u;
    uint32_t kind = rng_u32(rng, 32u);
    char buf[300];

    switch (kind) {
    case 0: send_str("HELLO", from_usb); break;
    case 1: send_str("STATS", from_usb); break;
    case 2: send_str("WAKE", from_usb); break;
    case 3: send_str(rng_u32(rng, 2u) ? "WAKE 1" : "WAKE 2", from_usb); break;
    case 4: send_str("SLEEP", from_usb); break;
    case 5: send_str("START", from_usb); break;
    case 6: send_str("STOP", from_usb); break;
    case 7: send_str("REGDUMP", from_usb); break;
    case 8: send_str("SUPPLY", from_usb); break;
    case 9:
        (void)snprintf(buf, sizeof(buf), "SPITEST %u", 1u + rng_u32(rng, 20u));
        send_str(buf, from_usb);
        break;
    case 10: send_str("SPITEST ID", from_usb); break;
    case 11: {
        static const char *const modes[] = {"NORMAL", "SHORT", "TEST", "SUPPLY", "TEMP"};
        static const unsigned gains[] = {1, 2, 4, 6, 8, 12, 24};
        unsigned m = rng_u32(rng, 5u);
        unsigned g = (m >= 3u) ? 1u : gains[rng_u32(rng, 7u)];
        if (rng_u32(rng, 3u) == 0u) {
            (void)snprintf(buf, sizeof(buf), "MODE %s", modes[m]);
        } else {
            (void)snprintf(buf, sizeof(buf), "MODE %s %u", modes[m], g);
        }
        send_str(buf, from_usb);
        break;
    }
    case 12: {
        static const unsigned vp[] = {0, 1, 2, 3, 6};
        (void)snprintf(buf, sizeof(buf), "BIAS ARM %u", vp[rng_u32(rng, 5u)]);
        send_str(buf, from_usb);
        break;
    }
    case 13: {
        /* Try valid BIAS ON if armed, else invalid code/pairs */
        if (H.bias_armed && rng_u32(rng, 2u) != 0u) {
            (void)snprintf(buf, sizeof(buf), "BIAS ON %u %u",
                           (unsigned)H.bias_armed_pairs, (unsigned)H.bias_armed_code);
        } else {
            (void)snprintf(buf, sizeof(buf), "BIAS ON %u %u",
                           rng_u32(rng, 8u), rng_u32(rng, 100000u));
        }
        send_str(buf, from_usb);
        break;
    }
    case 14: send_str("BIAS OFF", from_usb); break;
    case 15:
        send_str(rng_u32(rng, 3u) == 0u ? "SIM START" :
                 (rng_u32(rng, 2u) ? "SIM START 1" : "SIM START 2"), from_usb);
        break;
    case 16: send_str("SIM STOP", from_usb); break;
    case 17: send_str("SELFTEST", from_usb); break;
    case 18: send_str("REBOOT", from_usb); break;
    case 19: send_str("WIFI STATUS", from_usb); break;
    case 20: send_str("WIFI SHOW", from_usb); break;
    case 21: send_str("WIFI AP", from_usb); break;
    case 22:
        send_str("WIFI JOIN \"test_net\" \"secret_pass_123\"", from_usb);
        break;
    case 23: {
        static const char *const wm[] = {"OFF", "IDLE", "CONTINUOUS", "BURST"};
        (void)snprintf(buf, sizeof(buf), "WIFI MODE %s %u", wm[rng_u32(rng, 4u)], 10u + rng_u32(rng, 3591u));
        send_str(buf, from_usb);
        break;
    }
    case 24:
    case 25:
    case 26: {
        /* Deliberately bad arguments / out-of-range commands */
        static const char *const bad_cmds[] = {
            "WAKE 0", "WAKE 3", "WAKE 99999999999", "WAKE -1", "WAKE 1 2",
            "MODE NORMAL 3", "MODE NORMAL 0", "MODE SUPPLY 12", "MODE TEMP 2",
            "MODE BOGUS 12", "MODE", "MODE SHORT 12 extra",
            "SPITEST 0", "SPITEST 1000001", "SPITEST -5", "SPITEST ID 2",
            "BIAS ARM 4", "BIAS ARM 5", "BIAS ARM 7", "BIAS ARM",
            "BIAS ON 6", "BIAS ON 4 1234", "BIAS ON 6 abc",
            "BIAS OFF 1", "SIM START 0", "SIM START 3", "SIM STOP 1",
            "WIFI JOIN \"\" \"12345678\"", "WIFI JOIN \"a\" \"short\"",
            "WIFI JOIN \"unterminated\" \"12345678",
            "WIFI MODE OFF 9", "WIFI MODE OFF 3601", "WIFI MODE FAST 30",
            "START 1", "STOP 1", "SLEEP now", "HELLO world", "STATS 1",
            "REGDUMP 1", "SUPPLY 1", "wake", "start", "stop", "UNKNOWN_CMD",
            "   ", "",
        };
        const char *c = bad_cmds[rng_u32(rng, (uint32_t)(sizeof(bad_cmds) / sizeof(bad_cmds[0])))];
        send_str(c, from_usb);
        break;
    }
    default: {
        /* Raw random bytes fed through neu_line_feed (including control chars, NUL, >255 bytes) */
        uint32_t nbytes = 1u + rng_u32(rng, 300u);
        bool if_en_before = H.board.host_out[NEU_PIN_IF_EN];
        elog_add(&H.elog, H.step, H.board.now_ticks, "FUZZ %u random bytes (%s)", nbytes, from_usb ? "USB" : "TCP");
        for (uint32_t i = 0u; i < nbytes && !H.failed; ++i) {
            uint8_t ch = (uint8_t)rng_u32(rng, 256u);
            if (i + 1u == nbytes && rng_u32(rng, 2u)) {
                ch = '\n';
            }
            if (neu_line_feed(&H.line_buf, ch)) {
                send_cmd(H.line_buf.text, H.line_buf.length, from_usb, false);
            }
        }
        /* SPEC C3: Random bytes never raise IF_EN when it was low */
        if (!if_en_before && H.board.host_out[NEU_PIN_IF_EN]) {
            /* Only possible if random bytes literally spelled "WAKE\n" — extremely unlikely, check! */
            if (strncmp(H.last_reply, "OK WAKE", 7) != 0) {
                fail_now("Random bytes raised IF_EN without valid WAKE!");
            }
        }
        break;
    }
    }
}

/* --------------------------------------------------------------------------
 * Persistent-fault verification: IF_EN goes low in SPEC-derived time and
 * stays low after 3 automatic new starts (SPEC F1, F2, F3)
 * -------------------------------------------------------------------------- */
static void test_persistent_fault_shutdown(rng_t *rng) {
    /* Faults that are already scheduled still happen, and the core finds them. */
    const uint64_t settle = H.board.now_ticks + UINT64_C(60) * MS_TICKS;
    while (H.board.now_ticks < settle && !H.failed) {
        step_core_once();
    }
    /* Then make sure board is cleanly recording or starting */
    sim_board_clear_faults(&H.board);
    H.fault_allows_clk_off = false;
    H.fault_allows_drdy_pause = false;
    H.reader_stopped = false;
    H.reader_min_samples = 1u;
    drain_stream(true);

    send_str("SLEEP", true);
    for (int i = 0; i < 40 && H.core.state != NEU_STATE_OFF && !H.failed; ++i) {
        step_core_once();
    }
    send_str("WAKE", true);
    uint64_t t_end = H.board.now_ticks + UINT64_C(15000) * MS_TICKS;
    while (H.board.now_ticks < t_end && H.core.state != NEU_STATE_READY && !H.failed) {
        step_core_once();
    }
    if (H.failed) {
        return;
    }
    if (H.core.state != NEU_STATE_READY) {
        fail_now("Healthy board did not reach READY after WAKE (state=%s fault=%u)",
                 neu_state_name(H.core.state), (unsigned)H.core.last_fault);
        return;
    }
    send_str("START", true);
    uint64_t rec_run = H.board.now_ticks + UINT64_C(60) * MS_TICKS;
    while (H.board.now_ticks < rec_run && !H.failed) {
        step_core_once();
    }
    if (H.failed) {
        return;
    }

    /* Choose a persistent fault kind */
    static const sim_fault_kind_t p_faults[] = {
        SIM_FAULT_SUPPLY_FAIL_BASE,
        SIM_FAULT_SUPPLY_FAIL_EXP,
        SIM_FAULT_RUN_OK_WIRE_OPEN,
        SIM_FAULT_CLK_STOP,
        SIM_FAULT_GPIO2_PG_LOW,
        SIM_FAULT_MISSING_CHIP,
        SIM_FAULT_STUCK_MISO,
        SIM_FAULT_DRDY_SKEW,
    };
    sim_fault_kind_t kind = p_faults[rng_u32(rng, (uint32_t)(sizeof(p_faults) / sizeof(p_faults[0])))];
    if (H.board_count == 1u && (kind == SIM_FAULT_SUPPLY_FAIL_EXP || kind == SIM_FAULT_DRDY_SKEW)) {
        kind = SIM_FAULT_SUPPLY_FAIL_BASE;
    }

    sim_fault_t f;
    memset(&f, 0, sizeof(f));
    f.kind = kind;
    f.at_ticks = H.board.now_ticks + UINT64_C(200) * US_TICKS;
    f.duration_ticks = UINT64_C(0); /* permanent */
    f.chip_mask = (H.board_count == 2u && rng_u32(rng, 2u)) ? 2u : 1u;
    if (kind == SIM_FAULT_STUCK_MISO) {
        f.param_u8 = 0xFFu;
    } else if (kind == SIM_FAULT_DRDY_SKEW) {
        f.param_ticks = UINT64_C(200); /* 2.5 us */
        f.param_u32 = 0u;       /* permanent */
    }
    sim_board_schedule_fault(&H.board, &f);
    record_fault_timing(&f);
    uint64_t t_fault = f.at_ticks;
    elog_add(&H.elog, H.step, H.board.now_ticks,
             "PERSISTENT FAULT kind=%d mask=%u", (int)kind, f.chip_mask);

    /* SPEC-derived bound for IF_EN going low on the first hit:
     *   RUN_OK faults: <= 10 us hardware + ISR immediate -> allow 1 ms (for core step)
     *   Other faults while RUNNING: <= 1 sample period (4 ms) + read + 20 us cause wait -> allow 25 ms */
    uint64_t max_off_ticks = (kind == SIM_FAULT_SUPPLY_FAIL_BASE ||
                              kind == SIM_FAULT_SUPPLY_FAIL_EXP ||
                              kind == SIM_FAULT_RUN_OK_WIRE_OPEN)
                             ? (UINT64_C(2) * MS_TICKS) : (UINT64_C(25) * MS_TICKS);

    bool went_low = false;
    uint64_t limit_first = t_fault + max_off_ticks;
    while (H.board.now_ticks < limit_first && !H.failed) {
        step_core_once();
        if (!H.board.host_out[NEU_PIN_IF_EN]) {
            went_low = true;
            break;
        }
    }
    if (!H.failed && !went_low) {
        fail_now("Persistent fault kind=%d did not pull IF_EN low within %" PRIu64 " ms (state=%s)",
                 (int)kind, max_off_ticks / MS_TICKS, neu_state_name(H.core.state));
        return;
    }

    /* Now let automatic restarts run out (at most 3 restarts, each <= 15 s) -> must reach LOCKED */
    uint64_t lock_deadline = H.board.now_ticks + UINT64_C(50000) * MS_TICKS;
    while (H.board.now_ticks < lock_deadline && H.core.state != NEU_STATE_LOCKED && !H.failed) {
        step_core_once();
    }
    if (!H.failed && H.core.state != NEU_STATE_LOCKED) {
        fail_now("Persistent fault kind=%d did not reach LOCKED (state=%s restarts=%u)",
                 (int)kind, neu_state_name(H.core.state), (unsigned)H.core.restarts);
        return;
    }
    if (!H.failed && H.core.restarts > NEU_RESTARTS_MAX) {
        fail_now("Too many automatic restarts: %u > %u", (unsigned)H.core.restarts, NEU_RESTARTS_MAX);
        return;
    }
    if (!H.failed && H.board.host_out[NEU_PIN_IF_EN]) {
        fail_now("IF_EN is HIGH in LOCKED state!");
        return;
    }
    /* Step for 1 more second and verify IF_EN stays low and state stays LOCKED */
    uint64_t stay_end = H.board.now_ticks + UINT64_C(1000) * MS_TICKS;
    while (H.board.now_ticks < stay_end && !H.failed) {
        step_core_once();
        if (H.board.host_out[NEU_PIN_IF_EN] || H.core.state != NEU_STATE_LOCKED) {
            fail_now("Left LOCKED or raised IF_EN while fault stayed! state=%s if_en=%u",
                     neu_state_name(H.core.state), (unsigned)H.board.host_out[NEU_PIN_IF_EN]);
            return;
        }
    }

    /* Now clear faults and verify WAKE directly from LOCKED brings healthy board back to READY */
    sim_board_clear_faults(&H.board);
    H.fault_allows_clk_off = false;
    H.fault_allows_drdy_pause = false;
    /* Wait 30 ms for U10 supervisor release delay to clear */
    uint64_t rel_end = H.board.now_ticks + UINT64_C(35) * MS_TICKS;
    while (H.board.now_ticks < rel_end && !H.failed) {
        step_core_once();
    }
    send_str("WAKE", true);
    uint64_t wake_end = H.board.now_ticks + UINT64_C(15000) * MS_TICKS;
    while (H.board.now_ticks < wake_end && H.core.state != NEU_STATE_READY && !H.failed) {
        step_core_once();
    }
    if (!H.failed && H.core.state != NEU_STATE_READY) {
        fail_now("WAKE from LOCKED after clearing fault kind=%d did not reach READY! state=%s fault=%u",
                 (int)kind, neu_state_name(H.core.state), (unsigned)H.core.last_fault);
    }
}

/* --------------------------------------------------------------------------
 * Run one randomized life with a given board configuration and step budget
 * -------------------------------------------------------------------------- */
static void run_one_life(uint64_t seed, uint32_t run_idx, uint64_t steps, bool verbose) {
    static const neu_build_t build = {"0.1-adversary", "test", "power on", false, false};
    rng_t rng = {seed ^ ((uint64_t)(run_idx + 1u) * UINT64_C(0xD6E8FEB86659FD93))};

    memset(&H, 0, sizeof(H));
    H.seed = seed;
    H.run_idx = run_idx;
    H.verbose = verbose;
    H.board_count = 1u + rng_u32(&rng, 2u);
    H.reader_min_samples = 1u;

    sim_config_t cfg;
    sim_config_default(&cfg);
    cfg.has_expansion = (H.board_count == 2u);
    cfg.host_clk_ppm = rng_range(&rng, -40, 40);
    cfg.board_clk_ppm = rng_range(&rng, -50, 50);
    static const uint32_t decays[] = {0u, 20u, 100u, 1000u, UINT32_MAX};
    cfg.miso_decay_us = decays[rng_u32(&rng, 5u)];
    /* Start near 32-bit wrap half the time */
    if (rng_u32(&rng, 2u) != 0u) {
        cfg.initial_ticks = UINT64_C(0xFFFFFFFF) - (uint64_t)rng_u32(&rng, 20000000u);
    }
    /* Slight valid supply variations within BENCH limits */
    for (unsigned b = 0u; b < SIM_MAX_CHIPS; ++b) {
        cfg.avdd_v[b] = 4.90 + 0.002 * (double)rng_u32(&rng, 101u);
        cfg.dvdd_v[b] = 3.24 + 0.0012 * (double)rng_u32(&rng, 101u);
        cfg.vref_v[b] = 4.46 + 0.0008 * (double)rng_u32(&rng, 101u);
    }

    sim_board_init(&H.board, &cfg);
    for (unsigned b = 0u; b < H.board_count; ++b) {
        for (unsigned ch = 0u; ch < SIM_NUM_CHANNELS; ++ch) {
            sim_signal_cfg_t sig;
            memset(&sig, 0, sizeof(sig));
            sig.mode = SIM_SIG_RAMP_CODE;
            sig.base_code = ramp_base_code(b, ch);
            sig.step_code = ramp_step_code(b, ch);
            (void)sim_board_set_signal(&H.board, (uint8_t)b, (uint8_t)ch, &sig);
        }
    }
    init_wrapped_hal();
    neu_decoder_init(&H.decoder);
    neu_line_init(&H.line_buf);
    uint32_t boot_id = (uint32_t)(rng_next(&rng) | UINT64_C(1));
    if (!neu_stream_init(&H.stream, H.store, STREAM_STORE_SIZE, boot_id)) {
        fail_now("neu_stream_init failed");
        return;
    }
    if (!neu_core_init(&H.core, &H.wrapped_hal, &H.stream, &build)) {
        fail_now("neu_core_init failed");
        return;
    }
    elog_add(&H.elog, 0u, H.board.now_ticks,
             "INIT boards=%u host_ppm=%d board_ppm=%d decay=%u init_t=%" PRIu64,
             H.board_count, (int)cfg.host_clk_ppm, (int)cfg.board_clk_ppm,
             (unsigned)cfg.miso_decay_us, cfg.initial_ticks);

    /* Main randomized step loop: alternate run regimes so both STARTING/REST
     * AND deep RUNNING/READY/TESTING/MEASURING/STOPPING get heavy coverage. */
    bool deep_active_regime = (run_idx % 2u) == 0u;
    uint32_t stall_cooldown = 0u;
    uint32_t reader_toggle_cd = 0u;
    uint32_t phase_fault_mask = 0u;

    for (H.step = 1u; H.step <= steps && !H.failed; ++H.step) {
        unsigned st = (unsigned)H.core.state;
        if (st < 10u) {
            H.state_steps[st]++;
        }
        step_core_once();
        if (H.failed) {
            break;
        }
        if (H.core.state == NEU_STATE_STARTING &&
            (H.core.step == NEU_STEP_WAIT_VCAP || H.core.step == NEU_STEP_WAIT_REFERENCE)) {
            int burst = deep_active_regime ? 500 : 120;
            if (deep_active_regime || rng_u32(&rng, 6u) != 0u) {
                for (int ff = 0; ff < burst && !H.failed && H.core.state == NEU_STATE_STARTING &&
                     (H.core.step == NEU_STEP_WAIT_VCAP || H.core.step == NEU_STEP_WAIT_REFERENCE); ++ff) {
                    step_core_once();
                }
                if (H.failed) {
                    break;
                }
            }
        } else if (H.core.state == NEU_STATE_REST && (deep_active_regime || rng_u32(&rng, 4u) != 0u)) {
            for (int ff = 0; ff < 80 && !H.failed && H.core.state == NEU_STATE_REST; ++ff) {
                step_core_once();
            }
            if (H.failed) {
                break;
            }
        }

        /* 2. Occasionally slow down or pause the reader, then resume */
        uint32_t reader_denom = (H.core.state == NEU_STATE_RUNNING) ? 45u : 120u;
        if (reader_toggle_cd == 0u && rng_u32(&rng, reader_denom) == 0u) {
            uint32_t rmode = rng_u32(&rng, 3u);
            if (rmode == 0u) {
                H.reader_stopped = true;
                reader_toggle_cd = 15u + rng_u32(&rng, 80u);
                elog_add(&H.elog, H.step, H.board.now_ticks, "READER stopped for %u steps", reader_toggle_cd);
            } else if (rmode == 1u) {
                H.reader_stopped = false;
                H.reader_min_samples = 10u + rng_u32(&rng, 20u);
                reader_toggle_cd = 20u;
            } else {
                H.reader_stopped = false;
                H.reader_min_samples = 1u;
                drain_stream(true);
            }
        } else if (reader_toggle_cd > 0u) {
            reader_toggle_cd--;
            if (reader_toggle_cd == 0u && H.reader_stopped) {
                H.reader_stopped = false;
                H.reader_min_samples = 1u;
                drain_stream(true);
                elog_add(&H.elog, H.step, H.board.now_ticks, "READER resumed");
            }
        }

        /* 3. Periodically simulate task hold-up up to 50 ms (extra aggressive during RUNNING & STOPPING!) */
        uint32_t stall_denom = (H.core.state == NEU_STATE_RUNNING || H.core.state == NEU_STATE_STOPPING) ? 35u : 140u;
        if (stall_cooldown == 0u && rng_u32(&rng, stall_denom) == 0u) {
            /* Sometimes schedule a fault right inside the upcoming stall window! */
            if (H.core.state == NEU_STATE_RUNNING && rng_u32(&rng, 3u) == 0u) {
                inject_random_fault(&rng, false);
            }
            uint32_t hold_us = 1000u + rng_u32(&rng, 49001u); /* 1..50 ms */
            H.total_stalls++;
            simulate_task_stall(hold_us);
            stall_cooldown = 15u;
        } else if (stall_cooldown > 0u) {
            stall_cooldown--;
        }

        /* 4. Inject single or clustered (2-3 close together) faults in ALL phases */
        st = (unsigned)H.core.state;
        uint32_t state_bit = 1u << st;
        uint32_t fault_denom;
        if (H.core.state == NEU_STATE_STARTING) {
            fault_denom = deep_active_regime ? 2000u : 120u;
        } else if (H.core.state == NEU_STATE_STOPPING || H.core.state == NEU_STATE_MEASURING ||
                   H.core.state == NEU_STATE_TESTING || H.core.state == NEU_STATE_REST) {
            fault_denom = 12u;
        } else if (H.core.state == NEU_STATE_RUNNING) {
            fault_denom = 60u;
        } else {
            fault_denom = 60u;
        }
        bool want_fault = (rng_u32(&rng, fault_denom) == 0u) ||
                          (!deep_active_regime && (phase_fault_mask & state_bit) == 0u && rng_u32(&rng, 4u) == 0u);
        if (want_fault && H.core.state != NEU_STATE_OFF && H.core.state != NEU_STATE_SIM) {
            phase_fault_mask |= state_bit;
            if (st < 10u) {
                H.state_faults[st]++;
            }
            uint32_t cluster = (rng_u32(&rng, 3u) == 0u) ? (2u + rng_u32(&rng, 2u)) : 1u;
            for (uint32_t k = 0u; k < cluster; ++k) {
                inject_random_fault(&rng, false);
            }
        }

        /* 5. Send random commands (biased to drive state machine through ALL states!) */
        uint32_t cmd_roll = rng_u32(&rng, 1000u);
        uint32_t rand_cmd_thresh = (H.core.state == NEU_STATE_STARTING) ? (deep_active_regime ? 3u : 30u) : 45u;
        if (cmd_roll < rand_cmd_thresh) {
            if (st < 10u) {
                H.state_cmds[st]++;
            }
            send_random_command(&rng);
        } else if (H.core.state == NEU_STATE_OFF && cmd_roll < 450u) {
            if (st < 10u) {
                H.state_cmds[st]++;
            }
            if (rng_u32(&rng, 5u) == 0u) {
                send_str(rng_u32(&rng, 2u) ? "SIM START 1" : "SIM START 2", true);
            } else {
                send_str("WAKE", true);
            }
        } else if (H.core.state == NEU_STATE_READY && cmd_roll < 650u) {
            if (st < 10u) {
                H.state_cmds[st]++;
            }
            uint32_t act = rng_u32(&rng, 8u);
            if (act < 4u) {
                send_str("START", true);
            } else if (act == 4u) {
                send_str("SUPPLY", true);
            } else if (act == 5u) {
                send_str("SPITEST 15", true);
            } else if (act == 6u) {
                send_str("SPITEST ID", true);
            } else {
                send_str("BIAS ARM 6", true);
                if (H.bias_armed && rng_u32(&rng, 2u)) {
                    char buf[64];
                    (void)snprintf(buf, sizeof(buf), "BIAS ON %u %u",
                                   (unsigned)H.bias_armed_pairs, (unsigned)H.bias_armed_code);
                    send_str(buf, true);
                }
            }
        } else if (H.core.state == NEU_STATE_RUNNING && cmd_roll < 60u) {
            if (st < 10u) {
                H.state_cmds[st]++;
            }
            send_str(rng_u32(&rng, 3u) == 0u ? "SLEEP" : "STOP", true);
        } else if (H.core.state == NEU_STATE_SIM && cmd_roll < 90u) {
            if (st < 10u) {
                H.state_cmds[st]++;
            }
            send_str(rng_u32(&rng, 2u) ? "SIM STOP" : "STOP", true);
        } else if (H.core.state == NEU_STATE_LOCKED && cmd_roll < 450u) {
            if (st < 10u) {
                H.state_cmds[st]++;
            }
            if (rng_u32(&rng, 2u) == 0u) {
                sim_board_clear_faults(&H.board);
                H.fault_allows_clk_off = false;
                H.fault_allows_drdy_pause = false;
            }
            send_str("WAKE", true);
        }

        /* 6. Periodically clear transient faults only when idle/locked (never mid-recording!) */
        if ((H.step % 600u) == 0u && !H.rec_open &&
            (H.core.state == NEU_STATE_LOCKED || H.core.state == NEU_STATE_OFF)) {
            sim_board_clear_faults(&H.board);
            H.fault_allows_clk_off = false;
            H.fault_allows_drdy_pause = false;
        }
    }

    /* End of run: verify persistent fault shutdown + LOCKED + WAKE recovery */
    if (!H.failed) {
        test_persistent_fault_shutdown(&rng);
    }

    /* Final clean SLEEP and verify END matches BEGIN */
    if (!H.failed) {
        H.reader_stopped = false;
        H.reader_min_samples = 1u;
        drain_stream(true);
        send_str("SLEEP", true);
        uint64_t stop_end = H.board.now_ticks + UINT64_C(100) * MS_TICKS;
        while (H.board.now_ticks < stop_end && H.core.state != NEU_STATE_OFF && !H.failed) {
            step_core_once();
        }
        drain_stream(true);
        if (!H.failed && !H.notes_were_lost && H.total_begins != H.total_ends) {
            fail_now("Final BEGIN(%u) != END(%u)!", H.total_begins, H.total_ends);
        }
        if (!H.failed && H.board.host_out[NEU_PIN_IF_EN]) {
            fail_now("IF_EN still HIGH after final SLEEP!");
        }
    }

    if (verbose && !H.failed) {
        printf("  run %u (seed=%" PRIu64 " boards=%u): OK (%" PRIu64 " steps, %u recordings, t=%" PRIu64 " s)\n",
               run_idx, seed, H.board_count, steps, H.total_ends,
               (H.board.now_ticks - cfg.initial_ticks) / (UINT64_C(1000) * MS_TICKS));
    }
}

int main(int argc, char **argv) {
    uint64_t seed = UINT64_C(20261224);
    uint32_t runs = 20u;
    uint64_t steps_per_run = 3000u;
    bool verbose = false;

    for (int i = 1; i < argc; ++i) {
        if (strcmp(argv[i], "--seed") == 0 && i + 1 < argc) {
            seed = strtoull(argv[++i], NULL, 0);
        } else if (strcmp(argv[i], "--runs") == 0 && i + 1 < argc) {
            runs = (uint32_t)strtoul(argv[++i], NULL, 0);
        } else if (strcmp(argv[i], "--steps") == 0 && i + 1 < argc) {
            steps_per_run = strtoull(argv[++i], NULL, 0);
        } else if (strcmp(argv[i], "--verbose") == 0) {
            verbose = true;
        } else {
            fprintf(stderr, "Usage: %s [--seed S] [--runs R] [--steps N] [--verbose]\n", argv[0]);
            return 2;
        }
    }

    uint64_t total_steps = 0u;
    uint64_t agg_state_steps[10] = {0};
    uint64_t agg_state_faults[10] = {0};
    uint64_t agg_state_cmds[10] = {0};
    uint64_t agg_samples = 0u, agg_stalls = 0u, agg_recs = 0u;

    for (uint32_t r = 0u; r < runs; ++r) {
        run_one_life(seed, r, steps_per_run, verbose);
        if (H.failed) {
            fprintf(stderr, "REPRODUCE: random_life.exe --seed %" PRIu64 " --runs %u --steps %" PRIu64 "\n",
                    seed, runs, steps_per_run);
            return 1;
        }
        total_steps += steps_per_run;
        agg_samples += H.total_samples_checked;
        agg_stalls += H.total_stalls;
        agg_recs += H.total_ends;
        for (unsigned s = 0u; s < 10u; ++s) {
            agg_state_steps[s] += H.state_steps[s];
            agg_state_faults[s] += H.state_faults[s];
            agg_state_cmds[s] += H.state_cmds[s];
        }
    }

    printf("ok    random_life: seed=%" PRIu64 ", %u runs, %" PRIu64 " steps, %" PRIu64 " recs, %" PRIu64 " samples, %" PRIu64 " stalls\n",
           seed, runs, total_steps, agg_recs, agg_samples, agg_stalls);
    if (verbose) {
        printf("  state coverage (steps / cmds / faults):\n");
        for (unsigned s = 0u; s < 10u; ++s) {
            printf("    %-10s: %8" PRIu64 " / %6" PRIu64 " / %6" PRIu64 "\n",
                   neu_state_name((neu_state_t)s), agg_state_steps[s], agg_state_cmds[s], agg_state_faults[s]);
        }
    }
    return 0;
}
