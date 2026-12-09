CC = gcc
CFLAGS ?= -std=c11 -O2 -Wall -Wextra -Werror -pedantic
INC = -I../components/neuronic_core/include
CORE = ../components/neuronic_core/src/command.c \
       ../components/neuronic_core/src/config.c \
       ../components/neuronic_core/src/frame.c \
       ../components/neuronic_core/src/protocol.c \
       ../components/neuronic_core/src/protocol_v3.c \
       ../components/neuronic_core/src/ringbuf.c \
       ../components/neuronic_core/src/checks.c \
       ../components/neuronic_core/src/timing.c \
       ../components/neuronic_core/src/stack.c
HEADERS = ../components/neuronic_core/include/neuronic_core.h \
          ../components/neuronic_core/include/neuronic_stack.h

.PHONY: all test clean

all: test_core test_stack

test_core: test_core.c $(CORE) $(HEADERS)
	$(CC) $(CFLAGS) $(INC) $(CORE) test_core.c -o $@

test_stack: test_stack.c sim_stack.c sim_stack.h $(CORE) $(HEADERS)
	$(CC) $(CFLAGS) $(INC) $(CORE) sim_stack.c test_stack.c -o $@

test: test_core test_stack
	./test_core
	./test_stack

clean:
	rm -f test_core test_stack test_core.exe test_stack.exe
