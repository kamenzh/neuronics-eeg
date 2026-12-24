/*
 * The two queues between the sampling task and the task that sends, and the packets made from
 * them. Exactly one task writes (the one that calls neu_core_*) and exactly one reads. Neither
 * ever waits for the other.
 */
#pragma once

#include <stdatomic.h>

#include "neu_protocol.h"

#ifdef __cplusplus
extern "C" {
#endif

#define NEU_NOTE_BODY_MAX 480u /* longest HELLO or LOG */
#define NEU_NOTE_SLOTS 32u     /* power of two. A complete start makes about 20 packets */
/* Only for BEGIN, CONFIG and END. The most without a reader: END of the running recording, then
 * three new starts of two boards with 4 each = 13, and 1 spare. */
#define NEU_NOTE_RESERVED 14u

typedef struct {
    uint32_t after; /* sent when this many samples have left the sample queue */
    uint32_t session;
    uint16_t epoch;
    uint16_t length;
    uint8_t type;
    uint8_t flags;
    uint8_t body[NEU_NOTE_BODY_MAX];
} neu_note_t;

typedef struct {
    neu_sample_t *samples; /* storage from the caller */
    uint32_t size;
    uint32_t boot_id;
    uint8_t build_flags;   /* added to the flags of every packet */
    neu_note_t notes[NEU_NOTE_SLOTS];
    _Atomic uint32_t sample_in, sample_out, note_in, note_out; /* free-running counters */
    _Atomic uint32_t unsent;
    uint32_t slot_in;     /* writer only: place of the next sample. Separate from the counters, so any size works */
    uint32_t slot_out;    /* reader only */
    uint32_t packet_seq;  /* reader only */
    uint32_t depth_max;   /* writer only */
    uint32_t notes_lost;  /* writer only */
} neu_stream_t;

/* At least 16 samples, any number. 1000 samples are 4 s and 80 KB. */
bool neu_stream_init(neu_stream_t *stream, neu_sample_t *storage, uint32_t size, uint32_t boot_id);

/* ---- Writer: used by the core ---- */
/* False if the queue is full. The new sample is lost then, never an old one (SPEC C4b). */
bool neu_stream_put_sample(neu_stream_t *stream, const neu_sample_t *sample);
bool neu_stream_put_note(neu_stream_t *stream, uint8_t type, uint8_t flags, uint32_t session, uint16_t epoch,
                         const void *body, size_t length);
uint32_t neu_stream_depth(const neu_stream_t *stream); /* samples that wait */
uint32_t neu_stream_notes(const neu_stream_t *stream); /* other packets that wait */

/* ---- Reader: used by the sending task ---- */

/* Makes the next packet. Needs about 2.5 KB of stack. capacity must be at least NEU_PACKET_MAX. A DATA packet is made when
 * min_samples are waiting, or fewer if a recording ends or another packet is next.
 * 0 = nothing to send now. Call with min_samples = 10 (40 ms), and with 1 to empty the queue. */
size_t neu_stream_read(neu_stream_t *stream, uint8_t *out, size_t capacity, uint32_t min_samples);
/* A packet from the ESP32 part (REPLY, LOG, APP), numbered in the same row. */
size_t neu_stream_app_packet(neu_stream_t *stream, uint8_t type, const void *body, size_t length,
                             uint8_t *out, size_t capacity);
/* Report a packet that could not be sent. Counts its samples in samples_unsent. */
void neu_stream_not_sent(neu_stream_t *stream, const uint8_t *packet, size_t length);

#ifdef __cplusplus
}
#endif
