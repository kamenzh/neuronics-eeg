# Validation status for A0.5

The saved A0.5 PCB passed KiCad 9.0.2 ERC and full DRC. DRC reported zero unconnected pads. The netlist passed 613 connectivity checks and the saved board passed 451 pad/footprint checks. The board contains 1,187 routed track segments, 124 vias and two filled zones. All nine workflow regression tests passed.

The positive DC contact-fault model evaluated 138 cases with a worst unpowered AVDD of 0.2381 V rounded upward. The [electrical protection review](../../docs/A0_5_PROTECTION.md) gives the assumptions, other fault paths and required measurements. [Fabrication checks and package hashes](../fabrication/A0.5/) cover the current revision. Complete-system safety and acquisition performance still require physical tests. Sino-k connector confirmation is pending.

## Historical A0.3 results and A0.4 follow-up

The counts and board hash below apply to the archived A0.3 design. See the [A0.4 review](../../docs/A0_4_DESIGN_REVIEW.md) for the intermediate revision.

**Routed bench-development checkpoint; not a manufacturing or body-use release.**
No physical board was tested and no acquisition firmware was built. Reports
were generated from the saved KiCad 9.0.2 source, not the partial router output.

| Check | Result | Scope |
| --- | --- | --- |
| Schematic export | Four sheets | Editable core, input, power and interface sources |
| Exported netlist audit | 573/573 pass | ADC, regulators, TXU0304 pin mapping, defaults, sockets, reference and Nano mapping |
| Saved PCB pad/net comparison | 442 checks, zero issues | 107 electrical footprints plus four mounting holes |
| ERC | 0 errors, 0 warnings | No exclusions added |
| Full DRC | 0 violations, 0 unconnected items, 0 schematic parity issues | Filled saved copper; full schematic parity enabled |
| Copper | 1,181 track segments, 123 vias, 2 filled ground zones | 88 × 90 mm; four layers; In1 dedicated GND, In2 crossover/fill |
| Routing boundary checks | 5/5 pass | No In1 tracks, filled zones, all 25 expected digital nets routed, host digital traces right of x=103 mm |
| Conditional electrical calculations | 12/12 pass | Explicit assumptions, including reference-capacitance estimate and socket tolerance model; no physical qualification |
| Workflow regression tests | 9/9 pass | Protect existing copper, reject stale exports/sessions, and preserve the board when candidate DRC fails |
| Input model | Calculated | Ideal RC response, resistor noise, tolerance-only common-mode conversion and illustrative cable capacitance; not full ADC/SPICE or bias-loop stability analysis |
| Candidate PCB BOM | 107 components / 25 groups | Candidate parts; no live stock/price guarantee; off-board harness listed separately |
| Independent A0.3 follow-up | No new blocking defect in the checked copper | Read-only geometry, pin-map and calculation review; see the review's scope and remaining criticisms |
| Connector physical fit | Not verified | Assumed DIN 42802 plug family; sample mating, slot/coupon fit and fabricator tolerances remain open |
| Firmware and hardware tests | Pending | Firmware implementation/build, assembled hardware, noise, startup, fault, thermal and radio measurements required |
| Body-connected safety review | Not passed | Aggregate leakage, faults, analog power-off injection and complete external connections remain open |

Reviewed PCB SHA-256:
`56e3c25c3cbefbf489e86c24db1670b0620a263d7c0c5adaea14d672e3de33b5`

`cli-checks.json` records CAD, catalog, interface, tool and test-source hashes,
plus the KiCad command results. `automated_checks_passed` is true while
`manufacture_ready` remains false. `electrical-review.json` also leaves body
connection unapproved. The mocked failures in `workflow-tests.txt` are regression
fixtures, not actual KiCad failures. The router-import guards have negative
regression tests; a successful new export/import round trip is not claimed.

## Documentation and connector follow-up — 2026-11-19

The [November 17 independent report](../../docs/reviews/independent-577aad8-2026-11-17/REPORT.md)
and all its original evidence are incorporated. It repeated ERC/full DRC and
the nine workflow tests successfully. Its additional strict-category run exposed
13 footprint-filter warnings, with no copper/unconnected errors. The default
zero-violation result above must not be read as zero warnings under every setting.

The November 19 [read-only connector audit](connector-review-2026-11-19/saved-cad.json)
confirms all 13 connector footprints, 107 components / 25 groups / 23 unique
MPNs, and all 46 previous validation input hashes. CAD, BOM CSVs, source tools,
tests and copper were not changed; this follow-up did not rerun ERC/DRC or claim
new physical measurements. The [connector worksheet](../../docs/CONNECTOR_VERIFICATION_A0_3.md)
records manufacturer drawings, remaining fit checks and a J12 tolerance erratum.
Only the stale BOM-prose finding is closed. Firmware, physical performance and
person-use acceptance remain pending under the
[working-system plan](../../docs/SYSTEM_ACCEPTANCE_PLAN.md).

## Pre-order check against JLCPCB rules — 2026-12-06

Run on a disposable `git archive` copy of commit `872c166` (board blob SHA-256
`e3ac546e…f7b3fa`, after the silkscreen update) with KiCad 10.0.7. The saved board
was not opened for writing. Limits are from JLCPCB's
[PCB capabilities page](https://jlcpcb.com/capabilities/pcb-capabilities) as read
on 2026-12-06.

| Check | Result | JLCPCB limit |
| --- | --- | --- |
| ERC | 0 violations | — |
| DRC with schematic parity | 0 violations, 0 unconnected. 113 parity warnings, all metadata: 3 PWR_FLAG symbols without footprints and 110 footprints lacking the `Candidate_MPN` field. No net or footprint mismatch. | — |
| Order ZIP | `verify_cam.py` passes. All 12 entries and the ZIP match `manifest.json`. | — |
| Outline and layers | 88 × 90 mm, 4 copper layers | — |
| Tracks | 0.15 mm minimum width, 0.20 mm clearance rule | 0.09 / 0.09 mm multilayer |
| Vias | 124 × 0.30 mm drill / 0.60–0.65 mm pad | 0.15 / 0.25 mm minimum, 0.2 mm preferred hole |
| PTH annular ring | 0.30 mm minimum (J11) | 0.15 mm minimum, 0.20 mm recommended |
| Plated slots | 20 × 4.20 × 2.10 mm, length exactly 2 × width | width ≥ 0.35–0.5 mm, length ≥ 2 × width |
| Hole gaps (edge to edge) | pad–pad 1.02 mm, via–via 0.259 mm | 0.45 mm pad, 0.2 mm via |
| Copper to board edge | 0.5 mm rule | ≥ 0.2 mm routed edge |
| Inner GND plane to holes | 0.55 mm from plated holes, 0.40 mm from vias, **0.25 mm from the four 2.70 mm NPTH mounting holes** | 0.3 mm PTH, 0.2 mm via; NPTH not listed |
| Mask webs | 0.20 mm minimum, between ADS1299 pins; mask expansion is 0 | 0.10 mm green, 0.13 mm black/white |
| Front art and title | Lines 0.17–0.22 mm, ≥ 6.6 mm from the nearest pad | ≥ 0.15 mm line, 0.15 mm from pads |
| Jack, J11, J12 and title labels | 0.8 mm text (title 1.0 mm) with 0.12–0.13 mm strokes | 1.0 mm text, 0.15 mm line |

No item forces a copper change. Two items are below a published figure but are
not order blockers. The mounting-hole plane clearance only risks exposing ground
copper at the hole wall. The original labels use KiCad's default stroke and may
print thin. Plug-to-jack fit (F-01 in the
[independent review](../../docs/reviews/independent-d7856b6-2026-12-06/REPORT.md))
remains the only respin-class unknown.

## Recheck the saved board

```bash
/usr/bin/python3 tools/validate_kicad.py
/usr/bin/python3 tools/check_routing.py
python3 tools/prepare_bom.py
python3 tools/review_electrical.py
python3 tools/simulate_input.py
/usr/bin/python3 -m unittest discover -s tests -v
python3 tools/render_previews.py
```

After intentional copper changes, refill zones with KiCad's `B` command or
`/usr/bin/python3 tools/route_hardware.py fill`, then rerun validation. This
changes the board hash and makes the current geometry review historical.

Do not regenerate this PCB: the generator refuses existing copper. The saved
routed board is authoritative. The routing directory contains an incomplete
historical pass, not a substitute for the final board.

See the [independent A0.3 review](../../docs/INDEPENDENT_REVIEW_A0_3.md),
[review-fix record](../../docs/REVIEW_FIXES_A0_3.md),
[power harness and changed J11 pinout](../../docs/POWER_HARNESS_A0_3.md),
[remaining blockers](../../docs/REVIEW_BLOCKERS.md) and
[next steps](../../docs/NEXT_STEPS.md). The A0.2 review and its evidence remain
unchanged for comparison.
