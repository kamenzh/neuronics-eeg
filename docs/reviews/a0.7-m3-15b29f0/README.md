# A0.7 M3 placement and mechanics review of commit 15b29f0

An independent, read-only review of milestone M3: placement, outline, stack mechanics,
silkscreen, assembly drawing draft and the C-10 divider change. It ran before any copper
existed, at commit `15b29f0a8b57484ea061623cb323d7c0dbbc5689` on `a0.7/stackable-ads1299-6`.
M3 of the [A0.7 design run](../../A0_7_RUN_PLAN.md) requires it. The file
[report-copilot.md](report-copilot.md) holds the report exactly as the reviewer returned it.

| Field | Value |
| --- | --- |
| Provider / model | GitHub Copilot (`acpRegistry_github_copilot`) / `auto`, agent mode, allow_all auto |
| Task ID (T3 `delegate_task`) | `node:delegated-task:command%3Amcp%3Ae3550ac9-0dda-4544-91c2-b966dd719df5%3Adelegate-task%3A1272c5cf-87ca-4586-8ac8-e2a3df245f47` |
| Started / returned | 2026-12-07T18:54Z / 2026-12-07T18:59Z |
| Brief | Six questions: stack mechanics, keying (including 90° turns, mirrored boards and sub-pitch offsets), placement, silkscreen and the drawing, whether any check script can pass while its property is false, and the C-10 trade-off. Files named: architecture §2.2, §2.3, §3, §10, §13, §16 (C-04, C-06, C-09, C-10) and §18; the run plan's M3 record; `mechanics-a07.json`; the M3 check scripts and outputs; the previews, the drawing and the board. The brief said: "Do not edit, commit, push, run any tool that writes tracked files, or contact suppliers." |
| Result | 3 findings: 1 major, 2 minor. No placement or silkscreen defect found. The heights, insertion, fillet and C-10 figures were recomputed and agree. A 90°, 270° or mirrored pose comes no closer than 5.57 mm to a contact, and its studs miss |

## Dispositions

Each finding gets exactly one disposition: fixed, accepted or rejected.

| ID | Severity | Disposition | Reason and evidence |
| --- | --- | --- | --- |
| MR-01 | minor | **rejected** (the correlation it relies on does not exist); the record now states the pass rule | The reviewer says the ESQ body height cancels, which would give a +0.48 mm linear worst case. It cancels only for one part. The tail length below the upper board comes from the upper board's ESQ (tail = overall − body of that part). The socket entry face comes from the body of a different ESQ, on the lower board. The guard lead is standoff + stud − (overall_u − body_u − PCB) − body_l. At nominal it is 12 + 6 − 5.76 − 11.05 = 1.19 mm. Its tolerance stack has six independent terms: standoff 0.1, stud 0.2, overall_u 0.25, body_u 0.25, PCB 0.16 and body_l 0.25 mm (`check_mech_a07.py` `terms`). With every term at its limit the lead is 1.19 − 1.21 = −0.02 mm, as recorded. Parts from one reel may well correlate, but no datasheet says they do, so the check does not assume it. The gate (nominal ≥ 0.5 mm and root-sum-square > 0) is deliberate. At the linear worst case the tail tips only reach the plastic entry face, at zero depth, short of any contact. A misaligned stud still stops the board from seating, and stacking happens with power off. Architecture §3.2 now states this pass rule and the reason |
| MR-02 | minor | **accepted** for the M3 draft; carried to M5 | The M3 drawing is a draft (prompt §6 table: "a draft of 10" at M3). Check 10 runs on the fabrication drawings at M5 "at a printable scale". There `export_fab_a07.py` will assert a minimum printed text height and page scale, as well as the presence of every reference. A full-size paper print review per slot goes on the M7 bench plan's pre-assembly list, together with SR-03 |
| MR-03 | major | **fixed** at the M3 gate commit | `check_placement_a07.py` now deletes the old DRC report before running kicad-cli. It fails the DRC assertion on a non-zero exit, a missing report, or a report whose `source` is not the board under test. The same stale-report risk existed in `check_erc_a07.py`, which now also deletes the report first and fails on a non-zero exit. The mutation tests `placement-drc-fails-stale-report` and `erc-cli-fails-stale-report` each swap the CLI for a command that exits 1 after the clean run has written a clean report. Before the fix both checks would have read the stale report. Both mutations are detected, and the other ERC and placement mutations were rerun against the fixed tools |

## Points the report left open

- **V-07, V-08, V-10** stay open as recorded in architecture §13: plug grip and
  adjacent-plug fit (calipers), the ESQ hand-solder coupon, and the standoff MPN and
  tolerances. Fabrication stays NO-GO until V-07 is closed.
- **Probe access on a built stack** and a **physical print review** are bench and
  pre-assembly items (M7 bench plan); nothing is built.
