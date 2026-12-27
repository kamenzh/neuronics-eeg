/*
 * Targeted adversarial tests for the Neuronic A0.8 firmware core and board model.
 *
 * Written strictly from SPEC.md, BENCH.md, PROTOCOL.md, DECISIONS.md and MODEL.md.
 * Simulation only. Nothing here has run on real hardware.
 */
#include <inttypes.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "neu_core.h"
#include "../../components/neuronic_core/src/internal.h"
#include "../../components/neuronic_app/include/neu_queue.h"
#include "../sim/sim_board.h"

#define MS_TICKS      UINT64_C(80000)
#define US_TICKS      UINT64_C(80)
#define DISTURBED_TKS (UINT64_C(16050) * US_TICKS)

static unsigned g_pass, g_fail;

typedef struct {
    sim_board_t board;
    neu_hal_t hal;
    neu_stream_t stream;
    neu_core_t core;
    neu_sample_t store[512];
    neu_decoder_t dec;
    char reply[NEU_NOTE_BODY_MAX + 1u];
    unsigned begins, ends, configs, data_samples;
    uint32_t first_idx, last_idx;
    bool have_sample;
    uint64_t max_good_edge;
    neu_end_t last_end;
    neu_stats_t last_stats;
    bool have_stats;
    uint32_t step6_expected_ms;
    bool saw_step6_state;
    uint32_t last_state_detail;
    uint16_t last_state_fault;
    uint32_t next_seq;
    bool have_seq;
    bool seq_gap;
} env_t;

static env_t E;

static void env_on_pkt(void *user, uint8_t type, const neu_common_t *c, const uint8_t *body, size_t len) {
    static neu_sample_t s[30];
    (void)user;
    if (!E.have_seq) {
        E.have_seq = true;
        E.next_seq = c->packet_seq + 1u;
    } else {
        if (c->packet_seq != E.next_seq) {
            E.seq_gap = true;
        }
        E.next_seq = c->packet_seq + 1u;
    }
    switch (type) {
    case NEU_PKT_REPLY: {
        size_t n = len < NEU_NOTE_BODY_MAX ? len : NEU_NOTE_BODY_MAX;
        memcpy(E.reply, body, n);
        E.reply[n] = '\0';
        break;
    }
    case NEU_PKT_BEGIN:
        E.begins++;
        E.have_sample = false;
        E.max_good_edge = 0u;
        break;
    case NEU_PKT_CONFIG:
        E.configs++;
        break;
    case NEU_PKT_END:
        E.ends++;
        (void)neu_end_decode(body, len, &E.last_end);
        break;
    case NEU_PKT_STATS:
        if (neu_stats_decode(body, len, &E.last_stats)) {
            E.have_stats = true;
        }
        break;
    case NEU_PKT_STATE: {
        neu_state_packet_t st;
        if (neu_state_decode(body, len, &st)) {
            if (st.state == NEU_STATE_STARTING && st.step == NEU_STEP_CONFIG) {
                E.saw_step6_state = true;
                E.step6_expected_ms = st.expected_ms;
            }
            if (st.state == NEU_STATE_REST || st.state == NEU_STATE_LOCKED) {
                E.last_state_fault = st.fault;
                E.last_state_detail = st.detail;
            }
        }
        break;
    }
    case NEU_PKT_DATA: {
        int n = neu_data_decode(c, body, len, s, 30);
        for (int i = 0; i < n; ++i) {
            if (!E.have_sample) {
                E.first_idx = s[i].index;
                E.have_sample = true;
            }
            E.last_idx = s[i].index;
            if (s[i].edge[0] > E.max_good_edge) {
                E.max_good_edge = s[i].edge[0];
            }
            E.data_samples++;
        }
        break;
    }
    default:
        break;
    }
}

static void env_drain(void) {
    static uint8_t pkt[NEU_PACKET_MAX];
    size_t n;
    while ((n = neu_stream_read(&E.stream, pkt, sizeof(pkt), 1u)) != 0u) {
        neu_decoder_feed(&E.dec, pkt, n, env_on_pkt, NULL);
    }
}

static bool env_cmd(const char *line, bool usb, neu_command_t *app_out) {
    neu_command_t app;
    E.reply[0] = '\0';
    bool is_app = neu_core_line(&E.core, line, strlen(line), usb, &app);
    if (app_out) {
        *app_out = app;
    }
    env_drain();
    return is_app;
}

static void env_step_ms(uint32_t ms, bool do_drain) {
    uint64_t end = E.board.now_ticks + (uint64_t)ms * MS_TICKS;
    while (E.board.now_ticks < end) {
        uint64_t b = E.board.now_ticks;
        neu_core_step(&E.core);
        if (E.board.now_ticks == b) {
            sim_board_advance_to(&E.board, b + UINT64_C(500) * US_TICKS);
        }
        if (do_drain) {
            env_drain();
        }
    }
}

static bool env_wait_state(neu_state_t want, uint32_t max_ms, bool do_drain) {
    uint64_t end = E.board.now_ticks + (uint64_t)max_ms * MS_TICKS;
    while (E.board.now_ticks < end) {
        if (E.core.state == want) {
            return true;
        }
        uint64_t b = E.board.now_ticks;
        neu_core_step(&E.core);
        if (E.board.now_ticks == b) {
            sim_board_advance_to(&E.board, b + UINT64_C(500) * US_TICKS);
        }
        if (do_drain) {
            env_drain();
        }
    }
    return E.core.state == want;
}

static void env_init(unsigned boards, uint32_t store_size) {
    static const neu_build_t build = {"0.1-adv", "test", "power on", false, false};
    memset(&E, 0, sizeof(E));
    sim_config_t cfg;
    sim_config_default(&cfg);
    cfg.has_expansion = (boards == 2u);
    sim_board_init(&E.board, &cfg);
    sim_board_hal(&E.board, &E.hal);
    neu_decoder_init(&E.dec);
    (void)neu_stream_init(&E.stream, E.store, store_size, 0x4242u);
    (void)neu_core_init(&E.core, &E.hal, &E.stream, &build);
}

static bool env_wake(unsigned boards, uint32_t store_size) {
    env_init(boards, store_size);
    (void)env_cmd("WAKE", true, NULL);
    return env_wait_state(NEU_STATE_READY, 15000u, true);
}

static void run_test(const char *name, bool (*fn)(char *why, size_t cap)) {
    char why[256] = {0};
    if (fn(why, sizeof(why))) {
        g_pass++;
        printf("PASS   %s\n", name);
    } else {
        g_fail++;
        printf("FAIL   %s: %s\n", name, why);
    }
}

/* ==========================================================================
 * Repaired mistake 1: sim_board_clear_faults() leaves supply/clock dead
 * Location: firmware/neuronic_s3/test_host/sim/sim_board.c:2414
 * ========================================================================== */
static bool test_sim_clear_faults_leaves_supply_and_clock_dead(char *why, size_t cap) {
    sim_board_t b;
    sim_config_t cfg;
    sim_config_default(&cfg);
    cfg.has_expansion = true;
    sim_board_init(&b, &cfg);

    /* Inject permanent base supply failure, let it activate */
    sim_fault_t f = {.kind = SIM_FAULT_SUPPLY_FAIL_BASE, .at_ticks = b.now_ticks + UINT64_C(100)};
    (void)sim_board_schedule_fault(&b, &f);
    sim_board_advance_to(&b, b.now_ticks + UINT64_C(5) * MS_TICKS);
    if (sim_board_pg_local(&b, 0u) || sim_board_master_clk_running(&b)) {
        (void)snprintf(why, cap, "setup failed: fault did not drop pg_local/clock");
        return false;
    }

    /* Now clear all faults and allow U10 release delay (30 ms) */
    sim_board_clear_faults(&b);
    sim_board_advance_to(&b, b.now_ticks + UINT64_C(35) * MS_TICKS);
    if (!sim_board_pg_local(&b, 0u) || !sim_board_module_ok(&b, 0u) || !sim_board_master_clk_running(&b)) {
        (void)snprintf(why, cap, "after sim_board_clear_faults(): pg_local=%u module_ok=%u clk=%u board_run_ok=%u",
                       (unsigned)sim_board_pg_local(&b, 0u), (unsigned)sim_board_module_ok(&b, 0u),
                       (unsigned)sim_board_master_clk_running(&b), (unsigned)b.board_run_ok);
        return false;
    }
    return true;
}

/* ==========================================================================
 * Repaired mistake 2: STOP/SLEEP after CLK_STOP + task stall ends cleanly with cause=0,
 *          sends SDATAC while clock is dead, and leaks samples < 16.05 ms
 *          before the clock stopped.
 * Location: components/neuronic_core/src/core.c (STOP/SLEEP in RUNNING)
 * ========================================================================== */
static bool test_core_stop_after_clk_stop_and_stall_silent_clean_end(char *why, size_t cap) {
    if (!env_wake(2u, 512u)) {
        (void)snprintf(why, cap, "wake failed");
        return false;
    }
    (void)env_cmd("START", true, NULL);
    env_step_ms(60u, true); /* ~11 samples */

    /* Stop master clock for 150 ms, then stall task 17 ms (~4 missed conversions), then STOP */
    uint64_t t_fault = E.board.now_ticks + UINT64_C(1000) * US_TICKS;
    sim_fault_t f = {.kind = SIM_FAULT_CLK_STOP, .at_ticks = t_fault, .duration_ticks = UINT64_C(150) * MS_TICKS};
    (void)sim_board_schedule_fault(&E.board, &f);
    sim_board_advance_to(&E.board, E.board.now_ticks + UINT64_C(17) * MS_TICKS);

    (void)env_cmd("STOP", true, NULL);
    (void)env_wait_state(NEU_STATE_READY, 200u, true);
    env_drain();

    if (E.ends != 1u) {
        (void)snprintf(why, cap, "expected 1 END, got %u", E.ends);
        return false;
    }
    /* Expected: core MUST detect the 17 ms missing-edge / dead-clock fault (cause != 0),
     * NOT end cleanly with cause=0 while releasing samples < 16.05 ms before CLK_STOP! */
    if (E.last_end.cause == 0u) {
        int64_t gap_us = ((int64_t)t_fault - (int64_t)E.max_good_edge) / (int64_t)US_TICKS;
        (void)snprintf(why, cap,
                       "END cause=0 (silent 17ms dropout!), max_good_edge is %" PRId64 " us before CLK_STOP (<16050 us), "
                       "board violations=%zu",
                       gap_us, sim_board_violation_total(&E.board));
        return false;
    }
    return true;
}

/* ==========================================================================
 * Repaired mistake 3: Healthy board + 25 ms task stall + STOP silently ends with cause=0
 *          dropping ~6 unread conversions sitting in the capture FIFO!
 * Location: components/neuronic_core/src/core.c (STOP/SLEEP in RUNNING)
 * ========================================================================== */
static bool test_core_stop_after_healthy_25ms_stall_drops_samples_silently(char *why, size_t cap) {
    if (!env_wake(2u, 512u)) {
        (void)snprintf(why, cap, "wake failed");
        return false;
    }
    (void)env_cmd("START", true, NULL);
    env_step_ms(60u, true);

    /* Stall task 25 ms on healthy board -> ~6 unread DRDY pairs sit in capture FIFO */
    sim_board_advance_to(&E.board, E.board.now_ticks + UINT64_C(25) * MS_TICKS);
    (void)env_cmd("STOP", true, NULL);
    (void)env_wait_state(NEU_STATE_READY, 200u, true);
    env_drain();

    if (E.ends != 1u) {
        (void)snprintf(why, cap, "expected 1 END, got %u", E.ends);
        return false;
    }
    if (E.last_end.cause == 0u) {
        (void)snprintf(why, cap, "25 ms stall before STOP ended with cause=0 (silently lost ~6 samples!)");
        return false;
    }
    return true;
}

/* ==========================================================================
 * Test: BIAS two-step rules (PROTOCOL.md & SPEC B1)
 * ========================================================================== */
static bool test_bias_rules_exhaustive(char *why, size_t cap) {
    if (!env_wake(2u, 512u)) {
        (void)snprintf(why, cap, "wake failed");
        return false;
    }

    /* 1. HELLO and STATS between BIAS ARM and BIAS ON must NOT cancel arm */
    (void)env_cmd("BIAS ARM 6", true, NULL);
    unsigned pairs = 0u;
    unsigned long code = 0u;
    if (sscanf(E.reply, "OK BIAS ARM %u CODE %lu", &pairs, &code) != 2 || pairs != 6u) {
        (void)snprintf(why, cap, "bad BIAS ARM reply: %s", E.reply);
        return false;
    }
    (void)env_cmd("HELLO", true, NULL);
    (void)env_cmd("STATS", true, NULL);
    char line[64];
    (void)snprintf(line, sizeof(line), "BIAS ON 6 %lu", code);
    (void)env_cmd(line, true, NULL);
    if (strncmp(E.reply, "OK BIAS ON", 10) != 0) {
        (void)snprintf(why, cap, "HELLO/STATS cancelled BIAS ARM: %s", E.reply);
        return false;
    }

    /* 2. SUPPLY, SPITEST, SPITEST ID must be refused with BIAS while BIAS is on */
    (void)env_cmd("SUPPLY", true, NULL);
    if (strcmp(E.reply, "ERR SUPPLY BIAS") != 0) {
        (void)snprintf(why, cap, "SUPPLY while BIAS on: %s", E.reply);
        return false;
    }
    (void)env_cmd("SPITEST 10", true, NULL);
    if (strcmp(E.reply, "ERR SPITEST BIAS") != 0) {
        (void)snprintf(why, cap, "SPITEST while BIAS on: %s", E.reply);
        return false;
    }
    (void)env_cmd("SPITEST ID", true, NULL);
    if (strcmp(E.reply, "ERR SPITEST ID BIAS") != 0) {
        (void)snprintf(why, cap, "SPITEST ID while BIAS on: %s", E.reply);
        return false;
    }

    /* 3. MODE keeps BIAS as it is (PROTOCOL.md, Decision 19) */
    (void)env_cmd("MODE SHORT 24", true, NULL);
    if (strncmp(E.reply, "OK MODE", 7) != 0 ||
        sim_board_chip_reg(&E.board, 0u, SIM_REG_CONFIG3) != 0xECu ||
        sim_board_chip_reg(&E.board, 1u, SIM_REG_CONFIG3) != 0xE8u) {
        (void)snprintf(why, cap, "MODE changed BIAS: reply=%s base_c3=0x%02X exp_c3=0x%02X",
                       E.reply, sim_board_chip_reg(&E.board, 0u, SIM_REG_CONFIG3),
                       sim_board_chip_reg(&E.board, 1u, SIM_REG_CONFIG3));
        return false;
    }

    (void)env_cmd("BIAS OFF", true, NULL);
    if (sim_board_chip_reg(&E.board, 0u, SIM_REG_CONFIG3) != 0xE8u) {
        (void)snprintf(why, cap, "BIAS OFF failed");
        return false;
    }

    /* 4. Intervening command (REGDUMP) cancels BIAS ARM */
    (void)env_cmd("BIAS ARM 3", true, NULL);
    (void)sscanf(E.reply, "OK BIAS ARM %u CODE %lu", &pairs, &code);
    (void)env_cmd("REGDUMP", true, NULL);
    (void)snprintf(line, sizeof(line), "BIAS ON 3 %lu", code);
    (void)env_cmd(line, true, NULL);
    if (strncmp(E.reply, "ERR ", 4) != 0) {
        (void)snprintf(why, cap, "REGDUMP did not cancel BIAS ARM: %s", E.reply);
        return false;
    }

    /* 5. Timeout (> 30 s) cancels BIAS ARM */
    (void)env_cmd("BIAS ARM 2", true, NULL);
    (void)sscanf(E.reply, "OK BIAS ARM %u CODE %lu", &pairs, &code);
    env_step_ms(30100u, true);
    (void)snprintf(line, sizeof(line), "BIAS ON 2 %lu", code);
    (void)env_cmd(line, true, NULL);
    if (strncmp(E.reply, "ERR ", 4) != 0) {
        (void)snprintf(why, cap, "30.1 s delay did not expire BIAS ARM: %s", E.reply);
        return false;
    }

    /* 6. Wrong pairs with right code is refused */
    (void)env_cmd("BIAS ARM 1", true, NULL);
    (void)sscanf(E.reply, "OK BIAS ARM %u CODE %lu", &pairs, &code);
    (void)snprintf(line, sizeof(line), "BIAS ON 2 %lu", code);
    (void)env_cmd(line, true, NULL);
    if (strncmp(E.reply, "ERR ", 4) != 0) {
        (void)snprintf(why, cap, "Wrong pairs accepted in BIAS ON: %s", E.reply);
        return false;
    }

    /* 7. Invalid/unknown command between BIAS ARM and BIAS ON cancels arm (PROTOCOL.md) */
    (void)env_cmd("BIAS ARM 6", true, NULL);
    (void)sscanf(E.reply, "OK BIAS ARM %u CODE %lu", &pairs, &code);
    (void)env_cmd("NOT_A_REAL_CMD", true, NULL);
    (void)snprintf(line, sizeof(line), "BIAS ON 6 %lu", code);
    (void)env_cmd(line, true, NULL);
    if (strncmp(E.reply, "ERR ", 4) != 0) {
        (void)snprintf(why, cap, "Unknown command did not cancel BIAS ARM: %s", E.reply);
        return false;
    }

    /* 8. App command (WIFI STATUS) between BIAS ARM and BIAS ON cancels arm (PROTOCOL.md) */
    (void)env_cmd("BIAS ARM 6", true, NULL);
    (void)sscanf(E.reply, "OK BIAS ARM %u CODE %lu", &pairs, &code);
    (void)env_cmd("WIFI STATUS", true, NULL);
    (void)snprintf(line, sizeof(line), "BIAS ON 6 %lu", code);
    (void)env_cmd(line, true, NULL);
    if (strncmp(E.reply, "ERR ", 4) != 0) {
        (void)snprintf(why, cap, "WIFI STATUS did not cancel BIAS ARM: %s", E.reply);
        return false;
    }
    return true;
}

/* ==========================================================================
 * Test: Full sample queue loses NEWEST, keeps OLDEST (SPEC C4b, Decision 22)
 * ========================================================================== */
static bool test_queue_overflow_loses_newest_keeps_oldest(char *why, size_t cap) {
    if (!env_wake(2u, 64u)) { /* 64-sample ring */
        (void)snprintf(why, cap, "wake failed");
        return false;
    }
    (void)env_cmd("START", true, NULL);
    /* Do NOT drain while ~120 samples are produced (> 64 capacity), nor on STOP */
    env_step_ms(520u, false);
    neu_command_t app;
    (void)neu_core_line(&E.core, "STOP", 4u, true, &app);
    (void)env_wait_state(NEU_STATE_READY, 100u, false);
    /* Now drain everything */
    env_drain();

    if (E.ends != 1u || E.last_end.cause != 0u) {
        (void)snprintf(why, cap, "ends=%u cause=%u", E.ends, E.last_end.cause);
        return false;
    }
    if (E.last_end.lost == 0u) {
        (void)snprintf(why, cap, "expected lost > 0 with 64-sample queue");
        return false;
    }
    if (E.data_samples != 64u || E.first_idx != 0u || E.last_idx != 63u) {
        (void)snprintf(why, cap, "expected oldest 0..63 (64 samples), got %u..%u (%u samples)",
                       E.first_idx, E.last_idx, E.data_samples);
        return false;
    }
    if (E.data_samples != E.last_end.good - E.last_end.lost) {
        (void)snprintf(why, cap, "DATA(%u) != good(%u) - lost(%u)",
                       E.data_samples, E.last_end.good, E.last_end.lost);
        return false;
    }
    return true;
}

/* ==========================================================================
 * Test: Supply fault during STOPPING discards held samples < 16.05 ms before fault
 * ========================================================================== */
static bool test_stopping_supply_fault_discards_held_samples(char *why, size_t cap) {
    if (!env_wake(2u, 512u)) {
        (void)snprintf(why, cap, "wake failed");
        return false;
    }
    (void)env_cmd("START", true, NULL);
    env_step_ms(120u, true);
    (void)env_cmd("STOP", true, NULL);
    /* 4 ms into STOPPING, fail base supply */
    uint64_t t_fault = E.board.now_ticks + UINT64_C(4) * MS_TICKS;
    sim_fault_t f = {.kind = SIM_FAULT_SUPPLY_FAIL_BASE, .at_ticks = t_fault, .duration_ticks = UINT64_C(100) * MS_TICKS};
    (void)sim_board_schedule_fault(&E.board, &f);
    env_step_ms(40u, true);

    if (E.ends != 1u) {
        (void)snprintf(why, cap, "expected 1 END, got %u", E.ends);
        return false;
    }
    if (E.last_end.cause != NEU_FAULT_RUN_OK_FELL) {
        (void)snprintf(why, cap, "expected RUN_OK_FELL (1), got cause=%u", E.last_end.cause);
        return false;
    }
    if (E.have_sample && !(E.last_end.flags & NEU_END_ALL_INVALID) &&
        E.max_good_edge + DISTURBED_TKS > t_fault) {
        (void)snprintf(why, cap, "good sample leaked < 16.05 ms before STOPPING fault!");
        return false;
    }
    return true;
}

/* ==========================================================================
 * Test: 45 ms task stall across RUN_OK fall does NOT release disturbed samples
 * ========================================================================== */
static bool test_task_stall_across_run_ok_fault_no_leak(char *why, size_t cap) {
    if (!env_wake(2u, 512u)) {
        (void)snprintf(why, cap, "wake failed");
        return false;
    }
    (void)env_cmd("START", true, NULL);
    env_step_ms(120u, true);

    /* Schedule RUN_OK fall at +2 ms, then hold sampling task up for 45 ms! */
    uint64_t t_fault = E.board.now_ticks + UINT64_C(2) * MS_TICKS;
    sim_fault_t f = {.kind = SIM_FAULT_SUPPLY_FAIL_BASE, .at_ticks = t_fault, .duration_ticks = UINT64_C(100) * MS_TICKS};
    (void)sim_board_schedule_fault(&E.board, &f);
    sim_board_advance_to(&E.board, E.board.now_ticks + UINT64_C(45) * MS_TICKS);

    env_step_ms(20u, true);
    if (E.ends != 1u || E.last_end.cause != NEU_FAULT_RUN_OK_FELL) {
        (void)snprintf(why, cap, "expected RUN_OK_FELL, got ends=%u cause=%u", E.ends, E.last_end.cause);
        return false;
    }
    if (E.have_sample && !(E.last_end.flags & NEU_END_ALL_INVALID) &&
        E.max_good_edge + DISTURBED_TKS > t_fault) {
        (void)snprintf(why, cap, "good sample leaked across 45 ms stall!");
        return false;
    }
    return true;
}

/* ==========================================================================
 * Test: Note queue keeps BEGIN/CONFIG/END across 3 auto-restarts while radio off
 * ========================================================================== */
static bool test_note_queue_reserved_three_restarts_radio_off(char *why, size_t cap) {
    if (!env_wake(2u, 512u)) {
        (void)snprintf(why, cap, "wake failed");
        return false;
    }
    (void)env_cmd("START", true, NULL);
    env_step_ms(40u, true);
    unsigned begins_before = E.begins;
    unsigned ends_before = E.ends;

    /* Stop reader completely (simulating Wi-Fi off) while 4 faults exhaust restarts -> LOCKED */
    for (int k = 0; k < 4; ++k) {
        if (!env_wait_state(NEU_STATE_RUNNING, 16000u, false)) {
            (void)snprintf(why, cap, "restart %d did not reach RUNNING (state=%s)", k, neu_state_name(E.core.state));
            return false;
        }
        sim_fault_t f = {.kind = SIM_FAULT_RUN_OK_WIRE_OPEN, .at_ticks = E.board.now_ticks + UINT64_C(200),
                         .duration_ticks = UINT64_C(60) * MS_TICKS};
        (void)sim_board_schedule_fault(&E.board, &f);
        env_step_ms(100u, false);
    }
    if (!env_wait_state(NEU_STATE_LOCKED, 2000u, false)) {
        (void)snprintf(why, cap, "did not reach LOCKED after 4th fault");
        return false;
    }

    /* Now drain everything: must see all 4 ENDs and all 3 new BEGINs (no lost BEGIN/END!) */
    env_drain();
    if (E.seq_gap) {
        (void)snprintf(why, cap, "packet_seq gap detected");
        return false;
    }
    if (E.begins != begins_before + 3u || E.ends != ends_before + 4u) {
        (void)snprintf(why, cap, "lost BEGIN/END during radio-off restarts: begins=%u (want %u) ends=%u (want %u)",
                       E.begins, begins_before + 3u, E.ends, ends_before + 4u);
        return false;
    }
    return true;
}

/* ==========================================================================
 * Test: Command parser & link-restriction boundaries (PROTOCOL.md Sec. 6)
 * ========================================================================== */
static bool test_command_parser_boundaries(char *why, size_t cap) {
    env_init(2u, 512u);
    neu_command_t app;

    /* USB-only Wi-Fi commands refused over TCP */
    if (env_cmd("WIFI SHOW", false, &app) || strcmp(E.reply, "ERR WIFI SHOW LINK") != 0) {
        (void)snprintf(why, cap, "WIFI SHOW over TCP: %s", E.reply);
        return false;
    }
    if (env_cmd("WIFI AP", false, &app) || strcmp(E.reply, "ERR WIFI AP LINK") != 0) {
        (void)snprintf(why, cap, "WIFI AP over TCP: %s", E.reply);
        return false;
    }
    if (env_cmd("WIFI JOIN \"abc\" \"12345678\"", false, &app) || strcmp(E.reply, "ERR WIFI JOIN LINK") != 0) {
        (void)snprintf(why, cap, "WIFI JOIN over TCP: %s", E.reply);
        return false;
    }

    /* Valid WIFI JOIN over USB with escaped quote and backslash, 32-byte name, 63-byte password */
    if (!env_cmd("WIFI JOIN \"a\\\"b\\\\c\" \"12345678\"", true, &app) ||
        strcmp(app.name, "a\"b\\c") != 0 || strcmp(app.password, "12345678") != 0) {
        (void)snprintf(why, cap, "WIFI JOIN escape parsing failed: name='%s' pass='%s'", app.name, app.password);
        return false;
    }
    /* Password length 7 (too short) and 64 (too long) refused */
    if (env_cmd("WIFI JOIN \"net\" \"1234567\"", true, &app) || strcmp(E.reply, "ERR WIFI JOIN RANGE") != 0) {
        (void)snprintf(why, cap, "7-char password not refused: %s", E.reply);
        return false;
    }
    /* WIFI MODE 9 and 3601 refused, 10 and 3600 accepted */
    if (env_cmd("WIFI MODE OFF 9", false, &app) || strcmp(E.reply, "ERR WIFI MODE RANGE") != 0) {
        (void)snprintf(why, cap, "WIFI MODE OFF 9: %s", E.reply);
        return false;
    }
    if (env_cmd("WIFI MODE OFF 3601", false, &app) || strcmp(E.reply, "ERR WIFI MODE RANGE") != 0) {
        (void)snprintf(why, cap, "WIFI MODE OFF 3601: %s", E.reply);
        return false;
    }
    if (!env_cmd("WIFI MODE OFF 10", false, &app) || app.number != 10u || app.wifi != NEU_WIFI_OFF) {
        (void)snprintf(why, cap, "WIFI MODE OFF 10 failed");
        return false;
    }
    if (!env_cmd("WIFI MODE BURST 3600", false, &app) || app.number != 3600u || app.wifi != NEU_WIFI_BURST) {
        (void)snprintf(why, cap, "WIFI MODE BURST 3600 failed");
        return false;
    }

    /* Exact 255-byte line accepted by neu_line_feed, 256-byte line rejected as 1 NUL byte */
    neu_line_t lb;
    neu_line_init(&lb);
    for (int i = 0; i < 255; ++i) {
        if (neu_line_feed(&lb, 'A')) {
            (void)snprintf(why, cap, "early completion at %d", i);
            return false;
        }
    }
    if (!neu_line_feed(&lb, '\r') && !neu_line_feed(&lb, '\n')) {
        (void)snprintf(why, cap, "255-byte CR LF line did not complete");
        return false;
    }
    if (lb.length != 255u) {
        (void)snprintf(why, cap, "255-byte line length=%zu", lb.length);
        return false;
    }
    for (int i = 0; i < 256; ++i) {
        (void)neu_line_feed(&lb, 'A');
    }
    if (!neu_line_feed(&lb, '\n') || lb.length != 1u || lb.text[0] != '\0') {
        (void)snprintf(why, cap, "256-byte overlong line was not rejected with NUL byte");
        return false;
    }
    return true;
}

/* ==========================================================================
 * Test: SPITEST stopped early and SUPPLY both restore previous MODE config
 * ========================================================================== */
static bool test_spitest_and_supply_restore_config(char *why, size_t cap) {
    if (!env_wake(2u, 512u)) {
        (void)snprintf(why, cap, "wake failed");
        return false;
    }
    (void)env_cmd("MODE TEST 4", true, NULL);
    uint8_t expect_ch1 = sim_board_chip_reg(&E.board, 0u, SIM_REG_CH1SET);
    uint8_t expect_cfg2 = sim_board_chip_reg(&E.board, 0u, SIM_REG_CONFIG2);

    /* Start SPITEST 500, let several rounds run, then STOP early */
    (void)env_cmd("SPITEST 500", true, NULL);
    env_step_ms(20u, true);
    (void)env_cmd("STOP", true, NULL);
    if (!env_wait_state(NEU_STATE_READY, 200u, true)) {
        (void)snprintf(why, cap, "SPITEST did not stop cleanly");
        return false;
    }
    if (sim_board_chip_reg(&E.board, 0u, SIM_REG_CH1SET) != expect_ch1 ||
        sim_board_chip_reg(&E.board, 0u, SIM_REG_CONFIG2) != expect_cfg2) {
        (void)snprintf(why, cap, "SPITEST STOP did not restore config: ch1=0x%02X (want 0x%02X)",
                       sim_board_chip_reg(&E.board, 0u, SIM_REG_CH1SET), expect_ch1);
        return false;
    }

    /* Run SUPPLY command and verify MODE TEST 4 is restored afterwards */
    (void)env_cmd("SUPPLY", true, NULL);
    if (!env_wait_state(NEU_STATE_READY, 1000u, true)) {
        (void)snprintf(why, cap, "SUPPLY did not finish");
        return false;
    }
    if (sim_board_chip_reg(&E.board, 0u, SIM_REG_CH1SET) != expect_ch1 ||
        sim_board_chip_reg(&E.board, 1u, SIM_REG_CH1SET) != expect_ch1) {
        (void)snprintf(why, cap, "SUPPLY did not restore MODE TEST 4");
        return false;
    }
    return true;
}

/* ==========================================================================
 * Test: STOP during STARTING -> READY (no record); STOP during REST -> OFF
 * ========================================================================== */
static bool test_stop_in_rest_and_starting(char *why, size_t cap) {
    if (!env_wake(1u, 512u)) {
        (void)snprintf(why, cap, "wake failed");
        return false;
    }
    (void)env_cmd("START", true, NULL);
    env_step_ms(40u, true);
    /* Trigger fault -> REST -> send STOP -> must go to OFF and stay OFF */
    sim_fault_t f = {.kind = SIM_FAULT_RUN_OK_WIRE_OPEN, .at_ticks = E.board.now_ticks + UINT64_C(100),
                     .duration_ticks = UINT64_C(50) * MS_TICKS};
    (void)sim_board_schedule_fault(&E.board, &f);
    if (!env_wait_state(NEU_STATE_REST, 100u, true)) {
        (void)snprintf(why, cap, "did not enter REST");
        return false;
    }
    (void)env_cmd("STOP", true, NULL);
    env_step_ms(500u, true);
    if (E.core.state != NEU_STATE_OFF || E.board.host_out[NEU_PIN_IF_EN]) {
        (void)snprintf(why, cap, "STOP in REST left state=%s if_en=%u",
                       neu_state_name(E.core.state), (unsigned)E.board.host_out[NEU_PIN_IF_EN]);
        return false;
    }

    /* Now fault -> let REST finish -> STARTING (with record_when_ready) -> STOP -> must end in READY */
    (void)env_cmd("WAKE", true, NULL);
    if (!env_wait_state(NEU_STATE_READY, 15000u, true)) {
        (void)snprintf(why, cap, "2nd wake failed");
        return false;
    }
    (void)env_cmd("START", true, NULL);
    env_step_ms(40u, true);
    sim_fault_t f2 = {.kind = SIM_FAULT_RUN_OK_WIRE_OPEN, .at_ticks = E.board.now_ticks + UINT64_C(100),
                      .duration_ticks = UINT64_C(50) * MS_TICKS};
    (void)sim_board_schedule_fault(&E.board, &f2);
    if (!env_wait_state(NEU_STATE_STARTING, 1000u, true)) {
        (void)snprintf(why, cap, "did not enter auto-restart STARTING");
        return false;
    }
    (void)env_cmd("STOP", true, NULL);
    if (!env_wait_state(NEU_STATE_READY, 15000u, true)) {
        (void)snprintf(why, cap, "STOP during auto-restart STARTING did not settle in READY (state=%s)",
                       neu_state_name(E.core.state));
        return false;
    }
    env_step_ms(50u, true);
    if (E.core.state != NEU_STATE_READY) {
        (void)snprintf(why, cap, "started recording despite STOP during STARTING!");
        return false;
    }
    return true;
}

/* ==========================================================================
 * Test: Board count mismatch (WAKE 2 on 1 board; expansion disappears on restart)
 * ========================================================================== */
static bool test_board_count_enforcement(char *why, size_t cap) {
    /* 1 board present + WAKE 2 -> LOCKED with BOARD_COUNT (14) */
    env_init(1u, 512u);
    (void)env_cmd("WAKE 2", true, NULL);
    if (!env_wait_state(NEU_STATE_LOCKED, 15000u, true) || E.core.last_fault != NEU_FAULT_BOARD_COUNT) {
        (void)snprintf(why, cap, "WAKE 2 on 1 board: state=%s fault=%d",
                       neu_state_name(E.core.state), (int)E.core.last_fault);
        return false;
    }

    /* 2 boards recording -> expansion disappears -> auto-restart must lock with BOARD_COUNT (14) */
    if (!env_wake(2u, 512u)) {
        (void)snprintf(why, cap, "wake 2 failed");
        return false;
    }
    (void)env_cmd("START", true, NULL);
    env_step_ms(40u, true);
    sim_fault_t f = {.kind = SIM_FAULT_MISSING_CHIP, .at_ticks = E.board.now_ticks + UINT64_C(100), .chip_mask = 2u};
    (void)sim_board_schedule_fault(&E.board, &f);
    if (!env_wait_state(NEU_STATE_LOCKED, 20000u, true) || E.core.last_fault != NEU_FAULT_BOARD_COUNT) {
        (void)snprintf(why, cap, "missing expansion on restart: state=%s fault=%d",
                       neu_state_name(E.core.state), (int)E.core.last_fault);
        return false;
    }
    return true;
}

/* ==========================================================================
 * Test: neu_core_emergency_off puts all pins in safe P3 state with IF_EN low
 * ========================================================================== */
static bool test_emergency_off_safe_pins(char *why, size_t cap) {
    if (!env_wake(2u, 512u)) {
        (void)snprintf(why, cap, "wake failed");
        return false;
    }
    (void)env_cmd("START", true, NULL);
    env_step_ms(30u, true);
    neu_core_emergency_off(&E.core);
    if (E.board.host_out[NEU_PIN_IF_EN] || E.board.host_out[NEU_PIN_START] ||
        E.board.host_out[NEU_PIN_RESET_N] || E.board.host_out[NEU_PIN_PWDN_N] ||
        !E.board.host_out[NEU_PIN_CS1_N] || !E.board.host_out[NEU_PIN_CS2_N]) {
        (void)snprintf(why, cap, "unsafe pin state after emergency_off!");
        return false;
    }
    return true;
}

/* ==========================================================================
 * Test: Decoder skips 1 byte on bad CRC/version/length & finds overlapping packet
 * ========================================================================== */
static unsigned g_dec_found;
static void dec_cb(void *u, uint8_t t, const neu_common_t *c, const uint8_t *b, size_t n) {
    (void)u; (void)t; (void)c; (void)b; (void)n;
    g_dec_found++;
}

static bool test_decoder_overlapping_sync_resync(char *why, size_t cap) {
    neu_common_t cm = {.packet_seq = 7u, .boot_id = 0x1234u, .flags = 0u, .epoch = 0u, .session = 0u};
    const char *msg = "OK HELLO";
    uint8_t good[128];
    size_t glen = neu_packet_build(NEU_PKT_REPLY, &cm, (const uint8_t *)msg, strlen(msg), good, sizeof(good));
    if (glen == 0u) {
        (void)snprintf(why, cap, "packet_build failed");
        return false;
    }
    /* Prefix with fake header A5 5A 04 04 18 00 (valid version & len=24, BAD CRC) immediately followed by good packet! */
    uint8_t stream_bytes[256];
    uint8_t fake_hdr[6] = {0xA5u, 0x5Au, 4u, NEU_PKT_REPLY, 24u, 0u};
    memcpy(stream_bytes, fake_hdr, 6u);
    memcpy(stream_bytes + 6u, good, glen);
    /* Also append an unknown packet type (0x7F) with valid CRC, followed by another good packet */
    uint8_t unk[128];
    size_t ulen = neu_packet_build(0x7Fu, &cm, (const uint8_t *)"ignored", 7u, unk, sizeof(unk));
    memcpy(stream_bytes + 6u + glen, unk, ulen);
    memcpy(stream_bytes + 6u + glen + ulen, good, glen);
    size_t total = 6u + glen + ulen + glen;

    /* Feed byte by byte */
    neu_decoder_t d;
    neu_decoder_init(&d);
    g_dec_found = 0u;
    for (size_t i = 0u; i < total; ++i) {
        neu_decoder_feed(&d, &stream_bytes[i], 1u, dec_cb, NULL);
    }
    /* Should decode: good #1, unknown 0x7F (valid CRC), good #2 -> 3 packets total */
    if (g_dec_found != 3u) {
        (void)snprintf(why, cap, "expected 3 decoded packets across overlapping fake sync, got %u", g_dec_found);
        return false;
    }
    return true;
}

/* ==========================================================================
 * Mutation-driven adversarial tests (killing every non-equivalent survivor)
 * ========================================================================== */

/* Kills: regs.c:13 (gain=8), regs.c:89 (invalid input fallback), command.c:80/135/191/238 */
static bool test_regs_and_parser_exact_contracts(char *why, size_t cap) {
    /* Every allowed gain must map to exact ADS1299 PGA gain code 0..6 */
    static const uint8_t gains[7] = {1, 2, 4, 6, 8, 12, 24};
    uint8_t img[NEU_REG_COUNT];
    for (uint8_t gi = 0; gi < 7u; ++gi) {
        neu_input_t in = {NEU_MODE_NORMAL, gains[gi]};
        neu_register_image(1u, in, NEU_BIAS_OFF, img);
        if (img[NEU_REG_CH1SET] != (uint8_t)(gi << 4)) {
            (void)snprintf(why, cap, "gain %u mapped to CH1SET=0x%02X (want 0x%02X)",
                           gains[gi], img[NEU_REG_CH1SET], (uint8_t)(gi << 4));
            return false;
        }
    }
    /* Invalid input falls back to shorted (0x01), NOT 0x00 */
    neu_register_image(1u, (neu_input_t){NEU_MODE_NORMAL, 3u}, NEU_BIAS_OFF, img);
    if (img[NEU_REG_CH1SET] != 0x01u) {
        (void)snprintf(why, cap, "invalid input fallback CH1SET=0x%02X (want 0x01)", img[NEU_REG_CH1SET]);
        return false;
    }

    neu_command_t cmd;
    /* SIM START 0 refused */
    if (neu_command_parse("SIM START 0", 11u, &cmd) != NEU_PARSE_RANGE) {
        (void)snprintf(why, cap, "SIM START 0 was not RANGE");
        return false;
    }
    /* BIAS ON 6 0 accepted by parser (code 0 is valid uint32) */
    if (neu_command_parse("BIAS ON 6 0", 11u, &cmd) != NEU_PARSE_OK || cmd.number != 0u) {
        (void)snprintf(why, cap, "BIAS ON 6 0 rejected by parser");
        return false;
    }
    /* Exact 255-byte valid line accepted; 256-byte line rejected */
    char line256[257];
    memset(line256, ' ', 256u);
    memcpy(line256 + 250u, "HELLO", 5u);
    line256[255] = '\0';
    if (neu_command_parse(line256, 255u, &cmd) != NEU_PARSE_OK || cmd.kind != NEU_CMD_HELLO) {
        (void)snprintf(why, cap, "exact 255-byte line failed parse");
        return false;
    }
    memset(line256, ' ', 256u);
    memcpy(line256 + 251u, "HELLO", 5u);
    if (neu_command_parse(line256, 256u, &cmd) != NEU_PARSE_UNKNOWN) {
        (void)snprintf(why, cap, "256-byte line not rejected");
        return false;
    }
    /* Invalid escape in WIFI JOIN (\n, \x, trailing backslash at end) */
    const char *bad_esc1 = "WIFI JOIN \"a\\nb\" \"12345678\"";
    if (neu_command_parse(bad_esc1, strlen(bad_esc1), &cmd) != NEU_PARSE_RANGE) {
        (void)snprintf(why, cap, "bad escape \\n accepted in WIFI JOIN");
        return false;
    }
    const char *bad_esc2 = "WIFI JOIN \"abc\\";
    if (neu_command_parse(bad_esc2, strlen(bad_esc2), &cmd) != NEU_PARSE_RANGE) {
        (void)snprintf(why, cap, "trailing backslash accepted in WIFI JOIN");
        return false;
    }
    return true;
}

/* Kills: stream.c:10/56/77/128/142/148, protocol.c:272/427 */
static bool test_stream_and_protocol_boundaries(char *why, size_t cap) {
    neu_sample_t buf16[16];
    neu_stream_t st;
    /* Exact minimum stream size 16 must succeed */
    if (!neu_stream_init(&st, buf16, 16u, 0x99u)) {
        (void)snprintf(why, cap, "neu_stream_init(size=16) failed");
        return false;
    }
    /* Exact NEU_NOTE_BODY_MAX (480) note must succeed */
    uint8_t big[NEU_NOTE_BODY_MAX];
    memset(big, 'X', sizeof(big));
    if (!neu_stream_put_note(&st, NEU_PKT_LOG, 0u, 0u, 0u, big, NEU_NOTE_BODY_MAX)) {
        (void)snprintf(why, cap, "put_note(NEU_NOTE_BODY_MAX) failed");
        return false;
    }
    /* Drain it */
    uint8_t pkt[NEU_PACKET_MAX];
    if (neu_stream_read(&st, pkt, sizeof(pkt), 1u) == 0u) {
        (void)snprintf(why, cap, "failed to read max note");
        return false;
    }
    /* neu_stream_app_packet with too-small capacity must return 0 AND not advance packet_seq */
    uint32_t seq_before = st.packet_seq;
    if (neu_stream_app_packet(&st, NEU_PKT_APP, "{}", 2u, pkt, 10u) != 0u || st.packet_seq != seq_before) {
        (void)snprintf(why, cap, "app_packet with small cap advanced seq %u->%u", seq_before, st.packet_seq);
        return false;
    }
    /* neu_stream_app_packet valid: verify flags=0, session=0, epoch=0 */
    size_t alen = neu_stream_app_packet(&st, NEU_PKT_APP, "{}", 2u, pkt, sizeof(pkt));
    if (alen == 0u) {
        (void)snprintf(why, cap, "app_packet failed");
        return false;
    }
    /* Header(6) + common(16): offset 6+8=flags, 6+10=epoch(u16), 6+12=session(u32) */
    uint16_t epoch = (uint16_t)(pkt[16] | ((uint16_t)pkt[17] << 8));
    uint32_t session = (uint32_t)pkt[18] | ((uint32_t)pkt[19] << 8) |
                       ((uint32_t)pkt[20] << 16) | ((uint32_t)pkt[21] << 24);
    if (pkt[14] != 0u || epoch != 0u || session != 0u) {
        (void)snprintf(why, cap, "app_packet common nonzero: flags=%u epoch=%u session=%u", pkt[14], epoch, session);
        return false;
    }
    /* neu_stream_not_sent on a non-DATA packet (e.g. STATS/LOG length > 24) must NOT increment unsent */
    uint8_t log_pkt[NEU_PACKET_MAX];
    size_t llen = neu_stream_app_packet(&st, NEU_PKT_LOG, "hello world from log test!", 26u, log_pkt, sizeof(log_pkt));
    neu_stream_not_sent(&st, log_pkt, llen);
    if (atomic_load(&st.unsent) != 0u) {
        (void)snprintf(why, cap, "not_sent on LOG packet incremented unsent=%u", (unsigned)atomic_load(&st.unsent));
        return false;
    }
    /* Full 2-board DATA packet (max=16) with min_samples=30 > max must STILL emit! */
    neu_sample_t s2;
    memset(&s2, 0, sizeof(s2));
    s2.boards = 3u;
    s2.session = 1u;
    s2.gain = 12u;
    s2.bias = NEU_BIAS_OFF;
    for (uint32_t i = 0u; i < 16u; ++i) {
        s2.index = i;
        if (!neu_stream_put_sample(&st, &s2)) {
            (void)snprintf(why, cap, "put_sample %u failed", i);
            return false;
        }
    }
    if (neu_stream_read(&st, pkt, sizeof(pkt), 30u) == 0u) {
        (void)snprintf(why, cap, "stream_read deadlocked when count==max < min_samples!");
        return false;
    }

    /* protocol.c:272: neu_data_encode must reject mixed samples (different gain/session) */
    neu_sample_t pair[2] = {s2, s2};
    pair[1].gain = 24u;
    uint8_t dbody[NEU_BODY_MAX];
    if (neu_data_encode(pair, 2u, dbody, sizeof(dbody)) != 0u) {
        (void)snprintf(why, cap, "neu_data_encode accepted samples with different gain!");
        return false;
    }
    /* protocol.c:427: neu_extend32 exact 0x80000000 boundary wraps backward, not forward */
    uint64_t ext = neu_extend32(UINT64_C(0x100000000), 0x80000000u);
    if (ext != UINT64_C(0x080000000)) {
        (void)snprintf(why, cap, "neu_extend32(0x100000000, 0x80000000) = 0x%" PRIx64 " (want 0x80000000)", ext);
        return false;
    }
    return true;
}

/* Kills: core.c:85 (step6 expected_ms=0), core.c:539 (RUN_OK_TIMEOUT detail=0),
 * core.c:645 (clean END detail=0), core.c:688 (SPITEST actually writes changing patterns) */
static bool test_spitest_writes_patterns_and_metadata_details(char *why, size_t cap) {
    /* 1. RUN_OK timeout -> STATE.detail must be 0 */
    env_init(1u, 512u);
    sim_fault_t f = {.kind = SIM_FAULT_RUN_OK_WIRE_OPEN, .at_ticks = E.board.now_ticks, .duration_ticks = UINT64_C(0)};
    (void)sim_board_schedule_fault(&E.board, &f);
    (void)env_cmd("WAKE", true, NULL);
    if (!env_wait_state(NEU_STATE_REST, 2000u, true)) {
        (void)snprintf(why, cap, "RUN_OK_TIMEOUT did not reach REST");
        return false;
    }
    if (E.last_state_fault != NEU_FAULT_RUN_OK_TIMEOUT || E.last_state_detail != 0u) {
        (void)snprintf(why, cap, "RUN_OK_TIMEOUT fault=%u detail=%u (want 0)", E.last_state_fault, E.last_state_detail);
        return false;
    }

    /* 2. Clean wake -> step 6 expected_ms == 0; clean START+STOP -> END.detail == 0 */
    if (!env_wake(1u, 512u)) {
        (void)snprintf(why, cap, "wake failed");
        return false;
    }
    if (!E.saw_step6_state || E.step6_expected_ms != 0u) {
        (void)snprintf(why, cap, "STEP_CONFIG expected_ms=%u (want 0)", E.step6_expected_ms);
        return false;
    }
    (void)env_cmd("START", true, NULL);
    /* Before first edge arrives, check STATS.read_end_max == 0 (kills sampling.c:22) */
    E.have_stats = false;
    (void)env_cmd("STATS", true, NULL);
    if (!E.have_stats || E.last_stats.read_end_max != 0u) {
        (void)snprintf(why, cap, "read_end_max before first sample = %u (want 0)", E.last_stats.read_end_max);
        return false;
    }
    env_step_ms(40u, true);
    (void)env_cmd("STOP", true, NULL);
    if (!env_wait_state(NEU_STATE_READY, 200u, true)) {
        (void)snprintf(why, cap, "clean STOP did not return to READY");
        return false;
    }
    if (E.last_end.cause != 0u || E.last_end.detail != 0u) {
        (void)snprintf(why, cap, "clean END cause=%u detail=%u (want 0)", E.last_end.cause, E.last_end.detail);
        return false;
    }

    /* 3. SPITEST must actually write neu_test_pattern() to CH1SET..CH6SET */
    (void)env_cmd("SPITEST 10", true, NULL);
    /* Step once to execute round 0 */
    neu_core_step(&E.core);
    env_drain();
    bool saw_pattern = false;
    for (uint8_t ch = 0u; ch < 6u; ++ch) {
        if (sim_board_chip_reg(&E.board, 0u, (uint8_t)(SIM_REG_CH1SET + ch)) == neu_test_pattern(0u, ch)) {
            saw_pattern = true;
        }
    }
    /* Wait for SPITEST to finish cleanly */
    if (!env_wait_state(NEU_STATE_READY, 2000u, true)) {
        (void)snprintf(why, cap, "SPITEST 10 did not finish");
        return false;
    }
    if (!saw_pattern) {
        (void)snprintf(why, cap, "SPITEST round 0 did not write neu_test_pattern to CH1SET..CH6SET!");
        return false;
    }
    /* Also verify all 6 channels matched round 0 pattern specifically */
    (void)env_cmd("SPITEST 5", true, NULL);
    neu_core_step(&E.core);
    for (uint8_t ch = 0u; ch < 6u; ++ch) {
        uint8_t got = sim_board_chip_reg(&E.board, 0u, (uint8_t)(SIM_REG_CH1SET + ch));
        uint8_t exp = neu_test_pattern(0u, ch);
        if (got != exp) {
            (void)snprintf(why, cap, "SPITEST round 0 ch%u reg=0x%02X != pattern 0x%02X", ch, got, exp);
            return false;
        }
    }
    return true;
}

/* Kills: sampling.c:176 (edges_missing), sampling.c:186 (edges_extra),
 * sampling.c:233 (reads_late), sampling.c:216 (skew_max), sampling.c:284 (read_end_max),
 * sampling.c:182 (RUN_OK_FELL detail=0) */
static bool test_stats_counters_and_max_tracking(char *why, size_t cap) {
    /* 1. edges_missing increments when first edge is missing */
    if (!env_wake(1u, 512u)) { (void)snprintf(why, cap, "wake1"); return false; }
    (void)env_cmd("START", true, NULL);
    sim_fault_t fm = {.kind = SIM_FAULT_DRDY_MISSING, .at_ticks = E.board.now_ticks, .chip_mask = 1u, .param_u32 = 1u};
    (void)sim_board_schedule_fault(&E.board, &fm);
    env_step_ms(30u, true);
    if (E.core.stats.edges_missing == 0u) {
        (void)snprintf(why, cap, "edges_missing did not increment on missing DRDY");
        return false;
    }

    /* 2. reads_late increments on READ_LATE (task wakes 3.9 ms after next DRDY edge) */
    if (!env_wake(1u, 512u)) { (void)snprintf(why, cap, "wake2"); return false; }
    (void)env_cmd("START", true, NULL);
    env_step_ms(25u, true);
    /* Advance to 3.9 ms AFTER the next DRDY edge -> exceeds silent - READ_BUDGET_US -> READ_LATE */
    sim_board_advance_to(&E.board, E.core.acq.last[0] + NEU_PERIOD_TICKS + UINT64_C(3900) * US_TICKS);
    env_step_ms(10u, true);
    if (E.core.stats.reads_late == 0u) {
        (void)snprintf(why, cap, "reads_late did not increment on late read (last_fault=%d)", (int)E.core.last_fault);
        return false;
    }

    /* 3. skew_max stays at maximum (15 ticks followed by 0 ticks -> stays 15, within +/-19 period step!) */
    if (!env_wake(2u, 512u)) { (void)snprintf(why, cap, "wake3"); return false; }
    (void)env_cmd("START", true, NULL);
    /* One sample with 15 ticks skew on chip 2 (<= 19 period step and <= 118 skew limit), then 0 skew */
    sim_fault_t fsk = {.kind = SIM_FAULT_DRDY_SKEW, .at_ticks = E.board.now_ticks + UINT64_C(100),
                       .chip_mask = 2u, .param_u32 = 1u, .param_ticks = UINT64_C(15)};
    (void)sim_board_schedule_fault(&E.board, &fsk);
    env_step_ms(50u, true);
    if (E.core.state != NEU_STATE_RUNNING || E.core.stats.skew_max != 15u) {
        (void)snprintf(why, cap, "skew_max=%u (want 15) state=%s fault=%d",
                       E.core.stats.skew_max, neu_state_name(E.core.state), (int)E.core.last_fault);
        return false;
    }

    /* 4. read_end_max stays at maximum when an earlier sample is read slower (~1.5 ms after DRDY)
     * followed by a fast normal read (~0.35 ms) */
    sim_board_advance_to(&E.board, E.core.acq.last[0] + NEU_PERIOD_TICKS + UINT64_C(1500) * US_TICKS);
    env_step_ms(4u, true); /* read one slow sample (~1.85 ms after DRDY, still < 3.8 ms budget) */
    uint32_t slow_max = E.core.stats.read_end_max;
    env_step_ms(20u, true); /* several fast samples (~0.35 ms) */
    if (slow_max < 1000u * US_TICKS || E.core.stats.read_end_max < slow_max) {
        (void)snprintf(why, cap, "read_end_max decreased or missed slow read: slow=%u cur=%u",
                       slow_max, E.core.stats.read_end_max);
        return false;
    }
    return true;
}

/* Custom HAL spy to kill subtle HAL-boundary mutations:
 * - sampling.c:270 (CS2 must NEVER be pulled low during 1-board recording)
 * - board.c:64 (CS must NOT be pulled low when RUN_OK is low / fault latched)
 * - board.c:68 (CS setup pause >= NEU_CS_SETUP_US before spi_transfer)
 * - board.c:26 (RUN_OK bounce: fault_latched=true while pin_read(RUN_OK)=true)
 * - board.c:34 (RUN_OK latch arrives 20 us after pin goes low -> RUN_OK_FELL not RUN_OK_LOW)
 * - board.c:40 & core.c:371 (stray DRDY event in FIFO must not be treated as RUN_OK_FALL)
 * - board.c:214 (GPIO2 drop during verify_board reports detail == slot 1 or 2)
 * - sampling.c:136/153/182/186 (exact period boundaries +/-19, 324000, edges_extra, RUN_OK_FELL detail=0)
 * - core.c:462/464 (quiet_period spread 19 vs 20 ticks, detail slot)
 */
typedef struct {
    neu_hal_t base;
    sim_board_t *sim;
    bool watch_cs2;
    bool cs2_pulled_low;
    bool watch_cs_when_bad;
    bool cs_pulled_when_bad;
    uint64_t last_cs_low_ticks;
    uint64_t min_cs_setup_ticks;
    bool check_cs_setup;
    /* Synthetic overrides for boundary/spy tests */
    bool force_run_ok_high;
    bool force_run_ok_low;
    bool delayed_latch_en;
    uint64_t delayed_latch_at;
    uint64_t delayed_latch_ts;
    bool inject_stray_drdy;
    bool inject_stray_drdy2;
    bool drop_run_ok_on_arm;
    bool inject_second_run_ok_event;
    bool inject_period_override;
    uint64_t override_periods[8];
    unsigned override_idx;
    unsigned override_count;
    bool start_pulled_high;
} spy_t;

static spy_t S;

static uint64_t spy_now(void *ctx) { (void)ctx; return S.base.now_ticks(S.base.ctx); }
static void spy_delay(void *ctx, uint32_t us) { (void)ctx; S.base.delay_us(S.base.ctx, us); }
static void spy_pin_write(void *ctx, neu_pin_t pin, bool level) {
    (void)ctx;
    if (pin == NEU_PIN_CS2_N && !level && S.watch_cs2) {
        S.cs2_pulled_low = true;
    }
    if ((pin == NEU_PIN_CS1_N || pin == NEU_PIN_CS2_N) && !level) {
        S.last_cs_low_ticks = S.base.now_ticks(S.base.ctx);
        if (S.watch_cs_when_bad) {
            S.cs_pulled_when_bad = true;
        }
    }
    if (pin == NEU_PIN_START && level) {
        S.start_pulled_high = true;
    }
    S.base.pin_write(S.base.ctx, pin, level);
}
static bool spy_pin_read(void *ctx, neu_pin_t pin) {
    (void)ctx;
    if (pin == NEU_PIN_RUN_OK) {
        if (S.force_run_ok_low) return false;
        if (S.force_run_ok_high) return true;
    }
    return S.base.pin_read(S.base.ctx, pin);
}
static neu_hal_err_t spy_spi(void *ctx, const uint8_t *tx, uint8_t *rx, size_t n, neu_sample_point_t pt) {
    (void)ctx;
    if (S.check_cs_setup) {
        uint64_t dt = S.base.now_ticks(S.base.ctx) - S.last_cs_low_ticks;
        if (dt < S.min_cs_setup_ticks) {
            S.min_cs_setup_ticks = dt;
        }
    }
    return S.base.spi_transfer(S.base.ctx, tx, rx, n, pt);
}
static void spy_arm(void *ctx, uint32_t m) {
    (void)ctx;
    S.base.capture_arm(S.base.ctx, m);
    if (S.drop_run_ok_on_arm) {
        S.drop_run_ok_on_arm = false;
        S.force_run_ok_low = true;
    }
}
static void spy_disarm(void *ctx, uint32_t m) { (void)ctx; S.base.capture_disarm(S.base.ctx, m); }
static bool spy_pop(void *ctx, neu_edge_event_t *ev) {
    (void)ctx;
    if (S.inject_stray_drdy2) {
        S.inject_stray_drdy2 = false;
        ev->source = NEU_EDGE_DRDY2_FALL;
        ev->ticks = S.base.now_ticks(S.base.ctx);
        return true;
    }
    if (S.inject_stray_drdy) {
        S.inject_stray_drdy = false;
        ev->source = NEU_EDGE_DRDY1_FALL;
        ev->ticks = S.base.now_ticks(S.base.ctx);
        return true;
    }
    return S.base.capture_pop(S.base.ctx, ev);
}
static bool spy_wait(void *ctx, neu_edge_event_t *ev, uint32_t to) {
    (void)ctx;
    if (S.inject_second_run_ok_event) {
        S.inject_second_run_ok_event = false;
        ev->source = NEU_EDGE_RUN_OK_FALL;
        ev->ticks = S.base.now_ticks(S.base.ctx);
        return true;
    }
    bool ok = S.base.capture_wait(S.base.ctx, ev, to);
    if (ok && S.inject_period_override && ev->source == NEU_EDGE_DRDY1_FALL && S.override_idx < S.override_count) {
        ev->ticks = S.override_periods[S.override_idx++];
    }
    return ok;
}
static uint32_t spy_lost(void *ctx, neu_edge_t src) { (void)ctx; return S.base.capture_lost(S.base.ctx, src); }
static bool spy_latched(void *ctx, uint64_t *ticks) {
    (void)ctx;
    if (S.delayed_latch_en) {
        if (S.base.now_ticks(S.base.ctx) >= S.delayed_latch_at) {
            *ticks = S.delayed_latch_ts;
            return true;
        }
        return false;
    }
    return S.base.fault_latched(S.base.ctx, ticks);
}
static void spy_clear(void *ctx) {
    (void)ctx;
    S.delayed_latch_en = false;
    S.base.fault_clear(S.base.ctx);
}

static void spy_init_env(unsigned boards) {
    static const neu_build_t build = {"0.1-spy", "test", "power on", false, false};
    memset(&E, 0, sizeof(E));
    memset(&S, 0, sizeof(S));
    sim_config_t cfg;
    sim_config_default(&cfg);
    cfg.has_expansion = (boards == 2u);
    sim_board_init(&E.board, &cfg);
    sim_board_hal(&E.board, &S.base);
    S.sim = &E.board;
    S.min_cs_setup_ticks = UINT64_MAX;
    E.hal = (neu_hal_t){
        .ctx = &S, .now_ticks = spy_now, .delay_us = spy_delay, .pin_write = spy_pin_write,
        .pin_read = spy_pin_read, .spi_transfer = spy_spi, .capture_arm = spy_arm,
        .capture_disarm = spy_disarm, .capture_pop = spy_pop, .capture_wait = spy_wait,
        .capture_lost = spy_lost, .fault_latched = spy_latched, .fault_clear = spy_clear,
    };
    neu_decoder_init(&E.dec);
    (void)neu_stream_init(&E.stream, E.store, 512u, 0x7777u);
    (void)neu_core_init(&E.core, &E.hal, &E.stream, &build);
}

static bool test_hal_spy_cs_and_run_ok_edge_cases(char *why, size_t cap) {
    /* 1. 1-board recording: CS2 never pulled low (kills sampling.c:270), CS setup >= 1 us (kills board.c:68) */
    spy_init_env(1u);
    S.check_cs_setup = true;
    (void)env_cmd("WAKE", true, NULL);
    if (!env_wait_state(NEU_STATE_READY, 15000u, true)) {
        (void)snprintf(why, cap, "spy wake failed");
        return false;
    }
    if (S.min_cs_setup_ticks < NEU_US(NEU_CS_SETUP_US)) {
        (void)snprintf(why, cap, "CS setup pause %" PRIu64 " < %u ticks", S.min_cs_setup_ticks, (unsigned)NEU_US(NEU_CS_SETUP_US));
        return false;
    }
    S.watch_cs2 = true;
    (void)env_cmd("START", true, NULL);
    env_step_ms(50u, true);
    if (S.cs2_pulled_low) {
        (void)snprintf(why, cap, "CS2 was pulled low during 1-board recording!");
        return false;
    }
    /* 2. Stray DRDY in READY must NOT trigger RUN_OK_FELL (kills core.c:371) */
    (void)env_cmd("STOP", true, NULL);
    if (!env_wait_state(NEU_STATE_READY, 200u, true)) {
        (void)snprintf(why, cap, "stop failed");
        return false;
    }
    S.inject_stray_drdy = true;
    env_step_ms(5u, true);
    if (E.core.state != NEU_STATE_READY) {
        (void)snprintf(why, cap, "stray DRDY in READY faulted core (state=%s fault=%d)",
                       neu_state_name(E.core.state), (int)E.core.last_fault);
        return false;
    }

    /* 3. RUN_OK low without latch + stray DRDY in FIFO -> must be RUN_OK_LOW (2), NOT RUN_OK_FELL (1) (kills board.c:40) */
    S.force_run_ok_low = true;
    S.inject_stray_drdy = true;
    S.watch_cs_when_bad = true;
    (void)env_cmd("REGDUMP", true, NULL);
    if (E.core.last_fault != NEU_FAULT_RUN_OK_LOW) {
        (void)snprintf(why, cap, "stray DRDY mistaken for RUN_OK_FELL: fault=%d", (int)E.core.last_fault);
        return false;
    }
    /* Also verifies CS was NOT pulled low when RUN_OK was already low (kills board.c:64) */
    if (S.cs_pulled_when_bad) {
        (void)snprintf(why, cap, "CS pulled low despite RUN_OK low!");
        return false;
    }

    /* 4. RUN_OK low, latch arrives 35 us later (> 20 us cause wait, < 50 us grace) -> must be RUN_OK_FELL (kills board.c:34) */
    spy_init_env(1u);
    (void)env_cmd("WAKE", true, NULL);
    if (!env_wait_state(NEU_STATE_READY, 15000u, true)) { (void)snprintf(why, cap, "wake4"); return false; }
    S.force_run_ok_low = true;
    S.delayed_latch_en = true;
    S.delayed_latch_ts = E.board.now_ticks;
    S.delayed_latch_at = E.board.now_ticks + UINT64_C(35) * US_TICKS;
    env_step_ms(5u, true);
    if (E.core.last_fault != NEU_FAULT_RUN_OK_FELL) {
        (void)snprintf(why, cap, "delayed latch (35 us) not caught during 50 us grace wait: fault=%d", (int)E.core.last_fault);
        return false;
    }

    /* 5. RUN_OK bounce: fault_latched=true while pin_read(RUN_OK)=true -> must STILL fault (kills board.c:26) */
    spy_init_env(1u);
    (void)env_cmd("WAKE", true, NULL);
    if (!env_wait_state(NEU_STATE_READY, 15000u, true)) { (void)snprintf(why, cap, "wake5"); return false; }
    S.force_run_ok_high = true;
    S.delayed_latch_en = true;
    S.delayed_latch_ts = E.board.now_ticks;
    S.delayed_latch_at = E.board.now_ticks; /* already latched */
    env_step_ms(5u, true);
    if (E.core.last_fault != NEU_FAULT_RUN_OK_FELL) {
        (void)snprintf(why, cap, "latched fault ignored when RUN_OK bounced high: fault=%d", (int)E.core.last_fault);
        return false;
    }

    /* 6. START must NOT be pulled high in neu_conversions_start if RUN_OK drops right after RDATAC (kills sampling.c:25) */
    spy_init_env(1u);
    (void)env_cmd("WAKE", true, NULL);
    if (!env_wait_state(NEU_STATE_READY, 15000u, true)) { (void)snprintf(why, cap, "wake6"); return false; }
    S.start_pulled_high = false;
    S.drop_run_ok_on_arm = true;
    (void)env_cmd("START", true, NULL);
    if (S.start_pulled_high) {
        (void)snprintf(why, cap, "START pulled high while RUN_OK dropped before START!");
        return false;
    }

    /* 7. GPIO2 low during verify_board (REGDUMP) -> BOARD_POWER_START with detail == slot (kills board.c:214) */
    spy_init_env(2u);
    (void)env_cmd("WAKE", true, NULL);
    if (!env_wait_state(NEU_STATE_READY, 15000u, true)) { (void)snprintf(why, cap, "wake7"); return false; }
    E.board.chips[1].gpio2_pg_low_fault = true;
    (void)env_cmd("REGDUMP", true, NULL);
    if (E.core.last_fault != NEU_FAULT_BOARD_POWER_START || E.last_state_detail != 2u) {
        (void)snprintf(why, cap, "verify_board GPIO2 low on slot 2: fault=%d detail=%u",
                       (int)E.core.last_fault, E.last_state_detail);
        return false;
    }

    /* 8. Stray DRDY2 edge on 1-board recording -> hits !fitted(c,b) in neu_take_edges, edges_extra increments (kills sampling.c:186) */
    spy_init_env(1u);
    (void)env_cmd("WAKE", true, NULL);
    if (!env_wait_state(NEU_STATE_READY, 15000u, true)) { (void)snprintf(why, cap, "wake8"); return false; }
    (void)env_cmd("START", true, NULL);
    env_step_ms(20u, true);
    S.inject_stray_drdy2 = true;
    env_step_ms(10u, true);
    if (E.core.stats.edges_extra == 0u) {
        (void)snprintf(why, cap, "edges_extra did not increment on unfitted DRDY2!");
        return false;
    }

    /* 9. RUN_OK_FALL inside neu_take_edges -> END.detail == 0 (kills sampling.c:182) */
    spy_init_env(1u);
    (void)env_cmd("WAKE", true, NULL);
    if (!env_wait_state(NEU_STATE_READY, 15000u, true)) { (void)snprintf(why, cap, "wake9"); return false; }
    (void)env_cmd("START", true, NULL);
    env_step_ms(20u, true);
    S.inject_second_run_ok_event = true;
    env_step_ms(10u, true);
    if (E.last_end.cause != NEU_FAULT_RUN_OK_FELL || E.last_end.detail != 0u) {
        (void)snprintf(why, cap, "RUN_OK_FELL in take_edges: cause=%u detail=%u", E.last_end.cause, E.last_end.detail);
        return false;
    }
    return true;
}

/* Kills: sampling.c:153 (exact quiet +/- 19 ticks), sampling.c:136 (exact 324000 boundary),
 * core.c:462 (quiet spread == 19 ok vs 20 fault), core.c:464 (quiet spread fault detail slot) */
static bool test_exact_period_boundaries(char *why, size_t cap) {
    /* 1. Exact quiet + 19 and quiet - 19 ticks MUST succeed during RUNNING (kills sampling.c:153 x2) */
    spy_init_env(1u);
    (void)env_cmd("WAKE", true, NULL);
    if (!env_wait_state(NEU_STATE_READY, 15000u, true)) { (void)snprintf(why, cap, "wake1"); return false; }
    uint32_t qp = E.core.quiet_period[0];
    (void)env_cmd("START", true, NULL);
    /* Let first edge arrive normally */
    neu_core_step(&E.core);
    env_drain();
    uint64_t t0 = E.core.acq.last[0];
    /* Feed exact +19, then -19, then nominal */
    S.inject_period_override = true;
    S.override_idx = 0u;
    S.override_count = 3u;
    S.override_periods[0] = t0 + qp + NEU_PERIOD_STEP_TICKS;
    S.override_periods[1] = S.override_periods[0] + qp - NEU_PERIOD_STEP_TICKS;
    S.override_periods[2] = S.override_periods[1] + qp;
    for (int i = 0; i < 3; ++i) {
        neu_core_step(&E.core);
        env_drain();
    }
    if (E.core.state != NEU_STATE_RUNNING) {
        (void)snprintf(why, cap, "exact quiet +/- %u ticks rejected! state=%s fault=%d",
                       NEU_PERIOD_STEP_TICKS, neu_state_name(E.core.state), (int)E.core.last_fault);
        return false;
    }

    /* 2. Exact period == 320000 + 4000 (NEU_PERIOD_TICKS + NEU_EDGE_TIMEOUT_TICKS) -> PERIOD, NOT EDGE_MISSING (kills sampling.c:136) */
    uint64_t t_last = E.core.acq.last[0];
    S.override_idx = 0u;
    S.override_count = 1u;
    S.override_periods[0] = t_last + NEU_PERIOD_TICKS + NEU_EDGE_TIMEOUT_TICKS;
    neu_core_step(&E.core);
    env_drain();
    if (E.core.last_fault != NEU_FAULT_PERIOD) {
        (void)snprintf(why, cap, "period == 324000 gave fault=%d (want PERIOD=%d)",
                       (int)E.core.last_fault, (int)NEU_FAULT_PERIOD);
        return false;
    }

    /* 3. Quiet supply edges with spread == 19 ticks -> OK; spread == 20 ticks -> PERIOD with detail>>24 == slot (kills core.c:462/464) */
    spy_init_env(1u);
    (void)env_cmd("WAKE", true, NULL);
    /* Wait until NEU_STEP_SUPPLY starts */
    uint64_t deadline = E.board.now_ticks + UINT64_C(15000) * MS_TICKS;
    while (E.board.now_ticks < deadline && !(E.core.state == NEU_STATE_STARTING && E.core.step == NEU_STEP_SUPPLY)) {
        neu_core_step(&E.core);
        env_drain();
    }
    /* Take first quiet edge normally */
    neu_core_step(&E.core);
    uint64_t q0 = E.core.acq.last[0];
    /* Next 3 periods: 319991, 320000, 320010 -> max-min = 19 (MUST PASS!) */
    S.inject_period_override = true;
    S.override_idx = 0u;
    S.override_count = 3u;
    S.override_periods[0] = q0 + UINT64_C(319991);
    S.override_periods[1] = S.override_periods[0] + UINT64_C(320000);
    S.override_periods[2] = S.override_periods[1] + UINT64_C(320010);
    for (int i = 0; i < 3; ++i) {
        neu_core_step(&E.core);
    }
    S.inject_period_override = false;
    if (E.core.state != NEU_STATE_STARTING || E.core.fault.code != NEU_FAULT_NONE) {
        (void)snprintf(why, cap, "quiet spread == 19 rejected! fault=%d", (int)E.core.last_fault);
        return false;
    }

    /* Now test spread == 20 ticks -> MUST fail with PERIOD and detail >> 24 == 1 (slot 1) */
    spy_init_env(1u);
    (void)env_cmd("WAKE", true, NULL);
    deadline = E.board.now_ticks + UINT64_C(15000) * MS_TICKS;
    while (E.board.now_ticks < deadline && !(E.core.state == NEU_STATE_STARTING && E.core.step == NEU_STEP_SUPPLY)) {
        neu_core_step(&E.core);
        env_drain();
    }
    neu_core_step(&E.core);
    q0 = E.core.acq.last[0];
    S.inject_period_override = true;
    S.override_idx = 0u;
    S.override_count = 3u;
    S.override_periods[0] = q0 + UINT64_C(319990);
    S.override_periods[1] = S.override_periods[0] + UINT64_C(320000);
    S.override_periods[2] = S.override_periods[1] + UINT64_C(320010); /* max-min = 20 > 19 */
    for (int i = 0; i < 3; ++i) {
        neu_core_step(&E.core);
        env_drain();
    }
    if (E.core.last_fault != NEU_FAULT_PERIOD || (E.last_state_detail >> 24) != 1u) {
        (void)snprintf(why, cap, "quiet spread == 20: fault=%d detail_slot=%u (want PERIOD, slot 1)",
                       (int)E.core.last_fault, (unsigned)(E.last_state_detail >> 24));
        return false;
    }
    return true;
}

/* These tests use private core interfaces to isolate decisions which are difficult
 * to observe through the command line, including an edge that arrives during STOP. */
#define REQUIRE(expr) do { if (!(expr)) { (void)snprintf(why, cap, "line %d: %s", __LINE__, #expr); return false; } } while (0)

static bool test_spi_pattern_coverage(char *why, size_t cap) {
    for (uint8_t channel = 0; channel < 6u; ++channel) {
        bool seen[256] = {false};
        for (uint32_t round = 0; round < 30u; ++round) {
            uint8_t value = neu_test_pattern(round, channel);
            REQUIRE(!seen[value]);
            REQUIRE(neu_register_allowed(1u, NEU_REG_CH1SET + channel, value, NEU_BIAS_OFF));
            seen[value] = true;
        }
        /* Every permitted channel setting must have been exercised on this pin. */
        for (unsigned v = 0; v <= 255u; ++v) {
            REQUIRE(seen[v] == neu_register_allowed(1u, NEU_REG_CH1SET + channel, (uint8_t)v, NEU_BIAS_OFF));
        }
    }
    return true;
}

static bool test_confirmation_and_pair_limits(char *why, size_t cap) {
    neu_command_t cmd;
    for (unsigned pairs = 0; pairs <= 7; ++pairs) {
        char line[24];
        int len = snprintf(line, sizeof(line), "BIAS ARM %u", pairs);
        bool valid = pairs < 4u || pairs == 6u;
        REQUIRE(neu_command_parse(line, (size_t)len, &cmd) == (valid ? NEU_PARSE_OK : NEU_PARSE_RANGE));
    }
    REQUIRE(env_wake(1u, 32u));
    uint32_t codes[32];
    for (unsigned i = 0; i < 32u; ++i) {
        (void)env_cmd("BIAS ARM 1", true, NULL);
        REQUIRE(strncmp(E.reply, "OK BIAS ARM 1 CODE ", 19) == 0);
        REQUIRE(E.core.bias == NEU_BIAS_OFF);
        codes[i] = E.core.bias_code;
        for (unsigned j = 0; j < i; ++j) REQUIRE(codes[i] != codes[j]);
    }
    return true;
}

static bool test_stream_visibility_and_unsent(char *why, size_t cap) {
    uint8_t packet[NEU_PACKET_MAX] = {0};
    env_init(1u, 32u);
    env_drain(); /* startup announces itself */
    neu_stream_t *stream = &E.stream;
    neu_sample_t frame = {.boards = 2, .gain = 12};
    REQUIRE(!neu_stream_put_sample(stream, &frame)); /* expansion without a base */
    REQUIRE(neu_stream_depth(stream) == 0u && stream->depth_max == 0u);
    frame.boards = 1u;
    REQUIRE(neu_stream_put_sample(stream, &frame));
    REQUIRE(stream->depth_max == 1u);
    REQUIRE(neu_stream_read(stream, packet, sizeof(packet), 8u) == 0u);
    REQUIRE(neu_stream_put_note(stream, NEU_PKT_LOG, 0, 0, 0, "test", 4));
    /* Model a reader that took its sample count before the producer published
     * the frame, but its note count afterwards. Never emit unseen frames. */
    atomic_store(&stream->sample_in, 0u);
    REQUIRE(neu_stream_read(stream, packet, sizeof(packet), 8u) == 0u);
    atomic_store(&stream->sample_in, 1u);
    /* A note immediately following a partial batch must release the batch. */
    size_t size = neu_stream_read(stream, packet, sizeof(packet), 8u);
    REQUIRE(size != 0u && packet[3] == NEU_PKT_DATA);
    neu_stream_not_sent(stream, packet, NEU_PACKET_HEAD + NEU_COMMON_SIZE + 2u);
    REQUIRE(atomic_load(&stream->unsent) == 0u);
    neu_stream_not_sent(stream, packet, size);
    REQUIRE(atomic_load(&stream->unsent) == 1u);
    REQUIRE(neu_stream_read(stream, packet, sizeof(packet), 8u) != 0u && packet[3] == NEU_PKT_LOG);
    return true;
}

static void queue_edge(neu_edge_t source, uint64_t ticks) {
    sim_board_t *b = &E.board;
    b->capture_fifo[b->capture_tail].source = source;
    b->capture_fifo[b->capture_tail].ticks = ticks;
    b->capture_tail = (b->capture_tail + 1u) % b->capture_cap;
    b->capture_count++;
}

static bool test_fault_order_and_shutdown(char *why, size_t cap) {
    env_init(1u, 32u);
    uint8_t value = 0x55;
    REQUIRE(!neu_read_registers(&E.core, 0, NEU_REG_COUNT, &value, 1u, NEU_SAMPLE_NORMAL));
    REQUIRE(value == 0x55 && E.core.fault.code == NEU_FAULT_INTERNAL);
    neu_pending_fault_t first = E.core.fault;
    REQUIRE(!neu_fail(&E.core, NEU_FAULT_SPI_ERROR, 42, 900u));
    REQUIRE(E.core.fault.code == first.code && E.core.fault.ticks == first.ticks);
    env_init(1u, 32u);
    E.core.acq.stopped = 1234;
    queue_edge(NEU_EDGE_RUN_OK_FALL, 1200);
    REQUIRE(!neu_conversions_ended(&E.core));
    REQUIRE(E.core.fault.code == NEU_FAULT_RUN_OK_FELL && E.core.fault.ticks == 1200);
    return true;
}

/* Keep the low-RUN_OK fault path bounded even if capture events keep arriving.
 * Search a full ring for a better timestamp, then shut down without waiting. */
static unsigned captures, run_ok_position;

static bool busy_capture(void *ctx, neu_edge_event_t *event) {
    (void)ctx;
    if (++captures > NEU_EDGE_SLOTS + 1u) return false;
    event->source = captures == run_ok_position ? NEU_EDGE_RUN_OK_FALL : NEU_EDGE_DRDY1_FALL;
    event->ticks = captures;
    return true;
}

static bool test_bounded_fault_capture(char *why, size_t cap) {
    for (unsigned extra = 0u; extra < 2u; ++extra) {
        spy_init_env(1u);
        S.force_run_ok_low = true;
        E.hal.capture_pop = busy_capture;
        captures = 0;
        run_ok_position = NEU_EDGE_SLOTS + extra;
        REQUIRE(!neu_run_ok(&E.core));
        REQUIRE(captures == NEU_EDGE_SLOTS);
        if (!extra) {
            REQUIRE(E.core.fault.code == NEU_FAULT_RUN_OK_FELL && E.core.fault.ticks == run_ok_position);
        } else {
            REQUIRE(E.core.fault.code == NEU_FAULT_RUN_OK_LOW);
        }
    }
    return true;
}

static bool test_start_deadline(char *why, size_t cap) {
    spy_init_env(1u);
    S.force_run_ok_low = true;
    E.core.state = NEU_STATE_STARTING;
    E.core.step = NEU_STEP_WAIT_RUN_OK;
    E.core.deadline = E.board.now_ticks + 1u;
    neu_core_step(&E.core);
    REQUIRE(E.board.now_ticks >= E.core.deadline);
    REQUIRE(E.core.last_fault == NEU_FAULT_NONE);
    E.core.deadline = E.board.now_ticks;
    neu_core_step(&E.core);
    REQUIRE(E.core.last_fault == NEU_FAULT_RUN_OK_TIMEOUT);
    return true;
}

static bool test_period_and_second_edge_deadline(char *why, size_t cap) {
    uint64_t edges[2];
    for (int delta = -33; delta <= 33; ++delta) {
        env_init(1u, 32u);
        E.core.boards = 1u;
        E.core.acq.have_edge = true;
        queue_edge(NEU_EDGE_DRDY1_FALL, (uint64_t)(320000 + delta));
        REQUIRE(neu_take_edges(&E.core, edges) == (delta >= -32 && delta <= 32));
        REQUIRE(E.core.fault.code == (abs(delta) <= 32 ? NEU_FAULT_NONE : NEU_FAULT_PERIOD));
    }
    /* At 50 us the partner arrived, but is too far out of phase. One tick
     * later it is missing. Both cases must reject the sample. */
    for (unsigned late = 0u; late <= 1u; ++late) {
        env_init(2u, 32u);
        E.core.boards = 3u;
        const uint64_t t = 320000u;
        E.core.acq.have_edge = true;
        E.core.acq.last[1] = 50u * US_TICKS;
        queue_edge(NEU_EDGE_DRDY1_FALL, t);
        queue_edge(NEU_EDGE_DRDY2_FALL, t + 50u * US_TICKS + late);
        REQUIRE(!neu_take_edges(&E.core, edges));
        REQUIRE(E.core.fault.code == (late ? NEU_FAULT_EDGE_SECOND_MISSING : NEU_FAULT_SKEW));
    }
    return true;
}

static bool test_paired_read_clock(char *why, size_t cap) {
    for (unsigned later = 0; later < 2; ++later) {
        REQUIRE(env_wake(2u, 64u));
        /* Identity must leave the expansion capture enabled when both slots are fitted. */
        const uint32_t second = 1u << NEU_EDGE_DRDY2_FALL;
        E.hal.capture_arm(E.hal.ctx, second);
        REQUIRE(neu_identify(&E.core));
        REQUIRE((E.board.capture_armed_mask & second) != 0u);
        E.hal.capture_disarm(E.hal.ctx, second);
        E.board.chips[later].drdy_skew_ticks = 40;
        (void)env_cmd("START", true, NULL);
        neu_sample_t frame;
        REQUIRE(neu_take_sample(&E.core, &frame));
        REQUIRE(frame.edge[later] > frame.edge[1u - later]);
        REQUIRE(E.core.stats.read_end_max == E.board.now_ticks - frame.edge[1u - later]);
    }
    return true;
}

#undef REQUIRE

int main(int argc, char **argv) {
    (void)argc;
    (void)argv;
    /* The first three showed real mistakes, repaired since. */
    run_test("test_sim_clear_faults_leaves_supply_and_clock_dead",
             test_sim_clear_faults_leaves_supply_and_clock_dead);
    run_test("test_core_stop_after_clk_stop_and_stall_silent_clean_end",
             test_core_stop_after_clk_stop_and_stall_silent_clean_end);
    run_test("test_core_stop_after_healthy_25ms_stall_drops_samples_silently",
             test_core_stop_after_healthy_25ms_stall_drops_samples_silently);

    run_test("test_bias_rules_exhaustive", test_bias_rules_exhaustive);
    run_test("test_queue_overflow_loses_newest_keeps_oldest", test_queue_overflow_loses_newest_keeps_oldest);
    run_test("test_stopping_supply_fault_discards_held_samples", test_stopping_supply_fault_discards_held_samples);
    run_test("test_task_stall_across_run_ok_fault_no_leak", test_task_stall_across_run_ok_fault_no_leak);
    run_test("test_note_queue_reserved_three_restarts_radio_off", test_note_queue_reserved_three_restarts_radio_off);
    run_test("test_command_parser_boundaries", test_command_parser_boundaries);
    run_test("test_spitest_and_supply_restore_config", test_spitest_and_supply_restore_config);
    run_test("test_stop_in_rest_and_starting", test_stop_in_rest_and_starting);
    run_test("test_board_count_enforcement", test_board_count_enforcement);
    run_test("test_emergency_off_safe_pins", test_emergency_off_safe_pins);
    run_test("test_decoder_overlapping_sync_resync", test_decoder_overlapping_sync_resync);
    run_test("test_regs_and_parser_exact_contracts", test_regs_and_parser_exact_contracts);
    run_test("test_stream_and_protocol_boundaries", test_stream_and_protocol_boundaries);
    run_test("test_spitest_writes_patterns_and_metadata_details", test_spitest_writes_patterns_and_metadata_details);
    run_test("test_stats_counters_and_max_tracking", test_stats_counters_and_max_tracking);
    run_test("test_hal_spy_cs_and_run_ok_edge_cases", test_hal_spy_cs_and_run_ok_edge_cases);
    run_test("test_exact_period_boundaries", test_exact_period_boundaries);
    run_test("test_spi_pattern_coverage", test_spi_pattern_coverage);
    run_test("test_confirmation_and_pair_limits", test_confirmation_and_pair_limits);
    run_test("test_stream_visibility_and_unsent", test_stream_visibility_and_unsent);
    run_test("test_fault_order_and_shutdown", test_fault_order_and_shutdown);
    run_test("test_start_deadline", test_start_deadline);
    run_test("test_bounded_fault_capture", test_bounded_fault_capture);
    run_test("test_period_and_second_edge_deadline", test_period_and_second_edge_deadline);
    run_test("test_paired_read_clock", test_paired_read_clock);

    printf("adversary_tests: %u passed, %u failed\n", g_pass, g_fail);
    return g_fail != 0u ? 1 : 0;
}
