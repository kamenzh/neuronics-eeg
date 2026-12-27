# 12. Base: U1 and stages 5 and 6

Before: [11. Test B of the base](11-test-b.md) | [All pages](README.md) | Next: [13. Test C and Test G of the base](13-test-c.md)

Do `U1` in the morning.

| | |
| --- | --- |
| Steps | 19 |
| Time | 7 h 40 min at the soldering table. Estimated, not measured. Take more time if you need it. |
| Before this page | [5. Practice](05-practice.md), [9b. Base: Test A](09b-test-a-base.md), [9c. Expansion: Test A, hooks off and reflash](09c-test-a-expansion.md), [11. Test B of the base](11-test-b.md) |

> [!CAUTION]
> **Stops on this page:**
> - `U1` only after Test A and Test B of this same board are GOOD, and after the second practice chip was good. Step: [Solder U1, the ADS1299-6](#base-4.1-01).

**Electrodes stay off people and animals.** `R155` is a place on the board, `U23.3` is pad 3 of `U23`. The part numbers are in [Order the parts](02-parts.md).

<details><summary><b>The 19 steps of this page</b></summary>

1. [Solder U1, the ADS1299-6](#base-4.1-01)
2. [Solder C31 (1 uF)](#base-5.1-01)
3. [Solder C30 (100 nF)](#base-5.1-02)
4. [Solder 6 parts of 1 uF: C25 ... C39](#base-5.1-03)
5. [Solder C90 (470 pF)](#base-5.1-04)
6. [Solder R97 (10 kohm)](#base-5.1-05)
7. [Solder R80 (0 ohm)](#base-5.2-01)
8. [Solder C29 (22 uF), size 1210](#base-5.3-01)
9. [Clean the board and look at it](#base-5.3-02)
10. [Measure stage 5](#base-5.3-03)
11. [Solder the 8 jacks](#base-6.1-01)
12. [Solder the box header J11](#base-6.2-01)
13. [Solder the pin TP10](#base-6.2-02)
14. [Solder the two long sockets J18 and J19](#base-6.3-01)
15. [Clean the board and look at it](#base-6.3-02)
16. [Measure the finished base](#base-6.3-03)
17. [Build the socket board of the dummy source](#base-C0-01)
18. [Put the parts into the dummy source and close its box](#base-C0-02)
19. [Make three small test parts](#base-C0-03)

</details>

<details><summary><b>What lies on the table</b></summary>

| Thing | What for | If you have none |
| --- | --- | --- |
| Soldering iron with a set temperature, fine chisel tip and a thinner tip | All joints. | Nothing. An iron without a set temperature is too hot. |
| Solder wire Chip Quik SMD2SW.015, 60/40, 0.38 mm | All joints. | Another thin 60/40 wire with flux inside. No lead-free wire. |
| Flux gel, no-clean | It makes solder flow. Without it the 64 legs do not work. | Nothing. |
| Two tweezers, one straight, one bent | They hold the small parts. | One fine pair. |
| Magnifier 10x | You check every joint and read the prints with it. | The camera of a phone, very close. |
| Wrist strap against static charge | It protects the chips from sparks. | Touch bare metal of a heater often. That is worse. |
| Solder braid, 1.5 to 2.5 mm | It takes bridges away. | Nothing. |
| Alcohol (isopropyl), brush and cloth without fluff | It takes the flux away. | Nothing. No petrol, no perfume. |
| Multimeter with capacitance and 10 Mohm range | For about 400 readings. | Nothing. |
| Steel ruler | It lines up the jacks. | Any straight metal edge. |
| Heat tape (Kapton) | It holds the ruler at the jacks. It covers plastic when you use hot air near it. | Aluminium foil for the hot air, paper tape for holding. |
| Small flat pliers | They pull single pins out. | Nothing. |
| Small side cutters | They cut wires. | Sharp nail clippers for thin wire. |
| Caliper | It measures lengths and the gap of the stack. | Nothing for the gap. |
| Goggles | Cut leads fly into the eyes. | Your own glasses. |
| ribbon with the plugs `EEG` and `HOST` | made by you in [Close hole 2 of one plug](06-carrier.md#cable-04) | |
| Pen and a fine paint marker | For notes and marks. | Nail polish for the marks. |
| Pin strip 1x40, 2.54 mm, pins 0.64 mm square | It gives the single pins for boards, carrier and adapters. | Single pins `61300111121`. |
| gauge board (a bare board) | made by you in [Choose the two flattest boards](04-check-parts.md#board-02) | |
| Insulating mat | It lies under every board. | A dry wooden board with a sheet of paper. Never metal. |
| Bare wire, about 0.5 mm | Links, hooks and thin wires for socket holes. | A stripped wire of the network cable. |
| Soft foam | It lies under a board that has parts below. | A folded towel without loose threads. |
| Two perfboards 50 x 70 mm | Interrupter and dummy source. | A rest of any perfboard. |
| Two more socket strips 1x20 | The dummy source: every resistor goes in and out without an iron. | Two socket strips 1x20 of any height. |
| Thin insulated wire | Connections and the wire at `SW1`. | One wire of the network cable. |
| 20 small clips with plastic sleeve | Loads, leads and dummy source. | Nothing. |
| Sticky labels and paper flags | For wires that look the same. | Paper and tape. |
| 25 resistors 10 kohm | Dummy source, test plug and tests. | Nothing. |
| Three resistors 100 kohm | Interrupter and dummy source. | Nothing. |
| Resistor 10 Mohm | The generator input of the dummy source. | Ten times 1 Mohm in a row. |
| Two capacitors 1 uF, 25 V or more, without plus and minus | Dummy source and Test A4. | Nothing. |
| Small metal box with a lid | The shield of the dummy source. | A biscuit tin. |
| Electrode leads with a 1.5 mm plug: 8 for the base, 14 for the stack | They join the dummy source and the jacks. They never touch a person. | Nothing. |
| Hand drill, 3.2 mm | For two holes of the carrier and for the box of the dummy source. | A sharp round file. |
| Two resistors 100 ohm | Interrupter, and Tests C6, F1 and F2. | Take the one of the interrupter after Test A of both boards. |
| Capacitor 1 nF | Test G7. | Nothing. |
| Capacitor 100 pF | Dummy source for BIAS. | Nothing. |
| Three resistors 200 kohm | They imitate bad contacts in Tests G2, G7 and G9. | Two 100 kohm in a row. |
| Shrink sleeve or insulating sleeve | It covers bare wires. | The empty insulation of a wire. |

</details>

## Stage 4: U1 (ADS1299-6)

<a id="base-4.1-01"></a>

### 1. Solder U1, the ADS1299-6

**BASE** · `base-4.1-01` · about 1 h 15 min · soldering table

It is the measuring chip. It takes the tiny signals of six channels and turns them into numbers.

> [!CAUTION]
> **Stop. First this:** `U1` only after Test A and Test B of this same board are GOOD, and after the second practice chip was good.
>
> These steps must be done and good: [Base: end of the test](09b-test-a-base.md#base-A5-02), [Base: repeat the readings of the power section](09c-test-a-expansion.md#base-A6-02), [Take the bridge off R107](11-test-b.md#base-B7-01), [Solder the second 64-pin chip](05-practice.md#practice-08), [Decide: ready for the real board?](05-practice.md#practice-12).

<img src="pictures/base-4.1-01.webp" width="700" alt="Base, top side, marked: U1">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `U1` | 1 | ADS1299-6PAG | `ADS1299-6PAG` |

**Way round:** The dot on the chip goes to the printed triangle: UPPER LEFT.

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - If the print shows something else, stop. Look it up before you solder.
> - **This is the most expensive part of the board. Take your time.**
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

<a id="base-5.1-01"></a>

### 2. Solder C31 (1 uF)

**BASE** · `base-5.1-01` · about 5 min · soldering table

It belongs to this stage of the list.

<img src="pictures/base-5.1-01.webp" width="700" alt="Base, top side, marked: C31">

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

<a id="base-5.1-02"></a>

### 3. Solder C30 (100 nF)

**BASE** · `base-5.1-02` · about 5 min · soldering table

It belongs to this stage of the list.

<img src="pictures/base-5.1-02.webp" width="700" alt="Base, top side, marked: C30">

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

<a id="base-5.1-03"></a>

### 4. Solder 6 parts of 1 uF: C25 ... C39

**BASE** · `base-5.1-03` · about 15 min · soldering table

They belong to this stage of the list. The order keeps the iron away from parts that are already there.

<img src="pictures/base-5.1-03.webp" width="700" alt="Base, top side, marked: C25, C26, C33, C34, C36, C39">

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

<a id="base-5.1-04"></a>

### 5. Solder C90 (470 pF)

**BASE** · `base-5.1-04` · about 5 min · soldering table

It belongs to this stage of the list.

<img src="pictures/base-5.1-04.webp" width="700" alt="Base, top side, marked: C90">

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

<a id="base-5.1-05"></a>

### 6. Solder R97 (10 kohm)

**BASE** · `base-5.1-05` · about 5 min · soldering table

It belongs to this stage of the list.

<img src="pictures/base-5.1-05.webp" width="700" alt="Base, top side, marked: R97">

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

<a id="base-5.2-01"></a>

### 7. Solder R80 (0 ohm)

**BASE** · `base-5.2-01` · about 5 min · soldering table

It tells the first chip select to the base.

<img src="pictures/base-5.2-01.webp" width="700" alt="Base, top side, marked: R80">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R80` | 1 | 0R link | `RC0805JR-070RL` |

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - The base gets `R80`. `R81` stays empty. Never both.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `RC0805JR-070RL`.
- [ ] Measure it on the table: about 0 ohm.
- [ ] Solder it to `R80`.
- [ ] Measure it on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It reads below 1 ohm.
- [ ] It lies flat and straight. Both ends have a hollow curve of solder.
- [ ] `R81` is empty.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-5.3-01"></a>

### 8. Solder C29 (22 uF), size 1210

**BASE** · `base-5.3-01` · about 5 min · soldering table

It holds the 4.5 V reference of `U1`. It comes last here because it is tall.

<img src="pictures/base-5.3-01.webp" width="700" alt="Base, top side, marked: C29">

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

<a id="base-5.3-02"></a>

### 9. Clean the board and look at it

**BASE** · `base-5.3-02` · about 15 min · soldering table

Old flux can conduct a little and hides bad joints.

<img src="pictures/base-5.3-02.webp" width="700" alt="Clean the board and look at it">

- [ ] Put alcohol on the joints of this stage.
- [ ] Brush them in one direction.
- [ ] Dab the board with a cloth without fluff.
- [ ] Repeat it until nothing sticks.
- [ ] Let it dry.
- [ ] Look at every joint with the magnifier.

**Look**

- [ ] No solder ball lies between the legs of `U1`.
- [ ] No solder ball lies between two pads.

<a id="base-5.3-03"></a>

### 10. Measure stage 5

**BASE** · `base-5.3-03` · about 10 min · soldering table

A bridge at `U1` shows here as a low number.

<img src="pictures/base-5.3-03.webp" width="700" alt="Base, top side, marked: U1">

> [!WARNING]
> - Far below the limit means a bridge at `U1`. Look there first.

- [ ] Lay the board on the mat, no lead connected.
- [ ] Take the two readings.

How to do it: [Measuring without power](techniques.md#measure), [film](films/measure.mp4).

**Readings**

Meter: resistance, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-5.3-01` | TP5 | TP1 | 241 ohm | 251.7 ohm | |
| `base-5.3-02` | TP6 | TP1 | 446.4 ohm | 466.1 ohm | |

<details><summary>Where to hold the probes: 2 pictures</summary>

`base-5.3-01`<br><img src="pictures/reading-base-5.3-01.webp" width="460" alt="base-5.3-01: red on TP5, black on TP1">

`base-5.3-02`<br><img src="pictures/reading-base-5.3-02.webp" width="460" alt="base-5.3-02: red on TP6, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-5.3-01`: No bridge at the U1 supply pins.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. If it stays low, there is a bridge from the 5 V supply (AVDD) to ground. Look at the legs of U1 and the parts beside it with the magnifier. No power before it is gone.
  - **Too high:** A resistor on the 5 V supply (AVDD) is missing, wrong, or has an open joint.
  - **Open:** You are not on the right points, or a joint is open.
- `base-5.3-02`: No bridge at the U1 supply pins.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. If it stays low, there is a bridge from the 3.3 V supply (DVDD) to ground. Look at the legs of U1 and the parts beside it with the magnifier. No power before it is gone.
  - **Too high:** A resistor on the 3.3 V supply (DVDD) is missing, wrong, or has an open joint.
  - **Open:** You are not on the right points, or a joint is open.

</details>

**If it is not right**

- One STOP: no power. Look at `U1` with the magnifier, side by side.

## Stage 6: jacks, headers and stacking sockets

<a id="base-6.1-01"></a>

### 11. Solder the 8 jacks

**BASE** · `base-6.1-01` · about 40 min · soldering table

Crooked jacks bend the leads and pull at their joints.

These steps must be done and good: [Measure stage 5](#base-5.3-03).

<img src="pictures/base-6.1-01.webp" width="700" alt="Base, top side, marked: J1, J2, J3, J4, J5, J6, J9, J10">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `J1` `J2` `J3` `J4` `J5` `J6` `J9` `J10` | 8 | 81000000040 | `81000000040` |

**Way round:** The opening looks over the edge of the board, to the left.

> [!WARNING]
> - The legs of the jacks are NOT cut.
> - Two small clamps work, too, if you have them.
> - `J7` and `J8` do not exist on this board. The names jump from `J6` to `J9`.

- [ ] Take 8 jacks, code 81000000040.
- [ ] Put them into `J1`, `J2`, `J3`, `J4`, `J5`, `J6`, `J9`, `J10`, from the top.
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

<a id="base-6.2-01"></a>

### 12. Solder the box header J11

**BASE** · `base-6.2-01` · about 25 min · soldering table

The ribbon goes in here. The missing pin 2 is the key: only the plug with the closed hole fits.

These steps must be done and good: [Measure stage 5](#base-5.3-03).

<img src="pictures/base-6.2-01.webp" width="700" alt="Base, top side, marked: J11">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `J11` | 1 | HOST 2x7 | `BHR-14-VUA` (in the design: `612014235121`) |

**Way round:** The notch goes to the printed notch, to the left.

> [!WARNING]
> - Only pin 2. A wrong pin pulled out ends this part.
> - Do not turn the header over while you count: left and right change places then.
> - No triangle on it? With the opening up and the notch to the left, pin 1 is still the upper left one.
> - Turned round, all signals are wrong and 3.3 V meets a signal.

- [ ] Take the second box header.
- [ ] Push the `HOST` plug of the ribbon into the loose header once to test the fit.
- [ ] Check that the bump fits the notch and the red stripe lands on pin 1.
- [ ] Pull the ribbon plug out again.
- [ ] Hold it with the opening UP and the notch to the LEFT, as in the picture.
- [ ] Find the small triangle on the plastic. It marks pin 1, at the UPPER LEFT.
- [ ] Find pin 2 straight across from pin 1: the UPPER RIGHT pin.
- [ ] Mark it with the pen on the plastic.
- [ ] Keep the opening up.
- [ ] Pull this one pin out from below with pliers.
- [ ] Compare it with the picture again before you solder.
- [ ] Put it into `J11`, notch at the printed notch.
- [ ] Turn the board over.
- [ ] Solder pin 1 and pin 14.
- [ ] Press it down while you melt one joint again.
- [ ] Solder the other pins.
- [ ] Cut the tails to 1.5 mm.

How to do it: [Box header J11 with 14 pins, pin 2 pulled out](techniques.md#header-14), [film](films/header-14.mp4).

**Look**

- [ ] Pin 2 is missing, 13 pins are there.
- [ ] The notch faces left.
- [ ] The plug with the word `EEG` goes in without force.

**If it is not right**

- Turned round and already soldered: do not try to pull it out whole. Cut the plastic, take out pin by pin. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues) first.

<a id="base-6.2-02"></a>

### 13. Solder the pin TP10

**BASE** · `base-6.2-02` · about 5 min · soldering table

The single wire RUN_OK goes here.

These steps must be done and good: [Measure stage 5](#base-5.3-03).

<img src="pictures/base-6.2-02.webp" width="700" alt="Base, top side, marked: TP10">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `TP10` | 1 | 1 PIN | `61300111121` |

> [!WARNING]
> - `TP10` is near `J11`. `SW1` is the wrong place for this wire: it carries the supply.

- [ ] Break one pin off the 1x40 strip.
- [ ] Put the short end into `TP10`, from the top.
- [ ] Turn the board over.
- [ ] Solder it.
- [ ] Cut the tail to 1.5 mm.

How to do it: [Part with wires or pins through the board](techniques.md#through-hole), [film](films/through-hole.mp4).

**Look**

- [ ] It stands upright.
- [ ] The tail is 1.5 mm or shorter.

<a id="base-6.3-01"></a>

### 14. Solder the two long sockets J18 and J19

**BASE** · `base-6.3-01` · about 1 h · soldering table

These 36 pins go through the expansion later. They must stand exactly straight.

[Print the bench worksheets](../docs/LAB_CARDS.pdf) · [Hardware evidence and open checks](../docs/FIRST_BUILD.md)

These steps must be done and good: [Measure stage 5](#base-5.3-03).

<img src="pictures/base-6.3-01.webp" width="700" alt="Base, bottom side, marked: J18, J19">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `J19` | 1 | SSQ-106 | `SSQ-106-03-G-D` |
| `J18` | 1 | SSQ-112 | `SSQ-112-03-G-D` |

> [!WARNING]
> - Use a separate long socket for practice before working on the final pair.
> - Try the joints on a practice board first. Keep solder off the ends of the pins.
> - Keep the results on sheet three of `LAB_CARDS.pdf`.
> - No legs here: they are longer than the sockets, and the sockets would fall out.
> - NEVER cut these pins.
> - About 350 °C and 3 s for each pin. Ground pins sit on wide copper and need the full 3 s to flow cleanly.
> - Keep solder and flux off the outer 6 mm of the pins.

- [ ] Take the sockets SSQ-112-03-G-D and SSQ-106-03-G-D. They have LONG pins.
- [ ] Put both into the board from the top. The bodies are on the top side.
- [ ] Hold both sockets against the board.
- [ ] Turn the board over onto the mat. It rests on the bodies of the sockets, underside up.
- [ ] Solder one pin at each end of `J18`.
- [ ] Solder one pin at each end of `J19`.
- [ ] Look from the side: both bodies lie flat.
- [ ] Slide the GAUGE board over all 36 pins, without force.
- [ ] If it sticks, stop.
- [ ] Check the pins and both rows again. Never force the gauge.
- [ ] Take the gauge off.
- [ ] Solder the other pins.
- [ ] Change from one end to the other.
- [ ] Slide the gauge over once more.
- [ ] Take it off.

How to do it: [Long sockets of the base](techniques.md#sockets-long), [film](films/sockets-long.mp4).

**Look**

- [ ] The practice joints are good and the ends are clean.
- [ ] The gauge glides over all 36 pins by its own weight or with two fingers.
- [ ] The outer 6 mm of every pin is clean and gold.

**If it is not right**

- A body does not lie flat: melt the end joint again while you press.
- Solder on the end of a pin: stop. Take it off with clean braid. Try the gauge again.

<a id="base-6.3-02"></a>

### 15. Clean the board and look at it

**BASE** · `base-6.3-02` · about 15 min · soldering table

Old flux can conduct a little and hides bad joints.

<img src="pictures/base-6.3-02.webp" width="700" alt="Clean the board and look at it">

- [ ] Put alcohol on the joints of this stage.
- [ ] Brush them in one direction.
- [ ] Dab the board with a cloth without fluff.
- [ ] Repeat it until nothing sticks.
- [ ] Let it dry.
- [ ] Look at every joint with the magnifier.

**Look**

- [ ] The pins of the sockets are clean and dry.
- [ ] No solder ball lies between two pads.

<a id="base-6.3-03"></a>

### 16. Measure the finished base

**BASE** · `base-6.3-03` · about 25 min · soldering table

The links and the sockets are new. A short here would meet the expansion later.

These steps must be done and good: [Measure stage 5](#base-5.3-03).

<img src="pictures/base-6.3-03.webp" width="700" alt="Base, top side, marked: J18, R80, R81, R83, R84">

> [!WARNING]
> - For a socket hole, put a thin wire into it and touch the wire.
> - Holes 1 and 2 of `J18` are the supply.

- [ ] Lay the board on the foam, no lead connected.
- [ ] Make sure that no wire is in `J18`.
- [ ] Take the nine readings.

How to do it: [Measuring without power](techniques.md#measure), [film](films/measure.mp4).

**Readings**

Meter: resistance, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-6.3-01` | J18.13 | R80.2 | no lower limit | less than 1 ohm | |
| `base-6.3-02` | J18.14 | R81.2 | 5.212 kohm | 5.447 kohm | |
| `base-6.3-03` | J18.8 | TP6 | 957.9 ohm | 1.001 kohm | |
| `base-6.3-04` | J18.5 | TP9 | 106.7 kohm | 111.5 kohm | |
| `base-6.3-05` | J18.15 | TP3 | 108 kohm | 112.9 kohm | |
| `base-6.3-06` | R83.2 | TP6 | 892.9 ohm | 933.1 ohm | |
| `base-6.3-07` | R84.2 | TP6 | 10.23 kohm | 10.69 kohm | |
| `base-6.3-08` | J18.1 | J18.3 | 42.74 kohm | 44.3 kohm | |
| `base-6.3-09` | J18.5 | J18.8 | 10.29 kohm | 10.75 kohm | |

<details><summary>Where to hold the probes: 9 pictures</summary>

`base-6.3-01`<br><img src="pictures/reading-base-6.3-01.webp" width="460" alt="base-6.3-01: red on J18.13, black on R80.2">

`base-6.3-02`<br><img src="pictures/reading-base-6.3-02.webp" width="460" alt="base-6.3-02: red on J18.14, black on R81.2">

`base-6.3-03`<br><img src="pictures/reading-base-6.3-03.webp" width="460" alt="base-6.3-03: red on J18.8, black on TP6">

`base-6.3-04`<br><img src="pictures/reading-base-6.3-04.webp" width="460" alt="base-6.3-04: red on J18.5, black on TP9">

`base-6.3-05`<br><img src="pictures/reading-base-6.3-05.webp" width="460" alt="base-6.3-05: red on J18.15, black on TP3">

`base-6.3-06`<br><img src="pictures/reading-base-6.3-06.webp" width="460" alt="base-6.3-06: red on R83.2, black on TP6">

`base-6.3-07`<br><img src="pictures/reading-base-6.3-07.webp" width="460" alt="base-6.3-07: red on R84.2, black on TP6">

`base-6.3-08`<br><img src="pictures/reading-base-6.3-08.webp" width="460" alt="base-6.3-08: red on J18.1, black on J18.3">

`base-6.3-09`<br><img src="pictures/reading-base-6.3-09.webp" width="460" alt="base-6.3-09: red on J18.5, black on J18.8">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-6.3-01`: Base: R80 fitted. Expansion: R80 empty.
  - **Too high:** R80 is missing or has an open joint.
  - **Open:** R80 is missing or has an open joint.
- `base-6.3-02`: Expansion: R81 fitted. Base: R81 empty.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge at the parts named in the line above.
  - **Too high:** A part is missing or wrong, or a joint is bad.
  - **Open:** A joint is open, or a probe does not touch the point.
- `base-6.3-03`: Base presence line (R92 on the base, R107 on the expansion).
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge at the parts named in the line above.
  - **Too high:** A part is missing or wrong, or a joint is bad.
  - **Open:** A joint is open, or a probe does not touch the point.
- `base-6.3-04`: Ready return (R106 on the expansion).
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge at the parts named in the line above.
  - **Too high:** A part is missing or wrong, or a joint is bad.
  - **Open:** A joint is open, or a probe does not touch the point.
- `base-6.3-05`: DRDY to the stack (R82 on the expansion).
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge at the parts named in the line above.
  - **Too high:** A part is missing or wrong, or a joint is bad.
  - **Open:** A joint is open, or a probe does not touch the point.
- `base-6.3-06`: Slot code link R83.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge beside R83. Then check that R83 came from the right bag.
  - **Too high:** A joint of R83 is bad, or R83 came from the wrong bag.
  - **Open:** A joint of R83 is open, or a probe does not touch.
- `base-6.3-07`: Slot code link R84.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge beside R84. Then check that R84 came from the right bag.
  - **Too high:** A joint of R84 is bad, or R84 came from the wrong bag.
  - **Open:** A joint of R84 is open, or a probe does not touch.
- `base-6.3-08`: VBAT to ground at the stack socket, no bridge.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. If it stays low, there is a bridge from the input supply (VBAT) to ground. Look at the pins of J18 with the magnifier. No power before it is gone.
  - **Too high:** A resistor on the input supply (VBAT) is missing, wrong, or has an open joint.
  - **Open:** You are not on the right points, or a joint is open.
- `base-6.3-09`: Wire for the base used alone is not left in.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge at the parts named in the line above.
  - **Too high:** A part is missing or wrong, or a joint is bad.
  - **Open:** A joint is open, or a probe does not touch the point.

</details>

**If it is not right**

- One STOP: no power. Do what the reading says.

## Build the dummy source for Test C and Test G

<a id="base-C0-01"></a>

### 17. Build the socket board of the dummy source

**BASE** · `base-C0-01` · about 1 h · soldering table

During the tests you exchange these resistors about twenty times. With sockets you need no iron there.

<img src="pictures/base-C0-01.webp" width="700" alt="The socket board of the dummy source: two strips with 20 holes, S above, names below.">

> [!WARNING]
> - The pins of the second strip are NOT joined to each other, only the three `TP1`.
> - `X1` to `X6` stay empty until the stack.

- [ ] Take a small perfboard and two socket strips 1x20.
- [ ] Put both strips on it, side by side, 4 holes (10 mm) apart.
- [ ] Solder all pins.
- [ ] Write S beside the first strip.
- [ ] Solder one bare wire along all 20 pins of strip S, on the underside. This is the star point S.
- [ ] Write the names beside the second strip, from left to right: `J1` to `J6`, `J9`, `J10`, `X1` to `X6`, `TP5`, `TP1`, `TP1`, `TP1`, `GEN`. The last hole stays free.
- [ ] Join the three pins `TP1` with a bare wire, on the underside.
- [ ] Solder a wire of 10 cm to each of the pins `J1` to `J6`, `J9` and `J10`.
- [ ] Strip 15 mm at the free end of each.
- [ ] Solder a wire of 40 cm with a small clip to pin `TP5`.
- [ ] Solder a wire of 40 cm with a small clip to pin `TP1`.
- [ ] Solder a wire of 40 cm to pin `GEN`.
- [ ] Write the names on these three wires.

How to do it: [Part with wires or pins through the board](techniques.md#through-hole), [film](films/through-hole.mp4).

**Look**

- [ ] Any two holes of S read below 1 ohm.
- [ ] Every named hole is open to S and to its neighbour. Only the three `TP1` are joined.
- [ ] A resistor goes into both strips and out again with two fingers.

**If it is not right**

- A lead of a resistor is loose in a hole: bend its end a little.

<a id="base-C0-02"></a>

### 18. Put the parts into the dummy source and close its box

**BASE** · `base-C0-02` · about 1 h · soldering table

It takes the place of the body. No test in this guide ever uses a person or an animal.

These steps must be done and good: [Build the socket board of the dummy source](#base-C0-01).

<img src="pictures/base-C0-02.webp" width="700" alt="The dummy source: star point S, eight times 10 kohm to J1-J6, J9, J10, 100 kohm to TP5, 100 kohm and 1 uF to TP1, 10 Mohm to the generator input, metal box joined with TP1.">

> [!WARNING]
> - **No electrode lead touches a person or an animal, not even for a moment.**
> - Do not cut the electrode leads.
> - No hole in the cup? Wind the bare end tightly around the cup and hold it with tape. Then measure it.
> - The generator is NOT connected now.

- [ ] Bend the ends of eight 10 kohm resistors, 10 mm apart.
- [ ] Plug one from S to each of `J1` to `J6`, `J9` and `J10`.
- [ ] Plug a 100 kohm resistor from S to `TP5`.
- [ ] Plug the second 100 kohm resistor from S to the first `TP1`.
- [ ] Plug a 1 uF capacitor from S to the second `TP1`.
- [ ] Plug the 10 Mohm resistor from S to `GEN`.
- [ ] Drill two holes into a small metal box, one for the leads and one for the three wires.
- [ ] Put tape on the inside of the box, so that nothing touches the metal.
- [ ] Scratch one small spot inside the box down to the bare metal.
- [ ] Press a bare end of a wire from `TP1` onto this spot, with a small screw or strong tape.
- [ ] Lay the board into the box.
- [ ] Push the bare end of each wire through the hole in the cup of one electrode lead.
- [ ] Twist it tight.
- [ ] Put tape around each cup, so that no cup touches another one.
- [ ] Lead the electrode leads out through the hole.
- [ ] Write its name on the plug of each lead.
- [ ] Twist the leads together.

**Look**

- [ ] Each lead reads about 10 kohm from its plug to S.
- [ ] S reads about 100 kohm to the clip `TP5` and about 100 kohm to the clip `TP1`.
- [ ] The box reads below 1 ohm to the clip `TP1`.

**If it is not right**

- A lead reads open: the wire is loose at the cup, or the resistor is not in its hole.

<a id="base-C0-03"></a>

### 19. Make three small test parts

**BASE** · `base-C0-03` · about 25 min · soldering table

Tests C6, F1, F2 and G need them. Then no iron is needed at the measuring table.

<img src="pictures/base-C0-03.webp" width="700" alt="Three small test parts: 100 ohm with one clip, 10 kohm with a wire and a clip, 1 nF with two clips.">

> [!WARNING]
> - Do not take the 100 ohm out of the interrupter as long as Test A of a board is still open.

- [ ] Push a piece of sleeve onto each wire before you solder it.
- [ ] Solder a small clip to one end of a 100 ohm resistor.
- [ ] Write `100 ohm` on it.
- [ ] Solder a wire of 40 cm to one end of a 10 kohm resistor.
- [ ] Solder a small clip to the other end of this wire.
- [ ] Write `PULL` on it. The bare end of the resistor goes into a hole of S later.
- [ ] Solder a small clip to both ends of a 1 nF capacitor.
- [ ] Slide the sleeve over all joints.
- [ ] Put 100 pF and three resistors of 200 kohm into the same bag.

**Look**

- [ ] The first one reads about 100 ohm, `PULL` about 10 kohm.
- [ ] The bag holds seven things: 100 ohm, `PULL`, 1 nF, 100 pF and three times 200 kohm.

---

Before: [11. Test B of the base](11-test-b.md) | [All pages](README.md) | Next: [13. Test C and Test G of the base](13-test-c.md)
