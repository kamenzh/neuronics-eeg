# 9a. Test A: table, supplies, pulse source and scope check

Before: [8b. Expansion: stages 0 and 1](08b-expansion-power-section.md) | [All pages](README.md) | Next: [9b. Base: Test A](09b-test-a-base.md)

Set up the table and prove the supplies, pulse source, scope and interrupter before powering a board.

| | |
| --- | --- |
| Steps | 7 |
| Time | 30 min at the soldering table and 1 h 50 min at the measuring table. Estimated, not measured. Take more time if you need it. |
| Before this page | [7. Tools for the tests](07-test-tools.md), [8a. Base: stages 0 and 1](08a-base-power-section.md), [8b. Expansion: stages 0 and 1](08b-expansion-power-section.md) |

> [!CAUTION]
> **Stops on this page:**
> - No supply before the interrupter was measured without power. Step: [Test the interrupter on a resistor](#test-a-06).

**Electrodes stay off people and animals.**

<details><summary><b>The 7 steps of this page</b></summary>

1. [Get everything ready for Test A](#test-a-01)
2. [Set up the measuring table](#test-a-02)
3. [Measure that the supplies float](#test-a-03)
4. [Check the pulse source on the scope](#test-a-04)
5. [Try the input EXT TRIG](#test-a-04b)
6. [Can the scope see a short peak?](#test-a-05)
7. [Test the interrupter on a resistor](#test-a-06)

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
| Folder `flash-kit` (Way A only, not yet available) | The program for the module, with files to double-click. | Not needed. |
| the two wires of the pulse source | made by you in [Prepare the wires of the pulse source](07-test-tools.md#tool-06) | |
| Third probe, or a cable from BNC to clips, for the input `EXT TRIG` of the scope | It tells the scope in Test A4 when the supply opens. | Test A4 works without it, but takes twice as long. |
| Notebook | Every reading and every surprise goes into it. | Not needed. |
| divider `SCOPE CHECK` | made by you in [Prepare the wires of the pulse source](07-test-tools.md#tool-06) | |
| supply interrupter | made by you in [Build the supply interrupter](07-test-tools.md#tool-02) | |
| Two resistors 330 ohm, 0.5 W | A load for the supplies. | Two 680 ohm in parallel for each one. |
| PuTTY serial terminal (Way B only, https://www.putty.org/) | Serial terminal for the pulse source in Test A (Way B). | Install before Test A if you use Way B; Way A uses `PULSE SOURCE WINDOW.bat`. |

</details>

<details><summary><b>If your instruments are in another place: what to pack</b></summary>

For Test A.

| | |
| --- | --- |
| Boards | base with hooks, on its spacers, in its box<br>expansion with hooks, in its box<br>printed page with the readings of stage 1 |
| Made by you | the two wires of the pulse source<br>divider `SCOPE CHECK`<br>supply interrupter<br>EEG lead with the plug XHP-2<br>the two loads, 330 ohm and 680 ohm<br>two clip leads, a clip at both ends<br>supply lead `EXPANSION TEST ONLY`<br>the finished carrier with the guard<br>host lead |
| Take with you | Insulating mat<br>Laptop with Windows<br>Multimeter with capacitance and 10 Mohm range<br>ESP32-S3-Zero with pins<br>USB-C cable that carries data<br>Folder `flash-kit` (Way A only, not yet available)<br>Notebook<br>Two resistors 330 ohm, 0.5 W<br>Shunt `60900213621`<br>Four spacers M3 x 12 mm with a stud<br>Four nuts M3 and four washers<br>Heat tape (Kapton)<br>Two capacitors 1 uF, 25 V or more, without plus and minus<br>25 resistors 10 kohm<br>Soldering iron with a set temperature, fine chisel tip and a thinner tip<br>Solder wire Chip Quik SMD2SW.015, 60/40, 0.38 mm<br>Flux gel, no-clean<br>Solder braid, 1.5 to 2.5 mm<br>Shrink sleeve or insulating sleeve<br>USB stick<br>Open spanner 5.5 mm<br>Pen and a fine paint marker<br>Magnifier 10x<br>Wrist strap against static charge<br>Two tweezers, one straight, one bent<br>Soft foam<br>PuTTY installed on the laptop (Way B only, https://www.putty.org/) |
| Must be there | EEG supply: bench supply with a current limit, 8 to 9 V, output floats<br>Host supply: a second output, 8.5 V, limit 500 mA, output floats<br>Oscilloscope, two channels, 100 MHz, with peak detect, infinite persistence, two 10:1 probes and holders for them<br>Third probe, or a cable from BNC to clips, for the input `EXT TRIG` of the scope |
| Also | charger of the laptop<br>manual of the bench supply, page "outputs"<br>something to drink, for another table |

- `U1` stays in its closed bag.
- Plan six visits of six hours for Test A and more if needed. Repeat setup and the board output check on each visit. Leave time to switch off and save the record.
- Start with the base. One visit is too short even for the base alone.
- Confirm access hours, floating outputs, probe holders, memory, peak detect and EXT TRIG.
- Without EXT TRIG allow time to repeat the sweeps for the other probe.
- Stop only after a full step. Switch off and store the board. Save the record, settings and pictures.
- On each visit repeat the table, supplies, scope and interrupter checks before Test A.
- If the last step of the carrier page is still open, take the carrier, the host lead and a 330 ohm resistor along.

| Plan | Time |
| --- | --- |
| [9a. Test A: table, supplies, pulse source and scope check](09a-test-a-setup.md) | 1 h 50 min at the measuring table (2 h 20 min total with 30 min at the soldering table) |
| [9b. Base: Test A](09b-test-a-base.md) | 9 h 15 min at the measuring table |
| [9c. Expansion: Test A, hooks off and reflash](09c-test-a-expansion.md) | 8 h 55 min at the measuring table (10 h 25 min total with 1 h 30 min at the soldering table) |

</details>

<a id="test-a-01"></a>

### 1. Get everything ready for Test A

`test-a-01` · about 30 min · soldering table

One forgotten adapter ends the day.

[Print the bench worksheets](../docs/LAB_CARDS.pdf) · [Hardware evidence and open checks](../docs/FIRST_BUILD.md)

> [!WARNING]
> - `U1` stays in its closed bag. It is not used in Test A.

- [ ] Open the lists "What lies on the table" and "If your instruments are in another place" at the top of this page.
- [ ] Lay everything ready, or pack it.
- [ ] Mark it off on your list.
- [ ] Charge the laptop.
- [ ] Read all steps of the three Test A pages once before you start.
- [ ] Print sheets one and two of `LAB_CARDS.pdf` for each visit.

**Look**

- [ ] Every item on the list is ready.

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

These steps must be done and good: [Set up the measuring table](#test-a-02).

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
  - **Too low:** Stop. Use a suitable isolated output. Never remove protective earth.
- `supply-minus-earth-host`: The host supply floats.
  - **Too low:** Stop. Use a suitable isolated output. Never remove protective earth.

</details>

**If it is not right**

- STOP at one low reading. Obtain two separate floating outputs with technical support.
- Never remove protective earth. Check the manual and all three readings again.

<a id="test-a-04"></a>

### 4. Check the pulse source on the scope

`test-a-04` · about 15 min · measuring table

Everything today depends on the times of these pulses.

These steps must be done and good: [Learn the pulse source](07-test-tools.md#tool-07), [Prepare the wires of the pulse source](07-test-tools.md#tool-06).

> [!WARNING]
> - Nothing but USB and the probe touches the module.
> - The trigger point is the small mark at the top edge of the picture. What lies right of it came after the trigger.
> - A new time base can push the trigger point out of the picture. So the lines name its place every time.
> - Half a microsecond is too fine for the grid. Let the scope measure the width of the pulse, or use the cursors.

- [ ] Press Default Setup on the scope, or switch off Math, persistence, peak detect and bandwidth limit.
- [ ] Set the slide switch on both probes to 10x.
- [ ] Set both scope channels to 10:1 and DC coupling.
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
- [ ] After RESET, reconnect the pulse source before the next step: way A, press Enter in the window. Way B, open the terminal again.
- [ ] Press Enter in the pulse window so it connects again.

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
> - No input `EXT TRIG` at your scope? Skip this step and go on. In Test A4 the pulse then goes to one of the two probes.

- [ ] If the pulse window lost the module after RESET, press Enter there first.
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
- [ ] Read the height again.
- [ ] Type `STOP`.
- [ ] Do the same with probe 2, and with the trigger on probe 2.
- [ ] Write the memory setting into the notebook (the menu setting, for example Auto).
- [ ] Save four pictures with the settings.
- [ ] Write their names into the notebook.
- [ ] Take the divider off.

**Look**

- [ ] Every pulse appears, each time, with both settings.

**Readings**

Scope, DC coupling.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `scope-1us-tp5` | tip of probe 1, 1 us at 1 ms per division |  | 0.27 V | 0.33 V | |
| `scope-100us-tp5` | tip of probe 1, 100 us at 20 ms per division |  | 0.27 V | 0.33 V | |
| `scope-1us-tp6` | tip of probe 2, 1 us at 1 ms per division |  | 0.27 V | 0.33 V | |
| `scope-100us-tp6` | tip of probe 2, 100 us at 20 ms per division |  | 0.27 V | 0.33 V | |

<details><summary>If a reading is not good, and what each one shows</summary>

- `scope-1us-tp5`: The scope sees a pulse of 1 us at 1 ms per division.
  - **Too low:** Is peak detect on? Use more memory.
  - **Too high:** Is the probe set to 10:1 in the menu of the scope?
- `scope-100us-tp5`: The scope sees a pulse of 100 us at 20 ms per division.
  - **Too low:** Is peak detect on? Use more memory.
  - **Too high:** Is the probe set to 10:1 in the menu of the scope?
- `scope-1us-tp6`, `scope-100us-tp6`: The second probe sees it too.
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
> These steps must be done and good: [Measure the interrupter without power](07-test-tools.md#tool-03), [Build the two loads and two clip leads](07-test-tools.md#tool-05), [Measure that the supplies float](#test-a-03), [Can the scope see a short peak?](#test-a-05), [Set up the measuring table](#test-a-02).

> [!IMPORTANT]
> **Power on:** EEG 8.5 V, limit 100 mA. **Off:** EEG.

<img src="pictures/test-a-06.webp" width="700" alt="Supply to PLUS IN and MINUS, 330 ohm at BOARD + and BOARD -, probes and module GND at the lower end of the resistor, GPIO4 to PULSE.">

> [!WARNING]
> - USB and the window first, then the supply. Supply off first, then the window.
> - Write the difference between the typed and the real time into the notebook. In the record you use the real time.
> - Half a microsecond is too fine for the grid. Let the scope measure the width of the pulse, or use the cursors.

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

---

Before: [8b. Expansion: stages 0 and 1](08b-expansion-power-section.md) | [All pages](README.md) | Next: [9b. Base: Test A](09b-test-a-base.md)
