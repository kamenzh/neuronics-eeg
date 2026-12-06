<!-- Brief sent to the recorder delegate on 2026-12-06, published unchanged. -->

# Task: Neuronic PC recorder and receiver, milestone 1 (bench only)

You are building the PC-side recorder for **Neuronic**, a student-built 8-channel EEG board.
- ADC: TI **ADS1299**.
- Controller: ESP32-P4.
- No hardware exists yet. A firmware team is writing the device side in parallel against the **same protocol text below**, so implement it exactly.

## Repository and rules
- Work only in your own checkout of this repository. First read `AGENTS.md`, `software/README.md`, `firmware/README.md`, `data/README.md` and `docs/BENCH_TEST_PLAN.md`.
- Write code only under `software/`. **Do not modify** `hardware/` or `firmware/`.
- Do not commit, push or open a PR. Leave your changes uncommitted, then report.
- Recordings are private and go under `data/`, which Git ignores. Never add a recording, a credential or personal data to tracked files. Test fixtures must be synthetic.
- This is a bench-only tool. No person is connected. Show "BENCH ONLY" in the CLI banner and record `"bench_only": true` in session metadata.
- Environment: Windows, Python 3.13.
  - Keep dependencies minimal and pinned in `software/requirements.txt`: `pyserial`, `numpy`, `pytest`, and optionally `matplotlib` for plots.
  - Use a `software/.venv` that Git ignores. Note that `.venv/` is already ignored.

## Wire protocol (identical to the firmware spec)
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
| 0x04 | TEXT | UTF-8 text. Command replies are `OK <CMD>` or `ERR <CMD> <reason>`. |
| 0x05 | HELLO | UTF-8 JSON with protocol, fw_version, git_sha, idf_version, board, afe, pins, sclk_hz, vcap1_wait_ms, bench_only |

FRAME (40 bytes):

| Field | Type | Meaning |
| --- | --- | --- |
| drdy_index | u32 | ISR count at the triggering DRDY. Gaps mean lost frames. |
| t_us | u64 | Device timestamp |
| flags | u8 | bit0 LATE, bit1 STATUS_BAD, bit2 QUEUE_RECOVERED |
| raw | 27 bytes | 3 status bytes, then CH1…CH8, 3 bytes each, MSB first, two's complement |

Host → device commands are ASCII lines ending in `\n`: `HELLO`, `WAKE`, `MODE <TEST|SHORT|NORMAL|MVDD>`, `START`, `STOP`, `SLEEP`, `REGDUMP`, `STATS`, `SCLK <hz>`.

Transports:
- Serial: `--port COMx`, 921600 baud.
- TCP: `--tcp host:5299`.

## Package `software/neuronic_recorder/`
- `protocol.py`: CRC, a streaming parser with resync, and dataclasses. Count CRC errors, resyncs, bytes discarded and unknown types.
- `transport.py`: serial and TCP behind a single interface. Use a reader thread that stamps each chunk with `time.monotonic_ns()` and wall-clock time on arrival.
- `session.py`: writes `data/sessions/<UTC timestamp>_<session_id hex>/`. Each session folder contains:
  - `stream.bin`: **every received byte, verbatim and append-only**. This is the ground truth and is never filtered.
  - `frames.csv`: drdy_index, device_t_us, host_arrival_ns, flags, status_hex, ch1_code…ch8_code (signed integer codes, not volts).
  - `stats.csv`: every STATS packet.
  - `session.json`: HELLO, register dumps, mode, gain per channel (decoded from CHnSET), VREF 4.5 V, LSB size per channel, sclk, host OS and Python, recorder git SHA, start/stop times, command log, `"bench_only": true`.
  - `report.json`, written at the end (see below).
- **Loss accounting**, computed per session_id:
  - expected = last − first + 1 of drdy_index, handling u32 wrap;
  - received, missing (gaps), duplicates, out-of-order;
  - LATE, STATUS_BAD and QUEUE_RECOVERED counts;
  - device-reported queue_drops.
  Never interpolate or fill gaps. Missing frames stay missing and are listed as gap ranges.
- **Timing:** inter-frame Δt of device_t_us, reported as mean, std, min, max, and the fraction outside ±10 % of 4 ms at 250 SPS. Also report host-arrival latency statistics.
- **Signal summary (display only, never written back over raw data):**
  - Per channel: the volts conversion `code × (2 × 4.5 / gain) / 2^24`.
  - Clipping count: |code| ≥ 2^23 − 16.
  - DC mean and RMS noise in µV after removing the mean.
  - For MODE TEST, the detected square-wave amplitude and frequency, compared with the expected (VREFP − VREFN)/2.4 mV ≈ 1.875 mV at about fCLK/2^21 ≈ 0.98 Hz. Verify these values against TI SBAS499C.

## CLI (`python -m neuronic_recorder …`)
- `hello`, `wake`, `mode <M>`, `regdump`, `stats`, `sleep`: send a command and print the reply.
- `record --mode TEST --duration 60 [--port|--tcp] [--out data/sessions]`: runs WAKE → MODE → START, records, then STOP and writes the report.
- `report <session_dir>`: recomputes `report.json` from `stream.bin` alone. It must reproduce the same numbers.
- `plot <session_dir>`: optional matplotlib plot of the eight channels, plus a loss/timing panel.
- `simulate --tcp-listen 5299` or `--loopback`: a **fake device** that implements the protocol at 250 SPS with deterministic synthetic data (test-signal square wave, noise, MVDD values). It can inject drops, duplicates, reorders, CRC corruption, garbage bytes, drdy_index wrap and LATE/STATUS_BAD flags. The recorder must be fully testable end-to-end without hardware.

## Tests (pytest, must pass)
- CRC vector: `"123456789"` gives 0x29B1.
- Parser resync after garbage, a truncated packet and a bad CRC.
- Sign extension: 0x7FFFFF → 8388607, 0x800000 → −8388608, 0xFFFFFF → −1.
- Loss accounting with wrap, duplicates and reorders.
- `stream.bin` is byte-identical to what the simulator sent.
- `report` from `stream.bin` equals the live report.
- An end-to-end record against the simulator over TCP localhost.
- If `firmware/neuronic_p4/test_host/golden/*.bin` exists in your checkout, parse it too. If not, skip that test without failing.

## Report back
- Files added.
- How to install and run.
- Pytest output (pasted).
- Anything you could not test.
- Any protocol ambiguity you found and how you resolved it. Do not silently change the protocol; list it as a question instead.
