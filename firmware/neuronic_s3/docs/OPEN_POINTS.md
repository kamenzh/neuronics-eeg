# Open points

**Nothing here has run on a board yet.**

## For the ESP32-S3 part, the next step

1. **F1, worst case from the fall of `RUN_OK` to `IF_EN` low.** It happens in the interrupt of the HAL, so no number exists yet. If the interrupt never comes, the core notices the low level itself: after at most 4.1 ms in a recording, 16.1 ms while it waits for the first conversion.
2. **Before the radio goes off, the sending task must stop calling `neu_stream_read()`.** A packet that was taken out and not sent is lost (counted in `samples_unsent`), and it would be the oldest one. SPEC C4b wants to keep exactly these.
3. **Size of the sample queue.** A power of two, 80 bytes per sample. 1024 samples are 4 s and 80 KB. `queue_seconds` in HELLO follows the size.
4. **Flash writes.** `sampling.c`, `board.c`, `stream.c` and `regs.c` must be in RAM, with their constant tables, if a flash write can happen during a recording. `core.c` calls `snprintf` for replies and HELLO, and that function lies in flash. Safest: no flash write while the state is not OFF or LOCKED.
5. **Falling edge for `SPITEST ID`.** SPEC B2 describes the way with a second device handle in mode 0.
6. **P2, P3, P5, B4, C1, C2, C4 and the watchdog of F3** are not in the core. See `TRACE.md`.
7. The component has no `CMakeLists.txt` yet. It could not be tried without ESP-IDF.

## Conflicts between the sources

| Point | Sources | Chosen |
| --- | --- | --- |
| USB guard | `interface-a08.json` names a brass post, `HARNESS.md` a printed guard | No effect on the firmware. The JSON should be corrected |
| Skew 1.5 us | BENCH E5 includes the error of the time stamp, SPEC A3 does not say it | BENCH, 118 ticks |
| Inputs while the ADC powers up | TI section 11.1 wants all inputs low, the board holds CS high | CS high, as SPEC P3 and BENCH C3 say. BENCH lists it as open |

## Not known without a board

1. What CH7SET and CH8SET read back on an ADS1299-6. They are only shown.
2. The real error of the crystal on the module (decision 4).
3. How long the open line `SPI_MISO` keeps its level with one board (decision 30). By calculation 0.1 ms, 15 pF with 5 Mohm. A scope at pin 10 of `U4` shows it, but the probe (10 Mohm, 10 pF) changes it. The firmware should not depend on it. If a single board still stops with WRONG_ID or ID_UNSTABLE, send `WAKE 1`.
4. Whether 1 us from CS low to the first clock is enough with the real lines. The data sheet needs 6 ns.
