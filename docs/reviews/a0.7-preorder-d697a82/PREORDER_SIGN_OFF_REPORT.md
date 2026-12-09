# Neuronic A0.7 pre-order sign-off report (d697a82)

Lead adjudicator: Claude (Opus 5.5), lead session. Date: 2026-12-09.
Scope: the read-only, zero-trust pre-order review defined in `docs/A0_7_PREORDER_REVIEW_PROMPT.md`.
Nothing in this folder is committed. No CAD, JSON, BOM, fabrication, validation or run-plan file was edited.

---

## 1. Executive summary

### 1.1 Revision reviewed

| Item | Value |
| --- | --- |
| Commit | `d697a82ece1c3616b0399901e335458a3846b3a7`, branch `a0.7/stackable-ads1299-6` |
| Tracked changes at start and end | None (`git status --short` shows only untracked review folders; see §10) |
| Pre-existing untracked content (not ours, left alone) | `docs/reviews/a0.7-m6-0f33e20/` |
| Run lock | `docs/A0_7_RUN_PLAN.md` lock is **HELD** (heartbeat 2026-12-09T08:07Z). Read only, never taken or altered. |
| Audit copy | A disposable detached worktree at d697a82, deleted at the end. Every KiCad, Gerber and Python check ran there or on scratch copies. |
| Release archives audited | `Neuronic-A0.7-bare-board-review.zip` SHA-256 `6eb0f41ed3c5b82c741f4092ebab3793267334ca8a6a49677e1c173d3fd07f4c`; `Neuronic-A0.7-hand-assembly.zip` SHA-256 `71923eaff48000f8e04084ea7e26a4ea839356135ad75eac10b504cff4f51490` |

### 1.2 Order verdict: **CONDITIONAL GO**

**New findings (this review).** No P0 or P1 survived adjudication. Fourteen P0/P1 claims were raised: two P0 and twelve P1, all from T1, T3 and T5. Every one was re-checked against primary evidence and reclassified. Section 3 gives the reason for each.

What six independent tracks found clean:

- Copper, footprints, pin-1 orientation, IC and diode pinouts, drills, plated slots, mask webs and the Gerber/drill archive. The shipped Gerbers match a fresh export from the saved board (T4 and T1).
- DRC on scratch copies: 0 violations, 0 unconnected items and 0 schematic-parity errors. Four tracks ran it independently.
- The power tree, current budget, PTC fuse, dropout and thermal margins (T2).

What remains is 18 P2 items (build, bring-up, ordering and firmware traps) and 4 grouped P3 items.

**Known physical gates (pre-existing, not new findings).**

- **V-07, plug-grip calipers.** Still open. This is the project's own fabrication hold. `Shop-notes.txt` says "NOT RELEASED FOR ORDER … pending V-07", and `A0_7_STACK_ARCHITECTURE.md` line 1224 says fabrication is NO-GO until it is measured.
- **V-08, ESQ hand-solder coupon.** Open. Blocks the first assembly, not fabrication.
- **V-09, J11 keying.** Open. This review adds that the BOM part is unshrouded (REV-03).
- **V-10, heights and standoff MPN.** Open. Calculated fit is plausible; the MPN is not chosen.

**What the verdict means.** The bare PCB at d697a82 is fit to order once these hold:

1. You close V-07 with calipers and two real plugs at 10.00 mm pitch.
2. You lift the "NOT RELEASED FOR ORDER" hold yourself.
3. The JLCPCB form is filled in exactly as in §7.B.

Nothing found here requires changing copper before the order. One footprint-only improvement is worth deciding now, because it can only be done before ordering: tightening the touch-proof jack retention slots (REV-09, optional).

The P2 items must be closed at their own stage:

- Parts checkout: REV-03, REV-06, REV-07, REV-08.
- Soldering: REV-01, REV-17, V-08.
- First power: REV-16.
- First host connection: REV-02, V-09.

Electrodes stay off people. REV-15 and the AGENTS.md rule both apply.

### 1.3 P0/P1 summary table

**After adjudication there are no P0 and no P1 findings.** This table lists every P0/P1 the tracks raised and where each one ended up.

| Raised | Track (provider) | Claim | Lead result | Final ID and severity | Fix class |
| --- | --- | --- | --- | --- | --- |
| P0 | T1-01 (Codex) | Checked-in P4 firmware rejects the ADS1299-6 | CONFIRMED as fact; firmware snag, not hardware | REV-02 **P2** | [FW ONLY] |
| P0 | T1-02 (Codex) | Polarity-notes swap the base and slot-3 straps | CONFIRMED; documentation only (T4 and T6 found it independently) | REV-01 **P2** | [BOM/ASSEMBLY ONLY] |
| P1 | T1-03 (Codex) | An open REF invalidates every channel | CONFIRMED topology; expected for a buffered REF with no electrode | REV-14 **P2** | [FW/BENCH] |
| P1 | T1-04 (Codex) | BIAS loop stability depends on load and sense mask | R20/C10 equal TI's typical values; BIAS starts off | REV-14 **P2** | [FW/BENCH] |
| P1 | T1-05 (Codex) | Hard faults can back-power or overvoltage AVDD | CONFIRMED topology; multi-fault and human-use qualification | REV-15 **P2** | [FW/BENCH] now; [PCB RESPIN] before human use |
| P1 | T1-06 (Codex) | VCAP1 start-up margin | CONFIRMED requirement; met by a firmware wait | REV-11 **P2** | [FW ONLY] |
| P1 | T3-01 (Codex) | One DRDY cannot prove all frames are aligned | This is TI's documented cascade sync | REV-12 **P2** | [FW/BENCH] |
| P1 | T3-02 (Codex) | Clock gating gives no reset guarantee | Firmware sequencing | REV-11 **P2** | [FW ONLY] |
| P1 | T3-03 (Codex) | Firmware uses one CS and a 27-byte frame | Merged with T1-01 | REV-02 **P2** | [FW ONLY] |
| P1 | T3-04 (Codex) | Three-board clock exceeds characterised load | SiT8008 drives 45 pF with 2.6 ns edges; T4's own estimate is lumped and benign | REV-13 **P2** | [BOM/BENCH] |
| P1 | T5-01 (Codex) | ESQ seating has almost no tolerance reserve | Nominal is mid-window and the worst case is still positive; this is V-08/V-10 | REV-07 **P2** | [BOM/ASSEMBLY ONLY] |
| P1 | T5-02 (Codex) | Corner studs do not guarantee keying before contact | Process gate plus pre-power checks; F1 limits a VBAT short | REV-16 **P2** | [BOM/ASSEMBLY ONLY] |
| P1 | T5-03 (Codex) | Jack-face set-back can stop full plug insertion | This is V-07 | REV-09 **P2** | [BOM/ASSEMBLY]; optional [PCB RESPIN] |
| P1 | T5-04 (Codex) | P1 three-lead fit in the plated slots is unqualified | Drawing shows the slots are oversized, not tight (Appendix A) | REV-09 **P2** | [BOM/ASSEMBLY]; optional [PCB RESPIN] |

### 1.4 Short "Before You Click Order" list

The full list is in §7. The essentials:

1. **V-07.** Calipers on the exact lead you will buy: grip ≤ 9.6 mm. Two plugs must insert and extract side by side at 10.00 mm pitch. If this fails, the answer is NO-GO on this outline.
2. **Jack slots (REV-09).** Decide now whether to shrink them; this is the last cheap moment.
3. **JLCPCB settings:**
   - 4 layers, FR-4, 1.6 mm, stackup **JLC04161H-7628** chosen explicitly. Do not rely on the `.gbrjob`.
   - Outer copper 1 oz, inner 0.5 oz.
   - **Green** solder mask, white silkscreen.
   - **ENIG** finish, not HASL.
   - Vias **tented**, not plugged and not epoxy-filled.
   - Single boards, no panel. Quantity 5.
   - "Confirm production file" = Yes.
   - Size 94 × 100 mm. Correct it if the form reads 100.05 mm.
4. **Parts checkout:**
   - Replace J11 with a shrouded box header (REV-03).
   - Add the missing items: SW1 shunt, JST housings and crimps, AA holder, standoffs and nuts, C15 trim stock, ESQ coupon spares and attrition (REV-06).
   - Use the exact Samtec strings `ESQ-112-13-G-D` and `ESQ-106-13-G-D` (REV-07).
   - Check stock for C9, R99, the P1 jacks and ESQ-112 (REV-08).
5. **Pre-power.** Build from `bom-a07-slot*.csv` and the Assembly-top.pdf red crosses, **not** Polarity-notes §1 (REV-01). Run the V-08 coupon. Ohm-check every rail and J18 pin pair. First power from a current-limited bench supply. No host until A0.7 firmware exists and the J11 harness is keyed.

### 1.5 What cannot be verified from files

The full list is in §8. In short:

- V-07 to V-10.
- The Würth J11 and SW1 drawings. Every track got 403 or Access Denied.
- The Nexperia diode primary datasheets. The onsemi second source was used instead.
- Live distributor stock.
- How JLCPCB's CAM will process the files.
- VCAP1 and VCAP3 behaviour, clock and MISO edges, U11 and BIAS loop margins, CMRR and noise.
- STACK_PG glitch immunity and jack joint strength.
- The real ESP32-P4-WIFI6-DB revision.
- All fault behaviour.
- A0.7 firmware, which does not exist yet.

---

## 2. Method and provenance

### 2.1 Tracks, providers and substitutions

The master brief assigned T1, T3 and T5 to AntiGravity (Claude models) and T2, T4 and T6 to GitHub Copilot. Quota failures forced substitutions. Kamen approved each change during the run.

| Track | Scope | Planned | Attempts that failed | Completed on | Report (verbatim copy in this folder) | SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| T1 | Analog front end, ADS1299-6 pin audit, REF and BIAS | AntiGravity `claude-opus-5-5` | AntiGravity Claude (quota exhausted) | Codex GPT-6.2 Sol | `T1-analog-ads1299-codex.md` | `36808569…cfe1797` |
| T2 | Power tree, supervisors, STACK_PG interlock | Copilot `auto` | Copilot (monthly quota), AntiGravity Gemini 4 Neon (quota) | Native Claude Opus 5.5 | `T2-power-supervisors-claude.md` | `9f58e06d…b5294fc` |
| T3 | SPI, clock, J11 ↔ ESP32-P4-WIFI6-DB, sync | AntiGravity `claude-opus-5-5` | AntiGravity Claude (quota exhausted) | Codex GPT-6.2 Sol | `T3-digital-spi-host-codex.md` | `cc497227…22ce8dc` |
| T4 | PCB copper, footprints, polarity, SI/PI, solderability | Copilot `auto` | Copilot (monthly quota), AntiGravity Gemini 4 Neon (quota) | Native Claude Opus 5.5 | `T4-pcb-footprints-copper-claude.md` | `f79fa910…0a32ff6f`* |
| T5 | Gerbers, drills, slots, JLCPCB DFM, stack mechanics | AntiGravity `claude-sonnet-5-5` | AntiGravity Claude (quota exhausted) | Codex GPT-6.2 Sol | `T5-gerbers-dfm-mechanics-codex.md` | `ba96f3cf…5534054e` |
| T6 | Variant BOMs, MPNs, derating, assembly package, ordering | Copilot `auto` | Copilot (monthly quota), AntiGravity Gemini 4 Neon (quota) | Native Claude Opus 5.5 | `T6-bom-variants-ordering-claude.md` | `eccb8cfd…537a045a4` |

\* Full hashes are in Appendix C. File names carry the provider that actually produced each report, not the planned one.

**Provider mix.** Each provider covered half the tracks, so every domain boundary was crossed by both. Several key facts were found by both providers independently:

- The Polarity-notes strap error: T1 (Codex), T4 and T6 (Claude).
- The job-file stackup conflict: T5 (Codex) and T4 (Claude).
- The J11 keying risk: T3 (Codex), T4 and T6 (Claude).

**Brief hygiene.**

- No track was given the M1–M6 review dispositions, and none was told what earlier reviewers had concluded.
- Every track was told to stay read-only, spawn no sub-agents, and give exact evidence.
- Four tracks noticed that a KiCad session had left the ignored files `~neuronic_a07.kicad_pro.lck` and `neuronic_a07.kicad_prl` in the disposable snapshot. Tracked content stayed clean, with hashes verified by T6 and T5. The snapshot has since been deleted.

### 2.2 What the lead verified directly

Beyond reading the six reports, I checked these myself against primary evidence:

- **Firmware mismatch** [CAD-verified]:
  - `firmware/neuronic_p4/main/app_main.c:549` reads `if (error != ESP_OK || (id & 0x1Fu) != 0x1Eu)`.
  - `neuronic_core.h` has `#define NEURONIC_FRAME_RAW_SIZE 27u`.
- **Strap error** [CAD-verified]: `Polarity-notes.txt` §1 in the hand-assembly zip, compared with:
  - `interface-a07.json` slots (SLOT1 `[R83]` = 01, SLOT2 `[R84]` = 10, SLOT3 `[R83, R84]` = 11);
  - the slot BOMs;
  - the phantom diode list (D7, D8 and D11–D14 do not exist).
- **PCB nets** [CAD-verified], from a read-only pcbnew dump of the snapshot:
  - `REF_FILTERED: C15.1 C9.1 D9.3 R18.2 R98.1 U11.3`
  - `REF_BUF: J19.3 R96.2 R97.1 R98.2 TP7.1`
  - `REF_MOD: C90.1 R97.2 U1.5/7/9/11/13/15`
  - `GPIO2_PG: R85.2 U1.44`
  - `PG_LOCAL: D18.3 R85.1 R87.1 TP8.1 U9.1 U9.6`
  - `STACK_PG: D18.1 J18.8 R92.1 TP9.1 U10.3 U12.1`
  - `Y1_OE: R101.1 U10.1 Y1.1`
  - `ADS_CLK: J18.23 R70.2 R71.1 TP2.1 U1.37`
  - SW1: pad 1 `VBAT_DIODE`, pad 2 `VBAT`
  - CLKSEL: R36 10 k to GND (ALL, FIT), R72 10 k to DVDD (DNP)
  - J11 pins 1–11 as in the J11 contract
- **Board attributes** [CAD-verified]:
  - Only R58, R72 and R98 carry the KiCad DNP attribute. Only H1–H4 and the TPs are excluded from BOM and placement.
  - U10 = TPS3808G33DBVR (1 Y1_OE, 3 STACK_PG, 5/6 DVDD).
  - U12 = TPS3808G01DBVR (1 STACK_PG, 5 VBAT_SENSE, 6 DVDD).
- **Datasheets** [DS-verified, lead-extracted text]:
  - TI SBAS499C:
    - §10.1.4 p.64: "When using multiple devices, the devices can be synchronized with the START signal. The delay from START to the DRDY signal is fixed for a given data rate."
    - §11.1 p.70: "Before device power up, all digital and analog inputs must be low … Issue the reset after tPOR or after the VCAP1 voltage is greater than 1.1 V, whichever time is longer." The same page says VCAP1 charge time is set by the RC time constant on VCAP1.
    - BIAS feedback figures pp.28, 29 and 33 show 1 MΩ and 1.5 nF as the typical BIASINV–BIASOUT values. These equal R20 and C10.
  - SiTime SiT8008B rev 1.08 p.7: "typical rise/fall time is 1 ns for 15 pF output load … slows down to 2.6 ns when the output load increases to 45 pF".
  - TI SBVS050N p.6: MR logic low ≤ 0.3 VDD, logic high ≥ 0.7 VDD, internal pull-up 70–90 kΩ.
- **P1 Technologies drawing 36619-50 rev H** (rendered by the lead):
  - Dummy (retention) contact `.046 [1.2]` × `.02 [0.5]`; signal pin Ø`.06 [1.5]`.
  - `.40 [10.2]` from signal to dummy and `.29 [7.2]` from dummy to face. Dummies `2X .10 [2.5]` either side of the axis.
  - Two-place tolerance ±.01 in; extraction force 2–7 lb; "NOT RECOMMENDED FOR WAVE SOLDERING".
- **Fabrication package** [CAD/Gerber-verified]:
  - `Shop-notes.txt` hold text and stackup.
  - The `.gbrjob` uses KiCad's default stackup (3 × 0.48 mm FR-4, 4 × 0.035 mm copper, `Finish: None`).
  - SHA-256 of both release archives.

### 2.3 Tie-breaker decision

The brief asks for one opposite-provider tie-breaker if two tracks conflict on a *critical* electrical or mechanical point. **None was launched.** Every disagreement was either about severity only, or a matter of fact that I could settle by reading the primary source myself:

- **Strap-notes error.** T1 called it P0; T4 and T6 called it P2. The facts are identical in all three; only the severity differs. Settled by the brief's P0/P2 definitions (§3).
- **Clock load.** T3-04 said P1 and T4-06 said P3. Both modelled roughly 40–56 pF and both recommend a bench scope. The SiT8008 datasheet settles it (REV-13).
- **Jack slots.** T5-04 (Codex) said fit is unqualified and could be tight; T4-03 (Claude) said the slots are far too large. I rendered the P1 drawing: the blade is 1.2 × 0.5 mm in a 4.2 × 2.1 mm slot. T4-03 is right; T5-04's tight-fit risk is dropped (Appendix A).
- **J11 shroud.** T4 and T6 found distributor evidence that 61301421121 is unshrouded. T3 could not fetch the Würth drawing. This is not a conflict, and the primary drawing stays [unverified] (REV-03).

---

## 3. Adjudication notes for each P0/P1 claim

The brief's definitions decide the severity:

- **P0:** will not work, or guaranteed respin or damage.
- **P1:** a marginal design with a realistic chance of breaking bring-up or stacking; strongly fix before ordering.
- **P2:** copper can work, but there is an ordering, soldering, harness or firmware trap.

1. **T1-01 and T3-03 (firmware).** Confirmed in source. The PCB is not at fault, and the firmware is not part of the PCB order. The brief puts "firmware snag" under P2. Bring-up is blocked until A0.7 firmware exists, so this is a mandatory step before connecting the host (REV-02).
2. **T1-02 (strap notes).** Confirmed. Copper, silk, BOMs, placement files and the PDF red crosses are all correct; only the notes and the PDF legend text are wrong. The brief puts "solder something backward" under P2. Mandatory before soldering (REV-01).
3. **T1-03 (open REF).** Confirmed [CAD-verified]: REF_FILTERED has no DC return. That is inherent to a high-impedance buffered REF electrode. A missing REF electrode makes data invalid, not hardware broken, and lead-off detection or firmware flags can catch it. Bench procedure (REV-14).
4. **T1-04 (BIAS loop).** R20 = 1 MΩ and C10 = 1.5 nF are TI's typical values (SBAS499C pp.28, 29, 33). R58 is DNP, so only the base drives the BIAS electrode. AGENTS.md requires BIAS off for first acquisition. T1's phase-margin model uses an ideal amplifier and an assumed 300 pF load, and T1 itself gives it medium confidence. Bench qualification before enabling BIAS (REV-14).
5. **T1-05 (fault back-power and overvoltage).** The topology is confirmed. The fault set needs an IN–OUT short in U2, both series resistors shorted, or a dead expansion module beside a live base. That is human-use fault tolerance, not bring-up. AGENTS.md already keeps electrodes off people on this unqualified assembly. Listed for the respin before human use (REV-15).
6. **T1-06 (VCAP1 timing).** The requirement is confirmed (SBAS499C §11.1 p.70). C24 = 100 µF follows TI's pin table. The cure is a firmware wait derived from a measured VCAP1 crossing (REV-11).
7. **T3-01 (single DRDY).** The architecture is TI's cascaded mode with shared CLK and START. TI states that the START-to-DRDY delay is fixed (SBAS499C §10.1.4 p.64). Not seeing a per-slot fault from the host is a real observability gap. It is not a bring-up failure, and the next respin can close it (REV-12).
8. **T3-02 (clock gating and reset).** A firmware sequencing requirement (REV-11).
9. **T3-04 (clock load).** The SiT8008 datasheet shows its default drive giving 2.6 ns edges at 45 pF (rev 1.08 p.7). With R70 = 100 Ω the edges are a few to about 13 ns against a 488 ns period. The net is electrically short (about 1.8 ns flight), so T4 calls it lumped. A bench scope at slot 3, plus R70/R71 tuning, closes it (REV-13).
10. **T5-01 (ESQ seating).** Three tracks agree the nominal insertion is about 4.81–4.82 mm, inside Samtec's 3.68–6.35 mm window. With every tolerance at its limit, T5 still finds 0.11 mm of insertion reserve and 0.097 mm of fillet clearance, both positive. This sits inside the existing V-08 and V-10 gates and adds a pin-gauge step (REV-07).
11. **T5-02 (mis-stack before stud capture).** The H1 offset blocks a 180° rotation (T4, T5). A one-pitch shift is caught by the studs, with 1.185 mm nominal lead, but fails by 0.037 mm when every tolerance is at its limit. The board already carries the silk legend "STACK ONLY WITH POWER OFF". F1 (0.4 A trip) sits upstream of VBAT. Handle with process and pre-power ohmmeter checks (REV-16).
12. **T5-03 (jack face set-back).** This is the V-07 gate. The nominal face sits 0.5 mm proud of the board edge [CAD + DS-verified]. T5's worst case of 0.2 mm recessed needs both drawing tolerances and the routing tolerance at their limits together (REV-09).
13. **T5-04 (slot fit).** Disproved as a tight-fit risk. The blade is 1.2 × 0.5 mm in a 4.2 × 2.1 mm plated slot, leaving at least 0.8 mm per side. The opposite problem, a loose slot, is T4-03 (REV-09).

---

## 4. Confirmed findings

Each finding gives its source and verification, exact location, primary-source proof, what breaks in real life, and the minimal fix. Evidence tags follow the brief. "Lead" means I verified it myself (§2.2).

### P2: build, bring-up and ordering traps

#### REV-01 [P2] Polarity-notes and the Assembly-top.pdf legend give the wrong slot straps and list diodes that do not exist

- **Source and verification:**
  - T1-02 (Codex, raised as P0), T4-01 and T4-11 (Claude), T6-01 and T6-09.1 (Claude).
  - **CONFIRMED** by the lead [CAD-verified].
- **Location:**
  - `hardware-a0.7/fabrication/A0.7/Neuronic-A0.7-hand-assembly.zip` › `Polarity-notes.txt` §1.
  - The legend on every page (1–15) of `Assembly-top.pdf`.
  - The text is hard-coded in the `POLARITY` string of `hardware-a0.7/tools/export_fab_a07.py`, lines 82–84 and 102 (read, not run).
  - Parts: R83 (1 kΩ, DVDD_3V3 → GPIO3_SLOT → U1.45) and R84 (1 kΩ, DVDD_3V3 → GPIO4_SLOT → U1.46), against R39/R40 10 kΩ pull-downs.
- **Primary-source proof:**
  - The notes say `Slot 1 … FIT R80 (CS1), R83, R84` and `Slot 3 … FIT R82 (CS3), R83. DNP … R84`.
  - Every other source says slot 1 = R83 only and slot 3 = R83 + R84:
    - `interface-a07.json`: SLOT1 `fitted_straps ["R83"]` = 01, SLOT2 `["R84"]` = 10, SLOT3 `["R83","R84"]` = 11;
    - `bom-a07-slot1-base.csv` (`R84 … "SLOT2,SLOT3",DNP`);
    - `pos-a07-slot1.csv` and `pos-a07-slot3.csv`;
    - `design-a07.json:414`;
    - the PCB silk "STRAPS R83 / R84 / R83+R84";
    - the PDF red crosses.
  - SBAS499C §7.5 p.10: VIH ≥ 0.8 DVDD. A fitted strap gives 10/11 = 0.909 DVDD [calculated].
  - The notes also list "D1-D9, D11-D14, D16 BAV199". The board has only D1–D6, D9 and D16 as BAV199.
- **What breaks:**
  - Built from the notes, the base reads slot code **11** on CS1 and slot 3 reads **01** on CS3.
  - The host contract ("slot code == CS slot") rejects even a single 6-channel board, so bring-up stalls.
  - If someone "fixes" the firmware to trust the strap instead, channels 1–6 and 13–18 are silently mislabelled.
  - Nothing is damaged.
- **Minimal fix [BOM / ASSEMBLY ONLY]:**
  - Correct the generator text to:
    - S1 = R80, R83 (DNP R81, R82, R84)
    - S2 = R81, R84 (DNP R80, R82, R83)
    - S3 = R82, R83, R84 (DNP R80, R81)
    - D list: "D1–D6, D9, D16 BAV199 (D9/D16 base only)"
  - Regenerate the zip and manifest through the normal release workflow.
  - Until then, build only from `bom-a07-slot*.csv` and the PDF red crosses. Ohm-check the R80–R84 pattern on each board before fitting J18/J19.

#### REV-02 [P2] The checked-in P4 firmware cannot run any A0.7 build

- **Source and verification:**
  - T1-01 (Codex, raised as P0), T3-03 (Codex, P1), T3-07 (Codex, P2).
  - **CONFIRMED** by the lead [CAD-verified].
- **Location:**
  - `firmware/neuronic_p4/main/app_main.c:549` (`(id & 0x1Fu) != 0x1Eu`).
  - `firmware/neuronic_p4/components/neuronic_core/include/neuronic_core.h` (`NEURONIC_FRAME_RAW_SIZE 27u`).
  - `components/ads1299/ads1299.c`, which drives a single `CONFIG_NEURONIC_GPIO_CS_N`.
  - J11.6/.13/.14 → U4/U7 → J18.13/.14/.15.
- **Primary-source proof:**
  - SBAS499C §9.6.1.1 Table 12 p.45: ID bit 4 = 1, DEV_ID = 11b, NU_CH = 01b for six channels, so `(id & 0x1F) = 0x1D`.
  - SBAS499C §9.4.4.2 p.36: a frame is 24 status bits plus 6 × 24 data bits = **21 bytes**.
  - The firmware expects 0x1E (the 8-channel part) and 27 bytes.
- **What breaks:**
  - Start-up aborts at the ID check on every A0.7 board.
  - Patching only the ID still leaves misframed reads that see only the base.
  - J11.14 was a DRDY2 *output* on A0.6 and is a CS3 *input* on A0.7. Firmware that drives GPIO49 before identifying the board could fight an A0.6 board (T3-07).
- **Minimal fix [FIRMWARE / BENCH WORKAROUND]:** A0.7 firmware with:
  - a masked ID compare (0x1D) that keeps the revision bits;
  - 21-byte reads per slot;
  - CS1/CS2/CS3 sequencing, break-before-make, with ≥ 4 tCLK before CS goes high;
  - a slot-code check on every frame;
  - GPIO49 kept as an input with pull-up until A0.7 is identified;
  - SPI starting at 1 MHz. T3's model gives a ceiling of about 2.45 MHz for three boards (unverified on the bench).

  The PCB order does not depend on this; first host bring-up does.

#### REV-03 [P2] The J11 BOM part is an unshrouded pin header, the documents call it a box header, and pin-2 keying alone does not stop offset mis-mates (sharpens V-09)

- **Source and verification:**
  - T4-04 and T6-04 (Claude), T3 coverage (Codex).
  - **CONFIRMED** documentation conflict [CAD-verified]. The part's shroud status is [unverified]: the Würth PDF returned 403 or Access Denied to three tracks, and RS listing 828-1538 describes 61301421121 as "Unshrouded".
- **Location:**
  - J11 at (137, 96), footprint `Neuronic:PinHeader_2x07_P2.54mm_Vertical_KeyShroud`, BOM MPN `61301421121`.
  - `parts-a07.json:234` ("2x7 shrouded header").
  - `Shop-notes.txt` ("J11 (2x7 box header)").
  - `A0_7_STACK_ARCHITECTURE.md:1226` (the V-09 row already asks for a WR-BHD box header).
- **Proof:** [CAD-verified] pin map: 1 GND, 2 unconnected, 3–5 SPI, 6 CS1, 7 DRDY, 8 RESET, 9 START, 10 PWDN, 11 HOST_3V3, 12 IF_EN, 13 CS2, 14 CS3.
- **What breaks:** On a bare 2×7 header, a blocked cavity 2 does not stop two mis-mates [calculated by T4]:
  - **Socket shifted one row past pin 1.** Host 3.3 V lands on J11.9 (START), SCLK lands on GND, and host GND touches nothing.
  - **Socket shifted one column.** Host 3.3 V lands on J11.12 (IF_EN).

  In both cases the EEG board is powered and referenced through I/O pins.
- **Minimal fix [BOM / ASSEMBLY ONLY]:**
  - Buy a polarised 2×7, 2.54 mm THT box header, for example from the Würth WR-BHD family. Its drawing must confirm the pins suit the 1.10 mm finished holes and the body fits the 8.9 × 25.4 mm F.Fab envelope.
  - Mate it with a keyed IDC socket. Keep the pin-2 post removed and cavity 2 blocked as a second barrier.
  - Make the BOM, `parts-a07.json` and Shop-notes name one MPN.
  - Close V-09 with the real harness before the first host connection.
  - This does not affect the PCB order.

#### REV-04 [P2] Fab-order data conflicts: the job file's stackup and finish disagree with Shop-notes, the finish is undecided, and choosing via plugging would break mask clearance

- **Source and verification:**
  - T5-06 and T5-07 (Codex), T4-10 (Claude), T6-08 (Claude).
  - **CONFIRMED** by the lead [Gerber-verified].
- **Location:** `neuronic_a07-job.gbrjob` (`MaterialStackup`, `"Finish": "None"`) and `Shop-notes.txt` lines 7–10 and 31.
- **Proof:**
  - The job file has 3 × 0.48 mm FR-4 dielectrics and 4 × 0.035 mm copper.
  - The Shop-notes give JLC04161H-7628: 0.21 mm prepreg, 1.065 mm core, 1 oz outer and 0.5 oz inner copper. JLCPCB's stackup tool shows the same: 0.2104 mm prepreg, 1.065 mm core, 0.0152 mm inner copper [DS-verified by T5].
  - The Shop-notes say "Lead-free HASL or ENIG to be agreed".
  - JLCPCB "plugged vias" require ≥ 0.35 mm from other mask openings [DS-verified by T5]. **41** front-side vias are closer than 0.35 mm [Gerber-verified by T5].
- **What breaks:**
  - A CAM operator who trusts the job file builds a different stackup. There are no impedance targets, so the impact is small, but copper weight or price can shift.
  - Selecting "plugged" vias makes the fab alter the mask near 41 vias.
  - HASL on a 0.5 mm-pitch TQFP and a leadless 5032 oscillator raises the rate of bridges and opens in hand assembly.
- **Minimal fix [FAB ORDER OPTION ONLY]:** Enter the order form exactly as in §7.B. Optionally set the KiCad board stackup to match and re-export, through the guarded release workflow only.

#### REV-05 [P2] The KiCad sources carry no slot variants, so any native export builds an "all parts fitted" board

- **Source and verification:**
  - T6-02 (Claude).
  - Lead spot-check **CONFIRMED** [CAD-verified]: only R58, R72 and R98 have the DNP attribute. The variant exists only in the custom `Variant` field and in the repo's slot CSVs.
- **Location:**
  - `neuronic_a07.kicad_pcb` and its schematics.
  - `Neuronic-A0.7-hand-assembly.zip › Assembly-top-kicad-fab.pdf`, a single generic page with no DNP marks.
- **What breaks** if an assembler auto-generates the BOM/CPL from the board file, or someone builds from the KiCad fab PDF:
  - Every slot gets all 155 parts.
  - R80, R81 and R82 tie CS1–CS3 together.
  - Every board reads code 11.
  - Base-only drivers (Y1, U11, U8, U3) fight on the shared nets through 100–200 Ω.
  - Probably not destructive, but expensive rework on the TQFP and ESQ parts.
- **Minimal fix [BOM / ASSEMBLY ONLY]:**
  - Use only `bom-a07-slot*.csv` and `pos-a07-slot*.csv`. Never order PCBA with a BOM/CPL generated from the board file.
  - Watermark or remove `Assembly-top-kicad-fab.pdf`.
  - Optionally add KiCad design variants later.

#### REV-06 [P2] The purchasing BOM leaves out items without which the system cannot be powered, stacked, connected or trimmed

- **Source and verification:**
  - T6-03 and T6-11 (Claude), T2-08 (Claude), T5-05 (Codex).
  - **CONFIRMED** [CAD-verified]. SW1.1 = VBAT_DIODE and SW1.2 = VBAT, so SW1 is a **series** power link (lead-verified nets).
- **Location:** `hardware-a0.7/bom/bom-a07-purchasing.csv`. Its 45 MPN lines are correct sums of placements but include no off-board items or spares.
- **Missing:**
  - A SW1 mate: 2.54 mm shunt or switch lead. With SW1 open, no board ever powers.
  - J12 and J17 mates: JST XHP-2 housings and SXH-001T-P0.6 contacts, plus a crimp tool or pre-crimped leads [DS-verified JST eXH].
  - A 6 × AA holder with leads.
  - A J11 mate and key (see REV-03).
  - M3 male–female hex standoffs (12 mm body), 10 mm feet and M3 nuts (V-10).
  - C15 trim stock: 12, 18 and 22 pF C0G 0805.
  - V-08 coupon spares: one ESQ-112-13-G-D and one ESQ-106-13-G-D.
  - Electrode leads and the ESP32-P4-WIFI6-DB.
  - Attrition: +10 % or at least +2 on 0805 parts, and +1 on each IC.
- **What breaks:** Boards arrive that cannot be switched on, powered, stacked or connected. The V-08 coupon then gets silently skipped.
- **Minimal fix [BOM / ASSEMBLY ONLY]:** Add an off-board, mechanical and spares section with quantities for 6, 12 and 18 channels. §7.C lists the items.

#### REV-07 [P2] Samtec ESQ: ordering traps, lead-wave-only insulator, and a thin seating reserve (inside V-08/V-10)

- **Source and verification:**
  - T6-05 (Claude), T5-01 (Codex, raised as P1), T4-14 (Claude), T2-06 (Claude).
  - **CONFIRMED** [DS-verified, three tracks].
- **Location:**
  - J18 `ESQ-112-13-G-D`, origin (102.5, 143.5).
  - J19 `ESQ-106-13-G-D`, origin (80.0, 122.0).
  - 36 plated 1.02 mm holes on a 2.54 mm grid.
- **Proof** (Samtec F-226 rev 16JUN26):
  - "Lead-Free Solderable: No, Lead Wave only".
  - "Some lengths, styles and options are non-standard, non-returnable".
  - Lead style −13: tail 7.36 mm, body 11.05 mm. Insertion depth 3.68–6.35 mm.
  - ESQ-SDT layout: 1.02 mm hole. Tail 0.64 mm square, diagonal about 0.90 mm.
- **Calculated, with a 12.00 mm gap and 1.60 mm board:**
  - Insertion is about 4.82 mm nominal. At every tolerance limit it is 3.79 mm, a reserve of about 0.11 mm.
  - Clearance between the lower socket and the upper board's bottom fillet is about 0.45 mm nominal. At the limits it is 0.097 mm if the fillet is 0.5 mm.
  - A JLCPCB hole at −0.08 mm finishes at 0.94 mm, leaving about 0.02–0.035 mm over the tail diagonal.
- **What breaks:**
  - A wrong suffix (ESW, −12, −14, −T/−L, −S) gives a stack that does not mate, and it may not be returnable.
  - A hot lead-free iron can deform the insulator, so the posts tilt.
  - A tall bottom fillet or an undersized hole makes the stack bind or contact intermittently.
- **Minimal fix [BOM / ASSEMBLY ONLY]:**
  - Order the exact strings, no substitutes, and buy coupon spares.
  - In V-08, qualify a leaded or low-temperature alloy, iron temperature and dwell, and keep bottom-side fillets ≤ 0.3 mm.
  - Pin-gauge the received bare-board holes at 0.94 mm and dry-stack before soldering.
  - Check continuity per contact on paralleled pins, for example J18.1 and J18.2.
  - Optional [FAB ORDER OPTION ONLY]: add a remark "J18/J19 1.02 mm finished, −0/+0.08".

#### REV-08 [P2] Single-source and low-stock parts on the critical path [unverified live stock]

- **Source and verification:**
  - T6-06 (Claude).
  - Stock data are [unverified]: distributor pages blocked automated fetches, so only search snapshots exist.
- **Parts:**
  - `8R003661901F` (P1 jacks; 8, 14 or 20 needed). Possibly direct from P1 only.
  - `C0805C431F5GACTU` (C9, 430 pF ±1 %). Only the J and K tolerance variants were seen listed. A ±5 % part (±21.5 pF) exceeds the C15 trim reach (T6, [calculated]).
  - `RT0805BRD07127KL` (R99, 0.1 %). About 20 weeks' factory lead time in one snapshot.
  - `ESQ-112-13-G-D` (thin stock). Architecture V-01 records Samtec-direct stock.
- **What breaks:** The order stalls, or an unapproved substitution degrades the trim (C9) or the VBAT trip point (R99: 0.405 V × 137/10 = 5.55 V nominal).
- **Minimal fix [BOM / ASSEMBLY ONLY]:** Confirm live stock at checkout. Pre-approve substitutes:
  - C9: any 430 pF C0G ±1 % 50 V 0805.
  - R99: any 127 kΩ 0.1 % 25 ppm thin-film 0805.
  - P1 jacks: order direct from P1 early.

#### REV-09 [P2] Touch-proof jack mechanics: oversized retention slots, face position tolerance and plug pitch (V-07)

- **Source and verification:**
  - T4-03 (Claude), T5-03 and T5-04 (Codex, raised as P1), T6 coverage.
  - **CONFIRMED** by the lead from P1 drawing 36619-50 rev H [DS-verified] and the footprint [CAD-verified].
- **Location:**
  - Footprint `Neuronic:P1_36619_Touchproof_RA` on J1–J6, J9 and J10. Signal holes at x = 67.026, y = 65…135 in 10.00 mm steps.
  - Retention slots at x = 56.866, ±2.54 mm.
  - Plated slot 4.20 × 2.10 mm, pad 5.0 × 2.9 mm. Signal hole Ø2.10 mm.
  - Board edge at x = 50.0, jack face at x = 49.5.
- **Proof:**
  - From the drawing: dummy (retention) contact 1.2 × 0.5 mm; signal pin Ø1.5 mm; signal-to-dummy 10.2 mm; dummy-to-face 7.2 mm; tolerance ±0.25 mm on two-place inch dimensions.
  - Extraction force 2–7 lbf, about 9–31 N [calculated]. Life 1000+ insertions.
  - The footprint description itself says "Verify sample and finished slot fit before fabrication". No record shows this was done.
- **What breaks:**
  - The 1.2 × 0.5 mm blade sits in a 4.2 × 2.1 mm plated slot with 0.8 mm clearance on each side across and 1.5 mm at each end. A hand-soldered joint there is a partial fillet, so plug-pull loads land mainly on the Ø1.5 mm signal-pin joint.
  - Over many insertions a cracked joint or lifted pad gives intermittent electrode contact: raw-signal artifacts, the worst kind of EEG fault.
  - Separately, at stacked worst-case tolerances the jack face can sit up to 0.2 mm *behind* the board edge, where a plug collar could hit the PCB (T5-03).
  - Adjacent plug grips at 10.00 mm pitch are V-07.
- **Minimal fix:**
  - [BOM / ASSEMBLY ONLY]:
    - Fill both slots with solder from both sides.
    - Add a bead of epoxy or structural hot-melt under each jack body, and strain-relieve the cables.
    - On the first bare boards, solder one jack and pull-test it (about 30 N, 50 cycles).
    - Close V-07 with calipers and two adjacent real plugs.
  - **Optional, decide before ordering [PCB RESPIN REQUIRED]:**
    - Shrink the 16 retention slots to about 2.0 × 1.2 mm finished [calculated]. That leaves about 0.35–0.4 mm per side, which absorbs the ±0.25 mm drawing position tolerance plus about ±0.075 mm fab position error.
    - The pads are isolated with no net, so routing is unaffected. It still needs the guarded footprint workflow and a re-exported release package.
    - This is a judgement call for Kamen, not a blocker.

#### REV-10 [P2] Setting any module's ADS1299 GPIO2 as an output latches the whole stack clock off until a power cycle

- **Source and verification:**
  - T2-01 (Claude).
  - **CONFIRMED** by the lead [CAD-verified nets; DS-verified thresholds].
- **Location:** On every slot, R85 (1 kΩ, PG_LOCAL ↔ GPIO2_PG/U1.44). R87 (10 kΩ, PG_LOCAL → DVDD). D18 (STACK_PG → PG_LOCAL). R92 (10 kΩ STACK_PG pull-up, base). U10.3 MR = STACK_PG. U10.1 RESET = Y1_OE.
- **Proof:**
  - SBVS050N p.6: MR low ≤ 0.3 VDD (0.99 V at 3.3 V), high ≥ 0.7 VDD (2.31 V).
  - [calculated] With GPIO2 driving low, PG_LOCAL ≈ 3.3 × 1/(1 + 10) ≈ 0.30 V. STACK_PG then sits about one BAT54 drop higher, roughly 0.5–0.6 V, well under 0.99 V.
  - U10 holds Y1_OE low, so the clock stops. The ADS1299 needs CLK cycles to decode SPI commands (SBAS499C §9.5.3), so a WREG to restore GPIO2 cannot execute.
- **What breaks:** One wrong GPIO register write on any slot leaves the stack clockless, and only a battery power cycle recovers it. It looks like dead hardware.
- **Minimal fix:**
  - [FIRMWARE / BENCH WORKAROUND]: Never clear GPIOC bit 2. Always write the GPIO register with GPIO1–4 as inputs.
  - Optional [BOM / ASSEMBLY ONLY]: change R85 from 1 kΩ to 47 kΩ (RC0805FR-0747KL is already on the BOM) on every slot. [calculated]:
    - Output-low then gives PG_LOCAL ≈ 3.3 × 47/57 ≈ 2.72 V, so STACK_PG stays above 2.31 V.
    - Read margins at the ADS1299's worst-case ±10 µA input current are about +0.09 V both high and low. Typical leakage is far smaller.
    - Bench-confirm before relying on it.

#### REV-11 [P2] Start-up sequencing must be done by firmware: VCAP1 settling, clock before reset, every CS selected while IF_EN is low, and no pre-reset SPI probe

- **Source and verification:**
  - T1-06 (Codex, P1), T3-02 (Codex, P1), T3-05 (Codex, P2), T2-05 (Claude).
  - **CONFIRMED** by the lead [DS-verified SBAS499C §11.1 p.70].
- **Location:**
  - C24 (100 µF T491B) on VCAP1/U1.28.
  - R30, R130 and R89 (2.7 kΩ CS pull-downs, base) against R86 (47 kΩ up, every slot).
  - R31 and R32 (10 kΩ RESET/PWDN pull-downs, base).
  - R49 (IF_EN pull-down).
- **Proof:**
  - TI: inputs low until the supplies are stable, then the clock, then tPOR (2¹⁸ tCLK = 128 ms) *or* VCAP1 > 1.1 V, whichever is longer, then reset.
  - [calculated by T1] VCAP1 needs about 2.4 s to reach 1.1 V, or about 2.9–3.0 s with +20 % capacitance plus leakage.
  - [calculated by T3] With IF_EN low each CS rests at 0.179 V, so all modules are selected.
- **What breaks:**
  - Resetting or probing too early leaves the configuration undefined.
  - A transaction while IF_EN is low addresses every module, and their DOUT outputs contend through 1 kΩ R54 resistors (about 1.65 mA; not damaging, but the data are corrupt).
- **Minimal fix [FIRMWARE / BENCH WORKAROUND]:**
  1. Drive the host pins first: CS high, SCLK, MOSI and START low, RESET and PWDN low. Only then raise IF_EN.
  2. Confirm the clock at TP2 and STACK_PG at TP9.
  3. Wait at least the measured worst-slot VCAP1 time; budget 3 s or more until it is measured.
  4. Pulse RESET.
  5. SDATAC, then read the ID, then configure each slot.
  6. Re-initialise the whole epoch after any fault.

#### REV-12 [P2] Stack synchronisation relies on shared START and CLK with only the base DRDY; per-slot faults are invisible to the host

- **Source and verification:**
  - T3-01 (Codex, P1), T2-05 (Claude).
  - **CONFIRMED** as an observability gap [CAD-verified: DRDY reaches J11 from the base only, J18 has no DRDY]. The architecture itself is TI's documented cascade mode [DS-verified SBAS499C §10.1.4 p.64].
- **What breaks:** A late, stale or reset expansion module can return a plausible frame under the base timestamp. Status prefix and slot bits can still look valid.
- **Minimal fix:**
  - [FIRMWARE / BENCH WORKAROUND]:
    - Scope all three TP3 (DRDY) against START at 250, 500 and 1000 SPS.
    - Set the read guard from the measured skew.
    - Keep other SPI traffic out of the DRDY window.
    - Invalidate an epoch on any status, slot or MARK anomaly.
  - Next respin [PCB RESPIN REQUIRED]: per-slot DRDY or a latched fault line, and STACK_PG, routed to the host.

#### REV-13 [P2] The shared ADS_CLK across three boards needs scope qualification

- **Source and verification:**
  - T3-04 (Codex, P1), T4-06 (Claude, P3), T2-03 (Claude, P3).
  - **CONFIRMED** as a bench item [DS-verified SiT8008B rev 1.08 p.7; CAD-verified net].
- **Location:** Y1.3 → R70 (100 Ω) → ADS_CLK (about 91 mm of copper per board) → U1.37, J18.23, TP2, plus R71 (100 kΩ to GND, base only). Expansion boards carry dead stubs, because Y1, R70 and R71 are DNP there.
- **Proof:**
  - The SiT8008 default drive gives 2.6 ns typical edges into 45 pF.
  - The tracks estimate 40–56 pF of load, so with 100 Ω the edges are about 5–13 ns against a 488 ns period, and the 1.8 ns flight time makes the net lumped [calculated].
  - R71 alone discharges the stalled line slowly, in about 9 µs.
- **What breaks:** An unlikely double-clock on a non-monotonic edge at slot 3, or a slow, undefined clock level while Y1 is gated.
- **Minimal fix [BOM / ASSEMBLY ONLY]:**
  - Scope U1.37 on slot 3 with 1, 2 and 3 boards fitted, including OE cycling.
  - Edges must be monotonic, overshoot below DVDD + 0.3 V, and duty within SBAS499C limits.
  - If not, tune R70 (33–100 Ω) or R71 (10–47 kΩ).

#### REV-14 [P2] Analog bring-up preconditions: a floating REF with J9 open, BIAS loop margin, C15 trim and the REF bypass

- **Source and verification:**
  - T1-03 (Codex, P1), T1-04 (Codex, P1), T1-07 (Codex, P2).
  - **CONFIRMED** [CAD-verified by the lead: REF_FILTERED = C15, C9, D9.3, R18, R98 (DNP), U11.3, with no DC return]. R20 and C10 equal TI's typical values [DS-verified SBAS499C pp.28, 29, 33].
- **What breaks:**
  - With no REF electrode, or BIAS off and no defined common mode, U11 can drift toward a rail and push all 6, 12 or 18 channels out of range together.
  - An internal test signal does not prove the electrode path.
  - BIAS loop margin depends on how many sense inputs are selected and on the load (T1's model gives margin from −9° to −32°, a medium-confidence estimate). Fitting R58 on expansion boards raises the loop gain about three-fold.
  - C15 matching sets the REF and channel time constants, and so the CMRR: about 77 dB at 50 Hz nominal [calculated by T1].
- **Minimal fix [FIRMWARE / BENCH WORKAROUND]:**
  - Follow the AGENTS.md order: BIAS and lead-off off, and a defined, quiet, current-limited dummy common-mode source.
  - Flag REF as invalid when it is open.
  - Before enabling base BIAS, measure the loop with few sense paths and sweep the dummy load.
  - Leave R58 DNP.
  - Trim C15 against representative electrode impedances.
  - Isolate U11 before using the R98 bypass.

#### REV-15 [P2] Fault tolerance is not qualified for human use

- **Source and verification:**
  - T1-05 (Codex, P1), T1-08 (Codex), T3-08 (Codex), T2-04 (Claude).
  - **CONFIRMED** topology [CAD-verified]: D19 is AVDD → VBAT, R97 runs from REF_BUF on every slot, R96 is base-only, and MARK enters through R75, U8 and D16.
- **What breaks under faults:**
  - An IN–OUT short in U2 puts VBAT (up to 10.2 V) on AVDD (5.5 V absolute maximum).
  - A dead expansion beside a live base takes REF_BUF current through R97: about 0.25 mA, or about 4 mA if R97 is shorted.
  - D17 and D19 clamp at roughly 0.35–0.47 V, above some "+0.3 V" absolute-maximum lines (T2-04).
  - A powered J17 marker source back-feeds DVDD (T3-08).
- **Minimal fix:**
  - [FIRMWARE / BENCH WORKAROUND]: Fault-test only with isolated, current-limited dummy sources and no person connected. Invalidate data on any rail fault. Use a passive contact only on J17.
  - Before any human use [PCB RESPIN REQUIRED]: independent AVDD over-voltage interruption, REF isolation for unpowered modules, and a qualified marker input. AGENTS.md already forbids electrodes on people on this unqualified assembly.

#### REV-16 [P2] Mis-stacking or J18 solder bridges can short supply rails to ground; check before every first power

- **Source and verification:**
  - T5-02 (Codex, P1), T2-06 (Claude), T5-05 (Codex), T4 coverage (H1 offset).
  - **CONFIRMED** [CAD-verified J18 map; calculated geometry].
- **Location:**
  - J18.1/2 VBAT sit next to J18.3/4 GND, and J18.5/6 DVDD sit next to GND pins.
  - The VBAT trunk on In2 is only 0.25 mm wide (T2-06).
  - H1 is offset 2.0 mm.
- **Proof:**
  - A one-pitch +X shift aligns J18.1 VBAT with J18.3 GND (T5).
  - The stud lead is 1.185 mm nominal but −0.037 mm when every tolerance is at its limit [calculated by T5].
  - F1 (MF-MSMF020: 0.2 A hold, 0.4 A trip) sits upstream of VBAT [DS-verified Bourns].
- **What breaks:** A powered partial engagement or a bridge shorts VBAT or DVDD. F1 and the LDO current limits make damage unlikely, but a bridge can also silently defeat the interlock (T2-06).
- **Minimal fix [BOM / ASSEMBLY ONLY]:**
  - Stack with power off only, as the silk says.
  - Lock the real standoff MPN (V-10).
  - Run the ohmmeter checks in §7.E on each module and on the stack before closing SW1.
  - First power from a current-limited bench supply.

#### REV-17 [P2] Same-footprint swap traps with no silkscreen reference designators

- **Source and verification:**
  - T4-02 and T6-07 (Claude).
  - **CONFIRMED** [CAD-verified: U10 G33 and U12 G01 are both SOT-23-6, base-only, 6.4 mm apart]. Only 27 of 167 footprints print a reference on silk.
- **What breaks:**
  - A G33 fitted at U12 sees VBAT_SENSE at about 0.66 V, below its 3.07 V threshold, so STACK_PG stays low and the clock never starts.
  - A G01 fitted at U10 silently removes DVDD supervision.
  - A BAT54 in a BAV199 position loses the upper clamp and adds Schottky leakage on an EEG input.
  - A 1 % 100 k in an R1–R12 position degrades matching.
- **Minimal fix [BOM / ASSEMBLY ONLY]:**
  - Place against `Assembly-top.pdf` and read the package markings.
  - Keep reels labelled. Keep the 0.1 % and 1 % 100 k parts separate, and consider renaming the value to `100k 0.1%`.
  - A second person checks U10 and U12.
  - Next respin: add silk reference designators.

#### REV-18 [P2] The CLKSEL fallback procedure omits removing R36

- **Source and verification:**
  - T3-06 (Codex).
  - **CONFIRMED** nets [CAD-verified by the lead]: R36 is 10 k to GND (ALL, FIT) and R72 is 10 k to DVDD (DNP).
- **What breaks:** Fitting R72 alone gives CLKSEL = 1.65 V. That is between VIL (0.66 V) and VIH (2.64 V) per SBAS499C §7.5, so the clock source is undefined.
- **Minimal fix [BOM / ASSEMBLY ONLY]:** Write the bench fallback as: remove R36, fit R72, remove Y1/R70, and use it on a single isolated board only.

### P3: minor items, documentation drift and nice-to-haves

#### REV-19 [P3] Hand-assembly process gaps

- **Sources:** T6-08 and T4-08 (Claude, P3), T4-09 (Claude, P3).
- **The gaps:**
  - No ESD or MSL text. The ADS1299-6PAG is MSL3 (168 h) with HBM ±1000 V and CDM ±500 V [DS-verified SBAS499C].
  - The U1 land has only 0.30 mm of toe.
  - F1 uses a generic 1812 land, not Bourns Style 2 (1.68 × 2.95 mm). Bourns says "hand soldering is not recommended".
- **Fix [BOM / ASSEMBLY ONLY]:** Add an ESD and MSL line to the notes (bake per J-STD-033 if the bag has been open more than 168 h). Use hot air or a hotplate for F1. Drag-solder U1 with plenty of flux and inspect under magnification. Choose ENIG (§7.B).

#### REV-20 [P3] Layout notes on signal and power integrity

- **Sources:** T4-05, T4-07, T4-12 and T4-13 (Claude), T5-08 (Codex).
- **The notes:**
  - B.Cu signals run over the In2 routing channel, and STACK_PG has no capacitor. The calculated crosstalk margin is about 20× (T4-05).
  - VCAP1 and VCAP2 pads sit 0.22–0.28 mm from SPI_MOSI and RESET.
  - In1 has voids along the J18/J19 pin fields.
  - A few acute-angle joins.
  - 28 legend strokes are under 0.15 mm from mask openings, for example near J10 and the TPs.
- **Fix:** None needed for the order; check JLC's processed legend. Next respin [PCB RESPIN REQUIRED, optional]:
  - add 100 pF–1 nF on STACK_PG at U10.3;
  - space SPI at least 0.5 mm from the VCAP pads;
  - give the In1 GND pins at J18/J19 solid connections.

#### REV-21 [P3] Power-tree minor items

- **Sources:** T2-02, T2-04, T2-07 and T2-08 (Claude), T1-09 (Codex, raised as P2).
- **The items:**
  - U12 SENSE has no bypass capacitor.
  - TPS7A24 line-transient shutdown on a fast VBAT step.
  - The U3 alternate cites an uncommitted PROCUREMENT note. NCP730ASN330T1G is pin- and stability-compatible [DS-verified onsemi NCP730 Rev 7].
  - DVDD has no 10 µF bulk capacitor at U1, and the charge-pump branch differs from TI's layout guidance.
- **Why T1-09 is P3:** no failure mechanism was shown, and a same-footprint bulk change is possible. T2 independently verified the power budget at 41.5, 69.1 and 97.0 mA for 1, 2 and 3 boards, with F1, thermal and dropout margins closing.
- **Fix:** Bench measurement first. Add parts on the next respin only if a measurement calls for them.

#### REV-22 [P3] Documentation and data drift

- **Sources:** T6-09 items 2–10, T6-10, T4-15 and T2-08 (Claude).
- **The items:**
  - Polarity-notes points to an "F.Fab pin-1 dot", but F.Fab is not printed.
  - The PDF footer refers to a FIT/DNP sheet that is not in the zip.
  - The `parts-a07.json` datasheet URLs for C15 and R30/R89/R130 point at the wrong MPNs.
  - `mechanics-a07.json` says the mounting holes are plated. The CAD and Shop-notes say NPTH, and the CAD is right.
  - `manifest.json source_sha256` does not cover the bom, pos or interface files.
  - The Y1 footprint description cites rev 1.11 p.8.
  - R96 (1206) would run at about 88 % of its rating into a short.
  - The "163 parts" count is 155 BOM references plus 8 test pads. Actual placements are 149, 77 and 78 per slot.
- **Fix [BOM / ASSEMBLY ONLY]:** Correct the text and JSON in a normal change, not part of this audit.

---

## 5. Cross-track interactions

These came out of combining tracks; no single track saw them alone.

1. **The GPIO2 lockout × firmware × diagnosability** (T2-01 × T1-01/T3-03 × T2-05/T3-02).
   - The new A0.7 firmware has to be written anyway (REV-02).
   - The first wrong GPIO register write on any slot kills the clock for the whole stack (REV-10).
   - The host has no way to see STACK_PG (REV-12).
   - So a single firmware bug presents as "dead hardware". Write the GPIO-register guard into the first A0.7 firmware, and have bring-up scripts check TP8 and TP9 (PG and SPG) first.
2. **Power-up × CS straps × variants** (T2 × T3-05 × T6-01/T6-02).
   - With IF_EN low every fitted CS sits at 0.18 V, so every module is selected (REV-11).
   - If the assembler follows the wrong strap notes (REV-01), or fits all parts (REV-05), several boards share a CS and slot codes collide.
   - Sequence the host pins before IF_EN, and verify straps and CS links with an ohmmeter before J18/J19 go on.
3. **Clock load × clock gating × hold-low** (T3-04 × T4-06 × T2-03 × T2-01).
   - When U10 gates Y1, ADS_CLK decays through R71 alone (100 kΩ, about 9 µs) across about 56 pF.
   - A slow edge at the moment of gating is exactly when a double-clock could hit an expansion module.
   - Scope the gating transition at slot 3 (REV-13), not just steady-state clocking.
4. **ESQ seating × hole tolerance × hand soldering × J18 bridges** (T5-01 × T4-14 × T6-05 × T2-06).
   - These form one physical process window: holes at 0.94 mm minimum, a lead-wave-only insulator, ≤ 0.5 mm fillets (0.097 mm worst-case clearance), and VBAT and DVDD pins next to GND.
   - Run the V-08 coupon as one combined test (§7.D): pin gauge, alloy, dwell, fillet height, then per-pin continuity and a short check.
5. **REF back-power × no DVDD monitoring on expansions** (T1-05 × T2-05).
   - An expansion module whose U2 has failed shows nothing on the host side, while its ADS1299 inputs are fed by REF_BUF through R97.
   - At bring-up, measure TP-level AVDD and DVDD on *every* slot rather than inferring them from the base.
6. **Jack mechanics** (T4-03 × T5-03 × T5-04 × V-07).
   - Retention, face position and plug pitch are a single bench session with real jacks and real leads (REV-09).
   - Do it before the order if the slot change is under consideration.
7. **J11 shroud × keying × the A0.6/A0.7 pin-14 change** (T4-04/T6-04 × V-09 × T3-07).
   - A bare header allows offset mis-mates (REV-03).
   - Pin 14 changed direction between revisions (REV-02).
   - Box header, keyed socket and firmware that starts GPIO49 as an input together close both.
8. **Same-package swaps × an interlock with no diagnostics** (T4-02 × T2-05).
   - Swapping U10 and U12 gives a stack with no clock and no host-side clue.
   - The pre-power marking check (REV-17) and a TP9 measurement at first power catch it in minutes.

---

## 6. Known physical gates (pre-existing)

| Gate | Definition (architecture lines 1224–1227) | This review's addition | What it blocks |
| --- | --- | --- | --- |
| V-07 | Widest plug grip ≤ 9.6 mm; two adjacent plugs at 10 mm pitch | Also check full seating with the face up to 0.2 mm recessed (T5-03), and a retention pull test (T4-03) | **Fabrication order** (project rule; Shop-notes hold) |
| V-08 | ESQ hand-solder coupon on a spare bare board | Add a 0.94 mm pin gauge, bottom fillet ≤ 0.3 mm, per-contact continuity on paralleled pins, and a J18 adjacent-pin short check (REV-07, REV-16) | First real assembly |
| V-09 | J11 harness keying | The BOM part 61301421121 appears to be **unshrouded**; buy a box header (REV-03) | First host connection; buying J11's mate |
| V-10 | M3 male–female standoffs: 12 mm body, 10 mm feet, 5.5 mm across flats, 6 mm stud, ±0.1 mm | Calculated fit is plausible: ESQ insertion about 4.8 mm, jack-to-jack clearance about 2.4 mm (T4, T5, T6). T5-05: watch the shoulder-root fit in the 3.2 mm NPTH | Stacking |

---

## 7. Before You Click Order: full checklist

### A. Before clicking "order" on the bare PCB

- [ ] **V-07 closed.**
  - Calipers on the exact 1.5 mm touch-proof lead you will buy: grip ≤ 9.6 mm, and note the length.
  - Two plugs side by side at 10.00 mm pitch insert and extract freely.
  - If it fails, the answer is **NO-GO**: the jack pitch needs a respin.
- [ ] **REV-09 decision.** Keep the 4.2 × 2.1 mm retention slots (and mitigate with solder fill and adhesive), or shrink them to about 2.0 × 1.2 mm through the guarded footprint workflow, re-export and re-review the CAM. Decide now; it cannot change after ordering.
- [ ] **Lift the hold.** You explicitly lift the "NOT RELEASED FOR ORDER" hold in `Shop-notes.txt` (owner decision).

### B. JLCPCB order form for the bare PCB

Upload `Neuronic-A0.7-bare-board-review.zip`, SHA-256 `6eb0f41e…3fd07f4c`. Never upload the `.kicad_pcb`.

| Field | Setting | Why |
| --- | --- | --- |
| Base material | FR-4 | |
| Layers | 4 | |
| Dimensions | **94 × 100 mm**. If the form auto-reads 94.05 × 100.05, correct it to 100.00 | The outline centreline is exactly 94.00 × 100.00 mm; the 0.05 mm stroke inflates the job size (T5-06) |
| PCB quantity | 5 (the minimum) | 3 for an 18-channel stack, 1 for the V-08 coupon and alignment gauge, 1 spare |
| Delivery format | Single PCB (no panel) | |
| PCB thickness | 1.6 mm | |
| Layer stackup | **JLC04161H-7628**, selected explicitly | The `.gbrjob` has KiCad's generic 0.48/0.48/0.48 stack (REV-04) |
| Outer copper weight | 1 oz | |
| Inner copper weight | 0.5 oz | |
| Via covering | **Tented** (not "plugged" and not "epoxy filled") | 41 vias sit under 0.35 mm from mask openings (REV-04) |
| Solder mask colour | **Green** | Best mask-dam capability (0.10 mm); U1 webs are 0.20 mm |
| Silkscreen | White | |
| Surface finish | **ENIG** (not lead-free HASL) | Flat pads for the 0.5 mm-pitch TQFP-64, the leadless SiT8008 5032 and the ESQ/jack barrels |
| Minimum via | 0.3 mm drill / 0.6 mm pad (as detected) | |
| Outline tolerance | Regular ±0.2 mm is acceptable. Choose precision ±0.1 mm only if V-07 shows a tight collar | Jack face is nominally 0.5 mm proud (REV-09) |
| Order-number marking | "Remove order number", or accept the default and check it is not on a pad or under a connector | The top legend is crowded |
| Electrical test | Flying-probe full test | |
| Gold fingers, castellated holes, edge plating | No | |
| Confirm production file | **Yes** | Then check the processed files: 16 plated G85 slots kept as slots (not round holes) at J1–J6/J9/J10; J18/J19 1.02 mm PTH; H1–H4 3.20 mm NPTH (H1 offset); U1 mask webs; legend near J10 and the TPs |
| Remark | "4-layer JLC04161H-7628, ENIG, tented vias. Drill sizes are finished. Plated slots J1–J6/J9/J10 must stay plated oval slots." | |
| PCBA | **Do not** order assembly with a BOM/CPL generated from the board file (REV-05) | |

### C. Parts checkout (Mouser, DigiKey, Samtec, P1)

- [ ] **Quantities.** Use the `bom-a07-purchasing.csv` columns for 6, 12 or 18 channels. Add +10 % (at least +2) on 0805 parts and +1 on each IC.
- [ ] **Samtec.** Exactly `ESQ-112-13-G-D` and `ESQ-106-13-G-D`: −13 lead style, −G gold, −D double row. No ESW, −12, −14, −T, −L or −S. Buy **one spare of each** for the V-08 coupon. These parts may be non-returnable; Samtec direct if distributors show 0 stock.
- [ ] **TI parts, exact:**
  - ADS1299-6PAG. Not ADS1299PAG (8-channel) or -4.
  - Both TPS3808G33DBVR (U10) **and** TPS3808G01DBVR (U12). Do not mix them up.
  - TPS3702CX50DDCR.
  - TPS7A2450DBVR (U2, every slot) and TPS7A2433DBVR (U3, base). If U3 is substituted, NCP730ASN330T1G is pin-compatible.
  - TXU0304PWR × 3, OPA376AIDBVR, SN74LVC1G17DBVR.
- [ ] **SiTime.** `SIT8008BI-33-33E-2.048000`: 5032, ±50 ppm, 3.3 V, OE on pin 1.
- [ ] **P1 Technologies.** `8R003661901F` × 8, 14 or 20, plus spares. Verify the −901F suffix. Order direct if it is not listed.
- [ ] **J11.** Replace `61301421121` with a polarised 2×7 2.54 mm **box header** whose drawing fits 1.10 mm holes. Add a keyed 2×7 IDC socket and ribbon (REV-03).
- [ ] **Off-board items** (REV-06):
  - 2.54 mm shunt or switch lead for SW1.
  - 2 × JST XHP-2 housings and SXH-001T-P0.6 contacts, with a crimp tool or pre-crimped leads.
  - A 6 × AA holder with leads.
  - M3 male–female hex standoffs: 12 mm body × 4 per gap, 10 mm feet × 4, M3 nuts × 4. Record the MPN (V-10).
  - C15 trim stock: 12, 18 and 22 pF C0G 0805.
  - Electrode leads for bench dummy use only.
- [ ] **Stock check** (REV-08): C9 `C0805C431F5GACTU` (±1 %; do not accept J or K), R99 `RT0805BRD07127KL`, ESQ-112. Pre-approve the substitutes listed in REV-08.
- [ ] **Do not take the BOM's J11 line literally**, and do not buy anything from a KiCad-generated BOM (REV-05).

### D. Before soldering

- [ ] Build from `bom-a07-slot*.csv` and the Assembly-top.pdf **red crosses**. **Ignore Polarity-notes §1 and the PDF legend line** (REV-01):
  - S1 = R80 + R83
  - S2 = R81 + R84
  - S3 = R82 + R83 + R84
- [ ] **V-08 coupon** on a spare bare board:
  - 0.94 mm pin gauge in the J18/J19 holes;
  - alloy, iron temperature and dwell (the parts are lead-wave-only);
  - bottom fillet ≤ 0.3 mm;
  - insulator condition and tail alignment;
  - per-contact continuity after 5 mate cycles.
- [ ] **Incoming bare-board inspection:** U1 mask webs, plated jack slots, hole sizes and the processed legend.
- [ ] **ESD control:** wrist strap and grounded mat. Bake the ADS1299 tray per J-STD-033 if the bag has been open more than 168 h.
- [ ] **Markings:** read U10 and U12 markings and the SOT-23 diode markings against the drawing before placing them (REV-17).
- [ ] **Fit order:** F1 by hot air or hotplate (not iron). Jacks: fill the slots and add an adhesive bead (REV-09). J18/J19 last.

### E. Before first power (each module, then each stack)

- [ ] **Visual check:** all four sides of U1 under magnification. C24 pad 1 = + (VCAP1). D10 band = cathode. D18 orientation. Y1 pin-1 bar.
- [ ] **Straps:** R83/R84 pattern per slot by ohmmeter, and exactly one of R80/R81/R82.
- [ ] **Ohmmeter, unpowered:**
  - VBAT–GND, DVDD–GND, AVDD–GND, VREFP–GND: no shorts.
  - J18.1/2 ↔ J18.3/4 and J18.5/6 ↔ neighbouring GND pins: open.
  - Repeat on the assembled stack, stacked with power off.
- [ ] **First power, current-limited bench supply** (for example 9 V with a 100–150 mA limit), not batteries. SW1 shunt fitted. Expect about 41.5, 69.1 and 97.0 mA for 1, 2 and 3 boards (T2, [calculated]).
- [ ] **Measure:**
  - AVDD 5.0 V and DVDD 3.3 V on **every** slot;
  - TP8 PG high on every slot;
  - TP9 SPG high;
  - TP2 CLK at 2.048 MHz;
  - VCAP1 rising past 1.1 V (record the time on the slowest board).
- [ ] **Clock at slot 3:** scope U1.37 with the full stack, including Y1 OE gating (REV-13).
- [ ] **No J11 host connection** until the A0.7 firmware (REV-02) and the keyed, continuity-checked harness (V-09, REV-03) are ready.
- [ ] **No electrodes on any person.** Dummy sources only, with BIAS and lead-off off for first acquisition (REV-14, REV-15).

---

## 8. What cannot be verified from files alone

Everything here is [pending] until physical parts, bench work or live supplier data exist.

1. **The four gates.** V-07 plug grip and adjacent-plug fit. V-08 ESQ hand-solder survival, alignment and continuity. V-09 harness keying. V-10 standoff MPN and real heights.
2. **Würth drawings for J11 (61301421121) and SW1 (61300211121).** Every track got 403 or Access Denied. The shroud status rests on distributor listings only.
3. **Nexperia primary datasheets for BAV199 and BAT54.** 403 again. Pinouts were confirmed from the onsemi and NXP-2001 second sources; the exact Nexperia limits are unverified.
4. **Live stock, lead times and prices** at Mouser, DigiKey, Samtec and P1. Pages blocked automated fetches; search snapshots only.
5. **How JLCPCB's CAM treats the job.** Stackup interpretation, order-number placement, plated-slot reproduction, real hole tolerance, and the size read at the 100 mm price boundary.
6. **Real jack retention-joint strength**, and plug seating with a recessed face.
7. **ADS1299 behaviour:** VCAP1 charge time, the VCAP3 voltage (the 6.9 V figure is TI E2E user data, not a TI specification), C24 leakage, VREFP settling, and D17/D19 clamp sharing on shutdown.
8. **Signal integrity:** clock edge quality and duty at slot 3, MISO timing and the real SCLK ceiling (modelled at about 2.45 MHz for three boards; start at 1 MHz), STACK_PG glitch immunity, and inter-slot DRDY skew.
9. **Analog performance:** U11 phase margin with real parasitics, BIAS loop margin, CMRR with mismatched electrodes, the noise floor, and cross-slot REF artifacts.
10. **Interlock timing:** D18 cold-temperature margin, and whether short faults are detected.
11. **Host board:** the actual ESP32-P4-WIFI6-DB revision versus the V1.0 schematic, and the ROM and bootloader pin activity on GPIO20–23, 28–33 and 49.
12. **Fault behaviour:** reverse currents, partial power, clamp-current sharing and transients.
13. **A0.7 firmware:** it does not exist yet (REV-02).

---

## 9. Appendices

### Appendix A: false positives and dropped or downgraded claims

| Claim | Source | Why dropped or changed |
| --- | --- | --- |
| P1 slots may be too tight for the three-lead jack | T5-04 (Codex) | **Dropped as a tight-fit risk.** The P1 36619-50 rev H drawing shows a 1.2 × 0.5 mm dummy blade in a 4.2 × 2.1 mm slot, at least 0.8 mm per side. The real issue is looseness (REV-09, from T4-03). |
| The Y1 part number orders the wrong package | Lead's own early suspicion | **Dropped.** In `SIT8008BI-33-33E` the package code "3" means 5.0 × 3.2 mm (SiT8008B rev 1.08 p.13), which matches the 5032 footprint. T3, T4 and T6 confirmed this independently. |
| Firmware and strap notes are P0 | T1-01 and T1-02 (Codex) | **Downgraded to P2.** The facts are confirmed. The brief puts firmware snags and solder-it-wrong traps under P2, and copper is unaffected. Both remain mandatory before their stage. |
| T1-03, T1-04, T1-05, T1-06, T3-01, T3-02, T3-04 and T5-01/02/03 are P1 | T1, T3, T5 (Codex) | **Downgraded to P2.** Reasons per item in §3. Each is a firmware, bench or known-gate item, or follows TI's documented application, rather than a design margin likely to break bring-up. |
| A full-byte ID compare could reject a valid ADS1299-6 | T3-07 (Codex) | **Folded into REV-02 as guidance.** The current code already masks with `0x1F`; the risk applies only to future code that compares against the literal `0x1D`. |
| A battery lead plugged onto SW1 could cause damage | T6 (Claude, self-checked) | **No hazard.** SW1 has no GND pin, and D10 blocks back-feed (T6-11). |
| "No RC stretcher in CAD" versus commit 0f4ab4c's "C-11 U10 MR_N stretcher" | T2 coverage | **Not a defect.** The "stretcher" is U10's internal 12–28 ms reset delay with CT open (architecture §16 C-11 and line 1095). No external RC was ever intended. |
| Crosstalk onto STACK_PG trips U10 MR | T4-05 (Claude, checked by T4) | **Informational P3.** About 0.1 V coupled against a 2.3 V dip needed, a margin of about 20× [calculated]. |
| T1-09 charge-pump and DVDD decoupling differ from TI guidance | T1 (Codex, P2) | **Downgraded to P3** (REV-21). No failure mechanism shown; a same-footprint change is possible after measurement. |
| The "163 parts" checklist premise | Brief | **Premise note.** 155 BOM references + 8 test pads. Placements per slot are 149, 77 and 78 (T6). |
| "D1–D9" in the checklist premise | Brief | **Premise note.** D7 and D8 do not exist (T4, T6). |

### Appendix B: verified clean (high-level)

The track reports hold the full per-item evidence.

- **U1 ADS1299-6PAG.** All 64 pads match the schematic and SBAS499C. Unused IN7/IN8 are tied to AVDD per TI §10.1.1. NC and reserved pins are handled. (T1 independent pin matrix; T4.)
- **Pinouts.** Every IC (U2–U5, U7–U12, Y1), diode (BAV199, BAT54, SS14), C24 tantalum polarity and connector (J1–J6, J9–J12, J17–J19) matches its primary datasheet (T4, T6, T2, T3).
- **Footprints.** All 167 embedded footprints equal their library `.kicad_mod` (T4).
- **DRC** with saved fills and after refill: 0/0/0 (T4, T1, T3, T5).
- **Gerbers and drills.** Regenerated copper, mask, Edge_Cuts and PTH/NPTH files match the archive. All 327 holes match CAD in position, size, type and slot axis. The plated G85 slots are correct. Trace and space, annular rings and mask webs meet JLCPCB rules for 1 oz copper (T4, T5).
- **Manifest and archive hashes** match under the CRLF→LF convention. The zip members are byte-identical to the committed files (T6, T5).
- **Power tree** (T2):
  - Supervisor and regulator pinouts correct.
  - Diode-OR logic margins comfortable.
  - F1 hold current about 2× the 97 mA three-board load.
  - Inrush I²t far below F1's trip.
  - Dropout and thermal margins close.
  - VBAT, AVDD, DVDD, VREFP and VCAP capacitor derating is clean (T6).
- **Slot variant data.** Exactly one driver per shared stack net when built from the CSVs. Every BASE part is FIT on slot 1 and DNP on slots 2–3 (T6).
- **J11 and P4 GPIOs.** The J11 pin map matches the AGENTS.md contract (1 GND, 2 keyed and unwired, 11 HOST_3V3, 12 IF_EN). The assigned P4 GPIOs are free of strapping pins and onboard peripherals on the Waveshare V1.0 schematic (T3).
- **Translators.** TXU0304 directions and OE gating are correct (T3).

### Appendix C: subagent report hashes (SHA-256, verbatim copies in this folder)

```
368085699610774094d66fd585e29bdcf3dc4348d51381fb01d8e7501cfe1797  T1-analog-ads1299-codex.md
9f58e06d5746f6465cb255cbdfa4b45a26fb60a0d461cf37f462f96a3b5294fc  T2-power-supervisors-claude.md
cc4972273a80f5d384a073d9149100d8776d887c50bb4c17ef15d3a0e22ce8dc  T3-digital-spi-host-codex.md
f79fa910fb1c8e97001c6c421b83199f57650c70e0b0bbecda0d04cb0a32ff6f  T4-pcb-footprints-copper-claude.md
ba96f3cf9d12c1574ceda2f02df3c3cfcbdd5f269a3b0cc3c0d8de9d5534054e  T5-gerbers-dfm-mechanics-codex.md
eccb8cfdbaae197aa10bbfd38c6f3f24f340dc3d05dcbd8241b137f537a045a4  T6-bom-variants-ordering-claude.md
```

---

## 10. Close-out

- **Disposable snapshot removed.** The detached worktree at d697a82 held only the ignored KiCad files `neuronic_a07.kicad_prl` and `~neuronic_a07.kicad_pro.lck`, and no tracked changes. It was removed with `git worktree remove --force` and pruned, and no longer appears in `git worktree list`. Scratch track data (scripts, downloaded datasheets, venvs) was deleted from the session scratchpad. Links inside the verbatim track reports that point to scratch paths are therefore dead; the reports themselves are preserved here unchanged.
- **Run lock untouched.** `docs/A0_7_RUN_PLAN.md`: Status HELD, holder = scheduled Gemini resume run, heartbeat 2026-12-09T08:07Z, run state RUNNING. Read only.
- **Final repository state** in `C:/Users/MSI/.t3/worktrees/neuronics-eeg/a07-stack-ads1299-6`, HEAD `d697a82ece1c3616b0399901e335458a3846b3a7`:

```
$ git status --short
?? docs/reviews/a0.7-m6-0f33e20/
?? docs/reviews/a0.7-preorder-d697a82/
$ git diff --stat           (empty: no tracked file modified)
$ git diff --cached --stat  (empty: nothing staged)
```

`docs/reviews/a0.7-m6-0f33e20/` was untracked before this review started and was not touched. The only content this review added is `docs/reviews/a0.7-preorder-d697a82/` (7 files). Nothing was committed or pushed.
