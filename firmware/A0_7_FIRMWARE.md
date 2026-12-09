# A0.7 stack firmware: decisions, evidence and calculations

This record belongs to the ESP32-P4 firmware for the A0.7 stackable ADS1299-6 module
(1–3 boards, 6/12/18 channels). **No A0.7 board exists.** Everything here is checked by
host tests against a simulated stack, never on hardware. Electrodes stay off people.

Tags: `[DS-verified <doc> §/p.]`, `[repo-verified file:line]`, `[calculated]`,
`[assumed]`, `[bench-pending]`.

Primary sources read for this record (fetched 2026-12-09):

| Source | Identity |
| --- | --- |
| TI ADS1299 family datasheet | SBAS499C, July 2012, revised January 2017, <https://www.ti.com/lit/ds/symlink/ads1299.pdf>, SHA-256 `9ef667389897f02dae8d94e8c3daecbe8cbd2ab45f4d62e1db1c474544180075` |
| Espressif ESP32-P4 Series datasheet | Pre-release v0.7, <https://www.espressif.com/sites/default/files/documentation/esp32-p4_datasheet_en.pdf> |
| Waveshare ESP32-P4-WIFI6-DB schematic | V1.0, `hardware/schematic/ESP32-P4-WIFI6-DB-Schematic-V1.0.pdf` in `waveshareteam/ESP32-P4-WIFI6-DB` |

## 1. Start-up clock confirmation (prompt §5): decision

### 1.1 The conflict

- **Contract** (`hardware-a0.7/interface-a07.json` `host_rules[4]`, architecture §11 step 2):
  raise PWDN_N and RESET_N with START low, probe CS1 with read-only SPI (SDATAC + RREG ID
  + GPIO) until a valid ID proves ADS_CLK runs, then wait VCAP1 + tPOR (3 s provisional),
  then issue **one** compliant RESET_N pulse. No preliminary reset.
- **Pre-order review REV-11** (T3-02, T3-05): no SPI before the first reset. SBAS499C gives
  no defined state for pre-reset communication and SDATAC changes the readout mode.

### 1.2 Evidence from SBAS499C

| # | Statement | Source |
| --- | --- | --- |
| E1 | "Allow time for the supply voltages to reach their final value, and then begin supplying the master clock … Wait for time tPOR, then transmit a reset pulse … to initialize the digital portion of the chip. Issue the reset after tPOR or after the VCAP1 voltage is greater than 1.1 V, whichever time is longer." "After releasing the RESET pin, program the configuration registers." | [DS-verified SBAS499C §11.1 p.70] |
| E2 | "When using an external clock, tPOR timing does not start until CLK is present and valid." tPOR ≥ 2¹⁸ tCLK, tRST ≥ 2 tCLK. | [DS-verified SBAS499C Fig. 76 note 2, Table 30, p.70] |
| E3 | TI's own flow: set PWDN = 1 and RESET = 1, wait > tPOR, check VCAP1 ≥ 1.1 V, issue the reset pulse, wait 18 tCLK, **then** send SDATAC ("Device wakes up in RDATAC mode"). There is no SPI traffic before the reset pulse. This figure is application information, not part of TI's specification. | [DS-verified SBAS499C §10.1.2 Fig. 67 p.62] |
| E4 | RDATAC is the power-up default; SDATAC must precede any other command; RREG is ignored in RDATAC. | [DS-verified SBAS499C §9.5.3.7 p.41, Table 10 note 1 p.40] |
| E5 | Commands are decoded on the 7th or 8th SCLK falling edge and need 4 tCLK to decode and execute. A command cannot be decoded without CLK. | [DS-verified SBAS499C §9.5.3 p.40, §9.5.3.1 p.40] |
| E6 | After a reset, 18 tCLK complete the register initialization. | [DS-verified SBAS499C §9.4.2 p.35] |
| E7 | While START is low and no START command was sent, the device issues no DRDY. | [DS-verified SBAS499C §9.4.1 p.34] |
| E8 | The datasheet specifies no behaviour for SPI before the initialization reset, and does not forbid additional reset pulses. The RESET command "can be issued at any time". | [DS-verified SBAS499C §11.1 p.70, §9.5.3.4 p.41; absence checked in §9.4–9.5 and §11] |
| E9 | J11 carries neither ADS_CLK nor STACK_PG to the host, so SPI is the only way the host can observe the clock before START. | [repo-verified `hardware-a0.7/interface-a07.json` `j11`; REV-12, T3-02] |

From E5 [inference, not a TI statement]: a correct ID pattern (bit 4 = 1, DEV_ID = 11)
returned by RREG requires a decoded command and therefore a running CLK. A failed read
does not distinguish "no clock" from "interface not initialised".

### 1.3 Options

| Option | Sequence | For | Against and residual risk |
| --- | --- | --- | --- |
| (a) contract probe | PWDN/RESET high → SDATAC + RREG ID + GPIO, retried until valid → wait 3 s → one reset | Anchors the VCAP1 + tPOR wait to an observed clock (E1, E2). One reset. | Every WAKE talks to the device before its initialization reset, a state E1/E3/E8 leave undefined. A failed probe cannot tell "no clock" from "not ready before reset", so a good stack can be refused; a pass relies on undocumented pre-reset behaviour. Contradicts REV-11. |
| (b) preliminary reset | PWDN/RESET high → reset → ID → wait 3 s → compliant reset | Reads only after a reset. Anchored to an observed clock. | VCAP1 charges only after PWDN rises (§9.4.3 p.35: PWDN low powers down all circuitry; E3 order), so the first reset is premature on **every** WAKE and the read follows a non-compliant reset: no better defined than (a). Retries repeat premature pulses. The contract forbids the preliminary pulse. |
| (c) fixed wait | IF_EN, PWDN_N, RESET_N high → wait ≥ 3 s, no SPI → one reset → SDATAC + ID; 0x00/0xFF = no clock → drop IF_EN, report | No SPI before the reset (REV-11). When the stack clock is already running at PWDN rise, this is exactly E1 and E3. One reset. | If the clock starts late (stack switched on after WAKE, or a slow rail holding STACK_PG low), the reset can come less than tPOR after CLK (E2) or before VCAP1 > 1.1 V, and the configuring reset is non-compliant while the ID still reads valid. The firmware cannot detect this. Mitigation in the prompt: operator rule "SW1 before WAKE" and a bench check. |
| **(c′) chosen: (c) plus a confirmation reset** | (c) as written; if the post-reset ID proves the clock (E5) at time T1, wait the full VCAP1 + tPOR budget again from T1, then issue a second RESET_N pulse, which is the initialization reset. Configure only after it. | No SPI before the first reset (REV-11). The configuring reset is always anchored to a host-observed clock, which is what the contract intends (E1, E2). With the stack powered before WAKE, both pulses satisfy E1 and the first follows E3. In the late-clock case the first pulse is the "exploratory pulse … distinguished from the required compliant reset" that review E2-R2-03 originally asked for. | WAKE takes about 2 × the VCAP1 wait (≈ 6 s). It adds a reset pulse, which the contract text ("single compliant reset", "no preliminary RESET_N pulse") does not allow; recorded as deviation **CD-1**. Residual: in the late-clock case the confirmation read follows a possibly premature reset, so its result is used only as a clock indicator and nothing is written before the second reset; a clock stop and restart inside the second wait is not observable (E7), and the MVDD run that follows (START high, DRDY polled) is the next check; the 3 s VCAP1 budget is unmeasured [bench-pending]. |

### 1.4 Decision

**Option (c′).** It is justified by E1, E2 (the initialization reset must follow a valid
clock by tPOR and VCAP1 > 1.1 V), E3 (TI's sequence has no SPI before the reset), E5 (only a
decoded command can prove the clock to the host, E9) and E8 (an extra reset pulse is not
prohibited). It departs from the contract text, so it is listed as **CD-1** in
[README "Contract deviations"](README.md#contract-deviations) for Kamen to accept or reject.

Operator rule kept from (c): close SW1 (stack powered) before WAKE. HELLO and the WAKE
reply state it.

Start-up sequence as implemented (`neuronic_stack_wake()` in
`components/neuronic_core/src/stack.c`):

1. Boot pins (contract step 1): IF_EN output low; pull-downs on MISO (GPIO22) and DRDY
   (GPIO28); CS1 (GPIO23) and CS2 (GPIO33) output high; START, RESET_N, PWDN_N, SCLK, MOSI
   output low; GPIO49 (CS3) input with pull-up.
2. WAKE: IF_EN high, then PWDN_N and RESET_N high, START low. No SPI.
3. Wait `CONFIG_NEURONIC_VCAP1_WAIT_MS` (≥ 3000 ms) from the PWDN_N rise.
4. RESET_N low 10 µs (≥ 2 tCLK = 0.98 µs), high, wait 50 µs (≥ 18 tCLK = 8.8 µs).
5. CS1: SDATAC, RREG ID, RREG GPIO, twice; both reads must agree.
   - ID 0x00/0xFF or bit 4 = 0 → no clock: drop IF_EN, report "stack power not good
     (STACK_PG / Y1_OE holding clock off)", stop. The operator checks SW1, TP2 and TP9 and
     sends WAKE again, which repeats the whole sequence.
   - `(ID & 0x1F) == 0x1E` → A0.5. `0x1D` with slot code `01` → A0.7 base; only now GPIO49
     becomes an output, driven high. `0x1D` with code `00` → ambiguous: drop IF_EN, keep
     GPIO49 an input, stop. Anything else → stop.
   - T1 = the time of this read (clock confirmed).
6. Wait `CONFIG_NEURONIC_VCAP1_WAIT_MS` again from T1.
7. RESET_N pulse as in step 4: the initialization reset, synchronous for every module.
8. SDATAC, ID and GPIO on CS1 (must match step 5), then CS2, then CS3 (A0.7 only).
9. CONFIG3 `0xE8` on every module, 1 s reference wait, MVDD check, then the mode registers
   (MODE command) with read-back.

The ESP HAL hands SCLK, MOSI and MISO to SPI2 inside step 2, while IF_EN is still low and
every CS is high, and refuses to raise IF_EN otherwise. No GPIO-matrix or peripheral-reset
glitch can then reach a selected ADS: CS high holds its serial interface reset [DS-verified
SBAS499C §9.5.2.1 p.38]. A transfer without an attached bus fails instead of attaching under
a low CS (review F-03).

### 1.5 The same rule for fault recovery (architecture §11 step 10)

After a DRDY timeout or a period anomaly the first SPI transaction again follows a reset:

1. End the epoch: DRDY interrupt off, START low, discard the held frame and any partial
   frame. No SPI.
2. Wait `CONFIG_NEURONIC_RECOVERY_PROBE_WAIT_MS` (default 100 ms, more than 3 × the 28 ms
   maximum U10 hold [DS-verified TPS3808 SBVS050N §6.6, via architecture §5]).
3. RESET_N pulse (exploratory), then SDATAC + ID + GPIO on every slot of the epoch. All must
   return the identity recorded at WAKE.
4. If any read fails, repeat from step 2 with the wait doubled, up to
   `CONFIG_NEURONIC_RECOVERY_ATTEMPTS` (default 6, about 6.3 s in total). Then drop IF_EN,
   end the session as faulted and report.
5. Clock confirmed at T1: wait `CONFIG_NEURONIC_RECOVERY_WAIT_MS` (1 s, contract) from T1.
   If the clock needed more than one attempt (it was off for more than the 100 ms probe
   wait, a long outage that may have let VCAP1 discharge), wait the full VCAP1 budget
   instead. This is stricter than the contract and is listed as CD-2.
6. Synchronous RESET_N pulse (initialization reset), re-initialise every module from
   step 3 of §11 (identity, CONFIG3, 1 s reference wait, MVDD check, mode, read-back),
   RDATAC, START high, then the DRDY interrupt on (§1.6), new epoch, discard the settling
   frames.

### 1.6 START, DRDY arming, stale edges and SLEEP (review F-02, F-10; re-review R-01)

- **START before arming.** START high forces DRDY high, and the first conversion completes
  tSETTLE later [DS-verified SBAS499C §9.4.1.1 p.34]. Acquisition and every MVDD check raise
  START first, record that time, then arm the DRDY interrupt, so no edge of the new run can
  be missed.
- **The conversion in progress completes after START low** [DS-verified SBAS499C §9.4.5 p.36:
  "the conversion in progress is allowed to complete"]. STOP and the end of every MVDD check
  disarm DRDY, then wait 1.25 tDR before SDATAC or register traffic, so that completing
  conversion never overlaps a command [calculated: one tDR plus a quarter for margin]. If no
  DRDY has come since START (a STOP right after START), the conversion in progress is the
  settling one, which ends tSETTLE after START [DS-verified SBAS499C §9.4.1.1 p.34, Table 7
  p.35: 32777/16393/8201 tCLK, about 4 tDR], so the wait runs until START + tSETTLE + tDR/4
  [calculated: the quarter period is 6 % of tSETTLE, more than the ±2.5 % internal-oscillator
  tolerance].
- **Stale edges.** An edge stamped earlier than START + tSETTLE/2 cannot be the first
  conversion of the run. It is the completing conversion, or an edge the GPIO block latched
  while DRDY was disarmed and fired on arming, stamped by the ISR at that moment. The core
  ignores it: it gets no index and is not counted. The HAL also sets the DRDY interrupt type
  to DISABLE while disarmed so the GPIO block should not latch edges at all [assumed from the
  ESP32-P4 GPIO interrupt model; bench-pending]. The host simulator models the worst case
  (a latched edge fires on arming) in every test.
- **Commanded SLEEP** (from READY or RUNNING) disarms DRDY, drives START, RESET_N and PWDN_N
  low while IF_EN still drives the bus with every CS high, waits 10 µs, then drops IF_EN.
  The modules are powered down before the B-side CS pull-downs select them (pre-order
  T3-05). Fault paths still drop IF_EN first. A held frame is counted in
  `frames_discarded`, and the variant, slot bitmap and device bytes are cleared, so HELLO
  after a failed WAKE, a read-back failure or SLEEP reports `variant: null` (review F-07).

## 2. Detection and slot map

`neuronic_stack_wake()` decides the variant from CS1 only, after the first reset of §1.4:

| CS1 read (ID and GPIO, twice, identical) | Result |
| --- | --- |
| ID `0x00`/`0xFF`, or ID bit 4 = 0 | `ERR WAKE NO_CLOCK`: stack power not good; IF_EN low |
| `(ID & 0x1F) == 0x1E` | A0.5: one CS, 27-byte frames, GPIO49 stays an input |
| `(ID & 0x1F) == 0x1D`, slot code `01` | A0.7 base; GPIO49 becomes an output, high |
| `0x1D`, slot code `00` | `ERR WAKE AMBIGUOUS` (A0.6 board or A0.7 base without R83); GPIO49 stays an input; IF_EN low |
| `0x1D`, slot code `10`/`11` | `ERR WAKE BOARD`: an expansion answering on CS1 |
| any other ID, or two reads differ | `ERR WAKE BOARD` |

Device IDs: bit 4 reads 1, DEV_ID[1:0] = 11, NU_CH[1:0] = 01 for the ADS1299-6 and 10 for the
ADS1299; REV_ID is bits 7:5, "reserved" with no value given, so the firmware masks it off
and logs it [DS-verified SBAS499C §9.6.1.1 p.45]. The slot code is
GPIO register bits 7:6 (GPIOD4:GPIOD3, the R84/R83 straps) and PG_LOCAL is bit 5 (GPIOD2)
[DS-verified SBAS499C §9.6.1.14 p.58; repo-verified `hardware-a0.7/interface-a07.json`
`slots`].

After the initialization reset, CS1 must return the same identity, then CS2 and CS3 are read
one at a time. An expansion slot is **absent** when ID and GPIO both read `0x00` (MISO pulled
down, no driver). It is **present** when the ID is `0x1D` and its slot code equals the CS
number. Anything else (a wrong code, an unstable read, `0xFF`) ends WAKE with `ERR WAKE BOARD`
and IF_EN low. Gaps are allowed: base + slot 3 gives `SLOTS=0x05`, channels 1–6 and 13–18.
GPIO2 (PG) low on any module during enumeration is reported in the WAKE log line as a
transient and does not stop WAKE; while running it sets GPIO2_LOW on the frame.

Variants are never chosen silently. There is no `BOARD` command (see README, CD-3).

The bench internal-clock build (`CONFIG_NEURONIC_BENCH_INTERNAL_CLOCK`) accepts the base
alone. It still probes CS2 and CS3 after the initialization reset and ends WAKE with
`ERR WAKE BOARD` and IF_EN low if an expansion answers (review F-11).

## 3. Status word and per-frame checks

The 24 status bits are "(1100 + LOFF_STATP + LOFF_STATN + bits[4:7] of the GPIO register)"
[DS-verified SBAS499C §9.4.4.2 p.36]. The datasheet does not draw the bit order inside that
last nibble. The firmware reads it in the GPIO register's own order, MSB first: `raw[2]` bits
3:2 = GPIOD4:GPIOD3 (slot code), bit 1 = GPIOD2 (PG), bit 0 = GPIOD1 (MARK) [assumed]. A0.6
§A3 made the same reading for MARK. Every MVDD check compares the status-word slot code with
the slot code read by RREG GPIO on every module. A mismatch drops IF_EN and fails the command
with `BOARD`, so a wrong assumption stops acquisition instead of mislabelling slots. Bench
P-01 confirms it.

Per frame, checks run on the raw bytes, which are never changed (`checks.c`):

| Check | Variant | Flag | Rule |
| --- | --- | --- | --- |
| Status prefix | both | STATUS_BAD | `(raw[0] & 0xF0) == 0xC0` per device |
| Slot code | A0.7 | SLOT_MISMATCH | status slot code ≠ CS slot |
| Power good | A0.7 | GPIO2_LOW | status bit 1 = 0 (U9 window fault on that module) |
| MARK | A0.7 | MARK_DISAGREE | levels differ between modules, except one frame k at a clean edge: frames k−1 and k+1 each agree, at different levels. A split at the first frame of an epoch is allowed when k+1 agrees; a split before STOP is flagged |
| Stalled expansion | A0.7, slots 2–3 | STALLED | 18 data bytes repeat byte for byte from the previous frame **and** at least one channel is not at a rail |
| Reference fault | A0.7 | REF_FAULT | every channel of every present module is `7FFFFF` or `800000` |

A railed channel repeats its code legitimately, so a module that is completely at the rails
is never called stalled. A stall of the base cannot happen without DRDY stopping, which the
timeout catches. A frame whose status prefix is bad skips the slot, PG and MARK checks for
that device. Per-slot counts go to STATS. REV-12 also suggests ending the epoch on any
status, slot or MARK anomaly; the contract (`host_rules[6]`) and the prompt ask for per-frame
flags, so the firmware flags and keeps acquiring, and the recorder counts the flags in its
loss report (conflict 5 in §8).

The MARK is active-low (closed = 0): J17 pulls `MARK_IN` to ground against a pull-up to
DVDD, through the non-inverting U8 [repo-verified `docs/A0_7_STACK_ARCHITECTURE.md` §9;
pre-order review T3-08]. `interface-a07.json` names the net but not its polarity. The
firmware only compares levels; it does not interpret them.

## 4. Timing and the read-time budget

fCLK = 2.048 MHz, tCLK = 488.28 ns. tDR = 8192/4096/2048 tCLK and tSETTLE = 32777/16393/8201
tCLK at 250/500/1000 SPS [DS-verified SBAS499C Table 7 p.35, §9.4.1.1 p.34].

| Rate | tDR | tSETTLE | ceil(tSETTLE/tDR) | DRDY timeout (1.5 tDR) | ±1 % period window |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 250 SPS | 4000 µs | 16004.4 → 16005 µs | 32777/8192 = 4.001 → 5 | 6000 µs | ±40 µs |
| 500 SPS | 2000 µs | 8004.4 → 8005 µs | 16393/4096 = 4.002 → 5 | 3000 µs | ±20 µs |
| 1000 SPS | 1000 µs | 4004.4 → 4005 µs | 8201/2048 = 4.004 → 5 | 1500 µs | ±10 µs |

[calculated] The first DRDY after START is allowed tSETTLE + tDR/2. The datasheet says the
first DRDY after START already carries settled data [DS-verified SBAS499C §9.4.1.1 p.34]; the
prompt asks to "discard the first tSETTLE frames", so the firmware discards ceil(tSETTLE/tDR)
= 5 frames at every epoch start (20 ms at 250 SPS). That is conservative and is listed as
CD-6.

**Read budget model** (`neuronic_read_budget()`, `timing.c`):

- per device = ceil(8 × bytes / SCLK) + 7 µs CS overhead (2 µs setup, 3 µs decode, 2 µs CS
  high) [DS-verified minima SBAS499C §7.6 p.12: tCSSC ≥ 6 ns, tSCCS = 4 tCLK = 1.95 µs,
  tCSH ≥ 2 tCLK = 0.98 µs] + 25 µs driver and checks [assumed];
- total = 100 µs ISR-to-task latency [assumed] + N × per device + 10 µs update guard
  (contract: reads finish ≥ 10 µs before the next update);
- a rate is allowed when total ≤ tDR / 2, leaving half the period for the ring push, the
  checks and latency outliers.

| Layout | SCLK | Transfer per device | Total | 250 SPS (≤ 2000) | 500 SPS (≤ 1000) | 1000 SPS (≤ 500) |
| --- | ---: | ---: | ---: | --- | --- | --- |
| A0.7 N = 1 | 1 MHz | 168 µs | 100 + 200 + 10 = 310 µs | fits | fits | fits |
| A0.7 N = 2 | 1 MHz | 168 µs | 100 + 400 + 10 = 510 µs | fits | fits | **refused** |
| A0.7 N = 3 | 1 MHz | 168 µs | 100 + 600 + 10 = 710 µs | fits (margin 1290 µs) | fits | **refused** |
| A0.5 | 1 MHz | 216 µs | 100 + 248 + 10 = 358 µs | fits | fits | fits |
| A0.7 N = 3 | 2 MHz | 84 µs | 100 + 348 + 10 = 458 µs | fits | fits | fits |
| A0.7 N = 3 | 4 MHz | 42 µs | 100 + 222 + 10 = 332 µs | fits | fits | fits |

[calculated] N = 3 at 1 MHz and 250 SPS uses 710 of 4000 µs (18 %). `RATE`, `SCLK` and
`START` refuse a combination that does not fit with `BUDGET`. Above 1 MHz the rows are
information only: `CONFIG_NEURONIC_SCLK_MAX_HZ` (1 MHz) refuses those clocks until P-04
measures the bus; T3 modelled about 2.45 MHz for three boards [bench-pending]. The model
constants marked [assumed] are replaced by measurement at the bench. Every frame is
also checked at run time: a read that ends later than 10 µs before the next update, or that
had a newer DRDY queued behind it, is flagged LATE and counted. If the 64-entry ISR queue
overflowed (the next edge's sequence jumps), the frame read after draining it may hold a
later conversion than its index, so it is discarded rather than sent mislabelled. Only the
next edge's sequence shows the overflow, so STOP also discards a held frame that was read
after draining a backlog (re-review R-06). A reader that falls more than 1.5 tDR behind gets
one more 1.5 tDR before a timeout is declared, so draining a backlog does not end the epoch.

Networking never blocks sampling: `stack_task` only enqueues control packets (log lines,
HELLO, STATS, MVDD, REGDUMP) into a ring drained by `frame_tx`, without waiting while
running; a full ring drops the packet and counts it in `tx_errors`. Only `frame_tx` writes
to UART or TCP, and a TCP send that fails or times out (50 ms) disconnects that client
(review F-01). The server task's `recv()` wakes every 250 ms and closes a client that
`frame_tx` dropped, so it does not depend on a cross-task `shutdown()` waking a blocked
`recv()` [assumed for esp-lwip; re-review R-03]. RTOS waits round up in tick units, so no
wait is short at any `configTICK_RATE_HZ` (re-review R-04).

Period checks use ISR timestamps. At 1000 SPS the ±1 % window is ±10 µs, so ISR latency
jitter on the P4 (Wi-Fi active, flash cache misses) could end epochs falsely. The ISR is in
IRAM (`ESP_INTR_FLAG_IRAM`), but the jitter is [bench-pending] and 1000 SPS is only usable
with N = 1 at 1 MHz anyway. The bench internal-clock build adds 25 000 ppm for the
oscillator's ±2.5 % over temperature [DS-verified SBAS499C §7.5 p.10, internal oscillator
accuracy].

## 5. MVDD supply check

The check runs per module at WAKE (phase INIT), at START, at STOP and after every recovery
(architecture §11 step 5, §8.6). All modules are measured together:

1. CONFIG1 for the current rate, CONFIG2 `0xC0`, CH1SET–CH6SET `0x03` (gain 1, MUX = 011
   MVDD) through the write guard.
2. START high, then DRDY armed (§1.6). The first DRDY may take tSETTLE + tDR/2, later ones 1.5 tDR. No
   DRDY → `NO_CLOCK`, session flag MVDD_FAILED, IF_EN low.
3. RDATA on every module per DRDY. Discard 4 readings, average the next 16.
4. START low, DRDY disarmed, 1.25 tDR for the completing conversion (§1.6), then the mode
   registers are written again (§1.4 step 9). A check that saw no DRDY waits the same way
   (it already waited tSETTLE + tDR/2, so the settling bound of §1.6 adds nothing) and then
   stops with `NO_CLOCK` and IF_EN low, without rewriting the mode.

With MUX = 011 channels 1, 2, 5 and 6 measure (AVDD + AVSS)/2 and channels 3 and 4 measure
DVDD/4 [DS-verified SBAS499C §9.3.1.1.4 p.21]. AVSS is ground on A0.7 [repo-verified
`docs/A0_7_STACK_ARCHITECTURE.md` §8]. At gain 1 and VREF = 4.5 V, V = code × 4.5 V / 2²³
[DS-verified SBAS499C Table 9 p.38], so AVDD = 2 V and DVDD = 4 V [calculated].
Expected codes: AVDD 5.0 V → 2.5 V → 4 660 338; DVDD 3.3 V → 0.825 V → 1 537 912
[calculated]. AVDD below 4750 mV (U9's undervoltage window, architecture §8.6) sets the
entry's AVDD_LOW flag and the session flag AVDD_LOW: the recording is marked invalid, not
stopped. A bad status word sets READ_FAILED and MVDD_FAILED. The status bit-order check of §3
runs on the same reads.

## 6. Register write guard

Every register write goes through `neuronic_register_write_allowed()` (`config.c`) before it
reaches the bus. A refused write fails the command with `REFUSED` and sends nothing.

| Register | Allowed |
| --- | --- |
| CONFIG1 `0x01` | `0x96`, `0x95`, `0x94` only (DAISY_EN = 0, CLK_EN = 0, 250/500/1000 SPS) |
| CONFIG2 `0x02` | reserved bits `110x0xxx`; test-signal fields free except CAL_FREQ `10` ("Do not use") [DS-verified SBAS499C Table 14 p.47] |
| CONFIG3 `0x03` | `0xE8` only: internal reference on, bias buffer, bias sense and BIAS_MEAS off. The contract's `CONFIG3_base_bias_on` `0xEC` is refused (CD-7) |
| LOFF, BIAS_SENSP/N, LOFF_SENSP/N, LOFF_FLIP, MISC1, MISC2, CONFIG4 | `0x00` only |
| CH1SET–CH6SET | no BIAS_MEAS/BIAS_DRP/BIAS_DRN MUX, no SRB2, no reserved gain |
| CH7SET, CH8SET | A0.5 only; never on the ADS1299-6: "Register bits set to 0h or 00h in the ADS1299-4 and ADS1299-6" [DS-verified SBAS499C Table 11 note (2) p.44]; unused inputs [DS-verified §10.1.1 p.61] |
| GPIO `0x14` | A0.7: **never written**; the reset value `0x0F` (all GPIOs inputs) is only read back. A0.5: `0x0F` only. An ADS GPIO2 output latches the whole stack clock off (REV-10) |
| ID, LOFF_STATP, LOFF_STATN | never |

Every applied mode is read back with the masks in `config.c`; a mismatch drops IF_EN
(`READBACK`). The host simulator independently flags any write that enables an ADS GPIO
output, writes the GPIO register on an ADS1299-6, writes CH7SET/CH8SET on a -6, enables bias
(including BIAS_MEAS) or lead-off (including LOFF_FLIP), or selects a bias MUX. It also flags
two CS low at once (tracked as a set), SCLK with IF_EN low, SPI before the first reset,
GPIO49 made an output early, IF_EN raised with a CS low, an RDATAC byte that overlaps the
4 tCLK keep-out around any DRDY edge, before, after or straddling it [DS-verified SBAS499C
§9.5.3.7 p.41, Figure 46: "a keep out zone of 4 tCLK cycles around the DRDY pulse"], any
command while the conversion begun before START low still completes, including a command
byte that straddles its edge [DS-verified §9.4.5 p.36; the firmware's own rule from §1.6],
and DRDY armed while START is low (§1.6). A test drives each of these by raw HAL calls to
prove the oracle is not empty, RDATAC ending just before, straddling and starting just after
an edge included, and legal RDATAC bytes before and after an edge raise nothing (review
F-12, re-reviews R-02, S-01, S-02). Seven mutations of the core (§10.1) make the suite fail.

## 7. Epochs, indices and loss accounting

- `drdy_index` counts acquisition DRDY edges only, from 0 at START, and keeps counting
  across epochs. MVDD-check edges, stale edges (§1.6) and the time between epochs are not
  counted, so an epoch break leaves exactly the gap the firmware discarded (review F-04 and
  F-11 item 4).
- STATS `drdy_isr_count` is the same count: the next index, so it equals the last frame's
  `drdy_index` + 1 and includes discarded and skipped indices.
- At START: 5 settling frames are discarded (`frames_discarded` += 5).
- At STOP: the held frame is sent, unless it was read after draining a backlog (§4), when it
  is discarded (`frames_discarded` += 1).
- At an epoch break: the held frame (the one read before the fault) is discarded, then the
  new epoch discards 5 settling frames. The host sees a gap of exactly 6 indices in the
  DATA stream; `frames_discarded` += 6 per break. The edge that revealed a period anomaly
  ends the epoch and gets no index.
- DRDY edges lost in the ISR queue and conversions skipped behind a newer DRDY count in
  `queue_drops`; frames lost because the ring was full count there too and set
  QUEUE_RECOVERED on the next accepted frame.
- The recorder reports per-epoch frame counts, gaps inside epochs, epoch-break skips and
  every flag (`software/neuronic_recorder/session.py`).

## 8. Source conflicts and how they were resolved

Precedence: datasheet > `interface-a07.json` > architecture > code (prompt §3).

| # | Conflict | Resolution |
| --- | --- | --- |
| 1 | Contract `host_rules[4]` probes with SPI before the first reset; REV-11 forbids SPI before a reset | §1: rule (c′), no SPI before a reset; CD-1 |
| 2 | Contract recovery waits 1 s after clock recovery; a long outage may discharge VCAP1 (E1) | §1.5: full VCAP1 wait when more than one probe attempt was needed; CD-2 |
| 3 | Contract lists `CONFIG3_base_bias_on 0xEC`; AGENTS.md and the prompt keep bias off with no command to enable it | Guard refuses `0xEC`; CD-7 |
| 4 | Prompt: "discard the first tSETTLE frames"; SBAS499C: the first DRDY after START is settled | Discard ceil(tSETTLE/tDR) = 5 frames; CD-6 |
| 5 | REV-12: invalidate an epoch on any status, slot or MARK anomaly; contract `host_rules[6]` and prompt §6.5: flag every frame | Per-frame flags and per-slot STATS counts; the epoch continues |
| 6 | Status nibble order not drawn in SBAS499C | §3: assumed MSB-first, checked against RREG GPIO at every MVDD check; P-01 |
| 7 | Contract `host_rules[2]`: ambiguous board requires an explicit operator selection; prompt §6.2: add a command only if needed | Hard stop, no `BOARD` command; CD-3 |
| 8 | Prompt REV-10 row: "any write must keep GPIOC = 0xF. Best: never write it." Milestone-1 code wrote `0x0F` | A0.7 never writes GPIO; A0.5 unchanged |

## 9. First A0.7 bench session: firmware bring-up sequence

No person is connected at any step. Dummy sources only. Bias and lead-off stay off.
Use a current-limited bench supply, not batteries. Each stage must pass before the next.
Gates in bold come from the architecture's bench table (§13) and the pre-order checklist
(`docs/reviews/a0.7-preorder-d697a82/PREORDER_SIGN_OFF_REPORT.md` §7).

**Stage A: stack only, no host on J11** (IF_EN is held low by R49).

1. Pre-order checklist first: visual check, straps by ohmmeter (exactly one of R80/R81/R82,
   R83/R84 pattern per slot), unpowered shorts, then first power at about 9 V with a
   100–150 mA limit. Expect about 41.5, 69.1 and 97.0 mA for 1, 2 and 3 boards.
2. On **every** slot: AVDD 5.0 V, DVDD 3.3 V, TP8 PG high; TP9 SPG high; TP2 2.048 MHz.
3. VCAP1: time from the rails being good to VCAP1 > 1.1 V on the slowest board. The firmware
   waits `CONFIG_NEURONIC_VCAP1_WAIT_MS` = 3000 ms twice; the contract asks for
   max(2 × worst, 150 ms). Record the value; change Kconfig only from this measurement.
4. **REV-13 clock scope** at slot 3 (U1.37) with 1, 2 and 3 boards: monotonic edges,
   overshoot below DVDD + 0.3 V, duty within SBAS499C limits. Also capture the gating
   transition: cycle Y1_OE with the P-05 rig (supply cut and restart, or an AVDD glitch)
   and look for a double clock on the slow edge through R71. Tune R70 (33–100 Ω) or R71 (10–47 kΩ) if needed.
5. **P-03** (gate) and **P-05** (gate): supply collapse, restart, ramps and AVDD glitches;
   CLK must stop before AVDD reaches 4.75 V and U10 must stretch every trip to 12–28 ms.
   **P-09**: one module with VBAT open and DVDD live; CLK stays stopped. These are hardware
   measurements; no firmware runs.
6. **P-08**: with three modules and IF_EN low, measure the voltage across each R54 (all CS
   rest selected, so the DOUTs contend). Expect at most 2.2 mA, about 2.2 V across one 1 kΩ
   [calculated in architecture §4].

**Stage B: host only, no J11 cable.**

7. Build with ESP-IDF v5.5.6 in a clean copy, flash, open the UART at 921600 baud.
   Expect the bench-only warning, then HELLO with `protocol` 3, `bias`/`lead_off` "off",
   `sclk_max_hz` 1000000, `startup_rule` "c-prime", `bench_internal_clock` false.
8. Logic analyser on GPIO20–23, 28–33 and 49 from power-on through boot (prompt §8 item 11,
   unverified ROM and bootloader activity). Then check the boot states: GPIO32 (IF_EN) low,
   GPIO23/33 high, GPIO29–31, 20, 21 low, GPIO49 an input with pull-up.
9. `WAKE` with nothing connected must answer `ERR WAKE NO_CLOCK` after about 3 s, with IF_EN
   back low and SCLK/MOSI low.

**Stage C: one base board on J11** (keyed, continuity-checked harness, V-09). Close SW1
before WAKE.

10. Logic analyser on SCLK, MOSI, MISO, CS1–CS3, DRDY, RESET_N, START, PWDN_N, IF_EN during
    `WAKE`. Confirm rule (c′): no SCLK before the first RESET_N pulse, about 3 s from PWDN_N
    rise to the first pulse, two pulses about 3 s apart, RESET_N low about 10 µs, at most one CS
    low at any time. GPIO49 is an input with pull-up until the first CS1 read returns `0x1D`
    with slot code `01`; it then becomes an output driven high and goes low only while CS3 is
    probed after the initialization reset (no board answers: ID and GPIO read `0x00`). SPI2
    takes SCLK/MOSI before IF_EN rises, with every CS high. Expect `OK WAKE A07 N=1
    SLOTS=0x01` after about 7 s.
11. Compare the MVDD INIT packet with a DMM on the same board: AVDD within about 1 % of TP
    AVDD, DVDD of TP DVDD. A wrong channel mapping or bit order shows here (P-01 order part).
12. `REGDUMP`: `ID & 0x1F` = `0x1D` (record the full ID; REV_ID is reserved), CONFIG1
    `0x96`, CONFIG3 `0xE8`, GPIO low nibble `0xF`, CH7SET/CH8SET `0x00`.
13. **P-01** frame length: this firmware has no DAISY_EN = 1 test read (the guard refuses
    CONFIG1 with DAISY_EN set). The 21-byte read is correct under either frame-length
    hypothesis (A0.6 §A3), but P-01 needs a separate bench-only build or command [open].
14. `MODE TEST`, `START`, 60 s, `STOP` at 250 SPS with the recorder. Expect no flags, the
    test square wave on channels 1–6, `frames_discarded` = 5, missing = 0, dt 4000 µs.
    Then `MODE SHORT` for a noise floor (P-07 groundwork, REV-14 preconditions).

**Stage D: two and three boards** (P-06 before multi-module acquisition, contract
`host_rules[6]`).

15. **P-06**: scope every module's TP3 (DRDY) against START at 250, 500 and 1000 SPS and
    record the skew. Saturate one channel with a dummy source and confirm STALLED stays 0;
    confirm a saturated module is not flagged stalled.
16. `WAKE` with slots `0x03`, `0x05` and `0x07`. Check every REGDUMP and every MVDD entry
    against TP-level AVDD and DVDD on each slot (REV-14 item 5).
17. **P-04**: at 1 MHz, scope SCLK and MISO at the farthest module; measure the MISO setup
    margin. Raise `CONFIG_NEURONIC_SCLK_MAX_HZ` only after this, rebuild, and repeat with
    LATE = 0 as the acceptance check.
18. Rates: N = 3 at 1 MHz: `RATE 500` → OK, `RATE 1000` → `ERR RATE BUDGET`. Record LATE,
    `queue_drops` and period anomalies for 10 minutes per rate, with and without the Wi-Fi
    TCP transport running.
19. MARK: operate the marker and confirm MARK_DISAGREE stays 0 apart from edge frames.
20. **P-02** and **P-07** (CM rejection, REF buffer) use the dummy-source fixture with
    `MODE NORMAL`; the firmware only records.
21. Recovery, only after P-03 and P-05 pass: interrupt the stack clock while running and
    confirm the epoch break, the RECOVERY MVDD packet and the new epoch; an outage longer
    than about 6.3 s must end with STATS FAULTED and IF_EN low.

Record every result in `hardware/validation/` against the revision under test before any
claim leaves `[bench-pending]`.

## 10. Independent review dispositions

The independent review of `c620c59` (Gemini 4 Neon, read-only) is saved verbatim in
[`docs/reviews/a0.7-firmware-c620c59/REPORT.md`](../docs/reviews/a0.7-firmware-c620c59/REPORT.md).
It found no blocker, 7 major, 5 minor and 1 nit. Every finding was checked against the code
and the datasheet before it was fixed. Fixes are in commits `bc6c356` (core and simulator),
`9a89826` (ESP side), `a6b5ff9` (recorder), `0d78605` (tests) and `1c8c390` (documentation).
A focused re-review of those fixes (§10.1) judged F-02 and F-12 only partly fixed; the rows
below give the state after its fixes.

| Finding | Severity | Disposition | What changed | Test or evidence |
| --- | --- | --- | --- | --- |
| F-01 networking blocks `stack_task` | major | **Fixed** | `frame_tx` is the only UART/TCP writer; every other packet goes through a control ring that `stack_task` fills without waiting while running (drops counted in `tx_errors`); replies are queued after their payloads; a failed or stalled TCP send disconnects the client; `frames_sent` counts UART | `gcc -fsyntax-only` against stub IDF headers in three variants; behaviour on the P4 [bench-pending, Stage D step 18 with Wi-Fi on] |
| F-02 conversion in progress after START low; arming before START | major | **Fixed** (completed by R-01, R-02) | START before arming; after START low, a 1.25 tDR wait before SDATAC, or until START + tSETTLE + tDR/4 when no DRDY came yet (R-01); edges earlier than START + tSETTLE/2 ignored (stronger than the suggested `t < start`, because a latched edge is stamped when it fires after arming); HAL sets `GPIO_INTR_DISABLE` when disarming; the simulator completes the conversion in progress, fires a latched edge on arming, and flags a command before that conversion ends and DRDY armed while START is low (R-02) | SBAS499C §9.4.5 p.36, §9.4.1.1 p.34, Table 7 p.35; `test_epoch_index_and_stale_edges`, `test_stop_waits_for_last_conversion`, `test_stop_before_first_drdy`; seven mutations fail the suite (§10.1, R-02) |
| F-03 SPI attached under CS1 low | major | **Fixed** | SPI2 attached in `hal_pin_write(IF_EN, 1)` before IF_EN rises, refused if any CS is low (tracked levels, since `gpio_get_level` reads 0 on an output-only pin); a transfer without a bus fails | SBAS499C §9.5.2.1 p.38; the simulator flags IF_EN raised with a CS low; P4 behaviour [bench-pending, Stage C step 10] |
| F-04 `drdy_isr_count` includes MVDD edges; refused START clears counters | major | **Fixed** | The core counts acquisition edges only and STATS reports that count; transport counters reset once START passes its preconditions (`neuronic_stack_start_check`, R-05), so a refused START keeps them | `test_epoch_index_and_stale_edges` (`drdy_isr_count` = last index + 1); `test_budget` (start check has no side effect) |
| F-05 `wait_drdy(0)` blocks a tick | major | **Fixed** | 0 polls; other timeouts converted in 64 bits, rounded up in tick units (R-04) and clamped | Stub syntax check; [bench-pending] |
| F-06 recorder saves the pre-WAKE HELLO; regdump drops slots; reply matching | major | **Fixed** | HELLO again after WAKE, RATE and MODE (pre-WAKE copy kept as `hello_before_wake`); `command_all()` keeps every reply packet, `command()` returns the latest, OK without its packet fails at once; CLI prints every REGDUMP | `test_session_json_stores_the_hello_after_wake_and_rate`, `test_regdump_control_command_returns_every_module`, `test_ok_without_its_payload_fails_at_once_and_latest_stats_wins` |
| F-07 failed WAKE leaves a stale identity | major | **Fixed** | `safe_off(OFF)` clears variant, slot bitmap, device bytes and slots; FAULTED keeps them for STATS | `expect_wake_failure` now requires `variant == NONE && slot_bitmap == 0`; `test_readback_failure`, `test_sleep_order` |
| F-08 FAULTED STATS before the frames; ring overflow flag leaks into the next session | minor | **Fixed** | Drain before the FAULTED STATS; START clears the ring's recovery flag (`neuronic_ring_clear_recovery`) | `test_ring_buffer_drop_recovery_and_wrap` |
| F-09 bare `ERR` for SCLK above 4 MHz; simulator differs from PROTOCOL.md | minor | **Fixed** | The parser bounds syntax only, so any value above the cap gets `ERR SCLK RANGE`; the simulator caps SCLK at 1 MHz with the budget, allows RATE when not running (N = 3 before WAKE), sends no MVDD for A0.5, sends MVDD STOP on SLEEP while running | `test_command_parser`, `test_regdump_and_sclk`, `test_simulator_follows_protocol_for_sclk_rate_mvdd_and_sleep` |
| F-10 SLEEP drops IF_EN first; `bus_fail` does not count the held frame | minor | **Fixed** | Commanded SLEEP drives START, RESET_N, PWDN_N low with every CS high, waits 10 µs, then drops IF_EN; `safe_off` counts a held frame | `test_sleep_order`, `test_mvdd_failures_and_bus_fail` |
| F-11 documentation and citations | minor | **Fixed** | Stage C step 10 GPIO49 expectation; Table 11 note (2) p.44 and §10.1.1 p.61; Table 13 p.46 in `session.py`; §7.7 Figure 1 NOTE p.12 for CPOL/CPHA; the datasheet's own words for the status bits; `host_rules[6]` for per-frame checks and P-06; MARK polarity cited to architecture §9 and T3-08; the 6-per-break statement is now true; Kconfig help for the internal-clock build (which now refuses expansions); `NEURONIC_SESSION_SAFETY_REFUSAL` removed | This section, §1.6, §3, §6, §7, §9 |
| F-12 simulator and test gaps | minor | **Fixed** (completed by R-02) | CS tracked as a set; BIAS_MEAS and LOFF_FLIP checks; oracle self-tests by raw HAL calls, now also for IF_EN raised under a low CS and RDATAC in the DRDY keep-out (R-02); tests for SLEEP, READBACK, STATUS_BAD, backlog and ISR-queue overflow, REGDUMP in READY, SCLK BUDGET, RATE parsing, MVDD READ_FAILED and no-DRDY, SPI failure mid-acquisition | `test_stack` 29 PASS, `test_core` 10 PASS |
| F-13 CAL_FREQ `10`; `sleep_until` may return early | nit | **Fixed** | CONFIG2 guard refuses CAL_FREQ `10` [SBAS499C Table 14 p.47]; `sleep_until` loops; `hal_sleep_ms` rounds up in ticks and adds one (R-04) | `test_register_guard` |

Found while fixing (not in the review): after a 64-edge ISR-queue overflow the frame read
after draining it carried the index of the last queued edge but the data of a later
conversion, and the next wait started past its deadline and ended the epoch. The core now
drops that frame and allows one more 1.5 tDR before a timeout (§4); see
`test_queue_backlog_and_overflow`.

### 10.1 Focused re-review dispositions

Because the fixes changed start-up and bus rules, a focused re-review of `1c8c390` (Gemini 4
Neon, read-only, prompt §8) checked every disposition above and the new code. It is saved
verbatim in
[`docs/reviews/a0.7-firmware-rereview-1c8c390/REPORT.md`](../docs/reviews/a0.7-firmware-rereview-1c8c390/REPORT.md).
It found no blocker, 2 major, 4 minor and 1 nit, and judged F-01, F-03 to F-11 and F-13
accurate and F-02 and F-12 partly fixed. Each finding was checked against the code and the
datasheet before it was fixed. Fixes are in commits `e099cfa` (core, simulator, tests) and
`6631bd6` (ESP side).

| Finding | Severity | Disposition | What changed | Test or evidence |
| --- | --- | --- | --- | --- |
| R-01 STOP before the first DRDY waits only 1.25 tDR, less than tSETTLE | major | **Fixed** | `await_conversion_end()` takes the settling end: STOP with no DRDY yet waits until START + tSETTLE + tDR/4; the MVDD check does the same when it saw no edge | SBAS499C §9.4.1.1 p.34, Table 7 p.35, §9.4.5 p.36; `test_stop_before_first_drdy` (A0.7 and A0.5, then START again); reverting the fix makes it fail with "command 0x11 … while the conversion begun before START low is still completing" |
| R-02 simulator misses RDATAC straddling DRDY, a missing STOP wait and reversed START/arming; two oracle checks untested | major | **Fixed** | The RDATAC check uses the byte's start and end and the last and next edge, per the datasheet's "around the DRDY pulse"; any command while the post-START-low conversion still completes is flagged; DRDY armed while START is low is flagged; self-tests for IF_EN under a low CS, RDATAC before and straddling an edge, a legal RDATAC, the completing-conversion rule and early arming; A0.5 STOP asserts nothing is still converting | Mutation check (not committed), each fails the suite: START/arm reversed in `begin_epoch` and in `run_mvdd`, STOP wait removed, MVDD wait removed, R-01 reverted, R-06 removed, stale-edge floor removed |
| R-03 `recv()` without a timeout relies on cross-task `shutdown()` | minor | **Fixed** | `SO_RCVTIMEO` 250 ms; on a timeout the server checks under `s_tcp_mutex` whether `frame_tx` dropped the client, then closes it | Stub syntax check; esp-lwip behaviour [assumed], [bench-pending, Stage D step 18] |
| R-04 tick conversion truncates below 1000 Hz | minor | **Fixed** | `hal_wait_drdy()` and `hal_sleep_ms()` round up in tick units plus one tick | Stub syntax check; `sdkconfig.defaults` keeps 1000 Hz |
| R-05 counters reset after START loses MVDD(START) `tx_errors` | minor | **Fixed** | New `neuronic_stack_start_check()`; `app_main` resets `frames_sent`, `tx_errors` and the ring flag after it passes and before `neuronic_stack_start()` queues the MVDD packet | `test_budget` (start check changes neither bus nor state) |
| R-06 STOP right after an ISR-queue overflow sends the uncertain frame | minor | **Fixed** | The held frame remembers whether it was read after skipping queued edges; STOP discards such a frame. PROTOCOL.md notes that edges lost just before STOP are not counted, since no later edge shows them | `test_queue_backlog_and_overflow` (STOP after a 70-period stall: discarded, raw bytes unmodified) |
| R-07 stale `ads1299.h` comment, unused `ads1299_drdy_isr_count()`, wrong finding IDs in tests | nit | **Fixed** | Header describes the IF_EN-time attach; the function is removed; test comments cite F-07, F-11 and F-04/F-11 | Review of the diff |

The R-02 row was completed by S-01 and S-02 below.

### 10.2 Second focused re-review dispositions

The R-01 fix changed the STOP timing rule, so a second focused re-review of `c701a3d`
(Gemini 4 Neon, read-only) checked the range `1c8c390..c701a3d`. It is saved verbatim in
[`docs/reviews/a0.7-firmware-rereview2-c701a3d/REPORT.md`](../docs/reviews/a0.7-firmware-rereview2-c701a3d/REPORT.md).
It found no blocker, no major, 1 minor and 2 nits, judged R-01 and R-03 to R-07 accurate and
R-02 mostly fixed, and independently confirmed that the seven core mutations (and an eighth,
the MVDD stale-edge floor) fail the suite. Its findings concern the simulator, a comment and
one paragraph, not the firmware's behaviour. Fixes are in the commit after the saved report.

| Finding | Severity | Disposition | What changed | Test or evidence |
| --- | --- | --- | --- | --- |
| S-01 the completing-conversion oracle misses a command byte that straddles its edge | minor | **Fixed** | The simulator records whether `finish_pending` was set when each byte started, and checks that as well; in RDATAC mode any non-zero byte counts as a command | New self-test: SDATAC straddling the completing edge is flagged; removing the fix makes it fail (mutation check, not committed) |
| S-02 no self-test for RDATAC starting just after an edge | nit | **Fixed** | Self-tests for RDATAC starting 0–1 µs after an edge (flagged) and 3–4 µs after (legal) | Weakening the post-edge check to `>=` makes the suite fail (mutation check, not committed) |
| S-03 `hal_wait_drdy()` comment says one tick; §5 step 4 implies the mode is rewritten after no DRDY | nit | **Fixed** | Comment says up to two ticks long, never short; §5 step 4 says a check without DRDY stops with `NO_CLOCK` and the settling bound adds nothing there | This section; `ads1299.c` |
