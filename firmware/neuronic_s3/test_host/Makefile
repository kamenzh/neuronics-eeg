# Builds and runs all unit tests twice: optimised, and with checks for undefined behaviour.
#   mingw32-make            Windows, C:\msys64\ucrt64\bin first in PATH
#   make SANITIZE=1         Linux: also with AddressSanitizer
#   build/fast.exe start    one test alone
# The golden files are also compared with the Python script, if Python 3 is there.
CC = gcc
CORE = ../components/neuronic_core
APP = ../components/neuronic_app
INCLUDE = -I$(CORE)/include -I$(APP)/include
WARN = -std=c11 -Wall -Wextra -Werror -pedantic
SOURCES = $(wildcard $(CORE)/src/*.c) $(wildcard $(APP)/src/*.c) main.c test_small.c test_core.c test_app.c fake.c
HEADERS = $(wildcard $(CORE)/include/*.h) $(wildcard $(APP)/include/*.h) $(wildcard $(CORE)/src/*.h) fake.h check.h
ifdef SANITIZE
UB = -fsanitize=address,undefined -fno-sanitize-recover=all
STACK_UB = $(UB)
else
UB = -fsanitize=undefined -fsanitize-undefined-trap-on-error
endif

# Each test is its own process. The long ones stand first. Six at once.
MAKEFLAGS += -j6
TESTS = run_ok_everywhere commands limits recording identity disturbances slow_task bench \
        start no_board one_board restarts bias sim regs protocol command stream \
        edges time lines client pattern net texts
FAST = $(TESTS:%=fast-%)
CHECKED = $(TESTS:%=checked-%)

test: $(FAST) $(CHECKED) stack golden
	@echo ALL TESTS PASSED

$(FAST): fast-%: build/fast.exe
	@./build/fast.exe $*

$(CHECKED): checked-%: build/checked.exe
	@./build/checked.exe $*

# The core against the independent model of the board in sim/, and the tests of that model.
stack: build/stack.exe build/sim.exe
	@./build/stack.exe
	@./build/sim.exe

# On GitHub (CI is set there) a missing Python is an error. Otherwise this would pass without a test.
PYTHON3 := $(firstword $(foreach p,python python3,$(if $(findstring Python 3,$(shell $(p) --version 2>&1)),$(p))))
golden:
ifneq (,$(PYTHON3))
	@$(PYTHON3) golden/make_golden.py --check
else
	@echo No Python 3: only the C code was compared with the golden files.
	@test -z "$(CI)"
endif

build/fast.exe: $(SOURCES) $(HEADERS) Makefile | build
	$(CC) $(WARN) -O2 $(INCLUDE) $(SOURCES) -o $@ -pthread

build/checked.exe: $(SOURCES) $(HEADERS) Makefile | build
	$(CC) $(WARN) -O1 -g $(UB) $(INCLUDE) $(SOURCES) -o $@ -pthread

build/stack.exe: test_stack.c sim/sim_board.c sim/sim_board.h $(wildcard $(CORE)/src/*.c) $(HEADERS) Makefile | build
	$(CC) -std=c11 -Wall -Wextra -Werror -O2 $(STACK_UB) -I$(CORE)/include test_stack.c sim/sim_board.c $(wildcard $(CORE)/src/*.c) -o $@ -lm

build/sim.exe: sim/test_sim.c sim/sim_board.c sim/sim_board.h $(CORE)/include/neuronic_hal.h Makefile | build
	$(CC) -std=c11 -Wall -Wextra -Werror -O2 $(STACK_UB) sim/test_sim.c sim/sim_board.c -o $@ -lm

build:
	mkdir build

.PHONY: test stack golden $(FAST) $(CHECKED)
