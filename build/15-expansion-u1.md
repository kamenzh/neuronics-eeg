# 15. Expansion: U1 and stages 5 and 6

Before: [14. Expansion: stages 2 and 3](14-expansion-stages-2-3.md) | [All pages](README.md) | Next: [16. Test D of the expansion](16-test-d.md)

Only after Test A of the expansion and Test C of the base.

| | |
| --- | --- |
| Steps | 20 |
| Time | 7 h 55 min at the soldering table. Estimated, not measured. Take more time if you need it. |
| Before this page | [5. Practice](05-practice.md), [9c. Expansion: Test A, hooks off and reflash](09c-test-a-expansion.md), [13. Test C and Test G of the base](13-test-c.md), [14. Expansion: stages 2 and 3](14-expansion-stages-2-3.md) |

> [!CAUTION]
> **Stops on this page:**
> - `U1` only after Test A of this same board. Step: [Check that you may go on](#expansion-9a-01).
> - `U1` only after Test A of this same board is GOOD, and after the second practice chip was good. Step: [Solder U1, the ADS1299-6](#expansion-4.1-01).
> - The sockets of the expansion only after the base has passed Test C. Step: [Set the two short sockets](#expansion-6.3-01).

**Electrodes stay off people and animals.** `R155` is a place on the board, `U23.3` is pad 3 of `U23`. The part numbers are in [Order the parts](02-parts.md).

<details><summary><b>The 20 steps of this page</b></summary>

1. [Check that you may go on](#expansion-9a-01)
2. [Solder U1, the ADS1299-6](#expansion-4.1-01)
3. [Solder C31 (1 uF)](#expansion-5.1-01)
4. [Solder C30 (100 nF)](#expansion-5.1-02)
5. [Solder 6 parts of 1 uF: C25 ... C39](#expansion-5.1-03)
6. [Solder C90 (470 pF)](#expansion-5.1-04)
7. [Solder R97 (10 kohm)](#expansion-5.1-05)
8. [Solder R81 (0 ohm)](#expansion-5.2-01)
9. [Solder C29 (22 uF), size 1210](#expansion-5.3-01)
10. [Clean the board and look at it](#expansion-5.3-02)
11. [Measure stage 5](#expansion-5.3-03)
12. [Solder the 6 jacks](#expansion-6.1-01)
13. [Set the two short sockets](#expansion-6.3-01)
14. [Prepare both boards for joining](#expansion-6.3-02)
15. [Join the boards for soldering](#expansion-6.3-03)
16. [Solder the sockets with the base on them](#expansion-6.3-04)
17. [Separate the boards again](#expansion-6.3-05)
18. [Measure the finished expansion](#expansion-6.3-06)
19. [Build the test plug for J18](#expansion-D0-01)
20. [Build six more leads for the dummy source](#stack-0-01)

</details>

<details><summary><b>What lies on the table</b></summary>

| Thing | What for | If you have none |
| --- | --- | --- |
| Notebook | Every reading and every surprise goes into it. | Not needed. |
| Multimeter with capacitance and 10 Mohm range | For about 400 readings. | Nothing. |
| Magnifier 10x | You check every joint and read the prints with it. | The camera of a phone, very close. |
| Insulating mat | It lies under every board. | A dry wooden board with a sheet of paper. Never metal. |
| Wrist strap against static charge | It protects the chips from sparks. | Touch bare metal of a heater often. That is worse. |
| Soldering iron with a set temperature, fine chisel tip and a thinner tip | All joints. | Nothing. An iron without a set temperature is too hot. |
| Solder wire Chip Quik SMD2SW.015, 60/40, 0.38 mm | All joints. | Another thin 60/40 wire with flux inside. No lead-free wire. |
| Flux gel, no-clean | It makes solder flow. Without it the 64 legs do not work. | Nothing. |
| Two tweezers, one straight, one bent | They hold the small parts. | One fine pair. |
| Solder braid, 1.5 to 2.5 mm | It takes bridges away. | Nothing. |
| Alcohol (isopropyl), brush and cloth without fluff | It takes the flux away. | Nothing. No petrol, no perfume. |
| Steel ruler | It lines up the jacks. | Any straight metal edge. |
| Heat tape (Kapton) | It holds the ruler at the jacks. It covers plastic when you use hot air near it. | Aluminium foil for the hot air, paper tape for holding. |
| Soft foam | It lies under a board that has parts below. | A folded towel without loose threads. |
| Four spacers M3 x 12 mm with a stud | Feet of one board and the distance of the stack. | Nothing: the 12 mm must be right. |
| Four feet M3 x 10 mm with a stud | Legs for the underside and feet of the stack. | Nothing. |
| gauge board (a bare board) | made by you in [Choose the two flattest boards](04-check-parts.md#board-02) | |
| Small flat pliers | They pull single pins out. | Nothing. |
| Two rubber erasers | You hold one under a socket while you squeeze the boards together. Cut them 5 mm wide. | Folded cardboard of the same height. |
| Four nuts M3 and four washers | They hold the spacers. | Nothing. |
| Caliper | It measures lengths and the gap of the stack. | Nothing for the gap. |
| Open spanner 5.5 mm | For the M3 nuts. | Fingers and flat pliers. |
| Plastic or wooden stick | It moves wires and parts without a short. | A wooden skewer. |
| Bare wire, about 0.5 mm | Links, hooks and thin wires for socket holes. | A stripped wire of the network cable. |
| Pin header 2x12, 2.54 mm | The test plug for `J18` in Test D. | Cut it from any 2x40 pin strip with 0.64 mm square pins. |
| 25 resistors 10 kohm | Dummy source, test plug and tests. | Nothing. |
| Small side cutters | They cut wires. | Sharp nail clippers for thin wire. |
| Sticky labels and paper flags | For wires that look the same. | Paper and tape. |
| Pen and a fine paint marker | For notes and marks. | Nail polish for the marks. |
| dummy source | made by you in [Put the parts into the dummy source and close its box](12-base-u1.md#base-C0-02) | |
| bag of test parts: 100 ohm, `PULL`, 1 nF, 100 pF and three of 200 kohm | made by you in [Make three small test parts](12-base-u1.md#base-C0-03) | |
| Electrode leads with a 1.5 mm plug: 8 for the base, 14 for the stack | They join the dummy source and the jacks. They never touch a person. | Nothing. |
| Thin insulated wire | Connections and the wire at `SW1`. | One wire of the network cable. |

</details>

## Stage 4: U1 (ADS1299-6)

<a id="expansion-9a-01"></a>

### 1. Check that you may go on

**EXPANSION** · `expansion-9a-01` · about 45 min · soldering table

The box may have stood for weeks. You also need a quiet hand again.

> [!CAUTION]
> **Stop. First this:** `U1` only after Test A of this same board.
>
> These steps must be done and good: [Stop here: store the expansion](14-expansion-stages-2-3.md#expansion-store-01), [Expansion: repeat the readings of the power section](09c-test-a-expansion.md#expansion-A6-02), [Expansion: end of the test](09c-test-a-expansion.md#expansion-A5-02), [Stop while it records](13-test-c.md#base-C6-01), [Switch off and store the base](13-test-c.md#base-end-01).

<img src="pictures/expansion-9a-01.webp" width="700" alt="Expansion, top side, marked: TP5, TP6">

> [!WARNING]
> - No Test A record of THIS board means: no `U1`. The result of the base does not count here.
> - If you changed a part of the power section since Test A, do Test A again first.

- [ ] Take the expansion out of its box.
- [ ] Read its last note in the notebook.
- [ ] Read the notebook of the base: Test C must say PASSED.
- [ ] Look for the second ADS1299-6: its bag is still closed.
- [ ] Read the print on the chip through the bag.
- [ ] More than two weeks since your last 64-pin chip? Then take a practice chip off with hot air.
- [ ] Clean the pads.
- [ ] Solder it again, as in [Practice](05-practice.md#practice-07).
- [ ] Repeat the two readings `TP5` and `TP6` to `TP1` of stage 3.

**Look**

- [ ] Test A of the expansion: PASSED. Test C of the base: PASSED.
- [ ] Both readings are the same as in your notebook.
- [ ] The chip says `ADS1299-6`.

**If it is not right**

- One thing is missing: do that first. The box can wait.

<a id="expansion-4.1-01"></a>

### 2. Solder U1, the ADS1299-6

**EXPANSION** · `expansion-4.1-01` · about 1 h 15 min · soldering table

It is the measuring chip. It takes the tiny signals of six channels and turns them into numbers.

> [!CAUTION]
> **Stop. First this:** `U1` only after Test A of this same board is GOOD, and after the second practice chip was good.
>
> These steps must be done and good: [Check that you may go on](#expansion-9a-01), [Expansion: end of the test](09c-test-a-expansion.md#expansion-A5-02), [Expansion: repeat the readings of the power section](09c-test-a-expansion.md#expansion-A6-02), [Measure stages 2 and 3](14-expansion-stages-2-3.md#expansion-3.7-03), [Solder the second 64-pin chip](05-practice.md#practice-08), [Decide: ready for the real board?](05-practice.md#practice-12).

<img src="pictures/expansion-4.1-01.webp" width="700" alt="Expansion, top side, marked: U1">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `U1` | 1 | ADS1299-6PAG | `ADS1299-6PAG` |

**Way round:** The dot on the chip goes to the printed triangle: UPPER LEFT.

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - If the print shows something else, stop. Look it up before you solder.
> - **This is the second chip. It must come with its own closed bag.**
> - If you are tired, stop here. Do it tomorrow morning.
> - Let each side cool before you start the next one.
> - NO POWER after this step. The capacitors of `U1` are still missing.

- [ ] Check the written startup review for this board. R86 pulls CS high as power rises. TI section 11.1 asks for low inputs. If the written review is missing, STOP.
- [ ] Keep the bag closed until a qualified reviewer clears this in writing.
- [ ] Put on the wrist strap.
- [ ] Clip it to bare earthed metal or an ESD ground snap, never to an insulating mat.
- [ ] Put flux on all 64 pads.
- [ ] Open the closed bag `ADS1299-6PAG`.
- [ ] Take the chip out with the tweezers at two corners of its body.
- [ ] Read its print with the magnifier: ADS1299-6.
- [ ] Find the dot.
- [ ] Lay the chip on its pads: dot at the upper left.
- [ ] Look at all four sides with the magnifier. Every leg stands on its pad.
- [ ] Solder one leg at the upper left corner.
- [ ] Solder one leg at the opposite corner.
- [ ] Look at all four sides again.
- [ ] Correct it NOW, not later.
- [ ] Solder the four sides, one after the other.
- [ ] Take off bridges with flux and braid.
- [ ] Clean it with alcohol.
- [ ] Look at every leg from the front.

How to do it: [The chip with 64 legs, U1](techniques.md#chip-64), [film](films/chip-64.mp4).

**Look**

- [ ] All 64 legs have solder. No two neighbours are joined.
- [ ] The dot is at the triangle, upper left.
- [ ] The written R86 review allows this board to go on.
- [ ] No bridge between any two legs. You looked twice, with light from the side.
- [ ] The chip is straight. No leg is bent.

**If it is not right**

- Crooked after two legs: melt one of the two joints, move the chip, solder it again.
- A bridge that does not go: more flux, clean braid, one second longer. Then let it cool.
- You are not sure about a leg: do the readings of stage 5. Do not heat it again without a reason.

## Stage 5: capacitors beside U1 and cold readings

<a id="expansion-5.1-01"></a>

### 3. Solder C31 (1 uF)

**EXPANSION** · `expansion-5.1-01` · about 5 min · soldering table

It belongs to this stage of the list.

<img src="pictures/expansion-5.1-01.webp" width="700" alt="Expansion, top side, marked: C31">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `C31` | 1 | 1uF 25V | `C0805C105K3RACTU` |

> [!WARNING]
> - It has no print. Do not lay it beside another capacitor.
> - `U1` is beside it. Keep the tip away from its legs.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `C0805C105K3RACTU`.
- [ ] Measure it on the table: about 1 uF.
- [ ] Solder it to `C31`.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="expansion-5.1-02"></a>

### 4. Solder C30 (100 nF)

**EXPANSION** · `expansion-5.1-02` · about 5 min · soldering table

It belongs to this stage of the list.

<img src="pictures/expansion-5.1-02.webp" width="700" alt="Expansion, top side, marked: C30">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `C30` | 1 | 100nF 50V | `CL21B104KBCNNNC` (in the design: `C0805C104K5RACTU`) |

> [!WARNING]
> - It has no print. Do not lay it beside another capacitor.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `CL21B104KBCNNNC`.
- [ ] Measure it on the table: about 100 nF.
- [ ] Solder it to `C30`.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="expansion-5.1-03"></a>

### 5. Solder 6 parts of 1 uF: C25 ... C39

**EXPANSION** · `expansion-5.1-03` · about 15 min · soldering table

They belong to this stage of the list. The order keeps the iron away from parts that are already there.

<img src="pictures/expansion-5.1-03.webp" width="700" alt="Expansion, top side, marked: C25, C26, C33, C34, C36, C39">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `C25` `C26` `C33` `C34` `C36` `C39` | 6 | 1uF 25V | `C0805C105K3RACTU` |

> [!WARNING]
> - It has no print. Do not lay it beside another capacitor.

- [ ] Close every other bag.
- [ ] Take 6 pieces out of the bag `C0805C105K3RACTU`.
- [ ] Measure one of them on the table: about 1 uF.
- [ ] Solder them to `C25`, `C26`, `C33`, `C34`, `C36` and `C39`.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="expansion-5.1-04"></a>

### 6. Solder C90 (470 pF)

**EXPANSION** · `expansion-5.1-04` · about 5 min · soldering table

It belongs to this stage of the list.

<img src="pictures/expansion-5.1-04.webp" width="700" alt="Expansion, top side, marked: C90">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `C90` | 1 | 470pF C0G | `CC0805FRNPO9BN471` |

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - It has no print. Do not lay it beside another capacitor.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `CC0805FRNPO9BN471`.
- [ ] Measure it on the table: about 470 pF.
- [ ] Solder it to `C90`.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="expansion-5.1-05"></a>

### 7. Solder R97 (10 kohm)

**EXPANSION** · `expansion-5.1-05` · about 5 min · soldering table

It belongs to this stage of the list.

<img src="pictures/expansion-5.1-05.webp" width="700" alt="Expansion, top side, marked: R97">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R97` | 1 | 10k 0.1% | `RT0805BRD0710KL` |

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - There are two bags with 10 kohm. Here it is the EXACT type, `RT0805BRD0710KL`.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `RT0805BRD0710KL`.
- [ ] Measure it on the table: about 10 kohm.
- [ ] Solder it to `R97`.
- [ ] Measure it on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It reads about 10 kohm on the board.
- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="expansion-5.2-01"></a>

### 8. Solder R81 (0 ohm)

**EXPANSION** · `expansion-5.2-01` · about 5 min · soldering table

It tells the second chip select to the expansion.

<img src="pictures/expansion-5.2-01.webp" width="700" alt="Expansion, top side, marked: R81">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R81` | 1 | 0R link | `RC0805JR-070RL` |

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - The expansion gets `R81`. `R80` stays empty. Never both.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `RC0805JR-070RL`.
- [ ] Measure it on the table: about 0 ohm.
- [ ] Solder it to `R81`.
- [ ] Measure it on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It reads below 1 ohm.
- [ ] It lies flat and straight. Both ends have a hollow curve of solder.
- [ ] `R80` is empty.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="expansion-5.3-01"></a>

### 9. Solder C29 (22 uF), size 1210

**EXPANSION** · `expansion-5.3-01` · about 5 min · soldering table

It holds the 4.5 V reference of `U1`. It comes last here because it is tall.

<img src="pictures/expansion-5.3-01.webp" width="700" alt="Expansion, top side, marked: C29">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `C29` | 1 | 22uF 25V | `C1210C226K3PACTU` |

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `C1210C226K3PACTU`.
- [ ] Measure it on the table: about 22 uF.
- [ ] Solder it to `C29`.
- [ ] Close the bag.

How to do it: [Bigger part with two ends (1206, 1210, diode, tantalum)](techniques.md#chip-big), [film](films/chip-big.mp4).

**Look**

- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="expansion-5.3-02"></a>

### 10. Clean the board and look at it

**EXPANSION** · `expansion-5.3-02` · about 15 min · soldering table

Old flux can conduct a little and hides bad joints.

<img src="pictures/expansion-5.3-02.webp" width="700" alt="Clean the board and look at it">

- [ ] Put alcohol on the joints of this stage.
- [ ] Brush them in one direction.
- [ ] Dab the board with a cloth without fluff.
- [ ] Repeat it until nothing sticks.
- [ ] Let it dry.
- [ ] Look at every joint with the magnifier.

**Look**

- [ ] No solder ball lies between the legs of `U1`.
- [ ] No solder ball lies between two pads.

<a id="expansion-5.3-03"></a>

### 11. Measure stage 5

**EXPANSION** · `expansion-5.3-03` · about 10 min · soldering table

A bridge at `U1` shows here as a low number.

<img src="pictures/expansion-5.3-03.webp" width="700" alt="Expansion, top side, marked: U1">

> [!WARNING]
> - Far below the limit means a bridge at `U1`. Look there first.

- [ ] Lay the board on the mat, no lead connected.
- [ ] Take the two readings.

How to do it: [Measuring without power](techniques.md#measure), [film](films/measure.mp4).

**Readings**

Meter: resistance, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `expansion-5.3-01` | TP5 | TP1 | 241 ohm | 251.7 ohm | |
| `expansion-5.3-02` | TP6 | TP1 | 835.6 ohm | 872.1 ohm | |

<details><summary>Where to hold the probes: 2 pictures</summary>

`expansion-5.3-01`<br><img src="pictures/reading-expansion-5.3-01.webp" width="460" alt="expansion-5.3-01: red on TP5, black on TP1">

`expansion-5.3-02`<br><img src="pictures/reading-expansion-5.3-02.webp" width="460" alt="expansion-5.3-02: red on TP6, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `expansion-5.3-01`: No bridge at the U1 supply pins.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. If it stays low, there is a bridge from the 5 V supply (AVDD) to ground. Look at the legs of U1 and the parts beside it with the magnifier. No power before it is gone.
  - **Too high:** A resistor on the 5 V supply (AVDD) is missing, wrong, or has an open joint.
  - **Open:** You are not on the right points, or a joint is open.
- `expansion-5.3-02`: No bridge at the U1 supply pins.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. If it stays low, there is a bridge from the 3.3 V supply (DVDD) to ground. Look at the legs of U1 and the parts beside it with the magnifier. No power before it is gone.
  - **Too high:** A resistor on the 3.3 V supply (DVDD) is missing, wrong, or has an open joint.
  - **Open:** You are not on the right points, or a joint is open.

</details>

**If it is not right**

- One STOP: no power. Look at `U1` with the magnifier, side by side.

## Stage 6: jacks and short stacking sockets

<a id="expansion-6.1-01"></a>

### 12. Solder the 6 jacks

**EXPANSION** · `expansion-6.1-01` · about 30 min · soldering table

Crooked jacks bend the leads and pull at their joints.

These steps must be done and good: [Measure stage 5](#expansion-5.3-03).

<img src="pictures/expansion-6.1-01.webp" width="700" alt="Expansion, top side, marked: J1, J2, J3, J4, J5, J6">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `J1` `J2` `J3` `J4` `J5` `J6` | 6 | 81000000040 | `81000000040` |

**Way round:** The opening looks over the edge of the board, to the left.

> [!WARNING]
> - The legs of the jacks are NOT cut.
> - Two small clamps work, too, if you have them.
> - `J9` and `J10` stay empty on the expansion.

- [ ] Take 6 jacks, code 81000000040.
- [ ] Put them into `J1`, `J2`, `J3`, `J4`, `J5`, `J6`, from the top.
- [ ] Look: every opening looks over the left edge of the board.
- [ ] Tape the steel ruler across all front faces with heat tape.
- [ ] Turn the board over.
- [ ] Solder one tab of each jack.
- [ ] Take the ruler off.
- [ ] Look from the side: do they stand straight in one line?
- [ ] Solder the other tabs and pins.
- [ ] Measure both side tabs of each jack against `TP1`, `TP5` and the middle pin.

How to do it: [The jacks in one line](techniques.md#jacks-ruler), [film](films/jacks-ruler.mp4).

**Look**

- [ ] All fronts are in one line.
- [ ] The two side tabs of every jack read open to `TP1`, `TP5` and to the middle pin.

**If it is not right**

- One stands crooked: melt its first tab and push it against the ruler.

<a id="expansion-6.3-01"></a>

### 13. Set the two short sockets

**EXPANSION** · `expansion-6.3-01` · about 15 min · soldering table

The sockets must find their exact place on the pins of the base. So only four joints first.

> [!CAUTION]
> **Stop. First this:** The sockets of the expansion only after the base has passed Test C.
>
> These steps must be done and good: [Stop while it records](13-test-c.md#base-C6-01), [Measure stage 5](#expansion-5.3-03).

<img src="pictures/expansion-6.3-01.webp" width="700" alt="Expansion, top side, marked: J18, J19">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `J19` | 1 | SSQ-106 | `SSQ-106-01-G-D` |
| `J18` | 1 | SSQ-112 | `SSQ-112-01-G-D` |

> [!WARNING]
> - Practise on a separate short socket first.
> - Only four joints now, not more.

- [ ] Take the sockets SSQ-112-01-G-D and SSQ-106-01-G-D. They have SHORT pins.
- [ ] Put both into the expansion from the top.
- [ ] Hold both sockets against the board.
- [ ] Turn the board over.
- [ ] Solder one pin at each end of `J18`.
- [ ] Solder one pin at each end of `J19`.
- [ ] Look from the side: both bodies lie flat.
- [ ] STOP here.
- [ ] Do not solder the other pins yet.

How to do it: [Short sockets of the expansion](techniques.md#sockets-short), [film](films/sockets-short.mp4).

**Look**

- [ ] Four joints are done, 32 pins are still free.
- [ ] Both bodies lie flat.

**If it is not right**

- A body stands up: melt the joint again while you press the body down.

<a id="expansion-6.3-02"></a>

### 14. Prepare both boards for joining

**EXPANSION** · `expansion-6.3-02` · about 20 min · soldering table

The base goes on TOP, the expansion is BELOW. A forgotten wire in `J18` would stop the expansion from starting.

These steps must be done and good: [Switch off and store the base](13-test-c.md#base-end-01).

<img src="pictures/expansion-6.3-02.webp" width="700" alt="Expansion with four feet below and four spacers above, studs up. The base beside it, J18 empty.">

> [!WARNING]
> - The wire in `J18` must be OUT. Look twice.

- [ ] Make sure that both boards have no power and no cable.
- [ ] Pull the wire out of `J18` of the base.
- [ ] Put it into the bag with the word STACK.
- [ ] Take the shunt off `SW1`.
- [ ] Take the four spacers off the base.
- [ ] Put the stud of a 10 mm foot through each corner hole of the expansion, from below.
- [ ] Screw a 12 mm spacer onto each stud, on the top side. Hand tight.
- [ ] Slide the gauge board over the 36 pins of the base once more.
- [ ] Take the gauge off.

How to do it: [Joining and separating the two boards](techniques.md#stacking), [film](films/stacking.mp4).

**Look**

- [ ] `J18` of the base is empty.
- [ ] The four studs point up.
- [ ] The gauge glided without force.

**If it is not right**

- The gauge does not glide: bend single pins gently until it does.

<a id="expansion-6.3-03"></a>

### 15. Join the boards for soldering

**EXPANSION** · `expansion-6.3-03` · about 20 min · soldering table

Now the sockets of the expansion take their exact place.

These steps must be done and good: [Prepare both boards for joining](#expansion-6.3-02).

<img src="pictures/expansion-6.3-03.webp" width="700" alt="The base above the expansion, four studs in the holes. Then the stack in the hand, an eraser under J18 of the expansion., picture 1 of 2">
<img src="pictures/expansion-6.3-03-2.webp" width="700" alt="The base above the expansion, four studs in the holes. Then the stack in the hand, an eraser under J18 of the expansion., picture 2 of 2">

> [!WARNING]
> - With 6 mm studs the calculated lead can be just 0.24 mm. A flat tip can take all of that away. Lift away if you cannot see every pin. Never force it.
> - Do not press the stack against the table: the lower board bends and its capacitors can crack.
> - Cut the eraser 5 mm wide, not wider than the socket. `U17` sits only 1.5 mm beside `J19` on the underside and is higher than the joints.
> - Stop if one place feels hard. A pin may be bent.
> - No power. This is not Test E yet.

- [ ] Put the expansion on the table, top side up, on its feet.
- [ ] Hold the base above it, top side up.
- [ ] Lower the base straight down.
- [ ] All four studs must enter before the pins touch. If any pin touches first, STOP.
- [ ] Look along both rows.
- [ ] Check every pin over its hole.
- [ ] Lift the whole stack with both hands.
- [ ] Hold an eraser under `J18` of the expansion.
- [ ] Squeeze `J18` between your fingers, a few millimetres at one end.
- [ ] Squeeze it at the other end.
- [ ] Do the same at `J19`.
- [ ] Go on in turns until the base lies on all four spacers.
- [ ] Put a washer and a nut on each stud, hand tight. The nuts only hold, they never pull the boards together.
- [ ] Measure the gap between the boards beside both ends of `J18` and `J19`.

How to do it: [Joining and separating the two boards](techniques.md#stacking), [film](films/stacking.mp4).

**Look**

- [ ] The gap is 11.46 to 12.34 mm at all four places.

**If it is not right**

- Outside: separate the boards. Look for a crooked socket or a bent pin. Never pull the gap right with the nuts.

<a id="expansion-6.3-04"></a>

### 16. Solder the sockets with the base on them

**EXPANSION** · `expansion-6.3-04` · about 45 min · soldering table

When the four joints melt, the sockets settle on the pins that they will meet later.

These steps must be done and good: [Join the boards for soldering](#expansion-6.3-03).

<img src="pictures/expansion-6.3-04.webp" width="700" alt="Expansion, bottom side, marked: J18, J19">

> [!WARNING]
> - Never cut these pins.
> - The pins of the base are inside the sockets. Use little solder, so that nothing runs up.
> - About 350 °C and 3 s for each pin. Ground pins sit on wide copper and need the full 3 s to flow cleanly.

- [ ] Turn the stack over onto soft foam.
- [ ] Look: the fuse and the jacks do not carry the weight.
- [ ] Melt the four joints again, one after the other.
- [ ] Solder the other pins of `J18`.
- [ ] Change from one end to the other.
- [ ] Solder the other pins of `J19` in the same way.
- [ ] Wait until it is cold.
- [ ] Turn the stack over.

How to do it: [Short sockets of the expansion](techniques.md#sockets-short), [film](films/sockets-short.mp4).

**Look**

- [ ] 36 good joints, no bridge.

**If it is not right**

- A bridge: flux and braid.

<a id="expansion-6.3-05"></a>

### 17. Separate the boards again

**EXPANSION** · `expansion-6.3-05` · about 25 min · soldering table

The expansion is tested alone first. A fault then cannot damage the finished base.

These steps must be done and good: [Join the boards for soldering](#expansion-6.3-03).

<img src="pictures/expansion-6.3-05.webp" width="700" alt="Separate the boards again">

> [!WARNING]
> - Never lift one side far. The pins bend.

- [ ] Take the nuts off.
- [ ] Lift the base beside `J18`, about 1 mm.
- [ ] Lift it beside `J19`, about 1 mm.
- [ ] Go on in turns until it is free.
- [ ] Take the spacers off the expansion.
- [ ] Clean the new joints with alcohol.
- [ ] Look at every joint with the magnifier.
- [ ] Look at the pins of the base: none is bent.

How to do it: [Joining and separating the two boards](techniques.md#stacking), [film](films/stacking.mp4).

**Look**

- [ ] All 36 joints are clean, without a bridge.
- [ ] All 36 pins of the base are straight.

<a id="expansion-6.3-06"></a>

### 18. Measure the finished expansion

**EXPANSION** · `expansion-6.3-06` · about 25 min · soldering table

The sockets and the link are new. A short here would meet the base later.

These steps must be done and good: [Measure stage 5](#expansion-5.3-03).

<img src="pictures/expansion-6.3-06.webp" width="700" alt="Expansion, top side, marked: J18, R80, R81, R83, R84">

> [!WARNING]
> - For a socket hole, put a thin wire into it and touch the wire.

- [ ] Lay the board on the foam, no lead connected.
- [ ] Take the nine readings.

How to do it: [Measuring without power](techniques.md#measure), [film](films/measure.mp4).

**Readings**

Meter: resistance, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `expansion-6.3-01` | J18.13 | R80.2 | 1 Mohm | open (OL) | |
| `expansion-6.3-02` | J18.14 | R81.2 | no lower limit | less than 1 ohm | |
| `expansion-6.3-03` | J18.8 | TP6 | 32.21 kohm | 33.66 kohm | |
| `expansion-6.3-04` | J18.5 | TP9 | 97.81 ohm | 102.2 ohm | |
| `expansion-6.3-05` | J18.15 | TP3 | 978.1 ohm | 1.022 kohm | |
| `expansion-6.3-06` | R83.2 | TP6 | 10.62 kohm | 11.09 kohm | |
| `expansion-6.3-07` | R84.2 | TP6 | 896.1 ohm | 936.4 ohm | |
| `expansion-6.3-08` | J18.1 | J18.3 | 60.09 kohm | 62.53 kohm | |
| `expansion-6.3-09` | J18.5 | J18.8 | 129.3 kohm | 135.1 kohm | |

<details><summary>Where to hold the probes: 9 pictures</summary>

`expansion-6.3-01`<br><img src="pictures/reading-expansion-6.3-01.webp" width="460" alt="expansion-6.3-01: red on J18.13, black on R80.2">

`expansion-6.3-02`<br><img src="pictures/reading-expansion-6.3-02.webp" width="460" alt="expansion-6.3-02: red on J18.14, black on R81.2">

`expansion-6.3-03`<br><img src="pictures/reading-expansion-6.3-03.webp" width="460" alt="expansion-6.3-03: red on J18.8, black on TP6">

`expansion-6.3-04`<br><img src="pictures/reading-expansion-6.3-04.webp" width="460" alt="expansion-6.3-04: red on J18.5, black on TP9">

`expansion-6.3-05`<br><img src="pictures/reading-expansion-6.3-05.webp" width="460" alt="expansion-6.3-05: red on J18.15, black on TP3">

`expansion-6.3-06`<br><img src="pictures/reading-expansion-6.3-06.webp" width="460" alt="expansion-6.3-06: red on R83.2, black on TP6">

`expansion-6.3-07`<br><img src="pictures/reading-expansion-6.3-07.webp" width="460" alt="expansion-6.3-07: red on R84.2, black on TP6">

`expansion-6.3-08`<br><img src="pictures/reading-expansion-6.3-08.webp" width="460" alt="expansion-6.3-08: red on J18.1, black on J18.3">

`expansion-6.3-09`<br><img src="pictures/reading-expansion-6.3-09.webp" width="460" alt="expansion-6.3-09: red on J18.5, black on J18.8">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `expansion-6.3-01`: Base: R80 fitted. Expansion: R80 empty.
  - **Too low:** R80 is fitted on the wrong board, or there is solder on its pads.
- `expansion-6.3-02`: Expansion: R81 fitted. Base: R81 empty.
  - **Too high:** R81 is missing or has an open joint.
  - **Open:** R81 is missing or has an open joint.
- `expansion-6.3-03`: Base presence line (R92 on the base, R107 on the expansion).
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge at the parts named in the line above.
  - **Too high:** A part is missing or wrong, or a joint is bad.
  - **Open:** A joint is open, or a probe does not touch the point.
- `expansion-6.3-04`: Ready return (R106 on the expansion).
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge at the parts named in the line above.
  - **Too high:** A part is missing or wrong, or a joint is bad.
  - **Open:** A joint is open, or a probe does not touch the point.
- `expansion-6.3-05`: DRDY to the stack (R82 on the expansion).
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge at the parts named in the line above.
  - **Too high:** A part is missing or wrong, or a joint is bad.
  - **Open:** A joint is open, or a probe does not touch the point.
- `expansion-6.3-06`: Slot code link R83.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge beside R83. Then check that R83 came from the right bag.
  - **Too high:** A joint of R83 is bad, or R83 came from the wrong bag.
  - **Open:** A joint of R83 is open, or a probe does not touch.
- `expansion-6.3-07`: Slot code link R84.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge beside R84. Then check that R84 came from the right bag.
  - **Too high:** A joint of R84 is bad, or R84 came from the wrong bag.
  - **Open:** A joint of R84 is open, or a probe does not touch.
- `expansion-6.3-08`: VBAT to ground at the stack socket, no bridge.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. If it stays low, there is a bridge from the input supply (VBAT) to ground. Look at the pins of J18 with the magnifier. No power before it is gone.
  - **Too high:** A resistor on the input supply (VBAT) is missing, wrong, or has an open joint.
  - **Open:** You are not on the right points, or a joint is open.
- `expansion-6.3-09`: Wire for the base used alone is not left in.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge at the parts named in the line above.
  - **Too high:** A part is missing or wrong, or a joint is bad.
  - **Open:** A joint is open, or a probe does not touch the point.

</details>

**If it is not right**

- One STOP: no power. Do what the reading says.

## Test plug for J18 and extra dummy-source leads

<a id="expansion-D0-01"></a>

### 19. Build the test plug for J18

**EXPANSION** · `expansion-D0-01` · about 45 min · soldering table

Alone, the expansion has seven open logic inputs. The plug holds them at 0 V.

<img src="pictures/expansion-D0-01.webp" width="700" alt="Test plug from the solder side and from the pin side: nine pins with their numbers, seven resistors to the common wire, pin 1 marked., picture 1 of 2">
<img src="pictures/expansion-D0-01-2.webp" width="700" alt="Test plug from the solder side and from the pin side: nine pins with their numbers, seven resistors to the common wire, pin 1 marked., picture 2 of 2">

> [!WARNING]
> - The common wire goes to 18 and 21. Not to 24, 3 or 4.
> - Seen from the solder side, pin 1 is at the UPPER LEFT, as in `J18`. Turned over left-to-right like a book page, with the pins towards you, it is at the UPPER RIGHT.
> - Always count from your dot at pin 1.

- [ ] Cut a 2x12 piece off the 2x40 pin header.
- [ ] Mark pin 1 with a dot of paint.
- [ ] Count: the odd pins are in one row, the even pins in the other.
- [ ] Pull out all pins except 9, 10, 11, 12, 17, 18, 20, 21 and 23.
- [ ] Put a common wire along the header.
- [ ] Solder 10 kohm from pin 9 to the common wire.
- [ ] Do the same at the pins 10, 11, 12, 17, 20 and 23.
- [ ] Solder the common wire to pin 18.
- [ ] Solder it to pin 21.
- [ ] Put tape over what could touch something.
- [ ] Write `TEST D, EXPANSION ONLY` on it.

How to do it: [Part with wires or pins through the board](techniques.md#through-hole), [film](films/through-hole.mp4).

**Look**

- [ ] Pins 18 and 21 read below 1 ohm to each other.
- [ ] Each of the pins 9, 10, 11, 12, 17, 20 and 23 reads about 10 kohm to pin 18.
- [ ] Nine pins are left.

**If it is not right**

- Another number: look at that resistor and its pin.

<a id="stack-0-01"></a>

### 20. Build six more leads for the dummy source

`stack-0-01` · about 1 h · soldering table

The stack has twelve channels.

These steps must be done and good: [Switch off and store the base](13-test-c.md#base-end-01).

<img src="pictures/stack-0-01.webp" width="700" alt="The dummy source with 14 leads: J1 to J6, X1 to X6, J9 and J10.">

> [!WARNING]
> - **No electrode lead touches a person or an animal.**
> - The stack needs 14 leads in total: 12 channels, REF and BIAS. Count yours now.
> - The two 100 kohm resistors and the 1 uF are in the bag of the test parts. They were taken off for BIAS.

- [ ] Take the board out of the metal box.
- [ ] Pull the 100 pF out.
- [ ] Put it back into the bag of the test parts.
- [ ] Plug both 100 kohm resistors in again: one from S to `TP5`, one from S to the first `TP1`.
- [ ] Plug the 1 uF in again, from S to the second `TP1`.
- [ ] Solder a wire of 10 cm to each of the pins `X1` to `X6`.
- [ ] Strip 15 mm at the free end of each.
- [ ] Plug six more resistors of 10 kohm from S to `X1` to `X6`.
- [ ] Push the bare end of each wire through the hole in the cup of one electrode lead.
- [ ] Twist it tight.
- [ ] Put tape around each cup.
- [ ] Write `X1` to `X6` on the plugs.
- [ ] Put the board back into the box.
- [ ] Close the box.

How to do it: [Part with wires or pins through the board](techniques.md#through-hole), [film](films/through-hole.mp4).

**Look**

- [ ] Each new lead reads about 10 kohm from its plug to S.
- [ ] S reads about 100 kohm to the `TP5` clip and about 100 kohm to the `TP1` clip.
- [ ] The 100 pF is off S. It lies in the bag of the test parts.

**If it is not right**

- Too few leads: buy the missing ones first. Do not cut or share leads.

---

Before: [14. Expansion: stages 2 and 3](14-expansion-stages-2-3.md) | [All pages](README.md) | Next: [16. Test D of the expansion](16-test-d.md)
