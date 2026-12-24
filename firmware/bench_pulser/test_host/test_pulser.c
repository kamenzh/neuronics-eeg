/* PC tests of pulser.c. Argument: seed of the random tests. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#include "pulser.h"

#define CHECK(x) do { if (!(x)) { printf("FAIL line %d: %s\n", __LINE__, #x); exit(1); } } while (0)
#define US 40u  /* ticks per microsecond */

static char msg[PL_MSG];

static const char *say(pl_t *p, const char *line)
{
    static char answer[PL_MSG];
    for (const char *c = line; *c; c++) {
        CHECK(!pl_byte(p, (uint8_t)*c, answer));
    }
    pl_byte(p, '\n', answer);
    return answer;
}

static int starts(const char *text, const char *head)
{
    return strncmp(text, head, strlen(head)) == 0;
}

/* ---- The sweeps of BENCH A4, typed by hand. Microseconds, relative to t0. ---- */

/* Step 3: t0 - 10 to t0 + 60 in steps of 2. */
static const double HOLD[] = {
    -10, -8, -6, -4, -2, 0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32, 34, 36,
    38, 40, 42, 44, 46, 48, 50, 52, 54, 56, 58, 60};

/* Step 4: t0 - 20 to t0 + 20 in steps of 0.5. */
static const double FINE[] = {
    -20, -19.5, -19, -18.5, -18, -17.5, -17, -16.5, -16, -15.5,
    -15, -14.5, -14, -13.5, -13, -12.5, -12, -11.5, -11, -10.5,
    -10, -9.5, -9, -8.5, -8, -7.5, -7, -6.5, -6, -5.5,
    -5, -4.5, -4, -3.5, -3, -2.5, -2, -1.5, -1, -0.5,
    0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5,
    5, 5.5, 6, 6.5, 7, 7.5, 8, 8.5, 9, 9.5,
    10, 10.5, 11, 11.5, 12, 12.5, 13, 13.5, 14, 14.5,
    15, 15.5, 16, 16.5, 17, 17.5, 18, 18.5, 19, 19.5,
    20};

/* Step 4: t0 - 50 to t0 + 100 in steps of 2. */
static const double WIDE[] = {
    -50, -48, -46, -44, -42, -40, -38, -36, -34, -32, -30, -28, -26, -24, -22, -20, -18, -16,
    -14, -12, -10, -8, -6, -4, -2, 0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20,
    22, 24, 26, 28, 30, 32, 34, 36, 38, 40, 42, 44, 46, 48, 50, 52, 54, 56,
    58, 60, 62, 64, 66, 68, 70, 72, 74, 76, 78, 80, 82, 84, 86, 88, 90, 92,
    94, 96, 98, 100};

/* Step 5, absolute: 20, 50, 100, 200, 500 us, 1, 2, 5, 10, 20, 50, 100 ms. */
static const double COARSE[] = {
    20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000, 50000, 100000};

/* Step 8, absolute: 1, 10, 100 ms. */
static const double CONTACT[] = {1000, 10000, 100000};

#define COUNT(a) (sizeof(a) / sizeof(a)[0])

static uint32_t got[1000];

/* Runs the job to its end with a clock in 10 ms steps. Returns the shots and, in *pauses, how
   often the job stopped by itself. Checks one shot per second and the SHOT lines. */
static size_t run(pl_t *p, const char *name, int64_t *now, unsigned *pauses)
{
    size_t n = 0;
    int64_t last = -1;
    unsigned total = p->total;
    *pauses = 0;
    for (long guard = 0; p->state != PL_IDLE; guard++, *now += 10000) {
        uint32_t ticks;
        CHECK(guard < 1000000);
        if (p->state == PL_PAUSED) {
            (*pauses)++;
            CHECK(!pl_due(p, *now + 100000000, &ticks, msg));
            CHECK(starts(say(p, "NEXT"), "OK going on"));
        }
        if (!pl_due(p, *now, &ticks, msg)) {
            continue;
        }
        unsigned number, of, us, frac;
        int end = 0;
        CHECK(sscanf(msg, "SHOT %u/%u off=%u.%3u us %n", &number, &of, &us, &frac, &end) == 4);
        CHECK(number == n + 1 && of == total && strcmp(msg + end, name) == 0);
        CHECK(us * 1000 + frac == ticks * 25);
        CHECK(last < 0 || *now - last >= 1000000);
        last = *now;
        CHECK(n < COUNT(got));
        got[n++] = ticks;
        pl_fired(p, *now, msg);
    }
    CHECK(n == total);
    return n;
}

static void sweep(const char *command, const double *list, size_t count, double t0,
                  unsigned shots, unsigned passes, int reverse)
{
    pl_t p;
    int64_t now = 5000000;
    unsigned pauses;
    char line[32];
    pl_init(&p);
    if (t0 > 0) {
        snprintf(line, sizeof line, "T0 %.3f", t0);
        CHECK(starts(say(&p, line), "OK T0"));
    }
    CHECK(starts(say(&p, command), "OK "));
    size_t n = run(&p, command, &now, &pauses);
    CHECK(n == count * shots * passes && pauses == passes - 1);
    size_t k = 0;
    for (unsigned pass = 0; pass < passes; pass++) {
        for (size_t i = 0; i < count; i++) {
            double off = t0 + list[reverse ? count - 1 - i : i];
            for (unsigned s = 0; s < shots; s++, k++) {
                CHECK(got[k] == (uint32_t)(off * US + 0.5));
            }
        }
    }
    printf("  %-9s %4zu shots ok\n", command, n);
}

static void test_sweeps(void)
{
    static const double T0S[] = {70, 130, 412.3, 900, 99900};
    for (size_t i = 0; i < COUNT(T0S); i++) {
        double t0 = (double)pl_ticks_from_ns((uint32_t)(T0S[i] * 1000 + 0.5)) / US;
        printf("t0 = %g us\n", t0);
        sweep("HOLD", HOLD, COUNT(HOLD), t0, 3, 1, 0);
        sweep("FINE UP", FINE, COUNT(FINE), t0, 3, 1, 0);
        sweep("FINE DOWN", FINE, COUNT(FINE), t0, 3, 1, 1);
        sweep("WIDE", WIDE, COUNT(WIDE), t0, 3, 1, 0);
    }
    sweep("COARSE", COARSE, COUNT(COARSE), 0, 5, 2, 0);
    sweep("CONTACT", CONTACT, COUNT(CONTACT), 0, 10, 1, 0);

    /* SLOW mixes t0 + 100 us and 20 ms. */
    pl_t p;
    int64_t now = 0;
    unsigned pauses;
    pl_init(&p);
    CHECK(starts(say(&p, "SLOW"), "ERR set T0"));
    say(&p, "T0 400");
    CHECK(starts(say(&p, "slow"), "OK SLOW: 6 shots"));
    CHECK(run(&p, "SLOW", &now, &pauses) == 6 && !pauses);
    for (int i = 0; i < 6; i++) {
        CHECK(got[i] == (i < 3 ? 500 * US : 20000 * US));
    }
}

static void check_split(uint32_t ticks)
{
    uint16_t halves[PL_MAX_HALVES];
    size_t n = pl_split(ticks, halves);
    uint32_t sum = 0;
    CHECK(n >= 2 && n <= PL_MAX_HALVES && !(n & 1));
    CHECK(n / 2 + 1 <= PL_MEM_SYMBOLS);     /* with the end marker: no refill */
    for (size_t i = 0; i < n; i++) {
        CHECK(halves[i] >= 1 && halves[i] <= PL_MAX_HALF);
        sum += halves[i];
    }
    CHECK(sum == ticks);
}

static void test_conversion(void)
{
    pl_t p;
    int64_t now = 0;
    uint32_t ticks, i = 0;
    char line[32];
    uint16_t halves[PL_MAX_HALVES];
    pl_init(&p);
    /* every 0.25 us step from 20 us to 100 ms, through the command line */
    for (uint32_t ns = 20000; ns <= 100000000; ns += 250, i++, now += 1000000) {
        snprintf(line, sizeof line, "PULSE %u.%03u", (unsigned)(ns / 1000), (unsigned)(ns % 1000));
        CHECK(starts(say(&p, line), "OK PULSE"));
        CHECK(pl_due(&p, now, &ticks, msg));
        CHECK(ticks == 800 + 10 * i);       /* exact */
        pl_fired(&p, now, msg);
        CHECK(p.state == PL_IDLE && !msg[0]);
    }
    CHECK(i == 399921);
    /* any other value: at most 12 ns off */
    for (uint32_t ns = 20000; ns < 20100; ns++) {
        long error = (long)(pl_ticks_from_ns(ns) * 25) - (long)ns;
        CHECK(error >= -12 && error <= 12);
    }
    for (ticks = 40; ticks <= 4000000; ticks++) {
        check_split(ticks);
    }
    CHECK(!pl_split(0, halves) && !pl_split(39, halves) && !pl_split(4000001, halves));
}

static void test_refused(void)
{
    static const char *const BAD[] = {
        "PULSE", "PULSE 19.999", "PULSE 100000.001", "PULSE 0", "PULSE -100", "PULSE +100",
        "PULSE 1e3", "PULSE nan", "PULSE inf", "PULSE 0x64", "PULSE .5", "PULSE 100.",
        "PULSE 100.0001", "PULSE 100,5", "PULSE 100us", "PULSE 1000000", "PULSE 4294967396",
        "PULSE 100 1", "PULSE\t100", "PULS 100", "PULSEE 100", "PULSE100",
        "REPEAT 100", "REPEAT 100 0", "REPEAT 100 1001", "REPEAT 100 -1", "REPEAT 100 2.5",
        "REPEAT 100 4294967297", "REPEAT 19 5", "REPEAT 100 5 5", "T0", "T0 69.999",
        "T0 99900.001", "T0 abc", "HOLD", "FINE", "FINE UP", "FINE DOWN", "FINE SIDEWAYS",
        "WIDE", "SLOW", "HOLD 3", "COARSE 1", "COARSE NOW PLEASE", "CONTACT x", "STOP NOW",
        "NEXT", "PAUSE", "GO", "fire", "SCOPE", "SCOPE 0", "SCOPE 2", "SCOPE 10", "SCOPE 1.0",
        "SCOPE 1000", "SCOPE 1 5", "PULSE 1", "REPEAT 1 5"};
    pl_t p;
    uint32_t ticks;
    pl_init(&p);
    for (size_t i = 0; i < COUNT(BAD); i++) {
        const char *answer = say(&p, BAD[i]);
        if (!starts(answer, "ERR ") || p.state != PL_IDLE || pl_due(&p, 1 << 30, &ticks, msg)) {
            printf("accepted: %s -> %s\n", BAD[i], answer);
            CHECK(0);
        }
    }
    /* a long or garbled line is refused as a whole, and the next one works */
    CHECK(starts(say(&p, "PULSE 100                                                        "),
                 "ERR bad line"));
    CHECK(starts(say(&p, "\x01PULSE 100"), "ERR bad line"));
    CHECK(starts(say(&p, "  pulse   100  "), "OK PULSE: 1 shot(s) of 100.000 us"));
    CHECK(starts(say(&p, ""), "") && !say(&p, "")[0]);
}

static void test_job(void)
{
    pl_t p;
    uint32_t ticks;
    pl_init(&p);
    CHECK(starts(say(&p, "HELP"), "OK HELP"));
    CHECK(strcmp(say(&p, "STATUS"), "OK idle, T0 not set, output high") == 0);
    CHECK(starts(say(&p, "T0 70"), "OK T0 = 70.000 us"));
    CHECK(starts(say(&p, "T0 99900"), "OK T0 = 99900.000 us"));
    CHECK(starts(say(&p, "REPEAT 20 3"), "OK REPEAT: 3 shot(s) of 20.000 us"));
    CHECK(starts(say(&p, "PULSE 50"), "ERR busy"));
    CHECK(starts(say(&p, "T0 500"), "ERR busy"));
    CHECK(starts(say(&p, "HOLD"), "ERR busy"));
    CHECK(pl_due(&p, 0, &ticks, msg) && ticks == 800);
    pl_fired(&p, 0, msg);
    CHECK(!pl_due(&p, 999999, &ticks, msg) && pl_due(&p, 1000000, &ticks, msg));
    CHECK(starts(say(&p, "PAUSE"), "OK paused, 1 of 3"));
    CHECK(!pl_due(&p, 100000000, &ticks, msg));
    CHECK(starts(say(&p, "STATUS"), "OK paused REPEAT, 1 of 3"));
    CHECK(starts(say(&p, "NEXT"), "OK going on with shot 2 of 3"));
    CHECK(starts(say(&p, "NEXT"), "ERR not paused"));
    CHECK(starts(say(&p, "STOP"), "OK stopped REPEAT, 1 of 3"));
    CHECK(!pl_due(&p, 100000000, &ticks, msg));
    CHECK(starts(say(&p, "STOP"), "OK nothing"));
    /* one shot per second also between two jobs */
    CHECK(starts(say(&p, "PULSE 30"), "OK"));
    CHECK(!pl_due(&p, 999999, &ticks, msg) && pl_due(&p, 1000000, &ticks, msg));
    /* lost connection: job gone, half line gone, T0 kept */
    pl_byte(&p, 'P', msg);
    CHECK(pl_abort(&p) && !pl_abort(&p) && !pl_due(&p, 100000000, &ticks, msg));
    CHECK(starts(say(&p, "STATUS"), "OK idle, T0 99900.000 us"));
    say(&p, "REPEAT 100 2");
    pl_due(&p, 100000000, &ticks, msg);
    pl_fired(&p, 100000000, msg);
    CHECK(p.state == PL_RUNNING && !msg[0]);
    pl_fired(&p, 101000000, msg);
    CHECK(starts(msg, "DONE REPEAT: 2 shots"));
    p.fault = true;
    CHECK(starts(say(&p, "PULSE 100"), "ERR output fault") && p.state == PL_IDLE);
    CHECK(starts(say(&p, "STATUS"), "ERR output fault"));
}

/* BENCH section 3, "Can your scope see a short peak?": 1 us and 100 us, once per second. */
static void test_scope(void)
{
    static const struct { const char *line; uint32_t ticks; } GOOD[] = {
        {"SCOPE 1", 1 * US}, {"scope 100", 100 * US}};
    for (size_t i = 0; i < COUNT(GOOD); i++) {
        pl_t p;
        int64_t now = 0;
        unsigned pauses;
        uint32_t ticks;
        pl_init(&p);
        const char *answer = say(&p, GOOD[i].line);
        CHECK(starts(answer, "OK SCOPE") && strstr(answer, "NOT connected"));
        CHECK(pl_due(&p, 0, &ticks, msg) && ticks == GOOD[i].ticks);
        CHECK(run(&p, "SCOPE", &now, &pauses) == PL_REPEAT_MAX && !pauses);
        for (size_t k = 0; k < PL_REPEAT_MAX; k++) {
            CHECK(got[k] == GOOD[i].ticks);
        }
        say(&p, GOOD[i].line);
        CHECK(starts(say(&p, "HOLD"), "ERR busy"));
        CHECK(starts(say(&p, "STOP"), "OK stopped SCOPE"));
        CHECK(!pl_due(&p, 1LL << 40, &ticks, msg));
    }
}

static uint32_t seed;

static uint32_t rnd(uint32_t below)
{
    seed ^= seed << 13;
    seed ^= seed >> 17;
    seed ^= seed << 5;
    return seed % below;
}

/* Independent view of which lines may start shots. */
static int may_start(const char *line)
{
    char copy[128], *w[4] = {0}, *end;
    int n = 0;
    snprintf(copy, sizeof copy, "%s", line);
    for (char *t = strtok(copy, " "); t && n < 4; t = strtok(NULL, " ")) {
        w[n++] = t;
    }
    if (n == 1) {
        return !strcmp(w[0], "COARSE") || !strcmp(w[0], "CONTACT") || !strcmp(w[0], "HOLD") ||
               !strcmp(w[0], "WIDE") || !strcmp(w[0], "SLOW");
    }
    if (n == 2 && !strcmp(w[0], "FINE")) {
        return !strcmp(w[1], "UP") || !strcmp(w[1], "DOWN");
    }
    if (n < 2 || strspn(w[1], "0123456789.") != strlen(w[1])) {
        return 0;
    }
    if (n == 2 && !strcmp(w[0], "SCOPE")) {
        return !strcmp(w[1], "1") || !strcmp(w[1], "100");
    }
    double us = strtod(w[1], &end);
    if (*end || us < 20 || us > 100000) {
        return 0;
    }
    if (n == 2) {
        return !strcmp(w[0], "PULSE");
    }
    long shots = strtol(w[2], &end, 10);
    return n == 3 && !strcmp(w[0], "REPEAT") && !*end && shots >= 1 && shots <= 1000;
}

static void test_random(void)
{
    static const char *const WORD[] = {
        "PULSE", "REPEAT", "T0", "HOLD", "FINE", "UP", "DOWN", "WIDE", "SLOW", "COARSE",
        "CONTACT", "NEXT", "PAUSE", "STOP", "STATUS", "19.999", "20", "100.5", "100000",
        "100001", "0", "7", "SCOPE", "1", "100", "1000", "1001", "-5", "1e9", ".", "99999999999", ""};
    pl_t p;
    uint32_t ticks;
    unsigned started = 0;
    pl_init(&p);
    /* random bytes never cause a shot */
    for (long i = 0; i < 5000000; i++) {
        uint8_t byte = (uint8_t)rnd(256);
        pl_byte(&p, rnd(20) ? byte : '\n', msg);
        CHECK(p.state == PL_IDLE && !pl_due(&p, 1 << 30, &ticks, msg));
    }
    pl_byte(&p, '\n', msg);
    /* random words: only good lines start, and only shots inside the range */
    for (long i = 0; i < 500000; i++) {
        char line[128] = "";
        for (uint32_t k = 1 + rnd(3); k; k--) {
            strcat(line, WORD[rnd(COUNT(WORD))]);
            strcat(line, " ");
        }
        say(&p, line);
        if (p.state != PL_IDLE) {
            started++;
            CHECK(may_start(line));
            CHECK(pl_due(&p, 1 << 30, &ticks, msg) || p.state == PL_PAUSED);
            CHECK(ticks >= (strstr(line, "SCOPE") ? 40u : 800u) && ticks <= 4000000);
            p.state = PL_IDLE;
        }
    }
    CHECK(started > 100);
    printf("random: %u jobs started by good lines\n", started);
}

int main(int argc, char **argv)
{
    seed = argc > 1 ? (uint32_t)strtoul(argv[1], NULL, 10) : (uint32_t)time(NULL);
    if (!seed) {
        seed = 1;
    }
    printf("seed %u\n", (unsigned)seed);
    test_refused();
    test_job();
    test_scope();
    test_sweeps();
    test_conversion();
    test_random();
    printf("ALL TESTS PASSED\n");
    return 0;
}
