# 3. Prepare: tools, safety, module and program

Before: [2. Order the parts](02-parts.md) | [All pages](README.md) | Next: [4. Check the parts and choose the boards](04-check-parts.md)

Nothing is soldered here.

| | |
| --- | --- |
| Steps | 18 |
| Time | 4 h 20 min at the soldering table. Estimated, not measured. Take more time if you need it. |

**Electrodes stay off people and animals.**

<details><summary><b>The 18 steps of this page</b></summary>

1. [Read the five safety rules](#prep-01)
2. [Check that you can use the instruments](#prep-06)
3. [Prepare the table](#prep-02)
4. [Lay out the soldering tools](#prep-03)
5. [Try the multimeter](#prep-07)
6. [Check that every part is ordered](#prep-04)
7. [Get the USB guard printed](#prep-05)
8. [Start the record of your boards](#prep-09)
9. [Look at the ESP32-S3-Zero](#module-01)
10. [Measure the bare module](#module-02)
11. [Put the program on the module](#module-03)
12. [Set up the PC program](#module-04)
13. [Write down the Wi-Fi of the module](#module-05)
14. [Talk to the module over Wi-Fi](#module-06)
15. [Record invented data](#module-07)
16. [Open the window for commands](#module-08)
17. [Practise a test without a board](#module-09)
18. [Practise Test C6, the stop](#module-10)

</details>

<details><summary><b>What lies on the table</b></summary>

| Thing | What for | If you have none |
| --- | --- | --- |
| Insulating mat | It lies under every board. | A dry wooden board with a sheet of paper. Never metal. |
| Bright lamp | You must see every leg. | The light of a phone. |
| Goggles | Cut leads fly into the eyes. | Your own glasses. |
| Soldering iron with a set temperature, fine chisel tip and a thinner tip | All joints. | Nothing. An iron without a set temperature is too hot. |
| Solder wire Chip Quik SMD2SW.015, 60/40, 0.38 mm | All joints. | Another thin 60/40 wire with flux inside. No lead-free wire. |
| Flux gel, no-clean | It makes solder flow. Without it the 64 legs do not work. | Nothing. |
| Solder braid, 1.5 to 2.5 mm | It takes bridges away. | Nothing. |
| Hot air tool with a set temperature | For the oscillator `Y1` and to take off chips. | Borrow one. A hair dryer is too cold, a paint stripper is too hot. |
| Two tweezers, one straight, one bent | They hold the small parts. | One fine pair. |
| Magnifier 10x | You check every joint and read the prints with it. | The camera of a phone, very close. |
| Alcohol (isopropyl), brush and cloth without fluff | It takes the flux away. | Nothing. No petrol, no perfume. |
| Wrist strap against static charge | It protects the chips from sparks. | Touch bare metal of a heater often. That is worse. |
| Small side cutters | They cut wires. | Sharp nail clippers for thin wire. |
| Caliper | It measures lengths and the gap of the stack. | Nothing for the gap. |
| Steel ruler | It lines up the jacks. | Any straight metal edge. |
| Piece of flat glass | You see on it if a board is bent. | A mirror. |
| Open spanner 5.5 mm | For the M3 nuts. | Fingers and flat pliers. |
| Soft foam | It lies under a board that has parts below. | A folded towel without loose threads. |
| Two rubber erasers | You hold one under a socket while you squeeze the boards together. Cut them 5 mm wide. | Folded cardboard of the same height. |
| Heat tape (Kapton) | It holds the ruler at the jacks. It covers plastic when you use hot air near it. | Aluminium foil for the hot air, paper tape for holding. |
| Small vise with plastic jaws, at most 40 mm wide | It holds a board upright for Tests B and D. | A helper with dry hands. A vise is better. |
| Plastic or wooden stick | It moves wires and parts without a short. | A wooden skewer. |
| Red shrink sleeve, 3 mm | It marks plus. | Red tape. |
| Shrink sleeve or insulating sleeve | It covers bare wires. | The empty insulation of a wire. |
| Pen and a fine paint marker | For notes and marks. | Nail polish for the marks. |
| Multimeter with capacitance and 10 Mohm range | For about 400 readings. | Nothing. |
| ESP32-S3-Zero with pins | The controller. In Test A it is the pulse source. | Nothing. No other ESP32 fits. |
| Laptop with Windows | These pages, the program and the recordings. | Nothing. |
| Notebook | Every reading and every surprise goes into it. | Not needed. |
| Four nuts M3 | They hold the spacers. | Nothing. |
| Three jumper wires with a socket on both ends, 20 cm | RUN_OK and the two wires of the pulse source. | A jumper wire and a short pin. |
| EEG supply: bench supply with a current limit, 8 to 9 V, output floats | It feeds the EEG board. | Nothing. No USB charger, no supply without a limit. |
| Host supply: a second output, 8.5 V, limit 500 mA, output floats | It feeds the carrier. | The second output of one supply, if the manual says that the two are isolated. |
| Oscilloscope, two channels, 100 MHz, with peak detect, infinite persistence, two 10:1 probes and holders for them | For Tests A to G. | Nothing for Test A4. Without Test A4 no `U1`. Without holders: a second person. |
| Generator, sine and square wave | Only for the BIAS tests. | Without it you do not do Tests G6, G7 and G9. |
| USB-C cable that carries data | It writes the program onto the module. | Another one. Many cables only charge. |
| Folder `flash-kit` (Way A only, not yet available) | The program for the module, with files to double-click. | Not needed. |
| Sticky labels and paper flags | For wires that look the same. | Paper and tape. |
| PuTTY serial terminal (Way B only, https://www.putty.org/) | Serial terminal for the pulse source in Test A (Way B). | Install before Test A if you use Way B; Way A uses `PULSE SOURCE WINDOW.bat`. |

</details>

## Before the parts arrive

<a id="prep-01"></a>

### 1. Read the five safety rules

`prep-01` · about 5 min · soldering table

A tired person forgets rules. These five protect you and the chip `U1`.

<img src="pictures/prep-01.webp" width="700" alt="The five rules as five simple signs, one line of text under each.">

> [!WARNING]
> - Rule 1: no electrode ever touches a person or an animal. The boards have no isolation from the mains.
> - Rule 2: the power is off and all cables are off when you solder, plug or stack.
> - Rule 3: no power on a board before all its resistance readings are GOOD.
> - Rule 4: a USB cable goes only into the bare module, never while it sits in the carrier.
> - Rule 5: if a reading says STOP, you stop. You do not try "just once".

- [ ] Read the five rules aloud, once.
- [ ] Write rule 1 on a piece of paper.
- [ ] Put the paper where you can see it from your chair.

**Look**

- [ ] You can say all five rules without looking.

<a id="prep-06"></a>

### 2. Check that you can use the instruments

`prep-06` · about 30 min · soldering table

Test A needs instruments that few people own. You should know now if one is missing.

> [!WARNING]
> - The two supply outputs must float. A meter alone cannot prove it. The manual must say it.
> - Two outputs of one supply are fine only if the manual says that they are isolated from each other.

- [ ] Look which instruments you own. For the others find a place where you can use them, for example a makerspace, a club or a university.
- [ ] Check each instrument of the list below.
- [ ] Plan six visits of six hours for Test A. Allow extra visits for repeat tests or a scope without EXT TRIG.
- [ ] Take a photo of the page in the supply manual that says "floating" or "isolated" outputs.

**Look**

- [ ] Two supply outputs, 8 to 9 V, 0.5 A, each with an adjustable current limit.
- [ ] Oscilloscope with two channels, 100 MHz, infinite persistence, peak detect, two 10:1 probes.
- [ ] For a scope with the input "EXT TRIG": a third 10:1 probe, or a BNC cable with two clips at the end. Without this input Test A4 works too, but it takes twice as long.
- [ ] Holders for two probes, or a second person for the second probe.
- [ ] Generator for sine and square wave, only for Test G.
- [ ] Multimeter with capacitance and a 10 Mohm range.
- [ ] A small vise with plastic jaws, at most 40 mm wide.

**If it is not right**

- No scope with these functions: Test A4 cannot be done, and then no `U1` may be soldered. Look for another place that has one.

<a id="prep-02"></a>

### 3. Prepare the table

`prep-02` · about 15 min · soldering table

Small parts disappear on a full table. The solder contains lead, so nothing you eat may be there.

> [!WARNING]
> - Wash your hands with soap after every session, before you eat. The solder is 60/40 tin and lead.
> - Wear glasses or goggles when you cut leads. The ends fly.

- [ ] Clear a table that you do not need for anything else.
- [ ] Lay the insulating mat on it.
- [ ] Put a bright lamp on the side of the hand that does not solder.
- [ ] Open a window a little.
- [ ] Put food and drinks on another table.

**Look**

- [ ] Nothing made of metal lies loose on the mat.

<a id="prep-03"></a>

### 4. Lay out the soldering tools

`prep-03` · about 20 min · soldering table

Every soldering-table tool of this stage is in "What lies on the table" above, and the full tool list is in [parts/tools.csv](parts/tools.csv) on [Order the parts](02-parts.md). A missing one stops you in the middle of a chip.

> [!WARNING]
> - Solder paste is not needed. These pages use solder wire and flux for the crystal, too.

- [ ] Lay every tool of the list beside the mat.
- [ ] Mark each one that you have on your copy or printout.
- [ ] Write down each one that is missing.

**Look**

- [ ] The iron has a fine chisel tip and a second, thinner tip.
- [ ] The braid is 1.5 to 2.5 mm wide.
- [ ] The magnifier shows a 0603 part as big as a fingernail.

**If it is not right**

- Buy or borrow what is missing in [Check that every part is ordered](#prep-04), later on this page.

<a id="prep-07"></a>

### 5. Try the multimeter

`prep-07` · about 10 min · soldering table

You will read this meter about 400 times. You must know what "zero" and "open" look like on yours.

> [!WARNING]
> - Never leave the red lead in the socket for amperes. In that socket the meter is a short circuit.
> - The diode test shows a voltage: a diode the right way round shows a number, the other way round it shows "open". On many meters the beeper and the diode test share one place of the knob, and a key changes between them.

- [ ] Put the black lead into the socket `COM`.
- [ ] Put the red lead into the socket for volts and ohms.
- [ ] Turn the knob to resistance.
- [ ] Hold the two tips together.
- [ ] Write down the number. It is the resistance of the leads.
- [ ] Hold the tips apart.
- [ ] Look how your meter shows "open": `OL`, `1` or `----`.
- [ ] Turn the knob to capacitance.
- [ ] Write down what it shows with the tips apart.
- [ ] Turn the knob to the beeper.
- [ ] Hold the tips together. It beeps: this is a connection.
- [ ] Turn the knob to the diode test.
- [ ] Write down what it shows with the tips apart.

How to do it: [Measuring without power](techniques.md#measure), [film](films/measure.mp4).

**Look**

- [ ] With the tips together it shows less than 1 ohm.
- [ ] You can set four things without looking: resistance, capacitance, beeper, diode test.

**If it is not right**

- More than 1 ohm: clean the tips, or use other leads.
- The number jumps: change the battery.

<a id="prep-04"></a>

### 6. Check that every part is ordered

`prep-04` · about 40 min · soldering table

You need more than the parts on the two boards: carrier, cables, test tools and practice parts. A missing one stops you for days.

> [!WARNING]
> - Easy to forget: eight 4 mm plugs, four red and four black.
> - Easy to forget: four nuts M3 and four washers for the stack.
> - Easy to forget: three jumper wires with a socket on both ends. One is for RUN_OK, two are for the pulse source.
> - Easy to forget: flexible wire in red and black, about 22 AWG, for the host lead and the test lead of the expansion.
> - You do not need solder paste.

- [ ] Open [Order the parts](02-parts.md) (page 2).
- [ ] Make sure everything in the tables of the boards and the carrier is ordered or on hand. Nothing can be built without it.
- [ ] Look which test parts and tools you own or can borrow.
- [ ] Order the rest.
- [ ] Mark off each item you already have on your copy or printout.

**Look**

- [ ] Every required line on page 2 is ordered or on hand.

<a id="prep-05"></a>

### 7. Get the USB guard printed

`prep-05` · about 20 min · soldering table

The guard keeps a module with a USB plug out of the carrier. Without it you may not use the carrier.

<img src="pictures/prep-05.webp" width="700" alt="The printed guard on its flat side, with the height 36 mm.">

- [ ] Take the file [usb_guard.stl](../hardware-a0.8/harness/usb_guard.stl).
- [ ] Print it on a 3D printer, or let somebody print it for you.
- [ ] Use the settings from the next line.
- [ ] Print it flat side down, without supports, in PLA or PETG, with 0.2 mm layers and at least 4 wall lines.

**Look**

- [ ] The printed guard is 36 mm high.

**If it is not right**

- No printer: a print service does it from this file.
- No guard: do not use the carrier. Do not build a guard by hand. A gap of 2 mm more lets a plug in.

<a id="prep-09"></a>

### 8. Start the record of your boards

`prep-09` · about 10 min · soldering table

Every reading must be written down. The file [record/readings.csv](record/readings.csv) and the pages in [record](record/README.md) have a place for each one. The notebook is for everything else.

> [!WARNING]
> - For every test write: date, board, temperature, instruments, supply setting, reading, limit, pass or fail.

- [ ] Take a new notebook.
- [ ] Write the numbers 1 to 5 on five small labels, for the five bare boards.
- [ ] Write on the first page: date, room temperature, the names of your instruments.
- [ ] Write on the second page: BASE.
- [ ] Write on a page further back: EXPANSION.

**Look**

- [ ] The notebook lies on the table, not in a drawer.

## Once your ESP32-S3-Zero arrives

Wait until your ESP32-S3-Zero delivery arrives before starting the steps below.

<a id="module-01"></a>

### 9. Look at the ESP32-S3-Zero

**MODULE** · `module-01` · about 10 min · soldering table

The carrier is made for exactly this module. Another one has other pins.

<img src="pictures/module-01.webp" width="700" alt="The module from above, USB port up, all 18 pins with their names, counted from the USB end.">

> [!WARNING]
> - No USB cable yet.
> - The printed labels sit half a step off. Count the pins from the USB end, do not trust the label alone.

- [ ] Put on the wrist strap.
- [ ] Take the module out of its bag.
- [ ] Read the name on the board.
- [ ] Read the text on the metal lid or on the chip.
- [ ] Hold the module with the USB port away from you.
- [ ] Count the pins in each row.

**Look**

- [ ] The name is ESP32-S3-Zero. The chip is ESP32-S3FH4R2 or N8R8.
- [ ] It is not a C3-Zero and not a C6-Zero.
- [ ] The row that starts with 5V reads: 5V, GND, 3V3, 1, 2, 3, 4, 5, 6.
- [ ] The other row reads: TX, RX, 13, 12, 11, 10, 9, 8, 7.
- [ ] There are two rows of 9 pins, 15.24 mm apart.
- [ ] The pins are 5.8 to 8.6 mm long below the plastic.

**If it is not right**

- Another name or another order of pins: stop. The pin map does not fit. Get the right Waveshare ESP32-S3-Zero before building the carrier.
- No pins at all: go on. Solder two pin strips 1x9 after the step "Solder a pin and cut its tail" in [Practice](05-practice.md), before the carrier.

<a id="module-02"></a>

### 10. Measure the bare module

**MODULE** · `module-02` · about 10 min · soldering table

A module with a short would heat up on the first USB plug.

<img src="pictures/module-02.webp" width="700" alt="The module from below, USB port up, with the pins 5V, GND and 3V3 marked.">

> [!WARNING]
> - With the pins up, the two rows are exchanged. Find 5V first: it is at the USB end.

- [ ] Lay the module on the mat with the pins up.
- [ ] Take reading 1: the metal shell of the USB port against the pin GND.
- [ ] Turn the knob to the beeper.
- [ ] Take reading 2: the pin 5V against the pin GND.
- [ ] Take reading 3: the pin 3V3 against the pin GND.

How to do it: [Measuring without power](techniques.md#measure), [film](films/measure.mp4).

**Readings**

Meter: resistance, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `module-usb-shell` | metal shell of the USB port | pin GND | no lower limit | less than 1 ohm | |

| Check | Do this | It must be so | Yes or no |
| --- | --- | --- | --- |
| `module-5v-gnd` | pin 5V: pin GND | not shorted: the meter does not beep | |
| `module-3v3-gnd` | pin 3V3: pin GND | not shorted: the meter does not beep | |

<details><summary>Where to hold the probes: 3 pictures</summary>

`module-usb-shell`<br><img src="pictures/reading-module-usb-shell.webp" width="460" alt="module-usb-shell: red on metal shell of the USB port, black on pin GND">

`module-5v-gnd`<br><img src="pictures/reading-module-5v-gnd.webp" width="460" alt="module-5v-gnd: red on pin 5V, black on pin GND">

`module-3v3-gnd`<br><img src="pictures/reading-module-3v3-gnd.webp" width="460" alt="module-3v3-gnd: red on pin 3V3, black on pin GND">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `module-usb-shell`: The USB shell is ground.
  - **Too high:** Measure again on clean metal. If it stays: stop and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).
  - **Open:** Measure again on clean metal. If it stays: stop and ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).
- `module-5v-gnd`: No short on 5 V.
  - **No:** Stop. Do not connect USB. This module is not usable.
- `module-3v3-gnd`: No short on 3.3 V.
  - **No:** Stop. Do not connect USB. This module is not usable.

</details>

**If it is not right**

- Any STOP: do not plug this module in. Use another one.

<a id="module-03"></a>

### 11. Put the program on the module

**MODULE** · `module-03` · about 15 min · soldering table

The new module has no program for the EEG board. The PC writes it over USB and compares it.

These steps must be done and good: [Measure the bare module](#module-02).

<img src="pictures/module-03.webp" width="700" alt="Module bare on the mat, one USB-C cable to the laptop, nothing else.">

> [!WARNING]
> - Use a USB-C cable that carries data. Many cables only charge.
> - Do not touch the cable while it writes.
> - The LED on the module stays dark. That is normal.

- [ ] Choose way A (flash kit) or way B (ESP-IDF). Both are on the page [Programs for the module](program-the-module.md).
- [ ] Way A: copy the folder `flash-kit` to a folder with a short path.
- [ ] Way B: build the program first: [EEG program with ESP-IDF](program-the-module.md#eeg-program-with-esp-idf), lines 1 to 3.
- [ ] Check that nothing but USB can touch the module.
- [ ] Way A: double-click `FLASH.bat`.
- [ ] Way B: flash and reset the module using lines 4 to 6 there (do line 7 after the next step sets up the PC program). They replace the next four lines here.
- [ ] Read the window.
- [ ] Plug the USB cable into the module.
- [ ] Press Enter.
- [ ] Wait for the word GOOD.

How to do it: [Putting a program onto the module](techniques.md#flash), [film](films/flash.mp4).

**Look**

- [ ] Way A: the last lines say: `GOOD. The module has the new program and passed its self test.`
- [ ] Way B: `Hash of data verified` and `Done` (you run `HELLO` and `SELFTEST` in the next step).
- [ ] `eeg_board NOT TESTED` is normal. No board is connected.

**If it is not right**

- It does not see the module: hold BOOT, plug the cable in, let BOOT go.
- Still nothing: try another cable, then another USB socket.
- Way A, PROBLEM with a number: do the line WHAT TO DO below it.
- You cannot break the module by stopping. Do the step again.

<a id="module-04"></a>

### 12. Set up the PC program

**MODULE** · `module-04` · about 10 min · soldering table

The doctor asks the module how it is. It is the first thing to use whenever something is odd.

These steps must be done and good: [Put the program on the module](#module-03).

- [ ] Way A: open the folder `flash-kit\first-contact`.
- [ ] Way A: double-click `SETUP.bat`.
- [ ] Way A: wait for `SETUP DONE`.
- [ ] Way B: install the program from the folder `software`: [PC program](program-the-module.md#pc-program).
- [ ] Way A: double-click `1 Doctor over USB.bat`.
- [ ] Way B: run line 7 of [EEG program with ESP-IDF](program-the-module.md#eeg-program-with-esp-idf) (`HELLO` and `SELFTEST`), then type `python -m neuronic_recorder doctor --port COM5`, with the number of your port.

How to do it: [Putting a program onto the module](techniques.md#flash), [film](films/flash.mp4).

**Look**

- [ ] It says `OK: protocol 4, firmware` and a number.
- [ ] It says `OK: no fault is stored.`

**If it is not right**

- Way A, `Python 3.13 was not found`: get it from the Microsoft Store, then run `SETUP.bat` again.
- Way A, `The path of this folder is too long`: move `flash-kit` directly onto the disk, not into a folder of a folder.
- Port is there, no answer: close other programs that use it, then press RESET on the module.

<a id="module-05"></a>

### 13. Write down the Wi-Fi of the module

**MODULE** · `module-05` · about 5 min · soldering table

In the carrier USB is closed. Then Wi-Fi is the only way to the module.

These steps must be done and good: [Set up the PC program](#module-04).

> [!WARNING]
> - Write the password nowhere else: not in a chat, not in a photo.
> - The label must not cover a pin.

- [ ] Way A: double-click `2 Show Wi-Fi name and password.bat`.
- [ ] Way B: type `python -m neuronic_recorder wifi show --port COM5`, with the number of your port.
- [ ] Write the name on a small label.
- [ ] Write the password on the same label.
- [ ] Stick the label under the module.

**Look**

- [ ] The name starts with `Neuronic-` and has four more characters.

<a id="module-06"></a>

### 14. Talk to the module over Wi-Fi

**MODULE** · `module-06` · about 10 min · soldering table

This is how the finished instrument will talk to the laptop.

These steps must be done and good: [Write down the Wi-Fi of the module](#module-05).

> [!WARNING]
> - "No internet" is normal. Do not let Windows change the network.

- [ ] Leave the USB cable in. It gives the power.
- [ ] Way A: double-click `3 Doctor over Wi-Fi.bat`.
- [ ] Open the Wi-Fi list of Windows.
- [ ] Choose the network with the name on your label.
- [ ] Type the password.
- [ ] Way B: type `python -m neuronic_recorder doctor --tcp 192.168.4.1` now, not earlier.
- [ ] Wait for the answer in the window.

**Look**

- [ ] It says OK, like over USB.

**If it is not right**

- Wrong password: the password never has 0, o, 1, i or l. Look at the label again.
- The name is not in the list: press RESET on the module and wait some seconds.

<a id="module-07"></a>

### 15. Record invented data

**MODULE** · `module-07` · about 10 min · soldering table

It tests the way from the module to your disk before any board exists.

These steps must be done and good: [Talk to the module over Wi-Fi](#module-06).

> [!WARNING]
> - These lines are invented by the module. They are not a measurement.

- [ ] Way A: double-click `4 Synthetic recording with live window.bat`.
- [ ] Way B: type `python -m neuronic_recorder live --tcp 192.168.4.1 --synthetic`.
- [ ] Look at the lines for one minute.
- [ ] Close the window.
- [ ] Read the last lines in the black window.

**Look**

- [ ] The window says SYNTHETIC.
- [ ] The black window shows a folder and a verdict without gaps.

**If it is not right**

- Gaps: go closer to the module and repeat it.
- No window: do the step before this one first.

## Practise with the PC program

<a id="module-08"></a>

### 16. Open the window for commands

**MODULE** · `module-08` · about 10 min · soldering table

The tests on the finished board are started from this window. These pages call it "the window for commands".

These steps must be done and good: [Set up the PC program](#module-04).

<img src="pictures/module-08.webp" width="700" alt="Explorer window with the word cmd typed into the address line.">

- [ ] Unplug the USB cable from the module.
- [ ] Way A: open the folder `flash-kit\first-contact\software` in the Explorer.
- [ ] Way B: open the folder `software` of this repository in the Explorer.
- [ ] Click into the address line at the top.
- [ ] Way A: type `cmd` and press Enter.
- [ ] Way B: type `powershell` and press Enter.
- [ ] Way A: type `..\.venv\Scripts\activate.bat` and press Enter.
- [ ] Way B: type `.\.venv\Scripts\Activate.ps1` and press Enter.
- [ ] Type `python -m neuronic_recorder bench` and press Enter.

**Look**

- [ ] The line now begins with `(.venv)`.
- [ ] A list of steps appears. It starts with C3 and ends with G10.

**If it is not right**

- Way A, `activate.bat` is not found: `SETUP.bat` did not finish. Run it again.
- Way B, Windows does not allow the line: write `.\.venv\Scripts\python.exe` instead of `python` in all commands.
- `No module named neuronic_recorder`: you are in the wrong folder. Start at line 2 again.

<a id="module-09"></a>

### 17. Practise a test without a board

`module-09` · about 20 min · soldering table

You see every question once, without stress. In the tests the same questions come with a real board.

These steps must be done and good: [Open the window for commands](#module-08).

> [!WARNING]
> - Do not write any of these numbers into the record of your board.

- [ ] Type `python -m neuronic_recorder simulator --boards 1` in the window for commands.
- [ ] Leave this window open.
- [ ] Open a second window for commands in the same way.
- [ ] Type there: `python -m neuronic_recorder bench C3 --board "practice" --tcp 127.0.0.1`
- [ ] Answer with good numbers: 1.2 for `C24`, 4.5 for `C42`, 45 for the current.
- [ ] Run the same `bench C3` command a second time.
- [ ] This time type a wrong number, for example 5 for `C42`, and look what happens.
- [ ] Click into the first window.
- [ ] Press Ctrl+C there.

**Look**

- [ ] The first run says SIMULATED.
- [ ] The second run with the wrong number says FAIL.
- [ ] The last line names a file `report.md`.

**If it is not right**

- `No connection`: the first window is closed or the simulator does not run.

<a id="module-10"></a>

### 18. Practise Test C6, the stop

`module-10` · about 10 min · soldering table

In Test C6 you hold a probe and a resistor while the program counts. It goes better when you have seen it once.

These steps must be done and good: [Practise a test without a board](#module-09).

<img src="pictures/module-10.webp" width="700" alt="Base, top side, marked: TP8, TP18, TP10">

> [!WARNING]
> - On the real board nothing stops by itself: there you touch `TP8` with the resistor when it says NOW.
> - Do not write any of these numbers into the record of your board.

- [ ] Type `python -m neuronic_recorder simulator --boards 1 --fault stop` in the first window.
- [ ] Type in the second window: `python -m neuronic_recorder bench C6 --board "practice" --tcp 127.0.0.1`
- [ ] Read each question aloud and point at the place on the picture of the base.
- [ ] Answer the two times with 4.
- [ ] Wait when it says NOW. The simulator stops by itself after 8 s.
- [ ] Press Enter when it asks you to take the 100 ohm resistor away.
- [ ] Wait for the second NOW in the same way.
- [ ] Type `yes` when it asks if `TP9` is low now.
- [ ] Press Enter once more to finish the second part.
- [ ] Read the last line.
- [ ] Click into the first window.
- [ ] Press Ctrl+C there.

**Look**

- [ ] The recording says `Ended by fault 1 RUN_OK_FELL`.
- [ ] The last line says `C6: SIMULATED`.

**If it is not right**

- It waits and nothing happens: the first window runs without `--fault stop`.

---

Before: [2. Order the parts](02-parts.md) | [All pages](README.md) | Next: [4. Check the parts and choose the boards](04-check-parts.md)
