#include "neuronic_core.h"

#include <string.h>

/* Protocol v3 payloads (firmware/PROTOCOL.md). All integers little-endian. */

_Static_assert(NEURONIC_V3_DATA_HEADER_SIZE == 10u, "v3 DATA header is 10 bytes");
_Static_assert(NEURONIC_V3_FRAME_HEADER_SIZE == 13u, "frame header is idx + t_us + flags");
_Static_assert(NEURONIC_V3_DATA_HEADER_SIZE + 13u * (13u + 3u * 21u) <= NEURONIC_PACKET_MAX_PAYLOAD,
               "13 three-module frames fit one DATA payload (interface-a07.json)");

uint8_t neuronic_slot_count(uint8_t slot_bitmap)
{
    uint8_t count = 0;
    for (unsigned slot = 0; slot < NEURONIC_MAX_SLOTS; ++slot) {
        count = (uint8_t)(count + ((slot_bitmap >> slot) & 1u));
    }
    return count;
}

bool neuronic_v3_layout_valid(uint8_t variant, uint8_t slot_bitmap, uint8_t device_bytes)
{
    if (variant == NEURONIC_VARIANT_A05) {
        return slot_bitmap == 0x01u && device_bytes == NEURONIC_ADS1299_8_FRAME_BYTES;
    }
    if (variant == NEURONIC_VARIANT_A07) {
        /* The base (slot 1) is always present; expansions may leave a gap (base + slot 3). */
        return (slot_bitmap & 0x01u) != 0u && (slot_bitmap & ~0x07u) == 0u &&
               device_bytes == NEURONIC_ADS1299_6_FRAME_BYTES;
    }
    return false;
}

size_t neuronic_v3_frame_wire_size(uint8_t slot_bitmap, uint8_t device_bytes)
{
    return NEURONIC_V3_FRAME_HEADER_SIZE +
           (size_t)neuronic_slot_count(slot_bitmap) * (size_t)device_bytes;
}

uint8_t neuronic_v3_data_max_frames(uint8_t slot_bitmap, uint8_t device_bytes)
{
    const size_t frame_size = neuronic_v3_frame_wire_size(slot_bitmap, device_bytes);
    const size_t max = (NEURONIC_PACKET_MAX_PAYLOAD - NEURONIC_V3_DATA_HEADER_SIZE) / frame_size;
    return max > 255u ? 255u : (uint8_t)max;
}

size_t neuronic_v3_data_encode(const neuronic_frame_t *frames,
                               uint8_t count,
                               uint8_t *output,
                               size_t output_capacity)
{
    if (frames == NULL || output == NULL || count == 0u) {
        return 0;
    }
    const neuronic_frame_t *first = &frames[0];
    if (!neuronic_v3_layout_valid(first->variant, first->slot_bitmap, first->device_bytes)) {
        return 0;
    }
    const size_t raw_len = (size_t)neuronic_slot_count(first->slot_bitmap) * first->device_bytes;
    const size_t frame_size = NEURONIC_V3_FRAME_HEADER_SIZE + raw_len;
    const size_t total = NEURONIC_V3_DATA_HEADER_SIZE + (size_t)count * frame_size;
    if (count > neuronic_v3_data_max_frames(first->slot_bitmap, first->device_bytes) ||
        total > output_capacity) {
        return 0;
    }
    for (uint8_t i = 0; i < count; ++i) {
        const neuronic_frame_t *f = &frames[i];
        if (f->session_id != first->session_id || f->epoch != first->epoch ||
            f->variant != first->variant || f->slot_bitmap != first->slot_bitmap ||
            f->device_bytes != first->device_bytes || f->raw_len != raw_len) {
            return 0;
        }
    }

    neuronic_write_u32_le(output, first->session_id);
    neuronic_write_u16_le(output + 4, first->epoch);
    output[6] = first->slot_bitmap;
    output[7] = first->device_bytes;
    output[8] = count;
    output[9] = first->variant;
    uint8_t *cursor = output + NEURONIC_V3_DATA_HEADER_SIZE;
    for (uint8_t i = 0; i < count; ++i) {
        neuronic_write_u32_le(cursor, frames[i].drdy_index);
        neuronic_write_u64_le(cursor + 4, frames[i].t_us);
        cursor[12] = frames[i].flags;
        memcpy(cursor + NEURONIC_V3_FRAME_HEADER_SIZE, frames[i].raw, raw_len);
        cursor += frame_size;
    }
    return total;
}

int neuronic_v3_data_decode(const uint8_t *payload,
                            size_t length,
                            neuronic_frame_t *frames,
                            size_t max_frames)
{
    if (payload == NULL || length < NEURONIC_V3_DATA_HEADER_SIZE) {
        return -1;
    }
    const uint8_t slot_bitmap = payload[6];
    const uint8_t device_bytes = payload[7];
    const uint8_t count = payload[8];
    const uint8_t variant = payload[9];
    if (!neuronic_v3_layout_valid(variant, slot_bitmap, device_bytes) || count == 0u ||
        count > neuronic_v3_data_max_frames(slot_bitmap, device_bytes)) {
        return -1;
    }
    const size_t frame_size = neuronic_v3_frame_wire_size(slot_bitmap, device_bytes);
    if (length != NEURONIC_V3_DATA_HEADER_SIZE + (size_t)count * frame_size) {
        return -1;
    }
    if (frames == NULL || max_frames < count) {
        return -1;
    }
    const uint8_t *cursor = payload + NEURONIC_V3_DATA_HEADER_SIZE;
    for (uint8_t i = 0; i < count; ++i) {
        neuronic_frame_t *f = &frames[i];
        memset(f, 0, sizeof(*f));
        f->session_id = neuronic_read_u32_le(payload);
        f->epoch = neuronic_read_u16_le(payload + 4);
        f->slot_bitmap = slot_bitmap;
        f->device_bytes = device_bytes;
        f->variant = variant;
        f->drdy_index = neuronic_read_u32_le(cursor);
        f->t_us = neuronic_read_u64_le(cursor + 4);
        f->flags = cursor[12];
        f->raw_len = (uint8_t)(frame_size - NEURONIC_V3_FRAME_HEADER_SIZE);
        memcpy(f->raw, cursor + NEURONIC_V3_FRAME_HEADER_SIZE, f->raw_len);
        cursor += frame_size;
    }
    return count;
}

_Static_assert(NEURONIC_V3_STATS_PAYLOAD_SIZE == 132u, "v3 STATS layout");

void neuronic_v3_stats_encode(const neuronic_stats_v3_t *stats,
                              uint8_t output[NEURONIC_V3_STATS_PAYLOAD_SIZE])
{
    neuronic_v1_stats_encode(&stats->base, output);
    neuronic_write_u16_le(output + 52, stats->epoch);
    neuronic_write_u16_le(output + 54, stats->reinits);
    neuronic_write_u32_le(output + 56, stats->drdy_timeouts);
    neuronic_write_u32_le(output + 60, stats->period_anomalies);
    neuronic_write_u32_le(output + 64, stats->frames_discarded);
    neuronic_write_u32_le(output + 68, stats->recovery_attempts_failed);
    output[72] = stats->variant;
    output[73] = stats->slot_bitmap;
    output[74] = stats->session_flags;
    output[75] = 0u;
    for (unsigned slot = 0; slot < NEURONIC_MAX_SLOTS; ++slot) {
        neuronic_write_u32_le(output + 76 + 4 * slot, stats->slot_status_bad[slot]);
        neuronic_write_u32_le(output + 88 + 4 * slot, stats->slot_mismatch[slot]);
        neuronic_write_u32_le(output + 100 + 4 * slot, stats->slot_gpio2_low[slot]);
        neuronic_write_u32_le(output + 112 + 4 * slot, stats->slot_stalled[slot]);
    }
    neuronic_write_u32_le(output + 124, stats->mark_disagree);
    neuronic_write_u32_le(output + 128, stats->ref_faults);
}

void neuronic_v3_regdump_encode(uint32_t session_id,
                                uint16_t epoch,
                                uint8_t slot,
                                const uint8_t registers[NEURONIC_REGISTER_COUNT],
                                uint8_t output[NEURONIC_V3_REGDUMP_PAYLOAD_SIZE])
{
    neuronic_write_u32_le(output, session_id);
    neuronic_write_u16_le(output + 4, epoch);
    output[6] = slot;
    output[7] = (uint8_t)NEURONIC_REGISTER_COUNT;
    memcpy(output + 8, registers, NEURONIC_REGISTER_COUNT);
}

size_t neuronic_v3_mvdd_encode(const neuronic_mvdd_report_t *report,
                               uint8_t output[NEURONIC_V3_MVDD_MAX_PAYLOAD])
{
    if (report == NULL || output == NULL || report->count > NEURONIC_MAX_SLOTS) {
        return 0;
    }
    neuronic_write_u32_le(output, report->session_id);
    neuronic_write_u16_le(output + 4, report->epoch);
    output[6] = report->phase;
    output[7] = report->frames_averaged;
    output[8] = report->count;
    uint8_t *cursor = output + NEURONIC_V3_MVDD_HEADER_SIZE;
    for (uint8_t i = 0; i < report->count; ++i) {
        const neuronic_mvdd_entry_t *e = &report->entries[i];
        cursor[0] = e->slot;
        cursor[1] = e->flags;
        neuronic_write_u32_le(cursor + 2, (uint32_t)e->avdd_code);
        neuronic_write_u32_le(cursor + 6, (uint32_t)e->dvdd_code);
        neuronic_write_u16_le(cursor + 10, e->avdd_mv);
        neuronic_write_u16_le(cursor + 12, e->dvdd_mv);
        cursor += NEURONIC_V3_MVDD_ENTRY_SIZE;
    }
    return NEURONIC_V3_MVDD_HEADER_SIZE + (size_t)report->count * NEURONIC_V3_MVDD_ENTRY_SIZE;
}
