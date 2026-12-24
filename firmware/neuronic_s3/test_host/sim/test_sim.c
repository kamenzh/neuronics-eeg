/*
 * Self-test suite for the Neuronic A0.8 board + TI ADS1299-6 software model.
 *
 * Drives neu_hal_t directly (like careful firmware would) to verify every
 * modeled ADS1299 data sheet rule (SBAS499C), board logic rule, known-signal
 * formula, fault injection mode, and rule checker violation.
 */

#include "sim_board.h"

#include <inttypes.h>
#include <math.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int g_tests_run = 0;
static int g_tests_failed = 0;

#define CHECK(cond) do { \
    if (!(cond)) { \
        fprintf(stderr, "FAIL %s:%d: %s\n", __FILE__, __LINE__, #cond); \
        g_tests_failed++; \
        return; \
    } \
} while (0)

#define RUN_TEST(fn) do { \
    int before_fail = g_tests_failed; \
    g_tests_run++; \
    fn(); \
    if (g_tests_failed == before_fail) { \
        printf("[PASS] %s\n", #fn); \
    } else { \
        printf("[FAIL] %s\n", #fn); \
    } \
} while (0)

/* --------------------------------------------------------------------------
 * Careful firmware-like HAL helpers (observing all A0.8 contract pauses)
 * -------------------------------------------------------------------------- */

static neu_pin_t cs_pin_for(uint8_t chip) {
    return (chip == 0u) ? NEU_PIN_CS1_N : NEU_PIN_CS2_N;
}

static neu_hal_err_t fw_send_cmd(const neu_hal_t *hal, uint8_t chip, uint8_t cmd) {
    uint8_t rx = 0u;
    hal->pin_write(hal->ctx, cs_pin_for(chip), false);
    neu_hal_err_t err = hal->spi_transfer(hal->ctx, &cmd, &rx, 1u, NEU_SAMPLE_FALLING_EDGE);
    hal->delay_us(hal->ctx, 3u); /* BENCH E6: >= 3 us last SCLK to CS high */
    hal->pin_write(hal->ctx, cs_pin_for(chip), true);
    hal->delay_us(hal->ctx, 2u); /* BENCH E6: >= 2 us CS high */
    return err;
}

static neu_hal_err_t fw_rreg(const neu_hal_t *hal, uint8_t chip, uint8_t addr,
                             uint8_t *out, uint8_t count, neu_sample_point_t pt) {
    uint8_t tx[2u + SIM_NUM_REGS];
    uint8_t rx[2u + SIM_NUM_REGS];
    memset(tx, 0, sizeof(tx));
    tx[0] = (uint8_t)(SIM_CMD_RREG | (addr & 0x1Fu));
    tx[1] = (uint8_t)((count - 1u) & 0x1Fu);

    hal->pin_write(hal->ctx, cs_pin_for(chip), false);
    neu_hal_err_t err = hal->spi_transfer(hal->ctx, tx, rx, 2u + count, pt);
    hal->delay_us(hal->ctx, 3u);
    hal->pin_write(hal->ctx, cs_pin_for(chip), true);
    hal->delay_us(hal->ctx, 2u);
    if (err == NEU_HAL_OK && out != NULL) {
        memcpy(out, &rx[2], count);
    }
    return err;
}

static neu_hal_err_t fw_wreg(const neu_hal_t *hal, uint8_t chip, uint8_t addr,
                             const uint8_t *vals, uint8_t count) {
    uint8_t tx[2u + SIM_NUM_REGS];
    uint8_t rx[2u + SIM_NUM_REGS];
    tx[0] = (uint8_t)(SIM_CMD_WREG | (addr & 0x1Fu));
    tx[1] = (uint8_t)((count - 1u) & 0x1Fu);
    memcpy(&tx[2], vals, count);

    hal->pin_write(hal->ctx, cs_pin_for(chip), false);
    neu_hal_err_t err = hal->spi_transfer(hal->ctx, tx, rx, 2u + count, NEU_SAMPLE_FALLING_EDGE);
    hal->delay_us(hal->ctx, 3u);
    hal->pin_write(hal->ctx, cs_pin_for(chip), true);
    hal->delay_us(hal->ctx, 2u);
    return err;
}

static neu_hal_err_t fw_wreg1(const neu_hal_t *hal, uint8_t chip, uint8_t addr, uint8_t val) {
    return fw_wreg(hal, chip, addr, &val, 1u);
}

static neu_hal_err_t fw_read_frame_rdatac(const neu_hal_t *hal, uint8_t chip,
                                          uint8_t frame[SIM_FRAME_BYTES]) {
    uint8_t tx[SIM_FRAME_BYTES];
    memset(tx, 0, sizeof(tx));
    hal->pin_write(hal->ctx, cs_pin_for(chip), false);
    neu_hal_err_t err = hal->spi_transfer(hal->ctx, tx, frame, SIM_FRAME_BYTES,
                                          NEU_SAMPLE_FALLING_EDGE);
    hal->delay_us(hal->ctx, 3u);
    hal->pin_write(hal->ctx, cs_pin_for(chip), true);
    hal->delay_us(hal->ctx, 2u);
    return err;
}

static neu_hal_err_t fw_read_frame_rdata(const neu_hal_t *hal, uint8_t chip,
                                         uint8_t frame[SIM_FRAME_BYTES]) {
    uint8_t tx[1u + SIM_FRAME_BYTES];
    uint8_t rx[1u + SIM_FRAME_BYTES];
    memset(tx, 0, sizeof(tx));
    tx[0] = SIM_CMD_RDATA;
    hal->pin_write(hal->ctx, cs_pin_for(chip), false);
    neu_hal_err_t err = hal->spi_transfer(hal->ctx, tx, rx, 1u + SIM_FRAME_BYTES,
                                          NEU_SAMPLE_FALLING_EDGE);
    hal->delay_us(hal->ctx, 3u);
    hal->pin_write(hal->ctx, cs_pin_for(chip), true);
    hal->delay_us(hal->ctx, 2u);
    if (err == NEU_HAL_OK) {
        memcpy(frame, &rx[1], SIM_FRAME_BYTES);
    }
    return err;
}

/* Full BENCH C3 / SPEC S1 clean power-up and reset sequence (leaves both chips in SDATAC). */
static void fw_clean_boot_to_sdatac(sim_board_t *sim, const neu_hal_t *hal) {
    /* Step 1: Safe pin preload (CS1/CS2 high, rest low, IF_EN low). */
    hal->pin_write(hal->ctx, NEU_PIN_IF_EN, false);
    hal->pin_write(hal->ctx, NEU_PIN_CS1_N, true);
    hal->pin_write(hal->ctx, NEU_PIN_CS2_N, true);
    hal->pin_write(hal->ctx, NEU_PIN_RESET_N, false);
    hal->pin_write(hal->ctx, NEU_PIN_PWDN_N, false);
    hal->pin_write(hal->ctx, NEU_PIN_START, false);

    /* Arm RUN_OK and DRDY captures before raising IF_EN. */
    hal->capture_arm(hal->ctx, (1u << NEU_EDGE_RUN_OK_FALL) |
                               (1u << NEU_EDGE_DRDY1_FALL) |
                               (1u << NEU_EDGE_DRDY2_FALL));

    /* Step 2: IF_EN high, wait up to 1 s for RUN_OK, then 35 ms without fall. */
    hal->pin_write(hal->ctx, NEU_PIN_IF_EN, true);
    for (uint32_t ms = 0u; ms < 1000u && !hal->pin_read(hal->ctx, NEU_PIN_RUN_OK); ms++) {
        hal->delay_us(hal->ctx, 1000u);
    }
    hal->delay_us(hal->ctx, 35000u);

    /* Step 3: PWDN high, RESET high, wait 10 s (VCAP1 needs up to 9.7 s; BENCH C3.3). */
    hal->pin_write(hal->ctx, NEU_PIN_PWDN_N, true);
    hal->delay_us(hal->ctx, 10u);
    hal->pin_write(hal->ctx, NEU_PIN_RESET_N, true);
    hal->delay_us(hal->ctx, 10000000u);

    /* Step 4: RESET low 10 us, high, wait 50 us, send SDATAC. */
    hal->pin_write(hal->ctx, NEU_PIN_RESET_N, false);
    hal->delay_us(hal->ctx, 10u);
    hal->pin_write(hal->ctx, NEU_PIN_RESET_N, true);
    hal->delay_us(hal->ctx, 50u);

    fw_send_cmd(hal, 0u, SIM_CMD_SDATAC);
    if (sim->cfg.has_expansion) {
        fw_send_cmd(hal, 1u, SIM_CMD_SDATAC);
    }
}

static bool has_violation(const sim_board_t *sim, sim_violation_kind_t kind) {
    for (size_t i = 0u; i < sim_board_violation_count(sim); i++) {
        const sim_violation_t *v = sim_board_violation_get(sim, i);
        if (v != NULL && v->kind == kind) {
            return true;
        }
    }
    return false;
}

/* --------------------------------------------------------------------------
 * T01: Board logic when IF_EN is low, pull resistors, power-on ramp
 * -------------------------------------------------------------------------- */
static void test_if_en_buffers_and_power_on(void) {
    sim_config_t cfg;
    sim_config_default(&cfg);
    cfg.power_on_delay_us = 150000u; /* 150 ms; HARNESS Sec. 7 */

    sim_board_t sim;
    neu_hal_t hal;
    sim_board_init(&sim, &cfg);
    sim_board_hal(&sim, &hal);

    /* Before IF_EN high: board bus is held in safe state by pulls (HARNESS Sec. 8). */
    sim_board_bus_t bus = sim_board_bus_state(&sim);
    CHECK(bus.cs1_n == true);
    CHECK(bus.cs2_n == true);
    CHECK(bus.reset_n == false);
    CHECK(bus.pwdn_n == false);
    CHECK(bus.start == false);
    CHECK(bus.sclk == false);
    CHECK(bus.mosi == false);

    /* Host inputs read LOW while IF_EN is low (wiring_table.csv). */
    CHECK(hal.pin_read(hal.ctx, NEU_PIN_RUN_OK) == false);
    CHECK(hal.pin_read(hal.ctx, NEU_PIN_DRDY1_N) == false);
    CHECK(hal.pin_read(hal.ctx, NEU_PIN_DRDY2_N) == false);

    /* Driving host outputs while IF_EN is low must NOT reach the board bus. */
    hal.pin_write(hal.ctx, NEU_PIN_PWDN_N, true);
    hal.pin_write(hal.ctx, NEU_PIN_START, true);
    hal.pin_write(hal.ctx, NEU_PIN_CS1_N, false);
    bus = sim_board_bus_state(&sim);
    CHECK(bus.cs1_n == true);
    CHECK(bus.pwdn_n == false);
    CHECK(bus.start == false);

    /* Preload safe state, raise IF_EN: board still ramping so RUN_OK is low. */
    hal.pin_write(hal.ctx, NEU_PIN_CS1_N, true);
    hal.pin_write(hal.ctx, NEU_PIN_CS2_N, true);
    hal.pin_write(hal.ctx, NEU_PIN_RESET_N, false);
    hal.pin_write(hal.ctx, NEU_PIN_PWDN_N, false);
    hal.pin_write(hal.ctx, NEU_PIN_START, false);
    hal.pin_write(hal.ctx, NEU_PIN_IF_EN, true);

    CHECK(hal.pin_read(hal.ctx, NEU_PIN_RUN_OK) == false);
    CHECK(sim_board_master_clk_running(&sim) == false);

    /* Advance 149 ms -> still low; +2 ms (151 ms total) -> RUN_OK rises and clock runs! */
    hal.delay_us(hal.ctx, 149000u);
    CHECK(hal.pin_read(hal.ctx, NEU_PIN_RUN_OK) == false);
    hal.delay_us(hal.ctx, 2000u);
    CHECK(hal.pin_read(hal.ctx, NEU_PIN_RUN_OK) == true);
    CHECK(sim_board_master_clk_running(&sim) == true);
    CHECK(hal.fault_latched(hal.ctx, NULL) == false);

    /* Controlled IF_EN drop must NOT latch a RUN_OK fault. */
    hal.pin_write(hal.ctx, NEU_PIN_IF_EN, false);
    CHECK(hal.pin_read(hal.ctx, NEU_PIN_RUN_OK) == false);
    CHECK(hal.fault_latched(hal.ctx, NULL) == false);
    CHECK(sim_board_violation_count(&sim) == 0u);
}

/* --------------------------------------------------------------------------
 * T02: Clean BENCH C3 / E3 / E5 / E6 bring-up on 2-board stack (0 violations)
 * -------------------------------------------------------------------------- */
static void test_clean_bench_c3_e3_stack(void) {
    sim_config_t cfg;
    sim_config_default(&cfg);
    sim_board_t sim;
    neu_hal_t hal;
    sim_board_init(&sim, &cfg);
    sim_board_hal(&sim, &hal);

    fw_clean_boot_to_sdatac(&sim, &hal);
    CHECK(sim_board_chip_vcap1_ready(&sim, 0u) == true);
    CHECK(sim_board_chip_vcap1_ready(&sim, 1u) == true);
    CHECK(sim_board_chip_in_rdatac(&sim, 0u) == false);
    CHECK(sim_board_chip_in_rdatac(&sim, 1u) == false);

    /* Read all 24 registers on both chips and verify exact SBAS499C reset values! */
    static const uint8_t expected_reset[SIM_NUM_REGS] = {
        0x3Du, 0x96u, 0xC0u, 0x60u, 0x00u,
        0x61u, 0x61u, 0x61u, 0x61u, 0x61u, 0x61u,
        0x00u, 0x00u, /* CH7SET/CH8SET on ADS1299-6: Table 11 fn 2, p. 44 */
        0x00u, 0x00u, 0x00u, 0x00u, 0x00u,
        0x00u, 0x00u,
        0x7Fu,        /* GPIO on base: 0111 (slot 01, PG_LOCAL=1, MARK=1), GPIOC=1111; SPEC A6b */
        0x00u, 0x00u, 0x00u
    };

    for (uint8_t chip = 0u; chip < 2u; chip++) {
        uint8_t regs[SIM_NUM_REGS];
        CHECK(fw_rreg(&hal, chip, 0x00u, regs, SIM_NUM_REGS, NEU_SAMPLE_FALLING_EDGE) == NEU_HAL_OK);
        CHECK((regs[SIM_REG_ID] & SIM_ADS1299_6_ID_MASK) == SIM_ADS1299_6_ID_VALUE);
        for (uint8_t r = 0u; r < SIM_NUM_REGS; r++) {
            uint8_t exp = expected_reset[r];
            if (r == SIM_REG_GPIO && chip == 1u) {
                exp = 0xBFu; /* Expansion: 1011 (slot 10, PG_LOCAL=1, MARK=1), GPIOC=1111; SPEC A6b */
            }
            CHECK(regs[r] == exp);
        }
        /* BENCH C4.2: verify ID also reads identically half a clock later. */
        uint8_t id2 = 0u;
        CHECK(fw_rreg(&hal, chip, SIM_REG_ID, &id2, 1u, NEU_SAMPLE_HALF_CLOCK_LATER) == NEU_HAL_OK);
        CHECK(id2 == regs[SIM_REG_ID]);
    }

    /* BENCH C3.6 + E3: CONFIG1=0x96, CONFIG3=0xE8, CH1SET=0x03 (MVDD, gain 1), wait 1 s. */
    for (uint8_t chip = 0u; chip < 2u; chip++) {
        CHECK(fw_wreg1(&hal, chip, SIM_REG_CONFIG1, 0x96u) == NEU_HAL_OK);
        CHECK(fw_wreg1(&hal, chip, SIM_REG_CONFIG3, 0xE8u) == NEU_HAL_OK);
        CHECK(fw_wreg1(&hal, chip, SIM_REG_CH1SET,  0x03u) == NEU_HAL_OK);
        CHECK(fw_wreg1(&hal, chip, SIM_REG_CH3SET,  0x03u) == NEU_HAL_OK); /* DVDD/4 */
        CHECK(fw_send_cmd(&hal, chip, SIM_CMD_RDATAC) == NEU_HAL_OK);
    }
    hal.delay_us(hal.ctx, 1000000u);

    /* BENCH C3.8: START high -> first DRDY at exact 32777 tCLK (SBAS499C Table 7, p. 35),
     * which is 1,280,313..1,280,352 host ticks (16.004 ms +/- 1 async tCLK phase),
     * then every 8192 tCLK = 4,000.000 us = 320,000 ticks exactly. */
    uint64_t t_start = hal.now_ticks(hal.ctx);
    uint64_t clk_start = sim.board_clk_cycles;
    hal.pin_write(hal.ctx, NEU_PIN_START, true);

    neu_edge_event_t ev1, ev2;
    CHECK(hal.capture_wait(hal.ctx, &ev1, 20000u) == true);
    CHECK(hal.capture_wait(hal.ctx, &ev2, 100u) == true);
    CHECK(ev1.ticks == ev2.ticks); /* Synchronized chips */
    CHECK(sim.board_clk_cycles - clk_start == 32777ULL);
    uint64_t settle_ticks = ev1.ticks - t_start;
    CHECK(settle_ticks >= 1280313ULL && settle_ticks <= 1280352ULL);

    /* Wait 3 us silence after DRDY before reading both chips (BENCH E6). */
    hal.delay_us(hal.ctx, 3u);

    uint8_t f0[SIM_FRAME_BYTES], f1[SIM_FRAME_BYTES];
    CHECK(fw_read_frame_rdatac(&hal, 0u, f0) == NEU_HAL_OK);
    CHECK(fw_read_frame_rdatac(&hal, 1u, f1) == NEU_HAL_OK);

    /* Verify status words: 0xC00007 (base 0111) and 0xC0000B (exp 1011); SPEC A6b. */
    CHECK(f0[0] == 0xC0u && f0[1] == 0x00u && f0[2] == 0x07u);
    CHECK(f1[0] == 0xC0u && f1[1] == 0x00u && f1[2] == 0x0Bu);

    /* Verify MVDD readings: CH1 = 0.5*5.0V = 2.5V, CH3 = 3.3V/4 = 0.825V. */
    int32_t exp_avdd = sim_voltage_to_code(2.5, 1u, 4.5);
    int32_t exp_dvdd = sim_voltage_to_code(3.3 / 4.0, 1u, 4.5);
    CHECK(sim_decode_i24_be(&f0[3]) == exp_avdd);
    CHECK(sim_decode_i24_be(&f1[3]) == exp_avdd);
    CHECK(sim_decode_i24_be(&f0[9]) == exp_dvdd);
    CHECK(sim_decode_i24_be(&f1[9]) == exp_dvdd);

    /* Verify next DRDY arrives at exact 4,000.000 us = 320,000 ticks later. */
    neu_edge_event_t ev3, ev4;
    CHECK(hal.capture_wait(hal.ctx, &ev3, 10000u) == true);
    CHECK(hal.capture_wait(hal.ctx, &ev4, 100u) == true);
    CHECK(ev3.ticks - ev1.ticks == 320000ULL);
    CHECK(ev4.ticks == ev3.ticks);

    CHECK(sim_board_violation_count(&sim) == 0u);
}

/* --------------------------------------------------------------------------
 * T03: Single-board SOLO mode (second board absent)
 * -------------------------------------------------------------------------- */
static void test_solo_board_without_expansion(void) {
    sim_config_t cfg;
    sim_config_default(&cfg);
    cfg.has_expansion = false;

    sim_board_t sim;
    neu_hal_t hal;
    sim_board_init(&sim, &cfg);
    sim_board_hal(&sim, &hal);

    fw_clean_boot_to_sdatac(&sim, &hal);

    /* Expansion DRDY2 stays LOW (R112 10k pulldown; wiring_table.csv). */
    CHECK(hal.pin_read(hal.ctx, NEU_PIN_DRDY2_N) == false);
    CHECK(hal.pin_read(hal.ctx, NEU_PIN_DRDY1_N) == true);

    /* Base responds with ID 0x3D. With CS2 low nobody drives MISO: it keeps the last level of the
     * base (ID ends with 1, LOFF with 0) until that has decayed. */
    static const struct { uint32_t decay_us, wait_us; uint8_t base_register, expected; } idle[] = {
        {0u, 0u, SIM_REG_ID, 0x00u},          {100u, 0u, SIM_REG_ID, 0xFFu},
        {100u, 200u, SIM_REG_ID, 0x00u},      {UINT32_MAX, 200000u, SIM_REG_ID, 0xFFu},
        {UINT32_MAX, 0u, SIM_REG_LOFF, 0x00u}, {10u, 0u, SIM_REG_ID, 0x00u},
    };
    for (size_t i = 0; i < sizeof(idle) / sizeof(idle[0]); i++) {
        sim.cfg.miso_decay_us = idle[i].decay_us;
        uint8_t id0 = 0u, base = 0u, id1 = 0xAAu;
        CHECK(fw_rreg(&hal, 0u, SIM_REG_ID, &id0, 1u, NEU_SAMPLE_FALLING_EDGE) == NEU_HAL_OK);
        CHECK((id0 & SIM_ADS1299_6_ID_MASK) == SIM_ADS1299_6_ID_VALUE);
        CHECK(fw_rreg(&hal, 0u, idle[i].base_register, &base, 1u, NEU_SAMPLE_HALF_CLOCK_LATER) == NEU_HAL_OK);
        if (idle[i].wait_us != 0u) {
            hal.delay_us(hal.ctx, idle[i].wait_us);
        }
        CHECK(fw_rreg(&hal, 1u, SIM_REG_ID, &id1, 1u, NEU_SAMPLE_FALLING_EDGE) == NEU_HAL_OK);
        CHECK(id1 == idle[i].expected);
    }

    /* Start conversions: only DRDY1 fires, never DRDY2. */
    CHECK(fw_wreg1(&hal, 0u, SIM_REG_CONFIG3, 0xE8u) == NEU_HAL_OK);
    CHECK(fw_send_cmd(&hal, 0u, SIM_CMD_RDATAC) == NEU_HAL_OK);
    hal.delay_us(hal.ctx, 200000u);
    hal.pin_write(hal.ctx, NEU_PIN_START, true);

    neu_edge_event_t ev;
    CHECK(hal.capture_wait(hal.ctx, &ev, 20000u) == true);
    CHECK(ev.source == NEU_EDGE_DRDY1_FALL);
    CHECK(hal.capture_pop(hal.ctx, &ev) == false);
    CHECK(sim_board_violation_count(&sim) == 0u);
}

/* --------------------------------------------------------------------------
 * T04: ADS1299 commands (RDATAC ignore, RESET cmd, STANDBY/WAKEUP, SINGLE_SHOT,
 *      STOP/tSDSU, GPIO input vs output)
 * -------------------------------------------------------------------------- */
static void test_ads1299_commands_and_modes(void) {
    sim_config_t cfg;
    sim_config_default(&cfg);
    cfg.has_expansion = false;
    sim_board_t sim;
    neu_hal_t hal;
    sim_board_init(&sim, &cfg);
    sim_board_hal(&sim, &hal);

    /* Boot to post-reset WITHOUT sending SDATAC yet (remains in RDATAC!). */
    hal.pin_write(hal.ctx, NEU_PIN_CS1_N, true);
    hal.pin_write(hal.ctx, NEU_PIN_CS2_N, true);
    hal.pin_write(hal.ctx, NEU_PIN_IF_EN, true);
    hal.pin_write(hal.ctx, NEU_PIN_PWDN_N, true);
    hal.pin_write(hal.ctx, NEU_PIN_RESET_N, true);
    hal.delay_us(hal.ctx, 10000000u);
    hal.pin_write(hal.ctx, NEU_PIN_RESET_N, false);
    hal.delay_us(hal.ctx, 10u);
    hal.pin_write(hal.ctx, NEU_PIN_RESET_N, true);
    hal.delay_us(hal.ctx, 50u);

    /* 1. RDATAC is default after reset; RREG and WREG must be ignored (SBAS499C p. 40-43). */
    CHECK(sim_board_chip_in_rdatac(&sim, 0u) == true);
    uint8_t id_ignored = 0xAAu;
    CHECK(fw_rreg(&hal, 0u, SIM_REG_ID, &id_ignored, 1u, NEU_SAMPLE_FALLING_EDGE) == NEU_HAL_OK);
    CHECK(id_ignored == 0x00u); /* Not 0x3D because RREG was ignored in RDATAC! */
    CHECK(fw_wreg1(&hal, 0u, SIM_REG_CONFIG3, 0xE8u) == NEU_HAL_OK);
    CHECK(sim_board_chip_reg(&sim, 0u, SIM_REG_CONFIG3) == 0x60u); /* Unchanged! */

    /* 2. SDATAC unlocks RREG/WREG. */
    CHECK(fw_send_cmd(&hal, 0u, SIM_CMD_SDATAC) == NEU_HAL_OK);
    CHECK(sim_board_chip_in_rdatac(&sim, 0u) == false);
    CHECK(fw_rreg(&hal, 0u, SIM_REG_ID, &id_ignored, 1u, NEU_SAMPLE_FALLING_EDGE) == NEU_HAL_OK);
    CHECK(id_ignored == 0x3Du);
    CHECK(fw_wreg1(&hal, 0u, SIM_REG_CONFIG3, 0xE8u) == NEU_HAL_OK);
    CHECK(sim_board_chip_reg(&sim, 0u, SIM_REG_CONFIG3) == 0xE8u);

    /* 3. GPIO input vs output behavior (SBAS499C Sec. 9.3.2.3, p. 27; Table 25, p. 58; SPEC A6b). */
    CHECK(fw_wreg1(&hal, 0u, SIM_REG_GPIO, 0xFFu) == NEU_HAL_OK); /* GPIOC=0xF (all inputs) */
    uint8_t gpio_val = 0u;
    CHECK(fw_rreg(&hal, 0u, SIM_REG_GPIO, &gpio_val, 1u, NEU_SAMPLE_FALLING_EDGE) == NEU_HAL_OK);
    CHECK(gpio_val == 0x7Fu); /* Writes to GPIOD ignored while inputs; healthy base 0111 read back */
    CHECK(sim_board_violation_count(&sim) == 0u);
    CHECK(fw_wreg1(&hal, 0u, SIM_REG_GPIO, 0x0Eu) == NEU_HAL_OK); /* GPIO1 output = 0 (violation on A0.8!) */
    CHECK(has_violation(&sim, SIM_VIOL_GPIO_OUTPUT));
    sim_board_violation_clear(&sim);
    CHECK(fw_rreg(&hal, 0u, SIM_REG_GPIO, &gpio_val, 1u, NEU_SAMPLE_FALLING_EDGE) == NEU_HAL_OK);
    CHECK(gpio_val == 0x6Eu); /* GPIO4:2=011 (in), GPIO1=0 (out) */

    /* 4. RESET command (0x06) restores defaults and re-enters RDATAC (SBAS499C p. 41). */
    CHECK(fw_send_cmd(&hal, 0u, SIM_CMD_RESET) == NEU_HAL_OK);
    hal.delay_us(hal.ctx, 50u); /* >= 18 tCLK (8.79 us) and >= 50 us contract */
    CHECK(sim_board_chip_in_rdatac(&sim, 0u) == true);
    CHECK(sim_board_chip_reg(&sim, 0u, SIM_REG_CONFIG3) == 0x60u);
    CHECK(sim_board_chip_reg(&sim, 0u, SIM_REG_GPIO) == 0x7Fu);

    /* 5. STANDBY and WAKEUP (SBAS499C Sec. 7.5 p. 10; Sec. 9.5.3.2-3 p. 40). */
    CHECK(fw_send_cmd(&hal, 0u, SIM_CMD_SDATAC) == NEU_HAL_OK);
    CHECK(fw_send_cmd(&hal, 0u, SIM_CMD_STANDBY) == NEU_HAL_OK);
    CHECK(fw_send_cmd(&hal, 0u, SIM_CMD_WAKEUP) == NEU_HAL_OK);
    hal.delay_us(hal.ctx, 35u); /* > 31.25 us (64 tCLK) standby wakeup */
    CHECK(fw_wreg1(&hal, 0u, SIM_REG_CONFIG3, 0xE8u) == NEU_HAL_OK);
    CHECK(sim_board_chip_reg(&sim, 0u, SIM_REG_CONFIG3) == 0xE8u);

    /* 6. Single-shot mode (CONFIG4 = 0x08; SBAS499C Sec. 9.4.6, p. 37). */
    hal.capture_arm(hal.ctx, (1u << NEU_EDGE_DRDY1_FALL));
    CHECK(fw_wreg1(&hal, 0u, SIM_REG_CONFIG4, 0x08u) == NEU_HAL_OK);
    CHECK(fw_send_cmd(&hal, 0u, SIM_CMD_START) == NEU_HAL_OK);
    neu_edge_event_t ev;
    CHECK(hal.capture_wait(hal.ctx, &ev, 20000u) == true);
    CHECK(ev.source == NEU_EDGE_DRDY1_FALL);
    /* No second DRDY in single-shot mode even after 10 ms! */
    CHECK(hal.capture_wait(hal.ctx, &ev, 10000u) == false);

    /* 7. Continuous mode START/STOP command and tSDSU (16 tCLK; SBAS499C Table 8, p. 37). */
    CHECK(fw_wreg1(&hal, 0u, SIM_REG_CONFIG4, 0x00u) == NEU_HAL_OK);
    CHECK(fw_send_cmd(&hal, 0u, SIM_CMD_START) == NEU_HAL_OK);
    CHECK(hal.capture_wait(hal.ctx, &ev, 20000u) == true); /* Sample 0 */
    hal.delay_us(hal.ctx, 100u); /* Well before next DRDY (> 16 tCLK tSDSU) */
    CHECK(fw_send_cmd(&hal, 0u, SIM_CMD_STOP) == NEU_HAL_OK);
    /* Current conversion (sample 1) still completes, then halts! */
    CHECK(hal.capture_wait(hal.ctx, &ev, 10000u) == true);
    CHECK(hal.capture_wait(hal.ctx, &ev, 10000u) == false);

    /* Now test STOP within < 16 tCLK (7.8 us) before DRDY: completes current + 1 extra! */
    hal.pin_write(hal.ctx, NEU_PIN_START, true);
    CHECK(hal.capture_wait(hal.ctx, &ev, 20000u) == true); /* Sample 0 */
    /* Wait 3995 us (5 us = ~10.2 tCLK < 16 tCLK before sample 1 DRDY), then drop START. */
    hal.delay_us(hal.ctx, 3995u);
    hal.pin_write(hal.ctx, NEU_PIN_START, false);
    CHECK(hal.capture_wait(hal.ctx, &ev, 1000u) == true);  /* Sample 1 completes */
    CHECK(hal.capture_wait(hal.ctx, &ev, 10000u) == true); /* Extra sample 2 completes per Table 8 */
    CHECK(hal.capture_wait(hal.ctx, &ev, 10000u) == false);/* Then halted */

    CHECK(sim_board_violation_count(&sim) == 0u);

    /* 8. Verify ALL 7 data rates' tSETTLE (Table 7, p. 35) and tDR (Table 13, p. 46). */
    static const uint64_t exp_settle[7] = { 521u, 1033u, 2057u, 4105u, 8201u, 16393u, 32777u };
    static const uint64_t exp_tdr[7]    = { 128u,  256u,  512u, 1024u, 2048u,  4096u,  8192u };
    for (uint8_t dr = 0u; dr < 7u; dr++) {
        CHECK(fw_wreg1(&hal, 0u, SIM_REG_CONFIG1, (uint8_t)(0x90u | dr)) == NEU_HAL_OK);
        uint64_t c0 = sim.board_clk_cycles;
        hal.pin_write(hal.ctx, NEU_PIN_START, true);
        CHECK(hal.capture_wait(hal.ctx, &ev, 25000u) == true);
        uint64_t c1 = sim.board_clk_cycles;
        CHECK(c1 - c0 == exp_settle[dr]);
        CHECK(hal.capture_wait(hal.ctx, &ev, 25000u) == true);
        uint64_t c2 = sim.board_clk_cycles;
        CHECK(c2 - c1 == exp_tdr[dr]);
        hal.pin_write(hal.ctx, NEU_PIN_START, false);
        hal.delay_us(hal.ctx, 5000u);
        while (hal.capture_pop(hal.ctx, &ev)) {}
    }

    /* 9. Verify tSDECODE = 4 tCLK (SBAS499C Sec. 9.5.3.1, p. 40): pause master clock
     *    for 6.5 us starting 1 us after byte 0 finishes (at +9 us..+15.5 us) so only
     *    ~1.5 us (~3 tCLK < 4 tCLK) elapses between byte 0 and byte 1 ->
     *    chip ignores 2nd command and rule checker records SIM_VIOL_CMD_DECODE_VIOLATION. */
    sim_board_violation_clear(&sim);
    sim_fault_t f_pause = {
        .at_ticks = hal.now_ticks(hal.ctx) + 9u * NEU_TICKS_PER_US,
        .duration_ticks = 6u * NEU_TICKS_PER_US + 40u, /* 6.5 us -> 1.5 us (~3 tCLK) left */
        .kind = SIM_FAULT_CLK_STOP
    };
    CHECK(sim_board_schedule_fault(&sim, &f_pause));
    uint8_t two_cmds[2] = { SIM_CMD_WAKEUP, SIM_CMD_RDATAC };
    uint8_t rx2[2] = { 0u, 0u };
    hal.pin_write(hal.ctx, NEU_PIN_CS1_N, false);
    CHECK(hal.spi_transfer(hal.ctx, two_cmds, rx2, 2u, NEU_SAMPLE_FALLING_EDGE) == NEU_HAL_OK);
    hal.delay_us(hal.ctx, 3u);
    hal.pin_write(hal.ctx, NEU_PIN_CS1_N, true);
    CHECK(has_violation(&sim, SIM_VIOL_CMD_DECODE_VIOLATION));
    CHECK(sim_board_chip_in_rdatac(&sim, 0u) == false); /* RDATAC was ignored! */
}

/* --------------------------------------------------------------------------
 * T05: DRDY dynamics (SCLK clears DRDY even with CS high, 4 tCLK unread pulse)
 *      and data changing while it is read (RDATAC torn vs RDATA safe)
 * -------------------------------------------------------------------------- */
static void test_drdy_dynamics_and_mid_read_update(void) {
    sim_config_t cfg;
    sim_config_default(&cfg);
    sim_board_t sim;
    neu_hal_t hal;
    sim_board_init(&sim, &cfg);
    sim_board_hal(&sim, &hal);

    /* Configure deterministic ramp on chip 0 ch 0 so sample N != sample N+1! */
    sim_signal_cfg_t ramp;
    memset(&ramp, 0, sizeof(ramp));
    ramp.mode = SIM_SIG_RAMP_CODE;
    ramp.base_code = 0x100000;
    ramp.step_code = 0x010000;
    CHECK(sim_board_set_signal(&sim, 0u, 0u, &ramp) == true);

    fw_clean_boot_to_sdatac(&sim, &hal);
    for (uint8_t chip = 0u; chip < 2u; chip++) {
        CHECK(fw_wreg1(&hal, chip, SIM_REG_CONFIG3, 0xE8u) == NEU_HAL_OK);
        CHECK(fw_wreg1(&hal, chip, SIM_REG_CH1SET,  0x00u) == NEU_HAL_OK); /* Normal, gain 1 */
        CHECK(fw_send_cmd(&hal, chip, SIM_CMD_RDATAC) == NEU_HAL_OK);
    }
    hal.delay_us(hal.ctx, 200000u);
    hal.pin_write(hal.ctx, NEU_PIN_START, true);

    /* Wait for sample 0 DRDY on both chips. */
    neu_edge_event_t ev1, ev2;
    CHECK(hal.capture_wait(hal.ctx, &ev1, 20000u) == true);
    CHECK(hal.capture_wait(hal.ctx, &ev2, 100u) == true);
    CHECK(hal.pin_read(hal.ctx, NEU_PIN_DRDY1_N) == false);
    CHECK(hal.pin_read(hal.ctx, NEU_PIN_DRDY2_N) == false);

    /* 1. Reading chip 0 clocks shared SCLK -> BOTH DRDY1 and DRDY2 go HIGH on 1st SCLK
     *    falling edge, even though CS2 is high (SBAS499C Sec. 9.5.2.1, p. 38)! */
    hal.delay_us(hal.ctx, 3u);
    uint8_t f0[SIM_FRAME_BYTES];
    CHECK(fw_read_frame_rdatac(&hal, 0u, f0) == NEU_HAL_OK);
    CHECK(hal.pin_read(hal.ctx, NEU_PIN_DRDY1_N) == true);
    CHECK(hal.pin_read(hal.ctx, NEU_PIN_DRDY2_N) == true);
    CHECK(sim_decode_i24_be(&f0[3]) == 0x100000);

    /* 2. Do NOT read sample 1: verify DRDY stays low until 4 tCLK (1.953 us) before
     *    sample 2, rises high for 4 tCLK, then falls again (SBAS499C Sec. 9.4.1.1, p. 34). */
    CHECK(hal.capture_wait(hal.ctx, &ev1, 10000u) == true); /* Sample 1 DRDY */
    CHECK(hal.capture_wait(hal.ctx, &ev2, 100u) == true);
    CHECK(hal.pin_read(hal.ctx, NEU_PIN_DRDY1_N) == false);
    hal.delay_us(hal.ctx, 3997u); /* 3 us before sample 2 -> still low */
    CHECK(hal.pin_read(hal.ctx, NEU_PIN_DRDY1_N) == false);
    hal.delay_us(hal.ctx, 2u); /* 1 us before sample 2 -> inside 4 tCLK tUPDATE pulse -> HIGH! */
    CHECK(hal.pin_read(hal.ctx, NEU_PIN_DRDY1_N) == true);
    CHECK(hal.capture_wait(hal.ctx, &ev1, 100u) == true); /* Sample 2 DRDY falls cleanly */
    CHECK(hal.capture_wait(hal.ctx, &ev2, 100u) == true);
    CHECK(sim_board_violation_count(&sim) == 0u);

    /* 3. RDATAC mid-read data overwrite ("data changing while it is read"):
     *    Start 21-byte read (168 us) just 48 us before sample 3 DRDY!
     *    Bytes 0..5 come from sample 2 (ch1 = 0x120000); then DRDY fires mid-read and
     *    parallel-loads sample 3, so byte 6 becomes status byte 0xC0 of sample 3! */
    hal.delay_us(hal.ctx, 3952u); /* 48 us before sample 3 */
    uint8_t torn[SIM_FRAME_BYTES];
    CHECK(fw_read_frame_rdatac(&hal, 0u, torn) == NEU_HAL_OK);
    CHECK(sim_decode_i24_be(&torn[3]) == 0x120000); /* Bytes 3..5 came from sample 2 */
    CHECK(torn[6] == 0xC0u && torn[7] == 0x00u && torn[8] == 0x07u); /* Reloaded status of sample 3! */
    CHECK(sim_decode_i24_be(&torn[9]) == 0x130000); /* Sample 3's ch1 shifted right after status! */
    CHECK(has_violation(&sim, SIM_VIOL_PAUSE_BEFORE_DRDY)); /* Rule checker caught the overlap too! */
    sim_board_violation_clear(&sim);

    /* Drain sample 3 events. */
    while (hal.capture_pop(hal.ctx, &ev1)) {}

    /* 4. RDATA overlap safety (SBAS499C Sec. 9.4.4.1, p. 35; Sec. 9.5.3.9, p. 42):
     *    Switch to SDATAC, wait for sample 4, then issue RDATA 48 us before sample 5 ->
     *    RDATA snapshot must NOT be corrupted by sample 5 DRDY! */
    CHECK(fw_send_cmd(&hal, 0u, SIM_CMD_SDATAC) == NEU_HAL_OK);
    CHECK(hal.capture_wait(hal.ctx, &ev1, 10000u) == true); /* Sample 4 */
    while (hal.capture_pop(hal.ctx, &ev2)) {}
    hal.delay_us(hal.ctx, 3952u); /* 48 us before sample 5 */
    uint8_t safe_frame[SIM_FRAME_BYTES];
    CHECK(fw_read_frame_rdata(&hal, 0u, safe_frame) == NEU_HAL_OK);
    CHECK(safe_frame[0] == 0xC0u && safe_frame[1] == 0x00u && safe_frame[2] == 0x07u);
    CHECK(sim_decode_i24_be(&safe_frame[3]) == 0x140000); /* Sample 4 intact! */
    CHECK(sim_decode_i24_be(&safe_frame[6]) == 0);        /* Ch2 (shorted 0x61) intact, not torn! */
    /* Next RDATA (after sample 5) now returns sample 5! */
    hal.delay_us(hal.ctx, 50u);
    CHECK(fw_read_frame_rdata(&hal, 0u, safe_frame) == NEU_HAL_OK);
    CHECK(sim_decode_i24_be(&safe_frame[3]) == 0x150000);

    /* 5. DAISY_EN=0 (0x96) shifts 0x00 beyond 21 bytes; DAISY_EN=1 (0xD6) repeats frame. */
    sim_board_violation_clear(&sim);
    CHECK(fw_send_cmd(&hal, 0u, SIM_CMD_RDATAC) == NEU_HAL_OK);
    while (hal.capture_pop(hal.ctx, &ev1)) {}
    CHECK(hal.capture_wait(hal.ctx, &ev1, 10000u) == true);
    hal.delay_us(hal.ctx, 3u);
    uint8_t tx24[24], rx24[24];
    memset(tx24, 0, sizeof(tx24));
    hal.pin_write(hal.ctx, NEU_PIN_CS1_N, false);
    CHECK(hal.spi_transfer(hal.ctx, tx24, rx24, 24u, NEU_SAMPLE_FALLING_EDGE) == NEU_HAL_OK);
    hal.delay_us(hal.ctx, 3u);
    hal.pin_write(hal.ctx, NEU_PIN_CS1_N, true);
    hal.delay_us(hal.ctx, 2u);
    CHECK(rx24[0] == 0xC0u);
    CHECK(rx24[21] == 0x00u && rx24[22] == 0x00u && rx24[23] == 0x00u); /* DAISY_IN = 0 */
    CHECK(has_violation(&sim, SIM_VIOL_SPI_TOO_LONG));

    sim_board_violation_clear(&sim);
    CHECK(fw_send_cmd(&hal, 0u, SIM_CMD_SDATAC) == NEU_HAL_OK);
    CHECK(fw_wreg1(&hal, 0u, SIM_REG_CONFIG1, 0xD6u) == NEU_HAL_OK); /* DAISY_EN=1 (multiple readback) */
    CHECK(has_violation(&sim, SIM_VIOL_REG_FORBIDDEN));
    CHECK(fw_send_cmd(&hal, 0u, SIM_CMD_RDATAC) == NEU_HAL_OK);
    while (hal.capture_pop(hal.ctx, &ev1)) {}
    CHECK(hal.capture_wait(hal.ctx, &ev1, 20000u) == true);
    hal.delay_us(hal.ctx, 3u);
    hal.pin_write(hal.ctx, NEU_PIN_CS1_N, false);
    CHECK(hal.spi_transfer(hal.ctx, tx24, rx24, 24u, NEU_SAMPLE_FALLING_EDGE) == NEU_HAL_OK);
    hal.delay_us(hal.ctx, 3u);
    hal.pin_write(hal.ctx, NEU_PIN_CS1_N, true);
    CHECK(rx24[21] == 0xC0u && rx24[22] == 0x00u && rx24[23] == 0x07u); /* Repeated status! */
}

/* --------------------------------------------------------------------------
 * T06: Known input signals (normal sine/clipping, shorted, PD, test signal,
 *      MVDD supply, temperature sensor, VREF settling)
 * -------------------------------------------------------------------------- */
static void test_known_signals_and_internal_monitors(void) {
    sim_config_t cfg;
    sim_config_default(&cfg);
    cfg.has_expansion = false;
    cfg.avdd_v[0] = 5.02;
    cfg.dvdd_v[0] = 3.28;
    cfg.temp_c[0] = 40.0; /* 0.1453 + 0.000490 * 15 = 0.15265 V */

    sim_board_t sim;
    neu_hal_t hal;
    sim_board_init(&sim, &cfg);
    sim_board_hal(&sim, &hal);

    /* Ch0: 10 mV DC + 20 mV 10 Hz sine; Ch1: +1.0 V (clips at gain 12!). */
    sim_signal_cfg_t s0 = { .mode = SIM_SIG_DC_SINE, .dc_v = 0.010, .amp_v = 0.020, .freq_hz = 10.0, .phase_rad = 0.25 };
    sim_signal_cfg_t s1 = { .mode = SIM_SIG_DC_SINE, .dc_v = 1.0,   .amp_v = 0.0,   .freq_hz = 0.0,  .phase_rad = 0.0 };
    CHECK(sim_board_set_signal(&sim, 0u, 0u, &s0));
    CHECK(sim_board_set_signal(&sim, 0u, 1u, &s1));

    fw_clean_boot_to_sdatac(&sim, &hal);
    CHECK(fw_wreg1(&hal, 0u, SIM_REG_CONFIG1, 0x96u) == NEU_HAL_OK);
    /* CONFIG2 = 0xD3: INT_CAL=1, CAL_AMP=0 (1x = -1.875 mV), CAL_FREQ=11 (DC). */
    CHECK(fw_wreg1(&hal, 0u, SIM_REG_CONFIG2, 0xD3u) == NEU_HAL_OK);
    CHECK(fw_wreg1(&hal, 0u, SIM_REG_CONFIG3, 0xE8u) == NEU_HAL_OK);

    /* Configure all 6 channels to exercise every MUX mode at once:
     * CH1 (0): Normal, gain 12 (0x50)
     * CH2 (1): Normal, gain 12 (0x50) -> +1.0 V clips to +0x7FFFFF
     * CH3 (2): MVDD (DVDD/4), gain 1 (0x03)
     * CH4 (3): Temperature sensor, gain 1 (0x04)
     * CH5 (4): Test signal (DC -1.875 mV), gain 12 (0x55)
     * CH6 (5): Powered down (0x81) -> 0x000000 */
    CHECK(fw_wreg1(&hal, 0u, SIM_REG_CH1SET, 0x50u) == NEU_HAL_OK);
    CHECK(fw_wreg1(&hal, 0u, SIM_REG_CH2SET, 0x50u) == NEU_HAL_OK);
    CHECK(fw_wreg1(&hal, 0u, SIM_REG_CH3SET, 0x03u) == NEU_HAL_OK);
    CHECK(fw_wreg1(&hal, 0u, SIM_REG_CH4SET, 0x04u) == NEU_HAL_OK);
    CHECK(fw_wreg1(&hal, 0u, SIM_REG_CH5SET, 0x55u) == NEU_HAL_OK);
    CHECK(fw_wreg1(&hal, 0u, SIM_REG_CH6SET, 0x81u) == NEU_HAL_OK);
    CHECK(fw_send_cmd(&hal, 0u, SIM_CMD_RDATAC) == NEU_HAL_OK);
    hal.delay_us(hal.ctx, 200000u); /* > 150 ms VREF settle */

    hal.pin_write(hal.ctx, NEU_PIN_START, true);
    neu_edge_event_t ev;
    CHECK(hal.capture_wait(hal.ctx, &ev, 20000u) == true);
    uint64_t sample0_clk = sim.board_clk_cycles;

    hal.delay_us(hal.ctx, 3u);
    uint8_t frame[SIM_FRAME_BYTES];
    CHECK(fw_read_frame_rdatac(&hal, 0u, frame) == NEU_HAL_OK);

    for (uint8_t ch = 0u; ch < SIM_NUM_CHANNELS; ch++) {
        int32_t got = sim_decode_i24_be(&frame[3u + ch * 3u]);
        int32_t exp = sim_expected_channel_code(&sim, 0u, ch, 0u, sample0_clk);
        CHECK(got == exp);
    }
    /* Explicit spot checks against hand-calculated SBAS499C formulas: */
    CHECK(sim_decode_i24_be(&frame[6])  == 8388607); /* +FS clip */
    CHECK(sim_decode_i24_be(&frame[9])  == sim_voltage_to_code(3.28 / 4.0, 1u, 4.5));
    CHECK(sim_decode_i24_be(&frame[12]) == sim_voltage_to_code(0.15265, 1u, 4.5));
    CHECK(sim_decode_i24_be(&frame[15]) == sim_voltage_to_code(-4.5 / 2400.0, 12u, 4.5));
    CHECK(sim_decode_i24_be(&frame[18]) == 0); /* Powered-down CH6 */

    /* Test square-wave test signal at fCLK / 2^20 (toggles every 64 samples at 250 SPS)
     * and 2x amplitude (-3.75 mV / +3.75 mV): CONFIG2 = 0xD5. */
    hal.pin_write(hal.ctx, NEU_PIN_START, false);
    hal.delay_us(hal.ctx, 5000u);
    while (hal.capture_pop(hal.ctx, &ev)) {}
    CHECK(fw_send_cmd(&hal, 0u, SIM_CMD_SDATAC) == NEU_HAL_OK);
    CHECK(fw_wreg1(&hal, 0u, SIM_REG_CONFIG2, 0xD5u) == NEU_HAL_OK); /* INT_CAL=1, 2x, fCLK/2^20 */
    CHECK(fw_wreg1(&hal, 0u, SIM_REG_CH1SET,  0x01u) == NEU_HAL_OK); /* Shorted */
    CHECK(fw_send_cmd(&hal, 0u, SIM_CMD_RDATAC) == NEU_HAL_OK);
    hal.pin_write(hal.ctx, NEU_PIN_START, true);

    int32_t pos_code = sim_voltage_to_code( 2.0 * 4.5 / 2400.0, 12u, 4.5);
    int32_t neg_code = sim_voltage_to_code(-2.0 * 4.5 / 2400.0, 12u, 4.5);
    bool saw_pos = false, saw_neg = false;
    for (int k = 0; k < 100; k++) {
        CHECK(hal.capture_wait(hal.ctx, &ev, 25000u) == true);
        hal.delay_us(hal.ctx, 3u);
        CHECK(fw_read_frame_rdatac(&hal, 0u, frame) == NEU_HAL_OK);
        CHECK(sim_decode_i24_be(&frame[3]) == 0); /* Shorted CH1 always 0 */
        int32_t tcode = sim_decode_i24_be(&frame[15]); /* CH5 test signal */
        CHECK(tcode == pos_code || tcode == neg_code);
        if (tcode == pos_code) saw_pos = true;
        if (tcode == neg_code) saw_neg = true;
    }
    CHECK(saw_pos && saw_neg);
    CHECK(sim_board_violation_count(&sim) == 0u);
}

/* --------------------------------------------------------------------------
 * T07: Adjustable clocks in ppm & 64-bit tick wrap over UINT32_MAX
 * -------------------------------------------------------------------------- */
static void test_clock_ppm_and_tick_wrap(void) {
    sim_config_t cfg;
    sim_config_default(&cfg);
    cfg.has_expansion = false;
    cfg.host_clk_ppm  =  50;  /* Controller +50 ppm faster */
    cfg.board_clk_ppm = -100; /* Board oscillator -100 ppm slower */
    cfg.initial_ticks = 0xFFFF0000ULL; /* Crosses UINT32_MAX during boot/sampling! */
    cfg.vcap1_charge_us = 1000u; /* Shorten for quick wrap positioning */

    sim_board_t sim;
    neu_hal_t hal;
    sim_board_init(&sim, &cfg);
    sim_board_hal(&sim, &hal);

    hal.pin_write(hal.ctx, NEU_PIN_CS1_N, true);
    hal.pin_write(hal.ctx, NEU_PIN_CS2_N, true);
    hal.capture_arm(hal.ctx, (1u << NEU_EDGE_DRDY1_FALL));
    hal.pin_write(hal.ctx, NEU_PIN_IF_EN, true);
    hal.pin_write(hal.ctx, NEU_PIN_PWDN_N, true);
    hal.pin_write(hal.ctx, NEU_PIN_RESET_N, true);
    hal.delay_us(hal.ctx, 150000u); /* > tPOR (128 ms) and VCAP1 */
    hal.pin_write(hal.ctx, NEU_PIN_RESET_N, false);
    hal.delay_us(hal.ctx, 10u);
    hal.pin_write(hal.ctx, NEU_PIN_RESET_N, true);
    hal.delay_us(hal.ctx, 50u);

    hal.pin_write(hal.ctx, NEU_PIN_START, true);
    neu_edge_event_t first, prev, cur;
    CHECK(hal.capture_wait(hal.ctx, &first, 25000u) == true);
    CHECK(first.ticks > 0x100000000ULL); /* Safely crossed 32-bit boundary */
    prev = first;

    /* Run 1,000 samples (4 s simulated) and verify exact zero-drift ppm ratio!
     * Expected 1000-sample span:
     *   1000 * 320000 * (1000050 / 999900) = 320,048,004.800... ticks. */
    for (int i = 0; i < 1000; i++) {
        CHECK(hal.capture_wait(hal.ctx, &cur, 10000u) == true);
        uint64_t dt = cur.ticks - prev.ticks;
        CHECK(dt == 320048ULL || dt == 320049ULL);
        prev = cur;
    }
    uint64_t span = prev.ticks - first.ticks;
    CHECK(span >= 320048004ULL && span <= 320048006ULL);
    CHECK(sim_board_violation_count(&sim) == 0u);
}

/* --------------------------------------------------------------------------
 * T08: All 15 Fault Injection Scenarios
 * -------------------------------------------------------------------------- */
static void test_all_faults(void) {
    /* --- Part A: Supply failures (BENCH C6/F2 base, F1 expansion, F5 wire, bounce) --- */
    {
        sim_config_t cfg;
        sim_config_default(&cfg);
        sim_board_t sim;
        neu_hal_t hal;
        sim_board_init(&sim, &cfg);
        sim_board_hal(&sim, &hal);

        fw_clean_boot_to_sdatac(&sim, &hal);
        hal.pin_write(hal.ctx, NEU_PIN_START, true);
        neu_edge_event_t ev;
        CHECK(hal.capture_wait(hal.ctx, &ev, 20000u) == true);
        while (hal.capture_pop(hal.ctx, &ev)) {}

        /* F2: Base TP8 pulled low for 5 ms. Base TP9 low, exp TP9 stays HIGH! */
        uint64_t t_fault = hal.now_ticks(hal.ctx) + 100u * NEU_TICKS_PER_US;
        sim_fault_t f = {
            .at_ticks = t_fault,
            .duration_ticks = 5000u * NEU_TICKS_PER_US,
            .kind = SIM_FAULT_SUPPLY_FAIL_BASE
        };
        CHECK(sim_board_schedule_fault(&sim, &f));

        CHECK(hal.capture_wait(hal.ctx, &ev, 1000u) == true);
        CHECK(ev.source == NEU_EDGE_RUN_OK_FALL);
        CHECK(ev.ticks == t_fault + cfg.run_ok_fall_delay_us * NEU_TICKS_PER_US);
        CHECK(ev.ticks - t_fault <= 10u * NEU_TICKS_PER_US); /* BENCH C6/F2 <= 10 us */
        CHECK(sim_board_master_clk_running(&sim) == false);  /* Stopped within 1 us <= 5 us */
        CHECK(sim_board_module_ok(&sim, 0u) == false);       /* Base TP9 low */
        CHECK(sim_board_module_ok(&sim, 1u) == true);        /* Exp TP9 stays HIGH (BENCH F2!) */

        uint64_t latch_t = 0u;
        CHECK(hal.fault_latched(hal.ctx, &latch_t) == true);
        CHECK(latch_t == ev.ticks);
        CHECK(hal.pin_read(hal.ctx, NEU_PIN_IF_EN) == false);
        CHECK(hal.pin_read(hal.ctx, NEU_PIN_START) == false);

        /* pin_write(IF_EN, true) must be refused while fault_latched is set! */
        hal.pin_write(hal.ctx, NEU_PIN_IF_EN, true);
        CHECK(hal.pin_read(hal.ctx, NEU_PIN_IF_EN) == false);
        CHECK(has_violation(&sim, SIM_VIOL_IF_EN_WHILE_FAULT));
        sim_board_violation_clear(&sim);

        /* Clear fault, wait for 5 ms fault end, verify U10 20 ms release delay! */
        hal.fault_clear(hal.ctx);
        hal.pin_write(hal.ctx, NEU_PIN_RESET_N, false);
        hal.pin_write(hal.ctx, NEU_PIN_PWDN_N, false);
        hal.pin_write(hal.ctx, NEU_PIN_IF_EN, true);
        hal.delay_us(hal.ctx, 15000u); /* 5 ms fault + 10 ms into 20 ms release -> still LOW */
        CHECK(sim_board_module_ok(&sim, 0u) == true);
        CHECK(hal.pin_read(hal.ctx, NEU_PIN_RUN_OK) == false);
        hal.delay_us(hal.ctx, 12000u); /* Past 20 ms release delay -> HIGH again! */
        CHECK(hal.pin_read(hal.ctx, NEU_PIN_RUN_OK) == true);

        /* F1: Expansion TP8 pulled low -> BOTH TP9 low, clock stops, RUN_OK falls! */
        uint64_t t_f1 = hal.now_ticks(hal.ctx) + 50u * NEU_TICKS_PER_US;
        sim_fault_t f1 = {
            .at_ticks = t_f1,
            .duration_ticks = 1000u * NEU_TICKS_PER_US,
            .kind = SIM_FAULT_SUPPLY_FAIL_EXP
        };
        CHECK(sim_board_schedule_fault(&sim, &f1));
        CHECK(hal.capture_wait(hal.ctx, &ev, 1000u) == true);
        CHECK(ev.source == NEU_EDGE_RUN_OK_FALL);
        CHECK(sim_board_module_ok(&sim, 0u) == false);
        CHECK(sim_board_module_ok(&sim, 1u) == false); /* BOTH TP9 low (BENCH F1!) */
        CHECK(sim_board_master_clk_running(&sim) == false);

        /* Recover and test F5: RUN_OK wire open (clock stays running, HOST_RUN_OK falls). */
        hal.delay_us(hal.ctx, 30000u);
        hal.fault_clear(hal.ctx);
        hal.pin_write(hal.ctx, NEU_PIN_IF_EN, true);
        CHECK(hal.pin_read(hal.ctx, NEU_PIN_RUN_OK) == true);

        sim_fault_t f5 = {
            .at_ticks = hal.now_ticks(hal.ctx) + 20u * NEU_TICKS_PER_US,
            .duration_ticks = 500u * NEU_TICKS_PER_US,
            .kind = SIM_FAULT_RUN_OK_WIRE_OPEN
        };
        CHECK(sim_board_schedule_fault(&sim, &f5));
        CHECK(hal.capture_wait(hal.ctx, &ev, 500u) == true);
        CHECK(ev.source == NEU_EDGE_RUN_OK_FALL);
        CHECK(sim_board_master_clk_running(&sim) == true); /* Clock still runs on F5! */

        /* Recover and test RUN_OK bounce during C3.2 stability window. */
        hal.delay_us(hal.ctx, 1000u);
        hal.fault_clear(hal.ctx);
        hal.pin_write(hal.ctx, NEU_PIN_IF_EN, true);
        sim_fault_t fb = {
            .at_ticks = hal.now_ticks(hal.ctx) + 1000u * NEU_TICKS_PER_US,
            .kind = SIM_FAULT_RUN_OK_BOUNCE,
            .param_u32 = 3u,
            .param_ticks = 50u * NEU_TICKS_PER_US,
            .param2_ticks = 50u * NEU_TICKS_PER_US
        };
        CHECK(sim_board_schedule_fault(&sim, &fb));
        CHECK(hal.capture_wait(hal.ctx, &ev, 5000u) == true);
        CHECK(ev.source == NEU_EDGE_RUN_OK_FALL);
        CHECK(hal.fault_latched(hal.ctx, NULL) == true);
    }

    /* --- Part B: Clock stop, +1 pulse, -1 pulse, DRDY missing/doubled/late/skewed --- */
    {
        sim_config_t cfg;
        sim_config_default(&cfg);
        sim_board_t sim;
        neu_hal_t hal;
        sim_board_init(&sim, &cfg);
        sim_board_hal(&sim, &hal);

        fw_clean_boot_to_sdatac(&sim, &hal);
        for (uint8_t c = 0u; c < 2u; c++) {
            CHECK(fw_wreg1(&hal, c, SIM_REG_CONFIG3, 0xE8u) == NEU_HAL_OK);
            CHECK(fw_send_cmd(&hal, c, SIM_CMD_RDATAC) == NEU_HAL_OK);
        }
        hal.delay_us(hal.ctx, 200000u);
        hal.pin_write(hal.ctx, NEU_PIN_START, true);

        neu_edge_event_t e1, e2;
        CHECK(hal.capture_wait(hal.ctx, &e1, 20000u) == true);
        CHECK(hal.capture_wait(hal.ctx, &e2, 100u) == true);
        uint64_t t_prev = e1.ticks;

        /* 1. Clock add 1 pulse -> period shorter by 1 tCLK (~39 ticks = 0.488 us; BENCH C4.3). */
        sim_fault_t f_add = {
            .at_ticks = t_prev + 1000u * NEU_TICKS_PER_US,
            .kind = SIM_FAULT_CLK_ADD_PULSE,
            .param_u32 = 1u
        };
        CHECK(sim_board_schedule_fault(&sim, &f_add));
        CHECK(hal.capture_wait(hal.ctx, &e1, 10000u) == true);
        CHECK(hal.capture_wait(hal.ctx, &e2, 100u) == true);
        uint64_t dt_short = e1.ticks - t_prev;
        CHECK(dt_short == 319961ULL || dt_short == 319960ULL); /* 320000 - 39.0625 */
        t_prev = e1.ticks;

        /* 2. Clock drop 1 pulse -> period longer by 1 tCLK (~39 ticks = 0.488 us). */
        sim_fault_t f_drop = {
            .at_ticks = t_prev + 1000u * NEU_TICKS_PER_US,
            .kind = SIM_FAULT_CLK_DROP_PULSE,
            .param_u32 = 1u
        };
        CHECK(sim_board_schedule_fault(&sim, &f_drop));
        CHECK(hal.capture_wait(hal.ctx, &e1, 10000u) == true);
        CHECK(hal.capture_wait(hal.ctx, &e2, 100u) == true);
        uint64_t dt_long = e1.ticks - t_prev;
        CHECK(dt_long == 320039ULL || dt_long == 320040ULL); /* 320000 + 39.0625 */
        t_prev = e1.ticks;

        /* 3. Clock stop for 2 ms -> next DRDY delayed by exactly 2 ms! */
        sim_fault_t f_stop = {
            .at_ticks = t_prev + 500u * NEU_TICKS_PER_US,
            .duration_ticks = 2000u * NEU_TICKS_PER_US,
            .kind = SIM_FAULT_CLK_STOP
        };
        CHECK(sim_board_schedule_fault(&sim, &f_stop));
        CHECK(hal.capture_wait(hal.ctx, &e1, 10000u) == true);
        CHECK(hal.capture_wait(hal.ctx, &e2, 100u) == true);
        CHECK(e1.ticks - t_prev == 480000ULL); /* 4 ms + 2 ms = 6 ms */
        t_prev = e1.ticks;

        /* 4. DRDY missing on chip 1 -> only DRDY1 fires on next period! */
        sim_fault_t f_miss = {
            .at_ticks = t_prev + 100u * NEU_TICKS_PER_US,
            .kind = SIM_FAULT_DRDY_MISSING,
            .chip_mask = 0x02u,
            .param_u32 = 1u
        };
        CHECK(sim_board_schedule_fault(&sim, &f_miss));
        CHECK(hal.capture_wait(hal.ctx, &e1, 10000u) == true);
        CHECK(e1.source == NEU_EDGE_DRDY1_FALL);
        CHECK(hal.capture_wait(hal.ctx, &e2, 500u) == false); /* Chip 1 DRDY missing! */
        t_prev = e1.ticks;

        /* 5. DRDY doubled on chip 0 (+50 us extra edge). */
        sim_fault_t f_dbl = {
            .at_ticks = t_prev + 100u * NEU_TICKS_PER_US,
            .kind = SIM_FAULT_DRDY_DOUBLED,
            .chip_mask = 0x01u,
            .param_ticks = 50u * NEU_TICKS_PER_US
        };
        CHECK(sim_board_schedule_fault(&sim, &f_dbl));
        CHECK(hal.capture_wait(hal.ctx, &e1, 10000u) == true);
        CHECK(hal.capture_wait(hal.ctx, &e2, 100u) == true);
        neu_edge_event_t e_extra;
        CHECK(hal.capture_wait(hal.ctx, &e_extra, 200u) == true);
        CHECK(e_extra.source == NEU_EDGE_DRDY1_FALL);
        CHECK(e_extra.ticks - e1.ticks == 50u * NEU_TICKS_PER_US);
        t_prev = e1.ticks;

        /* 6. DRDY late on chip 0 (+30 us) and skewed on chip 1 (+2.0 us = 160 ticks). */
        sim_fault_t f_late = {
            .at_ticks = t_prev + 100u * NEU_TICKS_PER_US,
            .kind = SIM_FAULT_DRDY_LATE,
            .chip_mask = 0x01u,
            .param_u32 = 1u,
            .param_ticks = 30u * NEU_TICKS_PER_US
        };
        CHECK(sim_board_schedule_fault(&sim, &f_late));
        CHECK(hal.capture_wait(hal.ctx, &e1, 10000u) == true); /* Chip 1 on time */
        CHECK(e1.source == NEU_EDGE_DRDY2_FALL);
        CHECK(hal.capture_wait(hal.ctx, &e2, 500u) == true);   /* Chip 0 30 us late */
        CHECK(e2.source == NEU_EDGE_DRDY1_FALL);
        CHECK(e2.ticks - e1.ticks == 30u * NEU_TICKS_PER_US);
        t_prev = e1.ticks;

        sim_fault_t f_skew = {
            .at_ticks = t_prev + 100u * NEU_TICKS_PER_US,
            .kind = SIM_FAULT_DRDY_SKEW,
            .chip_mask = 0x02u,
            .param_u32 = 2u,
            .param_ticks = 160u /* 2.0 us > 1.5 us P-04 limit! */
        };
        CHECK(sim_board_schedule_fault(&sim, &f_skew));
        CHECK(hal.capture_wait(hal.ctx, &e1, 10000u) == true);
        CHECK(hal.capture_wait(hal.ctx, &e2, 500u) == true);
        CHECK(e1.source == NEU_EDGE_DRDY1_FALL && e2.source == NEU_EDGE_DRDY2_FALL);
        CHECK(e2.ticks - e1.ticks == 160ULL);
    }

    /* --- Part C: Stale data, wrong ID, wrong slot, missing chip, stuck MISO,
     *             single wrong bit, lost capture, FIFO overflow, SPI error --- */
    {
        sim_config_t cfg;
        sim_config_default(&cfg);
        cfg.capture_fifo_cap = 4u; /* Small FIFO to test overflow too */
        sim_board_t sim;
        neu_hal_t hal;
        sim_board_init(&sim, &cfg);
        sim_board_hal(&sim, &hal);

        sim_signal_cfg_t ramp = { .mode = SIM_SIG_RAMP_CODE, .base_code = 1000, .step_code = 100 };
        CHECK(sim_board_set_signal(&sim, 0u, 0u, &ramp));

        fw_clean_boot_to_sdatac(&sim, &hal);
        for (uint8_t c = 0u; c < 2u; c++) {
            CHECK(fw_wreg1(&hal, c, SIM_REG_CONFIG3, 0xE8u) == NEU_HAL_OK);
            CHECK(fw_wreg1(&hal, c, SIM_REG_CH1SET,  0x00u) == NEU_HAL_OK);
        }

        /* Wrong ID fault on chip 1. */
        sim_fault_t f_id = { .at_ticks = hal.now_ticks(hal.ctx), .kind = SIM_FAULT_WRONG_ID,
                             .chip_mask = 0x02u, .param_u8 = 0x3Eu };
        CHECK(sim_board_schedule_fault(&sim, &f_id));
        uint8_t id1 = 0u;
        CHECK(fw_rreg(&hal, 1u, SIM_REG_ID, &id1, 1u, NEU_SAMPLE_FALLING_EDGE) == NEU_HAL_OK);
        CHECK(id1 == 0x3Eu);

        /* Wrong slot code fault on chip 1 (0x0C -> slot 11). */
        sim_fault_t f_slot = { .at_ticks = hal.now_ticks(hal.ctx), .kind = SIM_FAULT_WRONG_SLOT_CODE,
                               .chip_mask = 0x02u, .param_u8 = 0x0Cu };
        CHECK(sim_board_schedule_fault(&sim, &f_slot));
        uint8_t gpio1 = 0u;
        CHECK(fw_rreg(&hal, 1u, SIM_REG_GPIO, &gpio1, 1u, NEU_SAMPLE_FALLING_EDGE) == NEU_HAL_OK);
        CHECK((gpio1 >> 6) == 0x03u);

        /* Stuck MISO 0xFF for 500 us. */
        sim_fault_t f_miso = { .at_ticks = hal.now_ticks(hal.ctx), .duration_ticks = 500u * NEU_TICKS_PER_US,
                               .kind = SIM_FAULT_STUCK_MISO, .param_u8 = 0xFFu };
        CHECK(sim_board_schedule_fault(&sim, &f_miso));
        uint8_t id0 = 0u;
        CHECK(fw_rreg(&hal, 0u, SIM_REG_ID, &id0, 1u, NEU_SAMPLE_FALLING_EDGE) == NEU_HAL_OK);
        CHECK(id0 == 0xFFu);
        hal.delay_us(hal.ctx, 600u);
        CHECK(fw_rreg(&hal, 0u, SIM_REG_ID, &id0, 1u, NEU_SAMPLE_FALLING_EDGE) == NEU_HAL_OK);
        CHECK(id0 == 0x3Du); /* Recovered! */

        /* Single wrong bit flip on byte 2 (ID byte in 3-byte RREG), bit 0 -> 0x3D ^ 1 = 0x3C. */
        sim_fault_t f_flip = { .at_ticks = hal.now_ticks(hal.ctx), .kind = SIM_FAULT_BIT_FLIP,
                               .chip_mask = 0x01u, .param_u32 = 2u, .param_u8 = 0u };
        CHECK(sim_board_schedule_fault(&sim, &f_flip));
        CHECK(fw_rreg(&hal, 0u, SIM_REG_ID, &id0, 1u, NEU_SAMPLE_FALLING_EDGE) == NEU_HAL_OK);
        CHECK(id0 == 0x3Cu);
        /* Next read is clean again (one-shot). */
        CHECK(fw_rreg(&hal, 0u, SIM_REG_ID, &id0, 1u, NEU_SAMPLE_FALLING_EDGE) == NEU_HAL_OK);
        CHECK(id0 == 0x3Du);

        /* SPI error fault (NEU_HAL_ERR_SPI and NEU_HAL_ERR_TIMEOUT). */
        sim_fault_t f_spi = { .at_ticks = hal.now_ticks(hal.ctx), .kind = SIM_FAULT_SPI_ERROR,
                              .param_u32 = 1u, .param_u8 = (uint8_t)NEU_HAL_ERR_SPI };
        CHECK(sim_board_schedule_fault(&sim, &f_spi));
        CHECK(fw_rreg(&hal, 0u, SIM_REG_ID, &id0, 1u, NEU_SAMPLE_FALLING_EDGE) == NEU_HAL_ERR_SPI);

        sim_fault_t f_to = { .at_ticks = hal.now_ticks(hal.ctx), .kind = SIM_FAULT_SPI_ERROR,
                             .param_u32 = 1u, .param_u8 = (uint8_t)NEU_HAL_ERR_TIMEOUT };
        CHECK(sim_board_schedule_fault(&sim, &f_to));
        CHECK(fw_rreg(&hal, 0u, SIM_REG_ID, &id0, 1u, NEU_SAMPLE_FALLING_EDGE) == NEU_HAL_ERR_TIMEOUT);

        /* Dynamic missing chip fault on chip 1. */
        sim_fault_t f_gone = { .at_ticks = hal.now_ticks(hal.ctx), .kind = SIM_FAULT_MISSING_CHIP,
                               .chip_mask = 0x02u };
        CHECK(sim_board_schedule_fault(&sim, &f_gone));
        hal.delay_us(hal.ctx, 200u); /* the last level on MISO decays */
        CHECK(fw_rreg(&hal, 1u, SIM_REG_ID, &id1, 1u, NEU_SAMPLE_FALLING_EDGE) == NEU_HAL_OK);
        CHECK(id1 == 0x00u);

        /* Stale data fault on chip 0: sample 0 = 1000, sample 1 repeats 1000, sample 2 = 1200. */
        CHECK(fw_send_cmd(&hal, 0u, SIM_CMD_RDATAC) == NEU_HAL_OK);
        hal.delay_us(hal.ctx, 200000u);
        hal.capture_disarm(hal.ctx, (1u << NEU_EDGE_DRDY2_FALL));
        hal.capture_arm(hal.ctx, (1u << NEU_EDGE_DRDY1_FALL) | (1u << NEU_EDGE_DRDY2_FALL));
        hal.capture_disarm(hal.ctx, (1u << NEU_EDGE_DRDY2_FALL));
        hal.pin_write(hal.ctx, NEU_PIN_START, true);

        neu_edge_event_t ev;
        uint8_t fr[SIM_FRAME_BYTES];
        CHECK(hal.capture_wait(hal.ctx, &ev, 20000u) == true);
        CHECK(ev.source == NEU_EDGE_DRDY1_FALL);
        hal.delay_us(hal.ctx, 3u);
        CHECK(fw_read_frame_rdatac(&hal, 0u, fr) == NEU_HAL_OK);
        CHECK(sim_decode_i24_be(&fr[3]) == 1000);

        sim_fault_t f_stale = { .at_ticks = hal.now_ticks(hal.ctx), .kind = SIM_FAULT_STALE_DATA,
                                .chip_mask = 0x01u, .param_u32 = 1u };
        CHECK(sim_board_schedule_fault(&sim, &f_stale));
        CHECK(hal.capture_wait(hal.ctx, &ev, 10000u) == true);
        hal.delay_us(hal.ctx, 3u);
        CHECK(fw_read_frame_rdatac(&hal, 0u, fr) == NEU_HAL_OK);
        CHECK(sim_decode_i24_be(&fr[3]) == 1000); /* Stale repeat! */

        CHECK(hal.capture_wait(hal.ctx, &ev, 10000u) == true);
        hal.delay_us(hal.ctx, 3u);
        CHECK(fw_read_frame_rdatac(&hal, 0u, fr) == NEU_HAL_OK);
        CHECK(sim_decode_i24_be(&fr[3]) == 1200); /* Resumed fresh data! */

        /* Lost capture fault + FIFO overflow! */
        CHECK(hal.capture_lost(hal.ctx, NEU_EDGE_DRDY1_FALL) == 0u);
        sim_fault_t f_lost = { .at_ticks = hal.now_ticks(hal.ctx), .kind = SIM_FAULT_LOST_CAPTURE,
                               .param_u8 = (uint8_t)NEU_EDGE_DRDY1_FALL, .param_u32 = 2u };
        CHECK(sim_board_schedule_fault(&sim, &f_lost));
        hal.delay_us(hal.ctx, 10000u); /* 2+ periods -> 2 injected drops */
        CHECK(hal.capture_lost(hal.ctx, NEU_EDGE_DRDY1_FALL) >= 2u);

        /* Re-arm clears capture_lost; letting 6 DRDYs accumulate overflows cap=4 by 2! */
        hal.capture_arm(hal.ctx, (1u << NEU_EDGE_DRDY1_FALL));
        CHECK(hal.capture_lost(hal.ctx, NEU_EDGE_DRDY1_FALL) == 0u);
        hal.delay_us(hal.ctx, 25000u); /* ~6 DRDYs > cap 4 */
        CHECK(hal.capture_lost(hal.ctx, NEU_EDGE_DRDY1_FALL) >= 2u);
    }
}

/* --------------------------------------------------------------------------
 * T09: Exhaustive Rule Checker Verification (every violation kind caught!)
 * -------------------------------------------------------------------------- */
static void test_rule_checker_catches_all_violations(void) {
    /* 1. Raising IF_EN before CS1=1, CS2=1 and rest=0 (test every pin!). */
    {
        for (int bad_case = 0; bad_case < 5; bad_case++) {
            sim_board_t sim;
            neu_hal_t hal;
            sim_board_init(&sim, NULL);
            sim_board_hal(&sim, &hal);

            hal.pin_write(hal.ctx, NEU_PIN_CS1_N,   bad_case != 0);
            hal.pin_write(hal.ctx, NEU_PIN_CS2_N,   bad_case != 1);
            hal.pin_write(hal.ctx, NEU_PIN_RESET_N, bad_case == 2);
            hal.pin_write(hal.ctx, NEU_PIN_PWDN_N,  bad_case == 3);
            hal.pin_write(hal.ctx, NEU_PIN_START,   bad_case == 4);
            hal.pin_write(hal.ctx, NEU_PIN_IF_EN, true);
            CHECK(has_violation(&sim, SIM_VIOL_IF_EN_UNSAFE_PINS));
        }
    }

    /* 2. SPI while IF_EN low & SPI while master clock off. */
    {
        sim_board_t sim;
        neu_hal_t hal;
        sim_board_init(&sim, NULL);
        sim_board_hal(&sim, &hal);

        uint8_t b = SIM_CMD_SDATAC, rx = 0u;
        CHECK(hal.spi_transfer(hal.ctx, &b, &rx, 1u, NEU_SAMPLE_FALLING_EDGE) == NEU_HAL_ERR_STATE);
        CHECK(has_violation(&sim, SIM_VIOL_SPI_IF_EN_LOW));

        sim_board_violation_clear(&sim);
        fw_clean_boot_to_sdatac(&sim, &hal);
        sim_fault_t f_clk = { .at_ticks = hal.now_ticks(hal.ctx), .kind = SIM_FAULT_CLK_STOP };
        CHECK(sim_board_schedule_fault(&sim, &f_clk));
        fw_send_cmd(&hal, 0u, SIM_CMD_SDATAC);
        CHECK(has_violation(&sim, SIM_VIOL_SPI_CLK_OFF));
    }

    /* 3. Early reset (before 9.7 s VCAP1), short reset pulse (< 10 us), short wait (< 50 us),
     *    SPI before power-up, and tPOR (128 ms) check when VCAP1=0. */
    {
        sim_board_t sim;
        neu_hal_t hal;
        sim_board_init(&sim, NULL);
        sim_board_hal(&sim, &hal);

        hal.pin_write(hal.ctx, NEU_PIN_CS1_N, true);
        hal.pin_write(hal.ctx, NEU_PIN_CS2_N, true);
        hal.pin_write(hal.ctx, NEU_PIN_IF_EN, true);
        hal.pin_write(hal.ctx, NEU_PIN_PWDN_N, true);
        hal.pin_write(hal.ctx, NEU_PIN_RESET_N, true);

        /* Wait only 5 s (< 9.7 s VCAP1): reset pulse must trigger SIM_VIOL_EARLY_RESET! */
        hal.delay_us(hal.ctx, 5000000u);
        hal.pin_write(hal.ctx, NEU_PIN_RESET_N, false);
        hal.delay_us(hal.ctx, 10u);
        hal.pin_write(hal.ctx, NEU_PIN_RESET_N, true);
        CHECK(has_violation(&sim, SIM_VIOL_EARLY_RESET));

        /* SPI before VCAP1 ready triggers SIM_VIOL_SPI_BEFORE_POWERUP. */
        sim_board_violation_clear(&sim);
        fw_send_cmd(&hal, 0u, SIM_CMD_SDATAC);
        CHECK(has_violation(&sim, SIM_VIOL_SPI_BEFORE_POWERUP));

        /* Now wait past 9.7 s, then send too-short RESET pulse (5 us < 10 us). */
        hal.delay_us(hal.ctx, 5000000u);
        sim_board_violation_clear(&sim);
        hal.pin_write(hal.ctx, NEU_PIN_RESET_N, false);
        hal.delay_us(hal.ctx, 5u);
        hal.pin_write(hal.ctx, NEU_PIN_RESET_N, true);
        CHECK(has_violation(&sim, SIM_VIOL_RESET_PULSE_SHORT));

        /* SPI only 20 us (< 50 us) after valid reset triggers SIM_VIOL_RESET_WAIT_SHORT. */
        sim_board_violation_clear(&sim);
        hal.pin_write(hal.ctx, NEU_PIN_RESET_N, false);
        hal.delay_us(hal.ctx, 10u);
        hal.pin_write(hal.ctx, NEU_PIN_RESET_N, true);
        hal.delay_us(hal.ctx, 20u);
        fw_send_cmd(&hal, 0u, SIM_CMD_SDATAC);
        CHECK(has_violation(&sim, SIM_VIOL_RESET_WAIT_SHORT));

        /* Verify tPOR (2^18 tCLK = 128 ms) alone catches early RESET command when VCAP1=0. */
        sim_config_t cfg_tpor;
        sim_config_default(&cfg_tpor);
        cfg_tpor.vcap1_charge_us = 0u;
        sim_board_init(&sim, &cfg_tpor);
        sim_board_hal(&sim, &hal);
        hal.pin_write(hal.ctx, NEU_PIN_CS1_N, true);
        hal.pin_write(hal.ctx, NEU_PIN_CS2_N, true);
        hal.pin_write(hal.ctx, NEU_PIN_IF_EN, true);
        hal.pin_write(hal.ctx, NEU_PIN_PWDN_N, true);
        hal.pin_write(hal.ctx, NEU_PIN_RESET_N, true);
        hal.delay_us(hal.ctx, 100000u); /* 100 ms < 128 ms tPOR */
        fw_send_cmd(&hal, 0u, SIM_CMD_RESET);
        CHECK(has_violation(&sim, SIM_VIOL_EARLY_RESET));
    }

    /* 4. All SPI pause rules, dual CS, and oversized transfers. */
    {
        sim_board_t sim;
        neu_hal_t hal;
        sim_board_init(&sim, NULL);
        sim_board_hal(&sim, &hal);
        fw_clean_boot_to_sdatac(&sim, &hal);
        CHECK(sim_board_violation_count(&sim) == 0u);

        uint8_t cmd = SIM_CMD_SDATAC, rx = 0u;

        /* < 3 us from SCLK end to CS high. */
        hal.pin_write(hal.ctx, NEU_PIN_CS1_N, false);
        hal.spi_transfer(hal.ctx, &cmd, &rx, 1u, NEU_SAMPLE_FALLING_EDGE);
        hal.delay_us(hal.ctx, 2u); /* < 3 us */
        hal.pin_write(hal.ctx, NEU_PIN_CS1_N, true);
        CHECK(has_violation(&sim, SIM_VIOL_PAUSE_SCLK_TO_CS_HIGH));
        sim_board_violation_clear(&sim);

        /* < 2 us CS high for same chip. */
        hal.delay_us(hal.ctx, 1u); /* < 2 us */
        hal.pin_write(hal.ctx, NEU_PIN_CS1_N, false);
        CHECK(has_violation(&sim, SIM_VIOL_PAUSE_CS_HIGH_SAME));
        hal.delay_us(hal.ctx, 3u);
        hal.pin_write(hal.ctx, NEU_PIN_CS1_N, true);
        sim_board_violation_clear(&sim);

        /* < 1 us between chips: 0.5 us (40 ticks) must fail, while 1.0 us (80 ticks) passes. */
        sim_board_advance_to(&sim, hal.now_ticks(hal.ctx) + 40ULL); /* 0.5 us < 1 us */
        hal.pin_write(hal.ctx, NEU_PIN_CS2_N, false);
        CHECK(has_violation(&sim, SIM_VIOL_PAUSE_BETWEEN_CHIPS));
        sim_board_violation_clear(&sim);
        hal.pin_write(hal.ctx, NEU_PIN_CS2_N, true);
        hal.delay_us(hal.ctx, 1u); /* Exact 1.0 us between chips -> allowed! */
        hal.pin_write(hal.ctx, NEU_PIN_CS1_N, false);
        CHECK(!has_violation(&sim, SIM_VIOL_PAUSE_BETWEEN_CHIPS));
        hal.pin_write(hal.ctx, NEU_PIN_CS1_N, true);
        hal.delay_us(hal.ctx, 2u);
        hal.pin_write(hal.ctx, NEU_PIN_CS2_N, false);
        sim_board_violation_clear(&sim);

        /* Both CS low simultaneously. */
        hal.delay_us(hal.ctx, 3u);
        hal.pin_write(hal.ctx, NEU_PIN_CS1_N, false); /* CS2 is still low! */
        CHECK(has_violation(&sim, SIM_VIOL_BOTH_CS_LOW));
        hal.pin_write(hal.ctx, NEU_PIN_CS1_N, true);
        hal.pin_write(hal.ctx, NEU_PIN_CS2_N, true);
        hal.delay_us(hal.ctx, 3u);
        sim_board_violation_clear(&sim);

        /* < 3 us silence AFTER DRDY and < 3 us silence BEFORE DRDY. */
        CHECK(fw_wreg1(&hal, 0u, SIM_REG_CONFIG3, 0xE8u) == NEU_HAL_OK);
        CHECK(fw_send_cmd(&hal, 0u, SIM_CMD_RDATAC) == NEU_HAL_OK);
        hal.delay_us(hal.ctx, 200000u);
        hal.pin_write(hal.ctx, NEU_PIN_START, true);
        neu_edge_event_t ev;
        CHECK(hal.capture_wait(hal.ctx, &ev, 20000u) == true);
        while (hal.capture_pop(hal.ctx, &ev)) {}
        hal.delay_us(hal.ctx, 2u); /* < 3 us after DRDY! */
        uint8_t fr[SIM_FRAME_BYTES];
        fw_read_frame_rdatac(&hal, 0u, fr);
        CHECK(has_violation(&sim, SIM_VIOL_PAUSE_AFTER_DRDY));
        sim_board_violation_clear(&sim);

        /* End SPI 2 us before next DRDY (< 3 us before DRDY!).
         * One 1-byte SPI transfer takes 8 us; start at next_drdy - 10 us -> ends at
         * next_drdy - 2 us (exact boundary test catching 3 us -> 2 us bugs!). */
        uint64_t next_drdy = ev.ticks + 320000ULL;
        sim_board_advance_to(&sim, next_drdy - 10u * NEU_TICKS_PER_US);
        hal.pin_write(hal.ctx, NEU_PIN_CS1_N, false);
        hal.spi_transfer(hal.ctx, &cmd, &rx, 1u, NEU_SAMPLE_FALLING_EDGE);
        sim_board_advance_to(&sim, next_drdy + 5u * NEU_TICKS_PER_US);
        CHECK(has_violation(&sim, SIM_VIOL_PAUSE_BEFORE_DRDY));
        hal.pin_write(hal.ctx, NEU_PIN_CS1_N, true);
        /* Also verify ending SPI exactly 3 us before the following DRDY passes with 0 violations! */
        sim_board_violation_clear(&sim);
        uint64_t next_drdy2 = next_drdy + 320000ULL;
        sim_board_advance_to(&sim, next_drdy2 - 11u * NEU_TICKS_PER_US);
        hal.pin_write(hal.ctx, NEU_PIN_CS1_N, false);
        hal.spi_transfer(hal.ctx, &cmd, &rx, 1u, NEU_SAMPLE_FALLING_EDGE);
        sim_board_advance_to(&sim, next_drdy2 + 5u * NEU_TICKS_PER_US);
        CHECK(!has_violation(&sim, SIM_VIOL_PAUSE_BEFORE_DRDY));
        hal.pin_write(hal.ctx, NEU_PIN_CS1_N, true);
        hal.pin_write(hal.ctx, NEU_PIN_START, false);
        hal.delay_us(hal.ctx, 10000u);
        sim_board_violation_clear(&sim);

        /* Oversized SPI transfers: > SIM_MAX_SPI_TRANSFER_BYTES, RREG past 0x17. */
        uint8_t big[40];
        memset(big, 0, sizeof(big));
        hal.pin_write(hal.ctx, NEU_PIN_CS1_N, false);
        hal.spi_transfer(hal.ctx, big, big, 40u, NEU_SAMPLE_FALLING_EDGE);
        hal.delay_us(hal.ctx, 3u);
        hal.pin_write(hal.ctx, NEU_PIN_CS1_N, true);
        hal.delay_us(hal.ctx, 2u);
        CHECK(has_violation(&sim, SIM_VIOL_SPI_TOO_LONG));
        sim_board_violation_clear(&sim);

        uint8_t rreg_oob[4] = { (uint8_t)(SIM_CMD_RREG | 0x17u), 0x01u, 0u, 0u }; /* 0x17 + 2 > 24 */
        hal.pin_write(hal.ctx, NEU_PIN_CS1_N, false);
        hal.spi_transfer(hal.ctx, rreg_oob, rreg_oob, 4u, NEU_SAMPLE_FALLING_EDGE);
        hal.delay_us(hal.ctx, 3u);
        hal.pin_write(hal.ctx, NEU_PIN_CS1_N, true);
        hal.delay_us(hal.ctx, 2u);
        CHECK(has_violation(&sim, SIM_VIOL_SPI_TOO_LONG));
    }

    /* 5. All register rules: read-only, reserved, forbidden, BIAS on exp, lead-off, CH7/8,
     *    and STANDBY / tSDECODE command decode violations. */
    {
        sim_board_t sim;
        neu_hal_t hal;
        sim_board_init(&sim, NULL);
        sim_board_hal(&sim, &hal);
        fw_clean_boot_to_sdatac(&sim, &hal);

        /* Read-only registers: ID, LOFF_STATP, LOFF_STATN. */
        sim_board_violation_clear(&sim);
        fw_wreg1(&hal, 0u, SIM_REG_ID, 0x3Du);
        CHECK(has_violation(&sim, SIM_VIOL_REG_READONLY));
        sim_board_violation_clear(&sim);
        fw_wreg1(&hal, 0u, SIM_REG_LOFF_STATP, 0x00u);
        CHECK(has_violation(&sim, SIM_VIOL_REG_READONLY));
        sim_board_violation_clear(&sim);
        fw_wreg1(&hal, 0u, SIM_REG_LOFF_STATN, 0x00u);
        CHECK(has_violation(&sim, SIM_VIOL_REG_READONLY));

        /* Reserved bits across CONFIG1, CONFIG2, CONFIG3, LOFF, CH1SET, MISC1, MISC2, CONFIG4. */
        static const struct { uint8_t reg; uint8_t val; } bad_res[] = {
            { SIM_REG_CONFIG1, 0x16u }, /* bit 7 must be 1 */
            { SIM_REG_CONFIG1, 0x97u }, /* DR = 111 reserved */
            { SIM_REG_CONFIG2, 0x00u }, /* bits 7:5 must be 110 */
            { SIM_REG_CONFIG2, 0xC2u }, /* CAL_FREQ = 10 do not use */
            { SIM_REG_CONFIG3, 0x80u }, /* bits 6:5 must be 11 */
            { SIM_REG_LOFF,    0x10u }, /* bit 4 must be 0 */
            { SIM_REG_CH1SET,  0x70u }, /* GAIN = 111 do not use */
            { SIM_REG_MISC1,   0x01u }, /* reserved bit 0 */
            { SIM_REG_MISC2,   0x01u }, /* all reserved */
            { SIM_REG_CONFIG4, 0x80u }, /* reserved bit 7 */
        };
        for (size_t i = 0u; i < sizeof(bad_res) / sizeof(bad_res[0]); i++) {
            sim_board_violation_clear(&sim);
            fw_wreg1(&hal, 0u, bad_res[i].reg, bad_res[i].val);
            CHECK(has_violation(&sim, SIM_VIOL_REG_RESERVED));
        }

        /* Forbidden CONFIG1 != 0x96 (e.g. 500 SPS = 0x95). */
        sim_board_violation_clear(&sim);
        fw_wreg1(&hal, 0u, SIM_REG_CONFIG1, 0x95u);
        CHECK(has_violation(&sim, SIM_VIOL_REG_FORBIDDEN));

        /* BIAS allowed on base (CONFIG3=0xEC, BIAS_SENSP/N=0x3F), FORBIDDEN on expansion! */
        sim_board_violation_clear(&sim);
        fw_wreg1(&hal, 0u, SIM_REG_CONFIG3, 0xECu);
        fw_wreg1(&hal, 0u, SIM_REG_BIAS_SENSP, 0x3Fu);
        fw_wreg1(&hal, 0u, SIM_REG_BIAS_SENSN, 0x3Fu);
        CHECK(sim_board_violation_count(&sim) == 0u);

        fw_wreg1(&hal, 1u, SIM_REG_CONFIG3, 0xECu);
        CHECK(has_violation(&sim, SIM_VIOL_BIAS_ON_EXPANSION));
        sim_board_violation_clear(&sim);
        fw_wreg1(&hal, 1u, SIM_REG_BIAS_SENSP, 0x01u);
        CHECK(has_violation(&sim, SIM_VIOL_BIAS_ON_EXPANSION));
        sim_board_violation_clear(&sim);
        fw_wreg1(&hal, 1u, SIM_REG_BIAS_SENSN, 0x01u);
        CHECK(has_violation(&sim, SIM_VIOL_BIAS_ON_EXPANSION));
        sim_board_violation_clear(&sim);
        fw_wreg1(&hal, 1u, SIM_REG_CH1SET, 0x06u); /* BIAS_DRP on expansion */
        CHECK(has_violation(&sim, SIM_VIOL_BIAS_ON_EXPANSION));

        /* Lead-off forbidden on both chips. */
        static const struct { uint8_t reg; uint8_t val; } bad_loff[] = {
            { SIM_REG_CONFIG3,    0xEAu }, /* BIAS_LOFF_SENS = 1 */
            { SIM_REG_CONFIG4,    0x02u }, /* PD_LOFF_COMP = 1 */
            { SIM_REG_LOFF,       0x01u },
            { SIM_REG_LOFF_SENSP, 0x01u },
            { SIM_REG_LOFF_SENSN, 0x01u },
            { SIM_REG_LOFF_FLIP,  0x01u },
        };
        for (size_t i = 0u; i < sizeof(bad_loff) / sizeof(bad_loff[0]); i++) {
            sim_board_violation_clear(&sim);
            fw_wreg1(&hal, 0u, bad_loff[i].reg, bad_loff[i].val);
            CHECK(has_violation(&sim, SIM_VIOL_LEAD_OFF_ENABLED));
        }

        /* Channel 7 or 8: PD=1 (0x81) is safe; PD=0 or BIAS bit 7:6 is a violation! */
        sim_board_violation_clear(&sim);
        fw_wreg1(&hal, 0u, SIM_REG_CH7SET, 0x81u);
        fw_wreg1(&hal, 0u, SIM_REG_CH8SET, 0x81u);
        CHECK(sim_board_violation_count(&sim) == 0u);

        fw_wreg1(&hal, 0u, SIM_REG_CH7SET, 0x00u);
        CHECK(has_violation(&sim, SIM_VIOL_CH78_ENABLED));
        sim_board_violation_clear(&sim);
        fw_wreg1(&hal, 0u, SIM_REG_CH8SET, 0x61u);
        CHECK(has_violation(&sim, SIM_VIOL_CH78_ENABLED));
        sim_board_violation_clear(&sim);
        fw_wreg1(&hal, 0u, SIM_REG_BIAS_SENSP, 0x40u);
        CHECK(has_violation(&sim, SIM_VIOL_CH78_ENABLED));
        sim_board_violation_clear(&sim);
        fw_wreg1(&hal, 0u, SIM_REG_BIAS_SENSN, 0x80u);
        CHECK(has_violation(&sim, SIM_VIOL_CH78_ENABLED));

        /* GPIO output rule (SPEC A6b): writing 0x0F (all inputs) is allowed;
         * turning ANY of GPIO1..4 into an output must trigger SIM_VIOL_GPIO_OUTPUT! */
        sim_board_violation_clear(&sim);
        fw_wreg1(&hal, 0u, SIM_REG_GPIO, 0x0Fu);
        CHECK(sim_board_violation_count(&sim) == 0u);
        static const uint8_t bad_gpio_out[] = { 0x0Eu, 0x0Du, 0x0Bu, 0x07u, 0x00u };
        for (size_t i = 0u; i < sizeof(bad_gpio_out) / sizeof(bad_gpio_out[0]); i++) {
            sim_board_violation_clear(&sim);
            fw_wreg1(&hal, 0u, SIM_REG_GPIO, bad_gpio_out[i]);
            CHECK(has_violation(&sim, SIM_VIOL_GPIO_OUTPUT));
        }

        /* STANDBY command violation and WAKEUP settle violation. */
        sim_board_violation_clear(&sim);
        fw_send_cmd(&hal, 0u, SIM_CMD_STANDBY);
        fw_send_cmd(&hal, 0u, SIM_CMD_START); /* Not WAKEUP! */
        CHECK(has_violation(&sim, SIM_VIOL_CMD_DECODE_VIOLATION));
        sim_board_violation_clear(&sim);
        fw_send_cmd(&hal, 0u, SIM_CMD_WAKEUP);
        fw_send_cmd(&hal, 0u, SIM_CMD_START); /* Within 31.25 us wakeup window! */
        CHECK(has_violation(&sim, SIM_VIOL_CMD_DECODE_VIOLATION));
    }
}

/* --------------------------------------------------------------------------
 * T10: SPEC A6b GPIO2 (PG_LOCAL) and GPIO1 (MARK / U14) live dynamics,
 *      broken-interlock fault, and common / single-board marker-low faults
 * -------------------------------------------------------------------------- */
static void test_a6b_gpio2_pg_local_and_gpio1_marker(void) {
    /* 1. Live tracking of TP8 (PG_LOCAL) and MODULE_OK inside a running recording,
     *    including a conversion finishing in the 1..5 us window before clock stop. */
    {
        sim_config_t cfg;
        sim_config_default(&cfg);
        cfg.clk_stop_delay_us = 3u;    /* Clock stops 3 us after TP8 drop (within 1..5 us; BENCH F1/F2) */
        cfg.run_ok_fall_delay_us = 6u; /* RUN_OK falls 6 us after TP8 drop (within 10 us; BENCH F1/F2) */

        sim_board_t sim;
        neu_hal_t hal;
        sim_board_init(&sim, &cfg);
        sim_board_hal(&sim, &hal);

        fw_clean_boot_to_sdatac(&sim, &hal);
        for (uint8_t c = 0u; c < 2u; c++) {
            CHECK(fw_wreg1(&hal, c, SIM_REG_CONFIG3, 0xE8u) == NEU_HAL_OK);
            CHECK(fw_send_cmd(&hal, c, SIM_CMD_RDATAC) == NEU_HAL_OK);
        }
        hal.delay_us(hal.ctx, 200000u);
        hal.pin_write(hal.ctx, NEU_PIN_START, true);

        neu_edge_event_t e1, e2;
        CHECK(hal.capture_wait(hal.ctx, &e1, 20000u) == true);
        CHECK(hal.capture_wait(hal.ctx, &e2, 100u) == true);
        uint64_t next_drdy = e1.ticks + 320000ULL;

        /* F2: Base TP8 drops 1 us BEFORE next DRDY -> conversion completes 1 us after TP8 drop
         * (while clock is still running for 2 more us, before RUN_OK falls at +6 us). */
        uint64_t t_f2 = next_drdy - 1u * NEU_TICKS_PER_US;
        sim_fault_t f2 = {
            .at_ticks = t_f2,
            .duration_ticks = 2000u * NEU_TICKS_PER_US,
            .kind = SIM_FAULT_SUPPLY_FAIL_BASE
        };
        CHECK(sim_board_schedule_fault(&sim, &f2));

        /* Advance to 2 us after F2 (after conversion, BEFORE 3 us clock stop and 6 us RUN_OK fall). */
        sim_board_advance_to(&sim, t_f2 + 2u * NEU_TICKS_PER_US);
        CHECK(sim_board_master_clk_running(&sim) == true);
        CHECK(sim_board_pg_local(&sim, 0u) == false);
        CHECK(sim_board_pg_local(&sim, 1u) == true);
        CHECK(sim_board_module_ok(&sim, 0u) == false);
        CHECK(sim_board_module_ok(&sim, 1u) == true);
        /* Live GPIO registers reflect F2 immediately: base 0100 (0x4F), exp 1011 (0xBF). */
        CHECK(sim_board_chip_reg(&sim, 0u, SIM_REG_GPIO) == 0x4Fu);
        CHECK(sim_board_chip_reg(&sim, 1u, SIM_REG_GPIO) == 0xBFu);
        /* Conversion that finished during the 1..3 us window latched those status bits inside U1! */
        uint8_t lf0[SIM_FRAME_BYTES], lf1[SIM_FRAME_BYTES];
        sim_board_chip_latest_frame(&sim, 0u, lf0);
        sim_board_chip_latest_frame(&sim, 1u, lf1);
        CHECK(lf0[0] == 0xC0u && lf0[1] == 0x00u && lf0[2] == 0x04u); /* Base: GPIO2=0, GPIO1=0 */
        CHECK(lf1[0] == 0xC0u && lf1[1] == 0x00u && lf1[2] == 0x0Bu); /* Exp:  GPIO2=1, GPIO1=1 */

        /* Advance past 3 us -> clock stopped; past 6 us -> RUN_OK fell and IF_EN dropped! */
        sim_board_advance_to(&sim, t_f2 + 4u * NEU_TICKS_PER_US);
        CHECK(sim_board_master_clk_running(&sim) == false);
        sim_board_advance_to(&sim, t_f2 + 7u * NEU_TICKS_PER_US);
        CHECK(hal.fault_latched(hal.ctx, NULL) == true);
        CHECK(hal.pin_read(hal.ctx, NEU_PIN_IF_EN) == false);

        /* Now test F1 (expansion TP8 drops 1 us before a DRDY):
         * Base PG_LOCAL stays HIGH (GPIO2=1), base MODULE_OK drops (U14 off -> GPIO1=0) => 0110 (0x6F).
         * Exp  PG_LOCAL drops (GPIO2=0), exp MODULE_OK drops (U14 off -> GPIO1=0) => 1000 (0x8F). */
        hal.delay_us(hal.ctx, 30000u); /* Wait fault end + 20 ms release delay */
        hal.fault_clear(hal.ctx);
        fw_clean_boot_to_sdatac(&sim, &hal);
        for (uint8_t c = 0u; c < 2u; c++) {
            CHECK(fw_wreg1(&hal, c, SIM_REG_CONFIG3, 0xE8u) == NEU_HAL_OK);
            CHECK(fw_send_cmd(&hal, c, SIM_CMD_RDATAC) == NEU_HAL_OK);
        }
        hal.delay_us(hal.ctx, 200000u);
        hal.pin_write(hal.ctx, NEU_PIN_START, true);
        CHECK(hal.capture_wait(hal.ctx, &e1, 20000u) == true);
        CHECK(hal.capture_wait(hal.ctx, &e2, 100u) == true);
        next_drdy = e1.ticks + 320000ULL;

        uint64_t t_f1 = next_drdy - 1u * NEU_TICKS_PER_US;
        sim_fault_t f1 = {
            .at_ticks = t_f1,
            .duration_ticks = 2000u * NEU_TICKS_PER_US,
            .kind = SIM_FAULT_SUPPLY_FAIL_EXP
        };
        CHECK(sim_board_schedule_fault(&sim, &f1));
        sim_board_advance_to(&sim, t_f1 + 2u * NEU_TICKS_PER_US);
        CHECK(sim_board_chip_reg(&sim, 0u, SIM_REG_GPIO) == 0x6Fu); /* Base: slot 01, PG=1, MARK=0 */
        CHECK(sim_board_chip_reg(&sim, 1u, SIM_REG_GPIO) == 0x8Fu); /* Exp:  slot 10, PG=0, MARK=0 */
        sim_board_chip_latest_frame(&sim, 0u, lf0);
        sim_board_chip_latest_frame(&sim, 1u, lf1);
        CHECK(lf0[0] == 0xC0u && lf0[1] == 0x00u && lf0[2] == 0x06u);
        CHECK(lf1[0] == 0xC0u && lf1[1] == 0x00u && lf1[2] == 0x08u);
        sim_board_advance_to(&sim, t_f1 + 7u * NEU_TICKS_PER_US);
        CHECK(hal.fault_latched(hal.ctx, NULL) == true);
    }

    /* 2. Fault: GPIO2 low on one board while RUN_OK stays high (broken interlock),
     *    and Fault: marker line (GPIO1) pulled low on both boards or on one board. */
    {
        sim_config_t cfg;
        sim_config_default(&cfg);
        sim_board_t sim;
        neu_hal_t hal;
        sim_board_init(&sim, &cfg);
        sim_board_hal(&sim, &hal);

        fw_clean_boot_to_sdatac(&sim, &hal);
        for (uint8_t c = 0u; c < 2u; c++) {
            CHECK(fw_wreg1(&hal, c, SIM_REG_CONFIG3, 0xE8u) == NEU_HAL_OK);
            CHECK(fw_send_cmd(&hal, c, SIM_CMD_RDATAC) == NEU_HAL_OK);
        }
        hal.delay_us(hal.ctx, 200000u);
        hal.pin_write(hal.ctx, NEU_PIN_START, true);

        neu_edge_event_t e1, e2;
        uint8_t f0[SIM_FRAME_BYTES], f1[SIM_FRAME_BYTES];

        /* Healthy sample first: 0xC00007 and 0xC0000B. */
        CHECK(hal.capture_wait(hal.ctx, &e1, 20000u) == true);
        CHECK(hal.capture_wait(hal.ctx, &e2, 100u) == true);
        hal.delay_us(hal.ctx, 3u);
        CHECK(fw_read_frame_rdatac(&hal, 0u, f0) == NEU_HAL_OK);
        CHECK(fw_read_frame_rdatac(&hal, 1u, f1) == NEU_HAL_OK);
        CHECK(f0[2] == 0x07u && f1[2] == 0x0Bu);

        /* Broken interlock: GPIO2 low on expansion (chip 1) for 5 ms while RUN_OK stays HIGH! */
        sim_fault_t f_pg2 = {
            .at_ticks = hal.now_ticks(hal.ctx) + 100u * NEU_TICKS_PER_US,
            .duration_ticks = 5000u * NEU_TICKS_PER_US,
            .kind = SIM_FAULT_GPIO2_PG_LOW,
            .chip_mask = 0x02u
        };
        CHECK(sim_board_schedule_fault(&sim, &f_pg2));
        CHECK(hal.capture_wait(hal.ctx, &e1, 10000u) == true);
        CHECK(hal.capture_wait(hal.ctx, &e2, 100u) == true);
        CHECK(hal.pin_read(hal.ctx, NEU_PIN_RUN_OK) == true);
        CHECK(hal.fault_latched(hal.ctx, NULL) == false);
        hal.delay_us(hal.ctx, 3u);
        CHECK(fw_read_frame_rdatac(&hal, 0u, f0) == NEU_HAL_OK);
        CHECK(fw_read_frame_rdatac(&hal, 1u, f1) == NEU_HAL_OK);
        CHECK(f0[2] == 0x07u); /* Base still 0111 */
        CHECK(f1[2] == 0x09u); /* Exp GPIO2=0 -> 1001! */

        /* Next sample (after 5 ms fault ends): expansion recovers to 0x0B. */
        CHECK(hal.capture_wait(hal.ctx, &e1, 10000u) == true);
        CHECK(hal.capture_wait(hal.ctx, &e2, 100u) == true);
        hal.delay_us(hal.ctx, 3u);
        CHECK(fw_read_frame_rdatac(&hal, 0u, f0) == NEU_HAL_OK);
        CHECK(fw_read_frame_rdatac(&hal, 1u, f1) == NEU_HAL_OK);
        CHECK(f0[2] == 0x07u && f1[2] == 0x0Bu);

        /* Marker line pulled low on BOTH boards (J18.12 common MARK) for 5 ms. */
        sim_fault_t f_mk_both = {
            .at_ticks = hal.now_ticks(hal.ctx) + 100u * NEU_TICKS_PER_US,
            .duration_ticks = 5000u * NEU_TICKS_PER_US,
            .kind = SIM_FAULT_MARKER_LOW,
            .chip_mask = 0x03u
        };
        CHECK(sim_board_schedule_fault(&sim, &f_mk_both));
        CHECK(hal.capture_wait(hal.ctx, &e1, 10000u) == true);
        CHECK(hal.capture_wait(hal.ctx, &e2, 100u) == true);
        hal.delay_us(hal.ctx, 3u);
        CHECK(fw_read_frame_rdatac(&hal, 0u, f0) == NEU_HAL_OK);
        CHECK(fw_read_frame_rdatac(&hal, 1u, f1) == NEU_HAL_OK);
        CHECK(f0[2] == 0x06u && f1[2] == 0x0Au); /* Base 0110, Exp 1010! */

        /* Recovers on next sample. */
        CHECK(hal.capture_wait(hal.ctx, &e1, 10000u) == true);
        CHECK(hal.capture_wait(hal.ctx, &e2, 100u) == true);
        hal.delay_us(hal.ctx, 3u);
        CHECK(fw_read_frame_rdatac(&hal, 0u, f0) == NEU_HAL_OK);
        CHECK(fw_read_frame_rdatac(&hal, 1u, f1) == NEU_HAL_OK);
        CHECK(f0[2] == 0x07u && f1[2] == 0x0Bu);

        /* Marker line pulled low on ONE board only (base only -> mismatch between boards!). */
        sim_fault_t f_mk_one = {
            .at_ticks = hal.now_ticks(hal.ctx) + 100u * NEU_TICKS_PER_US,
            .duration_ticks = 5000u * NEU_TICKS_PER_US,
            .kind = SIM_FAULT_MARKER_LOW,
            .chip_mask = 0x01u
        };
        CHECK(sim_board_schedule_fault(&sim, &f_mk_one));
        CHECK(hal.capture_wait(hal.ctx, &e1, 10000u) == true);
        CHECK(hal.capture_wait(hal.ctx, &e2, 100u) == true);
        hal.delay_us(hal.ctx, 3u);
        CHECK(fw_read_frame_rdatac(&hal, 0u, f0) == NEU_HAL_OK);
        CHECK(fw_read_frame_rdatac(&hal, 1u, f1) == NEU_HAL_OK);
        CHECK(f0[2] == 0x06u); /* Base GPIO1=0 (0110) */
        CHECK(f1[2] == 0x0Bu); /* Exp  GPIO1=1 (1011) -> mismatch! */

        /* Also verify GPIO2 low at start via RREG GPIO (SPEC A6b: GPIO2 low at start). */
        hal.pin_write(hal.ctx, NEU_PIN_START, false);
        hal.delay_us(hal.ctx, 5000u);
        CHECK(fw_send_cmd(&hal, 0u, SIM_CMD_SDATAC) == NEU_HAL_OK);
        CHECK(fw_send_cmd(&hal, 1u, SIM_CMD_SDATAC) == NEU_HAL_OK);
        sim_fault_t f_pg0 = {
            .at_ticks = hal.now_ticks(hal.ctx),
            .kind = SIM_FAULT_GPIO2_PG_LOW,
            .chip_mask = 0x01u
        };
        CHECK(sim_board_schedule_fault(&sim, &f_pg0));
        uint8_t g0 = 0u, g1 = 0u;
        CHECK(fw_rreg(&hal, 0u, SIM_REG_GPIO, &g0, 1u, NEU_SAMPLE_FALLING_EDGE) == NEU_HAL_OK);
        CHECK(fw_rreg(&hal, 1u, SIM_REG_GPIO, &g1, 1u, NEU_SAMPLE_FALLING_EDGE) == NEU_HAL_OK);
        CHECK(g0 == 0x5Fu); /* Base: 0101 + 1111 */
        CHECK(g1 == 0xBFu); /* Exp:  1011 + 1111 */
        CHECK(sim_board_violation_count(&sim) == 0u);
    }
}

int main(void) {
    RUN_TEST(test_if_en_buffers_and_power_on);
    RUN_TEST(test_clean_bench_c3_e3_stack);
    RUN_TEST(test_solo_board_without_expansion);
    RUN_TEST(test_ads1299_commands_and_modes);
    RUN_TEST(test_drdy_dynamics_and_mid_read_update);
    RUN_TEST(test_known_signals_and_internal_monitors);
    RUN_TEST(test_clock_ppm_and_tick_wrap);
    RUN_TEST(test_all_faults);
    RUN_TEST(test_rule_checker_catches_all_violations);
    RUN_TEST(test_a6b_gpio2_pg_local_and_gpio1_marker);

    printf("SUMMARY: %d/%d tests passed (%d failed)\n",
           g_tests_run - g_tests_failed, g_tests_run, g_tests_failed);
    return (g_tests_failed == 0) ? 0 : 1;
}
