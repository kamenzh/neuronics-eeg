#include "sim_stack.h"

#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* Timing constants in ns. tCLK = 488.28125 ns (fCLK 2.048 MHz). */
#define TCLK4_NS 1954u            /* tSDECODE = tSCCS = 4 tCLK, rounded up */
#define TCLK2_NS 977u             /* tCSH, tRST = 2 tCLK */
#define TCLK18_NS 8790u           /* 18 tCLK after reset */
#define TPOR_NS 128000000ull      /* 2^18 tCLK */
#define GUARD_NS 10000u           /* reads end >= 10 us before the next update */

enum { PH_IDLE = 0, PH_RREG_N, PH_RREG_OUT, PH_WREG_N, PH_WREG_DATA, PH_RDATA_OUT };

static const char *const pin_names[NEURONIC_PIN_COUNT] = {
    "SCLK", "MOSI", "MISO", "CS1", "CS2", "CS3", "DRDY", "RESET_N", "START", "PWDN_N", "IF_EN"};

void sim_violation(sim_t *sim, const char *format, ...)
{
    if (sim->nviol >= SIM_MAX_VIOLATIONS) {
        return;
    }
    va_list args;
    va_start(args, format);
    char text[140];
    vsnprintf(text, sizeof(text), format, args);
    va_end(args);
    snprintf(sim->violations[sim->nviol], sizeof(sim->violations[0]), "t=%.3f ms: %s",
             (double)sim->now_ns / 1e6, text);
    if (sim->verbose) {
        fprintf(stderr, "VIOLATION %s\n", sim->violations[sim->nviol]);
    }
    sim->nviol++;
}

void sim_print_violations(const sim_t *sim)
{
    for (int i = 0; i < sim->nviol; ++i) {
        fprintf(stderr, "  violation: %s\n", sim->violations[i]);
    }
}

uint64_t sim_now_us(sim_t *sim)
{
    return sim->now_ns / 1000u;
}

static bool is_output(neuronic_pin_mode_t mode)
{
    return mode == NEURONIC_PIN_OUTPUT_LOW || mode == NEURONIC_PIN_OUTPUT_HIGH;
}

/* ---- power, clock, VCAP1 ---- */

static bool in_outage(const sim_t *sim, uint64_t t)
{
    return sim->off_from_ns != SIM_NEVER && t >= sim->off_from_ns && t < sim->off_until_ns;
}

static bool powered(const sim_t *sim, uint64_t t)
{
    return t >= sim->stack_on_ns && !in_outage(sim, t);
}

static bool pwdn_high(const sim_t *sim)
{
    return sim->eff[NEURONIC_PIN_PWDN_N] != 0;
}

static uint64_t max64(uint64_t a, uint64_t b)
{
    return a > b ? a : b;
}

/* Start of the continuous clock run containing t, or SIM_NEVER. */
static uint64_t clock_start(const sim_t *sim, uint64_t t)
{
    if (!powered(sim, t)) {
        return SIM_NEVER;
    }
    uint64_t start;
    uint64_t rails = sim->stack_on_ns;
    if (sim->off_from_ns != SIM_NEVER && t >= sim->off_until_ns) {
        rails = max64(rails, sim->off_until_ns);
    }
    if (sim->clock_on_pwdn) {
        if (!pwdn_high(sim)) {
            return SIM_NEVER;
        }
        start = max64(rails, sim->pwdn_rise_ns);
    } else {
        start = rails + sim->rail_ramp_ns + sim->pg_hold_ns;
    }
    for (int i = 0; i < sim->nstops; ++i) {
        if (t >= sim->stops[i].from && t < sim->stops[i].until) {
            return SIM_NEVER;
        }
        if (sim->stops[i].until <= t && sim->stops[i].until > start) {
            start = sim->stops[i].until;
        }
    }
    return t >= start ? start : SIM_NEVER;
}

static bool clock_running(const sim_t *sim, uint64_t t)
{
    return clock_start(sim, t) != SIM_NEVER;
}

static bool vcap1_ready(const sim_t *sim, uint64_t t)
{
    if (!pwdn_high(sim) || !powered(sim, t)) {
        return false;
    }
    uint64_t from = max64(sim->pwdn_rise_ns, sim->stack_on_ns);
    if (sim->off_from_ns != SIM_NEVER && t >= sim->off_until_ns &&
        sim->off_until_ns - sim->off_from_ns >= sim->vcap1_hold_ns) {
        from = max64(from, sim->off_until_ns);
    }
    return t >= from + sim->vcap1_charge_ns;
}

bool sim_vcap1_ready_at(const sim_t *sim, uint64_t t_ns)
{
    return vcap1_ready(sim, t_ns);
}

/* Anything that invalidates the last compliant reset. */
static bool disturbed_since(const sim_t *sim, uint64_t t)
{
    for (int i = 0; i < sim->nstops; ++i) {
        if (sim->stops[i].from > t && sim->stops[i].from <= sim->now_ns) {
            return true;
        }
    }
    if (sim->off_from_ns != SIM_NEVER && sim->off_from_ns > t && sim->off_from_ns <= sim->now_ns) {
        return true;
    }
    return sim->pwdn_rise_ns > t;
}

/* ---- devices ---- */

static void dev_defaults(sim_device_t *d)
{
    memset(d->regs, 0, sizeof(d->regs));
    d->regs[0x00] = d->id;
    d->regs[0x01] = 0x96;
    d->regs[0x02] = 0xC0;
    d->regs[0x03] = 0x60;
    for (int ch = 0; ch < 8; ++ch) {
        d->regs[0x05 + ch] = (ch < 6 || d->eight_channel) ? 0x61 : 0x00;
    }
    d->regs[0x14] = 0x0F;
    d->rdatac = true;
    d->phase = PH_IDLE;
    d->have_latch = false;
}

static int period_dr(const sim_t *sim)
{
    for (int i = 0; i < (int)NEURONIC_MAX_SLOTS; ++i) {
        if (sim->dev[i].fitted) {
            return sim->dev[i].regs[0x01] & 0x07;
        }
    }
    return 6;
}

static uint64_t period_ns(const sim_t *sim)
{
    switch (period_dr(sim)) {
    case 4:
        return 1000000u;
    case 5:
        return 2000000u;
    default:
        return 4000000u;
    }
}

static uint64_t settle_ns(const sim_t *sim)
{
    switch (period_dr(sim)) {
    case 4:
        return 4004395u;
    case 5:
        return 8004395u;
    default:
        return 16004395u;
    }
}

static bool mark_level(const sim_t *sim, int64_t k)
{
    bool level = true; /* J17 open: MARK pulled to DVDD */
    for (int i = 0; i < sim->nmark; ++i) {
        if (sim->mark_toggle[i] <= k) {
            level = !level;
        }
    }
    return level;
}

static uint32_t xorshift(uint32_t *state)
{
    uint32_t x = *state;
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    *state = x;
    return x;
}

static void put24(uint8_t *out, int32_t value)
{
    const uint32_t v = (uint32_t)value & 0xFFFFFFu;
    out[0] = (uint8_t)(v >> 16);
    out[1] = (uint8_t)(v >> 8);
    out[2] = (uint8_t)v;
}

static uint8_t reverse4(uint8_t n)
{
    return (uint8_t)(((n & 1u) << 3) | ((n & 2u) << 1) | ((n & 4u) >> 1) | ((n & 8u) >> 3));
}

static bool dev_alive(const sim_t *sim, const sim_device_t *d)
{
    return d->fitted && powered(sim, sim->now_ns) && clock_running(sim, sim->now_ns) && pwdn_high(sim);
}

static void convert(sim_t *sim, sim_device_t *d)
{
    const int64_t k = (int64_t)sim->gconv;
    const int channels = d->eight_channel ? 8 : 6;
    const bool pg = !(d->gpio2_low_at >= 0 && k == d->gpio2_low_at);
    uint8_t code = d->code;
    if (d->code_wrong_at >= 0 && k == d->code_wrong_at) {
        code ^= 0x03u;
    }
    const bool mark = mark_level(sim, k - d->mark_lag);
    uint8_t nibble = (uint8_t)((code << 2) | (pg ? 2u : 0u) | (mark ? 1u : 0u));
    if (d->status_reversed) {
        nibble = reverse4(nibble);
    }
    d->latch[0] = (d->status_bad_at >= 0 && k == d->status_bad_at) ? 0x80u : 0xC0u;
    d->latch[1] = 0x00;
    d->latch[2] = nibble;
    const bool stalled = d->stall_from >= 0 && k >= d->stall_from && d->have_latch;
    const bool ref_fault = sim->ref_fault_from >= 0 && k >= sim->ref_fault_from;
    if (!stalled) {
        for (int ch = 0; ch < channels; ++ch) {
            const uint8_t mux = d->regs[0x05 + ch] & 0x07u;
            int32_t value;
            if (ref_fault) {
                value = (ch % 2) ? 0x7FFFFF : -0x800000;
            } else if (d->railed) {
                value = 0x7FFFFF;
            } else if (mux == 0x03u) {
                const bool dvdd = ch == 2 || ch == 3;
                const double volts = dvdd ? d->dvdd_mv / 4000.0 : d->avdd_mv / 2000.0;
                value = (int32_t)(volts / 4.5 * 8388608.0) + (int32_t)(xorshift(&d->rng) % 5u) - 2;
            } else if (mux == 0x01u) {
                value = (int32_t)(xorshift(&d->rng) % 41u) - 20;
            } else {
                value = (int32_t)(xorshift(&d->rng) % 2001u) - 1000;
            }
            put24(d->latch + 3 + 3 * ch, value);
        }
    }
    d->have_latch = true;
}

static void do_edge(sim_t *sim)
{
    sim->gconv++;
    sim->last_edge_ns = sim->now_ns;
    for (int i = 0; i < (int)NEURONIC_MAX_SLOTS; ++i) {
        if (dev_alive(sim, &sim->dev[i])) {
            convert(sim, &sim->dev[i]);
        }
    }
    sim->latch_seq = 0;
    if (!sim->irq) {
        sim->latched_edge = true; /* GPIO interrupt status stays set while disarmed */
    }
    if (sim->irq) {
        const uint32_t seq = ++sim->isr_seq;
        sim->latch_seq = seq;
        sim->gconv_of_seq[seq % 4096u] = sim->gconv;
        if (sim->qcount < SIM_QUEUE) {
            const int slot = (sim->qhead + sim->qcount) % SIM_QUEUE;
            sim->q[slot].seq = seq;
            sim->q[slot].t_ns = sim->now_ns;
            sim->qcount++;
        }
    }
    uint64_t next = sim->now_ns + period_ns(sim);
    if (sim->anomaly_at >= 0 && (int64_t)sim->gconv + 1 == sim->anomaly_at) {
        next = (uint64_t)((int64_t)next + sim->anomaly_shift_ns);
    }
    sim->next_drdy_ns = sim->finish_pending ? SIM_NEVER : next;
    sim->finish_pending = false;
}

static uint64_t next_edge(sim_t *sim)
{
    if (sim->next_drdy_ns == SIM_NEVER) {
        return SIM_NEVER;
    }
    for (int i = 0; i < sim->nstops; ++i) {
        if (!sim->stop_applied[i] && sim->stops[i].from >= sim->now_ns &&
            sim->stops[i].from <= sim->next_drdy_ns) {
            sim->next_drdy_ns += sim->stops[i].until - sim->stops[i].from;
            sim->stop_applied[i] = true;
        }
    }
    return sim->next_drdy_ns;
}

static void advance_to(sim_t *sim, uint64_t t)
{
    for (;;) {
        if (sim->off_from_ns != SIM_NEVER && !sim->outage_applied && sim->off_from_ns <= t &&
            sim->off_from_ns >= sim->now_ns) {
            sim->now_ns = sim->off_from_ns;
            sim->outage_applied = true;
            sim->next_drdy_ns = SIM_NEVER;
            sim->finish_pending = false;
            for (int i = 0; i < (int)NEURONIC_MAX_SLOTS; ++i) {
                if (sim->dev[i].fitted) {
                    dev_defaults(&sim->dev[i]);
                }
            }
        }
        const uint64_t edge = next_edge(sim);
        if (edge == SIM_NEVER || edge > t) {
            break;
        }
        sim->now_ns = edge;
        do_edge(sim);
    }
    if (t > sim->now_ns) {
        sim->now_ns = t;
    }
}

/* ---- device-side (B-side) levels and edges ---- */

static int if_en_high(const sim_t *sim)
{
    return sim->configured[NEURONIC_PIN_IF_EN] && is_output(sim->mode[NEURONIC_PIN_IF_EN]) &&
           sim->level[NEURONIC_PIN_IF_EN] != 0;
}

static int host_level(const sim_t *sim, neuronic_pin_t pin)
{
    if (!sim->configured[pin]) {
        return pin == NEURONIC_PIN_CS3 ? 1 : 0; /* unconfigured pins float; R90 pulls CS3 A side high */
    }
    if (is_output(sim->mode[pin])) {
        return sim->level[pin];
    }
    return sim->mode[pin] == NEURONIC_PIN_INPUT_PULLUP ? 1 : 0;
}

static void check_boot_state(sim_t *sim)
{
    const struct {
        neuronic_pin_t pin;
        neuronic_pin_mode_t mode;
    } need[] = {
        {NEURONIC_PIN_CS1, NEURONIC_PIN_OUTPUT_HIGH},  {NEURONIC_PIN_CS2, NEURONIC_PIN_OUTPUT_HIGH},
        {NEURONIC_PIN_START, NEURONIC_PIN_OUTPUT_LOW}, {NEURONIC_PIN_RESET_N, NEURONIC_PIN_OUTPUT_LOW},
        {NEURONIC_PIN_PWDN_N, NEURONIC_PIN_OUTPUT_LOW}, {NEURONIC_PIN_SCLK, NEURONIC_PIN_OUTPUT_LOW},
        {NEURONIC_PIN_MOSI, NEURONIC_PIN_OUTPUT_LOW},  {NEURONIC_PIN_MISO, NEURONIC_PIN_INPUT_PULLDOWN},
        {NEURONIC_PIN_DRDY, NEURONIC_PIN_INPUT_PULLDOWN}, {NEURONIC_PIN_CS3, NEURONIC_PIN_INPUT_PULLUP},
    };
    for (size_t i = 0; i < sizeof(need) / sizeof(need[0]); ++i) {
        const neuronic_pin_t pin = need[i].pin;
        bool ok = sim->configured[pin];
        if (ok && is_output(need[i].mode)) {
            ok = is_output(sim->mode[pin]) &&
                 sim->level[pin] == (need[i].mode == NEURONIC_PIN_OUTPUT_HIGH ? 1 : 0);
        } else if (ok) {
            ok = sim->mode[pin] == need[i].mode;
        }
        if (!ok) {
            sim_violation(sim, "IF_EN raised with %s not in its boot state", pin_names[pin]);
        }
    }
}

static void on_reset_release(sim_t *sim)
{
    const uint64_t fall = sim->reset_fall_ns;
    const uint64_t width = sim->now_ns - fall;
    sim->resets++;
    const uint64_t cstart = clock_start(sim, fall);
    const bool compliant = width >= TCLK2_NS && cstart != SIM_NEVER && fall - cstart >= TPOR_NS &&
                           vcap1_ready(sim, fall) && clock_running(sim, sim->now_ns);
    if (compliant) {
        sim->last_compliant_ns = sim->now_ns;
        sim->compliant_resets++;
    }
    sim->last_reset_ns = sim->now_ns;
    if (clock_running(sim, sim->now_ns)) {
        for (int i = 0; i < (int)NEURONIC_MAX_SLOTS; ++i) {
            if (sim->dev[i].fitted && powered(sim, sim->now_ns)) {
                dev_defaults(&sim->dev[i]);
            }
        }
        sim->next_drdy_ns = sim->eff[NEURONIC_PIN_START] ? sim->now_ns + settle_ns(sim) : SIM_NEVER;
        sim->finish_pending = false;
    }
}

static void eval_edges(sim_t *sim)
{
    const int enabled = if_en_high(sim);
    int now_eff[NEURONIC_PIN_COUNT];
    for (int p = 0; p < NEURONIC_PIN_COUNT; ++p) {
        now_eff[p] = sim->eff[p];
    }
    now_eff[NEURONIC_PIN_IF_EN] = enabled;
    now_eff[NEURONIC_PIN_PWDN_N] = enabled ? host_level(sim, NEURONIC_PIN_PWDN_N) : 0;
    now_eff[NEURONIC_PIN_RESET_N] = enabled ? host_level(sim, NEURONIC_PIN_RESET_N) : 0;
    now_eff[NEURONIC_PIN_START] = enabled ? host_level(sim, NEURONIC_PIN_START) : 0;

    if (now_eff[NEURONIC_PIN_IF_EN] && !sim->eff[NEURONIC_PIN_IF_EN]) {
        check_boot_state(sim);
        sim->base_id_seen = false;
        sim->base_code_seen = false;
    }
    sim->eff[NEURONIC_PIN_IF_EN] = now_eff[NEURONIC_PIN_IF_EN];

    if (now_eff[NEURONIC_PIN_PWDN_N] != sim->eff[NEURONIC_PIN_PWDN_N]) {
        sim->eff[NEURONIC_PIN_PWDN_N] = now_eff[NEURONIC_PIN_PWDN_N];
        if (now_eff[NEURONIC_PIN_PWDN_N]) {
            sim->pwdn_rise_ns = sim->now_ns;
            sim->reset_fall_valid = false;
        } else {
            sim->next_drdy_ns = SIM_NEVER;
            sim->finish_pending = false;
        }
        for (int i = 0; i < (int)NEURONIC_MAX_SLOTS; ++i) {
            if (sim->dev[i].fitted) {
                dev_defaults(&sim->dev[i]);
            }
        }
    }
    if (now_eff[NEURONIC_PIN_RESET_N] != sim->eff[NEURONIC_PIN_RESET_N]) {
        sim->eff[NEURONIC_PIN_RESET_N] = now_eff[NEURONIC_PIN_RESET_N];
        if (!now_eff[NEURONIC_PIN_RESET_N]) {
            sim->reset_fall_ns = sim->now_ns;
            sim->reset_fall_valid = pwdn_high(sim);
        } else if (pwdn_high(sim) && sim->reset_fall_valid) {
            /* A pulse: RESET_N fell and rose while PWDN_N was high. Releasing a RESET_N
             * that was low through power-up is not counted as a reset pulse. */
            sim->reset_fall_valid = false;
            on_reset_release(sim);
        }
    }
    if (now_eff[NEURONIC_PIN_START] != sim->eff[NEURONIC_PIN_START]) {
        sim->eff[NEURONIC_PIN_START] = now_eff[NEURONIC_PIN_START];
        sim->finish_pending = false;
        if (now_eff[NEURONIC_PIN_START] && clock_running(sim, sim->now_ns) && pwdn_high(sim)) {
            sim->next_drdy_ns = sim->now_ns + settle_ns(sim);
        } else if (!now_eff[NEURONIC_PIN_START] && sim->next_drdy_ns != SIM_NEVER && pwdn_high(sim)) {
            /* SBAS499C §9.4.5 p.36: START low lets the conversion in progress complete, so
             * one more DRDY edge (and data update) follows. */
            sim->finish_pending = true;
        } else {
            sim->next_drdy_ns = SIM_NEVER;
        }
    }
}

static int cs_slot(neuronic_pin_t pin)
{
    return pin == NEURONIC_PIN_CS1 ? 1 : pin == NEURONIC_PIN_CS2 ? 2 : pin == NEURONIC_PIN_CS3 ? 3 : 0;
}

static void cs_changed(sim_t *sim, int slot, int level)
{
    const uint8_t bit = (uint8_t)(1u << (slot - 1));
    if (level == 0) {
        if ((sim->cs_mask & (uint8_t)~bit) != 0u) {
            sim_violation(sim, "CS%d asserted while CS%d is low", slot,
                          (sim->cs_mask & 1u) ? 1 : (sim->cs_mask & 2u) ? 2 : 3);
        }
        sim->cs_mask |= bit;
        if (sim->cs_rise_ns[slot - 1] != SIM_NEVER &&
            sim->now_ns - sim->cs_rise_ns[slot - 1] < TCLK2_NS) {
            sim_violation(sim, "CS%d high for less than tCSH", slot);
        }
        sim->cs_low = slot;
        sim->window_has_bytes = false;
        sim->window_gconv = sim->gconv;
        sim_device_t *d = &sim->dev[slot - 1];
        d->phase = PH_IDLE;
        d->pos = 0;
        d->out_len = 0;
    } else {
        if (sim->window_has_bytes && sim->now_ns - sim->last_byte_end_ns < TCLK4_NS) {
            sim_violation(sim, "CS%d released less than tSCCS after the last SCLK", slot);
        }
        sim->cs_mask &= (uint8_t)~bit;
        if (sim->cs_low == slot) {
            /* Another CS still low (already a violation) keeps that device selected. */
            sim->cs_low = (sim->cs_mask & 1u) ? 1 : (sim->cs_mask & 2u) ? 2 : (sim->cs_mask & 4u) ? 3 : 0;
        }
        sim->cs_rise_ns[slot - 1] = sim->now_ns;
    }
}

/* ---- HAL ---- */

static int hal_pin_mode(void *ctx, neuronic_pin_t pin, neuronic_pin_mode_t mode)
{
    sim_t *sim = ctx;
    if (pin == NEURONIC_PIN_CS3 && is_output(mode) && !(sim->base_id_seen && sim->base_code_seen)) {
        sim_violation(sim, "GPIO49 (CS3) made an output before 0x1D + slot code 01 was read on CS1");
    }
    const int before = host_level(sim, pin);
    if (mode == NEURONIC_PIN_OUTPUT_HIGH) {
        sim->level[pin] = 1;
    } else if (mode == NEURONIC_PIN_OUTPUT_LOW) {
        sim->level[pin] = 0;
    }
    sim->mode[pin] = mode;
    sim->configured[pin] = true;
    const int after = host_level(sim, pin);
    const int slot = cs_slot(pin);
    if (slot != 0 && before != after) {
        cs_changed(sim, slot, after);
    }
    eval_edges(sim);
    return 0;
}

static int hal_pin_write(void *ctx, neuronic_pin_t pin, int level)
{
    sim_t *sim = ctx;
    if (!sim->configured[pin] || !is_output(sim->mode[pin])) {
        sim_violation(sim, "write to %s while it is not an output", pin_names[pin]);
        return 0;
    }
    const int before = sim->level[pin];
    if (pin == NEURONIC_PIN_IF_EN && level && before == 0 && sim->cs_mask != 0u) {
        /* The ESP HAL attaches SPI2 as IF_EN rises and refuses while a CS is low. */
        sim_violation(sim, "IF_EN raised while a CS is low (SPI attach under CS)");
    }
    sim->level[pin] = level ? 1 : 0;
    const int slot = cs_slot(pin);
    if (slot != 0 && before != sim->level[pin]) {
        cs_changed(sim, slot, sim->level[pin]);
    }
    if (pin == NEURONIC_PIN_IF_EN && before == 1 && sim->level[pin] == 0) {
        sim->if_en_falls++;
        sim->pins_at_if_en_fall = (uint8_t)(sim->level[NEURONIC_PIN_START] |
                                            (sim->level[NEURONIC_PIN_RESET_N] << 1) |
                                            (sim->level[NEURONIC_PIN_PWDN_N] << 2));
    }
    eval_edges(sim);
    return 0;
}

static int hal_pin_read(void *ctx, neuronic_pin_t pin)
{
    sim_t *sim = ctx;
    return host_level(sim, pin);
}

static int hal_spi_set_clock(void *ctx, uint32_t hz)
{
    sim_t *sim = ctx;
    sim->sclk_hz = hz;
    return 0;
}

static uint8_t gpio_register_value(const sim_t *sim, const sim_device_t *d)
{
    const bool mark = mark_level(sim, (int64_t)sim->gconv);
    return (uint8_t)((d->code << 6) | (d->pg_register_low ? 0u : 0x20u) | (mark ? 0x10u : 0u) |
                     (d->regs[0x14] & 0x0Fu));
}

static void check_write(sim_t *sim, const sim_device_t *d, int slot, uint8_t address, uint8_t value)
{
    if (sim->last_compliant_ns == SIM_NEVER || sim->last_compliant_ns < sim->last_reset_ns ||
        disturbed_since(sim, sim->last_compliant_ns)) {
        sim_violation(sim, "WREG 0x%02X on slot %d after a non-compliant reset (clock < tPOR or "
                           "VCAP1 not ready)", address, slot);
    }
    if (address == 0x14u && !d->eight_channel) {
        sim_violation(sim, "GPIO register written on slot %d (A0.7 never writes it, REV-10)", slot);
    }
    if (address == 0x14u && (value & 0x0Fu) != 0x0Fu) {
        sim_violation(sim, "ADS GPIO output enabled on slot %d (GPIOC 0x%X)%s", slot, value & 0x0Fu,
                      (value & 0x02u) == 0u ? " including GPIO2" : "");
    }
    if (!d->eight_channel && (address == 0x0Bu || address == 0x0Cu)) {
        sim_violation(sim, "CH%dSET written on an ADS1299-6 (slot %d)", address - 4, slot);
    }
    if (address == 0x03u && (value & 0x16u) != 0u) { /* BIAS_MEAS, PD_BIAS, BIAS_LOFF_SENS */
        sim_violation(sim, "bias enabled in CONFIG3 (0x%02X) on slot %d", value, slot);
    }
    if ((address == 0x0Du || address == 0x0Eu) && value != 0u) {
        sim_violation(sim, "bias derivation enabled (0x%02X=0x%02X) on slot %d", address, value, slot);
    }
    if ((address == 0x04u || address == 0x0Fu || address == 0x10u || address == 0x11u) && value != 0u) {
        sim_violation(sim, "lead-off configured (0x%02X=0x%02X) on slot %d", address, value, slot);
    }
    if (address == 0x17u && (value & 0x02u) != 0u) {
        sim_violation(sim, "lead-off comparators powered on slot %d", slot);
    }
    if (address >= 0x05u && address <= 0x0Cu) {
        const uint8_t mux = value & 0x07u;
        if (mux == 0x02u || mux == 0x06u || mux == 0x07u) {
            sim_violation(sim, "bias MUX selected in CH%dSET on slot %d", address - 4, slot);
        }
    }
}

static void apply_write(sim_device_t *d, uint8_t address, uint8_t value)
{
    if (address == 0x00u || address == 0x12u || address == 0x13u) {
        return;
    }
    if (!d->eight_channel && (address == 0x0Bu || address == 0x0Cu)) {
        d->ch78_writes++;
        return;
    }
    if (!d->eight_channel && address >= 0x0Du && address <= 0x11u) {
        value &= 0x3Fu;
    }
    if (address == 0x14u) {
        d->regs[0x14] = (uint8_t)((d->regs[0x14] & 0xF0u) | (value & 0x0Fu));
        return;
    }
    d->regs[address] = value;
}

static void served_frame(sim_t *sim, int slot, const sim_device_t *d, uint8_t len, bool rdatac)
{
    sim->frame_reads++;
    if (sim->gconv != sim->window_gconv ||
        (sim->next_drdy_ns != SIM_NEVER && sim->last_byte_end_ns + GUARD_NS > sim->next_drdy_ns)) {
        sim->late_reads++;
    }
    if (rdatac && sim->nserved < SIM_MAX_SERVED) {
        sim->served[sim->nserved].seq = sim->latch_seq;
        sim->served[sim->nserved].slot = (uint8_t)slot;
        sim->served[sim->nserved].len = len;
        memcpy(sim->served[sim->nserved].bytes, d->out, len);
        sim->nserved++;
    }
}

static uint8_t device_byte(sim_t *sim, int slot, uint8_t in, uint64_t gap_ns)
{
    sim_device_t *d = &sim->dev[slot - 1];
    if (d->miso_stuck_high) {
        return 0xFF;
    }
    if (!dev_alive(sim, d) || !sim->eff[NEURONIC_PIN_RESET_N]) {
        return 0x00; /* not decoded without CLK (SBAS499C §9.5.3); host pull-down */
    }
    const uint8_t frame_len = d->eight_channel ? 27u : 21u;
    uint8_t out = 0x00;
    /* In RDATAC mode any non-zero byte is a command (DIN stays low while reading data). */
    const bool opcode = d->rdatac ? in != 0x00u : d->phase == PH_IDLE && in != 0x00u;
    if (opcode && (sim->finish_pending || sim->byte_started_finishing)) {
        /* SBAS499C §9.4.5 p.36: after START low the conversion in progress still completes
         * and updates the data. The firmware waits it out before its next command. A byte
         * that straddles that last edge counts too: the edge clears finish_pending before
         * the byte is decoded. */
        sim_violation(sim, "command 0x%02X on slot %d while the conversion begun before START low "
                           "is still completing", in, slot);
    }
    if (d->rdatac) {
        if (d->pos == 0u) {
            memcpy(d->out, d->latch, frame_len);
            d->out_len = frame_len;
        }
        if (d->pos < d->out_len) {
            out = d->out[d->pos++];
            if (d->pos == d->out_len) {
                served_frame(sim, slot, d, frame_len, true);
            }
        }
        if (in == NEURONIC_ADS_SDATAC) {
            d->rdatac = false;
            d->phase = PH_IDLE;
        } else if ((in & 0xE0u) == NEURONIC_ADS_RREG || (in & 0xE0u) == NEURONIC_ADS_WREG) {
            sim_violation(sim, "register command 0x%02X ignored in RDATAC (slot %d)", in, slot);
        }
        return out;
    }
    switch (d->phase) {
    case PH_IDLE:
        if (in == NEURONIC_ADS_RDATAC) {
            /* SBAS499C §9.5.3.7 p.41, Figure 46: "a keep out zone of 4 tCLK cycles around
             * the DRDY pulse where this command cannot be issued in". The byte spans
             * [byte_start_ns, now_ns]; an edge that fell during the byte counts too. */
            const uint64_t next = next_edge(sim);
            const bool near_previous = sim->last_edge_ns != SIM_NEVER &&
                                       sim->last_edge_ns + TCLK4_NS > sim->byte_start_ns;
            const bool near_next = next != SIM_NEVER && next < sim->now_ns + TCLK4_NS;
            if (near_previous || near_next) {
                sim_violation(sim, "RDATAC inside the 4 tCLK keep-out around DRDY (slot %d)", slot);
            }
            d->rdatac = true;
            d->pos = 0;
        } else if (in == NEURONIC_ADS_RDATA) {
            memcpy(d->out, d->latch, frame_len);
            d->out_len = frame_len;
            d->pos = 0;
            d->phase = PH_RDATA_OUT;
        } else if ((in & 0xE0u) == NEURONIC_ADS_RREG) {
            d->start = in & 0x1Fu;
            d->phase = PH_RREG_N;
        } else if ((in & 0xE0u) == NEURONIC_ADS_WREG) {
            d->start = in & 0x1Fu;
            d->phase = PH_WREG_N;
        } else if (in != NEURONIC_ADS_SDATAC && in != 0x00u) {
            sim_violation(sim, "unexpected opcode 0x%02X on slot %d", in, slot);
        }
        break;
    case PH_RREG_N:
    case PH_WREG_N:
        if (gap_ns < TCLK4_NS) {
            sim_violation(sim, "command byte sent less than tSDECODE after the previous byte");
        }
        d->count = (uint8_t)(in + 1u);
        d->pos = 0;
        if (d->phase == PH_RREG_N) {
            for (uint8_t i = 0; i < d->count && d->start + i < NEURONIC_REGISTER_COUNT; ++i) {
                const uint8_t address = (uint8_t)(d->start + i);
                d->out[i] = address == 0x14u ? gpio_register_value(sim, d) : d->regs[address];
                if ((int)address == d->corrupt_reg) {
                    d->out[i] ^= 0x10u;
                }
            }
            d->out_len = d->count;
            d->phase = PH_RREG_OUT;
        } else {
            d->phase = PH_WREG_DATA;
        }
        break;
    case PH_RREG_OUT:
        out = d->pos < d->out_len ? d->out[d->pos] : 0x00;
        if (slot == 1 && d->start + d->pos == 0x00u && (out & 0x1Fu) == NEURONIC_ID_ADS1299_6) {
            sim->base_id_seen = true;
        }
        if (slot == 1 && d->start + d->pos == 0x14u && ((out >> 6) & 3u) == 1u) {
            sim->base_code_seen = true;
        }
        if (++d->pos >= d->count) {
            d->phase = PH_IDLE;
        }
        break;
    case PH_WREG_DATA: {
        if (gap_ns < TCLK4_NS) {
            sim_violation(sim, "WREG data byte sent less than tSDECODE after the previous byte");
        }
        const uint8_t address = (uint8_t)(d->start + d->pos);
        if (address < NEURONIC_REGISTER_COUNT) {
            check_write(sim, d, slot, address, in);
            apply_write(d, address, in);
        }
        sim->wreg_bytes++;
        if (++d->pos >= d->count) {
            d->phase = PH_IDLE;
        }
        break;
    }
    case PH_RDATA_OUT:
        out = d->out[d->pos++];
        if (d->pos >= d->out_len) {
            served_frame(sim, slot, d, d->out_len, false);
            d->phase = PH_IDLE;
        }
        break;
    default:
        break;
    }
    return out;
}

static int hal_spi_transfer(void *ctx, const uint8_t *tx, uint8_t *rx, size_t len)
{
    sim_t *sim = ctx;
    sim->spi_calls++;
    if (sim->spi_fail_at != 0u && sim->spi_calls == sim->spi_fail_at) {
        return -1; /* injected driver failure */
    }
    if (!sim->eff[NEURONIC_PIN_IF_EN]) {
        sim->transfers_with_if_en_low++;
        sim_violation(sim, "SCLK while IF_EN is low");
    }
    if (sim->cs_low != 0) {
        const uint64_t power_event = max64(sim->pwdn_rise_ns,
                                           (sim->off_from_ns != SIM_NEVER && sim->now_ns >= sim->off_until_ns)
                                               ? sim->off_until_ns
                                               : 0u);
        if (sim->last_reset_ns == SIM_NEVER || sim->last_reset_ns < power_event) {
            sim_violation(sim, "SPI before the first RESET_N pulse after power-up (CS%d)", sim->cs_low);
        } else if (sim->now_ns - sim->last_reset_ns < TCLK18_NS) {
            sim_violation(sim, "SPI within 18 tCLK of RESET_N release");
        }
    }
    advance_to(sim, sim->now_ns + sim->xfer_overhead_ns);
    if (len > 3u && sim->slow_read_ns != 0u) {
        advance_to(sim, sim->now_ns + sim->slow_read_ns);
    }
    const uint64_t byte_ns = (8000000000ull + sim->sclk_hz - 1u) / sim->sclk_hz;
    for (size_t i = 0; i < len; ++i) {
        const uint64_t gap = sim->window_has_bytes ? sim->now_ns - sim->last_byte_end_ns : SIM_NEVER;
        sim->byte_start_ns = sim->now_ns;
        sim->byte_started_finishing = sim->finish_pending;
        advance_to(sim, sim->now_ns + byte_ns);
        const uint8_t in = tx != NULL ? tx[i] : 0x00u;
        uint8_t out = 0x00;
        if (sim->cs_low != 0 && sim->dev[sim->cs_low - 1].fitted) {
            /* Bytes inside one transfer call follow each other with no decode gap. */
            out = device_byte(sim, sim->cs_low, in, i == 0 ? gap : 0u);
        }
        if (rx != NULL) {
            rx[i] = out;
        }
        sim->last_byte_end_ns = sim->now_ns;
        sim->window_has_bytes = true;
    }
    return 0;
}

static void hal_delay_us(void *ctx, uint32_t us)
{
    sim_t *sim = ctx;
    advance_to(sim, sim->now_ns + (uint64_t)us * 1000u);
}

static void hal_sleep_ms(void *ctx, uint32_t ms)
{
    sim_t *sim = ctx;
    advance_to(sim, sim->now_ns + (uint64_t)ms * 1000000u);
}

static uint64_t hal_now_us(void *ctx)
{
    sim_t *sim = ctx;
    return sim->now_ns / 1000u;
}

static int hal_drdy_enable(void *ctx, bool enable)
{
    sim_t *sim = ctx;
    if (enable && !sim->eff[NEURONIC_PIN_START]) {
        /* START high first forces DRDY high [SBAS499C §9.4.1.1 p.34]; arming before it lets a
         * latched edge through with a live timestamp. */
        sim_violation(sim, "DRDY armed while START is low");
    }
    sim->irq = enable;
    sim->qhead = 0;
    sim->qcount = 0;
    if (enable && sim->latched_edge && sim->stale_irq_on_arm) {
        /* Pessimistic ESP model: an edge latched while disarmed fires once on arming, and
         * the ISR stamps it with the arming time. */
        const uint32_t seq = ++sim->isr_seq;
        sim->gconv_of_seq[seq % 4096u] = UINT64_MAX;
        sim->q[0].seq = seq;
        sim->q[0].t_ns = sim->now_ns + sim->isr_latency_ns;
        sim->qcount = 1;
        sim->stale_events++;
    }
    sim->latched_edge = false;
    return 0;
}

static int hal_wait_drdy(void *ctx, uint32_t timeout_us, neuronic_drdy_event_t *event)
{
    sim_t *sim = ctx;
    if (sim->qcount == 0) {
        const uint64_t deadline = sim->now_ns + (uint64_t)timeout_us * 1000u;
        for (;;) {
            const uint64_t edge = next_edge(sim);
            if (edge == SIM_NEVER || edge > deadline) {
                advance_to(sim, deadline);
                return 0;
            }
            advance_to(sim, edge);
            if (sim->qcount > 0) {
                advance_to(sim, edge + sim->isr_latency_ns);
                break;
            }
        }
    }
    event->seq = sim->q[sim->qhead].seq;
    event->t_us = sim->q[sim->qhead].t_ns / 1000u;
    sim->qhead = (sim->qhead + 1) % SIM_QUEUE;
    sim->qcount--;
    event->backlog = (uint32_t)sim->qcount;
    return 1;
}

static void hal_log(void *ctx, const char *text)
{
    sim_t *sim = ctx;
    snprintf(sim->last_log, sizeof(sim->last_log), "%s", text);
    if (sim->verbose) {
        fprintf(stderr, "[%.3f ms] %s\n", (double)sim->now_ns / 1e6, text);
    }
}

/* ---- setup ---- */

void sim_init(sim_t *sim)
{
    memset(sim, 0, sizeof(*sim));
    sim->sclk_hz = 1000000u;
    sim->stack_on_ns = 0;
    sim->off_from_ns = SIM_NEVER;
    sim->off_until_ns = SIM_NEVER;
    sim->rail_ramp_ns = 5000000u;
    sim->pg_hold_ns = 20000000u;
    sim->vcap1_charge_ns = 2400000000ull;
    sim->vcap1_hold_ns = 200000000ull;
    sim->pwdn_rise_ns = 0;
    sim->last_reset_ns = SIM_NEVER;
    sim->last_compliant_ns = SIM_NEVER;
    sim->next_drdy_ns = SIM_NEVER;
    sim->last_edge_ns = SIM_NEVER;
    sim->anomaly_at = -1;
    sim->ref_fault_from = -1;
    sim->isr_latency_ns = 30000u;
    sim->stale_irq_on_arm = true; /* pessimistic: assume the ESP GPIO latch survives disarm */
    sim->xfer_overhead_ns = 2000u;
    for (int i = 0; i < (int)NEURONIC_MAX_SLOTS; ++i) {
        sim->cs_rise_ns[i] = SIM_NEVER;
    }
    sim->verbose = getenv("SIM_VERBOSE") != NULL;

    sim->hal.ctx = sim;
    sim->hal.pin_mode = hal_pin_mode;
    sim->hal.pin_write = hal_pin_write;
    sim->hal.pin_read = hal_pin_read;
    sim->hal.spi_set_clock = hal_spi_set_clock;
    sim->hal.spi_transfer = hal_spi_transfer;
    sim->hal.delay_us = hal_delay_us;
    sim->hal.sleep_ms = hal_sleep_ms;
    sim->hal.now_us = hal_now_us;
    sim->hal.drdy_enable = hal_drdy_enable;
    sim->hal.wait_drdy = hal_wait_drdy;
    sim->hal.log = hal_log;
}

void sim_fit(sim_t *sim, uint8_t slot, uint8_t id, uint8_t code, bool eight_channel)
{
    sim_device_t *d = &sim->dev[slot - 1u];
    memset(d, 0, sizeof(*d));
    d->fitted = true;
    d->id = id;
    d->code = code;
    d->eight_channel = eight_channel;
    d->avdd_mv = 5000;
    d->dvdd_mv = 3300;
    d->stall_from = -1;
    d->gpio2_low_at = -1;
    d->code_wrong_at = -1;
    d->status_bad_at = -1;
    d->corrupt_reg = -1;
    d->rng = 0x9E3779B9u * (uint32_t)(slot + 1u);
    dev_defaults(d);
}

void sim_a07_stack(sim_t *sim, uint8_t slot_bitmap)
{
    for (uint8_t slot = 1; slot <= NEURONIC_MAX_SLOTS; ++slot) {
        if ((slot_bitmap >> (slot - 1u)) & 1u) {
            sim_fit(sim, slot, 0x3D, slot, false);
        }
    }
}

void sim_a05_board(sim_t *sim)
{
    sim_fit(sim, 1, 0x3E, 0, true);
    sim->clock_on_pwdn = true;
}

void sim_add_clock_stop(sim_t *sim, uint64_t from_ns, uint64_t duration_ns)
{
    if (sim->nstops < SIM_MAX_STOPS) {
        sim->stops[sim->nstops].from = from_ns;
        sim->stops[sim->nstops].until = from_ns + duration_ns;
        sim->stop_applied[sim->nstops] = false;
        sim->nstops++;
    }
}

void sim_add_outage(sim_t *sim, uint64_t from_ns, uint64_t duration_ns)
{
    sim->off_from_ns = from_ns;
    sim->off_until_ns = from_ns + duration_ns;
    sim->outage_applied = false;
}

void sim_toggle_mark(sim_t *sim, int64_t at_gconv)
{
    if (sim->nmark < 16) {
        sim->mark_toggle[sim->nmark++] = at_gconv;
    }
}

neuronic_stack_config_t sim_default_config(void)
{
    const neuronic_stack_config_t config = {
        .vcap1_wait_ms = 3000u,
        .ref_settle_ms = 1000u,
        .recovery_probe_wait_ms = 100u,
        .recovery_wait_ms = 1000u,
        .recovery_attempts = 6u,
        .period_tolerance_ppm = 10000u,
        .sclk_hz = 1000000u,
        .sclk_max_hz = 1000000u,
        .rate_sps = 250u,
        .bench_internal_clock = false,
    };
    return config;
}
