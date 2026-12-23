# Builds and runs all unit tests twice: optimised, and with checks for undefined behaviour.
#   mingw32-make            Windows, C:\msys64\ucrt64\bin first in PATH
#   make SANITIZE=1         Linux: also with AddressSanitizer
#   build/fast.exe start    one test alone
# The golden files are also compared with the Python script, if Python 3 is there.
CC = gcc
CORE = ../components/neuronic_core
WARN = -std=c11 -Wall -Wextra -Werror -pedantic
SOURCES = $(wildcard $(CORE)/src/*.c) main.c test_small.c test_core.c fake.c
HEADERS = $(wildcard $(CORE)/include/*.h) $(wildcard $(CORE)/src/*.h) fake.h check.h
ifdef SANITIZE
UB = -fsanitize=address,undefined -fno-sanitize-recover=all
else
UB = -fsanitize=undefined -fsanitize-undefined-trap-on-error
endif

# Each test is its own process. The long ones stand first. Six at once.
MAKEFLAGS += -j6
TESTS = run_ok_everywhere commands limits recording identity disturbances slow_task bench \
        start no_board restarts bias sim regs protocol command stream
FAST = $(TESTS:%=fast-%)
CHECKED = $(TESTS:%=checked-%)

test: $(FAST) $(CHECKED) golden
	@echo ALL TESTS PASSED

$(FAST): fast-%: build/fast.exe
	@./build/fast.exe $*

$(CHECKED): checked-%: build/checked.exe
	@./build/checked.exe $*

golden:
ifneq (,$(findstring Python 3,$(shell python --version 2>&1)))
	@python golden/make_golden.py --check
else
	@echo No Python 3: only the C code was compared with the golden files.
endif

build/fast.exe: $(SOURCES) $(HEADERS) Makefile | build
	$(CC) $(WARN) -O2 -I$(CORE)/include $(SOURCES) -o $@ -pthread

build/checked.exe: $(SOURCES) $(HEADERS) Makefile | build
	$(CC) $(WARN) -O1 -g $(UB) -I$(CORE)/include $(SOURCES) -o $@ -pthread

build:
	mkdir build

.PHONY: test golden $(FAST) $(CHECKED)
