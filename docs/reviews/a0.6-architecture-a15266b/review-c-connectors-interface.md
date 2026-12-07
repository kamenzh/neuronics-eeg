# A0.6 architecture review (c): connectors, J11/P4 interface, harness, jack column, J17

- Reviewer: independent delegate, GitHub Copilot (model "auto"), read-only
- Target: `docs/A0_6_ARCHITECTURE.md` at commit `a15266bb1a94e4dac9835adbe952fd498df40de7`, branch `a0.6/dual-ads1299-6`
- Date: 2026-12-06 (UTC)
- Preserved verbatim below, except that the reviewer's local file links were shortened to file and section names. Dispositions are in the architecture record, not here.

---

**Review target:** verified HEAD `a15266bb1a94e4dac9835adbe952fd498df40de7`. Read-only review.

## Findings

**A06-R1 — Blocker / high / demonstrated defect**
**Location:** A0_6_ARCHITECTURE.md §B6, `CS1/CS2`, R30/R130/R56/R57.
**Primary source:** TI ADS1299 datasheet, §11.1 "Power-Up Sequencing," p.69: "Before device power up, all digital and analog inputs must be low. At the time of power up, keep all of these signals low until the power supplies have stabilized."
**Mechanism:** Both CS inputs are held high by R30/R130 and/or R56/R57. This directly conflicts with the ADS1299 power-up requirement. The 100 kΩ values do not provide a low power-up state.
**Corrective action/test:** Default CS low until DVDD/AVDD are stable and PWDN/RESET sequencing is complete, then firmware raises CS before deasserting PWDN/RESET. Measure CS1/CS2 versus DVDD during a cold start and brownout.

**A06-R2 — Medium / high / missing evidence**
**Location:** A0_6_ARCHITECTURE.md §B5, J11 pins 5, 7, 14 and P4 GPIO22/28/49.
**Primary source:** ESP32-P4 datasheet v0.7, Appendix A Table 6-1, pp.94–96. GPIO20–31 and GPIO49–52 have blank reset/pull settings; GPIO32/33 show input enabled only.
**Mechanism:** MISO and both DRDY lines rely on firmware-configured pull-downs. At P4 reset, before firmware runs, their A-side outputs are also disabled by IF_EN/EEG-side TXU OE, so the P4 inputs can float.
**Corrective action/test:** Confirm P4 reset-strapping and GPIO matrix state from the board's actual ESP-IDF version. Configure pull-downs before attaching interrupts or enabling IF_EN; scope GPIO22/28/49 during reset and boot.

**A06-R3 — High / high / missing evidence**
**Location:** A0_6_ARCHITECTURE.md §B5, P4 GPIO header pads.
**Primary source:** Waveshare GPIO Allocation (https://docs.waveshare.com/ESP32-P4-WIFI6-DB) and V1.0 schematic (https://github.com/waveshareteam/ESP32-P4-WIFI6-DB/tree/main/hardware/schematic). The schematic labels J1/J2 and TP1/TP2, but the architecture does not pin out each physical pad number.
**Mechanism:** GPIO numbers are not the same as 2×20-header pad numbers. A cable can be correct electrically only if each physical pad is known and continuity-verified.
**Corrective action/test:** Add a 40-pad table to `interface.json` or a harness drawing, then continuity-test every GPIO, pin 11 ESP_3V3, and each GND against the physical header. Use one board revision-specific result.

**A06-R4 — High / medium / plausible risk**
**Location:** A0_6_ARCHITECTURE.md B5 Harness compatibility, J11 pin 2 and the socket/cable.
**Primary source:** A0.5 keying record, A0_5_PROTECTION.md §USB and harness protection.
**Mechanism:** An unshrouded male pin header plus removal of pin 2 is a negative key: it can be defeated by another socket or a poorly keyed IDC/Ribbon connector. One-row offsets and 180° insertion can still misroute signals if the housing does not positively constrain alignment.
**Corrective action/test:** Prefer a shrouded 2×7 box header with a molded polarization key and matching captive keyed housing. Perform normal, reversed, row-offset and column-offset insertion tests with the EEG unpowered and measure every conductor.

**A06-R5 — Medium / medium / missing evidence**
**Location:** A0_6_ARCHITECTURE.md §B5, J11 2×7 MPN `61301421121`; A0.5 2×6 footprint `PinHeader_2x06_P2.54mm_Vertical.kicad_mod`.
**Primary source:** Würth 61301421121 datasheet (https://www.we-online.com/components/products/datasheet/61301421121.pdf) and 61301221121 datasheet (https://www.we-online.com/components/products/datasheet/61301221121.pdf). The architecture admits the 2×7 drawing was not obtained.
**Mechanism:** Reusing the 1.10 mm drill recommendation for the exact 613014 package is an assumption. Finished-hole, plated thickness and post diameter tolerances are not yet established for this 14-pin part.
**Corrective action/test:** Obtain the exact 613014 drawing and confirm nominal/recommended/minimum finished-hole data. Fabricate or solder a connector coupon; verify no post looseness or bent tails.

**A06-R6 — Medium / medium / plausible risk**
**Location:** A0_6_ARCHITECTURE.md §C5, J1–J10/J13–J16, 10.0 mm pitch.
**Primary source:** P1 36619-50 rev H drawing (https://catalog.p1tec.com/dash50/36619_dash50.pdf), sheet 1: 6.4 mm body and 0.5 mm auxiliary dimension; P1 extraction force 2–7 lb. A0.5 footprint/slot `P1_36619_Touchproof_RA.kicad_mod`.
**Mechanism:** 10 mm pitch leaves 3.6 mm between 6.4 mm jack bodies, but that is not a plug-grip/shroud-envelope clearance datum. The 0.5 mm nose-overhang convention does not establish mating depth or finger clearance. All 14 leads and plugs may still collide.
**Corrective action/test:** Create a 14-position coupon at 10 mm pitch, seat the exact plugs, and measure shroud/grip width, insertion depth, removal force, and neighboring plug clearance. Record whether all 14 can remain populated.

**A06-R7 — Blocker for person connection / high / plausible risk**
**Location:** A0_6_ARCHITECTURE.md §E, J17 pins 1–3.
**Primary source:** SN74LVC1G17 datasheet (https://www.ti.com/lit/ds/symlink/sn74lvc1g17.pdf), Ioff and 5.5 V input sections.
**Mechanism:** J17 exposes or communicates an accessible DVDD_3V3 node and signal ground through an unisolated 3-pin cable. The 1 kΩ source resistor limits fault current but provides neither galvanic isolation, mains separation, keyed enclosure, nor control of accessible fault voltage. The marker also increases accessible conductive surfaces in the shared-ground person-connected system.
**Corrective action/test:** Prohibit J17 and any marker cable in person-connected operation. For a safe design, use an optically isolated sensor or isolated interface, keyed/recessed connector, strain relief and enclosure; complete the system fault/leakage review first.

**A06-R8 — Low / high / missing evidence**
**Location:** A0_6_ARCHITECTURE.md §B5, J11 silk/pinout.
**Mechanism:** The architecture defines pin functions but there is no reviewed A0.6 harness drawing, pin-1 silk requirement or conductive-plug label. Pin 2 removal and cavity blocking remain assembly instructions rather than a positive connector design.
**Corrective action/test:** Add a 1:1 harness drawing with pin-1 triangle, blocked cavity, conductor colour, continuity table and assembly warning. Inspect the actual crimped cable before J11 mating.

## What is correct

- **H6 rejection:** Keeping PWDN on pin 10 and assigning CS2/DRDY2 to pins 13/14 avoids reuse contention and preserves oscillator gating. Correct under A0_6_ARCHITECTURE.md §B5.
- **P4 GPIO selection:** GPIO20–23, 28–33 and 49 are not documented strapping, JTAG or C5-SDIO pins. GPIO49–52 are reserved/header on the Waveshare board. Sources: Waveshare GPIO Allocation (https://docs.waveshare.com/ESP32-P4-WIFI6-DB) and Espressif datasheet Appendix A.
- **TXU0304 OE/Ioff:** OE low or either supply below 100 mV disables outputs and makes them high-impedance. R49 10 kΩ to ground is an appropriate board-side default. Source: TXU0304 §9.3.2 and §9.3.5, pp.21–23.
- **TXU input pull-down compatibility:** The 5 MΩ typical integrated pull-down does permit 100 kΩ external pull-ups: TI states external pull-ups should be no larger than 1 MΩ. R56/R57/R30/R130 therefore satisfy the TXU rule. Source: TXU0304 §9.3.1.1 p.21.
- **J11 A0.5 meanings:** Pins 1–12 remain structurally consistent with the A0.5 contract in hardware/interface.json.
- **Jack body size:** P1 36619 is dimensioned as 6.4 mm body with 10.16 mm dummy-leg spacing. The 10 mm pitch gives 3.6 mm nominal body-to-body spacing.
- **Marker buffer behavior:** J17's 47 kΩ pull-down, 1 kΩ R76/R77 series resistors and ADS GPIO 100 kΩ pull-downs provide a defined low state and limit accidental output current. The 1 kΩ marker supply resistor limits a direct 3.3 V short to about 3.3 mA.
