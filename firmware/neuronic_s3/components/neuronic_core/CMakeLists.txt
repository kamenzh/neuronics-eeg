idf_component_register(SRCS src/core.c src/board.c src/sampling.c src/regs.c src/stream.c src/protocol.c
                            src/command.c
                       INCLUDE_DIRS include
                       LDFRAGMENTS linker.lf)
target_compile_options(${COMPONENT_LIB} PRIVATE -Wall -Wextra -Werror)
