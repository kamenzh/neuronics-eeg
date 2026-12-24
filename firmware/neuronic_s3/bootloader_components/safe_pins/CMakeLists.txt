idf_component_register(SRCS hooks.c
                       PRIV_INCLUDE_DIRS ../../main ../../components/neuronic_core/include
                       REQUIRES hal soc esp_rom)
target_compile_options(${COMPONENT_LIB} PRIVATE -Wall -Wextra -Werror)
# Keep the hooks in the link although nothing else refers to them.
target_link_libraries(${COMPONENT_LIB} INTERFACE "-u bootloader_hooks_include")
