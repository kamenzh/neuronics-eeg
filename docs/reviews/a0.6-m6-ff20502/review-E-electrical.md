<!-- Provenance: Milestone 6 review E (schematic, electrical design, bench plan and
firmware handoff), delegated through T3 delegate_task to Sonnet 5.5 (Claude, effort
xhigh), task …5b0edb88-0d3d-45bc-97ad-d0d26b233958, read-only review of commit ff20502
(partly re-read at 3886f78), returned 2026-12-07. Saved verbatim below this comment by
the scheduled resume session; dispositions are in docs/A0_6_HANDOFF.md ("Milestone 6
review dispositions"). The rule breach the reviewer discloses (pip download into the
lead session's worktree t3-7d42ac77) was checked afterwards: that worktree is clean and
holds no .whl files. -->

Checks are finished. This is the independent hardware review of Neuronic A0.6.

# A0.6 independent hardware review (electrical design, bench plan, firmware handoff)

**Reviewed:** commit `ff20502` (schematic, netlist and BOM), branch `a0.6/dual-ads1299-6`, worktree `…/a06-dual-ads1299-6`.
- HEAD later moved to `3886f78` (reviews, L-01/L-02/L-03 layout fixes). I re-read the BOM row for C15 and the docs at `3886f78`. I did **not** re-run ERC or the netlist there, and I did not review the rest of the electrical delta.
- The working tree also held uncommitted tool edits and an untracked `docs/A0_6_HANDOFF.md`. I read that file. The docs line numbers below are from the working tree at `3886f78`.
- For any PCB look I used the committed `ff20502` PCB, not the modified working tree.

**What I ran** (all in my scratchpad, on copies):
- `kicad-cli` ERC and netlist export of the `ff20502` schematics. ERC lists 0 violations.
- My own scripts comparing all 128 ADC pins (U1 and U6) with SBAS499C and the architecture §A4 table.
- My own pinout checks of TXU0304, TPS7A24, SN74LVC1G17, BAV199, BAT54 and SiT8008 against the netlist.
- A comparison of the J11 netlist with `interface-a06.json`.
- An A0.5 against A0.6 netlist diff. The only differences are the intended ones.
- A re-run of `check_contact_faults_a06.py` from a copy. It reproduced the author's results: worst single fault 0.172 V, worst double fault 0.185 V.
- An independent calculation of the power-off injection model.
- Hand calculations for CMRR, the reference-capacitance match, the power budget and the marker thresholds.

**Read only, not run:**
- TI SBAS499C pp.5–12, 33–34, 45–46, §9.3.2.2, §9.5.2, §10.1.4 and §11. I used the rendered pages for tables, because the text extraction is scrambled.
- Repo copies of the TPS7A24, TXU0304, BAV199, MF-MSMF and KEMET C0G/X7R datasheets.
- SiT8008 and SCES351Y pages.
- The architecture, bench plan, handoff, run plan and BOM.

No firmware exists, and nothing was flashed. Nothing was purchased, carted or uploaded.

**Rule breach to disclose.** I ran `python -m pip download pymupdf` with the working directory in this session's own repository worktree (`t3-7d42ac77…`). That created about 12 untracked `.whl` files (about 90 MB) there. I moved them to my scratchpad, and `git status` is clean again. No tracked file was touched. Nothing was staged, committed or stashed, and no other worktree was changed.

## Findings

No blocker or high-severity electrical finding. Severity: medium, low, note.

| ID | Sev | Location | Evidence | Fix | Needs |
| --- | --- | --- | --- | --- | --- |
| E-01 | medium | BOM C15 `C0805C100D5GACTU` (`bom-a06-review.csv:16`, `parts-a06.json:311`, `design-a06.json:1453`). Still present at `3886f78`. | In KEMET part numbers `D` means ±0.5 pF. The KEMET C0G datasheet (repo copy `KEM_C1003_C0G_SMD.md`) lists B/C/D only for values below 10 pF. At 10 pF the codes are F/G/J/K. So this MPN is probably not a catalogued part. I did not check the KEMET configurator or distributor stock. | Use `C0805C100J5GACTU` (±5 % is ±0.5 pF, the same absolute tolerance). Confirm stock. | BOM, `parts-a06.json`, `design-a06.json`, and the `Candidate_MPN` field if the sheet carries one |
| E-02 | medium at `ff20502`; closed in `3886f78` for the BOM row | BOM C15 and the sheet text in `inputs_u1.kicad_sch:792` ("10 pF fitted"), against architecture:256, bench:107 and the routing record, which all say "leave C15 off". | At `ff20502` the BOM said fitted (DNP=no), so a BOM-driven assembly would have fitted 10 pF. The reference node would then be 14.3 pF heavy instead of 4.3 pF. [calc] CMRR ≈ ω·R·ΔC with R = 200 kΩ: at 60 Hz that is −59.3 dB with C15 fitted and −69.8 dB with it off. The fitted case sits right on the bench goal of 60 dB. `3886f78` sets DNP=yes. | Confirm that the schematic text no longer says "10 pF fitted". Confirm that the **regenerated** fabrication BOM and placement file under `fabrication/A0.6` list C15 as DNP. The M5 package was built at `ff20502`, and I did not check it. | Verify only |
| E-03 | medium | Bench §5.5 (line 90). | The test signal comes from each device's own divider (fCLK/2^21, so a 1.024 s period). SBAS499C does not say the two dividers share a phase. The only text I found is "internally generated … CAL_FREQ". A failure of "transition index identical on all 12 channels, ±0, over 60 s" would not separate a sync defect from unspecified test-signal phase. A pass would not prove synchronization either. | Make §5.5 per-device (amplitude, channel order). Prove cross-device sync with an external common step: one generator edge split to one channel on each device, and the same index on U1 and U6. §5.4 (DRDY1/DRDY2) and §8.3 (marker) stay as evidence. | Bench plan |
| E-04 | medium | Bench line 9 against §3–§11. | The plan forbids USB while anything is on the jacks. It never says how the P4 is powered or flashed in §3–§11. J11 pin 11 (`HOST_3V3`) feeds the buffers' VCCA from the P4. From §6.2 on, fixtures and mains-earthed instruments sit on the jacks, and §11.1 needs the P4 running Wi-Fi. As written the plan is either contradictory or silent. If the P4 is on USB, board GND becomes PC and mains ground. | Add a subsection on P4 power and ground. Flash and calibrate with jacks empty, then remove USB and run from battery or a bench 5 V. Log over Wi-Fi. Use a battery-powered scope or laptop, or an isolation transformer, and record which. | Bench plan |
| E-05 | medium | Bench §2, §3, §11.2 and architecture §D5 (line 331). | Back-feed between 0.1 V and the operating minimum is stated as a bench measurement, "pending". The plan has no step for it. Missing: (a) host-only with the board off, measuring DVDD, AVDD, VBAT, the clock and J11 pin 11 current, with IF_EN low and then high; (b) a scope capture of the turn-on ramp (AVDD, DVDD, clock enable, PWDN); (c) a scope of the decay in §11.2 when the supply is pulled. | Add these as §2.10, §3.0 and a §11.2 extension. Pass if AVDD and DVDD stay < 0.1 V and the buffers stay high-impedance. | Bench plan |
| E-06 | low | Bench §2, power-up ramp. | The recommended range for AVDD − DVDD is −2.1 V to +3.6 V (SBAS499C §7.3). That table row is garbled in the text extraction and I read it from the rendered page. If DVDD (3.3 V) rises before AVDD passes about 1.2 V, the difference is briefly below −2.1 V. It is a recommended condition, not an absolute maximum, and §11.1 only says to let the supplies settle. | Capture both ramps (E-05b) and record the worst AVDD − DVDD. | Bench scope only |
| E-07 | low–medium | `C29`/`C42` (U1), `C129`/`C142` (U6), 22 µF X7R `C1210C226K3RACTU`. Bench §5.2, architecture §F step 9. | Each VREFP has 44 µF plus 0.1 µF. TI Figure 77 shows 10 µF plus 0.1 µF. [calc, assuming settling scales with C] 150 ms becomes about 0.66 s. Bench §5.2 (< 500 ms) and the firmware wait (500 ms) could fail or under-wait on a healthy board. I did not verify which capacitor TI's 150 ms figure assumes. | Make §5.2 record-only, or set the criterion to < 1 s. Poll VREF or use a longer firmware wait (the VCAP1 wait is already 3 s). | Bench plan, firmware wait |
| E-08 | low | Bench numeric windows: **3.2** (line 64), **5.5** (line 90), **2.7** (line 53), **2.8** (line 54), **1.4** (line 33). | 3.2: 2.04790–2.04810 MHz is ±48.8 ppm, narrower than the ±50 ppm part plus counter error. 5.5: the 1.84–1.91 mV window is ±1.9 %, against ±2 % in the spec. 2.7: the "< 1.7 V (≤ 1.7 mA)" limit has no cited basis. 2.8: §2 says 9.0 V but 2.8 says 10.2 V. 1.4: a DMM ohms range applies up to a few volts at VBAT, so the "> 10 kΩ" result depends on the meter. | Use 2.047898–2.048102 MHz plus a stated counter uncertainty. Use ±2 % around 1.875 mV. Cite a source for the 2.7 limit, or drop the number and record it. Say "raise to 10.2 V" in 2.8. Name the meter range for 1.4. | Bench plan |
| E-09 | low | Architecture §F steps 7–8 (lines 354–355), bench §4.5 and §8.3. | Step 8 writes "DAISY_EN = 0" without saying what it means. In the register map 0 means daisy-chain mode and 1 means multiple readback. The TI prose in §10.1.4.2 ("enabled by setting the DAISY_EN bit") contradicts the register map. DAISY_IN is grounded, so 0x96 works. The bench §5.3 "27-byte read" check will show which mode applies. Step 7 does not give the MVDD mapping: channels 1, 2, 5, 6 read (AVDD+AVSS)/2, and channels 3, 4 read DVDD/4. It needs gain 1 (2.5 V at AVDD/2 against ±4.5 V full scale at gain 1), the ±2 % error [DS p.10], and it reads U1 only. In the status word (`1100`, LOFF_STATP, LOFF_STATN, GPIO[7:4]) GPIO1 is the least significant bit, byte 2 bit 0. The handoff does not state this. | Say that DAISY_EN = 0 means daisy-chain mode per the register map, with DAISY_IN tied to GND. Add the MVDD mapping, gain and formula, and read U6 too. State the GPIO1 mask and that GPIOC leaves GPIO1 as an input. | Docs and firmware spec |
| E-10 | low | `A0_6_BENCH_PLAN.md:3` and `:38` link `A0_6_HANDOFF.md`, which is untracked at this revision. The handoff's §Verdicts and dispositions say PENDING. Trim-stock lists: bench:107 (4.7, 10, 22 pF) against handoff:46 (4.7, 15, 22 pF). `A0_6_MISSION.md:59` says "photodiode marker". | The link target is not in Git. Bench §7.3 itself uses 15 pF, so the stock list must include it. The design uses a phototransistor (architecture §E, line 337). | Commit the handoff. Use 4.7, 10, 15 and 22 pF in both lists. Change the wording to "phototransistor". | Docs |
| E-11 | low | J17 pin 1 (`MARK_3V3`, via R73 and D15). Architecture §E (lines 336–337). | Pin 2 has R75, D16 and U8. Pin 1 has only D15 (BAT54, reverse) onto DVDD and nothing clamping it. D15 conducts into DVDD only above its reverse breakdown. A positive pulse then reaches DVDD through R73 (1 kΩ), a rail rated 5.5 V absolute. A negative pulse conducts forward into the same net. The J17 pin 1 and ESD protection path rests on D15 and R73 alone. I did not verify the Nexperia BAT54 datasheet. The sensor currents (≥ 44 µA white, ≤ 20 µA black) give 2.07 V and 0.94 V into 47 kΩ. That is only 12 mV below VT+max (2.08 V) and about 70 mV under VT−min (1.01 V). There is no ambient-light analysis. | Bench only, so no copper change. Keep the silkscreen "BENCH ONLY". Use ≥ 45 µA for the white current. Add a tested 8.1 variant with room light on a black screen. | Docs and bench plan |
| E-12 | note | TPS7A24 COUT; F1 PTC; bleeds; 0.1 µF bypass placement. | My sum of the `AVDD_5V` capacitors is about 37 µF nominal, against COUT 1–100 µF and "effective ≤ 50 µF". X7R DC-bias derating makes the effective value smaller, so margin is fine, but the record does not tabulate it. MF-MSMF014 holds 0.14 A at 23 °C, 0.12 A at 40 °C and 0.06 A at 85 °C. The EEG board draws about 55 mA. The architecture says the P4 branch is fed from the same pack but not whether through F1; confirm that. Three bleeds draw 30 mA constantly, on purpose (§D3). Some 0.1 µF bypass caps are about 10 mm from their pins on the committed PCB. TI says "as close as possible". That is the layout reviewer's call. | Tabulate the capacitance. Confirm the P4 branch is not behind F1. | Docs |
| E-13 | note | BOM scope. | Parts the bench plan assumes are not in the BOM: the JST XH mating housing and crimps for J17, the phototransistor, the touchproof plugs (Sino-k `SGE117DN`), the J11 harness and its P4 end, and the 6×AA pack with its holder. Plug fit at 10 mm pitch, the J11 hole size and the P4 pad table are already on the handoff's "Before I order" list. | Add the items to the order list so the first bench session is not blocked. | Docs |

**Checked, no discrepancy:**
- All 128 U1/U6 pins against the datasheet and architecture §A4. IN7/IN8 (pins 1–4) are tied to AVDD, as the datasheet requires for the -6.
- Shared CLK/Y1 with OE on PWDN, and the CLKSEL pulls.
- The R30/R130 CS pull-downs.
- The DOUT merge through R54/R55 with CS-based exclusion.
- The shared START, RESET and PWDN lines.
- The J11 mapping against `interface-a06.json`: pin 1 GND, pin 2 keyed and unwired, pin 11 supplies the host-side buffers, pin 12 is IF_EN.
- The TXU0304 directions.
- The bias topology: only BIASINV is joined, with the three 499 Ω bleeds.
- Power-off injection: 0.172 V and 0.185 V, against the 0.3 V limit.
- The firmware start-up order against §11.1 and Figure 76.

**Unverified:**
- The Nexperia BAT54 datasheet.
- The Würth 613014 drawing (J11 hole size).
- The SiT8008 land pattern.
- P4 header pad numbers.
- The 21-byte frame on real silicon.
- VREFP settling against capacitance.
- Stock and lifecycle claims (Mouser, DigiKey), which are conversation-reported.
- C9 `C0805C241F5GACTU` availability.

## Verdicts

**Component ordering — conditional.** Nothing in the electrical design blocks it. Fix E-01 (the C15 MPN) and confirm the regenerated fabrication files carry C15 as DNP (E-02). The three items already on the handoff list are still open: plug fit at 10 mm, the J11 hole, and the P4 pad table. I cannot close those from the repository. Layout and fabrication belong to the other reviewer.

**First bench power-up, electrodes disconnected — GO.**
- Use a current-limited supply (80 mA in §2), start with J11 open and every jack empty, and do the §1 unpowered checks first.
- Do not connect the controller until E-04 and E-05 are added to the plan.
- Capture the turn-on ramp (E-06).
- No person and no electrode, at any step.

**Synchronized 12-channel acquisition — supported by the circuit, not demonstrated.**
- The design has the shared clock, START, RESET and PWDN. It has separate CS lines and both DRDY lines.
- No firmware exists to show it works.
- Bench §5.5 as written cannot demonstrate it (E-03).
- The §5.4 DRDY agreement and an external common step are the real evidence.
