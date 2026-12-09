/* Host tests for the portable start-up, acquisition, checks and recovery code against the
 * simulated 1-3 module ADS1299-6 stack (sim_stack.c). Required by A0_7_FIRMWARE_PROMPT §7. */

#include "neuronic_stack.h"
#include "sim_stack.h"

#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define CHECK(cond)                                                                    \
    do {                                                                               \
        if (!(cond)) {                                                                 \
            fprintf(stderr, "%s:%d: CHECK failed: %s\n", __FILE__, __LINE__, #cond);   \
            fprintf(stderr, "  last log: %s\n", rig->sim.last_log);                    \
            sim_print_violations(&rig->sim);                                           \
            exit(1);                                                                   \
        }                                                                              \
    } while (0)

typedef struct {
    sim_t sim;
    neuronic_stack_t stack;
    neuronic_ring_t ring;
    neuronic_mvdd_report_t mvdd[32];
    int nmvdd;
    neuronic_frame_t frames[4096];
    int nframes;
} rig_t;

static rig_t *rig;

static void on_mvdd(void *user, const neuronic_mvdd_report_t *report)
{
    rig_t *r = user;
    if (r->nmvdd < 32) {
        r->mvdd[r->nmvdd++] = *report;
    }
}

static void rig_reset(void)
{
    memset(rig, 0, sizeof(*rig));
    sim_init(&rig->sim);
    neuronic_ring_init(&rig->ring);
}

static void rig_stack(const neuronic_stack_config_t *config)
{
    neuronic_stack_init(&rig->stack, &rig->sim.hal, config);
    rig->stack.on_mvdd = on_mvdd;
    rig->stack.user = rig;
    CHECK(neuronic_stack_boot_pins(&rig->stack) == NEURONIC_OK);
}

static void rig_default(uint8_t bitmap)
{
    rig_reset();
    sim_a07_stack(&rig->sim, bitmap);
    const neuronic_stack_config_t config = sim_default_config();
    rig_stack(&config);
}

static void drain(void)
{
    neuronic_frame_t frame;
    while (neuronic_ring_pop(&rig->ring, &frame)) {
        if (rig->nframes < 4096) {
            rig->frames[rig->nframes++] = frame;
        }
    }
}

static int run_steps(int count, int *recovered, int *failed)
{
    int frames = 0;
    for (int i = 0; i < count; ++i) {
        const neuronic_step_t step = neuronic_stack_step(&rig->stack, &rig->ring);
        if (step == NEURONIC_STEP_FRAME) {
            ++frames;
        } else if (step == NEURONIC_STEP_RECOVERED && recovered != NULL) {
            ++*recovered;
        } else if (step == NEURONIC_STEP_FAILED) {
            if (failed != NULL) {
                ++*failed;
            }
            break;
        }
        drain();
    }
    drain();
    return frames;
}

static void wake_mode_start(uint32_t session)
{
    CHECK(neuronic_stack_wake(&rig->stack) == NEURONIC_OK);
    CHECK(neuronic_stack_apply_mode(&rig->stack, NEURONIC_MODE_NORMAL) == NEURONIC_OK);
    CHECK(neuronic_stack_start(&rig->stack, session) == NEURONIC_OK);
}

static bool violation_contains(const char *needle)
{
    for (int i = 0; i < rig->sim.nviol; ++i) {
        if (strstr(rig->sim.violations[i], needle) != NULL) {
            return true;
        }
    }
    return false;
}

static uint64_t gconv_of_frame(const neuronic_frame_t *frame)
{
    const uint32_t seq = frame->drdy_index + rig->stack.seq_origin;
    return rig->sim.gconv_of_seq[seq % 4096u];
}

/* Raw bytes in each frame equal the bytes the simulated devices shifted out. */
static void check_raw_unmodified(void)
{
    for (int f = 0; f < rig->nframes; ++f) {
        const neuronic_frame_t *frame = &rig->frames[f];
        const uint32_t seq = frame->drdy_index + rig->stack.seq_origin;
        uint8_t expected[NEURONIC_RAW_MAX];
        uint8_t len = 0;
        for (int i = 0; i < rig->sim.nserved; ++i) {
            if (rig->sim.served[i].seq == seq) {
                memcpy(expected + len, rig->sim.served[i].bytes, rig->sim.served[i].len);
                len = (uint8_t)(len + rig->sim.served[i].len);
            }
        }
        CHECK(len == frame->raw_len);
        CHECK(memcmp(expected, frame->raw, len) == 0);
    }
}

/* ------------------------------------------------------------------ bus rules -------- */

static void test_boot_pins_and_wake_sequence(void)
{
    rig_default(0x07);
    const sim_t *s = &rig->sim;
    CHECK(s->mode[NEURONIC_PIN_IF_EN] == NEURONIC_PIN_OUTPUT_LOW);
    CHECK(s->mode[NEURONIC_PIN_MISO] == NEURONIC_PIN_INPUT_PULLDOWN);
    CHECK(s->mode[NEURONIC_PIN_DRDY] == NEURONIC_PIN_INPUT_PULLDOWN);
    CHECK(s->mode[NEURONIC_PIN_CS1] == NEURONIC_PIN_OUTPUT_HIGH);
    CHECK(s->mode[NEURONIC_PIN_CS2] == NEURONIC_PIN_OUTPUT_HIGH);
    CHECK(s->mode[NEURONIC_PIN_CS3] == NEURONIC_PIN_INPUT_PULLUP);
    CHECK(s->mode[NEURONIC_PIN_START] == NEURONIC_PIN_OUTPUT_LOW);
    CHECK(s->spi_calls == 0u);

    CHECK(neuronic_stack_wake(&rig->stack) == NEURONIC_OK);
    CHECK(rig->sim.nviol == 0);
    /* Two RESET_N pulses (c'): exploratory then initialization; the second is compliant. */
    CHECK(rig->sim.resets == 2u);
    CHECK(rig->sim.compliant_resets >= 1u);
    CHECK(rig->sim.last_compliant_ns == rig->sim.last_reset_ns);
    CHECK(rig->sim.mode[NEURONIC_PIN_CS3] == NEURONIC_PIN_OUTPUT_HIGH);
    CHECK(rig->sim.eff[NEURONIC_PIN_IF_EN] == 1);
    /* WAKE spends two full VCAP1 budgets plus the 1 s reference wait. */
    CHECK(sim_now_us(&rig->sim) >= 7000000u);
    puts("PASS boot pins, then WAKE with no SPI before the first reset and a compliant init reset");
}

static void test_oracle_detects_violations(void)
{
    /* The simulator must catch each bus-rule violation, otherwise "no violations" is empty. */
    rig_default(0x07);
    neuronic_hal_t *h = &rig->sim.hal;
    uint8_t byte = NEURONIC_ADS_SDATAC;
    h->pin_write(h->ctx, NEURONIC_PIN_CS1, 0);
    h->spi_transfer(h->ctx, &byte, NULL, 1);
    CHECK(violation_contains("SCLK while IF_EN is low"));
    h->pin_write(h->ctx, NEURONIC_PIN_CS2, 0);
    CHECK(violation_contains("asserted while CS1 is low"));
    h->pin_write(h->ctx, NEURONIC_PIN_CS1, 1);
    h->pin_write(h->ctx, NEURONIC_PIN_CS2, 1);
    h->pin_write(h->ctx, NEURONIC_PIN_IF_EN, 1);
    h->pin_write(h->ctx, NEURONIC_PIN_PWDN_N, 1);
    h->pin_write(h->ctx, NEURONIC_PIN_RESET_N, 1);
    h->pin_write(h->ctx, NEURONIC_PIN_CS1, 0);
    h->spi_transfer(h->ctx, &byte, NULL, 1);
    CHECK(violation_contains("SPI before the first RESET_N pulse"));
    h->pin_write(h->ctx, NEURONIC_PIN_CS1, 1);
    h->pin_mode(h->ctx, NEURONIC_PIN_CS3, NEURONIC_PIN_OUTPUT_HIGH);
    CHECK(violation_contains("GPIO49 (CS3) made an output"));
    puts("PASS simulator oracle detects two CS low, SCLK with IF_EN low, early SPI, early GPIO49");
}

static void test_plain_c_fails_where_c_prime_passes(void)
{
    /* Stack switched on 1 s after WAKE: the clock starts late and VCAP1 charges late. */
    rig_default(0x07);
    rig->sim.stack_on_ns = 1000000000ull;
    neuronic_hal_t *h = &rig->sim.hal;
    /* Plain (c): fixed wait from PWDN_N, one reset, ID, then configure. */
    h->pin_write(h->ctx, NEURONIC_PIN_IF_EN, 1);
    h->pin_write(h->ctx, NEURONIC_PIN_PWDN_N, 1);
    h->pin_write(h->ctx, NEURONIC_PIN_RESET_N, 1);
    h->sleep_ms(h->ctx, 3000);
    h->pin_write(h->ctx, NEURONIC_PIN_RESET_N, 0);
    h->delay_us(h->ctx, 10);
    h->pin_write(h->ctx, NEURONIC_PIN_RESET_N, 1);
    h->delay_us(h->ctx, 50);
    const uint8_t sdatac = NEURONIC_ADS_SDATAC;
    const uint8_t rreg[2] = {NEURONIC_ADS_RREG, 0x00};
    const uint8_t wreg[3] = {NEURONIC_ADS_WREG | 0x03u, 0x00, 0xE8};
    uint8_t id = 0;
    h->pin_write(h->ctx, NEURONIC_PIN_CS1, 0);
    h->delay_us(h->ctx, 2);
    h->spi_transfer(h->ctx, &sdatac, NULL, 1);
    h->delay_us(h->ctx, 3);
    h->pin_write(h->ctx, NEURONIC_PIN_CS1, 1);
    h->delay_us(h->ctx, 2);
    h->pin_write(h->ctx, NEURONIC_PIN_CS1, 0);
    h->delay_us(h->ctx, 2);
    h->spi_transfer(h->ctx, &rreg[0], NULL, 1);
    h->delay_us(h->ctx, 3);
    h->spi_transfer(h->ctx, &rreg[1], NULL, 1);
    h->delay_us(h->ctx, 3);
    h->spi_transfer(h->ctx, NULL, &id, 1);
    h->delay_us(h->ctx, 3);
    h->pin_write(h->ctx, NEURONIC_PIN_CS1, 1);
    h->delay_us(h->ctx, 2);
    CHECK((id & 0x1Fu) == NEURONIC_ID_ADS1299_6); /* the ID still reads valid */
    CHECK(rig->sim.compliant_resets == 0u);         /* but the reset was premature */
    h->pin_write(h->ctx, NEURONIC_PIN_CS1, 0);
    h->delay_us(h->ctx, 2);
    for (int i = 0; i < 3; ++i) {
        h->spi_transfer(h->ctx, &wreg[i], NULL, 1);
        h->delay_us(h->ctx, 3);
    }
    h->pin_write(h->ctx, NEURONIC_PIN_CS1, 1);
    CHECK(violation_contains("after a non-compliant reset"));

    /* (c') on the same late stack: no violation. */
    rig_default(0x07);
    rig->sim.stack_on_ns = 1000000000ull;
    CHECK(neuronic_stack_wake(&rig->stack) == NEURONIC_OK);
    CHECK(rig->sim.nviol == 0);
    CHECK(rig->sim.compliant_resets == 1u); /* only the initialization reset is compliant */

    /* Clock arriving 75 ms before the first reset (< tPOR): (c') still configures safely. */
    rig_default(0x03);
    rig->sim.stack_on_ns = 2900000000ull;
    CHECK(neuronic_stack_wake(&rig->stack) == NEURONIC_OK);
    CHECK(rig->sim.nviol == 0);
    puts("PASS late clock: plain (c) writes after a premature reset; (c') configures after a compliant one");
}

static void test_register_guard(void)
{
    for (int variant = 5; variant <= 7; variant += 2) {
        const neuronic_variant_t v = (neuronic_variant_t)variant;
        for (unsigned value = 0; value < 256u; ++value) {
            const uint8_t b = (uint8_t)value;
            /* A0.7 never writes GPIO (REV-10); A0.5 keeps the milestone-1 0x0F write. */
            assert(neuronic_register_write_allowed(v, 0x14, b) ==
                   (v == NEURONIC_VARIANT_A05 && b == 0x0Fu));
            assert(neuronic_register_write_allowed(v, 0x03, b) == (b == 0xE8u));
            assert(!neuronic_register_write_allowed(v, 0x00, b));
            assert(!neuronic_register_write_allowed(v, 0x12, b));
            assert(!neuronic_register_write_allowed(v, 0x13, b));
            for (uint8_t reg = 0x0D; reg <= 0x11; ++reg) {
                assert(neuronic_register_write_allowed(v, reg, b) == (b == 0u));
            }
            assert(neuronic_register_write_allowed(v, 0x04, b) == (b == 0u));
            assert(neuronic_register_write_allowed(v, 0x17, b) == (b == 0u));
            assert(neuronic_register_write_allowed(v, 0x15, b) == (b == 0u));
            const uint8_t mux = b & 7u;
            const bool channel_ok = mux != 2u && mux != 6u && mux != 7u && (b & 0x08u) == 0u &&
                                    ((b >> 4) & 7u) != 7u;
            for (uint8_t reg = 0x05; reg <= 0x0A; ++reg) {
                assert(neuronic_register_write_allowed(v, reg, b) == channel_ok);
            }
            const bool ch78 = v == NEURONIC_VARIANT_A05 && channel_ok;
            assert(neuronic_register_write_allowed(v, 0x0B, b) == ch78);
            assert(neuronic_register_write_allowed(v, 0x0C, b) == ch78);
            assert(neuronic_register_write_allowed(v, 0x01, b) == (b == 0x96u || b == 0x95u || b == 0x94u));
        }
    }
    assert(!neuronic_register_write_allowed(NEURONIC_VARIANT_NONE, 0x14, 0x0F));

    rig_default(0x07);
    CHECK(neuronic_stack_wake(&rig->stack) == NEURONIC_OK);
    const uint32_t before = rig->sim.wreg_bytes;
    const uint32_t calls = rig->sim.spi_calls;
    const uint8_t gpio2_output = 0x0D;
    const uint8_t ch7 = 0x50;
    const uint8_t bias_on = 0xEC;
    const uint8_t loff = 0xFF;
    const uint8_t mixed[3] = {0x50, 0x56, 0x50}; /* one bias-drive MUX byte */
    CHECK(neuronic_stack_write_registers(&rig->stack, 1, 0x14, &gpio2_output, 1) == NEURONIC_ERR_REFUSED);
    const uint8_t gpio_inputs = 0x0F;
    CHECK(neuronic_stack_write_registers(&rig->stack, 2, 0x14, &gpio_inputs, 1) == NEURONIC_ERR_REFUSED);
    CHECK(neuronic_stack_write_registers(&rig->stack, 2, 0x0B, &ch7, 1) == NEURONIC_ERR_REFUSED);
    CHECK(neuronic_stack_write_registers(&rig->stack, 3, 0x03, &bias_on, 1) == NEURONIC_ERR_REFUSED);
    CHECK(neuronic_stack_write_registers(&rig->stack, 1, 0x0F, &loff, 1) == NEURONIC_ERR_REFUSED);
    CHECK(neuronic_stack_write_registers(&rig->stack, 1, 0x05, mixed, 3) == NEURONIC_ERR_REFUSED);
    CHECK(rig->sim.wreg_bytes == before && rig->sim.spi_calls == calls);
    CHECK(neuronic_stack_apply_mode(&rig->stack, NEURONIC_MODE_NORMAL) == NEURONIC_OK);
    for (int slot = 0; slot < 3; ++slot) {
        CHECK(rig->sim.dev[slot].ch78_writes == 0u);
        for (int ch = 0; ch < 6; ++ch) {
            CHECK(rig->sim.dev[slot].regs[0x05 + ch] == 0x50u);
        }
        CHECK((rig->sim.dev[slot].regs[0x14] & 0x0Fu) == 0x0Fu);
        CHECK(rig->sim.dev[slot].regs[0x03] == 0xE8u);
        CHECK(rig->sim.dev[slot].regs[0x0D] == 0u && rig->sim.dev[slot].regs[0x0F] == 0u);
    }
    CHECK(rig->sim.nviol == 0);

    neuronic_command_t command;
    assert(!neuronic_parse_command("MODE BIAS", &command));
    assert(!neuronic_parse_command("BIAS ON", &command));
    assert(!neuronic_parse_command("LOFF ON", &command));
    assert(!neuronic_parse_command("WREG 14 0D", &command));
    puts("PASS register guard: no ADS GPIO output, CH7/8SET, bias or lead-off write reaches the bus");
}

/* ------------------------------------------------------------------ detection -------- */

static void test_detection_matrix(void)
{
    const uint8_t maps[] = {0x01, 0x03, 0x05, 0x07};
    for (size_t i = 0; i < sizeof(maps); ++i) {
        rig_default(maps[i]);
        CHECK(neuronic_stack_wake(&rig->stack) == NEURONIC_OK);
        CHECK(rig->stack.variant == NEURONIC_VARIANT_A07);
        CHECK(rig->stack.slot_bitmap == maps[i]);
        CHECK(rig->stack.device_bytes == 21u);
        CHECK(rig->nmvdd == 1 && rig->mvdd[0].phase == NEURONIC_MVDD_PHASE_INIT);
        CHECK(rig->mvdd[0].count == neuronic_slot_count(maps[i]));
        for (int e = 0; e < rig->mvdd[0].count; ++e) {
            const neuronic_mvdd_entry_t *entry = &rig->mvdd[0].entries[e];
            CHECK(entry->flags == 0u);
            CHECK(entry->avdd_mv >= 4990u && entry->avdd_mv <= 5010u);
            CHECK(entry->dvdd_mv >= 3290u && entry->dvdd_mv <= 3310u);
        }
        CHECK(rig->sim.nviol == 0);
    }
    puts("PASS detection: base alone, base+2, base+3 (gap), all three; MVDD per module");
}

static void test_detection_a05(void)
{
    rig_reset();
    sim_a05_board(&rig->sim);
    const neuronic_stack_config_t config = sim_default_config();
    rig_stack(&config);
    CHECK(neuronic_stack_wake(&rig->stack) == NEURONIC_OK);
    CHECK(rig->stack.variant == NEURONIC_VARIANT_A05);
    CHECK(rig->stack.slot_bitmap == 0x01u && rig->stack.device_bytes == 27u);
    CHECK(rig->sim.mode[NEURONIC_PIN_CS3] == NEURONIC_PIN_INPUT_PULLUP);
    CHECK(rig->nmvdd == 0);
    CHECK(neuronic_stack_apply_mode(&rig->stack, NEURONIC_MODE_NORMAL) == NEURONIC_OK);
    for (int ch = 0; ch < 8; ++ch) {
        CHECK(rig->sim.dev[0].regs[0x05 + ch] == 0x50u);
    }
    CHECK(neuronic_stack_start(&rig->stack, 7) == NEURONIC_OK);
    CHECK(run_steps(60, NULL, NULL) > 40);
    CHECK(neuronic_stack_stop(&rig->stack, &rig->ring) == NEURONIC_OK);
    drain();
    CHECK(rig->nframes > 40);
    for (int f = 0; f < rig->nframes; ++f) {
        CHECK(rig->frames[f].raw_len == 27u && rig->frames[f].variant == NEURONIC_VARIANT_A05);
        CHECK(rig->frames[f].flags == 0u);
        uint8_t wire[NEURONIC_V1_FRAME_WIRE_SIZE];
        CHECK(neuronic_v1_frame_encode(&rig->frames[f], wire));
    }
    check_raw_unmodified();
    CHECK(rig->sim.nviol == 0);
    puts("PASS A0.5 (0x1E, 27-byte frame): single CS, GPIO49 untouched, no MVDD automation");
}

static void expect_wake_failure(neuronic_result_t expected, const char *message_part)
{
    const neuronic_result_t r = neuronic_stack_wake(&rig->stack);
    CHECK(r == expected);
    CHECK(strstr(rig->stack.message, message_part) != NULL);
    CHECK(rig->sim.eff[NEURONIC_PIN_IF_EN] == 0);
    CHECK(rig->sim.mode[NEURONIC_PIN_CS3] == NEURONIC_PIN_INPUT_PULLUP);
    /* Every failure returns the SPI pins to GPIO too (the ESP HAL frees the bus). */
    CHECK(rig->sim.mode[NEURONIC_PIN_SCLK] == NEURONIC_PIN_OUTPUT_LOW && rig->sim.level[NEURONIC_PIN_SCLK] == 0);
    CHECK(rig->sim.mode[NEURONIC_PIN_MOSI] == NEURONIC_PIN_OUTPUT_LOW && rig->sim.level[NEURONIC_PIN_MOSI] == 0);
    CHECK(rig->sim.mode[NEURONIC_PIN_MISO] == NEURONIC_PIN_INPUT_PULLDOWN);
    CHECK(rig->stack.state == NEURONIC_STACK_OFF);
    CHECK(rig->stack.variant == NEURONIC_VARIANT_NONE || expected == NEURONIC_ERR_BOARD);
    const uint32_t calls = rig->sim.spi_calls;
    uint8_t regs[24];
    CHECK(neuronic_stack_regdump(&rig->stack, 1, regs) == NEURONIC_ERR_STATE);
    CHECK(neuronic_stack_start(&rig->stack, 1) == NEURONIC_ERR_STATE);
    CHECK(rig->sim.spi_calls == calls); /* nothing clocks while IF_EN is low */
    CHECK(rig->sim.nviol == 0);
}

static void test_detection_failures(void)
{
    rig_reset();
    sim_fit(&rig->sim, 1, 0x3D, 0, false); /* A0.6 board or base missing R83 */
    sim_fit(&rig->sim, 2, 0x3D, 2, false);
    neuronic_stack_config_t config = sim_default_config();
    rig_stack(&config);
    expect_wake_failure(NEURONIC_ERR_AMBIGUOUS, "ambiguous");

    rig_reset();
    sim_a07_stack(&rig->sim, 0x06); /* expansions without the base */
    rig_stack(&config);
    expect_wake_failure(NEURONIC_ERR_NO_CLOCK, "stack power not good");

    rig_reset();
    sim_a07_stack(&rig->sim, 0x07);
    rig->sim.stack_on_ns = SIM_NEVER; /* SW1 open */
    rig_stack(&config);
    expect_wake_failure(NEURONIC_ERR_NO_CLOCK, "Check SW1, TP2 and TP9");

    rig_reset();
    sim_a07_stack(&rig->sim, 0x01);
    rig->sim.dev[0].miso_stuck_high = true; /* 0xFF */
    rig_stack(&config);
    expect_wake_failure(NEURONIC_ERR_NO_CLOCK, "0xFF");

    rig_reset();
    sim_fit(&rig->sim, 1, 0x3D, 2, false); /* expansion strap on CS1 */
    rig_stack(&config);
    expect_wake_failure(NEURONIC_ERR_BOARD, "slot code 2");

    rig_reset();
    sim_a07_stack(&rig->sim, 0x01);
    sim_fit(&rig->sim, 2, 0x3D, 1, false); /* second base on CS2 */
    rig_stack(&config);
    expect_wake_failure(NEURONIC_ERR_BOARD, "CS2 returned ID 0x3D GPIO 0x7F");

    rig_reset();
    sim_a07_stack(&rig->sim, 0x03);
    sim_fit(&rig->sim, 3, 0x3D, 2, false); /* slot-2 strap on CS3 */
    rig_stack(&config);
    expect_wake_failure(NEURONIC_ERR_BOARD, "CS3");

    rig_reset();
    sim_a07_stack(&rig->sim, 0x01);
    sim_fit(&rig->sim, 2, 0x3D, 2, false);
    rig->sim.dev[1].miso_stuck_high = true; /* 0xFF on an expansion */
    rig_stack(&config);
    expect_wake_failure(NEURONIC_ERR_BOARD, "0xFF");

    rig_reset();
    sim_fit(&rig->sim, 1, 0x3C, 1, false); /* ADS1299-4 */
    rig_stack(&config);
    expect_wake_failure(NEURONIC_ERR_BOARD, "unsupported");

    rig_reset();
    sim_a07_stack(&rig->sim, 0x01);
    rig->sim.dev[0].status_reversed = true;
    rig_stack(&config);
    expect_wake_failure(NEURONIC_ERR_BOARD, "status-word slot code");
    puts("PASS detection failures: ambiguous 0x1D+00, missing base, SW1 open, 0x00/0xFF, wrong codes, P-01 order");
}

static void test_enumeration_pg_transient_and_avdd_low(void)
{
    rig_default(0x03);
    rig->sim.dev[1].pg_register_low = true;
    rig->sim.dev[1].avdd_mv = 4700;
    CHECK(neuronic_stack_wake(&rig->stack) == NEURONIC_OK);
    CHECK(strstr(rig->stack.message, "GPIO2 low seen during enumeration (transient)") != NULL);
    CHECK(strstr(rig->stack.message, "AVDD LOW") != NULL);
    CHECK((rig->mvdd[0].entries[1].flags & NEURONIC_MVDD_AVDD_LOW) != 0u);
    CHECK((rig->mvdd[0].entries[0].flags & NEURONIC_MVDD_AVDD_LOW) == 0u);
    CHECK(neuronic_stack_apply_mode(&rig->stack, NEURONIC_MODE_SHORT) == NEURONIC_OK);
    CHECK(neuronic_stack_start(&rig->stack, 3) == NEURONIC_OK);
    CHECK((rig->stack.stats.session_flags & NEURONIC_SESSION_AVDD_LOW) != 0u);
    CHECK(rig->sim.nviol == 0);
    puts("PASS GPIO2 low during enumeration reported as transient; AVDD < 4.75 V flagged");
}

/* ------------------------------------------------------------------ acquisition ------ */

static void test_acquisition(uint8_t bitmap)
{
    rig_default(bitmap);
    wake_mode_start(0x1234u);
    CHECK(rig->nmvdd == 2 && rig->mvdd[1].phase == NEURONIC_MVDD_PHASE_START);
    CHECK(rig->mvdd[1].session_id == 0x1234u);
    const int frames = run_steps(500, NULL, NULL);
    CHECK(neuronic_stack_stop(&rig->stack, &rig->ring) == NEURONIC_OK);
    drain();
    CHECK(rig->nmvdd == 3 && rig->mvdd[2].phase == NEURONIC_MVDD_PHASE_STOP);
    CHECK(frames == 495); /* 500 DRDYs minus 5 settling frames */
    CHECK(rig->nframes == 495);
    CHECK(rig->stack.stats.frames_discarded == 5u);
    CHECK(rig->stack.stats.base.late_reads == 0u && rig->sim.late_reads == 0u);
    const uint8_t n = neuronic_slot_count(bitmap);
    for (int f = 0; f < rig->nframes; ++f) {
        const neuronic_frame_t *frame = &rig->frames[f];
        CHECK(frame->drdy_index == (uint32_t)(5 + f));
        if (f > 0) {
            const uint64_t dt = frame->t_us - rig->frames[f - 1].t_us;
            CHECK(dt >= 3999u && dt <= 4001u);
        }
        CHECK(frame->flags == 0u);
        CHECK(frame->raw_len == 21u * n);
        CHECK(frame->slot_bitmap == bitmap && frame->variant == NEURONIC_VARIANT_A07);
        CHECK(frame->session_id == 0x1234u && frame->epoch == 0u);
    }
    check_raw_unmodified();
    CHECK(rig->sim.nviol == 0);
    printf("PASS acquisition N=%u (slots 0x%X): 5 settling frames discarded, raw bytes unmodified\n",
           n, bitmap);
}

static int find_frame_with_gconv(uint64_t gconv)
{
    for (int f = 0; f < rig->nframes; ++f) {
        if (gconv_of_frame(&rig->frames[f]) == gconv) {
            return f;
        }
    }
    return -1;
}

static void test_frame_flags(void)
{
    rig_default(0x07);
    wake_mode_start(9);
    run_steps(20, NULL, NULL);
    const int64_t g = (int64_t)rig->sim.gconv;
    rig->sim.dev[1].gpio2_low_at = g + 5;
    rig->sim.dev[2].code_wrong_at = g + 7;
    rig->sim.dev[1].stall_from = g + 10;
    run_steps(15, NULL, NULL); /* through g+15 */
    rig->sim.dev[1].stall_from = -1;
    rig->sim.dev[2].railed = true; /* railed module repeats bytes but is not stalled */
    run_steps(10, NULL, NULL);
    rig->sim.dev[2].railed = false;
    const int64_t r = (int64_t)rig->sim.gconv + 3;
    rig->sim.ref_fault_from = r;
    run_steps(6, NULL, NULL);
    rig->sim.ref_fault_from = -1;
    run_steps(4, NULL, NULL);
    CHECK(neuronic_stack_stop(&rig->stack, &rig->ring) == NEURONIC_OK);
    drain();

    int f = find_frame_with_gconv((uint64_t)(g + 5));
    CHECK(f >= 0 && rig->frames[f].flags == NEURONIC_FLAG_GPIO2_LOW);
    f = find_frame_with_gconv((uint64_t)(g + 7));
    CHECK(f >= 0 && rig->frames[f].flags == NEURONIC_FLAG_SLOT_MISMATCH);
    f = find_frame_with_gconv((uint64_t)(g + 9));
    CHECK(f >= 0 && rig->frames[f].flags == 0u); /* last fresh conversion */
    for (int64_t k = g + 10; k <= g + 15; ++k) { /* conversion g+10 onwards repeats g+9 */
        f = find_frame_with_gconv((uint64_t)k);
        CHECK(f >= 0 && rig->frames[f].flags == NEURONIC_FLAG_STALLED);
    }
    CHECK(rig->stack.stats.slot_stalled[1] == 6u && rig->stack.stats.slot_stalled[2] == 0u);
    CHECK(rig->stack.stats.slot_gpio2_low[1] == 1u && rig->stack.stats.slot_mismatch[2] == 1u);
    for (int64_t k = r; k < r + 3; ++k) {
        f = find_frame_with_gconv((uint64_t)k);
        CHECK(f >= 0 && rig->frames[f].flags == NEURONIC_FLAG_REF_FAULT);
    }
    CHECK(rig->stack.stats.ref_faults >= 3u);
    for (int i = 0; i < rig->nframes; ++i) {
        CHECK((rig->frames[i].flags & (NEURONIC_FLAG_STATUS_BAD | NEURONIC_FLAG_MARK_DISAGREE)) == 0u);
    }
    check_raw_unmodified();
    CHECK(rig->sim.nviol == 0);
    puts("PASS frame flags: GPIO2_LOW, SLOT_MISMATCH, STALLED vs railed, REF_FAULT; raw unchanged");
}

static void test_mark_rules(void)
{
    const neuronic_mark_class_t N = NEURONIC_MARK_NONE;
    const neuronic_mark_class_t L = NEURONIC_MARK_LOW;
    const neuronic_mark_class_t H = NEURONIC_MARK_HIGH;
    const neuronic_mark_class_t D = NEURONIC_MARK_DISAGREE;
    assert(!neuronic_mark_flag(H, L, L));
    assert(!neuronic_mark_flag(H, D, L)); /* edge split */
    assert(!neuronic_mark_flag(L, D, H));
    assert(neuronic_mark_flag(H, D, H));  /* glitch, no level change */
    assert(neuronic_mark_flag(H, D, D));  /* persists */
    assert(neuronic_mark_flag(D, D, L));
    assert(!neuronic_mark_flag(N, D, L)); /* first frame of an epoch */
    assert(neuronic_mark_flag(L, D, N));  /* nothing follows */

    rig_default(0x07);
    wake_mode_start(10);
    run_steps(20, NULL, NULL);
    int64_t g = (int64_t)rig->sim.gconv;
    rig->sim.dev[2].mark_lag = 1;
    sim_toggle_mark(&rig->sim, g + 5); /* slot 3 sees the edge one sample late */
    run_steps(10, NULL, NULL);
    sim_toggle_mark(&rig->sim, g + 12);
    run_steps(10, NULL, NULL);
    const uint32_t disagree_after_edges = rig->stack.stats.mark_disagree;
    g = (int64_t)rig->sim.gconv;
    rig->sim.dev[2].mark_lag = 3; /* three-sample split: a real disagreement */
    sim_toggle_mark(&rig->sim, g + 4);
    run_steps(12, NULL, NULL);
    CHECK(neuronic_stack_stop(&rig->stack, &rig->ring) == NEURONIC_OK);
    drain();
    CHECK(disagree_after_edges == 0u);
    CHECK(rig->stack.stats.mark_disagree == 3u);
    for (int64_t k = g + 4; k < g + 7; ++k) {
        const int f = find_frame_with_gconv((uint64_t)k);
        CHECK(f >= 0 && rig->frames[f].flags == NEURONIC_FLAG_MARK_DISAGREE);
    }
    CHECK(rig->sim.nviol == 0);
    puts("PASS MARK agreement: one-sample edge split tolerated, longer split flagged");
}

static void test_late_read_flag(void)
{
    rig_default(0x07);
    wake_mode_start(11);
    run_steps(10, NULL, NULL);
    rig->sim.slow_read_ns = 3900000u; /* the first frame read slips past the next update */
    CHECK(neuronic_stack_step(&rig->stack, &rig->ring) == NEURONIC_STEP_FRAME);
    rig->sim.slow_read_ns = 0;
    run_steps(10, NULL, NULL);
    CHECK(neuronic_stack_stop(&rig->stack, &rig->ring) == NEURONIC_OK);
    drain();
    CHECK(rig->sim.late_reads >= 1u);
    CHECK(rig->stack.stats.base.late_reads >= 1u);
    int late = 0;
    for (int f = 0; f < rig->nframes; ++f) {
        late += (rig->frames[f].flags & NEURONIC_FLAG_LATE) != 0u;
    }
    CHECK(late >= 1);
    CHECK(rig->stack.stats.drdy_timeouts == 0u);
    puts("PASS a read that crosses the next update is flagged LATE");
}

/* ------------------------------------------------------------------ recovery --------- */

static int last_frame_of_epoch(uint16_t epoch)
{
    int last = -1;
    for (int f = 0; f < rig->nframes; ++f) {
        if (rig->frames[f].epoch == epoch) {
            last = f;
        }
    }
    return last;
}

static void test_recovery_timeout(void)
{
    rig_default(0x07);
    wake_mode_start(12);
    run_steps(50, NULL, NULL);
    const uint32_t last_seq_before = rig->stack.last_event_seq;
    /* PG glitch: U10 holds Y1_OE low for 20 ms (12-28 ms bound). */
    sim_add_clock_stop(&rig->sim, rig->sim.now_ns + 1000000u, 20000000u);
    int recovered = 0;
    int failed = 0;
    run_steps(200, &recovered, &failed);
    CHECK(recovered == 1 && failed == 0);
    CHECK(neuronic_stack_stop(&rig->stack, &rig->ring) == NEURONIC_OK);
    drain();
    const neuronic_stats_v3_t *st = &rig->stack.stats;
    CHECK(st->drdy_timeouts == 1u && st->period_anomalies == 0u);
    CHECK(st->epoch == 1u && st->reinits == 1u);
    CHECK(st->frames_discarded == 5u + 1u + 5u);
    CHECK(st->recovery_attempts_failed == 0u);
    /* The frame read just before the timeout never reaches the ring. */
    const int last0 = last_frame_of_epoch(0);
    CHECK(last0 >= 0);
    /* The frame read at the last good DRDY (held in the one-frame delay line) is dropped. */
    CHECK(rig->frames[last0].drdy_index + rig->stack.seq_origin == last_seq_before - 1u);
    int recovery_reports = 0;
    for (int i = 0; i < rig->nmvdd; ++i) {
        if (rig->mvdd[i].phase == NEURONIC_MVDD_PHASE_RECOVERY) {
            ++recovery_reports;
            CHECK(rig->mvdd[i].epoch == 1u && rig->mvdd[i].count == 3u);
        }
    }
    CHECK(recovery_reports == 1);
    for (int f = last0 + 1; f < rig->nframes; ++f) {
        CHECK(rig->frames[f].epoch == 1u && rig->frames[f].flags == 0u);
    }
    check_raw_unmodified();
    CHECK(rig->sim.nviol == 0);
    puts("PASS DRDY timeout ends the epoch, discards the held frame, re-inits all modules together");
}

static void test_recovery_anomaly(void)
{
    rig_default(0x07);
    wake_mode_start(13);
    run_steps(40, NULL, NULL);
    rig->sim.anomaly_at = (int64_t)rig->sim.gconv + 5;
    rig->sim.anomaly_shift_ns = 20000; /* +0.5 %: inside tolerance */
    run_steps(10, NULL, NULL);
    CHECK(rig->stack.stats.period_anomalies == 0u);
    rig->sim.anomaly_at = (int64_t)rig->sim.gconv + 5;
    rig->sim.anomaly_shift_ns = 80000; /* +2 % */
    int recovered = 0;
    run_steps(100, &recovered, NULL);
    CHECK(recovered == 1);
    CHECK(rig->stack.stats.period_anomalies == 1u && rig->stack.stats.drdy_timeouts == 0u);
    CHECK(rig->stack.stats.epoch == 1u && rig->stack.stats.reinits == 1u);
    CHECK(neuronic_stack_stop(&rig->stack, &rig->ring) == NEURONIC_OK);
    CHECK(rig->sim.nviol == 0);
    puts("PASS period anomaly > 1 % ends the epoch and re-initializes; 0.5 % does not");
}

static void test_recovery_long_outage(void)
{
    rig_default(0x07);
    wake_mode_start(14);
    run_steps(30, NULL, NULL);
    const uint64_t outage_from = rig->sim.now_ns + 1000000u;
    sim_add_outage(&rig->sim, outage_from, 1000000000ull);
    int recovered = 0;
    run_steps(100, &recovered, NULL);
    CHECK(recovered == 1);
    CHECK(rig->stack.stats.recovery_attempts_failed >= 1u);
    CHECK(rig->sim.nviol == 0);
    /* CD-2: with the contract's 1 s after T1 the reset would precede VCAP1 > 1.1 V. The clock
     * was confirmed no earlier than 1.5 s after the outage began. */
    CHECK(!sim_vcap1_ready_at(&rig->sim, outage_from + 1500000000ull + 1000000000ull));
    CHECK(neuronic_stack_stop(&rig->stack, &rig->ring) == NEURONIC_OK);

    /* Same outage with the contract-only rule (VCAP1 wait forced to 1 s): the sim flags it. */
    rig_default(0x07);
    wake_mode_start(15);
    rig->stack.cfg.vcap1_wait_ms = 1000u;
    run_steps(30, NULL, NULL);
    sim_add_outage(&rig->sim, rig->sim.now_ns + 1000000u, 1000000000ull);
    run_steps(100, NULL, NULL);
    CHECK(violation_contains("after a non-compliant reset"));
    puts("PASS long outage: multi-attempt recovery waits the VCAP1 budget (CD-2); 1 s would not");
}

static void test_recovery_terminal(void)
{
    rig_default(0x03);
    wake_mode_start(16);
    run_steps(30, NULL, NULL);
    sim_add_outage(&rig->sim, rig->sim.now_ns + 1000000u, 30000000000ull);
    int failed = 0;
    run_steps(50, NULL, &failed);
    CHECK(failed == 1);
    CHECK(rig->stack.state == NEURONIC_STACK_FAULTED);
    CHECK(rig->sim.eff[NEURONIC_PIN_IF_EN] == 0);
    CHECK((rig->stack.stats.session_flags & NEURONIC_SESSION_FAULTED) != 0u);
    CHECK(rig->stack.stats.recovery_attempts_failed == 6u);
    CHECK(strstr(rig->stack.message, "stack lost") != NULL);
    CHECK(neuronic_stack_step(&rig->stack, &rig->ring) == NEURONIC_STEP_IDLE);
    CHECK(rig->sim.nviol == 0);
    puts("PASS recovery gives up after 6 attempts: IF_EN dropped, session marked faulted");
}

/* ------------------------------------------------------------------ timing budget ---- */

static void test_budget(void)
{
    neuronic_budget_t b;
    assert(neuronic_read_budget(3, 21, 1000000u, 250, &b) && b.fits && b.total_us == 710u);
    assert(neuronic_read_budget(3, 21, 1000000u, 500, &b) && b.fits);
    assert(neuronic_read_budget(3, 21, 1000000u, 1000, &b) && !b.fits);
    assert(neuronic_read_budget(2, 21, 1000000u, 1000, &b) && !b.fits);
    assert(neuronic_read_budget(1, 21, 1000000u, 1000, &b) && b.fits);
    assert(neuronic_read_budget(1, 27, 1000000u, 1000, &b) && b.fits);
    assert(neuronic_read_budget(3, 21, 4000000u, 1000, &b) && b.fits);
    assert(neuronic_settle_frames(250) == 5u && neuronic_settle_frames(500) == 5u &&
           neuronic_settle_frames(1000) == 5u);
    assert(neuronic_period_us(250) == 4000u && neuronic_settle_us(250) == 16005u);

    rig_default(0x07);
    CHECK(neuronic_stack_wake(&rig->stack) == NEURONIC_OK);
    CHECK(neuronic_stack_apply_mode(&rig->stack, NEURONIC_MODE_NORMAL) == NEURONIC_OK);
    CHECK(neuronic_stack_set_rate(&rig->stack, 1000) == NEURONIC_ERR_BUDGET);
    CHECK(strstr(rig->stack.message, "read budget") != NULL);
    CHECK(rig->stack.cfg.rate_sps == 250u);
    CHECK(neuronic_stack_set_sclk(&rig->stack, 2000000u) == NEURONIC_ERR_ARG);
    CHECK(neuronic_stack_set_rate(&rig->stack, 500) == NEURONIC_OK);
    CHECK(rig->sim.dev[0].regs[0x01] == 0x95u && rig->sim.dev[2].regs[0x01] == 0x95u);
    CHECK(neuronic_stack_start(&rig->stack, 17) == NEURONIC_OK);
    CHECK(run_steps(300, NULL, NULL) == 295);
    CHECK(rig->stack.stats.base.late_reads == 0u && rig->sim.late_reads == 0u);
    CHECK(neuronic_stack_set_rate(&rig->stack, 250) == NEURONIC_ERR_STATE);
    CHECK(neuronic_stack_stop(&rig->stack, &rig->ring) == NEURONIC_OK);
    CHECK(rig->sim.nviol == 0);

    rig_default(0x01);
    rig->stack.cfg.sclk_max_hz = 4000000u;
    CHECK(neuronic_stack_wake(&rig->stack) == NEURONIC_OK);
    CHECK(neuronic_stack_set_rate(&rig->stack, 1000) == NEURONIC_OK);
    CHECK(neuronic_stack_apply_mode(&rig->stack, NEURONIC_MODE_SHORT) == NEURONIC_OK);
    CHECK(neuronic_stack_start(&rig->stack, 18) == NEURONIC_OK);
    CHECK(run_steps(300, NULL, NULL) == 295);
    CHECK(rig->sim.late_reads == 0u && rig->sim.nviol == 0);
    puts("PASS read budget: N=3 at 1 MHz fits 250/500 SPS, 1000 SPS refused; N=1 runs at 1000 SPS");
}

static void test_bench_internal_clock(void)
{
    rig_reset();
    sim_a07_stack(&rig->sim, 0x07);
    rig->sim.clock_on_pwdn = true;
    neuronic_stack_config_t config = sim_default_config();
    config.bench_internal_clock = true;
    rig_stack(&config);
    wake_mode_start(19);
    CHECK(rig->stack.slot_bitmap == 0x01u); /* single board only */
    CHECK((rig->stack.stats.session_flags & NEURONIC_SESSION_BENCH_INTERNAL_CLOCK) != 0u);
    run_steps(20, NULL, NULL);
    rig->sim.anomaly_at = (int64_t)rig->sim.gconv + 3;
    rig->sim.anomaly_shift_ns = 80000; /* 2 %: inside the widened internal-clock tolerance */
    run_steps(10, NULL, NULL);
    CHECK(rig->stack.stats.period_anomalies == 0u);
    CHECK(rig->sim.nviol == 0);
    puts("PASS bench internal-clock mode: base only, flagged in STATS, wider period tolerance");
}

int main(void)
{
    rig = calloc(1, sizeof(*rig));
    assert(rig != NULL);
    test_boot_pins_and_wake_sequence();
    test_oracle_detects_violations();
    test_plain_c_fails_where_c_prime_passes();
    test_register_guard();
    test_detection_matrix();
    test_detection_a05();
    test_detection_failures();
    test_enumeration_pg_transient_and_avdd_low();
    test_acquisition(0x01);
    test_acquisition(0x05);
    test_acquisition(0x07);
    test_frame_flags();
    test_mark_rules();
    test_late_read_flag();
    test_recovery_timeout();
    test_recovery_anomaly();
    test_recovery_long_outage();
    test_recovery_terminal();
    test_budget();
    test_bench_internal_clock();
    free(rig);
    puts("All stack tests passed.");
    return 0;
}
