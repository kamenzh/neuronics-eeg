#include "neu_protocol.h"

#include <string.h>

/* One layout function per packet works in both directions, so encoder and decoder cannot
 * disagree. */
typedef struct {
    uint8_t *p;
    bool write;
} walk_t;

static void number(walk_t *w, uint64_t *value, unsigned bytes)
{
    if (w->write) {
        for (unsigned i = 0; i < bytes; ++i) {
            w->p[i] = (uint8_t)(*value >> (8u * i));
        }
    } else {
        *value = 0;
        for (unsigned i = 0; i < bytes; ++i) {
            *value |= (uint64_t)w->p[i] << (8u * i);
        }
    }
    w->p += bytes;
}

static void u64(walk_t *w, uint64_t *v) { number(w, v, 8); }
static void u32(walk_t *w, uint32_t *v) { uint64_t n = *v; number(w, &n, 4); *v = (uint32_t)n; }
static void u16(walk_t *w, uint16_t *v) { uint64_t n = *v; number(w, &n, 2); *v = (uint16_t)n; }
static void u8(walk_t *w, uint8_t *v) { uint64_t n = *v; number(w, &n, 1); *v = (uint8_t)n; }
static void i32(walk_t *w, int32_t *v)
{
    uint32_t n = (uint32_t)*v;
    u32(w, &n);
    memcpy(v, &n, sizeof(n));
}
static void zero(walk_t *w, unsigned bytes)
{
    uint64_t nothing = 0;
    number(w, &nothing, bytes);
}

static void common_layout(walk_t *w, neu_common_t *c)
{
    u32(w, &c->packet_seq);
    u32(w, &c->boot_id);
    u8(w, &c->flags);
    zero(w, 1);
    u16(w, &c->epoch);
    u32(w, &c->session);
}

static void stats_layout(walk_t *w, neu_stats_t *s)
{
    u64(w, &s->now);
    u8(w, &s->state);
    u8(w, &s->step);
    u8(w, &s->boards);
    u8(w, &s->restarts);
    u16(w, &s->last_fault);
    zero(w, 2);
    u32(w, &s->samples_read);
    u32(w, &s->samples_good);
    u32(w, &s->samples_discarded);
    u32(w, &s->edges_lost);
    u32(w, &s->samples_lost);
    u32(w, &s->samples_unsent);
    u32(w, &s->control_lost);
    u32(w, &s->reads_late);
    u32(w, &s->edges_missing);
    u32(w, &s->edges_extra);
    u32(w, &s->skew_errors);
    u32(w, &s->period_errors);
    u32(w, &s->status_errors);
    u32(w, &s->power_faults);
    u32(w, &s->run_ok_falls);
    u32(w, &s->spi_errors);
    u32(w, &s->faults);
    u32(w, &s->recordings);
    u32(w, &s->commands_refused);
    u32(w, &s->marker_differs);
    u32(w, &s->queue_depth);
    u32(w, &s->queue_size);
    u32(w, &s->queue_max);
    u32(w, &s->period_min[0]);
    u32(w, &s->period_min[1]);
    u32(w, &s->period_max[0]);
    u32(w, &s->period_max[1]);
    u32(w, &s->skew_max);
    u32(w, &s->read_end_max);
}

static void config_layout(walk_t *w, neu_config_packet_t *c)
{
    uint8_t count = NEU_REG_COUNT;
    u8(w, &c->slot);
    u8(w, &count);
    zero(w, 2);
    for (unsigned i = 0; i < NEU_REG_COUNT; ++i) {
        u8(w, &c->registers[i]);
    }
}

static void supply_layout(walk_t *w, neu_supply_t *s)
{
    u8(w, &s->reason);
    u8(w, &s->boards);
    u8(w, &s->averaged);
    u8(w, &s->outside);
    for (unsigned b = 0; b < 2u; ++b) {
        for (unsigned i = 0; i < 6u; ++i) {
            i32(w, &s->board[b].code[i]);
        }
        u16(w, &s->board[b].avdd_mv);
        u16(w, &s->board[b].dvdd_mv);
    }
    zero(w, 4);
}

static void state_layout(walk_t *w, neu_state_packet_t *s)
{
    u64(w, &s->ticks);
    u8(w, &s->state);
    u8(w, &s->step);
    u16(w, &s->fault);
    u8(w, &s->restarts);
    u8(w, &s->will_restart);
    u8(w, &s->boards);
    zero(w, 1);
    u32(w, &s->detail);
    u32(w, &s->expected_ms);
}

static void begin_layout(walk_t *w, neu_begin_t *b)
{
    u64(w, &b->start);
    u8(w, &b->boards);
    u8(w, &b->mode);
    u8(w, &b->gain);
    u8(w, &b->bias);
    u16(w, &b->rate);
    zero(w, 2);
    u32(w, &b->hold_us);
    u16(w, &b->previous_fault);
    zero(w, 2);
}

static void end_layout(walk_t *w, neu_end_t *e)
{
    u16(w, &e->cause);
    u8(w, &e->flags);
    zero(w, 1);
    u64(w, &e->start);
    u64(w, &e->end);
    u32(w, &e->read);
    u32(w, &e->good);
    u32(w, &e->discarded);
    u32(w, &e->lost);
    u32(w, &e->last_good);
    u32(w, &e->detail);
}

static void spitest_layout(walk_t *w, neu_spitest_t *t)
{
    u8(w, &t->kind);
    u8(w, &t->boards);
    u8(w, &t->progress);
    u8(w, &t->first_slot);
    u32(w, &t->rounds_done);
    u32(w, &t->rounds_wanted);
    u64(w, &t->bits[0]);
    u64(w, &t->bits[1]);
    u32(w, &t->wrong_bits[0]);
    u32(w, &t->wrong_bits[1]);
    u32(w, &t->wrong_rounds[0]);
    u32(w, &t->wrong_rounds[1]);
    u32(w, &t->first_round);
    u8(w, &t->first_register);
    u8(w, &t->first_expected);
    u8(w, &t->first_read);
    zero(w, 1);
    u32(w, &t->id_good[0]);
    u32(w, &t->id_good[1]);
    u32(w, &t->id_good_late[0]);
    u32(w, &t->id_good_late[1]);
}

/* The decoder never writes through w.p, so taking away const is safe. The encoder copies the
 * input first, because the layout functions take a pointer they could write to. */
#define NEU_CODEC(name, type, layout, size)                                   \
    size_t neu_##name##_encode(const type *in, uint8_t *body)                 \
    {                                                                         \
        type copy = *in;                                                      \
        walk_t w = {body, true};                                              \
        layout(&w, &copy);                                                    \
        return (size_t)(w.p - body) == (size) ? (size) : 0u;                  \
    }                                                                         \
    bool neu_##name##_decode(const uint8_t *body, size_t length, type *out)   \
    {                                                                         \
        if (length != (size)) {                                               \
            return false;                                                     \
        }                                                                     \
        memset(out, 0, sizeof(*out));                                         \
        walk_t w = {(uint8_t *)(uintptr_t)body, false};                       \
        layout(&w, out);                                                      \
        return true;                                                          \
    }

NEU_CODEC(stats, neu_stats_t, stats_layout, NEU_STATS_BODY)
NEU_CODEC(config, neu_config_packet_t, config_layout, NEU_CONFIG_BODY)
NEU_CODEC(supply, neu_supply_t, supply_layout, NEU_SUPPLY_BODY)
NEU_CODEC(state, neu_state_packet_t, state_layout, NEU_STATE_BODY)
NEU_CODEC(begin, neu_begin_t, begin_layout, NEU_BEGIN_BODY)
NEU_CODEC(end, neu_end_t, end_layout, NEU_END_BODY)
NEU_CODEC(spitest, neu_spitest_t, spitest_layout, NEU_SPITEST_BODY)

/* ---- DATA ---- */

#define DATA_HEAD 12u /* without the common part */

static size_t frame_size(uint8_t boards)
{
    return boards == 1u ? 4u + 8u + NEU_FRAME_BYTES
           : boards == 3u ? 4u + 2u * (8u + NEU_FRAME_BYTES) : 0u;
}

uint8_t neu_data_max_frames(uint8_t boards)
{
    const size_t size = frame_size(boards);
    return size == 0u ? 0u : (uint8_t)((NEU_BODY_MAX - DATA_HEAD) / size);
}

bool neu_data_same_packet(const neu_sample_t *a, const neu_sample_t *b)
{
    return a->session == b->session && a->epoch == b->epoch && a->flags == b->flags &&
           a->boards == b->boards && a->mode == b->mode && a->gain == b->gain && a->bias == b->bias;
}

static void frame_layout(walk_t *w, neu_sample_t *s)
{
    const unsigned boards = s->boards == 3u ? 2u : 1u;
    u32(w, &s->index);
    for (unsigned b = 0; b < boards; ++b) {
        u64(w, &s->edge[b]);
    }
    for (unsigned b = 0; b < boards; ++b) {
        if (w->write) {
            memcpy(w->p, s->raw[b], NEU_FRAME_BYTES);
        } else {
            memcpy(s->raw[b], w->p, NEU_FRAME_BYTES);
        }
        w->p += NEU_FRAME_BYTES;
    }
}

size_t neu_data_encode(const neu_sample_t *samples, uint8_t count, uint8_t *body, size_t capacity)
{
    if (count == 0u) {
        return 0;
    }
    const neu_sample_t *first = &samples[0];
    const size_t total = DATA_HEAD + count * frame_size(first->boards);
    if (count > neu_data_max_frames(first->boards) || total > capacity) {
        return 0;
    }
    const uint8_t head[DATA_HEAD] = {first->boards, NEU_FRAME_BYTES, count, NEU_TICKS_PER_US,
                                     NEU_SAMPLE_RATE & 0xFFu, NEU_SAMPLE_RATE >> 8, first->mode,
                                     first->gain, first->bias, 0, 0, 0};
    memcpy(body, head, sizeof(head));
    walk_t w = {body + DATA_HEAD, true};
    for (uint8_t i = 0; i < count; ++i) {
        if (!neu_data_same_packet(first, &samples[i])) {
            return 0;
        }
        neu_sample_t copy = samples[i];
        frame_layout(&w, &copy);
    }
    return total;
}

int neu_data_decode(const neu_common_t *common, const uint8_t *body, size_t length, neu_sample_t *samples,
                    size_t capacity)
{
    if (length < DATA_HEAD) {
        return -1;
    }
    const uint8_t boards = body[0];
    const uint8_t count = body[2];
    if (body[1] != NEU_FRAME_BYTES || count == 0u || count > neu_data_max_frames(boards) ||
        count > capacity || body[3] != NEU_TICKS_PER_US || length != DATA_HEAD + count * frame_size(boards)) {
        return -1;
    }
    walk_t w = {(uint8_t *)(uintptr_t)(body + DATA_HEAD), false};
    for (uint8_t i = 0; i < count; ++i) {
        neu_sample_t *s = &samples[i];
        memset(s, 0, sizeof(*s));
        s->session = common->session;
        s->epoch = common->epoch;
        s->flags = common->flags;
        s->boards = boards;
        s->mode = body[6];
        s->gain = body[7];
        s->bias = body[8];
        frame_layout(&w, s);
    }
    return count;
}

/* ---- Frame around a packet ---- */

uint16_t neu_crc16(const uint8_t *data, size_t length)
{
    /* Four bits at a time: 16 entries, small enough to stay in RAM. */
    static const uint16_t table[16] = {
        0x0000, 0x1021, 0x2042, 0x3063, 0x4084, 0x50A5, 0x60C6, 0x70E7,
        0x8108, 0x9129, 0xA14A, 0xB16B, 0xC18C, 0xD1AD, 0xE1CE, 0xF1EF,
    };
    uint16_t crc = 0xFFFF;
    for (size_t i = 0; i < length; ++i) {
        crc = (uint16_t)((crc << 4) ^ table[(crc >> 12) ^ (data[i] >> 4)]);
        crc = (uint16_t)((crc << 4) ^ table[(crc >> 12) ^ (data[i] & 0x0Fu)]);
    }
    return crc;
}

size_t neu_packet_build(uint8_t type, const neu_common_t *common, const uint8_t *body, size_t body_length,
                        uint8_t *out, size_t capacity)
{
    if (body_length > NEU_BODY_MAX ||
        capacity < NEU_PACKET_HEAD + NEU_COMMON_SIZE + body_length + NEU_PACKET_TAIL) {
        return 0;
    }
    const size_t payload = NEU_COMMON_SIZE + body_length;
    if (body_length != 0u) {
        memmove(out + NEU_PACKET_HEAD + NEU_COMMON_SIZE, body, body_length);
    }
    out[0] = 0xA5;
    out[1] = 0x5A;
    out[2] = NEU_PROTOCOL_VERSION;
    out[3] = type;
    out[4] = (uint8_t)payload;
    out[5] = (uint8_t)(payload >> 8);
    neu_common_t copy = *common;
    walk_t w = {out + NEU_PACKET_HEAD, true};
    common_layout(&w, &copy);
    const uint16_t crc = neu_crc16(out + 2, 4u + payload);
    out[NEU_PACKET_HEAD + payload] = (uint8_t)crc;
    out[NEU_PACKET_HEAD + payload + 1u] = (uint8_t)(crc >> 8);
    return NEU_PACKET_HEAD + payload + NEU_PACKET_TAIL;
}

void neu_decoder_init(neu_decoder_t *decoder)
{
    decoder->length = 0;
    decoder->skipped = 0;
}

/* Bytes used by a good packet at p, 0 = need more, -1 = no packet starts here. */
static int packet_at(const uint8_t *p, size_t length)
{
    if (p[0] != 0xA5u || (length > 1u && p[1] != 0x5Au) || (length > 2u && p[2] != NEU_PROTOCOL_VERSION)) {
        return -1;
    }
    if (length < NEU_PACKET_HEAD) {
        return 0;
    }
    const size_t payload = p[4] | (size_t)p[5] << 8;
    if (payload < NEU_COMMON_SIZE || payload > NEU_PAYLOAD_MAX) {
        return -1;
    }
    const size_t total = NEU_PACKET_HEAD + payload + NEU_PACKET_TAIL;
    if (length < total) {
        return 0;
    }
    const uint16_t crc = (uint16_t)(p[total - 2u] | p[total - 1u] << 8);
    return crc == neu_crc16(p + 2, 4u + payload) ? (int)total : -1;
}

void neu_decoder_feed(neu_decoder_t *decoder, const uint8_t *data, size_t length, neu_packet_fn found,
                      void *user)
{
    while (length != 0u) {
        size_t take = sizeof(decoder->bytes) - decoder->length;
        take = take < length ? take : length;
        memcpy(decoder->bytes + decoder->length, data, take);
        decoder->length += take;
        data += take;
        length -= take;

        size_t at = 0;
        while (at < decoder->length) {
            const uint8_t *p = decoder->bytes + at;
            const int used = packet_at(p, decoder->length - at);
            if (used == 0) {
                break;
            }
            if (used < 0) {
                ++at;
                ++decoder->skipped;
                continue;
            }
            neu_common_t common;
            memset(&common, 0, sizeof(common));
            walk_t w = {(uint8_t *)(uintptr_t)(p + NEU_PACKET_HEAD), false};
            common_layout(&w, &common);
            if (found != NULL) {
                found(user, p[3], &common, p + NEU_PACKET_HEAD + NEU_COMMON_SIZE,
                      (size_t)used - NEU_PACKET_HEAD - NEU_COMMON_SIZE - NEU_PACKET_TAIL);
            }
            at += (size_t)used;
        }
        /* An incomplete packet is shorter than the buffer, so there is always room for more. */
        decoder->length -= at;
        memmove(decoder->bytes, decoder->bytes + at, decoder->length);
    }
}

int32_t neu_code24(const uint8_t bytes[3])
{
    const int32_t code = (int32_t)((uint32_t)bytes[0] << 16 | (uint32_t)bytes[1] << 8 | bytes[2]);
    return code >= 0x800000 ? code - 0x1000000 : code;
}

uint64_t neu_extend32(uint64_t reference, uint32_t captured)
{
    const uint32_t ahead = captured - (uint32_t)reference;
    if (ahead < 0x80000000u) {
        return reference + ahead;
    }
    const uint32_t behind = 0u - ahead;
    return reference >= behind ? reference - behind : 0u;
}
