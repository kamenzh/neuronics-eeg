# Neuronic protocol, version 4

For the A0.8 board (one or two modules, one ADS1299-6 each) with the ESP32-S3-Zero. **This firmware has not run on a board yet. Bench use with dummy sources only. Never connect electrodes to people or animals: the boards have no isolation.**

The device sends packets. The computer sends text lines. Both go over the same byte stream: USB Serial/JTAG, or TCP port 5299 over Wi-Fi. All numbers are little-endian unless a line says otherwise. Every reserved byte is sent as 0 and must be ignored by the reader.

Exact byte examples of every packet are in [test_host/golden](test_host/golden). They are written by a Python script from this page, and the C code must produce the same bytes.

## 1. Frame around every packet

| Offset | Size | Field |
| ---: | ---: | --- |
| 0 | 2 | Sync `A5 5A` |
| 2 | 1 | Version, `4` |
| 3 | 1 | Packet type |
| 4 | 2 | Payload length N, 16 to 1024 |
| 6 | N | Payload |
| 6+N | 2 | CRC-16/CCITT-FALSE over bytes 2 to 5+N |

CRC: polynomial `0x1021`, start value `0xFFFF`, no reflection, no final XOR. The text `123456789` gives `0x29B1`. The frame is the same as in versions 1 and 3, so one reader can find all three and then look at the version byte.

Reader rule: search for the sync. If version, length or CRC is wrong, skip **one** byte and search again. Unknown packet types with a good CRC are skipped, not treated as an error.

## 2. Common part, first 16 bytes of every payload

| Offset | Type | Field |
| ---: | --- | --- |
| 0 | u32 | `packet_seq`. Goes up by 1 for each packet the device makes, starts at 0 after a restart. A jump means lost packets |
| 4 | u32 | `boot_id`. Random number, new after every restart of the controller |
| 8 | u8 | Flags. Bit 0 `SYNTHETIC`: made by the `SIM` source, **not a measurement**. Bit 1 `DEBUG_BUILD` |
| 9 | u8 | reserved |
| 10 | u16 | `epoch`. 0 for the first recording of a session, +1 for each automatic new start |
| 12 | u32 | `session`. Goes up by 1 at each `START` or `SIM START`. 0 = no recording since the restart |

**One recording is one combination of `boot_id`, `session` and `epoch`.** Two recordings must never be joined. An automatic new start after a fault makes a new recording.

## 3. Packet types

| Type | Name | Payload length | When |
| ---: | --- | ---: | --- |
| `0x01` | DATA | 28 + frames | while recording |
| `0x02` | STATS | 148 | once per second and on command. Left out while 4 or more other packets wait, the counters only grow |
| `0x03` | CONFIG | 44 | one per board: at start, at each recording, on `REGDUMP`, and in READY after `MODE`, `BIAS ON` and `BIAS OFF` |
| `0x04` | REPLY | 16 + text | answer to a command |
| `0x05` | HELLO | 16 + JSON | at start and on command |
| `0x06` | SUPPLY | 80 | supply measurement at start and on command |
| `0x07` | STATE | 40 | each change of state or start step |
| `0x08` | BEGIN | 40 | a recording begins |
| `0x09` | END | 60 | a recording ends |
| `0x0A` | SPITEST | 84 | progress and result of the SPI tests |
| `0x0B` | LOG | 16 + text | plain sentence for the user |
| `0x0C` | APP | 16 + JSON | written by the ESP32 part: self-test, Wi-Fi state |

**Order.** BEGIN and the CONFIG packets of a recording come before its first DATA. All its DATA come before its END. If the reader is too slow, packets are missing, but the order never changes.

Time is counted in ticks of the capture clock: 80 ticks = 1 us, 64 bits, starts near 0 when the controller starts.

### DATA (`0x01`)

Every DATA packet can be decoded alone.

| Offset | Type | Field |
| ---: | --- | --- |
| 0 | 16 bytes | common part |
| 16 | u8 | `boards`: `1` = base only, `3` = base and expansion. Nothing else is valid |
| 17 | u8 | bytes per chip, always 21 |
| 18 | u8 | `frame_count`, 1 to 30 for one board, 1 to 16 for two |
| 19 | u8 | ticks per us, 80 |
| 20 | u16 | samples per second, 250 |
| 22 | u8 | input mode (below) |
| 23 | u8 | gain: 1, 2, 4, 6, 8, 12 or 24 |
| 24 | u8 | BIAS: `255` = off, else the number of sense pairs 0, 1, 2, 3 or 6 |
| 25 | 3 bytes | reserved |
| 28 | ... | frames |

One frame:

| Offset | Type | Field |
| ---: | --- | --- |
| 0 | u32 | `index`: number of the sample in this recording, from 0 |
| 4 | u64 | time of the DRDY edge of the base, ticks |
| 12 | u64 | time of the DRDY edge of the expansion. **Only with two boards** |
| 12 or 20 | 21 bytes | raw frame of the base |
| 41 | 21 bytes | raw frame of the expansion. Only with two boards |

A frame is 33 bytes with one board and 62 with two.

A jump in `index` is a gap: the sample was measured but the queue was full. It is counted in STATS and END. The device never fills a gap. A full queue loses the **newest** samples and never one that already waits. So after a time without radio the samples from its beginning always arrive, without a gap, up to the size of the queue.

**Raw frame, unchanged from the chip:** 3 status bytes, then 6 channels with 3 bytes each, high byte first, two's complement. Volts at the input = code x 4.5 / gain / 8388608. Channel k of the base is channel k, channel k of the expansion is channel 6 + k.

Status, 24 bits, highest first: `1100`, 8 bits lead-off P, 8 bits lead-off N (lead-off is never on, ignore them), then four bits:

| Bit of status byte 3 | Signal | Healthy base | Healthy expansion |
| ---: | --- | :---: | :---: |
| 3 | GPIO4, slot code | 0 | 1 |
| 2 | GPIO3, slot code | 1 | 0 |
| 1 | GPIO2, supplies of this board good | 1 | 1 |
| 0 | GPIO1, marker line, only reported | 1 | 1 |

**Synthetic frames** have the status bytes `53 59 4E` ("SYN") for every board, in addition to the flag. A real frame can never start with 5. Their channel codes follow a formula, so the whole path can be checked bit by bit: channel c (1 to 12) at sample `index` has `p = (index * c) mod 250`, `v = p` if `p < 125`, else `250 - p`, and code = `(v - 62) * 18`. This is a triangle with c Hz and about 50 uV at gain 12.

Input modes:

| Value | Name | Channel registers |
| ---: | --- | --- |
| 0 | NORMAL | electrode inputs |
| 1 | SHORT | inputs shorted inside the chip |
| 2 | TEST | internal test signal, 1.875 mV, 0.98 Hz |
| 3 | SUPPLY | channels 1, 2, 5, 6: half of the 5 V supply. Channels 3, 4: a quarter of the 3.3 V supply. Gain 1 |
| 4 | TEMP | temperature: (uV - 145300) / 490 + 25 degrees C. Gain 1 |

### STATS (`0x02`)

The counters count from the restart of the controller and stop at their maximum. They are never reset.

| Offset | Type | Field |
| ---: | --- | --- |
| 0 | 16 bytes | common part |
| 16 | u64 | time now, ticks |
| 24 | u8 | state (section 4) |
| 25 | u8 | start step |
| 26 | u8 | boards found: 0, 1 or 3 |
| 27 | u8 | automatic new starts used, 0 to 3 |
| 28 | u16 | last fault code, 0 = none since the last `WAKE` or `START` |
| 30 | u16 | reserved |
| 32 | u32 | `samples_read`: complete and accepted |
| 36 | u32 | `samples_good`: held back for 20 ms without a fault |
| 40 | u32 | `samples_discarded`: thrown away because of a fault |
| 44 | u32 | `edges_lost`: DRDY edges lost **before** the read |
| 48 | u32 | `samples_lost`: good samples lost **after** the read, queue full |
| 52 | u32 | `samples_unsent`: samples in DATA packets that the connection did not take |
| 56 | u32 | `control_lost`: other packets lost because their queue was full |
| 60 | u32 | `reads_late` |
| 64 | u32 | `edges_missing` |
| 68 | u32 | `edges_extra` |
| 72 | u32 | `skew_errors` |
| 76 | u32 | `period_errors` |
| 80 | u32 | `status_errors`: wrong prefix or slot code |
| 84 | u32 | `power_faults`: GPIO2 low |
| 88 | u32 | `run_ok_falls` |
| 92 | u32 | `spi_errors` |
| 96 | u32 | `faults`: all faults |
| 100 | u32 | `recordings` |
| 104 | u32 | `commands_refused` |
| 108 | u32 | `marker_differs`: samples in `samples_read` whose GPIO1 differs between the boards |
| 112 | u32 | samples waiting in the queue |
| 116 | u32 | size of the queue |
| 120 | u32 | highest number that ever waited |
| 124 | u32 x 2 | shortest DRDY period of base and expansion in this recording, ticks. 0 = none yet |
| 132 | u32 x 2 | longest DRDY period, ticks |
| 140 | u32 | largest distance between the two edges of a pair in this recording, ticks |
| 144 | u32 | longest time from the first edge to the end of the read in this recording, ticks |

`samples_unsent` is written by the ESP32 part. A gap in `packet_seq` shows the same loss to the computer.

### CONFIG (`0x03`)

| Offset | Type | Field |
| ---: | --- | --- |
| 0 | 16 bytes | common part |
| 16 | u8 | slot: 1 base, 2 expansion |
| 17 | u8 | number of registers, 24 |
| 18 | u16 | reserved |
| 20 | 24 bytes | registers `0x00` to `0x17`, **as read back from the chip** |

### SUPPLY (`0x06`)

| Offset | Type | Field |
| ---: | --- | --- |
| 0 | 16 bytes | common part |
| 16 | u8 | reason: 0 start, 1 command |
| 17 | u8 | boards: 1 or 3 |
| 18 | u8 | samples averaged, 16 |
| 19 | u8 | result per board: bit 0 base outside the limits, bit 1 expansion outside |
| 20 | i32 x 6 | mean code of channels 1 to 6, base |
| 44 | u16 | 5 V supply of the base, mV, from channels 1, 2, 5, 6 |
| 46 | u16 | 3.3 V supply of the base, mV, from channels 3, 4 |
| 48 | i32 x 6 | expansion, 0 if there is none |
| 72 | u16 | 5 V supply of the expansion, mV |
| 74 | u16 | 3.3 V supply of the expansion, mV |
| 76 | u32 | reserved |

### STATE (`0x07`)

| Offset | Type | Field |
| ---: | --- | --- |
| 0 | 16 bytes | common part |
| 16 | u64 | time, ticks |
| 24 | u8 | state |
| 25 | u8 | start step, 0 outside STARTING |
| 26 | u16 | last fault code, 0 = none. Stays during a new start, until the next `WAKE` or `START` |
| 28 | u8 | automatic new starts used |
| 29 | u8 | 1 = a new start follows by itself |
| 30 | u8 | boards found |
| 31 | u8 | reserved |
| 32 | u32 | detail of the fault (section 5). **Only valid when the state is REST or LOCKED**, or OFF directly after a fault that came while `SLEEP` was ending the recording. Else 0 |
| 36 | u32 | time this step normally needs, ms. 0 = no fixed time |

### BEGIN (`0x08`)

| Offset | Type | Field |
| ---: | --- | --- |
| 0 | 16 bytes | common part |
| 16 | u64 | time of START, ticks |
| 24 | u8 | boards |
| 25 | u8 | input mode |
| 26 | u8 | gain |
| 27 | u8 | BIAS as in DATA |
| 28 | u16 | samples per second |
| 30 | u16 | reserved |
| 32 | u32 | hold-back time, us (20000) |
| 36 | u16 | fault that ended the recording before, only if this is an automatic new start |
| 38 | u16 | reserved |

### END (`0x09`)

| Offset | Type | Field |
| ---: | --- | --- |
| 0 | 16 bytes | common part |
| 16 | u16 | cause: 0 = stopped by command, else the fault code |
| 18 | u8 | bit 0 `ALL_INVALID`: the start of the fault is not known, or it lies less than 16.05 ms after the last good sample (`RUN_OK_FELL`), or before it (other faults). **Throw away the whole recording** |
| 19 | u8 | reserved |
| 20 | u64 | time of START, ticks |
| 28 | u64 | time of the end: START low, or the start of the fault, ticks |
| 36 | u32 | `samples_read` of this recording |
| 40 | u32 | `samples_good` of this recording |
| 44 | u32 | `samples_discarded` of this recording |
| 48 | u32 | `samples_lost` of this recording, queue full |
| 52 | u32 | index of the last good sample, `0xFFFFFFFF` = none |
| 56 | u32 | detail of the fault |

`samples_read = samples_good + samples_discarded`. DATA carries `samples_good - samples_lost` samples. A recording without an END packet is incomplete.

### SPITEST (`0x0A`)

| Offset | Type | Field |
| ---: | --- | --- |
| 0 | 16 bytes | common part |
| 16 | u8 | kind: 1 register test (C4.1), 2 ID test with both sampling points (C4.2) |
| 17 | u8 | boards |
| 18 | u8 | progress: 0 running, 1 finished, 2 stopped by command, 3 ended by a fault |
| 19 | u8 | slot of the first error, 0 = none |
| 20 | u32 | rounds done |
| 24 | u32 | rounds wanted |
| 28 | u64 x 2 | bits compared, base and expansion |
| 44 | u32 x 2 | wrong bits |
| 52 | u32 x 2 | rounds with an error, at most one per round and board |
| 60 | u32 | round of the first error, the first round is 0 |
| 64 | u8 | register of the first error |
| 65 | u8 | expected |
| 66 | u8 | read |
| 67 | u8 | reserved |
| 68 | u32 x 2 | kind 2: good IDs, MISO sampled at the falling edge of SCLK |
| 76 | u32 x 2 | kind 2: good IDs, sampled half a clock later. **This is the normal point** |

The ESP32-S3 always samples half a clock after the falling edge. All normal traffic (registers, samples, `SPITEST`) uses this point. Only `SPITEST ID` also reads at the falling edge.

### HELLO (`0x05`)

JSON with these keys: `protocol` (4), `firmware`, `git`, `dirty`, `build` (`release` or `debug`), `reset_reason`, `boot_id`, `state`, `boards`, `sps` (250), `spi_hz` (1000000), `ticks_per_us` (80), `queue_seconds` (how many seconds of samples fit into the queue, rounded down), `synthetic`, `hardware_tested` (false), `notice`. A reader must accept more keys.

### APP (`0x0C`)

JSON, written by the ESP32 part. One packet can have several keys, and a reader must accept more. No packet contains a password, except the answer to `WIFI SHOW` over USB. Text is always correct UTF-8.

**Key `wifi`.** Two kinds of packets use it. Tell them apart by `from_ticks`.

*1. The state of the network*: the answer to `WIFI STATUS`, and by itself after every change. It has no `from_ticks`. It stands in the same packet as `health`.

| Key inside `wifi` | Values |
| --- | --- |
| `mode` | traffic pattern now: `normal`, `off`, `idle`, `continuous`, `burst` |
| `network` | `own` = own access point, `other` = the network of `WIFI JOIN`. While the radio is off: what is set, even if the module had fallen back to its own |
| `name` | name of the network that is to be joined. **Only over USB, and only if one is set.** Over TCP it is left out, because recordings keep every byte and people share them |
| `state` | `own`: the access point is on. `joining`: looks for the network or waits for an address. `joined`: has an address. `off`: radio off |
| `own_name` | name of the own access point, `Neuronic-` and four hex digits of the MAC address |
| `address` | address of the module now, `""` = none yet. In the own access point always `192.168.4.1` |
| `port` | 5299 |
| `works` | `true`, or `false` if the radio did not start |
| `back_to_own` | `true`: a network is set, but the module gave up and opened its own access point |
| `problem` | why the last try to join failed: `none`, `network not found`, `wrong password`, `no connection or no address` |

A **missing network**: `state` is `joining` and `problem` becomes `network not found`. A **wrong password**: the same with `wrong password`. The module cannot always tell the two apart from a weak signal, so the text is a hint. After 30 s without an address it opens its own access point: `network` `own`, `state` `own`, `back_to_own` `true`, and `problem` keeps the reason. The same happens 60 s after a network was lost. It then stays there until the next restart, `WIFI JOIN` or `WIFI AP`. The stored network is tried again after a restart.

```json
{"wifi":{"mode":"normal","network":"own","name":"School","state":"own","own_name":"Neuronic-A1B2","address":"192.168.4.1","port":5299,"works":true,"back_to_own":true,"problem":"wrong password"},"health":{}}
```

*2. The report of a traffic pattern* (Test G3): one when it begins, one when it ends.

| Key inside `wifi` | Meaning |
| --- | --- |
| `mode` | `off`, `idle`, `continuous` or `burst` |
| `from_ticks` | when the pattern really began, in ticks of this boot. For `off`: after the radio stopped |
| `to_ticks` | when it ended. **Only when the pattern has ended** |

```json
{"wifi":{"mode":"off","from_ticks":1234567890,"to_ticks":2034567890}}
```

The last report waits in the module without a time limit, and **every new connection gets it again** right after its first packets. So it also arrives if the computer needs a minute or more to connect after `WIFI MODE OFF`, or if the connection broke while it was sent. A reader must therefore accept the same report twice, and compare `from_ticks` to know a new one.

`WIFI MODE OFF`: the reply comes first. Then the module stops taking samples out of the queue, closes the connection and switches the radio off. With the radio off nothing can be sent. The recording goes on, the samples wait in the queue, and all packets come when the radio is back and the computer has connected again. Use only samples whose DRDY times lie fully between `from_ticks` and `to_ticks`. If the time until the new connection is longer than `queue_seconds`, its first part is there and the rest is a gap. Never join two such blocks into one signal.

| Pattern | What the radio does |
| --- | --- |
| `IDLE` | data only in the first 50 ms of every 2 s |
| `BURST` | sends without a pause in the first 100 ms of every 500 ms, then nothing |
| `CONTINUOUS` | sends without a pause |

"Without a pause": when no data waits, the module sends APP packets with the key `filler`. Ignore them.

A pattern other than `OFF` ends early if the connection breaks.

**Key `health`** (with `WIFI STATUS`):

| Key | Meaning |
| --- | --- |
| `heap`, `heap_lowest`, `heap_block` | free memory now, the lowest ever, the largest block, bytes |
| `stack_sampling`, `stack_connection` | bytes of the two stacks that were never used |
| `edge_late_ticks` | longest time from a DRDY edge to its interrupt. It does not change the time stamps |
| `run_ok_off_ns`, `run_ok_off_longest_ns` | time from the last fall of `RUN_OK` to `IF_EN` low, as the chip itself measured it, and the longest. 0 = none yet |
| `flash_writes_refused` | writes to the flash that something tried while a board was on. Must be 0 |
| `switched_off_by` | ways that switched `IF_EN` off before the last restart, `""` = none: `panic`, `exception`, `watchdog`, `restart`, `supply` |

**Key `selftest`** (with `SELFTEST`): each test is `OK`, `FAIL` or `NOT TESTED`. `result` is `FAIL` if one failed. Then come measured numbers.

### REPLY (`0x04`) and LOG (`0x0B`)

UTF-8 without a zero at the end. A REPLY is `OK <COMMAND>`, `OK <COMMAND> <details>` or `ERR <COMMAND> <REASON>`. An unknown line gets `ERR ? UNKNOWN`. `ERR ? BUSY`: another computer controls the module. That reply has `packet_seq` 0 and does not count in the row. Over TCP the connection is closed after it. Packets that belong to a reply (HELLO, STATS, CONFIG) come before the REPLY. A LOG is only for reading.

## 4. States

| Value | State | Meaning |
| ---: | --- | --- |
| 0 | OFF | safe, `IF_EN` low |
| 1 | STARTING | start sequence of BENCH C3 |
| 2 | READY | chips checked and configured, START low |
| 3 | RUNNING | recording |
| 4 | STOPPING | one more sample, then START low, then 20 ms so that the last samples can become good |
| 5 | TESTING | SPI test |
| 6 | MEASURING | supply measurement by command |
| 7 | REST | after a fault, at least 250 ms, then a new start |
| 8 | LOCKED | after a fault, stays off until `WAKE` or `SLEEP` |
| 9 | SIM | synthetic recording, `IF_EN` low |

| Step | In STARTING | Normal time |
| ---: | --- | ---: |
| 1 | pins safe, rest since the last switch-off | up to 250 ms |
| 2 | wait for `RUN_OK` | up to 1 s |
| 3 | `RUN_OK` must stay high | 35 ms |
| 4 | chips on, VCAP1 charges | 10 s |
| 5 | reset, ID and slot code | |
| 6 | configuration and read-back | |
| 7 | reference settles | 1 s |
| 8 | supply measurement | about 120 ms |
| 9 | chosen input mode and read-back | |

## 5. Fault codes

"New start" means: the device tries again by itself, at most three times since the last `WAKE`, `START`. The others need a person first.

| Code | Name | New start | Meaning | Detail |
| ---: | --- | :---: | --- | --- |
| 1 | RUN_OK_FELL | yes | A supply or the clock on the board failed, or a wire came off | |
| 2 | RUN_OK_LOW | yes | `RUN_OK` is low but no edge was seen. The start of the fault is not known | |
| 3 | RUN_OK_TIMEOUT | yes | The board did not report ready within 1 s. EEG supply off, wire `RUN_OK` missing, or in single use the wire in `J18` missing | |
| 4 | RUN_OK_STUCK | no | `RUN_OK` is high while `IF_EN` is low | |
| 5 | BOARD_POWER | yes | GPIO2 low in a sample: supplies of one board out of range | slot |
| 6 | BOARD_POWER_START | no | The same while starting | slot |
| 10 | NO_ANSWER | no | The base does not answer | byte read |
| 11 | WRONG_ID | no | Not an ADS1299-6 | slot x 256 + ID |
| 12 | ID_UNSTABLE | no | Two reads differ | slot |
| 13 | WRONG_SLOT | no | Slot code does not fit the chip select | slot x 256 + GPIO |
| 14 | BOARD_COUNT | no | Other number of boards than asked for or than before the fault | boards found: 0 none, 1 the base, 3 both |
| 15 | GPIO_NOT_INPUT | no | A GPIO of the chip is an output | slot x 256 + GPIO |
| 20 | READBACK | no | A register reads back wrong | slot x 65536 + register x 256 + value read |
| 21 | WRITE_REFUSED | no | The register guard refused a value. Error in the firmware | slot x 65536 + register x 256 + value |
| 22 | SUPPLY_RANGE | no | Supply measurement outside the limits | boards outside, as in SUPPLY |
| 30 | SPI_ERROR | yes | The SPI driver reported an error | driver code |
| 31 | READ_LATE | yes | The read did not fit before the next conversion | |
| 40 | EDGE_MISSING | yes | No DRDY edge in time | slot, 0 = not known which |
| 41 | EDGE_SECOND_MISSING | yes | Only one chip had an edge | slot that is missing |
| 42 | EDGE_EXTRA | yes | One edge too many | slot |
| 43 | SKEW | yes | Edges of a pair too far apart | ticks |
| 44 | PERIOD | yes | Period wrong, for example a lost or added master clock | slot x 2^24 + ticks. If the first periods of a start differ too much: the longest of them, which can also be the right one |
| 45 | EDGE_LOST | yes | The capture queue lost edges | number |
| 46 | EDGE_AFTER_STOP | yes | Conversions go on although START is low | slot |
| 50 | STATUS_PREFIX | yes | Status does not start with `1100` | slot x 256 + byte |
| 51 | STATUS_SLOT | yes | Slot code in the status changed | slot x 256 + byte |
| 60 | INDEX_LIMIT | no | The sample number reached its end, after 198 days | |
| 61 | INTERNAL | no | Impossible state in the firmware | |

After every fault `IF_EN` is low and BIAS is off.

## 6. Commands

One line of printable text, at most 255 bytes, ended by LF or CR LF. Capital letters as shown, one or more blanks between words. A longer line, a control character or a zero makes the whole line invalid. The device answers every line that is not empty with exactly one REPLY.

Reasons after `ERR`: `UNKNOWN`, `RANGE` (value not allowed), `STATE` (not possible now), `BIAS` (switch BIAS off first), `CODE` (second step of BIAS wrong or too late), `FAULT <code>`, `LINK` (not over this connection), `STORE` (the setting could not be saved, nothing changed), `BUSY` (another computer has the module).

| Command | Allowed in | Effect |
| --- | --- | --- |
| `HELLO` | always | HELLO |
| `STATS` | always | STATS |
| `WAKE` | OFF, LOCKED | Start sequence up to READY. `WAKE 1` or `WAKE 2` demands that number of boards, `WAKE` takes what it finds. The answer only says that it began. STATE tells the rest, after about 11.5 s |
| `SLEEP` | always | Ends a recording properly, then OFF. Also ends LOCKED and SIM |
| `MODE <mode> [gain]` | OFF, READY, LOCKED | `NORMAL`, `SHORT`, `TEST` with gain 1, 2, 4, 6, 8, 12, 24 (12 if left out). `SUPPLY`, `TEMP` only with gain 1. In READY it is written and read back at once, otherwise at the next start. After a restart: `NORMAL 12` |
| `START` | READY | New session, new recording |
| `STOP` | always | RUNNING: ends the recording after one more sample. REST: no new start, OFF. STARTING: goes on to READY but does not record. TESTING: ends the test. SIM: ends it. Otherwise no effect |
| `REGDUMP` | READY | Reads all registers, CONFIG per board |
| `SUPPLY` | READY, BIAS off | Supply measurement, SUPPLY packet, back to READY |
| `SPITEST [rounds]` | READY, BIAS off | C4.1: 1 to 1000000 rounds, 100000 if left out. SPITEST packet every 1000 rounds and at the end. `STOP` ends it. The configuration is written again afterwards |
| `SPITEST ID` | READY, BIAS off | C4.2: 100 reads of the ID per board and sampling point |
| `BIAS ARM <pairs>` | READY | First step: 0, 1, 2, 3 or 6 pairs. Reply `OK BIAS ARM <pairs> CODE <n>` |
| `BIAS ON <pairs> <n>` | READY | Second step, within 30 s, with the same pairs and the number of the reply. Any other command in between except `HELLO` and `STATS` cancels it. Only the base drives BIAS |
| `BIAS OFF` | READY | BIAS off |
| `SIM START [boards]` | OFF | Synthetic recording with 1 or 2 boards (2 if left out). `IF_EN` stays low |
| `SIM STOP` | SIM | Same as `STOP` |
| `SELFTEST` | OFF | ESP32 part: test of the bare module. APP packet, then `OK SELFTEST PASSED` or `OK SELFTEST FAILED` |
| `REBOOT` | OFF, LOCKED | ESP32 part: restart |
| `WIFI STATUS` | always | ESP32 part: APP packet, never with a password |
| `WIFI SHOW` | always, USB only | ESP32 part: name and password of the own access point, and the address of the module now. Reply `OK WIFI SHOW "<name>" "<password>" <address>`, quoted like in `WIFI JOIN`. The address is missing while the module has none, and the reply then ends with a space |
| `WIFI AP` | OFF, USB only | Own access point from now on |
| `WIFI JOIN "<name>" "<password>"` | OFF, USB only | Join a network from now on. Name 1 to 32 bytes, password 8 to 63. Inside the quotes write `\"` for a quote and `\\` for a backslash. See below for other letters |
| `WIFI MODE OFF <s>` | always | Bench G3: radio off for 10 to 3600 s, then back by itself |
| `WIFI MODE IDLE <s>`, `CONTINUOUS <s>`, `BURST <s>` | always, TCP only | Bench G3: traffic pattern for 10 to 3600 s, then normal |

`MODE` keeps BIAS as it is, so that G9 can compare. Every start sequence and every fault switches BIAS off.

**Names and passwords in other letters.** The module passes the bytes of `WIFI JOIN` on unchanged. Send them as UTF-8, that is what phones and routers use. The limits count **bytes**: a Cyrillic letter has two, so a name can have at most 16 of them. In JSON, bytes that are no correct UTF-8 become `?`. A password with letters outside ASCII is allowed here, but not every router accepts one.

There is no command for the sample rate, the SPI clock, lead-off or a single register.

## 7. What the reader must do

1. Save every received byte before decoding.
2. Open a new recording for each new `boot_id`, `session` and `epoch`. Never join two.
3. Treat a missing `packet_seq` and a jump in `index` as gaps and show them.
4. If END says `ALL_INVALID`, mark the whole recording as bad.
5. Never show or store a packet with `SYNTHETIC` as a measurement. If the flag and the status bytes disagree, reject the packet.

## 8. One computer at a time

The first computer that connects over TCP, or that sends a line over USB, has the module. A second one gets `ERR ? BUSY` and cannot disturb it. The module is free again when

- the TCP connection is closed, or the computer does not answer for 5 s (keep-alive), or takes no byte for 10 s,
- the USB cable is pulled out, or the program does not read for 3 s.

While nobody is connected, nothing is taken out of the queues. The recording goes on and the oldest samples stay. The next computer gets them first.
