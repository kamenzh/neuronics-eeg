# Neuronic agent instructions

## Read before substantial work

Read `docs/CONTEXT.md`, `docs/DECISIONS.md` and `docs/STATUS.md` before planning or changing this project. Then read the detailed source documents for the block being changed. Keep these three context files updated after significant changes: record decisions and reasons, actual checks and their scope, changed revisions, unresolved issues and next steps. Update this file when development rules change.

This handover was prepared on 2026-12-01 from repository `main` at `77c3dc5cde632337d13722d3eafaf4a7848c5183` (A0.5), the supplied `Github-repo.txt`, and available conversation excerpts/summaries. It is not a complete export of every prior chat. The migration task permits documentation changes only; do not treat it as authorization to change hardware or implement software.

## Project and collaboration

- Project: Neuronic; repository: https://github.com/kamenzh/neuronics-eeg. Kamen is the student/developer driving the project, in the EEG sensor VMKS PROJECT context. It also serves a TUES school project.
- Goal: an affordable, self-assembled, working eight-channel wireless EEG instrument, followed by repeatable EEG experiments and task-specific BCI. Bench development is a phase, not the final product goal.
- Explain outcomes plainly and concisely; give short, sequential instructions for Windows/KiCad/flashing when useful. Preserve technical detail in documentation. Prefer focused, reviewable changes and evidence over speculative redesign.
- Be cost conscious. Kamen selected the Waveshare ESP32-P4-WIFI6-DB. He owns an ESP32-WROOM and an ESP32-S3-Zero. See docs/CONTROLLER_AND_ELECTRODES.md for P4 integration status. Use one eight-channel ADS1299. Bare-PCB fabrication and hand soldering are intended; delivery is to Bulgaria. Do not equate candidate MPN selection with an order or current stock/price.
- Previous conversations requested commits/pushes/merges during hardware work. Check the current task's scope and repository state; do not interpret historical requests as a requirement to publish every future change or order components.
- Preserve truthful contribution attribution. Conversation history discusses assigning software to Kristian for school documentation; this is not evidence that he implemented software. Firmware and PC software are absent at the handover baseline.

## Evidence and precedence

Use explicit labels: repository-verified, conversation-reported, calculated/assumed, physically measured, or pending. A document claiming a test passed is historical evidence until its inputs and scope are checked. Do not invent measurements, recordings, purchase confirmations or supplier replies.

For A0.5 use saved CAD and `hardware/interface.json`, `hardware/parts.json`, BOM tables, `docs/A0_5_PROTECTION.md` and current validation records. The saved routed PCB is authoritative for copper. Resolve disagreements among source files explicitly. Earlier revision reports retain historical value; their old values and findings do not override newer CAD. In particular, J11.2 is keyed NC, not ground; input pairs are 2 × 100 kΩ, not 2 × 10 kΩ. See `docs/DECISIONS.md` for superseded details.

## Hardware workflow

1. Inspect `git status`, branch and full HEAD SHA before work; preserve user changes. Record the reviewed hardware revision and exact commit.
2. Open `hardware/kicad/neuronic.kicad_pro` with KiCad 9 and its bundled libraries. Review the four schematic sheets, exported connectivity, actual pad maps and saved PCB, not screenshots alone.
3. Change the smallest relevant functional block. Keep catalog/interface/design records, schematic, symbols/footprints, copper, BOM and documentation consistent. Inspect all generated diffs.
4. **Do not regenerate over the routed PCB.** `tools/generate_hardware.py` requires `--overwrite` for existing output and refuses boards with tracks/vias/zones even with that flag. Schematic regeneration can overwrite manual edits. `hardware/routing/` contains historical intermediate jobs; importing them cannot reconstruct the final board.
5. For deliberate copper changes refill zones, run full schematic-parity DRC, review geometry and update revision-bound evidence. Keep In1.Cu a dedicated ground plane with no signal tracks. Do not weaken rules, hide categories or add unexplained exclusions to obtain a pass.
6. Routing imports must use `tools/route_hardware.py` with matching board/dependency hashes, DSN manifest, session `base_design` and explicit session SHA-256. It validates a disposable copy before replacing the board; preserve these guards.
7. Validate using the commands in `docs/CONTEXT.md`. KiCad `pcbnew` normally requires `/usr/bin/python3` on Linux. Missing tools are not passes. Validation scripts write tracked reports and some delete old results before export; run in an isolated copy for read-only/documentation tasks.
8. Archive measured results in `hardware/validation/measurements/` with revision, firmware SHA, fixture, instruments, limits, settings and raw-data reference. Preserve original independent-review reports; append current dispositions elsewhere.
9. Re-export and independently inspect CAM after material CAD changes. Match source/archive hashes, plated slots, hole tolerances, mask and layer order. Fabrication candidates are not ordering approval.

## Acquisition and data rules

The existing firmware README is a specification, not an implemented build. Pin the toolchain/board settings when implementing; no ESP-IDF, PlatformIO or Arduino version is selected yet. Do not import firmware or MQTT architecture from Kamen's unrelated Vouch project.

Use native GPIO numbering, explicit SPI pins and safe disabled startup. Keep acquisition separate from Wi-Fi transmission; bounded queues, raw frames, per-frame timestamps/counters and visible loss/overrun accounting are required. Preserve raw signed ADC codes and configuration metadata before filtering. Never silently interpolate or overwrite raw data. Keep personal recordings/secrets out of Git; `data/` is intended for private local data. ML evaluation must separate full trials/sessions, especially overlapping windows.

## System qualification constraints

A0.5 has no manufactured/qualified board, no proven acquisition and no person-use approval. Digital TXU0304 buffers share ground and provide no galvanic isolation. Battery power and clean ERC/DRC do not establish whole-system safety. Do not connect this unqualified design to a person.

Continue toward a working instrument through design review, controlled fabrication, bench qualification and complete-system qualified review. Preserve the A0.5 mechanical service exclusion requirement: all controller power/ground/GPIO connections must separate before USB can mate, and an inserted USB plug must prevent docking. This is a pending enclosure design, not an existing protection feature. Assess all electrode and external conductive paths, aggregate fault currents, leakage, transients, startup, reference/common mode and bias stability. Initial bench acquisition keeps bias and lead-off disabled. No scalp use is authorized by this handover.

Retain MIT licensing for original work and the notices in `hardware/licenses/` for bundled KiCad assets. Do not silently relicense or claim third-party EEG designs as original KiCad sources.
