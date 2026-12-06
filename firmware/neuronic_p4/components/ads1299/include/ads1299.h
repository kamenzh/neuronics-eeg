#ifndef ADS1299_H
#define ADS1299_H

#include "neuronic_core.h"

#include "driver/gpio.h"
#include "esp_err.h"

esp_err_t ads1299_init(uint32_t sclk_hz);
esp_err_t ads1299_set_sclk(uint32_t sclk_hz);
esp_err_t ads1299_set_boot_state(void);
esp_err_t ads1299_wake(uint32_t vcap1_wait_ms, uint8_t *id);
esp_err_t ads1299_sleep(void);
esp_err_t ads1299_write_registers(uint8_t start, const uint8_t *values, uint8_t count);
esp_err_t ads1299_read_registers(uint8_t start, uint8_t *values, uint8_t count);
esp_err_t ads1299_send_command(uint8_t command);
esp_err_t ads1299_read_frame(uint8_t raw[NEURONIC_FRAME_RAW_SIZE]);
esp_err_t ads1299_enable_drdy_isr(gpio_isr_t handler, void *argument);
esp_err_t ads1299_disable_drdy_isr(void);

#endif
