#include "pulser.h"

#include <stdio.h>
#include <string.h>

#define TICKS_PER_HALF_US 20    /* the sweeps are written in steps of 0.5 us */

typedef struct { int32_t half_us; bool from_t0; } point_t;

/* One sweep of BENCH A4: either a line of points around t0 (step not 0) or a list. */
typedef struct {
    const char *name;
    int from, to, step;         /* half microseconds relative to t0 */
    const point_t *list;
    int n;
    unsigned shots, passes;
    const char *start, *done;
} sweep_t;

/* Step 4, slow part: t0 + 100 us and 20 ms. */
static const point_t SLOW[] = {{200, true}, {40000, false}};
/* Step 5: 20, 50, 100, 200, 500 us, 1, 2, 5, 10, 20, 50, 100 ms. */
static const point_t COARSE[] = {{40, false}, {100, false}, {200, false}, {400, false},
    {1000, false}, {2000, false}, {4000, false}, {10000, false}, {20000, false},
    {40000, false}, {100000, false}, {200000, false}};
/* Step 8: 1, 10, 100 ms. */
static const point_t CONTACT[] = {{2000, false}, {20000, false}, {200000, false}};

static const sweep_t SWEEPS[] = {
    {"HOLD", -20, 120, 4, NULL, 0, 3, 1, "probes on C119 and R157, infinite persistence",
     "Now take the probe off C119."},
    {"FINE UP", -40, 40, 1, NULL, 0, 3, 1, "1 ms per division", ""},
    {"FINE DOWN", 40, -40, -1, NULL, 0, 3, 1, "1 ms per division", ""},
    {"WIDE", -100, 200, 4, NULL, 0, 3, 1, "1 ms per division", ""},
    {"SLOW", 0, 0, 0, SLOW, 2, 3, 1, "20 ms per division, peak detect", ""},
    {"COARSE", 0, 0, 0, COARSE, 12, 5, 2, "1 ms per division first", ""},
    {"CONTACT", 0, 0, 0, CONTACT, 3, 10, 1, "wiring of BENCH A4 step 8, base only", ""},
};
#define N_SWEEPS ((int)(sizeof SWEEPS / sizeof SWEEPS[0]))

static const char HELP[] =
    "OK HELP, STATUS, PULSE <us>, REPEAT <us> <shots>, T0 <us>, HOLD, FINE UP, FINE DOWN, "
    "WIDE, SLOW, COARSE, CONTACT, SCOPE <1 or 100>, NEXT, PAUSE, STOP. Off time 20 to 100000 us.";

void pl_init(pl_t *p)
{
    memset(p, 0, sizeof *p);
    p->sweep = -1;
    p->name = "";
}

uint32_t pl_ticks_from_ns(uint32_t ns)
{
    return (ns + PL_NS_PER_TICK / 2) / PL_NS_PER_TICK;
}

size_t pl_split(uint32_t ticks, uint16_t halves[PL_MAX_HALVES])
{
    if (ticks < PL_SCOPE_NS / PL_NS_PER_TICK || ticks > PL_MAX_NS / PL_NS_PER_TICK) {
        return 0;
    }
    size_t n = (ticks + PL_MAX_HALF - 1) / PL_MAX_HALF;
    n += n & 1;                 /* a duration of 0 would end the pulse, so no odd count */
    if (n < 2) {
        n = 2;
    }
    for (size_t i = 0; i < n; i++) {
        halves[i] = (uint16_t)(ticks / n + (i < ticks % n));
    }
    return n;
}

/* Digits with at most three decimals, in microseconds, to nanoseconds. */
static bool parse_us(const char *s, uint32_t *ns)
{
    uint32_t whole = 0, frac = 0, scale = 100;
    int digits = 0;
    for (; *s >= '0' && *s <= '9'; s++, digits++) {
        if (digits == 6) {
            return false;
        }
        whole = whole * 10 + (uint32_t)(*s - '0');
    }
    if (!digits) {
        return false;
    }
    if (*s == '.') {
        s++;
        if (*s < '0' || *s > '9') {
            return false;
        }
        for (; *s >= '0' && *s <= '9' && scale; s++, scale /= 10) {
            frac += (uint32_t)(*s - '0') * scale;
        }
    }
    *ns = whole * 1000 + frac;
    return *s == '\0';
}

static bool parse_shots(const char *s, uint32_t *shots)
{
    uint32_t v = 0;
    for (; *s >= '0' && *s <= '9' && v <= PL_REPEAT_MAX; s++) {
        v = v * 10 + (uint32_t)(*s - '0');
    }
    *shots = v;
    return *s == '\0' && v >= 1 && v <= PL_REPEAT_MAX;
}

static unsigned points(const sweep_t *s)
{
    return s->step ? (unsigned)((s->to - s->from) / s->step + 1) : (unsigned)s->n;
}

static uint32_t off_ticks(const pl_t *p, uint32_t shot)
{
    if (p->sweep < 0) {
        return p->custom;
    }
    const sweep_t *s = &SWEEPS[p->sweep];
    int i = (int)(shot / s->shots % points(s));
    int32_t half = s->step ? s->from + i * s->step : s->list[i].half_us;
    bool from_t0 = s->step || s->list[i].from_t0;
    return (uint32_t)((from_t0 ? (int32_t)p->t0 : 0) + half * TICKS_PER_HALF_US);
}

/* "412.000" */
static const char *us_text(uint32_t ticks, char out[16])
{
    uint32_t ns = ticks * PL_NS_PER_TICK;
    snprintf(out, 16, "%u.%03u", (unsigned)(ns / 1000), (unsigned)(ns % 1000));
    return out;
}

static void start_job(pl_t *p, int sweep, const char *name, uint32_t total)
{
    p->sweep = sweep;
    p->name = name;
    p->total = total;
    p->done = 0;
    p->state = PL_RUNNING;
}

static void status(const pl_t *p, char *a)
{
    char t0[32] = "not set", us[16];
    if (p->t0) {
        snprintf(t0, sizeof t0, "%s us", us_text(p->t0, us));
    }
    if (p->fault) {
        snprintf(a, PL_MSG, "ERR output fault: press RESET");
    } else if (p->state == PL_IDLE) {
        snprintf(a, PL_MSG, "OK idle, T0 %s, output high", t0);
    } else {
        snprintf(a, PL_MSG, "OK %s %s, %u of %u shots done, T0 %s",
                 p->state == PL_PAUSED ? "paused" : "running", p->name,
                 (unsigned)p->done, (unsigned)p->total, t0);
    }
}

/* A command that changes something while no job may be running. */
static void new_job(pl_t *p, char *word[], int n, char *a)
{
    uint32_t ns = 0, shots = 1;
    int sweep = -1;
    char name[2 * PL_LINE], us[16];

    snprintf(name, sizeof name, "%s%s%s", word[0], n == 2 ? " " : "", n == 2 ? word[1] : "");
    for (int i = 0; i < N_SWEEPS; i++) {
        if (n <= 2 && strcmp(name, SWEEPS[i].name) == 0) {
            sweep = i;
        }
    }
    bool pulse = strcmp(word[0], "PULSE") == 0 && n == 2;
    bool repeat = strcmp(word[0], "REPEAT") == 0 && n == 3;
    bool t0 = strcmp(word[0], "T0") == 0 && n == 2;
    bool scope = strcmp(word[0], "SCOPE") == 0 && n == 2;

    if (sweep < 0 && !pulse && !repeat && !t0 && !scope) {
        snprintf(a, PL_MSG, "ERR unknown command, try HELP");
    } else if (p->fault) {
        snprintf(a, PL_MSG, "ERR output fault: press RESET");
    } else if (p->state != PL_IDLE) {
        snprintf(a, PL_MSG, "ERR busy: STOP first");
    } else if (sweep >= 0) {
        const sweep_t *s = &SWEEPS[sweep];
        if (!p->t0 && (s->step || s->list[0].from_t0)) {
            snprintf(a, PL_MSG, "ERR set T0 first");
        } else {
            start_job(p, sweep, s->name, points(s) * s->shots * s->passes);
            snprintf(a, PL_MSG, "OK %s: %u shots, one per second. %s.", s->name,
                     (unsigned)p->total, s->start);
        }
    } else if (scope && strcmp(word[1], "1") != 0 && strcmp(word[1], "100") != 0) {
        snprintf(a, PL_MSG, "ERR SCOPE 1 or SCOPE 100");
    } else if (scope) {
        p->custom = pl_ticks_from_ns(word[1][1] ? 100 * PL_SCOPE_NS : PL_SCOPE_NS);
        start_job(p, -1, "SCOPE", PL_REPEAT_MAX);
        snprintf(a, PL_MSG, "OK SCOPE: %s us once per second, STOP ends it. Only for the scope, "
                 "with the interrupter NOT connected.", us_text(p->custom, us));
    } else if (!parse_us(word[1], &ns)) {
        snprintf(a, PL_MSG, "ERR not a number (digits, at most 3 decimals)");
    } else if (t0) {
        if (ns < PL_T0_MIN_NS || ns > PL_T0_MAX_NS) {
            snprintf(a, PL_MSG, "ERR T0 must be 70 to 99900 us");
        } else {
            p->t0 = pl_ticks_from_ns(ns);
            snprintf(a, PL_MSG, "OK T0 = %s us", us_text(p->t0, us));
        }
    } else if (ns < PL_MIN_NS || ns > PL_MAX_NS) {
        snprintf(a, PL_MSG, "ERR off time must be 20 to 100000 us");
    } else if (repeat && !parse_shots(word[2], &shots)) {
        snprintf(a, PL_MSG, "ERR shots must be 1 to %u", (unsigned)PL_REPEAT_MAX);
    } else {
        p->custom = pl_ticks_from_ns(ns);
        start_job(p, -1, pulse ? "PULSE" : "REPEAT", shots);
        snprintf(a, PL_MSG, "OK %s: %u shot(s) of %s us", p->name, (unsigned)shots,
                 us_text(p->custom, us));
    }
}

static void command(pl_t *p, char *line, char *a)
{
    char *word[4];
    int n = 0;
    for (char *c = line; *c; c++) {
        if (*c >= 'a' && *c <= 'z') {
            *c = (char)(*c - 'a' + 'A');
        }
    }
    for (char *w = strtok(line, " "); w && n < 4; w = strtok(NULL, " ")) {
        word[n++] = w;
    }
    if (n == 0) {
        return;
    }
    bool one = n == 1;
    if (one && strcmp(word[0], "HELP") == 0) {
        snprintf(a, PL_MSG, "%s", HELP);
    } else if (one && strcmp(word[0], "STATUS") == 0) {
        status(p, a);
    } else if (one && strcmp(word[0], "STOP") == 0) {
        if (p->state == PL_IDLE) {
            snprintf(a, PL_MSG, "OK nothing was running");
        } else {
            snprintf(a, PL_MSG, "OK stopped %s, %u of %u shots done", p->name,
                     (unsigned)p->done, (unsigned)p->total);
            p->state = PL_IDLE;
        }
    } else if (one && strcmp(word[0], "PAUSE") == 0) {
        if (p->state == PL_IDLE) {
            snprintf(a, PL_MSG, "ERR nothing is running");
        } else {
            p->state = PL_PAUSED;
            snprintf(a, PL_MSG, "OK paused, %u of %u shots done, NEXT goes on",
                     (unsigned)p->done, (unsigned)p->total);
        }
    } else if (one && strcmp(word[0], "NEXT") == 0) {
        if (p->state != PL_PAUSED) {
            snprintf(a, PL_MSG, "ERR not paused");
        } else {
            p->state = PL_RUNNING;
            snprintf(a, PL_MSG, "OK going on with shot %u of %u", (unsigned)p->done + 1,
                     (unsigned)p->total);
        }
    } else if (n <= 3) {
        new_job(p, word, n, a);
    } else {
        snprintf(a, PL_MSG, "ERR unknown command, try HELP");
    }
}

bool pl_byte(pl_t *p, uint8_t byte, char *answer)
{
    answer[0] = '\0';
    if (byte == '\r' || byte == '\n') {
        p->line[p->len] = '\0';
        if (p->bad) {
            snprintf(answer, PL_MSG, "ERR bad line (too long or odd characters)");
        } else {
            command(p, p->line, answer);
        }
        p->len = 0;
        p->bad = false;
        return answer[0] != '\0';
    }
    if (byte < 0x20 || byte > 0x7e || p->len >= PL_LINE - 1) {
        p->bad = true;
    } else {
        p->line[p->len++] = (char)byte;
    }
    return false;
}

bool pl_due(const pl_t *p, int64_t now_us, uint32_t *ticks, char *msg)
{
    char us[16];
    if (p->state != PL_RUNNING || p->fault || now_us < p->not_before_us) {
        return false;
    }
    *ticks = off_ticks(p, p->done);
    snprintf(msg, PL_MSG, "SHOT %u/%u off=%s us %s", (unsigned)p->done + 1,
             (unsigned)p->total, us_text(*ticks, us), p->name);
    return true;
}

void pl_fired(pl_t *p, int64_t start_us, char *msg)
{
    msg[0] = '\0';
    p->not_before_us = start_us + PL_PERIOD_US;
    p->done++;
    if (p->done >= p->total) {
        p->state = PL_IDLE;
        if (p->total > 1) {
            snprintf(msg, PL_MSG, "DONE %s: %u shots. %s", p->name, (unsigned)p->total,
                     p->sweep < 0 ? "" : SWEEPS[p->sweep].done);
        }
    } else if (p->sweep >= 0 && SWEEPS[p->sweep].passes > 1 &&
               p->done % (p->total / SWEEPS[p->sweep].passes) == 0) {
        /* only COARSE has two passes */
        p->state = PL_PAUSED;
        snprintf(msg, PL_MSG, "PAUSE %s: set 20 ms per division, then NEXT", p->name);
    }
}

bool pl_abort(pl_t *p)
{
    bool was = p->state != PL_IDLE;
    p->state = PL_IDLE;
    p->len = 0;
    p->bad = false;
    return was;
}
