# Neuronic A0.7 pre-order review — Track T2: power tree, start-up sequencing, supervisors (U9/U10/U12), STACK_PG interlock and faults

Reviewer: Claude (independent, adversarial, read-only). Date: 2026-12-09.

## 1. Header

- **Commit under review:** `d697a82ece1c3616b0399901e335458a3846b3a7` (branch `a0.7/stackable-ads1299-6`). Verified with `git -C "<SNAP>" rev-parse HEAD` → `d697a82ece1c3616b0399901e335458a3846b3a7`; `git status --short` printed nothing.
- **Snapshot used:** `C:/Users/MSI/AppData/Local/Temp/claude/f19598858ea53bf1/1f862c6d-5bc7-4374-8fc1-96d03dac3db8/scratchpad/a07-preorder-d697a82` (SNAP). The fallback worktree was not used. Note: SNAP already contained an untracked `hardware-a0.7/kicad/~neuronic_a07.kicad_pro.lck` (11:20) and a `neuronic_a07.kicad_prl` with an 11:09 timestamp before my first command (11:26). Neither was created by me. I wrote nothing into SNAP.
- **Scratch:** the assigned folder `.../preorder/T2` already held another reviewer's files (`a07.net`, `pcb_audit.py`, `datasheets/`, and others, 11:09–11:20). I did not read, use or modify them. All my files are in `.../preorder/T2/c/`.
- **Tools and scripts I ran** (all outputs in `.../preorder/T2/c/`):
  - Copied `hardware-a0.7/kicad/` to `T2/c/kicad/`. Ran `kicad-cli sch export netlist --format kicadxml` (KiCad 10.0.7) on the copy to get `net.xml`, then parsed it with `scripts/net.py` into `net.txt`.
  - `scripts/pcbdump.py` (KiCad Python, pcbnew) wrote `pcb.json` (167 footprints, 1594 tracks/vias, 2 zones).
  - `scripts/cmp.py` compared schematic nets with PCB pad nets: **490/490 pads identical, 0 mismatches**.
  - `scripts/show.py`, `scripts/rawpads.py`, `scripts/fpgfx.py` and `scripts/tracks.py` extracted pads, silk and copper.
  - `kicad-cli pcb drc --schematic-parity --severity-all` on the copy wrote `drc.json`: **0 violations, 0 unconnected, 0 parity issues**.
  - Unzipped `fabrication/A0.7/Neuronic-A0.7-bare-board-review.zip` to `T2/c/zip/bare/` and parsed the X2 net attributes in `neuronic_a07-In2_Cu.gbr`.
  - `scripts/calc.py` holds all budget and interlock arithmetic.
  - `scripts/pdf2txt.py` and `scripts/pdfpng.py` extracted text and page images with PyMuPDF (lead venv, read-only, `-I`).
- **Datasheets fetched fresh** (curl, saved and extracted to `T2/c/ds/`):
  - TI TPS7A24, **SBVS386E** (Aug 2019, rev. Sep 2022): https://www.ti.com/lit/ds/symlink/tps7a24.pdf
  - TI TPS3702, **SBVS251A** (Jan 2015, rev. Feb 2024): https://www.ti.com/lit/ds/symlink/tps3702.pdf
  - TI TPS3808, **SBVS050N** (May 2004, rev. Aug 2026): https://www.ti.com/lit/ds/symlink/tps3808.pdf
  - TI ADS1299/-4/-6, **SBAS499C** (Jul 2012, rev. Jan 2017): https://www.ti.com/lit/ds/symlink/ads1299.pdf
  - TI TXU0304, **SCES935A** (May 2021, rev. Nov 2021): https://www.ti.com/lit/ds/symlink/txu0304.pdf
  - TI OPA376, **SBOS406G** (rev. Dec 2015): https://www.ti.com/lit/ds/symlink/opa376.pdf
  - TI SN74LVC1G17, **SCES351Y** (rev. Oct 2025): https://www.ti.com/lit/ds/symlink/sn74lvc1g17.pdf
  - Bourns MF-MSMF series, **Rev. BE 09/26**: https://www.bourns.com/docs/Product-Datasheets/mf-msmf.pdf
  - Vishay SS12–SS16, **doc 88746, rev. 23-Apr-2020**: https://www.vishay.com/docs/88746/ss12.pdf
  - BAT54 substitutes (Nexperia `assets.nexperia.com/.../BAT54_SER.pdf` returned **HTTP 403** twice, so the Nexperia BAT54,215 sheet is **not** verified):
    - onsemi **BAT54LT1/D Rev. 18** (Nov 2024): https://www.onsemi.com/download/data-sheet/pdf/bat54lt1-d.pdf
    - Diodes Inc. **DS11005 Rev. 35-2**: https://www.diodes.com/assets/Datasheets/ds11005.pdf
    - Both give the same V_F maxima.
  - U3 alternate: onsemi **NCV8730/D Rev. 8** (Dec 2025): https://www.onsemi.com/download/data-sheet/pdf/ncv8730-d.pdf (plus NCP730/D).
  - Not fetched by me: SiTime SiT8008B **rev. 1.08** (1-Jan-2023). I used the lead's extract at `.../preorder/lead/ds/sit8008.txt`.
  - Not fetched: Nexperia BAV199 (403, same CDN).

**Overall T2 verdict:** I found **no P0 or P1** in the power tree or interlock.
- The copper matches the schematic exactly.
- Every supervisor and regulator pinout matches its datasheet.
- The diode-OR logic margins are comfortable.
- The current, thermal, PTC and dropout budgets all close.

The interlock has one real latent **P2** trap: firmware can lock out the whole stack, and only a manual power cycle recovers it. Seven P3 items follow.

---

## 2. Findings (most severe first)

### T2-01 [P2] Configuring any module's ADS1299 GPIO2 as an output (low) stops the clock for the whole stack, and nothing short of a battery power cycle recovers it

**Location:**
- `stack.kicad_sch` / PCB: PG_LOCAL → R85 (1 kΩ) → U1.44 GPIO2, on every module.
  - R85 @ (101.6, 131.0) mm F.Cu: pad 1 PG_LOCAL, pad 2 GPIO2_PG.
  - R87 10 kΩ pull-up @ (108.4, 131.0).
  - D18 @ (106.0, 135.8): pad 1 STACK_PG = anode, pad 3 PG_LOCAL = cathode.
- U10 @ (118.7, 135.8): pad 3 MR_N = STACK_PG, pad 1 RESET_N = Y1_OE.
- Y1 pad 1 OE.

**Evidence:**
- [CAD-verified] Netlist exported from the saved schematic:
  ```
  PG_LOCAL [6]: D18.3(K_3) R85.1() R87.1() TP8.1(1_1) U9.1(UV_1) U9.6(OV_6)
  GPIO2_PG [2]: R85.2() U1.44(GPIO2_44)
  STACK_PG [6]: D18.1(A_1) J18.8(Pin_8_8) R92.1() TP9.1(1_1) U10.3(~{MR}_3) U12.1(~{RESET}_1)
  Y1_OE [3]: R101.1() U10.1(~{RESET}_1) Y1.1(OE_1)
  ```
- [CAD-verified] PCB pads (rawpads.py): `R85 (pad "1" … (net "PG_LOCAL")) (pad "2" … (net "GPIO2_PG"))`; `D18 (pad "1" … "STACK_PG") (pad "3" … "PG_LOCAL")`.
- [DS-verified] SBAS499C §9.3.2.3 and Table 25 (GPIO register 0x14):
  - "GPIOC[4:1] … 0 : Output, 1 : Input"; reset value Fh.
  - "As outputs, a write to the GPIOD sets the output value"; GPIOD reset value 0h.
  - So **writing 0x00 to register 0x14 drives GPIO2 low**.
- [DS-verified] SBAS499C §9.4.2:
  - "After a reset, 18 tCLK cycles are required to complete initialization of the configuration registers to default states."
  - Table 30: t_RST = 2 tCLK.
  - Command decoding needs t_SDECODE = 4 tCLK (§9.5.x, p.41–42).
  - With CLK gated off, neither a RESET pulse nor a command can restore GPIOC. The A0.7 host rules (interface-a07.json) also rely on "valid ID readback confirms ADS_CLK is running".
- [DS-verified] TPS3808 SBVS050N §6.5: MR V_IL ≤ 0.3·VDD, V_IH ≥ 0.7·VDD, R_MR 70–90 kΩ; §6.6: t_w(MR) = 1 ns typ.
- [calculated] GPIO2 output low, with R_on = 100 Ω typ (ADS V_OL ≤ 0.1·DVDD at 500 µA allows R_on up to ~660 Ω):
  - PG_LOCAL node: V/(1.1 kΩ) = (3.3−V)/10 kΩ + (3.0−V)/9 kΩ, so V ≈ 0.59 V.
  - STACK_PG ≈ 0.59 + V_F(BAT54 at ~0.3 mA) ≈ 0.84 V, below 0.3 × 3.30 = 0.99 V. **MR asserts, Y1_OE goes low and the clock stops on all modules.**
  - With R_on = 660 Ω: STACK_PG ≈ 1.07 V, between V_IL and V_IH. The state is indeterminate.
- [calculated] The same 0x00 write also makes GPIO3/GPIO4 outputs sink 3.3 V/1 kΩ = 3.3 mA each into the R83/R84 slot straps. That is 6.6× the 500 µA at which V_OL is characterised (SBAS499C §7.5 p.10; still under the 10 mA abs-max clause). The slot code then reads 00.

**What breaks:**
- One bad register image is enough: firmware that forgets to set 0x14 = 0x0F after a `memset` (the current A0.6 code does `memset(registers,0,24)` and then explicitly sets `registers[0x14] = 0x0F`), or a single MOSI bit error in the 4-byte burst that starts at 0x14.
- Either one sends one module's GPIO2 low. U10 then holds Y1_OE low and **all three ADS1299s lose CLK**. SPI and RESET stop working, and the firmware's read-back verify fails forever.
- The host cannot power-cycle the stack. A person must toggle SW1.
- The symptom (every module silent) gives no hint of the cause.

**Minimal fix:**
- [FIRMWARE / BENCH WORKAROUND]
  - Never write GPIOC2 = 0. Build register images from an explicit template with 0x14 = 0x0F.
  - Write GPIO in a separate single-register WREG, then read it back immediately.
  - If SPI goes dead right after a GPIO write, tell the operator to cycle SW1.
- Optional [BOM / ASSEMBLY ONLY]: change R85 from 1 kΩ to 47 kΩ (the RC0805FR-0747KL already on the BOM) [calculated]:
  - GPIO2 output low then gives PG_LOCAL = 3.3·47/57 ≈ 2.72 V and STACK_PG ≈ 2.9–3.0 V, above V_IH 2.31 V. The interlock becomes immune.
  - GPIO2 read margin with the spec-max 10 µA input leakage: 3.234 − 10 µA·57 kΩ = 2.66 V vs V_IH 0.8·DVDD = 2.59 V. That is marginal at spec-max leakage and ample at typical nA leakage.
  - The U9 → D18 path is unaffected.

**Confidence:** high on the mechanism; medium on whether the worst-case R_on lands in the indeterminate band.

---

### T2-02 [P3] U12 VBAT-monitor SENSE pin has no bypass capacitor

**Location:**
- Net VBAT_SENSE: R99 pad 2 @ (113.4, 130.69), R100 pad 1 @ (110.9, 132.51), U12 pad 5 @ (113.44, 135.80). All on F.Cu, 7.7 mm of 0.25 mm track.

**Evidence:**
- [CAD-verified] `VBAT_SENSE [3]: R100.1() R99.2() U12.5(SENSE_5)`. No capacitor is on the net, and none is in the BOM for it.
- [DS-verified] SBVS050N §7.3.1: "Good analog design practice is to put a from 1nF to 10nF bypass capacitor on the SENSE input to reduce sensitivity to transients and layout parasitics."
- [calculated] Source impedance is 127 kΩ ∥ 10 kΩ = 9.27 kΩ.
- [DS-verified] The trip is 0.405 V × 13.7 = 5.44–5.66 V (G01 ±2%, §6.5) and releases at ≤ 5.84 V (hysteresis ≤ 3%). There is no specified minimum hysteresis (§6.5 lists 1.5% typ / 3% max).
- [assumed, from docs/A0_7_STACK_ARCHITECTURE.md §8.6 intent] The ESP32-P4 host will draw its Wi-Fi bursts from the same pack, and its sag is budgeted at ≤ 0.55 V.

**What breaks:** Near the end of the battery, any fast VBAT dip (radio bursts, contact bounce, ESD pickup on the high-impedance node) crosses the threshold. Each crossing holds STACK_PG low and U10 then gates the clock for 12–28 ms. The result is data gaps and repeated re-initialisation earlier than the battery's real end of life.

**Fix:**
- [FIRMWARE / BENCH WORKAROUND] Piggy-back a 4.7–10 nF 0805 C0G on R100's pads (τ ≈ 44–93 µs).
- [PCB RESPIN REQUIRED] Give it its own footprint at the next revision.

**Confidence:** medium.

---

### T2-03 [P3] R71 (100 kΩ) cannot guarantee ADS_CLK is low against spec-max input leakage while Y1 is disabled

**Location:**
- R71 @ (131.9, 137.5): pad 1 ADS_CLK, pad 2 GND.
- ADS_CLK runs through J18.23 to U1.37 on up to three modules.

**Evidence:**
- [CAD-verified] `ADS_CLK [5]: J18.23(Pin_23_23) R70.2() R71.1() TP2.1(1_1) U1.37(CLK_37)`.
- [CAD-verified] R71 is 100k, RC0805FR-07100KL, BASE.
- [DS-verified] SBAS499C §7.5 p.10: digital input current −10 to +10 µA (0 V < V_IN < DVDD); V_IH ≥ 0.8·DVDD, V_IL ≤ 0.2·DVDD.
- [DS-verified] SiT8008B rev 1.08 Table 2: OE low means "output is high impedance".
- [DS-verified] SBAS499C §11.1: "keep all of these signals low until the power supplies have stabilized … then begin supplying the master clock".
- [calculated] Three CLK inputs at the 10 µA spec limit through 100 kΩ give 3.0 V. That is above V_IH (2.64 V), not below V_IL (0.66 V).
- [calculated] By contrast, the 10 kΩ pull-downs R31–R35 give ≤ 0.3 V and the 2.7 kΩ CS pull-downs give ≤ 0.08 V.

**What breaks:** Typical leakage is nA, so in practice CLK sits low. The worst-case design, however, does not meet the datasheet's "inputs low until supplies stable" sequencing that the interlock exists to enforce. The 9 cm, three-board CLK net is also the most noise-susceptible gated line.

**Fix:**
- [BOM / ASSEMBLY ONLY] Make R71 10 kΩ (RC0805FR-0710KL, already on the BOM). This costs ≈ 0.17 mA average Y1 load [calculated].

**Confidence:** medium (worst-case-spec issue; low practical probability).

---

### T2-04 [P3] Power-off reverse clamps D17 (VREFP→AVDD) and D19 (AVDD→VBAT) allow about 0.35–0.47 V, above the "+0.3 V" abs-max lines they protect

**Location:**
- D17 @ (103.5, 119.6): pad 1 VREFP, pad 3 AVDD_5V.
- D19 @ (120.5, 86.5): pad 1 AVDD_5V, pad 3 VBAT.
- Both fitted on every module.

**Evidence:**
- [CAD-verified] `VREFP [5]: C29.1() C30.1() C42.1() D17.1(A_1) U1.24(VREFP_24)`.
- [CAD-verified] `VBAT [11]: … D19.3(K_3) … U2.1(IN_1) …`; D19.1 is on AVDD_5V.
- [DS-verified] SBAS499C §7.1: VREFP to AVSS max is AVDD + 0.3 V. Footnote 2: limit the current to ≤ 10 mA when an input exceeds AVDD + 0.3 V.
- [DS-verified] TPS7A24 SBVS386E §6.1: V_OUT max is V_IN + 0.3 V. §8.1.4 / Fig 8-1 recommends exactly this Schottky, OUT→IN.
- [DS-verified] onsemi BAT54LT1/D Rev 18 (and Diodes DS11005 Rev 35-2): V_F max 0.24/0.32/0.40/0.50 V at 0.1/1/10/30 mA (25 °C).
- [calculated, assumed effective capacitances] After SW1 opens:
  - AVDD (≈14 µF effective) and VREFP (C29 + C42 22 µF 1210 + C30, ≈35 µF effective at 4.5 V) fall together at ≈ 31.5 mA / 49 µF ≈ 0.64 V/ms.
  - D17 then carries ≈ 22 mA, so VREFP − AVDD ≈ 0.45–0.47 V.
  - D19 carries ≈ 5 mA (each module's share of U3's load), so AVDD − VBAT ≈ 0.36–0.37 V.

**What breaks:** Nothing is likely to break. The BAT54 carries nearly all the current, so the on-chip paths stay well under the 10 mA clause. This is the TI-recommended topology. Each power-off, however, exceeds the literal voltage abs-max by 0.06–0.17 V for a few ms.

**Fix:** [FIRMWARE / BENCH WORKAROUND]
- Have firmware power down the reference (clear PD_REFBUF) before the user switches off.
- Measure VREFP − AVDD and AVDD − VBAT at SW1-off on the bench.
- A lower-V_F Schottky (for example BAT54 → RB751-class) only helps at low current. No change is recommended before ordering.

**Confidence:** medium-low (depends on assumed DC-bias capacitances).

---

### T2-05 [P3] Interlock is not diagnosable from the host, and loss of DVDD at an expansion module is not monitored

**Location:** STACK_PG (J18.8), PG_LOCAL, Y1_OE; TP8 @ (142.0, 135.5) and TP9 @ (142.0, 138.8) only. J11 pins 1–14 are all assigned (pin 2 is the key).

**Evidence:**
- [CAD-verified] The J11 nets (`HOST_*`, IF_EN, HOST_3V3, GND) carry no STACK_PG or Y1_OE.
- [DS-verified] SBAS499C §9.4.2 / §9.5: commands need CLK. With any module's AVDD outside the U9 window, or with the battery below the U12 trip, the host sees **all** modules go silent.
  - It cannot read GPIO2 on any module, because CLK is stopped.
  - It therefore cannot tell which module or which supply failed.
- [CAD-verified] DVDD reaches expansions only through J18.5/J18.6: `DVDD_3V3 [38]: … J18.5 J18.6 …`. U10 (the only DVDD monitor) is on the base: `U10.5(SENSE_5)` is on base DVDD.
- [DS-verified] TPS3702 SBVS251A §5.5: it operates normally for VDD ≥ 2 V.
- [calculated] If both DVDD contacts of one expansion open:
  - Its DVDD is back-powered through the ESD diodes of its CS/RESET/PWDN/START/CLK/GPIO1 inputs, driven to 3.3 V through 100 Ω / 1 kΩ, to roughly 2.5–2.9 V [assumed V_ESD ≈ 0.4–0.8 V].
  - The expansion's U9 (VDD = that DVDD) can still report AVDD good, so the interlock passes.
  - The injection current is the expansion's DVDD load, ≈ 1–1.5 mA shared across ≥ 4 pins. That is within the 10 mA clause but outside "digital input ≤ DVDD + 0.3 V".

**What breaks:**
- Bring-up of a 12/18-channel stack that will not start gives zero information beyond "no clock". The technician must probe TP8/TP9 on each module.
- A rare double-contact fault silently back-powers one ADS1299.

**Fix:** [FIRMWARE / BENCH WORKAROUND] Have firmware report "no CLK — check TP9 (SPG) and each module's TP8 (PG)". Add a TP8/TP9 step to the bring-up script. Next respin [PCB RESPIN REQUIRED]: expose STACK_PG to the host, for example by sharing it on a free pin of a future J11, and monitor DVDD per module.

**Confidence:** high (diagnosability); low (likelihood of the double-contact fault).

---

### T2-06 [P3] J18 power-pin adjacency: a solder bridge during ESQ hand-soldering (V-08) either shorts VBAT through a thin inner-layer trace or silently defeats the interlock

**Location:**
- J18 @ (102.5, 143.5): pads 1/2 VBAT (102.50, 143.50 / 146.04) beside pads 3/4 GND (105.04).
- Pad 6 DVDD (107.58, 146.04) beside pad 8 STACK_PG (110.12, 146.04).
- The VBAT trunk to J18 runs on **In2.Cu at 0.25 mm** from the via at (121.806, 87.506) to the via at (113.463, 133.650), about 50 mm.

**Evidence:**
- [CAD-verified] tracks.py: `VBAT PCB_TRACK In2.Cu 0.25 (121.806,87.5057)->(109.518,99.7931)->(109.518,129.705)->(112.218,132.405) …`.
- [Gerber-verified] `neuronic_a07-In2_Cu.gbr`: `%TO.N,VBAT*%` objects drawn with aperture D17 = C 0.250000, for example `X109518000Y-129705000D01*`.
- Shop-notes specify 0.5 oz inner copper.
- [DS-verified] Bourns MF-MSMF Rev BE, MF-MSMF020/33X:
  - Max time-to-trip 0.02 s at 8.0 A, so worst-case let-through I²t ≈ 1.28 A²s.
  - Typical curve C (p.8) gives ≈ 0.012 s at 5 A and ≈ 0.004 s at 10 A, so I²t ≈ 0.3–0.4 A²s.
- [calculated, Onderdonk adiabatic] 0.25 mm × 17.5 µm = 8.6 cmil, so I²t_fuse ≈ 8.6² × 0.0214 ≈ 1.6 A²s. That gives 4–5× margin against typical let-through but only ≈ 1.2× against the PTC's max-spec I²t.
- [calculated] Short-circuit current is ≈ 6 A (fresh alkaline pack) to ≈ 10 A (NiMH, which the design allows: "6 x AA (7.2-10.2 V)").
- [DS-verified] TPS3808 SBVS050N §6.1: RESET pin ±5 mA abs max. TPS3702 SBVS251A §5.1: UV/OV ±40 mA.
- [calculated] A J18.6–J18.8 bridge ties STACK_PG to DVDD, which U3 can drive at its 250–620 mA current limit.
  - The interlock can never go low.
  - When U12 asserts, its open-drain output sinks ≈ 3.3 V / 400 Ω ≈ 8 mA, above its 5 mA abs max.

**What breaks:**
- A VBAT–GND bridge is caught by F1. With a worst-case PTC, though, the inner trace (which cannot be repaired) may overheat or delaminate.
- A DVDD–STACK_PG bridge leaves the instrument recording with the AVDD/VBAT protection silently disabled.

**Fix:** [FIRMWARE / BENCH WORKAROUND] Add unpowered ohmmeter checks per module and per stack, before first power (extending architecture §3.5 step 4):
- VBAT–GND: > 10 kΩ.
- DVDD–GND: no short.
- DVDD–STACK_PG: ≈ 9–10 kΩ on the base and open on an expansion.
- AVDD–GND: ≈ 250 Ω (the bleeds).

At the next respin [PCB RESPIN REQUIRED], widen the In2 VBAT trunk to ≥ 0.6 mm or move it to an outer layer.

**Confidence:** medium (bridge consequences); low (actual fusing; Onderdonk is conservative for a buried trace).

---

### T2-07 [P3] TPS7A24 "line-transient shutdown": a fast, large VBAT step can switch U2/U3 off for hundreds of µs

**Location:** U2 @ (110.0, 79.0) on every module and U3 @ (128.0, 79.0) on the base. VBAT input caps: C20 4.7 µF on every module and C22 4.7 µF on the base.

**Evidence:**
- [DS-verified] SBVS386E §8.1.8: "a very large or fast input voltage change can cause a brief shutdown lasting up to a few hundred microseconds".
- Fig 8-3 limit: ≈ 0.65 V/µs for a 4 V step, ≈ 0.3 V/µs for 5 V, ≈ 0.12–0.15 V/µs for ≥ 8 V.
- [calculated] Re-closure after an interruption of ≥ 0.5 ms (intermittent AA-holder spring on a head-worn pack, or switch bounce) gives a VBAT step of ≈ 4–5 V. The rise time is set by R_source × C_VBAT ≈ 1.3 Ω × ~10 µF ≈ 13 µs, so the slew is ≈ 0.3–0.4 V/µs, at or above the curve.

**What breaks:**
- U2/U3 can drop out momentarily.
- U9 (19 µs nominal) and U10 catch it, and the clock stops for 12–28 ms.
- The host sees a DRDY timeout and re-initialises, as already specified in interface-a07.json.
- No damage. This is a data-loss mechanism for loose battery contacts.

**Fix:** [FIRMWARE / BENCH WORKAROUND] Use a battery holder with positive retention and keep SW1 debounced. Optional: add VBAT bulk (≥ 22 µF electrolytic) on the carrier.

**Confidence:** medium.

---

### T2-08 [P3] Documentation and premise drift found while verifying the checklist (no functional defect)

- **SW1 is not a switch.**
  - [CAD-verified] `SW1 | POWER | PinHeader_1x02_P2.54mm_Vertical | 61300211121`. The purchasing CSV has the line `61300211121,Wurth Elektronik,POWER,…,SW1`.
  - The actual off-board switch, or jumper shunt, and its wiring are not in any BOM. Add it to the cart list.
- **U12 is powered from DVDD_3V3, not VBAT.**
  - [CAD-verified] `U12.6(VDD_6)` is on DVDD_3V3. This is correct, but it is unstated in the checklist.
  - U12 MR and CT, and U10 CT, are open (internal 90 kΩ MR pull-up, t_d 12–28 ms). There is no RC stretcher in CAD.
- **Battery range.** design-a07.json says "6 x AA (7.2-10.2 V)". Fresh lithium AA (≈ 1.8 V/cell open-circuit) gives ≈ 10.8 V, which everything tolerates:
  - TPS7A24 operating limit 18 V.
  - TPS3808 SENSE 0.79 V vs 7 V abs max.
  - MF-MSMF020/33X V_max 33 V.
  - SS14 V_RRM 40 V.
  - 25 V MLCCs.
- **U3 alternate in the purchasing CSV** (NCV8730ASN330T1G / NCP730ASN330T1G):
  - [DS-verified] NCV8730/D Rev 8: the TSOP-5 pinout IN/GND/EN/NC/OUT matches.
  - C_OUT range 1–100 µF effective with ESR 1–200 mΩ is OK for ≈ 16 µF.
  - Accuracy is −1/+2% over temperature, so DVDD max ≈ 3.37 V (ADS max 3.6 V, OK).
  - Its 100–500 µs soft-start (3.3 V) lets AVDD lead DVDD at power-up, so AVDD − DVDD briefly exceeds the 3.6 V *recommended* (not abs-max) limit of SBAS499C §7.3. This is acceptable, but record it if the alternate is used.
- **J17 marker back-feed when the stack is off.**
  - [calculated] A 5 V marker source drives (5 − 0.6)/47 kΩ ≈ 94 µA through R75 → D16 (BAV199 K2 = DVDD) → R51 1 kΩ, giving DVDD ≈ 94 mV.
  - [DS-verified] TXU0304 SCES935A §9.3.5 guarantees isolation only for V_CC < 100 mV.
  - Keep marker sources ≤ 3.3 V (57 mV), or connect them only with the stack on. J17 is already labelled bench-only.

Impact: [BOM / ASSEMBLY ONLY] for the switch line item. Documentation only otherwise. **Confidence:** high.

---

## 3. Power budget (calculated; inputs cited)

| Load | 1 module | 2 modules | 3 modules | Source |
|---|---|---|---|---|
| AVDD per module (U2) | 27.5 mA (base) | +26.5 mA | +26.5 mA | ADS1299-6 I_AVDD 5.57 mA typ × 33/30 (P_max/P_typ, SBAS499C p.11) = 6.13 mA [assumed scaling]; R50+R52 2 × 5.075 V/499 Ω = 20.3 mA [CAD+calc]; OPA376 ≤ 1.0 mA, base only (SBOS406G); U9 SENSE 1.5 µA (SBVS251A) |
| DVDD total (U3, base) | 13.9 mA | 14.9 mA | 16.3 mA | Y1 4.5 mA max (SiT8008B Idd) + CLK load 0.3 mA; R51 3.34 mA; CS pull-downs R30/R130/R89 3 × 1.18 mA (CS idle high); RESET/PWDN/START 3 × 0.33 mA; straps 0.3 mA each (1/2/4 fitted); ADS I_DVDD 0.73 mA/module; MARK/R37, U8, U9, U10, U12, TXU0304 < 0.2 mA |
| **Battery current** | **41.5 mA** | **69.1 mA** | **97.0 mA** | sum + LDO I_GND + R99/R100 70 µA |

- **F1 MF-MSMF020/33X** [DS-verified, Bourns Rev BE p.9 derating]:
  - I_hold is 0.20/0.17/0.15/0.14/0.12 A at 23/40/50/60/70 °C.
  - With three modules the load is 48/57/65/69/81% of I_hold. **Checked clean.**
  - Drop: 0.034 V at R_min 0.35 Ω, 0.48 V at R1max 5.0 Ω (the first hour after hot-air soldering or a trip).
- **The bleeds use 61 mA of the 97 mA.** This is design intent (power-off injection bound) and gives ≈ 15–18 h on alkaline AA [assumed capacity].
- **Thermal** [calculated, R_θJA 167.8 °C/W, SBVS386E §6.4] at VBAT = 10.5 V (fresh lithium minus D10):
  - U3: (10.5 − 3.3) × 16.3 mA = 117 mW, ΔTj ≈ 20 °C.
  - U2 (base): (10.5 − 5.0) × 27.5 mA = 151 mW, ΔTj ≈ 25 °C.
  - At 50 °C ambient: Tj ≤ 75 °C vs 125 °C. **Clean.**
- **Dropout at the U12 trip:**
  - [DS-verified] TPS7A2450 V_DO ≤ 160 mV at 100 mA, so ≈ 44 mV at 27.5 mA [assumed linear R_on].
  - It needs VIN ≥ 5.075 + 0.044 = 5.12 V.
  - The U12 trip low corner is 5.44 V at the base sense point. The expansion VBAT is lower by about 15 mV (≈ 0.2 Ω In2 trunk × 53 mA plus ESQ contacts).
  - Margin ≈ 0.30 V. **Clean.** U3 has > 2 V of headroom.

---

## 4. Checklist coverage

| # | Item | Result |
|---|---|---|
| 1a | Trace J12 → F1 → D10 → SW1 → VBAT (J18.1–2) → U2 + R50/R52; U3 + R51 → DVDD (J18.5–6) | **Checked clean; one drift item (T2-08).** [CAD-verified] `VBAT_RAW [2]: F1.1 J12.1`; `VBAT_FUSED [2]: D10.2(A) F1.2`; `VBAT_DIODE [2]: D10.1(K) SW1.1`; VBAT on SW1.2, J18.1/2, U2.1/U2.3, U3.1/U3.3, C20, C22, R99, D19.3. MPNs: MF-MSMF020/33X-2, SS14-E3/61T, 61300211121 (header, not a switch), TPS7A2450DBVR, TPS7A2433DBVR, 499 Ω RC0805FR-07499RL, 1 kΩ R51. Extra parts not in the checklist: D19 (AVDD → VBAT reverse diode, every module), D17 (VREFP clamp), C22 (base VBAT cap). D_SMA pad 1 = cathode with silk bar at x = −3.51 (pad-1 side); SS14 band = cathode (Vishay 88746). J12 silk "1+ 2-". |
| 1b | Steady-state and inrush current for 1/2/3 modules | **Checked clean (§3).** Inrush [calculated]: plug-in charges C20/C22 at ≈ 9.6 V/1.3 Ω ≈ 7 A for τ ≈ 13 µs (I²t ≈ 3e-4 A²s). LDO start-up is limited by each LDO's I_CL of 250–620 mA (SBVS386E §6.5): 2/3/4 LDOs give 0.5–2.5 A for ≈ 0.1–0.3 ms (I²t ≈ 2e-3 A²s), far below F1's ≈ 0.3 A²s typical trip. VCAP1 (3 × 100 µF) charges through the ADS1299's internal RC (SBAS499C §11.1, Fig 25), not through the supply. VREFP caps charge only when firmware enables the buffer. With F1 at R1max 5 Ω, VBAT sags and start-up stretches to ≲ 1 ms; U12/U10 hold reset ≥ 12 ms, so nothing latches. |
| 1c | F1 hold derating at 40–50 °C; R_min and R1max drop | **Checked clean (§3):** 57–65% of I_hold; 0.48 V at R1max. |
| 1d | U2/U3 dropout at min VBAT above the U12 trip, including drops | **Checked clean (§3):** 0.30 V margin. |
| 1e | U3/U2 dissipation and Tj at max VBAT | **Checked clean (§3):** ΔTj 20 / 25 °C. |
| 1f | TPS7A24 C_IN/C_OUT and ESR | **Checked clean.** [DS-verified] SBVS386E §6.3: C_OUT 1/2.2/100 µF nominal (derated 50%); §8.1.3: effective C_OUT ≤ 50 µF; C_IN ≥ 1 µF. [calculated, nominal] U3 sees 7.5 µF base + 2 × 6.9 µF expansions = 21.3 µF (≈ 16 µF effective). U2 sees 20.9 µF (≈ 14 µF effective). Each LDO has a 4.7 µF input cap, C20 or C22, 4 mm away (U2 (110,79) – C20 (106,78); U3 (128,79) – C22 (124,78)). Output caps C21 and C23 are 4 mm away. Ceramic ESR is OK (no minimum-ESR requirement). |
| 2a | Trace every interlock net and part | **Checked clean.** [CAD-verified] U9 TPS3702CX50DDCR: pad 1 UV and pad 6 OV = PG_LOCAL; pad 3 SENSE = AVDD; pad 4 SET and pad 5 VDD = DVDD; pad 2 GND. This matches SBVS251A Table 4-1. D18 BAT54: pad 1 A = STACK_PG, pad 3 K = PG_LOCAL. R87 10 k pull-up and R85 1 k → GPIO2 on every module. U12 TPS3808G01DBVR: pad 1 RESET = STACK_PG; pad 5 SENSE = VBAT_SENSE (R99 127 k 0.1% / R100 10 k 0.1%); pad 6 VDD = DVDD; MR and CT open. R92 10 k pull-up (base). U10 TPS3808G33DBVR: pad 3 MR = STACK_PG; pad 5 SENSE and pad 6 VDD = DVDD; pad 1 RESET = Y1_OE (R101 10 k); CT open. These match SBVS050N Fig 5-1. Y1 SIT8008BI-33-33E (OE mode) pad 1 = OE. **No RC stretcher or CT capacitor exists in CAD.** SET high selects ±4%: UV 4.757–4.843 V, OV 5.153–5.247 V (SBVS251A Table 10-1/10-2, ±0.9%). |
| 2b | Diode-OR logic level vs MR V_IL, −20…+70 °C, min DVDD | **Checked clean.** [DS-verified] MR V_IL ≤ 0.3·VDD (SBVS050N §6.5). TPS3702 V_OL ≤ 250 mV at 3 mA, VDD = 2 V. BAT54 V_F ≤ 0.32 V at 1 mA, 25 °C (onsemi Rev 18 / Diodes Rev 35-2); onsemi Fig 2 shows ≈ 0.38 V typical at 0.33 mA, −40 °C. [calculated] I_D18 = (3.3 − 0.45)/(10 k ∥ 70 k) = 0.33 mA. V_STACK_PG ≤ 0.055 + 0.41 = **0.47 V at −40 °C** (≤ 0.38 V at 25 °C) vs V_IL max 0.3 × 3.03 = **0.91 V**, even at U10's own trip voltage. Margin ≥ 0.44 V. The high level is ≈ DVDD (leakage ≤ 0.3 µA U12 + D18 at V_R ≈ 0). |
| 2c | Deadlock and sneak paths: U9 SENSE > VDD | **Checked clean.** [DS-verified] SBVS251A §5.1: V_SENSE −0.3 to 7 V, independent of VDD. Recommended 0–6.5 V. With VDD < UVLO (1.3–1.7 V), "UV is driven low" (§5.5 note 3), which fails safe. |
| 2c | U12 SENSE abs max at max VBAT | **Checked clean.** 10.8 V × 10/137 = 0.79 V vs 7 V abs max (SBVS050N §6.1), independent of VDD. |
| 2c | R92 vs U10 internal MR pull-up | **Checked clean.** R_MR 70–90 kΩ to VDD (SBVS050N Table 5-1/§6.5). Both pull to the same DVDD, so they act as a parallel pull-up of 8.75–9.0 kΩ, not a divider. I_D18 0.33 mA. U9 sinks ≈ 0.66 mA (within its 0.3–10 mA recommended range). U12 sinks 0.37 mA (≤ 5 mA). |
| 2c | Base only / one expansion absent / unpowered | **Checked clean, with diagnosability gap (T2-05).** Absent: no D18, no effect. Base only: STACK_PG = base PG AND VBAT OK. An expansion with no AVDD holds STACK_PG low (fail-safe). DVDD-contact loss is not detected (T2-05). |
| 2c | AVDD before or after DVDD | **Checked clean.** Both LDOs have UVLO ≈ 2.15 V and current-limit-bound ramps of ≈ 0.2–0.3 ms. U12/U10 hold the clock off for ≥ 12 ms + ≥ 12 ms after DVDD and VBAT are valid. U9 output is undefined only below VDD 2 V / t_SD 300 µs, while U12 already holds STACK_PG low. Steady AVDD − DVDD = 1.7 V, within −2.1…3.6 V (SBAS499C §7.3). |
| 2c | Release margins (possible boot deadlock) | **Checked clean but tight.** [calculated] AVDD worst-case min 5.0 × (1 − 1.25% − 0.25% − 0.5%) = 4.900 V vs U9 UV release max 4.843 + 0.8% × 5 V = 4.883 V, a **+17 mV** worst case (≈ +100 mV typical). DVDD min 3.234 V vs U10 release max 3.07 × 1.015 × 1.025 = 3.194 V, a **+40 mV** worst case. Both are positive. Bench P-05 should log the actual corner. |
| 2d | U9 PG_LOCAL into U1.GPIO2 abs max | **Checked clean.** PG_LOCAL can only be ≤ DVDD (R87 to DVDD, open-drain U9). That is within SBAS499C §7.1 "digital input ≤ DVDD + 0.3 V". The high level is ≥ 3.12 V vs V_IH 2.59 V. GPIO2-as-output hazard: **T2-01**. |
| 3a | Paths powering U1/U9/U10/U11/U12/U4/U5/U7 before rails | **Checked clean, with T2-03 and T2-05 notes.** Every ADS digital input is driven from DVDD-referenced sources: TXU0304 B-port (VCCB = DVDD), Y1 (DVDD), U8 (DVDD), straps and PG pull-ups to DVDD. So nothing exceeds DVDD + 0.3 V. REF_BUF into an unpowered expansion's IN-N is limited by R97 10 kΩ to ≤ 0.25 mA. U11 is base AVDD only. |
| 3b | GPIO3/4 straps (R83/R84 1 kΩ) | **Checked; acceptable.** [CAD-verified] R83 pad 1 = DVDD, pad 2 = GPIO3_SLOT, R39 10 k to GND; R84 and R40 likewise. Slot BOMs: slot 1 R83, slot 2 R84, slot 3 both. The strap tracks DVDD, so it is always ≤ DVDD. It deviates from SBAS499C §11.1 "inputs low" and the pin-table advice of "≥ 10 kΩ" tie-offs, a deviation the design notes accept. 3.3 mA flows if firmware makes them outputs (T2-01). |
| 3b | MARK (GPIO1), SPI lines | **Checked clean.** MARK comes from U8 (VCC = DVDD) via R95/R76. SPI, CS, START, RESET and PWDN come from TXU0304 B-ports (VCCB = DVDD) or are pulled down (R30/R130/R89 2.7 k, R31–R35 10 k). |
| 3b | TXU0304 Ioff/OE, host on and EEG off (and vice versa) | **Checked clean.** [DS-verified] SCES935A §9.3.4–9.3.5: I_off ≤ ±2.5 µA; outputs high-Z when either V_CC < 100 mV or floating; "any order" sequencing; OE floating or pulled down gives high-Z. [CAD-verified] HOST_3V3 feeds only U4/U5/U7 VCCA, C43/C44/C47 and R56/R57/R90. IF_EN has R49 10 k to GND. With the EEG off, DVDD is held < 100 mV by R51 1 kΩ (J17 caveat in T2-08). The host is never back-powered: A4Y outputs go high-Z and the pull-ups only go to host 3V3. |
| 3c | Battery reverse polarity | **Checked clean.** Only F1 and D10 see a reversed pack. SS14 V_RRM 40 V, I_R ≤ 0.2 mA at 25 °C (88746). |
| 3c | Battery hot-plug | **Checked clean** [calculated, L ≈ 1 µH assumed]. Z0 = √(1 µH/12 µF) ≈ 0.29 Ω. R_series = pack 0.15–0.9 Ω + F1 ≥ 0.35 Ω + D10 gives ζ ≈ 0.9–2.4, so overshoot is negligible. MLCCs are 25 V; TPS7A24 V_IN abs max 20 V. D10 blocks reverse ringing. Fast re-closure: T2-07. |
| 3c | Host hot-plug | **Checked clean.** 0.3 µF on HOST_3V3. IF_EN defaults low (R49). Host CS lines default high (R56/R57 100 k, R90 10 k on the A side). |
| 3c | SW1 off-state leakage | **Checked clean.** [CAD-verified] VBAT_RAW, VBAT_FUSED and VBAT_DIODE each have exactly 2 nodes, so with SW1 open nothing loads the pack (D10 is forward-oriented toward the open contact). R99/R100 sit downstream of SW1. |
| 3c | USB host connected, battery off | **Checked clean** (see 3b). |
| — | Copper and footprints | **Checked clean.** [CAD-verified] 490/490 pad nets match the schematic; DRC 0/0/0 with parity. SOT-23-5 pad order 1-2-3 left, 4 bottom-right, 5 top-right (TPS7A24 DBV pin 4 NC tied to GND, EN = IN as §5 requires). SOT-23-6 pin 1 marked by a silk triangle at (−1.45, −1.51). SOT-23 BAT54 pad 1 A, pad 3 K (onsemi/Diodes pinout; Nexperia [unverified, 403]). Decoupling: C92 3.4 mm from U9; C93 ≈ 4 mm from U10/U12; C70 4 mm from Y1. The stack can only be assembled one way: H1 offset 2.0 mm (Shop-notes) plus M3 standoffs. Silk reads "STACK ONLY WITH POWER OFF". |

**Could not verify:**
- The Nexperia-specific BAT54,215 and BAV199,215 sheets (HTTP 403). The onsemi and Diodes BAT54 equivalents were used.
- SiT8008 numbers come from the lead's rev 1.08 extract, not my own fetch.
- The ADS1299 I_AVDD/I_DVDD maxima are not specified. I scaled them from P_max/P_typ [assumed].
- ESQ contact resistance: Samtec not fetched; assumed ≤ 20 mΩ, which is negligible at these currents.
- The actual carrier, host-power branch and pack impedance are pending outside this PCB.

---

## 5. Bench-only items (cannot be closed on paper)

1. Measure start-up order and timing:
   - VBAT, AVDD (each module), DVDD, STACK_PG (TP9), PG_LOCAL (TP8 per module), Y1_OE and ADS_CLK.
   - Confirm t_d(U12) + t_d(U10) ≥ 24 ms before the first CLK edge, and no CLK edge while Y1_OE is low (checks T2-03's R71 in practice).
2. Low-corner release margins:
   - Log AVDD at every U9 SENSE vs that U9's release level, and base DVDD vs U10's release level, at −20 °C and +50 °C. The worst-case paper margins are +17 mV and +40 mV.
3. Diode-OR low level:
   - Force one expansion's AVDD low (or short its TP8 to GND through 100 Ω) and confirm V(TP9) ≤ 0.5 V at the coldest test temperature and that Y1_OE drops.
4. GPIO2 lockout (T2-01):
   - On one module, write GPIO = 0x00 deliberately and confirm the predicted global CLK stop.
   - Confirm that only SW1 recovers it.
   - If R85 is changed to 47 kΩ, confirm immunity.
5. Power-off transients:
   - Measure VREFP − AVDD (D17) and AVDD − VBAT (D19) with the internal reference on at SW1-off (T2-04).
6. VBAT under Wi-Fi bursts:
   - Count U12 nuisance trips near end-of-pack with and without a 4.7–10 nF across R100 (T2-02).
7. PTC:
   - Measure F1 resistance after hot-air soldering and 1 h later, and the stack current with 1/2/3 modules (expected ≈ 42/69/97 mA).
8. Pre-power ohmmeter checks (T2-06):
   - VBAT–GND, DVDD–GND, DVDD–STACK_PG and AVDD–GND (≈ 250 Ω) on every module after ESQ hand-soldering.
9. Loose-contact behaviour (T2-07):
   - Interrupt VBAT for 0.1–2 ms with a relay and confirm clean recovery (DRDY timeout, then re-init).
10. Expansion DVDD-open fault (T2-05):
    - With J18.5/6 lifted on one expansion, measure its back-powered DVDD and check whether STACK_PG still releases.
