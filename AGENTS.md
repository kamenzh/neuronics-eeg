# Working on Neuronic

Kamen is building an affordable, hand-assembled wireless EEG instrument for a TUES/VMKS school project in Bulgaria: A0.8, two stacked boards with 12 channels and an ESP32-S3-Zero. The goal is that it works on the first try, records repeatably and, later, runs task-specific BCI. Explain decisions plainly, give short Windows/KiCad steps where useful, and tie design claims to evidence.

## Start a task

1. Inspect `git status --short --branch` and `git rev-parse HEAD`. Preserve existing changes. For substantial work read [context](docs/CONTEXT.md), [decisions](docs/DECISIONS.md) and [status](docs/STATUS.md), then the record for the block you are working on.
2. Use the user's latest decision for intent, saved CAD for as-designed copper, the design data and BOM for intended MPNs, and revision-matched measurements for actual performance. Distinguish **repository-verified**, **conversation-reported**, **calculated/assumed**, **physically measured** and **pending** when they could be confused. Resolve conflicts explicitly.
3. Match the deliverable to the current request. A prior migration, push or purchase discussion grants no standing authority to publish changes or order parts. Attribute contributions to evidence in commits, files or named reports.

The A0.8 board files are on the branch `docs/build-yours` until the first board has passed its tests.

| Task | Start here |
| --- | --- |
| Schematic, PCB, KiCad checks or fabrication of A0.8 | [Overview](https://github.com/kamenzh/neuronics-eeg/blob/docs/build-yours/hardware-a0.8/README.md), [verification](https://github.com/kamenzh/neuronics-eeg/blob/docs/build-yours/hardware-a0.8/VERIFICATION.md) |
| Building and testing A0.8 | [Assembly](https://github.com/kamenzh/neuronics-eeg/blob/docs/build-yours/hardware-a0.8/ASSEMBLY.md), [bench plan](https://github.com/kamenzh/neuronics-eeg/blob/docs/build-yours/hardware-a0.8/BENCH.md), [build guide](https://github.com/kamenzh/neuronics-eeg/blob/docs/build-yours/build/README.md) |
| Controller, carrier and cables | [Harness](https://github.com/kamenzh/neuronics-eeg/blob/docs/build-yours/hardware-a0.8/harness/HARNESS.md) |
| Firmware | [Overview](firmware/neuronic_s3/README.md), [specification](firmware/neuronic_s3/docs/SPEC.md), [protocol](firmware/neuronic_s3/PROTOCOL.md) |
| PC program | [Overview](software/README.md) |
| Experiments and ML | [Experiment sequence](experiments/README.md), [evaluation](ml/README.md), [private data](data/README.md) |
| Older boards A0.1 to A0.7 | [Index of the documents](docs/README.md#history), [A0.5 hardware workflow](hardware/README.md) |
| Importing a chat or switching providers | [T3 Code setup and handoff](docs/T3_CODE.md) |

## Constraints that affect implementation

- **Preserve routed copper.** The saved board of each revision is authoritative. Never regenerate over it or replay a historical router session. Keep In1.Cu a ground plane without signal tracks. Some validators delete and rewrite tracked exports. Run them in a disposable copy for a read-only review.
- **A0.8 has 6 channels per board, two boards, and one pin map.** `interface-a08.json` and `wiring_table.csv` hold it. Firmware for older boards must never go onto A0.8. Do not change `C119`, `C120` or `R166` without a new calculation.
- **Keep acquisition auditable.** Start with buffers disabled, bias and lead-off off. Separate sampling from networking, preserve raw signed codes, timestamps, counters and configuration, and expose losses. Keep personal recordings and credentials out of Git. Split ML evaluation by full trials or sessions.
- **Keep electrodes off people and animals.** Shared-ground buffers provide no galvanic isolation. USB goes only into a module that is out of its carrier, and the printed guard must block a cable while it is docked. The whole-system fault and leakage review and all bench measurements are pending.
- **No `ADS1299-6` on a board before Test A4 of that board has passed.**
- Files of A0.5, A0.6 and A0.7 and all reports in `docs/reviews` are history. Do not edit them: check scripts compare some of them byte for byte.
- Retain the MIT license for original work and the bundled KiCad asset notices.

## Finish a task

Inspect the diff and run checks appropriate to what changed. Report what actually ran, at which revision, and what remains unverified. After a significant change, update context for architecture and source locations, decisions for accepted choices and reasons, and status for results and open work. Keep detailed calculations and measurements in their owning block. Preserve original independent reports.
