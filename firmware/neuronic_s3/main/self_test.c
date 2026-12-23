/* SELFTEST for the bare module on USB, without any board (SPEC B4). Every line is OK, FAIL or NOT
 * TESTED, and nothing is called OK that was not looked at. */
#include "self_test.h"

#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "esp_heap_caps.h"

#include "sdkconfig.h"
#if !CONFIG_NEU_QEMU
#include "driver/temperature_sensor.h"
#endif

#include "sampler.h"
#include "store.h"
#include "wifi.h"

/* Samples through a queue of its own, with an uneven size, and back out of the packets. */
static bool queues_work(void)
{
    enum { SIZE = 17, ROUNDS = 100 };
    neu_stream_t *stream = malloc(sizeof(*stream));
    neu_sample_t *samples = calloc(SIZE + 30u, sizeof(*samples));
    uint8_t *packet = malloc(NEU_PACKET_MAX);
    bool good = stream != NULL && samples != NULL && packet != NULL && neu_stream_init(stream, samples, SIZE, 1);
    uint32_t in = 0, out = 0;
    for (unsigned r = 0; good && r < ROUNDS; ++r) {
        neu_sample_t s = {.index = in, .boards = 3, .gain = 12, .bias = NEU_BIAS_OFF, .edge = {in, in + 1u}};
        memset(s.raw, (int)(in * 7u), sizeof(s.raw));
        good = neu_stream_put_sample(stream, &s);
        ++in;
        if (r % 5u != 4u) {
            continue;
        }
        size_t length;
        while (good && (length = neu_stream_read(stream, packet, NEU_PACKET_MAX, 1)) != 0u) {
            const neu_common_t common = {0};
            const size_t head = NEU_PACKET_HEAD + NEU_COMMON_SIZE;
            const int n = neu_data_decode(&common, packet + head, length - head - NEU_PACKET_TAIL, samples + SIZE, 30);
            good = n > 0;
            for (int i = 0; good && i < n; ++i, ++out) {
                good = samples[SIZE + i].index == out && samples[SIZE + i].raw[1][20] == (uint8_t)(out * 7u);
            }
        }
    }
    good = good && in == ROUNDS && out == ROUNDS;
    free(packet);
    free(samples);
    free(stream);
    return good;
}

static hal_result_t temperature(float *celsius)
{
#if CONFIG_NEU_QEMU
    (void)celsius;
    return HAL_NOT_TESTED;
#else
    const temperature_sensor_config_t config = TEMPERATURE_SENSOR_CONFIG_DEFAULT(-10, 80);
    temperature_sensor_handle_t sensor = NULL;
    if (temperature_sensor_install(&config, &sensor) != ESP_OK) {
        return HAL_FAIL;
    }
    bool good = temperature_sensor_enable(sensor) == ESP_OK;
    if (good) {
        good = temperature_sensor_get_celsius(sensor, celsius) == ESP_OK;
        (void)temperature_sensor_disable(sensor);
    }
    (void)temperature_sensor_uninstall(sensor);
    return good && *celsius > -10.0f && *celsius < 80.0f ? HAL_OK : HAL_FAIL;
#endif
}

typedef struct {
    char *out;
    size_t size, length;
    bool good;
} report_t;

static void add(report_t *r, const char *format, ...) __attribute__((format(printf, 2, 3)));
static void add(report_t *r, const char *format, ...)
{
    va_list list;
    va_start(list, format);
    const int n = vsnprintf(r->out + r->length, r->size - r->length, format, list);
    va_end(list);
    if (n > 0 && (size_t)n < r->size - r->length) {
        r->length += (size_t)n;
    }
}

static void line(report_t *r, const char *name, hal_result_t result)
{
    static const char *const words[] = {"NOT TESTED", "OK", "FAIL"};
    add(r, "\"%s\":\"%s\",", name, words[result]);
    r->good = r->good && result != HAL_FAIL;
}

static hal_result_t verdict(bool good) { return good ? HAL_OK : HAL_FAIL; }

bool self_test(const hal_self_test_t *h, char *out, size_t size)
{
    report_t r = {.out = out, .size = size, .good = true};
    float celsius = 0;
    add(&r, "{\"selftest\":{");
    line(&r, "pins_safe", h->pins);
    line(&r, "run_ok_low", h->run_ok);
    line(&r, "clocks", h->clock);
    line(&r, "capture", h->capture);
    line(&r, "fast_switch_off", h->fast_off);
    line(&r, "spi_inside_chip", h->spi);
    line(&r, "queues", verdict(queues_work()));
    line(&r, "settings_memory", verdict(store_test()));
    line(&r, "flash_gate", verdict(store_refused() == 0u));
    const size_t heap = heap_caps_get_free_size(MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT);
    const size_t lowest = heap_caps_get_minimum_free_size(MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT);
    const size_t block = heap_caps_get_largest_free_block(MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT);
    const unsigned stack = uxTaskGetStackHighWaterMark(sampler_task);
    const unsigned own_stack = uxTaskGetStackHighWaterMark(NULL);
    line(&r, "memory", verdict(heap_caps_check_integrity_all(false) && lowest > 8192u && stack > 1024u && own_stack > 1024u));
    line(&r, "wifi", verdict(wifi_works()));
    line(&r, "chip_temperature", temperature(&celsius));
    line(&r, "eeg_board", HAL_NOT_TESTED);
    add(&r, "\"result\":\"%s\",\"celsius\":%d,\"capture_error_ticks\":%lu,\"fast_switch_off_ns\":%lu,\"spi_us\":%lu,"
            "\"heap\":%u,\"heap_lowest\":%u,\"heap_block\":%u,\"stack_sampling\":%u,\"stack_connection\":%u}}",
        r.good ? "OK" : "FAIL", (int)celsius, (unsigned long)h->capture_error_ticks, (unsigned long)h->fast_off_ns,
        (unsigned long)h->spi_us, (unsigned)heap, (unsigned)lowest, (unsigned)block, stack, own_stack);
    return r.good;
}
