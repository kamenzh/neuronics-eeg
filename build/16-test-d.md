# 16. Test D of the expansion

Before: [15. Expansion: U1 and stages 5 and 6](15-expansion-u1.md) | [All pages](README.md) | Next: [17. Stack: Tests E, F and G](17-stack.md)

The expansion alone.

| | |
| --- | --- |
| Steps | 6 |
| Time | 20 min at the soldering table and 1 h 5 min at the measuring table. Estimated, not measured. Take more time if you need it. |
| Before this page | [15. Expansion: U1 and stages 5 and 6](15-expansion-u1.md) |

> [!CAUTION]
> **Stops on this page:**
> - No power before the readings 5.3, 6.3 and D1 are GOOD. Step: [First power with U1](#expansion-D2-02).

**Electrodes stay off people and animals.** `R155` is a place on the board, `U23.3` is pad 3 of `U23`. The part numbers are in [Order the parts](02-parts.md).

<details><summary><b>The 6 steps of this page</b></summary>

1. [Measure the expansion cold, with the test plug](#expansion-D1-01)
2. [Clamp the expansion and connect its supply lead](#expansion-D2-01)
3. [First power with U1](#expansion-D2-02)
4. [The stop test](#expansion-D3-01)
5. [Twenty starts](#expansion-D4-01)
6. [Finish Test D](#expansion-D5-01)

</details>

<details><summary><b>What lies on the table</b></summary>

| Thing | What for | If you have none |
| --- | --- | --- |
| test plug for `J18` | made by you in [Build the test plug for J18](15-expansion-u1.md#expansion-D0-01) | |
| Multimeter with capacitance and 10 Mohm range | For about 400 readings. | Nothing. |
| Four spacers M3 x 12 mm with a stud | Feet of one board and the distance of the stack. | Nothing: the 12 mm must be right. |
| Four nuts M3 and four washers | They hold the spacers. | Nothing. |
| Insulating mat | It lies under every board. | A dry wooden board with a sheet of paper. Never metal. |
| supply lead `EXPANSION TEST ONLY` | made by you in [Build the supply lead of the expansion](07-test-tools.md#tool-04) | |
| EEG supply: bench supply with a current limit, 8 to 9 V, output floats | It feeds the EEG board. | Nothing. No USB charger, no supply without a limit. |
| Two resistors 330 ohm, 0.5 W | A load for the supplies. | Two 680 ohm in parallel for each one. |
| Small vise with plastic jaws, at most 40 mm wide | It holds a board upright for Tests B and D. | A helper with dry hands. A vise is better. |
| Open spanner 5.5 mm | For the M3 nuts. | Fingers and flat pliers. |
| Resistor 22 kohm | The stop test at `R103` and `R128`. | Nothing. |
| Oscilloscope, two channels, 100 MHz, with peak detect, infinite persistence, two 10:1 probes and holders for them | For Tests A to G. | Nothing for Test A4. Without Test A4 no `U1`. Without holders: a second person. |
| Notebook | Every reading and every surprise goes into it. | Not needed. |

</details>

<details><summary><b>If your instruments are in another place: what to pack</b></summary>

For Tests D, E, F and G.

| | |
| --- | --- |
| Boards | expansion, in its box<br>base, in its box |
| Made by you | supply lead `EXPANSION TEST ONLY`<br>test plug for `J18`<br>the finished carrier with the guard<br>host lead<br>ribbon with the plugs `EEG` and `HOST`<br>RUN_OK wire<br>dummy source with 14 leads<br>EEG lead with the plug XHP-2<br>The window for commands on the laptop<br>bag of test parts: 100 ohm, `PULL`, 1 nF, 100 pF and three of 200 kohm<br>gauge board (a bare board) |
| Take with you | Multimeter with capacitance and 10 Mohm range<br>Two resistors 330 ohm, 0.5 W<br>Open spanner 5.5 mm<br>Resistor 22 kohm<br>Notebook<br>ESP32-S3-Zero with pins<br>Shunt `60900213621`<br>Jumper wires with a pin on both ends<br>Laptop with Windows<br>Bare wire, about 0.5 mm<br>Bags for electronics and stiff boxes<br>USB stick<br>Four spacers M3 x 12 mm with a stud<br>Four feet M3 x 10 mm with a stud<br>Two rubber erasers<br>Caliper<br>Four nuts M3 and four washers<br>Pen and a fine paint marker<br>Magnifier 10x<br>Insulating mat<br>Wrist strap against static charge<br>Two tweezers, one straight, one bent<br>Soft foam |
| Must be there | EEG supply: bench supply with a current limit, 8 to 9 V, output floats<br>Small vise with plastic jaws, at most 40 mm wide<br>Oscilloscope, two channels, 100 MHz, with peak detect, infinite persistence, two 10:1 probes and holders for them<br>Host supply: a second output, 8.5 V, limit 500 mA, output floats<br>Generator, sine and square wave |
| Also | charger of the laptop<br>manual of the bench supply, page "outputs"<br>something to drink, for another table |

- Do Test D first. Join the boards only after it.
- The program needs 5 GB of free disk for Tests E7 and G3.
- Plan two or three days in total. At the end of the first day do the step "Switch off and store the stack". The next morning check the 5 V and connect everything again.

| Plan | Time |
| --- | --- |
| Test D | 1 h 5 min |
| Connect the stack | 40 min |
| Test E | 4 h 45 min |
| Test F | 1 h 45 min |
| Test G of the stack | 3 h 35 min |
| Pack up | 20 min |

</details>

<a id="expansion-D1-01"></a>

### 1. Measure the expansion cold, with the test plug

**EXPANSION** · `expansion-D1-01` · about 20 min · soldering table

If the plug is wrong, it shows now, without power.

These steps must be done and good: [Measure the finished expansion](15-expansion-u1.md#expansion-6.3-06), [Build the test plug for J18](15-expansion-u1.md#expansion-D0-01), [Check that you may go on](15-expansion-u1.md#expansion-9a-01).

<img src="pictures/expansion-D1-01.webp" width="700" alt="Expansion, top side, marked: J18, SW1, TP5, TP6, picture 1 of 2">
<img src="pictures/expansion-D1-01-2.webp" width="700" alt="Expansion, top side, marked: J18, SW1, TP5, TP6, picture 2 of 2">

> [!WARNING]
> - `SW1` pin 2 is the single pin in the LOWER hole.

- [ ] Screw the four 12 mm spacers under the expansion: stud up, washer and nut on top.
- [ ] Take the two readings at `TP5` and `TP6`.
- [ ] Find pin 1 of the test plug.
- [ ] Push the plug into `J18`, pin 1 at hole 1.
- [ ] Take the reading at `SW1` pin 2.

How to do it: [Measuring without power](techniques.md#measure), [film](films/measure.mp4).

**Readings**

Meter: resistance, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `expansion-D1-01` | TP5<br><sub>The same place as expansion-5.3-01. Compare with that number.</sub> | TP1 | 241 ohm | 251.7 ohm | |
| `expansion-D1-02` | TP6<br><sub>The same place as expansion-5.3-02. Compare with that number.</sub> | TP1 | 835.6 ohm | 872.1 ohm | |
| `expansion-D1-vbat` | SW1.2 | TP1 | 60.1 kohm | 62.5 kohm | |

<details><summary>Where to hold the probes: 4 pictures</summary>

`expansion-D1-01`<br><img src="pictures/reading-expansion-D1-01.webp" width="460" alt="expansion-D1-01: red on TP5, black on TP1">

`expansion-D1-02`<br><img src="pictures/reading-expansion-D1-02.webp" width="460" alt="expansion-D1-02: red on TP6, black on TP1">

`expansion-D1-vbat`<br><img src="pictures/reading-expansion-D1-vbat.webp" width="460" alt="expansion-D1-vbat: red on SW1.2, black on TP1">

`expansion-D1-vbat`<br><img src="pictures/reading-expansion-D1-vbat-2.webp" width="460" alt="expansion-D1-vbat: red on SW1.2, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `expansion-D1-01`: No bridge at the U1 supply pins.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. If it stays low, there is a bridge from the 5 V supply (AVDD) to ground. Look at the legs of U1 and the parts beside it with the magnifier. No power before it is gone.
  - **Too high:** A resistor on the 5 V supply (AVDD) is missing, wrong, or has an open joint.
  - **Open:** You are not on the right points, or a joint is open.
- `expansion-D1-02`: No bridge at the U1 supply pins.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. If it stays low, there is a bridge from the 3.3 V supply (DVDD) to ground. Look at the legs of U1 and the parts beside it with the magnifier. No power before it is gone.
  - **Too high:** A resistor on the 3.3 V supply (DVDD) is missing, wrong, or has an open joint.
  - **Open:** You are not on the right points, or a joint is open.
- `expansion-D1-vbat`: The test plug does not load the supply.
  - **Too low:** Take the plug out and measure again. The plug sits wrong or is wired wrong.
  - **Too high:** A joint is open. Compare with the reading after stage 6.
  - **Open:** A joint is open. Compare with the reading after stage 6.

</details>

**If it is not right**

- The last reading is low: pull the plug out. Check it pin by pin.

<a id="expansion-D2-01"></a>

### 2. Clamp the expansion and connect its supply lead

**EXPANSION** · `expansion-D2-01` · about 20 min · measuring table

Upright you reach both sides without moving a board that has power. This board has no connector for a supply of its own.

These steps must be done and good: [Measure the expansion cold, with the test plug](#expansion-D1-01), [Set up the measuring table](09a-test-a-setup.md#test-a-02), [Measure that the supplies float](09a-test-a-setup.md#test-a-03).

> [!IMPORTANT]
> **Resistor only.** Check the separate EEG output at 8.5 V, limit 100 mA. Keep the board disconnected for this check. Switch off and verify below 0.1 V before wiring.

<img src="pictures/expansion-D2-01.webp" width="700" alt="Expansion, top side, marked: J17, SW1, TP16">

> [!WARNING]
> - Only the lead with the label `EXPANSION TEST ONLY`. It has the diode and the resistor inside.
> - Do not clamp at the print `NEURONIC A0.8 RC3`: `C120` sits there.
> - The clips must not touch anything beside them.
> - Hang the wires over the vise. They must not pull at the clips.

- [ ] Unscrew the four spacers.
- [ ] Clamp the board upright at its UPPER edge, at the print `J17 DO NOT FIT`.
- [ ] Let the jaws hold at most 3.5 mm of the board.
- [ ] Look: the test plug is still in `J18`.
- [ ] Check again that the EEG supply floats.
- [ ] Switch the EEG supply off.
- [ ] Check for less than 0.1 V at the output.
- [ ] Unplug all leads from this output.
- [ ] Set the limit to 100 mA by the supply manual.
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
- [ ] Clip the red clip of the expansion lead to the pin in `SW1`.
- [ ] Clip the black clip to `TP16`.
- [ ] Push the plugs into the supply: red plus, black minus.

**Look**

- [ ] The reading on the separate resistor was +8.5 V. The output is now off.
- [ ] The board does not move when you touch it.
- [ ] The clips sit firmly.

<a id="expansion-D2-02"></a>

### 3. First power with U1

**EXPANSION** · `expansion-D2-02` · about 10 min · measuring table

The aim is only: no damage, right voltages, working watchers.

> [!CAUTION]
> **Stop. First this:** No power before the readings 5.3, 6.3 and D1 are GOOD.
>
> These steps must be done and good: [Clamp the expansion and connect its supply lead](#expansion-D2-01).

> [!IMPORTANT]
> **Power on:** EEG 8.5 V, limit 100 mA. **Off:** EEG.

<img src="pictures/expansion-D2-02.webp" width="700" alt="Expansion, top side, marked: TP5, TP6, TP8, TP9">

> [!WARNING]
> - Hand on the switch. At the limit for one second: off.
> - `C106` is on the underside. Hold the tip on its left pad only.
> - Never touch `SW1` pin 2 with a probe now.

- [ ] Switch the EEG supply on.
- [ ] Look at the current first.
- [ ] Take the six readings.
- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.

**Readings**

Read the current. Meter: voltage, DC.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `expansion-D2-current` | ammeter of the supply |  | 24 mA | 28 mA | |
| `expansion-D2-tp5` | TP5 | TP1 | 4.890 V | 5.110 V | |
| `expansion-D2-tp6` | TP6 | TP1 | 3.224 V | 3.376 V | |
| `expansion-D2-ref` | C106.1 | TP1 | 1.2444 V | 1.2556 V | |
| `expansion-D2-tp8` | TP8 | TP1 | more than 3.0 V | no upper limit | |

| Check | Do this | It must be so | Yes or no |
| --- | --- | --- | --- |
| `expansion-D2-tp9` | TP9: TP1 | low, near 0 V | |

<details><summary>Where to hold the probes: 5 pictures</summary>

`expansion-D2-tp5`<br><img src="pictures/reading-expansion-D1-01.webp" width="460" alt="expansion-D2-tp5: red on TP5, black on TP1">

`expansion-D2-tp6`<br><img src="pictures/reading-expansion-D1-02.webp" width="460" alt="expansion-D2-tp6: red on TP6, black on TP1">

`expansion-D2-ref`<br><img src="pictures/reading-expansion-D2-ref.webp" width="460" alt="expansion-D2-ref: red on C106.1, black on TP1">

`expansion-D2-tp8`<br><img src="pictures/reading-expansion-D2-tp8.webp" width="460" alt="expansion-D2-tp8: red on TP8, black on TP1">

`expansion-D2-tp9`<br><img src="pictures/reading-expansion-D2-tp9.webp" width="460" alt="expansion-D2-tp9: red on TP9, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `expansion-D2-current`: Nothing draws too much.
  - **Too low:** A part does not run. Go on with the voltages, then look for the cause.
  - **Too high:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.
- `expansion-D2-tp5`: The 5 V supply is right.
  - **Too low:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.
  - **Too high:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.
- `expansion-D2-tp6`: The 3.3 V supply is right.
  - **Too low:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.
  - **Too high:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.
- `expansion-D2-ref`: The 1.25 V reference is right.
  - **Too low:** Stop. EEG supply off. Write the reading down. Find the cause before you go on. Look at U19 (R33A) and C106.
  - **Too high:** Stop. EEG supply off. Write the reading down. Find the cause before you go on. Is U19 marked R33A? U18 has the same case.
- `expansion-D2-tp8`: Both supplies are good.
  - **Too low:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.
- `expansion-D2-tp9`: The expansion waits for the base.
  - **No:** Stop. EEG supply off. Write the reading down. Find the cause before you go on. Look at R84, R107 and the test plug.

</details>

**If it is not right**

- At the limit: off. Repeat the readings 5.3. Look for a bridge at `U1`.
- `TP9` high: the test plug is not in, or turned round.

<a id="expansion-D3-01"></a>

### 4. The stop test

**EXPANSION** · `expansion-D3-01` · about 15 min · measuring table

The fast watcher of this board must work, too.

These steps must be done and good: [First power with U1](#expansion-D2-02).

> [!IMPORTANT]
> **Power on:** EEG 8.5 V, limit 100 mA. **Off:** EEG.

<img src="pictures/expansion-D3-01.webp" width="700" alt="Expansion, bottom side, marked: R103, R128, U13">

> [!WARNING]
> - Two hands are not enough. Use holders for the probes, or ask a second person.
> - Hold the resistor by its body, with dry fingers. Never with metal tweezers.
> - No metal tool near the board while a clip is on `SW1`.

- [ ] Press Default Setup on the scope, or switch off Math, persistence, peak detect and bandwidth limit.
- [ ] Set the slide switch on both probes to 10x.
- [ ] Set both scope channels to 10:1 and DC coupling.
- [ ] Clip the ground of probe 1 to `TP1`.
- [ ] Put probe 1 on `TP8`.
- [ ] Set 1 V per division, zero line at the bottom edge, 10 ms per division, trigger mode AUTO.
- [ ] Switch the EEG supply on.
- [ ] Look: `TP8` is above 3.0 V.
- [ ] Hold a 22 kohm resistor across `R103` on the underside.
- [ ] Look: `TP8` goes low.
- [ ] Take the resistor away.
- [ ] Look: `TP8` comes back.
- [ ] Do the same at `R128`.

**Look**

- [ ] At `R103`: `TP8` goes low and comes back.
- [ ] At `R128`: the same.

**If it is not right**

- Nothing happens: `U13` is turned round or has an open leg.

<a id="expansion-D4-01"></a>

### 5. Twenty starts

**EXPANSION** · `expansion-D4-01` · about 10 min · measuring table

A start that fails once in twenty shows a weak joint.

These steps must be done and good: [The stop test](#expansion-D3-01).

> [!IMPORTANT]
> **Power on:** EEG 8.5 V, limit 100 mA. **Off:** EEG.

<img src="pictures/expansion-D4-01.webp" width="700" alt="Expansion, top side, marked: TP8">

- [ ] Switch the EEG supply off.
- [ ] Wait 5 s.
- [ ] Switch it on.
- [ ] Watch `TP8` on probe 1: it must come up.
- [ ] Do this 20 times.
- [ ] Make a line in the notebook for each start.

**Look**

- [ ] 20 lines, no failure.

**If it is not right**

- One failure: stop. Look at the joints of `U9`, `U13` and `U18`.

<a id="expansion-D5-01"></a>

### 6. Finish Test D

**EXPANSION** · `expansion-D5-01` · about 10 min · measuring table

The plug and the lead must be gone before the boards meet.

These steps must be done and good: [Twenty starts](#expansion-D4-01).

<img src="pictures/expansion-6.3-05.webp" width="700" alt="Finish Test D">

> [!WARNING]
> - A forgotten test plug stops the joining at once.

- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Take probe 1 and its ground clip off the board.
- [ ] Pull the test plug out of `J18`.
- [ ] Take both supply clips off.
- [ ] Take the board out of the vise.
- [ ] Leave the single pin in `SW1`. It stays.
- [ ] Write into the notebook: Test D PASSED or NOT PASSED.

**Look**

- [ ] `J18` of the expansion is empty.

---

Before: [15. Expansion: U1 and stages 5 and 6](15-expansion-u1.md) | [All pages](README.md) | Next: [17. Stack: Tests E, F and G](17-stack.md)
