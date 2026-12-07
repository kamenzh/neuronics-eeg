# A0.6 architecture review (b): analog inputs, reference, bias, power, injection model, marker analog side

- Reviewer: independent delegate, Sonnet 5.5 (Claude, effort xhigh), read-only
- Target: `docs/A0_6_ARCHITECTURE.md` at commit `a15266bb1a94e4dac9835adbe952fd498df40de7`, branch `a0.6/dual-ads1299-6`
- Date: 2026-12-06 (UTC)
- Preserved verbatim below. Dispositions are in the architecture record, not here.

---

# Review (b): analog inputs, reference, bias, power, injection model, marker analog side

**Target:** `a0.6/dual-ads1299-6` at `a15266b`, `docs/A0_6_ARCHITECTURE.md` §C, §D and the analog side of §E. I ran no KiCad checks and the A0.6 CAD does not exist yet, so this review covers the document only. I wrote and edited nothing in any worktree; scratch files are in my scratchpad.

**Result:** no blockers and no highs. There are three mediums (CMRR/C9, marker sensor threshold, J17 as an unmodeled path), nine lows, and a list of checked items below. The bias topology, the pins 1–4 tie, the injection numbers and the decoupling are all correct against primary sources.

I confirmed these by reading the PDF pages (SBAS499C, SHA matches). I also ran my own scripts: an independent injection recompute, and your A0.5 CMRR model (`tools/simulate_input.py` logic) extended to N = 12. The A0.5 model reproduced the repo's 63.4 dB and 44.5 dB. TPS7A24, BAV199, SS14 and TXU0304 came from the local Markdown copies. SN74LVC1G17 is not in the local datasheet folder, so I fetched SCES351Y (Oct 2025) from ti.com into my scratchpad.

## Findings

**F-01 — medium. C9 = 240 pF misses the 60 dB goal even at nominal pin capacitance, and the matching is ×11 sensitive to pin capacitance.**
- **Confidence:** high on the arithmetic, medium on the real board.
- **Type:** demonstrated by calculation (the repo's own corner model), plus a plausible risk from pin-capacitance spread.
- **Where:** §C2 and decision C1 (C9 = 240 pF).
- **Source:** TI p.9 Electrical Characteristics lists input capacitance as 20 pF typical, with no min, max or test condition.
- **Mechanism:** the REF node carries C9 plus 12 pin loads, so any per-pin deviation ΔC from 20 pF appears as 11·ΔC of mismatch. A0.5 had a multiplier of 7.
- **Numbers:** CMRR at 60 Hz, initial tolerance corner (0.1 % R, 1 % C), equal sources:

  | Pin C (pF) | 10 | 15 | 20 | 25 | 30 |
  | --- | ---: | ---: | ---: | ---: | ---: |
  | A0.5 (N=8, C9=330) | 44.5 | 49.6 | **63.4** | 49.6 | 44.5 |
  | A0.6, C9=240 | 40.3 | 45.2 | **57.3** | 48.0 | 41.8 |
  | A0.6, C9=250 | 41.0 | 46.5 | **64.2** | 46.4 | 41.0 |
  | A0.6, C9=253 (220+33) | 41.2 | 46.9 | 61.5 | 46.0 | 40.8 |

- **Result:** at 50 Hz, C9 = 240 pF gives 58.9 dB, so it fails the A0.5 60 dB goal at the nominal 20 pF. Only C9 ≈ 250 pF passes, and only if the pin capacitance is within about ±0.25 pF of 20 pF (A0.5's window is ±0.5 pF). Parasitic capacitance on the longer REF net adds to this.
- **Fix:** build C9 as 240 pF plus a 10 pF C0G (250 pF), plus a DNP trim pad. Budget the REF-net parasitic capacitance from the routed layout. Bench-null with a common-mode drive across all 12 channels.
- **What 240 pF does not buy:** the document's "2 % mismatch" is true, but it is not enough for the goal.
- **Settling and DC offset are fine.** The REF-node RC is 200 kΩ × 480 pF = 96 µs (corner 1.66 kHz), against 98 µs on the record side. The 0.72 mV offset bound is correct (12 × 300 pA × 200 kΩ).

**F-02 — medium. The marker front end needs at least 44 µA from the sensor, and the sensor is unspecified.**
- **Confidence:** high on the calculation. **Type:** demonstrated calculation plus missing evidence.
- **Where:** §E, R74 47 kΩ, U8, J17.
- **Source:** SCES351Y §5.5, VT+ = 1.48–1.92 V at 3 V and 2.19–2.74 V at 4.5 V. Interpolated at 3.3 V: VT+ max ≈ 2.08 V, VT− min ≈ 1.01 V.
- **Mechanism:** MARK_IN = I_photo × 47 kΩ, so the output goes high only above 44 µA and drops out below about 21 µA. The maximum high level is about 2.94 V. A plain photodiode gives only nA to a few µA and never triggers. Also, the phototransistor's rise and fall times grow with the 47 kΩ load.
- **Fix:** name the sensor and its photocurrent at the display luminance. Pass criteria on the bench: MARK_IN below 0.5 V on black, above 2.5 V on white, and the measured edge delay recorded.
- **Other points checked as OK:**
  - The ADS1299 VIH is 0.8 × DVDD = 2.64 V, VIL is 0.2 × DVDD, and input leakage is ±10 µA (p.10). Through the 1 kΩ and 100 kΩ divider, the GPIO high level is about 3.16–3.27 V and the low level about 0.11 V, so margins are about 0.5 V.
  - The open-cable case sits at 0.29 V, below VT−.
  - The DBV pinout matches (1 NC, 2 A, 3 GND, 4 Y, 5 VCC).
  - Ioff is ±10 µA at 5.5 V with VCC = 0, and inputs tolerate 5.5 V.
  - With DVDD off there is no backfeed.

**F-03 — medium. J17 pins 1 and 2 are electrode-class external pins missing from the injection and ESD model.**
- **Confidence:** medium. **Type:** plausible risk.
- **Where:** §E circuit (R73, R75), §C4/§D3.
- **Source:** ADS1299 DVDD absolute maximum 3.9 V (p.7); ADS1299 ESD ±1 kV HBM and ±500 V CDM (p.7); SN74LVC1G17 ESD ±2 kV HBM and ±1 kV CDM (§5.2); TPS7A24 VOUT ≤ VIN + 0.3 V (§6.1).
- **Mechanism:** pin 1 reaches DVDD through only 1 kΩ, with no clamp. A 10.2 V source on pin 1 with the board off puts DVDD at 10.2 × 1.02/(1 + 1.02) ≈ 5.15 V, using R51 (1 kΩ) as the only bleed. That is far past both 0.3 V and 3.9 V. Pin 2 reaches U8 through 10 kΩ only. An ESD event on an off-board cable has no protection beyond the parts' own ratings.
- **Fix:** add TVS or ESD diodes (or an RC filter at the connector) on J17 pins 1 and 2, and raise R73. Add pin 1 as a fault case in the injection tool. Keep the existing "no mains-referenced metal" safety note.

**F-04 — low. "Noise per channel unchanged from A0.5" holds only for resistor thermal noise.**
- **Confidence:** medium. **Type:** missing evidence.
- **Where:** §C1 and §C4.
- **Source:** DS p.9, noise table note (1): inputs shorted, "without electrode resistance". The datasheet gives no input current noise.
- **Mechanism:**
  - The REF node now sums current noise from 12 pins instead of 8. If current noise matters at 200 kΩ, per-channel noise rises by up to √(13/9) ≈ 1.2×.
  - Half the resistor noise power is common to every channel (0.362 µV of 0.512 µV rms, 0.5–40 Hz).
  - Coupling through the shared REF node is about 200 kΩ / 1 GΩ = −74 dB per interfering channel, using the ≥1000 MΩ input impedance on p.9. Twelve coherent channels reach −52 dB. A ±1 mV EOG on two channels leaks about 0.4 µV into each other channel.
- **Fix:** bench noise with 200 kΩ + 200 kΩ sources on every input, comparing 1, 6 and 12 channels enabled. Do not claim "unchanged" until then.

**F-05 — low. The BIASINV routing constraint cannot be built as written.**
- **Confidence:** high on the layout inconsistency, medium on pickup. **Type:** plausible risk.
- **Where:** §C3 layout constraint.
- **Source:** the A0.5 stackup (F.Cu, In1.Cu GND, In2.Cu, B.Cu), AGENTS.md ("keep In1.Cu a ground plane without signal tracks"), and DS Figure 38.
- **Mechanism:** "an inner layer with ground above and below" is impossible. In1 is forbidden to signals, and the layer below In2 is B.Cu, not ground. With sensing enabled the node impedance is about 220 kΩ / n (9–18 kΩ), and clock pickup passes to BIASOUT through C10 because the amplifier's 100 kHz GBW cannot cancel 2 MHz.
- **Fix:** place U6 next to U1 with a link of about 20 mm or less. Route it on In2 with a ground pour on B.Cu, or on F.Cu with a guard. The bench check is a scope on BIASOUT with bias on and the clock running.

**F-06 — low. The bias sense set is unspecified, and the PD_BIAS polarity is a firmware trap.**
- **Confidence:** high. **Type:** documentation gap.
- **Where:** §C3 and §F step 6.
- **Source:** DS Figure 38 (p.33), Table 11 (p.44), CONFIG3 text.
- **Mechanism:** the DC loop gain is A ≈ (1 MΩ / 220 kΩ) × n_sensed = 4.55 n. A0.5 with P+N on 8 channels has n = 16 and gain 72.7. Twelve channels with P+N give n = 24 and gain 109, which is the document's 1.5×. Twelve channels P-only give 54.5, which is 0.75× of A0.5. Also, PD_BIAS is active-high (bit shown with an overbar in Table 11): CONFIG3 `0xE8` has the amplifier off, `0xEC` turns it on. Writing "PD_BIAS = 1" to U6 would enable its amplifier instead of powering it down.
- **Fix:** state that U1 gets `0xEC`, U6 stays `0xE8`, and which sense set is the default. Sweep n = 12, 16 and 24 on the bench.

**F-07 — low. The DVDD allowance (14 mA) is exceeded in the worst case, and battery life excludes the host.**
- **Confidence:** medium. **Type:** calculation.
- **Where:** §D2.
- **Mechanism:** worst case is ADCs 1.3, Y1 up to about 4 (the document's own note says up to 4 mA even with OE low), R51 3.4, J17 up to 3.1 ((3.3−0.2)/1 kΩ when the phototransistor saturates), plus 1 mA of other loads. That totals 12–16 mA. The "35 h" figure excludes the P4 branch, but the same pack feeds both (CONTROLLER_AND_ELECTRODES.md, "Power concept").
- **Impact:** negligible for U3 (200 mA rating, about 0.12 W) and the PTC (140 mA hold). It is still a wrong budget line.
- **Fix:** raise the allowance to about 18 mA, and quote system battery life separately.
- **AVDD allowance is fine:** worst case is about 31.0 (bleeds) + 12.4 (ADCs) + 1.1 (bias) ≈ 44.5 mA, against 52 mA.

**F-08 — low. Regulation is lost below about a 6.1 V pack, with no cutoff.**
- **Confidence:** medium. **Type:** calculation.
- **Where:** §D2 and §D5.
- **Source:** TPS7A24 dropout of 110 mV typ at 100 mA (p.6); ADS1299 AVDD minimum 4.75 V (p.8).
- **Mechanism:** 5.0 + 0.11 + 0.066 × 6.5 Ω (PTC) + 0.5 (SS14) + 0.1 ≈ 6.14 V. AVDD falls below 4.75 V at a pack of about 5.9 V. The stated 7.2 V lower bound leaves about 1.0 V of headroom, so it is fine, but a drained alkaline pack (about 1.0 V per cell, or 6 V) is not.
- **Fix:** use the ADS1299 internal supply monitor, which has 2 % reading error (p.10), at start-up and log it.

**F-09 — low. The injection tool cannot be rerun unchanged, and the bleeds share a common-cause failure.**
- **Confidence:** high. **Type:** process gap.
- **Where:** §D3 "rerun in Milestone 2", R50/R52/R53 placement.
- **Mechanism:** `tools/check_contact_faults.py` hard-codes nine paths (`range(1,10)`), the `R{2i-1}` and `J{i}/EEG{i}` naming, `n ∈ [1,9,10]` and two bleeds. It will raise on A0.6 designators (J13–J16 and others). It also excludes an "open common copper/ground" fault.
- **Fix:** rewrite it with n ∈ {1, 7, 13, 14} and three bleeds. Give R50, R52 and R53 each their own AVDD and GND via, as R52 has on A0.5.

**F-10 — low. Citation and labeling errors in §C.**
- **Confidence:** high. **Type:** demonstrated.
- **Where:** decision C1 and §C2.
- **Mechanism:** input capacitance and bias current are on p.9, not p.8 (p.8 is Recommended Operating Conditions). In the PDF the 25 °C ±300 pA value sits in the MAX column (x ≈ 489–505, the same x as the MAX header), and the −40…85 °C row's ±300 pA sits in the TYP column. The document calls it "typical at 25 °C".
- **Impact:** the 0.72 mV bound stays valid. The temperature behavior is typical-only.

**F-11 — low. AVDD1 and AVSS1 star-connection is not stated, and the two charge pumps switch in phase.**
- **Confidence:** low. **Type:** plausible risk.
- **Where:** §D4.
- **Source:** DS §11 (p.70): "star connect AVDD1 to the AVDD pins", with transients at fCLK.
- **Mechanism:** with a shared Y1, both charge pumps switch coherently onto the same AVDD.
- **Fix:** add a layout rule (star AVDD1 and AVSS1 at each package) and an FFT check of the output spectrum.

**F-12 — low (information). Alternatives to the third bleed.**
- **Confidence:** medium. **Type:** trade-off.
- **Where:** §D3, §D2.
- **Source:** TPS7A24 §8.1.4 and Figure 8-1, which recommend a Schottky diode from OUT to IN when "the output is biased when the input supply is not established". The datasheet gives no numeric reverse-current limit.

  | Option | Drain | Noise | Worst V_AVDD |
  | --- | ---: | --- | ---: |
  | Three 499 Ω bleeds (the document) | 30 mA | unchanged | 0.185 V |
  | Two 499 Ω bleeds with 2 × 150 kΩ series per path | 20 mA | ×1.22 (0.627 µV) | 0.246 V |
  | Schottky across U2 (Figure 8-1) | about 0 mA | unchanged | n/a |

- **Notes:** the Schottky option clamps VOUT to VIN + Vf instead of holding AVDD near 0 V. It back-powers the VBAT node and the U3 input, which changes the failure model. I did not verify SS14's forward voltage at 1 mA over temperature.
- **Recommendation:** keep the three bleeds, and record the trade in the document. I found no cheaper passive way to keep single-bleed-open tolerance.

## Independent injection recompute (all numbers [calc])

Conditions: VIN = 0, −2 % series, +2 % bleed, 499 Ω bleeds. G = 13/196 kΩ + 1/978 kΩ = 67.35 µS.

| Case | V_AVDD at 10.2 V | Document |
| --- | ---: | ---: |
| Two bleeds, one open | 0.338 V | 0.338 V (fails) |
| Three bleeds, one open | 0.172 V | 0.172 V |
| Three bleeds, all intact | 0.115 V | 0.116 V |
| Three bleeds, one open, all 14 paths driven, one series resistor shorted | **0.185 V** | not stated |

- The 0.185 V case is the true worst case, using G with the short = 72.45 µS.
- Over every case I enumerated (14 paths × one series short, × any one bleed open, × n ∈ {1, 7, 13, 14}, × 5.1 and 10.2 V), the maximum is 0.185 V with three bleeds, 0.363 V with two, and 0.124 V with four.
- Required B for 0.3 V is 2.22 mS with no fault and 2.39 mS with a short.
- Bleed dissipation worst case is 56 mW at 5.25 V (125 mW rating).
- As a check on the model, A0.5's 0.238 V reproduces exactly.

## Checked and found correct

- **Figure 39 and bias handling** (DS p.34; §10.1.1, p.61).
  - Only BIASINV is joined, and the powered-down device's BIASOUT, BIASREF and BIASIN are unconnected in the figure.
  - Tying U6's BIASIN to GND is allowed ("float or tie to AVSS").
  - Leaving BIASREF unconnected is allowed ("tie to AVSS or float").
  - BIASREF_INT = 1 on the off device is harmless, since its amplifier is off.
  - The 1.5× loop-gain statement is right (F-06).
- **Pins 1–4 to AVDD on the -6** (DS p.6 footnote 2; §10.1.1 "connect directly to AVDD"; Table 11 note 2 on p.44). Pins 1–4 are IN8N, IN8P, IN7N, IN7P, which matches the document. The REF connections to pins 5, 7, 9, 11, 13, 15 are the N inputs and match the pinout (p.6).
- **Injection numbers in §D3:** all three document values recompute exactly.
- **Current budget and dissipation (AVDD):** 2 × 5.57 mA = 11.1 mA (p.11), three bleeds 30.1 mA, total about 42 mA. U2 at 0.27 W with RθJA 167.8 °C/W gives about 46 °C rise, so T_J ≈ 85 °C at 40 °C ambient against a 125 °C limit (TPS7A24 p.5). U3 is 0.097 W.
- **TPS7A24 output capacitance:** AVDD nominal capacitance is 20.8 µF on A0.5 (netlist sum) and 36.9 µF on A0.6. That is inside the 1–100 µF recommended range and the 50 µF effective guideline (§8.1.3).
- **Decoupling** per Figure 77 (p.71) matches, including VCAP1 100 µF, VCAP2 1 µF, VCAP3 1 µF + 0.1 µF, VCAP4 1 µF, VREFP 10 µF + 0.1 µF (A0.5 exceeds this with 2 × 22 µF), and separate VREFP and VCAP nets per device (Figure 25).
- **Power-up flow:** the document follows §11.1 and Table 30 (tPOR = 2^18 tCLK, reset after VCAP1 > 1.1 V).
- **C9 arithmetic:** 250 pF matching, 480 vs 490 pF is 2 %, 270 pF is 4 %.
- **BAV199:** typical leakage 3 pA, maximum 5 nA at 75 V, 25 °C; 2 pF at 0 V. The REF node has one clamp like each channel, so clamp capacitance is matched.
- **AVDD vs DVDD decay at power-off:** AVDD falls faster than DVDD, with a rough estimate of about −0.5 V maximum difference against the −2.1 V recommended floor (p.8). This is an estimate from assumed time constants, not a measurement.
- **SN74LVC1G17** pin map and Ioff claims match SCES351Y.

## What I could not verify here

- **Not measured:** any bench behavior (CMRR, noise, bias stability, VCAP1 start-up).
- **Not available:** the A0.6 netlist, so no tool run on the real design.
- **Out of my scope:** U3's NCV8730 substitute and TXU0304 sequencing beyond one reading of its Ioff statements.
