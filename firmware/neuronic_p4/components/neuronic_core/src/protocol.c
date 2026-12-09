#include "neuronic_core.h"

#include <string.h>

uint16_t neuronic_crc16_ccitt_false(const uint8_t *data, size_t length)
{
    uint16_t crc = 0xFFFFu;

    for (size_t i = 0; i < length; ++i) {
        crc ^= (uint16_t)data[i] << 8;
        for (unsigned bit = 0; bit < 8; ++bit) {
            crc = (crc & 0x8000u) != 0u
                      ? (uint16_t)((crc << 1) ^ 0x1021u)
                      : (uint16_t)(crc << 1);
        }
    }
    return crc;
}

static bool version_supported(uint8_t version)
{
    return version == NEURONIC_PROTOCOL_V1 || version == NEURONIC_PROTOCOL_V3;
}

size_t neuronic_packet_encode(uint8_t type,
                              const uint8_t *payload,
                              uint16_t payload_len,
                              uint8_t *output,
                              size_t output_capacity)
{
    return neuronic_packet_encode_version(NEURONIC_PROTOCOL_VERSION,
                                          type,
                                          payload,
                                          payload_len,
                                          output,
                                          output_capacity);
}

size_t neuronic_packet_encode_version(uint8_t version,
                                      uint8_t type,
                                      const uint8_t *payload,
                                      uint16_t payload_len,
                                      uint8_t *output,
                                      size_t output_capacity)
{
    const size_t packet_len = NEURONIC_PACKET_HEADER_SIZE + (size_t)payload_len +
                              NEURONIC_PACKET_TRAILER_SIZE;
    if (output == NULL || !version_supported(version) ||
        payload_len > NEURONIC_PACKET_MAX_PAYLOAD ||
        (payload_len != 0u && payload == NULL) || output_capacity < packet_len) {
        return 0;
    }

    output[0] = NEURONIC_PACKET_SYNC_0;
    output[1] = NEURONIC_PACKET_SYNC_1;
    output[2] = version;
    output[3] = type;
    neuronic_write_u16_le(output + 4, payload_len);
    if (payload_len != 0u) {
        memcpy(output + NEURONIC_PACKET_HEADER_SIZE, payload, payload_len);
    }
    const uint16_t crc = neuronic_crc16_ccitt_false(output + 2, 4u + payload_len);
    neuronic_write_u16_le(output + NEURONIC_PACKET_HEADER_SIZE + payload_len, crc);
    return packet_len;
}

static void discard_prefix(neuronic_decoder_t *decoder, size_t count)
{
    if (count >= decoder->length) {
        decoder->length = 0;
        return;
    }
    memmove(decoder->bytes, decoder->bytes + count, decoder->length - count);
    decoder->length -= count;
}

static void decode_buffer(neuronic_decoder_t *decoder,
                          neuronic_packet_callback_t callback,
                          void *context)
{
    for (;;) {
        size_t sync = 0;
        while (sync + 1u < decoder->length &&
               !(decoder->bytes[sync] == NEURONIC_PACKET_SYNC_0 &&
                 decoder->bytes[sync + 1u] == NEURONIC_PACKET_SYNC_1)) {
            ++sync;
        }

        if (sync != 0u) {
            discard_prefix(decoder, sync);
            ++decoder->framing_errors;
        }
        if (decoder->length < 2u) {
            return;
        }
        if (decoder->bytes[0] != NEURONIC_PACKET_SYNC_0 ||
            decoder->bytes[1] != NEURONIC_PACKET_SYNC_1) {
            discard_prefix(decoder, 1u);
            ++decoder->framing_errors;
            continue;
        }
        if (decoder->length < NEURONIC_PACKET_HEADER_SIZE) {
            return;
        }
        if (!version_supported(decoder->bytes[2])) {
            discard_prefix(decoder, 1u);
            ++decoder->framing_errors;
            continue;
        }

        const uint16_t payload_len = neuronic_read_u16_le(decoder->bytes + 4);
        if (payload_len > NEURONIC_PACKET_MAX_PAYLOAD) {
            discard_prefix(decoder, 1u);
            ++decoder->framing_errors;
            continue;
        }
        const size_t packet_len = NEURONIC_PACKET_HEADER_SIZE + (size_t)payload_len +
                                  NEURONIC_PACKET_TRAILER_SIZE;
        if (decoder->length < packet_len) {
            return;
        }

        const uint16_t expected_crc = neuronic_read_u16_le(decoder->bytes + packet_len - 2u);
        const uint16_t actual_crc = neuronic_crc16_ccitt_false(decoder->bytes + 2u,
                                                                4u + payload_len);
        if (expected_crc != actual_crc) {
            discard_prefix(decoder, 1u);
            ++decoder->crc_errors;
            continue;
        }
        decoder->last_version = decoder->bytes[2];
        if (callback != NULL) {
            callback(decoder->bytes[3],
                     decoder->bytes + NEURONIC_PACKET_HEADER_SIZE,
                     payload_len,
                     context);
        }
        discard_prefix(decoder, packet_len);
    }
}

void neuronic_decoder_init(neuronic_decoder_t *decoder)
{
    if (decoder != NULL) {
        memset(decoder, 0, sizeof(*decoder));
    }
}

void neuronic_decoder_feed(neuronic_decoder_t *decoder,
                           const uint8_t *data,
                           size_t length,
                           neuronic_packet_callback_t callback,
                           void *context)
{
    if (decoder == NULL || (length != 0u && data == NULL)) {
        return;
    }

    for (size_t i = 0; i < length; ++i) {
        if (decoder->length == sizeof(decoder->bytes)) {
            discard_prefix(decoder, 1u);
            ++decoder->framing_errors;
        }
        decoder->bytes[decoder->length++] = data[i];
        decode_buffer(decoder, callback, context);
    }
}
