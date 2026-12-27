# 6. Carrier and cables

Before: [5. Practice](05-practice.md) | [All pages](README.md) | Next: [7. Tools for the tests](07-test-tools.md)

The last step needs a supply with a current limit. You may do it on the day of Test A.

| | |
| --- | --- |
| Steps | 41 |
| Time | 9 h 59 min at the soldering table and 20 min at the measuring table. Estimated, not measured. Take more time if you need it. |
| Before this page | [3. Prepare: tools, safety, module and program](03-prepare.md), [5. Practice](05-practice.md) |

> [!CAUTION]
> **Stops on this page:**
> - No power before all readings of the ribbon and of the carrier are GOOD. Step: [Check the 5 V of the carrier](#carrier-37).

**Electrodes stay off people and animals.**

<details><summary><b>The 41 steps of this page</b></summary>

1. [Mark the carrier board, part side](#carrier-01)
2. [Mark the carrier board, solder side](#carrier-02)
3. [Try the thickest parts without solder](#carrier-03)
4. [Drill the mounting holes](#carrier-04)
5. [Fit the resistors RH1 to RH6](#carrier-05)
6. [Fit the resistors RH7 to RH12](#carrier-06)
7. [Fit the diode DH1](#carrier-07)
8. [Fit the Zener diode DH2](#carrier-08)
9. [Fit the capacitor CH2](#carrier-09)
10. [Fit the capacitor CH3](#carrier-10)
11. [Fit the fuse FH1](#carrier-11)
12. [Fit the capacitor CH4](#carrier-12)
13. [Fit the capacitor CH1](#carrier-13)
14. [Fit the regulator UH1](#carrier-14)
15. [Fit the box header JH1](#carrier-15)
16. [Fit the single pin JH2](#carrier-16)
17. [Cut one pin of the MODULE](#carrier-17)
18. [Fit the two socket strips](#carrier-18)
19. [Glue the key into socket L6](#carrier-19)
20. [Prepare the wires](#carrier-20)
21. [Solder links 1 to 6: the supply](#carrier-21)
22. [Solder links 7 to 11: the input and CH3](#carrier-22)
23. [Solder links 12 to 13: the two ground wires](#carrier-23)
24. [Solder links 14 to 19: GPIO4, GPIO5 and GPIO6](#carrier-24)
25. [Solder links 20 to 25: GPIO7, GPIO8 and GPIO9](#carrier-25)
26. [Solder links 26 to 30: GPIO10, GPIO11 and 3V3](#carrier-26)
27. [Solder links 31 to 34: GPIO12 and GPIO13](#carrier-27)
28. [Solder links 35 to 38: GPIO2 and RUN_OK](#carrier-28)
29. [Solder the host lead](#carrier-29)
30. [Fit feet and guard](#carrier-30)
31. [Clean the carrier and look at it](#carrier-31)
32. [Make the supply lead for the EEG board](#cable-01)
33. [Check the ribbon: every wire](#cable-02)
34. [Check the ribbon: no neighbours touch](#cable-03)
35. [Close hole 2 of one plug](#cable-04)
36. [Measure the carrier: signals](#carrier-32)
37. [Measure the carrier: neighbours at JH1](#carrier-33)
38. [Measure the carrier: neighbours at the sockets](#carrier-34)
39. [Measure the carrier: the supply](#carrier-35)
40. [Try to break the USB rule](#carrier-36)
41. [Check the 5 V of the carrier](#carrier-37)

</details>

<details><summary><b>What lies on the table</b></summary>

| Thing | What for | If you have none |
| --- | --- | --- |
| Perfboard EXP2, 58 x 86 mm | It becomes the carrier. | Nothing: the drawings are made for this board. |
| Pen and a fine paint marker | For notes and marks. | Nail polish for the marks. |
| Two box headers BHR-14-VUA | `JH1` on the carrier and `J11` on the base. | Nothing. Both are needed. |
| Socket strip 1x20, about 8.5 mm high | It holds the module. You cut it into two rows of nine. | Two strips 1x9 of the same height. |
| Small side cutters | They cut wires. | Sharp nail clippers for thin wire. |
| Hand drill, 3.2 mm | For two holes of the carrier and for the box of the dummy source. | A sharp round file. |
| Goggles | Cut leads fly into the eyes. | Your own glasses. |
| Screws M3 and one nut M3 | For the feet and the guard of the carrier. | Nothing. |
| Soldering iron with a set temperature, fine chisel tip and a thinner tip | All joints. | Nothing. An iron without a set temperature is too hot. |
| Solder wire Chip Quik SMD2SW.015, 60/40, 0.38 mm | All joints. | Another thin 60/40 wire with flux inside. No lead-free wire. |
| Magnifier 10x | You check every joint and read the prints with it. | The camera of a phone, very close. |
| 12 resistors 470 ohm | In the signal lines of the carrier. | Nothing. |
| Multimeter with capacitance and 10 Mohm range | For about 400 readings. | Nothing. |
| Notebook | Every reading and every surprise goes into it. | Not needed. |
| Two diodes 1N5819 | One on the carrier, one in the test lead of the expansion. | Nothing. |
| Zener diode 5.6 V, 1.3 W (BZX85C5V6) | It protects the module. | Nothing. |
| Two capacitors 100 nF with wires, at most 7 mm high | On the carrier. | Nothing. |
| Two tweezers, one straight, one bent | They hold the small parts. | One fine pair. |
| Caliper | It measures lengths and the gap of the stack. | Nothing for the gap. |
| Fuse MF-R050 | On the carrier. It heals itself when it is cold. | Nothing. |
| Capacitor 10 uF, 50 V | On the carrier. | Nothing. |
| Two capacitors 100 uF, 25 V, 6.3 mm | One on the carrier, one in the interrupter. | Nothing. |
| Regulator 7805 | It makes 5 V on the carrier. | Nothing. |
| Ribbon cable, 14 wires, 15 cm, with two plugs 2x7 | It joins the carrier and the base. | A ribbon of at most 17.5 cm. Never longer. |
| Pin strip 1x40, 2.54 mm, pins 0.64 mm square | It gives the single pins for boards, carrier and adapters. | Single pins `61300111121`. |
| Wrist strap against static charge | It protects the chips from sparks. | Touch bare metal of a heater often. That is worse. |
| ESP32-S3-Zero with pins | The controller. In Test A it is the pulse source. | Nothing. No other ESP32 fits. |
| Glue | It holds the key pin. | Epoxy or super glue, both work. |
| Network cable, 1 m, eight stiff wires | Links of the carrier. Every link has its colour. | Other stiff wire 24 AWG. Then write down your own colours. |
| Sticky labels and paper flags | For wires that look the same. | Paper and tape. |
| Solder braid, 1.5 to 2.5 mm | It takes bridges away. | Nothing. |
| Two flexible wires, red and black, about 22 AWG, 1 m each | The host lead and the lead of the expansion, 50 cm each. | Your own test leads, cut in the middle. |
| Cable ties | They hold the wires of the carrier. | Strong thread. |
| 4 mm plugs, four red and four black | For the EEG lead, the host lead, the interrupter and the lead of the expansion. | Eight of one colour. Then the red sleeve and a label mark plus. |
| Red shrink sleeve, 3 mm | It marks plus. | Red tape. |
| USB guard, printed | made by you in [Get the USB guard printed](03-prepare.md#prep-05) | |
| Four spacers M3 x 10 mm | The feet of the carrier. | Longer spacers. |
| Small screwdriver | For the M3 screws. | Not needed. |
| Small file | It cleans the guard and smooths cut edges. | Sand paper. |
| Alcohol (isopropyl), brush and cloth without fluff | It takes the flux away. | Nothing. No petrol, no perfume. |
| Plug XHP-2 | The end of the EEG lead. | Nothing. |
| Wire ASXHSXH22K305 with a contact at both ends | You cut it in the middle for the EEG lead. | Nothing. |
| Bare wire, about 0.5 mm | Links, hooks and thin wires for socket holes. | A stripped wire of the network cable. |
| Three jumper wires with a socket on both ends, 20 cm | RUN_OK and the two wires of the pulse source. | A jumper wire and a short pin. |
| Wooden toothpick | It closes hole 2 of the ribbon plug. | A thin plastic stick. |
| Two resistors 330 ohm, 0.5 W | A load for the supplies. | Two 680 ohm in parallel for each one. |
| USB-C cable that carries data | It writes the program onto the module. | Another one. Many cables only charge. |
| Every other USB-C plug you own | The guard must stop all of them. | Not needed. |
| Thin paper | For the test of the USB guard. | Not needed. |
| Host supply: a second output, 8.5 V, limit 500 mA, output floats | It feeds the carrier. | The second output of one supply, if the manual says that the two are isolated. |

</details>

## Prepare the perfboard

<a id="carrier-01"></a>

### 1. Mark the carrier board, part side

**CARRIER** · `carrier-01` · about 10 min · soldering table

All parts and wires are found by hole numbers. A wrong start moves everything.

<img src="pictures/carrier-01.webp" width="700" alt="Mark the carrier board, part side">

> [!WARNING]
> - All hole numbers are those of the drawing: column/row. On the board itself count three rows more, because row 1 of the drawing is its 4th row.

- [ ] Take the perfboard EXP2.
- [ ] Turn the side without copper up.
- [ ] Find the short side with three short columns.
- [ ] Turn that side to the right.
- [ ] Find the top hole of the single short column on the left. This is hole 1/1 of the drawing.
- [ ] Write "column 1" and "row 1" beside it.
- [ ] Write small numbers 5, 10, 15, 20 and 25 above the columns.

**Look**

- [ ] From hole 1/1 you count 31 columns to the right edge.

**If it is not right**

- Another number of columns or holes: this is another board. Stop and compare it with the picture.

<a id="carrier-02"></a>

### 2. Mark the carrier board, solder side

**CARRIER** · `carrier-02` · about 10 min · soldering table

You solder on this side. Everything is mirrored here.

<img src="pictures/carrier-02.webp" width="700" alt="Mark the carrier board, solder side">

- [ ] Turn the board over like a page of a book.
- [ ] Find the single short column. It is now on the right.
- [ ] Write "column 1" and "row 1" beside its top hole.
- [ ] Write the same small numbers above the columns, now from right to left.

**Look**

- [ ] The hole you marked is the same hole on both sides. Push a wire through to prove it.

<a id="carrier-03"></a>

### 3. Try the thickest parts without solder

**CARRIER** · `carrier-03` · about 15 min · soldering table

The holes of this board were counted on a photo. Today you learn if the pins fit.

<img src="pictures/carrier-03.webp" width="700" alt="Try the thickest parts without solder">

> [!WARNING]
> - Push by hand only. If a pin jams, do not force it and do not drill: the copper ring would come off.
> - Cut the strip through the 10th contact, not between two.

- [ ] Cut the socket strip 1x20 into two strips of 9. One contact is lost at the cut.
- [ ] Put the box header `JH1` into its holes: pin 1 at 10/11, pin 14 at 11/17.
- [ ] Put one socket strip into 21/11 to 21/19.
- [ ] Put the other strip into 27/11 to 27/19.
- [ ] Look from the side: do all three lie flat?
- [ ] Take them out again.

**Look**

- [ ] Every pin goes in by hand.
- [ ] The plastic lies flat on the board.
- [ ] Both strips have 9 good contacts.

**If it is not right**

- A pin jams: stop. Another board type is needed. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues) first.

<a id="carrier-04"></a>

### 4. Drill the mounting holes

**CARRIER** · `carrier-04` · about 15 min · soldering table

24/7 is for the guard screw, 4/3 for the cable tie, and the four corners hold the feet. Drilling before soldering protects the parts.

<img src="pictures/carrier-04.webp" width="700" alt="Drill the mounting holes">

> [!WARNING]
> - Do not drill any signal pad.
> - Wear goggles. Put wood below the board.

- [ ] Find hole 24/7.
- [ ] Drill it to 3.2 mm.
- [ ] Find hole 4/3.
- [ ] Drill it to 3.2 mm.
- [ ] Try an M3 screw in each of the four corner holes.
- [ ] Drill any tight corner hole to 3.2 mm now, while the board is bare.
- [ ] Remove the dust and the loose copper.

**Look**

- [ ] An M3 screw goes through 24/7 and through all four corner holes.

## Fit the parts

<a id="carrier-05"></a>

### 5. Fit the resistors RH1 to RH6

**CARRIER** · `carrier-05` · about 15 min · soldering table

Each signal goes through one of them. They stop ringing on the ribbon and limit the current if two outputs meet.

<img src="pictures/carrier-05.webp" width="700" alt="Fit the resistors RH1 to RH6">

Places in the drawing: `RH1`, `RH2`, `RH3`, `RH4`, `RH5`, `RH6`.

> [!WARNING]
> - Leave enough of each lead for the links: solder at the pad, do not bend the lead to the next hole.
> - They lie flat on the board, any way round.

- [ ] Take six resistors of 470 ohm.
- [ ] Measure each one: 465 to 475 ohm.
- [ ] Write the six numbers into the notebook.
- [ ] Bend the leads to four holes apart, 10.16 mm.
- [ ] Put `RH1` into 14/8 and 18/8.
- [ ] Put the others below it, one row each, down to `RH6` in 14/13 and 18/13.
- [ ] Bend the leads a little on the solder side.
- [ ] Solder both ends of each one.
- [ ] Cut the ends.

How to do it: [Part with wires or pins through the board](techniques.md#through-hole), [film](films/through-hole.mp4).

**Look**

- [ ] Six resistors lie side by side in rows 8 to 13.
- [ ] You measured each one before it went in: 465 to 475 ohm.

**If it is not right**

- Outside 465 to 475 ohm: take another one.

<a id="carrier-06"></a>

### 6. Fit the resistors RH7 to RH12

**CARRIER** · `carrier-06` · about 15 min · soldering table

Each signal goes through one of them. They stop ringing on the ribbon and limit the current if two outputs meet.

<img src="pictures/carrier-06.webp" width="700" alt="Fit the resistors RH7 to RH12">

Places in the drawing: `RH7`, `RH8`, `RH9`, `RH10`, `RH11`, `RH12`.

> [!WARNING]
> - Leave enough of each lead for the links: solder at the pad, do not bend the lead to the next hole.
> - They lie flat on the board, any way round.
> - Write all twelve numbers into [record/readings.csv](record/readings.csv) (rows `carrier-rh (1 of 12)` to `(12 of 12)`). Numbers 1 to 6 are `RH1` to `RH6` of the step before, numbers 7 to 12 are `RH7` to `RH12`.

- [ ] Take six resistors of 470 ohm.
- [ ] Measure each one: 465 to 475 ohm.
- [ ] Write the six numbers into the notebook.
- [ ] Bend the leads to four holes apart, 10.16 mm.
- [ ] Put `RH7` into 14/14 and 18/14.
- [ ] Put the others below it, one row each, down to `RH12` in 14/19 and 18/19.
- [ ] Bend the leads a little on the solder side.
- [ ] Solder both ends of each one.
- [ ] Cut the ends.
- [ ] Type all twelve numbers below: first `RH1` to `RH6` from your notebook, then `RH7` to `RH12`.

How to do it: [Part with wires or pins through the board](techniques.md#through-hole), [film](films/through-hole.mp4).

**Look**

- [ ] Six resistors lie side by side in rows 14 to 19.

**Readings**

Meter: resistance, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `carrier-rh` | one lead<br><sub>12 pieces, one after the other. Write down every one.</sub> | other lead | 465 ohm | 475 ohm | |

<details><summary>If a reading is not good, and what each one shows</summary>

- `carrier-rh`: All twelve resistors are 470 ohm.
  - **Too low:** Wrong resistor. Do not fit it.
  - **Too high:** Wrong resistor. Do not fit it.
  - **Open:** A probe does not touch, or the resistor is broken.

</details>

**If it is not right**

- Outside 465 to 475 ohm: take another one.

<a id="carrier-07"></a>

### 7. Fit the diode DH1

**CARRIER** · `carrier-07` · about 5 min · soldering table

It blocks the supply if plus and minus are exchanged.

<img src="pictures/carrier-07.webp" width="700" alt="Fit the diode DH1">

Place in the drawing: `DH1`.

**Way round:** The band points to 14/3.

> [!WARNING]
> - Turned round, the carrier gets no power.

- [ ] Take one diode 1N5819.
- [ ] Find its band.
- [ ] Put it into 10/3 and 14/3, band at 14/3.
- [ ] Solder both ends.
- [ ] Cut the ends.

How to do it: [Part with wires or pins through the board](techniques.md#through-hole), [film](films/through-hole.mp4).

**Look**

- [ ] The band is at 14/3, on the side of the regulator.

<a id="carrier-08"></a>

### 8. Fit the Zener diode DH2

**CARRIER** · `carrier-08` · about 5 min · soldering table

It is a backup if the regulator ever breaks.

<img src="pictures/carrier-08.webp" width="700" alt="Fit the Zener diode DH2">

Place in the drawing: `DH2`.

**Way round:** The band points to 21/5.

> [!WARNING]
> - Do not mix it up with the 1N5819. Read the print with the magnifier.
> - Turned round, it holds the 5 V near 1 V. The module does not start.

- [ ] Take the diode BZX85C5V6.
- [ ] Find its band.
- [ ] Put it into 17/5 and 21/5, band at 21/5.
- [ ] Solder both ends.
- [ ] Cut the ends.

How to do it: [Part with wires or pins through the board](techniques.md#through-hole), [film](films/through-hole.mp4).

**Look**

- [ ] The band is at 21/5.

<a id="carrier-09"></a>

### 9. Fit the capacitor CH2

**CARRIER** · `carrier-09` · about 5 min · soldering table

It keeps the 5 V of the module quiet.

<img src="pictures/carrier-09.webp" width="700" alt="Fit the capacitor CH2">

Place in the drawing: `CH2`.

> [!WARNING]
> - The module comes above it.

- [ ] Take one capacitor of 100 nF with wires.
- [ ] Leads wider apart than 2.54 mm: bend them inwards with the tweezers.
- [ ] Put it into 23/11 and 23/12.
- [ ] Push it down as far as it goes.
- [ ] Solder both leads.
- [ ] Measure its height above the board.
- [ ] Cut the ends.

How to do it: [Part with wires or pins through the board](techniques.md#through-hole), [film](films/through-hole.mp4).

**Look**

- [ ] It is at most 7 mm high.

<a id="carrier-10"></a>

### 10. Fit the capacitor CH3

**CARRIER** · `carrier-10` · about 5 min · soldering table

Part of the signal current of the ribbon returns through it.

<img src="pictures/carrier-10.webp" width="700" alt="Fit the capacitor CH3">

Place in the drawing: `CH3`.

> [!WARNING]
> - Do not leave it out. Everything would seem to work, but with more noise on the lines.

- [ ] Take the second capacitor of 100 nF.
- [ ] Leads wider apart than 2.54 mm: bend them inwards with the tweezers.
- [ ] Put it into 7/15 and 7/16.
- [ ] Solder both leads.
- [ ] Cut the ends.

How to do it: [Part with wires or pins through the board](techniques.md#through-hole), [film](films/through-hole.mp4).

**Look**

- [ ] It sits in column 7, rows 15 and 16.

<a id="carrier-11"></a>

### 11. Fit the fuse FH1

**CARRIER** · `carrier-11` · about 5 min · soldering table

It is a backup for a short on the carrier.

<img src="pictures/carrier-11.webp" width="700" alt="Fit the fuse FH1">

Place in the drawing: `FH1`.

> [!WARNING]
> - It is slow. It does not protect the module from a wrong voltage.

- [ ] Take the resettable fuse 0.5 A.
- [ ] Put it into 7/3 and 9/3.
- [ ] Solder both leads.
- [ ] Cut the ends.

How to do it: [Part with wires or pins through the board](techniques.md#through-hole), [film](films/through-hole.mp4).

**Look**

- [ ] It stands in row 3, between columns 7 and 9.

<a id="carrier-12"></a>

### 12. Fit the capacitor CH4

**CARRIER** · `carrier-12` · about 5 min · soldering table

It keeps the input of the regulator quiet.

<img src="pictures/carrier-12.webp" width="700" alt="Fit the capacitor CH4">

Place in the drawing: `CH4`.

**Way round:** Plus to 16/3.

> [!WARNING]
> - Turned round, it can burst. The stripe on the body is MINUS.

- [ ] Take the capacitor of 10 uF, 50 V.
- [ ] Find the long lead. It is plus.
- [ ] Put plus into 16/3.
- [ ] Put minus into 16/4.
- [ ] Solder both leads.
- [ ] Cut the ends.

How to do it: [Part with wires or pins through the board](techniques.md#through-hole), [film](films/through-hole.mp4).

**Look**

- [ ] The stripe on the body is on the side of row 4.

<a id="carrier-13"></a>

### 13. Fit the capacitor CH1

**CARRIER** · `carrier-13` · about 5 min · soldering table

It gives the module current when Wi-Fi sends.

<img src="pictures/carrier-13.webp" width="700" alt="Fit the capacitor CH1">

Place in the drawing: `CH1`.

**Way round:** Plus to 21/7.

> [!WARNING]
> - Turned round, it can burst. The stripe on the body is MINUS.

- [ ] Take one capacitor of 100 uF, 25 V.
- [ ] Find the long lead. It is plus.
- [ ] Put plus into 21/7.
- [ ] Put minus into 20/7.
- [ ] Solder both leads.
- [ ] Cut the ends.

How to do it: [Part with wires or pins through the board](techniques.md#through-hole), [film](films/through-hole.mp4).

**Look**

- [ ] The stripe is on the side of column 20.

<a id="carrier-14"></a>

### 14. Fit the regulator UH1

**CARRIER** · `carrier-14` · about 10 min · soldering table

It makes 5 V for the module from 8.5 V.

<img src="pictures/carrier-14.webp" width="700" alt="Fit the regulator UH1">

Place in the drawing: `UH1`.

**Way round:** IN 19/3, GND 20/3, OUT 21/3

> [!WARNING]
> - A wrong connection can destroy the module.
> - It can get hot. Keep wires away from its tab.

- [ ] Take the regulator 7805.
- [ ] Hold it upright, the metal tab to the board edge at row 1.
- [ ] Put its three legs into 19/3, 20/3 and 21/3.
- [ ] Leave about 3 mm of the legs above the board.
- [ ] Solder the three legs.
- [ ] Cut the ends.

How to do it: [Part with wires or pins through the board](techniques.md#through-hole), [film](films/through-hole.mp4).

**Look**

- [ ] The print faces `DH2`.
- [ ] From the print side the legs are: IN, GND, OUT.

<a id="carrier-15"></a>

### 15. Fit the box header JH1

**CARRIER** · `carrier-15` · about 15 min · soldering table

The ribbon to the EEG board goes in here.

<img src="pictures/carrier-15.webp" width="700" alt="Fit the box header JH1">

Place in the drawing: `JH1`.

**Way round:** The notch faces LEFT.

> [!WARNING]
> - Pin 2 stays in this one. It gets no wire.
> - Turned round, every signal goes to a wrong pin.
> - Leave the pins of `JH1` untrimmed: they are about 3 mm long, well shorter than the 10 mm feet.

- [ ] Take one box header.
- [ ] Leave the other one in its bag. It is for the base board.
- [ ] Push one plug of the ribbon into the loose header once to test the fit.
- [ ] Check that the bump fits the notch and the red stripe lands on pin 1.
- [ ] Pull the ribbon plug out again.
- [ ] Turn its notch to the left.
- [ ] Put it in: pin 1 at 10/11, pin 14 at 11/17.
- [ ] Solder pin 1 and pin 14.
- [ ] Press the plastic down while you melt one of these joints again.
- [ ] Solder the other pins.

How to do it: [Part with wires or pins through the board](techniques.md#through-hole), [film](films/through-hole.mp4).

**Look**

- [ ] The ribbon plug fitted the notch before soldering.
- [ ] The notch faces left, away from the resistors.
- [ ] It lies flat.

<a id="carrier-16"></a>

### 16. Fit the single pin JH2

**CARRIER** · `carrier-16` · about 5 min · soldering table

The single wire RUN_OK goes here.

<img src="pictures/carrier-16.webp" width="700" alt="Fit the single pin JH2">

Place in the drawing: `JH2`.

> [!WARNING]
> - It must stand upright.

- [ ] Break one pin off the 1x40 strip.
- [ ] Put the short end into 11/7.
- [ ] Solder it.
- [ ] Cut the end.

How to do it: [Part with wires or pins through the board](techniques.md#through-hole), [film](films/through-hole.mp4).

**Look**

- [ ] It stands alone in column 11, row 7.

<a id="carrier-17"></a>

### 17. Cut one pin of the MODULE

**MODULE** · `carrier-17` · about 10 min · soldering table

This pin becomes the key. It stops a module that is turned round.

These steps must be done and good: [Record invented data](03-prepare.md#module-07).

<img src="pictures/carrier-17.webp" width="700" alt="Cut one pin of the MODULE">

> [!WARNING]
> - Not of the carrier. Of the module.
> - It is GPIO3, the sixth pin. GPIO4 beside it is needed for the pulse source and for the clock.

- [ ] Put on the wrist strap.
- [ ] Take the module, USB port away from you.
- [ ] Find the row that starts with 5V.
- [ ] Count from the USB end: 5V, GND, 3V3, 1, 2, 3.
- [ ] Count again from the USB end, aloud.
- [ ] Mark the sixth pin with a pen.
- [ ] Cut this pin close to the plastic.
- [ ] Keep the piece.

**Look**

- [ ] Five pins are left on one side of the gap, three on the other side.
- [ ] The cut piece is about 6 mm or longer.

**If it is not right**

- Wrong pin cut: stop. The module needs a new pin there. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues) first.

<a id="carrier-18"></a>

### 18. Fit the two socket strips

**CARRIER** · `carrier-18` · about 20 min · soldering table

The module holds the strips at the right distance while you solder.

These steps must be done and good: [Cut one pin of the MODULE](#carrier-17).

<img src="pictures/carrier-18.webp" width="700" alt="Fit the two socket strips">

Places in the drawing: `XH-L`, `XH-R`.

> [!WARNING]
> - Solder only the four end pins while the module is in. The rest would heat it.
> - Do not get solder into a contact from below.

- [ ] Push both strips of 9 onto the pins of the module.
- [ ] Turn the USB port to row 1.
- [ ] Put module and strips into the carrier: the 5V row into column 21, the TX row into column 27.
- [ ] Solder the four end pins: 21/11, 21/19, 27/11 and 27/19.
- [ ] Pull the module straight up.
- [ ] Solder the other 14 pins.

How to do it: [Part with wires or pins through the board](techniques.md#through-hole), [film](films/through-hole.mp4).

**Look**

- [ ] Both strips lie flat.
- [ ] The module goes in and out without force.

**If it is not right**

- It jams: melt the end joints of one strip and let it settle.

<a id="carrier-19"></a>

### 19. Glue the key into socket L6

**CARRIER** · `carrier-19` · about 10 min · soldering table

A module that is turned round finds a closed hole and cannot go in.

<img src="pictures/carrier-19.webp" width="700" alt="Glue the key into socket L6">

> [!WARNING]
> - A small drop. Glue in L5 or L7 ends the socket.
> - L6 is in row 16 of the drawing.

- [ ] Count the left strip from row 11: L1, L2, L3, L4, L5, L6.
- [ ] Shorten the cut pin to about 6 mm.
- [ ] Push it into L6 without glue.
- [ ] Look: is it flush with the top of the socket?
- [ ] Pull it out again.
- [ ] Put a small drop of glue on it.
- [ ] Push it back into L6.
- [ ] Let it dry before you use the module.

**Look**

- [ ] The key does not stand out of the socket.
- [ ] The module still goes in the right way round, after the glue is dry.

## Solder the 38 wire links

<a id="carrier-20"></a>

### 20. Prepare the wires

**CARRIER** · `carrier-20` · about 20 min · soldering table

Each signal has its own colour. So you can follow it later.

<img src="pictures/carrier-20.webp" width="700" alt="Eight wires side by side with their colours and labels.">

> [!WARNING]
> - In some cables the stripe is thin. Mark the white wires before you cut them.

- [ ] Cut the jacket off 1 m of the network cable.
- [ ] Untwist the four pairs.
- [ ] Lay the four white wires side by side.
- [ ] Stick a label with its colour on each white wire.
- [ ] Cut 25 cm off the brown wire.
- [ ] Strip this piece completely. It is the bare wire.

**Look**

- [ ] You have one bare piece and eight coloured wires.

<a id="carrier-21"></a>

### 21. Solder links 1 to 6: the supply

**CARRIER** · `carrier-21` · about 23 min · soldering table

These carry 5 V and ground to the module.

<img src="pictures/carrier-21.webp" width="410" alt="Solder links 1 to 6: the supply, picture 1 of 6">
<img src="pictures/carrier-21-2.webp" width="410" alt="Solder links 1 to 6: the supply, picture 2 of 6">
<img src="pictures/carrier-21-3.webp" width="410" alt="Solder links 1 to 6: the supply, picture 3 of 6">
<img src="pictures/carrier-21-4.webp" width="410" alt="Solder links 1 to 6: the supply, picture 4 of 6">
<img src="pictures/carrier-21-5.webp" width="410" alt="Solder links 1 to 6: the supply, picture 5 of 6">
<img src="pictures/carrier-21-6.webp" width="410" alt="Solder links 1 to 6: the supply, picture 6 of 6">

> [!WARNING]
> - The pads of this board are not joined to each other. A bare wire that only lies over a joint has no contact. Solder it at every hole that the lines name.
> - A bare wire must not touch any other joint.
> - Keep the centre holes of 6/4 and 6/3 open for the host lead wires later: solder the bare wire to the ring edge of those pads.
> - The lengths are from hole to hole. Cut each wire 10 mm longer.

- [ ] Turn the solder side up.
- [ ] Link 1: bare, 21/3 to 21/11, 20 mm.
- [ ] Solder link 1 also on its way: at 21/5 and 21/7.
- [ ] Link 2: bare, 21/11 to 23/11, 5 mm.
- [ ] Link 3: bare, 20/12 to 6/4 by way of 20/4, 56 mm.
- [ ] Solder link 3 also on its way: at 20/11, 20/7, 20/4, 17/4 and 16/4.
- [ ] Link 4: bare, 20/12 to 23/12, 8 mm.
- [ ] Solder link 4 also on its way: at 21/12.
- [ ] Link 5: bare, 20/4 to 20/3, 3 mm.
- [ ] Link 6: bare, 17/4 to 17/5, 3 mm.
- [ ] Look along each wire with the magnifier.

How to do it: [Wires on the solder side of the carrier](techniques.md#carrier-links), [film](films/carrier-links.mp4).

**Look**

- [ ] Links 1 to 6 are done. Compare each one with the picture.
- [ ] Every blue circle of the pictures has solder on the wire and on the pad.
- [ ] No drop of solder joins two pads that are not linked.

**If it is not right**

- Two joints touch: take the solder off with braid.

<a id="carrier-22"></a>

### 22. Solder links 7 to 11: the input and CH3

**CARRIER** · `carrier-22` · about 20 min · soldering table

These bring the supply to the regulator and close the signal path at the header.

<img src="pictures/carrier-22.webp" width="410" alt="Solder links 7 to 11: the input and CH3, picture 1 of 5">
<img src="pictures/carrier-22-2.webp" width="410" alt="Solder links 7 to 11: the input and CH3, picture 2 of 5">
<img src="pictures/carrier-22-3.webp" width="410" alt="Solder links 7 to 11: the input and CH3, picture 3 of 5">
<img src="pictures/carrier-22-4.webp" width="410" alt="Solder links 7 to 11: the input and CH3, picture 4 of 5">
<img src="pictures/carrier-22-5.webp" width="410" alt="Solder links 7 to 11: the input and CH3, picture 5 of 5">

> [!WARNING]
> - The pads of this board are not joined to each other. A bare wire that only lies over a joint has no contact. Solder it at every hole that the lines name.
> - A bare wire must not touch any other joint.
> - Keep the centre holes of 6/4 and 6/3 open for the host lead wires later: solder the bare wire to the ring edge of those pads.
> - The lengths are from hole to hole. Cut each wire 10 mm longer.

- [ ] Turn the solder side up.
- [ ] Link 7: bare, 6/3 to 7/3, 3 mm.
- [ ] Link 8: bare, 9/3 to 10/3, 3 mm.
- [ ] Link 9: bare, 14/3 to 19/3, 13 mm.
- [ ] Solder link 9 also on its way: at 16/3.
- [ ] Link 10: bare, 10/16 to 7/16, 8 mm.
- [ ] Link 11: bare, 7/15 to 10/11 by way of 7/11, 18 mm.
- [ ] Solder link 11 also on its way: at 8/11.
- [ ] Look along each wire with the magnifier.

How to do it: [Wires on the solder side of the carrier](techniques.md#carrier-links), [film](films/carrier-links.mp4).

**Look**

- [ ] Links 7 to 11 are done. Compare each one with the picture.
- [ ] Every blue circle of the pictures has solder on the wire and on the pad.
- [ ] No drop of solder joins two pads that are not linked.

**If it is not right**

- Two joints touch: take the solder off with braid.

<a id="carrier-23"></a>

### 23. Solder links 12 to 13: the two ground wires

**CARRIER** · `carrier-23` · about 11 min · soldering table

The ribbon has only one ground wire. These two must be short and good.

<img src="pictures/carrier-23.webp" width="700" alt="Solder links 12 to 13: the two ground wires, picture 1 of 2">
<img src="pictures/carrier-23-2.webp" width="700" alt="Solder links 12 to 13: the two ground wires, picture 2 of 2">

> [!WARNING]
> - Run each wire between the pads, never over another joint.
> - Strip only 2 to 3 mm at each end.
> - The lengths are from hole to hole. Cut each wire 10 mm longer.
> - Link 13 starts beside L1, at 20/11. It must not touch L1 itself: L1 carries 5 V.

- [ ] Turn the solder side up.
- [ ] Link 12: brown, 20/12 to 10/11, 27 mm (link GND beside L2 to JH1.1).
- [ ] Link 13: brown, 20/11 to 8/11, 35 mm (link GND beside L1 (not L1) to link GND to CH3).
- [ ] Look along each wire with the magnifier.

How to do it: [Wires on the solder side of the carrier](techniques.md#carrier-links), [film](films/carrier-links.mp4).

**Look**

- [ ] Links 12 to 13 are done. Compare each one with the picture.
- [ ] No drop of solder joins two pads that are not linked.

**If it is not right**

- Two joints touch: take the solder off with braid.

<a id="carrier-24"></a>

### 24. Solder links 14 to 19: GPIO4, GPIO5 and GPIO6

**CARRIER** · `carrier-24` · about 23 min · soldering table

Each signal has two links: from the module to its resistor, and from the resistor to the header.

<img src="pictures/carrier-24.webp" width="410" alt="Solder links 14 to 19: GPIO4, GPIO5 and GPIO6, picture 1 of 6">
<img src="pictures/carrier-24-2.webp" width="410" alt="Solder links 14 to 19: GPIO4, GPIO5 and GPIO6, picture 2 of 6">
<img src="pictures/carrier-24-3.webp" width="410" alt="Solder links 14 to 19: GPIO4, GPIO5 and GPIO6, picture 3 of 6">
<img src="pictures/carrier-24-4.webp" width="410" alt="Solder links 14 to 19: GPIO4, GPIO5 and GPIO6, picture 4 of 6">
<img src="pictures/carrier-24-5.webp" width="410" alt="Solder links 14 to 19: GPIO4, GPIO5 and GPIO6, picture 5 of 6">
<img src="pictures/carrier-24-6.webp" width="410" alt="Solder links 14 to 19: GPIO4, GPIO5 and GPIO6, picture 6 of 6">

> [!WARNING]
> - Run each wire between the pads, never over another joint.
> - Strip only 2 to 3 mm at each end.
> - The lengths are from hole to hole. Cut each wire 10 mm longer.

- [ ] Turn the solder side up.
- [ ] Link 14: white with orange stripe, 21/17 to 18/9, 25 mm (L7 to RH2.2).
- [ ] Link 15: white with orange stripe, 14/9 to 10/12, 14 mm (RH2.1 to JH1.3).
- [ ] Link 16: blue, 21/18 to 18/10, 25 mm (L8 to RH3.2).
- [ ] Link 17: blue, 14/10 to 11/12, 10 mm (RH3.1 to JH1.4).
- [ ] Link 18: green, 21/19 to 18/11, 25 mm (L9 to RH4.2).
- [ ] Link 19: green, 14/11 to 10/13, 12 mm (RH4.1 to JH1.5).
- [ ] Look along each wire with the magnifier.

How to do it: [Wires on the solder side of the carrier](techniques.md#carrier-links), [film](films/carrier-links.mp4).

**Look**

- [ ] Links 14 to 19 are done. Compare each one with the picture.
- [ ] No drop of solder joins two pads that are not linked.

**If it is not right**

- Two joints touch: take the solder off with braid.

<a id="carrier-25"></a>

### 25. Solder links 20 to 25: GPIO7, GPIO8 and GPIO9

**CARRIER** · `carrier-25` · about 23 min · soldering table

Each signal has two links: from the module to its resistor, and from the resistor to the header.

<img src="pictures/carrier-25.webp" width="410" alt="Solder links 20 to 25: GPIO7, GPIO8 and GPIO9, picture 1 of 6">
<img src="pictures/carrier-25-2.webp" width="410" alt="Solder links 20 to 25: GPIO7, GPIO8 and GPIO9, picture 2 of 6">
<img src="pictures/carrier-25-3.webp" width="410" alt="Solder links 20 to 25: GPIO7, GPIO8 and GPIO9, picture 3 of 6">
<img src="pictures/carrier-25-4.webp" width="410" alt="Solder links 20 to 25: GPIO7, GPIO8 and GPIO9, picture 4 of 6">
<img src="pictures/carrier-25-5.webp" width="410" alt="Solder links 20 to 25: GPIO7, GPIO8 and GPIO9, picture 5 of 6">
<img src="pictures/carrier-25-6.webp" width="410" alt="Solder links 20 to 25: GPIO7, GPIO8 and GPIO9, picture 6 of 6">

> [!WARNING]
> - Run each wire between the pads, never over another joint.
> - Strip only 2 to 3 mm at each end.
> - The lengths are from hole to hole. Cut each wire 10 mm longer.

- [ ] Turn the solder side up.
- [ ] Link 20: white with blue stripe, 27/19 to 18/12, 40 mm (R9 to RH5.2).
- [ ] Link 21: white with blue stripe, 14/12 to 11/13, 8 mm (RH5.1 to JH1.6).
- [ ] Link 22: white with green stripe, 27/18 to 18/13, 35 mm (R8 to RH6.2).
- [ ] Link 23: white with green stripe, 14/13 to 10/14, 11 mm (RH6.1 to JH1.7).
- [ ] Link 24: white with brown stripe, 27/17 to 18/14, 30 mm (R7 to RH7.2).
- [ ] Link 25: white with brown stripe, 14/14 to 11/14, 8 mm (RH7.1 to JH1.8).
- [ ] Look along each wire with the magnifier.

How to do it: [Wires on the solder side of the carrier](techniques.md#carrier-links), [film](films/carrier-links.mp4).

**Look**

- [ ] Links 20 to 25 are done. Compare each one with the picture.
- [ ] No drop of solder joins two pads that are not linked.

**If it is not right**

- Two joints touch: take the solder off with braid.

<a id="carrier-26"></a>

### 26. Solder links 26 to 30: GPIO10, GPIO11 and 3V3

**CARRIER** · `carrier-26` · about 20 min · soldering table

Each signal has two links: from the module to its resistor, and from the resistor to the header.

<img src="pictures/carrier-26.webp" width="410" alt="Solder links 26 to 30: GPIO10, GPIO11 and 3V3, picture 1 of 5">
<img src="pictures/carrier-26-2.webp" width="410" alt="Solder links 26 to 30: GPIO10, GPIO11 and 3V3, picture 2 of 5">
<img src="pictures/carrier-26-3.webp" width="410" alt="Solder links 26 to 30: GPIO10, GPIO11 and 3V3, picture 3 of 5">
<img src="pictures/carrier-26-4.webp" width="410" alt="Solder links 26 to 30: GPIO10, GPIO11 and 3V3, picture 4 of 5">
<img src="pictures/carrier-26-5.webp" width="410" alt="Solder links 26 to 30: GPIO10, GPIO11 and 3V3, picture 5 of 5">

> [!WARNING]
> - Run each wire between the pads, never over another joint.
> - Strip only 2 to 3 mm at each end.
> - The lengths are from hole to hole. Cut each wire 10 mm longer.

- [ ] Turn the solder side up.
- [ ] Link 26: white with orange stripe, 27/16 to 18/15, 25 mm (R6 to RH8.2).
- [ ] Link 27: white with orange stripe, 14/15 to 10/15, 11 mm (RH8.1 to JH1.9).
- [ ] Link 28: blue, 27/15 to 18/16, 27 mm (R5 to RH9.2).
- [ ] Link 29: blue, 14/16 to 11/15, 8 mm (RH9.1 to JH1.10).
- [ ] Link 30: orange, 21/13 to 10/16, 33 mm (L3 to JH1.11).
- [ ] Look along each wire with the magnifier.

How to do it: [Wires on the solder side of the carrier](techniques.md#carrier-links), [film](films/carrier-links.mp4).

**Look**

- [ ] Links 26 to 30 are done. Compare each one with the picture.
- [ ] No drop of solder joins two pads that are not linked.

**If it is not right**

- Two joints touch: take the solder off with braid.

<a id="carrier-27"></a>

### 27. Solder links 31 to 34: GPIO12 and GPIO13

**CARRIER** · `carrier-27` · about 17 min · soldering table

Each signal has two links: from the module to its resistor, and from the resistor to the header.

<img src="pictures/carrier-27.webp" width="410" alt="Solder links 31 to 34: GPIO12 and GPIO13, picture 1 of 4">
<img src="pictures/carrier-27-2.webp" width="410" alt="Solder links 31 to 34: GPIO12 and GPIO13, picture 2 of 4">
<img src="pictures/carrier-27-3.webp" width="410" alt="Solder links 31 to 34: GPIO12 and GPIO13, picture 3 of 4">
<img src="pictures/carrier-27-4.webp" width="410" alt="Solder links 31 to 34: GPIO12 and GPIO13, picture 4 of 4">

> [!WARNING]
> - Run each wire between the pads, never over another joint.
> - Strip only 2 to 3 mm at each end.
> - The lengths are from hole to hole. Cut each wire 10 mm longer.

- [ ] Turn the solder side up.
- [ ] Link 31: green, 27/14 to 18/17, 32 mm (R4 to RH10.2).
- [ ] Link 32: green, 14/17 to 11/16, 8 mm (RH10.1 to JH1.12).
- [ ] Link 33: white with blue stripe, 27/13 to 18/18, 37 mm (R3 to RH11.2).
- [ ] Link 34: white with blue stripe, 14/18 to 10/17, 12 mm (RH11.1 to JH1.13).
- [ ] Look along each wire with the magnifier.

How to do it: [Wires on the solder side of the carrier](techniques.md#carrier-links), [film](films/carrier-links.mp4).

**Look**

- [ ] Links 31 to 34 are done. Compare each one with the picture.
- [ ] No drop of solder joins two pads that are not linked.

**If it is not right**

- Two joints touch: take the solder off with braid.

<a id="carrier-28"></a>

### 28. Solder links 35 to 38: GPIO2 and RUN_OK

**CARRIER** · `carrier-28` · about 17 min · soldering table

Each signal has two links: from the module to its resistor, and from the resistor to the header.

<img src="pictures/carrier-28.webp" width="410" alt="Solder links 35 to 38: GPIO2 and RUN_OK, picture 1 of 4">
<img src="pictures/carrier-28-2.webp" width="410" alt="Solder links 35 to 38: GPIO2 and RUN_OK, picture 2 of 4">
<img src="pictures/carrier-28-3.webp" width="410" alt="Solder links 35 to 38: GPIO2 and RUN_OK, picture 3 of 4">
<img src="pictures/carrier-28-4.webp" width="410" alt="Solder links 35 to 38: GPIO2 and RUN_OK, picture 4 of 4">

> [!WARNING]
> - Run each wire between the pads, never over another joint.
> - Strip only 2 to 3 mm at each end.
> - The lengths are from hole to hole. Cut each wire 10 mm longer.

- [ ] Turn the solder side up.
- [ ] Link 35: white with green stripe, 21/15 to 18/19, 15 mm (L5 to RH12.2).
- [ ] Link 36: white with green stripe, 14/19 to 11/17, 10 mm (RH12.1 to JH1.14).
- [ ] Link 37: white with blue stripe, 21/14 to 18/8, 20 mm (L4 to RH1.2).
- [ ] Link 38: white with blue stripe, 14/8 to 11/7, 8 mm (RH1.1 to JH2).
- [ ] Look along each wire with the magnifier.

How to do it: [Wires on the solder side of the carrier](techniques.md#carrier-links), [film](films/carrier-links.mp4).

**Look**

- [ ] Links 35 to 38 are done. Compare each one with the picture.
- [ ] No drop of solder joins two pads that are not linked.

**If it is not right**

- Two joints touch: take the solder off with braid.

## Host lead, feet and USB guard

<a id="carrier-29"></a>

### 29. Solder the host lead

**CARRIER** · `carrier-29` · about 20 min · soldering table

This lead brings 8.5 V from the second supply to the carrier.

<img src="pictures/carrier-29.webp" width="700" alt="Solder the host lead">

Places in the drawing: `LEAD+`, `LEAD-`.

> [!WARNING]
> - Red is plus, at 6/3. Exchanged, the carrier gets no power, but nothing breaks: `DH1` blocks.
> - 6/3 and 6/4 sit right next to each other before the fuse `FH1`. If a hole is filled by a link, flow the tinned wire flat onto its pad and check for loose strands.

- [ ] Cut 50 cm off the red and off the black flexible wire. The other halves are for the lead of the expansion.
- [ ] Push two pieces of red sleeve onto the red wire.
- [ ] Strip 3 mm off the board ends.
- [ ] Tin the bare ends tightly so no loose strand sticks out.
- [ ] Solder red into 6/3.
- [ ] Solder black into 6/4.
- [ ] Look between 6/3 and 6/4 with the magnifier.
- [ ] Slide one red sleeve down to the board.
- [ ] Put a cable tie through hole 4/3.
- [ ] Pull the tie tight around both wires.
- [ ] Leave the second red sleeve at the other end.
- [ ] Fit a red 4 mm plug to the red wire.
- [ ] Fit a black 4 mm plug to the black wire.
- [ ] Write `HOST 8.5 V` on a label at the plugs.

**Look**

- [ ] You can lift the carrier by the lead and the joints do not move.
- [ ] No stray copper strand bridges 6/3 and 6/4.

<a id="carrier-30"></a>

### 30. Fit feet and guard

**CARRIER** · `carrier-30` · about 25 min · soldering table

The guard is a shaft around the module. A module with a USB plug cannot reach the sockets.

These steps must be done and good: [Glue the key into socket L6](#carrier-19), [Get the USB guard printed](03-prepare.md#prep-05).

<img src="pictures/carrier-30.webp" width="700" alt="Fit feet and guard">

Place in the drawing: `GUARD`.

> [!WARNING]
> - Never use the carrier without the guard.
> - If the hole at 30/18 is a little off, file the hole. Do not bend the guard.

- [ ] Put the module into the sockets, without any cable.
- [ ] Put the guard over it from above. The closed front wall points to row 1.
- [ ] Take the module out again.
- [ ] Hold a 10 mm spacer below each of the four large holes.
- [ ] Screw three of them on from above with the 5 mm screws.
- [ ] Leave the hole at 30/18 free.
- [ ] Put a 10 mm screw through the guard at 24/7.
- [ ] Put a nut on it from below.
- [ ] Put the second 10 mm screw through the guard at 30/18 into the last spacer.

**Look**

- [ ] The guard lies flat on the board. No solder end or lead lies under its walls.
- [ ] The loose module drops in and out by its own weight, with about 0.6 mm of play on each side.

**If it is not right**

- The module sticks: file the inside of the guard.
- A lead is under a wall: cut it shorter.

<a id="carrier-31"></a>

### 31. Clean the carrier and look at it

**CARRIER** · `carrier-31` · about 15 min · soldering table

Ten minutes of looking save an hour of measuring.

<img src="pictures/carrier-28-4.webp" width="700" alt="Clean the carrier and look at it">

- [ ] Brush the solder side with alcohol.
- [ ] Let it dry.
- [ ] Compare it with the picture, row by row.
- [ ] Look between all neighbours with the magnifier.
- [ ] Bend no wire over a joint.

**Look**

- [ ] Every one of the 38 links is there.
- [ ] The bare links 1, 3, 4, 9 and 11 are soldered at every joint that their pictures show.
- [ ] No bare wire touches a neighbour.

## Cables

<a id="cable-01"></a>

### 32. Make the supply lead for the EEG board

`cable-01` · about 25 min · soldering table

This lead brings the power to `J12`. Both halves are black, so the red sleeve is the only sign of plus.

<img src="pictures/cable-01.webp" width="700" alt="XHP-2 plug from the front with cavity 1 and 2, the half with red sleeve in cavity 1.">

> [!WARNING]
> - One such wire gives both halves of the lead. Measure twice, cut once.
> - The contact fits only one way round into the cavity. Do not force it.
> - Plus and minus exchanged: `D10` blocks, and the board stays off.

- [ ] Take the ready-made wire ASXHSXH22K305. It has a contact at each end.
- [ ] Cut it exactly in the middle.
- [ ] Put red sleeve on one half, at both ends. This half is plus.
- [ ] Turn the plug XHP-2 so that you see the number 1.
- [ ] Push the contact of the plus half into cavity 1 until it clicks.
- [ ] Push the other contact into cavity 2 until it clicks.
- [ ] Pull at each wire gently.
- [ ] Fit a red 4 mm plug to the plus half.
- [ ] Fit a black 4 mm plug to the other half.
- [ ] Write `EEG 8.5 V` on two labels.
- [ ] Stick one label at each end.

How to do it: [EEG lead without a crimping tool](techniques.md#lead-plug), [film](films/lead-plug.mp4).

**Look**

- [ ] Both contacts stay in when you pull.

**Readings**

Meter: resistance, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `eeg-lead-plus` | red 4 mm plug | contact in cavity 1 of the XHP-2 plug | no lower limit | less than 1 ohm | |
| `eeg-lead-minus` | black 4 mm plug | contact in cavity 2 of the XHP-2 plug | no lower limit | less than 1 ohm | |

| Check | Do this | It must be so | Yes or no |
| --- | --- | --- | --- |
| `eeg-lead-open` | red 4 mm plug: black 4 mm plug | open: the meter shows no value | |

<details><summary>If a reading is not good, and what each one shows</summary>

- `eeg-lead-plus`: Plus goes to cavity 1.
  - **Too high:** The contact is not in, or the joint at the 4 mm plug is bad.
  - **Open:** The wire is in the wrong cavity, or it has no contact.
- `eeg-lead-minus`: Minus goes to cavity 2.
  - **Too high:** The contact is not in, or the joint at the 4 mm plug is bad.
  - **Open:** The wire is in the wrong cavity, or it has no contact.
- `eeg-lead-open`: Plus and minus do not touch.
  - **No:** Plus and minus touch. Cut the lead open and make it again.

</details>

**If it is not right**

- Red plug goes to cavity 2: lift the small tongue with a needle, pull both contacts out, exchange them.
- More than 1 ohm: the 4 mm plug holds badly. Fit it again.

<a id="cable-02"></a>

### 33. Check the ribbon: every wire

**CARRIER** · `cable-02` · about 20 min · soldering table

One broken wire would look like a broken chip later.

<img src="pictures/cable-02.webp" width="700" alt="Both plugs of the ribbon from the front, with positions 1 to 14 and the stripe at 1.">

> [!WARNING]
> - Never use a longer ribbon: 17.5 cm is the limit.
> - Look at the red stripe or the triangle on both plugs. The numbers go in two rows: 1 and 2 are neighbours across.

- [ ] Take the ribbon of 15 cm.
- [ ] Find the coloured stripe. Its side is position 1.
- [ ] Write `1` on both plugs at that side.
- [ ] Push a thin wire into position 1 of each plug.
- [ ] Take the first reading.
- [ ] Go on with position 2 to 14.

How to do it: [Measuring without power](techniques.md#measure), [film](films/measure.mp4).

**Readings**

Meter: resistance, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `cont-001` | ribbon socket 1 position 1 | ribbon socket 2 position 1 | no lower limit | less than 1 ohm | |
| `cont-002` | ribbon socket 1 position 2 | ribbon socket 2 position 2 | no lower limit | less than 1 ohm | |
| `cont-003` | ribbon socket 1 position 3 | ribbon socket 2 position 3 | no lower limit | less than 1 ohm | |
| `cont-004` | ribbon socket 1 position 4 | ribbon socket 2 position 4 | no lower limit | less than 1 ohm | |
| `cont-005` | ribbon socket 1 position 5 | ribbon socket 2 position 5 | no lower limit | less than 1 ohm | |
| `cont-006` | ribbon socket 1 position 6 | ribbon socket 2 position 6 | no lower limit | less than 1 ohm | |
| `cont-007` | ribbon socket 1 position 7 | ribbon socket 2 position 7 | no lower limit | less than 1 ohm | |
| `cont-008` | ribbon socket 1 position 8 | ribbon socket 2 position 8 | no lower limit | less than 1 ohm | |
| `cont-009` | ribbon socket 1 position 9 | ribbon socket 2 position 9 | no lower limit | less than 1 ohm | |
| `cont-010` | ribbon socket 1 position 10 | ribbon socket 2 position 10 | no lower limit | less than 1 ohm | |
| `cont-011` | ribbon socket 1 position 11 | ribbon socket 2 position 11 | no lower limit | less than 1 ohm | |
| `cont-012` | ribbon socket 1 position 12 | ribbon socket 2 position 12 | no lower limit | less than 1 ohm | |
| `cont-013` | ribbon socket 1 position 13 | ribbon socket 2 position 13 | no lower limit | less than 1 ohm | |
| `cont-014` | ribbon socket 1 position 14 | ribbon socket 2 position 14 | no lower limit | less than 1 ohm | |

<details><summary>Where to hold the probes: 14 pictures</summary>

`cont-001`<br><img src="pictures/reading-cont-001.webp" width="460" alt="cont-001: red on ribbon socket 1 position 1, black on ribbon socket 2 position 1">

`cont-002`<br><img src="pictures/reading-cont-002.webp" width="460" alt="cont-002: red on ribbon socket 1 position 2, black on ribbon socket 2 position 2">

`cont-003`<br><img src="pictures/reading-cont-003.webp" width="460" alt="cont-003: red on ribbon socket 1 position 3, black on ribbon socket 2 position 3">

`cont-004`<br><img src="pictures/reading-cont-004.webp" width="460" alt="cont-004: red on ribbon socket 1 position 4, black on ribbon socket 2 position 4">

`cont-005`<br><img src="pictures/reading-cont-005.webp" width="460" alt="cont-005: red on ribbon socket 1 position 5, black on ribbon socket 2 position 5">

`cont-006`<br><img src="pictures/reading-cont-006.webp" width="460" alt="cont-006: red on ribbon socket 1 position 6, black on ribbon socket 2 position 6">

`cont-007`<br><img src="pictures/reading-cont-007.webp" width="460" alt="cont-007: red on ribbon socket 1 position 7, black on ribbon socket 2 position 7">

`cont-008`<br><img src="pictures/reading-cont-008.webp" width="460" alt="cont-008: red on ribbon socket 1 position 8, black on ribbon socket 2 position 8">

`cont-009`<br><img src="pictures/reading-cont-009.webp" width="460" alt="cont-009: red on ribbon socket 1 position 9, black on ribbon socket 2 position 9">

`cont-010`<br><img src="pictures/reading-cont-010.webp" width="460" alt="cont-010: red on ribbon socket 1 position 10, black on ribbon socket 2 position 10">

`cont-011`<br><img src="pictures/reading-cont-011.webp" width="460" alt="cont-011: red on ribbon socket 1 position 11, black on ribbon socket 2 position 11">

`cont-012`<br><img src="pictures/reading-cont-012.webp" width="460" alt="cont-012: red on ribbon socket 1 position 12, black on ribbon socket 2 position 12">

`cont-013`<br><img src="pictures/reading-cont-013.webp" width="460" alt="cont-013: red on ribbon socket 1 position 13, black on ribbon socket 2 position 13">

`cont-014`<br><img src="pictures/reading-cont-014.webp" width="460" alt="cont-014: red on ribbon socket 1 position 14, black on ribbon socket 2 position 14">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `cont-001`, `cont-002`, `cont-003`, `cont-004`, `cont-005`, `cont-006`, `cont-007`, `cont-008`, `cont-009`, `cont-010`, `cont-011`, `cont-012`, `cont-013`, `cont-014`: The cables are right.
  - **Too high:** This wire has a break, or you count the holes wrong. Count again. Then take another wire or ribbon.
  - **Open:** This wire has a break, or you count the holes wrong. Count again. Then take another wire or ribbon.

</details>

**If it is not right**

- One wire open: replace the ribbon before going on.

<a id="cable-03"></a>

### 34. Check the ribbon: no neighbours touch

**CARRIER** · `cable-03` · about 15 min · soldering table

Two wires that touch can join the 3.3 V to a signal.

<img src="pictures/cable-03.webp" width="700" alt="One plug of the ribbon with two probes at positions 1 and 2.">

> [!WARNING]
> - The RUN_OK wire is 200 mm long.

- [ ] Take one plug of the ribbon.
- [ ] Measure position 1 against position 2.
- [ ] Go on to 13 against 14.
- [ ] Take the RUN_OK wire with a socket on both ends.
- [ ] Measure it from end to end.
- [ ] Write `RUN_OK` on both its ends.

How to do it: [Measuring without power](techniques.md#measure), [film](films/measure.mp4).

**Readings**

Meter: resistance, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `cont-015` | ribbon socket 1 position 1 | ribbon socket 1 position 2 | more than 1 Mohm | open (OL) | |
| `cont-016` | ribbon socket 1 position 2 | ribbon socket 1 position 3 | more than 1 Mohm | open (OL) | |
| `cont-017` | ribbon socket 1 position 3 | ribbon socket 1 position 4 | more than 1 Mohm | open (OL) | |
| `cont-018` | ribbon socket 1 position 4 | ribbon socket 1 position 5 | more than 1 Mohm | open (OL) | |
| `cont-019` | ribbon socket 1 position 5 | ribbon socket 1 position 6 | more than 1 Mohm | open (OL) | |
| `cont-020` | ribbon socket 1 position 6 | ribbon socket 1 position 7 | more than 1 Mohm | open (OL) | |
| `cont-021` | ribbon socket 1 position 7 | ribbon socket 1 position 8 | more than 1 Mohm | open (OL) | |
| `cont-022` | ribbon socket 1 position 8 | ribbon socket 1 position 9 | more than 1 Mohm | open (OL) | |
| `cont-023` | ribbon socket 1 position 9 | ribbon socket 1 position 10 | more than 1 Mohm | open (OL) | |
| `cont-024` | ribbon socket 1 position 10 | ribbon socket 1 position 11 | more than 1 Mohm | open (OL) | |
| `cont-025` | ribbon socket 1 position 11 | ribbon socket 1 position 12 | more than 1 Mohm | open (OL) | |
| `cont-026` | ribbon socket 1 position 12 | ribbon socket 1 position 13 | more than 1 Mohm | open (OL) | |
| `cont-027` | ribbon socket 1 position 13 | ribbon socket 1 position 14 | more than 1 Mohm | open (OL) | |
| `cont-028` | RUN_OK wire, one end | RUN_OK wire, other end | no lower limit | less than 1 ohm | |

<details><summary>Where to hold the probes: 13 pictures</summary>

`cont-015`<br><img src="pictures/reading-cont-015.webp" width="460" alt="cont-015: red on ribbon socket 1 position 1, black on ribbon socket 1 position 2">

`cont-016`<br><img src="pictures/reading-cont-016.webp" width="460" alt="cont-016: red on ribbon socket 1 position 2, black on ribbon socket 1 position 3">

`cont-017`<br><img src="pictures/reading-cont-017.webp" width="460" alt="cont-017: red on ribbon socket 1 position 3, black on ribbon socket 1 position 4">

`cont-018`<br><img src="pictures/reading-cont-018.webp" width="460" alt="cont-018: red on ribbon socket 1 position 4, black on ribbon socket 1 position 5">

`cont-019`<br><img src="pictures/reading-cont-019.webp" width="460" alt="cont-019: red on ribbon socket 1 position 5, black on ribbon socket 1 position 6">

`cont-020`<br><img src="pictures/reading-cont-020.webp" width="460" alt="cont-020: red on ribbon socket 1 position 6, black on ribbon socket 1 position 7">

`cont-021`<br><img src="pictures/reading-cont-021.webp" width="460" alt="cont-021: red on ribbon socket 1 position 7, black on ribbon socket 1 position 8">

`cont-022`<br><img src="pictures/reading-cont-022.webp" width="460" alt="cont-022: red on ribbon socket 1 position 8, black on ribbon socket 1 position 9">

`cont-023`<br><img src="pictures/reading-cont-023.webp" width="460" alt="cont-023: red on ribbon socket 1 position 9, black on ribbon socket 1 position 10">

`cont-024`<br><img src="pictures/reading-cont-024.webp" width="460" alt="cont-024: red on ribbon socket 1 position 10, black on ribbon socket 1 position 11">

`cont-025`<br><img src="pictures/reading-cont-025.webp" width="460" alt="cont-025: red on ribbon socket 1 position 11, black on ribbon socket 1 position 12">

`cont-026`<br><img src="pictures/reading-cont-026.webp" width="460" alt="cont-026: red on ribbon socket 1 position 12, black on ribbon socket 1 position 13">

`cont-027`<br><img src="pictures/reading-cont-027.webp" width="460" alt="cont-027: red on ribbon socket 1 position 13, black on ribbon socket 1 position 14">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `cont-015`, `cont-016`, `cont-017`, `cont-018`, `cont-019`, `cont-020`, `cont-021`, `cont-022`, `cont-023`, `cont-024`, `cont-025`, `cont-026`, `cont-027`: The cables are right.
  - **Too low:** Two wires of the ribbon touch. Take another ribbon.
- `cont-028`: The cables are right.
  - **Too high:** This wire has a break, or you count the holes wrong. Count again. Then take another wire or ribbon.
  - **Open:** This wire has a break, or you count the holes wrong. Count again. Then take another wire or ribbon.

</details>

**If it is not right**

- Two neighbours are not open: replace the ribbon before going on.

<a id="cable-04"></a>

### 35. Close hole 2 of one plug

**CARRIER** · `cable-04` · about 10 min · soldering table

`J11` on the base has no pin 2. So this plug fits only there, and only the right way round.

These steps must be done and good: [Check the ribbon: every wire](#cable-02), [Check the ribbon: no neighbours touch](#cable-03).

<img src="pictures/cable-04.webp" width="700" alt="Plug from the front, hole 2 closed with wood, label EEG.">

> [!WARNING]
> - Only after all readings of the ribbon are GOOD. The closed hole cannot be measured any more.
> - Hole 2 is across from hole 1, not beside it in the same row.

- [ ] Choose one plug of the ribbon.
- [ ] Push a wooden toothpick into its hole 2.
- [ ] Cut it flush.
- [ ] Write `EEG` on this plug.
- [ ] Write `HOST` on the other plug.

**Look**

- [ ] The wood does not stand out.
- [ ] The other plug still has 14 open holes.

**If it is not right**

- Wrong hole: pull the wood out with a needle. If it breaks, replace the ribbon before going on.

## Continuity, guard and 5 V checks

<a id="carrier-32"></a>

### 36. Measure the carrier: signals

**CARRIER** · `carrier-32` · about 20 min · soldering table

Each signal must go through its own resistor to its own pin.

<img src="pictures/carrier-32.webp" width="700" alt="Carrier from above: JH1 with pin numbers, socket strips with L1 to L9 and R1 to R9.">

> [!WARNING]
> - Put a thin wire into a socket hole and hold the probe on the wire. Do not push a probe tip into the socket.
> - L is the strip in column 21, R the strip in column 27. Both count from row 11.

- [ ] Take out the module.
- [ ] Unplug every cable.
- [ ] Hold the red probe on the pin of `JH1` that the reading names.
- [ ] Hold the black probe on the wire in the socket.
- [ ] Take the 14 readings.

How to do it: [Measuring without power](techniques.md#measure), [film](films/measure.mp4).

**Readings**

Meter: resistance, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `cont-029` | JH1 pin 1 | module socket L2 (GND) | no lower limit | less than 1 ohm | |
| `cont-030` | JH1 pin 3 | module socket L7 (GPIO4) | 460 ohm | 480 ohm | |
| `cont-031` | JH1 pin 4 | module socket L8 (GPIO5) | 460 ohm | 480 ohm | |
| `cont-032` | JH1 pin 5 | module socket L9 (GPIO6) | 460 ohm | 480 ohm | |
| `cont-033` | JH1 pin 6 | module socket R9 (GPIO7) | 460 ohm | 480 ohm | |
| `cont-034` | JH1 pin 7 | module socket R8 (GPIO8) | 460 ohm | 480 ohm | |
| `cont-035` | JH1 pin 8 | module socket R7 (GPIO9) | 460 ohm | 480 ohm | |
| `cont-036` | JH1 pin 9 | module socket R6 (GPIO10) | 460 ohm | 480 ohm | |
| `cont-037` | JH1 pin 10 | module socket R5 (GPIO11) | 460 ohm | 480 ohm | |
| `cont-038` | JH1 pin 11 | module socket L3 (3V3) | no lower limit | less than 1 ohm | |
| `cont-039` | JH1 pin 12 | module socket R4 (GPIO12) | 460 ohm | 480 ohm | |
| `cont-040` | JH1 pin 13 | module socket R3 (GPIO13) | 460 ohm | 480 ohm | |
| `cont-041` | JH1 pin 14 | module socket L5 (GPIO2) | 460 ohm | 480 ohm | |
| `cont-042` | JH2 | module socket L4 (GPIO1) | 460 ohm | 480 ohm | |

<details><summary>Where to hold the probes: 14 pictures</summary>

`cont-029`<br><img src="pictures/reading-cont-029.webp" width="460" alt="cont-029: red on JH1 pin 1, black on module socket L2 (GND)">

`cont-030`<br><img src="pictures/reading-cont-030.webp" width="460" alt="cont-030: red on JH1 pin 3, black on module socket L7 (GPIO4)">

`cont-031`<br><img src="pictures/reading-cont-031.webp" width="460" alt="cont-031: red on JH1 pin 4, black on module socket L8 (GPIO5)">

`cont-032`<br><img src="pictures/reading-cont-032.webp" width="460" alt="cont-032: red on JH1 pin 5, black on module socket L9 (GPIO6)">

`cont-033`<br><img src="pictures/reading-cont-033.webp" width="460" alt="cont-033: red on JH1 pin 6, black on module socket R9 (GPIO7)">

`cont-034`<br><img src="pictures/reading-cont-034.webp" width="460" alt="cont-034: red on JH1 pin 7, black on module socket R8 (GPIO8)">

`cont-035`<br><img src="pictures/reading-cont-035.webp" width="460" alt="cont-035: red on JH1 pin 8, black on module socket R7 (GPIO9)">

`cont-036`<br><img src="pictures/reading-cont-036.webp" width="460" alt="cont-036: red on JH1 pin 9, black on module socket R6 (GPIO10)">

`cont-037`<br><img src="pictures/reading-cont-037.webp" width="460" alt="cont-037: red on JH1 pin 10, black on module socket R5 (GPIO11)">

`cont-038`<br><img src="pictures/reading-cont-038.webp" width="460" alt="cont-038: red on JH1 pin 11, black on module socket L3 (3V3)">

`cont-039`<br><img src="pictures/reading-cont-039.webp" width="460" alt="cont-039: red on JH1 pin 12, black on module socket R4 (GPIO12)">

`cont-040`<br><img src="pictures/reading-cont-040.webp" width="460" alt="cont-040: red on JH1 pin 13, black on module socket R3 (GPIO13)">

`cont-041`<br><img src="pictures/reading-cont-041.webp" width="460" alt="cont-041: red on JH1 pin 14, black on module socket L5 (GPIO2)">

`cont-042`<br><img src="pictures/reading-cont-042.webp" width="460" alt="cont-042: red on JH2, black on module socket L4 (GPIO1)">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `cont-029`: The carrier is wired right.
  - **Too high:** A link is missing or has a cold joint. Follow the wire from the socket L2 and solder it again.
  - **Open:** A link is missing or has a cold joint. Follow the wire from the socket L2 and solder it again.
- `cont-030`: The carrier is wired right.
  - **Too low:** The 470 ohm resistor is bridged by solder or by a wire. Look at both of its ends.
  - **Too high:** A cold joint, or the wrong resistor. Look at the line of the socket L7.
  - **Open:** A break on the way from the socket L7: a link is missing, a joint is cold, or a plug is not in.
- `cont-031`: The carrier is wired right.
  - **Too low:** The 470 ohm resistor is bridged by solder or by a wire. Look at both of its ends.
  - **Too high:** A cold joint, or the wrong resistor. Look at the line of the socket L8.
  - **Open:** A break on the way from the socket L8: a link is missing, a joint is cold, or a plug is not in.
- `cont-032`: The carrier is wired right.
  - **Too low:** The 470 ohm resistor is bridged by solder or by a wire. Look at both of its ends.
  - **Too high:** A cold joint, or the wrong resistor. Look at the line of the socket L9.
  - **Open:** A break on the way from the socket L9: a link is missing, a joint is cold, or a plug is not in.
- `cont-033`: The carrier is wired right.
  - **Too low:** The 470 ohm resistor is bridged by solder or by a wire. Look at both of its ends.
  - **Too high:** A cold joint, or the wrong resistor. Look at the line of the socket R9.
  - **Open:** A break on the way from the socket R9: a link is missing, a joint is cold, or a plug is not in.
- `cont-034`: The carrier is wired right.
  - **Too low:** The 470 ohm resistor is bridged by solder or by a wire. Look at both of its ends.
  - **Too high:** A cold joint, or the wrong resistor. Look at the line of the socket R8.
  - **Open:** A break on the way from the socket R8: a link is missing, a joint is cold, or a plug is not in.
- `cont-035`: The carrier is wired right.
  - **Too low:** The 470 ohm resistor is bridged by solder or by a wire. Look at both of its ends.
  - **Too high:** A cold joint, or the wrong resistor. Look at the line of the socket R7.
  - **Open:** A break on the way from the socket R7: a link is missing, a joint is cold, or a plug is not in.
- `cont-036`: The carrier is wired right.
  - **Too low:** The 470 ohm resistor is bridged by solder or by a wire. Look at both of its ends.
  - **Too high:** A cold joint, or the wrong resistor. Look at the line of the socket R6.
  - **Open:** A break on the way from the socket R6: a link is missing, a joint is cold, or a plug is not in.
- `cont-037`: The carrier is wired right.
  - **Too low:** The 470 ohm resistor is bridged by solder or by a wire. Look at both of its ends.
  - **Too high:** A cold joint, or the wrong resistor. Look at the line of the socket R5.
  - **Open:** A break on the way from the socket R5: a link is missing, a joint is cold, or a plug is not in.
- `cont-038`: The carrier is wired right.
  - **Too high:** A link is missing or has a cold joint. Follow the wire from the socket L3 and solder it again.
  - **Open:** A link is missing or has a cold joint. Follow the wire from the socket L3 and solder it again.
- `cont-039`: The carrier is wired right.
  - **Too low:** The 470 ohm resistor is bridged by solder or by a wire. Look at both of its ends.
  - **Too high:** A cold joint, or the wrong resistor. Look at the line of the socket R4.
  - **Open:** A break on the way from the socket R4: a link is missing, a joint is cold, or a plug is not in.
- `cont-040`: The carrier is wired right.
  - **Too low:** The 470 ohm resistor is bridged by solder or by a wire. Look at both of its ends.
  - **Too high:** A cold joint, or the wrong resistor. Look at the line of the socket R3.
  - **Open:** A break on the way from the socket R3: a link is missing, a joint is cold, or a plug is not in.
- `cont-041`: The carrier is wired right.
  - **Too low:** The 470 ohm resistor is bridged by solder or by a wire. Look at both of its ends.
  - **Too high:** A cold joint, or the wrong resistor. Look at the line of the socket L5.
  - **Open:** A break on the way from the socket L5: a link is missing, a joint is cold, or a plug is not in.
- `cont-042`: The carrier is wired right.
  - **Too low:** The 470 ohm resistor is bridged by solder or by a wire. Look at both of its ends.
  - **Too high:** A cold joint, or the wrong resistor. Look at the line of the socket L4.
  - **Open:** A break on the way from the socket L4: a link is missing, a joint is cold, or a plug is not in.

</details>

**If it is not right**

- About 0 ohm instead of 470: a bridge over the resistor.
- Open: a link is missing. Compare with the picture of its links.
- Repair it, then repeat all readings of the four steps "Measure the carrier".

<a id="carrier-33"></a>

### 37. Measure the carrier: neighbours at JH1

**CARRIER** · `carrier-33` · about 20 min · soldering table

A thin drop of solder between two pins is hard to see and easy to measure.

<img src="pictures/carrier-33.webp" width="700" alt="JH1 from above with the numbers 1 to 14.">

- [ ] Hold both probes on the pins of `JH1` that the reading names.
- [ ] Take the 20 readings.

How to do it: [Measuring without power](techniques.md#measure), [film](films/measure.mp4).

**Readings**

Meter: resistance, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `cont-043` | JH1 pin 1 | JH1 pin 2 | more than 1 Mohm | open (OL) | |
| `cont-044` | JH1 pin 1 | JH1 pin 3 | more than 1 Mohm | open (OL) | |
| `cont-045` | JH1 pin 2 | JH1 pin 4 | more than 1 Mohm | open (OL) | |
| `cont-046` | JH1 pin 3 | JH1 pin 4 | more than 1 Mohm | open (OL) | |
| `cont-047` | JH1 pin 3 | JH1 pin 5 | more than 1 Mohm | open (OL) | |
| `cont-048` | JH1 pin 4 | JH1 pin 6 | more than 1 Mohm | open (OL) | |
| `cont-049` | JH1 pin 5 | JH1 pin 6 | more than 1 Mohm | open (OL) | |
| `cont-050` | JH1 pin 5 | JH1 pin 7 | more than 1 Mohm | open (OL) | |
| `cont-051` | JH1 pin 6 | JH1 pin 8 | more than 1 Mohm | open (OL) | |
| `cont-052` | JH1 pin 7 | JH1 pin 8 | more than 1 Mohm | open (OL) | |
| `cont-053` | JH1 pin 7 | JH1 pin 9 | more than 1 Mohm | open (OL) | |
| `cont-054` | JH1 pin 8 | JH1 pin 10 | more than 1 Mohm | open (OL) | |
| `cont-055` | JH1 pin 9 | JH1 pin 10 | more than 1 Mohm | open (OL) | |
| `cont-056` | JH1 pin 9 | JH1 pin 11 | more than 1 Mohm | open (OL) | |
| `cont-057` | JH1 pin 10 | JH1 pin 12 | more than 1 Mohm | open (OL) | |
| `cont-058` | JH1 pin 11 | JH1 pin 12 | more than 1 Mohm | open (OL) | |
| `cont-059` | JH1 pin 11 | JH1 pin 13 | more than 1 Mohm | open (OL) | |
| `cont-060` | JH1 pin 12 | JH1 pin 14 | more than 1 Mohm | open (OL) | |
| `cont-061` | JH1 pin 13 | JH1 pin 14 | more than 1 Mohm | open (OL) | |
| `cont-062` | JH2 | JH1 pin 1 (GND) | more than 1 Mohm | open (OL) | |

<details><summary>Where to hold the probes: 20 pictures</summary>

`cont-043`<br><img src="pictures/reading-cont-043.webp" width="460" alt="cont-043: red on JH1 pin 1, black on JH1 pin 2">

`cont-044`<br><img src="pictures/reading-cont-044.webp" width="460" alt="cont-044: red on JH1 pin 1, black on JH1 pin 3">

`cont-045`<br><img src="pictures/reading-cont-045.webp" width="460" alt="cont-045: red on JH1 pin 2, black on JH1 pin 4">

`cont-046`<br><img src="pictures/reading-cont-046.webp" width="460" alt="cont-046: red on JH1 pin 3, black on JH1 pin 4">

`cont-047`<br><img src="pictures/reading-cont-047.webp" width="460" alt="cont-047: red on JH1 pin 3, black on JH1 pin 5">

`cont-048`<br><img src="pictures/reading-cont-048.webp" width="460" alt="cont-048: red on JH1 pin 4, black on JH1 pin 6">

`cont-049`<br><img src="pictures/reading-cont-049.webp" width="460" alt="cont-049: red on JH1 pin 5, black on JH1 pin 6">

`cont-050`<br><img src="pictures/reading-cont-050.webp" width="460" alt="cont-050: red on JH1 pin 5, black on JH1 pin 7">

`cont-051`<br><img src="pictures/reading-cont-051.webp" width="460" alt="cont-051: red on JH1 pin 6, black on JH1 pin 8">

`cont-052`<br><img src="pictures/reading-cont-052.webp" width="460" alt="cont-052: red on JH1 pin 7, black on JH1 pin 8">

`cont-053`<br><img src="pictures/reading-cont-053.webp" width="460" alt="cont-053: red on JH1 pin 7, black on JH1 pin 9">

`cont-054`<br><img src="pictures/reading-cont-054.webp" width="460" alt="cont-054: red on JH1 pin 8, black on JH1 pin 10">

`cont-055`<br><img src="pictures/reading-cont-055.webp" width="460" alt="cont-055: red on JH1 pin 9, black on JH1 pin 10">

`cont-056`<br><img src="pictures/reading-cont-056.webp" width="460" alt="cont-056: red on JH1 pin 9, black on JH1 pin 11">

`cont-057`<br><img src="pictures/reading-cont-057.webp" width="460" alt="cont-057: red on JH1 pin 10, black on JH1 pin 12">

`cont-058`<br><img src="pictures/reading-cont-058.webp" width="460" alt="cont-058: red on JH1 pin 11, black on JH1 pin 12">

`cont-059`<br><img src="pictures/reading-cont-059.webp" width="460" alt="cont-059: red on JH1 pin 11, black on JH1 pin 13">

`cont-060`<br><img src="pictures/reading-cont-060.webp" width="460" alt="cont-060: red on JH1 pin 12, black on JH1 pin 14">

`cont-061`<br><img src="pictures/reading-cont-061.webp" width="460" alt="cont-061: red on JH1 pin 13, black on JH1 pin 14">

`cont-062`<br><img src="pictures/reading-cont-062.webp" width="460" alt="cont-062: red on JH2, black on JH1 pin 1 (GND)">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `cont-043`, `cont-044`, `cont-045`, `cont-046`, `cont-047`, `cont-048`, `cont-049`, `cont-050`, `cont-051`, `cont-052`, `cont-053`, `cont-054`, `cont-055`, `cont-056`, `cont-057`, `cont-058`, `cont-059`, `cont-060`, `cont-061`, `cont-062`: The carrier is wired right.
  - **Too low:** Two lines touch. Look for a solder bridge or a bare wire that touches another joint.

</details>

**If it is not right**

- Not open: look between these two pins on the solder side.
- Repair it, then repeat all readings of the four steps "Measure the carrier".

<a id="carrier-34"></a>

### 38. Measure the carrier: neighbours at the sockets

**CARRIER** · `carrier-34` · about 20 min · soldering table

In the sockets the 5 V, ground and 3.3 V are neighbours.

<img src="pictures/carrier-34.webp" width="700" alt="The two socket strips with L1 to L9 and R1 to R9.">

> [!WARNING]
> - The two wires must not touch each other.
> - One reading is a capacitance: `CH3` between pin 11 and pin 1 of `JH1`.
> - L6 holds the key. Touch the metal of the key, or its solder pad 21/16 on the underside if glue covers the top.

- [ ] Put a thin wire into each of the two holes that the reading names.
- [ ] Hold one probe on each wire.
- [ ] Take the 16 readings.

How to do it: [Measuring without power](techniques.md#measure), [film](films/measure.mp4).

**Readings**

Meter: resistance, power off. Meter: capacitance, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `cont-063` | module socket L2 | module socket L3 | more than 1 Mohm | open (OL) | |
| `cont-064` | JH1 pin 11 | JH1 pin 1 (GND) | 80 nF | 120 nF | |
| `cont-065` | module socket L3 | module socket L4 | more than 1 Mohm | open (OL) | |
| `cont-066` | module socket L4 | module socket L5 | more than 1 Mohm | open (OL) | |
| `cont-067` | module socket L5 | module socket L6 | more than 1 Mohm | open (OL) | |
| `cont-068` | module socket L6 | module socket L7 | more than 1 Mohm | open (OL) | |
| `cont-069` | module socket L7 | module socket L8 | more than 1 Mohm | open (OL) | |
| `cont-070` | module socket L8 | module socket L9 | more than 1 Mohm | open (OL) | |
| `cont-071` | module socket R1 | module socket R2 | more than 1 Mohm | open (OL) | |
| `cont-072` | module socket R2 | module socket R3 | more than 1 Mohm | open (OL) | |
| `cont-073` | module socket R3 | module socket R4 | more than 1 Mohm | open (OL) | |
| `cont-074` | module socket R4 | module socket R5 | more than 1 Mohm | open (OL) | |
| `cont-075` | module socket R5 | module socket R6 | more than 1 Mohm | open (OL) | |
| `cont-076` | module socket R6 | module socket R7 | more than 1 Mohm | open (OL) | |
| `cont-077` | module socket R7 | module socket R8 | more than 1 Mohm | open (OL) | |
| `cont-078` | module socket R8 | module socket R9 | more than 1 Mohm | open (OL) | |

<details><summary>Where to hold the probes: 16 pictures</summary>

`cont-063`<br><img src="pictures/reading-cont-063.webp" width="460" alt="cont-063: red on module socket L2, black on module socket L3">

`cont-064`<br><img src="pictures/reading-cont-064.webp" width="460" alt="cont-064: red on JH1 pin 11, black on JH1 pin 1 (GND)">

`cont-065`<br><img src="pictures/reading-cont-065.webp" width="460" alt="cont-065: red on module socket L3, black on module socket L4">

`cont-066`<br><img src="pictures/reading-cont-066.webp" width="460" alt="cont-066: red on module socket L4, black on module socket L5">

`cont-067`<br><img src="pictures/reading-cont-067.webp" width="460" alt="cont-067: red on module socket L5, black on module socket L6">

`cont-068`<br><img src="pictures/reading-cont-068.webp" width="460" alt="cont-068: red on module socket L6, black on module socket L7">

`cont-069`<br><img src="pictures/reading-cont-069.webp" width="460" alt="cont-069: red on module socket L7, black on module socket L8">

`cont-070`<br><img src="pictures/reading-cont-070.webp" width="460" alt="cont-070: red on module socket L8, black on module socket L9">

`cont-071`<br><img src="pictures/reading-cont-071.webp" width="460" alt="cont-071: red on module socket R1, black on module socket R2">

`cont-072`<br><img src="pictures/reading-cont-072.webp" width="460" alt="cont-072: red on module socket R2, black on module socket R3">

`cont-073`<br><img src="pictures/reading-cont-073.webp" width="460" alt="cont-073: red on module socket R3, black on module socket R4">

`cont-074`<br><img src="pictures/reading-cont-074.webp" width="460" alt="cont-074: red on module socket R4, black on module socket R5">

`cont-075`<br><img src="pictures/reading-cont-075.webp" width="460" alt="cont-075: red on module socket R5, black on module socket R6">

`cont-076`<br><img src="pictures/reading-cont-076.webp" width="460" alt="cont-076: red on module socket R6, black on module socket R7">

`cont-077`<br><img src="pictures/reading-cont-077.webp" width="460" alt="cont-077: red on module socket R7, black on module socket R8">

`cont-078`<br><img src="pictures/reading-cont-078.webp" width="460" alt="cont-078: red on module socket R8, black on module socket R9">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `cont-063`, `cont-065`, `cont-066`, `cont-067`, `cont-068`, `cont-069`, `cont-070`, `cont-071`, `cont-072`, `cont-073`, `cont-074`, `cont-075`, `cont-076`, `cont-077`, `cont-078`: The carrier is wired right.
  - **Too low:** Two lines touch. Look for a solder bridge or a bare wire that touches another joint.
- `cont-064`: The carrier is wired right.
  - **Too low:** The capacitor is missing, wrong, or has an open joint.
  - **Too high:** The wrong capacitor is fitted.
  - **Open:** The capacitor has an open joint.

</details>

**If it is not right**

- Not open: look between these two rows on the solder side.
- Repair it, then repeat all readings of the four steps "Measure the carrier".

<a id="carrier-35"></a>

### 39. Measure the carrier: the supply

**CARRIER** · `carrier-35` · about 20 min · soldering table

These readings prove that the diodes, the regulator and the big capacitors are the right way round.

<img src="pictures/carrier-35.webp" width="700" alt="Measure the carrier: the supply">

> [!WARNING]
> - Set the knob new for every reading.
> - A capacitor needs a moment. Wait until the number is steady.
> - The capacitors may hold some charge. Join L1 and L2 with a 330 ohm resistor for a few seconds before you measure one again.

- [ ] Read for each line what the meter must be set to: resistance, diode or capacitance.
- [ ] Take the 13 readings in their order.

How to do it: [Measuring without power](techniques.md#measure), [film](films/measure.mp4).

**Readings**

Meter: resistance, power off. Meter: diode test, power off. Meter: capacitance, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `cont-079` | host lead, black plug | module socket L2 (GND) | no lower limit | less than 1 ohm | |
| `cont-080` | the red plug<br><sub>Diode mode.</sub> | UH1 pin 1 (IN) | 0.1 V | 0.4 V | |
| `cont-081` | UH1 pin 1 (IN)<br><sub>Diode mode.</sub> | the red plug | open (OL) | no number | |
| `cont-082` | UH1 pin 2 (GND) | module socket L2 (GND) | no lower limit | less than 1 ohm | |
| `cont-083` | UH1 pin 3 (OUT) | module socket L1 (5V) | no lower limit | less than 1 ohm | |
| `cont-084` | UH1 pin 1 (IN) | UH1 pin 3 (OUT) | more than 100 ohm | open (OL) | |
| `cont-084b` | UH1 pin 3 (OUT) | UH1 pin 1 (IN) | more than 100 ohm | open (OL) | |
| `carrier-dh2-band` | cathode of DH2, its band end<br><sub>Touch the wire of the diode close to its body, not the solder.</sub> | socket L1 | no lower limit | less than 1 ohm | |
| `carrier-dh2-other` | anode of DH2, its other end<br><sub>Touch the wire of the diode close to its body, not the solder.</sub> | socket L2 | no lower limit | less than 1 ohm | |
| `cont-085` | UH1 pin 1 (IN) | module socket L2 (GND) | 8 uF | 13 uF | |
| `cont-086` | module socket L2 (GND)<br><sub>Diode mode.</sub> | module socket L1 (5V) | 0.5 V | 0.8 V | |
| `cont-087` | module socket L1 (5V)<br><sub>Diode mode.</sub> | module socket L2 (GND) | more than 1.2 V | open (OL) | |
| `cont-088` | module socket L1 (5V) | module socket L2 (GND) | 80 uF | 125 uF | |

<details><summary>Where to hold the probes: 12 pictures</summary>

`cont-079`<br><img src="pictures/reading-cont-079.webp" width="460" alt="cont-079: red on host lead, black plug, black on module socket L2 (GND)">

`cont-080`<br><img src="pictures/reading-cont-080.webp" width="460" alt="cont-080: red on the red plug, black on UH1 pin 1 (IN)">

`cont-081`<br><img src="pictures/reading-cont-081.webp" width="460" alt="cont-081: red on UH1 pin 1 (IN), black on the red plug">

`cont-082`<br><img src="pictures/reading-cont-082.webp" width="460" alt="cont-082: red on UH1 pin 2 (GND), black on module socket L2 (GND)">

`cont-083`<br><img src="pictures/reading-cont-083.webp" width="460" alt="cont-083: red on UH1 pin 3 (OUT), black on module socket L1 (5V)">

`cont-084`<br><img src="pictures/reading-cont-084.webp" width="460" alt="cont-084: red on UH1 pin 1 (IN), black on UH1 pin 3 (OUT)">

`cont-084b`<br><img src="pictures/reading-cont-084b.webp" width="460" alt="cont-084b: red on UH1 pin 3 (OUT), black on UH1 pin 1 (IN)">

`carrier-dh2-band`<br><img src="pictures/reading-carrier-dh2-band.webp" width="460" alt="carrier-dh2-band: red on cathode of DH2, its band end, black on socket L1">

`carrier-dh2-other`<br><img src="pictures/reading-carrier-dh2-other.webp" width="460" alt="carrier-dh2-other: red on anode of DH2, its other end, black on socket L2">

`cont-085`<br><img src="pictures/reading-cont-085.webp" width="460" alt="cont-085: red on UH1 pin 1 (IN), black on module socket L2 (GND)">

`cont-086`<br><img src="pictures/reading-cont-086.webp" width="460" alt="cont-086: red on module socket L2 (GND), black on module socket L1 (5V)">

`cont-087`, `cont-088`<br><img src="pictures/reading-cont-087.webp" width="460" alt="cont-087, cont-088: red on module socket L1 (5V), black on module socket L2 (GND)">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `cont-079`, `cont-082`: The carrier is wired right.
  - **Too high:** A link is missing or has a cold joint. Follow the wire from the socket L2 and solder it again.
  - **Open:** A link is missing or has a cold joint. Follow the wire from the socket L2 and solder it again.
- `cont-080`, `cont-086`: The carrier is wired right.
  - **Too low:** The diode or a solder bridge makes a short. Look at its joints.
  - **Too high:** The diode is turned round, wrong, or has a bad joint.
  - **Open:** The diode is turned round, or a joint is open.
- `cont-081`: The carrier is wired right.
  - **Too low:** DH1 is turned round. It must block here. Change it before any power.
- `cont-083`: The carrier is wired right.
  - **Too high:** A link is missing or has a cold joint. Follow the wire from the socket L1 and solder it again.
  - **Open:** A link is missing or has a cold joint. Follow the wire from the socket L1 and solder it again.
- `cont-084`: The carrier is wired right.
  - **Too low:** Two lines touch. Look for a solder bridge or a bare wire that touches another joint.
- `cont-084b`: The carrier is wired right, the other way round, too.
  - **Too low:** Two lines touch. Look for a solder bridge or a bare wire that touches another joint.
- `carrier-dh2-band`: This end of `DH2` is joined with the 5 V line.
  - **Too high:** An open joint at this end of `DH2`. Solder it together with the bare wire that ends or passes there. Then measure again.
  - **Open:** An open joint at this end of `DH2`. Solder it together with the bare wire that ends or passes there. Then measure again.
- `carrier-dh2-other`: This end of `DH2` is joined with the ground.
  - **Too high:** An open joint at this end of `DH2`. Solder it together with the bare wire that ends or passes there. Then measure again.
  - **Open:** An open joint at this end of `DH2`. Solder it together with the bare wire that ends or passes there. Then measure again.
- `cont-085`, `cont-088`: The carrier is wired right.
  - **Too low:** The capacitor is missing, wrong, or has an open joint.
  - **Too high:** The wrong capacitor is fitted.
  - **Open:** The capacitor has an open joint.
- `cont-087`: The carrier is wired right.
  - **Too low:** DH2 is turned round. The band must point to 21/5. Change it before any power.

</details>

**If it is not right**

- `DH1` or `DH2` reads the wrong way: it is turned round. Take it off, put in a new one.
- Open, or too little capacitance: a bare wire has no solder at a joint on its way. Look at the links 1, 3, 4, 9 and 11.
- Repair it, then repeat all readings of the four steps "Measure the carrier".

<a id="carrier-36"></a>

### 40. Try to break the USB rule

**CARRIER** · `carrier-36` · about 30 min · soldering table

If USB and the carrier supply meet, the laptop and the module can die. The guard must make it impossible.

These steps must be done and good: [Fit feet and guard](#carrier-30).

<img src="pictures/carrier-36.webp" width="700" alt="Module with a plugged cable resting on the front wall of the guard, paper strip over the sockets.">

> [!WARNING]
> - The cables are never connected to a computer or charger here.
> - A cable on TX or RX would go around this rule. Never connect anything there while the module is docked.
> - Try hard, but with the fingers only.
> - Never use magnetic USB tips. They stay in the port.

- [ ] Take off every cable and both supplies.
- [ ] Take three USB-C cables: the usual one, one with a thin plug, one with a right-angle plug.
- [ ] Do the first test of the list: module in, plug from outside.
- [ ] Take the module out.
- [ ] Plug a cable into the loose module.
- [ ] Lay a strip of thin paper over both sockets.
- [ ] Do the tests of the list one by one.
- [ ] Look at the paper after each test.
- [ ] Take the cable off for the last tests.

**Readings**

| Check | Do this | It must be so | Yes or no |
| --- | --- | --- | --- |
| `cont-124` | module docked: try to push a USB plug in, from the front and from above | the guard closes the port, the plug does not touch it | |
| `cont-125` | USB plug in the loose module: try to dock straight | the plug rests on the front wall, all 18 pin places stay above the sockets | |
| `cont-126` | USB plug in the loose module, a strip of thin paper over both sockets: try to dock tilted: USB end up, USB end down, left side down, right side down, pushed against every wall | no new mark in the paper, neither at L4 (RUN_OK) nor at any other place | |
| `cont-127` | the same with the smallest and thinnest USB plug you own, and with a right-angle plug: the same tries | no new mark in the paper | |
| `cont-128` | USB plug in the loose module: lean the module on the guard from outside, also through both finger notches | no pin goes into a socket | |
| `cont-129` | module turned round, no plug: try to dock | it cannot be pushed home | |
| `cont-130` | module moved one hole in every direction, no plug: try to dock | the guard stops it | |
| `cont-131` | module the right way round, no plug: dock it and pull it out five times | it goes in and out without scraping, both hands on the finger notches | |

<details><summary>If a reading is not good, and what each one shows</summary>

- `cont-124`, `cont-125`, `cont-126`, `cont-127`, `cont-128`, `cont-129`, `cont-130`, `cont-131`: USB cannot be plugged in while the module is docked.
  - **No:** Do not use the carrier. The guard, the key in L6 or the module is not as planned. Find out which one, repair it and repeat all readings of this step.

</details>

**If it is not right**

- Any mark in the paper or any plug that goes in: do not use this carrier with power. Print the guard again and measure it.

<a id="carrier-37"></a>

### 41. Check the 5 V of the carrier

**CARRIER** · `carrier-37` · about 20 min · measuring table

The 8.5 V input can damage the module. Check the 5 V output with a resistor before docking.

> [!CAUTION]
> **Stop. First this:** No power before all readings of the ribbon and of the carrier are GOOD.
>
> These steps must be done and good: [Measure the carrier: signals](#carrier-32), [Measure the carrier: neighbours at JH1](#carrier-33), [Measure the carrier: neighbours at the sockets](#carrier-34), [Measure the carrier: the supply](#carrier-35), [Check the ribbon: every wire](#cable-02), [Check the ribbon: no neighbours touch](#cable-03), [Set up the measuring table](09a-test-a-setup.md#test-a-02), [Measure that the supplies float](09a-test-a-setup.md#test-a-03).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA. **Off:** HOST.

<img src="pictures/carrier-37.webp" width="700" alt="Carrier without module, the 330 ohm resistor in L1 and L2, probes on its leads, host lead to the supply.">

> [!WARNING]
> - First complete Test A setup steps test-a-02 and test-a-03 for this visit. Then return here. Leave the module out.
> - The resistor gets warm. Do not touch it.
> - L1 is plus, in row 11. L2 beside it is ground.

- [ ] Make sure both outputs are off and all leads are out.
- [ ] Pull the module out.
- [ ] Unplug the ribbon and the RUN_OK wire.
- [ ] Switch the host supply off.
- [ ] Check for less than 0.1 V at the output.
- [ ] Unplug all leads from this output.
- [ ] Set the limit to 500 mA by the supply manual.
- [ ] Check the limit as the manual says.
- [ ] Stop if you cannot check it. Never join plus to minus.
- [ ] Set 8.5 V.
- [ ] Check the output is off and below 0.1 V.
- [ ] Clip 330 ohm, 0.5 W across this output only.
- [ ] Switch only this output on.
- [ ] Measure on the resistor, red on plus: +8.5 V. Sign and voltage only.
- [ ] Wrong reading: switch off at once (STOP).
- [ ] Switch the output off.
- [ ] Check below 0.1 V across the resistor.
- [ ] Take the resistor off when cool.
- [ ] Push the 330 ohm resistor into sockets L1 and L2.
- [ ] Connect the host lead.
- [ ] Switch the output on.
- [ ] Take the first reading at the leads of the resistor.
- [ ] Switch the output off.
- [ ] Wait for the second reading.
- [ ] Take the resistor out.
- [ ] Unplug the host lead.

**Readings**

Meter: voltage, DC.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `host-5v` | socket L1 | socket L2 | 4.75 V | 5.25 V | |
| `host-5v-off` | socket L1 | socket L2 | no lower limit | less than 0.1 V | |

<details><summary>Where to hold the probes: 1 picture</summary>

`host-5v`, `host-5v-off`<br><img src="pictures/reading-cont-087.webp" width="460" alt="host-5v, host-5v-off: red on socket L1, black on socket L2">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `host-5v`: The carrier makes 5 V for the module.
  - **Too low:** Host supply off. Is the supply at 8.5 V? Is the resistor of 330 ohm in L1 and L2? Then look at UH1, DH1 and FH1.
  - **Too high:** Host supply off at once. UH1 is wrong, broken or has no ground. Never put the module in.
  - **Open:** Host supply off. Look at the links 1 to 9.
- `host-5v-off`: CH1 is empty.
  - **Too high:** Wait longer. Is the resistor of 330 ohm still in L1 and L2?

</details>

**If it is not right**

- 0 V: plus and minus are exchanged, or `DH1` is turned round.
- More than 5.25 V: `UH1` is turned round or broken. Switch off at once.
- The supply is at its limit: switch off and repeat the four steps "Measure the carrier".

---

Before: [5. Practice](05-practice.md) | [All pages](README.md) | Next: [7. Tools for the tests](07-test-tools.md)
