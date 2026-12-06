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
