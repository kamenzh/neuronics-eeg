# Neuronic A0.8 (RC3.1) Board & ADS1299-6 Software Model

**Bench-only software model. Neither this model nor the firmware has run on real A0.8 hardware yet. Electrodes stay off people and animals: the boards have no galvanic isolation.**

This directory implements a deterministic C11 software model of the Neuronic A0.8 (RC3.1) EEG base board and optional expansion board (one or two TI ADS1299-6 ADCs) behind the `neu_hal_t` boundary ([neuronic_hal.h](../../components/neuronic_core/include/neuronic_hal.h)). It was written independently from the A0.8 contract documents and TI data sheet SBAS499C so that firmware can be tested before hardware exists.

## Build and run (Windows UCRT64)

Put `C:\msys64\ucrt64\bin` first in `PATH` and run:

```powershell
$env:PATH = "C:\msys64\ucrt64\bin;" + $env:PATH
mingw32-make test
```

Compiles `sim_board.c` and `test_sim.c` with `gcc -std=c11 -Wall -Wextra -Werror -O2 -lm` and executes `./test_sim.exe`.

## 1. What is modelled (with sources)

### Timebase and clocks
- **80 MHz controller capture clock (`NEU_TICKS_PER_US = 80`)** in 64-bit ticks (`uint64_t`), with no wall-clock waiting (`neuronic_hal.h`, `SPEC.md` A2/A9).
- **2.048 MHz board master clock (`Y1`)** (`tCLK = 488.28125 ns`; SBAS499C Sec. 7.3 p. 8, `BENCH.md` Test B).
- **Independent ppm drift** (`host_clk_ppm`, `board_clk_ppm`) using an exact integer rational phase accumulator `f_board / f_host = (16 * (1e6 + board_ppm)) / (625 * (1e6 + host_ppm))` with zero cumulative rounding drift over 30+ simulated days and across 32-bit tick wraps.
- **1 MHz SPI mode 1** (`CPOL = 0, CPHA = 1`, `80 ticks/bit`, `640 ticks/byte`; SBAS499C Sec. 7.7 p. 12, `BENCH.md` C4, `SPI_TIMING.md`, `SPEC.md` A1). Both sampling points (`NEU_SAMPLE_FALLING_EDGE`, `NEU_SAMPLE_HALF_CLOCK_LATER`) succeed at 1 MHz (`BENCH.md` C4.2, `SPI_TIMING.md`).

### One or two TI ADS1299-6 ADCs
- **All 24 registers (`0x00`..`0x17`)** with reset values, read-only enforcement (`ID`, `LOFF_STATP`, `LOFF_STATN`, `CONFIG3.BIAS_STAT`), and GPIO input/output rules (SBAS499C Sec. 9.3.2.3 p. 27, Sec. 9.6 Table 11 p. 44, Tables 12–28 pp. 45–60).
- **All 10 SPI commands**: `WAKEUP (0x02)`, `STANDBY (0x04)`, `RESET (0x06)`, `START (0x08)`, `STOP (0x0A)`, `RDATAC (0x10)`, `SDATAC (0x11)`, `RDATA (0x12)`, `RREG (0x20|r)`, `WREG (0x40|r)` (SBAS499C Sec. 9.5.3 Table 10 p. 40).
- **Command decode & busy windows**: `tSDECODE = 4 tCLK` between commands (Sec. 9.5.3.1 p. 40), `18 tCLK` reset initialization (Sec. 9.4.2 p. 35, Sec. 9.5.3.4 p. 41), `31.25 us` (`64 tCLK`) standby wake-up (Sec. 7.5 p. 10), `STANDBY` rejecting commands other than `WAKEUP` (Sec. 9.5.3.3 p. 40).
- **RDATAC / SDATAC / RDATA rules**: `RDATAC` active after power-up and reset (Sec. 9.5.3.7 p. 41); `RREG` and `WREG` ignored while in `RDATAC` (Table 10 fn 1 p. 40, Sec. 9.5.3.7 p. 41, Fig. 67 p. 62); `RDATAC` mid-read shift-register overwrite when `DRDY` fires during a read ("data changing while it is read", Fig. 46 p. 41); `RDATA` overlap-safe snapshot across `DRDY` (Sec. 9.4.4.1 p. 35, Sec. 9.5.3.9 p. 42); `DAISY_EN = 0` (`CONFIG1 = 0x96`) shifting `DAISY_IN = 0` beyond 21 bytes vs `DAISY_EN = 1` multiple readback (Sec. 9.4.4.2 p. 36, Table 13 p. 46).
- **Power-down, `tPOR`, `VCAP1` wait, and internal reference**: `PWDN_N` low powers down chip and discharges `VCAP1` (Sec. 9.4.3 p. 35); power-up requires both `tPOR = 2^18 tCLK` (128 ms while `CLK` runs; Sec. 11.1 Table 30 p. 70) and `VCAP1 >= 1.1 V` (default `9.7 s`; `BENCH.md` C3.3, Fig. 67 p. 62); internal `VREF = 4.5 V` settles in `150 ms` after `CONFIG3.PD_REFBUF = 1` (Sec. 7.5 p. 10).
- **Conversion and DRDY timing**: `tSETTLE = 4 * tDR + 9 tCLK` (`32777 tCLK` = `16.004 ms` at 250 SPS; Table 7 p. 35, `BENCH.md` C3.8); continuous period `tDR = 8192 tCLK` (`4.000 ms` at 250 SPS; Table 13 p. 46) and all other DR rates (`000`..`110`); single-shot mode (`CONFIG4.SINGLE_SHOT`, Sec. 9.4.6 p. 37); `STOP`/`START` low completing in-progress conversion and `tSDSU = 16 tCLK` (Sec. 9.4.5 Table 8 p. 37); `DRDY` forced HIGH on first SCLK falling edge regardless of `CS` (Sec. 9.4.4.1 p. 35, Sec. 9.5.2.1 p. 38); unread `DRDY` pulsing HIGH for `tUPDATE = 4 tCLK` before next falling edge (Sec. 9.4.1.1 Fig. 40 p. 34); `CONFIG1` change resetting the digital filter (Sec. 9.4.2 p. 35).
- **21-byte frame format**: 24-bit MSB-first status (`1100` + `LOFF_STATP` + `LOFF_STATN` + `GPIOD[4:1]`, where `GPIO4:3` = slot code `01`/`10`, `GPIO2` = own board `PG_LOCAL`, `GPIO1` = `MARK` via `U14`/`R76`/`R37`; healthy base = `0xC00007` / `GPIO 0x7F`, healthy expansion = `0xC0000B` / `GPIO 0xBF`; Sec. 9.4.4.2 p. 36, `interface-a08.json`, `BENCH.md` C3.5, `SPEC.md` A6b) + six 24-bit MSB-first signed two's complement channels (`1 LSB = (VREF / Gain) / 2^23`, clipped to `[-8388608, +8388607]`; Sec. 9.5.1 Eq. 8 & Table 9 p. 38); powered-down channels output `0x000000` (Sec. 9.4.4.2 p. 36).

### Board logic (A0.8 RC3.1)
- **Buffers `U4`, `U5`, `U7` and pull resistors**: while `IF_EN` is low, chips see `CS1=1` (`R30`), `CS2=1` (`R130`), `RESET=0` (`R31`), `PWDN=0` (`R32`), `START=0` (`R33`), `SCLK=0` (`R34`), `MOSI=0` (`R35`); host sees `RUN_OK=0` (`R124` + host pull-down), `DRDY1=0`, `DRDY2=0`, `MISO=0` (`wiring_table.csv`, `HARNESS.md` Sec. 8, `interface-a08.json`).
- **ADC `GPIO2` (`PG_LOCAL`) and `GPIO1` (`MARK`) live wiring (`SPEC.md` A6b, RC3.1 netlist)**:
  - `GPIO2` (pin 44) connects via `R85` (1 kohm) to its own board's `PG_LOCAL` (`TP8`, pull-up `R87`): `1` while supplies are good, `0` immediately when that board's `TP8` is pulled low.
  - `GPIO1` (pin 42) connects via `R76` (1 kohm) to buffer `U14` with `R37` (36 kohm) pulldown; `J17` is not fitted, so the common `MARK` bus (`J18` pin 12) rests HIGH while good. `U14` is enabled only while that board's `MODULE_OK` (`TP9`) is high; when `U14` turns off, `R37` pulls `GPIO1` low.
  - **What a reader can still see during a `TP8` / `MODULE_OK` fault**: When `TP8` drops at `t_fault`, `GPIO2` and `GPIO1` update immediately (`F2` base `TP8` low -> base `0100`, expansion stays `1011`; `F1` expansion `TP8` low -> expansion `1000`, base `0110` because base `TP8` stays high while base `MODULE_OK` drops). If a conversion completes in the `1..5 us` window before `Y1` stops (`BENCH.md` C6/F1/F2), the ADC latches those new `GPIO2`/`GPIO1` bits into its internal status word (`latest_frame`). Over SPI at 1 MHz, however, status byte 2 (which carries `GPIOD[4:1]`) is not clocked out until `16..24 us`, whereas a working interlock drops `MODULE_OK` immediately (disabling local drive `U15`/`U16`/`U17` on the faulted board) and drops `RUN_OK` within `<= 10 us` (forcing `IF_EN` low and aborting SPI). Therefore a host reader only sees `GPIO2 = 0` over SPI when the `RUN_OK` interlock itself is broken (`SIM_FAULT_GPIO2_PG_LOW`, where `RUN_OK` and `Y1` stay up), and sees `GPIO1 = 0` over SPI when the marker line is pulled low (`SIM_FAULT_MARKER_LOW`) without a supply fault.
- **Power-good interlock (`TP8` `PG_LOCAL`, `TP9` `MODULE_OK`, `U10` stretcher, `Y1` master clock)**:
  - Expansion `TP8` low drops **both** `TP9`, stops `Y1` within `<= 5 us` (default `1 us`), drops `RUN_OK` within `<= 10 us` (default `2 us`) (`BENCH.md` F1).
  - Base `TP8` low drops **only base** `TP9` (expansion `TP9` stays high), stops `Y1` within `<= 5 us`, drops `RUN_OK` within `<= 10 us` (`BENCH.md` C6, F2).
  - Recovery holds `RUN_OK` low for `U10`'s release delay (default `20 ms`, within `12..28 ms`; `interface-a08.json`).
- **HAL `RUN_OK` fault latch**: falling `HOST_RUN_OK` while `IF_EN` is high immediately latches `fault_latched` with exact 80 MHz tick, pushes `NEU_EDGE_RUN_OK_FALL` (if armed), forces `START` and `IF_EN` low, and refuses `IF_EN` high until `fault_clear()` (`neuronic_hal.h`, `SPEC.md` F1).
- **CS-gated MISO (`U15`) and optional second board**: 1-board SOLO (`has_expansion = false`, `R112` holds `DRDY2` low, nobody drives `SPI_MISO` while CS2 is low: it keeps the last level of the base for `miso_decay_us`, then `0x00`) or 2-board STACK (`has_expansion = true`).

### Known input signals and internal monitors
- **Normal inputs (`MUX = 000`)**: per-channel deterministic `DC + A * sin(2*pi*f*t + phi)` or exact integer ramp `base + step * sample_idx` (`sim_expected_channel_code()` computes every expected 24-bit code).
- **Shorted (`MUX = 001`)**: `0x000000` (Sec. 9.3.1.1.1 p. 21).
- **Supply monitor (`MUX = 011`)**: `0.5 * (AVDD + AVSS)` on CH1/2/5/6, `DVDD / 4` on CH3/4 (Sec. 9.3.1.1.4 p. 21, `BENCH.md` E3).
- **Temperature sensor (`MUX = 100`)**: `V = 0.1453 + 0.000490 * (T - 25.0)` V (Sec. 9.3.1.1.3 Eq. 3 p. 21).
- **Internal test signal (`MUX = 101`)**: `CONFIG2` `INT_CAL`, `CAL_AMP` (`1x` or `2x` of `VREF / 2400`), `CAL_FREQ` (`fCLK / 2^21`, `fCLK / 2^20`, or DC `-amp`; Sec. 9.3.1.1.2 p. 21, Table 14 p. 47).

### Fault injection (schedulable at any 80 MHz tick)
All 17 fault classes: `RUN_OK` fall (base `TP8`, expansion `TP8`, open `RUN_OK` wire) and bounce; master clock stop, +1 pulse, -1 pulse; `DRDY` missing, doubled, late, skewed between chips; stale repeated data; wrong `ID`; wrong slot code; missing chip; stuck `MISO` (`0x00`/`0xFF`); single-bit flip; lost capture events & FIFO overflow; SPI errors (`NEU_HAL_ERR_SPI`, `NEU_HAL_ERR_TIMEOUT`); broken-interlock `GPIO2` (`PG_LOCAL`) low on one/both boards while `RUN_OK` stays high (`SIM_FAULT_GPIO2_PG_LOW`); marker line (`GPIO1`) pulled low on both boards or on one board (`SIM_FAULT_MARKER_LOW`).

### Rule checker
Records exact tick, chip, violation code, register/value, and reason for: SPI while `IF_EN` low or master clock off; pause violations (`< 3 us` SCLK-to-CS-high, `< 2 us` CS-high same chip, `< 1 us` between chips, `< 3 us` silence before/after/overlapping `DRDY`); both `CS` low; oversized SPI/frame/register transfers; read-only/reserved/forbidden register writes; `IF_EN` raised with unsafe pin preload or latched fault; reset before `VCAP1`/`tPOR` ready, short `< 10 us` reset pulse, short `< 50 us` post-reset wait; enabling BIAS on expansion, lead-off on either chip, or channel 7/8; configuring any of `GPIO1`..`GPIO4` as an output (`SIM_VIOL_GPIO_OUTPUT`, `SPEC.md` A6b); `tSDECODE`/standby command violations.

## 2. What is NOT modelled

- Analog noise, input bias current, CMRR, PSRR, PGA common-mode headroom/slew, external RC anti-aliasing filter, and sinc3 step-response transient on mid-conversion input changes (verified in `BENCH.md` Test G).
- Supply switch `U23` soft-start/interruption overshoots, reverse voltages across `U2`/`U3`, and supervisor threshold analog margins (`BENCH.md` Tests A, B, D, C5).
- BIAS closed-loop analog stability, overshoot, and 50 Hz common-mode rejection (`BENCH.md` Tests G5–G10).
- SPI/ribbon signal integrity, reflection step-back at `TP17`, and ESP32-S3 IO pad propagation delays (`SPI_TIMING.md`, `BENCH.md` C4).
- ESP32-S3 hardware peripherals (MCPWM capture glitch filters, GPIO drive strength, Wi-Fi, USB guard) (`HARNESS.md` Sec. 6 & 9, `SPEC.md` Sec. 4).
- Bit-level intra-byte timing within a single 8-us SPI byte when `DRDY` falls mid-byte (handled at byte boundaries for DOUT / `shift_reg` parallel reload and at the 1st SCLK falling edge for `DRDY` clearing).

## 3. Open points, datasheet/contract discrepancies, and assumptions

1. **`CH7SET` / `CH8SET` (`0x0B`, `0x0C`) on ADS1299-6**:
   - *Discrepancy*: SBAS499C Table 11 (p. 44) lists `61h` in the default column for `CH7SET`/`CH8SET`, while Table 11 footnote 2 (p. 44) states *"Register or bit only available in the ADS1299. Register bits set to 0h or 00h in the ADS1299-4 and ADS1299-6."* Meanwhile `interface-a08.json` and `SPEC.md` S4 state *"Never enable CH7SET or CH8SET (IN7/IN8 tied to AVDD on -6)."*
   - *Assumption*: `CH7SET` and `CH8SET` reset to `0x00` per Table 11 footnote 2, remain readable/writable in the register array (so firmware writing `0x81` to explicitly power them down passes read-back), and the rule checker flags any write with `PDn == 0` (bit 7 = 0, including `0x00` or `0x61`) as `SIM_VIOL_CH78_ENABLED`, while allowing writes with `PDn == 1` (e.g. `0x81`, `0x80`).
2. **`CHnSET` reset value (`0x61` vs `0x60`)**:
   - *Discrepancy*: SBAS499C Table 11 (p. 44), Section 9.6.1.6 title (p. 50), and Table 17 (p. 50) all state reset = `61h` (`MUX = 001` shorted), whereas Figure 55 (p. 50) shows `MUXn[2:0]` reset `0h`.
   - *Assumption*: Reset value is `0x61` for `CH1SET`..`CH6SET`.
3. **`CONFIG1.DAISY_EN` polarity (`0x96`)**:
   - *Discrepancy*: `SPEC.md` Sec. 3.2 says *"daisy-chain off"* while `interface-a08.json`, `BENCH.md` C3.6, and `SPEC.md` S4 mandate `CONFIG1 = 0x96` (`DAISY_EN = 0`). In SBAS499C Table 13 (p. 46), `DAISY_EN` is active-low: `0 = Daisy-chain mode` and `1 = Multiple readback mode` (Sec. 9.4.4.2 p. 36).
   - *Assumption*: The rule checker enforces `CONFIG1 == 0x96` per the A0.8 contract. Because `DAISY_IN` is tied to `DGND` on A0.8 (Sec. 10.1.1 p. 61), clocking more than 21 bytes with `CONFIG1 = 0x96` shifts out `0x00` (and triggers `SIM_VIOL_SPI_TOO_LONG`), whereas `DAISY_EN = 1` repeats the 21-byte frame in silicon.
4. **Temperature sensor 25 °C voltage (`145.0 mV` vs `145.3 mV`)**:
   - *Discrepancy*: SBAS499C Sec. 7.5 (p. 10) lists `145 mV` at `+25 °C`, whereas Sec. 9.3.1.1.3 Equation 3 (p. 21) uses `145,300 uV` (`145.3 mV`).
   - *Assumption*: Equation 3 (`0.1453 + 0.000490 * (T - 25.0)` V) is used.
5. **Internal test signal amplitude (`±1/±2 mV` vs `-(VREF/2400)`)**:
   - *Discrepancy*: SBAS499C Sec. 7.5 (p. 10) says `±1, ±2 mV` (a holdover from 2.4 V reference parts), while Table 14 (p. 47) defines `1x` and `2x` of `-(VREFP - VREFN) / 2400` (`1.875 mV` / `3.75 mV` at `VREF = 4.5 V`, matching Fig. 67 p. 62).
   - *Assumption*: Table 14 is used: bipolar square wave `±A` for `CAL_FREQ = 00/01` and DC `-A` for `CAL_FREQ = 11`, where `A = (cal_amp ? 2 : 1) * VREF / 2400`.
6. **Commands in `RDATAC` mode & `RESET` decoding edge**:
   - *Discrepancy*: SBAS499C Sec. 9.5.3.7 (p. 41) says `SDATAC` must be sent before *"any other commands"*, whereas Sec. 9.5.3.2–9.5.3.6 (pp. 40–41) say `WAKEUP`, `STANDBY`, `RESET`, `START`, `STOP` *"can be issued at any time"*, and Sec. 9.5.3.11 (`WREG`, p. 43) omits the `RDATAC` restriction mentioned in Sec. 9.5.3.7 and Fig. 67. Also Sec. 9.4.2 (p. 35) says `RESET` takes effect on the 8th SCLK falling edge while Sec. 9.5.3 (p. 40) says system commands decode on the 7th SCLK falling edge.
   - *Assumption*: `RREG`, `WREG`, and `RDATA` are ignored in `RDATAC` mode; `SDATAC` and system commands work in `RDATAC`. Since `spi_transfer` operates on whole bytes, commands take effect at the 8th SCLK falling edge of the byte.
7. **ADC `GPIO1`/`GPIO2` levels (resolved by RC3.1 netlist / `SPEC.md` A6b) and `MVDD` formula**:
   - *Resolved*: Per the RC3.1 netlist (`SPEC.md` A6b), `GPIO2` is wired to own-board `PG_LOCAL` (`TP8`) via `R85` (1 kohm, pull-up `R87`), and `GPIO1` is wired to the common `MARK` line (`J18` pin 12, `J17` unfitted, resting high) via `U14` + `R76` (1 kohm) and `R37` (36 kohm pulldown when `MODULE_OK` disables `U14`). A healthy base reads `0111` (`GPIO = 0x7F`, status `0xC00007`) and a healthy expansion reads `1011` (`GPIO = 0xBF`, status `0xC0000B`). All four GPIO pins must remain inputs (`GPIOC = 0x0F`).
   - *MVDD note*: For unipolar 5 V (`AVSS = 0`), `0.5 * (AVDD + AVSS) = 0.5 * AVDD = 2.5 V` matches both SBAS499C Sec. 9.3.1.1.4 (p. 21) and `BENCH.md` E3.
8. **`DRDY` pin level while `PWDN_N` is low and start-up with `CS` high**:
   - *Open point*: `BENCH.md` notes the open conflict between SBAS499C Sec. 11.1 (all inputs low at power-up) and A0.8's `R30`/`R130`/`R86` holding `CS1`/`CS2` high while `IF_EN` is low. The model follows A0.8's actual pull-up resistors (`CS1`/`CS2` high when `IF_EN` low) and assumes `DRDY` reads low on the host while the ADC is powered down (`PWDN_N = 0`) or `MODULE_OK = 0`.
9. **SPI pause enforcement vs ADS1299 silicon minimums**:
   - *Open point*: A0.8 contract pauses (`3 us` SCLK-to-CS-high, `2 us` CS-high, `1 us` between chips, `3 us` around `DRDY`, `10 us` `RESET` low, `50 us` post-`RESET`) are stricter than ADS1299 minimums (`4 tCLK = 1.95 us`, `2 tCLK = 0.98 us`, `18 tCLK = 8.79 us`).
   - *Assumption*: The rule checker enforces the stricter A0.8 contract pauses (and records violations without halting silicon), while the ADS1299 state machine itself honors the data sheet `tCLK` minimums (`2 tCLK`, `4 tCLK`, `18 tCLK`, `2^18 tCLK`).

## 4. Mutation check of `sim_board.c`

Twenty-seven single-line deliberate mistakes were injected one at a time into `sim_board.c` (compiled fresh with `gcc -std=c11 -Wall -Wextra -Werror` and never committed). Two boundary mutants (`M03` and `M05`) survived the initial suite because the initial tests used `0 us` between chips and `1 us` before `DRDY`; `test_rule_checker_catches_all_violations` was strengthened to test exact boundaries (`0.5 us` vs `1.0 us` between chips, `2 us` vs `3 us` before `DRDY`), after which **27/27 mutants were killed (0 survived)**:

| ID | Deliberate mistake in `sim_board.c` | Failing test(s) |
| --- | --- | --- |
| M01 | SCLK-to-CS-high pause `3 us` -> `2 us` | `test_rule_checker_catches_all_violations` |
| M02 | CS-high same-chip pause `2 us` -> `1 us` | `test_rule_checker_catches_all_violations` |
| M03 | Between-chips pause `1 us` (80 ticks) -> `0.5 us` (40 ticks) *(survived initially; test strengthened)* | `test_rule_checker_catches_all_violations` |
| M04 | DRDY-after silence `3 us` -> `2 us` | `test_rule_checker_catches_all_violations` |
| M05 | DRDY-before silence `3 us` -> `2 us` *(survived initially; test strengthened)* | `test_rule_checker_catches_all_violations` |
| M06 | Settle time minus one period (`4*tDR+9` -> `3*tDR+9`) | `test_clean_bench_c3_e3_stack`, `test_ads1299_commands_and_modes` |
| M07 | 250 SPS `tDR` `8192` -> `4096 tCLK` | `test_clean_bench_c3_e3_stack`, `test_ads1299_commands_and_modes`, `test_drdy_dynamics_and_mid_read_update`, `test_known_signals_and_internal_monitors`, `test_clock_ppm_and_tick_wrap`, `test_all_faults`, `test_a6b_gpio2_pg_local_and_gpio1_marker` |
| M08 | Slot codes swapped (base <-> expansion) | `test_clean_bench_c3_e3_stack`, `test_ads1299_commands_and_modes`, `test_drdy_dynamics_and_mid_read_update`, `test_a6b_gpio2_pg_local_and_gpio1_marker` |
| M09 | BIAS-on-expansion check omits `PD_BIAS` bit 2 in `CONFIG3` | `test_rule_checker_catches_all_violations` |
| M10 | Lead-off comparator check removed in `CONFIG4` | `test_rule_checker_catches_all_violations` |
| M11 | `CH7SET`/`CH8SET` `PD=0` check removed | `test_rule_checker_catches_all_violations` |
| M12 | GPIO output rule only triggers when all 4 pins are outputs | `test_ads1299_commands_and_modes`, `test_rule_checker_catches_all_violations` |
| M13 | `IF_EN` unsafe-pin check skips `CS2_N` | `test_rule_checker_catches_all_violations` |
| M14 | `RREG` accidentally allowed in `RDATAC` mode | `test_ads1299_commands_and_modes` |
| M15 | `WREG` accidentally allowed in `RDATAC` mode | `test_ads1299_commands_and_modes` |
| M16 | `RDATAC` mid-read overwrite disabled during SPI | `test_drdy_dynamics_and_mid_read_update` |
| M17 | `RDATA` overlap safety broken (clobbers `shift_reg`) | `test_drdy_dynamics_and_mid_read_update` |
| M18 | SCLK clears `DRDY` only on selected chip (breaks SBAS499C Sec. 9.5.2.1) | `test_drdy_dynamics_and_mid_read_update` |
| M19 | `tSDSU` (`16 tCLK`) STOP-near-DRDY threshold lowered to `1 tCLK` | `test_ads1299_commands_and_modes` |
| M20 | `MVDD` CH3/CH4 uses `AVDD/2` instead of `DVDD/4` | `test_clean_bench_c3_e3_stack`, `test_known_signals_and_internal_monitors` |
| M21 | Temperature sensor 25 °C offset `145.3 mV` -> `145.0 mV` | `test_known_signals_and_internal_monitors` |
| M22 | `GPIO2` ignores live `pg_local` | `test_a6b_gpio2_pg_local_and_gpio1_marker` |
| M23 | `GPIO1` ignores live `module_ok` (`U14` never turns off) | `test_a6b_gpio2_pg_local_and_gpio1_marker` |
| M24 | `RUN_OK` ISR forgets to force `IF_EN` low | `test_all_faults`, `test_a6b_gpio2_pg_local_and_gpio1_marker` |
| M25 | `board_clk_ppm` sign inverted (`+` -> `-`) | `test_clock_ppm_and_tick_wrap` |
| M26 | `U10` release delay bypassed on recovery (`20 ms` -> `0`) | `test_all_faults` |
| M27 | `VCAP1` wait check skipped on `RESET_N` falling (checks `tPOR` only) | `test_rule_checker_catches_all_violations` |
