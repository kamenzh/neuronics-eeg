/* wifi.h on the emulator: its network card takes the place of the radio, so that TCP, lwIP and the
 * traffic patterns run for real. Nothing here says anything about Wi-Fi. */
#include "wifi.h"

#include <stdio.h>
#include <string.h>

#include "esp_eth.h"
#include "esp_event.h"
#include "esp_netif.h"

#define CARD_MODE_REGISTER (*(volatile uint32_t *)0x600CD000) /* OPENETH_BASE in esp_eth/src/openeth */
#define CARD_MODE_AFTER_RESET 0xA000u

static esp_eth_handle_t s_card;
static esp_netif_t *s_netif;
static bool s_works, s_on;

bool wifi_start(uint32_t now_ms)
{
    (void)now_ms;
    const esp_netif_config_t netif_config = ESP_NETIF_DEFAULT_ETH();
    eth_mac_config_t mac = ETH_MAC_DEFAULT_CONFIG();
    eth_phy_config_t phy = ETH_PHY_DEFAULT_CONFIG();
    phy.autonego_timeout_ms = 100;
    phy.reset_gpio_num = -1;
    /* Without the card (qemu -nic none) the driver would abort instead of returning an error. */
    if (CARD_MODE_REGISTER != CARD_MODE_AFTER_RESET || esp_event_loop_create_default() != ESP_OK) {
        return false;
    }
    s_netif = esp_netif_new(&netif_config);
    const esp_eth_config_t config = ETH_DEFAULT_CONFIG(esp_eth_mac_new_openeth(&mac), esp_eth_phy_new_dp83848(&phy));
    s_works = s_netif != NULL && config.mac != NULL && esp_eth_driver_install(&config, &s_card) == ESP_OK &&
              esp_netif_attach(s_netif, esp_eth_new_netif_glue(s_card)) == ESP_OK && esp_eth_start(s_card) == ESP_OK;
    s_on = s_works;
    return s_works;
}

bool wifi_works(void) { return s_works; }
void wifi_poll(uint32_t now_ms) { (void)now_ms; }
bool wifi_changed(void) { return false; }

/* The card itself keeps running, only the network above it goes down: nothing comes in or goes out.
 * Stopping the card loses its place: the emulator begins again with receive buffer 0, the driver of
 * ESP-IDF goes on where it was, and packets lie there until others follow. */
void wifi_radio_off(void)
{
    esp_netif_action_stop(s_netif, NULL, 0, NULL);
    s_on = false;
}

void wifi_radio_on(uint32_t now_ms)
{
    (void)now_ms;
    esp_netif_action_start(s_netif, NULL, 0, NULL);
    esp_netif_action_connected(s_netif, NULL, 0, NULL);
    s_on = true;
}

bool wifi_use_own(uint32_t now_ms)
{
    (void)now_ms;
    return true;
}

bool wifi_use_network(const char *name, const char *password, uint32_t now_ms)
{
    (void)name;
    (void)password;
    (void)now_ms;
    return true;
}

size_t wifi_status(const char *mode, bool with_name, char *out, size_t size)
{
    const int n = snprintf(out, size, "{\"mode\":\"%s\",\"network\":\"own\",\"state\":\"%s\",\"works\":%s%s}", mode,
                           s_on ? "own" : "off", s_works ? "true" : "false", with_name ? ",\"name\":\"emulator\"" : "");
    return n > 0 && (size_t)n < size ? (size_t)n : 0u;
}

size_t wifi_show(char *out, size_t size)
{
    const int n = snprintf(out, size, "\"emulator\" \"no radio\" 10.0.2.15");
    return n > 0 && (size_t)n < size ? (size_t)n : 0u;
}
