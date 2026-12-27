# Open points

**Nothing here has run on a board yet.**

## In the ESP32-S3 part

1. **`hal.c` and `wifi.c` have never been executed.** No emulator has this hardware. They were written from the source of ESP-IDF 5.5.7. The first SELFTEST is their first run.
2. **The time from the fall of `RUN_OK` to `IF_EN` low is calculated, not measured.** How to measure it: `HARDWARE_ONLY.md`.
3. **The memory with Wi-Fi under load is estimated.** The numbers are in `ARCHITECTURE.md`. If `heap_lowest` in `WIFI STATUS` falls below about 15 KB, make `SAMPLE_QUEUE` in `main/sampler.h` smaller. Every 100 samples give 8 KB and cost 0.4 s.
4. **Whether the falling edge is really sampled there in `SPITEST ID`** (BENCH C4.2).
5. **A crash of core 0 also ends the recording.** Wi-Fi of ESP-IDF is closed code. If it crashes, the module restarts and the board is off. Nothing starts again by itself after that.
6. **The Wi-Fi password lies unencrypted in the flash.** Whoever has the module in the hand can read it. Encrypting the flash cannot be undone and makes repairs hard, so it is off.

## Conflicts between the sources

| Point | Sources | Chosen |
| --- | --- | --- |
| USB guard | The interface and harness specify the printed guard and L6 key | Documentation reconciled. Demonstrate both directions on the unpowered carrier using the actual module and USB plug |
| Skew 1.5 us | BENCH E5 includes the error of the time stamp, SPEC A3 does not say it | BENCH, 118 ticks |
| Inputs while the ADC powers up | TI section 11.1 wants all inputs low, the board holds CS high | CS high, as SPEC P3 and BENCH C3 say. BENCH lists it as open |

## Not known without a board

1. What CH7SET and CH8SET read back on an ADS1299-6. They are only shown.
2. The real error of the crystal on the module (decision 4).
3. How long the open line `SPI_MISO` keeps its level with one board (decision 30). By calculation 0.1 ms, 15 pF with 5 Mohm. A scope at pin 10 of `U4` shows it, but the probe (10 Mohm, 10 pF) changes it. The firmware should not depend on it. If a single board still stops with WRONG_ID or ID_UNSTABLE, send `WAKE 1`.
4. Whether 1 us from CS low to the first clock is enough with the real lines. The data sheet needs 6 ns.
