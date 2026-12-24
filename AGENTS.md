# Working on Neuronic

Kamen is building an affordable, hand-assembled eight-channel wireless EEG instrument for a TUES/VMKS school project in Bulgaria. The goal is repeatable acquisition and, later, task-specific BCI. Explain decisions plainly, give short Windows/KiCad steps where useful, and tie design claims to evidence.

## Start a task

1. Inspect `git status --short --branch` and `git rev-parse HEAD`. Preserve existing changes. For substantial work read [context](docs/CONTEXT.md), [decisions](docs/DECISIONS.md) and [status](docs/STATUS.md), then the record for the block you are working on.
2. Use the user's latest decision for intent, saved CAD for as-designed copper, the candidate BOM for intended MPNs, and revision-matched measurements for actual performance. Distinguish **repository-verified**, **conversation-reported**, **calculated/assumed**, **physically measured** and **pending** when they could be confused. Resolve conflicts explicitly.
3. Match the deliverable to the current request. A prior migration, push or purchase discussion grants no standing authority to publish changes or order parts. Attribute contributions to evidence in commits, files or named reports.

| Task | Start here |
| --- | --- |
| Schematic, PCB, KiCad checks, routing or fabrication | [Hardware workflow](hardware/README.md), [A0.5 electrical review](docs/A0_5_PROTECTION.md), [recorded checks](hardware/validation/STATUS.md) |
| Controller, harness, firmware or receiver | A0.8: [firmware](firmware/neuronic_s3/README.md), [its specification](firmware/neuronic_s3/docs/SPEC.md), [PC program](software/README.md). A0.5: [P4 and J11](docs/CONTROLLER_AND_ELECTRODES.md), [firmware contract](firmware/README.md) |
| Cart, substitutions, leads or fit | [Procurement handoff](docs/PROCUREMENT.md), [grouped BOM](hardware/bom/bom-candidates.csv), [connector audit](docs/CONNECTOR_VERIFICATION_A0_3.md) |
| Experiments and ML | [Experiment sequence](experiments/README.md), [evaluation](ml/README.md), [private data](data/README.md) |
| Importing a chat or switching providers | [T3 Code setup and handoff](docs/T3_CODE.md) |

## Constraints that affect implementation

- **Preserve routed copper.** The saved A0.5 board is authoritative. Never regenerate over it or replay a historical router session. Keep In1.Cu a ground plane without signal tracks. Use the guarded router workflow for intentional imports. Some validators delete and rewrite tracked exports. Run them in a disposable copy for a read-only review.
- **Preserve the EEG-side J11 contract.** Pin 1 is ground, 2 is keyed and unwired, 11 supplies the host-side buffers and 12 is IF_EN. `hardware/interface.json` still binds those signals to the historical S3-Nano. The selected **ESP32-P4-WIFI6-DB** needs its own GPIO map and protected power branch.
- **Keep acquisition auditable.** Start with buffers disabled, bias and lead-off off. Separate sampling from networking, preserve raw signed codes, timestamps, counters and configuration, and expose losses. Keep personal recordings and credentials out of Git. Split ML evaluation by full trials or sessions.
- **Keep electrodes off people on the unqualified assembly.** Shared-ground buffers provide no galvanic isolation. All controller power, ground and signals must disconnect before USB can mate, and a connected plug must block docking. The carrier, whole-system fault/leakage review and bench measurements are pending.
- Retain the MIT license for original work and the bundled [KiCad asset notices](hardware/licenses/).

## Finish a task

Inspect the diff and run checks appropriate to what changed. Report what actually ran, at which revision, and what remains unverified. After a significant change, update context for architecture and source locations, decisions for accepted choices and reasons, and status for results and open work. Keep detailed calculations and measurements in their owning block. Preserve original independent reports.
