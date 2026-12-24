# Firmware for Neuronic A0.8 on the ESP32-S3-Zero: specification

Version 1, 2026-12-23, written before the code. The board exists only as a design (RC3.1). Nothing here has run on hardware. No electrodes on people or animals: the boards have no isolation.

**Sources, in this order of authority.** The documents of the A0.8 board: `wiring_table.csv` and `interface-a08.json` (pins), `HARNESS.md` sections 6 to 10, `BENCH.md` (Tests C to G, "Later: rules for the recorder"), `SPI_TIMING.md`, `ASSEMBLY.md`. The firmware keeps copies of what its tests compare: the pins in `test_host` and the [bench plan](../../../software/tests/contract/BENCH.md). Then the ADS1299 data sheet [TI SBAS499C](https://www.ti.com/lit/ds/symlink/ads1299.pdf) and the ESP-IDF v5.5.7 documentation and source for ESP32-S3. If two sources disagree, follow the contract, write the conflict into `docs/OPEN_POINTS.md` of the firmware and choose the safe side.

**Starting material.** Branch `origin/fw/a0.7-stack-firmware` (commit `70d4585`) has a reviewed portable core, a stack simulator, a protocol and a PC recorder for an older board on another chip. Take over what fits. It is not the contract: the old board had other pins, one DRDY line, no `RUN_OK`, three slots and another start sequence.

## 1. What is delivered

| Part | Place in the repository |
| --- | --- |
| ESP-IDF v5.5.7 project for `esp32s3` | `firmware/neuronic_s3/` |
| Portable C core without ESP headers, host tests, stack simulator | `firmware/neuronic_s3/components/neuronic_core/`, `firmware/neuronic_s3/test_host/` |
| Protocol description, version 4, with golden byte examples | `firmware/neuronic_s3/PROTOCOL.md` |
| PC software: recorder, live view, bench tests with pass or fail | `software/neuronic_recorder/`. The protocol version on main must keep working |
| Pulse source for Test A4: second small ESP-IDF app | `firmware/bench_pulser/` |
| Continuous integration: host tests, both ESP-IDF builds, recorder tests | `.github/workflows/checks.yml` |
| User page: flash, connect, first bench session, every error message with its cure | `firmware/neuronic_s3/README.md` |

`firmware/neuronic_p4` stays as it is.

## 2. Requirements

"Must" items are numbered. Every number needs at least one test or, if only hardware can prove it, a line in `docs/HARDWARE_ONLY.md` that names the bench step.

### Pins and safe states

- **P1** Pins exactly: SCLK 4, MOSI 5, MISO 6, CS1 7, DRDY1 8, RESET 9, START 10, PWDN 11, IF_EN 12, CS2 13, DRDY2 2, RUN_OK 1. One table in the code, checked by a test against `wiring_table.csv` (copy the table into the test folder).
- **P2** Never configure GPIO0, 3, 45, 46, 14, 15, 16, 19, 20, 21, 26 to 37, 43, 44 as project outputs. No Wi-Fi, log, PSRAM or flash setting may take a pin of P1. UART0 console off, because its pins stay unused while docked. USB Serial/JTAG is the only wired console.
- **P3** First action after reset, before Wi-Fi, NVS, USB or any task: output latches preloaded (CS1 and CS2 high, all others low), then direction, then weakest drive (`GPIO_DRIVE_CAP_0`), pull-downs on 1, 2, 6, 8, glitch filters on 1, 2, 8, no pull-up on 12. Preload before enabling the output, so no pin glitches. Never change all eight outputs in one register write.
- **P4** `IF_EN` goes high last and low first. When it is low, no SPI traffic, and all host outputs are in the state of P3.
- **P5** Panic, brown-out, watchdog, stack overflow, failed assert, reboot by command: `IF_EN` is low before the restart where software still can do it, and always after it. The reset reason is stored and shown in HELLO.

### Start, exactly BENCH C3

- **S1** Order: P3 state; capture armed on RUN_OK and both DRDY; `IF_EN` high; up to 1 s for `RUN_OK` high; then 35 ms without a fall; PWDN high, RESET high; **10 s** wait (constant, never shorter in a release build); RESET low at least 10 us, high, at least 50 us; SDATAC; ID; configuration; read-back of every register; 1 s reference wait; supply self-measurement; START.
- **S2** `(ID & 0x1F) == 0x1D`. Slot code from the GPIO register: `01` on CS1, `10` on CS2. Two reads must agree. CS1 must answer. CS2 may be absent (one board). Anything else is an error with its own code, and `IF_EN` goes low.
- **S3** Never send SPI while `RUN_OK` is low: the master clock is stopped then.
- **S4** CONFIG1 `0x96`: 250 samples per second is the only released rate. CONFIG3 `0xE8`, or `0xEC` under B1. CH7SET and CH8SET are never enabled. Lead-off is never enabled. Reserved bits as the data sheet says. All register writes go through one guard that refuses everything not on its list.
- **S5** START stays low until all fitted ADCs are verified.

### Sampling

- **A1** SPI mode 1, 1 MHz, a fixed limit without a command to exceed it.
- **A2** Both DRDY edges and the falling edge of RUN_OK get hardware time stamps (MCPWM capture or an equal peripheral), resolution 0.1 us or better, correct over counter overflow. A software time stamp in an interrupt is not enough for 1.5 us.
- **A3** Every sample needs exactly one new edge of each fitted chip. Pair skew at most 1.5 us. Second edge missing after 50 us, extra edge, skew, period error or read past the next conversion: stop, end the epoch. Never repair, repeat or guess a sample.
- **A4** Period 4,000 us. A period that is 0.49 us short is one lost or added master clock and must be found. Choose limits that also accept the real tolerance of both crystals and say how they were calculated.
- **A5** Pauses: at least 3 us from the last SCLK edge to CS high, 2 us CS high before the same chip, 1 us between chips, 3 us without SPI edges on both sides of a DRDY edge. 21 bytes per chip and sample, two separate reads.
- **A6** Raw 24-bit codes and all three status bytes are never changed. Status must start with `1100`, slot code constant.
- **A6b** (added 2026-12-24 from the RC3.1 netlist) The four GPIO bits of the status word, highest first: GPIO4 and GPIO3 slot code, GPIO2 = `PG_LOCAL` of that board (R85, high = its supplies are good), GPIO1 = marker line (R76, high at rest, `J17` is not fitted). So a healthy base reads `0111`, a healthy expansion `1011`, and the GPIO register reads `0x7F` and `0xBF`. All four stay inputs, GPIO register `0x0F` is never changed. GPIO2 low at start: refuse to start. GPIO2 low in a sample: fault as F1, even if `RUN_OK` is still high. GPIO1 only gets reported, and a difference between the two boards is counted.
- **A7** Every sample is held back 20 ms before it counts as good. On a fault everything that overlaps the fault is thrown away and counted.
- **A8** Sampling runs on its own core and priority, in RAM-safe code where a flash write could block it. Wi-Fi, USB, logs and NVS never block it. Separate queues. Full output queue: the loss is counted and visible as a gap, never silent. Two separate counters: edge lost before the read, frame lost after the read.
- **A9** All counters and times stay correct for at least 30 days.

### Faults

- **F1** RUN_OK falls: START low and `IF_EN` low as fast as the chip allows, from the interrupt itself. Give the worst case in us and how it was found. The recording ends with a mark. It never continues.
- **F2** After a fault at least 250 ms rest, then at most three automatic new starts, each as a **new** recording. Then stay off and say why.
- **F3** No fault leaves the system hanging. Every wait has a limit. A watchdog covers the sampling task.

### Bench functions

- **B1** BIAS is off at every start and after every fault. It can be switched on only by an explicit two-step command, only on the base, with 0, 1, 2, 3 or 6 complete pairs (`0x00, 0x01, 0x03, 0x07, 0x3F` in both sense registers), for steps G5 to G10. The state is in every recording.
- **B2** SPI test C4.1: changing safe patterns to the channel registers, all 24 registers read back, 100,000 rounds, counts wrong bits, progress, can be stopped, restores the configuration. C4.2: ID with both sampling points. (2026-12-24: the SPI hardware of the ESP32-S3 always samples half a clock late, checked in the ESP-IDF source. That point is the normal one here and has 818 ns of time and at least 19 ns of hold by calculation. For the falling edge: send the RREG opcodes in SPI mode 1, then read the answer bytes with a second device handle in mode 0. Its late sampling point is the falling edge, SCLK rests low in both modes and MOSI is all zeros in that part. No pin is re-routed. Whether it really samples there is a bench question.)
- **B3** Input modes: shorted, internal test signal, normal with gain 1, 2, 4, 6, 8, 12, 24, supply measurement (E3, channel 1 = `0x03`), temperature. Default gain 12 as in Test G.
- **B4** `SELFTEST` for the bare module on USB without an EEG board: pins stay in the P3 state, checks memory, clocks, capture, queues, NVS, Wi-Fi start.
- **B5** `SIM` source: synthetic data through the complete chain, so that the user can test Wi-Fi and PC before any board exists. Every packet and file from it is marked synthetic and cannot be mistaken for a measurement.

### Connection

- **C1** Docked, only Wi-Fi works, because USB is mechanically blocked. The module opens its own access point (WPA2 or better) or joins a network. The password is made at random on the first start, shown only over USB, never fixed in the code and never in a log over the network. Setting both up works over USB with the PC program.
- **C2** One client controls. A lost connection never stops or damages sampling. Data that did not get through is a counted gap.
- **C3** Commands are checked for length, state and range. Random bytes on USB or Wi-Fi never crash, never raise `IF_EN`. No command can bypass S3, S4 or B1.
- **C4** Wi-Fi power and mode for Test G3: off, idle, continuous, bursts, by command, with a safe way back when Wi-Fi was off (timer).
- **C4b** (added 2026-12-24) G3 with the radio off. While docked there is no other link, and 60 s of samples do not fit into the memory. So: the radio goes off while the recording runs, the samples of the quiet time wait in the queue, and are sent when the radio is back. A full queue loses the **newest** samples, so the first part of the quiet time is always kept. The ESP32 part sends an APP packet for every change of the traffic pattern: key `wifi` with `mode` (`normal`, `off`, `idle`, `continuous`, `burst`), `from_ticks` (the moment the pattern really began, for `off` after the radio stopped) and, when it ends, `to_ticks`. HELLO has the key `queue_seconds`. The PC program uses only samples fully between those two times, repeats short blocks until 60 s are collected, and averages the noise power of the blocks. It never joins blocks into one signal.
- **C4c** E7 (10 minutes with Wi-Fi off) is judged by the counters in STATS and END, because the device counts every fault itself.
- **C5** Protocol version 4: packets with CRC, sequence numbers, session, epoch, both edge time stamps per sample, raw frames, separate loss counters, fault marks, configuration, build identity, synthetic flag. Every data packet decodes alone.

### PC program

- **R1** Python 3.11 or newer, Windows first. Saves every received byte, plus decoded samples, configuration, counters, gaps and faults. Refuses to join two recordings.
- **R2** `bench` commands for C3, C4, C5.1, C6, E3 to E8, F1 to F6 and G1 to G10: tell the user what to connect, do the digital part, ask for the meter or scope reading, compare with the limits of BENCH, write a report. They never say "passed" when a reading is missing.
- **R3** Live view of 6 or 12 channels in uV with a clear "bench only" and "synthetic" sign.
- **R4** A `doctor` command that finds the usual setup problems and says in plain words what to do.

### Pulse source for Test A4

- **T1** Own small firmware for the bare ESP32-S3-Zero on USB. One output pulse from 20 us to 100 ms in steps of 0.5 us or finer, hardware timed, single shot, and the sweeps of BENCH A4. Default state of the output after reset and on any error: supply **connected**. Read BENCH sections 3 and A4 for level, polarity and the circuit. USB ground joins the computer to the circuit: describe the risk and the safe way, following BENCH. (2026-12-24, BENCH section 3 decides: **high = supply on**, 100 kohm to ground at the gate. So a dead, resetting or unplugged pulse source means supply **off**, and that cannot be changed in firmware. The firmware drives high as early as it can and returns to high after every pulse and every error.)

### Quality

- **Q1** No warnings with `-Wall -Wextra -Werror`. Memory for sampling is allocated once at start. Stack and heap margins are measured and reported.
- **Q2** Release build and debug build. `git` revision and clean or dirty in HELLO. Version number `0.x`, because no hardware has run it.
- **Q3** Plain English in documents. Every page says that the firmware has not run on a board yet.

## 3. How it is tested

1. Host tests of the core, normal build and with address and undefined-behaviour checks where a compiler offers them.
2. A stack simulator with ADS1299 behaviour written from the data sheet: command decoding time, RDATAC and SDATAC rules, register rules, DRDY timing, START, RESET and power-down, clock stop, daisy-chain off. It fails the test on **any** SPI while the clock is off, on too short pauses and on forbidden register values.
3. Fault injection at **every** step: each fault of BENCH F and of "rules for the recorder" 6 (stale samples, missing chip, late DRDY, timer overflow, full buffers), and RUN_OK falling at every possible moment, including between `IF_EN` high and the first SPI edge.
4. Random tests with a printed seed: commands, packets, edge times. At least a million steps in the nightly set, a short set in CI.
5. Long run in simulated time: 24 hours, and counter overflows.
6. Mutation check: deliberate faults in the core must be found by the tests. Surviving ones are repaired or explained.
7. On the target chip: both ESP-IDF builds, and the core with the simulator running on the emulated ESP32-S3 (Espressif QEMU). QEMU does not emulate everything. Say what it did not cover.
8. End to end: firmware core with simulator, real TCP on the PC, recorder, files, bench report. Compare every sample.
9. The tests in steps 3, 4 and 6 are written by someone who did not write the core.

## 4. What no test here can show

Real signal quality, analog behaviour, the MCPWM capture on the real pins, radio noise, the real start of the ADC. `docs/HARDWARE_ONLY.md` lists every such point with the bench step that decides it.
