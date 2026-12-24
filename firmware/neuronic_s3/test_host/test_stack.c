/* The real core against the independent model of the A0.8 board in sim/. Both were written by
 * different authors from the contract, so an agreement here means more than a unit test.
 *     build/stack.exe [moments per fault] [seed]
 * Simulation only. Nothing here has run on a board. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "neu_core.h"
#include "sim/sim_board.h"

#define STORE 4096u
#define MS 80000u /* ticks */

static sim_board_t board;
static neu_hal_t hal;
static neu_stream_t stream;
static neu_core_t core;
static neu_sample_t store[STORE];
static neu_decoder_t decoder;
static unsigned failures, boards;
static struct {
    unsigned begins, ends, samples, wrong, gaps;
    uint32_t next;
    neu_end_t end;
    neu_spitest_t test;
    neu_supply_t supply;
    char reply[NEU_NOTE_BODY_MAX + 1];
} seen;

#define EXPECT(condition, ...) \
    do { \
        if (!(condition)) { \
            ++failures; \
            printf("FAILED line %d: %s: ", __LINE__, #condition); \
            printf(__VA_ARGS__); \
            printf("\n"); \
        } \
    } while (0)

/* The input signal: an own ramp for every channel, so an exchanged channel, board or sample shows. */
static int32_t ramp(unsigned chip, unsigned channel, uint32_t index)
{
    const int32_t base = 1000 * (int32_t)(chip * 6u + channel + 1u);
    return ((channel & 1u) != 0u ? -base : base) + (int32_t)((channel + 1u) * index);
}

static void see(void *user, uint8_t type, const neu_common_t *common, const uint8_t *body, size_t length)
{
    static neu_sample_t s[30];
    (void)user;
    switch (type) {
    case NEU_PKT_BEGIN:
        seen.begins++;
        seen.next = 0;
        break;
    case NEU_PKT_END:
        seen.ends++;
        EXPECT(neu_end_decode(body, length, &seen.end), "END");
        break;
    case NEU_PKT_SPITEST:
        EXPECT(neu_spitest_decode(body, length, &seen.test), "SPITEST");
        break;
    case NEU_PKT_SUPPLY:
        EXPECT(neu_supply_decode(body, length, &seen.supply), "SUPPLY");
        break;
    case NEU_PKT_REPLY:
        memcpy(seen.reply, body, length);
        seen.reply[length] = '\0';
        break;
    case NEU_PKT_DATA: {
        const int n = neu_data_decode(common, body, length, s, 30);
        EXPECT(n > 0, "DATA");
        for (int i = 0; i < n; ++i) {
            seen.gaps += s[i].index != seen.next;
            seen.next = s[i].index + 1u;
            seen.samples++;
            for (unsigned b = 0; b < boards; ++b) {
                for (unsigned ch = 0; ch < 6u; ++ch) {
                    seen.wrong += neu_code24(&s[i].raw[b][3u + 3u * ch]) != ramp(b, ch, s[i].index);
                }
            }
        }
        break;
    }
    default:
        break;
    }
}

static void drain(void)
{
    static uint8_t packet[NEU_PACKET_MAX];
    size_t n;
    while ((n = neu_stream_read(&stream, packet, sizeof(packet), 1)) != 0u) {
        neu_decoder_feed(&decoder, packet, n, see, NULL);
    }
}

static void command(const char *line)
{
    neu_command_t app;
    seen.reply[0] = '\0';
    (void)neu_core_line(&core, line, strlen(line), true, &app);
    drain();
}

/* Runs for some time, or until the state is reached. */
/* The same on every computer: rand() of Windows ends at 32767, which is only 0.4 ms. */
static uint32_t s_random;

static uint32_t random_below(uint32_t limit)
{
    s_random = s_random * 1664525u + 1013904223u;
    return (uint32_t)((uint64_t)s_random * limit >> 32);
}

static bool run(uint32_t ms, int state)
{
    const uint64_t end = board.now_ticks + (uint64_t)ms * MS;
    while (board.now_ticks < end) {
        neu_core_step(&core);
        drain();
        if ((int)core.state == state) {
            return true;
        }
    }
    return state < 0;
}

static sim_config_t config;

static void defaults(void)
{
    sim_config_default(&config);
}

/* Everything up to the command that starts the board. */
static void power_on(unsigned count, int host_ppm, int board_ppm)
{
    static const neu_build_t build = {"0", "test", "power on", false, false};
    boards = count;
    memset(&seen, 0, sizeof(seen));
    neu_decoder_init(&decoder);
    config.has_expansion = count == 2u;
    config.host_clk_ppm = host_ppm;
    config.board_clk_ppm = board_ppm;
    sim_board_init(&board, &config);
    sim_board_hal(&board, &hal);
    for (unsigned b = 0; b < count; ++b) {
        for (unsigned ch = 0; ch < 6u; ++ch) {
            const sim_signal_cfg_t signal = {
                .mode = SIM_SIG_RAMP_CODE, .base_code = ramp(b, ch, 0), .step_code = (int32_t)ch + 1};
            EXPECT(sim_board_set_signal(&board, (uint8_t)b, (uint8_t)ch, &signal), "signal");
        }
    }
    EXPECT(neu_stream_init(&stream, store, STORE, 7), "stream");
    EXPECT(neu_core_init(&core, &hal, &stream, &build), "core");
}

static void setup(unsigned count, int host_ppm, int board_ppm)
{
    power_on(count, host_ppm, board_ppm);
    command("WAKE");
    EXPECT(run(15000, NEU_STATE_READY), "%u boards: state %s, fault %d", count, neu_state_name(core.state),
           (int)core.last_fault);
}

static void no_violation(const char *where)
{
    for (size_t i = 0; i < sim_board_violation_count(&board) && i < 4u; ++i) {
        const sim_violation_t *v = sim_board_violation_get(&board, i);
        printf("  %s, chip %u, register %02X, %s\n", sim_violation_kind_name(v->kind), v->chip, v->addr, v->reason);
    }
    EXPECT(sim_board_violation_total(&board) == 0u, "%s", where);
}

static void record(uint32_t ms)
{
    command("START");
    EXPECT(strcmp(seen.reply, "OK START") == 0, "%s", seen.reply);
    (void)run(ms, -1);
    command("STOP");
    EXPECT(run(100, NEU_STATE_READY), "no READY after STOP");
}

static void clean_session(unsigned count, int host_ppm, int board_ppm, uint32_t seconds)
{
    setup(count, host_ppm, board_ppm);
    EXPECT(core.boards == (count == 2u ? 3u : 1u), "boards %u", core.boards);
    EXPECT(seen.supply.outside == 0u && seen.supply.board[0].avdd_mv == 5000u && seen.supply.board[0].dvdd_mv == 3300u,
           "supply %u %u", seen.supply.board[0].avdd_mv, seen.supply.board[0].dvdd_mv);
    record(seconds * 1000u);
    EXPECT(seen.end.cause == 0u && seen.wrong == 0u && seen.gaps == 0u && seen.samples == seen.end.read &&
               seen.samples >= seconds * 250u - 6u,
           "cause %u, wrong %u, gaps %u, samples %u", seen.end.cause, seen.wrong, seen.gaps, seen.samples);
    no_violation("recording");
}

static void bench_functions(unsigned count)
{
    static const char *const lines[] = {"MODE SHORT 24", "MODE TEST 1", "MODE SUPPLY 1", "MODE TEMP 1", "MODE NORMAL 1",
                                        "MODE NORMAL 24", "SUPPLY", "REGDUMP", "MODE NORMAL 12"};
    const uint32_t expansion = count == 2u ? 100u : 0u;
    char line[64];
    setup(count, 0, 0);
    command("SPITEST 2000");
    EXPECT(run(600000, NEU_STATE_READY), "SPITEST");
    EXPECT(seen.test.progress == NEU_TEST_FINISHED && seen.test.rounds_done == 2000u && seen.test.bits[0] != 0u &&
               (seen.test.wrong_bits[0] | seen.test.wrong_bits[1]) == 0u, "SPITEST");
    command("SPITEST ID");
    EXPECT(seen.test.id_good[0] == 100u && seen.test.id_good_late[0] == 100u && seen.test.id_good[1] == expansion &&
               seen.test.id_good_late[1] == expansion, "SPITEST ID");
    for (size_t i = 0; i < sizeof(lines) / sizeof(lines[0]); ++i) {
        command(lines[i]);
        EXPECT(strncmp(seen.reply, "OK", 2) == 0 && run(2000, NEU_STATE_READY), "%s: %s", lines[i], seen.reply);
        record(100);
    }
    command("BIAS ARM 6");
    const char *code = strstr(seen.reply, "CODE ");
    (void)snprintf(line, sizeof(line), "BIAS ON 6 %s", code != NULL ? code + 5 : "0");
    command(line);
    EXPECT(sim_board_chip_reg(&board, 0, 0x03) == 0xECu && sim_board_chip_reg(&board, 0, 0x0D) == 0x3Fu &&
               sim_board_chip_reg(&board, 0, 0x0E) == 0x3Fu, "BIAS of the base: %s", seen.reply);
    EXPECT(count == 1u || (sim_board_chip_reg(&board, 1, 0x03) == 0xE8u && sim_board_chip_reg(&board, 1, 0x0D) == 0u),
           "the expansion must not drive BIAS");
    record(500);
    command("SLEEP");
    command("WAKE");
    EXPECT(run(15000, NEU_STATE_READY) && sim_board_chip_reg(&board, 0, 0x03) == 0xE8u, "BIAS off after a new start");
    no_violation("bench functions");
}

/* SPI_MISO has no pull-down on the board. With one board nobody drives it while CS2 is low, and
 * the last level stays for a time that nobody has measured yet. */
static void floating_miso(void)
{
    static const uint32_t decay[] = {0, 5, 10, 20, 35, 50, 75, 100, 150, 200, 300, 500, 1000, 5000, UINT32_MAX};
    for (size_t i = 0; i < sizeof(decay) / sizeof(decay[0]); ++i) {
        config.miso_decay_us = decay[i];
        setup(1, 0, 0);
        EXPECT(core.boards == 1u, "decay %u us: boards %u", (unsigned)decay[i], core.boards);
        setup(2, 0, 0);
        EXPECT(core.boards == 3u, "decay %u us: boards %u", (unsigned)decay[i], core.boards);
        no_violation("floating MISO");
    }
    defaults();
}

/* The worst board that BENCH section 2 still allows, in both directions: supplies, reference (C3.7)
 * and 2 % error of the chip's own reading, which the model gets through a wrong reference. */
static void limits_of_the_supplies(void)
{
    static const struct { double avdd, dvdd, vref; } worst[] = {
        {4.890, 3.224, 4.545 * 1.02}, {5.110, 3.376, 4.455 * 0.98}, {4.890, 3.376, 4.500}, {5.110, 3.224, 4.500},
    };
    for (size_t i = 0; i < sizeof(worst) / sizeof(worst[0]); ++i) {
        config.avdd_v[0] = config.avdd_v[1] = worst[i].avdd;
        config.dvdd_v[0] = config.dvdd_v[1] = worst[i].dvdd;
        config.vref_v[0] = config.vref_v[1] = worst[i].vref;
        setup(2, 0, 0);
    }
    defaults();
}

/* A supply that fails for a moment during the start looks like a wrong ID, register or status word
 * for up to 10 us (BENCH C6). The board must start again by itself, not lock. */
static void supply_fails_during_the_start(unsigned moments)
{
    config.run_ok_fall_delay_us = 10;
    config.clk_stop_delay_us = 5;
    for (int step = NEU_STEP_RESET; step <= NEU_STEP_FINAL_CONFIG; ++step) {
        for (unsigned n = 0; n < moments; ++n) {
            power_on(2, 0, 0);
            command("WAKE");
            while (core.state == NEU_STATE_STARTING && (int)core.step < step) {
                neu_core_step(&core);
                drain();
            }
            const sim_fault_t fault = {.kind = n % 2u ? SIM_FAULT_SUPPLY_FAIL_EXP : SIM_FAULT_SUPPLY_FAIL_BASE,
                                       .duration_ticks = 100 * MS,
                                       .at_ticks = board.now_ticks + random_below(4u * MS)};
            EXPECT(sim_board_schedule_fault(&board, &fault), "schedule");
            (void)run(6, -1); /* RUN_OK falls up to 4.01 ms from now, and the core looks once per ms */
            EXPECT(core.last_fault == NEU_FAULT_RUN_OK_FELL && core.state != NEU_STATE_LOCKED,
                   "supply fails in step %d: fault %d, state %s", step, (int)core.last_fault, neu_state_name(core.state));
            EXPECT(run(16000, NEU_STATE_READY), "no new start after a supply fault in step %d", step);
        }
    }
    defaults();
}

/* A false master clock in every period, always at the same place, as a disturbance from the SPI
 * lines would make it. The error of the crystals must not hide it. */
static void false_clock_in_every_period(void)
{
    static const int offset[][2] = {{0, 0}, {10, -12}, {10, -20}, {40, -50}, {-40, 50}};
    for (size_t i = 0; i < sizeof(offset) / sizeof(offset[0]); ++i) {
        for (int drop = 0; drop < 2; ++drop) {
            setup(2, offset[i][0], offset[i][1]);
            command("START");
            for (unsigned n = 0; n < 50u && seen.ends == 0u; ++n) {
                const sim_fault_t fault = {.kind = drop ? SIM_FAULT_CLK_DROP_PULSE : SIM_FAULT_CLK_ADD_PULSE,
                                           .at_ticks = board.now_ticks + 100};
                EXPECT(sim_board_schedule_fault(&board, &fault), "schedule");
                (void)run(4, -1);
            }
            EXPECT(seen.ends == 1u && seen.end.cause == NEU_FAULT_PERIOD && seen.samples == 0u,
                   "ppm %d %d: %u ends, cause %u, %u samples got out", offset[i][0], offset[i][1], seen.ends,
                   seen.end.cause, seen.samples);
        }
    }
}

/* What must happen after a fault in the middle of a recording. */
typedef struct {
    const char *name;
    sim_fault_t fault;
    uint8_t causes[4]; /* allowed codes in END. None = the recording goes on */
    bool stays_off;    /* the fault does not pass, so no new recording may follow */
    bool clock_dies;   /* the pauses of the SPI cannot be kept: the edge or the end of the clock is the fault */
    bool wrong_data;   /* nobody can see this at the SPI: the ADC sends no checksum */
} fault_case_t;

static const fault_case_t cases[] = {
    {.name = "supply of the base", .fault = {.kind = SIM_FAULT_SUPPLY_FAIL_BASE, .duration_ticks = 100 * MS}, .causes = {1}, .clock_dies = true},
    {.name = "supply of the expansion", .fault = {.kind = SIM_FAULT_SUPPLY_FAIL_EXP, .duration_ticks = 100 * MS}, .causes = {1}, .clock_dies = true},
    {.name = "RUN_OK wire open", .fault = {.kind = SIM_FAULT_RUN_OK_WIRE_OPEN, .duration_ticks = 100 * MS}, .causes = {1}},
    {.name = "RUN_OK bounces", .fault = {.kind = SIM_FAULT_RUN_OK_BOUNCE, .param_u32 = 3, .param_ticks = 800, .param2_ticks = 800}, .causes = {1}},
    {.name = "master clock stops", .fault = {.kind = SIM_FAULT_CLK_STOP, .duration_ticks = 1000 * MS}, .causes = {40, 50, 51}, .clock_dies = true},
    {.name = "one clock too many", .fault = {.kind = SIM_FAULT_CLK_ADD_PULSE}, .causes = {44}},
    {.name = "one clock missing", .fault = {.kind = SIM_FAULT_CLK_DROP_PULSE}, .causes = {44}},
    {.name = "no DRDY, base", .fault = {.kind = SIM_FAULT_DRDY_MISSING, .chip_mask = 1}, .causes = {41}},
    {.name = "no DRDY, expansion", .fault = {.kind = SIM_FAULT_DRDY_MISSING, .chip_mask = 2}, .causes = {41}},
    {.name = "no DRDY, both", .fault = {.kind = SIM_FAULT_DRDY_MISSING, .chip_mask = 3}, .causes = {40}},
    {.name = "DRDY twice, 20 us", .fault = {.kind = SIM_FAULT_DRDY_DOUBLED, .chip_mask = 1, .param_ticks = 1600}, .causes = {42}, .clock_dies = true},
    {.name = "DRDY twice, 1 ms", .fault = {.kind = SIM_FAULT_DRDY_DOUBLED, .chip_mask = 2, .param_ticks = MS}, .causes = {42}},
    {.name = "DRDY 2 us late", .fault = {.kind = SIM_FAULT_DRDY_LATE, .chip_mask = 2, .param_ticks = 160}, .causes = {43, 44}},
    {.name = "DRDY always 2 us late", .fault = {.kind = SIM_FAULT_DRDY_SKEW, .chip_mask = 2, .param_ticks = 160}, .causes = {43, 44}, .stays_off = true},
    {.name = "wrong slot code", .fault = {.kind = SIM_FAULT_WRONG_SLOT_CODE, .chip_mask = 1, .param_u8 = 0x0B}, .causes = {51}, .stays_off = true},
    {.name = "expansion gone", .fault = {.kind = SIM_FAULT_MISSING_CHIP, .chip_mask = 2}, .causes = {42, 44, 50, 51}, .stays_off = true, .clock_dies = true},
    {.name = "MISO low", .fault = {.kind = SIM_FAULT_STUCK_MISO, .param_u8 = 0x00, .duration_ticks = 10 * MS}, .causes = {50, 51}},
    {.name = "MISO high", .fault = {.kind = SIM_FAULT_STUCK_MISO, .param_u8 = 0xFF, .duration_ticks = 10 * MS}, .causes = {50, 51}},
    {.name = "wrong bit in the status", .fault = {.kind = SIM_FAULT_BIT_FLIP, .chip_mask = 1, .param_u32 = 0, .param_u8 = 6}, .causes = {50}},
    {.name = "capture of the base lost", .fault = {.kind = SIM_FAULT_LOST_CAPTURE, .param_u8 = NEU_EDGE_DRDY1_FALL}, .causes = {45}},
    {.name = "capture of the expansion lost", .fault = {.kind = SIM_FAULT_LOST_CAPTURE, .param_u8 = NEU_EDGE_DRDY2_FALL}, .causes = {45}},
    {.name = "SPI driver error", .fault = {.kind = SIM_FAULT_SPI_ERROR, .param_u8 = NEU_HAL_ERR_SPI}, .causes = {30}},
    {.name = "power bit of the expansion", .fault = {.kind = SIM_FAULT_GPIO2_PG_LOW, .chip_mask = 2, .duration_ticks = 100 * MS}, .causes = {5}},
    {.name = "marker line low", .fault = {.kind = SIM_FAULT_MARKER_LOW, .chip_mask = 3, .duration_ticks = 100 * MS}},
    {.name = "wrong bit in a channel", .fault = {.kind = SIM_FAULT_BIT_FLIP, .chip_mask = 1, .param_u32 = 9, .param_u8 = 3}, .wrong_data = true},
    {.name = "old data twice", .fault = {.kind = SIM_FAULT_STALE_DATA, .chip_mask = 1, .param_u32 = 2}, .wrong_data = true},
};

static void one_fault(const fault_case_t *k)
{
    setup(2, 0, 0);
    command("START");
    (void)run(100, -1);
    sim_fault_t fault = k->fault;
    fault.at_ticks = board.now_ticks + random_below(12u * MS);
    EXPECT(sim_board_schedule_fault(&board, &fault), "%s", k->name);
    (void)run(60, -1);
    if (k->causes[0] == 0u) {
        EXPECT(seen.ends == 0u && core.state == NEU_STATE_RUNNING, "%s ended the recording, cause %u", k->name, seen.end.cause);
    } else {
        EXPECT(seen.ends == 1u && seen.end.cause != 0u && memchr(k->causes, seen.end.cause, sizeof(k->causes)) != NULL,
               "%s: %u ends, cause %u", k->name, seen.ends, seen.end.cause);
        EXPECT(run(16000, NEU_STATE_RUNNING) == !k->stays_off, "%s: %s afterwards", k->name, neu_state_name(core.state));
        EXPECT(k->stays_off || seen.begins == 2u, "%s: %u recordings", k->name, seen.begins);
    }
    EXPECT((core.stats.edges_lost != 0u) == (k->causes[0] == NEU_FAULT_EDGE_LOST), "%s: %u edges lost counted", k->name,
           (unsigned)core.stats.edges_lost);
    EXPECT((seen.wrong != 0u) == k->wrong_data, "%s: %u wrong values got out", k->name, seen.wrong);
    if (!k->clock_dies) {
        no_violation(k->name);
    }
}

int main(int argc, char **argv)
{
    const unsigned moments = argc > 1 ? (unsigned)atoi(argv[1]) : 100u;
    const unsigned seed = argc > 2 ? (unsigned)atoi(argv[2]) : 1u;
    static const int ppm[][2] = {{40, -50}, {-40, 50}, {0, 50}, {40, 50}};
    s_random = seed * 2654435761u;
    defaults();
    for (unsigned count = 1; count <= 2u; ++count) {
        clean_session(count, 0, 0, 60);
        bench_functions(count);
    }
    floating_miso();
    limits_of_the_supplies();
    supply_fails_during_the_start(moments);
    false_clock_in_every_period();
    for (size_t i = 0; i < sizeof(ppm) / sizeof(ppm[0]); ++i) {
        clean_session(2, ppm[i][0], ppm[i][1], 20);
    }
    for (size_t i = 0; i < sizeof(cases) / sizeof(cases[0]); ++i) {
        for (unsigned n = 0; n < moments && failures < 20u; ++n) {
            one_fault(&cases[i]);
        }
    }
    printf("%s stack: %u faults at %u moments each, seed %u\n", failures != 0u ? "FAILED" : "ok    ",
           (unsigned)(sizeof(cases) / sizeof(cases[0])), moments, seed);
    return failures != 0u;
}
