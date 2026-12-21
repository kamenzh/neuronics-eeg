# Working on Neuronic

> **[Phase 3A local engineering branch](docs/reviews/a0.8-rc2/README.md) · ORDER HOLD / NO-GO.** Phase 2D CAD remains frozen. Use the Phase 3A action register and controlled order specification for unresolved work.

Use the 12-channel RC2 architecture. Work in a disposable clone for validation. No remote publication, release, purchases, supplier messages or energized work without explicit approval. Firmware waits until boards and parts are ordered.

Kamen is building an affordable, hand-assembled **12-channel** wireless EEG instrument (**A0.8 RC2, Phase 3A**: two identical 6-channel `ADS1299-6PAG` boards stacked with a Waveshare `ESP32-S3-Zero`) for a TUES/VMKS school project in Bulgaria. Earlier **A0.5** (8-channel, `ESP32-P4-WIFI6-DB` target), **A0.6**, **A0.7**, and **A0.8 RC1** records are preserved as historical references. The goal is repeatable acquisition and, later, task-specific BCI. Explain decisions plainly, give short Windows/KiCad steps where useful, and tie design claims to evidence.

## Start a task

1. Inspect `git status --short --branch` and `git rev-parse HEAD`. Preserve existing changes. For substantial work read [context](docs/CONTEXT.md), [decisions](docs/DECISIONS.md), and [status](docs/STATUS.md), then the record for the block you are working on.
2. Use the user's latest decision for intent, saved CAD for as-designed copper, the matching BOM CSV for intended MPNs, and revision-matched measurements for actual performance. Distinguish **repository-verified**, **owner-confirmed**, **conversation-reported**, **calculated/assumed**, **simulated**, **physically measured**, and **pending** when they could be confused. Resolve conflicts explicitly.
3. Match the deliverable to the current request. A prior migration, review, push, or purchase discussion grants no standing authority to publish changes, contact suppliers, fabricate boards, or order parts. Attribute contributions to evidence in commits, files, or named reports.

| Task | Start here (Active A0.8 RC2 Phase 3A) | Historical reference |
| --- | --- | --- |
| Schematic, PCB, KiCad checks, routing, or fabrication | [A0.8 overview](hardware-a0.8/README.md), [A0.8 architecture](docs/A0_8_ARCHITECTURE.md), [A0.8 verification](hardware-a0.8/VERIFICATION.md) | [A0.5 workflow](hardware/README.md), [A0.5 protection](docs/A0_5_PROTECTION.md), [A0.5 checks](hardware/validation/STATUS.md) |
| Controller, harness, firmware contract, or bench | [A0.8 bench & J11](hardware-a0.8/BENCH.md), `hardware-a0.8/interface-a08.json`, `2B4/FIRMWARE_ADDENDUM.md`, `2C/PROTOTYPE_ROADMAP.md` §5 | [A0.5 P4 & J11](docs/CONTROLLER_AND_ELECTRODES.md), [A0.5 firmware](firmware/README.md), [A0.5 recorder](software/README.md) |
| BOM, buying delta, leads, or mechanical fit | [A0.8 buying delta](hardware-a0.8/bom/BUYING_DELTA.md), `hardware-a0.8/bom/bom-a08-purchasing.csv` (`67` lines post-`R148`), `2C/MECHANICAL_RESOLUTION.md` | [A0.5 procurement](docs/PROCUREMENT.md), [A0.3 connector audit](docs/CONNECTOR_VERIFICATION_A0_3.md) |
| Experiments and ML | [Experiment sequence](experiments/README.md), [evaluation](ml/README.md), [private data](data/README.md) | — |
| Importing a chat or switching providers | [T3 Code setup and handoff](docs/T3_CODE.md) | — |

## Constraints that affect implementation

- **Preserve routed copper.** Saved `hardware-a0.8/kicad/neuronic_a08.kicad_pcb` (A0.8 RC2) is authoritative for active copper; saved A0.5/A0.6/A0.7 boards are preserved historical baselines. Never regenerate over routed PCBs or replay a historical router session. Keep `In1.Cu` a ground plane without signal tracks. Use the guarded workflow for deliberate imports. Some validators delete and rewrite tracked exports — run them in a disposable copy for a read-only review.
- **Preserve the active A0.8 J11 and stack contract.** `J11` is keyed 14-pin (`612014235121`) targeting Waveshare `ESP32-S3-Zero`: pin `1` GND, pin `2` keyed and unwired, pins `3–10` `GPIO4/5/6/7/8/9/10/11` (`SCLK/MOSI/MISO/CS1_N/DRDY1_N/RESET_N/START/PWDN_N`), pin `11` host `3V3`, pin `12` `GPIO12` `IF_EN`, pin `13` `GPIO13` `CS2_N`, pin `14` `GPIO15` `DRDY2_N`, plus `TP10` `GPIO14` `RUN_OK`. **Do not mix A0.7 and A0.8 stack modules** (`J18.15` changed from `CS3` to `DRDY2`). Historical `hardware/interface.json` (12-pin A0.5/Nano) and `docs/CONTROLLER_AND_ELECTRODES.md` (P4) apply only to A0.5.
- **Respect the R148 = 120 Ω BOM split and variant populations.** `R148 = 120 Ω` (`RC0603FR-07120RL`, 0603) applies across `SLOT1`, `SLOT2`, and `SOLO`; `R146/R147/R149` stay `82 Ω` (`RC0603FR-0782RL`, 0603); `R144/R145` stay `82 Ω` (0805); `R150=73.2 Ω` (0603); `R151=47 Ω` (0603); `R41=100 Ω` (0805). Do not confuse `0603 120R`, `0603 82R`, and `0805 82R`.
- **Do not implement or flash legacy firmware onto A0.8.** A0.8 firmware is postponed until after PCB/components are ordered; keep firmware requirements as documentation only (`2B4/FIRMWARE_ADDENDUM.md`). Never flash legacy A0.5/P4 firmware (`firmware/neuronic_p4`) onto A0.8.
- **Keep acquisition auditable.** Start with `IF_EN` low, buffers disabled, bias and lead-off off, and `R58` DNP. Separate sampling from networking, preserve raw signed codes, timestamps, counters, and configuration, and expose losses. Keep personal recordings and credentials out of Git. Split ML evaluation by full trials or sessions.
- **Honor active holds and safety rules.** **`V-07` is `CLOSED — OWNER-CONFIRMED COMPATIBILITY`** (do not reopen jack/lead selection without contradictory evidence, do not claim independent measurements, and keep incoming inspection, mounting, soldering, tab isolation, and assembled-board fit checks). All other holds remain in force: `V-08`, `V-09/USB-01`, `V-10`, `P-03/P-05/P-09`, production-file CAM approval, renewed release provenance, battery hold, and **ORDER HOLD / NO-GO**. Keep electrodes off people and animals. Shared-ground buffers provide no galvanic isolation. All controller power, ground, and signals (including `TP10`) must disconnect before USB can mate, and a connected USB plug must block docking.
- Retain the MIT license for original work and the bundled [KiCad asset notices](hardware/licenses/).

## Finish a task

Inspect the diff and run checks appropriate to what changed. Report what actually ran, at which revision, and what remains unverified. After a significant change, update `context` for architecture and source locations, `decisions` for accepted choices and reasons, and `status` for results and open work. Keep detailed calculations and measurements in their owning block. Preserve original independent reports and historical purchasing workbooks (`.xlsx`).
