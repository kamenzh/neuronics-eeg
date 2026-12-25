# 9. Test A of both boards

Before: [8. Stages 0 and 1 of both boards](08-power-section.md) | [All pages](README.md) | Next: [10. Base: stages 2 and 3](10-base-stages-2-3.md)

Supply rails and protection, first the base, then the expansion.

| | |
| --- | --- |
| Steps | 60 |
| Time | 2 h at the soldering table and 19 h 50 min at the measuring table. Estimated, not measured. Take more time if you need it. |
| Before this page | [7. Tools for the tests](07-test-tools.md), [8. Stages 0 and 1 of both boards](08-power-section.md) |

> [!CAUTION]
> **Stops on this page:**
> - No supply before the interrupter was measured without power. Step: [Test the interrupter on a resistor](#test-a-06).
> - No power before all readings 1.1 and 1.5 of this board are GOOD. Step: [Base: first power, slowly up and down](#base-A2-02), [Expansion: first power, slowly up and down](#expansion-A2-02).

**Electrodes stay off people and animals.** `R155` is a place on the board, `U23.3` is pad 3 of `U23`. The part numbers are in [Order the parts](02-parts.md).

<details><summary><b>The 60 steps of this page</b></summary>

1. [Get everything ready for Test A](#test-a-01)
2. [Set up the measuring table](#test-a-02)
3. [Measure that the supplies float](#test-a-03)
4. [Check the pulse source on the scope](#test-a-04)
5. [Try the input EXT TRIG](#test-a-04b)
6. [Can the scope see a short peak?](#test-a-05)
7. [Test the interrupter on a resistor](#test-a-06)
8. [Base: set the supply before you connect it](#base-A2-01)
9. [Base: first power, slowly up and down](#base-A2-02)
10. [Base: the voltages at 8.5 V and 9.0 V](#base-A2-03)
11. [Base: put the interrupter into the plus lead](#base-A3-01)
12. [Base: the ramp](#base-A3-02)
13. [Base: the fault pin of U23](#base-A3-03)
14. [Base: the 5 V against the 3.3 V](#base-A3-04)
15. [Base: how fast U23 switches off](#base-A4-01)
16. [Base: find t0 at three voltages](#base-A4-02)
17. [Base: the hold time at three voltages](#base-A4-03)
18. [Base: take the probe off C119](#base-A4-04)
19. [Base: t0 again, without load](#base-A4-04b)
20. [Base: all sweeps at 8.0 V, without load](#base-A4-05)
21. [Base: all sweeps at 8.5 V, without load](#base-A4-06)
22. [Base: all sweeps at 9.0 V, without load](#base-A4-07)
23. [Base: t0 again, with load](#base-A4-07b)
24. [Base: all sweeps at 8.0 V, with load](#base-A4-08)
25. [Base: all sweeps at 8.5 V, with load](#base-A4-09)
26. [Base: all sweeps at 9.0 V, with load](#base-A4-10)
27. [Base: real contacts](#base-A4-11)
28. [Base: an expansion that connects](#base-A4-12)
29. [Base: no current flows backwards](#base-A5-01)
30. [Base: no current flows backwards, with load](#base-A5-01b)
31. [Base: end of the test](#base-A5-02)
32. [Expansion: set the supply before you connect it](#expansion-A2-01)
33. [Expansion: first power, slowly up and down](#expansion-A2-02)
34. [Expansion: the voltages at 8.5 V and 9.0 V](#expansion-A2-03)
35. [Expansion: put the interrupter into the plus lead](#expansion-A3-01)
36. [Expansion: the ramp](#expansion-A3-02)
37. [Expansion: the fault pin of U23](#expansion-A3-03)
38. [Expansion: the 5 V against the 3.3 V](#expansion-A3-04)
39. [Expansion: how fast U23 switches off](#expansion-A4-01)
40. [Expansion: find t0 at three voltages](#expansion-A4-02)
41. [Expansion: the hold time at three voltages](#expansion-A4-03)
42. [Expansion: take the probe off C119](#expansion-A4-04)
43. [Expansion: t0 again, without load](#expansion-A4-04b)
44. [Expansion: all sweeps at 8.0 V, without load](#expansion-A4-05)
45. [Expansion: all sweeps at 8.5 V, without load](#expansion-A4-06)
46. [Expansion: all sweeps at 9.0 V, without load](#expansion-A4-07)
47. [Expansion: t0 again, with load](#expansion-A4-07b)
48. [Expansion: all sweeps at 8.0 V, with load](#expansion-A4-08)
49. [Expansion: all sweeps at 8.5 V, with load](#expansion-A4-09)
50. [Expansion: all sweeps at 9.0 V, with load](#expansion-A4-10)
51. [Expansion: real contacts](#expansion-A4-11)
52. [Expansion: no current flows backwards](#expansion-A5-01)
53. [Expansion: no current flows backwards, with load](#expansion-A5-01b)
54. [Expansion: end of the test](#expansion-A5-02)
55. [Before you leave the measuring table](#test-a-07)
56. [Base: take off the hooks](#base-A6-01)
57. [Base: repeat the readings of the power section](#base-A6-02)
58. [Expansion: take off the hooks](#expansion-A6-01)
59. [Expansion: repeat the readings of the power section](#expansion-A6-02)
60. [Put the EEG program back on the module](#test-a-08)

</details>

<details><summary><b>What lies on the table</b></summary>

| Thing | What for | If you have none |
| --- | --- | --- |
| Laptop with Windows | These pages, the program and the recordings. | Nothing. |
| Insulating mat | It lies under every board. | A dry wooden board with a sheet of paper. Never metal. |
| EEG supply: bench supply with a current limit, 8 to 9 V, output floats | It feeds the EEG board. | Nothing. No USB charger, no supply without a limit. |
| Host supply: a second output, 8.5 V, limit 500 mA, output floats | It feeds the carrier. | The second output of one supply, if the manual says that the two are isolated. |
| Oscilloscope, two channels, 100 MHz, with peak detect, infinite persistence, two 10:1 probes and holders for them | For Tests A to G. | Nothing for Test A4. Without Test A4 no `U1`. Without holders: a second person. |
| Multimeter with capacitance and 10 Mohm range | For about 400 readings. | Nothing. |
| ESP32-S3-Zero with pins | The controller. In Test A it is the pulse source. | Nothing. No other ESP32 fits. |
| USB-C cable that carries data | It writes the program onto the module. | Another one. Many cables only charge. |
| Folder `flash-kit` | The program for the module, with files to double-click. | Not needed. |
| the two wires of the pulse source | made by you in [Prepare the wires of the pulse source](07-test-tools.md#tool-06) | |
| Third probe, or a cable from BNC to clips, for the input `EXT TRIG` of the scope | It tells the scope in Test A4 when the supply opens. | Test A4 works without it, but takes twice as long. |
| Notebook | Every reading and every surprise goes into it. | Not needed. |
| divider `SCOPE CHECK` | made by you in [Prepare the wires of the pulse source](07-test-tools.md#tool-06) | |
| supply interrupter | made by you in [Build the supply interrupter](07-test-tools.md#tool-02) | |
| Two resistors 330 ohm, 0.5 W | A load for the supplies. | Two 680 ohm in parallel for each one. |
| EEG lead with the plug XHP-2 | made by you in [Make the supply lead for the EEG board](06-carrier.md#cable-01) | |
| Shunt `60900213621` | The main switch, on `SW1`. | The second one. Never a toggle switch. |
| hooks on the base | made by you in [Solder the five hooks for the probes](08-power-section.md#base-A1-01) | |
| wire at `SW1` pin 2 | made by you in [Solder a wire below SW1](08-power-section.md#base-A1-02) | |
| Four spacers M3 x 12 mm with a stud | Feet of one board and the distance of the stack. | Nothing: the 12 mm must be right. |
| Four nuts M3 and four washers | They hold the spacers. | Nothing. |
| Heat tape (Kapton) | It holds the ruler at the jacks. It covers plastic when you use hot air near it. | Aluminium foil for the hot air, paper tape for holding. |
| the two loads, 330 ohm and 680 ohm | made by you in [Build the two loads and two clip leads](07-test-tools.md#tool-05) | |
| Two capacitors 1 uF, 25 V or more, without plus and minus | Dummy source and Test A4. | Nothing. |
| 25 resistors 10 kohm | Dummy source, test plug and tests. | Nothing. |
| two clip leads, a clip at both ends | made by you in [Build the two loads and two clip leads](07-test-tools.md#tool-05) | |
| Soldering iron with a set temperature, fine chisel tip and a thinner tip | All joints. | Nothing. An iron without a set temperature is too hot. |
| Solder wire Chip Quik SMD2SW.015, 60/40, 0.38 mm | All joints. | Another thin 60/40 wire with flux inside. No lead-free wire. |
| Flux gel, no-clean | It makes solder flow. Without it the 64 legs do not work. | Nothing. |
| Solder braid, 1.5 to 2.5 mm | It takes bridges away. | Nothing. |
| Shrink sleeve or insulating sleeve | It covers bare wires. | The empty insulation of a wire. |
| USB stick | For scope files and copies. | Not needed. |
| supply lead `EXPANSION TEST ONLY` | made by you in [Build the supply lead of the expansion](07-test-tools.md#tool-04) | |
| hooks on the expansion | made by you in [Solder the five hooks for the probes](08-power-section.md#expansion-A1-01) | |
| the finished carrier with the guard | made by you in [Fit feet and guard](06-carrier.md#carrier-30) | |
| Two tweezers, one straight, one bent | They hold the small parts. | One fine pair. |
| Alcohol (isopropyl), brush and cloth without fluff | It takes the flux away. | Nothing. No petrol, no perfume. |
| Magnifier 10x | You check every joint and read the prints with it. | The camera of a phone, very close. |

</details>

<details><summary><b>If your instruments are in another place: what to pack</b></summary>

For Test A.

| | |
| --- | --- |
| Boards | base with hooks, on its spacers, in its box<br>expansion with hooks, in its box<br>printed page with the readings of stage 1 |
| Made by you | the two wires of the pulse source<br>divider `SCOPE CHECK`<br>supply interrupter<br>EEG lead with the plug XHP-2<br>the two loads, 330 ohm and 680 ohm<br>two clip leads, a clip at both ends<br>supply lead `EXPANSION TEST ONLY`<br>the finished carrier with the guard |
| Take with you | Insulating mat<br>Laptop with Windows<br>Multimeter with capacitance and 10 Mohm range<br>ESP32-S3-Zero with pins<br>USB-C cable that carries data<br>Folder `flash-kit`<br>Notebook<br>Two resistors 330 ohm, 0.5 W<br>Shunt `60900213621`<br>Four spacers M3 x 12 mm with a stud<br>Four nuts M3 and four washers<br>Heat tape (Kapton)<br>Two capacitors 1 uF, 25 V or more, without plus and minus<br>25 resistors 10 kohm<br>Soldering iron with a set temperature, fine chisel tip and a thinner tip<br>Solder wire Chip Quik SMD2SW.015, 60/40, 0.38 mm<br>Flux gel, no-clean<br>Solder braid, 1.5 to 2.5 mm<br>Shrink sleeve or insulating sleeve<br>USB stick<br>Pen and a fine paint marker<br>Magnifier 10x<br>Wrist strap against static charge<br>Two tweezers, one straight, one bent<br>Soft foam |
| Must be there | EEG supply: bench supply with a current limit, 8 to 9 V, output floats<br>Host supply: a second output, 8.5 V, limit 500 mA, output floats<br>Oscilloscope, two channels, 100 MHz, with peak detect, infinite persistence, two 10:1 probes and holders for them<br>Third probe, or a cable from BNC to clips, for the input `EXT TRIG` of the scope |
| Also | charger of the laptop<br>manual of the bench supply, page "outputs"<br>something to drink, for another table |

- `U1` stays in its closed bag.
- It is too much for one day: plan two days, one for each board.
- If you only get one day, do the base. The base may then go on with stages 2 and 3.
- If the last step of the carrier page is still open, take the carrier, the host lead and a 330 ohm resistor along.

| Plan | Time |
| --- | --- |
| Set up and check the tools | 2 h 10 min |
| Test A of the base | 9 h 10 min |
| Test A of the expansion | 8 h 30 min |

</details>

<a id="test-a-01"></a>

### 1. Get everything ready for Test A

`test-a-01` · about 30 min · soldering table

One forgotten adapter ends the day.

> [!WARNING]
> - `U1` stays in its closed bag. It is not used in Test A.

- [ ] Open the lists "What lies on the table" and "If your instruments are in another place" at the top of this page.
- [ ] Lay everything ready, or pack it.
- [ ] Tick it.
- [ ] Charge the laptop.
- [ ] Read all steps of this page once before you start.

**Look**

- [ ] Every line of the list has a tick.

<a id="test-a-02"></a>

### 2. Set up the measuring table

`test-a-02` · about 20 min · measuring table

Order on the table keeps the clips from touching something.

<img src="pictures/test-a-02.webp" width="700" alt="The table: supply, interrupter, board on the mat, scope, laptop, and one single ground point at TP1.">

> [!WARNING]
> - Nothing metallic lies under or beside a board.
> - The ground clip of a probe goes to `TP1` only, never to a supply or signal pin. There it makes a short.
> - A voltage between two points: two probes, both ground clips on `TP1`, and the scope subtracts.
> - Never lift the protective earth of an instrument.
> - A signal that you feed into a board: at most 1 mA, and only while its 3.3 V is on.
> - A laptop on its battery adds no second path to earth.

- [ ] Lay the insulating mat on the table.
- [ ] Put the supply on the left, the scope on the right.
- [ ] Put the laptop on its battery.
- [ ] Unplug its charger.
- [ ] Unplug everything else from the laptop.
- [ ] Read the page "outputs" in the manual of the supply.

**Look**

- [ ] The manual says that the outputs float, or that they are isolated.

**If it is not right**

- The manual does not say it: do not use this supply. Take another one.

<a id="test-a-03"></a>

### 3. Measure that the supplies float

`test-a-03` · about 10 min · measuring table

The scope is joined to mains earth. A supply that is joined to earth, too, would make a loop through the board.

> [!WARNING]
> - A high reading is needed, but it does not prove it. The manual must say it, too.

- [ ] Switch both supplies off.
- [ ] Unplug all leads from them.
- [ ] Take the first reading: minus of one output against minus of the other.
- [ ] Take the other two readings: each minus against the earth contact of the supply.

How to do it: [Measuring without power](techniques.md#measure), [film](films/measure.mp4).

**Readings**

Meter: resistance, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `supply-minus-minus` | minus of the EEG supply | minus of the host supply | more than 1 Mohm | open (OL) | |
| `supply-minus-earth-eeg` | minus of the EEG supply | mains earth of the supply | more than 1 Mohm | open (OL) | |
| `supply-minus-earth-host` | minus of the host supply | mains earth of the supply | more than 1 Mohm | open (OL) | |

<details><summary>If a reading is not good, and what each one shows</summary>

- `supply-minus-minus`: The two supplies are not joined.
  - **Too low:** The two outputs are joined. Do not use them together. Look for a metal link or a tracking mode.
- `supply-minus-earth-eeg`: The EEG supply floats.
  - **Too low:** A metal link joins minus and earth at the supply. Take it off. If there is none, use another supply.
- `supply-minus-earth-host`: The host supply floats.
  - **Too low:** A metal link joins minus and earth at the supply. Take it off. If there is none, use another supply.

</details>

**If it is not right**

- STOP at one reading: look for a metal bar between minus and the green socket. Take it off.
- It stays: use another supply.

<a id="test-a-04"></a>

### 4. Check the pulse source on the scope

`test-a-04` · about 15 min · measuring table

Everything today depends on the times of these pulses.

These steps must be done and good: [Learn the pulse source](07-test-tools.md#tool-07).

> [!WARNING]
> - Nothing but USB and the probe touches the module.
> - The trigger point is the small mark at the top edge of the picture. What lies right of it came after the trigger.
> - A new time base can push the trigger point out of the picture. So the lines name its place every time.
> - Half a microsecond is too fine for the grid. Let the scope measure the width of the pulse, or use the cursors.

- [ ] Make sure that the module is bare.
- [ ] Plug the module into the laptop with USB.
- [ ] Way A: double-click `PULSE SOURCE WINDOW.bat`.
- [ ] Way B: open the terminal: [Pulse source with ESP-IDF](program-the-module.md#pulse-source-with-esp-idf), line 4.
- [ ] Clip the ground of probe 1 to the pin GND of the module.
- [ ] Put the tip of probe 1 on GPIO4.
- [ ] Use one of the holders.
- [ ] Set 1 V per division, the zero line at the bottom edge.
- [ ] Set the trigger to probe 1, falling edge, level 1.5 V, mode NORMAL.
- [ ] Set 20 us per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `PULSE 20`.
- [ ] Type `PULSE 100`.
- [ ] Type `PULSE 100.5`.
- [ ] Set 20 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `PULSE 100000`.
- [ ] Set 100 ms per division.
- [ ] Put the trigger point in the middle of the picture.
- [ ] Trigger on the rising edge of probe 1, level 1.5 V, single picture.
- [ ] Press SINGLE on the scope.
- [ ] Press the RESET button of the module once.

**Look**

- [ ] Without a pulse the pin is high, near 3.3 V.
- [ ] `PULSE 20` is low for 20 us, `PULSE 100000` for 100 ms.
- [ ] The third pulse is 0.5 us longer than the second.
- [ ] After RESET the pin is low, then goes high once. It does not fall in between.

**If it is not right**

- One of them fails: do not use this module for Test A.

<a id="test-a-04b"></a>

### 5. Try the input EXT TRIG

`test-a-04b` · about 10 min · measuring table

In Test A4 both probes are busy. Then this input tells the scope when the supply opens.

These steps must be done and good: [Check the pulse source on the scope](#test-a-04).

> [!WARNING]
> - **A 10:1 probe gives `EXT TRIG` only a tenth of the voltage.** Then the level is 0.15 V and not 1.5 V, if the scope does not know about the probe.
> - No input `EXT TRIG` at your scope? Tick this step and go on. In Test A4 the pulse then goes to one of the two probes.

- [ ] Look: probe 1 is still on GPIO4, in one of the holders, its ground clip on GND.
- [ ] Connect GPIO4 to the input `EXT TRIG` of the scope, with the third probe or the BNC cable.
- [ ] Clip its ground to GND, too.
- [ ] Set the trigger to `EXT TRIG`, falling edge, level 1.5 V, mode NORMAL.
- [ ] Set 20 us per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `PULSE 100`.
- [ ] Look: the pulse is in the picture.
- [ ] Type `PULSE 100` twice more. Each time it draws again.
- [ ] Write the level that works into the notebook.
- [ ] Take the third probe or the cable off GPIO4.

**Look**

- [ ] Every `PULSE 100` draws a new picture.
- [ ] The level stands in the notebook.

**If it is not right**

- No picture: set the level to 0.15 V.
- Still nothing: is the trigger really set to this input? It can be called `EXT`.

<a id="test-a-05"></a>

### 6. Can the scope see a short peak?

`test-a-05` · about 25 min · measuring table

A peak of 1 us can destroy `U1`. A scope that does not show it makes a bad board look good.

These steps must be done and good: [Try the input EXT TRIG](#test-a-04b).

<img src="pictures/test-a-05.webp" width="700" alt="Module, 10 kohm from GPIO4 to the probe tip, 1 kohm from the probe tip to GND, probe clip at GND.">

> [!WARNING]
> - The interrupter and the board are NOT connected here.
> - **Every peak in Test A3 and A4 needs the same two settings again: peak detect on, and at least this memory.** Else a clean picture means nothing.
> - On many scopes the memory is called record length. No such setting? Write "fixed" and go on.
> - With both channels many scopes have a lower sample rate. Test A4 uses both.
> - The line rests near 0.3 V. Each pulse goes down to 0 V.

- [ ] Put the divider on the module: 10 kohm to GPIO4, 1 kohm to GND.
- [ ] Hold probe 1 on the point between the two resistors.
- [ ] Clip its ground to GND of the module.
- [ ] Set the scope to show both channels.
- [ ] Set 1 ms per division, 0.1 V per division.
- [ ] Set infinite persistence and peak detect.
- [ ] Trigger on probe 1, falling edge, level 0.15 V, mode NORMAL.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `SCOPE 1`.
- [ ] Watch ten pulses.
- [ ] Read the height, from the middle of the upper band to the middle of the lower band.
- [ ] Type `STOP`.
- [ ] Set 20 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `SCOPE 100`.
- [ ] Watch ten pulses.
- [ ] Type `STOP`.
- [ ] Do the same with probe 2, and with the trigger on probe 2.
- [ ] Write the memory setting into the notebook (the menu setting, for example Auto).
- [ ] Take the divider off.

**Look**

- [ ] Every pulse appears, each time, with both settings.

**Readings**

Scope, DC coupling.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `scope-1us-tp5` | tip of probe 1 |  | 0.27 V | 0.33 V | |
| `scope-1us-tp6` | tip of probe 2 |  | 0.27 V | 0.33 V | |

<details><summary>If a reading is not good, and what each one shows</summary>

- `scope-1us-tp5`: The scope sees a pulse of 1 us at 1 ms per division.
  - **Too low:** Is peak detect on? Use more memory.
  - **Too high:** Is the probe set to 10:1 in the menu of the scope?
- `scope-1us-tp6`: The second probe sees it too.
  - **Too low:** Is peak detect on? Use more memory.
  - **Too high:** Is the probe set to 10:1 in the menu of the scope?

</details>

**If it is not right**

- The pulse is missing or too low: is peak detect on? Choose more memory and write the new memory setting into the notebook.
- It still fails, or the scope has no peak detect: this scope cannot do Test A4. Do not start it.

<a id="test-a-06"></a>

### 7. Test the interrupter on a resistor

`test-a-06` · about 30 min · measuring table

The real off time is a little different from the number you type. Today you learn the difference.

> [!CAUTION]
> **Stop. First this:** No supply before the interrupter was measured without power.
>
> These steps must be done and good: [Measure the interrupter without power](07-test-tools.md#tool-03), [Can the scope see a short peak?](#test-a-05).

> [!IMPORTANT]
> **Power on:** EEG 8.5 V, limit 100 mA. **Off:** EEG.

<img src="pictures/test-a-06.webp" width="700" alt="Supply to PLUS IN and MINUS, 330 ohm at BOARD + and BOARD -, probes and module GND at the lower end of the resistor, GPIO4 to PULSE.">

> [!WARNING]
> - USB and the window first, then the supply. Supply off first, then the window.
> - Write the difference between the typed and the real time into the notebook. In the record you use the real time.
> - Half a microsecond is too fine for the grid. Let the scope measure the width of the pulse, or use the cursors.

- [ ] Join the two leads of the EEG supply.
- [ ] Switch its output on.
- [ ] Set the limit to 100 mA.
- [ ] Separate the leads.
- [ ] Set 8.5 V.
- [ ] Switch the output off.
- [ ] Connect the supply to PLUS IN and MINUS of the interrupter.
- [ ] Connect the 330 ohm resistor to BOARD + and BOARD -.
- [ ] Clip both probe grounds to the BOARD - end of the resistor.
- [ ] Connect the GND wire of the module there, too.
- [ ] Connect the GPIO4 wire to PULSE.
- [ ] Hold probe 1 on its BOARD + end.
- [ ] Set 2 V per division, the zero line at the bottom edge.
- [ ] Stop infinite persistence and peak detect.
- [ ] Set the trigger to probe 1, falling edge, level 4 V, mode NORMAL.
- [ ] Set 20 us per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Switch the output on.
- [ ] Type `REPEAT 100 5`.
- [ ] Read the off time.
- [ ] Type `REPEAT 100.5 5`, read the off time.
- [ ] Type `REPEAT 101 5`, read the off time.
- [ ] Set 2 us per division.
- [ ] Put the trigger point in the middle of the picture.
- [ ] Type `REPEAT 100 5` again.
- [ ] Read how long it takes to fall.
- [ ] Set the trigger to the rising edge.
- [ ] Type `REPEAT 100 5` once more.
- [ ] Read how long it takes to rise.
- [ ] Switch the output off.

**Look**

- [ ] The off time follows every step of 0.5 us.

**Readings**

Read the time.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `interrupter-off-1` | probe at the red board lead | ground at the lower end of the 330 ohm resistor | write it down: each one must be longer than the one before |  | |
| `interrupter-off-2` | probe at the red board lead | ground at the lower end of the 330 ohm resistor | write it down: each one must be longer than the one before |  | |
| `interrupter-off-3` | probe at the red board lead | ground at the lower end of the 330 ohm resistor | write it down: each one must be longer than the one before |  | |
| `interrupter-edges` | probe at the red board lead | ground at the lower end of the 330 ohm resistor | no lower limit | less than 5 us | |

<details><summary>If a reading is not good, and what each one shows</summary>

- `interrupter-off-1`: Real off time when 100.0 us is set.
- `interrupter-off-2`: Real off time when 100.5 us is set.
- `interrupter-off-3`: Real off time when 101.0 us is set.
- `interrupter-edges`: The interrupter switches fast enough.
  - **Too high:** Look at the 1 kohm, the 100 ohm and both transistors.

</details>

**If it is not right**

- The resistor always has power: P or N is wrong, or its drain and source are exchanged.
- It never has power: look at the wire GPIO4 and at the 100 ohm.
- Slow edges: the 1 kohm is wrong.

<a id="base-A2-01"></a>

### 8. Base: set the supply before you connect it

**BASE** · `base-A2-01` · about 15 min · measuring table

The limit protects the board if something is wrong.

These steps must be done and good: [Measure the power section](08-power-section.md#base-1.5-06), [Solder a wire below SW1](08-power-section.md#base-A1-02).

<img src="pictures/base-A2-01.webp" width="700" alt="Base, top side, marked: J12, SW1">

> [!WARNING]
> - The interrupter is NOT in the lead yet.
> - Do not raise the limit later to make something work.
> - In all tests: never go below 8.0 V, except where a line tells you to go down slowly. After a short break at a lower voltage a board can stay off.
> - Never join pins of `U23` with a probe or a wire.

- [ ] Switch the EEG supply off.
- [ ] Join its two leads.
- [ ] Switch its output on.
- [ ] Set the current limit to 100 mA.
- [ ] Separate the leads.
- [ ] Set 8.5 V.
- [ ] Clip a 330 ohm resistor across the output of the supply.
- [ ] Measure across the resistor, red probe on plus: 8.5 V, no minus sign.
- [ ] Turn the voltage to 0 V.
- [ ] Switch its output off.
- [ ] Take the resistor off.
- [ ] Stand the board on its four spacers on the mat.
- [ ] Look under the board: nothing metallic.
- [ ] Push the shunt onto `SW1`.
- [ ] Push the EEG lead into `J12`.
- [ ] Plug the red plug into plus, the black plug into minus.

**Look**

- [ ] The display shows 0 V and a limit of 100 mA.
- [ ] All readings of stage 1 are GOOD in your record.

<a id="base-A2-02"></a>

### 9. Base: first power, slowly up and down

**BASE** · `base-A2-02` · about 20 min · measuring table

It shows that `U23` switches at the right voltage.

> [!CAUTION]
> **Stop. First this:** No power before all readings 1.1 and 1.5 of this board are GOOD.
>
> These steps must be done and good: [Base: set the supply before you connect it](#base-A2-01).

> [!IMPORTANT]
> **Power on:** EEG 0 V to 8.5 V, limit 100 mA. **Off:** EEG.

<img src="pictures/base-A2-02.webp" width="700" alt="Base, top side, marked: SW1, TP20, TP1, picture 1 of 2">
<img src="pictures/base-A2-02-2.webp" width="700" alt="Base, top side, marked: SW1, TP20, TP1, picture 2 of 2">

> [!WARNING]
> - At its limit for more than one second, or a part gets warm: switch the EEG supply off at once.
> - `TP5` goes above 5.25 V: switch the EEG supply off at once.
> - If `TP20` comes on near 4.3 V: stop. `R155` and `R156` are exchanged, or pins 3 and 4 of `U23` are bridged.
> - Read probe 1 at the moment of the jump, not the display of the supply.

- [ ] Clip both probe grounds to `TP1`.
- [ ] Take the sleeve off the wire of `SW1`.
- [ ] Put probe 1 on the wire of `SW1` pin 2.
- [ ] Put probe 2 on the hook of `TP20`.
- [ ] Put the multimeter on `TP5`, black on `TP1`.
- [ ] Switch the output on. It still shows 0 V.
- [ ] Raise the voltage slowly, about 0.5 V per second, up to 8.5 V.
- [ ] Note the voltage at which `TP20` jumps up.
- [ ] Lower the voltage slowly.
- [ ] Note the voltage at which `TP20` falls.

**Readings**

Scope, DC coupling.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-A2-on` | SW1.2 | TP1 | 6.35 V | 6.88 V | |
| `base-A2-off` | SW1.2 | TP1 | 5.45 V | 6.00 V | |

<details><summary>Where to hold the probes: 2 pictures</summary>

`base-A2-on`, `base-A2-off`<br><img src="pictures/reading-base-1.5-05.webp" width="460" alt="base-A2-on, base-A2-off: red on SW1.2, black on TP1">

`base-A2-on`, `base-A2-off`<br><img src="pictures/reading-base-1.5-05-2.webp" width="460" alt="base-A2-on, base-A2-off: red on SW1.2, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-A2-on`: U23 switches on at the right voltage.
  - **Too low:** Supply off. Near 4.3 V: R155 and R156 are swapped, or pins 3 and 4 of U23 are bridged. Stop.
  - **Too high:** Supply off. Measure R155 and R156 again.
- `base-A2-off`: U23 switches off at the right voltage.
  - **Too low:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.
  - **Too high:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.

</details>

**If it is not right**

- The supply is at its limit: switch off. Take the readings 1.5 again.
- `TP20` never comes: is the shunt on `SW1`?

<a id="base-A2-03"></a>

### 10. Base: the voltages at 8.5 V and 9.0 V

**BASE** · `base-A2-03` · about 20 min · measuring table

Now you see for the first time that the 5 V and the 3.3 V are right.

These steps must be done and good: [Base: first power, slowly up and down](#base-A2-02).

> [!IMPORTANT]
> **Power on:** EEG 8.5 V to 9.0 V, limit 100 mA. **Off:** EEG.

<img src="pictures/base-A2-03.webp" width="700" alt="Base, top side, marked: TP5, TP6, TP20">

> [!WARNING]
> - At its limit for more than one second, or a part gets warm: switch the EEG supply off at once.
> - Measure `SW1` against `TP20` with the multimeter. No ground clip of the scope goes to `TP20`: that is a short.
> - No probe on `C119` here. It would falsify the drop at `U23`.
> - Never go above 9.0 V.

- [ ] Raise the voltage to 8.5 V.
- [ ] Take the first four readings.
- [ ] Raise the voltage to 9.0 V.
- [ ] Take the last reading.
- [ ] Go back to 8.5 V.
- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.

**Readings**

Meter: voltage, DC. Read the current.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-A2-tp5` | TP5 | TP1 | 4.890 V | 5.110 V | |
| `base-A2-tp6` | TP6 | TP1 | 3.224 V | 3.376 V | |
| `base-A2-drop-85` | SW1.2 | TP20 | no lower limit | 0.10 V | |
| `base-A2-current` | ammeter of the supply |  | about 27 mA |  | |
| `base-A2-drop-90` | SW1.2 | TP20 | no lower limit | 0.10 V | |

<details><summary>Where to hold the probes: 3 pictures</summary>

`base-A2-tp5`<br><img src="pictures/reading-base-1.5-06.webp" width="460" alt="base-A2-tp5: red on TP5, black on TP1">

`base-A2-tp6`<br><img src="pictures/reading-base-1.5-07.webp" width="460" alt="base-A2-tp6: red on TP6, black on TP1">

`base-A2-drop-85`, `base-A2-drop-90`<br><img src="pictures/reading-base-A2-drop-85.webp" width="460" alt="base-A2-drop-85, base-A2-drop-90: red on SW1.2, black on TP20">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-A2-tp5`: The 5 V supply is right.
  - **Too low:** Stop. EEG supply off. Write the reading down. Find the cause before you go on. Look at U2, C20 and the marking 1XGF.
  - **Too high:** Stop. EEG supply off. Write the reading down. Find the cause before you go on. Is U2 marked 1XGF?
- `base-A2-tp6`: The 3.3 V supply is right.
  - **Too low:** Stop. EEG supply off. Write the reading down. Find the cause before you go on. Look at U3, C22 and the marking 1XHF.
  - **Too high:** Stop. EEG supply off. Write the reading down. Find the cause before you go on. U2 and U3 can be exchanged. U3 is marked 1XHF.
- `base-A2-drop-85`: U23 lets the supply through at 8.5 V.
  - **Too high:** Stop. EEG supply off. Write the reading down. Find the cause before you go on. U23 is not fully on. Is a probe on C119? Then look at C119, R166 and U23.
- `base-A2-current`: Nothing draws too much.
  - **Too high:** Supply off if a part gets warm or the current reaches the limit.
- `base-A2-drop-90`: U23 lets the supply through at 9.0 V.
  - **Too high:** Stop. EEG supply off. Write the reading down. Find the cause before you go on. U23 is not fully on. Is a probe on C119? Then look at C119, R166 and U23.

</details>

**If it is not right**

- 5 V or 3.3 V wrong: switch off. Are `U2` and `U3` exchanged?
- Too much current: switch off. Feel which part was warm.

<a id="base-A3-01"></a>

### 11. Base: put the interrupter into the plus lead

**BASE** · `base-A3-01` · about 15 min · measuring table

From now on the module switches the plus lead.

These steps must be done and good: [Base: the voltages at 8.5 V and 9.0 V](#base-A2-03), [Test the interrupter on a resistor](#test-a-06).

> [!IMPORTANT]
> **Power on:** EEG 8.5 V, limit 100 mA. **Off:** EEG.

<img src="pictures/base-A3-01.webp" width="700" alt="Supply, interrupter, board, module and scope with the single ground point TP1.">

> [!WARNING]
> - All grounds go to ONE pin of the board: `TP1`. That is the clips of all probes, also of the one at `EXT TRIG`, and the GND wire of the pulse source.
> - The GND wire goes to `TP1`, not to the interrupter.
> - The clips BOARD + and BOARD - lie apart. Fix them to the mat with tape, so that they can never touch.
> - USB and the window first, then the EEG supply. EEG supply off first, then the window.

- [ ] Make sure that the EEG supply is off.
- [ ] Plug the supply into PLUS IN and MINUS of the interrupter.
- [ ] Clip BOARD + to the metal of the red plug of the supply lead of `J12`.
- [ ] Clip BOARD - to the metal of the black plug.
- [ ] Connect the GPIO4 wire to PULSE.
- [ ] Clip the GND wire of the module to `TP1`.
- [ ] Open the window of the pulse source: way A `PULSE SOURCE WINDOW.bat`, way B the terminal.
- [ ] Type `STATUS`.
- [ ] Switch the EEG supply on, 8.5 V.
- [ ] Read `TP5` once more.

**Look**

- [ ] `STATUS` answers `OK`.
- [ ] `TP5` is between 4.890 and 5.110 V, as before.

**If it is not right**

- No voltage: with no pulse the supply must be on. Look at GPIO4 and GND.

<a id="base-A3-02"></a>

### 12. Base: the ramp

**BASE** · `base-A3-02` · about 20 min · measuring table

The supply must rise slowly and without a step. This is the work of `C119`.

These steps must be done and good: [Base: put the interrupter into the plus lead](#base-A3-01).

> [!IMPORTANT]
> **Power on:** EEG 8.5 V, limit 100 mA. **Off:** EEG.

<img src="pictures/base-A3-02.webp" width="700" alt="Base, top side, marked: SW1, TP20, picture 1 of 2">
<img src="pictures/base-A3-02-2.webp" width="700" alt="Base, top side, marked: SW1, TP20, picture 2 of 2">

> [!WARNING]
> - While RESET is held, the supply is off. That is wanted.
> - After RESET the window of the pulse source may lose the module. Take your readings first. Then connect again: way A, press Enter in the window. Way B, open the terminal again. That can start one more ramp.
> - Press SINGLE only while you hold RESET. Earlier, the switching off could use up the one picture.
> - The trigger point is the small mark at the top edge of the picture. What lies right of it came after the trigger.
> - A new time base can push the trigger point out of the picture. So the lines name its place every time.
> - The limit of the rise time depends on the level of `TP20`. The table of the readings has a line for each level.

- [ ] Leave probe 1 on the wire of `SW1` pin 2. It shows the moment at which the supply arrives.
- [ ] Leave probe 2 on the hook of `TP20`.
- [ ] Set 2 V per division for both probes, both zero lines at the bottom edge.
- [ ] Set 50 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Trigger on probe 1, rising edge, 4 V, single shot.
- [ ] Hold the RESET button of the module for 10 s.
- [ ] Press SINGLE on the scope while you hold it.
- [ ] Let RESET go.
- [ ] Read the level that `TP20` reaches.
- [ ] Read the time from 10 % to 90 % of this level.
- [ ] Set 5 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Hold the RESET button of the module for 10 s again.
- [ ] Press SINGLE on the scope while you hold it.
- [ ] Let RESET go.
- [ ] Read the time from the edge of probe 1 to the start of `TP20`. This is the wait.

**Look**

- [ ] `TP20` rises in one smooth line, without a step.

**Readings**

Meter: voltage, DC. Read the time.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-A3-level` | TP20<br><sub>Scope, DC coupling.</sub> | TP1 | write it down |  | |
| `base-A3-rise` | TP20 | TP1 | see the lines below | see the lines below | |
| `base-A3-wait` | TP20 | TP1 | 18 ms | 32 ms | |

`base-A3-rise` depends on the level. Take the line whose level is nearest to yours.

| Level | Good from | Good to |
| --- | --- | --- |
| 7.6 V | 58 ms | 131 ms |
| 8 V | 62 ms | 145 ms |
| 8.4 V | 67 ms | 160 ms |
| 9 V | 74 ms | 188 ms |

<details><summary>Where to hold the probes: 1 picture</summary>

`base-A3-level`, `base-A3-rise`, `base-A3-wait`<br><img src="pictures/reading-base-1.5-08.webp" width="460" alt="base-A3-level, base-A3-rise, base-A3-wait: red on TP20, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-A3-level`: The level tells which rise time is right.
- `base-A3-rise`: C119 is right. The supply rises slowly.
  - **Too low:** Stop. A few ms: C119 is missing. About 10 ms: C119 and C120 are swapped.
  - **Too high:** Stop. About 220 ms: 100 nF in the place of C119. About 480 ms: 220 nF.
- `base-A3-wait`: U23 waits before it switches on.
  - **Too low:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.
  - **Too high:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.

</details>

**If it is not right**

- A few ms: `C119` is missing.
- About 10 ms: `C119` and `C120` are exchanged.
- About 220 ms: 100 nF instead of 47 nF. About 480 ms: 220 nF.
- Stop in all these cases. Correct it, then start again at the readings 1.1.

<a id="base-A3-03"></a>

### 13. Base: the fault pin of U23

**BASE** · `base-A3-03` · about 20 min · measuring table

It shows that `C120` is there and works.

These steps must be done and good: [Base: the ramp](#base-A3-02).

> [!IMPORTANT]
> **Power on:** EEG 8.5 V, limit 100 mA. **Off:** EEG.

<img src="pictures/base-A3-03.webp" width="700" alt="Base, top side, marked: R157, TP20, SW1, picture 1 of 2">
<img src="pictures/base-A3-03-2.webp" width="700" alt="Base, top side, marked: R157, TP20, SW1, picture 2 of 2">

> [!WARNING]
> - Time counts from the moment the supply arrives. That is the edge of probe 2 in the first picture.
> - After RESET the window says that the module is gone. Take your readings first, then press Enter in the window: it connects again. That can start one more ramp.
> - Press SINGLE only while you hold RESET. Earlier, the switching off could use up the one picture.
> - No jump in the first picture: look for it in the second one before you write down a fault.
> - The jump may also come together with the start of `TP20`, after 18 to 32 ms. That is allowed. Write it down and go on: Test A4 decides.

- [ ] Put probe 1 on the hook of `R157`.
- [ ] Put probe 2 on the wire of `SW1` pin 2.
- [ ] Set 0.5 V per division for probe 1 and 2 V for probe 2, both zero lines at the bottom edge.
- [ ] Set 20 us per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Trigger on probe 2, rising edge, 4 V, single shot.
- [ ] Hold the RESET button of the module for 10 s.
- [ ] Press SINGLE on the scope while you hold it.
- [ ] Let RESET go.
- [ ] Read the time from the edge of probe 2 to the jump at `R157`.
- [ ] Save the picture.
- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Put probe 2 on the hook of `TP20`.
- [ ] Put sleeve on the wire of `SW1` again.
- [ ] Switch the EEG supply on.
- [ ] Set 5 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Trigger on probe 1, rising edge, 1 V, single shot.
- [ ] Hold the RESET button of the module for 10 s again.
- [ ] Press SINGLE on the scope while you hold it.
- [ ] Let RESET go.
- [ ] Look: does `R157` jump once only? When does `TP20` start?
- [ ] Save this picture, too.

**Look**

- [ ] It jumps up once, to 1.8 to 2.0 V.

**Readings**

Read the time.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-A3-jump` | R157.1 | TP1 | write it down |  | |

| Check | Do this | It must be so | Yes or no |
| --- | --- | --- | --- |
| `base-A3-jump-ok` | R157.1: TP1 | the jump comes after 65 to 130 us, or together with the start of TP20 after 18 to 32 ms | |

<details><summary>Where to hold the probes: 2 pictures</summary>

`base-A3-jump`, `base-A3-jump-ok`<br><img src="pictures/reading-base-A3-jump.webp" width="460" alt="base-A3-jump, base-A3-jump-ok: red on R157.1, black on TP1">

`base-A3-jump`, `base-A3-jump-ok`<br><img src="pictures/reading-base-A3-jump-2.webp" width="460" alt="base-A3-jump, base-A3-jump-ok: red on R157.1, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-A3-jump`: The moment at which the fault pin of U23 lets go.
- `base-A3-jump-ok`: C120 is there and U23 behaves as planned.
  - **No:** Stop. Before 50 us: C120 is missing or open. After 0.3 to 15 ms: C120 is too big. Later than 1 ms after TP20 has started, or never: ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

</details>

**If it is not right**

- Before 50 us: `C120` is missing or open. Stop.
- After 0.3 to 15 ms: `C120` is too big. Stop.
- Later than 1 ms after the start of `TP20`, or never: stop and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

<a id="base-A3-04"></a>

### 14. Base: the 5 V against the 3.3 V

**BASE** · `base-A3-04` · about 20 min · measuring table

Both must come up together. `U1` allows only a small difference the wrong way round.

These steps must be done and good: [Base: the fault pin of U23](#base-A3-03).

> [!IMPORTANT]
> **Power on:** EEG 8.5 V, limit 100 mA. **Off:** EEG.

<img src="pictures/base-A3-04.webp" width="700" alt="Base, top side, marked: TP5, TP6">

> [!WARNING]
> - The dangerous difference is the one with a minus sign: `TP6` is up and `TP5` still down.
> - -2.3 V is possible, if `U2` wakes up late and `U3` early. Below -2.1 V is a STOP, also then: find the cause.
> - The trigger is `TP5` itself. `TP6` is up before it, so its peak lies LEFT of the trigger point.
> - After RESET the window says that the module is gone. Take your readings first, then press Enter in the window: it connects again. That can start one more ramp.
> - Press SINGLE only while you hold RESET. Earlier, the switching off could use up the one picture.
> - Read a peak like this: quiet level from the meter, plus the height of the peak on the scope. Add the errors of both and half of the noise band.
> - DC coupling, 0.1 V per division, the quiet line in the middle. AC coupling gives wrong peaks.

- [ ] Put probe 1 on the hook of `TP5`.
- [ ] Put probe 2 on the hook of `TP6`.
- [ ] Set 1 V per division for both probes, both zero lines at the bottom edge.
- [ ] Let the scope subtract: `TP5` minus `TP6`.
- [ ] Set 1 V per division for the difference, its zero in the middle.
- [ ] Set 50 ms per division.
- [ ] Put the trigger point in the middle of the picture.
- [ ] Trigger on probe 1, rising edge, 1 V, single shot.
- [ ] Hold the RESET button of the module for 10 s.
- [ ] Press SINGLE on the scope while you hold it.
- [ ] Let RESET go.
- [ ] Read the lowest value of the difference, with its minus sign.
- [ ] Read the highest value of the difference.
- [ ] Hide the line of the difference.
- [ ] Set 0.1 V per division for both probes, trigger mode AUTO.
- [ ] Move both lines until their quiet levels lie in the middle of the picture.
- [ ] Set 20 ms per division.
- [ ] Put the trigger point in the middle of the picture.
- [ ] Set peak detect and the memory of your scope check.
- [ ] Trigger on probe 1, rising edge, 4.7 V, single shot.
- [ ] Hold the RESET button of the module for 10 s again.
- [ ] Press SINGLE on the scope while you hold it.
- [ ] Let RESET go.
- [ ] Read both peaks.

**Readings**

Meter: voltage, DC.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-A3-diff-low` | TP5 minus TP6<br><sub>Scope, two probes: probe 1 on the first point, probe 2 on the second. Both ground clips on TP1. The scope subtracts. The LOWEST value, with its minus sign.</sub> | TP1 | -2.1 V | 0.1 V | |
| `base-A3-diff-high` | TP5 minus TP6<br><sub>Scope, two probes: probe 1 on the first point, probe 2 on the second. Both ground clips on TP1. The scope subtracts. The HIGHEST value.</sub> | TP1 | no lower limit | 3.6 V | |
| `base-A3-peak5` | TP5<br><sub>Meter and scope: the quiet level of the meter plus the height of the peak on the scope, plus the errors of both.</sub> | TP1 | 4.890 V | 5.25 V | |
| `base-A3-peak3` | TP6<br><sub>Meter and scope: the quiet level of the meter plus the height of the peak on the scope, plus the errors of both.</sub> | TP1 | 3.224 V | 3.60 V | |

<details><summary>Where to hold the probes: 3 pictures</summary>

`base-A3-diff-low`, `base-A3-diff-high`<br><img src="pictures/reading-base-A3-diff-low.webp" width="460" alt="base-A3-diff-low, base-A3-diff-high: red on TP5 minus TP6, black on TP1">

`base-A3-peak5`<br><img src="pictures/reading-base-1.5-06.webp" width="460" alt="base-A3-peak5: red on TP5, black on TP1">

`base-A3-peak3`<br><img src="pictures/reading-base-1.5-07.webp" width="460" alt="base-A3-peak3: red on TP6, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-A3-diff-low`: TP6 never comes too early for U1.
  - **Too low:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.
  - **Too high:** The lowest value is 0 or below 0. Did you forget the minus sign, or did you read the highest value?
- `base-A3-diff-high`: TP5 never comes too early for U1.
  - **Too high:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.
- `base-A3-peak5`: The 5 V supply does not jump too high.
  - **Too low:** This is less than the quiet level. Did you type only the height of the peak? Add the quiet level of the meter.
  - **Too high:** Stop. No U1 on this board. Save the picture and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).
- `base-A3-peak3`: The 3.3 V supply does not jump too high.
  - **Too low:** This is less than the quiet level. Did you type only the height of the peak? Add the quiet level of the meter.
  - **Too high:** Stop. No U1 on this board. Save the picture and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

</details>

**If it is not right**

- Below -2.1 V: stop. Save the picture and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).
- A peak above a limit: stop. No `U1` on this board.
- No picture: is the trigger on probe 1, and did you press SINGLE?

<a id="base-A4-01"></a>

### 15. Base: how fast U23 switches off

**BASE** · `base-A4-01` · about 15 min · measuring table

This is the start of gate F-01, the test that protects `U1`.

These steps must be done and good: [Base: the 5 V against the 3.3 V](#base-A3-04), [Can the scope see a short peak?](#test-a-05).

> [!IMPORTANT]
> **Power on:** EEG 8.5 V, limit 100 mA. **Off:** EEG.

<img src="pictures/base-A4-01.webp" width="700" alt="Base, top side, marked: C119, R157, picture 1 of 2">
<img src="pictures/base-A4-01-2.webp" width="700" alt="Base, top side, marked: C119, R157, picture 2 of 2">

> [!WARNING]
> - The scope check of this morning must be GOOD. Otherwise do not start.
> - **Only this step of Test A4 uses SINGLE.** Some ms after the sharp step `R157` falls a second time, slowly. In mode NORMAL that would draw over your picture.
> - The step at `R157` goes from about 1.3 V to below 0.3 V.
> - `C119` falls BEFORE the step. So the trigger point stays in the middle here.
> - The probe lowers the level of `C119` to about 1.7 to 2.4 V. That is normal.
> - How fast `C119` falls only helps to find a cause. A fast fall is no pass, a slow one is no failure.

- [ ] Put probe 1 on the hook of `C119`.
- [ ] Put probe 2 on the hook of `R157`.
- [ ] Set 0.5 V per division for both probes, both zero lines at the bottom edge.
- [ ] Trigger on the falling edge of probe 2, level 0.8 V, single picture.
- [ ] Set 2 us per division.
- [ ] Put the trigger point in the middle of the picture.
- [ ] Press SINGLE on the scope.
- [ ] Type `REPEAT 20000 3`.
- [ ] Read the time from the start of the fall of `C119` to the sharp step at `R157`.
- [ ] Write down how fast `C119` falls.
- [ ] Do it twice more: SINGLE first, then the command. The longest time counts.

**Look**

- [ ] The picture shows a sharp step at `R157`, within one division.

**Readings**

Read the time.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-A4-1` | R157.1 against C119.1 | TP1 | no lower limit | 3 us | |

<details><summary>Where to hold the probes: 2 pictures</summary>

`base-A4-1`<br><img src="pictures/reading-base-A4-1.webp" width="460" alt="base-A4-1: red on R157.1 against C119.1, black on TP1">

`base-A4-1`<br><img src="pictures/reading-base-A4-1-2.webp" width="460" alt="base-A4-1: red on R157.1 against C119.1, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-A4-1`: U23 stays off long enough.
  - **Too high:** Stop. Look at C120 first: 4.7 nF, across R157, both joints good.

</details>

**If it is not right**

- Two flat lines and no step: the scope drew the slow second fall. Press SINGLE, then type the command again.
- More than 3 us: stop. Look at `C120` first: 4.7 nF, across `R157`, both joints good. If it is right, stop and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

<a id="base-A4-02"></a>

### 16. Base: find t0 at three voltages

**BASE** · `base-A4-02` · about 20 min · measuring table

t0 is the moment at which `U23` gives up. The dangerous off times are close to it.

These steps must be done and good: [Base: how fast U23 switches off](#base-A4-01).

> [!IMPORTANT]
> **Power on:** EEG 8.0 V to 9.0 V, limit 100 mA. **Off:** EEG. The lines of this step also use 8.5 V. The current limit stays.

<img src="pictures/base-A4-02.webp" width="700" alt="Base, top side, marked: R157, picture 1 of 2">
<img src="pictures/base-A4-02-2.webp" width="700" alt="Base, top side, marked: R157, picture 2 of 2">

> [!WARNING]
> - **From this step on the trigger mode is NORMAL in all of Test A4.** In SINGLE the scope draws only the first of many shots, and a bad board looks good.
> - Take the level for `EXT TRIG` that you found in the step "Try the input EXT TRIG".
> - Without `EXT TRIG`: move probe 1 from `C119` to the pulse line.
> - Read t0 carefully. The next sweeps look only 20 us to each side of it.
> - Below 70 us is not expected: stop and look for the cause.

- [ ] Connect the pulse line to `EXT TRIG` of the scope, with the third probe or the BNC cable.
- [ ] Clip its ground to `TP1`, never to another place.
- [ ] Trigger on the falling edge of the pulse, level 1.5 V, mode NORMAL.
- [ ] Set 200 us per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Set the EEG supply to 8.0 V.
- [ ] Type `REPEAT 20000 3`.
- [ ] Read the time from the trigger to the sharp step at `R157`, with the cursors, to 5 us. This is t0.
- [ ] Do the same at 8.5 V.
- [ ] Do the same at 9.0 V.

**Readings**

Read the time.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-A4-t0-80` | R157.1 | TP1 | 70 us | 1.8 ms | |
| `base-A4-t0-85` | R157.1 | TP1 | 70 us | 1.8 ms | |
| `base-A4-t0-90` | R157.1 | TP1 | 70 us | 1.8 ms | |

<details><summary>Where to hold the probes: 2 pictures</summary>

`base-A4-t0-80`, `base-A4-t0-85`, `base-A4-t0-90`<br><img src="pictures/reading-base-A3-jump.webp" width="460" alt="base-A4-t0-80, base-A4-t0-85, base-A4-t0-90: red on R157.1, black on TP1">

`base-A4-t0-80`, `base-A4-t0-85`, `base-A4-t0-90`<br><img src="pictures/reading-base-A3-jump-2.webp" width="460" alt="base-A4-t0-80, base-A4-t0-85, base-A4-t0-90: red on R157.1, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-A4-t0-80`: t0 at 8.0 V without load.
  - **Too low:** Stop. EEG supply off. Less than 70 us is not expected, and the pulse source does not take it. Look for the cause.
  - **Too high:** You cannot see so much in this picture. Look at the 200 us per division and at the trigger. Measure again. If it stays: stop and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).
- `base-A4-t0-85`: t0 at 8.5 V without load.
  - **Too low:** Stop. EEG supply off. Less than 70 us is not expected, and the pulse source does not take it. Look for the cause.
  - **Too high:** You cannot see so much in this picture. Look at the 200 us per division and at the trigger. Measure again. If it stays: stop and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).
- `base-A4-t0-90`: t0 at 9.0 V without load.
  - **Too low:** Stop. EEG supply off. Less than 70 us is not expected, and the pulse source does not take it. Look for the cause.
  - **Too high:** You cannot see so much in this picture. Look at the 200 us per division and at the trigger. Measure again. If it stays: stop and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

</details>

**If it is not right**

- No step at all: look at the connection of PULSE and the off time.

<a id="base-A4-03"></a>

### 17. Base: the hold time at three voltages

**BASE** · `base-A4-03` · about 40 min · measuring table

`U23` must stay off until `C119` is nearly empty. Only then the next start is soft.

These steps must be done and good: [Base: find t0 at three voltages](#base-A4-02).

> [!IMPORTANT]
> **Power on:** EEG 8.0 V to 9.0 V, limit 100 mA. **Off:** EEG. The lines of this step also use 8.5 V. The current limit stays.

<img src="pictures/base-A4-01.webp" width="700" alt="Base, top side, marked: C119, R157, picture 1 of 2">
<img src="pictures/base-A4-01-2.webp" width="700" alt="Base, top side, marked: C119, R157, picture 2 of 2">

> [!WARNING]
> - The time grows along the sweep. That is normal.
> - Each time `U23` switches off, `R157` falls below 0.3 V within 3 us.
> - If the shortest and the longest are both inside the limits, type the one nearer to a limit.
> - It switches off only in a part of the 108 shots. The others draw nothing.
> - About 600 us or more means that 47 nF sits in the place of `C120`.

- [ ] Put probe 1 back on `C119`.
- [ ] Trigger on the falling edge of `R157` again, level 0.8 V, mode NORMAL, infinite persistence.
- [ ] Set 20 us per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Set 8.0 V.
- [ ] Type `T0` and your number for 8.0 V in microseconds, for example `T0 412.5`.
- [ ] Type `HOLD`. It makes 108 shots, one per second.
- [ ] Read the shortest and the longest time that `R157` stays below 1.30 V.
- [ ] Read `C119` at the moment when `R157` passes 1.30 V again.
- [ ] Save the picture.
- [ ] Clear the screen.
- [ ] Do the same at 8.5 V with its own t0.
- [ ] Do the same at 9.0 V with its own t0.

**Readings**

Read the time. Meter: voltage, DC.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-A4-hold-80` | R157.1 | TP1 | 40 us | 110 us | |
| `base-A4-c119-80` | C119.1<br><sub>Scope, DC coupling.</sub> | TP1 | no lower limit | less than 0.5 V | |
| `base-A4-hold-85` | R157.1 | TP1 | 40 us | 110 us | |
| `base-A4-c119-85` | C119.1<br><sub>Scope, DC coupling.</sub> | TP1 | no lower limit | less than 0.5 V | |
| `base-A4-hold-90` | R157.1 | TP1 | 40 us | 110 us | |
| `base-A4-c119-90` | C119.1<br><sub>Scope, DC coupling.</sub> | TP1 | no lower limit | less than 0.5 V | |

<details><summary>Where to hold the probes: 4 pictures</summary>

`base-A4-hold-80`, `base-A4-hold-85`, `base-A4-hold-90`<br><img src="pictures/reading-base-A3-jump.webp" width="460" alt="base-A4-hold-80, base-A4-hold-85, base-A4-hold-90: red on R157.1, black on TP1">

`base-A4-hold-80`, `base-A4-hold-85`, `base-A4-hold-90`<br><img src="pictures/reading-base-A3-jump-2.webp" width="460" alt="base-A4-hold-80, base-A4-hold-85, base-A4-hold-90: red on R157.1, black on TP1">

`base-A4-c119-80`, `base-A4-c119-85`, `base-A4-c119-90`<br><img src="pictures/reading-base-A4-c119-80.webp" width="460" alt="base-A4-c119-80, base-A4-c119-85, base-A4-c119-90: red on C119.1, black on TP1">

`base-A4-c119-80`, `base-A4-c119-85`, `base-A4-c119-90`<br><img src="pictures/reading-base-A4-c119-80-2.webp" width="460" alt="base-A4-c119-80, base-A4-c119-85, base-A4-c119-90: red on C119.1, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-A4-hold-80`: U23 stays off long enough at 8.0 V.
  - **Too low:** Stop. Look at C120 first: 4.7 nF, across R157, both joints good.
  - **Too high:** Stop. About 600 us or more: 47 nF sits in the place of C120.
- `base-A4-c119-80`: C119 is empty before U23 starts again at 8.0 V.
  - **Too high:** Stop. Look at C120 first: 4.7 nF, across R157, both joints good.
- `base-A4-hold-85`: U23 stays off long enough at 8.5 V.
  - **Too low:** Stop. Look at C120 first: 4.7 nF, across R157, both joints good.
  - **Too high:** Stop. About 600 us or more: 47 nF sits in the place of C120.
- `base-A4-c119-85`: C119 is empty before U23 starts again at 8.5 V.
  - **Too high:** Stop. Look at C120 first: 4.7 nF, across R157, both joints good.
- `base-A4-hold-90`: U23 stays off long enough at 9.0 V.
  - **Too low:** Stop. Look at C120 first: 4.7 nF, across R157, both joints good.
  - **Too high:** Stop. About 600 us or more: 47 nF sits in the place of C120.
- `base-A4-c119-90`: C119 is empty before U23 starts again at 9.0 V.
  - **Too high:** Stop. Look at C120 first: 4.7 nF, across R157, both joints good.

</details>

**If it is not right**

- One STOP: look at `C120`. If it is right, stop and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues). Do not try other values.

<a id="base-A4-04"></a>

### 18. Base: take the probe off C119

**BASE** · `base-A4-04` · about 5 min · measuring table

The probe lowers the voltage at `C119`. It would hide the fault you are looking for.

These steps must be done and good: [Base: the hold time at three voltages](#base-A4-03).

<img src="pictures/base-A4-04.webp" width="700" alt="Base, top side, marked: C119, TP5, R157, picture 1 of 2">
<img src="pictures/base-A4-04-2.webp" width="700" alt="Base, top side, marked: C119, TP5, R157, picture 2 of 2">

> [!WARNING]
> - No probe touches `C119` in any later step.

- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Take the probe off `C119`.
- [ ] Bend its hook away from everything.
- [ ] Put probe 1 on `TP5`.
- [ ] Leave probe 2 on `R157`.
- [ ] Use the shortest ground leads you have.

**Look**

- [ ] `C119` is free. Say it aloud.

<a id="base-A4-04b"></a>

### 19. Base: t0 again, without load

**BASE** · `base-A4-04b` · about 15 min · measuring table

The probe on `C119` is gone, so t0 can be a little different now. The next three sweeps need the right number.

These steps must be done and good: [Base: take the probe off C119](#base-A4-04).

> [!IMPORTANT]
> **Power on:** EEG 8.0 V to 9.0 V, limit 100 mA. **Off:** EEG. The lines of this step also use 8.5 V. The current limit stays.

<img src="pictures/base-A4-04b.webp" width="700" alt="Base, top side, marked: R157, TP6, picture 1 of 2">
<img src="pictures/base-A4-02-2.webp" width="700" alt="Base, top side, marked: R157, TP6, picture 2 of 2">

> [!WARNING]
> - t0 is the time from the opening of the supply to the sharp step at `R157`.
> - Take the level for `EXT TRIG` that you found in the step "Try the input EXT TRIG".
> - Without `EXT TRIG`: put probe 1 on the pulse line for this step, and back on `TP5` when the supply is off at the end.
> - Look at both settings at the end: with 0.5 V per division you cannot see a peak.

- [ ] Look: probe 2 is on `R157`.
- [ ] Set 0.5 V per division for both probes, trigger mode AUTO, both zero lines at the bottom edge.
- [ ] Stop infinite persistence.
- [ ] Trigger on the pulse, falling edge, level 1.5 V, mode NORMAL.
- [ ] Set 200 us per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Set 8.0 V.
- [ ] Switch the EEG supply on.
- [ ] Type `REPEAT 20000 3`.
- [ ] Read t0 with the cursors, to 5 us.
- [ ] Do the same at 8.5 V.
- [ ] Do the same at 9.0 V.
- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Put probe 2 on `TP6`.
- [ ] Switch the EEG supply on.
- [ ] Set 0.1 V per division for both probes, trigger mode AUTO.
- [ ] Move both lines until their quiet levels lie in the middle of the picture.

**Look**

- [ ] Three new numbers stand in the notebook, with their voltages.
- [ ] Each one is close to the number of step A4-02.

**If it is not right**

- No step at all: look at the connection of PULSE and the off time.
- Below 70 us is not expected: stop and look for the cause.

<a id="base-A4-05"></a>

### 20. Base: all sweeps at 8.0 V, without load

**BASE** · `base-A4-05` · about 30 min · measuring table

The supply comes back at the worst possible moments. No peak may pass the limits of `U1`.

These steps must be done and good: [Base: t0 again, without load](#base-A4-04b).

> [!IMPORTANT]
> **Power on:** EEG 8.0 V, limit 100 mA. **Off:** EEG.

<img src="pictures/base-A3-04.webp" width="700" alt="Base, top side, marked: TP5, TP6">

> [!WARNING]
> - **On most scopes a new time base clears the picture.** So write the peaks down and save BEFORE each change. The highest of the four values counts. Type that one below.
> - Read a peak like this: quiet level from the meter, plus the height of the peak on the scope. Add the errors of both and half of the noise band.
> - DC coupling, 0.1 V per division, the quiet line in the middle. AC coupling gives wrong peaks.
> - With `SLOW` look 70 to 120 ms after the trigger. A slow peak there is allowed inside the limits: write down its height. `C120` cannot change it.
> - Take the level for `EXT TRIG` that you found in the step "Try the input EXT TRIG".
> - Without `EXT TRIG`: put probe 2 on the pulse, 1 V per division, zero line at the bottom edge, and trigger on it. Do the whole round for `TP5`. Then put probe 2 back on `TP6` and probe 1 on the pulse in the same way, and do the round again. It takes twice as long. **At the end probe 1 goes back on `TP5`.**
> - Each time a probe goes back on `TP5` or `TP6`: EEG supply on, mode AUTO, 0.1 V per division, quiet line in the middle. Then clear the screen and set mode NORMAL again.
> - Write down the longest real off time at which `U23` stayed on, and the shortest at which it switched off.

- [ ] Set 8.0 V.
- [ ] Trigger on the pulse, rising edge, level 1.5 V, mode NORMAL.
- [ ] Set infinite persistence and 1 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Set peak detect and the memory of your scope check.
- [ ] Type `T0` and your last number for 8.0 V in microseconds.
- [ ] Type `FINE UP`.
- [ ] Type `FINE DOWN`.
- [ ] Type `WIDE`.
- [ ] Write down peaks 1 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 20 ms per division and peak detect.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `SLOW`.
- [ ] Write down peaks 2 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 1 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `COARSE`.
- [ ] Wait until it says PAUSE.
- [ ] Write down peaks 3 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 20 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `NEXT`.
- [ ] Write down peaks 4 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.

**Look**

- [ ] The scope drew a new line with every `SHOT` in the window.
- [ ] After `FINE UP` there are two kinds of lines: some stay flat, some fall after a few ms.

**Readings**

Meter and scope: the quiet level of the meter plus the height of the peak on the scope, plus the errors of both.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-A4-peak5-80` | TP5 | TP1 | 4.890 V | 5.25 V | |
| `base-A4-peak3-80` | TP6 | TP1 | 3.224 V | 3.60 V | |

<details><summary>Where to hold the probes: 2 pictures</summary>

`base-A4-peak5-80`<br><img src="pictures/reading-base-1.5-06.webp" width="460" alt="base-A4-peak5-80: red on TP5, black on TP1">

`base-A4-peak3-80`<br><img src="pictures/reading-base-1.5-07.webp" width="460" alt="base-A4-peak3-80: red on TP6, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-A4-peak5-80`, `base-A4-peak3-80`: Highest peak of all sweeps at 8.0 V without load.
  - **Too low:** This is less than the quiet level. Did you type only the height of the peak? Add the quiet level of the meter.
  - **Too high:** Stop. No U1 on this board. Save the pictures and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

</details>

**If it is not right**

- Only one kind of line after `FINE UP`: your t0 is wrong. Measure it again.
- A peak above a limit: stop. NO `U1` on this board. Save the pictures and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).
- Do not change `C119`, `C120` or `R166` to make it pass. No other value is approved.
- The window says `ERR output fault`: switch the EEG supply off, press RESET, start this sweep again. It comes again: do not use this module.
- The window says `STOPPED`: a line was lost. Start this sweep again.
- `ERR set T0 first`: after a RESET it has forgotten the number. Type it again.

<a id="base-A4-06"></a>

### 21. Base: all sweeps at 8.5 V, without load

**BASE** · `base-A4-06` · about 30 min · measuring table

The supply comes back at the worst possible moments. No peak may pass the limits of `U1`.

These steps must be done and good: [Base: all sweeps at 8.0 V, without load](#base-A4-05).

> [!IMPORTANT]
> **Power on:** EEG 8.5 V, limit 100 mA. **Off:** EEG.

<img src="pictures/base-A3-04.webp" width="700" alt="Base, top side, marked: TP5, TP6">

> [!WARNING]
> - **On most scopes a new time base clears the picture.** So write the peaks down and save BEFORE each change. The highest of the four values counts. Type that one below.
> - Read a peak like this: quiet level from the meter, plus the height of the peak on the scope. Add the errors of both and half of the noise band.
> - DC coupling, 0.1 V per division, the quiet line in the middle. AC coupling gives wrong peaks.
> - With `SLOW` look 70 to 120 ms after the trigger. A slow peak there is allowed inside the limits: write down its height. `C120` cannot change it.
> - Take the level for `EXT TRIG` that you found in the step "Try the input EXT TRIG".
> - Without `EXT TRIG`: put probe 2 on the pulse, 1 V per division, zero line at the bottom edge, and trigger on it. Do the whole round for `TP5`. Then put probe 2 back on `TP6` and probe 1 on the pulse in the same way, and do the round again. It takes twice as long. **At the end probe 1 goes back on `TP5`.**
> - Each time a probe goes back on `TP5` or `TP6`: EEG supply on, mode AUTO, 0.1 V per division, quiet line in the middle. Then clear the screen and set mode NORMAL again.
> - Write down the longest real off time at which `U23` stayed on, and the shortest at which it switched off.

- [ ] Set 8.5 V.
- [ ] Trigger on the pulse, rising edge, level 1.5 V, mode NORMAL.
- [ ] Set infinite persistence and 1 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Set peak detect and the memory of your scope check.
- [ ] Type `T0` and your last number for 8.5 V in microseconds.
- [ ] Type `FINE UP`.
- [ ] Type `FINE DOWN`.
- [ ] Type `WIDE`.
- [ ] Write down peaks 1 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 20 ms per division and peak detect.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `SLOW`.
- [ ] Write down peaks 2 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 1 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `COARSE`.
- [ ] Wait until it says PAUSE.
- [ ] Write down peaks 3 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 20 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `NEXT`.
- [ ] Write down peaks 4 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.

**Look**

- [ ] The scope drew a new line with every `SHOT` in the window.
- [ ] After `FINE UP` there are two kinds of lines: some stay flat, some fall after a few ms.

**Readings**

Meter and scope: the quiet level of the meter plus the height of the peak on the scope, plus the errors of both.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-A4-peak5-85` | TP5 | TP1 | 4.890 V | 5.25 V | |
| `base-A4-peak3-85` | TP6 | TP1 | 3.224 V | 3.60 V | |

<details><summary>Where to hold the probes: 2 pictures</summary>

`base-A4-peak5-85`<br><img src="pictures/reading-base-1.5-06.webp" width="460" alt="base-A4-peak5-85: red on TP5, black on TP1">

`base-A4-peak3-85`<br><img src="pictures/reading-base-1.5-07.webp" width="460" alt="base-A4-peak3-85: red on TP6, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-A4-peak5-85`, `base-A4-peak3-85`: Highest peak of all sweeps at 8.5 V without load.
  - **Too low:** This is less than the quiet level. Did you type only the height of the peak? Add the quiet level of the meter.
  - **Too high:** Stop. No U1 on this board. Save the pictures and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

</details>

**If it is not right**

- Only one kind of line after `FINE UP`: your t0 is wrong. Measure it again.
- A peak above a limit: stop. NO `U1` on this board. Save the pictures and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).
- Do not change `C119`, `C120` or `R166` to make it pass. No other value is approved.
- The window says `ERR output fault`: switch the EEG supply off, press RESET, start this sweep again. It comes again: do not use this module.
- The window says `STOPPED`: a line was lost. Start this sweep again.
- `ERR set T0 first`: after a RESET it has forgotten the number. Type it again.

<a id="base-A4-07"></a>

### 22. Base: all sweeps at 9.0 V, without load

**BASE** · `base-A4-07` · about 30 min · measuring table

The supply comes back at the worst possible moments. No peak may pass the limits of `U1`.

These steps must be done and good: [Base: all sweeps at 8.5 V, without load](#base-A4-06).

> [!IMPORTANT]
> **Power on:** EEG 9.0 V, limit 100 mA. **Off:** EEG.

<img src="pictures/base-A3-04.webp" width="700" alt="Base, top side, marked: TP5, TP6">

> [!WARNING]
> - **On most scopes a new time base clears the picture.** So write the peaks down and save BEFORE each change. The highest of the four values counts. Type that one below.
> - Read a peak like this: quiet level from the meter, plus the height of the peak on the scope. Add the errors of both and half of the noise band.
> - DC coupling, 0.1 V per division, the quiet line in the middle. AC coupling gives wrong peaks.
> - With `SLOW` look 70 to 120 ms after the trigger. A slow peak there is allowed inside the limits: write down its height. `C120` cannot change it.
> - Take the level for `EXT TRIG` that you found in the step "Try the input EXT TRIG".
> - Without `EXT TRIG`: put probe 2 on the pulse, 1 V per division, zero line at the bottom edge, and trigger on it. Do the whole round for `TP5`. Then put probe 2 back on `TP6` and probe 1 on the pulse in the same way, and do the round again. It takes twice as long. **At the end probe 1 goes back on `TP5`.**
> - Each time a probe goes back on `TP5` or `TP6`: EEG supply on, mode AUTO, 0.1 V per division, quiet line in the middle. Then clear the screen and set mode NORMAL again.
> - Write down the longest real off time at which `U23` stayed on, and the shortest at which it switched off.

- [ ] Set 9.0 V.
- [ ] Trigger on the pulse, rising edge, level 1.5 V, mode NORMAL.
- [ ] Set infinite persistence and 1 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Set peak detect and the memory of your scope check.
- [ ] Type `T0` and your last number for 9.0 V in microseconds.
- [ ] Type `FINE UP`.
- [ ] Type `FINE DOWN`.
- [ ] Type `WIDE`.
- [ ] Write down peaks 1 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 20 ms per division and peak detect.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `SLOW`.
- [ ] Write down peaks 2 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 1 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `COARSE`.
- [ ] Wait until it says PAUSE.
- [ ] Write down peaks 3 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 20 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `NEXT`.
- [ ] Write down peaks 4 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.

**Look**

- [ ] The scope drew a new line with every `SHOT` in the window.
- [ ] After `FINE UP` there are two kinds of lines: some stay flat, some fall after a few ms.

**Readings**

Meter and scope: the quiet level of the meter plus the height of the peak on the scope, plus the errors of both.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-A4-peak5-90` | TP5 | TP1 | 4.890 V | 5.25 V | |
| `base-A4-peak3-90` | TP6 | TP1 | 3.224 V | 3.60 V | |

<details><summary>Where to hold the probes: 2 pictures</summary>

`base-A4-peak5-90`<br><img src="pictures/reading-base-1.5-06.webp" width="460" alt="base-A4-peak5-90: red on TP5, black on TP1">

`base-A4-peak3-90`<br><img src="pictures/reading-base-1.5-07.webp" width="460" alt="base-A4-peak3-90: red on TP6, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-A4-peak5-90`, `base-A4-peak3-90`: Highest peak of all sweeps at 9.0 V without load.
  - **Too low:** This is less than the quiet level. Did you type only the height of the peak? Add the quiet level of the meter.
  - **Too high:** Stop. No U1 on this board. Save the pictures and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

</details>

**If it is not right**

- Only one kind of line after `FINE UP`: your t0 is wrong. Measure it again.
- A peak above a limit: stop. NO `U1` on this board. Save the pictures and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).
- Do not change `C119`, `C120` or `R166` to make it pass. No other value is approved.
- The window says `ERR output fault`: switch the EEG supply off, press RESET, start this sweep again. It comes again: do not use this module.
- The window says `STOPPED`: a line was lost. Start this sweep again.
- `ERR set T0 first`: after a RESET it has forgotten the number. Type it again.

<a id="base-A4-07b"></a>

### 23. Base: t0 again, with load

**BASE** · `base-A4-07b` · about 15 min · measuring table

The load changes t0. The next three sweeps need the right number.

These steps must be done and good: [Base: all sweeps at 9.0 V, without load](#base-A4-07).

> [!IMPORTANT]
> **Power on:** EEG 8.0 V to 9.0 V, limit 100 mA. **Off:** EEG. The lines of this step also use 5 V and 8.5 V. The current limit stays.

<img src="pictures/base-A4-07b.webp" width="700" alt="Base, top side, marked: R157, TP6, TP5, picture 1 of 2">
<img src="pictures/base-A4-02-2.webp" width="700" alt="Base, top side, marked: R157, TP6, TP5, picture 2 of 2">

> [!WARNING]
> - t0 is the time from the opening of the supply to the sharp step at `R157`.
> - Take the level for `EXT TRIG` that you found in the step "Try the input EXT TRIG".
> - Without `EXT TRIG`: put probe 1 on the pulse line for this step, and back on `TP5` when the supply is off at the end.
> - Look at both settings at the end: with 0.5 V per division you cannot see a peak.

- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Clip the load `5 V`, 330 ohm, from `TP5` to `TP1`.
- [ ] Clip the load `3.3 V`, 680 ohm, from `TP6` to `TP1`.
- [ ] Put probe 2 on `R157`.
- [ ] Set 0.5 V per division for both probes, trigger mode AUTO, both zero lines at the bottom edge.
- [ ] Stop infinite persistence.
- [ ] Trigger on the pulse, falling edge, level 1.5 V, mode NORMAL.
- [ ] Set 200 us per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Set 8.0 V.
- [ ] Switch the EEG supply on.
- [ ] Type `REPEAT 20000 3`.
- [ ] Read t0 with the cursors, to 5 us.
- [ ] Do the same at 8.5 V.
- [ ] Do the same at 9.0 V.
- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Put probe 2 on `TP6`.
- [ ] Switch the EEG supply on.
- [ ] Set 0.1 V per division for both probes, trigger mode AUTO.
- [ ] Move both lines until their quiet levels lie in the middle of the picture.

**Readings**

Read the time.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-A4-t0-80L` | R157.1 | TP1 | 70 us | 1.8 ms | |
| `base-A4-t0-85L` | R157.1 | TP1 | 70 us | 1.8 ms | |
| `base-A4-t0-90L` | R157.1 | TP1 | 70 us | 1.8 ms | |

<details><summary>Where to hold the probes: 2 pictures</summary>

`base-A4-t0-80L`, `base-A4-t0-85L`, `base-A4-t0-90L`<br><img src="pictures/reading-base-A3-jump.webp" width="460" alt="base-A4-t0-80L, base-A4-t0-85L, base-A4-t0-90L: red on R157.1, black on TP1">

`base-A4-t0-80L`, `base-A4-t0-85L`, `base-A4-t0-90L`<br><img src="pictures/reading-base-A3-jump-2.webp" width="460" alt="base-A4-t0-80L, base-A4-t0-85L, base-A4-t0-90L: red on R157.1, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-A4-t0-80L`: t0 at 8.0 V with load.
  - **Too low:** Stop. EEG supply off. Less than 70 us is not expected, and the pulse source does not take it. Look for the cause.
  - **Too high:** You cannot see so much in this picture. Look at the 200 us per division and at the trigger. Measure again. If it stays: stop and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).
- `base-A4-t0-85L`: t0 at 8.5 V with load.
  - **Too low:** Stop. EEG supply off. Less than 70 us is not expected, and the pulse source does not take it. Look for the cause.
  - **Too high:** You cannot see so much in this picture. Look at the 200 us per division and at the trigger. Measure again. If it stays: stop and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).
- `base-A4-t0-90L`: t0 at 9.0 V with load.
  - **Too low:** Stop. EEG supply off. Less than 70 us is not expected, and the pulse source does not take it. Look for the cause.
  - **Too high:** You cannot see so much in this picture. Look at the 200 us per division and at the trigger. Measure again. If it stays: stop and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

</details>

**If it is not right**

- No step at all: look at the connection of PULSE and the off time.
- Below 70 us is not expected: stop and look for the cause.

<a id="base-A4-08"></a>

### 24. Base: all sweeps at 8.0 V, with load

**BASE** · `base-A4-08` · about 30 min · measuring table

The supply comes back at the worst possible moments. No peak may pass the limits of `U1`.

These steps must be done and good: [Base: t0 again, with load](#base-A4-07b).

> [!IMPORTANT]
> **Power on:** EEG 8.0 V, limit 100 mA. **Off:** EEG.

<img src="pictures/base-A3-04.webp" width="700" alt="Base, top side, marked: TP5, TP6">

> [!WARNING]
> - **On most scopes a new time base clears the picture.** So write the peaks down and save BEFORE each change. The highest of the four values counts. Type that one below.
> - Read a peak like this: quiet level from the meter, plus the height of the peak on the scope. Add the errors of both and half of the noise band.
> - DC coupling, 0.1 V per division, the quiet line in the middle. AC coupling gives wrong peaks.
> - With `SLOW` look 70 to 120 ms after the trigger. A slow peak there is allowed inside the limits: write down its height. `C120` cannot change it.
> - Take the level for `EXT TRIG` that you found in the step "Try the input EXT TRIG".
> - Without `EXT TRIG`: put probe 2 on the pulse, 1 V per division, zero line at the bottom edge, and trigger on it. Do the whole round for `TP5`. Then put probe 2 back on `TP6` and probe 1 on the pulse in the same way, and do the round again. It takes twice as long. **At the end probe 1 goes back on `TP5`.**
> - Each time a probe goes back on `TP5` or `TP6`: EEG supply on, mode AUTO, 0.1 V per division, quiet line in the middle. Then clear the screen and set mode NORMAL again.
> - Write down the longest real off time at which `U23` stayed on, and the shortest at which it switched off.

- [ ] Set 8.0 V.
- [ ] Trigger on the pulse, rising edge, level 1.5 V, mode NORMAL.
- [ ] Set infinite persistence and 1 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Set peak detect and the memory of your scope check.
- [ ] Type `T0` and your last number for 8.0 V in microseconds.
- [ ] Type `FINE UP`.
- [ ] Type `FINE DOWN`.
- [ ] Type `WIDE`.
- [ ] Write down peaks 1 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 20 ms per division and peak detect.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `SLOW`.
- [ ] Write down peaks 2 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 1 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `COARSE`.
- [ ] Wait until it says PAUSE.
- [ ] Write down peaks 3 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 20 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `NEXT`.
- [ ] Write down peaks 4 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.

**Look**

- [ ] The scope drew a new line with every `SHOT` in the window.
- [ ] After `FINE UP` there are two kinds of lines: some stay flat, some fall after a few ms.

**Readings**

Meter and scope: the quiet level of the meter plus the height of the peak on the scope, plus the errors of both.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-A4-peak5-80L` | TP5 | TP1 | 4.890 V | 5.25 V | |
| `base-A4-peak3-80L` | TP6 | TP1 | 3.224 V | 3.60 V | |

<details><summary>Where to hold the probes: 2 pictures</summary>

`base-A4-peak5-80L`<br><img src="pictures/reading-base-1.5-06.webp" width="460" alt="base-A4-peak5-80L: red on TP5, black on TP1">

`base-A4-peak3-80L`<br><img src="pictures/reading-base-1.5-07.webp" width="460" alt="base-A4-peak3-80L: red on TP6, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-A4-peak5-80L`, `base-A4-peak3-80L`: Highest peak of all sweeps at 8.0 V with load.
  - **Too low:** This is less than the quiet level. Did you type only the height of the peak? Add the quiet level of the meter.
  - **Too high:** Stop. No U1 on this board. Save the pictures and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

</details>

**If it is not right**

- Only one kind of line after `FINE UP`: your t0 is wrong. Measure it again.
- A peak above a limit: stop. NO `U1` on this board. Save the pictures and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).
- Do not change `C119`, `C120` or `R166` to make it pass. No other value is approved.
- The window says `ERR output fault`: switch the EEG supply off, press RESET, start this sweep again. It comes again: do not use this module.
- The window says `STOPPED`: a line was lost. Start this sweep again.
- `ERR set T0 first`: after a RESET it has forgotten the number. Type it again.

<a id="base-A4-09"></a>

### 25. Base: all sweeps at 8.5 V, with load

**BASE** · `base-A4-09` · about 30 min · measuring table

The supply comes back at the worst possible moments. No peak may pass the limits of `U1`.

These steps must be done and good: [Base: all sweeps at 8.0 V, with load](#base-A4-08).

> [!IMPORTANT]
> **Power on:** EEG 8.5 V, limit 100 mA. **Off:** EEG.

<img src="pictures/base-A3-04.webp" width="700" alt="Base, top side, marked: TP5, TP6">

> [!WARNING]
> - **On most scopes a new time base clears the picture.** So write the peaks down and save BEFORE each change. The highest of the four values counts. Type that one below.
> - Read a peak like this: quiet level from the meter, plus the height of the peak on the scope. Add the errors of both and half of the noise band.
> - DC coupling, 0.1 V per division, the quiet line in the middle. AC coupling gives wrong peaks.
> - With `SLOW` look 70 to 120 ms after the trigger. A slow peak there is allowed inside the limits: write down its height. `C120` cannot change it.
> - Take the level for `EXT TRIG` that you found in the step "Try the input EXT TRIG".
> - Without `EXT TRIG`: put probe 2 on the pulse, 1 V per division, zero line at the bottom edge, and trigger on it. Do the whole round for `TP5`. Then put probe 2 back on `TP6` and probe 1 on the pulse in the same way, and do the round again. It takes twice as long. **At the end probe 1 goes back on `TP5`.**
> - Each time a probe goes back on `TP5` or `TP6`: EEG supply on, mode AUTO, 0.1 V per division, quiet line in the middle. Then clear the screen and set mode NORMAL again.
> - Write down the longest real off time at which `U23` stayed on, and the shortest at which it switched off.

- [ ] Set 8.5 V.
- [ ] Trigger on the pulse, rising edge, level 1.5 V, mode NORMAL.
- [ ] Set infinite persistence and 1 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Set peak detect and the memory of your scope check.
- [ ] Type `T0` and your last number for 8.5 V in microseconds.
- [ ] Type `FINE UP`.
- [ ] Type `FINE DOWN`.
- [ ] Type `WIDE`.
- [ ] Write down peaks 1 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 20 ms per division and peak detect.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `SLOW`.
- [ ] Write down peaks 2 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 1 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `COARSE`.
- [ ] Wait until it says PAUSE.
- [ ] Write down peaks 3 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 20 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `NEXT`.
- [ ] Write down peaks 4 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.

**Look**

- [ ] The scope drew a new line with every `SHOT` in the window.
- [ ] After `FINE UP` there are two kinds of lines: some stay flat, some fall after a few ms.

**Readings**

Meter and scope: the quiet level of the meter plus the height of the peak on the scope, plus the errors of both.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-A4-peak5-85L` | TP5 | TP1 | 4.890 V | 5.25 V | |
| `base-A4-peak3-85L` | TP6 | TP1 | 3.224 V | 3.60 V | |

<details><summary>Where to hold the probes: 2 pictures</summary>

`base-A4-peak5-85L`<br><img src="pictures/reading-base-1.5-06.webp" width="460" alt="base-A4-peak5-85L: red on TP5, black on TP1">

`base-A4-peak3-85L`<br><img src="pictures/reading-base-1.5-07.webp" width="460" alt="base-A4-peak3-85L: red on TP6, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-A4-peak5-85L`, `base-A4-peak3-85L`: Highest peak of all sweeps at 8.5 V with load.
  - **Too low:** This is less than the quiet level. Did you type only the height of the peak? Add the quiet level of the meter.
  - **Too high:** Stop. No U1 on this board. Save the pictures and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

</details>

**If it is not right**

- Only one kind of line after `FINE UP`: your t0 is wrong. Measure it again.
- A peak above a limit: stop. NO `U1` on this board. Save the pictures and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).
- Do not change `C119`, `C120` or `R166` to make it pass. No other value is approved.
- The window says `ERR output fault`: switch the EEG supply off, press RESET, start this sweep again. It comes again: do not use this module.
- The window says `STOPPED`: a line was lost. Start this sweep again.
- `ERR set T0 first`: after a RESET it has forgotten the number. Type it again.

<a id="base-A4-10"></a>

### 26. Base: all sweeps at 9.0 V, with load

**BASE** · `base-A4-10` · about 30 min · measuring table

The supply comes back at the worst possible moments. No peak may pass the limits of `U1`.

These steps must be done and good: [Base: all sweeps at 8.5 V, with load](#base-A4-09).

> [!IMPORTANT]
> **Power on:** EEG 9.0 V, limit 100 mA. **Off:** EEG.

<img src="pictures/base-A3-04.webp" width="700" alt="Base, top side, marked: TP5, TP6">

> [!WARNING]
> - **On most scopes a new time base clears the picture.** So write the peaks down and save BEFORE each change. The highest of the four values counts. Type that one below.
> - Read a peak like this: quiet level from the meter, plus the height of the peak on the scope. Add the errors of both and half of the noise band.
> - DC coupling, 0.1 V per division, the quiet line in the middle. AC coupling gives wrong peaks.
> - With `SLOW` look 70 to 120 ms after the trigger. A slow peak there is allowed inside the limits: write down its height. `C120` cannot change it.
> - Take the level for `EXT TRIG` that you found in the step "Try the input EXT TRIG".
> - Without `EXT TRIG`: put probe 2 on the pulse, 1 V per division, zero line at the bottom edge, and trigger on it. Do the whole round for `TP5`. Then put probe 2 back on `TP6` and probe 1 on the pulse in the same way, and do the round again. It takes twice as long. **At the end probe 1 goes back on `TP5`.**
> - Each time a probe goes back on `TP5` or `TP6`: EEG supply on, mode AUTO, 0.1 V per division, quiet line in the middle. Then clear the screen and set mode NORMAL again.
> - Write down the longest real off time at which `U23` stayed on, and the shortest at which it switched off.

- [ ] Set 9.0 V.
- [ ] Trigger on the pulse, rising edge, level 1.5 V, mode NORMAL.
- [ ] Set infinite persistence and 1 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Set peak detect and the memory of your scope check.
- [ ] Type `T0` and your last number for 9.0 V in microseconds.
- [ ] Type `FINE UP`.
- [ ] Type `FINE DOWN`.
- [ ] Type `WIDE`.
- [ ] Write down peaks 1 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 20 ms per division and peak detect.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `SLOW`.
- [ ] Write down peaks 2 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 1 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `COARSE`.
- [ ] Wait until it says PAUSE.
- [ ] Write down peaks 3 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 20 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `NEXT`.
- [ ] Write down peaks 4 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.

**Look**

- [ ] The scope drew a new line with every `SHOT` in the window.
- [ ] After `FINE UP` there are two kinds of lines: some stay flat, some fall after a few ms.

**Readings**

Meter and scope: the quiet level of the meter plus the height of the peak on the scope, plus the errors of both.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-A4-peak5-90L` | TP5 | TP1 | 4.890 V | 5.25 V | |
| `base-A4-peak3-90L` | TP6 | TP1 | 3.224 V | 3.60 V | |

<details><summary>Where to hold the probes: 2 pictures</summary>

`base-A4-peak5-90L`<br><img src="pictures/reading-base-1.5-06.webp" width="460" alt="base-A4-peak5-90L: red on TP5, black on TP1">

`base-A4-peak3-90L`<br><img src="pictures/reading-base-1.5-07.webp" width="460" alt="base-A4-peak3-90L: red on TP6, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-A4-peak5-90L`, `base-A4-peak3-90L`: Highest peak of all sweeps at 9.0 V with load.
  - **Too low:** This is less than the quiet level. Did you type only the height of the peak? Add the quiet level of the meter.
  - **Too high:** Stop. No U1 on this board. Save the pictures and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

</details>

**If it is not right**

- Only one kind of line after `FINE UP`: your t0 is wrong. Measure it again.
- A peak above a limit: stop. NO `U1` on this board. Save the pictures and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).
- Do not change `C119`, `C120` or `R166` to make it pass. No other value is approved.
- The window says `ERR output fault`: switch the EEG supply off, press RESET, start this sweep again. It comes again: do not use this module.
- The window says `STOPPED`: a line was lost. Start this sweep again.
- `ERR set T0 first`: after a RESET it has forgotten the number. Type it again.

<a id="base-A4-11"></a>

### 27. Base: real contacts

**BASE** · `base-A4-11` · about 25 min · measuring table

A real plug bounces in its own way.

These steps must be done and good: [Base: all sweeps at 9.0 V, with load](#base-A4-10).

> [!IMPORTANT]
> **Power on:** EEG 8.5 V, limit 100 mA. **Off:** EEG.

<img src="pictures/base-A3-04.webp" width="700" alt="Base, top side, marked: TP5, TP6">

> [!WARNING]
> - The pulse is gone: with `EXT TRIG` the scope shows nothing now.
> - The trigger is `TP5` itself. `TP6` is up before it, so the trigger point stays in the middle here.
> - Every time you push the plug in, a new picture must appear. Only the last five times it may stay empty: then no peak stood more than 0.10 V above the quiet line.
> - Write the peaks down before you change the time base. The highest value counts.
> - Touch only the plastic of the plug.
> - Only the red plug moves.
> - Read a peak like this: quiet level from the meter, plus the height of the peak on the scope. Add the errors of both and half of the noise band.
> - DC coupling, 0.1 V per division, the quiet line in the middle. AC coupling gives wrong peaks.

- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Take both loads off.
- [ ] Plug the lead straight into the supply, without the interrupter.
- [ ] Set the trigger to probe 1 (`TP5`), rising edge, level 4.7 V, mode NORMAL.
- [ ] Set infinite persistence.
- [ ] Switch the supply on, 8.5 V.
- [ ] Set 1 ms per division.
- [ ] Put the trigger point in the middle of the picture.
- [ ] Set peak detect and the memory of your scope check.
- [ ] Pull the red 4 mm plug.
- [ ] Push it in again.
- [ ] Do this ten times.
- [ ] Write down peaks 1 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 20 ms per division.
- [ ] Put the trigger point in the middle of the picture.
- [ ] Do it ten more times.
- [ ] Lower the voltage slowly from 8.5 V to 5 V.
- [ ] Raise it slowly again.
- [ ] Do this five times.
- [ ] Write down peaks 2 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set the trigger level 0.10 V above the quiet line of `TP5` on the screen.
- [ ] Clear the screen.
- [ ] Pull the red plug.
- [ ] Push it in again.
- [ ] Do this five times.
- [ ] Look: a picture that appears now is a peak.
- [ ] Read its height.
- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.

**Readings**

Meter and scope: the quiet level of the meter plus the height of the peak on the scope, plus the errors of both.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-A4-contact5` | TP5 | TP1 | 4.890 V | 5.25 V | |
| `base-A4-contact3` | TP6 | TP1 | 3.224 V | 3.60 V | |

<details><summary>Where to hold the probes: 2 pictures</summary>

`base-A4-contact5`<br><img src="pictures/reading-base-1.5-06.webp" width="460" alt="base-A4-contact5: red on TP5, black on TP1">

`base-A4-contact3`<br><img src="pictures/reading-base-1.5-07.webp" width="460" alt="base-A4-contact3: red on TP6, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-A4-contact5`, `base-A4-contact3`: A plug that is pulled and pushed does no harm.
  - **Too low:** This is less than the quiet level. Did you type only the height of the peak? Add the quiet level of the meter.
  - **Too high:** Stop. No U1 on this board. Save the pictures and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

</details>

**If it is not right**

- No new picture: look at the trigger. It is `TP5`, not `EXT TRIG`.
- A peak above a limit: stop. No `U1` on this board. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

<a id="base-A4-12"></a>

### 28. Base: an expansion that connects

**BASE** · `base-A4-12` · about 40 min · measuring table

In the stack a loose contact can connect an empty capacitor to the running base.

These steps must be done and good: [Base: real contacts](#base-A4-11).

> [!IMPORTANT]
> **Power on:** EEG 8.5 V, limit 100 mA. **Off:** EEG.

<img src="pictures/base-A4-12.webp" width="700" alt="EEG lead straight to the supply, the interrupter without 100 uF between the wire of SW1 and the 1 uF capacitor with 10 kohm, MINUS to TP1.">

> [!WARNING]
> - Take the level for `EXT TRIG` that you found in the step "Try the input EXT TRIG".
> - Without `EXT TRIG`: put probe 2 on the pulse, 1 V per division, zero line at the bottom edge, and trigger on it. Do the whole round for `TP5`. Then put probe 2 back on `TP6` and probe 1 on the pulse in the same way, and do the round again. It takes twice as long. The clip leads and the 1 uF stay on until the second round is done.
> - Each time a probe goes back on `TP5` or `TP6`: EEG supply on, mode AUTO, 0.1 V per division, quiet line in the middle. Then clear the screen and set mode NORMAL again.
> - The wire of `SW1` carries the full supply voltage. Take its sleeve off only with the supply off.
> - No clip touches a neighbour. The clip leads carry the full supply voltage, too.
> - This wiring is only for this step. The highest value of both rounds counts.
> - One case has no test: a base that runs while the contact to the expansion is lost. So the stack is never joined or taken apart with power.

- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Leave the EEG lead straight in the supply.
- [ ] Take the 100 uF capacitor off the interrupter with the iron.
- [ ] Take the sleeve off the wire of `SW1`.
- [ ] Join PLUS IN of the interrupter and the wire of `SW1` pin 2 with a clip lead.
- [ ] Join MINUS and `TP1` with a second clip lead.
- [ ] Look: the GPIO4 wire is at PULSE, the GND wire of the module is at `TP1`.
- [ ] Trigger on the pulse again, rising edge, level 1.5 V, mode NORMAL.
- [ ] Set 1 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Twist the wires of a 10 kohm resistor around the wires of a 1 uF capacitor.
- [ ] Clip the capacitor between BOARD + and BOARD -.
- [ ] Switch the supply on, 8.5 V.
- [ ] Type `CONTACT`.
- [ ] Write down peaks 1 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Clip on both loads.
- [ ] Switch the supply on.
- [ ] Type `CONTACT` again.
- [ ] Write down peaks 2 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Take both loads off.
- [ ] Take off both clip leads and the 1 uF capacitor with its resistor.
- [ ] Put sleeve on the wire of `SW1` again.

**Readings**

Meter and scope: the quiet level of the meter plus the height of the peak on the scope, plus the errors of both.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-A4-join5` | TP5 | TP1 | 4.890 V | 5.25 V | |
| `base-A4-join3` | TP6 | TP1 | 3.224 V | 3.60 V | |

<details><summary>Where to hold the probes: 2 pictures</summary>

`base-A4-join5`<br><img src="pictures/reading-base-1.5-06.webp" width="460" alt="base-A4-join5: red on TP5, black on TP1">

`base-A4-join3`<br><img src="pictures/reading-base-1.5-07.webp" width="460" alt="base-A4-join3: red on TP6, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-A4-join5`, `base-A4-join3`: An expansion that connects does no harm.
  - **Too low:** This is less than the quiet level. Did you type only the height of the peak? Add the quiet level of the meter.
  - **Too high:** Stop. No U1 on this board. Save the pictures and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

</details>

**If it is not right**

- A peak above a limit: stop. No `U1` on this board. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

<a id="base-A5-01"></a>

### 29. Base: no current flows backwards

**BASE** · `base-A5-01` · about 30 min · measuring table

If the output is higher than the input, current flows backwards through the regulator and can damage it.

These steps must be done and good: [Base: an expansion that connects](#base-A4-12).

> [!IMPORTANT]
> **Power on:** EEG 8.5 V, limit 100 mA. **Off:** EEG.

<img src="pictures/base-A5-01.webp" width="700" alt="Base, top side, marked: TP5, TP6, C20, C22, picture 1 of 2">
<img src="pictures/base-A5-01-2.webp" width="700" alt="Base, top side, marked: TP5, TP6, C20, C22, picture 2 of 2">

> [!WARNING]
> - Both clips stay on `TP1`. Subtract the two channels in the scope.
> - At first `C20` stands at the top edge or above it. Only the time counts in which both lines are in the picture.
> - With `EXT TRIG`: the level from your notebook. Without it: trigger on probe 2, falling edge, level 7 V.
> - Subtract the first difference from your result. Add the error of the scope.
> - Do not slip with the probe on `C20` and `C22`. They carry the supply.
> - The capacitor of the interrupter: stripe to MINUS.

- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Solder the 100 uF capacitor back onto the interrupter.
- [ ] Put the interrupter back into the red lead, as in step A3-01.
- [ ] Stop infinite persistence and peak detect.
- [ ] Set trigger mode AUTO, 1 V per division, both zero lines at the bottom edge.
- [ ] Let the scope subtract: probe 1 minus probe 2.
- [ ] Set 0.2 V per division for the difference, its zero in the middle.
- [ ] Switch the supply on, 8.5 V.
- [ ] Put both probes on `TP5`.
- [ ] Write down their difference.
- [ ] Move probe 2 to `C20`, lower pad.
- [ ] Round 1: trigger on the falling edge of the pulse, level 1.5 V, mode NORMAL.
- [ ] Set 20 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `REPEAT 20000 3`.
- [ ] Read the largest value of the difference.
- [ ] Round 2: trigger on probe 2, falling edge, level 5 V, single picture.
- [ ] Press SINGLE on the scope.
- [ ] Switch the EEG supply off once.
- [ ] Read the largest value again: the bigger one of the two counts.
- [ ] Switch the EEG supply on.
- [ ] Do both rounds with probe 1 on `TP6` and probe 2 on `C22`, lower pad.
- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.

**Readings**

Scope, two probes: probe 1 on the first point, probe 2 on the second. Both ground clips on TP1. The scope subtracts.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-A5-5` | TP5 minus C20.1<br><sub>The largest value, with its sign. The supply must go off in the picture.</sub> | TP1 | no lower limit | 0.25 V | |
| `base-A5-3` | TP6 minus C22.1<br><sub>The largest value, with its sign. The supply must go off in the picture.</sub> | TP1 | no lower limit | 0.25 V | |

<details><summary>Where to hold the probes: 4 pictures</summary>

`base-A5-5`<br><img src="pictures/reading-base-A5-5.webp" width="460" alt="base-A5-5: red on TP5 minus C20.1, black on TP1">

`base-A5-5`<br><img src="pictures/reading-base-A5-5-2.webp" width="460" alt="base-A5-5: red on TP5 minus C20.1, black on TP1">

`base-A5-3`<br><img src="pictures/reading-base-A5-3.webp" width="460" alt="base-A5-3: red on TP6 minus C22.1, black on TP1">

`base-A5-3`<br><img src="pictures/reading-base-A5-3-2.webp" width="460" alt="base-A5-3: red on TP6 minus C22.1, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-A5-5`: No reverse voltage at U2, without load.
  - **Too high:** Stop. Look at D19 and D21. Then ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).
- `base-A5-3`: No reverse voltage at U3, without load.
  - **Too high:** Stop. Look at D20 and D22. Then ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

</details>

**If it is not right**

- More than the limit: stop. Look at `D19`, `D20`, `D21` and `D22`: right way round, good joints.

<a id="base-A5-01b"></a>

### 30. Base: no current flows backwards, with load

**BASE** · `base-A5-01b` · about 20 min · measuring table

With load the voltages fall faster and in another order.

These steps must be done and good: [Base: no current flows backwards](#base-A5-01).

> [!IMPORTANT]
> **Power on:** EEG 8.5 V, limit 100 mA. **Off:** EEG.

<img src="pictures/base-A5-01.webp" width="700" alt="Base, top side, marked: TP5, TP6, C20, C22, picture 1 of 2">
<img src="pictures/base-A5-01-2.webp" width="700" alt="Base, top side, marked: TP5, TP6, C20, C22, picture 2 of 2">

> [!WARNING]
> - Volts per division, time and the difference line of the scope stay as in the step before.
> - With `EXT TRIG`: the level from your notebook. Without it: trigger on probe 2, falling edge, level 7 V.
> - Subtract the difference between the two channels from your result, as before.
> - Do not slip with the probe on `C20` and `C22`. They carry the supply.

- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Clip the load `5 V`, 330 ohm, from `TP5` to `TP1`.
- [ ] Clip the load `3.3 V`, 680 ohm, from `TP6` to `TP1`.
- [ ] Put probe 1 back on `TP5` and probe 2 back on `C20`, lower pad.
- [ ] Switch the EEG supply on.
- [ ] Round 1: trigger on the falling edge of the pulse, level 1.5 V, mode NORMAL.
- [ ] Type `REPEAT 20000 3`.
- [ ] Read the largest value of the difference.
- [ ] Round 2: trigger on probe 2, falling edge, level 5 V, single picture.
- [ ] Press SINGLE on the scope.
- [ ] Switch the EEG supply off once.
- [ ] Read the largest value again: the bigger one of the two counts.
- [ ] Switch the EEG supply on.
- [ ] Do both rounds with probe 1 on `TP6` and probe 2 on `C22`, lower pad.
- [ ] Hide the line of the difference.
- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.

**Readings**

Scope, two probes: probe 1 on the first point, probe 2 on the second. Both ground clips on TP1. The scope subtracts.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-A5-5L` | TP5 minus C20.1<br><sub>The largest value, with its sign. The supply must go off in the picture.</sub> | TP1 | no lower limit | 0.25 V | |
| `base-A5-3L` | TP6 minus C22.1<br><sub>The largest value, with its sign. The supply must go off in the picture.</sub> | TP1 | no lower limit | 0.25 V | |

<details><summary>Where to hold the probes: 4 pictures</summary>

`base-A5-5L`<br><img src="pictures/reading-base-A5-5.webp" width="460" alt="base-A5-5L: red on TP5 minus C20.1, black on TP1">

`base-A5-5L`<br><img src="pictures/reading-base-A5-5-2.webp" width="460" alt="base-A5-5L: red on TP5 minus C20.1, black on TP1">

`base-A5-3L`<br><img src="pictures/reading-base-A5-3.webp" width="460" alt="base-A5-3L: red on TP6 minus C22.1, black on TP1">

`base-A5-3L`<br><img src="pictures/reading-base-A5-3-2.webp" width="460" alt="base-A5-3L: red on TP6 minus C22.1, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-A5-5L`: No reverse voltage at U2, with load.
  - **Too high:** Stop. Look at D19 and D21. Then ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).
- `base-A5-3L`: No reverse voltage at U3, with load.
  - **Too high:** Stop. Look at D20 and D22. Then ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

</details>

**If it is not right**

- More than the limit: stop. Look at `D19`, `D20`, `D21` and `D22`: right way round, good joints.

<a id="base-A5-02"></a>

### 31. Base: end of the test

**BASE** · `base-A5-02` · about 15 min · measuring table

The result decides if this board may ever get its `U1`.

These steps must be done and good: [Base: no current flows backwards, with load](#base-A5-01b).

> [!WARNING]
> - The result counts only for this board. The other board needs its own Test A.

- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Type `q` in the pulse window.
- [ ] Take off all clips and leads.
- [ ] Take off the loads.
- [ ] Save the scope files on a USB stick.
- [ ] Write PASSED or NOT PASSED for gate F-01 into the notebook.

**Look**

- [ ] Every reading of Test A of this board is GOOD.
- [ ] Files, date, temperature and instruments are written down.

**If it is not right**

- One STOP: this board goes no further. Write down what happened. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

<a id="expansion-A2-01"></a>

### 32. Expansion: set the supply before you connect it

**EXPANSION** · `expansion-A2-01` · about 15 min · measuring table

The limit protects the board if something is wrong.

These steps must be done and good: [Measure the power section](08-power-section.md#expansion-1.5-03), [Solder the five hooks for the probes](08-power-section.md#expansion-A1-01).

<img src="pictures/expansion-A2-01.webp" width="700" alt="Expansion, top side, marked: SW1_PIN, TP16">

> [!WARNING]
> - The interrupter is NOT in the lead yet.
> - Do not raise the limit later to make something work.
> - In all tests: never go below 8.0 V, except where a line tells you to go down slowly. After a short break at a lower voltage a board can stay off.
> - Never join pins of `U23` with a probe or a wire.

- [ ] Switch the EEG supply off.
- [ ] Join its two leads.
- [ ] Switch its output on.
- [ ] Set the current limit to 100 mA.
- [ ] Separate the leads.
- [ ] Set 8.5 V.
- [ ] Clip a 330 ohm resistor across the output of the supply.
- [ ] Measure across the resistor, red probe on plus: 8.5 V, no minus sign.
- [ ] Turn the voltage to 0 V.
- [ ] Switch its output off.
- [ ] Take the resistor off.
- [ ] Take the four 12 mm spacers off the base.
- [ ] Screw them under the expansion, stud up, washer and nut on top.
- [ ] Look under the board: nothing metallic.
- [ ] Clip the red lead to the single pin in `SW1`.
- [ ] Clip the black lead to `TP16`.
- [ ] Plug the red plug into plus, the black plug into minus.

**Look**

- [ ] The display shows 0 V and a limit of 100 mA.
- [ ] All readings of stage 1 are GOOD in your record.

<a id="expansion-A2-02"></a>

### 33. Expansion: first power, slowly up and down

**EXPANSION** · `expansion-A2-02` · about 20 min · measuring table

It shows that `U23` switches at the right voltage.

> [!CAUTION]
> **Stop. First this:** No power before all readings 1.1 and 1.5 of this board are GOOD.
>
> These steps must be done and good: [Expansion: set the supply before you connect it](#expansion-A2-01).

> [!IMPORTANT]
> **Power on:** EEG 0 V to 8.5 V, limit 100 mA. **Off:** EEG.

<img src="pictures/expansion-A2-02.webp" width="700" alt="Expansion, top side, marked: SW1_PIN, TP20, TP1, picture 1 of 2">
<img src="pictures/expansion-A2-02-2.webp" width="700" alt="Expansion, top side, marked: SW1_PIN, TP20, TP1, picture 2 of 2">

> [!WARNING]
> - At its limit for more than one second, or a part gets warm: switch the EEG supply off at once.
> - `TP5` goes above 5.25 V: switch the EEG supply off at once.
> - If `TP20` comes on near 4.3 V: stop. `R155` and `R156` are exchanged, or pins 3 and 4 of `U23` are bridged.
> - Read probe 1 at the moment of the jump, not the display of the supply.

- [ ] Clip both probe grounds to `TP1`.
- [ ] Put probe 1 on the single pin in `SW1`.
- [ ] Put probe 2 on the hook of `TP20`.
- [ ] Put the multimeter on `TP5`, black on `TP1`.
- [ ] Switch the output on. It still shows 0 V.
- [ ] Raise the voltage slowly, about 0.5 V per second, up to 8.5 V.
- [ ] Note the voltage at which `TP20` jumps up.
- [ ] Lower the voltage slowly.
- [ ] Note the voltage at which `TP20` falls.

**Readings**

Scope, DC coupling.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `expansion-A2-on` | SW1.2 | TP1 | 6.35 V | 6.88 V | |
| `expansion-A2-off` | SW1.2 | TP1 | 5.45 V | 6.00 V | |

<details><summary>Where to hold the probes: 2 pictures</summary>

`expansion-A2-on`, `expansion-A2-off`<br><img src="pictures/reading-expansion-1.5-05.webp" width="460" alt="expansion-A2-on, expansion-A2-off: red on SW1.2, black on TP1">

`expansion-A2-on`, `expansion-A2-off`<br><img src="pictures/reading-expansion-1.5-05-2.webp" width="460" alt="expansion-A2-on, expansion-A2-off: red on SW1.2, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `expansion-A2-on`: U23 switches on at the right voltage.
  - **Too low:** Supply off. Near 4.3 V: R155 and R156 are swapped, or pins 3 and 4 of U23 are bridged. Stop.
  - **Too high:** Supply off. Measure R155 and R156 again.
- `expansion-A2-off`: U23 switches off at the right voltage.
  - **Too low:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.
  - **Too high:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.

</details>

**If it is not right**

- The supply is at its limit: switch off. Take the readings 1.5 again.
- `TP20` never comes: is the clip on the pin, and the band of the diode towards the clip?

<a id="expansion-A2-03"></a>

### 34. Expansion: the voltages at 8.5 V and 9.0 V

**EXPANSION** · `expansion-A2-03` · about 20 min · measuring table

Now you see for the first time that the 5 V and the 3.3 V are right.

These steps must be done and good: [Expansion: first power, slowly up and down](#expansion-A2-02).

> [!IMPORTANT]
> **Power on:** EEG 8.5 V to 9.0 V, limit 100 mA. **Off:** EEG.

<img src="pictures/expansion-A2-03.webp" width="700" alt="Expansion, top side, marked: TP5, TP6, TP20">

> [!WARNING]
> - At its limit for more than one second, or a part gets warm: switch the EEG supply off at once.
> - Measure `SW1` against `TP20` with the multimeter. No ground clip of the scope goes to `TP20`: that is a short.
> - No probe on `C119` here. It would falsify the drop at `U23`.
> - Never go above 9.0 V.

- [ ] Raise the voltage to 8.5 V.
- [ ] Take the first four readings.
- [ ] Raise the voltage to 9.0 V.
- [ ] Take the last reading.
- [ ] Go back to 8.5 V.
- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.

**Readings**

Meter: voltage, DC. Read the current.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `expansion-A2-tp5` | TP5 | TP1 | 4.890 V | 5.110 V | |
| `expansion-A2-tp6` | TP6 | TP1 | 3.224 V | 3.376 V | |
| `expansion-A2-drop-85` | SW1.2 | TP20 | no lower limit | 0.10 V | |
| `expansion-A2-current` | ammeter of the supply |  | about 24 mA |  | |
| `expansion-A2-drop-90` | SW1.2 | TP20 | no lower limit | 0.10 V | |

<details><summary>Where to hold the probes: 3 pictures</summary>

`expansion-A2-tp5`<br><img src="pictures/reading-expansion-1.5-06.webp" width="460" alt="expansion-A2-tp5: red on TP5, black on TP1">

`expansion-A2-tp6`<br><img src="pictures/reading-expansion-1.5-07.webp" width="460" alt="expansion-A2-tp6: red on TP6, black on TP1">

`expansion-A2-drop-85`, `expansion-A2-drop-90`<br><img src="pictures/reading-expansion-A2-drop-85.webp" width="460" alt="expansion-A2-drop-85, expansion-A2-drop-90: red on SW1.2, black on TP20">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `expansion-A2-tp5`: The 5 V supply is right.
  - **Too low:** Stop. EEG supply off. Write the reading down. Find the cause before you go on. Look at U2, C20 and the marking 1XGF.
  - **Too high:** Stop. EEG supply off. Write the reading down. Find the cause before you go on. Is U2 marked 1XGF?
- `expansion-A2-tp6`: The 3.3 V supply is right.
  - **Too low:** Stop. EEG supply off. Write the reading down. Find the cause before you go on. Look at U3, C22 and the marking 1XHF.
  - **Too high:** Stop. EEG supply off. Write the reading down. Find the cause before you go on. U2 and U3 can be exchanged. U3 is marked 1XHF.
- `expansion-A2-drop-85`: U23 lets the supply through at 8.5 V.
  - **Too high:** Stop. EEG supply off. Write the reading down. Find the cause before you go on. U23 is not fully on. Is a probe on C119? Then look at C119, R166 and U23.
- `expansion-A2-current`: Nothing draws too much.
  - **Too high:** Supply off if a part gets warm or the current reaches the limit.
- `expansion-A2-drop-90`: U23 lets the supply through at 9.0 V.
  - **Too high:** Stop. EEG supply off. Write the reading down. Find the cause before you go on. U23 is not fully on. Is a probe on C119? Then look at C119, R166 and U23.

</details>

**If it is not right**

- 5 V or 3.3 V wrong: switch off. Are `U2` and `U3` exchanged?
- Too much current: switch off. Feel which part was warm.

<a id="expansion-A3-01"></a>

### 35. Expansion: put the interrupter into the plus lead

**EXPANSION** · `expansion-A3-01` · about 15 min · measuring table

From now on the module switches the plus lead.

These steps must be done and good: [Expansion: the voltages at 8.5 V and 9.0 V](#expansion-A2-03), [Test the interrupter on a resistor](#test-a-06).

> [!IMPORTANT]
> **Power on:** EEG 8.5 V, limit 100 mA. **Off:** EEG.

<img src="pictures/expansion-A3-01.webp" width="700" alt="Supply, interrupter, board, module and scope with the single ground point TP1.">

> [!WARNING]
> - All grounds go to ONE pin of the board: `TP1`. That is the clips of all probes, also of the one at `EXT TRIG`, and the GND wire of the pulse source.
> - The GND wire goes to `TP1`, not to the interrupter.
> - The clips BOARD + and BOARD - lie apart. Fix them to the mat with tape, so that they can never touch.
> - USB and the window first, then the EEG supply. EEG supply off first, then the window.

- [ ] Make sure that the EEG supply is off.
- [ ] Plug the supply into PLUS IN and MINUS of the interrupter.
- [ ] Clip BOARD + to the metal of the red plug of the supply lead of the expansion.
- [ ] Clip BOARD - to the metal of the black plug.
- [ ] Connect the GPIO4 wire to PULSE.
- [ ] Clip the GND wire of the module to `TP1`.
- [ ] Open the window of the pulse source: way A `PULSE SOURCE WINDOW.bat`, way B the terminal.
- [ ] Type `STATUS`.
- [ ] Switch the EEG supply on, 8.5 V.
- [ ] Read `TP5` once more.

**Look**

- [ ] `STATUS` answers `OK`.
- [ ] `TP5` is between 4.890 and 5.110 V, as before.

**If it is not right**

- No voltage: with no pulse the supply must be on. Look at GPIO4 and GND.

<a id="expansion-A3-02"></a>

### 36. Expansion: the ramp

**EXPANSION** · `expansion-A3-02` · about 20 min · measuring table

The supply must rise slowly and without a step. This is the work of `C119`.

These steps must be done and good: [Expansion: put the interrupter into the plus lead](#expansion-A3-01).

> [!IMPORTANT]
> **Power on:** EEG 8.5 V, limit 100 mA. **Off:** EEG.

<img src="pictures/expansion-A3-02.webp" width="700" alt="Expansion, top side, marked: SW1_PIN, TP20, picture 1 of 2">
<img src="pictures/expansion-A3-02-2.webp" width="700" alt="Expansion, top side, marked: SW1_PIN, TP20, picture 2 of 2">

> [!WARNING]
> - While RESET is held, the supply is off. That is wanted.
> - After RESET the window of the pulse source may lose the module. Take your readings first. Then connect again: way A, press Enter in the window. Way B, open the terminal again. That can start one more ramp.
> - Press SINGLE only while you hold RESET. Earlier, the switching off could use up the one picture.
> - The trigger point is the small mark at the top edge of the picture. What lies right of it came after the trigger.
> - A new time base can push the trigger point out of the picture. So the lines name its place every time.
> - The limit of the rise time depends on the level of `TP20`. The table of the readings has a line for each level.

- [ ] Leave probe 1 on the single pin in `SW1`. It shows the moment at which the supply arrives.
- [ ] Leave probe 2 on the hook of `TP20`.
- [ ] Set 2 V per division for both probes, both zero lines at the bottom edge.
- [ ] Set 50 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Trigger on probe 1, rising edge, 4 V, single shot.
- [ ] Hold the RESET button of the module for 10 s.
- [ ] Press SINGLE on the scope while you hold it.
- [ ] Let RESET go.
- [ ] Read the level that `TP20` reaches.
- [ ] Read the time from 10 % to 90 % of this level.
- [ ] Set 5 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Hold the RESET button of the module for 10 s again.
- [ ] Press SINGLE on the scope while you hold it.
- [ ] Let RESET go.
- [ ] Read the time from the edge of probe 1 to the start of `TP20`. This is the wait.

**Look**

- [ ] `TP20` rises in one smooth line, without a step.

**Readings**

Meter: voltage, DC. Read the time.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `expansion-A3-level` | TP20<br><sub>Scope, DC coupling.</sub> | TP1 | write it down |  | |
| `expansion-A3-rise` | TP20 | TP1 | see the lines below | see the lines below | |
| `expansion-A3-wait` | TP20 | TP1 | 18 ms | 32 ms | |

`expansion-A3-rise` depends on the level. Take the line whose level is nearest to yours.

| Level | Good from | Good to |
| --- | --- | --- |
| 7.6 V | 58 ms | 131 ms |
| 8 V | 62 ms | 145 ms |
| 8.4 V | 67 ms | 160 ms |
| 9 V | 74 ms | 188 ms |

<details><summary>Where to hold the probes: 1 picture</summary>

`expansion-A3-level`, `expansion-A3-rise`, `expansion-A3-wait`<br><img src="pictures/reading-expansion-1.5-08.webp" width="460" alt="expansion-A3-level, expansion-A3-rise, expansion-A3-wait: red on TP20, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `expansion-A3-level`: The level tells which rise time is right.
- `expansion-A3-rise`: C119 is right. The supply rises slowly.
  - **Too low:** Stop. A few ms: C119 is missing. About 10 ms: C119 and C120 are swapped.
  - **Too high:** Stop. About 220 ms: 100 nF in the place of C119. About 480 ms: 220 nF.
- `expansion-A3-wait`: U23 waits before it switches on.
  - **Too low:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.
  - **Too high:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.

</details>

**If it is not right**

- A few ms: `C119` is missing.
- About 10 ms: `C119` and `C120` are exchanged.
- About 220 ms: 100 nF instead of 47 nF. About 480 ms: 220 nF.
- Stop in all these cases. Correct it, then start again at the readings 1.1.

<a id="expansion-A3-03"></a>

### 37. Expansion: the fault pin of U23

**EXPANSION** · `expansion-A3-03` · about 20 min · measuring table

It shows that `C120` is there and works.

These steps must be done and good: [Expansion: the ramp](#expansion-A3-02).

> [!IMPORTANT]
> **Power on:** EEG 8.5 V, limit 100 mA. **Off:** EEG.

<img src="pictures/expansion-A3-03.webp" width="700" alt="Expansion, top side, marked: R157, TP20, SW1_PIN, picture 1 of 2">
<img src="pictures/expansion-A3-03-2.webp" width="700" alt="Expansion, top side, marked: R157, TP20, SW1_PIN, picture 2 of 2">

> [!WARNING]
> - Time counts from the moment the supply arrives. That is the edge of probe 2 in the first picture.
> - After RESET the window says that the module is gone. Take your readings first, then press Enter in the window: it connects again. That can start one more ramp.
> - Press SINGLE only while you hold RESET. Earlier, the switching off could use up the one picture.
> - No jump in the first picture: look for it in the second one before you write down a fault.
> - The jump may also come together with the start of `TP20`, after 18 to 32 ms. That is allowed. Write it down and go on: Test A4 decides.

- [ ] Put probe 1 on the hook of `R157`.
- [ ] Put probe 2 on the single pin in `SW1`.
- [ ] Set 0.5 V per division for probe 1 and 2 V for probe 2, both zero lines at the bottom edge.
- [ ] Set 20 us per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Trigger on probe 2, rising edge, 4 V, single shot.
- [ ] Hold the RESET button of the module for 10 s.
- [ ] Press SINGLE on the scope while you hold it.
- [ ] Let RESET go.
- [ ] Read the time from the edge of probe 2 to the jump at `R157`.
- [ ] Save the picture.
- [ ] Put probe 2 on the hook of `TP20`.
- [ ] Set 5 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Trigger on probe 1, rising edge, 1 V, single shot.
- [ ] Hold the RESET button of the module for 10 s again.
- [ ] Press SINGLE on the scope while you hold it.
- [ ] Let RESET go.
- [ ] Look: does `R157` jump once only? When does `TP20` start?
- [ ] Save this picture, too.

**Look**

- [ ] It jumps up once, to 1.8 to 2.0 V.

**Readings**

Read the time.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `expansion-A3-jump` | R157.1 | TP1 | write it down |  | |

| Check | Do this | It must be so | Yes or no |
| --- | --- | --- | --- |
| `expansion-A3-jump-ok` | R157.1: TP1 | the jump comes after 65 to 130 us, or together with the start of TP20 after 18 to 32 ms | |

<details><summary>Where to hold the probes: 2 pictures</summary>

`expansion-A3-jump`, `expansion-A3-jump-ok`<br><img src="pictures/reading-expansion-A3-jump.webp" width="460" alt="expansion-A3-jump, expansion-A3-jump-ok: red on R157.1, black on TP1">

`expansion-A3-jump`, `expansion-A3-jump-ok`<br><img src="pictures/reading-expansion-A3-jump-2.webp" width="460" alt="expansion-A3-jump, expansion-A3-jump-ok: red on R157.1, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `expansion-A3-jump`: The moment at which the fault pin of U23 lets go.
- `expansion-A3-jump-ok`: C120 is there and U23 behaves as planned.
  - **No:** Stop. Before 50 us: C120 is missing or open. After 0.3 to 15 ms: C120 is too big. Later than 1 ms after TP20 has started, or never: ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

</details>

**If it is not right**

- Before 50 us: `C120` is missing or open. Stop.
- After 0.3 to 15 ms: `C120` is too big. Stop.
- Later than 1 ms after the start of `TP20`, or never: stop and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

<a id="expansion-A3-04"></a>

### 38. Expansion: the 5 V against the 3.3 V

**EXPANSION** · `expansion-A3-04` · about 20 min · measuring table

Both must come up together. `U1` allows only a small difference the wrong way round.

These steps must be done and good: [Expansion: the fault pin of U23](#expansion-A3-03).

> [!IMPORTANT]
> **Power on:** EEG 8.5 V, limit 100 mA. **Off:** EEG.

<img src="pictures/expansion-A3-04.webp" width="700" alt="Expansion, top side, marked: TP5, TP6">

> [!WARNING]
> - The dangerous difference is the one with a minus sign: `TP6` is up and `TP5` still down.
> - -2.3 V is possible, if `U2` wakes up late and `U3` early. Below -2.1 V is a STOP, also then: find the cause.
> - The trigger is `TP5` itself. `TP6` is up before it, so its peak lies LEFT of the trigger point.
> - After RESET the window says that the module is gone. Take your readings first, then press Enter in the window: it connects again. That can start one more ramp.
> - Press SINGLE only while you hold RESET. Earlier, the switching off could use up the one picture.
> - Read a peak like this: quiet level from the meter, plus the height of the peak on the scope. Add the errors of both and half of the noise band.
> - DC coupling, 0.1 V per division, the quiet line in the middle. AC coupling gives wrong peaks.

- [ ] Put probe 1 on the hook of `TP5`.
- [ ] Put probe 2 on the hook of `TP6`.
- [ ] Set 1 V per division for both probes, both zero lines at the bottom edge.
- [ ] Let the scope subtract: `TP5` minus `TP6`.
- [ ] Set 1 V per division for the difference, its zero in the middle.
- [ ] Set 50 ms per division.
- [ ] Put the trigger point in the middle of the picture.
- [ ] Trigger on probe 1, rising edge, 1 V, single shot.
- [ ] Hold the RESET button of the module for 10 s.
- [ ] Press SINGLE on the scope while you hold it.
- [ ] Let RESET go.
- [ ] Read the lowest value of the difference, with its minus sign.
- [ ] Read the highest value of the difference.
- [ ] Hide the line of the difference.
- [ ] Set 0.1 V per division for both probes, trigger mode AUTO.
- [ ] Move both lines until their quiet levels lie in the middle of the picture.
- [ ] Set 20 ms per division.
- [ ] Put the trigger point in the middle of the picture.
- [ ] Set peak detect and the memory of your scope check.
- [ ] Trigger on probe 1, rising edge, 4.7 V, single shot.
- [ ] Hold the RESET button of the module for 10 s again.
- [ ] Press SINGLE on the scope while you hold it.
- [ ] Let RESET go.
- [ ] Read both peaks.

**Readings**

Meter: voltage, DC.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `expansion-A3-diff-low` | TP5 minus TP6<br><sub>Scope, two probes: probe 1 on the first point, probe 2 on the second. Both ground clips on TP1. The scope subtracts. The LOWEST value, with its minus sign.</sub> | TP1 | -2.1 V | 0.1 V | |
| `expansion-A3-diff-high` | TP5 minus TP6<br><sub>Scope, two probes: probe 1 on the first point, probe 2 on the second. Both ground clips on TP1. The scope subtracts. The HIGHEST value.</sub> | TP1 | no lower limit | 3.6 V | |
| `expansion-A3-peak5` | TP5<br><sub>Meter and scope: the quiet level of the meter plus the height of the peak on the scope, plus the errors of both.</sub> | TP1 | 4.890 V | 5.25 V | |
| `expansion-A3-peak3` | TP6<br><sub>Meter and scope: the quiet level of the meter plus the height of the peak on the scope, plus the errors of both.</sub> | TP1 | 3.224 V | 3.60 V | |

<details><summary>Where to hold the probes: 3 pictures</summary>

`expansion-A3-diff-low`, `expansion-A3-diff-high`<br><img src="pictures/reading-expansion-A3-diff-low.webp" width="460" alt="expansion-A3-diff-low, expansion-A3-diff-high: red on TP5 minus TP6, black on TP1">

`expansion-A3-peak5`<br><img src="pictures/reading-expansion-1.5-06.webp" width="460" alt="expansion-A3-peak5: red on TP5, black on TP1">

`expansion-A3-peak3`<br><img src="pictures/reading-expansion-1.5-07.webp" width="460" alt="expansion-A3-peak3: red on TP6, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `expansion-A3-diff-low`: TP6 never comes too early for U1.
  - **Too low:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.
  - **Too high:** The lowest value is 0 or below 0. Did you forget the minus sign, or did you read the highest value?
- `expansion-A3-diff-high`: TP5 never comes too early for U1.
  - **Too high:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.
- `expansion-A3-peak5`: The 5 V supply does not jump too high.
  - **Too low:** This is less than the quiet level. Did you type only the height of the peak? Add the quiet level of the meter.
  - **Too high:** Stop. No U1 on this board. Save the picture and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).
- `expansion-A3-peak3`: The 3.3 V supply does not jump too high.
  - **Too low:** This is less than the quiet level. Did you type only the height of the peak? Add the quiet level of the meter.
  - **Too high:** Stop. No U1 on this board. Save the picture and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

</details>

**If it is not right**

- Below -2.1 V: stop. Save the picture and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).
- A peak above a limit: stop. No `U1` on this board.
- No picture: is the trigger on probe 1, and did you press SINGLE?

<a id="expansion-A4-01"></a>

### 39. Expansion: how fast U23 switches off

**EXPANSION** · `expansion-A4-01` · about 15 min · measuring table

This is the start of gate F-01, the test that protects `U1`.

These steps must be done and good: [Expansion: the 5 V against the 3.3 V](#expansion-A3-04), [Can the scope see a short peak?](#test-a-05).

> [!IMPORTANT]
> **Power on:** EEG 8.5 V, limit 100 mA. **Off:** EEG.

<img src="pictures/expansion-A4-01.webp" width="700" alt="Expansion, top side, marked: C119, R157, picture 1 of 2">
<img src="pictures/expansion-A4-01-2.webp" width="700" alt="Expansion, top side, marked: C119, R157, picture 2 of 2">

> [!WARNING]
> - The scope check of this morning must be GOOD. Otherwise do not start.
> - **Only this step of Test A4 uses SINGLE.** Some ms after the sharp step `R157` falls a second time, slowly. In mode NORMAL that would draw over your picture.
> - The step at `R157` goes from about 1.3 V to below 0.3 V.
> - `C119` falls BEFORE the step. So the trigger point stays in the middle here.
> - The probe lowers the level of `C119` to about 1.7 to 2.4 V. That is normal.
> - How fast `C119` falls only helps to find a cause. A fast fall is no pass, a slow one is no failure.

- [ ] Put probe 1 on the hook of `C119`.
- [ ] Put probe 2 on the hook of `R157`.
- [ ] Set 0.5 V per division for both probes, both zero lines at the bottom edge.
- [ ] Trigger on the falling edge of probe 2, level 0.8 V, single picture.
- [ ] Set 2 us per division.
- [ ] Put the trigger point in the middle of the picture.
- [ ] Press SINGLE on the scope.
- [ ] Type `REPEAT 20000 3`.
- [ ] Read the time from the start of the fall of `C119` to the sharp step at `R157`.
- [ ] Write down how fast `C119` falls.
- [ ] Do it twice more: SINGLE first, then the command. The longest time counts.

**Look**

- [ ] The picture shows a sharp step at `R157`, within one division.

**Readings**

Read the time.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `expansion-A4-1` | R157.1 against C119.1 | TP1 | no lower limit | 3 us | |

<details><summary>Where to hold the probes: 2 pictures</summary>

`expansion-A4-1`<br><img src="pictures/reading-expansion-A4-1.webp" width="460" alt="expansion-A4-1: red on R157.1 against C119.1, black on TP1">

`expansion-A4-1`<br><img src="pictures/reading-expansion-A4-1-2.webp" width="460" alt="expansion-A4-1: red on R157.1 against C119.1, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `expansion-A4-1`: U23 stays off long enough.
  - **Too high:** Stop. Look at C120 first: 4.7 nF, across R157, both joints good.

</details>

**If it is not right**

- Two flat lines and no step: the scope drew the slow second fall. Press SINGLE, then type the command again.
- More than 3 us: stop. Look at `C120` first: 4.7 nF, across `R157`, both joints good. If it is right, stop and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

<a id="expansion-A4-02"></a>

### 40. Expansion: find t0 at three voltages

**EXPANSION** · `expansion-A4-02` · about 20 min · measuring table

t0 is the moment at which `U23` gives up. The dangerous off times are close to it.

These steps must be done and good: [Expansion: how fast U23 switches off](#expansion-A4-01).

> [!IMPORTANT]
> **Power on:** EEG 8.0 V to 9.0 V, limit 100 mA. **Off:** EEG. The lines of this step also use 8.5 V. The current limit stays.

<img src="pictures/expansion-A4-02.webp" width="700" alt="Expansion, top side, marked: R157, picture 1 of 2">
<img src="pictures/expansion-A4-02-2.webp" width="700" alt="Expansion, top side, marked: R157, picture 2 of 2">

> [!WARNING]
> - **From this step on the trigger mode is NORMAL in all of Test A4.** In SINGLE the scope draws only the first of many shots, and a bad board looks good.
> - Take the level for `EXT TRIG` that you found in the step "Try the input EXT TRIG".
> - Without `EXT TRIG`: move probe 1 from `C119` to the pulse line.
> - Read t0 carefully. The next sweeps look only 20 us to each side of it.
> - Below 70 us is not expected: stop and look for the cause.

- [ ] Connect the pulse line to `EXT TRIG` of the scope, with the third probe or the BNC cable.
- [ ] Clip its ground to `TP1`, never to another place.
- [ ] Trigger on the falling edge of the pulse, level 1.5 V, mode NORMAL.
- [ ] Set 200 us per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Set the EEG supply to 8.0 V.
- [ ] Type `REPEAT 20000 3`.
- [ ] Read the time from the trigger to the sharp step at `R157`, with the cursors, to 5 us. This is t0.
- [ ] Do the same at 8.5 V.
- [ ] Do the same at 9.0 V.

**Readings**

Read the time.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `expansion-A4-t0-80` | R157.1 | TP1 | 70 us | 1.8 ms | |
| `expansion-A4-t0-85` | R157.1 | TP1 | 70 us | 1.8 ms | |
| `expansion-A4-t0-90` | R157.1 | TP1 | 70 us | 1.8 ms | |

<details><summary>Where to hold the probes: 2 pictures</summary>

`expansion-A4-t0-80`, `expansion-A4-t0-85`, `expansion-A4-t0-90`<br><img src="pictures/reading-expansion-A3-jump.webp" width="460" alt="expansion-A4-t0-80, expansion-A4-t0-85, expansion-A4-t0-90: red on R157.1, black on TP1">

`expansion-A4-t0-80`, `expansion-A4-t0-85`, `expansion-A4-t0-90`<br><img src="pictures/reading-expansion-A3-jump-2.webp" width="460" alt="expansion-A4-t0-80, expansion-A4-t0-85, expansion-A4-t0-90: red on R157.1, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `expansion-A4-t0-80`: t0 at 8.0 V without load.
  - **Too low:** Stop. EEG supply off. Less than 70 us is not expected, and the pulse source does not take it. Look for the cause.
  - **Too high:** You cannot see so much in this picture. Look at the 200 us per division and at the trigger. Measure again. If it stays: stop and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).
- `expansion-A4-t0-85`: t0 at 8.5 V without load.
  - **Too low:** Stop. EEG supply off. Less than 70 us is not expected, and the pulse source does not take it. Look for the cause.
  - **Too high:** You cannot see so much in this picture. Look at the 200 us per division and at the trigger. Measure again. If it stays: stop and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).
- `expansion-A4-t0-90`: t0 at 9.0 V without load.
  - **Too low:** Stop. EEG supply off. Less than 70 us is not expected, and the pulse source does not take it. Look for the cause.
  - **Too high:** You cannot see so much in this picture. Look at the 200 us per division and at the trigger. Measure again. If it stays: stop and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

</details>

**If it is not right**

- No step at all: look at the connection of PULSE and the off time.

<a id="expansion-A4-03"></a>

### 41. Expansion: the hold time at three voltages

**EXPANSION** · `expansion-A4-03` · about 40 min · measuring table

`U23` must stay off until `C119` is nearly empty. Only then the next start is soft.

These steps must be done and good: [Expansion: find t0 at three voltages](#expansion-A4-02).

> [!IMPORTANT]
> **Power on:** EEG 8.0 V to 9.0 V, limit 100 mA. **Off:** EEG. The lines of this step also use 8.5 V. The current limit stays.

<img src="pictures/expansion-A4-01.webp" width="700" alt="Expansion, top side, marked: C119, R157, picture 1 of 2">
<img src="pictures/expansion-A4-01-2.webp" width="700" alt="Expansion, top side, marked: C119, R157, picture 2 of 2">

> [!WARNING]
> - The time grows along the sweep. That is normal.
> - Each time `U23` switches off, `R157` falls below 0.3 V within 3 us.
> - If the shortest and the longest are both inside the limits, type the one nearer to a limit.
> - It switches off only in a part of the 108 shots. The others draw nothing.
> - About 600 us or more means that 47 nF sits in the place of `C120`.

- [ ] Put probe 1 back on `C119`.
- [ ] Trigger on the falling edge of `R157` again, level 0.8 V, mode NORMAL, infinite persistence.
- [ ] Set 20 us per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Set 8.0 V.
- [ ] Type `T0` and your number for 8.0 V in microseconds, for example `T0 412.5`.
- [ ] Type `HOLD`. It makes 108 shots, one per second.
- [ ] Read the shortest and the longest time that `R157` stays below 1.30 V.
- [ ] Read `C119` at the moment when `R157` passes 1.30 V again.
- [ ] Save the picture.
- [ ] Clear the screen.
- [ ] Do the same at 8.5 V with its own t0.
- [ ] Do the same at 9.0 V with its own t0.

**Readings**

Read the time. Meter: voltage, DC.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `expansion-A4-hold-80` | R157.1 | TP1 | 40 us | 110 us | |
| `expansion-A4-c119-80` | C119.1<br><sub>Scope, DC coupling.</sub> | TP1 | no lower limit | less than 0.5 V | |
| `expansion-A4-hold-85` | R157.1 | TP1 | 40 us | 110 us | |
| `expansion-A4-c119-85` | C119.1<br><sub>Scope, DC coupling.</sub> | TP1 | no lower limit | less than 0.5 V | |
| `expansion-A4-hold-90` | R157.1 | TP1 | 40 us | 110 us | |
| `expansion-A4-c119-90` | C119.1<br><sub>Scope, DC coupling.</sub> | TP1 | no lower limit | less than 0.5 V | |

<details><summary>Where to hold the probes: 4 pictures</summary>

`expansion-A4-hold-80`, `expansion-A4-hold-85`, `expansion-A4-hold-90`<br><img src="pictures/reading-expansion-A3-jump.webp" width="460" alt="expansion-A4-hold-80, expansion-A4-hold-85, expansion-A4-hold-90: red on R157.1, black on TP1">

`expansion-A4-hold-80`, `expansion-A4-hold-85`, `expansion-A4-hold-90`<br><img src="pictures/reading-expansion-A3-jump-2.webp" width="460" alt="expansion-A4-hold-80, expansion-A4-hold-85, expansion-A4-hold-90: red on R157.1, black on TP1">

`expansion-A4-c119-80`, `expansion-A4-c119-85`, `expansion-A4-c119-90`<br><img src="pictures/reading-expansion-A4-c119-80.webp" width="460" alt="expansion-A4-c119-80, expansion-A4-c119-85, expansion-A4-c119-90: red on C119.1, black on TP1">

`expansion-A4-c119-80`, `expansion-A4-c119-85`, `expansion-A4-c119-90`<br><img src="pictures/reading-expansion-A4-c119-80-2.webp" width="460" alt="expansion-A4-c119-80, expansion-A4-c119-85, expansion-A4-c119-90: red on C119.1, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `expansion-A4-hold-80`: U23 stays off long enough at 8.0 V.
  - **Too low:** Stop. Look at C120 first: 4.7 nF, across R157, both joints good.
  - **Too high:** Stop. About 600 us or more: 47 nF sits in the place of C120.
- `expansion-A4-c119-80`: C119 is empty before U23 starts again at 8.0 V.
  - **Too high:** Stop. Look at C120 first: 4.7 nF, across R157, both joints good.
- `expansion-A4-hold-85`: U23 stays off long enough at 8.5 V.
  - **Too low:** Stop. Look at C120 first: 4.7 nF, across R157, both joints good.
  - **Too high:** Stop. About 600 us or more: 47 nF sits in the place of C120.
- `expansion-A4-c119-85`: C119 is empty before U23 starts again at 8.5 V.
  - **Too high:** Stop. Look at C120 first: 4.7 nF, across R157, both joints good.
- `expansion-A4-hold-90`: U23 stays off long enough at 9.0 V.
  - **Too low:** Stop. Look at C120 first: 4.7 nF, across R157, both joints good.
  - **Too high:** Stop. About 600 us or more: 47 nF sits in the place of C120.
- `expansion-A4-c119-90`: C119 is empty before U23 starts again at 9.0 V.
  - **Too high:** Stop. Look at C120 first: 4.7 nF, across R157, both joints good.

</details>

**If it is not right**

- One STOP: look at `C120`. If it is right, stop and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues). Do not try other values.

<a id="expansion-A4-04"></a>

### 42. Expansion: take the probe off C119

**EXPANSION** · `expansion-A4-04` · about 5 min · measuring table

The probe lowers the voltage at `C119`. It would hide the fault you are looking for.

These steps must be done and good: [Expansion: the hold time at three voltages](#expansion-A4-03).

<img src="pictures/expansion-A4-04.webp" width="700" alt="Expansion, top side, marked: C119, TP5, R157, picture 1 of 2">
<img src="pictures/expansion-A4-04-2.webp" width="700" alt="Expansion, top side, marked: C119, TP5, R157, picture 2 of 2">

> [!WARNING]
> - No probe touches `C119` in any later step.

- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Take the probe off `C119`.
- [ ] Bend its hook away from everything.
- [ ] Put probe 1 on `TP5`.
- [ ] Leave probe 2 on `R157`.
- [ ] Use the shortest ground leads you have.

**Look**

- [ ] `C119` is free. Say it aloud.

<a id="expansion-A4-04b"></a>

### 43. Expansion: t0 again, without load

**EXPANSION** · `expansion-A4-04b` · about 15 min · measuring table

The probe on `C119` is gone, so t0 can be a little different now. The next three sweeps need the right number.

These steps must be done and good: [Expansion: take the probe off C119](#expansion-A4-04).

> [!IMPORTANT]
> **Power on:** EEG 8.0 V to 9.0 V, limit 100 mA. **Off:** EEG. The lines of this step also use 8.5 V. The current limit stays.

<img src="pictures/expansion-A4-04b.webp" width="700" alt="Expansion, top side, marked: R157, TP6, picture 1 of 2">
<img src="pictures/expansion-A4-02-2.webp" width="700" alt="Expansion, top side, marked: R157, TP6, picture 2 of 2">

> [!WARNING]
> - t0 is the time from the opening of the supply to the sharp step at `R157`.
> - Take the level for `EXT TRIG` that you found in the step "Try the input EXT TRIG".
> - Without `EXT TRIG`: put probe 1 on the pulse line for this step, and back on `TP5` when the supply is off at the end.
> - Look at both settings at the end: with 0.5 V per division you cannot see a peak.

- [ ] Look: probe 2 is on `R157`.
- [ ] Set 0.5 V per division for both probes, trigger mode AUTO, both zero lines at the bottom edge.
- [ ] Stop infinite persistence.
- [ ] Trigger on the pulse, falling edge, level 1.5 V, mode NORMAL.
- [ ] Set 200 us per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Set 8.0 V.
- [ ] Switch the EEG supply on.
- [ ] Type `REPEAT 20000 3`.
- [ ] Read t0 with the cursors, to 5 us.
- [ ] Do the same at 8.5 V.
- [ ] Do the same at 9.0 V.
- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Put probe 2 on `TP6`.
- [ ] Switch the EEG supply on.
- [ ] Set 0.1 V per division for both probes, trigger mode AUTO.
- [ ] Move both lines until their quiet levels lie in the middle of the picture.

**Look**

- [ ] Three new numbers stand in the notebook, with their voltages.
- [ ] Each one is close to the number of step A4-02.

**If it is not right**

- No step at all: look at the connection of PULSE and the off time.
- Below 70 us is not expected: stop and look for the cause.

<a id="expansion-A4-05"></a>

### 44. Expansion: all sweeps at 8.0 V, without load

**EXPANSION** · `expansion-A4-05` · about 30 min · measuring table

The supply comes back at the worst possible moments. No peak may pass the limits of `U1`.

These steps must be done and good: [Expansion: t0 again, without load](#expansion-A4-04b).

> [!IMPORTANT]
> **Power on:** EEG 8.0 V, limit 100 mA. **Off:** EEG.

<img src="pictures/expansion-A3-04.webp" width="700" alt="Expansion, top side, marked: TP5, TP6">

> [!WARNING]
> - **On most scopes a new time base clears the picture.** So write the peaks down and save BEFORE each change. The highest of the four values counts. Type that one below.
> - Read a peak like this: quiet level from the meter, plus the height of the peak on the scope. Add the errors of both and half of the noise band.
> - DC coupling, 0.1 V per division, the quiet line in the middle. AC coupling gives wrong peaks.
> - With `SLOW` look 70 to 120 ms after the trigger. A slow peak there is allowed inside the limits: write down its height. `C120` cannot change it.
> - Take the level for `EXT TRIG` that you found in the step "Try the input EXT TRIG".
> - Without `EXT TRIG`: put probe 2 on the pulse, 1 V per division, zero line at the bottom edge, and trigger on it. Do the whole round for `TP5`. Then put probe 2 back on `TP6` and probe 1 on the pulse in the same way, and do the round again. It takes twice as long. **At the end probe 1 goes back on `TP5`.**
> - Each time a probe goes back on `TP5` or `TP6`: EEG supply on, mode AUTO, 0.1 V per division, quiet line in the middle. Then clear the screen and set mode NORMAL again.
> - Write down the longest real off time at which `U23` stayed on, and the shortest at which it switched off.

- [ ] Set 8.0 V.
- [ ] Trigger on the pulse, rising edge, level 1.5 V, mode NORMAL.
- [ ] Set infinite persistence and 1 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Set peak detect and the memory of your scope check.
- [ ] Type `T0` and your last number for 8.0 V in microseconds.
- [ ] Type `FINE UP`.
- [ ] Type `FINE DOWN`.
- [ ] Type `WIDE`.
- [ ] Write down peaks 1 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 20 ms per division and peak detect.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `SLOW`.
- [ ] Write down peaks 2 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 1 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `COARSE`.
- [ ] Wait until it says PAUSE.
- [ ] Write down peaks 3 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 20 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `NEXT`.
- [ ] Write down peaks 4 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.

**Look**

- [ ] The scope drew a new line with every `SHOT` in the window.
- [ ] After `FINE UP` there are two kinds of lines: some stay flat, some fall after a few ms.

**Readings**

Meter and scope: the quiet level of the meter plus the height of the peak on the scope, plus the errors of both.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `expansion-A4-peak5-80` | TP5 | TP1 | 4.890 V | 5.25 V | |
| `expansion-A4-peak3-80` | TP6 | TP1 | 3.224 V | 3.60 V | |

<details><summary>Where to hold the probes: 2 pictures</summary>

`expansion-A4-peak5-80`<br><img src="pictures/reading-expansion-1.5-06.webp" width="460" alt="expansion-A4-peak5-80: red on TP5, black on TP1">

`expansion-A4-peak3-80`<br><img src="pictures/reading-expansion-1.5-07.webp" width="460" alt="expansion-A4-peak3-80: red on TP6, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `expansion-A4-peak5-80`, `expansion-A4-peak3-80`: Highest peak of all sweeps at 8.0 V without load.
  - **Too low:** This is less than the quiet level. Did you type only the height of the peak? Add the quiet level of the meter.
  - **Too high:** Stop. No U1 on this board. Save the pictures and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

</details>

**If it is not right**

- Only one kind of line after `FINE UP`: your t0 is wrong. Measure it again.
- A peak above a limit: stop. NO `U1` on this board. Save the pictures and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).
- Do not change `C119`, `C120` or `R166` to make it pass. No other value is approved.
- The window says `ERR output fault`: switch the EEG supply off, press RESET, start this sweep again. It comes again: do not use this module.
- The window says `STOPPED`: a line was lost. Start this sweep again.
- `ERR set T0 first`: after a RESET it has forgotten the number. Type it again.

<a id="expansion-A4-06"></a>

### 45. Expansion: all sweeps at 8.5 V, without load

**EXPANSION** · `expansion-A4-06` · about 30 min · measuring table

The supply comes back at the worst possible moments. No peak may pass the limits of `U1`.

These steps must be done and good: [Expansion: all sweeps at 8.0 V, without load](#expansion-A4-05).

> [!IMPORTANT]
> **Power on:** EEG 8.5 V, limit 100 mA. **Off:** EEG.

<img src="pictures/expansion-A3-04.webp" width="700" alt="Expansion, top side, marked: TP5, TP6">

> [!WARNING]
> - **On most scopes a new time base clears the picture.** So write the peaks down and save BEFORE each change. The highest of the four values counts. Type that one below.
> - Read a peak like this: quiet level from the meter, plus the height of the peak on the scope. Add the errors of both and half of the noise band.
> - DC coupling, 0.1 V per division, the quiet line in the middle. AC coupling gives wrong peaks.
> - With `SLOW` look 70 to 120 ms after the trigger. A slow peak there is allowed inside the limits: write down its height. `C120` cannot change it.
> - Take the level for `EXT TRIG` that you found in the step "Try the input EXT TRIG".
> - Without `EXT TRIG`: put probe 2 on the pulse, 1 V per division, zero line at the bottom edge, and trigger on it. Do the whole round for `TP5`. Then put probe 2 back on `TP6` and probe 1 on the pulse in the same way, and do the round again. It takes twice as long. **At the end probe 1 goes back on `TP5`.**
> - Each time a probe goes back on `TP5` or `TP6`: EEG supply on, mode AUTO, 0.1 V per division, quiet line in the middle. Then clear the screen and set mode NORMAL again.
> - Write down the longest real off time at which `U23` stayed on, and the shortest at which it switched off.

- [ ] Set 8.5 V.
- [ ] Trigger on the pulse, rising edge, level 1.5 V, mode NORMAL.
- [ ] Set infinite persistence and 1 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Set peak detect and the memory of your scope check.
- [ ] Type `T0` and your last number for 8.5 V in microseconds.
- [ ] Type `FINE UP`.
- [ ] Type `FINE DOWN`.
- [ ] Type `WIDE`.
- [ ] Write down peaks 1 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 20 ms per division and peak detect.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `SLOW`.
- [ ] Write down peaks 2 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 1 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `COARSE`.
- [ ] Wait until it says PAUSE.
- [ ] Write down peaks 3 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 20 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `NEXT`.
- [ ] Write down peaks 4 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.

**Look**

- [ ] The scope drew a new line with every `SHOT` in the window.
- [ ] After `FINE UP` there are two kinds of lines: some stay flat, some fall after a few ms.

**Readings**

Meter and scope: the quiet level of the meter plus the height of the peak on the scope, plus the errors of both.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `expansion-A4-peak5-85` | TP5 | TP1 | 4.890 V | 5.25 V | |
| `expansion-A4-peak3-85` | TP6 | TP1 | 3.224 V | 3.60 V | |

<details><summary>Where to hold the probes: 2 pictures</summary>

`expansion-A4-peak5-85`<br><img src="pictures/reading-expansion-1.5-06.webp" width="460" alt="expansion-A4-peak5-85: red on TP5, black on TP1">

`expansion-A4-peak3-85`<br><img src="pictures/reading-expansion-1.5-07.webp" width="460" alt="expansion-A4-peak3-85: red on TP6, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `expansion-A4-peak5-85`, `expansion-A4-peak3-85`: Highest peak of all sweeps at 8.5 V without load.
  - **Too low:** This is less than the quiet level. Did you type only the height of the peak? Add the quiet level of the meter.
  - **Too high:** Stop. No U1 on this board. Save the pictures and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

</details>

**If it is not right**

- Only one kind of line after `FINE UP`: your t0 is wrong. Measure it again.
- A peak above a limit: stop. NO `U1` on this board. Save the pictures and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).
- Do not change `C119`, `C120` or `R166` to make it pass. No other value is approved.
- The window says `ERR output fault`: switch the EEG supply off, press RESET, start this sweep again. It comes again: do not use this module.
- The window says `STOPPED`: a line was lost. Start this sweep again.
- `ERR set T0 first`: after a RESET it has forgotten the number. Type it again.

<a id="expansion-A4-07"></a>

### 46. Expansion: all sweeps at 9.0 V, without load

**EXPANSION** · `expansion-A4-07` · about 30 min · measuring table

The supply comes back at the worst possible moments. No peak may pass the limits of `U1`.

These steps must be done and good: [Expansion: all sweeps at 8.5 V, without load](#expansion-A4-06).

> [!IMPORTANT]
> **Power on:** EEG 9.0 V, limit 100 mA. **Off:** EEG.

<img src="pictures/expansion-A3-04.webp" width="700" alt="Expansion, top side, marked: TP5, TP6">

> [!WARNING]
> - **On most scopes a new time base clears the picture.** So write the peaks down and save BEFORE each change. The highest of the four values counts. Type that one below.
> - Read a peak like this: quiet level from the meter, plus the height of the peak on the scope. Add the errors of both and half of the noise band.
> - DC coupling, 0.1 V per division, the quiet line in the middle. AC coupling gives wrong peaks.
> - With `SLOW` look 70 to 120 ms after the trigger. A slow peak there is allowed inside the limits: write down its height. `C120` cannot change it.
> - Take the level for `EXT TRIG` that you found in the step "Try the input EXT TRIG".
> - Without `EXT TRIG`: put probe 2 on the pulse, 1 V per division, zero line at the bottom edge, and trigger on it. Do the whole round for `TP5`. Then put probe 2 back on `TP6` and probe 1 on the pulse in the same way, and do the round again. It takes twice as long. **At the end probe 1 goes back on `TP5`.**
> - Each time a probe goes back on `TP5` or `TP6`: EEG supply on, mode AUTO, 0.1 V per division, quiet line in the middle. Then clear the screen and set mode NORMAL again.
> - Write down the longest real off time at which `U23` stayed on, and the shortest at which it switched off.

- [ ] Set 9.0 V.
- [ ] Trigger on the pulse, rising edge, level 1.5 V, mode NORMAL.
- [ ] Set infinite persistence and 1 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Set peak detect and the memory of your scope check.
- [ ] Type `T0` and your last number for 9.0 V in microseconds.
- [ ] Type `FINE UP`.
- [ ] Type `FINE DOWN`.
- [ ] Type `WIDE`.
- [ ] Write down peaks 1 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 20 ms per division and peak detect.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `SLOW`.
- [ ] Write down peaks 2 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 1 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `COARSE`.
- [ ] Wait until it says PAUSE.
- [ ] Write down peaks 3 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 20 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `NEXT`.
- [ ] Write down peaks 4 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.

**Look**

- [ ] The scope drew a new line with every `SHOT` in the window.
- [ ] After `FINE UP` there are two kinds of lines: some stay flat, some fall after a few ms.

**Readings**

Meter and scope: the quiet level of the meter plus the height of the peak on the scope, plus the errors of both.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `expansion-A4-peak5-90` | TP5 | TP1 | 4.890 V | 5.25 V | |
| `expansion-A4-peak3-90` | TP6 | TP1 | 3.224 V | 3.60 V | |

<details><summary>Where to hold the probes: 2 pictures</summary>

`expansion-A4-peak5-90`<br><img src="pictures/reading-expansion-1.5-06.webp" width="460" alt="expansion-A4-peak5-90: red on TP5, black on TP1">

`expansion-A4-peak3-90`<br><img src="pictures/reading-expansion-1.5-07.webp" width="460" alt="expansion-A4-peak3-90: red on TP6, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `expansion-A4-peak5-90`, `expansion-A4-peak3-90`: Highest peak of all sweeps at 9.0 V without load.
  - **Too low:** This is less than the quiet level. Did you type only the height of the peak? Add the quiet level of the meter.
  - **Too high:** Stop. No U1 on this board. Save the pictures and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

</details>

**If it is not right**

- Only one kind of line after `FINE UP`: your t0 is wrong. Measure it again.
- A peak above a limit: stop. NO `U1` on this board. Save the pictures and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).
- Do not change `C119`, `C120` or `R166` to make it pass. No other value is approved.
- The window says `ERR output fault`: switch the EEG supply off, press RESET, start this sweep again. It comes again: do not use this module.
- The window says `STOPPED`: a line was lost. Start this sweep again.
- `ERR set T0 first`: after a RESET it has forgotten the number. Type it again.

<a id="expansion-A4-07b"></a>

### 47. Expansion: t0 again, with load

**EXPANSION** · `expansion-A4-07b` · about 15 min · measuring table

The load changes t0. The next three sweeps need the right number.

These steps must be done and good: [Expansion: all sweeps at 9.0 V, without load](#expansion-A4-07).

> [!IMPORTANT]
> **Power on:** EEG 8.0 V to 9.0 V, limit 100 mA. **Off:** EEG. The lines of this step also use 5 V and 8.5 V. The current limit stays.

<img src="pictures/expansion-A4-07b.webp" width="700" alt="Expansion, top side, marked: R157, TP6, TP5, picture 1 of 2">
<img src="pictures/expansion-A4-02-2.webp" width="700" alt="Expansion, top side, marked: R157, TP6, TP5, picture 2 of 2">

> [!WARNING]
> - t0 is the time from the opening of the supply to the sharp step at `R157`.
> - Take the level for `EXT TRIG` that you found in the step "Try the input EXT TRIG".
> - Without `EXT TRIG`: put probe 1 on the pulse line for this step, and back on `TP5` when the supply is off at the end.
> - Look at both settings at the end: with 0.5 V per division you cannot see a peak.

- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Clip the load `5 V`, 330 ohm, from `TP5` to `TP1`.
- [ ] Clip the load `3.3 V`, 680 ohm, from `TP6` to `TP1`.
- [ ] Put probe 2 on `R157`.
- [ ] Set 0.5 V per division for both probes, trigger mode AUTO, both zero lines at the bottom edge.
- [ ] Stop infinite persistence.
- [ ] Trigger on the pulse, falling edge, level 1.5 V, mode NORMAL.
- [ ] Set 200 us per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Set 8.0 V.
- [ ] Switch the EEG supply on.
- [ ] Type `REPEAT 20000 3`.
- [ ] Read t0 with the cursors, to 5 us.
- [ ] Do the same at 8.5 V.
- [ ] Do the same at 9.0 V.
- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Put probe 2 on `TP6`.
- [ ] Switch the EEG supply on.
- [ ] Set 0.1 V per division for both probes, trigger mode AUTO.
- [ ] Move both lines until their quiet levels lie in the middle of the picture.

**Readings**

Read the time.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `expansion-A4-t0-80L` | R157.1 | TP1 | 70 us | 1.8 ms | |
| `expansion-A4-t0-85L` | R157.1 | TP1 | 70 us | 1.8 ms | |
| `expansion-A4-t0-90L` | R157.1 | TP1 | 70 us | 1.8 ms | |

<details><summary>Where to hold the probes: 2 pictures</summary>

`expansion-A4-t0-80L`, `expansion-A4-t0-85L`, `expansion-A4-t0-90L`<br><img src="pictures/reading-expansion-A3-jump.webp" width="460" alt="expansion-A4-t0-80L, expansion-A4-t0-85L, expansion-A4-t0-90L: red on R157.1, black on TP1">

`expansion-A4-t0-80L`, `expansion-A4-t0-85L`, `expansion-A4-t0-90L`<br><img src="pictures/reading-expansion-A3-jump-2.webp" width="460" alt="expansion-A4-t0-80L, expansion-A4-t0-85L, expansion-A4-t0-90L: red on R157.1, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `expansion-A4-t0-80L`: t0 at 8.0 V with load.
  - **Too low:** Stop. EEG supply off. Less than 70 us is not expected, and the pulse source does not take it. Look for the cause.
  - **Too high:** You cannot see so much in this picture. Look at the 200 us per division and at the trigger. Measure again. If it stays: stop and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).
- `expansion-A4-t0-85L`: t0 at 8.5 V with load.
  - **Too low:** Stop. EEG supply off. Less than 70 us is not expected, and the pulse source does not take it. Look for the cause.
  - **Too high:** You cannot see so much in this picture. Look at the 200 us per division and at the trigger. Measure again. If it stays: stop and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).
- `expansion-A4-t0-90L`: t0 at 9.0 V with load.
  - **Too low:** Stop. EEG supply off. Less than 70 us is not expected, and the pulse source does not take it. Look for the cause.
  - **Too high:** You cannot see so much in this picture. Look at the 200 us per division and at the trigger. Measure again. If it stays: stop and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

</details>

**If it is not right**

- No step at all: look at the connection of PULSE and the off time.
- Below 70 us is not expected: stop and look for the cause.

<a id="expansion-A4-08"></a>

### 48. Expansion: all sweeps at 8.0 V, with load

**EXPANSION** · `expansion-A4-08` · about 30 min · measuring table

The supply comes back at the worst possible moments. No peak may pass the limits of `U1`.

These steps must be done and good: [Expansion: t0 again, with load](#expansion-A4-07b).

> [!IMPORTANT]
> **Power on:** EEG 8.0 V, limit 100 mA. **Off:** EEG.

<img src="pictures/expansion-A3-04.webp" width="700" alt="Expansion, top side, marked: TP5, TP6">

> [!WARNING]
> - **On most scopes a new time base clears the picture.** So write the peaks down and save BEFORE each change. The highest of the four values counts. Type that one below.
> - Read a peak like this: quiet level from the meter, plus the height of the peak on the scope. Add the errors of both and half of the noise band.
> - DC coupling, 0.1 V per division, the quiet line in the middle. AC coupling gives wrong peaks.
> - With `SLOW` look 70 to 120 ms after the trigger. A slow peak there is allowed inside the limits: write down its height. `C120` cannot change it.
> - Take the level for `EXT TRIG` that you found in the step "Try the input EXT TRIG".
> - Without `EXT TRIG`: put probe 2 on the pulse, 1 V per division, zero line at the bottom edge, and trigger on it. Do the whole round for `TP5`. Then put probe 2 back on `TP6` and probe 1 on the pulse in the same way, and do the round again. It takes twice as long. **At the end probe 1 goes back on `TP5`.**
> - Each time a probe goes back on `TP5` or `TP6`: EEG supply on, mode AUTO, 0.1 V per division, quiet line in the middle. Then clear the screen and set mode NORMAL again.
> - Write down the longest real off time at which `U23` stayed on, and the shortest at which it switched off.

- [ ] Set 8.0 V.
- [ ] Trigger on the pulse, rising edge, level 1.5 V, mode NORMAL.
- [ ] Set infinite persistence and 1 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Set peak detect and the memory of your scope check.
- [ ] Type `T0` and your last number for 8.0 V in microseconds.
- [ ] Type `FINE UP`.
- [ ] Type `FINE DOWN`.
- [ ] Type `WIDE`.
- [ ] Write down peaks 1 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 20 ms per division and peak detect.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `SLOW`.
- [ ] Write down peaks 2 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 1 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `COARSE`.
- [ ] Wait until it says PAUSE.
- [ ] Write down peaks 3 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 20 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `NEXT`.
- [ ] Write down peaks 4 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.

**Look**

- [ ] The scope drew a new line with every `SHOT` in the window.
- [ ] After `FINE UP` there are two kinds of lines: some stay flat, some fall after a few ms.

**Readings**

Meter and scope: the quiet level of the meter plus the height of the peak on the scope, plus the errors of both.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `expansion-A4-peak5-80L` | TP5 | TP1 | 4.890 V | 5.25 V | |
| `expansion-A4-peak3-80L` | TP6 | TP1 | 3.224 V | 3.60 V | |

<details><summary>Where to hold the probes: 2 pictures</summary>

`expansion-A4-peak5-80L`<br><img src="pictures/reading-expansion-1.5-06.webp" width="460" alt="expansion-A4-peak5-80L: red on TP5, black on TP1">

`expansion-A4-peak3-80L`<br><img src="pictures/reading-expansion-1.5-07.webp" width="460" alt="expansion-A4-peak3-80L: red on TP6, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `expansion-A4-peak5-80L`, `expansion-A4-peak3-80L`: Highest peak of all sweeps at 8.0 V with load.
  - **Too low:** This is less than the quiet level. Did you type only the height of the peak? Add the quiet level of the meter.
  - **Too high:** Stop. No U1 on this board. Save the pictures and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

</details>

**If it is not right**

- Only one kind of line after `FINE UP`: your t0 is wrong. Measure it again.
- A peak above a limit: stop. NO `U1` on this board. Save the pictures and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).
- Do not change `C119`, `C120` or `R166` to make it pass. No other value is approved.
- The window says `ERR output fault`: switch the EEG supply off, press RESET, start this sweep again. It comes again: do not use this module.
- The window says `STOPPED`: a line was lost. Start this sweep again.
- `ERR set T0 first`: after a RESET it has forgotten the number. Type it again.

<a id="expansion-A4-09"></a>

### 49. Expansion: all sweeps at 8.5 V, with load

**EXPANSION** · `expansion-A4-09` · about 30 min · measuring table

The supply comes back at the worst possible moments. No peak may pass the limits of `U1`.

These steps must be done and good: [Expansion: all sweeps at 8.0 V, with load](#expansion-A4-08).

> [!IMPORTANT]
> **Power on:** EEG 8.5 V, limit 100 mA. **Off:** EEG.

<img src="pictures/expansion-A3-04.webp" width="700" alt="Expansion, top side, marked: TP5, TP6">

> [!WARNING]
> - **On most scopes a new time base clears the picture.** So write the peaks down and save BEFORE each change. The highest of the four values counts. Type that one below.
> - Read a peak like this: quiet level from the meter, plus the height of the peak on the scope. Add the errors of both and half of the noise band.
> - DC coupling, 0.1 V per division, the quiet line in the middle. AC coupling gives wrong peaks.
> - With `SLOW` look 70 to 120 ms after the trigger. A slow peak there is allowed inside the limits: write down its height. `C120` cannot change it.
> - Take the level for `EXT TRIG` that you found in the step "Try the input EXT TRIG".
> - Without `EXT TRIG`: put probe 2 on the pulse, 1 V per division, zero line at the bottom edge, and trigger on it. Do the whole round for `TP5`. Then put probe 2 back on `TP6` and probe 1 on the pulse in the same way, and do the round again. It takes twice as long. **At the end probe 1 goes back on `TP5`.**
> - Each time a probe goes back on `TP5` or `TP6`: EEG supply on, mode AUTO, 0.1 V per division, quiet line in the middle. Then clear the screen and set mode NORMAL again.
> - Write down the longest real off time at which `U23` stayed on, and the shortest at which it switched off.

- [ ] Set 8.5 V.
- [ ] Trigger on the pulse, rising edge, level 1.5 V, mode NORMAL.
- [ ] Set infinite persistence and 1 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Set peak detect and the memory of your scope check.
- [ ] Type `T0` and your last number for 8.5 V in microseconds.
- [ ] Type `FINE UP`.
- [ ] Type `FINE DOWN`.
- [ ] Type `WIDE`.
- [ ] Write down peaks 1 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 20 ms per division and peak detect.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `SLOW`.
- [ ] Write down peaks 2 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 1 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `COARSE`.
- [ ] Wait until it says PAUSE.
- [ ] Write down peaks 3 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 20 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `NEXT`.
- [ ] Write down peaks 4 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.

**Look**

- [ ] The scope drew a new line with every `SHOT` in the window.
- [ ] After `FINE UP` there are two kinds of lines: some stay flat, some fall after a few ms.

**Readings**

Meter and scope: the quiet level of the meter plus the height of the peak on the scope, plus the errors of both.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `expansion-A4-peak5-85L` | TP5 | TP1 | 4.890 V | 5.25 V | |
| `expansion-A4-peak3-85L` | TP6 | TP1 | 3.224 V | 3.60 V | |

<details><summary>Where to hold the probes: 2 pictures</summary>

`expansion-A4-peak5-85L`<br><img src="pictures/reading-expansion-1.5-06.webp" width="460" alt="expansion-A4-peak5-85L: red on TP5, black on TP1">

`expansion-A4-peak3-85L`<br><img src="pictures/reading-expansion-1.5-07.webp" width="460" alt="expansion-A4-peak3-85L: red on TP6, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `expansion-A4-peak5-85L`, `expansion-A4-peak3-85L`: Highest peak of all sweeps at 8.5 V with load.
  - **Too low:** This is less than the quiet level. Did you type only the height of the peak? Add the quiet level of the meter.
  - **Too high:** Stop. No U1 on this board. Save the pictures and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

</details>

**If it is not right**

- Only one kind of line after `FINE UP`: your t0 is wrong. Measure it again.
- A peak above a limit: stop. NO `U1` on this board. Save the pictures and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).
- Do not change `C119`, `C120` or `R166` to make it pass. No other value is approved.
- The window says `ERR output fault`: switch the EEG supply off, press RESET, start this sweep again. It comes again: do not use this module.
- The window says `STOPPED`: a line was lost. Start this sweep again.
- `ERR set T0 first`: after a RESET it has forgotten the number. Type it again.

<a id="expansion-A4-10"></a>

### 50. Expansion: all sweeps at 9.0 V, with load

**EXPANSION** · `expansion-A4-10` · about 30 min · measuring table

The supply comes back at the worst possible moments. No peak may pass the limits of `U1`.

These steps must be done and good: [Expansion: all sweeps at 8.5 V, with load](#expansion-A4-09).

> [!IMPORTANT]
> **Power on:** EEG 9.0 V, limit 100 mA. **Off:** EEG.

<img src="pictures/expansion-A3-04.webp" width="700" alt="Expansion, top side, marked: TP5, TP6">

> [!WARNING]
> - **On most scopes a new time base clears the picture.** So write the peaks down and save BEFORE each change. The highest of the four values counts. Type that one below.
> - Read a peak like this: quiet level from the meter, plus the height of the peak on the scope. Add the errors of both and half of the noise band.
> - DC coupling, 0.1 V per division, the quiet line in the middle. AC coupling gives wrong peaks.
> - With `SLOW` look 70 to 120 ms after the trigger. A slow peak there is allowed inside the limits: write down its height. `C120` cannot change it.
> - Take the level for `EXT TRIG` that you found in the step "Try the input EXT TRIG".
> - Without `EXT TRIG`: put probe 2 on the pulse, 1 V per division, zero line at the bottom edge, and trigger on it. Do the whole round for `TP5`. Then put probe 2 back on `TP6` and probe 1 on the pulse in the same way, and do the round again. It takes twice as long. **At the end probe 1 goes back on `TP5`.**
> - Each time a probe goes back on `TP5` or `TP6`: EEG supply on, mode AUTO, 0.1 V per division, quiet line in the middle. Then clear the screen and set mode NORMAL again.
> - Write down the longest real off time at which `U23` stayed on, and the shortest at which it switched off.

- [ ] Set 9.0 V.
- [ ] Trigger on the pulse, rising edge, level 1.5 V, mode NORMAL.
- [ ] Set infinite persistence and 1 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Set peak detect and the memory of your scope check.
- [ ] Type `T0` and your last number for 9.0 V in microseconds.
- [ ] Type `FINE UP`.
- [ ] Type `FINE DOWN`.
- [ ] Type `WIDE`.
- [ ] Write down peaks 1 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 20 ms per division and peak detect.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `SLOW`.
- [ ] Write down peaks 2 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 1 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `COARSE`.
- [ ] Wait until it says PAUSE.
- [ ] Write down peaks 3 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 20 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `NEXT`.
- [ ] Write down peaks 4 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.

**Look**

- [ ] The scope drew a new line with every `SHOT` in the window.
- [ ] After `FINE UP` there are two kinds of lines: some stay flat, some fall after a few ms.

**Readings**

Meter and scope: the quiet level of the meter plus the height of the peak on the scope, plus the errors of both.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `expansion-A4-peak5-90L` | TP5 | TP1 | 4.890 V | 5.25 V | |
| `expansion-A4-peak3-90L` | TP6 | TP1 | 3.224 V | 3.60 V | |

<details><summary>Where to hold the probes: 2 pictures</summary>

`expansion-A4-peak5-90L`<br><img src="pictures/reading-expansion-1.5-06.webp" width="460" alt="expansion-A4-peak5-90L: red on TP5, black on TP1">

`expansion-A4-peak3-90L`<br><img src="pictures/reading-expansion-1.5-07.webp" width="460" alt="expansion-A4-peak3-90L: red on TP6, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `expansion-A4-peak5-90L`, `expansion-A4-peak3-90L`: Highest peak of all sweeps at 9.0 V with load.
  - **Too low:** This is less than the quiet level. Did you type only the height of the peak? Add the quiet level of the meter.
  - **Too high:** Stop. No U1 on this board. Save the pictures and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

</details>

**If it is not right**

- Only one kind of line after `FINE UP`: your t0 is wrong. Measure it again.
- A peak above a limit: stop. NO `U1` on this board. Save the pictures and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).
- Do not change `C119`, `C120` or `R166` to make it pass. No other value is approved.
- The window says `ERR output fault`: switch the EEG supply off, press RESET, start this sweep again. It comes again: do not use this module.
- The window says `STOPPED`: a line was lost. Start this sweep again.
- `ERR set T0 first`: after a RESET it has forgotten the number. Type it again.

<a id="expansion-A4-11"></a>

### 51. Expansion: real contacts

**EXPANSION** · `expansion-A4-11` · about 25 min · measuring table

A real plug bounces in its own way.

These steps must be done and good: [Expansion: all sweeps at 9.0 V, with load](#expansion-A4-10).

> [!IMPORTANT]
> **Power on:** EEG 8.5 V, limit 100 mA. **Off:** EEG.

<img src="pictures/expansion-A3-04.webp" width="700" alt="Expansion, top side, marked: TP5, TP6">

> [!WARNING]
> - The pulse is gone: with `EXT TRIG` the scope shows nothing now.
> - The trigger is `TP5` itself. `TP6` is up before it, so the trigger point stays in the middle here.
> - Every time you push the plug in, a new picture must appear. Only the last five times it may stay empty: then no peak stood more than 0.10 V above the quiet line.
> - Write the peaks down before you change the time base. The highest value counts.
> - Touch only the plastic of the plug.
> - Only the red plug moves.
> - Read a peak like this: quiet level from the meter, plus the height of the peak on the scope. Add the errors of both and half of the noise band.
> - DC coupling, 0.1 V per division, the quiet line in the middle. AC coupling gives wrong peaks.

- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Take both loads off.
- [ ] Plug the lead straight into the supply, without the interrupter.
- [ ] Set the trigger to probe 1 (`TP5`), rising edge, level 4.7 V, mode NORMAL.
- [ ] Set infinite persistence.
- [ ] Switch the supply on, 8.5 V.
- [ ] Set 1 ms per division.
- [ ] Put the trigger point in the middle of the picture.
- [ ] Set peak detect and the memory of your scope check.
- [ ] Pull the red 4 mm plug.
- [ ] Push it in again.
- [ ] Do this ten times.
- [ ] Write down peaks 1 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set 20 ms per division.
- [ ] Put the trigger point in the middle of the picture.
- [ ] Do it ten more times.
- [ ] Lower the voltage slowly from 8.5 V to 5 V.
- [ ] Raise it slowly again.
- [ ] Do this five times.
- [ ] Write down peaks 2 of `TP5` and `TP6`.
- [ ] Save the picture of the scope.
- [ ] Set the trigger level 0.10 V above the quiet line of `TP5` on the screen.
- [ ] Clear the screen.
- [ ] Pull the red plug.
- [ ] Push it in again.
- [ ] Do this five times.
- [ ] Look: a picture that appears now is a peak.
- [ ] Read its height.
- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.

**Readings**

Meter and scope: the quiet level of the meter plus the height of the peak on the scope, plus the errors of both.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `expansion-A4-contact5` | TP5 | TP1 | 4.890 V | 5.25 V | |
| `expansion-A4-contact3` | TP6 | TP1 | 3.224 V | 3.60 V | |

<details><summary>Where to hold the probes: 2 pictures</summary>

`expansion-A4-contact5`<br><img src="pictures/reading-expansion-1.5-06.webp" width="460" alt="expansion-A4-contact5: red on TP5, black on TP1">

`expansion-A4-contact3`<br><img src="pictures/reading-expansion-1.5-07.webp" width="460" alt="expansion-A4-contact3: red on TP6, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `expansion-A4-contact5`, `expansion-A4-contact3`: A plug that is pulled and pushed does no harm.
  - **Too low:** This is less than the quiet level. Did you type only the height of the peak? Add the quiet level of the meter.
  - **Too high:** Stop. No U1 on this board. Save the pictures and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

</details>

**If it is not right**

- No new picture: look at the trigger. It is `TP5`, not `EXT TRIG`.
- A peak above a limit: stop. No `U1` on this board. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

<a id="expansion-A5-01"></a>

### 52. Expansion: no current flows backwards

**EXPANSION** · `expansion-A5-01` · about 30 min · measuring table

If the output is higher than the input, current flows backwards through the regulator and can damage it.

These steps must be done and good: [Expansion: real contacts](#expansion-A4-11).

> [!IMPORTANT]
> **Power on:** EEG 8.5 V, limit 100 mA. **Off:** EEG.

<img src="pictures/expansion-A5-01.webp" width="700" alt="Expansion, top side, marked: TP5, TP6, C20, C22, picture 1 of 2">
<img src="pictures/expansion-A5-01-2.webp" width="700" alt="Expansion, top side, marked: TP5, TP6, C20, C22, picture 2 of 2">

> [!WARNING]
> - Both clips stay on `TP1`. Subtract the two channels in the scope.
> - At first `C20` stands at the top edge or above it. Only the time counts in which both lines are in the picture.
> - With `EXT TRIG`: the level from your notebook. Without it: trigger on probe 2, falling edge, level 7 V.
> - Subtract the first difference from your result. Add the error of the scope.
> - Do not slip with the probe on `C20` and `C22`. They carry the supply.

- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Put the interrupter back into the red lead, as in step A3-01.
- [ ] Stop infinite persistence and peak detect.
- [ ] Set trigger mode AUTO, 1 V per division, both zero lines at the bottom edge.
- [ ] Let the scope subtract: probe 1 minus probe 2.
- [ ] Set 0.2 V per division for the difference, its zero in the middle.
- [ ] Switch the supply on, 8.5 V.
- [ ] Put both probes on `TP5`.
- [ ] Write down their difference.
- [ ] Move probe 2 to `C20`, lower pad.
- [ ] Round 1: trigger on the falling edge of the pulse, level 1.5 V, mode NORMAL.
- [ ] Set 20 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Type `REPEAT 20000 3`.
- [ ] Read the largest value of the difference.
- [ ] Round 2: trigger on probe 2, falling edge, level 5 V, single picture.
- [ ] Press SINGLE on the scope.
- [ ] Switch the EEG supply off once.
- [ ] Read the largest value again: the bigger one of the two counts.
- [ ] Switch the EEG supply on.
- [ ] Do both rounds with probe 1 on `TP6` and probe 2 on `C22`, lower pad.
- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.

**Readings**

Scope, two probes: probe 1 on the first point, probe 2 on the second. Both ground clips on TP1. The scope subtracts.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `expansion-A5-5` | TP5 minus C20.1<br><sub>The largest value, with its sign. The supply must go off in the picture.</sub> | TP1 | no lower limit | 0.25 V | |
| `expansion-A5-3` | TP6 minus C22.1<br><sub>The largest value, with its sign. The supply must go off in the picture.</sub> | TP1 | no lower limit | 0.25 V | |

<details><summary>Where to hold the probes: 4 pictures</summary>

`expansion-A5-5`<br><img src="pictures/reading-expansion-A5-5.webp" width="460" alt="expansion-A5-5: red on TP5 minus C20.1, black on TP1">

`expansion-A5-5`<br><img src="pictures/reading-expansion-A5-5-2.webp" width="460" alt="expansion-A5-5: red on TP5 minus C20.1, black on TP1">

`expansion-A5-3`<br><img src="pictures/reading-expansion-A5-3.webp" width="460" alt="expansion-A5-3: red on TP6 minus C22.1, black on TP1">

`expansion-A5-3`<br><img src="pictures/reading-expansion-A5-3-2.webp" width="460" alt="expansion-A5-3: red on TP6 minus C22.1, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `expansion-A5-5`: No reverse voltage at U2, without load.
  - **Too high:** Stop. Look at D19 and D21. Then ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).
- `expansion-A5-3`: No reverse voltage at U3, without load.
  - **Too high:** Stop. Look at D20 and D22. Then ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

</details>

**If it is not right**

- More than the limit: stop. Look at `D19`, `D20`, `D21` and `D22`: right way round, good joints.

<a id="expansion-A5-01b"></a>

### 53. Expansion: no current flows backwards, with load

**EXPANSION** · `expansion-A5-01b` · about 20 min · measuring table

With load the voltages fall faster and in another order.

These steps must be done and good: [Expansion: no current flows backwards](#expansion-A5-01).

> [!IMPORTANT]
> **Power on:** EEG 8.5 V, limit 100 mA. **Off:** EEG.

<img src="pictures/expansion-A5-01.webp" width="700" alt="Expansion, top side, marked: TP5, TP6, C20, C22, picture 1 of 2">
<img src="pictures/expansion-A5-01-2.webp" width="700" alt="Expansion, top side, marked: TP5, TP6, C20, C22, picture 2 of 2">

> [!WARNING]
> - Volts per division, time and the difference line of the scope stay as in the step before.
> - With `EXT TRIG`: the level from your notebook. Without it: trigger on probe 2, falling edge, level 7 V.
> - Subtract the difference between the two channels from your result, as before.
> - Do not slip with the probe on `C20` and `C22`. They carry the supply.

- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Clip the load `5 V`, 330 ohm, from `TP5` to `TP1`.
- [ ] Clip the load `3.3 V`, 680 ohm, from `TP6` to `TP1`.
- [ ] Put probe 1 back on `TP5` and probe 2 back on `C20`, lower pad.
- [ ] Switch the EEG supply on.
- [ ] Round 1: trigger on the falling edge of the pulse, level 1.5 V, mode NORMAL.
- [ ] Type `REPEAT 20000 3`.
- [ ] Read the largest value of the difference.
- [ ] Round 2: trigger on probe 2, falling edge, level 5 V, single picture.
- [ ] Press SINGLE on the scope.
- [ ] Switch the EEG supply off once.
- [ ] Read the largest value again: the bigger one of the two counts.
- [ ] Switch the EEG supply on.
- [ ] Do both rounds with probe 1 on `TP6` and probe 2 on `C22`, lower pad.
- [ ] Hide the line of the difference.
- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.

**Readings**

Scope, two probes: probe 1 on the first point, probe 2 on the second. Both ground clips on TP1. The scope subtracts.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `expansion-A5-5L` | TP5 minus C20.1<br><sub>The largest value, with its sign. The supply must go off in the picture.</sub> | TP1 | no lower limit | 0.25 V | |
| `expansion-A5-3L` | TP6 minus C22.1<br><sub>The largest value, with its sign. The supply must go off in the picture.</sub> | TP1 | no lower limit | 0.25 V | |

<details><summary>Where to hold the probes: 4 pictures</summary>

`expansion-A5-5L`<br><img src="pictures/reading-expansion-A5-5.webp" width="460" alt="expansion-A5-5L: red on TP5 minus C20.1, black on TP1">

`expansion-A5-5L`<br><img src="pictures/reading-expansion-A5-5-2.webp" width="460" alt="expansion-A5-5L: red on TP5 minus C20.1, black on TP1">

`expansion-A5-3L`<br><img src="pictures/reading-expansion-A5-3.webp" width="460" alt="expansion-A5-3L: red on TP6 minus C22.1, black on TP1">

`expansion-A5-3L`<br><img src="pictures/reading-expansion-A5-3-2.webp" width="460" alt="expansion-A5-3L: red on TP6 minus C22.1, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `expansion-A5-5L`: No reverse voltage at U2, with load.
  - **Too high:** Stop. Look at D19 and D21. Then ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).
- `expansion-A5-3L`: No reverse voltage at U3, with load.
  - **Too high:** Stop. Look at D20 and D22. Then ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

</details>

**If it is not right**

- More than the limit: stop. Look at `D19`, `D20`, `D21` and `D22`: right way round, good joints.

<a id="expansion-A5-02"></a>

### 54. Expansion: end of the test

**EXPANSION** · `expansion-A5-02` · about 15 min · measuring table

The result decides if this board may ever get its `U1`.

These steps must be done and good: [Expansion: no current flows backwards, with load](#expansion-A5-01b).

> [!WARNING]
> - The result counts only for this board. The other board needs its own Test A.

- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Type `q` in the pulse window.
- [ ] Take off all clips and leads.
- [ ] Take off the loads.
- [ ] Save the scope files on a USB stick.
- [ ] Write PASSED or NOT PASSED for gate F-01 into the notebook.

**Look**

- [ ] Every reading of Test A of this board is GOOD.
- [ ] Files, date, temperature and instruments are written down.

**If it is not right**

- One STOP: this board goes no further. Write down what happened. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

<a id="test-a-07"></a>

### 55. Before you leave the measuring table

`test-a-07` · about 20 min · measuring table

The next time at the instruments may be weeks away.

- [ ] Do the step "Check the 5 V of the carrier" now, if it is still open.
- [ ] Unplug the module.
- [ ] Pack with the same list as in the morning.
- [ ] Put both boards into their boxes.

**Look**

- [ ] The step [Check the 5 V of the carrier](06-carrier.md#carrier-37) is done.
- [ ] Nothing lies on the table.

<a id="base-A6-01"></a>

### 56. Base: take off the hooks

**BASE** · `base-A6-01` · about 20 min · soldering table

From now on nothing may stand out of the board.

These steps must be done and good: [Base: end of the test](#base-A5-02).

<img src="pictures/base-A6-01.webp" width="700" alt="Base, top side, marked: TP5, TP6, TP20, C119, R157">

> [!WARNING]
> - Do not pull a hook that is still cold. The pad comes off.

- [ ] Heat the hook on `TP5`.
- [ ] Lift it off with the tweezers.
- [ ] Do the same with `TP6` and `TP20`.
- [ ] Do the same with `C119` and `R157`.
- [ ] Take the wire off the tail of `SW1`.
- [ ] Clean the pads with braid.
- [ ] Clean the board with alcohol, above all around `U23`.
- [ ] Look at `C119`, `C120` and `R157` with the magnifier.

**Look**

- [ ] All five hooks are off.
- [ ] `C119` and `C120` are still in their places with good joints.

<a id="base-A6-02"></a>

### 57. Base: repeat the readings of the power section

**BASE** · `base-A6-02` · about 20 min · soldering table

Taking off the hooks can loosen a part. `C120` is the one that must not be loose.

These steps must be done and good: [Base: take off the hooks](#base-A6-01).

<img src="pictures/base-A6-02.webp" width="700" alt="Base, top side, marked: U23, picture 1 of 2">
<img src="pictures/base-1.5-06-2.webp" width="700" alt="Base, top side, marked: U23, picture 2 of 2">

- [ ] Take off the shunt.
- [ ] Take the first 8 readings again.
- [ ] Set the meter to diode test.
- [ ] Take the last four readings: twice at `D10`, then at `D19` and `D20`.
- [ ] Compare them all with the first ones.

How to do it: [Measuring without power](techniques.md#measure), [film](films/measure.mp4).

**Readings**

Meter: resistance, power off. Meter: diode test, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-A6-01` | U23.3<br><sub>The same place as base-1.5-01. Compare with that number.</sub> | TP1 | 14.11 kohm | 14.49 kohm | |
| `base-A6-02` | U23.3<br><sub>The same place as base-1.5-02. Compare with that number.</sub> | SW1.2 | 45.97 kohm | 48.04 kohm | |
| `base-A6-03` | U23.7<br><sub>The same place as base-1.5-03. Compare with that number.</sub> | TP1 | 93.21 kohm | 97.41 kohm | |
| `base-A6-04` | U23.2<br><sub>The unpowered chip may lower this one. Compare with step 1.1 and with the second board. The same place as base-1.5-04. Compare with that number.</sub> | TP1 | 2.347 Mohm | 2.453 Mohm | |
| `base-A6-05` | SW1.2<br><sub>The same place as base-1.5-05. Compare with that number.</sub> | TP1 | 60.09 kohm | 62.53 kohm | |
| `base-A6-06` | TP5<br><sub>The same place as base-1.5-06. Compare with that number.</sub> | TP1 | 244 ohm | 255 ohm | |
| `base-A6-07` | TP6<br><sub>The same place as base-1.5-07. Compare with that number.</sub> | TP1 | 489.1 ohm | 511.1 ohm | |
| `base-A6-08` | TP20<br><sub>Not steady: C118 charges and the chips draw a little. The same place as base-1.5-08. Compare with that number.</sub> | TP1 | 20 kohm | open (OL) | |
| `base-A6-09` | J12.1<br><sub>Diode mode. The same place as base-1.5-09. Compare with that number.</sub> | SW1.1 | 0.15 V | 0.45 V | |
| `base-A6-10` | SW1.1<br><sub>Diode mode. The same place as base-1.5-10. Compare with that number.</sub> | J12.1 | open (OL) | no number | |
| `base-A6-D19` | TP5<br><sub>Diode mode. Black goes to the LOWER pad of `C20`. The same place as base-1.5-D19. Compare with that number.</sub> | C20.1 | 0.05 V | 0.45 V | |
| `base-A6-D20` | TP6<br><sub>Diode mode. Black goes to the LOWER pad of `C22`. The same place as base-1.5-D20. Compare with that number.</sub> | C22.1 | 0.05 V | 0.45 V | |

<details><summary>Where to hold the probes: 18 pictures</summary>

`base-A6-01`<br><img src="pictures/reading-base-1.5-01.webp" width="460" alt="base-A6-01: red on U23.3, black on TP1">

`base-A6-01`<br><img src="pictures/reading-base-1.5-01-2.webp" width="460" alt="base-A6-01: red on U23.3, black on TP1">

`base-A6-02`<br><img src="pictures/reading-base-1.5-02.webp" width="460" alt="base-A6-02: red on U23.3, black on SW1.2">

`base-A6-03`<br><img src="pictures/reading-base-1.5-03.webp" width="460" alt="base-A6-03: red on U23.7, black on TP1">

`base-A6-03`<br><img src="pictures/reading-base-1.5-03-2.webp" width="460" alt="base-A6-03: red on U23.7, black on TP1">

`base-A6-04`<br><img src="pictures/reading-base-1.5-04.webp" width="460" alt="base-A6-04: red on U23.2, black on TP1">

`base-A6-04`<br><img src="pictures/reading-base-1.5-04-2.webp" width="460" alt="base-A6-04: red on U23.2, black on TP1">

`base-A6-05`<br><img src="pictures/reading-base-1.5-05.webp" width="460" alt="base-A6-05: red on SW1.2, black on TP1">

`base-A6-05`<br><img src="pictures/reading-base-1.5-05-2.webp" width="460" alt="base-A6-05: red on SW1.2, black on TP1">

`base-A6-06`<br><img src="pictures/reading-base-1.5-06.webp" width="460" alt="base-A6-06: red on TP5, black on TP1">

`base-A6-07`<br><img src="pictures/reading-base-1.5-07.webp" width="460" alt="base-A6-07: red on TP6, black on TP1">

`base-A6-08`<br><img src="pictures/reading-base-1.5-08.webp" width="460" alt="base-A6-08: red on TP20, black on TP1">

`base-A6-09`<br><img src="pictures/reading-base-1.5-09.webp" width="460" alt="base-A6-09: red on J12.1, black on SW1.1">

`base-A6-10`<br><img src="pictures/reading-base-1.5-10.webp" width="460" alt="base-A6-10: red on SW1.1, black on J12.1">

`base-A6-D19`<br><img src="pictures/reading-base-1.5-D19.webp" width="460" alt="base-A6-D19: red on TP5, black on C20.1">

`base-A6-D19`<br><img src="pictures/reading-base-1.5-D19-2.webp" width="460" alt="base-A6-D19: red on TP5, black on C20.1">

`base-A6-D20`<br><img src="pictures/reading-base-1.5-D20.webp" width="460" alt="base-A6-D20: red on TP6, black on C22.1">

`base-A6-D20`<br><img src="pictures/reading-base-1.5-D20-2.webp" width="460" alt="base-A6-D20: red on TP6, black on C22.1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-A6-01`: R156 with U23 fitted, pins 2 to 3 not bridged.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge beside R156 and between the legs of U23. Then check that R156 came from the right bag.
  - **Too high:** A joint of R156 is bad, or R156 came from the wrong bag.
  - **Open:** A joint of R156 is open, or a probe does not touch.
- `base-A6-02`: R155 with U23 fitted, pins 3 to 4 not bridged.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge beside R155 and between the legs of U23. Then check that R155 came from the right bag.
  - **Too high:** A joint of R155 is bad, or R155 came from the wrong bag.
  - **Open:** A joint of R155 is open, or a probe does not touch.
- `base-A6-03`: R158 with U23 fitted, pins 7 to 8 not bridged.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge beside R158 and between the legs of U23. Then check that R158 came from the right bag.
  - **Too high:** A joint of R158 is bad, or R158 came from the wrong bag.
  - **Open:** A joint of R158 is open, or a probe does not touch.
- `base-A6-04`: R166 with U23 fitted, pins 1 to 2 not bridged.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge beside R166 and between the legs of U23. Then check that R166 came from the right bag.
  - **Too high:** A joint of R166 is bad, or R166 came from the wrong bag.
  - **Open:** A joint of R166 is open, or a probe does not touch.
- `base-A6-05`: No short on VBAT.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. If it stays low, there is a bridge from the input supply (VBAT) to ground. Look at the parts of stage 1 with the magnifier. No power before it is gone.
  - **Too high:** A resistor on the input supply (VBAT) is missing, wrong, or has an open joint.
  - **Open:** You are not on the right points, or a joint is open.
- `base-A6-06`: R50 and R52, no short on AVDD.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. If it stays low, there is a bridge from the 5 V supply (AVDD) to ground. Look at the parts of stage 1 with the magnifier. No power before it is gone.
  - **Too high:** A resistor on the 5 V supply (AVDD) is missing, wrong, or has an open joint.
  - **Open:** You are not on the right points, or a joint is open.
- `base-A6-07`: R109, plus R51 on the base, no short on DVDD.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. If it stays low, there is a bridge from the 3.3 V supply (DVDD) to ground. Look at the parts of stage 1 with the magnifier. No power before it is gone.
  - **Too high:** A resistor on the 3.3 V supply (DVDD) is missing, wrong, or has an open joint.
  - **Open:** You are not on the right points, or a joint is open.
- `base-A6-08`: No short after U23.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. If it stays low: look for a bridge at U23, C118, C20 and C22.
- `base-A6-09`: F1 and D10 in the right direction.
  - **Too low:** A solder bridge at D10, or D10 is damaged.
  - **Too high:** D10 is the wrong part, or a joint of D10 or F1 is bad.
  - **Open:** D10 is turned round, or a joint of F1 or D10 is open.
- `base-A6-10`: D10 blocks a reversed supply.
  - **Too low:** A number here means that D10 is turned round or short. A turned D10 does not block a swapped supply. Do not power the board.
- `base-A6-D19`: `D19` is the right way round.
  - **Too low:** A solder bridge at `D19` or `U2`. Look with the magnifier. No power.
  - **Too high:** No power. `D19` is turned round, or one of its joints is open. You see the inside of `U2` instead. Compare its bar with the closed end of the printed outline.
  - **Open:** No power. `D19` is turned round, or a joint is open. Compare its bar with the closed end of the printed outline.
- `base-A6-D20`: `D20` is the right way round.
  - **Too low:** A solder bridge at `D20` or `U3`. Look with the magnifier. No power.
  - **Too high:** No power. `D20` is turned round, or one of its joints is open. You see the inside of `U3` instead. Compare its bar with the closed end of the printed outline.
  - **Open:** No power. `D20` is turned round, or a joint is open. Compare its bar with the closed end of the printed outline.

</details>

**If it is not right**

- One STOP: look at the places of the hooks first.
- If you change a part of the power section, start again at Test A.

<a id="expansion-A6-01"></a>

### 58. Expansion: take off the hooks

**EXPANSION** · `expansion-A6-01` · about 20 min · soldering table

From now on nothing may stand out of the board.

These steps must be done and good: [Expansion: end of the test](#expansion-A5-02).

<img src="pictures/expansion-A6-01.webp" width="700" alt="Expansion, top side, marked: TP5, TP6, TP20, C119, R157">

> [!WARNING]
> - Do not pull a hook that is still cold. The pad comes off.
> - The single pin in `SW1` stays.

- [ ] Heat the hook on `TP5`.
- [ ] Lift it off with the tweezers.
- [ ] Do the same with `TP6` and `TP20`.
- [ ] Do the same with `C119` and `R157`.
- [ ] Clean the pads with braid.
- [ ] Clean the board with alcohol, above all around `U23`.
- [ ] Look at `C119`, `C120` and `R157` with the magnifier.

**Look**

- [ ] All five hooks are off.
- [ ] `C119` and `C120` are still in their places with good joints.

<a id="expansion-A6-02"></a>

### 59. Expansion: repeat the readings of the power section

**EXPANSION** · `expansion-A6-02` · about 20 min · soldering table

Taking off the hooks can loosen a part. `C120` is the one that must not be loose.

These steps must be done and good: [Expansion: take off the hooks](#expansion-A6-01).

<img src="pictures/expansion-A6-02.webp" width="700" alt="Expansion, top side, marked: U23, picture 1 of 2">
<img src="pictures/expansion-1.5-03-2.webp" width="700" alt="Expansion, top side, marked: U23, picture 2 of 2">

- [ ] Make sure that no lead is connected.
- [ ] Take the first 8 readings again.
- [ ] Set the meter to diode test.
- [ ] Take the last two readings, at `D19` and `D20`.
- [ ] Compare them all with the first ones.

How to do it: [Measuring without power](techniques.md#measure), [film](films/measure.mp4).

**Readings**

Meter: resistance, power off. Meter: diode test, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `expansion-A6-01` | U23.3<br><sub>The same place as expansion-1.5-01. Compare with that number.</sub> | TP1 | 14.11 kohm | 14.49 kohm | |
| `expansion-A6-02` | U23.3<br><sub>The same place as expansion-1.5-02. Compare with that number.</sub> | SW1.2 | 45.97 kohm | 48.04 kohm | |
| `expansion-A6-03` | U23.7<br><sub>The same place as expansion-1.5-03. Compare with that number.</sub> | TP1 | 93.21 kohm | 97.41 kohm | |
| `expansion-A6-04` | U23.2<br><sub>The unpowered chip may lower this one. Compare with step 1.1 and with the second board. The same place as expansion-1.5-04. Compare with that number.</sub> | TP1 | 2.347 Mohm | 2.453 Mohm | |
| `expansion-A6-05` | SW1.2<br><sub>The same place as expansion-1.5-05. Compare with that number.</sub> | TP1 | 60.09 kohm | 62.53 kohm | |
| `expansion-A6-06` | TP5<br><sub>The same place as expansion-1.5-06. Compare with that number.</sub> | TP1 | 244 ohm | 255 ohm | |
| `expansion-A6-07` | TP6<br><sub>The same place as expansion-1.5-07. Compare with that number.</sub> | TP1 | 978.1 ohm | 1.022 kohm | |
| `expansion-A6-08` | TP20<br><sub>Not steady: C118 charges and the chips draw a little. The same place as expansion-1.5-08. Compare with that number.</sub> | TP1 | 20 kohm | open (OL) | |
| `expansion-A6-D19` | TP5<br><sub>Diode mode. Black goes to the LOWER pad of `C20`. The same place as expansion-1.5-D19. Compare with that number.</sub> | C20.1 | 0.05 V | 0.45 V | |
| `expansion-A6-D20` | TP6<br><sub>Diode mode. Black goes to the LOWER pad of `C22`. The same place as expansion-1.5-D20. Compare with that number.</sub> | C22.1 | 0.05 V | 0.45 V | |

<details><summary>Where to hold the probes: 16 pictures</summary>

`expansion-A6-01`<br><img src="pictures/reading-expansion-1.5-01.webp" width="460" alt="expansion-A6-01: red on U23.3, black on TP1">

`expansion-A6-01`<br><img src="pictures/reading-expansion-1.5-01-2.webp" width="460" alt="expansion-A6-01: red on U23.3, black on TP1">

`expansion-A6-02`<br><img src="pictures/reading-expansion-1.5-02.webp" width="460" alt="expansion-A6-02: red on U23.3, black on SW1.2">

`expansion-A6-03`<br><img src="pictures/reading-expansion-1.5-03.webp" width="460" alt="expansion-A6-03: red on U23.7, black on TP1">

`expansion-A6-03`<br><img src="pictures/reading-expansion-1.5-03-2.webp" width="460" alt="expansion-A6-03: red on U23.7, black on TP1">

`expansion-A6-04`<br><img src="pictures/reading-expansion-1.5-04.webp" width="460" alt="expansion-A6-04: red on U23.2, black on TP1">

`expansion-A6-04`<br><img src="pictures/reading-expansion-1.5-04-2.webp" width="460" alt="expansion-A6-04: red on U23.2, black on TP1">

`expansion-A6-05`<br><img src="pictures/reading-expansion-1.5-05.webp" width="460" alt="expansion-A6-05: red on SW1.2, black on TP1">

`expansion-A6-05`<br><img src="pictures/reading-expansion-1.5-05-2.webp" width="460" alt="expansion-A6-05: red on SW1.2, black on TP1">

`expansion-A6-06`<br><img src="pictures/reading-expansion-1.5-06.webp" width="460" alt="expansion-A6-06: red on TP5, black on TP1">

`expansion-A6-07`<br><img src="pictures/reading-expansion-1.5-07.webp" width="460" alt="expansion-A6-07: red on TP6, black on TP1">

`expansion-A6-08`<br><img src="pictures/reading-expansion-1.5-08.webp" width="460" alt="expansion-A6-08: red on TP20, black on TP1">

`expansion-A6-D19`<br><img src="pictures/reading-expansion-1.5-D19.webp" width="460" alt="expansion-A6-D19: red on TP5, black on C20.1">

`expansion-A6-D19`<br><img src="pictures/reading-expansion-1.5-D19-2.webp" width="460" alt="expansion-A6-D19: red on TP5, black on C20.1">

`expansion-A6-D20`<br><img src="pictures/reading-expansion-1.5-D20.webp" width="460" alt="expansion-A6-D20: red on TP6, black on C22.1">

`expansion-A6-D20`<br><img src="pictures/reading-expansion-1.5-D20-2.webp" width="460" alt="expansion-A6-D20: red on TP6, black on C22.1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `expansion-A6-01`: R156 with U23 fitted, pins 2 to 3 not bridged.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge beside R156 and between the legs of U23. Then check that R156 came from the right bag.
  - **Too high:** A joint of R156 is bad, or R156 came from the wrong bag.
  - **Open:** A joint of R156 is open, or a probe does not touch.
- `expansion-A6-02`: R155 with U23 fitted, pins 3 to 4 not bridged.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge beside R155 and between the legs of U23. Then check that R155 came from the right bag.
  - **Too high:** A joint of R155 is bad, or R155 came from the wrong bag.
  - **Open:** A joint of R155 is open, or a probe does not touch.
- `expansion-A6-03`: R158 with U23 fitted, pins 7 to 8 not bridged.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge beside R158 and between the legs of U23. Then check that R158 came from the right bag.
  - **Too high:** A joint of R158 is bad, or R158 came from the wrong bag.
  - **Open:** A joint of R158 is open, or a probe does not touch.
- `expansion-A6-04`: R166 with U23 fitted, pins 1 to 2 not bridged.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge beside R166 and between the legs of U23. Then check that R166 came from the right bag.
  - **Too high:** A joint of R166 is bad, or R166 came from the wrong bag.
  - **Open:** A joint of R166 is open, or a probe does not touch.
- `expansion-A6-05`: No short on VBAT.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. If it stays low, there is a bridge from the input supply (VBAT) to ground. Look at the parts of stage 1 with the magnifier. No power before it is gone.
  - **Too high:** A resistor on the input supply (VBAT) is missing, wrong, or has an open joint.
  - **Open:** You are not on the right points, or a joint is open.
- `expansion-A6-06`: R50 and R52, no short on AVDD.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. If it stays low, there is a bridge from the 5 V supply (AVDD) to ground. Look at the parts of stage 1 with the magnifier. No power before it is gone.
  - **Too high:** A resistor on the 5 V supply (AVDD) is missing, wrong, or has an open joint.
  - **Open:** You are not on the right points, or a joint is open.
- `expansion-A6-07`: R109, plus R51 on the base, no short on DVDD.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. If it stays low, there is a bridge from the 3.3 V supply (DVDD) to ground. Look at the parts of stage 1 with the magnifier. No power before it is gone.
  - **Too high:** A resistor on the 3.3 V supply (DVDD) is missing, wrong, or has an open joint.
  - **Open:** You are not on the right points, or a joint is open.
- `expansion-A6-08`: No short after U23.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. If it stays low: look for a bridge at U23, C118, C20 and C22.
- `expansion-A6-D19`: `D19` is the right way round.
  - **Too low:** A solder bridge at `D19` or `U2`. Look with the magnifier. No power.
  - **Too high:** No power. `D19` is turned round, or one of its joints is open. You see the inside of `U2` instead. Compare its bar with the closed end of the printed outline.
  - **Open:** No power. `D19` is turned round, or a joint is open. Compare its bar with the closed end of the printed outline.
- `expansion-A6-D20`: `D20` is the right way round.
  - **Too low:** A solder bridge at `D20` or `U3`. Look with the magnifier. No power.
  - **Too high:** No power. `D20` is turned round, or one of its joints is open. You see the inside of `U3` instead. Compare its bar with the closed end of the printed outline.
  - **Open:** No power. `D20` is turned round, or a joint is open. Compare its bar with the closed end of the printed outline.

</details>

**If it is not right**

- One STOP: look at the places of the hooks first.
- If you change a part of the power section, start again at Test A.

<a id="test-a-08"></a>

### 60. Put the EEG program back on the module

**MODULE** · `test-a-08` · about 10 min · soldering table

With the pulse program the module would drive the clock line of the EEG board.

These steps must be done and good: [Base: end of the test](#base-A5-02).

> [!WARNING]
> - Do this today, not before Test C. One day you forget it.
> - Is Test A of the expansion still open? Do it first: it needs the pulse program of this module.
> - Does the expansion say STOP? Do this step and go on with the base. For the next try of the expansion do step tool-07 again, and afterwards this step again.

- [ ] Lay the module bare on the mat.
- [ ] Way A: double-click `FLASH.bat`.
- [ ] Way B: flash it again: [EEG program with ESP-IDF](program-the-module.md#eeg-program-with-esp-idf), lines 4 to 7.
- [ ] Way A: follow the window until it says GOOD.
- [ ] Unplug the cable.
- [ ] Take the paper flag PULSE SOURCE off.

How to do it: [Putting a program onto the module](techniques.md#flash), [film](films/flash.mp4).

**Look**

- [ ] Way A: the last lines say: `GOOD. The module has the new program and passed its self test.`
- [ ] Way B: `Hash of data verified` and `Done`, and later `OK SELFTEST PASSED`.
- [ ] The flag is off.

---

Before: [8. Stages 0 and 1 of both boards](08-power-section.md) | [All pages](README.md) | Next: [10. Base: stages 2 and 3](10-base-stages-2-3.md)
