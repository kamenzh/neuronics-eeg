# 8. Stages 0 and 1 of both boards

Before: [7. Tools for the tests](07-test-tools.md) | [All pages](README.md) | Next: [9. Test A of both boards](09-test-a.md)

First the base, then the expansion.

| | |
| --- | --- |
| Steps | 64 |
| Time | 10 h 37 min at the soldering table. Estimated, not measured. Take more time if you need it. |
| Before this page | [4. Check the parts and choose the boards](04-check-parts.md), [5. Practice](05-practice.md) |

> [!CAUTION]
> **Stops on this page:**
> - `U23` only after all nine readings of its empty pads are GOOD. Step: [Solder U23](#base-1.2-01), [Solder U23](#expansion-1.2-01).

**Electrodes stay off people and animals.** `R155` is a place on the board, `U23.3` is pad 3 of `U23`. The part numbers are in [Order the parts](02-parts.md).

<details><summary><b>The 64 steps of this page</b></summary>

1. [Mark board 1 as BASE](#base-0-01)
2. [Measure the bare board](#base-0-02)
3. [Try the big parts in the holes](#base-0-03)
4. [Solder C117 (1 uF)](#base-1.1-01)
5. [Solder C120 (4.7 nF)](#base-1.1-02)
6. [Solder R155 (47 kohm)](#base-1.1-03)
7. [Solder R156 (14.3 kohm)](#base-1.1-04)
8. [Solder R157 (100 kohm)](#base-1.1-05)
9. [Solder R158 (95.3 kohm)](#base-1.1-06)
10. [Solder R166 (2.4 Mohm)](#base-1.1-07)
11. [Solder C118 (220 nF)](#base-1.1-08)
12. [Solder C119 (47 nF)](#base-1.1-09)
13. [Clean around U23](#base-1.1-10)
14. [The most important readings: the empty pads of U23](#base-1.1-11)
15. [Solder U23](#base-1.2-01)
16. [Solder U2](#base-1.3-01)
17. [Solder U3](#base-1.3-02)
18. [Solder 4 diodes PMEG2010ER: D21, D22, D19, D20](#base-1.3-03)
19. [Solder 2 parts of 3.3 ohm: R159, R165, size 1206](#base-1.3-04)
20. [Solder 3 parts of 4.7 uF: C20, C22, C21](#base-1.3-05)
21. [Solder 2 parts of 10 uF: C23, C37](#base-1.3-06)
22. [Solder C104 (22 uF), size 1210](#base-1.3-07)
23. [Solder 2 parts of 499 ohm: R50, R52](#base-1.3-08)
24. [Solder 2 parts of 1 kohm: R51, R109](#base-1.3-09)
25. [Solder the ground pins TP1 and TP16](#base-1.4-01)
26. [Solder D10 (SS14)](#base-1.5-01)
27. [Solder the two-pin header SW1](#base-1.5-02)
28. [Solder the supply connector J12](#base-1.5-03)
29. [Solder the fuse F1](#base-1.5-04)
30. [Clean the board and look at it](#base-1.5-05)
31. [Measure the power section](#base-1.5-06)
32. [Solder the five hooks for the probes](#base-A1-01)
33. [Solder a wire below SW1](#base-A1-02)
34. [Put the base into a safe box](#base-A1-03)
35. [Mark board 2 as EXPANSION](#expansion-0-01)
36. [Measure the bare board](#expansion-0-02)
37. [Try the big parts in the holes](#expansion-0-03)
38. [Solder C117 (1 uF)](#expansion-1.1-01)
39. [Solder C120 (4.7 nF)](#expansion-1.1-02)
40. [Solder R155 (47 kohm)](#expansion-1.1-03)
41. [Solder R156 (14.3 kohm)](#expansion-1.1-04)
42. [Solder R157 (100 kohm)](#expansion-1.1-05)
43. [Solder R158 (95.3 kohm)](#expansion-1.1-06)
44. [Solder R166 (2.4 Mohm)](#expansion-1.1-07)
45. [Solder C118 (220 nF)](#expansion-1.1-08)
46. [Solder C119 (47 nF)](#expansion-1.1-09)
47. [Clean around U23](#expansion-1.1-10)
48. [The most important readings: the empty pads of U23](#expansion-1.1-11)
49. [Solder U23](#expansion-1.2-01)
50. [Solder U2](#expansion-1.3-01)
51. [Solder U3](#expansion-1.3-02)
52. [Solder 4 diodes PMEG2010ER: D21, D22, D19, D20](#expansion-1.3-03)
53. [Solder 2 parts of 3.3 ohm: R159, R165, size 1206](#expansion-1.3-04)
54. [Solder 3 parts of 4.7 uF: C20, C22, C21](#expansion-1.3-05)
55. [Solder 2 parts of 10 uF: C23, C37](#expansion-1.3-06)
56. [Solder C104 (22 uF), size 1210](#expansion-1.3-07)
57. [Solder 2 parts of 499 ohm: R50, R52](#expansion-1.3-08)
58. [Solder R109 (1 kohm)](#expansion-1.3-09)
59. [Solder the ground pins TP1 and TP16](#expansion-1.4-01)
60. [Solder one pin into the lower hole of SW1](#expansion-1.5-01)
61. [Clean the board and look at it](#expansion-1.5-02)
62. [Measure the power section](#expansion-1.5-03)
63. [Solder the five hooks for the probes](#expansion-A1-01)
64. [Put the expansion into a safe box](#expansion-A1-02)

</details>

<details><summary><b>What lies on the table</b></summary>

| Thing | What for | If you have none |
| --- | --- | --- |
| Pen and a fine paint marker | For notes and marks. | Nail polish for the marks. |
| Multimeter with capacitance and 10 Mohm range | For about 400 readings. | Nothing. |
| Four spacers M3 x 12 mm with a stud | Feet of one board and the distance of the stack. | Nothing: the 12 mm must be right. |
| Two tweezers, one straight, one bent | They hold the small parts. | One fine pair. |
| Soldering iron with a set temperature, fine chisel tip and a thinner tip | All joints. | Nothing. An iron without a set temperature is too hot. |
| Solder wire Chip Quik SMD2SW.015, 60/40, 0.38 mm | All joints. | Another thin 60/40 wire with flux inside. No lead-free wire. |
| Flux gel, no-clean | It makes solder flow. Without it the 64 legs do not work. | Nothing. |
| Magnifier 10x | You check every joint and read the prints with it. | The camera of a phone, very close. |
| Alcohol (isopropyl), brush and cloth without fluff | It takes the flux away. | Nothing. No petrol, no perfume. |
| Wrist strap against static charge | It protects the chips from sparks. | Touch bare metal of a heater often. That is worse. |
| Small side cutters | They cut wires. | Sharp nail clippers for thin wire. |
| Caliper | It measures lengths and the gap of the stack. | Nothing for the gap. |
| Goggles | Cut leads fly into the eyes. | Your own glasses. |
| Pin strip 1x40, 2.54 mm, pins 0.64 mm square | It gives the seven single pins. | Single pins `61300111121`. |
| Bare wire, about 0.5 mm | Links, hooks and thin wires for socket holes. | A stripped wire of the network cable. |
| Shrink sleeve or insulating sleeve | It covers bare wires. | The empty insulation of a wire. |
| Thin insulated wire | Connections and the wire at `SW1`. | One wire of the network cable. |
| Bags for electronics and stiff boxes | For moving and storing the boards. | The bags of the chips and a lunch box. |
| Four nuts M3 and four washers | They hold the spacers. | Nothing. |

</details>

<a id="base-0-01"></a>

### 1. Mark board 1 as BASE

**BASE** · `base-0-01` · about 5 min · soldering table

Both boards look the same when they are bare. The parts are different.

These steps must be done and good: [Choose the two flattest boards](04-check-parts.md#board-02).

<img src="pictures/base-0-01.webp" width="700" alt="Mark board 1 as BASE">

- [ ] Take the bare board with the label 1.
- [ ] Find the print with the two boxes BASE and EXPANSION.
- [ ] Tick the box BASE, TOP OF STACK with a pen that does not wash off.
- [ ] Take the box of stage 1.

**Look**

- [ ] Exactly one box has a tick.

<a id="base-0-02"></a>

### 2. Measure the bare board

**BASE** · `base-0-02` · about 10 min · soldering table

A short in the bare board would be blamed on your solder later.

<img src="pictures/base-0-02.webp" width="700" alt="Base, top side, marked: TP5, TP6, TP20, SW1, TP1">

> [!WARNING]
> - Do not touch both tips with your fingers. You would measure yourself.

- [ ] Lay the board on the mat, top side up.
- [ ] Set the meter to the highest range of resistance.
- [ ] Take the six readings.

How to do it: [Measuring without power](techniques.md#measure), [film](films/measure.mp4).

**Readings**

Meter: resistance, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-0-01` | TP5 | TP1 | 1 Mohm | open (OL) | |
| `base-0-02` | TP6 | TP1 | 1 Mohm | open (OL) | |
| `base-0-03` | TP20 | TP1 | 1 Mohm | open (OL) | |
| `base-0-04` | SW1.2 | TP1 | 1 Mohm | open (OL) | |
| `base-0-05` | TP5 | TP6 | 1 Mohm | open (OL) | |
| `base-0-06` | TP20 | SW1.2 | 1 Mohm | open (OL) | |

<details><summary>Where to hold the probes: 7 pictures</summary>

`base-0-01`<br><img src="pictures/reading-base-0-01.webp" width="460" alt="base-0-01: red on TP5, black on TP1">

`base-0-02`<br><img src="pictures/reading-base-0-02.webp" width="460" alt="base-0-02: red on TP6, black on TP1">

`base-0-03`<br><img src="pictures/reading-base-0-03.webp" width="460" alt="base-0-03: red on TP20, black on TP1">

`base-0-04`<br><img src="pictures/reading-base-0-04.webp" width="460" alt="base-0-04: red on SW1.2, black on TP1">

`base-0-04`<br><img src="pictures/reading-base-0-04-2.webp" width="460" alt="base-0-04: red on SW1.2, black on TP1">

`base-0-05`<br><img src="pictures/reading-base-0-05.webp" width="460" alt="base-0-05: red on TP5, black on TP6">

`base-0-06`<br><img src="pictures/reading-base-0-06.webp" width="460" alt="base-0-06: red on TP20, black on SW1.2">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-0-01`: AVDD copper free of shorts on the bare board.
  - **Too low:** The bare board has a short. Put this board away and take another one. Do not solder on it.
- `base-0-02`: DVDD copper free of shorts on the bare board.
  - **Too low:** The bare board has a short. Put this board away and take another one. Do not solder on it.
- `base-0-03`: Switched supply free of shorts on the bare board.
  - **Too low:** The bare board has a short. Put this board away and take another one. Do not solder on it.
- `base-0-04`: VBAT free of shorts on the bare board.
  - **Too low:** The bare board has a short. Put this board away and take another one. Do not solder on it.
- `base-0-05`: The two supply rails do not touch.
  - **Too low:** The bare board has a short. Put this board away and take another one. Do not solder on it.
- `base-0-06`: No copper around U23.
  - **Too low:** The bare board has a short. Put this board away and take another one. Do not solder on it.

</details>

**If it is not right**

- One reading is not open: do not solder on this board. Take the GAUGE board instead, and use this one as gauge.

<a id="base-0-03"></a>

### 3. Try the big parts in the holes

**BASE** · `base-0-03` · about 15 min · soldering table

If a part does not fit, you want to know it while the board is still empty.

<img src="pictures/base-0-03.webp" width="700" alt="Base, top side, marked: J18, J19, J11, J12, F1, J1">

> [!WARNING]
> - If a socket needs force, STOP. Nobody has tried this fit yet. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues) first.
> - Do not touch the long pins of the sockets near their ends. They must stay straight and clean.

- [ ] Work without solder and without force.
- [ ] Put in both long sockets, look, take it out again.
- [ ] Put in `J11`, look, take it out again.
- [ ] Put in `J12`, look, take it out again.
- [ ] Put in `F1`, look, take it out again.
- [ ] Put in one jack, look, take it out again.
- [ ] Put the stud of one 12 mm spacer into each corner hole, one after the other.

**Look**

- [ ] Every part went in and out with two fingers.

**If it is not right**

- One pin jams: is it bent? Straighten it with the tweezers. Try once more. Then stop.

<a id="base-1.1-01"></a>

### 4. Solder C117 (1 uF)

**BASE** · `base-1.1-01` · about 5 min · soldering table

It keeps the input of the switch `U23` quiet.

<img src="pictures/base-1.1-01.webp" width="700" alt="Base, top side, marked: C117">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `C117` | 1 | 1uF 25V | `C0805C105K3RACTU` |

> [!WARNING]
> - It has no print. Do not lay it beside another capacitor.
> - It must be measured alone. The resistors beside it can falsify the reading later.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `C0805C105K3RACTU`.
- [ ] Measure it on the table: about 1 uF.
- [ ] Solder it to `C117`.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It lies flat and straight. Both ends have a hollow curve of solder.
- [ ] Take the reading now, before the next part.

**Readings**

Meter: capacitance, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-1.1-07` | U23.4<br><sub>Measure it before R155 and R156 go on. Beside them some meters read too high.</sub> | U23.1 | 850 nF | 1.15 uF | |

<details><summary>Where to hold the probes: 1 picture</summary>

`base-1.1-07`<br><img src="pictures/reading-base-1.1-07.webp" width="460" alt="base-1.1-07: red on U23.4, black on U23.1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-1.1-07`: C117 = 1 uF.
  - **Too low:** Wrong capacitor in the place of C117, or a joint of C117 is open. Look at both joints with the magnifier. Then compare the bag.
  - **Too high:** Wrong capacitor in the place of C117, or a resistor beside it disturbs the meter. Take C117 off and measure it on the table.
  - **Open:** A joint of C117 is open, or a probe does not touch.

</details>

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-1.1-02"></a>

### 5. Solder C120 (4.7 nF)

**BASE** · `base-1.1-02` · about 5 min · soldering table

It holds `U23` off long enough after an interruption. Without it `U1` is not protected.

<img src="pictures/base-1.1-02.webp" width="700" alt="Base, top side, marked: C120">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `C120` | 1 | 4.7nF 50V C0G | `GRM2165C1H472JA01D` (in the design: `C0805C472J5GACTU`) |

> [!WARNING]
> - It has no print. Do not lay it beside another capacitor.
> - It is 4.7 nF. `C119` is 47 nF. They look the same. Only the bag tells them apart.
> - It sits 3 mm from the edge of the board, right above `R157`.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `GRM2165C1H472JA01D`.
- [ ] Measure it on the table: about 4.7 nF.
- [ ] Solder it to `C120`.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It lies flat and straight. Both ends have a hollow curve of solder.
- [ ] Take the reading now, before the next part.

**Readings**

Meter: capacitance, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-1.1-08` | U23.3<br><sub>Measure it before R157 goes on. Beside 100 kohm many meters read too high.</sub> | U23.6 | 3.995 nF | 5.405 nF | |

<details><summary>Where to hold the probes: 1 picture</summary>

`base-1.1-08`<br><img src="pictures/reading-base-1.1-08.webp" width="460" alt="base-1.1-08: red on U23.3, black on U23.6">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-1.1-08`: C120 = 4.7 nF, not 47 nF.
  - **Too low:** Wrong capacitor in the place of C120, or a joint of C120 is open. Look at both joints with the magnifier. Then compare the bag.
  - **Too high:** Wrong capacitor in the place of C120, or a resistor beside it disturbs the meter. Take C120 off and measure it on the table.
  - **Open:** A joint of C120 is open, or a probe does not touch.

</details>

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-1.1-03"></a>

### 6. Solder R155 (47 kohm)

**BASE** · `base-1.1-03` · about 5 min · soldering table

With `R156` it sets the voltage at which the board switches on.

<img src="pictures/base-1.1-03.webp" width="700" alt="Base, top side, marked: R155">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R155` | 1 | 47k | `RC0805FR-0747KL` |

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `RC0805FR-0747KL`.
- [ ] Measure it on the table: about 47 kohm.
- [ ] Solder it to `R155`.
- [ ] Measure it on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It reads about 47 kohm on the board.
- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-1.1-04"></a>

### 7. Solder R156 (14.3 kohm)

**BASE** · `base-1.1-04` · about 5 min · soldering table

With `R155` it sets the voltage at which the board switches on.

<img src="pictures/base-1.1-04.webp" width="700" alt="Base, top side, marked: R156">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R156` | 1 | 14.3k | `RT0805BRD0714K3L` |

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - `R155` is 47 kohm, `R156` is 14.3 kohm. If they are exchanged, the board switches on near 4.3 V.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `RT0805BRD0714K3L`.
- [ ] Measure it on the table: about 14.3 kohm.
- [ ] Solder it to `R156`.
- [ ] Measure it on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It reads about 14.3 kohm on the board.
- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-1.1-05"></a>

### 8. Solder R157 (100 kohm)

**BASE** · `base-1.1-05` · about 5 min · soldering table

It is the pull-up of the fault pin of `U23`.

<img src="pictures/base-1.1-05.webp" width="700" alt="Base, top side, marked: R157">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R157` | 1 | 100k | `RC0805FR-13100KL` |

> [!WARNING]
> - There are two bags with 100 kohm. Here it is the ordinary type, `RC0805FR-13100KL`.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `RC0805FR-13100KL`.
- [ ] Measure it on the table: about 100 kohm.
- [ ] Solder it to `R157`.
- [ ] Measure it on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It reads about 100 kohm on the board.
- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-1.1-06"></a>

### 9. Solder R158 (95.3 kohm)

**BASE** · `base-1.1-06` · about 5 min · soldering table

It sets the current limit of `U23`.

<img src="pictures/base-1.1-06.webp" width="700" alt="Base, top side, marked: R158">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R158` | 1 | 95.3k | `RC0805FR-0795K3L` |

> [!WARNING]
> - 95.3 kohm, not 95.3 ohm.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `RC0805FR-0795K3L`.
- [ ] Measure it on the table: about 95.3 kohm.
- [ ] Solder it to `R158`.
- [ ] Measure it on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It reads about 95.3 kohm on the board.
- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-1.1-07"></a>

### 10. Solder R166 (2.4 Mohm)

**BASE** · `base-1.1-07` · about 5 min · soldering table

It keeps the voltage on `C119` low, so that it empties fast.

<img src="pictures/base-1.1-07.webp" width="700" alt="Base, top side, marked: R166">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R166` | 1 | 2.4M | `RC0805FR-072M4L` |

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `RC0805FR-072M4L`.
- [ ] Measure it on the table: about 2.4 Mohm.
- [ ] Solder it to `R166`.
- [ ] Measure it on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It reads about 2.4 Mohm on the board.
- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-1.1-08"></a>

### 11. Solder C118 (220 nF)

**BASE** · `base-1.1-08` · about 5 min · soldering table

It keeps the output of `U23` quiet.

<img src="pictures/base-1.1-08.webp" width="700" alt="Base, top side, marked: C118">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `C118` | 1 | 220nF 50V | `C0805C224K5RACTU` |

> [!WARNING]
> - It has no print. Do not lay it beside another capacitor.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `C0805C224K5RACTU`.
- [ ] Measure it on the table: about 220 nF.
- [ ] Solder it to `C118`.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-1.1-09"></a>

### 12. Solder C119 (47 nF)

**BASE** · `base-1.1-09` · about 5 min · soldering table

It makes the supply rise slowly. Without it the board seems to work, but `U1` is not protected.

<img src="pictures/base-1.1-09.webp" width="700" alt="Base, top side, marked: C119">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `C119` | 1 | 47nF 50V | `C0805C473K5RACTU` |

> [!WARNING]
> - It has no print. Do not lay it beside another capacitor.
> - It is 47 nF. `C120` is 4.7 nF. If they are exchanged, `U1` is not protected.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `C0805C473K5RACTU`.
- [ ] Measure it on the table: about 47 nF.
- [ ] Solder it to `C119`.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-1.1-10"></a>

### 13. Clean around U23

**BASE** · `base-1.1-10` · about 15 min · soldering table

A film of old flux of about 10 Mohm already weakens the switch.

<img src="pictures/base-1.1-10.webp" width="700" alt="Base, top side, marked: C117, C118, C119, C120, R155, R156, R157, R158, R166">

> [!WARNING]
> - This is the most important place to clean on the whole board.

- [ ] Put alcohol on the nine small parts around `U23`.
- [ ] Brush them.
- [ ] Dab the board dry.
- [ ] Do it a second time.
- [ ] Wait 10 minutes.

**Look**

- [ ] No shine and no white powder is left between the parts.

<a id="base-1.1-11"></a>

### 14. The most important readings: the empty pads of U23

**BASE** · `base-1.1-11` · about 25 min · soldering table

These readings are the only proof that `C119`, `R166` and the resistors are right. Later the board would seem to run with a wrong part.

These steps must be done and good: [Solder C117 (1 uF)](#base-1.1-01), [Solder C120 (4.7 nF)](#base-1.1-02).

<img src="pictures/base-1.1-11.webp" width="700" alt="Base, top side, marked: C117, C118, C119, C120, R155, R156, R157, R158, R166">

> [!WARNING]
> - Pad 1 is at the upper left. The numbers go down on the left side: 1, 2, 3, 4. On the right side they go up: 5 is at the bottom, 8 at the top.
> - For 2.4 Mohm: do not touch the tips. Wait some seconds.

- [ ] Make sure that `U23` is not on the board.
- [ ] Read the two pad numbers of the reading aloud.
- [ ] Hold the probes on these two pads.
- [ ] Wait until the number is steady.
- [ ] Write it down.
- [ ] Do the same for all seven readings.

How to do it: [Measuring without power](techniques.md#measure), [film](films/measure.mp4).

**Readings**

Meter: resistance, power off. Meter: capacitance, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-1.1-01` | U23.3 | U23.4 | 45.97 kohm | 48.04 kohm | |
| `base-1.1-02` | U23.3 | U23.1 | 14.11 kohm | 14.49 kohm | |
| `base-1.1-03` | U23.3 | U23.6 | 97.81 kohm | 102.2 kohm | |
| `base-1.1-04` | U23.7 | U23.8 | 93.21 kohm | 97.41 kohm | |
| `base-1.1-05` | U23.2<br><sub>Needs a meter range above 2.4 Mohm. Wait until C119 has charged.</sub> | U23.1 | 2.347 Mohm | 2.453 Mohm | |
| `base-1.1-06` | U23.2 | U23.1 | 39.95 nF | 54.05 nF | |
| `base-1.1-09` | U23.5 | U23.8 | 187 nF | 253 nF | |

<details><summary>Where to hold the probes: 6 pictures</summary>

`base-1.1-01`<br><img src="pictures/reading-base-1.1-01.webp" width="460" alt="base-1.1-01: red on U23.3, black on U23.4">

`base-1.1-02`<br><img src="pictures/reading-base-1.1-02.webp" width="460" alt="base-1.1-02: red on U23.3, black on U23.1">

`base-1.1-03`<br><img src="pictures/reading-base-1.1-03.webp" width="460" alt="base-1.1-03: red on U23.3, black on U23.6">

`base-1.1-04`<br><img src="pictures/reading-base-1.1-04.webp" width="460" alt="base-1.1-04: red on U23.7, black on U23.8">

`base-1.1-05`, `base-1.1-06`<br><img src="pictures/reading-base-1.1-05.webp" width="460" alt="base-1.1-05, base-1.1-06: red on U23.2, black on U23.1">

`base-1.1-09`<br><img src="pictures/reading-base-1.1-09.webp" width="460" alt="base-1.1-09: red on U23.5, black on U23.8">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-1.1-01`: R155 = 47 kohm.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge beside R155. Then check that R155 came from the right bag.
  - **Too high:** A joint of R155 is bad, or R155 came from the wrong bag.
  - **Open:** A joint of R155 is open, or a probe does not touch.
- `base-1.1-02`: R156 = 14.3 kohm, not swapped with R155.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge beside R156. Then check that R156 came from the right bag.
  - **Too high:** A joint of R156 is bad, or R156 came from the wrong bag.
  - **Open:** A joint of R156 is open, or a probe does not touch.
- `base-1.1-03`: R157 = 100 kohm.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge beside R157. Then check that R157 came from the right bag.
  - **Too high:** A joint of R157 is bad, or R157 came from the wrong bag.
  - **Open:** A joint of R157 is open, or a probe does not touch.
- `base-1.1-04`: R158 = 95.3 kohm, not 95.3 ohm.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge beside R158. Then check that R158 came from the right bag.
  - **Too high:** A joint of R158 is bad, or R158 came from the wrong bag.
  - **Open:** A joint of R158 is open, or a probe does not touch.
- `base-1.1-05`: R166 = 2.4 Mohm.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge beside R166. Then check that R166 came from the right bag.
  - **Too high:** A joint of R166 is bad, or R166 came from the wrong bag.
  - **Open:** A joint of R166 is open, or a probe does not touch.
- `base-1.1-06`: C119 = 47 nF.
  - **Too low:** Wrong capacitor in the place of C119, or a joint of C119 is open. Look at both joints with the magnifier. Then compare the bag.
  - **Too high:** Wrong capacitor in the place of C119, or a resistor beside it disturbs the meter. Take C119 off and measure it on the table.
  - **Open:** A joint of C119 is open, or a probe does not touch.
- `base-1.1-09`: C118 = 220 nF.
  - **Too low:** Wrong capacitor in the place of C118, or a joint of C118 is open. Look at both joints with the magnifier. Then compare the bag.
  - **Too high:** Wrong capacitor in the place of C118, or a resistor beside it disturbs the meter. Take C118 off and measure it on the table.
  - **Open:** A joint of C118 is open, or a probe does not touch.

</details>

**If it is not right**

- One STOP: no `U23` yet. Do what the reading says. Then take all seven again.

<a id="base-1.2-01"></a>

### 15. Solder U23

**BASE** · `base-1.2-01` · about 20 min · soldering table

It is the electronic switch of the supply. It rises slowly and switches off fast.

> [!CAUTION]
> **Stop. First this:** `U23` only after all nine readings of its empty pads are GOOD.
>
> These steps must be done and good: [The most important readings: the empty pads of U23](#base-1.1-11).

<img src="pictures/base-1.2-01.webp" width="700" alt="Base, top side, marked: U23">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `U23` | 1 | TPS25921ADR | `TPS25921AD` (in the design: `TPS25921ADR`) |

**Way round:** The dot on the chip goes to the printed triangle: UPPER LEFT.

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - It must say `25921A`. The type `25921L` is wrong: it does not switch on again by itself.
> - Check first: all readings of the last step are GOOD. After this chip you cannot measure its pads alone any more.
> - If the print shows something else, stop. Look it up before you solder.
> - Work quickly around `C119` and `C120`. Do not push them.

- [ ] Put on the wrist strap.
- [ ] Take one piece out of the bag `TPS25921AD`.
- [ ] Read its print with the magnifier: 25921A.
- [ ] Find the dot on the chip.
- [ ] Turn the chip until the dot is at the upper left.
- [ ] Solder it to `U23`.
- [ ] Look at every leg with the magnifier.

How to do it: [Chip with 8 to 20 legs in two rows](techniques.md#chip-legs), [film](films/chip-legs.mp4).

**Look**

- [ ] All 8 legs have solder. No two neighbours are joined.
- [ ] The dot is at the triangle, upper left.

**If it is not right**

- A bridge: flux, then braid. Clean and look again.
- A leg without solder: flux, then touch it once with a little solder on the tip.
- Turned the wrong way: take it off with hot air, or with much solder on both sides. Heat it only once.

<a id="base-1.3-01"></a>

### 16. Solder U2

**BASE** · `base-1.3-01` · about 12 min · soldering table

It makes the 5 V for the analog side of `U1`.

<img src="pictures/base-1.3-01.webp" width="700" alt="Base, top side, marked: U2">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `U2` | 1 | TPS7A2450DBVR | `TPS7A2450DBVR` |

**Way round:** It fits only one way: the two sides have a different number of legs.

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - `U2` is `1XGF`, `U3` is `1XHF`. One letter. If you exchange them, `U1` gets the wrong voltage and dies later.
> - If the print shows something else, stop. Look it up before you solder.

- [ ] Put on the wrist strap.
- [ ] Take one piece out of the bag `TPS7A2450DBVR`.
- [ ] Read its print with the magnifier: 1XGF.
- [ ] Turn the chip until its legs fit the pads.
- [ ] Solder it to `U2`.
- [ ] Look at every leg with the magnifier.

How to do it: [Small chip with 3 to 8 legs](techniques.md#sot-small), [film](films/sot-small.mp4).

**Look**

- [ ] All 5 legs have solder. No two neighbours are joined.

**If it is not right**

- A bridge: flux, then braid. Clean and look again.
- A leg without solder: flux, then touch it once with a little solder on the tip.

<a id="base-1.3-02"></a>

### 17. Solder U3

**BASE** · `base-1.3-02` · about 12 min · soldering table

It makes the 3.3 V for all logic chips and for `U1`.

<img src="pictures/base-1.3-02.webp" width="700" alt="Base, top side, marked: U3">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `U3` | 1 | TPS7A2433DBVR | `TPS7A2433DBVR` |

**Way round:** It fits only one way: the two sides have a different number of legs.

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - `U3` is `1XHF`, `U2` is `1XGF`. One letter. Look twice.
> - If the print shows something else, stop. Look it up before you solder.

- [ ] Put on the wrist strap.
- [ ] Take one piece out of the bag `TPS7A2433DBVR`.
- [ ] Read its print with the magnifier: 1XHF.
- [ ] Turn the chip until its legs fit the pads.
- [ ] Solder it to `U3`.
- [ ] Look at every leg with the magnifier.

How to do it: [Small chip with 3 to 8 legs](techniques.md#sot-small), [film](films/sot-small.mp4).

**Look**

- [ ] All 5 legs have solder. No two neighbours are joined.

**If it is not right**

- A bridge: flux, then braid. Clean and look again.
- A leg without solder: flux, then touch it once with a little solder on the tip.

<a id="base-1.3-03"></a>

### 18. Solder 4 diodes PMEG2010ER: D21, D22, D19, D20

**BASE** · `base-1.3-03` · about 11 min · soldering table

These diodes keep the current from flowing backwards through the regulators.

<img src="pictures/base-1.3-03.webp" width="700" alt="Base, top side, marked: D21, D22, D19, D20">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `D21` `D22` `D19` `D20` | 4 | PMEG2010ER | `PMEG2010ER,115` |

**Way round:** The bar on the diode goes to the closed end of the printed outline: `D21` left, `D22` lower, `D19` left, `D20` left.

> [!WARNING]
> - Turned round, the board does not get its supply.

- [ ] Close every other bag.
- [ ] Take 4 pieces out of the bag `PMEG2010ER,115`.
- [ ] Solder them to `D21`, `D22`, `D19` and `D20`.
- [ ] Close the bag.

How to do it: [Bigger part with two ends (1206, 1210, diode, tantalum)](techniques.md#chip-big), [film](films/chip-big.mp4).

**Look**

- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Turned round: take it off, clean the pads, solder it again.

<a id="base-1.3-04"></a>

### 19. Solder 2 parts of 3.3 ohm: R159, R165, size 1206

**BASE** · `base-1.3-04` · about 7 min · soldering table

They keep the input capacitors of the two regulators apart.

<img src="pictures/base-1.3-04.webp" width="700" alt="Base, top side, marked: R159, R165">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R159` `R165` | 2 | 3R3 | `ERJ-P08J3R3V` |

- [ ] Close every other bag.
- [ ] Take 2 pieces out of the bag `ERJ-P08J3R3V`.
- [ ] Measure one of them on the table: about 3.3 ohm.
- [ ] Solder them to `R159` and `R165`.
- [ ] Measure each one on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Bigger part with two ends (1206, 1210, diode, tantalum)](techniques.md#chip-big), [film](films/chip-big.mp4).

**Look**

- [ ] Each one reads about 3.3 ohm on the board.
- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-1.3-05"></a>

### 20. Solder 3 parts of 4.7 uF: C20, C22, C21

**BASE** · `base-1.3-05` · about 9 min · soldering table

The regulators need these to be stable.

<img src="pictures/base-1.3-05.webp" width="700" alt="Base, top side, marked: C20, C22, C21">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `C20` `C22` `C21` | 3 | 4.7uF 25V | `C0805C475K3RACTU` |

> [!WARNING]
> - It has no print. Do not lay it beside another capacitor.
> - Keep the bag of 4.7 uF away from the bag of 4.7 nF.

- [ ] Close every other bag.
- [ ] Take 3 pieces out of the bag `C0805C475K3RACTU`.
- [ ] Measure one of them on the table: about 4.7 uF.
- [ ] Solder them to `C20`, `C22` and `C21`.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-1.3-06"></a>

### 21. Solder 2 parts of 10 uF: C23, C37

**BASE** · `base-1.3-06` · about 7 min · soldering table

They hold the 3.3 V and the 5 V steady.

<img src="pictures/base-1.3-06.webp" width="700" alt="Base, top side, marked: C23, C37">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `C23` `C37` | 2 | 10uF 25V | `C0805C106K3PACTU` |

> [!WARNING]
> - Count the pieces before you start.
> - It has no print. Do not lay it beside another capacitor.

- [ ] Close every other bag.
- [ ] Take 2 pieces out of the bag `C0805C106K3PACTU`.
- [ ] Measure one of them on the table: about 10 uF.
- [ ] Solder them to `C23` and `C37`.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-1.3-07"></a>

### 22. Solder C104 (22 uF), size 1210

**BASE** · `base-1.3-07` · about 5 min · soldering table

It holds the 5 V steady for `U1`.

<img src="pictures/base-1.3-07.webp" width="700" alt="Base, top side, marked: C104">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `C104` | 1 | 22uF 25V | `C1210C226K3PACTU` |

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `C1210C226K3PACTU`.
- [ ] Measure it on the table: about 22 uF.
- [ ] Solder it to `C104`.
- [ ] Close the bag.

How to do it: [Bigger part with two ends (1206, 1210, diode, tantalum)](techniques.md#chip-big), [film](films/chip-big.mp4).

**Look**

- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-1.3-08"></a>

### 23. Solder 2 parts of 499 ohm: R50, R52

**BASE** · `base-1.3-08` · about 7 min · soldering table

They load the 5 V a little, so that it falls quickly after switching off.

<img src="pictures/base-1.3-08.webp" width="700" alt="Base, top side, marked: R50, R52">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R50` `R52` | 2 | 499R | `CRCW0805499RFKEA` |

- [ ] Close every other bag.
- [ ] Take 2 pieces out of the bag `CRCW0805499RFKEA`.
- [ ] Measure one of them on the table: about 499 ohm.
- [ ] Solder them to `R50` and `R52`.
- [ ] Measure each one on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] `R50` reads about 249.5 ohm when the stage is finished, not 499 ohm. Other parts beside it cause that. It must not read more than 499 ohm.
- [ ] `R52` reads about 249.5 ohm when the stage is finished, not 499 ohm. Other parts beside it cause that. It must not read more than 499 ohm.
- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-1.3-09"></a>

### 24. Solder 2 parts of 1 kohm: R51, R109

**BASE** · `base-1.3-09` · about 7 min · soldering table

They load the 3.3 V a little, so that it falls quickly after switching off.

<img src="pictures/base-1.3-09.webp" width="700" alt="Base, top side, marked: R51, R109">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R51` `R109` | 2 | 1k | `RC0805FR-071KL` |

> [!WARNING]
> - Count the pieces before you start.
> - `R51` is only for the base.

- [ ] Close every other bag.
- [ ] Take 2 pieces out of the bag `RC0805FR-071KL`.
- [ ] Measure one of them on the table: about 1 kohm.
- [ ] Solder them to `R51` and `R109`.
- [ ] Measure each one on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] `R51` reads about 500 ohm when the stage is finished, not 1 kohm. Other parts beside it cause that. It must not read more than 1 kohm.
- [ ] `R109` reads about 500 ohm when the stage is finished, not 1 kohm. Other parts beside it cause that. It must not read more than 1 kohm.
- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-1.4-01"></a>

### 25. Solder the ground pins TP1 and TP16

**BASE** · `base-1.4-01` · about 10 min · soldering table

Clips of the scope and the meter go here. They are ground.

<img src="pictures/base-1.4-01.webp" width="700" alt="Base, top side, marked: TP1, TP16">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `TP1` `TP16` | 2 | 1 PIN | `61300111121` |

> [!WARNING]
> - The solder needs longer here: the pin sits on wide copper.
> - A tail longer than 1.5 mm can touch the other board later.

- [ ] Take two single pins out of the bag `61300111121`. Bag empty? Then break them off the 1x40 strip.
- [ ] Put the short end of one into `TP1`, from the top.
- [ ] Turn the board over.
- [ ] Solder it.
- [ ] Look from the side: is it upright?
- [ ] Do the same with `TP16`.
- [ ] Cut both tails to 1.5 mm.

How to do it: [Part with wires or pins through the board](techniques.md#through-hole), [film](films/through-hole.mp4).

**Look**

- [ ] Both pins are upright.
- [ ] The caliper shows 1.5 mm or less below the board.

<a id="base-1.5-01"></a>

### 26. Solder D10 (SS14)

**BASE** · `base-1.5-01` · about 5 min · soldering table

It blocks the supply if plus and minus are exchanged.

<img src="pictures/base-1.5-01.webp" width="700" alt="Base, top side, marked: D10">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `D10` | 1 | SS14 | `SS14-E3/61T` |

**Way round:** The bar on the diode goes to the closed end of the printed outline: `D10` left.

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - Turned round, the board does not get its supply.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `SS14-E3/61T`.
- [ ] Solder it to `D10`.
- [ ] Close the bag.

How to do it: [Bigger part with two ends (1206, 1210, diode, tantalum)](techniques.md#chip-big), [film](films/chip-big.mp4).

**Look**

- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Turned round: take it off, clean the pads, solder it again.

<a id="base-1.5-02"></a>

### 27. Solder the two-pin header SW1

**BASE** · `base-1.5-02` · about 10 min · soldering table

The shunt on it is the main switch. It is moved only with the supply off.

<img src="pictures/base-1.5-02.webp" width="700" alt="Base, top side, marked: SW1">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `SW1` | 1 | POWER | `61300211121` |

> [!WARNING]
> - Never put a toggle switch here.
> - No shunt yet.

- [ ] Take the two-pin header, or break two pins off the strip in one piece.
- [ ] Put the short ends into `SW1`, from the top.
- [ ] Solder one pin.
- [ ] Press the header down while you melt this joint again.
- [ ] Solder the second pin.
- [ ] Cut both tails to 1.5 mm.

How to do it: [Part with wires or pins through the board](techniques.md#through-hole), [film](films/through-hole.mp4).

**Look**

- [ ] It stands upright and lies flat.
- [ ] The tails are 1.5 mm or shorter.

<a id="base-1.5-03"></a>

### 28. Solder the supply connector J12

**BASE** · `base-1.5-03` · about 10 min · soldering table

The supply lead goes in here.

<img src="pictures/base-1.5-03.webp" width="700" alt="Base, top side, marked: J12">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `J12` | 1 | EEG_SUPPLY | `B2B-XH-A` |

**Way round:** Pin 1 is plus. The two slots in the wall point up, to the printed + and -.

> [!WARNING]
> - The place `J17` beside it looks the same. `J17` STAYS EMPTY on both boards. If you solder it there, a plug fits in the wrong place.

- [ ] Take one connector B2B-XH-A.
- [ ] Turn the two slots in its wall UP, to the printed `+` and `-`.
- [ ] Put it into `J12`, from the top.
- [ ] Turn the board over.
- [ ] Solder one pin.
- [ ] Press the connector down while you melt this joint again.
- [ ] Solder the second pin.
- [ ] Cut both tails to 1.5 mm.

How to do it: [Part with wires or pins through the board](techniques.md#through-hole), [film](films/through-hole.mp4).

**Look**

- [ ] It sits at `J12`, not at `J17`.
- [ ] The two slots fit the two gaps in the printed outline, right below `+` and `-`.
- [ ] The tails are 1.5 mm or shorter.

<a id="base-1.5-04"></a>

### 29. Solder the fuse F1

**BASE** · `base-1.5-04` · about 10 min · soldering table

It limits the current if something on the board shorts.

<img src="pictures/base-1.5-04.webp" width="700" alt="Base, top side, marked: F1">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `F1` | 1 | 200mA_HOLD | `MF-R020` |

> [!WARNING]
> - It is the tallest part. It comes last, or the board does not lie flat.
> - Do not bend it to the side.

- [ ] Take the fuse MF-R020.
- [ ] Put it into `F1`, from the top.
- [ ] Turn the board over.
- [ ] Solder both leads.
- [ ] Cut both leads to 1.5 mm.

How to do it: [Part with wires or pins through the board](techniques.md#through-hole), [film](films/through-hole.mp4).

**Look**

- [ ] It stands upright.
- [ ] The leads are 1.5 mm or shorter.

<a id="base-1.5-05"></a>

### 30. Clean the board and look at it

**BASE** · `base-1.5-05` · about 15 min · soldering table

Old flux can conduct a little and hides bad joints.

<img src="pictures/base-1.5-05.webp" width="700" alt="Clean the board and look at it">

- [ ] Put alcohol on the joints of this stage.
- [ ] Brush them in one direction.
- [ ] Dab the board with a cloth without fluff.
- [ ] Repeat it until nothing sticks.
- [ ] Let it dry.
- [ ] Look at every joint with the magnifier.

**Look**

- [ ] `J17`, `R58`, `R72`, `R98` and `R113` are empty. They stay empty on both boards, for ever.
- [ ] No solder ball lies between two pads.

<a id="base-1.5-06"></a>

### 31. Measure the power section

**BASE** · `base-1.5-06` · about 20 min · soldering table

No power before every one of these is GOOD.

These steps must be done and good: [The most important readings: the empty pads of U23](#base-1.1-11).

<img src="pictures/base-1.5-06.webp" width="700" alt="Base, top side, marked: U23, SW1, TP1, TP5, TP6, TP20, J12, picture 1 of 2">
<img src="pictures/base-1.5-06-2.webp" width="700" alt="Base, top side, marked: U23, SW1, TP1, TP5, TP6, TP20, J12, picture 2 of 2">

> [!WARNING]
> - The chips can falsify a reading. If a resistance reads too low, swap the red and the black probe. The higher reading counts.

- [ ] Lay the board on the mat.
- [ ] Take off the shunt of `SW1`, if one is on it.
- [ ] Take the 12 readings in their order.
- [ ] Set the knob to diode mode for the last four.

How to do it: [Measuring without power](techniques.md#measure), [film](films/measure.mp4).

**Readings**

Meter: resistance, power off. Meter: diode test, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-1.5-01` | U23.3 | TP1 | 14.11 kohm | 14.49 kohm | |
| `base-1.5-02` | U23.3 | SW1.2 | 45.97 kohm | 48.04 kohm | |
| `base-1.5-03` | U23.7 | TP1 | 93.21 kohm | 97.41 kohm | |
| `base-1.5-04` | U23.2<br><sub>The unpowered chip may lower this one. Compare with step 1.1 and with the second board.</sub> | TP1 | 2.347 Mohm | 2.453 Mohm | |
| `base-1.5-05` | SW1.2 | TP1 | 60.09 kohm | 62.53 kohm | |
| `base-1.5-06` | TP5 | TP1 | 244 ohm | 255 ohm | |
| `base-1.5-07` | TP6 | TP1 | 489.1 ohm | 511.1 ohm | |
| `base-1.5-08` | TP20<br><sub>Not steady: C118 charges and the chips draw a little.</sub> | TP1 | 20 kohm | open (OL) | |
| `base-1.5-09` | J12.1<br><sub>Diode mode.</sub> | SW1.1 | 0.15 V | 0.45 V | |
| `base-1.5-10` | SW1.1<br><sub>Diode mode.</sub> | J12.1 | open (OL) | no number | |
| `base-1.5-D19` | TP5<br><sub>Diode mode. Black goes to the LOWER pad of `C20`.</sub> | C20.1 | 0.05 V | 0.45 V | |
| `base-1.5-D20` | TP6<br><sub>Diode mode. Black goes to the LOWER pad of `C22`.</sub> | C22.1 | 0.05 V | 0.45 V | |

<details><summary>Where to hold the probes: 18 pictures</summary>

`base-1.5-01`<br><img src="pictures/reading-base-1.5-01.webp" width="460" alt="base-1.5-01: red on U23.3, black on TP1">

`base-1.5-01`<br><img src="pictures/reading-base-1.5-01-2.webp" width="460" alt="base-1.5-01: red on U23.3, black on TP1">

`base-1.5-02`<br><img src="pictures/reading-base-1.5-02.webp" width="460" alt="base-1.5-02: red on U23.3, black on SW1.2">

`base-1.5-03`<br><img src="pictures/reading-base-1.5-03.webp" width="460" alt="base-1.5-03: red on U23.7, black on TP1">

`base-1.5-03`<br><img src="pictures/reading-base-1.5-03-2.webp" width="460" alt="base-1.5-03: red on U23.7, black on TP1">

`base-1.5-04`<br><img src="pictures/reading-base-1.5-04.webp" width="460" alt="base-1.5-04: red on U23.2, black on TP1">

`base-1.5-04`<br><img src="pictures/reading-base-1.5-04-2.webp" width="460" alt="base-1.5-04: red on U23.2, black on TP1">

`base-1.5-05`<br><img src="pictures/reading-base-1.5-05.webp" width="460" alt="base-1.5-05: red on SW1.2, black on TP1">

`base-1.5-05`<br><img src="pictures/reading-base-1.5-05-2.webp" width="460" alt="base-1.5-05: red on SW1.2, black on TP1">

`base-1.5-06`<br><img src="pictures/reading-base-1.5-06.webp" width="460" alt="base-1.5-06: red on TP5, black on TP1">

`base-1.5-07`<br><img src="pictures/reading-base-1.5-07.webp" width="460" alt="base-1.5-07: red on TP6, black on TP1">

`base-1.5-08`<br><img src="pictures/reading-base-1.5-08.webp" width="460" alt="base-1.5-08: red on TP20, black on TP1">

`base-1.5-09`<br><img src="pictures/reading-base-1.5-09.webp" width="460" alt="base-1.5-09: red on J12.1, black on SW1.1">

`base-1.5-10`<br><img src="pictures/reading-base-1.5-10.webp" width="460" alt="base-1.5-10: red on SW1.1, black on J12.1">

`base-1.5-D19`<br><img src="pictures/reading-base-1.5-D19.webp" width="460" alt="base-1.5-D19: red on TP5, black on C20.1">

`base-1.5-D19`<br><img src="pictures/reading-base-1.5-D19-2.webp" width="460" alt="base-1.5-D19: red on TP5, black on C20.1">

`base-1.5-D20`<br><img src="pictures/reading-base-1.5-D20.webp" width="460" alt="base-1.5-D20: red on TP6, black on C22.1">

`base-1.5-D20`<br><img src="pictures/reading-base-1.5-D20-2.webp" width="460" alt="base-1.5-D20: red on TP6, black on C22.1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-1.5-01`: R156 with U23 fitted, pins 2 to 3 not bridged.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge beside R156 and between the legs of U23. Then check that R156 came from the right bag.
  - **Too high:** A joint of R156 is bad, or R156 came from the wrong bag.
  - **Open:** A joint of R156 is open, or a probe does not touch.
- `base-1.5-02`: R155 with U23 fitted, pins 3 to 4 not bridged.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge beside R155 and between the legs of U23. Then check that R155 came from the right bag.
  - **Too high:** A joint of R155 is bad, or R155 came from the wrong bag.
  - **Open:** A joint of R155 is open, or a probe does not touch.
- `base-1.5-03`: R158 with U23 fitted, pins 7 to 8 not bridged.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge beside R158 and between the legs of U23. Then check that R158 came from the right bag.
  - **Too high:** A joint of R158 is bad, or R158 came from the wrong bag.
  - **Open:** A joint of R158 is open, or a probe does not touch.
- `base-1.5-04`: R166 with U23 fitted, pins 1 to 2 not bridged.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge beside R166 and between the legs of U23. Then check that R166 came from the right bag.
  - **Too high:** A joint of R166 is bad, or R166 came from the wrong bag.
  - **Open:** A joint of R166 is open, or a probe does not touch.
- `base-1.5-05`: No short on VBAT.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. If it stays low, there is a bridge from the input supply (VBAT) to ground. Look at the parts of stage 1 with the magnifier. No power before it is gone.
  - **Too high:** A resistor on the input supply (VBAT) is missing, wrong, or has an open joint.
  - **Open:** You are not on the right points, or a joint is open.
- `base-1.5-06`: R50 and R52, no short on AVDD.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. If it stays low, there is a bridge from the 5 V supply (AVDD) to ground. Look at the parts of stage 1 with the magnifier. No power before it is gone.
  - **Too high:** A resistor on the 5 V supply (AVDD) is missing, wrong, or has an open joint.
  - **Open:** You are not on the right points, or a joint is open.
- `base-1.5-07`: R109, plus R51 on the base, no short on DVDD.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. If it stays low, there is a bridge from the 3.3 V supply (DVDD) to ground. Look at the parts of stage 1 with the magnifier. No power before it is gone.
  - **Too high:** A resistor on the 3.3 V supply (DVDD) is missing, wrong, or has an open joint.
  - **Open:** You are not on the right points, or a joint is open.
- `base-1.5-08`: No short after U23.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. If it stays low: look for a bridge at U23, C118, C20 and C22.
- `base-1.5-09`: F1 and D10 in the right direction.
  - **Too low:** A solder bridge at D10, or D10 is damaged.
  - **Too high:** D10 is the wrong part, or a joint of D10 or F1 is bad.
  - **Open:** D10 is turned round, or a joint of F1 or D10 is open.
- `base-1.5-10`: D10 blocks a reversed supply.
  - **Too low:** A number here means that D10 is turned round or short. A turned D10 does not block a swapped supply. Do not power the board.
- `base-1.5-D19`: `D19` is the right way round.
  - **Too low:** A solder bridge at `D19` or `U2`. Look with the magnifier. No power.
  - **Too high:** No power. `D19` is turned round, or one of its joints is open. You see the inside of `U2` instead. Compare its bar with the closed end of the printed outline.
  - **Open:** No power. `D19` is turned round, or a joint is open. Compare its bar with the closed end of the printed outline.
- `base-1.5-D20`: `D20` is the right way round.
  - **Too low:** A solder bridge at `D20` or `U3`. Look with the magnifier. No power.
  - **Too high:** No power. `D20` is turned round, or one of its joints is open. You see the inside of `U3` instead. Compare its bar with the closed end of the printed outline.
  - **Open:** No power. `D20` is turned round, or a joint is open. Compare its bar with the closed end of the printed outline.

</details>

**If it is not right**

- One STOP: no power. Do what the reading says. Then take all of them again.

<a id="base-A1-01"></a>

### 32. Solder the five hooks for the probes

**BASE** · `base-A1-01` · about 25 min · soldering table

In Test A two probes hang on the board for hours. A hook holds them. Holding by hand slips.

These steps must be done and good: [Measure the power section](#base-1.5-06).

<img src="pictures/base-A1-01.webp" width="700" alt="Base, top side, marked: TP5, TP6, TP20, C119, R157, picture 1 of 2">
<img src="pictures/base-A1-01-2.webp" width="700" alt="Base, top side, marked: TP5, TP6, TP20, C119, R157, picture 2 of 2">

> [!WARNING]
> - `TP5` and `TP6` are only 3.3 mm apart. A clip that touches both puts 5 V on the 3.3 V supply.
> - One second of heat on `C119` and `R157` is enough. Do not move them.
> - The hooks come off again after Test A.

- [ ] Cut five pieces of bare wire, about 10 mm long.
- [ ] Solder one upright on `TP5`.
- [ ] Solder one upright on `TP6`.
- [ ] Solder one upright on `TP20`.
- [ ] Solder a thinner one to `C119`, right pad.
- [ ] Solder a thinner one to `R157`, left pad.
- [ ] Put sleeve over the wires on `TP5` and `TP6`. Only the tips stay bare.

**Look**

- [ ] Every hook holds when you pull it gently.
- [ ] No hook touches a neighbour, also when you bend it.

<a id="base-A1-02"></a>

### 33. Solder a wire below SW1

**BASE** · `base-A1-02` · about 10 min · soldering table

The shunt covers the pins of `SW1`. The probes need a contact that stays in place.

These steps must be done and good: [Measure the power section](#base-1.5-06).

<img src="pictures/base-A1-02.webp" width="700" alt="Base, bottom side, marked: SW1">

> [!WARNING]
> - This wire carries the full supply voltage. Its end stays in the sleeve while you do not use it.

- [ ] Cut 60 mm of insulated wire.
- [ ] Turn the board over.
- [ ] Find pin 2 of `SW1`: the round pad, near the print POWER SW on the top side.
- [ ] Solder the wire to its tail.
- [ ] Lead the wire out at the side of the board.
- [ ] Put a piece of sleeve over the bare end.

**Look**

- [ ] The wire has contact with pin 2 of `SW1`, not with pin 1: the beeper sounds only at pin 2.

<a id="base-A1-03"></a>

### 34. Put the base into a safe box

**BASE** · `base-A1-03` · about 10 min · soldering table

A bent hook makes a short on the first switch-on.

These steps must be done and good: [Solder the five hooks for the probes](#base-A1-01).

<img src="pictures/base-A1-03.webp" width="700" alt="The board on its four spacers in a box, hooks free.">

- [ ] Wait until the board is cold.
- [ ] Screw the four 12 mm spacers under the board: stud up through the board, washer and nut on top.
- [ ] Put the board into a bag for electronics.
- [ ] Put it into a stiff box. Nothing presses on the hooks.
- [ ] Write BASE on the box.

**Look**

- [ ] The lid closes without touching a hook.

<a id="expansion-0-01"></a>

### 35. Mark board 2 as EXPANSION

**EXPANSION** · `expansion-0-01` · about 5 min · soldering table

Both boards look the same when they are bare. The parts are different.

These steps must be done and good: [Choose the two flattest boards](04-check-parts.md#board-02).

<img src="pictures/expansion-0-01.webp" width="700" alt="Mark board 2 as EXPANSION">

- [ ] Take the bare board with the label 2.
- [ ] Find the print with the two boxes BASE and EXPANSION.
- [ ] Tick the box EXPANSION, BELOW with a pen that does not wash off.
- [ ] Take the box of stage 1.

**Look**

- [ ] Exactly one box has a tick.

<a id="expansion-0-02"></a>

### 36. Measure the bare board

**EXPANSION** · `expansion-0-02` · about 10 min · soldering table

A short in the bare board would be blamed on your solder later.

<img src="pictures/expansion-0-02.webp" width="700" alt="Expansion, top side, marked: TP5, TP6, TP20, SW1, TP1">

> [!WARNING]
> - Do not touch both tips with your fingers. You would measure yourself.

- [ ] Lay the board on the mat, top side up.
- [ ] Set the meter to the highest range of resistance.
- [ ] Take the six readings.

How to do it: [Measuring without power](techniques.md#measure), [film](films/measure.mp4).

**Readings**

Meter: resistance, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `expansion-0-01` | TP5 | TP1 | 1 Mohm | open (OL) | |
| `expansion-0-02` | TP6 | TP1 | 1 Mohm | open (OL) | |
| `expansion-0-03` | TP20 | TP1 | 1 Mohm | open (OL) | |
| `expansion-0-04` | SW1.2 | TP1 | 1 Mohm | open (OL) | |
| `expansion-0-05` | TP5 | TP6 | 1 Mohm | open (OL) | |
| `expansion-0-06` | TP20 | SW1.2 | 1 Mohm | open (OL) | |

<details><summary>Where to hold the probes: 7 pictures</summary>

`expansion-0-01`<br><img src="pictures/reading-expansion-0-01.webp" width="460" alt="expansion-0-01: red on TP5, black on TP1">

`expansion-0-02`<br><img src="pictures/reading-expansion-0-02.webp" width="460" alt="expansion-0-02: red on TP6, black on TP1">

`expansion-0-03`<br><img src="pictures/reading-expansion-0-03.webp" width="460" alt="expansion-0-03: red on TP20, black on TP1">

`expansion-0-04`<br><img src="pictures/reading-expansion-0-04.webp" width="460" alt="expansion-0-04: red on SW1.2, black on TP1">

`expansion-0-04`<br><img src="pictures/reading-expansion-0-04-2.webp" width="460" alt="expansion-0-04: red on SW1.2, black on TP1">

`expansion-0-05`<br><img src="pictures/reading-expansion-0-05.webp" width="460" alt="expansion-0-05: red on TP5, black on TP6">

`expansion-0-06`<br><img src="pictures/reading-expansion-0-06.webp" width="460" alt="expansion-0-06: red on TP20, black on SW1.2">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `expansion-0-01`: AVDD copper free of shorts on the bare board.
  - **Too low:** The bare board has a short. Put this board away and take another one. Do not solder on it.
- `expansion-0-02`: DVDD copper free of shorts on the bare board.
  - **Too low:** The bare board has a short. Put this board away and take another one. Do not solder on it.
- `expansion-0-03`: Switched supply free of shorts on the bare board.
  - **Too low:** The bare board has a short. Put this board away and take another one. Do not solder on it.
- `expansion-0-04`: VBAT free of shorts on the bare board.
  - **Too low:** The bare board has a short. Put this board away and take another one. Do not solder on it.
- `expansion-0-05`: The two supply rails do not touch.
  - **Too low:** The bare board has a short. Put this board away and take another one. Do not solder on it.
- `expansion-0-06`: No copper around U23.
  - **Too low:** The bare board has a short. Put this board away and take another one. Do not solder on it.

</details>

**If it is not right**

- One reading is not open: do not solder on this board. Take the GAUGE board instead, and use this one as gauge.

<a id="expansion-0-03"></a>

### 37. Try the big parts in the holes

**EXPANSION** · `expansion-0-03` · about 15 min · soldering table

If a part does not fit, you want to know it while the board is still empty.

<img src="pictures/expansion-0-03.webp" width="700" alt="Expansion, top side, marked: J18, J19, J1">

> [!WARNING]
> - If a socket needs force, STOP. Nobody has tried this fit yet. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues) first.
> - The sockets of the expansion have SHORT pins.

- [ ] Work without solder and without force.
- [ ] Put in both short sockets, look, take it out again.
- [ ] Put in one jack, look, take it out again.
- [ ] Put the stud of one 12 mm spacer into each corner hole, one after the other.

**Look**

- [ ] Every part went in and out with two fingers.

**If it is not right**

- One pin jams: is it bent? Straighten it with the tweezers. Try once more. Then stop.

<a id="expansion-1.1-01"></a>

### 38. Solder C117 (1 uF)

**EXPANSION** · `expansion-1.1-01` · about 5 min · soldering table

It keeps the input of the switch `U23` quiet.

<img src="pictures/expansion-1.1-01.webp" width="700" alt="Expansion, top side, marked: C117">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `C117` | 1 | 1uF 25V | `C0805C105K3RACTU` |

> [!WARNING]
> - It has no print. Do not lay it beside another capacitor.
> - It must be measured alone. The resistors beside it can falsify the reading later.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `C0805C105K3RACTU`.
- [ ] Measure it on the table: about 1 uF.
- [ ] Solder it to `C117`.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It lies flat and straight. Both ends have a hollow curve of solder.
- [ ] Take the reading now, before the next part.

**Readings**

Meter: capacitance, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `expansion-1.1-07` | U23.4<br><sub>Measure it before R155 and R156 go on. Beside them some meters read too high.</sub> | U23.1 | 850 nF | 1.15 uF | |

<details><summary>Where to hold the probes: 1 picture</summary>

`expansion-1.1-07`<br><img src="pictures/reading-expansion-1.1-07.webp" width="460" alt="expansion-1.1-07: red on U23.4, black on U23.1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `expansion-1.1-07`: C117 = 1 uF.
  - **Too low:** Wrong capacitor in the place of C117, or a joint of C117 is open. Look at both joints with the magnifier. Then compare the bag.
  - **Too high:** Wrong capacitor in the place of C117, or a resistor beside it disturbs the meter. Take C117 off and measure it on the table.
  - **Open:** A joint of C117 is open, or a probe does not touch.

</details>

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="expansion-1.1-02"></a>

### 39. Solder C120 (4.7 nF)

**EXPANSION** · `expansion-1.1-02` · about 5 min · soldering table

It holds `U23` off long enough after an interruption. Without it `U1` is not protected.

<img src="pictures/expansion-1.1-02.webp" width="700" alt="Expansion, top side, marked: C120">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `C120` | 1 | 4.7nF 50V C0G | `GRM2165C1H472JA01D` (in the design: `C0805C472J5GACTU`) |

> [!WARNING]
> - It has no print. Do not lay it beside another capacitor.
> - It is 4.7 nF. `C119` is 47 nF. They look the same. Only the bag tells them apart.
> - It sits 3 mm from the edge of the board, right above `R157`.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `GRM2165C1H472JA01D`.
- [ ] Measure it on the table: about 4.7 nF.
- [ ] Solder it to `C120`.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It lies flat and straight. Both ends have a hollow curve of solder.
- [ ] Take the reading now, before the next part.

**Readings**

Meter: capacitance, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `expansion-1.1-08` | U23.3<br><sub>Measure it before R157 goes on. Beside 100 kohm many meters read too high.</sub> | U23.6 | 3.995 nF | 5.405 nF | |

<details><summary>Where to hold the probes: 1 picture</summary>

`expansion-1.1-08`<br><img src="pictures/reading-expansion-1.1-08.webp" width="460" alt="expansion-1.1-08: red on U23.3, black on U23.6">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `expansion-1.1-08`: C120 = 4.7 nF, not 47 nF.
  - **Too low:** Wrong capacitor in the place of C120, or a joint of C120 is open. Look at both joints with the magnifier. Then compare the bag.
  - **Too high:** Wrong capacitor in the place of C120, or a resistor beside it disturbs the meter. Take C120 off and measure it on the table.
  - **Open:** A joint of C120 is open, or a probe does not touch.

</details>

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="expansion-1.1-03"></a>

### 40. Solder R155 (47 kohm)

**EXPANSION** · `expansion-1.1-03` · about 5 min · soldering table

With `R156` it sets the voltage at which the board switches on.

<img src="pictures/expansion-1.1-03.webp" width="700" alt="Expansion, top side, marked: R155">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R155` | 1 | 47k | `RC0805FR-0747KL` |

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `RC0805FR-0747KL`.
- [ ] Measure it on the table: about 47 kohm.
- [ ] Solder it to `R155`.
- [ ] Measure it on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It reads about 47 kohm on the board.
- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="expansion-1.1-04"></a>

### 41. Solder R156 (14.3 kohm)

**EXPANSION** · `expansion-1.1-04` · about 5 min · soldering table

With `R155` it sets the voltage at which the board switches on.

<img src="pictures/expansion-1.1-04.webp" width="700" alt="Expansion, top side, marked: R156">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R156` | 1 | 14.3k | `RT0805BRD0714K3L` |

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - `R155` is 47 kohm, `R156` is 14.3 kohm. If they are exchanged, the board switches on near 4.3 V.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `RT0805BRD0714K3L`.
- [ ] Measure it on the table: about 14.3 kohm.
- [ ] Solder it to `R156`.
- [ ] Measure it on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It reads about 14.3 kohm on the board.
- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="expansion-1.1-05"></a>

### 42. Solder R157 (100 kohm)

**EXPANSION** · `expansion-1.1-05` · about 5 min · soldering table

It is the pull-up of the fault pin of `U23`.

<img src="pictures/expansion-1.1-05.webp" width="700" alt="Expansion, top side, marked: R157">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R157` | 1 | 100k | `RC0805FR-13100KL` |

> [!WARNING]
> - There are two bags with 100 kohm. Here it is the ordinary type, `RC0805FR-13100KL`.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `RC0805FR-13100KL`.
- [ ] Measure it on the table: about 100 kohm.
- [ ] Solder it to `R157`.
- [ ] Measure it on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It reads about 100 kohm on the board.
- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="expansion-1.1-06"></a>

### 43. Solder R158 (95.3 kohm)

**EXPANSION** · `expansion-1.1-06` · about 5 min · soldering table

It sets the current limit of `U23`.

<img src="pictures/expansion-1.1-06.webp" width="700" alt="Expansion, top side, marked: R158">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R158` | 1 | 95.3k | `RC0805FR-0795K3L` |

> [!WARNING]
> - 95.3 kohm, not 95.3 ohm.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `RC0805FR-0795K3L`.
- [ ] Measure it on the table: about 95.3 kohm.
- [ ] Solder it to `R158`.
- [ ] Measure it on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It reads about 95.3 kohm on the board.
- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="expansion-1.1-07"></a>

### 44. Solder R166 (2.4 Mohm)

**EXPANSION** · `expansion-1.1-07` · about 5 min · soldering table

It keeps the voltage on `C119` low, so that it empties fast.

<img src="pictures/expansion-1.1-07.webp" width="700" alt="Expansion, top side, marked: R166">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R166` | 1 | 2.4M | `RC0805FR-072M4L` |

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `RC0805FR-072M4L`.
- [ ] Measure it on the table: about 2.4 Mohm.
- [ ] Solder it to `R166`.
- [ ] Measure it on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It reads about 2.4 Mohm on the board.
- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="expansion-1.1-08"></a>

### 45. Solder C118 (220 nF)

**EXPANSION** · `expansion-1.1-08` · about 5 min · soldering table

It keeps the output of `U23` quiet.

<img src="pictures/expansion-1.1-08.webp" width="700" alt="Expansion, top side, marked: C118">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `C118` | 1 | 220nF 50V | `C0805C224K5RACTU` |

> [!WARNING]
> - It has no print. Do not lay it beside another capacitor.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `C0805C224K5RACTU`.
- [ ] Measure it on the table: about 220 nF.
- [ ] Solder it to `C118`.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="expansion-1.1-09"></a>

### 46. Solder C119 (47 nF)

**EXPANSION** · `expansion-1.1-09` · about 5 min · soldering table

It makes the supply rise slowly. Without it the board seems to work, but `U1` is not protected.

<img src="pictures/expansion-1.1-09.webp" width="700" alt="Expansion, top side, marked: C119">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `C119` | 1 | 47nF 50V | `C0805C473K5RACTU` |

> [!WARNING]
> - It has no print. Do not lay it beside another capacitor.
> - It is 47 nF. `C120` is 4.7 nF. If they are exchanged, `U1` is not protected.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `C0805C473K5RACTU`.
- [ ] Measure it on the table: about 47 nF.
- [ ] Solder it to `C119`.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="expansion-1.1-10"></a>

### 47. Clean around U23

**EXPANSION** · `expansion-1.1-10` · about 15 min · soldering table

A film of old flux of about 10 Mohm already weakens the switch.

<img src="pictures/expansion-1.1-10.webp" width="700" alt="Expansion, top side, marked: C117, C118, C119, C120, R155, R156, R157, R158, R166">

> [!WARNING]
> - This is the most important place to clean on the whole board.

- [ ] Put alcohol on the nine small parts around `U23`.
- [ ] Brush them.
- [ ] Dab the board dry.
- [ ] Do it a second time.
- [ ] Wait 10 minutes.

**Look**

- [ ] No shine and no white powder is left between the parts.

<a id="expansion-1.1-11"></a>

### 48. The most important readings: the empty pads of U23

**EXPANSION** · `expansion-1.1-11` · about 25 min · soldering table

These readings are the only proof that `C119`, `R166` and the resistors are right. Later the board would seem to run with a wrong part.

These steps must be done and good: [Solder C117 (1 uF)](#expansion-1.1-01), [Solder C120 (4.7 nF)](#expansion-1.1-02).

<img src="pictures/expansion-1.1-11.webp" width="700" alt="Expansion, top side, marked: C117, C118, C119, C120, R155, R156, R157, R158, R166">

> [!WARNING]
> - Pad 1 is at the upper left. The numbers go down on the left side: 1, 2, 3, 4. On the right side they go up: 5 is at the bottom, 8 at the top.
> - For 2.4 Mohm: do not touch the tips. Wait some seconds.

- [ ] Make sure that `U23` is not on the board.
- [ ] Read the two pad numbers of the reading aloud.
- [ ] Hold the probes on these two pads.
- [ ] Wait until the number is steady.
- [ ] Write it down.
- [ ] Do the same for all seven readings.

How to do it: [Measuring without power](techniques.md#measure), [film](films/measure.mp4).

**Readings**

Meter: resistance, power off. Meter: capacitance, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `expansion-1.1-01` | U23.3 | U23.4 | 45.97 kohm | 48.04 kohm | |
| `expansion-1.1-02` | U23.3 | U23.1 | 14.11 kohm | 14.49 kohm | |
| `expansion-1.1-03` | U23.3 | U23.6 | 97.81 kohm | 102.2 kohm | |
| `expansion-1.1-04` | U23.7 | U23.8 | 93.21 kohm | 97.41 kohm | |
| `expansion-1.1-05` | U23.2<br><sub>Needs a meter range above 2.4 Mohm. Wait until C119 has charged.</sub> | U23.1 | 2.347 Mohm | 2.453 Mohm | |
| `expansion-1.1-06` | U23.2 | U23.1 | 39.95 nF | 54.05 nF | |
| `expansion-1.1-09` | U23.5 | U23.8 | 187 nF | 253 nF | |

<details><summary>Where to hold the probes: 6 pictures</summary>

`expansion-1.1-01`<br><img src="pictures/reading-expansion-1.1-01.webp" width="460" alt="expansion-1.1-01: red on U23.3, black on U23.4">

`expansion-1.1-02`<br><img src="pictures/reading-expansion-1.1-02.webp" width="460" alt="expansion-1.1-02: red on U23.3, black on U23.1">

`expansion-1.1-03`<br><img src="pictures/reading-expansion-1.1-03.webp" width="460" alt="expansion-1.1-03: red on U23.3, black on U23.6">

`expansion-1.1-04`<br><img src="pictures/reading-expansion-1.1-04.webp" width="460" alt="expansion-1.1-04: red on U23.7, black on U23.8">

`expansion-1.1-05`, `expansion-1.1-06`<br><img src="pictures/reading-expansion-1.1-05.webp" width="460" alt="expansion-1.1-05, expansion-1.1-06: red on U23.2, black on U23.1">

`expansion-1.1-09`<br><img src="pictures/reading-expansion-1.1-09.webp" width="460" alt="expansion-1.1-09: red on U23.5, black on U23.8">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `expansion-1.1-01`: R155 = 47 kohm.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge beside R155. Then check that R155 came from the right bag.
  - **Too high:** A joint of R155 is bad, or R155 came from the wrong bag.
  - **Open:** A joint of R155 is open, or a probe does not touch.
- `expansion-1.1-02`: R156 = 14.3 kohm, not swapped with R155.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge beside R156. Then check that R156 came from the right bag.
  - **Too high:** A joint of R156 is bad, or R156 came from the wrong bag.
  - **Open:** A joint of R156 is open, or a probe does not touch.
- `expansion-1.1-03`: R157 = 100 kohm.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge beside R157. Then check that R157 came from the right bag.
  - **Too high:** A joint of R157 is bad, or R157 came from the wrong bag.
  - **Open:** A joint of R157 is open, or a probe does not touch.
- `expansion-1.1-04`: R158 = 95.3 kohm, not 95.3 ohm.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge beside R158. Then check that R158 came from the right bag.
  - **Too high:** A joint of R158 is bad, or R158 came from the wrong bag.
  - **Open:** A joint of R158 is open, or a probe does not touch.
- `expansion-1.1-05`: R166 = 2.4 Mohm.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge beside R166. Then check that R166 came from the right bag.
  - **Too high:** A joint of R166 is bad, or R166 came from the wrong bag.
  - **Open:** A joint of R166 is open, or a probe does not touch.
- `expansion-1.1-06`: C119 = 47 nF.
  - **Too low:** Wrong capacitor in the place of C119, or a joint of C119 is open. Look at both joints with the magnifier. Then compare the bag.
  - **Too high:** Wrong capacitor in the place of C119, or a resistor beside it disturbs the meter. Take C119 off and measure it on the table.
  - **Open:** A joint of C119 is open, or a probe does not touch.
- `expansion-1.1-09`: C118 = 220 nF.
  - **Too low:** Wrong capacitor in the place of C118, or a joint of C118 is open. Look at both joints with the magnifier. Then compare the bag.
  - **Too high:** Wrong capacitor in the place of C118, or a resistor beside it disturbs the meter. Take C118 off and measure it on the table.
  - **Open:** A joint of C118 is open, or a probe does not touch.

</details>

**If it is not right**

- One STOP: no `U23` yet. Do what the reading says. Then take all seven again.

<a id="expansion-1.2-01"></a>

### 49. Solder U23

**EXPANSION** · `expansion-1.2-01` · about 20 min · soldering table

It is the electronic switch of the supply. It rises slowly and switches off fast.

> [!CAUTION]
> **Stop. First this:** `U23` only after all nine readings of its empty pads are GOOD.
>
> These steps must be done and good: [The most important readings: the empty pads of U23](#expansion-1.1-11).

<img src="pictures/expansion-1.2-01.webp" width="700" alt="Expansion, top side, marked: U23">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `U23` | 1 | TPS25921ADR | `TPS25921AD` (in the design: `TPS25921ADR`) |

**Way round:** The dot on the chip goes to the printed triangle: UPPER LEFT.

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - It must say `25921A`. The type `25921L` is wrong: it does not switch on again by itself.
> - Check first: all readings of the last step are GOOD. After this chip you cannot measure its pads alone any more.
> - If the print shows something else, stop. Look it up before you solder.
> - Work quickly around `C119` and `C120`. Do not push them.

- [ ] Put on the wrist strap.
- [ ] Take one piece out of the bag `TPS25921AD`.
- [ ] Read its print with the magnifier: 25921A.
- [ ] Find the dot on the chip.
- [ ] Turn the chip until the dot is at the upper left.
- [ ] Solder it to `U23`.
- [ ] Look at every leg with the magnifier.

How to do it: [Chip with 8 to 20 legs in two rows](techniques.md#chip-legs), [film](films/chip-legs.mp4).

**Look**

- [ ] All 8 legs have solder. No two neighbours are joined.
- [ ] The dot is at the triangle, upper left.

**If it is not right**

- A bridge: flux, then braid. Clean and look again.
- A leg without solder: flux, then touch it once with a little solder on the tip.
- Turned the wrong way: take it off with hot air, or with much solder on both sides. Heat it only once.

<a id="expansion-1.3-01"></a>

### 50. Solder U2

**EXPANSION** · `expansion-1.3-01` · about 12 min · soldering table

It makes the 5 V for the analog side of `U1`.

<img src="pictures/expansion-1.3-01.webp" width="700" alt="Expansion, top side, marked: U2">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `U2` | 1 | TPS7A2450DBVR | `TPS7A2450DBVR` |

**Way round:** It fits only one way: the two sides have a different number of legs.

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - `U2` is `1XGF`, `U3` is `1XHF`. One letter. If you exchange them, `U1` gets the wrong voltage and dies later.
> - If the print shows something else, stop. Look it up before you solder.

- [ ] Put on the wrist strap.
- [ ] Take one piece out of the bag `TPS7A2450DBVR`.
- [ ] Read its print with the magnifier: 1XGF.
- [ ] Turn the chip until its legs fit the pads.
- [ ] Solder it to `U2`.
- [ ] Look at every leg with the magnifier.

How to do it: [Small chip with 3 to 8 legs](techniques.md#sot-small), [film](films/sot-small.mp4).

**Look**

- [ ] All 5 legs have solder. No two neighbours are joined.

**If it is not right**

- A bridge: flux, then braid. Clean and look again.
- A leg without solder: flux, then touch it once with a little solder on the tip.

<a id="expansion-1.3-02"></a>

### 51. Solder U3

**EXPANSION** · `expansion-1.3-02` · about 12 min · soldering table

It makes the 3.3 V for all logic chips and for `U1`.

<img src="pictures/expansion-1.3-02.webp" width="700" alt="Expansion, top side, marked: U3">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `U3` | 1 | TPS7A2433DBVR | `TPS7A2433DBVR` |

**Way round:** It fits only one way: the two sides have a different number of legs.

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - `U3` is `1XHF`, `U2` is `1XGF`. One letter. Look twice.
> - If the print shows something else, stop. Look it up before you solder.

- [ ] Put on the wrist strap.
- [ ] Take one piece out of the bag `TPS7A2433DBVR`.
- [ ] Read its print with the magnifier: 1XHF.
- [ ] Turn the chip until its legs fit the pads.
- [ ] Solder it to `U3`.
- [ ] Look at every leg with the magnifier.

How to do it: [Small chip with 3 to 8 legs](techniques.md#sot-small), [film](films/sot-small.mp4).

**Look**

- [ ] All 5 legs have solder. No two neighbours are joined.

**If it is not right**

- A bridge: flux, then braid. Clean and look again.
- A leg without solder: flux, then touch it once with a little solder on the tip.

<a id="expansion-1.3-03"></a>

### 52. Solder 4 diodes PMEG2010ER: D21, D22, D19, D20

**EXPANSION** · `expansion-1.3-03` · about 11 min · soldering table

These diodes keep the current from flowing backwards through the regulators.

<img src="pictures/expansion-1.3-03.webp" width="700" alt="Expansion, top side, marked: D21, D22, D19, D20">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `D21` `D22` `D19` `D20` | 4 | PMEG2010ER | `PMEG2010ER,115` |

**Way round:** The bar on the diode goes to the closed end of the printed outline: `D21` left, `D22` lower, `D19` left, `D20` left.

> [!WARNING]
> - Turned round, the board does not get its supply.

- [ ] Close every other bag.
- [ ] Take 4 pieces out of the bag `PMEG2010ER,115`.
- [ ] Solder them to `D21`, `D22`, `D19` and `D20`.
- [ ] Close the bag.

How to do it: [Bigger part with two ends (1206, 1210, diode, tantalum)](techniques.md#chip-big), [film](films/chip-big.mp4).

**Look**

- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Turned round: take it off, clean the pads, solder it again.

<a id="expansion-1.3-04"></a>

### 53. Solder 2 parts of 3.3 ohm: R159, R165, size 1206

**EXPANSION** · `expansion-1.3-04` · about 7 min · soldering table

They keep the input capacitors of the two regulators apart.

<img src="pictures/expansion-1.3-04.webp" width="700" alt="Expansion, top side, marked: R159, R165">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R159` `R165` | 2 | 3R3 | `ERJ-P08J3R3V` |

- [ ] Close every other bag.
- [ ] Take 2 pieces out of the bag `ERJ-P08J3R3V`.
- [ ] Measure one of them on the table: about 3.3 ohm.
- [ ] Solder them to `R159` and `R165`.
- [ ] Measure each one on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Bigger part with two ends (1206, 1210, diode, tantalum)](techniques.md#chip-big), [film](films/chip-big.mp4).

**Look**

- [ ] Each one reads about 3.3 ohm on the board.
- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="expansion-1.3-05"></a>

### 54. Solder 3 parts of 4.7 uF: C20, C22, C21

**EXPANSION** · `expansion-1.3-05` · about 9 min · soldering table

The regulators need these to be stable.

<img src="pictures/expansion-1.3-05.webp" width="700" alt="Expansion, top side, marked: C20, C22, C21">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `C20` `C22` `C21` | 3 | 4.7uF 25V | `C0805C475K3RACTU` |

> [!WARNING]
> - It has no print. Do not lay it beside another capacitor.
> - Keep the bag of 4.7 uF away from the bag of 4.7 nF.

- [ ] Close every other bag.
- [ ] Take 3 pieces out of the bag `C0805C475K3RACTU`.
- [ ] Measure one of them on the table: about 4.7 uF.
- [ ] Solder them to `C20`, `C22` and `C21`.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="expansion-1.3-06"></a>

### 55. Solder 2 parts of 10 uF: C23, C37

**EXPANSION** · `expansion-1.3-06` · about 7 min · soldering table

They hold the 3.3 V and the 5 V steady.

<img src="pictures/expansion-1.3-06.webp" width="700" alt="Expansion, top side, marked: C23, C37">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `C23` `C37` | 2 | 10uF 25V | `C0805C106K3PACTU` |

> [!WARNING]
> - Count the pieces before you start.
> - It has no print. Do not lay it beside another capacitor.

- [ ] Close every other bag.
- [ ] Take 2 pieces out of the bag `C0805C106K3PACTU`.
- [ ] Measure one of them on the table: about 10 uF.
- [ ] Solder them to `C23` and `C37`.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="expansion-1.3-07"></a>

### 56. Solder C104 (22 uF), size 1210

**EXPANSION** · `expansion-1.3-07` · about 5 min · soldering table

It holds the 5 V steady for `U1`.

<img src="pictures/expansion-1.3-07.webp" width="700" alt="Expansion, top side, marked: C104">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `C104` | 1 | 22uF 25V | `C1210C226K3PACTU` |

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `C1210C226K3PACTU`.
- [ ] Measure it on the table: about 22 uF.
- [ ] Solder it to `C104`.
- [ ] Close the bag.

How to do it: [Bigger part with two ends (1206, 1210, diode, tantalum)](techniques.md#chip-big), [film](films/chip-big.mp4).

**Look**

- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="expansion-1.3-08"></a>

### 57. Solder 2 parts of 499 ohm: R50, R52

**EXPANSION** · `expansion-1.3-08` · about 7 min · soldering table

They load the 5 V a little, so that it falls quickly after switching off.

<img src="pictures/expansion-1.3-08.webp" width="700" alt="Expansion, top side, marked: R50, R52">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R50` `R52` | 2 | 499R | `CRCW0805499RFKEA` |

- [ ] Close every other bag.
- [ ] Take 2 pieces out of the bag `CRCW0805499RFKEA`.
- [ ] Measure one of them on the table: about 499 ohm.
- [ ] Solder them to `R50` and `R52`.
- [ ] Measure each one on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] `R50` reads about 249.5 ohm when the stage is finished, not 499 ohm. Other parts beside it cause that. It must not read more than 499 ohm.
- [ ] `R52` reads about 249.5 ohm when the stage is finished, not 499 ohm. Other parts beside it cause that. It must not read more than 499 ohm.
- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="expansion-1.3-09"></a>

### 58. Solder R109 (1 kohm)

**EXPANSION** · `expansion-1.3-09` · about 5 min · soldering table

It loads the 3.3 V a little, so that it falls quickly after switching off.

<img src="pictures/expansion-1.3-09.webp" width="700" alt="Expansion, top side, marked: R109">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R109` | 1 | 1k | `RC0805FR-071KL` |

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `RC0805FR-071KL`.
- [ ] Measure it on the table: about 1 kohm.
- [ ] Solder it to `R109`.
- [ ] Measure it on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It reads about 1 kohm on the board.
- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="expansion-1.4-01"></a>

### 59. Solder the ground pins TP1 and TP16

**EXPANSION** · `expansion-1.4-01` · about 10 min · soldering table

Clips of the scope and the meter go here. They are ground.

<img src="pictures/expansion-1.4-01.webp" width="700" alt="Expansion, top side, marked: TP1, TP16">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `TP1` `TP16` | 2 | 1 PIN | `61300111121` |

> [!WARNING]
> - The solder needs longer here: the pin sits on wide copper.
> - A tail longer than 1.5 mm can touch the other board later.

- [ ] Take two single pins out of the bag `61300111121`. Bag empty? Then break them off the 1x40 strip.
- [ ] Put the short end of one into `TP1`, from the top.
- [ ] Turn the board over.
- [ ] Solder it.
- [ ] Look from the side: is it upright?
- [ ] Do the same with `TP16`.
- [ ] Cut both tails to 1.5 mm.

How to do it: [Part with wires or pins through the board](techniques.md#through-hole), [film](films/through-hole.mp4).

**Look**

- [ ] Both pins are upright.
- [ ] The caliper shows 1.5 mm or less below the board.

<a id="expansion-1.5-01"></a>

### 60. Solder one pin into the lower hole of SW1

**EXPANSION** · `expansion-1.5-01` · about 10 min · soldering table

It is the plus contact for Test A and Test D of the expansion.

<img src="pictures/expansion-1.5-01.webp" width="700" alt="Expansion, top side, marked: SW1_PIN">

> [!WARNING]
> - Only this one hole. The upper hole of `SW1` stays empty on the expansion.
> - `D10`, `J12`, `F1` and `J17` stay empty on the expansion, too.

- [ ] Break one single pin off the 1x40 strip.
- [ ] Find `SW1` with the text upright.
- [ ] Find the LOWER hole. It has a ROUND pad, right above the print POWER SW.
- [ ] Put the short end of the pin into this hole, from the top.
- [ ] Turn the board over.
- [ ] Solder it.
- [ ] Cut the tail to 1.5 mm.

How to do it: [Part with wires or pins through the board](techniques.md#through-hole), [film](films/through-hole.mp4).

**Look**

- [ ] The pin is in the round pad.
- [ ] The tail is 1.5 mm or shorter.

<a id="expansion-1.5-02"></a>

### 61. Clean the board and look at it

**EXPANSION** · `expansion-1.5-02` · about 15 min · soldering table

Old flux can conduct a little and hides bad joints.

<img src="pictures/expansion-1.5-02.webp" width="700" alt="Clean the board and look at it">

- [ ] Put alcohol on the joints of this stage.
- [ ] Brush them in one direction.
- [ ] Dab the board with a cloth without fluff.
- [ ] Repeat it until nothing sticks.
- [ ] Let it dry.
- [ ] Look at every joint with the magnifier.

**Look**

- [ ] `J17`, `R58`, `R72`, `R98` and `R113` are empty. They stay empty on both boards, for ever.
- [ ] No solder ball lies between two pads.

<a id="expansion-1.5-03"></a>

### 62. Measure the power section

**EXPANSION** · `expansion-1.5-03` · about 20 min · soldering table

No power before every one of these is GOOD.

These steps must be done and good: [The most important readings: the empty pads of U23](#expansion-1.1-11).

<img src="pictures/expansion-1.5-03.webp" width="700" alt="Expansion, top side, marked: U23, SW1, TP1, TP5, TP6, TP20, picture 1 of 2">
<img src="pictures/expansion-1.5-03-2.webp" width="700" alt="Expansion, top side, marked: U23, SW1, TP1, TP5, TP6, TP20, picture 2 of 2">

> [!WARNING]
> - The chips can falsify a reading. If a resistance reads too low, swap the red and the black probe. The higher reading counts.

- [ ] Lay the board on the mat.
- [ ] Make sure that no lead is connected.
- [ ] Take the 10 readings in their order.
- [ ] Set the knob to diode mode for the last two.

How to do it: [Measuring without power](techniques.md#measure), [film](films/measure.mp4).

**Readings**

Meter: resistance, power off. Meter: diode test, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `expansion-1.5-01` | U23.3 | TP1 | 14.11 kohm | 14.49 kohm | |
| `expansion-1.5-02` | U23.3 | SW1.2 | 45.97 kohm | 48.04 kohm | |
| `expansion-1.5-03` | U23.7 | TP1 | 93.21 kohm | 97.41 kohm | |
| `expansion-1.5-04` | U23.2<br><sub>The unpowered chip may lower this one. Compare with step 1.1 and with the second board.</sub> | TP1 | 2.347 Mohm | 2.453 Mohm | |
| `expansion-1.5-05` | SW1.2 | TP1 | 60.09 kohm | 62.53 kohm | |
| `expansion-1.5-06` | TP5 | TP1 | 244 ohm | 255 ohm | |
| `expansion-1.5-07` | TP6 | TP1 | 978.1 ohm | 1.022 kohm | |
| `expansion-1.5-08` | TP20<br><sub>Not steady: C118 charges and the chips draw a little.</sub> | TP1 | 20 kohm | open (OL) | |
| `expansion-1.5-D19` | TP5<br><sub>Diode mode. Black goes to the LOWER pad of `C20`.</sub> | C20.1 | 0.05 V | 0.45 V | |
| `expansion-1.5-D20` | TP6<br><sub>Diode mode. Black goes to the LOWER pad of `C22`.</sub> | C22.1 | 0.05 V | 0.45 V | |

<details><summary>Where to hold the probes: 16 pictures</summary>

`expansion-1.5-01`<br><img src="pictures/reading-expansion-1.5-01.webp" width="460" alt="expansion-1.5-01: red on U23.3, black on TP1">

`expansion-1.5-01`<br><img src="pictures/reading-expansion-1.5-01-2.webp" width="460" alt="expansion-1.5-01: red on U23.3, black on TP1">

`expansion-1.5-02`<br><img src="pictures/reading-expansion-1.5-02.webp" width="460" alt="expansion-1.5-02: red on U23.3, black on SW1.2">

`expansion-1.5-03`<br><img src="pictures/reading-expansion-1.5-03.webp" width="460" alt="expansion-1.5-03: red on U23.7, black on TP1">

`expansion-1.5-03`<br><img src="pictures/reading-expansion-1.5-03-2.webp" width="460" alt="expansion-1.5-03: red on U23.7, black on TP1">

`expansion-1.5-04`<br><img src="pictures/reading-expansion-1.5-04.webp" width="460" alt="expansion-1.5-04: red on U23.2, black on TP1">

`expansion-1.5-04`<br><img src="pictures/reading-expansion-1.5-04-2.webp" width="460" alt="expansion-1.5-04: red on U23.2, black on TP1">

`expansion-1.5-05`<br><img src="pictures/reading-expansion-1.5-05.webp" width="460" alt="expansion-1.5-05: red on SW1.2, black on TP1">

`expansion-1.5-05`<br><img src="pictures/reading-expansion-1.5-05-2.webp" width="460" alt="expansion-1.5-05: red on SW1.2, black on TP1">

`expansion-1.5-06`<br><img src="pictures/reading-expansion-1.5-06.webp" width="460" alt="expansion-1.5-06: red on TP5, black on TP1">

`expansion-1.5-07`<br><img src="pictures/reading-expansion-1.5-07.webp" width="460" alt="expansion-1.5-07: red on TP6, black on TP1">

`expansion-1.5-08`<br><img src="pictures/reading-expansion-1.5-08.webp" width="460" alt="expansion-1.5-08: red on TP20, black on TP1">

`expansion-1.5-D19`<br><img src="pictures/reading-expansion-1.5-D19.webp" width="460" alt="expansion-1.5-D19: red on TP5, black on C20.1">

`expansion-1.5-D19`<br><img src="pictures/reading-expansion-1.5-D19-2.webp" width="460" alt="expansion-1.5-D19: red on TP5, black on C20.1">

`expansion-1.5-D20`<br><img src="pictures/reading-expansion-1.5-D20.webp" width="460" alt="expansion-1.5-D20: red on TP6, black on C22.1">

`expansion-1.5-D20`<br><img src="pictures/reading-expansion-1.5-D20-2.webp" width="460" alt="expansion-1.5-D20: red on TP6, black on C22.1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `expansion-1.5-01`: R156 with U23 fitted, pins 2 to 3 not bridged.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge beside R156 and between the legs of U23. Then check that R156 came from the right bag.
  - **Too high:** A joint of R156 is bad, or R156 came from the wrong bag.
  - **Open:** A joint of R156 is open, or a probe does not touch.
- `expansion-1.5-02`: R155 with U23 fitted, pins 3 to 4 not bridged.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge beside R155 and between the legs of U23. Then check that R155 came from the right bag.
  - **Too high:** A joint of R155 is bad, or R155 came from the wrong bag.
  - **Open:** A joint of R155 is open, or a probe does not touch.
- `expansion-1.5-03`: R158 with U23 fitted, pins 7 to 8 not bridged.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge beside R158 and between the legs of U23. Then check that R158 came from the right bag.
  - **Too high:** A joint of R158 is bad, or R158 came from the wrong bag.
  - **Open:** A joint of R158 is open, or a probe does not touch.
- `expansion-1.5-04`: R166 with U23 fitted, pins 1 to 2 not bridged.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge beside R166 and between the legs of U23. Then check that R166 came from the right bag.
  - **Too high:** A joint of R166 is bad, or R166 came from the wrong bag.
  - **Open:** A joint of R166 is open, or a probe does not touch.
- `expansion-1.5-05`: No short on VBAT.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. If it stays low, there is a bridge from the input supply (VBAT) to ground. Look at the parts of stage 1 with the magnifier. No power before it is gone.
  - **Too high:** A resistor on the input supply (VBAT) is missing, wrong, or has an open joint.
  - **Open:** You are not on the right points, or a joint is open.
- `expansion-1.5-06`: R50 and R52, no short on AVDD.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. If it stays low, there is a bridge from the 5 V supply (AVDD) to ground. Look at the parts of stage 1 with the magnifier. No power before it is gone.
  - **Too high:** A resistor on the 5 V supply (AVDD) is missing, wrong, or has an open joint.
  - **Open:** You are not on the right points, or a joint is open.
- `expansion-1.5-07`: R109, plus R51 on the base, no short on DVDD.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. If it stays low, there is a bridge from the 3.3 V supply (DVDD) to ground. Look at the parts of stage 1 with the magnifier. No power before it is gone.
  - **Too high:** A resistor on the 3.3 V supply (DVDD) is missing, wrong, or has an open joint.
  - **Open:** You are not on the right points, or a joint is open.
- `expansion-1.5-08`: No short after U23.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. If it stays low: look for a bridge at U23, C118, C20 and C22.
- `expansion-1.5-D19`: `D19` is the right way round.
  - **Too low:** A solder bridge at `D19` or `U2`. Look with the magnifier. No power.
  - **Too high:** No power. `D19` is turned round, or one of its joints is open. You see the inside of `U2` instead. Compare its bar with the closed end of the printed outline.
  - **Open:** No power. `D19` is turned round, or a joint is open. Compare its bar with the closed end of the printed outline.
- `expansion-1.5-D20`: `D20` is the right way round.
  - **Too low:** A solder bridge at `D20` or `U3`. Look with the magnifier. No power.
  - **Too high:** No power. `D20` is turned round, or one of its joints is open. You see the inside of `U3` instead. Compare its bar with the closed end of the printed outline.
  - **Open:** No power. `D20` is turned round, or a joint is open. Compare its bar with the closed end of the printed outline.

</details>

**If it is not right**

- One STOP: no power. Do what the reading says. Then take all of them again.

<a id="expansion-A1-01"></a>

### 63. Solder the five hooks for the probes

**EXPANSION** · `expansion-A1-01` · about 25 min · soldering table

In Test A two probes hang on the board for hours. A hook holds them. Holding by hand slips.

These steps must be done and good: [Measure the power section](#expansion-1.5-03).

<img src="pictures/expansion-A1-01.webp" width="700" alt="Expansion, top side, marked: TP5, TP6, TP20, C119, R157, picture 1 of 2">
<img src="pictures/expansion-A1-01-2.webp" width="700" alt="Expansion, top side, marked: TP5, TP6, TP20, C119, R157, picture 2 of 2">

> [!WARNING]
> - `TP5` and `TP6` are only 3.3 mm apart. A clip that touches both puts 5 V on the 3.3 V supply.
> - One second of heat on `C119` and `R157` is enough. Do not move them.
> - The hooks come off again after Test A.

- [ ] Cut five pieces of bare wire, about 10 mm long.
- [ ] Solder one upright on `TP5`.
- [ ] Solder one upright on `TP6`.
- [ ] Solder one upright on `TP20`.
- [ ] Solder a thinner one to `C119`, right pad.
- [ ] Solder a thinner one to `R157`, left pad.
- [ ] Put sleeve over the wires on `TP5` and `TP6`. Only the tips stay bare.

**Look**

- [ ] Every hook holds when you pull it gently.
- [ ] No hook touches a neighbour, also when you bend it.

<a id="expansion-A1-02"></a>

### 64. Put the expansion into a safe box

**EXPANSION** · `expansion-A1-02` · about 10 min · soldering table

A bent hook makes a short on the first switch-on.

These steps must be done and good: [Solder the five hooks for the probes](#expansion-A1-01).

<img src="pictures/expansion-A1-02.webp" width="700" alt="The expansion in its bag in a box, hooks free, without spacers.">

- [ ] Wait until the board is cold.
- [ ] Put the board into a bag for electronics.
- [ ] Put it into a stiff box. Nothing presses on the hooks.
- [ ] Write EXPANSION on the box.
- [ ] Put its page of readings into the same box.

**Look**

- [ ] The lid closes without touching a hook.

---

Before: [7. Tools for the tests](07-test-tools.md) | [All pages](README.md) | Next: [9. Test A of both boards](09-test-a.md)
