#include "neuronic_core.h"

#include <string.h>

const uint8_t neuronic_register_readback_masks[24] = {
    0x00, /* ID is checked with its device/channel-specific mask. */
    0x67, /* CONFIG1: DAISY_EN, CLK_EN and DR[2:0]. */
    0x17, /* CONFIG2: INT_CAL, CAL_AMP and CAL_FREQ[1:0]. */
    0x9E, /* CONFIG3: writable fields; reserved and read-only BIAS_STAT ignored. */
    0xEF, /* LOFF: reserved bit 4 ignored. */
    0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF,
    0xFF, /* BIAS_SENSP */
    0xFF, /* BIAS_SENSN */
    0xFF, /* LOFF_SENSP */
    0xFF, /* LOFF_SENSN */
    0xFF, /* LOFF_FLIP */
    0x00, /* LOFF_STATP is read-only. */
    0x00, /* LOFF_STATN is read-only. */
    0x0F, /* GPIOC is writable; GPIOD reads pin state. */
    0x20, /* MISC1.SRB1. */
    0x00, /* MISC2 is reserved. */
    0x0A  /* CONFIG4: SINGLE_SHOT and PD_LOFF_COMP. */
};

bool neuronic_mode_config(neuronic_mode_t mode, uint8_t registers[24])
{
    static const uint8_t channel_values[][8] = {
        {0x55, 0x55, 0x55, 0x55, 0x55, 0x55, 0x55, 0x55},
        {0x51, 0x51, 0x51, 0x51, 0x51, 0x51, 0x51, 0x51},
        {0x50, 0x50, 0x50, 0x50, 0x50, 0x50, 0x50, 0x50},
        {0x03, 0x03, 0x03, 0x03, 0x03, 0x03, 0x03, 0x03}
    };
    if (registers == NULL || (unsigned)mode >= 4u) {
        return false;
    }

    memset(registers, 0, 24u);
    registers[0x01] = 0x96;
    registers[0x02] = mode == NEURONIC_MODE_TEST ? 0xD0 : 0xC0;
    registers[0x03] = 0xE8;
    registers[0x04] = 0x00;
    for (size_t i = 0; i < 8; ++i) {
        registers[0x05 + i] = channel_values[mode][i];
    }
    registers[0x14] = 0x0F;
    return true;
}

uint8_t neuronic_channel_count(neuronic_variant_t variant)
{
    return variant == NEURONIC_VARIANT_A05 ? 8u : variant == NEURONIC_VARIANT_A07 ? 6u : 0u;
}

/* CONFIG1 = 1 DAISY_EN=0 CLK_EN=0 1 0 DR[2:0]; DR 110/101/100 = 250/500/1000 SPS with
 * fCLK 2.048 MHz [DS-verified SBAS499C §9.6.1.2 p.46]. CLK_EN stays 0: the base never drives
 * the shared CLK line, and no rate needs it. */
uint8_t neuronic_config1_for_rate(uint16_t rate_sps)
{
    switch (rate_sps) {
    case 250u:
        return 0x96u;
    case 500u:
        return 0x95u;
    case 1000u:
        return 0x94u;
    default:
        return 0u;
    }
}

bool neuronic_register_image(neuronic_variant_t variant,
                             neuronic_mode_t mode,
                             uint16_t rate_sps,
                             uint8_t registers[24])
{
    const uint8_t config1 = neuronic_config1_for_rate(rate_sps);
    const uint8_t channels = neuronic_channel_count(variant);
    if (registers == NULL || channels == 0u || config1 == 0u ||
        !neuronic_mode_config(mode, registers)) {
        return false;
    }
    registers[0x01] = config1;
    /* ADS1299-6: CH7SET/CH8SET do not exist and read 00h [DS-verified SBAS499C Table 11
     * note 2 p.44]; they are never written. */
    for (uint8_t channel = channels; channel < 8u; ++channel) {
        registers[0x05 + channel] = 0x00u;
    }
    return true;
}

uint8_t neuronic_readback_mask(neuronic_variant_t variant, uint8_t address)
{
    if (address >= NEURONIC_REGISTER_COUNT) {
        return 0u;
    }
    if (variant == NEURONIC_VARIANT_A07) {
        if (address == 0x0Bu || address == 0x0Cu) {
            return 0x00u; /* CH7SET/CH8SET absent on the ADS1299-6 */
        }
        if (address >= 0x0Du && address <= 0x11u) {
            return 0x3Fu; /* bits for channels 7 and 8 absent on the ADS1299-6 */
        }
    }
    return neuronic_register_readback_masks[address];
}

static bool channel_setting_allowed(uint8_t value)
{
    const uint8_t gain = (uint8_t)((value >> 4) & 0x07u);
    const uint8_t srb2 = (uint8_t)((value >> 3) & 0x01u);
    const uint8_t mux = (uint8_t)(value & 0x07u);
    /* MUX 010 = BIAS_MEAS, 110 = BIAS_DRP, 111 = BIAS_DRN; gain 111 is reserved; SRB2 is
     * not connected on A0.5/A0.7 [DS-verified SBAS499C §9.6.1.6 p.50; repo-verified
     * docs/A0_7_STACK_ARCHITECTURE.md:1436]. */
    return gain != 0x07u && srb2 == 0u && mux != 0x02u && mux != 0x06u && mux != 0x07u;
}

bool neuronic_register_write_allowed(neuronic_variant_t variant, uint8_t address, uint8_t value)
{
    if (variant != NEURONIC_VARIANT_A05 && variant != NEURONIC_VARIANT_A07) {
        return false;
    }
    switch (address) {
    case 0x01: /* CONFIG1: only the three supported rates, daisy and CLK output off. */
        return value == 0x96u || value == 0x95u || value == 0x94u;
    case 0x02: /* CONFIG2: reserved bits 110x0xxx; CAL_FREQ 10 is "do not use"
                * [DS-verified SBAS499C Table 14 p.47]. */
        return (value & 0xE8u) == 0xC0u && (value & 0x03u) != 0x02u;
    case 0x03: /* CONFIG3: internal reference on, bias buffer and bias sense off. */
        return value == 0xE8u;
    case 0x05:
    case 0x06:
    case 0x07:
    case 0x08:
    case 0x09:
    case 0x0A:
        return channel_setting_allowed(value);
    case 0x0B:
    case 0x0C:
        return variant == NEURONIC_VARIANT_A05 && channel_setting_allowed(value);
    case 0x04: /* LOFF */
    case 0x0D: /* BIAS_SENSP */
    case 0x0E: /* BIAS_SENSN */
    case 0x0F: /* LOFF_SENSP */
    case 0x10: /* LOFF_SENSN */
    case 0x11: /* LOFF_FLIP */
    case 0x15: /* MISC1: SRB1 not connected */
    case 0x16: /* MISC2: reserved */
    case 0x17: /* CONFIG4: continuous conversion, lead-off comparators off */
        return value == 0x00u;
    case 0x14: /* GPIO. A0.7: never written. An ADS GPIO2 output latches the whole stack
                * clock off until a power cycle (REV-10), so the reset value 0x0F (all
                * inputs) is only read back. A0.5 (milestone 1): 0x0F only. */
        return variant == NEURONIC_VARIANT_A05 && value == 0x0Fu;
    default: /* ID, LOFF_STATP, LOFF_STATN are read-only. */
        return false;
    }
}
