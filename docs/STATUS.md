# Neuronic status and continuation plan

Updated 2026-12-01 for documentation migration. Inspected repository baseline: `main` at **`77c3dc5cde632337d13722d3eafaf4a7848c5183`**, A0.5, dated 2026-11-21. This differs from the earlier A0.3 review target `577aad8a8dee0c60e3b7e949f6b8f7cf200fe180`. The GitHub branch API and local clone agreed at inspection time. Read `CONTEXT.md` and `DECISIONS.md` before continuing.

## Controller update, 2026-12-06

Kamen selected the ESP32-P4-WIFI6-DB. Documentation reviewed against the A0.5 interface at repository commit `04d789c10dda1155229225005b5dcf294d67979a`. P4 purchase, GPIO assignments, protected supply, USB service exclusion, firmware and bench verification are pending. Existing validation covers the saved EEG board and historical Nano interface. [Controller integration record](CONTROLLER_AND_ELECTRODES.md)

## Present outcome

There is a routed KiCad design, candidate BOM, detailed reviews, calculated models and revision-bound fabrication/assembly packages. **There is no manufactured board, verified EEG recording, acquisition firmware build, PC recorder or trained classifier in the inspected project.** The target remains a working eight-channel wireless EEG instrument; hardware/software/system qualification is unfinished. Current documents explicitly leave manufacturing readiness and body-connection approval false.

No new hardware measurements were made during this handover. No functionality changed: only `AGENTS.md`, `docs/CONTEXT.md`, `docs/DECISIONS.md` and this file were created. Historical test results below are identified as such; they must not be presented as a fresh full engineering review.

## Completed and repository-verified

- Consolidated project with KiCad project, four editable schematic sheets, authoritative saved four-layer routed PCB and portable symbol/footprint bundle.
- One ADS1299, full eight channels, shared reference and bias; historical Nano interface and explicit native-GPIO/acquisition contract.
- A0.3 routing, default-pull, buffered-interface, capacitance and socket-slot improvements; independent November 17 review/evidence integrated in `1367dec0899dac2f102ababbc832da4221518e8a`.
- November 19 read-only connector/CAD audit and corrected BOM prose; actual plug fit remains open.
- A0.4 header hole corrections, rail discharge and strict footprint-filter warning corrections.
- A0.5 larger contact resistors/revised filter capacitors, second AVDD bleed, lower-resistance PTC, keyed J11 pin 2 and pending mechanical USB-service exclusion requirement.
- Candidate BOM: 110 electrical components, 29 groups, 27 distinct MPNs; four mechanical mounting holes excluded from purchasing count.
- Checked A0.5 fabrication and assembly candidates with source/archive/CAM SHA-256 manifests. Files are for engineering/fabricator review, not an order release.

## Recorded validation at A0.5

Sources: `hardware/validation/STATUS.md`, `cli-checks.json`, `connectivity-checks.json`, `board-net-checks.json`, `routing-checks.json`, `electrical-review.json`, `contact-faults.json`, `input-model.json`, `workflow-tests.txt` and `hardware/fabrication/A0.5/manifest.json`.

| Check/result | Recorded outcome | Practical scope |
| --- | --- | --- |
| KiCad version | 9.0.2 | Historical validation environment |
| ERC / full schematic-parity DRC | Pass; zero DRC violations/unconnected items reported | Saved source consistency, not analog or body safety |
| Netlist audit | 613/613 | Pin/net/interface contracts from exported netlist |
| Saved PCB pad/footprint checks | 451 checks, no issues; 114 footprints incl. H1–H4 | Pad/net parity; not a separate proof of every circuit assumption |
| Routing boundary checks | 5/5 | In1 plane/no signal tracks, filled zones, digital net presence/location |
| Copper | 1,187 segments, 124 vias, 2 filled GND zones | F.Cu 726, In2.Cu 146, B.Cu 315 track segments |
| Workflow regressions | 9/9 | Specific generator/stale export/routing import failure guards |
| Positive DC contact-fault model | 138 cases; maximum 0.2380112258737444 V AVDD (upward status rounding 0.2381 V) | VIN=0, stated positive sources/resistor faults/allowances; excludes person safety/transients/negative injection |
| Input/electrical calculations | Conditional models present | Ideal RC/noise/leakage/CMRR sensitivity, assumed power/thermal/capacitance; not bench measurements |
| CAM parsing | Gerbonara 1.6.3, exported Gerber/Excellon checks recorded | Shop acceptance, actual assembly and system tests remain pending |
| Readiness flags | `automated_checks_passed=true`, `manufacture_ready=false`, `body_connection_approved=false` in their respective records | Preserve separate readiness judgments |

A0.5 board SHA-256: `3e22da14cb6ec7fafa9863948aa802ddc6d9ecb2198c21ddf5f4b601b9114fc4`.

A0.5 fabrication files under `hardware/fabrication/A0.5/`:

| File | Recorded SHA-256 |
| --- | --- |
| `Neuronic-A0.5-bare-board-review.zip` | `6c95ed6294f626c8085507f150a5a801014573480e8f8d18c3373a8bbf65baf5` |
| `Neuronic-A0.5-hand-assembly.zip` | `6e34756c4f516ed578bc10d65fcfbf80220ff7930a087f33fcf1be0bc4f258d3` |

Bare-board archive has nine X2 plots, separate plated/nonplated metric Excellon files and shop notes. The optional KiCad job summary was omitted because it mislabeled inner layers L5/L7; actual plot X2 headers give L1/L2/L3/L4. Gerbonara emitted a G90 placement warning on drill headers but decoded coordinates/tools/slots correctly according to the package record. Assembly placements are mm, top view, Y increasing upward. Check `manifest.json`, `README.md`, `Shop-notes.txt` and `verify_cam.py` before using them.

Historical comparison: A0.3 was 573 connectivity/442 pad checks, 1,181 segments, 123 vias, 107 components/25 groups/23 MPNs, board hash `56e3c25c3cbefbf489e86c24db1670b0620a263d7c0c5adaea14d672e3de33b5`. A0.4 was 581/448, 1,185 segments, 123 vias and 109 components. A0.3 strict-category findings included 13 footprint-filter warnings; A0.4 documents their correction. Do not mix these counts/hashes or report all old warnings as current defects.

## Known gaps and unresolved issues

| Item | Current state | Next concrete evidence |
| --- | --- | --- |
| Sino-k ↔ P1 mating | Planned SGE117DN leads unpurchased; inquiry pending in last available records | Obtain exact plug/shroud drawing or reply, then inspect first actual lead/socket pair, seating and adjacent-plug/enclosure clearance |
| Mechanical/process fit | Socket slots/header hole decisions documented | Fabricator finished-hole/slot tolerance acceptance; coupon/sample fit and extraction support |
| Complete-system protection | Open; common-ground design has no isolation | Qualified normal/single-fault source/return and aggregate-current review; implemented enclosure/service exclusion and physical leakage/fault evidence |
| Power-off/transient protection | Positive DC subset improved, broader behavior unmeasured | Host-only/AFE-only, all power orders, slow discharge, brownout, restart, negative/transient injection on reviewed current-limited dummy fixture |
| Power/thermal/battery | Candidate budgets and parts only | Warm PTC resistance, inrush, pack and P4 supply droop during radio, regulator input/output/ripple, temperature inside enclosure |
| Reference/VCAP | Layout/bulk capacitance improved, model only | Effective capacitance, VCAP1 >1.1 V readiness, reference settling/noise over temperature/supply |
| Shared REF/analog quality | RC/leakage/impedance sensitivity; no actual noise/CMRR | All-channel differential signals, offsets/headroom, balanced/imbalanced common-mode tests, radio off/on |
| Bias | 1 MΩ/1.5 nF candidate, disabled for initial acquisition | Reviewed load/feedback model, cable-capacitance sweep, settling/oscillation and disconnect/overload recovery |
| Digital edges/routing | No established fatal current copper defect | Receiver/source timing, ringing/overshoot and stable frames; revise routing only when justified |
| Firmware | Specification only | Pinned build, verified startup/register dump/readback, test/short modes, sign/counter/protocol validation and DRDY timing |
| Receiver | Specification only | Raw eight-channel recording with acquisition/arrival timestamps, session/configuration metadata and loss/duplicate/reorder reports |
| Procurement | Candidate MPNs, old stock/price concerns; no order record | Fresh genuine-source availability, quantities/cut tape, shipping/tax and offboard cost comparison after design release |
| Experiments/ML | No recording/model | Approved system, repeatable alpha with artifacts checked; later montage/task/baseline and held-out-session evaluation |

No supplier reply, physical measurements, firmware binaries or successful EEG dataset are available in the inspected project sources. Do not borrow “working station/badge” results from the unrelated Vouch project. Future agents must ask for or inspect new evidence if Kamen says the physical state has changed.

## Documentation inconsistencies to avoid carrying forward

`docs/START_HERE.md`, `WORKSPACE.md`, `SYSTEM_ACCEPTANCE_PLAN.md`, `DESIGN_DECISIONS.md`, `REVIEW_BLOCKERS.md` and routing guides retain A0.2/A0.3/A0.4 passages. Some say no fabrication files exist, pin 11 is NC, or current inputs are 10 kΩ/1 nF. These are superseded by A0.5 source/current section notices. This migration intentionally adds only the four requested files and does not rewrite the historical documents. In future maintenance clarify current pointers without retroactively altering old evidence.

A0.3's IR-10 stale BOM prose is closed; its historical 107-component count is not A0.5. J12 tolerance is unilateral 1.00 +0.05/−0, not the old ±0.05 transcription. Initial design-confirmation wording that deferred CAM was followed by Kamen's later request to prepare files and the actual A0.4/A0.5 packages. Existence of those exports does not mean manufacturer choice/order/system acceptance is complete.

## Ordered continuation

1. Read the handover and latest A0.5 protection/interface/fabrication sources, inspect working tree and fetch current upstream SHA. Reconcile any changes since this baseline. Confirm the P4 board revision and power entry and obtain any new Sino-k reply/purchase evidence.
2. Close design-stage mechanical and complete-system protection questions with appropriate qualified review; define objective limits and fixture methods before testing. Finish the service carrier/keyed harness design rather than assuming it exists.
3. In parallel implement the specified acquisition firmware and minimal raw PC recorder, using a newly pinned toolchain and documented packet/data format. Start disabled, require explicit bench command, validate signed boundaries/status/counter wrap/corruption and expose timing/loss errors. No classifier needed for this milestone.
4. Review the exact four-layer shop process, finished slots/holes, mask/finish, CAM preview and delivered cost. Freeze BOM/harness/enclosure choices and source/archive hashes. Re-export if CAD changes; keep release/order decisions explicit. Do not order from the stale spreadsheet or approximate prices.
5. Assemble/inspect a controlled small prototype. Run `docs/BENCH_TEST_PLAN.md` and the independent review `VERIFICATION_PLAN.md` without a person: rails/reference/VCAP, all power states, internal test, shorted inputs, calibrated external differential sources at valid common mode, gain/offset/crosstalk, timing/radio, noise/CMRR and then reviewed bias tests.
6. Record at least 60 s per noise condition and a ten-minute integrity run. Development goals are ≤1 µV RMS input-referred over documented 0.5–40 Hz, ≥60 dB CMRR at 50/60 Hz on a balanced fixture and no unexplained data loss in the ten-minute run. These are proposed goals, not achieved performance or blanket imbalance limits. Include 5/50 kΩ imbalance and 0.5/1/5 nF loads as characterization. Retain raw line-frequency content; notch filtering must not hide a failure.
7. Complete qualified assembled-system review against agreed protection/normal/fault requirements before person connection. A bench pass does not close this gate. Then demonstrate repeatable alpha and advance to task-specific BCI with an idle state and artifact controls. Robotics follows, with appropriate separate control safeguards.

At every significant change update these context/status/decision records, detailed block documentation and revision-bound evidence. Keep unperformed work pending and distinguish calculations from actual measurements.
