# 4. Check the parts and choose the boards

Before: [3. Prepare: tools, safety, module and program](03-prepare.md) | [All pages](README.md) | Next: [5. Practice](05-practice.md)

A wrong bag found now is easy to change.

| | |
| --- | --- |
| Steps | 8 |
| Time | 3 h 20 min at the soldering table. Estimated, not measured. Take more time if you need it. |
| Before this page | [3. Prepare: tools, safety, module and program](03-prepare.md) |

**Electrodes stay off people and animals.**

<details><summary><b>The 8 steps of this page</b></summary>

1. [Unpack one delivery at a time](#check-parts-01)
2. [Check every bag for the boards](#check-parts-02)
3. [Check the other parts](#check-parts-03)
4. [Check the jacks, the leads and the small parts](#check-parts-04)
5. [Mark the bags that look alike](#check-parts-05)
6. [Sort the bags by stage](#check-parts-06)
7. [Check that these are the right bare boards](#board-01)
8. [Choose the two flattest boards](#board-02)

</details>

<details><summary><b>What lies on the table</b></summary>

| Thing | What for | If you have none |
| --- | --- | --- |
| Insulating mat | It lies under every board. | A dry wooden board with a sheet of paper. Never metal. |
| Pen and a fine paint marker | For notes and marks. | Nail polish for the marks. |
| Magnifier 10x | You check every joint and read the prints with it. | The camera of a phone, very close. |
| Multimeter with capacitance and 10 Mohm range | For about 400 readings. | Nothing. |
| Sticky labels and paper flags | For wires that look the same. | Paper and tape. |
| Caliper | It measures lengths and the gap of the stack. | Nothing for the gap. |
| Small boxes, one for each stage | They keep the bags in order. | Envelopes. |
| Piece of flat glass | You see on it if a board is bent. | A mirror. |

</details>

<a id="check-parts-01"></a>

### 1. Unpack one delivery at a time

`check-parts-01` · about 20 min · soldering table

A lost bag can mean weeks of waiting.

> [!WARNING]
> - The bag of `U1` stays closed until stage 4. The chip may be out of its bag for 168 h only.

- [ ] Clear the table.
- [ ] Open one delivery only.
- [ ] Take out the paper with the list of its contents.
- [ ] Lay the bags in rows.
- [ ] Do not open a bag.
- [ ] Put the empty box aside.
- [ ] Look into it once more before you throw it away.

**Look**

- [ ] Every bag has a label with a code.

<a id="check-parts-02"></a>

### 2. Check every bag for the boards

`check-parts-02` · about 45 min · soldering table

A wrong bag found today is easy to change. Found on the board it costs the board.

> [!WARNING]
> - Some parts have two good codes: the one of the design and an accepted replacement. The list shows both. The pictures and prints in these pages belong to the code in the first column.
> - Do not open the bags to count. The quantity on the label is enough.
> - Batteries are on hold: NEVER connect a battery pack to a board during these steps. Use only bench supplies with a current limit.

- [ ] Open the list [parts/board-parts.csv](parts/board-parts.csv). It has one line for each part number of the two boards.
- [ ] Take the first bag.
- [ ] Compare the code on the bag with the list, letter by letter.
- [ ] Compare the quantity on the bag with the column "Buy" and with your own order.
- [ ] Look through the bag: is something in it?
- [ ] Mark the line off in your copy or printout.
- [ ] Do the same with every other bag.

**Look**

- [ ] All lines are marked off.
- [ ] Every bag that holds less than the column "Needed" is written down as missing.

**If it is not right**

- Bag missing: look into the box and between the papers. Then write to the seller the same day.
- Wrong code: put the bag into a box "WRONG". Never keep it with the others.

<a id="check-parts-03"></a>

### 3. Check the other parts

`check-parts-03` · about 25 min · soldering table

A missing cable or resistor stops a whole test day.

> [!WARNING]
> - Many of these parts are simple types. The size and the values in the list count, not the maker.
> - Do not open the bags to count. The quantity on the label is enough.

- [ ] Open the lists [parts/carrier-and-cables.csv](parts/carrier-and-cables.csv), [parts/test-and-practice.csv](parts/test-and-practice.csv) and [parts/mounting.csv](parts/mounting.csv).
- [ ] Take the first bag.
- [ ] Compare the code on the bag with the list, letter by letter.
- [ ] Compare the quantity on the bag with the column "Buy" and with your own order.
- [ ] Look through the bag: is something in it?
- [ ] Mark the line off in your copy or printout.
- [ ] Do the same with every other bag.

**Look**

- [ ] All lines are marked off.
- [ ] Solder, spacers, wires and practice parts are there, too.

**If it is not right**

- Bag missing: look into the box and between the papers. Then write to the seller the same day.
- Wrong code: put the bag into a box "WRONG". Never keep it with the others.

<a id="check-parts-04"></a>

### 4. Check the jacks, the leads and the small parts

`check-parts-04` · about 15 min · soldering table

The jacks and the electrode leads often come from another seller than the chips, and later.

> [!WARNING]
> - No electrode lead is ever for a person or an animal. They only join the dummy source to the jacks.

- [ ] Count the black jacks, code 81000000040. You need 14 for both boards.
- [ ] Pick one loose jack and measure each of its two side tabs against the middle pin.
- [ ] Find the two-pin header for `SW1`. If you have none, two pins of the 1x40 strip do the same.
- [ ] Find the two small shunts, code 60900213621.
- [ ] Count the electrode leads. You need 8 for the base and 14 for the stack.

**Look**

- [ ] Eight jacks lie ready for the base and six for the expansion.
- [ ] On the loose jack both side tabs read open to the middle pin.

**If it is not right**

- Jacks missing: you can still work up to stage 5.
- A side tab touches the middle pin: stop and ask before soldering any jack.

<a id="check-parts-05"></a>

### 5. Mark the bags that look alike

`check-parts-05` · about 25 min · soldering table

These parts look the same without a bag. If `C119` and `C120` are exchanged, the board seems to run, but `U1` is not protected.

<img src="pictures/check-parts-05.webp" width="700" alt="The bags of C119, C120 and C118 side by side, with big hand-written labels.">

> [!WARNING]
> - Capacitors have no print. A mixed bag cannot be sorted by eye.
> - The transistors `Q1` and `Q2` have no known marking. Take them straight from their bag.
> - Use only 6 mm studs on the 10 mm feet. Never use `971100354`. We cannot be sure that its thread will fit.

- [ ] Take the bags of 47 nF, 4.7 nF and 220 nF.
- [ ] Write on the first bag, big: `C119 = 47 nF`.
- [ ] Write on the second bag, big: `C120 = 4.7 nF`.
- [ ] Write on the third bag, big: `C118 = 220 nF`.
- [ ] Take the bags of 82 ohm in 0603, 82 ohm in 0805 and 120 ohm in 0603.
- [ ] Write on each one the size and the value, big.
- [ ] Take the two bags of 100k and the two bags of 10k.
- [ ] Write the full code on each, big. One bag of each pair is the exact type.
- [ ] Take the bags of the transistors, `D1`, `D15` and the extra `AO3401A`.
- [ ] Write on them: `Q1 Q2`, `BAV199`, `BAT54` and `P-SWITCH AO3401A`.
- [ ] Separate the 12 mm spacers (`971120324` or `971120354`) from the 10 mm feet (`971100324`).
- [ ] Measure each body and its stud with the caliper.
- [ ] Keep the two types apart.
- [ ] Label the bags `12 mm SPACERS` and `10 mm FEET (971100324)`. Copy the actual spacer part number (`971120324` or `971120354`) onto its bag.

**Look**

- [ ] Sixteen bags have big writing. Read each one once more against its printed label.
- [ ] All four 12 mm spacers match. Check for 6 mm studs on `971120324` or 8 mm studs on `971120354`. The 10 mm feet must have 6 mm studs.

<a id="check-parts-06"></a>

### 6. Sort the bags by stage

`check-parts-06` · about 30 min · soldering table

On the table there is only the box of today. That stops most mix-ups.

> [!WARNING]
> - A bag that is used in two stages moves on to the next box when a stage is done.
> - Do not put parts of two bags together, also not to save space.

- [ ] Take eight boxes or big envelopes.
- [ ] Write on them: stage 1, stage 2, stage 3, stage 4, stage 5, stage 6, tests, practice.
- [ ] Look at the column "Stage" in [parts/board-parts.csv](parts/board-parts.csv). It shows where each bag is used first.
- [ ] Put each bag into the box of the stage that uses it first.

**Look**

- [ ] The box of stage 4 holds one bag only: `U1`.

<a id="board-01"></a>

### 7. Check that these are the right bare boards

`board-01` · about 25 min · soldering table

The print still says RC3. Only the place `C120` proves that it is the new board RC3.1.

<img src="pictures/board-01.webp" width="700" alt="Base, top side, marked: C120, R157, U1, Y1">

> [!WARNING]
> - The maker of the board fills the small holes with green colour. Some lie very close to a pad. A green place on a pad takes no solder.

- [ ] Unpack the five bare boards.
- [ ] Hold one board with the text upright.
- [ ] Read the print: NEURONIC A0.8 RC3.
- [ ] Find `R157`, near `U23` at the top.
- [ ] Look for the extra place `C120` right above it.
- [ ] Look at all pads of the top side with the magnifier.
- [ ] Look for green colour on the gold.
- [ ] Look twice at `U1`, `Y1`, `R106` and `R115`.
- [ ] Turn the board over.
- [ ] Look at the pads there.
- [ ] Do the same with the other four boards.

**Look**

- [ ] All five boards have the place `C120`.
- [ ] The pads are gold up to their edge, nothing green on them.

**If it is not right**

- No `C120`: it is an old RC3 board. Do not build it.
- Green on a pad: use this board for practice, not as board 1 or 2.
- Green on more than three boards: take pictures. Do not solder. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues) first.
- Scratches through a line or dirty pads: use this board for practice.

<a id="board-02"></a>

### 8. Choose the two flattest boards

`board-02` · about 15 min · soldering table

The two boards are joined by 36 pins. Only about 0.5 mm of total error is allowed at the sockets.

<img src="pictures/board-02.webp" width="700" alt="A bare board on the glass plate, a finger on one corner, an arrow to the gap under the opposite corner.">

> [!WARNING]
> - Stick the labels to the edge without parts, or write on the bag of the board. No glue on a pad.

- [ ] Lay all five boards on the glass plate, top side up.
- [ ] Press one corner of a board down with a finger.
- [ ] Look under the other corners from the side.
- [ ] Turn the board over.
- [ ] Look again.
- [ ] Do this with every board.
- [ ] Give the two flattest ones the labels 1 and 2.
- [ ] Give the next one the label 3 and the word GAUGE.
- [ ] Give the last two the labels 4 and 5 and the word PRACTICE.

**Look**

- [ ] Boards 1 and 2 do not rock on the glass.

**If it is not right**

- All five rock: write down how much and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues) first. Do not bend a board.

---

Before: [3. Prepare: tools, safety, module and program](03-prepare.md) | [All pages](README.md) | Next: [5. Practice](05-practice.md)
