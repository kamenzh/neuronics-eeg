/*
 * Decides what the radio does: own access point, or join a network and come back if that fails.
 * Plain C without any Wi-Fi call: main/wifi.c does what the returned action says and reports what
 * happened. Also makes names, passwords and JSON texts. Tested on a PC. Not run on hardware yet.
 */
#pragma once

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

#define NEU_JOIN_LIMIT_MS 30000u   /* no address after this time: own access point */
#define NEU_REJOIN_LIMIT_MS 60000u /* the network was there and is lost for this long: same */
#define NEU_RETRY_MS 1000u         /* pause between two tries */

typedef enum {
    NEU_NET_STOPPED = 0, /* radio off */
    NEU_NET_OWN,         /* own access point */
    NEU_NET_JOINING,
    NEU_NET_JOINED       /* has an address */
} neu_net_state_t;

typedef enum {
    NEU_NET_PROBLEM_NONE = 0, NEU_NET_PROBLEM_NOT_FOUND, NEU_NET_PROBLEM_PASSWORD, NEU_NET_PROBLEM_OTHER
} neu_net_problem_t;

typedef enum {
    NEU_NET_DO_NOTHING = 0,
    NEU_NET_DO_OWN,    /* stop, then start the own access point */
    NEU_NET_DO_JOIN,   /* stop, then start as a station and connect */
    NEU_NET_DO_CONNECT /* connect again */
} neu_net_action_t;

typedef struct {
    neu_net_state_t state;
    neu_net_problem_t problem; /* why the last try to join failed */
    bool fell_back;            /* own access point although a network is stored */
    bool retry;
    uint32_t limit_ms, retry_ms;
} neu_net_t;

/* join: a network is stored and wanted. */
neu_net_action_t neu_net_start(neu_net_t *n, bool join, uint32_t now_ms);
void neu_net_stopped(neu_net_t *n);
void neu_net_got_address(neu_net_t *n);
void neu_net_lost(neu_net_t *n, neu_net_problem_t problem, uint32_t now_ms);
neu_net_action_t neu_net_tick(neu_net_t *n, uint32_t now_ms); /* call again and again */
const char *neu_net_problem_text(neu_net_problem_t problem);

#define NEU_NAME_SIZE 33u     /* up to 32 bytes and a zero */
#define NEU_PASSWORD_SIZE 64u /* up to 63 bytes and a zero */
#define NEU_OWN_PASSWORD_LENGTH 16u

/* "Neuronic-A1B2" from the last two bytes of the MAC address. */
void neu_own_name(const uint8_t mac[6], char out[NEU_NAME_SIZE]);
/* 16 characters of 31 without 0 o 1 i l: 79 bits. random is the hardware generator. */
void neu_own_password(uint32_t (*random)(void), char out[NEU_PASSWORD_SIZE]);
/* Text of any bytes as a JSON string with its quotes. Bytes that are no good UTF-8 become '?'.
 * Returns the length, 0 = does not fit. */
size_t neu_json_string(const char *in, char *out, size_t size);
/* For the reply to WIFI SHOW: in quotes, with \ before " and \, as WIFI JOIN reads it. */
size_t neu_quoted(const char *in, char *out, size_t size);

#ifdef __cplusplus
}
#endif
