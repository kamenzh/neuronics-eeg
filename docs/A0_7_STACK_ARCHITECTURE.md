# A0.7 architecture proposal: stackable ADS1299-6 modules (6, 12 or 18 channels)

> **Pre-fabrication revision, 2026-12-12.** The saved board and
> [pre-fab handoff](A0_7_PREFAB_HANDOFF.md) govern the 11 mm jack placement,
> local AVDD/DVDD, active-high slot-ready interlock, S3-Zero wiring, 2520 Y1 and
> shutdown checks. The layout clears the stack sockets and passes DRC. The older
> calculations, layout notes and review dispositions below document the 9248e4f
> baseline. Use the revised P-03, P-04, P-05 and P-09 checks and the interface JSON
> for this build. V-07 physical fit and production-file approval still control
> fabrication.


**Design run (2026-12-07):** the A0.7 design run ([run plan](A0_7_RUN_PLAN.md)) uses this
record as its architecture. M1 added §15 (closed open facts), §16 (changes during the design
run) and Appendix A (the 64-pin ADS1299-6 table that the M2 netlist check uses). Review
dispositions follow in §17 once the M1 reviews return.

**Original proposal status (2026-12-07).** The design started as documentation on branch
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
| 3 | Samtec **ESQ** stack-through sockets, lead style **-13**, board gap **12.0 mm** set by M3 × 12 mm standoffs (§16 C-04): J18 2×12 digital and power, J19 2×6 analog | §3 |
| 4 | Cascaded SPI. Each module selects its chip select (CS1/CS2/CS3) with one 0 Ω link, and its slot code with 1 kΩ straps on GPIO3/GPIO4 | §4 |
| 5 | One 2.048 MHz oscillator on the base clocks every ADC. Its output enable is a **stack-wide power-good interlock** (DVDD, VBAT and every module's AVDD) with a 12–28 ms delay, not PWDN | §5 |
| 6 | **Buffered reference.** On the base, the REF chain is identical to a channel chain and feeds an OPA376 buffer. Each module takes `REF_BUF` through 10 kΩ + 470 pF to its INxN pins. Matching is independent of stack height; the buffer can be bypassed without a respin | §6 |
| 7 | Only the **base bias amplifier** runs, sensing the base's 6 P + 6 N inputs (loop gain ≈ 55). Expansions power theirs down. An optional BIASINV bus pin allows TI's Figure 39 join later | §7 |
| 8 | VBAT shared through the stack; **each module has its own AVDD regulator** and two 499 Ω bleeds; **DVDD comes from the base** | §8 |
| 9 | Each module's **AVDD window monitor** (TPS3702CX50, §16 C-03) trips above 4.75 V and on overvoltage; it reaches its GPIO2 and the interlock. A **VBAT monitor** stops the clock earlier, while every regulator is still in regulation | §8.6 |
| 10 | Marker J17 becomes a **two-wire** input with the pull-up on the board (base only); the marker reaches every module's GPIO1 | §9 |
| 11 | J11 keeps A0.6 pins 1–13; **pin 14 changes from DRDY2 to CS3** | §4.6 |
| 12 | F1 becomes a 0.20 A hold PTC (105.2 mA worst case for three modules): **MF-MSMF020/33X-2**, changed in M1 from MF-MSMF020-2, which Bourns marks "not recommended for new designs" (§16 C-01) | §8.3 |
| 13 | D17 (BAT54, VREFP → AVDD) is **fitted on every module** (§16 C-07), so VREFP cannot drive the ADC pin at power-off | §8.5 |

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
| — | Unconfigured (no link fitted) | none: the local 47 kΩ pull-up R86 keeps CS high | 0 0 | firmware refuses |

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
| **-13 (chosen)** | 7.36 mm | 11.05 mm | M3 × 12 mm standoffs set the gap at **12.0 mm**. The upper board's fillets clear the socket body below by 0.95 mm; insertion **4.81 mm** (allowed 3.68–6.35) [calc §6; §16 C-04] |
| -34 (fallback 1) | 7.11 mm | 16.13 mm | Rests on the body: gap 16.13 mm, insertion 5.51 mm. More clearance, taller stack |
| -14 (fallback 2, PC/104 style) | 12.19 mm | 11.05 mm | Needs standoffs: gap 15.29–17.96 mm (PC/104 uses 15.24 mm) [calc] |

Other ESQ facts [DS F-226]: 2.54 mm pitch, 0.64 mm square tail, 5.7 A per pin, 515 VAC
rating, recommended PCB hole Ø1.02 mm (0.040") [DS ESQ-SDT]. "Lead-Free Solderable: No,
Lead Wave only". Read this as: the plastic is not rated for lead-free reflow
temperatures, and Samtec qualifies tin-lead wave soldering. Hand soldering is not
listed. **V-08:** confirm a hand-solder process with Samtec. Otherwise qualify it on a
spare bare board before the real build: 63/37 tin-lead solder, a temperature-controlled
iron, no visible softening, deformation or tilt, every tail on the 2.54 mm grid, full
pin retention and continuity on every pin after five mate/unmate cycles. Record the
alloy, iron temperature and dwell per pin (review C-04). Until then the process is
[assume] and the first real assembly is blocked.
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
| 3 | 5 SLOT2_OK | 6 SLOT3_OK |
| 4 | 7 GND | 8 BASE_PRESENT |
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
- Slow control lines, including the slot-ready returns and base pilot, sit together.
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

**Keying** (review C-07; checked in M3 by `check_mech_a07.py`):
- J18 and J19 are placed so that a board rotated 180° cannot mate. The check rotates every
  tail position 180° about the board centre, with and without a one-pitch offset (±2.54 mm
  in X, in Y and in both). In all nine rotated poses the nearest tail is 44.8 mm from a
  socket contact (limit 1.27 mm).
- A one-pitch offset without rotation cannot be keyed by the connectors. On a two-row
  2.54 mm grid, 16 to 32 tails always land in contacts, whatever the placement. So the
  guard is mechanical (§16 C-09): male-female standoffs whose studs pass up through the
  board above.
  - In every misaligned pose, rotated or not, at least one stud misses its hole by
    2.0–3.6 mm. The hole catches a stud only within 0.4 mm (0.1 mm radial clearance plus
    0.3 mm lead-in [assume]).
  - The studs reach the upper board 1.19 mm before any tail reaches a socket's entry face.
    That margin is 0.68 mm with the tolerances combined as root-sum-square. With every
    tolerance at its limit it is −0.02 mm: the tail tips just reach the entry face, short
    of any contact.
  - The stack has six independent terms: standoff, stud, the upper ESQ's overall height and
    body (which set its tail), the board thickness, and the **lower** ESQ's body (which sets
    the entry face). The two body heights belong to different parts, so they do not cancel
    (review MR-01, rejected). The check passes when the nominal lead is ≥ 0.5 mm and the
    root-sum-square lead is > 0. The linear worst case is printed but does not gate,
    because at −0.02 mm the tips touch only the plastic entry face. A misaligned stud
    still stops the board from seating, and stacking is done with power off.
- One M3 hole is moved 2.0 mm off the symmetric pattern (§16 C-06), so a rotated board
  cannot pass the studs.
- Silkscreen on every board: an arrow at the jack edge, "▲ JACKS THIS SIDE". All jacks of
  a stack must line up on one face.
- Boards must seat by hand before any screw goes in. Never use the screws to pull a stack
  together.

### 3.3 Heights and clearances [calc]

- **Spacing datum: the standoffs** (§16 C-04; reviews C-02, LD-01). M3 × 12 mm hex
  standoffs set a 12.0 mm board gap, so the jack pitch is 13.6 mm.
  - The ESQ body is 11.05 mm. That leaves 0.95 mm between the socket below and the upper
    board's bottom-side solder fillets, so fillets must stay ≤ 0.5 mm high.
  - Insertion is 4.81 mm nominal. With the board 0.16 mm thick (1.76 mm), the standoff
    0.1 mm long and the tail 0.13 mm short [assume tolerances], it is 4.42 mm. Samtec allows
    3.68–6.35 mm [calc §6]. The M3 check uses the print's own tolerances instead: ±0.25 mm
    on the body and on the overall length, so the tail varies by ±0.5 mm. That gives
    **3.80–5.82 mm** and 0.60 mm of fillet room in the worst case.
  - With -13 the upper board would otherwise rest on the socket bodies, standing on its
    own fillets. 11 mm standoffs would then clamp the boards against the joints.
- The jack body is 6.4 mm tall, and its pins stick out about 2.4 mm below the board
  (4 mm below the body) [DS P1 drawing 36619-50 rev H]. Above each jack, the same jack on
  the board above has its pins: 12.0 − 6.4 − 2.4 = **3.20 mm** clearance.
- **Height rule** (review C-03): M3 builds a table from the chosen MPNs and checks every
  top-side part in XY against everything of the board above at that position, including
  other footprints, THT pin ends and fillets, with tolerances:
  part height + protrusion of the board above + 0.5 mm ≤ 12.0 mm.
  - Base-only THT leads (J11, J12, SW1, J17) are clipped to ≤ 1.5 mm.
  - No components on the bottom side.
  - Test points are SMT pads or loops no taller than 6 mm.
- Plugs: 13.6 mm vertical pitch against an assumed widest grip of 9.6 mm leaves 4.0 mm.
  The 10 mm horizontal pitch is the tighter limit (V-07: measure a real plug and test two
  adjacent plugs).
- **Feet:** M3 × 10 mm hex standoffs under the bottom board. The ESQ tails stick out
  5.76 mm below it, which leaves 4.24 mm (review C-09).
- **M3 result** (`check_mech_a07.py`, 32/32 on the unrouted board).
  - Every MPN's maximum height and lead length are in `hardware-a0.7/mechanics-a07.json`,
    from datasheets. Two exceptions are marked:
    - Yageo RC chip resistors are [assume]: they take the RT sheet's 0805 outline, because the
      RC sheet could not be downloaded.
    - The Würth headers J11 and SW1 are [conv], from a distributor listing. Both are base-only
      parts with nothing above them.
  - Worst case uses the 11.9 mm short standoff and the 1.44–1.76 mm board.
    - The tightest pair is the mated ESQ socket: body 11.30 mm + 0.5 mm fillet, slack 0.10 mm.
    - Jack over jack has 1.87 mm of slack.
    - Every part other than the ESQ also meets the prompt's literal ≤ 11.05 mm.
  - Feet slack: 2.98 mm.
  - Nearest part to a standoff hex: 5.95 mm (TP9 at H3), against a 3.48 mm keepout.
  - The gauge (§3.5) holds every tail through its full thickness, with 0.94 mm to spare.
  - Previews: `hardware-a0.7/validation/previews/` (KiCad renders and a to-scale stack
    elevation from the height table).
- Stack height from the underside of the bottom board to the top of the base: 1.60 mm
  (one board), 15.20 mm (two), 28.80 mm (three).

### 3.4 Board outline and jacks

- Target 90 × 90 mm, never over 100 × 100 mm (JLCPCB's lower price tier for 4-layer
  boards [verify current pricing]). 4 layers, 1.6 mm, A0.6 stack-up: In1 solid GND with
  no tracks, In2 routing plus GND pour.
- **As placed in M3: 94 × 100 mm** (x 50–144, y 50–150). It is inside the limit but over
  the target, for these reasons:
  - Height: the eight jacks at 10 mm pitch span 70 mm between the end jack centres, and
    their courtyards add about 7 mm. The corner holes and their standoff hex need about
    11 mm more at each end.
  - Width: A0.6's U1 side was 93 mm wide (jack body, input column, ADC, host buffers, J11),
    and A0.7 adds the test-point column at the open right edge.
  - Shrinking further would push the bench test points under a jack or a standoff
    (placement check).
- Holes: non-plated Ø3.2 mm M3 holes at (56, 54), (140, 54), (140, 146) and (54, 146). H1 is
  2.0 mm right of the symmetric spot (§16 C-06).
- Eight jack positions at 10.0 mm pitch on one edge, in A0.6 order: BIAS, CH6 … CH1, REF.
  Expansions leave BIAS and REF empty. Jack P1 `8R003661901F` with the A0.5/A0.6
  footprint.
- The A0.5 rule stays: no ground pour in the jack zone behind the raw electrode terminals
  ([hardware/routing/README.md](../hardware/routing/README.md)).

### 3.5 Assembly

1. Solder all SMT parts and the jacks first. **F1 by hot air or hotplate only, never an
   iron** [DS Bourns MF-MSMF p.13] (review C-05).
2. Solder J18 and J19 last, with a **spare bare PCB as the alignment gauge** (review C-01;
   LD-05: a jig left 2.4 mm under the board would block the iron, so it gauges and does not
   stay on while soldering):
   - push the sockets in from the top, bodies flat on the board, and hold them with
     polyimide tape;
   - push the gauge board onto the tails from below until it stands on four M3 nuts
     (2.4 mm) on screws through the board's holes. It must slide on freely: the shortest
     tail still passes its full thickness, with 0.94 mm to spare (`check_mech_a07.py`);
   - remove the gauge and tack one corner tail of each socket. Refit the gauge: if it
     binds, reheat the tack and straighten. Then remove it and solder every tail from the
     bottom side, keeping fillets ≤ 0.5 mm high (§3.3);
   - fit the gauge once more after soldering. It must slide on and off freely before the
     board may be stacked.
3. Clip all base-only THT leads to ≤ 1.5 mm.
4. **Unpowered checks before stacking** (reviews C-08, A-04, S-06):
   - Tick the board's FIT/DNP sheet ref by ref. U9 is on every board; base-only parts
     are on the base and absent from expansions; U11 and R98 are never on an expansion.
   - Continuity from each J18 CS pin (13, 14, 15) to the ADC CS pin: exactly one reads
     0 Ω, and it matches the slot box. Across the stack, each CS line has at most one
     board.
   - The slot straps match §2.2.
5. Stack with power off: SW1 open, J11 unplugged, battery disconnected (§16 C-09).
   - The bottom board stands on four M3 × 10 mm male-female feet, studs up through its holes.
   - Screw an M3 × 12 mm male-female standoff onto each stud. This clamps the board, and
     the standoff's own stud points up.
   - Lower the next board straight down over the four studs, jacks on the same face. The
     studs enter its holes before any tail reaches a socket, so a turned or shifted board
     stops on the studs. Press it down by hand until it seats on the standoffs. Never pull
     it down with screws or nuts.
   - Repeat for each board. Finish the base with four M3 nuts on its studs.

---

## 4. Digital bus

### 4.1 Cascaded SPI

TI's cascaded mode (Figure 70a): SCLK, DIN (MOSI) and DOUT (MISO) shared, one CS per
device; a deselected device's DOUT is high-impedance; each device is programmed on its
own. Daisy-chain mode is rejected because then "the BIAS driver cannot be shared"
[DS §10.1.4]. DAISY_IN goes to GND on every module [DS §10.1.4.2].

**CONFIG1 DAISY_EN** (review A-02). The bit only decides what DOUT shifts after a
device's own frame:
- 0, "daisy-chain mode" and the reset value 0x96: DAISY_IN, here GND;
- 1, "multiple readback": the frame again [DS §9.4.4.2 p.36, Table 13 p.46].

Cascaded mode is defined by the wiring, separate CS and shared DOUT, not by this bit
[DS §10.1.4.1 p.64]. The host reads exactly 21 bytes from each device and then raises CS,
so the extra bits are never clocked. A0.7 keeps 0x96, the value A0.5 runs on the bench.
The P-01 frame-length test sets the bit to 1 only for the test.

Each module's DOUT goes through its own R54 1 kΩ to `SPI_MISO`. If two devices ever drive
at once, the current is limited by the resistors: worst case one device high against two
low is 3.3 V / 1.5 kΩ = 2.2 mA through the lone driver [calc]. TI gives no output
contention rating. 2.2 mA is well below the ±10 mA continuous current that any
non-supply pin may carry [DS §7.1 p.7], so contention is not a damage case (review A-05).
Bench step P-08 measures the voltage across each R54 at power-up with IF_EN low, when all
three CS lines are low (as A0.6 bench did for two devices).

### 4.2 Chip select and slot straps

- **CS link:** each module has three 0 Ω positions, R80 (CS1), R81 (CS2) and R82 (CS3),
  from the bus lines to its ADC CS pin. Fit exactly one.
- **Local pull-up:** R86 **47 kΩ** from the ADC CS pin to DVDD, so an unconfigured module
  stays deselected and cannot fight on MISO (§16 C-05). With the ADS1299's 10 µA maximum
  input current [DS p.10] the pin stays ≥ 2.76 V, above VIH = 2.59 V at the lowest DVDD.
  The first 100 kΩ could leave it at 2.3 V, in neither band (review LD-04).
- **Power-up low:** the base pulls each CS bus line low through **2.7 kΩ** (TI §11.1:
  inputs low until the supplies settle; as A0.6). With one module's R86 the line rests
  ≤ 0.21 V. Even with three modules wrongly linked to one CS it stays ≤ 0.57 V, below
  VIL = 0.65 V, leakage included [calc §5] (review A-04). This costs 3.7 mA from the base
  DVDD while the host holds CS1–CS3 high.
- **Slot straps:** GPIO3 and GPIO4 each have a 10 kΩ pull-down that is always fitted
  (TI §10.1.1 asks for ≥ 10 kΩ to DGND) and a 1 kΩ pull-up (R83 on GPIO3, R84 on GPIO4)
  fitted for a "1". A fitted strap reads 3.0 V (VIH 2.64 V); an unfitted one reads at
  most 0.1 V with 10 µA leakage [calc]. Both straps draw 0.3 mA each. No combination of
  fitted parts gives an in-between voltage.
  - **Power-up note (M6 reviews E2-03, E2-R2-02):** fitted `R83`/`R84` pull-ups (and
    `MARK` on `GPIO1` when J17 is open) track local `DVDD` monotonically (`≤ 0.91 × DVDD`
    on straps, always within ADS1299 §7.1/§7.3 digital-input bounds `DGND − 0.1` to
    `DVDD + 0.1 V`, current-limited to ≤ 3.3 mA < 10 mA abs max), even before a module's
    `AVDD` settles. TI E2E guidance and the ADS1299EEG-FE EVM (SLAU443) explain that
    `DVDD`-referenced pull-ups track `DVDD` without forward-biasing digital ESD clamps,
    while still advising inputs low for production designs. Because this deviates from a
    literal reading of TI §11.1 Fig. 76 when `DVDD` precedes `AVDD`, it is carried as an
    explicit accepted design trade-off pending bench verification in P-05 (0.1 V/s slow
    ramp) and P-09 (expansion with `DVDD` live and `AVDD` delayed or absent), and would
    require gating or TI manufacturer sign-off before any production release.
- The slot code appears in every status word, so a module that answers on the wrong CS
  is caught in the first frame. It also confirms the bit order of the GPIO field on the
  bench.

**Assembly mistakes and how they show up:**

| Mistake | Effect | Detection |
| --- | --- | --- |
| No CS link | Module invisible | Firmware finds fewer modules than expected; unpowered continuity check (§3.5 step 4) |
| CS link and straps disagree | Wrong slot code on that CS | Start-up check, then every frame |
| Two modules on one CS with identical straps | Both drive MISO through 1 kΩ: identical ID and slot code, garbage samples | **Not guaranteed by firmware** (review A-04). The unpowered continuity check is the control. The input-short self-test may show it but proves nothing; the missing slot reports no module |
| Strap missing or extra | Wrong code | Start-up check; a base with code 00 is treated as ambiguous (§11 step 3) |

### 4.3 Shared control lines and defaults

START, RESET_N and PWDN_N are shared by all modules, driven by U5 on the base, as on
A0.6. The base pulls each of them, SCLK and MOSI low through 10 kΩ, and CS1–CS3 through
2.7 kΩ (§4.2). **PWDN goes back to 10 kΩ**, because Y1's output enable no longer hangs on it (§5): worst case 3 ADC
inputs at 10 µA plus buffer leakage gives 0.35 V, below 0.66 V [calc].

### 4.4 Edges on a longer bus

The bus is about 15 cm of copper for three modules: about 3 cm on each board plus 13.6 mm
of connector per level (§3.3) and a stub to each ADC [assume]. A 2–3 ns buffer edge is short
compared with that, so ringing could double-clock SCLK [A0.6 §B4, assume]. Rule: every
signal driven onto the stack leaves its driver through a series resistor within 3 mm of
the driver pin, start value **100 Ω**. The value is provisional: P-04 tunes it from
captures at the farthest ADC of a three-board stack (review A-08). This applies to SCLK,
MOSI, CS1–CS3, START, RESET, PWDN, MARK and ADS_CLK (R70). With about 30 pF of bus, the edge becomes about 8 ns, so the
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

The host cannot see an expansion's DRDY, because J11 has no free pin (review A-07, M6 review
E-03). Shared CLK and START keep the modules in step, and P-06 timestamps every module's
DRDY edge on its test point before multi-module acquisition is qualified. Because an active
ADS1299-6 has ~1 µV_pp internal noise (tens of LSBs at gain 24), firmware distinguishes
railed saturation (`±0x7FFFFF`/`0x800000`) from an unsaturated exact 18-byte repeat, checks
`MARK` bit agreement and `GPIO2` = 1 on every frame, and runs a bring-up internal test-signal
liveness check (§11 step 9–10).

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

- J11 is A0.6's unshrouded Würth WR-PHD 2×7 pin header `61301421121`. Pin 2's post is
  removed and the harness socket's cavity 2 is blocked. The courtyard leaves room for a
  shrouded box header; it is not a box-header footprint. The key alone cannot stop a
  one-pitch shift toward pin 1 or a one-row offset (V-09, M2 review PM-01).
- U7 now carries CS2 (A1→B1) and CS3 (A2→B2). Its unused A3 input and B4 input are tied
  to GND [verify TXU0304 unused-input rule].
- CS3: 2.7 kΩ low on the B side (§4.2) and **10 kΩ to HOST_3V3 on the A side** (§16
  C-05; CS2 keeps A0.6's 100 kΩ). A0.6 firmware would enable the P4's 45 kΩ internal
  pull-down on GPIO49 [DS ESP32-P4 p.90]. Against 100 kΩ that leaves 1.02 V, inside the
  TXU0304's undefined band (VT− 0.89–1.50 V, VT+ 1.48–1.92 V at 3 V [DS SCES935A p.7]).
  Against 10 kΩ it is 2.70 V, a clean high, so slot 3 stays deselected (review A-06).
- P4 GPIO49 becomes an output [verify on the ESP32-P4 datasheet: output-capable, reset
  state].
- The A0.6 14-way harness fits unchanged.
- **Firmware rule (protects A0.6 boards):** the host keeps GPIO49 an input until it has
  read slot code 01 from the device on CS1 (§11). On an A0.6 board, pin 14 is a buffer
  output, and two outputs would fight through 33 Ω.
- ID 0x1D with slot code 00 is **ambiguous**: an A0.6 board, or an A0.7 base missing its
  R83 strap. A0.7 firmware never switches to A0.6 behaviour on its own. It stops, keeps
  GPIO49 a high-impedance input and asks for an explicit board selection (review A-06).
- Never run A0.6 firmware on an A0.7 stack. The 10 kΩ pull-up keeps slot 3 deselected,
  but nothing else about that combination is tested.
- The machine-readable A0.7 interface contract ([hardware-a0.7/interface-a07.json](../hardware-a0.7/interface-a07.json))
  and its netlist comparison check (`check_interface_a07.py`) lock down J11, J18, J19,
  slot straps, GPIO49 transitions and the C-11 interlock (M6 review E-01). The A0.6
  contract stays untouched even though A0.7 reverses pin 14 (review A-09).

A fourth module would need a fourth CS. That means a bigger J11, or a 2-to-4 decoder that
would break the "all CS low at power-up" default. It is out of scope.

---

## 5. Clock and power-up order

- **Y1** SiTime `SIT8008BI-33-33E-2.048000` on the base, as A0.6 (±50 ppm, OE pin, start-up
  ≤ 5 ms, no runt pulses) [A0.6 §B2]. It feeds R70 (100 Ω start value) and the `ADS_CLK`
  bus. R71 100 kΩ holds CLK low while Y1 is disabled. Every module has CLKSEL pulled low
  through 10 kΩ, a test point on its CLK pin, and a CLK stub shorter than 30 mm.
- **Output enable, the R3-02 and M6 E2-01 fix: a stretched stack-wide power-good interlock (§16 C-11).**
  `STACK_PG` (J18 pin 8, pulled to DVDD by R92 10 kΩ on the base) feeds **U10's manual reset
  input (`MR_N`, pin 3)**, and **U10's open-drain `RESET_N` (pin 1)** drives Y1's OE pin on
  base-only net `Y1_OE` with R101 10 kΩ to DVDD:
  - U10 `TPS3808G33DBVR` (base) watches DVDD on `SENSE` and `STACK_PG` on `MR_N`, driving
    `Y1_OE` directly with `CT` open (`t_d = 12–28 ms` datasheet min/max over −40..125 °C
    [DS SBVS050N §6.6]). Once `MR_N` recognizes a low assertion (`t_w = 1 ns` typ,
    `t_pd = 150 ns` typ [DS SBVS050N §6.6]; typical figures, not min/max guarantees,
    E2-R2-01), U10 forces `Y1_OE` low and holds it low for **12–28 ms** after `STACK_PG`
    returns high.
  - U12 `TPS3808G01DBVR` (base) watches `VBAT` through R99 127 kΩ / R100 10 kΩ (0.1 %, §16 C-08, C-10),
    drives `STACK_PG` directly, and is described in §8.6.
  - **Every module's** U9 `TPS3702CX50DDCR` AVDD window monitor (§16 C-03) drives its own
    `PG_LOCAL` with its UV and OV outputs tied together. `PG_LOCAL` pulls `STACK_PG` low
    through D18 BAT54 (anode on `STACK_PG`, cathode on `PG_LOCAL`).
  - The diode lets any module trigger `U10.MR_N` and stretch the clock stop to 12–28 ms,
    while one module's fault cannot pull another module's `PG_LOCAL` low, so each GPIO2
    still reports its own AVDD.
  - At power-up, `Y1_OE` stays low until DVDD, VBAT, and **every** fitted module's AVDD are
    in window, **plus** U10's 12–28 ms settling delay after the last rail enters window.
  - Low levels and cold margin (M6 reviews E-05, R-03) [calc §9]:
    - On `STACK_PG` (`U10.MR_N`), R92 10 kΩ in parallel with U10's internal `R_MR` (70 kΩ min)
      sinks ≤ 0.39 mA (< 1 mA). At 25 °C, U9 VOL ≤ 0.25 V at 3 mA [DS SBVS251A §5.5] plus
      BAT54 VF ≤ 0.32 V at 1 mA, 25 °C [DS Table 7] is ≤ 0.57 V [DS]. For −40 °C, an
      assumed −2 mV/°C Schottky coefficient gives an **estimated** ≤ 0.70 V (**0.27 V
      estimated cold margin** below `U10.MR` VIL = 0.97 V at 3.234 V minimum regulated DVDD;
      not a datasheet cold maximum — verified at cold temperature in P-05, review R-03).
    - On `Y1_OE` (`U10.RESET_N` direct, no diode), TPS3808 VOL ≤ 0.40 V at 1 mA across the
      full −40..125 °C range [DS SBVS050N §6.5], leaving **0.57 V datasheet-bounded margin**
      below SiT8008 OE VIL (0.97 V at 3.234 V, 0.99 V at 3.3 V).
  - PWDN no longer touches Y1.
- **Why this order:** TI asks for the supplies to settle *before* the master clock starts,
  then tPOR, then a reset [DS §11.1, Figure 76]. With every module's AVDD, the shared DVDD
  and VBAT feeding `U10` (`Y1_OE`), CLK stays low (R71) until every fitted module's rails
  are in regulation plus 12–28 ms, on any input ramp; all host-driven SPI/control signals
  and `GPIO2` (`PG_LOCAL`) are also low until supplies settle. As noted in §4.2 (M6 review
  E2-03), fitted `GPIO3`/`GPIO4` slot straps (`R83`/`R84`) and `MARK` (`GPIO1` when J17 is
  open) rise with `DVDD` (within §7.1/§7.3 `DGND..DVDD` bounds, current-limited) and are
  explicitly checked on slow ramps (P-05) and DVDD-without-AVDD (P-09). Bench P-05 is a
  pass/fail gate: on a 0.1 V/s ramp, CLK must not toggle until every module's AVDD exceeds
  4.75 V. U9 holds the same floor for a local regulator fault (§8.6).
- **Thresholds** [calc §9, DS SBVS050N Table 4-1, §6.5]:
  - DVDD (G33): trips at 3.03–3.11 V. That is above the oscillator's 2.97 V minimum.
    It releases at ≤ 3.19 V, below the regulator's worst-case 3.23 V.
  - AVDD (TPS3702CX50, SET high): UV trips at 4.757–4.843 V, always above 4.75 V, and
    releases at 4.771–4.882 V, below the regulator's worst-case 4.90 V. OV trips at
    5.153–5.247 V and releases above 5.11 V, so a healthy regulator (≤ 5.10 V) never trips
    it [DS SBVS251A Table 10-2, §5.5; calc §9].
  - VBAT (G01, retuned in M1/M3, §16 C-08, C-10, R99 127 kΩ / R100 10 kΩ): trips at
    **5.43–5.67 V** and releases at **≤ 5.84 V** (pack 6.38–6.62 V at 100 mA; §8.6; M6
    review E2-06).
  - No supervisor can stay stuck low on a healthy board with a pack above about 7 V.
- **A clock that stops is a fault signal (stretched 12–28 ms when recognized, §16 C-11, E2-R2-01).**
  If any rail leaves its window during a recording, U10/U12/U9 respond in ~20 µs (TPS3808
  SENSE-to-RESET ≤ 20 µs [DS SBVS050N §6.6]; TPS3702 `t_pd(HL)` 19 µs and `t_pd(LH)` 35 µs
  **nominal** [DS SBVS251A §5.6]; U10 `MR` `t_w` 1 ns and `t_pd` 150 ns **typical** [DS
  SBVS050N §6.6]). Once `U10.MR_N` recognizes a low assertion (with DVDD healthy), U10's
  **datasheet-guaranteed 12–28 ms hold** (`CT` open, −40..125 °C) stops `ADS_CLK` for at
  least 3 full 250 SPS conversion periods (6 at 500 SPS, 12 at 1 kSPS), forcing a DRDY
  timeout (> 1.5 × `T_DRDY`). Because `TPS3702` 19/35 µs and `TPS3808` `t_w(MR)`/`t_pd(MR)`
  are typical/nominal rather than datasheet min/max guarantees, sub-20 µs glitches and
  extreme process/temperature corners are **not** claimed as 100 % bounded by component
  specs alone; P-05 verifies short local AVDD glitches across conversion phases and
  temperature. Whenever a DRDY timeout or period anomaly is detected, the host ends the
  epoch, discards the preceding frame and any partial frame, waits 1 s after clock recovery,
  and synchronously resets and re-initializes all devices together (§11).
- **No telemetry while stopped** (review A-03). With the clock stopped no frame is
  produced, and the ADCs cannot decode commands: TI's command decode time is 4 tCLK
  [DS p.12]. So firmware cannot read which module faulted. It reports a stack power
  fault, and the PG test points identify the module on the bench. Every board present in
  the stack takes part in the interlock, an unconfigured one included; an absent board
  does not.
- **Diagnosing a stack that will not clock:** every module has a PG test point. Removing
  one module's D18 takes that module out of the interlock for fault-finding (bench only).
- **Fallback (no Y1) — BENCH-ONLY DEBUG (M6 review E2-05):** fit R72 (10 kΩ CLKSEL
  pull-up) on the base only, leaving Y1 and R70 off. The base ADC then drives `ADS_CLK`
  with CONFIG1 bit `CLK_EN = 1`, using A0.6's master-first sequence [A0.6 §F fallback]
  (±0.5 % accuracy at 25 °C). **This bypasses the `U10`/`STACK_PG` hardware clock-stop
  interlock** and provides no hardware PG shutdown or fault-reporting path; use it strictly
  for controlled single-board or bench-supply debugging, never for battery or fault-monitored
  acquisition.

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
- Start: C9 430 pF C0G 1 %. **C15 (0805 C0G) is fitted at first assembly** with the
  value M4 computes from the routed stray, then nulled on the bench with a ±5 pF trim
  range (P-02) [calc §1a] (review S-05). The 5 pF stray above is a placeholder: A0.6's
  routed REF node had 17.7 pF, and the OPA376's 13 pF is typical only.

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
| Buffer CMRR, 76 dB min and 90 dB typical (the AOL gain error alone is −120 dB) | — | — | −76 to −90 dB |
| Second-order term of the two cascaded poles | — | — | −85 dB |
| ADC DC input impedance (1 GΩ typical): 200 kΩ on P against the REF-side source | — | about −53 dB (12 pins on 200 kΩ) | −77 dB (6 pins on 10 kΩ) |
| Electrode mismatch 2 / 5 / 10 kΩ | −70 / −62 / −56 dB | same | same |
| Re-trim when a board is added | no | yes | **no** |
| High-impedance electrode net through the connectors | yes (`REF_RAW`) | yes (200 kΩ node) | **no** (`REF_BUF` is an op-amp output) |
| DC offset from INxN bias currents | 0.36 mV | up to 1.1 mV | **about 20 µV, an estimate** (6 × 300 pA typical × 10 kΩ, plus OPA376 10 pA × 200 kΩ; BAV199 leakage not counted) [calc §1c] |

The untrimmable in-phase terms (CMRR, input impedance, second order) add up to at most
about −69 dB **[calc §1a, model estimate inside the OPA376 specified CMRR range
`VCM < V+ − 1.3 V = 3.7 V`]** (reviews S-03, M6 E-04). Neither the matching nor the CMRR
margin is claimed as verified until P-02 (N = 1, 2, 3 CM rejection) and P-07 (0.3–4.7 V
common-mode sweep with bias off and on, noise, and `REF_BUF` stability) pass on the bench.
- What is left is what no circuit can fix: the difference between the electrodes'
  own impedances.
- Good skin preparation and gel (≤ 5–10 kΩ, as the channel-count research found) is the
  remaining lever.
- Later, firmware can measure each channel electrode's impedance with the ADS1299
  lead-off current source (feature off by default). It cannot measure the REF electrode:
  the buffer isolates it from the INxN pins (review S-07). Check REF with a meter before
  connecting, or through the BIAS path.

### 6.4 Buffer part [DS TI SBOS406G, read 2026-12-07]

| OPA376 parameter | Value | Why it matters |
| --- | --- | --- |
| Voltage noise | 7.5 nV/√Hz at 1 kHz; 0.8 µVpp 0.1–10 Hz | Small next to the 200 kΩ resistor's 57.6 nV/√Hz |
| Current noise | 2 fA/√Hz | 0.4 nV/√Hz across 200 kΩ, negligible |
| Input bias current | 0.2 pA typical, 10 pA max at 25 °C | 2 µV across 200 kΩ |
| Input range | (V−) − 0.1 V to (V+) + 0.1 V; CMRR specified for VCM < (V+) − 1.3 V = 3.7 V | With bias on, the body sits near AVDD/2 = 2.5 V. With bias off (the firmware default) nothing sets the body common mode, and above 3.7 V the CMRR is unspecified. No accuracy claim covers bias-off body recordings until P-07 sweeps 0.3–4.7 V with bias off and on (review B-02). The ADC's own useful common-mode window at gain 24 is narrower, so the buffer is not the limiting part (review S-04) |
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
- **Stability:** U11 drives R96 100 Ω, about 30 pF of bus copper and N × 10 kΩ branches,
  well under the 250 pF TI allows directly (V-04). The bench looks for oscillation on
  `REF_BUF` (P-07).
- **Combinations and assembly mistakes** (review S-06):
  - Base AVDD dead, expansions powered: U11 is unpowered, `REF_BUF` floats and the
    expansions' INxN pins drift into their clamps at nA. The base U9 stops the clock, so
    no frame is produced.
  - U11 or R98 fitted on an expansion: two outputs fight through 2 × 100 Ω at 12–25 mA,
    inside U11's limit, silently until channels saturate. The BOM marks them base only,
    and the FIT/DNP sign-off (§3.5 step 4) is the control.
  - A shorted C90 loads `REF_BUF` with 0.25 mA, 25 mV common to every module. An open R97
    floats that module's INxN pins, so its channels saturate.
  - U9 left off: R87 holds `PG_LOCAL` high, and that module drops out of the interlock
    unseen. The FIT/DNP sign-off and P-05's per-module forced-AVDD test catch it.
  - The input-short self-test (§11 step 9) bypasses REF, so bring-up measures `REF_BUF`
    at each module's test point (P-07).
  - Power-up skew: `REF_BUF` rises with the base AVDD, while an expansion's AVDD may lag
    by milliseconds. R97 limits the current into its INxN pins to 0.25 mA (review S-13).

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
- **R58 is all or none** (review S-08). Fitted on only some boards, J19.11 is a floating
  stub on the summing node. The bias amplifier's 100 kHz GBW [DS p.9] puts the closed
  loop near 1.8 kHz at n = 12 and near 0.6 kHz at n = 36, below the 1.6 kHz electrode
  filter corner, so the option probably costs phase margin. Sweep n = 12, 24 and 36 on
  the bench first.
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
  of −2.1 to 3.6 V [DS p.8] (review B-05). It is a fault to detect: that module's U9
  (powered from DVDD) reads the dead AVDD as undervoltage and holds `STACK_PG` low, so the clock stops and firmware reports the
  module. A J18 contact that opens VBAT but not DVDD causes it; P-09 checks it.

### 8.2 Current budget [calc §3]

| Modules | Typical | Worst |
| ---: | ---: | ---: |
| 1 | 42.9 mA | 49.5 mA |
| 2 | 70.3 mA | 77.3 mA |
| 3 | 97.6 mA | 105.2 mA |

Per module: ADS1299-6 AVDD 5.57–6.1 mA [DS p.11], two bleeds 20.4 mA, plus 0.66 mA
DVDD and up to 0.6 mA in slot straps. On the base: up to 16 mA DVDD (oscillator, R51,
buffers, pulls; A0.6 §D2), 3.7 mA for the CS pull-downs while the host holds CS high
(§4.2), < 1 mA for the bias amplifier and 0.95 mA for the U11 REF buffer. The P4 host has its own
supply branch (pending carrier).

### 8.3 Fuse and regulators

- **F1 → `MF-MSMF020/33X-2`** (§16 C-01; review B-09).
  - Hold current: 0.20 / 0.17 / 0.15 A at 23 / 40 / 50 °C; Vmax 33 V; R1max 5.0 Ω
    [DS Bourns MF-MSMF p.1, p.9]. 1812 body, the A0.6 footprint. Solder it with hot air or
    a hotplate, not an iron [DS p.13].
  - Three modules use 62 % of the 40 °C hold and 70 % of the 50 °C hold. The hold falls
    to 0.14, 0.12 and 0.07 A at 60, 70 and 85 °C [DS p.9], so the rated ambient at F1 is
    ≤ 50 °C. F1 sits on the top board in free air; P-05 measures its temperature in the
    intended enclosure (review S-11).
  - The A0.6 `MF-MSMF014` would be at 85 %, and over its 0.10 A hold at 50 °C.
- Regulator heat at 10.2 V: each AVDD regulator 0.15 W; DVDD 0.14 W [calc].
- Low battery: PTC R1max × 0.1 A = 0.5 V, plus about 0.45 V for SS14, then each AVDD
  regulator needs `VBAT` ≥ 5.12 V at its 28 mA load (§8.6). AVDD stays regulated down to
  a pack of about 6.07 V with three modules [calc §9, assume diode drop and linear
  dropout]. U12 stops the stack earlier, at a pack of **6.38–6.62 V** at full load
  (§8.6, §16 C-10; M6 review E2-06). A0.6 needed about 6.1 V and had no monitor.

### 8.4 Power-off injection bound [calc §2]

- A0.6 rule: with VIN held at 0 V, AVDD must stay below 0.3 V (A0.7 check limit < 0.25 V)
  for the included driven-contact fault set below.
- **Conditional scope and exclusions** (reviews B-05, M6 E2-04): the `< 0.25 V` bound
  applies **only** to steady, positive DC drive (+5.1 V / +10.2 V), supplies off, ideal
  clamps, and single/double faults drawn from `{one series resistor shorted, one bleed open}`
  — explicitly **excluding** (a) both series resistors shorted on one input path (no limiting
  left), (b) both AVDD bleeds open (no sink left), and (c) negative drive, transients,
  common-ground faults, and live-rail / regulator faults. Every citation of the `< 0.25 V`
  bound carries this fault-set qualification; the excluded classes and the live-AVDD
  R97-short case (~2.1 V AVDD, judged by 0.68 mA < 10 mA ADC pin current) belong to the
  pending whole-system fault review.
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
- Combined live case (review S-12): base on, an expansion's AVDD dead, the body driven to
  2.5 V by bias through its six 196 kΩ paths (+77 µA), and one bleed open:
  (0.25 + 0.077) mA × 509 Ω = 0.17 V. VIN is live here, so the TPS7A24 0.3 V rule does
  not apply. The limit is the ADC input rating (AVDD + 0.3 V, or 10 mA) [DS p.7], which
  is met. `check_contact_faults_a07.py` includes this case.
- Its double-fault companion, R97 also shorted: `REF_BUF` reaches the six INxN pins through
  R96 100 Ω alone. The dead module's AVDD rises to about 2.1 V and each pin carries 0.68 mA,
  inside the 10 mA rating [calc, `check_contact_faults_a07.py`].
- `check_contact_faults_a07.py` (M2, built from the A0.6 tool) reads the netlist and
  evaluates each module separately: intact, every single fault and every double fault from
  {one series resistor shorted, one bleed open}, 99 cases on an expansion and 163 on the
  base, each with 1, 6 or all contacts driven at 5.1 V and 10.2 V. Two double-fault classes
  are excluded and listed in its output: both resistors of one path shorted (that path has
  no protection left; A0.6 "fault ahead of series resistors") and both bleeds open (no AVDD
  sink; A0.6 "loss of two or more bleeds"). Worst cases 0.182 V (expansion) and 0.213 V
  (base), both a series short with one bleed open.

### 8.5 Shutdown order (A0.6 E2-03)

- TI limits VREFP to AVDD + 0.3 V, or the pin current to 10 mA [DS §7.1 p.7].
- **D17 BAT54 from VREFP (anode) to AVDD (cathode) is fitted on every module** (§16 C-07;
  reviews S-01, B-04).
  - At power-off each module's AVDD collapses in about 4 ms (about 190 Ω × 20 µF). The
    44 µF on VREFP has only µA paths, so VREFP > AVDD + 0.3 V happens at every power-off,
    not now and then.
  - D17 carries that charge at about 10–20 mA. At its VF of 0.4–0.5 V [DS BAT54 Table 7]
    the ADC's pin diode conducts only µA, far below the 10 mA limit.
  - D17's reverse leakage (≤ 2 µA at 25 V) flows into VREFP, which the internal reference
    buffer drives (CONFIG3 0xE8), so it does not shift the reference. A0.6 kept D17 DNP
    for its leakage; that reason does not hold for a driven node.
- **VBAT against AVDD** (the other half of A0.6 E2-03, reviews S-02, M6 E-02, R-02): if VBAT
  collapses faster than a module's 20 µF AVDD, the TPS7A24 sees VOUT > VIN + 0.3 V, beyond
  its absolute maximum. Its reverse current is not limited internally, and TI shows an
  OUT → IN Schottky as protection [DS TPS7A24 p.4, §8.1.4, Figure 8-1]. **D19 (BAT54, AVDD
  anode → VBAT cathode) is fitted on every module** (§16 C-12; in normal operation `VBAT > AVDD`
  so reverse leakage is ≤ 2 µA into a 38 mA node). *Unpowered injection note (review R-02):*
  because BAT54 has no hard conduction knee (`VF ≤ 0.24 V` at 0.1 mA, 25 °C) and
  `check_contact_faults_a07.py` models only the AVDD bleeds/clamps (0.182–0.213 V worst case),
  D19 can conduct µA-level current from AVDD into VBAT during an unpowered contact fault
  (which would lower AVDD slightly while potentially back-feeding a floating VBAT node up to
  ≤ 0.213 V). Both grounded-VBAT and floating-VBAT back-feed are measured in P-03/P-09 and
  carried into the pending whole-system fault review.
- P-03 captures VREFP, every AVDD, DVDD and VBAT at SW1 open, supply collapse and a fast
  restart to confirm both D17 and D19 fitted.

### 8.6 Power-good and the 4.75 V question (A0.6 E2-02)

**Per module:** U9 `TPS3702CX50DDCR` (§16 C-03; it replaces the TPS3808G50 of the first
proposal) is connected as follows:
- VDD = DVDD, with 0.1 µF;
- SENSE = local AVDD (a separate input, up to 6.5 V [DS SBVS251A §5.3]);
- SET tied to DVDD, which selects the ±4 % window: UV 4.80 V, OV 5.20 V nominal
  [DS Table 10-2];
- UV and OV outputs tied together → `PG_LOCAL`, with R87 10 kΩ to DVDD, → R85 1 kΩ →
  GPIO2, and → D18 → `STACK_PG`.

GPIO2 reads 1 only while AVDD is inside the window. Below its UVLO, UV is driven low
[DS §5.5 note 3], so a missing DVDD also reads as a fault.

**The 4.75 V floor** (reviews A-01, B-03):
- UV trips at 4.80 V ± 0.9 % = 4.757–4.843 V, always above TI's 4.75 V minimum. It
  releases at most 0.8 % of 4.80 V higher, ≤ 4.882 V, below the regulator's worst-case
  4.90 V (TPS7A24 1.25 % + 0.25 % line + 0.5 % load) [DS SBVS251A §5.5; calc §9].
- So U9 always releases on a healthy board, and it stops the clock before any module's
  AVDD reaches 4.75 V, whatever the cause: input brownout or a local regulator fault.
- A fixed-threshold TPS3808 could not do both. Its ±1.5–2 % accuracy plus up to 3 %
  hysteresis needs more than the 3 % between 4.75 and 4.90 V.
- The TI TPS3703 (±0.7 %) was considered and rejected: its 5.0 V ±4 % version is not in
  the orderable list, and it comes only as a 1.5 mm leadless WSON. TPS3702 is a leaded
  SOT-6 that can be soldered with an iron.
- **Fast faults:** the clock stops about 19 µs after the trip [DS §5.6, nominal; P-05
  measures it]. At a module's 1.4 V/ms AVDD fall (20 µF at 28 mA) that is about 27 mV, so
  a conversion can end a few µs below 4.75 V. The host discards the frame before every
  DRDY timeout (§11 step 10), so that frame is never kept.
- **Overvoltage** (review B-05): OV trips at 5.153–5.247 V, at or below TI's recommended
  5.25 V maximum. It releases above 5.11 V, so a healthy regulator (≤ 5.10 V) never trips
  it. A regulator failing high now stops the clock and shows as PG lost. U9 does not
  prevent damage if a shorted pass element puts VBAT (up to 10.2 V) on AVDD within
  microseconds. That residual is carried to the pending whole-system fault review, and
  it is one more reason electrodes stay off people.
- After a fault the firmware waits 1 s before re-initialising (§11 step 10). The MVDD
  checks at the start and end of every recording stay as a second record (§11 step 5).

**VBAT monitor (U12), retuned in M1 and M3** (§16 C-08, C-10; reviews S-09, S-10; LD-09):
- U12 `TPS3808G01DBVR` watches `VBAT` through R99 127 kΩ / R100 10 kΩ (0.1 %). It trips
  at 5.43–5.67 V and releases at ≤ 5.84 V [calc §9].
- **Margin** (prompt check 23, > 0.2 V): the trip's low corner is 0.31 V above the 5.12 V the
  regulators need.
- **Criterion:** stop the stack while every AVDD regulator is still in regulation at its
  real load of 28 mA per module.
  - The TPS7A24 dropout is 160 mV at 100 mA, about 45 mV at 28 mA [assume linear].
  - With the 5.075 V worst-case set point, the regulators need VBAT ≥ 5.12 V.
  - U9 holds the 4.75 V floor in any case. U12 only stops the stack earlier, while the
    regulators still reject supply ripple.
- **Headroom:** a fresh 7.2 V pack gives about 6.25 V on `VBAT` at 100 mA, 0.58–0.82 V
  above the trip.
  - The P4 host draws from the same pack through its own branch (pending carrier).
  - **Carrier requirement:** pack plus wiring ≤ 1.1 Ω, and a host peak ≤ 0.5 A behind its
    own reservoir. A radio burst then sags `VBAT` by ≤ 0.55 V and cannot stop a recording
    on a fresh pack. A fresh 6-cell NiMH pack is typically a few tenths of an ohm [assume;
    P-05 measures it].
  - Cost: with PTC R1max at 100 mA, the stack stops at a pack of 6.38–6.62 V
    (1.06–1.10 V per cell), against 6.14–6.37 V with 121 kΩ. A little of the end of the
    discharge is given up [calc §9].
  - P-05 records `VBAT` during host Wi-Fi bursts.
- The divider draws about 39 µA. Its 9.2 kΩ source impedance makes the 25 nA SENSE
  leakage negligible, at 0.06 % [DS SBVS050N §6.5].
- The base keeps 10 µF on `VBAT` [assume]; P-03 records the real capacitance.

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
  - +10.2 V on pin 1 lifts DVDD to 0.21 V (0.22 V with ±2 % resistors), through R75 and D16;
  - −10.2 V pulls DVDD to −0.21 V (−0.22 V), through D15 and R74;
  - both inside the ±0.3 V regulator limit.
- With the board on, the current is ≤ 0.29 mA in either direction. No part is near its
  rating; the old R73 1 kΩ path is gone.
- The same marker edge appears in every module's status word, which is a free
  synchronization check across the stack.
- **Bench only:** J17 is never connected while electrodes are on a person (A0.6 rule,
  silkscreen "J17 MARKER BENCH ONLY").

---

## 10. Designators

A0.6 designators are kept for the parts each module shares with A0.6's U1 side. Parts of
A0.6's second ADC (U6, the 1xx series) do not exist.

M2 numbered the parts this table first listed without a designator (TP7, R30/R130/R89, R90)
and the decoupling capacitors it did not list (C91–C93, TP8, TP9). R53 (A0.6's third AVDD
bleed), R73 (A0.6's marker supply limit, §9) and TP4 (A0.6's DRDY2 probe) are not used.
`design-a07.json` holds the Variant of every part; `check_variants_a07.py` compares this table
with it.

| Ref | Part | Fitted on |
| --- | --- | --- |
| J18, J19 | ESQ-112-13-G-D, ESQ-106-13-G-D | all |
| R80, R81, R82 | 0 Ω CS link to CS1 / CS2 / CS3 | one per board |
| R83, R84 | 1 kΩ slot strap pull-ups on GPIO3, GPIO4 | per slot table |
| R39, R40 | 10 kΩ GPIO3, GPIO4 pull-downs | all |
| R85 | 1 kΩ PG_LOCAL → GPIO2 | all |
| R86 | 39 kΩ local ADC CS pull-up after U14 | all |
| R87 | 10 kΩ PG_LOCAL pull-up | all |
| R88 | 100 kΩ DRDY pull-up | all |
| U9 | TPS3702CX50DDCR AVDD window monitor (SOT-6), SET to DVDD, UV and OV to `PG_LOCAL` | all |
| U11 | OPA376AIDBVR REF buffer (alternate OPA388IDBVR) | base |
| R96 | 100 Ω 1206, U11 output to REF bus through U17 | base |
| R97 | 10 kΩ 0.1 % local REF leg after U17 | all |
| C90 | 470 pF C0G 1 % REF_MOD → GND (channel capacitor part) | all |
| R98 | 0 Ω REF_FILTERED → REF_BUF buffer bypass | DNP (fallback, §6.6) |
| TP7 | REF_BUF test point | all |
| TP8, TP9, TP11 | Local PG, base stack PG and local ADC clock measurement pads | all |
| R58 | 0 Ω BIASINV → BIASINV_OPT | DNP (option) |
| R92 | 1 kΩ base pilot source | base |
| R101 | 10 kΩ `Y1_OE` pull-up (§16 C-11) | base |
| D18 | Removed when active-high slot returns replaced the diode wired-OR | — |
| U12 | TPS3808G01DBVR VBAT supervisor, VDD = DVDD | base |
| R99, R100 | 140 kΩ / 10 kΩ 0.1 % VBAT divider for U12 SENSE | base |
| U10 | TPS3808G33MDBVREP local DVDD and STACK_PG monitor, 12–29 ms CT-open release | base |
| R41–R46, R141 | A0.6's B-side series resistors (SCLK, MOSI, CS1, RESET, START, PWDN, CS2), raised from 33 Ω to 100 Ω as source resistors (§4.4) | base |
| R142, R95 | 100 Ω source resistors for CS3 (U7 B2) and MARK (U8 output) | base |
| R38 | A0.6's GPIO2 pull-down: removed, GPIO2 is now driven by PG_LOCAL | — |
| D17 | BAT54 VREFP (anode) → AVDD (cathode) | all (§8.5) |
| D19, D20 | PMEG2010ER,115 OUT-to-IN bypass on U2 and U3 | all |
| D21, D22 | PMEG2010ER,115 input isolation for U2 and U3 | all |
| Q1, Q2, D23 | Reference discharge and gate reservoir isolation | all |
| U2, U3 | Local TPS7A24 analog and digital regulators | all |
| U13–U19, U21 | Per-module AVDD/DVDD checks, local digital buffers and REF isolation | all |
| U20, J20, TP10 | Base AND, empty-position bypasses and host ready pad | base |
| R106, R107 | Positive SLOT2_OK or SLOT3_OK ready links | per slot table |
| Y1, C70 | 2520 SiT8008BIF11-33E-2.048000G and 100 nF bypass | base |
| R30, R130, R89 | CS1–CS3 2.7 kΩ bus pull-ups to base DVDD | base |
| R90 | CS3 A-side pull-up 10 kΩ to HOST_3V3 | base |
| C91, C93 | 100 nF decoupling: U11 V+; U10 and U12 VDD | base |
| C92 | 100 nF decoupling: U9 VDD | all |
| J17 | B2B-XH-A two-wire marker | base |

---

## 11. Firmware handoff (documentation only)

The A0.6 §F rules carry over: start-up order E2-01, recovery of all devices together, no
two CS low at once. Changes:

1. **Detect the board without harming an A0.6 board.**
   - Pull-downs on GPIO22 (MISO) and GPIO28 (DRDY).
   - GPIO49 stays an input with a pull-up.
   - CS1, CS2 high; START, RESET, PWDN, SCLK, MOSI low; then IF_EN high.
2. **Power up, confirm clock non-destructively, then settle VCAP1 + `tPOR` before reset (M6 reviews E2-02, E2-R2-03).**
   - Raise `PWDN_N` and `RESET_N` high while keeping `START` low. **Do not expect `DRDY`
     at this stage** (with `START` low and no `START` command sent, the ADS1299 does not
     issue `DRDY` [DS §9.4.1]) and **do not issue a preliminary `RESET_N` pulse** before
     clock and VCAP1 settling are confirmed.
   - Probe CS1 non-destructively with read-only SPI (`SDATAC` + `RREG ID` (`0x1D`) + `GPIO`),
     retrying with backoff up to the startup timeout. If `ID` readback stays `0x00`/`0xFF`
     (clock stopped), drop `IF_EN` and report `"stack power not good (STACK_PG / Y1_OE
     holding clock off)"` (PG test points identify the module on the bench, review A-03).
   - **Anchor VCAP1 + `tPOR` settling and the single compliant reset to confirmed clock:**
     once valid `ID` readback confirms `ADS_CLK` is running (and therefore DVDD, VBAT, and
     every module's AVDD have been in window for at least `U10`'s 12–28 ms delay), wait the
     VCAP1 + `tPOR` settling interval anchored to that instant: `3 s` provisional bench
     margin (for 100 µF VCAP1 charging per SBAS499C Fig. 25, > `tPOR = 2^18 tCLK ≈ 128 ms`)
     until bench §3.6 measures actual `VCAP1 > 1.1 V` time from confirmed rails-good and
     sets `wait = max(2 × worst_measured, 150 ms)`. **Only then** issue the single
     compliant synchronous `RESET_N` pulse (`≥ 2 tCLK` low, wait `≥ 18 tCLK`) across all
     modules before configuring registers.
3. **Identify the base and unlock GPIO49.** Send `SDATAC` on CS1 and read `ID` and `GPIO`.
   - ID `0x1E`: A0.5.
   - ID `0x1D` with slot code `00`: ambiguous (A0.6 board or A0.7 base missing R83). Stop,
     keep GPIO49 a high-impedance input and require explicit user board selection. Never
     switch to A0.6 behaviour automatically (review A-06).
   - ID `0x1D` with slot code `01`: A0.7 base. Only now configure GPIO49 as an output,
     driven high.
4. **Enumerate CS2 and CS3.**
   - Send SDATAC, then read ID and the GPIO register on each.
   - Expected slot codes: 10 and 11.
   - Every present module shows GPIO2 (power good) = 1 whenever the clock runs, because
     any module's PG low stops the clock (§5). A 0 here is a transient: report it.
   - The base must be present.
   - Report the slot map; gaps are allowed and reported.
5. CONFIG3 0xE8 on every module and wait 1 s for the reference (E2-01). Then run the MVDD
   check on every module (A0.6 §F step 8) and log AVDD and DVDD per module. Repeat it
   when the recording stops. If any module's AVDD reads below 4.75 V at either check,
   mark the recording invalid (§8.6).
6. Configure every module with START low: CONFIG1 0x96 (DAISY_EN = 0, §4.1), CH1SET–CH6SET,
   never CH7SET or CH8SET. Bias and lead-off registers stay zero. Read every register back.
7. Bias (later, when enabled, §7): base CONFIG3 0xEC, BIAS_SENSP = BIAS_SENSN = 0x3F.
   Expansions stay at CONFIG3 0xE8 with BIAS_SENSP = BIAS_SENSN = 0x00, or 0x3F only for
   the R58 option.
8. RDATAC on every module, enable the base DRDY interrupt, raise START once.
9. **Self-test before recording:** about 1 s with every channel on input short (`CHnSET`
   MUX = `001`), plus a brief internal test-signal check (`CONFIG2` 1 Hz square wave, MUX =
   `101`) during bring-up to confirm every present expansion updates live conversions
   (M6 review E-03).
   - Every channel's shorted noise must be within the bench limit.
   - It may reveal two modules on one CS, but it is no proof (§4.2).
   - It bypasses REF, so bring-up also measures `REF_BUF` on each module (P-07).
10. **Per base DRDY (expected only after step 8 raises `START` and `tSETTLE` elapses):**
    read 21 bytes from CS1, then CS2, then CS3. Read the base first. If an expansion's
    conversion finishes up to one clock period (0.49 µs) after the base's, it is still
    ready long before its turn (P-06 measures the skew before multi-module use).
    - Check each status word: `1100` prefix, slot code matches the CS, `GPIO2 = 1`.
    - Marker bits (`GPIO1`) must agree across modules, allowing a one-sample split at an edge.
    - Finish all reads ≥ 10 µs before the next data update.
    - If every channel of every module saturates (`±0x7FFFFF` / `0x800000`) in the same
      frame, flag a reference fault (REF electrode off, or U11 buffer, §6.5) instead of
      per-channel faults.
    - **Expansion freshness (M6 review E-03):** distinguish railed saturation from an
      unsaturated exact 18-byte repeat. Because an active ADS1299-6 has ~1 µV_pp internal
      noise (tens of LSBs at gain 24), an unsaturated exact repeat of all 18 data bytes
      flags a suspected stalled expansion (review A-07).
    - **Fault recovery (M6 reviews E2-01, E2-R2-01, §16 C-11):** once `U10.MR_N` recognizes
      a `STACK_PG` fault (with DVDD healthy), `U10` holds `Y1_OE` low for a datasheet-bounded
      12–28 ms (≥ 3 periods at 250 SPS), forcing a DRDY timeout (`> 1.5 × T_DRDY`, e.g. > 6 ms
      at 250 SPS); brief-glitch recognition across conversion phases and temperature is
      verified in P-05. Whenever a DRDY timeout or DRDY period anomaly (> ±1 % of nominal) is
      detected, end the epoch immediately, discard the frame immediately preceding the timeout
      (and any partial frame), wait 1 s after clock recovery, synchronously pulse `RESET_N`,
      re-initialize all devices together from step 3, re-run the MVDD check (step 5), and
      discard the initial `tSETTLE` frames after re-raising `START`.
11. **Protocol v3** (machine-readable contract in [hardware-a0.7/interface-a07.json](../hardware-a0.7/interface-a07.json)):
    frame = DRDY index (4) + timestamp (8) + flags (1) + 21 × N raw bytes.
    - 76 bytes for N = 3, 13 frames per 1,024-byte DATA payload.
    - HELLO reports variant A07, N and the slot map.
    - Per-frame flags: GPIO2 = 0 seen in a status word (rare, because a PG fault normally
      stops the clock first), slot mismatch, marker disagreement, stalled module. A stack
      power fault is reported as a DRDY timeout, not as a per-frame flag (review A-03).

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

M1 closed V-01 to V-06 from primary sources and kept V-07 and V-08 open. M2 added V-09 and M3 added V-10.
The answers, their evidence tags and source pages are in §15.

| ID | Item | Close by |
| --- | --- | --- |
| V-01 | ESQ-112-13-G-D and ESQ-106-13-G-D orderable; tail datum on the print; price | Samtec/DigiKey lookup before schematic |
| V-02 | P4 GPIO49 output-capable and its reset state | ESP32-P4 datasheet and Waveshare schematic |
| V-03 | TXU0304 unused-input handling for U7 A3 and B4 | TI TXU0304 datasheet |
| V-04 | C0G 1 % 430 pF 0805 (C9) stock; OPA376AIDBVR stock, its V− pin number and the capacitive-load figure that sets R96 | DigiKey/Mouser, TI SBOS406G |
| V-05 | JST XH 2-circuit hole diameter | JST eXH drawing |
| V-06 | MF-MSMF020-2 suffix, footprint, availability | Bourns/DigiKey |
| V-07 | **Pre-fabrication hold.** Confirm the exact jack and plug samples seat, retain and clear the board edge and next plug row | 11.00 mm jig, max 10.60 mm width and 12.84 mm height under the provisional envelope |
| V-08 | ESQ hand-solder process (§3.1) | Coupon on a spare bare board with the intended alloy and iron: temperature, dwell, deformation, tail alignment, retention and continuity after five mate cycles (review C-04) |
| V-09 | J11 harness keying (M2 review PM-01): post 2 plus a blocked cavity stops a 180° turn and a one-pitch shift toward pin 14. It does not stop a shift toward pin 1, or a one-row offset that puts host pin 11 (HOST_3V3) on board pin 12 (IF_EN). Inherited from A0.6, base only | Kamen: fit a shrouded 2×7 box header in the reserved courtyard (Würth WR-BHD family; verify MPN, holes and courtyard), or key the harness socket against both shifts. Decide before buying J11's mate |
| V-10 | Male-female M3 hex standoffs (§16 C-09): 12 mm body and 10 mm feet, 5.5 mm across flats, 6 mm stud, length tolerance ≤ ±0.1 mm. MPN, stock and the stud's chamfer. Also the mechanical heights not taken from a manufacturer drawing: Yageo RC chips [assume], Würth J11 and SW1 [conv] (base-only, not limiting) | Distributor lookup at checkout; incoming inspection measures one standoff and one stud (M3 added V-10) |
| P-01 | -6 frame length 21 bytes | Bench (A0.6 §A3 test) |
| P-02 | CM rejection with 1, 2, 3 modules (expected not to change with N), and with the buffer bypassed; C15 null with a ±5 pF trim range | Bench passive loop fixture |
| P-03 | **Gate.** Measure every VREFP−AVDD and both regulators OUT−IN at shutdown and restart, including base U3. Peak with uncertainty ≤ +0.25 V | [Pre-fab shutdown plan](A0_7_PREFAB_HANDOFF.md#shutdown-and-p-03) |
| P-04 | Bus edges at the farthest ADC of a three-board stack; tune the 100 Ω source resistors (review A-08) | Bench |
| P-05 | **Gate.** Check slow ramps, strict 4.75 V last-edge criterion over bounded slopes, the 20/50/200 µs and 2 ms cases, TP10 epoch termination, 2520 Y1 cold and warm restart | [Pre-fab clock plan](A0_7_PREFAB_HANDOFF.md#fast-dips-y1-and-p-04p-05) |
| P-06 | DRDY skew: timestamp every module's DRDY edge (test points) and verify saturated vs stalled-repeat detection (reviews A-07, M6 E-03) | Bench |
| P-07 | REF buffer: added noise against an unbuffered reading, oscillation on `REF_BUF`, a common-mode sweep of 0.3–4.7 V with bias off and on (offset, recovery, system CMRR — required before any matching/CMRR claim, M6 E-04), bus short to GND at the highest common mode, wideband `REF_BUF` noise and aliasing with channels loaded by 200 kΩ (review S-14), and `REF_BUF` on each module's test point at bring-up (review S-06) | Bench |
| P-08 | Power-up MISO contention: voltage across each R54 with IF_EN low and three modules | Bench |
| P-09 | **Gate.** Isolate drive first, then test missing VBAT, local U3 supply, the base pilot, required slot returns, return contacts and delayed rails | [Pre-fab missing-rail tests](A0_7_PREFAB_HANDOFF.md#path-audit-and-p-09) |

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
| C-03 | §1 decision 9, §5, §8.6, §10 | U9 `TPS3808G50DBVR` → **`TPS3702CX50DDCR`** window monitor (SOT-6): SENSE = AVDD, VDD = DVDD, SET = DVDD, UV and OV tied to `PG_LOCAL` | Reviews A-01, B-03, B-05. With SET high the window is 4.80 V / 5.20 V, ±0.9 % accuracy, hysteresis ≤ 0.8 % [DS TI SBVS251A Table 10-2, §5.5]: UV trips at 4.757–4.843 V and releases at ≤ 4.882 V, against the regulator's 4.90 V minimum; OV trips at 5.153–5.247 V and releases above 5.11 V [calc §9]. TPS3703 (±0.7 %) rejected: no orderable 5.0 V ±4 % version, WSON only [DS SBVS249B] | The 4.75 V floor now holds for a local regulator fault as well as for input brownout, and a regulator failing high stops the clock. U9 has no release delay; U10 and U12 still give 12–28 ms at power-up. The M2 pad-map check adds the DDC pinout (1 UV, 2 GND, 3 SENSE, 4 SET, 5 VDD, 6 OV) |
| C-04 | §1 decision 3, §3.1, §3.3, §3.5 | The board gap is set by **M3 × 12 mm standoffs** (12.0 mm), not by the socket body (11.05 mm); feet are M3 × 10 mm standoffs; the assembly jig stands on M3 nuts | Reviews C-01, C-02, C-09, LD-01. Resting on the socket bodies, the upper board would stand on its own fillets, and 11 mm standoffs would clamp the joints. A jig 11 mm below could not reach tails that stick out 5.76 mm. 8 mm feet would leave 2.24 mm under the tails [calc §6] | Fillets clear the socket below by 0.95 mm (keep them ≤ 0.5 mm); insertion 4.81 mm, 4.42 mm worst case (allowed 3.68–6.35). Jack clearance 3.20 mm, feet clearance 4.24 mm, the jig takes 4.0 mm of each tail. Stack heights 1.60 / 15.20 / 28.80 mm; jack pitch 13.6 mm |
| C-05 | §4.2, §4.3, §4.6, §8.2, §10 | R86 100 kΩ → **47 kΩ**; CS1–CS3 bus pull-downs 10 kΩ → **2.7 kΩ**; CS3 A-side pull-up 100 kΩ → **10 kΩ** | Reviews A-04, A-06, LD-04. With 10 µA maximum ADS1299 input current [DS p.10] and VIL 0.65 V / VIH 2.59 V at the lowest DVDD, 100 kΩ could leave an unconfigured CS at 2.3 V, and three duplicate links against 10 kΩ gave 0.76 V. The P4's 45 kΩ internal pull-down [DS ESP32-P4 p.90] against 100 kΩ left CS3 at 1.02 V, inside the TXU0304 hysteresis band [DS SCES935A p.7] | Power-up CS ≤ 0.21 V (one module) and ≤ 0.57 V (three duplicates); an unconfigured module's CS ≥ 2.76 V [calc §5]. CS3 sits at 2.70 V under A0.6 firmware. Base DVDD rises 3.7 mA while CS is high (N = 3 worst case 105.2 mA) |
| C-06 | §3.2 | One M3 hole moves **2.0 mm** off the symmetric pattern | Review C-07: with four symmetric holes a board rotated 180° could still be screwed down on a misaligned or forced mate | A rotated board cannot be fastened. M3 places the holes and its keying check adds ±2.54 mm offsets |
| C-07 | §1 decision 13, §8.5, §10 | D17 (BAT54, VREFP → AVDD) **fitted on every module** (was DNP); new DNP footprint **D19** (BAT54, AVDD → VBAT) | Reviews S-01, B-04, S-02. AVDD collapses in about 4 ms while 44 µF holds VREFP, so VREFP > AVDD + 0.3 V at every power-off [DS ADS1299 §7.1 p.7]. D17 leaks into a driven node. TI shows an OUT → IN Schottky for the TPS7A24 reverse case [DS TPS7A24 Figure 8-1] | **Deviates from the prompt's M2 DNP list** (R58, R72, R98, D17, C15): D17 is fitted and D19 joins the DNP list. C15 is fitted at first assembly with the M4 value, which the prompt allows ("unless trimmed"). P-03 confirms D17 and decides D19 |
| C-10 | §5, §8.6, §10 | U12 divider R99 121 kΩ → **127 kΩ** (`RT0805BRD07127KL`): trip 5.19–5.42 V → **5.43–5.67 V** | LD-09: prompt check 23 requires a VBAT margin > 0.2 V; C-08 left 0.07 V, and the calculator check had accepted any margin > 0. 124 kΩ gives 0.19 V. 127 kΩ is the nearest E96 value that passes [calc §9] | Margin 0.31 V. Host-sag headroom on a fresh pack falls from 0.83 to 0.58 V, so the carrier requirement tightens from ≤ 1.5 Ω to ≤ 1.1 Ω at a 0.5 A host peak (supersedes the S-09 figure). The stack stops at a pack of 6.38–6.62 V instead of 6.14–6.37 V. Value change only; footprint and copper unchanged |
| C-11 | §5, §8.6, §10, §11 | Wire `STACK_PG` into **`U10.MR_N` (pin 3)**; drive `Y1.OE` directly from **`U10.RESET_N` (pin 1)** on new base-only net `Y1_OE` with **`R101` 10 kΩ** (`RC0805FR-0710KL`, base) | M6 reviews E2-01 and E-05: U9 (`TPS3702`) releases in ~35 µs typ, so a brief local AVDD fault could restart CLK without triggering a coarse DRDY timeout. TPS3808 `MR_N` (`t_w ≥ 1 ns`, `t_pd = 150 ns` typ, `t_d = 12–28 ms` min/max over −40..125 °C [DS SBVS050N §6.6]) stretches every U9 trip into a ≥ 12 ms clock stop (≥ 3 frames at 250 SPS) and removes D18's Schottky drop from `Y1.OE` | Guaranteed ≥ 12 ms hardware clock stop on any U9 fault; `Y1_OE` low ≤ 0.40 V across −40..125 °C (+0.57 V margin); `STACK_PG` (`U10.MR_N`) sink ≤ 0.39 mA with +0.27 V cold margin at −40 °C; 1 added base-only 0805 resistor (`R101`), 4 vias (`243` total), 0 expansion changes, 0 DRC/ERC/routing violations |
| C-12 | §8.5, §10 | **D19** (BAT54, AVDD anode → VBAT cathode) changed from `DNP` to **fitted on every module (`ALL`)** | M6 review E-02: TPS7A24 specifies `VOUT ≤ VIN + 0.3 V` with no internal reverse-current limit and recommends an OUT→IN Schottky [DS TPS7A24 p.4, §8.1.4 Fig. 8-1]. Fitting D19 by default closes the fast-VBAT-collapse reverse-current path; normal reverse leakage is ≤ 2 µA into a 38 mA node, and unpowered injection (`≤ 0.213 V`) sits below BAT54 conduction | Zero copper change (footprint already routed on all boards); zero new BOM MPN; P-03 confirms both D17 and D19 fitted; flagged as an intentional deviation from the prompt's early DNP list |
| C-09 | §3.2, §3.3, §3.5 | The 12 mm board spacers and the 10 mm feet become **male-female M3 hex standoffs** (5.5 mm across flats, 6 mm stud). Each stud passes up through the board above, and the next standoff, or a nut on the base, clamps it | M3 keying check (LD-07): on a two-row 2.54 mm grid a one-pitch offset without rotation always lands 16–32 tails in contacts, so no connector placement can meet review C-07's "no tail within 1.27 mm" for those poses. With studs through the boards, every misaligned pose stops on a stud (miss 2.0–3.6 mm against a 0.4 mm catch) before the tails reach a socket: 1.19 mm nominal, 0.68 mm root-sum-square, −0.02 mm with every tolerance at its limit [calc, `check_mech_a07.py`] | Same 12.0 mm gap, heights and stack height. The hex clamps both faces of every board, so nothing may sit within 3.48 mm of a hole centre (nearest part 5.95 mm). Mechanical hardware per board: four standoffs (or feet) plus four nuts on the base; MPNs [verify] in M7 (V-10). No copper change |
| C-08 | §5, §8.3, §8.6, §10 | U12 divider R99 130 kΩ → **121 kΩ** (R100 10 kΩ): trip 5.55–5.79 V → **5.19–5.42 V** | Reviews S-09, S-10. The criterion is that every AVDD regulator is still in regulation at its real 28 mA load (`VBAT` ≥ 5.12 V); 130 kΩ left only 0.46–0.70 V for the host's radio bursts on the shared pack | Headroom 0.83–1.06 V on a fresh 7.2 V pack. Carrier requirement: pack plus wiring ≤ 1.5 Ω and host peak ≤ 0.5 A behind its own reservoir. P-05 records `VBAT` during Wi-Fi bursts |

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
| B-03 | major | **fixed** (§16 C-03, after reviews A-01 and S-03 arrived) | First accepted as "brownout only", because no fixed-threshold supervisor can trip above 4.75 V and still release under 4.90 V. The TPS3702CX50 window (4.757–4.843 V trip, ≤ 4.882 V release) can, so §8.6 and P-05 now guarantee the floor for a local regulator fault too |
| B-04 | major | **fixed** (§16 C-07, after review S-01) | D17 is fitted on every module: review S-01 showed the crossing happens at every power-off. P-03 stays a gate and confirms it with D17 fitted |
| B-05 | major | **fixed** (scope; fail-high detection by §16 C-03), damage case carried | §8.4 states the model's scope. U9's OV output now stops the clock when a regulator fails high (5.153–5.247 V). Damage from a fast shorted pass element is not prevented: carried to the pending whole-system fault review. §8.1 cites the −2.1 V recommended AVDD − DVDD limit, and P-09 tests a module with VBAT open and DVDD live |
| B-06 | major | **fixed** | §7 says DC gain is not stability, and bias stays off until dummy-body tests pass at each stack height. The R58 option now lists the expansion settings (CONFIG3 0xE8, BIAS_SENSP = BIAS_SENSN = 0x3F) per TI Figure 39 [DS p.34]; §11 step 7 matches |
| B-07 | minor | **rejected** (bus case), R96 rating fixed | Every J19 neighbour of `REF_BUF` is GND. OPA376 limits its own output current (about +30/−50 mA typical) [DS p.9] and allows a continuous output short to ground [DS p.6], so 47 mA is never delivered. R96 is now a 1206 part rated ≥ 0.25 W, so it survives even an unlimited 47 mA (0.22 W). P-07 keeps the short test |
| B-08 | minor | **fixed** | The DC offset is now "about 20 µV, an estimate", adding the OPA376 bias current and naming the uncounted BAV199 leakage [calc §1c]. The noise figures are labelled estimates |
| B-09 | minor | **fixed** | §8.3 names `MF-MSMF020/33X-2` with its 33 V, 5.0 Ω ratings and soldering note. The low-battery pack figures are recomputed with R1max 5.0 Ω [calc §9] |

### 17.2 Lead-session findings

| ID | Sev. | Disposition | What changed or why |
| --- | --- | --- | --- |
| LD-02 | minor | **fixed** | Bourns says MF-MSMF parts should not be hand-soldered [DS p.13]. §8.3 and V-06 say to solder F1 with hot air or a hotplate; the M7 assembly notes carry it |
| LD-01 | major | **fixed** (§16 C-04) | Same finding as review C-02, found independently. M3 × 12 mm standoffs now set the gap, with 0.95 mm fillet clearance and an insertion check [calc §6] |
| LD-03 | minor | **accepted**, carried to V-08 | The catalog says glass-filled polyester and the print says LCP. The insulator decides how the socket survives hand soldering, so the V-08 coupon test qualifies the process on a spare bare board before the first real assembly |
| LD-04 | major | **fixed** (§16 C-05) | Found while answering review A-04: with the ADS1299's 10 µA maximum input current, R86 100 kΩ could leave an unconfigured module's CS at 2.3 V, neither high nor low. R86 is now 47 kΩ (≥ 2.76 V) [calc §5] |

### 17.3 Review (a), stack bus (GitHub Copilot)

| ID | Sev. | Disposition | What changed or why |
| --- | --- | --- | --- |
| A-01 | blocker → **major** | **fixed** (§16 C-03) | Re-graded with evidence: AVDD between 4.58 and 4.75 V is below the recommended range but inside the 5.5 V absolute maximum [DS §7.1], so it degrades accuracy, damages nothing and is not unsafe. Fixed anyway: the TPS3702CX50 trips at 4.757 V or above. The remaining 19 µs response (about 27 mV of a fast fall) is covered by discarding the frame before every DRDY timeout (§8.6, §11 step 10) |
| A-02 | major | **rejected** | DAISY_EN only chooses what DOUT shifts after the device's own frame [DS §9.4.4.2 p.36, Table 13 p.46]. Cascaded mode is set by the wiring [DS §10.1.4.1 p.64]. The host reads exactly 21 bytes and raises CS, so CONFIG1 0x96 is correct. §4.1 and §11 step 6 now say so |
| A-03 | major | **fixed** | §5 says the ADCs cannot decode commands without CLK (4 tCLK [DS p.12]), so a stopped stack gives no telemetry. §11 step 2 reports "stack power not good" and the PG test points locate the module; step 11 drops the per-frame PG mask |
| A-04 | major | **fixed** (§16 C-05) | CS pull-downs 2.7 kΩ and R86 47 kΩ hold CS ≤ 0.57 V even with three duplicate links [calc §5]. §4.2 no longer claims firmware detects two modules on one CS; the unpowered continuity check (§3.5 step 4) is the control |
| A-05 | major | **rejected** (damage), measurement kept | 2.2 mA through the 1 kΩ + 1 kΩ path is below the ±10 mA continuous current any non-supply pin may carry [DS §7.1 p.7], so contention cannot damage a part. P-08 still measures it |
| A-06 | major | **fixed** (§16 C-05) | CS3's A-side pull-up is 10 kΩ, so CS3 reads 2.70 V against the P4's 45 kΩ pull-down. Firmware treats ID 0x1D with slot 00 as ambiguous and stops (§4.6, §11 step 3) |
| A-07 | minor | **fixed** (flag), limit accepted | J11 has no free pin for the expansions' DRDY. Firmware flags a module whose 18 data bytes repeat exactly (§4.5, §11 step 10). P-06 timestamps every module's DRDY edge |
| A-08 | minor | **accepted**, carried to P-04 | 100 Ω is a start value; P-04 tunes it from captures at the farthest ADC of a three-board stack (§4.4) |
| A-09 | minor | **accepted**, carried to M7 | The A0.6 J11 documents are protected paths. M7 writes `interface-a07.json` with the reversed pin 14; §4.6 says so |

### 17.4 Review (c), mechanics and manufacturing (GitHub Copilot)

Review (c) numbers its findings C-01 to C-09. They are written "review C-0x" here to keep
them apart from the §16 change IDs.

| ID | Sev. | Disposition | What changed or why |
| --- | --- | --- | --- |
| review C-01 | major | **fixed** (§16 C-04) | The jig board stands on M3 nuts (2.4 mm) and takes 4.0 mm of each 5.76 mm tail (§3.5 step 2) [calc §6] |
| review C-02 | major | **fixed** (§16 C-04) | M3 × 12 mm standoffs are the only spacing datum; fillets ≤ 0.5 mm clear the socket below by 0.95 mm; insertion 4.81 mm, 4.42 mm worst case (§3.3) |
| review C-03 | major | **fixed** (rule), check in M3 | §3.3 now requires a footprint-by-footprint XY table against everything of the board above, THT ends and fillets included, with tolerances and 0.5 mm margin. M3 builds and checks it |
| review C-04 | major | **fixed** as the review asks (gate and criteria); the coupon itself is V-08 | V-08 now lists the coupon's acceptance criteria (alloy, iron temperature and dwell, deformation, tail alignment, retention and continuity after five mate cycles), and §3.1 blocks the first real assembly until it passes. The coupon needs parts, so it stays open and is on the "Before I order" list |
| review C-05 | major | **fixed** | §3.5 step 1: F1 by hot air or hotplate only, never an iron [DS Bourns MF-MSMF p.13] |
| review C-06 | major | **fixed** as the review asks (gate and test); the measurement itself is V-07 | Vertical clearance is now 4.0 mm (13.6 mm pitch). V-07 now requires the plug's grip and length and a two-adjacent-plug test at 10 mm pitch with margin, and M3 cannot pass without it. It needs Kamen's calipers on a real lead |
| review C-07 | major | **fixed** (§16 C-06) | One M3 hole is offset 2.0 mm; the keying check adds ±2.54 mm offsets; §3.2 forbids pulling a stack together with screws |
| review C-08 | major | **fixed** | §3.5 step 4: a per-board FIT/DNP sheet signed ref by ref, plus an unpowered CS and strap continuity check before stacking. The M7 assembly notes carry it |
| review C-09 | minor | **fixed** (§16 C-04) | Feet are M3 × 10 mm standoffs, leaving 4.24 mm under the tails (§3.3) |

### 17.5 Review (b2), analog second opinion (Claude Sonnet 5.5)

| ID | Sev. | Disposition | What changed or why |
| --- | --- | --- | --- |
| S-01 | major | **fixed** (§16 C-07) | D17 is fitted on every module (§8.5). Its leakage flows into the driven VREFP node. P-03 confirms it with D17 fitted |
| S-02 | minor | **fixed** (§16 C-07) | DNP footprint D19 (BAT54, AVDD → VBAT) per module, following TPS7A24 Figure 8-1. P-03 records VBAT, every AVDD and DVDD, then decides D19 |
| S-03 | minor | **fixed** | Calculator §1a now adds R96's term, the second-order term (−85 dB), OPA376 CMRR (76 dB minimum, not 120 dB) and the ADC input impedance (−77 dB); untrimmable in-phase terms total ≤ −69 dB. §6.3 rows match |
| S-04 | minor | **accepted** | OPA376 stays: no auto-zero switching to alias, and §6.4 notes the ADC's own common-mode window is narrower than the buffer's. OPA388 stays the alternate; P-07 decides |
| S-05 | minor | **fixed** | C15 is fitted at first assembly with the value M4 computes from the routed stray, then nulled with a ±5 pF trim range (§6.2, P-02) |
| S-06 | minor | **fixed** | §6.5 lists base AVDD dead, U11 or R98 fitted on an expansion, C90 shorted, R97 open and U9 left off. Bring-up measures `REF_BUF` on each module because the self-test bypasses REF (§11 step 9, P-07) |
| S-07 | minor | **fixed** | §6.5 no longer claims lead-off can measure the REF electrode through the buffer |
| S-08 | minor | **fixed** | §7: R58 is all or none, about 1.8 kHz loop bandwidth at n = 12 and 0.6 kHz at n = 36; sweep on the bench first |
| S-09 | major | **fixed** (§16 C-08; values superseded in M3 by C-10: 127 kΩ, headroom 0.58–0.82 V, carrier ≤ 1.1 Ω) | U12 retuned to 121 kΩ: headroom 0.83–1.06 V for host-induced sag; carrier requirement ≤ 1.5 Ω and ≤ 0.5 A peak (§8.6); P-05 adds Wi-Fi bursts |
| S-10 | minor | **fixed** (§16 C-08) | The U12 criterion is now "every regulator in regulation at 28 mA" (`VBAT` ≥ 5.12 V). The detection delay at power-down is covered by U9's own floor (§8.6) |
| S-11 | minor | **fixed** | §8.3 gives the derating at 50, 60, 70 and 85 °C, limits the rated ambient at F1 to 50 °C and fixes the stale percentages; P-05 measures F1's temperature |
| S-12 | minor | **fixed**, check in M2 | §8.4 adds the combined live case (0.17 V) and names the ADC input rating as its limit; `check_contact_faults_a07.py` includes it |
| S-13 | minor | **fixed** | A dead AVDD with live DVDD is caught by U9's undervoltage output (§8.1); §6.5 adds power-up skew |
| S-14 | minor | **accepted**, carried to P-07 | P-07 adds wideband `REF_BUF` noise and aliasing with the channels loaded |

## 18. M3 lead-session findings

Found while writing the M3 mechanics check. They were held back from the M3 preview review
brief.

| ID | Sev. | Disposition | What changed or why |
| --- | --- | --- | --- |
| LD-05 | major | **fixed** (§3.5 step 2) | A jig board 2.4 mm under the board being built leaves no room for an iron at the bottom-side joints. The spare board is now a gauge: fitted before tacking, between tacking and soldering, and after soldering, never during |
| LD-06 | minor | **fixed** (§3.3, calculator §6 wording) | "Board −0.16 mm" in the insertion line meant a 0.16 mm *thicker* board, which shortens the protrusion. The Samtec print's own tolerances (±0.25 mm on body and overall length) give a wider worst case than the M1 assumption: insertion 3.80–5.82 mm, fillet room 0.60 mm, both still inside the limits |
| LD-07 | major | **fixed** (§16 C-09) | Review C-07's rule ("no tail within 1.27 mm of a contact unless correctly placed") cannot hold for an unrotated one-pitch offset with any two-row connector. Rotated poses meet it (44.8 mm). Offsets are now stopped by male-female standoffs, and the check proves every misaligned pose is blocked |
| LD-09 | major | **fixed** (§16 C-10) | Prompt check 23 requires a VBAT margin > 0.2 V. After C-08 the margin was 0.07 V, and `check_calcs_a07.py` accepted any margin > 0, so the M1 and M2 gate records reported check 23 as passing when its threshold was not enforced. The check now enforces > 0.2 V, with a mutation at 124 kΩ (0.19 V); R99 is 127 kΩ (0.31 V) |
| LD-08 | minor | **fixed** | R54 sat 2.996 mm from U1 DOUT against the 3.0 mm limit; moved 0.5 mm closer (now 2.44 mm) |

## 19. M6 final reviews and dispositions

Three independent read-only reviews inspected the M5 gate commit `923c05cf8d879333c5e0322730ce8f4558ea761b`
(GitHub Copilot electrical `E`, Codex `gpt-6.1-terra` electrical second opinion `E2`, and GitHub
Copilot layout/mechanics/fabrication `L`). Their verbatim reports and full dispositions are in
[docs/reviews/a0.7-m6-923c05c/README.md](reviews/a0.7-m6-923c05c/README.md). Summary:

- **E (Copilot electrical):** `E-01` (blocker) **fixed** (`interface-a07.json` + `check_interface_a07.py` + mutations); `E-02` (major) **fixed** (`C-12`, D19 fitted on all modules); `E-03` (major) **fixed** (contract + saturation vs stall distinction + bring-up test-signal check + P-06 gate; J11 hardware constraint recorded); `E-04` (major) **fixed** (all matching/CMRR claims qualified as `[calc]` estimates inside OPA376 `VCM < 3.7 V`, pending P-02/P-07); `E-05` (minor) **fixed** (`C-11` + cold-temperature calculator check).
- **E2 (Codex electrical second opinion):** `E2-01` (major) **fixed** (`C-11` `STACK_PG → U10.MR_N` 12–28 ms hardware stretcher + recovery rules + P-05 glitch test); `E2-02` (major) **fixed** (§11 startup uses register readback + anchored reset before `START`/DRDY); `E2-03` (major) **fixed** (§4.2/§5 explicit strap & MARK power-up scope with TI §7.1/§7.3 evidence + P-05/P-09 verification); `E2-04` (major) **fixed** (fault set and exclusions stated beside `< 0.25 V` bound); `E2-05` (major) **fixed** (R72 fallback restricted to bench-only debug); `E2-06` (minor) **fixed** (stale VBAT numbers at lines 563 and 848 updated to C-10).
- **L (Copilot layout, mechanics & fab):** `F-01` (blocker) **fixed** (`fabrication_verdict: NO-GO` + `open_release_gates: ["V-07"]` in `checks-a07.json`, `manifest.json`, runner stdout, and `--release` blocking mode + mutation); `F-02` (major) **fixed** (In1.Cu continuity & bus-corridor check + `copper-in1-split` mutation); `F-03` (major) **fixed** (full drill/slot distribution + fresh PCB-to-CAM export comparison + mutations); `F-04` (minor) **fixed** (`check_cam_via_mask_a07.py` tightened to full conservative 0.30 mm radius); `F-05` (major) **fixed** (V-08 coupon prerequisite in `Polarity-notes.txt` and `Assembly-top.pdf` + mutation); `F-06` (minor) **fixed** (`docs/A0_7_ROUTING.md` refreshed from current `routing-a07.json`).
- **Lead finding `LD-10`:** **fixed** (`Polarity-notes.txt` had swapped `D17`/`D19` and stale `D15`/`F1` notes; corrected from netlist and asserted in `check_fab_a07.py`).

### 19.1 Focused M6 re-reviews of `7dcfbbe` (`E-R2`, `E2-R2`, `L-R2`)

Three independent read-only re-reviews verified the M6 fixes at commit `7dcfbbe00c79a953cd97bbf8e661721425a9f4f1`
([docs/reviews/a0.7-m6-7dcfbbe/README.md](reviews/a0.7-m6-7dcfbbe/README.md)):

- **Caught and fixed:** `R-01` / `E2-R2-04` / `L-R2-01` (major: stale `"D19 DNP"` PCB silkscreen and pre-`C-11`/`C-12` schematic/tool text — removed from PCB silkscreen, `design-a07.json`, `place_a07.py`, `derive_data_a07.py`, regenerated schematics & fab package, and guarded in `check_silk_a07.py`); `L-R2-02` (major: 6 M6 mutations had not been saved to `mutations-a07.json` after an earlier script abort — all 7 M6 mutations re-run and recorded in `mutations-a07.json` and `checks-a07.json`); `E2-R2-01` (major: distinguished datasheet min/max `U10 t_d = 12–28 ms` from typical `U9`/`U10` MR recognition); `E2-R2-03` (major: removed preliminary reset before confirmed clock and anchored VCAP1 + `tPOR` settling to confirmed clock/rails); `R-02` (minor: documented D19 AVDD→VBAT unpowered back-feed scope and added to P-03/P-09); `R-03` (minor: labeled −40 °C `MR_N` margin as an assumed estimate pending P-05).
- **Accepted design trade-off (`E2-R2-02`):** fitted `R83`/`R84` slot straps and open-J17 `MARK` track `DVDD` during ramp (within ADS1299 §7.1/§7.3 bounds and matching TI E2E / SLAU443 pull-up practice, while deviating from a literal reading of §11.1 Fig. 76 when `DVDD` precedes `AVDD`); kept as an explicit bench-verified trade-off (P-05/P-09) rather than redesigning the stack bus.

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
| 24 | VREFP | 7 | `VREFP` | local VREFP decoupling; D17 BAT54 to AVDD, fitted (§16 C-07) |
| 25 | VREFN | 7 | `GND` | VREFN |
| 26 | VCAP4 | 7 | `VCAP4` | same on every module |
| 27 | NC | 6 | no connection | same on every module |
| 28 | VCAP1 | 7 | `VCAP1` | same on every module |
| 29 | NC | 6 | no connection | same on every module |
| 30 | VCAP2 | 7 | `VCAP2` | same on every module |
| 31 | RESV1 | 6 | `GND` | RESV1 to DGND (p.6) |
| 32 | AVSS | 6 | `GND` | same on every module |
| 33 | DGND | 6 | `GND` | same on every module |
| 34 | DIN | 6 | `ADC_MOSI` | U14 channel 1 from J18.17 |
| 35 | /PWDN | 7 | `ADC_PWDN_N` | U14 channel 2 from J18.11 |
| 36 | /RESET | 6 | `ADC_RESET_N` | U14 channel 3 from J18.10 |
| 37 | CLK | 6 | `ADC_CLK` | U14 channel 4 from J18.23 |
| 38 | START | 7 | `ADC_START` | U14 channel 5 from J18.9 |
| 39 | /CS | 6 | `ADC_CS_N` | U14 channel 6 from the slot CS link, R86 local pull-up |
| 40 | SCLK | 6 | `ADC_SCLK` | U14 channel 7 from J18.20 |
| 41 | DAISY_IN | 6 | `GND` | DAISY_IN to DGND |
| 42 | GPIO1 | 6 | `GPIO1_MARK` | R76 from U14 channel 8, R37 to GND |
| 43 | DOUT | 6 | `ADS_DOUT` | U15 drives R54 1 k to J18.16 when local CS is low |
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
