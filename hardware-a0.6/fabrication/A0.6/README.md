# A0.6 fabrication candidate

Engineering review package for the routed A0.6 board. **Not an order:** nothing
has been uploaded or submitted, and the "Before I order" items in
[A0_6_HANDOFF.md](../../../docs/A0_6_HANDOFF.md) (once written) still apply.

| File | Contents |
| --- | --- |
| `Neuronic-A0.6-bare-board-review.zip` | 9 X2 Gerbers (F.Cu, In1.Cu, In2.Cu, B.Cu, both masks, both legends, Edge.Cuts), separate PTH and NPTH Excellon files in absolute mm, `Shop-notes.txt` |
| `Neuronic-A0.6-hand-assembly.zip` | `Placement-top.csv` (182 placements, R72 DNP excluded), `BOM-grouped.csv` (36 groups, 183 parts), `BOM-by-reference.csv`, `Assembly-top.pdf`, `Polarity-notes.txt` |
| `manifest.json` | SHA-256 of the board, schematics and project, both archives and every file inside them |
| `Shop-notes.txt` | Stack-up proposal, finished hole sizes, slots, tenting, finish and quote notes |
| `verify_cam.py` | Independent re-read of the extracted Gerbers and drills with Gerbonara 1.6.3 |

Source: `hardware-a0.6/kicad/neuronic_a06.kicad_pcb`, SHA-256
`abdce71285ff98effe80d1ed91a6f52de5c562c999e9acbe70bb121b7c977de9` (commit `cb350f3`),
plotted by `hardware-a0.6/tools/export_fab_a06.py` with `kicad-cli` 10.0.7. The
tool refuses to plot unless schematic-parity DRC reports 0 violations, 0
unconnected items and 0 parity findings, and it checks that all 9 Gerbers and both
drill files exist.

## Checks run (2026-12-07)

- **DRC gate:** 0 / 0 / 0 [repo].
- **Manifest:** every archive and every file inside matches `manifest.json`.
- **`verify_cam.py`** on the extracted bare-board ZIP passed. It found 9 X2 plots
  with layer order L1–L4 and project A0.6, and a closed 90 × 142 mm outline. It
  found 286 plated round holes (251 vias of 0.30 mm), 28 plated jack slots and 4
  nonplated 2.70 mm mounting holes. The 14 jack signal holes are at 10 mm pitch.
  J11, SW1, J12 and J17 holes sit on their pads, and all 128 ADC mask openings
  equal their pads. R50–R53 have the expected nets and J11 pin 2 is unconnected.
  There are no tracks on In1.Cu. Track segments per layer: F.Cu 1051, In2.Cu 76,
  B.Cu 107, which totals 1234 and matches the board. Gerbonara warns that KiCad
  writes `G90` after the drill header. This is harmless; A0.5 had the same warning.
- **Visual re-read:** the four copper Gerbers were rendered with Gerbonara and
  inspected. In1.Cu is a solid plane from x = 69 mm with antipads only around
  non-GND holes. In2.Cu is a GND pour cut only by its 76 crossover tracks. B.Cu
  shows the BIASINV_U6 guard pour.

## Assembly notes

- **C15 (10 pF C0G) is listed in the BOM as trim stock but is left off at first
  assembly.** The routed-copper estimate is −4.3 pF; bench plan §7 decides C15
  and, if needed, C9 220 pF ([routing record](../../../docs/A0_6_ROUTING.md)).
- R72 is DNP (internal-clock fallback only).
- Polarity and orientation for every polarized part are in `Polarity-notes.txt`.

## Pending

- Supplier DFM and CAM acceptance, the board quote (over 100 × 100 mm), surface
  finish choice and fabricator stack-up confirmation.
- The 0.12 mm silkscreen strokes from KiCad library footprints may print thin
  (JLCPCB 0.15 mm); A0.5 recorded the same.
- Physical fit of the 14 jacks, J11 and the harness: see the handoff.

## Re-run

```powershell
& "C:/Program Files/KiCad/10.0/bin/python.exe" hardware-a0.6/tools/export_fab_a06.py
# extract Neuronic-A0.6-bare-board-review.zip to an empty folder, then
python -I hardware-a0.6/fabrication/A0.6/verify_cam.py <extracted folder>   # needs gerbonara==1.6.3
```

Gerber files carry a plot date, so archive hashes change on every re-plot;
compare a re-plot with this manifest file by file, not by archive hash.
