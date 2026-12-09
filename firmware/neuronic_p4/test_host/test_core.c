#include "neuronic_core.h"

#include <assert.h>
#include <limits.h>
#include <stdio.h>
#include <string.h>

typedef struct {
    unsigned count;
    uint8_t type;
    uint16_t length;
    uint8_t payload[NEURONIC_PACKET_MAX_PAYLOAD];
} received_t;

static void receive_packet(uint8_t type,
                           const uint8_t *payload,
                           uint16_t payload_len,
                           void *context)
{
    received_t *received = context;
    ++received->count;
    received->type = type;
    received->length = payload_len;
    memcpy(received->payload, payload, payload_len);
}

static size_t read_hex_fixture(const char *path, uint8_t *bytes, size_t capacity)
{
    FILE *fixture = fopen(path, "r");
    assert(fixture != NULL);
    size_t length = 0u;
    unsigned value;
    while (fscanf(fixture, "%x", &value) == 1) {
        assert(value <= 0xFFu);
        assert(length < capacity);
        bytes[length++] = (uint8_t)value;
    }
    assert(feof(fixture));
    assert(fclose(fixture) == 0);
    return length;
}

static void check_golden(const char *path, const uint8_t *packet, size_t packet_len)
{
    uint8_t golden[NEURONIC_PACKET_MAX_SIZE];
    const size_t golden_len = read_hex_fixture(path, golden, sizeof(golden));
    assert(golden_len == packet_len);
    assert(memcmp(golden, packet, packet_len) == 0);
}

static void test_crc_vector(void)
{
    static const uint8_t vector[] = "123456789";
    assert(neuronic_crc16_ccitt_false(vector, sizeof(vector) - 1u) == 0x29B1u);
    puts("PASS CRC-16/CCITT-FALSE vector");
}

static void test_packet_round_trip_and_resync(void)
{
    static const uint8_t payload[] = {0x00, 0xA5, 0x5A, 0xFF, 0x42};
    uint8_t packet[NEURONIC_PACKET_MAX_SIZE];
    const size_t packet_len = neuronic_packet_encode(NEURONIC_TYPE_TEXT,
                                                      payload,
                                                      sizeof(payload),
                                                      packet,
                                                      sizeof(packet));
    assert(packet_len == NEURONIC_PACKET_HEADER_SIZE + sizeof(payload) +
                             NEURONIC_PACKET_TRAILER_SIZE);

    received_t received = {0};
    neuronic_decoder_t decoder;
    neuronic_decoder_init(&decoder);
    neuronic_decoder_feed(&decoder, packet, packet_len, receive_packet, &received);
    assert(received.count == 1u);
    assert(received.type == NEURONIC_TYPE_TEXT);
    assert(received.length == sizeof(payload));
    assert(memcmp(received.payload, payload, sizeof(payload)) == 0);

    uint8_t stream[2u + NEURONIC_PACKET_MAX_SIZE * 2u];
    const uint8_t garbage[] = {0x00, 0x11, 0xA5, 0x00};
    memcpy(stream, garbage, sizeof(garbage));
    memcpy(stream + sizeof(garbage), packet, packet_len);
    stream[sizeof(garbage) + packet_len - 1u] ^= 0x01u;
    memcpy(stream + sizeof(garbage) + packet_len, packet, packet_len);
    const size_t stream_len = sizeof(garbage) + 2u * packet_len;

    memset(&received, 0, sizeof(received));
    neuronic_decoder_init(&decoder);
    neuronic_decoder_feed(&decoder, stream, stream_len, receive_packet, &received);
    assert(received.count == 1u);
    assert(received.type == NEURONIC_TYPE_TEXT);
    assert(received.length == sizeof(payload));
    assert(memcmp(received.payload, payload, sizeof(payload)) == 0);
    assert(decoder.crc_errors == 1u);
    assert(decoder.framing_errors != 0u);

    puts("PASS packet round-trip and garbage/CRC resynchronization");
}

static void test_frame_serialization_and_sign_extension(void)
{
    const uint8_t positive[] = {0x7F, 0xFF, 0xFF};
    const uint8_t negative[] = {0x80, 0x00, 0x00};
    const uint8_t minus_one[] = {0xFF, 0xFF, 0xFF};
    assert(neuronic_sign_extend_24(positive) == 8388607);
    assert(neuronic_sign_extend_24(negative) == -8388608);
    assert(neuronic_sign_extend_24(minus_one) == -1);

    neuronic_frame_t frame = {
        .drdy_index = 0x78563412u,
        .t_us = 0x0123456789ABCDEFu,
        .flags = NEURONIC_FLAG_LATE | NEURONIC_FLAG_STATUS_BAD
    };
    for (size_t i = 0; i < NEURONIC_V1_FRAME_RAW_SIZE; ++i) {
        frame.raw[i] = (uint8_t)(i * 3u);
    }
    frame.raw_len = NEURONIC_V1_FRAME_RAW_SIZE;
    uint8_t encoded[NEURONIC_V1_FRAME_WIRE_SIZE];
    neuronic_frame_t decoded = {0};
    assert(neuronic_v1_frame_encode(&frame, encoded));
    assert(neuronic_v1_frame_decode(encoded, &decoded));
    assert(decoded.drdy_index == frame.drdy_index);
    assert(decoded.t_us == frame.t_us);
    assert(decoded.flags == frame.flags);
    assert(memcmp(decoded.raw, frame.raw, NEURONIC_V1_FRAME_RAW_SIZE) == 0);
    frame.raw_len = 21u;
    assert(!neuronic_v1_frame_encode(&frame, encoded)); /* v1 carries 27-byte frames only */
    assert(encoded[0] == 0x12u && encoded[3] == 0x78u);
    assert(encoded[4] == 0xEFu && encoded[11] == 0x01u);
    puts("PASS raw frame encoding and 24-bit sign extension");
}

static void test_ring_buffer_drop_recovery_and_wrap(void)
{
    neuronic_ring_t ring;
    neuronic_frame_t input = {0};
    neuronic_frame_t output = {0};
    neuronic_ring_init(&ring);

    for (uint32_t i = 0; i < NEURONIC_RING_CAPACITY; ++i) {
        input.drdy_index = i;
        assert(neuronic_ring_push(&ring, &input));
    }
    assert(neuronic_ring_depth(&ring) == NEURONIC_RING_CAPACITY);
    assert(!neuronic_ring_push(&ring, &input));
    assert(neuronic_ring_pop(&ring, &output));
    assert(output.drdy_index == 0u);
    input.drdy_index = NEURONIC_RING_CAPACITY + 1u;
    assert(neuronic_ring_push(&ring, &input));
    assert(neuronic_ring_pop(&ring, &output));
    while (neuronic_ring_pop(&ring, &output)) {
        if (output.drdy_index == NEURONIC_RING_CAPACITY + 1u) {
            assert((output.flags & NEURONIC_FLAG_QUEUE_RECOVERED) != 0u);
            input.flags = output.flags;
        }
    }
    assert(neuronic_ring_pop(&ring, &output) == false);
    assert(neuronic_ring_depth(&ring) == 0u);
    assert((input.flags & NEURONIC_FLAG_QUEUE_RECOVERED) != 0u);

    atomic_store(&ring.head, UINT32_MAX - 1u);
    atomic_store(&ring.tail, UINT32_MAX - 1u);
    input.drdy_index = UINT32_MAX;
    input.flags = 0;
    assert(neuronic_ring_push(&ring, &input));
    input.drdy_index = 0u;
    assert(neuronic_ring_push(&ring, &input));
    assert(neuronic_ring_depth(&ring) == 2u);
    assert(neuronic_ring_pop(&ring, &output) && output.drdy_index == UINT32_MAX);
    assert(neuronic_ring_pop(&ring, &output) && output.drdy_index == 0u);
    uint32_t drdy_index = UINT32_MAX;
    ++drdy_index;
    assert(drdy_index == 0u);

    puts("PASS bounded ring drop/recovery and u32 wrap");
}

static void test_register_profiles_and_masks(void)
{
    static const uint8_t expected_channels[4] = {0x55, 0x51, 0x50, 0x03};
    static const uint8_t expected_masks[24] = {
        0x00, 0x67, 0x17, 0x9E, 0xEF,
        0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF,
        0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0x00, 0x00,
        0x0F, 0x20, 0x00, 0x0A
    };
    uint8_t registers[24];
    for (unsigned mode = 0; mode < 4u; ++mode) {
        assert(neuronic_mode_config((neuronic_mode_t)mode, registers));
        assert(registers[0x01] == 0x96u);
        assert(registers[0x02] == (mode == NEURONIC_MODE_TEST ? 0xD0u : 0xC0u));
        assert(registers[0x03] == 0xE8u);
        for (size_t channel = 0; channel < 8; ++channel) {
            assert(registers[0x05 + channel] == expected_channels[mode]);
        }
        assert(registers[0x0D] == 0u && registers[0x0E] == 0u);
        assert(registers[0x0F] == 0u && registers[0x10] == 0u);
        assert(registers[0x11] == 0u && registers[0x14] == 0x0Fu);
        assert(registers[0x15] == 0u && registers[0x16] == 0u);
        assert(registers[0x17] == 0u);
    }
    assert(memcmp(neuronic_register_readback_masks, expected_masks, sizeof(expected_masks)) == 0);
    assert(!neuronic_mode_config((neuronic_mode_t)4, registers));
    puts("PASS mode register images and readback masks");
}

static void test_command_parser(void)
{
    neuronic_command_t command;
    assert(neuronic_parse_command("HELLO", &command) && command.kind == NEURONIC_CMD_HELLO);
    assert(neuronic_parse_command("  MODE TEST\r", &command));
    assert(command.kind == NEURONIC_CMD_MODE && command.mode == NEURONIC_MODE_TEST);
    assert(neuronic_parse_command("SCLK 4000000", &command));
    assert(command.kind == NEURONIC_CMD_SCLK && command.sclk_hz == 4000000u);
    assert(neuronic_parse_command("SCLK\t1000000", &command));
    assert(command.sclk_hz == 1000000u);
    assert(!neuronic_parse_command("MODE BIAS", &command));
    assert(!neuronic_parse_command("SCLK 0", &command));
    assert(!neuronic_parse_command("SCLK 4000001", &command));
    assert(!neuronic_parse_command("SCLK 12x", &command));
    assert(!neuronic_parse_command("START extra", &command));
    assert(!neuronic_parse_command("unknown", &command));
    assert(!neuronic_parse_command("", &command));
    puts("PASS command parser edge cases");
}

static void test_golden_packets(void)
{
    uint8_t packet[NEURONIC_PACKET_MAX_SIZE];
    static const uint8_t text[] = "OK HELLO";
    size_t packet_len = neuronic_packet_encode_version(NEURONIC_PROTOCOL_V1,
                                                       NEURONIC_TYPE_TEXT,
                                                       text,
                                                       sizeof(text) - 1u,
                                                       packet,
                                                       sizeof(packet));
    check_golden("golden/text_ok_hello.hex", packet, packet_len);

    uint8_t regdump[29];
    neuronic_write_u32_le(regdump, 0x01020304u);
    regdump[4] = 24u;
    for (uint8_t i = 0; i < 24u; ++i) {
        regdump[5u + i] = i;
    }
    packet_len = neuronic_packet_encode_version(NEURONIC_PROTOCOL_V1,
                                               NEURONIC_TYPE_REGDUMP,
                                               regdump,
                                               sizeof(regdump),
                                               packet,
                                               sizeof(packet));
    check_golden("golden/regdump_sample.hex", packet, packet_len);

    uint8_t data[6u + NEURONIC_V1_FRAME_WIRE_SIZE];
    neuronic_write_u32_le(data, 0x78563412u);
    data[4] = 1u;
    data[5] = 0u;
    neuronic_frame_t frame = {
        .drdy_index = 7u,
        .t_us = 0x0102030405060708u,
        .flags = 3u,
        .raw_len = NEURONIC_V1_FRAME_RAW_SIZE
    };
    for (uint8_t i = 0; i < NEURONIC_V1_FRAME_RAW_SIZE; ++i) {
        frame.raw[i] = i;
    }
    assert(neuronic_v1_frame_encode(&frame, data + 6u));
    packet_len = neuronic_packet_encode_version(NEURONIC_PROTOCOL_V1,
                                               NEURONIC_TYPE_DATA,
                                               data,
                                               sizeof(data),
                                               packet,
                                               sizeof(packet));
    check_golden("golden/data_one_frame.hex", packet, packet_len);
    puts("PASS golden TEXT, REGDUMP and DATA packet bytes");
}

static void test_stats_and_regdump_payloads(void)
{
    const neuronic_stats_t stats = {
        .session_id = 0x01020304u,
        .uptime_us = 0x0102030405060708u,
        .drdy_isr_count = 1000u,
        .frames_read = 999u,
        .frames_sent = 990u,
        .queue_drops = 1u,
        .late_reads = 2u,
        .status_errors = 3u,
        .spi_errors = 4u,
        .tx_errors = 5u,
        .queue_depth = 9u,
        .queue_capacity = NEURONIC_RING_CAPACITY,
        .battery_mv = -1
    };
    uint8_t payload[NEURONIC_V1_STATS_PAYLOAD_SIZE];
    memset(payload, 0xEE, sizeof(payload));
    neuronic_v1_stats_encode(&stats, payload);
    assert(sizeof(payload) == 52u);
    assert(neuronic_read_u32_le(payload) == stats.session_id);
    assert(neuronic_read_u64_le(payload + 4) == stats.uptime_us);
    assert(neuronic_read_u32_le(payload + 40) == stats.tx_errors);
    assert(neuronic_read_u16_le(payload + 44) == stats.queue_depth);
    assert(neuronic_read_u16_le(payload + 46) == NEURONIC_RING_CAPACITY);
    assert(neuronic_read_u32_le(payload + 48) == 0xFFFFFFFFu);

    uint8_t packet[NEURONIC_PACKET_MAX_SIZE];
    size_t packet_len = neuronic_packet_encode_version(NEURONIC_PROTOCOL_V1,
                                                       NEURONIC_TYPE_STATS,
                                                       payload,
                                                       sizeof(payload),
                                                       packet,
                                                       sizeof(packet));
    assert(packet_len == 60u);
    /* stats_sample.hex was generated by the Python recorder's encoder. */
    check_golden("golden/stats_sample.hex", packet, packet_len);

    uint8_t registers[NEURONIC_REGISTER_COUNT];
    for (uint8_t i = 0; i < NEURONIC_REGISTER_COUNT; ++i) {
        registers[i] = i;
    }
    uint8_t regdump[NEURONIC_V1_REGDUMP_PAYLOAD_SIZE];
    neuronic_v1_regdump_encode(0x01020304u, registers, regdump);
    packet_len = neuronic_packet_encode_version(NEURONIC_PROTOCOL_V1,
                                               NEURONIC_TYPE_REGDUMP,
                                               regdump,
                                               sizeof(regdump),
                                               packet,
                                               sizeof(packet));
    check_golden("golden/regdump_sample.hex", packet, packet_len);
    puts("PASS 52-byte STATS and REGDUMP payload encoders");
}

int main(void)
{
    test_crc_vector();
    test_packet_round_trip_and_resync();
    test_frame_serialization_and_sign_extension();
    test_ring_buffer_drop_recovery_and_wrap();
    test_register_profiles_and_masks();
    test_command_parser();
    test_golden_packets();
    test_stats_and_regdump_payloads();
    puts("All host tests passed.");
    return 0;
}
