# 2. Order the parts

Before: [1. Order the boards](01-boards.md) | [All pages](README.md) | Next: [3. Prepare: tools, safety, module and program](03-prepare.md)

These lists are for **one complete instrument**: two boards, carrier, module, cables, dummy source, test tools and practice parts. Spare pieces are in the column "Buy".

| List | What | Lines |
| --- | --- | --- |
| [parts/board-parts.csv](parts/board-parts.csv) | Every part of the two boards | 76 |
| [parts/carrier-and-cables.csv](parts/carrier-and-cables.csv) | Controller, carrier, supply leads | 28 |
| [parts/mounting.csv](parts/mounting.csv) | Spacers, feet and nuts | 3 |
| [parts/test-and-practice.csv](parts/test-and-practice.csv) | Dummy source, interrupter, loads, practice chips | 26 |
| [parts/tools.csv](parts/tools.csv) | Tools and instruments | 48 |

The bare boards are on the page [Order the boards](01-boards.md).

> [!IMPORTANT]
> **Two `ADS1299-6PAG` are the most expensive part of the list. The list counts exactly two.** You may buy the second one later: the expansion needs it only after Test C of the base. The base alone works with one chip and six channels. The bag must be closed when it comes. The chip may be out of its bag for 168 h only.

## How to read the lists

- **Part number**: buy this one. The pictures, prints and texts of all pages belong to this number.
- **Needed**: both boards, practice and tests together. **Buy**: with spare pieces.
- **Critical = yes**: take this part or the accepted replacement. The reason stands beside it.
- **Critical = no**: another maker is fine, if case, value, tolerance, type of the capacitor and voltage are the same or better.
- **Design number**: the number in the files of `hardware-a0.8`, if it is another one. Both are right.
- **Print**: what you can read on the part. Many small parts have no print.

> [!TIP]
> Take small parts on cut tape, with the full part number on every bag. Never put two values into one bag. Capacitors have no print.

## Parts that have two good numbers

| Number in these pages | Also right | Where it goes | Print |
| --- | --- | --- | --- |
| `GRM2165C1H472JA01D` | C0805C472J5GACTU | base: C120; expansion: C120 |  |
| `TPS25921AD` | TPS25921ADR | base: U23; expansion: U23 | 25921A (25921L is the wrong, latching type) |
| `REF3312AIDBZR` | REF3312AIDBZT | base: U19; expansion: U19 | R33A |
| `CL21B104KBCNNNC` | C0805C104K5RACTU | base: C27 C30 C38 C41 C43 C44 C45 C46 C47 C48 C70 C71 C91 C93 C107 C108 C109 C110 C112 C113 C114; expansion: C27 C30 C38 C41 C107 C108 C109 C110 C112 C114 |  |
| `SIT8008BIF11-33E-2.048000G` | SiT8008BIF11-33E-2.048000G | base: Y1 |  |
| `SN74LVC1G17DBVRG4` | SN74LVC1G17DBVR, SN74LVC1G17DBVT | base: U8 U22 U24; expansion: U24 | C17 and one character |
| `TPS3808EG01DBVR` | TPS3808G01DBVR | base: U10 | EG01 (TPS3808G01DBVR has AVW) |
| `BAV199,215` | BAV199,235 | base: D1 D2 D3 D4 D5 D6 D9 D16; expansion: D1 D2 D3 D4 D5 D6 | JY and one letter |
| `RC0805FR-13220KL` | RC0805FR-07220KL | base: R20 |  |
| `BHR-14-VUA` | 612014235121 | base: J11 |  |

`U23` must be a type with **A** (`TPS25921A`). The type `TPS25921L` stays off after a fault and is wrong.

## The parts of the two boards

<details><summary>Show the table</summary>

| Part number | Maker | What | Where it goes | Practice and tests | Needed | Buy | Critical | Why | Note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `C0805C105K3RACTU` | KEMET | 1uF 25V, C_0805_2012 | base: C25 C26 C28 C31 C32 C33 C34 C35 C36 C39 C40 C92 C106 C117; expansion: C25 C26 C28 C31 C32 C33 C34 C35 C36 C39 C40 C92 C106 C117 | 0 | 28 | 33 | yes | C117 belongs to the supply switch U23, the others to the measuring chip. X7R, 25 V. |  |
| `C0805C224K5RACTU` | KEMET | 220nF 50V, C_0805_2012 | base: C118; expansion: C118 | 0 | 2 | 5 | yes | C118, output capacitor of the supply switch. X7R. No larger value. |  |
| `C0805C473K5RACTU` | KEMET | 47nF 50V, C_0805_2012 | base: C119; expansion: C119 | 0 | 2 | 5 | yes | C119, soft start of the supply switch. No other value. Never exchange it with C120. |  |
| `GRM2165C1H472JA01D` | Murata | 4.7nF 50V C0G, C_0805_2012 | base: C120; expansion: C120 | 0 | 2 | 5 | yes | C120, hold time of the supply switch. C0G only, 4.7 nF, never 47 nF. |  |
| `RC0805FR-072M4L` | Yageo | 2.4M, R_0805_2012 | base: R166; expansion: R166 | 0 | 2 | 4 | yes | R166, across C119: 2.4 Mohm, 1 %. |  |
| `RC0805FR-0747KL` | Yageo | 47k, R_0805_2012 | base: R74 R75 R110 R155; expansion: R110 R155 | 0 | 6 | 8 | yes | R155 belongs to the supply switch: 47 kohm, 1 %. |  |
| `RC0805FR-0795K3L` | Yageo | 95.3k, R_0805_2012 | base: R158; expansion: R158 | 3 | 5 | 7 | yes | R158, current limit of the supply switch: 95.3 kohm, never 95.3 ohm. |  |
| `RC0805FR-13100KL` | Yageo | 100k, R_0805_2012 | base: R56 R57 R88 R108 R117 R124 R126 R157; expansion: R88 R108 R117 R126 R157 | 0 | 13 | 15 | yes | R157 belongs to the supply switch U23 (C120 sits across it): 100 kohm, 1 %, 0805. |  |
| `RT0805BRD0714K3L` | Yageo | 14.3k, R_0805_2012 | base: R102 R156; expansion: R102 R156 | 0 | 4 | 6 | yes | 0.1 % and 25 ppm/K: it sets a voltage at which the board switches off. |  |
| `TPS25921AD` | Texas Instruments | eFuse 4.5 to 18 V with adjustable undervoltage lockout, soft start and current limit, automatic retry, SOIC-8 | base: U23; expansion: U23 | 0 | 2 | 3 | yes | The supply switch U23. Only the type with A: it switches on again by itself. TPS25921L is wrong, it stays off. |  |
| `C0805C106K3PACTU` | KEMET | 10uF 25V, C_0805_2012 | base: C23 C37; expansion: C23 C37 | 0 | 4 | 6 | no |  |  |
| `C0805C475K3RACTU` | KEMET | 4.7uF 25V, C_0805_2012 | base: C20 C21 C22 C105; expansion: C20 C21 C22 C105 | 0 | 8 | 10 | yes | KEMET, X7R, 25 V. A cheaper type keeps less capacitance at 8.5 V and leaves the range that was calculated. |  |
| `C1210C226K3PACTU` | KEMET | 22uF 25V, C_1210_3225 | base: C29 C42 C104; expansion: C29 C42 C104 | 0 | 6 | 7 | yes | KEMET, X5R, 25 V, case 1210. Cheaper types keep less capacitance at 5 V. |  |
| `CRCW0805499RFKEA` | Vishay Dale | 499R, R_0805_2012 | base: R50 R52 R152; expansion: R50 R52 R152 | 0 | 6 | 8 | no |  |  |
| `ERJ-P08J3R3V` | Panasonic | 3R3, R_1206_3216 | base: R159 R165; expansion: R159 R165 | 2 | 6 | 8 | yes | Anti-surge type, 0.66 W: it limits the charging current. |  |
| `PMEG2010ER,115` | Nexperia | PMEG2010ER, Nexperia_CFP3_SOD-123W | base: D19 D20 D21 D22; expansion: D19 D20 D21 D22 | 0 | 8 | 10 | yes | Low voltage drop: it protects the regulators when the supply goes away. |  |
| `RC0805FR-071KL` | Yageo | 1k, R_0805_2012 | base: R51 R54 R76 R83 R85 R92 R109 R114; expansion: R54 R76 R82 R84 R85 R107 R109 | 0 | 15 | 17 | no |  |  |
| `TPS7A2433DBVR` | Texas Instruments | 3.3 V fixed LDO, 18 V input, 200 mA, SOT-23-5 | base: U3; expansion: U3 | 0 | 2 | 3 | yes | A chip: only this type. Other types have other pins or other levels. |  |
| `TPS7A2450DBVR` | Texas Instruments | 5 V fixed LDO, 18 V input, 200 mA, SOT-23-5 | base: U2; expansion: U2 | 0 | 2 | 3 | yes | A chip: only this type. Other types have other pins or other levels. |  |
| `61300111121` | Wurth Elektronik | 1 PIN, TestPin_1x01_P2.54mm | base: TP1 TP10 TP16; expansion: TP1 TP16 | 0 | 5 | 6 | no |  | Or single pins of a 1x40 strip with 0.64 mm square pins. The pages use such a strip. |
| `61300211121` | Wurth Elektronik | POWER, PinHeader_1x02_P2.54mm_Vertical | base: SW1 | 0 | 1 | 2 | no |  | Or two pins of the same 1x40 strip in one piece. |
| `B2B-XH-A` | JST | EEG_SUPPLY, JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical | base: J12 | 0 | 1 | 2 | yes | It belongs to the plug XHP-2 of the supply lead. | Only J12. The place J17 stays empty. |
| `MF-R020` | Bourns | 200mA_HOLD, Fuse_Radial_MF-R020_P5.08mm | base: F1 | 0 | 1 | 2 | yes | Fuse that heals itself: 0.20 A hold, 60 V, with wires. |  |
| `SS14-E3/61T` | Vishay | SS14, D_SMA | base: D10 | 0 | 1 | 2 | no |  |  |
| `74LVC541APW-Q100J` | Nexperia | Nexperia SOT360-1, local bus gate. Q100 pin names A0..7 and Y0..7. Use the high-impedance limit through 85 C. | base: U14; expansion: U14 | 0 | 2 | 3 | yes | A chip: only this type. Other types have other pins or other levels. |  |
| `ADG4612BRUZ` | Analog Devices | Power-off protected bidirectional REF switch | base: U17; expansion: U17 | 0 | 2 | 3 | yes | A chip: only this type. Other types have other pins or other levels. |  |
| `REF3312AIDBZR` | Texas Instruments | REF3312 1.25 V at U13 inputs 2 and 6. Standard DBZ, 1 IN, 2 OUT, 3 GND. | base: U19; expansion: U19 | 0 | 2 | 3 | yes | A chip: only this type. Other types have other pins or other levels. |  |
| `SN74AUP1G125DBVR` | Texas Instruments | Input-disable buffer for the local high-Z DOUT. Active-low enable on local CS. | base: U15; expansion: U15 | 0 | 2 | 3 | yes | A chip: only this type. Other types have other pins or other levels. |  |
| `SN74LVC1G04DBVR` | Texas Instruments | Inverts enabled module signal for U14 | base: U16; expansion: U16 | 0 | 2 | 3 | yes | A chip: only this type. Other types have other pins or other levels. |  |
| `SN74LVC1G97DBVR` | Texas Instruments | Schmitt logic. B grounded, A ROLE_IN and C PG_LOCAL implement AND. See TI Table 7-1. | base: U21; expansion: U21 | 0 | 2 | 3 | yes | A chip: only this type. Other types have other pins or other levels. |  |
| `TLV803EA30DBZR` | Texas Instruments | 3.08 V local DVDD supervisor, 130-270 ms release | base: U18; expansion: U18 | 0 | 2 | 3 | yes | A chip: only this type. Other types have other pins or other levels. |  |
| `TLV9022DDFR` | Texas Instruments | DDF0008A dual open-drain comparator. OUT1 and OUT2 sink PG_LOCAL on AVDD or DVDD undervoltage. | base: U13; expansion: U13 | 0 | 2 | 3 | yes | A chip: only this type. Other types have other pins or other levels. |  |
| `CL21B104KBCNNNC` | Samsung | 100nF 50V, C_0805_2012 | base: C27 C30 C38 C41 C43 C44 C45 C46 C47 C48 C70 C71 C91 C93 C107 C108 C109 C110 C112 C113 C114; expansion: C27 C30 C38 C41 C107 C108 C109 C110 C112 C114 | 3 | 34 | 39 | no |  |  |
| `RC0805FR-072K7L` | Yageo | 2.7k, R_0805_2012 | base: R30 R86 R130; expansion: R86 | 0 | 4 | 6 | no |  |  |
| `RC0805FR-0736KL` | Yageo | 36k, R_0805_2012 | base: R37 R118 R119 R120 R121 R122 R123; expansion: R37 R118 R119 R120 R121 R122 R123 | 0 | 14 | 16 | no |  |  |
| `RC0805FR-0782RL` | Yageo | 82R, R_0805_2012 | base: R144 R145 R153; expansion: R144 R145 R153 | 0 | 6 | 8 | yes | The value damps the clock lines. Case 0805. |  |
| `RC0805FR-13100RL` | Yageo | 100R, R_0805_2012 | base: R41 R42 R43 R44 R45 R46 R47 R48 R70 R95 R141 R142; expansion: R106 | 0 | 13 | 15 | no |  |  |
| `RMCF0805FT4M70` | Stackpole Electronics | 4.7M, R_0805_2012 | base: R104 R129; expansion: R104 R129 | 0 | 4 | 6 | no |  |  |
| `RT0805BRD074K99L` | Yageo | 4.99k, R_0805_2012 | base: R103 R128; expansion: R103 R128 | 0 | 4 | 6 | yes | 0.1 % and 25 ppm/K: it sets a voltage at which the board switches off. |  |
| `RT0805BRD077K5L` | Yageo | 7.5k, R_0805_2012 | base: R127; expansion: R127 | 0 | 2 | 4 | yes | 0.1 % and 25 ppm/K: it sets a voltage at which the board switches off. |  |
| `SIT8008BIF11-33E-2.048000G` | SiTime | 2.048 MHz, 3.3 V, +/-20 ppm, 2520 four-pad MEMS oscillator, active-high OE | base: Y1 | 0 | 1 | 3 | yes | The clock: 2.048 MHz, 3.3 V, case 2.5 x 2.0 mm, output enable active high. |  |
| `RC0603FR-07120RL` | Yageo | 120R, R_0603_1608 | base: R148; expansion: R148 | 4 | 6 | 11 | yes | The value damps the reset line. Case 0603. |  |
| `RC0603FR-0747RL` | Yageo | 47R, R_0603_1608 | base: R151; expansion: R151 | 1 | 3 | 8 | yes | The value damps a clock line. Case 0603. |  |
| `RC0603FR-0773R2L` | Yageo | 73R2, R_0603_1608 | base: R150; expansion: R150 | 1 | 3 | 8 | yes | The value damps a signal line. Case 0603. |  |
| `RC0603FR-0782RL` | Yageo | 82R, R_0603_1608 | base: R146 R147 R149; expansion: R146 R147 R149 | 0 | 6 | 11 | yes | The value damps signal lines. Case 0603. |  |
| `OPA388IDBVT` | Texas Instruments | Base unity buffer. Pin 1 OUT, 2 V-, 3 +IN, 4 -IN, 5 V+. Fit with 22 pF C15, then qualify null and noise. | base: U11 | 0 | 1 | 2 | yes | A chip: only this type. Other types have other pins or other levels. |  |
| `SN74LVC1G17DBVRG4` | Texas Instruments | TI part only. U24 receives the SPI clock on every board and needs the guaranteed hysteresis. Base only: U8 conditions the marker, U22 buffers Y1. | base: U8 U22 U24; expansion: U24 | 0 | 4 | 5 | yes | Texas Instruments only: the clock filter is calculated with its switching levels. |  |
| `TPS3702CX50DDCR` | Texas Instruments | Window voltage supervisor, 4.80/5.20 V (SET high, +/-4 %), +/-0.9 % accuracy, open-drain UV and OV, SOT-23-THIN (DDC) | base: U9; expansion: U9 | 0 | 2 | 3 | yes | A chip: only this type. Other types have other pins or other levels. |  |
| `TPS3808EG01DBVR` | Texas Instruments | Voltage supervisor, adjustable (G01, 0.405 V SENSE threshold), open-drain RESET, DBV SOT-23-6 | base: U10 | 0 | 1 | 2 | yes | A chip: only this type. Other types have other pins or other levels. |  |
| `TXU0204PWR` | Texas Instruments | Dual supply 2 A-to-B and 2 B-to-A, Ioff, PW TSSOP-14 | base: U7 | 0 | 1 | 2 | yes | A chip: only this type. Other types have other pins or other levels. |  |
| `TXU0304PWR` | Texas Instruments | 3 A-to-B + 1 B-to-A buffer, dual supply, Ioff/VCC disconnect, TSSOP-14 | base: U4 U5 | 0 | 2 | 3 | yes | A chip: only this type. Other types have other pins or other levels. |  |
| `AO3400A` | Alpha & Omega | Discharges reference capacitors during local fault | base: Q1 Q2; expansion: Q1 Q2 | 1 | 5 | 6 | yes | Transistor of the safety discharge. |  |
| `BAT54,235` | Nexperia | BAT54, SOT-23 | base: D15 D17 D23; expansion: D17 D23 | 4 | 9 | 10 | yes | Single diode: pin 1 anode, pin 2 free, pin 3 cathode. |  |
| `BAV199,215` | Nexperia | BAV199, SOT-23 | base: D1 D2 D3 D4 D5 D6 D9 D16; expansion: D1 D2 D3 D4 D5 D6 | 0 | 14 | 16 | yes | Double diode with very little leakage: it protects every input. |  |
| `C0805C101J5GACTU` | KEMET | 100pF C0G, C_0805_2012 | base: C10 | 0 | 1 | 3 | no |  |  |
| `C0805C220J5GACTU` | KEMET | 22pF C0G, C_0805_2012 | base: C15 | 0 | 1 | 3 | yes | C0G: together with C9 it keeps the reference amplifier stable. |  |
| `CC0805FRNPO9BN471` | Yageo | 470pF C0G, C_0805_2012 | base: C1 C2 C3 C4 C5 C6 C90; expansion: C1 C2 C3 C4 C5 C6 C90 | 0 | 14 | 16 | yes | C0G, 1 %: input filter of every channel. All from one bag. |  |
| `GMC21CG431F100NT` | Cal-Chip Electronics | 430pF C0G, C_0805_2012 | base: C9 | 0 | 1 | 2 | yes | C0G: together with C15 it keeps the reference amplifier stable. |  |
| `ERJ-P08J100V` | Panasonic | 10R, R_1206_3216 | base: R116; expansion: R116 | 0 | 2 | 4 | yes | Pulse-rated type. |  |
| `RC0805FR-0710KL` | Yageo | 10k, R_0805_2012 | base: R31 R32 R33 R34 R35 R36 R39 R40 R49 R71 R87 R101 R111 R112 R143; expansion: R36 R39 R40 R87 | 0 | 19 | 21 | no |  |  |
| `RC0805FR-072K2L` | Yageo | 2.2k, R_0805_2012 | base: R115; expansion: R115 | 0 | 2 | 4 | no |  |  |
| `RC0805FR-07499KL` | Yageo | 499k, R_0805_2012 | base: R21 R22 | 0 | 2 | 4 | no |  |  |
| `RC0805FR-13220KL` | Yageo | 220k, R_0805_2012 | base: R20 | 0 | 1 | 3 | no |  |  |
| `RC1206FR-07680RL` | Yageo | 680R 1206, R_1206_3216 | base: R96 | 0 | 1 | 3 | yes | Case 1206: it limits the current of the reference. |  |
| `RG2012P-104-B-T5` | Susumu | 100k, R_0805_2012 | base: R1 R2 R3 R4 R5 R6 R7 R8 R9 R10 R11 R12 R17 R18; expansion: R1 R2 R3 R4 R5 R6 R7 R8 R9 R10 R11 R12 | 0 | 26 | 28 | yes | 0.1 % and 25 ppm/K thin film: two of them are in every input. |  |
| `RT0805BRD0710KL` | Yageo | 10k 0.1%, R_0805_2012 | base: R97 R100; expansion: R97 | 0 | 3 | 5 | yes | 0.1 % and 25 ppm/K: reference branch and a divider of the supply watcher. |  |
| `RT0805BRD07140KL` | Yageo | 140k, R_0805_2012 | base: R99 | 0 | 1 | 3 | yes | 0.1 % and 25 ppm/K: it sets a voltage at which the board switches off. |  |
| `293D107X96R3B2TE3` | Vishay Sprague | 100uF 6.3V, CP_EIA-3528-21_Kemet-B | base: C24; expansion: C24 | 0 | 2 | 3 | yes | Tantalum, case B, 6.3 V. It has plus and minus. |  |
| `ADS1299-6PAG` | Texas Instruments | 6-channel 24-bit biopotential ADC, TQFP-64 PAG, tray | base: U1; expansion: U1 | 0 | 2 | 2 | yes | The measuring chip. ADS1299-6 only, in the case TQFP-64 (PAG). |  |
| `RC0805JR-070RL` | Yageo | 0R link, R_0805_2012 | base: R80; expansion: R81 | 0 | 2 | 4 | no |  |  |
| `81000000040` | Sinelink | Black 3P touch-proof jack, 1.5 mm contact; provisional P1 land pattern and plated slots. | base: J1 J2 J3 J4 J5 J6 J9 J10; expansion: J1 J2 J3 J4 J5 J6 | 0 | 14 | 16 | yes | The holes of the board are made for this jack. The designer checked that the electrode leads fit it. Nobody measured it independently. | Also called 850002-05. |
| `BHR-14-VUA` | Adam Tech | HOST 2x7, PinHeader_2x07_P2.54mm_Vertical_KeyShroud | base: J11 | 0 | 1 | 2 | yes | Box header 2x7 with 2.54 mm. The body must fit the outline on the board. |  |
| `SSQ-106-01-G-D` | Samtec | SSQ-106, Samtec_SSQ-106-G-D_2x06_P2.54mm | expansion: J19 | 0 | 1 | 2 | yes | Gold contacts (G), 8.51 mm high, short legs (01). |  |
| `SSQ-106-03-G-D` | Samtec | SSQ-106, Samtec_SSQ-106-G-D_2x06_P2.54mm | base: J19 | 0 | 1 | 2 | yes | Gold contacts (G), 8.51 mm high, long legs (03). |  |
| `SSQ-112-01-G-D` | Samtec | SSQ-112, Samtec_SSQ-112-G-D_2x12_P2.54mm | expansion: J18 | 0 | 1 | 2 | yes | Gold contacts (G), 8.51 mm high, short legs (01). |  |
| `SSQ-112-03-G-D` | Samtec | SSQ-112, Samtec_SSQ-112-G-D_2x12_P2.54mm | base: J18 | 0 | 1 | 2 | yes | Gold contacts (G), 8.51 mm high, long legs (03). It carries the supply between the boards. |  |

</details>

## Carrier, module and cables

<details><summary>Show the table</summary>

| Part number | Maker | What | Where it goes | Needed | Buy | Critical | Why | Accepted replacement | Note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `ESP32-S3-Zero` | Waveshare | Controller module with pins, chip ESP32-S3FH4R2 or ESP32-S3 N8R8 | controller, pulse source of Test A | 1 | 2 | yes | Pin map, carrier and program fit only this module. Not ESP32-C3-Zero and not ESP32-C6-Zero. |  | One pin is cut off by hand. A second module saves days if it is the wrong one. |
| EXP2 58 x 86 mm |  | Perfboard, 2.54 mm, single pads on one side, 31 columns and 22 rows | carrier | 1 | 2 | yes | The drawings of the carrier are made for this board. The holes must take the pins of the box header (0.64 mm square). | BusBoard PAD1, 50 x 80 mm: the board of the first drawing in hardware-a0.8/harness | With PAD1 the row of the board is the row of the drawing. The feet go into its four corner holes, see HARNESS.md section 2. |
| `BHR-14-VUA` | Adam Tech | Box header 2x7, 2.54 mm | JH1 | 1 | 1 | yes | Same type as J11. | 612014235121 (Wurth Elektronik) | J11 is in the list of the boards. |
| 1x20 socket strip, 8.5 mm high | any | Socket strip 2.54 mm for square pins, cut into two rows of 9 | XH-L, XH-R | 1 | 2 | yes | The USB guard is made for a height of 8.51 mm. | two SSW-109-01-G-S (Samtec), 1x9, 8.51 mm high |  |
| 1x40 pin strip, 2.54 mm | any | Pins 0.64 mm square | JH2, TP1, TP10, TP16, SW1 and the adapters | 1 | 2 | no |  | 61300111121 (Wurth Elektronik) as single pins |  |
| `MFR-25FRF52-470R` | Yageo | Resistor 470 ohm, 1 %, 0.25 W, with wires | RH1 to RH12 | 12 | 15 | no |  | any 470 ohm, 1 %, 0.25 W |  |
| `1N5819` | any | Schottky diode 1 A, 40 V, DO-41 | DH1 and the test lead of the expansion | 2 | 4 | no |  | 1N5819RLG (onsemi) |  |
| `BZX85C5V6` | any | Zener diode 5.6 V, 1.3 W, DO-41 | DH2 | 1 | 2 | no |  | 1N5919B, 3 W: the type of the design | Only a backup behind the regulator. A 5 W type has wires that are too thick for the holes. |
| `C315C104K1R5TA` | KEMET | Capacitor 100 nF, X7R, 2.54 mm between the wires | CH2, CH3 | 2 | 4 | no |  | C315C104K5R5TA7301 (KEMET) or any 100 nF X7R | CH2 lies under the module: at most 7 mm high. |
| `MF-R050` | Bourns | Fuse that heals itself, 0.5 A, with wires | FH1 | 1 | 2 | no |  | RXEF050 (Littelfuse) |  |
| 10 uF, 50 V | any | Electrolytic capacitor, at most 5.5 mm wide | CH4 | 1 | 2 | no |  | 1 uF to 22 uF, 50 V, not wider than 5.5 mm |  |
| `EEU-FR1E101` | Panasonic | Electrolytic capacitor 100 uF, 25 V, 6.3 mm wide | CH1 and the supply interrupter | 2 | 3 | no |  | EEU-FM1E101 (Panasonic) or any 100 uF, 25 V, 6.3 mm |  |
| `L7805CV` | STMicroelectronics | Regulator 5 V, TO-220, input up to 35 V | UH1 | 1 | 2 | no |  | any 7805 in TO-220 with the order IN, GND, OUT |  |
| Cat5e network cable, solid copper, 24 AWG, 1 m | any | Eight stiff wires with colours | the 38 links of the carrier | 1 | 1 | no |  | other stiff wire of 22 to 26 AWG with your own colours | Not the soft cable for patching. |
| Flexible wire, red and black, 22 AWG, 1 m each | any |  | host lead and lead of the expansion | 1 | 1 | no |  |  |  |
| Cable tie 2.5 x 100 mm | any |  | host lead and RUN_OK wire | 3 | 5 | no |  |  |  |
| 4 mm plug, four red and four black | any | Plug for the bench supply | EEG lead, host lead, supply interrupter, lead of the expansion | 8 | 8 | no |  |  |  |
| Red heat-shrink sleeve, 3 mm, 20 cm | any |  | marks plus | 1 | 1 | no |  |  |  |
| Screw M3 x 5 mm | any |  | three feet of the carrier | 3 | 6 | no |  | M3 x 6 mm |  |
| Screw M3 x 10 mm with one nut M3 | any |  | USB guard | 2 | 4 | no |  |  |  |
| `R30-1001002` | Harwin | Spacer M3 x 10 mm, thread inside at both ends | feet of the carrier | 4 | 4 | no |  | any M3 x 10 mm |  |
| `usb_guard.stl` | your 3D print | USB guard, 36 mm high, PLA or PETG | carrier | 1 | 1 | yes | Never use the carrier without it: a module with a USB cable could be plugged in. | no part made by hand: a gap of 2 mm more lets a plug in | File: hardware-a0.8/harness/usb_guard.stl |
| Ribbon cable with two sockets 2x7, 14 wires, 15 cm | any | Pitch of the sockets 2.54 mm | J11 to JH1 | 1 | 2 | yes | At most 17.5 cm long. A longer one disturbs the signals. | M3AAA-1406J (3M) or H3CCH-1406G (Assmann WSW), 152 mm |  |
| Jumper wire, socket at both ends, 200 mm | any |  | RUN_OK wire and the two wires of the pulse source | 3 | 5 | no |  |  |  |
| Jumper wire, pin at both ends, pins 0.64 mm | any |  | base alone: J18 hole 5 to hole 8, probe point of the dummy source | 2 | 3 | yes | Thicker pins widen the socket. |  | It must come out before the boards are joined. |
| `XHP-2` | JST | Plug housing, 2 places | EEG lead | 1 | 2 | yes | It belongs to J12. |  |  |
| `ASXHSXH22K305` | JST | Wire 22 AWG, 305 mm, with a contact at both ends | EEG lead | 1 | 2 | no |  |  | You cut it in the middle. |
| `60900213621` | Wurth Elektronik | Shunt 2.54 mm | SW1, the main switch | 1 | 2 | no |  | any 2.54 mm shunt for 1 A |  |

</details>

## Mounting parts

<details><summary>Show the table</summary>

| Part number | Maker | What | Where it goes | Needed | Buy | Critical | Why | Accepted replacement |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `971120324` | Wurth Elektronik | Spacer M3 x 12 mm with a 6 mm stud | between the two boards, feet of the base alone | 4 | 5 | yes | 12 mm: the length of the sockets needs exactly this distance. | 971120354 with 8 mm stud is the design default for the spacer only. Verify fit for either type. |
| `971100324` | Wurth Elektronik | Spacer M3 x 10 mm with a 6 mm stud | feet of the expansion and of the stack | 4 | 5 | yes | M3 x 10 mm with 6 mm stud max. Never use an 8 mm stud (971100354) with spacer 971120324: usable thread clearance is unverified. | Only 6 mm stud max (never 971100354 on 971120324) |
| Nut M3, 5.5 mm wide, with washer at most 7 mm wide | any |  | on top of the base | 4 | 6 | no |  |  |

</details>

## Parts for the tests and for practice

<details><summary>Show the table</summary>

| Part number | Maker | What | Where it goes | Needed | Buy | Critical | Why | Accepted replacement | Note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 330 ohm, 0.5 W, with wires | any | Resistor | load of the supplies, check of the carrier | 2 | 3 | no |  | two 680 ohm in parallel |  |
| 680 ohm, 0.25 W, with wires | any | Resistor | load at 3.3 V | 1 | 2 | no |  |  |  |
| 2.2 ohm, 0.5 W, with wires | any | Resistor | test lead of the expansion | 1 | 2 | no |  |  |  |
| 100 ohm, 0.25 W, with wires | any | Resistor | supply interrupter, Tests C6, F1 and F2 | 2 | 3 | no |  |  |  |
| 1 kohm, 0.25 W, with wires | any | Resistor | supply interrupter, check of the scope | 2 | 3 | no |  |  |  |
| 10 kohm, 1 %, 0.25 W, with wires | any | Resistor | dummy source, test plug, tests | 25 | 30 | no |  |  |  |
| 22 kohm, 1 %, 0.25 W, with wires | any | Resistor | stop test at R103 and R128 | 1 | 2 | no |  |  |  |
| 100 kohm, 1 %, 0.25 W, with wires | any | Resistor | supply interrupter, dummy source | 3 | 5 | no |  |  |  |
| 200 kohm, 1 %, 0.25 W, with wires | any | Resistor | Tests G2, G7 and G9 | 3 | 4 | no |  |  |  |
| 10 Mohm, with wires | any | Resistor | dummy source | 1 | 2 | no |  | ten times 1 Mohm in a row |  |
| 1 uF, 25 V or more, without plus and minus | any | Capacitor | dummy source, Test A4 | 2 | 3 | no |  |  |  |
| 100 pF, C0G, with wires | any | Capacitor | dummy source for BIAS | 1 | 2 | no |  |  |  |
| 1 nF, C0G, with wires | any | Capacitor | Test G7 | 1 | 2 | no |  |  |  |
| `AO3401A` | Alpha & Omega | P-channel transistor, SOT-23 | supply interrupter | 1 | 2 | no |  | P-channel, 20 V or more, below 0.1 ohm | The N-channel AO3400A is in the list of the boards. |
| Adapter SOT-23 to 2.54 mm | any | Small board | supply interrupter | 2 | 4 | no |  |  |  |
| Perfboard 50 x 70 mm, 2.54 mm | any |  | supply interrupter, dummy source | 2 | 2 | no |  |  |  |
| 2x12 pin header, 2.54 mm, pins 0.64 mm square | any |  | test plug for J18, Test D | 1 | 2 | yes | Thicker pins widen the socket. |  |  |
| Electrode lead with a 1.5 mm plug, touch-proof | any | The designer uses the type H88222-1.5 | dummy source to the jacks | 14 | 16 | yes | It must fit the jack 81000000040. Try one before you buy all. |  | They only join the dummy source and the jacks. Never for a person. |
| Small clip with plastic sleeve, set of 20 | any |  | loads, leads, dummy source | 1 | 1 | no |  |  |  |
| 1x20 socket strip, 2.54 mm, any height | any | Socket strip for square pins | dummy source: the resistors are only plugged in | 2 | 2 | no |  |  |  |
| Small metal box with a lid | any |  | shield of the dummy source | 1 | 1 | no |  |  |  |
| Thin insulated wire, 3 m | any |  | connections, dummy source, wire at SW1 | 1 | 1 | no |  |  |  |
| Bare wire, about 0.5 mm, 0.5 m | any |  | links, hooks, thin wires for socket holes | 1 | 1 | no |  |  |  |
| `dsPIC33CK256MC006-I/PT` | Microchip | Chip with 64 legs, 0.5 mm apart, body 10 x 10 mm | practice for U1 | 2 | 2 | no |  | any chip in the case TQFP-64, 10 x 10 mm, 0.5 mm |  |
| `ECS-160-8-36CKM-TR` | ECS | Crystal, case 2.5 x 2.0 mm with four pads | practice for Y1 | 2 | 2 | no |  | any part in this case with four pads |  |
| `RC0805FR-07150KL` | Yageo | Resistor 150 kohm, 1 %, 0805 | R20, only if Test G6 asks for it | 0 | 1 | no |  |  |  |

</details>

## Tools and instruments

<details><summary>Show the table</summary>

| Tool | What for | If you have none |
| --- | --- | --- |
| Insulating mat | It lies under every board. | A dry wooden board with a sheet of paper. Never metal. |
| Bright lamp | You must see every leg. | The light of a phone. |
| Goggles | Cut leads fly into the eyes. | Your own glasses. |
| Soldering iron with a set temperature, fine chisel tip and a thinner tip | All joints. | Nothing. An iron without a set temperature is too hot. |
| Solder wire Chip Quik SMD2SW.015, 60/40, 0.38 mm | All joints. | Another thin 60/40 wire with flux inside. No lead-free wire. |
| Flux gel, no-clean | It makes solder flow. Without it the 64 legs do not work. | Nothing. |
| Solder braid, 1.5 to 2.5 mm | It takes bridges away. | Nothing. |
| Hot air tool with a set temperature | For the oscillator Y1 and to take off chips. | Borrow one. A hair dryer is too cold, a paint stripper is too hot. |
| Two tweezers, one straight, one bent | They hold the small parts. | One fine pair. |
| Magnifier 10x | You check every joint and read the prints with it. | The camera of a phone, very close. |
| Alcohol (isopropyl), brush and cloth without fluff | It takes the flux away. | Nothing. No petrol, no perfume. |
| Wrist strap against static charge | It protects the chips from sparks. | Touch bare metal of a heater often. That is worse. |
| Small side cutters | They cut wires. | Sharp nail clippers for thin wire. |
| Caliper | It measures lengths and the gap of the stack. | Nothing for the gap. |
| Steel ruler | It lines up the jacks. | Any straight metal edge. |
| Piece of flat glass | You see on it if a board is bent. | A mirror. |
| Open spanner 5.5 mm | For the M3 nuts. | Fingers and flat pliers. |
| Soft foam | It lies under a board that has parts below. | A folded towel without loose threads. |
| Two rubber erasers | You hold one under a socket while you squeeze the boards together. Cut them 5 mm wide. | Folded cardboard of the same height. |
| Heat tape (Kapton) | It holds the ruler at the jacks. It covers plastic when you use hot air near it. | Aluminium foil for the hot air, paper tape for holding. |
| Small vise with plastic jaws, at most 40 mm wide | It holds a board upright for Tests B and D. | A helper with dry hands. A vise is better. |
| Plastic or wooden stick | It moves wires and parts without a short. | A wooden skewer. |
| Pen and a fine paint marker | For notes and marks. | Nail polish for the marks. |
| Laptop with Windows | These pages, the program and the recordings. | Nothing. |
| EEG supply: bench supply with a current limit, 8 to 9 V, output floats | It feeds the EEG board. | Nothing. No USB charger, no supply without a limit. |
| Host supply: a second output, 8.5 V, limit 500 mA, output floats | It feeds the carrier. | The second output of one supply, if the manual says that the two are isolated. |
| Oscilloscope, two channels, 100 MHz, with peak detect, infinite persistence, two 10:1 probes and holders for them | For Tests A to G. | Nothing for Test A4. Without Test A4 no U1. Without holders: a second person. |
| Third probe, or a cable from BNC to clips, for the input EXT TRIG of the scope | It tells the scope in Test A4 when the supply opens. | Test A4 works without it, but takes twice as long. |
| Generator, sine and square wave | Only for the BIAS tests. | Without it you do not do Tests G6, G7 and G9. |
| Multimeter with capacitance and 10 Mohm range | For about 400 readings. | Nothing. |
| USB-C cable that carries data | It writes the program onto the module. | Another one. Many cables only charge. |
| Every other USB-C plug you own | The guard must stop all of them. | Not needed. |
| Folder flash-kit (Way A only, not yet available) | The program for the module, with files to double-click. | Not needed. |
| Sticky labels and paper flags | For wires that look the same. | Paper and tape. |
| Notebook | Every reading and every surprise goes into it. | Not needed. |
| Small boxes, one for each stage | They keep the bags in order. | Envelopes. |
| Hand drill, 3.2 mm | For two holes of the carrier and for the box of the dummy source. | A sharp round file. |
| Glue | It holds the key pin. | Epoxy or super glue, both work. |
| Small screwdriver | For the M3 screws. | Not needed. |
| Small file | It cleans the guard and smooths cut edges. | Sand paper. |
| Wooden toothpick | It closes hole 2 of the ribbon plug. | A thin plastic stick. |
| Thin paper | For the test of the USB guard. | Not needed. |
| Shrink sleeve or insulating sleeve | It covers bare wires. | The empty insulation of a wire. |
| Four nuts M3 | They hold the spacers. | Nothing. |
| Bags for electronics and stiff boxes | For moving and storing the boards. | The bags of the chips and a lunch box. |
| USB stick | For scope files and copies. | Not needed. |
| Small flat pliers | They pull single pins out. | Nothing. |
| PuTTY serial terminal (Way B only, https://www.putty.org/) | Serial terminal for the pulse source in Test A (Way B). | Install before Test A if you use Way B; Way A uses PULSE SOURCE WINDOW.bat. |

</details>

Before: [1. Order the boards](01-boards.md) | [All pages](README.md) | Next: [3. Prepare: tools, safety, module and program](03-prepare.md)
