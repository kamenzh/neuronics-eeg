# Neuronic A0.7 pre-order review — Track T4: PCB layout, footprints, pin 1 and polarity, copper, SI/PI, hand-solderability

Reviewer: Claude (Opus 5.5), working alone as the independent T4 sub-agent. I made no edits and spawned no sub-agents.

## 1. Header

| Item | Value |
| --- | --- |
| Track | T4: PCB layout, footprints, pin-1/polarity orientation, copper, SI/PI, hand-solderability |
| Verified SHA | `d697a82ece1c3616b0399901e335458a3846b3a7`, branch `a0.7/stackable-ads1299-6`. I checked it with `git rev-parse HEAD` inside the snapshot. `git status --short` shows no tracked changes. |
| Snapshot | `C:/Users/MSI/AppData/Local/Temp/claude/f19598858ea53bf1/1f862c6d-5bc7-4374-8fc1-96d03dac3db8/scratchpad/a07-preorder-d697a82` |
| Board file | `hardware-a0.7/kicad/neuronic_a07.kicad_pcb`: 94.00 × 100.00 mm (edges x 50–144, y 50–150), 4 copper layers, 167 footprints (all on F.Cu), 243 vias |
| Scratch | `C:/Users/MSI/AppData/Local/Temp/claude/f19598858ea53bf1/1f862c6d-5bc7-4374-8fc1-96d03dac3db8/scratchpad/preorder/T4/run2` (all outputs). Downloads are in `…/preorder/T4/dl`. |
| Disclosure | The snapshot contains two git-ignored files, `hardware-a0.7/kicad/~neuronic_a07.kicad_pro.lck` (created 2026-12-09 11:20 +0200, content `{"hostname":…,"username":"MSI"}`) and `neuronic_a07.kicad_prl`. They may come from a pcbnew `LoadBoard` call by this track or another one. Tracked content is unchanged. I never called `board.Save` on the snapshot. |

**Tools and scripts run** (my own scripts, in `…/T4/run2`):

- **KiCad 10.0.7 `kicad-cli`.** I ran it on a copy of the project in `run2/drc/kicad`:
  - `pcb drc --schematic-parity --severity-all` with saved fills → `drc/drc-saved.json`.
  - The same with `--refill-zones` → `drc/drc-refill.json`.
  - `pcb export gerbers` (also with `--subtract-soldermask`), `pcb export drill` and `pcb export pdf` → `drc/gerb`, `drc/gerb2`, `drc/gerb3` and `drc/pdf`.
- **pcbnew Python (KiCad 10 bundled interpreter, `-I`), read-only on the copy:**
  - `dump.py` → `fps.txt`: every footprint and pad with its net.
  - `zones.py`, `polys.py`, `holes.py`: zone settings, filled islands and plane voids.
  - `tracks.py` → `tracks.txt`: lengths and widths per net and layer.
  - `segs.py` → `segs.json`.
  - `refplane.py`: tracks over plane voids.
  - `invoid.py`: what sits inside the voids.
  - `silkpin1.py`: silkscreen pin-1 markers.
- **Plain Python (`-I`):**
  - `sexp.py` + `cmpfp.py`: embedded footprint vs library `.kicad_mod`.
  - `fpshow.py`.
  - `couple.py`, `couple2.py`, `clkmin.py`: analog-vs-digital and clock spacing.
  - `broadside.py`: B.Cu/In2 parallel overlap.
  - `decap.py`: capacitor-to-pin distances.
  - `misc.py`: acute angles, via-to-pad spacing.
  - `silk.py`, `silk2.py`: silkscreen texts and silk-over-pad.
  - `unz.py`: re-extracts both fab zips into `run2/zip/bare` and `run2/zip/hand`.
  - `pdftxt.py`, `render*.py`, `findtext.py`: PyMuPDF text and renders of the datasheets and `Assembly-top.pdf`.
  - `excerpt.py`: raw s-expression excerpts.
- I did not run anything under `hardware-a0.7/tools/`. I only read the source of `export_fab_a07.py`, to find where the Polarity-notes text comes from. I did not read anything under `docs/reviews/`.

**Datasheets used** (PDFs were checked as `%PDF`):

| Part | Document | Revision | Source |
| --- | --- | --- | --- |
| ADS1299-6 | TI SBAS499C | 2017 | Pre-staged `T4/datasheets/ads1299.pdf`. Publisher URL: https://www.ti.com/lit/ds/symlink/ads1299.pdf |
| OPA376 | TI SBOS406G | G | `T4/datasheets/opa376.pdf` (ti.com symlink) |
| TPS7A24 | TI SBVS386E | E | `T4/datasheets/tps7a24.pdf` |
| TPS3702 | TI SBVS251A | A | `T4/datasheets/tps3702.pdf` |
| TPS3808 | TI SBVS050N | N, revised Aug 2026 | `T4/datasheets/tps3808.pdf` |
| SN74LVC1G17 | TI SCES351Y | Y | `T4/datasheets/sn74lvc1g17.pdf` |
| TXU0304 | TI SCES935A | A | `T4/datasheets/txu0304.pdf` |
| SiT8008B | SiTime data sheet | rev 1.08 | `T4/datasheets/sit8008.pdf` is an HTML page, not a PDF. I used the lead's extraction `preorder/lead/ds/sit8008.txt` and its page renders. |
| BAV199 | NXP (now Nexperia) product data sheet | 2001 Oct 12 | Distributor mirror: https://www.farnell.com/datasheets/2242062.pdf |
| BAT54 | onsemi BAT54LT1/D | Rev. 18, Nov 2024 | Copied read-only from track T1 |
| BAT54 | Diodes Inc. DS11005 | Rev. 35-2 | Copied from track T2 |
| SS12…SS16 (D10 = SS14) | Vishay doc 88746 | rev 23-Apr-2020 | Copied from track T2 |
| T491 tantalum | KEMET T2005_T491 | 2026-07-08 | Copied from tracks T1/T6, together with the `T491B107M006AT` spec sheet |
| MF-MSMF PTC fuses | Bourns | Rev. BE 09/26 | `T4/datasheets/bourns-mf-msmf.pdf`. `mf_msmf.pdf` in that folder is 0 bytes. |
| XH connectors | JST J50014297 | — | `T4/datasheets/jst-xh.pdf` |
| Touchproof jack | P1 Technologies DWG 36619-50 | rev H (ECO 38587, 1/4/23) | `T4/datasheets/p1-36619-50.pdf` |
| ESQ-SDT print | Samtec | — | https://suddendocs.samtec.com/prints/esq-sdt.pdf |
| ESQ catalog | Samtec F-226 | Rev 16JUN26 | https://suddendocs.samtec.com/catalog_english/esq_th.pdf. Byte-identical to `datasheets/samtec_esq.pdf`. |

**Not obtainable:**

- Würth 61301421121 (J11) and 61300211121 (SW1): we-online.com returned Access Denied. 61301421121 is identified only by RS distributor listings as "WR-PHD … 14 contacts, 2.54 mm, 2 row, unshrouded" — **[unverified]**.
- The Nexperia BAT54 series page (Access Denied).
- KEMET content.kemet.com (expired TLS certificate).

**Overall verdict for T4:** I found no P0 and no P1 issues in the copper, footprints or pin-1/polarity at this revision.

- All 167 embedded footprints match their library `.kicad_mod`.
- Every IC, diode, tantalum and connector pinout I checked matches its primary datasheet.
- DRC is clean with saved fills and after a refill (0 violations, 0 unconnected, 0 parity errors).
- The shipped Gerbers and drills match a fresh export from the board.

The issues are assembly-document traps (T4-01, T4-02), one mechanical-retention risk on the patient jacks (T4-03), the J11 header and keying (T4-04, tied to the open gate V-09), and a set of P3 SI/DFM notes.

## 2. Findings (most severe first)

### T4-01 [P2] Polarity-notes swaps the slot 1 and slot 3 strap codes, contradicting the BOMs, placement files, silkscreen and design record

**Location**

- `hardware-a0.7/fabrication/A0.7/Neuronic-A0.7-hand-assembly.zip` → `Polarity-notes.txt` §1.
- It is generated from the hard-coded string `POLARITY` in `hardware-a0.7/tools/export_fab_a07.py:82-84`. I read that file but did not run it.

**Evidence**

Shipped text [CAD-verified, re-extracted from the zip]:
```
Slot 1 (base, top of stack): FIT R80 (CS1), R83, R84. DNP R81, R82. Fit ALL + BASE parts.
Slot 2 (expansion):          FIT R81 (CS2), R84.      DNP R80, R82, R83. Fit ALL parts only.
Slot 3 (expansion):          FIT R82 (CS3), R83.      DNP R80, R81, R84. Fit ALL parts only.
```

Every other artifact says slot 1 = R83 only and slot 3 = R83 + R84 [CAD-verified]:

- `BOM-slot1-base.csv`: `R83,1k,…,"SLOT1,SLOT3",FIT` and `R84,1k,…,"SLOT2,SLOT3",DNP`.
- `BOM-slot3.csv`: R83 FIT, R84 FIT.
- `Placement-slot1.csv` contains R83 only. `Placement-slot3.csv` contains R83 and R84.
- `design-a07.json:414`: "Slot table: slot 1 R80 + R83; slot 2 R81 + R84; slot 3 R82 + R83 + R84."
- `docs/A0_7_STACK_ARCHITECTURE.md` §2.2 (stated intent): GPIO4 GPIO3 = `0 1` for slot 1, `1 0` for slot 2, `1 1` for slot 3.
- Board silkscreen `gr_text`: "SLOT / 1 BASE / 2 / 3" next to "STRAPS / R83 / R84 / R83+R84".
- `Assembly-top.pdf`, slot 1 pages: R84 NOT FITTED.

**Circuit** [CAD-verified]:

- R83 (1 k) runs DVDD_3V3 → GPIO3_SLOT and R84 (1 k) runs DVDD_3V3 → GPIO4_SLOT.
- R39 and R40 are 10 k pull-downs.
- GPIO3_SLOT and GPIO4_SLOT go to U1 GPIO3/GPIO4. `design-a07.json` lists pin 45 = GPIO3_SLOT.

**What breaks**

A builder who follows Polarity-notes fits code `1 1` on the base (CS1) and `0 1` on slot 3 (CS3). The architecture says firmware checks the slot code in every status word against the CS that answered (stated intent, firmware not reviewed here). So a stack built this way is rejected in the first frame and needs strap rework on two boards. If someone instead "fixes" the firmware to trust the strap, channel labels CH1–6 and CH13–18 swap silently. The notes also tell the builder to "cross-check bom-a07-slot*.csv", which then contradicts them. That conflict is a bench-time trap.

**Minimal fix** [BOM / ASSEMBLY ONLY]

Correct lines 82–84 of `export_fab_a07.py` and regenerate the zip:

- Slot 1: FIT R80, R83; DNP R81, R82, R84.
- Slot 3: FIT R82, R83, R84; DNP R80, R81.

Until then, tell builders to use `BOM-slot*.csv` and `Assembly-top.pdf`, not Polarity-notes §1.

**Confidence:** High.

### T4-02 [P2] No silkscreen reference designators on U9–U12, all 12 SOT-23 diodes, C24, J11 and J17; same-package swaps are electrically consequential

**Location:** F.SilkS, whole board.

**Evidence** [CAD-verified]

- Only 27 of 167 footprints print their reference on F.SilkS: D10, F1, J1–J6, J9, J10, J12, J18, J19, R80–R84, SW1, U1–U5, U7, U8 and Y1.
- Everything else keeps its reference on F.Fab, which is not fabricated. Raw excerpts:
  ```
  (property "Reference" "U10" (at 0 -2.4 0) (layer "F.Fab") …
  (property "Reference" "U12" (at 0 -2.4 0) (layer "F.Fab") …
  (property "Reference" "D18" (at 0 -2.4 0) (layer "F.Fab") …
  (property "Reference" "C24" (at 0 -2.35 270) (layer "F.Fab") …
  ```
- Pin-1 markers do exist on silk: a filled polygon next to pad 1 on U1, U4, U10 and D18, and bars on C24 and Y1.
- `Assembly-top.pdf` (15 pages) does carry every reference. Recovery therefore depends entirely on that drawing.

**Swap pairs that share a footprint**

1. **U10 TPS3808G33 and U12 TPS3808G01** (both SOT-23-6, base only, 6.4 mm apart at (118.7, 135.8) and (112.3, 135.8)).

   SBVS050N gives VIT = 3.07 V for G33 and 0.405 V for G01, and the MR input pulse width is t_w = 0.001 µs [DS-verified]. The board connects U12.5 SENSE to VBAT_SENSE, divided by R99 127 k / R100 10 k, and U12.1 RESET to STACK_PG [CAD-verified].

   - A G33 placed at U12 sees VBAT_SENSE ≈ 9 V × 10/137 ≈ 0.66 V, below 3.07 V [calculated]. STACK_PG stays low permanently. That holds U10 MR low, then Y1_OE, so no ADS clock and the stack never starts. Nothing smokes, so the cause is not obvious.
   - A G01 placed at U10 senses DVDD = 3.3 V against 0.405 V. DVDD undervoltage supervision is silently lost [calculated].

2. **BAT54 (D15, D17–D19) and BAV199 (D1–D6, D9, D16)**, all SOT-23.

   - A BAT54 at an input-clamp site (pad 1 GND, pad 2 rail, pad 3 node) loses the node→rail clamp. It also adds Schottky leakage of 0.2 µA typ / 2.0 µA max at 25 V (onsemi Rev 18) on an EEG input, where the BAV199 is 3 pA typ / 5 nA max at 75 V (NXP 2001) [DS-verified].
   - A BAV199 at a BAT54 site still conducts pin 1→3. Its forward voltage is higher, which shrinks the clamp and logic margins of D17/D19 and D15/D18 [DS-verified pinout, calculated effect].

**What breaks:** A same-package mix-up on a hand-assembled board produces a stack that does not start (U10/U12), or a channel with excess leakage and no upper clamp (diodes). Neither shows up as an obvious solder fault.

**Minimal fix**

- For this order [BOM / ASSEMBLY ONLY]: tape-label the reels and place U10/U12 and the BAT54s against `Assembly-top.pdf` with a second-person check. Read the part markings from the reels before placing. Polarity-notes already says "NEVER REVERSE D18"; extend it to "never swap U10/U12".
- On a respin [PCB RESPIN REQUIRED, cosmetic]: move the references of U9–U12, D1–D19, C24, J11 and J17 to F.SilkS, at least in a short form.

**Confidence:** High for the facts. The consequence is [calculated].

### T4-03 [P2] P1 touchproof jack retention slots are far larger than the dummy contact, so jack retention rests mainly on the signal-pin joint

**Location:** Footprint `Neuronic:P1_36619_Touchproof_RA` on J1–J6, J9 and J10. Slots sit at x = 56.866, y = jack ±2.54.

**Evidence**

Raw s-expression [CAD-verified]:
```
(descr "P1 36619-50 rev H; 8R003661901F; derived inch dimensions; plug faces -X. A0.3 tolerance slots. Verify sample and finished slot fit before fabrication.
(pad "" thru_hole oval (at -10.16 -2.54) (size 5 2.9) (drill oval 4.2 2.1) (layers "*.Cu" "*.Mask")
(pad "" thru_hole oval (at -10.16 2.54)  (size 5 2.9) (drill oval 4.2 2.1) (layers "*.Cu" "*.Mask")
(pad "1" thru_hole circle (at 0 0) (size 3.1 3.1) (drill 2.1) (layers "*.Cu" "*.Mask")
```

`Shop-notes.txt` confirms: "16 plated rounded slots, 4.20 long x 2.10 wide (minimum 4.10 x 2.00), isolated retention pads."

**Primary source** [DS-verified]: P1 DWG 36619-50 rev H.

- Dummy (retention) contact cross-section `.046 [1.2]` × `.02 [0.5]`, which I confirmed on a zoomed render (`run2/p1-zoom.png`).
- Dummies at `.40 [10.2]` behind the signal pin, `2X .10 [2.5]` apart.
- Pin length `.16 [4]`.
- "EXTRACTION FORCE: 2-7 LBS", which is 9–31 N per plug pull. "LIFE CYCLE: 1000+ INSERTIONS".

**Clearance** [calculated]:

- The 1.2 × 0.5 mm tab in a 4.2 × 2.1 mm slot leaves 1.5 mm per side along the slot and 0.8 mm per side across it. Hand soldering will not reliably fill a plated barrel at that clearance. The joint becomes a fillet that wets the tab only partly.
- The signal pin (Ø1.5 mm in a 2.1 mm hole, 0.3 mm per side) will fill well, so it ends up carrying most of the load.
- The jack front face is at x = 49.5, 0.5 mm past the board edge at x = 50 [CAD-verified]. Each plug pull therefore loads the joints directly, with a moment arm of about 3 mm (half the 6.4 mm body height) [calculated].

**What breaks:** Repeated electrode plugging (9–31 N, more than 1000 cycles) works on the signal-pin barrel and pad. The risks are a cracked joint or a lifted pad, which show up as an intermittent electrode contact and raw-signal artifacts. That is the worst kind of fault for an EEG data set. Confidence that this causes failures is medium: the real tab geometry and fill must be confirmed on a sample. The footprint description itself asks for a "sample and finished slot fit" check before fabrication, and I found no record that it was done.

**Minimal fix**

- Before ordering, fit and solder a real jack on a bare or old board and pull-test it. This can be combined with the V-07 caliper check.
- If the tab really is 1.2 × 0.5 mm [PCB RESPIN REQUIRED]: shrink the slot to about 1.8 × 1.1 mm finished. That still allows ±0.25 mm positional tolerance.
- Workaround for A0.7 [BOM / ASSEMBLY ONLY]: flood both slots with solder from both sides and add a bead of epoxy or structural hot-melt under each jack body. Add cable strain relief so plug pulls do not land on the board.

**Confidence:** Medium-high on the geometry. The failure rate is [unverified/bench-only].

### T4-04 [P2] J11 is documented both as a "shrouded"/"box" header and as a plain male header; with an unshrouded header, pin-2 keying does not stop one-row offset mis-mates (relates to V-09)

**Location:** J11 at (137, 96), footprint `Neuronic:PinHeader_2x07_P2.54mm_Vertical_KeyShroud`, MPN Würth 61301421121.

**Evidence** [CAD-verified]

- Footprint description: `(descr "J11 2x7 2.54 mm vertical header, Wuerth WR-PHD 1.10 mm hole pattern; courtyard admits a shrouded box header; pad 2 is the keyed unconnected position")`.
- `parts-a07.json` J11:
  - `"specification": "WR-PHD 2 x 7, 2.54 mm, vertical male header"`
  - `"review": "Base only. 2x7 shrouded header; pin 2 keyed."`
- `Shop-notes.txt`: "J11 (2x7 box header)".
- `Polarity-notes.txt`: "J11 Wurth 2x7 header (base): pin 2 post removed / socket cavity 2 blocked".
- Silkscreen is only a pin-field outline, a pin-1 corner bracket and "J11 KEY 2". The F.Fab outline is box-header sized (−3.18…5.72 × −5.08…20.32 mm).
- The part itself is unshrouded per distributor listings **[unverified]**, because the Würth PDF was Access Denied.
- Pin map [CAD-verified]: 1 GND, 2 not connected, 3–5 HOST_SPI_SCLK/MOSI/MISO, 6 CS1, 7 DRDY, 8 RESET, 9 START, 10 PWDN, 11 HOST_3V3, 12 IF_EN, 13 CS2, 14 CS3. Numbering is odd/even and matches the AGENTS.md J11 contract (1 GND, 2 keyed, 11 supply, 12 IF_EN).

**What breaks** [calculated from the pin map]

On an unshrouded 2×7 header, a blocked cavity 2 stops three mis-mates: a 180° rotation (cavity 2 meets pin 13), a one-row shift toward pins 13/14 (cavity 2 meets pin 4), and a one-column shift away from the pin-2 column (cavity 2 meets pin 1). It does not stop a socket shifted one row past the pin-1 end, where cavity n lands on pin n−2:

- Host GND (cavity 1) touches nothing.
- Host HOST_3V3 (cavity 11) lands on pin 9 (HOST_ADS_START).
- HOST_SCLK lands on pin 1 (GND).

Nor does it stop a socket shifted one column toward the pin-2 side. Cavity 2 then hangs off the header, host GND (cavity 1) sits over the empty pin-2 position, and HOST_3V3 (cavity 11) lands on pin 12 (IF_EN). In either case the EEG board would be powered and referenced through I/O pins. AGENTS.md requires harness keying that blocks such mis-mates, and V-09 is open.

**Minimal fix**

- [BOM / ASSEMBLY ONLY] Buy a genuinely shrouded (box) 2×7 header whose drawing fits the 1.10 mm holes and the box-shaped courtyard. Fit it with its notch toward the matching cable key. Also block cavity 2 in the IDC socket. Then make `parts-a07.json` `specification`/`review`, the Shop-notes and the Polarity-notes agree on one MPN.
- On a respin: add the shroud outline and notch side to F.SilkS.

**Confidence:** High for the documentation conflict. Medium for the MPN being unshrouded [unverified].

### T4-05 [P3] B.Cu digital traces run over the In2 routing channel with no adjacent reference; short broadside overlaps B.Cu↔In2

**Location:** Central channel at x ≈ 104–117 mm, y ≈ 95–147 mm.

**Evidence** [CAD-verified]

Stackup per Shop-notes: In2 is 0.21 mm from B.Cu and 1.065 mm from In1 (GND). B.Cu has no pour; the only zones are GND on In1 and In2.

B.Cu length lying over In2 voids:

| Net | Length |
| --- | --- |
| SPI_MOSI | 27.3 mm |
| ADS_START | 25.9 mm |
| MARK | 23.4 mm |
| STACK_PG | 20.0 mm |
| AVDD_5V | 17.4 mm |
| ADS_DRDY_N | 13.3 mm |
| ADS_PWDN_N | 13.0 mm |
| ADS_CLK | 11.9 mm |

B.Cu/In2 broadside overlap (0.21 mm apart):

| Pair | Overlap |
| --- | --- |
| MARK over ADS_CS3_N | 8.07 mm (x 115.6–117, y 131.7–144.3) |
| MARK / ADS_RESET_N | 4.7 mm |
| ADS_DRDY_N / SPI_SCLK | 4.4 mm |
| STACK_PG / ADS_CS3_N | 4.25 mm |

The rest are about 1 mm crossings. No analog net overlaps a digital net between In2 and B.Cu within 1 mm (`couple2.py`).

**Why it matters, and the margin**

- STACK_PG has these pads: D18.1, J18.8, R92.1 (10 k pull-up, base only), TP9.1, U10.3 MR and U12.1 [CAD-verified]. It has no capacitor anywhere.
- TPS3808 MR responds to pulses as short as t_w = 0.001 µs (SBVS050N timing table) [DS-verified]. A glitch below 0.3 × VDD on STACK_PG would stop Y1 for the 12–28 ms reset delay (CT open) [DS-verified].
- [calculated] Mutual capacitance for 4.25 mm × 0.2 mm at 0.21 mm (εr 4.4) is about 0.16 pF, or about 0.3 pF with fringing, per board. With three boards that is ≈ 0.9 pF against an assumed ≥ 25 pF of net capacitance. A 3.3 V CS3 edge then gives ≈ 0.1 V, more than 20× below the 2.3 V dip needed to trip MR.
- MARK is sampled as a level, not an edge, so the coupling is harmless there.

**Minimal fix**

- For this order: none required [FIRMWARE / BENCH WORKAROUND]. Scope TP9 (STACK_PG) with a trigger below 1.5 V during sustained SPI traffic on a full stack.
- On a respin [PCB RESPIN REQUIRED]: add a 100 pF–1 nF pad on STACK_PG at U10.3. Keep B.Cu signals over In2 GND, or swap so In2 carries only short jogs.

**Confidence:** High on the geometry. The crosstalk margin is [calculated].

### T4-06 [P3] ADS_CLK runs about 91 mm per board through the stack, with dead stubs on expansions

**Location:** Net ADS_CLK. Base: Y1.3 → R70 (100 Ω) → ADS_CLK.

**Evidence** [CAD-verified]

- Routing per board: F.Cu 9.8 mm + B.Cu 41.4 mm + In2 39.9 mm = 91.2 mm.
- Branches:
  - TP2 stub of about 18 mm on B.Cu at x = 140.4.
  - R71 (100 k hold-low).
  - J18.23, flanked by GND on J18.21, J18.22 and J18.24.
  - B.Cu at y = 137.66 → In2 at x = 105.85 (25.4 mm) → U1.37.
- On slots 2 and 3, Y1, R70 and R71 are DNP (`BOM-slot2.csv`), so the Y1/R70 branch and TP2 are unterminated stubs.

**Analysis** [calculated]

- About 3 × 91 mm of trace, plus 3 CLK inputs, plus connectors, gives roughly 40–50 pF.
- With the 100 Ω source resistor plus the SiT8008 output (≈ 30 Ω assumed), τ ≈ 6 ns, so the 10–90 % edge is about 13 ns.
- One-way flight time is about 1.8 ns. The net behaves as a lumped load, so no reflection ringing is expected.
- Nearest analog copper: ADS_CLK ↔ VCAP2 4.3 mm on F.Cu; ADS_CLK ↔ EEG nets more than 6 mm (`clkmin.py`).

**What could break:** A non-monotonic edge at the far ADS (slot 3) could double-clock it. This is unlikely given the 100 Ω and the lumped behaviour.

**Fix:** None required [FIRMWARE / BENCH WORKAROUND]. Scope U1.37 on slot 3 with the full stack attached. Check that edges are monotonic and overshoot stays below DVDD + 0.3 V.

**Confidence:** Medium. The analysis is [calculated].

### T4-07 [P3] VCAP1/VCAP2 pads and traces are close to SPI_MOSI and ADS_RESET_N

**Evidence** [CAD-verified]

| Pair | Gap |
| --- | --- |
| C24 pad 1 (VCAP1) ↔ SPI_MOSI | 0.24 mm |
| C25 pad 1 (VCAP2) ↔ ADS_RESET_N | 0.225 mm |
| C25 pad 1 (VCAP2) ↔ SPI_MOSI | 0.281 mm |
| VCAP2 ↔ SPI_MOSI, parallel on F.Cu | 0.705 mm gap over 8.66 mm (the closest analog/digital track pair on the board) |

Nearest clock-to-analog spacings: SPI_SCLK ↔ REF_BUF 1.84 mm on F.Cu; ADS_CLK ↔ VCAP2 4.3 mm.

**Assessment:** The VCAP nodes are bypassed by 100 µF (C24) and by C25, a ceramic, so their impedance at MOSI edge frequencies is milliohms [calculated]. The coupled noise is negligible. MOSI is also quiet during conversion if firmware does not write while sampling (intent).

**Fix:** None now. On a respin, keep SPI traces at least 0.5 mm from VCAP pads. [PCB RESPIN REQUIRED, optional]

**Confidence:** High that this is minor.

### T4-08 [P3] F1 (MF-MSMF020/33X-2, 1812) uses a generic 1812 land, not the Bourns "Style 2" pad

**Evidence**

- [CAD-verified] `Fuse_1812_4532Metric`: pads 1.125 × 3.4 mm at ±2.1375 mm (inner gap 3.15 mm, outer extent 5.40 mm). Raw:
  ```
  PAD 1 net=VBAT_RAW xy 122.638 68.0 sz 1.125 3.4
  PAD 2 net=VBAT_FUSED xy 118.362 68.0 sz 1.125 3.4
  ```
- [DS-verified] Bourns MF-MSMF Rev. BE 09/26: MF-MSMF020/33X uses Style 2 with recommended pads of 1.68 ± 0.05 along the axis × 2.95 ± 0.10, and a gap of 3.1 ± 0.10.
- The KiCad pads are about 0.55 mm shorter along the axis, leaving smaller toe fillets.
- Bourns advises against soldering iron assembly. Polarity-notes already calls for hot air or a hotplate.

**What breaks:** A weaker joint on the only battery-path fuse. Electrically the part is fine at about 90 mA [calculated].

**Fix:** [BOM / ASSEMBLY ONLY] Use hot air as noted and inspect the fillets. On a respin, use the Bourns Style 2 land.

**Confidence:** High.

### T4-09 [P3] U1 TQFP-64 land is IPC-nominal, with only about 0.3 mm toe for hand drag-soldering

**Evidence**

- [CAD-verified] Pads are 1.475 × 0.3 mm centred at ±5.6625 mm, so the outer pad edge is at 6.40 mm and the inner edge at 4.925 mm.
- [DS-verified] TI MTQF006A (PAG, 4040282/C): lead span 11.80–12.20, foot 0.45–0.75, lead width 0.17–0.27.
- [calculated]
  - Toe extension is 0.30 mm beyond the maximum lead tip.
  - Heel is ≥ 0.225 mm.
  - The solder-mask web between pads is 0.20 mm (mask expansion 0).
- The pin-1 silk polygon sits next to pad 1 at the top-left [CAD-verified]. Pin-function mapping is clean (see coverage).

**What breaks:** Nothing for reflow. For drag soldering there is little visible toe, which makes bridges harder to see and wick. Whether JLC holds the 0.20 mm green-mask web is [unverified].

**Fix:** [BOM / ASSEMBLY ONLY] Use flux-rich drag soldering and inspect every side under magnification. On a respin, use 0.5–0.8 mm toe extension. Ask JLC to keep the mask web or accept gang relief.

**Confidence:** High.

### T4-10 [P3] The Gerber job file stackup is KiCad's default and contradicts Shop-notes

**Evidence** [Gerber-verified]

`neuronic_a07-job.gbrjob` `MaterialStackup`:
- Dielectrics are 0.48 / 0.48 / 0.48 mm FR4.
- Every copper layer is 0.035 mm.
- Finish is "None".

`Shop-notes.txt` says: "JLC04161H-7628 … prepreg 0.21 mm L1-L2 and L3-L4, core 1.065 mm … 35 um (1 oz) outer copper; 0.5 oz inner copper", and "Lead-free HASL or ENIG to be agreed".

**What breaks:** A CAM operator could take the job file literally. JLC normally builds from its order form, so the real risk is low.

**Fix:** [FAB ORDER OPTION ONLY] Select JLC04161H-7628, 1 oz outer / 0.5 oz inner, and ENIG (preferred for 0.5 mm pitch hand assembly) on the order form. Optionally set the KiCad board stackup to match and re-export.

**Confidence:** High.

### T4-11 [P3] Polarity-notes lists diodes that do not exist; the checklist premise "D1–D9" is also wrong

**Evidence**

- [CAD-verified] The board has exactly D1–D6, D9 and D16 (BAV199), D10 (SS14), and D15, D17, D18 and D19 (BAT54).
- Polarity-notes says "D1-D9,D11-D14,D16 BAV199 … (D9/D14/D16 base only)". This text comes from the same `POLARITY` string in `export_fab_a07.py:102`.
- D7, D8 and D11–D14 do not exist in the board, the BOMs or the placement files.

**What breaks:** It confuses the builder and erodes trust in the notes, together with T4-01.

**Fix:** [BOM / ASSEMBLY ONLY] Change the text to "D1–D6, D9, D16 BAV199 (D9/D16 base only)" and regenerate.

**Confidence:** High.

### T4-12 [P3] The In1 ground plane is voided along the whole J18 and J19 pin fields; small GND islands there connect only through thermal spokes

**Evidence** [CAD-verified, zone fill unfractured with pcbnew]

- In1 has one main GND polygon of 6934 mm² inside the zone outline x 69.0–143.4, y 50.6–149.4. It has no tracks.
- Its largest voids:
  - 15.4 × 5.2 mm around J19 (x 78.65–94.05, y 120.65–125.89).
  - 12.4 × 5.9 mm around J18 pins 1–10 (x 101.4–113.76, y 141.45–147.39).
  - 12.6 × 5.2 mm around J18 pins 15–24 (x 119.18–131.79, y 142.15–147.39).
- Cause: GND pins get a 0.5 mm thermal gap and other pins a 0.25 mm clearance. On a 2.54 mm pitch with 1.7 mm pads, the webs fall below the 0.2 mm minimum width [calculated].
- Eight 1.7–2.6 mm² pockets remain between the rows. They are held only by GND-pin spokes, which is why they survive island removal (`island_removal_mode 0`).
- The only other large In1 voids are the J11 corner (5 × 5 mm), the J12/J17 holes and the mounting holes.

**What breaks:** Nothing at DC. Return currents for the J18 signals flow through the 8 GND pins (J18.3, 4, 7, 18, 19, 21, 22, 24), and ADS_CLK on J18.23 is flanked by GND. The J18 voids sit 2.6 mm from the bottom edge. Inside the J19 void (an interior area) the only copper is the nets that end on J19 pins: REF_BUF (4.3 mm on B.Cu, 1.9 mm on In2) and BIASINV_OPT (1.5 mm on In2). No F.Cu track crosses either connector void, and F.Cu over all In1 voids totals at most 6.6 mm per net (`refplane.py`, `segs.json`).

**Fix:** None now. On a respin, set a solid zone connection for the J18/J19 GND pins on In1 (the hand-soldered top side is unaffected), or reduce the inner pad size on unconnected layers.

**Confidence:** High.

### T4-13 [P3] Acute-angle track junctions (possible acid traps)

**Evidence** [CAD-verified, `misc.py`]

| Location | Net and layer | Angle |
| --- | --- | --- |
| Under U1 at (99.5, 96) and (103.5, 104) | GND, F.Cu | 17.1° |
| (108.49, 103.3) | SPI_SCLK, In2 | 6.5° |
| (106.14, 130.05) | PG_LOCAL, F.Cu | 15.2° |
| (109.56, 139.95) | STACK_PG, B.Cu | 17.2° |
| — | ADS_START, B.Cu | 19–24° |
| (112.84, 97.17) | GPIO1_MARK, F.Cu | 18.7° |

**What breaks:** Rarely anything with modern etch. Worst case is a sliver or over-etch at the junction.

**Fix:** None for the order. Re-route with ≥ 45° joins in the next revision.

**Confidence:** High.

### T4-14 [P3] The ESQ 1.02 mm finished hole is Samtec's nominal; there is little margin for the square tail if the fab undersizes

**Evidence**

- [CAD-verified] J18/J19: drill 1.02 mm, pad 1.7 mm, 2.54 mm grid.
- [DS-verified] Samtec ESQ-SDT print: recommended PCB hole `.040 [1.02] DIA`. The tail is .025 in [0.64] square, with a diagonal of 0.905 mm [calculated].
- JLC's PTH tolerance (+0.13/−0.08 mm) is **[unverified]**. At −0.08 mm the hole is 0.94 mm, leaving 0.035 mm over the diagonal.

**What breaks:** Tails could bind across a 24-pin row and stress the plating. This needs force at assembly, together with the V-08 coupon.

**Fix:** [FAB ORDER OPTION ONLY] State "1.02 mm finished, −0.00/+0.08" in the order remarks if JLC allows it, or check the bare board with a pin gauge before soldering.

**Confidence:** Medium.

### T4-15 [P3] The Y1 footprint description cites a datasheet revision and page I could not verify

**Evidence**

- [CAD-verified] `Oscillator_SiT8008_5032_HandSolder` description: "datasheet rev 1.11 p.8 land pattern, pads lengthened 0.4 mm outward".
- [DS-verified] SiT8008B rev 1.08, p.11 (POD-PQFN-004-X05032-003 A04), is the source I had. Its land pattern is 2.54 × 2.2 mm pitch with 1.5 × 1.6 mm pads.
- The footprint is 2.54 × 2.6 mm pitch with 1.5 × 2.0 mm pads, which is consistent with the stated 0.4 mm extension.
- Pinout, rotation and pin 1 are correct (see coverage).

**Fix:** Documentation only.

**Confidence:** High.

## 3. Checklist coverage

| Checklist item | Result |
| --- | --- |
| **U1** ADS1299-6PAG TQFP-64 | **Checked clean.** The footprint matches the library. Pad 1 is at (94.338, 96.25), top-left, numbered CCW, and the silk pin-1 polygon is at (−5.7, −4.39) relative to it [CAD-verified]. The net map matches SBAS499C [DS-verified]: INxP = EEGx (pin 16 = EEG1 … pin 6 = EEG6), INxN = REF_MOD, 24 VREFP, 25 VREFN = GND, 31 RESV1 = GND, 41 DAISY_IN = GND, 62 BIASIN = GND, 27/29/60/64 open as allowed. The land is in T4-09. No exposed pad on PAG. |
| **Y1** SiT8008 5032 | **Checked clean** [CAD-verified + DS-verified rev 1.08 p.11]. The footprint is a pure rotation of the package top view (CCW numbering, pin 1 marked), not a mirror. Pads: 1 Y1_OE, 2 GND, 3 Y1_OUT, 4 DVDD, matching the pin table (1 OE, 2 GND, 3 OUT, 4 VDD). MPN SiT8008BI-33-33E-2.048000 decodes to 5.0 × 3.2 mm, ±50 ppm, 3.3 V, pin 1 = OE. The silk pin-1 bar is next to pad 1 at the bottom-left, matching Polarity-notes. C70 (100 nF) is 3.0 mm from Y1.4. The supply current is 3.8 mA typ / 4.5 mA max [DS-verified]. Documentation note in T4-15. |
| **U9** TPS3702 (DDC) | **Pinout clean** [DS-verified SBVS251A Table 4-1]: 1 UV = PG_LOCAL, 2 GND, 3 SENSE = AVDD_5V, 4 SET = DVDD, 5 VDD = DVDD, 6 OV = PG_LOCAL. No silk reference (T4-02). |
| **U10, U12** TPS3808 (DBV) | **Pinout clean** [DS-verified SBVS050N Table 5-1]. U10: 1 RESET = Y1_OE, 3 MR = STACK_PG, 4 CT open, 5/6 DVDD. U12: 1 RESET = STACK_PG, 3 MR open (internal 90 k pull-up), 5 SENSE = VBAT_SENSE, 6 DVDD. Swap risk in T4-02; MR glitch sensitivity in T4-05. |
| **U2, U3** TPS7A24 | **Clean** [DS-verified SBVS386E]: 1 IN = VBAT, 2 GND, 3 EN = VBAT, 4 NC tied to GND (allowed), 5 OUT. |
| **U8** SN74LVC1G17 | **Clean** [DS-verified SCES351Y]: 1 NC, 2 A, 3 GND, 4 Y, 5 VCC. |
| **U11** OPA376 | **Clean** [DS-verified SBOS406G]: 1 OUT, 2 V−, 3 +IN, 4 −IN, 5 V+. |
| **U4, U5, U7** TXU0304 (PW) | **Clean** [DS-verified SCES935A Table 6-1]: 1 VCCA, 2–4 A1–A3, 5 A4/Y, 6/9 NC, 7 GND, 8 OE, 10–13 B-side, 14 VCCB. All three are rotated 180°, with the silk pin-1 polygon next to pad 1 (U4 polygon at +2.9, +2.58 beside pad 1 at +2.86, +1.95). |
| **D1–D9, D15–D19** | **Premise discrepancy:** D7 and D8 do not exist (T4-11). **BAV199** (D1–D6, D9, D16): pad 1 GND, pad 2 AVDD (DVDD for D16), pad 3 node, matching the NXP pinout 1 anode, 2 cathode, 3 common [DS-verified]. **BAT54** (D15, D17, D18, D19): pad 1 anode, 3 cathode (onsemi Case 318 Style 8 / Diodes DS11005) [DS-verified]. D15 DVDD→MARK_PU, D17 VREFP→AVDD, D18 STACK_PG→PG_LOCAL, D19 AVDD→VBAT, all matching `parts-a07.json` intent. Silk/swap risk in T4-02. |
| **D10** SS14 (SMA) | **Clean.** Pad 1 is the cathode (silk bracket and fab bar) on VBAT_DIODE; pad 2 is the anode on VBAT_FUSED [CAD-verified]. Vishay 88746: the band is the cathode [DS-verified]. |
| **C24** T491B 100 µF | **Polarity clean.** At rotation −90, pad 1 (+, chamfer and silk bar) is VCAP1 at (104, 111.16) and pad 2 is GND [CAD-verified]. KEMET T491: the anode (+) is marked [DS-verified]. The land is not checked against KEMET's recommendation (KEMET site unavailable) [unverified]. |
| **J1–J6, J9, J10** P1 36619-50 | **Positions clean, retention issue in T4-03.** Signal Ø2.1 hole for the Ø1.5 pin, dummies at −10.16 / ±2.54, front face 0.5 mm past the edge [CAD + DS-verified]. Label chain verified: silk CHk at y = jack − 2.4 → Jk → CONTACT_k → R(2k−1) → INPUT_RMID_k → R(2k) → EEGk → U1 INkP. REF = J9 = CONTACT_REF; BIAS = J10 = CONTACT_BIAS [CAD-verified]. |
| **J18, J19** Samtec ESQ | **Checked clean.** Pin 1 at the origin with the even row at +2.54 (odd/even numbering per Samtec) [DS-verified]. 1.02 mm holes per the ESQ-SDT print. Every board has identical XY and all parts are top-side, so tails mate straight down with no mirror [CAD-verified]. J18 map: 1/2 VBAT, 5/6 DVDD, 8 STACK_PG, 9 START, 10 RESET, 11 PWDN, 12 MARK, 13–15 CS1–3, 16 MISO, 17 MOSI, 20 SCLK, 23 ADS_CLK, and 8 GND pins. J19: 3 REF_BUF, 11 BIASINV_OPT, the rest GND. Margins in T4-14 and T4-12. |
| **J11** 2×7 header | **Numbering and pin map clean**, matching the AGENTS.md contract (1 GND, 2 unwired, 11 HOST_3V3, 12 IF_EN). Shroud/keying conflict in T4-04. |
| **J12, J17** JST XH | **Clean.** 1.0 mm drill; JST J50014297 gives φ1 +0.1/0 [DS-verified]. Silk "1+ 2-" by J12 and "J17 MARKER BENCH ONLY". |
| **SW1** | 1.1 mm holes for a 2-pin 2.54 mm header [CAD-verified]. The Würth 61300211121 drawing was not obtained, so hole fit is **[unverified]**. A typical 0.64 mm square post (0.905 mm diagonal) fits [assumed]. |
| **F1** | Polarity not applicable. Land issue in T4-08. |
| **H1–H4** | **Clean.** NPTH 3.2 mm at (56, 54), (140, 54), (140, 146), (54, 146). The 2 mm H1 offset blocks a 180° board rotation in the stack: rotated, H1 lands at (138, 146) against H3 at (140, 146) [calculated]. No outer copper within 4 mm of any hole [CAD-verified]. |
| **Test points** | **Clean.** 1.5 mm SMD pads at x = 142, labelled on silk (DRDY, AVDD, DVDD, GND, CLK, SPG, PG) [CAD-verified]. |
| **In1 integrity** | **Mostly clean.** One main polygon (6934 mm²) and no tracks. The only large voids are the connector fields (T4-12). F.Cu runs over In1 voids for at most 6.6 mm per net, all at via or PTH antipads [CAD-verified, `refplane.py`]. No GND plane under the jack strip (x < 69); patient contacts cross only 1.9 mm of unplaned F.Cu each. |
| **Analog vs clock/digital coupling** | **Checked; P3 notes only** (T4-05, T4-06, T4-07). No analog/digital overlap between In2 and B.Cu within 1 mm. The closest analog/digital tracks are VCAP2/MOSI at 0.705 mm. ADS_CLK is ≥ 4.3 mm from any analog track and > 6 mm from EEG nets. SPI_SCLK is ≥ 1.84 mm from REF_BUF [CAD-verified]. EEG2–4 make short (≤ 6 mm) excursions to B.Cu/In2 near U1 with no digital neighbour within 1 mm. |
| **Decoupling** | **Checked clean** [CAD-verified, `decap.py`]. U1: AVDD pins have a cap at 2.1–3.5 mm; DVDD pin 48 has C39 at 2.0 mm; pin 50 has C40 at 4.75 mm. VCAP1/C24 5.94 mm, VCAP2/C25 2.71 mm, VCAP3/C26 3.34 mm, VCAP4/C28 5.39 mm, VREFP C29/C30 2.7 mm. Other ICs have caps at 2.1–4.1 mm. Every IC GND pin has a GND via within 1.2–1.75 mm. VCAP1 and VCAP4 are longer than ideal but they are DC reference nodes. |
| **Thermal relief on ground PTH pins** | **Clean.** In1/In2 zones use thermal relief (gap 0.5, spoke 0.5, at least 2 spokes, no `zone_connect` overrides). All GND PTH pins on J18, J19, J11, J12 and J17 are relieved, so they are hand-solderable [CAD-verified]. There are no outer-layer pours. |
| **Power-track current for 3 boards** | **Checked clean** [calculated]. Per module, AVDD ≈ 5.57 mA (ADS1299-6 IAVDD typ, SBAS499C) + 2 × 10.0 mA (R50 and R52, 499 Ω across AVDD) + OPA376 on the base ≈ 26 mA. DVDD from the base (U3 base only) ≈ 10 mA for the whole stack (3 × 0.66 mA IDVDD, R51 3.3 mA, Y1 3.8 mA, straps). VBAT through F1/D10 ≈ 90 mA; J18.1/2 to slot 2 ≈ 52 mA; slot 2 to slot 3 ≈ 26 mA. Tracks are 0.25 mm: VBAT F.Cu 49.8 mm, In2 53.4 mm (0.5 oz, ≈ 0.21 Ω → ≈ 20 mV), B.Cu 15.2 mm. AVDD/DVDD 0.15–0.25 mm. ESQ is rated 5.7 A per pin [DS-verified]. F1 hold is 0.20 A [DS-verified], about 2× margin. The 20 mA of R50/R52 bleed per board dominates and belongs to T1/T2. |
| **Acid traps** | T4-13. |
| **Islands** | T4-12. Island removal mode 0 (remove); only spoke-fed pockets remain. |
| **Silk over pads** | **Clean.** No silk/mask-opening collisions (`silk2.py`). The silk Gerber regenerated with `--subtract-soldermask` matches the shipped one [Gerber-verified]. |
| **Legends** | Board ID "NEURONIC A0.7 / BENCH ONLY", "BASE = TOP OF STACK", "STACK ONLY WITH POWER OFF", "NO BODY CONNECTION", slot/CS/strap table, slot checkbox, "J11 KEY 2", "▲ JACKS THIS SIDE", DNP notes for R58, R72 and R98 [CAD-verified]. Missing references in T4-02; Polarity-notes errors in T4-01 and T4-11. |
| **Footprint vs library** (implicit) | **Clean.** Every embedded footprint equals its library `.kicad_mod`, apart from the MountingHole `board_only`/clearance 0.5 attributes and number formatting on the P1 jack. The ESQ copies in `hardware-a0.7/footprints` are identical [CAD-verified]. |
| **DRC and fab-output fidelity** (implicit) | **Clean.** DRC with saved fills and with refill: 0 violations, 0 unconnected, 0 parity errors. Ignored checks: missing courtyard, track not centred on via, tuning-profile geometry, footprint-filter mismatch, PTH/NPTH inside courtyard, footprint-type mismatch. Rules: clearance 0.2, minimum track 0.15, via 0.6/0.3, copper-to-edge 0.5. Regenerated F/B/In1/In2 copper, masks, Edge_Cuts and PTH/NPTH drills match the shipped zip [Gerber-verified]. Drill tools: 0.30 (243 vias), 1.00, 1.02, 1.10, 2.10, 4.2×2.1 slots, NPTH 3.20. Vias are tented both sides; via-to-SMD-pad spacing ≥ 0.15 mm. `Shop-notes.txt` in the zip equals the repo copy apart from line endings. Stackup in the job file: T4-10. |

**Known gates, briefly re-assessed**

- **V-07 (plug grip at 10.00 mm pitch):** still open. Combine it with the T4-03 pull test.
- **V-08 (ESQ hand-solder coupon):** still open. Add the T4-14 pin-gauge check.
- **V-09 (J11 harness keying):** still open. T4-04 shows that the current part does not stop row or column offsets.
- **V-10 (component heights, standoff MPN):** fit is plausible [calculated].
  - Lower-board jack body 6.4 mm + upper-board jack pins protruding 2.4 mm = 8.8 mm, against the 12.0 mm gap (M3 × 12 per `design-a07.json`). The tall connectors (J11, J12, J17, SW1) are base-only, on the top board.
  - ESQ insertion ≈ 4.81 mm, inside the 3.68–6.35 mm window (using the Samtec -13 dimensions; B is inferred).
  - Still open until the parts are measured.

## 4. Bench-only items

1. **Jack retention (T4-03):** solder a real P1 jack in a fabricated slot, section or X-ray the slot fill, then pull-test to 31 N (7 lbf) for 50 or more cycles and check the signal-pin pad for lift.
2. **ADS_CLK at slot 3 (T4-06):** probe U1.37 on slot 3 with the full stack. Edges must be monotonic, overshoot below DVDD + 0.3 V, and the duty cycle within the ADS1299 limits.
3. **STACK_PG glitch (T4-05):** probe TP9 with persistence and a trigger below 1.5 V during continuous 3-board streaming. Expect no event. Also watch Y1_OE.
4. **ESQ hole fit (T4-14):** pin-gauge J18/J19 holes on the bare board (0.94 mm should pass), then insert the parts dry before soldering (V-08).
5. **J11 mating (T4-04, V-09):** try every one-row and one-column offset with the real harness. Every mis-mate must be physically impossible.
6. **Stack DC drops:** at about 90 mA, measure VBAT and GND offset between slot 1 and slot 3 at J18 (expect tens of mV), and DVDD at slot 3.
7. **U1 hand-solder inspection (T4-09):** inspect all four sides under magnification and check the 0.20 mm mask webs on the received boards.
8. **F1 joints (T4-08):** after hot-air reflow, inspect both fillets.
9. **Assembly verification (T4-01, T4-02):** before power-up, read the markings on U10/U12 and every SOT-23 diode against `Assembly-top.pdf`. Measure the R83/R84 pattern per slot against `BOM-slot*.csv`, not Polarity-notes.
