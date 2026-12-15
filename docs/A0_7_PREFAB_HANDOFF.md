# A0.7 pre-fabrication revision

Baseline `9248e4ffb870bda6a9f56426a7d55086bb69d47c`. The two-board build plan is one base and one expansion. The same schematic and slot populations cover one or three boards. The base is the top board. Stack with power off. All physical qualification uses dummy signals. Electrodes stay off people.

**Fabrication hold.** The saved PCB passed both KiCad 10.0.7 DRC runs with zero errors,
warnings, unconnected items, schematic parity issues and exclusions. This includes the saved
zone fill and a fresh fill. The new review archives come from this PCB. Release still requires
actual jack and plug fit (V-07) and approval of the fabricator's production files.

| Current evidence | Result |
| --- | --- |
| Circuit and BOM | ERC 0 errors and 0 warnings, 277/277 pin and net assertions, 181/181 pad and footprint assertions, 92/92 interface assertions, 7/7 BOM and placement files fresh. |
| Clock and socket copper | 2520 top-view pin map, short top-side C70 and R70 routes and all eight straight jack links pass. The C70-to-Y1 power pad centers are about 3.13 mm apart. |
| Copper and stack gates | Routing 35/35 and mechanics 34/34. The two-pin courtyard, track overlap, minimum segment length, AVDD single-via cut and fast-net projection checks pass. In1 is a continuous ground plane with zero signal tracks. U13 and R112 clear the stack sockets. The model's least clearance after tolerance and assembly margin is 0.10 mm at J18. |
| Local CAM readback | Nine Gerbers, all 16 plated 4.20 × 2.10 mm slots, four Ø3.20 mm unplated mounting holes and 485 via drills. No via drill reaches a mask opening or its 0.15 mm clearance envelope. Production-file approval remains open. |

[Saved board](../hardware-a0.7/kicad/neuronic_a07.kicad_pcb) ·
[CAD and CAM results](../hardware-a0.7/validation/prefab-a07.json) ·
[Assembly review](../hardware-a0.7/validation/previews/prefab-assembly-a07.pdf) ·
[Location reference](../hardware-a0.7/validation/previews/prefab-location-reference-a07.pdf) ·
[Dimensioned board and stack section](../hardware-a0.7/validation/previews/prefab-fit-a07.png)

[Bare-board review archive](../hardware-a0.7/fabrication/A0.7/Neuronic-A0.7-bare-board-review.zip) ·
[Hand-assembly archive](../hardware-a0.7/fabrication/A0.7/Neuronic-A0.7-hand-assembly.zip) ·
[Source and archive hashes](../hardware-a0.7/fabrication/A0.7/manifest.json) ·
[Shopping list](procurement/A0_7_LAYOUT_CLOSE_SHOPPING_LIST.md)

### Layout changes

U13 moved outside the J19 stack clearance and R112 moved to the top side clear of J18. U17
and R104 also moved clear of the socket envelope. R92 and R110 sit below J18, R54 and R86
are nearer U15, and U16, R81 and TP11 moved locally to clear routes. J18 pins 4 and 7 use
rotated thermal reliefs and pass the existing two-spoke rule. The REF switch, ADC marker
and buffer-disable vias near component pads were shifted to clear the plotted solder-mask
openings by the conservative CAM check.

All 17 opens closed. The routing ties the base pilot and buffer disable to their destination
pads and completes the ADC control fanout. At the 0.30 mm B.Cu-to-In2.Cu projection
threshold, SPI SCLK and `MON_1V25` have 0.00 mm projected overlap. The local ADC clock
and shared SPI SCLK run within that distance of `ADC_CS_N` for about 1.68 and 1.81 mm,
respectively, below the 2.00 mm limit. These are geometric measurements from the saved CAD.
The bench plan below covers coupled noise, ringing and the control signals' fault timing.

| Finding | Implemented change | Evidence and remaining check |
| --- | --- | --- |
| FIN-02 | 11.00 mm socket pitch, inward offset front holes, 94.00 × 100.00 mm outline | CAD geometry verified separately from plug geometry. The limit is a 10.6 mm wide plug or boot. V-07 requires actual matched samples. |
| FIN-05 | Local U3 on every slot, local pin guards, active-high slot-ready returns and a base pilot | Missing power or a required ready contact removes the fitted slot's ready signal. Exercise intermediate rail and ground states with P-09. |
| FIN-06 | Fast local AVDD monitor and input guard, base clock holdoff and a separate host fault wire | Model and component timing below. Measure every 20, 50 and 200 µs and 2 ms case, with final-edge timing and epoch rejection, in P-05. |
| FIN-09 | Diode-isolated regulator inputs with reverse bypasses, active VREFP discharge | The tested target is +0.25 V at each of the three differential measurements. P-03 still needs assembled waveforms. |

## Sockets and stack

The saved outline spans `(50,50)–(144,150)` in KiCad mm. From BIAS to REF the jack signal centers are at `x=67.026` and `y=61.5, 72.5, 83.5, 94.5, 105.5, 116.5, 127.5, 138.5`. Each signal hole is Ø2.10 mm. The two retention slots per jack are centered at `x=56.866`, offset ±2.54 mm in Y, with a 4.20 × 2.10 mm plated slot and 5.00 × 2.90 mm oval land. A centered 12 mm row would overlap both original end holes in CAD. At 11 mm the existing upper front hole would leave 0.035 mm from the retention land to the modeled hardware.

H1 and H4 are now `(61,54)` and `(63,146)`. The rear holes remain `(140,54)` and `(140,146)`. All four are Ø3.20 mm unplated. The inward moves keep the outline and 2 mm asymmetry. Update any alignment jig to these centers. The standoff model uses Würth 971120324 and 971100324, 5.5 mm across flats and a conservative 3.475 mm corner radius including 0.30 mm allowance. Check the owned M3 nuts fit within the same envelope. Nearest plated retention land to hardware is 0.92 mm. Nearest retention drill to the mounting bore is 3.19 mm, and the slot drill is 4.77 mm from the board edge. Housing side clearance at the end jack is about 0.53 mm with 6.70 mm maximum width and ±0.15 mm placement allowance. Verify the real housing wings, nut corners and tab fillets. A taller or wider stack would require a new jig and a refreshed board quote. [Baseline mechanics and exact jack drawing](reviews/a0.7-final-9248e4f/T6-fabrication.md)

The Sinelink black three-terminal **81000000040** drawing gives 10.15 ±0.30 mm signal-to-tab, 5.0 ±0.2 mm tab spacing, 1.2 ±0.10 × 0.50 ±0.05 mm tabs, 6.3 ±0.2 mm shroud OD and 4.6 ±0.2 mm shroud bore. Its pin is 1.5 mm nominal with +0.11 mm tolerance, recessed 2.0 ±0.5 mm. Face projection is about 0.52 mm on nominal geometry. Tolerance and joint play can bring it flush or slightly recessed. The 12 mm standoff gap and 1.6 mm board give 13.6 mm row pitch, with 13.24 mm modeled minimum at ±0.20 and ±0.16 mm. Allowing 0.40 mm total clearance, the provisionally supported envelope is **10.60 mm wide and 12.84 mm high**, including boot and its seated sweep. This assumes aligned insertion and the plug shoulder staying outside the shroud/board edge. Confirm the full grip/boot profile, nose OD/length, receptacle depth and overlap with the actual board edge. The lead listing leaves these dimensions open. [Sinelink gallery drawing](https://s.alicdn.com/@sc04/kf/Hc2c36da69da346958785d2faa3c487b49.png) · [Sino-k SGE227DN listing](https://www.sinokmed.com/products/eeg-cable-10-leadwires-golden-plated-cup-electrodes-din-1-5mm)

**V-07 stays open.** Use two exact jack and lead samples in an 11 mm jig, and repeat with both rows at the minimum measured stack pitch. Confirm full seating, unobstructed boot, tab retention after repeated mates and continuity to the signal tail with isolation from the retention tabs. Count at least 14 compatible leads for the two-board build. The listing conflicts on ten versus 22 leads.

## Local rails and stack interlock

Every slot fits U2 and U3. Both original VBAT contacts and the multiple GND contacts carry power. J18.5 and .6 are now `SLOT2_OK` and `SLOT3_OK`; J18.8 is `BASE_PRESENT`. Use a matching pre-fab stack throughout. The older layout placed a 3.3 V feed on J18.5/.6. J19 retains the shared REF and the optional BIAS feedback pin with its original DNP links. Only the base drives REF and BIAS.

| Slot | Fit these links | J20 on the base |
| --- | --- | --- |
| 1 base | R80 / R83 | One board, shunt 1–2 and 3–4 |
| 2 expansion | R81 / R84 / R106 | Two boards, shunt 3–4 only |
| 3 expansion | R82 / R83 / R84 / R107 | Three boards, both shunts open |

U9 checks the local AVDD window, U13 supplies the faster undervoltage path and U18 checks local 3.3 V. All three are open-drain sinks on `PG_LOCAL`. R92 sources the base pilot through 1 kΩ and R110 provides 47 kΩ to ground per PCB. At the assumed 3.26 V base supply and three installed R110s, nominal pilot high is 3.06 V before leakage, against the LVC gate's 2.0 V high requirement. A disconnected pilot falls locally low. U21 requires both local PG and pilot, then the fitted R106 or R107 sends that slot's ready signal. At the base, R111/R112 pull either absent return low, and U20 ANDs both required returns and local good. With a 10 kΩ pull-down and 100 Ω link, a healthy U21 output at its conservative 2.4 V logic bound yields about 2.38 V at U20, with ~0.38 V margin. A power-off leakage allowance of 10 µA yields 0.10 V at a single return pull-down. The base-only J20 bypasses explicitly account for expected empty slots. Check jumpers and count against firmware before power. An incorrectly bypassed fitted slot defeats its hardware presence check.

U20 drives `STACK_PG` through R105 4.7 kΩ. U12 can pull that node low during low VBAT. At 3.34 V the resistor limits current to 0.72 mA before the internal MR pull-up. U10 monitors base DVDD and the `STACK_PG` input. Its EP release delay is 12–29 ms with CT open after a recognized fault. U7 translates Y1_OE to `HOST_RUN_OK` at TP10 while IF_EN is high. R124 and a host-side pull-down make unpowered or open signalling low. [TPS3808 EP](https://www.ti.com/lit/ds/symlink/tps3808-ep.pdf) · [U21 logic](https://www.ti.com/lit/ds/symlink/sn74lvc1g08.pdf) · [U20 logic](https://www.ti.com/lit/ds/symlink/sn74lvc1g11.pdf)

### Path audit and P-09

- **CLK, SCLK, MOSI, START, RESET, PWDN, CS and MARK.** U14 SN74LVC541APWR uses local DVDD only and sees the shared nets at 5.5 V-tolerant inputs. When MODULE_OK drops, U16 disables U14. ADC clock/control and MARK have local pull-downs, and ADC CS has a local pull-up. A 39 kΩ pull gives ≤0.394 V of offset with a 10 µA leakage allowance and 1% pull tolerance. The local 100 kΩ pre-CS pull can feed at most 34 µA from a live 3.34 V bus if local DVDD is absent. R109 1 kΩ sinks this contribution and other port leakage. The zero-supply Ioff specification is up to ±10 µA per tested port. U14 is specified from 1.65 V and advertised with Ioff at 0 V. Intermediate voltage and externally lifted ground are physical capture cases. [U14 electrical limits](https://www.ti.com/lit/ds/symlink/sn74lvc541a.pdf)
- **DOUT/DRDY and host.** U15 SN74LVC1G125DBVR connects DOUT through R54 1 kΩ only when ADC_CS_N is low. It isolates a dead module from a live MISO wire at zero DVDD. A healthy local CS defaults high with IF_EN disabled. Only the base DRDY passes through U5, and the other TP3 pads remain local. U4/U5/U7 retain two-supply power-off isolation in their specified rail states. With host off, J11.11 falls and the translators isolate. With EEG off, VCCB falls and R49 holds OE down. DC ground continuity persists through J11.1. During partial supply use IF_EN low and verify local voltages. [U15 Ioff](https://www.ti.com/lit/ds/symlink/sn74lvc1g125.pdf) · [TXU0304](https://www.ti.com/lit/ds/symlink/txu0304.pdf)
- **Shared REF and marker.** U17 ADG4612BRUZ opens the local R97 leg and the base R96 source leg when MODULE_OK is low. Its analog terminals provide power-off protection under the specified grounded conditions. The R97 10 kΩ branch still bounds current to ≤0.47 mA with REF at 4.7 V even if the switch conducts unintentionally and the receiver is at zero. The reverse route from a driven REF bus to U11 is opened independently by the other U17 channel. Keep external equipment away from that bus during power-off tests. P-07 measures the added switch resistance, phase, shared noise, and reconnection transient. J17 is a dry contact only. An external voltage can still enter the base via its D16 clamp. Leave J17 open for the first build. [ADG4612](https://www.analog.com/media/en/technical-documentation/data-sheets/adg4612_4613.pdf)
- **Contact and ground cases.** A single redundant VBAT or GND contact opening should leave a good stack when all voltages are in range. Either required ready return or the expansion's pilot contact opening must suppress ready. Open both VBAT contacts with ground retained, then test a local U3 supply/output loss on the expansion with VBAT held, along with delayed AVDD/DVDD, host-first and expansion-first ramps. There is no shared DVDD feed to bridge. In the all-ground-open case the module can float through the signal protections or an external fixture. Ground offsets beyond input ratings remain an unresolved whole-system fault case. The controlled P-09 test tests the return loss with driven paths isolated before applying them one at a time.

Start P-09 on a separable, source-limited bench fixture with dummy signals and IF_EN low. Keep CLK, SPI/control and REF disconnected initially and limit each later forced-drive trial to ≤1 mA per branch. Begin at a conservative total current limit near 50 mA for one board or 90 mA for two and observe the actual inrush before increasing it. Record local AVDD, DVDD, PG, pilot and slot return, TP9, Y1_OE, both TP2/TP11 clocks, TP10 and current through each isolated drive path. Across each controlled missing-rail case confirm local pin voltages stay inside ADS1299 §7.1, the affected ready return is ≤0.8 V and the base stops indicating ready. Record the temporary AVDD−DVDD difference and ADC voltage on partial ramps. Require dry re-mate, recovery and a new synchronized epoch. Check one and three slots before relying on those populations. [ADS1299-x §7](https://www.ti.com/lit/ds/symlink/ads1299.pdf)

## Fast dips, Y1 and P-04/P-05

U13 TLV9021DBVR compares the 33.2 kΩ / 11.5 kΩ AVDD divider to U19 REF3312AIDBZR at 1.25 V. R104 feeds back PG_LOCAL through 4.7 MΩ. The trip equation is `AVDD = (Vref + error) × (1 + R102/R103 + R102/R104) − PG_LOCAL × R102/R104`. Nominal falling is 4.844 V and nominal rising is 4.868 V. With ±0.1% divider resistors, ±1% R104, ±0.45% reference allowance and ±3 mV effective comparator offset/threshold allowance, the corner model gives **4.803–4.887 V falling and 4.825–4.908 V rising**. Refine the thresholds on the actual device lot. From a 4.9375 V healthy LDO minimum, budgeting 15 mV ripple/copper drop leaves a 4.9225 V healthy floor and about 15 mV to the highest release corner. U9 remains the separate slower OV/UV window. [REF33](https://www.ti.com/lit/ds/symlink/ref33.pdf) · [TLV9021](https://www.ti.com/lit/ds/symlink/tlv9021.pdf) · [TPS3702](https://www.ti.com/lit/ds/symlink/tps3702.pdf)

The new base Y1 is **SiTime SiT8008BIF11-33E-2.048000G**, 3.3 V, 2.048 MHz, ±20 ppm. The 2520 footprint uses **1.10 × 1.00 mm** lands at **1.90 × 1.50 mm** center spacing. With the body's long axis horizontal and component viewed from above, the marked lower-left land is pin **1 OE**. Lower right is **2 GND**, upper right **3 OUT** through R70 100 Ω and upper left **4 DVDD** next to C70 100 nF. The F.Fab chamfer and assembly dot mark pin 1. The standard pad pattern leaves about 0.25 mm outer toe. Inspect first solder joints under magnification and qualify the 2520 no-lead process on a spare board. The prior 5032 case cannot use these lands. [SiTime pin map and timing](https://www.sitime.com/datasheet/SiT8008#page=2) · [Land pattern](https://www.sitime.com/datasheet/SiT8008#page=10)

- **Startup.** SiTime T_start is ≤5 ms from 2.97 V, and T_oe is ≤100 ns + 3 periods = **1.565 µs** at 2.048 MHz under its stated conditions. U18 and U10 hold startup until valid supplies and release delays. Check Y1.4 reaches its range, Y1.1 stays low until ready, and Y1.3 and all local clocks start at 2.048 MHz. Leave START low until reset/configuration. Check the actual frequency against ±20 ppm using a calibrated counter over a suitable gate time. Correlate cold start and warm OE recovery.
- **Clock cut.** Near a falling threshold the TLV9021 and U10 publish typical timing under specified overdrive/pulse loads. U16/U14 supply a fast local disconnect. A first-order 39 kΩ × 25 pF model takes about 1.57 µs to discharge a worst-phase local high to 0.2 DVDD. On the shared side, R71 100 kΩ with bus load of 20/45/75 pF gives 2/4.5/7.5 µs time constants after Y1 goes high impedance. This charging/discharge estimate sets probe expectations. Scope the actual far ADC's threshold crossings and distinguish a single final fall from additional edges. LVC switching maxima apply at their tested load. Small-overdrive comparator delay, bus loading and U10 short-pulse recognition make the end-to-end delay a bench bound.
- **Strict floor and bounded pulses.** P-05 requires the clock never to produce another edge below 4.75 V across the 0.1 V/s ramp and controlled collapses/dips with valid DVDD, AVDD falling ≤5 mV/µs across the threshold band, and acceptable scope captures. From a 4.80 V low trip corner this gives ≥10 µs before the floor. Use an engineering allocation of ≤5 µs from threshold crossing to the last edge at every ADC and reject any edge below the floor. With the ramp at 5 mV/µs, 5 µs consumes 25 mV. Separately test 20/50/200 µs and 2 ms dips with a 4.55–4.70 V plateau and specified slopes. Use a current-limited fixture and capture phases around both master clock and DRDY. For fast steps across 4.75 V, a finite-delay circuit can allow conversion edges before it reacts. Those cases require fault capture, no accepted samples over the affected interval, and documented measured shutoff delay. Keep the step case open if it escapes the host indication.
- **Restart.** Verify TP10 falling before committing buffered data. End the capture epoch and discard the final complete, partial and uncommitted suspect records on both slots. Disable IF_EN, log raw counters/flags, check recovered supplies and wait for stable TP10 and all clocks. Use a new epoch, one common reset and synchronized configuration/START. Verify 21-byte data frames, slot code, GPIO2, and aligned TP3 traces on restart. Raise the usable rate only after far-end P-04 verifies thresholds, timing and ringing.

U12's 140 kΩ / 10 kΩ divider raises nominal VBAT falling to 6.075 V. With ±2% threshold, ±0.1% resistors, ±25 nA SENSE bias and 3% high hysteresis, the model gives ~5.94–6.22 V falling and up to ~6.40 V release. Measure for the actual U12 lot. Probe on the PCB after F1, D10 and SW1. Budget up to 0.40 V on each added isolation diode, 0.08 V local distribution loss and the LDO dropout at load. Anchor any cutoff to the loaded pack and the weakest cell.

### Routed control and monitor measurements

In P-04, scope the shared SPI SCLK and the far `ADC_SCLK` with CS active. Record high and low levels, edge settling, and timing against MOSI and DOUT at 1 MHz. Use a short probe ground and record its loading. Compare `MON_1V25` at U13 pin 4 with SPI idle and in a burst, then repeat with the Wi-Fi radio active. Correlate any clock-synchronous disturbance with `PG_LOCAL`, the local clock and TP10. In P-09, observe `BASE_PRESENT` and `BUF_DISABLE` where each enters the local guard, then verify the ADC-side CS, RESET, START, PWDN and clock on loss and recovery of each required slot or rail. Record captures before increasing the SPI rate or relying on the readiness signal.

## Shutdown and P-03

D21/D22 PMEG2010ER,115 feed isolated `U2_VIN` and `U3_VIN` through C20/C22 reservoirs. D19/D20 use the same low-forward-drop part from each OUT back to its own IN. These bypasses reduce internal reverse current and keep charged outputs from feeding a collapsed shared VBAT feed through the regulators. U2 EN uses local DVDD. In a source collapse the reverse current needed to support an isolated VIN is primarily leakage and its input-side load. Budget <1 mA for the bounded case, directly measure the assumed leakage/current and the diode drop. The manufacturer IF/VF typical cold curve is the temperature sensitivity check. Its 25 °C maximum VF tests are at materially higher currents and its reverse leakage is temperature dependent. Neither is a guaranteed +0.25 V clamp at every fault current. Measure OUT−IN at both LDOs on every slot, including base U3, during abrupt SW1 open, pack collapse and either branch dying first. A forced short directly across a local VIN reservoir falls outside this isolated-input case. [PMEG2010ER Figures 4–5](https://assets.nexperia.com/documents/data-sheet/PMEG2010ER.pdf#page=5) · [TPS7A24 §8.1.4](https://www.ti.com/lit/ds/symlink/tps7a24.pdf)

Q2 holds the Q1 gate low when local PG is good. PG loss disables the ADC controls and releases Q1 through R115 from the D23/C105 stored gate supply. Q1 and R116 10 Ω pull VREFP down locally. D17 remains a backup path. Its forward voltage at a real transient current can exceed 0.30 V. The first-order discharge target uses at most 52.8 µF, at most 10.5 Ω in R116 and 0.1 Ω for Q1 and copper. This gives τ ≤0.56 ms, peak capacitor energy ≤0.55 mJ at 4.55 V, and about 0.48 A worst initial pulse with R116 low. The ADS reference must power down when Q1 conducts. Confirm PWDN timing and no sustained Q1 load. For ordinary source loss the bounded model assumes Q1 reaches useful drive within 25 µs of lowest AVDD trip and AVDD decays no faster than a 0.80 ms exponential once tripped. At 4.80 V trip, AVDD is ≥4.65 V at Q1 turn-on, above the 4.55 V initial VREFP, and VREFP then decays faster. C104 assists AVDD hold-up. Check its effective capacitance and U2's 1–50 µF effective stability guidance including all decoupling. At power-off, capture DUMP_GATE, PWDN, VREFP, AVDD and VIN/output rails with common timing. Require Q1 stays driven through discharge and no stale VREFP after rapid restart. The 0.80 ms rail envelope and 25 µs switch time are design targets for measurement. [AO3400A](https://www.aosmd.com/sites/default/files/res/datasheets/AO3400A.pdf) · [BAT54 limits](https://assets.nexperia.com/documents/data-sheet/BAT54.pdf) · [ADS1299 §7.1](https://www.ti.com/lit/ds/symlink/ads1299.pdf#page=7)

**Pass at +0.25 V maximum** for VREFP−AVDD, U2.OUT−U2.IN and U3.OUT−U3.IN with probe uncertainty included. This leaves 50 mV against the +0.30 V ratings. Retire the earlier +0.45 V target. Record rail slew, discharge current, minimum gate reservoir voltage, hot and cold lot behavior and restart at closely spaced off/on intervals. Use a known passive fixture before testing any case capable of exceeding a device voltage or current rating.

## S3-Zero and protected shared pack

```text
Six AA holder
    + -- fuse at holder / protected split -- EEG branch fuse/limit -- keyed J12
    |                                          F1, D10, SW1 on base
    + -- same protected split --------------- buck branch fuse/limit -- 5 V buck -- S3-Zero 5 V/VBUS
   GND -- common star near split -- separate return to EEG J12 and separate return to buck
S3-Zero 3V3, GPIO and GND -- detachable keyed J11 harness and TP10 sense lead
USB service -- remove the whole S3-Zero carrier, including buck leads and every EEG contact
```

Minimize unfused exposed wire before the first fuse. Keep the holder split and fuse joints insulated and strain-relieved. Size the common fuse and wiring for both branches and actual pack prospective short current, and each branch for its own conductors and measured inrush. Budget roughly 0.10 A EEG peak and up to 0.7 A buck input during low-pack bursts until measured. Keep F1 on the PCB. Route the buck's radio return directly to the star with its own pair. J11 ground provides the GPIO reference. Measure the return voltage at J11 so radio current stays in the supply return. A fuse or current-limited branch close to the split protects the connector leads upstream of the board's F1.

Select a buck that regulates **5.0 V across at least 6.0–10.2 V input** with sufficient duty cycle at the low end, at least **500 mA usable output** and preferably ≥0.75 A continuous rated output and ≥1 A short transient capability. With 80% efficiency and 0.65 A at 5 V the input is 0.68 A at 6.0 V. Use a planning pack range of 6.0–10.2 V loaded and expect the EEG threshold to end useful operation earlier, around 6.6–7.3 V at the split depending on wiring and the PTC. Measure voltage across all six cells under load. Stop on the first weak cell reaching its maker's cutoff, and require a controlled buck undervoltage cutoff with hysteresis before losing 5 V regulation. The exact buck, fuse values and cutoff depend on the pack/load captures and remain open. Measure a load step from idle to 500 mA and actual Wi-Fi bursts at fresh and depleted pack settings. Initial targets are 4.75–5.25 V on the S3-Zero 5 V pin and stable EEG VBAT, AVDD/DVDD and raw noise. [Waveshare power FAQ](https://docs.waveshare.com/ESP32-S3-Zero/FAQ)

The S3-Zero 5 V pad is wired to USB-C VBUS and feeds the onboard 3.3 V regulator. The S3-Zero 3V3 pad supplies the EEG host-side buffers. All controller contacts, including buck positive and return, J11 and TP10, must break before USB can mate. Enclose the USB opening while docked and size the plugged cable body to stop the carrier before any dock contacts engage. Verify all permutations unpowered. Initially program the bare, fully disconnected controller and remove USB before wiring and battery power. [Waveshare board schematic](https://files.waveshare.com/wiki/ESP32-S3-Zero/ESP32-S3-Zero-Sch.pdf)

| EEG connector | S3-Zero pad | Direction and reset setup |
| --- | --- | --- |
| J11.1 / .2 | GND / unwired key | Check polarity and continuity before mating |
| J11.3 / .4 | GPIO4 / GPIO5 | SPI clock and MOSI outputs, preload low |
| J11.5 | GPIO6 | MISO input with pull-down |
| J11.6 | GPIO7 | CS1 output, preload high |
| J11.7 | GPIO8 | DRDY input, pull-down and falling-edge interrupt |
| J11.8 / .9 / .10 | GPIO9 / GPIO10 / GPIO11 | RESET_N, START and PWDN_N outputs, preload low |
| J11.11 | 3V3 | S3-Zero output to the host-side buffers |
| J11.12 | GPIO12 | IF_EN output, preload low, PCB R49 defaults low |
| J11.13 / .14 | GPIO13 / unwired | CS2 output high at init. Leave .14 unwired for two boards. |
| TP10 | GPIO14 | Separate 3.3 V RUN_OK input, pull-down and falling-edge fault latch |

The pads appear on the board pinout and use GPIO matrix or normal GPIO as needed. The map avoids S3 straps GPIO0/3/45/46, native USB GPIO19/20 and the onboard LED GPIO21. These application pins start with their output drivers disabled at reset. Start SPI mode 1 at 1 MHz with manual selects. The spare GPIO14 is on the auxiliary row, so plan one soldered sense wire in the detachable harness. Use short bench jumpers at common ground after continuity checks. The eventual harness is a keyed WR-BHD mate with strain relief and a captive pin-2 blank. J11.14 is a different direction on A0.6. For a third board verify cable identity and slot 01 before any drive on an eventual CS3 GPIO. [Waveshare pinout](https://docs.waveshare.com/ESP32-S3-Zero) · [Espressif hardware design checklist](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html)

## Order delta and gates

Keep one ADS1299-6PAG in each cart. The Mouser cart already has U12 and the two long ESQs. Increase the short ESQ-106-13-G-D quantity from two to three so one is available for soldering practice. Its dated cart price was €3.12 before VAT. Replace the DigiKey 5032 backorder with one Mouser 788-88BIF1133E248G. Use the Geyer 5032 on the practice footprint. [Reconciled shopping list](procurement/A0_7_LAYOUT_CLOSE_SHOPPING_LIST.md)

Use the owned jumpers for first bench wiring and keep J17 unplugged. Fit the two cart shunts at SW1 and J20 pins 3–4. The later detachable harness uses keyed mates, strain relief and a removable TP10 connection. The protected split and buck need bench checks. The two-board fit count is 14 black Sinelink 81000000040 jacks and 14 compatible leads, pending sample fit.

The fitted PCB delta adds two each of TLV9021DBVR, SN74LVC541APWR, SN74LVC1G125DBVR,
SN74LVC1G04DBVR, ADG4612BRUZ, TLV803EA30DBZR, REF3312AIDBZR and SN74LVC1G08DBVR,
one SN74LVC1G11DBVR and one 61300421121, plus eight PMEG2010ER,115, four AO3400A
and the revised passives. Add one TPS7A2433DBVR for the expansion (€0.74 in the
dated cart). Remove two fitted BAT54 positions from the old diode interlock
and two from the old LDO clamps. The gate reservoir adds two BAT54s on the new
design, so final BAT54 count comes from the BOM. Confirm the new IC lines,
including the REF switch, and price the passives by the grouped BOM.
Indexed planning prices are €0.88 each for the octal buffer, €0.27 for the
base AND and €0.36 each for the Schottkys using the Lithuanian store index.
Those three line groups total about €4.91 before VAT. Dispatch dates and the
remaining line prices are open. [DigiKey octal buffer](https://www.digikey.bg/en/products/detail/texas-instruments/SN74LVC541APWR/377514)
· [DigiKey AND gate](https://www.digikey.bg/en/products/detail/texas-instruments/SN74LVC1G11DBVR/637182)
· [DigiKey diode](https://www.digikey.lt/en/products/detail/nexperia-usa-inc/PMEG2010ER-115/2119861)

**Fabrication acceptance.** Hold the order until V-07 passes and production CAM confirms finished 94 × 100 mm, 1.60 mm four-layer JLC04161H-7628 FR-4, 1 oz outer/0.5 oz inner, ENIG 1 µin, 16 plated slots, all round plated and unplated holes, actual via-mask treatment and readable legends. Prefer the plotted tented vias if offered. If the fab quotes untented, inspect every exposed area in the actual production files before approval. Set Confirm Production File on and hand assembly only. [JLCPCB capabilities](https://jlcpcb.com/capabilities/pcb-capabilities)

**Bench acceptance.** Confirm V-08 and the F1 iron process with exact coupons. Verify V-09 keyed harness and service exclusion and V-10 actual stacked height/continuity. Run P-03, P-04, P-05, P-08 and P-09 under controlled power, then verify P-01, P-02, P-06 and P-07 with dummy signals. All scope, fit, firmware and complete-instrument results remain pending.

