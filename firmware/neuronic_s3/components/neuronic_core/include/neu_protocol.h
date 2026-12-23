/* Protocol version 4, see PROTOCOL.md. Pure functions, no state except in neu_decoder_t. */
#pragma once

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#include "neu_limits.h"
#include "neu_regs.h"

#ifdef __cplusplus
extern "C" {
#endif

#define NEU_PROTOCOL_VERSION 4u
#define NEU_PACKET_HEAD 6u
#define NEU_PACKET_TAIL 2u
#define NEU_COMMON_SIZE 16u
#define NEU_PAYLOAD_MAX 1024u
#define NEU_BODY_MAX (NEU_PAYLOAD_MAX - NEU_COMMON_SIZE)
#define NEU_PACKET_MAX (NEU_PACKET_HEAD + NEU_PAYLOAD_MAX + NEU_PACKET_TAIL)

typedef enum {
    NEU_PKT_DATA = 1, NEU_PKT_STATS, NEU_PKT_CONFIG, NEU_PKT_REPLY, NEU_PKT_HELLO, NEU_PKT_SUPPLY,
    NEU_PKT_STATE, NEU_PKT_BEGIN, NEU_PKT_END, NEU_PKT_SPITEST, NEU_PKT_LOG, NEU_PKT_APP
} neu_packet_type_t;

#define NEU_FLAG_SYNTHETIC 0x01u
#define NEU_FLAG_DEBUG_BUILD 0x02u

typedef struct {
    uint32_t packet_seq;
    uint32_t boot_id;
    uint8_t flags;
    uint16_t epoch;
    uint32_t session;
} neu_common_t;

/* One sample with everything that DATA needs. Index 0 = base, 1 = expansion. */
typedef struct {
    uint64_t edge[2]; /* ticks. [1] is 0 with one board */
    uint32_t index;
    uint32_t session;
    uint16_t epoch;
    uint8_t flags;
    uint8_t boards;   /* 1 or 3 */
    uint8_t mode;     /* neu_mode_t */
    uint8_t gain;
    uint8_t bias;
    uint8_t raw[2][NEU_FRAME_BYTES];
} neu_sample_t;

typedef struct {
    uint64_t now;
    uint8_t state, step, boards, restarts;
    uint16_t last_fault;
    uint32_t samples_read, samples_good, samples_discarded, edges_lost, samples_lost, samples_unsent,
        control_lost, reads_late, edges_missing, edges_extra, skew_errors, period_errors, status_errors,
        power_faults, run_ok_falls, spi_errors, faults, recordings, commands_refused, marker_differs;
    uint32_t queue_depth, queue_size, queue_max;
    uint32_t period_min[2], period_max[2], skew_max, read_end_max;
} neu_stats_t;

typedef struct {
    uint8_t slot;
    uint8_t registers[NEU_REG_COUNT];
} neu_config_packet_t;

typedef struct {
    int32_t code[6];
    uint16_t avdd_mv, dvdd_mv;
} neu_supply_board_t;

typedef struct {
    uint8_t reason, boards, averaged, outside;
    neu_supply_board_t board[2];
} neu_supply_t;

typedef struct {
    uint64_t ticks;
    uint8_t state, step;
    uint16_t fault;
    uint8_t restarts, will_restart, boards;
    uint32_t detail, expected_ms;
} neu_state_packet_t;

typedef struct {
    uint64_t start;
    uint8_t boards, mode, gain, bias;
    uint16_t rate;
    uint32_t hold_us;
    uint16_t previous_fault;
} neu_begin_t;

#define NEU_END_ALL_INVALID 0x01u
#define NEU_INDEX_NONE 0xFFFFFFFFu

typedef struct {
    uint16_t cause;
    uint8_t flags;
    uint64_t start, end;
    uint32_t read, good, discarded, lost, last_good, detail;
} neu_end_t;

typedef enum { NEU_TEST_RUNNING = 0, NEU_TEST_FINISHED, NEU_TEST_STOPPED, NEU_TEST_FAULT } neu_test_progress_t;

typedef struct {
    uint8_t kind, boards, progress, first_slot;
    uint32_t rounds_done, rounds_wanted;
    uint64_t bits[2];
    uint32_t wrong_bits[2], wrong_rounds[2];
    uint32_t first_round;
    uint8_t first_register, first_expected, first_read;
    uint32_t id_good[2];      /* at the falling edge */
    uint32_t id_good_late[2]; /* half a clock later, the normal point */
} neu_spitest_t;

/* Body = payload without the common part. Each encoder returns the body length. */
#define NEU_STATS_BODY 132u
#define NEU_CONFIG_BODY 28u
#define NEU_SUPPLY_BODY 64u
#define NEU_STATE_BODY 24u
#define NEU_BEGIN_BODY 24u
#define NEU_END_BODY 44u
#define NEU_SPITEST_BODY 68u
#define NEU_BODY_FIXED_MAX NEU_STATS_BODY

size_t neu_stats_encode(const neu_stats_t *in, uint8_t *body);
size_t neu_config_encode(const neu_config_packet_t *in, uint8_t *body);
size_t neu_supply_encode(const neu_supply_t *in, uint8_t *body);
size_t neu_state_encode(const neu_state_packet_t *in, uint8_t *body);
size_t neu_begin_encode(const neu_begin_t *in, uint8_t *body);
size_t neu_end_encode(const neu_end_t *in, uint8_t *body);
size_t neu_spitest_encode(const neu_spitest_t *in, uint8_t *body);

/* Decoders: false if the length is wrong. */
bool neu_stats_decode(const uint8_t *body, size_t length, neu_stats_t *out);
bool neu_config_decode(const uint8_t *body, size_t length, neu_config_packet_t *out);
bool neu_supply_decode(const uint8_t *body, size_t length, neu_supply_t *out);
bool neu_state_decode(const uint8_t *body, size_t length, neu_state_packet_t *out);
bool neu_begin_decode(const uint8_t *body, size_t length, neu_begin_t *out);
bool neu_end_decode(const uint8_t *body, size_t length, neu_end_t *out);
bool neu_spitest_decode(const uint8_t *body, size_t length, neu_spitest_t *out);

/* DATA. The samples must belong to one recording with one configuration. 0 = not possible. */
uint8_t neu_data_max_frames(uint8_t boards);
bool neu_data_same_packet(const neu_sample_t *a, const neu_sample_t *b);
size_t neu_data_encode(const neu_sample_t *samples, uint8_t count, uint8_t *body, size_t capacity);
/* Returns the number of samples, or -1. samples needs room for 30. */
int neu_data_decode(const neu_common_t *common, const uint8_t *body, size_t length,
                    neu_sample_t *samples, size_t capacity);

uint16_t neu_crc16(const uint8_t *data, size_t length);

/* Frame, common part and CRC around a body. body may already lie at its place in out,
 * out + NEU_PACKET_HEAD + NEU_COMMON_SIZE. Returns the packet length, 0 = does not fit. */
size_t neu_packet_build(uint8_t type, const neu_common_t *common, const uint8_t *body, size_t body_length,
                        uint8_t *out, size_t capacity);

typedef void (*neu_packet_fn)(void *user, uint8_t type, const neu_common_t *common, const uint8_t *body,
                              size_t body_length);

/* Finds packets in a byte stream, also after garbage. */
typedef struct {
    uint8_t bytes[NEU_PACKET_MAX];
    size_t length;
    uint32_t skipped; /* bytes that belonged to no good packet */
} neu_decoder_t;

void neu_decoder_init(neu_decoder_t *decoder);
void neu_decoder_feed(neu_decoder_t *decoder, const uint8_t *data, size_t length, neu_packet_fn found,
                      void *user);

/* Raw 24-bit code as a signed number. */
int32_t neu_code24(const uint8_t bytes[3]);

/* A captured 32-bit counter value as 64-bit time. reference is a 64-bit time taken at most
 * 26 s before or after the capture (half of the 53.7 s in which 32 bits run over). */
uint64_t neu_extend32(uint64_t reference, uint32_t captured);

#ifdef __cplusplus
}
#endif
