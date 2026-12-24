# Decisions of the firmware core

**Nothing here has run on a board yet.** Each line: what, and why this side is the safe one. "Check" marks those that the lead should look at.

## Limits

| # | Decision | Reason |
| ---: | --- | --- |
| 1 | A period is checked twice: within 32 ticks of 4000 us, and within 19 ticks of the **quiet period**. That is the mean of three periods in the start sequence, measured without any SPI. **Check** | One lost master clock is 39 ticks. Both crystals together may be 29 ticks wrong, so a single limit either refuses good boards or hides a lost clock. The quiet period removes the crystals. It also finds an SPI line that adds one false clock in **every** period. A mean of the periods just before, as in the first version, hides exactly that (found by the council). Calculation in `neu_limits.h` |
| 2 | A clock lost between START and the first edge is not found | The time of START is only known to some microseconds. The values are not affected, all edges only come 0.49 us later. If one chip of a pair loses it, the skew grows by 39 ticks and stays below its limit |
| 3 | Skew limit 118 ticks, not 120 | BENCH E5 says 1.5 us **including** the error of the time stamps, SPEC A3 says only 1.5 us. BENCH is stricter |
| 4 | Module crystal assumed as +/-40 ppm. **Check** | No value is published for the ESP32-S3-Zero. If a real module is worse, good recordings stop with PERIOD. They are never silently wrong |
| 5 | Supply limits 4646 to 5365 mV and 3063 to 3545 mV | BENCH limits, widened by 5 %. The chip reads its supplies with 2 % error, but that is only a typical value, and its reference adds 1 %. With 2 % alone a good board could be locked out (found by the council). The meter at TP5 and TP6 decides, this only finds gross errors |
| 6 | The first edge may be 50 us away from its calculated time | START has only a software time |
| 7 | Two more edges after START low are normal, three are a fault | The data sheet lets the running conversion finish, and one more if START falls just before an edge |

## Start and faults

| # | Decision | Reason |
| ---: | --- | --- |
| 8 | The 10 s wait for VCAP1 has no override, not even in a debug build | `_Static_assert` in `neu_limits.h` |
| 9 | Faults of identity, registers and supplies never start again by themselves. **Check** | They do not pass, and repeating them stresses the ADC. SPEC F2 says "at most three" |
| 10 | The three new starts count from the last `WAKE` or `START`, not from the last good minute. **Check** | A board that fails once per hour stays off after the fourth time, so somebody looks at it |
| 11 | A new start must find the same number of boards | Otherwise a recording goes on with fewer channels |
| 12 | "No expansion" needs two signs: all four bytes from CS2 are 0 (ID and GPIO, each read twice), **and** `DRDY2` is low. Anything else that is not a healthy expansion is a fault. After `WAKE 1`, or a new start with one board, the bytes are not judged: without a valid ID there is no second ADC | `R112` holds `DRDY2` low without an expansion, and a healthy one holds it high here. `WAKE 2` demands two boards |
| 30 | Before each read of CS2 the base is read, register LOFF. Its last bit is 0 | RC3.1 has **no pull-down on `SPI_MISO`**, only 5 Mohm inside `U4`. The last bit of the base stays on the line for a time that nobody has measured, about 0.1 ms by calculation. After a 1 a single healthy board was refused (found by the council, confirmed in the netlist, then in the board model). Now a 0 stays there, however long it takes |
| 31 | With one board, `DRDY2` is not captured any more after the start | Nobody drives this line, so a disturbance on it must not end a recording |
| 13 | `RUN_OK` low without an edge from the interrupt: wait 50 us for it, then RUN_OK_LOW, and the **whole** recording is marked invalid | BENCH rule 4: the start of the fault is not known |
| 14 | GPIO2 low at start needs a person, GPIO2 low in a sample may start again | SPEC A6b |
| 15 | If two faults come together, `RUN_OK` is reported. If an edge is missing and the capture counted a lost one, EDGE_LOST is reported | It is the cause of the others |
| 16 | An SPI error or a late read ends the recording. No second try | SPEC A3: never repeat a sample |
| 17 | In SPITEST a wrong bit is counted and the test goes on. Only if a register other than CH1SET to CH6SET is wrong twice, the board goes off | The test must be able to count errors, but BIAS or clock settings must not stay wrong |
| 28 | After any other fault the core waits 20 us for a fall of `RUN_OK` before it names the cause | Found by the run against the board model: a failing supply disturbs DRDY 2 us before `RUN_OK` falls, and the report said "extra edge" instead of "supply". BENCH C6 allows 10 us. Also during the start: there a supply that fails for a moment looks like a wrong ID, which would lock the board |
| 29 | A wrong bit inside a channel value and a frame that the ADC repeats are **not** found | The ADS1299 sends no checksum. The register test C4.1 judges the SPI lines, and the PC program counts repeated frames |

## BIAS

| # | Decision | Reason |
| ---: | --- | --- |
| 18 | `BIAS ARM` gives a number, `BIAS ON` needs it within 30 s. Any other command except `HELLO` and `STATS` cancels it | A script or a stuck key cannot do it by accident |
| 19 | `MODE` keeps BIAS as it is | G9 compares modes with BIAS on. Start, `WAKE`, `SLEEP` and every fault switch it off |
| 20 | SUPPLY and SPITEST are refused while BIAS is on | They change the inputs |

## Data

| # | Decision | Reason |
| ---: | --- | --- |
| 21 | Synthetic data is marked twice: a flag in every packet, and `SYN` instead of the status bytes | One lost mark is not enough to take it for a measurement |
| 22 | A full sample queue loses the newest samples | SPEC C4b. A test drops 60 s of radio time and compares the first and last sample that were kept |
| 32 | 14 places of the note queue only for BEGIN, CONFIG and END | The most that can come while the radio is off: the running recording ends, and three new starts begin and end = 13 packets |
| 33 | After a fall of `RUN_OK` the whole recording is marked invalid if a released sample lies less than 16.05 ms before it | BENCH rule 4. It can only happen if the interrupt reports late, because the pin is checked before each release |
| 34 | `STOP` and `SLEEP` read one more sample before START goes low | Its checks find what went wrong while the command was waiting. Before, a dead clock or overwritten samples could end as "stopped by command". Found by the adversarial tests |
| 35 | One added and one lost master clock inside the same conversion are not found | The period is exactly right again. The sample is off by one of 8192 clocks, which nobody can measure |
| 23 | STATS is left out while 4 or more other packets wait | The counters only grow. In a minute without radio they would take the places of BEGIN and CONFIG after a new start |
| 24 | Counters stop at their maximum. A recording ends before its sample number overflows, after 198 days | Nothing ever starts again at 0 |
| 25 | GPIO1 differences are counted for recorded samples only | So `marker_differs` can be compared with `samples_read` |

## SPI

| # | Decision | Reason |
| ---: | --- | --- |
| 26 | Normal sampling point is half a clock after the falling edge | The SPI hardware of the ESP32-S3 cannot do otherwise (SPEC B2). Until 2026-12-24 the core asked for the falling edge. In SPITEST `id_good` is the falling edge and `id_good_late` the normal point. The layout did not change |
| 27 | CH7SET, CH8SET, LOFF_STAT and GPIO are never written. CH7SET and CH8SET are read and shown but not judged at the start | These channels do not exist on this chip, and TI does not say what they read back. In SPITEST they must always read the same |

## The ESP32-S3 part

| # | Decision | Reason |
| ---: | --- | --- |
| 40 | `RUN_OK` has its own interrupt of level 5 in assembly, 20 instructions in RAM | ESP-IDF and FreeRTOS block levels 1 to 3 in every critical section, for up to some 10 us. Level 5 is only blocked by our own two short sections (about 20 instructions). The capture interrupt (level 3) does the same again and adds the time stamp |
| 41 | IF_EN and START high, and the start of each SPI transfer: last look at the latch with all interrupts off | Otherwise `RUN_OK` could fall between the look and the write, and the write would switch the board on again |
| 42 | SPI registers are written by our code after ESP-IDF has set up the hardware | The driver cannot look at the latch right before the clock and has no time limit when it polls. SPEC B2 speaks of a second device handle: here the mode is one register bit, changed between the two parts |
| 43 | The queue holds 2520 samples, 10.08 s | Test G3 needs 10 s without radio. More would take memory that Wi-Fi may need. The core therefore accepts any size, not only powers of two |
| 44 | The connection has one client, the first one | A forgotten window must not end a recording. A dead one is dropped after 3 to 10 s |
| 45 | A broken network leads to the own access point, which then stays | If the module went back and forth, nobody could work with it. The next restart tries the network again |
| 46 | The name of a joined network is only shown over USB | Recordings keep every byte from TCP, and people share them |
| 47 | Names and passwords pass unchanged, as UTF-8 | Phones and routers do the same. Refusing Cyrillic names would lock out real networks |
| 48 | Every new connection gets the last pattern report again | The end of a radio pause can come when nobody is connected. Without it the block of Test G3 is lost |
| 49 | Own password: 16 characters of 31, made at the first start while the radio runs | 79 bits. ESP-IDF says the generator is only truly random then |
| 50 | WPA2 for the own access point | Every computer can use it, and with this password it is not the weak point |
| 51 | Logs of ESP-IDF are switched off | They would get into the packets on USB. Problems are reported in packets |
| 52 | The panic text does go to USB | The reader skips it, and it is the only trace of a crash |
| 53 | No PSRAM, no code from outside ESP-IDF, no mDNS | One program for both versions of the module, fewer pins in use, less that can fail |

## Changes to `neuronic_hal.h`

Only comments. The HAL of the ESP32-S3 must do this, because the core relies on it:

1. `spi_transfer` checks the latch right before the first clock and refuses then. It has its own time limit.
2. `fault_latched` stays true until `fault_clear`. While it is true, the HAL must not set `IF_EN` or START high.
3. `capture_arm` clears old events of the named sources only. A disarmed `RUN_OK` gives no event, no latch and no change of pins.
4. `capture_wait` returns within some microseconds of an edge. Waiting for a 1 ms tick of the operating system is too coarse.
5. Time stamps and `now_ticks` use the same 64-bit time.
6. `NEU_SAMPLE_FALLING_EDGE` is used for exactly one kind of transfer: RREG of the ID, 3 bytes.

## Test method

`test_stack.c` runs the core against the independent model in `test_host/sim`: whole sessions, and 26 kinds of faults at random moments. 12 mistakes that the lead planted in the core were all found by it, and later 14 of 15 more in the repairs after the first council round (decisions 1, 12, 30, 31 and the end of a recording). The one that was not found changes nothing: the second look at `RUN_OK` in `stopping()` is covered by the one before SDATAC. For the repairs after the second verdict (decisions 5, 15, 28, 32, 33, long lines, `BIAS ARM`, `SPITEST ID`) 15 mistakes were planted. Three were missed at first, so three tests were added, and now all are found.

`test_stack.c` also tries 15 decay times of `SPI_MISO` from 0 to "for ever", and one false clock in every period with five pairs of crystal errors.

82 deliberate errors were put into the core, one at a time. The tests noticed 75. The other 7 change nothing that can be seen:

- two checks for `RUN_OK` during the start cover each other, and removing one leaves the other (2)
- a second edge that is far too late is refused as SKEW or PERIOD if its own check is gone (1)
- the first edge that is too late already runs into the time limit of the wait (1)
- the first fault wins anyway, because every function returns after it (1)
- which of the two edges counts as the first matters by at most 1.5 us (1)
- the memory order of a queue index cannot be tested on a PC processor. The code uses the strict one (1)

This list is from the author of the core. SPEC section 3 asks for the same by somebody else.
