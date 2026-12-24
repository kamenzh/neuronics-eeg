/* Text commands, PROTOCOL.md section 6. Pure functions: nothing here acts on the hardware. */
#pragma once

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#include "neu_regs.h"

#ifdef __cplusplus
extern "C" {
#endif

#define NEU_LINE_MAX 255u

typedef enum {
    NEU_CMD_NONE = 0,
    NEU_CMD_HELLO, NEU_CMD_STATS, NEU_CMD_WAKE, NEU_CMD_SLEEP, NEU_CMD_MODE, NEU_CMD_START, NEU_CMD_STOP,
    NEU_CMD_REGDUMP, NEU_CMD_SUPPLY, NEU_CMD_SPITEST, NEU_CMD_SPITEST_ID, NEU_CMD_BIAS_ARM,
    NEU_CMD_BIAS_ON, NEU_CMD_BIAS_OFF, NEU_CMD_SIM_START, NEU_CMD_SIM_STOP,
    /* From here on the ESP32 part acts. */
    NEU_CMD_SELFTEST, NEU_CMD_REBOOT, NEU_CMD_WIFI_STATUS, NEU_CMD_WIFI_SHOW, NEU_CMD_WIFI_AP,
    NEU_CMD_WIFI_JOIN, NEU_CMD_WIFI_MODE
} neu_command_kind_t;

typedef enum { NEU_WIFI_OFF = 0, NEU_WIFI_IDLE, NEU_WIFI_CONTINUOUS, NEU_WIFI_BURST } neu_wifi_mode_t;

typedef struct {
    neu_command_kind_t kind;
    neu_input_t input;       /* MODE */
    uint32_t number;         /* WAKE, SIM START: boards (0 = any). SPITEST: rounds. BIAS ON: code.
                                WIFI MODE: seconds */
    uint8_t pairs;           /* BIAS */
    neu_wifi_mode_t wifi;    /* WIFI MODE */
    char name[33];           /* WIFI JOIN */
    char password[64];       /* WIFI JOIN. Wipe it after use */
} neu_command_t;

typedef enum { NEU_PARSE_OK = 0, NEU_PARSE_EMPTY, NEU_PARSE_UNKNOWN, NEU_PARSE_RANGE } neu_parse_t;

/* The line has no line end. It may contain any bytes. */
neu_parse_t neu_command_parse(const char *line, size_t length, neu_command_t *command);
/* Name for the reply, for example "WIFI MODE". */
const char *neu_command_name(neu_command_kind_t kind);
static inline bool neu_command_is_for_app(neu_command_kind_t kind) { return kind >= NEU_CMD_SELFTEST; }

/* Collects bytes to lines. One per connection. */
typedef struct {
    char text[NEU_LINE_MAX];
    size_t length;
    bool cr;       /* the CR of a line with the full length came */
    bool too_long;
    bool done; /* the line was given to the caller, the next byte starts a new one */
} neu_line_t;

void neu_line_init(neu_line_t *line);
/* True when a line is complete: text and length are valid until the next call. A line that was
 * too long is given as one byte 0, which the parser refuses. */
bool neu_line_feed(neu_line_t *line, uint8_t byte);

#ifdef __cplusplus
}
#endif
