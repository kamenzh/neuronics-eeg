# Independent engineering review: Neuronic A0.5 order readiness

| | |
| --- | --- |
| **Reviewed worktree commit** | `d7856b6e5c3d56249fa2cc93980b005be61be917`, branch `t3/independent-eeg-engineering-review` |
| **Hardware baseline in that commit** | A0.5, `77c3dc5cde632337d13722d3eafaf4a7848c5183` (saved KiCad 9.0.2 project, routed board, fabrication manifest) |
| **Review date** | 2026-12-06 |
| **Lead reviewer** | Claude (Opus 5.5) in T3 Code. Every order blocker and proposed PCB change below was rechecked against the saved CAD and a primary source. |
| **Delegated work** | GitHub Copilot did the component audit at the same commit. It is preserved unedited in [COPILOT_COMPONENT_AUDIT.md](COPILOT_COMPONENT_AUDIT.md). Section 8 rechecks it. |
| **Companion file** | [COMPONENT_COVERAGE.csv](COMPONENT_COVERAGE.csv): one row for each of the 110 fitted positions, in 31 groups |
| **Files changed** | Only this review folder. CAD, BOM, firmware, fabrication files and earlier reviews are untouched. Nothing was committed or pushed. |

**Evidence labels used throughout:**
- **[R]** repository-verified, read from files at this commit.
- **[R-run]** a check I ran during this review.
- **[S]** a primary manufacturer source I checked. Where a drawing, graph or table column mattered, I inspected the page visually.
- **[C]** conversation-reported only.
- **[A]** calculated or assumed.
- **[M]** physically measured. **No [M] evidence exists for this design.**
- **[P]** pending.

---

## 1. Short answer

If you order this exact A0.5 board and assemble it with the proposed parts, **the power stage, ADC wiring, reference network and digital buffers will very likely work as drawn**. I found no wrong ADS1299 pin, no reversed polarized part, no unrouted net and no copper short. ERC and DRC both pass again under KiCad 10.0.7. All A0.5 fabrication files match their manifest.

The money risks are elsewhere:

1. **Mechanical fit.** Nobody has yet shown that the Sino-k SGE117DN plugs mate with the P1 jacks. Nobody has shown that two plugs fit side by side at the board's 8.20 mm pitch. Of everything here, only this could force a new PCB.
2. **Undesigned controller side.** The ESP32-P4 power branch and the nine-signal J11 harness are not designed yet. Two repository notes still say "GPIO6/IF_EN", but on the P4 board GPIO6 is the radio's wake line.
3. **No firmware or recorder.** These directories contain only specifications. Even a perfect board cannot record eight channels yet.

Connection to a person remains **No** until the separate safety work in section 3, finding S-01, is done.

## 2. Five verdicts

| Decision | Verdict | Why, in one line |
| --- | --- | --- |
| **1. Ordering components** | **Go for the 99-position cart, after the edits in §11 (items 3–5).** Hold U1 until a traceable source is found. Buy the electrode set and two P1 jacks first. | Every cart line matches its footprint and rating. U1 and J1–J10 are absent, one stale DevKit line remains, and C37 needs a stock recheck. |
| **2. Fabricating the bare PCB** | **Ready on CAD/CAM. Hold a few days for the plug-fit check.** | ERC, DRC and manifest are clean [R-run]. The only respin-class unknown is how the plug body and connector mate (F-01). |
| **3. First power-up** | **Likely to succeed with a staged build.** Stage the build because a swapped regulator would destroy U1 (F-05). | Simple fixed LDOs with verified pinouts, a large dropout margin and correct polarity marking. Measured evidence: none yet [P]. |
| **4. Acquiring eight channels** | **Not yet possible. Hardware path is sound on paper.** | Firmware, recorder, P4 GPIO map and the P4 power branch do not exist (F-02, F-03, F-04). CMRR, bias stability and reference start-up are bench items (F-06, F-07, F-08). |
| **5. Eventual person connection** | **No.** | Shared ground and no isolation. Several USB/VBUS paths exist on the P4, and the service exclusion is unbuilt. The fault/leakage review and measurements are pending (S-01). |

---

## 3. Findings, ranked

How to read each finding:
- **Severity:** Blocker, High, Medium, Low or Info, for the decision it affects.
- **Confidence:** how sure I am of the statement.
- **Type:** one of three:
  - **Demonstrated defect:** the files show it is wrong.
  - **Plausible risk:** the mechanism is real and the outcome unknown.
  - **Missing evidence:** nothing yet shows it works.
- **Respin?** says whether fixing it could need new copper.

### S-01: The assembly is not safe to connect to a person
- **Severity:** Blocker (person connection only).
- **Confidence:** High.
- **Type:** Missing evidence. No specific part is shown to have failed.
- **Location:**
  - J1–J10 → R1–R18/R21–R22 → D1–D9/U1.
  - Common GND → J11 pin 1 → P4 GND.
  - P4 Type-C (UART) and the MX1.25 USB-OTG header.
  - P4 header pin 40 (USB0_5V/VBUS).
- **Sources:**
  - [S] Waveshare ESP32-P4-WIFI6-DB V1.0 schematic: USB0_5V to VCC_5V ideal diode (AO3401 + MMDT3906); two USB access points.
  - [R] AGENTS.md, CONTROLLER_AND_ELECTRODES.md, A0_5_PROTECTION.md.
- **Mechanism:**
  - The buffers U4/U5 isolate logic levels, not ground. Any USB cable that is plugged in ties electrode-side GND to a PC and its mains-derived leakage.
  - Each recording and reference input is limited only by 200 kΩ, and BIAS by 998 kΩ.
  - Suppose a fault holds all nine 200 kΩ paths 5.2 V away from the body at once. The DC current is then 9 × 5.2 V / 200 kΩ ≈ **234 µA** [A]. That is above the IEC 60601-1 single-fault DC patient-auxiliary limit of 50 µA for BF/CF parts. The figure is a bound under an assumed fault, not a demonstrated hazard.
  - A mains-referenced USB ground adds an AC path that has not been quantified.
- **Action:**
  - Keep electrodes off people. Run only from batteries.
  - Build a mechanical interlock: a mated USB plug must block docking, and docking must disconnect every controller conductor.
  - Then get a qualified reviewer and measure normal and single-fault leakage on the complete instrument.
- **Respin?** Not for bench use. A body-connected design may need isolation, which would mean new architecture.

### F-01: Plug-to-jack mating and side-by-side fit are unproven
- **Severity:** High, the only respin-class item.
- **Confidence:** High that the evidence is missing.
- **Type:** Missing evidence.
- **Location:** J1–J10 at x = 67.03 mm, pitch 8.20 mm (y = 61.0 … 134.8 mm). Footprint pad 1 has a 2.10 mm drill. Two plated no-net slots of 4.20 × 2.10 mm sit at (−10.16, ±2.54) mm. [R-run, saved PCB]
- **What the sources show:**
  - [S] P1 36619-50 rev H, sheet 1, inspected visually:
    - Body/nose is 6.4 × 6.4 mm.
    - Signal tail is Ø1.5 ± 0.25 mm (max 1.778 mm).
    - Dummy tails are 1.17 × 0.51 mm (max 1.295 × 0.762 mm).
    - The footprint matches nominal (C-8).
  - [C] Kamen says the SGE117DN ends in a female 1.5 mm DIN 42802 socket. No plug outer diameter is published in the listing I could reach.
  - The Sinelink 81000000040 web page shows no dimensions. Its 10.15 / 5.0 mm comparison exists only in conversation [C].
- **Failure mechanism:**
  - Adjacent jack bodies leave a 1.8 mm gap. If a plug's moulded grip is wider than about 7.7 mm, neighbouring plugs collide. You then cannot populate all ten positions at once.
  - The plug might also not mate with the P1 contact at all.
- **Smallest test:**
  - Buy one SGE117DN set and two P1 `8R003661901F` jacks. Drill or 3D-print a coupon: two Ø2.1 mm holes plus 4.2 × 2.1 mm slots at 8.20 mm pitch.
  - Seat both jacks and plug in two leads side by side. Record the plug outer diameter with calipers.
  - If it fails, a respin to 9.0 mm pitch fits the 90 mm edge (81 mm span + 6.4 mm body = 87.4 mm). 10 mm pitch does not fit. A staggered two-row layout is the other option.
- **Respin?** Yes, if the fit fails. This is the main reason to hold the bare-PCB order.

### F-02: The ESP32-P4 power branch is undefined, and the obvious shortcut would damage the board
- **Severity:** High for acquisition.
- **Confidence:** High.
- **Type:** Missing design, plus a plausible risk.
- **Location:** Off-board, between the six-AA pack and the P4 header. Header pins: 39 VCC_5V (VSYS), 40 USB0_5V (VBUS), 36 ESP_3V3, 37 3V3_EN, 30 ESP_EN.
- **Source:** [S] Waveshare V1.0 schematic.
  - VCC_5V feeds an MP1658GTF-Z buck (ESP_3V3, "3A MAX").
  - The buck input caps are C11 10 µF / **10 V** X5R and C12 100 nF / 10 V.
  - USB0_5V reaches VCC_5V through the AO3401 ideal diode.
- **Mechanism:**
  - A fresh alkaline pack reaches 6 × 1.7 V = 10.2 V. That is above the 10 V rating of the P4's input capacitors, and it would also feed every other VCC_5V load. So the pack must never go straight onto a header pin.
  - Without a diode, the board's own USB 5 V and an external 5 V supply also fight each other.
- **Smallest correct branch [A]:**
  1. Pack → master switch at the pack (shunt SW1 on the EEG board).
  2. → fuse of about 0.5–0.75 A.
  3. → 5 V buck rated for ≥ 12 V input and ≥ 1 A.
  4. → Schottky or ideal diode.
  5. → header pin **39 (VCC_5V)**.

  Then:
  - Leave pin 40 (VBUS) unconnected.
  - Take J11 pin 11 (HOST_3V3) from pin **36 (ESP_3V3)**. Never use pin 37 (3V3_EN): that is the buck's enable input, and the Pico-style label invites this mistake.
  - Return the buck ground to the pack star point.

  The peak current assumption is unpublished: about 0.6 A at 3.3 V for the P4 and C5 together, which is about 0.45 A at 5 V and about 0.3 A from the pack. Verify it on the bench.
- **Ground loop:** J11 pin 1 also joins the two grounds, so radio-burst return current splits between the direct return wire and the J12 → board → J11 path. J12 (126, 65) and J11 (131, 88) both sit on the digital/power side, and U1 is at (100, 92) with the analog nets further left. The shared path therefore avoids the front end [R-run]. Still measure the noise with the radio active versus idle.
- **Respin?** No. This is harness and carrier work.

### F-03: "GPIO6/IF_EN" in the hand-assembly ZIP and the BOM review is stale for the P4
- **Severity:** Medium.
- **Confidence:** High.
- **Type:** Demonstrated documentation defect.
- **Location:**
  - `hardware/fabrication/A0.5/Neuronic-A0.5-hand-assembly.zip` → `Read-first.txt` line 9: "J11 pin 11 host 3V3, pin 12 GPIO6/IF_EN."
  - `hardware/bom/bom-review.csv` J11 row: "pin12 GPIO6 interface enable".
  - Older A0.3 notes (`POWER_HARNESS_A0_3.md`, `REVIEW_FIXES_A0_3.md`, `CONNECTOR_VERIFICATION_A0_3.md`) say the same thing, but they are historical.
- **Source:**
  - [S] Waveshare schematic: P4 GPIO6 is the ESP32-C5 wake line.
  - [R] `docs/CONTROLLER_AND_ELECTRODES.md` already says "P4 GPIO6 serves the C5 wake signal". The repository therefore contradicts itself.
- **Mechanism:** Someone wiring from the ZIP's read-first note would drive the radio's wake pin with the buffer-enable logic. They would also lose IF_EN control.
- **Action:**
  - Do not edit the manifest-locked ZIP.
  - Add an erratum next to it, or in STATUS/CONTROLLER: "J11 pin 12 = IF_EN on a P4 GPIO from the approved list; GPIO6 applies only to the historical Nano."
  - Correct `bom-review.csv` in a later documentation revision. That file sits under the BOM folder, so I left it unchanged as instructed.
- **Respin?** No.

### F-04: P4 GPIO choice — three header pins sit on a programmable-voltage bank, and several are taken
- **Severity:** Medium.
- **Confidence:** Medium-High. This comes from the board schematic. I did not cross-check it against the ESP32-P4 chip datasheet IO_MUX table.
- **Type:** Plausible risk.
- **Location:** The nine J11 signals: SCLK, MOSI, MISO, CS, DRDY, RESET, START, PWDN, IF_EN.
- **Source:** [S] Waveshare V1.0 schematic.
  - VDDPST_1/2/4/6 are on ESP_3V3.
  - **VDDPST_5 (GPIO39–48) is on ESP_LDO_VO4, which is programmable and used for the SD bank.**
  - Pins already used on the board:
    - GPIO6 C5 wake; GPIO54 C5 reset; GPIO14–19 C5 SDIO.
    - GPIO7/8 I²C; GPIO9–13 I²S; GPIO37/38 UART0.
    - GPIO34–38 strapping; GPIO45 SD power; GPIO53 PA enable.
    - GPIO24–27 USB PHYs.
- **Mechanism:** Header GPIO46/47/48 may run at 1.8 V if the SD LDO is set for UHS mode. They would then miss the TXU0304 input threshold. The buffer's 3.3 V A-side outputs would also overdrive the P4 pins.
- **Action:**
  - Choose nine pins from {2, 3, 4, 5, 20, 21, 22, 23, 28, 29, 30, 31, 32, 33, 49, 50, 51, 52}.
  - **Example to verify:** SCLK 20, MOSI 21, MISO 22, CS 23, DRDY 28, RESET 29, START 30, PWDN 31, IF_EN 32. This avoids GPIO2–5, which may carry JTAG by default; check the P4 datasheet for that.
  - Confirm the header pin numbers against Waveshare's pinout by continuity before you crimp.
  - Enable an internal pull-down on MISO and DRDY (see F-11).
- **Respin?** No.

### F-05: Swapping U2 and U3 would destroy U1. Use a staged bring-up.
- **Severity:** Medium.
- **Confidence:** High.
- **Type:** Plausible assembly risk.
- **Location:** U2 TPS7A2450DBVR → AVDD_5V. U3 TPS7A2433DBVR → DVDD_3V3. Both are identical SOT-23-5 parts and both footprints are the same.
- **Source:** [S] TPS7A24 SBVS386E p.3 (fixed DBV pinout). [S] ADS1299 SBAS499C p.7: DVDD absolute maximum 3.9 V.
- **Mechanism:** A 5 V part fitted at U3 puts 5 V on DVDD and on the B side of the buffers.
- **Action:**
  - Read the top marking of each part under magnification before soldering. Log the codes.
  - **Stage 1 (power only):** fit J12, F1, D10, SW1 header, U2, U3, C20–C23, C37 and R50–R52. Using a current-limited supply set to 9 V and 60 mA, check:
    - AVDD 4.90–5.10 V.
    - DVDD 3.25–3.35 V.
    - Idle current 21–27 mA (C-1).
  - **Stage 2:** fit U1 and its passives.
  - **Stage 3:** fit the buffers, the inputs and the jacks.
- **Respin?** No.

### F-06: CMRR depends on an ADS1299 input capacitance that has no specified min or max
- **Severity:** Medium (performance).
- **Confidence:** Medium.
- **Type:** Plausible risk.
- **Location:**
  - C9 330 pF on REF_FILTERED, which feeds all eight INxN pins.
  - C1–C8 470 pF on EEG1–8.
  - R1–R18 100 kΩ 0.1 %.
- **Source:** [S] SBAS499C p.9: input capacitance 20 pF, typical only. [R] A0_5_PROTECTION.md already computes 63.4 dB worst tolerance at 20 pF and 44.5 dB at 10 pF per input.
- **Mechanism:** C9 assumes 8 × 20 pF of pin capacitance on the reference. If the real figure is 10 pF, the reference pole moves by ≈ 70 pF × 200 kΩ = 14 µs. That limits 50 Hz CMRR to about 47 dB before electrode imbalance (C-6). My result agrees with the repository's 60 Hz figure.
- **Action:**
  - Buy a few 1 % C0G 0805 parts at 270, 300, 360 and 390 pF.
  - Measure CMRR with the bias loop off on the dummy fixture (§9 B-6). Trim C9 to null it.
- **Respin?** No. C9 is a plain 0805.

### F-07: Bias-loop stability is unproven
- **Severity:** Medium.
- **Confidence:** Medium.
- **Type:** Missing evidence.
- **Location:**
  - BIASOUT (U1.63) → R21 499 k → BIAS_LIMIT_MID → R22 499 k → CONTACT_BIAS (J10).
  - Feedback R20 1 MΩ ‖ C10 1.5 nF to BIASINV (U1.61).
  - BIASOUT has 40.8 mm of trace on B.Cu.
- **Source:** [S] SBAS499C §9.3.2.4.5 and Fig. 38, p.33. R20/C10 match TI's typical 1 MΩ / 1.5 nF. TI states: "Stabilizing the entire loop is specific to the individual user system based on the various poles in the loop." See also SBAS499C §10, pp.68–69.
- **Mechanism:** This design adds the 998 kΩ series limit to TI's typical values. Inside the loop there are:
  - a 106 Hz feedback pole;
  - about 530 Hz from 998 kΩ into an assumed 300 pF of lead and body capacitance;
  - about 1.6 kHz from the input filters.

  Phase margin depends on the leads and the body. It cannot be calculated reliably (C-7).
- **Action:**
  - On the dummy fixture, step the common-mode with a 1 Vpp square wave through 100 pF and watch for ringing on all channels.
  - If the loop is marginal, raise C10 (for example to 4.7 nF) or lower R20. Both stay on the same footprints.
- **Respin?** No.

### F-08: The reference needs about 2–3 s, not the 128 ms POR, before reset
- **Severity:** Medium (firmware).
- **Confidence:** Medium-High.
- **Type:** Plausible risk.
- **Location:** C24 100 µF T491 on VCAP1 (U1.28, pad 1 +). The firmware start-up sequence.
- **Source:** [S] SBAS499C:
  - p.70: "Issue the reset after tPOR or after the VCAP1 voltage is greater than 1.1 V, whichever time is longer."
  - p.62 flow chart: same rule.
  - Fig. 25 p.24: internal reference network, 9.8 kΩ / 13.4 kΩ / 36.85 kΩ.
- **Mechanism:** VCAP1 charges through roughly 8–10 kΩ of internal resistance into 100 µF. It needs about 2.0–2.7 s to reach 1.1 V (C-5). A firmware that waits only tPOR (2¹⁸ tCLK ≈ 128 ms) configures the part before the reference is ready.
- **Action:**
  - The firmware should wait at least 3 s after PWDN goes high, then pulse RESET.
  - Check this once on the bench with a ≥ 10 MΩ probe on VCAP1.
  - Before accepting data, confirm that VREFP settles at 4.5 V.
- **Respin?** No.

### F-09: No battery monitor, and the pack is shared with the radio
- **Severity:** Medium.
- **Confidence:** Medium.
- **Type:** Plausible risk.
- **Location:** J12 → F1 → D10 → SW1 → U2/U3 IN. There is no VBAT sense net to J11 [R].
- **Source:**
  - [S] TPS7A24 p.6: VDO 160 mV max at 100 mA; UVLO 2.15/2.09 V.
  - [S] MF-MSMF014-2: R1max 6.5 Ω.
  - [S] SBAS499C p.21 §9.3.1.1.4: MUX = 011. Channels 1, 2 and 5–8 read 0.5 × (AVDD + AVSS); channels 3–4 read DVDD/4. Gain must be 1.
- **Mechanism:** At the measured-scale load of about 33 mA, the EEG side stays regulated down to a pack of ≈ 5.7 V, or 0.95 V per cell (C-2). Two things can still go wrong:
  - Radio bursts on a shared, ageing pack can momentarily sag it further.
  - In a slow brownout, DVDD stays at 3.3 V while AVDD drops below 4.75 V. The ADS1299 keeps sending frames that look plausible but are out of specification.
- **Action:**
  - Add a P4-side ADC divider on the pack, inside the P4 branch. Stop recording below 6.6 V under load and flag those samples.
  - Read the ADS1299 MVDD channels periodically. Gain must be 1. MVDD measures the regulated AVDD (and DVDD/4 on channels 3 and 4), not the pack, so it catches dropout after the fact.
- **Respin?** No.

### F-10: The J11 ribbon has one ground for eight fast signals
- **Severity:** Low-Medium.
- **Confidence:** Medium.
- **Type:** Plausible risk.
- **Location:** J11 2×6. Wire 1 is GND; wire 2 is the key, unwired. Wire 3 (SCLK) is the nearest signal, with wire 2 between it and ground.
- **Mechanism:** The return-path loop area and crosstalk grow with cable length. A SCLK edge can couple into MISO or DRDY.
- **Action:**
  - Keep the cable ≤ 10–15 cm.
  - Use SPI ≤ 2 MHz at first, and the lowest P4 drive strength.
  - The board already has 33 Ω series resistors R41–R48 at the buffer outputs.
- **Respin?** No. A future revision could use a 2×7 connector with more grounds.

### F-11: Host-side MISO and DRDY float while IF_EN is low
- **Severity:** Low.
- **Confidence:** High.
- **Type:** Demonstrated behaviour, intended by design.
- **Location:** U4 A4Y → R47 → HOST_SPI_MISO. U5 A4Y → R48 → HOST_ADS_DRDY_N.
- **Source:** [S] TXU0304 SCES935A: OE low puts the outputs in Hi-Z; Ioff applies.
- **Mechanism:** A floating DRDY input on the P4 can cause spurious interrupts before IF_EN goes high.
- **Action:** Enable P4 internal pull-downs on both pins, and attach the DRDY ISR only after enabling.
- **Respin?** No.

### F-12: Flux residue at the 200 kΩ nodes
- **Severity:** Low.
- **Confidence:** Medium.
- **Type:** Plausible risk.
- **Location:**
  - INPUT_RMID_1…9 and EEG1–8.
  - REF_FILTERED: 50.1 mm on F.Cu plus 21.6 mm on B.Cu, 9 vias.
  - CONTACT_n.
- **Mechanism:** 1 nA of surface leakage through 200 kΩ produces 200 µV of offset and drift. That is comparable to EEG signals.
- **Action:** Clean the board with IPA after hand soldering and dry it. Check that offset does not drift with humidity during the shorted-input test.
- **Respin?** No.

### F-13: ESD on the outer thin-film resistors
- **Severity:** Low.
- **Confidence:** Low-Medium.
- **Type:** Plausible risk.
- **Location:** R1, R3, …, R17 (the jack side of each pair). R21/R22 on BIAS.
- **Mechanism:** These resistors take the full ESD pulse before the BAV199 clamps. Thin-film 0805 parts are pulse-sensitive.
- **Action:** Handle the leads with ESD discipline. After any suspected zap, re-check the 200 kΩ pair resistance (± 0.2 %). If repeated, consider pulse-rated parts, which trade away some tolerance and noise performance.
- **Respin?** No.

### F-14: Cart corrections
- **Severity:** Low.
- **Confidence:** High.
- **Type:** Demonstrated cart deltas.
- **Source:** [R] December 5 export, `2026-12-05T055456.xlsx` (local DigiKey cart export, not in Git) (26 lines, 107 units). [R] PROCUREMENT.md for the later corrections. Details are in §7 and §11.
- **Items:**
  - Remove ESP32-S3-DEVKITC-1-N32R16V. PROCUREMENT says it was removed, but the export still contains it [C vs R].
  - Recheck C37 `TMK212BBJ106KG-T` stock. The export says 0 available and 1 backordered. PROCUREMENT reports it later became available [C].
  - Order J12 by its full code, `B2B-XH-A(LF)(SN)`.
  - Add 2 spare `RT0805BRD07100KL`. The cart has exactly 18 and no spares.
  - Add the C9 trim set (F-06).
  - Add the off-board parts (§11 item 5).
  - Buy U1 as `ADS1299IPAG` or `ADS1299IPAGR` (8-channel, PAG TQFP-64) from TI or an authorised or traceable source. Not -4/-6, and not an untraced broker part.
- **Respin?** No.

### F-15: Confirm finished-hole tolerance with the fabricator
- **Severity:** Low.
- **Confidence:** Medium.
- **Type:** Missing evidence.
- **Location:**
  - J1–J10 2.10 mm holes. At the shop-notes minimum of 2.00 mm, there is 0.11 mm radial clearance to a maximum-size tail.
  - 20 plated G85 slots in the PTH drill file.
  - J11/SW1 1.10 mm (Würth recommends 1.10 ± 0.15 mm [S], inspected visually).
  - J12 1.00 mm (JST XH 1.00 +0.05/−0 per the recorded audit).
- **Action:** Get written CAM acceptance stating that the slots are plated, finished-hole limits as in `Shop-notes.txt`, the 4-layer 1.6 mm stack, and the solder-mask web on the 0.5 mm TQFP.
- **Respin?** Only if the fabricator cannot plate slots. That would be a CAD change before the first order.

### F-16 (Info): ADS1299 pin-out and unused pins are handled correctly
**Confidence:** High.
- All 64 U1 pins match the SBAS499C pin figure (p.5) [S, R-run netlist].
- IN1P–IN8P = EEG1–8; every INxN = REF_FILTERED.
- RESV1, DAISY_IN, BIASIN and VREFN are tied to GND.
- GPIO1–4 have 10 k pull-downs; CLKSEL has a 10 k pull-up (internal clock).
- SRB1/2, BIASREF, CLK, NC and reserved pins are open, as allowed by p.6–7 for this mode.
- With CLKSEL = 1 and CLK_EN = 0, the CLK pin is 3-state (Table 6). Leaving it floating is allowed.
- **CONFIG3 must set BIASREF_INT = 1**, because the BIASREF pin is open.

### F-17 (Info): The A0.3 connector note gives the old 1.00 mm drill
`docs/CONNECTOR_VERIFICATION_A0_3.md` says 1.00 mm for J11/SW1. A0.5 CAD uses 1.10 mm [R-run]. Copilot's finding 8 says the same. This is historical text, so leave it.

### F-18 (Info): No inner plane under the jack strip
- The In1/In2 GND zones span x 69.0–137.4 mm. The jack strip from x ≈ 50 to 69 mm has no plane on any layer [R-run].
- This is probably an intentional keep-out on the body-connected side, but it is not documented.
- It has no bench impact. The CONTACT_n traces there are driven by the electrode impedance.
- Record the intent in the hardware notes at the next revision.

### F-19 (Info): Open inputs rail while bias is off
- No component gives EEGn or REF_FILTERED a DC path to mid-supply other than the bias electrode. This is the normal ADS1299 arrangement.
- With the planned start-up mode (bias and lead-off off) and nothing connected, external-input channels drift toward a rail. Only the internal test (MUX = 101) and shorted (MUX = 001) modes give meaningful data.
- The external-path bench fixture needs a DC path (§9 B-6).

### F-20 (Info): KiCad 10 reports 113 non-electrical parity warnings
- 110 warnings: "Missing symbol field Candidate_MPN in footprint".
- 3 warnings: PWR_FLAG FLG1–3 have no footprint.
- Under KiCad 10.0.7 the DRC still has 0 violations and 0 unconnected items [R-run].
- These warnings are specific to opening the KiCad 9.0.2 project in KiCad 10. They are not electrical issues.

---

## 4. What was checked, and how

### 4.1 Results recorded earlier vs checks I ran

| Check | Historical record [R] | This review [R-run] |
| --- | --- | --- |
| ERC | KiCad 9.0.2 pass (`hardware/validation/STATUS.md`) | KiCad **10.0.7**, disposable copy: **0 violations** |
| DRC with schematic parity | KiCad 9.0.2: 0 unconnected | KiCad 10.0.7, with and without zone refill: **0 violations, 0 unconnected**, 113 non-electrical parity warnings (F-20) |
| Routing statistics | 1,187 segments, 124 vias, 2 zones | pcbnew 10 script: 1,187 segments (F 726 / B 315 / In2 146), 124 vias of 0.3/0.6 mm, **no In1 tracks**, routing checks 5/5 |
| Contact-fault model | 138 cases, 0.2381 V worst | `check_contact_faults.py` re-run in disposable copy: 138 cases, 0.2380 V worst. Regenerated JSON is identical to the tracked file. |
| Fabrication manifest | Matched at 207644c | At HEAD: all 6 source blobs (read as `git cat-file` bytes to avoid CRLF effects), both ZIPs and all 12 CAM files **match** `manifest.json` |
| Netlist / pin audit | [Earlier independent review](../independent-577aad8-2026-11-17/REPORT.md) (A0.3) found no wrong connection | All 64 U1 pins, both TXU0304s, both LDOs, BAV199 orientation and the J11 map re-traced from `neuronic.net.xml` |
| Copper geometry | — | Plane extents, supply-pin-to-capacitor distances, analog/digital gaps, drill and slot sizes, silk polarity marks (§6.4) |

All validators ran in a `git archive` copy under the session scratchpad. The worktree's tracked files are unchanged; `git status` shows only this folder.

### 4.2 Sources

- **Local DigiKey set** [S]: all 16 PDFs are present in `docs\sheets\pcb_parts_datasheets_DgiKey`. The Markdown copies and `INDEX.md` are present in `data\datasheet-review`. I searched the Markdown for exact MPN, pin and parameter. I rendered original PDF pages with PyMuPDF to inspect visually:
  - BAV199 pinning, p.1.
  - The TMK212BBJ106KG-T DC-bias curve, p.2.
  - Würth 61301221121 hole drawing.

  The eXH page was rendered but not inspected. I relied on the recorded audit for the J12 hole.
- **Fetched because missing locally** [S]:
  - TI ADS1299 SBAS499C (January 2017), with pages cited inline.
  - Waveshare ESP32-P4-WIFI6-DB V1.0 schematic.
  - KEMET C1210C226K3PACTU specification (bias curve p.2).
  - P1 36619-50 rev H.
- **Not obtainable or not dimensioned:** SGE117DN plug dimensions, Sinelink 81000000040 drawing, ESP32-P4 chip datasheet IO_MUX/JTAG defaults (not checked).

---

## 5. Calculations

All values are [A] unless marked otherwise. Nominal 25 °C. Datasheet typicals are labelled as such.

**C-1 EEG-board supply current**

| Load | Idle (PWDN low) | Running (RDATAC) |
| --- | --- | --- |
| R50 + R52: 2 × 5.0 V / 499 Ω | 20.04 mA | 20.04 mA |
| R51: 3.3 V / 1 kΩ | 3.30 mA | 3.30 mA |
| R36 CLKSEL pull-up: 3.3 V / 10 kΩ | 0.33 mA | 0.33 mA |
| U1 IAVDD + IDVDD (SBAS499C typ. 7.14 + 1 mA) | ≈ 0.01 mA (power-down) | 8.14 mA |
| High control lines into R30–R33 (CS, RESET, PWDN, START at ≤ 0.33 mA each) | 0 (buffers off) | ≤ 1.32 mA |
| **Total from the pack** | **≈ 23.7 mA** (accept 21–27 mA) | **≈ 33 mA** (accept 29–37 mA) |

The repository's 66 mA AFE budget is therefore about 2× the expected load. LDO quiescent current (µA) and buffer static current are negligible.

**C-2 Dropout chain and pack minimum**

VIN(U2) = Vpack − I·R_F1 − V_D10 − V_wiring/switch.

At 33 mA:
- R_F1 ≤ 6.5 Ω → 0.21 V.
- SS14 forward voltage at 30 mA ≈ 0.30 V (typical-curve estimate).
- Wiring/switch drop assumed 0.10 V.
- U2 needs 5.00 V + VDO. VDO ≈ 160 mV × 33/100 ≈ 0.05 V, scaled from the 100 mA maximum.

Results:
- Vpack ≥ 5.05 + 0.21 + 0.30 + 0.10 ≈ **5.7 V, or 0.95 V per cell**, for full regulation.
- For AVDD ≥ 4.80 V the minimum is about 5.45 V.
- A sag of 2–3 Ω × 0.3 A (ageing cells, radio peak) costs 0.6–0.9 V. Hence the **6.6 V under-load cutoff** in F-09.

**C-3 LDO dissipation**

- Fresh pack: 10.2 V − ~0.5 V of protection drops ≈ 9.7 V at U2.
- U2: (9.7 − 5.0) V × 28 mA ≈ 0.13 W → ≈ 22 °C rise at RθJA 167.8 °C/W.
- At the 66 mA budget: 0.28–0.31 W → 46–52 °C rise. That is acceptable at room temperature, but the regulator will feel warm.
- U3: (9.7 − 3.3) V × ~6 mA ≈ 0.04 W.

**C-4 Capacitors at DC bias**

| Ref | Part | Bias / rating | Effective | Requirement | Result |
| --- | --- | --- | --- | --- | --- |
| C37 | TMK212BBJ106KG-T 10 µF X5R 25 V | 5.0 V | ≈ −40 % → **≈ 6 µF** (curve p.2, inspected visually [S]) | TPS7A24 ≥ 1 µF, ≤ 50 µF total effective | OK |
| C29 + C42 | C1210C226K3PACTU 22 µF X5R 25 V | 4.5 V | ≈ −13 % → ≈ 19 µF each. After −10 % tolerance and temperature, the pair is still ≳ 29 µF (KEMET sheet p.2 [S]). | VREFP–VREFN ≥ 10 µF (SBAS499C p.7) | OK, about 3× margin |
| C24 | T491B107K006AT 100 µF 6.3 V tantalum | ≈ 1.2 V | about 100 µF (19 % of rating) | VCAP1 100 µF | OK. The T491 reverse limit is ≈ 0.63 V, so orientation matters. Pad 1 has a closed silk bracket but no "+" glyph. |
| C20–C23 | C0805C475K3RACTU 4.7 µF X7R 25 V | 3.3–9.7 V | bias curve not checked; ≥ 2.35 µF assuming TI's 50 % derating | TPS7A24 COUT ≥ 1 µF effective | OK |

Total effective capacitance on AVDD is about 6 + 2 to 4 + 6 × 1 + 0.1 µF ≈ 15–17 µF, well under the 50 µF limit.

**C-5 VCAP1 charge time**

- Thevenin source resistance at VCAP1, from Fig. 25 (p.24): between 9.8 kΩ ‖ (13.4 + 36.85) kΩ = 8.2 kΩ and 9.8 kΩ.
- τ = R × 100 µF = **0.82–0.98 s**.
- Final value ≈ 1.2 V. Time to 1.1 V = −τ·ln(1 − 1.1/1.2) = 2.48 τ = **2.0–2.4 s**, or up to 2.7 s with C24 at +10 %.
- Compare tPOR = 2¹⁸ / 2.048 MHz = 128 ms. The VCAP1 condition dominates by more than 15×.

**C-6 Input network matching and CMRR at 50 Hz**

- Channel node: C1 470 pF + U1 pin 20 pF (typ) + diode 2 pF + trace ≈ 3 pF ≈ 495 pF.
- Reference node: C9 330 pF + 8 × 20 pF + 2 pF + ≈ 7 pF (71.7 mm of trace) ≈ 499 pF. This is balanced if the typical 20 pF holds.
- If the pin is 10 pF: channel 485 pF, reference 419 pF. ΔC ≈ 66–70 pF, so Δτ = 200 kΩ × 70 pF = 14 µs.
- CMRR ≈ 1/(2π·50·Δτ) ≈ 227, or **47 dB**.
- Component tolerance alone: 470 pF at 1 % → 0.94 µs; 330 pF at 1 % → 0.66 µs; resistor pair at 0.1 % → 0.19 µs. Worst case ≈ 1.8 µs → ≈ 65 dB.
- So **pin capacitance, not part tolerance, dominates**. A 5 kΩ electrode imbalance adds about 2.5 µs.
- Thermal noise of the resistors: √2 × √(4kT·200 kΩ) = 81 nV/√Hz → **0.51 µV RMS over 0.5–40 Hz**. This confirms the figure in A0_5_PROTECTION.md. It is larger than the ADC's own noise at gain 24, and acceptable for EEG.

**C-7 Bias-loop poles**

| Pole | Calculation | Frequency |
| --- | --- | --- |
| Feedback | R20·C10 = 1 MΩ × 1.5 nF = 1.5 ms | 106 Hz |
| Series limit into an assumed 300 pF of lead + body | 998 kΩ × 300 pF | 532 Hz |
| Input filter | 200 kΩ × 495 pF | 1.61 kHz |

Maximum BIASOUT current is 5.2 V / 998 kΩ ≈ 5 µA. Three poles below 2 kHz, with an unknown body/lead capacitance, means stability can only be settled on the bench.

**C-8 Jack geometry** (from P1 36619-50 rev H and the saved footprint)

- Body gap at 8.20 mm pitch = 8.20 − 6.4 = 1.8 mm. To leave 0.5 mm of finger/clearance room, the plug outer diameter should be ≤ ~7.7 mm.
- Signal tail Ø1.5 ± 0.25 mm in a 2.10 mm hole:
  - nominal radial clearance 0.30 mm;
  - worst case (2.00 mm hole, 1.778 mm tail) 0.11 mm.
- Dummy tail max 1.295 × 0.762 mm in a 4.2 × 2.1 mm slot. This is generous, so hold the jacks square while soldering.
- Respin pitch options: 9.0 mm → 81 mm span + 6.4 mm = 87.4 mm, which fits the 90 mm edge. 10 mm → 96.4 mm, which does not.

**C-9 IF_EN default**

- R49 is 10 kΩ to GND. Against a P4 internal pull-up of ~45 kΩ (assumed typical), OE sits at 3.3 × 10/55 = **0.60 V**.
- Even a 20 kΩ pull-up gives 1.10 V.
- Both are below the TXU0304 OE VT+ minimum of 1.48 V at 3 V (SCES935A). The buffers stay disabled through P4 boot.

**C-10 Aggregate fault-current bound** (S-01)

- Nine 200 kΩ inputs × 5.2 V = 234 µA.
- BIAS path: 5.2 µA.
- This is an assumption-based bound for a common-source fault. It is not a measured leakage figure.

---

## 6. System audit notes

### 6.1 Analog front end (U1)
- **Inputs:** CONTACT_n → R(odd) 100 k → INPUT_RMID_n → R(even) 100 k → EEGn.
  - C1–C8 470 pF to GND.
  - D1–D8 BAV199: pin 1 A1 = GND, pin 2 K2 = AVDD, pin 3 = signal.
- **Reference:** R17/R18 → REF_FILTERED, with C9 330 pF and D9.
- **Diode leakage:** typically 3 pA, maximum 5 nA at 75 V / 25 °C [S BAV199 p.3]. At the few volts present here it is far below the maximum, but it is not specified there.
- **Diode capacitance:** Cd 2 pF.
- **Common-mode range** (SBAS499C Eq. 4, p.23): with AVDD 5 V, BIASREF 2.5 V and gain 12, the allowed CM window is 2.3–2.7 V for a 350 mV differential. Electrode DC offsets eat into this.
  - Start at gain 12 or below.
  - Move to 24 only after measuring electrode offsets. Gain 24's full scale is ±187.5 mV.
- **Register targets checked against SBAS499C:**
  - CONFIG1 0x96: 250 SPS, CLK_EN = 0.
  - CONFIG2 0xD0 for the internal test, 0xC0 for normal.
  - CONFIG3 0xE8: internal reference buffer on, BIASREF_INT = 1, bias powered down at first.
  - CHnSET 0x55 (gain 12, test), 0x51 (shorted), 0x50 (normal).
  - GPIO 0x0F (all inputs).
  - ID check: (ID & 0x1F) == 0x1E.

### 6.2 Power path (pack → J12 → U2/U3)
- J12.1 VBAT_RAW → F1 → VBAT_FUSED → D10 (anode pad 2, cathode pad 1) → VBAT_DIODE → SW1 → VBAT → U2/U3 IN and EN [R].
- **Reverse polarity:** D10 blocks it. The SS14's 0.2 mA maximum reverse current at 25 °C is harmless.
- **Overcurrent:** F1 holds 0.08 A at 70 °C, about 2.4× the running load.
- **Start-up:** both LDOs enable at the 2.15 V UVLO. DVDD reaches regulation at VIN ≈ 3.4 V, AVDD at ≈ 5.05 V, so DVDD settles first on a slow ramp. SBAS499C §11.1 (p.70) requires all digital and analog inputs to stay low until the supplies have stabilised. I found no AVDD-versus-DVDD ordering rule there. R30–R35 hold the digital inputs low while IF_EN is low. The first-power scope capture (B-1/B-3) should still record both rails rising.
- **Shutdown:** the R50/R52/R51 bleeds discharge the rails within milliseconds. Output exceeding input by more than 0.3 V (the reverse-current condition) has no credible source here:
  - The TXU0304 blocks backfeed from the host (Ioff, VCC-disconnect below 100 mV).
  - Electrode injection is bounded at 0.238 V by the repository model.
- **Brownout:** see F-09. No reset supervisor exists. The firmware must detect brownout through MVDD and the pack monitor.

### 6.3 J11 signal walk (EEG side fixed; P4 side proposed)

| J11 | Net | Direction | Buffer path | EEG-side default (IF_EN low) | P4-side requirement |
| --- | --- | --- | --- | --- | --- |
| 1 | GND | — | — | — | Any P4 GND pin (3, 8, 13, 18, 23, 28, 33, 38) |
| 2 | — | key | — | Unconnected | Block socket cavity 2 and remove post 2 |
| 3 | HOST_SPI_SCLK | P4 → EEG | U4 A1 → B1Y → R41 → SPI_SCLK | R34 holds it low | Drive low before IF_EN; mode 1 |
| 4 | HOST_SPI_MOSI | P4 → EEG | U4 A2 → B2Y → R42 → SPI_MOSI | R35 low | Drive low |
| 5 | HOST_SPI_MISO | EEG → P4 | SPI_MISO → U4 B4 → A4Y → R47 | A side Hi-Z | Internal pull-down (F-11) |
| 6 | HOST_ADS_CS_N | P4 → EEG | U4 A3 → B3Y → R43 → ADS_CS_N | R30 low (selected, but no clock) | Drive high before IF_EN |
| 7 | HOST_ADS_DRDY_N | EEG → P4 | ADS_DRDY_N → U5 B4 → A4Y → R48 | A side Hi-Z | Pull-down; falling-edge interrupt after enabling |
| 8 | HOST_ADS_RESET_N | P4 → EEG | U5 A1 → B1Y → R44 → ADS_RESET_N | R31 low (held in reset) | Drive high, then pulse after VCAP1 is ready (F-08) |
| 9 | HOST_ADS_START | P4 → EEG | U5 A2 → B2Y → R45 → ADS_START | R33 low | Low; use the START command or the pin |
| 10 | HOST_ADS_PWDN_N | P4 → EEG | U5 A3 → B3Y → R46 → ADS_PWDN_N | R32 low (powered down) | High to wake |
| 11 | HOST_3V3 | P4 → EEG | U4/U5 VCCA only | — | Header pin 36 ESP_3V3, **not pin 37 3V3_EN** |
| 12 | IF_EN | P4 → EEG | U4/U5 OE | R49 low (disabled) | A P4 GPIO from the F-04 list. **Not GPIO6.** |

**Partial-power cases:**
- **EEG board off, P4 on:** VCCB < 100 mV puts both buffers in Hi-Z with Ioff, so nothing backfeeds DVDD.
- **EEG board on, P4 off:** VCCA = 0 gives the same result, and R30–R35 hold U1 in reset and power-down.

**Unresolved in the harness [P]:** P4 GPIO numbers, header pin positions, cable length and type, the socket part with blocked cavity 2, strain relief, and the P4 power branch (F-02).

### 6.4 Copper and fabrication
- **Board and stack:** 88 × 90 mm, 4 layers, 1.6 mm.
- **Planes:** In1.Cu is a continuous GND plane with no signal tracks. In2.Cu is a GND zone carrying 146 signal segments. Total filled area is 5,938 mm² against a 6,074 mm² outline.
- **Separation:** all digital routing is at x ≥ 102 mm, with analog to the left.
- **Closest analog/digital spacings:**
  - VCAP2–SPI_MOSI 0.9 mm. VCAP2 is held by 1 µF, and MOSI is idle during RDATAC, so this is negligible.
  - VCAP3–CLKSEL_PU 1.35 mm. CLKSEL is static.
- **Decoupling:** every U1 supply pin has a capacitor within 2.0–6.6 mm.
  - VREFP: C30/C29 at ≈ 2.7 mm, C42 at 10.8 mm.
  - C24 at 5.9 mm from VCAP1; C28 at 5.4 mm.
  - Every U1 GND pin has a GND via ≈ 1.7 mm away.
  - R52 has its own GND via.
- **Polarity silk:** closed bracket on C24 and D10 pad 1. Pin-1 triangles on U1, U4, U5 and the SOT parts. Board text includes "BENCH ONLY / NO BODY CONNECTION" and "J11 KEY 2".
- **Drills:**
  - Jacks: 2.10 mm holes and 4.20 × 2.10 mm plated slots (20 G85 slots in the PTH file).
  - J11/SW1 1.10 mm; J12 1.00 mm.
  - Layers are labelled L1–L4. Shop notes give 0.15 mm track and 0.20 mm clearance.
- **Fabrication manifest:** verified (§4.1).

### 6.5 Firmware, timing and recording
- **Implemented:** nothing. `firmware/` and `software/` hold specifications only [R].
- **What the specification gets right:**
  - It starts with buffers, bias and lead-off off.
  - It keeps raw signed 24-bit codes, counters and configuration.
  - It separates sampling from networking and exposes losses.
- **Timing rules to implement:**
  - A frame is 3 status bytes + 8 × 3 bytes = 27 bytes = 216 SCLK.
  - At 2 MHz that takes 108 µs, against a 4 ms DRDY period at 250 SPS. The margin is large.
  - Finish each read before the next DRDY. Do not straddle it.
  - Respect tSDECODE = 4 tCLK ≈ 2 µs between command bytes, and tSCCS/tCSSC from SBAS499C p.12.
  - Timestamp each frame in the DRDY interrupt. Put frames in a ring buffer with a sequence counter, and transmit from a separate task so Wi-Fi stalls appear as counted gaps rather than silent loss.
- **Wireless path:** the ESP32-C5 over SDIO (GPIO14–19) needs its firmware pinned to a compatible version [P].

---

## 7. Component coverage (110 positions)

The table below groups positions. Every designator also has its own row in [COMPONENT_COVERAGE.csv](COMPONENT_COVERAGE.csv), which adds nets, rating against stress, package fit and evidence. The script that built the CSV asserts that it covers exactly the 110 netlist references.

| Group | Designators | Qty | A0.5 BOM MPN → proposed cart MPN (cart qty) | Verdict |
| --- | --- | --- | --- | --- |
| G01 | U1 | 1 | ADS1299IPAG → **not in cart** | Buy a traceable 8-ch PAG part |
| G02 | U2 | 1 | TPS7A2450DBVR → same (1) | OK; check the marking (F-05) |
| G03 | U3 | 1 | TPS7A2433DBVR → same (1) | OK; check the marking (F-05) |
| G04 | U4, U5 | 2 | TXU0304PWR → same (2) | OK |
| G05 | D1–D9 | 9 | BAV199,215 → same (10) | OK, +1 spare |
| G06 | D10 | 1 | SS14-E3/61T → same (1) | OK |
| G07 | F1 | 1 | MF-MSMF014-2 → same (1) | OK |
| G08 | R1–R18 | 18 | RT0805BRD07100KL → same (18) | OK; add 2 spares |
| G09 | R21, R22 | 2 | RC0805FR-07499KL → same (2) | OK; bias bench check (F-07) |
| G10 | R20 | 1 | RC0805FR-071ML → same (1) | OK |
| G11 | C10 | 1 | C0805C152J5GACTU → same (1) | OK |
| G12 | C1–C8 | 8 | C0805C471F5GACTU → same (10) | OK, +2 spares |
| G13 | C9 | 1 | C0805C331F5GACTU → same (1) | OK; buy a trim set (F-06) |
| G14–G17 | R30–R35, R36, R37–R40, R49 | 12 | RC0805FR-0710KL → same (12) | OK |
| G18 | R41–R48 | 8 | RC0805FR-0733RL → same (10) | OK, +2 spares |
| G19 | R50, R52 | 2 | RC0805FR-07499RL → **AC0805FR-07499RL** (2) | OK (53 mW of 125 mW) |
| G20 | R51 | 1 | RC0805FR-071KL → same (1) | OK |
| G21 | C24 | 1 | T491B107M006AT → **T491B107K006AT** (1) | OK; polarity |
| G22 | C29, C42 | 2 | C1210C226K3RACTU → **C1210C226K3PACTU** (2) | OK (C-4) |
| G23 | C27, C30, C38, C41, C43–C46 | 8 | C0805C104K5RACTU → same (10) | OK, +2 spares |
| G24 | C25, C26, C28, C31–C36, C39, C40 | 11 | C0805C105K3RACTU → same (11) | OK |
| G25–G26 | C20, C22 (VBAT); C21 (AVDD), C23 (DVDD) | 4 | C0805C475K3RACTU → same (4) | OK |
| G27 | C37 | 1 | C0805C106K3PACTU → **TMK212BBJ106KG-T** (1, backordered in export) | OK; recheck stock |
| G28 | J1–J10 | 10 | 8R003661901F → **not in cart** | Fit unverified (F-01) |
| G29 | J11 | 1 | 61301221121 → same (1) | OK; remove post 2 |
| G30 | J12 | 1 | B2B-XH-A(LF)(SN) → "B2B-XH-A" (1) | Confirm suffix |
| G31 | SW1 | 1 | 61300211121 → same (1) | OK; the switch itself is off-board |

**Reconciliation:**
- 110 fitted positions = 99 covered by a cart line + 11 intentionally absent (U1, J1–J10).
- The cart's 107 units break down as:
  - 99 fitted;
  - 7 spares: BAV199 +1, 100 nF +2, 470 pF +2, 33 Ω +2;
  - 1 off-scope line (the ESP32-S3 DevKit).
- The total checks: 99 + 7 + 1 = 107 ✓.

**Designed vs proposed vs fitted:**
- Designed: A0.5 BOM MPN.
- Proposed: the December 5 cart, plus the PROCUREMENT corrections.
- **Fitted: none yet.** Record the installed MPNs at assembly.

---

## 8. Recheck of the Copilot component audit

| Copilot claim | My check | Result |
| --- | --- | --- |
| 110 positions reconciled; 99 in cart; U1 and J1–J10 absent | Netlist and xlsx re-parsed | **Agree** |
| 7 excess units; stale DevKit line; C37 backordered in the export | xlsx | **Agree.** PROCUREMENT later reports the DevKit removed and C37 available [C]. Re-export before ordering. |
| C20–C23 are "at VBAT, VBAT_DIODE, AVDD_5V and DVDD_3V3" | Netlist | **Correction:** C20 **and C22** are both on **VBAT**. C21 is on AVDD_5V and C23 on DVDD_3V3. None is on VBAT_DIODE. |
| C24 footprint has no "+" mark | Saved PCB silk | **Partly correct:** pad 1 has a closed polarity bracket but no "+" glyph. Photograph the orientation at assembly. |
| C29/C42 and C37 bias curves not digitised | Visually inspected the KEMET p.2 and TMK212 p.2 curves | **Resolved:** ≈ −13 % at 4.5 V and ≈ −40 % at 5 V (C-4) |
| J11/SW1 1.10 mm vs the old 1.00 mm note | Saved PCB and Würth drawing | **Agree** (F-17) |
| R1–R18 not a matched network, worst ≈ 0.4 % | Calculation | **Agree.** Capacitors and pin capacitance dominate (C-6). |
| No PDFs visually inspected | — | Filled in for the drawings and graphs listed in §4.2 |

## 9. Electrode-disconnected bench tests and acceptance criteria

No person, no USB, battery or current-limited bench supply only. Each step needs the previous one to pass.

| # | Test | Accept |
| --- | --- | --- |
| B-1 | Stage 1 power (F-05) at 6.0, 7.2, 9.0 and 10.2 V | AVDD 4.90–5.10 V, DVDD 3.25–3.35 V, idle 21–27 mA. U2 rise under 30 °C at 9 V. |
| B-2 | Reverse polarity at J12 at 9 V, current-limited | Less than 1 mA; rails at 0 V |
| B-3 | Stage 2 with U1, PWDN high | Running 29–37 mA. VCAP1 reaches 1.1 V within 3 s. VREFP 4.50 V ± 1 %. |
| B-4 | SPI at 1–2 MHz with the P4 harness | ID & 0x1F = 0x1E; every register reads back; zero frame errors in 10 min |
| B-5 | Internal tests: MUX 101 (test), 001 (shorted), 011 (MVDD) | Test square correct on all 8 channels. Shorted noise ≤ 1 µV RMS (0.5–40 Hz, gain 24). MVDD consistent with AVDD/DVDD. |
| B-6 | External fixture: J1–J9 each through 10 kΩ to a common node, node to J10 (bias on) or to a 2.5 V divider (bias off) | All channels within ± 2 % gain for an attenuated 10 Hz / 100 µVpp input. CMRR (1 Vpp 50 Hz common-mode, bias off) ≥ 60 dB after trimming C9. |
| B-7 | Bias step (F-07) | No sustained ringing; settles within 100 ms |
| B-8 | P4 radio streaming, pack sag and brownout | Logged pack minimum ≥ cutoff. Noise with radio on ≤ 1.2× radio off. Gaps counted, none silent. |
| B-9 | Partial power: P4 only, EEG only, hot unplug of the J11 cable | No rail above 0.3 V on the unpowered side; recovers after re-init |

## 10. Unverified items

- No physical measurement of any kind [M]. Every performance figure here is calculated or from a datasheet.
- SGE117DN plug dimensions and mating, two-plug clearance, Sinelink dimensions (F-01).
- ESP32-P4 chip datasheet: IO_MUX, JTAG defaults on GPIO2–5, internal pull values, and the board revision fitted (V1.0 assumed).
- P4 and C5 peak current; wireless throughput and latency.
- Actual ADS1299 input capacitance, bias-loop phase margin, VCAP1 timing (F-06 to F-08).
- Bias curve of C20–C23 (assumed by derating).
- Live stock and price of every line. Authenticity of any non-TI U1 source.
- Fabricator acceptance of plated slots and hole tolerances.
- Complete-system leakage and safety (S-01).

---

## 11. Before I order: prioritised checklist

Tags:
- **[RESPIN-RISK]**: if this fails, copper must change.
- **[CART/HARNESS]**: fix by changing what you buy or wire.
- **[AFTER ASSEMBLY]**: can only be tested on a built board.

1. **[RESPIN-RISK]** Buy the SGE117DN set and two P1 `8R003661901F` jacks first. On a coupon at 8.20 mm pitch:
   - confirm the plug mates;
   - check that two plugs fit side by side;
   - measure the plug outer diameter (keep it ≤ ~7.7 mm).

   If it fails, change the pitch to 9.0 mm or stagger the jacks *before* ordering the PCB. (F-01)
2. **[RESPIN-RISK]** Get written fabricator acceptance for:
   - the 20 plated slots (4.20 × 2.10 mm);
   - finished holes of 2.10, 1.10 and 1.00 mm;
   - the 4-layer 1.6 mm stack;
   - the TQFP mask web. (F-15)
3. **[CART/HARNESS]** Secure one traceable `ADS1299IPAG`/`IPAGR`, eight-channel, from TI or an authorised or traceable distributor. (F-14)
4. **[CART/HARNESS]** Edit the cart:
   - delete the ESP32-S3 DevKit;
   - recheck C37 stock (fallback: the BOM part C0805C106K3PACTU);
   - order J12 as `B2B-XH-A(LF)(SN)`;
   - add 2 × `RT0805BRD07100KL`;
   - add 1 % C0G 0805 at 270, 300, 360 and 390 pF;
   - keep the 7 spares. (F-14, F-06)
5. **[CART/HARNESS]** Buy the off-board parts:
   - JST XHP-2 housing and SXH contacts;
   - 2×6 IDC socket and ≤ 15 cm ribbon, with cavity 2 blocked;
   - master switch and SW1 shunt;
   - covered 6 × AA holder;
   - P4 branch: 0.5–0.75 A fuse, ≥ 12 V-in / ≥ 1 A 5 V buck, Schottky or ideal diode to header pin 39;
   - the ESP32-P4-WIFI6-DB. (F-02)
6. **[CART/HARNESS]** Write the J11 harness sheet:
   - nine GPIOs on ESP_3V3 banks (avoid 6, 7, 8, 14–19, 24–27, 34–38, 45–48, 53, 54);
   - pin 11 from header pin 36;
   - add an erratum for "GPIO6/IF_EN". (F-03, F-04)
7. **[AFTER ASSEMBLY]** Staged build. Check the U2/U3 markings. Run B-1 and B-2 before fitting U1. (F-05)
8. **[AFTER ASSEMBLY]** Firmware start-up: wait ≥ 3 s for VCAP1, set BIASREF_INT = 1, ID check, register readback. Then run B-3 to B-5. (F-08, F-16)
9. **[AFTER ASSEMBLY]** CMRR with C9 trim, and the bias step response (B-6, B-7). (F-06, F-07)
10. **[AFTER ASSEMBLY]** Radio and pack-sag run, and set the 6.6 V cutoff (B-8, B-9). (F-09, F-10, F-11)
11. **Do not connect a person** until S-01 is closed by an interlock, a qualified review and measured leakage.
