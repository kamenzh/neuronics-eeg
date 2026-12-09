#include "neuronic_core.h"

void neuronic_write_u16_le(uint8_t *out, uint16_t value)
{
    out[0] = (uint8_t)value;
    out[1] = (uint8_t)(value >> 8);
}

void neuronic_write_u32_le(uint8_t *out, uint32_t value)
{
    out[0] = (uint8_t)value;
    out[1] = (uint8_t)(value >> 8);
    out[2] = (uint8_t)(value >> 16);
    out[3] = (uint8_t)(value >> 24);
}

void neuronic_write_u64_le(uint8_t *out, uint64_t value)
{
    neuronic_write_u32_le(out, (uint32_t)value);
    neuronic_write_u32_le(out + 4, (uint32_t)(value >> 32));
}

uint16_t neuronic_read_u16_le(const uint8_t *in)
{
    return (uint16_t)(in[0] | ((uint16_t)in[1] << 8));
}

uint32_t neuronic_read_u32_le(const uint8_t *in)
{
    return (uint32_t)in[0] |
           ((uint32_t)in[1] << 8) |
           ((uint32_t)in[2] << 16) |
           ((uint32_t)in[3] << 24);
}

uint64_t neuronic_read_u64_le(const uint8_t *in)
{
    return (uint64_t)neuronic_read_u32_le(in) |
           ((uint64_t)neuronic_read_u32_le(in + 4) << 32);
}

bool neuronic_v1_frame_encode(const neuronic_frame_t *frame,
                              uint8_t output[NEURONIC_V1_FRAME_WIRE_SIZE])
{
    if (frame == NULL || output == NULL || frame->raw_len != NEURONIC_V1_FRAME_RAW_SIZE) {
        return false;
    }
    neuronic_write_u32_le(output, frame->drdy_index);
    neuronic_write_u64_le(output + 4, frame->t_us);
    output[12] = frame->flags;
    for (size_t i = 0; i < NEURONIC_V1_FRAME_RAW_SIZE; ++i) {
        output[13 + i] = frame->raw[i];
    }
    return true;
}

bool neuronic_v1_frame_decode(const uint8_t input[NEURONIC_V1_FRAME_WIRE_SIZE],
                              neuronic_frame_t *frame)
{
    if (input == NULL || frame == NULL) {
        return false;
    }

    frame->drdy_index = neuronic_read_u32_le(input);
    frame->t_us = neuronic_read_u64_le(input + 4);
    frame->flags = input[12];
    frame->raw_len = NEURONIC_V1_FRAME_RAW_SIZE;
    for (size_t i = 0; i < NEURONIC_V1_FRAME_RAW_SIZE; ++i) {
        frame->raw[i] = input[13 + i];
    }
    frame->variant = NEURONIC_VARIANT_A05;
    frame->slot_bitmap = 0x01u;
    frame->device_bytes = NEURONIC_ADS1299_8_FRAME_BYTES;
    frame->epoch = 0u;
    return true;
}

int32_t neuronic_sign_extend_24(const uint8_t bytes[3])
{
    const uint32_t value = ((uint32_t)bytes[0] << 16) |
                           ((uint32_t)bytes[1] << 8) |
                           (uint32_t)bytes[2];
    return (value & 0x800000u) != 0u ? (int32_t)(value - 0x1000000u) : (int32_t)value;
}

_Static_assert(NEURONIC_V1_STATS_PAYLOAD_SIZE == 48u + 4u,
               "STATS ends with the i32 battery_mv at offset 48");

void neuronic_v1_stats_encode(const neuronic_stats_t *stats,
                              uint8_t output[NEURONIC_V1_STATS_PAYLOAD_SIZE])
{
    neuronic_write_u32_le(output, stats->session_id);
    neuronic_write_u64_le(output + 4, stats->uptime_us);
    neuronic_write_u32_le(output + 12, stats->drdy_isr_count);
    neuronic_write_u32_le(output + 16, stats->frames_read);
    neuronic_write_u32_le(output + 20, stats->frames_sent);
    neuronic_write_u32_le(output + 24, stats->queue_drops);
    neuronic_write_u32_le(output + 28, stats->late_reads);
    neuronic_write_u32_le(output + 32, stats->status_errors);
    neuronic_write_u32_le(output + 36, stats->spi_errors);
    neuronic_write_u32_le(output + 40, stats->tx_errors);
    neuronic_write_u16_le(output + 44, stats->queue_depth);
    neuronic_write_u16_le(output + 46, stats->queue_capacity);
    neuronic_write_u32_le(output + 48, (uint32_t)stats->battery_mv);
}

void neuronic_v1_regdump_encode(uint32_t session_id,
                                const uint8_t registers[NEURONIC_REGISTER_COUNT],
                                uint8_t output[NEURONIC_V1_REGDUMP_PAYLOAD_SIZE])
{
    neuronic_write_u32_le(output, session_id);
    output[4] = (uint8_t)NEURONIC_REGISTER_COUNT;
    for (size_t i = 0; i < NEURONIC_REGISTER_COUNT; ++i) {
        output[5u + i] = registers[i];
    }
}
