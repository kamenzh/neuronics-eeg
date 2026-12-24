# Adversarial test suite for Neuronic A0.8

**Simulation only. Nothing here has run on real hardware. No electrodes on people or animals: the A0.8 boards have no galvanic isolation.**

This suite tests the portable C firmware core (`components/neuronic_core`), the independent board + ADS1299-6 software model (`test_host/sim`), and the PC recorder (`software/neuronic_recorder`) from the outside, using expected behaviour derived from `SPEC.md`, `BENCH.md`, `PROTOCOL.md`, `docs/DECISIONS.md`, and `test_host/sim/MODEL.md`.

## What each part checks

1. **Random life (`random_life.c`)**
   - Runs the real core on the board model with a deterministic 64-bit PRNG (`--seed`, `--runs`, `--steps`, `--verbose`, `--strict`).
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

5. **Targeted tests and expected failures (`adversary_tests.c` + `test_recorder_adversary.py`)**
   - Reproduces known unfixed mistakes as expected failures (`XFAIL`; run `adversary_tests --strict` to fail while unfixed):
     - `xfail_sim_clear_faults_leaves_supply_and_clock_dead` (`test_host/sim/sim_board.c:2414`)
     - `xfail_core_stop_after_clk_stop_and_stall_silent_clean_end` (`components/neuronic_core/src/core.c`, `sampling.c:55`)
     - `xfail_core_stop_after_healthy_25ms_stall_drops_samples_silently` (`components/neuronic_core/src/core.c`, `sampling.c:55`)
     - `test_xfail_bench_start_c3_crashes_when_begin_packet_lost` (`software/neuronic_recorder/bench.py:275`)
     - `test_xfail_bench_e7_divides_by_zero_on_single_sample` (`software/neuronic_recorder/bench.py:600`)
   - Adds 17 targeted adversarial tests covering register gain/fallback contracts, command parser and line-length boundaries, stream/protocol boundaries, `SPITEST` pattern writes, `STATS` counters/maxima, HAL-level `CS`/`START`/`RUN_OK` edge cases, and exact period-limit boundaries.

## How to run

On Windows, put the MSYS2 UCRT64 `bin` folder first in `PATH` and run from `firmware/neuronic_s3/test_host/adversary/`:

```powershell
# CI set (under 2 minutes)
mingw32-make ci

# Nightly set (>1,000,000 random steps, 24h endurance, e2e, 350-mutant check)
mingw32-make nightly
```

On Linux/macOS, use `make ci` and `make nightly`. Both commands return exit code `0` only if every part passes (with the documented known mistakes marked as expected failures).

Individual tools:

```powershell
./build/adversary_tests.exe                 # or --strict
./build/random_life.exe --seed 20261224 --runs 40 --steps 5000 --verbose
./build/long_run.exe --slice 0 --seconds 21600
python -m pytest -v test_e2e.py test_recorder_adversary.py
python mutate.py --seed 20261224 --count 350 --jobs 4
```

## What no test here can show

- Real analog performance, noise floor, CMRR, PGA headroom, BIAS loop stability, or 50 Hz rejection (requires real A0.8 hardware and `BENCH.md` Test G).
- Supply switch `U23` soft-start/interruption overshoots, reverse voltages across `U2`/`U3`, or supervisor analog thresholds (`BENCH.md` Tests A, B, D, C5).
- Real ESP32-S3 peripherals: GPIO preload glitch-freedom, MCPWM capture glitch filters and timing resolution, SPI mode-1/mode-0 half-clock sampling margins, Wi-Fi RF interference, NVS/flash blocking, watchdog timing, and USB Serial/JTAG mechanical lockout.
- Multi-threaded lock-free race conditions in `neu_stream_t` under weak memory ordering on dual-core Xtensa (e.g. `stream.c:107` concurrent note/sample interleaving).
- Real safety on a person or animal: the boards have no galvanic isolation and remain bench-only regardless of software test results.
