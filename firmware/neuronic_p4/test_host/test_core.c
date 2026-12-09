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

    /* F-08: an overflow at the end of one session does not flag the next session's first
     * frame once START clears it. */
    neuronic_ring_init(&ring);
    input.flags = 0;
    for (uint32_t i = 0; i <= NEURONIC_RING_CAPACITY; ++i) {
        (void)neuronic_ring_push(&ring, &input);
    }
    while (neuronic_ring_pop(&ring, &output)) {
    }
    neuronic_ring_clear_recovery(&ring);
    assert(neuronic_ring_push(&ring, &input));
    assert(neuronic_ring_pop(&ring, &output) && (output.flags & NEURONIC_FLAG_QUEUE_RECOVERED) == 0u);

    puts("PASS bounded ring drop/recovery, u32 wrap, recovery cleared between sessions");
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
    /* The parser bounds only the syntax; the build cap (sclk_max_hz) is enforced by
     * neuronic_stack_set_sclk, so the limit lives in one place. */
    assert(neuronic_parse_command("SCLK 4000001", &command) && command.sclk_hz == 4000001u);
    assert(!neuronic_parse_command("SCLK 99999999999", &command));
    assert(neuronic_parse_command("RATE 250", &command) && command.kind == NEURONIC_CMD_RATE &&
           command.rate_sps == 250u);
    assert(neuronic_parse_command("RATE 1000", &command) && command.rate_sps == 1000u);
    assert(!neuronic_parse_command("RATE 2000", &command));
    assert(!neuronic_parse_command("RATE 0", &command));
    assert(!neuronic_parse_command("RATE", &command));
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

/* ---- Protocol v3: the fixtures come from software/neuronic_recorder/goldens.py ---- */

#define G_SESSION 0x78563412u
#define G_EPOCH 0x0102u
static const uint8_t g_flag_cycle[10] = {0x00, 0x01, 0x02, 0x04, 0x08,
                                         0x10, 0x20, 0x40, 0x80, 0xFF};

static int32_t g_code(unsigned k, unsigned slot, unsigned channel)
{
    const int32_t value = (int32_t)((((k + 1u) * 0x010203u * slot) + channel * 0x111u) & 0x7FFFFFu);
    return (channel % 2u) ? -value : value;
}

static uint8_t *g_put_code(uint8_t *cursor, int32_t code)
{
    const uint32_t raw = (uint32_t)code & 0xFFFFFFu;
    cursor[0] = (uint8_t)(raw >> 16);
    cursor[1] = (uint8_t)(raw >> 8);
    cursor[2] = (uint8_t)raw;
    return cursor + 3;
}

/* Rebuilds the goldens.py sample frames independently of the Python generator. */
static void g_frames(uint8_t variant, uint8_t slot_bitmap, unsigned count, neuronic_frame_t *frames)
{
    for (unsigned k = 0; k < count; ++k) {
        neuronic_frame_t *f = &frames[k];
        memset(f, 0, sizeof(*f));
        f->session_id = G_SESSION;
        f->epoch = G_EPOCH;
        f->variant = variant;
        f->slot_bitmap = slot_bitmap;
        f->drdy_index = 1000u + k;
        f->t_us = 0x0102030405060708ull + 4000ull * k;
        f->flags = g_flag_cycle[k % 10u];
        uint8_t *cursor = f->raw;
        if (variant == NEURONIC_VARIANT_A05) {
            f->device_bytes = NEURONIC_ADS1299_8_FRAME_BYTES;
            *cursor++ = 0xC0u;
            *cursor++ = 0x00u;
            *cursor++ = 0x00u;
            for (unsigned c = 0; c < 8u; ++c) {
                cursor = g_put_code(cursor, g_code(k, 1u, c));
            }
        } else {
            f->device_bytes = NEURONIC_ADS1299_6_FRAME_BYTES;
            for (unsigned slot = 1; slot <= NEURONIC_MAX_SLOTS; ++slot) {
                if (!(slot_bitmap & (1u << (slot - 1u)))) {
                    continue;
                }
                *cursor++ = 0xC0u;
                *cursor++ = 0x00u;
                *cursor++ = (uint8_t)((slot << 2) | 0x02u | (k & 1u));
                for (unsigned c = 0; c < 6u; ++c) {
                    cursor = g_put_code(cursor, g_code(k, slot, c));
                }
            }
        }
        f->raw_len = (uint8_t)(cursor - f->raw);
    }
}

static size_t g_wrap(uint8_t type, const uint8_t *payload, size_t length, uint8_t *packet)
{
    const size_t packet_len = neuronic_packet_encode(type, payload, (uint16_t)length, packet,
                                                     NEURONIC_PACKET_MAX_SIZE);
    assert(packet_len == length + 8u);
    assert(packet[2] == NEURONIC_PROTOCOL_V3);
    return packet_len;
}

static const uint8_t *g_payload;
static uint16_t g_payload_len;
static unsigned g_payload_count;
static uint8_t g_payload_buf[NEURONIC_PACKET_MAX_PAYLOAD];
static uint8_t g_payload_type;

static void g_capture(uint8_t type, const uint8_t *payload, uint16_t payload_len, void *context)
{
    (void)context;
    ++g_payload_count;
    g_payload_type = type;
    memcpy(g_payload_buf, payload, payload_len);
    g_payload = g_payload_buf;
    g_payload_len = payload_len;
}

static void check_v3_data_golden(const char *path, uint8_t variant, uint8_t slot_bitmap, unsigned count)
{
    neuronic_frame_t frames[32];
    g_frames(variant, slot_bitmap, count, frames);
    uint8_t payload[NEURONIC_PACKET_MAX_PAYLOAD];
    const size_t payload_len = neuronic_v3_data_encode(frames, (uint8_t)count, payload, sizeof(payload));
    assert(payload_len != 0u);
    uint8_t packet[NEURONIC_PACKET_MAX_SIZE];
    const size_t packet_len = g_wrap(NEURONIC_TYPE_DATA, payload, payload_len, packet);
    check_golden(path, packet, packet_len);

    /* Decode the golden bytes with a fresh decoder: no HELLO and no prior state. */
    uint8_t golden[NEURONIC_PACKET_MAX_SIZE];
    const size_t golden_len = read_hex_fixture(path, golden, sizeof(golden));
    neuronic_decoder_t decoder;
    neuronic_decoder_init(&decoder);
    g_payload_count = 0;
    neuronic_decoder_feed(&decoder, golden, golden_len, g_capture, NULL);
    assert(g_payload_count == 1u && g_payload_type == NEURONIC_TYPE_DATA);
    assert(decoder.last_version == NEURONIC_PROTOCOL_V3);
    neuronic_frame_t decoded[32];
    assert(neuronic_v3_data_decode(g_payload, g_payload_len, decoded, 32u) == (int)count);
    for (unsigned k = 0; k < count; ++k) {
        assert(decoded[k].session_id == G_SESSION && decoded[k].epoch == G_EPOCH);
        assert(decoded[k].variant == variant && decoded[k].slot_bitmap == slot_bitmap);
        assert(decoded[k].device_bytes == frames[k].device_bytes);
        assert(decoded[k].drdy_index == frames[k].drdy_index && decoded[k].t_us == frames[k].t_us);
        assert(decoded[k].flags == frames[k].flags && decoded[k].raw_len == frames[k].raw_len);
        assert(memcmp(decoded[k].raw, frames[k].raw, frames[k].raw_len) == 0);
    }
    /* Round trip: re-encoding the decoded frames reproduces the payload byte for byte. */
    uint8_t again[NEURONIC_PACKET_MAX_PAYLOAD];
    assert(neuronic_v3_data_encode(decoded, (uint8_t)count, again, sizeof(again)) == g_payload_len);
    assert(memcmp(again, g_payload, g_payload_len) == 0);
}

static void test_v3_golden_packets(void)
{
    check_v3_data_golden("golden/data_v3_n1.hex", NEURONIC_VARIANT_A07, 0x01u, 2u);
    check_v3_data_golden("golden/data_v3_n2_gap.hex", NEURONIC_VARIANT_A07, 0x05u, 2u);
    check_v3_data_golden("golden/data_v3_n3_full.hex", NEURONIC_VARIANT_A07, 0x07u, 13u);
    check_v3_data_golden("golden/data_v3_a05.hex", NEURONIC_VARIANT_A05, 0x01u, 1u);

    const neuronic_stats_v3_t stats = {
        .base = {.session_id = G_SESSION,
                 .uptime_us = 0x0102030405060708ull,
                 .drdy_isr_count = 100000u,
                 .frames_read = 99990u,
                 .frames_sent = 99980u,
                 .queue_drops = 1u,
                 .late_reads = 2u,
                 .status_errors = 3u,
                 .spi_errors = 4u,
                 .tx_errors = 5u,
                 .queue_depth = 9u,
                 .queue_capacity = 1024u,
                 .battery_mv = -1},
        .epoch = G_EPOCH,
        .reinits = 0x0201u,
        .drdy_timeouts = 6u,
        .period_anomalies = 7u,
        .frames_discarded = 8u,
        .recovery_attempts_failed = 9u,
        .variant = NEURONIC_VARIANT_A07,
        .slot_bitmap = 0x07u,
        .session_flags = NEURONIC_SESSION_AVDD_LOW | NEURONIC_SESSION_BENCH_INTERNAL_CLOCK,
        .slot_status_bad = {10u, 11u, 12u},
        .slot_mismatch = {13u, 14u, 15u},
        .slot_gpio2_low = {16u, 17u, 18u},
        .slot_stalled = {19u, 20u, 21u},
        .mark_disagree = 22u,
        .ref_faults = 0x01020304u
    };
    uint8_t payload[NEURONIC_PACKET_MAX_PAYLOAD];
    uint8_t packet[NEURONIC_PACKET_MAX_SIZE];
    neuronic_v3_stats_encode(&stats, payload);
    check_golden("golden/stats_v3_sample.hex", packet,
                 g_wrap(NEURONIC_TYPE_STATS, payload, NEURONIC_V3_STATS_PAYLOAD_SIZE, packet));

    uint8_t registers[NEURONIC_REGISTER_COUNT];
    for (uint8_t i = 0; i < NEURONIC_REGISTER_COUNT; ++i) {
        registers[i] = i;
    }
    neuronic_v3_regdump_encode(G_SESSION, G_EPOCH, 2u, registers, payload);
    check_golden("golden/regdump_v3_slot2.hex", packet,
                 g_wrap(NEURONIC_TYPE_REGDUMP, payload, NEURONIC_V3_REGDUMP_PAYLOAD_SIZE, packet));

    const neuronic_mvdd_report_t mvdd = {
        .session_id = G_SESSION,
        .epoch = G_EPOCH,
        .phase = NEURONIC_MVDD_PHASE_START,
        .frames_averaged = 16u,
        .count = 3u,
        .entries = {{1u, 0u, 4660337, 1537911, 5000u, 3300u},
                    {2u, NEURONIC_MVDD_AVDD_LOW, 4380717, 1537911, 4700u, 3300u},
                    {3u, NEURONIC_MVDD_READ_FAILED, -2, -3, 0u, 0u}}
    };
    const size_t mvdd_len = neuronic_v3_mvdd_encode(&mvdd, payload);
    assert(mvdd_len == 9u + 3u * 14u);
    check_golden("golden/mvdd_v3_sample.hex", packet, g_wrap(NEURONIC_TYPE_MVDD, payload, mvdd_len, packet));
    puts("PASS v3 golden DATA (N=1, N=2 gap, N=3 full, A0.5), STATS, REGDUMP, MVDD; DATA decodes without HELLO");
}

static void test_v3_payload_limits(void)
{
    assert(neuronic_v3_frame_wire_size(0x01u, 21u) == 34u);
    assert(neuronic_v3_frame_wire_size(0x05u, 21u) == 55u);
    assert(neuronic_v3_frame_wire_size(0x07u, 21u) == 76u);
    assert(neuronic_v3_frame_wire_size(0x01u, 27u) == 40u);
    assert(neuronic_v3_data_max_frames(0x01u, 21u) == 29u);
    assert(neuronic_v3_data_max_frames(0x03u, 21u) == 18u);
    assert(neuronic_v3_data_max_frames(0x07u, 21u) == 13u);
    assert(neuronic_v3_data_max_frames(0x01u, 27u) == 25u);

    static const struct {
        uint8_t variant, bitmap, max;
    } cases[] = {{NEURONIC_VARIANT_A07, 0x01u, 29u},
                 {NEURONIC_VARIANT_A07, 0x03u, 18u},
                 {NEURONIC_VARIANT_A07, 0x05u, 18u},
                 {NEURONIC_VARIANT_A07, 0x07u, 13u},
                 {NEURONIC_VARIANT_A05, 0x01u, 25u}};
    static neuronic_frame_t frames[32];
    static uint8_t payload[NEURONIC_PACKET_MAX_PAYLOAD + 128u];
    for (size_t i = 0; i < sizeof(cases) / sizeof(cases[0]); ++i) {
        g_frames(cases[i].variant, cases[i].bitmap, cases[i].max + 1u, frames);
        const size_t full = neuronic_v3_data_encode(frames, cases[i].max, payload, sizeof(payload));
        assert(full != 0u && full <= NEURONIC_PACKET_MAX_PAYLOAD);
        assert(neuronic_v3_data_encode(frames, (uint8_t)(cases[i].max + 1u), payload, sizeof(payload)) == 0u);
        /* A header that claims one frame more than fits is refused even if the bytes are there. */
        neuronic_v3_data_encode(frames, cases[i].max, payload, sizeof(payload));
        payload[8] = (uint8_t)(cases[i].max + 1u);
        const size_t frame_size = neuronic_v3_frame_wire_size(cases[i].bitmap, frames[0].device_bytes);
        assert(neuronic_v3_data_decode(payload, full + frame_size, frames, 32u) == -1);
    }

    g_frames(NEURONIC_VARIANT_A07, 0x07u, 2u, frames);
    uint8_t small[NEURONIC_PACKET_MAX_PAYLOAD];
    const size_t len = neuronic_v3_data_encode(frames, 2u, small, sizeof(small));
    assert(len == 10u + 2u * 76u);
    assert(neuronic_v3_data_encode(frames, 2u, small, len - 1u) == 0u); /* capacity */
    neuronic_frame_t out[2];
    assert(neuronic_v3_data_decode(small, len - 1u, out, 2u) == -1);  /* truncated */
    assert(neuronic_v3_data_decode(small, len, out, 1u) == -1);       /* caller space */
    small[8] = 0u;
    assert(neuronic_v3_data_decode(small, len, out, 2u) == -1);       /* zero frames */
    small[8] = 2u;
    small[6] = 0x06u;
    assert(neuronic_v3_data_decode(small, len, out, 2u) == -1);       /* no base */
    small[6] = 0x0Fu;
    assert(neuronic_v3_data_decode(small, len, out, 2u) == -1);       /* slot 4 */
    small[6] = 0x07u;
    small[7] = 27u;
    assert(neuronic_v3_data_decode(small, len, out, 2u) == -1);       /* A0.7 with 27 bytes */
    small[7] = 21u;
    small[9] = 0u;
    assert(neuronic_v3_data_decode(small, len, out, 2u) == -1);       /* unknown variant */
    small[9] = NEURONIC_VARIANT_A05;
    assert(neuronic_v3_data_decode(small, len, out, 2u) == -1);       /* A0.5 with N=3 */
    small[9] = NEURONIC_VARIANT_A07;
    assert(neuronic_v3_data_decode(small, len, out, 2u) == 2);

    /* Mixed metadata never shares a packet. */
    frames[1].epoch = (uint16_t)(frames[0].epoch + 1u);
    assert(neuronic_v3_data_encode(frames, 2u, small, sizeof(small)) == 0u);
    g_frames(NEURONIC_VARIANT_A07, 0x07u, 2u, frames);
    frames[1].raw_len = 63u - 21u;
    assert(neuronic_v3_data_encode(frames, 2u, small, sizeof(small)) == 0u);
    puts("PASS v3 payload limits (29/18/13/25 frames) and malformed DATA headers");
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
    test_v3_golden_packets();
    test_v3_payload_limits();
    puts("All host tests passed.");
    return 0;
}
