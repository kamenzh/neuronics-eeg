# How the firmware works

**Nothing here has run on a board yet.** The core is tested on a PC with a scripted board, the whole firmware in an emulator with a model of the board. Bench use only, never connect electrodes to people or animals.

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
- Largest stack frame: 2.6 KB in `neu_stream_read()` (sending task). In the sampling task no function needs more than 0.4 KB. Measured with gcc for a PC. The table below has the stacks of the real tasks.

Memory of the ESP32-S3:

| What | Size | Where the number comes from |
| --- | --- | --- |
| Sample queue | 2520 samples = 10.08 s at 250 per second, 202 KB, fixed | `SAMPLE_QUEUE` in `main/sampler.h`, linker |
| Free for everything else at the start | about 144 KB | calculated from the linker map of the release build |
| Free while running, without Wi-Fi | 78 KB, never less than 57 KB. Largest piece 32 KB | emulator |
| Free with Wi-Fi, idle | about 65 KB | **estimate** |
| Free with Wi-Fi under load | about 30 KB | **estimate**, OPEN_POINTS |
| Stack of the sampling task | 6144 bytes, 3292 to 3948 never used | emulator, with the model of the board in place of `hal.c` |
| Stack of the connection task | 7168 bytes, 3292 to 3480 never used | emulator, without the Wi-Fi functions |

The answer to `WIFI STATUS` shows the real values in `health`.

## The ESP32-S3 around the core

| Part | Job |
| --- | --- |
| `bootloader_components/safe_pins`, `main/safe_pins.h` | the safe state of all pins, first thing in the boot loader and again in `app_main` |
| `main/emergency.c` | `IF_EN` and START low before every restart |
| `main/fast_off.S` | the interrupt that switches off when `RUN_OK` falls |
| `main/hal.c` | the HAL: time, edges, SPI, pins |
| `main/sampler.c` | the sampling task, the only one on core 1 |
| `main/connection.c`, `usb.c`, `wifi.c` | everything with the computer, on core 0 |
| `main/store.c` | settings, and the gate in front of the flash |
| `main/self_test.c` | SELFTEST |
| `components/neuronic_app` | queues, one client, traffic patterns, Wi-Fi decisions, texts. Plain C, tested on the PC |
| `main/qemu_board.c`, `qemu_net.c` | only for the emulator: the board model and its network card |

```text
core 1                                              core 0
level 5: RUN_OK fell -> START low, IF_EN low        Wi-Fi, lwIP, USB, timers of ESP-IDF
level 3: capture -> edge queue                      connection task, priority 5
sampling task, priority 23                            lines ---> line queue ---> sampling task
  core step by step, SPI, pins                        requests <- one mailbox <- sampling task
  samples, notes ---> the two queues of the core ---> packets to USB or TCP
```

No queue has a lock. The sampling task never waits for core 0, it only looks. If a line is waiting, it is taken between two steps of the core.

**Time.** The capture timer counts 80 MHz and has 32 bits, so it starts again after 53.7 s. The system timer has 52 bits and counts exactly 16 MHz. Both come from the same crystal. At the start a software capture finds the distance between them. After that each stamp gets its upper bits from the system timer. That is right for an interrupt that comes up to 26 s late.

**Waiting.** `capture_wait` sleeps while more than 2 ms are left, and an edge wakes the task by its interrupt. The last 2 ms it waits with the processor, so short limits are exact. In a recording this leaves some 2 ms of every 4 ms for the idle task. In SPITEST nothing sleeps, so the task pauses for 2 ms every 200 ms. The task watchdog looks at the sampling task, the connection task and both idle tasks. After 5 s without a sign it switches off and restarts.

## What switches off when the software breaks

| What happens | What makes `IF_EN` low | What stays open |
| --- | --- | --- |
| `RUN_OK` falls | level 5 interrupt, then again the level 3 interrupt, then the core | nothing, see DECISIONS 40 |
| exception, `abort`, assert, full stack | `xt_unhandled_exception`, wrapped | some microseconds until the exception comes. A stack that overflows is found by a watchpoint at its end, or at the next task switch |
| interrupt watchdog, cache error | `panicHandler`, wrapped | up to 300 ms, the time of this watchdog |
| a task hangs | task watchdog | up to 5 s. The `RUN_OK` interrupt still works in that time |
| `REBOOT`, `esp_restart` | `esp_restart`, wrapped | nothing |
| supply of the module sags | brown-out interrupt, if it still gets time | the chip resets anyway |
| RTC watchdog, EN pin, power loss, USB reset | no code runs. The reset makes the pins inputs, `R49` pulls `IF_EN` low | nothing: this is done by the hardware |
| software restart | does **not** reset the pins. They keep the low level from the line above until the boot loader sets everything again | the time of the ROM code, some 10 ms: `IF_EN` is held low, not floating |

The panic code of ESP-IDF takes its time to print. Our part runs before it.

## Flash

While the chip writes to its flash, no code from the flash can run. Two safeguards:

1. Nothing writes while a board is on. Every write of ESP-IDF goes through three functions of `esp_partition`. The linker puts a gate in front of them (`store.c`). It is open at the start and while a command that saves something is carried out, and the core allows these commands only in OFF. A refused write is counted and shown.
2. The code of the sampling path, the interrupts, the pins and all switch-off ways is in RAM. `tools/check_ram.py` looks at the finished program in every build, also at the functions they call, and stops the build if one is in the flash. One exception: the functions with which a **task** goes to sleep are in the flash, to save RAM. ESP-IDF stops both cores for all tasks during a write, so no task can call them then.

## While nobody listens

No packet leaves its queue without a connected computer. So the oldest samples of a recording stay, and the first computer gets them. If the queue is full the newest are lost and counted. A packet that was cut by a broken connection is counted in `samples_unsent`.

## Tests

On the PC: in `test_host`, with `C:\msys64\ucrt64\bin` first in `PATH`: `mingw32-make`. About ten seconds with compiling.

`python tools/qemu_session.py --build build/qemu` runs the real program with both cores and FreeRTOS in the emulator: a session over USB, one over TCP with the radio off, and six ways to crash. The emulator has no capture hardware, SPI, pins, radio or working watchdog timers. `hal.c` and `wifi.c` were never executed anywhere. Better not during a build: with all processors busy the emulator falls behind, and fewer samples from the time without radio arrive (2429 to 2480 of 2500 in four runs, the limit is 2400).
