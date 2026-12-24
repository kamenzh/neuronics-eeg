# Writes build_info.h: revision, and whether files of this firmware differ from it.
find_program(GIT git)
set(revision "unknown")
set(dirty "true") # unknown source counts as changed
if(GIT)
    execute_process(COMMAND ${GIT} describe --always --long --abbrev=12 --match "fw-s3-*"
        WORKING_DIRECTORY ${SOURCE} OUTPUT_VARIABLE found RESULT_VARIABLE failed
        ERROR_QUIET OUTPUT_STRIP_TRAILING_WHITESPACE)
    execute_process(COMMAND ${GIT} status --porcelain -- .
        WORKING_DIRECTORY ${SOURCE} OUTPUT_VARIABLE changes RESULT_VARIABLE failed_status
        ERROR_QUIET OUTPUT_STRIP_TRAILING_WHITESPACE)
    if(NOT failed AND NOT failed_status)
        set(revision "${found}")
        if(changes STREQUAL "")
            set(dirty "false")
        endif()
    endif()
endif()
file(WRITE "${OUT}.new" "#pragma once\n#define NEU_BUILD_GIT \"${revision}\"\n#define NEU_BUILD_DIRTY ${dirty}\n")
execute_process(COMMAND ${CMAKE_COMMAND} -E copy_if_different "${OUT}.new" "${OUT}")
