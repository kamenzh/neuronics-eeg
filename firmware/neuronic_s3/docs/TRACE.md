# Where each requirement is done and tested

**Nothing here has run on a board yet.** "Test" is the name for `build/fast.exe <name>` in `test_host`. **Next** = ESP32-S3 part, **PC** = PC program, **Other** = other delivery. Numbers from `SPEC.md`.

| No. | Core | Where | Test |
| --- | --- | --- | --- |
| P1 | yes | `neu_pins.h` | `regs`: against `wiring_table.csv` |
| P2 | Next | | |
| P3 | part | Core sets the safe levels again, one pin per write: `neu_pins_off()`. Order after reset, drive, pulls and filters: **Next** | `start` |
| P4 | yes | `neu_pins_off()`, step PINS in `core.c`. START goes low just before `IF_EN`, because it only stops conversions | all tests: the scripted board counts broken rules |
| P5 | part | `neu_core_emergency_off()`, reset reason in HELLO. Panic, brown-out, watchdog: **Next** | `start`. `neu_core_emergency_off()` uses the same function as every fault |
| S1 | yes | `starting()` in `core.c` | `start`, `no_board` |
| S2 | yes | `neu_identify()` | `identity`, `stack` (open `SPI_MISO`) |
| S3 | yes | `transfer()` in `board.c`, last look in the HAL (**Next**) | `run_ok_everywhere` |
| S4 | yes | `neu_register_allowed()`, the only way to write | `regs`, `identity`: every register, every value, both chips |
| S5 | yes | `starting()`, `start_recording()` | `start`, `identity` |
| A1 | yes | `NEU_SPI_HZ`, no command for it. Clock setting: **Next** | `command` |
| A2 | Next | Core only uses the time stamps of the HAL | |
| A3 | yes | `neu_take_edges()`, `neu_take_sample()` | `disturbances`, `slow_task` |
| A4 | yes | `check_edge()`, `quiet_edge()` | `disturbances` (-90, 0, +90 ppm, drift, one false clock per period), `recording`, `stack` |
| A5 | yes | `transfer()`, `neu_take_sample()` | all tests: rules in the scripted board |
| A6 | yes | `check_status()` | `recording`, `disturbances` |
| A6b | yes | `neu_identify()`, `check_status()`, `hold()` | `identity`, `disturbances` |
| A7 | yes | `hold()`, `release()`, `end_recording()` | `disturbances`, `run_ok_everywhere`, `restarts` |
| A8 | part | Two queues, two loss counters. CPU core, priority, RAM: **Next** | `stream`, `limits`, `slow_task` |
| A9 | yes | 64-bit time, counters stop at their maximum | `limits`, `protocol` (30 days) |
| F1 | part | Mark and end of the recording. Interrupt and its worst case: **Next** | `run_ok_everywhere`, `restarts` |
| F2 | yes | `handle_fault()` | `restarts`, `no_board` |
| F3 | part | Every wait in the core has a limit. Watchdog: **Next** | `no_board`, `run_ok_everywhere` |
| B1 | yes | `BIAS` commands, guard | `bias`, `identity` |
| B2 | yes | `testing()`, `test_id()`. Falling edge in the HAL: **Next** | `bench` |
| B3 | yes | `neu_register_image()` | `bench`, `regs` |
| B4 | Next | Command is checked and passed on | `commands` |
| B5 | yes | `simulating()` | `sim` |
| C1 | Next | Commands are checked, USB only | `commands` |
| C2 | part | A stopped reader never disturbs the sampling. Clients: **Next** | `limits` |
| C3 | yes | `command.c`, `neu_core_line()` | `command`, `commands` |
| C4 | Next | Command is checked and passed on | `command` |
| C4b | part | Full queue keeps the oldest samples, `queue_seconds`, APP described. Radio: **Next** | `limits` |
| C4c | yes | Counters in STATS and END | `limits` |
| C5 | yes | `PROTOCOL.md`, `protocol.c` | `protocol`, golden files |
| R1 to R4 | PC | | |
| T1 | Other | | |
| Q1 | part | No warnings, no allocation. Margins on the chip: **Next** | build |
| Q2 | part | Strings and build flag in HELLO. Filled in: **Next** | `start`, `limits` |
| Q3 | yes | all pages | read |

Parts of SPEC section 3 that are **not** done here, on purpose: the full simulator, random tests with a printed seed, 24 hours of simulated time, and fault injection by another author. The longest run here is one simulated hour.
