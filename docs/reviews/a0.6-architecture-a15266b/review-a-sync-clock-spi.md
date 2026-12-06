# A0.6 architecture review (a): synchronization, clocking, reset, SPI and frame

- Reviewer: independent delegate, GPT-6.1 Terra (Codex, reasoning effort xhigh), read-only
- Target: `docs/A0_6_ARCHITECTURE.md` at commit `a15266bb1a94e4dac9835adbe952fd498df40de7`, branch `a0.6/dual-ads1299-6`
- Date: 2026-12-06 (UTC)
- Preserved verbatim below, except that the reviewer's local file links were shortened to section names. Dispositions are in the architecture record, not here.

---

Reviewed A0_6_ARCHITECTURE.md at commit `a15266bb1a94e4dac9835adbe952fd498df40de7`. The target worktree was clean. This was a read-only review; no hardware was tested.

The external-clock architecture is plausible, but its startup conditions and synchronization checks need qualification. The internal-master fallback has a definite firmware sequencing defect.

1. **F-01 — Internal-master fallback cannot follow the stated sequence.**
   **High · high confidence · demonstrated defect.** Location: B2 and F, fallback; U1 `CLK_EN`, U6 `CLK`. TI says the device wakes in RDATAC, where SDATAC must precede register commands; the fallback tries to write U1 CONFIG1 before step 4 sends SDATAC. Even if corrected, step 6 subsequently writes `0x96` to *both* devices, clearing U1 `CLK_EN` and removing U6's clock. U6's RESET command also needs 18 tCLK before further commands. **Source:** ADS1299 SBAS499C, §§9.5.3.4, 9.5.3.7–8, Table 6, Table 13. **Correction:** SDATAC U1 first, write/read back U1 CONFIG1 with `CLK_EN=1` (`0xB6` at 250 SPS), wait for valid U6 clock and its tPOR/VCAP1 conditions, reset U6, wait 18 tCLK, then SDATAC and configure U6. Preserve U1's clock bit through every later configuration write and recovery.

2. **F-02 — Clock validity and VCAP1 timing are assumed, not established.**
   **High · high confidence · missing evidence.** Location: B2 and F startup steps 1–3; Y1 OE, both CLK pins 37 and VCAP1 pins 28. Tying OE to PWDN does **not** make the clock valid at the instant PWDN rises: SiTime specifies an enable delay, and startup from an unpowered oscillator can take up to 5 ms after its supply reaches minimum. TI starts external-clock tPOR only when CLK is present and valid; it also requires **each** VCAP1 to exceed 1.1 V before reset. A fixed three-second wait is a repository assumption, not a measured threshold or guaranteed maximum; the host also lacks board-power sensing. **Sources:** ADS1299 §11.1 and Figure 76; SiT8008 rev. 1.11, pp. 1–3. **Correction:** start the wait after verified or conservatively bounded rail and clock validity, and qualify the VCAP1 delay on both devices over startup conditions, or measure both thresholds. State the assumed board-power condition and fail safely if it is absent.

   Gating CLK while PWDN is low is **not demonstrated illegal**: TI §§9.3.2.2 and 9.4.3 recommend shutting the external clock down during power-down. I found no stated requirement that CLK remain present while PWDN is low or already be valid at its rising edge. TI's Figure 67 illustrates external clock before PWDN release, so simultaneous control should be described as a sequence to validate, not as proof of clock validity at wake.

3. **F-03 — CS pull-ups deliberately depart from the specified power-up sequence.**
   **High · high confidence in deviation; uncertain consequence · missing evidence.** Location: B6, `ADS_CS1_N`/`ADS_CS2_N`, pin 45 on each ADC. A pull-up to DVDD reduces the risk of driving an unpowered input from an independent supply, but does not establish compliance with TI's instruction to keep *all* digital and analog inputs low until supplies stabilize. **Source:** ADS1299 §11.1, p. 70. **Correction:** obtain TI clarification for the supply-tracking CS case or change sequencing so CS remains low through stabilization while DOUT contention is controlled. Scope both rails, CS and DOUT during slow and asymmetric power ramps. Do not claim that supply tracking alone proves compliance.

4. **F-04 — DRDY2 level sampling is a useful alarm, not proof of lockstep.**
   **High · high confidence · plausible risk.** Location: A3/B3/F step 9, DRDY pins 47. Shared clock, matching rates and a common START support synchronization, but sampling DRDY2 in the DRDY1 ISR depends on device skew, buffer delays and ISR latency. A slightly later DRDY2 can produce a false mismatch; a low DRDY2 can also be stale or have occurred earlier. Shared SCLK forces even the deselected device's DRDY high, potentially hiding its event. A matching status prefix cannot identify the conversion epoch. **Source:** ADS1299 §§9.4.4.1, 9.5.2.1, 10.1.4 and Figure 69. **Correction:** retain the level check as a diagnostic, timestamp or capture both DRDY edges independently for qualification, define acceptable skew and timeout, and invalidate/resynchronize paired frames after mismatch, missed edges or reset.

5. **F-05 — The frame-length test can give a false positive.**
   **Medium · high confidence · demonstrated test defect.** Location: A3. A channel byte can coincidentally have high nibble `0xC`, so a header-like byte at offset 21 or 27 alone does not establish frame length. **Source:** ADS1299 §9.4.4.2, p. 36, specifies repeated data in multiple-readback mode. **Correction:** compare complete repeated frames at both candidate periods using deliberately distinctive, nonzero channel data, repeat across conversions and both ADCs, and keep the 54-byte read inside one conversion window. Restore the normal CONFIG1 setting afterward.

   Reading 21 bytes remains a **conditional inference**, not a proven fact for both hypotheses: TI says output length depends on channel count and gives the eight-channel example, but does not explicitly specify the -6 length here. The proposed partial-read behavior if padded should also be checked on the actual device before treating it as established.

6. **F-06 — RDATAC timing and overrun handling are incomplete.**
   **High · high confidence · missing requirement.** Location: B4 and F step 9. The table gives wire time but does not budget interrupt latency, task scheduling, GPIO and transaction overhead, or forbid a read during the 4-tCLK update interval at the next DRDY. If the second device is read across an update, the two halves may correspond to different conversions even when both headers pass. The table also omits multi-byte command decode timing. **Source:** ADS1299 §§9.5.2.2, 9.5.3.1 and 9.5.3.7, Equation 9 and Figure 46. **Correction:** require both reads to finish before the next update window, detect a newer DRDY during either read, flag/drop the entire pair and resynchronize. Include `tSDECODE ≥ 4 tCLK` for register commands, especially in the slower internal-clock fallback; the baseline driver's explicit 3 µs delays are relevant.

7. **F-07 — DOUT fault-current and detection claims overstate the evidence.**
   **Medium · high confidence · demonstrated evidence defect.** Location: B6, DOUT pins and R54/R55. The 5 mA calculation is an ideal nominal-supply upper estimate for opposing drivers with two 330 Ω resistors, but TI's ±10 mA absolute-maximum entry is explicitly **input current**; it does not establish an allowable continuous DOUT contention current. Also, a stuck driver need not always corrupt an ID read detectably. **Source:** ADS1299 §7.1, p. 7 and §9.5.2.4. **Correction:** enforce mutually exclusive CS in hardware or firmware, analyze resistor tolerances and the actual output fault condition with TI-supported limits, and do not claim ID checks detect every stuck-output fault. Measure contention only under a controlled bench fault test.

8. **F-08 — Reference settling is omitted from the new startup handoff.**
   **Medium · high confidence · missing requirement.** Location: F steps 6–9, both VREFP pins 24. CONFIG3 enables the internal references and the sequence immediately proceeds toward acquisition. TI lists 150 ms **typical** reference startup, and the A0.5 firmware contract already calls for a settling delay. Early samples may therefore be unsettled. **Source:** ADS1299 §7.5, p. 10 and Figure 67, p. 62. **Correction:** explicitly wait after enabling each reference and qualify the interval on both populated reference networks; mark early data invalid until the chosen criterion is met.

9. **F-09 — Normal recovery is not specified as a two-device operation.**
   **Medium · high confidence · missing requirement.** Location: F, shared RESET/START and independent CS. A reset or lost clock on one device can leave the pair with different register state or conversion phase; continuing after only setting a frame flag can produce apparently well-formed but mispaired data. Reset also restores default register values. **Source:** ADS1299 §§9.4.2, 9.5.3.4 and 10.1.4. **Correction:** define a stopped, both-device recovery: disable acquisition, restore valid clocks, reset as appropriate, wait 18 tCLK, SDATAC each, reconfigure and read back both, then issue a common START and start a new acquisition epoch.

The following claims checked out against the cited source:

- The -6 ID low five bits are `0x1D`; CH7SET/CH8SET and the Table 11 bits marked for channels 7–8 are zero on the -6. **ADS1299 Table 11 and Table 12, pp. 44–45.**
- Separate-CS cascaded wiring shares DIN, DOUT and SCLK, with deselected DOUT high impedance. `DAISY_EN=0` is consistent with ordinary single readout; `1` enables multiple readback. **§§9.5.2.1, 10.1.4.1 and Table 13.**
- Shared START with a shared clock and equal data-rate configuration is TI's intended synchronization method. CONFIG1 writes reset the digital filter, so configuring both with START low before a common START is sensible. **§§9.4.2 and 10.1.4, Figure 69.**
- SCLK forces DRDY high even with CS high; sampling DRDY2 before the first SCLK is therefore necessary for the proposed level check. **§9.5.2.1.**
- At 3.3 V, the stated CS setup, CS hold, CS-high and SCLK minimums are correctly transcribed; the `0xC` status prefix and MSB-first two's-complement channel format are correct. **§§7.6–7.7 and 9.4.4.2.**
- A 55-byte v2 frame and 18-frame maximum fit the existing six-byte DATA payload header: `6 + 18 × 55 = 996` bytes. `42 × 250 = 10,500` raw ADC bytes/s. This checks arithmetic, not an implemented protocol.

The local ADS1299 PDF hash matched the supplied SHA-256. I checked the PDF's layout-preserved tables as well as the supplied text extraction; no bench measurements or firmware execution were performed.
