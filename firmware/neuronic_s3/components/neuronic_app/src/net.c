#include "neu_net.h"

#include <stdio.h>
#include <string.h>

static bool reached(uint32_t now, uint32_t limit) { return (int32_t)(now - limit) >= 0; }

neu_net_action_t neu_net_start(neu_net_t *n, bool join, uint32_t now_ms)
{
    *n = (neu_net_t){.state = join ? NEU_NET_JOINING : NEU_NET_OWN, .limit_ms = now_ms + NEU_JOIN_LIMIT_MS};
    return join ? NEU_NET_DO_JOIN : NEU_NET_DO_OWN;
}

void neu_net_stopped(neu_net_t *n)
{
    n->state = NEU_NET_STOPPED;
    n->retry = false;
}

void neu_net_got_address(neu_net_t *n)
{
    if (n->state == NEU_NET_JOINING) {
        n->state = NEU_NET_JOINED;
        n->problem = NEU_NET_PROBLEM_NONE;
        n->retry = false;
    }
}

void neu_net_lost(neu_net_t *n, neu_net_problem_t problem, uint32_t now_ms)
{
    if (n->state == NEU_NET_JOINED) {
        n->state = NEU_NET_JOINING;
        n->limit_ms = now_ms + NEU_REJOIN_LIMIT_MS;
    }
    if (n->state == NEU_NET_JOINING) {
        n->problem = problem;
        n->retry = true;
        n->retry_ms = now_ms + NEU_RETRY_MS;
    }
}

neu_net_action_t neu_net_tick(neu_net_t *n, uint32_t now_ms)
{
    if (n->state != NEU_NET_JOINING) {
        return NEU_NET_DO_NOTHING;
    }
    if (reached(now_ms, n->limit_ms)) {
        n->state = NEU_NET_OWN;
        n->fell_back = true;
        n->retry = false;
        if (n->problem == NEU_NET_PROBLEM_NONE) {
            n->problem = NEU_NET_PROBLEM_OTHER; /* connected, but no address */
        }
        return NEU_NET_DO_OWN;
    }
    if (n->retry && reached(now_ms, n->retry_ms)) {
        n->retry = false;
        return NEU_NET_DO_CONNECT;
    }
    return NEU_NET_DO_NOTHING;
}

const char *neu_net_problem_text(neu_net_problem_t problem)
{
    switch (problem) {
    case NEU_NET_PROBLEM_NONE: return "none";
    case NEU_NET_PROBLEM_NOT_FOUND: return "network not found";
    case NEU_NET_PROBLEM_PASSWORD: return "wrong password";
    default: return "no connection or no address";
    }
}

void neu_own_name(const uint8_t mac[6], char out[NEU_NAME_SIZE])
{
    (void)snprintf(out, NEU_NAME_SIZE, "Neuronic-%02X%02X", mac[4], mac[5]);
}

void neu_own_password(uint32_t (*random)(void), char out[NEU_PASSWORD_SIZE])
{
    static const char letters[] = "abcdefghjkmnpqrstuvwxyz23456789";
    _Static_assert(sizeof(letters) == 31u + 1u, "31 letters");
    size_t n = 0;
    while (n < NEU_OWN_PASSWORD_LENGTH) {
        const uint32_t index = random() >> 27; /* 0 to 31. 31 is thrown away, so all are equally likely */
        if (index < 31u) {
            out[n++] = letters[index];
        }
    }
    out[n] = '\0';
}

/* Length of the good UTF-8 character at p, 0 = not good. */
static size_t character(const uint8_t *p)
{
    if (p[0] < 0x80u) {
        return 1;
    }
    const size_t n = p[0] >= 0xC2u && p[0] <= 0xDFu ? 2u : (p[0] & 0xF0u) == 0xE0u ? 3u
                     : p[0] >= 0xF0u && p[0] <= 0xF4u ? 4u : 0u;
    for (size_t i = 1; i < n; ++i) {
        if ((p[i] & 0xC0u) != 0x80u) { /* also stops at the final zero */
            return 0;
        }
    }
    const bool bad = (p[0] == 0xE0u && p[1] < 0xA0u) || (p[0] == 0xEDu && p[1] > 0x9Fu) ||
                     (p[0] == 0xF0u && p[1] < 0x90u) || (p[0] == 0xF4u && p[1] > 0x8Fu);
    return bad ? 0u : n;
}

static size_t quote(const char *in, char *out, size_t size, bool json)
{
    const uint8_t *p = (const uint8_t *)in;
    size_t n = 0;
    if (size < 3u) {
        return 0;
    }
    out[n++] = '"';
    while (*p != '\0') {
        if (n + 6u > size) { /* longest: 4 bytes, the quote and the zero */
            return 0;
        }
        const size_t length = json ? character(p) : 1u;
        if (*p == '"' || *p == '\\') {
            out[n++] = '\\';
            out[n++] = (char)*p++;
        } else if (length == 0u || (json && (*p < 0x20u || *p == 0x7Fu))) {
            out[n++] = '?';
            ++p;
        } else {
            memcpy(out + n, p, length);
            n += length;
            p += length;
        }
    }
    out[n++] = '"';
    out[n] = '\0';
    return n;
}

size_t neu_json_string(const char *in, char *out, size_t size) { return quote(in, out, size, true); }
size_t neu_quoted(const char *in, char *out, size_t size) { return quote(in, out, size, false); }
