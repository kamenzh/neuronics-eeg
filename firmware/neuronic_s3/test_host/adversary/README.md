# Adversarial test suite for Neuronic A0.8

**Simulation only. Nothing here has run on real hardware. No electrodes on people or animals: the A0.8 boards have no galvanic isolation.**

This suite tests the portable C firmware core (`components/neuronic_core`), the independent board + ADS1299-6 software model (`test_host/sim`), and the PC recorder (`software/neuronic_recorder`) from the outside, using expected behaviour derived from `SPEC.md`, `BENCH.md`, `PROTOCOL.md`, `docs/DECISIONS.md`, and `test_host/sim/MODEL.md`.

## What each part checks

1. **Random life (`random_life.c`)**
   - Runs the real core on the board model with a deterministic 64-bit PRNG (`--seed`, `--runs`, `--steps`, `--verbose`).
   - Exercises 1 or 2 boards, random crystal errors within the allowed range (`+/-40 ppm` host, `+/-50 ppm` board), random `SPI_MISO` decay times, starts near 32-bit tick wraps, every protocol command with valid and invalid arguments, raw random byte fuzzing over `neu_line_feed`, slow and stopped readers, task hold-ups up to 50 ms, and all 21 board-model fault classes (single and 2–3 fault clusters) across all phases (`OFF`, `STARTING`, `READY`, `RUNNING`, `STOPPING`, `TESTING`, `MEASURING`, `REST`, `LOCKED`, `SIM`).
   - External observer checks after every step:
     - Zero board-model rule violations, except clock-off / DRDY-pause violations directly forced by an injected clock-stop, unexpected-DRDY, or missing-chip fault (and `tPOR` during direct `CLK_STOP` while `RUN_OK` stays high).
     - Every emitted good sample matches the exact conversion index, hardware DRDY timestamp, and 21-byte frame of the board model (with the two known ADS1299 checksum-free exceptions of Decision 29: `STALE_DATA` and SPI bit flips outside checked status bits), and synthetic frames match `SYN` + the triangle formula of `PROTOCOL.md`.
     - No good sample lies less than 16.05 ms before the true start of an observable fault (unless `END` sets `ALL_INVALID`).
     - Exact 1:1 `BEGIN`/`END` pairing, `BEGIN` and `CONFIG` before `DATA`, `DATA` before `END`, `read == good + discarded`, `DATA == good - lost`, gap-free `packet_seq`, and monotonic `STATS` counters.
     - Persistent faults drive `IF_EN` low within SPEC-derived limits (`<= 2 ms` for `RUN_OK` faults, `<= 25 ms` for sampling faults), wait at least 250 ms before each automatic restart, stay locked off after at most 3 automatic restarts, and recover cleanly to `READY` on `WAKE` once faults clear.
     - `BIAS` stays off on the expansion always, off on the base unless both `BIAS ARM` and `BIAS ON` succeeded within 30 s with no disallowed command in between, and off after every fault and start.
   - Any failure prints seed, run, step, failure reason, exact reproduction command, and the last 20 events.

2. **24-hour endurance (`long_run.c`)**
   - Two boards, 24 hours of simulated recording split across 4 parallel processes (`--slice 0..3`, 6 hours = `21600 s` each, ~21.6 million samples checked bit-for-bit).
   - Starts at 4 different `initial_ticks` values so every 32-bit time counter wrap is crossed: 32-bit unsigned capture ticks (`2^32`), 31-bit signed ticks (`2^31`), 32-bit microseconds (`2^32 us`), 32-bit milliseconds (`2^32 ms`), and 32-bit board master clock cycles.
   - Runs at the edges of the allowed crystal range (`+/-40 ppm` host, `+/-50 ppm` board, `+/-90 ppm` combined) with a smooth 20 ppm drift over the first hour.
   - Verifies every sample index, `neu_extend32`, period, skew, status bytes, all 12 channel codes, `packet_seq`, `END` sums, and zero board-model violations.

3. **Mutation check (`mutate.py`)**
   - Automatically injects single-site mutations across all 7 files of `components/neuronic_core/src/` (comparisons flipped or off-by-one, `&&`/`||` swapped, constants changed, `if` guards forced true/false, statement calls removed), selected deterministically by `--seed`.
   - Compiles only the mutated `.c` file against precompiled object files in a temporary directory (never modifies tracked files) and runs the full existing host suite (`fast`, `stack`, UBSan `checked`) plus `adversary_tests` and `random_life` with per-test timeouts and at most 4 workers in parallel.

4. **End-to-end TCP (`e2e_server.c` + `test_e2e.py`)**
   - `e2e_server` runs the real C core and board model on an OS-assigned localhost TCP port (`127.0.0.1:0`), faster than real time (`25x`–`30x`), logging exact ground truth for every produced/sent/dropped sample and packet.
   - `test_e2e.py` connects the real `neuronic_recorder record`, survives a mid-recording TCP cut and automatic reconnect plus a transient supply fault with automatic restart (`epoch 0` -> `epoch 1`), verifies every row of every `samples.csv` bit-for-bit against model truth, verifies every `gaps.csv` entry matches the exact lost samples and packets, and verifies `neuronic_recorder replay` reproduces all files byte for byte.
   - Runs guided `neuronic_recorder bench C3` with scripted answers and verifies that `report.json` and `report.md` mark all checks and the verdict as `SIMULATED`.
   - `test_bench_real_core.py` runs every bench step from C3 to G10 against the same server, with faults, power cycles and the real Wi-Fi pattern code (`neuronic_app/src/link.c`). Some steps also run with every packet arriving on its own, as over real Wi-Fi. The first version of the bench program failed here in C5.1: it looked for the registers before the firmware had sent them, and the simulator of the PC program hid that.

5. **Targeted tests (`adversary_tests.c` + `test_recorder_adversary.py`)**
   - Five tests showed real mistakes when they were written, all repaired since: `STOP` after a held-up task or a dead clock ended a recording as clean (2, core), `sim_board_clear_faults()` left supply and clock dead (board model), `bench C3` without the BEGIN packet and `bench E7` with one sample crashed (PC program).
   - The native executable runs 28 targeted tests covering register gain/fallback contracts, command parser and line-length boundaries, stream/protocol boundaries, `SPITEST` pattern writes, `STATS` counters/maxima, HAL-level `CS`/`START`/`RUN_OK` edge cases, and exact period-limit boundaries.

## How to run

On Windows, put the MSYS2 UCRT64 `bin` folder first in `PATH` and run from `firmware/neuronic_s3/test_host/adversary/`:

```powershell
# Pull request suite
mingw32-make ci

# Nightly set (>1,000,000 random steps, 24h endurance, e2e, 350-mutant check)
mingw32-make nightly
```

On Linux/macOS, use `make ci` and `make nightly`. Both commands return exit code `0` only if every part passes.

Individual tools:

```powershell
./build/adversary_tests.exe
./build/random_life.exe --seed 20261224 --runs 40 --steps 5000 --verbose
./build/long_run.exe --slice 0 --seconds 21600
python -m pytest -v test_e2e.py test_recorder_adversary.py test_bench_real_core.py
python mutate.py --seed 20261224 --count 350 --jobs 4
```

## What no test here can show

- Real analog performance, noise floor, CMRR, PGA headroom, BIAS loop stability, or 50 Hz rejection (requires real A0.8 hardware and `BENCH.md` Test G).
- Supply switch `U23` soft-start/interruption overshoots, reverse voltages across `U2`/`U3`, or supervisor analog thresholds (`BENCH.md` Tests A, B, D, C5).
- Real ESP32-S3 peripherals: GPIO preload glitch-freedom, MCPWM capture glitch filters and timing resolution, SPI mode-1/mode-0 half-clock sampling margins, Wi-Fi RF interference, NVS/flash blocking, watchdog timing, and USB Serial/JTAG mechanical lockout.
- Multi-threaded lock-free race conditions in `neu_stream_t` under weak memory ordering on dual-core Xtensa (e.g. `stream.c:107` concurrent note/sample interleaving).
- Real safety on a person or animal: the boards have no galvanic isolation and remain bench-only regardless of software test results.

## Checking the mutations that survive

`make ci` keeps the sample in `build/mutations-sample.json`. `make nightly` writes `build/mutations-full.json`. The fixed-seed CI sample allows at most 2 undetected changes out of 35 selected. The full run allows at most 12 out of 350. Review those statements for observable differences. Some changes are equivalent over the valid input range. A mutant that fails to compile gives no information about detection.

To replay the survivors after changing **only the tests**, keep the same core, count, seed and Python version.

```sh
python mutate.py --count 350 --seed 20261224 --jobs 4 --survivors-from build/mutations-full.json
```

### Local reference run, 27 December 2026

On Linux with GCC 15 and seed `20261224`, the full run selected 350 changes in the seven portable core sources. Of these, 35 failed to compile. The suite detected 307 of the 315 that compiled (97.5%). The eight remaining changes were reviewed against the current code.

| Mutation IDs | Why the tests saw no change |
| --- | --- |
| 22 | The lead-off byte is overwritten before its first use. |
| 144 | A packet with only the DATA header also fails the count or total-length check. |
| 223, 321 | Choosing the other operand on a tie returns the same value. |
| 233 | The later allowed-pair check still rejects `BIAS ARM 7`. |
| 277 | A zero return has already ended the loop. |
| 307 | The additional low bit is already set by `NEU_EDGE_DRDY1_FALL`. |
| 326 | For the fixed rate of 250, both candidate shifts produce a zero high byte. |

These observations apply to these source files, rate and constants. Review the actual JSON again after a core change. The run also covered 1.1 million randomized steps and four six-hour simulated intervals. This is software evidence only. The timing, power and radio checks in [HARDWARE_ONLY.md](../../docs/HARDWARE_ONLY.md) remain open.
