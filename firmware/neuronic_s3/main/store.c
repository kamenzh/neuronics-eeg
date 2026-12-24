#include "store.h"

#include <stdatomic.h>
#include <string.h>

#include "esp_partition.h"
#include "esp_random.h"
#include "nvs.h"
#include "nvs_flash.h"

static _Atomic bool s_open = true;
static _Atomic uint32_t s_refused;

void store_gate(bool open) { atomic_store(&s_open, open); }
uint32_t store_refused(void) { return atomic_load(&s_refused); }

static bool closed(void)
{
    if (atomic_load(&s_open)) {
        return false;
    }
    atomic_fetch_add(&s_refused, 1u);
    return true;
}

esp_err_t __real_esp_partition_write(const esp_partition_t *p, size_t offset, const void *data, size_t size);
esp_err_t __real_esp_partition_write_raw(const esp_partition_t *p, size_t offset, const void *data, size_t size);
esp_err_t __real_esp_partition_erase_range(const esp_partition_t *p, size_t offset, size_t size);
esp_err_t __wrap_esp_partition_write(const esp_partition_t *p, size_t offset, const void *data, size_t size);
esp_err_t __wrap_esp_partition_write_raw(const esp_partition_t *p, size_t offset, const void *data, size_t size);
esp_err_t __wrap_esp_partition_erase_range(const esp_partition_t *p, size_t offset, size_t size);

esp_err_t __wrap_esp_partition_write(const esp_partition_t *p, size_t offset, const void *data, size_t size)
{
    return closed() ? ESP_ERR_INVALID_STATE : __real_esp_partition_write(p, offset, data, size);
}

esp_err_t __wrap_esp_partition_write_raw(const esp_partition_t *p, size_t offset, const void *data, size_t size)
{
    return closed() ? ESP_ERR_INVALID_STATE : __real_esp_partition_write_raw(p, offset, data, size);
}

esp_err_t __wrap_esp_partition_erase_range(const esp_partition_t *p, size_t offset, size_t size)
{
    return closed() ? ESP_ERR_INVALID_STATE : __real_esp_partition_erase_range(p, offset, size);
}

bool store_start(void)
{
    esp_err_t error = nvs_flash_init();
    if (error == ESP_ERR_NVS_NO_FREE_PAGES || error == ESP_ERR_NVS_NEW_VERSION_FOUND) {
        error = nvs_flash_erase() == ESP_OK ? nvs_flash_init() : ESP_FAIL;
    }
    return error == ESP_OK;
}

static void load_text(nvs_handle_t h, const char *key, char *out, size_t size)
{
    size_t length = size;
    if (nvs_get_str(h, key, out, &length) != ESP_OK) {
        out[0] = '\0';
    }
}

void store_load(store_wifi_t *wifi)
{
    nvs_handle_t h;
    uint8_t join = 0;
    memset(wifi, 0, sizeof(*wifi));
    if (nvs_open("neuronic", NVS_READONLY, &h) != ESP_OK) {
        return;
    }
    load_text(h, "own_password", wifi->own_password, sizeof(wifi->own_password));
    load_text(h, "name", wifi->name, sizeof(wifi->name));
    load_text(h, "password", wifi->password, sizeof(wifi->password));
    wifi->join = nvs_get_u8(h, "join", &join) == ESP_OK && join == 1u && wifi->name[0] != '\0';
    nvs_close(h);
}

bool store_save(const store_wifi_t *wifi)
{
    nvs_handle_t h;
    if (nvs_open("neuronic", NVS_READWRITE, &h) != ESP_OK) {
        return false;
    }
    const bool good = nvs_set_str(h, "own_password", wifi->own_password) == ESP_OK &&
                      nvs_set_str(h, "name", wifi->name) == ESP_OK &&
                      nvs_set_str(h, "password", wifi->password) == ESP_OK &&
                      nvs_set_u8(h, "join", wifi->join) == ESP_OK && nvs_commit(h) == ESP_OK;
    nvs_close(h);
    return good;
}

bool store_test(void)
{
    nvs_handle_t h;
    const uint32_t number = esp_random();
    uint32_t back = ~number;
    if (nvs_open("neuronic", NVS_READWRITE, &h) != ESP_OK) {
        return false;
    }
    const bool good = nvs_set_u32(h, "test", number) == ESP_OK && nvs_commit(h) == ESP_OK &&
                      nvs_get_u32(h, "test", &back) == ESP_OK && back == number;
    nvs_close(h);
    return good;
}
