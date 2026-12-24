#include "fake.h"

#include <string.h>

static void rule(fake_t *f, bool good, const char *text)
{
    if (!good) {
        if (f->broken++ == 0u) {
            f->broken_text = text;
        }
    }
}

static bool clock_runs(const fake_t *f) { return f->supplies; }
static bool run_ok(const fake_t *f)
{
    return f->run_ok_stuck || (f->pin[NEU_PIN_IF_EN] && f->supplies && f->t >= f->if_en_since + f->ready_after);
}

static void push(fake_t *f, neu_edge_t source, uint64_t ticks)
{
    if ((f->armed >> source & 1u) == 0u) {
        return;
    }
    if (f->event_in - f->event_out == FAKE_EVENTS) {
        f->lost[source]++;
        return;
    }
    f->event[f->event_in++ % FAKE_EVENTS] = (neu_edge_event_t){source, ticks};
}

void fake_edge(fake_t *f, neu_edge_t source) { push(f, source, f->t); }

static void reset_chips(fake_t *f)
{
    f->reference_since = 0;
    for (unsigned i = 0; i < 2u; ++i) {
        fake_chip_t *c = &f->chip[i];
        static const uint8_t defaults[24] = {0x3D, 0x96, 0xC0, 0x60, 0, 0x61, 0x61, 0x61, 0x61, 0x61, 0x61};
        const uint8_t id = c->reg[0], gpio = c->reg[0x14];
        memcpy(c->reg, defaults, sizeof(c->reg));
        c->reg[0] = id;
        c->reg[0x14] = gpio;
        c->reg[0x0B] = c->reg[0x0C] = i == 1u ? 0x61 : 0; /* CH7SET, CH8SET: nobody knows what they give */
        c->rdatac = true;
        c->conversion = 0;
    }
}

void fake_init(fake_t *f, unsigned boards)
{
    memset(f, 0, sizeof(*f));
    f->t = 1000;
    f->supplies = true;
    f->ready_after = NEU_US(5);
    f->skew = 3;
    f->pin[NEU_PIN_CS1_N] = f->pin[NEU_PIN_CS2_N] = true;
    for (unsigned i = 0; i < 2u; ++i) {
        f->chip[i].fitted = i < boards;
        f->chip[i].reg[0] = 0x3D;
        f->chip[i].reg[0x14] = i == 0u ? 0x7F : 0xBF;
    }
    reset_chips(f);
}

void fake_run_ok_falls(fake_t *f)
{
    if (!f->supplies) {
        return;
    }
    const bool was = run_ok(f);
    f->supplies = false;
    f->fell_at = f->t;
    f->chip[0].conversion = f->chip[1].conversion = 0;
    if (was && !f->fail_no_edge && (f->armed >> NEU_EDGE_RUN_OK_FALL & 1u) != 0u) {
        push(f, NEU_EDGE_RUN_OK_FALL, f->t);
        f->latch = true;
        f->latch_ticks = f->t;
        f->pin[NEU_PIN_START] = false; /* the interrupt */
        f->pin[NEU_PIN_IF_EN] = false;
    }
}

static uint64_t period(const fake_t *f)
{
    return (uint64_t)((int64_t)NEU_PERIOD_TICKS + (int64_t)NEU_PERIOD_TICKS * f->ppm / 1000000);
}

static void edge(fake_t *f, unsigned i)
{
    fake_chip_t *c = &f->chip[i];
    const uint64_t ticks = c->conversion;
    c->edges++;
    const bool mine = f->bad_edge == c->edges && (f->bad_chip == i || f->bad_chip == 2u);
    if (mine && f->bad_lost) {
        f->lost[i]++;
    } else if (!(mine && f->bad_missing)) {
        push(f, i == 0u ? NEU_EDGE_DRDY1_FALL : NEU_EDGE_DRDY2_FALL, ticks);
        if (mine && f->bad_double) {
            push(f, i == 0u ? NEU_EDGE_DRDY1_FALL : NEU_EDGE_DRDY2_FALL, ticks);
        }
    }
    c->last_edge = ticks;
    rule(f, ticks >= f->last_clock + NEU_US(3) || f->last_clock == 0u, "clock less than 3 us before DRDY");
    /* The next one. START low lets the running conversion end, that was this one. */
    c->conversion = f->pin[NEU_PIN_START] || f->start_stuck ? ticks + period(f) : 0u;
    if (c->conversion != 0u && f->bad_edge == c->edges + 1u && (f->bad_chip == i || f->bad_chip == 2u)) {
        c->conversion = (uint64_t)((int64_t)c->conversion + f->bad_shift);
    }
}

void fake_advance(fake_t *f, uint64_t ticks)
{
    const uint64_t end = f->t + ticks;
    for (;;) {
        unsigned next = 2;
        for (unsigned i = 0; i < 2u; ++i) {
            const uint64_t at = f->chip[i].conversion;
            if (f->chip[i].fitted && at != 0u && at <= end && (next == 2u || at < f->chip[next].conversion)) {
                next = i;
            }
        }
        if (next == 2u) {
            break;
        }
        if (f->chip[next].conversion > f->t) {
            f->t = f->chip[next].conversion;
        }
        edge(f, next);
    }
    f->t = end;
}

/* Every HAL call takes one tick, faster than any real one, so that a pause that is too short shows.
 * And each may be the one at which RUN_OK falls. */
static fake_t *enter(void *ctx)
{
    fake_t *f = ctx;
    fake_advance(f, 1);
    if (++f->call == f->sleep_at_call) {
        f->start_when_asleep = f->pin[NEU_PIN_START];
        fake_advance(f, NEU_US(f->stall_us));
    }
    if (f->fail_at_time != 0u && f->t >= f->fail_at_time) {
        f->fail_at_time = 0;
        fake_run_ok_falls(f);
    }
    if (f->call == f->fail_at_call) {
        fake_run_ok_falls(f);
        fake_advance(f, NEU_US(f->fall_sleep_us));
    }
    return f;
}

static uint64_t now_ticks(void *ctx) { return enter(ctx)->t; }
static void delay_us(void *ctx, uint32_t us) { fake_advance(enter(ctx), NEU_US(us)); }
static bool pin_read(void *ctx, neu_pin_t pin)
{
    fake_t *f = enter(ctx);
    return pin == NEU_PIN_RUN_OK ? run_ok(f) : f->pin[pin];
}

static void pin_write(void *ctx, neu_pin_t pin, bool level)
{
    fake_t *f = enter(ctx);
    const bool before = f->pin[pin];
    if (pin == NEU_PIN_IF_EN && level) {
        if (f->latch) {
            return;
        }
        rule(f, f->pin[NEU_PIN_CS1_N] && f->pin[NEU_PIN_CS2_N] && !f->pin[NEU_PIN_START] &&
                    !f->pin[NEU_PIN_RESET_N] && !f->pin[NEU_PIN_PWDN_N], "IF_EN high before the other pins are safe");
        rule(f, f->armed == 7u, "IF_EN high before capture is armed");
        f->if_en_since = f->t;
        f->raised++;
    }
    if (pin == NEU_PIN_IF_EN && !level && before && run_ok(f) && (f->armed >> NEU_EDGE_RUN_OK_FALL & 1u) != 0u) {
        rule(f, false, "IF_EN low while RUN_OK is armed");
    }
    f->pin[pin] = level;
    if (level == before || !f->pin[NEU_PIN_IF_EN]) {
        return;
    }
    switch (pin) {
    case NEU_PIN_PWDN_N:
        rule(f, f->t >= f->if_en_since + f->ready_after + NEU_MS(35), "PWDN high before RUN_OK was good for 35 ms");
        f->pwdn_since = f->t;
        break;
    case NEU_PIN_RESET_N:
        if (!level) {
            rule(f, f->t >= f->pwdn_since + NEU_MS(10000), "reset less than 10 s after PWDN");
            f->reset_low_since = f->t;
        } else if (f->reset_low_since != 0u) {
            rule(f, f->t >= f->reset_low_since + NEU_US(10), "reset pulse too short");
            f->reset_high_since = f->t;
            reset_chips(f);
        }
        break;
    case NEU_PIN_START:
        if (level) {
            rule(f, f->reference_since != 0u && f->t >= f->reference_since + NEU_MS(1000), "START less than 1 s after the reference");
            for (unsigned i = 0; i < 2u; ++i) {
                f->chip[i].edges = 0;
                f->chip[i].conversion = clock_runs(f) && f->chip[i].fitted
                                            ? f->t + NEU_SETTLE_TICKS + (uint64_t)((int64_t)i * f->skew) : 0u;
                if (f->bad_edge == 1u && f->chip[i].conversion != 0u && (f->bad_chip == i || f->bad_chip == 2u)) {
                    f->chip[i].conversion = (uint64_t)((int64_t)f->chip[i].conversion + f->bad_shift);
                }
            }
        } else {
            f->edges_at_stop = f->chip[0].edges;
        }
        break;
    case NEU_PIN_CS1_N:
    case NEU_PIN_CS2_N: {
        const unsigned i = pin == NEU_PIN_CS1_N ? 0u : 1u;
        if (level) {
            rule(f, f->t >= f->last_clock + NEU_US(3), "CS high less than 3 us after the clock");
            f->chip[i].cs_high_at = f->last_cs_high = f->t;
        } else {
            rule(f, f->t >= f->chip[i].cs_high_at + NEU_US(2), "CS high less than 2 us");
            rule(f, f->t >= f->last_cs_high + NEU_US(1), "less than 1 us between chips");
            rule(f, f->pin[i == 0u ? NEU_PIN_CS2_N : NEU_PIN_CS1_N], "both CS low");
        }
        break;
    }
    default:
        break;
    }
}

/* Forbidden values, written down independently of the guard. */
static bool write_ok(unsigned chip, uint8_t a, uint8_t v)
{
    if (a >= 5u && a <= 10u) {
        return (v & 0x08u) == 0u && (v & 0x70u) != 0x70u && (v & 7u) != 2u && (v & 7u) < 6u;
    }
    if (a == 3u) {
        return v == 0xE8u || (chip == 0u && v == 0xECu);
    }
    if (a == 0x0Du || a == 0x0Eu) {
        return v == 0u || (chip == 0u && (v == 1u || v == 3u || v == 7u || v == 0x3Fu));
    }
    return (a == 1u && v == 0x96u) || (a == 2u && (v == 0xC0u || v == 0xD0u)) ||
           (v == 0u && (a == 4u || (a >= 0x0Fu && a <= 0x11u) || (a >= 0x15u && a <= 0x17u)));
}

static void frame(fake_t *f, unsigned i, uint8_t *rx)
{
    fake_chip_t *c = &f->chip[i];
    rx[0] = 0xC0;
    rx[1] = 0;
    rx[2] = c->reg[0x14] >> 4;
    if (f->bad_edge != 0u && c->edges >= f->bad_edge && (f->bad_chip == i || f->bad_chip == 2u)) {
        for (unsigned k = 0; k < 3u; ++k) {
            rx[k] ^= f->status_xor[k];
        }
    }
    for (unsigned k = 0; k < 6u; ++k) {
        int32_t v = (int32_t)(c->edges * 16u + k + 100u * i); /* tells which conversion it is */
        if ((c->reg[5u + k] & 7u) == 3u) {
            v = k == 2u || k == 3u ? 1537912 : 4660338; /* 3.3 V / 4 and 5.0 V / 2 */
            v = c->edges < 4u ? v / 2 : v; /* the filter has not settled */
        }
        v += c->value[k];
        rx[3u + 3u * k] = (uint8_t)((uint32_t)v >> 16);
        rx[4u + 3u * k] = (uint8_t)((uint32_t)v >> 8);
        rx[5u + 3u * k] = (uint8_t)v;
    }
}

static neu_hal_err_t spi_transfer(void *ctx, const uint8_t *tx, uint8_t *rx, size_t length, neu_sample_point_t point)
{
    fake_t *f = enter(ctx);
    memset(rx, 0, length);
    f->spi_count++;
    if (f->spi_count == f->stall_at) {
        fake_advance(f, NEU_US(f->stall_us));
    }
    if (f->latch) {
        return NEU_HAL_ERR_STATE;
    }
    if (f->spi_count == f->spi_error_at) {
        return NEU_HAL_ERR_SPI;
    }
    const uint64_t begin = f->t;
    rule(f, f->pin[NEU_PIN_IF_EN], "SPI while IF_EN is low");
    rule(f, clock_runs(f) || f->fell_at + NEU_US(1) >= f->t, "SPI while the master clock stands still");
    rule(f, f->reset_high_since != 0u && f->t >= f->reset_high_since + NEU_US(50), "SPI too soon after reset");
    for (unsigned i = 0; i < 2u; ++i) {
        rule(f, f->chip[i].last_edge == 0u || begin >= f->chip[i].last_edge + NEU_US(3), "clock less than 3 us after DRDY");
    }
    const uint32_t edges_before = f->chip[0].edges + f->chip[1].edges;
    fake_advance(f, NEU_US(8) * length);
    if (f->pin[NEU_PIN_START]) {
        rule(f, f->stall_us != 0u || edges_before == f->chip[0].edges + f->chip[1].edges, "DRDY during a transfer");
    }
    f->last_clock = f->t;
    const unsigned i = !f->pin[NEU_PIN_CS1_N] ? 0u : 1u;
    rule(f, !f->pin[i == 0u ? NEU_PIN_CS1_N : NEU_PIN_CS2_N], "SPI without CS");
    fake_chip_t *c = &f->chip[i];
    if (!c->fitted || !clock_runs(f)) {
        memset(rx, f->open_miso, length);
        return NEU_HAL_OK;
    }
    const uint8_t op = tx[0];
    if (point != NEU_SAMPLE_HALF_CLOCK_LATER) {
        f->falling_reads++;
        rule(f, op == 0x20u && length == 3u, "falling edge used for something else than the ID");
    }
    if (f->marker_moves && op != 0x20u) { /* not with the ID, or two reads would look the same */
        f->chip[0].reg[0x14] ^= 0x10u;
    }
    if (op == 0x11u && length == 1u) {
        c->rdatac = false;
    } else if (op == 0x10u && length == 1u) {
        c->rdatac = true;
    } else if (c->rdatac) {
        rule(f, op == 0u && length == 21u, "command in RDATAC mode");
        frame(f, i, rx);
    } else if ((op & 0xE0u) == 0x20u) {
        rule(f, length == 2u + tx[1] + 1u && (op & 0x1Fu) + tx[1] < 24u, "bad RREG");
        memcpy(rx + 2, &c->reg[op & 0x1Fu], length - 2u);
        if (point == NEU_SAMPLE_FALLING_EDGE && f->falling_point_bad) {
            rx[2] ^= 1u;
        }
    } else if ((op & 0xE0u) == 0x40u) {
        rule(f, length == 2u + tx[1] + 1u && (op & 0x1Fu) + tx[1] < 24u, "bad WREG");
        rule(f, !f->pin[NEU_PIN_START], "WREG while converting");
        for (size_t k = 2; k < length; ++k) {
            const uint8_t a = (uint8_t)((op & 0x1Fu) + k - 2u);
            rule(f, write_ok(i, a, tx[k]), "forbidden register value");
            c->reg[a] = tx[k];
            if (a == f->wrong_write_reg && a != 0u && i == f->wrong_write_chip) {
                c->reg[a] ^= 0x10u;
            }
            if (a == 3u && f->reference_since == 0u) {
                f->reference_since = f->t;
            }
        }
    } else {
        rule(f, false, "unknown command");
    }
    if (f->spi_count == f->flip_at) {
        rx[length - 1u] ^= 0x01u;
    }
    return NEU_HAL_OK;
}

static void capture_arm(void *ctx, uint32_t mask)
{
    fake_t *f = enter(ctx);
    f->armed |= mask;
    uint32_t keep = f->event_out;
    for (uint32_t i = f->event_out; i != f->event_in; ++i) {
        const neu_edge_event_t e = f->event[i % FAKE_EVENTS];
        if ((mask >> e.source & 1u) == 0u) {
            f->event[keep++ % FAKE_EVENTS] = e;
        }
    }
    f->event_in = keep;
    for (unsigned i = 0; i < NEU_EDGE_COUNT; ++i) {
        if ((mask >> i & 1u) != 0u) {
            f->lost[i] = 0;
        }
    }
}

static void capture_disarm(void *ctx, uint32_t mask) { enter(ctx)->armed &= ~mask; }

static bool capture_pop(void *ctx, neu_edge_event_t *event)
{
    fake_t *f = enter(ctx);
    if (f->event_in == f->event_out) {
        return false;
    }
    *event = f->event[f->event_out++ % FAKE_EVENTS];
    return true;
}

static bool capture_wait(void *ctx, neu_edge_event_t *event, uint32_t timeout_us)
{
    fake_t *f = enter(ctx);
    const uint64_t end = f->t + NEU_US(timeout_us);
    /* From edge to edge. A missing edge brings no event, so there may be several. */
    while (f->event_in == f->event_out && f->t < end) {
        uint64_t next = end;
        for (unsigned i = 0; i < 2u; ++i) {
            const uint64_t at = f->chip[i].conversion;
            if (f->chip[i].fitted && at > f->t && at < next) {
                next = at;
            }
        }
        fake_advance(f, next - f->t);
    }
    if (f->event_in == f->event_out) {
        return false;
    }
    *event = f->event[f->event_out++ % FAKE_EVENTS];
    return true;
}

static uint32_t capture_lost(void *ctx, neu_edge_t source) { return enter(ctx)->lost[source]; }

static bool fault_latched(void *ctx, uint64_t *ticks)
{
    fake_t *f = enter(ctx);
    if (f->latch) {
        *ticks = f->latch_ticks;
    }
    return f->latch;
}

static void fault_clear(void *ctx)
{
    fake_t *f = enter(ctx);
    rule(f, !f->pin[NEU_PIN_IF_EN] && !f->pin[NEU_PIN_START], "latch cleared before the pins are safe");
    f->latch = false;
}

neu_hal_t fake_hal(fake_t *f)
{
    return (neu_hal_t){f, now_ticks, delay_us, pin_write, pin_read, spi_transfer, capture_arm, capture_disarm,
                       capture_pop, capture_wait, capture_lost, fault_latched, fault_clear};
}
