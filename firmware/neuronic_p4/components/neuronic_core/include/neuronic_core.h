#ifndef NEURONIC_CORE_H
#define NEURONIC_CORE_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdatomic.h>

/* Packet framing is identical in protocol v1 and v3; only the version byte and the
 * DATA/STATS/REGDUMP payloads differ. The firmware emits v3 for every board variant
 * (A0.5 as one 27-byte device, A0.7 as 1-3 21-byte devices). v1 encoders remain for
 * the golden fixtures and for decoding old recordings. */
#define NEURONIC_PROTOCOL_V1 1u
#define NEURONIC_PROTOCOL_V3 3u
#define NEURONIC_PROTOCOL_VERSION NEURONIC_PROTOCOL_V3
#define NEURONIC_PACKET_SYNC_0 0xA5u
#define NEURONIC_PACKET_SYNC_1 0x5Au
#define NEURONIC_PACKET_MAX_PAYLOAD 1024u
#define NEURONIC_PACKET_HEADER_SIZE 6u
#define NEURONIC_PACKET_TRAILER_SIZE 2u
#define NEURONIC_PACKET_MAX_SIZE \
    (NEURONIC_PACKET_HEADER_SIZE + NEURONIC_PACKET_MAX_PAYLOAD + NEURONIC_PACKET_TRAILER_SIZE)

/* ADS1299 frames: 24 status bits + 24 bits per channel [SBAS499C §9.4.4.2 p.36]. */
#define NEURONIC_ADS1299_8_FRAME_BYTES 27u /* ADS1299 (8 channels), A0.5 */
#define NEURONIC_ADS1299_6_FRAME_BYTES 21u /* ADS1299-6, A0.7 */
#define NEURONIC_MAX_SLOTS 3u
#define NEURONIC_RAW_MAX (NEURONIC_MAX_SLOTS * NEURONIC_ADS1299_6_FRAME_BYTES)
#define NEURONIC_REGISTER_COUNT 24u

/* Protocol v1 (A0.5 milestone 1). */
#define NEURONIC_V1_FRAME_RAW_SIZE NEURONIC_ADS1299_8_FRAME_BYTES
#define NEURONIC_V1_FRAME_WIRE_SIZE 40u
#define NEURONIC_V1_DATA_MAX_FRAMES 25u
#define NEURONIC_V1_STATS_PAYLOAD_SIZE 52u
#define NEURONIC_V1_REGDUMP_PAYLOAD_SIZE (5u + NEURONIC_REGISTER_COUNT)

/* Protocol v3. */
#define NEURONIC_V3_DATA_HEADER_SIZE 10u
#define NEURONIC_V3_FRAME_HEADER_SIZE 13u
#define NEURONIC_V3_STATS_PAYLOAD_SIZE 132u
#define NEURONIC_V3_REGDUMP_PAYLOAD_SIZE (8u + NEURONIC_REGISTER_COUNT)
#define NEURONIC_V3_MVDD_HEADER_SIZE 9u
#define NEURONIC_V3_MVDD_ENTRY_SIZE 14u
#define NEURONIC_V3_MVDD_MAX_PAYLOAD \
    (NEURONIC_V3_MVDD_HEADER_SIZE + NEURONIC_MAX_SLOTS * NEURONIC_V3_MVDD_ENTRY_SIZE)

#define NEURONIC_RING_CAPACITY 512u

/* Per-frame flags (one byte). Bits 0-2 keep their v1 meaning. */
#define NEURONIC_FLAG_LATE 0x01u
#define NEURONIC_FLAG_STATUS_BAD 0x02u
#define NEURONIC_FLAG_QUEUE_RECOVERED 0x04u
#define NEURONIC_FLAG_GPIO2_LOW 0x08u
#define NEURONIC_FLAG_SLOT_MISMATCH 0x10u
#define NEURONIC_FLAG_MARK_DISAGREE 0x20u
#define NEURONIC_FLAG_STALLED 0x40u
#define NEURONIC_FLAG_REF_FAULT 0x80u

/* STATS session_flags. */
#define NEURONIC_SESSION_AVDD_LOW 0x01u
#define NEURONIC_SESSION_MVDD_FAILED 0x02u
#define NEURONIC_SESSION_FAULTED 0x04u
#define NEURONIC_SESSION_BENCH_INTERNAL_CLOCK 0x08u

/* MVDD entry flags and phases. */
#define NEURONIC_MVDD_AVDD_LOW 0x01u
#define NEURONIC_MVDD_READ_FAILED 0x02u
#define NEURONIC_AVDD_MIN_MV 4750

enum {
    NEURONIC_TYPE_DATA = 0x01,
    NEURONIC_TYPE_STATS = 0x02,
    NEURONIC_TYPE_REGDUMP = 0x03,
    NEURONIC_TYPE_TEXT = 0x04,
    NEURONIC_TYPE_HELLO = 0x05,
    NEURONIC_TYPE_MVDD = 0x06 /* v3 only */
};

typedef enum {
    NEURONIC_VARIANT_NONE = 0,
    NEURONIC_VARIANT_A05 = 5,
    NEURONIC_VARIANT_A07 = 7
} neuronic_variant_t;

typedef enum {
    NEURONIC_MVDD_PHASE_INIT = 0,
    NEURONIC_MVDD_PHASE_START = 1,
    NEURONIC_MVDD_PHASE_STOP = 2,
    NEURONIC_MVDD_PHASE_RECOVERY = 3
} neuronic_mvdd_phase_t;

typedef struct {
    uint32_t drdy_index;
    uint64_t t_us;
    uint8_t flags;
    uint8_t raw_len; /* device_bytes x number of present slots */
    uint8_t raw[NEURONIC_RAW_MAX];
    /* DATA-header metadata, not part of the per-frame wire bytes. One DATA packet never
     * mixes frames whose metadata differ. */
    uint32_t session_id;
    uint16_t epoch;
    uint8_t variant;
    uint8_t slot_bitmap;
    uint8_t device_bytes;
    uint32_t isr_seq; /* ISR sequence number of the edge (diagnostics and tests, not sent) */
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
    uint8_t last_version; /* version byte of the last packet delivered */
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
    NEURONIC_CMD_SCLK,
    NEURONIC_CMD_RATE
} neuronic_command_kind_t;

typedef struct {
    neuronic_command_kind_t kind;
    neuronic_mode_t mode;
    uint32_t sclk_hz;
    uint16_t rate_sps;
} neuronic_command_t;

/* Protocol v1 STATS (52 bytes). */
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

/* Protocol v3 STATS (132 bytes): the v1 fields, then epochs, faults and per-slot counts. */
typedef struct {
    neuronic_stats_t base;
    uint16_t epoch;
    uint16_t reinits;
    uint32_t drdy_timeouts;
    uint32_t period_anomalies;
    uint32_t frames_discarded;
    uint32_t recovery_attempts_failed;
    uint8_t variant;
    uint8_t slot_bitmap;
    uint8_t session_flags;
    uint32_t slot_status_bad[NEURONIC_MAX_SLOTS];
    uint32_t slot_mismatch[NEURONIC_MAX_SLOTS];
    uint32_t slot_gpio2_low[NEURONIC_MAX_SLOTS];
    uint32_t slot_stalled[NEURONIC_MAX_SLOTS];
    uint32_t mark_disagree;
    uint32_t ref_faults;
} neuronic_stats_v3_t;

typedef struct {
    uint8_t slot; /* 1..3 */
    uint8_t flags;
    int32_t avdd_code; /* mean raw signed code of the AVDD/2 channels, gain 1 */
    int32_t dvdd_code; /* mean raw signed code of the DVDD/4 channels, gain 1 */
    uint16_t avdd_mv;
    uint16_t dvdd_mv;
} neuronic_mvdd_entry_t;

typedef struct {
    uint32_t session_id;
    uint16_t epoch;
    uint8_t phase;
    uint8_t frames_averaged;
    uint8_t count;
    neuronic_mvdd_entry_t entries[NEURONIC_MAX_SLOTS];
} neuronic_mvdd_report_t;

/* ---- CRC and packet framing ---- */
uint16_t neuronic_crc16_ccitt_false(const uint8_t *data, size_t length);
size_t neuronic_packet_encode_version(uint8_t version,
                                      uint8_t type,
                                      const uint8_t *payload,
                                      uint16_t payload_len,
                                      uint8_t *output,
                                      size_t output_capacity);
/* Encodes with NEURONIC_PROTOCOL_VERSION (v3). */
size_t neuronic_packet_encode(uint8_t type,
                              const uint8_t *payload,
                              uint16_t payload_len,
                              uint8_t *output,
                              size_t output_capacity);
void neuronic_decoder_init(neuronic_decoder_t *decoder);
/* Accepts v1 and v3 packets; decoder->last_version tells which one was delivered. */
void neuronic_decoder_feed(neuronic_decoder_t *decoder,
                           const uint8_t *data,
                           size_t length,
                           neuronic_packet_callback_t callback,
                           void *context);

/* ---- Protocol v1 payloads (A0.5 milestone 1; kept for fixtures and old files) ---- */
void neuronic_v1_stats_encode(const neuronic_stats_t *stats,
                              uint8_t output[NEURONIC_V1_STATS_PAYLOAD_SIZE]);
void neuronic_v1_regdump_encode(uint32_t session_id,
                                const uint8_t registers[NEURONIC_REGISTER_COUNT],
                                uint8_t output[NEURONIC_V1_REGDUMP_PAYLOAD_SIZE]);
/* v1 frame: 4 + 8 + 1 + 27 bytes; frame->raw_len must be 27. */
bool neuronic_v1_frame_encode(const neuronic_frame_t *frame,
                              uint8_t output[NEURONIC_V1_FRAME_WIRE_SIZE]);
bool neuronic_v1_frame_decode(const uint8_t input[NEURONIC_V1_FRAME_WIRE_SIZE],
                              neuronic_frame_t *frame);

/* ---- Protocol v3 payloads ---- */
uint8_t neuronic_slot_count(uint8_t slot_bitmap);
/* True when the DATA header fields describe a supported layout. */
bool neuronic_v3_layout_valid(uint8_t variant, uint8_t slot_bitmap, uint8_t device_bytes);
size_t neuronic_v3_frame_wire_size(uint8_t slot_bitmap, uint8_t device_bytes);
uint8_t neuronic_v3_data_max_frames(uint8_t slot_bitmap, uint8_t device_bytes);
/* Encodes a DATA payload from frames that share session, epoch, variant, slot bitmap and
 * device size. Returns the payload length, or 0 if the frames are inconsistent or do not
 * fit in one payload. */
size_t neuronic_v3_data_encode(const neuronic_frame_t *frames,
                               uint8_t count,
                               uint8_t *output,
                               size_t output_capacity);
/* Decodes one DATA payload; fills up to max_frames frames. Returns the frame count or -1. */
int neuronic_v3_data_decode(const uint8_t *payload,
                            size_t length,
                            neuronic_frame_t *frames,
                            size_t max_frames);
void neuronic_v3_stats_encode(const neuronic_stats_v3_t *stats,
                              uint8_t output[NEURONIC_V3_STATS_PAYLOAD_SIZE]);
void neuronic_v3_regdump_encode(uint32_t session_id,
                                uint16_t epoch,
                                uint8_t slot,
                                const uint8_t registers[NEURONIC_REGISTER_COUNT],
                                uint8_t output[NEURONIC_V3_REGDUMP_PAYLOAD_SIZE]);
size_t neuronic_v3_mvdd_encode(const neuronic_mvdd_report_t *report,
                               uint8_t output[NEURONIC_V3_MVDD_MAX_PAYLOAD]);

int32_t neuronic_sign_extend_24(const uint8_t bytes[3]);

/* ---- SPSC frame ring ---- */
void neuronic_ring_init(neuronic_ring_t *ring);
bool neuronic_ring_push(neuronic_ring_t *ring, const neuronic_frame_t *frame);
bool neuronic_ring_pop(neuronic_ring_t *ring, neuronic_frame_t *frame);
uint16_t neuronic_ring_depth(const neuronic_ring_t *ring);
/* Producer side only: forget an overflow of a previous session, so the first frame of the
 * next session is not flagged QUEUE_RECOVERED. */
void neuronic_ring_clear_recovery(neuronic_ring_t *ring);

/* ---- Registers (SBAS499C §9.6) ---- */
extern const uint8_t neuronic_register_readback_masks[24];
/* A0.5 (8-channel) register image for a mode at 250 SPS; kept for the v1 tests. */
bool neuronic_mode_config(neuronic_mode_t mode, uint8_t registers[24]);
/* Register image for a mode, variant and data rate (250, 500 or 1000 SPS). */
bool neuronic_register_image(neuronic_variant_t variant,
                             neuronic_mode_t mode,
                             uint16_t rate_sps,
                             uint8_t registers[24]);
/* Read-back mask for one register and variant (ADS1299-6 never compares CH7SET/CH8SET). */
uint8_t neuronic_readback_mask(neuronic_variant_t variant, uint8_t address);
/* Safety guard applied to every WREG byte: refuses ADS1299 GPIO outputs (REV-10),
 * CH7SET/CH8SET on the ADS1299-6, bias drive, lead-off and read-only/reserved registers. */
bool neuronic_register_write_allowed(neuronic_variant_t variant, uint8_t address, uint8_t value);
uint8_t neuronic_config1_for_rate(uint16_t rate_sps); /* 0 if unsupported */
uint8_t neuronic_channel_count(neuronic_variant_t variant);

/* ---- Commands ---- */
bool neuronic_parse_command(const char *line, neuronic_command_t *command);

void neuronic_write_u16_le(uint8_t *out, uint16_t value);
void neuronic_write_u32_le(uint8_t *out, uint32_t value);
void neuronic_write_u64_le(uint8_t *out, uint64_t value);
uint16_t neuronic_read_u16_le(const uint8_t *in);
uint32_t neuronic_read_u32_le(const uint8_t *in);
uint64_t neuronic_read_u64_le(const uint8_t *in);

#endif
