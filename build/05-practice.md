# 5. Practice

Before: [4. Check the parts and choose the boards](04-check-parts.md) | [All pages](README.md) | Next: [6. Carrier and cables](06-carrier.md)

Do not skip it. `U1` has 64 legs, and `Y1` has its pads under the body.

| | |
| --- | --- |
| Steps | 13 |
| Time | 4 h 40 min at the soldering table. Estimated, not measured. Take more time if you need it. |
| Before this page | [4. Check the parts and choose the boards](04-check-parts.md) |

**Electrodes stay off people and animals.**

<details><summary><b>The 13 steps of this page</b></summary>

1. [Get ready to practise](#practice-01)
2. [Try the iron](#prep-08)
3. [Solder six resistors of size 0603](#practice-02)
4. [Solder six parts of size 0805](#practice-03)
5. [Solder two big resistors on thick copper](#practice-04)
6. [Take a part off again](#practice-05)
7. [Solder four small chips with three legs](#practice-06)
8. [Solder the first 64-pin chip](#practice-07)
9. [Solder the second 64-pin chip](#practice-08)
10. [Find the setting of the hot air](#practice-09)
11. [Repeat the crystal with your setting](#practice-10)
12. [Solder a pin and cut its tail](#practice-11)
13. [Decide: ready for the real board?](#practice-12)

</details>

<details><summary><b>What lies on the table</b></summary>

| Thing | What for | If you have none |
| --- | --- | --- |
| Soldering iron with a set temperature, fine chisel tip and a thinner tip | All joints. | Nothing. An iron without a set temperature is too hot. |
| Solder wire Chip Quik SMD2SW.015, 60/40, 0.38 mm | All joints. | Another thin 60/40 wire with flux inside. No lead-free wire. |
| Flux gel, no-clean | It makes solder flow. Without it the 64 legs do not work. | Nothing. |
| Two tweezers, one straight, one bent | They hold the small parts. | One fine pair. |
| Magnifier 10x | You check every joint and read the prints with it. | The camera of a phone, very close. |
| Solder braid, 1.5 to 2.5 mm | It takes bridges away. | Nothing. |
| Alcohol (isopropyl), brush and cloth without fluff | It takes the flux away. | Nothing. No petrol, no perfume. |
| Insulating mat | It lies under every board. | A dry wooden board with a sheet of paper. Never metal. |
| two practice boards | made by you in [Choose the two flattest boards](04-check-parts.md#board-02) | |
| Multimeter with capacitance and 10 Mohm range | For about 400 readings. | Nothing. |
| Heat tape (Kapton) | It holds the ruler at the jacks. It covers plastic when you use hot air near it. | Aluminium foil for the hot air, paper tape for holding. |
| gauge board (a bare board) | made by you in [Choose the two flattest boards](04-check-parts.md#board-02) | |
| Hot air tool with a set temperature | For the oscillator `Y1` and to take off chips. | Borrow one. A hair dryer is too cold, a paint stripper is too hot. |
| Notebook | Every reading and every surprise goes into it. | Not needed. |
| Small side cutters | They cut wires. | Sharp nail clippers for thin wire. |
| Caliper | It measures lengths and the gap of the stack. | Nothing for the gap. |
| Goggles | Cut leads fly into the eyes. | Your own glasses. |
| Pin strip 1x40, 2.54 mm, pins 0.64 mm square | It gives the single pins for boards, carrier and adapters. | Single pins `61300111121`. |
| Pen and a fine paint marker | For notes and marks. | Nail polish for the marks. |

</details>

<a id="practice-01"></a>

### 1. Get ready to practise

**PRACTICE BOARD** · `practice-01` · about 10 min · soldering table

Every mistake here is free. On the real board some mistakes cost weeks.

> [!WARNING]
> - Practice boards never get power.
> - Of the parts here, take only the numbers that the steps name. The rest is needed on the real boards.

- [ ] Take the two boards with the word PRACTICE.
- [ ] Put the real boards 1 and 2 away.
- [ ] Lay out iron, solder, flux, braid, tweezers, magnifier and alcohol.
- [ ] Open the box "practice".
- [ ] Check the column "Practice and tests" in [parts/board-parts.csv](parts/board-parts.csv) to see which stage bags this page uses.
- [ ] Take these bags out of the boxes of their stages.
- [ ] Put them back at the end.

**Look**

- [ ] Boards 1, 2 and 3 are not on the table.

<a id="prep-08"></a>

### 2. Try the iron

`prep-08` · about 10 min · soldering table

One setting for all small parts. It is below the limits that the makers give.

> [!WARNING]
> - The solder is Chip Quik SMD2SW.015. It melts at 183 to 188 °C. Do not mix it with lead-free solder.

- [ ] Set the iron to 340 °C.
- [ ] Wait until it is hot.
- [ ] Wipe the tip on the wet sponge.
- [ ] Touch the tip with the solder wire.

**Look**

- [ ] The solder melts at once.
- [ ] The tip is shiny all over, not black.

**If it is not right**

- Black tip: wipe it, melt solder on it, wipe again.
- It stays black: use the other tip.

<a id="practice-02"></a>

### 3. Solder six resistors of size 0603

**PRACTICE BOARD** · `practice-02` · about 25 min · soldering table

0603 is the smallest size on the boards. Six of them sit around the clock.

<img src="pictures/practice-02.webp" width="700" alt="Practice board, top side, marked: R146, R147, R148, R149, R150, R151">

> [!WARNING]
> - The print on the board does not fit the values today. That does not matter here.

- [ ] Take one resistor of 47 ohm, one of 73.2 ohm and four of 120 ohm, all 0603.
- [ ] Fix the practice board 4 on the mat with tape.
- [ ] Solder the six resistors to the places `R146`, `R147`, `R148`, `R149`, `R150` and `R151`.
- [ ] Look at every joint with the magnifier.
- [ ] Measure each resistor on the board, one probe on each end.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] Each one reads its own value: 47, 73.2 or 120 ohm, 1 % more or less.
- [ ] Each part lies flat and straight.
- [ ] Each joint is a small hollow curve, not a ball.

**If it is not right**

- Crooked: melt both ends in turns and push it with the tweezers.
- Too much solder: take it off with braid.

<a id="practice-03"></a>

### 4. Solder six parts of size 0805

**PRACTICE BOARD** · `practice-03` · about 20 min · soldering table

0805 is the most common size on the boards.

<img src="pictures/practice-03.webp" width="700" alt="Practice board, top side, marked: R31, R32, R33, C44, C45, C46">

> [!WARNING]
> - Do not touch the metal ends of a capacitor with the bare tip. Let the solder bring the heat.

- [ ] Take three resistors of 95.3 kohm and three capacitors of 100 nF, all 0805.
- [ ] Solder the resistors to `R31`, `R32` and `R33`.
- [ ] Solder the capacitors to `C44`, `C45` and `C46`.
- [ ] Measure each resistor on the board.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] Each resistor reads 95.3 kohm, 1 % more or less.
- [ ] No capacitor has a crack.

<a id="practice-04"></a>

### 5. Solder two big resistors on thick copper

**PRACTICE BOARD** · `practice-04` · about 10 min · soldering table

The power parts sit on wide copper. It pulls the heat away.

<img src="pictures/practice-04.webp" width="700" alt="Practice board, top side, marked: R159, R165">

> [!WARNING]
> - Do not raise the iron. Use the wider tip and more flux.

- [ ] Take two resistors of 3.3 ohm, size 1206.
- [ ] Solder them to `R159` and `R165`.
- [ ] Feel the difference: these pads take longer to get hot.

How to do it: [Bigger part with two ends (1206, 1210, diode, tantalum)](techniques.md#chip-big), [film](films/chip-big.mp4).

**Look**

- [ ] The solder has flowed onto the pad on both ends. It is not only stuck to the part.

<a id="practice-05"></a>

### 6. Take a part off again

**PRACTICE BOARD** · `practice-05` · about 10 min · soldering table

You will need this once on the real board. Then it must not be the first time.

<img src="pictures/practice-05.webp" width="700" alt="Practice board, top side, marked: R31">

> [!WARNING]
> - Never pull at a part that does not move. The pad comes off with it.
> - Never lift the braid after it is cold. It sticks to the pad.

- [ ] Put flux on both ends of the resistor at `R31`.
- [ ] Melt fresh solder onto both ends.
- [ ] Heat both ends in quick turns until the part slides off.
- [ ] Lay the braid on one pad.
- [ ] Press the tip on the braid until the solder goes into it.
- [ ] Lift braid and tip together.
- [ ] Clean the pads with alcohol.

How to do it: [Small resistor or capacitor (0603, 0805)](techniques.md#chip-small), [film](films/chip-small.mp4).

**Look**

- [ ] Both pads are flat, gold or silver, and still there.

<a id="practice-06"></a>

### 7. Solder four small chips with three legs

**PRACTICE BOARD** · `practice-06` · about 20 min · soldering table

The small chips of the real boards have the same body with 3, 5 or 6 legs.

<img src="pictures/practice-06.webp" width="700" alt="Practice board, top side, marked: D17, D23">

> [!WARNING]
> - Chips with 5, 6 or 8 legs are soldered in the same way. So you practise with these simple ones.

- [ ] Take four BAT54 out of their bag. The parts list counts them as practice parts.
- [ ] Solder two of them to `D17` and `D23` on board 4.
- [ ] Solder two of them to `D17` and `D23` on board 5.
- [ ] Look at each leg from the side with the magnifier.

How to do it: [Small chip with 3 to 8 legs](techniques.md#sot-small), [film](films/sot-small.mp4).

**Look**

- [ ] Every leg stands in the middle of its pad.
- [ ] You see a hollow curve at the front of every leg.

**If it is not right**

- A leg stands beside its pad: melt the first joint, move the chip, start again.

<a id="practice-07"></a>

### 8. Solder the first 64-pin chip

**PRACTICE BOARD** · `practice-07` · about 1 h · soldering table

It has the same shape as `U1`: 64 pins, 0.5 mm apart. `U1` is the most expensive part of the board.

<img src="pictures/practice-07.webp" width="700" alt="Practice board, top side, marked: U1">

**Way round:** The dot goes to the printed triangle, upper left.

> [!WARNING]
> - Take your time. Speed is not the aim.

- [ ] Take one chip dsPIC33CK256MC006.
- [ ] Solder it to the place of `U1` on board 4.
- [ ] Do it exactly like the technique says.
- [ ] Clean the joints with alcohol and a brush.
- [ ] Look at all four sides with the magnifier.
- [ ] Set the meter to the beeper.
- [ ] Go from leg to leg around the chip: two neighbours each time.
- [ ] Write down every pair that beeps.
- [ ] Take the bare board 3.
- [ ] Measure the same pairs on its empty pads.

How to do it: [The chip with 64 legs, U1](techniques.md#chip-64), [film](films/chip-64.mp4).

**Look**

- [ ] A pair that beeps here also beeps on the bare board. Then it is joined on purpose.
- [ ] You see solder at the front of all 64 legs.

**If it is not right**

- A pair beeps only here: that is a bridge. Flux, braid, clean, measure again.
- A leg without solder: flux, a little solder on the tip, touch the leg once.

<a id="practice-08"></a>

### 9. Solder the second 64-pin chip

**PRACTICE BOARD** · `practice-08` · about 50 min · soldering table

The second one shows if the first one was luck.

These steps must be done and good: [Solder the first 64-pin chip](#practice-07).

<img src="pictures/practice-07.webp" width="700" alt="Practice board, top side, marked: U1">

**Way round:** The dot goes to the printed triangle, upper left.

> [!WARNING]
> - Work as if it were the real `U1`.

- [ ] Take the second dsPIC33CK256MC006.
- [ ] Solder it to the place of `U1` on board 5.
- [ ] Clean it.
- [ ] Check it in the same way as the first one.

How to do it: [The chip with 64 legs, U1](techniques.md#chip-64), [film](films/chip-64.mp4).

**Look**

- [ ] **Good enough:** no bridge is left, all 64 legs have solder, the chip is straight, no pad came off, no leg is bent.
- [ ] You needed the braid at three places or less, and you are sure of every leg.

**If it is not right**

- Not good enough: take this chip off again and clean the pads. Solder it once more on board 4 or 5.
- It still does not work: ask somebody with practice to solder `U1`. That is cheaper than a new chip.

<a id="practice-09"></a>

### 10. Find the setting of the hot air

**PRACTICE BOARD** · `practice-09` · about 30 min · soldering table

The number on a hot air tool is not the temperature at the part. Only a try shows the right setting of yours.

<img src="pictures/practice-09.webp" width="700" alt="Practice board, top side, marked: Y1">

**Way round:** The dot goes to the filled triangle, lower left.

> [!WARNING]
> - Never above 300 °C. `Y1` stands 260 °C at its body for at most 10 s.
> - Set the air flow low. Strong air blows the part away.
> - The practice crystal has a metal lid, while the real `Y1` is plastic. Watch the solder melt and self-centre, and on the real `Y1` pull the air away at once.
> - The practice crystal may mark pin 1 with a notch or corner cut on the underside instead of a dot.
> - Paste is not needed. If you own leaded paste, it is the second way in the technique.

- [ ] Take one crystal ECS-160-8-36CKM-TR. It has the same case as `Y1`.
- [ ] Do the technique at the place `Y1` on board 4, with the air at 260 °C.
- [ ] Count the seconds until the part sinks and moves into place.
- [ ] No movement after 30 s: take the air away.
- [ ] Let the board cool.
- [ ] Raise the air by 10 °C.
- [ ] Try again with fresh flux.
- [ ] Write down the setting that worked: temperature, air flow, distance, seconds.

How to do it: [Part without legs, Y1](techniques.md#oscillator), [film](films/oscillator.mp4).

**Look**

- [ ] The part lies flat.
- [ ] It does not move when you push it gently with the tweezers.
- [ ] Your four numbers stand in the notebook.

**If it is not right**

- It stands on one side: too much solder on one pad. Take it off, make all four pads equal with braid, start again.

<a id="practice-10"></a>

### 11. Repeat the crystal with your setting

**PRACTICE BOARD** · `practice-10` · about 20 min · soldering table

The real `Y1` should work at the first try. Its maker allows at most 3 heatings.

These steps must be done and good: [Find the setting of the hot air](#practice-09).

<img src="pictures/practice-09.webp" width="700" alt="Practice board, top side, marked: Y1">

**Way round:** The dot goes to the filled triangle, lower left.

> [!WARNING]
> - Do not change the setting during the try.

- [ ] Take the second crystal.
- [ ] Solder it to `Y1` on board 5 with your written setting.
- [ ] Touch each of the four long pad ends with the iron for one second.
- [ ] Clean it.
- [ ] Look at all four corners from the side.

How to do it: [Part without legs, Y1](techniques.md#oscillator), [film](films/oscillator.mp4).

**Look**

- [ ] **Good enough:** it was flat at the first try with your written setting, and you see solder at all four pad ends.

**If it is not right**

- Not good enough, because it was crooked or you had to change the setting: heat it, take it off, clean the pads, do it again with the same part.

<a id="practice-11"></a>

### 12. Solder a pin and cut its tail

**PRACTICE BOARD** · `practice-11` · about 10 min · soldering table

Tails that are too long touch the board below.

<img src="pictures/practice-11.webp" width="700" alt="Practice board, bottom side, marked: TP1">

> [!WARNING]
> - Wear glasses. Hold the end while you cut it.

- [ ] Break one pin off the 1x40 strip.
- [ ] Push the short end into `TP1` on board 4, from the top.
- [ ] Turn the board over.
- [ ] Solder the pin.
- [ ] Look from the side: does it stand upright?
- [ ] Cut the tail to 1.5 mm.

How to do it: [Part with wires or pins through the board](techniques.md#through-hole), [film](films/through-hole.mp4).

**Look**

- [ ] The caliper shows 1.5 mm or less.
- [ ] The solder fills the hole all around.

<a id="practice-12"></a>

### 13. Decide: ready for the real board?

**PRACTICE BOARD** · `practice-12` · about 5 min · soldering table

This is the last point where a mistake costs nothing.

These steps must be done and good: [Solder the second 64-pin chip](#practice-08), [Repeat the crystal with your setting](#practice-10).

- [ ] Read the four questions below.
- [ ] Answer each one with yes or no.
- [ ] Write the answers into the notebook.

**Look**

- [ ] Can I solder a 0603 part straight without help?
- [ ] Did the second 64-pin chip meet "good enough"?
- [ ] Did the second crystal meet "good enough"?
- [ ] Can I take a part off without losing a pad?

**If it is not right**

- One "no" for the 64-pin chip: stages 0 to 3 are still fine. Repeat this page before stage 4.
- One "no" for the crystal: stages 0 to 2 are still fine. Repeat it before stage 3.
- One "no" for 0603 or for taking parts off: practise first, then go on.

---

Before: [4. Check the parts and choose the boards](04-check-parts.md) | [All pages](README.md) | Next: [6. Carrier and cables](06-carrier.md)
