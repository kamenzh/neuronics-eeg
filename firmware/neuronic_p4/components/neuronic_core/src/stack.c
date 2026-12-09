#include "neuronic_stack.h"

#include <stdarg.h>
#include <stdio.h>
#include <string.h>

/* Start-up, enumeration, acquisition and recovery for A0.5 and the A0.7 stack.
 * Sequence and evidence: firmware/A0_7_FIRMWARE.md §1.4 (start-up, option c') and §1.5
 * (recovery). Every register byte passes neuronic_register_write_allowed() before it can
 * reach the bus. No SPI transaction happens before a RESET_N pulse after PWDN_N rises. */

#define MVDD_DISCARD 4u
#define MVDD_AVERAGE 16u
#define BENCH_INTERNAL_CLOCK_EXTRA_PPM 25000u /* internal oscillator +/-2.5 % over temperature */

static void say(neuronic_stack_t *s, const char *format, ...)
{
    va_list args;
    va_start(args, format);
    vsnprintf(s->message, sizeof(s->message), format, args);
    va_end(args);
    if (s->hal->log != NULL) {
        s->hal->log(s->hal->ctx, s->message);
    }
}

static bool slot_present(const neuronic_stack_t *s, uint8_t slot)
{
    return slot >= 1u && slot <= NEURONIC_MAX_SLOTS && ((s->slot_bitmap >> (slot - 1u)) & 1u) != 0u;
}

static neuronic_pin_t cs_pin(uint8_t slot)
{
    return slot == 1u ? NEURONIC_PIN_CS1 : slot == 2u ? NEURONIC_PIN_CS2 : NEURONIC_PIN_CS3;
}

static uint64_t now(const neuronic_stack_t *s)
{
    return s->hal->now_us(s->hal->ctx);
}

/* Waits at least until target_us: an RTOS delay can end up to one tick early. */
static void sleep_until(const neuronic_stack_t *s, uint64_t target_us)
{
    for (uint64_t current = now(s); current < target_us; current = now(s)) {
        const uint64_t ms = (target_us - current + 999u) / 1000u;
        s->hal->sleep_ms(s->hal->ctx, ms > UINT32_MAX ? UINT32_MAX : (uint32_t)ms);
    }
}

/* START low lets the conversion in progress complete [DS-verified SBAS499C §9.4.5 p.36], so
 * one more DRDY edge and data update can follow. Wait it out before the next command, so no
 * update falls inside an SDATAC/RDATAC/WREG and no stale edge reaches the next epoch or MVDD
 * check. After a DRDY edge that conversion ends within one tDR. Before the first edge it is the
 * settling conversion, which ends tSETTLE (about 4 tDR) after START high [DS-verified SBAS499C
 * §9.4.1.1 p.34, Table 7 p.35]; settle_end_us is that time, or 0 once an edge was seen. The
 * quarter period covers clock tolerance [calculated: 6 % of tSETTLE, 25 % of tDR]. */
static void await_conversion_end(const neuronic_stack_t *s, uint64_t settle_end_us)
{
    const uint32_t period = neuronic_period_us(s->cfg.rate_sps);
    uint64_t target = now(s) + period + period / 4u;
    if (settle_end_us != 0u && settle_end_us + period / 4u > target) {
        target = settle_end_us + period / 4u;
    }
    sleep_until(s, target);
}

/* Drop IF_EN first so the bus is isolated, then return every host pin to its boot state. */
static void safe_off(neuronic_stack_t *s, neuronic_stack_state_t next)
{
    const neuronic_hal_t *h = s->hal;
    if (h->drdy_enable != NULL) {
        (void)h->drdy_enable(h->ctx, false);
    }
    (void)h->pin_write(h->ctx, NEURONIC_PIN_IF_EN, 0);
    (void)h->pin_write(h->ctx, NEURONIC_PIN_START, 0);
    (void)h->pin_write(h->ctx, NEURONIC_PIN_RESET_N, 0);
    (void)h->pin_write(h->ctx, NEURONIC_PIN_PWDN_N, 0);
    (void)h->pin_write(h->ctx, NEURONIC_PIN_CS1, 1);
    (void)h->pin_write(h->ctx, NEURONIC_PIN_CS2, 1);
    (void)h->pin_mode(h->ctx, NEURONIC_PIN_CS3, NEURONIC_PIN_INPUT_PULLUP);
    /* Release the SPI pins to plain GPIO (the ESP HAL frees the SPI bus here). */
    (void)h->pin_mode(h->ctx, NEURONIC_PIN_SCLK, NEURONIC_PIN_OUTPUT_LOW);
    (void)h->pin_mode(h->ctx, NEURONIC_PIN_MOSI, NEURONIC_PIN_OUTPUT_LOW);
    (void)h->pin_mode(h->ctx, NEURONIC_PIN_MISO, NEURONIC_PIN_INPUT_PULLDOWN);
    s->cs3_output = false;
    s->mode_applied = false;
    if (s->have_pending) {
        s->stats.frames_discarded++; /* the held frame never reaches the ring */
    }
    s->have_pending = false;
    s->state = next;
    if (next == NEURONIC_STACK_FAULTED) {
        s->stats.session_flags |= NEURONIC_SESSION_FAULTED;
    } else {
        /* OFF: nothing is identified any more, so HELLO reports no variant and the read
         * budget falls back to three modules. FAULTED keeps the identity of the lost session
         * for STATS and HELLO; the next WAKE clears it. */
        s->variant = NEURONIC_VARIANT_NONE;
        s->slot_bitmap = 0;
        s->device_bytes = 0;
        memset(s->slot, 0, sizeof(s->slot));
    }
}

static neuronic_result_t bus_fail(neuronic_stack_t *s, const char *what)
{
    const bool in_session = s->state == NEURONIC_STACK_RUNNING;
    s->stats.base.spi_errors++;
    say(s, "ERR stack communication failed (%s); IF_EN dropped", what);
    safe_off(s, in_session ? NEURONIC_STACK_FAULTED : NEURONIC_STACK_OFF);
    return NEURONIC_ERR_HAL;
}

/* ---- SPI primitives: CS is driven here, one CS low at a time. ---- */

static int cs_select(neuronic_stack_t *s, uint8_t slot)
{
    if (slot < 1u || slot > NEURONIC_MAX_SLOTS || (slot == 3u && !s->cs3_output)) {
        return -1; /* GPIO49 is never driven before the base is confirmed */
    }
    if (s->hal->pin_write(s->hal->ctx, cs_pin(slot), 0) != 0) {
        return -1;
    }
    s->hal->delay_us(s->hal->ctx, NEURONIC_CS_SETUP_US);
    return 0;
}

static int cs_release(neuronic_stack_t *s, uint8_t slot)
{
    s->hal->delay_us(s->hal->ctx, NEURONIC_DECODE_US); /* tSCCS */
    const int error = s->hal->pin_write(s->hal->ctx, cs_pin(slot), 1);
    s->hal->delay_us(s->hal->ctx, NEURONIC_CS_HIGH_US); /* tCSH */
    return error;
}

static int xfer(neuronic_stack_t *s, const uint8_t *tx, uint8_t *rx, size_t len)
{
    return s->hal->spi_transfer(s->hal->ctx, tx, rx, len);
}

static int ads_command(neuronic_stack_t *s, uint8_t slot, uint8_t opcode)
{
    if (cs_select(s, slot) != 0) {
        return -1;
    }
    const int error = xfer(s, &opcode, NULL, 1u);
    const int release = cs_release(s, slot);
    return error != 0 ? error : release;
}

static int ads_rreg(neuronic_stack_t *s, uint8_t slot, uint8_t start, uint8_t count, uint8_t *out)
{
    if (count == 0u || (uint16_t)start + count > NEURONIC_REGISTER_COUNT || cs_select(s, slot) != 0) {
        return -1;
    }
    const uint8_t op[2] = {(uint8_t)(NEURONIC_ADS_RREG | start), (uint8_t)(count - 1u)};
    int error = xfer(s, &op[0], NULL, 1u);
    if (error == 0) {
        s->hal->delay_us(s->hal->ctx, NEURONIC_DECODE_US);
        error = xfer(s, &op[1], NULL, 1u);
    }
    if (error == 0) {
        s->hal->delay_us(s->hal->ctx, NEURONIC_DECODE_US);
        error = xfer(s, NULL, out, count);
    }
    const int release = cs_release(s, slot);
    return error != 0 ? error : release;
}

static int ads_wreg(neuronic_stack_t *s, uint8_t slot, uint8_t start, const uint8_t *values, uint8_t count)
{
    if (cs_select(s, slot) != 0) {
        return -1;
    }
    const uint8_t op[2] = {(uint8_t)(NEURONIC_ADS_WREG | start), (uint8_t)(count - 1u)};
    int error = xfer(s, &op[0], NULL, 1u);
    if (error == 0) {
        s->hal->delay_us(s->hal->ctx, NEURONIC_DECODE_US);
        error = xfer(s, &op[1], NULL, 1u);
    }
    for (uint8_t i = 0; i < count && error == 0; ++i) {
        s->hal->delay_us(s->hal->ctx, NEURONIC_DECODE_US);
        error = xfer(s, &values[i], NULL, 1u);
    }
    const int release = cs_release(s, slot);
    return error != 0 ? error : release;
}

static int ads_read_frame(neuronic_stack_t *s, uint8_t slot, uint8_t *out, uint8_t len)
{
    if (cs_select(s, slot) != 0) {
        return -1;
    }
    const int error = xfer(s, NULL, out, len); /* DIN held low for the whole read */
    const int release = cs_release(s, slot);
    return error != 0 ? error : release;
}

static int ads_rdata(neuronic_stack_t *s, uint8_t slot, uint8_t *out, uint8_t len)
{
    if (cs_select(s, slot) != 0) {
        return -1;
    }
    const uint8_t op = NEURONIC_ADS_RDATA;
    int error = xfer(s, &op, NULL, 1u);
    if (error == 0) {
        s->hal->delay_us(s->hal->ctx, NEURONIC_DECODE_US);
        error = xfer(s, NULL, out, len);
    }
    const int release = cs_release(s, slot);
    return error != 0 ? error : release;
}

static int reset_pulse(neuronic_stack_t *s)
{
    if (s->hal->pin_write(s->hal->ctx, NEURONIC_PIN_RESET_N, 0) != 0) {
        return -1;
    }
    s->hal->delay_us(s->hal->ctx, NEURONIC_RESET_LOW_US);
    if (s->hal->pin_write(s->hal->ctx, NEURONIC_PIN_RESET_N, 1) != 0) {
        return -1;
    }
    s->hal->delay_us(s->hal->ctx, NEURONIC_RESET_RECOVERY_US);
    return 0;
}

static int read_identity(neuronic_stack_t *s, uint8_t slot, uint8_t *id, uint8_t *gpio)
{
    if (ads_command(s, slot, NEURONIC_ADS_SDATAC) != 0 ||
        ads_rreg(s, slot, NEURONIC_ADS_ID_REG, 1u, id) != 0 ||
        ads_rreg(s, slot, NEURONIC_ADS_GPIO_REG, 1u, gpio) != 0) {
        return -1;
    }
    return 0;
}

/* Two identity reads; stable when ID and slot code agree. PG may differ (reported). */
static int read_identity_twice(neuronic_stack_t *s, uint8_t slot, uint8_t *id, uint8_t *gpio, bool *stable)
{
    uint8_t id2 = 0;
    uint8_t gpio2 = 0;
    if (read_identity(s, slot, id, gpio) != 0 || read_identity(s, slot, &id2, &gpio2) != 0) {
        return -1;
    }
    *stable = *id == id2 && neuronic_gpio_slot_code(*gpio) == neuronic_gpio_slot_code(gpio2);
    if (!neuronic_gpio_pg(gpio2)) {
        *gpio = gpio2;
    }
    return 0;
}

/* ---- Guarded register access ---- */

static neuronic_result_t guarded_write(neuronic_stack_t *s,
                                       uint8_t slot,
                                       uint8_t start,
                                       const uint8_t *values,
                                       uint8_t count)
{
    if (!slot_present(s, slot) || values == NULL || count == 0u ||
        (uint16_t)start + count > NEURONIC_REGISTER_COUNT) {
        return NEURONIC_ERR_ARG;
    }
    for (uint8_t i = 0; i < count; ++i) {
        if (!neuronic_register_write_allowed(s->variant, (uint8_t)(start + i), values[i])) {
            say(s, "ERR refused write 0x%02X to register 0x%02X on slot %u (safety guard)",
                values[i], start + i, slot);
            return NEURONIC_ERR_REFUSED;
        }
    }
    if (ads_wreg(s, slot, start, values, count) != 0) {
        return bus_fail(s, "WREG");
    }
    return NEURONIC_OK;
}

static neuronic_result_t readback_fail(neuronic_stack_t *s, uint8_t slot, uint8_t address,
                                       uint8_t wrote, uint8_t read)
{
    s->stats.base.spi_errors++;
    say(s, "ERR read-back slot %u register 0x%02X: wrote 0x%02X, read 0x%02X; IF_EN dropped",
        slot, address, wrote, read);
    safe_off(s, s->state == NEURONIC_STACK_RUNNING ? NEURONIC_STACK_FAULTED : NEURONIC_STACK_OFF);
    return NEURONIC_ERR_READBACK;
}

static neuronic_result_t write_verify(neuronic_stack_t *s, uint8_t slot, uint8_t address, uint8_t value)
{
    neuronic_result_t r = guarded_write(s, slot, address, &value, 1u);
    if (r != NEURONIC_OK) {
        return r;
    }
    uint8_t read = 0;
    if (ads_rreg(s, slot, address, 1u, &read) != 0) {
        return bus_fail(s, "RREG");
    }
    const uint8_t mask = neuronic_readback_mask(s->variant, address);
    if ((read & mask) != (value & mask)) {
        return readback_fail(s, slot, address, value, read);
    }
    return NEURONIC_OK;
}

static neuronic_result_t apply_mode_registers(neuronic_stack_t *s, neuronic_mode_t mode)
{
    uint8_t image[NEURONIC_REGISTER_COUNT];
    if (!neuronic_register_image(s->variant, mode, s->cfg.rate_sps, image)) {
        return NEURONIC_ERR_ARG;
    }
    const uint8_t channels = neuronic_channel_count(s->variant);
    for (uint8_t slot = 1; slot <= NEURONIC_MAX_SLOTS; ++slot) {
        if (!slot_present(s, slot)) {
            continue;
        }
        neuronic_result_t r = guarded_write(s, slot, 0x01u, &image[0x01], 4u); /* CONFIG1..LOFF */
        if (r == NEURONIC_OK) {
            r = guarded_write(s, slot, 0x05u, &image[0x05], channels); /* CH1SET..CHnSET */
        }
        if (r == NEURONIC_OK) {
            r = guarded_write(s, slot, 0x0Du, &image[0x0D], 5u); /* BIAS_SENSP..LOFF_FLIP */
        }
        if (r == NEURONIC_OK) {
            /* A0.7 never writes GPIO (REV-10): MISC1..CONFIG4 only, GPIO is read back. */
            const uint8_t first = s->variant == NEURONIC_VARIANT_A07 ? 0x15u : 0x14u;
            r = guarded_write(s, slot, first, &image[first], (uint8_t)(0x18u - first));
        }
        if (r != NEURONIC_OK) {
            return r;
        }
        neuronic_slot_state_t *state = &s->slot[slot - 1u];
        if (ads_rreg(s, slot, 0x00u, NEURONIC_REGISTER_COUNT, state->registers) != 0) {
            return bus_fail(s, "RREG");
        }
        if (state->registers[0] != state->id) {
            return readback_fail(s, slot, 0x00u, state->id, state->registers[0]);
        }
        for (uint8_t address = 1; address < NEURONIC_REGISTER_COUNT; ++address) {
            const uint8_t mask = neuronic_readback_mask(s->variant, address);
            if ((state->registers[address] & mask) != (image[address] & mask)) {
                return readback_fail(s, slot, address, image[address], state->registers[address]);
            }
        }
        state->registers_valid = true;
    }
    s->mode = mode;
    s->mode_applied = true;
    return NEURONIC_OK;
}

/* ---- MVDD supply check (A0.7, architecture §11 step 5; A0.6 §F method) ---- */

static int32_t channel_code(const uint8_t *device, unsigned channel)
{
    return neuronic_sign_extend_24(device + 3u + 3u * channel);
}

static uint16_t code_to_mv(int64_t code, int64_t multiplier)
{
    /* V = code * 4.5 V / 2^23 at gain 1 [DS-verified SBAS499C Table 9 p.38]; with AVSS = 0,
     * AVDD = 2 V(ch 1,2,5,6) and DVDD = 4 V(ch 3,4) [DS-verified §9.3.1.1.4 p.21]. */
    const int64_t scaled = code * multiplier * 4500;
    const int64_t mv = scaled > 0 ? (scaled + 4194304) / 8388608 : 0;
    return mv > 65535 ? 65535u : (uint16_t)mv;
}

static neuronic_result_t run_mvdd(neuronic_stack_t *s, neuronic_mvdd_phase_t phase)
{
    if (s->variant != NEURONIC_VARIANT_A07) {
        return NEURONIC_OK;
    }
    static const uint8_t mvdd_channels[6] = {0x03, 0x03, 0x03, 0x03, 0x03, 0x03};
    const uint8_t config12[2] = {neuronic_config1_for_rate(s->cfg.rate_sps), 0xC0u};
    for (uint8_t slot = 1; slot <= NEURONIC_MAX_SLOTS; ++slot) {
        if (!slot_present(s, slot)) {
            continue;
        }
        neuronic_result_t r = guarded_write(s, slot, 0x01u, config12, 2u);
        if (r == NEURONIC_OK) {
            r = guarded_write(s, slot, 0x05u, mvdd_channels, 6u);
        }
        if (r != NEURONIC_OK) {
            return r;
        }
    }

    neuronic_mvdd_report_t report;
    memset(&report, 0, sizeof(report));
    report.session_id = s->session_id;
    report.epoch = s->stats.epoch;
    report.phase = (uint8_t)phase;
    report.frames_averaged = MVDD_AVERAGE;
    int64_t sum_avdd[NEURONIC_MAX_SLOTS] = {0};
    int64_t sum_dvdd[NEURONIC_MAX_SLOTS] = {0};
    bool status_bad[NEURONIC_MAX_SLOTS] = {false};
    bool order_bad[NEURONIC_MAX_SLOTS] = {false};
    bool no_drdy = false;

    const uint32_t period = neuronic_period_us(s->cfg.rate_sps);
    /* START first: it forces DRDY high and the first edge follows tSETTLE later
     * [DS-verified SBAS499C §9.4.1.1 p.34], so arming DRDY afterwards misses nothing. */
    if (s->hal->pin_write(s->hal->ctx, NEURONIC_PIN_START, 1) != 0) {
        return bus_fail(s, "START for MVDD");
    }
    /* The first edge cannot come before tSETTLE; an earlier one is stale (see step()). */
    const uint64_t mvdd_start = now(s);
    const uint64_t first_edge_floor = mvdd_start + neuronic_settle_us(s->cfg.rate_sps) / 2u;
    bool edge_seen = false;
    if (s->hal->drdy_enable(s->hal->ctx, true) != 0) {
        return bus_fail(s, "DRDY enable for MVDD");
    }
    for (unsigned k = 0; k < MVDD_DISCARD + MVDD_AVERAGE; ++k) {
        neuronic_drdy_event_t event;
        const uint32_t timeout = k == 0u ? neuronic_settle_us(s->cfg.rate_sps) + period / 2u
                                         : period + period / 2u;
        int got = s->hal->wait_drdy(s->hal->ctx, timeout, &event);
        while (got == 1 && k == 0u && event.t_us < first_edge_floor) {
            got = s->hal->wait_drdy(s->hal->ctx, timeout, &event); /* stale edge */
        }
        if (got < 0) {
            return bus_fail(s, "DRDY wait");
        }
        if (got == 0) {
            no_drdy = true;
            break;
        }
        edge_seen = true;
        for (uint8_t slot = 1; slot <= NEURONIC_MAX_SLOTS; ++slot) {
            if (!slot_present(s, slot)) {
                continue;
            }
            uint8_t device[NEURONIC_ADS1299_6_FRAME_BYTES];
            if (ads_rdata(s, slot, device, sizeof(device)) != 0) {
                return bus_fail(s, "RDATA");
            }
            const neuronic_status_t status = neuronic_status_decode(device);
            const unsigned index = slot - 1u;
            if (!status.prefix_ok) {
                status_bad[index] = true;
                continue;
            }
            /* The status nibble must carry the same slot code as RREG GPIO bits 7:6. */
            if (status.slot_code != neuronic_gpio_slot_code(s->slot[index].gpio)) {
                order_bad[index] = true;
            }
            if (k >= MVDD_DISCARD) {
                sum_avdd[index] += (int64_t)channel_code(device, 0) + channel_code(device, 1) +
                                   channel_code(device, 4) + channel_code(device, 5);
                sum_dvdd[index] += (int64_t)channel_code(device, 2) + channel_code(device, 3);
            }
        }
    }
    (void)s->hal->pin_write(s->hal->ctx, NEURONIC_PIN_START, 0);
    (void)s->hal->drdy_enable(s->hal->ctx, false);
    await_conversion_end(s, edge_seen ? 0u : mvdd_start + neuronic_settle_us(s->cfg.rate_sps));

    bool avdd_low = false;
    for (uint8_t slot = 1; slot <= NEURONIC_MAX_SLOTS; ++slot) {
        if (!slot_present(s, slot)) {
            continue;
        }
        const unsigned index = slot - 1u;
        neuronic_mvdd_entry_t *entry = &report.entries[report.count++];
        entry->slot = slot;
        if (no_drdy || status_bad[index]) {
            entry->flags |= NEURONIC_MVDD_READ_FAILED;
        } else {
            entry->avdd_code = (int32_t)(sum_avdd[index] / (int64_t)(4u * MVDD_AVERAGE));
            entry->dvdd_code = (int32_t)(sum_dvdd[index] / (int64_t)(2u * MVDD_AVERAGE));
            entry->avdd_mv = code_to_mv(entry->avdd_code, 2);
            entry->dvdd_mv = code_to_mv(entry->dvdd_code, 4);
            if (entry->avdd_mv < NEURONIC_AVDD_MIN_MV) {
                entry->flags |= NEURONIC_MVDD_AVDD_LOW;
                avdd_low = true;
            }
        }
    }
    s->last_mvdd = report;
    if (s->on_mvdd != NULL) {
        s->on_mvdd(s->user, &report);
    }

    for (uint8_t index = 0; index < NEURONIC_MAX_SLOTS; ++index) {
        if (order_bad[index]) {
            say(s, "ERR slot %u status-word slot code differs from RREG GPIO (status bit-order "
                   "assumption, bench P-01); IF_EN dropped", index + 1u);
            safe_off(s, s->state == NEURONIC_STACK_RUNNING ? NEURONIC_STACK_FAULTED
                                                           : NEURONIC_STACK_OFF);
            return NEURONIC_ERR_BOARD;
        }
    }
    if (no_drdy) {
        s->stats.session_flags |= NEURONIC_SESSION_MVDD_FAILED;
        say(s, "ERR no DRDY during the MVDD check; IF_EN dropped");
        safe_off(s, s->state == NEURONIC_STACK_RUNNING ? NEURONIC_STACK_FAULTED : NEURONIC_STACK_OFF);
        return NEURONIC_ERR_NO_CLOCK;
    }
    for (uint8_t index = 0; index < NEURONIC_MAX_SLOTS; ++index) {
        if (status_bad[index]) {
            s->stats.session_flags |= NEURONIC_SESSION_MVDD_FAILED;
        }
    }
    if (avdd_low) {
        s->stats.session_flags |= NEURONIC_SESSION_AVDD_LOW;
        say(s, "WARN MVDD: AVDD below 4.75 V on a module; recording marked invalid");
    }
    return NEURONIC_OK;
}

/* Architecture §11 steps 3-5 after an initialization reset: identity on every present slot
 * must match WAKE, CONFIG3, 1 s reference wait, MVDD, then the mode registers again. */
static neuronic_result_t init_after_reset(neuronic_stack_t *s, neuronic_mvdd_phase_t phase)
{
    for (uint8_t slot = 1; slot <= NEURONIC_MAX_SLOTS; ++slot) {
        if (!slot_present(s, slot)) {
            continue;
        }
        uint8_t id = 0;
        uint8_t gpio = 0;
        bool stable = false;
        if (read_identity_twice(s, slot, &id, &gpio, &stable) != 0) {
            return bus_fail(s, "identity");
        }
        const neuronic_slot_state_t *state = &s->slot[slot - 1u];
        if (!stable || id != state->id ||
            neuronic_gpio_slot_code(gpio) != neuronic_gpio_slot_code(state->gpio)) {
            say(s, "ERR slot %u identity changed (ID 0x%02X GPIO 0x%02X, expected ID 0x%02X); "
                   "IF_EN dropped", slot, id, gpio, state->id);
            safe_off(s, s->state == NEURONIC_STACK_RUNNING ? NEURONIC_STACK_FAULTED
                                                           : NEURONIC_STACK_OFF);
            return NEURONIC_ERR_BOARD;
        }
    }
    for (uint8_t slot = 1; slot <= NEURONIC_MAX_SLOTS; ++slot) {
        if (slot_present(s, slot)) {
            const neuronic_result_t r = write_verify(s, slot, 0x03u, 0xE8u);
            if (r != NEURONIC_OK) {
                return r;
            }
        }
    }
    s->hal->sleep_ms(s->hal->ctx, s->cfg.ref_settle_ms);
    neuronic_result_t r = run_mvdd(s, phase);
    if (r == NEURONIC_OK && s->mode_applied) {
        r = apply_mode_registers(s, s->mode);
    }
    return r;
}

/* ---- Public API ---- */

void neuronic_stack_init(neuronic_stack_t *s, const neuronic_hal_t *hal, const neuronic_stack_config_t *config)
{
    memset(s, 0, sizeof(*s));
    s->hal = hal;
    s->cfg = *config;
    if (neuronic_config1_for_rate(s->cfg.rate_sps) == 0u) {
        s->cfg.rate_sps = 250u;
    }
    s->state = NEURONIC_STACK_OFF;
    s->stats.base.queue_capacity = NEURONIC_RING_CAPACITY;
    s->stats.base.battery_mv = -1;
}

neuronic_result_t neuronic_stack_boot_pins(neuronic_stack_t *s)
{
    const neuronic_hal_t *h = s->hal;
    /* Order follows interface-a07.json host_rules[0], [1], [3]. */
    const struct {
        neuronic_pin_t pin;
        neuronic_pin_mode_t mode;
    } plan[] = {
        {NEURONIC_PIN_IF_EN, NEURONIC_PIN_OUTPUT_LOW},
        {NEURONIC_PIN_MISO, NEURONIC_PIN_INPUT_PULLDOWN},
        {NEURONIC_PIN_DRDY, NEURONIC_PIN_INPUT_PULLDOWN},
        {NEURONIC_PIN_CS1, NEURONIC_PIN_OUTPUT_HIGH},
        {NEURONIC_PIN_CS2, NEURONIC_PIN_OUTPUT_HIGH},
        {NEURONIC_PIN_START, NEURONIC_PIN_OUTPUT_LOW},
        {NEURONIC_PIN_RESET_N, NEURONIC_PIN_OUTPUT_LOW},
        {NEURONIC_PIN_PWDN_N, NEURONIC_PIN_OUTPUT_LOW},
        {NEURONIC_PIN_SCLK, NEURONIC_PIN_OUTPUT_LOW},
        {NEURONIC_PIN_MOSI, NEURONIC_PIN_OUTPUT_LOW},
        {NEURONIC_PIN_CS3, NEURONIC_PIN_INPUT_PULLUP},
    };
    if (h->drdy_enable != NULL) {
        (void)h->drdy_enable(h->ctx, false);
    }
    bool ok = true;
    for (size_t i = 0; i < sizeof(plan) / sizeof(plan[0]); ++i) {
        if (h->pin_mode(h->ctx, plan[i].pin, plan[i].mode) != 0) {
            ok = false;
        }
    }
    s->cs3_output = false;
    s->mode_applied = false;
    s->have_pending = false;
    s->state = NEURONIC_STACK_OFF;
    if (!ok) {
        (void)h->pin_write(h->ctx, NEURONIC_PIN_IF_EN, 0);
        say(s, "ERR boot pin configuration failed; IF_EN held low");
        return NEURONIC_ERR_HAL;
    }
    return NEURONIC_OK;
}

static const char *slot_map_text(uint8_t bitmap)
{
    static const char *const text[8] = {"none", "1", "2", "1+2", "3", "1+3", "2+3", "1+2+3"};
    return text[bitmap & 7u];
}

neuronic_result_t neuronic_stack_wake(neuronic_stack_t *s)
{
    if (s->state == NEURONIC_STACK_RUNNING) {
        say(s, "ERR WAKE while running; STOP first");
        return NEURONIC_ERR_STATE;
    }
    neuronic_result_t r = neuronic_stack_boot_pins(s);
    if (r != NEURONIC_OK) {
        return r;
    }
    s->variant = NEURONIC_VARIANT_NONE;
    s->slot_bitmap = 0;
    s->device_bytes = 0;
    s->session_id = 0;
    s->stats.session_flags = 0;
    memset(s->slot, 0, sizeof(s->slot));
    const neuronic_hal_t *h = s->hal;

    /* Step 2: IF_EN, PWDN_N, RESET_N high; START stays low. No SPI. */
    if (h->pin_write(h->ctx, NEURONIC_PIN_IF_EN, 1) != 0 ||
        h->pin_write(h->ctx, NEURONIC_PIN_PWDN_N, 1) != 0 ||
        h->pin_write(h->ctx, NEURONIC_PIN_RESET_N, 1) != 0) {
        return bus_fail(s, "power-up pins");
    }
    /* Step 3: full VCAP1 + tPOR budget from the PWDN_N rise. */
    sleep_until(s, now(s) + (uint64_t)s->cfg.vcap1_wait_ms * 1000u);
    /* Step 4: first RESET_N pulse; the first SPI traffic follows it. */
    if (reset_pulse(s) != 0) {
        return bus_fail(s, "RESET_N");
    }
    /* Step 5: CS1 identity twice. A decoded RREG proves the clock runs (E5). */
    uint8_t id = 0;
    uint8_t gpio = 0;
    bool stable = false;
    if (read_identity_twice(s, 1u, &id, &gpio, &stable) != 0) {
        return bus_fail(s, "CS1 identity");
    }
    const neuronic_base_class_t base = neuronic_classify_base(id, gpio);
    if (base == NEURONIC_BASE_NO_CLOCK) {
        say(s, "ERR stack power not good: CS1 returned ID 0x%02X after reset (STACK_PG low or "
               "Y1_OE holding the clock off). Check SW1, TP2 and TP9, then WAKE again", id);
        safe_off(s, NEURONIC_STACK_OFF);
        return NEURONIC_ERR_NO_CLOCK;
    }
    if (!stable) {
        say(s, "ERR CS1 identity unstable between two reads (ID 0x%02X); IF_EN dropped", id);
        safe_off(s, NEURONIC_STACK_OFF);
        return NEURONIC_ERR_BOARD;
    }
    switch (base) {
    case NEURONIC_BASE_A05:
        s->variant = NEURONIC_VARIANT_A05;
        s->device_bytes = NEURONIC_ADS1299_8_FRAME_BYTES;
        break;
    case NEURONIC_BASE_A07:
        s->variant = NEURONIC_VARIANT_A07;
        s->device_bytes = NEURONIC_ADS1299_6_FRAME_BYTES;
        break;
    case NEURONIC_BASE_AMBIGUOUS:
        say(s, "ERR ambiguous board: ID 0x%02X with slot code 00 on CS1 (A0.6 board, or A0.7 "
               "base without R83). No variant selected; GPIO49 left an input; IF_EN dropped", id);
        safe_off(s, NEURONIC_STACK_OFF);
        return NEURONIC_ERR_AMBIGUOUS;
    case NEURONIC_BASE_WRONG_SLOT:
        say(s, "ERR CS1 reports slot code %u; only a base (code 01) may answer on CS1; "
               "IF_EN dropped", neuronic_gpio_slot_code(gpio));
        safe_off(s, NEURONIC_STACK_OFF);
        return NEURONIC_ERR_BOARD;
    default:
        say(s, "ERR unsupported device ID 0x%02X on CS1; IF_EN dropped", id);
        safe_off(s, NEURONIC_STACK_OFF);
        return NEURONIC_ERR_BOARD;
    }
    s->slot[0].id = id;
    s->slot[0].gpio = gpio;
    s->slot_bitmap = 0x01u;
    bool pg_transient = s->variant == NEURONIC_VARIANT_A07 && !neuronic_gpio_pg(gpio);
    if (s->variant == NEURONIC_VARIANT_A07) {
        /* Base confirmed (0x1D + code 01, twice): only now may GPIO49 become an output. */
        if (h->pin_mode(h->ctx, NEURONIC_PIN_CS3, NEURONIC_PIN_OUTPUT_HIGH) != 0) {
            return bus_fail(s, "GPIO49 output");
        }
        s->cs3_output = true;
    }
    const uint64_t t1 = now(s);

    /* Step 6: second full VCAP1 + tPOR budget, anchored to the observed clock (T1). */
    sleep_until(s, t1 + (uint64_t)s->cfg.vcap1_wait_ms * 1000u);
    /* Step 7: the initialization reset, synchronous for every module. */
    if (reset_pulse(s) != 0) {
        return bus_fail(s, "RESET_N");
    }
    /* Step 8: base again, then CS2 and CS3 one at a time. */
    uint8_t id_after = 0;
    uint8_t gpio_after = 0;
    if (read_identity_twice(s, 1u, &id_after, &gpio_after, &stable) != 0) {
        return bus_fail(s, "CS1 identity");
    }
    if (!stable || id_after != id ||
        neuronic_gpio_slot_code(gpio_after) != neuronic_gpio_slot_code(gpio)) {
        say(s, "ERR CS1 identity changed after the initialization reset (ID 0x%02X -> 0x%02X); "
               "IF_EN dropped", id, id_after);
        safe_off(s, NEURONIC_STACK_OFF);
        return NEURONIC_ERR_BOARD;
    }
    if (s->variant == NEURONIC_VARIANT_A07 && !neuronic_gpio_pg(gpio_after)) {
        pg_transient = true;
    }
    if (s->variant == NEURONIC_VARIANT_A07) {
        for (uint8_t slot = 2; slot <= NEURONIC_MAX_SLOTS; ++slot) {
            uint8_t eid = 0;
            uint8_t egpio = 0;
            if (read_identity_twice(s, slot, &eid, &egpio, &stable) != 0) {
                return bus_fail(s, "expansion identity");
            }
            const neuronic_exp_class_t cls = neuronic_classify_expansion(slot, eid, egpio);
            if (cls == NEURONIC_EXP_ABSENT && stable) {
                continue;
            }
            if (cls != NEURONIC_EXP_PRESENT || !stable) {
                say(s, "ERR CS%u returned ID 0x%02X GPIO 0x%02X (expected nothing, or ID 0x1D "
                       "with slot code %u); IF_EN dropped", slot, eid, egpio, slot);
                safe_off(s, NEURONIC_STACK_OFF);
                return NEURONIC_ERR_BOARD;
            }
            s->slot[slot - 1u].id = eid;
            s->slot[slot - 1u].gpio = egpio;
            s->slot_bitmap |= (uint8_t)(1u << (slot - 1u));
            if (!neuronic_gpio_pg(egpio)) {
                pg_transient = true;
            }
        }
    }
    if (s->cfg.bench_internal_clock && s->slot_bitmap != 0x01u) {
        say(s, "ERR bench internal-clock build accepts the base only, but slots %s answered; "
               "IF_EN dropped", slot_map_text(s->slot_bitmap));
        safe_off(s, NEURONIC_STACK_OFF);
        return NEURONIC_ERR_BOARD;
    }
    /* Step 9: CONFIG3, reference wait, MVDD (A0.7). The mode follows with MODE. */
    s->mode_applied = false;
    r = init_after_reset(s, NEURONIC_MVDD_PHASE_INIT);
    if (r != NEURONIC_OK) {
        return r;
    }
    s->state = NEURONIC_STACK_READY;

    neuronic_budget_t budget;
    const bool budget_ok = neuronic_read_budget(neuronic_slot_count(s->slot_bitmap), s->device_bytes,
                                                s->cfg.sclk_hz, s->cfg.rate_sps, &budget) &&
                           budget.fits;
    say(s, "OK WAKE %s slots %s N=%u ID 0x%02X%s%s%s", neuronic_variant_name(s->variant),
        slot_map_text(s->slot_bitmap), neuronic_slot_count(s->slot_bitmap), id,
        pg_transient ? "; GPIO2 low seen during enumeration (transient)" : "",
        (s->stats.session_flags & NEURONIC_SESSION_AVDD_LOW) != 0u ? "; AVDD LOW" : "",
        budget_ok ? "" : "; current RATE does not fit the read budget");
    return NEURONIC_OK;
}

neuronic_result_t neuronic_stack_apply_mode(neuronic_stack_t *s, neuronic_mode_t mode)
{
    if (s->state != NEURONIC_STACK_READY) {
        say(s, "ERR MODE needs a woken, stopped stack");
        return NEURONIC_ERR_STATE;
    }
    if ((unsigned)mode > (unsigned)NEURONIC_MODE_MVDD) {
        return NEURONIC_ERR_ARG;
    }
    const neuronic_result_t r = apply_mode_registers(s, mode);
    if (r == NEURONIC_OK) {
        say(s, "OK MODE");
    }
    return r;
}

static bool budget_fits(neuronic_stack_t *s, uint32_t sclk_hz, uint16_t rate_sps)
{
    const bool known = s->variant != NEURONIC_VARIANT_NONE;
    const uint8_t devices = known ? neuronic_slot_count(s->slot_bitmap) : NEURONIC_MAX_SLOTS;
    const uint8_t bytes = known ? s->device_bytes : NEURONIC_ADS1299_6_FRAME_BYTES;
    neuronic_budget_t budget;
    if (!neuronic_read_budget(devices, bytes, sclk_hz, rate_sps, &budget)) {
        return false;
    }
    if (!budget.fits) {
        say(s, "ERR read budget: %u us per DRDY for N=%u at %u Hz exceeds %u us (half of %u us)",
            budget.total_us, devices, sclk_hz, budget.limit_us, budget.period_us);
    }
    return budget.fits;
}

neuronic_result_t neuronic_stack_set_rate(neuronic_stack_t *s, uint16_t rate_sps)
{
    if (neuronic_config1_for_rate(rate_sps) == 0u) {
        return NEURONIC_ERR_ARG;
    }
    if (s->state == NEURONIC_STACK_RUNNING) {
        say(s, "ERR RATE while running");
        return NEURONIC_ERR_STATE;
    }
    if (!budget_fits(s, s->cfg.sclk_hz, rate_sps)) {
        return NEURONIC_ERR_BUDGET;
    }
    s->cfg.rate_sps = rate_sps;
    if (s->state == NEURONIC_STACK_READY && s->mode_applied) {
        const neuronic_result_t r = apply_mode_registers(s, s->mode);
        if (r != NEURONIC_OK) {
            return r;
        }
    }
    say(s, "OK RATE %u", rate_sps);
    return NEURONIC_OK;
}

neuronic_result_t neuronic_stack_set_sclk(neuronic_stack_t *s, uint32_t sclk_hz)
{
    if (sclk_hz == 0u || sclk_hz > s->cfg.sclk_max_hz) {
        say(s, "ERR SCLK %u Hz outside 1..%u Hz (raise the cap only after bench P-04)",
            sclk_hz, s->cfg.sclk_max_hz);
        return NEURONIC_ERR_ARG;
    }
    if (s->state == NEURONIC_STACK_RUNNING) {
        say(s, "ERR SCLK while running");
        return NEURONIC_ERR_STATE;
    }
    if (!budget_fits(s, sclk_hz, s->cfg.rate_sps)) {
        return NEURONIC_ERR_BUDGET;
    }
    if (s->hal->spi_set_clock(s->hal->ctx, sclk_hz) != 0) {
        return bus_fail(s, "SPI clock");
    }
    s->cfg.sclk_hz = sclk_hz;
    say(s, "OK SCLK %u", sclk_hz);
    return NEURONIC_OK;
}

neuronic_result_t neuronic_stack_regdump(neuronic_stack_t *s, uint8_t slot, uint8_t registers[NEURONIC_REGISTER_COUNT])
{
    if (s->state != NEURONIC_STACK_READY) {
        say(s, "ERR REGDUMP needs a woken, stopped stack");
        return NEURONIC_ERR_STATE;
    }
    if (!slot_present(s, slot) || registers == NULL) {
        return NEURONIC_ERR_ARG;
    }
    if (ads_rreg(s, slot, 0x00u, NEURONIC_REGISTER_COUNT, registers) != 0) {
        return bus_fail(s, "REGDUMP");
    }
    memcpy(s->slot[slot - 1u].registers, registers, NEURONIC_REGISTER_COUNT);
    s->slot[slot - 1u].registers_valid = true;
    return NEURONIC_OK;
}

neuronic_result_t neuronic_stack_write_registers(neuronic_stack_t *s,
                                                 uint8_t slot,
                                                 uint8_t start,
                                                 const uint8_t *values,
                                                 uint8_t count)
{
    if (s->state != NEURONIC_STACK_READY) {
        return NEURONIC_ERR_STATE;
    }
    return guarded_write(s, slot, start, values, count);
}

/* RDATAC on every module, base DRDY interrupt, START once (architecture §11 step 8). */
static neuronic_result_t begin_epoch(neuronic_stack_t *s)
{
    for (uint8_t slot = 1; slot <= NEURONIC_MAX_SLOTS; ++slot) {
        if (slot_present(s, slot) && ads_command(s, slot, NEURONIC_ADS_RDATAC) != 0) {
            return bus_fail(s, "RDATAC");
        }
    }
    neuronic_check_reset(&s->checks);
    s->have_last_event = false;
    s->have_pending = false;
    s->prev_mark = NEURONIC_MARK_NONE;
    s->settle_remaining = neuronic_settle_frames(s->cfg.rate_sps);
    /* Indices continue across epochs: the new epoch starts after the last accepted edge. */
    s->seq_origin_set = false;
    s->index_base = s->next_index;
    /* START first (DRDY goes high, first edge after tSETTLE), then arm DRDY. An edge before
     * half of tSETTLE is stale and ignored by neuronic_stack_step(). */
    if (s->hal->pin_write(s->hal->ctx, NEURONIC_PIN_START, 1) != 0) {
        return bus_fail(s, "START");
    }
    s->start_t_us = now(s);
    s->first_edge_floor_us = s->start_t_us + neuronic_settle_us(s->cfg.rate_sps) / 2u;
    if (s->hal->drdy_enable(s->hal->ctx, true) != 0) {
        return bus_fail(s, "DRDY enable");
    }
    s->state = NEURONIC_STACK_RUNNING;
    return NEURONIC_OK;
}

neuronic_result_t neuronic_stack_start_check(neuronic_stack_t *s)
{
    if (s->state != NEURONIC_STACK_READY || !s->mode_applied) {
        say(s, "ERR START needs WAKE and MODE first");
        return NEURONIC_ERR_STATE;
    }
    if (!budget_fits(s, s->cfg.sclk_hz, s->cfg.rate_sps)) {
        return NEURONIC_ERR_BUDGET;
    }
    return NEURONIC_OK;
}

neuronic_result_t neuronic_stack_start(neuronic_stack_t *s, uint32_t session_id)
{
    const neuronic_result_t ready = neuronic_stack_start_check(s);
    if (ready != NEURONIC_OK) {
        return ready;
    }
    const uint8_t keep_flags = s->stats.session_flags & NEURONIC_SESSION_AVDD_LOW;
    memset(&s->stats, 0, sizeof(s->stats));
    s->stats.base.queue_capacity = NEURONIC_RING_CAPACITY;
    s->stats.base.battery_mv = -1;
    s->stats.session_flags = keep_flags;
    if (s->cfg.bench_internal_clock) {
        s->stats.session_flags |= NEURONIC_SESSION_BENCH_INTERNAL_CLOCK;
    }
    s->session_id = session_id;
    s->next_index = 0;

    neuronic_result_t r = run_mvdd(s, NEURONIC_MVDD_PHASE_START);
    if (r == NEURONIC_OK && s->variant == NEURONIC_VARIANT_A07) {
        r = apply_mode_registers(s, s->mode);
    }
    if (r != NEURONIC_OK) {
        return r;
    }
    return begin_epoch(s);
}

static void commit_pending(neuronic_stack_t *s, neuronic_ring_t *ring, neuronic_mark_class_t next)
{
    if (!s->have_pending) {
        return;
    }
    if (neuronic_mark_flag(s->prev_mark, s->pending_mark, next)) {
        s->pending.flags |= NEURONIC_FLAG_MARK_DISAGREE;
        s->stats.mark_disagree++;
    }
    s->prev_mark = s->pending_mark;
    if (!neuronic_ring_push(ring, &s->pending)) {
        s->stats.base.queue_drops++;
    }
    s->have_pending = false;
}

typedef enum { TIMING_OK = 0, TIMING_TIMEOUT, TIMING_ANOMALY } timing_t;

static timing_t check_interval(neuronic_stack_t *s, const neuronic_drdy_event_t *event)
{
    const uint32_t period = neuronic_period_us(s->cfg.rate_sps);
    if (!s->have_last_event) {
        /* First DRDY after START comes after tSETTLE; START is software-timed, so only the
         * timeout applies to this interval. */
        const uint64_t limit = s->start_t_us + neuronic_settle_us(s->cfg.rate_sps) + period / 2u;
        return event->t_us > limit ? TIMING_TIMEOUT : TIMING_OK;
    }
    uint32_t gap = event->seq - s->last_event_seq;
    if (gap == 0u) {
        gap = 1u;
    }
    if (gap > 1u) {
        s->stats.base.queue_drops += gap - 1u; /* edges the ISR queue could not hold */
        if (s->have_pending) {
            /* The full queue lost the newest edges, so the held frame, read after the queue
             * was drained, may hold a later conversion than its index says. Drop it rather
             * than mislabel it; its index joins the visible gap. */
            s->have_pending = false;
            s->stats.frames_discarded++;
        }
    }
    const uint64_t dt = event->t_us - s->last_event_t_us;
    const uint64_t expected = (uint64_t)gap * period;
    if (dt > expected + period / 2u) {
        return TIMING_TIMEOUT;
    }
    uint32_t ppm = s->cfg.period_tolerance_ppm;
    if (s->cfg.bench_internal_clock) {
        ppm += BENCH_INTERNAL_CLOCK_EXTRA_PPM;
    }
    const uint64_t tolerance = (uint64_t)gap * period * ppm / 1000000u;
    const uint64_t deviation = dt > expected ? dt - expected : expected - dt;
    return deviation > tolerance ? TIMING_ANOMALY : TIMING_OK;
}

static neuronic_result_t recover(neuronic_stack_t *s)
{
    uint32_t wait_ms = s->cfg.recovery_probe_wait_ms;
    uint8_t attempt = 0;
    bool confirmed = false;
    while (attempt < s->cfg.recovery_attempts && !confirmed) {
        ++attempt;
        s->hal->sleep_ms(s->hal->ctx, wait_ms);
        if (reset_pulse(s) != 0) {
            return bus_fail(s, "RESET_N");
        }
        confirmed = true;
        for (uint8_t slot = 1; slot <= NEURONIC_MAX_SLOTS && confirmed; ++slot) {
            if (!slot_present(s, slot)) {
                continue;
            }
            uint8_t id = 0;
            uint8_t gpio = 0;
            if (read_identity(s, slot, &id, &gpio) != 0) {
                return bus_fail(s, "recovery identity");
            }
            const neuronic_slot_state_t *state = &s->slot[slot - 1u];
            confirmed = id == state->id &&
                        neuronic_gpio_slot_code(gpio) == neuronic_gpio_slot_code(state->gpio);
        }
        if (!confirmed) {
            s->stats.recovery_attempts_failed++;
            wait_ms *= 2u;
        }
    }
    if (!confirmed) {
        say(s, "ERR stack lost: no valid identity after %u recovery attempts; IF_EN dropped", attempt);
        safe_off(s, NEURONIC_STACK_FAULTED);
        return NEURONIC_ERR_STACK_LOST;
    }
    /* Clock confirmed at T1. One attempt: contract 1 s. More (outage > probe wait): the full
     * VCAP1 budget, since VCAP1 may have discharged (CD-2). */
    const uint64_t t1 = now(s);
    const uint32_t hold_ms = attempt == 1u ? s->cfg.recovery_wait_ms : s->cfg.vcap1_wait_ms;
    sleep_until(s, t1 + (uint64_t)hold_ms * 1000u);
    if (reset_pulse(s) != 0) {
        return bus_fail(s, "RESET_N");
    }
    s->stats.epoch++;
    s->stats.reinits++;
    const neuronic_result_t r = init_after_reset(s, NEURONIC_MVDD_PHASE_RECOVERY);
    if (r != NEURONIC_OK) {
        if (s->state != NEURONIC_STACK_FAULTED) {
            safe_off(s, NEURONIC_STACK_FAULTED);
        }
        return r;
    }
    return begin_epoch(s);
}

static neuronic_step_t end_epoch(neuronic_stack_t *s, timing_t kind, uint64_t dt_us)
{
    if (kind == TIMING_TIMEOUT) {
        s->stats.drdy_timeouts++;
    } else {
        s->stats.period_anomalies++;
    }
    (void)s->hal->pin_write(s->hal->ctx, NEURONIC_PIN_START, 0);
    (void)s->hal->drdy_enable(s->hal->ctx, false);
    if (s->have_pending) {
        /* The frame before the fault is discarded. The check runs before any read, so no
         * partial frame exists. */
        s->have_pending = false;
        s->stats.frames_discarded++;
    }
    say(s, "WARN epoch %u ended: DRDY %s (%llu us); recovering",
        s->stats.epoch, kind == TIMING_TIMEOUT ? "timeout" : "period anomaly",
        (unsigned long long)dt_us);
    if (recover(s) != NEURONIC_OK) {
        return NEURONIC_STEP_FAILED;
    }
    say(s, "OK epoch %u started after re-initialization", s->stats.epoch);
    return NEURONIC_STEP_RECOVERED;
}

neuronic_step_t neuronic_stack_step(neuronic_stack_t *s, neuronic_ring_t *ring)
{
    if (s->state != NEURONIC_STACK_RUNNING) {
        return NEURONIC_STEP_IDLE;
    }
    const neuronic_hal_t *h = s->hal;
    const uint32_t period = neuronic_period_us(s->cfg.rate_sps);
    const uint64_t deadline = s->have_last_event
                                  ? s->last_event_t_us + period + period / 2u
                                  : s->start_t_us + neuronic_settle_us(s->cfg.rate_sps) + period / 2u;
    const uint64_t current = now(s);
    /* A reader already past the deadline fell behind (it drained a backlog whose newest
     * edges the full ISR queue lost, or it was preempted). Queued edges return at once;
     * otherwise it gets one more period and a half, so a stopped clock is still caught. */
    const uint64_t timeout = deadline > current ? deadline - current : period + period / 2u;

    neuronic_drdy_event_t event;
    int got = h->wait_drdy(h->ctx, timeout > UINT32_MAX ? UINT32_MAX : (uint32_t)timeout, &event);
    if (got < 0) {
        (void)bus_fail(s, "DRDY wait");
        return NEURONIC_STEP_FAILED;
    }
    if (got == 0) {
        const uint64_t since = s->have_last_event ? now(s) - s->last_event_t_us : now(s) - s->start_t_us;
        return end_epoch(s, TIMING_TIMEOUT, since);
    }
    /* The first edge of an epoch comes tSETTLE after START [DS-verified SBAS499C §9.4.1.1
     * p.34, Table 7 p.35]. An earlier one is stale: the conversion that completed after the
     * previous START low, or an interrupt latched while DRDY was disarmed, which the ISR
     * stamps when it runs, after arming. It belongs to no epoch and is not counted. */
    while (!s->have_last_event && event.t_us < s->first_edge_floor_us) {
        if (event.backlog == 0u) {
            return NEURONIC_STEP_IDLE;
        }
        got = h->wait_drdy(h->ctx, 0u, &event);
        if (got < 0) {
            (void)bus_fail(s, "DRDY wait");
            return NEURONIC_STEP_FAILED;
        }
        if (got == 0) {
            return NEURONIC_STEP_IDLE;
        }
    }

    bool skipped = false;
    for (;;) {
        const uint64_t dt = s->have_last_event ? event.t_us - s->last_event_t_us : event.t_us - s->start_t_us;
        const timing_t timing = check_interval(s, &event);
        if (timing != TIMING_OK) {
            return end_epoch(s, timing, dt);
        }
        s->have_last_event = true;
        s->last_event_t_us = event.t_us;
        s->last_event_seq = event.seq;
        if (!s->seq_origin_set) {
            s->seq_origin = event.seq;
            s->seq_origin_set = true;
        }
        /* Acquisition edges only: MVDD-check edges and the time between epochs are excluded,
         * so an epoch break skips exactly the held frame and the settling frames. */
        s->last_index = s->index_base + (event.seq - s->seq_origin);
        s->next_index = s->last_index + 1u;
        s->stats.base.drdy_isr_count = s->next_index;
        if (event.backlog == 0u) {
            break;
        }
        /* A newer edge is queued: this conversion was already overwritten. */
        skipped = true;
        s->stats.base.queue_drops++;
        got = h->wait_drdy(h->ctx, 0u, &event);
        if (got < 0) {
            (void)bus_fail(s, "DRDY wait");
            return NEURONIC_STEP_FAILED;
        }
        if (got == 0) {
            break;
        }
    }

    uint8_t raw[NEURONIC_RAW_MAX];
    uint8_t offset = 0;
    for (uint8_t slot = 1; slot <= NEURONIC_MAX_SLOTS; ++slot) {
        if (!slot_present(s, slot)) {
            continue;
        }
        if (ads_read_frame(s, slot, raw + offset, s->device_bytes) != 0) {
            (void)bus_fail(s, "frame read");
            return NEURONIC_STEP_FAILED;
        }
        offset = (uint8_t)(offset + s->device_bytes);
    }
    const uint64_t read_end = now(s);
    s->stats.base.frames_read++;

    uint8_t flags = 0;
    if (skipped || read_end + NEURONIC_UPDATE_GUARD_US > s->last_event_t_us + period) {
        flags |= NEURONIC_FLAG_LATE;
        s->stats.base.late_reads++;
    }
    neuronic_frame_verdict_t verdict;
    neuronic_check_frame(&s->checks, s->variant, s->slot_bitmap, raw, &verdict);

    if (s->settle_remaining > 0u) {
        s->settle_remaining--;
        s->stats.frames_discarded++;
        return NEURONIC_STEP_DISCARDED;
    }

    for (unsigned index = 0; index < NEURONIC_MAX_SLOTS; ++index) {
        const uint8_t f = verdict.slot_flags[index];
        s->stats.slot_status_bad[index] += (f & NEURONIC_FLAG_STATUS_BAD) != 0u;
        s->stats.slot_mismatch[index] += (f & NEURONIC_FLAG_SLOT_MISMATCH) != 0u;
        s->stats.slot_gpio2_low[index] += (f & NEURONIC_FLAG_GPIO2_LOW) != 0u;
        s->stats.slot_stalled[index] += (f & NEURONIC_FLAG_STALLED) != 0u;
    }
    if ((verdict.flags & NEURONIC_FLAG_STATUS_BAD) != 0u) {
        s->stats.base.status_errors++;
    }
    if ((verdict.flags & NEURONIC_FLAG_REF_FAULT) != 0u) {
        s->stats.ref_faults++;
    }

    neuronic_frame_t frame;
    memset(&frame, 0, sizeof(frame));
    frame.drdy_index = s->last_index;
    frame.isr_seq = s->last_event_seq;
    frame.t_us = s->last_event_t_us;
    frame.flags = (uint8_t)(flags | verdict.flags);
    frame.raw_len = offset;
    memcpy(frame.raw, raw, offset);
    frame.session_id = s->session_id;
    frame.epoch = s->stats.epoch;
    frame.variant = (uint8_t)s->variant;
    frame.slot_bitmap = s->slot_bitmap;
    frame.device_bytes = s->device_bytes;

    commit_pending(s, ring, verdict.mark);
    s->pending = frame;
    s->pending_mark = verdict.mark;
    s->have_pending = true;
    s->pending_after_backlog = skipped;
    return NEURONIC_STEP_FRAME;
}

neuronic_result_t neuronic_stack_stop(neuronic_stack_t *s, neuronic_ring_t *ring)
{
    if (s->state == NEURONIC_STACK_READY) {
        return NEURONIC_OK;
    }
    if (s->state != NEURONIC_STACK_RUNNING) {
        return NEURONIC_ERR_STATE;
    }
    (void)s->hal->pin_write(s->hal->ctx, NEURONIC_PIN_START, 0);
    (void)s->hal->drdy_enable(s->hal->ctx, false);
    if (s->have_pending && s->pending_after_backlog) {
        /* Read after draining a backlog: had the ISR queue overflowed, only the next edge's
         * sequence gap would show it (check_interval), and no edge follows STOP. Drop the
         * frame rather than risk a later conversion under its index. */
        s->have_pending = false;
        s->stats.frames_discarded++;
    }
    commit_pending(s, ring, NEURONIC_MARK_NONE);
    /* STOP before the first DRDY of the epoch: the settling conversion is still running. */
    await_conversion_end(s, s->have_last_event ? 0u
                                               : s->start_t_us + neuronic_settle_us(s->cfg.rate_sps));
    for (uint8_t slot = 1; slot <= NEURONIC_MAX_SLOTS; ++slot) {
        if (slot_present(s, slot) && ads_command(s, slot, NEURONIC_ADS_SDATAC) != 0) {
            return bus_fail(s, "SDATAC");
        }
    }
    s->state = NEURONIC_STACK_READY;
    neuronic_result_t r = run_mvdd(s, NEURONIC_MVDD_PHASE_STOP);
    if (r == NEURONIC_OK && s->variant == NEURONIC_VARIANT_A07) {
        r = apply_mode_registers(s, s->mode);
    }
    return r;
}

void neuronic_stack_sleep(neuronic_stack_t *s)
{
    if (s->state == NEURONIC_STACK_READY || s->state == NEURONIC_STACK_RUNNING) {
        /* Commanded SLEEP: power the modules down while IF_EN still drives the bus and every
         * CS is high, then isolate (pre-order T3-05). Fault paths drop IF_EN first. */
        const neuronic_hal_t *h = s->hal;
        (void)h->drdy_enable(h->ctx, false);
        (void)h->pin_write(h->ctx, NEURONIC_PIN_START, 0);
        (void)h->pin_write(h->ctx, NEURONIC_PIN_RESET_N, 0);
        (void)h->pin_write(h->ctx, NEURONIC_PIN_PWDN_N, 0);
        h->delay_us(h->ctx, NEURONIC_RESET_LOW_US);
    }
    safe_off(s, NEURONIC_STACK_OFF); /* counts a held frame as discarded */
}

const char *neuronic_result_name(neuronic_result_t result)
{
    static const char *const names[] = {"OK", "STATE", "ARG", "HAL", "NO_CLOCK", "AMBIGUOUS",
                                        "BOARD", "READBACK", "REFUSED", "BUDGET", "STACK_LOST"};
    return (unsigned)result < sizeof(names) / sizeof(names[0]) ? names[result] : "?";
}

const char *neuronic_variant_name(neuronic_variant_t variant)
{
    return variant == NEURONIC_VARIANT_A07 ? "A07" : variant == NEURONIC_VARIANT_A05 ? "A05" : "none";
}
