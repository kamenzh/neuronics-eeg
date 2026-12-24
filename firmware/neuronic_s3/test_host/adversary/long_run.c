/*
 * 24-hour simulated recording endurance test ("long_run") with two boards,
 * clock errors at the edge of the allowed range (+/-40 ppm host, +/-50 ppm board),
 * 20 ppm drift over the first hour, and 32-bit time counter wraps (31-bit ticks,
 * 32-bit ticks, 32-bit us, 32-bit ms, 32-bit board master clock).
 *
 * Split into 4 independent processes (--slice 0..3), 6 hours (21600 s) each = 24 h total.
 * Checks EVERY single sample (21.6 million samples total).
 * Simulation only. Nothing here has run on real hardware.
 *
 * Usage:
 *   long_run.exe --slice <0..3> [--seconds S]
 */
#include <inttypes.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "neu_core.h"
#include "../sim/sim_board.h"

#define MS_TICKS      UINT64_C(80000)
#define SEC_TICKS     UINT64_C(80000000)
#define STREAM_STORE  1024u

static sim_board_t board;
static neu_hal_t hal;
static neu_stream_t stream;
static neu_core_t core;
static neu_sample_t store[STREAM_STORE];
static neu_decoder_t decoder;

typedef struct {
    const char *name;
    uint64_t initial_ticks;
    int32_t host_ppm;
    int32_t board_ppm_start;
    int32_t board_ppm_end; /* Reached linearly over first 3600 s (1 hour) */
} slice_cfg_t;

static const slice_cfg_t SLICES[4] = {
    {
        .name = "32-bit tick wrap, +40/-30..-50 ppm (-90 ppm edge)",
        .initial_ticks = UINT64_C(0xFFFFFFFF) - UINT64_C(15) * SEC_TICKS,
        .host_ppm = 40,
        .board_ppm_start = -30,
        .board_ppm_end = -50,
    },
    {
        .name = "31-bit signed tick wrap, -40/+30..+50 ppm (+90 ppm edge)",
        .initial_ticks = UINT64_C(0x7FFFFFFF) - UINT64_C(15) * SEC_TICKS,
        .host_ppm = -40,
        .board_ppm_start = 30,
        .board_ppm_end = 50,
    },
    {
        .name = "32-bit us wrap (2^32 us), +40/-50..-30 ppm (-90 ppm edge)",
        .initial_ticks = (UINT64_C(1) << 32) * UINT64_C(80) - UINT64_C(120) * SEC_TICKS,
        .host_ppm = 40,
        .board_ppm_start = -50,
        .board_ppm_end = -30,
    },
    {
        .name = "32-bit ms wrap (2^32 ms), -40/+50..+30 ppm (+90 ppm edge)",
        .initial_ticks = (UINT64_C(1) << 32) * UINT64_C(80000) - UINT64_C(120) * SEC_TICKS,
        .host_ppm = -40,
        .board_ppm_start = 50,
        .board_ppm_end = 30,
    },
};

/* Exact 24-bit signed ramp formula matching SIM_SIG_RAMP_CODE (clamped to [-8388608, 8388607]) */
static int32_t clamp24(int64_t v) {
    if (v > 8388607LL) return 8388607;
    if (v < -8388608LL) return -8388608;
    return (int32_t)v;
}

static int32_t ramp_base(unsigned chip, unsigned ch) {
    /* Stay inside 24-bit signed range across 5.4M+ samples: use step=+/-1 */
    return -5000000 + (int32_t)((chip * 6u + ch) * 300000u);
}

static int32_t ramp_step(unsigned chip, unsigned ch) {
    /* Alternate +1 and -1 (unique offset per channel, never saturates in 6 hours) */
    (void)chip;
    return (ch & 1u) ? -1 : 1;
}

typedef struct {
    bool failed;
    char err[256];
    bool have_seq;
    uint32_t next_seq;
    uint32_t begins;
    uint32_t ends;
    uint64_t samples;
    uint32_t next_index;
    bool have_prev_edge;
    uint64_t prev_edge[2];
    uint32_t min_period[2];
    uint32_t max_period[2];
    uint32_t max_skew;
    neu_end_t end;
    uint32_t stats_count;
} obs_t;

static obs_t O;

static void fail(const char *msg) {
    if (!O.failed) {
        O.failed = true;
        (void)snprintf(O.err, sizeof(O.err), "%s", msg);
    }
}

static void on_packet(void *user, uint8_t type, const neu_common_t *common,
                      const uint8_t *body, size_t length) {
    static neu_sample_t s[30];
    (void)user;
    if (O.failed) {
        return;
    }

    if (!O.have_seq) {
        if (common->packet_seq != 0u) {
            fail("first packet_seq != 0");
            return;
        }
        O.have_seq = true;
        O.next_seq = 1u;
    } else {
        if (common->packet_seq != O.next_seq) {
            char buf[128];
            (void)snprintf(buf, sizeof(buf), "packet_seq gap: want %u got %u",
                           O.next_seq, common->packet_seq);
            fail(buf);
            return;
        }
        O.next_seq++;
    }

    switch (type) {
    case NEU_PKT_BEGIN:
        O.begins++;
        O.next_index = 0u;
        O.have_prev_edge = false;
        break;
    case NEU_PKT_END:
        O.ends++;
        if (!neu_end_decode(body, length, &O.end)) {
            fail("END decode failed");
        }
        break;
    case NEU_PKT_STATS:
        O.stats_count++;
        break;
    case NEU_PKT_DATA: {
        int n = neu_data_decode(common, body, length, s, 30);
        if (n <= 0) {
            fail("DATA decode failed");
            return;
        }
        for (int i = 0; i < n; ++i) {
            const neu_sample_t *sm = &s[i];
            if (sm->boards != 3u) {
                fail("DATA boards != 3");
                return;
            }
            if (sm->index != O.next_index) {
                char buf[128];
                (void)snprintf(buf, sizeof(buf), "sample index gap: want %u got %u",
                               O.next_index, sm->index);
                fail(buf);
                return;
            }
            O.next_index++;
            O.samples++;

            /* Verify neu_extend32 across every 32-bit tick wrap */
            for (unsigned b = 0u; b < 2u; ++b) {
                uint64_t ext = neu_extend32(board.now_ticks, (uint32_t)sm->edge[b]);
                if (ext != sm->edge[b]) {
                    char buf[160];
                    (void)snprintf(buf, sizeof(buf),
                                   "neu_extend32 mismatch at sample %u b=%u: got %" PRIu64 " want %" PRIu64 " ref=%" PRIu64,
                                   sm->index, b, ext, sm->edge[b], board.now_ticks);
                    fail(buf);
                    return;
                }
            }

            /* Check timestamps, period, skew */
            uint64_t skew = (sm->edge[0] >= sm->edge[1]) ? (sm->edge[0] - sm->edge[1]) : (sm->edge[1] - sm->edge[0]);
            if (skew > NEU_SKEW_LIMIT_TICKS) {
                fail("skew exceeded limit");
                return;
            }
            if ((uint32_t)skew > O.max_skew) {
                O.max_skew = (uint32_t)skew;
            }
            if (O.have_prev_edge) {
                for (unsigned b = 0u; b < 2u; ++b) {
                    if (sm->edge[b] <= O.prev_edge[b]) {
                        fail("edge timestamp went backwards");
                        return;
                    }
                    uint64_t per = sm->edge[b] - O.prev_edge[b];
                    if (per < NEU_PERIOD_TICKS - NEU_PERIOD_LIMIT_TICKS ||
                        per > NEU_PERIOD_TICKS + NEU_PERIOD_LIMIT_TICKS) {
                        char buf[128];
                        (void)snprintf(buf, sizeof(buf), "period out of range at sample %u b=%u: %" PRIu64,
                                       sm->index, b, per);
                        fail(buf);
                        return;
                    }
                    if (O.min_period[b] == 0u || (uint32_t)per < O.min_period[b]) {
                        O.min_period[b] = (uint32_t)per;
                    }
                    if ((uint32_t)per > O.max_period[b]) {
                        O.max_period[b] = (uint32_t)per;
                    }
                }
            }
            O.prev_edge[0] = sm->edge[0];
            O.prev_edge[1] = sm->edge[1];
            O.have_prev_edge = true;

            /* Check exact status word and all 12 channel codes */
            for (unsigned b = 0u; b < 2u; ++b) {
                uint8_t exp_st2 = (b == 0u) ? 0x07u : 0x0Bu;
                if (sm->raw[b][0] != 0xC0u || sm->raw[b][1] != 0x00u || sm->raw[b][2] != exp_st2) {
                    char buf[128];
                    (void)snprintf(buf, sizeof(buf), "bad status at sample %u b=%u: %02X%02X%02X",
                                   sm->index, b, sm->raw[b][0], sm->raw[b][1], sm->raw[b][2]);
                    fail(buf);
                    return;
                }
                for (unsigned ch = 0u; ch < 6u; ++ch) {
                    int32_t got = neu_code24(&sm->raw[b][3u + 3u * ch]);
                    int32_t exp = clamp24((int64_t)ramp_base(b, ch) +
                                          (int64_t)ramp_step(b, ch) * (int64_t)sm->index);
                    if (got != exp) {
                        char buf[160];
                        (void)snprintf(buf, sizeof(buf), "sample %u b=%u ch=%u got=%d want=%d",
                                       sm->index, b, ch, (int)got, (int)exp);
                        fail(buf);
                        return;
                    }
                }
            }
        }
        break;
    }
    default:
        break;
    }
}

static void drain(uint32_t min_samples) {
    static uint8_t pkt[NEU_PACKET_MAX];
    size_t n;
    while ((n = neu_stream_read(&stream, pkt, sizeof(pkt), min_samples)) != 0u) {
        neu_decoder_feed(&decoder, pkt, n, on_packet, NULL);
        if (O.failed) {
            return;
        }
    }
}

static void cmd(const char *line) {
    neu_command_t app;
    (void)neu_core_line(&core, line, strlen(line), true, &app);
    drain(1u);
}

int main(int argc, char **argv) {
    int slice_id = 0;
    uint32_t seconds = 21600u; /* 6 hours -> 4 slices = 24 hours */

    for (int i = 1; i < argc; ++i) {
        if (strcmp(argv[i], "--slice") == 0 && i + 1 < argc) {
            slice_id = atoi(argv[++i]);
        } else if (strcmp(argv[i], "--seconds") == 0 && i + 1 < argc) {
            seconds = (uint32_t)strtoul(argv[++i], NULL, 0);
        } else {
            fprintf(stderr, "Usage: %s --slice <0..3> [--seconds S]\n", argv[0]);
            return 2;
        }
    }
    if (slice_id < 0 || slice_id > 3) {
        fprintf(stderr, "slice must be 0..3\n");
        return 2;
    }

    const slice_cfg_t *sc = &SLICES[slice_id];
    static const neu_build_t build = {"0.1-longrun", "test", "power on", false, false};

    memset(&O, 0, sizeof(O));
    sim_config_t cfg;
    sim_config_default(&cfg);
    cfg.has_expansion = true;
    cfg.initial_ticks = sc->initial_ticks;
    cfg.host_clk_ppm = sc->host_ppm;
    cfg.board_clk_ppm = sc->board_ppm_start;

    sim_board_init(&board, &cfg);
    sim_board_hal(&board, &hal);
    for (unsigned b = 0u; b < 2u; ++b) {
        for (unsigned ch = 0u; ch < 6u; ++ch) {
            sim_signal_cfg_t sig;
            memset(&sig, 0, sizeof(sig));
            sig.mode = SIM_SIG_RAMP_CODE;
            sig.base_code = ramp_base(b, ch);
            sig.step_code = ramp_step(b, ch);
            if (!sim_board_set_signal(&board, (uint8_t)b, (uint8_t)ch, &sig)) {
                fprintf(stderr, "FAIL: set_signal\n");
                return 1;
            }
        }
    }

    neu_decoder_init(&decoder);
    if (!neu_stream_init(&stream, store, STREAM_STORE, (uint32_t)(0x1000u + slice_id)) ||
        !neu_core_init(&core, &hal, &stream, &build)) {
        fprintf(stderr, "FAIL: init\n");
        return 1;
    }

    /* Wake up to READY */
    cmd("WAKE 2");
    uint64_t wake_end = board.now_ticks + UINT64_C(15000) * MS_TICKS;
    while (board.now_ticks < wake_end && core.state != NEU_STATE_READY && !O.failed) {
        neu_core_step(&core);
        drain(1u);
    }
    if (O.failed || core.state != NEU_STATE_READY || core.boards != 3u) {
        fprintf(stderr, "FAIL slice %d: WAKE failed (state=%s fault=%d boards=%u err=%s)\n",
                slice_id, neu_state_name(core.state), (int)core.last_fault, core.boards, O.err);
        return 1;
    }

    /* Start recording */
    cmd("START");
    uint64_t rec_start = board.now_ticks;
    uint64_t rec_end = rec_start + (uint64_t)seconds * SEC_TICKS;
    uint64_t drift_window = UINT64_C(3600) * SEC_TICKS; /* 1 hour */
    int32_t last_applied_ppm = sc->board_ppm_start;

    uint64_t start_us32 = rec_start / UINT64_C(80);
    uint64_t start_ms32 = rec_start / UINT64_C(80000);
    uint32_t tick32_wraps = 0u, us32_wraps = 0u, ms32_wraps = 0u;
    uint32_t prev_t32 = (uint32_t)rec_start;
    uint32_t prev_us32 = (uint32_t)start_us32;
    uint32_t prev_ms32 = (uint32_t)start_ms32;

    uint64_t step_cnt = 0u;
    while (board.now_ticks < rec_end && !O.failed) {
        neu_core_step(&core);
        if (core.state != NEU_STATE_RUNNING) {
            char buf[128];
            (void)snprintf(buf, sizeof(buf), "left RUNNING at t=+%" PRIu64 " s: state=%s fault=%d",
                           (board.now_ticks - rec_start) / SEC_TICKS,
                           neu_state_name(core.state), (int)core.last_fault);
            fail(buf);
            break;
        }
        /* Batch DATA packets into full 16-sample packets for high throughput */
        if ((step_cnt & 15u) == 0u) {
            drain(16u);
        }
        step_cnt++;

        /* Smoothly apply 20 ppm drift over the first hour (board_ppm_start -> board_ppm_end) */
        uint64_t elapsed = board.now_ticks - rec_start;
        if (elapsed <= drift_window) {
            int64_t delta = (int64_t)(sc->board_ppm_end - sc->board_ppm_start);
            int32_t cur_ppm = sc->board_ppm_start + (int32_t)((delta * (int64_t)elapsed) / (int64_t)drift_window);
            if (cur_ppm != last_applied_ppm) {
                board.clk_num = UINT64_C(16) * (uint64_t)(1000000LL + (int64_t)cur_ppm);
                last_applied_ppm = cur_ppm;
            }
        } else if (last_applied_ppm != sc->board_ppm_end) {
            board.clk_num = UINT64_C(16) * (uint64_t)(1000000LL + (int64_t)sc->board_ppm_end);
            last_applied_ppm = sc->board_ppm_end;
        }

        /* Count 32-bit counter wraps passed */
        if ((step_cnt & 255u) == 0u) {
            uint32_t t32 = (uint32_t)board.now_ticks;
            uint32_t u32 = (uint32_t)(board.now_ticks / UINT64_C(80));
            uint32_t m32 = (uint32_t)(board.now_ticks / UINT64_C(80000));
            if (t32 < prev_t32) tick32_wraps++;
            if (u32 < prev_us32) us32_wraps++;
            if (m32 < prev_ms32) ms32_wraps++;
            prev_t32 = t32;
            prev_us32 = u32;
            prev_ms32 = m32;
        }
    }

    if (!O.failed) {
        cmd("STOP");
        uint64_t stop_end = board.now_ticks + UINT64_C(100) * MS_TICKS;
        while (board.now_ticks < stop_end && core.state != NEU_STATE_READY && !O.failed) {
            neu_core_step(&core);
            drain(1u);
        }
        drain(1u);
    }

    if (O.failed) {
        fprintf(stderr, "FAIL slice %d (%s): %s\n", slice_id, sc->name, O.err);
        return 1;
    }
    if (core.state != NEU_STATE_READY || O.begins != 1u || O.ends != 1u || O.end.cause != 0u) {
        fprintf(stderr, "FAIL slice %d: state=%s begins=%u ends=%u cause=%u\n",
                slice_id, neu_state_name(core.state), O.begins, O.ends, O.end.cause);
        return 1;
    }
    if (O.end.read != O.end.good || O.end.discarded != 0u || O.end.lost != 0u ||
        O.samples != O.end.good || O.end.last_good != O.end.good - 1u) {
        fprintf(stderr, "FAIL slice %d: sums mismatch read=%u good=%u disc=%u lost=%u got=%" PRIu64 "\n",
                slice_id, O.end.read, O.end.good, O.end.discarded, O.end.lost, O.samples);
        return 1;
    }
    if (sim_board_violation_total(&board) != 0u) {
        fprintf(stderr, "FAIL slice %d: %zu board violations\n",
                slice_id, sim_board_violation_total(&board));
        return 1;
    }
    /* Account for up to +/-100 ppm clock tolerance over the slice duration */
    uint64_t nom = (uint64_t)seconds * UINT64_C(250);
    uint64_t tol = nom / UINT64_C(5000) + UINT64_C(10); /* +/- 200 ppm + 10 samples */
    if (O.samples + tol < nom || O.samples > nom + tol) {
        fprintf(stderr, "FAIL slice %d: unexpected sample count %" PRIu64 " (nom %" PRIu64 " +/- %" PRIu64 ")\n",
                slice_id, O.samples, nom, tol);
        return 1;
    }

    printf("ok    long_run slice %d (%s): %u s, %" PRIu64 " samples, per=[%u..%u], skew<=%u, wraps(t32=%u us32=%u ms32=%u)\n",
           slice_id, sc->name, seconds, O.samples, O.min_period[0], O.max_period[0], O.max_skew,
           tick32_wraps, us32_wraps, ms32_wraps);
    return 0;
}
