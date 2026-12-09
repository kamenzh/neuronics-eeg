# M6 Re-Review (L-R2): Layout, Mechanics & Fabrication (GitHub Copilot `auto`)

- **Commit reviewed:** `7dcfbbe00c79a953cd97bbf8e661721425a9f4f1` (`a0.7/stackable-ads1299-6`)
- **Provider / model:** `acpRegistry_github_copilot` / `auto` (`mode: agent`, `allow_all: auto`)
- **Task ID:** `node:delegated-task:command%3Amcp%3A2d1a163c-b6ab-4e72-a802-ec23c9276cd8%3Adelegate-task%3Aa07-m6-r2-l-7dcfbbe`
- **Date:** 2026-12-09 (saved verbatim below)

---

**Scope:** Reviewed clean worktree at `7dcfbbe00c79a953cd97bbf8e661721425a9f4f1`. Repository-verified evidence below; no scripts or files were modified.

| Item | Status | Evidence |
|---|---|---|
| F-01 | **Open — mutation proof** | `fabrication_verdict` and `open_release_gates=["V-07"]` are present in [manifest.json](/C:/Users/MSI/.t3/worktrees/neuronics-eeg/a07-stack-ads1299-6/hardware-a0.7/fabrication/A0.7/manifest.json:77), [run_checks_a07.py](/C:/Users/MSI/.t3/worktrees/neuronics-eeg/a07-stack-ads1299-6/hardware-a0.7/tools/run_checks_a07.py:112), and [checks-a07.json](/C:/Users/MSI/.t3/worktrees/neuronics-eeg/a07-stack-ads1299-6/hardware-a0.7/validation/checks-a07.json:8). The release mode is implemented. However, `fab-v07-verdict-go` is defined but absent from the recorded mutation results. |
| F-02 | **Open — mutation proof** | Check 14 implementation is present in [check_routing_a07.py](/C:/Users/MSI/.t3/worktrees/neuronics-eeg/a07-stack-ads1299-6/hardware-a0.7/tools/check_routing_a07.py:506), and current routing reports 99.72% continuity with 0 floating islands [routing-a07.json](/C:/Users/MSI/.t3/worktrees/neuronics-eeg/a07-stack-ads1299-6/hardware-a0.7/validation/routing-a07.json:214). `copper-in1-split` is absent from the recorded mutation results. |
| F-03 | **Open — mutation proof** | Drill/slot and fresh-CAM checks pass in [fab-a07.json](/C:/Users/MSI/.t3/worktrees/neuronics-eeg/a07-stack-ads1299-6/hardware-a0.7/validation/fab-a07.json:25): 243/4/36/16/8 PTH, 4 NPTH, 16 slots, and 12/12 fresh-CAM matches. `fab-slot-mismatch` and `fab-cam-pcb-drift` are defined but absent from recorded mutation results. |
| F-04 | **Verified** | Full `0.30 mm` `math.ceil` logic is in [check_cam_via_mask_a07.py](/C:/Users/MSI/.t3/worktrees/neuronics-eeg/a07-stack-ads1299-6/hardware-a0.7/tools/check_cam_via_mask_a07.py:58); recorded result: 243 vias, 0 openings, 0 hits. |
| F-05 / LD-10 | **Open — partial major issue** | V-08 and D17/D19 text exist in [export_fab_a07.py](/C:/Users/MSI/.t3/worktrees/neuronics-eeg/a07-stack-ads1299-6/hardware-a0.7/tools/export_fab_a07.py:73), and the package reports 15 PDF pages. However, `fab-v08-note-missing` has no recorded mutation result. |
| F-06 | **Verified** | [A0_7_ROUTING.md](/C:/Users/MSI/.t3/worktrees/neuronics-eeg/a07-stack-ads1299-6/docs/A0_7_ROUTING.md:25) matches 1351 tracks, 243 vias, 2 REF_BUF vias, 6953.6/6425.8 mm², and 3.56–4.51 pF. C15 17.5 pF is explicitly marked a model estimate. |
| C-11 copper/fab | **Verified** | Repository-verified board count: R101 at `(126.2,132)`, Y1 silk record at `(127,139.65)`, 4 Y1_OE vias, 243 total vias, 1351 tracks. DRC 0/0/0/0/0, placement 29/29, silk 68/68, routing 30/30, JLC 17/17. Manifest archive and CAM hashes are present in [manifest.json](/C:/Users/MSI/.t3/worktrees/neuronics-eeg/a07-stack-ads1299-6/hardware-a0.7/fabrication/A0.7/manifest.json:1). |

## Remaining findings

| ID | Severity | Finding | Evidence | Suggested fix |
|---|---|---|---|---|
| L-R2-01 | **Major** | D19 is fitted in BOM/netlist but remains labelled and described as DNP in generated data and silkscreen. | [place_a07.py](/C:/Users/MSI/.t3/worktrees/neuronics-eeg/a07-stack-ads1299-6/hardware-a0.7/tools/place_a07.py:127), [derive_data_a07.py](/C:/Users/MSI/.t3/worktrees/neuronics-eeg/a07-stack-ads1299-6/hardware-a0.7/tools/derive_data_a07.py:155), [power.kicad_sch](/C:/Users/MSI/.t3/worktrees/neuronics-eeg/a07-stack-ads1299-6/hardware-a0.7/kicad/power.kicad_sch), and the saved board [neuronic_a07.kicad_pcb](/C:/Users/MSI/.t3/worktrees/neuronics-eeg/a07-stack-ads1299-6/hardware-a0.7/kicad/neuronic_a07.kicad_pcb:40422). | Remove stale D19 DNP text from placement, derivation, schematic and board; regenerate the package and rerun silk/BOM checks. |
| L-R2-02 | **Major** | Named M6 mutations are not present in recorded mutation results for F-01, F-02, F-03, and F-05. | [checks-a07.json](/C:/Users/MSI/.t3/worktrees/neuronics-eeg/a07-stack-ads1299-6/hardware-a0.7/validation/checks-a07.json:235) lacks those mutation names; [mutations-a07.json](/C:/Users/MSI/.t3/worktrees/neuronics-eeg/a07-stack-ads1299-6/hardware-a0.7/validation/mutations-a07.json) has no corresponding entries. | Run mutation tests in a disposable checkout or record their actual detected-failure results. |

A remaining **blocker** is the open V-07 fabrication gate. V-08 also remains pending physical qualification before first assembly.

**Could not check:** physical plug grip/adjacent connector fit; ESQ spare-board coupon; fabricator DFM; measured return-current/noise behavior; and fresh runtime execution of the M6 mutation suite. These require bench, assembly, or disposable-checkout work.
