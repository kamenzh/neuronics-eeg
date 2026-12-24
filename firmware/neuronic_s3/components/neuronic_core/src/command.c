#include "neu_command.h"
#include "neu_limits.h"

#include <string.h>

typedef struct {
    const char *p;
    const char *end;
} text_t;

static void skip_blanks(text_t *t)
{
    while (t->p < t->end && *t->p == ' ') {
        ++t->p;
    }
}

/* Takes the word if it is the next one. */
static bool word(text_t *t, const char *expected)
{
    skip_blanks(t);
    const size_t n = strlen(expected);
    if ((size_t)(t->end - t->p) < n || memcmp(t->p, expected, n) != 0 ||
        (t->p + n < t->end && t->p[n] != ' ')) {
        return false;
    }
    t->p += n;
    return true;
}

static bool at_end(text_t *t)
{
    skip_blanks(t);
    return t->p == t->end;
}

typedef enum { NUM_NONE, NUM_OK, NUM_BAD } num_t;

/* Decimal number of at most 9 digits, so it cannot overflow. */
static num_t number(text_t *t, uint32_t *value)
{
    if (at_end(t)) {
        return NUM_NONE;
    }
    uint32_t n = 0;
    unsigned digits = 0;
    while (t->p < t->end && *t->p >= '0' && *t->p <= '9') {
        if (++digits > 9u) {
            return NUM_BAD;
        }
        n = n * 10u + (uint32_t)(*t->p++ - '0');
    }
    if (digits == 0u || (t->p < t->end && *t->p != ' ')) {
        return NUM_BAD;
    }
    *value = n;
    return NUM_OK;
}

/* Number between min and max as the last word. */
static neu_parse_t last_number(text_t *t, uint32_t min, uint32_t max, bool optional, uint32_t *value)
{
    const num_t got = number(t, value);
    if (got == NUM_NONE) {
        return optional ? NEU_PARSE_OK : NEU_PARSE_RANGE;
    }
    return got == NUM_OK && at_end(t) && *value >= min && *value <= max ? NEU_PARSE_OK : NEU_PARSE_RANGE;
}

static bool quoted(text_t *t, char *out, size_t min, size_t max)
{
    skip_blanks(t);
    if (t->p == t->end || *t->p++ != '"') {
        return false;
    }
    size_t n = 0;
    while (t->p < t->end && *t->p != '"') {
        char c = *t->p++;
        if (c == '\\') {
            if (t->p == t->end || (*t->p != '"' && *t->p != '\\')) {
                return false;
            }
            c = *t->p++;
        }
        if (n == max) {
            return false;
        }
        out[n++] = c;
    }
    if (t->p == t->end || n < min) {
        return false;
    }
    ++t->p;
    out[n] = '\0';
    return t->p == t->end || *t->p == ' ';
}

static neu_parse_t end_of(text_t *t)
{
    return at_end(t) ? NEU_PARSE_OK : NEU_PARSE_RANGE;
}

static neu_parse_t parse_mode(text_t *t, neu_command_t *c)
{
    static const char *const names[NEU_MODE_COUNT] = {"NORMAL", "SHORT", "TEST", "SUPPLY", "TEMP"};
    for (unsigned i = 0; i < NEU_MODE_COUNT; ++i) {
        if (word(t, names[i])) {
            uint32_t gain = i == NEU_MODE_SUPPLY || i == NEU_MODE_TEMP ? 1u : 12u;
            if (last_number(t, 1, 24, true, &gain) != NEU_PARSE_OK) {
                return NEU_PARSE_RANGE;
            }
            c->input.mode = (neu_mode_t)i;
            c->input.gain = (uint8_t)gain;
            return neu_input_valid(c->input) ? NEU_PARSE_OK : NEU_PARSE_RANGE;
        }
    }
    return NEU_PARSE_RANGE;
}

static neu_parse_t parse_bias(text_t *t, neu_command_t *c)
{
    uint32_t pairs = 0;
    if (word(t, "OFF")) {
        c->kind = NEU_CMD_BIAS_OFF;
        return end_of(t);
    }
    if (word(t, "ARM")) {
        c->kind = NEU_CMD_BIAS_ARM;
        if (last_number(t, 0, 6, false, &pairs) != NEU_PARSE_OK) {
            return NEU_PARSE_RANGE;
        }
    } else if (word(t, "ON")) {
        c->kind = NEU_CMD_BIAS_ON;
        if (number(t, &pairs) != NUM_OK || pairs > 6u ||
            last_number(t, 0, 999999999u, false, &c->number) != NEU_PARSE_OK) {
            return NEU_PARSE_RANGE;
        }
    } else {
        return NEU_PARSE_UNKNOWN;
    }
    c->pairs = (uint8_t)pairs;
    return neu_bias_pairs_valid(c->pairs) ? NEU_PARSE_OK : NEU_PARSE_RANGE;
}

static neu_parse_t parse_wifi(text_t *t, neu_command_t *c)
{
    static const char *const modes[4] = {"OFF", "IDLE", "CONTINUOUS", "BURST"};
    if (word(t, "STATUS")) {
        c->kind = NEU_CMD_WIFI_STATUS;
        return end_of(t);
    }
    if (word(t, "SHOW")) {
        c->kind = NEU_CMD_WIFI_SHOW;
        return end_of(t);
    }
    if (word(t, "AP")) {
        c->kind = NEU_CMD_WIFI_AP;
        return end_of(t);
    }
    if (word(t, "JOIN")) {
        c->kind = NEU_CMD_WIFI_JOIN;
        return quoted(t, c->name, 1, 32) && quoted(t, c->password, 8, 63) ? end_of(t) : NEU_PARSE_RANGE;
    }
    if (word(t, "MODE")) {
        c->kind = NEU_CMD_WIFI_MODE;
        for (unsigned i = 0; i < 4u; ++i) {
            if (word(t, modes[i])) {
                c->wifi = (neu_wifi_mode_t)i;
                return last_number(t, 10, 3600, false, &c->number);
            }
        }
        return NEU_PARSE_RANGE;
    }
    return NEU_PARSE_UNKNOWN;
}

neu_parse_t neu_command_parse(const char *line, size_t length, neu_command_t *c)
{
    static const struct {
        const char *name;
        neu_command_kind_t kind;
    } plain[] = {
        {"HELLO", NEU_CMD_HELLO}, {"STATS", NEU_CMD_STATS},     {"SLEEP", NEU_CMD_SLEEP},
        {"START", NEU_CMD_START}, {"STOP", NEU_CMD_STOP},       {"REGDUMP", NEU_CMD_REGDUMP},
        {"SUPPLY", NEU_CMD_SUPPLY}, {"SELFTEST", NEU_CMD_SELFTEST}, {"REBOOT", NEU_CMD_REBOOT},
    };
    memset(c, 0, sizeof(*c));
    while (length != 0u && (line[length - 1u] == '\r' || line[length - 1u] == ' ')) {
        --length;
    }
    if (length > NEU_LINE_MAX) {
        return NEU_PARSE_UNKNOWN;
    }
    for (size_t i = 0; i < length; ++i) {
        const uint8_t byte = (uint8_t)line[i];
        if (byte < 0x20u || byte == 0x7Fu) {
            return NEU_PARSE_UNKNOWN;
        }
    }
    text_t t = {line, line + length};
    if (at_end(&t)) {
        return NEU_PARSE_EMPTY;
    }
    for (size_t i = 0; i < sizeof(plain) / sizeof(plain[0]); ++i) {
        if (word(&t, plain[i].name)) {
            c->kind = plain[i].kind;
            return end_of(&t);
        }
    }
    if (word(&t, "WAKE")) {
        c->kind = NEU_CMD_WAKE;
        return last_number(&t, 1, 2, true, &c->number);
    }
    if (word(&t, "MODE")) {
        c->kind = NEU_CMD_MODE;
        return parse_mode(&t, c);
    }
    if (word(&t, "SPITEST")) {
        if (word(&t, "ID")) {
            c->kind = NEU_CMD_SPITEST_ID;
            return end_of(&t);
        }
        c->kind = NEU_CMD_SPITEST;
        c->number = NEU_SPITEST_ROUNDS_DEFAULT;
        return last_number(&t, 1, NEU_SPITEST_ROUNDS_MAX, true, &c->number);
    }
    if (word(&t, "BIAS")) {
        return parse_bias(&t, c);
    }
    if (word(&t, "SIM")) {
        if (word(&t, "STOP")) {
            c->kind = NEU_CMD_SIM_STOP;
            return end_of(&t);
        }
        if (word(&t, "START")) {
            c->kind = NEU_CMD_SIM_START;
            c->number = 2;
            return last_number(&t, 1, 2, true, &c->number);
        }
        return NEU_PARSE_UNKNOWN;
    }
    if (word(&t, "WIFI")) {
        return parse_wifi(&t, c);
    }
    return NEU_PARSE_UNKNOWN;
}

const char *neu_command_name(neu_command_kind_t kind)
{
    static const char *const names[] = {
        "?", "HELLO", "STATS", "WAKE", "SLEEP", "MODE", "START", "STOP", "REGDUMP", "SUPPLY", "SPITEST",
        "SPITEST ID", "BIAS ARM", "BIAS ON", "BIAS OFF", "SIM START", "SIM STOP", "SELFTEST", "REBOOT",
        "WIFI STATUS", "WIFI SHOW", "WIFI AP", "WIFI JOIN", "WIFI MODE",
    };
    _Static_assert(sizeof(names) / sizeof(names[0]) == NEU_CMD_WIFI_MODE + 1, "one name per command");
    return (unsigned)kind <= NEU_CMD_WIFI_MODE ? names[kind] : "?";
}

void neu_line_init(neu_line_t *line)
{
    memset(line, 0, sizeof(*line));
}

bool neu_line_feed(neu_line_t *line, uint8_t byte)
{
    if (line->done) {
        neu_line_init(line);
    }
    if (byte == '\n') {
        if (line->too_long) {
            line->text[0] = 0;
            line->length = 1;
        }
        line->done = true;
        return true;
    }
    if (line->length == NEU_LINE_MAX) {
        line->too_long = line->too_long || line->cr || byte != '\r';
        line->cr = true;
    } else {
        line->text[line->length++] = (char)byte;
    }
    return false;
}
