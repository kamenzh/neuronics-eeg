# A0.6 fabrication candidate

Engineering review package for the routed A0.6 board. **Not an order:** nothing
has been uploaded or submitted, and the "Before I order" items in
[A0_6_HANDOFF.md](../../../docs/A0_6_HANDOFF.md) still apply.

| File | Contents |
| --- | --- |
| `Neuronic-A0.6-bare-board-review.zip` | 9 X2 Gerbers (F.Cu, In1.Cu, In2.Cu, B.Cu, both masks, both legends, Edge.Cuts), separate PTH and NPTH Excellon files in absolute mm, `Shop-notes.txt` |
| `Neuronic-A0.6-hand-assembly.zip` | `Placement-top.csv` (181 placements; DNP C15 and R72 excluded), `BOM-grouped.csv` (36 groups, 183 parts, 181 fitted), `BOM-by-reference.csv`, `Assembly-top.pdf` (whole board plus four enlarged detail pages), `Assembly-top-kicad-fab.pdf` (KiCad's own F.Fab plot, as a cross-check), `Polarity-notes.txt` |
| `manifest.json` | SHA-256 of the board, schematics and project, both archives and every file inside them |
| `Shop-notes.txt` | Stack-up proposal, finished hole sizes, slots, tenting, finish and quote notes |
| `verify_cam.py` | Independent re-read of the extracted Gerbers and drills with Gerbonara 1.6.3 |

Source: `hardware-a0.6/kicad/neuronic_a06.kicad_pcb`, SHA-256
`dfe8578e60157d5edf1fa3014e2a28f5ae73a83a6c8328142fc132103e908ed8` (after the
Milestone 6 fixes: copper as at `f21fc47`, plus the C15 part-number field of review E-01), plotted by
`hardware-a0.6/tools/export_fab_a06.py` with `kicad-cli` 10.0.7. The tool refuses to
plot unless schematic-parity DRC reports 0 violations, 0 unconnected items and 0
parity findings, and it checks that all 9 Gerbers and both drill files exist.

## Checks run (2026-12-07, on this board)

- **DRC gate:** 0 / 0 / 0 [repo]. Full `--severity-all` DRC on a copy: 0 errors,
  0 warnings, 0 unconnected, 0 parity.
- **Manifest:** all 12 files of the extracted bare-board ZIP and all 6 files of the
  hand-assembly ZIP match `manifest.json`.
- **`verify_cam.py`** on the extracted bare-board ZIP passed. It found 9 X2 plots
  with layer order L1–L4 and project A0.6, and a closed 90 × 142 mm outline. It
  found 293 plated round holes (258 vias of 0.30 mm), 28 plated jack slots and 4
  nonplated 2.70 mm mounting holes. The 14 jack signal holes are at 10 mm pitch.
  J11, SW1, J12 and J17 holes sit on their pads, and all 128 ADC mask openings
  equal their pads. R50–R53 have the expected nets and J11 pin 2 is unconnected.
  There are no tracks on In1.Cu. Track segments per layer: F.Cu 1058, In2.Cu 80,
  B.Cu 114, which totals 1252 and matches the board. Gerbonara warns that KiCad
  writes `G90` after the drill header. This is harmless; A0.5 had the same warning.
- **Visual re-read** (Milestone 5, board `abdce712…`): the four copper Gerbers
  were rendered and inspected. In1.Cu is a solid plane from x = 69 mm with
  antipads only around non-GND holes, In2.Cu a GND pour cut only by its crossover
  tracks, and B.Cu shows the BIASINV_U6 guard pour. Milestone 6 added 7 AVDD_5V
  vias and moved short runs of AVDD_5V, SPI_MOSI and HOST_ADS_RESET_N (1234 → 1252
  track segments; [routing record](../../../docs/A0_6_ROUTING.md)). Those changes
  were checked by DRC, the routing checks and `verify_cam.py`. The re-plotted
  B.Cu and In2.Cu Gerbers were also rendered with Gerbonara and PyMuPDF (scratch
  script, not committed) and inspected around the moved runs. SPI_MOSI's B.Cu run
  at x = 109.9 mm lies over unbroken In2 pour, and HOST_ADS_RESET_N leaves J11
  between pins 7 and 9 with visible clearance to both pads.
- **Silkscreen:** footprint strokes are 0.15 mm and board text 1.0 mm / 0.15 mm,
  inside the JLCPCB limits recorded in `validation/jlc-capability-a06.json`.

## Assembly notes

- **C15 (10 pF C0G) is DNP at first assembly**: absent from the placement file,
  marked DNP in both BOMs and crossed out on the drawing. The routed-copper
  estimate is −4.3 pF; keep the part as trim stock. Bench plan §7 decides C15
  and, if needed, C9 220 pF ([routing record](../../../docs/A0_6_ROUTING.md)).
- R72 is DNP (internal-clock fallback only).
- Polarity and orientation for every polarized part are in `Polarity-notes.txt`;
  the drawing marks pin 1 with a black dot.

## Pending

- Supplier DFM and CAM acceptance, the board quote (over 100 × 100 mm), surface
  finish choice and fabricator stack-up confirmation.
- Physical fit of the 14 jacks, J11 and the harness: see the handoff.

## Re-run

```powershell
# System Python 3 with matplotlib (the tool calls kicad-cli and KiCad's Python itself):
python hardware-a0.6/tools/export_fab_a06.py
# extract Neuronic-A0.6-bare-board-review.zip to an empty folder, then
python -I hardware-a0.6/fabrication/A0.6/verify_cam.py <extracted folder>   # needs gerbonara==1.6.3
```

Gerber files carry a plot date, so archive hashes change on every re-plot;
compare a re-plot with this manifest file by file, not by archive hash.
