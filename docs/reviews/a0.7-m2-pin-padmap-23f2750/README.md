# A0.7 M2 second-agent ADC pin and pad-map check of commit 23f2750

This is an independent, read-only repeat of the ADS1299-6 pin check and the pad maps. It
covers commit `23f2750fe0ef47775bc4a61dc3f5d0eb1feefef5` on `a0.7/stackable-ads1299-6`.
M2 of the [A0.7 design run](../../A0_7_RUN_PLAN.md) requires it, as A0.6 did.
[report-copilot.md](report-copilot.md) keeps the report exactly as the reviewer returned it.

| Field | Value |
| --- | --- |
| Provider / model | GitHub Copilot (`acpRegistry_github_copilot`) / `auto`, agent mode, allow_all auto |
| Task ID (T3 `delegate_task`) | `node:delegated-task:command%3Amcp%3Aea9acbed-a97c-46a0-b966-76eb6cdc75c6%3Adelegate-task%3Ade2667cf-beb3-49fb-bba0-b75045cb33fa` |
| Started / returned | 2026-12-07T15:58Z / 2026-12-07, by 16:20Z |
| Brief | Repeat the 64-pin ADC check against TI SBAS499C and architecture Appendix A, and every pad map in `check_padmap_a07.py`'s list, from primary sources. Report the J1–J10 jack fit against P1 DWG 36619-50 rev H. "Do not edit, commit, push, run any tool that writes tracked files, or contact suppliers." |
| Result | 64/64 ADC pins and every pin-to-net entry match (0 mismatches). Of the 17 pad-map rows, 15 pass, Y1 is partial and J11 fails against a requirement the reviewer inferred. 3 findings: 2 major, 1 minor |

## Dispositions

Each finding gets exactly one disposition: fixed, accepted or rejected.

| ID | Severity | Disposition | Reason and evidence |
| --- | --- | --- | --- |
| PM-01 | major | **rejected** as stated; the keying limit behind it is carried as new open item **V-09** | The unshrouded Würth WR-PHD header `61301421121` is A0.6's J11, carried over unchanged (architecture §12). Its A0.6 review BOM row reads: "Pad 2 isolated key: remove exposed pin 2 and block the socket cavity. Courtyard admits a shrouded box header" (`hardware-a0.6/bom/bom-a06-review.csv`). The footprint is a plain 2×7 pattern, and its courtyard leaves room for a box header. It is not a box-header footprint, and §4.6 never asks for a shroud. The reviewer is right that the part is unshrouded: Würth numbers pin headers (WR-PHD) 613… and box headers (WR-BHD) 612… [catalog numbering; verify on the Würth sheet]. §4.6 now says this outright. The lead session also checked the keying the reviewer asked about. Post 2 plus a blocked cavity stops a 180° turn and a one-pitch shift toward pin 14. It does not stop a shift toward pin 1 or a one-row offset. In a one-row offset, host pin 11 (HOST_3V3) lands on board pin 12 (IF_EN). That limit dates from A0.6 and touches only the base. It is now **V-09**, which Kamen decides: a shrouded box header in the reserved courtyard, or a harness keyed against both shifts |
| PM-02 | major | **rejected** as a new finding (it duplicates open item V-08) | The finding restates V-08 and the §3.1 coupon gate. Both stay open: the ESQ hand-solder process must pass a coupon on a spare bare board before the first assembly. An M2 check can neither close nor change it. V-08 stays on the "Before I order" list |
| PM-03 | minor | **rejected** (wrong dimension) | P1 DWG 36619-50 rev H, sheet 1 (rendered and read by the lead session) gives the signal pin as **Ø.06 in [1.5]**. The ".046 [1.2]" the reviewer used is the dummy tab's width; the tab is .046 × .02 in. Radial clearance in the 2.10 mm hole is 0.29 mm at the nominal pin and 0.16 mm at the largest (.07 in), the A0.3 figures in [CONNECTOR_VERIFICATION_A0_3.md](../../CONNECTOR_VERIFICATION_A0_3.md). That record still holds an open sample seating check for all three tails, and it stays on the "Before I order" list |

## Lead-session checks of the points the report left open

- **Y1 pin 1 (reported "partial"): resolved.** SiTime SiT8008 rev 1.11 p.8 shows the
  5.0 × 3.2 mm package top view with #1 bottom left (dot), #2 bottom right, #3 top right
  and #4 top left. The footprint has pad 1 bottom left, with the silkscreen tick and the
  F.Fab chamfer at that corner, and `check_padmap_a07.py` asserts the same order. The same
  page gives the package height as 0.75 ± 0.05 mm, which M3's height table uses.
- **Jack fit (asked in the brief).** The footprint matches DWG 36619-50 rev H: the dummy
  slots sit .40 in (10.16 mm) behind the signal pin and .10 in (2.54 mm) either side of it.
  The 4.2 × 2.1 mm plated slots for the 1.2 × 0.5 mm tabs are the A0.3 tolerance slots,
  sized on purpose for position error. They are not a mistake. The sample seating check
  stays open, as recorded above.
- **BIASREF (pin 60) open "with a firmware condition".** Already met: firmware handoff
  §11 step 5 writes CONFIG3 = 0xE8 on every module, and 0xE8 sets bit 3, BIASREF_INT = 1.
  Appendix A records pin 60 as "BIASREF internal (CONFIG3)".
- **Bottom-side placement (reported "not verified": no board existed at 23f2750).** The
  M3 placement check asserts that every footprint is on the top side.
