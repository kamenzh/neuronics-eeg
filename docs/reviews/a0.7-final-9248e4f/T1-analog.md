# T1 · Analog front end

Revision **9248e4ffb870bda6a9f56426a7d55086bb69d47c**, hardware last changed at **0f33e20de443e207c99c01a6e2ce2364d5c5250d**. This is a desk review of two intended modules and a three-module sensitivity check. All measurements in this report refer to a dummy source or fixture. Electrodes stay off people.

## 1. U1 pin audit

[CAD-verified] Exported a new XML netlist from the six schematic sheets with KiCad CLI 10.0.7 in scratch. Compared every netted footprint pad against the XML by reference and pad number. There were 490 records on both sides and zero differences, including intentional singleton NC nets. Mechanical and unassigned pads were excluded from that count. New ERC reported zero errors and warnings under the project severities. The net map below comes from the saved PCB, U1 center (100, 100 mm) and sheet symbols. [DS-verified] TI SBAS499C (Jan 2017) pp. 5–7, 9–11, 61 and 70–71 supply pin names and intended usage. The ordered -6 is exact at DigiKey Excel row 40 and Mouser Excel row 12 [cart-verified]. [ADS1299-x datasheet](https://www.ti.com/lit/ds/symlink/ads1299.pdf)

| Pin | TI name | Saved pad net | Verdict |
| ---: | --- | --- | --- |
| 1 | IN8N | AVDD_5V | Pass, inactive channel tied to AVDD |
| 2 | IN8P | AVDD_5V | Pass, inactive channel tied to AVDD |
| 3 | IN7N | AVDD_5V | Pass, inactive channel tied to AVDD |
| 4 | IN7P | AVDD_5V | Pass, inactive channel tied to AVDD |
| 5 | IN6N | REF_MOD | Pass, shared buffered negative input |
| 6 | IN6P | EEG6 | Pass |
| 7 | IN5N | REF_MOD | Pass |
| 8 | IN5P | EEG5 | Pass |
| 9 | IN4N | REF_MOD | Pass |
| 10 | IN4P | EEG4 | Pass |
| 11 | IN3N | REF_MOD | Pass |
| 12 | IN3P | EEG3 | Pass |
| 13 | IN2N | REF_MOD | Pass |
| 14 | IN2P | EEG2 | Pass |
| 15 | IN1N | REF_MOD | Pass |
| 16 | IN1P | EEG1 | Pass |
| 17 | SRB1 | Isolated pad | Pass, keep switch off |
| 18 | SRB2 | Isolated pad | Pass, keep channels' SRB2 switches off |
| 19 | AVDD | AVDD_5V | Pass, local bypass group |
| 20 | AVSS | GND | Pass |
| 21 | AVDD | AVDD_5V | Pass |
| 22 | AVDD | AVDD_5V | Pass |
| 23 | AVSS | GND | Pass |
| 24 | VREFP | VREFP | Conditional, 2 × 22 µF + 0.1 µF, D17 to AVDD. Enable internal reference after SPI |
| 25 | VREFN | GND | Pass, reference return |
| 26 | VCAP4 | VCAP4 | Pass nominal, C28 1 µF to AVSS |
| 27 | NC | Isolated pad | Pass |
| 28 | VCAP1 | VCAP1 | Pass nominal, C24 100 µF to AVSS. Verify >1.1 V before reset |
| 29 | NC | Isolated pad | Pass |
| 30 | VCAP2 | VCAP2 | Pass nominal, C25 1 µF to AVSS |
| 31 | RESV1 | GND | Pass, TI specifies AVSS |
| 32 | AVSS | GND | Pass |
| 33 | DGND | GND | Pass |
| 34 | DIN | SPI_MOSI | Pass |
| 35 | PWDN | ADS_PWDN_N | Pass, base holds low with buffers disabled |
| 36 | RESET | ADS_RESET_N | Pass, base holds low with buffers disabled |
| 37 | CLK | ADS_CLK | Conditional, verify actual OE and clock startup |
| 38 | START | ADS_START | Pass, base holds low |
| 39 | CS | ADS_CS_LOCAL_N | Conditional, R80/81/82 slot select and IF_EN-low contention, T3 |
| 40 | SCLK | SPI_SCLK | Pass mapping, bus edges in T3/T4 |
| 41 | DAISY_IN | GND | Pass, separate CS uses parallel readback |
| 42 | GPIO1 | GPIO1_MARK | Conditional, input only, see T3 margins |
| 43 | DOUT | ADS_DOUT | Pass mapping, R54 before shared MISO |
| 44 | GPIO2 | GPIO2_PG | Conditional, input only, inspect local PG and low-rail cases |
| 45 | GPIO3 | GPIO3_SLOT | Conditional, input with slot strap |
| 46 | GPIO4 | GPIO4_SLOT | Conditional, input with slot strap |
| 47 | DRDY | ADS_DRDY_N | Pass mapping, base-only host visibility |
| 48 | DVDD | DVDD_3V3 | Pass |
| 49 | DGND | GND | Pass |
| 50 | DVDD | DVDD_3V3 | Pass |
| 51 | DGND | GND | Pass |
| 52 | CLKSEL | CLKSEL | Pass, R36 to GND for external clock, R72 DNP |
| 53 | AVSS1 | GND | Pass |
| 54 | AVDD1 | AVDD_5V | Pass |
| 55 | VCAP3 | VCAP3 | Pass nominal, C26 1 µF + C27 0.1 µF. Use bias-conditioned values |
| 56 | AVDD | AVDD_5V | Pass |
| 57 | AVSS | GND | Pass |
| 58 | AVSS | GND | Pass |
| 59 | AVDD | AVDD_5V | Pass |
| 60 | BIASREF | Isolated pad | Pass with internal midpoint selected whenever BIAS enabled |
| 61 | BIASINV | BIASINV | Pass, R20 ∥ C10 on base only, R58 open |
| 62 | BIASIN | GND | Pass with bias measurement/routing disabled |
| 63 | BIASOUT | BIASOUT | Pass, base R21/R22 limit, expansion driver disabled |
| 64 | RESERVED | Isolated pad | Pass, TI says float |

[CAD-verified] C24 is at VCAP1, not VBAT or VCAP3. [DS-verified] Vishay 40002 rev 02-Jul-2025, pp. 2–3, 5 and 10, identifies 293D107X96R3B2TE3 as 3528 B case, 100 µF ±10%, 6.3 V, 1.7 Ω max ESR at 100 kHz, 6 µA max leakage under rated-voltage test, positive band. [cart-verified] DigiKey row 8 ×2. TI Fig. 25 recommends the 100 µF bandgap bypass, §11 recommends low ESR and gives the 1.1 V lower startup check without a numerical ESR limit. A nominal ~1.2–1.3 V VCAP1 has ample voltage margin [bench-only for this board]. C25/C28 see internal bypass node voltages, unbounded individually by SBAS499C's electrical table. Measure their stable values on the first unit and use the 5 V analog rail as a provisional derating check. VCAP3 is a boosted node, approximately 6.9 V on 5 V [assumed], so C26 is checked at 7 V and C27 at the same voltage. The 25 V and 50 V ratings have headroom. Effective 1 µF and 0.1 µF and low loop impedance remain contingent on the exact MLCC bias curves and layout. Do not substitute a 6.3 V C26. [Vishay 293D](https://www.vishay.com/docs/40002/293d.pdf)

[CAD-verified] C29 and C42 in parallel supply VREFP relative to GND with C30 100 nF. [cart-verified] DigiKey row 11 is the ±10% 25 V X5R C1210C226K3PACTU, four pieces, replacing X7R. [DS-verified] TI Fig. 25 gives 10 µF + 0.1 µF on reference and discusses limiting reference bandwidth below 10 Hz. The KEMET SKU sheet identifies the 1210 X5R part. [calculated] 44 µF nominal × 0.90 tolerance × 0.85 temperature × 0.50 assumed bias factor × 0.90 assumed aging = 15.1 µF. That sensitivity case clears 10 µF. For independent aging/temperature factors above, a bias factor below 0.33 would miss it. This is neither a vendor-bounded effective-C guarantee nor a sub-10 Hz guarantee. The two capacitors retain more charge on shutdown than the 10 µF application drawing. D17 discharge current and restart go to P-03. [KEMET C1210C226K3PACTU](https://yageogroup.com/component-documentation/download/specsheet/C1210C226K3PAC7800?lang=en) · [ADS1299-x Fig. 25](https://www.ti.com/lit/ds/symlink/ads1299.pdf#page=24)

## 2. Six equal-value positive paths

[CAD-verified] J1–J6 pad 1 → R1/R2, R3/R4, R5/R6, R7/R8, R9/R10, R11/R12 respectively → EEG1–6. Diode D1–D6 pad 3 and C1–C6 pad 1 sit on the same EEG nodes as U1 P pins. D1–D6 pad 1 ground is the lower anode and pad 2 AVDD is the upper cathode. D9 duplicates it for REF. [DS-verified] Nexperia BAV199, 1 Apr 2023, p. 2 Table 2 and Fig. 1, p. 3 Table 6, p. 4 Fig. 5, show that exact double-diode orientation, typical 2 pF per junction at zero bias, 3 pA typical and 5 nA max at 75 V/25 °C, 80 nA max at 150 °C. These are junction specs and give neither a match guarantee nor the board's leakage. At 200 kΩ, 3 pA × 200 kΩ = 0.6 µV per junction, 5 nA gives 1 mV. Equal reverse leakage cancels at midrail. A mismatch or contamination makes an offset. TI input current up to ±300 pA corresponds to ±60 µV at 200 kΩ. [BAV199 manufacturer sheet](https://assets.nexperia.com/documents/data-sheet/BAV199.pdf)

[cart-verified] DigiKey row 18 supplies Susumu RG2012P-104-B-T5 100 kΩ ±0.1% for all 26 populated R1–R12 and R17/R18. Row 3 supplies fourteen ±1% Yageo 470 pF C0G for C1–C6 and C90. Row 5 is Cal-Chip 430 pF ±1% C0G for C9. Row 6 is KEMET 15 pF ±5% C0G for C15. [DS-verified] Yageo exact SKU sheet p. 1, Cal-Chip GMC series pp. 2 and 5–6 (code CG, 431, F and GMC21), Susumu RG series 2012P order table and TI SBAS499C p. 9 (20 pF input typical). L02 is the 430 pF REF component. [Yageo 470 pF](https://yageogroup.com/download/specsheet/CC0805FRNPO9BN471) · [Cal-Chip GMC series](https://calchip.com/wp-content/uploads/2025/08/GMC-Series.pdf) · [Susumu RG series](https://www.susumu.co.jp/common/pdf/n_catalog_partition07_en.pdf)

[calculated] With an ideal low-impedance source, the discrete + pole alone is 1/(2π × 200 kΩ × 470 pF) = 1.693 kHz. Adding typical 20 pF ADC, up to 4 pF nominal zero-bias clamp and an assumed 0–10 pF trace yields 1.58–1.61 kHz. An equal RC on both legs gives the same single-ended common-mode and differential corner, since differential excitation sees two series R and half C. This board uses the cascade below, so its differential response for balanced excitation is (H+ + H−)/2 and common-to-differential response is H+ − H−. A 20 kΩ electrode-source difference alone adds ~10 µs and can limit external 50/60 Hz CMRR to about 50/48 dB. The ±1% 470 pF versus ±1% 430 pF variation alone gives up to 1.8 µs uncorrelated worst pair difference, or ~65 dB at 50 Hz and 63 dB at 60 Hz. Two ±0.1% 100 kΩ resistors per leg add up to ~0.19 µs worst differential error. A 5 pF parasitic difference adds 1 µs. Formulas use 20 log10(1/(2π f |Δτ|)) for f ≪ fc. TI's intrinsic 110 dB magnitude is a converter number. C15 nulls one fixture/board pair and frequency. The unmeasured differences among channels, the six parallel negative inputs and source impedance dominate transferability [bench-only].

[CAD-verified] No DC midpoint pull appears on a loose EEG or REF contact. [calculated] With an open positive input, 300 pA into ~500 pF would move ~0.6 V/s until leakage balances. An open REF can move every channel together, while a single lifted CH can saturate, pick up mains, or appear quiet. Firmware must flag the epoch and uses controlled lead-off only after baseline tests. At 6 nA, one enabled source through 200 kΩ would make 1.2 mV. Leakage and handling ESD can dominate. The resistors limit slower differential contact faults. On fast ESD, a BAV199 has finite forward recovery (up to 1.75 V at a specified 10 mA/20 ns pulse). ADS absolute input limits are ±0.3 V beyond its own rails and ±10 mA continuous for non-supply pins. The ADS's internal protection can take current before the BAV199. Resistor pulse rating, coupling around the resistors, PCB contamination and discharge return need system-level evidence [bench-only]. [BAV199 Table 6](https://assets.nexperia.com/documents/data-sheet/BAV199.pdf#page=3) · [ADS1299-x §7.1](https://www.ti.com/lit/ds/symlink/ads1299.pdf#page=7)

## 3. REF buffer and matching

[CAD-verified] J9 → R17 + R18 in series (200 kΩ total, no DC divider leg) → D9 ∥ C9 + C15 to the relevant rails → U11 pin 3. Pads 1 and 4 are tied in a unity follower before R96. R96 100 Ω 1206 feeds J19.3 and per-board R97 10 kΩ, C90 470 pF and six U1 INxN. R98 bypass DNP. U11 plus its decoupling and input network are fitted only on base. [cart-verified] DK row 39 supplies OPA388IDBVT instead of OPA376AIDBVR. [DS-verified] TI SBOS777D pp. 4, 7–9, 15, 19–20 vs SBOS406G pp. 3, 8–9, 15. Both DBV single op amps are 1 OUT, 2 V−, 3 +IN, 4 −IN, 5 V+. OPA388 operates at 2.5–5.5 V, with specified input common-mode range −0.1 to +5.1 V on 5 V, including the 0.3–4.7 V bench sweep. Light-load output swing is within tens of mV of its rails under the datasheet conditions. At gain 24, sweep common mode while keeping differential small and enforcing the separate ADS PGA headroom equation. OPA376's input crossover falls inside a 5 V supply range. The OPA388 avoids that crossover and has the higher standby draw. [OPA388 datasheet](https://www.ti.com/lit/ds/symlink/opa388.pdf) · [OPA376 datasheet](https://www.ti.com/lit/ds/symlink/opa376.pdf)

[calculated] Use 4.5 pF OPA388 common-mode input, 0–4 pF diode and 0–10 pF REF_FILTERED stray [assumed]. τ at the follower input = 200 kΩ × (445 + 4.5 + 0–4 + 0–10) pF = 89.9–92.7 µs. τ at each R97 = 10 kΩ × (470 + 6 × 20 + 0–10) pF = 5.9–6.0 µs [assumed for additive input parasitics]. For 1/2/3 boards and assumed 30/50/70 pF bus, the slow-signal R96 term is approximately 0.062/0.123/0.184 µs including C90 and input capacitances. τ− ≈ 95.9–98.9 µs vs τ+ ≈ 98–101 µs before any electrode resistance. Illustrative nominal using 4 pF clamp and 5 pF stray on each net yields τ+ ≈ 99.8 µs and τ− ≈ 97 µs, about 60 dB external CMRR at 60 Hz without a trim. With cascaded poles, f− is about 1.71–1.76 kHz with the 27 kHz local term. The balanced-differential corner is about 1.6–1.7 kHz. Required trim can move in either direction. A change of 5 pF at C15 moves τ− by 1 µs. Measure both amplitude and phase with equal dummy impedances, per channel and slot count [bench-only].

[DS-verified] OPA388 Fig. 6-25 rises from below 1 Ω at low kHz to roughly 100–180 Ω through the MHz decade. Fig. 6-26 at unity gain shows ~20–30% small-step overshoot for a directly attached 10–100 pF load and more at higher C. [calculated] R97 isolates each C90 branch even well above its corner. Three branches appear as ≥3.33 kΩ at high frequency. The direct assumed bus C sits after R96, so the R96-only breakpoints for 30/50/70 pF are 53/32/23 MHz. As a sensitivity case, adding 100 Ω of open-loop output impedance moves those edge-loading frequencies to ~27/16/11 MHz. This is close enough to the 10 MHz GBW to measure overshoot with the actual cables and fixture. The plots and lumped model justify keeping 100 Ω for first assembly [bench-only for phase margin]. R96 at 4.7 V into a grounded bus has a 47 mA/221 mW ideal ceiling before amplifier current-limit. Keep the 0.25 W 1206 and avoid a sustained short near 5 V.

[DS-verified] OPA388 §6.7 gives 7 nV/√Hz at 10–100 Hz and 100 fA/√Hz typical at 1 kHz. Input bias is ±30 pA typical and ±350 pA max at 25 °C with 100 kΩ input source. Section 7.3.4 specifies 200 kHz internal correction, a 5 µs interval and ~1 ms after power-up to meet offset specification. [calculated] 30 pA × 200 kΩ ≈ 6 µV DC and 350 pA × 200 kΩ ≈ 70 µV as a sensitivity case outside that 100 kΩ test condition. The 200 kHz switching residue after R97's 27 kHz pole is reduced by about 17.5 dB before the ADC filter. The nominal correction frequency coincides with output-rate multiples at 250/500/1000/2000 SPS, but the two clocks are independent. TI's ADC modulator passbands recur around 1.024 MHz multiples, and coupled or mixed components can alias. No in-circuit switching residue bound follows from the in-band voltage noise figure. Sweep 0.3–4.7 V, test 1/2/3 dummy loads and record wideband REF_BUF plus ADC spectra at all four rates. Watch for startup rail sticking and recovery with a source and then open REF. **Verdict: OPA388 is a conditional drop-in at R96 = 100 Ω.** P-07 has to clear ripple, stability, offset/recovery and P-02 matching. The data do not establish a need to change R96 or reject the substitution.

## 4. BIAS

[CAD-verified] Base only R20 1 MΩ ∥ C10 1.5 nF closes BIASOUT to BIASINV. Series R21/R22 are 499 kΩ each to J10.1. R58 is open on all slot BOMs, so J19.11 cannot sum an expansion's INV by default. There is one drive contact only. Expansion R20, C10, R21 and R22 are all DNP, and expansion BIASOUT/INV has no external path. [DS-verified] TI SBAS499C p. 9 and Fig. 38 p. 34 specify the example feedback network, 100 kHz typical GBW under the stated 50 kΩ ∥ 10 pF load, and 2 µVrms typical amplifier noise in 150 Hz. Internal 220 kΩ sense branches set AC loop gain. [calculated] Feedback pole = 106 Hz, low-frequency inverting gain magnitude per selected input ≈4.55. For both inputs on six base channels, the summed noise gain estimate at low f = 1 + 12 × 1 MΩ/220 kΩ ≈ 55.5. A 1 MΩ output series path gives ≤5.02 µA at 5.0 V DC into a grounded contact with both resistors intact and 1% minimum, ignoring intrinsic clamp paths. A 200 pF cable/fixture [assumed] behind that resistance creates another pole near 800 Hz, so the reference feedback network alone cannot prove stability of the complete drive loop. More modules add input capacitance/electrode loads through the fixture, while sense selection stays on the base, and R58 remains open. Test BIAS disabled first, then step a passive dummy loop and vary load and selected channels. Disable bias and lead-off on expansions. R21/R22 limit one specified DC path. Whole-system leakage and faults stay unqualified. [ADS1299-x bias drive and Fig. 38](https://www.ti.com/lit/ds/symlink/ads1299.pdf#page=34)

## 5. AVDD noise and bypass

[CAD-verified] U2 output feeds C21 4.7 µF, C31–C36 1 µF each, C37 10 µF, C38 0.1 µF and C91 0.1 µF on the base. Regulators, rail caps and D17/D19 are local per board. TI's near-pin capacitors and the actual loops are covered in T4. [cart-verified] DigiKey rows 7, 9, 10 and 12 carry the listed MLCCs including the X5R ±20% C37. [calculated] Two 499 Ω bleeds draw 20.04 mA. The -6 5.57 mA typical AVDD current makes ~25.6 mA/module before small extras. OPA388 adds ~1.7 mA typical on base. With no measurement, use ~26 and ~28 mA as planning loads. [DS-verified] TI SBVS386E p. 6 gives 75/70/62 dB typical PSRR at 10 Hz/100 Hz/1 kHz in its test circuit, and 300 µVrms over 10 Hz–100 kHz for a 1.24 V output test. T1 has no 5 V output noise spectrum at the actual load. The regulator and ADC 50/60 Hz PSRR numbers cannot bound rapid ground bounce, shared RF returns or near-dropout behaviour. TI's own typical sweeps depend on load, headroom and bypass. Evaluate at high/minimum safe battery voltage, with radio off/on, phantom inputs and probing local AVDD against local GND. [TPS7A24 Rev. E](https://www.ti.com/lit/ds/symlink/tps7a24.pdf)

[calculated] 20.8–20.9 µF nominal aggregate at 5 V before the separate VCAP/VREF nodes. A 50% illustrative effective-C factor gives ~10.5 µF whole rail. C21 alone would still exceed 1 µF if its total effective fraction exceeds 0.213. Exact DC-bias/temperature/aging and HF impedance determine each local contribution. VCAP3 and VBAT are evaluated at different voltages. A larger distant cap does not replace a small close bypass. There is enough nominal capacitance and reasonable headroom for the LDO under the sensitivity case. Component and layout verification in T2/T4/T5 plus a loaded rail capture decide the actual margin.

## 6. Rail injection

[CAD-verified] The top diode from each of six CH inputs, plus REF on base, faces AVDD. R50 and R52 are permanent local bleeds. [calculated] R_eq = 499 Ω/2 = 249.5 Ω, 20.0 mA sink at 5 V and 21.0 mA at 5.25 V. With a bounded DC fault and both 100 kΩ present, per-contact upper current is max(0, (Vfault − AVDD − Vf)/200 kΩ). With Vfault=24 V and conservative Vf=0, 95 µA per contact at 5 V and ≤0.665 mA for seven contacts. With regulator disabled, no other sink and ideal Vf=0, Vrail ≤ 24 × 249.5/(200000/7 + 249.5) = 0.208 V. A single such contact is ≤0.030 V in that simplified model. No Vfault or pulse energy ceiling was supplied. There is no finite all-fault maximum. Resistor failure, ESD, capacitor leakage/reverse current and regulators in reverse conduction are different cases. At the 24 V illustrative condition, the bleeds are ample. D17/D19 active shutdown waveforms and the transient ceiling of the exposed inputs remain P-03. [TPS7A24 §7.3, §8.1.4](https://www.ti.com/lit/ds/symlink/tps7a24.pdf#page=13)

## 7. Noise budget at gain 24

[calculated] 300 K, low-impedance phantom, RΣ = 200 kΩ input + 200 kΩ shared REF + 10 kΩ local + 100 Ω R96. eR = √(4kTRΣ) = 82.4 nV/√Hz. This includes shared resistor noise once per channel and makes it correlated between channels. OPA388 white-noise estimate eOPA = √(7² + (100 fA × 200 kΩ expressed in nV)²) = 21.2 nV/√Hz. The current noise is a 1 kHz typical value used as a sensitivity proxy at low f [assumed]. ADS SBAS499C Table 4 reports total typical shorted-input noise 0.14/0.20/0.28/0.40 µVrms at 250/500/1000/2000 SPS with internal reference [DS-verified]. For the target bands multiply white PSD by ∫sinc⁶(f/fs) df over 0.5–45 or 0.5–100 Hz. Scale ADC shorted input RMS by √(B_eff,target/B_eff,0→fs/2), an approximation for white intrinsic noise and this modulator shape. 100 Hz is above the 65 Hz converter −3 dB point at 250 SPS. [ADS1299-x Table 4 and digital filter](https://www.ti.com/lit/ds/symlink/ads1299.pdf#page=17) · [OPA388 §6.7](https://www.ti.com/lit/ds/symlink/opa388.pdf#page=8)

| SPS | Band Hz | B_eff Hz | Input + REF series resistors µVrms | OPA388 µVrms | ADC and internal reference µVrms | RSS estimate µVrms |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 250 | 0.5–45 | 40.1 | 0.522 | 0.134 | 0.108 | 0.550 |
| 250 | 0.5–100 | 64.1 | 0.660 | 0.170 | 0.136 | 0.695 |
| 500 | 0.5–45 | 43.3 | 0.543 | 0.139 | 0.113 | 0.572 |
| 500 | 0.5–100 | 87.7 | 0.772 | 0.198 | 0.161 | 0.813 |
| 1000 | 0.5–45 | 44.2 | 0.548 | 0.141 | 0.113 | 0.577 |
| 1000 | 0.5–100 | 96.3 | 0.809 | 0.208 | 0.167 | 0.852 |
| 2000 | 0.5–45 | 44.4 | 0.549 | 0.141 | 0.115 | 0.579 |
| 2000 | 0.5–100 | 98.7 | 0.819 | 0.210 | 0.171 | 0.863 |

[calculated] BIAS contribution is 0 for disabled amplifier and ideal dummy. With BIAS active, 2 µVrms in 150 Hz combined with about 1.3 µVrms feedback/network noise scale for a single 1 MΩ thermal element in 100 Hz, and a 60 dB conversion factor, is of order 0.002–0.004 µVrms in this simple quiet fixture. Loop gain, impedance imbalance and real pickup invalidate that number outside the fixture. The internal reference baseline is already included in the ADC column. Additional reference fluctuation scales approximately as |Vdiff,DC| × δVref/4.5 V. For example, 50 mV residual × 100 µVrms reference noise [assumed] / 4.5 V = 1.11 µVrms. This is a sensitivity coefficient and requires a VREFP spectrum and ADC test with DC offset. No compatible datasheet bound was found at this board's load and capacitor stack. Noise comparable to a 1 µV EEG signal already matters at the floor. Larger 10–100 µV signals are above the quiet-fixture prediction. Measured CMRR, pickup, DC offset, motion, reference and RF dominate the real result. No person is used to establish any of these values.


