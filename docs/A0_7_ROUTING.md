# A0.7 routing record (Milestones 4–6)

The milestones and counts below describe the routed review baseline. The active pre-fab
working board changes the socket row, clock and power-guard copper. See the
[current routing and DRC evidence](A0_7_PREFAB_HANDOFF.md).

How the A0.7 copper was made, checked and inspected. The saved board
`hardware-a0.7/kicad/neuronic_a07.kicad_pcb` is authoritative and holds routed,
locked copper: never regenerate it (`generate_a07.py` refuses when tracks, vias
or zones exist) and never replay a router session over it. Architecture rules
are in [A0_7_STACK_ARCHITECTURE.md](A0_7_STACK_ARCHITECTURE.md); the run history
and lock are in [A0_7_RUN_PLAN.md](A0_7_RUN_PLAN.md).

Evidence tags: **[repo]** measured from the saved CAD by a committed tool,
**[calc]** model estimate (not a bench measurement), **[pending]** needs a bench
or fabricator result.

## Result

| Check | Result | Tool |
| --- | --- | --- |
| Full schematic-parity DRC (`kicad-cli` 10.0.7, `--severity-all`, `--all-track-errors`, as saved and `--refill-zones`) | 0 errors, 0 warnings, 0 exclusions, 0 unconnected, 0 parity [repo] | `tools/check_drc_a07.py` → `validation/drc-a07.json` |
| Layout rules (prompt §6 checks 1–4, 7, 8, 14–16, 21, 23, plus F-02 In1.Cu continuity) | 30/30 PASS, 0 exceptions [repo] | `tools/check_routing_a07.py` → `validation/routing-a07.json` |
| JLCPCB published capabilities (4-layer, 1 oz outer, 0.5 oz inner, read 2026-12-06) | 17/17 limits met [repo] | `tools/check_jlc_a07.py` → `validation/jlc-capability-a07.json` |
| Gerber-level via-mask check (conservative full 0.30 mm radius = 0.15 mm drill + 0.15 mm clearance, F-04) | 0 hits on `F_Mask` / `B_Mask` over 243 vias [repo] | `tools/check_cam_via_mask_a07.py` via `tools/check_fab_a07.py` |
| Protected paths preserved (A0.5, A0.6, firmware, software, tools, tests) | 418/418 baseline blobs match [repo] | `tools/check_preserved_a07.py` → `validation/preservation-a07.json` |
| Routed copper preview | `validation/pcb-routed-a07.png` (F.Cu, In2.Cu, B.Cu) | `tools/preview_routed_a07.py` |

Board inventory after M5 (`m5_j19_ref_via_drop`) and M6 (`C-11` `Y1_OE` / `R101` base-only
power-good stretcher, `C-12` `D19` fitted): 94.05 × 100.05 mm, 4 copper layers, **1351 tracks**
(`F.Cu` 1712.0 mm, `In2.Cu` 638.0 mm, `B.Cu` 724.2 mm; `In1.Cu` 0 tracks), **243 vias**
(0.30 mm drill / 0.60 mm pad; one redundant `REF_BUF` via beside `J19.3` PTH was removed in
M5, and 4 `Y1_OE` vias were added in M6 for `C-11`), track widths 0.15 / 0.20 / 0.25 mm, all
copper locked. Zones: `In1.Cu` `GND` plane (`6953.6 mm²`) and `In2.Cu` `GND` pour
(`6425.8 mm²`), both starting at `x = 69 mm` outside the jack zone (`x = 50..69 mm`).

## Method

Every board edit went through guarded tools (`route_a07.py`, `handroute_a07.py`, or a
surgical `pcbnew` edit followed by zone refill and full schematic-parity DRC) that verify
`In1.Cu` carries no tracks and zero DRC/parity errors before saving.

1. **Zones and seeded copper** (`38f8995`): `handroute_a07.py zones`, 346 A0.6
   reused items (`a06_copy`), `ref_filtered` and `ref_mod` by hand, 45 GND
   fanouts (`gnd_fanout`).
2. **Freerouting v2.1.0** (upstream JAR SHA-256 `2c07d58f…5def`, `stop_pass_no = 25`
   patched in a scratch classpath class as on A0.5/A0.6):
   - Job 1 (`111c63a`, session `341ed54629b149bafee4b6f5c08284cbcdd6267b8e54245f6eef3410d07a4efa`):
     68 unconnected, 0 errors, 1 warning.
   - Job 2 (`8f2ebe7`, session `3513afc6d94f4d2adc2d71f68c46cddd928a32fe5eccbbfe3d2a156d8bde34a9`):
     27 unconnected, 0 errors, 0 warnings.
3. **Maze proposals and declared hand routes** (`handroutes-a07.json` and
   `handroute_a07.py` `ROUTES`):
   - Completed all remaining 27 unconnected pairs to 0 DRC errors, 0 warnings, 0 parity.
   - Check 3 (via-to-mask ≥ 0.15 mm): 5 close GND vias moved away from SMD pads.
   - Check 7 (AVDD single-via cut & bleed own vias): 3 single-via AVDD cuts twinned;
     exclusive AVDD vias added within 1.10 mm of `R50.1` and `R52.1`, joined on `B.Cu`.
   - Check 2 (no track crossing two-pin courtyards): perpendicular 0.15 mm pad exits on
     18 0805 parts plus courtyard detours for all remaining parts.
   - Check 4 (overlaps & < 0.01 mm segments): `c4_overlaps`, `tidy-overlaps`, `tidy-short`.
   - Check 8 (fast-net stacked runs ≤ 2.0 mm): two `SPI_MOSI` B.Cu crossings of `ADS_CS1_N`
     changed from 45° to 90°.
   - M5 (`m5_j19_ref_via_drop`): removed one redundant `REF_BUF` via 0.14 mm from `J19.3`
     PTH `B_Mask`, improving minimum `via-pad` gap from `0.330 mm` to `0.747 mm`.
   - M6 (`C-11`, review `E2-01`): added base-only 0805 pull-up `R101` at `(126.2, 132.0)`,
     moved `STACK_PG` into `U10.3` (`MR_N`), and routed base-only `Y1_OE` (`U10.1` ↔ `R101.1`
     ↔ `Y1.1`, 4 vias, all locked) with zero changes to analog, REF, or expansion copper.
   - All tracks and vias locked.

## Copper inspection [repo]

- **In1.Cu ground-plane continuity (F-02).** `In1.Cu` carries 0 tracks and 0 graphics, and
  `check_routing_a07.py` enforces that its filled `GND` zone (`6953.6 mm²`) consists of one
  continuous main copper sheet (`6934.3 mm²`, **99.72 %** of filled area) spanning U1, the
  J18 stack-bus corridor, J19, and J11, plus 8 small thermal-relief squares (`1.73–2.58 mm²`)
  between J18/J19 PTH pins that each connect directly to 2–4 adjacent GND PTH pins (**0
  floating islands**). `In2.Cu` carries 166 short crossover segments inside a `6425.8 mm²`
  `GND` pour (92.4 % of `In1.Cu` area). No fast net (`SCLK`, `MOSI`, `MISO`, `ADS_CLK`,
  `Y1_OUT`, `ADS_DOUT`) stacks over or under any other signal between `B.Cu` and `In2.Cu`
  for more than 2.0 mm (Check 8 PASS). *Scope note:* these are geometric/connectivity
  layout checks on the saved copper; actual return-current impedance and noise remain
  bench verification items `[pending]`.
- **`REF_FILTERED` node and `REF_BUF` / `REF_MOD` routes.**
  - `REF_FILTERED`: 26.57 mm total, **0 vias, F.Cu only**; `C9.1 → U11.3` path is 9.37 mm
    (≤ 10 mm) with ≥ 0.54 mm edge-to-edge clearance to all other-net `F.Cu` copper (Check 1
    PASS). Plan-view distance to `ADS_CLK` is 13.91 mm, `SPI_MOSI` 12.28 mm, `SPI_SCLK` 6.00 mm.
  - `REF_BUF` (low-impedance buffer output): routed from `R96` to `J19.3`, `R97` and `TP7`
    with **2 vias** (after `m5_j19_ref_via_drop` removed the 3rd redundant via beside `J19.3`).
    Separated from `B.Cu` `SPI_SCLK` by both the `In1.Cu` GND plane and `In2.Cu` GND pour.
  - `REF_MOD`: 21.91 mm, **0 vias, F.Cu only**, joining `R97.2`, `C90.1` and `U1` INxN pins
    5, 7, 9, 11, 13, 15 directly under the package.
- **Clock (`ADS_CLK`) and `SPI_SCLK` neighbours.**
  - `Y1_OUT` (`Y1.3 → R70.1`): 2.72 mm on `F.Cu`, 0 vias.
  - `ADS_CLK`: confined to the right/lower digital region (`x ≥ 104 mm`), ≥ 7.74 mm plan-view
    from all analog nets (`REF_FILTERED` 13.91 mm).
  - `SPI_SCLK`: vertical `B.Cu` trunk at `x = 98.8 mm` runs over the unbroken `In2.Cu` GND
    pour, ≥ 3.26 mm plan-view from `EEG1–EEG6` and 6.00 mm from `REF_FILTERED`.
- **AVDD bleeds (`R50`, `R52`).** All 35 `AVDD_5V` pads (including `TP5`) reach both bleeds;
  cutting any one of the 10 `AVDD_5V` vias isolates zero pads. Each bleed has its own exclusive
  `AVDD_5V` via (1.10 mm away) and exclusive `GND` via (Check 7 PASS).
- **Visual preview.** Inspected `validation/pcb-routed-a07.png`: empty jack zone on all
  layers, straight F.Cu electrode links, analog left / digital right split preserved, clean
  `Y1_OE` / `R101` local digital routing near `U10` and `Y1`.

## C9 + C15 model estimate from routed copper [calc, ±30 % — not a measurement]

Using `check_routing_a07.py` (calculator §1a equation, assumed JLCPCB JLC04161H-7628
stack-up: prepreg 0.2104 mm, core 1.065 mm, εr 4.4; values from `validation/routing-a07.json`):

| Quantity | Model estimate [calc] |
| --- | --- |
| `EEG1`–`EEG6` copper stray | **3.56–4.51 pF** (mean **3.91 pF**, spread **0.94 pF**) |
| `REF_FILTERED` copper stray | **3.72 pF** |
| `REF_MOD` copper stray | **2.80 pF** |
| Target `C9 + C15` | **447.5 pF** |
| With fitted `C9` = 430 pF (1 % C0G) | Exact `C15` = **17.5 pF** (nearest E12 = **18 pF**) |

The BOM fits `C15 = 15 pF` (`C0805C150J5GACTU`, 2.5 pF below the 17.5 pF model estimate,
inside the ±30 % stray uncertainty and ±5 pF ADC pin-capacitance uncertainty). Keep `15 pF`
fitted at first build and stock `12 pF`, `15 pF`, `18 pF`, and `22 pF` C0G 0805 parts for
the P-02 bench common-mode null (and P-07 common-mode sweep). No matching or CMRR figure is
claimed as verified until P-02 and P-07 pass on the bench `[pending]`.

## JLCPCB measurements [repo]

Limits from `check_jlc_a07.py` (JLCPCB capabilities as read 2026-12-06; 4-layer, 1 oz outer,
0.5 oz inner). Re-verify on jlcpcb.com before any order.

| Item | A0.7 | Published limit | Result |
| --- | --- | --- | --- |
| Track width / clearance rule | 0.15 mm / 0.20 mm | 0.09 / 0.09 mm | PASS |
| Vias | **243** × 0.30 mm drill / 0.60 mm pad | 0.15 / 0.25 mm | PASS |
| PTH annular ring | 0.30 mm (`J11.1`) | 0.15 mm (0.20 rec.) | PASS |
| Plated slots | 16 × 2.1 × 4.2 mm (2.0:1) | width ≥ 0.5 mm | PASS |
| Hole gaps | pad–pad 0.72 mm, via–via 0.259 mm, via–pad 0.747 mm | 0.45 / 0.20 / 0.20 mm | PASS |
| Copper to edge | 1.90 mm measured, 0.50 mm rule | 0.20 mm | PASS |
| `In1.Cu` plane to holes | 0.551 mm PTH, 0.501 mm NPTH, 0.401 mm via | 0.30 / 0.30 / 0.20 mm | PASS |
| Solder-mask web | 0.200 mm (`U1.1 / U1.2`) | 0.10 mm green | PASS |
| Silkscreen | ≥ 0.15 mm strokes, ≥ 1.0 mm text height | 0.15 mm / 1.0 mm | PASS |
