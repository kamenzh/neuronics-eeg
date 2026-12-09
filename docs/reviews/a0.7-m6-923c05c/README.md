# M6 Independent Reviews of A0.7 (`923c05cf8d879333c5e0322730ce8f4558ea761b`)

Three independent read-only reviews inspected the M5 gate commit `923c05cf8d879333c5e0322730ce8f4558ea761b`
on branch `a0.7/stackable-ads1299-6`:

| Review | Scope | Provider / model | Task ID | File |
| --- | --- | --- | --- | --- |
| (E) | Electrical | GitHub Copilot `acpRegistry_github_copilot` / `auto` | `node:delegated-task:command%3Amcp%3A0afb9520-de17-403b-9e8a-eacff6b5eeaf%3Adelegate-task%3A7b0f9fb5-695b-4b05-8563-779d8fa0230c` | [review-e-electrical-copilot.md](review-e-electrical-copilot.md) |
| (E2) | Electrical second opinion (other model family) | Codex `codex` / `gpt-6.1-terra` (`reasoningEffort: high`) | `node:delegated-task:command%3Amcp%3A0afb9520-de17-403b-9e8a-eacff6b5eeaf%3Adelegate-task%3A610e37ea-9ee9-4d30-b30c-9427b7b9eeaf` | [review-e2-electrical-codex.md](review-e2-electrical-codex.md) |
| (L) | Layout, mechanics & fabrication | GitHub Copilot `acpRegistry_github_copilot` / `auto` | `node:delegated-task:command%3Amcp%3A0afb9520-de17-403b-9e8a-eacff6b5eeaf%3Adelegate-task%3Ab90a72c8-0959-48bf-95fa-e4da2e3be50e` | [review-l-layout-copilot.md](review-l-layout-copilot.md) |

All three reports are stored verbatim in this folder. No copper, DRC, or Excellon drill defects were found.

## Dispositions

Every finding from `(E)`, `(E2)`, `(L)` and lead finding `LD-10` has exactly one disposition below.

### Review (E) — Electrical (GitHub Copilot)

| ID | Sev. | Disposition | Action / Evidence |
| --- | --- | --- | --- |
| E-01 | blocker | **fixed** | Created `hardware-a0.7/interface-a07.json` (J11 14 pins, J18 24 pins, J19 12 pins, slot straps, GPIO49 safety transition, C-11 interlock, startup/recovery and protocol v3 rules) and `hardware-a0.7/tools/check_interface_a07.py` (76/76 netlist pin-for-pin assertions), registered in `run_checks_a07.py` and proven by mutations `interface-j11-pin14-wrong` and `interface-gpio49-rule-missing`. |
| E-02 | major | **fixed** (`C-12`) | Changed `D19` (BAT54, AVDD anode → VBAT cathode, TI TPS7A24 §8.1.4 Fig. 8-1 reverse-current clamp) from `DNP` to **fitted on every module (`ALL`)** in `parts-a07.json`, `design-a07.json`, schematic, BOMs, PCB, and architecture §§8.5, 10, 16. Zero copper change; normal reverse leakage ≤ 2 µA into a 38 mA node; unpowered injection (≤ 0.213 V) stays below conduction. P-03 confirms both D17 and D19 fitted. |
| E-03 | major | **fixed** (contract + P-06 gate) | J11 is constrained to 14 pins (A0.6 harness), so no per-expansion DRDY wire exists. Strengthened §4.5, §11, `interface-a07.json`, and P-06: distinguish railed saturation (`±0x7FFFFF`/`0x800000`) from unsaturated 18-byte exact repeats (active ADS1299-6 internal noise is ~1 µV_pp / tens of LSBs at gain 24), require bring-up internal 1 Hz test-signal liveness verification, check `MARK` agreement and `GPIO2 = 1` every frame, and require P-06 three-board DRDY skew qualification before multi-module use. |
| E-04 | major | **fixed** | Qualified every REF-matching and CMRR claim in architecture §6.3, §6.4, routing record, and handoff as a `[calc]` model estimate valid inside the OPA376 specified CMRR range (`VCM < V+ − 1.3 V = 3.7 V`), explicitly conditional on P-02 (N = 1, 2, 3 CM rejection) and P-07 (0.3–4.7 V common-mode sweep with bias off and on, noise, and stability), with `OPA388IDBVR` as the drop-in alternate. |
| E-05 | minor | **fixed** (`C-11` + calc) | Under `C-11`, `Y1_OE` is driven directly by `U10.RESET_N` with no Schottky drop (`VOL ≤ 0.40 V` over −40..125 °C vs `0.97 V` VIL = +0.57 V margin). On `STACK_PG` (`U10.MR_N`), actual sink current through `R92 (10 kΩ) || U10 R_MR (70 kΩ min)` is ≤ 0.39 mA (< 1 mA), giving ≤ 0.57 V at 25 °C and ≤ 0.70 V at −40 °C (−2 mV/°C) vs `0.97 V` VIL (+0.27 V cold margin), now explicitly computed and asserted in `stack_calcs_a07.py` and `check_calcs_a07.py`. |

### Review (E2) — Electrical Second Opinion (Codex `gpt-6.1-terra`)

| ID | Sev. | Disposition | Action / Evidence |
| --- | --- | --- | --- |
| E2-01 | major | **fixed** (`C-11`) | Wired `STACK_PG` into **`U10.MR_N` (pin 3)** and drove `Y1.OE` directly from **`U10.RESET_N` (pin 1)** on base-only net `Y1_OE` with base-only `R101` 10 kΩ pull-up. Any local `U9` AVDD fault (even a 1 ns `MR_N` pulse, `t_pd = 150 ns` typ) now triggers `U10`'s guaranteed **12–28 ms** reset delay (`CT` open, −40..125 °C [DS SBVS050N §6.6]) — ≥ 3 full frames at 250 SPS — guaranteeing a DRDY timeout. Added explicit discarded-frame, reset, re-init, and MVDD-check recovery rules in §11 and `interface-a07.json`, plus brief AVDD-glitch tests (20 µs, 50 µs, 200 µs, 2 ms across conversion phases) in P-05. |
| E2-02 | major | **fixed** | Updated architecture §11 steps 2–3 and `interface-a07.json`: firmware no longer expects DRDY while `START` is low (ADS1299 §9.4.1). Clock availability is detected via SPI `ID` (`0x1D`) + `GPIO` readback; the synchronous `RESET_N` pulse is anchored to confirmed clock availability + `tPOR` (`≥ 150 ms` covering `2^18 tCLK ≈ 128 ms`) and VCAP1 settling; DRDY is expected only after step 8 raises `START` and `tSETTLE` elapses. |
| E2-03 | major | **fixed** (primary-source scope + bench gate) | Retracted the overbroad claim that all digital inputs stay low until AVDD settles. Documented in §§4.2, 5, and `interface-a07.json` that fitted `GPIO3`/`GPIO4` straps (`R83`/`R84` 1 kΩ to DVDD against 10 kΩ to DGND) and `MARK` (`GPIO1` when J17 is open) rise monotonically with `DVDD` (always `≤ DVDD`, inside TI SBAS499C §7.1/§7.3 digital-input bounds, current-limited to ≤ 3.3 mA < 10 mA abs max) as an explicit deviation from a literal reading of §11.1 Fig. 76; verified on slow ramps (P-05) and DVDD-present / AVDD-delayed-or-absent (P-09). |
| E2-04 | major | **fixed** | Qualified every `< 0.25 V` contact-injection citation in architecture §8.4, `check_contact_faults_a07.py` context, and handoff with the exact included DC model (`{one series resistor shorted, one bleed open}`, positive DC, supplies off, ideal clamps) and exclusions (both series resistors shorted on one path, both bleeds open, negative/transient/common-ground faults, and the separate live-AVDD R97-short ~2.1 V / 0.68 mA/pin case), carrying all excluded classes to the pending whole-system fault review. |
| E2-05 | major | **fixed** | Restricted the `R72` internal-clock fallback (Y1/R70 removed) explicitly to **bench-only debug** in architecture §5, `interface-a07.json`, `Polarity-notes.txt`, and handoff, stating clearly that it bypasses the `U10`/`STACK_PG` hardware interlock and must never be used for battery or fault-monitored acquisition. |
| E2-06 | minor | **fixed** | Updated stale C-08 VBAT figures at architecture lines 563 (`5.19–5.42 V` → `5.43–5.67 V` trip, `≤ 5.84 V` release) and 848 (`6.14–6.37 V` → `6.38–6.62 V` pack) to match accepted C-10 (`R99 = 127 kΩ`). |

### Review (L) — Layout, Mechanics & Fabrication (GitHub Copilot)

| ID | Sev. | Disposition | Action / Evidence |
| --- | --- | --- | --- |
| F-01 | blocker | **fixed** | Added top-level `fabrication_verdict: "NO-GO"` and `open_release_gates: ["V-07"]` to `manifest.json`, `interface-a07.json`, `checks-a07.json`, and `run_checks_a07.py` summary output, added `--release` mode to `run_checks_a07.py` (exits non-zero while V-07 is open), and asserted the `NO-GO` gate in `check_fab_a07.py` (proven by mutation `fab-v07-verdict-go`). |
| F-02 | major | **fixed** | Added In1.Cu continuity check to `check_routing_a07.py` Check 14: enforces one continuous main GND sheet (≥ 99 % of filled area; currently 6934.3/6953.6 mm² = 99.72 %), 0 floating minor islands (the 8 inter-pin squares inside J18/J19 each touch 2–4 GND PTH pads), and continuous copper across U1, the J18 bus corridor, J19, and J11, proven by mutation `copper-in1-split`. Qualified `A0_7_ROUTING.md` to distinguish CAD continuity from bench return-current validation. |
| F-03 | major | **fixed** | Upgraded `check_fab_a07.py` to assert the complete PTH/NPTH drill-tool diameter & count table (`0.30:243, 1.00:4, 1.02:36, 1.10:16, 2.10:8`, NPTH `3.20:4`), all 16 plated-slot dimensions (`4.20 × 2.10 mm`), and a fresh temporary `kicad-cli` Gerber + Excellon export comparison against all 12 archived CAM files (ignoring only timestamp headers), proven by mutations `fab-slot-mismatch` and `fab-cam-pcb-drift`. |
| F-04 | minor | **fixed** | Tightened `check_cam_via_mask_a07.py` from `0.28 mm` (`int`) to the full conservative `0.30 mm` radius (`math.ceil(0.30 / 25.4 * DPI)` pixels = 0.15 mm drill radius + full 0.15 mm clearance). Passes with 0 hits over all 243 vias (`via-pad` min gap 0.747 mm). |
| F-05 | major | **fixed** | Added the explicit `V-08 STOP CONDITION` and spare-board ESQ hand-solder coupon acceptance criteria (alloy, iron temperature/dwell, zero insulator deformation, gauge tail alignment, retention, continuity after 5 mate/unmate cycles) to both `Polarity-notes.txt` and `Assembly-top.pdf` inside `Neuronic-A0.7-hand-assembly.zip`, asserted in `check_fab_a07.py` and proven by mutation `fab-v08-note-missing`. |
| F-06 | minor | **fixed** | Refreshed `docs/A0_7_ROUTING.md` directly from current `validation/routing-a07.json` (1351 tracks, 243 vias, 2 `REF_BUF` vias, In1/In2 areas 6953.6 / 6425.8 mm², EEG stray 3.56–4.51 pF, C9+C15 / C15 17.5 pF explicitly marked `[calc]` model estimate). |

### Lead finding (`LD-10`)

| ID | Sev. | Disposition | Action / Evidence |
| --- | --- | --- | --- |
| LD-10 | major | **fixed** | `Polarity-notes.txt` in `export_fab_a07.py` had described `D17` as base-only `AVDD -> VBAT_DIODE` (confusing it with `D19`) and had stale `D15`/`F1` notes. Corrected all diode and fuse descriptions from the netlist (`D15` DVDD→MARK_PU base, `D17` VREFP→AVDD all, `D18` STACK_PG→PG_LOCAL all, `D19` AVDD→VBAT all, `F1` `MF-MSMF020/33X-2`) and asserted `D17`/`D19` text in `check_fab_a07.py`. |
