# A0.6 architecture decision record: two ADS1299-6, 12 EEG channels

Status: **reviewed; all findings dispositioned** (Milestone 1 of the [run plan](A0_6_RUN_PLAN.md)). Draft `a15266b` was reviewed by three independent delegates; their reports are preserved in [docs/reviews/a0.6-architecture-a15266b](reviews/a0.6-architecture-a15266b/) and every finding has a disposition in the last section. Changes made in response are marked with the finding ID.
Base commit `2cc0529f2149be72a689df541b80093e9aa27a17` (A0.5). Owner decisions that are
not reopened here: one new PCB, two TI ADS1299-6, 12 recording channels, A0.5 kept
byte for byte ([mission](A0_6_MISSION.md)).

**Evidence tags.** [DS] primary manufacturer document (section, table, figure or page given);
[repo] read from the A0.5 CAD, netlist or repository at the base commit; [calc] arithmetic
on stated assumptions; [assume] engineering assumption; [pending] needs a bench
measurement or a physical sample; [conv] conversation-reported, not independently verified.

**Main source.** TI SBAS499C, *ADS1299-x Low-Noise, 4-, 6-, 8-Channel, 24-Bit ADCs for EEG
and Biopotential Measurements*, July 2012, revised January 2017, with the package option
addendum dated 10 November 2025. Local copy SHA-256
`9ef667389897f02dae8d94e8c3daecbe8cbd2ab45f4d62e1db1c474544180075`. Page numbers below are
the printed page numbers, which equal the PDF page numbers for this copy.

Background research that led to the two-chip decision is in uncommitted
`docs/CHANNEL_COUNT_RESEARCH.md` in worktree `t3-2f7aef26…` (read on 2026-12-06). Its
relevant conclusions: SSVEP or SSVEP + EOG goal selection is the reliable robot-arm route;
the best-documented asynchronous arm used 7 EEG + 2 EOG electrodes; c-VEP at six occipital
channels failed for 15 of 38 users; per-channel noise does not depend on the variant.

## Summary of decisions

| # | Decision | Respin-capable? | Main evidence |
| --- | --- | --- | --- |
| A1 | Two `ADS1299-6PAG` (tray) on the bundled TQFP-64 footprint. U1 = CH1–CH6, U6 = CH7–CH12 | Yes | [DS] p.5 pinout, p.76 addendum, pp.81–82 PAG drawing and land pattern |
| A2 | IN7P/IN7N/IN8P/IN8N (pins 1–4) of both devices tied directly to AVDD | Yes | [DS] p.6 Pin Functions footnote 2 |
| A3 | Read 21 bytes per device per conversion in cascaded mode; frame length checked on the bench | No (firmware) | [DS] §9.4.4, Eq. 10 (p.66) |
| B1 | Cascaded ("standard") multi-device mode: shared SCLK, DIN, DOUT; separate CS1/CS2 | Yes | [DS] §10.1.4.1, Figure 70a (p.65) |
| B2 | One external 2.048 MHz CMOS oscillator Y1 drives both CLK pins; both CLKSEL low; Y1 enabled by PWDN | Yes | [DS] Table 6 (p.27), §11.1 Figure 76 note 2 (p.70), §7.5 clock accuracy (p.10) |
| B3 | START, RESET and PWDN shared; both DRDY lines buffered to the host | Yes | [DS] §10.1.4 and Figure 69 (p.64) |
| B4 | J11 becomes 2×7. Pins 1–12 keep their A0.5 meanings; pin 13 = CS2, pin 14 = DRDY2. H6 (reuse pin 10) rejected | Yes | [repo] A0.5 J11 contract; analysis in §B5 |
| B5 | Third TXU0304 (U7) buffers CS2 and DRDY2 with the same IF_EN default | Yes | [DS] TXU0304 SCES935 §9.3 |
| B6 | Both CS lines pulled **low** on the board (TI power-up rule); 1 kΩ in series with each DOUT limits contention while both are selected | Yes | [DS] §11.1 (p.70), §9.5.2.1 (p.38); reviews a F-03/F-07, c A06-R1 |
| C1 | Reference shared by all 12 INxN pins; C9 = 240 pF plus trim position C15 (10 pF part, DNP at first assembly after the routed-copper estimate), final trim on the bench | Yes | [DS] input capacitance 20 pF (p.9); [calc] §C2; review b F-01 |
| C2 | U1's bias amplifier drives BIAS; U6's is powered down; BIASINV joined through 0 Ω link R58 | Yes | [DS] §9.3.2.4.5 and Figure 39 (p.34) |
| C3 | 14 P1 36619 jacks in one column at 10.0 mm pitch, in ADC pin order; board 90 × 142 mm | Yes | [DS] P1 36619-50 rev H; [assume] plug grip ≤ 9.6 mm |
| D1 | Same regulators and power entry as A0.5; a third 499 Ω AVDD bleed keeps the power-off injection bound | Yes | [repo] A0.5 protection model; [calc] §D3 |
| E1 | Phototransistor marker input J17 (bench only) → Schmitt buffer U8 → GPIO1 of both ADCs; D15/D16/R75 bound J17 faults | Yes | [DS] §9.4.4 status word (p.36), §9.3.2.3 GPIO (p.27); review b F-02/F-03 |
| F1 | Firmware/recorder handoff: two-device init, 42-byte raw frame, protocol v2 | No | §F |

## A. ADCs and data format

### A1. Part, package and footprint

- **Orderable part:** `ADS1299-6PAG`, TQFP (PAG) 64, tray of 160, status *Active / Production*, MSL 3/260 °C, marking `ADS1299-6` [DS p.76]. `ADS1299-6PAGR` is the same device on a 1,500-piece reel and suits only reel purchases. Mouser showed 389 `ADS1299-6PAG` in stock on 6 December 2026 [conv]. Quantity two, plus one spare advised for a first hand-soldered build.
- **Pinout:** ADS1299, ADS1299-6 and ADS1299-4 share one 64-pin pinout [DS p.5]. On the -6, channels 7 and 8 (pins 1–4) are "ADS1299 only" [DS p.6, Pin Functions, rendered page checked]. Channels 5 and 6 (pins 5–8) exist on the -6.
- **Footprint:** reuse `Neuronic:TQFP-64_10x10mm_P0.5mm` from A0.5 [repo]. Pads are 0.30 × 1.475 mm at 5.6625 mm from centre, so outer pad edges lie 6.40 mm from centre. TI's example land pattern (drawing 4211414/B) uses 0.30 × 1.60 mm pads at 11.2 mm centre-to-centre, also with outer edges at 6.40 mm [DS p.82]. The lead tips span 11.8–12.2 mm with 0.45–0.75 mm feet [DS p.81]. Agreement: pitch, width and outer edge equal; the bundled pad is 0.125 mm shorter at the heel. Accepted.

### A2. Channels 7–8 pins and channel population

- Pins 1–4 (IN8N, IN8P, IN7N, IN7P) of **both** ADCs connect directly to `AVDD_5V`. TI's Pin Functions note 2 says "Connect unused analog inputs directly to AVDD" [DS p.6]. H3 (TI E2E: floating acceptable when disabled, AVDD/AVSS tie preferred) agrees [conv]. If an eight-channel ADS1299 is ever fitted, channels 7–8 must stay powered down with `PDn = 1`.
- U1 IN1–IN6 = CH1–CH6. U6 IN1–IN6 = CH7–CH12.
- On the -6, `CH7SET`, `CH8SET` and bits 7–8 of `BIAS_SENSP`, `BIAS_SENSN`, `LOFF_SENSP`, `LOFF_SENSN`, `LOFF_FLIP` "are set to 0h or 00h" [DS Table 11 note 2, p.44]. Firmware must not write them and must mask them in readback.
- **ID register:** bits 4–0 read `1 11 01` = `0x1D` on the -6 (`NU_CH = 01`, `DEV_ID = 11`); REV_ID in bits 7–5 can change [DS §9.6.1.1, p.45]. The A0.5 firmware's `(id & 0x1F) == 0x1E` check rejects a -6, which is the desired fail-safe for an A0.5 build on an A0.6 board.

### A3. Frame length and how the host reads it

- For the eight-channel part the RDATAC output is 24 status bits + 8 × 24 bits = 216 bits [DS §9.4.4, p.36]. Equation 10 counts channels "in the device" [DS p.66], which implies **168 bits (21 bytes)** for the -6. TI does not state the -6 length explicitly. **[pending]**
- The host reads exactly 21 bytes from each device per conversion. This is correct under either hypothesis, because status and channels 1–6 come first and RDATAC reloads the output register at the next conversion regardless of how many bits were clocked.
- **Frame-length bench test (firmware only, revised after review a F-05):** set `CONFIG1.DAISY_EN = 1` (multiple readback); TI says the data repeat after the last byte [DS §9.4.4, p.36]. Put distinctive, non-zero data on the channels (internal test signal on some channels, shorted inputs on others, so no channel byte mimics a header). Clock 54 bytes inside one conversion window and compare the **whole** 21-byte and 27-byte candidate periods, not just a header-like byte. Repeat over many conversions and on both ADCs, record a logic-analyzer capture of DOUT, then restore `DAISY_EN = 0`. Reading 21 bytes per device is correct if the frame is 168 bits; if the -6 pads to 27 bytes, the partial read must also be verified on the device before it is relied on.
- **Per conversion the host builds:** a DRDY index and ISR timestamp, the two 3-byte status words (U1 then U6), and 12 signed 24-bit samples in channel order CH1–CH12 (U1 bytes 3–20, then U6 bytes 3–20), unchanged on the wire.
- **Integrity checks per conversion:** both status words must match `0xC0` in the top nibble. The status word is `1100`, LOFF_STATP, LOFF_STATN and GPIO register bits [7:4]; the marker (GPIO1) is its least significant bit (byte 2, bit 0, mask `0x01`), and the GPIO register keeps GPIOC1 = 1 so GPIO1 stays an input (review E-09); the DRDY1 interrupt count must equal frames read plus counted drops; no new DRDY1 edge may occur during the pair of reads; and the GPIO1 marker bit must agree between the two status words whenever the marker is stable (see E). DRDY2 is sampled before the first SCLK (SCLK forces DRDY high on every device, selected or not [DS §9.5.2.1, p.38]); a high DRDY2 is a **diagnostic flag, not proof of lockstep** (review a F-04): skew, buffer delay and ISR latency can make it late or stale. Qualification captures both DRDY edges with timestamps on a logic analyzer and defines the accepted skew. A failure sets a frame flag; the raw bytes stay unchanged; repeated failures trigger the two-device recovery in F.

### A4. ADC pin table

Pin numbers and names from TI SBAS499C p.5 (pinout) and p.6 (Pin Functions, rendered
page checked). `hardware-a0.6/tools/check_a06_netlist.py` parses this table and compares
every row with the exported netlist; a second agent checks it independently.

| Pin | Name | U1 net | U6 net | Note |
| ---: | --- | --- | --- | --- |
| 1 | IN8N | `AVDD_5V` | `AVDD_5V` | ADS1299 only; tie to AVDD (p.6 note 2) |
| 2 | IN8P | `AVDD_5V` | `AVDD_5V` | as pin 1 |
| 3 | IN7N | `AVDD_5V` | `AVDD_5V` | as pin 1 |
| 4 | IN7P | `AVDD_5V` | `AVDD_5V` | as pin 1 |
| 5 | IN6N | `REF_FILTERED` | `REF_FILTERED` | electrode reference |
| 6 | IN6P | `EEG6` | `EEG12` | CH6 / CH12 |
| 7 | IN5N | `REF_FILTERED` | `REF_FILTERED` | electrode reference |
| 8 | IN5P | `EEG5` | `EEG11` | CH5 / CH11 |
| 9 | IN4N | `REF_FILTERED` | `REF_FILTERED` | electrode reference |
| 10 | IN4P | `EEG4` | `EEG10` | CH4 / CH10 |
| 11 | IN3N | `REF_FILTERED` | `REF_FILTERED` | electrode reference |
| 12 | IN3P | `EEG3` | `EEG9` | CH3 / CH9 |
| 13 | IN2N | `REF_FILTERED` | `REF_FILTERED` | electrode reference |
| 14 | IN2P | `EEG2` | `EEG8` | CH2 / CH8 |
| 15 | IN1N | `REF_FILTERED` | `REF_FILTERED` | electrode reference |
| 16 | IN1P | `EEG1` | `EEG7` | CH1 / CH7 |
| 17 | SRB1 | `NC` | `NC` | MISC1 = 0x00 |
| 18 | SRB2 | `NC` | `NC` | CHnSET.SRB2 = 0 |
| 19 | AVDD | `AVDD_5V` | `AVDD_5V` |  |
| 20 | AVSS | `GND` | `GND` |  |
| 21 | AVDD | `AVDD_5V` | `AVDD_5V` |  |
| 22 | AVDD | `AVDD_5V` | `AVDD_5V` |  |
| 23 | AVSS | `GND` | `GND` |  |
| 24 | VREFP | `VREFP` | `VREFP_U6` | separate per ADC |
| 25 | VREFN | `GND` | `GND` |  |
| 26 | VCAP4 | `VCAP4` | `VCAP4_U6` |  |
| 27 | NC | `NC` | `NC` | open (p.6) |
| 28 | VCAP1 | `VCAP1` | `VCAP1_U6` | 100 uF |
| 29 | NC | `NC` | `NC` | open (p.6) |
| 30 | VCAP2 | `VCAP2` | `VCAP2_U6` |  |
| 31 | RESV1 | `GND` | `GND` | connect to DGND (p.6) |
| 32 | AVSS | `GND` | `GND` |  |
| 33 | DGND | `GND` | `GND` |  |
| 34 | DIN | `SPI_MOSI` | `SPI_MOSI` | shared |
| 35 | PWDN | `ADS_PWDN_N` | `ADS_PWDN_N` | shared; also Y1 OE |
| 36 | RESET | `ADS_RESET_N` | `ADS_RESET_N` | shared |
| 37 | CLK | `ADS_CLK` | `ADS_CLK` | Y1 via R70 |
| 38 | START | `ADS_START` | `ADS_START` | shared |
| 39 | CS | `ADS_CS1_N` | `ADS_CS2_N` | separate, default low |
| 40 | SCLK | `SPI_SCLK` | `SPI_SCLK` | shared |
| 41 | DAISY_IN | `GND` | `GND` | unused (§10.1.4.2) |
| 42 | GPIO1 | `GPIO1_U1` | `GPIO1_U6` | marker via R76/R77 |
| 43 | DOUT | `ADS_DOUT1` | `ADS_DOUT2` | R54/R55 1 k to SPI_MISO |
| 44 | GPIO2 | `GPIO2_PD` | `GPIO2_PD_U6` | 10 k to GND |
| 45 | GPIO3 | `GPIO3_PD` | `GPIO3_PD_U6` | 10 k to GND |
| 46 | GPIO4 | `GPIO4_PD` | `GPIO4_PD_U6` | 10 k to GND |
| 47 | DRDY | `ADS_DRDY1_N` | `ADS_DRDY2_N` | both buffered to J11 |
| 48 | DVDD | `DVDD_3V3` | `DVDD_3V3` |  |
| 49 | DGND | `GND` | `GND` |  |
| 50 | DVDD | `DVDD_3V3` | `DVDD_3V3` |  |
| 51 | DGND | `GND` | `GND` |  |
| 52 | CLKSEL | `CLKSEL_U1` | `CLKSEL_U6` | 10 k to GND; R72 DNP pull-up on U1 |
| 53 | AVSS1 | `GND` | `GND` |  |
| 54 | AVDD1 | `AVDD_5V` | `AVDD_5V` |  |
| 55 | VCAP3 | `VCAP3` | `VCAP3_U6` |  |
| 56 | AVDD | `AVDD_5V` | `AVDD_5V` |  |
| 57 | AVSS | `GND` | `GND` |  |
| 58 | AVSS | `GND` | `GND` |  |
| 59 | AVDD | `AVDD_5V` | `AVDD_5V` |  |
| 60 | BIASREF | `NC` | `NC` | internal BIASREF on U1 |
| 61 | BIASINV | `BIASINV` | `BIASINV_U6` | joined by R58 0 Ω (Figure 39) |
| 62 | BIASIN | `GND` | `GND` | as A0.5 |
| 63 | BIASOUT | `BIASOUT` | `NC` | U6 amplifier powered down |
| 64 | RESERVED | `NC` | `NC` | open (p.6) |

## B. Synchronization, control and host interface

### B1. Multi-device mode

TI describes two multi-device connections [DS §10.1.4, pp.64–65]:
- **Cascaded / standard (Figure 70a):** DOUT, SCLK and DIN shared, one CS per device. A deselected device's DOUT is high-impedance. TI calls this "suitable for the majority of applications". Each device is programmed individually.
- **Daisy-chain (Figure 70b):** shared CS. "The BIAS driver cannot be shared among the multiple devices and an external clock must be used because the individual devices cannot be programmed when sharing a common DIN."

**Decision: cascaded mode.** Separate CS lets each device be configured and verified, and lets the bias amplifier of one device be powered down (C2). `DAISY_IN` (pin 41) of both devices goes to ground, as TI requires when unused [DS §10.1.4.2, p.65]. H4 confirmed except for the clock source, see B2.

### B2. Clock: shared external oscillator, enabled by PWDN

Options compared:

| | Internal master → slave (H4) | Shared external 2.048 MHz oscillator (chosen) |
| --- | --- | --- |
| Datasheet basis | Master CLKSEL = 1 and CLK_EN = 1 outputs its oscillator on CLK; the other device uses it as external clock [DS §10.1.4, Table 6] | CLKSEL = 0 on both: "Input: external clock" [DS Table 6]. All electrical specifications assume external fCLK = 2.048 MHz [DS §7.5] |
| Frequency accuracy | ±0.5 % at 25 °C, ±2.5 % over −40…85 °C [DS p.10] | Oscillator class ±50 ppm or better [pending part] |
| Reset ordering | After a RESET pulse the master's CLK_EN returns to 0, so the slave loses its clock. tPOR "does not start until CLK is present and valid" [DS Figure 76 note 2]. A shared RESET pin cannot reset both; the slave needs an SPI RESET command after the master's CLK_EN = 1 | Both devices see a valid clock from the moment PWDN rises. One shared RESET pulse initializes both, as TI's sequence describes [DS §11.1] |
| Power-down | Slave depends on master state | TI recommends shutting the external clock down during power-down [DS §9.3.2.2, §9.4.3]; tying OE to PWDN does this |
| Extra parts | None | Oscillator, decoupling capacitor, series resistor, pull-down |

**Why accuracy matters here [calc]:** a 0.5 % sample-clock error turns a 12 Hz SSVEP stimulus into an apparent 12.06 Hz. Over a 4 s analysis window that is 0.24 cycle of phase slip against sinusoidal or template references, which degrades CCA/TRCA correlation. At ±50 ppm the slip is 0.0024 cycle. Long recordings also stay aligned with PC timestamps.

**Circuit:**
- Y1: SiTime `SIT8008BI-33-33E-2.048000`: revision B, industrial −40…85 °C, 5.0 × 3.2 mm, ±50 ppm total stability (initial, temperature, supply, load and first-year aging), 3.3 V, feature pin **E = output enable** [DS SiT8008 rev 1.11, p.10 ordering code; p.1]. Pin 1 OE: "H or Open: specified frequency output. L: output is high impedance. Only output driver is disabled"; pin 2 GND, 3 OUT, 4 VDD [DS SiT8008 p.2]. Start-up ≤ 5 ms, enable time ≤ 100 ns + 3 cycles, no runt pulses on start-up or resume, 3.8 mA typical at 20 MHz, up to 4 mA with OE low [DS SiT8008 pp.1–3]. A 0.1 µF capacitor at VDD is required [DS SiT8008 p.2 note 3]. Land pattern: four 1.5 × 1.6 mm pads at 2.54 × 2.2 mm pitch [DS SiT8008 p.8]; the A0.6 footprint lengthens each pad 0.4 mm outward for hand soldering and keeps the inner edges. DigiKey Germany listed 7,891 in stock at €1.80 on 2026-12-07 [conv, Haiku 5.5 lookup]; Mouser stock not obtained. Same-footprint alternatives: other SiT8008BI-3x-33E stability codes; the S (standby) feature code would also work because its output is weakly pulled low when disabled.
- Y1 OE ← `ADS_PWDN_N` (board side of the buffer, pulled low by R32, so Y1's output is off by default). OE has an internal pull-up of 87 kΩ typical and 100 kΩ maximum; SiTime gives no minimum [DS SiT8008 p.2]. Against R32 3.3 kΩ the default low is about 0.12 V with the typical pull-up [calc]. That is below the OE VIL limit of 30 % Vdd (0.99 V) and the ADS1299 VIL limit of 0.2 × DVDD (0.66 V). With the earlier 10 kΩ it was 0.34 V, above the bench §2.5 limit (review E2-08). The low is **typical, not guaranteed** (re-review R3-02): staying below 0.66 V with R32 1 % high and both ADC PWDN inputs at their 10 µA limit needs an OE pull-up of at least about 14.8 kΩ [calc], and SiTime states no minimum. An integrated resistor of 87 kΩ typical is unlikely to be that low [assumed], but only bench §2.5 on each board shows it. **A0.7 item:** a default that does not depend on Y1, such as OE on its own pulled-down line or tied to DVDD.
- **Clock validity at PWDN rise (review a F-02).** Y1 is powered from DVDD whenever the battery switch is on and starts within 5 ms; OE gates only the output driver, and the output is valid within 100 ns + 3 cycles of OE rising, with no runt pulses [DS SiT8008 pp.1–3]. So CLK is valid about 2 µs after PWDN rises, provided DVDD has been up for more than 5 ms. TI starts tPOR only once CLK is valid [DS Figure 76 note 2] and requires each VCAP1 above 1.1 V before reset. Neither is sensed by the host; firmware therefore uses a wait bounded by bench measurements of both VCAP1 rises (bench plan), keeping A0.5's 3 s until then. TI recommends shutting the external clock down in power-down [DS §9.3.2.2, §9.4.3]; it states no requirement for CLK while PWDN is low.
- Y1 OUT → R70 33 Ω → `ADS_CLK` → U1 pin 37 and U6 pin 37. R71 100 kΩ pulls `ADS_CLK` low so the CLK inputs never float while Y1 is tri-stated.
- **As routed [repo]:** 45.1 mm from R70 to U1 pin 37 and 45.9 mm to U6 pin 37, 2 vias each, all right of x = 105.6 mm ([routing record](A0_6_ROUTING.md)).
- R36 (U1) and R136 (U6) pull CLKSEL (pin 52) to ground through 10 kΩ. TI asks for 10 kΩ on mode pins [DS p.6 note 1].
- **No-respin fallback:** R72 (do not populate) is a 10 kΩ pull-up footprint on U1's CLKSEL. If Y1 is unavailable or faulty, omit Y1 and R70, remove R36 and fit R72. U1 then runs its internal oscillator and drives `ADS_CLK` when CLK_EN = 1; U6 follows. That mode needs the corrected master-first sequence in §F (review a F-01) and loses the ±50 ppm accuracy.
- Clock start-up time and duty cycle of the chosen oscillator must satisfy tCLK 414–666 ns [DS §7.6, p.12].

### B3. Shared START, RESET, PWDN; DRDY handling

- START (pin 38), RESET (36) and PWDN (35) of both devices share one net each, driven through U5 as in A0.5. With a shared clock, the START-to-DRDY delay is fixed for a data rate [DS §10.1.4, Figure 69], so both conversions complete together.
- Writing CONFIG1 resets the digital filter [DS §9.4.2]. Configuration therefore happens with START low; only the shared START edge starts conversion.
- DRDY1 (U1 pin 47) → U5 → J11.7, as A0.5. DRDY2 (U6 pin 47) → U7 → J11.14. The host interrupts on DRDY1 and samples DRDY2 before clocking. DRDY2 also lets firmware run if U1 fails, and gives the bench a direct skew measurement.
- Defaults: RESET (R31), START (R33), SCLK (R34) and MOSI (R35) are pulled low through 10 kΩ, as on A0.5 [repo]. PWDN (R32) uses 3.3 kΩ because Y1's OE pull-up also loads that net (§B2, review E2-08); the resulting low is typical, not guaranteed (§B2, re-review R3-02). Low PWDN and RESET hold both ADCs off and in reset, and keep Y1 disabled. When U5 drives PWDN high, R32 draws 1 mA. The TXU0304 output is specified at VOH ≥ VCCO − 0.1 V at 0.1 mA and ≥ 2.2 V at 10 mA with VCCO = 3 V [DS TXU0304 §7.5]. A straight line between those two points gives about 3.1 V at 1 mA, above the ADS1299 VIH of 2.64 V and the OE VIH of 2.31 V [calc]. Bench §2.5 and §3.1 measure both levels.

### B4. SPI timing and throughput

Per device: 21 bytes = 168 bits. Overheads per transaction: CS-to-SCLK ≥ 6 ns, final SCLK to CS high ≥ 4 tCLK (1.95 µs), CS high ≥ 2 tCLK (0.98 µs) [DS §7.6]. The A0.5 driver already inserts 3 µs and 2 µs. SCLK period ≥ 50 ns [DS §7.6]. Read time for both devices ≈ 336/fSCLK + 10 µs [calc]:

| SCLK | Both devices | Share of 4 ms (250 SPS) | of 2 ms (500 SPS) | of 1 ms (1000 SPS) |
| ---: | ---: | ---: | ---: | ---: |
| 1 MHz | 346 µs | 8.7 % | 17 % | 35 % |
| 2 MHz | 178 µs | 4.5 % | 8.9 % | 18 % |
| 4 MHz | 94 µs | 2.4 % | 4.7 % | 9.4 % |

Recommendation: 1 MHz for 250 SPS bring-up (as A0.5), 2 MHz for 500–1000 SPS. MISO timing at 2 MHz: tDOPD ≤ 17 ns [DS §7.7] + R54/R55 1 kΩ × ~10 pF (≈ 23 ns to 90 %) [assume capacitance] + TXU0304 propagation (≈ 5–10 ns, [assume]) + R47 and cable, about 60 ns against the 250 ns half period. 4 MHz (125 ns) needs a bench check first.

**Read window and overrun (review a F-06).** The wire times above exclude interrupt latency, task scheduling and per-transaction overhead, which must be measured on the P4 (logic analyzer on DRDY1, CS1, CS2). Both 21-byte reads must finish before the next conversion's data update, which TI places 4 tCLK before DRDY falls [DS §9.5.2.2, Figure 46]; firmware keeps at least 10 µs margin, detects any new DRDY1 edge during the pair of reads and then drops the whole pair (flag) instead of mixing conversions. Register commands need tSDECODE ≥ 4 tCLK between bytes (≈ 2 µs at 2.048 MHz, longer at the internal clock's −2.5 % corner) [DS §9.5.3.1]; the A0.5 driver's 3 µs delays satisfy this. Shared lines (SCLK, MOSI, START, RESET, PWDN) each drive two CMOS inputs plus Y1 OE on PWDN. Traces are a few centimetres, much shorter than a TXU0304 edge (≈ 2–3 ns ≈ 30–45 cm in FR-4) [assume], so stubs are not a signal-integrity concern.

### B5. J11: 2×7, pins 1–12 unchanged (H6 rejected)

H6 proposed reusing J11.10 (PWDN) as CS2 and holding PWDN high locally. Rejected because:
1. **Contention with A0.5 firmware or harness.** A0.5 firmware drives PWDN low at boot. On an H6 board that would select device 2 while device 1 is used, putting two outputs on the shared DOUT.
2. **PWDN loses its function**, and with it the oscillator gating in B2.
3. **No DRDY2 path.** All eight A0.5 signal pins and both board-to-host buffer channels are in use.

**Decision:** a 2 × 7, 2.54 mm header, Würth `61301421121` (WR-PHD, 14 pins; exists and is "valid" per Würth's product page, read by a Haiku 5.5 lookup; its drawing could not be downloaded here, so the Ø1.10 mm hole of the A0.5 WR-PHD 2 × 6 footprint is reused [assume, verify against the 2 × 7 drawing]) with the A0.5 pin-2 key kept:

| Pin | Net | Dir. | Board default | Buffer | Series R | P4 GPIO |
| ---: | --- | --- | --- | --- | --- | ---: |
| 1 | GND | — | — | — | — | GND |
| 2 | — (key: pad isolated, post removed, socket cavity blocked) | — | — | — | — | — |
| 3 | HOST_SPI_SCLK | host → board | R34 10 k low (B side) | U4 A1→B1 | R41 33 Ω | 20 |
| 4 | HOST_SPI_MOSI | host → board | R35 10 k low | U4 A2→B2 | R42 33 Ω | 21 |
| 5 | HOST_SPI_MISO | board → host | U1/U6 DOUT through R54/R55 1 kΩ; TXU0304 internal pull-down on B4; host pull-down in firmware | U4 B4→A4 | R47 33 Ω | 22 |
| 6 | HOST_ADS_CS1_N | host → board | R30 10 k **low** (B side, §11.1); R56 100 k high (A side) | U4 A3→B3 | R43 33 Ω | 23 |
| 7 | HOST_ADS_DRDY1_N | board → host | host pull-down in firmware | U5 B4→A4 | R48 33 Ω | 28 |
| 8 | HOST_ADS_RESET_N | host → board | R31 10 k low | U5 A1→B1 | R44 33 Ω | 29 |
| 9 | HOST_ADS_START | host → board | R33 10 k low | U5 A2→B2 | R45 33 Ω | 30 |
| 10 | HOST_ADS_PWDN_N | host → board | R32 3.3 k low (also disables Y1) | U5 A3→B3 | R46 33 Ω | 31 |
| 11 | HOST_3V3 | host → board | — | U4/U5/U7 VCCA only | — | P4 3V3 (ESP_3V3) header pin |
| 12 | IF_EN | host → board | R49 10 k low (mandatory: P4 GPIO32 has no reset pull) | U4/U5/U7 OE | — | 32 |
| 13 | HOST_ADS_CS2_N | host → board | R130 10 k **low** (B side, §11.1); R57 100 k high (A side) | U7 A1→B1 | R141 33 Ω | 33 |
| 14 | HOST_ADS_DRDY2_N | board → host | host pull-down in firmware | U7 B4→A4 | R147 33 Ω | 49 |

The `ADS1299` pin-to-buffer mapping for pins 3–12 matches A0.5 [repo `hardware/interface.json`, netlist]. U4/U5 channel order is unchanged. The machine-readable contract is [hardware-a0.6/interface-a06.json](../hardware-a0.6/interface-a06.json), including host rules: configure pull-downs on GPIO22/28/49 before enabling interrupts or IF_EN (review c A06-R2).

**Header and harness (reviews c A06-R3, R4, R5, R8).** The J11 footprint has the WR-PHD family's 1.10 mm holes (Würth 61301221121 drawing rev 002.000, "Recommended Hole Pattern" 1.10 ± 0.15 mm, which shows the family pattern; confirm on the 613014 sheet before ordering) and a courtyard sized for a **shrouded 2 × 7 box header**, so a positively polarized header and keyed IDC/crimp socket can be fitted instead of the open header without a respin. The pin-2 key stays in both cases. The ESP32-P4-WIFI6-DB header pad numbers are still unverified: the harness is built from a pad table checked on the physical board, with a 1:1 drawing (pin-1 triangle, blocked cavity, conductor colours) and a continuity test of every conductor before first mating (bench plan).

**P4 GPIO map** (verified 2026-12-07 by a GPT-6 Luna lookup against Waveshare *ESP32-P4-WIFI6-DB-Schematic-V1.0.pdf* p.1 and Espressif *ESP32-P4 Series Datasheet* pre-release v0.7, Table 2-1 pp.14–16, §§2.3, 3): all eleven GPIOs sit on VDDPST_2/4/6 = ESP_3V3, have no strapping, JTAG or on-board use, and route through the GPIO matrix to SPI2 and interrupts. GPIO2–5 (JTAG, LP domain) and 39–48 (programmable SD bank) are avoided. **Not verified:** the physical header pad number for each GPIO (Waveshare publishes only a labelled image) and the reset pull of GPIO20–23 and 28–31 (blank in the pre-release table). The board-side defaults above do not depend on host pulls while IF_EN is low.

**Harness compatibility:**

| Combination | Result |
| --- | --- |
| A0.6 14-way harness, A0.6 board | Full 12-channel operation |
| A0.5 12-way harness on A0.6 pins 1–12 | Device 1 works electrically. R57 holds CS2 high on U7's A side, overriding the TXU0304's 5 MΩ internal pull-down (TI: external pull-up ≤ 1 MΩ) [DS TXU0304 §9.3.1.1]. U6 stays deselected. A0.5 firmware then rejects ID `0x1D`. |
| Offset or reversed insertion of a socket with cavity 2 blocked | A one-column offset toward pins 13–14 puts the blocked cavity on post 4. A 180° rotation puts it on post 11 or 13. The keyed post blocks both, as on A0.5 [repo A0.5 protection review]. Verify on the actual cable. |
| A0.6 14-way harness on an A0.5 board | Cavities 13–14 overhang. A0.6 firmware reads no valid ID on CS2 (the floating shared DOUT reads `0x00` through U4's pull-down) and must refuse 12-channel mode. |

### B6. Bus defaults and contention protection

- **CS pulled low (revised: reviews a F-03, c A06-R1).** R30 (`ADS_CS1_N`) and R130 (`ADS_CS2_N`) pull both CS inputs low through 10 kΩ, as A0.5 did for its single CS. TI requires all digital inputs to be low before and during power-up [DS §11.1, p.70]; TI's cascaded configuration (Figure 70a) with separate CS lines implies that all CS inputs are low together at power-up. The host raises CS1 and CS2 through U4/U7 before it releases PWDN and RESET.
- **Consequence: both devices are selected while IF_EN is low.** PWDN and RESET are low then, so neither device converts and SCLK is held low by R34. TI does not say whether DOUT drives while PWDN is low. If both drive opposite levels, R54 and R55 (1 kΩ each, in series with each DOUT, raised from 330 Ω after review a F-07) limit the current to 3.3 V / 2 kΩ ≈ 1.7 mA. TI gives no output contention rating; the ±10 mA figure is an input-current rating and is not claimed to cover this [DS §7.1]. Bench: measure the voltage across R54 and R55 at power-up with IF_EN low.
- **Host-side defaults.** R56/R57 (100 kΩ to HOST_3V3) hold the A side of CS1/CS2 high whenever the host is powered but not driving them (P4 reset, or an A0.5 12-way harness leaving pin 13 open), overriding the TXU0304's 5 MΩ internal pull-down [DS TXU0304 §9.3.1.1: external pull-up ≤ 1 MΩ]. They do not reach the ADCs while IF_EN is low.
- **Firmware rule.** Never assert both CS lines together; check the other CS is high before asserting one.
- **Fault cases.** A missing or unsoldered device fails its ID check. A device stuck driving DOUT may corrupt the other device's reads; ID and readback checks usually reveal it but are not proven to catch every pattern (review a F-07). Both devices share AVDD/DVDD, so one device unpowered is not a normal state. TXU0304 outputs go high-impedance when OE is low or either supply is below 100 mV [DS TXU0304 §9.3]. The host cannot sense EEG-board power; it drops IF_EN and retries when ID reads fail. If the board is switched on while the host already drives CS high with IF_EN high, the CS inputs rise with DVDD (the TXU0304 B side is powered by DVDD); firmware keeps IF_EN low between detection attempts to make that window short.

## C. Electrode inputs, reference and bias

### C1. Signal path per contact (unchanged from A0.5)

Jack → 100 kΩ 0.1 % → 100 kΩ 0.1 % → node with 470 pF C0G 1 % to GND and a BAV199 clamp to AVDD/GND → ADC INxP [repo A0.5 inputs sheet; `docs/A0_5_PROTECTION.md`]. Thirteen copies: CH1–CH12 and REF. The calculated **resistor thermal** noise of 0.512 µV RMS differential (0.5–40 Hz) per channel carries over [repo]; ADC current noise summed on the shared REF node now comes from 12 pins instead of 8, so total per-channel noise is a bench measurement with 200 kΩ + 200 kΩ source resistors, comparing 1, 6 and 12 enabled channels (review b F-04).

### C2. Reference sharing, C9 and C15

- `REF_FILTERED` connects to all 12 INxN pins (U1 and U6 pins 5, 7, 9, 11, 13, 15); `MISC1 = 0x00`, `CHnSET.SRB2 = 0`, SRB1/SRB2 unconnected, as A0.5. This is the electrode reference. It is distinct from each ADC's own voltage reference on VREFP/VREFN.
- **Matching [calc] (revised: review b F-01).** ADC input capacitance is 20 pF typical, with no minimum or maximum [DS p.9]. Each recording node sees 470 + 20 = 490 pF; the REF node sees C9 + C15 + 12 × 20 pF, so the exact match is 250 pF. **C9 = 240 pF C0G 1 % with C15 = 10 pF C0G (fitted)** gives 250 pF. Review (b) extended the A0.5 corner model to 12 loads: 60 Hz CMRR at the initial-tolerance corner is 57.3 dB with 240 pF alone and 64.2 dB with 250 pF at nominal pin capacitance, but about 46 dB if the pin capacitance is 15 or 25 pF, because each pin's deviation counts 11 times on the REF node (7 times on A0.5).
- **Trace capacitance and trim.** The REF net reaches two ADCs and is longer than any EEG net. After routing, its stray capacitance and the mean EEG-net stray are estimated from the copper, and C15 is re-chosen so that C9 + C15 + C_stray,REF + 12 × 20 pF ≈ 490 pF + C_stray,EEG. C15 is an ordinary 0805 position, so the bench can trim it by nulling a common-mode drive applied to all 12 channels.
- **As routed [calc, ±30 %]:** `REF_FILTERED` stray 17.7 pF, EEG mean 3.4 pF, so the exact C15 is −4.3 pF. First assembly leaves C15 **unfitted** (REF about 4.3 pF heavy, 0.9 %); since Milestone 6 (review L-03) C15 is DNP in the schematic, both BOMs, the board and the placement file, with its 10 pF part kept as trim stock; bench §7 decides. If the null wants less REF capacitance than that, change C9 to 220 pF C0G and trim with C15 ([routing record](A0_6_ROUTING.md)).
- **DC offset [calc] (citation corrected, review b F-10):** input bias current is ±300 pA, listed by TI as the maximum at 25 °C and typical over −40…85 °C [DS p.9]. Twelve INxN currents through the 200 kΩ REF path give at most about 0.72 mV common to all channels.
- **Crosstalk through the shared REF node [calc]:** about −74 dB per interfering channel with ≥ 1000 MΩ input impedance [DS p.9], −52 dB if all other channels are coherent (review b F-04). Bench measurement [pending].
- CMRR depends on actual input capacitance, cable and electrode impedances; the 60 dB goal is a measurement target [pending].

### C3. Bias drive across two devices

- TI Figure 39 [DS p.34, rendered and inspected]: only the **BIASINV** pins of the devices are joined. Device 1's amplifier is active; devices 2…N have their amplifiers powered down. BIASOUT, BIASREF and BIASIN of the powered-down devices are not connected. TI: "Use the PD_BIAS bit to power-down all but one of the bias amplifiers when daisy-chaining" [DS §9.3.2.4.5, p.34].
- **U1 (active):** BIASOUT (63) → R20 1 MΩ ∥ C10 1.5 nF → BIASINV (61); BIASOUT → R21 499 kΩ → R22 499 kΩ → J10 BIAS; BIASREF (60) unconnected with internal BIASREF; BIASIN (62) to GND, as A0.5 [repo].
- **U6 (powered down via PD_BIAS):** BIASOUT (63) and BIASREF (60) unconnected; BIASIN (62) to GND; BIASINV (61) → **R58 0 Ω** → U1 BIASINV. R58 sits next to U1. Removing it isolates U6's summing network if the joined node causes trouble.
- **Loop gain [calc/pending] (review b F-06):** each sensed input adds an internal summing path into BIASINV [DS Figure 38]; the DC loop gain is about (1 MΩ / 220 kΩ) × n_sensed = 4.55 n. A0.5 with P and N of 8 channels has n = 16 (gain 73). A0.6 sensing the 12 P inputs has n = 12 (gain 55); P and N of all 12 would be n = 24 (gain 109). When bias is first enabled the sense set is the 12 P inputs; the bench sweeps n = 12, 16 and 24. Bias and lead-off stay **disabled by default** in firmware.
- **PD_BIAS polarity (review b F-06):** CONFIG3 bit 2 `PD_BIAS` = 1 **enables** the bias buffer. Both devices start at `CONFIG3 = 0xE8` (reference buffer on, internal BIASREF, bias buffer off). With bias on, U1 = `0xEC` and U6 stays `0xE8` permanently.
- **Layout constraint (revised, review b F-05):** In1 is a solid GND plane without signals, so an inner trace cannot have ground on both sides. `BIASINV_U6` runs from U6 pin 61 to R58 beside U1 (about 70 mm, because each ADC sits beside its own jacks, C5) on In2 with a B.Cu ground pour under its whole length, away from SPI and `ADS_CLK`, or on F.Cu with a ground guard. R58 at U1 lets the long trace be cut off from U1's summing node. Bench: scope BIASOUT with bias on and the clock running.
- **As routed [repo]:** 83.7 mm on In2.Cu at x = 89.8 mm plus 7.1 mm on F.Cu. The B.Cu GND guard covers 97 % of the In2 length. The gaps are the two end vias and right-angle B.Cu crossings by `AVDD_5V` (y = 99.53 mm) and `REF_FILTERED` (y = 128.3 mm), about 0.01 pF each [calc]. Nearest digital copper (centre lines): `SPI_MOSI` 6.4 mm, `ADS_DRDY2_N` 7.0 mm, `SPI_SCLK` 8.9 mm, `ADS_CLK` 10.8 mm. Review L accepted the two crossings for the bench prototype, conditional on bench §10.4 ([routing record](A0_6_ROUTING.md)).

### C4. Protection, leakage and power-off injection

- 13 BAV199 clamps (D1–D9 on A0.5 positions, D11–D14 new). Each clamps its filtered node to AVDD and GND.
- The power-off injection model is recomputed in D3.
- Common-mode range is unchanged from A0.5 because the chain is unchanged; noise is measured (C1).

### C5. Jacks, pitch and outline

- **Jack:** P1 `8R003661901F` (black, right angle, 1.5 mm touchproof DIN 42802 type BU). Footprint `P1_36619_Touchproof_RA` from A0.5: Ø2.10 mm signal hole, two isolated plated 4.20 × 2.10 mm slots at 10.16 mm behind and ±2.54 mm across. The A0.5 review found it matches the 36619-50 rev H drawing nominally [repo]. The Sinelink `81000000040` alternative differs by 0.01–0.08 mm in the conversation comparison [conv]. It is not adopted without a sample.
- **Pitch:** A0.5's 8.20 mm leaves 1.8 mm between 6.4 mm jack bodies, and two SGE117DN plugs side by side are unproven (A0.5 review F-01). A0.6 is a new outline, so it uses **10.0 mm pitch**: 3.6 mm between bodies, accepting plug grips up to about 9.6 mm [assume; pending calipers on a real lead].
- **Order, top to bottom (revised during placement):** J10 BIAS, J6 CH6 … J1 CH1, J9 REF, J16 CH12, J15 CH11, J14 CH10, J13 CH9, J8 CH8, J7 CH7. Each group follows its ADC's input-pin order (IN6 at pins 5–6 near the top of the left side, IN1 at pins 15–16 near the bottom), as A0.5 did with CH8 at the top, so input traces do not cross. REF sits between the groups so `REF_FILTERED` reaches both ADCs. Every jack has a silkscreen label. Designators keep the A0.5 meanings: J1–J8 = CH1–CH8, J9 = REF, J10 = BIAS; CH9–CH12 use J13–J16.
- **Outline:** 90 × 142 mm (x 50–140 mm, y 51–193 mm); jack centres at y = 57…187 mm. JLCPCB prices boards over 100 × 100 mm in a higher tier; a quote is needed (no submission in this run).
- **Plug fit (review c A06-R6):** before ordering boards, confirm with calipers that the chosen lead's widest plug grip is ≤ 9.6 mm, or seat two plugs side by side at 10 mm pitch on a coupon, and record whether all 14 can stay populated.
- **Electrodes:** 14 contacts. One Sino-k SGE117DN set has 10 leads [repo `CONTROLLER_AND_ELECTRODES.md`]. Two sets or one set plus four single leads are needed [procurement note].

## D. Power

### D1. Entry and regulators (unchanged)

J12 (6 × AA) → F1 MF-MSMF014-2 → D10 SS14 → SW1 → `VBAT` → U2 TPS7A2450 (`AVDD_5V`) and U3 TPS7A2433 (`DVDD_3V3`). U3 may be the onsemi `NCV8730ASN330T1G` substitute recorded in uncommitted `docs/PROCUREMENT.md` (same TSOP-5 pin order, EN and NC ties allowed) [conv; datasheet check by the earlier session]. Regulator capacitors C20–C23 unchanged [repo].

### D2. Current budget [calc]

| Rail | Load | Typical | Allowance |
| --- | --- | ---: | ---: |
| AVDD_5V | 2 × ADS1299-6, normal mode, bias off: 2 × 5.57 mA [DS p.11] | 11.1 mA | max ≈ 2 × 6.1 mA, scaled from 33 mW max dissipation |
| | Bias amplifier, lead-off currents | < 1 mA | [assume] |
| | Three 499 Ω bleeds (R50, R52, R53) | 30.1 mA | |
| | **AVDD total** | **≈ 42 mA** | **52 mA** (A0.5 allowance kept) |
| DVDD_3V3 | 2 × 0.66 mA [DS p.11] | 1.3 mA | |
| | Y1 oscillator | 1–6 mA | [pending part] |
| | R51 1 kΩ bleed | 3.3 mA | |
| | CS pull-downs while the host holds CS high (2 × 0.33 mA), buffers, Schmitt buffer | < 1 mA | |
| | J17 marker (sensor saturated: ≈ 3 V / 48 kΩ) | < 0.1 mA | |
| | **DVDD total** | **≈ 6–12 mA, worst ≈ 16 mA** | **18 mA** (raised from 14 mA, review b F-07) |

At 10.2 V input U2 dissipates (10.2 − 5) × 0.052 = 0.27 W (T_J ≈ 85 °C at 40 °C ambient with RθJA 167.8 °C/W, limit 125 °C [DS TPS7A24 p.5]) and U3 (10.2 − 3.3) × 0.018 = 0.12 W. At a 7.2 V pack the regulator input is about 6.17 V after the PTC, diode and wiring [repo `A0_5_PROTECTION.md`]; regulation is lost below a pack of about 6.1 V and AVDD drops under the ADS1299 4.75 V minimum near 5.9 V (review b F-08), so firmware reads the internal supply monitor at start-up (§F). The EEG board alone draws ≈ 55 mA; system battery life must include the P4 branch fed from the same pack and is quoted separately (review b F-07). On this board F1 protects only `VBAT` for U2 and U3; there is no path to the P4 here (J11 pin 11 brings `HOST_3V3` in from the P4). The P4 needs its own protected branch on the carrier, which is still pending (review E-12). Output capacitance [repo netlist, nominal]: `AVDD_5V` 36.9 µF (12 × 1 µF, 2 × 10 µF, 1 × 4.7 µF, 2 × 0.1 µF X7R) and `DVDD_3V3` 9.4 µF, within the TPS7A24 range of 1–100 µF, which TI states assuming 50 % derating [DS TPS7A24 p.5].

### D3. Power-off injection bound [calc]

The A0.5 rule: with VIN held at 0 V, every combination of driven contacts must keep AVDD < 0.3 V (TPS7A24 VOUT ≤ VIN + 0.3 V), including any one bleed open [repo `tools/check_contact_faults.py`]. A0.6 has 13 resistor paths (12 CH + REF, 2 × 100 kΩ each) plus the BIAS path (2 × 499 kΩ). Using A0.5's −2 % series and +2 % bleed allowances at 10.2 V:
- G = 13 / 196 kΩ + 1 / 978 kΩ = 67.4 µS.
- Two 499 Ω bleeds, one open: B = 1/509 Ω = 1,964 µS → AVDD = 10.2 × 67.4 / (67.4 + 1,964) = **0.338 V, fails**.
- **Three 499 Ω bleeds, one open:** B = 3,929 µS → **0.172 V, passes**; all intact → 0.116 V.
- Each bleed dissipates 50 mW at 5 V (0805, 125 mW rating).
- **Executable check:** [hardware-a0.6/tools/check_contact_faults_a06.py](../hardware-a0.6/tools/check_contact_faults_a06.py) reads the A0.6 netlist (rewritten, because the A0.5 tool hard-codes nine paths; review b F-09). It evaluates 1, 7, 13 and 14 driven contacts, every single fault and every double fault of one series short plus one open bleed: worst single fault 0.172 V, worst double fault **0.185 V**, matching review (b)'s independent 0.185 V.
- **J17 marker paths (review b F-03):** J17 pin 1 reaches DVDD only through BAT54 D15 in reverse; pin 2 reaches it through R75 47 kΩ and the BAV199 D16 upper diode. With 10.2 V on pin 2 and only R51 loading DVDD, DVDD ≤ 0.221 V, below the TPS7A2433's 0.3 V limit. ESD on the marker cable is limited by R75, D16 and D15; the parts' own ratings still apply [DS ADS1299 p.7, SN74LVC1G17 §5.2].
- **Layout rule:** R50, R52 and R53 each get their own AVDD and GND vias, so one cracked via cannot disconnect two bleeds (review b F-09).
- **As routed [repo]:** AVDD reaches all three bleeds on F.Cu with no via, so an AVDD via cannot be added without dangling. Review L-01 (Milestone 6) showed that the first cut test, "no single via cuts the bleeds off some ADC AVDD pin", missed a clamp branch that one via failure could isolate. Seven AVDD vias are now doubled, and `check_routing_a06.py` cuts each of the 15 AVDD vias in turn: all 51 AVDD pads (test points excluded) still reach the bleed cluster every time. Each bleed GND pad has its own via (R50 2, R52 1, R53 1, none shared) ([routing record](A0_6_ROUTING.md)).
- **Alternatives considered (review b F-12):** two bleeds with 150 kΩ series resistors (more noise, 0.246 V) and a Schottky from AVDD to VIN per TPS7A24 Figure 8-1 (back-powers VBAT and U3). Three bleeds kept.

### D4. Decoupling per ADC

TI Figure 77 [DS p.71]: AVDD 1 µF + 0.1 µF, DVDD 1 µF + 0.1 µF, VREFP 10 µF + 0.1 µF to VREFN, VCAP1 100 µF, VCAP2 1 µF, VCAP3 1 µF + 0.1 µF, VCAP4 1 µF, "as close to the package as possible". A0.5 exceeds this per chip [repo]. U6 gets a full copy of U1's set with designators offset by 100: C124 100 µF tantalum (VCAP1), C125 (VCAP2), C126/C127 (VCAP3), C128 (VCAP4), C129 + C142 22 µF and C130 100 nF (VREFP), C131–C136 1 µF AVDD, C137 10 µF and C138 100 nF AVDD, C139/C140 1 µF and C141 100 nF DVDD. **VREFP1 and VREFP2 stay separate nets** (`VREFP`, `VREFP_U6`): each device's reference buffer drives its own VREFP. Likewise each device's VCAP1–4 are separate nets. Layout rule: star-connect AVDD1/AVSS1 (pins 54/53) to each package's AVDD/AVSS as TI asks [DS §11, p.70]; with one shared clock both charge pumps switch in phase, so the bench FFT checks for spurs at fCLK-related frequencies (review b F-11).

### D5. Sequencing, brownout, backfeed

- Default state at battery power-up: RESET, PWDN, START, CS1 and CS2 low (TI §11.1); Y1 running with its output disabled; IF_EN low; buffers high-impedance.
- The VCAP1 charge time with 100 µF dominates reset timing (A0.5 firmware waits 3 s) [repo `firmware/README.md`]; the bench measures both VCAP1 rises (review a F-02).
- Firmware reads AVDD and DVDD with the ADS1299 internal supply measurement (channel MUX = MVDD) at start-up, after the reference is on (§F step 8, review E2-01). It logs both readings and refuses acquisition when AVDD is low (review b F-08). TI gives the reading error as 2 % **typical** with no limit [DS p.10]. The regulator's lowest output is 4.90 V (bench §2.2), which could read as 4.80 V, while a 4.75 V rail could read as 4.85 V. No single uncorrected threshold separates the two. So the firmware first applies a per-device correction factor (DMM reading ÷ MVDD reading, from bench §4.5, stored with the board serial). With a correction factor it refuses below 4.85 V. Without one it refuses below 4.75 V, warns below 4.85 V and marks the recording uncalibrated (review E2-02).
- **Rail loss during acquisition (review E2-02, open on A0.6):** AVDD can sag below 4.75 V while DVDD, both IDs and the status headers stay valid, so none of the digital checks catches it. A0.6 has no power-good signal. Mitigation on this revision: repeat the MVDD reading at the end of every recording and at every recovery, and mark the whole recording invalid if either end fails the start-up limit. Start a recording only with the bench supply or a pack above 7.2 V under load, well clear of the 6.1 V where regulation is lost (§D2). The bench sweeps both a slow sag and an abrupt cut (bench §2.9, §11.2, §11.3). **A0.7 item:** a voltage supervisor on AVDD and DVDD driving a spare ADC GPIO (for example U1 GPIO2, which appears in every status word) or a spare J11 pin. Every frame would then carry a power-good bit.
- **Shutdown order (review E2-03, open):** the TPS7A24 needs VOUT ≤ VIN + 0.3 V and the ADS1299 needs VREFP ≤ AVDD + 0.3 V. The AVDD bleeds discharge AVDD in milliseconds, but each VREFP keeps 44 µF and VBAT has only the regulator input capacitors. Bench §11.2 captures VBAT, AVDD, DVDD, VREFP and VREFP_U6 when SW1 opens, when the supply collapses and on a fast restart. If either limit is crossed, A0.7 adds a discharge or reverse-current path sized from that capture.
- Backfeed through the host buffers is blocked by TXU0304 Ioff/VCC-disconnect below 100 mV [DS TXU0304]. Partial supply states between 0.1 V and the operating minimum are not specified; brownout behaviour is a bench measurement [pending], as on A0.5.

## E. Flicker-timing marker

- **Datasheet basis:** the 24 status bits are `1100 + LOFF_STATP + LOFF_STATN + bits[4:7] of the GPIO register` [DS §9.4.4, p.36]. Reading the GPIOD bits returns the logic level of the pins whether they are inputs or outputs; GPIO pins are inputs after reset and must be driven, not floating [DS §9.3.2.3, p.27]. The datasheet does **not** state when the pin level is latched relative to the conversion or to DRDY [pending].
- **Circuit (revised: review b F-02/F-03, c A06-R7):** J17 (JST `B3B-XH-A`, 3 pin, Ø0.95 mm holes, mid-tolerance of JST XH φ0.9 +0.1/−0 for 3 or more circuits [eXH p.1]): pin 1 `MARK_3V3` = DVDD_3V3 → R73 1 kΩ → BAT54 D15 (anode at R73, cathode at J17.1; Nexperia `BAT54,215`, SOT-23: 1 anode, 2 n.c., 3 cathode), which blocks back-feed into DVDD; pin 2 `MARK_IN`; pin 3 GND. An off-board **phototransistor** connects pins 1–2 (collector to pin 1). R74 47 kΩ pulls `MARK_IN` low. R75 **47 kΩ** (raised from 10 kΩ) → `MARK_SCHMITT`, clamped by BAV199 D16 to GND and DVDD → U8 TI `SN74LVC1G17DBVR` Schmitt buffer, DBV pins 1 NC, 2 A, 3 GND, 4 Y, 5 VCC; Ioff/partial-power-down, inputs to 5.5 V [DS SCES351Y §4, §5] (second source: Nexperia `74LVC1G17GV`), C71 100 nF at VCC → R76 1 kΩ → U1 GPIO1 and R77 1 kΩ → U6 GPIO1. R37 and R137 are 100 kΩ pull-downs, so a high from U8 reaches about 3.2 V (VIH ≥ 0.8 × DVDD = 2.64 V [DS p.10]).
- **Sensor requirement (review b F-02):** at 3.3 V the SN74LVC1G17 thresholds are VT+ ≤ 2.08 V and VT− ≥ 1.01 V (interpolated from SCES351Y §5.5), so the sensor must source ≥ 44 µA into 47 kΩ on the stimulus "white" and ≤ 20 µA on "black". A plain photodiode does not; a phototransistor (for example an ambient-light type) at the display can. Bench pass criteria: `MARK_IN` < 0.5 V on black, > 2.5 V on white, edge delay recorded. R74 can be changed to suit the chosen sensor.
- **Negative fault on J17 pin 1 (review E2-07, open):** D15 blocks positive back-feed but conducts if something drives pin 1 below ground. Only R73 1 kΩ then limits the current. With −10.2 V on pin 1 and the board off, about 9.6 mA would be pulled out of DVDD, and R51 supplies only 0.3 mA before DVDD falls below its −0.3 V limit; the rest goes through the ICs' internal clamps. With the board on, about 13 mA flows and R73 dissipates 0.17 W, above its 0.125 W rating [calc]. Rule for A0.6: J17 takes only the passive phototransistor, or a generator limited to 0–3.3 V through at least 10 kΩ. Bench §8.6 drives pin 1 in both polarities and pin 2 negative through a 47 kΩ current limit (§8.5 covers pin 2 positive). **A0.7 item:** a two-wire sensor input with the pull-up on the board behind the protected network, or a rated clamp on pin 1.
- **Bench only (review c A06-R7):** J17 and its cable share the EEG ground without isolation. J17 is **never** connected while electrodes are on a person; the silkscreen says "J17 MARKER BENCH ONLY". A person-use marker would need an isolated optical interface and the whole-system fault/leakage review.
- **Use:** the same edge appears in both status words; agreement of the sample index on U1 and U6 is a free synchronization check. GPIO2–4 of both devices keep 10 kΩ pull-downs (R38–R40, R138–R140).
- **Latency measurement [pending]:** drive J17 and, through a resistive divider, a channel input from the same function-generator edge. The GPIO transition index against the analog step (after the sinc-filter delay) gives the marker latching delay. Display-to-sample latency is then the optical marker time minus the PC stimulus timestamp.

## F. Firmware and recorder handoff (documentation only)

Revised after review (a) F-01, F-02, F-04, F-06, F-08, F-09, review (b) F-06, F-08 and the 2026-12-07 electrical review E2-01 and E2-02 ([board review](A0_6_BOARD_REVIEW.md)).

- **Variant detection:** A0.5 = one device on CS1 with ID `0x1E`; A0.6 = devices on CS1 and CS2 with ID `0x1D`. Build flag `NEURONIC_BOARD = A05 | A06`, confirmed at runtime. An A0.5 build refuses an A0.6 board through its existing ID check.
- **A0.6 start-up (external clock, default):**
  1. Configure pull-downs on GPIO22/28/49 (MISO, DRDY1, DRDY2). Drive CS1 = CS2 = high, START/RESET/PWDN/SCLK/MOSI low; then IF_EN high. Until now R30/R130 held both CS inputs low (TI §11.1); they now go high.
  2. PWDN high. Y1 has been running since board power-up and its output is valid within about 2 µs (B2). RESET high.
  3. Wait for tPOR (2^18 tCLK ≈ 128 ms) **and** VCAP1 > 1.1 V on both devices: keep 3 s until the bench measures both VCAP1 rises, then use at least twice the measured worst case.
  4. RESET low ≥ 2 tCLK (10 µs), high, wait ≥ 18 tCLK (20 µs).
  5. SDATAC to U1, then U6 (devices wake in RDATAC), with ≥ 4 tCLK (tSDECODE) after each command byte.
  6. Read ID on each CS; require `(id & 0x1F) == 0x1D`. On failure drop IF_EN, report, and retry after ≥ 1 s (the board may be off).
  7. With START low, write CONFIG3 `0xE8` to **both** devices (reference buffer on, internal BIASREF, bias buffer **off**). CONFIG3 resets to `0x60`, which leaves the internal reference buffer powered down [DS §9.6.1.4], so no conversion is meaningful before this write (review E2-01). Then wait for the internal reference: 150 ms typical [DS §7.5, p.10], but each VREFP here carries 2 × 22 µF + 0.1 µF against TI's 10 µF + 0.1 µF, so settling may approach 0.7 s [calc, review E-07]. Wait 1 s until bench 5.2 measures both VREFP networks; then use max(2 × worst, 1 s) (review a F-08).
  8. **Supply check (reviews E-09, E2-01, E2-02).** On both devices write CONFIG1 `0x96` and CH1SET–CH6SET `0x03` (gain 1, MUX = MVDD). Raise START, and after each DRDY1 read both devices with the RDATA command (the devices are still in SDATAC). Discard the first 4 conversions and average the next 16, then lower START. Channels 1, 2, 5 and 6 read (AVDD + AVSS) / 2 and channels 3 and 4 read DVDD / 4. So AVDD = 2 × V(CH1) and DVDD = 4 × V(CH3), with V = code × 4.5 V / 2^23 [DS §9.6.1.6]. Apply the per-device correction and refusal limits in §D5; log all readings of both devices.
  9. Configure each device with START low: CONFIG1 `0x96` (250 SPS, DAISY_EN = 0, CLK_EN = 0). In the register map DAISY_EN = 0 selects daisy-chain mode and 1 selects multiple readback (TI's prose in §10.1.4.2 reads the other way; the register map governs). With DAISY_IN grounded and one CS per device, the 21-byte read is the same either way; bench 5.3 confirms (review E-09); CONFIG2 as A0.5; CONFIG3 stays `0xE8`; CH1SET–CH6SET per mode; never write CH7SET/CH8SET; BIAS/LOFF registers zero. Mark the first second of samples invalid until bench 5.2 has measured the reference settling.
  10. Read back every register of each device with the -6 masks.
  11. RDATAC to both, enable the DRDY1 interrupt, raise START once (shared pin).
  12. Per DRDY1: timestamp; sample DRDY2 (diagnostic); read 21 bytes on CS1, then 21 on CS2, never with both CS low; check both status headers; check no newer DRDY1 edge arrived; finish both reads at least 10 µs before the next data update (B4); queue a 42-byte raw frame or drop the pair with a flag.
- **Two-device recovery (review a F-09):** after repeated flags, a header failure or a lost device: START low, SDATAC both, read both IDs. If either fails or the clock is suspect, PWDN low, then repeat steps 2–11 for **both** devices and begin a new acquisition epoch. A recovery never continues with one device reconfigured and the other not.
- **Fallback clock mode (R72 fitted, R36 removed, Y1 and R70 omitted; review a F-01 corrected sequence):**
  1. Steps 1–2 as above; U1 runs its internal oscillator (CLKSEL high), U6 has no clock yet.
  2. Wait tPOR and VCAP1 for U1 as in step 3. Pulse RESET (resets U1; U6 has no clock, so its reset is not relied on).
  3. SDATAC to U1; write U1 CONFIG1 = `0xB6` (CLK_EN = 1, 250 SPS) and read it back. U6 now receives a clock.
  4. Wait tPOR for U6 (2^18 tCLK ≈ 128 ms ± 2.5 %; its VCAP1 has already charged), send the RESET **command** (`0x06`) to U6 on CS2, wait ≥ 18 tCLK, send SDATAC to U6.
  5. Continue from step 6. Every later CONFIG1 write to U1, including recovery, uses `0xB6` so U6 never loses its clock; U6 uses `0x96`.
- **Bias (when enabled later):** U1 CONFIG3 `0xEC`, U6 `0xE8` permanently; sense set the 12 P inputs first (C3).
- **Protocol v2:** frame = DRDY index (4) + timestamp (8) + flags (1) + 42 raw bytes = 55 bytes; new flag bits: bit 3 `DRDY2_MISMATCH` (diagnostic), bit 4 `PAIR_DROPPED`; maximum 18 frames per DATA packet to stay within the 1,024-byte payload; HELLO reports board variant, device count and raw bytes per device; a STATUS message reports the acquisition epoch after each recovery. 250 SPS → 10.5 kB/s raw. The recorder decodes 12 channels in CH1–CH12 order and keeps both status words.
- Bias and lead-off remain off by default with no command to enable them in milestone-1 firmware.

## Requested independent reviews

1. ADC synchronization, clocking, reset and SPI/frame handling (sections A, B1–B4, F).
2. Analog inputs, reference, bias topology and power (sections C, D).
3. Connectors, J11/P4 interface and harness compatibility (sections B5, B6, C5, E).

Each reviewer was asked to find failure modes, challenge every assumption and cite primary sources. All three reviewed commit `a15266b`; their reports are preserved verbatim in [docs/reviews/a0.6-architecture-a15266b](reviews/a0.6-architecture-a15266b/).

## Review dispositions

Reviews of commit `a15266b`: (a) GPT-6.1 Terra, synchronization, clock, reset, SPI and frame; (b) Sonnet 5.5, analog, reference, bias and power; (c) GitHub Copilot, connectors, J11/P4 and harness. **Accepted** means the change was made in this record and, where it affects copper, in the A0.6 schematic. **Accepted, open** means the finding stands and is carried to the bench plan or the "Before I order" list; nothing in the CAD can settle it.

| ID | Severity | Finding | Disposition | Applied in |
| --- | --- | --- | --- | --- |
| a F-01 | high | Fallback (internal master) sequence wrote U1 before SDATAC and later cleared CLK_EN | Accepted. Sequence rewritten: SDATAC U1, CONFIG1 `0xB6`, wait tPOR for U6, RESET command to U6, every later U1 write keeps CLK_EN | §F fallback |
| a F-02 | high | Clock validity and VCAP1 timing assumed | Accepted, open. Y1 runs from board power-up; OE gates only the output (valid ≤ 100 ns + 3 cycles). Wait stays 3 s until both VCAP1 rises are measured; then ≥ 2× worst case | §B2, §F step 3, bench plan |
| a F-03 | high | CS pull-ups deviate from TI §11.1 | Accepted. CS1/CS2 pulled **low** (R30, R130); contention bounded by 1 kΩ DOUT resistors; host raises CS before PWDN/RESET | §B5, §B6, schematic |
| a F-04 | high | DRDY2 level sampling is not proof of lockstep | Accepted. DRDY2 is a diagnostic flag; qualification timestamps both DRDY edges; mismatch drops pairs and triggers recovery | §A3, §F, bench plan |
| a F-05 | medium | Header-byte frame-length test can false-positive | Accepted. Compare whole candidate periods with distinctive data, many conversions, both ADCs | §A3 |
| a F-06 | high | RDATAC read window and overrun handling incomplete | Accepted. Both reads finish ≥ 10 µs before the next update; newer DRDY1 during reads drops the pair; tSDECODE stated; P4 latency measured | §B4, §F step 12, bench plan |
| a F-07 | medium | DOUT contention and detection overstated | Accepted. R54/R55 raised to 1 kΩ (≤ 1.7 mA); no rating claimed; detection not claimed complete; mutual-exclusion firmware rule; bench measurement | §B6, schematic |
| a F-08 | medium | Reference settling missing from start-up | Accepted. 500 ms wait after CONFIG3, early samples invalid until measured; raised to 1 s after review E-07 (2 × 22 µF per VREFP); the wait now follows the CONFIG3 write and precedes the supply check (review E2-01) | §F step 7 |
| a F-09 | medium | Recovery not a two-device operation | Accepted. Stopped, both-device recovery and new acquisition epoch | §F |
| b F-01 | medium | C9 = 240 pF misses 60 dB CMRR; ×11 sensitivity | Accepted. C15 10 pF C0G in parallel (250 pF total); final trim from routed trace capacitance and a bench null | §C2, schematic C15 |
| b F-02 | medium | Marker needs ≥ 44 µA; sensor unspecified | Accepted, open. Sensor requirement and bench pass criteria stated; R74 adjustable | §E, bench plan |
| b F-03 | medium | J17 pins unmodelled for injection/ESD | Accepted. D15 BAT54 blocks pin 1 back-feed; R75 47 kΩ + D16 BAV199 clamp pin 2; model gives DVDD ≤ 0.221 V | §E, §D3, schematic, fault tool |
| b F-04 | low | "Noise unchanged" holds only for resistor noise | Accepted, open. Wording corrected; 1/6/12-channel noise test | §C1, §C2, bench plan |
| b F-05 | low | BIASINV layout rule impossible with In1 GND | Accepted. In2 with B.Cu pour under it, or F.Cu guarded; R58 at U1; BIASOUT scope test. U6 is not moved next to U1, because each ADC sits beside its jacks | §C3, layout |
| b F-06 | low | Bias sense set unspecified; PD_BIAS polarity trap | Accepted. `0xE8` off / `0xEC` on stated; U6 always `0xE8`; first sense set 12 P inputs; sweep | §C3, §F |
| b F-07 | low | DVDD allowance exceeded in worst case; battery life excludes host | Accepted. Allowance 18 mA; system battery life separate | §D2 |
| b F-08 | low | Regulation lost below ≈ 6.1 V pack | Accepted. MVDD supply readout at start-up, now after the reference is on and with a per-device correction (reviews E2-01, E2-02) | §D2, §D5, §F step 8 |
| b F-09 | low | Fault tool not rerunnable; common-cause bleed failure | Accepted. New A0.6 tool with double faults (0.185 V worst); separate vias per bleed | §D3, layout |
| b F-10 | low | Citation and typical/max label errors | Accepted. p.9 and "maximum at 25 °C" | §C2, summary |
| b F-11 | low | AVDD1/AVSS1 star and coherent charge pumps | Accepted. Layout rule plus bench FFT | §D4, layout |
| b F-12 | info | Alternatives to the third bleed | Noted. Three bleeds kept; trade recorded | §D3 |
| c A06-R1 | blocker | CS pull-ups conflict with TI §11.1 | Accepted (same change as a F-03) | §B6, schematic |
| c A06-R2 | medium | P4 inputs float before firmware | Accepted. Firmware configures pull-downs before interrupts and IF_EN; scope at boot | §B5, interface-a06.json, bench plan |
| c A06-R3 | high | P4 header pad numbers unverified | Accepted, open. Harness built from a pad table checked on the physical board with full continuity test before mating | §B5, Before I order |
| c A06-R4 | high | Unshrouded header is a negative key | Accepted. J11 courtyard admits a shrouded 2 × 7 box header with a keyed socket; pin-2 key kept; insertion tests on the actual harness | §B5, footprint |
| c A06-R5 | medium | 2 × 7 hole size assumed | Accepted, open. WR-PHD family drawing gives 1.10 ± 0.15 mm; confirm on the 613014 sheet before ordering | §B5, Before I order |
| c A06-R6 | medium | 10 mm pitch plug fit unproven | Accepted, open. Caliper or coupon check of the actual plug before ordering boards | §C5, Before I order |
| c A06-R7 | blocker for person use | J17 is an unisolated accessible connection | Accepted. Bench only, silkscreen label, never with electrodes on a person; isolated marker needed for person use | §E, silkscreen |
| c A06-R8 | low | No harness drawing | Accepted, open. 1:1 harness table and drawing in the handoff; inspect before mating | Handoff |

No finding was rejected.

Later reviews are dispositioned elsewhere: milestone 6 reviews E, L, R and R2 in the [handoff](A0_6_HANDOFF.md), and the 2026-12-07 board review (K-01 to K-11) and electrical review (E2-01 to E2-11) in the [board review record](A0_6_BOARD_REVIEW.md).
