/* State machine, sampling and faults, against the scripted board in fake.c. */
#include "check.h"
#include "fake.h"
#include "../components/neuronic_core/src/internal.h" /* only for the guard */

#include <stdlib.h>
#include <string.h>

#define STORE 1024u

/* Everything in one struct: copy it, try something, copy it back. */
typedef struct {
    fake_t fake;
    neu_hal_t hal;
    neu_stream_t stream;
    neu_core_t core;
    neu_sample_t samples[STORE];
} world_t;

static world_t w, saved;
static uint8_t packet[NEU_PACKET_MAX];

/* What the reader has seen. */
static struct {
    uint32_t begins, ends, data_packets, samples, supplies, configs, tests, gaps;
    uint32_t next_index, gap_at, next_seq, seq_jumps, order_errors, synthetic, unmarked;
    neu_begin_t begin;
    neu_end_t end;
    neu_common_t end_common;
    neu_supply_t supply;
    neu_spitest_t test;
    neu_state_packet_t state;
    neu_config_packet_t config[2];
    neu_sample_t last;
    char reply[NEU_NOTE_BODY_MAX + 1];
    char hello[NEU_NOTE_BODY_MAX + 1];
    bool open;
} seen;

static const neu_build_t build = {"0.1.0", "abc1234", "power on", false, false};

static void see(void *user, uint8_t type, const neu_common_t *common, const uint8_t *body, size_t length)
{
    (void)user;
    seen.seq_jumps += common->packet_seq != seen.next_seq;
    seen.next_seq = common->packet_seq + 1u;
    seen.synthetic += (common->flags & NEU_FLAG_SYNTHETIC) != 0u;
    static neu_sample_t s[30];
    switch (type) {
    case NEU_PKT_DATA: {
        const int n = neu_data_decode(common, body, length, s, 30);
        CHECK(n > 0);
        seen.data_packets++;
        seen.order_errors += !seen.open;
        for (int i = 0; i < n; ++i) {
            if (s[i].index != seen.next_index && seen.gaps == 0u) {
                seen.gap_at = seen.next_index;
            }
            seen.gaps += s[i].index - seen.next_index;
            seen.next_index = s[i].index + 1u;
            seen.last = s[i];
            seen.samples++;
        }
        break;
    }
    case NEU_PKT_BEGIN:
        CHECK(neu_begin_decode(body, length, &seen.begin));
        seen.order_errors += seen.open;
        seen.open = true;
        seen.begins++;
        seen.next_index = 0;
        break;
    case NEU_PKT_END:
        CHECK(neu_end_decode(body, length, &seen.end));
        seen.order_errors += !seen.open;
        seen.open = false;
        seen.end_common = *common;
        seen.ends++;
        EQUAL(seen.end.read, seen.end.good + seen.end.discarded);
        break;
    case NEU_PKT_SUPPLY:
        CHECK(neu_supply_decode(body, length, &seen.supply));
        seen.supplies++;
        break;
    case NEU_PKT_CONFIG: {
        neu_config_packet_t c;
        CHECK(neu_config_decode(body, length, &c));
        seen.config[c.slot - 1u] = c;
        seen.configs++;
        break;
    }
    case NEU_PKT_SPITEST:
        CHECK(neu_spitest_decode(body, length, &seen.test));
        seen.tests++;
        break;
    case NEU_PKT_STATE:
        CHECK(neu_state_decode(body, length, &seen.state));
        break;
    case NEU_PKT_REPLY:
        memcpy(seen.reply, body, length);
        seen.reply[length] = '\0';
        break;
    case NEU_PKT_HELLO:
        memcpy(seen.hello, body, length);
        seen.hello[length] = '\0';
        break;
    default:
        break;
    }
}

static neu_decoder_t decoder;

static void read_all(void)
{
    size_t n;
    while ((n = neu_stream_read(&w.stream, packet, sizeof(packet), 1)) != 0u) {
        neu_decoder_feed(&decoder, packet, n, see, NULL);
    }
}

static void setup(unsigned boards)
{
    memset(&w, 0, sizeof(w));
    memset(&seen, 0, sizeof(seen));
    neu_decoder_init(&decoder);
    fake_init(&w.fake, boards);
    w.hal = fake_hal(&w.fake);
    CHECK(neu_stream_init(&w.stream, w.samples, STORE, 77));
    CHECK(neu_core_init(&w.core, &w.hal, &w.stream, &build));
    read_all();
}

static bool app_command(const char *line, bool usb, neu_command_t *app)
{
    seen.reply[0] = '\0';
    const bool result = neu_core_line(&w.core, line, strlen(line), usb, app);
    read_all();
    return result;
}

static const char *command(const char *line)
{
    neu_command_t app;
    (void)app_command(line, true, &app);
    return seen.reply;
}
#define REPLIES(line, text) do { const char *r_ = command(line); ++checks; if (strcmp(r_, text) != 0) { ++failures; \
    printf("FAILED %s:%d  %s -> %s, expected %s\n", __FILE__, __LINE__, line, r_, text); } } while (0)

/* One step, which must come back in time for a watchdog (neu_core.h: 17 ms). */
static void step(void)
{
    const uint64_t begin = w.fake.t;
    neu_core_step(&w.core);
    CHECK(w.fake.t - begin < NEU_MS(17) + NEU_US(w.fake.stall_us));
    read_all();
}

/* Until the state is reached, or the time is over. */
static bool run_to(neu_state_t state, uint32_t ms)
{
    const uint64_t end = w.fake.t + NEU_MS(ms);
    while (w.core.state != state && w.fake.t < end) {
        step();
    }
    return w.core.state == state;
}

static void run_ms(uint32_t ms)
{
    const uint64_t end = w.fake.t + NEU_MS(ms);
    while (w.fake.t < end) {
        step();
    }
}

static void unbroken(int line)
{
    ++checks;
    if (w.fake.broken != 0u) {
        ++failures;
        printf("FAILED test_core.c:%d  board rule broken %lu times: %s\n", line, (unsigned long)w.fake.broken,
               w.fake.broken_text);
    }
    EQUAL(seen.order_errors, 0);
    EQUAL(seen.seq_jumps, 0);
}

static bool pins_safe(void)
{
    const bool *p = w.fake.pin;
    return !p[NEU_PIN_IF_EN] && !p[NEU_PIN_START] && !p[NEU_PIN_RESET_N] && !p[NEU_PIN_PWDN_N] &&
           p[NEU_PIN_CS1_N] && p[NEU_PIN_CS2_N];
}

static void ready_ppm(unsigned boards, int ppm)
{
    setup(boards);
    w.fake.ppm = ppm;
    REPLIES("WAKE", "OK WAKE");
    CHECK(run_to(NEU_STATE_READY, 13000));
}

static void ready(unsigned boards) { ready_ppm(boards, 0); }

static void recording(unsigned boards, uint32_t ms)
{
    ready(boards);
    REPLIES("START", "OK START");
    run_ms(ms);
    EQUAL(w.core.state, NEU_STATE_RUNNING);
}

/* S1 to S5: the start with one and with two boards. */
void test_start(void)
{
    for (unsigned boards = 1; boards <= 2u; ++boards) {
        setup(boards);
        CHECK(pins_safe());
        CHECK(strstr(seen.hello, "\"protocol\":4") != NULL && strstr(seen.hello, "\"hardware_tested\":false") != NULL);
        EQUAL(seen.hello[strlen(seen.hello) - 1u], '}');
        const uint64_t begin = w.fake.t;
        REPLIES("WAKE", "OK WAKE");
        CHECK(run_to(NEU_STATE_READY, 13000));
        /* 250 ms rest, 35 ms, 10 s, 1 s and the supply measurement */
        CHECK(w.fake.t - begin > NEU_MS(11285));
        CHECK(w.fake.t - begin < NEU_MS(11600));
        EQUAL(w.core.boards, boards == 1u ? 1 : 3);
        CHECK(!w.fake.pin[NEU_PIN_START]);
        EQUAL(seen.supplies, 1);
        EQUAL(seen.supply.board[0].avdd_mv, 5000);
        EQUAL(seen.supply.board[0].dvdd_mv, 3300);
        EQUAL(seen.supply.board[1].avdd_mv, boards == 2u ? 5000 : 0);
        EQUAL(seen.supply.outside, 0);
        EQUAL(w.fake.chip[0].reg[1], 0x96);
        EQUAL(w.fake.chip[0].reg[3], 0xE8);
        EQUAL(w.fake.chip[0].reg[5], 0x50);
        EQUAL(seen.configs, boards);
        EQUAL(seen.config[0].registers[5], 0x50);
        if (boards == 2u) {
            EQUAL(seen.config[1].registers[0x14], 0xBF);
        }
        REPLIES("SLEEP", "OK SLEEP");
        CHECK(pins_safe());
        EQUAL(w.core.state, NEU_STATE_OFF);
        unbroken(__LINE__);
    }
    /* Before a planned restart: safe at once, in every state of a normal life. */
    static const neu_state_t states[] = {NEU_STATE_OFF, NEU_STATE_STARTING, NEU_STATE_READY, NEU_STATE_RUNNING};
    for (unsigned i = 0; i < 4u; ++i) {
        setup(2);
        command(i == 0u ? "HELLO" : "WAKE");
        CHECK(run_to(states[i] == NEU_STATE_RUNNING ? NEU_STATE_READY : states[i], 13000));
        run_ms(500);
        if (states[i] == NEU_STATE_RUNNING) {
            command("START");
            run_ms(100);
        }
        EQUAL(w.core.state, states[i]);
        neu_core_emergency_off(&w.core);
        CHECK(pins_safe());
        run_ms(200); /* and it stays so if the restart takes a moment */
        CHECK(pins_safe());
        unbroken(__LINE__);
    }

    setup(1);
    REPLIES("WAKE 2", "OK WAKE");
    CHECK(run_to(NEU_STATE_LOCKED, 13000));
    EQUAL(w.core.last_fault, NEU_FAULT_BOARD_COUNT);
    neu_hal_t broken = w.hal;
    broken.capture_wait = NULL;
    CHECK(!neu_core_init(&w.core, &broken, &w.stream, &build));
}

/* S2, A6b: everything that must stop the start, with its own code and without a new start. */
void test_identity(void)
{
    static const struct { unsigned chip; uint8_t reg, value; neu_fault_t fault; } cases[] = {
        {0, 0x00, 0x00, NEU_FAULT_NO_ANSWER}, {0, 0x00, 0xFF, NEU_FAULT_NO_ANSWER},
        {0, 0x00, 0x3E, NEU_FAULT_WRONG_ID}, {1, 0x00, 0x3C, NEU_FAULT_WRONG_ID}, {1, 0x00, 0xFF, NEU_FAULT_WRONG_ID},
        {0, 0x14, 0xBF, NEU_FAULT_WRONG_SLOT}, {1, 0x14, 0x7F, NEU_FAULT_WRONG_SLOT}, {1, 0x14, 0x3F, NEU_FAULT_WRONG_SLOT},
        {0, 0x14, 0x5F, NEU_FAULT_BOARD_POWER_START}, {1, 0x14, 0x9F, NEU_FAULT_BOARD_POWER_START},
        {0, 0x14, 0x7D, NEU_FAULT_GPIO_NOT_INPUT},
    };
    for (size_t i = 0; i < sizeof(cases) / sizeof(cases[0]); ++i) {
        setup(2);
        w.fake.chip[cases[i].chip].reg[cases[i].reg] = cases[i].value;
        command("WAKE");
        CHECK(run_to(NEU_STATE_LOCKED, 13000));
        EQUAL(w.core.last_fault, cases[i].fault);
        EQUAL(w.fake.raised, 1);
        CHECK(pins_safe());
        unbroken(__LINE__);
    }
    /* A read that is not the same twice. Transfers 1 and 6 are SDATAC. Before each of the four reads
     * of the second chip the base is read, which pulls the line low: 7, 9, 11, 13. */
    for (uint32_t n = 2; n <= 14u; ++n) {
        if (n == 6u) {
            continue;
        }
        setup(2);
        w.fake.flip_at = n;
        command("WAKE");
        CHECK(run_to(NEU_STATE_LOCKED, 13000));
        EQUAL(w.core.last_fault, n > 6u && n % 2u == 1u ? NEU_FAULT_READBACK : NEU_FAULT_ID_UNSTABLE);
    }
    /* A wrong bit because a supply failed just then: RUN_OK falls up to 10 us later (BENCH C6).
     * That is no reason for a person to come: the board starts again by itself. */
    for (uint32_t n = 1; n <= 14u; ++n) {
        setup(2);
        w.fake.flip_at = n;
        command("WAKE");
        if (!run_to(NEU_STATE_LOCKED, 13000)) {
            CHECK(n == 1u || n == 6u); /* SDATAC gives no answer */
            continue;
        }
        const uint64_t last_bit = w.fake.last_clock;
        for (uint32_t us = 1; us <= 10u; ++us) {
            setup(2);
            w.fake.flip_at = n;
            w.fake.fail_at_time = last_bit + NEU_US(us);
            command("WAKE");
            CHECK(!run_to(NEU_STATE_LOCKED, 10800));
            EQUAL(w.core.last_fault, NEU_FAULT_RUN_OK_FELL);
        }
    }
    /* Every register that is written, on each chip: a wrong bit stops the start. */
    for (unsigned chip = 0; chip < 2u; ++chip) {
        for (uint8_t a = 1; a < 0x18u; ++a) {
            if (a == 0x0Bu || a == 0x0Cu || (a >= 0x12u && a <= 0x14u)) {
                continue; /* never written */
            }
            setup(2);
            w.fake.wrong_write_reg = a;
            w.fake.wrong_write_chip = chip;
            command("WAKE");
            CHECK(run_to(NEU_STATE_LOCKED, 13000));
            EQUAL(w.core.last_fault, NEU_FAULT_READBACK);
            CHECK(pins_safe());
        }
    }
    /* Something changed while the board was READY: START and REGDUMP find it. */
    for (unsigned i = 0; i < 6u; ++i) {
        ready(2);
        w.fake.chip[1].reg[i < 2u ? 5 : 0x14] = i < 2u ? 0x05 : i < 4u ? 0x9F : 0xBD;
        command(i % 2u == 0u ? "START" : "REGDUMP");
        EQUAL(w.core.state, NEU_STATE_LOCKED);
        EQUAL(w.core.last_fault, i / 2u == 1u ? NEU_FAULT_BOARD_POWER_START : NEU_FAULT_READBACK);
        EQUAL(seen.begins, 0);
    }
    /* The guard stands between a mistake in the core and the chip. */
    ready(2);
    static const uint8_t bias_states[] = {NEU_BIAS_OFF, 0, 1, 2, 3, 6, 5};
    uint32_t written = 0;
    for (unsigned i = 0; i < 2u * 7u * 24u * 256u; ++i) {
        const uint8_t value = (uint8_t)i, address = (uint8_t)(i / 256u % 24u);
        const unsigned chip = i / 256u / 24u % 2u;
        w.core.bias = bias_states[i / 256u / 48u];
        const uint32_t transfers_before = w.fake.spi_count;
        const bool done = neu_write_registers(&w.core, chip, address, &value, 1);
        EQUAL(w.fake.spi_count - transfers_before, done ? 1 : 0);
        EQUAL(w.core.fault.code, done ? NEU_FAULT_NONE : NEU_FAULT_WRITE_REFUSED);
        w.core.fault = (neu_pending_fault_t){0};
        written += done;
    }
    CHECK(written > 100u);
    unbroken(__LINE__); /* fake.c has its own list of forbidden values */
    /* The marker line moves all the time. */
    setup(2);
    w.fake.marker_moves = true;
    command("WAKE");
    CHECK(run_to(NEU_STATE_READY, 13000));
    command("START");
    run_ms(500);
    EQUAL(w.core.state, NEU_STATE_RUNNING);
    /* The marker line may be low, and every revision of the chip is fine. */
    setup(2);
    w.fake.chip[0].reg[0x14] = 0x6F;
    w.fake.chip[1].reg[0] = 0xDD;
    command("WAKE");
    CHECK(run_to(NEU_STATE_READY, 13000));
    command("START");
    run_ms(500);
    EQUAL(w.core.state, NEU_STATE_RUNNING);
    EQUAL(w.core.stats.marker_differs, w.core.stats.samples_read);
    CHECK(w.core.stats.samples_read > 100u);

    /* Supplies outside the limits, just outside and just inside. 1 mV at AVDD is 932 codes. */
    static const struct { int32_t channel, change; bool good; } supply[] = {
        {0, 336000, true}, {5, 343000, false}, {1, -326000, true}, {4, -333000, false},
        {2, 112000, true}, {3, 117000, false}, {3, -108000, true}, {2, -113000, false},
    };
    for (size_t i = 0; i < sizeof(supply) / sizeof(supply[0]); ++i) {
        setup(2);
        w.fake.chip[1].value[supply[i].channel] = supply[i].change;
        command("WAKE");
        run_ms(12000);
        EQUAL(w.core.state, supply[i].good ? NEU_STATE_READY : NEU_STATE_LOCKED);
        EQUAL(seen.supply.outside, supply[i].good ? 0 : 2);
        EQUAL(w.core.last_fault, supply[i].good ? NEU_FAULT_NONE : NEU_FAULT_SUPPLY_RANGE);
    }
    /* Each channel of each board alone. A mean over the channels would hide it. */
    for (unsigned n = 0; n < 12u; ++n) {
        for (int sign = -1; sign <= 1; sign += 2) {
            setup(2);
            w.fake.chip[n / 6u].value[n % 6u] = sign * (n % 6u == 2u || n % 6u == 3u ? 120000 : 345000);
            command("WAKE");
            run_ms(12000);
            EQUAL(w.core.last_fault, NEU_FAULT_SUPPLY_RANGE);
            EQUAL(seen.supply.outside, 1u << n / 6u);
        }
    }
    /* One wrong bit in each transfer of the start: never READY with a wrong register. */
    ready(2);
    const uint32_t transfers = w.fake.spi_count;
    for (uint32_t n = 1; n <= transfers; ++n) {
        setup(2);
        w.fake.flip_at = n;
        command("WAKE");
        run_ms(12000);
        CHECK(w.core.state == NEU_STATE_READY || pins_safe());
        for (unsigned b = 0; b < 2u && w.core.state == NEU_STATE_READY; ++b) {
            EQUAL(w.fake.chip[b].reg[3], 0xE8);
            EQUAL(w.fake.chip[b].reg[5], 0x50);
        }
        unbroken(__LINE__);
    }
}

/* F2: RUN_OK never comes: three new starts, then off. */
void test_no_board(void)
{
    setup(1);
    w.fake.supplies = false;
    command("WAKE");
    const uint64_t begin = w.fake.t;
    CHECK(run_to(NEU_STATE_LOCKED, 20000));
    EQUAL(w.fake.raised, 4);
    EQUAL(w.core.restarts, 3);
    EQUAL(w.core.last_fault, NEU_FAULT_RUN_OK_TIMEOUT);
    CHECK(w.fake.t - begin >= NEU_MS(4u * 1250u));
    EQUAL(w.fake.spi_count, 0);
    CHECK(pins_safe());
    run_ms(60000);
    EQUAL(w.fake.raised, 4);
    unbroken(__LINE__);

    setup(1);
    w.fake.run_ok_stuck = true;
    command("WAKE");
    CHECK(run_to(NEU_STATE_LOCKED, 1000));
    EQUAL(w.core.last_fault, NEU_FAULT_RUN_OK_STUCK);
    EQUAL(w.fake.raised, 0);

    /* RUN_OK comes 990 ms after IF_EN: still in time. STOP during REST cancels the new start. */
    setup(1);
    w.fake.ready_after = NEU_MS(990);
    command("WAKE");
    CHECK(run_to(NEU_STATE_READY, 14000));
    fake_run_ok_falls(&w.fake);
    CHECK(run_to(NEU_STATE_REST, 5));
    REPLIES("STOP", "OK STOP");
    EQUAL(w.core.state, NEU_STATE_OFF);
    run_ms(2000);
    EQUAL(w.fake.raised, 1);
}

/* SPI_MISO has no pull-down. With one board nobody drives it while CS2 is low. */
void test_one_board(void)
{
    static const uint8_t open[] = {0x00, 0x01, 0x5A, 0x7F, 0x80, 0xFF};
    for (size_t i = 0; i < sizeof(open); ++i) {
        setup(1);
        w.fake.open_miso = open[i];
        REPLIES("WAKE 1", "OK WAKE"); /* the user says it: whatever comes is no second ADC */
        CHECK(run_to(NEU_STATE_READY, 13000));
        EQUAL(w.core.boards, 1);

        setup(1);
        w.fake.open_miso = open[i];
        command("WAKE"); /* nobody says it: only 0 is "no expansion" */
        CHECK(run_to(open[i] == 0u ? NEU_STATE_READY : NEU_STATE_LOCKED, 13000));
        EQUAL(w.core.last_fault, open[i] == 0u ? NEU_FAULT_NONE : NEU_FAULT_WRONG_ID);
        unbroken(__LINE__);
    }
    /* All bytes 0, but DRDY2 is high: a board is there and does not answer. */
    setup(1);
    w.fake.pin[NEU_PIN_DRDY2_N] = true;
    command("WAKE");
    CHECK(run_to(NEU_STATE_LOCKED, 13000));
    EQUAL(w.core.last_fault, NEU_FAULT_WRONG_ID);
    /* "WAKE 1" with two healthy boards is refused, not half used. */
    setup(2);
    command("WAKE 1");
    CHECK(run_to(NEU_STATE_LOCKED, 13000));
    EQUAL(w.core.last_fault, NEU_FAULT_BOARD_COUNT);

    /* A disturbance on the unused DRDY2 does not end a recording. */
    recording(1, 100);
    fake_edge(&w.fake, NEU_EDGE_DRDY2_FALL);
    run_ms(100);
    EQUAL(w.core.state, NEU_STATE_RUNNING);
    REPLIES("STOP", "OK STOP");
    CHECK(run_to(NEU_STATE_READY, 100));
    EQUAL(w.core.last_fault, NEU_FAULT_NONE);
    /* Another controller board or colder crystals after SLEEP: the quiet period is measured again. */
    ready_ppm(1, -80);
    REPLIES("SLEEP", "OK SLEEP");
    w.fake.ppm = 80;
    REPLIES("WAKE", "OK WAKE");
    CHECK(run_to(NEU_STATE_READY, 13000));
    unbroken(__LINE__);
}

/* A1 to A7: a normal recording. */
void test_recording(void)
{
    for (unsigned boards = 1; boards <= 2u; ++boards) {
        for (int ppm = -90; ppm <= 90; ppm += 90) {
            setup(boards);
            w.fake.ppm = ppm;
            command("WAKE");
            CHECK(run_to(NEU_STATE_READY, 13000));
            REPLIES("START", "OK START");
            run_ms(10000);
            EQUAL(w.core.state, NEU_STATE_RUNNING);
            REPLIES("STOP", "OK STOP");
            CHECK(run_to(NEU_STATE_READY, 100));
            CHECK(!w.fake.pin[NEU_PIN_START]);
            EQUAL(seen.begins, 1);
            EQUAL(seen.ends, 1);
            EQUAL(seen.end.cause, 0);
            EQUAL(seen.end.flags, 0);
            EQUAL(seen.end.discarded, 0);
            EQUAL(seen.end.good, seen.samples);
            CHECK(seen.samples >= 2495u && seen.samples <= 2499u);
            EQUAL(seen.gaps, 0);
            EQUAL(seen.synthetic, 0);
            /* Raw bytes unchanged: the board writes the number of the conversion into channel 1. */
            EQUAL(neu_code24(&seen.last.raw[0][3]), (seen.last.index + 1u) * 16u);
            EQUAL(seen.last.raw[0][2], 0x07);
            if (boards == 2u) {
                EQUAL(neu_code24(&seen.last.raw[1][3]), (seen.last.index + 1u) * 16u + 100u);
                EQUAL(seen.last.edge[1] - seen.last.edge[0], 3);
                EQUAL(seen.last.raw[1][2], 0x0B);
            }
            EQUAL(w.core.stats.period_max[0], 320000 + 320000 * ppm / 1000000);
            /* A second recording is a new session. */
            command("START");
            run_ms(200);
            command("STOP");
            run_ms(100);
            EQUAL(seen.end_common.session, 2);
            EQUAL(seen.end_common.epoch, 0);
            unbroken(__LINE__);
        }
    }
    /* STOP at every moment of the first 50 ms, also late: a clean end only if every conversion was
     * read, and never a wrong count. */
    for (uint32_t us = 0; us < 50000u; us += 333u) {
        ready(2);
        command("START");
        const uint64_t end = w.fake.t + NEU_US(us);
        while (w.fake.t < end) {
            neu_core_step(&w.core);
        }
        const uint32_t slept = us * 7u % 12000u;
        const bool sampling = w.fake.chip[0].edges != 0u;
        fake_advance(&w.fake, NEU_US(slept));
        command("STOP");
        const uint64_t limit = w.fake.t + NEU_MS(45);
        while (seen.ends == 0u && w.fake.t < limit) {
            neu_core_step(&w.core);
            read_all();
        }
        EQUAL(seen.ends, 1);
        if (slept < 3000u) {
            EQUAL(seen.end.cause, 0);
        } else if (sampling && slept > 8000u) {
            EQUAL(seen.end.cause, NEU_FAULT_READ_LATE);
        }
        EQUAL(seen.samples, seen.end.good);
        if (seen.end.cause == 0u) {
            EQUAL(seen.end.discarded, 0);
            EQUAL(seen.end.read, w.fake.edges_at_stop);
            CHECK(seen.end.end >= seen.last.edge[0] && seen.end.end - seen.last.edge[0] < NEU_PERIOD_TICKS);
            EQUAL(w.fake.armed, 1u << NEU_EDGE_RUN_OK_FALL);
        }
        unbroken(__LINE__);
    }
    /* SLEEP while recording ends the recording first. */
    recording(2, 300);
    REPLIES("SLEEP", "OK SLEEP");
    CHECK(run_to(NEU_STATE_OFF, 100));
    EQUAL(seen.end.cause, 0);
    EQUAL(seen.end.discarded, 0);
    CHECK(pins_safe());
    unbroken(__LINE__);
}

typedef void (*script_t)(fake_t *f);
static void s_missing(fake_t *f) { f->bad_missing = true; }
static void s_missing_both(fake_t *f) { f->bad_missing = true; f->bad_chip = 2; }
static void s_lost(fake_t *f) { f->bad_lost = true; }
static void s_double(fake_t *f) { f->bad_double = true; }
static void s_lost_clock(fake_t *f) { f->bad_shift = -39; f->bad_chip = 2; }
static void s_added_clock(fake_t *f) { f->bad_shift = 39; f->bad_chip = 2; }
static void s_lost_clock_one(fake_t *f) { f->bad_shift = -39; }
static void s_skew(fake_t *f) { f->bad_shift = 400; }
static void s_late(fake_t *f) { f->bad_shift = 40 * 80; f->bad_chip = 2; }
static void s_early(fake_t *f) { f->bad_shift = -200000; f->bad_chip = 2; }
static void s_prefix(fake_t *f) { f->status_xor[0] = 0x40; }
static void s_slot(fake_t *f) { f->status_xor[2] = 0x0C; }
static void s_power(fake_t *f) { f->status_xor[2] = 0x02; }

/* The bench tests and the error table rely on it: a fault counts in its own counter only, and it
 * names the right board. slot 0: both boards were disturbed. */
static void counted_and_named(const neu_stats_t *before, unsigned slot)
{
    const neu_stats_t *s = &w.core.stats;
    const neu_fault_t f = w.core.last_fault;
    EQUAL(s->edges_missing - before->edges_missing, f == NEU_FAULT_EDGE_MISSING || f == NEU_FAULT_EDGE_SECOND_MISSING);
    EQUAL(s->edges_lost - before->edges_lost, f == NEU_FAULT_EDGE_LOST);
    EQUAL(s->edges_extra - before->edges_extra, f == NEU_FAULT_EDGE_EXTRA);
    EQUAL(s->period_errors - before->period_errors, f == NEU_FAULT_PERIOD);
    EQUAL(s->skew_errors - before->skew_errors, f == NEU_FAULT_SKEW);
    EQUAL(s->status_errors - before->status_errors, f == NEU_FAULT_STATUS_PREFIX || f == NEU_FAULT_STATUS_SLOT);
    EQUAL(s->power_faults - before->power_faults, f == NEU_FAULT_BOARD_POWER);
    if (slot == 0u) {
        return;
    }
    switch (f) {
    case NEU_FAULT_EDGE_SECOND_MISSING:
    case NEU_FAULT_EDGE_EXTRA:
    case NEU_FAULT_BOARD_POWER:
        EQUAL(seen.end.detail, slot);
        break;
    case NEU_FAULT_PERIOD:
        EQUAL(seen.end.detail >> 24, slot);
        break;
    case NEU_FAULT_STATUS_PREFIX:
    case NEU_FAULT_STATUS_SLOT:
        EQUAL(seen.end.detail >> 8, slot);
        break;
    default:
        break;
    }
}

/* A3, A4, A6b, A7, F2: every disturbance stops the recording, and the samples of the last 20 ms
 * are thrown away. */
void test_disturbances(void)
{
    static const struct { const char *name; script_t script; neu_fault_t one, two; } cases[] = {
        {"missing", s_missing, NEU_FAULT_EDGE_MISSING, NEU_FAULT_EDGE_SECOND_MISSING},
        {"missing both", s_missing_both, NEU_FAULT_EDGE_MISSING, NEU_FAULT_EDGE_MISSING},
        {"lost in the capture", s_lost, NEU_FAULT_EDGE_LOST, NEU_FAULT_EDGE_LOST},
        {"double", s_double, NEU_FAULT_EDGE_EXTRA, NEU_FAULT_EDGE_EXTRA},
        {"lost clock", s_lost_clock, NEU_FAULT_PERIOD, NEU_FAULT_PERIOD},
        {"added clock", s_added_clock, NEU_FAULT_PERIOD, NEU_FAULT_PERIOD},
        {"lost clock on one", s_lost_clock_one, NEU_FAULT_PERIOD, NEU_FAULT_PERIOD},
        {"skew", s_skew, NEU_FAULT_PERIOD, NEU_FAULT_PERIOD},
        {"late", s_late, NEU_FAULT_PERIOD, NEU_FAULT_PERIOD},
        {"early", s_early, NEU_FAULT_EDGE_EXTRA, NEU_FAULT_EDGE_EXTRA},
        {"prefix", s_prefix, NEU_FAULT_STATUS_PREFIX, NEU_FAULT_STATUS_PREFIX},
        {"slot", s_slot, NEU_FAULT_STATUS_SLOT, NEU_FAULT_STATUS_SLOT},
        {"power", s_power, NEU_FAULT_BOARD_POWER, NEU_FAULT_BOARD_POWER},
    };
    static const uint32_t moments[] = {2, 3, 4, 20, 100}; /* number of the disturbed edge */
    /* With the worst crystals too: they could hide a lost clock, 29 - 39 = -10 ticks. */
    for (unsigned run = 0; run < 6u; ++run) {
        const unsigned boards = run % 2u + 1u;
        const int ppm = 90 * ((int)(run / 2u) - 1);
        ready_ppm(boards, ppm);
        saved = w;
        for (size_t i = 0; i < sizeof(cases) / sizeof(cases[0]); ++i) {
            for (unsigned chip = 0; chip < boards; ++chip) {
                for (unsigned m = 0; m < 5u; ++m) {
                    w = saved;
                    memset(&seen, 0, sizeof(seen));
                    seen.next_seq = w.stream.packet_seq;
                    w.fake.bad_edge = moments[m];
                    w.fake.bad_chip = chip;
                    cases[i].script(&w.fake);
                    command("START");
                    CHECK(run_to(NEU_STATE_REST, 1000));
                    counted_and_named(&saved.core.stats, w.fake.bad_chip == 2u ? 0u : chip + 1u);
                    const neu_fault_t expected = boards == 1u ? cases[i].one : cases[i].two;
                    if (w.core.last_fault != expected || w.core.state != NEU_STATE_REST) {
                        printf("  case \"%s\", boards %u, ppm %d, chip %u, edge %u\n", cases[i].name, boards, ppm, chip,
                               moments[m]);
                    }
                    EQUAL(w.core.last_fault, expected);
                    EQUAL(seen.ends, 1);
                    EQUAL(seen.end.cause, expected);
                    EQUAL(seen.end.flags, 0);
                    EQUAL(seen.samples, seen.end.good);
                    /* No good sample is younger than 16.05 ms at the disturbed edge. */
                    CHECK(seen.end.good + 5u <= moments[m] || seen.end.good == 0u);
                    CHECK(seen.end.good + 7u >= moments[m]);
                    EQUAL(w.core.stats.samples_discarded, seen.end.discarded);
                    CHECK(pins_safe());
                    EQUAL(w.fake.broken, 0);
                }
            }
        }
    }
    /* One false clock in every period: 122 ppm. Both periods are inside the wide limit, so only the
     * quiet period of the start shows it, and at once. */
    for (int sign = -1; sign <= 1; sign += 2) {
        for (unsigned boards = 1; boards <= 2u; ++boards) {
            ready_ppm(boards, sign * 90);
            w.fake.ppm = sign * -32;
            command("START");
            CHECK(run_to(NEU_STATE_REST, 1000));
            EQUAL(w.core.last_fault, NEU_FAULT_PERIOD);
            EQUAL(seen.samples, 0);
            EQUAL(seen.end.read, 1);
        }
    }
    /* The crystals may drift 30 ppm against each other while the boards get warm. */
    for (int sign = -1; sign <= 1; sign += 2) {
        ready_ppm(2, sign * 60);
        w.fake.ppm = sign * 90;
        command("START");
        run_ms(1000);
        EQUAL(w.core.state, NEU_STATE_RUNNING);
        ready_ppm(2, sign * 60);
        w.fake.ppm = sign * 30;
        command("START");
        run_ms(1000);
        EQUAL(w.core.state, NEU_STATE_RUNNING);
    }
    /* A clock that is lost or added between the quiet edges: the start stops. */
    for (unsigned n = 2; n <= NEU_SUPPLY_SKIP; ++n) {
        for (int sign = -1; sign <= 1; sign += 2) {
            setup(2);
            w.fake.ppm = sign * -90; /* hides it from the wide limit */
            w.fake.bad_edge = n;
            w.fake.bad_chip = 1;
            w.fake.bad_shift = sign * 39;
            command("WAKE");
            CHECK(!run_to(NEU_STATE_READY, 11600));
            EQUAL(w.core.last_fault, NEU_FAULT_PERIOD);
            EQUAL(w.core.stats.period_errors, 1);
        }
    }

    /* The first edge: 50 us of tolerance against START. */
    for (int us = -75; us <= 75; us += 30) {
        ready(2);
        w.fake.bad_edge = 1;
        w.fake.bad_chip = 2;
        w.fake.bad_shift = us * 80;
        command("START");
        run_ms(100);
        EQUAL(w.core.last_fault, us < -50 ? NEU_FAULT_EDGE_EXTRA : us > 50 ? NEU_FAULT_EDGE_MISSING : NEU_FAULT_NONE);
        EQUAL(w.core.stats.edges_extra, us < -50);
        EQUAL(w.core.stats.edges_missing, us > 50);
    }

    /* Skew: 118 ticks are allowed, 119 are not. */
    for (int32_t skew = 116; skew <= 121; ++skew) {
        for (int sign = -1; sign <= 1; sign += 2) {
            setup(2);
            w.fake.skew = sign * skew;
            command("WAKE");
            run_ms(12000);
            EQUAL(w.core.state == NEU_STATE_READY, skew <= 118);
            if (skew > 118) {
                EQUAL(w.core.last_fault, NEU_FAULT_SKEW);
                EQUAL(w.core.stats.skew_errors, 1);
            }
        }
    }
    /* The board stops for ever: EDGE_AFTER_STOP is found when START does nothing. */
    recording(1, 200);
    w.fake.start_stuck = true;
    command("STOP");
    CHECK(run_to(NEU_STATE_REST, 100));
    EQUAL(w.core.last_fault, NEU_FAULT_EDGE_AFTER_STOP);
    EQUAL(seen.end.detail, 1);
    unbroken(__LINE__);
}

/* A3, A8: the task is too slow. */
void test_slow_task(void)
{
    ready(2);
    const uint32_t count = w.fake.spi_count;
    saved = w;
    for (uint32_t us = 100; us < 30000u; us += 217u) {
        for (uint32_t which = 0; which < 2u; ++which) {
            w = saved;
            memset(&seen, 0, sizeof(seen));
            seen.next_seq = w.stream.packet_seq;
            /* 2 transfers verify, 2 RDATAC, then 2 per sample */
            w.fake.stall_at = count + 5u + 40u + which;
            w.fake.stall_us = us;
            command("START");
            run_ms(300);
            /* The read must end 3 us before the next edge at 4000 us */
            if (us < 3400u) {
                EQUAL(w.core.state, NEU_STATE_RUNNING);
            } else if (us > 3900u) {
                CHECK(w.core.state != NEU_STATE_RUNNING);
                CHECK(w.core.last_fault == NEU_FAULT_READ_LATE);
                EQUAL(seen.end.good, seen.samples);
                CHECK(seen.end.good <= 20u);
            }
        }
    }
    /* Asleep between two steps: short is fine, long ends the recording. */
    for (uint32_t us = 0; us < 12000u; us += 173u) {
        w = saved;
        memset(&seen, 0, sizeof(seen));
        seen.next_seq = w.stream.packet_seq;
        command("START");
        run_ms(100);
        fake_advance(&w.fake, NEU_US(us));
        run_ms(100);
        if (us < 3000u) {
            EQUAL(w.core.state, NEU_STATE_RUNNING);
        } else if (us > 8000u) {
            EQUAL(w.core.last_fault, NEU_FAULT_READ_LATE);
        }
        EQUAL(w.fake.broken, 0);
    }
    /* Asleep at any place after STOP: before START is low, samples get lost, and END says so. After
     * that no good sample is thrown away. */
    recording(2, 100);
    const uint64_t calls = w.fake.call;
    unsigned clean = 0;
    saved = w;
    for (uint64_t n = 1; n < 400u; ++n) {
        w = saved;
        memset(&seen, 0, sizeof(seen));
        seen.next_seq = w.stream.packet_seq;
        w.fake.sleep_at_call = calls + n;
        w.fake.stall_us = 16000;
        command("STOP");
        const uint64_t limit = w.fake.t + NEU_MS(60);
        while (seen.ends == 0u && w.fake.t < limit) {
            neu_core_step(&w.core);
            read_all();
        }
        EQUAL(seen.ends, 1);
        EQUAL(seen.end.cause != 0u, w.fake.start_when_asleep);
        if (seen.end.cause == 0u) {
            EQUAL(seen.end.discarded, 0);
            EQUAL(seen.end.read, w.fake.edges_at_stop);
            ++clean;
        }
        EQUAL(w.fake.broken, 0);
    }
    CHECK(clean > 20u);
    CHECK(w.fake.call < calls + 400u); /* the loop went over the whole stop */

    /* One edge lost in the capture while the task slept, so the next one is there already. */
    recording(1, 100);
    w.fake.bad_edge = w.fake.chip[0].edges + 1u;
    w.fake.bad_lost = true;
    fake_advance(&w.fake, NEU_MS(9));
    CHECK(run_to(NEU_STATE_REST, 10));
    EQUAL(w.core.last_fault, NEU_FAULT_EDGE_LOST);
    EQUAL(w.core.stats.edges_lost, 1);
    EQUAL(w.core.stats.edges_missing, 0);

    ready(1); /* the same with the very first edge */
    w.fake.bad_edge = 1;
    w.fake.bad_lost = true;
    command("START");
    fake_advance(&w.fake, NEU_MS(21));
    CHECK(run_to(NEU_STATE_REST, 10));
    EQUAL(w.core.last_fault, NEU_FAULT_EDGE_LOST);
    EQUAL(w.core.stats.edges_lost, 1);

    /* Both edges never came, and the task slept over the next ones: it still finds the hole. */
    for (unsigned first = 0; first < 2u; ++first) {
        if (first == 0u) {
            recording(2, 100);
        } else {
            ready(2);
        }
        w.fake.bad_edge = w.fake.chip[0].edges + 1u;
        w.fake.bad_chip = 2;
        w.fake.bad_missing = true;
        if (first == 0u) {
            fake_advance(&w.fake, NEU_MS(9));
        } else {
            w.fake.bad_edge = 1;
            command("START");
            fake_advance(&w.fake, NEU_MS(21));
        }
        CHECK(run_to(NEU_STATE_REST, 10));
        EQUAL(w.core.last_fault, NEU_FAULT_EDGE_MISSING);
        EQUAL(seen.end.detail, 1); /* 0 would be: nothing came at all */
        EQUAL(w.core.stats.edges_missing, 1);
        EQUAL(w.core.stats.edges_lost, 0);
    }

    /* Asleep so long that the edge queue runs over. */
    recording(2, 100);
    fake_advance(&w.fake, NEU_MS(800));
    run_ms(5);
    CHECK(w.core.last_fault == NEU_FAULT_EDGE_LOST || w.core.last_fault == NEU_FAULT_READ_LATE);
    EQUAL(w.core.stats.edges_lost != 0u, w.core.last_fault == NEU_FAULT_EDGE_LOST);
    CHECK(w.core.stats.edges_lost != 0u);
    /* An SPI driver that fails. */
    ready(2);
    w.fake.spi_error_at = w.fake.spi_count + 50u;
    command("START");
    CHECK(run_to(NEU_STATE_REST, 500));
    EQUAL(w.core.last_fault, NEU_FAULT_SPI_ERROR);
    EQUAL(w.core.stats.spi_errors, 1);
}

/* F1, F2: RUN_OK falls before each single HAL call of a complete life. */
void test_run_ok_everywhere(void)
{
    setup(2);
    uint64_t tried = 0, steps = 0, no_edge = 0;
    bool started = false, stopped = false, tested = false, measured = false, asleep = false;
    command("WAKE");
    while (!asleep) {
        const neu_state_t state = w.core.state;
        const neu_step_t step = w.core.step;
        const bool pause = state == NEU_STATE_READY || (state == NEU_STATE_STOPPING) ||
                           (state == NEU_STATE_STARTING &&
                            (step == NEU_STEP_WAIT_VCAP || step == NEU_STEP_WAIT_REFERENCE ||
                             step == NEU_STEP_RUN_OK_STABLE || step == NEU_STEP_PINS));
        /* In pauses all steps are alike: every 8th is enough. Everything else completely. */
        const bool try_it = !pause || steps % 8u == 0u || w.fake.t + NEU_MS(2) > w.core.deadline;
        ++steps;
        saved = w;
        neu_core_step(&w.core);
        const uint64_t calls = w.fake.call - saved.fake.call;
        for (uint64_t n = 1; try_it && n <= calls; ++n) {
            /* 0: normal. 1: the interrupt misses it. 2: the task sleeps 15 ms from this moment on. */
            for (unsigned kind = 0; kind < 3u; ++kind) {
                const unsigned without = kind == 1u;
                w = saved;
                memset(&seen, 0, sizeof(seen));
                seen.next_seq = w.stream.packet_seq;
                seen.open = w.core.rec.active;
                const bool active = w.core.rec.active;
                w.fake.fail_at_call = w.fake.call + n;
                w.fake.fail_no_edge = without != 0u;
                w.fake.fall_sleep_us = kind == 2u ? 15000u : 0u;
                neu_core_step(&w.core);
                const uint64_t fell = w.fake.fell_at;
                const uint64_t sleep = kind == 2u ? NEU_MS(15) : 0u;
                CHECK(fell != 0u);
                /* It must be found within 2 ms, with IF_EN low. Before IF_EN is high RUN_OK is low
                 * anyway, and then the timeout finds it. */
                const bool waiting = state == NEU_STATE_STARTING && (step == NEU_STEP_PINS || step == NEU_STEP_WAIT_RUN_OK);
                for (unsigned k = 0; k < 6u && w.core.state != NEU_STATE_REST; ++k) {
                    neu_core_step(&w.core);
                }
                read_all();
                if (!waiting && state != NEU_STATE_REST && state != NEU_STATE_OFF && state != NEU_STATE_LOCKED) {
                    EQUAL(w.core.state, NEU_STATE_REST);
                    /* With the edge: at once. Without it the core sees RUN_OK low after its next wait,
                     * and the longest wait is the one for the first conversion, 16 ms. */
                    CHECK(w.fake.t - fell - sleep < (without == 0u ? NEU_MS(2) : NEU_US(16500)));
                    EQUAL(w.core.last_fault, without != 0u ? NEU_FAULT_RUN_OK_LOW : NEU_FAULT_RUN_OK_FELL);
                    CHECK(pins_safe());
                }
                if (w.fake.broken != 0u) {
                    printf("  state %s step %d call %llu\n", neu_state_name(state), step, (unsigned long long)n);
                }
                EQUAL(w.fake.broken, 0);
                EQUAL(seen.order_errors, 0);
                if (active || seen.begins != 0u) {
                    /* Either ended by the fault, or it had ended properly just before. */
                    EQUAL(seen.ends, 1);
                    if (seen.end.cause != 0u) {
                        EQUAL((seen.end.flags & NEU_END_ALL_INVALID) != 0u, without != 0u);
                        if (without == 0u) {
                            EQUAL(seen.end.end, fell);
                        }
                    }
                    if (seen.samples != 0u && seen.end.good != 0u) {
                        CHECK(seen.last.edge[0] + NEU_US(16050) <= fell);
                    }
                }
                ++tried;
                no_edge += without;
                if (failures > 40u) {
                    return;
                }
            }
        }
        w = saved;
        neu_core_step(&w.core);
        /* The life: WAKE, supply measurement, SPI test, recording, stop, sleep. */
        neu_command_t app;
        if (w.core.state == NEU_STATE_READY) {
            const char *line = !measured ? "SUPPLY" : !tested ? "SPITEST 5" : !started ? "START" : "SLEEP";
            if (!measured) { measured = true; } else if (!tested) { tested = true; } else if (!started) { started = true; } else { asleep = true; }
            (void)neu_core_line(&w.core, line, strlen(line), true, &app);
        } else if (w.core.state == NEU_STATE_RUNNING && w.core.rec.next_index == 9u && !stopped) {
            stopped = true;
            (void)neu_core_line(&w.core, "STOP", 4, true, &app);
        }
        /* Empty the queue, so that each trial sees only its own packets. */
        while (neu_stream_read(&w.stream, packet, sizeof(packet), 1) != 0u) {
        }
    }
    EQUAL(w.core.state, NEU_STATE_OFF);
    CHECK(tried > 10000u && no_edge > 5000u);
    printf("  RUN_OK fell at %llu places\n", (unsigned long long)tried);

    /* The same inside the commands, where registers are written. */
    static const char *const lines[] = {"START", "MODE TEST 24", "REGDUMP", "SUPPLY", "SPITEST ID", "BIAS OFF"};
    for (size_t i = 0; i < sizeof(lines) / sizeof(lines[0]); ++i) {
        ready(2);
        saved = w;
        (void)command(lines[i]);
        const uint64_t calls = w.fake.call - saved.fake.call;
        for (uint64_t n = 1; n <= calls; ++n) {
            w = saved;
            memset(&seen, 0, sizeof(seen));
            seen.next_seq = w.stream.packet_seq;
            w.fake.fail_at_call = w.fake.call + n;
            (void)command(lines[i]);
            CHECK(run_to(NEU_STATE_REST, 25));
            CHECK(pins_safe());
            EQUAL(w.fake.broken, 0);
            EQUAL(seen.ends, seen.begins);
        }
    }
}

/* F2: a recording that is interrupted again and again. */
void test_restarts(void)
{
    recording(2, 1000);
    uint32_t ends = 0;
    for (unsigned round = 0; round < 4u; ++round) {
        EQUAL(w.core.state, NEU_STATE_RUNNING);
        fake_run_ok_falls(&w.fake);
        const uint64_t fell = w.fake.t;
        run_ms(10);
        EQUAL(seen.ends, ++ends);
        EQUAL(seen.end.cause, NEU_FAULT_RUN_OK_FELL);
        EQUAL(seen.end.end, fell);
        EQUAL(seen.end_common.session, 1);
        EQUAL(seen.end_common.epoch, round);
        w.fake.supplies = true;
        if (round < 3u) {
            const uint32_t raised = w.fake.raised;
            EQUAL(w.core.state, NEU_STATE_REST);
            for (unsigned n = 0; n < 100000u && w.fake.raised == raised; ++n) {
                neu_core_step(&w.core);
            }
            CHECK(w.fake.t - fell >= NEU_MS(250));
            CHECK(run_to(NEU_STATE_RUNNING, 13000));
            run_ms(1000);
            EQUAL(seen.begins, round + 2u);
            EQUAL(seen.begin.previous_fault, NEU_FAULT_RUN_OK_FELL);
            EQUAL(w.core.restarts, round + 1u);
        }
    }
    EQUAL(w.core.state, NEU_STATE_LOCKED);
    run_ms(30000);
    EQUAL(w.core.state, NEU_STATE_LOCKED);
    EQUAL(seen.begins, 4);
    REPLIES("START", "ERR START STATE");
    REPLIES("WAKE", "OK WAKE");
    CHECK(run_to(NEU_STATE_READY, 13000));
    EQUAL(w.core.restarts, 0);
    unbroken(__LINE__);

    /* RUN_OK falls again during the new start, also at each call of its last step: the recording
     * still comes back. */
    recording(2, 100);
    fake_run_ok_falls(&w.fake);
    run_ms(5);
    w.fake.supplies = true;
    for (unsigned n = 0; n < 100000u && (w.core.state != NEU_STATE_STARTING || w.core.step != NEU_STEP_FINAL_CONFIG); ++n) {
        neu_core_step(&w.core);
    }
    saved = w;
    neu_core_step(&w.core);
    EQUAL(w.core.state, NEU_STATE_RUNNING);
    const uint64_t calls = w.fake.call - saved.fake.call;
    for (uint64_t n = 1; n <= calls; ++n) {
        w = saved;
        w.fake.fail_at_call = w.fake.call + n;
        neu_core_step(&w.core);
        neu_core_step(&w.core);
        EQUAL(w.core.state, NEU_STATE_REST);
        CHECK(w.core.record_when_ready);
    }
    w.fake.supplies = true;
    read_all();
    CHECK(run_to(NEU_STATE_RUNNING, 13000));
    EQUAL(w.core.restarts, 2);

    /* START after a new start of its own counts from 0 again. */
    ready(1);
    fake_run_ok_falls(&w.fake);
    run_ms(5);
    w.fake.supplies = true;
    CHECK(run_to(NEU_STATE_READY, 13000));
    EQUAL(w.core.restarts, 1);
    command("START");
    EQUAL(w.core.restarts, 0);

    /* SLEEP, and RUN_OK falls before the recording has ended: stay off. */
    recording(2, 100);
    command("SLEEP");
    EQUAL(w.core.state, NEU_STATE_STOPPING);
    fake_run_ok_falls(&w.fake);
    run_ms(1000);
    EQUAL(w.core.state, NEU_STATE_OFF);
    EQUAL(seen.end.cause, NEU_FAULT_RUN_OK_FELL);
    EQUAL(w.fake.raised, 1);

    /* Another fault and RUN_OK at the same moment: RUN_OK is the reason. */
    recording(2, 100);
    w.core.fault = (neu_pending_fault_t){NEU_FAULT_PERIOD, 1, w.fake.t, false};
    fake_run_ok_falls(&w.fake);
    neu_core_step(&w.core);
    EQUAL(w.core.last_fault, NEU_FAULT_RUN_OK_FELL);
    /* RUN_OK low without an edge, then the loose wire makes one: the beginning stays unknown. */
    recording(2, 100);
    w.core.fault = (neu_pending_fault_t){NEU_FAULT_RUN_OK_LOW, 0, w.fake.t, true};
    fake_run_ok_falls(&w.fake);
    neu_core_step(&w.core);
    read_all();
    EQUAL(w.core.last_fault, NEU_FAULT_RUN_OK_LOW);
    EQUAL(seen.end.flags, NEU_END_ALL_INVALID);
    /* A fault that began before a sample that is already out: nothing can be trusted. */
    recording(2, 100);
    w.core.fault = (neu_pending_fault_t){NEU_FAULT_PERIOD, 1, w.core.rec.start, false};
    neu_core_step(&w.core);
    read_all();
    EQUAL(seen.end.flags, NEU_END_ALL_INVALID);

    /* The expansion is gone after the fault: no new recording with fewer channels. */
    recording(2, 100);
    fake_run_ok_falls(&w.fake);
    run_ms(5);
    w.fake.supplies = true;
    w.fake.chip[1].fitted = false;
    CHECK(run_to(NEU_STATE_LOCKED, 13000));
    EQUAL(w.core.last_fault, NEU_FAULT_BOARD_COUNT);

    /* A fault after STOP: no new recording. */
    recording(2, 100);
    command("STOP");
    fake_run_ok_falls(&w.fake);
    CHECK(run_to(NEU_STATE_REST, 10));
    CHECK(seen.end.discarded > 0u);
    w.fake.supplies = true;
    CHECK(run_to(NEU_STATE_READY, 13000));
    EQUAL(seen.begins, 1);
}

static void bias(const char *pairs, const char *expected)
{
    char line[40];
    (void)snprintf(line, sizeof(line), "BIAS ARM %s", pairs);
    const char *code = strstr(command(line), "CODE ");
    CHECK(code != NULL);
    (void)snprintf(line, sizeof(line), "BIAS ON %s %s", pairs, code != NULL ? code + 5 : "0");
    REPLIES(line, expected);
}

/* B1 */
void test_bias(void)
{
    static const struct { const char *pairs; uint8_t mask; } sets[] = {{"0", 0}, {"1", 1}, {"2", 3}, {"3", 7}, {"6", 0x3F}};
    ready(2);
    for (unsigned i = 0; i < 5u; ++i) {
        bias(sets[i].pairs, "OK BIAS ON");
        EQUAL(w.fake.chip[0].reg[3], 0xEC);
        EQUAL(w.fake.chip[0].reg[0x0D], sets[i].mask);
        EQUAL(w.fake.chip[0].reg[0x0E], sets[i].mask);
        EQUAL(w.fake.chip[1].reg[3], 0xE8);
        EQUAL(w.fake.chip[1].reg[0x0D], 0);
    }
    REPLIES("SPITEST", "ERR SPITEST BIAS");
    REPLIES("SUPPLY", "ERR SUPPLY BIAS");
    REPLIES("MODE SHORT 24", "OK MODE"); /* keeps BIAS, for G9 */
    EQUAL(w.fake.chip[0].reg[3], 0xEC);
    command("START");
    run_ms(200);
    EQUAL(seen.begin.bias, 6);
    EQUAL(seen.last.bias, 6);
    EQUAL(seen.config[0].registers[3], 0xEC);
    REPLIES("BIAS OFF", "ERR BIAS OFF STATE");
    fake_run_ok_falls(&w.fake);
    run_ms(5);
    w.fake.supplies = true;
    CHECK(run_to(NEU_STATE_RUNNING, 13000));
    run_ms(100);
    EQUAL(w.fake.chip[0].reg[3], 0xE8);
    EQUAL(w.fake.chip[0].reg[0x0D], 0);
    EQUAL(seen.begin.bias, NEU_BIAS_OFF);
    EQUAL(seen.last.bias, NEU_BIAS_OFF);

    /* The two steps. */
    ready(2);
    REPLIES("BIAS ON 6 1234", "ERR BIAS ON CODE");
    char line[40];
    const char *code = strstr(command("BIAS ARM 3"), "CODE ");
    (void)snprintf(line, sizeof(line), "BIAS ON 3 %s", code + 5);
    REPLIES("HELLO", "OK HELLO");
    REPLIES("REGDUMP", "OK REGDUMP"); /* cancels */
    REPLIES(line, "ERR BIAS ON CODE");
    code = strstr(command("BIAS ARM 3"), "CODE ");
    (void)snprintf(line, sizeof(line), "BIAS ON 6 %s", code + 5);
    REPLIES(line, "ERR BIAS ON CODE"); /* other pairs */
    code = strstr(command("BIAS ARM 3"), "CODE ");
    (void)snprintf(line, sizeof(line), "BIAS ON 3 %s", code + 5);
    run_ms(30001);
    REPLIES(line, "ERR BIAS ON CODE"); /* too late */
    code = strstr(command("BIAS ARM 3"), "CODE ");
    (void)snprintf(line, sizeof(line), "BIAS ON 3 %s", code + 5);
    REPLIES("nonsense", "ERR ? UNKNOWN");
    REPLIES(line, "ERR BIAS ON CODE"); /* a wrong line cancels, too */
    code = strstr(command("BIAS ARM 3"), "CODE ");
    (void)snprintf(line, sizeof(line), "BIAS ON 3 %s", code + 5);
    REPLIES("HELLO extra", "ERR HELLO RANGE");
    REPLIES(line, "ERR BIAS ON CODE");
    EQUAL(w.fake.chip[0].reg[3], 0xE8);
    bias("6", "OK BIAS ON");
    REPLIES("BIAS OFF", "OK BIAS OFF");
    EQUAL(w.fake.chip[0].reg[3], 0xE8);
    EQUAL(w.fake.chip[0].reg[0x0E], 0);
    unbroken(__LINE__);
}

/* B2, B3 */
void test_bench(void)
{
    ready(2);
    seen.tests = 0;
    REPLIES("SPITEST 2500", "OK SPITEST");
    REPLIES("START", "ERR START STATE");
    CHECK(run_to(NEU_STATE_READY, 10000));
    EQUAL(seen.tests, 3);
    EQUAL(seen.test.progress, NEU_TEST_FINISHED);
    EQUAL(seen.test.rounds_done, 2500);
    EQUAL(seen.test.wrong_bits[0] + seen.test.wrong_bits[1], 0);
    EQUAL(seen.test.bits[0], 2500u * (22u * 8u - 2u)); /* all but LOFF_STAT, GPIO1 and BIAS_STAT */
    EQUAL(w.fake.chip[1].reg[5], 0x50); /* configuration is back */
    /* One wrong bit in the last byte read, CONFIG4: the second read is good, so it goes on. */
    w.fake.flip_at = w.fake.spi_count + 4u * 700u + 4u;
    command("SPITEST 1000");
    CHECK(run_to(NEU_STATE_READY, 10000));
    EQUAL(seen.test.wrong_bits[1], 1);
    EQUAL(seen.test.wrong_rounds[1], 1);
    EQUAL(seen.test.wrong_bits[0], 0);
    EQUAL(seen.test.first_slot, 2);
    EQUAL(seen.test.first_register, 0x17);
    EQUAL(seen.test.first_round, 700);
    /* Many wrong rounds: the report names the first one, not the last. */
    w.fake.falling_point_bad = true;
    command("SPITEST ID");
    EQUAL(seen.test.wrong_rounds[0] + seen.test.wrong_rounds[1], 200);
    EQUAL(seen.test.first_slot, 1);
    EQUAL(seen.test.first_round, 0);
    w.fake.falling_point_bad = false;
    CHECK(run_to(NEU_STATE_READY, 1000));
    /* A register that really changed stops everything. */
    command("SPITEST");
    run_ms(100);
    w.fake.chip[0].reg[3] = 0xEC;
    CHECK(run_to(NEU_STATE_LOCKED, 100));
    EQUAL(w.core.last_fault, NEU_FAULT_READBACK);
    EQUAL(seen.test.progress, NEU_TEST_FAULT);
    CHECK(pins_safe());

    ready(2);
    const uint64_t begin = w.fake.t;
    command("SPITEST ID"); /* the longest command */
    CHECK(w.fake.t - begin < NEU_MS(20));

    ready(1);
    command("SPITEST 1000000");
    run_ms(500);
    REPLIES("STOP", "OK STOP");
    EQUAL(w.core.state, NEU_STATE_READY);
    EQUAL(seen.test.progress, NEU_TEST_STOPPED);
    EQUAL(w.fake.chip[0].reg[5], 0x50);
    REPLIES("SPITEST ID", "OK SPITEST ID");
    EQUAL(seen.test.id_good[0], 100);
    EQUAL(seen.test.id_good_late[0], 100);
    EQUAL(seen.test.id_good[1], 0);
    EQUAL(w.fake.falling_reads, 100); /* and never before, in the whole start and test */
    w.fake.falling_point_bad = true;
    command("SPITEST ID");
    EQUAL(seen.test.id_good[0], 0);
    EQUAL(seen.test.id_good_late[0], 100);
    EQUAL(seen.test.wrong_bits[0], 100);
    EQUAL(seen.test.wrong_rounds[0], 100);
    w.fake.chip[0].reg[0] ^= 0x02u; /* wrong at both points: one bad round, not two */
    command("SPITEST ID");
    EQUAL(seen.test.wrong_bits[0], 300);
    EQUAL(seen.test.wrong_rounds[0], 100);
    ready(1);
    w.fake.fail_at_call = w.fake.call + 500u;
    command("SPITEST ID");
    EQUAL(seen.test.progress, NEU_TEST_FAULT);
    CHECK(run_to(NEU_STATE_REST, 5));
    EQUAL(w.core.last_fault, NEU_FAULT_RUN_OK_FELL);

    static const struct { const char *line; uint8_t config2, channel; } modes[] = {
        {"MODE SHORT 1", 0xC0, 0x01}, {"MODE TEST 24", 0xD0, 0x65}, {"MODE SUPPLY", 0xC0, 0x03},
        {"MODE TEMP", 0xC0, 0x04}, {"MODE NORMAL 2", 0xC0, 0x10}, {"MODE NORMAL", 0xC0, 0x50},
    };
    ready(2);
    for (size_t i = 0; i < sizeof(modes) / sizeof(modes[0]); ++i) {
        REPLIES(modes[i].line, "OK MODE");
        for (unsigned b = 0; b < 2u; ++b) {
            EQUAL(w.fake.chip[b].reg[2], modes[i].config2);
            EQUAL(w.fake.chip[b].reg[5], modes[i].channel);
            EQUAL(w.fake.chip[b].reg[10], modes[i].channel);
            EQUAL(w.fake.chip[b].reg[11], b == 1u ? 0x61 : 0); /* never written */
        }
    }
    REPLIES("SUPPLY", "OK SUPPLY");
    CHECK(run_to(NEU_STATE_READY, 200));
    EQUAL(seen.supply.reason, 1);
    EQUAL(w.fake.chip[0].reg[5], 0x50);
    unbroken(__LINE__);
    /* The mode chosen while off is used at the next start. */
    setup(1);
    REPLIES("MODE TEST 6", "OK MODE");
    command("WAKE");
    CHECK(run_to(NEU_STATE_READY, 13000));
    EQUAL(w.fake.chip[0].reg[5], 0x35);
}

/* B5 */
void test_sim(void)
{
    setup(0);
    REPLIES("SIM START", "OK SIM START");
    REPLIES("WAKE", "ERR WAKE STATE");
    REPLIES("SIM START", "ERR SIM START STATE");
    run_ms(2000);
    EQUAL(w.core.state, NEU_STATE_SIM);
    const uint32_t before = seen.synthetic;
    CHECK(before > 0u);
    EQUAL(seen.last.boards, 3);
    EQUAL(seen.last.flags, NEU_FLAG_SYNTHETIC);
    CHECK(memcmp(seen.last.raw[0], "SYN", 3) == 0 && memcmp(seen.last.raw[1], "SYN", 3) == 0);
    for (unsigned ch = 1; ch <= 12u; ++ch) {
        const uint32_t p = seen.last.index * ch % 250u;
        const int32_t v = (int32_t)(p < 125u ? p : 250u - p);
        EQUAL(neu_code24(&seen.last.raw[(ch - 1u) / 6u][3u + 3u * ((ch - 1u) % 6u)]), (v - 62) * 18);
    }
    REPLIES("SIM STOP", "OK SIM STOP");
    EQUAL(w.core.state, NEU_STATE_OFF);
    EQUAL(seen.end.good, seen.samples);
    CHECK(seen.samples >= 498u && seen.samples <= 501u);
    EQUAL(seen.gaps, 0);
    EQUAL(w.fake.raised, 0);
    EQUAL(w.fake.spi_count, 0);
    CHECK(pins_safe());
    REPLIES("SIM START 1", "OK SIM START");
    run_ms(100);
    REPLIES("SLEEP", "OK SLEEP");
    EQUAL(seen.end_common.session, 2);
    EQUAL(seen.end_common.flags, NEU_FLAG_SYNTHETIC);
    /* A real start afterwards is not marked. */
    const uint32_t marked = seen.synthetic;
    command("STATS");
    run_ms(2000);
    EQUAL(seen.synthetic, marked);
    unbroken(__LINE__);
}

/* C3: every command in every state, then noise. IF_EN goes high only after WAKE. */
void test_commands(void)
{
    static const char *const lines[] = {
        "HELLO", "STATS", "WAKE", "WAKE 1", "SLEEP", "MODE TEST 1", "START", "STOP", "REGDUMP", "SUPPLY", "SPITEST 3",
        "SPITEST ID", "BIAS ARM 6", "BIAS ON 6 1111", "BIAS OFF", "SIM START", "SIM STOP", "SELFTEST", "REBOOT",
        "WIFI STATUS", "WIFI SHOW", "WIFI AP", "WIFI JOIN \"a\" \"12345678\"", "WIFI MODE OFF 10", "START 1", "rubbish",
    };
    for (unsigned from = 0; from < 10u; ++from) {
        setup(2);
        neu_command_t app;
        if (from == NEU_STATE_SIM) {
            command("SIM START");
        } else if (from != NEU_STATE_OFF) {
            command("WAKE");
            if (from == NEU_STATE_STARTING) {
                run_ms(500);
            } else {
                CHECK(run_to(NEU_STATE_READY, 13000));
            }
            if (from == NEU_STATE_RUNNING || from == NEU_STATE_STOPPING) {
                command("START");
                run_ms(100);
            }
            if (from == NEU_STATE_STOPPING) {
                command("STOP");
            } else if (from == NEU_STATE_TESTING) {
                command("SPITEST");
            } else if (from == NEU_STATE_MEASURING) {
                command("SUPPLY");
            } else if (from == NEU_STATE_REST || from == NEU_STATE_LOCKED) {
                w.core.restarts = from == NEU_STATE_LOCKED ? 3 : 0;
                fake_run_ok_falls(&w.fake);
                run_ms(3);
                w.fake.supplies = true;
            }
        }
        EQUAL(w.core.state, from);
        saved = w;
        for (size_t i = 0; i < sizeof(lines) / sizeof(lines[0]); ++i) {
            w = saved;
            seen.next_seq = w.stream.packet_seq;
            seen.open = w.core.rec.active;
            const uint32_t raised = w.fake.raised;
            const bool mine = app_command(lines[i], true, &app);
            /* Exactly one answer, or a task for the ESP32 part */
            EQUAL(mine, seen.reply[0] == '\0');
            run_ms(400);
            const bool wake = strncmp(lines[i], "WAKE", 4) == 0 && (from == NEU_STATE_OFF || from == NEU_STATE_LOCKED);
            if (from == NEU_STATE_OFF || from == NEU_STATE_LOCKED || from == NEU_STATE_SIM) {
                EQUAL(w.fake.raised - raised, wake ? 1 : 0);
            }
            EQUAL(w.fake.broken, 0);
        }
    }
    setup(2);
    neu_command_t app;
    CHECK(!app_command("WIFI SHOW", false, &app));
    CHECK(strcmp(seen.reply, "ERR WIFI SHOW LINK") == 0);
    CHECK(!app_command("WIFI JOIN \"a\" \"12345678\"", false, &app));
    CHECK(app_command("WIFI MODE BURST 10", false, &app));
    EQUAL(app.kind, NEU_CMD_WIFI_MODE);

    /* Random lines and words, also in the middle of real work. */
    srand(12345);
    for (unsigned i = 0; i < 200000u; ++i) {
        char line[64];
        size_t n = (size_t)rand() % sizeof(line);
        for (size_t k = 0; k < n; ++k) {
            line[k] = (char)rand();
        }
        (void)neu_core_line(&w.core, line, n, rand() % 2 != 0, &app);
        if (i % 16u == 0u) {
            neu_core_step(&w.core);
            read_all();
        }
    }
    EQUAL(w.fake.raised, 0);
    for (unsigned i = 0; i < 30000u; ++i) {
        if (rand() % 20 == 0) {
            const char *line = lines[(size_t)rand() % (sizeof(lines) / sizeof(lines[0]))];
            (void)neu_core_line(&w.core, line, strlen(line), true, &app);
        }
        if (rand() % 3000 == 0) {
            fake_run_ok_falls(&w.fake);
        }
        if (rand() % 500 == 0) {
            w.fake.supplies = true;
        }
        /* Let WAKE get through sometimes. */
        for (unsigned k = 0; k < 40u; ++k) {
            neu_core_step(&w.core);
        }
        read_all();
        EQUAL(w.fake.broken, 0);
        if (failures > 40u) {
            printf("  random commands, step %u\n", i);
            return;
        }
    }
    CHECK(seen.begins > 10u);
    CHECK(seen.begins - seen.ends <= 1u);
}

/* A8, A9, C2: nobody reads, counters near their end, a long recording. */
void test_limits(void)
{
    /* SPEC C4b: the radio is off for 60 s. The queue holds 1024 samples, and these are exactly the
     * first ones of the quiet time. The rest is one counted gap. */
    recording(2, 100);
    CHECK(strstr(seen.hello, "\"queue_seconds\":4,") != NULL);
    const uint32_t quiet_from = seen.next_index;
    uint64_t end = w.fake.t + NEU_MS(60000);
    while (w.fake.t < end) {
        neu_core_step(&w.core);
    }
    EQUAL(w.core.state, NEU_STATE_RUNNING);
    CHECK(w.core.stats.samples_lost > 13900u);
    EQUAL(w.core.stats.samples_unsent, 0);
    run_ms(500);
    EQUAL(seen.gap_at, quiet_from + STORE);
    EQUAL(w.stream.notes_lost, 0);
    EQUAL(seen.gaps, w.core.stats.samples_lost);
    command("STOP");
    run_ms(100);
    EQUAL(seen.end.lost, seen.gaps);
    EQUAL(seen.samples, seen.end.good - seen.end.lost);
    EQUAL(w.core.stats.samples_discarded, 0);
    EQUAL(w.core.stats.edges_lost, 0);

    /* RUN_OK falls in the quiet time: END, BEGIN and CONFIG of the new recording are all there. */
    recording(2, 100);
    const uint32_t configs = seen.configs;
    end = w.fake.t + NEU_MS(60000);
    fake_run_ok_falls(&w.fake);
    neu_core_step(&w.core);
    w.fake.supplies = true;
    while (w.fake.t < end) {
        neu_core_step(&w.core);
    }
    run_ms(500);
    EQUAL(seen.begins, 2);
    EQUAL(seen.ends, 1);
    EQUAL(seen.configs, configs + 2u);
    EQUAL(w.stream.notes_lost, 0);
    EQUAL(seen.order_errors, 0);

    /* The most that can happen while nobody reads: many small packets, and four faults. */
    recording(2, 100);
    const uint32_t configs_before = seen.configs;
    for (unsigned i = 0; i < 2u * NEU_NOTE_SLOTS; ++i) {
        neu_command_t app;
        (void)neu_core_line(&w.core, "HELLO", 5, true, &app);
    }
    for (unsigned round = 0; round < 4u; ++round) {
        fake_run_ok_falls(&w.fake);
        neu_core_step(&w.core);
        w.fake.supplies = true;
        for (unsigned i = 0; i < 100000u && w.core.state != NEU_STATE_RUNNING && w.core.state != NEU_STATE_LOCKED; ++i) {
            neu_core_step(&w.core);
        }
        end = w.fake.t + NEU_MS(100);
        while (w.fake.t < end) {
            neu_core_step(&w.core);
        }
    }
    EQUAL(w.core.state, NEU_STATE_LOCKED);
    CHECK(w.stream.notes_lost != 0u);
    run_ms(100);
    EQUAL(seen.begins, 4);
    EQUAL(seen.ends, 4);
    EQUAL(seen.configs, configs_before + 6u);
    EQUAL(seen.order_errors, 0);

    /* A late report: the supply failed so early that the last released sample is disturbed. */
    for (unsigned late = 0; late < 2u; ++late) {
        recording(2, 200);
        fake_run_ok_falls(&w.fake);
        w.fake.latch_ticks = w.core.rec.last_good_edge + NEU_US(NEU_DISTURBED_US) - late;
        run_ms(5);
        EQUAL(seen.ends, 1);
        EQUAL(seen.end.cause, NEU_FAULT_RUN_OK_FELL);
        EQUAL(seen.end.flags, late != 0u ? NEU_END_ALL_INVALID : 0);
    }

    /* Counters stop at their maximum, and the sample number never starts again at 0. */
    recording(1, 100);
    w.core.stats.samples_read = UINT32_MAX - 2u;
    w.core.stats.samples_good = UINT32_MAX;
    run_ms(100);
    EQUAL(w.core.stats.samples_read, UINT32_MAX);
    EQUAL(w.core.stats.samples_good, UINT32_MAX);
    w.core.rec.next_index = UINT32_MAX - 4u;
    w.core.rec.good = w.core.rec.next_index - w.core.rec.hold_count;
    CHECK(run_to(NEU_STATE_LOCKED, 100));
    EQUAL(w.core.last_fault, NEU_FAULT_INDEX_LIMIT);
    EQUAL(seen.end.cause, NEU_FAULT_INDEX_LIMIT);

    /* Time stamps far beyond 32 bits, and across the overflow of 32 bits. */
    ready(2);
    const uint64_t far = (1ull << 48) - NEU_MS(500);
    const uint64_t move = far - w.fake.t;
    w.fake.t += move;
    w.core.safe_since += move;
    w.core.next_stats += move;
    for (unsigned i = 0; i < 2u; ++i) {
        w.fake.chip[i].last_edge += move;
    }
    w.fake.last_clock += move;
    command("START");
    run_ms(2000);
    EQUAL(w.core.state, NEU_STATE_RUNNING);
    CHECK(seen.last.edge[0] > 1ull << 48);

    /* One simulated hour. The 24 hours belong to the big simulator. */
    recording(2, 3600000);
    command("STOP");
    run_ms(100);
    EQUAL(seen.gaps, 0);
    EQUAL(seen.end.discarded, 0);
    CHECK(seen.end.good >= 899990u && seen.end.good <= 900000u);
    EQUAL(w.core.stats.control_lost, 0);
    unbroken(__LINE__);

    /* HELLO stays valid with strings that are too long or contain quotes. */
    const neu_build_t bad = {"0.1.0-abcdefghijklmnopqrstuvwxyz", "\"git\\\n0123456789012345678901234567890123456789012345", NULL, true, true};
    CHECK(neu_core_init(&w.core, &w.hal, &w.stream, &bad));
    read_all();
    EQUAL(seen.hello[strlen(seen.hello) - 1u], '}');
    CHECK(strchr(seen.hello, '\\') == NULL);
}

