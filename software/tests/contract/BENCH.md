# Bench plan for A0.8 RC3.1

**This is a plan only. No board of this design has been built and tested yet. Do a powered step only after all steps before it have passed. Dummy sources only. Electrodes stay off people and animals: the boards have no isolation.**

Expected values are calculated. [ASSEMBLY.md](ASSEMBLY.md) says how to build and where every test point is. [HARNESS.md](harness/HARNESS.md) covers the controller, both supplies and the USB rule.

## 1. Order

| Test | When | What it proves |
| --- | --- | --- |
| [A](#test-a-power-section-before-u1) | each board, after stage 1 | Supply switch, both rails, and **gate F-01: an interrupted supply cannot damage `U1`** |
| [B](#test-b-base-logic-and-clock-before-u1) | base, after stage 3 | Supervisors, clock, and the stop when a rail is wrong |
| [C](#test-c-base-alone-with-the-controller) | finished base | Controller, `U1`, SPI, reference, stop while recording |
| [D](#test-d-expansion-alone) | finished expansion | Rails and supervisors before it meets the base |
| [E](#test-e-stack) | both boards joined | Twelve channels, equal timing, common stop |
| [F](#test-f-protection-p-03-p-05-p-09) | stack | Common stop, loss of a supply |
| [G](#test-g-noise-wi-fi-and-bias) | base alone after Test C, and again the stack after Test F | Noise, Wi-Fi, BIAS |

`U1` is soldered to a board only after that same board has passed Test A. The result does not carry over to the other board. If you change a part of the power section later, start again at Test A.

Tests A, B and D need no firmware. Parts of C and all of E to G need it. The [firmware](../firmware/neuronic_s3/README.md) has never run on real hardware. Test D still has to wait: the sockets of the expansion are soldered only after the base has passed Test C. So without firmware the work stops after part C2 of the base.

## 2. Rules for every test

**Supplies**

| | One board | Stack |
| --- | --- | --- |
| EEG supply | 8.0 to 9.0 V, normally 8.5 V, limit **100 mA** | the same, limit **200 mA** |
| Host supply | 8.5 V, limit 500 mA. The regulator on the carrier makes 5 V | the same |

- Do not go below 8.0 V. After an interruption at 7.2 V a board may stay off. That is safe, but it looks like a fault.
- Do not raise a limit to make something work. Do not bridge `U23`. Do not short a live rail on purpose.
- Host supply on first, EEG supply second. Off in the opposite order.
- Before connecting a board, disconnect the load. Use the supply manual to set and confirm the current limit and voltage for that output. Never improvise a short. If the limit cannot be confirmed, stop. With the output off, connect a 330 ohm, 0.5 W resistor. Enable the output to check voltage and polarity. At 8.5 V it draws about 26 mA, so this check cannot establish the current limit. Disable the output and verify below 0.1 V before removing the resistor or changing connections.

**Place**

- A single board stands on its four 12 mm spacers on an insulating mat. Nothing metallic lies under it or beside it.
- To reach both sides of a single board, clamp it upright at its **upper edge**, at the print `J17 DO NOT FIT`, in a small vise with plastic jaws. The jaws are at most 40 mm wide and hold at most 3.5 mm of the board. That strip has no parts and no tracks on the outside. Do not clamp at the print `NEURONIC A0.8 RC3`: `C120` sits there, 3 mm below the edge.
- Never clamp a stack. Never reach between its boards with a probe. On the expansion of a stack use only the points at the edges.

**Ground**

- Both supplies must float. The manual must say so. A high reading on an ohmmeter is needed, but it does not prove it.
- The ground clip of a scope is connected to mains earth. So is the outer contact of most generators. Put **all** their grounds, also that of the pulse source, on **one** pin of one board: `TP1`, or `TP16` if `TP1` is out of reach. Two instruments grounded at two different places form a loop through the board and its supply lead.
- Never put a ground clip on a supply or signal pin. Never lift the protective earth of an instrument.
- To measure a voltage between two points, use two probes with both clips on ground, and subtract.
- No USB cable may be connected while the controller is docked.

**Probes**

- Never touch `VBAT` (`SW1` pin 2, `J18` holes 1 and 2) on a live board that has its `U1`.
- A probe on `C119` changes what you want to test. It may be there only in the two steps of Test A that ask for it.
- No ordinary 10:1 probe on `TP17`, `TP18`, `TP11`, `R123`, `R153` or `R144` while data is judged. It adds 10 to 15 pF and can cause false clocks.
- For peaks on `TP5` and `TP6` use a 10:1 probe with the shortest possible ground lead.
- Any signal you feed into a board is limited to 1 mA, and only while the 3.3 V of that board is on.

**Stop at once, EEG supply first, then host supply, if**

- the supply stays at its limit for more than one second, or a part gets warm
- `TP5` leaves 4.890 to 5.110 V, `TP6` leaves 3.224 to 3.376 V, or the 1.25 V reference leaves 1.2444 to 1.2556 V, all in quiet operation
- a peak passes the limits of Test A, or a reverse voltage passes +0.25 V
- one register reads wrong, or the ID or slot code is wrong
- BIAS rings or sits at 0 V or 5 V
- a connection check or the USB check fails

Write it down, find the cause, then repeat the whole test.

**Switching off.** Stop conversions and set `IF_EN` low, if the controller runs. EEG supply off, host supply off. Wait until `TP5` and `TP6` read below 0.1 V. Only then touch cables, links, sockets or the stack.

**What to write down.** Date, board, room temperature, instruments and their accuracy, supply setting, reading, limit, pass or fail. Save the raw scope files.

## 3. Test parts to prepare

They are in the [extras list](bom/extras-a08.csv). Try each one without a board first.

**Supply lead for the base.** The `J12` lead from ASSEMBLY section 8.

**Supply lead for the expansion.** Take a pair of test leads with a 4 mm plug on one end and a small clip on the other. Red wire with a 1N5819 (band towards the board) and a 2.2 ohm, 0.5 W resistor in series. It is clipped to the pin that ASSEMBLY stage 1 puts into the hole `SW1` pin 2 of the expansion. The black wire goes to `TP16`. The diode blocks a swapped lead. The resistor stands in for `F1`. Without it a long lead can push the input to about 17 V when it is switched on (calculated).

**Supply interrupter** for A4. It opens and closes the plus wire for an exact time.

| Point | Connect to |
| --- | --- |
| Supply plus | source of the P-channel MOSFET (AO3401A or similar, 20 V or more, below 0.1 ohm), one end of 1 kohm, plus of 100 uF 25 V |
| Gate of the P-channel | other end of 1 kohm, drain of the N-channel MOSFET (AO3400A) |
| Drain of the P-channel | red supply lead of the board |
| Gate of the N-channel | 100 ohm to the pulse source, 100 kohm to ground |
| Supply minus | source of the N-channel, minus of 100 uF, 100 kohm of the N-channel gate, black supply lead |
| Ground of the pulse source | **not here.** To the ground pin of the board, the same pin as the scope clips |

High level means supply on. A dead pulse source means supply off. The 100 uF keeps the supply's own current limit from softening the return. The pulse source must set an off time from 20 us to 100 ms, near the switch-off moment in steps of 0.5 us or finer, and repeat it once per second.

Test the interrupter on 330 ohm, with all grounds at the lower end of that resistor. Both edges must be faster than 5 us. Then set 100.0, 100.5 and 101.0 us and measure the **real** off time with the scope. It must follow every step. Write down the difference between the set and the real time, and use the real time in the record.

**Can your scope see a short peak?** Find out before Test A, without a board. Set the generator to a pulse of **0.3 V and 1 us**, once per second. Feed it only into the scope, through the probe you will use on `TP5`. Use **1 ms per division** and the volts per division, memory and persistence of the fine sweep in A4. The pulse must appear every time and with its full height, within 10 %. Then use **20 ms per division** and a pulse of 0.3 V and 100 us. It must appear every time, too. Repeat both with the probe for `TP6`. If the pulse is missing or too low, use a faster sample rate, more memory or the peak detect mode. Without this proof a clean screen in A4 means nothing.

**J18 test plug** for Test D. The expansion alone leaves seven logic inputs open. The plug holds them at 0 V.

| Part | Detail |
| --- | --- |
| Header | 2x12 pins, 2.54 mm, 0.64 mm square. Pull out all pins except 9, 10, 11, 12, 17, 18, 20, 21, 23 |
| Resistors | 10 kohm from each of 9, 10, 11, 12, 17, 20 and 23 to a common wire |
| Common wire | to pins 18 and 21, which are ground. Not to 24, 3 or 4 |

If it is plugged in the wrong way round, one resistor meets the supply and takes 1 mA. Nothing is damaged. Mark pin 1 on it anyway.

**Dummy source** for Tests C to G. It replaces the body. All leads meet at one star point S.

```text
 J1 to J6 (EEG)  --[10k]--+
 J9       (REF)  --[10k]--+
 J10      (BIAS) --[10k]--+--- S ---[10M]--- generator (only for BIAS tests)
                          |
 while BIAS is off:       +---[100k]--- TP5
                          +---[100k]--- TP1
                          +---[1 uF]--- TP1
```

Use the bought electrode leads between the resistors and the jacks. Do not cut them: clamp each cup to the wire of its resistor inside the box and twist the leads together. For the stack add six more 10 kohm resistors and leads from S to `J1` to `J6` of the expansion. Keep S short, inside a metal box that is connected to `TP1`. Without the two 100 kohm resistors the inputs float while BIAS is off, and the noise reading means nothing. Never use them together with BIAS.

**Small parts.** 330 ohm and 680 ohm for loads, 22 kohm for the stop test at the monitors, 100 ohm for the stop test at `TP8`, 1 uF 25 V, five pieces of bare wire for the hooks of each board, one short piece for `R107`, 60 mm of insulated wire.

## Test A: power section, before `U1`

For each board, after stage 1. Allow half a day per board.

### A1. Without power

1. All readings marked 1.1 and 1.5 in [readings-a08.csv](assembly/readings-a08.csv) are inside their limits.
2. Solder a 10 mm piece of bare wire upright on `TP5`, `TP6` and `TP20`. They are hooks for the probes and come off again after A5. Put sleeve over the wires on `TP5` and `TP6`, so that only the tips are bare: they stand 3.3 mm apart. Solder two thinner hooks to `C119` pad 1 and to `R157` pad 1. `C120` pad 1 is the same line as `R157` pad 1.
3. Base only: solder 60 mm of insulated wire to the tail of `SW1` pin 2 under the board and lead it out at the side. The shunt sits on this pin, and steps A2 to A4 need a contact that stays in place. The wire carries the supply voltage, so keep its bare end in a piece of sleeve while you do not use it. On the expansion the single pin in `SW1` pin 2 does the same job.

### A2. First power

Set 0 V and a limit of 100 mA. Base: plug the shunt onto `SW1` and the lead into `J12`. Expansion: clip its lead to the pin in `SW1` pin 2 and to `TP16`. Raise the voltage slowly to 8.5 V, about 0.5 V per second, and lower it again. Watch `SW1` pin 2 and `TP20`.

| Check | Must be |
| --- | --- |
| `TP20` switches on when `SW1` pin 2 rises through | 6.35 to 6.88 V |
| `TP20` switches off when it falls through | 5.45 to 6.00 V |
| At 8.5 V: `TP5`, `TP6` | 4.890 to 5.110 V, 3.224 to 3.376 V |
| At 8.5 V **and at 9.0 V**, no probe on `C119`: `TP20` | not more than 0.10 V below `SW1` pin 2 |
| At 8.5 V: current | base about 27 mA, expansion about 24 mA |

If `TP20` comes on near 4.3 V, `R155` and `R156` are swapped or pins 3 and 4 of `U23` are bridged. Stop.

### A3. Ramp

Put the interrupter into the plus wire and leave the supply off for 10 s. Then switch the 8.5 V on with it and record `TP20`, `TP5` and `TP6` with the scope, 20 ms per division. The limits for peaks in A4 count here, too. `TP20` must wait about 18 to 32 ms and then rise smoothly, without a step. Measure from 10 % to 90 % of the level it reaches.

| Level that `TP20` reaches | Rise time, 10 to 90 % | Expected |
| --- | --- | --- |
| 7.6 V | 58 to 131 ms | 85 ms |
| 8.0 V | 62 to 145 ms | 93 ms |
| 8.4 V | 67 to 160 ms | 101 ms |
| 9.0 V | 74 to 188 ms | 114 ms |

A few ms or less means `C119` is missing. **About 10 ms means that `C119` and `C120` are swapped.** About 220 ms means 100 nF, about 480 ms means 220 nF. The rise time cannot prove `R166`. Only the 2.4 Mohm reading does that.

**Fault pin of `U23`.** Record `R157` pad 1 and `TP20` at the same kind of switch-on, first with 20 us and then with 5 ms per division. `R157` pad 1 rises in a curve and then jumps up **once** to 1.8 to 2.0 V. The jump is the fault pin letting go. Time counts from the moment the supply arrives.

| The jump comes | From | Meaning |
| --- | --- | --- |
| after **65 to 130 us** | 1.4 to 1.6 V | Good. `C120` is there and the chip behaves as in TI's picture |
| before 50 us | about 1.7 V | `C120` is missing or open. Stop |
| after 0.3 to 15 ms | about 1.4 V | `C120` is too big. About 0.8 ms means 47 nF. Stop |
| together with the start of `TP20`, after 18 to 32 ms | about 1.7 V | Allowed. TI's computer model does this. Write it down and go on. A4 decides |
| later than 1 ms after `TP20` has started, or never | | Stop and ask for a review. `C120` could then delay a switch-off |

Record `TP5` minus `TP6` as well. It must never be below -2.1 V, the operating limit of `U1`. **-2.3 V is possible**, if `U2` wakes up late and `U3` early. Below -2.1 V: stop and find the cause. The upper limit is +3.6 V.

### A4. Interruptions: gate F-01

**Why.** If the supply disappears for a moment and returns, the regulators can overshoot and destroy `U1`. This happens if `U23` starts again before `C119` is empty. `R166` keeps the voltage on `C119` low, and `C120` keeps `U23` off long enough to empty it. That is simulated, not measured. TI gives no limits for the times inside `U23`.

**Limits, including measuring error: `TP5` never above 5.25 V, `TP6` never above 3.60 V.**

How to read a peak: read the quiet level with a good meter. On the scope, with DC coupling, small volts per division and the trace shifted down, read how far the peak stands above the quiet line. Add both. Add the meter error, the scope error of the small step, and half of the noise band. AC coupling gives wrong peaks here.

The scope check of section 3 must have passed. Otherwise do not start.

1. **Switch-off.** Interrupter in the plus wire, 8.5 V, off time 20 ms. Probes on `C119` pad 1 and `R157` pad 1. Trigger on the falling edge of `R157` pad 1. When `U23` switches off, `R157` pad 1 drops in one sharp step from about 1.3 V to below 0.3 V. This must happen **at most 3 us after `C119` begins to fall**.

   Write down how fast `C119` falls, too. With 47 nF, 0.21 V per us means 10 mA. This number only helps to find a cause. A fast fall is no pass, and a slow fall is no failure. The probe lowers the level of `C119` to about 1.7 to 2.4 V. That is normal.

2. **Switch-off moment t0.** It is the time from the opening of the supply to the sharp step at `R157` pad 1. Now trigger on the **falling edge of the pulse source**: that is the moment the supply opens. Use the `EXT TRIG` input of the scope, or move the probe from `C119` to the pulse source. Find t0 at **8.0, 8.5 and 9.0 V** and write all three down. The model gives 0.13 to 0.9 ms, depending on supply and load. `TP20` starts to drop away from `SW1` pin 2 at the same moment.
3. **Hold time.** Probes and trigger as in step 1 again, infinite persistence. Now the supply returns right after the switch-off: sweep the off time from t0 - 10 us to t0 + 60 us in steps of 2 us, three shots each. Do this at **8.0, 8.5 and 9.0 V**, each time with the t0 of that voltage. Every time `U23` switches off:

   | Point | Must be |
   | --- | --- |
   | `R157` pad 1 | below 0.3 V within 3 us, then below 1.30 V for **40 to 110 us** |
   | `C119` pad 1 | below **0.5 V** when `R157` pad 1 passes 1.30 V again |

   Expected times below 1.30 V:

   | Supply | It returns at the switch-off | It returns 60 us later |
   | --- | --- | --- |
   | 8.0 V | 67 to 88 us | 94 to 106 us |
   | 8.5 V | 59 to 74 us | 89 to 98 us |
   | 9.0 V | 52 to 65 us | 85 to 93 us |

   So the time grows along the sweep. That is normal. About 600 us or more means that 47 nF sits in the place of `C120`.

   **Now take the probe off `C119`.** It must not be there in any later step. It lowers the level of `C119` and can hide the fault you are looking for.

4. **Fine sweep.** Trigger the scope on the rising edge of the pulse source, through its `EXT TRIG` input. That is the moment the supply returns. Infinite persistence, `TP5` and `TP6` on screen. Without such an input, put the pulse on one channel and do the sweep twice, once for `TP5` and once for `TP6`. Three shots each, one shot per second. The envelope on the screen is the result. Use **1 ms per division** for this sweep.

   **Then look at the slow part.** After a real switch-off the rails come back on a slow ramp, and a slow regulator can overshoot there, 70 to 120 ms after the supply returns. The sweep above cannot show it. Set **20 ms per division** and peak detect, and take three shots with an off time of t0 + 100 us and three with 20 ms. The same limits count.

   | Off time | Step |
   | --- | --- |
   | t0 - 20 us to t0 + 20 us, once upwards **and once downwards** | 0.5 us or finer |
   | t0 - 50 us to t0 + 100 us | 2 us |

   Write down the longest real off time at which `U23` stayed on and the shortest at which it switched off. After a real switch-off both rails go down and come back slowly.

5. **Coarse sweep.** Off times 20, 50, 100, 200 and 500 us, 1, 2, 5, 10, 20, 50 and 100 ms. Five shots each with 1 ms and five with 20 ms per division.
6. Do steps 2, 4 and 5 at **8.0, 8.5 and 9.0 V**, each time **without and with load**. For step 2 only the probe on `R157` pad 1 is needed. Load: 330 ohm from `TP5` to `TP1` and 680 ohm from `TP6` to `TP1`, together about as much as a running `U1`. t0 changes with voltage and load, so find it again each time. One set takes about 15 minutes.
7. **Real contacts.** Without the interrupter, pull and push the 4 mm plug 20 times, ten times with 1 ms and ten times with 20 ms per division. Then lower the supply slowly from 8.5 to 5 V and back, five times.
8. **Base only: an expansion that connects.** In the stack a loose `J18` contact connects the input capacitor of the expansion to a running base. Imitate it at 8.5 V, without and with load. Switch off. Connect the red lead straight to the supply again. Take the 100 uF off the interrupter, connect its supply side to the wire at `SW1` pin 2 and its ground to `TP1`, and let it switch a 1 uF capacitor with 10 kohm in parallel to ground. Ten shots with off times of 1, 10 and 100 ms. The other half of this event, an expansion that loses its supply, is what steps 1 to 7 do on the expansion board alone. An expansion that is cut off while a powered base stays connected to its other pins is **not covered**.

| Result | Next |
| --- | --- |
| Steps 1 and 3 inside their limits, and all peaks inside the limits | Gate F-01 passed for this board |
| Step 1 or 3 outside its limits | Stop. Look at `C120` first: 4.7 nF, across `R157`, both joints good. If it is right, stop and ask for a review |
| A peak above a limit | Stop. **No `U1` on this board.** Save the pictures and ask for a review |
| A peak on the slow ramp, 70 to 120 ms after the return | The regulators recover slowly. Inside the limits: write down its height. Above a limit: stop and ask for a review. `C120` cannot cure this |

Do not try other values for `C119`, `C120` or `R166`. No other value has been approved, and a new value can hide one fault and make another.

### A5. Reverse voltage at the regulators

Switch off. Remove the parts of step 8, and put the interrupter with its 100 uF back into the red supply lead. First put both probes on `TP5` and note the difference between the channels. Then use 20 ms interruptions and a normal switch-off, with and without load.

| Between | Limit, including measuring error |
| --- | --- |
| `TP5` minus `C20` pad 1 | +0.25 V |
| `TP6` minus `C22` pad 1 | +0.25 V |

### A6. Finish

Take off all hooks, wires and loads. Clean the pads. Repeat the readings marked 1.5. File the record. Only now may stage 2 begin.

## Test B: base logic and clock, before `U1`

After stage 3. Keep the powered time below ten minutes: while `U1` is missing, one input of `U15` is open. Clamp the board upright as in section 2.

1. Readings marked 3.7.
2. **Without a partner.** 8.5 V, limit 100 mA. `TP8` must be above 3.0 V, `TP9` low, and the clock at `TP2` must stand still. The base waits for an expansion.
3. Switch off. Solder a short piece of bare wire across the two pads of `R107`, at (107.5, 116.0) and (107.5, 117.8) on the top side. `R107` is empty on the base. The bridge does the same as the wire in `J18` will do later: it tells the base that it may run. Pad to pad must read below 1 ohm. Put nothing into the bare holes of `J18`: a loose wire there can fall onto the supply, and solder would block the socket.
4. 8.5 V, limit 100 mA. Expected current about 39 mA.

| Check | Must be |
| --- | --- |
| `TP5`, `TP6` | 4.890 to 5.110 V, 3.224 to 3.376 V |
| `C106` pad 1 | 1.2444 to 1.2556 V |
| `TP8`, `TP9` | above 3.0 V |
| `TP2` | 2.048 MHz clock |

5. **Stop test.** While the board runs, hold a 22 kohm resistor across `R103` on the underside. Its two pads are the fast 5 V monitor and ground. `TP8` and `TP9` must go low and the clock at `TP2` must stop. Take it away: the board must come back by itself. Do the same at `R128`, the 3.3 V monitor. This replaces pulling on the rails, which would be dangerous.
6. Switch on 20 times, with 5 s off in between. `TP8` and `TP9` must come up every time.
7. Switch off, take the bridge off `R107` and clean both pads. `J18` hole 5 to hole 8 must read 10.29 to 10.75 kohm again. A forgotten bridge reads about 0.9 kohm.

RC2 also asked for a slow rise of the supply, to see at which 5 V level `TP8` comes up. That no longer works, because `U23` switches the board on at once. The margins of `U9` and `U13` are only checked by step 6 and by the reading of `TP5`.

## Test C: base alone with the controller

After stage 6, with the finished carrier and cables. The base stands on its spacers, as in ASSEMBLY section 6. From C2 on, the wire from `J18` hole 5 to hole 8 is in and the dummy source with its divider is connected. BIAS is off.

### C1. Cold

1. Readings marked 5.3 and 6.3, without the wire and without the dummy source. Then put the wire in and take the readings marked `wire`. All 131 checks of [continuity_test.csv](harness/continuity_test.csv).
2. The USB rule, both directions, with part E of that list.
3. Host feed: do the check in HARNESS section 4 with the module out of the carrier. It must read 4.75 to 5.25 V before the module goes in.

### C2. Power, still without firmware

| State | Must be |
| --- | --- |
| EEG on, host off | Rails good, `TP8` and `TP9` high, `TP10` low |
| Host on, EEG off | `TP5` and `TP6` below 0.3 V, `TP10` low |
| Both on | About 39 mA from the EEG supply, `TP10` low because `IF_EN` is low |

### C3. Start, needs firmware

1. CS1 and CS2 high, the other outputs low, `IF_EN` low. Watch for falling edges on GPIO1, 2 and 8.
2. `IF_EN` high. Wait up to 1 s for `RUN_OK`, then 35 ms without a fall.
3. PWDN high, RESET high. **Wait 10 s.** VCAP1 needs up to 9.7 s to charge its 100 uF. Measure `C24` pad 1: above 1.1 V. Only then go on, because the reset counts only after that.
4. RESET low for 10 us, high, wait 50 us. Send SDATAC.
5. ID register: `(ID & 0x1F) == 0x1D`. The upper three bits are the revision and may have any value. Slot code in GPIO4 and GPIO3: `01` on the base, `10` on the expansion.
6. CONFIG1 = 0x96, CONFIG3 = 0xE8 (internal reference on, BIAS off). Wait 1 s.
7. Measure `C42` pad 1: 4.455 to 4.545 V.
8. START high. The first DRDY comes after 16.0 ms, then one every 4 ms. EEG current at most 53 mA.

### C4. SPI, needs firmware

Mode 1, **1 MHz**. No other speed is released. This test decides, not the scope picture.

1. Write changing patterns to the channel registers and read all 24 registers, 100,000 times. That is about 21 million clocks. **No wrong bit is allowed.**
2. Read the ID with both sampling points of the controller, at the falling edge and half a clock later. Both should work at 1 MHz.
3. Record 10 minutes. Every status word must start with `C`, with a constant slot code. Every DRDY period must be 4 ms. A period that is 0.49 us short means a false master clock.

After one error: stop, then look at `R153` pad 1 and `R144` pad 1.

### C5. Starts and switch-off

1. 20 starts, all complete, all values inside the limits. If you can, repeat at 10 and 40 degrees C. If not, write "room temperature only".
2. Reverse voltage at switch-off with the ADC running: the two pairs of A5, and `C42` pad 1 minus `TP5`. Limit +0.25 V, including measuring error.

### C6. Stop while recording, needs firmware

Connect `TP8` to `TP1` through a 100 ohm resistor while the base records. This does exactly what the monitors do: they can only pull this line low. One probe on `TP8`, the other on the signal.

| Signal | Must be |
| --- | --- |
| Clock at `TP18` | stops within 5 us |
| `RUN_OK` at `TP10` | falls within 10 us |
| `TP9` | low |
| Recording | ends with a mark. Nothing from the disturbed time is kept |

An ordinary probe on `TP18` is allowed here, because only the stop counts. After the resistor is gone, a clean start must work.

## Test D: expansion alone

After stage 6 and before it meets a powered base. The aim is only: no damage, right rails, working supervisors. Everything that needs a clock or a chip select is tested in the stack.

1. Readings marked 5.3 and 6.3. Put the J18 test plug in. `SW1` pin 2 to `TP1` must still read 60.1 to 62.5 kohm.
2. Supply lead with the diode, 8.5 V, limit 100 mA. Expected current 24 to 28 mA.

| Check | Must be |
| --- | --- |
| `TP5`, `TP6` | 4.890 to 5.110 V, 3.224 to 3.376 V |
| `C106` pad 1 | 1.2444 to 1.2556 V |
| `TP8` | above 3.0 V |
| `TP9` | low, because no base is there |

3. Clamp the board upright as in section 2. Stop test at `R103` and `R128` as in Test B: `TP8` goes low and comes back.
4. 20 starts. `TP8` comes up every time.
5. Switch off, wait, take the plug and the lead away.

## Test E: stack

Joined as in ASSEMBLY section 7. The wire is out. Gap and the readings marked `stack` are in order.

1. **Power.** Host on, then EEG 8.5 V with limit 200 mA. `TP5`, `TP6`, `TP8`, `TP9` right on **both** boards. About 67 mA. If the expansion does not start, look for the forgotten wire first.
2. **Reference.** `TP7` on both boards reads the voltage of S within 10 mV.
3. **Start** as in C3, for both chips. Slot codes `01` and `10`. 79 to 93 mA while both run. `C24` and `C42` of the expansion lie between the boards, so do not measure there. Let its chip measure its own supply instead: channel 1 register = 0x03 (input MVDD, gain 1). The reading, converted with 4.5 V, must be half of `TP5` within 2 %. That is only possible if its 4.5 V reference is right. Do the same on the base, where `C42` was measured too.
4. **SPI** as in C4 for **each** chip, once at 8.0 V and once at 9.0 V.
5. **Equal timing (P-04).** Both DRDY edges of a pair lie within 1.5 us, including the error of the time stamp. Both chips get the same START edge.
6. **SPI pauses.** At least 3 us from the last clock edge to CS high, 2 us CS high before the same chip is read again, 1 us between two chips, 3 us of silence on both sides of DRDY.
7. **Ten minutes** with Wi-Fi off, then with Wi-Fi sending. No wrong status word, no missing sample, no fall of `RUN_OK`.
8. **20 starts**, all complete. `TP5`, `TP6`, `TP8` and `TP9` right on both boards. Reverse voltages as in C5, on the base only.

Do not repeat interruptions on a stack with `U1` fitted. Do not loosen `J18` under power.

## Test F: protection (P-03, P-05, P-09)

| Step | Do this | Must happen |
| --- | --- | --- |
| F1 | `TP8` of the **expansion** to its `TP1` through 100 ohm while the stack records | Both `TP9` low. `RUN_OK` falls within 10 us, the clock at `TP2` stops within 5 us. The recording ends with a mark. Nothing from the disturbed time is kept |
| F2 | The same at `TP8` of the **base** | The same, with one difference: only the base's own `TP9` goes low. `TP9` of the expansion stays high, because its own rails are good |
| F3 | EEG supply off while recording | `RUN_OK` falls, recording ends. Reverse voltages on the base at most +0.25 V |
| F4 | Host supply off while recording | Buffers off, both chip selects high, no damage. After switching on, a clean start |
| F5 | Pull the `RUN_OK` wire | The controller reports "not ready" and stops |
| F6 | Wrong order: EEG supply first, then host | No current limit, clean start |

`TP8` and `TP1` of the expansion are at its right edge. Reach them from the side. The next point is `TP6` with 3.3 V. Through 100 ohm a slip does no damage there. The monitors themselves were tested on each board alone, in Tests B and D.

After a fault: outputs safe, `IF_EN` low, at least 250 ms of rest, at most three automatic retries, never the same recording.

## Test G: noise, Wi-Fi and BIAS

Do this test twice: with the base alone after Test C, and with the stack after Test F. Step 4 needs the stack.

Gain 12, 250 samples per second, 60 s per recording, noise from 0.5 to 40 Hz.

1. **Inputs at S, BIAS off, divider on.** Note noise, offset and the share that all channels have in common. About 0.5 uV rms is expected.
2. **200 kohm** in place of 10 kohm, one channel at a time.
3. **Wi-Fi** off, idle, sending all the time, sending in bursts. Compare with step 1.
4. **Base against expansion.** Compare noise and offset of equal channels.

**BIAS**, last of all. Take the divider and the 1 uF off, put 100 pF from S to `TP1`, plug in the BIAS lead. Probe on `R20` pad 1. Only the base drives BIAS. On the expansion it stays off.

| Step | Setting | Must be |
| --- | --- | --- |
| G5 | CONFIG3 = 0xEC, no sense inputs | `R20` pad 1 at half of `TP5`, within 0.1 V |
| G6 | 5 Hz square wave, 2 V peak to peak, through 10 Mohm into S. Sense 1, 2, 3, then 6 **complete pairs** (0x01, 0x03, 0x07, 0x3F in both sense registers) | Step about -0.185 V with 6 pairs, within 15 %. Overshoot at most 10 %. Quiet within 5 ms |
| G7 | Stress: 200 kohm for REF and BIAS, 1 nF from `J10` to ground. **Afterwards** take the 1 nF off and put the 10 kohm back | Overshoot at most 25 % |
| G8 | S pulled to 5 V, then to ground, through 10 kohm, then released | Back at half within 3 ms |
| G9 | 50 Hz sine, 2 V peak to peak, through 10 Mohm. 200 kohm on channel 1. Compare 0 and 6 pairs | 16 to 21 dB less on one board, 12 to 18 dB in the stack |
| G10 | Generator off, 10 kohm in every lead again, 60 s | Not more than 10 % noisier than step 1 |

If the overshoot is above 10 %, fit `R20` = 150 kohm and repeat from G6. If it rings without end or sits at a rail, switch BIAS off and stop.

## Later: rules for the recorder

These are requirements for the firmware. The [firmware](../firmware/neuronic_s3/README.md) was written for them and has never run on real hardware.

1. Safe outputs first, `IF_EN` last. Watch the falling edges of both DRDY lines and of `RUN_OK` separately.
2. Every sample pair needs exactly one new DRDY edge per chip, at most 1.5 us apart, and two separate reads. Missing edge: stop after 50 us, never accept.
3. Keep raw signed 24-bit values, three status bytes per chip, counters, time stamps, settings and every gap in the transfer. Acquisition and Wi-Fi use separate queues.
4. Hold each sample back for at least 16.05 ms before it counts as good: four periods plus 50 us. Use 20 ms. When `RUN_OK` falls, throw away everything that overlaps. If the start of the fault is not known, throw away the whole recording.
5. Never send commands to `U1` without a running clock.
6. Test this with replayed data: stale samples, a missing chip, late DRDY, timer overflow, full Wi-Fi buffers.

## Numbers in one place

| Quantity | Value | Kind |
| --- | --- | --- |
| Operating range of `U1` | AVDD 4.75 to 5.25 V, DVDD up to 3.60 V, AVDD minus DVDD -2.1 to 3.6 V | TI |
| Limit of damage of `U1` | AVDD 5.5 V, DVDD 3.9 V | TI |
| `U9` gives a clean "good" between | 4.8816 and 5.1116 V. That is only 8.4 and 1.6 mV outside the allowed 4.890 to 5.110 V | calculated |
| `U13`, fast 5 V monitor | trips at 4.781 to 4.872 V, clears at 4.790 to 4.881 V. Over the full temperature range it can clear as late as 4.904 V, 14.4 mV above the lowest allowed 5 V | calculated |
| `U13`, fast 3.3 V monitor | trips at 3.098 to 3.154 V, clears at 3.103 to 3.159 V | calculated |
| `U18`, slow 3.3 V monitor | trips at 3.018 to 3.142 V, holds for 130 to 270 ms | TI |
| Current that flows before `U1` does anything | 27 mA on the base, 24 mA on the expansion | calculated |
| Start | both rails up within 180 ms, peak below 100 mA per board | model |
| `C120` holds `U23` off after a switch-off | at least 54 us at 9.0 V, 43 us with a part that is 20 % too small | model |

## What this plan does not prove

- **An expansion cut off while a powered base stays connected.** Test A tests each board alone. In one model example without `C120` this case also gave a dangerous peak. Joining and separating boards under power stays forbidden.
- **How `U23` ages, and how it behaves outside room temperature.** Test A shows one chip on one day.
- **Rail dips of any depth and length at `U1`.** RC2 asked for a matrix of about 7.7 million cases. Nobody can do that by hand. Tests A, B and F check interruptions and the monitors instead. Short dips inside a rail stay untested.
- **A single open contact in `J18` or `J19`.** It is only calculated, in the contact fault check.
- **The expansion while its ADC runs.** `C20`, `C22`, `C24` and `C42` lie between the boards then. Its reference is only checked through the supply reading of Test E, and its reverse voltages only in A5, without `U1`.
- **The start of `U1` with CS high.** TI's section 11.1 asks for low inputs at start-up. `R86` holds CS high so that `U15` stays off. This conflict is open.
- **The clock edge at `U1` pin 40.** This is the SPI clock. It can step back by up to 0.57 V in the fast corner. Only C4 or a probe below 1 pF can judge it.
- **Other temperatures**, unless you did them in C5.
- **Safety on a person.** The boards have no isolation. No test here changes that.
