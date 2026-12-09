# Neuronic PC recorder

This Python 3.13 recorder is a **bench-only** tool for the ESP32-P4 packet protocol
([`firmware/PROTOCOL.md`](../firmware/PROTOCOL.md)): protocol v3 for the A0.7 stack (one to
three ADS1299-6 modules, 6/12/18 channels) and for A0.5 (one ADS1299, 8 channels), and v1
for files recorded by milestone-1 firmware. No person may be connected. Every received serial/TCP
byte is preserved verbatim in `stream.bin`; signed channel codes and timing,
loss and device statistics are written separately. The simulator uses
synthetic signals and needs no EEG hardware.

## Install on Windows

From the repository root in PowerShell:

```powershell
py -3.13 -m venv software\.venv
software\.venv\Scripts\python.exe -m pip install -r software\requirements.txt
software\.venv\Scripts\python.exe -m pip install matplotlib  # optional, for plot
```

Run the commands from `software`, where the package lives. Recordings always
go to the repository's ignored `data\sessions` folder, whatever the working
directory, and `--out` refuses a folder inside the repository but outside
`data\`, which Git would track:

```powershell
cd software
.\.venv\Scripts\python.exe -m neuronic_recorder hello --port COM4
.\.venv\Scripts\python.exe -m neuronic_recorder record --mode TEST --duration 60 --port COM4
.\.venv\Scripts\python.exe -m neuronic_recorder record --mode TEST --duration 60 --rate 500 --port COM4
.\.venv\Scripts\python.exe -m neuronic_recorder record --mode TEST --duration 60 --tcp 192.0.2.10:5299
.\.venv\Scripts\python.exe -m neuronic_recorder report ..\data\sessions\<session-folder>
.\.venv\Scripts\python.exe -m neuronic_recorder plot ..\data\sessions\<session-folder>
.\.venv\Scripts\python.exe -m neuronic_recorder simulate --loopback --duration 2
.\.venv\Scripts\python.exe -m neuronic_recorder simulate --loopback --slots 0x05 --epoch-break-every 400
```

The serial rate is 921600 baud. `hello`, `wake`, `mode`, `rate`, `regdump`, `stats`,
`sleep` and `sclk` send one command and display the reply (`regdump` prints one register
dump per module). A reply whose `OK` line arrives without its packet fails at once. To run the fake
device as a TCP server, use
`python -m neuronic_recorder simulate --tcp-listen 5299`. The simulator emits v3 by
default: `--variant A07|A05`, `--slots 0x01|0x03|0x05|0x07`, `--protocol 1|3` and
`--avdd-low` choose the device. Fault-injection options are `--drop-every`,
`--duplicate-every`, `--reorder-every`, `--crc-every`, `--garbage-every`, `--late-every`,
`--status-bad-every`, `--queue-recovered-every`, `--epoch-break-every`,
`--gpio2-low-every`, `--slot-mismatch-every`, `--mark-disagree-every`,
`--stalled-every`, `--ref-fault-every` and `--initial-drdy-index`. It applies the
firmware's read-time budget, so `RATE 1000` with three modules is refused.

## Command sequence and device semantics

`record` sends HELLO, SLEEP, WAKE, RATE (only with `--rate`), MODE, REGDUMP, STATS and
START, records, then sends STOP, STATS and SLEEP. The first SLEEP gives every recording a
fresh power-down and reset, because the firmware refuses WAKE while awake. The final SLEEP
leaves IF_EN and every J11 output low. A0.7 WAKE uses start-up rule (c′) and waits for
2 × `vcap1_wait_ms` + `ref_settle_ms` from HELLO, so the recorder allows that plus 4 s
(about 11 s with the defaults). A command finishes when both its expected packet and its
`OK`/`ERR` line have arrived; WAKE also sends one REGDUMP per module and an MVDD packet.
STOP and SLEEP may take up to 12 s.

The firmware also sends its ESP-IDF log lines as TEXT packets. Only `OK <CMD>`,
`ERR <CMD> ...` or a bare `ERR` counts as a reply. Every other TEXT packet is
kept in `session.json` as `device_text_log`.

The firmware creates the session ID at START. STATS and REGDUMP sent earlier
carry ID 0 or the previous session's ID. The recording therefore opens on the
first DATA packet whose ID was not seen before START. The serial transport
opens the port with DTR and RTS deasserted, so opening it does not reset the
board.

## Session contents and interpretation

Each session directory contains:

* `stream.bin`: all received bytes, including text replies, malformed packets,
  CRC failures, and bytes received before the first session ID is learned.
* `frames.csv`: per-frame DRDY counter, device timestamp, host chunk-arrival
  monotonic timestamp, flags, the status bytes of every module (concatenated hex), the
  epoch, then one signed raw code column per channel, named by the global channel number
  (`ch1_code`…`ch6_code`, `ch13_code`…`ch18_code` for a `0x05` stack; `ch1_code`…`ch8_code` for A0.5).
* `stats.csv`: every STATS packet, with the v3 epoch, recovery, session-flag and
  per-slot counters.
* `session.json`: protocol version, HELLO (the one requested after WAKE, RATE and MODE,
  so it names the woken variant, slots, IDs and rate; the pre-WAKE HELLO is kept as
  `hello_before_wake`), the stack (variant, slot bitmap, modules,
  channel numbers), register dumps per slot, MVDD reports, mode, CHnSET-decoded gain per
  channel, 4.5 V reference assumption, per-channel LSB, SCLK, host/Python/Git metadata,
  command log, start/stop times and `"bench_only": true`.
* `report.json`: parser, loss, timing and display-only signal summaries, plus the
  device session flags (`needs_review` when AVDD_LOW, MVDD_FAILED or FAULTED is set) and
  the MVDD readings.

The report calculates the expected span from the furthest unique forward
counter relative to the first counter, so gaps, duplicates, reordering and
u32 wrap remain explicit. No samples are inserted. For v3 the loss section also
lists every epoch with its frame count and gaps, the indices skipped at each epoch
break (exactly 6 per break: the held frame and 5 settling frames; the firmware does not
count MVDD-check edges in the index), the device's
`frames_discarded`, a count per frame flag, and frames whose layout differs from the
session's. Device timing uses unique frames ordered by DRDY counter, within each epoch.
The nominal interval comes from CONFIG1 in the register dump (4000 µs at 250 SPS).
The host arrival metric is offset-free (host elapsed time minus device elapsed
time) because the wire format has no synchronized clock; it is a relative
arrival-delay/drift metric, not absolute one-way network latency.

`report.json` follows the session in the last DATA packet of `stream.bin`.
Frames from any other session are counted as `other_session_data_frames` but
not analysed. Device counters come from that session's last STATS
(`device_last_stats`).

The report recomputes packet, signal, loss and device-timing values from
`stream.bin`. Host arrival timestamps are not encoded in that stream, so their
metric is reconstructed from `frames.csv`. This is a protocol limitation, not
a change to the wire format. The signal summary converts codes to volts for
display/reporting only; raw data stays unchanged. For MODE TEST the expected
peak is `(VREFP − VREFN) / 2400` and the expected frequency is `fCLK / 2^21`.
With the specified 4.5 V reference and 2.048 MHz clock these are 1.875 mV and
about 0.977 Hz respectively, per [TI ADS1299 datasheet SBAS499C (Rev. C)](https://www.ti.com/lit/ds/symlink/ads1299.pdf).
The protocol's HELLO fields include `sclk_hz`, not the ADS1299 master `fCLK`;
the expected-frequency value therefore records the nominal 2.048 MHz `fCLK`
assumption and needs confirmation from the firmware/device configuration.
In TEST mode the AC content is the test square wave, so `rms_noise_uv` is null
and `rms_ac_uv` gives the AC RMS. In MVDD mode each channel reports
`mvdd_measured_v` against `mvdd_expected_v`. The expected values are 2.5 V for
channels 1, 2 and 5–8, which read (AVDD + AVSS)/2, and 0.825 V for channels
3–4, which read DVDD/4. Both assume nominal 5.0 V and 3.3 V rails.

Run tests from `software`:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

The serial transport is implemented but has not been exercised on physical
hardware. The simulator and TCP path are intended for end-to-end software
testing only; they do not qualify the EEG hardware or establish its measured
noise, timing, safety or signal performance.
