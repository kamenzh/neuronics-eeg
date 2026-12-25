# 10. Base: stages 2 and 3

Before: [9. Test A of both boards](09-test-a.md) | [All pages](README.md) | Next: [11. Test B of the base](11-test-b.md)

Only after Test A of the base.

| | |
| --- | --- |
| Steps | 74 |
| Time | 13 h 5 min at the soldering table. Estimated, not measured. Take more time if you need it. |
| Before this page | [9. Test A of both boards](09-test-a.md) |

> [!CAUTION]
> **Stops on this page:**
> - Stage 2 only after Test A of this board is GOOD and the hooks are off. Step: [Solder U13](#base-2.1-02).
> - `Y1` only after the second practice crystal was good. Step: [Solder the oscillator Y1 with hot air](#base-3.1-01).

**Electrodes stay off people and animals.** `R155` is a place on the board, `U23.3` is pad 3 of `U23`. The part numbers are in [Order the parts](02-parts.md).

<details><summary><b>The 74 steps of this page</b></summary>

1. [Put the board on legs, underside up](#base-2.1-01)
2. [Solder U13](#base-2.1-02)
3. [Solder U14](#base-2.1-03)
4. [Solder U17](#base-2.1-04)
5. [Solder U15](#base-2.1-05)
6. [Solder U16](#base-2.1-06)
7. [Solder U18](#base-2.1-07)
8. [Solder U19](#base-2.1-08)
9. [Solder U21](#base-2.1-09)
10. [Solder C106 (1 uF)](#base-2.2-01)
11. [Solder 4 parts of 100 nF: C107, C108, C109, C110](#base-2.2-02)
12. [Solder 3 parts of 1 kohm: R92, R54, R114](#base-2.3-01)
13. [Solder 2 parts of 4.99 kohm: R103, R128](#base-2.3-02)
14. [Solder R127 (7.5 kohm)](#base-2.3-03)
15. [Solder R102 (14.3 kohm)](#base-2.3-04)
16. [Solder 6 parts of 36 kohm: R118 ... R123](#base-2.3-05)
17. [Solder R110 (47 kohm)](#base-2.3-06)
18. [Solder 2 parts of 82 ohm: R144, R145](#base-2.3-07)
19. [Solder R142 (100 ohm)](#base-2.3-08)
20. [Solder R86 (2.7 kohm)](#base-2.3-09)
21. [Solder 3 parts of 100 kohm: R108, R117, R126](#base-2.3-10)
22. [Solder 2 parts of 4.7 Mohm: R104, R129](#base-2.3-11)
23. [Clean the board and look at it](#base-2.3-12)
24. [Take the legs off](#base-2.3-13)
25. [Solder the oscillator Y1 with hot air](#base-3.1-01)
26. [Solder R151 (47 ohm)](#base-3.2-01)
27. [Solder R150 (73.2 ohm)](#base-3.2-02)
28. [Solder 3 parts of 82 ohm: R146, R147, R149](#base-3.2-03)
29. [Solder R148 (120 ohm)](#base-3.2-04)
30. [Solder U24](#base-3.3-01)
31. [Solder U4](#base-3.3-02)
32. [Solder U5](#base-3.3-03)
33. [Solder U7](#base-3.3-04)
34. [Solder U8](#base-3.3-05)
35. [Solder U9](#base-3.3-06)
36. [Solder U10](#base-3.3-07)
37. [Solder U11](#base-3.3-08)
38. [Solder U22](#base-3.3-09)
39. [Solder Q1](#base-3.4-01)
40. [Solder Q2](#base-3.4-02)
41. [Solder 8 diodes BAV199: D1 ... D16](#base-3.4-03)
42. [Solder 3 diodes BAT54: D15, D17, D23](#base-3.4-04)
43. [Solder 6 parts of 470 pF: C1 ... C6](#base-3.5-01)
44. [Solder C9 (430 pF)](#base-3.5-02)
45. [Solder C10 (100 pF)](#base-3.5-03)
46. [Solder C15 (22 pF)](#base-3.5-04)
47. [Solder 8 parts of 100 nF: C27 ... C47](#base-3.5-05)
48. [Solder 8 parts of 100 nF: C48 ... C114](#base-3.5-06)
49. [Solder 5 parts of 1 uF: C28 ... C92](#base-3.5-07)
50. [Solder C105 (4.7 uF)](#base-3.5-08)
51. [Solder C42 (22 uF), size 1210](#base-3.5-09)
52. [Solder 8 parts of 100 kohm: R1 ... R8](#base-3.6-01)
53. [Solder 6 parts of 100 kohm: R9 ... R18](#base-3.6-02)
54. [Solder 8 parts of 100 ohm: R41 ... R48](#base-3.6-03)
55. [Solder 3 parts of 100 ohm: R70, R95, R141](#base-3.6-04)
56. [Solder R153 (82 ohm)](#base-3.6-05)
57. [Solder R152 (499 ohm)](#base-3.6-06)
58. [Solder R96 (680 ohm), size 1206](#base-3.6-07)
59. [Solder R116 (10 ohm), size 1206](#base-3.6-08)
60. [Solder 3 parts of 1 kohm: R76, R83, R85](#base-3.6-09)
61. [Solder R115 (2.2 kohm)](#base-3.6-10)
62. [Solder 2 parts of 2.7 kohm: R30, R130](#base-3.6-11)
63. [Solder 8 parts of 10 kohm: R31 ... R40](#base-3.6-12)
64. [Solder 7 parts of 10 kohm: R49 ... R143](#base-3.6-13)
65. [Solder R100 (10 kohm)](#base-3.6-14)
66. [Solder R37 (36 kohm)](#base-3.6-15)
67. [Solder 2 parts of 47 kohm: R74, R75](#base-3.6-16)
68. [Solder 4 parts of 100 kohm: R56, R57, R88, R124](#base-3.6-17)
69. [Solder R99 (140 kohm)](#base-3.6-18)
70. [Solder R20 (220 kohm)](#base-3.6-19)
71. [Solder 2 parts of 499 kohm: R21, R22](#base-3.6-20)
72. [Solder C24 (100 uF), the tantalum capacitor](#base-3.7-01)
73. [Clean the board and look at it](#base-3.7-02)
74. [Measure stages 2 and 3](#base-3.7-03)

</details>

<details><summary><b>What lies on the table</b></summary>

| Thing | What for | If you have none |
| --- | --- | --- |
| Four spacers M3 x 12 mm with a stud | Feet of one board and the distance of the stack. | Nothing: the 12 mm must be right. |
| Four feet M3 x 10 mm with a stud | Legs for the underside and feet of the stack. | Nothing. |
| Four nuts M3 and four washers | They hold the spacers. | Nothing. |
| Open spanner 5.5 mm | For the M3 nuts. | Fingers and flat pliers. |
| Soldering iron with a set temperature, fine chisel tip and a thinner tip | All joints. | Nothing. An iron without a set temperature is too hot. |
| Solder wire Chip Quik SMD2SW.015, 60/40, 0.38 mm | All joints. | Another thin 60/40 wire with flux inside. No lead-free wire. |
| Flux gel, no-clean | It makes solder flow. Without it the 64 legs do not work. | Nothing. |
| Two tweezers, one straight, one bent | They hold the small parts. | One fine pair. |
| Magnifier 10x | You check every joint and read the prints with it. | The camera of a phone, very close. |
| Wrist strap against static charge | It protects the chips from sparks. | Touch bare metal of a heater often. That is worse. |
| Multimeter with capacitance and 10 Mohm range | For about 400 readings. | Nothing. |
| Alcohol (isopropyl), brush and cloth without fluff | It takes the flux away. | Nothing. No petrol, no perfume. |
| Soft foam | It lies under a board that has parts below. | A folded towel without loose threads. |
| Hot air tool with a set temperature | For the oscillator `Y1` and to take off chips. | Borrow one. A hair dryer is too cold, a paint stripper is too hot. |
| your setting of the hot air | made by you in [Find the setting of the hot air](05-practice.md#practice-09) | |

</details>

<a id="base-2.1-01"></a>

### 1. Put the board on legs, underside up

**BASE** · `base-2.1-01` · about 10 min · soldering table

The whole underside is soldered in one go. The top side already has tall parts.

These steps must be done and good: [Base: repeat the readings of the power section](09-test-a.md#base-A6-02).

<img src="pictures/base-2.1-01.webp" width="700" alt="The board on four legs, underside up. The legs stand on the top side.">

> [!WARNING]
> - The legs stand on the top side. They are longer than the fuse `F1`.
> - Now the print of the underside must read upright. Then the row of the jacks is at the RIGHT.
> - Hand tight only.

- [ ] Take the four 12 mm spacers and the four 10 mm feet.
- [ ] Screw one foot onto each spacer.
- [ ] Put the four studs through the corner holes from the TOP side of the board.
- [ ] Put a washer and a nut on each stud, from the underside.
- [ ] Turn the board over: the underside is up.
- [ ] Press gently on each corner.

How to do it: [The board on legs, underside up](techniques.md#legs), [film](films/legs.mp4).

**Look**

- [ ] The board does not rock.
- [ ] No part of the top side touches the table: the legs are 22 mm long.

<a id="base-2.1-02"></a>

### 2. Solder U13

**BASE** · `base-2.1-02` · about 12 min · soldering table

It watches both supplies and reacts within microseconds.

> [!CAUTION]
> **Stop. First this:** Stage 2 only after Test A of this board is GOOD and the hooks are off.
>
> These steps must be done and good: [Base: repeat the readings of the power section](09-test-a.md#base-A6-02).

<img src="pictures/base-2.1-02.webp" width="700" alt="Base, bottom side, marked: U13">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `U13` | 1 | TLV9022DDFR | `TLV9022DDFR` |

**Way round:** The dot on the chip goes to the printed triangle: LOWER RIGHT.

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - Its legs are only 0.65 mm apart. It is the finest chip on this side, so it comes first.
> - Pin 1 is at the LOWER RIGHT here. Most other chips have it at the upper left.
> - If the print shows something else, stop. Look it up before you solder.

- [ ] Put on the wrist strap.
- [ ] Take one piece out of the bag `TLV9022DDFR`.
- [ ] Read its print with the magnifier: 2H3F.
- [ ] Find the dot on the chip.
- [ ] Turn the chip until the dot is at the lower right.
- [ ] Solder it to `U13` on the underside.
- [ ] Look at every leg with the magnifier.

How to do it: [Small chip with 3 to 8 legs](techniques.md#sot-small), [film](films/sot-small.mp4).

**Look**

- [ ] All 8 legs have solder. No two neighbours are joined.
- [ ] The dot is at the triangle, lower right.

**If it is not right**

- A bridge: flux, then braid. Clean and look again.
- A leg without solder: flux, then touch it once with a little solder on the tip.
- Turned the wrong way: take it off with hot air, or with much solder on both sides. Heat it only once.

<a id="base-2.1-03"></a>

### 3. Solder U14

**BASE** · `base-2.1-03` · about 20 min · soldering table

It drives the clock and all control lines of `U1`.

<img src="pictures/base-2.1-03.webp" width="700" alt="Base, bottom side, marked: U14">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `U14` | 1 | 74LVC541APW-Q100J | `74LVC541APW-Q100J` |

**Way round:** The dot on the chip goes to the printed triangle: UPPER LEFT.

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - 20 legs. Look for bridges on both long sides.
> - If the print shows something else, stop. Look it up before you solder.

- [ ] Put on the wrist strap.
- [ ] Take one piece out of the bag `74LVC541APW-Q100J`.
- [ ] Read its print with the magnifier: LVC541A.
- [ ] Find the dot on the chip.
- [ ] Turn the chip until the dot is at the upper left.
- [ ] Solder it to `U14` on the underside.
- [ ] Look at every leg with the magnifier.

How to do it: [Chip with 8 to 20 legs in two rows](techniques.md#chip-legs), [film](films/chip-legs.mp4).

**Look**

- [ ] All 20 legs have solder. No two neighbours are joined.
- [ ] The dot is at the triangle, upper left.

**If it is not right**

- A bridge: flux, then braid. Clean and look again.
- A leg without solder: flux, then touch it once with a little solder on the tip.
- Turned the wrong way: take it off with hot air, or with much solder on both sides. Heat it only once.

<a id="base-2.1-04"></a>

### 4. Solder U17

**BASE** · `base-2.1-04` · about 20 min · soldering table

It connects the reference to `U1` only when the supplies are good.

<img src="pictures/base-2.1-04.webp" width="700" alt="Base, bottom side, marked: U17">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `U17` | 1 | ADG4612BRUZ | `ADG4612BRUZ` |

**Way round:** The dot on the chip goes to the printed triangle: UPPER LEFT.

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - 16 legs.
> - If the print shows something else, stop. Look it up before you solder.

- [ ] Put on the wrist strap.
- [ ] Take one piece out of the bag `ADG4612BRUZ`.
- [ ] Read its print with the magnifier: ADG4612BRUZ.
- [ ] Find the dot on the chip.
- [ ] Turn the chip until the dot is at the upper left.
- [ ] Solder it to `U17` on the underside.
- [ ] Look at every leg with the magnifier.

How to do it: [Chip with 8 to 20 legs in two rows](techniques.md#chip-legs), [film](films/chip-legs.mp4).

**Look**

- [ ] All 16 legs have solder. No two neighbours are joined.
- [ ] The dot is at the triangle, upper left.

**If it is not right**

- A bridge: flux, then braid. Clean and look again.
- A leg without solder: flux, then touch it once with a little solder on the tip.
- Turned the wrong way: take it off with hot air, or with much solder on both sides. Heat it only once.

<a id="base-2.1-05"></a>

### 5. Solder U15

**BASE** · `base-2.1-05` · about 12 min · soldering table

It opens the data line of `U1` only for the board that is asked.

<img src="pictures/base-2.1-05.webp" width="700" alt="Base, bottom side, marked: U15">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `U15` | 1 | SN74AUP1G125DBVR | `SN74AUP1G125DBVR` |

**Way round:** It fits only one way: the two sides have a different number of legs.

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - If the print shows something else, stop. Look it up before you solder.

- [ ] Put on the wrist strap.
- [ ] Take one piece out of the bag `SN74AUP1G125DBVR`.
- [ ] Read its print with the magnifier: H25R.
- [ ] Turn the chip until its legs fit the pads.
- [ ] Solder it to `U15` on the underside.
- [ ] Look at every leg with the magnifier.

How to do it: [Small chip with 3 to 8 legs](techniques.md#sot-small), [film](films/sot-small.mp4).

**Look**

- [ ] All 5 legs have solder. No two neighbours are joined.

**If it is not right**

- A bridge: flux, then braid. Clean and look again.
- A leg without solder: flux, then touch it once with a little solder on the tip.

<a id="base-2.1-06"></a>

### 6. Solder U16

**BASE** · `base-2.1-06` · about 12 min · soldering table

It switches the driver `U14` off when a supply fails.

<img src="pictures/base-2.1-06.webp" width="700" alt="Base, bottom side, marked: U16">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `U16` | 1 | SN74LVC1G04DBVR | `SN74LVC1G04DBVR` |

**Way round:** It fits only one way: the two sides have a different number of legs.

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - If the print shows something else, stop. Look it up before you solder.

- [ ] Put on the wrist strap.
- [ ] Take one piece out of the bag `SN74LVC1G04DBVR`.
- [ ] Read its print with the magnifier: 3VHF, or C04 and one character.
- [ ] Turn the chip until its legs fit the pads.
- [ ] Solder it to `U16` on the underside.
- [ ] Look at every leg with the magnifier.

How to do it: [Small chip with 3 to 8 legs](techniques.md#sot-small), [film](films/sot-small.mp4).

**Look**

- [ ] All 5 legs have solder. No two neighbours are joined.

**If it is not right**

- A bridge: flux, then braid. Clean and look again.
- A leg without solder: flux, then touch it once with a little solder on the tip.

<a id="base-2.1-07"></a>

### 7. Solder U18

**BASE** · `base-2.1-07` · about 12 min · soldering table

It watches the 3.3 V supply, the slow one of two watchers.

<img src="pictures/base-2.1-07.webp" width="700" alt="Base, bottom side, marked: U18">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `U18` | 1 | TLV803EA30DBZR | `TLV803EA30DBZR` |

**Way round:** It fits only one way: the two sides have a different number of legs.

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - `U18` says `330A`, `U19` says `R33A`. Same case. Read it with the magnifier.
> - If the print shows something else, stop. Look it up before you solder.

- [ ] Put on the wrist strap.
- [ ] Take one piece out of the bag `TLV803EA30DBZR`.
- [ ] Read its print with the magnifier: 330A.
- [ ] Turn the chip until its legs fit the pads.
- [ ] Solder it to `U18` on the underside.
- [ ] Look at every leg with the magnifier.

How to do it: [Small chip with 3 to 8 legs](techniques.md#sot-small), [film](films/sot-small.mp4).

**Look**

- [ ] All 3 legs have solder. No two neighbours are joined.

**If it is not right**

- A bridge: flux, then braid. Clean and look again.
- A leg without solder: flux, then touch it once with a little solder on the tip.

<a id="base-2.1-08"></a>

### 8. Solder U19

**BASE** · `base-2.1-08` · about 12 min · soldering table

It makes 1.25 V. All watchers compare with it.

<img src="pictures/base-2.1-08.webp" width="700" alt="Base, bottom side, marked: U19">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `U19` | 1 | REF3312AIDBZT | `REF3312AIDBZR` (in the design: `REF3312AIDBZT`) |

**Way round:** It fits only one way: the two sides have a different number of legs.

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - `U19` says `R33A`, `U18` says `330A`. Same case. Read it with the magnifier.
> - If the print shows something else, stop. Look it up before you solder.

- [ ] Put on the wrist strap.
- [ ] Take one piece out of the bag `REF3312AIDBZR`.
- [ ] Read its print with the magnifier: R33A.
- [ ] Turn the chip until its legs fit the pads.
- [ ] Solder it to `U19` on the underside.
- [ ] Look at every leg with the magnifier.

How to do it: [Small chip with 3 to 8 legs](techniques.md#sot-small), [film](films/sot-small.mp4).

**Look**

- [ ] All 3 legs have solder. No two neighbours are joined.

**If it is not right**

- A bridge: flux, then braid. Clean and look again.
- A leg without solder: flux, then touch it once with a little solder on the tip.

<a id="base-2.1-09"></a>

### 9. Solder U21

**BASE** · `base-2.1-09` · about 12 min · soldering table

It decides if the board may run: both supplies good and the partner there.

<img src="pictures/base-2.1-09.webp" width="700" alt="Base, bottom side, marked: U21">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `U21` | 1 | SN74LVC1G97DBVR | `SN74LVC1G97DBVR` |

**Way round:** The dot on the chip goes to the printed triangle: UPPER LEFT.

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - It has three legs on each side. It also fits turned round. Look for the dot.
> - If the print shows something else, stop. Look it up before you solder.

- [ ] Put on the wrist strap.
- [ ] Take one piece out of the bag `SN74LVC1G97DBVR`.
- [ ] Read its print with the magnifier: C97 and one character.
- [ ] Find the dot on the chip.
- [ ] Turn the chip until the dot is at the upper left.
- [ ] Solder it to `U21` on the underside.
- [ ] Look at every leg with the magnifier.

How to do it: [Small chip with 3 to 8 legs](techniques.md#sot-small), [film](films/sot-small.mp4).

**Look**

- [ ] All 6 legs have solder. No two neighbours are joined.
- [ ] The dot is at the triangle, upper left.

**If it is not right**

- A bridge: flux, then braid. Clean and look again.
- A leg without solder: flux, then touch it once with a little solder on the tip.
- Turned the wrong way: take it off with hot air, or with much solder on both sides. Heat it only once.

<a id="base-2.2-01"></a>

### 10. Solder C106 (1 uF)

**BASE** · `base-2.2-01` · about 5 min · soldering table

It belongs to this stage of the list.

<img src="pictures/base-2.2-01.webp" width="700" alt="Base, bottom side, marked: C106">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `C106` | 1 | 1uF 25V | `C0805C105K3RACTU` |

> [!WARNING]
> - It has no print. Do not lay it beside another capacitor.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `C0805C105K3RACTU`.
- [ ] Measure it on the table: about 1 uF.
- [ ] Solder it to `C106` on the underside.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-2.2-02"></a>

### 11. Solder 4 parts of 100 nF: C107, C108, C109, C110

**BASE** · `base-2.2-02` · about 11 min · soldering table

They belong to this stage of the list. The order keeps the iron away from parts that are already there.

<img src="pictures/base-2.2-02.webp" width="700" alt="Base, bottom side, marked: C107, C108, C109, C110">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `C107` `C108` `C109` `C110` | 4 | 100nF 50V | `CL21B104KBCNNNC` (in the design: `C0805C104K5RACTU`) |

> [!WARNING]
> - It has no print. Do not lay it beside another capacitor.

- [ ] Close every other bag.
- [ ] Take 4 pieces out of the bag `CL21B104KBCNNNC`.
- [ ] Measure one of them on the table: about 100 nF.
- [ ] Solder them to `C107`, `C108`, `C109` and `C110` on the underside.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-2.3-01"></a>

### 12. Solder 3 parts of 1 kohm: R92, R54, R114

**BASE** · `base-2.3-01` · about 9 min · soldering table

They belong to this stage of the list. The order keeps the iron away from parts that are already there.

<img src="pictures/base-2.3-01.webp" width="700" alt="Base, bottom side, marked: R92, R54, R114">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R92` `R54` `R114` | 3 | 1k | `RC0805FR-071KL` |

> [!WARNING]
> - Count the pieces before you start.

- [ ] Close every other bag.
- [ ] Take 3 pieces out of the bag `RC0805FR-071KL`.
- [ ] Measure one of them on the table: about 1 kohm.
- [ ] Solder them to `R92`, `R54` and `R114` on the underside.
- [ ] Measure each one on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] `R54`, `R114` read about 1 kohm on the board.
- [ ] `R92` reads about 979.4 ohm when the stage is finished, not 1 kohm. Other parts beside it cause that. It must not read more than 1 kohm.
- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-2.3-02"></a>

### 13. Solder 2 parts of 4.99 kohm: R103, R128

**BASE** · `base-2.3-02` · about 7 min · soldering table

They belong to this stage of the list. The order keeps the iron away from parts that are already there.

<img src="pictures/base-2.3-02.webp" width="700" alt="Base, bottom side, marked: R103, R128">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R103` `R128` | 2 | 4.99k | `RT0805BRD074K99L` |

> [!WARNING]
> - Count the pieces before you start.
> - `R103` and `R128` are used in the stop test later. Their joints must be good.

- [ ] Close every other bag.
- [ ] Take 2 pieces out of the bag `RT0805BRD074K99L`.
- [ ] Measure one of them on the table: about 4.99 kohm.
- [ ] Solder them to `R103` and `R128` on the underside.
- [ ] Measure each one on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] `R103` reads about 3.714 kohm when the stage is finished, not 4.99 kohm. Other parts beside it cause that. It must not read more than 4.99 kohm.
- [ ] `R128` reads about 3.071 kohm when the stage is finished, not 4.99 kohm. Other parts beside it cause that. It must not read more than 4.99 kohm.
- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-2.3-03"></a>

### 14. Solder R127 (7.5 kohm)

**BASE** · `base-2.3-03` · about 5 min · soldering table

It belongs to this stage of the list.

<img src="pictures/base-2.3-03.webp" width="700" alt="Base, bottom side, marked: R127">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R127` | 1 | 7.5k | `RT0805BRD077K5L` |

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - 7.5 kohm, only one place.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `RT0805BRD077K5L`.
- [ ] Measure it on the table: about 7.5 kohm.
- [ ] Solder it to `R127` on the underside.
- [ ] Measure it on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] `R127` reads about 3.167 kohm when the stage is finished, not 7.5 kohm. Other parts beside it cause that. It must not read more than 7.5 kohm.
- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-2.3-04"></a>

### 15. Solder R102 (14.3 kohm)

**BASE** · `base-2.3-04` · about 5 min · soldering table

It belongs to this stage of the list.

<img src="pictures/base-2.3-04.webp" width="700" alt="Base, bottom side, marked: R102">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R102` | 1 | 14.3k | `RT0805BRD0714K3L` |

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `RT0805BRD0714K3L`.
- [ ] Measure it on the table: about 14.3 kohm.
- [ ] Solder it to `R102` on the underside.
- [ ] Measure it on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] `R102` reads about 3.833 kohm when the stage is finished, not 14.3 kohm. Other parts beside it cause that. It must not read more than 14.3 kohm.
- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-2.3-05"></a>

### 16. Solder 6 parts of 36 kohm: R118 ... R123

**BASE** · `base-2.3-05` · about 15 min · soldering table

They belong to this stage of the list. The order keeps the iron away from parts that are already there.

<img src="pictures/base-2.3-05.webp" width="700" alt="Base, bottom side, marked: R118, R119, R120, R121, R122, R123">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R118` `R119` `R120` `R121` `R122` `R123` | 6 | 36k | `RC0805FR-0736KL` |

> [!WARNING]
> - Count the pieces before you start.

- [ ] Close every other bag.
- [ ] Take 6 pieces out of the bag `RC0805FR-0736KL`.
- [ ] Measure one of them on the table: about 36 kohm.
- [ ] Solder them to `R118`, `R119`, `R120`, `R121`, `R122` and `R123` on the underside.
- [ ] Measure each one on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] Each one reads about 36 kohm on the board.
- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-2.3-06"></a>

### 17. Solder R110 (47 kohm)

**BASE** · `base-2.3-06` · about 5 min · soldering table

It belongs to this stage of the list.

<img src="pictures/base-2.3-06.webp" width="700" alt="Base, bottom side, marked: R110">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R110` | 1 | 47k | `RC0805FR-0747KL` |

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `RC0805FR-0747KL`.
- [ ] Measure it on the table: about 47 kohm.
- [ ] Solder it to `R110` on the underside.
- [ ] Measure it on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] `R110` reads about 1.436 kohm when the stage is finished, not 47 kohm. Other parts beside it cause that. It must not read more than 47 kohm.
- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-2.3-07"></a>

### 18. Solder 2 parts of 82 ohm: R144, R145

**BASE** · `base-2.3-07` · about 7 min · soldering table

They belong to this stage of the list. The order keeps the iron away from parts that are already there.

<img src="pictures/base-2.3-07.webp" width="700" alt="Base, bottom side, marked: R144, R145">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R144` `R145` | 2 | 82R | `RC0805FR-0782RL` |

> [!WARNING]
> - This is size 0805. 82 ohm exists in two sizes.

- [ ] Close every other bag.
- [ ] Take 2 pieces out of the bag `RC0805FR-0782RL`.
- [ ] Measure one of them on the table: about 82 ohm.
- [ ] Solder them to `R144` and `R145` on the underside.
- [ ] Measure each one on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] Each one reads about 82 ohm on the board.
- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-2.3-08"></a>

### 19. Solder R142 (100 ohm)

**BASE** · `base-2.3-08` · about 5 min · soldering table

It belongs to this stage of the list.

<img src="pictures/base-2.3-08.webp" width="700" alt="Base, bottom side, marked: R142">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R142` | 1 | 100R | `RC0805FR-13100RL` |

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `RC0805FR-13100RL`.
- [ ] Measure it on the table: about 100 ohm.
- [ ] Solder it to `R142` on the underside.
- [ ] Measure it on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It reads about 100 ohm on the board.
- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-2.3-09"></a>

### 20. Solder R86 (2.7 kohm)

**BASE** · `base-2.3-09` · about 5 min · soldering table

It belongs to this stage of the list.

<img src="pictures/base-2.3-09.webp" width="700" alt="Base, bottom side, marked: R86">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R86` | 1 | 2.7k | `RC0805FR-072K7L` |

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `RC0805FR-072K7L`.
- [ ] Measure it on the table: about 2.7 kohm.
- [ ] Solder it to `R86` on the underside.
- [ ] Measure it on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It reads about 2.7 kohm on the board.
- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-2.3-10"></a>

### 21. Solder 3 parts of 100 kohm: R108, R117, R126

**BASE** · `base-2.3-10` · about 9 min · soldering table

They belong to this stage of the list. The order keeps the iron away from parts that are already there.

<img src="pictures/base-2.3-10.webp" width="700" alt="Base, bottom side, marked: R108, R117, R126">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R108` `R117` `R126` | 3 | 100k | `RC0805FR-13100KL` |

> [!WARNING]
> - There are two bags with 100 kohm. Here it is the ordinary type, `RC0805FR-13100KL`.

- [ ] Close every other bag.
- [ ] Take 3 pieces out of the bag `RC0805FR-13100KL`.
- [ ] Measure one of them on the table: about 100 kohm.
- [ ] Solder them to `R108`, `R117` and `R126` on the underside.
- [ ] Measure each one on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] Each one reads about 100 kohm on the board.
- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-2.3-11"></a>

### 22. Solder 2 parts of 4.7 Mohm: R104, R129

**BASE** · `base-2.3-11` · about 7 min · soldering table

They belong to this stage of the list. The order keeps the iron away from parts that are already there.

<img src="pictures/base-2.3-11.webp" width="700" alt="Base, bottom side, marked: R104, R129">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R104` `R129` | 2 | 4.7M | `RMCF0805FT4M70` |

- [ ] Close every other bag.
- [ ] Take 2 pieces out of the bag `RMCF0805FT4M70`.
- [ ] Measure one of them on the table: about 4.7 Mohm.
- [ ] Solder them to `R104` and `R129` on the underside.
- [ ] Measure each one on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] `R104` reads about 2.352 Mohm when the stage is finished, not 4.7 Mohm. Other parts beside it cause that. It must not read more than 4.7 Mohm.
- [ ] `R129` reads about 2.352 Mohm when the stage is finished, not 4.7 Mohm. Other parts beside it cause that. It must not read more than 4.7 Mohm.
- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-2.3-12"></a>

### 23. Clean the board and look at it

**BASE** · `base-2.3-12` · about 15 min · soldering table

Old flux can conduct a little and hides bad joints.

<img src="pictures/base-2.3-12.webp" width="700" alt="Clean the board and look at it">

- [ ] Put alcohol on the joints of this stage.
- [ ] Brush them in one direction.
- [ ] Dab the board with a cloth without fluff.
- [ ] Repeat it until nothing sticks.
- [ ] Let it dry.
- [ ] Look at every joint with the magnifier.

**Look**

- [ ] `U13`, `U14` and `U17` have no bridge. Look at each side twice.
- [ ] No solder ball lies between two pads.

<a id="base-2.3-13"></a>

### 24. Take the legs off

**BASE** · `base-2.3-13` · about 5 min · soldering table

The rest is on the top side.

<img src="pictures/base-1.5-05.webp" width="700" alt="Take the legs off">

> [!WARNING]
> - The underside has parts now. Do not push the board over the table.

- [ ] Unscrew the four nuts.
- [ ] Take the legs off.
- [ ] Lay a sheet of soft foam on the mat.
- [ ] Put the board on the foam, top side up.

**Look**

- [ ] The board lies flat on the foam.

<a id="base-3.1-01"></a>

### 25. Solder the oscillator Y1 with hot air

**BASE** · `base-3.1-01` · about 20 min · soldering table

It is the clock of the whole instrument: 2.048 MHz.

> [!CAUTION]
> **Stop. First this:** `Y1` only after the second practice crystal was good.
>
> These steps must be done and good: [Repeat the crystal with your setting](05-practice.md#practice-10), [Decide: ready for the real board?](05-practice.md#practice-12).

<img src="pictures/base-3.1-01.webp" width="700" alt="Base, top side, marked: Y1">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `Y1` | 1 | SiT8008BIF11-33E-2.048000G | `SIT8008BIF11-33E-2.048000G` (in the design: `SiT8008BIF11-33E-2.048000G`) |

**Way round:** The dot on the chip goes to the printed triangle: LOWER LEFT.

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - The body stands 260 °C for at most 10 s, and the iron 350 °C for at most 3 s.
> - Never clean it in an ultrasonic bath.
> - Its pads are under the body. You cannot repair a joint with the iron alone.

- [ ] Look up your air setting in the notebook.
- [ ] Put on the wrist strap.
- [ ] Tin the four pads of `Y1` thinly with your solder wire.
- [ ] Put flux on them.
- [ ] Take `Y1` out of its bag.
- [ ] Find the dot. It can be on the side only.
- [ ] Lay it down: dot at the lower left.
- [ ] Heat it with your air setting until it sinks and moves into place.
- [ ] Take the air away.
- [ ] Let it cool.
- [ ] Do not touch it.
- [ ] Touch the four long pad ends with the iron, one second each.

How to do it: [Part without legs, Y1](techniques.md#oscillator), [film](films/oscillator.mp4).

**Look**

- [ ] All 4 pads have solder. No two neighbours are joined.
- [ ] The dot is at the triangle, lower left.
- [ ] It lies flat, also seen from the side.
- [ ] You see solder at all four pad ends.

**If it is not right**

- Crooked, or a pad end without solder: flux, then heat it once more with your air setting.
- Turned the wrong way: take it off with hot air only, at your written setting. Clean the pads with braid. Let it cool, then solder it again. The maker allows heat three times in total.

<a id="base-3.2-01"></a>

### 26. Solder R151 (47 ohm)

**BASE** · `base-3.2-01` · about 5 min · soldering table

It belongs to this stage of the list.

<img src="pictures/base-3.2-01.webp" width="700" alt="Base, top side, marked: R151">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R151` | 1 | 47R | `RC0603FR-0747RL` |

> [!WARNING]
> - This is size 0603. It is smaller than most other parts.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `RC0603FR-0747RL`.
- [ ] Measure it on the table: about 47 ohm.
- [ ] Solder it to `R151`.
- [ ] Measure it on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It reads about 47 ohm on the board.
- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-3.2-02"></a>

### 27. Solder R150 (73.2 ohm)

**BASE** · `base-3.2-02` · about 5 min · soldering table

It belongs to this stage of the list.

<img src="pictures/base-3.2-02.webp" width="700" alt="Base, top side, marked: R150">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R150` | 1 | 73R2 | `RC0603FR-0773R2L` |

> [!WARNING]
> - This is size 0603. It is smaller than most other parts.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `RC0603FR-0773R2L`.
- [ ] Measure it on the table: about 73.2 ohm.
- [ ] Solder it to `R150`.
- [ ] Measure it on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It reads about 73.2 ohm on the board.
- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-3.2-03"></a>

### 28. Solder 3 parts of 82 ohm: R146, R147, R149

**BASE** · `base-3.2-03` · about 9 min · soldering table

They belong to this stage of the list. The order keeps the iron away from parts that are already there.

<img src="pictures/base-3.2-03.webp" width="700" alt="Base, top side, marked: R146, R147, R149">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R146` `R147` `R149` | 3 | 82R | `RC0603FR-0782RL` |

> [!WARNING]
> - This is size 0603. 82 ohm exists in two sizes.

- [ ] Close every other bag.
- [ ] Take 3 pieces out of the bag `RC0603FR-0782RL`.
- [ ] Measure one of them on the table: about 82 ohm.
- [ ] Solder them to `R146`, `R147` and `R149`.
- [ ] Measure each one on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] Each one reads about 82 ohm on the board.
- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-3.2-04"></a>

### 29. Solder R148 (120 ohm)

**BASE** · `base-3.2-04` · about 5 min · soldering table

It belongs to this stage of the list.

<img src="pictures/base-3.2-04.webp" width="700" alt="Base, top side, marked: R148">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R148` | 1 | 120R | `RC0603FR-07120RL` |

> [!WARNING]
> - This is size 0603. It is smaller than most other parts.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `RC0603FR-07120RL`.
- [ ] Measure it on the table: about 120 ohm.
- [ ] Solder it to `R148`.
- [ ] Measure it on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It reads about 120 ohm on the board.
- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-3.3-01"></a>

### 30. Solder U24

**BASE** · `base-3.3-01` · about 12 min · soldering table

It cleans the SPI clock of this board.

<img src="pictures/base-3.3-01.webp" width="700" alt="Base, top side, marked: U24">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `U24` | 1 | SN74LVC1G17DBVR | `SN74LVC1G17DBVRG4` (in the design: `SN74LVC1G17DBVR`) |

**Way round:** It fits only one way: the two sides have a different number of legs.

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - `U8`, `U22` and `U24` are the same chip.
> - If the print shows something else, stop. Look it up before you solder.

- [ ] Put on the wrist strap.
- [ ] Take one piece out of the bag `SN74LVC1G17DBVRG4`.
- [ ] Read its print with the magnifier: C17 and one character.
- [ ] Turn the chip until its legs fit the pads.
- [ ] Solder it to `U24`.
- [ ] Look at every leg with the magnifier.

How to do it: [Small chip with 3 to 8 legs](techniques.md#sot-small), [film](films/sot-small.mp4).

**Look**

- [ ] All 5 legs have solder. No two neighbours are joined.

**If it is not right**

- A bridge: flux, then braid. Clean and look again.
- A leg without solder: flux, then touch it once with a little solder on the tip.

<a id="base-3.3-02"></a>

### 31. Solder U4

**BASE** · `base-3.3-02` · about 20 min · soldering table

It connects three signals of the controller to the board.

<img src="pictures/base-3.3-02.webp" width="700" alt="Base, top side, marked: U4">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `U4` | 1 | TXU0304PWR | `TXU0304PWR` |

**Way round:** The dot on the chip goes to the printed triangle: LOWER RIGHT.

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - Pin 1 is at the LOWER RIGHT.
> - `U4` and `U5` say `TXU0304`. `U7` says `TXU0204`.
> - If the print shows something else, stop. Look it up before you solder.

- [ ] Put on the wrist strap.
- [ ] Take one piece out of the bag `TXU0304PWR`.
- [ ] Read its print with the magnifier: TXU0304.
- [ ] Find the dot on the chip.
- [ ] Turn the chip until the dot is at the lower right.
- [ ] Solder it to `U4`.
- [ ] Look at every leg with the magnifier.

How to do it: [Chip with 8 to 20 legs in two rows](techniques.md#chip-legs), [film](films/chip-legs.mp4).

**Look**

- [ ] All 14 legs have solder. No two neighbours are joined.
- [ ] The dot is at the triangle, lower right.

**If it is not right**

- A bridge: flux, then braid. Clean and look again.
- A leg without solder: flux, then touch it once with a little solder on the tip.
- Turned the wrong way: take it off with hot air, or with much solder on both sides. Heat it only once.

<a id="base-3.3-03"></a>

### 32. Solder U5

**BASE** · `base-3.3-03` · about 20 min · soldering table

It connects four more signals of the controller to the board.

<img src="pictures/base-3.3-03.webp" width="700" alt="Base, top side, marked: U5">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `U5` | 1 | TXU0304PWR | `TXU0304PWR` |

**Way round:** The dot on the chip goes to the printed triangle: LOWER RIGHT.

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - Pin 1 is at the LOWER RIGHT.
> - `U4` and `U5` say `TXU0304`. `U7` says `TXU0204`.
> - If the print shows something else, stop. Look it up before you solder.

- [ ] Put on the wrist strap.
- [ ] Take one piece out of the bag `TXU0304PWR`.
- [ ] Read its print with the magnifier: TXU0304.
- [ ] Find the dot on the chip.
- [ ] Turn the chip until the dot is at the lower right.
- [ ] Solder it to `U5`.
- [ ] Look at every leg with the magnifier.

How to do it: [Chip with 8 to 20 legs in two rows](techniques.md#chip-legs), [film](films/chip-legs.mp4).

**Look**

- [ ] All 14 legs have solder. No two neighbours are joined.
- [ ] The dot is at the triangle, lower right.

**If it is not right**

- A bridge: flux, then braid. Clean and look again.
- A leg without solder: flux, then touch it once with a little solder on the tip.
- Turned the wrong way: take it off with hot air, or with much solder on both sides. Heat it only once.

<a id="base-3.3-04"></a>

### 33. Solder U7

**BASE** · `base-3.3-04` · about 20 min · soldering table

It connects the signals of the expansion and RUN_OK to the controller.

<img src="pictures/base-3.3-04.webp" width="700" alt="Base, top side, marked: U7">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `U7` | 1 | TXU0204PWR | `TXU0204PWR` |

**Way round:** The dot on the chip goes to the printed triangle: LOWER RIGHT.

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - Pin 1 is at the LOWER RIGHT.
> - `U7` says `TXU0204`, not `TXU0304`.
> - If the print shows something else, stop. Look it up before you solder.

- [ ] Put on the wrist strap.
- [ ] Take one piece out of the bag `TXU0204PWR`.
- [ ] Read its print with the magnifier: TXU0204.
- [ ] Find the dot on the chip.
- [ ] Turn the chip until the dot is at the lower right.
- [ ] Solder it to `U7`.
- [ ] Look at every leg with the magnifier.

How to do it: [Chip with 8 to 20 legs in two rows](techniques.md#chip-legs), [film](films/chip-legs.mp4).

**Look**

- [ ] All 14 legs have solder. No two neighbours are joined.
- [ ] The dot is at the triangle, lower right.

**If it is not right**

- A bridge: flux, then braid. Clean and look again.
- A leg without solder: flux, then touch it once with a little solder on the tip.
- Turned the wrong way: take it off with hot air, or with much solder on both sides. Heat it only once.

<a id="base-3.3-05"></a>

### 34. Solder U8

**BASE** · `base-3.3-05` · about 12 min · soldering table

It cleans the marker signal.

<img src="pictures/base-3.3-05.webp" width="700" alt="Base, top side, marked: U8">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `U8` | 1 | SN74LVC1G17DBVR | `SN74LVC1G17DBVRG4` (in the design: `SN74LVC1G17DBVR`) |

**Way round:** It fits only one way: the two sides have a different number of legs.

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - `U8`, `U22` and `U24` are the same chip.
> - If the print shows something else, stop. Look it up before you solder.

- [ ] Put on the wrist strap.
- [ ] Take one piece out of the bag `SN74LVC1G17DBVRG4`.
- [ ] Read its print with the magnifier: C17 and one character.
- [ ] Turn the chip until its legs fit the pads.
- [ ] Solder it to `U8`.
- [ ] Look at every leg with the magnifier.

How to do it: [Small chip with 3 to 8 legs](techniques.md#sot-small), [film](films/sot-small.mp4).

**Look**

- [ ] All 5 legs have solder. No two neighbours are joined.

**If it is not right**

- A bridge: flux, then braid. Clean and look again.
- A leg without solder: flux, then touch it once with a little solder on the tip.

<a id="base-3.3-06"></a>

### 35. Solder U9

**BASE** · `base-3.3-06` · about 12 min · soldering table

It watches the 5 V supply exactly.

<img src="pictures/base-3.3-06.webp" width="700" alt="Base, top side, marked: U9">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `U9` | 1 | TPS3702CX50DDCR | `TPS3702CX50DDCR` |

**Way round:** The dot on the chip goes to the printed triangle: UPPER LEFT.

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - It has three legs on each side. It also fits turned round. Look for the dot.
> - If the print shows something else, stop. Look it up before you solder.

- [ ] Put on the wrist strap.
- [ ] Take one piece out of the bag `TPS3702CX50DDCR`.
- [ ] Read its print with the magnifier: ZASO.
- [ ] Find the dot on the chip.
- [ ] Turn the chip until the dot is at the upper left.
- [ ] Solder it to `U9`.
- [ ] Look at every leg with the magnifier.

How to do it: [Small chip with 3 to 8 legs](techniques.md#sot-small), [film](films/sot-small.mp4).

**Look**

- [ ] All 6 legs have solder. No two neighbours are joined.
- [ ] The dot is at the triangle, upper left.

**If it is not right**

- A bridge: flux, then braid. Clean and look again.
- A leg without solder: flux, then touch it once with a little solder on the tip.
- Turned the wrong way: take it off with hot air, or with much solder on both sides. Heat it only once.

<a id="base-3.3-07"></a>

### 36. Solder U10

**BASE** · `base-3.3-07` · about 12 min · soldering table

It switches the clock on only when everything is good.

<img src="pictures/base-3.3-07.webp" width="700" alt="Base, top side, marked: U10">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `U10` | 1 | TPS3808G01DBVR | `TPS3808EG01DBVR` (in the design: `TPS3808G01DBVR`) |

**Way round:** The dot on the chip goes to the printed triangle: UPPER LEFT.

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - The chip `TPS3808EG01DBVR` says `EG01`. The older type `TPS3808G01DBVR` says `AVW`. Both are the same function and both are right.
> - It has three legs on each side. It also fits turned round. Look for the dot.
> - If the print shows something else, stop. Look it up before you solder.

- [ ] Put on the wrist strap.
- [ ] Take one piece out of the bag `TPS3808EG01DBVR`.
- [ ] Read its print with the magnifier: EG01.
- [ ] Find the dot on the chip.
- [ ] Turn the chip until the dot is at the upper left.
- [ ] Solder it to `U10`.
- [ ] Look at every leg with the magnifier.

How to do it: [Small chip with 3 to 8 legs](techniques.md#sot-small), [film](films/sot-small.mp4).

**Look**

- [ ] All 6 legs have solder. No two neighbours are joined.
- [ ] The dot is at the triangle, upper left.

**If it is not right**

- A bridge: flux, then braid. Clean and look again.
- A leg without solder: flux, then touch it once with a little solder on the tip.
- Turned the wrong way: take it off with hot air, or with much solder on both sides. Heat it only once.

<a id="base-3.3-08"></a>

### 37. Solder U11

**BASE** · `base-3.3-08` · about 12 min · soldering table

It makes the reference signal strong enough for both boards.

<img src="pictures/base-3.3-08.webp" width="700" alt="Base, top side, marked: U11">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `U11` | 1 | OPA388IDBVT | `OPA388IDBVT` |

**Way round:** It fits only one way: the two sides have a different number of legs.

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - If the print shows something else, stop. Look it up before you solder.

- [ ] Put on the wrist strap.
- [ ] Take one piece out of the bag `OPA388IDBVT`.
- [ ] Read its print with the magnifier: 14KV.
- [ ] Turn the chip until its legs fit the pads.
- [ ] Solder it to `U11`.
- [ ] Look at every leg with the magnifier.

How to do it: [Small chip with 3 to 8 legs](techniques.md#sot-small), [film](films/sot-small.mp4).

**Look**

- [ ] All 5 legs have solder. No two neighbours are joined.

**If it is not right**

- A bridge: flux, then braid. Clean and look again.
- A leg without solder: flux, then touch it once with a little solder on the tip.

<a id="base-3.3-09"></a>

### 38. Solder U22

**BASE** · `base-3.3-09` · about 12 min · soldering table

It cleans the main clock.

<img src="pictures/base-3.3-09.webp" width="700" alt="Base, top side, marked: U22">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `U22` | 1 | SN74LVC1G17DBVR | `SN74LVC1G17DBVRG4` (in the design: `SN74LVC1G17DBVR`) |

**Way round:** It fits only one way: the two sides have a different number of legs.

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - `U8`, `U22` and `U24` are the same chip.
> - If the print shows something else, stop. Look it up before you solder.

- [ ] Put on the wrist strap.
- [ ] Take one piece out of the bag `SN74LVC1G17DBVRG4`.
- [ ] Read its print with the magnifier: C17 and one character.
- [ ] Turn the chip until its legs fit the pads.
- [ ] Solder it to `U22`.
- [ ] Look at every leg with the magnifier.

How to do it: [Small chip with 3 to 8 legs](techniques.md#sot-small), [film](films/sot-small.mp4).

**Look**

- [ ] All 5 legs have solder. No two neighbours are joined.

**If it is not right**

- A bridge: flux, then braid. Clean and look again.
- A leg without solder: flux, then touch it once with a little solder on the tip.

<a id="base-3.4-01"></a>

### 39. Solder Q1

**BASE** · `base-3.4-01` · about 12 min · soldering table

It empties the reference when a supply fails.

<img src="pictures/base-3.4-01.webp" width="700" alt="Base, top side, marked: Q1">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `Q1` | 1 | AO3400A | `AO3400A` |

**Way round:** It fits only one way: the two sides have a different number of legs.

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - No marking is known. Take it straight from its bag.
> - One piece of this bag is for the supply interrupter. It is already used or lies apart.

- [ ] Put on the wrist strap.
- [ ] Take one piece out of the bag `AO3400A`.
- [ ] Turn the chip until its legs fit the pads.
- [ ] Solder it to `Q1`.
- [ ] Look at every leg with the magnifier.

How to do it: [Small chip with 3 to 8 legs](techniques.md#sot-small), [film](films/sot-small.mp4).

**Look**

- [ ] All 3 legs have solder. No two neighbours are joined.

**If it is not right**

- A bridge: flux, then braid. Clean and look again.
- A leg without solder: flux, then touch it once with a little solder on the tip.

<a id="base-3.4-02"></a>

### 40. Solder Q2

**BASE** · `base-3.4-02` · about 12 min · soldering table

It controls `Q1`.

<img src="pictures/base-3.4-02.webp" width="700" alt="Base, top side, marked: Q2">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `Q2` | 1 | AO3400A | `AO3400A` |

**Way round:** It fits only one way: the two sides have a different number of legs.

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - No marking is known. Take it straight from its bag.

- [ ] Put on the wrist strap.
- [ ] Take one piece out of the bag `AO3400A`.
- [ ] Turn the chip until its legs fit the pads.
- [ ] Solder it to `Q2`.
- [ ] Look at every leg with the magnifier.

How to do it: [Small chip with 3 to 8 legs](techniques.md#sot-small), [film](films/sot-small.mp4).

**Look**

- [ ] All 3 legs have solder. No two neighbours are joined.

**If it is not right**

- A bridge: flux, then braid. Clean and look again.
- A leg without solder: flux, then touch it once with a little solder on the tip.

<a id="base-3.4-03"></a>

### 41. Solder 8 diodes BAV199: D1 ... D16

**BASE** · `base-3.4-03` · about 19 min · soldering table

They lead a high voltage at an input away from `U1`.

<img src="pictures/base-3.4-03.webp" width="700" alt="Base, top side, marked: D1, D2, D3, D4, D5, D6, D9, D16">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `D1` `D2` `D3` `D4` `D5` `D6` `D9` `D16` | 8 | BAV199 | `BAV199,215` |

**Way round:** It fits only one way: the two sides have a different number of legs.

> [!WARNING]
> - Count the pieces before you start.
> - `BAV199` and `BAT54` have the same case.

- [ ] Close every other bag.
- [ ] Take 8 pieces out of the bag `BAV199,215`.
- [ ] Read the print of one of them: JY and one letter.
- [ ] Solder them to `D1`, `D2`, `D3`, `D4`, `D5`, `D6`, `D9` and `D16`.
- [ ] Close the bag.

How to do it: [Small chip with 3 to 8 legs](techniques.md#sot-small), [film](films/sot-small.mp4).

**Look**

- [ ] Every part lies flat and straight. All three legs have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt the legs in turns and push it down.
- Wrong type: take it off, clean the pads, take the right one.

<a id="base-3.4-04"></a>

### 42. Solder 3 diodes BAT54: D15, D17, D23

**BASE** · `base-3.4-04` · about 9 min · soldering table

They belong to this stage of the list. The order keeps the iron away from parts that are already there.

<img src="pictures/base-3.4-04.webp" width="700" alt="Base, top side, marked: D15, D17, D23">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `D15` `D17` `D23` | 3 | BAT54 | `BAT54,235` |

**Way round:** It fits only one way: the two sides have a different number of legs.

> [!WARNING]
> - `BAV199` and `BAT54` have the same case.

- [ ] Close every other bag.
- [ ] Take 3 pieces out of the bag `BAT54,235`.
- [ ] Read the print of one of them: L4 and one letter.
- [ ] Solder them to `D15`, `D17` and `D23`.
- [ ] Close the bag.

How to do it: [Small chip with 3 to 8 legs](techniques.md#sot-small), [film](films/sot-small.mp4).

**Look**

- [ ] Every part lies flat and straight. All three legs have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt the legs in turns and push it down.
- Wrong type: take it off, clean the pads, take the right one.

<a id="base-3.5-01"></a>

### 43. Solder 6 parts of 470 pF: C1 ... C6

**BASE** · `base-3.5-01` · about 15 min · soldering table

With the resistors they filter radio signals from the electrode lines.

<img src="pictures/base-3.5-01.webp" width="700" alt="Base, top side, marked: C1, C2, C3, C4, C5, C6">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `C1` `C2` `C3` `C4` `C5` `C6` | 6 | 470pF C0G | `CC0805FRNPO9BN471` |

> [!WARNING]
> - Count the pieces before you start.
> - It has no print. Do not lay it beside another capacitor.
> - There are three small values with C0G in three bags: 470 pF, 430 pF and 100 pF.

- [ ] Close every other bag.
- [ ] Take 6 pieces out of the bag `CC0805FRNPO9BN471`.
- [ ] Measure one of them on the table: about 470 pF.
- [ ] Solder them to `C1`, `C2`, `C3`, `C4`, `C5` and `C6`.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-3.5-02"></a>

### 44. Solder C9 (430 pF)

**BASE** · `base-3.5-02` · about 5 min · soldering table

It belongs to this stage of the list.

<img src="pictures/base-3.5-02.webp" width="700" alt="Base, top side, marked: C9">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `C9` | 1 | 430pF C0G | `GMC21CG431F100NT` |

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - It has no print. Do not lay it beside another capacitor.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `GMC21CG431F100NT`.
- [ ] Measure it on the table: about 430 pF.
- [ ] Solder it to `C9`.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-3.5-03"></a>

### 45. Solder C10 (100 pF)

**BASE** · `base-3.5-03` · about 5 min · soldering table

It belongs to this stage of the list.

<img src="pictures/base-3.5-03.webp" width="700" alt="Base, top side, marked: C10">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `C10` | 1 | 100pF C0G | `C0805C101J5GACTU` |

> [!WARNING]
> - It has no print. Do not lay it beside another capacitor.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `C0805C101J5GACTU`.
- [ ] Measure it on the table: about 100 pF.
- [ ] Solder it to `C10`.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-3.5-04"></a>

### 46. Solder C15 (22 pF)

**BASE** · `base-3.5-04` · about 5 min · soldering table

It belongs to this stage of the list.

<img src="pictures/base-3.5-04.webp" width="700" alt="Base, top side, marked: C15">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `C15` | 1 | 22pF C0G | `C0805C220J5GACTU` |

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - It has no print. Do not lay it beside another capacitor.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `C0805C220J5GACTU`.
- [ ] Measure it on the table: about 22 pF.
- [ ] Solder it to `C15`.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-3.5-05"></a>

### 47. Solder 8 parts of 100 nF: C27 ... C47

**BASE** · `base-3.5-05` · about 19 min · soldering table

They belong to this stage of the list. The order keeps the iron away from parts that are already there.

<img src="pictures/base-3.5-05.webp" width="700" alt="Base, top side, marked: C27, C38, C41, C43, C44, C45, C46, C47">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `C27` `C38` `C41` `C43` `C44` `C45` `C46` `C47` | 8 | 100nF 50V | `CL21B104KBCNNNC` (in the design: `C0805C104K5RACTU`) |

> [!WARNING]
> - It has no print. Do not lay it beside another capacitor.

- [ ] Close every other bag.
- [ ] Take 8 pieces out of the bag `CL21B104KBCNNNC`.
- [ ] Measure one of them on the table: about 100 nF.
- [ ] Solder them to `C27`, `C38`, `C41`, `C43`, `C44`, `C45`, `C46` and `C47`.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-3.5-06"></a>

### 48. Solder 8 parts of 100 nF: C48 ... C114

**BASE** · `base-3.5-06` · about 19 min · soldering table

They belong to this stage of the list. The order keeps the iron away from parts that are already there.

<img src="pictures/base-3.5-06.webp" width="700" alt="Base, top side, marked: C48, C70, C71, C91, C93, C112, C113, C114">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `C48` `C70` `C71` `C91` `C93` `C112` `C113` `C114` | 8 | 100nF 50V | `CL21B104KBCNNNC` (in the design: `C0805C104K5RACTU`) |

> [!WARNING]
> - It has no print. Do not lay it beside another capacitor.

- [ ] Close every other bag.
- [ ] Take 8 pieces out of the bag `CL21B104KBCNNNC`.
- [ ] Measure one of them on the table: about 100 nF.
- [ ] Solder them to `C48`, `C70`, `C71`, `C91`, `C93`, `C112`, `C113` and `C114`.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-3.5-07"></a>

### 49. Solder 5 parts of 1 uF: C28 ... C92

**BASE** · `base-3.5-07` · about 13 min · soldering table

They belong to this stage of the list. The order keeps the iron away from parts that are already there.

<img src="pictures/base-3.5-07.webp" width="700" alt="Base, top side, marked: C28, C32, C35, C40, C92">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `C28` `C32` `C35` `C40` `C92` | 5 | 1uF 25V | `C0805C105K3RACTU` |

> [!WARNING]
> - It has no print. Do not lay it beside another capacitor.

- [ ] Close every other bag.
- [ ] Take 5 pieces out of the bag `C0805C105K3RACTU`.
- [ ] Measure one of them on the table: about 1 uF.
- [ ] Solder them to `C28`, `C32`, `C35`, `C40` and `C92`.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-3.5-08"></a>

### 50. Solder C105 (4.7 uF)

**BASE** · `base-3.5-08` · about 5 min · soldering table

It belongs to this stage of the list.

<img src="pictures/base-3.5-08.webp" width="700" alt="Base, top side, marked: C105">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `C105` | 1 | 4.7uF 25V | `C0805C475K3RACTU` |

> [!WARNING]
> - It has no print. Do not lay it beside another capacitor.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `C0805C475K3RACTU`.
- [ ] Measure it on the table: about 4.7 uF.
- [ ] Solder it to `C105`.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-3.5-09"></a>

### 51. Solder C42 (22 uF), size 1210

**BASE** · `base-3.5-09` · about 5 min · soldering table

It belongs to this stage of the list.

<img src="pictures/base-3.5-09.webp" width="700" alt="Base, top side, marked: C42">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `C42` | 1 | 22uF 25V | `C1210C226K3PACTU` |

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `C1210C226K3PACTU`.
- [ ] Measure it on the table: about 22 uF.
- [ ] Solder it to `C42`.
- [ ] Close the bag.

How to do it: [Bigger part with two ends (1206, 1210, diode, tantalum)](techniques.md#chip-big), [film](films/chip-big.mp4).

**Look**

- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-3.6-01"></a>

### 52. Solder 8 parts of 100 kohm: R1 ... R8

**BASE** · `base-3.6-01` · about 19 min · soldering table

They sit in the electrode lines and limit the current.

<img src="pictures/base-3.6-01.webp" width="700" alt="Base, top side, marked: R1, R2, R3, R4, R5, R6, R7, R8">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R1` `R2` `R3` `R4` `R5` `R6` `R7` `R8` | 8 | 100k | `RG2012P-104-B-T5` |

> [!WARNING]
> - Count the pieces before you start.
> - There are two bags with 100 kohm. Here it is the EXACT type, `RG2012P-104-B-T5`.
> - Stay in the rows of this step. The other 100 kohm type comes later.

- [ ] Close every other bag.
- [ ] Take 8 pieces out of the bag `RG2012P-104-B-T5`.
- [ ] Measure one of them on the table: about 100 kohm.
- [ ] Solder them to `R1`, `R2`, `R3`, `R4`, `R5`, `R6`, `R7` and `R8`.
- [ ] Measure each one on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] Each one reads about 100 kohm on the board.
- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-3.6-02"></a>

### 53. Solder 6 parts of 100 kohm: R9 ... R18

**BASE** · `base-3.6-02` · about 15 min · soldering table

They belong to this stage of the list. The order keeps the iron away from parts that are already there.

<img src="pictures/base-3.6-02.webp" width="700" alt="Base, top side, marked: R9, R10, R11, R12, R17, R18">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R9` `R10` `R11` `R12` `R17` `R18` | 6 | 100k | `RG2012P-104-B-T5` |

> [!WARNING]
> - Count the pieces before you start.
> - There are two bags with 100 kohm. Here it is the EXACT type, `RG2012P-104-B-T5`.

- [ ] Close every other bag.
- [ ] Take 6 pieces out of the bag `RG2012P-104-B-T5`.
- [ ] Measure one of them on the table: about 100 kohm.
- [ ] Solder them to `R9`, `R10`, `R11`, `R12`, `R17` and `R18`.
- [ ] Measure each one on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] Each one reads about 100 kohm on the board.
- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-3.6-03"></a>

### 54. Solder 8 parts of 100 ohm: R41 ... R48

**BASE** · `base-3.6-03` · about 19 min · soldering table

They stop ringing on the signal lines.

<img src="pictures/base-3.6-03.webp" width="700" alt="Base, top side, marked: R41, R42, R43, R44, R45, R46, R47, R48">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R41` `R42` `R43` `R44` `R45` `R46` `R47` `R48` | 8 | 100R | `RC0805FR-13100RL` |

- [ ] Close every other bag.
- [ ] Take 8 pieces out of the bag `RC0805FR-13100RL`.
- [ ] Measure one of them on the table: about 100 ohm.
- [ ] Solder them to `R41`, `R42`, `R43`, `R44`, `R45`, `R46`, `R47` and `R48`.
- [ ] Measure each one on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] Each one reads about 100 ohm on the board.
- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-3.6-04"></a>

### 55. Solder 3 parts of 100 ohm: R70, R95, R141

**BASE** · `base-3.6-04` · about 9 min · soldering table

They belong to this stage of the list. The order keeps the iron away from parts that are already there.

<img src="pictures/base-3.6-04.webp" width="700" alt="Base, top side, marked: R70, R95, R141">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R70` `R95` `R141` | 3 | 100R | `RC0805FR-13100RL` |

- [ ] Close every other bag.
- [ ] Take 3 pieces out of the bag `RC0805FR-13100RL`.
- [ ] Measure one of them on the table: about 100 ohm.
- [ ] Solder them to `R70`, `R95` and `R141`.
- [ ] Measure each one on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] Each one reads about 100 ohm on the board.
- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-3.6-05"></a>

### 56. Solder R153 (82 ohm)

**BASE** · `base-3.6-05` · about 5 min · soldering table

It belongs to this stage of the list.

<img src="pictures/base-3.6-05.webp" width="700" alt="Base, top side, marked: R153">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R153` | 1 | 82R | `RC0805FR-0782RL` |

> [!WARNING]
> - This is size 0805. 82 ohm exists in two sizes.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `RC0805FR-0782RL`.
- [ ] Measure it on the table: about 82 ohm.
- [ ] Solder it to `R153`.
- [ ] Measure it on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It reads about 82 ohm on the board.
- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-3.6-06"></a>

### 57. Solder R152 (499 ohm)

**BASE** · `base-3.6-06` · about 5 min · soldering table

It belongs to this stage of the list.

<img src="pictures/base-3.6-06.webp" width="700" alt="Base, top side, marked: R152">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R152` | 1 | 499R | `CRCW0805499RFKEA` |

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `CRCW0805499RFKEA`.
- [ ] Measure it on the table: about 499 ohm.
- [ ] Solder it to `R152`.
- [ ] Measure it on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It reads about 499 ohm on the board.
- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-3.6-07"></a>

### 58. Solder R96 (680 ohm), size 1206

**BASE** · `base-3.6-07` · about 5 min · soldering table

It belongs to this stage of the list.

<img src="pictures/base-3.6-07.webp" width="700" alt="Base, top side, marked: R96">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R96` | 1 | 680R 1206 | `RC1206FR-07680RL` |

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `RC1206FR-07680RL`.
- [ ] Measure it on the table: about 680 ohm.
- [ ] Solder it to `R96`.
- [ ] Measure it on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Bigger part with two ends (1206, 1210, diode, tantalum)](techniques.md#chip-big), [film](films/chip-big.mp4).

**Look**

- [ ] It reads about 680 ohm on the board.
- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-3.6-08"></a>

### 59. Solder R116 (10 ohm), size 1206

**BASE** · `base-3.6-08` · about 5 min · soldering table

It belongs to this stage of the list.

<img src="pictures/base-3.6-08.webp" width="700" alt="Base, top side, marked: R116">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R116` | 1 | 10R | `ERJ-P08J100V` |

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `ERJ-P08J100V`.
- [ ] Measure it on the table: about 10 ohm.
- [ ] Solder it to `R116`.
- [ ] Measure it on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Bigger part with two ends (1206, 1210, diode, tantalum)](techniques.md#chip-big), [film](films/chip-big.mp4).

**Look**

- [ ] It reads about 10 ohm on the board.
- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-3.6-09"></a>

### 60. Solder 3 parts of 1 kohm: R76, R83, R85

**BASE** · `base-3.6-09` · about 9 min · soldering table

They belong to this stage of the list. The order keeps the iron away from parts that are already there.

<img src="pictures/base-3.6-09.webp" width="700" alt="Base, top side, marked: R76, R83, R85">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R76` `R83` `R85` | 3 | 1k | `RC0805FR-071KL` |

> [!WARNING]
> - Count the pieces before you start.
> - `R84` and `R82` are only for the expansion, `R83` only for the base.

- [ ] Close every other bag.
- [ ] Take 3 pieces out of the bag `RC0805FR-071KL`.
- [ ] Measure one of them on the table: about 1 kohm.
- [ ] Solder them to `R76`, `R83` and `R85`.
- [ ] Measure each one on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] `R76`, `R85` read about 1 kohm on the board.
- [ ] `R83` reads about 912.9 ohm when the stage is finished, not 1 kohm. Other parts beside it cause that. It must not read more than 1 kohm.
- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-3.6-10"></a>

### 61. Solder R115 (2.2 kohm)

**BASE** · `base-3.6-10` · about 5 min · soldering table

It belongs to this stage of the list.

<img src="pictures/base-3.6-10.webp" width="700" alt="Base, top side, marked: R115">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R115` | 1 | 2.2k | `RC0805FR-072K2L` |

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `RC0805FR-072K2L`.
- [ ] Measure it on the table: about 2.2 kohm.
- [ ] Solder it to `R115`.
- [ ] Measure it on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It reads about 2.2 kohm on the board.
- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-3.6-11"></a>

### 62. Solder 2 parts of 2.7 kohm: R30, R130

**BASE** · `base-3.6-11` · about 7 min · soldering table

They belong to this stage of the list. The order keeps the iron away from parts that are already there.

<img src="pictures/base-3.6-11.webp" width="700" alt="Base, top side, marked: R30, R130">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R30` `R130` | 2 | 2.7k | `RC0805FR-072K7L` |

> [!WARNING]
> - `R30` and `R130` are 2.7 kohm. The 10 kohm parts around them look the same.

- [ ] Close every other bag.
- [ ] Take 2 pieces out of the bag `RC0805FR-072K7L`.
- [ ] Measure one of them on the table: about 2.7 kohm.
- [ ] Solder them to `R30` and `R130`.
- [ ] Measure each one on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] Each one reads about 2.7 kohm on the board.
- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-3.6-12"></a>

### 63. Solder 8 parts of 10 kohm: R31 ... R40

**BASE** · `base-3.6-12` · about 19 min · soldering table

They belong to this stage of the list. The order keeps the iron away from parts that are already there.

<img src="pictures/base-3.6-12.webp" width="700" alt="Base, top side, marked: R31, R32, R33, R34, R35, R36, R39, R40">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R31` `R32` `R33` `R34` `R35` `R36` `R39` `R40` | 8 | 10k | `RC0805FR-0710KL` |

> [!WARNING]
> - There are two bags with 10 kohm. Here it is the ordinary type, `RC0805FR-0710KL`.

- [ ] Close every other bag.
- [ ] Take 8 pieces out of the bag `RC0805FR-0710KL`.
- [ ] Measure one of them on the table: about 10 kohm.
- [ ] Solder them to `R31`, `R32`, `R33`, `R34`, `R35`, `R36`, `R39` and `R40`.
- [ ] Measure each one on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] `R31`, `R32`, `R33`, `R34`, `R35`, `R36`, `R40` read about 10 kohm on the board.
- [ ] `R39` reads about 1.286 kohm when the stage is finished, not 10 kohm. Other parts beside it cause that. It must not read more than 10 kohm.
- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-3.6-13"></a>

### 64. Solder 7 parts of 10 kohm: R49 ... R143

**BASE** · `base-3.6-13` · about 17 min · soldering table

They belong to this stage of the list. The order keeps the iron away from parts that are already there.

<img src="pictures/base-3.6-13.webp" width="700" alt="Base, top side, marked: R49, R71, R87, R101, R111, R112, R143">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R49` `R71` `R87` `R101` `R111` `R112` `R143` | 7 | 10k | `RC0805FR-0710KL` |

> [!WARNING]
> - There are two bags with 10 kohm. Here it is the ordinary type, `RC0805FR-0710KL`.

- [ ] Close every other bag.
- [ ] Take 7 pieces out of the bag `RC0805FR-0710KL`.
- [ ] Measure one of them on the table: about 10 kohm.
- [ ] Solder them to `R49`, `R71`, `R87`, `R101`, `R111`, `R112` and `R143`.
- [ ] Measure each one on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] `R49`, `R71`, `R87`, `R101`, `R112`, `R143` read about 10 kohm on the board.
- [ ] `R111` reads about 9.099 kohm when the stage is finished, not 10 kohm. Other parts beside it cause that. It must not read more than 10 kohm.
- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-3.6-14"></a>

### 65. Solder R100 (10 kohm)

**BASE** · `base-3.6-14` · about 5 min · soldering table

It belongs to this stage of the list.

<img src="pictures/base-3.6-14.webp" width="700" alt="Base, top side, marked: R100">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R100` | 1 | 10k 0.1% | `RT0805BRD0710KL` |

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - There are two bags with 10 kohm. Here it is the EXACT type, `RT0805BRD0710KL`.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `RT0805BRD0710KL`.
- [ ] Measure it on the table: about 10 kohm.
- [ ] Solder it to `R100`.
- [ ] Measure it on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] `R100` reads about 9.527 kohm when the stage is finished, not 10 kohm. Other parts beside it cause that. It must not read more than 10 kohm.
- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-3.6-15"></a>

### 66. Solder R37 (36 kohm)

**BASE** · `base-3.6-15` · about 5 min · soldering table

It belongs to this stage of the list.

<img src="pictures/base-3.6-15.webp" width="700" alt="Base, top side, marked: R37">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R37` | 1 | 36k | `RC0805FR-0736KL` |

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `RC0805FR-0736KL`.
- [ ] Measure it on the table: about 36 kohm.
- [ ] Solder it to `R37`.
- [ ] Measure it on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It reads about 36 kohm on the board.
- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-3.6-16"></a>

### 67. Solder 2 parts of 47 kohm: R74, R75

**BASE** · `base-3.6-16` · about 7 min · soldering table

They belong to this stage of the list. The order keeps the iron away from parts that are already there.

<img src="pictures/base-3.6-16.webp" width="700" alt="Base, top side, marked: R74, R75">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R74` `R75` | 2 | 47k | `RC0805FR-0747KL` |

- [ ] Close every other bag.
- [ ] Take 2 pieces out of the bag `RC0805FR-0747KL`.
- [ ] Measure one of them on the table: about 47 kohm.
- [ ] Solder them to `R74` and `R75`.
- [ ] Measure each one on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] Each one reads about 47 kohm on the board.
- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-3.6-17"></a>

### 68. Solder 4 parts of 100 kohm: R56, R57, R88, R124

**BASE** · `base-3.6-17` · about 11 min · soldering table

They belong to this stage of the list. The order keeps the iron away from parts that are already there.

<img src="pictures/base-3.6-17.webp" width="700" alt="Base, top side, marked: R56, R57, R88, R124">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R56` `R57` `R88` `R124` | 4 | 100k | `RC0805FR-13100KL` |

> [!WARNING]
> - There are two bags with 100 kohm. Here it is the ordinary type, `RC0805FR-13100KL`.

- [ ] Close every other bag.
- [ ] Take 4 pieces out of the bag `RC0805FR-13100KL`.
- [ ] Measure one of them on the table: about 100 kohm.
- [ ] Solder them to `R56`, `R57`, `R88` and `R124`.
- [ ] Measure each one on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] Each one reads about 100 kohm on the board.
- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-3.6-18"></a>

### 69. Solder R99 (140 kohm)

**BASE** · `base-3.6-18` · about 5 min · soldering table

It belongs to this stage of the list.

<img src="pictures/base-3.6-18.webp" width="700" alt="Base, top side, marked: R99">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R99` | 1 | 140k | `RT0805BRD07140KL` |

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `RT0805BRD07140KL`.
- [ ] Measure it on the table: about 140 kohm.
- [ ] Solder it to `R99`.
- [ ] Measure it on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] `R99` reads about 47.24 kohm when the stage is finished, not 140 kohm. Other parts beside it cause that. It must not read more than 140 kohm.
- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-3.6-19"></a>

### 70. Solder R20 (220 kohm)

**BASE** · `base-3.6-19` · about 5 min · soldering table

With `C10` it sets how fast the BIAS output works.

<img src="pictures/base-3.6-19.webp" width="700" alt="Base, top side, marked: R20">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R20` | 1 | 220k | `RC0805FR-13220KL` (in the design: `RC0805FR-07220KL`) |

- [ ] Close every other bag.
- [ ] Take 1 piece out of the bag `RC0805FR-13220KL`.
- [ ] Measure it on the table: about 220 kohm.
- [ ] Solder it to `R20`.
- [ ] Measure it on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] It reads about 220 kohm on the board.
- [ ] It lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-3.6-20"></a>

### 71. Solder 2 parts of 499 kohm: R21, R22

**BASE** · `base-3.6-20` · about 7 min · soldering table

They belong to this stage of the list. The order keeps the iron away from parts that are already there.

<img src="pictures/base-3.6-20.webp" width="700" alt="Base, top side, marked: R21, R22">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `R21` `R22` | 2 | 499k | `RC0805FR-07499KL` |

> [!WARNING]
> - Count the pieces before you start.

- [ ] Close every other bag.
- [ ] Take 2 pieces out of the bag `RC0805FR-07499KL`.
- [ ] Measure one of them on the table: about 499 kohm.
- [ ] Solder them to `R21` and `R22`.
- [ ] Measure each one on the board, one probe on each end.
- [ ] Close the bag.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] Each one reads about 499 kohm on the board.
- [ ] Every part lies flat and straight. Both ends have a hollow curve of solder.

**If it is not right**

- Crooked or lifted: melt both ends in turns and push it down.
- Another value: take it off. Compare the bag again.

<a id="base-3.7-01"></a>

### 72. Solder C24 (100 uF), the tantalum capacitor

**BASE** · `base-3.7-01` · about 5 min · soldering table

It belongs to the reference inside `U1`. Its charging takes almost 10 s at every start.

<img src="pictures/base-3.7-01.webp" width="700" alt="Base, top side, marked: C24">

| Place | Pieces | Part | Part number |
| --- | --- | --- | --- |
| `C24` | 1 | 100uF 6.3V | `293D107X96R3B2TE3` |

**Way round:** The band on the part is PLUS. It goes to the printed `+`, at the upper end.

> [!WARNING]
> - If it jumps away, stop at once and look for it before you move your chair.
> - On many other capacitors the stripe is minus. Here the band is PLUS.
> - Turned round, it is destroyed at power-on. It can burn.
> - Do not touch the body with the iron. Longer than 3 s: use a fresh part, says the maker.

- [ ] Close every other bag.
- [ ] Take the one piece out of the bag `293D107X96R3B2TE3`.
- [ ] Find the band on it. The band is PLUS.
- [ ] Turn the band to the printed `+`.
- [ ] Solder one end. Not longer than 3 s.
- [ ] Wait until it is cold.
- [ ] Look again: is the band at the `+`?
- [ ] Solder the other end. Not longer than 3 s.
- [ ] Take a photo of it.

How to do it: [Bigger part with two ends (1206, 1210, diode, tantalum)](techniques.md#chip-big), [film](films/chip-big.mp4).

**Look**

- [ ] It lies flat and straight. Both ends have a hollow curve of solder.
- [ ] The photo shows the band at the `+`, at the upper end.

**If it is not right**

- Crooked: melt both ends in turns and push it down, not longer than 3 s at each end.
- The band is at the wrong end: no power. Take the part off and solder a new one.

<a id="base-3.7-02"></a>

### 73. Clean the board and look at it

**BASE** · `base-3.7-02` · about 15 min · soldering table

Old flux can conduct a little and hides bad joints.

<img src="pictures/base-3.7-02.webp" width="700" alt="Clean the board and look at it">

- [ ] Put alcohol on the joints of this stage.
- [ ] Brush them in one direction.
- [ ] Dab the board with a cloth without fluff.
- [ ] Repeat it until nothing sticks.
- [ ] Let it dry.
- [ ] Look at every joint with the magnifier.

**Look**

- [ ] `R58`, `R72`, `R98` and `R113` are empty. `J17` is empty.
- [ ] No solder ball lies between two pads.

<a id="base-3.7-03"></a>

### 74. Measure stages 2 and 3

**BASE** · `base-3.7-03` · about 25 min · soldering table

Now many parts are connected in parallel. A short shows as a low number.

These steps must be done and good: [Base: repeat the readings of the power section](09-test-a.md#base-A6-02).

<img src="pictures/base-3.7-03.webp" width="410" alt="Base, top side, marked: R58, R98, R72, R113, J18, picture 1 of 3">
<img src="pictures/base-3.7-03-2.webp" width="410" alt="Base, top side, marked: R58, R98, R72, R113, J18, picture 2 of 3">
<img src="pictures/base-3.7-03-3.webp" width="410" alt="Base, top side, marked: R58, R98, R72, R113, J18, picture 3 of 3">

> [!WARNING]
> - Too low? Swap red and black. The higher reading counts.
> - Four places must stay empty. You measure across their empty pads.

- [ ] Lay the board on the mat, no lead connected.
- [ ] Take the 10 readings in their order.
- [ ] Find `J18` for the last one: hole 1 is the square pad at the upper left.
- [ ] Count the upper row from the left: 1, 3, 5.
- [ ] Count the lower row from the left: 2, 4, 6, 8.
- [ ] Touch the bare holes 5 and 8 with the tips.

How to do it: [Measuring without power](techniques.md#measure), [film](films/measure.mp4).

**Readings**

Meter: resistance, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-3.7-01` | SW1.2 | TP1 | 42.74 kohm | 44.3 kohm | |
| `base-3.7-02` | U23.3 | TP1 | 13.16 kohm | 13.51 kohm | |
| `base-3.7-03` | U23.3 | SW1.2 | 35.82 kohm | 37.28 kohm | |
| `base-3.7-04` | TP5 | TP1 | 241 ohm | 251.7 ohm | |
| `base-3.7-05` | TP6 | TP1 | 446.4 ohm | 466.1 ohm | |
| `base-3.7-06` | R58.1 | R58.2 | 1 Mohm | open (OL) | |
| `base-3.7-07` | R98.1 | R98.2 | 1 Mohm | open (OL) | |
| `base-3.7-08` | R72.1 | R72.2 | 10.23 kohm | 10.69 kohm | |
| `base-3.7-09` | R113.1 | R113.2 | 9.346 kohm | 9.766 kohm | |
| `base-3.7-10` | J18.5<br><sub>Read it again after Test B. A forgotten bridge reads about 0.9 kohm.</sub> | J18.8 | 10.29 kohm | 10.75 kohm | |

<details><summary>Where to hold the probes: 12 pictures</summary>

`base-3.7-01`<br><img src="pictures/reading-base-3.7-01.webp" width="460" alt="base-3.7-01: red on SW1.2, black on TP1">

`base-3.7-01`<br><img src="pictures/reading-base-3.7-01-2.webp" width="460" alt="base-3.7-01: red on SW1.2, black on TP1">

`base-3.7-02`<br><img src="pictures/reading-base-3.7-02.webp" width="460" alt="base-3.7-02: red on U23.3, black on TP1">

`base-3.7-02`<br><img src="pictures/reading-base-3.7-02-2.webp" width="460" alt="base-3.7-02: red on U23.3, black on TP1">

`base-3.7-03`<br><img src="pictures/reading-base-3.7-03.webp" width="460" alt="base-3.7-03: red on U23.3, black on SW1.2">

`base-3.7-04`<br><img src="pictures/reading-base-3.7-04.webp" width="460" alt="base-3.7-04: red on TP5, black on TP1">

`base-3.7-05`<br><img src="pictures/reading-base-3.7-05.webp" width="460" alt="base-3.7-05: red on TP6, black on TP1">

`base-3.7-06`<br><img src="pictures/reading-base-3.7-06.webp" width="460" alt="base-3.7-06: red on R58.1, black on R58.2">

`base-3.7-07`<br><img src="pictures/reading-base-3.7-07.webp" width="460" alt="base-3.7-07: red on R98.1, black on R98.2">

`base-3.7-08`<br><img src="pictures/reading-base-3.7-08.webp" width="460" alt="base-3.7-08: red on R72.1, black on R72.2">

`base-3.7-09`<br><img src="pictures/reading-base-3.7-09.webp" width="460" alt="base-3.7-09: red on R113.1, black on R113.2">

`base-3.7-10`<br><img src="pictures/reading-base-3.7-10.webp" width="460" alt="base-3.7-10: red on J18.5, black on J18.8">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-3.7-01`: VBAT, with the U10 divider on the base.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. If it stays low, there is a bridge from the input supply (VBAT) to ground. Look at the parts of stages 2 and 3 with the magnifier. No power before it is gone.
  - **Too high:** A resistor on the input supply (VBAT) is missing, wrong, or has an open joint.
  - **Open:** You are not on the right points, or a joint is open.
- `base-3.7-02`, `base-3.7-03`: U23 threshold divider on the finished board.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge at the parts named in the line above.
  - **Too high:** A part is missing or wrong, or a joint is bad.
  - **Open:** A joint is open, or a probe does not touch the point.
- `base-3.7-04`: No short on AVDD before U1.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. If it stays low, there is a bridge from the 5 V supply (AVDD) to ground. Look at the parts of stages 2 and 3 with the magnifier. No power before it is gone.
  - **Too high:** A resistor on the 5 V supply (AVDD) is missing, wrong, or has an open joint.
  - **Open:** You are not on the right points, or a joint is open.
- `base-3.7-05`: No short on DVDD before U1.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. If it stays low, there is a bridge from the 3.3 V supply (DVDD) to ground. Look at the parts of stages 2 and 3 with the magnifier. No power before it is gone.
  - **Too high:** A resistor on the 3.3 V supply (DVDD) is missing, wrong, or has an open joint.
  - **Open:** You are not on the right points, or a joint is open.
- `base-3.7-06`: R58 empty.
  - **Too low:** Something is on the place R58: a part or solder. R58 must stay empty on both boards. Clean it.
- `base-3.7-07`: R98 empty.
  - **Too low:** Something is on the place R98: a part or solder. R98 must stay empty on both boards. Clean it.
- `base-3.7-08`: R72 empty, only the parts around it are read.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge at the parts named in the line above.
  - **Too high:** A part is missing or wrong, or a joint is bad.
  - **Open:** A joint is open, or a probe does not touch the point.
- `base-3.7-09`: R113 empty, only the parts around it are read.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge at the parts named in the line above.
  - **Too high:** A part is missing or wrong, or a joint is bad.
  - **Open:** A joint is open, or a probe does not touch the point.
- `base-3.7-10`: No bridge at R107.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge at the parts named in the line above.
  - **Too high:** A part is missing or wrong, or a joint is bad.
  - **Open:** A joint is open, or a probe does not touch the point.

</details>

**If it is not right**

- One STOP: no power, no `U1`. Do what the reading says.

---

Before: [9. Test A of both boards](09-test-a.md) | [All pages](README.md) | Next: [11. Test B of the base](11-test-b.md)
