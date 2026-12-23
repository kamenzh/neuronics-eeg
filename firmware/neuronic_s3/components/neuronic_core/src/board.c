/* SPI with its pauses, identity and registers of the two boards. */
#include "internal.h"

#include <string.h>

bool neu_fail(neu_core_t *c, neu_fault_t code, uint32_t detail, uint64_t ticks)
{
    if (c->fault.code == NEU_FAULT_NONE) {
        c->fault = (neu_pending_fault_t){code, detail, ticks, code == NEU_FAULT_RUN_OK_LOW};
    }
    return false;
}

static bool latched(neu_core_t *c)
{
    uint64_t ticks = 0;
    if (!c->hal->fault_latched(c->hal->ctx, &ticks)) {
        return false;
    }
    neu_fail(c, NEU_FAULT_RUN_OK_FELL, 0, ticks);
    return true;
}

bool neu_run_ok(neu_core_t *c)
{
    if (c->fault.code != NEU_FAULT_NONE || latched(c)) {
        return false;
    }
    if (c->hal->pin_read(c->hal->ctx, NEU_PIN_RUN_OK)) {
        return true;
    }
    /* Low, but no interrupt yet. Give it a moment, because it knows when the fault began. */
    const uint64_t seen = now(c);
    pause_us(c, NEU_LATCH_GRACE_US);
    if (latched(c)) {
        return false;
    }
    neu_edge_event_t event;
    for (unsigned i = 0; i < 64u && c->hal->capture_pop(c->hal->ctx, &event); ++i) {
        if (event.source == NEU_EDGE_RUN_OK_FALL) {
            return neu_fail(c, NEU_FAULT_RUN_OK_FELL, 0, event.ticks);
        }
    }
    return neu_fail(c, NEU_FAULT_RUN_OK_LOW, 0, seen);
}

/* SPEC P4: IF_EN goes low before the other pins. START is a stop of conversions, not a change of
 * the interface, so it goes first (SPEC F1). Pins one by one, never in one write (SPEC P3). */
void neu_pins_off(neu_core_t *c)
{
    pin(c, NEU_PIN_START, false);
    pin(c, NEU_PIN_IF_EN, false);
    pin(c, NEU_PIN_RESET_N, false);
    pin(c, NEU_PIN_PWDN_N, false);
    pin(c, NEU_PIN_CS1_N, true);
    pin(c, NEU_PIN_CS2_N, true);
}

/* One transfer with CS and all pauses of BENCH E6. */
static bool transfer(neu_core_t *c, unsigned index, const uint8_t *tx, uint8_t *rx, size_t length,
                     neu_sample_point_t point)
{
    const neu_pin_t cs = index == 0u ? NEU_PIN_CS1_N : NEU_PIN_CS2_N;
    if (!neu_run_ok(c)) {
        return false;
    }
    pin(c, cs, false);
    pause_us(c, NEU_CS_SETUP_US);
    /* Again right before the clock, so that the gap in which RUN_OK could fall unseen is as short
     * as software can make it. The HAL refuses the transfer if its interrupt came in between. */
    neu_hal_err_t error = NEU_HAL_OK;
    if (neu_run_ok(c)) {
        error = c->hal->spi_transfer(c->hal->ctx, tx, rx, length, point);
    }
    pause_us(c, NEU_CS_HOLD_US);
    pin(c, cs, true);
    pause_us(c, NEU_CS_HIGH_US);
    if (error != NEU_HAL_OK && neu_run_ok(c)) {
        neu_fail(c, NEU_FAULT_SPI_ERROR, (uint32_t)error, now(c));
    }
    /* If RUN_OK fell during the transfer, the bytes are worth nothing. */
    return neu_run_ok(c);
}

bool neu_send(neu_core_t *c, unsigned index, uint8_t opcode)
{
    uint8_t rx;
    return transfer(c, index, &opcode, &rx, 1, NEU_SAMPLE_NORMAL);
}

/* At 1 MHz a byte takes 8 us. The chip needs 4 tCLK = 1.95 us per byte (DS 9.5.3.1), so no extra
 * pause between bytes. */
bool neu_read_registers(neu_core_t *c, unsigned index, uint8_t start, uint8_t *out, uint8_t n,
                        neu_sample_point_t point)
{
    uint8_t tx[2 + NEU_REG_COUNT] = {(uint8_t)(ADS_RREG | start), (uint8_t)(n - 1u)};
    uint8_t rx[2 + NEU_REG_COUNT] = {0};
    if (n == 0u || start + n > NEU_REG_COUNT) {
        return neu_fail(c, NEU_FAULT_INTERNAL, start, now(c));
    }
    if (!transfer(c, index, tx, rx, 2u + n, point)) {
        return false;
    }
    memcpy(out, rx + 2, n);
    return true;
}

bool neu_write_registers(neu_core_t *c, unsigned index, uint8_t start, const uint8_t *values, uint8_t n)
{
    uint8_t tx[2 + NEU_REG_COUNT] = {(uint8_t)(ADS_WREG | start), (uint8_t)(n - 1u)};
    uint8_t rx[2 + NEU_REG_COUNT];
    if (n == 0u || start + n > NEU_REG_COUNT) {
        return neu_fail(c, NEU_FAULT_INTERNAL, start, now(c));
    }
    for (uint8_t i = 0; i < n; ++i) {
        if (!neu_register_allowed((uint8_t)(index + 1u), (uint8_t)(start + i), values[i], c->bias)) {
            return neu_fail(c, NEU_FAULT_WRITE_REFUSED,
                            (uint32_t)(index + 1u) << 16 | (uint32_t)(start + i) << 8 | values[i], now(c));
        }
    }
    memcpy(tx + 2, values, n);
    return transfer(c, index, tx, rx, 2u + n, NEU_SAMPLE_NORMAL);
}

bool neu_read_frame(neu_core_t *c, unsigned index, uint8_t out[NEU_FRAME_BYTES])
{
    static const uint8_t zeros[NEU_FRAME_BYTES] = {0}; /* DIN stays low, DS 9.4.4.2 */
    return transfer(c, index, zeros, out, NEU_FRAME_BYTES, NEU_SAMPLE_NORMAL);
}

/* RC3.1 has no pull-down on SPI_MISO, only the 5 Mohm inside U4. Without an expansion nobody drives
 * the line while CS2 is low, and it keeps its last level for a time that nobody has measured. So
 * the base pulls it low first: the last bit of LOFF is 0, and that level stays when CS1 goes high. */
static bool pull_miso_low(neu_core_t *c)
{
    uint8_t loff = 0;
    return neu_read_registers(c, 0, NEU_REG_LOFF, &loff, 1, NEU_SAMPLE_NORMAL) &&
           (loff == 0u || neu_fail(c, NEU_FAULT_READBACK, 1u << 16 | (uint32_t)NEU_REG_LOFF << 8 | loff, now(c)));
}

bool neu_identify(neu_core_t *c)
{
    uint8_t found = 0;
    for (unsigned b = 0; b < SLOTS; ++b) {
        const uint32_t slot = b + 1u;
        uint8_t id[2] = {0};
        uint8_t gpio[2] = {0};
        if (!neu_send(c, b, ADS_SDATAC)) {
            return false;
        }
        for (unsigned i = 0; i < 2u; ++i) {
            if ((b == 1u && !pull_miso_low(c)) ||
                !neu_read_registers(c, b, NEU_REG_ID, &id[i], 1, NEU_SAMPLE_NORMAL) ||
                (b == 1u && !pull_miso_low(c)) ||
                !neu_read_registers(c, b, NEU_REG_GPIO, &gpio[i], 1, NEU_SAMPLE_NORMAL)) {
                return false;
            }
        }
        if (b == 1u && (id[0] & 0x1Fu) != 0x1Du) {
            /* No expansion: all bytes 0, and R112 holds DRDY2 low. If DRDY2 is high, a board is
             * there and does not answer. If the user or the recording before said "one board",
             * the bytes do not matter: whatever a line without a driver gives, it is no ADC. */
            const bool silent = (id[0] | id[1] | gpio[0] | gpio[1]) == 0u && !c->hal->pin_read(c->hal->ctx, NEU_PIN_DRDY2_N);
            if (silent || c->boards_wanted == 1u) {
                continue;
            }
        }
        const uint8_t all_but_marker = 0xEF; /* the marker line may move at any time */
        if (id[0] != id[1] || ((gpio[0] ^ gpio[1]) & all_but_marker) != 0u) {
            return neu_fail(c, NEU_FAULT_ID_UNSTABLE, slot, now(c));
        }
        if (b == 0u && (id[0] == 0x00u || id[0] == 0xFFu)) {
            return neu_fail(c, NEU_FAULT_NO_ANSWER, id[0], now(c));
        }
        if ((id[0] & 0x1Fu) != 0x1Du) {
            return neu_fail(c, NEU_FAULT_WRONG_ID, slot << 8 | id[0], now(c));
        }
        if (neu_gpio_slot(gpio[0]) != slot) {
            return neu_fail(c, NEU_FAULT_WRONG_SLOT, slot << 8 | gpio[0], now(c));
        }
        if (!neu_gpio_all_inputs(gpio[0])) {
            return neu_fail(c, NEU_FAULT_GPIO_NOT_INPUT, slot << 8 | gpio[0], now(c));
        }
        if (!neu_gpio_power_good(gpio[0])) {
            return neu_fail(c, NEU_FAULT_BOARD_POWER_START, slot, now(c));
        }
        c->board[b].id = id[0];
        c->board[b].gpio = gpio[0];
        found |= (uint8_t)(1u << b);
    }
    c->boards = found;
    if (c->boards_wanted != 0u && c->boards_wanted != found) {
        return neu_fail(c, NEU_FAULT_BOARD_COUNT, found, now(c));
    }
    c->boards_wanted = found; /* a new start after a fault must find the same */
    if (found == 1u) {
        c->hal->capture_disarm(c->hal->ctx, 1u << NEU_EDGE_DRDY2_FALL); /* nobody drives this line */
    }
    return true;
}

static bool verify_board(neu_core_t *c, unsigned index, const uint8_t image[NEU_REG_COUNT])
{
    neu_board_t *board = &c->board[index];
    if (!neu_read_registers(c, index, 0, board->registers, NEU_REG_COUNT, NEU_SAMPLE_NORMAL)) {
        return false;
    }
    for (uint8_t a = 0; a < NEU_REG_COUNT; ++a) {
        const uint8_t read = board->registers[a];
        const uint8_t expected = a == NEU_REG_ID ? board->id : image[a];
        const uint8_t mask = a == NEU_REG_ID ? 0xFF : neu_register_mask(a);
        if (((read ^ expected) & mask) != 0u) {
            if (a == NEU_REG_GPIO && ((read ^ expected) & mask) == 0x20u) {
                return neu_fail(c, NEU_FAULT_BOARD_POWER_START, index + 1u, now(c));
            }
            return neu_fail(c, NEU_FAULT_READBACK,
                            (uint32_t)(index + 1u) << 16 | (uint32_t)a << 8 | read, now(c));
        }
    }
    return true;
}

bool neu_verify(neu_core_t *c, neu_input_t input)
{
    for (unsigned b = 0; b < SLOTS; ++b) {
        uint8_t image[NEU_REG_COUNT];
        neu_register_image((uint8_t)(b + 1u), input, c->bias, image);
        if (fitted(c, b) && !verify_board(c, b, image)) {
            return false;
        }
    }
    return true;
}

bool neu_configure(neu_core_t *c, neu_input_t input)
{
    for (unsigned b = 0; b < SLOTS; ++b) {
        uint8_t image[NEU_REG_COUNT];
        neu_register_image((uint8_t)(b + 1u), input, c->bias, image);
        /* Left out: CH7SET, CH8SET, LOFF_STAT and GPIO. They are never written. */
        if (fitted(c, b) &&
            (!neu_write_registers(c, b, NEU_REG_CONFIG1, &image[NEU_REG_CONFIG1], 10) ||
             !neu_write_registers(c, b, NEU_REG_BIAS_SENSP, &image[NEU_REG_BIAS_SENSP], 5) ||
             !neu_write_registers(c, b, NEU_REG_MISC1, &image[NEU_REG_MISC1], 3))) {
            return false;
        }
    }
    return neu_verify(c, input);
}
