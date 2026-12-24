/*
 * Software model of the Neuronic A0.8 (RC3.1) EEG board with one or two
 * TI ADS1299-6 ADCs, implementing neuronic_hal_t.
 *
 * Every ADS1299 rule and timing number cites TI data sheet SBAS499C
 * (July 2012, Revised January 2017) by section and page. Every board-level
 * rule cites the A0.8 contract documents (BENCH.md, HARNESS.md,
 * interface-a08.json, wiring_table.csv, SPI_TIMING.md, SPEC.md).
 */

#include "sim_board.h"

#include <math.h>
#include <stdio.h>
#include <string.h>

#ifndef M_PI
#define M_PI 3.14159265358979323846
#endif

/* --------------------------------------------------------------------------
 * Internal helpers: rule checker violation logging
 * -------------------------------------------------------------------------- */

static void record_violation(sim_board_t *sim, uint8_t chip,
                             sim_violation_kind_t kind, uint8_t addr,
                             uint8_t value, const char *reason) {
    sim->violation_total++;
    if (sim->violation_count < SIM_MAX_VIOLATIONS) {
        sim_violation_t *v = &sim->violations[sim->violation_count++];
        v->ticks = sim->now_ticks;
        v->chip = chip;
        v->kind = kind;
        v->addr = addr;
        v->value = value;
        snprintf(v->reason, sizeof(v->reason), "%s", reason ? reason : "");
    }
}

const char *sim_violation_kind_name(sim_violation_kind_t kind) {
    switch (kind) {
        case SIM_VIOL_NONE:                 return "NONE";
        case SIM_VIOL_SPI_IF_EN_LOW:        return "SPI_IF_EN_LOW";
        case SIM_VIOL_SPI_CLK_OFF:          return "SPI_CLK_OFF";
        case SIM_VIOL_PAUSE_SCLK_TO_CS_HIGH:return "PAUSE_SCLK_TO_CS_HIGH";
        case SIM_VIOL_PAUSE_CS_HIGH_SAME:   return "PAUSE_CS_HIGH_SAME";
        case SIM_VIOL_PAUSE_BETWEEN_CHIPS:  return "PAUSE_BETWEEN_CHIPS";
        case SIM_VIOL_PAUSE_AFTER_DRDY:     return "PAUSE_AFTER_DRDY";
        case SIM_VIOL_PAUSE_BEFORE_DRDY:    return "PAUSE_BEFORE_DRDY";
        case SIM_VIOL_BOTH_CS_LOW:          return "BOTH_CS_LOW";
        case SIM_VIOL_SPI_TOO_LONG:         return "SPI_TOO_LONG";
        case SIM_VIOL_REG_READONLY:         return "REG_READONLY";
        case SIM_VIOL_REG_RESERVED:         return "REG_RESERVED";
        case SIM_VIOL_REG_FORBIDDEN:        return "REG_FORBIDDEN";
        case SIM_VIOL_IF_EN_UNSAFE_PINS:    return "IF_EN_UNSAFE_PINS";
        case SIM_VIOL_IF_EN_WHILE_FAULT:    return "IF_EN_WHILE_FAULT";
        case SIM_VIOL_EARLY_RESET:          return "EARLY_RESET";
        case SIM_VIOL_RESET_PULSE_SHORT:    return "RESET_PULSE_SHORT";
        case SIM_VIOL_RESET_WAIT_SHORT:     return "RESET_WAIT_SHORT";
        case SIM_VIOL_BIAS_ON_EXPANSION:    return "BIAS_ON_EXPANSION";
        case SIM_VIOL_LEAD_OFF_ENABLED:     return "LEAD_OFF_ENABLED";
        case SIM_VIOL_CH78_ENABLED:         return "CH78_ENABLED";
        case SIM_VIOL_GPIO_OUTPUT:          return "GPIO_OUTPUT";
        case SIM_VIOL_CMD_DECODE_VIOLATION: return "CMD_DECODE_VIOLATION";
        case SIM_VIOL_SPI_BEFORE_POWERUP:   return "SPI_BEFORE_POWERUP";
        default:                            return "UNKNOWN";
    }
}

/* --------------------------------------------------------------------------
 * Internal helpers: ADS1299 data rate, settling time, and code conversion
 * -------------------------------------------------------------------------- */

/* Output data period tDR in tCLK cycles.
 * fMOD = fCLK / 2 (SBAS499C Sec. 9.3.1.3.3, p. 24).
 * DR[2:0] decimation ratios (SBAS499C Sec. 9.6.1.2 Table 13, p. 46):
 *   000: fMOD/64   -> 128  tCLK (16 kSPS)
 *   001: fMOD/128  -> 256  tCLK (8 kSPS)
 *   010: fMOD/256  -> 512  tCLK (4 kSPS)
 *   011: fMOD/512  -> 1024 tCLK (2 kSPS)
 *   100: fMOD/1024 -> 2048 tCLK (1 kSPS)
 *   101: fMOD/2048 -> 4096 tCLK (500 SPS)
 *   110: fMOD/4096 -> 8192 tCLK (250 SPS) */
static uint64_t ads_tdr_clks(uint8_t dr_bits) {
    switch (dr_bits & 0x07u) {
        case 0u: return 128u;
        case 1u: return 256u;
        case 2u: return 512u;
        case 3u: return 1024u;
        case 4u: return 2048u;
        case 5u: return 4096u;
        case 6u: return 8192u;
        default: return 8192u; /* 111 is Reserved (do not use), Table 13, p. 46 */
    }
}

/* Filter settling time tSETTLE from START rising to first DRDY falling.
 * SBAS499C Sec. 9.4.1.1 Table 7, p. 35:
 *   000: 521 tCLK, 001: 1033 tCLK, 010: 2057 tCLK, 011: 4105 tCLK,
 *   100: 8201 tCLK, 101: 16393 tCLK, 110: 32777 tCLK (= 4 * tDR + 9 tCLK).
 * At 250 SPS and fCLK = 2.048 MHz: 32777 / 2.048e6 = 16.00439 ms (BENCH C3.8). */
static uint64_t ads_tsettle_clks(uint8_t dr_bits) {
    return 4u * ads_tdr_clks(dr_bits) + 9u;
}

/* PGA gain lookup from CHnSET[6:4]; SBAS499C Sec. 9.6.1.6 Table 17, p. 50. */
uint8_t sim_gain_from_chset(uint8_t chset) {
    static const uint8_t table[8] = { 1u, 2u, 4u, 6u, 8u, 12u, 24u, 1u };
    return table[(chset >> 4) & 0x07u];
}

/* Ideal 24-bit signed two's complement output code.
 * SBAS499C Sec. 9.5.1 Equation 8 and Table 9, p. 38:
 *   1 LSB = (2 * VREF / Gain) / 2^24 = (VREF / Gain) / 2^23
 *   Clamped to [+7FFFFFh (+8388607), -800000h (-8388608)]. */
int32_t sim_voltage_to_code(double v_diff, uint8_t gain, double vref) {
    if (gain == 0u) {
        gain = 1u;
    }
    if (vref <= 0.0) {
        if (v_diff > 0.0) {
            return 8388607;
        }
        if (v_diff < 0.0) {
            return -8388608;
        }
        return 0;
    }
    double scaled = (v_diff * (double)gain / vref) * 8388608.0;
    if (scaled >= 8388607.0) {
        return 8388607;
    }
    if (scaled <= -8388608.0) {
        return -8388608;
    }
    long long rounded = llround(scaled);
    if (rounded > 8388607LL) {
        return 8388607;
    }
    if (rounded < -8388608LL) {
        return -8388608;
    }
    return (int32_t)rounded;
}

int32_t sim_decode_i24_be(const uint8_t b[3]) {
    uint32_t u = ((uint32_t)b[0] << 16) | ((uint32_t)b[1] << 8) | (uint32_t)b[2];
    if (u & 0x00800000u) {
        u |= 0xFF000000u;
    }
    return (int32_t)u;
}

static void encode_i24_be(int32_t code, uint8_t out[3]) {
    uint32_t u = (uint32_t)code;
    out[0] = (uint8_t)((u >> 16) & 0xFFu);
    out[1] = (uint8_t)((u >> 8) & 0xFFu);
    out[2] = (uint8_t)(u & 0xFFu);
}

/* Live external GPIO[4:1] pin levels (RC3.1 netlist; SPEC.md A6b):
 *   Bit 3..2 (GPIO4:3): hardware slot code straps R83/R84 (01 base, 10 expansion)
 *   Bit 1    (GPIO2):   own board PG_LOCAL (TP8) via R85 1k, pull-up R87 (high = supplies good)
 *   Bit 0    (GPIO1):   marker line (J18.12) via R76 1k from U14 + R37 36k pulldown;
 *                       U14 is enabled only while own board MODULE_OK is high; J17 unfitted so
 *                       line rests HIGH when healthy.
 * Healthy base = 0111b (0x7, GPIO reg 0x7F); healthy expansion = 1011b (0xB, GPIO reg 0xBF). */
static uint8_t chip_live_gpio_pins(const sim_board_t *sim, uint8_t chip_idx) {
    const sim_chip_t *c = &sim->chips[chip_idx];
    uint8_t slot_bits = (uint8_t)((c->slot_override_en ? c->slot_override_val : c->slot_pins) & 0x0Cu);
    uint8_t gpio2 = (sim->pg_local[chip_idx] && !c->gpio2_pg_low_fault) ? 0x02u : 0x00u;
    uint8_t gpio1 = (sim->module_ok[chip_idx] && !c->marker_low_fault) ? 0x01u : 0x00u;
    return (uint8_t)(slot_bits | gpio2 | gpio1);
}

/* Effective GPIO register read value.
 * SBAS499C Sec. 9.3.2.3, p. 27 and Sec. 9.6.1.14 Table 25, p. 58:
 *   Bits [7:4] = GPIOD[4:1] (actual external pin levels when GPIOC bit = 1 input,
 *                or written latch when GPIOC bit = 0 output).
 *   Bits [3:0] = GPIOC[4:1] (1 = input, 0 = output; reset = 0Fh). */
static uint8_t chip_effective_gpio_reg(const sim_board_t *sim, uint8_t chip_idx) {
    const sim_chip_t *c = &sim->chips[chip_idx];
    uint8_t gpioc = (uint8_t)(c->regs[SIM_REG_GPIO] & 0x0Fu);
    uint8_t gpiod_latch = (uint8_t)((c->regs[SIM_REG_GPIO] >> 4) & 0x0Fu);
    uint8_t ext = chip_live_gpio_pins(sim, chip_idx);
    uint8_t gpiod_actual = (uint8_t)((ext & gpioc) | (gpiod_latch & (uint8_t)(~gpioc & 0x0Fu)));
    return (uint8_t)((gpiod_actual << 4) | gpioc);
}

/* 24-bit status word format:
 * SBAS499C Sec. 9.4.4.2, p. 36; SPEC.md A6b:
 *   bits[23:20] = 1100 (0xC)
 *   bits[19:12] = LOFF_STATP[7:0]
 *   bits[11:4]  = LOFF_STATN[7:0]
 *   bits[3:0]   = GPIO[7:4] = GPIOD[4:1] (bit 3:2 = slot, bit 1 = PG_LOCAL, bit 0 = MARK). */
uint32_t sim_expected_status_word(const sim_board_t *sim, uint8_t chip) {
    if (chip >= SIM_MAX_CHIPS) {
        return 0u;
    }
    const sim_chip_t *c = &sim->chips[chip];
    uint8_t gpiod = (uint8_t)((chip_effective_gpio_reg(sim, chip) >> 4) & 0x0Fu);
    uint32_t status = (0xCu << 20)
                    | ((uint32_t)c->regs[SIM_REG_LOFF_STATP] << 12)
                    | ((uint32_t)c->regs[SIM_REG_LOFF_STATN] << 4)
                    | (uint32_t)gpiod;
    return status;
}

/* Compute exact expected 24-bit code for one channel at (sample_idx, sample_clk_cycle). */
int32_t sim_expected_channel_code(const sim_board_t *sim, uint8_t chip, uint8_t ch,
                                  uint64_t sample_idx, uint64_t sample_clk_cycle) {
    if (chip >= SIM_MAX_CHIPS || ch >= SIM_NUM_CHANNELS) {
        return 0;
    }
    const sim_chip_t *c = &sim->chips[chip];
    uint8_t chset = c->regs[SIM_REG_CH1SET + ch];

    /* Powered-down channel outputs 0; SBAS499C Sec. 9.4.4.2, p. 36. */
    if (chset & 0x80u) {
        return 0;
    }

    uint8_t gain = sim_gain_from_chset(chset);
    uint8_t mux = (uint8_t)(chset & 0x07u);
    double vref = c->ref_settled ? c->vref_v : 0.0;

    switch (mux) {
        case 0x00u: /* Normal electrode input; SBAS499C Table 17, p. 50 */
        case 0x06u: /* BIAS_DRP; SBAS499C Table 17, p. 50 */
        case 0x07u: /* BIAS_DRN; SBAS499C Table 17, p. 50 */
        {
            const sim_signal_cfg_t *sig = &c->signals[ch];
            if (sig->mode == SIM_SIG_RAMP_CODE) {
                int64_t val = (int64_t)sig->base_code + (int64_t)sig->step_code * (int64_t)sample_idx;
                if (val > 8388607LL) {
                    return 8388607;
                }
                if (val < -8388608LL) {
                    return -8388608;
                }
                return (int32_t)val;
            }
            double t_s = (double)sample_clk_cycle / (double)SIM_BOARD_CLK_HZ;
            double v = sig->dc_v + sig->amp_v * sin(2.0 * M_PI * sig->freq_hz * t_s + sig->phase_rad);
            return sim_voltage_to_code(v, gain, vref);
        }

        case 0x01u: /* Input shorted to (VREFP+VREFN)/2; SBAS499C Sec. 9.3.1.1.1, p. 21 */
            return 0;

        case 0x02u: /* BIAS measurement when CONFIG3.BIAS_MEAS=1; SBAS499C Sec. 9.3.1.1.6, p. 22 */
            return 0;

        case 0x03u: /* MVDD supply measurement; SBAS499C Sec. 9.3.1.1.4, p. 21; BENCH E3.
                     * Channels 1,2,5,6 (idx 0,1,4,5): 0.5 * (AVDD + AVSS) = 0.5 * AVDD (unipolar).
                     * Channels 3,4 (idx 2,3): DVDD / 4. */
        {
            double v = (ch == 2u || ch == 3u) ? (c->dvdd_v / 4.0) : (0.5 * c->avdd_v);
            return sim_voltage_to_code(v, gain, vref);
        }

        case 0x04u: /* Temperature sensor; SBAS499C Sec. 9.3.1.1.3 Eq. 3, p. 21:
                     * Temp(C) = (V_uV - 145300 uV) / (490 uV/C) + 25 C
                     * => V(V) = 0.1453 + 0.000490 * (T - 25.0). */
        {
            double v = 0.1453 + 0.000490 * (c->temp_c - 25.0);
            return sim_voltage_to_code(v, gain, vref);
        }

        case 0x05u: /* Internal test signal; SBAS499C Sec. 9.3.1.1.2, p. 21;
                     * CONFIG2 Table 14, p. 47; Sec. 7.5, p. 10:
                     *   INT_CAL (bit 4) = 1 enables internal source
                     *   CAL_AMP (bit 2): 0 => 1 * -(VREF/2400), 1 => 2 * -(VREF/2400)
                     *   CAL_FREQ[1:0]: 00 = fCLK/2^21, 01 = fCLK/2^20, 10 = reserved, 11 = DC. */
        {
            uint8_t cfg2 = c->regs[SIM_REG_CONFIG2];
            if ((cfg2 & 0x10u) == 0u) {
                return 0; /* External test signal not driven on A0.8 */
            }
            double amp = ((cfg2 & 0x04u) ? 2.0 : 1.0) * (vref / 2400.0);
            uint8_t freq = (uint8_t)(cfg2 & 0x03u);
            double v = 0.0;
            if (freq == 0x03u) {
                v = -amp; /* DC: -(1 or 2) * (VREFP - VREFN) / 2400; Table 14, p. 47 */
            } else if (freq == 0x00u) {
                /* Square wave at fCLK / 2^21: half-period = 2^20 tCLK */
                v = (((sample_clk_cycle >> 20) & 1ULL) != 0ULL) ? amp : -amp;
            } else if (freq == 0x01u) {
                /* Square wave at fCLK / 2^20: half-period = 2^19 tCLK */
                v = (((sample_clk_cycle >> 19) & 1ULL) != 0ULL) ? amp : -amp;
            } else {
                v = 0.0; /* 10 = Do not use */
            }
            return sim_voltage_to_code(v, gain, vref);
        }

        default:
            return 0;
    }
}

/* --------------------------------------------------------------------------
 * Internal helpers: exact rational clock conversion (80 MHz <-> 2.048 MHz)
 * -------------------------------------------------------------------------- */

static void advance_board_clocks(sim_board_t *sim, uint64_t dt_ticks) {
    if (!sim->master_clk_running || dt_ticks == 0u) {
        return;
    }
    uint64_t q = dt_ticks / sim->clk_den;
    uint64_t r = dt_ticks % sim->clk_den;
    uint64_t total_rem = sim->clk_rem + r * sim->clk_num;
    uint64_t d_clk = q * sim->clk_num + (total_rem / sim->clk_den);
    sim->clk_rem = total_rem % sim->clk_den;

    /* Apply any pending dropped master clock pulses (SIM_FAULT_CLK_DROP_PULSE). */
    if (sim->clk_pulse_adjust < 0) {
        uint64_t to_drop = (uint64_t)(-sim->clk_pulse_adjust);
        if (d_clk <= to_drop) {
            sim->clk_pulse_adjust += (int64_t)d_clk;
            d_clk = 0u;
        } else {
            d_clk -= to_drop;
            sim->clk_pulse_adjust = 0;
        }
    }
    sim->board_clk_cycles += d_clk;
}

static uint64_t ticks_until_board_clk(const sim_board_t *sim, uint64_t target_clk) {
    if (!sim->master_clk_running) {
        return UINT64_MAX;
    }
    if (target_clk <= sim->board_clk_cycles) {
        return 0u;
    }
    uint64_t need_clks = target_clk - sim->board_clk_cycles;
    if (sim->clk_pulse_adjust < 0) {
        need_clks += (uint64_t)(-sim->clk_pulse_adjust);
    }

    uint64_t q = need_clks / sim->clk_num;
    uint64_t r = need_clks % sim->clk_num;
    uint64_t dt_base = q * sim->clk_den;
    uint64_t rem_num = r * sim->clk_den;
    if (rem_num <= sim->clk_rem) {
        return dt_base;
    }
    uint64_t diff = rem_num - sim->clk_rem;
    uint64_t dt_extra = (diff + sim->clk_num - 1u) / sim->clk_num;
    return dt_base + dt_extra;
}

/* --------------------------------------------------------------------------
 * Internal helpers: capture FIFO, host pin view, and edge detection
 * -------------------------------------------------------------------------- */

static void capture_push_edge(sim_board_t *sim, neu_edge_t source, uint64_t ticks) {
    if ((sim->capture_armed_mask & (1u << (unsigned)source)) == 0u) {
        return;
    }
    if (sim->fault_lost_capture_rem[source] > 0u) {
        sim->fault_lost_capture_rem[source]--;
        sim->capture_lost_cnt[source]++;
        return;
    }
    if (sim->capture_count >= sim->capture_cap) {
        sim->capture_lost_cnt[source]++;
        return;
    }
    sim->capture_fifo[sim->capture_tail].source = source;
    sim->capture_fifo[sim->capture_tail].ticks = ticks;
    sim->capture_tail = (sim->capture_tail + 1u) % SIM_MAX_CAPTURE_FIFO;
    sim->capture_count++;
}

/* Host-side input levels seen by ESP32-S3 GPIO1 (RUN_OK), GPIO8 (DRDY1), GPIO2 (DRDY2).
 * wiring_table.csv and HARNESS.md Sec. 8:
 *   When IF_EN == 0, U4/U5/U7 are Hi-Z and host pull-downs (+ R124 on RUN_OK,
 *   R112 on DRDY2) hold all three inputs LOW. */
static bool compute_host_run_ok(const sim_board_t *sim) {
    if (!sim->host_out[NEU_PIN_IF_EN]) {
        return false;
    }
    if (sim->run_ok_wire_open || sim->run_ok_bounce_low) {
        return false;
    }
    return sim->board_run_ok;
}

static bool compute_host_drdy(const sim_board_t *sim, uint8_t chip) {
    if (!sim->host_out[NEU_PIN_IF_EN]) {
        return false;
    }
    if (chip >= SIM_MAX_CHIPS) {
        return false;
    }
    const sim_chip_t *c = &sim->chips[chip];
    if (!c->present || c->missing_fault) {
        /* Expansion absent: R112 10k pulls DRDY2 buffer input low; wiring_table.csv */
        return false;
    }
    if (!sim->module_ok[chip] || !c->powered_up) {
        return false;
    }
    return c->drdy_level;
}

/* Forward declaration for bus update invoked when RUN_OK ISR forces IF_EN low. */
static void update_board_bus(sim_board_t *sim);

static void sync_host_edges(sim_board_t *sim, bool intentional_if_en_drop) {
    /* 1. Check RUN_OK falling edge while IF_EN is high.
     *    interface-a08.json host_rules; BENCH C6, F1, F2, F5; SPEC F1; neuronic_hal.h. */
    bool cur_run_ok = compute_host_run_ok(sim);
    if (sim->prev_host_run_ok && !cur_run_ok) {
        if (!intentional_if_en_drop && sim->host_out[NEU_PIN_IF_EN]) {
            sim->fault_is_latched = true;
            sim->fault_latched_ticks = sim->now_ticks;
            capture_push_edge(sim, NEU_EDGE_RUN_OK_FALL, sim->now_ticks);

            /* HAL RUN_OK interrupt immediately forces START and IF_EN low (neuronic_hal.h). */
            sim->host_out[NEU_PIN_START] = false;
            sim->host_out[NEU_PIN_IF_EN] = false;
            update_board_bus(sim);
            sim->prev_host_run_ok = false;
            sim->prev_host_drdy[0] = false;
            sim->prev_host_drdy[1] = false;
            return;
        }
    }
    sim->prev_host_run_ok = cur_run_ok;

    /* 2. Check DRDY1 and DRDY2 falling edges. */
    for (uint8_t i = 0u; i < SIM_MAX_CHIPS; i++) {
        bool cur_drdy = compute_host_drdy(sim, i);
        if (sim->prev_host_drdy[i] && !cur_drdy) {
            if (!intentional_if_en_drop && sim->host_out[NEU_PIN_IF_EN]) {
                neu_edge_t edge = (i == 0u) ? NEU_EDGE_DRDY1_FALL : NEU_EDGE_DRDY2_FALL;
                capture_push_edge(sim, edge, sim->now_ticks);

                /* Check 3 us silence before DRDY / no SPI overlapping DRDY (BENCH E6, SPEC A5). */
                if (sim->spi_in_progress) {
                    record_violation(sim, i, SIM_VIOL_PAUSE_BEFORE_DRDY, 0u, 0u,
                                     "SPI transfer overlapped DRDY falling edge (< 3 us silence)");
                } else if (sim->has_last_any_spi_end &&
                           (sim->now_ticks - sim->last_any_spi_end_ticks) <
                               (uint64_t)SIM_CONTRACT_DRDY_SILENCE_US * NEU_TICKS_PER_US) {
                    record_violation(sim, i, SIM_VIOL_PAUSE_BEFORE_DRDY, 0u, 0u,
                                     "SPI ended < 3 us before DRDY falling edge (BENCH E6)");
                }

                sim->chips[i].last_drdy_ticks = sim->now_ticks;
                sim->chips[i].has_last_drdy = true;
            }
        }
        sim->prev_host_drdy[i] = cur_drdy;
    }
}

/* --------------------------------------------------------------------------
 * Internal helpers: ADS1299-6 chip register reset, conversion & commands
 * -------------------------------------------------------------------------- */

static void chip_reset_registers(sim_chip_t *c) {
    /* Reset values from SBAS499C Sec. 9.6 Table 11, p. 44 and Tables 12-28, pp. 45-60. */
    memset(c->regs, 0, sizeof(c->regs));
    c->regs[SIM_REG_ID]      = (uint8_t)(((c->rev_id & 0x07u) << 5) | SIM_ADS1299_6_ID_VALUE);
    c->regs[SIM_REG_CONFIG1] = 0x96u; /* DAISY_EN=0, CLK_EN=0, DR=110 (250 SPS); Table 13, p. 46 */
    c->regs[SIM_REG_CONFIG2] = 0xC0u; /* INT_CAL=0, CAL_AMP=0, CAL_FREQ=00; Table 14, p. 47 */
    c->regs[SIM_REG_CONFIG3] = 0x60u; /* PD_REFBUF=0, reserved bits 6:5=11, BIAS off; Table 15, p. 48 */
    c->regs[SIM_REG_LOFF]    = 0x00u; /* Table 16, p. 49 */
    for (uint8_t ch = 0u; ch < SIM_NUM_CHANNELS; ch++) {
        /* Table 11 p. 44 & Table 17 p. 50: reset = 61h (PD=0, GAIN=24, SRB2=0, MUX=shorted). */
        c->regs[SIM_REG_CH1SET + ch] = 0x61u;
    }
    /* CH7SET (0x0B) and CH8SET (0x0C): Table 11 footnote 2, p. 44:
     * "Register or bit only available in the ADS1299. Register bits set to 0h or 00h
     * in the ADS1299-4 and ADS1299-6." */
    c->regs[SIM_REG_CH7SET]  = 0x00u;
    c->regs[SIM_REG_CH8SET]  = 0x00u;
    c->regs[SIM_REG_GPIO]    = 0x0Fu; /* GPIOC[4:1]=1111 (all inputs); Table 25, p. 58 */
    /* MISC1, MISC2, CONFIG4, BIAS_*, LOFF_* all reset to 0x00. */

    /* Default mode after reset is RDATAC; SBAS499C Sec. 9.5.3.7, p. 41. */
    c->rdatac_mode = true;
    c->in_standby = false;
    c->wakeup_busy = false;
    c->ref_enabled = false;
    c->ref_settled = false;
    c->converting = false;
    c->stop_pending = false;
    c->extra_conv_pending = false;
    c->drdy_level = true;
    c->drdy_pulse_high = false;
    c->shift_loaded = false;
    c->rdata_active = false;
    c->shift_byte_idx = 0u;
    c->spi_state = SIM_SPI_IDLE;
    c->spi_frame_bytes_read = 0u;
    memset(c->latest_frame, 0, sizeof(c->latest_frame));
    memset(c->shift_reg, 0, sizeof(c->shift_reg));
}

static void chip_build_frame(const sim_board_t *sim, uint8_t chip_idx,
                             uint64_t sample_idx, uint64_t sample_clk,
                             uint8_t out[SIM_FRAME_BYTES]) {
    uint32_t status = sim_expected_status_word(sim, chip_idx);
    out[0] = (uint8_t)((status >> 16) & 0xFFu);
    out[1] = (uint8_t)((status >> 8) & 0xFFu);
    out[2] = (uint8_t)(status & 0xFFu);
    for (uint8_t ch = 0u; ch < SIM_NUM_CHANNELS; ch++) {
        int32_t code = sim_expected_channel_code(sim, chip_idx, ch, sample_idx, sample_clk);
        encode_i24_be(code, &out[SIM_STATUS_BYTES + ch * 3u]);
    }
}

static void chip_start_conversions(sim_board_t *sim, sim_chip_t *c) {
    if (!c->present || c->missing_fault || !c->powered_up || c->in_reset_pin ||
        c->in_reset_init || c->in_standby) {
        return;
    }
    uint8_t dr = (uint8_t)(c->regs[SIM_REG_CONFIG1] & 0x07u);
    uint64_t tsettle = ads_tsettle_clks(dr);

    /* START pulls DRDY high; first DRDY falling edge after tSETTLE.
     * SBAS499C Sec. 9.4.1.1 Fig. 40, p. 34; Table 7, p. 35; Sec. 9.4.5, p. 36. */
    c->drdy_level = true;
    c->drdy_pulse_high = false;
    c->converting = true;
    c->stop_pending = false;
    c->extra_conv_pending = false;
    c->sample_count = 0u;
    c->conv_start_clks = sim->board_clk_cycles;
    c->next_drdy_clks = sim->board_clk_cycles + tsettle;
    c->next_update_clks = c->next_drdy_clks - SIM_TCLK_UPDATE;
}

static void chip_stop_conversions(sim_board_t *sim, sim_chip_t *c) {
    if (!c->converting) {
        return;
    }
    /* Current conversion completes; if STOP arrives within tSDSU (16 tCLK) of DRDY,
     * one extra conversion also completes. SBAS499C Sec. 9.4.5 Fig. 43 & Table 8, p. 37. */
    c->stop_pending = true;
    if (c->next_drdy_clks > sim->board_clk_cycles &&
        (c->next_drdy_clks - sim->board_clk_cycles) < SIM_TCLK_SDSU) {
        c->extra_conv_pending = true;
    }
}

/* Complete one ADC conversion when board_clk_cycles reaches next_drdy_clks. */
static void chip_on_conversion_complete(sim_board_t *sim, uint8_t chip_idx) {
    sim_chip_t *c = &sim->chips[chip_idx];
    uint64_t conv_clk = c->next_drdy_clks;

    /* Compute new 21-byte frame unless stale-data fault is active. */
    bool hold_stale = false;
    if (c->stale_data_en && c->sample_count > 0u) {
        hold_stale = true;
        if (c->stale_data_rem > 0u) {
            c->stale_data_rem--;
            if (c->stale_data_rem == 0u) {
                c->stale_data_en = false;
            }
        }
    }
    if (!hold_stale) {
        chip_build_frame(sim, chip_idx, c->sample_count, conv_clk, c->latest_frame);
    }

    /* In RDATAC mode, conversion completion parallel-loads the output shift register.
     * If host is mid-read (not RDATA), this overwrites shift_reg from byte 0
     * ("data changing while it is read"; SBAS499C Sec. 9.5.3.7 Fig. 46, p. 41).
     * In RDATA mode, an active RDATA read is NOT corrupted (Sec. 9.4.4.1, p. 35;
     * Sec. 9.5.3.9, p. 42). */
    if (c->rdatac_mode && !c->rdata_active) {
        memcpy(c->shift_reg, c->latest_frame, SIM_FRAME_BYTES);
        c->shift_loaded = true;
        c->shift_byte_idx = 0u;
        if (sim->spi_in_progress) {
            c->shift_reloaded_mid_byte = true;
        }
    }

    c->sample_count++;

    /* Schedule next conversion or halt (single-shot / stop_pending). */
    bool single_shot = (c->regs[SIM_REG_CONFIG4] & 0x08u) != 0u;
    if (single_shot) {
        c->converting = false;
    } else if (c->stop_pending) {
        if (c->extra_conv_pending) {
            c->extra_conv_pending = false;
            uint64_t tdr = ads_tdr_clks((uint8_t)(c->regs[SIM_REG_CONFIG1] & 0x07u));
            c->next_drdy_clks = conv_clk + tdr;
            c->next_update_clks = c->next_drdy_clks - SIM_TCLK_UPDATE;
        } else {
            c->converting = false;
            c->stop_pending = false;
        }
    } else {
        uint64_t tdr = ads_tdr_clks((uint8_t)(c->regs[SIM_REG_CONFIG1] & 0x07u));
        c->next_drdy_clks = conv_clk + tdr;
        c->next_update_clks = c->next_drdy_clks - SIM_TCLK_UPDATE;
    }

    /* Handle DRDY missing / late / skewed / doubled faults. */
    if (c->drdy_missing_rem > 0u) {
        c->drdy_missing_rem--;
        return; /* Suppress this DRDY edge */
    }

    uint64_t extra_delay = 0u;
    if (c->drdy_late_rem > 0u) {
        extra_delay += c->drdy_late_ticks;
        c->drdy_late_rem--;
    }
    if (c->drdy_skew_ticks > 0) {
        extra_delay += (uint64_t)c->drdy_skew_ticks;
        if (c->drdy_skew_rem > 0u) {
            c->drdy_skew_rem--;
            if (c->drdy_skew_rem == 0u) {
                c->drdy_skew_ticks = 0;
            }
        }
    }

    if (extra_delay > 0u) {
        c->drdy_delayed_pending = true;
        c->drdy_delayed_at_ticks = sim->now_ticks + extra_delay;
        /* Keep drdy_level high until delayed edge arrives. */
        c->drdy_level = true;
        sync_host_edges(sim, false);
        return;
    }

    /* Emit DRDY falling edge now! */
    c->drdy_pulse_high = false;
    c->drdy_level = false;
    sync_host_edges(sim, false);

    /* If DRDY doubled fault is armed, schedule the second falling edge. */
    if (c->drdy_double_armed) {
        c->drdy_double_armed = false;
        c->drdy_double_pending = true;
        c->drdy_double_at_ticks = sim->now_ticks + c->drdy_double_delay_ticks;
    }
}

/* --------------------------------------------------------------------------
 * Internal helpers: register write validation (Rule Checker) & execution
 * -------------------------------------------------------------------------- */

static void check_register_write_rules(sim_board_t *sim, uint8_t chip_idx,
                                       uint8_t addr, uint8_t val) {
    const bool is_exp = (chip_idx == 1u);

    if (addr >= SIM_NUM_REGS) {
        record_violation(sim, chip_idx, SIM_VIOL_SPI_TOO_LONG, addr, val,
                         "WREG address past 0x17");
        return;
    }

    switch (addr) {
        case SIM_REG_ID:
        case SIM_REG_LOFF_STATP:
        case SIM_REG_LOFF_STATN:
            /* SBAS499C Tables 12, 23, 24 (pp. 45, 56, 57): Read-only registers. */
            record_violation(sim, chip_idx, SIM_VIOL_REG_READONLY, addr, val,
                             "WREG attempted on read-only register");
            break;

        case SIM_REG_CONFIG1:
            /* SBAS499C Table 13, p. 46: bit 7=1, bits 4:3=10, DR != 111.
             * A0.8 contract (BENCH C3.6, interface-a08.json, SPEC S4): CONFIG1 must be 0x96. */
            if ((val & 0x98u) != 0x90u || (val & 0x07u) == 0x07u) {
                record_violation(sim, chip_idx, SIM_VIOL_REG_RESERVED, addr, val,
                                 "CONFIG1 reserved bit or DR=111 (SBAS499C Table 13, p. 46)");
            } else if (val != 0x96u) {
                record_violation(sim, chip_idx, SIM_VIOL_REG_FORBIDDEN, addr, val,
                                 "CONFIG1 != 0x96 (only 250 SPS, DAISY_EN=0, CLK_EN=0 allowed; SPEC S4)");
            }
            break;

        case SIM_REG_CONFIG2:
            /* SBAS499C Table 14, p. 47: bits 7:5=110, bit 3=0, CAL_FREQ != 10. */
            if ((val & 0xE8u) != 0xC0u || (val & 0x03u) == 0x02u) {
                record_violation(sim, chip_idx, SIM_VIOL_REG_RESERVED, addr, val,
                                 "CONFIG2 reserved bit or CAL_FREQ=10 (SBAS499C Table 14, p. 47)");
            }
            break;

        case SIM_REG_CONFIG3:
            /* SBAS499C Table 15, p. 48: bits 6:5=11; bit 0 is RO.
             * SPEC S4: lead-off (BIAS_LOFF_SENS bit 1) never enabled.
             * BENCH G / SPEC B1 / interface-a08.json: BIAS (PD_BIAS bit 2, BIAS_MEAS bit 4)
             * forbidden on expansion. */
            if ((val & 0x60u) != 0x60u) {
                record_violation(sim, chip_idx, SIM_VIOL_REG_RESERVED, addr, val,
                                 "CONFIG3 reserved bits 6:5 != 11 (SBAS499C Table 15, p. 48)");
            }
            if ((val & 0x02u) != 0u) {
                record_violation(sim, chip_idx, SIM_VIOL_LEAD_OFF_ENABLED, addr, val,
                                 "CONFIG3.BIAS_LOFF_SENS enabled (lead-off forbidden; SPEC S4)");
            }
            if (is_exp && (val & 0x14u) != 0u) {
                record_violation(sim, chip_idx, SIM_VIOL_BIAS_ON_EXPANSION, addr, val,
                                 "BIAS enabled in CONFIG3 on expansion board (BENCH G, SPEC B1)");
            }
            break;

        case SIM_REG_LOFF:
            /* SBAS499C Table 16, p. 49: bit 4=0. SPEC S4: lead-off never enabled. */
            if ((val & 0x10u) != 0u) {
                record_violation(sim, chip_idx, SIM_VIOL_REG_RESERVED, addr, val,
                                 "LOFF reserved bit 4 != 0 (SBAS499C Table 16, p. 49)");
            } else if (val != 0x00u) {
                record_violation(sim, chip_idx, SIM_VIOL_LEAD_OFF_ENABLED, addr, val,
                                 "LOFF register non-zero (lead-off forbidden; SPEC S4)");
            }
            break;

        case SIM_REG_CH1SET:
        case SIM_REG_CH2SET:
        case SIM_REG_CH3SET:
        case SIM_REG_CH4SET:
        case SIM_REG_CH5SET:
        case SIM_REG_CH6SET:
            /* SBAS499C Table 17, p. 50: GAIN=111 is Do not use. */
            if ((val & 0x70u) == 0x70u) {
                record_violation(sim, chip_idx, SIM_VIOL_REG_RESERVED, addr, val,
                                 "CHnSET GAIN=111 (do not use; SBAS499C Table 17, p. 50)");
            }
            if (is_exp && ((val & 0x07u) == 0x06u || (val & 0x07u) == 0x07u)) {
                record_violation(sim, chip_idx, SIM_VIOL_BIAS_ON_EXPANSION, addr, val,
                                 "CHnSET BIAS_DRP/BIAS_DRN on expansion (BENCH G, SPEC B1)");
            }
            break;

        case SIM_REG_CH7SET:
        case SIM_REG_CH8SET:
            /* ADS1299-6 has 6 channels; IN7/IN8 tied to AVDD (interface-a08.json, SPEC S4).
             * Bit 7 PDn=0 means channel enabled -> violation! */
            if ((val & 0x80u) == 0u) {
                record_violation(sim, chip_idx, SIM_VIOL_CH78_ENABLED, addr, val,
                                 "Channel 7 or 8 enabled (PD=0) on ADS1299-6 (SPEC S4)");
            }
            if ((val & 0x70u) == 0x70u) {
                record_violation(sim, chip_idx, SIM_VIOL_REG_RESERVED, addr, val,
                                 "CH7SET/CH8SET GAIN=111 (SBAS499C Table 17, p. 50)");
            }
            break;

        case SIM_REG_BIAS_SENSP:
        case SIM_REG_BIAS_SENSN:
            /* SBAS499C Sec. 9.6.1.7-9.6.1.8, pp. 51-52: bits 7:6 unavailable on ADS1299-6. */
            if ((val & 0xC0u) != 0u) {
                record_violation(sim, chip_idx, SIM_VIOL_CH78_ENABLED, addr, val,
                                 "BIAS_SENSP/N enabled for channel 7 or 8 on ADS1299-6");
            }
            if (is_exp && val != 0x00u) {
                record_violation(sim, chip_idx, SIM_VIOL_BIAS_ON_EXPANSION, addr, val,
                                 "BIAS_SENSP/N non-zero on expansion board (BENCH G, SPEC B1)");
            }
            break;

        case SIM_REG_LOFF_SENSP:
        case SIM_REG_LOFF_SENSN:
        case SIM_REG_LOFF_FLIP:
            if ((val & 0xC0u) != 0u) {
                record_violation(sim, chip_idx, SIM_VIOL_CH78_ENABLED, addr, val,
                                 "LOFF_SENSP/N/FLIP set for unavailable channel 7 or 8");
            }
            if (val != 0x00u) {
                record_violation(sim, chip_idx, SIM_VIOL_LEAD_OFF_ENABLED, addr, val,
                                 "Lead-off register non-zero (lead-off forbidden; SPEC S4)");
            }
            break;

        case SIM_REG_GPIO:
            /* RC3.1 netlist; SPEC.md A6b: GPIO4:3 = slot straps, GPIO2 = PG_LOCAL (R85),
             * GPIO1 = MARK buffer U14 (R76). Turning any of GPIO1..4 into an output
             * (GPIOC bit = 0) fights the external drivers/straps and is forbidden. */
            if ((val & 0x0Fu) != 0x0Fu) {
                record_violation(sim, chip_idx, SIM_VIOL_GPIO_OUTPUT, addr, val,
                                 "GPIO write sets pin(s) as output; fights PG_LOCAL/MARK/slot straps (SPEC A6b)");
            }
            break;

        case SIM_REG_MISC1:
            /* SBAS499C Table 26, p. 59: only bit 5 (SRB1) is R/W; all other bits must be 0. */
            if ((val & (uint8_t)(~0x20u)) != 0u) {
                record_violation(sim, chip_idx, SIM_VIOL_REG_RESERVED, addr, val,
                                 "MISC1 reserved bits non-zero (SBAS499C Table 26, p. 59)");
            }
            break;

        case SIM_REG_MISC2:
            /* SBAS499C Table 27, p. 59: all bits reserved, always write 0h. */
            if (val != 0x00u) {
                record_violation(sim, chip_idx, SIM_VIOL_REG_RESERVED, addr, val,
                                 "MISC2 reserved bits non-zero (SBAS499C Table 27, p. 59)");
            }
            break;

        case SIM_REG_CONFIG4:
            /* SBAS499C Table 28, p. 60: bits 7:4, 2, 0 reserved (0); bit 1 = PD_LOFF_COMP. */
            if ((val & 0xF5u) != 0u) {
                record_violation(sim, chip_idx, SIM_VIOL_REG_RESERVED, addr, val,
                                 "CONFIG4 reserved bits non-zero (SBAS499C Table 28, p. 60)");
            }
            if ((val & 0x02u) != 0u) {
                record_violation(sim, chip_idx, SIM_VIOL_LEAD_OFF_ENABLED, addr, val,
                                 "CONFIG4.PD_LOFF_COMP enabled (lead-off forbidden; SPEC S4)");
            }
            break;

        default:
            break;
    }
}

static void chip_write_register(sim_board_t *sim, uint8_t chip_idx,
                                uint8_t addr, uint8_t val) {
    sim_chip_t *c = &sim->chips[chip_idx];
    check_register_write_rules(sim, chip_idx, addr, val);

    if (addr >= SIM_NUM_REGS) {
        return;
    }

    /* Read-only registers ignore writes in silicon; SBAS499C Tables 12, 23, 24. */
    if (addr == SIM_REG_ID || addr == SIM_REG_LOFF_STATP || addr == SIM_REG_LOFF_STATN) {
        return;
    }

    if (addr == SIM_REG_CONFIG1) {
        uint8_t prev = c->regs[SIM_REG_CONFIG1];
        c->regs[SIM_REG_CONFIG1] = val;
        /* Changing CONFIG1 automatically resets digital filter; SBAS499C Sec. 9.4.2, p. 35. */
        if (val != prev && c->converting) {
            chip_start_conversions(sim, c);
        }
        return;
    }

    if (addr == SIM_REG_CONFIG3) {
        /* Bit 0 (BIAS_STAT) is read-only; Table 15, p. 48. */
        uint8_t ro_bit = (uint8_t)(c->regs[SIM_REG_CONFIG3] & 0x01u);
        c->regs[SIM_REG_CONFIG3] = (uint8_t)((val & 0xFEu) | ro_bit);
        bool want_ref = (val & 0x80u) != 0u;
        if (want_ref && !c->ref_enabled) {
            c->ref_enabled = true;
            c->ref_enable_ticks = sim->now_ticks;
            c->ref_settled = (sim->cfg.ref_settle_us == 0u);
        } else if (!want_ref) {
            c->ref_enabled = false;
            c->ref_settled = false;
        }
        return;
    }

    if (addr == SIM_REG_GPIO) {
        /* SBAS499C Sec. 9.3.2.3, p. 27; Table 25, p. 58:
         * GPIOC[4:1] (bits 3:0) selects input(1) or output(0).
         * Writing GPIOD[4:1] (bits 7:4) only takes effect for pins configured as outputs. */
        uint8_t new_gpioc = (uint8_t)(val & 0x0Fu);
        uint8_t old_gpiod = (uint8_t)((c->regs[SIM_REG_GPIO] >> 4) & 0x0Fu);
        uint8_t new_gpiod = (uint8_t)((val >> 4) & 0x0Fu);
        uint8_t out_mask = (uint8_t)(~new_gpioc & 0x0Fu);
        uint8_t merged_gpiod = (uint8_t)((old_gpiod & new_gpioc) | (new_gpiod & out_mask));
        c->regs[SIM_REG_GPIO] = (uint8_t)((merged_gpiod << 4) | new_gpioc);
        return;
    }

    c->regs[addr] = val;
}

static uint8_t chip_read_register(const sim_board_t *sim, uint8_t chip_idx, uint8_t addr) {
    const sim_chip_t *c = &sim->chips[chip_idx];
    if (addr >= SIM_NUM_REGS) {
        return 0x00u;
    }
    if (addr == SIM_REG_ID && c->id_override_en) {
        return c->id_override_val;
    }
    if (addr == SIM_REG_GPIO) {
        return chip_effective_gpio_reg(sim, chip_idx);
    }
    return c->regs[addr];
}

static bool chip_drives_miso(const sim_board_t *sim, uint8_t chip_idx) {
    const sim_chip_t *c = &sim->chips[chip_idx];
    return c->present && !c->missing_fault && c->powered_up && !c->in_reset_pin && sim->module_ok[chip_idx];
}

/* What the host reads while nobody drives SPI_MISO: the last level, until it has decayed. */
static uint8_t undriven_miso(const sim_board_t *sim) {
    uint8_t byte = sim->cfg.idle_miso_byte;
    for (unsigned bit = 0u; bit < 8u && sim->miso_high; bit++) {
        const uint64_t age = sim->now_ticks + (bit + 1u) * SIM_TICKS_PER_SPI_BIT - sim->miso_released_ticks;
        if (sim->cfg.miso_decay_us == UINT32_MAX || age < (uint64_t)sim->cfg.miso_decay_us * NEU_TICKS_PER_US) {
            byte |= (uint8_t)(0x80u >> bit);
        }
    }
    return byte;
}

/* Process one SPI byte on chip_idx.
 * Called at the start of the byte; returns DOUT byte for this byte, and
 * applies DIN command/data after the 8th SCLK falling edge (with 1st SCLK
 * falling edge clearing DRDY handled by spi_transfer). */
static uint8_t chip_spi_prepare_dout(sim_board_t *sim, uint8_t chip_idx) {
    sim_chip_t *c = &sim->chips[chip_idx];
    if (!chip_drives_miso(sim, chip_idx)) {
        return undriven_miso(sim);
    }

    if (c->spi_state == SIM_SPI_RREG_DATA) {
        return chip_read_register(sim, chip_idx, c->spi_reg_addr);
    }

    if (c->spi_state == SIM_SPI_RDATA_STREAM || c->rdatac_mode) {
        if (!c->shift_loaded) {
            return 0x00u;
        }
        if (c->shift_byte_idx < SIM_FRAME_BYTES) {
            return c->shift_reg[c->shift_byte_idx];
        }
        /* Beyond 21 bytes:
         * SBAS499C Sec. 9.4.4.2, p. 36 & Table 13, p. 46:
         *   DAISY_EN == 1 -> multiple readback repeats frame from byte 0.
         *   DAISY_EN == 0 -> daisy-chain mode shifts in DAISY_IN (tied to DGND = 0 on A0.8). */
        if ((c->regs[SIM_REG_CONFIG1] & 0x40u) != 0u) {
            return c->shift_reg[c->shift_byte_idx % SIM_FRAME_BYTES];
        }
        return 0x00u;
    }

    return 0x00u;
}

static void chip_spi_finish_byte(sim_board_t *sim, uint8_t chip_idx, uint8_t din) {
    sim_chip_t *c = &sim->chips[chip_idx];
    if (!c->present || c->missing_fault || !c->powered_up ||
        c->in_reset_pin || !sim->module_ok[chip_idx] || !sim->master_clk_running) {
        return;
    }

    /* During 18 tCLK post-reset init window, commands are ignored; SBAS499C Sec. 9.5.3.4, p. 41. */
    if (c->in_reset_init) {
        return;
    }

    /* Advance shift register byte index if streaming frame data. */
    if (c->spi_state == SIM_SPI_RDATA_STREAM) {
        c->shift_byte_idx++;
        c->spi_frame_bytes_read++;
        if (c->spi_frame_bytes_read > SIM_FRAME_BYTES) {
            record_violation(sim, chip_idx, SIM_VIOL_SPI_TOO_LONG, 0u, din,
                             "RDATA read exceeded 21 bytes for ADS1299-6");
        }
        /* Stay in RDATA_STREAM until CS rises (or all 21 bytes read, after which
         * further non-zero commands could be parsed if host sends them). */
        if (c->spi_frame_bytes_read == SIM_FRAME_BYTES) {
            c->rdata_active = false;
            c->spi_state = SIM_SPI_IDLE;
        }
        return;
    }

    if (c->spi_state == SIM_SPI_RREG_COUNT) {
        uint8_t count = (uint8_t)((din & 0x1Fu) + 1u);
        if ((uint32_t)c->spi_reg_addr + (uint32_t)count > SIM_NUM_REGS) {
            record_violation(sim, chip_idx, SIM_VIOL_SPI_TOO_LONG,
                             c->spi_reg_addr, din, "RREG range exceeds register 0x17");
        }
        c->spi_reg_rem = count;
        c->spi_state = SIM_SPI_RREG_DATA;
        c->last_cmd_clks = sim->board_clk_cycles;
        c->has_last_cmd = true;
        return;
    }

    if (c->spi_state == SIM_SPI_RREG_DATA) {
        c->spi_reg_addr++;
        if (c->spi_reg_rem > 0u) {
            c->spi_reg_rem--;
        }
        if (c->spi_reg_rem == 0u) {
            c->spi_state = SIM_SPI_IDLE;
        }
        return;
    }

    if (c->spi_state == SIM_SPI_WREG_COUNT) {
        uint8_t count = (uint8_t)((din & 0x1Fu) + 1u);
        if ((uint32_t)c->spi_reg_addr + (uint32_t)count > SIM_NUM_REGS) {
            record_violation(sim, chip_idx, SIM_VIOL_SPI_TOO_LONG,
                             c->spi_reg_addr, din, "WREG range exceeds register 0x17");
        }
        c->spi_reg_rem = count;
        c->spi_state = SIM_SPI_WREG_DATA;
        c->last_cmd_clks = sim->board_clk_cycles;
        c->has_last_cmd = true;
        return;
    }

    if (c->spi_state == SIM_SPI_WREG_DATA) {
        chip_write_register(sim, chip_idx, c->spi_reg_addr, din);
        c->spi_reg_addr++;
        if (c->spi_reg_rem > 0u) {
            c->spi_reg_rem--;
        }
        if (c->spi_reg_rem == 0u) {
            c->spi_state = SIM_SPI_IDLE;
        }
        c->last_cmd_clks = sim->board_clk_cycles;
        c->has_last_cmd = true;
        return;
    }

    /* SIM_SPI_IDLE: in RDATAC mode, NOP (0x00) shifts out frame data. */
    if (c->rdatac_mode && din == 0x00u) {
        if (c->shift_reloaded_mid_byte) {
            c->shift_reloaded_mid_byte = false;
        } else {
            c->shift_byte_idx++;
        }
        c->spi_frame_bytes_read++;
        if (c->spi_frame_bytes_read > SIM_FRAME_BYTES) {
            record_violation(sim, chip_idx, SIM_VIOL_SPI_TOO_LONG, 0u, din,
                             "RDATAC read exceeded 21 bytes for ADS1299-6");
        }
        return;
    }

    if (din == 0x00u) {
        return; /* NOP when idle in SDATAC */
    }

    /* Check tSDECODE (4 tCLK) from previous command; SBAS499C Sec. 9.5.3.1, p. 40.
     * At 1 MHz a byte takes 16 tCLK, so this cannot fire for the core. It is no evidence for it. */
    if (c->has_last_cmd && (sim->board_clk_cycles - c->last_cmd_clks) < SIM_TCLK_SDECODE) {
        record_violation(sim, chip_idx, SIM_VIOL_CMD_DECODE_VIOLATION, 0u, din,
                         "Command sent within 4 tCLK tSDECODE of previous command");
        return;
    }

    /* Standby mode: only WAKEUP allowed; SBAS499C Sec. 9.5.3.3, p. 40. */
    if (c->in_standby) {
        if (din == SIM_CMD_WAKEUP) {
            c->in_standby = false;
            c->wakeup_busy = true;
            c->wakeup_done_clks = sim->board_clk_cycles + SIM_TCLK_WAKEUP_STANDBY;
            c->last_cmd_clks = sim->board_clk_cycles;
            c->has_last_cmd = true;
        } else {
            record_violation(sim, chip_idx, SIM_VIOL_CMD_DECODE_VIOLATION, 0u, din,
                             "Command other than WAKEUP sent during STANDBY (SBAS499C p. 40)");
        }
        return;
    }

    if (c->wakeup_busy) {
        /* Waiting 31.25 us after WAKEUP; SBAS499C Sec. 7.5, p. 10. */
        record_violation(sim, chip_idx, SIM_VIOL_CMD_DECODE_VIOLATION, 0u, din,
                         "Command sent before WAKEUP 31.25 us settle time elapsed");
    }

    /* Decode ADS1299 SPI commands; SBAS499C Sec. 9.5.3 Table 10, p. 40. */
    if (din == SIM_CMD_WAKEUP) {
        c->last_cmd_clks = sim->board_clk_cycles;
        c->has_last_cmd = true;
    } else if (din == SIM_CMD_STANDBY) {
        c->in_standby = true;
        c->converting = false;
        c->drdy_level = true;
        c->last_cmd_clks = sim->board_clk_cycles;
        c->has_last_cmd = true;
    } else if (din == SIM_CMD_RESET) {
        /* SBAS499C Sec. 9.4.2, p. 35; Sec. 9.5.3.4, p. 41; BENCH C3.3. */
        if (!(c->vcap1_ready && c->tpor_ready)) {
            record_violation(sim, chip_idx, SIM_VIOL_EARLY_RESET, 0u, din,
                             "RESET command sent before VCAP1 >= 1.1 V and tPOR elapsed");
            c->reset_valid = false;
        } else {
            chip_reset_registers(c);
            c->in_reset_init = true;
            c->reset_release_ticks = sim->now_ticks;
            c->reset_release_clks = sim->board_clk_cycles;
            c->reset_valid = true;
        }
        c->last_cmd_clks = sim->board_clk_cycles;
        c->has_last_cmd = true;
    } else if (din == SIM_CMD_START) {
        /* SBAS499C Sec. 9.5.3.5, p. 41: if conversions already in progress, no effect. */
        if (!c->converting) {
            chip_start_conversions(sim, c);
        }
        c->last_cmd_clks = sim->board_clk_cycles;
        c->has_last_cmd = true;
    } else if (din == SIM_CMD_STOP) {
        chip_stop_conversions(sim, c);
        c->last_cmd_clks = sim->board_clk_cycles;
        c->has_last_cmd = true;
    } else if (din == SIM_CMD_RDATAC) {
        c->rdatac_mode = true;
        c->rdata_active = false;
        c->shift_byte_idx = 0u;
        c->spi_frame_bytes_read = 0u;
        c->last_cmd_clks = sim->board_clk_cycles;
        c->has_last_cmd = true;
    } else if (din == SIM_CMD_SDATAC) {
        c->rdatac_mode = false;
        c->shift_byte_idx = 0u;
        c->spi_frame_bytes_read = 0u;
        c->last_cmd_clks = sim->board_clk_cycles;
        c->has_last_cmd = true;
    } else if (din == SIM_CMD_RDATA) {
        /* SBAS499C Sec. 9.5.3.9, p. 42: loads latest conversion into output shift reg. */
        if (!c->rdatac_mode) {
            memcpy(c->shift_reg, c->latest_frame, SIM_FRAME_BYTES);
            c->shift_loaded = true;
            c->shift_byte_idx = 0u;
            c->spi_frame_bytes_read = 0u;
            c->rdata_active = true;
            c->spi_state = SIM_SPI_RDATA_STREAM;
        }
        c->last_cmd_clks = sim->board_clk_cycles;
        c->has_last_cmd = true;
    } else if ((din & 0xE0u) == SIM_CMD_RREG) {
        /* SBAS499C Table 10 fn 1, p. 40 & Sec. 9.5.3.10, p. 43: ignored in RDATAC! */
        if (!c->rdatac_mode) {
            c->spi_reg_addr = (uint8_t)(din & 0x1Fu);
            c->spi_state = SIM_SPI_RREG_COUNT;
        }
        c->last_cmd_clks = sim->board_clk_cycles;
        c->has_last_cmd = true;
    } else if ((din & 0xE0u) == SIM_CMD_WREG) {
        /* SBAS499C Sec. 9.5.3.7, p. 41 & Fig. 67, p. 62: ignored in RDATAC! */
        if (!c->rdatac_mode) {
            c->spi_reg_addr = (uint8_t)(din & 0x1Fu);
            c->spi_state = SIM_SPI_WREG_COUNT;
        }
        c->last_cmd_clks = sim->board_clk_cycles;
        c->has_last_cmd = true;
    }
}

/* --------------------------------------------------------------------------
 * Internal helpers: board power-good interlock & bus updates
 * -------------------------------------------------------------------------- */

static void recompute_module_ok(sim_board_t *sim) {
    /* interface-a08.json power_good_interlock; BENCH Test B, F1, F2:
     *   Base MODULE_OK (TP9) = base PG_LOCAL && (SOLO ? true : exp PG_LOCAL)
     *   Exp  MODULE_OK (TP9) = exp  PG_LOCAL && base_present (true when base powered).
     *   BENCH F2: pulling base TP8 low drops base TP9, clock, and RUN_OK, while
     *   expansion TP9 stays high because expansion's own rails are good! */
    bool base_pg = sim->pg_local[0];
    bool exp_pg = sim->cfg.has_expansion ? sim->pg_local[1] : true;
    bool prev_base_mod_ok = sim->module_ok[0];

    sim->module_ok[0] = base_pg && exp_pg;
    sim->module_ok[1] = sim->cfg.has_expansion ? exp_pg : false;

    if (prev_base_mod_ok && !sim->module_ok[0]) {
        /* Supply/supervisor fault: cancel any pending release, schedule fast clock stop
         * (<= 5 us, BENCH C6/F1/F2) and RUN_OK fall (<= 10 us, BENCH C6/F1/F2). */
        sim->release_pending = false;
        sim->clk_stop_pending = true;
        sim->clk_stop_at_ticks = sim->now_ticks +
                                 (uint64_t)sim->cfg.clk_stop_delay_us * NEU_TICKS_PER_US;
        sim->run_ok_fall_pending = true;
        sim->run_ok_fall_at_ticks = sim->now_ticks +
                                    (uint64_t)sim->cfg.run_ok_fall_delay_us * NEU_TICKS_PER_US;
        if (sim->cfg.clk_stop_delay_us == 0u) {
            sim->clk_stop_pending = false;
            sim->master_clk_running = false;
        }
        if (sim->cfg.run_ok_fall_delay_us == 0u) {
            sim->run_ok_fall_pending = false;
            sim->board_run_ok = false;
        }
    } else if (!prev_base_mod_ok && sim->module_ok[0]) {
        /* Supervisors recovered: cancel pending drops, restart Y1 clock, and wait U10
         * stretcher release delay (12..28 ms, default 20 ms; interface-a08.json) before
         * BOARD_RUN_OK rises again. */
        sim->clk_stop_pending = false;
        sim->run_ok_fall_pending = false;
        sim->master_clk_running = !sim->clk_stop_fault;
        if (!sim->board_run_ok) {
            sim->release_pending = true;
            sim->release_done_ticks = sim->now_ticks +
                                      (uint64_t)sim->cfg.release_delay_us * NEU_TICKS_PER_US;
            if (sim->cfg.release_delay_us == 0u) {
                sim->release_pending = false;
                sim->board_run_ok = true;
            }
        }
    }
}

static void chip_handle_bus_change(sim_board_t *sim, uint8_t chip_idx,
                                   const sim_board_bus_t *old_bus,
                                   const sim_board_bus_t *new_bus) {
    sim_chip_t *c = &sim->chips[chip_idx];
    if (!c->present) {
        return;
    }

    bool old_cs = (chip_idx == 0u) ? old_bus->cs1_n : old_bus->cs2_n;
    bool new_cs = (chip_idx == 0u) ? new_bus->cs1_n : new_bus->cs2_n;

    /* 1. PWDN_N transitions; SBAS499C Sec. 9.4.3, p. 35; Sec. 11.1, p. 70; BENCH C3.3. */
    if (old_bus->pwdn_n && !new_bus->pwdn_n) {
        c->powered_up = false;
        c->vcap1_ready = false;
        c->tpor_ready = false;
        c->reset_seen_high = false;
        c->in_reset_pin = true;
        c->in_reset_init = false;
        c->reset_valid = false;
        c->converting = false;
        c->stop_pending = false;
        c->extra_conv_pending = false;
        c->drdy_level = true;
        c->drdy_delayed_pending = false;
        c->drdy_double_pending = false;
        c->in_standby = false;
        c->wakeup_busy = false;
        c->ref_enabled = false;
        c->ref_settled = false;
        c->spi_state = SIM_SPI_IDLE;
        c->shift_loaded = false;
        c->rdata_active = false;
    } else if (!old_bus->pwdn_n && new_bus->pwdn_n) {
        c->powered_up = true;
        c->pwdn_high_ticks = sim->now_ticks;
        c->pwdn_high_clks = sim->board_clk_cycles;
        c->vcap1_ready = (sim->cfg.vcap1_charge_us == 0u);
        c->tpor_ready = false;
        c->reset_seen_high = new_bus->reset_n;
        c->in_reset_pin = !new_bus->reset_n;
        c->reset_valid = false;
        c->drdy_level = true;
        chip_reset_registers(c);
    }

    /* 2. RESET_N transitions while powered up; SBAS499C Sec. 9.4.2, p. 35; Table 30, p. 70. */
    if (c->powered_up) {
        if (old_bus->reset_n && !new_bus->reset_n) {
            c->in_reset_pin = true;
            c->reset_low_ticks = sim->now_ticks;
            c->reset_low_clks = sim->board_clk_cycles;
            c->converting = false;
            c->stop_pending = false;
            c->extra_conv_pending = false;
            c->drdy_level = true;
            c->drdy_delayed_pending = false;
            c->drdy_double_pending = false;
            if (!(c->vcap1_ready && c->tpor_ready)) {
                record_violation(sim, chip_idx, SIM_VIOL_EARLY_RESET, 0u, 0u,
                                 "RESET_N pulled low before VCAP1 >= 1.1 V and tPOR elapsed");
                c->reset_valid = false;
            }
        } else if (!old_bus->reset_n && new_bus->reset_n) {
            if (!c->reset_seen_high) {
                /* Initial RESET_N rise right after PWDN_N high (BENCH C3.3 step 3). */
                c->reset_seen_high = true;
                c->in_reset_pin = false;
                if (c->vcap1_ready && c->tpor_ready) {
                    chip_reset_registers(c);
                    c->in_reset_init = true;
                    c->reset_release_ticks = sim->now_ticks;
                    c->reset_release_clks = sim->board_clk_cycles;
                    c->reset_valid = true;
                }
            } else {
                uint64_t low_ticks = sim->now_ticks - c->reset_low_ticks;
                uint64_t low_clks = sim->board_clk_cycles - c->reset_low_clks;
                c->in_reset_pin = false;
                if (low_ticks < (uint64_t)SIM_CONTRACT_RST_PULSE_US * NEU_TICKS_PER_US) {
                    record_violation(sim, chip_idx, SIM_VIOL_RESET_PULSE_SHORT, 0u, 0u,
                                     "RESET_N low pulse < 10 us (BENCH C3.4, SPEC S1)");
                }
                if (low_clks >= SIM_TCLK_RST_MIN && c->vcap1_ready && c->tpor_ready) {
                    chip_reset_registers(c);
                    c->in_reset_init = true;
                    c->reset_release_ticks = sim->now_ticks;
                    c->reset_release_clks = sim->board_clk_cycles;
                    c->reset_valid = true;
                }
            }
        }
    }

    /* 3. START pin transitions; SBAS499C Sec. 9.4.1, p. 34; Sec. 9.4.5, p. 36-37. */
    if (c->powered_up && !c->in_reset_pin) {
        if (!old_bus->start && new_bus->start) {
            chip_start_conversions(sim, c);
        } else if (old_bus->start && !new_bus->start) {
            chip_stop_conversions(sim, c);
        }
    }

    /* 4. CS_N transitions; SBAS499C Sec. 9.5.2.1, p. 38; BENCH E6; SPEC A5. */
    if (old_cs && !new_cs) {
        /* CS falling (selected). */
        if (sim->host_out[NEU_PIN_IF_EN]) {
            if (c->has_last_cs_high &&
                (sim->now_ticks - c->last_cs_high_ticks) <
                    (uint64_t)SIM_CONTRACT_CS_HIGH_SAME_US * NEU_TICKS_PER_US) {
                record_violation(sim, chip_idx, SIM_VIOL_PAUSE_CS_HIGH_SAME, 0u, 0u,
                                 "CS high < 2 us before re-selecting same chip (BENCH E6)");
            }
            uint8_t other = (uint8_t)(1u - chip_idx);
            if (sim->chips[other].has_last_cs_high &&
                (sim->now_ticks - sim->chips[other].last_cs_high_ticks) <
                    (uint64_t)SIM_CONTRACT_BETWEEN_CHIPS_US * NEU_TICKS_PER_US) {
                record_violation(sim, chip_idx, SIM_VIOL_PAUSE_BETWEEN_CHIPS, 0u, 0u,
                                 "< 1 us pause between deselecting other chip and selecting this chip");
            }
        }
        c->spi_occurred_since_cs_low = false;
        c->cs_selected_prev = true;
    } else if (!old_cs && new_cs) {
        /* CS rising (deselected): reset serial interface; SBAS499C Sec. 9.5.2.1, p. 38. */
        if (sim->host_out[NEU_PIN_IF_EN] && c->spi_occurred_since_cs_low && c->has_last_sclk_end &&
            (sim->now_ticks - c->last_sclk_end_ticks) <
                (uint64_t)SIM_CONTRACT_SCLK_TO_CS_US * NEU_TICKS_PER_US) {
            record_violation(sim, chip_idx, SIM_VIOL_PAUSE_SCLK_TO_CS_HIGH, 0u, 0u,
                             "CS rose < 3 us after final SCLK falling edge (BENCH E6)");
        }
        c->last_cs_high_ticks = sim->now_ticks;
        c->has_last_cs_high = true;
        c->spi_occurred_since_cs_low = false;
        c->spi_state = SIM_SPI_IDLE;
        c->shift_byte_idx = 0u;
        c->spi_frame_bytes_read = 0u;
        c->rdata_active = false;
    }
}

static void update_board_bus(sim_board_t *sim) {
    sim_board_bus_t old_bus = sim->bus;
    sim_board_bus_t new_bus;

    if (sim->host_out[NEU_PIN_IF_EN]) {
        /* Buffers U4, U5, U7 active. */
        new_bus.cs1_n   = sim->host_out[NEU_PIN_CS1_N];
        new_bus.cs2_n   = sim->host_out[NEU_PIN_CS2_N];
        new_bus.reset_n = sim->host_out[NEU_PIN_RESET_N];
        new_bus.pwdn_n  = sim->host_out[NEU_PIN_PWDN_N];
        new_bus.start   = sim->host_out[NEU_PIN_START];
        new_bus.sclk    = false;
        new_bus.mosi    = false;
    } else {
        /* Buffers U4, U5, U7 Hi-Z; pull resistors determine board lines:
         * R30/R130 2.7k high on CS1/CS2; R31..R35 10k low on RESET/PWDN/START/SCLK/MOSI.
         * wiring_table.csv; HARNESS.md Sec. 8; interface-a08.json. */
        new_bus.cs1_n   = true;
        new_bus.cs2_n   = true;
        new_bus.reset_n = false;
        new_bus.pwdn_n  = false;
        new_bus.start   = false;
        new_bus.sclk    = false;
        new_bus.mosi    = false;
    }

    sim->bus = new_bus;

    /* Check simultaneous chip selection while IF_EN is high. */
    if (sim->host_out[NEU_PIN_IF_EN] && !new_bus.cs1_n && !new_bus.cs2_n &&
        !(!old_bus.cs1_n && !old_bus.cs2_n)) {
        record_violation(sim, 0xFFu, SIM_VIOL_BOTH_CS_LOW, 0u, 0u,
                         "CS1_N and CS2_N selected low simultaneously");
    }

    for (uint8_t i = 0u; i < SIM_MAX_CHIPS; i++) {
        chip_handle_bus_change(sim, i, &old_bus, &new_bus);
    }
}

/* --------------------------------------------------------------------------
 * Internal helpers: fault activation and expiration
 * -------------------------------------------------------------------------- */

static void apply_fault_start(sim_board_t *sim, sim_fault_t *f) {
    f->active = true;
    uint32_t cnt = (f->param_u32 == 0u) ? 1u : f->param_u32;

    switch (f->kind) {
        case SIM_FAULT_SUPPLY_FAIL_BASE:
            sim->pg_local[0] = false;
            recompute_module_ok(sim);
            sync_host_edges(sim, false);
            break;

        case SIM_FAULT_SUPPLY_FAIL_EXP:
            if (sim->cfg.has_expansion) {
                sim->pg_local[1] = false;
                recompute_module_ok(sim);
                sync_host_edges(sim, false);
            }
            break;

        case SIM_FAULT_RUN_OK_WIRE_OPEN:
            sim->run_ok_wire_open = true;
            sync_host_edges(sim, false);
            break;

        case SIM_FAULT_RUN_OK_BOUNCE:
            sim->bounce_active = true;
            sim->bounce_rem = cnt;
            sim->bounce_low_ticks = (f->param_ticks > 0u) ? f->param_ticks : (10u * NEU_TICKS_PER_US);
            sim->bounce_high_ticks = (f->param2_ticks > 0u) ? f->param2_ticks : (10u * NEU_TICKS_PER_US);
            sim->bounce_is_low = true;
            sim->run_ok_bounce_low = true;
            sim->bounce_next_ticks = sim->now_ticks + sim->bounce_low_ticks;
            sync_host_edges(sim, false);
            f->done = true; /* Bounce state machine owns completion */
            break;

        case SIM_FAULT_CLK_STOP:
            sim->clk_stop_fault = true;
            sim->master_clk_running = false;
            break;

        case SIM_FAULT_CLK_ADD_PULSE:
            sim->board_clk_cycles += cnt;
            f->done = true;
            break;

        case SIM_FAULT_CLK_DROP_PULSE:
            sim->clk_pulse_adjust -= (int64_t)cnt;
            f->done = true;
            break;

        case SIM_FAULT_DRDY_MISSING:
            for (uint8_t i = 0u; i < SIM_MAX_CHIPS; i++) {
                if ((f->chip_mask & (1u << i)) != 0u) {
                    sim->chips[i].drdy_missing_rem += cnt;
                }
            }
            f->done = true;
            break;

        case SIM_FAULT_DRDY_DOUBLED:
            for (uint8_t i = 0u; i < SIM_MAX_CHIPS; i++) {
                if ((f->chip_mask & (1u << i)) != 0u) {
                    sim->chips[i].drdy_double_armed = true;
                    sim->chips[i].drdy_double_delay_ticks =
                        (f->param_ticks > 0u) ? f->param_ticks : (50u * NEU_TICKS_PER_US);
                }
            }
            f->done = true;
            break;

        case SIM_FAULT_DRDY_LATE:
            for (uint8_t i = 0u; i < SIM_MAX_CHIPS; i++) {
                if ((f->chip_mask & (1u << i)) != 0u) {
                    sim->chips[i].drdy_late_rem += cnt;
                    sim->chips[i].drdy_late_ticks = f->param_ticks;
                }
            }
            f->done = true;
            break;

        case SIM_FAULT_DRDY_SKEW:
            for (uint8_t i = 0u; i < SIM_MAX_CHIPS; i++) {
                if ((f->chip_mask & (1u << i)) != 0u) {
                    sim->chips[i].drdy_skew_ticks = (int64_t)f->param_ticks;
                    sim->chips[i].drdy_skew_rem = f->param_u32; /* 0 = persistent */
                }
            }
            f->done = true;
            break;

        case SIM_FAULT_STALE_DATA:
            for (uint8_t i = 0u; i < SIM_MAX_CHIPS; i++) {
                if ((f->chip_mask & (1u << i)) != 0u) {
                    sim->chips[i].stale_data_en = true;
                    sim->chips[i].stale_data_rem = f->param_u32; /* 0 = permanent */
                }
            }
            f->done = true;
            break;

        case SIM_FAULT_WRONG_ID:
            for (uint8_t i = 0u; i < SIM_MAX_CHIPS; i++) {
                if ((f->chip_mask & (1u << i)) != 0u) {
                    sim->chips[i].id_override_en = true;
                    sim->chips[i].id_override_val = f->param_u8;
                }
            }
            f->done = true;
            break;

        case SIM_FAULT_WRONG_SLOT_CODE:
            for (uint8_t i = 0u; i < SIM_MAX_CHIPS; i++) {
                if ((f->chip_mask & (1u << i)) != 0u) {
                    sim->chips[i].slot_override_en = true;
                    sim->chips[i].slot_override_val = (uint8_t)(f->param_u8 & 0x0Cu);
                }
            }
            f->done = true;
            break;

        case SIM_FAULT_MISSING_CHIP:
            for (uint8_t i = 0u; i < SIM_MAX_CHIPS; i++) {
                if ((f->chip_mask & (1u << i)) != 0u) {
                    sim->chips[i].missing_fault = true;
                }
            }
            sync_host_edges(sim, false);
            break;

        case SIM_FAULT_STUCK_MISO:
            sim->stuck_miso_active = true;
            sim->stuck_miso_byte = f->param_u8;
            break;

        case SIM_FAULT_BIT_FLIP:
            for (uint8_t i = 0u; i < SIM_MAX_CHIPS; i++) {
                if ((f->chip_mask & (1u << i)) != 0u) {
                    sim->chips[i].bit_flip_armed = true;
                    sim->chips[i].bit_flip_byte = f->param_u32;
                    sim->chips[i].bit_flip_mask = (uint8_t)(1u << (f->param_u8 & 0x07u));
                    sim->chips[i].bit_flip_rem = 1u;
                }
            }
            f->done = true;
            break;

        case SIM_FAULT_LOST_CAPTURE:
            if (f->param_u8 < NEU_EDGE_COUNT) {
                sim->fault_lost_capture_rem[f->param_u8] += cnt;
            }
            f->done = true;
            break;

        case SIM_FAULT_SPI_ERROR:
            sim->spi_err_rem += cnt;
            sim->spi_err_code = (f->param_u8 == (uint8_t)NEU_HAL_ERR_TIMEOUT)
                                    ? NEU_HAL_ERR_TIMEOUT
                                    : NEU_HAL_ERR_SPI;
            f->done = true;
            break;

        case SIM_FAULT_GPIO2_PG_LOW:
            for (uint8_t i = 0u; i < SIM_MAX_CHIPS; i++) {
                if ((f->chip_mask & (1u << i)) != 0u) {
                    sim->chips[i].gpio2_pg_low_fault = true;
                }
            }
            break;

        case SIM_FAULT_MARKER_LOW:
            for (uint8_t i = 0u; i < SIM_MAX_CHIPS; i++) {
                if ((f->chip_mask & (1u << i)) != 0u) {
                    sim->chips[i].marker_low_fault = true;
                }
            }
            break;

        case SIM_FAULT_NONE:
        default:
            f->done = true;
            break;
    }

    if (f->duration_ticks == 0u && !f->done) {
        f->done = true; /* Indefinite fault stays active with no expiration event */
    }
}

static void apply_fault_end(sim_board_t *sim, sim_fault_t *f) {
    f->active = false;
    f->done = true;

    switch (f->kind) {
        case SIM_FAULT_SUPPLY_FAIL_BASE:
            sim->pg_local[0] = true;
            recompute_module_ok(sim);
            sync_host_edges(sim, false);
            break;

        case SIM_FAULT_SUPPLY_FAIL_EXP:
            if (sim->cfg.has_expansion) {
                sim->pg_local[1] = true;
                recompute_module_ok(sim);
                sync_host_edges(sim, false);
            }
            break;

        case SIM_FAULT_RUN_OK_WIRE_OPEN:
            sim->run_ok_wire_open = false;
            sync_host_edges(sim, false);
            break;

        case SIM_FAULT_CLK_STOP:
            sim->clk_stop_fault = false;
            sim->master_clk_running = sim->module_ok[0];
            break;

        case SIM_FAULT_MISSING_CHIP:
            for (uint8_t i = 0u; i < SIM_MAX_CHIPS; i++) {
                if ((f->chip_mask & (1u << i)) != 0u) {
                    sim->chips[i].missing_fault = false;
                }
            }
            sync_host_edges(sim, false);
            break;

        case SIM_FAULT_STUCK_MISO:
            sim->stuck_miso_active = false;
            break;

        case SIM_FAULT_GPIO2_PG_LOW:
            for (uint8_t i = 0u; i < SIM_MAX_CHIPS; i++) {
                if ((f->chip_mask & (1u << i)) != 0u) {
                    sim->chips[i].gpio2_pg_low_fault = false;
                }
            }
            break;

        case SIM_FAULT_MARKER_LOW:
            for (uint8_t i = 0u; i < SIM_MAX_CHIPS; i++) {
                if ((f->chip_mask & (1u << i)) != 0u) {
                    sim->chips[i].marker_low_fault = false;
                }
            }
            break;

        default:
            break;
    }
}

/* --------------------------------------------------------------------------
 * Discrete-event simulation stepper
 * -------------------------------------------------------------------------- */

static uint64_t next_event_ticks(const sim_board_t *sim, uint64_t limit_ticks) {
    uint64_t best = limit_ticks;

    /* 1. Scheduled faults (start and timed end). */
    for (size_t i = 0u; i < sim->fault_count; i++) {
        const sim_fault_t *f = &sim->faults[i];
        if (!f->armed || f->done) {
            continue;
        }
        if (!f->active) {
            if (f->at_ticks < best) {
                best = f->at_ticks;
            }
        } else if (f->duration_ticks > 0u) {
            uint64_t end_t = f->at_ticks + f->duration_ticks;
            if (end_t < best) {
                best = end_t;
            }
        }
    }

    /* 2. Board power/supervisor/bounce timers. */
    if (sim->power_on_pending && sim->power_on_ready_ticks < best) {
        best = sim->power_on_ready_ticks;
    }
    if (sim->clk_stop_pending && sim->clk_stop_at_ticks < best) {
        best = sim->clk_stop_at_ticks;
    }
    if (sim->run_ok_fall_pending && sim->run_ok_fall_at_ticks < best) {
        best = sim->run_ok_fall_at_ticks;
    }
    if (sim->release_pending && sim->release_done_ticks < best) {
        best = sim->release_done_ticks;
    }
    if (sim->bounce_active && sim->bounce_next_ticks < best) {
        best = sim->bounce_next_ticks;
    }

    /* 3. Per-chip timers (VCAP1, tPOR, 18-tCLK reset init, WAKEUP, VREF, tUPDATE, DRDY). */
    for (uint8_t i = 0u; i < SIM_MAX_CHIPS; i++) {
        const sim_chip_t *c = &sim->chips[i];
        if (!c->present) {
            continue;
        }
        if (c->powered_up) {
            if (!c->vcap1_ready) {
                uint64_t t = c->pwdn_high_ticks +
                             (uint64_t)sim->cfg.vcap1_charge_us * NEU_TICKS_PER_US;
                if (t < best) {
                    best = t;
                }
            }
            if (!c->tpor_ready && sim->master_clk_running) {
                uint64_t dt = ticks_until_board_clk(sim, c->pwdn_high_clks + SIM_TCLK_POR);
                if (dt != UINT64_MAX && sim->now_ticks + dt < best) {
                    best = sim->now_ticks + dt;
                }
            }
            if (c->in_reset_init && sim->master_clk_running) {
                uint64_t dt = ticks_until_board_clk(sim, c->reset_release_clks + SIM_TCLK_RST_INIT);
                if (dt != UINT64_MAX && sim->now_ticks + dt < best) {
                    best = sim->now_ticks + dt;
                }
            }
            if (c->wakeup_busy && sim->master_clk_running) {
                uint64_t dt = ticks_until_board_clk(sim, c->wakeup_done_clks);
                if (dt != UINT64_MAX && sim->now_ticks + dt < best) {
                    best = sim->now_ticks + dt;
                }
            }
            if (c->ref_enabled && !c->ref_settled) {
                uint64_t t = c->ref_enable_ticks +
                             (uint64_t)sim->cfg.ref_settle_us * NEU_TICKS_PER_US;
                if (t < best) {
                    best = t;
                }
            }
            if (c->converting && sim->master_clk_running) {
                if (!c->drdy_pulse_high && !c->drdy_level) {
                    uint64_t dt_upd = ticks_until_board_clk(sim, c->next_update_clks);
                    if (dt_upd != UINT64_MAX && sim->now_ticks + dt_upd < best) {
                        best = sim->now_ticks + dt_upd;
                    }
                }
                uint64_t dt_drdy = ticks_until_board_clk(sim, c->next_drdy_clks);
                if (dt_drdy != UINT64_MAX && sim->now_ticks + dt_drdy < best) {
                    best = sim->now_ticks + dt_drdy;
                }
            }
            if (c->drdy_delayed_pending && c->drdy_delayed_at_ticks < best) {
                best = c->drdy_delayed_at_ticks;
            }
            if (c->drdy_double_pending && c->drdy_double_at_ticks < best) {
                best = c->drdy_double_at_ticks;
            }
        }
    }

    return best;
}

static void process_events_at_now(sim_board_t *sim) {
    /* 1. Scheduled faults. */
    for (size_t i = 0u; i < sim->fault_count; i++) {
        sim_fault_t *f = &sim->faults[i];
        if (!f->armed || f->done) {
            continue;
        }
        if (!f->active && sim->now_ticks >= f->at_ticks) {
            apply_fault_start(sim, f);
        }
        if (f->active && !f->done && f->duration_ticks > 0u &&
            sim->now_ticks >= f->at_ticks + f->duration_ticks) {
            apply_fault_end(sim, f);
        }
    }

    /* 2. Board power/supervisor/bounce timers. */
    if (sim->power_on_pending && sim->now_ticks >= sim->power_on_ready_ticks) {
        sim->power_on_pending = false;
        sim->pg_local[0] = true;
        sim->pg_local[1] = sim->cfg.has_expansion;
        sim->module_ok[0] = true;
        sim->module_ok[1] = sim->cfg.has_expansion;
        sim->master_clk_running = !sim->clk_stop_fault;
        sim->board_run_ok = true;
        sync_host_edges(sim, false);
    }
    if (sim->clk_stop_pending && sim->now_ticks >= sim->clk_stop_at_ticks) {
        sim->clk_stop_pending = false;
        sim->master_clk_running = false;
    }
    if (sim->run_ok_fall_pending && sim->now_ticks >= sim->run_ok_fall_at_ticks) {
        sim->run_ok_fall_pending = false;
        sim->board_run_ok = false;
        sync_host_edges(sim, false);
    }
    if (sim->release_pending && sim->now_ticks >= sim->release_done_ticks) {
        sim->release_pending = false;
        if (sim->module_ok[0]) {
            sim->board_run_ok = true;
            sync_host_edges(sim, false);
        }
    }
    if (sim->bounce_active && sim->now_ticks >= sim->bounce_next_ticks) {
        if (sim->bounce_is_low) {
            sim->bounce_is_low = false;
            sim->run_ok_bounce_low = false;
            sync_host_edges(sim, false);
            if (sim->bounce_rem > 1u) {
                sim->bounce_rem--;
                sim->bounce_next_ticks = sim->now_ticks + sim->bounce_high_ticks;
            } else {
                sim->bounce_active = false;
            }
        } else {
            sim->bounce_is_low = true;
            sim->run_ok_bounce_low = true;
            sync_host_edges(sim, false);
            sim->bounce_next_ticks = sim->now_ticks + sim->bounce_low_ticks;
        }
    }

    /* 3. Per-chip events. */
    for (uint8_t i = 0u; i < SIM_MAX_CHIPS; i++) {
        sim_chip_t *c = &sim->chips[i];
        if (!c->present || !c->powered_up) {
            continue;
        }

        if (!c->vcap1_ready &&
            sim->now_ticks >= c->pwdn_high_ticks +
                                  (uint64_t)sim->cfg.vcap1_charge_us * NEU_TICKS_PER_US) {
            c->vcap1_ready = true;
        }

        if (!c->tpor_ready && sim->board_clk_cycles >= c->pwdn_high_clks + SIM_TCLK_POR) {
            c->tpor_ready = true;
        }

        if (c->in_reset_init &&
            sim->board_clk_cycles >= c->reset_release_clks + SIM_TCLK_RST_INIT) {
            c->in_reset_init = false;
        }

        if (c->wakeup_busy && sim->board_clk_cycles >= c->wakeup_done_clks) {
            c->wakeup_busy = false;
        }

        if (c->ref_enabled && !c->ref_settled &&
            sim->now_ticks >= c->ref_enable_ticks +
                                  (uint64_t)sim->cfg.ref_settle_us * NEU_TICKS_PER_US) {
            c->ref_settled = true;
        }

        /* tUPDATE (4 tCLK before DRDY): if DRDY was unread (still low), DRDY rises high
         * for 4 tCLK before falling again (SBAS499C Sec. 9.4.1.1 Fig. 40, p. 34). */
        if (c->converting && !c->drdy_pulse_high && !c->drdy_level &&
            sim->board_clk_cycles >= c->next_update_clks &&
            sim->board_clk_cycles < c->next_drdy_clks) {
            c->drdy_pulse_high = true;
            c->drdy_level = true;
            sync_host_edges(sim, false);
        }

        if (c->converting && sim->board_clk_cycles >= c->next_drdy_clks) {
            chip_on_conversion_complete(sim, i);
        }

        if (c->drdy_delayed_pending && sim->now_ticks >= c->drdy_delayed_at_ticks) {
            c->drdy_delayed_pending = false;
            c->drdy_pulse_high = false;
            if (!c->drdy_level) {
                c->drdy_level = true;
                sync_host_edges(sim, false);
            }
            c->drdy_level = false;
            sync_host_edges(sim, false);
            if (c->drdy_double_armed) {
                c->drdy_double_armed = false;
                c->drdy_double_pending = true;
                c->drdy_double_at_ticks = sim->now_ticks + c->drdy_double_delay_ticks;
            }
        }

        if (c->drdy_double_pending && sim->now_ticks >= c->drdy_double_at_ticks) {
            c->drdy_double_pending = false;
            /* Ensure high->low transition even if DRDY was already low (e.g. doubled DRDY). */
            if (!c->drdy_level) {
                c->drdy_level = true;
                sync_host_edges(sim, false);
            }
            c->drdy_level = false;
            sync_host_edges(sim, false);
        }
    }
}

void sim_board_advance_to(sim_board_t *sim, uint64_t target_ticks) {
    /* Process any already-due events (e.g. fault scheduled at now_ticks). */
    process_events_at_now(sim);

    while (sim->now_ticks < target_ticks) {
        uint64_t next_t = next_event_ticks(sim, target_ticks);
        if (next_t <= sim->now_ticks) {
            /* Guard against zero-progress loops if a fault fired at now_ticks. */
            process_events_at_now(sim);
            next_t = next_event_ticks(sim, target_ticks);
            if (next_t <= sim->now_ticks) {
                next_t = target_ticks;
            }
        }
        uint64_t dt = next_t - sim->now_ticks;
        advance_board_clocks(sim, dt);
        sim->now_ticks = next_t;
        process_events_at_now(sim);
    }
}

/* --------------------------------------------------------------------------
 * neu_hal_t callbacks
 * -------------------------------------------------------------------------- */

static uint64_t hal_now_ticks(void *ctx) {
    sim_board_t *sim = (sim_board_t *)ctx;
    process_events_at_now(sim);
    return sim->now_ticks;
}

static void hal_delay_us(void *ctx, uint32_t us) {
    sim_board_t *sim = (sim_board_t *)ctx;
    sim_board_advance_to(sim, sim->now_ticks + (uint64_t)us * NEU_TICKS_PER_US);
}

static void hal_pin_write(void *ctx, neu_pin_t pin, bool level) {
    sim_board_t *sim = (sim_board_t *)ctx;
    process_events_at_now(sim);

    if (pin >= NEU_PIN_COUNT) {
        return;
    }
    /* Inputs cannot be driven by pin_write. */
    if (pin == NEU_PIN_RUN_OK || pin == NEU_PIN_DRDY1_N || pin == NEU_PIN_DRDY2_N) {
        return;
    }

    if (pin == NEU_PIN_IF_EN) {
        bool prev = sim->host_out[NEU_PIN_IF_EN];
        if (!prev && level) {
            /* neuronic_hal.h: While fault_latched is true, pin_write must refuse IF_EN high. */
            if (sim->fault_is_latched) {
                record_violation(sim, 0xFFu, SIM_VIOL_IF_EN_WHILE_FAULT, 0u, 0u,
                                 "Attempted IF_EN high while fault_latched is set");
                return;
            }
            /* HARNESS Sec. 9; BENCH C3.1; SPEC P3/P4:
             * CS1 and CS2 must be HIGH and RESET, PWDN, START must be LOW before IF_EN rises. */
            if (!sim->host_out[NEU_PIN_CS1_N] || !sim->host_out[NEU_PIN_CS2_N] ||
                sim->host_out[NEU_PIN_RESET_N] || sim->host_out[NEU_PIN_PWDN_N] ||
                sim->host_out[NEU_PIN_START]) {
                record_violation(sim, 0xFFu, SIM_VIOL_IF_EN_UNSAFE_PINS, 0u, 0u,
                                 "IF_EN raised before CS1=1, CS2=1 and RESET/PWDN/START=0");
            }
            sim->host_out[NEU_PIN_IF_EN] = true;
            update_board_bus(sim);
            sync_host_edges(sim, false);
        } else if (prev && !level) {
            sim->host_out[NEU_PIN_IF_EN] = false;
            update_board_bus(sim);
            sync_host_edges(sim, true); /* Controlled shutdown drop, not a RUN_OK fault */
        }
        return;
    }

    if ((pin == NEU_PIN_CS1_N || pin == NEU_PIN_CS2_N) && level && !sim->host_out[pin] &&
        chip_drives_miso(sim, pin == NEU_PIN_CS1_N ? 0u : 1u)) {
        sim->miso_released_ticks = sim->now_ticks;
    }
    sim->host_out[pin] = level;
    update_board_bus(sim);
    sync_host_edges(sim, false);
}

static bool hal_pin_read(void *ctx, neu_pin_t pin) {
    sim_board_t *sim = (sim_board_t *)ctx;
    process_events_at_now(sim);

    switch (pin) {
        case NEU_PIN_RUN_OK:  return compute_host_run_ok(sim);
        case NEU_PIN_DRDY1_N: return compute_host_drdy(sim, 0u);
        case NEU_PIN_DRDY2_N: return compute_host_drdy(sim, 1u);
        case NEU_PIN_IF_EN:
        case NEU_PIN_CS1_N:
        case NEU_PIN_CS2_N:
        case NEU_PIN_RESET_N:
        case NEU_PIN_PWDN_N:
        case NEU_PIN_START:
            return sim->host_out[pin];
        default:
            return false;
    }
}

static neu_hal_err_t hal_spi_transfer(void *ctx, const uint8_t *tx, uint8_t *rx,
                                      size_t length, neu_sample_point_t point) {
    sim_board_t *sim = (sim_board_t *)ctx;
    process_events_at_now(sim);
    sim->last_sample_point = point;

    /* 1. IF_EN low or fault latched: refuse SPI immediately (neuronic_hal.h, SPEC P4). */
    if (!sim->host_out[NEU_PIN_IF_EN]) {
        record_violation(sim, 0xFFu, SIM_VIOL_SPI_IF_EN_LOW, 0u, 0u,
                         "SPI transfer attempted while IF_EN is low (SPEC P4)");
        return NEU_HAL_ERR_STATE;
    }

    /* 2. Master clock stopped: record violation (BENCH Later 5, SPEC S3). */
    if (!sim->master_clk_running) {
        record_violation(sim, 0xFFu, SIM_VIOL_SPI_CLK_OFF, 0u, 0u,
                         "SPI transfer attempted while master clock is stopped (SPEC S3)");
    }

    /* 3. Length bounds check. */
    if (length == 0u || length > SIM_MAX_SPI_TRANSFER_BYTES) {
        record_violation(sim, 0xFFu, SIM_VIOL_SPI_TOO_LONG, 0u, (uint8_t)length,
                         "SPI transfer length is 0 or exceeds SIM_MAX_SPI_TRANSFER_BYTES");
        if (length == 0u) {
            return NEU_HAL_ERR_SPI;
        }
    }

    /* 4. Check chip selection and per-chip timing rules before clocking. */
    bool sel0 = !sim->bus.cs1_n;
    bool sel1 = !sim->bus.cs2_n;
    if (sel0 && sel1) {
        record_violation(sim, 0xFFu, SIM_VIOL_BOTH_CS_LOW, 0u, 0u,
                         "SPI transfer attempted with both CS1_N and CS2_N low");
    }

    for (uint8_t i = 0u; i < SIM_MAX_CHIPS; i++) {
        bool sel = (i == 0u) ? sel0 : sel1;
        sim_chip_t *c = &sim->chips[i];
        if (!c->present) {
            continue;
        }
        /* Check 3 us silence after any fitted chip's DRDY falling edge (BENCH E6, SPEC A5). */
        if (c->has_last_drdy &&
            (sim->now_ticks - c->last_drdy_ticks) <
                (uint64_t)SIM_CONTRACT_DRDY_SILENCE_US * NEU_TICKS_PER_US) {
            record_violation(sim, i, SIM_VIOL_PAUSE_AFTER_DRDY, 0u, 0u,
                             "SPI started < 3 us after DRDY falling edge (BENCH E6)");
        }
        if (sel) {
            if (!c->powered_up || !(c->vcap1_ready && c->tpor_ready)) {
                record_violation(sim, i, SIM_VIOL_SPI_BEFORE_POWERUP, 0u, 0u,
                                 "SPI sent before PWDN/VCAP1/tPOR power-up wait completed");
            }
            if (c->reset_valid &&
                ((sim->now_ticks - c->reset_release_ticks) <
                     (uint64_t)SIM_CONTRACT_RST_WAIT_US * NEU_TICKS_PER_US ||
                 c->in_reset_init)) {
                record_violation(sim, i, SIM_VIOL_RESET_WAIT_SHORT, 0u, 0u,
                                 "SPI sent < 50 us (or < 18 tCLK) after RESET (BENCH C3.4)");
            }
        }
    }

    /* 5. Injected SPI peripheral error fault. */
    if (sim->spi_err_rem > 0u) {
        sim->spi_err_rem--;
        if (rx != NULL) {
            memset(rx, 0, length);
        }
        return sim->spi_err_code;
    }

    /* 6. Execute transfer byte-by-byte at 1 MHz (80 ticks/bit, 640 ticks/byte; BENCH C4). */
    sim->spi_in_progress = true;

    for (size_t b = 0u; b < length; b++) {
        uint8_t din = (tx != NULL) ? tx[b] : 0x00u;

        /* Determine DOUT byte before advancing through this byte's 8 SCLK cycles.
         * CS-gated U15 drives MISO only for selected present chips (interface-a08.json). */
        uint8_t dout = undriven_miso(sim);
        if (sim->stuck_miso_active) {
            dout = sim->stuck_miso_byte;
        } else if (sel0 && sel1) {
            uint8_t d0 = chip_spi_prepare_dout(sim, 0u);
            uint8_t d1 = chip_spi_prepare_dout(sim, 1u);
            dout = (uint8_t)(d0 & d1); /* Bus contention corrupts MISO */
        } else if (sel0) {
            dout = chip_spi_prepare_dout(sim, 0u);
        } else if (sel1) {
            dout = chip_spi_prepare_dout(sim, 1u);
        }

        for (uint8_t i = 0u; i < SIM_MAX_CHIPS; i++) {
            if (((i == 0u) ? sel0 : sel1) && chip_drives_miso(sim, i)) {
                sim->miso_high = (dout & 1u) != 0u;
                sim->miso_released_ticks = sim->now_ticks + 8u * SIM_TICKS_PER_SPI_BIT;
            }
        }

        /* Apply single-bit flip fault if armed for this byte and chip. */
        for (uint8_t i = 0u; i < SIM_MAX_CHIPS; i++) {
            bool sel = (i == 0u) ? sel0 : sel1;
            sim_chip_t *c = &sim->chips[i];
            if (sel && c->bit_flip_armed && c->bit_flip_rem > 0u && c->bit_flip_byte == b) {
                dout ^= c->bit_flip_mask;
                c->bit_flip_rem--;
                if (c->bit_flip_rem == 0u) {
                    c->bit_flip_armed = false;
                }
            }
        }

        /* Advance to 1st SCLK falling edge (+80 ticks = 1 us into byte):
         * SBAS499C Sec. 9.4.4.1 Fig. 41, p. 35 & Sec. 9.5.2.1, p. 38:
         * DRDY is forced HIGH on the first SCLK falling edge, EVEN IF CS IS HIGH! */
        sim_board_advance_to(sim, sim->now_ticks + SIM_TICKS_PER_SPI_BIT);
        if (sim->host_out[NEU_PIN_IF_EN]) {
            for (uint8_t i = 0u; i < SIM_MAX_CHIPS; i++) {
                sim_chip_t *c = &sim->chips[i];
                if (c->present && !c->missing_fault && c->powered_up && !c->drdy_level) {
                    c->drdy_level = true;
                }
            }
            sync_host_edges(sim, false);
        }

        /* Advance remaining 7 SCLK cycles (+560 ticks) to the 8th SCLK falling edge. */
        sim_board_advance_to(sim, sim->now_ticks + 7u * SIM_TICKS_PER_SPI_BIT);

        /* If a RUN_OK fault occurred mid-transfer and dropped IF_EN, abort cleanly. */
        if (!sim->host_out[NEU_PIN_IF_EN]) {
            if (rx != NULL) {
                rx[b] = 0x00u;
                for (size_t rem = b + 1u; rem < length; rem++) {
                    rx[rem] = 0x00u;
                }
            }
            sim->spi_in_progress = false;
            return NEU_HAL_ERR_STATE;
        }

        if (rx != NULL) {
            rx[b] = dout;
        }

        /* Latch DIN and update selected chip(s) at the 8th SCLK falling edge. */
        if (sel0) {
            chip_spi_finish_byte(sim, 0u, din);
        }
        if (sel1) {
            chip_spi_finish_byte(sim, 1u, din);
        }
    }

    sim->spi_in_progress = false;
    sim->last_any_spi_end_ticks = sim->now_ticks;
    sim->has_last_any_spi_end = true;

    for (uint8_t i = 0u; i < SIM_MAX_CHIPS; i++) {
        bool sel = (i == 0u) ? sel0 : sel1;
        if (sel) {
            sim->chips[i].last_sclk_end_ticks = sim->now_ticks;
            sim->chips[i].has_last_sclk_end = true;
            sim->chips[i].spi_occurred_since_cs_low = true;
        }
    }

    return NEU_HAL_OK;
}

static void hal_capture_arm(void *ctx, uint32_t mask) {
    sim_board_t *sim = (sim_board_t *)ctx;
    process_events_at_now(sim);

    sim->capture_armed_mask |= mask;

    /* neuronic_hal.h: Arming clears older events of that source, and capture_lost
     * counts edges lost since the last arm. */
    for (unsigned s = 0u; s < (unsigned)NEU_EDGE_COUNT; s++) {
        if ((mask & (1u << s)) != 0u) {
            sim->capture_lost_cnt[s] = 0u;
        }
    }

    if (sim->capture_count > 0u) {
        neu_edge_event_t kept[SIM_MAX_CAPTURE_FIFO];
        uint32_t kept_n = 0u;
        for (uint32_t i = 0u; i < sim->capture_count; i++) {
            uint32_t idx = (sim->capture_head + i) % SIM_MAX_CAPTURE_FIFO;
            neu_edge_event_t ev = sim->capture_fifo[idx];
            if ((mask & (1u << (unsigned)ev.source)) == 0u) {
                kept[kept_n++] = ev;
            }
        }
        for (uint32_t i = 0u; i < kept_n; i++) {
            sim->capture_fifo[i] = kept[i];
        }
        sim->capture_head = 0u;
        sim->capture_tail = kept_n % SIM_MAX_CAPTURE_FIFO;
        sim->capture_count = kept_n;
    }
}

static void hal_capture_disarm(void *ctx, uint32_t mask) {
    sim_board_t *sim = (sim_board_t *)ctx;
    process_events_at_now(sim);
    sim->capture_armed_mask &= ~mask;
}

static bool hal_capture_pop(void *ctx, neu_edge_event_t *event) {
    sim_board_t *sim = (sim_board_t *)ctx;
    process_events_at_now(sim);

    if (sim->capture_count == 0u) {
        return false;
    }
    neu_edge_event_t ev = sim->capture_fifo[sim->capture_head];
    sim->capture_head = (sim->capture_head + 1u) % SIM_MAX_CAPTURE_FIFO;
    sim->capture_count--;
    if (event != NULL) {
        *event = ev;
    }
    return true;
}

static bool hal_capture_wait(void *ctx, neu_edge_event_t *event, uint32_t timeout_us) {
    sim_board_t *sim = (sim_board_t *)ctx;
    if (hal_capture_pop(ctx, event)) {
        return true;
    }
    uint64_t deadline = sim->now_ticks + (uint64_t)timeout_us * NEU_TICKS_PER_US;
    while (sim->now_ticks < deadline) {
        uint64_t next_t = next_event_ticks(sim, deadline);
        if (next_t <= sim->now_ticks) {
            next_t = deadline;
        }
        uint64_t dt = next_t - sim->now_ticks;
        advance_board_clocks(sim, dt);
        sim->now_ticks = next_t;
        process_events_at_now(sim);
        if (sim->capture_count > 0u) {
            return hal_capture_pop(ctx, event);
        }
    }
    return false;
}

static uint32_t hal_capture_lost(void *ctx, neu_edge_t source) {
    sim_board_t *sim = (sim_board_t *)ctx;
    process_events_at_now(sim);
    if (source >= NEU_EDGE_COUNT) {
        return 0u;
    }
    return sim->capture_lost_cnt[source];
}

static bool hal_fault_latched(void *ctx, uint64_t *ticks) {
    sim_board_t *sim = (sim_board_t *)ctx;
    process_events_at_now(sim);
    if (sim->fault_is_latched && ticks != NULL) {
        *ticks = sim->fault_latched_ticks;
    }
    return sim->fault_is_latched;
}

static void hal_fault_clear(void *ctx) {
    sim_board_t *sim = (sim_board_t *)ctx;
    process_events_at_now(sim);
    sim->fault_is_latched = false;
}

/* --------------------------------------------------------------------------
 * Public API implementation
 * -------------------------------------------------------------------------- */

void sim_config_default(sim_config_t *cfg) {
    memset(cfg, 0, sizeof(*cfg));
    cfg->has_expansion = true;
    cfg->host_clk_ppm = 0;
    cfg->board_clk_ppm = 0;

    for (uint8_t i = 0u; i < SIM_MAX_CHIPS; i++) {
        cfg->avdd_v[i] = 5.0;   /* BENCH Test A2/C: 4.890..5.110 V */
        cfg->dvdd_v[i] = 3.3;   /* BENCH Test A2/C: 3.224..3.376 V */
        cfg->vref_v[i] = 4.5;   /* SBAS499C Sec. 7.5, p. 10; BENCH C3.7 */
        cfg->temp_c[i] = 25.0;  /* SBAS499C Sec. 7.5, p. 10 */
        cfg->chip_rev[i] = 1u;  /* ID = 0x3D -> (ID & 0x1F) == 0x1D */
    }
    cfg->gpio_pins[0] = SIM_SLOT1_GPIO_PINS; /* Slot 01 (base); interface-a08.json */
    cfg->gpio_pins[1] = SIM_SLOT2_GPIO_PINS; /* Slot 10 (expansion); interface-a08.json */

    cfg->vcap1_charge_us      = SIM_CONTRACT_VCAP1_US;
    cfg->ref_settle_us        = SIM_CONTRACT_REF_SETTLE_US;
    cfg->power_on_delay_us    = 0u;
    cfg->release_delay_us     = SIM_CONTRACT_RELEASE_DEFAULT_US;
    cfg->clk_stop_delay_us    = SIM_CONTRACT_CLK_STOP_US;
    cfg->run_ok_fall_delay_us = SIM_CONTRACT_RUN_OK_FALL_US;
    cfg->idle_miso_byte       = 0x00u;
    cfg->miso_decay_us        = 100u;
    cfg->capture_fifo_cap     = 64u;
    cfg->initial_ticks        = 0u;
}

void sim_board_init(sim_board_t *sim, const sim_config_t *cfg) {
    memset(sim, 0, sizeof(*sim));
    if (cfg != NULL) {
        sim->cfg = *cfg;
    } else {
        sim_config_default(&sim->cfg);
    }

    if (sim->cfg.capture_fifo_cap == 0u || sim->cfg.capture_fifo_cap > SIM_MAX_CAPTURE_FIFO) {
        sim->capture_cap = SIM_MAX_CAPTURE_FIFO;
    } else {
        sim->capture_cap = sim->cfg.capture_fifo_cap;
    }

    sim->now_ticks = sim->cfg.initial_ticks;

    /* Exact rational ratio:
     * f_board / f_host = (2.048e6 * (1e6 + board_ppm)) / (80e6 * (1e6 + host_ppm))
     *                  = (16 * (1e6 + board_ppm)) / (625 * (1e6 + host_ppm)). */
    int64_t b_ppm = sim->cfg.board_clk_ppm;
    int64_t h_ppm = sim->cfg.host_clk_ppm;
    if (b_ppm < -500000) b_ppm = -500000;
    if (b_ppm >  500000) b_ppm =  500000;
    if (h_ppm < -500000) h_ppm = -500000;
    if (h_ppm >  500000) h_ppm =  500000;
    sim->clk_num = 16ULL * (uint64_t)(1000000LL + b_ppm);
    sim->clk_den = 625ULL * (uint64_t)(1000000LL + h_ppm);

    /* Initial board power/supervisor state. */
    if (sim->cfg.power_on_delay_us == 0u) {
        sim->pg_local[0] = true;
        sim->pg_local[1] = sim->cfg.has_expansion;
        sim->module_ok[0] = true;
        sim->module_ok[1] = sim->cfg.has_expansion;
        sim->master_clk_running = true;
        sim->board_run_ok = true;
    } else {
        sim->power_on_pending = true;
        sim->power_on_ready_ticks = sim->now_ticks +
                                    (uint64_t)sim->cfg.power_on_delay_us * NEU_TICKS_PER_US;
    }

    /* Initial board bus behind disabled U4/U5/U7 (IF_EN starts low; HARNESS Sec. 8). */
    sim->bus.cs1_n   = true;
    sim->bus.cs2_n   = true;
    sim->bus.reset_n = false;
    sim->bus.pwdn_n  = false;
    sim->bus.start   = false;
    sim->bus.sclk    = false;
    sim->bus.mosi    = false;

    /* Initialize chip models with distinct deterministic default signals. */
    for (uint8_t i = 0u; i < SIM_MAX_CHIPS; i++) {
        sim_chip_t *c = &sim->chips[i];
        c->slot_index = i;
        c->present = (i == 0u) ? true : sim->cfg.has_expansion;
        c->avdd_v = sim->cfg.avdd_v[i];
        c->dvdd_v = sim->cfg.dvdd_v[i];
        c->vref_v = sim->cfg.vref_v[i];
        c->temp_c = sim->cfg.temp_c[i];
        c->rev_id = sim->cfg.chip_rev[i];
        c->slot_pins = (uint8_t)(sim->cfg.gpio_pins[i] & 0x0Cu);
        c->slot_override_en = false;
        c->gpio2_pg_low_fault = false;
        c->marker_low_fault = false;
        chip_reset_registers(c);

        for (uint8_t ch = 0u; ch < SIM_NUM_CHANNELS; ch++) {
            c->signals[ch].mode = SIM_SIG_DC_SINE;
            c->signals[ch].dc_v = (double)((int)(i * 6u + ch + 1u)) * 1.0e-3; /* 1..12 mV */
            c->signals[ch].amp_v = 50.0e-6;                                   /* 50 uV */
            c->signals[ch].freq_hz = 10.0 + (double)(i * 6u + ch);            /* 10..21 Hz */
            c->signals[ch].phase_rad = 0.0;
        }
    }
}

void sim_board_hal(sim_board_t *sim, neu_hal_t *hal) {
    memset(hal, 0, sizeof(*hal));
    hal->ctx            = sim;
    hal->now_ticks      = hal_now_ticks;
    hal->delay_us       = hal_delay_us;
    hal->pin_write      = hal_pin_write;
    hal->pin_read       = hal_pin_read;
    hal->spi_transfer   = hal_spi_transfer;
    hal->capture_arm    = hal_capture_arm;
    hal->capture_disarm = hal_capture_disarm;
    hal->capture_pop    = hal_capture_pop;
    hal->capture_wait   = hal_capture_wait;
    hal->capture_lost   = hal_capture_lost;
    hal->fault_latched  = hal_fault_latched;
    hal->fault_clear    = hal_fault_clear;
}

bool sim_board_set_signal(sim_board_t *sim, uint8_t chip, uint8_t ch,
                          const sim_signal_cfg_t *sig) {
    if (chip >= SIM_MAX_CHIPS || ch >= SIM_NUM_CHANNELS || sig == NULL) {
        return false;
    }
    sim->chips[chip].signals[ch] = *sig;
    return true;
}

bool sim_board_schedule_fault(sim_board_t *sim, const sim_fault_t *fault) {
    if (fault == NULL || sim->fault_count >= SIM_MAX_FAULTS) {
        return false;
    }
    sim_fault_t f = *fault;
    f.armed = true;
    f.active = false;
    f.done = false;
    sim->faults[sim->fault_count++] = f;
    if (f.at_ticks <= sim->now_ticks) {
        process_events_at_now(sim);
    }
    return true;
}

void sim_board_clear_faults(sim_board_t *sim) {
    for (size_t i = 0u; i < sim->fault_count; i++) { /* supplies and clock come back like at a timed end */
        if (sim->faults[i].active) {
            apply_fault_end(sim, &sim->faults[i]);
        }
    }
    sim->fault_count = 0u;
    sim->clk_stop_fault = false;
    sim->run_ok_wire_open = false;
    sim->run_ok_bounce_low = false;
    sim->bounce_active = false;
    sim->stuck_miso_active = false;
    sim->spi_err_rem = 0u;
    sim->clk_pulse_adjust = 0;
    for (unsigned s = 0u; s < (unsigned)NEU_EDGE_COUNT; s++) {
        sim->fault_lost_capture_rem[s] = 0u;
    }
    for (uint8_t i = 0u; i < SIM_MAX_CHIPS; i++) {
        sim_chip_t *c = &sim->chips[i];
        c->missing_fault = false;
        c->id_override_en = false;
        c->slot_override_en = false;
        c->gpio2_pg_low_fault = false;
        c->marker_low_fault = false;
        c->drdy_missing_rem = 0u;
        c->drdy_late_rem = 0u;
        c->drdy_delayed_pending = false;
        c->drdy_double_armed = false;
        c->drdy_double_pending = false;
        c->drdy_skew_ticks = 0;
        c->drdy_skew_rem = 0u;
        c->stale_data_en = false;
        c->stale_data_rem = 0u;
        c->bit_flip_armed = false;
        c->bit_flip_rem = 0u;
    }
}

size_t sim_board_violation_count(const sim_board_t *sim) {
    return sim->violation_count;
}

size_t sim_board_violation_total(const sim_board_t *sim) {
    return sim->violation_total;
}

const sim_violation_t *sim_board_violation_get(const sim_board_t *sim, size_t idx) {
    if (idx >= sim->violation_count) {
        return NULL;
    }
    return &sim->violations[idx];
}

void sim_board_violation_clear(sim_board_t *sim) {
    sim->violation_count = 0u;
    sim->violation_total = 0u;
}

uint8_t sim_board_chip_reg(const sim_board_t *sim, uint8_t chip, uint8_t addr) {
    if (chip >= SIM_MAX_CHIPS || addr >= SIM_NUM_REGS) {
        return 0u;
    }
    return chip_read_register(sim, chip, addr);
}

bool sim_board_chip_in_rdatac(const sim_board_t *sim, uint8_t chip) {
    return (chip < SIM_MAX_CHIPS) ? sim->chips[chip].rdatac_mode : false;
}

bool sim_board_chip_converting(const sim_board_t *sim, uint8_t chip) {
    return (chip < SIM_MAX_CHIPS) ? sim->chips[chip].converting : false;
}

bool sim_board_chip_vcap1_ready(const sim_board_t *sim, uint8_t chip) {
    return (chip < SIM_MAX_CHIPS) ? sim->chips[chip].vcap1_ready : false;
}

bool sim_board_master_clk_running(const sim_board_t *sim) {
    return sim->master_clk_running;
}

bool sim_board_module_ok(const sim_board_t *sim, uint8_t chip) {
    return (chip < SIM_MAX_CHIPS) ? sim->module_ok[chip] : false;
}

bool sim_board_pg_local(const sim_board_t *sim, uint8_t chip) {
    return (chip < SIM_MAX_CHIPS) ? sim->pg_local[chip] : false;
}

void sim_board_chip_latest_frame(const sim_board_t *sim, uint8_t chip,
                                 uint8_t out[SIM_FRAME_BYTES]) {
    if (chip >= SIM_MAX_CHIPS || out == NULL) {
        return;
    }
    memcpy(out, sim->chips[chip].latest_frame, SIM_FRAME_BYTES);
}

sim_board_bus_t sim_board_bus_state(const sim_board_t *sim) {
    return sim->bus;
}
