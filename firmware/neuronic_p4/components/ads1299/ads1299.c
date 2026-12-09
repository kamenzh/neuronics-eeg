#include "ads1299.h"

#include "driver/gpio.h"
#include "driver/spi_master.h"
#include "esp_attr.h"
#include "esp_rom_sys.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/queue.h"
#include "freertos/task.h"

#include <stdatomic.h>
#include <string.h>

#define ADS_SPI_HOST SPI2_HOST
#define ADS_MAX_TRANSFER 64u /* one device frame (27 bytes max) fits the SPI FIFO */
#define DRDY_QUEUE_LENGTH 64u

typedef struct {
    uint32_t seq;
    uint64_t t_us;
} isr_event_t;

typedef struct {
    gpio_num_t gpio[NEURONIC_PIN_COUNT];
    uint8_t level[NEURONIC_PIN_COUNT]; /* last level driven, or the pull of an input */
    spi_device_handle_t device;
    bool bus_active;
    uint32_t sclk_hz;
    QueueHandle_t queue;
    bool isr_service;
    bool isr_armed;
    ads1299_log_fn_t log;
} ads_hal_t;

static ads_hal_t s_ads;
static _Atomic uint32_t s_isr_seq; /* ISR edge sequence; STATS counts acquisition edges only */

static void IRAM_ATTR drdy_isr(void *argument)
{
    (void)argument;
    const isr_event_t event = {
        .seq = atomic_fetch_add_explicit(&s_isr_seq, 1u, memory_order_relaxed) + 1u,
        .t_us = (uint64_t)esp_timer_get_time()
    };
    BaseType_t woken = pdFALSE;
    /* A full queue loses the event; the core sees the gap in seq and counts it. */
    (void)xQueueSendFromISR(s_ads.queue, &event, &woken);
    if (woken == pdTRUE) {
        portYIELD_FROM_ISR();
    }
}

static bool is_spi_pin(neuronic_pin_t pin)
{
    return pin == NEURONIC_PIN_SCLK || pin == NEURONIC_PIN_MOSI || pin == NEURONIC_PIN_MISO;
}

static void bus_release(void)
{
    if (s_ads.device != NULL) {
        (void)spi_bus_remove_device(s_ads.device);
        s_ads.device = NULL;
    }
    if (s_ads.bus_active) {
        (void)spi_bus_free(ADS_SPI_HOST);
        s_ads.bus_active = false;
    }
}

static int add_device(void)
{
    const spi_device_interface_config_t device = {
        .clock_speed_hz = (int)s_ads.sclk_hz,
        .mode = 1, /* CPOL 0, CPHA 1 [DS-verified SBAS499C §7.7 Figure 1 NOTE p.12] */
        .spics_io_num = -1,
        .queue_size = 1
    };
    return spi_bus_add_device(ADS_SPI_HOST, &device, &s_ads.device) == ESP_OK ? 0 : -1;
}

static int bus_attach(void)
{
    if (s_ads.bus_active) {
        return 0;
    }
    const spi_bus_config_t bus = {
        .mosi_io_num = s_ads.gpio[NEURONIC_PIN_MOSI],
        .miso_io_num = s_ads.gpio[NEURONIC_PIN_MISO],
        .sclk_io_num = s_ads.gpio[NEURONIC_PIN_SCLK],
        .quadwp_io_num = -1,
        .quadhd_io_num = -1,
        .data4_io_num = -1,
        .data5_io_num = -1,
        .data6_io_num = -1,
        .data7_io_num = -1,
        .max_transfer_sz = ADS_MAX_TRANSFER
    };
    /* CPU mode: frames fit the 64-byte FIFO, so no DMA bounce buffers. */
    if (spi_bus_initialize(ADS_SPI_HOST, &bus, SPI_DMA_DISABLED) != ESP_OK) {
        return -1;
    }
    s_ads.bus_active = true;
    /* Keep the MISO pull-down while nothing drives the shared line (interface-a07.json). */
    (void)gpio_pullup_dis(s_ads.gpio[NEURONIC_PIN_MISO]);
    (void)gpio_pulldown_en(s_ads.gpio[NEURONIC_PIN_MISO]);
    if (add_device() != 0) {
        bus_release();
        return -1;
    }
    return 0;
}

static int hal_pin_mode(void *ctx, neuronic_pin_t pin, neuronic_pin_mode_t mode)
{
    (void)ctx;
    if ((unsigned)pin >= NEURONIC_PIN_COUNT) {
        return -1;
    }
    if (is_spi_pin(pin)) {
        /* The core only reconfigures SPI pins to return them to the boot state. */
        bus_release();
    }
    const gpio_num_t gpio = s_ads.gpio[pin];
    gpio_config_t config = {
        .pin_bit_mask = 1ULL << gpio,
        .mode = GPIO_MODE_INPUT,
        .pull_up_en = GPIO_PULLUP_DISABLE,
        .pull_down_en = GPIO_PULLDOWN_DISABLE,
        .intr_type = GPIO_INTR_DISABLE
    };
    switch (mode) {
    case NEURONIC_PIN_INPUT_PULLDOWN:
        config.pull_down_en = GPIO_PULLDOWN_ENABLE;
        break;
    case NEURONIC_PIN_INPUT_PULLUP:
        config.pull_up_en = GPIO_PULLUP_ENABLE;
        break;
    case NEURONIC_PIN_OUTPUT_LOW:
    case NEURONIC_PIN_OUTPUT_HIGH:
        /* Latch the level first so the pin never drives the opposite level. */
        if (gpio_set_level(gpio, mode == NEURONIC_PIN_OUTPUT_HIGH ? 1u : 0u) != ESP_OK) {
            return -1;
        }
        config.mode = GPIO_MODE_OUTPUT;
        break;
    default:
        return -1;
    }
    if (gpio_config(&config) != ESP_OK) {
        return -1;
    }
    s_ads.level[pin] = mode == NEURONIC_PIN_OUTPUT_HIGH || mode == NEURONIC_PIN_INPUT_PULLUP;
    return 0;
}

static int hal_pin_write(void *ctx, neuronic_pin_t pin, int level)
{
    (void)ctx;
    if ((unsigned)pin >= NEURONIC_PIN_COUNT || is_spi_pin(pin)) {
        return -1;
    }
    if (pin == NEURONIC_PIN_IF_EN && level) {
        /* Hand SCLK/MOSI/MISO to SPI2 while IF_EN is still low (B side isolated) and every
         * CS is high, so no GPIO-matrix or peripheral-reset glitch can reach an ADS with CS
         * low [DS-verified SBAS499C §9.5.2.1 p.38: CS high resets the serial interface]. */
        /* Levels as driven: gpio_get_level() reads 0 on an output-only pin. */
        if (s_ads.level[NEURONIC_PIN_CS1] == 0u || s_ads.level[NEURONIC_PIN_CS2] == 0u ||
            s_ads.level[NEURONIC_PIN_CS3] == 0u || bus_attach() != 0) {
            return -1;
        }
    }
    if (gpio_set_level(s_ads.gpio[pin], level ? 1u : 0u) != ESP_OK) {
        return -1;
    }
    s_ads.level[pin] = level ? 1u : 0u;
    return 0;
}

static int hal_pin_read(void *ctx, neuronic_pin_t pin)
{
    (void)ctx;
    if ((unsigned)pin >= NEURONIC_PIN_COUNT) {
        return -1;
    }
    return gpio_get_level(s_ads.gpio[pin]);
}

static int hal_spi_set_clock(void *ctx, uint32_t sclk_hz)
{
    (void)ctx;
    if (sclk_hz == 0u) {
        return -1;
    }
    s_ads.sclk_hz = sclk_hz;
    if (s_ads.device == NULL) {
        return 0; /* applied when the bus is next attached */
    }
    (void)spi_bus_remove_device(s_ads.device);
    s_ads.device = NULL;
    return add_device();
}

static int hal_spi_transfer(void *ctx, const uint8_t *tx, uint8_t *rx, size_t len)
{
    (void)ctx;
    static const uint8_t zeros[ADS_MAX_TRANSFER] = {0}; /* DIN low while clocking data out */
    if (len == 0u || len > ADS_MAX_TRANSFER) {
        return -1;
    }
    if (!s_ads.bus_active || s_ads.device == NULL) {
        return -1; /* attached only when IF_EN goes high, never under a low CS */
    }
    spi_transaction_t transaction = {
        .length = len * 8u,
        .tx_buffer = tx != NULL ? tx : zeros,
        .rx_buffer = rx
    };
    return spi_device_polling_transmit(s_ads.device, &transaction) == ESP_OK ? 0 : -1;
}

static void hal_delay_us(void *ctx, uint32_t us)
{
    (void)ctx;
    esp_rom_delay_us(us);
}

static void hal_sleep_ms(void *ctx, uint32_t ms)
{
    (void)ctx;
    if (ms == 0u) {
        return;
    }
    /* Round up to whole ticks, +1 because vTaskDelay can return up to one tick early: a
     * wait is never short at any configTICK_RATE_HZ (pdMS_TO_TICKS truncates). */
    const uint64_t t = ((uint64_t)ms * (uint64_t)configTICK_RATE_HZ + 999u) / 1000u + 1u;
    vTaskDelay(t >= (uint64_t)portMAX_DELAY ? (TickType_t)(portMAX_DELAY - 1u) : (TickType_t)t);
}

static uint64_t hal_now_us(void *ctx)
{
    (void)ctx;
    return (uint64_t)esp_timer_get_time();
}

static int hal_drdy_enable(void *ctx, bool enable)
{
    (void)ctx;
    const gpio_num_t drdy = s_ads.gpio[NEURONIC_PIN_DRDY];
    if (!enable) {
        /* Type DISABLE as well as masking, so the GPIO block stops latching DRDY edges while
         * disarmed [assumed from the ESP32-P4 TRM GPIO interrupt model; bench-pending]. The
         * core still ignores any edge earlier than START + tSETTLE/2. */
        (void)gpio_intr_disable(drdy);
        (void)gpio_set_intr_type(drdy, GPIO_INTR_DISABLE);
        if (s_ads.isr_armed) {
            (void)gpio_isr_handler_remove(drdy);
            s_ads.isr_armed = false;
        }
        return 0;
    }
    if (!s_ads.isr_service) {
        const esp_err_t error = gpio_install_isr_service(ESP_INTR_FLAG_IRAM);
        if (error != ESP_OK && error != ESP_ERR_INVALID_STATE) {
            return -1;
        }
        s_ads.isr_service = true;
    }
    (void)xQueueReset(s_ads.queue);
    if (gpio_set_intr_type(drdy, GPIO_INTR_NEGEDGE) != ESP_OK) {
        return -1;
    }
    if (!s_ads.isr_armed) {
        if (gpio_isr_handler_add(drdy, drdy_isr, NULL) != ESP_OK) {
            return -1;
        }
        s_ads.isr_armed = true;
    }
    return gpio_intr_enable(drdy) == ESP_OK ? 0 : -1;
}

static int hal_wait_drdy(void *ctx, uint32_t timeout_us, neuronic_drdy_event_t *event)
{
    (void)ctx;
    if (event == NULL) {
        return -1;
    }
    /* 0 polls without blocking. Otherwise round up to whole ticks in 64 bits and add one,
     * because the current tick is partly gone: a wait may run up to two ticks long, never
     * short. */
    TickType_t ticks = 0;
    if (timeout_us != 0u) {
        const uint64_t t =
            ((uint64_t)timeout_us * (uint64_t)configTICK_RATE_HZ + 999999u) / 1000000u + 1u;
        ticks = t >= (uint64_t)portMAX_DELAY ? (TickType_t)(portMAX_DELAY - 1u) : (TickType_t)t;
    }
    isr_event_t raw;
    if (xQueueReceive(s_ads.queue, &raw, ticks) != pdTRUE) {
        return 0;
    }
    event->seq = raw.seq;
    event->t_us = raw.t_us;
    event->backlog = (uint32_t)uxQueueMessagesWaiting(s_ads.queue);
    return 1;
}

static void hal_log(void *ctx, const char *text)
{
    (void)ctx;
    if (s_ads.log != NULL) {
        s_ads.log(text);
    }
}

esp_err_t ads1299_hal_init(neuronic_hal_t *hal, uint32_t sclk_hz, ads1299_log_fn_t log)
{
    if (hal == NULL || sclk_hz == 0u) {
        return ESP_ERR_INVALID_ARG;
    }
    memset(&s_ads, 0, sizeof(s_ads));
    s_ads.gpio[NEURONIC_PIN_SCLK] = (gpio_num_t)CONFIG_NEURONIC_GPIO_SCLK;
    s_ads.gpio[NEURONIC_PIN_MOSI] = (gpio_num_t)CONFIG_NEURONIC_GPIO_MOSI;
    s_ads.gpio[NEURONIC_PIN_MISO] = (gpio_num_t)CONFIG_NEURONIC_GPIO_MISO;
    s_ads.gpio[NEURONIC_PIN_CS1] = (gpio_num_t)CONFIG_NEURONIC_GPIO_CS1_N;
    s_ads.gpio[NEURONIC_PIN_CS2] = (gpio_num_t)CONFIG_NEURONIC_GPIO_CS2_N;
    s_ads.gpio[NEURONIC_PIN_CS3] = (gpio_num_t)CONFIG_NEURONIC_GPIO_CS3_N;
    s_ads.gpio[NEURONIC_PIN_DRDY] = (gpio_num_t)CONFIG_NEURONIC_GPIO_DRDY_N;
    s_ads.gpio[NEURONIC_PIN_RESET_N] = (gpio_num_t)CONFIG_NEURONIC_GPIO_RESET_N;
    s_ads.gpio[NEURONIC_PIN_START] = (gpio_num_t)CONFIG_NEURONIC_GPIO_START;
    s_ads.gpio[NEURONIC_PIN_PWDN_N] = (gpio_num_t)CONFIG_NEURONIC_GPIO_PWDN_N;
    s_ads.gpio[NEURONIC_PIN_IF_EN] = (gpio_num_t)CONFIG_NEURONIC_GPIO_IF_EN;
    s_ads.sclk_hz = sclk_hz;
    s_ads.log = log;
    s_ads.queue = xQueueCreate(DRDY_QUEUE_LENGTH, sizeof(isr_event_t));
    if (s_ads.queue == NULL) {
        return ESP_ERR_NO_MEM;
    }
    *hal = (neuronic_hal_t){
        .ctx = &s_ads,
        .pin_mode = hal_pin_mode,
        .pin_write = hal_pin_write,
        .pin_read = hal_pin_read,
        .spi_set_clock = hal_spi_set_clock,
        .spi_transfer = hal_spi_transfer,
        .delay_us = hal_delay_us,
        .sleep_ms = hal_sleep_ms,
        .now_us = hal_now_us,
        .drdy_enable = hal_drdy_enable,
        .wait_drdy = hal_wait_drdy,
        .log = hal_log
    };
    return ESP_OK;
}
