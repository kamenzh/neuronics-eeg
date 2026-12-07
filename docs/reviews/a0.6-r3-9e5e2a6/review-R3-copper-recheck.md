<!-- Provenance: independent copper re-review R3 of the A0.6 board-review fixes, delegated
through T3 delegate_task to GPT-6.1 Terra (Codex, reasoning effort xhigh), thread "A0.6
board-review copper re-review (R3)", read-only review of commit 9e5e2a6 from disposable
git-archive exports, returned 2026-12-07. Saved verbatim below this comment; the reviewer's
numbered findings 1-3 are referred to as R3-01 to R3-03, and their dispositions are in
docs/A0_6_BOARD_REVIEW.md. Links to C:/Users/MSI/AppData/Local/Temp are the reviewer's local
scratch files and are not in the repository. -->

**Verdict: release with fixes.** The saved board passes full KiCad DRC, and the fabrication plots match it. Before fabrication, resolve the ambiguous new reference labels, obtain a bounded R32 startup analysis, and confirm the narrow via-to-mask margins with the fabricator.

1. **Medium — ambiguous silkscreen references.** Several new labels sit between two parts. For example, `C1` is at `(89.000, 102.977)`, 2.023 mm from C1 and 1.977 mm from C2; the same pattern occurs through the adjacent capacitor rows. `C137` is at `(113.583, 149.000)`, about 2.0 mm from R76 but 3.7 mm from C137. This can cause assembly or troubleshooting errors despite a clean DRC. Move the labels or add clear association marks, then regenerate the fabrication package. I inspected a board plot and checked positions for more than 20 new references.

2. **Medium — R32’s stated startup guarantee is not established by the cited limits.** [parts-a06.json](</C:/Users/MSI/AppData/Local/Temp/neuron-review-e9785199fc6b4876b2f1afe4d043faaf/new/hardware-a0.6/parts-a06.json:412>) correctly identifies the oscillator’s 87 kΩ pull-up as typical and says no minimum is specified, but then asserts that 3.3 kΩ holds both ADCs in power-down and Y1 off. Using the cited 0.66 V limit, two assumed 10 µA input currents, and a 1%-high 3.333 kΩ R32, the oscillator pull-up would need to be at least approximately **14.8 kΩ** under those assumptions. That bound is not established by the cited typical value. Obtain a guaranteed supplier bound or use a circuit with a bounded default; revise the unconditional claim in the meantime. The 3.3 kΩ change improves the typical divider calculation, but bench measurements alone cannot establish the missing production limit.

3. **Medium — new R41 via has limited mask-registration margin.** The new `SPI_SCLK` via at `(114.9559, 86.3811)` has approximately **0.069 mm nominal clearance** from its 0.30 mm drill edge to R41.2’s mask opening. Its 0.60 mm ring meets that opening. The R141 `ADS_CS2_N` via at `(113.0875, 119.3000)` has approximately 0.150 mm drill-edge clearance to R141.2; its ring is approximately tangent to the opening. Neither drill nominally enters an opening, but these distances do not include fabrication registration and drill tolerances. Ask the fabricator to confirm the combination or increase the margin.

The other nominal ring-to-SMD-mask contacts found are below. Distances are approximate drill-edge clearances in mm; all are on the front side. These are not all new in this commit.

| Via net and position, mm | Pad | Clearance |
| --- | --- | ---: |
| GND `(104.000, 107.140)` | C24.2 | 0.080 |
| GND `(104.000, 177.140)` | C124.2 | 0.080 |
| GND `(96.736, 171.986)` | C131.2 | 0.018 |
| GND `(94.914, 82.136)` | C35.2 | 0.018 |
| GND `(94.914, 152.136)` | C135.2 | 0.018 |
| GND `(98.414, 80.164)` | C27.2 | 0.018 |
| GND `(98.414, 150.164)` | C127.2 | 0.018 |
| GND `(99.050, 82.100)` | C26.2 | 0.025 |
| GND `(99.050, 152.100)` | C126.2 | 0.025 |
| GND `(105.400, 80.150)` | C40.2 | 0.027 |
| GND `(105.400, 150.150)` | C140.2 | 0.027 |
| AVDD_5V `(97.6061, 150.4846)` | C135.1 | 0.140 |
| BUF_ADS_PWDN_N `(118.0875, 103.000)` | U5.11 | 0.063 |

**Checked and found correct**

- At `9e5e2a6b8b29470be64235df5f25047af5b1e149`, KiCad 10.0.7 full DRC reported **0 violations, 0 unconnected items and 0 schematic-parity issues**. Track- and via-dangling checks are enabled as warnings.
- All pad-to-net maps match parent `4290737` across 193 footprints. Only R21, R22, F1 and R141 rotated, each in place by 180°. Their pad nets and routing agree with their functions; the placement CSV records the same rotations. DRC found no courtyard overlap. The rotated parts are non-polarized.
- All 12 recording contacts, REF and BIAS have one direct 0.20 mm F.Cu link from jack to first resistor, without vias. The six changed recording/REF links passed the input-region check; In1.Cu has zero tracks. A sampled comparison of other non-zone copper did not find reduced clearance for those six links; full DRC also passed.
- The old board contained 24 candidate redundant pieces by the supplied containment test. Twenty-three remain covered by final same-net tracks within its 1 µm tolerance; the remaining `BUF_SPI_SCLK` piece belongs to the deliberate stub reroute. DRC found no disconnected pads or dangling tracks, and filled GND zones remain present. Zone areas changed, as expected from the rerouting; this does not independently prove every zone connection under fault conditions.
- The 119 new footprint references and seven new legends are specified at 1.0 mm height and 0.15 mm stroke. Full DRC reported no silkscreen overlap or edge violations. The test-point legends correspond to TP1–TP6; the SW1 legend identifies the power jumper. The association issues above remain.
- R32’s **3.3 kΩ / RC0805FR-073K3L** is consistent in the schematic, board fields, design and parts JSON, BOM, exported netlist, both assembly BOMs and placement CSV.
- Both archive hashes and all manifest-listed source and contained-file hashes match. Fresh exports of all nine Gerbers and both drill files match the ZIP after removing timestamp lines. The independent CAM raster check counted **251 via drills and zero drills reaching front or back mask openings**.

**Limits and tools used**

I did not physically measure a board, establish fabricator tolerances, prove the oscillator’s worst-case pull-up, or exhaustively inspect every silkscreen association and every zone connection. The via clearances are nominal geometry, not manufacturing guarantees.

All board operations used disposable `git archive` exports; the worktree remained unchanged. Commands and tools used were:

- `git status --short --branch`, `git rev-parse HEAD`, `git show`, `git diff`, and `git archive` for both revisions; PowerShell and `tar` for the exports.
- `kicad-cli pcb drc --schematic-parity --severity-all`; `pcb export gerbers` with the nine board layers and `--subtract-soldermask`; `pcb export drill` with separate plated and non-plated Excellon files; and `pcb export pdf` for the board plot.
- KiCad Python/`pcbnew` with the disposable [review.py](</C:/Users/MSI/AppData/Local/Temp/neuron-review-e9785199fc6b4876b2f1afe4d043faaf/review.py>), [silk.py](</C:/Users/MSI/AppData/Local/Temp/neuron-review-e9785199fc6b4876b2f1afe4d043faaf/silk.py>), [cleanup.py](</C:/Users/MSI/AppData/Local/Temp/neuron-review-e9785199fc6b4876b2f1afe4d043faaf/cleanup.py>) and [clearance.py](</C:/Users/MSI/AppData/Local/Temp/neuron-review-e9785199fc6b4876b2f1afe4d043faaf/clearance.py>), plus short `pcbnew` geometry queries.
- The exported `check_routing_a06.py` and `check_cam_via_mask_a06.py`; Gerbonara 1.6.3 and PyMuPDF were installed into the disposable directory for the CAM check. Python `hashlib`/`zipfile`, `rg`, and a rendered PDF inspection supported the remaining checks.
