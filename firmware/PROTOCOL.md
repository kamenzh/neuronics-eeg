# Neuronic binary protocol, version 3

Version 3 carries the A0.7 stack (one to three ADS1299-6 modules, 6/12/18 channels) and
the A0.5 board (one ADS1299, 8 channels). **The firmware emits v3 for both boards**; A0.5
is sent as one 27-byte device (variant 5). Version 1 (A0.5 milestone 1) is kept below as a
legacy appendix: the recorder still decodes v1 files, and the v1 golden fixtures still pass.

The transport is an unframed byte stream. UART uses 921600 baud, 8-N-1. The optional TCP
transport uses port 5299. Both carry the same packet bytes; command input is ASCII lines
ending in LF. All integers are little-endian unless noted.

## Device packet

| Offset | Size | Field |
| ---: | ---: | --- |
| 0 | 2 | Sync `A5 5A` |
| 2 | 1 | Protocol version: `3` (firmware), `1` (legacy files) |
| 3 | 1 | Packet type |
| 4 | 2 | Payload size, `0..1024` |
| 6 | N | Payload |
| 6+N | 2 | CRC-16/CCITT-FALSE, little-endian |

The CRC covers bytes 2 through `5+N` (version, type, length and payload). CRC-16/CCITT-FALSE
uses polynomial `0x1021`, initial value `0xFFFF`, no reflection and xorout `0`;
`"123456789"` produces `0x29B1`. Framing is identical in v1 and v3; a parser accepts both
version bytes and dispatches the payload layout on the version.

| Type | Name | v3 payload |
| ---: | --- | --- |
| `0x01` | DATA | header + frames, below |
| `0x02` | STATS | 132 bytes |
| `0x03` | REGDUMP | 32 bytes, one per module |
| `0x04` | TEXT | UTF-8 reply or log line |
| `0x05` | HELLO | UTF-8 JSON |
| `0x06` | MVDD | supply check, 9 + 14 × entries bytes |

## DATA (`0x01`)

**Every DATA packet decodes on its own.** The module count, the slot map and the device
frame size are in the DATA header, so no HELLO or earlier packet is needed.

| Offset | Type | Field |
| ---: | --- | --- |
| 0 | u32 | session_id (new at every START) |
| 4 | u16 | epoch (0 at START, +1 after each recovery) |
| 6 | u8 | **slot_bitmap**: bit 0 slot 1 (base), bit 1 slot 2, bit 2 slot 3 |
| 7 | u8 | **device_bytes**: 21 (ADS1299-6) or 27 (ADS1299) |
| 8 | u8 | frame_count, 1 … max (below) |
| 9 | u8 | variant: `7` A0.7, `5` A0.5 |
| 10 | … | frame_count frames |

N = popcount(slot_bitmap). Valid layouts: A0.7 with bit 0 set, no bit above 2 and
device_bytes 21 (`0x01`, `0x03`, `0x05` (base + slot 3, a gap), `0x07`); A0.5 with
slot_bitmap `0x01` and device_bytes 27. A decoder rejects any other header, a zero or
oversized frame_count, and a payload whose length is not exactly
`10 + frame_count × frame_size`. One DATA packet never mixes sessions, epochs or layouts.

### Frame

| Offset | Size | Field |
| ---: | ---: | --- |
| 0 | 4 | DRDY index: acquisition DRDY edges since START, from 0, free-running across epochs. MVDD-check edges, stale edges and the time between epochs are not counted, so an epoch break leaves a gap of exactly 6 (the held frame and 5 settling frames) |
| 4 | 8 | `esp_timer_get_time()` of that DRDY edge, µs |
| 12 | 1 | Flags (below) |
| 13 | device_bytes × N | Unmodified device frames in slot order (slot 1 first) |

| Layout | Frame size | Max frames per DATA |
| --- | ---: | ---: |
| A0.7 N = 1 | 34 | 29 |
| A0.7 N = 2 | 55 | 18 |
| A0.7 N = 3 | 76 | 13 |
| A0.5 | 40 | 25 |

`max = floor((1024 − 10) / frame_size)` [calculated]. Each device frame is 3 status bytes
("1100 + LOFF_STATP + LOFF_STATN + bits[4:7] of the GPIO register") then 6 or 8 channels of 24-bit
two's-complement, MSB first [DS-verified SBAS499C §9.4.4.2 p.36]. Channel numbering
follows `interface-a07.json`: slot s carries channels 6(s−1)+1 … 6s, so a `0x05` stack
records channels 1–6 and 13–18.

### Flags

| Bit | Name | Set when |
| ---: | --- | --- |
| 0 | LATE | a newer DRDY was queued behind this one, or the read ended later than 10 µs before the next conversion; the bytes may belong to a later conversion |
| 1 | STATUS_BAD | any device's status prefix is not `1100` |
| 2 | QUEUE_RECOVERED | the first frame accepted after the frame ring was full and dropped frames |
| 3 | GPIO2_LOW | A0.7: any module's PG_LOCAL bit (GPIOD2) is low |
| 4 | SLOT_MISMATCH | A0.7: a module's slot code (GPIOD4:3) differs from its CS slot |
| 5 | MARK_DISAGREE | A0.7: the MARK bit (GPIOD1) differs between modules, except a one-sample split at a clean edge |
| 6 | STALLED | A0.7: an expansion repeated all 18 data bytes exactly while not saturated |
| 7 | REF_FAULT | A0.7: every channel of every module is at a rail (`7FFFFF` / `800000`) |

A frame read after the 64-entry ISR queue overflowed may hold a later conversion than its
index, so it is discarded (counted in `frames_discarded`) instead of sent; the lost edges
count in `queue_drops` and show as a gap. The overflow shows only at the next edge, so a
frame read after draining a backlog that is still held when STOP arrives is discarded too;
edges lost just before that STOP are not counted, because no later edge reveals them. A0.5 frames use only LATE, STATUS_BAD and
QUEUE_RECOVERED. Per-slot counts and anything
that does not fit one byte go to STATS. The status nibble order (GPIOD4 first) is an
assumption checked against RREG GPIO at every MVDD check (WAKE, START, STOP, recovery); see
`A0_7_FIRMWARE.md` §3.

## STATS (`0x02`), 132 bytes

| Offset | Type | Field |
| ---: | --- | --- |
| 0 | u32 | session_id |
| 4 | u64 | uptime_us |
| 12 | u32 | drdy_isr_count (acquisition DRDY edges since START: the next DRDY index, so the last frame's index + 1; MVDD-check and stale edges excluded) |
| 16 | u32 | frames_read |
| 20 | u32 | frames_sent (frames in DATA packets the UART accepted) |
| 24 | u32 | queue_drops (ring full, DRDY edges missing from the ISR queue, conversions skipped behind a newer DRDY) |
| 28 | u32 | late_reads |
| 32 | u32 | status_errors |
| 36 | u32 | spi_errors |
| 40 | u32 | tx_errors (packets not delivered: DATA the UART rejected, a failed or timed-out TCP send, which also disconnects that client, and log or telemetry packets dropped because the transmit queue was full) |
| 44 | u16 | queue_depth |
| 46 | u16 | queue_capacity |
| 48 | i32 | battery_mv (`-1`: not measured) |
| 52 | u16 | epoch |
| 54 | u16 | reinits |
| 56 | u32 | drdy_timeouts |
| 60 | u32 | period_anomalies |
| 64 | u32 | frames_discarded (settling frames at every epoch start, held frames at epoch breaks, the frame read after an ISR-queue overflow, a held frame read after a backlog when STOP arrives, a held frame when the stack is lost) |
| 68 | u32 | recovery_attempts_failed |
| 72 | u8 | variant |
| 73 | u8 | slot_bitmap |
| 74 | u8 | session_flags |
| 75 | u8 | reserved, 0 |
| 76 | u32 × 3 | per-slot STATUS_BAD count (slots 1, 2, 3) |
| 88 | u32 × 3 | per-slot SLOT_MISMATCH count |
| 100 | u32 × 3 | per-slot GPIO2_LOW count |
| 112 | u32 × 3 | per-slot STALLED count |
| 124 | u32 | MARK_DISAGREE count |
| 128 | u32 | REF_FAULT count |

The first 52 bytes are the v1 STATS layout. Session flags: bit 0 AVDD_LOW (an MVDD check
read AVDD below 4750 mV; a low reading at WAKE is carried into the session), bit 1
MVDD_FAILED (no DRDY or a bad status word during an MVDD check), bit 2 FAULTED (the stack was lost during the session), bit 3 BENCH_INTERNAL_CLOCK
(single-board internal-oscillator build). Any flag other than bit 3 means the session needs
review before analysis. STATS is sent once per second while running, after STOP, after a
lost stack, and on the STATS command.

## REGDUMP (`0x03`), 32 bytes, one packet per module

| Offset | Type | Field |
| ---: | --- | --- |
| 0 | u32 | session_id |
| 4 | u16 | epoch |
| 6 | u8 | slot (1–3) |
| 7 | u8 | count = 24 |
| 8 | 24 | registers `0x00..0x17` |

WAKE and REGDUMP send one packet per present module, in slot order. REGDUMP is refused with
`ERR REGDUMP BUSY` unless the stack is woken and stopped (RREG is invalid in RDATAC).

## MVDD (`0x06`)

| Offset | Type | Field |
| ---: | --- | --- |
| 0 | u32 | session_id |
| 4 | u16 | epoch |
| 6 | u8 | phase: 0 INIT (WAKE), 1 START, 2 STOP, 3 RECOVERY |
| 7 | u8 | frames averaged (16) |
| 8 | u8 | entry count (modules) |
| 9 | 14 × n | entries |

Entry: `u8 slot`, `u8 flags` (bit 0 AVDD_LOW, bit 1 READ_FAILED), `i32 avdd_code` (mean
raw code of channels 1, 2, 5, 6), `i32 dvdd_code` (mean of channels 3, 4), `u16 avdd_mv`,
`u16 dvdd_mv`. AVDD = 2 × V and DVDD = 4 × V with V = code × 4.5 V / 2²³
[DS-verified SBAS499C §9.3.1.1.4 p.21, Table 9 p.38]. A0.7 only; the A0.5 path keeps
its milestone-1 behaviour and sends no MVDD packet.

## TEXT (`0x04`)

UTF-8 without a terminator. A command reply is `OK <CMD>[ details]` or `ERR <CMD> <reason>`;
an unknown or malformed command receives a bare `ERR`. ESP-IDF log lines, including every
stack-core message, are TEXT packets of the form `I (<ms>) neuronic: …`, so a host treats
TEXT as the reply to its command only when it is exactly `ERR` or starts with `OK <CMD>` or
`ERR <CMD>`. Reasons: `BUSY` (wrong state), `RANGE` (bad argument), and the core result
names `HAL`, `NO_CLOCK`, `AMBIGUOUS`, `BOARD`, `READBACK`, `REFUSED`, `BUDGET`,
`STACK_LOST`.

**Order.** One transmit task sends every packet, in the order it was queued. The packets
that belong to a reply (HELLO, one REGDUMP per module, STATS, MVDD) are queued before the
`OK <CMD>` line, so a host has the whole reply when OK arrives; a host that sees OK without
the expected packet knows it was lost in transport. While running, the sampling task never
waits for the transmit queue: a log line or telemetry packet that does not fit is dropped
and counted in `tx_errors`. A periodic STATS can arrive between a STATS command and its
reply; the last STATS before `OK STATS` is the reply.

## HELLO (`0x05`)

JSON sent at boot, on every new TCP connection and on the HELLO command:

| Key | Meaning |
| --- | --- |
| `protocol` | 3 |
| `fw_version`, `git_sha`, `idf_version`, `board` | build identity |
| `state` | `OFF`, `READY`, `RUNNING` or `FAULTED` |
| `variant` | `"A07"`, `"A05"`, or `null` before a successful WAKE and after a failed WAKE, a read-back failure or SLEEP |
| `modules`, `slot_bitmap` | N and the slot map |
| `slots` | `[{"slot":1,"id":"0x3D","rev_id":1}, …]`: ID register and its REV_ID bits [7:5] |
| `pins` | the J11 GPIO numbers in use |
| `sclk_hz`, `sclk_max_hz`, `rate_sps` | bus clock, its cap (1 MHz until P-04), sample rate |
| `vcap1_wait_ms`, `ref_settle_ms` | start-up waits; WAKE takes about 2 × `vcap1_wait_ms` + `ref_settle_ms` |
| `startup_rule` | `"c-prime"` (`A0_7_FIRMWARE.md` §1) |
| `bench_internal_clock` | true only for the single-board fallback build |
| `bias`, `lead_off` | always `"off"` |
| `bench_only`, `notice` | `true` and the bench-only warning |
| `before_wake` | `"close SW1 (battery) before WAKE"` |

The bench-only warning is also logged as a TEXT packet at boot.

## Commands

Case-sensitive ASCII lines: `HELLO`, `WAKE`, `MODE TEST|SHORT|NORMAL|MVDD`,
`RATE 250|500|1000`, `SCLK <hz>`, `START`, `STOP`, `SLEEP`, `REGDUMP`, `STATS`. There is
deliberately **no** command to enable bias drive or lead-off, and no raw register write.

| Command | State | Effect and reply |
| --- | --- | --- |
| `HELLO` | any | HELLO, `OK HELLO` |
| `WAKE` | OFF or FAULTED | start-up rule (c′), detection, CONFIG3, reference wait, MVDD (MVDD packet), one REGDUMP per module; `OK WAKE A07 N=3 SLOTS=0x07` or `ERR WAKE <reason>` with IF_EN low |
| `MODE <m>` | READY | writes the mode registers to every module through the write guard and reads them back; `OK MODE` / `ERR MODE READBACK` (IF_EN dropped) |
| `RATE <sps>` | not running | refused with `ERR RATE BUDGET` when the read-time budget does not fit (`A0_7_FIRMWARE.md` §4); before WAKE the budget assumes three modules. Any other value is a bare `ERR` |
| `SCLK <hz>` | not running | 1 Hz … `sclk_max_hz`; `ERR SCLK RANGE` above the cap, `ERR SCLK BUDGET` if the current rate no longer fits; `0` or a non-number is a bare `ERR` |
| `START` | READY after MODE | new session ID; A0.7: MVDD (phase START) and the mode re-applied; RDATAC on every module, START high, then the DRDY interrupt; counters zeroed once START passes its preconditions (READY, MODE, budget), even if its MVDD check then fails, so a refused START keeps the previous STATS; `OK START` |
| `STOP` | RUNNING | START low, DRDY interrupt off, pending frame committed (or discarded if read after a backlog), 1.25 tDR for the conversion in progress (until START + tSETTLE + tDR/4 if no DRDY came yet), SDATAC; A0.7: MVDD (phase STOP) and the mode re-applied; frames drained, STATS; `OK STOP` |
| `SLEEP` | any | STOP if running; then START, RESET_N and PWDN_N low while every CS is high, then IF_EN low and every J11 output in its boot state; `OK SLEEP` |
| `REGDUMP` | READY | one REGDUMP per module; `OK REGDUMP` |
| `STATS` | any | STATS; `OK STATS` |

Packets sent before the first START carry session ID 0. STATS, REGDUMP and MVDD sent after
STOP keep the previous session ID until the next START, so a host opens a recording on the
first DATA packet with a new ID. While running, an epoch break (DRDY timeout or period
anomaly) produces a log line, an MVDD packet with phase RECOVERY, and DATA with the next
epoch number; a lost stack produces a log line, the remaining DATA, then STATS with
FAULTED, and no further DATA. On TCP, a send that fails or stalls for 50 ms disconnects the
client at once, and the server closes its socket within one 250 ms receive poll, ready for
the next client; UART output continues.

## Golden fixtures

`neuronic_p4/test_host/golden/` holds byte-exact packets in whitespace-separated hex.

| File | Content | Written by |
| --- | --- | --- |
| `text_ok_hello.hex`, `regdump_sample.hex`, `data_one_frame.hex` | v1 TEXT, REGDUMP, DATA | C encoder (milestone 1) |
| `stats_sample.hex` | v1 STATS | Python encoder (milestone 1) |
| `data_v3_n1.hex`, `data_v3_n2_gap.hex`, `data_v3_n3_full.hex`, `data_v3_a05.hex` | v3 DATA: N = 1, N = 2 (`0x05`), N = 3 at the 13-frame limit, A0.5 | Python encoder, `python -m neuronic_recorder.goldens` |
| `stats_v3_sample.hex`, `regdump_v3_slot2.hex`, `mvdd_v3_sample.hex` | v3 STATS, REGDUMP, MVDD | Python encoder |

The C host tests rebuild the same inputs, encode them and compare byte for byte, then
decode each v3 DATA fixture with a fresh decoder (no HELLO) and re-encode it. The Python
tests regenerate the v3 fixtures and fail if the files drift.

---

## Appendix: protocol version 1 (legacy, A0.5 milestone 1)

Same framing with version byte `1`.

- **DATA:** `u32 session_id`, `u8 frame_count` (1–25), `u8 reserved` (0), then 40-byte
  frames: `u32` DRDY index, `u64` timestamp µs, `u8` flags (bit 0 LATE, bit 1 STATUS_BAD,
  bit 2 QUEUE_RECOVERED), 27 raw ADS1299 bytes.
- **STATS:** the first 52 bytes of the v3 table.
- **REGDUMP:** `u32 session_id`, `u8 count` (24), 24 registers (29 bytes).
- **TEXT, HELLO:** as in v3; the v1 HELLO had `protocol` 1 and no stack fields.
- **Commands:** as in v3 without `RATE`; WAKE replied after one VCAP1 wait and one REGDUMP.
