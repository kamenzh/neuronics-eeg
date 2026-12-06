#include "ads1299.h"

#include "driver/spi_master.h"
#include "esp_check.h"
#include "esp_rom_sys.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

#include <string.h>

#define ADS_SPI_HOST SPI2_HOST
/* tSDECODE and tSCCS are 4 tCLK: 2.003 us with the internal clock 2.5 % slow. */
#define ADS_TCLK_DECODE_US 3u
#define ADS_CS_SETUP_US 2u
#define ADS_CS_HIGH_US 2u /* tCSH is 2 tCLK */

static spi_device_handle_t s_spi;
static bool s_isr_service_installed;

static esp_err_t set_gpio(gpio_num_t pin, int level)
{
    return gpio_set_level(pin, level);
}

static esp_err_t transfer_byte(uint8_t tx, uint8_t *rx)
{
    spi_transaction_t transaction = {
        .length = 8,
        .tx_buffer = &tx,
        .rx_buffer = rx
    };
    return spi_device_polling_transmit(s_spi, &transaction);
}

static esp_err_t begin_transaction(void)
{
    esp_err_t error = set_gpio(CONFIG_NEURONIC_GPIO_CS_N, 0);
    if (error == ESP_OK) {
        esp_rom_delay_us(ADS_CS_SETUP_US);
    }
    return error;
}

static esp_err_t end_transaction(esp_err_t error)
{
    esp_rom_delay_us(ADS_TCLK_DECODE_US);
    const esp_err_t cs_error = set_gpio(CONFIG_NEURONIC_GPIO_CS_N, 1);
    esp_rom_delay_us(ADS_CS_HIGH_US);
    return error == ESP_OK ? cs_error : error;
}

esp_err_t ads1299_init(uint32_t sclk_hz)
{
    if (sclk_hz == 0u || sclk_hz > 4000000u) {
        return ESP_ERR_INVALID_ARG;
    }

    gpio_config_t outputs = {
        .pin_bit_mask = (1ULL << CONFIG_NEURONIC_GPIO_SCLK) |
                        (1ULL << CONFIG_NEURONIC_GPIO_MOSI) |
                        (1ULL << CONFIG_NEURONIC_GPIO_CS_N) |
                        (1ULL << CONFIG_NEURONIC_GPIO_RESET_N) |
                        (1ULL << CONFIG_NEURONIC_GPIO_START) |
                        (1ULL << CONFIG_NEURONIC_GPIO_PWDN_N) |
                        (1ULL << CONFIG_NEURONIC_GPIO_IF_EN),
        .mode = GPIO_MODE_OUTPUT,
        .pull_up_en = GPIO_PULLUP_DISABLE,
        .pull_down_en = GPIO_PULLDOWN_DISABLE,
        .intr_type = GPIO_INTR_DISABLE
    };
    ESP_RETURN_ON_ERROR(gpio_config(&outputs), "ads1299", "output setup failed");
    const gpio_num_t low_outputs[] = {
        CONFIG_NEURONIC_GPIO_SCLK,
        CONFIG_NEURONIC_GPIO_MOSI,
        CONFIG_NEURONIC_GPIO_CS_N,
        CONFIG_NEURONIC_GPIO_RESET_N,
        CONFIG_NEURONIC_GPIO_START,
        CONFIG_NEURONIC_GPIO_PWDN_N,
        CONFIG_NEURONIC_GPIO_IF_EN
    };
    for (size_t i = 0; i < sizeof(low_outputs) / sizeof(low_outputs[0]); ++i) {
        ESP_RETURN_ON_ERROR(gpio_set_level(low_outputs[i], 0), "ads1299", "safe output setup failed");
    }

    gpio_config_t inputs = {
        .pin_bit_mask = (1ULL << CONFIG_NEURONIC_GPIO_MISO) |
                        (1ULL << CONFIG_NEURONIC_GPIO_DRDY_N),
        .mode = GPIO_MODE_INPUT,
        .pull_up_en = GPIO_PULLUP_DISABLE,
        .pull_down_en = GPIO_PULLDOWN_ENABLE,
        .intr_type = GPIO_INTR_DISABLE
    };
    ESP_RETURN_ON_ERROR(gpio_config(&inputs), "ads1299", "input setup failed");

    spi_bus_config_t bus = {
        .mosi_io_num = CONFIG_NEURONIC_GPIO_MOSI,
        .miso_io_num = CONFIG_NEURONIC_GPIO_MISO,
        .sclk_io_num = CONFIG_NEURONIC_GPIO_SCLK,
        .quadwp_io_num = -1,
        .quadhd_io_num = -1,
        .data4_io_num = -1,
        .data5_io_num = -1,
        .data6_io_num = -1,
        .data7_io_num = -1,
        .max_transfer_sz = NEURONIC_FRAME_RAW_SIZE
    };
    /* A 27-byte frame fits the 64-byte SPI FIFO. CPU mode avoids per-transfer DMA
     * bounce buffers and accepts the flash-resident zero TX buffer. */
    esp_err_t error = spi_bus_initialize(ADS_SPI_HOST, &bus, SPI_DMA_DISABLED);
    if (error != ESP_OK && error != ESP_ERR_INVALID_STATE) {
        return error;
    }
    s_isr_service_installed = false;
    return ads1299_set_sclk(sclk_hz);
}

esp_err_t ads1299_set_sclk(uint32_t sclk_hz)
{
    if (sclk_hz == 0u || sclk_hz > 4000000u) {
        return ESP_ERR_INVALID_ARG;
    }
    if (s_spi != NULL) {
        ESP_RETURN_ON_ERROR(spi_bus_remove_device(s_spi), "ads1299", "remove SPI device failed");
        s_spi = NULL;
    }
    spi_device_interface_config_t device = {
        .clock_speed_hz = (int)sclk_hz,
        .mode = 1,
        .spics_io_num = -1,
        .queue_size = 1
    };
    ESP_RETURN_ON_ERROR(spi_bus_add_device(ADS_SPI_HOST, &device, &s_spi),
                        "ads1299",
                        "add SPI device failed");
    return ESP_OK;
}

esp_err_t ads1299_set_boot_state(void)
{
    ESP_RETURN_ON_ERROR(gpio_set_level(CONFIG_NEURONIC_GPIO_IF_EN, 0),
                        "ads1299",
                        "disable interface buffers failed");
    const gpio_num_t low_outputs[] = {
        CONFIG_NEURONIC_GPIO_SCLK,
        CONFIG_NEURONIC_GPIO_MOSI,
        CONFIG_NEURONIC_GPIO_CS_N,
        CONFIG_NEURONIC_GPIO_RESET_N,
        CONFIG_NEURONIC_GPIO_START,
        CONFIG_NEURONIC_GPIO_PWDN_N
    };
    ESP_RETURN_ON_ERROR(ads1299_disable_drdy_isr(), "ads1299", "disable DRDY failed");
    for (size_t i = 0; i < sizeof(low_outputs) / sizeof(low_outputs[0]); ++i) {
        ESP_RETURN_ON_ERROR(gpio_set_level(low_outputs[i], 0), "ads1299", "boot-state GPIO failed");
    }
    return gpio_intr_disable(CONFIG_NEURONIC_GPIO_DRDY_N);
}

esp_err_t ads1299_wake(uint32_t vcap1_wait_ms, uint8_t *id)
{
    if (id == NULL || vcap1_wait_ms < 3000u) {
        return ESP_ERR_INVALID_ARG;
    }
    ESP_RETURN_ON_ERROR(ads1299_set_boot_state(), "ads1299", "safe-state setup failed");
    ESP_RETURN_ON_ERROR(set_gpio(CONFIG_NEURONIC_GPIO_CS_N, 1), "ads1299", "CS inactive failed");
    ESP_RETURN_ON_ERROR(set_gpio(CONFIG_NEURONIC_GPIO_IF_EN, 1), "ads1299", "buffer enable failed");
    ESP_RETURN_ON_ERROR(set_gpio(CONFIG_NEURONIC_GPIO_PWDN_N, 1), "ads1299", "PWDN release failed");
    ESP_RETURN_ON_ERROR(set_gpio(CONFIG_NEURONIC_GPIO_RESET_N, 1), "ads1299", "RESET release failed");
    vTaskDelay(pdMS_TO_TICKS(vcap1_wait_ms));
    ESP_RETURN_ON_ERROR(set_gpio(CONFIG_NEURONIC_GPIO_RESET_N, 0), "ads1299", "RESET pulse failed");
    esp_rom_delay_us(10);
    ESP_RETURN_ON_ERROR(set_gpio(CONFIG_NEURONIC_GPIO_RESET_N, 1), "ads1299", "RESET release failed");
    esp_rom_delay_us(50);
    ESP_RETURN_ON_ERROR(ads1299_send_command(0x11), "ads1299", "SDATAC failed");
    ESP_RETURN_ON_ERROR(ads1299_read_registers(0x00, id, 1), "ads1299", "ID read failed");
    return ESP_OK;
}

esp_err_t ads1299_sleep(void)
{
    return ads1299_set_boot_state();
}

esp_err_t ads1299_send_command(uint8_t command)
{
    ESP_RETURN_ON_ERROR(begin_transaction(), "ads1299", "CS assert failed");
    const esp_err_t error = transfer_byte(command, NULL);
    return end_transaction(error);
}

esp_err_t ads1299_write_registers(uint8_t start, const uint8_t *values, uint8_t count)
{
    if (values == NULL || count == 0u || start > 0x17u ||
        (uint16_t)start + count > 0x18u) {
        return ESP_ERR_INVALID_ARG;
    }
    ESP_RETURN_ON_ERROR(begin_transaction(), "ads1299", "CS assert failed");
    esp_err_t error = transfer_byte((uint8_t)(0x40u | start), NULL);
    if (error == ESP_OK) {
        esp_rom_delay_us(ADS_TCLK_DECODE_US);
        error = transfer_byte((uint8_t)(count - 1u), NULL);
    }
    if (error == ESP_OK) {
        esp_rom_delay_us(ADS_TCLK_DECODE_US);
        for (uint8_t i = 0; i < count && error == ESP_OK; ++i) {
            error = transfer_byte(values[i], NULL);
            if (i + 1u < count) {
                esp_rom_delay_us(ADS_TCLK_DECODE_US);
            }
        }
    }
    return end_transaction(error);
}

esp_err_t ads1299_read_registers(uint8_t start, uint8_t *values, uint8_t count)
{
    if (values == NULL || count == 0u || start > 0x17u ||
        (uint16_t)start + count > 0x18u) {
        return ESP_ERR_INVALID_ARG;
    }
    ESP_RETURN_ON_ERROR(begin_transaction(), "ads1299", "CS assert failed");
    esp_err_t error = transfer_byte((uint8_t)(0x20u | start), NULL);
    if (error == ESP_OK) {
        esp_rom_delay_us(ADS_TCLK_DECODE_US);
        error = transfer_byte((uint8_t)(count - 1u), NULL);
    }
    if (error == ESP_OK) {
        esp_rom_delay_us(ADS_TCLK_DECODE_US);
        for (uint8_t i = 0; i < count && error == ESP_OK; ++i) {
            error = transfer_byte(0x00u, &values[i]);
        }
    }
    return end_transaction(error);
}

esp_err_t ads1299_read_frame(uint8_t raw[NEURONIC_FRAME_RAW_SIZE])
{
    if (raw == NULL) {
        return ESP_ERR_INVALID_ARG;
    }
    ESP_RETURN_ON_ERROR(begin_transaction(), "ads1299", "CS assert failed");
    /* Hold DIN low while clocking out data in RDATAC mode. */
    static const uint8_t zeros[NEURONIC_FRAME_RAW_SIZE] = {0};
    spi_transaction_t transaction = {
        .length = NEURONIC_FRAME_RAW_SIZE * 8u,
        .tx_buffer = zeros,
        .rx_buffer = raw
    };
    const esp_err_t error = spi_device_polling_transmit(s_spi, &transaction);
    return end_transaction(error);
}

esp_err_t ads1299_enable_drdy_isr(gpio_isr_t handler, void *argument)
{
    if (handler == NULL) {
        return ESP_ERR_INVALID_ARG;
    }
    if (!s_isr_service_installed) {
        esp_err_t error = gpio_install_isr_service(ESP_INTR_FLAG_IRAM);
        if (error != ESP_OK && error != ESP_ERR_INVALID_STATE) {
            return error;
        }
        s_isr_service_installed = true;
    }
    ESP_RETURN_ON_ERROR(gpio_set_intr_type(CONFIG_NEURONIC_GPIO_DRDY_N, GPIO_INTR_NEGEDGE),
                        "ads1299",
                        "set DRDY edge failed");
    ESP_RETURN_ON_ERROR(gpio_isr_handler_add(CONFIG_NEURONIC_GPIO_DRDY_N, handler, argument),
                        "ads1299",
                        "add DRDY handler failed");
    return gpio_intr_enable(CONFIG_NEURONIC_GPIO_DRDY_N);
}

esp_err_t ads1299_disable_drdy_isr(void)
{
    esp_err_t error = gpio_intr_disable(CONFIG_NEURONIC_GPIO_DRDY_N);
    if (error != ESP_OK && error != ESP_ERR_INVALID_STATE) {
        return error;
    }
    error = gpio_isr_handler_remove(CONFIG_NEURONIC_GPIO_DRDY_N);
    if (error != ESP_OK && error != ESP_ERR_INVALID_STATE) {
        return error;
    }
    return ESP_OK;
}
