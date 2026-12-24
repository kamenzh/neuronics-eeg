idf_component_register(SRCS src/queue.c src/link.c src/net.c
                       INCLUDE_DIRS include
                       REQUIRES neuronic_core
                       LDFRAGMENTS linker.lf)
target_compile_options(${COMPONENT_LIB} PRIVATE -Wall -Wextra -Werror)
