# ESP32-P4 acquisition firmware: A0.7 stack and A0.5

A **bench-only** ESP-IDF application for the Waveshare ESP32-P4-WIFI6-DB. One build drives
either the A0.7 stack (one to three ADS1299-6 modules, 6/12/18 channels) or the A0.5 board
(one ADS1299, 8 channels); `WAKE` detects which is connected. It starts with IF_EN and all J11
outputs low, does not start conversions automatically, and never enables bias drive or
lead-off. **Do not connect a person.** The assembly has no galvanic isolation and is not
qualified for body connection. **No A0.7 board exists yet**: everything A0.7-specific is
tested against a simulated stack only.

## Source layout

- `neuronic_p4/components/neuronic_core/` (portable C, no ESP-IDF headers):
  - `stack.c`, `neuronic_stack.h`: the A0.7/A0.5 state machine behind a small HAL (pin mode
    and level, SPI transfer, µs clock, sleeps, DRDY events): boot pins, start-up rule (c′),
    detection and slot map, register guard and read-back, MVDD check, acquisition, per-frame
    checks, epoch recovery, SLEEP.
  - `checks.c`: status decoding, board classification, per-frame flags, MARK rule.
  - `timing.c`: tDR, tSETTLE, settling frames, the read-time budget.
  - `config.c`: register images, read-back masks and the write guard.
  - `protocol.c`, `protocol_v3.c`: packet codec, CRC, v1 and v3 encoders and the v3 DATA
    decoder. `ringbuf.c`: the 512-frame SPSC ring. `command.c`: command parser.
- `neuronic_p4/components/ads1299/`: the ESP-IDF HAL. SPI2 in mode 1, MSB first, no DMA,
  CS driven as GPIO by the core. SPI2 is attached as IF_EN rises, while every CS is high
  (refused otherwise), and released whenever the core returns SCLK/MOSI/MISO to plain GPIO.
  DRDY is a falling-edge IRAM ISR that queues a free-running sequence number and an
  `esp_timer` timestamp; disarming sets the interrupt type to DISABLE.
- `neuronic_p4/main/`: `app_main.c` (boot, UART and optional Wi-Fi TCP transport, HELLO,
  command handling, STATS, transmit task) and `Kconfig.projbuild`.
- `neuronic_p4/test_host/`: MinGW host tests (`test_core`, `test_stack`), the simulated
  stack `sim_stack.c` and the golden packets.
- [`PROTOCOL.md`](PROTOCOL.md): protocol v3, with v1 as a legacy appendix.
- [`A0_7_FIRMWARE.md`](A0_7_FIRMWARE.md): the start-up decision, detection, checks, timing
  budget, MVDD, register guard, source conflicts and the first-bench sequence.

## A0.7

**Start-up.** Rule (c′) from [`A0_7_FIRMWARE.md` §1](A0_7_FIRMWARE.md#1-start-up-clock-confirmation-prompt-5-decision):
IF_EN, PWDN_N and RESET_N high with no SPI; wait the VCAP1 budget; reset; read the base ID and
GPIO on CS1 (this proves the clock); wait the VCAP1 budget again from that read; the
initialization reset; enumerate CS1, CS2, CS3 one at a time; CONFIG3 `0xE8` on every module;
1 s reference wait; MVDD check; then `MODE` writes and reads back the registers. WAKE takes
about 2 × `vcap1_wait_ms` + `ref_settle_ms` ≈ 7 s. **Close SW1 (stack powered) before WAKE.**

**Pins.** The J11 map comes from `hardware-a0.7/interface-a07.json` (`j11`, `slots`) and is
set in Kconfig: SCLK 20, MOSI 21, MISO 22 (pull-down), CS1 23, DRDY 28 (pull-down), RESET_N 29,
START 30, PWDN_N 31, IF_EN 32, CS2 33, CS3 49. GPIO49 stays an input with pull-up until CS1
reports ID `0x1D` with slot code `01`. `app_main.c` checks at compile time that the pins are
distinct and are not reserved P4 pins. `stack_init` and `boot_pins` run first in
`app_main()`, before the UART, the warning and HELLO.

**Tasks.** `ads_stack` (pinned, priority max−2) owns the bus and runs commands between frames;
`frame_tx` is the only task that writes to UART or TCP: it sends queued control packets (log
lines, HELLO, STATS, MVDD, REGDUMP, command replies) and batches frames into DATA packets
(same session, epoch and layout; up to the v3 limit; flushed every 10 ms); `uart_cmd` and the
optional `tcp_server` parse command lines and hand them to `ads_stack`. Networking never
blocks sampling: `ads_stack` only enqueues, without waiting while running; a full frame ring
or control queue drops and counts, and a TCP client whose send fails or stalls for 50 ms is
disconnected ([`A0_7_FIRMWARE.md` §4](A0_7_FIRMWARE.md#4-timing-and-the-read-time-budget)).

**Rates and SCLK.** `RATE 250|500|1000` and `SCLK <hz>` are refused when the read-time budget
does not fit (`A0_7_FIRMWARE.md` §4): with three modules at 1 MHz, 250 and 500 SPS fit and
1000 SPS is refused. SCLK is capped by `CONFIG_NEURONIC_SCLK_MAX_HZ` (1 MHz) until bench P-04.

**Kconfig** (`main/Kconfig.projbuild`): pins; `VCAP1_WAIT_MS` 3000, `REF_SETTLE_MS` 1000,
`RECOVERY_PROBE_WAIT_MS` 100, `RECOVERY_WAIT_MS` 1000, `RECOVERY_ATTEMPTS` 6,
`PERIOD_TOLERANCE_PPM` 10000, `SCLK_HZ` and `SCLK_MAX_HZ` 1 MHz; `BENCH_INTERNAL_CLOCK` (n;
single base board on its internal oscillator, which bypasses the STACK_PG interlock; requires
R36 removed, R72 fitted, Y1/R70 removed, REV-18); transport; `FW_VERSION` and `GIT_SHA`.

## Contract deviations

The contract is `hardware-a0.7/interface-a07.json` with architecture §11. These choices
differ from it or add to it. Each needs Kamen's acceptance; reasons and evidence are in
[`A0_7_FIRMWARE.md`](A0_7_FIRMWARE.md).

| ID | Contract | Firmware | Why |
| --- | --- | --- | --- |
| CD-1 | `host_rules[4]`: probe CS1 with SPI (SDATAC + RREG) before any reset, retrying until the clock is confirmed, then wait VCAP1 + tPOR and issue one reset; no preliminary reset | Rule (c′): no SPI before a reset; wait, reset, read ID (clock proof), wait again from that read, then the initialization reset. Two RESET_N pulses. WAKE does not retry: no clock ends it with `NO_CLOCK` and IF_EN low, and the operator sends WAKE again. WAKE takes about 7 s | SBAS499C defines no pre-reset SPI state and TI's flow has none (§1.2 E1, E3, E8); REV-11; the configuring reset stays anchored to an observed clock |
| CD-2 | `host_rules[5]`: wait 1 s after clock recovery | 1 s when the first probe confirms the clock; the full VCAP1 wait when more than one attempt was needed | A long outage can discharge VCAP1 (§1.5) |
| CD-3 | `host_rules[2]`: ambiguous `0x1D` + code `00` requires an explicit operator board selection | Hard stop with `ERR WAKE AMBIGUOUS`; there is no `BOARD` command | This firmware supports no A0.6 board, and an A0.7 base without R83 must be repaired, not selected around |
| CD-4 | `protocol_v3` describes the A0.7 frame | A0.5 is also sent on v3 (N = 1, 27-byte device, variant 5). The recorder still decodes v1 files | One wire format; the DATA header names the layout |
| CD-5 | MVDD after CONFIG3 and the reference wait, and logged after recovery | Also at START and STOP; both rewrite the mode registers afterwards. Adds about 0.1 s to each | Prompt §4: AVDD and DVDD logged at start and stop |
| CD-6 | Discard the first tSETTLE frames | 5 frames (ceil(tSETTLE/tDR)) at every epoch start, although the first DRDY is already settled | Conservative reading of the prompt (§4) |
| CD-7 | `protocol_v3.registers.CONFIG3_base_bias_on` = `0xEC` | Refused by the write guard; no command enables bias or lead-off | AGENTS.md and the prompt: bias and lead-off stay off |
| CD-8 | (stricter than the contract) | A0.7 never writes the ADS GPIO register (REV-10); every MVDD check compares the status-word slot code with RREG GPIO and stops on a mismatch; the internal-clock build accepts the base only and refuses WAKE if an expansion answers; SCLK is capped at 1 MHz until P-04 | Each turns an unverified assumption into a refusal instead of a silent error |

## Toolchain and pinned wireless components

| Item | Pin | Evidence |
| --- | --- | --- |
| ESP-IDF | `v5.5.6` | Waveshare's [ESP32-P4-WIFI6-DB README](https://github.com/waveshareteam/ESP32-P4-WIFI6-DB) lists v5.5.6 and v6.1.0 for its ESP-IDF examples. The `esp_hosted` 3.1.0 manifest requires IDF >=5.5. |
| ESP-Hosted host component | `espressif/esp_hosted 3.1.0` | [Component Registry release](https://components.espressif.com/components/espressif/esp_hosted/versions/3.1.0), whose supported coprocessors include ESP32-C5 and whose host examples include ESP32-P4. |
| Remote Wi-Fi API | `espressif/esp_wifi_remote 1.6.5` | [Component Registry release](https://components.espressif.com/components/espressif/esp_wifi_remote/versions/1.6.5); its manifest requires `esp_hosted >=2.11`, and this project pins the compatible 3.1.0 release. |
| Reference board example | Waveshare `06_wifi` | [ESP32-P4/C5 ESP-Hosted example](https://github.com/waveshareteam/ESP32-P4-WIFI6-DB/tree/main/examples/esp-idf/06_wifi), whose defaults select the C5 target and hosted Wi-Fi library. |
| ADS1299 | TI SBAS499C | [TI datasheet](https://www.ti.com/lit/ds/symlink/ads1299.pdf), §§9.4–9.6, §10.1.4 and §11.1. |

`idf_component.yml` pins exact versions. The C5/hosted symbols in `sdkconfig.defaults` match
the Waveshare example; ESP-Hosted 3.1.0's `sdkconfig.rename` confirms its host-side Kconfig
aliases. Verify the C5 image on the purchased board before enabling Wi-Fi. **ESP-IDF is not
installed here, so no target build is claimed.**

## Registers

CONFIG1 `0x96`/`0x95`/`0x94` (250/500/1000 SPS, DAISY_EN = 0, CLK_EN = 0); CONFIG2 `0xD0`
for the internal test signal and `0xC0` otherwise; CONFIG3 `0xE8` (internal reference buffer
on, internal BIASREF, bias buffer powered down); channel values `0x55` (test), `0x51`
(shorted), `0x50` (normal), all gain 12, and `0x03` for MVDD (gain 1, MUX 011). On the
ADS1299-6 only CH1SET–CH6SET are written. Bias and lead-off registers stay `0x00`. The
datasheet's bias-drive prose puts BIASREF_INT in CONFIG2, but its register map (Table 15)
places it at CONFIG3 bit 3; the firmware follows the register map and the `0xE8` target.
Every write passes the guard in `config.c` and every mode is read back
([`A0_7_FIRMWARE.md` §6](A0_7_FIRMWARE.md#6-register-write-guard)).

Bus timing: at least 4 tCLK (1.95 µs) between multi-byte command bytes and before releasing
CS, which is 2.003 µs if the internal oscillator runs 2.5 % slow, so the core waits 3 µs and
holds CS high 2 µs (tCSH ≥ 2 tCLK) between transactions; CS setup 2 µs; RESET_N low 10 µs
(≥ 2 tCLK) then 50 µs (≥ 18 tCLK) [DS-verified SBAS499C §7.6 p.12, §9.5.3.1 p.40, §9.4.2
p.35].

## Build and tests

Target build, in the ESP-IDF 5.5.6 environment from `firmware\neuronic_p4` (not run here):

```powershell
idf.py set-target esp32p4
idf.py build
idf.py flash monitor
```

Default transport is the board's USB-UART at 921600 baud. Wi-Fi TCP on port 5299 is
Kconfig-disabled by default; enable it in `menuconfig` and set SSID and password there.
Credentials live in the ignored local `sdkconfig`, never in tracked files. Do not run
`idf.py save-defconfig` with credentials set, because it would copy them into the tracked
`sdkconfig.defaults`. ESP logs are sent as TEXT packets after UART protocol start-up; raw
`printf` output from other components is not, and appears as bytes the recorder discards
while it resynchronises. `sdkconfig.defaults` sets a 1000 Hz FreeRTOS tick.

Host tests (MinGW gcc, C11, `-Wall -Wextra -Werror -pedantic`):

```powershell
cd firmware\neuronic_p4\test_host
mingw32-make test
```

`test_core` covers the codec, CRC, ring, register images, parser and the v1 and v3 golden
packets. `test_stack` runs the core against `sim_stack.c`, a simulated stack of up to three
ADS1299-6 devices (or one ADS1299) on a shared MISO that models CS, IF_EN, RESET_N, START,
PWDN_N, the clock, VCAP1, DRDY and the status words, and fails on any bus-rule violation.
On this branch `test_core` 10 and `test_stack` 29 groups pass.
The recorder's tests (`cd software; python -m pytest -q`) decode the same golden files.

The P4 glue (`main/`, `components/ads1299/`) has been checked only with `gcc -fsyntax-only`
against stub IDF headers kept outside the repository. That is not an IDF build. Hardware
start-up, SPI timing on the real bus, P4 pin behaviour during ROM boot, the C5 firmware, RF
streaming and all physical measurements remain pending. Follow
[`A0_7_FIRMWARE.md` §9](A0_7_FIRMWARE.md#9-first-a07-bench-session-firmware-bring-up-sequence)
for the first A0.7 bench session and [`BENCH_TEST_PLAN.md`](../docs/BENCH_TEST_PLAN.md) for
A0.5. USB and electrodes must never be attached to a person.

Reviews: [`docs/reviews/a0.7-firmware-c620c59/`](../docs/reviews/a0.7-firmware-c620c59/)
(A0.7 firmware, independent) and
[`docs/reviews/a0.7-firmware-rereview-1c8c390/`](../docs/reviews/a0.7-firmware-rereview-1c8c390/)
and [`docs/reviews/a0.7-firmware-rereview2-c701a3d/`](../docs/reviews/a0.7-firmware-rereview2-c701a3d/)
(focused re-reviews of the fixes), with dispositions in
[`A0_7_FIRMWARE.md` §10](A0_7_FIRMWARE.md#10-independent-review-dispositions), and
[`docs/reviews/independent-d7856b6-2026-12-06/SUBAGENT_CODE_REVIEW.md`](../docs/reviews/independent-d7856b6-2026-12-06/SUBAGENT_CODE_REVIEW.md)
(milestone 1).
