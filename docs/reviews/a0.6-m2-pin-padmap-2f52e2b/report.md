# A0.6 milestone 2 second-agent check: ADC pin map and footprint pad maps

- Reviewer: independent delegate, Sonnet 5.5, read-only, no worktree writes
- Target: `hardware-a0.6/validation/neuronic_a06.net.xml`, `hardware-a0.6/footprints/`, `docs/A0_6_ARCHITECTURE.md` at commit `2f52e2bb4d25ebbd1598a5a362fd181d38ecc94f`, branch `a0.6/dual-ads1299-6`
- Date: 2026-12-06 (UTC)
- Preserved verbatim below. Dispositions:
  - Prose contradictions in B5, B6 and D2 (CS pull direction, DOUT resistor value): already corrected in `1b41f1a` before this report arrived.
  - J17 JST B3B hole 1.00 mm at the upper limit of 0.9 +0.1/-0: fixed in milestone 3, drill 0.95 mm and citation corrected to eXH p.1 (`make_footprints.py`).
  - D15 (BAT54, added after `2f52e2b`) was outside this check; its pinout and pad map go to the final review (milestone 6).
  - Würth 61301421121 hole, KEMET T491 land and 36619-50 jack drawing remain unverified and stay on the "Before I order" list.

---

## Verdict

I found no pin-map discrepancy. U1 and U6 match my independent map on all 64 pins each, and the A4 table agrees too. The one real problem is in the prose: B5, B6 and D2 of the architecture doc contradict the netlist, A4 and the generator on the CS pull direction and the DOUT series resistor value.

I checked commit `2f52e2bb4d25ebbd1598a5a362fd181d38ecc94f` (branch `a0.6/dual-ads1299-6`). The only entry in `git status` was an untracked review file, so the checked netlist matches the commit. I wrote nothing to any worktree. My scratch files are in `C:/Users/MSI/AppData/Local/Temp/claude/b007adcafda81f22/994eda35-6555-459a-9398-eb28ae166fb1/scratchpad/`.

## Task 1: ADC pin map

**Method.** I built the map from the SBAS499C pinout on p.5 and Pin Functions on p.6, both rendered as images. I checked intent against A2, B1–B3, B6, C2, C3, D4 and E, not A4. I then compared it with `neuronic_a06.net.xml` by script. I read `check_a06_netlist.py` and `generate_a06.py` only afterwards.

1. **Per-pin discrepancies: none.** I compared 128 pins (64 × 2).
   - The symbol pin names also match the datasheet names on all 128.
   - Supplies and grounds:
     - AVDD pins 19, 21, 22, 56, 59 and AVDD1 pin 54 are on `AVDD_5V`.
     - AVSS pins 20, 23, 32, 57, 58 and AVSS1 pin 53 are on `GND`.
     - DGND pins 33, 49, 51 are on `GND`, and DVDD pins 48, 50 are on `DVDD_3V3`.
   - Inputs:
     - IN7/IN8 (pins 1–4) are on `AVDD_5V` on both chips (p.6 footnote 2).
     - All 12 INxN pins (5, 7, 9, 11, 13, 15) are on `REF_FILTERED`.
   - NC handling:
     - Pins 27, 29 (NC) and 64 (RESERVED) are open (p.6).
     - RESV1 (pin 31) is tied to GND (p.6, "connect directly to DGND").
     - SRB1/SRB2 are open, as in the A0.5 design.
   - Bias, clock and GPIO:
     - DAISY_IN (pin 41) is on GND.
     - BIASIN (pin 62) is on GND on both chips.
     - U1 BIASOUT (pin 63) drives the bias network.
     - U6 BIASOUT (pin 63) and BIASREF (pin 60) are open.
     - BIASINV is joined through R58 (0 Ω).
     - CLKSEL is pulled to GND through 10 kΩ (R36 on U1, R136 on U6). R72 is a 10 kΩ pull-up to `DVDD_3V3` on U1's CLKSEL, marked DNP.
     - GPIO2–4 are pulled to GND through 10 kΩ on both chips (p.6: "10 kΩ to DGND if unused").
     - GPIO1 is pulled to GND through 100 kΩ and driven through 1 kΩ from the marker buffer.
   - Per-chip nets: VREFP and VCAP1–4 are separate nets per chip. The decoupling parts sit on those nets (C24–C30 and C124–C130). VREFP carries 2 × 22 µF plus 100 nF, VCAP1 carries 100 µF, and VCAP3 carries 1 µF plus 100 nF.

2. **Channel numbering.** U1 IN1P to IN6P (pins 16, 14, 12, 10, 8, 6) are EEG1 to EEG6. U6 IN1P to IN6P are EEG7 to EEG12. Every EEGk net has exactly 4 nodes:
   - its ADC pin;
   - one 100 kΩ series resistor on the ADC side (the second 100 kΩ of the two-resistor chain from the contact);
   - one 470 pF C0G;
   - BAV199 pin 3.

   REF_FILTERED has R18, C9 (240 pF), D9 pin 3 and the 12 INxN pins. The BAV199 clamp is wired correctly: A1 (pin 1) is on GND and K2 (pin 2) is on `AVDD_5V`.

3. **Disagreement with the A4 table: none.** I parsed all 64 rows and compared both columns and the names against my map, and found 0 differences.

4. **Other netlist findings:**
   - **CS pull direction, doc against netlist.** B6, the B5 J11 table and the D2 current budget say R30 and R130 pull CS up to `DVDD_3V3`. The netlist has R30 and R130 as 10 kΩ to **GND**, and A4 says "default low". `generate_a06.py` line 343 also pulls them to GND. So both CS lines default low.
     - Both devices are then selected whenever the host buffers are off or unplugged.
     - Enabling IF_EN is safe only because R56 and R57 (100 kΩ to `HOST_3V3`) hold the A side high.
     - The doc's TI power-up argument for pull-ups no longer applies to what was built. The doc needs to match the netlist, or the design needs changing.
   - **DOUT series resistor, doc against netlist.** B6 says 330 Ω and a 5 mA bound. R54 and R55 are 1 kΩ in the netlist, and A4 and the generator also say 1 kΩ. The real bound with both CS low is 3.3 V / 2 kΩ ≈ 1.65 mA. This is safe against the ±10 mA pin rating. The B4 MISO timing estimate used 330 Ω, so rerun it with 1 kΩ × about 12 pF, which is about 26 ns to 90 %. That is still well inside the 125 ns half period at 4 MHz.
   - **Checked and fine.**
     - TXU0304 U4, U5 and U7 pin map against the TI PW pinout (SCES935A p.4): A1–A3 are on pins 2–4, A4Y on pin 5, B4 on pin 10, B3Y–B1Y on pins 11–13, OE on pin 8. U7's unused A2 and A3 are grounded.
     - TPS7A24 fixed DBV (p.3): IN on pin 1, GND on 2, EN on 3 (tied to IN), NC on 4 (tied to GND, which TI allows), OUT on 5.
     - SN74LVC1G17 DBV (p.3): NC on 1, A on 2, GND on 3, Y on 4, VCC on 5.
     - SiT8008 (p.2): OE on 1, GND on 2, OUT on 3, VDD on 4. VDD absolute maximum is 4 V and the part runs from 3.3 V.
     - D10 SS14: K (pin 1) is on `VBAT_DIODE`, toward SW1 and the load, and A (pin 2) is on `VBAT_FUSED`. That is correct for reverse-battery protection.
     - C24 and C124 (100 µF, VCAP1) have the + pin on the VCAP1 net.
     - Every pin appears in exactly one net.
     - The ERC report shows 0 errors and 0 warnings.

## Task 2: footprint pad maps

KiCad's y axis points down, so negative y is the top of the footprint.

| Footprint | Result | Evidence |
| --- | --- | --- |
| TQFP-64 10×10 P0.5 | **Pass** | Pin 1 is at (−5.6625, −3.75), top-left. Pins 1–16 run down the left, 17–32 along the bottom left to right, 33–48 up the right, 49–64 along the top right to left. This matches the top view on p.5, and the TI package drawing (p.81) is the same counter-clockwise order. Pitch is 0.50, the mid-pin offsets are ±0.25, and pin 16 is at 3.75, which is half of 7.50 TYP (p.81). The pad is 0.30 wide. Its outer edge is 6.40 from centre, equal to TI's 11.2/2 + 0.8 (p.82). It is 1.475 long against TI's 1.60, so 0.125 shorter at the heel. The heel is still well inside the 0.45–0.75 foot. The doc's A1 claim is correct. |
| TSSOP-14 4.4×5 P0.65 | **Pass**, minor deviation | Pin 1 is top-left, 1–7 run down the left and 8–14 up the right, matching the TXU0304 PW top view (p.4) and PW0014A (p.43). Pitch is 0.65. The pads are 1.475 × 0.40 at ±2.8625, against TI's 1.5 × 0.45 at ±2.9. That is a 0.05 mm narrower pad with outer edges 0.05 mm inside TI's. |
| SOT-23-5 | **Pass**, nonstandard land | Pin 1 top-left, 2 mid-left, 3 bottom-left, 4 bottom-right, 5 top-right. This matches TPS7A24 p.3 and SN74LVC1G17 p.3, and the same footprint serves U2, U3 and U8. Pitch is 0.95 and the pad is 0.60 wide, as in TI DBV0005A (p.28 and p.24). The pad is 1.325 long at ±1.1375, against TI's 1.1 at ±1.3, so it extends about 0.28 mm further under the body. The footprint is byte-identical to A0.5. |
| SOT-23 (BAV199) | **Pass** | Pad 1 is top-left, 2 bottom-left, 3 on the right. The pin roles (1 = anode, 2 = cathode, 3 = common cathode/anode) come from the onsemi BAV199L datasheet p.1 (SOT-23 Case 318, style 11) and the Diodes BAV199 p.1 schematic. The Nexperia URL you gave returns 403. The netlist assignment (1 = GND, 2 = `AVDD_5V`, 3 = EEG) clamps to GND−Vf and AVDD+Vf correctly. |
| Oscillator SiT8008 5032 | **Pass** | Pads are 1.5 × 2.0 at (±1.27, ±1.3). Pad 1 is bottom-left at (−1.27, +1.3), then 2 bottom-right, 3 top-right, 4 top-left, counter-clockwise. SiTime p.2 and p.8 show pin 1 at bottom-left in top view, with the same order. The x pitch of 2.54 and the width of 1.5 match p.8. The datasheet pad is 1.6 tall at a 2.2 y pitch, so its inner edge is at ±0.3. The footprint inner edge is also at ±0.3. The outer edge is 2.3 against 1.9, which is the stated 0.4 mm hand-solder extension. |
| PinHeader 2×07 key shroud | **Pass** on numbering and pitch, hole unverified | Pad 1 is square at (0,0). Odd pads are in column x = 0 and even pads in x = 2.54, at 2.54 pitch down to pad 14 at y = 15.24. This is the same scheme as the A0.5 2×06, and the pad 2 key is kept. The 1.10 mm drill with 1.7 mm pads is the A0.5 value. I could not fetch the Würth 61301421121 drawing (both we-online URLs blocked), so the 1.10 mm hole remains unverified, as the architecture doc already says. |
| JST XH B3B (J17) | **Pass**, with a caveat | Pads 1–3 are at x = 0, 2.5, 5.0. The pitch matches, and A = 5.0 on eXH p.3 (copy from `pcb.mit.edu`). The hole is 1.00. JST's p.1 layout gives φ0.9 +0.1/0 for 3 or more circuits, so 1.00 sits at the upper tolerance limit. The footprint's description cites "p.2", but the layout drawing is on p.1 of this copy. The doc's "per eXH.pdf" reading is acceptable only as the upper limit. |
| JST XH B2B (J12) | **Pass** | The hole is 1.00, and JST p.1 gives φ1 +0.1/0 for 2 circuits. Pitch is 2.5, and the footprint is byte-identical to A0.5. |
| P1 36619 touchproof | **Not re-derived** | The footprint is byte-identical to A0.5. It has a Ø2.10 mm hole with 3.1 mm pad for pin 1, and two 4.2 × 2.1 mm slots at x = −10.16, y = ±2.54, which matches the doc's C5. I did not have the 36619-50 drawing, so this rests on the A0.5 review. |
| D_SMA (D10) | **Pass** | Pad 1 is at −2.0, the cathode side. The Fab symbol puts the bar on the left, and the silkscreen is closed on the left. This matches the KiCad convention and the D10 netlist (K = pin 1 on `VBAT_DIODE`). Pad dimensions were not checked against a vendor land pattern. |
| CP EIA-3528-21 (C24, C124) | **Pass** on polarity, land pattern unverified | Pad 1 is the + pad, marked by the chamfer and silkscreen on the left. The netlist puts VCAP1 on pad 1. The KEMET site was unreachable, so the land dimensions are not checked. The footprint is byte-identical to A0.5. |
| Fuse 1812, PinHeader 1×02 | **Pass** on pin 1 only | Fuse pads 1 and 2 are at ±2.1375 and symmetric. PinHeader 1×02 has pad 1 square and 2 round. Both are byte-identical to A0.5, and I checked no vendor land pattern for either. |

## What I could not verify

- The Nexperia BAV199 datasheet and the Würth 2×7 drawing could not be fetched (403 and Cloudflare block). JST manufacturer pages were also blocked, so I used a mirrored copy of `eXH.pdf`.
- The KEMET T491 land dimensions and the 36619-50 jack drawing remain unchecked.
