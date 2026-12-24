/* Registers, pins, protocol, commands and queues. */
#include "check.h"
#include "neu_core.h"
#include "neu_pins.h"

#include <pthread.h>
#include <sched.h>
#include <stdlib.h>
#include <string.h>

/* ---- P1: pins against contract/wiring_table.csv ---- */

static void test_pins(void)
{
    static const struct { const char *net; int gpio; } pins[] = {
        {"HOST_SPI_SCLK", NEU_GPIO_SCLK}, {"HOST_SPI_MOSI", NEU_GPIO_MOSI}, {"HOST_SPI_MISO", NEU_GPIO_MISO},
        {"HOST_ADS_CS1_N", NEU_GPIO_CS1_N}, {"HOST_ADS_DRDY_N", NEU_GPIO_DRDY1_N},
        {"HOST_ADS_RESET_N", NEU_GPIO_RESET_N}, {"HOST_ADS_START", NEU_GPIO_START},
        {"HOST_ADS_PWDN_N", NEU_GPIO_PWDN_N}, {"IF_EN", NEU_GPIO_IF_EN}, {"HOST_ADS_CS2_N", NEU_GPIO_CS2_N},
        {"HOST_ADS_DRDY2_N", NEU_GPIO_DRDY2_N}, {"HOST_RUN_OK", NEU_GPIO_RUN_OK},
    };
    FILE *file = fopen("wiring_table.csv", "r");
    CHECK(file != NULL);
    if (file == NULL) {
        return;
    }
    char line[512];
    unsigned found = 0;
    while (fgets(line, sizeof(line), file) != NULL) {
        for (size_t i = 0; i < sizeof(pins) / sizeof(pins[0]); ++i) {
            char net[40], gpio[16];
            (void)snprintf(net, sizeof(net), ",%s,", pins[i].net);
            (void)snprintf(gpio, sizeof(gpio), ",GPIO%d,", pins[i].gpio);
            if (strstr(line, net) != NULL) {
                CHECK(strstr(line, gpio) != NULL);
                ++found;
            }
        }
    }
    fclose(file);
    EQUAL(found, 12);
}

/* ---- S4, B1: the guard, over every possible write ---- */

void test_regs(void)
{
    test_pins();
    for (unsigned slot = 0; slot < 4u; ++slot) {
        for (unsigned bias = 0; bias < 256u; ++bias) {
            const bool on = slot == 1u && (bias <= 3u || bias == 6u);
            unsigned allowed = 0;
            for (unsigned a = 0; a < 256u; ++a) {
                for (unsigned v = 0; v < 256u; ++v) {
                    if (!neu_register_allowed((uint8_t)slot, (uint8_t)a, (uint8_t)v, (uint8_t)bias)) {
                        continue;
                    }
                    ++allowed;
                    CHECK(slot == 1u || slot == 2u);
                    CHECK(a != 0x00u && a != 0x0Bu && a != 0x0Cu && a != 0x12u && a != 0x13u && a != 0x14u && a < 0x18u);
                    CHECK(a != 1u || v == 0x96u);
                    CHECK(a != 3u || v == 0xE8u || (on && v == 0xECu));
                    CHECK((a != 0x0Du && a != 0x0Eu) || v == 0u || (on && v == (1u << bias) - 1u));
                    CHECK((a != 4u && (a < 0x0Fu || a > 0x11u) && a < 0x15u) || v == 0u);
                    if (a >= 5u && a <= 10u) {
                        CHECK((v & 8u) == 0u && (v & 0x70u) != 0x70u && (v & 7u) != 2u && (v & 7u) != 6u && (v & 7u) != 7u);
                    }
                }
            }
            /* 6 channels x (7 gains x 3 inputs + 7 powered down + 2) + 12 single values */
            const unsigned channels = 6u * (7u * 3u + 7u + 2u);
            const unsigned fixed = 1u + 2u + 1u + 1u + 2u + 3u + 3u;
            EQUAL(allowed, slot == 1u || slot == 2u
                               ? channels + fixed + (on ? (bias == 0u ? 1u : 3u) : 0u) : 0u);
        }
        }
    /* Every image passes the guard, and the input registers are right. */
    static const uint8_t gains[] = {1, 2, 4, 6, 8, 12, 24};
    static const uint8_t biases[] = {NEU_BIAS_OFF, 0, 1, 2, 3, 6};
    for (uint8_t slot = 1; slot <= 2u; ++slot) {
        for (unsigned b = 0; b < 6u; ++b) {
            for (unsigned m = 0; m < NEU_MODE_COUNT; ++m) {
                for (unsigned g = 0; g < 7u; ++g) {
                    const neu_input_t input = {(neu_mode_t)m, gains[g]};
                    EQUAL(neu_input_valid(input), m < 3u || g == 0u);
                    uint8_t image[24];
                    neu_register_image(slot, input, biases[b], image);
                    for (uint8_t a = 1; a < 24u; ++a) {
                        if (a != 0x0Bu && a != 0x0Cu && a != 0x12u && a != 0x13u && a != 0x14u) {
                            CHECK(neu_register_allowed(slot, a, image[a], biases[b]));
                        }
                    }
                }
            }
        }
    }
    uint8_t image[24];
    neu_register_image(1, (neu_input_t){NEU_MODE_NORMAL, 12}, 6, image);
    EQUAL(image[5], 0x50);
    EQUAL(image[3], 0xEC);
    EQUAL(image[0x0D], 0x3F);
    EQUAL(image[0x14], 0x7F);
    neu_register_image(2, (neu_input_t){NEU_MODE_TEST, 24}, 6, image);
    EQUAL(image[2], 0xD0);
    EQUAL(image[10], 0x65);
    EQUAL(image[3], 0xE8);
    EQUAL(image[0x0D], 0);
    EQUAL(image[0x14], 0xBF);
    /* The test patterns are safe, change every round, and move every bit that may move. */
    uint8_t ones = 0, zeros = 0;
    for (uint32_t r = 0; r < 60u; ++r) {
        for (uint8_t ch = 0; ch < 6u; ++ch) {
            const uint8_t v = neu_test_pattern(r, ch);
            CHECK(neu_register_allowed(1, 5, v, NEU_BIAS_OFF));
            CHECK(v != neu_test_pattern(r + 1u, ch));
            ones |= v;
            zeros |= (uint8_t)~v;
        }
    }
    EQUAL(ones, 0xF7);
    EQUAL(zeros, 0xFF);
}

/* ---- C5: golden packets. The files come from a Python script written from PROTOCOL.md. ---- */

static size_t golden(const char *name, uint8_t *out)
{
    char path[80];
    (void)snprintf(path, sizeof(path), "golden/%s.hex", name);
    FILE *file = fopen(path, "r");
    CHECK(file != NULL);
    if (file == NULL) {
        return 0;
    }
    size_t n = 0;
    unsigned byte;
    while (n < NEU_PACKET_MAX && fscanf(file, "%2x", &byte) == 1) {
        out[n++] = (uint8_t)byte;
    }
    fclose(file);
    return n;
}

typedef struct {
    unsigned count;
    uint8_t type;
    neu_common_t common;
    uint8_t body[NEU_BODY_MAX];
    size_t length;
} found_t;

static void found_packet(void *user, uint8_t type, const neu_common_t *common, const uint8_t *body, size_t length)
{
    found_t *f = user;
    f->count++;
    f->type = type;
    f->common = *common;
    f->length = length;
    memcpy(f->body, body, length);
}

static neu_decoder_t decoder;
static found_t found;

/* Decodes a golden file, encodes it again and compares every byte. */
static void round_trip(const char *name, uint8_t type)
{
    static uint8_t file[NEU_PACKET_MAX], again[NEU_PACKET_MAX], body[NEU_BODY_MAX];
    const size_t length = golden(name, file);
    memset(&found, 0, sizeof(found));
    neu_decoder_init(&decoder);
    neu_decoder_feed(&decoder, file, length, found_packet, &found);
    EQUAL(found.count, 1);
    EQUAL(found.type, type);
    EQUAL(found.common.boot_id, 0x1234ABCD);
    EQUAL(decoder.skipped, 0);
    size_t n = found.length;
    memcpy(body, found.body, n);
    union {
        neu_stats_t stats; neu_config_packet_t config; neu_supply_t supply; neu_state_packet_t state;
        neu_begin_t begin; neu_end_t end; neu_spitest_t spitest;
    } u;
    static neu_sample_t samples[30];
    switch (type) {
#define AGAIN(TYPE, name) case TYPE: CHECK(neu_##name##_decode(found.body, n, &u.name)); \
        CHECK(!neu_##name##_decode(found.body, n - 1u, &u.name)); \
        CHECK(neu_##name##_decode(found.body, n, &u.name)); \
        memset(body, 0xEE, sizeof(body)); EQUAL(neu_##name##_encode(&u.name, body), n); break
    AGAIN(NEU_PKT_STATS, stats);
    AGAIN(NEU_PKT_CONFIG, config);
    AGAIN(NEU_PKT_SUPPLY, supply);
    AGAIN(NEU_PKT_STATE, state);
    AGAIN(NEU_PKT_BEGIN, begin);
    AGAIN(NEU_PKT_END, end);
    AGAIN(NEU_PKT_SPITEST, spitest);
    case NEU_PKT_DATA: {
        const int count = neu_data_decode(&found.common, found.body, n, samples, 30);
        CHECK(count > 0);
        CHECK(neu_data_decode(&found.common, found.body, n - 1u, samples, 30) == -1);
        memset(body, 0xEE, sizeof(body));
        EQUAL(neu_data_encode(samples, (uint8_t)count, body, sizeof(body)), n);
        break;
    }
    default:
        break;
    }
    EQUAL(neu_packet_build(type, &found.common, body, n, again, sizeof(again)), length);
    CHECK(memcmp(file, again, length) == 0);
    /* The values themselves, field by field where a mix-up would hurt most. */
    if (strcmp(name, "stats") == 0) {
        EQUAL(u.stats.samples_read, 101);
        EQUAL(u.stats.samples_discarded, 103);
        EQUAL(u.stats.edges_lost, 104);
        EQUAL(u.stats.samples_lost, 105);
        EQUAL(u.stats.marker_differs, 120);
        EQUAL(u.stats.period_max[1], 320011);
        EQUAL(u.stats.read_end_max, 33000);
    } else if (strcmp(name, "data_two_boards_gap") == 0) {
        EQUAL(samples[1].index, 4);
        EQUAL(samples[2].index, 6);
        EQUAL(samples[2].edge[1] - samples[2].edge[0], 9);
        EQUAL(samples[0].bias, 6);
        EQUAL(samples[0].gain, 24);
        EQUAL(samples[2].raw[1][2], 0x0B);
        EQUAL(neu_code24(&samples[2].raw[1][3]), -6);
    } else if (strcmp(name, "end_invalid") == 0) {
        EQUAL(u.end.flags, NEU_END_ALL_INVALID);
        EQUAL(u.end.cause, NEU_FAULT_RUN_OK_LOW);
        EQUAL(u.end.last_good, NEU_INDEX_NONE);
    } else if (strcmp(name, "supply") == 0) {
        EQUAL(u.supply.board[1].code[4], -5);
        EQUAL(u.supply.board[0].dvdd_mv, 3300);
    }
}

void test_protocol(void)
{
    EQUAL(neu_crc16((const uint8_t *)"123456789", 9), 0x29B1);
    static const struct { const char *name; uint8_t type; } files[] = {
        {"data_one_board", 1}, {"data_two_boards_gap", 1}, {"data_two_boards_full", 1}, {"data_synthetic", 1},
        {"stats", 2}, {"config", 3}, {"reply", 4}, {"hello", 5}, {"supply", 6}, {"state", 7}, {"begin", 8},
        {"end_fault", 9}, {"end_invalid", 9}, {"spitest", 10}, {"log", 11}, {"app", 12},
    };
    for (size_t i = 0; i < sizeof(files) / sizeof(files[0]); ++i) {
        round_trip(files[i].name, files[i].type);
    }
    EQUAL(neu_data_max_frames(1), 30);
    EQUAL(neu_data_max_frames(3), 16);
    EQUAL(neu_data_max_frames(2), 0);

    /* Good packets between garbage, byte by byte and in random pieces. */
    srand(4711);
    static uint8_t packet[NEU_PACKET_MAX], stream[200000];
    const size_t length = golden("data_two_boards_full", packet);
    size_t n = 0;
    unsigned sent = 0;
    while (n + 2500u < sizeof(stream)) {
        for (int k = rand() % 40; k > 0; --k) {
            static const uint8_t mean[] = {0xA5, 0x5A, 4, 1, 0, 16};
            stream[n++] = rand() % 2 != 0 ? (uint8_t)rand() : mean[rand() % 6];
        }
        memcpy(stream + n, packet, length);
        if (rand() % 4 == 0) {
            stream[n + (size_t)rand() % length] ^= (uint8_t)(1u << rand() % 8); /* broken: must not appear */
        } else {
            ++sent;
        }
        n += length;
    }
    memset(stream + n, 0, 1100); /* pushes out what still waits */
    n += 1100;
    memset(&found, 0, sizeof(found));
    neu_decoder_init(&decoder);
    for (size_t at = 0; at < n;) {
        size_t take = 1u + (size_t)rand() % 700u;
        take = take < n - at ? take : n - at;
        neu_decoder_feed(&decoder, stream + at, take, found_packet, &found);
        at += take;
    }
    EQUAL(found.count, sent);
    /* Pure noise finds nothing and does not crash. */
    for (size_t i = 0; i < sizeof(stream); ++i) {
        stream[i] = (uint8_t)rand();
    }
    neu_decoder_feed(&decoder, stream, sizeof(stream), found_packet, &found);
    EQUAL(found.count, sent);

    /* A2: 32-bit capture extended to 64 bits, also across the overflow. */
    EQUAL(neu_extend32(0x1FFFFFFF0ull, 0x00000005u), 0x200000005ull);
    EQUAL(neu_extend32(0x200000005ull, 0xFFFFFFF0u), 0x1FFFFFFF0ull);
    EQUAL(neu_extend32(5, 5), 5);
    EQUAL(neu_extend32(5, 0xFFFFFFFFu), 0);
    for (uint64_t t = 0; t < 80000000ull * 86400ull * 30ull; t += 1234567891ull) {
        EQUAL(neu_extend32(t + 1000000000ull, (uint32_t)t), t);
        EQUAL(neu_extend32(t, (uint32_t)(t + 1000000000ull)), t + 1000000000ull);
    }
}

/* ---- C3: commands ---- */

static neu_parse_t parse(const char *text, neu_command_t *c) { return neu_command_parse(text, strlen(text), c); }

void test_command(void)
{
    neu_command_t c;
    EQUAL(parse("", &c), NEU_PARSE_EMPTY);
    EQUAL(parse("  \r", &c), NEU_PARSE_EMPTY);
    EQUAL(parse("WAKE", &c), NEU_PARSE_OK);
    EQUAL(c.kind, NEU_CMD_WAKE);
    EQUAL(c.number, 0);
    EQUAL(parse("WAKE 2\r", &c), NEU_PARSE_OK);
    EQUAL(c.number, 2);
    EQUAL(parse("MODE TEST 24", &c), NEU_PARSE_OK);
    EQUAL(c.input.mode, NEU_MODE_TEST);
    EQUAL(c.input.gain, 24);
    EQUAL(parse("MODE NORMAL", &c), NEU_PARSE_OK);
    EQUAL(c.input.gain, 12);
    EQUAL(parse("MODE SUPPLY", &c), NEU_PARSE_OK);
    EQUAL(c.input.gain, 1);
    EQUAL(parse("SPITEST", &c), NEU_PARSE_OK);
    EQUAL(c.number, 100000);
    EQUAL(parse("SPITEST ID", &c), NEU_PARSE_OK);
    EQUAL(c.kind, NEU_CMD_SPITEST_ID);
    EQUAL(parse("BIAS ON 6 1234", &c), NEU_PARSE_OK);
    EQUAL(c.pairs, 6);
    EQUAL(c.number, 1234);
    EQUAL(parse("WIFI MODE OFF 60", &c), NEU_PARSE_OK);
    EQUAL(c.wifi, NEU_WIFI_OFF);
    EQUAL(c.number, 60);
    EQUAL(parse("WIFI JOIN \"my \\\"net\\\\\" \"pass word\"", &c), NEU_PARSE_OK);
    CHECK(strcmp(c.name, "my \"net\\") == 0 && strcmp(c.password, "pass word") == 0);

    static const char *const range[] = {
        "WAKE 3", "WAKE 0", "WAKE x", "WAKE 1 1", "MODE", "MODE FOO", "MODE TEST 3", "MODE SUPPLY 12", "MODE TEMP 2",
        "MODE NORMAL 0", "SPITEST 0", "SPITEST 1000001", "SPITEST 99999999999999999999", "SPITEST -1", "BIAS ARM",
        "BIAS ARM 4", "BIAS ARM 5", "BIAS ARM 7", "BIAS ARM 255", "BIAS ARM 256", "BIAS ON 6", "BIAS ON", "START now",
        "HELLO HELLO", "WIFI MODE OFF", "WIFI MODE OFF 9", "WIFI MODE OFF 3601", "WIFI JOIN \"\" \"12345678\"",
        "WIFI JOIN \"a\" \"1234567\"", "WIFI JOIN \"a\" \"12345678", "WIFI JOIN \"a\" 12345678", "SIM START 3",
        "WIFI JOIN \"123456789012345678901234567890123\" \"12345678\"", "WIFI JOIN \"a\"\"12345678\"",
    };
    for (size_t i = 0; i < sizeof(range) / sizeof(range[0]); ++i) {
        EQUAL(parse(range[i], &c), NEU_PARSE_RANGE);
    }
    static const char *const unknown[] = {"wake", "WAKEUP", "SCLK 2000000", "RATE 500", "WREG 3 236", "BIAS", "SIM",
                                          "WIFI", "HEL\tLO", "\x01", "BIAS on 6 1"};
    for (size_t i = 0; i < sizeof(unknown) / sizeof(unknown[0]); ++i) {
        EQUAL(parse(unknown[i], &c), NEU_PARSE_UNKNOWN);
    }
    EQUAL(neu_command_parse("WAKE\0", 5, &c), NEU_PARSE_UNKNOWN);

    /* Lines out of bytes, too long lines, noise. */
    neu_line_t line;
    neu_line_init(&line);
    unsigned lines = 0;
    for (const char *p = "HELLO\r\n\nSTATS\n"; *p != '\0'; ++p) {
        if (neu_line_feed(&line, (uint8_t)*p)) {
            const neu_parse_t got = neu_command_parse(line.text, line.length, &c);
            EQUAL(got, lines == 1u ? NEU_PARSE_EMPTY : NEU_PARSE_OK);
            ++lines;
        }
    }
    EQUAL(lines, 3);
    for (unsigned i = 0; i < 256u; ++i) {
        CHECK(!neu_line_feed(&line, 'A'));
    }
    CHECK(neu_line_feed(&line, '\n'));
    EQUAL(neu_command_parse(line.text, line.length, &c), NEU_PARSE_UNKNOWN);
    CHECK(!neu_line_feed(&line, 'S'));
    EQUAL(line.length, 1);
    /* 255 bytes are allowed with LF and with CR LF, but nothing else after them. */
    static const struct { const char *end; bool good; } ends[] = {
        {"\n", true}, {"\r\n", true}, {"\r\r\n", false}, {"\rX\n", false}, {"X\n", false}, {"X\r\n", false},
    };
    for (size_t i = 0; i < sizeof(ends) / sizeof(ends[0]); ++i) {
        neu_line_init(&line);
        for (unsigned k = 0; k < NEU_LINE_MAX; ++k) {
            CHECK(!neu_line_feed(&line, 'A'));
        }
        bool complete = false;
        for (const char *p = ends[i].end; *p != '\0'; ++p) {
            complete = neu_line_feed(&line, (uint8_t)*p);
        }
        CHECK(complete);
        EQUAL(line.length, ends[i].good ? NEU_LINE_MAX : 1u);
    }
    neu_line_init(&line);
    srand(99);
    for (unsigned i = 0; i < 2000000u; ++i) {
        const uint8_t byte = rand() % 30 == 0 ? '\n' : (uint8_t)rand();
        if (neu_line_feed(&line, byte)) {
            CHECK(line.length <= NEU_LINE_MAX);
            (void)neu_command_parse(line.text, line.length, &c);
        }
    }
}

/* ---- A8: queues ---- */

static neu_stream_t stream;
static neu_sample_t storage[64];
static uint8_t packet[NEU_PACKET_MAX];

static neu_sample_t sample(uint32_t index, uint16_t epoch)
{
    neu_sample_t s;
    memset(&s, 0, sizeof(s));
    s.index = index;
    s.epoch = epoch;
    s.session = 1;
    s.boards = 3;
    s.gain = 12;
    return s;
}

#define THREAD_SAMPLES 200000u
static void *writer(void *unused)
{
    (void)unused;
    for (uint32_t i = 0; i < THREAD_SAMPLES; ++i) {
        const neu_sample_t s = sample(i, 0);
        while (!neu_stream_put_sample(&stream, &s)) {
            sched_yield();
        }
        if (i % 97u == 0u) {
            while (!neu_stream_put_note(&stream, NEU_PKT_LOG, 0, 1, 0, &i, sizeof(i))) {
                sched_yield();
            }
        }
    }
    return NULL;
}

void test_stream(void)
{
    CHECK(!neu_stream_init(&stream, storage, 0, 1));
    CHECK(!neu_stream_init(&stream, storage, 15, 1));
    CHECK(!neu_stream_init(&stream, NULL, 64, 1));
    CHECK(neu_stream_init(&stream, storage, 64, 1));
    /* The counters of the queue run over in this test. */
    atomic_store(&stream.sample_in, UINT32_MAX - 40u);
    atomic_store(&stream.sample_out, UINT32_MAX - 40u);
    atomic_store(&stream.note_in, UINT32_MAX - 1u);
    atomic_store(&stream.note_out, UINT32_MAX - 1u);

    EQUAL(neu_stream_read(&stream, packet, sizeof(packet), 1), 0);
    for (uint32_t i = 0; i < 70u; ++i) {
        const neu_sample_t s = sample(i, i < 5u ? 0 : 1);
        EQUAL(neu_stream_put_sample(&stream, &s), i < 64u); /* full: refused, never blocked */
        if (i == 2u) {
            CHECK(neu_stream_put_note(&stream, NEU_PKT_LOG, 0, 1, 0, "x", 1));
        }
    }
    EQUAL(stream.depth_max, 64);
    /* 3 samples, the note, 2 of epoch 0, then epoch 1 in packets of 16 */
    static const struct { uint8_t type, count; } expected[] = {{1, 3}, {11, 0}, {1, 2}, {1, 16}, {1, 16}, {1, 16}, {1, 11}};
    for (size_t i = 0; i < sizeof(expected) / sizeof(expected[0]); ++i) {
        const size_t n = neu_stream_read(&stream, packet, sizeof(packet), i == 6u ? 11 : 16);
        CHECK(n != 0u);
        EQUAL(packet[3], expected[i].type);
        EQUAL(packet[6], i); /* packet_seq */
        if (expected[i].type == 1u) {
            EQUAL(packet[24], expected[i].count);
        }
        if (i == 6u) {
            neu_stream_not_sent(&stream, packet, n);
            EQUAL(atomic_load(&stream.unsent), 11);
        }
    }
    EQUAL(neu_stream_depth(&stream), 0);
    const neu_sample_t one = sample(0, 2);
    CHECK(neu_stream_put_sample(&stream, &one));
    EQUAL(neu_stream_read(&stream, packet, sizeof(packet), 10), 0);
    CHECK(neu_stream_read(&stream, packet, sizeof(packet), 1) != 0u);
    EQUAL(neu_stream_read(&stream, packet, NEU_PACKET_MAX - 1u, 1), 0);

    /* Notes: the last slots are kept for the important packets, and every loss is counted. */
    unsigned stored = 0;
    for (unsigned i = 0; i < 100u; ++i) {
        stored += neu_stream_put_note(&stream, NEU_PKT_STATS, 0, 1, 0, "x", 1);
    }
    EQUAL(stored, NEU_NOTE_SLOTS - NEU_NOTE_RESERVED);
    EQUAL(stream.notes_lost, 100u - stored);
    CHECK(neu_stream_put_note(&stream, NEU_PKT_END, 0, 1, 0, "x", 1));
    CHECK(!neu_stream_put_note(&stream, NEU_PKT_END, 0, 1, 0, packet, NEU_NOTE_BODY_MAX + 1u));

    /* Two real threads: nothing lost, nothing out of order. The size is no power of two, and the
     * counters run over on the way. */
    CHECK(neu_stream_init(&stream, storage, 61, 1));
    atomic_store(&stream.sample_in, UINT32_MAX - 1000u);
    atomic_store(&stream.sample_out, UINT32_MAX - 1000u);
    pthread_t thread;
    CHECK(pthread_create(&thread, NULL, writer, NULL) == 0);
    uint32_t next = 0, notes = 0, errors = 0;
    static neu_sample_t got[30];
    while (next < THREAD_SAMPLES || notes < THREAD_SAMPLES / 97u + 1u) {
        const size_t n = neu_stream_read(&stream, packet, sizeof(packet), 1);
        if (n == 0u) {
            sched_yield();
            continue;
        }
        if (packet[3] == NEU_PKT_LOG) {
            uint32_t at;
            memcpy(&at, packet + 22, sizeof(at));
            errors += at != notes * 97u || next != at + 1u; /* exactly after its sample */
            ++notes;
            continue;
        }
        const neu_common_t common = {0};
        const int count = neu_data_decode(&common, packet + 22, n - 24u, got, 30);
        for (int i = 0; i < count; ++i) {
            errors += got[i].index != next++;
        }
        errors += count < 1;
    }
    pthread_join(thread, NULL);
    EQUAL(errors, 0);
}
