# Build and run the A0.8 board + ADS1299-6 simulator self-tests.
# Windows UCRT64 toolchain: put C:\msys64\ucrt64\bin first in PATH and run:
#   mingw32-make test

CC      := gcc
CFLAGS  := -std=c11 -Wall -Wextra -Werror -O2
LDFLAGS := -lm

TARGET  := test_sim.exe
SRCS    := sim_board.c test_sim.c
HDRS    := sim_board.h ../../components/neuronic_core/include/neuronic_hal.h

.PHONY: all test clean

all: $(TARGET)

$(TARGET): $(SRCS) $(HDRS)
	$(CC) $(CFLAGS) -o $@ $(SRCS) $(LDFLAGS)

test: $(TARGET)
	./$(TARGET)

clean:
	cmd /C "if exist $(TARGET) del /Q $(TARGET)"
