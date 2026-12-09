# M6 Re-Review (E-R2): Electrical Fixes (GitHub Copilot `auto`)

- **Commit reviewed:** `7dcfbbe00c79a953cd97bbf8e661721425a9f4f1` (`a0.7/stackable-ads1299-6`)
- **Provider / model:** `acpRegistry_github_copilot` / `auto` (`mode: agent`, `allow_all: auto`)
- **Task ID:** `node:delegated-task:command%3Amcp%3A2d1a163c-b6ab-4e72-a802-ec23c9276cd8%3Adelegate-task%3Aa07-m6-r2-e-7dcfbbe`
- **Date:** 2026-12-09 (saved verbatim below)

---

Reviewed read-only at `7dcfbbe00c79a953cd97bbf8e661721425a9f4f1`.

| ID | Result | Evidence |
|---|---|---|
| E-01 | **Verified** | The interface check passed **76/76** assertions against the saved netlist: J11/J18/J19 pin maps, J11.14 CS3, GPIO49 safety rule, slot straps, and C-11 nets. |
| E-02 / C-12 | **Open** | Netlist, all three slot BOMs, and packaged polarity notes specify D19 fitted on every module. But the schematic annotation, design text, and PCB silkscreen still say **“D19 DNP.”** Normal-operation polarity is appropriate; injection and open-VBAT behavior remain unmeasured. |
| E-03 | **Verified as a contract** | Architecture and interface specify rail-saturation versus exact-repeat detection, bring-up 1 Hz liveness, MARK/GPIO2 checks, and the P-06 three-board skew gate. Hardware qualification is pending. |
| E-04 | **Verified as qualified wording** | REF-matching/CMRR are labeled `[calc]` estimates, limited to OPA376 `VCM < 3.7 V`, with P-02/P-07 measurements still required. |
| E-05 | **Open in part** | C-11 wiring and modeled currents check out, but the cold STACK_PG level relies on an assumed BAT54 temperature coefficient, not a datasheet-guaranteed cold maximum. |
| C-11 | **Verified in saved netlist; bench pending** | STACK_PG reaches U10 MR_N; U10 RESET_N directly drives Y1_OE with R101. The TPS3808 specifies 12–28 ms reset delay with CT open. No feedback/latch-up path is apparent in the saved netlist. |

**Remaining findings**

| ID | Severity | Finding | Evidence | Suggested fix |
|---|---|---|---|---|
| R-01 | **Major** | D19’s DNP markings contradict the fitted BOM and packaged assembly instructions. An assembler following the board/schematic markings could omit the TPS7A24 reverse-current clamp. | [Schematic annotation](/C:/Users/MSI/.t3/worktrees/neuronics-eeg/a07-stack-ads1299-6/hardware-a0.7/kicad/power.kicad_sch:1385), [PCB silkscreen](/C:/Users/MSI/.t3/worktrees/neuronics-eeg/a07-stack-ads1299-6/hardware-a0.7/kicad/neuronic_a07.kicad_pcb:40422); contrasted with [architecture C-12](/C:/Users/MSI/.t3/worktrees/neuronics-eeg/a07-stack-ads1299-6/docs/A0_7_STACK_ARCHITECTURE.md:1267) and [slot BOM](/C:/Users/MSI/.t3/worktrees/neuronics-eeg/a07-stack-ads1299-6/hardware-a0.7/bom/bom-a07-slot1-base.csv:58). The [hand-assembly ZIP](/C:/Users/MSI/.t3/worktrees/neuronics-eeg/a07-stack-ads1299-6/hardware-a0.7/fabrication/A0.7/Neuronic-A0.7-hand-assembly.zip) correctly says FIT. | Correct the schematic/design/PCB annotations and packaged assembly drawing; regenerate and recheck fabrication outputs. |
| R-02 | **Minor** | The claimed “below BAT54 conduction” injection bound is not established. D19 is forward-oriented AVDD→VBAT; BAT54 has no hard conduction threshold, and the fault model counts only AVDD bleeds/clamps, omitting current into VBAT. This may backfeed the VBAT rail during unpowered injection; the size and system effect are unverified. | [Injection model scope](/C:/Users/MSI/.t3/worktrees/neuronics-eeg/a07-stack-ads1299-6/hardware-a0.7/tools/check_contact_faults_a07.py:2); [BAT54 datasheet](/C:/Users/MSI/AppData/Local/Temp/claude/45753b9ee5b1608f/f9718e86-adb7-4a6d-b412-45eb64c34b92/scratchpad/ds/bat54w/nexperiabat54.pdf) specifies up to 0.24 V at 0.1 mA at 25°C, close to the modeled 0.213 V. | Include D19 and both grounded/floating VBAT conditions in the injection analysis; measure VBAT backfeed in P-03/P-09. |
| R-03 | **Minor** | The reported 0.27 V cold MR_N margin is an estimate, not datasheet-verified: the calculation adds 0.13 V using an assumed BAT54 temperature coefficient, while the cited forward-voltage limit is at 25°C. | [C-11 calculation](/C:/Users/MSI/.t3/worktrees/neuronics-eeg/a07-stack-ads1299-6/hardware-a0.7/tools/stack_calcs_a07.py:345); [saved result](/C:/Users/MSI/.t3/worktrees/neuronics-eeg/a07-stack-ads1299-6/hardware-a0.7/validation/stack-calcs-a07.txt:122). | Qualify the margin with a guaranteed component bound or cold-temperature measurements during P-05. |

The read-only interface and calculation checks passed. The calculation output is a model, not bench evidence. **One major finding remains.** Physical P-03/P-05/P-06/P-07/P-09 tests, including open-contact, injection, and cold behavior, were not performed. The worktree now shows an untracked `docs/reviews/a0.7-m6-7dcfbbe/` directory that appeared during the review; I did not modify it.
