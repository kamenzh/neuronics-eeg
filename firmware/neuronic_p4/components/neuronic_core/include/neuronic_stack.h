#ifndef NEURONIC_STACK_H
#define NEURONIC_STACK_H

/* Portable start-up, enumeration, acquisition, per-frame checks and fault recovery for the
 * A0.7 ADS1299-6 stack (1-3 modules on one cascaded SPI bus) and the A0.5 single ADS1299.
 * ESP-IDF specifics live behind neuronic_hal_t (components/ads1299). Host tests drive the
 * same code against a simulated stack (test_host/sim_stack.c).
 *
 * Decision record: firmware/A0_7_FIRMWARE.md. */

#include "neuronic_core.h"

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

/* ---- Hardware abstraction ---- */

typedef enum {
    NEURONIC_PIN_SCLK = 0, /* GPIO20 */
    NEURONIC_PIN_MOSI,     /* GPIO21 */
    NEURONIC_PIN_MISO,     /* GPIO22 */
    NEURONIC_PIN_CS1,      /* GPIO23, slot 1 (base) */
    NEURONIC_PIN_CS2,      /* GPIO33, slot 2 */
    NEURONIC_PIN_CS3,      /* GPIO49, slot 3: input with pull-up until the base is confirmed */
    NEURONIC_PIN_DRDY,     /* GPIO28, base DRDY only */
    NEURONIC_PIN_RESET_N,  /* GPIO29 */
    NEURONIC_PIN_START,    /* GPIO30 */
    NEURONIC_PIN_PWDN_N,   /* GPIO31 */
    NEURONIC_PIN_IF_EN,    /* GPIO32 */
    NEURONIC_PIN_COUNT
} neuronic_pin_t;

typedef enum {
    NEURONIC_PIN_INPUT_PULLDOWN = 0,
    NEURONIC_PIN_INPUT_PULLUP,
    NEURONIC_PIN_OUTPUT_LOW,  /* the level is set before the pin becomes an output */
    NEURONIC_PIN_OUTPUT_HIGH  /* the level is set before the pin becomes an output */
} neuronic_pin_mode_t;

typedef struct {
    uint32_t seq;     /* free-running count of DRDY falling edges seen by the ISR */
    uint64_t t_us;    /* ISR timestamp, same clock as now_us() */
    uint32_t backlog; /* further edges already queued behind this one */
} neuronic_drdy_event_t;

typedef struct {
    void *ctx;
    int (*pin_mode)(void *ctx, neuronic_pin_t pin, neuronic_pin_mode_t mode);
    int (*pin_write)(void *ctx, neuronic_pin_t pin, int level);
    int (*pin_read)(void *ctx, neuronic_pin_t pin);
    int (*spi_set_clock)(void *ctx, uint32_t sclk_hz);
    /* Clocks len bytes with the current CS state; tx == NULL sends zeros, rx may be NULL. */
    int (*spi_transfer)(void *ctx, const uint8_t *tx, uint8_t *rx, size_t len);
    void (*delay_us)(void *ctx, uint32_t us); /* busy wait */
    void (*sleep_ms)(void *ctx, uint32_t ms); /* yields */
    uint64_t (*now_us)(void *ctx);
    /* true: flush queued events and arm the DRDY falling-edge interrupt; false: disarm. */
    int (*drdy_enable)(void *ctx, bool enable);
    /* Returns 1 with the oldest queued event, 0 on timeout, <0 on error. */
    int (*wait_drdy)(void *ctx, uint32_t timeout_us, neuronic_drdy_event_t *event);
    void (*log)(void *ctx, const char *text);
} neuronic_hal_t;

/* ---- Pure helpers (also used by the host tests) ---- */

/* ADS1299 SPI opcodes [DS-verified SBAS499C Table 10 p.40]. */
#define NEURONIC_ADS_RDATAC 0x10u
#define NEURONIC_ADS_SDATAC 0x11u
#define NEURONIC_ADS_RDATA 0x12u
#define NEURONIC_ADS_RREG 0x20u
#define NEURONIC_ADS_WREG 0x40u

#define NEURONIC_ADS_ID_REG 0x00u
#define NEURONIC_ADS_GPIO_REG 0x14u
#define NEURONIC_ID_ADS1299_8 0x1Eu  /* ID & 0x1F: bit4 = 1, DEV_ID 11, NU_CH 10 */
#define NEURONIC_ID_ADS1299_6 0x1Du  /* ID & 0x1F: bit4 = 1, DEV_ID 11, NU_CH 01 */

/* Bus timing used by the core [DS-verified SBAS499C §7.6 p.12, §9.5.3.1 p.40, §9.4.2 p.35]:
 * tCSSC >= 6 ns, tSDECODE = tSCCS = 4 tCLK = 1.95 us, tCSH >= 2 tCLK = 0.98 us,
 * tRST >= 2 tCLK, 18 tCLK after reset. tCLK = 1/2.048 MHz = 488 ns. */
#define NEURONIC_CS_SETUP_US 2u
#define NEURONIC_DECODE_US 3u
#define NEURONIC_CS_HIGH_US 2u
#define NEURONIC_RESET_LOW_US 10u
#define NEURONIC_RESET_RECOVERY_US 50u
#define NEURONIC_UPDATE_GUARD_US 10u /* reads end >= 10 us before the next update (contract) */

typedef struct {
    bool prefix_ok;    /* top nibble 1100 */
    uint8_t slot_code; /* GPIOD4:GPIOD3 */
    bool pg;           /* GPIOD2 = PG_LOCAL */
    bool mark;         /* GPIOD1 = MARK level */
} neuronic_status_t;

/* Status word = 1100 + LOFF_STATP + LOFF_STATN + GPIO[4:7] [DS-verified SBAS499C §9.4.4.2
 * p.36]. The nibble is read as GPIOD4 GPIOD3 GPIOD2 GPIOD1 (MSB first, the same order as
 * GPIO register bits 7:4) [assumed; checked at WAKE against RREG GPIO, bench P-01]. */
neuronic_status_t neuronic_status_decode(const uint8_t status[3]);
uint8_t neuronic_gpio_slot_code(uint8_t gpio_register); /* bits 7:6 */
bool neuronic_gpio_pg(uint8_t gpio_register);           /* bit 5 */
bool neuronic_code_saturated(const uint8_t sample[3]);  /* 0x7FFFFF or 0x800000 */

typedef enum {
    NEURONIC_BASE_NO_CLOCK = 0, /* 0x00/0xFF or ID bit 4 clear */
    NEURONIC_BASE_A05,          /* ID 0x1E */
    NEURONIC_BASE_A07,          /* ID 0x1D, slot code 01 */
    NEURONIC_BASE_AMBIGUOUS,    /* ID 0x1D, slot code 00: A0.6 board or base without R83 */
    NEURONIC_BASE_WRONG_SLOT,   /* ID 0x1D, slot code 10/11 on CS1 */
    NEURONIC_BASE_UNSUPPORTED   /* any other device */
} neuronic_base_class_t;

typedef enum {
    NEURONIC_EXP_ABSENT = 0, /* ID 0x00 and GPIO 0x00: nothing drives MISO */
    NEURONIC_EXP_PRESENT,    /* ID 0x1D with the slot's code */
    NEURONIC_EXP_WRONG       /* anything else: wrong strap, wrong device or bus fault */
} neuronic_exp_class_t;

neuronic_base_class_t neuronic_classify_base(uint8_t id, uint8_t gpio_register);
neuronic_exp_class_t neuronic_classify_expansion(uint8_t slot, uint8_t id, uint8_t gpio_register);

typedef enum {
    NEURONIC_MARK_NONE = 0, /* no valid module, or no neighbour */
    NEURONIC_MARK_LOW,
    NEURONIC_MARK_HIGH,
    NEURONIC_MARK_DISAGREE
} neuronic_mark_class_t;

/* MARK verdict for frame k from frames k-1, k and k+1 (next == NONE when no frame follows).
 * A disagreement is tolerated only as a one-sample split at a clean edge: k-1 and k+1 agree
 * on different levels (or k is the first frame of an epoch and k+1 agrees). */
bool neuronic_mark_flag(neuronic_mark_class_t prev,
                        neuronic_mark_class_t cur,
                        neuronic_mark_class_t next);

typedef struct {
    bool have_prev[NEURONIC_MAX_SLOTS];
    uint8_t prev[NEURONIC_MAX_SLOTS][18];
} neuronic_check_state_t;

typedef struct {
    uint8_t flags;                          /* STATUS_BAD..REF_FAULT except MARK_DISAGREE */
    uint8_t slot_flags[NEURONIC_MAX_SLOTS]; /* per physical slot */
    neuronic_mark_class_t mark;
} neuronic_frame_verdict_t;

void neuronic_check_reset(neuronic_check_state_t *state);
/* Never modifies raw. raw holds the present slots' device frames in slot order. */
void neuronic_check_frame(neuronic_check_state_t *state,
                          neuronic_variant_t variant,
                          uint8_t slot_bitmap,
                          const uint8_t *raw,
                          neuronic_frame_verdict_t *verdict);

/* ---- Timing (fCLK 2.048 MHz) ---- */
uint32_t neuronic_period_us(uint16_t rate_sps);       /* tDR */
uint32_t neuronic_settle_us(uint16_t rate_sps);       /* tSETTLE, rounded up */
uint8_t neuronic_settle_frames(uint16_t rate_sps);    /* ceil(tSETTLE / tDR) */

#define NEURONIC_BUDGET_CS_OVERHEAD_US (NEURONIC_CS_SETUP_US + NEURONIC_DECODE_US + NEURONIC_CS_HIGH_US)
#define NEURONIC_BUDGET_SOFTWARE_PER_DEVICE_US 25u /* [assumed] driver call + checks */
#define NEURONIC_BUDGET_WAKE_LATENCY_US 100u       /* [assumed] ISR -> task wake-up */

typedef struct {
    uint32_t period_us;
    uint32_t transfer_us; /* SCLK time for all devices */
    uint32_t total_us;    /* wake latency + per-device cost + 10 us guard */
    uint32_t limit_us;    /* half the period */
    bool fits;
} neuronic_budget_t;

bool neuronic_read_budget(uint8_t devices,
                          uint8_t device_bytes,
                          uint32_t sclk_hz,
                          uint16_t rate_sps,
                          neuronic_budget_t *budget);

/* ---- Stack state machine ---- */

typedef enum {
    NEURONIC_OK = 0,
    NEURONIC_ERR_STATE,      /* not valid in the current state */
    NEURONIC_ERR_ARG,
    NEURONIC_ERR_HAL,        /* GPIO/SPI failure; IF_EN dropped */
    NEURONIC_ERR_NO_CLOCK,   /* no valid ID after reset; IF_EN dropped */
    NEURONIC_ERR_AMBIGUOUS,  /* 0x1D + code 00 on CS1; IF_EN dropped, GPIO49 stays input */
    NEURONIC_ERR_BOARD,      /* wrong or unsupported identity; IF_EN dropped */
    NEURONIC_ERR_READBACK,   /* register read-back mismatch; IF_EN dropped */
    NEURONIC_ERR_REFUSED,    /* the register guard refused a write; nothing was sent */
    NEURONIC_ERR_BUDGET,     /* the read-time budget does not fit */
    NEURONIC_ERR_STACK_LOST  /* recovery failed; IF_EN dropped */
} neuronic_result_t;

typedef enum {
    NEURONIC_STACK_OFF = 0, /* boot state, IF_EN low */
    NEURONIC_STACK_READY,   /* woken, identified, SDATAC, START low */
    NEURONIC_STACK_RUNNING, /* RDATAC, START high */
    NEURONIC_STACK_FAULTED  /* stack lost; IF_EN low until the next WAKE */
} neuronic_stack_state_t;

typedef enum {
    NEURONIC_STEP_IDLE = 0,
    NEURONIC_STEP_FRAME,     /* a frame was read (and possibly the previous one committed) */
    NEURONIC_STEP_DISCARDED, /* settling frame read and discarded */
    NEURONIC_STEP_RECOVERED, /* timeout/anomaly ended the epoch; a new epoch is running */
    NEURONIC_STEP_FAILED     /* the stack was lost; IF_EN dropped */
} neuronic_step_t;

typedef struct {
    uint32_t vcap1_wait_ms;          /* >= 3000 (provisional bench margin) */
    uint32_t ref_settle_ms;          /* 1000 */
    uint32_t recovery_probe_wait_ms; /* 100 */
    uint32_t recovery_wait_ms;       /* 1000 */
    uint8_t recovery_attempts;       /* 6 */
    uint32_t period_tolerance_ppm;   /* 10000 = +/-1 % */
    uint32_t sclk_hz;
    uint32_t sclk_max_hz;            /* 1 MHz until P-04 */
    uint16_t rate_sps;               /* 250 */
    bool bench_internal_clock;       /* R72 fallback: base only, wider period tolerance */
} neuronic_stack_config_t;

typedef struct {
    uint8_t id;
    uint8_t gpio;
    uint8_t registers[NEURONIC_REGISTER_COUNT];
    bool registers_valid;
} neuronic_slot_state_t;

typedef void (*neuronic_mvdd_callback_t)(void *user, const neuronic_mvdd_report_t *report);

typedef struct {
    const neuronic_hal_t *hal;
    neuronic_stack_config_t cfg;
    neuronic_stack_state_t state;
    neuronic_variant_t variant;
    uint8_t slot_bitmap;
    uint8_t device_bytes;
    neuronic_slot_state_t slot[NEURONIC_MAX_SLOTS];
    bool cs3_output;
    bool mode_applied;
    neuronic_mode_t mode;
    uint32_t session_id;

    /* Core counters for STATS (the transport fills the remaining fields). */
    neuronic_stats_v3_t stats;

    /* Acquisition */
    uint64_t start_t_us;
    uint64_t first_edge_floor_us; /* start_t_us + tSETTLE / 2: earlier edges are stale */
    bool have_last_event;
    uint64_t last_event_t_us;
    uint32_t last_event_seq;
    bool seq_origin_set;
    uint32_t seq_origin;  /* ISR sequence of the first edge of the current epoch */
    uint32_t index_base;  /* drdy_index of that edge */
    uint32_t last_index;  /* drdy_index of the last accepted edge */
    uint32_t next_index;  /* acquisition edges since START (STATS drdy_isr_count) */
    uint8_t settle_remaining;
    bool have_pending;
    bool pending_after_backlog; /* the held frame was read after skipping queued edges */
    neuronic_frame_t pending;
    neuronic_mark_class_t pending_mark;
    neuronic_mark_class_t prev_mark;
    neuronic_check_state_t checks;

    neuronic_mvdd_report_t last_mvdd;
    neuronic_mvdd_callback_t on_mvdd;
    void *user;

    char message[192];
} neuronic_stack_t;

void neuronic_stack_init(neuronic_stack_t *stack,
                         const neuronic_hal_t *hal,
                         const neuronic_stack_config_t *config);
/* Step 1: called as early in boot as possible. IF_EN low first, pull-downs on MISO and
 * DRDY, CS1/CS2 high, START/RESET_N/PWDN_N/SCLK/MOSI low, GPIO49 input with pull-up. */
neuronic_result_t neuronic_stack_boot_pins(neuronic_stack_t *stack);
/* Steps 2-9 of firmware/A0_7_FIRMWARE.md §1.4. */
neuronic_result_t neuronic_stack_wake(neuronic_stack_t *stack);
neuronic_result_t neuronic_stack_apply_mode(neuronic_stack_t *stack, neuronic_mode_t mode);
neuronic_result_t neuronic_stack_set_rate(neuronic_stack_t *stack, uint16_t rate_sps);
neuronic_result_t neuronic_stack_set_sclk(neuronic_stack_t *stack, uint32_t sclk_hz);
neuronic_result_t neuronic_stack_regdump(neuronic_stack_t *stack,
                                         uint8_t slot,
                                         uint8_t registers[NEURONIC_REGISTER_COUNT]);
/* START preconditions (READY, MODE applied, read budget fits). Changes nothing but the
 * message, so the caller can reset its own session counters before a START that will begin
 * a session; neuronic_stack_start() checks the same again. */
neuronic_result_t neuronic_stack_start_check(neuronic_stack_t *stack);
neuronic_result_t neuronic_stack_start(neuronic_stack_t *stack, uint32_t session_id);
neuronic_step_t neuronic_stack_step(neuronic_stack_t *stack, neuronic_ring_t *ring);
neuronic_result_t neuronic_stack_stop(neuronic_stack_t *stack, neuronic_ring_t *ring);
void neuronic_stack_sleep(neuronic_stack_t *stack);
/* Guarded register write (every byte passes neuronic_register_write_allowed before any
 * SPI traffic). Used internally; public so tests can prove refusals never reach the bus. */
neuronic_result_t neuronic_stack_write_registers(neuronic_stack_t *stack,
                                                 uint8_t slot,
                                                 uint8_t start,
                                                 const uint8_t *values,
                                                 uint8_t count);

const char *neuronic_result_name(neuronic_result_t result);
const char *neuronic_variant_name(neuronic_variant_t variant);

#endif
