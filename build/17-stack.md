# 17. Stack: Tests E, F and G

Before: [16. Test D of the expansion](16-test-d.md) | [All pages](README.md)

Twelve channels.

| | |
| --- | --- |
| Steps | 32 |
| Time | 55 min at the soldering table and 11 h 5 min at the measuring table. Estimated, not measured. Take more time if you need it. |
| Before this page | [6. Carrier and cables](06-carrier.md), [13. Test C and Test G of the base](13-test-c.md), [15. Expansion: U1 and stages 5 and 6](15-expansion-u1.md), [16. Test D of the expansion](16-test-d.md) |

> [!CAUTION]
> **Stops on this page:**
> - Joining only after Test D of the expansion and Test C of the base. Step: [Prepare both boards for the stack](#stack-1-01).
> - No power before all readings of the ribbon and of the carrier are GOOD. Step: [Check the 5 V of the carrier before the stack](#stack-1-05).
> - No power before the gap and the two readings of the stack are GOOD. Step: [First power of the stack](#stack-E1-01).

**Electrodes stay off people and animals.** `R155` is a place on the board, `U23.3` is pad 3 of `U23`. The part numbers are in [Order the parts](02-parts.md).

<details><summary><b>The 32 steps of this page</b></summary>

1. [Prepare both boards for the stack](#stack-1-01)
2. [Join the boards](#stack-1-02)
3. [Measure the stack cold](#stack-1-03)
4. [Check the 5 V of the carrier before the stack](#stack-1-05)
5. [Connect everything for Test E](#stack-1-04)
6. [First power of the stack](#stack-E1-01)
7. [Compare the reference](#stack-E2-01)
8. [Start both chips](#stack-E3-01)
9. [The data line at 8.0 V and at 9.0 V](#stack-E4-01)
10. [Both chips at the same time](#stack-E5-01)
11. [The pauses on the data line](#stack-E6-01)
12. [Ten minutes with Wi-Fi off and on](#stack-E7-01)
13. [Twenty starts of the stack](#stack-E8-01)
14. [The expansion stops both boards](#stack-F1-01)
15. [The base stops the stack](#stack-F2-01)
16. [The EEG supply goes off while it records](#stack-F3-01)
17. [The host supply goes off while it records](#stack-F4-01)
18. [The RUN_OK wire comes off](#stack-F5-01)
19. [The wrong order of the supplies](#stack-F6-01)
20. [Noise with quiet inputs](#stack-G1-01)
21. [Noise with 200 kohm in one lead](#stack-G2-01)
22. [Noise with Wi-Fi](#stack-G3-01)
23. [Base against expansion](#stack-G4-01)
24. [Change the dummy source for BIAS](#stack-G5-01)
25. [BIAS on, at rest](#stack-G5-02)
26. [BIAS answers a step](#stack-G6-01)
27. [Change the dummy source for bad contacts](#stack-G7-01)
28. [BIAS under stress](#stack-G7-02)
29. [BIAS comes back after a push](#stack-G8-01)
30. [50 Hz with and without BIAS](#stack-G9-01)
31. [Noise with BIAS on](#stack-G10-01)
32. [Switch off and store the stack](#stack-end-01)

</details>

<details><summary><b>What lies on the table</b></summary>

| Thing | What for | If you have none |
| --- | --- | --- |
| Four spacers M3 x 12 mm with a stud | Feet of one board and the distance of the stack. | Nothing: the 12 mm must be right. |
| Four feet M3 x 10 mm with a stud | Legs for the underside and feet of the stack. | Nothing. |
| gauge board (a bare board) | made by you in [Choose the two flattest boards](04-check-parts.md#board-02) | |
| Two rubber erasers | You hold one under a socket while you squeeze the boards together. Cut them 5 mm wide. | Folded cardboard of the same height. |
| Four nuts M3 and four washers | They hold the spacers. | Nothing. |
| Open spanner 5.5 mm | For the M3 nuts. | Fingers and flat pliers. |
| Caliper | It measures lengths and the gap of the stack. | Nothing for the gap. |
| Multimeter with capacitance and 10 Mohm range | For about 400 readings. | Nothing. |
| Bare wire, about 0.5 mm | Links, hooks and thin wires for socket holes. | A stripped wire of the network cable. |
| the finished carrier with the guard | made by you in [Fit feet and guard](06-carrier.md#carrier-30) | |
| host lead | made by you in [Solder the host lead](06-carrier.md#carrier-29) | |
| Host supply: a second output, 8.5 V, limit 500 mA, output floats | It feeds the carrier. | The second output of one supply, if the manual says that the two are isolated. |
| Two resistors 330 ohm, 0.5 W | A load for the supplies. | Two 680 ohm in parallel for each one. |
| ESP32-S3-Zero with pins | The controller. In Test A it is the pulse source. | Nothing. No other ESP32 fits. |
| ribbon with the plugs `EEG` and `HOST` | made by you in [Close hole 2 of one plug](06-carrier.md#cable-04) | |
| RUN_OK wire | made by you in [Check the ribbon: no neighbours touch](06-carrier.md#cable-03) | |
| dummy source with 14 leads | made by you in [Build six more leads for the dummy source](15-expansion-u1.md#stack-0-01) | |
| Shunt `60900213621` | The main switch, on `SW1`. | The second one. Never a toggle switch. |
| EEG lead with the plug XHP-2 | made by you in [Make the supply lead for the EEG board](06-carrier.md#cable-01) | |
| EEG supply: bench supply with a current limit, 8 to 9 V, output floats | It feeds the EEG board. | Nothing. No USB charger, no supply without a limit. |
| Jumper wires with a pin on both ends | One lets the base run alone (`J18`, holes 5 and 8). One is the probe point of the dummy source. | Nothing with thicker pins. |
| Laptop with Windows | These pages, the program and the recordings. | Nothing. |
| The window for commands on the laptop | made by you in [Open the window for commands](03-prepare.md#module-08) | |
| Oscilloscope, two channels, 100 MHz, with peak detect, infinite persistence, two 10:1 probes and holders for them | For Tests A to G. | Nothing for Test A4. Without Test A4 no `U1`. Without holders: a second person. |
| bag of test parts: 100 ohm, `PULL`, 1 nF, 100 pF and three of 200 kohm | made by you in [Make three small test parts](12-base-u1.md#base-C0-03) | |
| Notebook | Every reading and every surprise goes into it. | Not needed. |
| Generator, sine and square wave | Only for the BIAS tests. | Without it you do not do Tests G6, G7 and G9. |
| Bags for electronics and stiff boxes | For moving and storing the boards. | The bags of the chips and a lunch box. |
| USB stick | For scope files and copies. | Not needed. |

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

## Join and connect the stack

<a id="stack-1-01"></a>

### 1. Prepare both boards for the stack

**STACK** · `stack-1-01` · about 15 min · soldering table

A wire that stays in `J18` stops the expansion from starting.

[Print the bench worksheets](../docs/LAB_CARDS.pdf) · [Hardware evidence and open checks](../docs/FIRST_BUILD.md)

> [!CAUTION]
> **Stop. First this:** Joining only after Test D of the expansion and Test C of the base.
>
> These steps must be done and good: [Finish Test D](16-test-d.md#expansion-D5-01), [Noise with BIAS on](13-test-c.md#base-G10-01), [Stop while it records](13-test-c.md#base-C6-01).

<img src="pictures/stack-1-01.webp" width="700" alt="Expansion with four feet below and four spacers above, studs up. The base beside it, J18 empty.">

> [!WARNING]
> - Look twice at both `J18`. Say it aloud: wire out, plug out.

- [ ] Make sure that every supply is off and every cable is away.
- [ ] Check the record of the five plug tests on sheet three of `LAB_CARDS.pdf`. All 36 contacts must work each time.
- [ ] Look at `J18` of the base: the wire is OUT.
- [ ] Look at `J18` of the expansion: the test plug is OUT.
- [ ] Take the shunt off `SW1` of the base.
- [ ] Take off all spacers that are still on the boards.
- [ ] Put the stud of a 10 mm foot through each corner hole of the expansion, from below.
- [ ] Screw a 12 mm spacer onto each stud, on the top side. Hand tight.
- [ ] Slide the gauge board over the 36 pins of the base once more.
- [ ] Take the gauge off.

How to do it: [Joining and separating the two boards](techniques.md#stacking), [film](films/stacking.mp4).

**Look**

- [ ] Both `J18` are empty.
- [ ] The gauge glided without force.
- [ ] The four studs point up.

<a id="stack-1-02"></a>

### 2. Join the boards

**STACK** · `stack-1-02` · about 30 min · soldering table

36 pins must find 36 holes at the same time.

These steps must be done and good: [Prepare both boards for the stack](#stack-1-01).

<img src="pictures/stack-1-02.webp" width="410" alt="The base above the expansion, four studs in the holes. Then the stack in the hand, an eraser under J18 of the expansion. Four places for the caliper., picture 1 of 3">
<img src="pictures/stack-1-02-2.webp" width="410" alt="The base above the expansion, four studs in the holes. Then the stack in the hand, an eraser under J18 of the expansion. Four places for the caliper., picture 2 of 3">
<img src="pictures/stack-1-02-3.webp" width="410" alt="The base above the expansion, four studs in the holes. Then the stack in the hand, an eraser under J18 of the expansion. Four places for the caliper., picture 3 of 3">

> [!WARNING]
> - With 6 mm studs the calculated lead can be just 0.24 mm. A flat tip can take all of that away. Lift away if you cannot see every pin. Never force it.
> - Do not press the stack against the table: the lower board bends and its capacitors can crack.
> - Cut the eraser 5 mm wide, not wider than the socket. `U17` sits only 1.5 mm beside `J19` on the underside and is higher than the joints.
> - Stop if one place feels hard. A pin may be bent.
> - The nuts only hold. They must not pull the boards together.

- [ ] Put the expansion on the table, top side up, on its feet.
- [ ] Hold the base above it, top side up.
- [ ] Lower the base straight down.
- [ ] All four studs must enter before the pins touch. If any pin touches first, STOP.
- [ ] Look along both rows.
- [ ] Check every pin over its hole.
- [ ] Lift the whole stack with both hands.
- [ ] Hold an eraser under `J18` of the expansion.
- [ ] Squeeze `J18` between your fingers, a few millimetres at one end.
- [ ] Squeeze it at the other end.
- [ ] Do the same at `J19`.
- [ ] Go on in turns until the base lies on all four spacers.
- [ ] Put a washer and a nut on each stud. Hand tight.
- [ ] Measure the gap at the four places.

How to do it: [Joining and separating the two boards](techniques.md#stacking), [film](films/stacking.mp4).

**Look**

- [ ] The five plug tests are in the notebook. All 36 contacts passed each time.

**Readings**

Caliper, in mm.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `stack-gap-1` | caliper beside one end of J18 |  | 11.46 mm | 12.34 mm | |
| `stack-gap-2` | caliper beside other end of J18 |  | 11.46 mm | 12.34 mm | |
| `stack-gap-3` | caliper beside one end of J19 |  | 11.46 mm | 12.34 mm | |
| `stack-gap-4` | caliper beside other end of J19 |  | 11.46 mm | 12.34 mm | |

<details><summary>If a reading is not good, and what each one shows</summary>

- `stack-gap-1`, `stack-gap-2`, `stack-gap-3`, `stack-gap-4`: The boards are parallel and the sockets sit right.
  - **Too low:** Separate the boards. Look for a wrong spacer or a bent board.
  - **Too high:** Separate the boards. Look for a crooked socket or a bent board. Never pull the gap right with the nuts.

</details>

**If it is not right**

- Outside: separate the boards. Look for a crooked socket, a bent board or a wrong spacer.

<a id="stack-1-03"></a>

### 3. Measure the stack cold

**STACK** · `stack-1-03` · about 10 min · soldering table

It proves that both boards touch each other and that no wire was forgotten.

These steps must be done and good: [Join the boards](#stack-1-02).

<img src="pictures/stack-1-03.webp" width="700" alt="Base, top side, marked: SW1, TP1, J18, picture 1 of 2">
<img src="pictures/stack-1-03-2.webp" width="700" alt="Base, top side, marked: SW1, TP1, J18, picture 2 of 2">

> [!WARNING]
> - No power. The two wires must be out before you go on.
> - Never reach between the boards with a probe.

- [ ] Take the first reading at `SW1` pin 2 and `TP1` of the base.
- [ ] Put a thin wire into hole 5 and one into hole 8 of `J18`.
- [ ] Take the second reading at these wires.
- [ ] Take both wires out again.

How to do it: [Measuring without power](techniques.md#measure), [film](films/measure.mp4).

**Look**

- [ ] `J18` is empty again.

**Readings**

Meter: resistance, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `stack-stack-01` | SW1.2 | TP1 | 24.98 kohm | 25.93 kohm | |
| `stack-stack-02` | J18.5 | J18.8 | 9.484 kohm | 9.91 kohm | |

<details><summary>Where to hold the probes: 3 pictures</summary>

`stack-stack-01`<br><img src="pictures/reading-stack-stack-01.webp" width="460" alt="stack-stack-01: red on SW1.2, black on TP1">

`stack-stack-01`<br><img src="pictures/reading-stack-stack-01-2.webp" width="460" alt="stack-stack-01: red on SW1.2, black on TP1">

`stack-stack-02`<br><img src="pictures/reading-base-B7-bridge-off.webp" width="460" alt="stack-stack-02: red on J18.5, black on J18.8">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `stack-stack-01`: Both boards joined, no short on VBAT.
  - **Too low:** A short on the input supply. Do not power the stack. Separate the boards and measure each one alone.
  - **Too high:** The two boards are not joined. A pin of J18 is bent. Separate them and look at every pin.
  - **Open:** A pin of J18 is bent or a joint is open. Separate the boards and look.
- `stack-stack-02`: The wire is out before the stack is powered.
  - **Too low:** The wire is still in J18. Separate the boards and take it out. The expansion does not start with it.
  - **Too high:** A pin of J18 has no contact. Separate the boards and look at every pin.
  - **Open:** A pin of J18 has no contact. Separate the boards and look at every pin.

</details>

**If it is not right**

- One STOP: separate the boards. Look at the pins and at the four joints at the ends.

<a id="stack-1-05"></a>

### 4. Check the 5 V of the carrier before the stack

**CARRIER** · `stack-1-05` · about 10 min · measuring table

The carrier was moved and handled again. A moment now protects the module.

> [!CAUTION]
> **Stop. First this:** No power before all readings of the ribbon and of the carrier are GOOD.
>
> These steps must be done and good: [Measure the stack cold](#stack-1-03), [Check the 5 V of the carrier](06-carrier.md#carrier-37), [Set up the measuring table](09a-test-a-setup.md#test-a-02), [Measure that the supplies float](09a-test-a-setup.md#test-a-03).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA. **Off:** HOST.

<img src="pictures/base-C1-08.webp" width="700" alt="Carrier without module, resistor in L1 and L2.">

> [!WARNING]
> - The resistor gets warm.
> - The module is not docked in this step.

- [ ] Make sure that the module, the ribbon and the RUN_OK wire are out.
- [ ] Check again that both supplies float.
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
- [ ] Push the 330 ohm resistor into L1 and L2.
- [ ] Connect the host lead.
- [ ] Switch the host supply on.
- [ ] Take the reading.
- [ ] Switch it off.
- [ ] Wait until L1 is below 0.1 V.
- [ ] Take the resistor out.
- [ ] Unplug the host lead.

**Readings**

Meter: voltage, DC.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `stack-1-host-5v` | socket L1 | socket L2 | 4.75 V | 5.25 V | |

<details><summary>Where to hold the probes: 1 picture</summary>

`stack-1-host-5v`<br><img src="pictures/reading-cont-087.webp" width="460" alt="stack-1-host-5v: red on socket L1, black on socket L2">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `stack-1-host-5v`: The carrier still makes 5 V.
  - **Too low:** Host supply off. Is the supply at 8.5 V? Then repeat the four steps "Measure the carrier" of the page [Carrier and cables](06-carrier.md).
  - **Too high:** Host supply off at once. Never put the module in. Look at UH1.
  - **Open:** Host supply off. Is the supply at 8.5 V? Then repeat the four steps "Measure the carrier" of the page [Carrier and cables](06-carrier.md).

</details>

**If it is not right**

- STOP: do not dock the module. Repeat the four steps "Measure the carrier".

<a id="stack-1-04"></a>

### 5. Connect everything for Test E

**STACK** · `stack-1-04` · about 30 min · measuring table

Twelve channels, one supply, one ribbon.

These steps must be done and good: [Check the 5 V of the carrier before the stack](#stack-1-05), [Build six more leads for the dummy source](15-expansion-u1.md#stack-0-01), [Set up the measuring table](09a-test-a-setup.md#test-a-02), [Measure that the supplies float](09a-test-a-setup.md#test-a-03).

> [!IMPORTANT]
> **Resistor only.** Check the separate EEG output at 8.5 V, limit 200 mA. Keep the board disconnected for this check. Switch off and verify below 0.1 V before wiring.

<img src="pictures/stack-1-04.webp" width="700" alt="The complete table for Test E: stack on its feet, carrier with docked module, ribbon, RUN_OK wire, dummy source with 14 leads, both supplies.">

> [!WARNING]
> - USB stays unplugged as long as the module is docked.
> - The limit is 200 mA now, only for the stack.
> - The divider with 100 kohm and 1 uF is on S. BIAS is off.
> - Never clamp a stack in a vise.
> - Never loosen `J18` under power.
> - `U1` is on the board now: no interrupter and no plug that you pull under power. A supply goes off only at its switch, or where a test asks for it.
> - Never connect anything to TX or RX while the module is docked.

- [ ] Make sure that both supplies are off.
- [ ] Make sure that the module has the EEG program.
- [ ] Dock the module.
- [ ] Plug in the ribbon: `EEG` at `J11`, `HOST` at `JH1`.
- [ ] Plug the RUN_OK wire onto `TP10` and `JH2`.
- [ ] Push the plugs `J1` to `J6`, `J9` and `J10` into the base.
- [ ] Push the plugs `X1` to `X6` into `J1` to `J6` of the expansion.
- [ ] Clip the `TP1` wire of the dummy source to `TP1` of the base.
- [ ] Clip its `TP5` wire to `TP5` of the base.
- [ ] Push the shunt onto `SW1` of the base.
- [ ] Switch the EEG supply off.
- [ ] Check for less than 0.1 V at the output.
- [ ] Unplug all leads from this output.
- [ ] Set the limit to 200 mA by the supply manual.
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
- [ ] Push the EEG lead into `J12`.
- [ ] Plug its red plug into EEG plus and its black plug into EEG minus.
- [ ] Check the host supply. It must still be off, 8.5 V, limit 500 mA.
- [ ] Connect the host lead to the carrier and host output, red to plus and black to minus.
- [ ] Leave both outputs off.

**Look**

- [ ] The wire in `J18` is OUT.
- [ ] No USB cable is on the table.
- [ ] You went from plug to plug with a finger.

## Test E: twelve-channel bring-up

<a id="stack-E1-01"></a>

### 6. First power of the stack

**STACK** · `stack-E1-01` · about 15 min · measuring table

Both boards must have right voltages and see each other.

> [!CAUTION]
> **Stop. First this:** No power before the gap and the two readings of the stack are GOOD.
>
> These steps must be done and good: [Connect everything for Test E](#stack-1-04).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 200 mA. **Off:** EEG, then HOST.

<img src="pictures/stack-E1-01.webp" width="700" alt="Base, top side, marked: TP5, TP6, TP8, TP9">

> [!WARNING]
> - Hand on the switch. At the limit for one second: off, EEG supply first.
> - On the expansion only the points at the right edge. Never reach between the boards.

- [ ] Switch the host supply on.
- [ ] Switch the EEG supply on.
- [ ] Look at the current first.
- [ ] Take the nine readings, first the base, then the expansion.

**Readings**

Read the current. Meter: voltage, DC.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `stack-E1-current` | ammeter of the EEG supply |  | about 67 mA |  | |
| `stack-E1-tp5-base` | TP5 of the base | TP1 of the base | 4.890 V | 5.110 V | |
| `stack-E1-tp6-base` | TP6 of the base | TP1 of the base | 3.224 V | 3.376 V | |
| `stack-E1-tp8-base` | TP8 of the base | TP1 of the base | more than 3.0 V | no upper limit | |
| `stack-E1-tp9-base` | TP9 of the base | TP1 of the base | more than 3.0 V | no upper limit | |
| `stack-E1-tp5-expansion` | TP5 of the expansion | TP1 of the expansion | 4.890 V | 5.110 V | |
| `stack-E1-tp6-expansion` | TP6 of the expansion | TP1 of the expansion | 3.224 V | 3.376 V | |
| `stack-E1-tp8-expansion` | TP8 of the expansion | TP1 of the expansion | more than 3.0 V | no upper limit | |
| `stack-E1-tp9-expansion` | TP9 of the expansion | TP1 of the expansion | more than 3.0 V | no upper limit | |

<details><summary>Where to hold the probes: 8 pictures</summary>

`stack-E1-tp5-base`<br><img src="pictures/reading-stack-E1-tp5-base.webp" width="460" alt="stack-E1-tp5-base: red on TP5 of the base, black on TP1 of the base">

`stack-E1-tp6-base`<br><img src="pictures/reading-stack-E1-tp6-base.webp" width="460" alt="stack-E1-tp6-base: red on TP6 of the base, black on TP1 of the base">

`stack-E1-tp8-base`<br><img src="pictures/reading-stack-E1-tp8-base.webp" width="460" alt="stack-E1-tp8-base: red on TP8 of the base, black on TP1 of the base">

`stack-E1-tp9-base`<br><img src="pictures/reading-stack-E1-tp9-base.webp" width="460" alt="stack-E1-tp9-base: red on TP9 of the base, black on TP1 of the base">

`stack-E1-tp5-expansion`<br><img src="pictures/reading-stack-E1-tp5-expansion.webp" width="460" alt="stack-E1-tp5-expansion: red on TP5 of the expansion, black on TP1 of the expansion">

`stack-E1-tp6-expansion`<br><img src="pictures/reading-stack-E1-tp6-expansion.webp" width="460" alt="stack-E1-tp6-expansion: red on TP6 of the expansion, black on TP1 of the expansion">

`stack-E1-tp8-expansion`<br><img src="pictures/reading-stack-E1-tp8-expansion.webp" width="460" alt="stack-E1-tp8-expansion: red on TP8 of the expansion, black on TP1 of the expansion">

`stack-E1-tp9-expansion`<br><img src="pictures/reading-stack-E1-tp9-expansion.webp" width="460" alt="stack-E1-tp9-expansion: red on TP9 of the expansion, black on TP1 of the expansion">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `stack-E1-current`: Nothing draws too much.
  - **Too high:** EEG supply off if it stays at the limit.
- `stack-E1-tp5-base`: 5 V of the base is right.
  - **Too low:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.
  - **Too high:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.
- `stack-E1-tp6-base`: 3.3 V of the base is right.
  - **Too low:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.
  - **Too high:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.
- `stack-E1-tp8-base`: TP8 of the base is high.
  - **Too low:** Stop. EEG supply off. Write the reading down. Find the cause before you go on. Is the wire from J18 hole 5 to hole 8 still in? It must be out.
- `stack-E1-tp9-base`: TP9 of the base is high.
  - **Too low:** Stop. EEG supply off. Write the reading down. Find the cause before you go on. Is the wire from J18 hole 5 to hole 8 still in? It must be out.
- `stack-E1-tp5-expansion`: 5 V of the expansion is right.
  - **Too low:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.
  - **Too high:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.
- `stack-E1-tp6-expansion`: 3.3 V of the expansion is right.
  - **Too low:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.
  - **Too high:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.
- `stack-E1-tp8-expansion`: TP8 of the expansion is high.
  - **Too low:** Stop. EEG supply off. Write the reading down. Find the cause before you go on. Is the wire from J18 hole 5 to hole 8 still in? It must be out.
- `stack-E1-tp9-expansion`: TP9 of the expansion is high.
  - **Too low:** Stop. EEG supply off. Write the reading down. Find the cause before you go on. Is the wire from J18 hole 5 to hole 8 still in? It must be out.

</details>

**If it is not right**

- The expansion does not start (`TP9` low): is the wire still in `J18`? Look there first.
- Then the joints of the short sockets.

<a id="stack-E2-01"></a>

### 7. Compare the reference

**STACK** · `stack-E2-01` · about 10 min · measuring table

All twelve channels are measured against this one voltage.

These steps must be done and good: [First power of the stack](#stack-E1-01).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 200 mA. **Off:** EEG, then HOST.

<img src="pictures/stack-E2-01.webp" width="700" alt="Base, top side, marked: TP7">

> [!WARNING]
> - Measure straight from `TP7` to S. Never S against `TP1`: the meter itself would pull S down by about 12 mV, and a good board would look bad.
> - `TP7` of the expansion is at its lower edge. Reach it from outside.

- [ ] Switch the EEG supply off.
- [ ] Switch the host supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Open the metal box.
- [ ] Push a jumper wire with a pin into a free hole of S.
- [ ] Lay its free end on the mat.
- [ ] Switch the host supply on.
- [ ] Switch the EEG supply on.
- [ ] Set the meter to DC millivolts.
- [ ] Hold black on the jumper wire at S.
- [ ] Hold red on `TP7` of the base.
- [ ] Take the first reading.
- [ ] Move red to `TP7` of the expansion.
- [ ] Take the second reading.
- [ ] Switch the EEG supply off.
- [ ] Switch the host supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Pull the jumper wire out.
- [ ] Close the box.
- [ ] Switch the host supply on.
- [ ] Switch the EEG supply on.

**Readings**

Meter: voltage, DC.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `stack-E2-base` | TP7 of the base<br><sub>Measure straight between the two points: red on `TP7`, black on the wire at S. Not one after the other against TP1.</sub> | star point S | -10 mV | 10 mV | |
| `stack-E2-expansion` | TP7 of the expansion<br><sub>Measure straight between the two points: red on `TP7`, black on the wire at S. Not one after the other against TP1.</sub> | star point S | -10 mV | 10 mV | |

<details><summary>Where to hold the probes: 2 pictures</summary>

`stack-E2-base`<br><img src="pictures/reading-stack-E2-base.webp" width="460" alt="stack-E2-base: red on TP7 of the base, black on star point S">

`stack-E2-expansion`<br><img src="pictures/reading-stack-E2-expansion.webp" width="460" alt="stack-E2-expansion: red on TP7 of the expansion, black on star point S">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `stack-E2-base`: The base buffers the reference right.
  - **Too low:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.
  - **Too high:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.
- `stack-E2-expansion`: The expansion buffers the reference right.
  - **Too low:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.
  - **Too high:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.

</details>

**If it is not right**

- Both wrong in the same way: is black really on S? Then look at the lead of `J9`.
- Only one wrong: `J19`, or `U17` of that board.

<a id="stack-E3-01"></a>

### 8. Start both chips

**STACK** · `stack-E3-01` · about 20 min · measuring table

The second chip answers for the first time.

These steps must be done and good: [Compare the reference](#stack-E2-01).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 200 mA. **Off:** EEG, then HOST.

<img src="pictures/stack-E3-01.webp" width="700" alt="Base, top side, marked: C24, C42, TP5">

> [!WARNING]
> - `C24` and `C42` only on the base. On the expansion they lie between the boards.
> - Any fault or anything warm: EEG supply off first, then the host supply.

- [ ] Use your board or stack label in place of the example.
- [ ] Keep the same label for this set of boards.
- [ ] A new day starts a new visit. If the tools or settings changed today, add `--new-visit` once to the first command.
- [ ] Join the Wi-Fi of the module.
- [ ] Open the window for commands.
- [ ] Type `python -m neuronic_recorder bench E3 --board "stack 1"`.
- [ ] Read what it wants connected.
- [ ] Compare it with the table.
- [ ] Answer its questions one after the other.
- [ ] Write down the names of both boards.
- [ ] Compare them with the report.
- [ ] Read the last line.

**Look**

- [ ] The last line says `PASS`.
- [ ] Slot codes `01` and `10`.
- [ ] The EEG supply gives 79 to 93 mA while both run.
- [ ] Each chip measures half of its own `TP5`, within 2 %.

**If it is not right**

- Only one board is found: the wire in `J18`, then `J18` and `J19`.
- `FAIL`: write it down, find the cause, then start the whole step again. The page [When something is wrong](when-something-is-wrong.md) helps.
- `NOT DONE`: stop and check the report. Repeat the command only after a safe restart. Add `--again` to repeat all parts.
- `INVALID`: stop. Find the cause before you repeat the step. If the program cannot show that the board is off, stop and check the supplies.

<a id="stack-E4-01"></a>

### 9. The data line at 8.0 V and at 9.0 V

**STACK** · `stack-E4-01` · about 1 h 15 min · measuring table

The data must be right at both ends of the supply.

These steps must be done and good: [Start both chips](#stack-E3-01).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 200 mA. **Off:** EEG, then HOST.

> [!WARNING]
> - Not below 8.0 V and not above 9.0 V.
> - Set it back to 8.5 V at the end.
> - Any fault or anything warm: EEG supply off first, then the host supply.

- [ ] Take all probes off the clock lines.
- [ ] Put the laptop on its charger.
- [ ] Leave the lid open.
- [ ] Type `python -m neuronic_recorder bench E4 --board "stack 1"`.
- [ ] Read what it wants connected.
- [ ] Compare it with the table.
- [ ] Answer its questions one after the other.
- [ ] Set the EEG supply back to 8.5 V.
- [ ] Read the last line.

**Look**

- [ ] The last line says `PASS`.
- [ ] No wrong bit, for each chip, at both voltages.
- [ ] Ten minutes without a wrong sample, at both voltages.

**If it is not right**

- One error: stop. Look at the joints of `R153` and `R144`, and at the ribbon.
- `FAIL`: write it down, find the cause, then start the whole step again. The page [When something is wrong](when-something-is-wrong.md) helps.
- `NOT DONE`: stop and check the report. Repeat the command only after a safe restart. Add `--again` to repeat all parts.
- `INVALID`: stop. Find the cause before you repeat the step. If the program cannot show that the board is off, stop and check the supplies.

<a id="stack-E5-01"></a>

### 10. Both chips at the same time

**STACK** · `stack-E5-01` · about 10 min · measuring table

Channels from both boards may be compared only if they are taken at the same moment.

These steps must be done and good: [The data line at 8.0 V and at 9.0 V](#stack-E4-01).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 200 mA. **Off:** EEG, then HOST.

> [!WARNING]
> - Any fault or anything warm: EEG supply off first, then the host supply.

- [ ] Check that the EEG supply is set to 8.5 V.
- [ ] Type `python -m neuronic_recorder bench E5 --board "stack 1"`.
- [ ] Read what it wants connected.
- [ ] Compare it with the table.
- [ ] Answer its questions one after the other.
- [ ] Read the last line.

**Look**

- [ ] The last line says `PASS`.
- [ ] The two chips are ready within 1.5 us.

**If it is not right**

- `FAIL`: write it down, find the cause, then start the whole step again. The page [When something is wrong](when-something-is-wrong.md) helps.
- `NOT DONE`: stop and check the report. Repeat the command only after a safe restart. Add `--again` to repeat all parts.
- `INVALID`: stop. Find the cause before you repeat the step. If the program cannot show that the board is off, stop and check the supplies.

<a id="stack-E6-01"></a>

### 11. The pauses on the data line

**STACK** · `stack-E6-01` · about 30 min · measuring table

The chips need these pauses. The program cannot see them itself.

These steps must be done and good: [Both chips at the same time](#stack-E5-01).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 200 mA. **Off:** EEG, then HOST.

<img src="pictures/stack-E6-01.webp" width="700" alt="Base, top side, marked: TP17, TP3, picture 1 of 2">
<img src="pictures/stack-E6-01-2.webp" width="700" alt="Base, top side, marked: TP17, TP3, picture 2 of 2">

> [!WARNING]
> - `CS1` is at `RH5`, `CS2` at `RH11`: touch the end that points to the module.
> - No second edge in the picture? Then the pause is longer than the picture. Set 1 ms per division and read it there.
> - Take all probes off afterwards. A probe on the clock can cause wrong clocks.
> - Any fault or anything warm: EEG supply off first, then the host supply.

- [ ] Press Default Setup on the scope, or switch off Math, persistence, peak detect and bandwidth limit.
- [ ] Set the slide switch on both probes to 10x.
- [ ] Set both scope channels to 10:1 and DC coupling.
- [ ] Take two probes. Both ground clips go to `TP1` of the base.
- [ ] Put probe 1 on `TP17` of the base.
- [ ] Put probe 2 on the point that the question needs: `RH5`, `RH11` or `TP3`.
- [ ] Set 1 V per division for both probes, both zero lines at the bottom edge.
- [ ] Trigger on probe 2, level 1.5 V, mode NORMAL.
- [ ] Take the rising edge for the first two questions, the falling edge for the last two.
- [ ] Set 2 us per division.
- [ ] Put the trigger point in the middle of the picture.
- [ ] For the pause between the two chips: probe 1 on `RH5`, probe 2 on `RH11`.
- [ ] For the last question (DRDY): put probe 1 back on `TP17` and probe 2 on `TP3`.
- [ ] Type `python -m neuronic_recorder bench E6 --board "stack 1"`.
- [ ] Read what it wants connected.
- [ ] Compare it with the table.
- [ ] Answer its questions one after the other.
- [ ] Take all probes and ground clips off the board.
- [ ] Read the last line.

**Look**

- [ ] The last line says `PASS`.
- [ ] At least 3 us from the last clock edge to CS high.
- [ ] At least 2 us CS high before the same chip is read again.
- [ ] At least 1 us between the two chips.
- [ ] At least 3 us of silence on both sides of DRDY.

**If it is not right**

- `FAIL`: write it down, find the cause, then start the whole step again. The page [When something is wrong](when-something-is-wrong.md) helps.
- `NOT DONE`: stop and check the report. Repeat the command only after a safe restart. Add `--again` to repeat all parts.
- `INVALID`: stop. Find the cause before you repeat the step. If the program cannot show that the board is off, stop and check the supplies.

<a id="stack-E7-01"></a>

### 12. Ten minutes with Wi-Fi off and on

**STACK** · `stack-E7-01` · about 40 min · measuring table

The radio must not disturb the recording.

[Print the bench worksheets](../docs/LAB_CARDS.pdf) · [Hardware evidence and open checks](../docs/FIRST_BUILD.md)

These steps must be done and good: [The pauses on the data line](#stack-E6-01).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 200 mA. **Off:** EEG, then HOST.

> [!WARNING]
> - The Wi-Fi goes away for ten minutes. That is part of the test.
> - Any fault or anything warm: EEG supply off first, then the host supply.

- [ ] Make sure that no probe is on the clock lines.
- [ ] Switch off "Connect automatically" for the other networks in Windows.
- [ ] Make sure that 5 GB of the disk are free.
- [ ] Type `python -m neuronic_recorder bench E7 --board "stack 1"`.
- [ ] Read what it wants connected.
- [ ] Compare it with the table.
- [ ] Answer its questions one after the other.
- [ ] Save the memory numbers of `WIFI STATUS` after both runs.
- [ ] Check sheet six of `LAB_CARDS.pdf`.
- [ ] Read the last line.

**Look**

- [ ] The last line says `PASS`.
- [ ] No wrong status word, no missing sample, no fall of `RUN_OK`.

**If it is not right**

- `FAIL`: write it down, find the cause, then start the whole step again. The page [When something is wrong](when-something-is-wrong.md) helps.
- `NOT DONE`: stop and check the report. Repeat the command only after a safe restart. Add `--again` to repeat all parts.
- `INVALID`: stop. Find the cause before you repeat the step. If the program cannot show that the board is off, stop and check the supplies.

<a id="stack-E8-01"></a>

### 13. Twenty starts of the stack

**STACK** · `stack-E8-01` · about 1 h 25 min · measuring table

Two boards must start together every time.

[Print the bench worksheets](../docs/LAB_CARDS.pdf) · [Hardware evidence and open checks](../docs/FIRST_BUILD.md)

These steps must be done and good: [Ten minutes with Wi-Fi off and on](#stack-E7-01).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 200 mA. **Off:** EEG, then HOST.

<img src="pictures/stack-E8-01.webp" width="410" alt="Base, top side, marked: TP5, C20, C22, C42, picture 1 of 3">
<img src="pictures/stack-E8-01-2.webp" width="410" alt="Base, top side, marked: TP5, C20, C22, C42, picture 2 of 3">
<img src="pictures/stack-E8-01-3.webp" width="410" alt="Base, top side, marked: TP5, C20, C22, C42, picture 3 of 3">

> [!WARNING]
> - For each pair write the highest signed difference after you subtract the zero reading.
> - Enter that peak and the remaining error in volts as two numbers.
> - Add the error to the peak. Above +0.25 V or error unknown: STOP.
> - Leave the host on for this test. Before each probe move switch the EEG supply off.
> - Check `TP5` and `TP6` below 0.1 V before you move either probe.
> - The ground clip of a probe goes to `TP1` only, never to a supply or signal pin. There it makes a short.
> - "Arm the scope" means: press SINGLE. From then on it waits for the fall.
> - Before the differences: both probes on `TP5` of the base. Write down what the scope shows. Subtract it from every result.
> - The reverse voltages only on the base: `C20`, `C22` and `C42` of the expansion lie between the boards.
> - Any fault or anything warm: EEG supply off first, then the host supply.

- [ ] Put the meter on `TP5` of the base.
- [ ] Keep the scope ready for the second half.
- [ ] Wait for the program before you move the clips to `TP1` of the base.
- [ ] Set 2 V per division for both probes, both zero lines at the bottom edge, trigger mode AUTO.
- [ ] Let the scope subtract: probe 1 minus probe 2.
- [ ] Set 0.2 V per division for the difference, its zero in the middle.
- [ ] Set 20 ms per division.
- [ ] Put the trigger point in the middle of the picture.
- [ ] Trigger on probe 1, falling edge, level 4 V for `TP5`, later 2.3 V for `TP6` and 3.5 V for `C42`.
- [ ] Type `python -m neuronic_recorder bench E8 --board "stack 1"`.
- [ ] Read what it wants connected.
- [ ] Compare it with the table.
- [ ] Answer its questions one after the other.
- [ ] Hide the line of the difference.
- [ ] Keep the peaks and the error on sheet four of `LAB_CARDS.pdf`.
- [ ] Read the last line.

**Look**

- [ ] The last line says `PASS`.
- [ ] 20 starts are complete.
- [ ] `TP5`, `TP6`, `TP8` and `TP9` are right on both boards.
- [ ] No peak plus its error is above +0.25 V, on the base only.

**If it is not right**

- `FAIL`: write it down, find the cause, then start the whole step again. The page [When something is wrong](when-something-is-wrong.md) helps.
- `NOT DONE`: stop and check the report. Repeat the command only after a safe restart. Add `--again` to repeat all parts.
- `INVALID`: stop. Find the cause before you repeat the step. If the program cannot show that the board is off, stop and check the supplies.

## Test F: fault stops and reverse voltage

<a id="stack-F1-01"></a>

### 14. The expansion stops both boards

**STACK** · `stack-F1-01` · about 25 min · measuring table

A fault on one board must stop both.

These steps must be done and good: [Twenty starts of the stack](#stack-E8-01).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 200 mA. **Off:** EEG, then HOST.

<img src="pictures/stack-F1-01.webp" width="700" alt="Base, top side, marked: TP8, TP1, TP2, TP10">

> [!WARNING]
> - Touch `TP8` with the free end of the resistor only when the program says NOW.
> - "Arm the scope" means: press SINGLE. From then on it waits for the fall.
> - Reach `TP8` and `TP1` of the expansion from the side. `TP8` only: the next point is `TP6` with 3.3 V.
> - Never without the 100 ohm.
> - Any fault or anything warm: EEG supply off first, then the host supply.

- [ ] Clip the 100 ohm test part to `TP1` of the expansion. Its other end stays free.
- [ ] Put probe 1 on `TP8` of the expansion.
- [ ] Put probe 2 on `TP2` of the base, later on `TP10`.
- [ ] Put both ground clips on `TP1` of the base.
- [ ] Set 1 V per division for both probes.
- [ ] Set 5 us per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Trigger on probe 1, falling edge, level 1.5 V, single shot.
- [ ] Type `python -m neuronic_recorder bench F1 --board "stack 1"`.
- [ ] Read what it wants connected.
- [ ] Compare it with the table.
- [ ] Answer its questions one after the other.
- [ ] Read the last line.

**Look**

- [ ] The last line says `PASS`.
- [ ] Both `TP9` go low.
- [ ] `RUN_OK` falls within 10 us.
- [ ] The clock at `TP2` stops within 5 us.
- [ ] The recording ends with a mark.

**If it is not right**

- `FAIL`: write it down, find the cause, then start the whole step again. The page [When something is wrong](when-something-is-wrong.md) helps.
- `NOT DONE`: stop and check the report. Repeat the command only after a safe restart. Add `--again` to repeat all parts.
- `INVALID`: stop. Find the cause before you repeat the step. If the program cannot show that the board is off, stop and check the supplies.

<a id="stack-F2-01"></a>

### 15. The base stops the stack

**STACK** · `stack-F2-01` · about 20 min · measuring table

The same from the other side.

[Print the bench worksheets](../docs/LAB_CARDS.pdf) · [Hardware evidence and open checks](../docs/FIRST_BUILD.md)

These steps must be done and good: [The expansion stops both boards](#stack-F1-01).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 200 mA. **Off:** EEG, then HOST.

<img src="pictures/stack-F1-01.webp" width="700" alt="Base, top side, marked: TP8, TP1, TP2, TP10">

> [!WARNING]
> - Touch `TP8` with the free end of the resistor only when the program says NOW.
> - "Arm the scope" means: press SINGLE. From then on it waits for the fall.
> - Touch `TP8` of the base only. The next point is `TP6` with 3.3 V.
> - Never without the 100 ohm.
> - Any fault or anything warm: EEG supply off first, then the host supply.

- [ ] Clip the 100 ohm test part to `TP1` of the base. Its other end stays free.
- [ ] Put both ground clips on `TP1` of the base.
- [ ] Put probe 1 on `TP8` of the base.
- [ ] Put probe 2 on `TP2` of the base, later on `TP10`.
- [ ] Set 1 V per division for both probes.
- [ ] Set 5 us per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Trigger on probe 1, falling edge, level 1.5 V, single shot.
- [ ] Type `python -m neuronic_recorder bench F2 --board "stack 1"`.
- [ ] Read what it wants connected.
- [ ] Compare it with the table.
- [ ] Answer its questions one after the other.
- [ ] Keep the extra test at `RH1` and `RH10` open for the stack too. See sheet five of `LAB_CARDS.pdf`.
- [ ] Read the last line.

**Look**

- [ ] The last line says `PASS`.
- [ ] `TP9` of the base goes low.
- [ ] `TP9` of the expansion stays HIGH. That is right: its own supplies are good.
- [ ] `RUN_OK` falls within 10 us, the clock stops within 5 us.

**If it is not right**

- `FAIL`: write it down, find the cause, then start the whole step again. The page [When something is wrong](when-something-is-wrong.md) helps.
- `NOT DONE`: stop and check the report. Repeat the command only after a safe restart. Add `--again` to repeat all parts.
- `INVALID`: stop. Find the cause before you repeat the step. If the program cannot show that the board is off, stop and check the supplies.

<a id="stack-F3-01"></a>

### 16. The EEG supply goes off while it records

**STACK** · `stack-F3-01` · about 20 min · measuring table

An empty battery later will look like this.

[Print the bench worksheets](../docs/LAB_CARDS.pdf) · [Hardware evidence and open checks](../docs/FIRST_BUILD.md)

These steps must be done and good: [The base stops the stack](#stack-F2-01).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 200 mA. **Off:** EEG, then HOST.

<img src="pictures/stack-F3-01.webp" width="410" alt="Base, top side, marked: TP5, TP6, C20, C22, C42, picture 1 of 3">
<img src="pictures/stack-E8-01-2.webp" width="410" alt="Base, top side, marked: TP5, TP6, C20, C22, C42, picture 2 of 3">
<img src="pictures/stack-E8-01-3.webp" width="410" alt="Base, top side, marked: TP5, TP6, C20, C22, C42, picture 3 of 3">

> [!WARNING]
> - For each pair write the highest signed difference after you subtract the zero reading.
> - Enter that peak and the remaining error in volts as two numbers.
> - Add the error to the peak. Above +0.25 V or error unknown: STOP.
> - Leave the host on for this test. Before each probe move switch the EEG supply off.
> - Check `TP5` and `TP6` below 0.1 V before you move either probe.
> - Only the points on the base.
> - The ground clip of a probe goes to `TP1` only, never to a supply or signal pin. There it makes a short.
> - "Arm the scope" means: press SINGLE. From then on it waits for the fall.
> - Move probes onto `C20`, `C22` and `C42` only with the EEG supply off and below 0.1 V.
> - Any fault or anything warm: EEG supply off first, then the host supply.

- [ ] Take the resistor off.
- [ ] Set 2 V per division for both probes, both zero lines at the bottom edge, trigger mode AUTO.
- [ ] Let the scope subtract: probe 1 minus probe 2.
- [ ] Set 0.2 V per division for the difference, its zero in the middle.
- [ ] Read the next lines first.
- [ ] Move probes only when the program asks for it.
- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Put both ground clips on `TP1`.
- [ ] Put both probes on `TP5`.
- [ ] With power as in the program write down the difference.
- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Put probe 2 on `C20`, lower pad.
- [ ] Switch the EEG supply on.
- [ ] Later, only with the EEG supply off and below 0.1 V: probe 1 on `TP6`, probe 2 on `C22`, also the LOWER pad. At the end: probe 1 on `C42`, LEFT pad, probe 2 on `TP5`.
- [ ] Set 20 ms per division.
- [ ] Put the trigger point in the middle of the picture.
- [ ] Trigger on probe 1, falling edge, level 4 V for `TP5`, later 2.3 V for `TP6` and 3.5 V for `C42`.
- [ ] Type `python -m neuronic_recorder bench F3 --board "stack 1"`.
- [ ] Read what it wants connected.
- [ ] Compare it with the table.
- [ ] Answer its questions one after the other.
- [ ] Hide the line of the difference.
- [ ] Keep the peaks and the error on sheet four of `LAB_CARDS.pdf`.
- [ ] Read the last line.

**Look**

- [ ] The last line says `PASS`.
- [ ] `RUN_OK` falls and the recording ends.
- [ ] No peak plus its error is above +0.25 V.

**If it is not right**

- `FAIL`: write it down, find the cause, then start the whole step again. The page [When something is wrong](when-something-is-wrong.md) helps.
- `NOT DONE`: stop and check the report. Repeat the command only after a safe restart. Add `--again` to repeat all parts.
- `INVALID`: stop. Find the cause before you repeat the step. If the program cannot show that the board is off, stop and check the supplies.

<a id="stack-F4-01"></a>

### 17. The host supply goes off while it records

**STACK** · `stack-F4-01` · about 20 min · measuring table

The board must be safe when the controller dies.

[Print the bench worksheets](../docs/LAB_CARDS.pdf) · [Hardware evidence and open checks](../docs/FIRST_BUILD.md)

These steps must be done and good: [The EEG supply goes off while it records](#stack-F3-01).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 200 mA. **Off:** EEG, then HOST.

<img src="pictures/stack-F4-01.webp" width="700" alt="Base, top side, marked: U4, U5, U7">

> [!WARNING]
> - Switch only the HOST supply off when the program asks for it.
> - The EEG supply is still on: do not slip between two legs.
> - Any fault or anything warm: EEG supply off first, then the host supply.

- [ ] Take all probes off.
- [ ] Have the meter ready for the outputs of `U4`, `U5` and `U7` of the base.
- [ ] Type `python -m neuronic_recorder bench F4 --board "stack 1"`.
- [ ] Read what it wants connected.
- [ ] Compare it with the table.
- [ ] Answer its questions one after the other.
- [ ] Write down the reason of the restart on sheet six of `LAB_CARDS.pdf`.
- [ ] Read the last line.

**Look**

- [ ] The last line says `PASS`.
- [ ] All buffers are off.
- [ ] Both chip selects are high.
- [ ] No damage: normal current, nothing warm.
- [ ] After switching on again: a clean start.

**If it is not right**

- `FAIL`: write it down, find the cause, then start the whole step again. The page [When something is wrong](when-something-is-wrong.md) helps.
- `NOT DONE`: stop and check the report. Repeat the command only after a safe restart. Add `--again` to repeat all parts.
- `INVALID`: stop. Find the cause before you repeat the step. If the program cannot show that the board is off, stop and check the supplies.

<a id="stack-F5-01"></a>

### 18. The RUN_OK wire comes off

**STACK** · `stack-F5-01` · about 10 min · measuring table

A loose wire must never look like good data.

These steps must be done and good: [The host supply goes off while it records](#stack-F4-01).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 200 mA. **Off:** EEG, then HOST.

<img src="pictures/stack-F5-01.webp" width="700" alt="Base, top side, marked: TP10">

> [!WARNING]
> - Pull only the single wire at `TP10`, and only when the program says NOW.
> - Put it back with both supplies off. Onto `TP10`, never onto `SW1`.
> - Any fault or anything warm: EEG supply off first, then the host supply.

- [ ] Type `python -m neuronic_recorder bench F5 --board "stack 1"`.
- [ ] Read what it wants connected.
- [ ] Compare it with the table.
- [ ] Answer its questions one after the other.
- [ ] Read the last line.

**Look**

- [ ] The last line says `PASS`.
- [ ] The recording ends.
- [ ] The controller reports `not ready`.

**If it is not right**

- `FAIL`: write it down, find the cause, then start the whole step again. The page [When something is wrong](when-something-is-wrong.md) helps.
- `NOT DONE`: stop and check the report. Repeat the command only after a safe restart. Add `--again` to repeat all parts.
- `INVALID`: stop. Find the cause before you repeat the step. If the program cannot show that the board is off, stop and check the supplies.

<a id="stack-F6-01"></a>

### 19. The wrong order of the supplies

**STACK** · `stack-F6-01` · about 10 min · measuring table

Some day you will do it by mistake. It must not hurt.

These steps must be done and good: [The RUN_OK wire comes off](#stack-F5-01).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 200 mA. **Off:** EEG, then HOST.

> [!WARNING]
> - Only in this one test the EEG supply goes on first.
> - Any fault or anything warm: EEG supply off first, then the host supply.

- [ ] Type `python -m neuronic_recorder bench F6 --board "stack 1"`.
- [ ] Read what it wants connected.
- [ ] Compare it with the table.
- [ ] Answer its questions one after the other.
- [ ] Read the last line.

**Look**

- [ ] The last line says `PASS`.
- [ ] No supply reaches its limit.
- [ ] A clean start follows.

**If it is not right**

- `FAIL`: write it down, find the cause, then start the whole step again. The page [When something is wrong](when-something-is-wrong.md) helps.
- `NOT DONE`: stop and check the report. Repeat the command only after a safe restart. Add `--again` to repeat all parts.
- `INVALID`: stop. Find the cause before you repeat the step. If the program cannot show that the board is off, stop and check the supplies.

## Test G: noise, hum and BIAS of the stack

<a id="stack-G1-01"></a>

### 20. Noise with quiet inputs

**STACK** · `stack-G1-01` · about 10 min · measuring table

This is the noise with the G1 setup. G2, G3 and G10 compare with it.

These steps must be done and good: [The wrong order of the supplies](#stack-F6-01), [Build six more leads for the dummy source](15-expansion-u1.md#stack-0-01).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 200 mA. **Off:** EEG, then HOST.

> [!WARNING]
> - BIAS is off here. The program does that.
> - A new day? Then do the steps with the 5 V of the carrier and "Connect everything" again first.
> - Any fault or anything warm: EEG supply off first, then the host supply.

- [ ] Use your board or stack label in place of the example.
- [ ] Keep the same label for this set of boards.
- [ ] A new day starts a new visit. If the tools or settings changed today, add `--new-visit` once to the first command.
- [ ] Unplug the charger of the laptop. It runs on its battery now.
- [ ] Look: no probe of the scope is on the board.
- [ ] Check: divider and 1 uF on S, 10 kohm in every lead.
- [ ] Close the metal box.
- [ ] Put laptop and phone one metre away.
- [ ] Type `python -m neuronic_recorder bench G1 --board "stack 1" --setup stack`.
- [ ] Read what it wants connected.
- [ ] Compare it with the table.
- [ ] Answer its questions one after the other.
- [ ] Read the last line.

**Look**

- [ ] The last line says `PASS`.
- [ ] Noise of each channel is about 0.5 uV rms. The program takes 0.25 to 1.0 uV as good.

**If it is not right**

- One channel is noisy: its lead or its jack. Exchange two leads and look if the noise moves.
- All channels are noisy: is the box closed and joined with `TP1`? Is the laptop on its battery?
- `FAIL`: write it down, find the cause, then start the whole step again. The page [When something is wrong](when-something-is-wrong.md) helps.
- `NOT DONE`: stop and check the report. Repeat the command only after a safe restart. Add `--again` to repeat all parts.
- `INVALID`: stop. Find the cause before you repeat the step. If the program cannot show that the board is off, stop and check the supplies.

<a id="stack-G2-01"></a>

### 21. Noise with 200 kohm in one lead

**STACK** · `stack-G2-01` · about 1 h · measuring table

It shows how a bad contact would look.

These steps must be done and good: [Noise with quiet inputs](#stack-G1-01).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 200 mA. **Off:** EEG, then HOST.

> [!WARNING]
> - It asks for 12 channels, one after the other. Only one resistor is changed at a time. Channels 7 to 12 are `X1` to `X6`.
> - Any fault or anything warm: EEG supply off first, then the host supply.

- [ ] Check the report first. You need a passed G1 for these boards, this visit, these settings and this program.
- [ ] If that G1 is missing, stop here.
- [ ] Have one 200 kohm resistor ready.
- [ ] Leave the charger of the laptop unplugged.
- [ ] Type `python -m neuronic_recorder bench G2 --board "stack 1" --setup stack`.
- [ ] Read what it wants connected.
- [ ] Compare it with the table.
- [ ] Answer its questions one after the other.
- [ ] Wait until it names a channel.
- [ ] Switch the EEG supply off.
- [ ] Switch the host supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Open the metal box.
- [ ] Pull the 10 kohm of this channel out of its two holes.
- [ ] Plug the 200 kohm in. All others have 10 kohm.
- [ ] Close the box.
- [ ] Switch the host supply on.
- [ ] Switch the EEG supply on.
- [ ] Do the same for every channel that it names. The 10 kohm goes back each time.
- [ ] After the last channel switch both supplies off again, EEG first.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Put the last 10 kohm back.
- [ ] Close the box.
- [ ] Switch the host supply on.
- [ ] Switch the EEG supply on.
- [ ] Read the last line.

**Look**

- [ ] The last line says `PASS`.
- [ ] The program only writes these values down. The plan sets no limit.

**If it is not right**

- No good G1 for this visit: generator off, EEG off, host off. Wait for `TP5` and `TP6` below 0.1 V. Start from the G1 setup. Repeat the tests that use G1.
- `FAIL`: write it down, find the cause, then start the whole step again. The page [When something is wrong](when-something-is-wrong.md) helps.
- `NOT DONE`: stop and check the report. Repeat the command only after a safe restart. Add `--again` to repeat all parts.
- `INVALID`: stop. Find the cause before you repeat the step. If the program cannot show that the board is off, stop and check the supplies.

<a id="stack-G3-01"></a>

### 22. Noise with Wi-Fi

**STACK** · `stack-G3-01` · about 20 min · measuring table

The radio sits 20 cm from the inputs. This shows what it does.

[Print the bench worksheets](../docs/LAB_CARDS.pdf) · [Hardware evidence and open checks](../docs/FIRST_BUILD.md)

These steps must be done and good: [Noise with quiet inputs](#stack-G1-01).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 200 mA. **Off:** EEG, then HOST.

> [!WARNING]
> - The program switches the radio off for 10 s again and again. If Windows leaves the network, join it again by hand. The program waits up to 5 minutes.
> - Any fault or anything warm: EEG supply off first, then the host supply.

- [ ] Check the report first. You need a passed G1 for these boards, this visit, these settings and this program.
- [ ] If that G1 is missing, stop here.
- [ ] Switch off "Connect automatically" for the other networks in Windows.
- [ ] Make sure that 5 GB of the disk are free.
- [ ] Type `python -m neuronic_recorder bench G3 --board "stack 1" --setup stack`.
- [ ] Read what it wants connected.
- [ ] Compare it with the table.
- [ ] Answer its questions one after the other.
- [ ] Keep the time until Wi-Fi comes back.
- [ ] Mark open tests on sheet six of `LAB_CARDS.pdf`.
- [ ] Read the last line.

**Look**

- [ ] The last line says `PASS`.
- [ ] The program only writes these values down. The plan sets no limit.

**If it is not right**

- No good G1 for this visit: generator off, EEG off, host off. Wait for `TP5` and `TP6` below 0.1 V. Start from the G1 setup. Repeat the tests that use G1.
- `FAIL`: write it down, find the cause, then start the whole step again. The page [When something is wrong](when-something-is-wrong.md) helps.
- `NOT DONE`: stop and check the report. Repeat the command only after a safe restart. Add `--again` to repeat all parts.
- `INVALID`: stop. Find the cause before you repeat the step. If the program cannot show that the board is off, stop and check the supplies.

<a id="stack-G4-01"></a>

### 23. Base against expansion

**STACK** · `stack-G4-01` · about 10 min · measuring table

Both boards should be equally quiet.

These steps must be done and good: [Noise with quiet inputs](#stack-G1-01).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 200 mA. **Off:** EEG, then HOST.

> [!WARNING]
> - Any fault or anything warm: EEG supply off first, then the host supply.

- [ ] Type `python -m neuronic_recorder bench G4 --board "stack 1"`.
- [ ] Read what it wants connected.
- [ ] Compare it with the table.
- [ ] Answer its questions one after the other.
- [ ] Read the last line.

**Look**

- [ ] The last line says `PASS`.
- [ ] The program compares equal channels and writes it down. The plan sets no limit.

**If it is not right**

- `FAIL`: write it down, find the cause, then start the whole step again. The page [When something is wrong](when-something-is-wrong.md) helps.
- `NOT DONE`: stop and check the report. Repeat the command only after a safe restart. Add `--again` to repeat all parts.
- `INVALID`: stop. Find the cause before you repeat the step. If the program cannot show that the board is off, stop and check the supplies.

<a id="stack-G5-01"></a>

### 24. Change the dummy source for BIAS

**STACK** · `stack-G5-01` · about 15 min · measuring table

BIAS drives S itself. With the divider the measurement would mean nothing.

These steps must be done and good: [Base against expansion](#stack-G4-01).

<img src="pictures/stack-G5-01.webp" width="700" alt="Dummy source for BIAS: without divider and 1 uF, 100 pF from S to TP1, generator through 10 Mohm.">

> [!WARNING]
> - The two 100 kohm resistors are never used together with BIAS.
> - The generator only goes to the wire `GEN`: there the 10 Mohm resistor is in between. Never straight to S.
> - No room left at the pin `TP1`? Put the ground clip onto the metal of the clip `TP1` of the dummy source.

- [ ] Type `python -m neuronic_recorder send "SLEEP" --tcp 192.168.4.1`.
- [ ] Switch the EEG supply off.
- [ ] Switch the host supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Open the metal box.
- [ ] Pull both 100 kohm resistors out.
- [ ] Pull the 1 uF out.
- [ ] Plug the 100 pF from S to the second hole `TP1`.
- [ ] Put the three parts into the bag of the test parts.
- [ ] Close the box.
- [ ] Check that the BIAS lead is in `J10` of the base.
- [ ] Connect the ground clip of the generator to `TP1`, the same pin as the scope.
- [ ] Connect the generator to the wire `GEN` of the dummy source. Its output stays off.

**Look**

- [ ] S has no 100 kohm and no 1 uF any more.
- [ ] The generator is off.

<a id="stack-G5-02"></a>

### 25. BIAS on, at rest

**STACK** · `stack-G5-02` · about 10 min · measuring table

BIAS must rest in the middle between 0 V and 5 V.

These steps must be done and good: [Change the dummy source for BIAS](#stack-G5-01).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 200 mA. **Off:** EEG, then HOST.

<img src="pictures/stack-G5-02.webp" width="700" alt="Base, top side, marked: R20, TP5, picture 1 of 2">
<img src="pictures/stack-G5-02-2.webp" width="700" alt="Base, top side, marked: R20, TP5, picture 2 of 2">

> [!WARNING]
> - If the line rings or sits at 0 V or 5 V: EEG supply off at once.
> - Any fault or anything warm: EEG supply off first, then the host supply.

- [ ] Switch the host supply on.
- [ ] Switch the EEG supply on.
- [ ] Type `python -m neuronic_recorder bench G5 --board "stack 1" --setup stack`.
- [ ] Read what it wants connected.
- [ ] Compare it with the table.
- [ ] Answer its questions one after the other.
- [ ] Read the last line.

**Look**

- [ ] The last line says `PASS`.
- [ ] `R20`, left pad, is at half of `TP5`, within 0.1 V.

**If it is not right**

- `FAIL`: write it down, find the cause, then start the whole step again. The page [When something is wrong](when-something-is-wrong.md) helps.
- `NOT DONE`: stop and check the report. Repeat the command only after a safe restart. Add `--again` to repeat all parts.
- `INVALID`: stop. Find the cause before you repeat the step. If the program cannot show that the board is off, stop and check the supplies.

<a id="stack-G6-01"></a>

### 26. BIAS answers a step

**STACK** · `stack-G6-01` · about 25 min · measuring table

A BIAS circuit that swings would make every recording useless.

These steps must be done and good: [BIAS on, at rest](#stack-G5-02).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 200 mA. **Off:** EEG, then HOST.

<img src="pictures/stack-G6-01.webp" width="700" alt="Base, top side, marked: R20, picture 1 of 2">
<img src="pictures/stack-G5-02-2.webp" width="700" alt="Base, top side, marked: R20, picture 2 of 2">

> [!WARNING]
> - If the line rings or sits at 0 V or 5 V: EEG supply off at once.
> - The generator is on only while the board has power. Before every switching off: generator off first.
> - You type and hold a probe at the same time: use one of the holders for probe 1, or ask a second person.
> - The generator goes up, `R20` goes down: that is the minus sign of the step.
> - When the program switches BIAS on, the line can jump out of the picture. Move it back.
> - Any fault or anything warm: EEG supply off first, then the host supply.

- [ ] Look at both supplies. They are still on from the step before.
- [ ] If not: switch the host supply on, then the EEG supply on.
- [ ] Set the generator to a 5 Hz square wave, 2 V peak to peak, offset 0 V.
- [ ] Switch its output on.
- [ ] Put both ground clips on `TP1`.
- [ ] Put probe 1 on `R20`, left pad.
- [ ] Clip probe 2 to the output of the generator, before the 10 Mohm.
- [ ] Trigger on probe 2, rising edge, level 0 V, mode NORMAL.
- [ ] Set 2 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Set 50 mV per division for probe 1 and 1 V for probe 2.
- [ ] Put the zero line of probe 2 in the middle of the picture.
- [ ] Move the line of probe 1 into the picture.
- [ ] Type `python -m neuronic_recorder bench G6 --board "stack 1" --setup stack`.
- [ ] Read what it wants connected.
- [ ] Compare it with the table.
- [ ] Answer its questions one after the other.
- [ ] Read the last line.

**Look**

- [ ] The last line says `PASS`.
- [ ] The step is about -0.185 V with 6 pairs, within 15 %. Only the base drives BIAS.
- [ ] Overshoot at most 10 %. Quiet within 5 ms.

**If it is not right**

- Overshoot above 10 %: fit `R20` = 150 kohm and repeat from G6. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues) first.
- `FAIL`: write it down, find the cause, then start the whole step again. The page [When something is wrong](when-something-is-wrong.md) helps.
- `NOT DONE`: stop and check the report. Repeat the command only after a safe restart. Add `--again` to repeat all parts.
- `INVALID`: stop. Find the cause before you repeat the step. If the program cannot show that the board is off, stop and check the supplies.

<a id="stack-G7-01"></a>

### 27. Change the dummy source for bad contacts

**STACK** · `stack-G7-01` · about 10 min · measuring table

An electrode with a bad contact looks like 200 kohm. The 1 nF is a long cable.

These steps must be done and good: [BIAS answers a step](#stack-G6-01).

<img src="pictures/stack-G7-01.webp" width="700" alt="Dummy source for bad contacts: 200 kohm at J9 and J10, 1 nF from TP1 to J10.">

> [!WARNING]
> - The generator is on only while the board has power. Before every switching off: generator off first.
> - Only `J9` and `J10` get 200 kohm. All others keep 10 kohm.

- [ ] Switch the output of the generator off.
- [ ] Switch the EEG supply off.
- [ ] Switch the host supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Open the metal box.
- [ ] Pull the 10 kohm resistors at `J9` (REF) and `J10` (BIAS) out.
- [ ] Plug 200 kohm in at both places.
- [ ] Push a short bare wire into a free hole `TP1`.
- [ ] Clip the 1 nF from this wire to the resistor at `J10`, on the side of the names.
- [ ] Make sure that no clip touches another part.

**Look**

- [ ] 200 kohm sits at `J9` and at `J10`.
- [ ] The 1 nF goes from `TP1` to the resistor at `J10`.
- [ ] Both supplies and the generator are off.

<a id="stack-G7-02"></a>

### 28. BIAS under stress

**STACK** · `stack-G7-02` · about 15 min · measuring table

It imitates very bad contacts.

These steps must be done and good: [Change the dummy source for bad contacts](#stack-G7-01).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 200 mA. **Off:** EEG, then HOST.

<img src="pictures/stack-G6-01.webp" width="700" alt="Base, top side, marked: R20, picture 1 of 2">
<img src="pictures/stack-G5-02-2.webp" width="700" alt="Base, top side, marked: R20, picture 2 of 2">

> [!WARNING]
> - If the line rings or sits at 0 V or 5 V: EEG supply off at once.
> - The generator is on only while the board has power. Before every switching off: generator off first.
> - Did you stop in the middle? The 1 nF must come off and the 10 kohm must go back all the same.
> - Any fault or anything warm: EEG supply off first, then the host supply.

- [ ] Switch the host supply on.
- [ ] Switch the EEG supply on.
- [ ] Switch the output of the generator on: the same wave as in G6.
- [ ] Look: probes and scope are set as in G6.
- [ ] Type `python -m neuronic_recorder bench G7 --board "stack 1" --setup stack`.
- [ ] Read what it wants connected.
- [ ] Compare it with the table.
- [ ] Answer its questions one after the other.
- [ ] Wait until it asks you to take the 1 nF off.
- [ ] Switch the output of the generator off.
- [ ] Take probe 2 off the generator.
- [ ] Switch the EEG supply off.
- [ ] Switch the host supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Take the 1 nF and the bare wire off.
- [ ] Put the 10 kohm back at `J9` and `J10`.
- [ ] Close the box.
- [ ] Switch the host supply on.
- [ ] Switch the EEG supply on.
- [ ] Press Enter. Answer the last question.
- [ ] Read the last line.

**Look**

- [ ] The last line says `PASS`.
- [ ] Overshoot at most 25 %.

**If it is not right**

- `FAIL`: write it down, find the cause, then start the whole step again. The page [When something is wrong](when-something-is-wrong.md) helps.
- `NOT DONE`: stop and check the report. Repeat the command only after a safe restart. Add `--again` to repeat all parts.
- `INVALID`: stop. Find the cause before you repeat the step. If the program cannot show that the board is off, stop and check the supplies.

<a id="stack-G8-01"></a>

### 29. BIAS comes back after a push

**STACK** · `stack-G8-01` · about 15 min · measuring table

After a disturbance the instrument must work again quickly.

These steps must be done and good: [BIAS under stress](#stack-G7-02).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 200 mA. **Off:** EEG, then HOST.

<img src="pictures/stack-G6-01.webp" width="700" alt="Base, top side, marked: R20, picture 1 of 2">
<img src="pictures/stack-G5-02-2.webp" width="700" alt="Base, top side, marked: R20, picture 2 of 2">

> [!WARNING]
> - If the line rings or sits at 0 V or 5 V: EEG supply off at once.
> - `PULL` has 10 kohm inside. Never pull S straight.
> - Hold the clip only by its sleeve.
> - `PULL` stays in S until both supplies are off. That is in the next step.
> - `TP5` and `TP6` are neighbours. Touch only `TP5`.
> - `R20` moves the other way: S at 5 V pulls it down, S at ground pushes it up. No picture? Exchange rising and falling edge.
> - The scope can draw a picture when BIAS starts and when the clip touches. Only the last one counts: it comes when you let go.
> - Any fault or anything warm: EEG supply off first, then the host supply.

- [ ] Make sure that the output of the generator is off.
- [ ] Switch the EEG supply off.
- [ ] Switch the host supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Open the metal box.
- [ ] Push the bare end of `PULL` into a free hole of S.
- [ ] Lay its clip on the mat. It touches nothing yet.
- [ ] Leave probe 1 on `R20`.
- [ ] Set 1 V per division, the zero line at the bottom edge.
- [ ] Set 1 ms per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Trigger on probe 1, rising edge, level 1 V, mode NORMAL.
- [ ] Switch the host supply on.
- [ ] Switch the EEG supply on.
- [ ] Type `python -m neuronic_recorder bench G8 --board "stack 1" --setup stack`.
- [ ] Read what it wants connected.
- [ ] Compare it with the table.
- [ ] Answer its questions one after the other.
- [ ] Touch `TP5` with the clip of `PULL` for one second.
- [ ] Let go.
- [ ] Look at the scope: how fast does the signal come back?
- [ ] Set the trigger to the falling edge, level 4 V.
- [ ] Do the same at `TP1`.
- [ ] Answer its questions.
- [ ] Lay the clip of `PULL` back on the mat.
- [ ] Read the last line.

**Look**

- [ ] The last line says `PASS`.
- [ ] It is back at half within 3 ms, from 5 V and from ground.

**If it is not right**

- `FAIL`: write it down, find the cause, then start the whole step again. The page [When something is wrong](when-something-is-wrong.md) helps.
- `NOT DONE`: stop and check the report. Repeat the command only after a safe restart. Add `--again` to repeat all parts.
- `INVALID`: stop. Find the cause before you repeat the step. If the program cannot show that the board is off, stop and check the supplies.

<a id="stack-G9-01"></a>

### 30. 50 Hz with and without BIAS

**STACK** · `stack-G9-01` · about 15 min · measuring table

The mains hums at 50 Hz everywhere. BIAS takes most of it away.

These steps must be done and good: [BIAS comes back after a push](#stack-G8-01).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 200 mA. **Off:** EEG, then HOST.

> [!WARNING]
> - If the line rings or sits at 0 V or 5 V: EEG supply off at once.
> - The generator is on only while the board has power. Before every switching off: generator off first.
> - Any fault or anything warm: EEG supply off first, then the host supply.

- [ ] Switch the EEG supply off.
- [ ] Switch the host supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Open the metal box.
- [ ] Pull `PULL` out of S.
- [ ] Pull the 10 kohm resistor at `J1` out.
- [ ] Plug 200 kohm in.
- [ ] Close the box.
- [ ] Take the probe off `R20`.
- [ ] Switch the host supply on.
- [ ] Switch the EEG supply on.
- [ ] Set the generator to a 50 Hz sine, 2 V peak to peak.
- [ ] Switch its output on.
- [ ] Type `python -m neuronic_recorder bench G9 --board "stack 1" --setup stack`.
- [ ] Read what it wants connected.
- [ ] Compare it with the table.
- [ ] Answer its questions one after the other.
- [ ] Read the last line.

**Look**

- [ ] The last line says `PASS`.
- [ ] BIAS makes the 50 Hz 12 to 18 dB smaller.

**If it is not right**

- `shows no clear 50 Hz`: the generator is off or set to another wave.
- `FAIL`: write it down, find the cause, then start the whole step again. The page [When something is wrong](when-something-is-wrong.md) helps.
- `NOT DONE`: stop and check the report. Repeat the command only after a safe restart. Add `--again` to repeat all parts.
- `INVALID`: stop. Find the cause before you repeat the step. If the program cannot show that the board is off, stop and check the supplies.

<a id="stack-G10-01"></a>

### 31. Noise with BIAS on

**STACK** · `stack-G10-01` · about 10 min · measuring table

BIAS must not bring its own noise.

These steps must be done and good: [50 Hz with and without BIAS](#stack-G9-01).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 200 mA. **Off:** EEG, then HOST.

> [!WARNING]
> - If the line rings or sits at 0 V or 5 V: EEG supply off at once.
> - The 100 pF stays on S. Both 100 kohm and the 1 uF stay off.
> - Any fault or anything warm: EEG supply off first, then the host supply.

- [ ] Check the report first. You need a passed G1 for these boards, this visit, these settings and this program.
- [ ] If that G1 is missing, stop here.
- [ ] Switch the output of the generator off.
- [ ] Switch the EEG supply off.
- [ ] Switch the host supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Unplug the generator from `GEN`.
- [ ] Take the ground clip of the generator off `TP1`.
- [ ] Open the metal box.
- [ ] Pull the 200 kohm at `J1` out.
- [ ] Put the 10 kohm back.
- [ ] Close the metal box.
- [ ] Look: no probe of the scope is on the board.
- [ ] Look: the charger of the laptop is unplugged.
- [ ] Put laptop and phone one metre away.
- [ ] Switch the host supply on.
- [ ] Switch the EEG supply on.
- [ ] Type `python -m neuronic_recorder bench G10 --board "stack 1" --setup stack`.
- [ ] Read what it wants connected.
- [ ] Compare it with the table.
- [ ] Answer its questions one after the other.
- [ ] Read the last line.

**Look**

- [ ] The last line says `PASS`.
- [ ] Not more than 10 % noisier than in G1.

**If it is not right**

- No good G1 for this visit: generator off, EEG off, host off. Wait for `TP5` and `TP6` below 0.1 V. Start from the G1 setup. Repeat the tests that use G1.
- `FAIL`: write it down, find the cause, then start the whole step again. The page [When something is wrong](when-something-is-wrong.md) helps.
- `NOT DONE`: stop and check the report. Repeat the command only after a safe restart. Add `--again` to repeat all parts.
- `INVALID`: stop. Find the cause before you repeat the step. If the program cannot show that the board is off, stop and check the supplies.

<a id="stack-end-01"></a>

### 32. Switch off and store the stack

**STACK** · `stack-end-01` · about 20 min · measuring table

The instrument has passed its plan. That is a result to be proud of.

These steps must be done and good: [Noise with BIAS on](#stack-G10-01).

> [!WARNING]
> - **The tests do not prove that it is safe on a person.** The boards have no isolation. Electrodes stay off people and animals.
> - Never separate the boards under power.

- [ ] Type `python -m neuronic_recorder send "SLEEP" --tcp 192.168.4.1`.
- [ ] Switch the EEG supply off.
- [ ] Switch the host supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Take off the generator and all probes.
- [ ] Unplug the EEG lead, the ribbon and the RUN_OK wire.
- [ ] Pull the module out.
- [ ] Unplug the dummy source.
- [ ] Copy the folder `data` to a USB stick.
- [ ] Put the stack into a stiff box, standing on its feet.

**Look**

- [ ] The notebook says PASSED for the Tests A to G.

---

Before: [16. Test D of the expansion](16-test-d.md) | [All pages](README.md)
