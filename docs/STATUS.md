# Current status and handoff

## A0.8 RC2 — Phase 2D engineering candidate (**ORDER HOLD / NO-GO**)

Updated 2026-12-20. **A0.8 RC2 (Phase 2D)** is the active 12-channel engineering candidate (two identical `94.00 × 100.00 mm` 4-layer PCBs, `1.60 mm` `JLC04161H-7628`, ENIG, green mask, tented vias, one `ADS1299-6PAG` per board, Waveshare `ESP32-S3-Zero` target). It supersedes A0.8 RC1 (`62` codes, `315` fitted parts; PCB `1c4f9fe6…`), the unbuildable first A0.8 (`7114dcc5…`), and A0.7 (`9248e4f`, same U18 pin error).

### Summary of counts and hashes (post-`R148 = 120 Ω`)

| Item | Status / Value |
| --- | --- |
| Schematic / XML components & nets | `220` components (`210` BOM refs + `10` bare-copper test points `TP1–TP3, TP5–TP11`), `151` nets |
| Fitted parts (2-board stack / `SOLO`) | `331` fitted (`201` SLOT1 + `130` SLOT2) / `202` `SOLO` |
| Distinct fitted purchasing codes | **`67`** (up from `66` pre-`R148`: `RC0603FR-0782RL` `4/4/4/8 → 3/3/3/6`, new `RC0603FR-07120RL` `1/1/1/2`) |
| `R148` update | `120 Ω` (`Yageo RC0603FR-07120RL`, 0603, 1%, 0.1 W, max h `0.55 mm`) across `SLOT1`, `SLOT2`, `SOLO` — zero copper change |
| Post-integration PCB SHA-256 & validator counts | Raw `1365bfedbf29f49879dfc4fe4e62c9782c2524782c26dff8b3740b6e6f6dd529` / LF `9bac4b159f53cce45a0d02ac6ee876372addf55324aee4b43d0aa5bda89eeb3f` (`41/41` fresh, `0/0` ERC, `2/2` DRC, `342/342` netlist, `26/26` neg-tests, `176/176` padmap, `30/30` placement, `42/42` routing, `31/31` JLC+stackup, `7/7` BOM/POS, `489` via-mask, `0` copper/drill diff; mech exit `1` baseline / exit `2` sorted; `check_fab` `12/13` & `check_candidate` `3/4` fail-closed on non-Git `GB-004`/`GB-002`) *(pre-`R148` RC2 baseline raw: `9f188a80ca3ed951d7890868f440ca7f3d7e81b0467782d72ca73ade1374d17c`)* |
| Live shopping cart reconciliation | Deferred to **Phase 4** (do **not** use the historical RC1 `.xlsx` workbook as a live order list) |
| Firmware | **Documentation only** (`2B4/FIRMWARE_ADDENDUM.md`, `2C/PROTOTYPE_ROADMAP.md` §5); implementation postponed until after PCB/components are ordered. Do **not** flash legacy A0.5/P4 firmware. |

### Gate and hold status

| Gate / Hold | Status | Basis / Requirement |
| --- | --- | --- |
| **V-07** (Sinelink `81000000040` / `850002-05` & `H88222-1.5` leads) | **`CLOSED — OWNER-CONFIRMED COMPATIBILITY`** | Kamen confirmed compatibility is checked and acceptable (no independent physical measurements claimed). Retain incoming inspection, straightedge jack mounting, soldering, tab isolation, and assembled-board fit requirements. Do not reopen selection without contradictory evidence. |
| **V-08** (Samtec ESQ `J18`/`J19` coupon, hole tolerance, solder process) | **HOLD — OPEN** | Coupon first, controlled Samtec drawing/process, finished-hole verification, solder wicking check; never clip mating tails. |
| **V-09 / USB-01** (two-way USB physical exclusion) | **HOLD — OPEN** | All controller power, ground, and signals (including `TP10`) must break before USB can mate; inserted USB must block docking. |
| **V-10** (standoffs, gap, engagement & twist/tilt) | **HOLD — OPEN** | `971120324` (`6 mm` stud) has essentially zero worst-case fillet reserve (`−3 µm`) / negative lead (`−0.037 mm`); evaluate trial Würth `971120354` (`8 mm` stud) + sorting/asymmetric guide fixture. |
| **P-03 / P-05 / P-09** (shutdown, rail dips, partial power) | **HOLD — OPEN** | Pending dummy-fixture bench qualification. Note `TPS3702` static clear thresholds (UV clear max `4.8816 V`, `+8.40 mV` margin; OV clear min `5.1116 V`, `+1.60 mV` margin to `5.110 V`) vs unverified dynamic delays (`tpd(HL)=19 µs` typ, no max). |
| **Production-file CAM approval** | **HOLD — OPEN** | Fabricator stackup confirmation (`JLC04161H-7628`, `1.60 mm`, ENIG, green mask, tented vias), same-net copper features, `R145` cusps, `In2.Cu` `ADS_PWDN_N` pocket, and isolated plated slots. |
| **GB-004** (Git/manifest provenance) | **HOLD — OPEN** | Expected fail-closed on non-Git isolated candidate (`check_fab_a08.py`: `12/13`, `0/11 git show`; `check_candidate_a08.py`: `3/4`, `447/447` protected copper PASS, `0` added). Clean Git release commit required before fabrication. |
| **Battery hold, no human/animal use, no buy/fab/power auth** | **HOLD — OPEN** | **ORDER HOLD / NO-GO.** No purchasing, fabrication, assembly, powering, battery, or human/animal use authorized by these documents. |

## Historical records (preserved)

### A0.8 RC1 engineering release candidate (2026-12-13 / 2026-12-15 — historical)

A0.8 RC1 (PCB `1c4f9fe6…`) replaced the first A0.8 board (`7114dcc5…`, U18 pin error). RC1 passed ERC, netlist `309/309`, pad map `175/175`, DRC with parity, routing `41/41`, placement, mechanics, release-model screens, and CAM readback `10/10` (`315` fitted parts, `62` order codes). Its [sign-off](reviews/a0.8-release/SIGNOFF.md), [Sinelink drawing fit review](reviews/a0.8-release/sinelink-850002-fit.md), and [cart-change workbook](procurement/a0.8-release/A0.8_RC1_cart_changes.xlsx) are preserved unmodified as historical records.

### A0.7 pre-fabrication candidate (2026-12-12 — historical, do not build)

Two identical A0.7 PCBs with owned Waveshare `ESP32-S3-Zero`, `94 × 100 mm`, 11 mm socket pitch. **Contains the same U18 pin-map error as the first A0.8 board (`7114dcc5…`) and must not be built without fixing U18.** [Candidate handoff](A0_7_PREFAB_HANDOFF.md)

### A0.5 and earlier design records (2026-12-06 — historical)

Neuronic A0.5 is a routed 8-channel `88 × 90 mm` PCB targeting Waveshare `ESP32-P4-WIFI6-DB` (`hardware/kicad/neuronic.kicad_pcb`, commit `77c3dc5cde632337d13722d3eafaf4a7848c5183`).

| Evidence | What it establishes |
| --- | --- |
| Repository-verified | At documentation baseline `207644c6861b81567ae1ba0854afe0e5a8d1773a`, A0.5 KiCad sources and ZIPs match [A0.5 manifest](../hardware/fabrication/A0.5/manifest.json). |
| Previously run | KiCad 9.0.2 ERC and parity DRC passed (`613` netlist checks, `451` pad checks, `1,187` segments, `124` vias). [Validation record](../hardware/validation/STATUS.md) |
| Calculated/assumed | A0.5 positive DC rail-injection model: `138` cases, max `0.2381 V` unpowered AVDD. [Model and limits](A0_5_PROTECTION.md) |
| Independent review | [d7856b6 review](reviews/independent-d7856b6-2026-12-06/REPORT.md) and [code review](reviews/independent-d7856b6-2026-12-06/SUBAGENT_CODE_REVIEW.md) (**Erratum F-03:** "GPIO6/IF_EN" applies only to the historical Nano). |
| Software-tested | Historical A0.5/P4 milestone-1 [firmware](../firmware/README.md) (gcc host tests) and [recorder](../software/README.md) (22 pytest tests against simulator). **Do NOT flash onto A0.8.** |
| A0.6 candidate (2026-12-07) | Single-board 12-channel candidate in `hardware-a0.6/`. [Handoff](A0_6_HANDOFF.md) |
| Physically measured | **No assembled board, independent jack/lead measurement, raw acquisition, or leakage/noise measurement is recorded in the repository.** (`V-07` is owner-confirmed compatibility.) |

## Open work in dependency order (A0.8 RC2 Phase 2D)

1. **Phase 2D integration & verification (COMPLETE locally; independent Phase 3 review next):** Integrated `R148 = 120R`, `JLC04161H-7628` `(stackup ...)`, 5-state mechanics, corrected TPS3702 release model (`4.8816 / 5.1116 V`), hardened validators, and docs; verified zero copper/Gerber/drill drift (`11/11` CAM files geometry-identical excluding timestamps, `447/447` protected copper unchanged).
2. **Remaining interface & CAM gates:** Close `V-08` (ESQ coupon/process), `V-09/USB-01` (two-way USB exclusion), `V-10` (standoff/gap/engagement), `GB-004` (provenance), and production-file CAM review before bare-PCB order release.
3. **Phase 4 procurement reconciliation:** Reconcile live DigiKey/Mouser/Alibaba/eBay carts against the `67`-line post-`R148` CAD BOM plus separate spares/coupons/trial standoffs (leaving historical `.xlsx` untouched).
4. **Post-order firmware implementation:** Implement A0.8 dual-slot firmware per `2B4/FIRMWARE_ADDENDUM.md` and `2C/PROTOTYPE_ROADMAP.md` §5, plus PC recorder updates (do **not** flash legacy A0.5 firmware).
5. **Dummy-fixture bench qualification:** Incoming inspection, coupons, straightedge jack mounting, `SLOT1`/`SLOT2`/`SOLO` assembly, `P-03/P-05/P-09` dip matrix, `START`/`DRDY` phase, noise, `REF`/`BIAS`, and Wi-Fi coupling tests. Qualified complete-system safety review precedes any person connection.

The [earlier detailed status](https://github.com/kamenzh/neuronics-eeg/blob/207644c6861b81567ae1ba0854afe0e5a8d1773a/docs/STATUS.md) preserves the revision comparisons and original migration scope.
