/* The plain C part of the ESP32-S3 layer: queues, client, Wi-Fi decisions, texts.
 * The seed of the random tests is printed. Set NEU_SEED to repeat a run. */
#include "check.h"

#include <pthread.h>
#include <sched.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#include "neu_link.h"
#include "neu_net.h"
#include "neu_protocol.h"
#include "neu_queue.h"

static uint32_t rng;
static uint32_t next_random(void) /* xorshift32 */
{
    rng ^= rng << 13;
    rng ^= rng >> 17;
    rng ^= rng << 5;
    return rng;
}
static void seed(const char *name)
{
    const char *given = getenv("NEU_SEED");
    rng = given != NULL ? (uint32_t)strtoul(given, NULL, 0) : (uint32_t)time(NULL) * 2654435761u;
    rng |= 1u;
    printf("       %s: NEU_SEED=%lu\n", name, (unsigned long)rng);
}

/* ---- Edges ---- */

static neu_edges_t edges;
#define THREAD_EDGES 300000u

static void *edge_writer(void *unused)
{
    (void)unused;
    for (uint32_t i = 0; i < THREAD_EDGES; ++i) {
        (void)neu_edges_put(&edges, (neu_edge_t)(i % 3u), 1000u + i);
        if (i % 64u == 63u) {
            sched_yield();
        }
    }
    return NULL;
}

void test_edges(void)
{
    neu_edge_event_t e;
    memset(&edges, 0, sizeof(edges));
    CHECK(!neu_edges_put(&edges, NEU_EDGE_RUN_OK_FALL, 5)); /* nothing armed: no event, no latch */
    CHECK(!neu_edges_pop(&edges, &e));

    neu_edges_arm(&edges, 7, 100);
    CHECK(!neu_edges_put(&edges, NEU_EDGE_DRDY1_FALL, 99)); /* happened before the arming, came later */
    CHECK(neu_edges_put(&edges, NEU_EDGE_DRDY1_FALL, 100));
    CHECK(neu_edges_put(&edges, NEU_EDGE_RUN_OK_FALL, 101));
    CHECK(neu_edges_put(&edges, NEU_EDGE_DRDY2_FALL, 102));
    /* Arming DRDY again forgets DRDY, but never the fall of RUN_OK. */
    neu_edges_arm(&edges, 3, 200);
    CHECK(neu_edges_put(&edges, NEU_EDGE_DRDY2_FALL, 201));
    CHECK(neu_edges_pop(&edges, &e) && e.source == NEU_EDGE_RUN_OK_FALL && e.ticks == 101);
    CHECK(neu_edges_pop(&edges, &e) && e.source == NEU_EDGE_DRDY2_FALL && e.ticks == 201);
    CHECK(!neu_edges_pop(&edges, &e));
    /* A disarmed source gives nothing, even if the edge already waited. */
    CHECK(neu_edges_put(&edges, NEU_EDGE_RUN_OK_FALL, 300));
    neu_edges_disarm(&edges, 1u << NEU_EDGE_RUN_OK_FALL);
    CHECK(!neu_edges_pop(&edges, &e));
    CHECK(!neu_edges_put(&edges, NEU_EDGE_RUN_OK_FALL, 301));
    CHECK(!neu_edges_put(&edges, NEU_EDGE_COUNT, 301));

    /* Full: the newest is lost and counted per source, until the next arm. */
    neu_edges_arm(&edges, 7, 1000);
    for (uint32_t i = 0; i < NEU_EDGE_SLOTS + 5u; ++i) {
        CHECK(neu_edges_put(&edges, i % 2u != 0u ? NEU_EDGE_DRDY2_FALL : NEU_EDGE_DRDY1_FALL, 1000u + i));
    }
    EQUAL(neu_edges_lost(&edges, NEU_EDGE_DRDY1_FALL), 3);
    EQUAL(neu_edges_lost(&edges, NEU_EDGE_DRDY2_FALL), 2);
    EQUAL(neu_edges_lost(&edges, NEU_EDGE_RUN_OK_FALL), 0);
    for (uint32_t i = 0; i < NEU_EDGE_SLOTS; ++i) {
        CHECK(neu_edges_pop(&edges, &e) && e.ticks == 1000u + i);
    }
    neu_edges_arm(&edges, 1, 2000);
    EQUAL(neu_edges_lost(&edges, NEU_EDGE_DRDY1_FALL), 0);
    EQUAL(neu_edges_lost(&edges, NEU_EDGE_DRDY2_FALL), 2);

    /* Two real threads, and the counters run over: every edge arrives once and in order, or is counted. */
    memset(&edges, 0, sizeof(edges));
    atomic_store(&edges.in, UINT32_MAX - 1000u);
    atomic_store(&edges.out, UINT32_MAX - 1000u);
    neu_edges_arm(&edges, 7, 0);
    pthread_t thread;
    CHECK(pthread_create(&thread, NULL, edge_writer, NULL) == 0);
    uint32_t got = 0, errors = 0;
    uint64_t last = 0;
    bool finished = false;
    for (;;) {
        if (neu_edges_pop(&edges, &e)) {
            errors += e.ticks <= last || (e.ticks - 1000u) % 3u != (uint64_t)e.source;
            last = e.ticks;
            ++got;
        } else if (finished) {
            break;
        } else if (last == 1000u + THREAD_EDGES - 1u ||
                   got + neu_edges_lost(&edges, 0) + neu_edges_lost(&edges, 1) + neu_edges_lost(&edges, 2) == THREAD_EDGES) {
            pthread_join(thread, NULL);
            finished = true;
        } else {
            sched_yield();
        }
    }
    EQUAL(errors, 0);
    EQUAL(got + neu_edges_lost(&edges, 0) + neu_edges_lost(&edges, 1) + neu_edges_lost(&edges, 2), THREAD_EDGES);
}

/* ---- Time ---- */

/* What the capture interrupt does: 32 bits from the hardware, read up to some seconds late. */
void test_time(void)
{
    seed("time");
    for (uint64_t wrap = 1; wrap < 60u; wrap += 7u) {
        const uint64_t at = wrap << 32; /* the 32-bit value becomes 0 here, every 53.7 s */
        for (int64_t edge = -200; edge <= 200; ++edge) {
            static const uint64_t late[] = {0, 1, 150, 80000, 80000u * 1000u * 26u / 1u};
            for (unsigned i = 0; i < sizeof(late) / sizeof(late[0]); ++i) {
                const uint64_t real = at + (uint64_t)edge;
                EQUAL(neu_extend32(real + late[i], (uint32_t)real), real);
            }
            /* The other clock can be read as a moment before the edge. */
            EQUAL(neu_extend32(at + (uint64_t)edge - 16u, (uint32_t)(at + (uint64_t)edge)), at + (uint64_t)edge);
        }
    }
    uint32_t wrong = 0;
    for (unsigned i = 0; i < 200000u; ++i) {
        const uint64_t real = ((uint64_t)(next_random() & 0xFFFFFu) << 32) + next_random();
        wrong += neu_extend32(real + next_random() % (80000u * 26000u), (uint32_t)real) != real;
    }
    EQUAL(wrong, 0);
}

/* ---- Command lines ---- */

static neu_lines_t lines;
#define THREAD_LINES 60000u

static void *line_writer(void *unused)
{
    (void)unused;
    for (uint32_t i = 0; i < THREAD_LINES;) {
        char text[24];
        const int n = snprintf(text, sizeof(text), "line %lu", (unsigned long)i);
        if (neu_lines_put(&lines, text, (size_t)n, i % 3u == 0u)) {
            ++i;
        } else {
            sched_yield();
        }
    }
    return NULL;
}

void test_lines(void)
{
    char text[NEU_LINE_MAX];
    size_t length = 0;
    bool usb = false;
    static char longest[NEU_LINE_MAX + 1u];
    memset(longest, 'x', sizeof(longest));

    memset(&lines, 0, sizeof(lines));
    CHECK(!neu_lines_pop(&lines, text, &length, &usb));
    CHECK(!neu_lines_put(&lines, longest, sizeof(longest), true));
    CHECK(neu_lines_put(&lines, longest, NEU_LINE_MAX, true));
    CHECK(neu_lines_put(&lines, "", 0, false));
    CHECK(neu_lines_put(&lines, "WIFI JOIN \"a\" \"secret12\"", 24, true));
    CHECK(neu_lines_put(&lines, "STOP", 4, false));
    CHECK(neu_lines_full(&lines));
    CHECK(!neu_lines_put(&lines, "HELLO", 5, false)); /* refused, never overwritten */
    CHECK(neu_lines_pop(&lines, text, &length, &usb) && length == NEU_LINE_MAX && usb && text[254] == 'x');
    CHECK(neu_lines_pop(&lines, text, &length, &usb) && length == 0 && !usb);
    CHECK(neu_lines_pop(&lines, text, &length, &usb) && length == 24 && usb && memcmp(text, "WIFI", 4) == 0);
    unsigned left = 0;
    for (size_t i = 0; i + 6u <= sizeof(lines); ++i) {
        left += memcmp((const char *)&lines + i, "secret", 6) == 0;
    }
    EQUAL(left, 0); /* no password stays in the queue */
    CHECK(neu_lines_pop(&lines, text, &length, &usb) && length == 4 && memcmp(text, "STOP", 4) == 0);
    CHECK(!neu_lines_pop(&lines, text, &length, &usb) && !neu_lines_full(&lines));

    pthread_t thread;
    CHECK(pthread_create(&thread, NULL, line_writer, NULL) == 0);
    uint32_t errors = 0;
    for (uint32_t i = 0; i < THREAD_LINES;) {
        if (!neu_lines_pop(&lines, text, &length, &usb)) {
            sched_yield();
            continue;
        }
        char expected[24];
        const int n = snprintf(expected, sizeof(expected), "line %lu", (unsigned long)i);
        errors += length != (size_t)n || memcmp(text, expected, length) != 0 || usb != (i % 3u == 0u);
        ++i;
    }
    pthread_join(thread, NULL);
    EQUAL(errors, 0);

    /* Random bytes through the line splitter and the parser. A second, simple splitter must agree. */
    seed("lines");
    neu_line_t splitter;
    neu_line_init(&splitter);
    static uint8_t plain[1u << 20];
    size_t collected = 0;
    uint32_t complete = 0, wrong = 0, dangerous = 0;
    static const char *const words[] = {"HELLO", "WAKE", "STOP", "WIFI ", "MODE ", "JOIN ", "\"", "\\", "\r\n", "\n", " ", "9"};
    for (uint32_t i = 0; i < 3000000u;) {
        char piece[16];
        size_t n = 1;
        if (next_random() % 4u == 0u) {
            const char *w = words[next_random() % (sizeof(words) / sizeof(words[0]))];
            n = strlen(w);
            memcpy(piece, w, n);
        } else {
            piece[0] = (char)(next_random() >> 24);
        }
        for (size_t k = 0; k < n; ++k, ++i) {
            const uint8_t byte = (uint8_t)piece[k];
            const bool ready = neu_line_feed(&splitter, byte);
            wrong += ready != (byte == '\n');
            if (!ready) {
                if (collected < sizeof(plain)) {
                    plain[collected++] = byte;
                }
                continue;
            }
            if (collected == NEU_LINE_MAX + 1u && plain[NEU_LINE_MAX] == '\r') {
                --collected; /* CR LF after a line of the full length */
            }
            if (collected <= NEU_LINE_MAX) {
                wrong += splitter.length != collected || memcmp(splitter.text, plain, collected) != 0;
            } else {
                wrong += splitter.length != 1u || splitter.text[0] != '\0';
            }
            neu_command_t command;
            const neu_parse_t result = neu_command_parse(splitter.text, splitter.length, &command);
            dangerous += result == NEU_PARSE_OK && (command.kind == NEU_CMD_NONE || command.kind > NEU_CMD_WIFI_MODE);
            collected = 0;
            ++complete;
        }
    }
    EQUAL(wrong, 0);
    EQUAL(dangerous, 0);
    CHECK(complete > 1000u);
}

/* ---- Client ---- */

void test_client(void)
{
    neu_client_t c = {0};
    CHECK(!neu_client_check(&c, false, true, false, 5)); /* nobody there: nobody can die */
    CHECK(neu_client_claim(&c, NEU_LINK_USB, 100));
    CHECK(neu_client_claim(&c, NEU_LINK_USB, 200)); /* the owner may ask again */
    CHECK(!neu_client_claim(&c, NEU_LINK_TCP, 200)); /* a new one never throws out a working one */
    /* Bytes wait but some go out: alive for ever. Also over the overflow of the clock. */
    uint32_t t = UINT32_MAX - 5000u;
    c.moved_ms = t;
    for (unsigned i = 0; i < 100u; ++i, t += 100u) {
        CHECK(!neu_client_check(&c, true, true, i % 20u == 0u, t));
    }
    /* Nothing waits: alive. */
    for (unsigned i = 0; i < 100u; ++i, t += 1000u) {
        CHECK(!neu_client_check(&c, true, false, false, t));
    }
    const uint32_t stuck = t - 1000u;
    CHECK(!neu_client_check(&c, true, true, false, stuck + NEU_USB_STUCK_MS - 1u));
    EQUAL(c.owner, NEU_LINK_USB);
    CHECK(neu_client_check(&c, true, true, false, stuck + NEU_USB_STUCK_MS));
    EQUAL(c.owner, NEU_LINK_NONE);
    CHECK(neu_client_claim(&c, NEU_LINK_TCP, t));
    CHECK(!neu_client_claim(&c, NEU_LINK_USB, t));
    CHECK(!neu_client_check(&c, true, true, false, t + NEU_TCP_STUCK_MS - 1u));
    CHECK(neu_client_check(&c, false, false, false, t + 1u)); /* closed: free at once */
    CHECK(neu_client_claim(&c, NEU_LINK_USB, t + 2u));
}

void test_pattern(void)
{
    const uint64_t ms = 80000u, begin = 77u * ms + 5u;
    neu_pattern_t p = {0};
    char text[120];
    EQUAL(neu_pattern_turn(&p, begin), NEU_SEND_DATA);
    CHECK(!neu_pattern_over(&p, begin));

    neu_pattern_begin(&p, NEU_WIFI_BURST, 3600, begin);
    CHECK(!neu_pattern_over(&p, begin + 3600u * 1000u * ms - 1u));
    CHECK(neu_pattern_over(&p, begin + 3600u * 1000u * ms));
    unsigned fill = 0;
    for (unsigned i = 0; i < 1000u; ++i) {
        fill += neu_pattern_turn(&p, begin + i * ms) == NEU_SEND_FILL;
    }
    EQUAL(fill, 200); /* two bursts of 100 ms per second */

    neu_pattern_begin(&p, NEU_WIFI_IDLE, 10, begin);
    /* The PC program gives up after 5 s without a byte. */
    uint64_t last = begin;
    for (uint64_t t = begin; t < begin + 20000u * ms; t += ms) {
        const neu_send_t turn = neu_pattern_turn(&p, t);
        CHECK(turn != NEU_SEND_FILL);
        if (turn == NEU_SEND_DATA) {
            CHECK(t - last < 2500u * ms);
            last = t;
        }
    }
    neu_pattern_begin(&p, NEU_WIFI_CONTINUOUS, 10, begin);
    EQUAL(neu_pattern_turn(&p, begin + 5000u * ms), NEU_SEND_FILL);
    neu_pattern_begin(&p, NEU_WIFI_OFF, 10, begin);
    EQUAL(neu_pattern_turn(&p, begin + 5000u * ms), NEU_SEND_DATA); /* only over USB */

    neu_pattern_begin(&p, NEU_WIFI_OFF, 60, 1234567890u);
    CHECK(neu_pattern_json(&p, text, sizeof(text)) != 0u);
    CHECK(strcmp(text, "{\"wifi\":{\"mode\":\"off\",\"from_ticks\":1234567890}}") == 0);
    neu_pattern_end(&p, 6034567890u);
    EQUAL(neu_pattern_json(&p, text, sizeof(text)), strlen(text));
    CHECK(strcmp(text, "{\"wifi\":{\"mode\":\"off\",\"from_ticks\":1234567890,\"to_ticks\":6034567890}}") == 0);
    EQUAL(neu_pattern_turn(&p, 6034567890u), NEU_SEND_DATA); /* over: normal again */
    EQUAL(neu_pattern_json(&p, text, 30), 0);
}

/* ---- Wi-Fi ---- */

void test_net(void)
{
    neu_net_t n;
    EQUAL(neu_net_start(&n, false, 1000), NEU_NET_DO_OWN);
    EQUAL(n.state, NEU_NET_OWN);
    neu_net_lost(&n, NEU_NET_PROBLEM_OTHER, 1100); /* late events of the old mode change nothing */
    neu_net_got_address(&n);
    EQUAL(n.state, NEU_NET_OWN);
    EQUAL(neu_net_tick(&n, 1000000), NEU_NET_DO_NOTHING);

    /* Wrong password: tries again every second, own access point after 30 s, and it stays. The
     * clock of 32 bits runs over on the way. */
    uint32_t t = UINT32_MAX - 10000u;
    const uint32_t start = t;
    EQUAL(neu_net_start(&n, true, t), NEU_NET_DO_JOIN);
    unsigned connects = 0;
    neu_net_action_t action = NEU_NET_DO_NOTHING;
    while (action != NEU_NET_DO_OWN && t - start < 100000u) {
        t += 10u;
        if ((t - start) % 1500u == 500u) {
            neu_net_lost(&n, NEU_NET_PROBLEM_PASSWORD, t);
        }
        action = neu_net_tick(&n, t);
        connects += action == NEU_NET_DO_CONNECT;
    }
    EQUAL(t - start, NEU_JOIN_LIMIT_MS);
    CHECK(connects >= 18u && connects <= 20u);
    CHECK(n.state == NEU_NET_OWN && n.fell_back && n.problem == NEU_NET_PROBLEM_PASSWORD);
    CHECK(strcmp(neu_net_problem_text(n.problem), "wrong password") == 0);
    EQUAL(neu_net_tick(&n, t + 1000000u), NEU_NET_DO_NOTHING);

    /* Connected, but the router gives no address. */
    EQUAL(neu_net_start(&n, true, 0), NEU_NET_DO_JOIN);
    EQUAL(neu_net_tick(&n, NEU_JOIN_LIMIT_MS - 1u), NEU_NET_DO_NOTHING);
    EQUAL(neu_net_tick(&n, NEU_JOIN_LIMIT_MS), NEU_NET_DO_OWN);
    EQUAL(n.problem, NEU_NET_PROBLEM_OTHER);

    /* Joined for hours, then the network disappears for 59 s and for 60 s. */
    EQUAL(neu_net_start(&n, true, 0), NEU_NET_DO_JOIN);
    neu_net_got_address(&n);
    EQUAL(n.state, NEU_NET_JOINED);
    EQUAL(neu_net_tick(&n, 4000000), NEU_NET_DO_NOTHING);
    neu_net_lost(&n, NEU_NET_PROBLEM_NOT_FOUND, 5000000);
    EQUAL(n.state, NEU_NET_JOINING);
    EQUAL(neu_net_tick(&n, 5000000 + NEU_RETRY_MS), NEU_NET_DO_CONNECT);
    EQUAL(neu_net_tick(&n, 5000000 + NEU_REJOIN_LIMIT_MS - 1u), NEU_NET_DO_NOTHING);
    neu_net_got_address(&n);
    EQUAL(n.state, NEU_NET_JOINED);
    EQUAL(n.problem, NEU_NET_PROBLEM_NONE);
    neu_net_lost(&n, NEU_NET_PROBLEM_NOT_FOUND, 6000000);
    EQUAL(neu_net_tick(&n, 6000000 + NEU_REJOIN_LIMIT_MS), NEU_NET_DO_OWN);

    /* Radio off on purpose: no event starts it again. */
    EQUAL(neu_net_start(&n, true, 0), NEU_NET_DO_JOIN);
    neu_net_stopped(&n);
    neu_net_lost(&n, NEU_NET_PROBLEM_OTHER, 10);
    EQUAL(neu_net_tick(&n, NEU_JOIN_LIMIT_MS + 5u), NEU_NET_DO_NOTHING);
    EQUAL(n.state, NEU_NET_STOPPED);
}

static uint32_t all_ones_then_random(void)
{
    static unsigned calls;
    return calls++ < 3u ? UINT32_MAX : next_random();
}

void test_texts(void)
{
    seed("texts");
    char name[NEU_NAME_SIZE], password[NEU_PASSWORD_SIZE], out[200];
    const uint8_t mac[6] = {1, 2, 3, 4, 0x0A, 0xF3};
    neu_own_name(mac, name);
    CHECK(strcmp(name, "Neuronic-0AF3") == 0);

    unsigned used[128] = {0};
    for (unsigned i = 0; i < 20000u; ++i) {
        neu_own_password(i == 0u ? all_ones_then_random : next_random, password);
        CHECK(strlen(password) == NEU_OWN_PASSWORD_LENGTH);
        for (const char *p = password; *p != '\0'; ++p) {
            used[(unsigned char)*p & 127u]++;
        }
    }
    unsigned kinds = 0;
    for (unsigned c = 0; c < 128u; ++c) {
        kinds += used[c] != 0u;
        /* 320000 letters of 31 kinds: 10323 each, one sigma is 100 */
        CHECK(used[c] == 0u || (used[c] > 9700u && used[c] < 10950u));
    }
    EQUAL(kinds, 31);
    for (const char *p = "0o1ilOIL"; *p != '\0'; ++p) {
        EQUAL(used[(unsigned char)*p], 0); /* easy to mix up */
    }

    CHECK(neu_json_string("a\"b\\c", out, sizeof(out)) == 9u && strcmp(out, "\"a\\\"b\\\\c\"") == 0);
    CHECK(neu_json_string("", out, sizeof(out)) == 2u && strcmp(out, "\"\"") == 0);
    /* Cyrillic stays. A cut or wrong character becomes '?'. */
    CHECK(neu_json_string("\xD0\x94\xD0\xBE\xD0\xBC", out, sizeof(out)) == 8u && out[1] == '\xD0');
    CHECK(neu_json_string("x\xD0", out, sizeof(out)) != 0u && strcmp(out, "\"x?\"") == 0);
    CHECK(neu_json_string("\xC0\x80\xED\xA0\x80\x01\x7F", out, sizeof(out)) != 0u && strcmp(out, "\"???????\"") == 0);
    EQUAL(neu_json_string("abcdef", out, 8), 0);

    /* What WIFI SHOW prints, WIFI JOIN reads back. */
    unsigned wrong = 0;
    for (unsigned i = 0; i < 20000u; ++i) {
        char line[NEU_LINE_MAX + 40u], q[2][140];
        for (unsigned k = 0; k < 32u; ++k) {
            name[k] = (char)(' ' + next_random() % 95u);
        }
        name[1u + next_random() % 32u] = '\0';
        for (unsigned k = 0; k < 63u; ++k) {
            password[k] = next_random() % 3u == 0u ? (next_random() % 2u ? '"' : '\\') : (char)(' ' + next_random() % 95u);
        }
        password[8u + next_random() % 56u] = '\0';
        CHECK(neu_quoted(name, q[0], sizeof(q[0])) != 0u && neu_quoted(password, q[1], sizeof(q[1])) != 0u);
        const int n = snprintf(line, sizeof(line), "WIFI JOIN %s %s", q[0], q[1]);
        neu_command_t command;
        if (n > (int)NEU_LINE_MAX) {
            continue;
        }
        wrong += neu_command_parse(line, (size_t)n, &command) != NEU_PARSE_OK || strcmp(command.name, name) != 0 ||
                 strcmp(command.password, password) != 0;
    }
    EQUAL(wrong, 0);
    neu_wipe(password, sizeof(password));
    for (unsigned i = 0; i < sizeof(password); ++i) {
        EQUAL(password[i], 0);
    }
}
