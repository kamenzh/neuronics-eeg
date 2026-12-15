# A0.8 release work log

## Input freeze and review, 2026-12-13

- [Baseline hashes and starting status](baseline.json) capture the local A0.8 source, archives and cart pair. The PCB matched the requested 7114dcc5… baseline. The rolled-back attempts left no newer release output. The December 13 suggestions are not an export.
- **Stop on the original 7114dcc5 board.** U18 is TLV803EA30DBZR. TI SLVSES2J Fig. 6-1 and Table 12-1 specify ground on 1, RESET on 2 and supply on 3. The old saved PCB, symbol and typed test all wrongly assigned RESET to 1. The last R selects packing. A pinout R would precede DBZ. This also affects the preserved A0.7 guard. Do not mix the files or build from either old archive.
- Old stack and host sheet notes describe an incompatible third-slot link and a different U7. The slow PG_LOCAL rise into U21 and the floating ADS DOUT into U15 also need correction. The 3.3 V supervisor alone cannot reject every named dip.
- Independent analog review on the frozen source highlighted U17 intermediate-rail leakage, VREFP startup and BIAS transients. Equal pin sharing and relaxing an absolute voltage limit are not accepted as fault proofs. The 10 Ω ERJ-P08J100V is ±5%, so the existing 0.48 A initial-current estimate is consistent at 4.55 V.
- The Claude Team analog review and one bounded Gemini Neon search pass completed. Gemini returned snippets without resolved product links. Lead checks supplier pages independently. No Claude API fallback or extra spend authorization. Model billing telemetry was unavailable.

## Staged RC1, 2026-12-13 12:49 UTC

- In the temporary release workspace, the corrected U18, dual TLV9022, SN74LVC1G97 AND and SN74AUP1G125 output gate are routed. A 2.7 kΩ pull holds local CS. The staged routing passed 38/38 with 2,846 segments, 486 vias and no KiCad opens, violations or parity findings. The protected copper check matched all 447 control objects. Final recheck follows the part freeze. The one difference from the legacy 147-file list is the previous editor's local A0.7 .kicad_prl, already different at entry. Preserve it.
- A second independent Claude Team review found stale population notes, inadequate edge-capture rules and ambiguity in the register/status expectations. Treat the assumed START slip probability as unsupported. Use a matched hardware timer and physical phase test. The P4 recorder remains historical.
- The staging inputs are in the local temp folder neuro08rc-2ade4121. start holds the original, candidate holds checks, design_rc.py and prep.py plus locs.json and ed.json describe deltas from 7114dcc5, rcboard.py writes only the scratch routing board. Keep the final board authoritative after import.
- Parsed the actual BIFF and OOXML cart pair. They include two separate fuse lines, one backordered 5032 clock, one ADS1299-6 from each supplier and two short stack strips before the practice increment. No changes were made to the exports.

## RC1 imported, 2026-12-13 (Claude Opus 5.5 resumed after the Codex quota stop)

- Resumed from the staged workspace neuro08rc-2ade4121 (candidate board 0a0c4727…). Lead re-verified every new pin map against the downloaded data sheets: TLV803EA30DBZR (TI Table 6-1 and Table 12-1, 1 GND / 2 RESET / 3 VDD; the RESET-on-1 parts are …RDBZR), TLV9022 DDF (Table 4-2, DDF0008A 8× 1.05 × 0.45 mm, 2.6 mm span), SN74LVC1G97 (Table 7-1, Y = C ? A : B, B grounded gives ROLE_IN AND PG_LOCAL), SN74AUP1G125, SN74LVC1G17, REF3312 DBZ and OPA388 DBV.
- 5 V startup margin decision: no hardware change. The AVDD window is bounded on both sides (fast-dip assert ≥4.775 V, release ≤ LDO minimum). TPS7A24 fixed is ±1.25 % over −40…125 °C, ±0.5 % at 25 °C. At 25 °C the guaranteed margin is about 45 mV; the full-temperature unscreened corner is −14 mV. The failure is fail-safe (PG_LOCAL stays low). LP2985 was rejected because the same order code can ship legacy silicon (±2.5–3.5 % over temperature), and TPS7A25/26 because they are WSON only. Carried to BENCH as a per-board release check.
- C104 merged into the X5R C1210C226K3PACTU group with C29/C42. No analysis credits X7R, and the X7R line was out of stock at DigiKey.
- New defect found by the fab readback and fixed: the U22 pin-3 GND via was 0.17 mm from the pad edge (inside the 0.15 mm drill-to-mask keep-off). It was moved to y = 133.90 mm, giving 0.236 mm to CLK_DRV and 0.17 mm drill-to-mask clearance.
- Superseded baseline saved as superseded-A0.8-7114dcc5.zip (do not fabricate: U18 pinout defect). RC1 PCB SHA-256 1c4f9fe6a966bc9462174d05eb4b55768663a7850830e95adb25e9cd0df8f0a7.
- Fresh-copy verification: ERC 0/0, fresh 40/40, netlist 309/309, padmap 175/175, DRC as saved and refilled 0/0/0/0/0, BOM 7/7. In the stage: routing 41/41, placement 30/30, mech 32/32, JLC 17/17, fab 10/10 including via-mask, candidate 4/4, contact faults ≤0.221 V. A0.7: 147 files match apart from the known .kicad_prl.
- Live supplier pages are blocked by anti-bot pages (Antigravity Gemini Neon run, evidence/live-check-2026-12-13.md under procurement a0.8-release). The workbook uses dated indexed snapshots.
- Remaining work: docs (README, VERIFICATION, BENCH, BUYING_DELTA, sign-off) and the DigiKey/Mouser change workbook against the newest exports (DigiKey Downloads/2026-12-12T090640.xlsx, Mouser export 12-Dec-26 03:40:58).

## Documents and cart workbook, 2026-12-13 (Claude Opus 5.5)

- Cart-change workbook written: docs/procurement/a0.8-release/A0.8_RC1_cart_changes.xlsx (Summary, DigiKey BG Changes 35 rows, Mouser BG Changes 3 rows, Coverage check). Baselines: DigiKey Downloads export 2026-12-12T090640 (copied to baseline/), Mouser export 12-Dec-26 03:40:58. Coverage: every fitted RC1 code covered except the jacks (Alibaba) and the owned SW1 header. Net +€10.52 DigiKey, +€10.49 Mouser before VAT, cross-checked in Python (no LibreOffice for recalculation; Excel recalculates on open). Generator kept outside the repo in the session scratchpad.
- Updated to RC1: hardware-a0.8 README, VERIFICATION, BENCH (start-up screen, dip matrix and pass criteria), BUYING_DELTA and buying-delta-a08.csv; docs/A0_8_ARCHITECTURE.md (RC1 section); CONTEXT, DECISIONS, STATUS; SIGNOFF.md with verdicts and punch list.
- Final independent review of the RC1 guard and clock paths delegated to Claude Sonnet 5.5 (Claude Team); report path independent-review-rc1-guards.md.
- Independent RC1 guard/clock review returned no blocker and no major (independent-review-rc1-guards.md). Dispositions in SIGNOFF.md: M-1 handled by a PG-release-level record in the BENCH start-up screen, M-2 already a fixture gate, M-3 no change (TPS3702 R_PU 2.2 kΩ–10 MΩ). Unverified datasheets (ADG4612, Nexperia 74LVC541A-Q100, SiT8008 decode) carried as G-10. Run complete; remaining gates need hardware, vendor or fabricator evidence.
