/*
 * Software model of the Neuronic A0.8 (RC3.1) EEG base + optional expansion
 * board carrying one or two TI ADS1299-6 ADCs, implementing neuronic_hal_t.
 *
 * Written solely from the A0.8 contract documents and the TI ADS1299 data
 * sheet (SBAS499C, July 2012, Revised January 2017). Not run on hardware yet.
 */
#pragma once

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#include "../../components/neuronic_core/include/neuronic_hal.h"

#ifdef __cplusplus
extern "C" {
#endif

/* --------------------------------------------------------------------------
 * Hardware and ADS1299-6 constants (with SBAS499C section/page references)
 * -------------------------------------------------------------------------- */

#define SIM_MAX_CHIPS              2u  /* Base (slot 0) + optional expansion (slot 1); interface-a08.json */
#define SIM_NUM_CHANNELS           6u  /* ADS1299-6 has 6 active channels; SBAS499C Sec. 5, p. 5 */
#define SIM_NUM_REGS              24u  /* Addresses 0x00..0x17; SBAS499C Sec. 9.6 Table 11, p. 44 */
#define SIM_FRAME_BYTES           21u  /* 3 status + 6 * 3 channel bytes; SBAS499C Sec. 9.4.4.2, p. 36; interface-a08.json */
#define SIM_STATUS_BYTES           3u  /* 24 status bits; SBAS499C Sec. 9.4.4.2, p. 36 */

/* Nominal clock frequencies and timing constants. */
#define SIM_HOST_CLK_HZ     80000000u  /* 80 MHz capture tick clock; neuronic_hal.h NEU_TICKS_PER_US */
#define SIM_BOARD_CLK_HZ     2048000u  /* External master clock fCLK; SBAS499C Sec. 7.3, p. 8; BENCH Test B */
#define SIM_SPI_CLK_HZ       1000000u  /* Fixed 1 MHz SPI mode 1; BENCH C4, SPI_TIMING.md, SPEC A1 */
#define SIM_TICKS_PER_SPI_BIT     80u  /* 1 us per SCLK cycle at 1 MHz = 80 ticks at 80 MHz */
#define SIM_TICKS_PER_SPI_BYTE   640u  /* 8 us per byte at 1 MHz = 640 ticks */

/* ADS1299 timing requirements in tCLK (1 / 2.048 MHz = 488.28125 ns). */
#define SIM_TCLK_POR          262144u  /* tPOR = 2^18 tCLK = 128 ms; SBAS499C Sec. 11.1 Table 30, p. 70 */
#define SIM_TCLK_RST_MIN           2u  /* tRST >= 2 tCLK; SBAS499C Sec. 11.1 Table 30, p. 70 */
#define SIM_TCLK_RST_INIT         18u  /* 18 tCLK after RESET; SBAS499C Sec. 9.4.2, p. 35; Sec. 9.5.3.4, p. 41 */
#define SIM_TCLK_SDECODE           4u  /* tSDECODE = 4 tCLK; SBAS499C Sec. 7.6, p. 12; Sec. 9.5.3.1, p. 40 */
#define SIM_TCLK_SCCS              4u  /* tSCCS >= 4 tCLK; SBAS499C Sec. 7.6, p. 12 */
#define SIM_TCLK_CSH               2u  /* tCSH >= 2 tCLK; SBAS499C Sec. 7.6, p. 12 */
#define SIM_TCLK_UPDATE            4u  /* tUPDATE = 4 tCLK; SBAS499C Sec. 9.4.1.1, p. 34; Fig. 46, p. 41 */
#define SIM_TCLK_SDSU             16u  /* tSDSU = 16 tCLK; SBAS499C Sec. 9.4.5 Table 8, p. 37 */
#define SIM_TCLK_DSHD             16u  /* tDSHD = 16 tCLK; SBAS499C Sec. 9.4.5 Table 8, p. 37 */
#define SIM_TCLK_START_MIN         2u  /* START pulse >= 2 tCLK; SBAS499C Sec. 9.4.1, p. 34 */
#define SIM_TCLK_WAKEUP_STANDBY   64u  /* 31.25 us = 64 tCLK; SBAS499C Sec. 7.5, p. 10 */

/* Board contract timing minimums in us (BENCH.md C3, E6, F; SPEC.md S1, A5). */
#define SIM_CONTRACT_VCAP1_US       9700000u /* Up to 9.7 s for 100 uF C24; BENCH C3.3 */
#define SIM_CONTRACT_REF_SETTLE_US   150000u /* 150 ms typ internal ref start-up; SBAS499C Sec. 7.5, p. 10 */
#define SIM_CONTRACT_RST_PULSE_US        10u /* >= 10 us RESET low; BENCH C3.4, SPEC S1 */
#define SIM_CONTRACT_RST_WAIT_US         50u /* >= 50 us after RESET high; BENCH C3.4, SPEC S1 */
#define SIM_CONTRACT_SCLK_TO_CS_US        3u /* >= 3 us last SCLK to CS high; BENCH E6, SPEC A5 */
#define SIM_CONTRACT_CS_HIGH_SAME_US      2u /* >= 2 us CS high before same chip; BENCH E6, SPEC A5 */
#define SIM_CONTRACT_BETWEEN_CHIPS_US     1u /* >= 1 us between two chips; BENCH E6, SPEC A5 */
#define SIM_CONTRACT_DRDY_SILENCE_US      3u /* >= 3 us silence on both sides of DRDY; BENCH E6, SPEC A5 */
#define SIM_CONTRACT_RELEASE_DEFAULT_US 20000u /* U10 CT-open 12..28 ms; interface-a08.json */
#define SIM_CONTRACT_CLK_STOP_US          1u /* <= 5 us; BENCH C6, F1, F2 */
#define SIM_CONTRACT_RUN_OK_FALL_US       2u /* <= 10 us; BENCH C6, F1, F2 */

/* Maximum single SPI transfer length allowed before flagging SIM_VIOL_SPI_TOO_LONG.
 * Longest valid transfer on ADS1299-6 is RREG all 24 regs = 2 + 24 = 26 bytes.
 * We allow up to 32 bytes for chained commands while still checking command-specific bounds. */
#define SIM_MAX_SPI_TRANSFER_BYTES       32u

/* ADS1299-6 register addresses; SBAS499C Sec. 9.6 Table 11, p. 44. */
enum {
    SIM_REG_ID         = 0x00,
    SIM_REG_CONFIG1    = 0x01,
    SIM_REG_CONFIG2    = 0x02,
    SIM_REG_CONFIG3    = 0x03,
    SIM_REG_LOFF       = 0x04,
    SIM_REG_CH1SET     = 0x05,
    SIM_REG_CH2SET     = 0x06,
    SIM_REG_CH3SET     = 0x07,
    SIM_REG_CH4SET     = 0x08,
    SIM_REG_CH5SET     = 0x09,
    SIM_REG_CH6SET     = 0x0A,
    SIM_REG_CH7SET     = 0x0B,
    SIM_REG_CH8SET     = 0x0C,
    SIM_REG_BIAS_SENSP = 0x0D,
    SIM_REG_BIAS_SENSN = 0x0E,
    SIM_REG_LOFF_SENSP = 0x0F,
    SIM_REG_LOFF_SENSN = 0x10,
    SIM_REG_LOFF_FLIP  = 0x11,
    SIM_REG_LOFF_STATP = 0x12,
    SIM_REG_LOFF_STATN = 0x13,
    SIM_REG_GPIO       = 0x14,
    SIM_REG_MISC1      = 0x15,
    SIM_REG_MISC2      = 0x16,
    SIM_REG_CONFIG4    = 0x17
};

/* ADS1299 SPI commands; SBAS499C Sec. 9.5.3 Table 10, p. 40. */
enum {
    SIM_CMD_WAKEUP  = 0x02,
    SIM_CMD_STANDBY = 0x04,
    SIM_CMD_RESET   = 0x06,
    SIM_CMD_START   = 0x08,
    SIM_CMD_STOP    = 0x0A,
    SIM_CMD_RDATAC  = 0x10,
    SIM_CMD_SDATAC  = 0x11,
    SIM_CMD_RDATA   = 0x12,
    SIM_CMD_RREG    = 0x20, /* 001r rrrr */
    SIM_CMD_WREG    = 0x40  /* 010r rrrr */
};

/* ADS1299-6 ID lower 5 bits: bit4=1, DEV_ID=11, NU_CH=01 -> 0x1D.
 * SBAS499C Sec. 9.6.1.1 Table 12, p. 45; BENCH C3.5; interface-a08.json. */
#define SIM_ADS1299_6_ID_MASK  0x1Fu
#define SIM_ADS1299_6_ID_VALUE 0x1Du

/* Healthy external GPIO[4:1] pin states (SPEC.md A6b, RC3.1 netlist):
 *   GPIO4:3 = slot code (01 base, 10 expansion; R83/R84)
 *   GPIO2   = PG_LOCAL of own board via R85 1k (1 = supplies good, 0 = TP8 low)
 *   GPIO1   = MARK line via R76 1k from U14 + R37 36k pulldown (1 = U14 on & rest high)
 * Healthy GPIO register reads 0x7F (base) and 0xBF (expansion). */
#define SIM_SLOT1_GPIO_PINS    0x07u /* GPIO4..1 = 0111 -> GPIO reg 0x7F, status low nibble 0x7 */
#define SIM_SLOT2_GPIO_PINS    0x0Bu /* GPIO4..1 = 1011 -> GPIO reg 0xBF, status low nibble 0xB */

/* --------------------------------------------------------------------------
 * Rule checker violations
 * -------------------------------------------------------------------------- */

typedef enum {
    SIM_VIOL_NONE = 0,
    SIM_VIOL_SPI_IF_EN_LOW,          /* SPI transfer attempted while IF_EN is low (SPEC P4) */
    SIM_VIOL_SPI_CLK_OFF,            /* SPI transfer attempted while master clock is stopped (BENCH Later 5, SPEC S3) */
    SIM_VIOL_PAUSE_SCLK_TO_CS_HIGH,  /* < 3 us from final SCLK edge to CS rising (BENCH E6, SPEC A5) */
    SIM_VIOL_PAUSE_CS_HIGH_SAME,     /* < 2 us CS high before selecting same chip (BENCH E6, SPEC A5) */
    SIM_VIOL_PAUSE_BETWEEN_CHIPS,    /* < 1 us between deselecting one chip and selecting the other (BENCH E6, SPEC A5) */
    SIM_VIOL_PAUSE_AFTER_DRDY,       /* < 3 us silence after DRDY falling edge before SPI (BENCH E6, SPEC A5) */
    SIM_VIOL_PAUSE_BEFORE_DRDY,      /* < 3 us silence after SPI before DRDY falling edge, or SPI overlaps DRDY (BENCH E6, SPEC A5) */
    SIM_VIOL_BOTH_CS_LOW,            /* CS1_N and CS2_N low simultaneously while IF_EN high */
    SIM_VIOL_SPI_TOO_LONG,           /* Transfer/frame/register range exceeds allowed length */
    SIM_VIOL_REG_READONLY,           /* WREG attempted on read-only register (ID, LOFF_STATP, LOFF_STATN) */
    SIM_VIOL_REG_RESERVED,           /* WREG wrote wrong reserved bit or "do not use" code (SBAS499C Sec. 9.6) */
    SIM_VIOL_REG_FORBIDDEN,          /* WREG wrote value disallowed by A0.8 contract (e.g. CONFIG1 != 0x96) */
    SIM_VIOL_IF_EN_UNSAFE_PINS,      /* IF_EN raised before CS1=1, CS2=1, RESET=0, PWDN=0, START=0 (HARNESS 9, SPEC P3/P4) */
    SIM_VIOL_IF_EN_WHILE_FAULT,      /* IF_EN raised while fault_latched is still set (neuronic_hal.h) */
    SIM_VIOL_EARLY_RESET,            /* RESET issued before VCAP1 >= 1.1 V and tPOR = 2^18 tCLK (BENCH C3.3, SBAS499C 11.1) */
    SIM_VIOL_RESET_PULSE_SHORT,      /* RESET_N low duration < 10 us (BENCH C3.4, SPEC S1) */
    SIM_VIOL_RESET_WAIT_SHORT,       /* SPI sent < 50 us (or < 18 tCLK) after RESET (BENCH C3.4, SBAS499C 9.4.2) */
    SIM_VIOL_BIAS_ON_EXPANSION,      /* BIAS enabled on expansion board (BENCH G, SPEC B1, interface-a08.json) */
    SIM_VIOL_LEAD_OFF_ENABLED,       /* Lead-off enabled on either chip (SPEC S4) */
    SIM_VIOL_CH78_ENABLED,           /* Channel 7 or 8 enabled on ADS1299-6 (SPEC S4, interface-a08.json) */
    SIM_VIOL_GPIO_OUTPUT,            /* GPIO register configured any of GPIO1..4 as output (SPEC A6b) */
    SIM_VIOL_CMD_DECODE_VIOLATION,   /* Command sent within 4 tCLK tSDECODE or during STANDBY (SBAS499C 9.5.3) */
    SIM_VIOL_SPI_BEFORE_POWERUP      /* SPI sent while PWDN_N low or before VCAP1/tPOR ready */
} sim_violation_kind_t;

typedef struct {
    uint64_t ticks;              /* 80 MHz controller tick when detected */
    uint8_t chip;                /* 0 = base, 1 = expansion, 0xFF = board/bus */
    sim_violation_kind_t kind;
    uint8_t addr;                /* Register address if applicable */
    uint8_t value;               /* Register/command value if applicable */
    char reason[96];
} sim_violation_t;

#define SIM_MAX_VIOLATIONS 256u

/* --------------------------------------------------------------------------
 * Known per-channel input signal model
 * -------------------------------------------------------------------------- */

typedef enum {
    SIM_SIG_DC_SINE = 0, /* V(t) = dc_v + amp_v * sin(2*pi*freq_hz*t + phase_rad) */
    SIM_SIG_RAMP_CODE    /* Exact integer code: base_code + step_code * sample_index (clamped to 24-bit signed) */
} sim_signal_mode_t;

typedef struct {
    sim_signal_mode_t mode;
    double dc_v;         /* DC differential voltage in Volts (for SIM_SIG_DC_SINE) */
    double amp_v;        /* Sine amplitude in Volts (for SIM_SIG_DC_SINE) */
    double freq_hz;      /* Sine frequency in Hz (for SIM_SIG_DC_SINE) */
    double phase_rad;    /* Initial phase in radians (for SIM_SIG_DC_SINE) */
    int32_t base_code;   /* Starting 24-bit signed code (for SIM_SIG_RAMP_CODE) */
    int32_t step_code;   /* Per-sample increment (for SIM_SIG_RAMP_CODE) */
} sim_signal_cfg_t;

/* --------------------------------------------------------------------------
 * Scheduled fault injection (startable at any 80 MHz tick)
 * -------------------------------------------------------------------------- */

typedef enum {
    SIM_FAULT_NONE = 0,
    SIM_FAULT_SUPPLY_FAIL_BASE,   /* Pull base TP8 (PG_LOCAL) low -> base TP9 low, clk stops, RUN_OK falls (BENCH C6/F2) */
    SIM_FAULT_SUPPLY_FAIL_EXP,    /* Pull exp TP8 (PG_LOCAL) low -> both TP9 low, clk stops, RUN_OK falls (BENCH F1) */
    SIM_FAULT_RUN_OK_WIRE_OPEN,   /* Pull RUN_OK wire open -> HOST_RUN_OK low while board clock runs (BENCH F5) */
    SIM_FAULT_RUN_OK_BOUNCE,      /* Bounce HOST_RUN_OK low/high count times (param_ticks=low, param2_ticks=high) */
    SIM_FAULT_CLK_STOP,           /* Stop master clock Y1 directly for duration_ticks (0 = permanent) */
    SIM_FAULT_CLK_ADD_PULSE,      /* Inject param_u32 (default 1) extra master clock pulse(s) -> period shorter by 0.488 us */
    SIM_FAULT_CLK_DROP_PULSE,     /* Drop param_u32 (default 1) master clock pulse(s) -> period longer by 0.488 us */
    SIM_FAULT_DRDY_MISSING,       /* Suppress next param_u32 (default 1) DRDY falling edge(s) on chip_mask */
    SIM_FAULT_DRDY_DOUBLED,       /* Emit extra DRDY falling edge param_ticks after next DRDY on chip_mask */
    SIM_FAULT_DRDY_LATE,          /* Delay next param_u32 (default 1) DRDY edge(s) on chip_mask by param_ticks */
    SIM_FAULT_DRDY_SKEW,          /* Offset chip's DRDY by param_ticks (0 = clear) on chip_mask (count=0 persistent) */
    SIM_FAULT_STALE_DATA,         /* Chip repeats previous conversion codes for param_u32 samples (0 = permanent) */
    SIM_FAULT_WRONG_ID,           /* Override chip ID register to param_u8 on chip_mask */
    SIM_FAULT_WRONG_SLOT_CODE,    /* Override chip external GPIO[4:1] to param_u8 (lower 4 bits) on chip_mask */
    SIM_FAULT_MISSING_CHIP,       /* Chip stops driving MISO and stops emitting DRDY on chip_mask */
    SIM_FAULT_STUCK_MISO,         /* Force MISO byte to param_u8 (0x00 or 0xFF) for duration_ticks (0 = permanent) */
    SIM_FAULT_BIT_FLIP,           /* XOR byte param_u32 with (1u << (param_u8 & 7)) on next transfer for chip_mask */
    SIM_FAULT_LOST_CAPTURE,       /* Drop next param_u32 (default 1) hardware capture events of source=(neu_edge_t)param_u8 */
    SIM_FAULT_SPI_ERROR,          /* Next param_u32 (default 1) spi_transfer calls return (neu_hal_err_t)param_u8 */
    SIM_FAULT_GPIO2_PG_LOW,       /* Force ADC GPIO2 (PG_LOCAL) low on chip_mask while RUN_OK stays high (broken interlock; SPEC A6b) */
    SIM_FAULT_MARKER_LOW          /* Pull marker line (GPIO1, J18.12) low on chip_mask (0x03 = both boards, 0x01/0x02 = one board; SPEC A6b) */
} sim_fault_kind_t;

typedef struct {
    uint64_t at_ticks;       /* Tick when fault activates (<= now_ticks fires immediately) */
    uint64_t duration_ticks; /* Duration for timed faults (0 = indefinite / one-shot per kind) */
    sim_fault_kind_t kind;
    uint8_t chip_mask;       /* Bit 0 = base (chip 0), Bit 1 = expansion (chip 1), 0x3 = both */
    uint8_t param_u8;        /* Kind-specific byte (ID, slot GPIO, stuck byte, bit index, edge source, hal err) */
    uint32_t param_u32;      /* Kind-specific count or byte index */
    uint64_t param_ticks;    /* Kind-specific tick offset / low duration */
    uint64_t param2_ticks;   /* Kind-specific second duration (bounce high duration) */
    /* Internal scheduler flags (leave zeroed by caller). */
    bool armed;
    bool active;
    bool done;
} sim_fault_t;

#define SIM_MAX_FAULTS        64u
#define SIM_MAX_CAPTURE_FIFO 128u

/* --------------------------------------------------------------------------
 * Configuration and board state
 * -------------------------------------------------------------------------- */

typedef struct {
    bool has_expansion;           /* true = 2-board stack, false = 1-board SOLO base */
    int32_t host_clk_ppm;         /* Controller 80 MHz clock drift in ppm */
    int32_t board_clk_ppm;        /* Board 2.048 MHz Y1 oscillator drift in ppm */
    double avdd_v[SIM_MAX_CHIPS]; /* Analog supply AVDD (nominal 5.0 V) */
    double dvdd_v[SIM_MAX_CHIPS]; /* Digital supply DVDD (nominal 3.3 V) */
    double vref_v[SIM_MAX_CHIPS]; /* Internal reference VREF (nominal 4.5 V) */
    double temp_c[SIM_MAX_CHIPS]; /* Die temperature in deg C (nominal 25.0 C) */
    uint8_t chip_rev[SIM_MAX_CHIPS];  /* ID register REV_ID[2:0] (default 1 -> ID 0x3D) */
    uint8_t gpio_pins[SIM_MAX_CHIPS]; /* Slot straps in bits 3:2 (default 0x7 base, 0xB exp; bits 1:0 driven live by PG_LOCAL/MARK) */
    uint32_t vcap1_charge_us;     /* VCAP1 charge time to 1.1 V (default 9,700,000 us; BENCH C3.3) */
    uint32_t ref_settle_us;       /* Internal VREF start-up time (default 150,000 us; SBAS499C p. 10) */
    uint32_t power_on_delay_us;   /* Initial board power-up delay before BOARD_RUN_OK rises (default 0) */
    uint32_t release_delay_us;    /* U10 stretcher hold after MODULE_OK rises (default 20,000 us; 12..28 ms) */
    uint32_t clk_stop_delay_us;   /* Delay from PG_LOCAL drop to master clock stop (default 1 us; <= 5 us) */
    uint32_t run_ok_fall_delay_us;/* Delay from PG_LOCAL drop to RUN_OK fall (default 2 us; <= 10 us) */
    uint8_t idle_miso_byte;       /* MISO value when no chip drives bus (default 0x00) */
    uint32_t miso_decay_us;       /* RC3.1 has no pull-down on SPI_MISO, only 5 Mohm inside U4 with about 15 pF. When nobody
                                   * drives it, a high level stays for this long (default 100 us; UINT32_MAX = for ever). */
    uint32_t capture_fifo_cap;    /* Hardware capture FIFO capacity (1..SIM_MAX_CAPTURE_FIFO, default 64) */
    uint64_t initial_ticks;       /* Starting 80 MHz tick counter (default 0) */
} sim_config_t;

/* Internal SPI command parser state per ADS1299-6 chip. */
typedef enum {
    SIM_SPI_IDLE = 0,
    SIM_SPI_RREG_COUNT,
    SIM_SPI_RREG_DATA,
    SIM_SPI_WREG_COUNT,
    SIM_SPI_WREG_DATA,
    SIM_SPI_RDATA_STREAM
} sim_spi_state_t;

typedef struct {
    bool present;
    bool missing_fault;
    uint8_t slot_index; /* 0 = base, 1 = expansion */

    /* Physical parameters. */
    double avdd_v;
    double dvdd_v;
    double vref_v;
    double temp_c;
    uint8_t rev_id;
    uint8_t slot_pins;        /* Hardware slot strap bits [3:2] (GPIO4:3: 0x04 base, 0x08 exp) */
    bool slot_override_en;
    uint8_t slot_override_val;
    bool gpio2_pg_low_fault;  /* Broken interlock: GPIO2 low while RUN_OK stays high */
    bool marker_low_fault;    /* Marker line (GPIO1) pulled low on this board */
    bool id_override_en;
    uint8_t id_override_val;

    /* 24 registers (0x00..0x17). */
    uint8_t regs[SIM_NUM_REGS];

    /* Chip operating state. */
    bool powered_up;          /* PWDN_N == 1 and board power good */
    bool vcap1_ready;         /* VCAP1 >= 1.1 V */
    bool tpor_ready;          /* 2^18 tCLK elapsed since power-up with CLK running */
    uint64_t pwdn_high_ticks;
    uint64_t pwdn_high_clks;
    bool reset_seen_high;     /* Distinguishes initial C3.3 RESET_N rise from a reset pulse */
    bool in_reset_pin;        /* RESET_N currently low */
    uint64_t reset_low_ticks;
    uint64_t reset_low_clks;
    bool in_reset_init;       /* Inside 18 tCLK post-reset init window */
    uint64_t reset_release_ticks;
    uint64_t reset_release_clks;
    bool reset_valid;         /* Reset occurred after power-up was ready */

    bool rdatac_mode;         /* true after reset; RREG/WREG ignored while true */
    bool in_standby;
    bool wakeup_busy;
    uint64_t wakeup_done_clks;

    bool ref_enabled;
    bool ref_settled;
    uint64_t ref_enable_ticks;

    /* Conversion and DRDY state. */
    bool converting;
    bool stop_pending;        /* STOP / START low received; finishing current conversion */
    bool extra_conv_pending;  /* STOP received within tSDSU (16 tCLK) of DRDY */
    bool drdy_level;          /* true = HIGH (idle), false = LOW (data ready) */
    bool drdy_pulse_high;     /* DRDY raised for 4 tCLK tUPDATE before next DRDY fall */
    uint64_t next_drdy_clks;  /* Master clock cycle count of next DRDY falling edge */
    uint64_t next_update_clks;/* Master clock cycle count of tUPDATE (next_drdy_clks - 4) */
    uint64_t sample_count;    /* Completed conversions since START */
    uint64_t conv_start_clks; /* Board clock count when conversions started */
    uint64_t last_drdy_ticks; /* Host tick of most recent DRDY falling edge (0 if none) */
    bool has_last_drdy;

    /* Conversion output latches. */
    uint8_t latest_frame[SIM_FRAME_BYTES]; /* Most recently completed conversion */
    uint8_t shift_reg[SIM_FRAME_BYTES];    /* Output shift register being clocked out */
    uint32_t shift_byte_idx;               /* Next byte index to shift out */
    bool shift_loaded;
    bool shift_reloaded_mid_byte;          /* RDATAC parallel-load occurred mid-SPI-byte */
    bool rdata_active;                     /* true while shifting out RDATA snapshot */

    /* SPI transaction state (reset when CS rises). */
    sim_spi_state_t spi_state;
    uint8_t spi_reg_addr;
    uint8_t spi_reg_rem;
    uint32_t spi_frame_bytes_read;         /* Bytes shifted in current RDATAC/RDATA read */
    uint64_t last_cmd_clks;                /* Master clock count when previous command completed */
    bool has_last_cmd;

    /* CS timing tracking (for rule checker). */
    bool cs_selected_prev;
    bool spi_occurred_since_cs_low;
    uint64_t last_sclk_end_ticks;
    bool has_last_sclk_end;
    uint64_t last_cs_high_ticks;
    bool has_last_cs_high;

    /* Per-channel input signals. */
    sim_signal_cfg_t signals[SIM_NUM_CHANNELS];

    /* Per-chip active fault states. */
    uint32_t drdy_missing_rem;
    uint32_t drdy_late_rem;
    uint64_t drdy_late_ticks;
    bool drdy_delayed_pending;
    uint64_t drdy_delayed_at_ticks;
    bool drdy_double_armed;
    uint64_t drdy_double_delay_ticks;
    bool drdy_double_pending;
    uint64_t drdy_double_at_ticks;
    int64_t drdy_skew_ticks;
    uint32_t drdy_skew_rem;   /* 0 = persistent while drdy_skew_ticks != 0 */
    bool stale_data_en;
    uint32_t stale_data_rem;  /* 0 = permanent */
    bool bit_flip_armed;
    uint32_t bit_flip_byte;
    uint8_t bit_flip_mask;
    uint32_t bit_flip_rem;
} sim_chip_t;

/* What the chips actually see on the board side (behind buffers U4/U5/U7 and pulls). */
typedef struct {
    bool cs1_n;
    bool cs2_n;
    bool reset_n;
    bool pwdn_n;
    bool start;
    bool sclk;
    bool mosi;
} sim_board_bus_t;

typedef struct {
    sim_config_t cfg;

    /* Master simulated timebase (80 MHz controller ticks). */
    uint64_t now_ticks;

    /* Exact rational phase accumulator for master clock Y1 (2.048 MHz +/- ppm).
     * f_board / f_host = clk_num / clk_den. */
    uint64_t clk_num;
    uint64_t clk_den;
    uint64_t clk_rem;
    uint64_t board_clk_cycles;
    int64_t clk_pulse_adjust; /* Pending +N added or -N dropped pulses */

    /* Host output pin latches (as driven by firmware via pin_write). */
    bool host_out[NEU_PIN_COUNT];

    /* Effective signals seen by chips behind U4/U5/U7 and pull resistors. */
    sim_board_bus_t bus;

    /* Power-good interlock and clock state. */
    bool pg_local[SIM_MAX_CHIPS];    /* TP8 on base (0) and expansion (1) */
    bool module_ok[SIM_MAX_CHIPS];   /* TP9 on base (0) and expansion (1) */
    bool board_run_ok;               /* Internal U10 output (B side of U7 B4->A4) */
    bool master_clk_running;         /* Y1 output (TP2 / TP11) */
    bool clk_stop_fault;             /* Direct clock-stop fault active */
    bool run_ok_wire_open;           /* BENCH F5 open wire fault */
    bool run_ok_bounce_low;          /* Bounce fault currently pulling RUN_OK low */

    /* Pending board power/supervisor transition timestamps (0 = none). */
    bool power_on_pending;
    uint64_t power_on_ready_ticks;
    bool clk_stop_pending;
    uint64_t clk_stop_at_ticks;
    bool run_ok_fall_pending;
    uint64_t run_ok_fall_at_ticks;
    bool release_pending;
    uint64_t release_done_ticks;

    /* Bounce fault state. */
    bool bounce_active;
    uint32_t bounce_rem;
    bool bounce_is_low;
    uint64_t bounce_next_ticks;
    uint64_t bounce_low_ticks;
    uint64_t bounce_high_ticks;

    /* Previous host-side input pin levels for edge detection. */
    bool prev_host_run_ok;
    bool prev_host_drdy[SIM_MAX_CHIPS];

    /* Stuck MISO and SPI error fault states. */
    bool stuck_miso_active;
    uint8_t stuck_miso_byte;
    bool miso_high;                 /* Last level that a chip drove on SPI_MISO */
    uint64_t miso_released_ticks;   /* When the last chip let go of it (CS high) */
    uint32_t spi_err_rem;
    neu_hal_err_t spi_err_code;

    /* Hardware capture peripheral model. */
    uint32_t capture_armed_mask;
    neu_edge_event_t capture_fifo[SIM_MAX_CAPTURE_FIFO];
    uint32_t capture_head;
    uint32_t capture_tail;
    uint32_t capture_count;
    uint32_t capture_cap;
    uint32_t capture_lost_cnt[NEU_EDGE_COUNT];
    uint32_t fault_lost_capture_rem[NEU_EDGE_COUNT];

    /* HAL RUN_OK fault latch (neuronic_hal.h). */
    bool fault_is_latched;
    uint64_t fault_latched_ticks;

    /* SPI transfer tracking (for DRDY silence before/after checks). */
    bool spi_in_progress;
    uint64_t last_any_spi_end_ticks;
    bool has_last_any_spi_end;
    neu_sample_point_t last_sample_point;

    /* Two ADS1299-6 chip models. */
    sim_chip_t chips[SIM_MAX_CHIPS];

    /* Scheduled faults. */
    sim_fault_t faults[SIM_MAX_FAULTS];
    size_t fault_count;

    /* Rule checker violation log. */
    sim_violation_t violations[SIM_MAX_VIOLATIONS];
    size_t violation_count;
    size_t violation_total; /* Total even if log overflows SIM_MAX_VIOLATIONS */
} sim_board_t;

/* --------------------------------------------------------------------------
 * Public API
 * -------------------------------------------------------------------------- */

void sim_config_default(sim_config_t *cfg);
void sim_board_init(sim_board_t *sim, const sim_config_t *cfg);
void sim_board_hal(sim_board_t *sim, neu_hal_t *hal);

/* Advance simulated time to target_ticks (no-op if target_ticks <= now_ticks). */
void sim_board_advance_to(sim_board_t *sim, uint64_t target_ticks);

/* Configure known input signal formula for a chip (0..1) and channel (0..5). */
bool sim_board_set_signal(sim_board_t *sim, uint8_t chip, uint8_t ch,
                          const sim_signal_cfg_t *sig);

/* Schedule a fault at any 80 MHz tick. Returns false if fault queue is full. */
bool sim_board_schedule_fault(sim_board_t *sim, const sim_fault_t *fault);
void sim_board_clear_faults(sim_board_t *sim);

/* Rule checker inspection. */
size_t sim_board_violation_count(const sim_board_t *sim);
size_t sim_board_violation_total(const sim_board_t *sim);
const sim_violation_t *sim_board_violation_get(const sim_board_t *sim, size_t idx);
void sim_board_violation_clear(sim_board_t *sim);
const char *sim_violation_kind_name(sim_violation_kind_t kind);

/* Deterministic formula helpers so tests can compute every expected 24-bit code. */
int32_t sim_voltage_to_code(double v_diff, uint8_t gain, double vref);
uint8_t sim_gain_from_chset(uint8_t chset);
uint32_t sim_expected_status_word(const sim_board_t *sim, uint8_t chip);
int32_t sim_expected_channel_code(const sim_board_t *sim, uint8_t chip, uint8_t ch,
                                  uint64_t sample_idx, uint64_t sample_clk_cycle);

/* Decode signed 24-bit big-endian bytes to int32_t. */
int32_t sim_decode_i24_be(const uint8_t b[3]);

/* Read-only state inspection helpers for white-box tests. */
uint8_t sim_board_chip_reg(const sim_board_t *sim, uint8_t chip, uint8_t addr);
bool sim_board_chip_in_rdatac(const sim_board_t *sim, uint8_t chip);
bool sim_board_chip_converting(const sim_board_t *sim, uint8_t chip);
bool sim_board_chip_vcap1_ready(const sim_board_t *sim, uint8_t chip);
bool sim_board_master_clk_running(const sim_board_t *sim);
bool sim_board_module_ok(const sim_board_t *sim, uint8_t chip);
bool sim_board_pg_local(const sim_board_t *sim, uint8_t chip);
void sim_board_chip_latest_frame(const sim_board_t *sim, uint8_t chip,
                                 uint8_t out[SIM_FRAME_BYTES]);
sim_board_bus_t sim_board_bus_state(const sim_board_t *sim);

#ifdef __cplusplus
}
#endif
