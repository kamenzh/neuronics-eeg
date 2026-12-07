# A0.6 run plan and checkpoint

Resumable record for the A0.6 dual ADS1299-6 design run. The owner brief is in
[A0_6_MISSION.md](A0_6_MISSION.md). Update and commit this file after every
milestone.

## Run lock

A resumed run must read this section first. The lock is **HELD** while any run
is working. A run may take over only if the lock is RELEASED, or if it is HELD
with a heartbeat older than 150 minutes **and** no file under `hardware-a0.6/`
or `docs/A0_6_*` changed in the last 60 minutes (check with
`find hardware-a0.6 docs -name 'A0_6_*' -o -path 'hardware-a0.6/*' -newermt '-60 minutes'`
from the worktree root). Otherwise exit without writing anything.

| Field | Value |
| --- | --- |
| Status | HELD |
| Holder | Scheduled resume session (Claude Opus 5.5, scheduled task c2b17d3e-1e43-40ea-b908-12d584afc28a), took over a stale lock (previous holder: interactive lead session, T3 thread 359b156d) |
| Acquired | 2026-12-07T03:07Z |
| Heartbeat | 2026-12-07T03:59Z |
| Run state | IN PROGRESS |

## Baseline and authorization

| Item | Value |
| --- | --- |
| Base commit | `2cc0529f2149be72a689df541b80093e9aa27a17` (equals `origin/main` and `origin/t3/independent-eeg-engineering-review` at start, checked 2026-12-06T22:00Z) |
| Branch / worktree | `a0.6/dual-ads1299-6` at `C:/Users/MSI/.t3/worktrees/neuronics-eeg/a06-dual-ads1299-6` |
| GITHUB_PUSH | OFF |
| RESUME_SCHEDULING | ON (granted by Kamen mid-run, 2026-12-07) |
| A0.5 baseline | [hardware-a0.6/baseline-a0.5.txt](../hardware-a0.6/baseline-a0.5.txt): 134 blob IDs for `hardware/kicad`, `hardware/bom`, `hardware/fabrication/A0.5`, `hardware/validation` and `firmware` at the base commit. SHA-1 of the listing: `be787014770880051f6e2a0efbe0736048e55d72`. |
| Tools | KiCad 10.0.7 (`kicad-cli`, bundled Python 3.11.5 with `pcbnew`); Java 21.0.12; scratch venv with PyMuPDF 2.2 and Gerbonara 1.6.3 |

## Resume schedule

| Field | Value |
| --- | --- |
| Name | Neuronic A0.6 hourly resume |
| scheduledTaskId | `scheduled-task:c2b17d3e-1e43-40ea-b908-12d584afc28a` |
| Trigger | Interval, every 3,600,000 ms (hourly), enabled, unbound thread with a fresh session per run, project `77ecabe7-5428-4805-8019-2b2906add02b` |
| Created / verified | 2026-12-06T22:06Z; confirmed with `list_scheduled_tasks` (enabled, lastRunStatus `never`) |
| First run | 2026-12-06T23:06:25Z (2026-12-07 01:06 Sofia) |
| Overlap rule | The scheduled prompt exits without writing while this lock is HELD with a heartbeat under 150 minutes, or while any A0.6 file changed in the last 60 minutes |
| Stop rule | The run that sets Run state COMPLETE deletes the schedule; a scheduled run that finds COMPLETE deletes it too |

## Milestones

| # | Milestone | State |
| --- | --- | --- |
| 0 | Setup: worktree, run plan, baseline hashes, A0.6 layout | done (`1dd7297`) |
| 1 | Architecture decision record and independent architecture reviews | done: 3 reviews, 30 findings, all dispositioned (this commit) |
| 2 | Schematic, ERC, netlist, ADC pin check, pad maps, BOM | done: ERC 0, netlist 503/503, second-agent check 128/128 pins (`docs/reviews/a0.6-m2-pin-padmap-2f52e2b/`), J17 drill fixed, BOM reconciliation 1138/1138 |
| 3 | Placement and outline, previews | done: 90 x 142 mm, DRC 0 violations, parity 0, 421 unrouted (expected), `validation/pcb-placement.png` |
| 4 | Routing, zone fill, DRC, JLCPCB check | done: full-parity DRC 0 errors, 0 warnings, 0 unconnected, parity 0; routing checks 8/8 (one bounded deviation, ADS_START); JLC limits met except library silkscreen 0.12 mm (as A0.5); record in [A0_6_ROUTING.md](A0_6_ROUTING.md) |
| 5 | Fabrication outputs and Gerber re-read | done: `export_fab_a06.py` (fixed: KiCad 10 Protel extensions had dropped all Gerbers; now `--no-protel-ext` and a file-count check), manifest verified, `verify_cam.py` (Gerbonara 1.6.3) passed, copper Gerbers rendered and inspected; [fabrication README](../hardware-a0.6/fabrication/A0.6/README.md) |
| 6 | Final independent review and fixes | in progress: two read-only reviews of `ff20502` commissioned 2026-12-07T03:30Z through T3 `delegate_task`: (L) PCB, layout and CAM, GPT-6.1 Terra xhigh, task `…7993d1b2-8975-47ab-9982-ec51cde3cdd9`, **done**, 5 findings, kept verbatim in `docs/reviews/a0.6-m6-ff20502/review-L-layout.md`; (E) schematic and electrical, Sonnet 5.5 xhigh, task `…5b0edb88-0d3d-45bc-97ad-d0d26b233958`, running. L-01 to L-05 fixed in `c126873`, `c55242f`, `3886f78`, `f21fc47` (copper changed). Focused re-review (R) of `f21fc47`, GPT-6.1 Terra xhigh, task `…e2fc7a44-09ae-4739-8150-442b6b8fee70`, commissioned 2026-12-07T04:05Z, running |
| 7 | Bench plan and handoff | pending |

## Primary sources in hand

| Source | Location (not in Git) | SHA-256 |
| --- | --- | --- |
| TI SBAS499C ADS1299/-4/-6 datasheet (Jan 2017, addendum 10-Nov-2025) | scratchpad `ds/ads1299.pdf`; original copy `C:/Users/MSI/AppData/Local/Temp/ads1299ds/ads1299.pdf` | `9ef667389897f02dae8d94e8c3daecbe8cbd2ab45f4d62e1db1c474544180075` |
| TI TPS7A24 datasheet | scratchpad `ds/tps7a24.pdf` | `9feb7ada6d99c66aba9d6d2c79119656a4b0906af90ec1e0a553f833fa457e05` |
| onsemi NCV8730 / NCP730 datasheets | scratchpad `ds/` | `6d113cbc…` / `1c37ef3d…` |
| DigiKey datasheet set (16 PDFs) and Markdown copies | owner checkout `docs/sheets/pcb_parts_datasheets_DgiKey`, `data/datasheet-review` (read-only) | see INDEX.md there |

## Independent architecture reviews (Milestone 1)

All three review commit `a15266bb1a94e4dac9835adbe952fd498df40de7`, read-only.

| Review | Scope | Delegate (model) | State |
| --- | --- | --- | --- |
| (a) | ADC synchronization, clocking, reset, SPI and frame; firmware start-up | GPT-6.1 Terra (xhigh) | done, 9 findings |
| (b) | Analog inputs, reference, bias, power, injection model, marker analog side | Sonnet 5.5 (xhigh) | done, 12 findings |
| (c) | Connectors, J11/P4 interface, harness compatibility, jack column, J17 | GitHub Copilot Auto | done, 8 findings |

## Open findings

All 30 architecture findings are dispositioned in `A0_6_ARCHITECTURE.md` ("Review dispositions"); none rejected. Items marked "accepted, open" go to the bench plan or the "Before I order" list.

Routing items for the Milestone 6 review (details in [A0_6_ROUTING.md](A0_6_ROUTING.md)):

- `ADS_START` In2 run at x = 102.851 mm, 0.15 mm left of the inherited x = 103 mm line (accepted deviation, bounded in `check_routing_a06.py`).
- `AVDD_5V` and `REF_FILTERED` cross under `BIASINV_U6` on B.Cu (guard 97 % of the In2 length).
- F-09 bleed-via rule re-expressed as a cut test (AVDD is fed on F.Cu without vias).
- C15 estimate −4.3 pF: first assembly leaves C15 off; bench §7 trims (C9 220 pF fallback).
- Library silkscreen strokes 0.12 mm (JLC 0.15 mm), as A0.5.

Review L (`ff20502`) findings and their state at `f21fc47`:

| ID | Finding | Fix | State |
| --- | --- | --- | --- |
| L-01 | A single via failure could cut the AVDD input-clamp branch off the bleeds; the F-09 cut test only checked "any ADC AVDD pad" | 7 twin AVDD_5V vias with stubs (`maze_a06.py twin`); per-pad cut test | fixed `c126873`: 51 pads, 15 AVDD vias, no single-via cut; test fails on the old board (7 cuts) |
| L-02 | 13.8 mm of B.Cu SPI_MOSI stacked over In2 ADS_PWDN_N | MOSI moved 1.94 mm east over the In2 pour; new check 9 (no fast net stacked > 2 mm) also moved HOST_ADS_RESET_N off HOST_ADS_CS1_N at J11 | fixed `c55242f`: MOSI without In2 GND below 19.4 → 8.1 mm; check fails on the old board (13.80, 2.45 mm) |
| L-03 | C15 "leave off" in the notes but fitted in placement and BOM | C15 DNP in catalog, schematic, review BOM and board; MPN kept as trim stock | fixed `3886f78`; placement 181 rows, both BOMs mark DNP, drawing crosses it out |
| L-04 | Assembly drawing too small and pale | `assembly_drawing_a06.py`: whole board + 4 enlarged detail pages, black on white, pin-1 dots, DNP crosses; KiCad plot kept | fixed `f21fc47` |
| L-05 | 0.12 mm library silkscreen strokes | 501 strokes raised to 0.15 mm in library copies and board together (`handroute_a06.py silk-min`) | fixed `f21fc47`: JLC check silk minimum 0.15 mm |

## Exact next action

Milestone 6 (review E and re-review R running; a resumed session that cannot see them reads their T3 task results, or re-commissions them with the same scope: E as in `41ab790`, R as "confirm closure of L-01..L-05 at `f21fc47` and catch regressions"): `docs/A0_6_HANDOFF.md` is committed as a DRAFT with `<!-- M6-VERDICTS -->` and `<!-- M6-DISPOSITIONS -->` placeholders; finish it last and remove the DRAFT banner. Save each report verbatim under `docs/reviews/a0.6-m6-ff20502/` (E) and `docs/reviews/a0.6-m6-f21fc47/` (R), disposition every finding, fix through the guarded tools, rerun DRC, routing, JLC, netlist, BOM, A0.5 preservation and CAM checks, re-plot. Earlier wording of this step, kept for scope: commission a fresh independent review of the finished schematic and saved PCB at the Milestone 5 commit, read-only, with an approved model through T3 `delegate_task` (Sonnet 5.5 or GPT-6.1 Terra; Copilot Auto as a second opinion if useful). Brief: the mission file, `A0_6_ARCHITECTURE.md`, `A0_6_ROUTING.md`, the fabrication README and the five routing items under "Open findings"; ask for findings with severity, evidence and a concrete fix, checked against the CAD and datasheets, not against this run's conclusions. Disposition every finding in a new section of `A0_6_ROUTING.md` (or `docs/reviews/a0.6-m6-*/`), fix through the guarded tools, rerun DRC, routing, JLC and CAM checks, re-plot, and re-review if copper or connectivity changed. Then Milestone 7: update `A0_6_BENCH_PLAN.md` and write `A0_6_HANDOFF.md` with verdicts for component ordering, bare-board fabrication, first bench power-up and synchronized 12-channel acquisition.
