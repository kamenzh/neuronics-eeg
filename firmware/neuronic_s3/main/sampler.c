#include "sampler.h"

#include <stdatomic.h>

#include "esp_app_desc.h"
#include "esp_task_wdt.h"

#include "build_info.h"
#include "emergency.h"
#include "store.h"

#define STACK 6144

neu_stream_t sampler_stream;
neu_lines_t sampler_lines;
TaskHandle_t sampler_task;

static neu_sample_t s_samples[SAMPLE_QUEUE];
static neu_core_t s_core;
static neu_hal_t s_hal;
static neu_build_t s_build;
static sampler_request_t s_request;
static _Atomic bool s_requested;
static TaskHandle_t s_starter;
static bool s_good;

static void take_line(void)
{
    char text[NEU_LINE_MAX];
    size_t length = 0;
    bool from_usb = false;
    if (atomic_load_explicit(&s_requested, memory_order_acquire) ||
        !neu_lines_pop(&sampler_lines, text, &length, &from_usb)) {
        return;
    }
    if (!neu_hal_line(text, length) && neu_core_line(&s_core, text, length, from_usb, &s_request.command)) {
        s_request.from_usb = from_usb;
        if (s_request.command.kind == NEU_CMD_SELFTEST) {
            neu_hal_self_test(&s_request.test); /* the core has checked that the state is OFF */
        }
        store_gate(s_core.state == NEU_STATE_OFF || s_core.state == NEU_STATE_LOCKED);
        atomic_store_explicit(&s_requested, true, memory_order_release);
    }
    neu_wipe(text, length);
}

static void run(void *unused)
{
    (void)unused;
    s_good = neu_hal_boot(&s_hal);
    xTaskNotifyGive(s_starter);
    (void)ulTaskNotifyTake(pdTRUE, portMAX_DELAY); /* sampler_go() */
    if (!s_good || !neu_core_init(&s_core, &s_hal, &sampler_stream, &s_build)) {
        emergency_off();
        vTaskDelete(NULL);
    }
    ESP_ERROR_CHECK(esp_task_wdt_add(NULL));
    for (;;) {
        take_line();
        neu_core_step(&s_core);
        neu_hal_breathe();
        (void)esp_task_wdt_reset();
    }
}

bool sampler_start(void)
{
    s_starter = xTaskGetCurrentTaskHandle();
    /* Above everything on core 1 except the task that ESP-IDF uses to stop this core for a write
     * to the flash. */
    if (xTaskCreatePinnedToCore(run, "sampling", STACK, NULL, configMAX_PRIORITIES - 2, &sampler_task, 1) != pdPASS) {
        neu_hal_problem = "no memory for the sampling task";
        return false;
    }
    (void)ulTaskNotifyTake(pdTRUE, portMAX_DELAY);
    return s_good;
}

void sampler_go(uint32_t boot_id, const char *reset_reason)
{
    (void)neu_stream_init(&sampler_stream, s_samples, SAMPLE_QUEUE, boot_id);
    s_build = (neu_build_t){
        .version = esp_app_get_description()->version, .git = NEU_BUILD_GIT, .dirty = NEU_BUILD_DIRTY,
        .reset_reason = reset_reason,
#if CONFIG_NEU_DEBUG_BUILD
        .debug = true,
#endif
    };
    store_gate(false);
    xTaskNotifyGive(sampler_task);
}

sampler_request_t *sampler_request(void)
{
    return atomic_load_explicit(&s_requested, memory_order_acquire) ? &s_request : NULL;
}

void sampler_request_done(void)
{
    neu_wipe(s_request.command.password, sizeof(s_request.command.password));
    store_gate(false);
    atomic_store_explicit(&s_requested, false, memory_order_release);
}
