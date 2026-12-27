# When something is wrong

[All pages](README.md)

Find what you see in the list. Go through its lines from the top. Stop at the first cause that fits.

> [!CAUTION]
> Both supplies off before you touch, unplug or solder anything.

<details open><summary><b>What do you see?</b></summary>

1. [Always do this first](#trouble-00)
2. [The supply goes to its limit](#trouble-limit)
3. [No voltage at TP5 and TP6, almost no current](#trouble-dead)
4. [5 V or 3.3 V is wrong](#trouble-rails)
5. [Test A2 or A3 shows a wrong ramp](#trouble-ramp)
6. [A voltage goes backwards: more than 0.25 V in Test A5, C5, E8 or F3](#trouble-reverse)
7. [A peak is too high in Test A4](#trouble-peak)
8. [TP8 (print PG) stays low](#trouble-pg)
9. [TP9 (print MOD) stays low, but TP8 is high](#trouble-mod)
10. [No clock at TP2](#trouble-clock)
11. [The carrier gives no 5 V](#trouble-hostfive)
12. [The PC does not find the module on USB (no COM port)](#trouble-comport)
13. [The Wi-Fi of the module is not there or the password is wrong](#trouble-wifi)
14. [The program gets no answer or says BUSY](#trouble-answer)
15. [Fault 1, 2, 3 or 4: RUN_OK (RUN_OK_TIMEOUT and others)](#trouble-runok)
16. [Fault 10, 11 or 12: U1 does not answer or gives a wrong number](#trouble-id)
17. [Fault 13 or 14: wrong board, wrong slot code or wrong number of boards](#trouble-slot)
18. [Fault 20, 30, 50 or 51: wrong bits](#trouble-bits)
19. [Fault 40 to 46: a sample is missing or late](#trouble-edges)
20. [Too much noise](#trouble-noise)
21. [BIAS rings, swings, or sits at 0 V or 5 V](#trouble-bias)
22. [A cold reading says STOP](#trouble-cold)
23. [A soldering mistake](#trouble-solder)
24. [A part is lost or broken and you have no other one](#trouble-lost)
25. [The module starts again by itself](#trouble-crash)
26. [The reference is wrong: C24 or C42 in Test C3 or E3, or TP7 in Test E2](#trouble-ref)
27. [A pause on the data line is too short in Test E6](#trouble-pauses)
28. [A strong 50 Hz hum in a recording](#trouble-hum)
29. [More than 0.3 V on the board while only the host supply is on](#trouble-backfeed)

</details>

<details><summary><b>What lies on the table</b></summary>

| Thing | What for | If you have none |
| --- | --- | --- |
| Notebook | Every reading and every surprise goes into it. | Not needed. |
| Multimeter with capacitance and 10 Mohm range | For about 400 readings. | Nothing. |
| Magnifier 10x | You check every joint and read the prints with it. | The camera of a phone, very close. |
| Oscilloscope, two channels, 100 MHz, with peak detect, infinite persistence, two 10:1 probes and holders for them | For Tests A to G. | Nothing for Test A4. Without Test A4 no `U1`. Without holders: a second person. |
| ESP32-S3-Zero with pins | The controller. In Test A it is the pulse source. | Nothing. No other ESP32 fits. |
| USB-C cable that carries data | It writes the program onto the module. | Another one. Many cables only charge. |
| Every other USB-C plug you own | The guard must stop all of them. | Not needed. |
| Laptop with Windows | These pages, the program and the recordings. | Nothing. |
| Folder `flash-kit` (Way A only, not yet available) | The program for the module, with files to double-click. | Not needed. |
| The window for commands on the laptop | made by you in [Open the window for commands](03-prepare.md#module-08) | |
| ribbon with the plugs `EEG` and `HOST` | made by you in [Close hole 2 of one plug](06-carrier.md#cable-04) | |
| dummy source | made by you in [Put the parts into the dummy source and close its box](12-base-u1.md#base-C0-02) | |
| Soldering iron with a set temperature, fine chisel tip and a thinner tip | All joints. | Nothing. An iron without a set temperature is too hot. |
| Flux gel, no-clean | It makes solder flow. Without it the 64 legs do not work. | Nothing. |
| Solder braid, 1.5 to 2.5 mm | It takes bridges away. | Nothing. |
| Two tweezers, one straight, one bent | They hold the small parts. | One fine pair. |

</details>

<a id="trouble-00"></a>

### 1. Always do this first

`trouble-00`

Most faults are a plug, a wire or a setting. A photo shows it later.

> [!WARNING]
> - Never raise the current limit to make something work.
> - Never bridge `U23`.
> - Tired? Stop. Nothing gets worse in a box.

- [ ] Switch the EEG supply off.
- [ ] Switch the host supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Write down what you saw, in which step, and at which voltage.
- [ ] Take a photo of the table before you move anything.
- [ ] Look at the plugs: is each one in the right place?
- [ ] Then jump to the section below that fits.

**Look**

- [ ] Both supplies are off and the photo is taken.

**If it is not right**

- Not found: stop for today. Write down what you saw. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

<a id="trouble-limit"></a>

### 2. The supply goes to its limit

`trouble-limit`

Something draws too much current. The list below goes from harmless and likely to rare. Stop at the first cause that fits.

> [!WARNING]
> - More than one second at the limit can destroy parts. Do not try again and again.
> - Feel with a finger near the parts, only after switching off: a warm one is a good hint.

- [ ] Switch the EEG supply off.
- [ ] Switch the host supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Look at the plugs: red at plus, black at minus.
- [ ] Look for metal under the board: wire ends, solder balls, tools.
- [ ] Look at the limit: 100 mA for one board, 200 mA for the stack.
- [ ] Unplug the board.
- [ ] Switch the supply on without it. Is the limit gone?
- [ ] Switch it off again.
- [ ] Take the cold readings of the last stage once more.
- [ ] Look at the last parts you soldered.

**Look**

- [ ] The cause is found and written down. Then you repeat the WHOLE test, not only the last line.

**If it is not right**

- `TP5` to ground too low: `U2`, `C104`, `C23`, later `U1`.
- `TP6` to ground too low: `U3` and the logic chips.
- Both are good, but the supply line is low: `C117`, `D10`, `U23`.

<a id="trouble-dead"></a>

### 3. No voltage at TP5 and TP6, almost no current

`trouble-dead`

The supply does not reach the regulators. The list below goes from harmless and likely to rare. Stop at the first cause that fits.

<img src="pictures/trouble-dead.webp" width="700" alt="Base, top side, marked: SW1, J12, TP20, D10, F1, U23">

> [!WARNING]
> - Power only in the open test step with its own limits. Never start a supply from this page.
> - With `U1` on the board never touch `SW1` pin 2 with a probe. Measure at `TP20` instead.

- [ ] Read the supply: is the output on, 8.5 V?
- [ ] Look at `SW1`: is the shunt on both pins?
- [ ] Look at `J12`: is the plug fully in?
- [ ] Measure `SW1` pin 2 against `TP1`, only if `U1` is not fitted yet.
- [ ] Measure `TP20` against `TP1`.
- [ ] Switch the supply off for 10 s and on again.

**Look**

- [ ] The cause is found and written down. Then you repeat the WHOLE test, not only the last line.

**If it is not right**

- `TP20` has voltage: go to [5 V or 3.3 V is wrong](#trouble-rails).
- `TP20` has none, the lead is good: `D10` turned round, the fuse `F1`, then the joints of `U23`.
- It only stays off after a short break: raise the supply to 8.5 V. At 7.2 V a board may stay off. That is safe.

<a id="trouble-rails"></a>

### 4. 5 V or 3.3 V is wrong

`trouble-rails`

The two regulators have the same case and are easy to exchange. The list below goes from harmless and likely to rare. Stop at the first cause that fits.

<img src="pictures/trouble-rails.webp" width="700" alt="Base, top side, marked: U2, U3, D19, D20, D21, D22">

> [!WARNING]
> - `TP5` must be 4.890 to 5.110 V, `TP6` 3.224 to 3.376 V. Do not go on with less or more.
> - No `U1` on a board with a wrong voltage.

- [ ] Switch the EEG supply off.
- [ ] Switch the host supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Read the print of `U2` with the magnifier: `1XGF`.
- [ ] Read the print of `U3`: `1XHF`.
- [ ] Look at the bars of `D19` to `D22`: at the closed end of the outline.
- [ ] Look at the joints of `C20`, `C22` and the output capacitors.
- [ ] Take the loads and every lead away.
- [ ] Take the cold readings at `TP5` and `TP6` again.

**Look**

- [ ] The cause is found and written down. Then you repeat the WHOLE test, not only the last line.

**If it is not right**

- Not found: stop for today. Write down what you saw. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

<a id="trouble-ramp"></a>

### 5. Test A2 or A3 shows a wrong ramp

`trouble-ramp`

These three parts protect `U1`. The time shows which one is wrong.

<img src="pictures/trouble-ramp.webp" width="700" alt="Base, top side, marked: C119, C120, R155, R156, R157, R166, U23">

> [!WARNING]
> - Do not try other values. No other value is approved.
> - After a repair start Test A again from its first line.

- [ ] Compare your number with this list.
- [ ] `TP20` comes on near 4.3 V: `R155` and `R156` exchanged, or a bridge at pins 3 and 4 of `U23`.
- [ ] Rise in a few ms: `C119` is missing.
- [ ] Rise in about 10 ms: `C119` and `C120` are exchanged.
- [ ] Rise in about 220 ms: 100 nF is in the place of `C119`.
- [ ] Rise in about 480 ms: 220 nF is in the place of `C119`.
- [ ] Hold time about 600 us or more: 47 nF is in the place of `C120`.
- [ ] Jump of `R157` before 50 us: `C120` is missing or open.

**Look**

- [ ] The cause is found and written down. Then you repeat the WHOLE test, not only the last line.

**If it is not right**

- Not found: stop for today. Write down what you saw. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

<a id="trouble-reverse"></a>

### 6. A voltage goes backwards: more than 0.25 V in Test A5, C5, E8 or F3

`trouble-reverse`

When the supply goes off, the output of a regulator can stay higher than its input. The diodes `D19` and `D20` take this current, so that it does not go through the regulator. The list below goes from harmless and likely to rare. Stop at the first cause that fits.

<img src="pictures/trouble-reverse.webp" width="410" alt="Base, top side, marked: D19, D20, D21, D22, C20, C22, C42, picture 1 of 3">
<img src="pictures/stack-E8-01-2.webp" width="410" alt="Base, top side, marked: D19, D20, D21, D22, C20, C22, C42, picture 2 of 3">
<img src="pictures/stack-E8-01-3.webp" width="410" alt="Base, top side, marked: D19, D20, D21, D22, C20, C22, C42, picture 3 of 3">

> [!WARNING]
> - Power only in the open test step with its own limits. Never start a supply from this page.
> - In Test C5, E8 and F3 the command begins from the start, in E8 with the 20 starts. Put the probes where the program says.
> - The limit is 0.25 V with the error of the scope.
> - Do not go on with a higher value: it can damage `U1`, `U2` or `U3`.

- [ ] Are both ground clips on `TP1`?
- [ ] For `C20`: is probe 1 on `TP5` and probe 2 on its LOWER pad?
- [ ] For `C22`: is probe 1 on `TP6` and probe 2 on its LOWER pad?
- [ ] For `C42`: is probe 1 on its LEFT pad and probe 2 on `TP5`?
- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Put both probes on `TP5`.
- [ ] Write down their difference with power only as in the open test step.
- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Put the probes back on the two points of your step.
- [ ] Return to the open step of Test A5 for power if you are in Test A5.
- [ ] Do the same measurement again, in Test C5, E8 and F3 with the same command.
- [ ] Read only where both lines are in the picture.
- [ ] Subtract the difference you wrote down. Add the remaining error to the result once.
- [ ] Switch the EEG supply off.
- [ ] Switch the host supply off, if it is on.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Look at the bars of `D19` to `D22`: at the closed end of the outline.
- [ ] Look at their joints with the magnifier.
- [ ] Take the readings of `D19` to `D22` in diode mode again.

**Look**

- [ ] The cause is found and written down. Then you repeat the WHOLE test, not only the last line.

**If it is not right**

- Only `C42` is wrong: `D19` to `D22` have nothing to do with it. Stop for today. Write down what you saw. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).
- Not found: stop for today. Write down what you saw. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

<a id="trouble-peak"></a>

### 7. A peak is too high in Test A4

`trouble-peak`

A long ground lead makes a false peak. A real peak can kill `U1`.

<img src="pictures/trouble-peak.webp" width="700" alt="Base, top side, marked: TP5, TP6, C120, R157">

> [!WARNING]
> - A real peak above 5.25 V at `TP5` or 3.60 V at `TP6`: NO `U1` on this board.
> - A slow peak, 70 to 120 ms after the supply came back, does not come from `C120`.
> - Do not change `C119`, `C120` or `R166`.

- [ ] Look at the ground lead of the probe: is it as short as possible?
- [ ] Do the scope check of this day once more.
- [ ] Repeat the same sweep one time.
- [ ] If the peak is still there: save the pictures.
- [ ] Write down the off time, the voltage and the load.

**Look**

- [ ] The peak was false, or the board is marked STOP in the notebook.

**If it is not right**

- The peak is real: stop and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

<a id="trouble-pg"></a>

### 8. TP8 (print PG) stays low

`trouble-pg`

One of the watchers sees a wrong voltage or is mounted wrongly. The list below goes from harmless and likely to rare. Stop at the first cause that fits.

<img src="pictures/trouble-pg.webp" width="700" alt="Base, top side, marked: TP8, TP5, TP6, U9">

> [!WARNING]
> - Power only in the open test step with its own limits. Never start a supply from this page.
> - The board is right to stay off. Do not bridge a watcher.

- [ ] Switch the EEG supply on.
- [ ] Measure `TP5`: 4.890 to 5.110 V.
- [ ] Measure `TP6`: 3.224 to 3.376 V.
- [ ] Measure the reference at `C106`, left pad on the underside: 1.2444 to 1.2556 V.
- [ ] Look for a tool or a resistor that still touches `R103`, `R128` or `TP8`.
- [ ] Switch the EEG supply off.
- [ ] Switch the host supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Look at the dot of `U9`.
- [ ] Look for the dot of `U13`. It belongs at the LOWER RIGHT.
- [ ] Read the prints of `U18` (`330A`) and `U19` (`R33A`).
- [ ] Look at the legs of `U13` and `U18`.

**Look**

- [ ] The cause is found and written down. Then you repeat the WHOLE test, not only the last line.

**If it is not right**

- Not found: stop for today. Write down what you saw. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

<a id="trouble-mod"></a>

### 9. TP9 (print MOD) stays low, but TP8 is high

`trouble-mod`

`TP9` says that both partners are there. Usually the wire is missing, or it was forgotten. The list below goes from harmless and likely to rare. Stop at the first cause that fits.

<img src="pictures/trouble-mod.webp" width="700" alt="Base, top side, marked: TP9, TP8, J18">

> [!WARNING]
> - Move the wire only with both supplies off.
> - Holes 1 and 2 of `J18` carry the supply.

- [ ] One board alone: is the wire in holes 5 and 8 of `J18`?
- [ ] The base in Test B: is the bridge on `R107`?
- [ ] The expansion alone in Test D: low is RIGHT. The test plug in `J18` holds it low.
- [ ] The stack: is the wire OUT of `J18`?
- [ ] The stack: measure the gap at the four places again.
- [ ] Switch the EEG supply off.
- [ ] Switch the host supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Look at the dot of `U21` on the underside.

**Look**

- [ ] The cause is found and written down. Then you repeat the WHOLE test, not only the last line.

**If it is not right**

- Not found: stop for today. Write down what you saw. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

<a id="trouble-clock"></a>

### 10. No clock at TP2

`trouble-clock`

The clock runs only when everything else is good. The list below goes from harmless and likely to rare. Stop at the first cause that fits.

<img src="pictures/trouble-clock.webp" width="700" alt="Base, top side, marked: TP2, Y1, U10">

> [!WARNING]
> - Power only in the open test step with its own limits. Never start a supply from this page.
> - `Y1` stands 260 °C for at most 10 s. Heat it again only once, with flux.

- [ ] Is `TP9` high? Without it no clock is right.
- [ ] Clip the ground of probe 1 to `TP1`.
- [ ] Put probe 1 on `TP2`.
- [ ] Set the scope to 1 V per division and 500 ns per division, trigger on probe 1, level 1.5 V, mode AUTO.
- [ ] Switch the EEG supply off.
- [ ] Switch the host supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Look at `Y1` from the side: does it lie flat?
- [ ] Look at the solder at the four pad ends of `Y1`.
- [ ] Look at the dot of `U10`.
- [ ] Read the print of `U22`: it begins with `C17`.

**Look**

- [ ] The cause is found and written down. Then you repeat the WHOLE test, not only the last line.

**If it is not right**

- Not found: stop for today. Write down what you saw. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

<a id="trouble-hostfive"></a>

### 11. The carrier gives no 5 V

**CARRIER** · `trouble-hostfive`

The 5 V must be right before the module goes in. The list below goes from harmless and likely to rare. Stop at the first cause that fits.

<img src="pictures/trouble-hostfive.webp" width="700" alt="Carrier from above with fuse, diode, regulator and the points L1 and L2.">

> [!WARNING]
> - Power only in the open test step with its own limits. Never start a supply from this page.
> - Never dock the module to try it out.
> - Only 4.75 to 5.25 V is good.

- [ ] Make sure that the module is OUT of the carrier.
- [ ] Is the host supply on, 8.5 V?
- [ ] Are red and black in the right sockets?
- [ ] Switch off.
- [ ] Look at the band of the diode in the picture of the carrier.
- [ ] Look at the regulator: is it turned round?
- [ ] Repeat the four steps "Measure the carrier".
- [ ] Wait one minute: the fuse of the carrier heals itself when it is cold.

**Look**

- [ ] The cause is found and written down. Then you repeat the WHOLE test, not only the last line.

**If it is not right**

- Not found: stop for today. Write down what you saw. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

<a id="trouble-comport"></a>

### 12. The PC does not find the module on USB (no COM port)

**MODULE** · `trouble-comport`

The list below goes from harmless and likely to rare. Stop at the first cause that fits.

<img src="pictures/trouble-comport.webp" width="700" alt="Bare module with the buttons BOOT and RESET marked.">

> [!WARNING]
> - **Never plug USB into a docked module.** First both supplies off, then module out.

- [ ] Is the module bare, out of the carrier?
- [ ] Try the other USB cable. Some cables only charge.
- [ ] Close every other window that uses the module.
- [ ] Unplug the cable.
- [ ] Hold the button BOOT.
- [ ] Plug the cable in.
- [ ] Let the button go.
- [ ] Way A: double-click `FLASH.bat` again.
- [ ] Way B: look into the Device Manager for the port and type the flash command again.

How to do it: [Putting a program onto the module](techniques.md#flash), [film](films/flash.mp4).

**Look**

- [ ] The window finds the module.

**If it is not right**

- Nothing on two cables and two USB ports: the module may be broken. Use another one.

<a id="trouble-wifi"></a>

### 13. The Wi-Fi of the module is not there or the password is wrong

**MODULE** · `trouble-wifi`

The list below goes from harmless and likely to rare. Stop at the first cause that fits.

> [!WARNING]
> - Power only in the open test step with its own limits. Never start a supply from this page.
> - Unplug USB before you bring the module back.

- [ ] Is the host supply on?
- [ ] Wait one minute. In Test G3 and E7 the radio is off on purpose.
- [ ] Look at the label with the name and the password.
- [ ] Type the password again. It never has 0, o, 1, i or l.
- [ ] If it does not help: switch the EEG supply off, then the host supply.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Take the module out.
- [ ] Read name and password again with the bare module on USB: way A, double-click `2 Show Wi-Fi name and password.bat`. Way B, type `python -m neuronic_recorder wifi show --port COM5`, with the number of your port.

**Look**

- [ ] The laptop is in the network of the module.

**If it is not right**

- Not found: stop for today. Write down what you saw. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

<a id="trouble-answer"></a>

### 14. The program gets no answer or says BUSY

**MODULE** · `trouble-answer`

Only one window can talk to the module at a time.

> [!WARNING]
> - Power only in the open test step with its own limits. Never start a supply from this page.

- [ ] Is the laptop in the network of the module?
- [ ] Close all other windows of the program.
- [ ] Wait 10 seconds.
- [ ] Do [Open the window for commands](03-prepare.md#module-08) first.
- [ ] Type `python -m neuronic_recorder doctor --tcp 192.168.4.1`.
- [ ] Read what it says. It names the next thing to look at.
- [ ] For a fault number type `python -m neuronic_recorder doctor --fault 3`, with your number at the end.

**Look**

- [ ] The doctor answers and names no fault.

**If it is not right**

- `ERR START STATE`: the board is locked after its fourth fault. Remove the cause, then type `python -m neuronic_recorder doctor --tcp 192.168.4.1 --wake`.

<a id="trouble-runok"></a>

### 15. Fault 1, 2, 3 or 4: RUN_OK (RUN_OK_TIMEOUT and others)

`trouble-runok`

`RUN_OK` is the word of the board "I am ready". The list below goes from harmless and likely to rare. Stop at the first cause that fits.

<img src="pictures/trouble-runok.webp" width="700" alt="Base, top side, marked: TP10, TP8, TP9">

> [!WARNING]
> - Power only in the open test step with its own limits. Never start a supply from this page.
> - The wire belongs on `TP10`, never on `SW1`. `SW1` would destroy the module.
> - Touch the wire only with both supplies off.

- [ ] Is the EEG supply on?
- [ ] Is the RUN_OK wire on `TP10` and on `JH2`?
- [ ] Measure `TP8`: high.
- [ ] Measure `TP9`: high.
- [ ] One board alone: is the wire in holes 5 and 8 of `J18`?
- [ ] The stack: is that wire OUT?
- [ ] Measure `TP5` and `TP6`.

**Look**

- [ ] The cause is found and written down. Then you repeat the WHOLE test, not only the last line.

**If it is not right**

- Fault 4, high although the board is off: look for a short at `TP10` or `JH2`.
- Fault 2: the start of the fault is not known. The whole recording is invalid.

<a id="trouble-id"></a>

### 16. Fault 10, 11 or 12: U1 does not answer or gives a wrong number

`trouble-id`

Nearly always it is a leg without solder or the ribbon, not the chip. The list below goes from harmless and likely to rare. Stop at the first cause that fits.

<img src="pictures/trouble-id.webp" width="700" alt="Base, top side, marked: U1, J11, U4, U5">

> [!WARNING]
> - Do not heat `U1` on suspicion. First find the leg.
> - Never change the chip because of one message.

- [ ] Switch the EEG supply off.
- [ ] Switch the host supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Look at the ribbon: `EEG` at `J11`, `HOST` at `JH1`, both fully in.
- [ ] Take the module out of the carrier.
- [ ] Repeat the readings of the step "Measure the way of every signal".
- [ ] Begin with the four data lines.
- [ ] Repeat the readings 5.3 of the board.
- [ ] Look at the 64 legs of `U1` from the front, with light from the side.
- [ ] Look at `U15`, `U5` and `U4`.

**Look**

- [ ] The cause is found and written down. Then you repeat the WHOLE test, not only the last line.

**If it is not right**

- One leg without solder: flux, touch it once with a clean tip, clean it, look again.
- All is good and it still does not answer: ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

<a id="trouble-slot"></a>

### 17. Fault 13 or 14: wrong board, wrong slot code or wrong number of boards

`trouble-slot`

The base is on TOP, the expansion BELOW. The list below goes from harmless and likely to rare. Stop at the first cause that fits.

<img src="pictures/trouble-slot.webp" width="700" alt="Base, top side, marked: R80, R81, J18, J19">

> [!WARNING]
> - Join and separate the boards only with both supplies off.

- [ ] One board alone: did you type the step for one board?
- [ ] The stack: is the wire OUT of `J18`?
- [ ] Look at the links: the base has `R80`, the expansion has `R81`.
- [ ] Switch the EEG supply off.
- [ ] Switch the host supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Measure the gap at the four places.
- [ ] Separate the boards.
- [ ] Look at the 36 pins.

**Look**

- [ ] The cause is found and written down. Then you repeat the WHOLE test, not only the last line.

**If it is not right**

- Not found: stop for today. Write down what you saw. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

<a id="trouble-bits"></a>

### 18. Fault 20, 30, 50 or 51: wrong bits

`trouble-bits`

The data line makes a mistake. A probe on the clock can cause it by itself. The list below goes from harmless and likely to rare. Stop at the first cause that fits.

<img src="pictures/trouble-bits.webp" width="700" alt="Base, top side, marked: R153, J11, U24">

> [!WARNING]
> - Power only in the open test step with its own limits. Never start a supply from this page.
> - One wrong bit means stop. Do not go on with noise tests.
> - Do not change the speed.

- [ ] Take every probe off the clock lines.
- [ ] Is it the short ribbon? It must never be longer than 175 mm.
- [ ] Switch the EEG supply off.
- [ ] Switch the host supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Push both plugs of the ribbon in.
- [ ] Look at the joints of `R153` on top.
- [ ] Look at `R144` on the underside.
- [ ] Look at `U24`: its print begins with `C17`.
- [ ] Switch the host supply on, then the EEG supply on.
- [ ] Do [Open the window for commands](03-prepare.md#module-08) first.
- [ ] Base alone: type `python -m neuronic_recorder bench C4 --board "base 1"`.
- [ ] Stack: type `python -m neuronic_recorder bench E4 --board "stack 1"`.

**Look**

- [ ] The cause is found and written down. Then you repeat the WHOLE test, not only the last line.

**If it is not right**

- Not found: stop for today. Write down what you saw. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

<a id="trouble-edges"></a>

### 19. Fault 40 to 46: a sample is missing or late

`trouble-edges`

A clock pulse was lost or added, or a wire is loose. The list below goes from harmless and likely to rare. Stop at the first cause that fits.

<img src="pictures/trouble-edges.webp" width="700" alt="Base, top side, marked: TP2, TP3, R153">

> [!WARNING]
> - Power only in the open test step with its own limits. Never start a supply from this page.
> - Do not use a recording with this fault. The program marks it.

- [ ] Take every probe off the clock lines.
- [ ] Read which board the message names.
- [ ] Look for a clock at `TP2` of this board.
- [ ] Look for a signal at `TP3` of this board, every 4 ms. This is DRDY.
- [ ] Switch the EEG supply off.
- [ ] Switch the host supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Take all probes off the clock lines.
- [ ] Check the ribbon.
- [ ] Look at `R153` on top and at `R144` on the underside.
- [ ] Switch the host supply on, then the EEG supply on.
- [ ] Repeat the test once.

**Look**

- [ ] The cause is found and written down. Then you repeat the WHOLE test, not only the last line.

**If it is not right**

- Not found: stop for today. Write down what you saw. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

<a id="trouble-noise"></a>

### 20. Too much noise

`trouble-noise`

Noise comes mostly from outside, not from the board. The list below goes from harmless and likely to rare. Stop at the first cause that fits.

> [!WARNING]
> - No finger on a lead or a cup, also not to "try it". Electrodes stay off people and animals.

- [ ] Is the metal box closed and joined with `TP1`?
- [ ] BIAS is off (Tests G1 to G4): are both 100 kohm resistors and the 1 uF on S?
- [ ] BIAS is on (Test G10): are both 100 kohm resistors and the 1 uF OFF, and is the 100 pF on S?
- [ ] Is there exactly 10 kohm in every lead?
- [ ] Put the laptop on its battery.
- [ ] Put phones, lamps and supplies one metre away.
- [ ] Take the generator and the scope off.
- [ ] Repeat the same test.
- [ ] Exchange two leads. Does the noise go with the lead?

**Look**

- [ ] The cause is found and written down. Then you repeat the WHOLE test, not only the last line.

**If it is not right**

- It goes with the lead: that lead or its resistor.
- It stays at the channel: the jack, the resistor and the diode of this channel.
- All channels of one board: `C29`, `C24` and the capacitors beside `U1`.

<a id="trouble-bias"></a>

### 21. BIAS rings, swings, or sits at 0 V or 5 V

`trouble-bias`

BIAS is a control circuit. With a missing lead it runs away. The list below goes from harmless and likely to rare. Stop at the first cause that fits.

<img src="pictures/trouble-bias.webp" width="700" alt="Base, top side, marked: R20, J9, J10, picture 1 of 2">
<img src="pictures/stack-G5-02-2.webp" width="700" alt="Base, top side, marked: R20, J9, J10, picture 2 of 2">

> [!WARNING]
> - Overshoot above 10 %: fit `R20` = 150 kohm and repeat from Test G6. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues) first.
> - If it swings without end: BIAS stays off.

- [ ] Switch the output of the generator off.
- [ ] Switch the EEG supply off AT ONCE.
- [ ] Switch the host supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Is the divider off S? Both 100 kohm and the 1 uF must be gone.
- [ ] Is the BIAS lead in `J10`?
- [ ] Is the REF lead in `J9`?
- [ ] Is the 100 pF from S to `TP1`?
- [ ] Is the 1 nF of Test G7 off again?
- [ ] Start again at Test G5.

**Look**

- [ ] The cause is found and written down. Then you repeat the WHOLE test, not only the last line.

**If it is not right**

- Not found: stop for today. Write down what you saw. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

<a id="trouble-cold"></a>

### 22. A cold reading says STOP

`trouble-cold`

Most wrong readings are a wrong point. The rest is a joint of the last stage.

> [!WARNING]
> - No power while one reading says STOP.
> - Repair only one thing at a time.

- [ ] Is every supply and every cable away?
- [ ] Join the two probes: the meter shows below 1 ohm.
- [ ] Look at the picture again: are you on the right two points?
- [ ] For resistance readings, swap red and black: the higher reading counts. For diode checks, keep red and black as shown.
- [ ] Wait until the number is steady. Capacitors need time.
- [ ] Open "If a reading is not good" below the table of that step. Read what it says for "too low", "too high" or "open".
- [ ] Look at the parts of the LAST stage with the magnifier.
- [ ] Repair one thing.
- [ ] Measure again.

How to do it: [Measuring without power](techniques.md#measure), [film](films/measure.mp4).

**Look**

- [ ] The reading is GOOD. You wrote down what it was.

**If it is not right**

- Not found: stop for today. Write down what you saw. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

<a id="trouble-solder"></a>

### 23. A soldering mistake

`trouble-solder`

Too much heat does more damage than the mistake itself.

> [!WARNING]
> - Never pull at a part that is not free. The copper comes off with it.
> - After two tries take a break.

- [ ] Take your hand off the iron.
- [ ] Look at it with the magnifier.
- [ ] A bridge: flux, clean braid, short heat.
- [ ] A dull or round joint: flux, touch it once.
- [ ] A small part turned or crooked: melt both ends in turns.
- [ ] A chip turned round: look at the page of its technique, part "save it".
- [ ] A part that jumped away: do not move your chair.
- [ ] Look on the mat, then on the floor.
- [ ] Let the place cool before each new try.

**Look**

- [ ] The joint looks like the good one in the picture of its technique.

**If it is not right**

- A copper pad is torn off: stop. Take a photo. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues) before you put a wire there.

<a id="trouble-lost"></a>

### 24. A part is lost or broken and you have no other one

`trouble-lost`

Some values look the same and do another thing.

> [!WARNING]
> - Do not take the part from the expansion without a note. The expansion will miss it later.
> - Do not skip a part. No test after it would be valid.

- [ ] Stop the work at this place.
- [ ] Look at the [parts list](parts/board-parts.csv): is there an accepted replacement?
- [ ] Write down the full code from the bag.
- [ ] Do not put in another part that "looks the same".
- [ ] Order this code again.
- [ ] Go on with a step that does not need this part, only if these pages allow it.

**Look**

- [ ] The code is written down.

**If it is not right**

- Not found: stop for today. Write down what you saw. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

<a id="trouble-crash"></a>

### 25. The module starts again by itself

**MODULE** · `trouble-crash`

Either its 5 V breaks down, or the program has a mistake. The board switches itself off. That is safe.

> [!WARNING]
> - Power only in the open test step with its own limits. Never start a supply from this page.

- [ ] Write down what you did last.
- [ ] Do [Open the window for commands](03-prepare.md#module-08) first.
- [ ] Type `python -m neuronic_recorder doctor --tcp 192.168.4.1`.
- [ ] Read the line `Reason of the restart`.
- [ ] Measure the 5 V of the carrier at the two ends of `DH2`: 4.75 to 5.25 V.
- [ ] Look at the plugs of the host supply.

**Look**

- [ ] You know the reason of the restart.

**If it is not right**

- `crash` or `watchdog`: this is a mistake in the program, not on your board. Keep the folder `data` and report it.

<a id="trouble-ref"></a>

### 26. The reference is wrong: C24 or C42 in Test C3 or E3, or TP7 in Test E2

`trouble-ref`

`C24` and `C42` hold the 4.5 V reference of `U1`. `TP7` is the reference electrode after its buffer. The list below goes from harmless and likely to rare. Stop at the first cause that fits.

<img src="pictures/trouble-ref.webp" width="700" alt="Base, top side, marked: C24, C42, C29, TP7, U1, picture 1 of 2">
<img src="pictures/trouble-ref-2.webp" width="700" alt="Base, top side, marked: C24, C42, C29, TP7, U1, picture 2 of 2">

> [!WARNING]
> - `C24` turned round: no power any more. Take it off and solder a new one.
> - Above 1.1 V at `C24` after 10 s and 4.455 to 4.545 V at `C42` is good.

- [ ] Write down the three numbers: `C24`, `C42` and `TP7`.
- [ ] Switch both supplies off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Look at `C24`: the band at the printed `+`.
- [ ] Look at the joints of `C24`, `C29` and `C42` with the magnifier.
- [ ] Look at the legs of `U1` beside them, with light from the side.
- [ ] Look at `U17`: legs, bridges and its dot.
- [ ] Look at `U11`: its joints.
- [ ] Only `TP7` of one board is wrong: look at `J19` and at `U17` of this board.
- [ ] Both `TP7` are wrong in the same way: was black on S, not on `TP1`? Then look at the lead of `J9`.

**Look**

- [ ] The cause is found and written down. Then you repeat the WHOLE test, not only the last line.

**If it is not right**

- Not found: stop for today. Write down what you saw. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

<a id="trouble-pauses"></a>

### 27. A pause on the data line is too short in Test E6

`trouble-pauses`

The program of the module makes these pauses. A bad solder joint cannot make them shorter. The list below goes from harmless and likely to rare. Stop at the first cause that fits.

<img src="pictures/stack-E6-01.webp" width="700" alt="Base, top side, marked: TP17, TP3, picture 1 of 2">
<img src="pictures/trouble-pauses-2.webp" width="700" alt="Base, top side, marked: TP17, TP3, picture 2 of 2">

> [!WARNING]
> - Power only in the open test step with its own limits. Never start a supply from this page.
> - `CS1` is at `RH5`, `CS2` at `RH11`: touch the end that points to the module.
> - Do not use a recording that you made with a probe on the clock.

- [ ] Are the ground clips of both probes on `TP1` of the base?
- [ ] Is probe 1 on `TP17`, and for the pause between the two chips on `RH5` (CS1)?
- [ ] Is probe 2 on `RH5` (CS1), `RH11` (CS2) or `TP3` (DRDY), as the question says?
- [ ] Set 1 V per division for both probes.
- [ ] Trigger on probe 2, level 1.5 V, mode NORMAL.
- [ ] Take the rising edge for the first two questions, the falling edge for the last two.
- [ ] Set 2 us per division.
- [ ] Put the trigger point in the middle of the picture.
- [ ] Measure the same pause ten times. The shortest one counts.
- [ ] Take all probes off.

**Look**

- [ ] The cause is found and written down. Then you repeat the WHOLE test, not only the last line.

**If it is not right**

- It is still too short: this is a mistake in the program, not on your board. Write the numbers down and report it.

<a id="trouble-hum"></a>

### 28. A strong 50 Hz hum in a recording

`trouble-hum`

50 Hz is the mains. It comes in through open or long wires. The list below goes from harmless and likely to rare. Stop at the first cause that fits.

> [!WARNING]
> - No finger on a lead or a cup. Electrodes stay off people and animals.

- [ ] Is this Test G9? There the 50 Hz comes from the generator on purpose.
- [ ] Is the metal box closed and joined with `TP1`?
- [ ] Is the charger of the laptop unplugged?
- [ ] Is there exactly 10 kohm in every lead?
- [ ] Twist the leads together again.
- [ ] Put phones, lamps and supplies one metre away.
- [ ] Is one lead loose in its jack?
- [ ] Repeat the test.

**Look**

- [ ] The cause is found and written down. Then you repeat the WHOLE test, not only the last line.

**If it is not right**

- Not found: stop for today. Write down what you saw. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

<a id="trouble-backfeed"></a>

### 29. More than 0.3 V on the board while only the host supply is on

`trouble-backfeed`

The controller feeds the board backwards through its signals. This is not allowed: `U1` can be damaged. The list below goes from harmless and likely to rare. Stop at the first cause that fits.

<img src="pictures/trouble-backfeed.webp" width="700" alt="Base, top side, marked: U4, U5, U7, J11, C43">

> [!WARNING]
> - Do not switch the EEG supply on to "help".
> - No host supply before the cause is found.

- [ ] Switch the host supply off at once.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Unplug the ribbon at `J11`.
- [ ] Look at the legs of `U4`, `U5` and `U7` with the magnifier: bridges, dot at the LOWER RIGHT.
- [ ] Read their prints: `TXU0304`, `TXU0304`, `TXU0204`.
- [ ] Look at `C43` and at the joints of `J11`.
- [ ] Repeat the readings of the steps "Measure the way of every signal" and "Measure the resting levels".

**Look**

- [ ] The cause is found and written down. Then you repeat the WHOLE test, not only the last line.

**If it is not right**

- Not found: stop for today. Write down what you saw. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

---

[All pages](README.md)
