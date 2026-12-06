# A0.6 architecture decision record: two ADS1299-6, 12 EEG channels

Status: **draft for independent review**, Milestone 1 of the [run plan](A0_6_RUN_PLAN.md).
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
| B6 | Both CS lines pulled **up** on the board; 330 Ω in series with each DOUT | Yes | [DS] §9.5.2.1 (p.38), abs. max ±10 mA (p.7) |
| C1 | Reference shared by all 12 INxN pins; C9 retuned to 240 pF | Yes | [DS] input capacitance 20 pF (p.8); [calc] §C2 |
| C2 | U1's bias amplifier drives BIAS; U6's is powered down; BIASINV joined through 0 Ω link R58 | Yes | [DS] §9.3.2.4.5 and Figure 39 (p.34) |
| C3 | 14 P1 36619 jacks in one column at 10.0 mm pitch; board grows to about 90 × 146 mm | Yes | [DS] P1 36619-50 rev H; [assume] plug grip ≤ 9.6 mm |
| D1 | Same regulators and power entry as A0.5; a third 499 Ω AVDD bleed keeps the power-off injection bound | Yes | [repo] A0.5 protection model; [calc] §D3 |
| E1 | Photodiode marker input J17 → Schmitt buffer U8 → GPIO1 of both ADCs | Yes | [DS] §9.4.4 status word (p.36), §9.3.2.3 GPIO (p.27) |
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
- **Frame-length bench test (firmware only):** set `CONFIG1.DAISY_EN = 1` (multiple readback). TI says the MSB byte repeats after the last byte [DS §9.4.4, p.36]. Clock 54 bytes after one DRDY with CS asserted. The status header (`byte & 0xF0 == 0xC0`) reappears at byte offset 21 if the frame is 168 bits, or at 27 if the -6 pads to eight slots. Record the raw bytes and a logic-analyzer capture of DOUT for one device.
- **Per conversion the host builds:** a DRDY index and ISR timestamp, the two 3-byte status words (U1 then U6), and 12 signed 24-bit samples in channel order CH1–CH12 (U1 bytes 3–20, then U6 bytes 3–20), unchanged on the wire.
- **Integrity checks per conversion:** both status words must match `0xC0` in the top nibble; DRDY2 must be low when the DRDY1 interrupt runs (sampled before the first SCLK, because SCLK forces DRDY high on every device, selected or not [DS §9.5.2.1, p.38]); the DRDY1 interrupt count must equal frames read plus counted drops; and the GPIO1 marker bit must agree between the two status words whenever the marker is stable (see E). A failure sets a frame flag. The raw bytes stay unchanged.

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
- Y1 OE ← `ADS_PWDN_N` (board side of the buffer, pulled low by R32, so Y1 is off by default).
- Y1 OUT → R70 33 Ω → `ADS_CLK` → U1 pin 37 and U6 pin 37. R71 100 kΩ pulls `ADS_CLK` low so the CLK inputs never float while Y1 is tri-stated.
- R36 (U1) and R136 (U6) pull CLKSEL (pin 52) to ground through 10 kΩ. TI asks for 10 kΩ on mode pins [DS p.6 note 1].
- **No-respin fallback:** R72 (do not populate) is a 10 kΩ pull-up footprint on U1's CLKSEL. If Y1 is unavailable or faulty, omit Y1 and R70, remove R36 and fit R72. U1 then runs its internal oscillator, drives `ADS_CLK` when CLK_EN = 1, and U6 follows. That mode needs the master-first firmware sequence of the left-hand column.
- Clock start-up time and duty cycle of the chosen oscillator must satisfy tCLK 414–666 ns [DS §7.6, p.12].

### B3. Shared START, RESET, PWDN; DRDY handling

- START (pin 38), RESET (36) and PWDN (35) of both devices share one net each, driven through U5 as in A0.5. With a shared clock, the START-to-DRDY delay is fixed for a data rate [DS §10.1.4, Figure 69], so both conversions complete together.
- Writing CONFIG1 resets the digital filter [DS §9.4.2]. Configuration therefore happens with START low; only the shared START edge starts conversion.
- DRDY1 (U1 pin 47) → U5 → J11.7, as A0.5. DRDY2 (U6 pin 47) → U7 → J11.14. The host interrupts on DRDY1 and samples DRDY2 before clocking. DRDY2 also lets firmware run if U1 fails, and gives the bench a direct skew measurement.
- Defaults: RESET (R31), PWDN (R32), START (R33), SCLK (R34) and MOSI (R35) are pulled low through 10 kΩ, as A0.5 [repo]. Low PWDN and RESET hold both ADCs off and in reset, and keep Y1 disabled.

### B4. SPI timing and throughput

Per device: 21 bytes = 168 bits. Overheads per transaction: CS-to-SCLK ≥ 6 ns, final SCLK to CS high ≥ 4 tCLK (1.95 µs), CS high ≥ 2 tCLK (0.98 µs) [DS §7.6]. The A0.5 driver already inserts 3 µs and 2 µs. SCLK period ≥ 50 ns [DS §7.6]. Read time for both devices ≈ 336/fSCLK + 10 µs [calc]:

| SCLK | Both devices | Share of 4 ms (250 SPS) | of 2 ms (500 SPS) | of 1 ms (1000 SPS) |
| ---: | ---: | ---: | ---: | ---: |
| 1 MHz | 346 µs | 8.7 % | 17 % | 35 % |
| 2 MHz | 178 µs | 4.5 % | 8.9 % | 18 % |
| 4 MHz | 94 µs | 2.4 % | 4.7 % | 9.4 % |

Recommendation: 1 MHz for 250 SPS bring-up (as A0.5), 2 MHz for 500–1000 SPS. MISO timing budget at 4 MHz: tDOPD ≤ 17 ns [DS §7.7] + 330 Ω × ~12 pF RC (≈ 9 ns to 90 %) + TXU0304 propagation (≈ 5–10 ns, [assume]) + cable, well inside the 125 ns half period. Shared lines (SCLK, MOSI, START, RESET, PWDN) each drive two CMOS inputs plus Y1 OE on PWDN. Traces are a few centimetres, much shorter than a TXU0304 edge (≈ 2–3 ns ≈ 30–45 cm in FR-4) [assume], so stubs are not a signal-integrity concern.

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
| 5 | HOST_SPI_MISO | board → host | TXU0304 internal pull-down on B4; host pull-down in firmware | U4 B4→A4 | R47 33 Ω | 22 |
| 6 | HOST_ADS_CS1_N | host → board | R30 10 k **high** (B side); R56 100 k high (A side) | U4 A3→B3 | R43 33 Ω | 23 |
| 7 | HOST_ADS_DRDY1_N | board → host | host pull-down in firmware | U5 B4→A4 | R48 33 Ω | 28 |
| 8 | HOST_ADS_RESET_N | host → board | R31 10 k low | U5 A1→B1 | R44 33 Ω | 29 |
| 9 | HOST_ADS_START | host → board | R33 10 k low | U5 A2→B2 | R45 33 Ω | 30 |
| 10 | HOST_ADS_PWDN_N | host → board | R32 10 k low (also disables Y1) | U5 A3→B3 | R46 33 Ω | 31 |
| 11 | HOST_3V3 | host → board | — | U4/U5/U7 VCCA only | — | P4 3V3 (ESP_3V3) header pin |
| 12 | IF_EN | host → board | R49 10 k low (mandatory: P4 GPIO32 has no reset pull) | U4/U5/U7 OE | — | 32 |
| 13 | HOST_ADS_CS2_N | host → board | R130 10 k **high** (B side); R57 100 k high (A side) | U7 A1→B1 | R141 33 Ω | 33 |
| 14 | HOST_ADS_DRDY2_N | board → host | host pull-down in firmware | U7 B4→A4 | R147 33 Ω | 49 |

The `ADS1299` pin-to-buffer mapping for pins 3–12 matches A0.5 [repo `hardware/interface.json`, netlist]. U4/U5 channel order is unchanged.

**P4 GPIO map** (verified 2026-12-07 by a GPT-6 Luna lookup against Waveshare *ESP32-P4-WIFI6-DB-Schematic-V1.0.pdf* p.1 and Espressif *ESP32-P4 Series Datasheet* pre-release v0.7, Table 2-1 pp.14–16, §§2.3, 3): all eleven GPIOs sit on VDDPST_2/4/6 = ESP_3V3, have no strapping, JTAG or on-board use, and route through the GPIO matrix to SPI2 and interrupts. GPIO2–5 (JTAG, LP domain) and 39–48 (programmable SD bank) are avoided. **Not verified:** the physical header pad number for each GPIO (Waveshare publishes only a labelled image) and the reset pull of GPIO20–23 and 28–31 (blank in the pre-release table). The board-side defaults above do not depend on host pulls while IF_EN is low.

**Harness compatibility:**

| Combination | Result |
| --- | --- |
| A0.6 14-way harness, A0.6 board | Full 12-channel operation |
| A0.5 12-way harness on A0.6 pins 1–12 | Device 1 works electrically. R57 holds CS2 high on U7's A side, overriding the TXU0304's 5 MΩ internal pull-down (TI: external pull-up ≤ 1 MΩ) [DS TXU0304 §9.3.1.1]. U6 stays deselected. A0.5 firmware then rejects ID `0x1D`. |
| Offset or reversed insertion of a socket with cavity 2 blocked | A one-column offset toward pins 13–14 puts the blocked cavity on post 4. A 180° rotation puts it on post 11 or 13. The keyed post blocks both, as on A0.5 [repo A0.5 protection review]. Verify on the actual cable. |
| A0.6 14-way harness on an A0.5 board | Cavities 13–14 overhang. A0.6 firmware reads no valid ID on CS2 (the floating shared DOUT reads `0x00` through U4's pull-down) and must refuse 12-channel mode. |

### B6. Bus defaults and contention protection

- **CS pulled up.** A0.5 pulled its single CS low by default [repo R30]. With a shared DOUT, two selected devices would drive the bus at every power-up. A0.6 pulls `ADS_CS1_N` (R30) and `ADS_CS2_N` (R130) up to `DVDD_3V3`. TI's power-up rule asks that digital inputs stay low until supplies settle [DS §11.1]. A pull-up to the device's own DVDD rises with that supply and cannot inject current. This is a deliberate deviation, accepted with that reasoning, **for review**.
- **DOUT series resistors.** U1 DOUT → R54 330 Ω and U6 DOUT → R55 330 Ω → shared `SPI_MISO`. If firmware ever asserts both CS lines, the contention current is ≤ 3.3 V / 660 Ω = 5 mA, inside the ±10 mA continuous pin rating [DS §7.1]. The added edge delay is analysed in B4.
- **Fault cases.** A missing or unsoldered device reads `0x00` on its CS and fails the ID check. A device stuck driving DOUT corrupts the other device's reads; the ID/readback check detects it. Both devices share the AVDD/DVDD rails, so "one device unpowered" is not a normal state. TXU0304 outputs go high-impedance when OE is low or either supply is below 100 mV [DS TXU0304 §9.3]. The host has no direct sense of EEG-board power; as on A0.5, it must drop IF_EN when ID reads fail.

## C. Electrode inputs, reference and bias

### C1. Signal path per contact (unchanged from A0.5)

Jack → 100 kΩ 0.1 % → 100 kΩ 0.1 % → node with 470 pF C0G 1 % to GND and a BAV199 clamp to AVDD/GND → ADC INxP [repo A0.5 inputs sheet; `docs/A0_5_PROTECTION.md`]. Thirteen copies: CH1–CH12 and REF. The calculated resistor noise of 0.512 µV RMS differential (0.5–40 Hz) per channel carries over [repo].

### C2. Reference sharing and C9

- `REF_FILTERED` connects to all 12 INxN pins (U1 and U6 pins 5, 7, 9, 11, 13, 15); `MISC1 = 0x00`, `CHnSET.SRB2 = 0`, SRB1/SRB2 unconnected, as A0.5. This is the electrode reference. It is distinct from each ADC's own voltage reference on VREFP/VREFN.
- **Retuning C9 [calc]:** the ADC input capacitance is 20 pF typical [DS p.8]. Each recording node sees 470 pF + 20 pF = 490 pF. The REF node sees C9 + 12 × 20 pF. Matching gives C9 = 250 pF. Choose **240 pF C0G 1 %** (E24): REF node 480 pF against 490 pF, a 2 % mismatch, compared with 4 % for 270 pF. A0.5 applied the same rule with 8 loads (330 + 160 = 490 pF) [repo].
- **DC offset [calc]:** input bias current is ±300 pA typical at 25 °C [DS p.8]. Twelve INxN currents through the 200 kΩ REF path give up to 0.72 mV common to all channels. That is negligible against the ±187 mV range at gain 24 but is measured on the bench [pending].
- CMRR depends on the actual input capacitance, cable and electrode impedances; the A0.5 60 dB goal is a measurement target [pending].

### C3. Bias drive across two devices

- TI Figure 39 [DS p.34, rendered and inspected]: only the **BIASINV** pins of the devices are joined. Device 1's amplifier is active; devices 2…N have their amplifiers powered down. BIASOUT, BIASREF and BIASIN of the powered-down devices are not connected. TI: "Use the PD_BIAS bit to power-down all but one of the bias amplifiers when daisy-chaining" [DS §9.3.2.4.5, p.34].
- **U1 (active):** BIASOUT (63) → R20 1 MΩ ∥ C10 1.5 nF → BIASINV (61); BIASOUT → R21 499 kΩ → R22 499 kΩ → J10 BIAS; BIASREF (60) unconnected with internal BIASREF; BIASIN (62) to GND, as A0.5 [repo].
- **U6 (powered down via PD_BIAS):** BIASOUT (63) and BIASREF (60) unconnected; BIASIN (62) to GND; BIASINV (61) → **R58 0 Ω** → U1 BIASINV. R58 sits next to U1. Removing it isolates U6's summing network if the joined node causes trouble.
- **Loop gain [calc/pending]:** each sensed input adds an internal summing path into BIASINV [DS Figure 38]. Sensing 12 channels instead of 8 raises the DC loop gain by about 1.5×, which reduces stability margin with cable and electrode poles. The number of sensed channels is a register setting (`BIAS_SENSP/N`), so the bench can start with the same count as A0.5 and sweep. Bias and lead-off stay **disabled by default** in firmware.
- **Layout constraint:** keep the BIASINV link short, on an inner layer with ground above and below, away from SPI and clock.

### C4. Protection, leakage and power-off injection

- 13 BAV199 clamps (D1–D9 on A0.5 positions, D11–D14 new). Each clamps its filtered node to AVDD and GND.
- The power-off injection model is recomputed in D3.
- Common-mode range and input noise per channel are unchanged from A0.5 because the chain is unchanged.

### C5. Jacks, pitch and outline

- **Jack:** P1 `8R003661901F` (black, right angle, 1.5 mm touchproof DIN 42802 type BU). Footprint `P1_36619_Touchproof_RA` from A0.5: Ø2.10 mm signal hole, two isolated plated 4.20 × 2.10 mm slots at 10.16 mm behind and ±2.54 mm across. The A0.5 review found it matches the 36619-50 rev H drawing nominally [repo]. The Sinelink `81000000040` alternative differs by 0.01–0.08 mm in the conversation comparison [conv]. It is not adopted without a sample.
- **Pitch:** A0.5's 8.20 mm leaves 1.8 mm between 6.4 mm jack bodies, and two SGE117DN plugs side by side are unproven (A0.5 review F-01). A0.6 is a new outline, so it uses **10.0 mm pitch**: 3.6 mm between bodies, accepting plug grips up to about 9.6 mm [assume; pending calipers on a real lead].
- **Order, top to bottom:** J10 BIAS, J1–J6 (CH1–CH6, U1), J9 REF, J7, J8, J13–J16 (CH7–CH12, U6). REF sits between the two groups so `REF_FILTERED` reaches both ADCs symmetrically. Designators keep the A0.5 meanings: J1–J8 = CH1–CH8, J9 = REF, J10 = BIAS. J11 and J12 stay the host and battery connectors, so CH9–CH12 use J13–J16.
- **Outline [calc]:** 14 positions × 10.0 mm → 130 mm between end jack centres + 6.4 mm body + margins → about 146 mm. Width stays near A0.5's 88–92 mm. JLCPCB prices boards over 100 × 100 mm in a higher tier; a quote is needed (no submission in this run).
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
| | CS pull-ups while selected (2 × 0.33 mA), buffers, Schmitt buffer | < 1 mA | |
| | **DVDD total** | **≈ 6–12 mA** | **14 mA** (A0.5 allowance kept) |

Because the allowances are unchanged, the A0.5 regulator and battery results carry over: at 10.2 V input, U2 dissipates (10.2 − 5) × 0.052 = 0.27 W and U3 (10.2 − 3.3) × 0.014 = 0.097 W; at a 7.2 V pack the regulator input is about 6.17 V after the PTC, diode and wiring [repo `A0_5_PROTECTION.md`]. Battery life at ≈ 55 mA total from a ≈ 2,000 mAh alkaline pack is roughly 35 h [assume].

### D3. Power-off injection bound [calc]

The A0.5 rule: with VIN held at 0 V, every combination of driven contacts must keep AVDD < 0.3 V (TPS7A24 VOUT ≤ VIN + 0.3 V), including any one bleed open [repo `tools/check_contact_faults.py`]. A0.6 has 13 resistor paths (12 CH + REF, 2 × 100 kΩ each) plus the BIAS path (2 × 499 kΩ). Using A0.5's −2 % series and +2 % bleed allowances at 10.2 V:
- G = 13 / 196 kΩ + 1 / 978 kΩ = 67.4 µS.
- Two 499 Ω bleeds, one open: B = 1/509 Ω = 1,964 µS → AVDD = 10.2 × 67.4 / (67.4 + 1,964) = **0.338 V, fails**.
- **Three 499 Ω bleeds, one open:** B = 3,929 µS → **0.172 V, passes**; all intact → 0.116 V.
- Each bleed dissipates 50 mW at 5 V (0805, 125 mW rating).
The executable check is rerun on the A0.6 netlist in Milestone 2.

### D4. Decoupling per ADC

TI Figure 77 [DS p.71]: AVDD 1 µF + 0.1 µF, DVDD 1 µF + 0.1 µF, VREFP 10 µF + 0.1 µF to VREFN, VCAP1 100 µF, VCAP2 1 µF, VCAP3 1 µF + 0.1 µF, VCAP4 1 µF, "as close to the package as possible". A0.5 exceeds this per chip [repo]. U6 gets a full copy of U1's set with designators offset by 100: C124 100 µF tantalum (VCAP1), C125 (VCAP2), C126/C127 (VCAP3), C128 (VCAP4), C129 + C142 22 µF and C130 100 nF (VREFP), C131–C136 1 µF AVDD, C137 10 µF and C138 100 nF AVDD, C139/C140 1 µF and C141 100 nF DVDD. **VREFP1 and VREFP2 stay separate nets**: each device's reference buffer drives its own VREFP. Likewise each device's VCAP1–4 are separate nets.

### D5. Sequencing, brownout, backfeed

- Default state at battery power-up: RESET, PWDN, START low; CS high; Y1 disabled; IF_EN low; buffers high-impedance.
- The VCAP1 charge time with 100 µF dominates reset timing (A0.5 firmware waits 3 s) [repo `firmware/README.md`].
- Backfeed through the host buffers is blocked by TXU0304 Ioff/VCC-disconnect below 100 mV [DS TXU0304]. Partial supply states between 0.1 V and the operating minimum are not specified; brownout behaviour is a bench measurement [pending], as on A0.5.

## E. Flicker-timing marker

- **Datasheet basis:** the 24 status bits are `1100 + LOFF_STATP + LOFF_STATN + bits[4:7] of the GPIO register` [DS §9.4.4, p.36]. Reading the GPIOD bits returns the logic level of the pins whether they are inputs or outputs; GPIO pins are inputs after reset and must be driven, not floating [DS §9.3.2.3, p.27]. The datasheet does **not** state when the pin level is latched relative to the conversion or to DRDY [pending].
- **Circuit:** J17 (JST `B3B-XH-A`, 3 pin, footprint derived from A0.5's J12 pattern with Ø1.00 mm holes): pin 1 `MARK_3V3` = DVDD_3V3 through R73 1 kΩ (limits short-circuit current to 3.3 mA), pin 2 `MARK_IN`, pin 3 GND. An off-board phototransistor connects pins 1–2. R74 47 kΩ pulls `MARK_IN` low when nothing is connected. R75 10 kΩ → U8 TI `SN74LVC1G17DBVR` Schmitt buffer, DBV pins 1 NC, 2 A, 3 GND, 4 Y, 5 VCC; Ioff/partial-power-down, inputs to 5.5 V [DS SCES351Y §4, §5] (second source with the same SOT-23-5 pinout: Nexperia `74LVC1G17GV`) with C71 100 nF at VCC → R76 1 kΩ → U1 GPIO1 and R77 1 kΩ → U6 GPIO1. R37 and R137 become 100 kΩ pull-downs, so a high from U8 reaches 3.27 V (VIH ≥ 0.8 × DVDD = 2.64 V [DS p.10]). The 1 kΩ resistors limit current if firmware ever configures GPIO1 as an output.
- **Use:** the same edge appears in both status words; agreement of the sample index on U1 and U6 is a free synchronization check. GPIO2–4 of both devices keep 10 kΩ pull-downs (R38–R40, R138–R140).
- **Latency measurement [pending]:** drive J17 and, through a resistive divider, a channel input from the same function-generator edge. The GPIO transition index against the analog step (after the sinc-filter delay) gives the marker latching delay. Display-to-sample latency is then the optical marker time minus the PC stimulus timestamp.
- **Safety note:** J17 and the sensor cable share the EEG ground. They count as accessible parts in the complete-system review, and the sensor must not contact mains-referenced metal.

## F. Firmware and recorder handoff (documentation only)

- **Variant detection:** A0.5 = one device on CS1 with ID `0x1E`; A0.6 = devices on CS1 and CS2 with ID `0x1D`. Build flag `NEURONIC_BOARD = A05 | A06`, confirmed at runtime. An A0.5 build must refuse an A0.6 board, as it already does through its ID check.
- **A0.6 start-up:**
  1. Boot with IF_EN low; drive CS1 = CS2 = high, START/RESET/PWDN/SCLK/MOSI low; then IF_EN high.
  2. PWDN high (ADCs and Y1 on), RESET high. Wait max(tPOR = 2^18 tCLK ≈ 128 ms, VCAP1 > 1.1 V); keep the 3 s A0.5 wait.
  3. RESET low for ≥ 2 tCLK (use 10 µs), high, wait ≥ 18 tCLK (use 20 µs).
  4. SDATAC to U1, then U6 (devices wake in RDATAC).
  5. Read ID on each CS; require `(id & 0x1F) == 0x1D`.
  6. Configure each device with START low: CONFIG1 `0x96` (250 SPS, DAISY_EN = 0, CLK_EN = 0) on both; CONFIG2 and CONFIG3 as A0.5 (`0xE8`: reference buffer on, bias amplifier off); CH1SET–CH6SET per mode; skip CH7SET/CH8SET; BIAS/LOFF registers zero.
  7. Read back each device with -6 masks.
  8. RDATAC to both, enable the DRDY1 interrupt, raise START once.
  9. Per DRDY1: timestamp; sample DRDY2; read 21 bytes on CS1, then 21 on CS2; check both status headers; queue a 42-byte raw frame.
- **Fallback clock mode** (R72 fitted, Y1 absent): after step 3, write CONFIG1 with CLK_EN = 1 to U1, wait tPOR for U6, then send the RESET **command** to U6 only and continue from step 4.
- **Protocol v2:** frame = DRDY index (4) + timestamp (8) + flags (1) + 42 raw bytes = 55 bytes; new flag bit 3 `DRDY2_MISMATCH`; maximum 18 frames per DATA packet to stay within the 1,024-byte payload; HELLO reports board variant, device count and raw bytes per device. 250 SPS → 10.5 kB/s raw. The recorder decodes 12 channels in CH1–CH12 order and keeps both status words.
- Bias and lead-off remain off by default with no command to enable them in milestone-1 firmware.

## Requested independent reviews

1. ADC synchronization, clocking, reset and SPI/frame handling (sections A, B1–B4, F).
2. Analog inputs, reference, bias topology and power (sections C, D).
3. Connectors, J11/P4 interface and harness compatibility (sections B5, B6, C5, E).

Each reviewer is asked to find failure modes, challenge every assumption and cite primary sources. Dispositions will be recorded in the table below before the schematic is finalized.

## Review dispositions

Pending.
