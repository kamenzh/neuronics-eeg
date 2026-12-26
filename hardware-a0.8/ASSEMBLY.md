# Building the A0.8 RC3.1 boards

**No board of this design has been built and tested yet. Nothing here is built or measured. All expected values are calculated. Electrodes stay off people and animals.**

**In one minute.** Build the base first and test it alone. Then build the expansion. Join the two last. Solder in six stages and measure after each one. The power section comes first, because a wrong voltage would destroy everything fitted later. `U1` comes late, because it costs more than all other chips together. Power is applied only in the tests of [BENCH.md](BENCH.md).

**Is it the right board?** The print still says `NEURONIC A0.8 RC3`. You know an RC3.1 board by the extra place **`C120` right above `R157`**, near `U23`. Without it, it is an old RC3 board: do not build it.

## 1. What you build

| | Base | Expansion |
| --- | --- | --- |
| Place in the stack | top | below |
| Fitted parts | 219 | 148 |
| Slot name in the files | `SLOT1`. The base used alone (`SOLO`) is the same build | `SLOT2` |
| Tick on the board | BASE, TOP OF STACK | EXPANSION, BELOW |

One stack has 367 fitted parts with 76 part numbers. Both boards use the same bare board. Order five: two to build, one as a pin gauge, two for practice.

**Never fit `J17`, `R58`, `R72`, `R98` and `R113`, on any board.** `J17` has the same connector as the supply input `J12`. If it stays empty, the supply plug fits in only one place.

## 2. Files to have on the table

| File | Use |
| --- | --- |
| [Build-sheets.pdf](assembly/Build-sheets.pdf) | Print it. One map per stage and board, with the parts of that stage in colour |
| [stages-a08-base.csv](assembly/stages-a08-base.csv), [stages-a08-expansion.csv](assembly/stages-a08-expansion.csv) | Every part in soldering order, with value, order code, marking and position |
| [readings-a08.csv](assembly/readings-a08.csv) | Every meter check with its limits |
| [resistors-a08.csv](assembly/resistors-a08.csv) | What each resistor reads on the board. Some read low because of parts beside them |
| [Location-reference.pdf](validation/Location-reference.pdf) | Finds any part by name |
| [Assembly-per-slot.pdf](validation/Assembly-per-slot.pdf) | Fitted and empty places of each board |
| [Part list](bom/bom-a08-purchasing.csv) | Every part number on the boards, with the quantity per board and per stack. Spares: section 11 |
| [Extras list](bom/extras-a08.csv) | Spacers, cables, carrier parts and test parts. They are not in the board BOM |

## 3. Order of work

| Step | Base | Expansion |
| --- | --- | --- |
| 1 | Stages 0 and 1, then [Test A](BENCH.md#test-a-power-section-before-u1) | |
| 2 | Stages 2 and 3, then [Test B](BENCH.md#test-b-base-logic-and-clock-before-u1) | |
| 3 | Stages 4, 5 and 6, then [Test C](BENCH.md#test-c-base-alone-with-the-controller) and the first run of [Test G](BENCH.md#test-g-noise-wi-fi-and-bias) | |
| 4 | | Stages 0 and 1, then Test A |
| 5 | | Stages 2 to 6. **No power in between** |
| 6 | | [Test D](BENCH.md#test-d-expansion-alone) with the J18 test plug |
| 7 | Join both boards, then [Test E](BENCH.md#test-e-stack), [Test F](BENCH.md#test-f-protection-p-03-p-05-p-09) and the second run of Test G | |

A board that fails a test goes no further until the cause is found.

Build and check the [carrier and the cables](harness/HARNESS.md) before Test C. From part C3 on, the tests need the [firmware](../firmware/neuronic_s3/README.md). It has never run on real hardware. Without it the work stops after part C2 of the base.

## 4. Rules at the table

- Power off and all cables off whenever you solder, plug or stack.
- One bag of capacitors on the table at a time. Ceramic capacitors carry no marking. Measure one piece from every strip.
- One resistor value at a time. Measure it on the board and compare with the list. Keep the bags 0603 120 ohm, 0603 82 ohm and 0805 82 ohm apart.
- The limits treat chips and diodes as open. If a resistance reads too low, swap the red and the black lead. The higher reading counts.
- After soldering, cut every lead and pin to 1.5 mm or less below the board. The step tells you which ones. Two exceptions: the jacks stay as they are, and `J18` and `J19` are never cut.
- Leave `U1` in its closed bag until stage 4. Wear a wrist strap when you handle chips.
- Practise first: one spare `Y1` with paste and hot air, two small chips, ten 0603 and 0805 parts, one cheap 64-pin dummy with 0.5 mm pitch, and one spare long socket strip.
- Clean off flux after every stage. Around `U23`, `C119`, `C120` and `R166` this matters most: a film of about 10 Mohm there already weakens the switch.

## 5. The stages

Parts per stage: base 34, 36, 124, 1, 12, 12. Expansion 29, 34, 64, 1, 12, 8.

### Stage 0: bare boards

1. Lay all five boards on a glass plate. Take the two flattest ones for the build. Only about 0.5 mm of total error is allowed at the sockets.
2. Measure `TP5`, `TP6`, `TP20` and `SW1` pin 2 against `TP1`. All must read open, above 1 Mohm. `TP5` to `TP6` and `TP20` to `SW1` pin 2 must be open too.
3. Try these parts in the holes, **without force**: all four sockets, `J11`, `J12`, `F1`, one jack, the spacers. If a long socket needs force, stop. That is the open question V-08.
4. Tick the build box on the board. Fill one labelled box of parts per board.

### Stage 1: power section, top side

1. Solder `C117` and `C120` first and measure each alone, because the resistors beside them can falsify the reading. Then solder the other small parts around `U23`: `R155` to `R158`, `R166`, `C118`, `C119`. Leave `U23` off. **`C120` is 4.7 nF and `C119` is 47 nF.** They look the same. Measure both on the table too, one after the other.
2. **Measure on the empty pads of `U23`.** This is the most important check of the build. Without `C119`, `C120` or `R166`, or with `C119` and `C120` exchanged, the board still seems to run, but the protection of `U1` is weaker or gone.

| Between the empty pads | Must read | Proves |
| --- | --- | --- |
| 4 and 1, capacitance, **before the resistors** | 0.85 to 1.15 uF | `C117` = 1 uF |
| 3 and 6, capacitance, **before the resistors** | 4.0 to 5.4 nF | `C120` = 4.7 nF, not 47 nF |
| 3 and 4 | 45.97 to 48.04 kohm | `R155` = 47 k |
| 3 and 1 | 14.11 to 14.49 kohm | `R156` = 14.3 k, not swapped with `R155` |
| 3 and 6 | 97.8 to 102.2 kohm | `R157` = 100 k |
| 7 and 8 | 93.2 to 97.4 kohm | `R158` = 95.3 k, not 95.3 ohm |
| 2 and 1, resistance | 2.35 to 2.45 Mohm, wait until it is steady | `R166` = 2.4 M |
| 2 and 1, capacitance | 40 to 54 nF | `C119` = 47 nF |
| 5 and 8, capacitance | 187 to 253 nF | `C118` = 220 nF |

3. Solder `U23`, marked `25921A`. The type `25921L` is wrong: it does not switch on again by itself.
4. Solder the regulators and their parts, then the ground pins `TP1` and `TP16`. Cut their tails. `R51` belongs only to the base. `R109` is on both boards.
5. Base only: `D10`, `SW1`, `J12`, and last the tall fuse `F1`. Cut the leads of the last three.
6. Expansion only: solder the single pin of the extras list into the **lower** hole of `SW1`. That is pin 2, with the round pad, right above the print POWER SW. The build sheet shows it with a red circle. Cut its tail to 1.5 mm. It is the plus contact for Tests A and D. It may stay: in the stack it stands below the same contact of the base, with the same clearance as `TP1`.
7. Clean, then take all readings marked 1.5 in the list. Continue with **Test A**.

### Stage 2: whole underside

1. Put the board on legs: four 12 mm spacers with the 10 mm feet, on the top side. That gives 22 mm and clears `F1`.
2. Chips first, `U13` before all others, then capacitors, then resistors.
3. Look at every pin 1 mark. `U13` has pin 1 at the **lower right**.

### Stage 3: rest of the top, clear of `U1`

1. Base only: `Y1` first. It has no leads. Put a little solder paste on the four pads, place it with the dot at the filled triangle at the lower left, and heat it with hot air. Touch the four long pad ends with the iron afterwards.
2. The six 0603 resistors, one value at a time.
3. Chips, transistors, diodes, capacitors, resistors, in the order of the list.
4. `C24` last. Its band is **plus** and belongs at the `+`. Take a photo of it. A reversed one is destroyed at power-on.
5. Take the readings marked 3.7. Base: continue with **Test B**. Expansion: go on to stage 4 without power.

### Stage 4: `U1`

1. Put flux on all pads. The dot goes to the triangle at the upper left.
2. Solder one pin at two opposite corners. Check all four sides with a magnifier. Correct it now, not later.
3. Solder the four sides. Remove bridges with braid and flux. Clean and look again.
4. **No power yet.** The capacitors of `U1` are still missing.

### Stage 5: parts beside `U1`

1. The small capacitors and `R97`. Then exactly one link: `R80` on the base or `R81` on the expansion. `C29` last, because it is tall.
2. Take the readings marked 5.3. A value far below the limit means a bridge at `U1`.

### Stage 6: jacks, connectors and sockets

1. **Jacks.** Clamp a steel ruler across all front faces. Solder one tab per jack, check that they stand straight, then solder the rest. The two side tabs of every jack must read open to everything.
2. **`J11`, base only.** Pull pin 2 out of the connector first. The notch faces left, at the printed notch. Then solder the pin `TP10`. Cut the tails of both.
3. **Sockets of the base, long tails:**
   1. Put `J18` and `J19` in from the top and turn the board over.
   2. Solder one pin at each end of each socket. The socket must lie flat. If not, melt the joint again while you press.
   3. Slide the spare bare board over all 36 pins. It must glide without force. Bend single pins gently until it does. Take it off again.
   4. Solder the other pins, changing ends, about 350 degrees C and 3 seconds each. Keep solder and flux off the outer 6 mm of the pins. Never cut them.
   5. Slide the bare board over once more.
4. **Sockets of the expansion, short tails.** Wait until the base has passed Test C.
   1. Solder one pin at each end of each socket.
   2. Put the finished base on top with steps 1 to 7 of section 7. Both boards without power and without cables. Do not go on to Test E.
   3. Turn the stack over onto soft foam, so that the fuse and the jacks do not carry the weight.
   4. Melt the four joints again, one after another, so that the sockets can settle on the pins they will meet. Then solder the other pins.
   5. Separate the boards as at the end of section 7. The expansion is tested alone first. Clean the joints.
5. Take the readings marked 6.3. Base: continue with **Test C**. Expansion: continue with **Test D**.

## 6. The base alone

The base starts only if it sees an expansion or a wire in its place.

1. Screw the four 12 mm spacers under the base as feet, stud up, nut on top. The long pins then end 3.1 mm above the table. Use an insulating mat with nothing metallic on it.
2. Take one jumper wire with 0.64 mm pins. Put it into **`J18` hole 5 and hole 8**. Hole 1 is at the left end, in the upper row. Count the upper row 1, 3, **5** and the lower row 2, 4, 6, **8**. So the wire goes from the third upper hole to the fourth lower hole. The board prints 2 and 8 below the lower row. Holes 1 and 2 carry the 8 to 9 V supply.
3. Take the four readings marked `wire`. The socket is occupied from above, so turn the board over and measure at the long pins of `J18` on the underside. Seen from there the row is mirrored: hole 1 is at the **right** end. They prove that the wire is in the right holes and does not touch the supply.
4. **Take the wire out before you stack the boards.** If you forget it, the expansion does not start and `RUN OK` stays low.

## 7. Joining the stack

1. Power off, all cables off, wire out of `J18`.
2. Expansion: put the 10 mm feet below and the 12 mm spacers on top, studs up. Hand tight.
3. Slide the spare bare board over the 36 pins of the base once more. It must glide.
4. Lower the base straight down. All four studs must be in the holes before a pin touches a socket. Look along both rows and check every pin.
5. **Do not press the stack against the table.** The lower board would bend and its capacitors can crack. Put a rubber eraser under the socket of the expansion. Squeeze `J18` between thumbs and fingers, a few millimetres at one end, then at the other. Do the same at `J19`. Stop if one place feels hard: a pin may be bent.
6. Put on washers and nuts, hand tight, with an open 5.5 mm spanner. The nuts only hold. They must not pull the boards together.
7. Measure the gap between the boards beside both ends of `J18` and `J19`. A caliper must read **11.46 to 12.34 mm** at all four places. This range already allows for one socket that stands up to 0.3 mm off its board. Outside it: separate the boards and look for a crooked socket, a bent board or a wrong spacer. Never pull the gap right with the nuts.
8. Take the two readings marked `stack`. Continue with **Test E**.

To separate: power off, cables off, nuts off. Lift beside `J18` and `J19` in turns, about 1 mm at a time.

## 8. Supply lead and links

**Lead for `J12`.** No crimping tool is needed. Take two ready-made JST leads and cut the contact off one end of each. Push the red one into cavity 1 of the `XHP-2` plug and the black one into cavity 2. Fit 4 mm plugs at the other ends. If both wires are black, put red sleeve on plus at both ends. Each wire must read below 1 ohm, and the two must be open to each other. Label it `EEG 8.5 V` at both ends.

**`SW1`** is a two-pin link with a shunt, not a switch. Move the shunt only with the supply off. Never put a toggle switch there. In place of the shunt you can put an ammeter. The listed shunt is open at the top, so a meter tip reaches the pins.

**`J17`** stays empty.

## 9. Which way round

Hold the board with the text upright. The jacks are then on the left of the top side and on the right of the underside.

| Part | Mark on the part | Place on the board |
| --- | --- | --- |
| `U1`, `U9`, `U10`, `U23` on top. `U14`, `U17`, `U21` underneath | dot | triangle, upper left |
| **`U4`, `U5`, `U7` on top. `U13` underneath** | dot | triangle, **lower right** |
| `Y1` | dot, sometimes only on the side | filled triangle, lower left |
| `C24` | band = **plus** | `+` |
| `D10`, `D19` to `D22` | bar | closed end of the outline |

All other chips and transistors have a different number of pins on each side and fit only one way.

These parts have the same case and can be mixed up:

| Case | Marking |
| --- | --- |
| Three pins | `U18` `330A`. `U19` `R33A`. BAV199 `JY` and one letter. BAT54 `L4` and one letter. `Q1` and `Q2`: no marking is known, so take them straight from their bag |
| Five pins | `U2` (5 V) `1XGF`. `U3` (3.3 V) `1XHF`. `U8`, `U22` and `U24` `C17` and one character. `U11` `14KV`. `U15` `H25R`. `U16` `3VHF`, or `C04` and one character |
| Six pins | `U9` `ZASO`. `U10` `AVW`. `U21` `C97` and one character |
| 14 pins | `U4` and `U5` `TXU0304`. `U7` `TXU0204` |

The markings come from the makers' lists. If your part shows something else, look it up before you solder it.

## 10. Where to measure

Positions are in mm, as in KiCad and in the Location reference. Left, right, upper and lower are meant as you see that side with the text upright.

| Signal | Point | Position | Side |
| --- | --- | --- | --- |
| Ground for clips | pins `TP1`, `TP16` | (142.0, 119.0), (120.4, 86.0) | top |
| Ground for a probe tip | pad `TP21` | (126.6, 64.0) | top |
| Supply `VBAT` | `SW1` pin 2 | (104.0, 70.54) | both |
| Switched supply, print `VSW` | `TP20` | (126.6, 60.85) | top |
| U2 input, U3 input | `C20`, `C22`, lower pad | (106.0, 78.95), (124.0, 78.95) | top |
| AVDD, print `5V0` | `TP5` | (142.0, 128.9) | top |
| DVDD, print `3V3` | `TP6` | (142.0, 132.2) | top |
| Rails good, print `PG` | `TP8` | (142.0, 135.5) | top |
| Board ready, print `MOD` | `TP9` | (142.0, 138.8) | top |
| Ready signal to the controller, print `RUN OK` | pin `TP10`, base | (142.0, 86.2) | top |
| Main clock, print `CLK` | `TP2` | (142.0, 122.3) | top |
| Data ready, print `DRDY` | `TP3` | (142.0, 125.6) | top |
| 1.25 V reference | `C106` pad 1, left pad | (102.94, 125.58) | underside |
| Clock at `U1`, print `MCLK`, `ADC CLK` | `TP18`, `TP11` | (114.1, 92.5), (103.9, 110.35) | top, underside |
| SPI clock at `U1`, print `SCLK` | `TP17`, `R123` lower pad | (113.1, 89.6), (103.6, 91.61) | top, underside |
| VCAP1 | `C24` pad 1, plus end | (104.0, 111.16) | top |
| VREFP | `C42` pad 1, left pad | (97.53, 116.2) | top |
| Ramp capacitor of `U23` | `C119` pad 1, right pad | (111.45, 58.9) | top |
| Switch-on voltage of `U23`, for the hold time | `R157` pad 1, left pad. The same net: `C120` pad 1, left pad | (115.09, 56.3), (115.05, 53.9) | top |
| SPI clock behind the two drivers | `R153` pad 1, `R144` pad 1, right pads | (131.91, 93.15), (117.08, 109.69) | top, underside |
| Buffered reference, print `REF BUF` | `TP7` | (98.5, 147.0) | top |
| BIAS output, base only | `R20` pad 1, left pad | (92.09, 89.0) | top |
| Fast monitors, 5 V and 3.3 V | `R103`, `R128` | (94.7, 118.8), (100.47, 115.1) | underside |
| Partner signal, for Test B | `R107`, empty on the base | (107.5, 116.9) | top |

- In the stack you can reach the whole top of the base. On the expansion use only `TP1`, `TP2`, `TP3`, `TP5`, `TP6`, `TP8` and `TP9` at the right edge and `TP7` at the lower edge. Never reach between the boards.
- **Never touch `VBAT` with a probe while the board is on and `U1` is fitted.** A slip can short it.
- An ordinary 10:1 probe on `TP17`, `TP18`, `TP11`, `R123`, `R153` or `R144` can cause false clocks. It shows only whether a clock is there.
- Touch VCAP1 and VREFP with the probe tip only. Do not solder wires there.

## 11. Spares

The quantities of one stack are in the [part list](bom/bom-a08-purchasing.csv), the [parts page of the guide](../build/02-parts.md) adds the spares. The important spares: two more `Y1`, one more of every other chip except `U1`, one more of each socket, long and short, and five more of every 0603 value. A spare `U1` is worth having if you can afford it: it is the most expensive part. If one is damaged and you have no spare, one base alone still works with six channels.
