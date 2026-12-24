# PC tests of the logic. Run: mingw32-make -C test_host   (or make). SEED=123 repeats a run.
ifeq ($(origin CC),default)
CC := gcc
endif
# Undefined behaviour ends the test. Set SAN= if the compiler cannot do it.
SAN ?= -fsanitize=undefined -fsanitize-undefined-trap-on-error
CFLAGS := -std=c11 -O2 -Wall -Wextra -Werror -I../main $(SAN)

test: test_pulser
	"$(CURDIR)/test_pulser" $(SEED)

test_pulser: test_pulser.c ../main/pulser.c ../main/pulser.h
	$(CC) $(CFLAGS) -o $@ test_pulser.c ../main/pulser.c

.PHONY: test
