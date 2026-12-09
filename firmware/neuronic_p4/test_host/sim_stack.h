#ifndef SIM_STACK_H
#define SIM_STACK_H

/* Host-side model of the J11 bus with 0-3 ADS1299(-6) devices on a shared MISO.
 * It is a test oracle, not a datasheet-complete model: it implements the behaviour the
 * firmware depends on and records every bus-rule violation it can observe. */

#include "neuronic_stack.h"

#define SIM_MAX_VIOLATIONS 64
#define SIM_MAX_STOPS 8
#define SIM_MAX_SERVED 8192
#define SIM_QUEUE 64
#define SIM_NEVER UINT64_MAX

typedef struct {
    bool fitted;
    uint8_t id;          /* full ID register, e.g. 0x3D (ADS1299-6) or 0x3E (ADS1299) */
    uint8_t code;        /* GPIO4:GPIO3 strap code */
    bool eight_channel;
    uint16_t avdd_mv;    /* for MVDD */
    uint16_t dvdd_mv;
    /* fault injection (by global conversion number, -1 = off) */
    int64_t stall_from;
    bool railed;
    int64_t gpio2_low_at;
    int64_t code_wrong_at;
    int mark_lag;        /* sees MARK edges this many conversions late */
    bool status_reversed;
    bool miso_stuck_high;
    bool pg_register_low; /* GPIO2 reads low in RREG GPIO */
    int64_t status_bad_at; /* status word top nibble wrong at this conversion */
    int corrupt_reg;       /* RREG returns this register with bit 4 flipped, -1 = off */
    /* state */
    uint8_t regs[NEURONIC_REGISTER_COUNT];
    bool rdatac;
    int phase;
    uint8_t start;
    uint8_t count;
    uint8_t pos;
    uint8_t out[32];
    uint8_t out_len;
    uint8_t latch[27];
    uint8_t data_prev[24];
    bool have_latch;
    uint32_t rng;
    uint32_t ch78_writes;
} sim_device_t;

typedef struct {
    uint64_t now_ns;
    neuronic_pin_mode_t mode[NEURONIC_PIN_COUNT];
    int level[NEURONIC_PIN_COUNT];
    bool configured[NEURONIC_PIN_COUNT];
    uint32_t sclk_hz;

    /* power and clock (absolute ns) */
    uint64_t stack_on_ns;   /* SW1 closes */
    uint64_t off_from_ns;   /* stack outage window, SIM_NEVER = none */
    uint64_t off_until_ns;
    bool clock_on_pwdn;     /* A0.5 / internal-clock style: clock needs PWDN_N high */
    uint64_t rail_ramp_ns;
    uint64_t pg_hold_ns;    /* U10 Y1_OE hold after rails in window */
    uint64_t vcap1_charge_ns;
    uint64_t vcap1_hold_ns; /* outages shorter than this keep VCAP1 charged */
    struct {
        uint64_t from;
        uint64_t until;
    } stops[SIM_MAX_STOPS];
    bool stop_applied[SIM_MAX_STOPS];
    int nstops;
    bool outage_applied;

    uint64_t pwdn_rise_ns;
    uint64_t reset_fall_ns;
    bool reset_fall_valid;
    uint64_t last_reset_ns;      /* release of the last RESET_N pulse */
    uint64_t last_compliant_ns;  /* release of the last compliant pulse, SIM_NEVER = none */
    uint32_t resets;
    uint32_t compliant_resets;

    sim_device_t dev[NEURONIC_MAX_SLOTS];

    /* bus */
    int cs_low;                     /* slot whose CS is low, 0 = none */
    uint8_t cs_mask;                /* bit (slot - 1) set while that CS is low */
    int if_en_falls;
    uint8_t pins_at_if_en_fall;     /* START | RESET_N << 1 | PWDN_N << 2 at the last IF_EN fall */
    uint64_t cs_rise_ns[NEURONIC_MAX_SLOTS];
    uint64_t last_byte_end_ns;
    uint64_t byte_start_ns;         /* start of the SPI byte being decoded */
    bool byte_started_finishing;    /* finish_pending was set when that byte started */
    bool window_has_bytes;
    uint64_t window_gconv;
    uint32_t xfer_overhead_ns;
    uint32_t slow_read_ns;          /* extra delay before each multi-byte frame read */

    /* conversions and DRDY */
    uint64_t next_drdy_ns;
    uint64_t last_edge_ns;          /* latest DRDY edge, SIM_NEVER before the first */
    bool finish_pending;            /* START fell: the conversion in progress still completes */
    bool latched_edge;              /* an edge occurred while the interrupt was disarmed */
    bool stale_irq_on_arm;          /* model: a latched edge fires once when DRDY is armed */
    uint32_t spi_fail_at;           /* spi_transfer call number that fails, 0 = never */
    uint32_t stale_events;
    uint64_t gconv;                 /* conversions since sim start (all epochs and MVDD) */
    uint32_t latch_seq;             /* ISR sequence number of the edge that loaded the latches */
    uint64_t gconv_of_seq[4096];    /* conversion number of each ISR edge (seq % 4096) */
    int64_t anomaly_at;
    int64_t anomaly_shift_ns;
    bool irq;
    uint32_t isr_seq;
    struct {
        uint32_t seq;
        uint64_t t_ns;
    } q[SIM_QUEUE];
    int qhead;
    int qcount;
    uint32_t isr_latency_ns;
    int64_t ref_fault_from;
    int64_t mark_toggle[16];
    int nmark;

    int eff[NEURONIC_PIN_COUNT];    /* device-side (B-side) levels after the buffers */

    /* observations */
    bool base_id_seen;
    bool base_code_seen;
    uint32_t late_reads;
    uint32_t frame_reads;
    uint32_t wreg_bytes;
    uint32_t spi_calls;
    uint32_t transfers_with_if_en_low;
    struct {
        uint32_t seq;
        uint8_t slot;
        uint8_t bytes[27];
        uint8_t len;
    } served[SIM_MAX_SERVED];
    int nserved;
    char violations[SIM_MAX_VIOLATIONS][160];
    int nviol;
    char last_log[256];
    bool verbose;

    neuronic_hal_t hal;
} sim_t;

void sim_init(sim_t *sim);
/* Fit a device at CS slot (1..3). */
void sim_fit(sim_t *sim, uint8_t slot, uint8_t id, uint8_t code, bool eight_channel);
/* Typical scenarios */
void sim_a07_stack(sim_t *sim, uint8_t slot_bitmap);
void sim_a05_board(sim_t *sim);
void sim_add_clock_stop(sim_t *sim, uint64_t from_ns, uint64_t duration_ns);
void sim_add_outage(sim_t *sim, uint64_t from_ns, uint64_t duration_ns);
void sim_toggle_mark(sim_t *sim, int64_t at_gconv);
void sim_violation(sim_t *sim, const char *format, ...);
uint64_t sim_now_us(sim_t *sim);
void sim_print_violations(const sim_t *sim);
bool sim_vcap1_ready_at(const sim_t *sim, uint64_t t_ns);

/* Default stack configuration used by the tests. */
neuronic_stack_config_t sim_default_config(void);

#endif
