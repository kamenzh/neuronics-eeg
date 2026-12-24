# Where each requirement is done and tested

**Nothing here has run on a board yet.** "Test" is the name for `build/fast.exe <name>` in `test_host`. "Emulator" is `tools/qemu_session.py`. "Bench" means: only the real board can show it. **PC** = PC program, **Other** = other delivery. Numbers from `SPEC.md`.

| No. | Core | Where | Test |
| --- | --- | --- | --- |
| P1 | yes | `neu_pins.h` | `regs`: against `wiring_table.csv` |
| P2 | yes | Only the pins of `neu_pins.h` are touched. `sdkconfig.defaults`: UART0 console off, PSRAM off. LED never used | read in the configuration |
| P3 | yes | `neu_pins_all_safe()` in `safe_pins.h`: in the boot loader hook, in `app_main`, in `neu_hal_boot()`. Core: `neu_pins_off()` | `start`, SELFTEST `pins_safe`. On pins: bench |
| P4 | yes | `neu_pins_off()`, step PINS in `core.c`. START goes low just before `IF_EN`, because it only stops conversions | all tests: the scripted board counts broken rules |
| P5 | yes | `emergency.c`, table in ARCHITECTURE. Reset reason in HELLO | emulator session `crash`: six ways, each shows that its switch-off ran before the restart. Brown-out: bench |
| S1 | yes | `starting()` in `core.c` | `start`, `no_board` |
| S2 | yes | `neu_identify()` | `identity`, `stack` (open `SPI_MISO`) |
| S3 | yes | `transfer()` in `board.c`, last look in `transfer()` of `hal.c` | `run_ok_everywhere`. The HAL: read, bench |
| S4 | yes | `neu_register_allowed()`, the only way to write | `regs`, `identity`: every register, every value, both chips |
| S5 | yes | `starting()`, `start_recording()` | `start`, `identity` |
| A1 | yes | `NEU_SPI_HZ`, no command for it. `spi_start()` in `hal.c` | `command`, SELFTEST `spi_inside_chip` measures the time of 208 bits |
| A2 | yes | `capture_start()`, `captured_ticks()` in `hal.c`, `neu_extend32()` | `time`: overflow and late interrupt. SELFTEST `capture` |
| A3 | yes | `neu_take_edges()`, `neu_take_sample()` | `disturbances`, `slow_task` |
| A4 | yes | `check_edge()`, `quiet_edge()` | `disturbances` (-90, 0, +90 ppm, drift, one false clock per period), `recording`, `stack` |
| A5 | yes | `transfer()`, `neu_take_sample()` | all tests: rules in the scripted board |
| A6 | yes | `check_status()` | `recording`, `disturbances` |
| A6b | yes | `neu_identify()`, `check_status()`, `hold()` | `identity`, `disturbances` |
| A7 | yes | `hold()`, `release()`, `end_recording()` | `disturbances`, `run_ok_everywhere`, `restarts` |
| A8 | yes | Two queues, two loss counters. Core 1, priority 23 (`sampler.c`), RAM (`linker.lf`), flash gate (`store.c`) | `stream`, `limits`, `slow_task`, `edges`, `tools/check_ram.py` in every build |
| A9 | yes | 64-bit time, counters stop at their maximum | `limits`, `protocol` (30 days) |
| F1 | yes | `fast_off.S`, again in `capture_isr()`. Mark and end of the recording in the core | `run_ok_everywhere`, `restarts`. The interrupt code runs in the emulator, inside a critical section. The time: bench |
| F2 | yes | `handle_fault()` | `restarts`, `no_board` |
| F3 | yes | Every wait in the core and in `hal.c` has a limit. Task watchdog 5 s with restart | `no_board`, `run_ok_everywhere`, emulator `crash` (WATCHDOG, BREAK): what runs after a watchdog has fired. The watchdog timers themselves: only on the chip |
| B1 | yes | `BIAS` commands, guard | `bias`, `identity` |
| B2 | yes | `testing()`, `test_id()`, `spi_transfer()` in `hal.c` for the falling edge | `bench`. The falling edge itself: bench C4.2 |
| B3 | yes | `neu_register_image()` | `bench`, `regs` |
| B4 | yes | `self_test.c`, `neu_hal_self_test()` | emulator, there most lines are NOT TESTED |
| B5 | yes | `simulating()` | `sim`, emulator over USB and TCP |
| C1 | yes | `wifi.c`, `net.c`, `store.c`. Commands USB only | `commands`, `net`, `texts`. The radio itself: bench |
| C2 | yes | `connection.c`, `link.c` | `client`, `limits`, emulator `tcp`: second client, broken connection |
| C3 | yes | `command.c`, `neu_core_line()` | `command`, `commands` |
| C4 | yes | `link.c` (patterns), `connection.c` | `pattern`, emulator `tcp` |
| C4b | yes | `run_pattern()` in `connection.c`, full queue keeps the oldest samples | `limits`, `pattern`, emulator `tcp`: 10 s without radio, connected again after a minute |
| C4c | yes | Counters in STATS and END | `limits` |
| C5 | yes | `PROTOCOL.md`, `protocol.c` | `protocol`, golden files |
| R1 to R4 | PC | | |
| T1 | Other | | |
| Q1 | yes | No warnings, all memory for sampling is static. Margins: `WIFI STATUS`, SELFTEST | build, emulator. With Wi-Fi: bench |
| Q2 | yes | `tools/build_info.cmake`, `sdkconfig.defaults`, `sdkconfig.debug` | `start`, `limits`, emulator reads HELLO |
| Q3 | yes | all pages | read |

Parts of SPEC section 3 that are **not** done here, on purpose: the full simulator, random tests with a printed seed, 24 hours of simulated time, and fault injection by another author. The longest run here is one simulated hour.
