idf_component_register(SRCS main.c pulser.c
                       INCLUDE_DIRS .
                       PRIV_REQUIRES esp_driver_gpio esp_driver_rmt esp_driver_usb_serial_jtag
                                     esp_rom esp_timer)
target_compile_options(${COMPONENT_LIB} PRIVATE -Wall -Wextra -Werror)
