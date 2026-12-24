# What only the board can show

**Nothing here has run on a board yet.** The tests on the PC use a scripted board that was written from the same data sheet as the core. If the data sheet was misread, both are wrong in the same way.

| Point | Requirement | Bench step |
| --- | --- | --- |
| Start with real supplies, `RUN_OK` and VCAP1 | S1 | C3, C5.1 |
| Real ID, slot codes and GPIO bits `0x7F` and `0xBF` | S2, A6b | C3, E3 |
| One board alone: the open line `SPI_MISO` is not taken for an expansion | S2 | C3, first `WAKE` |
| No SPI edge while the master clock stands still | S3 | C6, F1 to F3 |
| DRDY high for only 1.95 us when a sample is not read (first four edges of the supply measurement): does this pulse reach GPIO8 and GPIO2? If not, the start ends with EDGE_MISSING | A2, A4 | C3, scope on DRDY |
| An expansion that is fitted but does not answer at all looks like no expansion. Test E therefore sends `WAKE 2`, Test C `WAKE 1` | S2 | C3, E3 |
| SPI without a wrong bit at 1 MHz | A1, B2 | C4.1, E4 |
| Both sampling points, and whether the falling edge is really sampled there | B2 | C4.2 |
| Pauses around CS and DRDY on the real lines | A5 | E6 |
| Time stamps of the capture hardware, skew of two real chips | A2, A3 | E5 |
| Period with the real crystals, false or lost master clocks | A4 | C4.3, E7 |
| Ten minutes without a fault, radio off and on | A8, C4c | C4.3, E7 |
| Time from the fall of `RUN_OK` to `IF_EN` low, see below | F1 | C6, F1 to F3 |
| Nothing of the disturbed time is kept | A7 | C6, F1 to F6 |
| Supply measurement of the chip against a meter | S1, B3 | E3 |
| BIAS on the real output | B1 | G5 to G10 |
| Noise with radio off, idle and sending | C4, C4b | G3 |
| Pins during reset, flashing and brown-out | P3, P5 | HARNESS section 6 to 10, BENCH C3 |
| Pull-downs and glitch filters really on, weakest drive on all outputs | P3 | C1, C2 |
| `hal.c` and `wifi.c` as a whole: the emulator has none of this hardware | A2, B2, F1, C1 | SELFTEST, then C3 |
| Free memory with Wi-Fi running under load | Q1 | `WIFI STATUS`, key `health`, after E7 |
| Whether the watchdog timers fire: the emulator does not run them. It only tested what runs after them | F3 | no step yet, needs a test build that hangs on purpose |
| USB: cable pulled, program closed, computer asleep | C2 | first contact, README section 3 |
| Wi-Fi: range, speed after 10 s without radio, wrong password | C1, C4 | README section 4, G3 |
| Brown-out of the module | P5 | HARNESS section 8: host supply off first |

## How to measure the most important one: `RUN_OK` to `IF_EN`

By calculation below 1 us, and the firmware was written to stay below 2 us. Nobody has measured it.

The pins of the docked module are out of reach inside the USB guard. Measure at two resistors on the carrier, each at the leg that points to the ribbon.

1. Scope, both probes 10:1. Channel 1: `RH1`, the leg in hole 14/8 (`RUN_OK`, GPIO1). Channel 2: `RH10`, the leg in hole 14/17 (`IF_EN`, GPIO12). Both ground clips go to `TP1` of the EEG board, as BENCH section 2 says. Trigger on the fall of channel 1, 1.65 V, single shot, 500 ns per division.
2. Start a recording with Wi-Fi `CONTINUOUS`. Then connect `TP8` to `TP1` through 100 ohm, as in BENCH C6. Do not pull the `RUN_OK` wire for this measurement: then only a weak pull-down is left, the line falls slowly, and the reading is wrong.
3. Read the time from 0.8 V on channel 1 to 0.8 V on channel 2. Do it at least 20 times, with one and with two boards, also while SPITEST runs. The longest one counts.
4. Compare with the number that the chip measured itself: `run_ok_off_ns` in the answer to `WIFI STATUS`, also sent as a LOG line after each fall. It does not contain the way through the pins and through the two resistors of 470 ohm.

If it is above 5 us, something is wrong: send the picture and the answer of `WIFI STATUS`.
