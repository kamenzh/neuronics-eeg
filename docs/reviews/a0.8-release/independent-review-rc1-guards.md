# A0.8 RC1 independent review: power guard, fault gating and clock paths

- **Date:** 2026-12-13
- **Reviewer / model:** Claude Sonnet 5.5 independent review
- **SHA-256 of `hardware-a0.8/kicad/neuronic_a08.kicad_pcb` as read:** `1c4f9fe6a966bc9462174d05eb4b55768663a7850830e95adb25e9cd0df8f0a7`
- **SHA-256 of `hardware-a0.8/validation/neuronic_a08.net.xml` as read:** `3498c309474ee3ef471281b19ae82044e5acec8e3996d38584a04a1cf2cf08d8`
- **Checkout:** `HEAD 9248e4ffb870bda6a9f56426a7d55086bb69d47c`, `hardware-a0.8/` untracked. Netlist export time 2026-12-13T15:52:07, schematics 15:52:02, PCB last written 15:58:20. The PCB hash equals the one printed in `limits-a08.json`.
- **Method:** read-only. Netlist parsed with a throw-away script kept under `%TEMP%` (nothing in the repo was run, regenerated or edited). Datasheets are the PDFs/text in `neuro08rc-2ade4121/sources/`. Labels used below: **[net]** = read from the netlist, **[ds]** = datasheet statement, **[calc]** = my calculation, **[repo]** = a value taken from a repo file. Nothing here is a physical measurement.

## Result in one paragraph

I found **no Blocker and no confirmed Major** in the guard, fault-gating or clock paths as saved. Every pin of every in-scope part matches the package pin table of its exact order code, polarities derive correctly, all wired-OR nodes are open-drain with a pull-up on the local `DVDD_3V3`, and the BOM FIT/DNP columns agree with the netlist `Variant` tags in all three populations (0 mismatches). My independent trip-point numbers agree with `limits-a08.json` to within ~2 mV. The items worth acting on are all margins or documentation, listed below as Minor/Note. Two parts could not be checked against a datasheet here (ADG4612 and the Nexperia 74LVC541A-Q100) and are listed as **Unverified**, not as findings.

---

## Findings (severity ranked)

### Blocker
None found.

### Major
None confirmed. See "Unverified" at the end for two items that become Major if the datasheet disagrees.

### Minor

**M-1. AVDD start-up margin is thin only when all datasheet extremes are stacked; U9 is the limiting, non-adjustable detector.**
- Refs/nets: U9 (TPS3702CX50, SENSE=`AVDD_5V`, SET=VDD=`DVDD_3V3`, UV/OV=`PG_LOCAL`), U13 comparator 1 (R102 14.3k / R103 4.99k / R104 4.7M, `AVDD_SENSE_FAST`), U2 (TPS7A2450, OUT=`AVDD_5V`).
- Datasheet basis: TPS3702 Table 10-2 (CX50, SET >= VIH: UV 4.80 V, OV 5.20 V), §5.5 (accuracy +-0.9 %, hysteresis 0.3-0.8 % of the trip point); TPS7A24 §6.5 (fixed output +-1.25 % over TJ, +-0.5 % at 25 C, line +-0.25 %, load +-0.5 %).
- [calc] U9 UV release max = 4.80 x 1.009 + 0.8 % x 4.80 = **4.8816 V** (repo uses 0.8 % x 5.0 V = 4.8832 V, 1.6 mV more conservative). U13 AVDD release max (my -40...85 C datasheet corners: REF3312 0.15 % + 30 ppm/K x 65 K + 55 ppm + 90 ppm = 0.36 %, offset 2 mV, resistors 0.1 % + 25 ppm/K x 65 K) = **4.8801 V**.
- [calc] TPS7A24 5.0 V low corner: 4.9375 V (+-1.25 %) leaves **54 mV** to U9; the fully stacked line+load+temperature case 4.900 V leaves **17 mV** (U9) / 20 mV (U13). `limits-a08.json` shows 6.8 mV because it subtracts an extra 10 mV for ripple/drop/ground from the 4.89 V rail; that is consistent with my numbers.
- If the TLV9022 CMRR is taken at its 1.8 V figure (50 dB, `tlv9021` §5.7) instead of the 5 V figure (60 dB), U13 release max rises to **4.8955 V** [calc] and the stacked margin drops to ~4.5 mV. That is the only way I could make it fail, and it needs simultaneous worst-case line, load, temperature and CMRR.
- Failure scenario: on a unit at the low tail of U2 and the high tail of U9/U13, `PG_LOCAL` never rises after U18's 200 ms, so `MODULE_OK` stays low and nothing starts.
- Fix / action: no copper change needed. Record AVDD and the first PG release voltage per board in the bench plan (BENCH.md step "Static power"), and accept or tune U13 (R103) only if a unit shows < 30 mV; U9 cannot be tuned (SET only selects +-4 % or +-9 %).
- Disagreement with the repo: `limits-a08.json` `margins_mv.avdd_unscreened_start_mv = -14.4`. That number comes from the "unscreened" set, which uses a 165 K reference drift span (30 ppm/K x 165) and 3.98 mV of offset-PSRR/CMRR; the datasheet limits (-40...85 C) give +17 mV. I would treat -14.4 mV as a pessimistic envelope rather than an expected corner.

**M-2. AVDD fast-fall margin is the thinnest number in the model: ~6 mV after a 5 us latency budget at 5 mV/us.**
- Refs: U13 comparator 1 -> `PG_LOCAL` -> U21.C -> `MODULE_OK` -> U16 -> `BUF_DISABLE` -> U14 (and `PG_LOCAL` -> Q2 gate).
- [calc] Latest PG assertion is set by the highest of the lowest trip corners = U13 assert min **4.7818 V** (full-temp) / 4.7770 V (with CMRR 60 dB). Margin to the ADS1299 4.75 V recommended floor (ADS1299 §7.3) is 27-32 mV; minus 25 mV for 5 us at 5 mV/us leaves **~2-7 mV** (repo 5.7 mV). Agrees with the repo.
- My own latency estimate [calc, ds]: TLV9022 TPD-HL 100 ns typ at 100 mV overdrive (§5.8, more at low overdrive), PG fall into the ~0.8 nF node, LVC gates a few ns each, then the 36k/25 pF pull-down decay of 1.57 us to 0.2 DVDD (repo `y1_oe_max_us`). That is ~2-3 us, which fits the 5 us budget, but a 2 us surprise (low overdrive) would consume the whole margin.
- Fix / action: none for layout; keep this as an explicit fixture gate (repo already does) and measure comparator-edge-to-last-CLK-edge on both slots.

**M-3. PG_LOCAL pull-up current sits at the TPS3702 recommended minimum.**
- Ref/nets: R87 10 k from `DVDD_3V3` to `PG_LOCAL`; U9 pins 1 (UV) and 6 (OV).
- [ds] TPS3702 §5.3: IUV/IOV recommended 0.3-10 mA, RPU 2.2 k-10 M. [calc] with one 10 k pull-up the low-level current is 3.224/10 k = **0.32 mA** (0.34 mA at 3.376 V). Only 7 % above the recommended minimum; VOL (§5.5, 250 mV at 0.4 mA and above) is still fine at 0.33 mA, so this is a margin remark, not a fault.
- Suggested fix: if a respin or a bench resistor swap is ever possible, 4.7 k-6.8 k (>= 2.2 k) gives 0.5-0.7 mA. At 4.7 k the PG release RC halves. Not needed for RC1.

### Note

**N-1. TLV9022 has no internal hysteresis; all hysteresis is the two 4.7 M resistors, and they share one node.**
- [ds] TLV9021/22 §6.4.5 "does not have internal hysteresis". [calc] R104/R129 give 9.9 mV on AVDD (assert 4.8259, release 4.8358 nominal) and 5.0 mV on DVDD (3.1258 / 3.1307 nominal), i.e. 2.6 mV and 2.0 mV at the comparator input. [repo] screened span matches.
- Because both resistors return to the shared `PG_LOCAL`, each comparator uses its "release" threshold whenever *any* detector holds PG low (for example during U18's 200 ms). That is conservative at start-up and harmless, but the per-comparator assert/release numbers in `limits-a08.json` only apply when PG is controlled by that comparator alone.
- Chatter would need ripple above those hysteresis values while the rail is inside the ~+-15 mV fault band, not in normal operation (DVDD >= 3.22 V is 60+ mV above the highest release corner).

**N-2. Expansion `BASE_PRESENT` is "base DVDD present" (R92 1 k from base `DVDD_3V3`), not "base healthy".**
- Nets: `BASE_PRESENT` (J18.8, R92, R110 47 k, R107 1 k, R126 100 k), expansion U21.A = `ROLE_IN`.
- Scenario [net]: a base-only fault (base AVDD or base PG) drops base `MODULE_OK`, which opens base U17 switches and stops Y1 through U10 MR, but expansion `MODULE_OK` stays high, so expansion U17 switch 1 stays closed to a now-undriven `REF_BUF` and U14 stays enabled with no clock. Consequence is stale/absent conversions with a floating reference through R97 10 k, bounded by the A0.5 input network, and missing DRDY on the base host path. It is not a damage path I can see.
- Using base `MODULE_OK` for `BASE_PRESENT` would create an AND-latch (each board needs the other) and deadlock; deriving it from base `PG_LOCAL` would not, but needs an extra gate. Document as accepted behaviour; do not change RC1.

**N-3. U14 `BUF_DISABLE` has no pull-up and U15 `OE` relies on R86.**
- U15 (AUP1G125): [ds] §8.1 "to assure the high-impedance state during power up or power down, OE must be tied to VCC through a pullup". R86 2.7 k from `DVDD_3V3` to `ADC_CS_N` (U15 pin 1) provides exactly that, so U15 is fine, including with U14 Hi-Z.
- U14 (74LVC541A): the TI datasheet in `sources/` (SCAS298O) has no such note; U16 output tracks VCC so OE# tracks the same rail, so the 3-state outputs can only drive up to their own VCC, which is the ADS DVDD. I could not read the Nexperia Q100 datasheet (see Unverified), so I cannot rule out a power-up note there.

**N-4. PG_LOCAL release is slow by design.** [calc] R87 10 k into Q2 gate (AO3400A Ciss 630 pF typ, `ao3400a` Table "Dynamic characteristics") and U21.C is ~6-10 us RC, so after a short true glitch `MODULE_OK`, Q2 and the dump gate recover ~10-20 us after the comparator releases. Safe direction (longer assert), but include it in the pulse-width fixture.

**N-5. SiT8008 order code and decoupling.** `SiT8008BIF11-33E-2.048000G` does not match the form printed in the datasheet's ordering example (`SiT8008BC-12-18E-66.666660D`) and the field legend is a figure, so I could not decode "F11" from the extracted text. What I could confirm: 2.048 MHz is inside 1-110 MHz (Table 1), "33" = Vdd_3.3 (2.97-3.63 V), pin 1 is OE with L = Hi-Z (Table 2), OE VIH 70 % Vdd = 2.31 V is met by R101 10 k pull-up, OE-disable current 4.2 mA max. Please confirm the full string in SiTime's part-number generator (2.5 x 2.0 mm, stability, industrial temperature, OE on pin 1, tape and reel) before ordering. Table 2 note 2 requires >= 0.1 uF at Vdd; I did not check Y1's local placement.

**N-6. Footprint geometry not independently measured.** Pin numbering and pin-1 orientation of `TI_DDF0008A` (1-4 down the left, 5-8 up the right), `Oscillator_SiT8008_2520` (pad 1 lower-left, counter-clockwise) and the generic SOT-23-x/TSSOP-x footprints match the datasheet package conventions. Pad sizes for DDF0008A (1.05 x 0.45 at +-1.3 mm, 0.65 mm pitch) and the SiT8008 land pattern were not measured against the vendor drawings, which are figures. DDF 0.65 mm pitch is fine-pitch for hand assembly.

**N-7. ADS GPIO2.** `PG_LOCAL` -> R85 1 k -> `GPIO2_PG` (U1 pin 44). Safe only while GPIO2 stays an input (ADS1299 default after reset); firmware must not set GPIOC for GPIO2 as output. Voltage is bounded by `DVDD_3V3` through R87.

**N-8. Standalone population.** R113 (1 k, `DVDD_3V3` to `SLOT2_OK`) with R111 10 k and R114 1 k gives `ROLE_IN` ~3.0 V [calc], well above the LVC1G97 input threshold. An expansion mounted by mistake still pulls `SLOT2_OK` low through its R106 100 R when its own `MODULE_OK` is low (~0.3 V against R113/R111), so a faulted expansion still gates the base; BENCH.md already tells the user to fit R113 only for a declared standalone.

---

## Pin-to-pin check (netlist vs exact package pin table): all match

| Ref | Order code / package | Pin-table source | Netlist result |
| --- | --- | --- | --- |
| U2 | TPS7A2450DBVR, SOT-23-5 | TPS7A24 Table 5-1 (fixed: 1 IN, 2 GND, 3 EN, 4 NC, 5 OUT) | IN=`U2_VIN`, EN=`DVDD_3V3`, NC=GND, OUT=`AVDD_5V` |
| U3 | TPS7A2433DBVR | same | IN=EN=`U3_VIN`, OUT=`DVDD_3V3` |
| U9 | TPS3702CX50DDCR | TPS3702 Table 4-1 (1 UV, 2 GND, 3 SENSE, 4 SET, 5 VDD, 6 OV) | UV/OV=`PG_LOCAL`, SENSE=`AVDD_5V`, SET=VDD=`DVDD_3V3` (SET >= VIH = tighter +-4 % window, Table 10-2: 4.80/5.20) |
| U13 | TLV9022DDFR, SOT-23-8 | TLV9021 Table 4-2 (1 OUT1, 2 IN1-, 3 IN1+, 4 V-, 5 IN2+, 6 IN2-, 7 OUT2, 8 V+) | OUT1/OUT2=`PG_LOCAL`, IN-=`MON_1V25`, IN1+=`AVDD_SENSE_FAST`, IN2+=`DVDD_SENSE_FAST`, V+=`DVDD_3V3`; TLV902x is open drain (§1) |
| U18 | TLV803EA30DBZR | TLV803E Table 6-1 + Table 12-1 | **No R/V pinout letter, so standard DBZ: 1 GND, 2 RESET, 3 VDD.** Netlist: 1 GND, 2 `PG_LOCAL`, 3 `DVDD_3V3`. Threshold code 30 = 3.08 V, A = 200 ms (130/200/270 ms, Table 7.6), open drain. Addendum lists A30DBZR Active, marking 330A |
| U19 | REF3312AIDBZT | REF33 Table 5-1 (DBZ: 1 IN, 2 OUT, 3 GND) | IN=`DVDD_3V3`, OUT=`MON_1V25` with C106 1 uF (Cload 0.1-10 uF OK) |
| U21 | SN74LVC1G97DBVR | LVC1G97 Table 4-1 (A 3, B 1, C 6, GND 2, VCC 5, Y 4) | B=GND, A=`ROLE_IN`, C=`PG_LOCAL`, Y=`MODULE_OK` |
| U14 | 74LVC541APW-Q100J, TSSOP-20 | LVC541A pin table (A1-A8 = 2-9, Y1-Y8 = 18-11, OE1/OE2 = 1/19) | every A->Y pairing in the netlist is the right pin pair; OE1=OE2=`BUF_DISABLE` |
| U15 | SN74AUP1G125DBVR | AUP1G125 pin table (OE 1, A 2, GND 3, Y 4, VCC 5) | OE=`ADC_CS_N`, A=`ADS_DOUT`, Y=`ADC_DOUT_BUF` |
| U16 | SN74LVC1G04DBVR | LVC1G04 (1 NC, 2 A, 3 GND, 4 Y, 5 VCC) | A=`MODULE_OK`, Y=`BUF_DISABLE` |
| U22 | SN74LVC1G17DBVR | LVC1G17 (same pin map) | A=`Y1_OUT`, Y=`CLK_DRV` |
| U10 | TPS3808G01DBVR | TPS3808 Table 5-1 (1 RESET, 2 GND, 3 MR, 4 CT, 5 SENSE, 6 VDD) | RESET=`Y1_OE`, MR=`MODULE_OK`, CT open (12/20/28 ms, §6.5), SENSE=`VBAT_SENSE`, VDD=`DVDD_3V3` |
| Y1 | SiT8008BIF11-33E-2.048000G, 2520 | SiT8008 Table 2 (1 OE, 2 GND, 3 OUT, 4 VDD) | OE=`Y1_OE`, OUT=`Y1_OUT`, VDD=`DVDD_3V3` (see N-5 for the order code) |
| Q1/Q2 | AO3400A, SOT-23 | AO3400A (1 G, 2 S, 3 D) | Q1 G=`DUMP_GATE`, D=`VREF_DUMP`; Q2 G=`PG_LOCAL`, D=`DUMP_GATE`; R116 10 R (ERJ-P08J100V) from `VREFP` to `VREF_DUMP` |
| U11 | OPA388IDBVT | OPA388 pin table (1 OUT, 2 V-, 3 +IN, 4 -IN, 5 V+) | OUT=-IN=`REF_BUF_DRV`, +IN=`REF_FILTERED`, V+=`AVDD_5V`; R96 680 R `REF_BUF_DRV` -> `REF_DRIVE_SW`; C15 22 pF on `REF_FILTERED` |
| U17 | ADG4612BRUZ, TSSOP-16 | **datasheet not obtainable here** | pinout matches the standard ADG461x TSSOP-16 map from my recollection (IN1, D1, S1, VSS, GND, S4, D4, IN4 / IN3, D3, S3, NC, VDD, S2, D2, IN2): marked unverified |

Additional netlist-vs-PCB check [net]: I parsed the saved `.kicad_pcb` and compared the net on every pad with the netlist: 636 netlist pins, 0 mismatches. That ties the schematic connectivity I used to the saved copper.

## Logic derivation from the nets (all populations)

- `PG_LOCAL` = wired-AND of "good" signals: U9.UV, U9.OV, U13.OUT1, U13.OUT2, U18.RESET are all open-drain/open-collector [ds]; one pull-up R87 10 k to local `DVDD_3V3`; Q2 gate, U21.C, R85 (to ADS GPIO2), R104 and R129 (hysteresis returns) hang on the node. Polarity: high = good. Comparator IN+ is the divided rail and IN- is 1.25 V, so OUT is Hi-Z when the rail is above threshold and sinks when below.
- `MODULE_OK` = U21 output. With B = GND, Table 7-1 reduces to **Y = A AND C** (C = L gives L for both A values; C = H gives Y = A). So `MODULE_OK` = `ROLE_IN` AND `PG_LOCAL`. R117 100 k pulls it low if U21 is Hi-Z.
- `ROLE_IN`: base = `SLOT2_OK` through R114; expansion = `BASE_PRESENT` through R107. Expansion drives `SLOT2_OK` from its own `MODULE_OK` through R106 100 R; base `SLOT2_OK` has R111 10 k down and nothing driving it from the base. Base `BASE_PRESENT` is `DVDD_3V3` through R92 1 k with R110 47 k down on both boards. No deadlock: base needs only expansion health, expansion needs only base DVDD presence.
- Levels [calc]: `BASE_PRESENT` ~3.16-3.19 V (both R110 and the expansion R126 as load); `SLOT2_OK` ~3.25 V; standalone `SLOT2_OK` 3.0 V. All are above the LVC1G97 positive threshold.
- Gating: `BUF_DISABLE` = NOT `MODULE_OK` (U16) drives both OE pins of U14, so eight bus lines (MOSI, PWDN, RESET, CLK, START, CS, SCLK, MARK) are 3-stated and the ADC side falls to R118-R123 36 k pull-downs (`ADC_CS_N` goes high through R86 2.7 k). `MODULE_OK` also closes U17 switches 1 and 2 (IN1/IN2, and IN3/IN4 are tied low so the unused switches are off), and on the base resets Y1 through U10 MR.
- DOUT: U15 passes `ADS_DOUT` only when `ADC_CS_N` is low, and `ADC_CS_N` is only low if U14 is enabled and the base drives CS low, so a gated ADC cannot drive `SPI_MISO`. U4 (TXU0304) has 5 M integrated pull-downs [ds §9.3.1], so an all-Hi-Z `SPI_MISO` is not floating.
- Clock: Y1 enabled only when U10 RESET is high, i.e. `MODULE_OK` high for >= 12-28 ms and `VBAT_SENSE` above 0.405 V. OE low gives Hi-Z, so R143 10 k keeps U22 low, then `CLK_DRV` -> R70 -> `ADS_CLK`. At the expansion U14 blocks it. `Y1_OE` also has R101 10 k to `DVDD_3V3` and feeds U7 B4 (TXU0204 B4 is an input, A4 an output: confirmed from its Table 6-1) to TP10.
- Dump path: `PG_LOCAL` low -> Q2 off -> `DUMP_GATE` pulled to `DUMP_HOLD` (R115 2.2 k, D23, C105 4.7 uF) -> Q1 on -> `VREFP` to ground through R116. `PG_LOCAL` high -> Q2 on pulls the gate to GND (2.1 mA through R115 [calc]).

## Gate behaviour with supply absent, ramping and intermediate (all from the datasheets)

| Gate (own VCC) | VCC = 0 V | VCC ramping / intermediate | Back-power and clamp paths |
| --- | --- | --- | --- |
| U21 LVC1G97 (`DVDD_3V3`) | Ioff disables outputs (§7.3.3); R117 holds `MODULE_OK` low | Specified from 1.65 V. Below that `PG_LOCAL` is already forced low by U18 (VPOR 0.7 V, VOL <= 0.3 V at 15 uA) and by R87 tracking VCC, so output stays low | Inputs have negative clamps only and are over-voltage tolerant (§7.3.4-5); `ROLE_IN` driven to 3.3 V via 1 k into an off board does not back-power |
| U16 LVC1G04 | Ioff (§7), output Hi-Z | Output follows VCC, OE# of U14 follows the same VCC | none |
| U14 LVC541A | Ioff +-10 uA at 5.5 V (§5.5) | OE# = U16 output follows VCC so outputs can never exceed their own rail; ADS shares that rail | 5.5 V-tolerant inputs; about 33 uA flows into a dead expansion `DVDD_3V3` through R108 100 k (`ADS_CS_LOCAL_N`), which is only ~33 mV across R109 1 k [calc] |
| U15 AUP1G125 | Ioff 0.2 uA at 0 V (§6) | OE pulled to VCC by R86 as the datasheet requires (§8.1) | `SPI_MISO` driven by the other slot through R54 1 k is a power-off-state output voltage <= 3.6 V, within abs max |
| U22 LVC1G17 | Ioff; base only | follows Y1 | none |
| U10 TPS3808 | VDD < 0.8 V: RESET undetermined, R101 pulls `Y1_OE` toward the same collapsing DVDD, Y1 is dead too | VDD >= 1.7 V specified | SENSE is rated 7 V independently of VDD (Table 6.1) so `VBAT_SENSE` (<= 0.68 V) is safe with VDD = 0 |
| U9 TPS3702 | UVLO 1.3-1.7 V: UV low, OV Hi-Z (§5.5 note 3) | output undefined below 0.8 V (POR); startup delay 300 us after VDD >= 2 V | SENSE/SET rated 7 V |
| U13 TLV9022 | outputs off, `PG_LOCAL` pulled to DVDD | V+ spec 1.65 V; inputs rated -0.3...6 V and may exceed V+ (§5.1 note 2) so `AVDD_SENSE_FAST` (<= 1.35 V) with V+ = 0 is safe | none |
| U18 TLV803E | VPOR 0.7 V | asserts low from 0.7 V, specified from 1.7 V | none |
| U17 ADG4612 | not verified | not verified | see Unverified U-1 |

## Thresholds, recomputed and compared with `limits-a08.json`

Node equation used (same as the repo's): rail = (Vref + Vos)(1 + Ru/Rl + Ru/Rf) - Vpg x Ru/Rf, with Vpg ~0-0.3 V for release and 2.95-3.376 V for assert.

| Item | My value [calc] | `limits-a08.json` | Comment |
| --- | --- | --- | --- |
| AVDD assert nominal / release nominal | 4.8259 / 4.8358 V | midpoints 4.8265 / 4.8356 V | agree |
| AVDD release, -40...85 C datasheet corners | 4.7912 ... 4.8801 V | screened 4.7901 ... 4.8811 V | agree to 1 mV |
| AVDD assert, same corners | 4.7818 ... 4.8711 V | screened 4.7807 ... 4.8722 V | agree to 1 mV |
| AVDD release, bench 10-40 C | 4.8093 ... 4.8618 V | not given | shows the realistic spread is ~+-26 mV |
| DVDD release / assert, -40...85 C | 3.1042 ... 3.1570 V / 3.0993 ... 3.1523 V | 3.1026 ... 3.1585 V / 3.0977 ... 3.1538 V | agree to 2 mV |
| U9 UV fall / release max | 4.7568 ... 4.8432 V / 4.8816 V | 4.7568 ... 4.8432 V / 4.8832 V | repo 1.6 mV more pessimistic |
| U9 OV rise / clear min | 5.1532 ... 5.2468 V / 5.1116 V | 5.1532 ... 5.2468 V / 5.1120 V | agree |
| U18 fall / release max | 3.0184 ... 3.1416 V / 3.1887 V | 3.0184 ... 3.1416 V / 3.1887 V | agree (TLV803E +-2 %, hysteresis 0.9-1.5 %) |
| U10 pack fall (R99 140 k, R100 10 k, VIT 0.405 V +-2 %) | 5.924 ... 6.227 V | 5.932 ... 6.219 V | I include 25 ppm/K over 65 K; difference 8 mV |
| Regulator rails | AVDD 4.9375 ... 5.0625 (+-1.25 %), 4.90 ... 5.10 (+-2.0 % stack); DVDD 3.2588 ... 3.3413, 3.234 ... 3.366 | AVDD 4.89 ... 5.11, DVDD 3.224 ... 3.376 | repo adds +-10 mV on top of a 2.0 % stack |
| AVDD start margin (U9, worst) | +17 mV (stack) / +54 mV (+-1.25 %) | 6.8 mV | see M-1 |
| DVDD start margin (U18 release max 3.1887 V) | +45 mV (stack) / +70 mV | 35.3 mV | positive in every case |
| AVDD fall after 5 us at 5 mV/us | ~2-7 mV | 5.7 mV | see M-2 |
| DVDD fall after 5 us at 20 mV/us vs 2.97 V | 3.0993 - 2.97 - 0.100 = **29 mV** | 27.7 mV | agree |

Where I disagree with the repo, it is only in tolerance conventions: the repo's resistor term (0.1625 %) is 0.1 % + 25 ppm/K over 25 K, mine uses 65 K (0.2625 %); the repo's "unscreened" reference term uses 165 K of 30 ppm/K drift. The "screened" set comes out ~equal to my datasheet -40...85 C set, so the screened margins are fair, and the "unscreened" negative start margin is a pessimistic envelope.

## What I checked and found correct

- All 17 pin-to-pin rows above, including the TLV803E variant (standard "pin 1 = GND" pinout, no R/V letter) and U9 SET strapping.
- Open-drain outputs and wired-OR: every device on `PG_LOCAL` is open-drain, pulled to the local `DVDD_3V3` (not to another board's rail), pull-up current 0.32-0.34 mA is above TLV9022/TLV803E/TPS3702 VOL requirements. The shared node is also the hysteresis feedback source, and that is the right (positive) sign.
- `MODULE_OK` truth table and its fan-out: U16, U17 IN1/IN2 (IN3/IN4 grounded), U10 MR (base only), R106 (expansion only), TP9, R117.
- Both-ways fail-low: a missing/open `SLOT2_OK` or `BASE_PRESENT` contact makes `ROLE_IN` low (R111 on base, R126 on expansion), so an open stack contact cuts the board.
- BOM FIT/DNP: `bom-a08-slot1-base.csv`, `bom-a08-slot2.csv`, `bom-a08-standalone.csv` vs the netlist `Variant` field and `Candidate_MPN`: **0 FIT/DNP or MPN mismatches over 202 rows per file** [net]; expansion correctly DNPs U10/U22/Y1/U11/R96/C15/U7/U4/U5/U8/R92/R99-R101/R111-R114/R143/R70/R71 and fits R81/R82/R84/R106/R107; base DNPs R106/R107/R113/R81/R82/R84; standalone fits R113 plus the base set. Test points TP1-TP11 are not in the BOMs (expected).
- Clock enable chain: `Y1_OE` pull-up, Hi-Z output kept low by R143, U22 as a Schmitt buffer (rise/fall < 2 ns, duty 45-55 %), 2.048 MHz inside the ADS1299 1.5-2.25 MHz window (§7.3).
- DOUT gate and AUP1G125 OE pull-up requirement.
- Q1/Q2: Vgs(th) 0.65-1.45 V (min 0.65 V is above U18/U9 VOL <= 0.3 V, so PG low always turns Q2 off); gate-source +-12 V rating vs about 4.7 V on `DUMP_GATE`.
- Regulator output capacitance: U2 `AVDD_5V` 43 uF nominal and U3 `DVDD_3V3` 14.2 uF nominal [repo] are within the TPS7A24 1-100 uF rule and its "effective <= 50 uF" recommendation (§8.1). U2 EN on `DVDD_3V3` and U3 EN on `U3_VIN` are within VEN(HI) 0.9 V / abs max 20 V.

## Unverified (could not read the datasheet; not findings)

- **U-1. ADG4612 (U17).** analog.com refused or timed out for the datasheet. Not confirmed here: logic polarity (IN = 1 closes the switch for the ADG4612 variant), VINH at 3.3 V logic with VDD = `AVDD_5V`, and S/D behaviour when VDD = 0 V while `REF_BUF` sits near mid-supply. If the S/D pins have an ESD diode to VDD, a dead expansion could be back-fed from `REF_BUF` for the time until the base releases its own switch. The repo cites the part's powered/unpowered behaviour in `A0_8_ARCHITECTURE.md`; please confirm the numbers against the ADI Absolute Maximum table before ordering.
- **U-2. Nexperia 74LVC541A-Q100 (U14).** nexperia.com returned HTTP 403. I used the TI SN74LVC541A as the function reference (pin table, Ioff, 3-state). Please compare the Nexperia pin table, Ioff and any "power-up 3-state" note to the TI one.
- **U-3. SiT8008 order code decode** (see N-5) and the vendor land-pattern drawings (N-6).

## Not covered

No physical measurement, no ERC/DRC run, no layout/placement review (decoupling placement of Y1, U13 and U19 and ground return were not examined), no timing measurement. Dynamic claims rely on datasheet typical/maximum values and the repo's own model; they stay fixture gates.
