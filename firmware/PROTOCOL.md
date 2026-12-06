# Neuronic binary protocol, version 1

The transport is an unframed byte stream. UART uses 921600 baud, 8-N-1. The
optional TCP transport uses port 5299. Both carry the same packet bytes; command
input is ASCII lines ending in LF. All integers are little-endian unless noted.

## Device packet

| Offset | Size | Field |
| ---: | ---: | --- |
| 0 | 2 | Sync `A5 5A` |
| 2 | 1 | Protocol version, `1` |
| 3 | 1 | Packet type |
| 4 | 2 | Payload size, `0..1024` |
| 6 | N | Payload |
| 6+N | 2 | CRC-16/CCITT-FALSE, little-endian |

The CRC covers bytes 2 through `5+N` (version, type, length and payload).
CRC-16/CCITT-FALSE uses polynomial `0x1021`, initial value `0xFFFF`, no
reflection and xorout `0`; `"123456789"` produces `0x29B1`.

### Packet types

**DATA (`0x01`)** has payload `u32 session_id`, `u8 frame_count` (1–25),
`u8 reserved` (zero), followed by `frame_count` 40-byte frames.

**STATS (`0x02`)** is exactly 56 bytes:

| Offset | Type | Field |
| ---: | --- | --- |
| 0 | u32 | session_id |
| 4 | u64 | uptime_us |
| 12 | u32 | drdy_isr_count |
| 16 | u32 | frames_read |
| 20 | u32 | frames_sent |
| 24 | u32 | queue_drops |
| 28 | u32 | late_reads |
| 32 | u32 | status_errors |
| 36 | u32 | spi_errors |
| 40 | u32 | tx_errors |
| 44 | u16 | queue_depth |
| 46 | u16 | queue_capacity |
| 48 | i32 | battery_mv (`-1` means not measured) |

**REGDUMP (`0x03`)** has `u32 session_id`, `u8 count` (=24), and the 24 bytes
for register addresses `0x00..0x17`, inclusive.

**TEXT (`0x04`)** is UTF-8 without a terminator. Replies are `OK <CMD>` or
`ERR <CMD> <reason>`; unknown or malformed commands receive `ERR`. ESP-IDF log
messages are encoded as TEXT packets while the protocol is active.

**HELLO (`0x05`)** is UTF-8 JSON. It reports protocol and firmware versions,
build revision, target and board, J11 GPIO mapping, SCLK, minimum VCAP1 startup
wait, and the bench-only warning. The same bench-only warning is sent as a TEXT
packet at boot.

### Frame, exactly 40 bytes

| Offset | Size | Field |
| ---: | ---: | --- |
| 0 | 4 | DRDY index assigned in the falling-edge ISR |
| 4 | 8 | `esp_timer_get_time()` timestamp in microseconds |
| 12 | 1 | Flags: bit 0 LATE, bit 1 STATUS_BAD, bit 2 QUEUE_RECOVERED |
| 13 | 27 | Unmodified ADS1299 bytes: 3 status, then CH1–CH8 × 3 bytes |

The ADS1299 status prefix is checked with `(raw[0] & 0xF0) == 0xC0`; raw bytes
are never changed. Channel samples are 24-bit two's-complement, MSB first.
The portable helper sign-extends samples for local use without changing wire
data.

## Commands

Commands are case-sensitive ASCII lines: `HELLO`, `WAKE`,
`MODE TEST|SHORT|NORMAL|MVDD`, `START`, `STOP`, `SLEEP`, `REGDUMP`, `STATS`,
and `SCLK <hz>` (1–4,000,000). There is deliberately no command to enable bias
drive or lead-off. `MODE` requires WAKE and a stopped converter. `START`
requires a selected mode. A wrong-state command responds with `ERR <CMD> BUSY`.

On `START`, the device creates a fresh session ID and zeros per-session
counters, sends RDATAC, enables the DRDY interrupt, then raises START. Frames
are queued for a separate transmitter; the default batch is 10. The bounded
512-frame ring holds 2.048 seconds at 250 SPS. Full-ring drops increment
`queue_drops`; the next accepted frame carries QUEUE_RECOVERED. `STOP` lowers
START, disables the interrupt, sends SDATAC, drains queued frames and sends
STATS. STATS is also sent once per second while running.

The `test_host/golden/` directory contains byte-exact packet fixtures in
whitespace-separated hexadecimal. Host unit tests regenerate and compare all
three fixtures.
