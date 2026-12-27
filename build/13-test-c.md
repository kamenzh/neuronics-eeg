# 13. Test C and Test G of the base

Before: [12. Base: U1 and stages 5 and 6](12-base-u1.md) | [All pages](README.md) | Next: [14. Expansion: stages 2 and 3](14-expansion-stages-2-3.md)

Base, carrier and program together for the first time.

| | |
| --- | --- |
| Steps | 30 |
| Time | 2 h 5 min at the soldering table and 7 h at the measuring table. Estimated, not measured. Take more time if you need it. |
| Before this page | [6. Carrier and cables](06-carrier.md), [9c. Expansion: Test A, hooks off and reflash](09c-test-a-expansion.md), [11. Test B of the base](11-test-b.md), [12. Base: U1 and stages 5 and 6](12-base-u1.md) |

> [!CAUTION]
> **Stops on this page:**
> - Docking only with the EEG program on the module. All readings of the ribbon, the carrier and the signals must be GOOD. Step: [Dock the module and measure again](#base-C1-05).
> - No power before all readings of the ribbon and of the carrier are GOOD. Step: [Check the 5 V of the carrier once more](#base-C1-08).
> - No power before all readings of the base and all 131 checks of the harness are GOOD. Step: [Only the EEG supply](#base-C2-01).
> - The first start only after C1 and C2 are GOOD. Step: [The first start of U1](#base-C3-02).

**Electrodes stay off people and animals.** `R155` is a place on the board, `U23.3` is pad 3 of `U23`. The part numbers are in [Order the parts](02-parts.md).

<details><summary><b>The 30 steps of this page</b></summary>

1. [Stand the base on its spacers and measure it cold](#base-C1-01)
2. [Plug in the ribbon](#base-C1-02)
3. [Measure the way of every signal](#base-C1-03)
4. [Measure the resting levels](#base-C1-04)
5. [Dock the module and measure again](#base-C1-05)
6. [Put in the wire that lets the base run alone](#base-C1-06)
7. [Get everything ready for Test C](#base-C1-07)
8. [Check the 5 V of the carrier once more](#base-C1-08)
9. [Connect everything for Test C](#base-C1-09)
10. [Only the EEG supply](#base-C2-01)
11. [Only the host supply](#base-C2-02)
12. [Both supplies](#base-C2-03)
13. [Join the Wi-Fi of the module](#base-C3-01)
14. [The first start of U1](#base-C3-02)
15. [The data line under stress](#base-C4-01)
16. [Twenty starts of the base](#base-C5-01)
17. [Switching off while it runs](#base-C5-02)
18. [Stop while it records](#base-C6-01)
19. [Noise with quiet inputs](#base-G1-01)
20. [Noise with 200 kohm in one lead](#base-G2-01)
21. [Noise with Wi-Fi](#base-G3-01)
22. [Change the dummy source for BIAS](#base-G5-01)
23. [BIAS on, at rest](#base-G5-02)
24. [BIAS answers a step](#base-G6-01)
25. [Change the dummy source for bad contacts](#base-G7-01)
26. [BIAS under stress](#base-G7-02)
27. [BIAS comes back after a push](#base-G8-01)
28. [50 Hz with and without BIAS](#base-G9-01)
29. [Noise with BIAS on](#base-G10-01)
30. [Switch off and store the base](#base-end-01)

</details>

<details><summary><b>What lies on the table</b></summary>

| Thing | What for | If you have none |
| --- | --- | --- |
| Four spacers M3 x 12 mm with a stud | Feet of one board and the distance of the stack. | Nothing: the 12 mm must be right. |
| Four nuts M3 and four washers | They hold the spacers. | Nothing. |
| Insulating mat | It lies under every board. | A dry wooden board with a sheet of paper. Never metal. |
| Multimeter with capacitance and 10 Mohm range | For about 400 readings. | Nothing. |
| Bare wire, about 0.5 mm | Links, hooks and thin wires for socket holes. | A stripped wire of the network cable. |
| ribbon with the plugs `EEG` and `HOST` | made by you in [Close hole 2 of one plug](06-carrier.md#cable-04) | |
| RUN_OK wire | made by you in [Check the ribbon: no neighbours touch](06-carrier.md#cable-03) | |
| the finished carrier with the guard | made by you in [Fit feet and guard](06-carrier.md#carrier-30) | |
| Cable ties | They hold the wires of the carrier. | Strong thread. |
| ESP32-S3-Zero with pins | The controller. In Test A it is the pulse source. | Nothing. No other ESP32 fits. |
| Plastic or wooden stick | It moves wires and parts without a short. | A wooden skewer. |
| Jumper wires with a pin on both ends | One lets the base run alone (`J18`, holes 5 and 8). One is the probe point of the dummy source. | Nothing with thicker pins. |
| Sticky labels and paper flags | For wires that look the same. | Paper and tape. |
| Bags for electronics and stiff boxes | For moving and storing the boards. | The bags of the chips and a lunch box. |
| Laptop with Windows | These pages, the program and the recordings. | Nothing. |
| host lead | made by you in [Solder the host lead](06-carrier.md#carrier-29) | |
| Host supply: a second output, 8.5 V, limit 500 mA, output floats | It feeds the carrier. | The second output of one supply, if the manual says that the two are isolated. |
| Two resistors 330 ohm, 0.5 W | A load for the supplies. | Two 680 ohm in parallel for each one. |
| dummy source | made by you in [Put the parts into the dummy source and close its box](12-base-u1.md#base-C0-02) | |
| Shunt `60900213621` | The main switch, on `SW1`. | The second one. Never a toggle switch. |
| EEG lead with the plug XHP-2 | made by you in [Make the supply lead for the EEG board](06-carrier.md#cable-01) | |
| EEG supply: bench supply with a current limit, 8 to 9 V, output floats | It feeds the EEG board. | Nothing. No USB charger, no supply without a limit. |
| The window for commands on the laptop | made by you in [Open the window for commands](03-prepare.md#module-08) | |
| Notebook | Every reading and every surprise goes into it. | Not needed. |
| Oscilloscope, two channels, 100 MHz, with peak detect, infinite persistence, two 10:1 probes and holders for them | For Tests A to G. | Nothing for Test A4. Without Test A4 no `U1`. Without holders: a second person. |
| bag of test parts: 100 ohm, `PULL`, 1 nF, 100 pF and three of 200 kohm | made by you in [Make three small test parts](12-base-u1.md#base-C0-03) | |
| Generator, sine and square wave | Only for the BIAS tests. | Without it you do not do Tests G6, G7 and G9. |
| USB stick | For scope files and copies. | Not needed. |

</details>

<details><summary><b>If your instruments are in another place: what to pack</b></summary>

For Test C and Test G of the base.

| | |
| --- | --- |
| Boards | base with its wire in `J18`, on its spacers, in its box |
| Made by you | the finished carrier with the guard<br>host lead<br>ribbon with the plugs `EEG` and `HOST`<br>RUN_OK wire<br>dummy source<br>EEG lead with the plug XHP-2<br>The window for commands on the laptop<br>bag of test parts: 100 ohm, `PULL`, 1 nF, 100 pF and three of 200 kohm |
| Take with you | Two resistors 330 ohm, 0.5 W<br>Multimeter with capacitance and 10 Mohm range<br>ESP32-S3-Zero with pins<br>Shunt `60900213621`<br>Laptop with Windows<br>Notebook<br>Bare wire, about 0.5 mm<br>Bags for electronics and stiff boxes<br>USB stick<br>Pen and a fine paint marker<br>Magnifier 10x<br>Insulating mat<br>Wrist strap against static charge<br>Two tweezers, one straight, one bent<br>Soft foam |
| Must be there | Host supply: a second output, 8.5 V, limit 500 mA, output floats<br>EEG supply: bench supply with a current limit, 8 to 9 V, output floats<br>Oscilloscope, two channels, 100 MHz, with peak detect, infinite persistence, two 10:1 probes and holders for them<br>Generator, sine and square wave |
| Also | charger of the laptop<br>manual of the bench supply, page "outputs"<br>something to drink, for another table |

- Pack the ribbon apart from the base. A pull at `J11` breaks it.
- The program needs 5 GB of free disk for Test G3.
- Plan two days: Test C on the first one, Test G on the second one. At the end of the first day do the step "Switch off and store the base". The next morning check the 5 V and connect everything again.

| Plan | Time |
| --- | --- |
| Test C | 3 h 45 min |
| Test G of the base | 2 h 55 min |
| Pack up | 20 min |

</details>

## Test C: base, carrier and firmware

<a id="base-C1-01"></a>

### 1. Stand the base on its spacers and measure it cold

**BASE** · `base-C1-01` · about 20 min · soldering table

A last look before the controller comes.

These steps must be done and good: [Measure the finished base](12-base-u1.md#base-6.3-03).

<img src="pictures/base-C1-01.webp" width="700" alt="Base, top side, marked: J18, TP5, TP6, TP9">

> [!WARNING]
> - The long pins end 3.1 mm above the table. Nothing metallic may lie under the board.

- [ ] Screw the four 12 mm spacers under the base: stud up through the board, washer and nut on top.
- [ ] Stand it on the mat.
- [ ] Make sure that no wire is in `J18` and no lead is connected.
- [ ] Take the five readings.

How to do it: [Measuring without power](techniques.md#measure), [film](films/measure.mp4).

**Readings**

Meter: resistance, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-C1-01` | TP5<br><sub>The same place as base-5.3-01. Compare with that number.</sub> | TP1 | 241 ohm | 251.7 ohm | |
| `base-C1-02` | TP6<br><sub>The same place as base-5.3-02. Compare with that number.</sub> | TP1 | 446.4 ohm | 466.1 ohm | |
| `base-C1-03` | J18.5<br><sub>The same place as base-6.3-04. Compare with that number.</sub> | TP9 | 106.7 kohm | 111.5 kohm | |
| `base-C1-04` | J18.1<br><sub>The same place as base-6.3-08. Compare with that number.</sub> | J18.3 | 42.74 kohm | 44.3 kohm | |
| `base-C1-05` | J18.5<br><sub>The same place as base-6.3-09. Compare with that number.</sub> | J18.8 | 10.29 kohm | 10.75 kohm | |

<details><summary>Where to hold the probes: 5 pictures</summary>

`base-C1-01`<br><img src="pictures/reading-base-C1-01.webp" width="460" alt="base-C1-01: red on TP5, black on TP1">

`base-C1-02`<br><img src="pictures/reading-base-C1-02.webp" width="460" alt="base-C1-02: red on TP6, black on TP1">

`base-C1-03`<br><img src="pictures/reading-base-6.3-04.webp" width="460" alt="base-C1-03: red on J18.5, black on TP9">

`base-C1-04`<br><img src="pictures/reading-base-6.3-08.webp" width="460" alt="base-C1-04: red on J18.1, black on J18.3">

`base-C1-05`<br><img src="pictures/reading-base-6.3-09.webp" width="460" alt="base-C1-05: red on J18.5, black on J18.8">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-C1-01`: No bridge at the U1 supply pins.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. If it stays low, there is a bridge from the 5 V supply (AVDD) to ground. Look at the legs of U1 and the parts beside it with the magnifier. No power before it is gone.
  - **Too high:** A resistor on the 5 V supply (AVDD) is missing, wrong, or has an open joint.
  - **Open:** You are not on the right points, or a joint is open.
- `base-C1-02`: No bridge at the U1 supply pins.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. If it stays low, there is a bridge from the 3.3 V supply (DVDD) to ground. Look at the legs of U1 and the parts beside it with the magnifier. No power before it is gone.
  - **Too high:** A resistor on the 3.3 V supply (DVDD) is missing, wrong, or has an open joint.
  - **Open:** You are not on the right points, or a joint is open.
- `base-C1-03`: Ready return (R106 on the expansion).
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge at the parts named in the line above.
  - **Too high:** A part is missing or wrong, or a joint is bad.
  - **Open:** A joint is open, or a probe does not touch the point.
- `base-C1-04`: VBAT to ground at the stack socket, no bridge.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. If it stays low, there is a bridge from the input supply (VBAT) to ground. Look at the pins of J18 with the magnifier. No power before it is gone.
  - **Too high:** A resistor on the input supply (VBAT) is missing, wrong, or has an open joint.
  - **Open:** You are not on the right points, or a joint is open.
- `base-C1-05`: Wire for the base used alone is not left in.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge at the parts named in the line above.
  - **Too high:** A part is missing or wrong, or a joint is bad.
  - **Open:** A joint is open, or a probe does not touch the point.

</details>

**If it is not right**

- One STOP: no power. Do what the reading says.

<a id="base-C1-02"></a>

### 2. Plug in the ribbon

**BASE** · `base-C1-02` · about 10 min · soldering table

The ribbon is the only connection between controller and board.

These steps must be done and good: [Stand the base on its spacers and measure it cold](#base-C1-01), [Try to break the USB rule](06-carrier.md#carrier-36), [Check the 5 V of the carrier](06-carrier.md#carrier-37).

<img src="pictures/base-C1-02.webp" width="700" alt="Base and carrier joined by the ribbon and by the single wire from TP10 to JH2.">

> [!WARNING]
> - The RUN_OK wire goes to `TP10`, never to `SW1`. `SW1` carries the supply and would destroy the module.
> - No supply is connected.

- [ ] Make sure that the module is out of the carrier.
- [ ] Try to push the plug `EEG` onto `JH1` of the carrier. It must not go on.
- [ ] Push the plug `EEG` onto `J11` of the base.
- [ ] Push the plug `HOST` onto `JH1` of the carrier.
- [ ] Push one end of the RUN_OK wire onto `TP10`.
- [ ] Push the other end onto `JH2`.
- [ ] Tie the RUN_OK wire loosely to the ribbon, 25 mm from each end.

**Readings**

| Check | Do this | It must be so | Yes or no |
| --- | --- | --- | --- |
| `cont-089` | ribbon plug labelled EEG, hole 2 closed: JH1 | does not go on: JH1 has pin 2. Now plug it into J11 | |

<details><summary>If a reading is not good, and what each one shows</summary>

- `cont-089`: The signals arrive at the right point of the base.
  - **No:** The plug goes on JH1: hole 2 is not closed, or you hold the other plug. Close hole 2 of the plug EEG and repeat.

</details>

**If it is not right**

- The plug goes onto `JH1`: the closed hole is the wrong one. Close hole 2.

<a id="base-C1-03"></a>

### 3. Measure the way of every signal

**BASE** · `base-C1-03` · about 25 min · soldering table

A signal on a wrong leg can damage a chip. Now it only costs a repair.

These steps must be done and good: [Plug in the ribbon](#base-C1-02).

<img src="pictures/base-C1-03.webp" width="700" alt="Base, top side, marked: U4, U5, R47, R48, R49, R56, R57, C43, TP10">

> [!WARNING]
> - `R142` is the only point on the underside: its LOWER pad.
> - About 570 ohm at `R47`, `R48` or `R142` means that you are on pad 1. Go to the other pad.
> - Do not skip the line `HOST_3V3`. A break there hides itself later.

- [ ] Hold the red probe on a thin wire in the socket hole that the reading names.
- [ ] Hold the black probe on the point of the base that the reading names.
- [ ] Take the 14 readings.

How to do it: [Measuring without power](techniques.md#measure), [film](films/measure.mp4).

**Readings**

Meter: resistance, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `cont-090` | module socket L2 (GND) | board node TP1.1 | no lower limit | less than 1 ohm | |
| `cont-091` | module socket L7 (GPIO4) | board node U4.2 | 460 ohm | 480 ohm | |
| `cont-092` | module socket L8 (GPIO5) | board node U4.3 | 460 ohm | 480 ohm | |
| `cont-093` | module socket L9 (GPIO6) | board node R47.2 | 460 ohm | 480 ohm | |
| `cont-094` | module socket R9 (GPIO7) | board node R56.1 | 460 ohm | 480 ohm | |
| `cont-095` | module socket R8 (GPIO8) | board node R48.2 | 460 ohm | 480 ohm | |
| `cont-096` | module socket R7 (GPIO9) | board node U5.2 | 460 ohm | 480 ohm | |
| `cont-097` | module socket R6 (GPIO10) | board node U5.3 | 460 ohm | 480 ohm | |
| `cont-098` | module socket R5 (GPIO11) | board node U5.4 | 460 ohm | 480 ohm | |
| `cont-099` | module socket L3 (3V3) | board node C43.1 | no lower limit | less than 1 ohm | |
| `cont-100` | module socket R4 (GPIO12) | board node R49.1 | 460 ohm | 480 ohm | |
| `cont-101` | module socket R3 (GPIO13) | board node R57.1 | 460 ohm | 480 ohm | |
| `cont-102` | module socket L5 (GPIO2) | board node R142.2 | 460 ohm | 480 ohm | |
| `cont-103` | module socket L4 (GPIO1) | board node TP10.1 | 460 ohm | 480 ohm | |

<details><summary>Where to hold the probes: 28 pictures</summary>

`cont-090`<br><img src="pictures/reading-cont-090.webp" width="460" alt="cont-090: red on module socket L2 (GND), black on board node TP1.1">

`cont-090`<br><img src="pictures/reading-cont-090-2.webp" width="460" alt="cont-090: red on module socket L2 (GND), black on board node TP1.1">

`cont-091`<br><img src="pictures/reading-cont-091.webp" width="460" alt="cont-091: red on module socket L7 (GPIO4), black on board node U4.2">

`cont-091`<br><img src="pictures/reading-cont-091-2.webp" width="460" alt="cont-091: red on module socket L7 (GPIO4), black on board node U4.2">

`cont-092`<br><img src="pictures/reading-cont-092.webp" width="460" alt="cont-092: red on module socket L8 (GPIO5), black on board node U4.3">

`cont-092`<br><img src="pictures/reading-cont-092-2.webp" width="460" alt="cont-092: red on module socket L8 (GPIO5), black on board node U4.3">

`cont-093`<br><img src="pictures/reading-cont-093.webp" width="460" alt="cont-093: red on module socket L9 (GPIO6), black on board node R47.2">

`cont-093`<br><img src="pictures/reading-cont-093-2.webp" width="460" alt="cont-093: red on module socket L9 (GPIO6), black on board node R47.2">

`cont-094`<br><img src="pictures/reading-cont-094.webp" width="460" alt="cont-094: red on module socket R9 (GPIO7), black on board node R56.1">

`cont-094`<br><img src="pictures/reading-cont-094-2.webp" width="460" alt="cont-094: red on module socket R9 (GPIO7), black on board node R56.1">

`cont-095`<br><img src="pictures/reading-cont-095.webp" width="460" alt="cont-095: red on module socket R8 (GPIO8), black on board node R48.2">

`cont-095`<br><img src="pictures/reading-cont-095-2.webp" width="460" alt="cont-095: red on module socket R8 (GPIO8), black on board node R48.2">

`cont-096`<br><img src="pictures/reading-cont-096.webp" width="460" alt="cont-096: red on module socket R7 (GPIO9), black on board node U5.2">

`cont-096`<br><img src="pictures/reading-cont-096-2.webp" width="460" alt="cont-096: red on module socket R7 (GPIO9), black on board node U5.2">

`cont-097`<br><img src="pictures/reading-cont-097.webp" width="460" alt="cont-097: red on module socket R6 (GPIO10), black on board node U5.3">

`cont-097`<br><img src="pictures/reading-cont-097-2.webp" width="460" alt="cont-097: red on module socket R6 (GPIO10), black on board node U5.3">

`cont-098`<br><img src="pictures/reading-cont-098.webp" width="460" alt="cont-098: red on module socket R5 (GPIO11), black on board node U5.4">

`cont-098`<br><img src="pictures/reading-cont-098-2.webp" width="460" alt="cont-098: red on module socket R5 (GPIO11), black on board node U5.4">

`cont-099`<br><img src="pictures/reading-cont-099.webp" width="460" alt="cont-099: red on module socket L3 (3V3), black on board node C43.1">

`cont-099`<br><img src="pictures/reading-cont-099-2.webp" width="460" alt="cont-099: red on module socket L3 (3V3), black on board node C43.1">

`cont-100`<br><img src="pictures/reading-cont-100.webp" width="460" alt="cont-100: red on module socket R4 (GPIO12), black on board node R49.1">

`cont-100`<br><img src="pictures/reading-cont-100-2.webp" width="460" alt="cont-100: red on module socket R4 (GPIO12), black on board node R49.1">

`cont-101`<br><img src="pictures/reading-cont-101.webp" width="460" alt="cont-101: red on module socket R3 (GPIO13), black on board node R57.1">

`cont-101`<br><img src="pictures/reading-cont-101-2.webp" width="460" alt="cont-101: red on module socket R3 (GPIO13), black on board node R57.1">

`cont-102`<br><img src="pictures/reading-cont-102.webp" width="460" alt="cont-102: red on module socket L5 (GPIO2), black on board node R142.2">

`cont-102`<br><img src="pictures/reading-cont-102-2.webp" width="460" alt="cont-102: red on module socket L5 (GPIO2), black on board node R142.2">

`cont-103`<br><img src="pictures/reading-cont-103.webp" width="460" alt="cont-103: red on module socket L4 (GPIO1), black on board node TP10.1">

`cont-103`<br><img src="pictures/reading-cont-103-2.webp" width="460" alt="cont-103: red on module socket L4 (GPIO1), black on board node TP10.1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `cont-090`: The signals arrive at the right point of the base.
  - **Too high:** No contact between the socket L2 and the base. Push both plugs in. Then repeat the readings of the ribbon and of the carrier for this line.
  - **Open:** No contact between the socket L2 and the base. Push both plugs in. Then repeat the readings of the ribbon and of the carrier for this line.
- `cont-091`: The signals arrive at the right point of the base.
  - **Too low:** The 470 ohm resistor is bridged by solder or by a wire. Look at both of its ends.
  - **Too high:** A cold joint on the way from the socket L7. If you read about 570 ohm at R47, R48 or R142, you are on pad 1. Go to pad 2.
  - **Open:** A break on the way from the socket L7: a link is missing, a joint is cold, or a plug is not in.
- `cont-092`: The signals arrive at the right point of the base.
  - **Too low:** The 470 ohm resistor is bridged by solder or by a wire. Look at both of its ends.
  - **Too high:** A cold joint on the way from the socket L8. If you read about 570 ohm at R47, R48 or R142, you are on pad 1. Go to pad 2.
  - **Open:** A break on the way from the socket L8: a link is missing, a joint is cold, or a plug is not in.
- `cont-093`: The signals arrive at the right point of the base.
  - **Too low:** The 470 ohm resistor is bridged by solder or by a wire. Look at both of its ends.
  - **Too high:** A cold joint on the way from the socket L9. If you read about 570 ohm at R47, R48 or R142, you are on pad 1. Go to pad 2.
  - **Open:** A break on the way from the socket L9: a link is missing, a joint is cold, or a plug is not in.
- `cont-094`: The signals arrive at the right point of the base.
  - **Too low:** The 470 ohm resistor is bridged by solder or by a wire. Look at both of its ends.
  - **Too high:** A cold joint on the way from the socket R9. If you read about 570 ohm at R47, R48 or R142, you are on pad 1. Go to pad 2.
  - **Open:** A break on the way from the socket R9: a link is missing, a joint is cold, or a plug is not in.
- `cont-095`: The signals arrive at the right point of the base.
  - **Too low:** The 470 ohm resistor is bridged by solder or by a wire. Look at both of its ends.
  - **Too high:** A cold joint on the way from the socket R8. If you read about 570 ohm at R47, R48 or R142, you are on pad 1. Go to pad 2.
  - **Open:** A break on the way from the socket R8: a link is missing, a joint is cold, or a plug is not in.
- `cont-096`: The signals arrive at the right point of the base.
  - **Too low:** The 470 ohm resistor is bridged by solder or by a wire. Look at both of its ends.
  - **Too high:** A cold joint on the way from the socket R7. If you read about 570 ohm at R47, R48 or R142, you are on pad 1. Go to pad 2.
  - **Open:** A break on the way from the socket R7: a link is missing, a joint is cold, or a plug is not in.
- `cont-097`: The signals arrive at the right point of the base.
  - **Too low:** The 470 ohm resistor is bridged by solder or by a wire. Look at both of its ends.
  - **Too high:** A cold joint on the way from the socket R6. If you read about 570 ohm at R47, R48 or R142, you are on pad 1. Go to pad 2.
  - **Open:** A break on the way from the socket R6: a link is missing, a joint is cold, or a plug is not in.
- `cont-098`: The signals arrive at the right point of the base.
  - **Too low:** The 470 ohm resistor is bridged by solder or by a wire. Look at both of its ends.
  - **Too high:** A cold joint on the way from the socket R5. If you read about 570 ohm at R47, R48 or R142, you are on pad 1. Go to pad 2.
  - **Open:** A break on the way from the socket R5: a link is missing, a joint is cold, or a plug is not in.
- `cont-099`: The signals arrive at the right point of the base.
  - **Too high:** No contact between the socket L3 and the base. Push both plugs in. Then repeat the readings of the ribbon and of the carrier for this line.
  - **Open:** No contact between the socket L3 and the base. Push both plugs in. Then repeat the readings of the ribbon and of the carrier for this line.
- `cont-100`: The signals arrive at the right point of the base.
  - **Too low:** The 470 ohm resistor is bridged by solder or by a wire. Look at both of its ends.
  - **Too high:** A cold joint on the way from the socket R4. If you read about 570 ohm at R47, R48 or R142, you are on pad 1. Go to pad 2.
  - **Open:** A break on the way from the socket R4: a link is missing, a joint is cold, or a plug is not in.
- `cont-101`: The signals arrive at the right point of the base.
  - **Too low:** The 470 ohm resistor is bridged by solder or by a wire. Look at both of its ends.
  - **Too high:** A cold joint on the way from the socket R3. If you read about 570 ohm at R47, R48 or R142, you are on pad 1. Go to pad 2.
  - **Open:** A break on the way from the socket R3: a link is missing, a joint is cold, or a plug is not in.
- `cont-102`: The signals arrive at the right point of the base.
  - **Too low:** The 470 ohm resistor is bridged by solder or by a wire. Look at both of its ends.
  - **Too high:** A cold joint on the way from the socket L5. If you read about 570 ohm at R47, R48 or R142, you are on pad 1. Go to pad 2.
  - **Open:** A break on the way from the socket L5: a link is missing, a joint is cold, or a plug is not in.
- `cont-103`: The signals arrive at the right point of the base.
  - **Too low:** The 470 ohm resistor is bridged by solder or by a wire. Look at both of its ends.
  - **Too high:** A cold joint on the way from the socket L4. If you read about 570 ohm at R47, R48 or R142, you are on pad 1. Go to pad 2.
  - **Open:** A break on the way from the socket L4: a link is missing, a joint is cold, or a plug is not in.

</details>

**If it is not right**

- Open: the ribbon is not pushed in fully, or a leg of `U4`, `U5` or `U7` has no solder.
- Repair it, then repeat all readings of this step.

<a id="base-C1-04"></a>

### 4. Measure the resting levels

**BASE** · `base-C1-04` · about 10 min · soldering table

These resistors keep the board switched off while the controller starts.

These steps must be done and good: [Measure the way of every signal](#base-C1-03).

<img src="pictures/base-C1-04.webp" width="700" alt="Base, top side, marked: R49, R56, R57, R124, TP1">

> [!WARNING]
> - The red probe goes to the socket, the black one to the point that the reading names.

- [ ] Take the five readings.
- [ ] Wait at the last one until the number is steady.

How to do it: [Measuring without power](techniques.md#measure), [film](films/measure.mp4).

**Readings**

Meter: resistance, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `cont-104` | module socket R4 (GPIO12) | board GND (TP1) | 10.3 kohm | 10.7 kohm | |
| `cont-105` | module socket L4 (GPIO1) | board GND (TP1) | 98 kohm | 103 kohm | |
| `cont-106` | module socket R9 (GPIO7) | module socket L3 (3V3) | 98 kohm | 103 kohm | |
| `cont-107` | module socket R3 (GPIO13) | module socket L3 (3V3) | 98 kohm | 103 kohm | |
| `cont-108` | module socket L3 (3V3) | board GND (TP1) | more than 100 kohm | open (OL) | |

<details><summary>Where to hold the probes: 6 pictures</summary>

`cont-104`<br><img src="pictures/reading-cont-100.webp" width="460" alt="cont-104: red on module socket R4 (GPIO12), black on board GND (TP1)">

`cont-104`, `cont-105`, `cont-108`<br><img src="pictures/reading-cont-104-2.webp" width="460" alt="cont-104, cont-105, cont-108: red on module socket R4 (GPIO12), black on board GND (TP1)">

`cont-105`<br><img src="pictures/reading-cont-103.webp" width="460" alt="cont-105: red on module socket L4 (GPIO1), black on board GND (TP1)">

`cont-106`<br><img src="pictures/reading-cont-106.webp" width="460" alt="cont-106: red on module socket R9 (GPIO7), black on module socket L3 (3V3)">

`cont-107`<br><img src="pictures/reading-cont-107.webp" width="460" alt="cont-107: red on module socket R3 (GPIO13), black on module socket L3 (3V3)">

`cont-108`<br><img src="pictures/reading-cont-099.webp" width="460" alt="cont-108: red on module socket L3 (3V3), black on board GND (TP1)">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `cont-104`, `cont-105`, `cont-106`, `cont-107`: The signals arrive at the right point of the base.
  - **Too low:** A bridge beside this line, or the wrong part.
  - **Too high:** A bad joint, or the wrong part.
  - **Open:** A joint or a wire is open.
- `cont-108`: The signals arrive at the right point of the base.
  - **Too low:** A short on the 3.3 V line of the controller. Look at the carrier, then at C43 on the base.

</details>

**If it is not right**

- One STOP: the resistor in the name of the reading is wrong or has a bad joint.

<a id="base-C1-05"></a>

### 5. Dock the module and measure again

**BASE** · `base-C1-05` · about 25 min · soldering table

The same way once more, now with the real module.

> [!CAUTION]
> **Stop. First this:** Docking only with the EEG program on the module. All readings of the ribbon, the carrier and the signals must be GOOD.
>
> These steps must be done and good: [Measure the resting levels](#base-C1-04), [Put the EEG program back on the module](09c-test-a-expansion.md#test-a-08).

<img src="pictures/base-C1-05.webp" width="700" alt="Module in the guard from above, pad names on both sides.">

> [!WARNING]
> - Never dock a module with a USB cable in it.
> - Never connect anything to TX or RX while the module is docked.
> - Hold the probe on the pad of the module from above. Do not slip to the next pad.

- [ ] Make sure that no supply and no USB cable is connected.
- [ ] Hold the module with the USB port to the closed front wall.
- [ ] Lower it straight into the guard.
- [ ] Push it home with two fingers in the notches.
- [ ] Take the 15 readings from the module pads.

How to do it: [Measuring without power](techniques.md#measure), [film](films/measure.mp4).

**Readings**

Meter: resistance, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `cont-109` | metal shell of the USB port | board GND (TP1) | no lower limit | less than 1 ohm | |
| `cont-110` | module pad 3V3 | board node C43.1 | no lower limit | less than 1 ohm | |
| `cont-111` | module pad 5V | cathode of DH2 (band) | no lower limit | less than 1 ohm | |
| `cont-112` | module pad GPIO4 | board node U4.2 | 460 ohm | 480 ohm | |
| `cont-113` | module pad GPIO5 | board node U4.3 | 460 ohm | 480 ohm | |
| `cont-114` | module pad GPIO6 | board node R47.2 | 460 ohm | 480 ohm | |
| `cont-115` | module pad GPIO7 | board node R56.1 | 460 ohm | 480 ohm | |
| `cont-116` | module pad GPIO8 | board node R48.2 | 460 ohm | 480 ohm | |
| `cont-117` | module pad GPIO9 | board node U5.2 | 460 ohm | 480 ohm | |
| `cont-118` | module pad GPIO10 | board node U5.3 | 460 ohm | 480 ohm | |
| `cont-119` | module pad GPIO11 | board node U5.4 | 460 ohm | 480 ohm | |
| `cont-120` | module pad GPIO12 | board node R49.1 | 460 ohm | 480 ohm | |
| `cont-121` | module pad GPIO13 | board node R57.1 | 460 ohm | 480 ohm | |
| `cont-122` | module pad GPIO2 | board node R142.2 | 460 ohm | 480 ohm | |
| `cont-123` | module pad GPIO1 | board node TP10.1 | 460 ohm | 480 ohm | |

<details><summary>Where to hold the probes: 30 pictures</summary>

`cont-109`<br><img src="pictures/reading-cont-109.webp" width="460" alt="cont-109: red on metal shell of the USB port, black on board GND (TP1)">

`cont-109`<br><img src="pictures/reading-cont-104-2.webp" width="460" alt="cont-109: red on metal shell of the USB port, black on board GND (TP1)">

`cont-110`<br><img src="pictures/reading-cont-110.webp" width="460" alt="cont-110: red on module pad 3V3, black on board node C43.1">

`cont-110`<br><img src="pictures/reading-cont-099-2.webp" width="460" alt="cont-110: red on module pad 3V3, black on board node C43.1">

`cont-111`<br><img src="pictures/reading-cont-111.webp" width="460" alt="cont-111: red on module pad 5V, black on cathode of DH2 (band)">

`cont-111`<br><img src="pictures/reading-cont-111-2.webp" width="460" alt="cont-111: red on module pad 5V, black on cathode of DH2 (band)">

`cont-112`<br><img src="pictures/reading-cont-112.webp" width="460" alt="cont-112: red on module pad GPIO4, black on board node U4.2">

`cont-112`<br><img src="pictures/reading-cont-091-2.webp" width="460" alt="cont-112: red on module pad GPIO4, black on board node U4.2">

`cont-113`<br><img src="pictures/reading-cont-113.webp" width="460" alt="cont-113: red on module pad GPIO5, black on board node U4.3">

`cont-113`<br><img src="pictures/reading-cont-092-2.webp" width="460" alt="cont-113: red on module pad GPIO5, black on board node U4.3">

`cont-114`<br><img src="pictures/reading-cont-114.webp" width="460" alt="cont-114: red on module pad GPIO6, black on board node R47.2">

`cont-114`<br><img src="pictures/reading-cont-093-2.webp" width="460" alt="cont-114: red on module pad GPIO6, black on board node R47.2">

`cont-115`<br><img src="pictures/reading-cont-115.webp" width="460" alt="cont-115: red on module pad GPIO7, black on board node R56.1">

`cont-115`<br><img src="pictures/reading-cont-094-2.webp" width="460" alt="cont-115: red on module pad GPIO7, black on board node R56.1">

`cont-116`<br><img src="pictures/reading-cont-116.webp" width="460" alt="cont-116: red on module pad GPIO8, black on board node R48.2">

`cont-116`<br><img src="pictures/reading-cont-095-2.webp" width="460" alt="cont-116: red on module pad GPIO8, black on board node R48.2">

`cont-117`<br><img src="pictures/reading-cont-117.webp" width="460" alt="cont-117: red on module pad GPIO9, black on board node U5.2">

`cont-117`<br><img src="pictures/reading-cont-096-2.webp" width="460" alt="cont-117: red on module pad GPIO9, black on board node U5.2">

`cont-118`<br><img src="pictures/reading-cont-118.webp" width="460" alt="cont-118: red on module pad GPIO10, black on board node U5.3">

`cont-118`<br><img src="pictures/reading-cont-097-2.webp" width="460" alt="cont-118: red on module pad GPIO10, black on board node U5.3">

`cont-119`<br><img src="pictures/reading-cont-119.webp" width="460" alt="cont-119: red on module pad GPIO11, black on board node U5.4">

`cont-119`<br><img src="pictures/reading-cont-098-2.webp" width="460" alt="cont-119: red on module pad GPIO11, black on board node U5.4">

`cont-120`<br><img src="pictures/reading-cont-120.webp" width="460" alt="cont-120: red on module pad GPIO12, black on board node R49.1">

`cont-120`<br><img src="pictures/reading-cont-100-2.webp" width="460" alt="cont-120: red on module pad GPIO12, black on board node R49.1">

`cont-121`<br><img src="pictures/reading-cont-121.webp" width="460" alt="cont-121: red on module pad GPIO13, black on board node R57.1">

`cont-121`<br><img src="pictures/reading-cont-101-2.webp" width="460" alt="cont-121: red on module pad GPIO13, black on board node R57.1">

`cont-122`<br><img src="pictures/reading-cont-122.webp" width="460" alt="cont-122: red on module pad GPIO2, black on board node R142.2">

`cont-122`<br><img src="pictures/reading-cont-102-2.webp" width="460" alt="cont-122: red on module pad GPIO2, black on board node R142.2">

`cont-123`<br><img src="pictures/reading-cont-123.webp" width="460" alt="cont-123: red on module pad GPIO1, black on board node TP10.1">

`cont-123`<br><img src="pictures/reading-cont-103-2.webp" width="460" alt="cont-123: red on module pad GPIO1, black on board node TP10.1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `cont-109`, `cont-110`, `cont-111`: The signals arrive with the module in its place.
  - **Too high:** No contact between the module and its socket. Push the module down. Look for a bent pin.
  - **Open:** No contact between the module and its socket. Push the module down. Look for a bent pin.
- `cont-112`, `cont-113`, `cont-114`, `cont-115`, `cont-116`, `cont-117`, `cont-118`, `cont-119`, `cont-120`, `cont-121`, `cont-122`, `cont-123`: The signals arrive with the module in its place.
  - **Too low:** The 470 ohm resistor is bridged by solder or by a wire. Look at both of its ends.
  - **Too high:** A cold joint on the way from this line. If you read about 570 ohm at R47, R48 or R142, you are on pad 1. Go to pad 2.
  - **Open:** A break on the way from this line: a link is missing, a joint is cold, or a plug is not in.

</details>

**If it is not right**

- Open: the pin of the module has no contact in its socket.

<a id="base-C1-06"></a>

### 6. Put in the wire that lets the base run alone

**BASE** · `base-C1-06` · about 15 min · soldering table

The base starts only if it sees an expansion, or this wire in its place.

These steps must be done and good: [Dock the module and measure again](#base-C1-05).

<img src="pictures/base-C1-06.webp" width="700" alt="Base, top side, marked: J18">

> [!WARNING]
> - Holes 1 and 2 carry the 8 to 9 V supply.
> - Seen from below the row is mirrored: hole 1 is at the RIGHT end.
> - Upper row, third hole. Lower row, fourth hole.

- [ ] Take the jumper wire with a pin at each end.
- [ ] Find hole 1 of `J18`: left end, upper row.
- [ ] Count the upper row: 1, 3, 5.
- [ ] Push one end into hole 5.
- [ ] Count the lower row: 2, 4, 6, 8.
- [ ] Push the other end into hole 8.
- [ ] Compare it with the picture.
- [ ] Turn the board over carefully, or look from below.
- [ ] Take the first three readings at the long pins of `J18`.
- [ ] Take the fourth reading on the top side, at `SW1` pin 2 and `TP1`.
- [ ] Tie a red paper flag to the wire: OUT BEFORE STACKING.

How to do it: [The wire in J18 that lets the base run alone](techniques.md#wire-j18), [film](films/wire-j18.mp4).

**Readings**

Meter: resistance, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-wire-01` | J18.5 | J18.8 | no lower limit | less than 1 ohm | |
| `base-wire-02` | J18.1 | J18.5 | 43.94 kohm | 45.55 kohm | |
| `base-wire-03` | J18.1 | J18.8 | 43.94 kohm | 45.55 kohm | |
| `base-wire-04` | SW1.2 | TP1 | 42.74 kohm | 44.3 kohm | |

<details><summary>Where to hold the probes: 5 pictures</summary>

`base-wire-01`<br><img src="pictures/reading-base-6.3-09.webp" width="460" alt="base-wire-01: red on J18.5, black on J18.8">

`base-wire-02`<br><img src="pictures/reading-base-wire-02.webp" width="460" alt="base-wire-02: red on J18.1, black on J18.5">

`base-wire-03`<br><img src="pictures/reading-base-wire-03.webp" width="460" alt="base-wire-03: red on J18.1, black on J18.8">

`base-wire-04`<br><img src="pictures/reading-base-wire-04.webp" width="460" alt="base-wire-04: red on SW1.2, black on TP1">

`base-wire-04`<br><img src="pictures/reading-base-wire-04-2.webp" width="460" alt="base-wire-04: red on SW1.2, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-wire-01`: The J18.5 to J18.8 wire is in the right holes.
  - **Too high:** The wire is not in holes 5 and 8, or it has no contact. Take it out and count again.
  - **Open:** The wire is not in holes 5 and 8, or it has no contact. Take it out and count again.
- `base-wire-02`, `base-wire-03`: The wire does not touch VBAT.
  - **Too low:** Danger: the wire touches the supply. Take it out. Count the holes again. Do not power the board.
  - **Too high:** A joint of J18 is open, or you measure at the wrong pin.
  - **Open:** You measure at the wrong pin, or a joint of J18 is open.
- `base-wire-04`: The wire does not short VBAT.
  - **Too low:** Danger: the wire touches the supply. Take it out. Count the holes again. Do not power the board.
  - **Too high:** A joint of J18 is open, or you measure at the wrong pin.
  - **Open:** You measure at the wrong pin, or a joint of J18 is open.

</details>

**If it is not right**

- STOP: take the wire out. Count again. No power.

<a id="base-C1-07"></a>

### 7. Get everything ready for Test C

**BASE** · `base-C1-07` · about 20 min · soldering table

If you carry them to another place, base, carrier and cables travel apart. A lever on `J11` breaks it.

These steps must be done and good: [Put in the wire that lets the base run alone](#base-C1-06), [Put the parts into the dummy source and close its box](12-base-u1.md#base-C0-02), [Make three small test parts](12-base-u1.md#base-C0-03).

- [ ] Take the module out of the carrier.
- [ ] Unplug the ribbon at `J11` of the base.
- [ ] Unplug the ribbon at `JH1` of the carrier.
- [ ] Unplug the RUN_OK wire at `TP10` of the base.
- [ ] Unplug the RUN_OK wire at `JH2` of the carrier.
- [ ] Leave the wire in `J18`.
- [ ] Open the lists "What lies on the table" and "If your instruments are in another place" at the top of this page.
- [ ] Mark each thing off on your copy or printout.

**Look**

- [ ] Every item on the list is ready.

<a id="base-C1-08"></a>

### 8. Check the 5 V of the carrier once more

**CARRIER** · `base-C1-08` · about 10 min · measuring table

The carrier was moved and handled since its last check. A moment now protects the module.

> [!CAUTION]
> **Stop. First this:** No power before all readings of the ribbon and of the carrier are GOOD.
>
> These steps must be done and good: [Get everything ready for Test C](#base-C1-07), [Set up the measuring table](09a-test-a-setup.md#test-a-02), [Measure that the supplies float](09a-test-a-setup.md#test-a-03).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA. **Off:** HOST.

<img src="pictures/base-C1-08.webp" width="700" alt="Carrier without module, resistor in L1 and L2.">

> [!WARNING]
> - The resistor gets warm.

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
| `C1-host-5v` | socket L1 | socket L2 | 4.75 V | 5.25 V | |

<details><summary>Where to hold the probes: 1 picture</summary>

`C1-host-5v`<br><img src="pictures/reading-cont-087.webp" width="460" alt="C1-host-5v: red on socket L1, black on socket L2">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `C1-host-5v`: The carrier still makes 5 V.
  - **Too low:** Host supply off. Is the supply at 8.5 V? Then repeat the four steps "Measure the carrier" of the page [Carrier and cables](06-carrier.md).
  - **Too high:** Host supply off at once. Never put the module in. Look at UH1.
  - **Open:** Host supply off. Is the supply at 8.5 V? Then repeat the four steps "Measure the carrier" of the page [Carrier and cables](06-carrier.md).

</details>

**If it is not right**

- STOP: do not dock the module. Repeat the four steps "Measure the carrier".

<a id="base-C1-09"></a>

### 9. Connect everything for Test C

**BASE** · `base-C1-09` · about 25 min · measuring table

This is the table for all tests of today.

These steps must be done and good: [Check the 5 V of the carrier once more](#base-C1-08), [Set up the measuring table](09a-test-a-setup.md#test-a-02), [Measure that the supplies float](09a-test-a-setup.md#test-a-03).

> [!IMPORTANT]
> **Resistor only.** Check the separate EEG output at 8.5 V, limit 100 mA. Keep the board disconnected for this check. Switch off and verify below 0.1 V before wiring.

<img src="pictures/base-C1-09.webp" width="700" alt="The complete table for Test C: base on spacers with the wire in J18, carrier with docked module, ribbon, RUN_OK wire, dummy source, both supplies.">

> [!WARNING]
> - Do not join the two minus terminals. Do not join one of them to earth.
> - USB stays unplugged as long as the module is docked.
> - The generator is not connected.
> - `U1` is on the board now: no interrupter and no plug that you pull under power. A supply goes off only at its switch, or where a test asks for it.

- [ ] Make sure that both supplies are off.
- [ ] Dock the module.
- [ ] Plug in the ribbon: `EEG` at `J11`, `HOST` at `JH1`.
- [ ] Plug the RUN_OK wire onto `TP10` and `JH2`.
- [ ] Push the plugs of the dummy source into `J1` to `J6`, `J9` and `J10`.
- [ ] Clip its `TP1` wire to `TP1`.
- [ ] Clip its `TP5` wire to `TP5`.
- [ ] Look: is the wire in holes 5 and 8 of `J18`?
- [ ] Push the shunt onto `SW1`.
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
- [ ] Push the EEG lead into `J12`.
- [ ] Plug its red plug into EEG plus and its black plug into EEG minus.
- [ ] Check the host supply. It must still be off, 8.5 V, limit 500 mA.
- [ ] Connect the host lead to the carrier and host output, red to plus and black to minus.
- [ ] Leave both outputs off.

**Look**

- [ ] No USB cable is on the table.
- [ ] You went from plug to plug with a finger and compared it with the picture.

<a id="base-C2-01"></a>

### 10. Only the EEG supply

**BASE** · `base-C2-01` · about 10 min · measuring table

A board without a controller must stay in a safe state.

> [!CAUTION]
> **Stop. First this:** No power before all readings of the base and all 131 checks of the harness are GOOD.
>
> These steps must be done and good: [Connect everything for Test C](#base-C1-09), [Take the bridge off R107](11-test-b.md#base-B7-01), [Measure stage 5](12-base-u1.md#base-5.3-03), [Measure the finished base](12-base-u1.md#base-6.3-03).

> [!IMPORTANT]
> **Power on:** EEG 8.5 V, limit 100 mA. **Off:** EEG.

<img src="pictures/base-C2-01.webp" width="700" alt="Base, top side, marked: TP5, TP6, TP8, TP9, TP10">

> [!WARNING]
> - This is the first power after `U1`. Hand on the switch. At the limit for one second: off.
> - Never touch `VBAT` with a probe now: `SW1` pin 2 and holes 1 and 2 of `J18`.

- [ ] Leave the host supply off.
- [ ] Switch the EEG supply on.
- [ ] Take the five readings, `TP5` and `TP6` first.
- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.

**Readings**

Meter: voltage, DC.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-C2-tp5` | TP5 | TP1 | 4.890 V | 5.110 V | |
| `base-C2-tp6` | TP6 | TP1 | 3.224 V | 3.376 V | |

| Check | Do this | It must be so | Yes or no |
| --- | --- | --- | --- |
| `base-C2-tp8` | TP8: TP1 | high, near 3.3 V | |
| `base-C2-tp9` | TP9: TP1 | high, near 3.3 V | |
| `base-C2-tp10` | TP10: TP1 | low, near 0 V | |

<details><summary>Where to hold the probes: 5 pictures</summary>

`base-C2-tp5`<br><img src="pictures/reading-base-C1-01.webp" width="460" alt="base-C2-tp5: red on TP5, black on TP1">

`base-C2-tp6`<br><img src="pictures/reading-base-C1-02.webp" width="460" alt="base-C2-tp6: red on TP6, black on TP1">

`base-C2-tp8`<br><img src="pictures/reading-base-C2-tp8.webp" width="460" alt="base-C2-tp8: red on TP8, black on TP1">

`base-C2-tp9`<br><img src="pictures/reading-base-C2-tp9.webp" width="460" alt="base-C2-tp9: red on TP9, black on TP1">

`base-C2-tp10`<br><img src="pictures/reading-base-C2-tp10.webp" width="460" alt="base-C2-tp10: red on TP10, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-C2-tp5`: EEG on, host off: the 5 V supply is right with U1 on the board.
  - **Too low:** Stop. EEG supply off. Write the reading down. Find the cause before you go on. Look at U1 and U2 for a bridge.
  - **Too high:** Stop. EEG supply off. Write the reading down. Find the cause before you go on. Look at U2.
- `base-C2-tp6`: EEG on, host off: the 3.3 V supply is right with U1 on the board.
  - **Too low:** Stop. EEG supply off. Write the reading down. Find the cause before you go on. Look at U1 and U3 for a bridge.
  - **Too high:** Stop. EEG supply off. Write the reading down. Find the cause before you go on. Nothing on the board watches a 3.3 V that is too high. Look at U3.
- `base-C2-tp8`: EEG on, host off: the supplies are good.
  - **No:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.
- `base-C2-tp9`: EEG on, host off: the base may run.
  - **No:** Stop. EEG supply off. Write the reading down. Find the cause before you go on. Is the wire in J18 holes 5 and 8?
- `base-C2-tp10`: EEG on, host off: the board does not say ready.
  - **No:** Stop. EEG supply off. Write the reading down. Find the cause before you go on. Look for a short at TP10.

</details>

**If it is not right**

- At the limit: off. Repeat the readings 5.3. A bridge at `U1`?
- `TP9` low: the wire in `J18` has no contact.

<a id="base-C2-02"></a>

### 11. Only the host supply

**BASE** · `base-C2-02` · about 10 min · measuring table

The controller must not feed the board backwards through its signals.

These steps must be done and good: [Only the EEG supply](#base-C2-01).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA. **Off:** HOST.

<img src="pictures/base-C2-02.webp" width="700" alt="Base, top side, marked: TP5, TP6, TP10">

> [!WARNING]
> - The module starts now. It keeps all its outputs safe until you type a command.

- [ ] Leave the EEG supply off.
- [ ] Switch the host supply on.
- [ ] Take the three readings.
- [ ] Switch the host supply off.

**Readings**

Meter: voltage, DC.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-C2-host-tp5` | TP5 | TP1 | no lower limit | less than 0.3 V | |
| `base-C2-host-tp6` | TP6 | TP1 | no lower limit | less than 0.3 V | |

| Check | Do this | It must be so | Yes or no |
| --- | --- | --- | --- |
| `base-C2-host-tp10` | TP10: TP1 | low, near 0 V | |

<details><summary>Where to hold the probes: 3 pictures</summary>

`base-C2-host-tp5`<br><img src="pictures/reading-base-C1-01.webp" width="460" alt="base-C2-host-tp5: red on TP5, black on TP1">

`base-C2-host-tp6`<br><img src="pictures/reading-base-C1-02.webp" width="460" alt="base-C2-host-tp6: red on TP6, black on TP1">

`base-C2-host-tp10`<br><img src="pictures/reading-base-C2-tp10.webp" width="460" alt="base-C2-host-tp10: red on TP10, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-C2-host-tp5`, `base-C2-host-tp6`: Host on, EEG off: no current flows back.
  - **Too high:** Stop. HOST supply off. Write the reading down. Find the cause before you go on.
- `base-C2-host-tp10`: Host on, EEG off: the board does not say ready.
  - **No:** Stop. HOST supply off. Write the reading down. Find the cause before you go on. Look for a short at TP10.

</details>

**If it is not right**

- More than 0.3 V: current flows through `U4`, `U5` or `U7`. Switch off. Look at their legs.

<a id="base-C2-03"></a>

### 12. Both supplies

**BASE** · `base-C2-03` · about 5 min · measuring table

This is the normal state before a recording.

These steps must be done and good: [Only the host supply](#base-C2-02).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 100 mA. **Off:** EEG, then HOST.

<img src="pictures/base-C2-03.webp" width="700" alt="Base, top side, marked: TP10">

> [!WARNING]
> - Host first, EEG second. Off in the opposite order.

- [ ] Switch the host supply on.
- [ ] Switch the EEG supply on.
- [ ] Take the two readings.
- [ ] Leave both on for the next step.

**Readings**

Read the current.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-C2-both-current` | ammeter of the EEG supply |  | about 39 mA |  | |

| Check | Do this | It must be so | Yes or no |
| --- | --- | --- | --- |
| `base-C2-both-tp10` | TP10: TP1 | low, near 0 V | |

<details><summary>Where to hold the probes: 1 picture</summary>

`base-C2-both-tp10`<br><img src="pictures/reading-base-C2-tp10.webp" width="460" alt="base-C2-both-tp10: red on TP10, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-C2-both-tp10`: Both on: TP10 stays low until the program starts the board.
  - **No:** Stop. EEG supply off, then the host supply off. Write the reading down. Find the cause before you go on. Look for a short at TP10.
- `base-C2-both-current`: Nothing draws too much.
  - **Too high:** EEG supply off if it stays at the limit.

</details>

**If it is not right**

- `TP10` high: stop, the controller must not have started the board yet.

<a id="base-C3-01"></a>

### 13. Join the Wi-Fi of the module

**BASE** · `base-C3-01` · about 10 min · measuring table

From now on the laptop talks only over Wi-Fi.

These steps must be done and good: [Both supplies](#base-C2-03).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 100 mA. **Off:** EEG, then HOST.

> [!WARNING]
> - No USB cable, also not for charging the module.
> - "No internet" is normal.

- [ ] Join the network with the name on the label.
- [ ] Open the window for commands.
- [ ] Type `python -m neuronic_recorder doctor --tcp 192.168.4.1`.
- [ ] Read the answer.

**Look**

- [ ] It says OK for the connection and shows no stored fault.

**If it is not right**

- No answer: is the host supply on? Is the laptop in the right network?

<a id="base-C3-02"></a>

### 14. The first start of U1

**BASE** · `base-C3-02` · about 20 min · measuring table

Now the expensive chip works for the first time.

> [!CAUTION]
> **Stop. First this:** The first start only after C1 and C2 are GOOD.
>
> These steps must be done and good: [Join the Wi-Fi of the module](#base-C3-01).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 100 mA. **Off:** EEG, then HOST.

<img src="pictures/base-C3-02.webp" width="700" alt="Base, top side, marked: C24, C42">

> [!WARNING]
> - Touch `C24` and `C42` with the tip only. Do not slip.
> - Do not solder wires there.
> - Any fault or anything warm: EEG supply off first, then the host supply.

- [ ] Use your board or stack label in place of the example.
- [ ] Keep the same label for this set of boards.
- [ ] A new day starts a new visit. If the tools or settings changed today, add `--new-visit` once to the first command.
- [ ] Put the meter on `C24`, the plus end.
- [ ] Type `python -m neuronic_recorder bench C3 --board "base 1"`.
- [ ] Read what it wants connected.
- [ ] Compare it with the table.
- [ ] Answer its questions one after the other.
- [ ] Check the name of the board and the room and tool settings in the report.
- [ ] Read the last line.

**Look**

- [ ] The last line says `PASS`.
- [ ] `C24` is above 1.1 V after 10 s.
- [ ] `C42`, left pad, is 4.455 to 4.545 V.
- [ ] The chip answers with the right number, the slot code is 01.
- [ ] The EEG supply gives at most 53 mA.
- [ ] The first sample comes after 16.0 ms, then one every 4 ms.

**If it is not right**

- Wrong number or no answer: supplies off. Look at the legs of `U1` and at the ribbon.
- `RUN_OK_TIMEOUT`: the wire in `J18`, the RUN_OK wire, or the EEG supply.
- `FAIL`: write it down, find the cause, then start the whole step again. The page [When something is wrong](when-something-is-wrong.md) helps.
- `NOT DONE`: stop and check the report. Repeat the command only after a safe restart. Add `--again` to repeat all parts.
- `INVALID`: stop. Find the cause before you repeat the step. If the program cannot show that the board is off, stop and check the supplies.

<a id="base-C4-01"></a>

### 15. The data line under stress

**BASE** · `base-C4-01` · about 30 min · measuring table

One wrong bit in a million would look like a brain wave.

These steps must be done and good: [The first start of U1](#base-C3-02).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 100 mA. **Off:** EEG, then HOST.

> [!WARNING]
> - The charger of the laptop is allowed here, because no USB cable goes to the board.
> - Any fault or anything warm: EEG supply off first, then the host supply.

- [ ] Take all probes off the clock lines.
- [ ] Put the laptop on its charger.
- [ ] Leave the lid open.
- [ ] Type `python -m neuronic_recorder bench C4 --board "base 1"`.
- [ ] Read what it wants connected.
- [ ] Compare it with the table.
- [ ] Answer its questions one after the other.
- [ ] Read the last line.

**Look**

- [ ] The last line says `PASS`.
- [ ] Not one wrong bit in 100,000 rounds.
- [ ] Ten minutes without a wrong sample.

**If it is not right**

- One error: stop. The program names `R153` and `R144`. Look at their joints and at the ribbon.
- `FAIL`: write it down, find the cause, then start the whole step again. The page [When something is wrong](when-something-is-wrong.md) helps.
- `NOT DONE`: stop and check the report. Repeat the command only after a safe restart. Add `--again` to repeat all parts.
- `INVALID`: stop. Find the cause before you repeat the step. If the program cannot show that the board is off, stop and check the supplies.

<a id="base-C5-01"></a>

### 16. Twenty starts of the base

**BASE** · `base-C5-01` · about 50 min · measuring table

A start that fails once shows a weak joint.

These steps must be done and good: [The data line under stress](#base-C4-01).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 100 mA. **Off:** EEG, then HOST.

> [!WARNING]
> - This is done at room temperature only.
> - Any fault or anything warm: EEG supply off first, then the host supply.

- [ ] Put the meter on `TP5`.
- [ ] Type `python -m neuronic_recorder bench C5.1 --board "base 1"`.
- [ ] Read what it wants connected.
- [ ] Compare it with the table.
- [ ] Answer its questions one after the other.
- [ ] Switch the EEG supply off and on each time it asks.
- [ ] Read the last line.

**Look**

- [ ] The last line says `PASS`.
- [ ] 20 starts are complete.
- [ ] `TP5` and `TP6` are inside their limits at every start.

**If it is not right**

- `FAIL`: write it down, find the cause, then start the whole step again. The page [When something is wrong](when-something-is-wrong.md) helps.
- `NOT DONE`: stop and check the report. Repeat the command only after a safe restart. Add `--again` to repeat all parts.
- `INVALID`: stop. Find the cause before you repeat the step. If the program cannot show that the board is off, stop and check the supplies.

<a id="base-C5-02"></a>

### 17. Switching off while it runs

**BASE** · `base-C5-02` · about 25 min · measuring table

With `U1` running the supplies fall in another way than in Test A.

[Print the bench worksheets](../docs/LAB_CARDS.pdf) · [Hardware evidence and open checks](../docs/FIRST_BUILD.md)

These steps must be done and good: [Twenty starts of the base](#base-C5-01).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 100 mA. **Off:** EEG, then HOST.

<img src="pictures/base-C5-02.webp" width="410" alt="Base, top side, marked: TP5, TP6, C20, C22, C42, picture 1 of 3">
<img src="pictures/base-C5-02-2.webp" width="410" alt="Base, top side, marked: TP5, TP6, C20, C22, C42, picture 2 of 3">
<img src="pictures/base-C5-02-3.webp" width="410" alt="Base, top side, marked: TP5, TP6, C20, C22, C42, picture 3 of 3">

> [!WARNING]
> - For each pair write the highest signed difference after you subtract the zero reading.
> - Enter that peak and the remaining error in volts as two numbers.
> - Add the error to the peak. Above +0.25 V or error unknown: STOP.
> - Leave the host on for this test. Before each probe move switch the EEG supply off.
> - Check `TP5` and `TP6` below 0.1 V before you move either probe.
> - The ground clip of a probe goes to `TP1` only, never to a supply or signal pin. There it makes a short.
> - Two hands are not enough. Use holders for the probes, or ask a second person.
> - "Arm the scope" means: press SINGLE. From then on it waits for the fall.
> - Move probes onto `C20`, `C22` and `C42` only with the EEG supply off and below 0.1 V.
> - Do not slip at `C20` and `C22`.
> - Any fault or anything warm: EEG supply off first, then the host supply.

- [ ] Press Default Setup on the scope, or switch off Math, persistence, peak detect and bandwidth limit.
- [ ] Set the slide switch on both probes to 10x.
- [ ] Set both scope channels to 10:1 and DC coupling.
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
- [ ] Type `python -m neuronic_recorder bench C5.2 --board "base 1"`.
- [ ] Read what it wants connected.
- [ ] Compare it with the table.
- [ ] Answer its questions one after the other.
- [ ] Hide the line of the difference.
- [ ] Keep the peaks and the error on sheet four of `LAB_CARDS.pdf`.
- [ ] Read the last line.

**Look**

- [ ] The last line says `PASS`.
- [ ] No peak plus its error is above +0.25 V: `TP5` to `C20`, `TP6` to `C22`, `C42` to `TP5`.

**If it is not right**

- `FAIL`: write it down, find the cause, then start the whole step again. The page [When something is wrong](when-something-is-wrong.md) helps.
- `NOT DONE`: stop and check the report. Repeat the command only after a safe restart. Add `--again` to repeat all parts.
- `INVALID`: stop. Find the cause before you repeat the step. If the program cannot show that the board is off, stop and check the supplies.

<a id="base-C6-01"></a>

### 18. Stop while it records

**BASE** · `base-C6-01` · about 30 min · measuring table

If a supply fails, the recording must end at once and say so.

[Print the bench worksheets](../docs/LAB_CARDS.pdf) · [Hardware evidence and open checks](../docs/FIRST_BUILD.md)

These steps must be done and good: [Switching off while it runs](#base-C5-02).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 100 mA. **Off:** EEG, then HOST.

<img src="pictures/base-C6-01.webp" width="700" alt="Base, top side, marked: TP8, TP10, TP18">

> [!WARNING]
> - Two hands are not enough. Use holders for the probes, or ask a second person.
> - "Arm the scope" means: press SINGLE. From then on it waits for the fall.
> - Touch `TP8` with the free end of the resistor only when the program says NOW.
> - `TP8` only. The next point is `TP6` with 3.3 V.
> - Any fault or anything warm: EEG supply off first, then the host supply.

- [ ] Clip the 100 ohm test part to `TP1`. Its other end stays free.
- [ ] Put both ground clips on `TP1`.
- [ ] Put probe 1 on `TP8`.
- [ ] Put probe 2 on `TP18`, later on `TP10`.
- [ ] Set 1 V per division for both probes.
- [ ] Set 5 us per division.
- [ ] Move the trigger point to the first division at the left.
- [ ] Trigger on probe 1, falling edge, level 1.5 V, single shot.
- [ ] Type `python -m neuronic_recorder bench C6 --board "base 1"`.
- [ ] Read what it wants connected.
- [ ] Compare it with the table.
- [ ] Answer its questions one after the other.
- [ ] Take the resistor off.
- [ ] Take both probes off.
- [ ] Keep the pictures. This test does not measure RUN_OK to IF_EN.
- [ ] Mark the extra test at `RH1` and `RH10` on sheet five of `LAB_CARDS.pdf` as still open.
- [ ] Read the last line.

**Look**

- [ ] The last line says `PASS`.
- [ ] The clock stops within 5 us.
- [ ] `TP10` falls within 10 us.
- [ ] `TP9` goes low.
- [ ] The recording ends with a mark.
- [ ] After it a clean start works.

**If it is not right**

- `FAIL`: write it down, find the cause, then start the whole step again. The page [When something is wrong](when-something-is-wrong.md) helps.
- `NOT DONE`: stop and check the report. Repeat the command only after a safe restart. Add `--again` to repeat all parts.
- `INVALID`: stop. Find the cause before you repeat the step. If the program cannot show that the board is off, stop and check the supplies.

## Test G: noise, hum and BIAS of the base

<a id="base-G1-01"></a>

### 19. Noise with quiet inputs

**BASE** · `base-G1-01` · about 10 min · measuring table

This is the noise with the G1 setup. G2, G3 and G10 compare with it.

These steps must be done and good: [Stop while it records](#base-C6-01).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 100 mA. **Off:** EEG, then HOST.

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
- [ ] Type `python -m neuronic_recorder bench G1 --board "base 1" --setup base`.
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

<a id="base-G2-01"></a>

### 20. Noise with 200 kohm in one lead

**BASE** · `base-G2-01` · about 30 min · measuring table

It shows how a bad contact would look.

These steps must be done and good: [Noise with quiet inputs](#base-G1-01).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 100 mA. **Off:** EEG, then HOST.

> [!WARNING]
> - It asks for 6 channels, one after the other. Only one resistor is changed at a time.
> - Any fault or anything warm: EEG supply off first, then the host supply.

- [ ] Check the report first. You need a passed G1 for these boards, this visit, these settings and this program.
- [ ] If that G1 is missing, stop here.
- [ ] Have one 200 kohm resistor ready.
- [ ] Leave the charger of the laptop unplugged.
- [ ] Type `python -m neuronic_recorder bench G2 --board "base 1" --setup base`.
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

<a id="base-G3-01"></a>

### 21. Noise with Wi-Fi

**BASE** · `base-G3-01` · about 20 min · measuring table

The radio sits 20 cm from the inputs. This shows what it does.

[Print the bench worksheets](../docs/LAB_CARDS.pdf) · [Hardware evidence and open checks](../docs/FIRST_BUILD.md)

These steps must be done and good: [Noise with quiet inputs](#base-G1-01).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 100 mA. **Off:** EEG, then HOST.

> [!WARNING]
> - The program switches the radio off for 10 s again and again. If Windows leaves the network, join it again by hand. The program waits up to 5 minutes.
> - Any fault or anything warm: EEG supply off first, then the host supply.

- [ ] Check the report first. You need a passed G1 for these boards, this visit, these settings and this program.
- [ ] If that G1 is missing, stop here.
- [ ] Switch off "Connect automatically" for the other networks in Windows.
- [ ] Make sure that 5 GB of the disk are free.
- [ ] Type `python -m neuronic_recorder bench G3 --board "base 1" --setup base`.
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

<a id="base-G5-01"></a>

### 22. Change the dummy source for BIAS

**BASE** · `base-G5-01` · about 15 min · measuring table

BIAS drives S itself. With the divider the measurement would mean nothing.

These steps must be done and good: [Noise with Wi-Fi](#base-G3-01).

<img src="pictures/base-G5-01.webp" width="700" alt="Dummy source for BIAS: without divider and 1 uF, 100 pF from S to TP1, generator through 10 Mohm.">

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
- [ ] Check that the BIAS lead is in `J10`.
- [ ] Connect the ground clip of the generator to `TP1`, the same pin as the scope.
- [ ] Connect the generator to the wire `GEN` of the dummy source. Its output stays off.

**Look**

- [ ] S has no 100 kohm and no 1 uF any more.
- [ ] The generator is off.

<a id="base-G5-02"></a>

### 23. BIAS on, at rest

**BASE** · `base-G5-02` · about 10 min · measuring table

BIAS must rest in the middle between 0 V and 5 V.

These steps must be done and good: [Change the dummy source for BIAS](#base-G5-01).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 100 mA. **Off:** EEG, then HOST.

<img src="pictures/base-G5-02.webp" width="700" alt="Base, top side, marked: R20, TP5, picture 1 of 2">
<img src="pictures/base-G5-02-2.webp" width="700" alt="Base, top side, marked: R20, TP5, picture 2 of 2">

> [!WARNING]
> - If the line rings or sits at 0 V or 5 V: EEG supply off at once.
> - Any fault or anything warm: EEG supply off first, then the host supply.

- [ ] Switch the host supply on.
- [ ] Switch the EEG supply on.
- [ ] Type `python -m neuronic_recorder bench G5 --board "base 1" --setup base`.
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

<a id="base-G6-01"></a>

### 24. BIAS answers a step

**BASE** · `base-G6-01` · about 25 min · measuring table

A BIAS circuit that swings would make every recording useless.

These steps must be done and good: [BIAS on, at rest](#base-G5-02).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 100 mA. **Off:** EEG, then HOST.

<img src="pictures/base-G6-01.webp" width="700" alt="Base, top side, marked: R20, picture 1 of 2">
<img src="pictures/base-G5-02-2.webp" width="700" alt="Base, top side, marked: R20, picture 2 of 2">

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
- [ ] Type `python -m neuronic_recorder bench G6 --board "base 1" --setup base`.
- [ ] Read what it wants connected.
- [ ] Compare it with the table.
- [ ] Answer its questions one after the other.
- [ ] Read the last line.

**Look**

- [ ] The last line says `PASS`.
- [ ] The step is about -0.185 V with 6 pairs, within 15 %.
- [ ] Overshoot at most 10 %. Quiet within 5 ms.

**If it is not right**

- Overshoot above 10 %: fit `R20` = 150 kohm and repeat from G6. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues) first.
- `FAIL`: write it down, find the cause, then start the whole step again. The page [When something is wrong](when-something-is-wrong.md) helps.
- `NOT DONE`: stop and check the report. Repeat the command only after a safe restart. Add `--again` to repeat all parts.
- `INVALID`: stop. Find the cause before you repeat the step. If the program cannot show that the board is off, stop and check the supplies.

<a id="base-G7-01"></a>

### 25. Change the dummy source for bad contacts

**BASE** · `base-G7-01` · about 10 min · measuring table

An electrode with a bad contact looks like 200 kohm. The 1 nF is a long cable.

These steps must be done and good: [BIAS answers a step](#base-G6-01).

<img src="pictures/base-G7-01.webp" width="700" alt="Dummy source for bad contacts: 200 kohm at J9 and J10, 1 nF from TP1 to J10.">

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

<a id="base-G7-02"></a>

### 26. BIAS under stress

**BASE** · `base-G7-02` · about 15 min · measuring table

It imitates very bad contacts.

These steps must be done and good: [Change the dummy source for bad contacts](#base-G7-01).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 100 mA. **Off:** EEG, then HOST.

<img src="pictures/base-G6-01.webp" width="700" alt="Base, top side, marked: R20, picture 1 of 2">
<img src="pictures/base-G5-02-2.webp" width="700" alt="Base, top side, marked: R20, picture 2 of 2">

> [!WARNING]
> - If the line rings or sits at 0 V or 5 V: EEG supply off at once.
> - The generator is on only while the board has power. Before every switching off: generator off first.
> - Did you stop in the middle? The 1 nF must come off and the 10 kohm must go back all the same.
> - Any fault or anything warm: EEG supply off first, then the host supply.

- [ ] Switch the host supply on.
- [ ] Switch the EEG supply on.
- [ ] Switch the output of the generator on: the same wave as in G6.
- [ ] Look: probes and scope are set as in G6.
- [ ] Type `python -m neuronic_recorder bench G7 --board "base 1" --setup base`.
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

<a id="base-G8-01"></a>

### 27. BIAS comes back after a push

**BASE** · `base-G8-01` · about 15 min · measuring table

After a disturbance the instrument must work again quickly.

These steps must be done and good: [BIAS under stress](#base-G7-02).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 100 mA. **Off:** EEG, then HOST.

<img src="pictures/base-G6-01.webp" width="700" alt="Base, top side, marked: R20, picture 1 of 2">
<img src="pictures/base-G5-02-2.webp" width="700" alt="Base, top side, marked: R20, picture 2 of 2">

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
- [ ] Type `python -m neuronic_recorder bench G8 --board "base 1" --setup base`.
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

<a id="base-G9-01"></a>

### 28. 50 Hz with and without BIAS

**BASE** · `base-G9-01` · about 15 min · measuring table

The mains hums at 50 Hz everywhere. BIAS takes most of it away.

These steps must be done and good: [BIAS comes back after a push](#base-G8-01).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 100 mA. **Off:** EEG, then HOST.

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
- [ ] Type `python -m neuronic_recorder bench G9 --board "base 1" --setup base`.
- [ ] Read what it wants connected.
- [ ] Compare it with the table.
- [ ] Answer its questions one after the other.
- [ ] Read the last line.

**Look**

- [ ] The last line says `PASS`.
- [ ] BIAS makes the 50 Hz 16 to 21 dB smaller.

**If it is not right**

- `shows no clear 50 Hz`: the generator is off or set to another wave.
- `FAIL`: write it down, find the cause, then start the whole step again. The page [When something is wrong](when-something-is-wrong.md) helps.
- `NOT DONE`: stop and check the report. Repeat the command only after a safe restart. Add `--again` to repeat all parts.
- `INVALID`: stop. Find the cause before you repeat the step. If the program cannot show that the board is off, stop and check the supplies.

<a id="base-G10-01"></a>

### 29. Noise with BIAS on

**BASE** · `base-G10-01` · about 10 min · measuring table

BIAS must not bring its own noise.

These steps must be done and good: [50 Hz with and without BIAS](#base-G9-01).

> [!IMPORTANT]
> **Power on:** HOST 8.5 V, limit 500 mA, then EEG 8.5 V, limit 100 mA. **Off:** EEG, then HOST.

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
- [ ] Type `python -m neuronic_recorder bench G10 --board "base 1" --setup base`.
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

<a id="base-end-01"></a>

### 30. Switch off and store the base

**BASE** · `base-end-01` · about 20 min · measuring table

The base is finished. It works alone with six channels.

These steps must be done and good: [Noise with BIAS on](#base-G10-01).

> [!WARNING]
> - The wire may stay in `J18` as long as the base is used alone. The red flag stays on it.
> - Still no person at the electrodes: the boards have no isolation.

- [ ] Type `python -m neuronic_recorder send "SLEEP" --tcp 192.168.4.1`.
- [ ] Switch the EEG supply off.
- [ ] Switch the host supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Take off the generator and all probes.
- [ ] Unplug the EEG lead, the ribbon and the RUN_OK wire.
- [ ] Pull the module out.
- [ ] Unplug the dummy source.
- [ ] Copy the folder `data` to a USB stick.
- [ ] Put the base into a bag for electronics.
- [ ] Put it into a stiff box, standing on its spacers.

**Look**

- [ ] The notebook says PASSED for Test C and Test G of the base.

---

Before: [12. Base: U1 and stages 5 and 6](12-base-u1.md) | [All pages](README.md) | Next: [14. Expansion: stages 2 and 3](14-expansion-stages-2-3.md)
