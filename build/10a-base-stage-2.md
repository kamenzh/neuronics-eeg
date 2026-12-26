# 10a. Base: stage 2 (underside)

Before: [9c. Expansion: Test A, hooks off and reflash](09c-test-a-expansion.md) | [All pages](README.md) | Next: [10b. Base: stage 3 (top)](10b-base-stage-3.md)

Only after Test A of the base. All parts on the underside.

| | |
| --- | --- |
| Steps | 24 |
| Time | 3 h 57 min at the soldering table. Estimated, not measured. Take more time if you need it. |
| Before this page | [9b. Base: Test A](09b-test-a-base.md), [9c. Expansion: Test A, hooks off and reflash](09c-test-a-expansion.md) |

> [!CAUTION]
> **Stops on this page:**
> - Stage 2 only after Test A of this board is GOOD and the hooks are off. Step: [Solder U13](#base-2.1-02).

**Electrodes stay off people and animals.** `R155` is a place on the board, `U23.3` is pad 3 of `U23`. The part numbers are in [Order the parts](02-parts.md).

<details><summary><b>The 24 steps of this page</b></summary>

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

</details>

<a id="base-2.1-01"></a>

### 1. Put the board on legs, underside up

**BASE** · `base-2.1-01` · about 10 min · soldering table

The whole underside is soldered in one go. The top side already has tall parts.

These steps must be done and good: [Base: repeat the readings of the power section](09c-test-a-expansion.md#base-A6-02).

<img src="pictures/base-2.1-01.webp" width="700" alt="The board on four legs, underside up. The legs stand on the top side.">

> [!WARNING]
> - The legs stand on the top side. They are longer than the fuse `F1`.
> - Now the print of the underside must read upright. Then the row of the jacks is at the RIGHT.
> - Hand tight only.

- [ ] Take the four 12 mm spacers and the four 10 mm feet.
- [ ] Screw the stud of each 10 mm foot into a 12 mm spacer.
- [ ] Put the studs of the four 12 mm spacers through the corner holes from the TOP side of the board.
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
> These steps must be done and good: [Base: repeat the readings of the power section](09c-test-a-expansion.md#base-A6-02).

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

---

Before: [9c. Expansion: Test A, hooks off and reflash](09c-test-a-expansion.md) | [All pages](README.md) | Next: [10b. Base: stage 3 (top)](10b-base-stage-3.md)
