# A0.6 routing record (Milestones 4 and 6, board review of 2026-12-07)

How the A0.6 copper was made and checked. The saved board
`hardware-a0.6/kicad/neuronic_a06.kicad_pcb` is authoritative and now holds
routed, locked copper: never regenerate it (`generate_a06.py` refuses) and never
replay a router session over it. Architecture constraints are in
[A0_6_ARCHITECTURE.md](A0_6_ARCHITECTURE.md); the run history is in
[A0_6_RUN_PLAN.md](A0_6_RUN_PLAN.md).

Evidence tags: **[repo]** measured from the saved CAD by a committed tool,
**[calc]** estimate, **[pending]** needs a bench or fabricator result.

## Result

| Check | Result | Tool |
| --- | --- | --- |
| Full schematic-parity DRC (`kicad-cli` 10.0.7, `--severity-all`) | 0 errors, 0 warnings, 0 unconnected, 0 parity findings [repo] | `kicad-cli pcb drc --schematic-parity` on a scratch copy |
| Layout rules | 10/10 [repo], one bounded deviation (ADS_START), below. No via-in-pad exceptions since the board review (K-04, K-05) | `tools/check_routing_a06.py` → `validation/routing-checks-a06.json` |
| JLCPCB published limits | all copper, drill, mask, plane and silkscreen items inside the limits (silkscreen strokes raised to 0.15 mm in Milestone 6) [repo] | `tools/check_jlc_a06.py` → `validation/jlc-capability-a06.json` |
| A0.5 preserved | 134 files identical to `2cc0529`, no change outside `hardware-a0.6/` and `docs/` [repo] | `tools/check_a05_preserved.py` |
| Preview | `validation/pcb-routed.png` (F.Cu, In2.Cu, B.Cu) | `tools/preview_routed_a06.py` |

Board inventory after the 2026-12-07 board review: 90.05 × 142.05 mm, 4 layers,
1218 tracks (F.Cu 2133.5 mm, In2.Cu 632.6 mm, B.Cu 498.0 mm, In1.Cu none), 251 vias of
0.3/0.6 mm, track widths 0.15/0.2/0.25/0.3 mm. After Milestone 6 it had 1263 tracks
(F.Cu 2159 mm, B.Cu 516 mm) and 259 vias. Zones: In1.Cu solid GND plane, In2.Cu GND pour, B.Cu GND
guard under `BIASINV_U6`.

## Method

All steps went through guarded tools that edit a disposable copy, refill zones,
run full-parity DRC and write the working board only if nothing got worse; each
write leaves a `.pre-hand-*` / `.pre-import-*` backup beside the board (untracked).

1. **Seeded copper** (`seed_a06.py`, commit `c1e2b37`): the A0.5 shared-reference
   bus pattern, the REF trunk to C9/C15, AVDD pins 1–4, the A0.5 ADC power-cluster
   copper for U1 and U6 (net-mapped) and the GND via fanout.
2. **Freerouting v2.1.0** (SHA-256 verified, pass limit patched to 25 as for A0.5)
   through `route_a06.py export/import`:
   - job 3 session `502bd446d9b5b9ca5d2137b0473e63c531f9ef4f84886d6b1d2e20941917d2d1`
     (commit `f6efbd5`): 16 connections left;
   - job 5 session `fdce1db9e1349838ccaee8b489355c58c6f824ac8f374709349a18a8152ece05`
     (commit `e425673`), routed around locked copper: 11 left.
3. **Declared hand routes** in `tools/handroute_a06.py` (`ROUTES`) and maze
   proposals in `tools/handroutes-a06.json` (from `maze_a06.py`, a 0.1 mm grid A*
   over F.Cu, In2.Cu and B.Cu with the board clearances plus 0.03 mm). Every item
   is written out in millimetres, so the added copper is reviewable in Git.

| Route | What it does | Commit |
| --- | --- | --- |
| `biasinv_u1` | A0.5 U1 pin 61 → R20 copy | `9a48d1b` |
| `avdd_u6_pins` | Router's U1 under-package AVDD route shifted +70 mm to U6 | `9a48d1b` |
| `biasinv_u6` | U6 pin 61 → In2.Cu column x = 89.8 mm → R58 beside U1 (C3, review b F-05) | `9a48d1b` |
| `u6_inputs_pins_6_8_10` | U6 input escapes copied from U1's geometry (+70 mm) | `a310df5` |
| maze routes | SPI_SCLK, GPIO3_PD, BUF_ADS_PWDN_N, CLKSEL_U6, SPI_MOSI, BUF_SPI_SCLK, ADS_RESET_N, ADS_CS2_N, GPIO2_PD | `0222132`, `a310df5`, `f22263a` |
| `cs1_via_drop` | Moves an ADS_CS1_N via to free the F.Cu row for GPIO2_PD | `f22263a` |
| `pwdn_u6_via_move` | Moves U6's ADS_PWDN_N via from in front of pin 37 to (107.05, 165.3) | `cb350f3` |
| `clk_u6_escape` + `maze_ADS_CLK_u6` | U6 pin 37 → via (107.2, 163.6) → B.Cu → via → F.Cu to the R70/R71 node (`maze_a06.py route 0 --start-via 107.2,163.6 --via-cost 40`) | `cb350f3` |
| `tidy_dangling` | Removes four dangling vias and their stubs (below) | `cb350f3` |
| `twin_AVDD_5V_*` (7, in the JSON) | A second AVDD_5V via beside seven single vias, with stubs on every layer the original via joins (`maze_a06.py twin`; review L-01) | `c126873` |
| `mosi_off_pwdn` | SPI_MOSI B.Cu run moved from x = 107.9625 to x = 109.9 mm, off In2 ADS_PWDN_N (review L-02) | `c55242f` |
| `reset_off_cs1` | HOST_ADS_RESET_N leaves the J11 column channel between J11.7 and J11.9, off In2 HOST_ADS_CS1_N (check 9) | `c55242f` |
| `dnp C15` | Footprint attribute only, matching the schematic (review L-03) | `3886f78` |
| `silk-min` | 501 footprint silkscreen strokes 0.12 → 0.15 mm, board and bundled library together (review L-05) | `f21fc47` |
| `twin2_AVDD_5V_94.90_99.45`, `twin2_AVDD_5V_94.90_169.45` | Remove the two L-01 twins that had landed inside the C31.1 and C131.1 pads, with their stubs, and place them again 0.80 mm away outside every mask opening (`maze_a06.py twin --replace`; review R-01) | `0397714` |
| `move_*` (5, in the JSON) | Move five router vias out of the pads they sat in (C30.2 GND, R31.1 and R44.2 ADS_RESET_N, R41.1 BUF_SPI_SCLK, R46.1 BUF_ADS_PWDN_N): a new via 0.5–1.8 mm away, a stub from the old position on every layer it served, the old via removed (`maze_a06.py twin --move`; review R-01) | `0397714` |
| `twin_AVDD_5V_134.93_139.10` | Second via for the TP5 test-point branch (review R-02) | `0397714` |
| `jack_inputs_direct` | Six contact links (CONTACT_3, 8, 9, 11, 12 and REF) had detoured through vias, CONTACT_9 in a 15 mm loop. All 14 jack-to-resistor links are now straight 3.06 mm F.Cu tracks (board review K-01) | `9e5e2a6` |
| `bias_resistors_flip`, `fuse_flip` | R21/R22 and F1 were placed mirrored, so their traces crossed. Each part is rotated 180° in place and its two connections re-made directly (K-02, K-03) | `9e5e2a6` |
| `k_r41_via_out` | The SPI_SCLK via inside R41 pad 2 moved 1.6 mm up, out of the pad, with an F.Cu and a B.Cu stub (K-04; was review R-01's first exception) | `9e5e2a6` |
| `r141_flip` (`k_r141_buf`, `k_r141_ads`) | R141 rotated 180°, so BUF_ADS_CS2_N no longer wraps it (6.9 → 3.4 mm) and the ADS_CS2_N via leaves pad 2. ADS_CS2_N re-routed with 4 vias instead of 6 (`maze_a06.py route --res 0.05`; K-05, was the second exception) | `9e5e2a6` |
| `k_buf_sclk_stub` + `tidy-overlaps` | Replaces the BUF_SPI_SCLK overshoot stub with one straight piece (R2-03), then removes 23 track pieces lying wholly inside a same-net track or of zero length (K-06) | `9e5e2a6` |
| `silk-labels`, `silk-refs` | Legends for the test points and the SW1 power jumper; reference designators on F.Silk for the 119 parts where one fits clear of pads, vias and other silkscreen (K-07, K-08) | `9e5e2a6` |
| `field R32 …` | R32 value 10k → 3.3k (footprint field only, matching the schematic; review E2-08) | `9e5e2a6` |
| `silk-refs --redo` | Removes the 119 references and places them again only where each is clearly nearest its own part (distance to own pads ≤ 0.6 × distance to any other part; it may sit inside its own courtyard): 108 placed, 46 left to the assembly drawing (re-review R3-01, K-08) | R3 commit |
| `r41_via_up` | The SPI_SCLK via beside R41 pad 2 moved 0.08 mm up to (114.956, 86.305), 0.205 mm from R42.2: drill edge to the R41.2 mask opening 0.069 → 0.145 mm (re-review R3-03) | R3 commit |

4. `handroute_a06.py lock` (all copper locked), then `guard-zone` (B.Cu GND pour).

## Copper inspection

- **Planes and returns.** In1.Cu is an unbroken GND plane with no tracks; every
  F.Cu signal has it 0.21 mm below. In2.Cu carries 80 crossover tracks inside a
  GND pour, so B.Cu signals reference a pour that is cut where In2 tracks run;
  In1 is the next plane, about 1.3 mm away. At the 2.048 MHz clock and SPI rates
  used here this is accepted [calc]; it is not an impedance or EMI validation.
- **Clock (`ADS_CLK`).** Y1 → R70 33 Ω → U1 pin 37 (F.Cu, In2.Cu, F.Cu, 2 vias,
  45.1 mm from R70 pad 2) and U6 pin 37 (through the R70/R71 node, F.Cu, B.Cu,
  F.Cu, 2 vias, 45.9 mm). The branches differ by under 1 mm, so clock skew is
  negligible [calc]. All clock copper stays right of x = 105.6 mm, away from the
  input region and from `BIASINV_U6` (x = 89.8 mm). TP2 hangs off the R71 end.
- **`BIASINV_U6`** (review b F-05): 83.7 mm on In2.Cu plus 7.1 mm on F.Cu. The
  B.Cu GND guard covers 97 % of the In2 length [repo]. The gaps are the clearances
  around the two end vias and two right-angle crossings by DC nets on B.Cu:
  `AVDD_5V` at y = 99.53 mm and `REF_FILTERED` at y = 128.3 mm. Each crossing is a
  0.2 × 0.25 mm overlap through 0.21 mm of prepreg, about 0.01 pF [calc].
  Review L (Milestone 6) accepted the crossings for the bench prototype on
  condition that BIASOUT and noise are tested with the clock and acquisition
  running (bench plan). Nearest
  digital copper, centre line to centre line: `SPI_MOSI` 6.4 mm, `ADS_DRDY2_N`
  7.0 mm, `SPI_SCLK` 8.9 mm, `ADS_CLK` 10.8 mm [repo].
- **Bleeds R50, R52, R53** (review b F-09 as sharpened by review L-01, "one
  cracked via cannot disconnect two bleeds"). Milestone 4 tested only that no
  single via cut a bleed off *some* ADC AVDD pin; review L-01 showed that one via
  failure could still isolate the input-clamp AVDD branch. Milestone 6 doubled the
  seven AVDD_5V vias whose failure cut a pad (`twin_AVDD_5V_*`, each a second via
  with its own stubs), and `check_routing_a06.py` now runs the cut test per pad.
  Review R found that the test excluded test points and that the via at
  (134.93, 139.10) alone fed TP5 (R-02); TP5 now has a second via and the test
  covers it. All 52 AVDD pads (ADC supply pins, clamp rails, decoupling, TP5)
  reach the bleed cluster, and removing any one of the 16 AVDD vias isolates
  none [repo]. On the board before the twins the same test lists 7 cutting vias;
  on `4977e6b` it lists the TP5 via. Each bleed's GND pad has its own GND via (R50 2, R52 1, R53 1,
  none shared) [repo]. A single **track** break on an AVDD trunk can still cut the
  bleeds from part of the net; the clamp and ADC rails then lose AVDD as well,
  which bench §2 detects.
- **Stacked digital runs** (review L-02). B.Cu sits 0.21 mm above In2.Cu, so a
  B.Cu track directly over an In2 track couples broadside instead of returning in
  the pour. Check 9 of `check_routing_a06.py` measures, over the saved copper, the
  length of every B.Cu track whose centre line lies within 0.3 mm (in plan) of a
  different-net In2 track, and fails if a fast net (`SPI_*`, `ADS_CLK`, `ADS_CS*`,
  `ADS_DRDY*`, `ADS_DOUT*`, with their `HOST_`/`BUF_` forms) has more than 2 mm
  with any one net; perpendicular crossings measure 0.4–1.4 mm. At `ff20502` it
  found SPI_MOSI over ADS_PWDN_N for 13.80 mm and HOST_ADS_RESET_N over
  HOST_ADS_CS1_N for 2.45 mm; both were moved. SPI_MOSI's length without In2 GND
  directly below its centre line fell from 19.4 to 8.1 of 34.1 mm (the rest is
  the pour clearance at its vias and crossings) [repo]. Longest stacked runs now:
  IF_EN over GPIO4_PD 4.78 mm (both static: an enable set once and a pulled-down
  ADC GPIO), SPI_MOSI over ADS_PWDN_N 1.41 mm (crossings) [repo].
- **Vias in pads** (review R-01; closed by the board review, K-04 and K-05). A via whose drill lies inside an SMD pad's
  solder-mask opening lets solder wick down the barrel; the board tents vias,
  but no tent covers a hole inside an opening, and DRC does not flag a same-net
  via in a pad. Review R found two of the L-01 twins inside the C31.1 and
  C131.1 AVDD pads; a scan of the whole board found nine such vias, the two
  twins and seven left by the router (A0.5 has ten). `maze_a06.py` now rejects
  any twin or move position whose via ring, plus 0.05 mm, reaches any SMD mask
  opening. Both twins were placed again and five router vias were moved
  (table above). Check 10 of `check_routing_a06.py` fails on any via drill
  inside a mask opening; on `4977e6b` it lists seven [repo]. Two remain as
  listed exceptions, because `twin --move --max-r 4` finds no position with
  straight stubs. These are the SPI_SCLK via in R41 pad 2, enclosed by R41.1,
  BUF_SPI_MOSI, C45.2 and R42.2, and the ADS_CS2_N via in R141 pad 2, enclosed by
  the BUF_ADS_CS2_N track that wraps the pad and by C48.2. In both cases the
  via must also clear the In2 SPI_MISO run. Both are 0805 series resistors on
  logic nets, soldered by hand. Bench step 0.5 fills each via with solder before
  the part goes on. Step 1.1 inspects the fillet, step 1.11 measures through each
  resistor and its joints, and §4 register read-back exercises both nets.
  Review R2 confirmed the search result and accepted the exceptions for a
  hand-built prototype (R2-02). The 2026-12-07 board review removed both. The
  R41.2 via moved straight up out of the pad (`k_r41_via_out`), then a further 0.08 mm to (114.956, 86.305) after re-review R3-03 (`r41_via_up`).
  R141 was rotated so the BUF_ADS_CS2_N track no longer wraps it, which freed a
  re-route of ADS_CS2_N from pad 2 (`r141_flip`). Check 10 now has no exceptions,
  and the Gerber-level check finds no drill in any opening [repo].
  Separately, 14 vias have only part of their ring inside a mask opening, with
  the drill outside it, so the tent still covers the hole. Eleven are GND fanout
  vias at decoupling capacitors (drill edge 0.018–0.080 mm outside the opening),
  one is the AVDD via at (97.61, 150.48) beside C135.1 (0.140 mm), one is at U5
  pin 11 (0.063 mm), and one is the SPI_SCLK via beside R41 pad 2. Re-review R3-03
  found that last one at only 0.069 mm, so `r41_via_up` moved it as far as the
  0.2 mm clearance to R42.2 allows: its drill edge is now 0.145 mm from the opening
  and its ring overlaps it by about 0.005 mm. The ADS_CS2_N via at R141.2 is at
  0.150 mm, with its ring tangent. Every one of these is on the same net as its
  pad. The first 13 were accepted as a note in review R2. These are nominal
  distances without the fabricator's registration and drill tolerance, so the
  supplier CAM review is asked to confirm them (handoff "Before I order" item 7)
  [repo, scan of the saved board].
- **Overlapping stubs** (review R2-03; closed by the board review, K-06). Two `move_*` stubs lay along existing
  same-net tracks: 0.50 mm on F.Cu at R44.2 (ADS_RESET_N) and 0.70 mm on B.Cu
  at the BUF_SPI_SCLK route. `k_buf_sclk_stub` replaced the second, and
  `tidy-overlaps` removed the first along with 22 other pieces that lay wholly
  inside a same-net track or had zero length. A scan of collinear same-net pieces
  finds 15 overlaps at `4290737` and none now; DRC passes [repo].
- **Dead copper removed** (`tidy_dangling`): the C39 (DVDD) and C35 (AVDD) vias
  were seeded A0.5 stubs whose B.Cu continuations were not seeded. A0.6 reaches
  the nearest U1 supply pins over the same paths as A0.5: C35 → U1 pin 59 6.49 mm
  and C39 → U1 pin 48 1.99 mm on both boards [repo]. Also removed: an ADS_CS2_N
  router stub and a GPIO3_PD via that only passed through on B.Cu.
- **Accepted deviation, `ADS_START`.** The A0.5 rule keeps host digital routing
  right of x = 103 mm (`hardware/routing/README.md`). A0.6's shared START runs
  from U1 to U6 on In2.Cu at x = 102.851 mm, 0.15 mm over the line. On the right
  it is boxed in by U1's ADS_RESET_N via (103.67, 94.77) and GND fanout vias
  (103.5, 96.0) and (104.0, 95.75). START is static during acquisition (set once
  per epoch), and the run is 4.85 mm from the input-net limit at x = 98 mm.
  `check_routing_a06.py` records the bound 102.85 mm; anything further left fails.
- **REF matching estimate (C15)** [calc, ±30 %]: `REF_FILTERED` stray 17.7 pF,
  EEG nets 2.5–4.0 pF (mean 3.4 pF). The exact C15 is −4.3 pF, so the nearest
  buildable choice is C15 **not fitted** (DNP at first build in the schematic,
  BOMs, board and placement file since Milestone 6), leaving the REF node about 4.3 pF
  heavier (0.9 %). The ±5 pF uncertainty in the ADC pin capacitance, counted 12
  times, dominates this, so bench §7 decides. If the null wants less REF
  capacitance than C15 = 0 gives, the lever is C9 (220 pF C0G plus a C15 trim).

## JLCPCB measurements

Limits are those recorded in `check_jlc_a06.py` (JLCPCB capabilities page as
read for A0.5 on 2026-12-06; 4-layer, 1 oz outer). Re-read the page before any
order.

| Item | A0.6 | Published limit |
| --- | --- | --- |
| Track width / clearance rule | 0.15 mm / 0.20 mm | 0.09 / 0.09 mm |
| Vias | 251 × 0.30 mm drill / 0.60 mm pad | 0.15 / 0.25 mm |
| PTH annular ring | 0.30 mm (J11) | 0.15 mm, 0.20 recommended |
| Plated slots | 28 × 2.1 × 4.2 mm (length 2 × width) | width ≥ 0.5 mm, length ≥ 2 × width |
| Hole gaps | pad–pad 0.72 mm, via–via 0.259 mm, via–pad 1.77 mm (0.93 mm before K-01 removed the jack detour vias) | 0.45 mm pad, 0.2 mm via |
| Copper to edge | 2.86 mm measured, 0.5 mm rule | 0.2 mm |
| In1 plane to holes | 0.55 mm PTH, 0.50 mm NPTH, 0.40 mm via | 0.3 mm PTH, 0.2 mm via |
| Mask web | 0.20 mm (ADS1299 pins) | 0.10 mm green |
| Silkscreen | 0.15 mm footprint strokes (0.12 mm before Milestone 6); board text, legends and the 108 reference designators 1.0 mm high, 0.15 mm stroke | 0.15 mm line, 1.0 mm text |

The footprint silkscreen strokes came from the A0.5 library copies at 0.12 mm.
Review L-05 asked for the supplier minimum, so `handroute_a06.py silk-min`
raised all 501 to 0.15 mm on the board and in `kicad/Neuronic.pretty` together;
`make_footprints.py` and `generate_a06.py` apply the same minimum. A0.5's own
files are unchanged.

## Re-run

```powershell
$py = "C:/Program Files/KiCad/10.0/bin/python.exe"
& $py hardware-a0.6/tools/check_routing_a06.py
& $py hardware-a0.6/tools/check_jlc_a06.py
& $py hardware-a0.6/tools/check_a05_preserved.py
# DRC on a copy so nothing beside the board is rewritten:
& "C:/Program Files/KiCad/10.0/bin/kicad-cli.exe" pcb drc --schematic-parity --severity-all --format json -o drc.json <copy>/neuronic_a06.kicad_pcb
```
