#ifndef NEURONIC_CORE_H
#define NEURONIC_CORE_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdatomic.h>

#define NEURONIC_PROTOCOL_VERSION 1u
#define NEURONIC_PACKET_SYNC_0 0xA5u
#define NEURONIC_PACKET_SYNC_1 0x5Au
#define NEURONIC_PACKET_MAX_PAYLOAD 1024u
#define NEURONIC_PACKET_HEADER_SIZE 6u
#define NEURONIC_PACKET_TRAILER_SIZE 2u
#define NEURONIC_PACKET_MAX_SIZE \
    (NEURONIC_PACKET_HEADER_SIZE + NEURONIC_PACKET_MAX_PAYLOAD + NEURONIC_PACKET_TRAILER_SIZE)
#define NEURONIC_FRAME_RAW_SIZE 27u
#define NEURONIC_FRAME_WIRE_SIZE 40u
#define NEURONIC_DATA_MAX_FRAMES 25u
#define NEURONIC_RING_CAPACITY 512u
#define NEURONIC_REGISTER_COUNT 24u
#define NEURONIC_STATS_PAYLOAD_SIZE 52u
#define NEURONIC_REGDUMP_PAYLOAD_SIZE (5u + NEURONIC_REGISTER_COUNT)

#define NEURONIC_FLAG_LATE 0x01u
#define NEURONIC_FLAG_STATUS_BAD 0x02u
#define NEURONIC_FLAG_QUEUE_RECOVERED 0x04u

enum {
    NEURONIC_TYPE_DATA = 0x01,
    NEURONIC_TYPE_STATS = 0x02,
    NEURONIC_TYPE_REGDUMP = 0x03,
    NEURONIC_TYPE_TEXT = 0x04,
    NEURONIC_TYPE_HELLO = 0x05
};

typedef struct {
    uint32_t drdy_index;
    uint64_t t_us;
    uint8_t flags;
    uint8_t raw[NEURONIC_FRAME_RAW_SIZE];
    /* Session that captured the frame. It is not part of the 40-byte FRAME; the
     * DATA header carries it, so one DATA packet never mixes two sessions. */
    uint32_t session_id;
} neuronic_frame_t;

typedef void (*neuronic_packet_callback_t)(uint8_t type,
                                            const uint8_t *payload,
                                            uint16_t payload_len,
                                            void *context);

typedef struct {
    uint8_t bytes[NEURONIC_PACKET_MAX_SIZE];
    size_t length;
    uint32_t crc_errors;
    uint32_t framing_errors;
} neuronic_decoder_t;

typedef struct {
    _Atomic uint32_t head;
    _Atomic uint32_t tail;
    bool recovery_pending;
    neuronic_frame_t frames[NEURONIC_RING_CAPACITY];
} neuronic_ring_t;

typedef enum {
    NEURONIC_MODE_TEST = 0,
    NEURONIC_MODE_SHORT,
    NEURONIC_MODE_NORMAL,
    NEURONIC_MODE_MVDD
} neuronic_mode_t;

typedef enum {
    NEURONIC_CMD_INVALID = 0,
    NEURONIC_CMD_HELLO,
    NEURONIC_CMD_WAKE,
    NEURONIC_CMD_MODE,
    NEURONIC_CMD_START,
    NEURONIC_CMD_STOP,
    NEURONIC_CMD_SLEEP,
    NEURONIC_CMD_REGDUMP,
    NEURONIC_CMD_STATS,
    NEURONIC_CMD_SCLK
} neuronic_command_kind_t;

typedef struct {
    neuronic_command_kind_t kind;
    neuronic_mode_t mode;
    uint32_t sclk_hz;
} neuronic_command_t;

typedef struct {
    uint32_t session_id;
    uint64_t uptime_us;
    uint32_t drdy_isr_count;
    uint32_t frames_read;
    uint32_t frames_sent;
    uint32_t queue_drops;
    uint32_t late_reads;
    uint32_t status_errors;
    uint32_t spi_errors;
    uint32_t tx_errors;
    uint16_t queue_depth;
    uint16_t queue_capacity;
    int32_t battery_mv;
} neuronic_stats_t;

extern const uint8_t neuronic_register_readback_masks[24];

uint16_t neuronic_crc16_ccitt_false(const uint8_t *data, size_t length);
size_t neuronic_packet_encode(uint8_t type,
                              const uint8_t *payload,
                              uint16_t payload_len,
                              uint8_t *output,
                              size_t output_capacity);
void neuronic_decoder_init(neuronic_decoder_t *decoder);
void neuronic_decoder_feed(neuronic_decoder_t *decoder,
                           const uint8_t *data,
                           size_t length,
                           neuronic_packet_callback_t callback,
                           void *context);

void neuronic_stats_encode(const neuronic_stats_t *stats,
                           uint8_t output[NEURONIC_STATS_PAYLOAD_SIZE]);
void neuronic_regdump_encode(uint32_t session_id,
                             const uint8_t registers[NEURONIC_REGISTER_COUNT],
                             uint8_t output[NEURONIC_REGDUMP_PAYLOAD_SIZE]);
void neuronic_frame_encode(const neuronic_frame_t *frame, uint8_t output[NEURONIC_FRAME_WIRE_SIZE]);
bool neuronic_frame_decode(const uint8_t input[NEURONIC_FRAME_WIRE_SIZE], neuronic_frame_t *frame);
int32_t neuronic_sign_extend_24(const uint8_t bytes[3]);

void neuronic_ring_init(neuronic_ring_t *ring);
bool neuronic_ring_push(neuronic_ring_t *ring, const neuronic_frame_t *frame);
bool neuronic_ring_pop(neuronic_ring_t *ring, neuronic_frame_t *frame);
uint16_t neuronic_ring_depth(const neuronic_ring_t *ring);

bool neuronic_mode_config(neuronic_mode_t mode, uint8_t registers[24]);
bool neuronic_parse_command(const char *line, neuronic_command_t *command);

void neuronic_write_u16_le(uint8_t *out, uint16_t value);
void neuronic_write_u32_le(uint8_t *out, uint32_t value);
void neuronic_write_u64_le(uint8_t *out, uint64_t value);
uint16_t neuronic_read_u16_le(const uint8_t *in);
uint32_t neuronic_read_u32_le(const uint8_t *in);
uint64_t neuronic_read_u64_le(const uint8_t *in);

#endif
