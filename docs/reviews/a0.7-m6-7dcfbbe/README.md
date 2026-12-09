# M6 Focused Re-Reviews of A0.7 (`7dcfbbe00c79a953cd97bbf8e661721425a9f4f1`)

Three independent read-only focused re-reviews inspected the M6 fixes commit `7dcfbbe00c79a953cd97bbf8e661721425a9f4f1`
on branch `a0.7/stackable-ads1299-6`:

| Review | Scope | Provider / model | Task ID | File |
| --- | --- | --- | --- | --- |
| (E-R2) | Electrical fixes | GitHub Copilot `acpRegistry_github_copilot` / `auto` | `node:delegated-task:command%3Amcp%3A2d1a163c-b6ab-4e72-a802-ec23c9276cd8%3Adelegate-task%3Aa07-m6-r2-e-7dcfbbe` | [review-e-r2-electrical-copilot.md](review-e-r2-electrical-copilot.md) |
| (E2-R2) | Electrical fixes second opinion | Codex `codex` / `gpt-6.1-terra` (`reasoningEffort: high`) | `node:delegated-task:command%3Amcp%3A2d1a163c-b6ab-4e72-a802-ec23c9276cd8%3Adelegate-task%3Aa07-m6-r2-e2-7dcfbbe` | [review-e2-r2-electrical-codex.md](review-e2-r2-electrical-codex.md) |
| (L-R2) | Layout, mechanics & fab fixes | GitHub Copilot `acpRegistry_github_copilot` / `auto` | `node:delegated-task:command%3Amcp%3A2d1a163c-b6ab-4e72-a802-ec23c9276cd8%3Adelegate-task%3Aa07-m6-r2-l-7dcfbbe` | [review-l-r2-layout-copilot.md](review-l-r2-layout-copilot.md) |

## Dispositions

| ID | Reviewer | Sev. | Disposition | Action / Evidence |
| --- | --- | --- | --- | --- |
| R-01 / E2-R2-04 / L-R2-01 | E-R2, E2-R2, L-R2 | Major | **fixed** | Removed stale `"D19 DNP"` silkscreen text from `neuronic_a07.kicad_pcb`, `design-a07.json`, and `place_a07.py`; updated `derive_data_a07.py` and schematic notes on `neuronic_a07.kicad_sch`, `power.kicad_sch`, and `stack.kicad_sch` to match `C-11`/`C-12`; added a regression check to `check_silk_a07.py` forbidding any `REF DNP` silkscreen legend on a fitted part; regenerated schematics and re-exported the fabrication package (0 copper changes). |
| L-R2-02 | L-R2 | Major | **fixed** | The previous mutation run had exited on the 7th mutation before writing `mutations-a07.json`, leaving 6 M6 mutations unrecorded. Re-ran and recorded all 7 M6 mutations (`copper-in1-split`, `fab-v07-verdict-go`, `fab-slot-mismatch`, `fab-cam-pcb-drift`, `fab-v08-note-missing`, `interface-j11-pin14-wrong`, `interface-gpio49-rule-missing`) into `validation/mutations-a07.json` and `validation/checks-a07.json`. |
| E2-R2-01 | E2-R2 | Major | **fixed** | Qualified `C-11` timing in architecture §§5, 11, 16, `interface-a07.json`, and `stack_calcs_a07.py`: `U10 t_d = 12–28 ms` (once `MR_N` recognizes a low pulse) is datasheet min/max, whereas `TPS3702` 19/35 µs and `TPS3808` 1 ns `t_w(MR)` / 150 ns `t_pd(MR)` are typical/nominal; sub-20 µs glitches and temperature corners are tested in P-05, and recovery discards the affected frame whenever detected. |
| E2-R2-03 | E2-R2 | Major | **fixed** | Removed the preliminary `RESET_N` pulse from architecture §11 step 2 and `interface-a07.json`; clock detection is now strictly read-only SPI (`SDATAC` + `RREG ID`), and VCAP1 + `tPOR` settling (`3 s` provisional margin per SBAS499C Fig. 25 until bench §3.6 measures actual `VCAP1 > 1.1 V` time and sets `max(2 × worst, 150 ms)`) is anchored after confirmed clock/rails before the single compliant synchronous `RESET_N` pulse. |
| E2-R2-02 | E2-R2 | Major | **accepted** (documented trade-off + bench gates) | Fitted `R83`/`R84` slot straps (1 kΩ to DVDD / 10 kΩ to DGND) and open-J17 `MARK` track `DVDD` during ramp, staying `≤ DVDD` (inside TI SBAS499C §7.1/§7.3 digital-input bounds, ≤ 3.3 mA) and matching TI E2E / ADS1299EEG-FE (SLAU443) pull-up practice, while deviating from a literal reading of §11.1 Fig. 76 when `DVDD` precedes `AVDD`. Carried explicitly as a documented bench-prototype trade-off verified in P-05 and P-09 (and requiring gating or TI sign-off before production). |
| R-02 | E-R2 | Minor | **fixed** | Added unpowered D19 (`AVDD → VBAT`) microamp back-feed scope note to architecture §8.5 and carried grounded/floating VBAT back-feed measurement to bench P-03/P-09 and the pending whole-system fault review. |
| R-03 | E-R2 | Minor | **fixed** | Labeled the −40 °C `STACK_PG` (`U10.MR_N`) 0.27 V cold margin in `stack_calcs_a07.py`, architecture §5, and `interface-a07.json` explicitly as an assumed −2 mV/°C estimate (not a datasheet cold max), verified in P-05. |
