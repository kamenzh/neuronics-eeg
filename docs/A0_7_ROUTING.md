# A0.7 routing record (Milestone 4)

How the A0.7 copper was made, checked and inspected. The saved board
`hardware-a0.7/kicad/neuronic_a07.kicad_pcb` is authoritative and holds routed,
locked copper: never regenerate it (`generate_a07.py` refuses when tracks, vias
or zones exist) and never replay a router session over it. Architecture rules
are in [A0_7_STACK_ARCHITECTURE.md](A0_7_STACK_ARCHITECTURE.md); the run history
and lock are in [A0_7_RUN_PLAN.md](A0_7_RUN_PLAN.md).

Evidence tags: **[repo]** measured from the saved CAD by a committed tool,
**[calc]** estimate, **[pending]** needs a bench or fabricator result.

## Result

| Check | Result | Tool |
| --- | --- | --- |
| Full schematic-parity DRC (`kicad-cli` 10.0.7, `--severity-all`, `--all-track-errors`, as saved and `--refill-zones`) | 0 errors, 0 warnings, 0 exclusions, 0 unconnected, 0 parity [repo] | `tools/check_drc_a07.py` → `validation/drc-a07.json` |
| Layout rules (prompt §6 checks 1–4, 7, 8, 14–16, 21, 23) | 28/28 PASS, 0 exceptions [repo] | `tools/check_routing_a07.py` → `validation/routing-a07.json` |
| JLCPCB published capabilities (4-layer, 1 oz outer, 0.5 oz inner, read 2026-12-06) | 17/17 limits met [repo] | `tools/check_jlc_a07.py` → `validation/jlc-capability-a07.json` |
| Protected paths preserved (A0.5, A0.6, firmware, software, tools, tests) | 418/418 baseline blobs match [repo] | `tools/check_preserved_a07.py` → `validation/preservation-a07.json` |
| Mutation tests (M0–M4) | 79/79 detected (including 20 M4 mutations: 15 copper, 3 DRC, 2 JLC) [repo] | `tools/mutations_a07.py` → `validation/mutations-a07.json` |
| Routed copper preview | `validation/pcb-routed-a07.png` (F.Cu, In2.Cu, B.Cu) | `tools/preview_routed_a07.py` |

Board inventory at M4/M5 gate: 94.05 × 100.05 mm, 4 copper layers, 1337 tracks
(F.Cu, In2.Cu, B.Cu; In1.Cu 0 tracks), 239 vias (0.30 mm drill / 0.60 mm pad;
one redundant `REF_BUF` via beside `J19.3` PTH was removed in M5 by `m5_j19_ref_via_drop`
after the Gerber-level via-mask check flagged it 0.14 mm from `J19.3`'s `B_Mask` opening),
track widths 0.15 / 0.20 / 0.25 mm, all copper locked. Zones: `In1.Cu` solid
`GND` plane (`6956.8 mm²`) and `In2.Cu` `GND` pour (`6429.8 mm²`), both starting
at `x = 69 mm` outside the jack zone (`x = 50..69 mm`).

## Method

Every board edit went through guarded tools (`route_a07.py` or `handroute_a07.py`)
that operate on a disposable project copy, refill zones, run full schematic-parity
DRC, verify `In1.Cu` has no tracks, and write the working board only if nothing
gets worse.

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
   - 13 pairs routed via `maze_a07.py` (`m2_*`), then 6 more (`m3_*`), leaving
     8 fine-pitch / boxed-in pads (`U5.4`, `U1.12`, `U1.36/38/40/42/44`).
   - Declared unblockers and escapes: `eeg2_via_south` + `eeg3_escape` + `m4_eeg3`,
     `u5_host_start_south` + `u5_pwdn_escape` + `m4_host_ads_pwdn`, `spi_mosi_unblock`,
     `u1_42_escape` + `m4_gpio1_mark`, `u1_44_escape` + `m4_gpio2_pg`, `gpio3_unblock`,
     `u1_36_stub` + `m4_ads_reset_w2`, `u1_38_stub` + `m4_ads_start_w2`,
     `u1_40_escape` + `m4_spi_sclk_r41` + `m4_spi_sclk_j18_v2` → **0 unconnected,
     0 DRC errors, 0 warnings, 0 parity**.
   - Check 3 (via-to-mask ≥ 0.15 mm): 5 close GND vias moved away from SMD pads
     (`c3_move_gnd_c40/c27/c26/c35/c24`).
   - Check 7 (AVDD single-via cut & bleed own vias): 3 single-via AVDD cuts
     twinned (`c7_twin_avdd_tp5a/clamps/tp5b`); exclusive AVDD vias added within
     1.10 mm of `R50.1` (`115.4, 78.9125`) and `R52.1` (`115.4, 81.2875`), joined
     on `B.Cu` (`c7_bleed_avdd_vias`).
   - Check 2 (no track crossing two-pin courtyards): perpendicular 0.15 mm pad
     exits on 18 0805 parts (`c2_fcu_stubs`) plus courtyard detours for all
     remaining parts (`c2_*`, `c2b_*`, `c2c_*`, `c2d_clksel`, `c2e_r35_mosi_v2`,
     `c2f_r34_sclk`).
   - Check 4 (overlaps & < 0.01 mm segments): `c4_overlaps`, `tidy-overlaps`
     and `tidy-short`.
   - Check 8 (fast-net stacked runs ≤ 2.0 mm): `c8_mosi_perp` and `c8_mosi_perp2`
     changed two `SPI_MOSI` B.Cu crossings of `ADS_CS1_N` In2.Cu from 45° to 90°,
     bringing the `SPI_MOSI`/`ADS_CS1_N` total below 2.0 mm.
   - All tracks and vias locked with `handroute_a07.py lock`.

## Copper inspection [repo]

- **Return paths and In1 continuity.** `In1.Cu` is an unbroken `GND` plane
  (`6956.8 mm²`, 0 tracks, 0 graphics) starting at `x = 69 mm`, 0.21 mm below
  every `F.Cu` signal and under the entire stack bus (`J18`, `J19`, `J11`, `U1`,
  `U4`, `U5`, `U7`, `U11`). `In2.Cu` carries 165 short crossover segments inside
  a `6429.8 mm²` `GND` pour (92.4 % of `In1.Cu` area). No fast net (`SCLK`,
  `MOSI`, `MISO`, `ADS_CLK`, `Y1_OUT`, `ADS_DOUT`) stacks over or under any other
  signal between `B.Cu` and `In2.Cu` for more than 2.0 mm (Check 8 PASS).
  Longest non-fast stacked runs: `MARK` over `ADS_CS3_N` 6.89 mm, `STACK_PG` over
  `ADS_CS3_N` 2.92 mm (all static or slow during acquisition).
- **`REF_FILTERED` node and `REF_BUF` / `REF_MOD` routes.**
  - `REF_FILTERED`: 26.57 mm total, **0 vias, F.Cu only**; `C9.1 → U11.3` path
    is 9.37 mm (≤ 10 mm) with ≥ 0.54 mm edge-to-edge clearance to all other-net
    `F.Cu` copper (Check 1 PASS). Plan-view distance to `ADS_CLK` is 13.91 mm,
    `SPI_MOSI` 12.28 mm, `SPI_SCLK` 6.00 mm.
  - `REF_BUF` (low-impedance buffer output): 59.38 mm (`F.Cu` 27.58, `B.Cu` 19.33,
    `In2.Cu` 12.47, 3 vias) from `R96` to `J19.3`, `R97` and `TP7`. Nearest `B.Cu`
    track is `SPI_SCLK` at 6.06 mm; nearest `In2.Cu` track is `EEG2` at 6.87 mm.
    In plan view, `SPI_SCLK` on `B.Cu` passes within 0.30 mm of `REF_BUF` on `F.Cu`,
    separated by both the solid `In1.Cu` GND plane and the `In2.Cu` GND pour.
  - `REF_MOD`: 21.91 mm, **0 vias, F.Cu only**, joining `R97.2`, `C90.1` and
    `U1` INxN pins 5, 7, 9, 11, 13, 15 directly under the package.
- **Clock (`ADS_CLK`) and `SPI_SCLK` neighbours.**
  - `Y1_OUT` (`Y1.3 → R70.1`): 2.72 mm on `F.Cu`, 0 vias.
  - `ADS_CLK`: 91.18 mm (`F.Cu` 9.84, `B.Cu` 41.41, `In2.Cu` 39.93, 5 vias),
    confined to the right/lower digital region (`x ≥ 104 mm`). Minimum plan-view
    distance to analog nets: `REF_MOD` 7.74 mm, `REF_BUF` 7.98 mm, `BIASINV`
    9.23 mm, `BIASOUT` 9.42 mm, `EEG1–EEG6` 9.81–10.18 mm, `REF_FILTERED`
    13.91 mm. Same-layer nearest tracks: `ADS_START` 0.325 mm (`F.Cu`),
    `SPI_SCLK` 0.443 mm (`In2.Cu`), `AVDD_5V` 0.423 mm (`B.Cu`).
  - `SPI_SCLK`: 121.14 mm (`F.Cu` 29.79, `B.Cu` 55.66, `In2.Cu` 35.69, 9 vias).
    Its vertical `B.Cu` trunk at `x = 98.8 mm` runs entirely over the unbroken
    `In2.Cu` GND pour. Minimum plan-view distance to `EEG1–EEG6` is 3.26–4.47 mm
    (all separated by both `In1.Cu` and `In2.Cu` GND copper); `REF_FILTERED`
    6.00 mm.
- **AVDD bleeds (`R50`, `R52`).** All 35 `AVDD_5V` pads (including `TP5`) reach
  both bleeds; cutting any one of the 10 `AVDD_5V` vias isolates zero pads. Each
  bleed has its own exclusive `AVDD_5V` via (1.10 mm away, > 2.6 mm from the
  other bleed) and its own exclusive `GND` via (Check 7 PASS).
- **Visual preview.** Inspected `validation/pcb-routed-a07.png`: empty jack zone
  on all layers, straight F.Cu electrode links, analog left / digital right split
  preserved, unbroken `In2.Cu` green pour around analog and `B.Cu` clock/SPI runs.

## C9 + C15 recompute from routed copper [calc, ±30 %]

Using `check_routing_a07.py` (calculator §1a equation, assumed JLCPCB
JLC04161H-7628 stack-up: prepreg 0.2104 mm, core 1.065 mm, εr 4.4):

| Quantity | Value |
| --- | --- |
| `EEG1`–`EEG6` copper stray | 3.43–4.37 pF (mean **3.9 pF**, spread **0.94 pF**) |
| `REF_FILTERED` copper stray | **3.7 pF** |
| `REF_MOD` copper stray | **2.8 pF** |
| Target `C9 + C15` | **447.5 pF** |
| With fitted `C9` = 430 pF (1 % C0G) | Exact `C15` = **17.5 pF** (nearest E12 = **18 pF**) |

The BOM fits `C15 = 15 pF` (`C0805C150J5GACTU`, 2.5 pF below the 17.5 pF
estimate, well inside the ±30 % stray uncertainty and the ±5 pF ADC pin-capacitance
uncertainty). Keep `15 pF` fitted at first build and include `18 pF` (plus
`12 pF` / `22 pF`) in the ±5 pF bench trim kit for the P-02 common-mode null.

## JLCPCB measurements [repo]

Limits from `check_jlc_a07.py` (JLCPCB capabilities as read 2026-12-06; 4-layer,
1 oz outer, 0.5 oz inner). Re-verify on jlcpcb.com before any order.

| Item | A0.7 | Published limit | Result |
| --- | --- | --- | --- |
| Track width / clearance rule | 0.15 mm / 0.20 mm | 0.09 / 0.09 mm | PASS |
| Vias | 239 × 0.30 mm drill / 0.60 mm pad | 0.15 / 0.25 mm | PASS |
| PTH annular ring | 0.30 mm (`J11.1`) | 0.15 mm (0.20 rec.) | PASS |
| Plated slots | 16 × 2.1 × 4.2 mm (2.0:1) | width ≥ 0.5 mm | PASS |
| Hole gaps | pad–pad 0.72 mm, via–via 0.259 mm, via–pad 0.747 mm | 0.45 / 0.20 / 0.20 mm | PASS |
| Copper to edge | 1.90 mm measured, 0.50 mm rule | 0.20 mm | PASS |
| `In1.Cu` plane to holes | 0.551 mm PTH, 0.501 mm NPTH, 0.401 mm via | 0.30 / 0.30 / 0.20 mm | PASS |
| Solder-mask web | 0.200 mm (`U1.1 / U1.2`) | 0.10 mm green | PASS |
| Silkscreen | ≥ 0.15 mm strokes, ≥ 1.0 mm text height | 0.15 mm / 1.0 mm | PASS |
