# A0.6 bench bring-up plan (electrodes disconnected)

**Board:** A0.6, two ADS1299-6, 12 EEG channels ([architecture](A0_6_ARCHITECTURE.md), [handoff](A0_6_HANDOFF.md)).
**State:** every test below is **pending**. Nothing here has been run; no A0.6 board exists yet.

**Rules for every step**

- **No person and no electrode is connected, at any step.** The jacks take only bench fixtures (resistor networks, a signal generator through an attenuator). J17 takes only a bench phototransistor or a generator. This plan does not lead to body use. It produces the measurements that the whole-system fault and leakage review needs first.
- Power comes from a current-limited bench supply at J12, or from the 6 × AA pack once the supply steps pass. No USB cable may be connected to the controller while anything is attached to the jacks.
- **Controller power and ground (§3–§11, review E-04).** The P4 is powered separately; this board only receives `HOST_3V3` on J11 pin 11 for the buffers' host side. Flash the firmware and run §3–§5 with every jack and J17 empty; the P4 may be on USB then. Before any fixture goes on a jack (§6 onward, and §11), unplug USB and power the P4 from its own battery or an isolated bench 5 V, and log over Wi-Fi. A USB-powered P4 ties board GND to the PC's ground and, through it, to mains earth. Mains-earthed instruments on the fixture do the same, so use a battery-powered scope and laptop or an isolation transformer where you can, and record in every result which instruments were earthed.
- Record every result in the template at the end. An unchecked box is not a pass. If a step fails, stop and record before changing anything.
- Pass limits marked **[DS]** come from the cited datasheet; **[calc]** from the architecture record; **[goal]** is a development target, not a claimed specification.

Datasheets cited: TI SBAS499C (ADS1299-x), TI TPS7A24 (SBVS…, fixed-output table p.6), SiTime SiT8008 rev 1.11, TI SCES351Y (SN74LVC1G17), TI TXU0304.

## 0. Before soldering

| # | Check | Pass |
| --- | --- | --- |
| 0.1 | Bare board: inspect J11 pad 2 (isolated, no trace), the 14 jack footprints and the 0.95 mm J17 holes | Matches `hardware-a0.6/fabrication/A0.6` drawings |
| 0.2 | Fit one 8R003661901F jack and one plug of the chosen lead in two adjacent positions (10.0 mm pitch) | Both plugs seat fully at the same time; widest grip ≤ 9.6 mm (calipers) |
| 0.3 | Fit the 2 × 7 Würth 61301421121 header: pins enter the 1.10 mm holes without force, shroud key toward pad 2 | Fits; record measured pin diagonal |
| 0.4 | Check the SiT8008 marking and the BAT54 (D15) and BAV199 orientation against the assembly drawing | Pin 1 marks match F.Fab |
| 0.5 | R41 pad 2 (SPI_SCLK) and R141 pad 2 (ADS_CS2_N) each have a via inside the pad (review R-01, the two accepted exceptions). Before placing each resistor, tin pad 2 until the via hole fills and stays filled, then solder the part | Both holes filled; after soldering, a full fillet on pad 2 under ×10 magnification. A fillet alone does not prove the joint (review R2-02): step 1.11 and §4 read-back must also pass. Record any rework |

## 1. Unpowered checks (after assembly)

Use a DMM; let capacitors settle for 10 s before reading a resistance.

| # | Measurement | Expected | Pass |
| --- | --- | --- | --- |
| 1.1 | Visual: both ADS1299-6 pin 1, tantalum C24/C124 polarity (+ to VCAP1), D10 band, U2/U3/U4/U5/U7/U8 orientation, no bridges on the TQFP-64 pins, full fillets on R41 and R141 pad 2 (step 0.5) | — | All correct under ×10 magnification |
| 1.2 | `AVDD_5V` to GND | 499 Ω / 3 = 166 Ω (R50, R52, R53) | 160–172 Ω. **A reading near 250 Ω means one bleed is open; near 500 Ω, two.** |
| 1.3 | `DVDD_3V3` to GND | R51 1 kΩ in parallel with the IC inputs | 0.9–1.05 kΩ |
| 1.4 | `VBAT` to GND (SW1 on), DMM on its 200 kΩ (or nearest) range; the ohms test voltage biases the regulator inputs, so the reading depends on the meter | regulator inputs only | > 10 kΩ; record the meter model and range |
| 1.5 | Each CHn jack centre to its 470 pF node (C1–C8, C11–C14 pad on the ADC side) | 2 × 100 kΩ 0.1 % | 199.6–200.4 kΩ, all 12 channels |
| 1.6 | REF jack (J9) to C9 pad | 200 kΩ | 199.6–200.4 kΩ |
| 1.7 | BIAS jack (J10) to U1 pin 63 (BIASOUT) | R21 + R22 = 998 kΩ | 988–1008 kΩ |
| 1.8 | U6 pin 61 to U1 pin 61 (through R58 0 Ω) | joined BIASINV | < 1 Ω |
| 1.9 | J11 continuity to the harness table in the [handoff](A0_6_HANDOFF.md#harness-table) | pin 1 GND; pin 2 isolated | Pin 2 > 10 MΩ to every other pin; every other pin as tabled |
| 1.10 | REF_FILTERED to each of the 12 INxN pins (U1 and U6 pins 5, 7, 9, 11, 13, 15) | one net | < 1 Ω each |
| 1.11 | Through each resistor and both its joints, including the filled-via pad (step 0.5): R41 pad 1 to U1 pin 40 and to U6 pin 40 (SPI_SCLK); R141 pad 1 to U6 pin 39 (ADS_CS2_N). Then R41 pad 2 and R141 pad 2 to GND | 33 Ω (R41, R141 1 %); each net has a 10 kΩ pull-down (R34, R130) | 32–35 Ω each; > 1 kΩ to GND (no solder short to C45 or C48) |

## 2. First power, controller absent (J11 open)

Bench supply at J12, 9.0 V, current limit 80 mA. SW1 on.

| # | Measurement | Expected | Pass |
| --- | --- | --- | --- |
| 2.1 | Supply current, J11 open (PWDN, RESET held low by R32/R31) | 30 mA bleeds + 3.3 mA R51 + Y1 (OE low) + ADCs in power-down | 30–48 mA; stop above 60 mA |
| 2.2 | `AVDD_5V` at U1 and U6 AVDD pins | 5.00 V; TPS7A2450 ±1.25 % over temperature, ±0.25 % line, ±0.5 % load [DS TPS7A24 p.6] | 4.90–5.10 V (ADS1299 limit 4.75–5.25 V) |
| 2.3 | `DVDD_3V3` at both DVDD pins | 3.30 V | 3.22–3.38 V (covers the NCV8730 substitute) |
| 2.4 | AVDD and DVDD ripple, 20 MHz bandwidth, short ground spring | — | < 5 mV pk-pk [goal] |
| 2.5 | Default logic levels at the ADC pins: CS1, CS2, PWDN, RESET, START, SCLK, DIN | all pulled low (TI §11.1) | each < 0.3 V |
| 2.6 | Y1 output at U1 pin 37 and U6 pin 37 with PWDN low | output disabled (OE low) | no clock; < 0.3 V or high-impedance |
| 2.7 | **DOUT contention:** voltage across R54 and across R55 (1 kΩ each) | both CS low, PWDN low; TI does not state whether DOUT drives | record the voltage and the implied current (V / 1 kΩ); no pass limit is claimed. Anything above 0.1 V is reviewed before §3 |
| 2.8 | Raise the supply to 10.2 V (fresh-pack maximum); U2 case temperature after 10 min | 0.27 W, T_J ≈ 85 °C at 40 °C ambient [calc §D2] | < 70 °C case at room temperature |
| 2.9 | Supply sweep 10.2 → 6.0 V at J12 | regulation lost near a 6.1 V pack | AVDD ≥ 4.90 V down to 6.5 V at J12; record the J12 voltage where AVDD falls below 4.75 V |

## 3. Controller connected, buffers enabled

Connect the P4 through the 2 × 7 harness with the board **off**, then power the board, then let the firmware raise IF_EN (architecture §F step 1). Logic analyzer on SCLK, MOSI, MISO, CS1, CS2, DRDY1, DRDY2, START, PWDN, RESET at the J11 side.

| # | Measurement | Expected | Pass |
| --- | --- | --- | --- |
| 3.0a | **Host-only back-feed** (review E-05): board off (SW1 off, J12 disconnected), P4 running and connected through the harness. Measure `DVDD_3V3`, `AVDD_5V`, `VBAT`, the Y1 output and the current into J11 pin 11, first with IF_EN low, then with IF_EN high and the host driving CS1/CS2 high | TXU0304 "VCC isolation and VCC disconnect (Ioff-float)" [DS TXU0304 p.1]: board-side outputs stay high-impedance while their supply is off | AVDD, DVDD and VBAT < 0.1 V and no clock in both states; record the J11 pin 11 current |
| 3.0b | **Turn-on ramp** (reviews E-05, E-06): with the P4 connected and IF_EN low, switch SW1 on with the supply at 9.0 V. Scope AVDD and DVDD at U1, and PWDN (the clock enable), on one trigger | AVDD − DVDD recommended −2.1 V to +3.6 V [DS SBAS499C §7.3] | Record both ramp times and the most negative AVDD − DVDD. If it goes below −2.1 V, record how long and refer it for review before §3.6 |
| 3.1 | Order of host outputs at IF_EN rise | CS1 = CS2 = high, START/RESET/PWDN/SCLK/MOSI low before IF_EN | Confirmed on the analyzer |
| 3.2 | CLK frequency at U1 pin 37 after PWDN high | 2.048 MHz, SiT8008 ±50 ppm total | 2.047898–2.048102 MHz (±50 ppm), widened by the counter's stated uncertainty; record the counter model and its uncertainty |
| 3.3 | CLK duty cycle and tCLK | tCLK 414–666 ns [DS §7.6] | duty 45–55 %; period 488 ns ± 0.1 % |
| 3.4 | PWDN rise to first valid CLK edge | ≤ 100 ns + 3 cycles [DS SiT8008 pp.1–3] | < 5 µs |
| 3.5 | CLK skew U1 pin 37 vs U6 pin 37 (two probes, deskewed) | one oscillator, R70 33 Ω | < 5 ns edge to edge; overshoot < 0.5 V beyond the rails |
| 3.6 | **VCAP1 rise:** time from PWDN/RESET high to VCAP1 > 1.1 V on U1 and on U6 (10 MΩ probe) | 100 µF charging; firmware waits 3 s | Both < 1.5 s. Firmware wait becomes max(2 × worst, 128 ms) |
| 3.7 | Supply current in normal mode, bias off, both devices converting | 42 mA AVDD + 6–12 mA DVDD + interface [calc §D2] | 45–70 mA |

## 4. SPI, identity and registers

| # | Measurement | Pass |
| --- | --- | --- |
| 4.1 | ID on CS1 and on CS2 at SCLK = 1 MHz | `(id & 0x1F) == 0x1D` on both |
| 4.2 | Write and read back every writable register of both devices, 100 cycles | 100 % match, with the -6 masks |
| 4.3 | Analyzer: CS1 and CS2 never low together during 10 min of streaming | zero overlap events |
| 4.4 | Command byte spacing | ≥ 4 tCLK (1.95 µs) between bytes [DS §9.5.3.1] |
| 4.5 | Internal supply monitor (MUX = MVDD, gain 1) on U1 and on U6 vs DMM: channels 1, 2, 5, 6 read (AVDD + AVSS) / 2, channels 3 and 4 read DVDD / 4 (architecture §F step 7) | AVDD and DVDD within ±2.5 % of the DMM (2 % reading error [DS p.10]) on both devices |
| 4.6 | Repeat 4.1–4.2 at SCLK = 2 MHz | same results; MISO sampled ≥ 100 ns before the edge |

## 5. Reference, frame and synchronization

| # | Measurement | Expected | Pass |
| --- | --- | --- | --- |
| 5.1 | VREFP − VREFN on each device after CONFIG3 = `0xE8` | 4.5 V ±0.2 % [DS p.10] | 4.491–4.509 V on both |
| 5.2 | Reference settling: VREFP within 0.1 % of final | 150 ms typical start-up [DS p.10]; each VREFP here has 2 × 22 µF + 0.1 µF against TI's 10 µF + 0.1 µF (Figure 77), so expect up to about 0.7 s [calc, review E-07] | < 1 s on both; record the time. The firmware wait (architecture §F step 9) becomes max(2 × worst, 1 s) |
| 5.3 | **Frame length:** RDATAC read of 21 bytes per device | 24 status bits + 6 × 24 bits | Status nibble `1100` on every frame; with the test signal (5.5) on all six channels of each device, channel order matches CH1–CH6. Record what a 27-byte read returns |
| 5.4 | DRDY1 vs DRDY2 falling edges at J11 | shared CLK and START, fixed START-to-DRDY delay [DS §10.1.4] | ≤ 2 µs apart on 10,000 consecutive edges; `DRDY2_MISMATCH` count = 0 |
| 5.5 | Internal test signal, gain 1, CAL_AMP = 0, CAL_FREQ = 00, all 12 channels | ±(VREFP − VREFN) / 2400 = ±1.875 mV, ±2 % [DS p.10, p.47]; fCLK / 2^21 = 0.977 Hz | Amplitude 1.8375–1.9125 mV on every channel; within each device, the transition sample index is identical on its six channels (±0) over 60 s. Record the U1 − U6 index offset only: TI does not say the two test-signal dividers share a phase, so this is **not** a synchronization test (review E-03) |
| 5.7 | **Cross-device synchronization:** one generator edge (10 mV step through two equal attenuators) applied at once to CH1 (U1) and CH7 (U6), the other channels on the 6.2 fixture; 100 steps | shared CLK, START and DRDY timing (5.4) | Transition sample index equal on U1 and U6 for all 100 steps. With 5.4 and 8.3, this is the synchronization evidence |
| 5.6 | Sample rate over 10 min | 250 SPS × (1 ± 50 ppm) | 149,992–150,008 frames in 600.0 s of host time; zero `PAIR_DROPPED` |

## 6. Noise and input behaviour

All captures: 60 s raw, 250 SPS, gain 24, radio off, then repeated with the radio streaming. Report RMS in 0.5–40 Hz and pk-pk without notch filtering.

| # | Condition | Expected | Pass |
| --- | --- | --- | --- |
| 6.1 | Internal input short (MUX = 001), all 12 channels | 0.14 µVrms, 0.98 µVpp typical at 250 SPS, gain 24 [DS Table, p.17] | ≤ 0.30 µVrms on every channel [goal]; worst channel ≤ 1.5 × best |
| 6.2 | Fixture: each CHn and REF jack through 10 kΩ to a common 2.5 V node (battery-referenced divider), BIAS open | — | DC offset of every channel < 5 mV; no clipping |
| 6.3 | Same fixture, noise with 1, 6 and 12 channels enabled (C1 of the architecture) | 0.512 µVrms resistor thermal per channel [calc §C1] plus ADC noise | ≤ 1.0 µVrms on every enabled channel [goal]; 12-channel value ≤ 1.2 × 1-channel value |
| 6.4 | FFT of 6.1 and 6.3, 0.5–125 Hz | shared clock: both charge pumps in phase (review b F-11) | no spur > 0.5 µV except mains; list any spur at fCLK-related frequencies |
| 6.5 | Crosstalk: 1 mVpp 10 Hz differential on CH1 only, others on the fixture | −74 dB per aggressor [calc §C2] | ≤ −60 dB on every other channel |

## 7. Common-mode rejection and the C15 trim

C15 balances the REF node against the 12 channel nodes (architecture §C2). The value fitted for first assembly comes from the routed-copper estimate in `hardware-a0.6/validation/routing-checks-a06.json` (`ref_match_estimate`); the bench null decides the final part. As routed, the estimate is −4.3 pF (±30 %), so **first assembly leaves C15 off**: it is DNP in the schematic, both BOMs, the board and the placement file, and crossed out on the assembly drawing. Its BOM part (10 pF C0G 0805, `C0805C100J5GACTU`) is trim stock; also have 4.7, 15 and 22 pF C0G 0805 parts and a 220 pF C0G 1 % for C9 at hand ([routing record](A0_6_ROUTING.md)).

| # | Step | Pass |
| --- | --- | --- |
| 7.1 | Drive all 13 contact jacks (CH1–CH12, REF) together through equal 10 kΩ resistors from a 50 Hz, 10 mVpp generator riding on 2.5 V; BIAS open | Record the 50 Hz differential residual on every channel |
| 7.2 | CMRR = 20 log(10 mVpp / residual) at 50 Hz | ≥ 60 dB on every channel with the balanced fixture [goal] |
| 7.3 | Repeat with C15 = 0 (as assembled), 4.7 pF and 10 pF; if C15 = 0 is best and the residual falls with less REF capacitance, change C9 to 220 pF and repeat with C15 = 10, 15 and 22 pF | Choose the combination with the smallest mean residual; record every run |
| 7.4 | Add a 5 kΩ imbalance on CH1 and on REF in turn | Record only; characterizes robustness, may miss 60 dB |

## 8. Marker (J17, bench only)

| # | Measurement | Expected | Pass |
| --- | --- | --- | --- |
| 8.1 | `MARK_IN` with the phototransistor on a black and on a white screen | sensor must source ≥ 45 µA into 47 kΩ on white, a margin over the 44 µA that just reaches VT+ max 2.08 V [calc §E, review E-11] | < 0.5 V on black, > 2.5 V on white |
| 8.1b | Repeat 8.1 on the black screen with normal room light on the sensor | dark current plus ambient must stay well under the 20 µA (0.94 V) that approaches VT− min 1.01 V | < 0.5 V on black with room light; record the lighting |
| 8.2 | U8 thresholds with a slow ramp on J17 pin 2 | VT+ ≤ 2.08 V, VT− ≥ 1.01 V at 3.3 V [DS SCES351Y §5.5] | Record VT+ and VT−; within limits |
| 8.3 | GPIO1 bit in U1 and U6 status words for 100 marker edges | same edge reaches both devices | Sample index of the transition equal on U1 and U6 for all 100 edges |
| 8.4 | Marker latency: generator edge to J17 and, through a divider, to CH1 | latching point not stated by TI | Record GPIO-to-analog offset in samples |
| 8.5 | J17 pin 2 driven to 10.2 V with the board **off** | DVDD ≤ 0.221 V [calc §D3] | DVDD < 0.25 V |

## 9. Power-off injection (board off)

Use a 10.2 V current-limited source (≤ 1 mA) and the board switched off.

| # | Measurement | Expected [calc §D3] | Pass |
| --- | --- | --- | --- |
| 9.1 | All 14 contact jacks driven at 10.2 V, all bleeds fitted | 0.116 V | AVDD < 0.15 V |
| 9.2 | Same, with one bleed lifted (repeat for R50, R52, R53) | 0.172 V | AVDD < 0.20 V for each |

## 10. Bias (stays disabled until this section passes and is reviewed)

| # | Measurement | Pass |
| --- | --- | --- |
| 10.1 | U1 CONFIG3 = `0xEC`, U6 `0xE8`; sense the 12 P inputs (loop gain ≈ 55 [calc §C3]); scope BIASOUT with the 6.2 fixture | No oscillation > 10 mVpp; settles within 1 s after enabling |
| 10.2 | Sweep the sensed set n = 12, 16, 24 | Record settling and any oscillation; choose n |
| 10.3 | Remove R58 and repeat 10.1 | Record the difference; R58 stays fitted unless it helps |
| 10.4 | With bias on and both devices streaming at the chosen rate (clock, DRDY and SPI reads active), scope BIASOUT and `BIASINV_U6` at R58 and repeat the 6.3 noise run [goal]. This is the condition under which review L accepted the AVDD and REF crossings under the `BIASINV_U6` guard ([routing record](A0_6_ROUTING.md)) | No component at fCLK, the data rate or the SPI burst rate above 1 mVpp on BIASOUT; 6.3 noise within 10 % of the bias-off value |

## 11. Streaming integrity

| # | Measurement | Pass |
| --- | --- | --- |
| 11.1 | 10 min internal test signal over Wi-Fi to the recorder | Frames acquired = sent = received; zero duplicates, reorders, `PAIR_DROPPED`, `DRDY2_MISMATCH` |
| 11.2 | Pull the EEG board supply during streaming and restore it. Scope AVDD, DVDD and IF_EN on one trigger (review E-05) | Firmware drops IF_EN, reports, recovers both devices together and starts a new acquisition epoch (architecture §F). With the P4 still running, AVDD and DVDD fall below 0.1 V and stay there until the supply returns; record the IF_EN delay |

## Measurement record template

For each test save: board serial, assembly notes (C15 value, substitutes fitted), firmware commit, instrument models and probes, supply voltage and current limit, sample rate, gain, full register dump of both devices, fixture description, raw-data path (private), processing settings, expected value, observed value, pass/fail and reason, person and date.
