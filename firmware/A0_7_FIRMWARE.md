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
   RDATAC, DRDY interrupt on, START high once, new epoch, discard the settling frames.
