# How the firmware core works

**Nothing here has run on a board yet.** The core is tested on a PC with a scripted board. Bench use only, never connect electrodes to people or animals.

## Parts

| File in `components/neuronic_core` | Job |
| --- | --- |
| `include/neuronic_hal.h` | the only door to the outside: pins, SPI, edge capture, time. No ESP header anywhere |
| `include/neu_limits.h` | every limit with its source or calculation |
| `include/neu_pins.h` | the only table of GPIO numbers |
| `src/core.c` | states, recordings, 20 ms hold-back, faults, commands |
| `src/sampling.c` | DRDY edges, their checks, the two reads |
| `src/board.c` | SPI transfer with its pauses, identity, writing and reading back registers |
| `src/regs.c` | the guard: list of all register values that may ever be written |
| `src/stream.c` | two queues between the sampling task and the sending task |
| `src/protocol.c`, `src/command.c` | packets in both directions, command lines |

## Two tasks

```text
sampling task (own CPU core)                          sending task
neu_core_line()  neu_core_step()                      neu_stream_read() -> Wi-Fi, USB
        |                                                     ^
        v                                                     |
  hold-back 20 ms --> sample queue (newest is lost if full) --+
  other packets ----> note queue ------------------------------+
```

The sampling task never waits for the sending task. Each queue has one writer and one reader and no lock. A note knows after which sample it belongs, so BEGIN comes before its samples and END after them. The last 14 places of the note queue are kept for BEGIN, CONFIG and END.

## States

```mermaid
stateDiagram-v2
    [*] --> OFF
    OFF --> STARTING: WAKE
    STARTING --> READY: all chips checked, supplies good
    STARTING --> RUNNING: new start by itself after a fault
    READY --> RUNNING: START
    RUNNING --> STOPPING: STOP, SLEEP
    STOPPING --> READY: one more sample, 20.1 ms later
    STOPPING --> OFF: after SLEEP
    READY --> TESTING: SPITEST
    TESTING --> READY: finished, STOP
    READY --> MEASURING: SUPPLY
    MEASURING --> READY
    OFF --> SIM: SIM START
    SIM --> OFF: STOP
    STARTING --> REST: fault that may pass
    RUNNING --> REST: fault that may pass
    REST --> STARTING: after 250 ms, at most 3 times
    REST --> LOCKED: fourth fault
    RUNNING --> LOCKED: fault that needs a person
    STARTING --> LOCKED: fault that needs a person
    LOCKED --> STARTING: WAKE
```

READY, STOPPING, TESTING and MEASURING go to REST or LOCKED in the same way. `SLEEP` leads to OFF from every state. `IF_EN` is high only from STARTING step 2 to the end of STOPPING, TESTING and MEASURING, never in OFF, REST, LOCKED or SIM.

## One sample

1. Wait for one new edge of each fitted chip. Check order, distance to the other chip, and the period against the one measured without SPI at the start.
2. Wait 3 us, read 21 bytes from the base, then 21 bytes from the expansion. `RUN_OK` is checked before each transfer, and the HAL checks its latch again right before the first clock.
3. The last clock must end 3 us before the next edge can come.
4. Check the status words. The bytes are never changed.
5. Hold the sample for 20 ms. If nothing happens in that time it is good and goes into the queue. If a fault happens, it is thrown away and counted.

## Time and memory

- One step of the core comes back after at most about 17 ms, or 20 ms for `SPITEST ID`.
- `neu_core_t` 2.0 KB, `neu_stream_t` 16 KB, each sample in the queue 80 bytes. Nothing is allocated after the start.
- Largest stack frame: 2.6 KB in `neu_stream_read()` (sending task). In the sampling task no function needs more than 0.4 KB. Measured with gcc for a PC, so measure again on the ESP32-S3.

## Tests

In `test_host`, with `C:\msys64\ucrt64\bin` first in `PATH`: `mingw32-make`. About ten seconds with compiling.
