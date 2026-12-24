/* ADS1299-6 registers: what may be written, what is written, what is compared. */
#pragma once

#include <stdbool.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

#define NEU_REG_COUNT 24u
#define NEU_BIAS_OFF 255u /* otherwise the number of sense pairs: 0, 1, 2, 3 or 6 */

enum { NEU_REG_ID = 0x00, NEU_REG_CONFIG1, NEU_REG_CONFIG2, NEU_REG_CONFIG3, NEU_REG_LOFF,
       NEU_REG_CH1SET, NEU_REG_CH7SET = 0x0B, NEU_REG_CH8SET, NEU_REG_BIAS_SENSP, NEU_REG_BIAS_SENSN,
       NEU_REG_LOFF_SENSP, NEU_REG_LOFF_SENSN, NEU_REG_LOFF_FLIP, NEU_REG_LOFF_STATP,
       NEU_REG_LOFF_STATN, NEU_REG_GPIO, NEU_REG_MISC1, NEU_REG_MISC2, NEU_REG_CONFIG4 };

typedef enum {
    NEU_MODE_NORMAL = 0, NEU_MODE_SHORT, NEU_MODE_TEST, NEU_MODE_SUPPLY, NEU_MODE_TEMP, NEU_MODE_COUNT
} neu_mode_t;

typedef struct {
    neu_mode_t mode;
    uint8_t gain; /* 1, 2, 4, 6, 8, 12, 24. SUPPLY and TEMP: only 1 */
} neu_input_t;

bool neu_input_valid(neu_input_t input);
bool neu_bias_pairs_valid(uint8_t pairs);

/* The guard (SPEC S4). slot is 1 or 2. bias is what the user has released: NEU_BIAS_OFF or a
 * number of pairs. True only for values on the list. Every WREG byte passes here. */
bool neu_register_allowed(uint8_t slot, uint8_t address, uint8_t value, uint8_t bias);

/* The registers for one board. Registers that are never written get the value that must be
 * read: GPIO 0x7F or 0xBF. ID and CH7SET, CH8SET are left 0, see the mask. */
void neu_register_image(uint8_t slot, neu_input_t input, uint8_t bias, uint8_t image[NEU_REG_COUNT]);

/* Bits that must agree with the image. 0: ID (checked by itself), CH7SET and CH8SET (do not
 * exist on the -6), LOFF_STATP and LOFF_STATN (no meaning while lead-off is off).
 * GPIO: all but GPIO1, the marker line. CONFIG3: all but BIAS_STAT. */
uint8_t neu_register_mask(uint8_t address);

/* Safe values for the SPI test, all accepted by the guard. */
uint8_t neu_test_pattern(uint32_t round, uint8_t channel);

/* GPIO bits as in the GPIO register, bits 7 to 4 (SPEC A6b). */
static inline uint8_t neu_gpio_slot(uint8_t gpio) { return (uint8_t)(gpio >> 6); }
static inline bool neu_gpio_power_good(uint8_t gpio) { return (gpio & 0x20u) != 0u; }
static inline bool neu_gpio_marker(uint8_t gpio) { return (gpio & 0x10u) != 0u; }
static inline bool neu_gpio_all_inputs(uint8_t gpio) { return (gpio & 0x0Fu) == 0x0Fu; }

#ifdef __cplusplus
}
#endif
