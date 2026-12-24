#include "neu_queue.h"

#include <string.h>

_Static_assert(ATOMIC_INT_LOCK_FREE == 2, "the queues need lock-free 32-bit counters");
_Static_assert((NEU_EDGE_SLOTS & (NEU_EDGE_SLOTS - 1u)) == 0u, "power of two");
_Static_assert(NEU_LINE_MAX <= UINT8_MAX, "length of a line");

void neu_edges_arm(neu_edges_t *q, uint32_t mask, uint64_t now)
{
    neu_edges_disarm(q, mask);
    for (unsigned i = 0; i < NEU_EDGE_COUNT; ++i) {
        if ((mask >> i & 1u) != 0u) {
            q->since[i] = now;
            atomic_store_explicit(&q->lost[i], 0u, memory_order_relaxed);
        }
    }
    atomic_fetch_or_explicit(&q->armed, mask, memory_order_release);
}

void neu_edges_disarm(neu_edges_t *q, uint32_t mask)
{
    atomic_fetch_and_explicit(&q->armed, ~mask, memory_order_acq_rel);
}

static bool counts(const neu_edges_t *q, neu_edge_t source, uint64_t ticks)
{
    return (atomic_load_explicit(&q->armed, memory_order_acquire) >> source & 1u) != 0u &&
           ticks >= q->since[source];
}

bool neu_edges_put(neu_edges_t *q, neu_edge_t source, uint64_t ticks)
{
    if ((unsigned)source >= NEU_EDGE_COUNT || !counts(q, source, ticks)) {
        return false;
    }
    const uint32_t in = atomic_load_explicit(&q->in, memory_order_relaxed);
    if (in - atomic_load_explicit(&q->out, memory_order_acquire) == NEU_EDGE_SLOTS) {
        atomic_fetch_add_explicit(&q->lost[source], 1u, memory_order_relaxed);
        return true;
    }
    q->slots[in % NEU_EDGE_SLOTS] = (neu_edge_event_t){source, ticks};
    atomic_store_explicit(&q->in, in + 1u, memory_order_release);
    return true;
}

bool neu_edges_pop(neu_edges_t *q, neu_edge_event_t *event)
{
    uint32_t out = atomic_load_explicit(&q->out, memory_order_relaxed);
    while (out != atomic_load_explicit(&q->in, memory_order_acquire)) {
        *event = q->slots[out % NEU_EDGE_SLOTS];
        atomic_store_explicit(&q->out, ++out, memory_order_release);
        if (counts(q, event->source, event->ticks)) {
            return true;
        }
    }
    return false;
}

uint32_t neu_edges_lost(const neu_edges_t *q, neu_edge_t source)
{
    return (unsigned)source < NEU_EDGE_COUNT ? atomic_load_explicit(&q->lost[source], memory_order_relaxed) : 0u;
}

bool neu_lines_full(const neu_lines_t *q)
{
    return atomic_load_explicit(&q->in, memory_order_acquire) -
               atomic_load_explicit(&q->out, memory_order_acquire) == NEU_LINE_SLOTS;
}

bool neu_lines_put(neu_lines_t *q, const char *text, size_t length, bool from_usb)
{
    if (length > NEU_LINE_MAX || neu_lines_full(q)) {
        return false;
    }
    const uint32_t in = atomic_load_explicit(&q->in, memory_order_relaxed);
    memcpy(q->slots[in % NEU_LINE_SLOTS].text, text, length);
    q->slots[in % NEU_LINE_SLOTS].length = (uint8_t)length;
    q->slots[in % NEU_LINE_SLOTS].from_usb = from_usb;
    atomic_store_explicit(&q->in, in + 1u, memory_order_release);
    return true;
}

bool neu_lines_pop(neu_lines_t *q, char *text, size_t *length, bool *from_usb)
{
    const uint32_t out = atomic_load_explicit(&q->out, memory_order_relaxed);
    if (out == atomic_load_explicit(&q->in, memory_order_acquire)) {
        return false;
    }
    const size_t n = q->slots[out % NEU_LINE_SLOTS].length;
    memcpy(text, q->slots[out % NEU_LINE_SLOTS].text, n);
    neu_wipe(q->slots[out % NEU_LINE_SLOTS].text, n);
    *length = n;
    *from_usb = q->slots[out % NEU_LINE_SLOTS].from_usb;
    atomic_store_explicit(&q->out, out + 1u, memory_order_release);
    return true;
}

void neu_wipe(void *data, size_t length)
{
    volatile uint8_t *p = data;
    while (length-- != 0u) {
        *p++ = 0;
    }
}
