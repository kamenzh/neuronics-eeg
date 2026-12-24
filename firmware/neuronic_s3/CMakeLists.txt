cmake_minimum_required(VERSION 3.16)
set(COMPONENTS main)
# Release: idf.py -B build/release build
# Others:  idf.py -B build/debug -DNEU_VARIANT=debug build      (or qemu)
# Every build folder has its own sdkconfig, so the variants never mix.
set(SDKCONFIG "${CMAKE_BINARY_DIR}/sdkconfig")
set(SDKCONFIG_DEFAULTS "${CMAKE_SOURCE_DIR}/sdkconfig.defaults")
if(NEU_VARIANT)
    list(APPEND SDKCONFIG_DEFAULTS "${CMAKE_SOURCE_DIR}/sdkconfig.${NEU_VARIANT}")
endif()
include($ENV{IDF_PATH}/tools/cmake/project.cmake)
# 0.x: no board has run this firmware yet.
set(PROJECT_VER "0.1.0")
if(NEU_VARIANT STREQUAL "qemu")
    string(APPEND PROJECT_VER "-simulator") # its board is a model, so `bench` must not write PASS
endif()
project(neuronic_s3)

# Fails the build if code that must run while the flash is busy is not in RAM, or if a ROM function
# took the place of one of ours.
idf_build_get_property(python PYTHON)
if(NOT NEU_VARIANT STREQUAL "qemu")
    set(chip --chip)
endif()
add_custom_target(check_ram ALL
    COMMAND ${python} ${CMAKE_SOURCE_DIR}/tools/check_ram.py --nm ${CMAKE_NM} ${chip} $<TARGET_FILE:neuronic_s3.elf>
            $<TARGET_FILE:__idf_main> $<TARGET_FILE:__idf_neuronic_core> $<TARGET_FILE:__idf_neuronic_app>
    DEPENDS neuronic_s3.elf ${CMAKE_SOURCE_DIR}/tools/check_ram.py VERBATIM)
