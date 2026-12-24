set(srcs app_main.c connection.c emergency.c sampler.c self_test.c store.c usb.c fast_off.S)
if(CONFIG_NEU_QEMU)
    list(APPEND srcs qemu_board.c qemu_net.c ../test_host/sim/sim_board.c)
else()
    list(APPEND srcs hal.c wifi.c)
endif()
# The same list for all variants: ESP-IDF reads it before it knows the configuration. What a
# variant does not use is not linked.
set(priv esp_app_format esp_driver_gpio esp_driver_mcpwm esp_driver_spi esp_driver_tsens esp_driver_uart
         esp_driver_usb_serial_jtag esp_eth esp_event esp_hw_support esp_netif esp_partition esp_rom
         esp_system esp_timer esp_wifi freertos hal heap lwip nvs_flash soc)
idf_component_register(SRCS ${srcs}
                       INCLUDE_DIRS .
                       PRIV_REQUIRES neuronic_core neuronic_app ${priv}
                       LDFRAGMENTS linker.lf)
target_compile_options(${COMPONENT_LIB} PRIVATE -Wall -Wextra -Werror)

# build_info.h with the git revision. Looked up at every build, not only when CMake runs.
add_custom_target(neu_build_info
    COMMAND ${CMAKE_COMMAND} -DOUT=${CMAKE_CURRENT_BINARY_DIR}/build_info.h -DSOURCE=${PROJECT_DIR}
            -P ${PROJECT_DIR}/tools/build_info.cmake
    BYPRODUCTS ${CMAKE_CURRENT_BINARY_DIR}/build_info.h VERBATIM)
add_dependencies(${COMPONENT_LIB} neu_build_info)
target_include_directories(${COMPONENT_LIB} PRIVATE ${CMAKE_CURRENT_BINARY_DIR})

target_link_libraries(${COMPONENT_LIB} INTERFACE
    "-u neu_fast_off_include" # the assembly file, nothing else refers to it by a strong name
    "-Wl,--wrap=panicHandler" "-Wl,--wrap=xt_unhandled_exception"
    "-Wl,--wrap=esp_restart" # emergency.c
    "-Wl,--wrap=esp_partition_write" "-Wl,--wrap=esp_partition_write_raw" # store.c
    "-Wl,--wrap=esp_partition_erase_range")
