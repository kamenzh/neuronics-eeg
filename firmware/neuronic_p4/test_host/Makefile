CC = gcc
CFLAGS ?= -std=c11 -O2 -Wall -Wextra -Werror -pedantic
CORE = ../components/neuronic_core/src/command.c \
       ../components/neuronic_core/src/config.c \
       ../components/neuronic_core/src/frame.c \
       ../components/neuronic_core/src/protocol.c \
       ../components/neuronic_core/src/ringbuf.c

.PHONY: all test clean

all: test_core

test_core: test_core.c $(CORE) ../components/neuronic_core/include/neuronic_core.h
	$(CC) $(CFLAGS) -I../components/neuronic_core/include $(CORE) test_core.c -o $@

test: test_core
	./test_core

clean:
	rm -f test_core
