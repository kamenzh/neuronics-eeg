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
| Time from the fall of `RUN_OK` to `IF_EN` low | F1 | C6, F1 to F3 |
| Nothing of the disturbed time is kept | A7 | C6, F1 to F6 |
| Supply measurement of the chip against a meter | S1, B3 | E3 |
| BIAS on the real output | B1 | G5 to G10 |
| Noise with radio off, idle and sending | C4, C4b | G3 |
| Pins during reset, flashing and brown-out | P3, P5 | HARNESS section 6 to 10, BENCH C3 |
