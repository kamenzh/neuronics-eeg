idf_component_register(
    SRCS "app_main.c"
    INCLUDE_DIRS "."
    REQUIRES ads1299 neuronic_core esp_driver_uart esp_driver_gpio esp_ringbuf esp_timer
             esp_event esp_netif esp_hosted esp_wifi_remote nvs_flash lwip
)
