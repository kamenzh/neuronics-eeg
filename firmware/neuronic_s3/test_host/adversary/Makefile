# Adversarial test suite for Neuronic A0.8 firmware core, board model and PC recorder.
# Put MSYS2 UCRT64 bin first in PATH on Windows, then run:
#   mingw32-make ci
#   mingw32-make nightly
# Simulation only. Nothing here has run on real hardware.

CC = gcc
PYTHON ?= python
CORE = ../../components/neuronic_core
APP = ../../components/neuronic_app
SIM = ../sim
WARN = -std=c11 -Wall -Wextra -Werror
CORE_SRCS = $(wildcard $(CORE)/src/*.c)
CORE_HDRS = $(wildcard $(CORE)/include/*.h) $(wildcard $(CORE)/src/*.h)
SIM_SRCS = $(SIM)/sim_board.c
SIM_HDRS = $(SIM)/sim_board.h

ifeq ($(OS),Windows_NT)
  EXE = .exe
  NETLIBS = -lws2_32
  RMBUILD = cmd /C "if exist build rmdir /S /Q build"
else
  EXE =
  NETLIBS =
  RMBUILD = rm -rf build
endif

BINS = build/random_life$(EXE) build/long_run$(EXE) build/e2e_server$(EXE) build/adversary_tests$(EXE)

all: $(BINS)

ci: $(BINS)
	$(PYTHON) run_suite.py ci

nightly: $(BINS)
	$(PYTHON) run_suite.py nightly

build/random_life$(EXE): random_life.c $(CORE_SRCS) $(CORE_HDRS) $(SIM_SRCS) $(SIM_HDRS) Makefile | build
	$(CC) $(WARN) -O2 -I$(CORE)/include random_life.c $(SIM_SRCS) $(CORE_SRCS) -o $@ -lm

build/long_run$(EXE): long_run.c $(CORE_SRCS) $(CORE_HDRS) $(SIM_SRCS) $(SIM_HDRS) Makefile | build
	$(CC) $(WARN) -O2 -I$(CORE)/include long_run.c $(SIM_SRCS) $(CORE_SRCS) -o $@ -lm

build/e2e_server$(EXE): e2e_server.c $(CORE_SRCS) $(CORE_HDRS) $(SIM_SRCS) $(SIM_HDRS) $(APP)/src/link.c $(APP)/include/neu_link.h Makefile | build
	$(CC) $(WARN) -O2 -I$(CORE)/include -I$(APP)/include e2e_server.c $(SIM_SRCS) $(CORE_SRCS) $(APP)/src/link.c -o $@ $(NETLIBS) -lm

build/adversary_tests$(EXE): adversary_tests.c $(CORE_SRCS) $(CORE_HDRS) $(SIM_SRCS) $(SIM_HDRS) $(APP)/include/neu_queue.h Makefile | build
	$(CC) $(WARN) -O2 -I$(CORE)/include adversary_tests.c $(SIM_SRCS) $(CORE_SRCS) -o $@ -lm

build:
	mkdir build

clean:
	$(RMBUILD)

.PHONY: all ci nightly clean
