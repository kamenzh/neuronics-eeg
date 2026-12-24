#include "wifi.h"

#include <stdio.h>
#include <string.h>

#include "esp_event.h"
#include "esp_mac.h"
#include "esp_netif.h"
#include "esp_random.h"
#include "esp_wifi.h"
#include "freertos/FreeRTOS.h"
#include "freertos/queue.h"

#include "neu_queue.h"
#include "store.h"

#define OWN_ADDRESS "192.168.4.1" /* fixed by esp_netif: _g_esp_netif_soft_ap_ip */
#define OWN_CHANNEL 6

typedef enum { STARTED, LOST, ADDRESS } kind_t;
typedef struct {
    kind_t kind;
    uint8_t reason;
    esp_ip4_addr_t ip;
} message_t;

static QueueHandle_t s_messages; /* from the event task to the connection task */
static neu_net_t s_net;
static store_wifi_t s_store;
static char s_own_name[NEU_NAME_SIZE];
static char s_address[16];
static bool s_works, s_changed;

static void on_event(void *arg, esp_event_base_t base, int32_t id, void *data)
{
    (void)arg;
    message_t m = {0};
    if (base == WIFI_EVENT && id == WIFI_EVENT_STA_START) {
        m.kind = STARTED;
    } else if (base == WIFI_EVENT && id == WIFI_EVENT_STA_DISCONNECTED) {
        m.kind = LOST;
        m.reason = ((const wifi_event_sta_disconnected_t *)data)->reason;
    } else if (base == IP_EVENT && id == IP_EVENT_STA_GOT_IP) {
        m.kind = ADDRESS;
        m.ip = ((const ip_event_got_ip_t *)data)->ip_info.ip;
    } else if (base == IP_EVENT && id == IP_EVENT_STA_LOST_IP) {
        m.kind = LOST;
    } else {
        return;
    }
    (void)xQueueSend(s_messages, &m, 0);
}

static neu_net_problem_t problem_of(uint8_t reason)
{
    switch (reason) {
    case WIFI_REASON_NO_AP_FOUND:
    case WIFI_REASON_NO_AP_FOUND_W_COMPATIBLE_SECURITY:
    case WIFI_REASON_NO_AP_FOUND_IN_AUTHMODE_THRESHOLD:
    case WIFI_REASON_NO_AP_FOUND_IN_RSSI_THRESHOLD:
        return NEU_NET_PROBLEM_NOT_FOUND;
    case WIFI_REASON_4WAY_HANDSHAKE_TIMEOUT:
    case WIFI_REASON_HANDSHAKE_TIMEOUT:
    case WIFI_REASON_MIC_FAILURE:
    case WIFI_REASON_AUTH_FAIL:
        return NEU_NET_PROBLEM_PASSWORD;
    default:
        return NEU_NET_PROBLEM_OTHER;
    }
}

static bool start_own(void)
{
    wifi_config_t c = {.ap = {.channel = OWN_CHANNEL, .authmode = WIFI_AUTH_WPA2_PSK, .max_connection = 3,
                              .beacon_interval = 100, .pmf_cfg = {.capable = true}}};
    c.ap.ssid_len = (uint8_t)strlen(s_own_name);
    memcpy(c.ap.ssid, s_own_name, c.ap.ssid_len);
    memcpy(c.ap.password, s_store.own_password, strlen(s_store.own_password));
    strcpy(s_address, OWN_ADDRESS);
    const bool good = strlen(s_store.own_password) >= 8u && esp_wifi_set_mode(WIFI_MODE_AP) == ESP_OK &&
                      esp_wifi_set_config(WIFI_IF_AP, &c) == ESP_OK && esp_wifi_start() == ESP_OK &&
                      esp_wifi_set_ps(WIFI_PS_NONE) == ESP_OK;
    neu_wipe(&c, sizeof(c));
    return good;
}

static bool start_join(void)
{
    wifi_config_t c = {.sta = {.scan_method = WIFI_ALL_CHANNEL_SCAN, .sort_method = WIFI_CONNECT_AP_BY_SIGNAL,
                               .threshold = {.authmode = WIFI_AUTH_WPA2_PSK}, .pmf_cfg = {.capable = true},
                               .sae_pwe_h2e = WPA3_SAE_PWE_BOTH}};
    /* Both fields may be full without a zero (esp_wifi_types_generic.h). */
    memcpy(c.sta.ssid, s_store.name, strnlen(s_store.name, sizeof(c.sta.ssid)));
    memcpy(c.sta.password, s_store.password, strnlen(s_store.password, sizeof(c.sta.password)));
    s_address[0] = '\0';
    const bool good = esp_wifi_set_mode(WIFI_MODE_STA) == ESP_OK && esp_wifi_set_config(WIFI_IF_STA, &c) == ESP_OK &&
                      esp_wifi_start() == ESP_OK && esp_wifi_set_ps(WIFI_PS_NONE) == ESP_OK;
    neu_wipe(&c, sizeof(c));
    return good; /* STARTED follows, then it connects */
}

static void act(neu_net_action_t action)
{
    switch (action) {
    case NEU_NET_DO_OWN:
    case NEU_NET_DO_JOIN:
        (void)esp_wifi_stop();
        (void)xQueueReset(s_messages); /* news of the old network */
        s_works = action == NEU_NET_DO_OWN ? start_own() : start_join();
        s_changed = true;
        break;
    case NEU_NET_DO_CONNECT:
        (void)esp_wifi_connect();
        break;
    default:
        break;
    }
}

static bool start_driver(void)
{
    const wifi_init_config_t config = WIFI_INIT_CONFIG_DEFAULT();
    uint8_t mac[6];
    s_messages = xQueueCreate(16, sizeof(message_t));
    if (s_messages == NULL || esp_event_loop_create_default() != ESP_OK ||
        esp_netif_create_default_wifi_ap() == NULL || esp_netif_create_default_wifi_sta() == NULL ||
        esp_wifi_init(&config) != ESP_OK || esp_wifi_set_storage(WIFI_STORAGE_RAM) != ESP_OK ||
        esp_event_handler_instance_register(WIFI_EVENT, ESP_EVENT_ANY_ID, on_event, NULL, NULL) != ESP_OK ||
        esp_event_handler_instance_register(IP_EVENT, ESP_EVENT_ANY_ID, on_event, NULL, NULL) != ESP_OK ||
        esp_read_mac(mac, ESP_MAC_WIFI_SOFTAP) != ESP_OK) {
        return false;
    }
    neu_own_name(mac, s_own_name);
    return true;
}

bool wifi_start(uint32_t now_ms)
{
    if (!start_driver()) {
        return false;
    }
    store_load(&s_store);
    if (strlen(s_store.own_password) != NEU_OWN_PASSWORD_LENGTH) {
        /* esp_random() is only a true random generator while the radio runs (esp_random.h). */
        if (esp_wifi_set_mode(WIFI_MODE_STA) != ESP_OK || esp_wifi_start() != ESP_OK) {
            return false;
        }
        vTaskDelay(pdMS_TO_TICKS(20));
        neu_own_password(esp_random, s_store.own_password);
        (void)store_save(&s_store); /* if that fails, there is another password after the next start */
    }
    act(neu_net_start(&s_net, s_store.join, now_ms));
    return s_works;
}

bool wifi_works(void) { return s_works; }

void wifi_poll(uint32_t now_ms)
{
    message_t m;
    if (s_messages == NULL) {
        return;
    }
    while (xQueueReceive(s_messages, &m, 0) == pdTRUE) {
        const neu_net_state_t before = s_net.state;
        if (m.kind == STARTED) {
            if (s_net.state == NEU_NET_JOINING) {
                (void)esp_wifi_connect();
            }
        } else if (m.kind == LOST) {
            neu_net_lost(&s_net, problem_of(m.reason), now_ms);
            if (s_net.state == NEU_NET_JOINING) {
                s_address[0] = '\0';
            }
        } else {
            neu_net_got_address(&s_net);
            if (s_net.state == NEU_NET_JOINED) {
                (void)esp_ip4addr_ntoa(&m.ip, s_address, sizeof(s_address));
                s_changed = true;
            }
        }
        s_changed = s_changed || s_net.state != before;
    }
    act(neu_net_tick(&s_net, now_ms));
}

bool wifi_changed(void)
{
    const bool changed = s_changed;
    s_changed = false;
    return changed;
}

void wifi_radio_off(void)
{
    neu_net_stopped(&s_net);
    (void)esp_wifi_stop();
}

/* The same network as before: after a failed join that is the own access point. */
void wifi_radio_on(uint32_t now_ms)
{
    const bool back = s_net.fell_back;
    const neu_net_problem_t problem = s_net.problem;
    act(neu_net_start(&s_net, s_store.join && !back, now_ms));
    s_net.fell_back = back;
    s_net.problem = back ? problem : s_net.problem;
}

static bool use(const store_wifi_t *wanted, uint32_t now_ms)
{
    if (!store_save(wanted)) {
        return false;
    }
    s_store = *wanted;
    act(neu_net_start(&s_net, s_store.join, now_ms));
    return true;
}

bool wifi_use_own(uint32_t now_ms)
{
    store_wifi_t wanted = s_store;
    wanted.join = false;
    neu_wipe(wanted.password, sizeof(wanted.password));
    const bool good = use(&wanted, now_ms);
    neu_wipe(&wanted, sizeof(wanted));
    return good;
}

bool wifi_use_network(const char *name, const char *password, uint32_t now_ms)
{
    store_wifi_t wanted = s_store;
    wanted.join = true;
    (void)snprintf(wanted.name, sizeof(wanted.name), "%s", name);
    (void)snprintf(wanted.password, sizeof(wanted.password), "%s", password);
    const bool good = use(&wanted, now_ms);
    neu_wipe(&wanted, sizeof(wanted));
    return good;
}

size_t wifi_status(const char *mode, bool with_name, char *out, size_t size)
{
    static const char *const states[] = {"off", "own", "joining", "joined"};
    const bool own = s_net.state == NEU_NET_OWN || (s_net.state == NEU_NET_STOPPED && !s_store.join);
    char name[2u * NEU_NAME_SIZE + 4u] = "", own_name[2u * NEU_NAME_SIZE + 4u];
    const bool named = with_name && s_store.join && neu_json_string(s_store.name, name, sizeof(name)) != 0u;
    (void)neu_json_string(s_own_name, own_name, sizeof(own_name));
    const int n = snprintf(out, size,
                           "{\"mode\":\"%s\",\"network\":\"%s\"%s%s,\"state\":\"%s\",\"own_name\":%s,\"address\":\"%s\","
                           "\"port\":%d,\"works\":%s,\"back_to_own\":%s,\"problem\":\"%s\"}",
                           mode, own ? "own" : "other", named ? ",\"name\":" : "", named ? name : "", states[s_net.state], own_name, s_address, WIFI_TCP_PORT,
                           s_works ? "true" : "false", s_net.fell_back ? "true" : "false",
                           neu_net_problem_text(s_net.problem));
    return n > 0 && (size_t)n < size ? (size_t)n : 0u;
}

size_t wifi_show(char *out, size_t size)
{
    char name[2u * NEU_NAME_SIZE + 4u], password[2u * NEU_PASSWORD_SIZE + 4u];
    (void)neu_quoted(s_own_name, name, sizeof(name));
    (void)neu_quoted(s_store.own_password, password, sizeof(password));
    const int n = snprintf(out, size, "%s %s %s", name, password, s_address);
    neu_wipe(password, sizeof(password));
    return n > 0 && (size_t)n < size ? (size_t)n : 0u;
}
