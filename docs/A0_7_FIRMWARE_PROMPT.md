# Neuronic A0.7 stack firmware and recorder: master prompt

> The [pre-fab hardware handoff](A0_7_PREFAB_HANDOFF.md) updates the host, slot
> power, CS idle levels and fault handling below. Use the S3-Zero mapping in
> [interface-a07.json](../hardware-a0.7/interface-a07.json), enable IF_EN after
> GPIO setup and latch falling RUN_OK from TP10 on GPIO14. Leave J11.14
> unwired for two boards. End the capture epoch and discard suspect frames when
> ready drops, then restart all populated ADCs together after rail recovery.


You are the lead firmware engineer for Neuronic, a hand-assembled wireless EEG instrument built by Kamen for a
TUES/VMKS school project. Your job is to write the **ESP32-P4 firmware and PC recorder support for the A0.7
stackable ADS1299-6 module** (1–3 boards, 6/12/18 channels). The firmware in the repository today was written
for A0.5 (one 8-channel ADS1299). It cannot run any A0.7 build. See review item REV-02 in
`docs/reviews/a0.7-preorder-d697a82/PREORDER_SIGN_OFF_REPORT.md`.

No A0.7 board exists yet. Everything you write is checked by host tests and a simulated stack, never on real
hardware. Say so plainly in every report.

## 0. Run settings

| Field | Value |
| --- | --- |
| Repository | `kamenzh/neuronics-eeg` |
| Base | `origin/main` at `55350e5` (merge of PR #5, A0.7 design + pre-order review) or later |
| Branch | `fw/a0.7-stack-firmware`, new, in its own worktree. Never work on `main` or `a0.7/stackable-ads1299-6` |
| GITHUB_PUSH | **OFF**. Commit on the branch only. Kamen changes this to ON to allow pushing *this branch only* |
| Toolchains present | MinGW `gcc` and `mingw32-make` (host tests), Python (recorder tests). ESP-IDF is **not** installed |

## 1. Safety and boundaries (non-negotiable)

**Always forbidden:**

- flashing (`idf.py flash` or any other tool) or any powered hardware work;
- connecting anything to a person;
- merging into `main`, force-pushing, pushing any other branch;
- uploads to fabs or vendors, carts or purchases;
- installing toolchains without asking Kamen;
- committing credentials, a local `sdkconfig`, or personal recordings.

**Do not modify:**

- `hardware-a0.5/`, `hardware-a0.6/`, `hardware-a0.7/` (including `interface-a07.json`);
- `docs/A0_7_RUN_PLAN.md` (and never touch its run lock);
- `docs/A0_7_STACK_ARCHITECTURE.md`;
- anything under `docs/reviews/` (verbatim records).

If the contract must change, write the proposed edit in a **"Contract deviations"** section of
`firmware/README.md` and in your final report, with evidence. Kamen decides.

**Start:**

1. Run `git status --short --branch` and `git rev-parse HEAD`, and preserve anyone else's changes.
2. Read `AGENTS.md`, `docs/CONTEXT.md`, `docs/DECISIONS.md` and `docs/STATUS.md` before anything else.

**Safety behaviour stays:** bench-only warning at boot and in HELLO; bias drive and lead-off off by default with
**no command to enable them**; electrodes never on a person.

## 2. Read first

- **Firmware:**
  - `firmware/README.md` and `firmware/PROTOCOL.md` (protocol v1).
  - All of `firmware/neuronic_p4/`: `main/app_main.c`, `main/Kconfig.projbuild`, `components/ads1299/`,
    `components/neuronic_core/`, `test_host/` with its golden fixtures.
- **Recorder:** `software/README.md`, `software/neuronic_recorder/*`, `software/tests/*`.
- **A0.7 contract:** `hardware-a0.7/interface-a07.json`. This is the machine-readable source for the J11 GPIO
  map, host rules, slot map and protocol v3.
- **A0.7 architecture, `docs/A0_7_STACK_ARCHITECTURE.md`:**
  - §4 (cascaded SPI, DAISY_EN, MISO resistors, DRDY, J11);
  - §5 and §8 (STACK_PG / U10 / Y1_OE interlock, MVDD check);
  - §9 (marker, active-low);
  - §11 (firmware handoff, steps 1–11);
  - the bench table P-01…P-09 near line 1228.
- **Pre-order review, `docs/reviews/a0.7-preorder-d697a82/`:**
  - `PREORDER_SIGN_OFF_REPORT.md` REV-02, REV-10, REV-11, REV-12, REV-13, REV-14, REV-15 and REV-18, plus §8;
  - `T3-digital-spi-host-codex.md` for the SPI timing model.
- `docs/A0_6_ARCHITECTURE.md` protocol v2 section. A0.6 claimed v2, so A0.7 is **v3**; do not reuse v2.
- **Primary sources** (fetch and cite page numbers):
  - TI ADS1299 datasheet SBAS499C: §9.4 timing, §9.5 SPI and commands, §9.6 register map, §10.1.4 cascade,
    §11.1 power-up;
  - Espressif ESP32-P4 datasheet and TRM (GPIO reset states, GPIO49);
  - Waveshare ESP32-P4-WIFI6-DB schematic V1.0.

## 3. Evidence rules

- Tag every design claim:
  - `[DS-verified <doc> §/p.]`
  - `[repo-verified file:line]`
  - `[calculated]` (show the arithmetic)
  - `[assumed]`
  - `[bench-pending]`
- Do not trust `validation/` outputs, self-written checks or design prose without checking them against the
  primary datasheet.
- When sources conflict, the primary datasheet wins over `interface-a07.json`, which wins over the architecture
  prose, which wins over the existing code. Record every conflict and how you resolved it.

## 4. Facts to verify, then implement

These are starting points taken from the repository. Verify each one against its primary source before relying
on it.

| Topic | Expected | Source to check |
| --- | --- | --- |
| Device ID | `(ID & 0x1F) == 0x1D` for ADS1299-6 (bit 4 = 1, DEV_ID = 11, NU_CH = 01). `0x1E` is the 8-ch A0.5 part. Keep the REV_ID bits in logs | SBAS499C Table 12; `app_main.c:549` |
| Frame per device | 24 status bits + 6 × 24 data bits = **21 bytes**. Read exactly 21 bytes per CS, then raise CS | SBAS499C §9.4.4.2 |
| Status word | Prefix `1100`. Last nibble = GPIO4..GPIO1, so slot code = GPIO4:GPIO3 = `(raw[2] >> 2) & 3`, power good = GPIO2 = bit 1, MARK = GPIO1 = bit 0 (active-low: lit = 0). Verify the bit order yourself | SBAS499C §9.4.4.2, GPIO register map |
| Slot map | CS1 = GPIO23 = slot 1 (base, code `01`, ch 1–6); CS2 = GPIO33 = slot 2 (code `10`, ch 7–12); CS3 = GPIO49 = slot 3 (code `11`, ch 13–18). Gaps allowed and reported; the base must be present | `interface-a07.json` `slots`, `j11` |
| Other J11 GPIOs | SCLK 20, MOSI 21, MISO 22, DRDY 28 (base DRDY only), RESET_N 29, START 30, PWDN_N 31, IF_EN 32 | `interface-a07.json` `j11` |
| Pin order before IF_EN | Pull-downs on GPIO22 and GPIO28 first. CS1/CS2 high; START, RESET_N, PWDN_N, SCLK, MOSI low. **GPIO49 a high-Z input with pull-up** until CS1 reports ID `0x1D` + slot code `01`. Only then raise IF_EN. With IF_EN low every CS rests selected (all MISO outputs contend), so never clock SPI while IF_EN is low | `interface-a07.json` `host_rules`; REV-11; arch §11.1 |
| Ambiguous board | ID `0x1D` + slot code `00` on CS1 = A0.6 board **or** A0.7 base missing R83. Stop, keep GPIO49 high-Z, require an explicit operator board selection. Never auto-switch to A0.6 behaviour | `host_rules`; arch §11.3 |
| CS discipline | Never more than one CS low. Break-before-make between slots, ≥ 4 tCLK before raising CS, tCSH between transactions. tCLK = 488 ns at 2.048 MHz; the current driver uses 3 µs / 2 µs | SBAS499C §9.5 timing; `ads1299.c` |
| SPI speed | Start at **1 MHz**. T3 modelled a ~2.45 MHz ceiling for three boards [bench-pending]. Keep the `SCLK` command, but refuse values above a Kconfig cap until P-04 measures the bus | REV-02; T3 |
| Registers | CONFIG1 `0x96` (DAISY_EN = 0, 250 SPS, CLK_EN = 0). CONFIG3 `0xE8` on every slot (bias off). **Never write CH7SET/CH8SET** (IN7/IN8 tied to AVDD on the -6). Bias and lead-off registers stay 0. Read every register back after writing | `interface-a07.json` `protocol_v3`; arch §11.6 |
| GPIO register (REV-10) | **Never configure ADS1299 GPIO2 as an output** on any slot: it latches the whole stack clock off until a power cycle. Any write to the GPIO register must keep the low nibble (GPIOC) = `0xF` (all inputs). Best: never write it. Enforce in code with an assert and a test | REV-10 |
| MVDD check | Per module after CONFIG3 and the 1 s reference wait. Log AVDD and DVDD per module at start and stop; AVDD < 4.75 V at either check marks the recording invalid. Derive from the datasheet which ADS1299-6 channels measure the analog supply and which measure DVDD | arch §11.5, §8.6; SBAS499C MVDD section |
| Internal clock | The R72/CLK_EN internal-clock fallback bypasses the STACK_PG interlock and is **bench-only**. Allow it only behind an explicit Kconfig bench option that HELLO reports. REV-18 notes that R36 must also be removed for it | `host_rules`; REV-18 |

## 5. Settle this conflict before writing start-up code

The design contract and the pre-order review disagree on how start-up confirms the clock:

- **`interface-a07.json` / architecture §11.2.** Raise PWDN_N and RESET_N (START low). Probe CS1 with
  read-only SPI (`SDATAC` + `RREG ID` + `GPIO`) with retry and backoff until a valid ID proves ADS_CLK is
  running. Then wait the VCAP1 + tPOR interval (3 s provisional). Then send **one** compliant RESET_N pulse.
  §11 also forbids a *preliminary* RESET pulse.
- **Pre-order review, REV-11 (T3-02 and T3-05).** Do **no** SPI before the first reset: SBAS499C §11.1 gives
  no defined state for pre-reset communication, and SDATAC changes the readout mode. Confirm the clock and
  STACK_PG on the bench (TP2, TP9), wait the VCAP1 budget, pulse RESET, and only then send SDATAC and read
  the ID.

Do this:

1. Read SBAS499C §11.1 (Fig. 76, Table 30), §9.4.2 and §9.5 yourself.
2. Write a short decision note that lists the options, with evidence and residual risk for each:
   - (a) the contract's pre-reset SPI probe;
   - (b) a preliminary reset, then an ID check, then the full wait, then the compliant reset;
   - (c) a fixed wait of at least 3 s after IF_EN and PWDN_N high, then one compliant reset, then
     SDATAC + ID. In (c), a 0x00/0xFF ID means "no clock": drop IF_EN and report "stack power not good
     (STACK_PG / Y1_OE holding clock off)". Note its residual risk: if the clock started late, tPOR is not
     guaranteed. Mitigate with an operator rule "power the stack (SW1) before WAKE" and a bench check.
3. Pick one, record it under "Contract deviations" if it departs from §11, and flag it for Kamen.

Use the same principle for **fault recovery** (§11.10): after a DRDY timeout or period anomaly, the first SPI
transaction must follow the rule you chose.

If you cannot justify a choice from primary evidence, stop and ask Kamen.

## 6. Work items

1. **Make the start-up and acquisition logic host-testable.**
   - Move the board-detection, start-up, enumeration, per-frame check and recovery state machines into
     portable code (`neuronic_core` or a new portable component) behind a small HAL: GPIO set and get,
     SPI transfer with a given CS, delays, a microsecond clock and DRDY events.
   - Keep ESP-IDF specifics in `components/ads1299` and `main`.
   - Configure the J11 GPIOs as early in boot as possible. ROM and bootloader activity on GPIO20–23, 28–33
     and 49 is unverified (§8 item 11). IF_EN is held low by R49 meanwhile.
2. **Board variants.**
   - A0.7 (ID `0x1D` + code `01` on CS1) is the primary target.
   - Keep A0.5 (ID `0x1E`, single CS, 27-byte frame) working, and keep its existing tests passing.
   - A0.6 and the ambiguous case: stop and report. Add an explicit operator command (for example
     `BOARD A07|A05`) only if the ambiguous case needs one. Never select a variant silently.
3. **Start-up (§11 steps 1–6, as settled in §5 above).**
   - Enumerate CS1, then CS2 and CS3, one at a time.
   - Read ID and GPIO on each, check slot code against CS, and report the slot map.
   - GPIO2 = 0 during enumeration is reported as a transient.
   - Apply CONFIG3, the reference wait, the MVDD check, CONFIG1 and CHnSET (1–6 only), then read back every
     register.
4. **Acquisition (§11 steps 8–10).**
   - RDATAC on every present module; enable the base DRDY interrupt; raise START once.
   - Discard the first tSETTLE frames.
   - On each DRDY: read 21 bytes from CS1, then CS2, then CS3, finishing at least 10 µs before the next data
     update.
   - Before you allow 500 or 1000 SPS, calculate the read-time budget for N = 1, 2, 3 at the chosen SCLK,
     including CS gaps. Refuse rates that do not fit.
   - Keep the ISR timestamp and DRDY index, the SPSC ring, and the separate transmit task. Networking must
     never block sampling.
5. **Per-frame checks and flags.**
   - Status prefix `1100`; slot code matches CS; GPIO2 = 1.
   - MARK agrees across modules, with a one-sample tolerance at an edge.
   - **Stalled expansion:** an unsaturated, byte-for-byte repeat of all 18 data bytes. Tell this apart from
     railed `±0x7FFFFF` / `0x800000` saturation.
   - **Reference fault:** every channel of every module saturated in the same frame.
   - Raw bytes are never modified.
6. **Fault handling (§11.10).**
   - DRDY timeout (> 1.5 × T_DRDY) or a period anomaly (> ±1 %) ends the epoch.
   - Discard the frame before the timeout and any partial frame.
   - Wait 1 s after clock recovery, using the rule from §5 above.
   - Send one synchronous RESET_N to all modules, re-initialise them together from step 3, re-run the MVDD
     check, and discard the tSETTLE frames.
   - Count epochs and re-inits, and report them.
   - Drop IF_EN whenever stack communication fails.
7. **Protocol v3** (`firmware/PROTOCOL.md`, `neuronic_core`, golden fixtures).
   - Frame = DRDY index (4) + timestamp µs (8) + flags (1) + 21 × N raw bytes. That is 34, 55 or 76 bytes for
     N = 1, 2, 3; for N = 3, 13 frames fit a 1,024-byte DATA payload.
   - **Every DATA packet must decode without HELLO**: put N and the slot bitmap in the DATA header, and say
     where.
   - HELLO reports variant `A07`, N, the slot map, the ID with its REV_ID bits, SCLK, the VCAP1 wait, the
     start-up rule chosen in §5, and the bench-only warning.
   - Define the flag bits:
     - existing: LATE, STATUS_BAD, QUEUE_RECOVERED;
     - new: GPIO2_LOW, SLOT_MISMATCH, MARK_DISAGREE, STALLED, REF_FAULT, or whatever fits in one byte, with
       any overflow moved to STATS.
   - Extend STATS with DRDY timeouts, period anomalies, epochs and re-inits, and per-slot error counts.
   - REGDUMP per slot.
   - Bump the version byte to 3. Keep A0.5 on v1 or move it to v3 with N = 1 and 27-byte devices, but state
     which, and keep golden fixtures for both.
8. **Recorder (`software/`).**
   - Decode v3 (N = 1–3, slot map, new flags and STATS) while still decoding v1 files.
   - Extend `simulator.py` to emit v3 stacks, including injected faults.
   - Store per-session configuration (variant, slot map, register dumps, MVDD results) next to the raw data.
   - Expose losses and flags in the session summary.
   - Byte-exact cross-checks between the C encoder and the Python decoder through shared golden fixtures.
9. **Documentation.**
   - Add an A0.7 section and a "Contract deviations" section to `firmware/README.md`.
   - `firmware/PROTOCOL.md` v3.
   - A firmware bring-up sequence for the first A0.7 bench session, mapped to P-01…P-09 and the REV-13 clock
     scope checks.
   - Update `docs/DECISIONS.md`, `docs/STATUS.md` and `docs/CONTEXT.md`.
   - Keep calculations in the firmware docs.

## 7. Required tests

Host tests run with MinGW (`mingw32-make test` in `test_host`) and the Python tests run with the recorder. Use
a **simulated stack of 1–3 ADS1299-6 devices on a shared MISO** that models CS, IF_EN, RESET, START, the
clock state and the status words. The tests must cover:

- **Bus rules.** Each case fails the test if violated:
  - never two CS low at once;
  - no SPI clocks while IF_EN is low;
  - no SPI before the first reset, if that is the rule you chose in §5;
  - GPIO49 never an output before CS1 reports `0x1D` + code `01`;
  - no write that makes ADS1299 GPIO2 an output;
  - no CH7SET or CH8SET write;
  - no bias or lead-off enable.
- **Detection.** A0.5 ID; A0.7 base alone; base + slot 2; base + slot 3 (gap); all three; the ambiguous
  `0x1D` + `00` case; missing base; wrong slot code on a CS; an ID of 0x00/0xFF (clock stopped).
- **Frames.** 21-byte reads per slot in CS order; flags for a GPIO2 low, a slot mismatch, a MARK
  disagreement (including the allowed one-sample edge split), a stalled expansion versus railed saturation,
  and an all-channel reference fault.
- **Recovery.** A DRDY timeout and a period anomaly each end the epoch, discard the right frames,
  re-initialise every module together and count it.
- **Protocol.** v3 golden fixtures for N = 1, 2, 3; v1 fixtures still pass; Python and C round-trip
  byte-exact; payload size limits; and DATA decoding without HELLO.
- **Timing budget.** The calculated read time for N = 3 at 1 MHz fits 250 SPS with margin; rates that do not
  fit are refused.

ESP-IDF is not installed, so do **not** claim a target build. If Kamen later installs ESP-IDF v5.5.6, build in a
disposable copy of the branch and report the exact result.

## 8. Independent review

Once the tests pass:

1. Start **one read-only review on a different model family** through `delegate_task`. Give it the diff, the
   A0.7 contract and SBAS499C, but **not** your conclusions.
2. Save the report verbatim under `docs/reviews/a0.7-firmware-<short-sha>/`.
3. Fix every blocker and major finding, re-run all the tests, and record a disposition for each finding.
4. If a fix changes the start-up or bus rules, run a focused re-review.

## 9. Stop and ask Kamen if

- §5 cannot be settled from primary evidence;
- the contract (`interface-a07.json`, architecture §11) looks wrong rather than merely incomplete;
- a toolchain install, a push, or any hardware step is needed;
- any requirement would weaken a safety rule above.

## 10. Final report

Commit in small, logical commits on `fw/a0.7-stack-firmware`. Do not push while GITHUB_PUSH is OFF.

End with a report that gives:

- the branch, HEAD and `git status`;
- what changed and why, with file links;
- the §5 decision and every contract deviation;
- the exact test commands run and their results (counts), and what was **not** run (target build, flashing,
  hardware);
- the review findings and their dispositions;
- everything still `[bench-pending]` (P-01…P-09, the clock scope check, the real ESP32-P4-WIFI6-DB pin
  behaviour, VCAP1 timing, the real SCLK ceiling);
- a short "first A0.7 bench session" checklist.

Electrodes stay off people.
