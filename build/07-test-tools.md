# 7. Tools for the tests

Before: [6. Carrier and cables](06-carrier.md) | [All pages](README.md) | Next: [8a. Base: stages 0 and 1](08a-base-power-section.md)

Interrupter, leads and loads for Test A.

| | |
| --- | --- |
| Steps | 7 |
| Time | 3 h 10 min at the soldering table. Estimated, not measured. Take more time if you need it. |
| Before this page | [6. Carrier and cables](06-carrier.md) |

**Electrodes stay off people and animals.**

<details><summary><b>The 7 steps of this page</b></summary>

1. [Solder the two transistors onto adapters](#tool-01)
2. [Build the supply interrupter](#tool-02)
3. [Measure the interrupter without power](#tool-03)
4. [Build the supply lead of the expansion](#tool-04)
5. [Build the two loads and two clip leads](#tool-05)
6. [Prepare the wires of the pulse source](#tool-06)
7. [Learn the pulse source](#tool-07)

</details>

<details><summary><b>What lies on the table</b></summary>

| Thing | What for | If you have none |
| --- | --- | --- |
| Soldering iron with a set temperature, fine chisel tip and a thinner tip | All joints. | Nothing. An iron without a set temperature is too hot. |
| Solder wire Chip Quik SMD2SW.015, 60/40, 0.38 mm | All joints. | Another thin 60/40 wire with flux inside. No lead-free wire. |
| Flux gel, no-clean | It makes solder flow. Without it the 64 legs do not work. | Nothing. |
| Magnifier 10x | You check every joint and read the prints with it. | The camera of a phone, very close. |
| Transistor AO3401A | The switch of the interrupter. | Nothing. |
| Two adapters for the case SOT-23 | They hold the two transistors of the interrupter. | Three stiff wires. That is hard to do. |
| Pin strip 1x40, 2.54 mm, pins 0.64 mm square | It gives the single pins for boards, carrier and adapters. | Single pins `61300111121`. |
| Wrist strap against static charge | It protects the chips from sparks. | Touch bare metal of a heater often. That is worse. |
| Multimeter with capacitance and 10 Mohm range | For about 400 readings. | Nothing. |
| Two tweezers, one straight, one bent | They hold the small parts. | One fine pair. |
| Pen and a fine paint marker | For notes and marks. | Nail polish for the marks. |
| Two perfboards 50 x 70 mm | Interrupter and dummy source. | A rest of any perfboard. |
| Two resistors 1 kohm | Interrupter and scope check. | Nothing. |
| Two resistors 100 ohm | Interrupter, and Tests C6, F1 and F2. | Take the one of the interrupter after Test A of both boards. |
| Three resistors 100 kohm | Interrupter and dummy source. | Nothing. |
| Two capacitors 100 uF, 25 V, 6.3 mm | One on the carrier, one in the interrupter. | Nothing. |
| 4 mm plugs, four red and four black | For the EEG lead, the host lead, the interrupter and the lead of the expansion. | Eight of one colour. Then the red sleeve and a label mark plus. |
| Thin insulated wire | Connections and the wire at `SW1`. | One wire of the network cable. |
| 20 small clips with plastic sleeve | Loads, leads and dummy source. | Nothing. |
| Red shrink sleeve, 3 mm | It marks plus. | Red tape. |
| Sticky labels and paper flags | For wires that look the same. | Paper and tape. |
| Small side cutters | They cut wires. | Sharp nail clippers for thin wire. |
| Two flexible wires, red and black, about 22 AWG, 1 m each | The host lead and the lead of the expansion, 50 cm each. | Your own test leads, cut in the middle. |
| Resistor 2.2 ohm, 0.5 W | In the test lead of the expansion. | Nothing. |
| Two diodes 1N5819 | One on the carrier, one in the test lead of the expansion. | Nothing. |
| Shrink sleeve or insulating sleeve | It covers bare wires. | The empty insulation of a wire. |
| Two resistors 330 ohm, 0.5 W | A load for the supplies. | Two 680 ohm in parallel for each one. |
| Resistor 680 ohm | The load at 3.3 V. | Nothing. |
| Three jumper wires with a socket on both ends, 20 cm | RUN_OK and the two wires of the pulse source. | A jumper wire and a short pin. |
| 25 resistors 10 kohm | Dummy source, test plug and tests. | Nothing. |
| ESP32-S3-Zero with pins | The controller. In Test A it is the pulse source. | Nothing. No other ESP32 fits. |
| Laptop with Windows | These pages, the program and the recordings. | Nothing. |
| USB-C cable that carries data | It writes the program onto the module. | Another one. Many cables only charge. |
| Folder `flash-kit` (Way A only, not yet available) | The program for the module, with files to double-click. | Not needed. |
| PuTTY serial terminal (Way B only, https://www.putty.org/) | Serial terminal for the pulse source in Test A (Way B). | Install before Test A if you use Way B; Way A uses `PULSE SOURCE WINDOW.bat`. |

</details>

<a id="tool-01"></a>

### 1. Solder the two transistors onto adapters

`tool-01` · about 30 min · soldering table

The supply interrupter opens and closes the plus wire for an exact time. These two are its switch.

<img src="pictures/tool-01.webp" width="700" alt="SOT-23 from above, single leg up: gate lower left, source lower right, drain at the top. Beside it the two adapters with P and N.">

> [!WARNING]
> - They look the same. Open the second bag only when the first adapter has its letter.
> - Wear the wrist strap.

- [ ] Take two adapter boards for the case SOT-23.
- [ ] Take the transistor AO3401A out of its bag.
- [ ] Solder it to the first adapter.
- [ ] Write `P` on this adapter.
- [ ] Take one AO3400A out of its bag. Four others are for the boards.
- [ ] Solder it to the second adapter.
- [ ] Write `N` on this adapter.
- [ ] Solder three pins of the 1x40 strip to each adapter.

How to do it: [Small chip with 3 to 8 legs](techniques.md#sot-small), [film](films/sot-small.mp4).

**Look**

- [ ] Seen from above with the single leg up: the lower left leg is the gate, the lower right leg is the source, the single leg is the drain.
- [ ] Diode test on P: red on the drain, black on the source shows a number. The other way round it shows open.
- [ ] Diode test on N: red on the source, black on the drain shows a number. The other way round it shows open.
- [ ] The gate reads open to both others, on both adapters.

**If it is not right**

- Open both ways: a leg is not soldered.
- A number both ways: a bridge or a dead transistor.

<a id="tool-02"></a>

### 2. Build the supply interrupter

`tool-02` · about 1 h · soldering table

A short break of the supply is the most dangerous moment for `U1`. This tool makes such breaks on purpose, before `U1` is there.

<img src="pictures/tool-02.webp" width="700" alt="Circuit and hole drawing of the supply interrupter: PLUS IN, 100 uF, P-channel with 1 kohm from gate to source, N-channel with 100 kohm from gate to MINUS and 100 ohm to PULSE, outputs BOARD + and BOARD -., picture 1 of 2">
<img src="pictures/tool-02-2.webp" width="700" alt="Circuit and hole drawing of the supply interrupter: PLUS IN, 100 uF, P-channel with 1 kohm from gate to source, N-channel with 100 kohm from gate to MINUS and 100 ohm to PULSE, outputs BOARD + and BOARD -., picture 2 of 2">

> [!WARNING]
> - The capacitor sits BEFORE the switch, at PLUS IN. Its stripe goes to MINUS.
> - The ground of the pulse source does NOT come here. It goes to the ground pin of the board.
> - Do not confuse 100 ohm and 100 kohm. Measure each one first.
> - The wire comes from the network cable. Crimp the clip tabs firmly over the wire insulation so solid wire does not snap when bent.

- [ ] Put both adapters on a small perfboard, about 2 cm apart.
- [ ] Make a line PLUS IN: source of P, one end of 1 kohm, plus of the 100 uF capacitor.
- [ ] Join the gate of P with the other end of 1 kohm.
- [ ] Join the gate of P with the drain of N, too.
- [ ] Make a line MINUS: source of N, minus of the 100 uF capacitor, one end of 100 kohm.
- [ ] Join the other end of 100 kohm with the gate of N.
- [ ] Solder one end of 100 ohm to the gate of N.
- [ ] Break one single pin off the 1x40 strip.
- [ ] Solder it into the board as the pin with the label PULSE.
- [ ] Bring the other end of 100 ohm to the pin PULSE.
- [ ] Cut four pieces of insulated wire, 15 cm long.
- [ ] Push red sleeve onto two of them. These two are for plus.
- [ ] Fit a red 4 mm plug to the first red one.
- [ ] Solder its other end to PLUS IN.
- [ ] Solder a small clip to the second red one.
- [ ] Solder its other end to the drain of P.
- [ ] Write `BOARD +` on a label at this clip.
- [ ] Fit a black 4 mm plug to the third wire.
- [ ] Solder its other end to MINUS.
- [ ] Solder a small clip to the last wire.
- [ ] Solder its other end to the line MINUS.
- [ ] Write `BOARD -` on a label at this clip.

How to do it: [Part with wires or pins through the board](techniques.md#through-hole), [film](films/through-hole.mp4).

**Look**

- [ ] You followed each line of the picture with a finger and ticked it.

<a id="tool-03"></a>

### 3. Measure the interrupter without power

`tool-03` · about 15 min · soldering table

A mistake here would put the wrong voltage on a real board.

These steps must be done and good: [Build the supply interrupter](#tool-02).

<img src="pictures/tool-03.webp" width="700" alt="The interrupter with the two probe points for each of the six measurements., picture 1 of 2">
<img src="pictures/tool-03-2.webp" width="700" alt="The interrupter with the two probe points for each of the six measurements., picture 2 of 2">

- [ ] Set the meter to resistance.
- [ ] Measure PLUS IN against the gate of P.
- [ ] Measure MINUS against the gate of N.
- [ ] Measure PULSE against the gate of N.
- [ ] Measure PLUS IN against MINUS.
- [ ] Wait until the number is steady.
- [ ] Set the meter to diode test.
- [ ] Hold red on BOARD + and black on PLUS IN.
- [ ] Exchange the probes.

How to do it: [Measuring without power](techniques.md#measure), [film](films/measure.mp4).

**Look**

- [ ] PLUS IN to the gate of P: about 1 kohm.
- [ ] MINUS to the gate of N: about 100 kohm.
- [ ] PULSE to the gate of N: about 100 ohm.
- [ ] PLUS IN to MINUS: rises slowly, never near zero.
- [ ] Red on BOARD +: a number. Red on PLUS IN: open.

**If it is not right**

- Any other result: do not use it. Compare it with the picture, line by line.

<a id="tool-04"></a>

### 4. Build the supply lead of the expansion

`tool-04` · about 30 min · soldering table

The expansion has no connector for the supply. The diode blocks a wrong plug, the resistor stands in for the fuse.

<img src="pictures/tool-04.webp" width="700" alt="Red lead: 4 mm plug, 2.2 ohm, 1N5819 with the band towards the clip, clip. Black lead: plug and clip.">

> [!WARNING]
> - Do not leave the resistor out. A long lead without it can push the input to about 17 V when it is switched on (calculated).
> - Never use this lead for the base or for the stack.

- [ ] Take the other 50 cm of the red wire and of the black wire. The first 50 cm are in the host lead.
- [ ] Cut 10 cm off the red one.
- [ ] Push three pieces of sleeve onto the long red piece.
- [ ] Fit a red 4 mm plug to one end of the long red piece.
- [ ] Solder a 2.2 ohm resistor, 0.5 W, to its other end.
- [ ] Solder a diode 1N5819 to the resistor.
- [ ] Turn the band of the diode away from the resistor.
- [ ] Solder the short red piece to the band side.
- [ ] Solder a small clip to the end of the short piece.
- [ ] Slide the sleeve over all bare parts.
- [ ] Fit a black 4 mm plug to one end of the black wire.
- [ ] Solder a small clip to its other end.
- [ ] Write `EXPANSION TEST ONLY` on a label.
- [ ] Stick it on the red wire.

How to do it: [Part with wires or pins through the board](techniques.md#through-hole), [film](films/through-hole.mp4).

**Look**

- [ ] Diode test, red on the plug, black on the clip: a number.
- [ ] The other way round: open.
- [ ] The black wire reads below 1 ohm from plug to clip.
- [ ] No bare metal is left between the plug and the clip.

**If it is not right**

- A number the wrong way: the diode is turned round.

<a id="tool-05"></a>

### 5. Build the two loads and two clip leads

`tool-05` · about 25 min · soldering table

The loads draw about as much current as a running `U1`. Test A is done without and with them. The clip leads are for the last part of Test A.

<img src="pictures/tool-05.webp" width="700" alt="Two resistors with clips, labels 5 V and 3.3 V.">

> [!WARNING]
> - 330 ohm belongs to `TP5`, 680 ohm to `TP6`. Exchanged they are wrong.
> - Crimp the clip tabs over the wire insulation so solid wire does not snap when flexed.

- [ ] Push sleeve onto both wires of a 330 ohm resistor, 0.5 W. Only the ends stay bare.
- [ ] Solder a small clip to each end.
- [ ] Write `5 V` on it.
- [ ] Push sleeve onto both wires of a 680 ohm resistor. Only the ends stay bare.
- [ ] Solder a small clip to each end.
- [ ] Write `3.3 V` on it.
- [ ] Keep a second 330 ohm resistor, 0.5 W, without clips for the checks of the supplies.
- [ ] Cut two pieces of insulated wire, 20 cm long.
- [ ] Solder a small clip to both ends of each piece.

**Look**

- [ ] The first one reads about 330 ohm, the second about 680 ohm.
- [ ] Each clip lead reads below 1 ohm from clip to clip.

<a id="tool-06"></a>

### 6. Prepare the wires of the pulse source

`tool-06` · about 15 min · soldering table

In Test A the bare module makes the exact pulses. It needs only these two wires.

<img src="pictures/tool-06.webp" width="700" alt="Module with the wire GPIO4 on the 7th pin and GND on the 2nd pin of the 5V side, and the divider 10 kohm and 1 kohm.">

> [!WARNING]
> - Pin GPIO4 is the next pin after the stub of the cut pin.
> - No wire goes to the pins 5V and 3V3.

- [ ] Take two jumper wires with a socket on both ends.
- [ ] Write `GPIO4` on the first one. It keeps both sockets.
- [ ] Write `GND` on the second one.
- [ ] Cut the socket off one end of the `GND` wire.
- [ ] Strip this end, 5 mm.
- [ ] Solder a small clip to it.
- [ ] Solder 10 kohm to 1 kohm, end to end. This is the divider for the check of the scope.
- [ ] Write `SCOPE CHECK` on it.

**Look**

- [ ] The divider reads about 11 kohm from end to end.

<a id="tool-07"></a>

### 7. Learn the pulse source

**MODULE** · `tool-07` · about 15 min · soldering table

On the day of Test A there is no time to learn it.

These steps must be done and good: [Try to break the USB rule](06-carrier.md#carrier-36).

<img src="pictures/tool-07.webp" width="700" alt="Module on USB with a paper flag PULSE SOURCE.">

> [!WARNING]
> - The module now has the wrong program for the EEG board. The paper flag stays on until the EEG program is on it again after Test A.
> - Never put it into the carrier like this.

- [ ] Put the module bare on the mat.
- [ ] Way A: double-click `FLASH PULSE SOURCE.bat` in the folder `flash-kit`.
- [ ] Way B: build and flash the pulse source: [Pulse source with ESP-IDF](program-the-module.md#pulse-source-with-esp-idf).
- [ ] Way A: follow the window until it says GOOD.
- [ ] Way A: double-click `PULSE SOURCE WINDOW.bat`.
- [ ] Way B: open the terminal like the same page says.
- [ ] Type `STATUS` and press Enter.
- [ ] Type `REPEAT 20000 3` and press Enter.
- [ ] Read the three lines with SHOT.
- [ ] Way A: type `q` and press Enter.
- [ ] Way B: close the terminal.
- [ ] Way A: check that the EEG supply is off. Type `OFF` if asked.
- [ ] Unplug the cable.
- [ ] Write `PULSE SOURCE` on a paper flag at the module.

How to do it: [Putting a program onto the module](techniques.md#flash), [film](films/flash.mp4).

**Look**

- [ ] `STATUS` answers with a line that starts with `OK`.
- [ ] You see `SHOT` three times.

**If it is not right**

- Nothing answers: close other windows that use the module, open the window again.
- You have no flash kit: take way B.

---

Before: [6. Carrier and cables](06-carrier.md) | [All pages](README.md) | Next: [8a. Base: stages 0 and 1](08a-base-power-section.md)
