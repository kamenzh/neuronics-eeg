# A0.7 architecture proposal: stackable ADS1299-6 modules (6, 12 or 18 channels)

**Design run (2026-12-07):** the A0.7 design run ([run plan](A0_7_RUN_PLAN.md)) uses this
record as its architecture. M1 added §15 (closed open facts), §16 (changes during the design
run) and Appendix A (the 64-pin ADS1299-6 table that the M2 netlist check uses). Review
dispositions follow in §17 once the M1 reviews return.

**Status:** proposal, documentation only. No schematic, PCB, BOM or firmware exists for
A0.7. Nothing was ordered, carted, uploaded or flashed. Written 2026-12-07 on branch
`a0.7/stackable-ads1299-6`, based on `main` at `62468e6` (A0.6 merged). A0.5
(`hardware/`) and A0.6 (`hardware-a0.6/`) are unchanged.

**Owner request (Kamen, 2026-12-07, paraphrased):** design a board for one six-channel
chip that is stackable. Build one six-channel board first. If that is not enough, order
another set of parts, solder a second identical board and stack it on top. Built-in
connectors share the reference and the bias, so the whole stack uses one REF and one
BIAS electrode. Is it a good idea, is it possible, and how?

The implementation brief for the design run is [A0_7_STACK_PROMPT.md](A0_7_STACK_PROMPT.md).
Every number below can be regenerated with
`python hardware-a0.7/tools/stack_calcs_a07.py` (no packages needed).

**Evidence tags:** **[DS]** manufacturer datasheet or drawing, read for this record;
**[repo]** this repository at `62468e6`; **[A0.6]** the reviewed A0.6 records, which
carry their own sources; **[calc]** arithmetic in the calculator above;
**[assume]** an engineering assumption that a later step must confirm;
**[verify]** a fact to check before schematic capture; **[pending]** a bench
measurement.

**Safety (unchanged).** This is a bench prototype. The shared-ground buffers give no
galvanic isolation. No electrode goes on a person with this assembly until the carrier,
the whole-system fault and leakage review and the bench measurements are done
(AGENTS.md).

---

## 0. Verdict

**Yes, it is a good idea, and yes, it is possible.**

- **TI designs the ADS1299 for this.** Several devices can share SCLK, DIN and DOUT, each
  with its own chip select (cascaded mode). They can share one clock and one START line,
  so all of them convert at the same instant. One device's bias amplifier can drive the
  body while the others' bias amplifiers are switched off [DS SBAS499C §10.1.4, §9.3.2.4.5,
  Figure 39].
- **It has been done before.** OpenBCI's Cyton + Daisy is a stack: the Daisy card carries
  a second ADS1299 and takes power, SPI, chip select, clock and reset from the main board
  through pass-through headers [OpenBCI docs, read 2026-12-07]. OpenBCI's documentation
  does not say how it shares the electrode reference or BIASINV, so A0.7 does not rely on
  that detail.
- **It matches the earlier research.** The channel-count research (uncommitted
  `docs/CHANNEL_COUNT_RESEARCH.md` in the decision worktree, 2026-12-06) recommended
  bringing up one six-channel ADC first, then going to 12 channels. A stack does both
  with the same design.

**What you gain:**
1. Your first board is a simple six-channel board, which is the easiest to bring up and
   debug.
2. The 12-channel or 18-channel system is only built when you need it. Each step costs
   one more parts kit, about US$77 of which is the ADC (Mouser, 6 Dec, before VAT
   [conv]).
3. JLCPCB's minimum order is five boards, so one order gives the base, two expansions,
   one board to use as a soldering jig and one spare.
4. A faulty module can be swapped without touching the others.
5. The open A0.6 items are fixed in the design: a power-good bit in every frame (E2-02),
   a power-down default that does not depend on the oscillator (R3-02) and a two-wire
   marker input (E2-07).

**What it costs (honestly):**
1. **One op-amp in the reference path.**
   - **The problem it solves:** a passive shared reference lets in more mains as boards
     are added, because one REF electrode would have to drive every board's input filter
     (−56 dB with two boards and −50 dB with three at 10 kΩ, §6.1).
   - **How:** A0.7 copies one channel's input filter for the REF electrode on the base
     and buffers it with an OPA376 (§6). The REF electrode then drives exactly one load,
     like every channel electrode.
   - **Result:** the matching does not change when a board is added, and it is as good
     as a single A0.5 board, better than A0.6.
   - **The price:** about 4 % more resistor-plus-buffer noise per channel [calc] and one
     more part to qualify on the bench. If it misbehaves, it can be bypassed without a
     new board.
2. **More parts per channel.** Every module repeats the regulator, decoupling and
   connectors. Two modules cost more than one A0.6 board.
3. **Mechanics.** Two stacking connectors per board, four standoffs, a taller assembly
   (about 27 mm for three boards) and a hand-soldering jig.
4. **At most three modules (18 channels)** without changing J11, because J11 has three
   chip-select lines (§4.6).
5. **A new layout that has never been built.** The full A0.6 process of reviews, checks
   and bench steps applies again. A0.6 stays a finished, reviewed alternative.

**Recommendation:** go ahead with A0.7 as the main path if you want to grow the channel
count step by step. Build and bring up the base alone first; stack the second module
only after the base streams clean data.

---

## 1. Summary of decisions

| # | Decision | Section |
| --- | --- | --- |
| 1 | One PCB design, two assembly variants: **Base** (slot 1) and **Expansion** (slots 2, 3). Same copper, different fitted parts | §2 |
| 2 | Base at the **top** of the stack; expansions plug in underneath | §2.3 |
| 3 | Samtec **ESQ** stack-through sockets, lead style **-13**, board gap **11.05 mm**: J18 2×12 digital and power, J19 2×6 analog | §3 |
| 4 | Cascaded SPI. Each module selects its chip select (CS1/CS2/CS3) with one 0 Ω link, and its slot code with 1 kΩ straps on GPIO3/GPIO4 | §4 |
| 5 | One 2.048 MHz oscillator on the base clocks every ADC. Its output enable is a **stack-wide power-good interlock** (DVDD, VBAT and every module's AVDD) with a 12–28 ms delay, not PWDN | §5 |
| 6 | **Buffered reference.** On the base, the REF chain is identical to a channel chain and feeds an OPA376 buffer. Each module takes `REF_BUF` through 10 kΩ + 470 pF to its INxN pins. Matching is independent of stack height; the buffer can be bypassed without a respin | §6 |
| 7 | Only the **base bias amplifier** runs, sensing the base's 6 P + 6 N inputs (loop gain ≈ 55). Expansions power theirs down. An optional BIASINV bus pin allows TI's Figure 39 join later | §7 |
| 8 | VBAT shared through the stack; **each module has its own AVDD regulator** and two 499 Ω bleeds; **DVDD comes from the base** | §8 |
| 9 | Each module's **AVDD power-good** (TPS3808G50) reaches its GPIO2 and the interlock. A **VBAT monitor** stops the clock before any regulator can drop out | §8.6 |
| 10 | Marker J17 becomes a **two-wire** input with the pull-up on the board (base only); the marker reaches every module's GPIO1 | §9 |
| 11 | J11 keeps A0.6 pins 1–13; **pin 14 changes from DRDY2 to CS3** | §4.6 |
| 12 | F1 becomes a 0.20 A hold PTC (101.5 mA worst case for three modules): **MF-MSMF020/33X-2**, changed in M1 from MF-MSMF020-2, which Bourns marks "not recommended for new designs" (§16 C-01) | §8.3 |

---

## 2. Stack concept

### 2.1 Two variants of one board

Every board has the same copper and the same footprints. The bill of materials decides
whether a board is the base or an expansion.

| Function | Every module | Base only (do not fit on expansions) |
| --- | --- | --- |
| ADC | U1 ADS1299-6PAG with TI's full decoupling (A0.6 U1 set) | — |
| Channel inputs | CH1–CH6: jack, 2 × 100 kΩ 0.1 %, 470 pF C0G 1 %, BAV199 (A0.5 chain) | — |
| Electrode reference | R97 10 kΩ 0.1 % from `REF_BUF` and C90 470 pF C0G 1 % at the six INxN pins (`REF_MOD`) | REF jack J9, REF chain (2 × 100 kΩ 0.1 %, C9, C15 trim position, BAV199), U11 OPA376 buffer, R96 100 Ω |
| Bias | BIASIN to GND. R58 (0 Ω, DNP) from BIASINV to the bus | BIAS jack J10, R20 1 MΩ ∥ C10 1.5 nF, R21/R22 499 kΩ |
| Analog supply | U2 TPS7A2450 from VBAT, 2 × 499 Ω bleeds, U9 AVDD supervisor | — |
| Digital supply | Local DVDD decoupling | U3 TPS7A2433 and R51 1 kΩ bleed |
| Battery entry | — | J12, F1, D10 SS14, SW1 |
| Clock | CLKSEL 10 kΩ to GND, R72 (DNP, internal-oscillator fallback), D18 into the `STACK_PG` interlock | Y1 SiT8008, R70, R71, R92 `STACK_PG` pull-up, U10 DVDD supervisor, U12 VBAT supervisor with R99/R100 |
| Host interface | DOUT 1 kΩ (R54), DRDY 100 kΩ pull-up and test point, CS link and slot straps | J11, U4/U5/U7 TXU0304, host-side series resistors, bus pull-downs and source resistors |
| Marker | GPIO1 through 1 kΩ, 100 kΩ pull-down | J17, U8, its pull-up and protection network |
| Stack | J18, J19, four M3 holes | — |

Base-only parts that are left off on an expansion are marked DNP in the expansion BOM.
§10 lists the designators.

### 2.2 Slots

| Slot | Variant | Chip select | GPIO4 GPIO3 | Global channels |
| --- | --- | --- | --- | --- |
| 1 | Base | CS1 (R80 fitted) | 0 1 | CH1–CH6 |
| 2 | Expansion | CS2 (R81 fitted) | 1 0 | CH7–CH12 |
| 3 | Expansion | CS3 (R82 fitted) | 1 1 | CH13–CH18 |
| — | Unconfigured (no link fitted) | none: a local 100 kΩ pull-up keeps CS high | 0 0 | firmware refuses |

Firmware numbers channels by slot, not by physical position. Put slot 2 directly under
the base and slot 3 at the bottom, so the jack rows read CH1–6, CH7–12, CH13–18 from the
top down. Each board has a silkscreen slot box to tick and a "SLOT" table.

### 2.3 Why the base goes on top

J11 (vertical 2×7 host header with its cable), SW1, J12 (battery) and J17 (marker) are
tall parts that need hand and cable access. On the top board nothing sits above them.
Every expansion below has those footprints empty, so nothing collides. Silkscreen on
every board: **"BASE = TOP OF STACK"** and **"STACK ONLY WITH POWER OFF"**.

---

## 3. Stack connectors and mechanics

### 3.1 Connector choice

Samtec ESQ is a socket strip with long square tails that pass through the board. The
tails plug into the socket of the board below, so one part per position carries a signal
through the whole stack [DS Samtec F-226 rev 16JUN26; print ESQ-1XX rev CN].

| ESQ lead style | Tail A (from the seating plane) | Body B | Result on 1.6 mm boards |
| --- | --- | --- | --- |
| **-13 (chosen)** | 7.36 mm | 11.05 mm | Upper board rests on the lower socket body: gap **11.05 mm**, insertion **5.76 mm** (allowed 3.68–6.35) [calc] |
| -34 (fallback 1) | 7.11 mm | 16.13 mm | Rests on the body: gap 16.13 mm, insertion 5.51 mm. More clearance, taller stack |
| -14 (fallback 2, PC/104 style) | 12.19 mm | 11.05 mm | Needs standoffs: gap 15.29–17.96 mm (PC/104 uses 15.24 mm) [calc] |

Other ESQ facts [DS F-226]: 2.54 mm pitch, 0.64 mm square tail, 5.7 A per pin, 515 VAC
rating, recommended PCB hole Ø1.02 mm (0.040") [DS ESQ-SDT]. "Lead-Free Solderable: No,
Lead Wave only". Read this as: the plastic is not rated for lead-free reflow
temperatures, and Samtec qualifies tin-lead wave soldering. Hand soldering is not
listed. **V-08:** confirm a hand-solder process with Samtec. Otherwise qualify it on a
spare bare board before the real build: 63/37 tin-lead solder, a temperature-controlled
iron, no visible softening or tilt, and full pin retention after five mate/unmate
cycles. Record the iron temperature and time per pin. Until then the process is
[assume].
Samtec notes that some lengths are non-standard and non-returnable.

**[verify] before schematic:** `ESQ-112-13-G-D` (2×12) and `ESQ-106-13-G-D` (2×6) are
orderable at DigiKey or Samtec in the plating chosen, and the tail datum A is measured
from the seating plane on the print, as assumed above. If -13 is not orderable, use -34
and redo §3.3.

### 3.2 Pin maps

ESQ "-D" numbering: pins 1 and 2 share the first column, 3 and 4 the second, and so on.
Odd pins are one row, even pins the other.

**J18, digital and power, 2×12** (placed on the digital side, away from the jacks):

| Column | Odd pin | Even pin |
| ---: | --- | --- |
| 1 | 1 VBAT | 2 VBAT |
| 2 | 3 GND | 4 GND |
| 3 | 5 DVDD_3V3 | 6 DVDD_3V3 |
| 4 | 7 GND | 8 STACK_PG |
| 5 | 9 ADS_START | 10 ADS_RESET_N |
| 6 | 11 ADS_PWDN_N | 12 MARK |
| 7 | 13 ADS_CS1_N | 14 ADS_CS2_N |
| 8 | 15 ADS_CS3_N | 16 SPI_MISO |
| 9 | 17 SPI_MOSI | 18 GND |
| 10 | 19 GND | 20 SPI_SCLK |
| 11 | 21 GND | 22 GND |
| 12 | 23 ADS_CLK | 24 GND |

Rules behind the map:
- VBAT has only GND neighbours, so one column of offset cannot put battery voltage on
  DVDD.
- SCLK and CLK have GND on every side.
- Slow control lines, including the static `STACK_PG` interlock (§5), sit together.
- Eight GND pins carry the return currents.

**J19, analog, 2×6** (placed on the analog side between U11's position and the ADC's
INxN pins, away from J18):

| Column | Odd pin | Even pin |
| ---: | --- | --- |
| 1 | 1 GND | 2 GND |
| 2 | 3 REF_BUF | 4 GND |
| 3 | 5 GND | 6 GND |
| 4 | 7 GND | 8 GND |
| 5 | 9 GND | 10 GND |
| 6 | 11 BIASINV_OPT | 12 GND |

Both analog signals have GND on all sides.
- `REF_BUF` is a buffer output with low impedance, so no high-impedance electrode net
  crosses a connector or runs across a board.
- `BIASINV_OPT` connects to nothing unless its DNP 0 Ω link R58 is fitted (§7).
- Pin 7 is GND; it was a spare signal position in the first proposal.

**Keying:** J18 and J19 are placed so that a board rotated 180° cannot mate. A check
script rotates every tail position 180° about the board centre and confirms none lands
within 1.27 mm of a socket contact. The four M3 holes are symmetric and do not key the
board; the connectors do.

### 3.3 Heights and clearances [calc]

- Board gap 11.05 mm, vertical jack pitch 12.65 mm.
- The jack body is 6.4 mm tall, and its pins stick out about 2.4 mm below the board
  (4 mm below the body) [DS P1 drawing 36619-50 rev H]. Above each jack, the same jack on
  the board above has its pins: 11.05 − 6.4 − 2.4 = **2.25 mm** clearance.
- **Height rule for every top-side part:** part height + protrusion below the board
  above at the same position + 0.5 mm ≤ 11.05 mm. Base-only THT leads (J11, J12, SW1,
  J17) are clipped to ≤ 1.5 mm. No components on the bottom side. Test points are SMT
  pads or loops no taller than 6 mm.
- Plugs: 12.65 mm vertical pitch against an assumed widest grip of 9.6 mm leaves
  3.05 mm. The 10 mm horizontal pitch is the tighter limit, as on A0.6 ("Before I order"
  item 1: measure a real plug).
- Standoffs: four M3 holes at the corners, M3 × 11 mm hex standoffs between boards (the
  0.05 mm difference from 11.05 mm is taken up by the board). The ESQ tails stick out
  5.76 mm below the bottom board, so its feet are at least 8 mm tall.
- Stack height from the underside of the bottom board to the top of the base: 1.6 mm (one
  board), 14.2 mm (two), 26.9 mm (three).

### 3.4 Board outline and jacks

- Target 90 × 90 mm, never over 100 × 100 mm (JLCPCB's lower price tier for 4-layer
  boards [verify current pricing]). 4 layers, 1.6 mm, A0.6 stack-up: In1 solid GND with
  no tracks, In2 routing plus GND pour.
- Eight jack positions at 10.0 mm pitch on one edge, in A0.6 order: BIAS, CH6 … CH1, REF.
  Expansions leave BIAS and REF empty. Jack P1 `8R003661901F` with the A0.5/A0.6
  footprint.
- The A0.5 rule stays: no ground pour in the jack zone behind the raw electrode terminals
  ([hardware/routing/README.md](../hardware/routing/README.md)).

### 3.5 Assembly

1. Solder all SMT parts and the jacks first.
2. Solder J18 and J19 last, with a **spare bare PCB as the alignment jig**: put the tails
   through the jig board's holes, 11 mm below, so every tail is straight and on the
   grid. Then solder.
3. Clip all base-only THT leads to ≤ 1.5 mm.
4. Stack with power off: SW1 open, J11 unplugged, battery disconnected. Fit the
   standoffs on the lower board, press the upper board straight down and screw it.

---

## 4. Digital bus

### 4.1 Cascaded SPI

TI's cascaded mode (Figure 70a): SCLK, DIN (MOSI) and DOUT (MISO) shared, one CS per
device; a deselected device's DOUT is high-impedance; each device is programmed on its
own. Daisy-chain mode is rejected because then "the BIAS driver cannot be shared"
[DS §10.1.4]. DAISY_IN goes to GND on every module [DS §10.1.4.2].

Each module's DOUT goes through its own R54 1 kΩ to `SPI_MISO`. If two devices ever drive
at once, the current is limited by the resistors: worst case one device high against two
low is 3.3 V / 1.5 kΩ = 2.2 mA through the lone driver [calc]. TI gives no output
contention rating, so bench step P-08 measures the voltage across each R54 at power-up
with IF_EN low, when all three CS lines are low (as A0.6 bench did for two devices).

### 4.2 Chip select and slot straps

- **CS link:** each module has three 0 Ω positions, R80 (CS1), R81 (CS2) and R82 (CS3),
  from the bus lines to its ADC CS pin. Fit exactly one.
- **Local pull-up:** R86 100 kΩ from the ADC CS pin to DVDD, so an unconfigured module
  stays deselected and cannot fight on MISO.
- **Power-up low:** the base pulls each CS bus line low through 10 kΩ (TI §11.1, as A0.6).
  Against one module's 100 kΩ pull-up, the line rests at 0.30 V, below VIL = 0.66 V
  [calc].
- **Slot straps:** GPIO3 and GPIO4 each have a 10 kΩ pull-down that is always fitted
  (TI §10.1.1 asks for ≥ 10 kΩ to DGND) and a 1 kΩ pull-up (R83 on GPIO3, R84 on GPIO4)
  fitted for a "1". A fitted strap reads 3.0 V (VIH 2.64 V); an unfitted one reads at
  most 0.1 V with 10 µA leakage [calc]. Both straps draw 0.3 mA each. No combination of
  fitted parts gives an in-between voltage.
- The slot code appears in every status word, so a module that answers on the wrong CS
  is caught in the first frame. It also confirms the bit order of the GPIO field on the
  bench.

**Assembly mistakes and how they show up:**

| Mistake | Effect | Detection |
| --- | --- | --- |
| No CS link | Module invisible | Firmware finds fewer modules than expected |
| CS link and straps disagree | Wrong slot code on that CS | Start-up check, then every frame |
| Two modules on one CS with identical straps | Both drive MISO through 1 kΩ: identical ID and slot code, garbage samples | Input-short noise self-test at start-up (§11 step 9); the missing slot reports no module |
| Strap missing or extra | Wrong code | Start-up check |

### 4.3 Shared control lines and defaults

START, RESET_N and PWDN_N are shared by all modules, driven by U5 on the base, as on
A0.6. The base pulls each of them, SCLK, MOSI and CS1–CS3 low through 10 kΩ. **PWDN goes
back to 10 kΩ**, because Y1's output enable no longer hangs on it (§5): worst case 3 ADC
inputs at 10 µA plus buffer leakage gives 0.35 V, below 0.66 V [calc].

### 4.4 Edges on a longer bus

The bus is about 15 cm of copper for three modules: about 3 cm on each board plus 12.65 mm
of connector per level and a stub to each ADC [assume]. A 2–3 ns buffer edge is short
compared with that, so ringing could double-clock SCLK [A0.6 §B4, assume]. Rule: every
signal driven onto the stack leaves its driver through a series resistor within 3 mm of
the driver pin, start value **100 Ω**. This applies to SCLK, MOSI, CS1–CS3, START, RESET,
PWDN, MARK and ADS_CLK (R70). With about 30 pF of bus, the edge becomes about 8 ns, so the
bus behaves as one lumped node [calc]. The bench checks edges at the farthest ADC against
the A0.6 limits (−0.3 V to DVDD + 0.3 V, one threshold crossing per edge; A0.6 review
E2-06).

### 4.5 Timing

| SCLK | 1 module | 2 modules | 3 modules |
| ---: | ---: | ---: | ---: |
| 1 MHz | 173 µs | 346 µs | 519 µs (13 % of a 250 SPS period) |
| 2 MHz | 89 µs | 178 µs | 267 µs (6.7 %) |
| 4 MHz | 47 µs | 94 µs | 141 µs |

[calc: 168 bits per device plus 5 µs of CS overhead. The 21-byte frame of the -6 is
pending the A0.6 §A3 multiple-readback test.] MISO: 1 kΩ × about 35 pF gives a 35 ns time
constant against 250 ns half-periods at 2 MHz [calc, assume capacitance]. Start at 1 MHz
and 250 SPS, then raise SCLK to 2 MHz. Use 4 MHz only after a bench check. Only the base's
DRDY goes to the host. Each expansion's DRDY has a 100 kΩ pull-up (TI §10.1.1) and a test
point for skew measurements.

### 4.6 J11

| Pin | Net | Dir. | Change from A0.6 |
| ---: | --- | --- | --- |
| 1 | GND | — | — |
| 2 | key (isolated pad, post removed, cavity blocked) | — | — |
| 3 | HOST_SPI_SCLK | host → board | — |
| 4 | HOST_SPI_MOSI | host → board | — |
| 5 | HOST_SPI_MISO | board → host | — |
| 6 | HOST_ADS_CS1_N | host → board | — |
| 7 | HOST_ADS_DRDY_N (base) | board → host | — |
| 8 | HOST_ADS_RESET_N | host → board | — |
| 9 | HOST_ADS_START | host → board | — |
| 10 | HOST_ADS_PWDN_N | host → board | Y1 no longer on this net |
| 11 | HOST_3V3 | host → board | — |
| 12 | IF_EN | host → board | — |
| 13 | HOST_ADS_CS2_N | host → board | — |
| 14 | **HOST_ADS_CS3_N** | **host → board** | **was DRDY2 (board → host)** |

- U7 now carries CS2 (A1→B1) and CS3 (A2→B2). Its unused A3 input and B4 input are tied
  to GND [verify TXU0304 unused-input rule].
- CS3 gets the same defaults as CS2: 10 kΩ low on the B side, 100 kΩ to HOST_3V3 on the
  A side.
- P4 GPIO49 becomes an output [verify on the ESP32-P4 datasheet: output-capable, reset
  state].
- The A0.6 14-way harness fits unchanged.
- **Firmware rule (protects A0.6 boards):** the host keeps GPIO49 an input until it has
  read slot code 01 from the device on CS1 (§11). On an A0.6 board, pin 14 is a buffer
  output, and two outputs would fight through 33 Ω.
- Never run A0.6 firmware on an A0.7 stack. Its pull-down on GPIO49 against the 100 kΩ
  pull-up can leave CS3 at about 1 V.

A fourth module would need a fourth CS. That means a bigger J11, or a 2-to-4 decoder that
would break the "all CS low at power-up" default. It is out of scope.

---

## 5. Clock and power-up order

- **Y1** SiTime `SIT8008BI-33-33E-2.048000` on the base, as A0.6 (±50 ppm, OE pin, start-up
  ≤ 5 ms, no runt pulses) [A0.6 §B2]. It feeds R70 (100 Ω start value) and the `ADS_CLK`
  bus. R71 100 kΩ holds CLK low while Y1 is disabled. Every module has CLKSEL pulled low
  through 10 kΩ, a test point on its CLK pin, and a CLK stub shorter than 30 mm.
- **Output enable, the R3-02 fix: a stack-wide power-good interlock.** Y1 OE = `STACK_PG`,
  a bus line on J18 pin 8 with R92 10 kΩ to DVDD on the base. Open-drain supervisors
  pull it low:
  - U10 `TPS3808G33DBVR` (base) watches DVDD and drives `STACK_PG` directly.
  - U12 `TPS3808G01DBVR` (base) watches `VBAT` through R99 130 kΩ / R100 10 kΩ (0.1 %),
    drives `STACK_PG` directly, and is described in §8.6.
  - **Every module's** U9 `TPS3808G50DBVR` (AVDD) drives its own `PG_LOCAL`, which pulls
    `STACK_PG` low through D18 BAT54 (anode on `STACK_PG`, cathode on `PG_LOCAL`).
  - The diode lets any module stop the clock, but one module's fault cannot pull another
    module's `PG_LOCAL` low. So each GPIO2 still reports its own AVDD.
  - Each supervisor releases 12–28 ms after its rail is good (CT open) [DS TPS3808
    SBVS050N §6.6].
  - Low level: VOL ≤ 0.4 V at 1 mA [DS §6.5], plus BAT54 VF ≤ 0.32 V at 1 mA [verify on
    the BAT54 sheet], is ≤ 0.72 V. That is below Y1's OE VIL of 0.99 V [calc §9], with no
    reliance on Y1's internal pull-up.
  - PWDN no longer touches Y1.
- **Why this order:** TI asks for the supplies to settle *before* the master clock starts,
  then tPOR, then a reset [DS §11.1, Figure 76]. With every module's AVDD, the shared DVDD
  and VBAT in the interlock, CLK stays low (R71) until every fitted module's rails are in
  regulation, on any input ramp. Bench P-05 is a pass/fail gate: on a 0.1 V/s ramp, CLK must
  not toggle until every module's AVDD exceeds 4.75 V. A local regulator fault is the
  exception that §8.6 states.
- **Thresholds** [calc §9, DS SBVS050N Table 4-1, §6.5]:
  - DVDD (G33): trips at 3.03–3.11 V. That is above the oscillator's 2.97 V minimum.
    It releases at ≤ 3.19 V, below the regulator's worst-case 3.23 V.
  - AVDD (G50): trips at 4.58–4.72 V and releases at ≤ 4.84 V, below the regulator's
    worst-case 4.90 V.
  - VBAT (G01): trips at 5.55–5.79 V and releases at ≤ 5.97 V (§8.6).
  - No supervisor can stay stuck low on a healthy board with a pack above about 7 V.
- **A clock that stops is a fault signal.** If any rail sags during a recording, the clock
  stops within about 20 µs (SENSE to RESET [DS §6.6]) and DRDY stops. The host treats a
  DRDY timeout as a lost epoch and discards the frame before it (§11).
- **Diagnosing a stack that will not clock:** every module has a PG test point. Removing
  one module's D18 takes that module out of the interlock for fault-finding (bench only).
- **Fallback (no Y1):** fit R72 (10 kΩ CLKSEL pull-up) on the base only. Leave Y1 and
  R70 off. The base ADC then drives `ADS_CLK` with the CONFIG1 register bit CLK_EN = 1, using A0.6's
  master-first sequence [A0.6 §F fallback]. Accuracy drops to ±0.5 % at 25 °C.

---

## 6. Electrode reference: buffered, so adding boards costs nothing

### 6.1 The problem with a passive shared reference

How well mains common-mode is rejected depends on the REF path and each channel path
delaying the 50 Hz common mode by the same amount.
- **Channel path:** each channel electrode (impedance Ze) drives one network,
  200 kΩ into 493 pF:
  - 470 pF C0G;
  - 20 pF ADC pin, typical [DS p.9];
  - about 3.4 pF of copper (A0.6 mean).
- **Passive REF path across a stack:** the one REF electrode must charge N such
  networks. Its own impedance then adds a delay N times larger than a channel
  electrode's. This leaves a common-mode-to-differential term of
  (N − 1) · Ze_ref · ω · C [calc §1b]:

| REF electrode impedance | N = 1 | N = 2 | N = 3 |
| ---: | ---: | ---: | ---: |
| 5 kΩ | 0 | −62 dB | −56 dB |
| 10 kΩ | 0 | −56 dB | −50 dB |
| 20 kΩ | 0 | −50 dB | −44 dB |

No passive trick removes it.
- Scaling each module's REF resistor up by N and its capacitor down by N would match.
  But then every board would need re-soldering whenever the stack height changes, and
  the reference resistor noise would grow with N.
- One shared filtered node, as on A0.6, matches for only one N. It cannot reach N = 4,
  and it runs a 200 kΩ node through every connector.

### 6.2 Circuit (chosen)

**Base only: a REF chain identical to a channel chain, then a buffer.**
- J9 → 100 kΩ 0.1 % → 100 kΩ 0.1 % → `REF_FILTERED`.
- `REF_FILTERED` has C9 + C15 to GND and a BAV199 to AVDD and GND, as every channel node
  does.
- `REF_FILTERED` → U11 `OPA376AIDBVR` +IN. U11 is a unity-gain buffer, OUT tied to −IN,
  powered from the base AVDD with 0.1 µF at V+.
- U11 OUT → R96 100 Ω → `REF_BUF` → J19 pin 3, and this module's own network.
- The REF electrode now drives exactly one channel-like load at any stack height.

**Every module, base included:**
- `REF_BUF` → R97 10 kΩ 0.1 % → `REF_MOD`, with C90 470 pF C0G 1 % to GND (the same part
  as the channel capacitors) → the six INxN pins.
- MISC1 = 0x00 and SRB1/SRB2 unused, as A0.5.
- This network delays the reference by 5.95 µs, the same on every module and independent
  of N.

**Delay compensation:** the base REF node is made 5.95 µs / 200 kΩ = 29.8 pF lighter than
a channel node, so the two delays nominally add up to the channel's 98.7 µs.
- The match is nominal, not exact (review B-01). R96 carries the 50 Hz charging current of
  every module's REF network, so it adds 0.06 µs at N = 1 and 0.18 µs at N = 3. That is
  −94 to −85 dB, and nulling C15 at N = 1 leaves at most 0.12 µs (−88 dB) at N = 3
  [calc §1a].
- The 5 pF pin spread used below is an assumption: TI gives the 20 pF input capacitance as
  typical only [DS SBAS499C p.9]. P-02 measures the result at N = 1, 2 and 3.
- C9 + C15 = 445.7 pF, allowing 13 pF of OPA376 input capacitance [DS SBOS406G §6.7] and
  5 pF of copper.
- Start: C9 430 pF C0G 1 %, plus the C15 0805 trim position.
- Recompute from the routed copper and null on the bench, as A0.6 did with C15
  [calc §1a].

On expansions, the REF chain, C9, C15 and U11 are not fitted. The empty J9 footprint
connects only to the unfitted first resistor, so it is isolated. A test point sits on
`REF_BUF`, which is low-impedance and safe to probe. `REF_FILTERED` gets no test point:
it is a 200 kΩ node, and a probe would unbalance it.

### 6.3 What it buys [calc §1a, §1b]

| Term at 50 Hz | Passive per-module (first proposal) | Shared passive node (A0.6 style) | **Buffered (chosen)** |
| --- | --- | --- | --- |
| Stack loading, Ze_ref = 10 kΩ | −56 dB (N = 2), −50 dB (N = 3) | 0 for the trimmed N only | **0 for any N**; R96 adds ≤ −85 dB (§6.2) |
| ADC pin-capacitance spread on the REF side | −56 dB per module, untrimmable | grows with 6N pins (90 pF at N = 3) | **−81 dB** (pins sit behind 10 kΩ, not 200 kΩ) |
| C9 tolerance 1 % | −71 dB | −71 dB | −71 dB |
| One channel's own pin spread (5 pF) | −70 dB | −70 dB | −70 dB |
| Buffer gain error (AOL ≥ 120 dB) | — | — | −120 dB |
| Electrode mismatch 2 / 5 / 10 kΩ | −70 / −62 / −56 dB | same | same |
| Re-trim when a board is added | no | yes | **no** |
| High-impedance electrode net through the connectors | yes (`REF_RAW`) | yes (200 kΩ node) | **no** (`REF_BUF` is an op-amp output) |
| DC offset from INxN bias currents | 0.36 mV | up to 1.1 mV | **about 20 µV, an estimate** (6 × 300 pA typical × 10 kΩ, plus OPA376 10 pA × 200 kΩ; BAV199 leakage not counted) [calc §1c] |

With the buffer, the reference matching is as good as one A0.5 board's and better than
A0.6's, for any number of boards.
- What is left is what no circuit can fix: the difference between the electrodes'
  own impedances.
- Good skin preparation and gel (≤ 5–10 kΩ, as the channel-count research found) is the
  remaining lever.
- Later, firmware can measure each electrode's impedance with the ADS1299 lead-off
  current source (feature off by default).

### 6.4 Buffer part [DS TI SBOS406G, read 2026-12-07]

| OPA376 parameter | Value | Why it matters |
| --- | --- | --- |
| Voltage noise | 7.5 nV/√Hz at 1 kHz; 0.8 µVpp 0.1–10 Hz | Small next to the 200 kΩ resistor's 57.6 nV/√Hz |
| Current noise | 2 fA/√Hz | 0.4 nV/√Hz across 200 kΩ, negligible |
| Input bias current | 0.2 pA typical, 10 pA max at 25 °C | 2 µV across 200 kΩ |
| Input range | (V−) − 0.1 V to (V+) + 0.1 V; CMRR specified for VCM < (V+) − 1.3 V = 3.7 V | With bias on, the body sits near AVDD/2 = 2.5 V. With bias off (the firmware default) nothing sets the body common mode, and above 3.7 V the CMRR is unspecified. No accuracy claim covers bias-off body recordings until P-07 sweeps 0.3–4.7 V with bias off and on (review B-02) |
| Open-loop gain | ≥ 120 dB | Gain error ≤ 1 ppm |
| Supply | 2.2–5.5 V, 950 µA max | From the base AVDD |
| Output | Ro 150 Ω; capacitive load per its typical-characteristics figure | R96 isolates the bus copper |
| DBV pins | 1 OUT, 3 +IN, 4 −IN, 5 V+ (V− on pin 2 [verify in the pin table]) | — |
| Type | Not chopper-stabilized | No chopping ripple that could alias against the ADS1299 modulator |

**Noise cost** [calc §11; estimates from a peak-to-peak to rms conversion and a 1/f
extrapolation, not guaranteed integrated noise (review B-08)]:
- The REF path rises from 0.362 to 0.392 µV rms over 0.5–40 Hz, which is +8 %.
- One channel's resistor-plus-buffer noise rises from 0.512 to 0.533 µV rms, which is
  +4.3 %.
- The REF part is common to the channels of a module, so a common-average reference
  removes it too.

**Pin-compatible alternate:** `OPA388IDBVR` [DS SBOS777D].
- It is zero-drift and zero-crossover, with 0.14 µVpp voltage noise. But its 100 fA/√Hz
  current noise gives 20 nV/√Hz across 200 kΩ, and its bias current is up to 350 pA.
- It runs a 200 kHz auto-calibration, whose harmonics need checking against the 512 kHz
  modulator.
- Fit it only if the bench shows OPA376 crossover distortion, meaning the body common
  mode sits above 3.7 V.

### 6.5 Faults

- **Board off, REF contact driven:** the current reaches only the base, through 200 kΩ
  into the BAV199 and U11 input diodes. It is counted in the base injection bound
  (§8.4).
- **Base on, an expansion's AVDD dead:** `REF_BUF` at about 2.5 V pushes 0.25 mA through
  R97 into that module's INxN pins, well inside the ADS1299's 10 mA input-current limit.
  That module's AVDD rises to 0.064 V [calc §2].
- **`REF_BUF` shorted on the bus:** every J19 neighbour of pin 3 is GND, so a bus short goes
  to ground. U11 limits its own output current to about +30/−50 mA (typical) [DS p.9], and
  its absolute maximum ratings allow a continuous output short to ground [DS p.6]. Even
  without that limit, 4.7 V across R96 would be 47 mA and 0.22 W, so **R96 is a 1206
  part rated ≥ 0.25 W** (review B-07). A short inside one module's network is limited by
  R97. Bench P-07 checks the bus case.
- **Buffer failure** puts the same large signal on every channel of every module at
  once. Firmware flags a reference fault when all channels of all modules saturate
  together (§11).
- **Stability:** U11 drives R96 100 Ω, about 30 pF of bus copper and N × 10 kΩ branches.
  The design run checks R96 against the OPA376 capacitive-load figure [verify], and the
  bench looks for oscillation on `REF_BUF` (P-07).

### 6.6 No-respin fallbacks

1. Fit OPA388 on the same footprint.
2. **Bypass the buffer:**
   - remove U11;
   - fit R98 0 Ω (DNP by default) from `REF_FILTERED` to `REF_BUF`;
   - remove C90 on every module;
   - refit the base C9 + C15 for the stack height: 358, 225 or 92 pF for N = 1, 2 or 3
     [calc §10].

   This is A0.6's shared passive node, with its limits.

---

## 7. Bias

- Only the base ADC's bias amplifier runs: BIASOUT → R20 1 MΩ ∥ C10 1.5 nF → BIASINV;
  BIASOUT → R21 → R22 (499 kΩ each) → J10 [A0.6 §C3]. BIASREF is internal and BIASIN is
  at GND.
- Expansions: bias amplifier off (PD_BIAS = 0, CONFIG3 0xE8 permanently). BIASOUT and
  BIASINV float, BIASIN goes to GND [DS §10.1.1: "Power down the Bias amplifier if unused
  and float BIASOUT and BIASINV"].
- **Sensing:** base BIAS_SENSP = BIAS_SENSN = 0x3F, so n = 12 inputs. DC loop gain is about
  4.55 × 12 = 55, the same as A0.6's first configuration. It does not change with stack
  height [calc §7]. The bias electrode drives the body's common mode, which every module
  sees.
- **Option (TI Figure 39):**
  - R58 (0 Ω, DNP) on every board joins BIASINV to J19 pin 11 (`BIASINV_OPT`).
  - Fitting it on all boards lets the expansions' sensed inputs join the base summing
    node. With all P and N sensed, the gain rises to 109 for 2 modules and 164 for 3.
  - With R58 fitted on every board, the expansions keep their bias amplifiers powered
    down (CONFIG3 0xE8, PD_BIAS = 0) and set BIAS_SENSP = BIAS_SENSN = 0x3F, so their
    sense resistors join the base summing node. TI Figure 39 shows the same arrangement
    for devices 2 to N, and the text says to power down all but one bias amplifier
    [DS SBAS499C p.34] (review B-06).
- **DC loop gain is not a stability result** (review B-06). The 1 MΩ ∥ 1.5 nF feedback,
  the electrode and body impedances and the stack wiring set the phase margin. Bias stays
  off, for the default and for the option, until dummy-body tests show a stable loop at
  each stack height (the A0.6 §10 bias-stability bench work).
- Bias and lead-off stay off by default in firmware.

---

## 8. Power

### 8.1 Paths

- J12 (6 × AA) → F1 → D10 SS14 → SW1 → `VBAT` on the base → J18 pins 1–2 → every module.
- **Every module:** U2 TPS7A2450 (EN tied to VBAT) → its own `AVDD_5V`, two 499 Ω bleeds
  (R50, R52, each with its own vias), U9 supervisor, its ADC.
- **DVDD:** U3 TPS7A2433 on the base → J18 pins 5–6 → every module. Each module keeps
  TI's DVDD decoupling (1 µF + 0.1 µF) plus 4.7 µF at J18. Total DVDD capacitance stays
  well inside TPS7A24's 1–100 µF range: about 22 µF for three modules [calc, assume per-board
  values].
- Why AVDD is local and DVDD shared:
  - analog current never crosses a connector;
  - each module's injection bound stands alone;
  - a failed regulator shows in only that module's power-good bit;
  - one DVDD means all digital inputs on the bus share one supply, so nothing can drive
    an unpowered module's input above its own DVDD.
- ADS1299 absolute maximum ratings have no AVDD-to-DVDD limit (AVDD–AVSS −0.3…5.5 V,
  DVDD–DGND −0.3…3.9 V, AVSS–DGND −3…0.2 V [DS §7.1]), so a module with dead AVDD and live
  DVDD is not a damage case by the ratings. It is outside the recommended AVDD − DVDD range
  of −2.1 to 3.6 V [DS p.8] (review B-05). It is a fault to detect: that module's G50
  (powered from DVDD) holds `STACK_PG` low, so the clock stops and firmware reports the
  module. A J18 contact that opens VBAT but not DVDD causes it; P-09 checks it.

### 8.2 Current budget [calc §3]

| Modules | Typical | Worst |
| ---: | ---: | ---: |
| 1 | 39.3 mA | 45.8 mA |
| 2 | 66.6 mA | 73.7 mA |
| 3 | 93.9 mA | 101.5 mA |

Per module: ADS1299-6 AVDD 5.57–6.1 mA [DS p.11], two bleeds 20.4 mA, plus 0.66 mA
DVDD and up to 0.6 mA in slot straps. On the base: up to 16 mA DVDD (oscillator, R51,
buffers, pulls; A0.6 §D2), < 1 mA for the bias amplifier and 0.95 mA for the U11 REF buffer. The P4 host has its own
supply branch (pending carrier).

### 8.3 Fuse and regulators

- **F1 → `MF-MSMF020/33X-2`** (§16 C-01; review B-09).
  - Hold current: 0.20 / 0.17 / 0.15 A at 23 / 40 / 50 °C; Vmax 33 V; R1max 5.0 Ω
    [DS Bourns MF-MSMF p.1, p.9]. 1812 body, the A0.6 footprint. Solder it with hot air or
    a hotplate, not an iron [DS p.13].
  - Three modules use 60 % of the 40 °C hold.
  - The A0.6 `MF-MSMF014` would be at 85 %, and over its 0.10 A hold at 50 °C.
- Regulator heat at 10.2 V: each AVDD regulator 0.15 W; DVDD 0.14 W [calc].
- Low battery: PTC R1max × 0.1 A = 0.5 V, plus about 0.45 V for SS14, plus 0.16 V dropout
  [DS TPS7A24 at 100 mA]. AVDD would stay regulated down to a pack of about 6.2 V with
  three modules [calc §9, assume diode drop]. In practice U12 stops the stack earlier, when
  `VBAT` reaches 5.55–5.79 V, which is a pack of about 6.5–6.7 V at full load (§8.6).
  A0.6 needed about 6.1 V and had no monitor.

### 8.4 Power-off injection bound [calc §2]

- A0.6 rule: with VIN held at 0 V, AVDD must stay below 0.3 V for every driven-contact
  case, including one open bleed.
- **Scope** (review B-05): steady, positive DC drive, supplies off, ideal clamps. Transients,
  negative drive, common-ground faults and regulator faults (§8.6) are outside it. They
  belong to the whole-system fault review, which is pending.
- Expansions have 6 paths (their channels). The base has 7 (6 channels + REF) plus BIAS.
- Results with two bleeds:

| Case | Expansion | Base |
| --- | ---: | ---: |
| All bleeds intact | 0.079 V | 0.094 V |
| One bleed open | 0.156 V | 0.187 V |
| One series resistor shorted and one bleed open | 0.182 V | 0.213 V |

  A0.6 needed three bleeds because 13 paths shared one AVDD; here two per module pass.
- A driven REF contact reaches only the base. Expansions receive the buffered `REF_BUF`
  through R97 10 kΩ; with the base on and an expansion's AVDD dead, that is 0.25 mA and
  0.064 V on its AVDD (§6.5).
- Executable check for the design run: `check_contact_faults_a07.py`, built from the A0.6
  tool, reads the netlist and evaluates each module separately.

### 8.5 Shutdown order (A0.6 E2-03, still open)

- TI limits VREFP to AVDD + 0.3 V [DS §7.1]. A0.6 keeps 44 µF on VREFP while the bleeds
  pull AVDD down quickly.
- Each module gets a **DNP footprint for a BAT54 from VREFP (anode) to AVDD (cathode)**.
- Fit it only if the bench §11.2-style capture shows the crossing. It stays unfitted
  until then, because its leakage sits on the reference node.

### 8.6 Power-good and the 4.75 V question (A0.6 E2-02)

**Per module:** U9 `TPS3808G50DBVR` is connected as follows:
- VDD = DVDD, with 0.1 µF;
- SENSE = local AVDD (the fixed versions allow SENSE up to 6.5 V with VDD at 3.3 V
  [DS §6.3]);
- MR tied to VDD;
- CT open;
- RESET → `PG_LOCAL`, with R87 10 kΩ to DVDD, → R85 1 kΩ → GPIO2, and → D18 → `STACK_PG`.

GPIO2 reads 1 when AVDD ≥ 4.84 V (worst-case release). Because the same signal stops
the clock (§5), no frame is ever produced while a module's AVDD is below its trip point.

**Why a fixed AVDD threshold cannot guarantee 4.75 V on its own:**
- The regulator's worst-case output is 4.90 V (TPS7A24: 1.25 % + 0.25 % line + 0.5 %
  load).
- A supervisor that always trips above 4.75 V and always releases below 4.90 V needs
  threshold tolerance plus hysteresis within about 3 %. The TPS3808 gives ±1.5 % to ±2 %
  plus up to 2.5–3 % hysteresis [DS §6.5].
- A tighter threshold would risk a supervisor that never releases, which would leave
  the board with no clock.

**So A0.7 watches the cause instead.**
- In a battery instrument, AVDD sags below specification only when the regulator input
  falls into dropout (or the regulator itself fails).
- U12 watches `VBAT`. Its trip point of 5.55–5.79 V lies 0.31–0.56 V above the 5.23 V
  that AVDD needs (5.08 V worst-case set point plus 0.16 V dropout at 100 mA [DS TPS7A24])
  [calc §9].
- The clock therefore stops while every AVDD is still in regulation. Each module's 20 µF
  of AVDD capacitance then rides through the last conversion: about 0.1 ms to fall from
  4.90 to 4.75 V at 28 mA [calc §9].
- U12 releases at ≤ 5.97 V, so a fresh pack (≥ 7.2 V, about 6.15 V on `VBAT` at 100 mA)
  runs normally. A pack near end of life stops the stack instead of recording out of
  specification.
- The divider is 130 kΩ / 10 kΩ, about 41 µA. Its 9.3 kΩ source impedance makes the 25 nA
  SENSE leakage negligible, at 0.06 % [DS §6.5].
- The base keeps 10 µF on `VBAT` [assume] so that an abrupt cut is caught by U12 before
  any regulator drops out.

**What remains: a local AVDD fault while `VBAT` is healthy** (review B-03).
- A module regulator that fails low or is overloaded is caught only by that module's G50.
  G50 trips somewhere in 4.58–4.72 V, and RESET follows within about 20 µs.
- Between 4.75 V and that trip point the stack keeps clocking while that module's ADC is
  below its recommended AVDD minimum. **A0.7 does not guarantee the 4.75 V floor for this
  case.** The interlock guarantees it for input brownout (U12), which P-05 tests.
- The MVDD checks at the start and end of a recording detect it after the fact
  [A0.6 §D5]. If the end check reads any module's AVDD below 4.75 V, firmware marks the
  recording invalid (§11 step 5).
- **A regulator failing high** (pass element shorted) can pull a module's AVDD toward
  `VBAT`, up to 10.2 V, above the ADS1299's 5.5 V absolute maximum [DS §7.1] (review
  B-05). G50 watches only undervoltage, so nothing on the board detects it before the ADC
  is damaged. The start-of-recording MVDD check would show it. Each A0.5 and A0.6 board
  has the same exposure. It is carried to the whole-system fault review, which is pending,
  and is one more reason electrodes stay off people.

---

## 9. Flicker marker (base only; A0.6 E2-07 fix)

- J17 is a 2-pin JST XH (`B2B-XH-A`): pin 1 `MARK_IN`, pin 2 GND [verify hole size on the
  JST drawing for 2 circuits].
- Pull-up on the board: DVDD → D15 BAT54 (anode at DVDD) → R74 47 kΩ → `MARK_IN`.
- `MARK_IN` → R75 47 kΩ → D16 BAV199 clamp → U8 `SN74LVC1G17` → 100 Ω → `MARK` bus →
  each module's R76 1 kΩ → GPIO1, with R37 100 kΩ pull-down.
- The sensor is a phototransistor from pin 1 (collector) to pin 2 (emitter). It sinks
  current when lit, so **the marker is active-low (lit = 0)**. The recorder records the
  polarity.
- Sensor requirement [calc §8, A0.6 E2-09 leakage included]:
  - lit: sinks ≥ 47 µA;
  - dark: leaks ≤ 15 µA.
- Fault bounds, board off [calc §8]:
  - +10.2 V on pin 1 lifts DVDD to 0.21 V, through R75 and D16;
  - −10.2 V pulls DVDD to −0.21 V, through D15 and R74;
  - both inside the ±0.3 V regulator limit.
- With the board on, the current is ≤ 0.29 mA in either direction. No part is near its
  rating; the old R73 1 kΩ path is gone.
- The same marker edge appears in every module's status word, which is a free
  synchronization check across the stack.
- **Bench only:** J17 is never connected while electrodes are on a person (A0.6 rule,
  silkscreen "J17 MARKER BENCH ONLY").

---

## 10. Designators (proposed; the design run may renumber with a record)

A0.6 designators are kept for the parts each module shares with A0.6's U1 side. Parts of
A0.6's second ADC (U6, the 1xx series) do not exist.

| Ref | Part | Fitted on |
| --- | --- | --- |
| J18, J19 | ESQ-112-13-G-D, ESQ-106-13-G-D | all |
| R80, R81, R82 | 0 Ω CS link to CS1 / CS2 / CS3 | one per board |
| R83, R84 | 1 kΩ slot strap pull-ups on GPIO3, GPIO4 | per slot table |
| R39, R40 | 10 kΩ GPIO3, GPIO4 pull-downs | all |
| R85 | 1 kΩ PG_LOCAL → GPIO2 | all |
| R86 | 100 kΩ CS pin pull-up | all |
| R87 | 10 kΩ PG_LOCAL pull-up | all |
| R88 | 100 kΩ DRDY pull-up | all |
| U9 | TPS3808G50DBVR AVDD supervisor | all |
| U11 | OPA376AIDBVR REF buffer (alternate OPA388IDBVR) | base |
| R96 | 100 Ω 1206 ≥ 0.25 W, U11 output → REF_BUF (§6.5) | base |
| R97 | 10 kΩ 0.1 % REF_BUF → REF_MOD | all |
| C90 | 470 pF C0G 1 % REF_MOD → GND (channel capacitor part) | all |
| R98 | 0 Ω REF_FILTERED → REF_BUF buffer bypass | DNP (fallback, §6.6) |
| TP | REF_BUF test point | all |
| R58 | 0 Ω BIASINV → BIASINV_OPT | DNP (option) |
| R92 | 10 kΩ `STACK_PG` pull-up | base |
| D18 | BAT54, `STACK_PG` (anode) → `PG_LOCAL` (cathode) | all |
| U12 | TPS3808G01DBVR VBAT supervisor, VDD = DVDD | base |
| R99, R100 | 130 kΩ / 10 kΩ 0.1 % VBAT divider for U12 SENSE | base |
| U10 | TPS3808G33DBVR DVDD supervisor | base |
| R41–R46, R141 | A0.6's B-side series resistors (SCLK, MOSI, CS1, RESET, START, PWDN, CS2), raised from 33 Ω to 100 Ω as source resistors (§4.4) | base |
| R142, R95 | 100 Ω source resistors for CS3 (U7 B2) and MARK (U8 output) | base |
| R38 | A0.6's GPIO2 pull-down: removed, GPIO2 is now driven by PG_LOCAL | — |
| D17 | BAT54 VREFP → AVDD | DNP (§8.5) |
| J17 | B2B-XH-A two-wire marker | base |

---

## 11. Firmware handoff (documentation only)

The A0.6 §F rules carry over: start-up order E2-01, recovery of all devices together, no
two CS low at once. Changes:

1. **Detect the board without harming an A0.6 board.**
   - Pull-downs on GPIO22 (MISO) and GPIO28 (DRDY).
   - GPIO49 stays an input with a pull-up.
   - CS1, CS2 high; START, RESET, PWDN, SCLK, MOSI low; then IF_EN high.
2. PWDN high, RESET high. Y1 has run since `STACK_PG` released. Wait tPOR and the VCAP1 rise,
   3 s until the bench measures them (A0.6 rule).
3. Pulse RESET, then send SDATAC on CS1 and read ID and the GPIO register.
   - ID 0x1E: A0.5.
   - ID 0x1D with slot code 00: A0.6. Use its own build, and never drive GPIO49.
   - Slot code 01: A0.7 base. Only now make GPIO49 an output, driven high.
4. **Enumerate CS2 and CS3.**
   - Send SDATAC, then read ID and the GPIO register on each.
   - Expected slot codes: 10 and 11.
   - Every present module must show GPIO2 (power good) = 1. If one shows 0, wait up to
     1 s for slow supplies, then pulse RESET again for all, or refuse and report that
     module.
   - The base must be present.
   - Report the slot map; gaps are allowed and reported.
5. CONFIG3 0xE8 on every module and wait 1 s for the reference (E2-01). Then run the MVDD
   check on every module (A0.6 §F step 8) and log AVDD and DVDD per module. Repeat it
   when the recording stops. If any module's AVDD reads below 4.75 V at either check,
   mark the recording invalid (§8.6).
6. Configure every module with START low: CONFIG1 0x96, CH1SET–CH6SET, never CH7SET or
   CH8SET. Bias and lead-off registers stay zero. Read every register back.
7. Bias (later, when enabled, §7): base CONFIG3 0xEC, BIAS_SENSP = BIAS_SENSN = 0x3F.
   Expansions stay at CONFIG3 0xE8 with BIAS_SENSP = BIAS_SENSN = 0x00, or 0x3F only for
   the R58 option.
8. RDATAC on every module, enable the base DRDY interrupt, raise START once.
9. **Self-test before recording:** about 1 s with every channel on input short (CHnSET
   MUX = 001).
   - Every channel's noise must be within the bench limit.
   - This catches two modules on one CS (§4.2).
10. **Per base DRDY:** read 21 bytes from CS1, then CS2, then CS3. Read the base first.
    If an expansion's conversion finishes up to one clock period (0.49 µs) after the
    base's, it is still ready long before its turn (P-06 measures the skew).
    - Check each status word: 1100 prefix, slot code matches the CS, GPIO2 = 1.
    - Marker bits must agree across modules, allowing a one-sample split at an edge.
    - Finish all reads 10 µs before the next data update.
    - If every channel of every module saturates in the same frame, flag a reference
      fault (REF electrode off, or the U11 buffer, §6.5) instead of per-channel faults.
    - A DRDY timeout (clock stopped by a power fault, §5) ends the epoch.
11. **Protocol v3:** frame = DRDY index (4) + timestamp (8) + flags (1) + 21 × N raw bytes.
    - 76 bytes for N = 3, 13 frames per 1,024-byte DATA payload.
    - HELLO reports variant A07, N and the slot map.
    - Per-frame flags: PG lost (module mask), slot mismatch, marker disagreement.

---

## 12. What carries over from A0.6 unchanged

Per-module: the input chain (the base's REF chain is a copy of it), clamps, jacks and pitch, decoupling values (D4), VREFP and
VCAP nets, CLKSEL pull-down, the R72 fallback, bleed via rules. Base: the TXU0304
buffers and their channel order, the J11 pin-2 key and shrouded-header courtyard, the
IF_EN pull-down, the bias network, Y1, the battery entry except F1. All A0.6 layout
lessons (K-01 to K-11, L, R, R2, R3) become checks in the design run
([prompt](A0_7_STACK_PROMPT.md) §6).

---

## 13. Open items (each must be closed or carried with a reason)

M1 closed V-01 to V-06 from primary sources and kept V-07 and V-08 open. The answers, their
evidence tags and source pages are in §15.

| ID | Item | Close by |
| --- | --- | --- |
| V-01 | ESQ-112-13-G-D and ESQ-106-13-G-D orderable; tail datum on the print; price | Samtec/DigiKey lookup before schematic |
| V-02 | P4 GPIO49 output-capable and its reset state | ESP32-P4 datasheet and Waveshare schematic |
| V-03 | TXU0304 unused-input handling for U7 A3 and B4 | TI TXU0304 datasheet |
| V-04 | C0G 1 % 430 pF 0805 (C9) stock; OPA376AIDBVR stock, its V− pin number and the capacitive-load figure that sets R96 | DigiKey/Mouser, TI SBOS406G |
| V-05 | JST XH 2-circuit hole diameter | JST eXH drawing |
| V-06 | MF-MSMF020-2 suffix, footprint, availability | Bourns/DigiKey |
| V-07 | Widest plug grip ≤ 9.6 mm (A0.6 "Before I order" 1). **Required before M3 can pass**; until measured, fabrication is NO-GO | Calipers on a real lead |
| V-08 | ESQ hand-solder process (§3.1) | Samtec answer or a qualified coupon |
| P-01 | -6 frame length 21 bytes | Bench (A0.6 §A3 test) |
| P-02 | CM rejection with 1, 2, 3 modules (expected not to change with N), and with the buffer bypassed | Bench passive loop fixture |
| P-03 | **Gate** (review B-04): VREFP vs AVDD at an abrupt cut and a fast restart; fit and size D17 if the difference crosses 0.3 V | Bench capture |
| P-04 | Bus edges at the farthest ADC; source resistor values | Bench |
| P-05 | **Gate:** on a 0.1 V/s ramp and on an abrupt cut, CLK never toggles unless every module's AVDD > 4.75 V; record the VBAT, AVDD, `STACK_PG` and CLK traces. Covers input brownout; a local regulator fault is outside the guarantee (§8.6) | Bench |
| P-06 | DRDY skew between modules (test points) | Bench |
| P-07 | REF buffer: added noise against an unbuffered reading, oscillation on `REF_BUF`, a common-mode sweep of 0.3–4.7 V with bias off and on (offset, recovery, system CMRR), bus short to GND at the highest common mode | Bench |
| P-08 | Power-up MISO contention: voltage across each R54 with IF_EN low and three modules | Bench |
| P-09 | One module with its J18 VBAT contacts open and DVDD connected (review B-05): `STACK_PG` stays low, CLK stays stopped, and that module's DVDD current is recorded | Bench |

## 14. Precedents and sources read for this record

- TI SBAS499C ADS1299 datasheet (SHA-256 `9ef66738…`, A0.6 run plan): §7.1, §9.3.2.4.5,
  Figure 39, §10.1.1, §10.1.4, §11.1.
- TI SBVS050N TPS3808 (rev. Aug 2026): Table 4-1, §5, §6.1, §6.5, §6.6.
- TI SBOS406G OPA376 (Dec 2015): §5 pin functions, §6.7 electrical characteristics,
  capacitive-load section. TI SBOS777D OPA388 (Jul 2020): §6.7, auto-calibration note.
- TI TPS7A24 datasheet (A0.6 copy): output accuracy ±1.25 %, line ±0.25 %, load ±0.5 %,
  dropout 160 mV at 100 mA.
- Samtec catalog F-226 (16JUN26) and print ESQ-1XX rev CN; ESQ-SDT hole pattern.
- Amphenol P1 drawing 36619-50 rev H (rendered and read).
- Bourns MF-MSMF datasheet (hold-current table).
- OpenBCI Cyton/Daisy documentation (stacking precedent; reference sharing not stated).
- [A0.6 architecture](A0_6_ARCHITECTURE.md), [board review](A0_6_BOARD_REVIEW.md),
  [handoff](A0_6_HANDOFF.md).

---

## 15. Open facts closed in M1 (2026-12-07)

Sources were downloaded into the session scratchpad, each into its own new directory, and read
with isolated scripts. Their SHA-256 values are in the [run plan](A0_7_RUN_PLAN.md). "Stock" means
a public web snapshot on 2026-12-07, not a quote; recheck at checkout.

| ID | Answer | Evidence | State |
| --- | --- | --- | --- |
| V-01 | **Orderable:** Samtec direct lists `ESQ-112-13-G-D` (42 pieces "ships tomorrow", US$6.037 at 1) and `ESQ-106-13-G-D` (69 pieces, US$3.931 at 1); distributor stock 0. **Lead style -13:** tail 7.37 mm (.29"; the catalog prints 7.36), body 11.05 mm (.435"), overall 18.41 mm (.725"). The print gives tail + body = overall, so the tail is measured from the body's seating plane, as §3.1 assumed. **Holes:** Ø1.02 mm (.040") on a 2.54 mm grid, rows 2.54 mm apart. **Conflicts:** the Samtec product web page title says ".535in Ht", which both drawings contradict; the print governs, and incoming inspection measures the body height before soldering. The catalog lists the insulator as glass-filled polyester, the print as LCP UL 94 V-0 (carried to V-08). Some lead styles are "non-standard, non-returnable" | [DS] print ESQ-1XX-XX-X-X-XXX-XX-X-XX rev CN sheet 2 Table 1 (columns B tail, C body, D overall); catalog F-226 rev 16JUN26 lead-style table (-12/-13 share the 11.05 mm cell); ESQ-SDT footprint; samtec.com product pages for both parts | closed |
| V-02 | GPIO49 (pin 92) has IO MUX function 0 `GPIO49`, type I/O/T, so it can drive an output. At and after reset it has no input enable and no pull ("–"), so it is high-impedance until firmware configures it. Power domain VDD_IO_6; on the Waveshare V1.0 schematic `VDDPST_6` (pin 96) is on `ESP_3V3`, so GPIO49 is a 3.3 V pin. It reaches header U10 pin 10. It also carries ADC2_CHANNEL0 | [DS] ESP32-P4 datasheet pre-release v0.7: Table 2-1 p.16 (reset settings, domain), IO MUX table p.22, analog functions p.25; Waveshare ESP32-P4-WIFI6-DB schematic V1.0 (U6 pins 92/96, U10) | closed (the P4 datasheet is a pre-release) |
| V-03 | All TXU0304 control inputs and data I/Os have weak internal pull-downs, so an unused input cannot float. Tying U7 A3 and B4 to GND, as §4.6 planned, is allowed and deterministic | [DS] TXU0304 SCES935A p.1 features, p.6 note 3 | closed |
| V-04 | **C9:** KEMET `C0805C431F5GACTU`, 430 pF ±1 % C0G 50 V 0805, the same series as the 470 pF channel part. Stock not read [verify at checkout]. **U11:** `OPA376AIDBVR` DBV pins 1 OUT, 2 V−, 3 +IN, 4 −IN, 5 V+. In unity gain it "can directly drive up to 250 pF of pure capacitive load"; a 10–20 Ω series resistor improves this. U11's own load is R96 then about 30–50 pF of bus copper; each module's C90 sits behind its 10 kΩ R97. So the direct capacitive load is well under 250 pF even before R96. R96 stays 100 Ω: it adds 1.3 nV/√Hz and limits current into a bus short. Stock: DigiKey snapshots disagree (US page 0 with a 12-week lead time, UK page 8,185) [verify at checkout]; `OPA388IDBVR` is the pre-approved alternate on the same footprint (prompt §10) | [DS] KEMET spec sheet (generated 2026-12-07); TI SBOS406G p.3 Pin Functions, p.8 input capacitance, p.9 short-circuit current, p.15 §7.3.3 and Figures 16 and 22 | closed for pins and stability; stock [verify] |
| V-05 | JST XH top entry: PCB hole **Ø1.0 mm +0.1/0 for 2 circuits** (Ø0.9 mm for 3 or more). J17's footprint drill must be 1.0 mm; the M2 pad-map check confirms it | [DS] JST eXH catalog p.2, PC board layout | closed |
| V-06 | `MF-MSMF020` (30 V, Ihold 0.20 A, R1max 6.0 Ω) carries Bourns' warning mark: "currently available but not recommended for new designs". `MF-MSMF020/33X` has no mark: 33 V, Imax 40 A, Ihold 0.20 A, Itrip 0.40 A, R1max 5.0 Ω, the same hold-current derating (0.17 A at 40 °C, 0.15 A at 50 °C) and the same 1812 body. Suffix -2 is tape and reel. **Chosen: `MF-MSMF020/33X-2`** (§16 C-01). The datasheet also says "Hand soldering is not recommended for these devices": the assembly notes solder F1 with hot air or a hotplate, which applies equally to the A0.5/A0.6 MF-MSMF parts. Stock [verify at checkout] | [DS] Bourns MF-MSMF datasheet p.1 (ratings, warning legend), p.9 derating table, p.11 How to Order, p.13 soldering notes | closed; stock [verify] |
| BAT54 | VF ≤ 320 mV at IF = 1 mA, 25 °C, pulsed. `STACK_PG` low ≤ 0.40 + 0.32 = 0.72 V against Y1's OE VIL of 0.99 V, leaving 0.27 V for the VF rise below 25 °C. SOT23 pins: 1 anode, 2 not connected, 3 cathode | [DS] Nexperia BAT54 series rev 5 (5 Oct 2012), Table 7 and Table 2. This copy is a distributor mirror, because Nexperia's site refused scripted download. Nexperia's product page lists a 2022-07-01 sheet, not read | closed |
| V-07 | Plug grip and length | Kamen's calipers on a real lead | **open**; M3 passes only "with V-07 open" and fabrication stays NO-GO until measured |
| V-08 | Not asked of Samtec, because the run does not contact suppliers. The catalog says "Lead-Free Solderable: No, Lead Wave only", and the two Samtec documents disagree on the insulator material. So the process is qualified on a spare bare board before the first real assembly (§3.1 coupon test) | [DS] F-226; print rev CN sheet 1 | **open**; blocks the first assembly, not fabrication |

## 16. Changes during the design run

Each change records its reason and primary-source evidence before the design data changes.

| ID | Decision affected | Change | Reason and evidence | Effect |
| --- | --- | --- | --- | --- |
| C-01 | §1 decision 12, §8.3 | F1 `MF-MSMF020-2` → **`MF-MSMF020/33X-2`** | Bourns marks MF-MSMF020 "currently available but not recommended for new designs"; MF-MSMF020/33X has the same hold current and derating with no such mark [DS Bourns MF-MSMF p.1, p.9] | R1max falls from 6.0 to 5.0 Ω. On a 7.2 V pack at 0.1 A, `VBAT` rises from about 6.15 to 6.25 V (calculator §9). Vmax 33 V against a 10.2 V pack. Footprint unchanged |
| C-02 | §3.1, §3.3 (no design change) | Samtec's product web page gives the -13 body as ".535in" (13.59 mm) | Print rev CN Table 1 and catalog F-226 agree on 11.05 mm; the drawings govern. The board gap, stack heights and the height rule stay as §3.3 states | Incoming inspection measures one socket's body height and tail before soldering. If it is 13.59 mm, stop and redo M3 |

## 17. M1 architecture reviews and dispositions

Four independent reviews read this record at commit `7317af0`. Their reports are kept
verbatim in [docs/reviews/a0.7-architecture-7317af0/](reviews/a0.7-architecture-7317af0/README.md)
with their provenance. Each finding is **fixed** (in the M1 dispositions commit), **accepted**
(with the reason and where it is carried) or **rejected** (with evidence). LD-xx are the
lead session's own findings, held back from the review briefs to test whether a reviewer
would find them.

### 17.1 Review (b), analog and electrical (GitHub Copilot)

| ID | Sev. | Disposition | What changed or why |
| --- | --- | --- | --- |
| B-01 | major | **fixed** | §6.2 says the match is nominal. R96's N-dependent term is calculated: 0.06–0.18 µs, ≤ −85 dB, ≤ 0.12 µs change from N = 1 to 3 [calc §1a]. The 5 pF pin spread is labelled an assumption. P-02 measures it at N = 1, 2 and 3 |
| B-02 | major | **fixed** (wording), measurement carried | §6.4 no longer lets the bias-on 2.5 V case stand for bias-off recordings. P-07 now sweeps the common mode over 0.3–4.7 V with bias off and on. OPA388 (zero-crossover) stays the fallback |
| B-03 | major | **accepted**, guarantee narrowed | No supervisor threshold can trip above 4.75 V and still release under the regulator's 4.90 V minimum (§8.6). §8.6, §5 and P-05 now state that the 4.75 V floor is guaranteed for input brownout only. A local AVDD fault is detected by the start and end MVDD checks, and §11 step 5 invalidates the recording |
| B-04 | major | **accepted**, carried | P-03 is now a gate: capture VREFP and AVDD on an abrupt cut and a restart, then fit and size D17 if needed. The D17 footprint stays on every module |
| B-05 | major | **fixed** (scope), faults carried | §8.4 states the model's scope. §8.6 names regulator fail-high: undetected before damage, the same per-board exposure as A0.5 and A0.6, carried to the pending whole-system fault review. §8.1 cites the −2.1 V recommended AVDD − DVDD limit, and P-09 tests a module with VBAT open and DVDD live |
| B-06 | major | **fixed** | §7 says DC gain is not stability, and bias stays off until dummy-body tests pass at each stack height. The R58 option now lists the expansion settings (CONFIG3 0xE8, BIAS_SENSP = BIAS_SENSN = 0x3F) per TI Figure 39 [DS p.34]; §11 step 7 matches |
| B-07 | minor | **rejected** (bus case), R96 rating fixed | Every J19 neighbour of `REF_BUF` is GND. OPA376 limits its own output current (about +30/−50 mA typical) [DS p.9] and allows a continuous output short to ground [DS p.6], so 47 mA is never delivered. R96 is now a 1206 part rated ≥ 0.25 W, so it survives even an unlimited 47 mA (0.22 W). P-07 keeps the short test |
| B-08 | minor | **fixed** | The DC offset is now "about 20 µV, an estimate", adding the OPA376 bias current and naming the uncounted BAV199 leakage [calc §1c]. The noise figures are labelled estimates |
| B-09 | minor | **fixed** | §8.3 names `MF-MSMF020/33X-2` with its 33 V, 5.0 Ω ratings and soldering note. The low-battery pack figures are recomputed with R1max 5.0 Ω [calc §9] |

### 17.2 Lead-session findings

| ID | Sev. | Disposition | What changed or why |
| --- | --- | --- | --- |
| LD-02 | minor | **fixed** | Bourns says MF-MSMF parts should not be hand-soldered [DS p.13]. §8.3 and V-06 say to solder F1 with hot air or a hotplate; the M7 assembly notes carry it |
| LD-03 | minor | **accepted**, carried to V-08 | The catalog says glass-filled polyester and the print says LCP. The insulator decides how the socket survives hand soldering, so the V-08 coupon test qualifies the process on a spare bare board before the first real assembly |

## Appendix A. ADS1299-6 pin table (M1, the reference for the M2 netlist check)

The names were checked one by one against the TI SBAS499C "Pin Functions" table (pp.6–7) and
equal A0.6's `ads_pin_names` 64/64. `hardware-a0.7/tools/ads_pin_table_a07.py` holds the same
table; the M2 netlist check imports it, and running the script repeats the comparison. Every
module has the same copper and the same pin-to-net map. The base differs only in which parts
are fitted (bias network, host buffers, REF chain). CH7/CH8 pins follow A0.6 §A2: tied to AVDD.
Channel numbers in the table are module-local; firmware numbers them by slot (§2.2).

| Pin | Name (SBAS499C) | Page | A0.7 net, every module | Base / expansion difference and notes |
| ---: | --- | ---: | --- | --- |
| 1 | IN8N | 6 | `AVDD_5V` | unused -6 input, tied to AVDD (p.6 note 2; A0.6 §A2) |
| 2 | IN8P | 6 | `AVDD_5V` | as pin 1 |
| 3 | IN7N | 6 | `AVDD_5V` | as pin 1 |
| 4 | IN7P | 6 | `AVDD_5V` | as pin 1 |
| 5 | IN6N | 6 | `REF_MOD` | CH6 negative: module reference node (R97, C90) |
| 6 | IN6P | 6 | `EEG6` | CH6 (slot CH6/12/18) |
| 7 | IN5N | 6 | `REF_MOD` | CH5 negative |
| 8 | IN5P | 6 | `EEG5` | CH5 |
| 9 | IN4N | 6 | `REF_MOD` | CH4 negative |
| 10 | IN4P | 6 | `EEG4` | CH4 |
| 11 | IN3N | 6 | `REF_MOD` | CH3 negative |
| 12 | IN3P | 6 | `EEG3` | CH3 |
| 13 | IN2N | 6 | `REF_MOD` | CH2 negative |
| 14 | IN2P | 6 | `EEG2` | CH2 |
| 15 | IN1N | 6 | `REF_MOD` | CH1 negative |
| 16 | IN1P | 6 | `EEG1` | CH1 (slot CH1/7/13) |
| 17 | SRB1 | 6 | no connection | SRB1 unused (MISC1 = 0x00) |
| 18 | SRB2 | 6 | no connection | SRB2 unused (CHnSET SRB2 = 0) |
| 19 | AVDD | 6 | `AVDD_5V` | same on every module |
| 20 | AVSS | 6 | `GND` | same on every module |
| 21 | AVDD | 6 | `AVDD_5V` | same on every module |
| 22 | AVDD | 6 | `AVDD_5V` | same on every module |
| 23 | AVSS | 6 | `GND` | same on every module |
| 24 | VREFP | 7 | `VREFP` | local VREFP decoupling; D17 (DNP) to AVDD |
| 25 | VREFN | 7 | `GND` | VREFN |
| 26 | VCAP4 | 7 | `VCAP4` | same on every module |
| 27 | NC | 6 | no connection | same on every module |
| 28 | VCAP1 | 7 | `VCAP1` | same on every module |
| 29 | NC | 6 | no connection | same on every module |
| 30 | VCAP2 | 7 | `VCAP2` | same on every module |
| 31 | RESV1 | 6 | `GND` | RESV1 to DGND (p.6) |
| 32 | AVSS | 6 | `GND` | same on every module |
| 33 | DGND | 6 | `GND` | same on every module |
| 34 | DIN | 6 | `SPI_MOSI` | shared bus (J18.17) |
| 35 | /PWDN | 7 | `ADS_PWDN_N` | shared bus (J18.11) |
| 36 | /RESET | 6 | `ADS_RESET_N` | shared bus (J18.10) |
| 37 | CLK | 6 | `ADS_CLK` | shared bus (J18.23) |
| 38 | START | 7 | `ADS_START` | shared bus (J18.9) |
| 39 | /CS | 6 | `ADS_CS_LOCAL_N` | R86 100 k to DVDD; one of R80/R81/R82 to CS1/CS2/CS3 per slot |
| 40 | SCLK | 6 | `SPI_SCLK` | shared bus (J18.20) |
| 41 | DAISY_IN | 6 | `GND` | DAISY_IN to DGND (§10.1.4.2) |
| 42 | GPIO1 | 6 | `GPIO1_MARK` | R76 1 k from MARK, R37 100 k to GND |
| 43 | DOUT | 6 | `ADS_DOUT` | R54 1 k to SPI_MISO (J18.16) |
| 44 | GPIO2 | 6 | `GPIO2_PG` | R85 1 k from PG_LOCAL |
| 45 | GPIO3 | 6 | `GPIO3_SLOT` | R39 10 k to GND; R83 1 k to DVDD fitted for a 1 |
| 46 | GPIO4 | 6 | `GPIO4_SLOT` | R40 10 k to GND; R84 1 k to DVDD fitted for a 1 |
| 47 | /DRDY | 6 | `ADS_DRDY_N` | R88 100 k to DVDD, test point; base only: to the host buffer |
| 48 | DVDD | 6 | `DVDD_3V3` | same on every module |
| 49 | DGND | 6 | `GND` | same on every module |
| 50 | DVDD | 6 | `DVDD_3V3` | same on every module |
| 51 | DGND | 6 | `GND` | same on every module |
| 52 | CLKSEL | 6 | `CLKSEL` | 10 k to GND; R72 (DNP) to DVDD |
| 53 | AVSS1 | 6 | `GND` | AVSS1 |
| 54 | AVDD1 | 6 | `AVDD_5V` | AVDD1 |
| 55 | VCAP3 | 7 | `VCAP3` | same on every module |
| 56 | AVDD | 6 | `AVDD_5V` | same on every module |
| 57 | AVSS | 6 | `GND` | same on every module |
| 58 | AVSS | 6 | `GND` | charge-pump AVSS |
| 59 | AVDD | 6 | `AVDD_5V` | charge-pump AVDD |
| 60 | BIASREF | 6 | no connection | BIASREF internal (CONFIG3) |
| 61 | BIASINV | 6 | `BIASINV` | base: R20 ∥ C10 to BIASOUT; R58 (DNP) to BIASINV_OPT (J19.11) |
| 62 | BIASIN | 6 | `GND` | BIASIN to GND |
| 63 | BIASOUT | 6 | `BIASOUT` | base: R20 ∥ C10, R21 → R22 → J10; expansion: floats (parts not fitted) |
| 64 | RESERVED | 6 | no connection | reserved, open |
