<!-- Brief sent to the firmware delegate on 2026-12-06. The local worktree path was replaced with <review worktree> before publishing. -->

# Task: Neuronic ESP32-P4 acquisition firmware, milestone 1 (bench only)

You are implementing the first acquisition firmware for **Neuronic**, a student-built, hand-assembled 8-channel EEG board.
- ADC: TI **ADS1299**.
- Controller: **Waveshare ESP32-P4-WIFI6-DB**. Its ESP32-C5 radio is reached via ESP-Hosted over SDIO.
- No assembled board exists yet. Write code that is correct by construction against the datasheet, and test everything that can be tested on a PC.

## Repository and rules
- Work only in your own checkout of this repository. Before starting, read:
  - `AGENTS.md`
  - `firmware/README.md` (the firmware contract; follow it)
  - `docs/CONTROLLER_AND_ELECTRODES.md` (J11 contract)
  - `docs/BENCH_TEST_PLAN.md`
- Also read the independent review. It is outside your checkout, so read it by absolute path:
  `<review worktree>\docs\reviews\independent-d7856b6-2026-12-06\REPORT.md`
  Use §3 F-04, F-08, F-11, F-16, §6.1, §6.3 and §6.5.
- **Do not modify anything under `hardware/`.** That covers CAD, BOM, fabrication and `interface.json`.
- Do not commit, push or open a PR. Leave your changes uncommitted in your checkout, then report.
- Never put Wi-Fi credentials or personal data in tracked files.
- Add `firmware/**/build/`, `sdkconfig`, `sdkconfig.old` and `managed_components/` to `.gitignore`.
- This is **bench-only firmware**. No person is ever connected. Print `NEURONIC A0.5 BENCH ONLY - NO BODY CONNECTION` at boot and in HELLO.
- Bias drive and lead-off must stay **disabled**. Provide no runtime command that enables them.

## Toolchain
- ESP-IDF is **not installed** on this machine. Do not install it.
- Research and **pin exact versions**:
  - the ESP-IDF release that supports the ESP32-P4 and Waveshare's ESP32-P4-WIFI6-DB examples;
  - `espressif/esp_hosted` and `esp_wifi_remote` component versions compatible with the C5 slave.
- Record the versions in `firmware/README.md` and `idf_component.yml`, and cite where each comes from.
- MinGW `gcc` is available at `/c/MinGW/bin/gcc`. Python 3.13 is available.
- Put all hardware-independent logic in portable C with no ESP-IDF includes, and build and run host unit tests with gcc. Hardware-independent logic means:
  - frame parsing and sign extension;
  - the packet encoder and CRC;
  - the ring buffer;
  - the register-config tables;
  - the readback masks;
  - the command parser.
- Be explicit in your report about what was compiled and tested and what was not. The full IDF build is expected to be unverified.

## Layout
```
firmware/neuronic_p4/
  CMakeLists.txt, sdkconfig.defaults (no secrets), idf_component.yml
  main/            app_main, tasks, Kconfig.projbuild
  components/ads1299/        ESP-IDF driver (SPI, GPIO, ISR)
  components/neuronic_core/  portable C: protocol, frame, ringbuf, config, cmd parser
  test_host/       gcc unit tests for neuronic_core + Makefile or build script
firmware/PROTOCOL.md         the wire protocol below, documented exactly
```

## Pins (Kconfig, defaults below)
J11 on the EEG board:
- Pin 1: GND.
- Pin 2: key, unwired.
- Pins 3–10: SCLK, MOSI, MISO, CS_N, DRDY_N, RESET_N, START, PWDN_N.
- Pin 11: HOST_3V3 (from P4 header pin 36 ESP_3V3, not pin 37).
- Pin 12: IF_EN (buffer enable; there is a 10 kΩ pull-down on the EEG side).

Default GPIOs, all on 3.3 V banks: SCLK 20, MOSI 21, MISO 22, CS_N 23, DRDY_N 28, RESET_N 29, START 30, PWDN_N 31, IF_EN 32.

Add a compile-time check rejecting these pins, which are used on-board or by the C5, strapping, USB or the 1.8 V-capable SD bank: 6, 7, 8, 14–19, 24–27, 34–38, 39–48, 53, 54. Also check that the nine pins are distinct.

## Behaviour
1. **Boot**
   - Drive IF_EN LOW, and drive SCLK, MOSI, CS_N, RESET_N, START and PWDN_N all LOW (matching the EEG-side pull-downs).
   - Configure MISO and DRDY_N as inputs with internal pull-down, and keep the DRDY interrupt disabled.
   - Do nothing else until a command arrives.
2. **`WAKE`**
   - Set CS_N HIGH and keep the other outputs LOW. Then set IF_EN HIGH.
   - Set PWDN_N HIGH, then RESET_N HIGH.
   - Wait `max(tPOR, CONFIG_NEURONIC_VCAP1_WAIT_MS)`. The Kconfig default is **3000 ms**: VCAP1 needs about 2–2.7 s to reach 1.1 V, versus tPOR ≈ 128 ms (SBAS499C p.62, p.70).
   - Pulse RESET_N LOW for ≥ 10 µs, then wait ≥ 50 µs.
   - Send SDATAC.
   - Read ID and require `(id & 0x1F) == 0x1E`. Otherwise reply ERR and return to the boot state.
   - Dump all 24 registers (0x00–0x17).
3. **`MODE TEST|SHORT|NORMAL|MVDD`** (only while stopped). Write, then read back with masks for reserved and read-only bits. On mismatch, reply ERR and send REGDUMP.

   | Mode | CONFIG1 | CONFIG2 | CONFIG3 | CH1–8SET |
   | --- | --- | --- | --- | --- |
   | TEST | 0x96 | 0xD0 | 0xE8 | 0x55 |
   | SHORT | 0x96 | 0xC0 | 0xE8 | 0x51 |
   | NORMAL | 0x96 | 0xC0 | 0xE8 | 0x50 |
   | MVDD | 0x96 | 0xC0 | 0xE8 | 0x03 |

   In every mode, BIAS_SENSP/N, LOFF_SENSP/N, LOFF_FLIP, MISC1, MISC2 and CONFIG4 are 0x00 and GPIO is 0x0F.
   - Gain 12 is field 101. MVDD uses gain 1 with MUX 011. CONFIG3 0xE8 means internal reference on, BIASREF_INT = 1, bias powered down.
   - After writing CONFIG3, wait ≥ 150 ms for the reference to settle. Verify every value against SBAS499C (https://www.ti.com/lit/ds/symlink/ads1299.pdf) and note any correction you make.
4. **`START`**
   - Take a new random u32 session_id and reset the per-session counters.
   - Send RDATAC, enable the DRDY falling-edge ISR, then set START HIGH.
   - **ISR:** read `esp_timer_get_time()`, increment `drdy_isr_count`, store `(index, t_us)`, and notify the acquisition task. Do nothing else.
   - **Acquisition task:** highest app priority, pinned to the core that does not run Wi-Fi.
     - Read 27 bytes with CS_N held low (SPI mode 1, MSB first, default 1 MHz, `SCLK <hz>` command allows up to 4 MHz). Use a polling transaction and a manual CS GPIO, and respect tCSSC/tSCCS (SBAS499C p.12).
     - Set flag LATE if `drdy_isr_count` changed during the read.
     - Set flag STATUS_BAD if the top nibble of byte 0 is not 0xC.
     - Push the frame record to a bounded ring buffer (capacity ≥ 2 s). If it is full, drop the frame, increment `queue_drops`, and set QUEUE_RECOVERED on the next frame accepted.
   - **Separate transmit task:** batch frames, default 10 per DATA packet.
5. **`STOP`:** START LOW, disable the ISR, SDATAC, flush, send STATS.
6. **`SLEEP`:** STOP if running, then return to the exact boot state (PWDN_N LOW, IF_EN LOW, all outputs LOW).
7. **Status reports:** `STATS` and `REGDUMP` on demand, and STATS automatically every 1 s while running.
8. **Transport**
   - **Milestone 1a, required:** the board's USB-UART port at 921600 baud, using the binary protocol.
   - While the protocol is active, route every ESP_LOG through TEXT packets (`esp_log_set_vprintf`), so the stream never contains raw log text.
   - **Milestone 1b, implement behind Kconfig, default off:** a TCP server on port 5299 over Wi-Fi via ESP-Hosted/C5, using identical framing. Read the SSID and password from NVS or menuconfig, never from tracked files.

## Wire protocol (implement exactly; the Python recorder is written in parallel against this text)
All multi-byte integers are little-endian.

Device → host packet:

| Offset | Size | Field |
| --- | --- | --- |
| 0 | 2 | sync 0xA5 0x5A |
| 2 | 1 | version = 1 |
| 3 | 1 | type |
| 4 | 2 | payload_len (≤ 1024) |
| 6 | N | payload |
| 6+N | 2 | CRC-16/CCITT-FALSE (poly 0x1021, init 0xFFFF, no reflection, xorout 0) over bytes 2 … 6+N−1 |

Types:

| Type | Name | Payload |
| --- | --- | --- |
| 0x01 | DATA | u32 session_id, u8 frame_count (1–25), u8 reserved = 0, then frame_count × 40-byte FRAME |
| 0x02 | STATS | u32 session_id, u64 uptime_us, u32 drdy_isr_count, u32 frames_read, u32 frames_sent, u32 queue_drops, u32 late_reads, u32 status_errors, u32 spi_errors, u32 tx_errors, u16 queue_depth, u16 queue_capacity, i32 battery_mv (−1 = not measured) |
| 0x03 | REGDUMP | u32 session_id, u8 count = 24, 24 register bytes (0x00–0x17) |
| 0x04 | TEXT | UTF-8 text, no terminator. Command replies are `OK <CMD>` or `ERR <CMD> <reason>`. |
| 0x05 | HELLO | UTF-8 JSON: `{"protocol":1,"fw_version":"x.y.z","git_sha":"…","idf_version":"…","board":"ESP32-P4-WIFI6-DB","afe":"Neuronic A0.5","pins":{…},"sclk_hz":…,"vcap1_wait_ms":…,"bench_only":true}` |

FRAME (40 bytes):

| Field | Type | Meaning |
| --- | --- | --- |
| drdy_index | u32 | ISR count at the triggering DRDY. Gaps mean missed or dropped frames. |
| t_us | u64 | esp_timer timestamp taken in the ISR |
| flags | u8 | bit0 LATE, bit1 STATUS_BAD, bit2 QUEUE_RECOVERED |
| raw | 27 bytes | Exactly as clocked out: 3 status bytes, then CH1…CH8, 3 bytes each, MSB first. **Never modified.** |

Host → device commands are ASCII lines ending in `\n`: `HELLO`, `WAKE`, `MODE <TEST|SHORT|NORMAL|MVDD>`, `START`, `STOP`, `SLEEP`, `REGDUMP`, `STATS`, `SCLK <hz>`.
- Unknown or invalid command: reply `ERR`.
- Command in the wrong state (for example `MODE` while running): reply `ERR <CMD> BUSY`.
- On connect or boot, send HELLO.

## Host tests (must run with gcc and pass)
- CRC test vector: `"123456789"` gives 0x29B1.
- Packet encode/decode round trip.
- Resync after garbage bytes and after a corrupted CRC.
- 24-bit sign extension: 0x7FFFFF → 8388607, 0x800000 → −8388608, 0xFFFFFF → −1.
- Ring buffer full, drop and recover sequence, including the QUEUE_RECOVERED flag.
- u32 drdy_index wrap.
- Register tables match the mode table, and the readback masks are correct.
- Command parser edge cases.
- Also generate a few golden packet byte files under `firmware/neuronic_p4/test_host/golden/`, so the recorder team can test against them.

## Report back
- Files added or changed.
- Pinned versions, with sources.
- Exactly which tests compiled and passed (paste the output).
- Anything unverified, including the full IDF build and all hardware behaviour.
- Any datasheet value you corrected.
- Open questions for the hardware owner.
