# Pulse source for Test A4

This small program turns a bare ESP32-S3-Zero into the pulse source of the supply interrupter (BENCH sections 3 and A4). It drives one pin: **high = supply on**. A pulse takes the pin low for an exact time, so the supply is interrupted for that time.

> **Tested only as calculation and in build, never on a module.** The logic has PC tests and the project builds. Nothing here has run on hardware. No electrodes on people or animals: the boards have no isolation. Every powered step of the bench plan needs its own approval.

**The module carries this program only during Test A. Flash the EEG firmware again before Test C.** Do not put it into the carrier with this program on it.

## Wiring

| From | To |
| --- | --- |
| `GPIO4` of the module | 100 ohm, then the gate of the N-channel MOSFET |
| Gate of the N-channel MOSFET | 100 kohm to the supply minus (source of that MOSFET) |
| `GND` of the module | the ground pin of the board where the scope clips are (`TP1`, or `TP16`). **Nowhere else** |
| `5V`, `3V3`, all other pins | nothing |

```text
  computer ==USB== ESP32-S3-Zero
                     GPIO4 ----[100 ohm]----+---- gate    N-channel MOSFET
                     GND ---+               |             (rest: BENCH section 3)
                            |           [100 kohm]
                            |               |
                            |   supply minus+---- source ---- black lead ---- board
                            |                                                   |
                            +----------------------------------------------> TP1 (scope clips too)
```

**Where the pins are.** Count the pads from the USB end. On the 5V side they are `5V, GND, 3V3, 1, 2, 3, 4, 5, 6`: `GND` is the 2nd and `GPIO4` the 7th. The printed labels sit half a step off. If the `GPIO3` pin is already cut off for the carrier, `GPIO4` is the next pin after the stub.

**Why `GPIO4`.** It is on the header. It is not a strapping pin (0, 3, 45, 46), USB (19, 20), flash or PSRAM (26 to 37) or UART0 (43, 44, where the boot messages appear). It has no pull resistor after reset. The ESP32-S3 data sheet lists only a low glitch for it at power-up, which changes nothing on a pin that the 100 kohm already holds low. The EEG firmware uses it for `SCLK`, not for `IF_EN` or `START`. Sources: ESP32-S3 data sheet (pin tables, power-up glitches), [Waveshare schematic](https://files.waveshare.com/wiki/ESP32-S3-Zero/ESP32-S3-Zero-Sch.pdf), `HARNESS.md` section 1.

## USB ground: the risk and the safe way

The USB cable joins the ground of the computer, often mains earth, to the circuit. The scope clips are mains earth too. Two ground points on a board make a loop through the board and its supply lead. So, as in BENCH section 2:

- Both bench supplies float.
- **All** grounds, scope clips and the module's `GND`, go to **one** pin of **one** board.
- Never a ground clip on a supply or signal pin. Never lift the protective earth of an instrument.
- A laptop running on its battery, with nothing else plugged into it, adds no second earth.

## When the supply is off without a pulse

While the module has no power, is in reset or is being flashed, its pin floats and the 100 kohm holds the supply **off**. The program cannot change that. It drives the pin high within a fraction of a second after reset.

A serial program may reset the module when it opens or closes the port. So: **connect USB and open the terminal first, then switch the EEG supply on. Switch the EEG supply off before you close the terminal, unplug or flash.**

## Flashing

In an ESP-IDF v5.5.7 terminal, in this folder, with the EEG supply off:

```text
idf.py build
idf.py -p COM5 flash
```

Use your own port number. If flashing does not start: hold `BOOT`, press and release `RESET`, release `BOOT`, flash again, then press `RESET`.

**Terminal.** PuTTY: connection type Serial, your port, speed 115200. Under Terminal set "Local echo" and "Local line editing" to "Force on". Then you see what you type and Enter sends the line. (`idf.py monitor` resets the module when it starts.) Type `STATUS`: the answer starts with `OK`.

## Commands

One command per line, capitals or small letters. Every command gets one answer that starts with `OK` or `ERR`. Then every shot prints `SHOT 5/108 off=412.000 us HOLD` **before** it is made, one shot per second.

| Command | Does |
| --- | --- |
| `PULSE 500` | one pulse of 500 us (20 to 100000, up to 3 decimals) |
| `REPEAT 500 10` | that pulse 10 times (1 to 1000) |
| `T0 412.5` | stores the switch-off moment in us (70 to 99900). Forgotten at reset |
| `HOLD` | step 3: t0 - 10 to t0 + 60 in steps of 2 us, 3 shots each (108 shots) |
| `FINE UP`, `FINE DOWN` | step 4: t0 - 20 to t0 + 20 in steps of 0.5 us, 3 each (243 shots each) |
| `WIDE` | step 4: t0 - 50 to t0 + 100 in steps of 2 us, 3 each (228 shots) |
| `SLOW` | step 4: t0 + 100 us and 20 ms, 3 each |
| `COARSE` | step 5: 20, 50, 100, 200, 500 us, 1, 2, 5, 10, 20, 50, 100 ms, 5 each. Then it pauses for 20 ms per division, `NEXT` runs the list again (120 shots) |
| `SCOPE 1`, `SCOPE 100` | a pulse of 1 us or 100 us, once per second until `STOP`, at most 1000 times. Only for the scope check below, never with the interrupter |
| `CONTACT` | step 8: 1, 10, 100 ms, **10 each** (30 shots) |
| `PAUSE`, `NEXT`, `STOP` | hold, go on, end |
| `STATUS`, `HELP` | what is going on, list of commands |

If the terminal stops taking lines or USB goes away, the job is meant to end, so that no shot is made that you were not told about.

## How exact the time is

The hardware (RMT) makes the whole pulse. No task or interrupt can stretch it. Calculated, **not measured**:

| Source | Largest error |
| --- | --- |
| Rounding to the step of 0.025 us | 0.012 us (none for multiples of 0.025) |
| Start of the hardware | one step, 0.025 us |
| Crystal, if it meets Espressif's demand of 10 ppm | 0.001 us at 100 us, 0.01 us at 1 ms, **1 us at 100 ms** |

This is the time at the pin. The interrupter adds its own difference: **measure the real off time on the scope and write down the real time**, as BENCH says.

## Check without a board

Nothing connected but USB, the scope probe on `GPIO4` and its clip on `GND` of the module. Trigger on the falling edge.

1. The pin is high (3.3 V).
2. `PULSE 20`: low for 20 us.
3. `PULSE 100`, then `PULSE 100.5`: the second is 0.5 us longer.
4. `PULSE 100000`: low for 100 ms.
5. Single trigger on the **rising** edge, hold `RESET`, release: the pin is low, then goes high once, with no dips.

Write the results down. If one fails, do not use the module for Test A.

## Can your scope see a short peak?

BENCH section 3 asks for this proof before Test A: a pulse of 0.3 V and 1 us, once per second. The module can make it with two resistors. The interrupter and the board are **not** connected.

| From | To |
| --- | --- |
| `GPIO4` | 10 kohm, then the probe tip |
| Probe tip | 1 kohm to `GND` of the module |
| Ground clip of the probe | `GND` of the module |

1. The line rests at about 0.30 V (3.3 V x 1/11). Each pulse goes **down** to 0 V. So trigger on the falling edge, or use no trigger with persistence.
2. `SCOPE 1`, with 1 ms per division and the settings of the fine sweep. The pulse must appear every time with its full height, within 10 %. `STOP`.
3. `SCOPE 100`, with 20 ms per division. It must appear every time, too. `STOP`.
4. The same with the probe for `TP6`.

The probe (15 pF) and the resistors slow the edge to about 30 ns (calculated). That is short against 1 us.

## One session of Test A4

Before it: the scope check (above) and the interrupter test of BENCH section 3. The test runs on 330 ohm with `REPEAT 100 5`, `REPEAT 100.5 5`, `REPEAT 101 5`. A3 must be done.

Start: USB, terminal, `STATUS`, host supply if used, then EEG supply at 8.5 V.

1. **Switch-off** (probes on `C119` and `R157`): set the scope to a single picture (press SINGLE), then `REPEAT 20000 3`. Press SINGLE again before each repeat. In the 20 ms without supply `R157` falls a second time, slowly. In trigger mode NORMAL that would draw over the picture.
2. **t0** (trigger on the falling edge of the pulse): at 8.0, 8.5 and 9.0 V each: `REPEAT 20000 3`, read t0, write it down.
3. **Hold time**, at each of the three voltages: `T0 <t0 of this voltage>`, then `HOLD`. After the last one **take the probe off `C119`**.
4. **Fine sweep** (trigger on the rising edge of the pulse; `TP5`, `TP6`): 1 ms per division, `FINE UP`, `FINE DOWN`, `WIDE`. Then 20 ms per division and peak detect: `SLOW`. Without an external trigger input, do it twice, once for `TP5` and once for `TP6`.
5. **Coarse sweep**: 1 ms per division, `COARSE`. At `PAUSE`, set 20 ms per division, `NEXT`.
6. **All voltages and loads.** Six rounds: 8.0, 8.5, 9.0 V, each without and with load. Each round: `REPEAT 20000 3`, `T0 <new value>`, `FINE UP`, `FINE DOWN`, `WIDE`, `SLOW`, `COARSE`. About 15 minutes.
7. **Real contacts**: no pulse source.
8. **Base only**, wired as in BENCH step 8, without and with load: `CONTACT`.

End: EEG supply off, wait as BENCH section 2 says, then close the terminal.

**For A3 and A5.** For "supply off for 10 s, then on" (A3) hold `RESET` for 10 s and release; the terminal may need to be opened again. For the 20 ms interruptions of A5 use `REPEAT 20000 3`.

## Errors and cures

| You see | Cure |
| --- | --- |
| No port appears | Use a data cable. Try download mode (see Flashing) |
| Nothing answers | Close other programs that use the port, open it again, type `STATUS` |
| `ERR set T0 first` | `T0 <us>` with the value from step 2. After a reset it is gone |
| `ERR busy: STOP first` | A job runs or is paused: `STOP`, or wait for `DONE` |
| `ERR T0 must be 70 to 99900 us` | A sweep would leave the range. A t0 below 70 us is unexpected: stop and look for the cause |
| `ERR off time must be 20 to 100000 us` | Choose a value in the range |
| `ERR not a number ...`, `ERR shots must be 1 to 1000` | Digits and a point only: `PULSE 100.5` |
| `ERR unknown command, try HELP` | Check the spelling |
| `ERR bad line ...` | Odd characters or too long. Type it again; turn on local line editing |
| `ERR nothing is running`, `ERR not paused` | `PAUSE` and `NEXT` need a job |
| `STOPPED: the computer did not take a line ...` | The terminal was closed or hung. The last `SHOT` line may not have been made. Start the sweep again |
| `ERR output fault: press RESET` | The pulse hardware failed. The pin is held high. Switch the EEG supply off, press `RESET`. If it returns, do not use it |
| The supply does not follow | Check `GPIO4`, the 100 ohm and the ground wire. Run "Check without a board" |

## For developers

PC tests of the logic (parsing, limits, sweep lists typed from BENCH, conversion, random input), in this folder, with a recent `gcc` on the path: `mingw32-make -C test_host` (or `make`). `SEED=123` repeats a random run. The tests do not cover `main/main.c` and the boot hook: RMT, pin and USB can only be checked on a module. Not run in the QEMU emulator, which has no RMT, pins or USB serial.

Choices:

- RMT at 40 MHz with two memory blocks: the longest pulse fits, so nothing is refilled while it runs.
- A boot hook drives the pin high before the program loads.
- While the RMT takes over the pin, the pad is frozen high (`gpio_hold_en`), because ESP-IDF sets the rest level of a new channel without handing it to the RMT clock.
- Where BENCH leaves it open, the program takes more shots: `CONTACT` 10 for each off time. `COARSE` makes two passes, one for each time base.
- `NEXT` goes on after a pause.
