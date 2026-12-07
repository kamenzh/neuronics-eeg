# A0.6 fabrication candidate

Engineering review package for the routed A0.6 board. **Not an order:** nothing
has been uploaded or submitted, and the "Before I order" items in
[A0_6_HANDOFF.md](../../../docs/A0_6_HANDOFF.md) still apply.

| File | Contents |
| --- | --- |
| `Neuronic-A0.6-bare-board-review.zip` | 9 X2 Gerbers (F.Cu, In1.Cu, In2.Cu, B.Cu, both masks, both legends, Edge.Cuts), separate PTH and NPTH Excellon files in absolute mm, `Shop-notes.txt` |
| `Neuronic-A0.6-hand-assembly.zip` | `Placement-top.csv` (181 placements; DNP C15 and R72 excluded), `BOM-grouped.csv` (37 groups, 183 parts, 181 fitted), `BOM-by-reference.csv`, `Assembly-top.pdf` (whole board plus four enlarged detail pages), `Assembly-top-kicad-fab.pdf` (KiCad's own F.Fab plot, as a cross-check), `Polarity-notes.txt` |
| `manifest.json` | SHA-256 of the board, schematics and project (as Git stores them, LF line ends), both archives and every file inside them (exact bytes) |
| `Shop-notes.txt` | Stack-up proposal, finished hole sizes, slots, tenting, finish and quote notes |
| `verify_cam.py` | Independent re-read of the extracted Gerbers and drills with Gerbonara 1.6.3 |

Source: `hardware-a0.6/kicad/neuronic_a06.kicad_pcb`, SHA-256
`867f897bfabb03027c2526dca24e95178c0aec922961aeb45f84dede0eca66bf` (the commit after
`9e5e2a6` that fixed re-review R3, after the 2026-12-07 board review: straight
electrode links, three mirrored parts turned, no via in any pad, stray pieces
removed, silkscreen references placed beside their own parts and legends, R32
3.3 kΩ, the R41 via moved for mask margin; [board review](../../../docs/A0_6_BOARD_REVIEW.md)). Source hashes are
of the file with CRLF folded to LF, which is the Git blob, so they do not depend on
checkout line endings (review R-04). Plotted by
`hardware-a0.6/tools/export_fab_a06.py` with `kicad-cli` 10.0.7. The tool refuses to
plot unless schematic-parity DRC reports 0 violations, 0 unconnected items and 0
parity findings, and it checks that all 9 Gerbers and both drill files exist.

## Checks run (2026-12-07, on this board)

Re-run on `9e5e2a6` after the board review, and again after the R3 fixes (silkscreen
references placed again, R41 via moved 0.08 mm, three lines added to `Shop-notes.txt`
asking the fabricator to confirm 15 via-to-mask margins): DRC gate 0 / 0 / 0;
`verify_cam.py` passed with 286 plated round holes (251 vias), 28 slots, 4 NPTH and
no In1 tracks; `check_cam_via_mask_a06.py` finds **no** via drill in any mask opening
(251 scanned); all 8 source and 18 contained-file hashes match `manifest.json`.
Track segments are now F.Cu 1028, In2.Cu 80, B.Cu 110 (1218). The paragraphs below
are the Milestone 6 record and keep its numbers.


- **DRC gate:** 0 / 0 / 0 [repo]. Full `--severity-all` DRC on a copy: 0 errors,
  0 warnings, 0 unconnected, 0 parity.
- **Manifest:** all 12 files of the extracted bare-board ZIP and all 6 files of the
  hand-assembly ZIP match `manifest.json`.
- **`verify_cam.py`** on the extracted bare-board ZIP passed. It found 9 X2 plots
  with layer order L1–L4 and project A0.6, and a closed 90 × 142 mm outline. It
  found 294 plated round holes (259 vias of 0.30 mm), 28 plated jack slots and 4
  nonplated 2.70 mm mounting holes. The 14 jack signal holes are at 10 mm pitch.
  J11, SW1, J12 and J17 holes sit on their pads, and all 128 ADC mask openings
  equal their pads. R50–R53 have the expected nets and J11 pin 2 is unconnected.
  There are no tracks on In1.Cu. Track segments per layer: F.Cu 1064, In2.Cu 80,
  B.Cu 119, which totals 1263 and matches the board. Gerbonara warns that KiCad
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
- **Vias in pads** (review R-01): `tools/check_cam_via_mask_a06.py` rasterises
  the extracted mask and drill plots at about 0.02 mm per pixel. It finds 2 of the
  259 via drills reaching a mask opening, both on F.Mask: (114.956, 87.981) in
  R41 pad 2 and (115.262, 118.65) in R141 pad 2. These are the two accepted
  exceptions of routing check 10. On the previous package (`4977e6b`) it finds
  9, which are the same 9 the board-side scan found.
- **Silkscreen:** footprint strokes are 0.15 mm and board text 1.0 mm / 0.15 mm,
  inside the JLCPCB limits recorded in `validation/jlc-capability-a06.json`.

## Assembly notes

- **C15 (10 pF C0G) is DNP at first assembly**: absent from the placement file,
  marked DNP in both BOMs and crossed out on the drawing. The routed-copper
  estimate is −4.3 pF; keep the part as trim stock. Bench plan §7 decides C15
  and, if needed, C9 220 pF ([routing record](../../../docs/A0_6_ROUTING.md)).
- R72 is DNP (internal-clock fallback only).
- No via lies inside any pad. The vias formerly in R41 and R141 pad 2 were moved
  out by the board review (K-04, K-05); bench step 0.5 only confirms it, and step
  1.11 still measures through each resistor to its ADC pin.
- **SW1 is a bare 2-pin header**: fit a 2.54 mm jumper shunt (or a wired switch)
  to connect the battery (review E2-11; bench steps 0.6 and 1.12).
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
python -I hardware-a0.6/tools/check_cam_via_mask_a06.py <extracted folder> <scratch folder>   # also pymupdf
```

Gerber files carry a plot date, so archive hashes change on every re-plot;
compare a re-plot with this manifest file by file, not by archive hash.
