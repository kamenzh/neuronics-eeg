# 11. Test B of the base

Before: [10b. Base: stage 3 (top)](10b-base-stage-3.md) | [All pages](README.md) | Next: [12. Base: U1 and stages 5 and 6](12-base-u1.md)

Clock and watchers, before `U1`.

| | |
| --- | --- |
| Steps | 8 |
| Time | 15 min at the soldering table and 1 h 35 min at the measuring table. Estimated, not measured. Take more time if you need it. |
| Before this page | [10a. Base: stage 2 (underside)](10a-base-stage-2.md), [10b. Base: stage 3 (top)](10b-base-stage-3.md) |

> [!CAUTION]
> **Stops on this page:**
> - No power before the readings of stage 3 are GOOD. Step: [The base waits for its partner](#base-B2-01).

**Electrodes stay off people and animals.** `R155` is a place on the board, `U23.3` is pad 3 of `U23`. The part numbers are in [Order the parts](02-parts.md).

<details><summary><b>The 8 steps of this page</b></summary>

1. [Get everything ready for Test B](#base-B-01)
2. [Set up the board for Test B](#base-B1-01)
3. [The base waits for its partner](#base-B2-01)
4. [Solder the bridge on R107](#base-B3-01)
5. [The base runs](#base-B4-01)
6. [The stop test](#base-B5-01)
7. [Twenty starts](#base-B6-01)
8. [Take the bridge off R107](#base-B7-01)

</details>

<details><summary><b>What lies on the table</b></summary>

| Thing | What for | If you have none |
| --- | --- | --- |
| Laptop with Windows | These pages, the program and the recordings. | Nothing. |
| EEG lead with the plug XHP-2 | made by you in [Make the supply lead for the EEG board](06-carrier.md#cable-01) | |
| Shunt `60900213621` | The main switch, on `SW1`. | The second one. Never a toggle switch. |
| EEG supply: bench supply with a current limit, 8 to 9 V, output floats | It feeds the EEG board. | Nothing. No USB charger, no supply without a limit. |
| Multimeter with capacitance and 10 Mohm range | For about 400 readings. | Nothing. |
| Oscilloscope, two channels, 100 MHz, with peak detect, infinite persistence, two 10:1 probes and holders for them | For Tests A to G. | Nothing for Test A4. Without Test A4 no `U1`. Without holders: a second person. |
| Small vise with plastic jaws, at most 40 mm wide | It holds a board upright for Tests B and D. | A helper with dry hands. A vise is better. |
| Two resistors 330 ohm, 0.5 W | A load for the supplies. | Two 680 ohm in parallel for each one. |
| Soldering iron with a set temperature, fine chisel tip and a thinner tip | All joints. | Nothing. An iron without a set temperature is too hot. |
| Solder wire Chip Quik SMD2SW.015, 60/40, 0.38 mm | All joints. | Another thin 60/40 wire with flux inside. No lead-free wire. |
| Bare wire, about 0.5 mm | Links, hooks and thin wires for socket holes. | A stripped wire of the network cable. |
| Two tweezers, one straight, one bent | They hold the small parts. | One fine pair. |
| Resistor 22 kohm | The stop test at `R103` and `R128`. | Nothing. |
| Notebook | Every reading and every surprise goes into it. | Not needed. |
| Flux gel, no-clean | It makes solder flow. Without it the 64 legs do not work. | Nothing. |
| Solder braid, 1.5 to 2.5 mm | It takes bridges away. | Nothing. |
| Alcohol (isopropyl), brush and cloth without fluff | It takes the flux away. | Nothing. No petrol, no perfume. |

</details>

<details><summary><b>If your instruments are in another place: what to pack</b></summary>

For Test B.

| | |
| --- | --- |
| Boards | base after stage 3, in its box |
| Made by you | EEG lead with the plug XHP-2 |
| Take with you | Shunt `60900213621`<br>Multimeter with capacitance and 10 Mohm range<br>Two resistors 330 ohm, 0.5 W<br>Soldering iron with a set temperature, fine chisel tip and a thinner tip<br>Solder wire Chip Quik SMD2SW.015, 60/40, 0.38 mm<br>Bare wire, about 0.5 mm<br>Two tweezers, one straight, one bent<br>Resistor 22 kohm<br>Notebook<br>Flux gel, no-clean<br>Solder braid, 1.5 to 2.5 mm<br>Alcohol (isopropyl), brush and cloth without fluff<br>Pen and a fine paint marker<br>Magnifier 10x<br>Insulating mat<br>Wrist strap against static charge<br>USB stick<br>Soft foam<br>Laptop with Windows |
| Must be there | EEG supply: bench supply with a current limit, 8 to 9 V, output floats<br>Oscilloscope, two channels, 100 MHz, with peak detect, infinite persistence, two 10:1 probes and holders for them<br>Small vise with plastic jaws, at most 40 mm wide |
| Also | charger of the laptop<br>manual of the bench supply, page "outputs"<br>something to drink, for another table |

- `U1` stays in its closed bag.
- Keep the time with power below ten minutes.

| Plan | Time |
| --- | --- |
| Test B | 1 h 35 min |

</details>

<a id="base-B-01"></a>

### 1. Get everything ready for Test B

**BASE** · `base-B-01` · about 15 min · soldering table

Test B is short. With good luck it fits into two hours.

These steps must be done and good: [Measure stages 2 and 3](10b-base-stage-3.md#base-3.7-03).

> [!WARNING]
> - `U1` stays in its closed bag.

- [ ] Open the lists "What lies on the table" and "If your instruments are in another place" at the top of this page.
- [ ] Mark each thing off on your copy or printout.

**Look**

- [ ] Every item on the list is ready.

<a id="base-B1-01"></a>

### 2. Set up the board for Test B

**BASE** · `base-B1-01` · about 25 min · measuring table

Upright you reach both sides. You need the underside for the stop test.

These steps must be done and good: [Measure stages 2 and 3](10b-base-stage-3.md#base-3.7-03), [Set up the measuring table](09a-test-a-setup.md#test-a-02), [Measure that the supplies float](09a-test-a-setup.md#test-a-03).

> [!IMPORTANT]
> **Resistor only.** Check the separate EEG output at 8.5 V, limit 100 mA. Keep the board disconnected for this check. Switch off and verify below 0.1 V before wiring.

<img src="pictures/base-B1-01.webp" width="700" alt="Base, top side, marked: J17, J12, SW1, TP1">

> [!WARNING]
> - Do not clamp at the print `NEURONIC A0.8 RC3`: `C120` sits there.
> - Keep the time with power below ten minutes. Without `U1` one input is open.

- [ ] Check again that the EEG supply floats.
- [ ] Clamp the board upright at its UPPER edge, at the print `J17 DO NOT FIT`.
- [ ] Let the jaws hold at most 3.5 mm of the board.
- [ ] Clip the ground of the probes to `TP1`.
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

**Look**

- [ ] The board does not move when you touch it.
- [ ] All ten readings of stage 3 are GOOD.

<a id="base-B2-01"></a>

### 3. The base waits for its partner

**BASE** · `base-B2-01` · about 5 min · measuring table

A base without an expansion must not run. This proves it.

> [!CAUTION]
> **Stop. First this:** No power before the readings of stage 3 are GOOD.
>
> These steps must be done and good: [Set up the board for Test B](#base-B1-01).

> [!IMPORTANT]
> **Power on:** EEG 8.5 V, limit 100 mA. **Off:** EEG.

<img src="pictures/base-B2-01.webp" width="700" alt="Base, top side, marked: TP8, TP9, TP2">

> [!WARNING]
> - Stop at once if the supply stays at its limit.

- [ ] Press Default Setup on the scope, or switch off Math, persistence, peak detect and bandwidth limit.
- [ ] Set the slide switch on both probes to 10x.
- [ ] Set both scope channels to 10:1 and DC coupling.
- [ ] Switch the EEG supply on.
- [ ] Set the scope to 1 V per division, zero line at the bottom edge, and 500 ns per division.
- [ ] Trigger on probe 1, level 1.5 V, mode AUTO.
- [ ] Take the three readings. `TP2` with probe 1.
- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.

**Readings**

Meter: voltage, DC.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-B2-tp8` | TP8 | TP1 | more than 3.0 V | no upper limit | |

| Check | Do this | It must be so | Yes or no |
| --- | --- | --- | --- |
| `base-B2-tp9` | TP9: TP1 | low, near 0 V | |
| `base-B2-tp2` | TP2: TP1 | no clock on the scope | |

<details><summary>Where to hold the probes: 3 pictures</summary>

`base-B2-tp8`<br><img src="pictures/reading-base-B2-tp8.webp" width="460" alt="base-B2-tp8: red on TP8, black on TP1">

`base-B2-tp9`<br><img src="pictures/reading-base-B2-tp9.webp" width="460" alt="base-B2-tp9: red on TP9, black on TP1">

`base-B2-tp2`<br><img src="pictures/reading-base-B2-tp2.webp" width="460" alt="base-B2-tp2: red on TP2, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-B2-tp8`: Both supplies are good.
  - **Too low:** Stop. EEG supply off. Write the reading down. Find the cause before you go on. Measure TP5, TP6 and C106 pad 1.
- `base-B2-tp9`: The base waits for a partner.
  - **No:** EEG supply off. The base thinks that a partner is there. Look at R107, J18, Q1 and Q2.
- `base-B2-tp2`: The clock stands still without a partner.
  - **No:** EEG supply off. Look at R107 and Y1.

</details>

**If it is not right**

- `TP8` low: measure `TP5` and `TP6`. One of the watchers sees a wrong voltage.
- `TP9` high or a clock at `TP2`: look for a bridge at `U21` and `R107`.

<a id="base-B3-01"></a>

### 4. Solder the bridge on R107

**BASE** · `base-B3-01` · about 10 min · measuring table

The bridge tells the base that it may run. It does the work of the missing partner.

These steps must be done and good: [The base waits for its partner](#base-B2-01).

<img src="pictures/base-B3-01.webp" width="700" alt="Base, top side, marked: R107">

> [!WARNING]
> - Put nothing into the bare holes of `J18`: a loose wire can fall onto the supply.
> - It must come off again at the end of this test.

- [ ] Make sure that the EEG supply is off.
- [ ] Unplug the EEG lead.
- [ ] Find the empty place `R107`.
- [ ] Solder a short piece of bare wire across its two pads.
- [ ] Take the reading.
- [ ] Write into the notebook: BRIDGE ON R107.

**Readings**

Meter: resistance, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-B3-bridge` | R107.1 | R107.2 | no lower limit | less than 1 ohm | |

<details><summary>Where to hold the probes: 1 picture</summary>

`base-B3-bridge`<br><img src="pictures/reading-base-B3-bridge.webp" width="460" alt="base-B3-bridge: red on R107.1, black on R107.2">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-B3-bridge`: The bridge is good.
  - **Too high:** Solder the bridge again.
  - **Open:** Solder the bridge again.

</details>

**If it is not right**

- Other place than `R107`: take it off at once.

<a id="base-B4-01"></a>

### 5. The base runs

**BASE** · `base-B4-01` · about 20 min · measuring table

For the first time clock, reference and all watchers work together.

These steps must be done and good: [Solder the bridge on R107](#base-B3-01).

> [!IMPORTANT]
> **Power on:** EEG 8.5 V, limit 100 mA. **Off:** EEG.

<img src="pictures/base-B4-01.webp" width="700" alt="Base, top side, marked: TP5, TP6, TP8, TP9, TP2">

> [!WARNING]
> - `C106` is on the underside. Hold the probe on its left pad only.
> - Stop at once if one value is outside.
> - Power stays on for ten minutes at most. Is that too short? Switch off, wait a minute, go on.

- [ ] Check the EEG supply is off and below 0.1 V.
- [ ] Push the EEG lead into `J12`.
- [ ] Check the red plug is in EEG plus and the black plug in EEG minus.
- [ ] Switch the EEG supply on, 8.5 V.
- [ ] Put probe 1 on `TP2`.
- [ ] Let the scope measure the frequency. Or set 500 ns per division: ten waves are 9.8 divisions long.
- [ ] Take the seven readings.
- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.

**Readings**

Meter: voltage, DC. Read the frequency. Read the current.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-B4-tp5` | TP5 | TP1 | 4.890 V | 5.110 V | |
| `base-B4-tp6` | TP6 | TP1 | 3.224 V | 3.376 V | |
| `base-B4-ref` | C106.1 | TP1 | 1.2444 V | 1.2556 V | |
| `base-B4-tp8` | TP8 | TP1 | more than 3.0 V | no upper limit | |
| `base-B4-tp9` | TP9 | TP1 | more than 3.0 V | no upper limit | |
| `base-B4-clock` | TP2 | TP1 | 2.00 MHz | 2.10 MHz | |
| `base-B4-current` | ammeter of the supply |  | about 39 mA |  | |

<details><summary>Where to hold the probes: 6 pictures</summary>

`base-B4-tp5`<br><img src="pictures/reading-base-3.7-04.webp" width="460" alt="base-B4-tp5: red on TP5, black on TP1">

`base-B4-tp6`<br><img src="pictures/reading-base-3.7-05.webp" width="460" alt="base-B4-tp6: red on TP6, black on TP1">

`base-B4-ref`<br><img src="pictures/reading-base-B4-ref.webp" width="460" alt="base-B4-ref: red on C106.1, black on TP1">

`base-B4-tp8`<br><img src="pictures/reading-base-B2-tp8.webp" width="460" alt="base-B4-tp8: red on TP8, black on TP1">

`base-B4-tp9`<br><img src="pictures/reading-base-B2-tp9.webp" width="460" alt="base-B4-tp9: red on TP9, black on TP1">

`base-B4-clock`<br><img src="pictures/reading-base-B2-tp2.webp" width="460" alt="base-B4-clock: red on TP2, black on TP1">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-B4-tp5`: The 5 V supply is right.
  - **Too low:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.
  - **Too high:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.
- `base-B4-tp6`: The 3.3 V supply is right.
  - **Too low:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.
  - **Too high:** Stop. EEG supply off. Write the reading down. Find the cause before you go on.
- `base-B4-ref`: The 1.25 V reference is right.
  - **Too low:** Stop. EEG supply off. Write the reading down. Find the cause before you go on. Look at U19 (R33A) and C106.
  - **Too high:** Stop. EEG supply off. Write the reading down. Find the cause before you go on. Is U19 marked R33A? U18 has the same case.
- `base-B4-tp8`: Both supplies are good.
  - **Too low:** EEG supply off. Read "PG stays low" on the page [When something is wrong](when-something-is-wrong.md).
- `base-B4-tp9`: The base may run.
  - **Too low:** EEG supply off. Is the bridge at R107 good? Read "MOD stays low" on the page [When something is wrong](when-something-is-wrong.md).
- `base-B4-clock`: The main clock runs.
  - **Too low:** Count again: 500 ns per division, ten waves are 9.8 divisions long. If it stays: EEG supply off. Look at Y1: is the dot at the filled triangle?
  - **Too high:** Measure again with a short ground lead: 500 ns per division, ten waves are 9.8 divisions long. If it stays: EEG supply off, then ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).
- `base-B4-current`: Nothing draws too much.
  - **Too high:** EEG supply off if it stays at the limit.

</details>

**If it is not right**

- Reference wrong: `U19` or `U18` is in the wrong place.
- `TP9` low: the bridge has no contact, or `U21` is turned round.
- No clock: `Y1`, `U10` or `U22`. Switch off and look at their joints.

<a id="base-B5-01"></a>

### 6. The stop test

**BASE** · `base-B5-01` · about 15 min · measuring table

The fast watcher must stop the board within microseconds if a supply fails.

These steps must be done and good: [The base runs](#base-B4-01).

> [!IMPORTANT]
> **Power on:** EEG 8.5 V, limit 100 mA. **Off:** EEG.

<img src="pictures/base-B5-01.webp" width="700" alt="Base, bottom side, marked: R103, R128, U13">

> [!WARNING]
> - Two hands are not enough. Use holders for the probes, or ask a second person.
> - Hold the resistor by its body, with dry fingers. Never with metal tweezers.
> - Two probes see only two points. So you do it twice.
> - Never short a supply to test this.

- [ ] Put probe 1 on `TP8`.
- [ ] Put probe 2 on `TP2`.
- [ ] Set 1 V per division and 500 ns per division.
- [ ] Trigger on probe 2, level 1.5 V, mode AUTO.
- [ ] Switch the EEG supply on.
- [ ] Hold a 22 kohm resistor across `R103` on the underside.
- [ ] Look: `TP8` goes low, the clock stops.
- [ ] Take the resistor away.
- [ ] Look: both come back without a RESET.
- [ ] Do the same at `R128`.
- [ ] Move probe 2 from `TP2` to `TP9`.
- [ ] Hold the resistor across `R103` again.
- [ ] Look: `TP9` goes low.
- [ ] Take the resistor away.
- [ ] Look: `TP9` comes back.
- [ ] Do the same at `R128`.
- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.

**Look**

- [ ] At `R103`: `TP8` and `TP9` go low and the clock stops. Then all come back.
- [ ] At `R128`: the same.

**If it is not right**

- Nothing happens: `U13` is turned round or has an open leg.
- It does not come back: write it down, stop, ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues).

<a id="base-B6-01"></a>

### 7. Twenty starts

**BASE** · `base-B6-01` · about 10 min · measuring table

A start that fails once in twenty shows a weak joint.

These steps must be done and good: [The stop test](#base-B5-01).

> [!IMPORTANT]
> **Power on:** EEG 8.5 V, limit 100 mA. **Off:** EEG.

<img src="pictures/base-B6-01.webp" width="700" alt="Base, top side, marked: TP8, TP9">

> [!WARNING]
> - Count aloud.

- [ ] Leave probe 1 on `TP8` and probe 2 on `TP9`.
- [ ] Switch the EEG supply on.
- [ ] Look at both probes: both must come up.
- [ ] Switch it off.
- [ ] Wait 5 s.
- [ ] Do this 20 times.
- [ ] Make a line in the notebook for each start.

**Look**

- [ ] 20 lines, no failure.

**If it is not right**

- One failure: write down which one stayed low. Stop.

<a id="base-B7-01"></a>

### 8. Take the bridge off R107

**BASE** · `base-B7-01` · about 10 min · measuring table

With the bridge the base would run without a partner for ever, and hide a fault of the stack.

These steps must be done and good: [Twenty starts](#base-B6-01).

<img src="pictures/base-B7-01.webp" width="700" alt="Base, top side, marked: R107">

> [!WARNING]
> - A forgotten bridge reads about 0.9 kohm.

- [ ] Switch the EEG supply off.
- [ ] Wait until `TP5` and `TP6` are below 0.1 V.
- [ ] Take all scope probes and ground clips off the board.
- [ ] Unplug the EEG lead.
- [ ] Heat the bridge.
- [ ] Lift it off.
- [ ] Clean both pads with flux and braid.
- [ ] Wipe them with alcohol.
- [ ] Take the reading between hole 5 and hole 8 of `J18`.
- [ ] Cross out BRIDGE ON R107 in the notebook.

**Look**

- [ ] The two pads of `R107` are flat and empty.

**Readings**

Meter: resistance, power off.

| Reading | Red (+) | Black (-) | Good from | Good to | I read |
| --- | --- | --- | --- | --- | --- |
| `base-B7-bridge-off` | J18.5<br><sub>Read it again after Test B. A forgotten bridge reads about 0.9 kohm. The same place as base-3.7-10. Compare with that number.</sub> | J18.8 | 10.29 kohm | 10.75 kohm | |

<details><summary>Where to hold the probes: 1 picture</summary>

`base-B7-bridge-off`<br><img src="pictures/reading-base-B7-bridge-off.webp" width="460" alt="base-B7-bridge-off: red on J18.5, black on J18.8">

</details>

<details><summary>If a reading is not good, and what each one shows</summary>

- `base-B7-bridge-off`: No bridge at R107.
  - **Too low:** Is the power off and every cable away? Then swap the two probes. The higher reading counts. Then look for a solder bridge at the parts named in the line above.
  - **Too high:** A part is missing or wrong, or a joint is bad.
  - **Open:** A joint is open, or a probe does not touch the point.

</details>

**If it is not right**

- About 0.9 kohm: the bridge or a rest of it is still there.

---

Before: [10b. Base: stage 3 (top)](10b-base-stage-3.md) | [All pages](README.md) | Next: [12. Base: U1 and stages 5 and 6](12-base-u1.md)
