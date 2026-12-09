#include "neuronic_core.h"

#include <string.h>

_Static_assert((NEURONIC_RING_CAPACITY & (NEURONIC_RING_CAPACITY - 1u)) == 0u,
               "ring capacity must be a power of two");
_Static_assert(NEURONIC_RING_CAPACITY >= 500u,
               "ring capacity must hold at least two seconds at 250 SPS");

void neuronic_ring_init(neuronic_ring_t *ring)
{
    if (ring == NULL) {
        return;
    }
    atomic_init(&ring->head, 0u);
    atomic_init(&ring->tail, 0u);
    ring->recovery_pending = false;
    memset(ring->frames, 0, sizeof(ring->frames));
}

bool neuronic_ring_push(neuronic_ring_t *ring, const neuronic_frame_t *frame)
{
    if (ring == NULL || frame == NULL) {
        return false;
    }

    const uint32_t head = atomic_load_explicit(&ring->head, memory_order_relaxed);
    const uint32_t tail = atomic_load_explicit(&ring->tail, memory_order_acquire);
    if ((uint32_t)(head - tail) >= NEURONIC_RING_CAPACITY) {
        ring->recovery_pending = true;
        return false;
    }

    neuronic_frame_t stored = *frame;
    if (ring->recovery_pending) {
        stored.flags |= NEURONIC_FLAG_QUEUE_RECOVERED;
    }
    ring->frames[head & (NEURONIC_RING_CAPACITY - 1u)] = stored;
    atomic_store_explicit(&ring->head, head + 1u, memory_order_release);
    ring->recovery_pending = false;
    return true;
}

bool neuronic_ring_pop(neuronic_ring_t *ring, neuronic_frame_t *frame)
{
    if (ring == NULL || frame == NULL) {
        return false;
    }

    const uint32_t tail = atomic_load_explicit(&ring->tail, memory_order_relaxed);
    const uint32_t head = atomic_load_explicit(&ring->head, memory_order_acquire);
    if (tail == head) {
        return false;
    }

    *frame = ring->frames[tail & (NEURONIC_RING_CAPACITY - 1u)];
    atomic_store_explicit(&ring->tail, tail + 1u, memory_order_release);
    return true;
}

void neuronic_ring_clear_recovery(neuronic_ring_t *ring)
{
    if (ring != NULL) {
        ring->recovery_pending = false;
    }
}

uint16_t neuronic_ring_depth(const neuronic_ring_t *ring)
{
    if (ring == NULL) {
        return 0u;
    }
    const uint32_t head = atomic_load_explicit(&ring->head, memory_order_acquire);
    const uint32_t tail = atomic_load_explicit(&ring->tail, memory_order_acquire);
    const uint32_t depth = head - tail;
    return depth > UINT16_MAX ? UINT16_MAX : (uint16_t)depth;
}
