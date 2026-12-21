# A0.8 RC2 • Phase 3A • ORDER HOLD / NO-GO

This is an unqualified local engineering branch. It preserves the pre-2D 82 Ω RESET design and the 120 Ω Phase 2D board in separate commits. The active design has two six-channel ADS1299-6 boards, one base controller and 331 fitted components. Every electrical and physical CAD file matches the 2D freeze. The only mechanics JSON edit is a screening instruction. The verification tooling, records, shop notes and procedures changed.

Use the [current 100-row action register](FINDINGS_CLOSURE.csv) for next actions. The original classification records what was found historically. The current action and stage govern. Source history remains in the immutable Phase 1 and 2D workspaces. Treat any reference to an order or supplier contact as future work requiring authorization.

## Decisions after independent review

| Finding | Engineering decision | Outstanding evidence |
|---|---|---|
| P3-01 | J12 and J17 are identical JST XH 2.50 mm. Label J12 for power. Block the J17 marker and leave it unconnected. | Incoming inspection and fixture verification |
| P3-02 | Pin the full historical inventory to RC1 and verify every one of 146 inputs. One named GUI preference is reported separately. | Recheck every freeze with full Git history |
| P3-03 | Retain both AVDD vias at P1-C2. The rejected deletion removes redundancy under the single-via fault test. Include all 8 primary sites, 7 supplementary sites and a class-level sweep in the [order specification](../../../hardware-a0.8/ORDER_SPECIFICATION.md). | Written fabrication review and inspection of returned data |
| P3-04 | Keep both drill tools. Request selected-hole control on 36 T3 and 4 T2 bores. Standard tolerances need a documented exception and lot evidence. | Supplier, fit and solder process |
| P3-05 | Reject impossible measurement uncertainty, round readings inward and use the real resolution. Original hardware fails. The longer sorted trial still has 13 evidence and physical holds. | Check installed gap, seating, bow, tilt, tool access and mating with real parts |
| P3-06 | Require the raw board digest separately from 11 LF-normalized source comparisons. Preserve the full tree independently. The 2D overlay changed 18 tools. Netlist regression has 25 mutations and one control. | Separate release-package review remains mandatory |
| P3-07 | [Bench plan](../../../hardware-a0.8/BENCH.md) separates static expansion checks from configured operation. Budget the temporary SOLO resistor and separate oscillator coupon. | Fixture design, isolation and protected tests later |

**Drawing exception GB-001.** C1 through C6 are 470 pF C0G shunt capacitors despite resistor artwork in the input sheet. For this prototype identify by reference, capacitor MPN and BOM. Retain the reviewed drawings. Correct via the design source and generator at the next schematic revision, then verify every pin pair, BOM, placement and plot. No waiver for unintended electrical differences.

## Reproduction

Use a fresh disposable clone with full history, core.autocrlf false and a private KiCad configuration. Avoid archive-only checkouts for Git checks. Keep raw board and package bytes intact. Preserve the historical GUI exclusion and eleven explicitly named line-ending exceptions. Require LF-equivalent Git content even for those eleven. No validator should run in the only editable checkout because many overwrite tracked reports.

1. With KiCad 10.0.7 run schematic ERC, board DRC with schematic parity both saved and refilled, and export a fresh XML netlist. Compare component fields, pin connections and actual BOM variants. Use tools under hardware-a0.8/tools.
2. Run check_fresh, check_erc, check_a08_netlist, test_netlist, bom_variants with --check, check_drc, check_release_model and check_contact_faults. Use the actual script names ending in _a08.py except check_a08_netlist.py. Use KiCad Python for check_padmap, check_placement, check_routing, check_jlc, check_candidate and check_mech. Inspect each individual failure and hold.
3. Set A08_CAM_PY to Python with Gerbonara and PDF support. Run check_fab_a08.py and check_cam_via_mask_a08.py on extracted review data. Require 13/13 on the held package and 4/4 on the candidate. Confirm all 447 protected objects and no additions. These checks cover engineering evidence and the hold itself.
4. Run test_provenance_a08.py and test_mech_input_a08.py using KiCad Python. The first uses a temporary clone of HEAD. Require 18 and 32 checks respectively. On the baseline mechanical run expect exit 1 and five active failures. Use --config trial_stock --wrench open_end_thin for the unsorted trial, then --config trial_sorted --wrench open_end_thin --meas-U 0.01 --meas-res 0.001 for the illustrative sorted trial. Exit 2 means HOLD. Inspect all diagnostics and require a new report for the exact invocation. A syntax error is never a result.
5. The companion Phase 3A evidence records the complete file SHA-256 inventory, Git commit and tree, local bundle digest, command arguments, outputs and restore checks. Cross-check all these against the intended freeze. A full export and review is required for a different candidate.

### Release boundary

Use [verification](../../../hardware-a0.8/VERIFICATION.md) and [buying delta](../../../hardware-a0.8/bom/BUYING_DELTA.md). Keep this held archive intact. No push, supplier submission, ordering, power, battery or human/animal use is approved. A possible future limited dummy-only prototype needs explicit scope and a separate reviewed supplier package. Firmware work waits until boards and parts have been ordered. No physical qualification is implied.
