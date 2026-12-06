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

void neuronic_frame_encode(const neuronic_frame_t *frame, uint8_t output[NEURONIC_FRAME_WIRE_SIZE])
{
    neuronic_write_u32_le(output, frame->drdy_index);
    neuronic_write_u64_le(output + 4, frame->t_us);
    output[12] = frame->flags;
    for (size_t i = 0; i < NEURONIC_FRAME_RAW_SIZE; ++i) {
        output[13 + i] = frame->raw[i];
    }
}

bool neuronic_frame_decode(const uint8_t input[NEURONIC_FRAME_WIRE_SIZE], neuronic_frame_t *frame)
{
    if (frame == NULL) {
        return false;
    }

    frame->drdy_index = neuronic_read_u32_le(input);
    frame->t_us = neuronic_read_u64_le(input + 4);
    frame->flags = input[12];
    for (size_t i = 0; i < NEURONIC_FRAME_RAW_SIZE; ++i) {
        frame->raw[i] = input[13 + i];
    }
    return true;
}

int32_t neuronic_sign_extend_24(const uint8_t bytes[3])
{
    const uint32_t value = ((uint32_t)bytes[0] << 16) |
                           ((uint32_t)bytes[1] << 8) |
                           (uint32_t)bytes[2];
    return (value & 0x800000u) != 0u ? (int32_t)(value - 0x1000000u) : (int32_t)value;
}
