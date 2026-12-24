/*
 * State machine of the A0.8 firmware. Not run on hardware yet.
 *
 * One task owns neu_core_t and calls only this, again and again:
 *
 *     neu_core_init(&core, &hal, &stream, &build);
 *     for (;;) {
 *         if (a line has arrived) neu_core_line(&core, line, length, from_usb, &app_command);
 *         neu_core_step(&core);
 *     }
 *
 * neu_core_step() does one small piece of work and always comes back: after at most 17 ms while
 * waiting for the first DRDY edge, otherwise after about 5 ms. So the caller can feed a watchdog
 * and look for commands. It never allocates memory and never waits without a limit.
 *
 * Before neu_core_init() the HAL has put the pins into the safe state of SPEC P3.
 */
#pragma once

#include "neu_command.h"
#include "neu_stream.h"

#ifdef __cplusplus
extern "C" {
#endif

typedef enum {
    NEU_STATE_OFF = 0, NEU_STATE_STARTING, NEU_STATE_READY, NEU_STATE_RUNNING, NEU_STATE_STOPPING,
    NEU_STATE_TESTING, NEU_STATE_MEASURING, NEU_STATE_REST, NEU_STATE_LOCKED, NEU_STATE_SIM
} neu_state_t;

typedef enum {
    NEU_STEP_NONE = 0, NEU_STEP_PINS, NEU_STEP_WAIT_RUN_OK, NEU_STEP_RUN_OK_STABLE, NEU_STEP_WAIT_VCAP,
    NEU_STEP_RESET, NEU_STEP_CONFIG, NEU_STEP_WAIT_REFERENCE, NEU_STEP_SUPPLY, NEU_STEP_FINAL_CONFIG
} neu_step_t;

/* PROTOCOL.md section 5 */
typedef enum {
    NEU_FAULT_NONE = 0,
    NEU_FAULT_RUN_OK_FELL = 1, NEU_FAULT_RUN_OK_LOW, NEU_FAULT_RUN_OK_TIMEOUT, NEU_FAULT_RUN_OK_STUCK,
    NEU_FAULT_BOARD_POWER, NEU_FAULT_BOARD_POWER_START,
    NEU_FAULT_NO_ANSWER = 10, NEU_FAULT_WRONG_ID, NEU_FAULT_ID_UNSTABLE, NEU_FAULT_WRONG_SLOT,
    NEU_FAULT_BOARD_COUNT, NEU_FAULT_GPIO_NOT_INPUT,
    NEU_FAULT_READBACK = 20, NEU_FAULT_WRITE_REFUSED, NEU_FAULT_SUPPLY_RANGE,
    NEU_FAULT_SPI_ERROR = 30, NEU_FAULT_READ_LATE,
    NEU_FAULT_EDGE_MISSING = 40, NEU_FAULT_EDGE_SECOND_MISSING, NEU_FAULT_EDGE_EXTRA, NEU_FAULT_SKEW,
    NEU_FAULT_PERIOD, NEU_FAULT_EDGE_LOST, NEU_FAULT_EDGE_AFTER_STOP,
    NEU_FAULT_STATUS_PREFIX = 50, NEU_FAULT_STATUS_SLOT,
    NEU_FAULT_INDEX_LIMIT = 60, NEU_FAULT_INTERNAL
} neu_fault_t;

const char *neu_state_name(neu_state_t state);
const char *neu_fault_text(neu_fault_t fault); /* one plain sentence for the user */
bool neu_fault_restarts(neu_fault_t fault);    /* true: a new start by itself makes sense */

/* Strings must stay valid. They go into HELLO. */
typedef struct {
    const char *version;      /* 0.x */
    const char *git;          /* revision */
    const char *reset_reason;
    bool dirty;
    bool debug;
} neu_build_t;

typedef struct {
    neu_fault_t code; /* 0 = nothing pending */
    uint32_t detail;
    uint64_t ticks;   /* when it began */
    bool start_unknown;
} neu_pending_fault_t;

typedef struct {
    uint8_t id;
    uint8_t gpio;
    uint8_t registers[NEU_REG_COUNT]; /* as read back last */
} neu_board_t;

/* Read the fields if you like, but change nothing. */
typedef struct {
    const neu_hal_t *hal;
    neu_stream_t *stream;
    neu_build_t build;

    neu_state_t state;
    neu_step_t step;
    uint64_t deadline;        /* end of the pause of this step */
    uint64_t safe_since;      /* last time IF_EN was switched off */
    neu_pending_fault_t fault;
    neu_fault_t last_fault;

    uint8_t boards;           /* found: 0, 1 or 3 */
    uint8_t boards_wanted;    /* 0 = any, else 1 or 3 */
    neu_board_t board[2];
    neu_input_t input;        /* chosen by the user */
    uint8_t bias;             /* NEU_BIAS_OFF or pairs. The guard uses it */
    uint8_t bias_armed;       /* NEU_BIAS_OFF or pairs of the first step */
    uint32_t bias_code;
    uint64_t bias_until;
    uint32_t bias_count;

    bool record_when_ready;   /* automatic new start of a recording */
    bool off_after_stop;
    uint8_t restarts;

    struct {
        bool on;              /* START is high or the last conversion still runs */
        bool draining;
        bool have_edge;
        uint64_t start_before, start_after; /* around the write that set START high */
        uint64_t last[2];
        uint64_t stopped;     /* just before START went low */
        uint32_t drain_edges[2];
    } acq;

    struct {
        bool active;
        bool new_session;
        uint32_t session;
        uint16_t epoch;
        uint32_t next_index;
        uint64_t start;
        uint64_t end;
        uint32_t good, discarded, lost, last_good;
        uint64_t last_good_edge;
        neu_sample_t hold[NEU_HOLD_SLOTS];
        uint32_t hold_first, hold_count;
    } rec;

    struct {
        uint32_t count;
        uint8_t reason;
        uint64_t first_edge[2];
        int64_t sum[2][6];
    } supply;
    uint32_t quiet_period[2]; /* ticks, measured at the start without any SPI. 0 = not yet */

    neu_spitest_t test;
    neu_stats_t stats;
    uint64_t next_stats;
    char text[NEU_NOTE_BODY_MAX]; /* scratch for HELLO and replies */
} neu_core_t;

/* False if the HAL is incomplete. Then nothing may be called. Puts all pins into the safe state. */
bool neu_core_init(neu_core_t *core, const neu_hal_t *hal, neu_stream_t *stream, const neu_build_t *build);

void neu_core_step(neu_core_t *core);

/* One command line without its line end. Sends exactly one REPLY, except for an empty line and
 * for commands of the ESP32 part: those are checked, copied to *app, and the function returns
 * true. Then the ESP32 part acts and replies. */
bool neu_core_line(neu_core_t *core, const char *line, size_t length, bool from_usb, neu_command_t *app);

/* For a planned restart or a panic handler that can still run code: outputs safe, IF_EN low. */
void neu_core_emergency_off(neu_core_t *core);

#ifdef __cplusplus
}
#endif
