# Neuronic A0.7 — Pre-Order Adversarial Hardware Review (Master Prompt)

> **Purpose:** Independent, zero-trust, pre-order sign-off review of **Neuronic A0.7** (stackable 6/12/18-channel `ADS1299-6` EEG module on branch `a0.7/stackable-ads1299-6`).
> **Goal:** Find **every single electrical, schematic, footprint, layout, Gerber/drill, mechanical, BOM/variant, assembly, firmware-interface, or ordering flaw** that could cause this PCB to fail, underperform, be unbuildable, or require a respin when ordered from JLCPCB and hand-soldered.
>
> **How to use:** Open a new Claude thread in T3 Code on branch `a0.7/stackable-ads1299-6` (ideally in a fresh worktree or pointing at `C:/Users/MSI/.t3/worktrees/neuronics-eeg/a07-stack-ads1299-6`), and send the short launch prompt provided alongside this file (or paste everything below the horizontal rule).

---

## 0. Role, Mission & Zero-Trust Mandate

You are the **Principal Hardware & Manufacturing Review Lead** performing an independent, adversarial **Pre-Order Design Sign-Off (DFM / DFA / Electrical / Mechanical / System Audit)** of **Neuronic A0.7** before real money is spent ordering PCBs and components.

**Your mandate is simple:** assume this PCB **will NOT work** when ordered, soldered, powered on, stacked (1, 2, or 3 boards), and connected to the **Waveshare ESP32-P4-WIFI6-DB** — until you prove otherwise from **primary evidence**.

### Non-Negotiable Rules of Evidence
1. **Never trust self-authored checks or summaries.** Existing scripts in `hardware-a0.7/tools/`, reports in `hardware-a0.7/validation/`, and prose in `docs/A0_7_STACK_ARCHITECTURE.md` / `docs/A0_7_ROUTING.md` were written by the design run itself. They can share the exact same blind spots, wrong datasheet interpretations, or generator bugs.
2. **Audit bottom-up from the orderable artifacts.** Verify against:
   - the actual Gerber and Excellon drill files inside `hardware-a0.7/fabrication/A0.7/Neuronic-A0.7-bare-board-review.zip`;
   - the actual routed PCB (`hardware-a0.7/kicad/neuronic_a07.kicad_pcb`) and footprints (`hardware-a0.7/kicad/Neuronic.pretty/*.kicad_mod`, `hardware-a0.7/footprints/*.kicad_mod`);
   - the actual generated schematics (`hardware-a0.7/kicad/*.kicad_sch`);
   - the actual variant BOMs, placement CSVs, assembly PDF, and polarity notes inside `hardware-a0.7/bom/` and `hardware-a0.7/fabrication/A0.7/Neuronic-A0.7-hand-assembly.zip`;
   - **freshly checked primary manufacturer datasheets and mechanical drawings** (TI, SiTime, Samtec, Amphenol/P1, JST, Bourns, KEMET, Vishay, Nexperia, Würth, Espressif, Waveshare).
3. **Label evidence rigor explicitly:** distinguish `[CAD-verified]`, `[Gerber-verified]`, `[DS-verified]` (with exact document ID, revision, section/table/page), `[calculated]`, `[assumed]`, and `[unverified/bench-only]`.
4. **Do NOT stop at already-known gates.** Open gates `V-07` (plug-grip caliper check), `V-08` (Samtec ESQ hand-solder coupon), `V-09` (J11 harness keying), and `V-10` (non-drawing component heights / standoff MPN) are already known. Re-assess their real severity, but focus your hunting power on **everything nobody has caught yet**.

---

## 1. Strict Safety, Lock & Read-Only Boundaries

This is a **READ-ONLY AUDIT**. You must preserve all existing repository state and avoid interfering with any active A0.7 design run.

1. **Inspect state first:** run `git status --short --branch` and `git rev-parse HEAD` in the target repo/worktree. Record the exact commit SHA being reviewed.
2. **Never edit design or tracked files:**
   - Do **NOT** modify `hardware-a0.7/*`, `hardware/*`, `hardware-a0.6/*`, `docs/A0_7_RUN_PLAN.md`, `docs/A0_7_STACK_ARCHITECTURE.md`, `firmware/`, `software/`, or any tracked file.
   - Do **NOT** run `hardware-a0.7/tools/run_checks_a07.py` or other A0.7 validation scripts **in place** — they rewrite tracked files under `hardware-a0.7/validation/`.
   - If you run KiCad CLI (`C:/Program Files/KiCad/10.0/bin/kicad-cli.exe`), KiCad Python (`C:/Program Files/KiCad/10.0/bin/python.exe` with `pcbnew`), Gerbonara, or custom Python inspection scripts, write all temporary outputs to a scratch folder (e.g., system temp) or use a disposable `git worktree add --detach` copy and remove it when finished.
3. **Only allowed repository write (optional, at the end):** saving the review deliverables under `docs/reviews/a0.7-preorder-<short-sha>/` (which matches the allowed `docs/reviews/a0.7-*` preservation scope). Do **NOT** commit or push unless Kamen explicitly asks you to in chat.
4. **Always forbidden:** merging into `main`, force-pushing, uploading to JLCPCB/PCBWay, creating carts/orders, flashing hardware, or connecting electrodes to a person.
5. **Respect `docs/A0_7_RUN_PLAN.md` lock:** do not take over or alter the run lock. If the worktree has uncommitted M6/M7 files, review the committed `HEAD` cleanly (note any uncommitted diff separately without modifying it).

---

## 2. Multi-Agent Orchestration Strategy (Third-Party Subagents)

Kamen specifically prefers spawning third-party **AntiGravity Claude** and **GitHub Copilot** subagents via T3 Code orchestration (`delegate_task`), rather than relying on a single monologue.

### Step 1 — Discover Capabilities Once
Call `orchestrator_capabilities` **once** at the start of the thread to confirm exact provider IDs, models, and option values. Expected targets in this environment:
- **AntiGravity Claude:** `providerInstanceId: "antigravity"`, models `"claude-opus-5-5"` (primary deep-review) and `"claude-sonnet-5-5"` (secondary), with `options: { thought_level: "high" }`.
- **GitHub Copilot:** `providerInstanceId: "acpRegistry_github_copilot"`, model `"auto"`, with `options: { mode: "https://agentclientprotocol.com/protocol/session-modes#agent", allow_all: "auto" }`.

> If either provider or model is unavailable or errors out, **say so explicitly** — never silently switch providers or fall back to local shortcuts without telling Kamen.

### Step 2 — Launch 6 Parallel, Independent, Adversarial Subagent Tracks
Launch all 6 read-only delegates in parallel via `delegate_task` (async). Follow each delegate's `next` instructions; do **not** poll in loops.

**Anti-Groupthink Rules for Subagent Briefs:**
- Give each subagent the exact commit SHA, exact file paths to inspect, and its domain adversarial checklist below.
- Do **NOT** feed subagents the M1–M6 review dispositions or tell them "previous reviewers already checked X and said it was fine." Let them independently discover whether a previous fix introduced a new bug or left a hole open.
- Instruct every subagent: **read-only only** (no edits to tracked files, no running scripts that write into `hardware-a0.7/validation/`), **no spawning sub-subagents**, and **report exact file/pad/coordinate/datasheet evidence for every finding**.

| Track | Scope | Target Provider & Model |
| --- | --- | --- |
| **T1** | Analog Front-End, ADS1299-6 64-Pin Audit, Buffered REF & Shared BIAS Physics | **AntiGravity** / `claude-opus-5-5` (`thought_level: "high"`) |
| **T2** | Power Tree, Startup Sequencing, Supervisors (`U9`/`U10`/`U12`), `STACK_PG` Interlock & Faults | **GitHub Copilot** / `auto` (`mode: agent`, `allow_all: auto`) |
| **T3** | Digital SPI Cascading, `Y1` Clocking, `J11` ↔ `ESP32-P4-WIFI6-DB` Host Interface & Sync | **AntiGravity** / `claude-opus-5-5` (`thought_level: "high"`) |
| **T4** | PCB Copper, Footprints, Pin-1/Polarity Orientation, Signal/Power Integrity & Thermal Soldering | **GitHub Copilot** / `auto` (`mode: agent`, `allow_all: auto`) |
| **T5** | Fabrication ZIP (Raw Gerbers, Excellon Drills, Plated Slots, Mask Webs), JLCPCB DFM & 3D Stack Mechanics | **AntiGravity** / `claude-sonnet-5-5` (`thought_level: "high"`) |
| **T6** | Variant BOMs (Slot 1/2/3), MPN/Package/Derating Audit, Assembly PDF/POS & Ordering Traps | **GitHub Copilot** / `auto` (`mode: agent`, `allow_all: auto`) |

---

## 3. Domain Adversarial Checklists (What Each Track MUST Hunt For)

Include the full track checklist below in each corresponding subagent's brief. Every subagent must explicitly check every bullet and report both **findings** and **items checked & confirmed clean** (with proof), plus **items that could not be verified**.

### Track T1 — Analog Front-End, ADS1299-6 Pin-by-Pin, Buffered REF & Shared BIAS
1. **Independent 64-pin ADS1299-6 audit (`U1`, `ADS1299-6PAG`, TI SBAS499C):**
   - Extract pad-to-net connections directly from `hardware-a0.7/kicad/neuronic_a07.kicad_pcb` and `*.kicad_sch` (do not just read `design-a07.json`).
   - Verify EVERY pin 1–64 against SBAS499C pinout for the **6-channel** (`-6`) variant specifically:
     - `IN7P`/`IN7N`/`IN8P`/`IN8N` (pins 1–4): confirm TI's required tie (`AVDD` vs `AVSS`) for ADS1299-6.
     - `VCAP1`, `VCAP2`, `VCAP3`, `VCAP4`: confirm exact required capacitor values, ESR limits, and **pin voltages** on single-supply `AVDD = 5 V, AVSS = 0 V` (especially `VCAP3 = AVDD + 1.9 V ≈ 6.9 V` and `VCAP1` 100 µF tantalum polarity & surge/startup time).
     - `VREFP` / `VREFN`: decoupling, noise, internal 4.5 V reference configuration, and `D17` (`BAT54` `VREFP → AVDD`) **reverse leakage current** across temperature (25 °C / 50 °C / 85 °C) vs ADS1299 internal VREF output impedance/drive capability (could Schottky leakage corrupt VREFP accuracy or add 1/f noise?).
     - `AVDD`, `AVSS`, `AVDD1`, `DGND`, `DVDD`, `CLKSEL`, `DAISY_IN`, `START`, `RESET_N`, `PWDN_N`, `CS_N`, `SCLK`, `DIN`, `DOUT`, `DRDY_N`, `GPIO1–4`, `RESV1`.
2. **Channel input chains (`J1–J6` → 2×100 kΩ 0.1 % → `BAV199` → 470 pF C0G → `IN1P–IN6P`):**
   - Check differential & common-mode corner frequencies, thermal noise, BAV199 clamp orientation (anode/cathode to AVDD/GND — verify pin 1/2/3!), diode leakage & junction capacitance matching, and input protection during unpowered or fault states.
3. **Buffered Reference (`J9` → 2×100 kΩ → `BAV199` → `C9`/`C15` → `U11` `OPA376` → `R96` 100 Ω → `J19.3` `REF_BUF` → per-module `R97` 10 kΩ + `C90` 470 pF → `REF_MOD` → 6× `INxN`):**
   - **Op-amp stability & phase margin:** Check `OPA376` (SBOS406G) open-loop output impedance and capacitive load stability driving `R96` (100 Ω) into 1, 2, or 3 boards (`J19` trace/connector capacitance + `TP7` + 1–3× `R97`/`C90` branches). Can `U11` oscillate or peak in-band?
   - **Common-mode & output headroom:** On single-supply 5 V `AVDD`, what is `U11` input common-mode range and output swing? What happens when `REF` electrode is disconnected or floating — is there a DC bias return path, or does `U11` saturate to a rail?
   - **CMRR balance (`C9` + `C15`):** Recompute whether `430 pF + 15 pF` matches the actual channel impedance + OPA376 input capacitance + routed stray capacitance, and verify the bypass path if `U11` needs to be bypassed on the bench.
   - **Noise & crosstalk:** Check `REF_BUF` / `REF_MOD` noise contribution and coupling across `J19` between boards.
4. **Shared BIAS drive (`J10`, `R20` 1 MΩ ∥ `C10` 1.5 nF, `R21`/`R22` 499 kΩ, `R58` DNP → `J19.11` `BIASINV_OPT`, `BIASIN` tied to GND):**
   - Check BIAS loop stability, drive capability, current limiting, and behavior when base BIAS is active while expansion boards' BIAS amps are powered down (`CONFIG3 = 0xE8`), plus whether `R58` DNP / `BIASINV_OPT` leaves any floating high-Z antenna node on `U1`.
5. **Injection / fault current into AVDD:**
   - Independently re-verify worst-case single-fault and double-fault electrode clamp injection into `AVDD_5V` against `R50`/`R52` (2×499 Ω) bleeds and `U2` LDO inability to sink current.

### Track T2 — Power Tree, Startup Sequencing, Supervisors & Interlock
1. **End-to-end power path & thermal/current budget (1, 2, and 3 modules):**
   - Trace `J12` → `F1` (`MF-MSMF020/33X-2`) → `D10` (`SS14`) → `SW1` → `VBAT` (`J18.1–2`) → per-board `U2` (`TPS7A2450DBVR`) + `R50`/`R52` bleeds, and base `U3` (`TPS7A2433DBVR`) + `R51` → `DVDD_3V3` (`J18.5–6`).
   - Recompute **exact worst-case steady-state AND inrush current** for 1, 2, and 3 boards:
     - Does `F1` (`I_hold = 0.20 A` at 23 °C) stay safely below derated hold current at 40–50 °C ambient? Check `F1` cold/post-trip resistance drop (`I × R_max`)!
     - Does **turn-on inrush** charging 3 boards' bulk caps + 3× `100 µF` `VCAP1` trip `F1` or collapse `VBAT` / `DVDD`?
     - Check `U2` (`TPS7A2450`) and `U3` (`TPS7A2433`) **worst-case dropout voltage** at maximum load + minimum `VBAT` right above `U12`'s trip threshold (accounting for `F1` + `D10` + `J18` contact drops!).
     - Check `U3` (`TPS7A2433DBVR`, SOT-23-5) **power dissipation and junction temperature** at maximum `VBAT` (e.g., fresh 2S Li-ion 8.4 V or 9 V battery) feeding 3 boards' `DVDD` + `U4/U5/U7` + `Y1` + `U8` + `U9×3` + `U10` + `U12` + all pull-ups/bleeds.
     - Check LDO stability: `TPS7A24` input/output capacitor min/max capacitance and ESR requirements (especially `U3` seeing combined `DVDD` decoupling across 3 stacked boards!).
2. **`STACK_PG` / `Y1_OE` Supervisor Interlock — Hunt for Boot Deadlocks & Logic-Level Failures:**
   - Trace every net and component in the interlock:
     - Per-module `U9` (`TPS3702CX50DDCR`, `SET = DVDD`, `UV` & `OV` open-drain → `PG_LOCAL` → `U1.GPIO2` and `D18` `BAT54` → `STACK_PG`);
     - Base `U12` (`TPS3808G01DBVR` with `R99` 127 kΩ / `R100` 10 kΩ on `VBAT` → `STACK_PG`);
     - Base `R92` pull-up on `STACK_PG`;
     - Base `U10` (`TPS3808G33DBVR` sensing `DVDD_3V3`, `MR_N = STACK_PG`, `CT` open, `RESET_N = Y1_OE` with `R101` 10 kΩ pull-up → `Y1.1` `OE`).
   - **CRITICAL CHECK — Diode-OR logic level margin:** When an expansion board's `U9` pulls `PG_LOCAL` low through `D18` (`BAT54`), what is the resulting voltage at `STACK_PG` (`U10.MR_N`) across −20 °C to +70 °C (`V_OL(U9)` + `V_F(BAT54)` at the pull-up current of `R92`)? Compare directly against `TPS3808` datasheet `V_IL(max)` for `MR_N` (typically `0.3 × VDD` or fixed limit — verify from SBVS050N!). Does it STILL trigger reliably when `DVDD` is at its minimum tolerance or when cold?
   - **CRITICAL CHECK — Startup deadlock / sneak paths:** Check what happens if `U9` is powered by `DVDD` (`VDD = DVDD_3V3`) while `SENSE = AVDD_5V` (verify `TPS3702` allows `SENSE > VDD` up to 5.5+ V when `VDD = 0 V` or `3.3 V`!), check `U12` `SENSE` absolute max voltage at max `VBAT`, check whether `R92` pull-up value interacts with `U10` internal `MR_N` pull-up (~90 kΩ in TPS3808! Verify!), and check if `U10.MR_N` internal pull-up + `R92` creates a divider or raises `I_D18`!
   - Check `U9` `PG_LOCAL` feeding `U1.GPIO2` when `AVDD` is out of window or during ramp.
3. **Power Sequencing & Back-Powering Audit:**
   - Check every path where `DVDD_3V3` or `HOST_3V3` can power a pin on `U1` (`ADS1299-6`), `U9`, `U10`, `U11`, `U12`, or `U4/U5/U7` before `AVDD_5V` (or `DVDD_3V3`) is up.
   - Specifically evaluate `GPIO3`/`GPIO4` straps (`R83`/`R84` 1 kΩ to `DVDD_3V3`), `MARK` (`GPIO1`), `SPI` lines, and `TXU0304` `VCCA`/`VCCB` partial-power-down (`Ioff`) + `OE` (`IF_EN`) behavior when host is powered and EEG board is OFF (and vice versa).

### Track T3 — Digital SPI Cascading, Clocking, Host Interface (`J11` ↔ `ESP32-P4`) & Sync
1. **Level shifters (`U4`, `U5`, `U7` `TXU0304PWR`) & `J11` 2×7 pinout:**
   - Verify EVERY pin of `U4`, `U5`, `U7` directly from `neuronic_a07.kicad_pcb` / `interface.kicad_sch` against TI SCES935A (especially channel directions: `A1→B1`, `A2→B2`, `A3→B3`, `B4→A4` — verify NO signal is wired backward!).
   - Verify unused inputs on `U7` (`A3`, `B4`) are properly tied (no floating CMOS inputs!).
   - Verify `OE` (`IF_EN`), `VCCA` (`HOST_3V3`), `VCCB` (`DVDD_3V3`), decoupling caps on both `VCCA` and `VCCB`.
2. **CRITICAL CHECK — Chip-Select Pull-Down vs Pull-Up Divider & Default States:**
   - Trace the exact resistor network on `ADS_CS1_N`, `ADS_CS2_N`, `ADS_CS3_N` when `IF_EN = 0` (`TXU0304` B-outputs are High-Z!):
     - Base B-side pull-downs: `R30` / `R130` / `R89` (2.7 kΩ to GND!)
     - Local ADC pull-up on each board: `R86` (47 kΩ to `DVDD_3V3`) via `R80`/`R81`/`R82` (0 Ω)
     - **STOP AND CALCULATE:** When `IF_EN = 0`, `R30` (2.7 kΩ to GND) pulls `ADS_CS1_N` to **~0.18 V (LOGIC LOW = SELECTED!)**, and similarly for CS2 and CS3! Does that assert `CS_N` LOW on ALL 3 ADCs simultaneously while `IF_EN = 0`, or is `PWDN_N`/`RESET_N` also pulled low (`R31`/`R32` 10 kΩ) so the ADCs are held in power-down/reset? What happens the instant `IF_EN` rises or if `RESET_N`/`PWDN_N` glitch or during host boot? Check `A`-side pull-ups (`R56`/`R57` 100 kΩ, `R90` 10 kΩ) vs host GPIO defaults!
3. **SPI Bus Signal Integrity & Cascaded Timing (1–3 Boards):**
   - Trace `SPI_SCLK`, `SPI_MOSI`, `SPI_MISO`, `ADS_CS1..3_N` through `U4`/`U7` → series resistors → `J18` across 3 stacked boards → `U1`.
   - **CRITICAL CHECK — `SPI_MISO` with `R54` (1 kΩ) per board:** Calculate exact rise/fall time (`2.2 × R54 × C_load`) for 1, 2, and 3 boards (include `J18` pins, PCB trace, 3× `U1` DOUT off-capacitance, `U4.B4` input cap). What is the **maximum safe SCLK frequency** with `ADS1299` `t_SCCS`, `t_DIST`, `t_DOHD`, `t_SDO` + `TXU0304` prop delay + `ESP32-P4` SPI setup time? Can it reliably read 3 boards × 21 bytes = 63 bytes within one 250 SPS (4 ms) or 500/1000 SPS frame?
   - Check `U1` `DOUT` high-Z timing when switching from `CS1` to `CS2` to `CS3` (contention window / `R54` current limit).
4. **Shared 2.048 MHz Clock (`Y1` `SiT8008` → `R70` → `ADS_CLK` via `J18.23`):**
   - Check `SiT8008` output drive, `R70` series resistor, `R71` pull-down when `OE` is low, capacitive load of 3 boards + stack stubs, edge monotonic quality (can double-clocking occur on `ADS1299` `CLK` input?), and `CLKSEL` pin strapping (`10 kΩ` to GND = external clock; `R72` DNP).
5. **`ESP32-P4-WIFI6-DB` Compatibility & `J11` Pin 14 (`CS3` vs A0.6 `DRDY2`):**
   - Check EVERY assigned ESP32-P4 GPIO (`20, 21, 22, 23, 28, 29, 30, 31, 32, 33, 49`) against the Espressif ESP32-P4 datasheet and Waveshare `ESP32-P4-WIFI6-DB` schematic: are ANY of them strapping pins, connected to onboard peripherals (Wi-Fi/C6 SDIO, flash, PSRAM, USB, UART, audio, camera, LED, buttons), or unable to act as SPI/GPIO?
   - Verify the `J11` pin 14 direction change (`HOST_ADS_CS3_N` vs A0.6 `DRDY2`) and slot-code detection (`00` / `01` / `10` / `11` on `GPIO4`/`GPIO3` via `R83`/`R84` 1 kΩ vs 10 kΩ pull-downs — check `V_IH` margin: `10/(10+1) × 3.3 V = 3.0 V` vs `ADS1299` `V_IH` min = `0.8 × DVDD = 2.64 V` — confirm!).
   - Verify `MARK` (`J17` → `U8` `SN74LVC1G17` → `R95` → `J18.12` → per-board `1 kΩ` + `100 kΩ` → `U1.GPIO1`): pull-up/pull-down polarity, ESD/protection on `J17`, and voltage divider with 3 boards' 100 kΩ pull-downs in parallel (`33.3 kΩ` vs `R95`!).
   - Verify single-`DRDY` synchronization (only base `U1` DRDY reaches host `J11.7`): analyze startup synchronization, `START` skew, and whether an expansion board can ever get out of phase or miss a reset without the host knowing.

### Track T4 — PCB Layout, Footprints, Pin-1 Orientation, Copper & Hand-Solderability
1. **Footprint-to-Datasheet Mechanical & Pin-1 Audit (EVERY non-0805 part!):**
   - Read the actual `.kicad_mod` files in `hardware-a0.7/kicad/Neuronic.pretty/` and `hardware-a0.7/footprints/` AND verify placement/rotation in `neuronic_a07.kicad_pcb`.
   - Check **exact pin numbering, mirroring (top vs bottom view!), pad sizes, drill sizes, and polarity markings** against manufacturer datasheets for:
     - `U1`: `TQFP-64_10x10mm_P0.5mm` (pin 1 corner, CCW numbering, pad length/width for hand soldering, courtyard).
     - `Y1`: `Oscillator_SiT8008_5032_HandSolder` (**HIGHEST RISK!** Verify bottom-view datasheet vs top-view PCB footprint — a mirrored 4-pin oscillator footprint swaps VDD/GND or OE/OUT and kills the board dead!).
     - `U9`: `TPS3702CX50DDCR` (`SOT-23-6` DDC package — verify pin 1–6 order vs `U10`/`U12` `TPS3808` DBV package!).
     - `U2`, `U3`, `U8`, `U11`: `SOT-23-5` (verify pin 1–5 numbering on every single one — `OPA376DBVR` vs `TPS7A24` vs `SN74LVC1G17`!).
     - `U4`, `U5`, `U7`: `TSSOP-14_4.4x5mm_P0.65mm` (pin 1–14 CCW).
     - `D1–D9` (`BAV199`, SOT-23) and `D17`/`D18`/`D19` (`BAT54` / whatever MPNs are in `parts-a07.json` — verify pin 1, 2, 3 anode/cathode/common mapping in BOTH symbol AND footprint AND datasheet!).
     - `D10` (`SS14` SMA): verify pad 1 = cathode or anode matches schematic & silkscreen!
     - `C` tantalum (`T491B107M006AT`, `CP_EIA-3528-21_Kemet-B`): verify pad 1 = positive (+) matches silkscreen polarity bar and `Polarity-notes.txt`!
     - `J1–J6`, `J9`, `J10` (`P1 36619-50` touch-proof RA jacks): verify signal hole (2.10 mm) and two retention slots (4.20 × 2.10 mm) X/Y coordinates relative to board edge and mating face! Check if the jacks face **outward** cleanly over the edge (not backward!).
     - `J18` (`Samtec ESQ-112-13-G-D`) & `J19` (`Samtec ESQ-106-13-G-D`): verify pin 1/2 row numbering (odd/even vs row-by-row!), 2.54 mm pitch, 1.02 mm finished hole vs Samtec `ESQ-SDT` recommended hole size, and body outline clearance.
     - `J11` (`PinHeader_2x07_P2.54mm_Vertical_KeyShroud`): verify pin 1–14 numbering, pin 2 isolated/keyed, shroud outline clearance to adjacent parts, and notch direction.
     - `J12`, `J17` (`JST_XH_B2B-XH-A`), `SW1`, `F1` (`Fuse_1812`), `H1–H4` (`MountingHole_3.2mm_M3`).
2. **Copper, Return Paths, Analog/Digital Partitioning & Decoupling:**
   - Inspect `F.Cu`, `In1.Cu`, `In2.Cu`, `B.Cu` directly from `neuronic_a07.kicad_pcb` (via KiCad Python script in scratch or visual inspection of `pcb-routed-a07.png` + layer renders).
   - Check `In1.Cu` GND plane integrity: any narrow necks, splits under `SPI`/`ADS_CLK`, or antipad merges around `J18`/`J19` that choke return currents?
   - Check `REF_FILTERED`, `REF_BUF`, `REF_MOD`, and `EEG1–6` for capacitive coupling to digital/clock lines, symmetry, and stray capacitance.
   - Check decoupling capacitor placement distance and via loops for `U1` (`AVDD`, `DVDD`, `VCAP1–4`, `VREFP`), `U2`, `U3`, `U4/U5/U7`, `U11`, `Y1`.
   - Check thermal relief on GND PTH pins (`J18`, `J19`, `J11`, `J12`) connected to `In1.Cu` + `In2.Cu` planes: will a hand soldering iron be able to wet all 36 `ESQ` pins cleanly, or are any pins solid-connected to planes?
   - Check for acid traps, acute angles, unrouted/floating copper islands, silkscreen overlapping exposed pads, or confusing/missing pin-1 / polarity / variant legends.

### Track T5 — Raw Fabrication Gerbers, Drills, JLCPCB DFM & 3D Stack Mechanics
1. **Direct audit of `Neuronic-A0.7-bare-board-review.zip` (NOT just KiCad source!):**
   - Extract the ZIP into a scratch folder and inspect EVERY file (`*.gbr`, `*.drl`, `*.gbrjob`, `Shop-notes.txt`).
   - Verify layer count, filenames, Gerber X2 attributes, coordinate format/units, zero suppression, and exact registration (bounding boxes & hole-to-pad alignment) between all 9 Gerbers and both PTH/NPTH Excellon drill files.
   - **CRITICAL CHECK — Plated oval slots (`J1–J6, J9, J10`):** Inspect the exact Excellon `G85` slot commands in `neuronic_a07-PTH.drl` AND the matching copper pads (`F_Cu`, `B_Cu`, `In1_Cu`, `In2_Cu`) and solder mask openings (`F_Mask`, `B_Mask`). Confirm:
     - slot width ≥ 0.5 mm (2.10 mm × 4.20 mm), proper copper annular ring around the full slot perimeter, mask opens cleanly around the slot, and inner planes clear the slot properly;
     - whether JLCPCB requires any special note or Gerber/drill convention for plated slots in KiCad 10 exports (e.g., G85 inside PTH drill file vs slot layer).
   - **JLCPCB 4-layer capability verification (`JLC04161H-7628`):** Independently check min trace/space, min via drill/pad (0.30/0.60 mm), min PTH annular ring, hole-to-hole clearance, hole-to-copper clearance, solder mask dam/web between `U1` 0.50 mm pitch pads (remember JLCPCB green mask min bridge is 0.10 mm / 4 mil; non-green colors like black/blue/red/white require larger bridges — flag color restriction!), via tenting (confirm vias are actually tented in `F_Mask`/`B_Mask` AND no via drill encroaches on any pad's mask opening!), board outline closed loop (`Edge_Cuts`), copper-to-edge margin.
   - Verify `manifest.json` SHA-256 hashes match the exact committed files and ZIP contents.
2. **3D Stack Mechanics & Tolerance Analysis:**
   - Independently re-verify Samtec `ESQ-112-13-G-D` and `ESQ-106-13-G-D` dimensions from Samtec's drawing (`-13` lead style: body height, tail length below 1.60 mm ±10 % PCB, pin engagement depth at 12.0 mm board-to-board gap with M3 × 12 mm standoffs, solder fillet protrusion under upper PCB).
   - Check 3-board stack height, standoff thread engagement (male-female M3 × 12 mm brass/nylon standoffs + bottom feet), and `H1` 2.0 mm keying offset: prove whether a 180°-rotated or upside-down board is **100 % mechanically prevented** from touching `J18`/`J19` pins before standoffs collide.
   - Check component height collisions between Slot 1 (top) and Slot 2 (middle), and Slot 2 and Slot 3 (bottom) — including tallest fitted parts on expansion boards (`U1`, `T491B`, `C1210`, `P1` jacks, `J18`/`J19`, solder fillets on underside).
   - Re-evaluate `V-07` (adjacent DIN42802 touch-proof plug grip outer diameter at 10.00 mm jack pitch) and `V-08` (hand-soldering 36 through-hole ESQ pins square enough that 2–3 boards mate without binding or stressing solder joints).

### Track T6 — Variant BOMs (Slot 1/2/3), MPN/Package/Derating & Ordering Traps
1. **Line-by-line BOM & MPN audit (`parts-a07.json`, `bom-a07-slot1-base.csv`, `bom-a07-slot2.csv`, `bom-a07-slot3.csv`, `bom-a07-purchasing.csv`):**
   - Verify EVERY MPN is a real, exact, active orderable part number whose **exact physical package** matches the PCB footprint (catch `0603` vs `0805`, `SOT-23-5` vs `SC-70`, `DDC` vs `DBV`, `TSSOP` vs `QFN`, `5032` vs `2520`, lead pitch, tape/cut-tape/tray suffixes).
   - Verify **voltage ratings and DC-bias derating** on EVERY capacitor:
     - `VBAT` caps (must safely handle max battery voltage, e.g., ≥ 16 V or 25 V rated);
     - `AVDD_5V` and `DVDD_3V3` MLCCs (check X7R/X5R DC bias loss at 5 V / 3.3 V);
     - **`VCAP3` capacitor:** on ADS1299 with `AVDD = 5 V`, `VCAP3 ≈ 6.9 V`! Confirm the `VCAP3` cap is rated well above 6.9 V (≥ 16 V or 25 V, NOT 6.3 V or 10 V marginal!) and has low DC bias drop so effective capacitance stays ≥ 1 µF!
     - `VCAP1` (`T491B107M006AT`, 100 µF 6.3 V tantalum): confirm voltage derating (`VCAP1 ≈ 1.2 V` → >5× margin, OK) and ESR meets ADS1299 spec.
     - `C9` / `C15` / channel 470 pF caps: confirm C0G/NP0 dielectric and 1 % tolerance where required.
   - Verify **resistor tolerance and power ratings** (especially 0.1 % thin-film on channel/REF chains & `U12` divider `R99`/`R100`; power dissipation of `R50`/`R52` 499 Ω at 5 V and during fault conditions).
2. **Variant Matrix Audit (Slot 1 Base vs Slot 2 Expansion vs Slot 3 Expansion):**
   - Check EVERY single reference designator (`163` parts!) across all three slot BOMs and placement CSVs:
     - Any base-only power/clock/buffer/REF/BIAS part accidentally **FIT** on Slot 2 or Slot 3? (Guaranteed short/bus-fight!)
     - Any required per-module part accidentally **DNP** on Slot 1, 2, or 3? (e.g., `D17`, `D18`, `D19`, `U9`, `R97`, `C90`, `R54`, `R86`, `U2`, `R50`/`R52`).
     - Verify `R80`/`R81`/`R82` (CS1/CS2/CS3 links) and `R83`/`R84` (GPIO3/GPIO4 slot straps: Slot 1 = `01`, Slot 2 = `10`, Slot 3 = `11`) match `interface-a07.json` AND `bom-a07-slot1..3.csv` AND `Assembly-top.pdf`!
     - Verify `bom-a07-purchasing.csv` quantities for 6-ch (1 board), 12-ch (2 boards), and 18-ch (3 boards) sum **exactly** to the slot BOMs (plus check whether trim caps `12/15/18/22 pF`, standoffs, M3 screws/nuts, J11 mating cable/key plug, battery connector housing/crimps, and touch-proof plugs are either in the BOM or explicitly listed as separate procurement items so Kamen doesn't forget them!).
3. **Assembly Package & Hand-Build Sanity (`Neuronic-A0.7-hand-assembly.zip`):**
   - Inspect `Assembly-top.pdf`, `Polarity-notes.txt`, and `Placement-slot1..3.csv` for contradictions against the BOMs or PCB silkscreen (e.g., stale DNP notes, wrong polarity descriptions, unreadable refdes).
   - Flag every hand-soldering trap (`F1` Bourns hot-air/hotplate warning, `U1` 0.50 mm pitch TQFP-64, `Y1` leadless 5032 oscillator, `J18`/`J19` 36-pin thermal mass and square alignment jig).

---

## 4. Lead Adjudication, Cross-Track Verification & Final Report

After all 6 subagents return, you (Lead Claude) MUST perform a rigorous synthesis:

1. **Adjudicate every candidate finding yourself:**
   - Do **not** blindly copy subagent claims. For every `P0` and `P1` finding (and any finding where tracks disagree), verify it yourself directly against the raw CAD/Gerber/BOM file and primary datasheet.
   - Drop confirmed false positives (list them briefly in an appendix with why they were dropped so Kamen has full transparency).
   - If two tracks conflict on a critical electrical or mechanical point, launch **one** focused tie-breaker `delegate_task` on the **opposite provider** with both arguments and the raw evidence.
2. **Hunt for cross-track interactions** that no single track sees alone:
   - e.g. Power-up sequencing (T2) × CS/GPIO strap pulls when `IF_EN=0` (T3) × Variant BOM FIT/DNP (T6);
   - e.g. `U11` OPA376 stability (T1) × actual routed `REF_BUF` / `J19` copper & `TP7` (T4) × 3-board stack parasitics (T5);
   - e.g. `J18`/`J19` thermal relief (T4) × plated hole tolerance (T5) × hand-soldering feasibility (T6).
3. **Classify every confirmed finding into one of 4 strict severities:**
   - **P0 — WILL NOT WORK / GUARANTEED RESPIN OR DAMAGE:** Hardware will fail to boot, short, burn, mis-read data, fail to mate physically, or be fabricated wrong. **Must fix before ordering.**
   - **P1 — HIGH RISK OF FAILURE OR SEVERE DEGRADATION:** Marginal timing/stability/power/thermal/derating/CMRR/noise/mechanical clearance that has a realistic chance of breaking bring-up or multi-board stacking. **Strongly fix before ordering.**
   - **P2 — BUILD / BRING-UP / ORDERING TRAP:** Board copper can work, but Kamen could easily order the wrong part, solder something backward, use the wrong JLCPCB option, or hit a firmware/harness snag.
   - **P3 — MINOR / DOCUMENTATION DRIFT / NICE-TO-HAVE.**
4. **Required format for EVERY confirmed finding:**
   - **ID & Title:** e.g. `REV-01 [P0] ...`
   - **Source & Verification:** Track(s)/Provider + `CONFIRMED` with exact evidence tags (`[CAD-verified]`, `[Gerber-verified]`, `[DS-verified]`, `[calculated]`)
   - **Exact Location:** File path, RefDes, pin/pad number, net name, Gerber layer, or `(x, y)` coordinate
   - **Primary-Source Proof:** Exact datasheet doc ID, section/table/page, and numbers
   - **What Breaks in Real Life:** Plain-English explanation of what physically happens when Kamen orders, solders, or powers it on
   - **Minimal Fix & Impact:** Exact change needed — explicitly tag as **`[PCB RESPIN REQUIRED]`**, **`[BOM / ASSEMBLY ONLY]`**, **`[FAB ORDER OPTION ONLY]`**, or **`[FIRMWARE / BENCH WORKAROUND]`**

---

## 5. Required Deliverables

1. **Save all review artifacts** under `docs/reviews/a0.7-preorder-<short-sha>/`:
   - `T1-analog-ads1299-antigravity.md` (verbatim subagent report)
   - `T2-power-supervisors-copilot.md` (verbatim subagent report)
   - `T3-digital-spi-host-antigravity.md` (verbatim subagent report)
   - `T4-pcb-footprints-copper-copilot.md` (verbatim subagent report)
   - `T5-gerbers-dfm-mechanics-antigravity.md` (verbatim subagent report)
   - `T6-bom-variants-ordering-copilot.md` (verbatim subagent report)
   - `PREORDER_SIGN_OFF_REPORT.md` (your unified, adjudicated master report)
2. **Executive Summary in your final reply to Kamen** (plain, concise, zero jargon bloat):
   - **Exact commit SHA reviewed** and whether any uncommitted changes existed.
   - **ORDER VERDICT:** `GO` / `CONDITIONAL GO` / `NO-GO`, separating **new findings** from the **pre-existing physical gates** (`V-07` calipers, `V-08` ESQ coupon, `V-09` J11 keying, `V-10` heights/standoff MPN).
   - **Summary table of all `P0` and `P1` findings** (with `[PCB RESPIN]` vs `[BOM/FAB/FW ONLY]` tags).
   - **Top "Before You Click Order" Checklist** (exact JLCPCB settings including green solder mask & ENIG vs HASL, exact checkout checks for Mouser/DigiKey/Samtec, and pre-power bench checks).
   - **Explicit list of what CANNOT be verified from files alone** (everything that remains `[pending]` until physical hardware/bench bring-up).
   - **Verification that zero design/CAD/validation files were modified** (`git status --short`).
