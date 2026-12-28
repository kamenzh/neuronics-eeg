# Neuronic

**An open, hand-soldered EEG amplifier design for six or twelve channels.**

[![checks](https://github.com/kamenzh/neuronics-eeg/actions/workflows/checks.yml/badge.svg)](https://github.com/kamenzh/neuronics-eeg/actions/workflows/checks.yml)

[Try the simulator](#try-it-without-a-board) · [A0.8 RC3.1 hardware](hardware-a0.8/README.md) · [Build guide](build/README.md) · [First-build checklist](docs/FIRST_BUILD.md) · [Validation dashboard](docs/VALIDATION.md) · [Status](docs/STATUS.md)

> [!IMPORTANT]
> **No physical A0.8 board has passed testing yet.** The first build is planned for January 2027. The checks so far cover files, calculations, simulated devices and public research data.

> [!CAUTION]
> **Bench use with dummy sources only. Keep electrodes off people and animals.** The system shares ground and provides no galvanic isolation. Fault, leakage and whole-system safety reviews remain open. Remove the entire module from its carrier before connecting USB.

![Render of the two stacked boards with jacks along one edge](docs/images/stack.webp)

*Render from the saved PCB design.*

## What it is

- **One PCB assembled two ways.** The upper board is the six-channel base. A second board underneath adds six more channels. Each carries a Texas Instruments `ADS1299-6` with 24-bit converters.
- **Hand assembly.** Each 94 × 100 mm board has four layers. Most passives are 0805. The base has 219 fitted parts and the expansion 148.
- **Wireless acquisition.** The `ESP32-S3-Zero` firmware reads each channel at 250 samples per second and sends the stream to a PC over Wi-Fi.
- **Traceable recordings.** The PC saves the raw stream, time stamps, counters and configuration. It reports gaps, status faults and near-rail signals separately. A recording can contain every packet and still fail the signal checks.

## How it works

```mermaid
flowchart LR
    E["Dummy inputs<br>+ REF + BIAS"] --> P["Protection<br>and filters"]
    P --> A1["Base<br>ADS1299-6"]
    P --> A2["Expansion<br>ADS1299-6"]
    A1 -->|"ribbon cable, SPI"| M["ESP32-S3-Zero<br>on its carrier"]
    A2 --> A1
    M -->|"Wi-Fi"| C["PC program<br>record, show, test"]
    S1["EEG supply<br>8 to 9 V"] --> A1
    S2["HOST supply<br>8.5 V"] --> R["Carrier regulator<br>5 V output"]
    R --> M
```

The two supply outputs must float. Their grounds meet through the ribbon. The HOST lead feeds the **carrier** at 8.5 V. Its regulator supplies 5 V at the module socket. Never apply 8.5 V to the module itself. The printed USB guard must pass the [physical checks in both directions](hardware-a0.8/harness/HARNESS.md) before docking. [Design overview](docs/CONTEXT.md)

## Try it without a board

With Git and Python 3.11 or newer installed, run these commands in Windows PowerShell. The demonstration uses synthetic data and runs offline after installation.

```powershell
git clone https://github.com/kamenzh/neuronics-eeg
Set-Location neuronics-eeg\software
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$lab = Join-Path $env:TEMP ("neuronic-demo-" + [guid]::NewGuid())
.\.venv\Scripts\python.exe -m neuronic_recorder demo --out "$lab"
Invoke-Item (Join-Path $lab "index.html")
```

Try the seven cases. Two show the same 64 ms gap. Use the CRC count to decide whether a packet was lost or corrupted. Then look for the case where every packet arrived but a power-good bit went low.

For the live view, start the simulator in the same folder and leave it running.

```powershell
.\.venv\Scripts\python.exe -m neuronic_recorder simulator
```

Open another PowerShell window in `neuronics-eeg\software` and run the live viewer.

```powershell
.\.venv\Scripts\python.exe -m neuronic_recorder live --tcp 127.0.0.1
```

Allow about 12 seconds for the display to start. Close it to stop recording. Press Ctrl+C in the simulator window when finished.

![Live view with 12 simulated lines marked bench only and synthetic](docs/images/live-view-simulated.png)

[Recorder commands, replay, dashboard and verified TSV export](software/README.md)

## Build and test

Start with the [assembly guide](build/README.md), [reading sheet](build/record/record-sheet.pdf) and [six printable lab cards](docs/LAB_CARDS.pdf). The guide has 453 build steps, 29 troubleshooting entries, 438 readings and 21 short films. One reading covers 12 individual carrier resistors, giving 449 worksheet rows.

Allow roughly 120 hours before repeat visits and repairs. You need soldering and hot-air tools, a printed USB guard, two floating current-limited supplies and a two-channel 100 MHz scope with peak detect and infinite persistence. [Plan the lab visits and evidence](docs/FIRST_BUILD.md).

**Keep U1 out of each board until its own Test A4 passes.** Finish all the remaining prerequisites in the guide, including Test B for the base. Prove the six-channel base with a dummy source before completing the stack. Preserve the first failure, correction and retest together.

## What has been checked

| Area | Evidence available | Still open |
| --- | --- | --- |
| [PCB and harness](hardware-a0.8/VERIFICATION.md) | KiCad electrical and design rules, netlist, both BOMs, archive checks and protection models | Physical fit, power transients, current, heat and both USB exclusion tests |
| [Firmware](firmware/neuronic_s3/README.md) | Host models, fault injection, simulated clock wraps and ESP32-S3 emulation | [Hardware timing, resets, memory and radio recovery](firmware/neuronic_s3/docs/HARDWARE_ONLY.md) |
| [Recorder](software/README.md) | Synthetic streams, offline replay, fault reports and checks against the bench plan | Actual samples, bias, hum and repeatable noise measurements |
| [Analysis](ml/README.md) | A six-channel baseline on a public dataset with separate training and evaluation sessions | Too many unintended commands for control. No recordings from this instrument |

The [pull request checks](.github/workflows/checks.yml) cover the release files, assembly limits and prerequisites, KiCad, firmware, PC software and analysis tests. The larger [local firmware test suite](firmware/neuronic_s3/test_host/adversary/README.md) includes 24 simulated hours and 350 code changes used to test fault detection.

## Project map

| Folder | Contents |
| --- | --- |
| [hardware-a0.8](hardware-a0.8/README.md) | Current KiCad schematic and routed PCB, fabrication files, BOMs, harness, assembly and bench plans |
| [build](build/README.md) | Illustrated instructions, lists of parts, printable readings and troubleshooting |
| [firmware/neuronic_s3](firmware/neuronic_s3/README.md) | Acquisition firmware for A0.8 |
| [firmware/bench_pulser](firmware/bench_pulser/README.md) | Separate pulse-source firmware for testing the supply interrupter |
| [software](software/README.md) | Recorder, simulator, guided tests, offline review and export |
| [experiments](experiments/README.md), [ml](ml/README.md), [data](data/README.md) | Experiment sequence, baseline results and privacy rules |
| [docs](docs/README.md) | Current decisions, evidence and earlier reviews |
| [hardware](hardware/README.md), [hardware-a0.6](hardware-a0.6), [hardware-a0.7](hardware-a0.7) | Historical designs. Do not build these revisions |

## Help and credits

For a fault, [open an issue](https://github.com/kamenzh/neuronics-eeg/issues) with the revision, step, reading, units and expected limits. Remove credentials, identifying details and private recordings from any example.

Neuronic is an engineering project by [kamenzh](https://github.com/kamenzh) at a school in Bulgaria. AI assistants helped with the design, software and [reviews](docs/README.md). The instrument has no medical qualification.

Original work is available under the [MIT license](LICENSE). KiCad symbols and footprints retain their own [asset notices](hardware/licenses/).
