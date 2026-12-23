#include "neu_stream.h"

#include <string.h>

_Static_assert(ATOMIC_INT_LOCK_FREE == 2, "the queues need lock-free 32-bit counters");

bool neu_stream_init(neu_stream_t *stream, neu_sample_t *storage, uint32_t size, uint32_t boot_id)
{
    memset(stream, 0, sizeof(*stream));
    if (storage == NULL || size < 16u || size > INT32_MAX) {
        return false;
    }
    stream->samples = storage;
    stream->size = size;
    stream->boot_id = boot_id;
    return true;
}

uint32_t neu_stream_depth(const neu_stream_t *s)
{
    return atomic_load_explicit(&s->sample_in, memory_order_acquire) -
           atomic_load_explicit(&s->sample_out, memory_order_acquire);
}

uint32_t neu_stream_notes(const neu_stream_t *s)
{
    return atomic_load_explicit(&s->note_in, memory_order_acquire) -
           atomic_load_explicit(&s->note_out, memory_order_acquire);
}

bool neu_stream_put_sample(neu_stream_t *s, const neu_sample_t *sample)
{
    const uint32_t in = atomic_load_explicit(&s->sample_in, memory_order_relaxed);
    const uint32_t depth = in - atomic_load_explicit(&s->sample_out, memory_order_acquire);
    if (depth >= s->size || neu_data_max_frames(sample->boards) == 0u) {
        return false;
    }
    s->samples[s->slot_in] = *sample;
    s->slot_in = s->slot_in + 1u == s->size ? 0u : s->slot_in + 1u;
    atomic_store_explicit(&s->sample_in, in + 1u, memory_order_release);
    if (depth + 1u > s->depth_max) {
        s->depth_max = depth + 1u;
    }
    return true;
}

static bool important(uint8_t type)
{
    return type == NEU_PKT_BEGIN || type == NEU_PKT_CONFIG || type == NEU_PKT_END;
}

bool neu_stream_put_note(neu_stream_t *s, uint8_t type, uint8_t flags, uint32_t session, uint16_t epoch,
                         const void *body, size_t length)
{
    const uint32_t in = atomic_load_explicit(&s->note_in, memory_order_relaxed);
    const uint32_t used = in - atomic_load_explicit(&s->note_out, memory_order_acquire);
    if (length > NEU_NOTE_BODY_MAX || used >= (important(type) ? NEU_NOTE_SLOTS : NEU_NOTE_SLOTS - NEU_NOTE_RESERVED)) {
        s->notes_lost += s->notes_lost != UINT32_MAX;
        return false;
    }
    neu_note_t *note = &s->notes[in % NEU_NOTE_SLOTS];
    note->after = atomic_load_explicit(&s->sample_in, memory_order_relaxed);
    note->session = session;
    note->epoch = epoch;
    note->length = (uint16_t)length;
    note->type = type;
    note->flags = flags;
    memcpy(note->body, body, length);
    atomic_store_explicit(&s->note_in, in + 1u, memory_order_release);
    return true;
}

static size_t finish(neu_stream_t *s, uint8_t type, uint8_t flags, uint32_t session, uint16_t epoch,
                     const uint8_t *body, size_t length, uint8_t *out, size_t capacity)
{
    const neu_common_t common = {s->packet_seq, s->boot_id, (uint8_t)(flags | s->build_flags), epoch, session};
    const size_t size = neu_packet_build(type, &common, body, length, out, capacity);
    if (size != 0u) {
        s->packet_seq++;
    }
    return size;
}

size_t neu_stream_read(neu_stream_t *s, uint8_t *out, size_t capacity, uint32_t min_samples)
{
    if (capacity < NEU_PACKET_MAX) {
        return 0;
    }
    const uint32_t first = atomic_load_explicit(&s->sample_out, memory_order_relaxed);
    /* Samples before notes: a note that was put in before one of these samples is then visible,
     * so DATA can never pass its BEGIN. */
    const uint32_t in = atomic_load_explicit(&s->sample_in, memory_order_acquire);
    uint32_t waiting = in - first;

    const uint32_t note_out = atomic_load_explicit(&s->note_out, memory_order_relaxed);
    bool more_follows = false;
    if (note_out != atomic_load_explicit(&s->note_in, memory_order_acquire)) {
        const neu_note_t *note = &s->notes[note_out % NEU_NOTE_SLOTS];
        const uint32_t before = note->after - first;
        if (before == 0u) {
            const size_t size = finish(s, note->type, note->flags, note->session, note->epoch, note->body,
                                       note->length, out, capacity);
            atomic_store_explicit(&s->note_out, note_out + 1u, memory_order_release);
            return size;
        }
        /* The note may be newer than our look at the sample queue. */
        if (before <= waiting) {
            waiting = before;
            more_follows = true;
        }
    }
    if (waiting == 0u) {
        return 0;
    }

    const neu_sample_t *head = &s->samples[s->slot_out];
    uint32_t slot = s->slot_out;
    const uint32_t max = neu_data_max_frames(head->boards);
    neu_sample_t frames[30];
    uint32_t count = 0;
    while (count < waiting && count < max) {
        const neu_sample_t *next = &s->samples[slot];
        if (!neu_data_same_packet(head, next)) {
            more_follows = true;
            break;
        }
        frames[count++] = *next;
        slot = slot + 1u == s->size ? 0u : slot + 1u;
    }
    if (count == 0u || (count < min_samples && count < max && !more_follows)) {
        return 0;
    }
    uint8_t *body = out + NEU_PACKET_HEAD + NEU_COMMON_SIZE;
    const size_t length = neu_data_encode(frames, (uint8_t)count, body, NEU_BODY_MAX);
    const size_t size = finish(s, NEU_PKT_DATA, frames[0].flags, frames[0].session, frames[0].epoch, body,
                               length, out, capacity);
    s->slot_out = slot;
    atomic_store_explicit(&s->sample_out, first + count, memory_order_release);
    return size;
}

size_t neu_stream_app_packet(neu_stream_t *s, uint8_t type, const void *body, size_t length, uint8_t *out,
                             size_t capacity)
{
    return finish(s, type, 0, 0, 0, body, length, out, capacity);
}

void neu_stream_not_sent(neu_stream_t *s, const uint8_t *packet, size_t length)
{
    const size_t count_at = NEU_PACKET_HEAD + NEU_COMMON_SIZE + 2u;
    if (length > count_at && packet[3] == NEU_PKT_DATA) {
        atomic_fetch_add_explicit(&s->unsent, packet[count_at], memory_order_relaxed);
    }
}
