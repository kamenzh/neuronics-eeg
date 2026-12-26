# Neuronic

**An open EEG amplifier with 12 channels that you can solder by hand.**

[![checks](https://github.com/kamenzh/neuronics-eeg/actions/workflows/checks.yml/badge.svg)](https://github.com/kamenzh/neuronics-eeg/actions/workflows/checks.yml)

> [!IMPORTANT]
> **No board of this design has been built and tested yet.** The first one is being built in January 2027. Everything here was checked on a computer only.

> [!CAUTION]
> **Electrodes stay off people and animals.** The boards have no isolation, and nobody has reviewed the safety of the complete system. All tests use a dummy source made of resistors.

![Two stacked green boards with jacks for electrodes along one edge](docs/images/stack.webp)

*A picture calculated from the board file, not a photo.*

## What it is

- **Two equal boards, one on top of the other.** Each has a Texas Instruments `ADS1299-6`: six channels, 24 bits. One board alone records 6 channels, the stack records 12.
- **Made for hand soldering.** 94 x 100 mm, four layers, most parts in size 0805. 219 parts on the upper board, 148 on the lower one.
- **Wireless.** An `ESP32-S3-Zero` reads both chips 250 times per second and sends every sample over Wi-Fi to a PC.
- **Nothing gets lost in silence.** Every sample has a number and a time stamp made by hardware. A lost clock edge, a wrong status word or a weak supply ends the recording with a reason; samples dropped over Wi-Fi or a full queue are counted as explicit gaps. The firmware never repeats or guesses a sample.
- **Free.** Hardware, firmware and PC program are here, under the MIT license.

## How it works

```mermaid
flowchart LR
    E["12 channels<br>+ REF + BIAS"] --> P["Protection<br>and filters"]
    P --> A1["Base<br>ADS1299-6"]
    P --> A2["Expansion<br>ADS1299-6"]
    A1 -->|"ribbon cable, SPI"| M["ESP32-S3-Zero<br>on its carrier"]
    A2 --> A1
    M -->|"Wi-Fi"| C["PC program<br>record, show, test"]
    S1["EEG supply<br>8 to 9 V"] --> A1
    S2["Controller supply<br>8.5 V"] --> M
```

The amplifier and the radio have separate supplies. The ribbon cable carries the ground and the signals between them. While the module is docked, a printed guard keeps the USB plug away. [More about the design](docs/CONTEXT.md)

## Try it now, without a board

The PC program comes with a pretended device. You need Windows and Python 3.11 or newer.

```powershell
git clone https://github.com/kamenzh/neuronics-eeg
cd neuronics-eeg\software
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m neuronic_recorder simulator
```

Leave this window open. In a second window, in the same folder:

```powershell
.\.venv\Scripts\python.exe -m neuronic_recorder live --tcp 127.0.0.1
```

A window with 12 lines opens after about 12 seconds.

![Live view with 12 lines, marked as bench only and synthetic](docs/images/live-view-simulated.png)

*Invented data from the simulator, not a measurement.*

[All commands of the PC program](software/README.md)

## Build your own

The **[A0.8 RC3.1 design files](hardware-a0.8/README.md)** and the **[step-by-step build guide](build/README.md)** (453 build steps, 29 troubleshooting entries, 436 checked readings, pictures and 21 short films) are on `main`. The guide explains how to order the boards, solder, program and test them, and what each reading must be.

No board of this design has been built and tested yet, so if you build before the first board passes its tests, you are a tester. You need about 120 hours, a hot air tool, a 3D-printed USB guard, and for the tests two floating current-limited bench supplies and a 100 MHz two-channel oscilloscope with peak detect and infinite persistence.

## What was checked

| Part | Checked | Not checked |
| --- | --- | --- |
| Board | Design rules, connections, footprints, factory files, worst case of the supply protection | Anything on a real board: noise, currents, heat, fit |
| Firmware | Against a separate model of the board: faults at any moment, 24 simulated hours (local nightly set), 350 planted mistakes (local), emulator sessions | [What only the board can show](firmware/neuronic_s3/docs/HARDWARE_ONLY.md) |
| PC program | Against a simulated device, with the limits of the bench plan | A real recording |

GitHub runs the fast set of the firmware and PC program tests on every pull request (unit tests, fault tests, emulator sessions, 2 simulated hours across 32-bit timer wraps, 200k random steps, and 35 sampled planted mistakes); the full 24-hour and 350-mutant nightly set runs locally.

## Where to find what

| Folder | Content |
| --- | --- |
| [hardware-a0.8](hardware-a0.8/README.md) | **Current board A0.8 RC3.1:** KiCad 10 schematic and routed PCB, Gerber/drill order ZIP, BOM, harness, assembly and bench plans |
| [build](build/README.md) | Step-by-step public build guide, parts CSVs, printable reading sheet, pictures and 21 short films |
| [firmware/neuronic_s3](firmware/neuronic_s3/README.md) | Firmware of the module, for this design |
| [firmware/bench_pulser](firmware/bench_pulser/README.md) | A tool for one bench test: it interrupts the supply for an exact time |
| [software](software/README.md) | PC program: recorder, live view, guided bench tests, simulator |
| [docs](docs/README.md) | Status, design, decisions, and the reports of all earlier boards |
| [hardware](hardware/README.md), [hardware-a0.6](hardware-a0.6), [hardware-a0.7](hardware-a0.7) | **Older boards. Do not build them.** A0.7 has a known fault |
| [experiments](experiments/README.md), [ml](ml/README.md) | Plans for later, no results yet |

## What comes next

- [x] Design of the stackable board A0.8, checked by independent reviews
- [x] Firmware and PC program, tested with a simulated board
- [x] Publish A0.8 RC3.1 hardware files and public build guide on `main`
- [ ] Build the first two boards and test them step by step
- [ ] Measure noise, hum and the BIAS circuit with a dummy source
- [ ] Safety review of the complete system. Before that, no recording of a person
- [ ] First EEG: eyes open and closed. Then simple brain-computer interfaces

[Status in detail](docs/STATUS.md)

## Help

Questions, faults and ideas: open an [issue](https://github.com/kamenzh/neuronics-eeg/issues). For a reading that is wrong, write the name of the step, the reading and its limits. Never post a recording of a person.

## About

Neuronic is a school project from Bulgaria by [kamenzh](https://github.com/kamenzh). AI assistants helped with the design, the programs and the reviews. Their reports are in [docs](docs/README.md), also the ones that found mistakes.

This is an engineering project, not a medical device. EEG does not read thoughts.

[MIT license](LICENSE). Symbols and footprints from the KiCad libraries keep their own terms, see the notices in the hardware folders.
