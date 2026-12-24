# Firmware

| Folder | For | State |
| --- | --- | --- |
| [neuronic_s3](neuronic_s3/README.md) | **A0.8 board with the ESP32-S3-Zero.** 6 or 12 channels, Wi-Fi and USB, [protocol 4](neuronic_s3/PROTOCOL.md). This is the active firmware | Tested with a simulated board and in an emulator. Never on real hardware |
| [bench_pulser](bench_pulser/README.md) | A second ESP32-S3-Zero that makes the exact supply interruptions of bench Test A4 | Same |
| [neuronic_p4](neuronic_p4) | A0.5 board with the ESP32-P4, protocol 1. Kept as history, described below | Never built for the chip |

GitHub runs all tests on every pull request: [checks.yml](../.github/workflows/checks.yml).

# ESP32-P4 acquisition firmware, A0.5

Milestone 1 is a **bench-only** ESP-IDF application for the Waveshare
ESP32-P4-WIFI6-DB and TI ADS1299. It starts with IF_EN and all J11 outputs low,
does not start conversions automatically, and never enables bias drive or
lead-off. **Do not connect a person.** The current assembly has no galvanic
isolation and is not qualified for body connection.

## Source layout

- `neuronic_p4/components/neuronic_core/`: portable C packet codec/decoder, CRC,
  frame handling, 24-bit sign extension, SPSC ring, register profiles/masks and
  command parser. It has no ESP-IDF headers.
- `neuronic_p4/components/ads1299/`: ESP-IDF GPIO/SPI driver. SPI is mode 1,
  MSB-first, manual CS and polling; default 1 MHz, configurable up to 4 MHz.
- `neuronic_p4/main/`: UART protocol, acquisition, transmit and stats tasks,
  command state machine, and optional Wi-Fi TCP server.
- `neuronic_p4/test_host/`: strict MinGW host tests and byte-exact golden
  packets. Run from that directory with `mingw32-make test` or compile using
  the shown gcc command in the task report.
- `PROTOCOL.md`: protocol v1 byte layout and command contract shared with the
  PC recorder.

The 512-frame SPSC queue stores just over two seconds at 250 SPS; DATA defaults
to batches of 10. DRDY timestamps/indexes are recorded in the ISR, raw bytes are
preserved, and late reads, status errors, SPI errors and full-queue drops are
counted. DATA and TEXT/HELLO/STATS/REGDUMP all use the same CRC-framed protocol.

## Toolchain and pinned wireless components

| Item | Pin | Evidence |
| --- | --- | --- |
| ESP-IDF | `v5.5.6` | Waveshare's [ESP32-P4-WIFI6-DB README](https://github.com/waveshareteam/ESP32-P4-WIFI6-DB) lists v5.5.6 and v6.1.0 for its ESP-IDF examples. The `esp_hosted` 3.1.0 manifest requires IDF >=5.5. |
| ESP-Hosted host component | `espressif/esp_hosted 3.1.0` | [Component Registry release](https://components.espressif.com/components/espressif/esp_hosted/versions/3.1.0), whose supported coprocessors include ESP32-C5 and whose host examples include ESP32-P4. |
| Remote Wi-Fi API | `espressif/esp_wifi_remote 1.6.5` | [Component Registry release](https://components.espressif.com/components/espressif/esp_wifi_remote/versions/1.6.5); its manifest requires `esp_hosted >=2.11`, and this project pins the compatible 3.1.0 release. |
| Reference board example | Waveshare `06_wifi` | [ESP32-P4/C5 ESP-Hosted example](https://github.com/waveshareteam/ESP32-P4-WIFI6-DB/tree/main/examples/esp-idf/06_wifi), whose defaults select the C5 target and hosted Wi-Fi library. |
| ADS1299 | TI SBAS499C | [TI datasheet](https://www.ti.com/lit/ds/symlink/ads1299.pdf), §§9.4–9.6 and pp. 12, 62, 70. |

`idf_component.yml` pins exact versions. The C5/hosted symbols in
`sdkconfig.defaults` match the Waveshare example; ESP-Hosted 3.1.0's
`sdkconfig.rename` confirms its host-side Kconfig aliases. The Waveshare board
repository also ships a prebuilt C5 image, but its exact ESP-Hosted component
compatibility is not recorded there; its example README requires matching slave
firmware. Verify the C5 image on the purchased board before enabling Wi-Fi.
ESP-IDF is not installed here, so no target build is claimed.

The mode bytes are checked against SBAS499C's register maps: CONFIG1 `0x96`
(250 SPS), CONFIG2 `0xD0` for internal test and `0xC0` otherwise, CONFIG3
`0xE8`, gain-12 channel values `0x55/0x51/0x50`, and MVDD `0x03` (gain 1,
MUX=011). CONFIG3 `0xE8` enables the reference buffer, selects internal
BIASREF, and powers down the bias buffer (`PD_BIAS=0`); bias/lead-off masks stay
zero. The datasheet's bias-drive prose says BIASREF_INT is in CONFIG2, but its
register map (Table 15) places it at CONFIG3 bit 3; implementation follows the
register map and the explicit `0xE8` target. No target register value was
changed.

The reset wait defaults to 3000 ms, greater than the 128 ms tPOR, to account for
the board's 100 µF VCAP1 capacitor and review-estimated 2–2.7 s to exceed 1.1 V.
This delay is a conservative startup assumption, not a measured VCAP1 check.
Reference settling after CONFIG3 is at least 150 ms. Datasheet timing also
requires at least 4 tCLK (about 1.96 µs) between multi-byte commands and at
least 4 tCLK before releasing CS. That is 2.003 µs if the internal oscillator
runs 2.5 % slow, so the driver inserts 3 µs and holds CS high for 2 µs
(tCSH = 2 tCLK) between transactions. SPI runs in CPU mode without DMA.

## Build and host tests

From `firmware\neuronic_p4` in the ESP-IDF 5.5.6 environment:

```powershell
idf.py set-target esp32p4
idf.py build
idf.py flash monitor
```

Default transport is the board's USB-UART at 921600 baud. Wi-Fi TCP on port
5299 is Kconfig-disabled by default; enable it in `menuconfig` and set SSID and
password there. Credentials live in ignored local `sdkconfig`, never in tracked
files. Do not run `idf.py save-defconfig` with credentials set, because it
would copy them into tracked `sdkconfig.defaults`. ESP logs are routed as
TEXT packets after UART protocol startup; raw `printf` output from other
components is not, and appears as bytes the recorder discards while it
resynchronises. `sdkconfig.defaults` sets a 1000 Hz FreeRTOS tick.

The review of the Copilot draft and the fixes applied are recorded in
[`docs/reviews/independent-d7856b6-2026-12-06/SUBAGENT_CODE_REVIEW.md`](../docs/reviews/independent-d7856b6-2026-12-06/SUBAGENT_CODE_REVIEW.md).

The host-only portable core is compiled with MinGW gcc using C11, strict
warnings, and no ESP-IDF dependency. Hardware startup, SPI timing, GPIO mapping,
the ESP-IDF target build, the actual C5 firmware, RF streaming and all physical
measurements remain pending. Use the electrode-disconnected procedure in
[`BENCH_TEST_PLAN.md`](../docs/BENCH_TEST_PLAN.md); USB and electrodes must never
be attached to a person.
