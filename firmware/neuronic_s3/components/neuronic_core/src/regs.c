#include "neu_regs.h"

#include <string.h>

/* Gain bits, DS 9.6.1.6. 0xFF = not a gain of this chip. */
static uint8_t gain_code(uint8_t gain)
{
    switch (gain) {
    case 1: return 0;
    case 2: return 1;
    case 4: return 2;
    case 6: return 3;
    case 8: return 4;
    case 12: return 5;
    case 24: return 6;
    default: return 0xFF;
    }
}

bool neu_input_valid(neu_input_t input)
{
    if ((unsigned)input.mode >= NEU_MODE_COUNT || gain_code(input.gain) == 0xFFu) {
        return false;
    }
    /* Supplies at a higher gain saturate (DS 9.3.1.1.4). Temperature is defined in uV at gain 1. */
    return (input.mode != NEU_MODE_SUPPLY && input.mode != NEU_MODE_TEMP) || input.gain == 1u;
}

bool neu_bias_pairs_valid(uint8_t pairs)
{
    return pairs <= 3u || pairs == 6u;
}

static uint8_t sense_mask(uint8_t bias)
{
    return neu_bias_pairs_valid(bias) ? (uint8_t)((1u << bias) - 1u) : 0u;
}

static bool channel_allowed(uint8_t value)
{
    const uint8_t gain = (value >> 4) & 7u;
    const uint8_t mux = value & 7u;
    if ((value & 0x08u) != 0u || gain == 7u) {
        return false; /* SRB2 is not used, gain 111 does not exist */
    }
    if ((value & 0x80u) != 0u) {
        return mux == 1u; /* powered down only with shorted input, as TI recommends */
    }
    /* Never 010, 110, 111: they connect the BIAS circuit. */
    return mux == 0u || mux == 1u || mux == 5u || value == 0x03u || value == 0x04u;
}

bool neu_register_allowed(uint8_t slot, uint8_t address, uint8_t value, uint8_t bias)
{
    if (slot != 1u && slot != 2u) {
        return false;
    }
    const bool bias_here = slot == 1u && neu_bias_pairs_valid(bias);
    switch (address) {
    case NEU_REG_CONFIG1:
        return value == 0x96u; /* 250 samples per second, clock output off */
    case NEU_REG_CONFIG2:
        return value == 0xC0u || value == 0xD0u; /* internal test signal off or on */
    case NEU_REG_CONFIG3:
        return value == 0xE8u || (value == 0xECu && bias_here);
    case NEU_REG_BIAS_SENSP:
    case NEU_REG_BIAS_SENSN:
        return value == 0u || (bias_here && value == sense_mask(bias));
    case NEU_REG_LOFF:
    case NEU_REG_LOFF_SENSP:
    case NEU_REG_LOFF_SENSN:
    case NEU_REG_LOFF_FLIP:
    case NEU_REG_MISC1:
    case NEU_REG_MISC2:
    case NEU_REG_CONFIG4:
        return value == 0u;
    default:
        /* CH1SET to CH6SET. Never ID, CH7SET, CH8SET, LOFF_STAT or GPIO. */
        return address >= NEU_REG_CH1SET && address < NEU_REG_CH7SET && channel_allowed(value);
    }
}

void neu_register_image(uint8_t slot, neu_input_t input, uint8_t bias, uint8_t image[NEU_REG_COUNT])
{
    static const uint8_t mux[NEU_MODE_COUNT] = {0, 1, 5, 3, 4};
    memset(image, 0, NEU_REG_COUNT);
    const bool valid = neu_input_valid(input);
    /* An invalid input gives shorted inputs, the harmless choice. */
    const uint8_t channel = valid ? (uint8_t)((gain_code(input.gain) << 4) | mux[input.mode]) : 0x01u;
    image[NEU_REG_CONFIG1] = 0x96;
    image[NEU_REG_CONFIG2] = valid && input.mode == NEU_MODE_TEST ? 0xD0 : 0xC0;
    image[NEU_REG_CONFIG3] = 0xE8;
    for (unsigned i = 0; i < 6u; ++i) {
        image[NEU_REG_CH1SET + i] = channel;
    }
    if (slot == 1u && neu_bias_pairs_valid(bias)) {
        image[NEU_REG_CONFIG3] = 0xEC;
        image[NEU_REG_BIAS_SENSP] = sense_mask(bias);
        image[NEU_REG_BIAS_SENSN] = sense_mask(bias);
    }
    image[NEU_REG_GPIO] = slot == 1u ? 0x7F : 0xBF;
}

uint8_t neu_register_mask(uint8_t address)
{
    switch (address) {
    case NEU_REG_ID:
    case NEU_REG_CH7SET:
    case NEU_REG_CH8SET:
    case NEU_REG_LOFF_STATP:
    case NEU_REG_LOFF_STATN:
        return 0x00;
    case NEU_REG_CONFIG3:
        return 0xFE;
    case NEU_REG_GPIO:
        return 0xEF;
    default:
        return address < NEU_REG_COUNT ? 0xFF : 0x00;
    }
}

uint8_t neu_test_pattern(uint32_t round, uint8_t channel)
{
    static const uint8_t patterns[30] = {
        0x00, 0x51, 0x25, 0x60, 0x81, 0x03, 0x04, 0x65, 0x91, 0x30, 0x05, 0xA1, 0x41, 0x55, 0x20,
        0xE1, 0x11, 0x35, 0x50, 0xB1, 0x01, 0x45, 0x10, 0xD1, 0x61, 0x15, 0x40, 0xC1, 0x31, 0x21,
    };
    return patterns[(round % 30u * 7u + channel * 11u) % 30u];
}
