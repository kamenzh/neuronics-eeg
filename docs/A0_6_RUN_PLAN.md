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
| Holder | Interactive lead session (Claude Opus 5.5, T3 thread 359b156d-84c1-4b5e-8c7f-cd8530e68b84) |
| Acquired | 2026-12-06T22:05Z |
| Heartbeat | 2026-12-06T23:18Z |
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
| 4 | Routing, zone fill, DRC, JLCPCB check | in progress: Freerouting v2.1.0 SHA-256 verified, 25-pass patched RouterSettings (as A0.5); seeded REF bus, A0.5 ADC cluster copper and GND fanout (`seed_a06.py`); routing job 3 running |
| 5 | Fabrication outputs and Gerber re-read | pending |
| 6 | Final independent review and fixes | pending |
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

## Exact next action

Milestone 4: the working board is the **seeded, unrouted** checkpoint (`seed_a06.py` output). Re-export with `route_a06.py export --output-dir <scratch>` (the manifest binds the board hash), route with Freerouting v2.1.0 plus the patched `RouterSettings` class (`stop_pass_no = 25`, compiled from the v2.1.0 source; `-mp` and `--router.max_passes` are ignored by this release), then `route_a06.py import --allow-unconnected` for a partial pass, finish the remaining connections deliberately, and require full parity DRC 0/0 before Milestone 5. If the board must be rebuilt: `generate_a06.py --overwrite --board` (only while no copper exists), then `seed_a06.py`.
