# Decisions of the firmware core

**Nothing here has run on a board yet.** Each line: what, and why this side is the safe one. "Check" marks those that the lead should look at.

## Limits

| # | Decision | Reason |
| ---: | --- | --- |
| 1 | A period is checked twice: within 32 ticks of 4000 us, and within 19 ticks of the mean of up to 16 periods before. **Check** | One lost master clock is 39 ticks. Both crystals together may be 29 ticks wrong, so a single limit either refuses good boards or hides a lost clock. The mean removes the crystals. Calculation in `neu_limits.h` |
| 2 | A lost clock in the very first period is found one period later | There is no mean yet. The samples are still held back, so none gets out |
| 3 | Skew limit 118 ticks, not 120 | BENCH E5 says 1.5 us **including** the error of the time stamps, SPEC A3 says only 1.5 us. BENCH is stricter |
| 4 | Module crystal assumed as +/-40 ppm. **Check** | No value is published for the ESP32-S3-Zero. If a real module is worse, good recordings stop with PERIOD. They are never silently wrong |
| 5 | Supply limits 4792 to 5212 mV and 3160 to 3444 mV | BENCH limits, widened by the 2 % error of the chip's own reading. The meter at TP5 and TP6 decides, this only finds gross errors |
| 6 | The first edge may be 50 us away from its calculated time | START has only a software time |
| 7 | Two more edges after START low are normal, three are a fault | The data sheet lets the running conversion finish, and one more if START falls just before an edge |

## Start and faults

| # | Decision | Reason |
| ---: | --- | --- |
| 8 | The 10 s wait for VCAP1 has no override, not even in a debug build | `_Static_assert` in `neu_limits.h` |
| 9 | Faults of identity, registers and supplies never start again by themselves. **Check** | They do not pass, and repeating them stresses the ADC. SPEC F2 says "at most three" |
| 10 | The three new starts count from the last `WAKE` or `START`, not from the last good minute. **Check** | A board that fails once per hour stays off after the fourth time, so somebody looks at it |
| 11 | A new start must find the same number of boards | Otherwise a recording goes on with fewer channels |
| 12 | All four bytes 0 from CS2 (ID and GPIO, each read twice) mean "no expansion". Anything else that is not a healthy expansion is a fault | U4 has pull-downs, so an open line reads 0. `WAKE 2` demands two boards |
| 13 | `RUN_OK` low without an edge from the interrupt: wait 50 us for it, then RUN_OK_LOW, and the **whole** recording is marked invalid | BENCH rule 4: the start of the fault is not known |
| 14 | GPIO2 low at start needs a person, GPIO2 low in a sample may start again | SPEC A6b |
| 15 | If two faults come together, `RUN_OK` is reported | It is the cause of the others |
| 16 | An SPI error or a late read ends the recording. No second try | SPEC A3: never repeat a sample |
| 17 | In SPITEST a wrong bit is counted and the test goes on. Only if a register other than CH1SET to CH6SET is wrong twice, the board goes off | The test must be able to count errors, but BIAS or clock settings must not stay wrong |
| 28 | After any other fault the core waits 20 us for a fall of `RUN_OK` before it names the cause | Found by the run against the board model: a failing supply disturbs DRDY 2 us before `RUN_OK` falls, and the report said "extra edge" instead of "supply". BENCH C6 allows 10 us |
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
| 23 | STATS is left out while 4 or more other packets wait | The counters only grow. In a minute without radio they would take the places of BEGIN and CONFIG after a new start |
| 24 | Counters stop at their maximum. A recording ends before its sample number overflows, after 198 days | Nothing ever starts again at 0 |
| 25 | GPIO1 differences are counted for recorded samples only | So `marker_differs` can be compared with `samples_read` |

## SPI

| # | Decision | Reason |
| ---: | --- | --- |
| 26 | Normal sampling point is half a clock after the falling edge | The SPI hardware of the ESP32-S3 cannot do otherwise (SPEC B2). Until 2026-12-24 the core asked for the falling edge. In SPITEST `id_good` is the falling edge and `id_good_late` the normal point. The layout did not change |
| 27 | CH7SET, CH8SET, LOFF_STAT and GPIO are never written. CH7SET and CH8SET are read and shown but not judged at the start | These channels do not exist on this chip, and TI does not say what they read back. In SPITEST they must always read the same |

## Changes to `neuronic_hal.h`

Only comments. The HAL of the ESP32-S3 must do this, because the core relies on it:

1. `spi_transfer` checks the latch right before the first clock and refuses then. It has its own time limit.
2. `fault_latched` stays true until `fault_clear`. While it is true, the HAL must not set `IF_EN` or START high.
3. `capture_arm` clears old events of the named sources only. A disarmed `RUN_OK` gives no event, no latch and no change of pins.
4. `capture_wait` returns within some microseconds of an edge. Waiting for a 1 ms tick of the operating system is too coarse.
5. Time stamps and `now_ticks` use the same 64-bit time.
6. `NEU_SAMPLE_FALLING_EDGE` is used for exactly one kind of transfer: RREG of the ID, 3 bytes.

## Test method

`test_stack.c` runs the core against the independent model in `test_host/sim`: whole sessions, and 26 kinds of faults at random moments. 12 mistakes that the lead planted in the core were all found by it.

82 deliberate errors were put into the core, one at a time. The tests noticed 75. The other 7 change nothing that can be seen:

- two checks for `RUN_OK` during the start cover each other, and removing one leaves the other (2)
- a second edge that is far too late is refused as SKEW or PERIOD if its own check is gone (1)
- the first edge that is too late already runs into the time limit of the wait (1)
- the first fault wins anyway, because every function returns after it (1)
- which of the two edges counts as the first matters by at most 1.5 us (1)
- the memory order of a queue index cannot be tested on a PC processor. The code uses the strict one (1)

This list is from the author of the core. SPEC section 3 asks for the same by somebody else.
