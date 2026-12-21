# A0.8 RC2 (Phase 3A) verification and order hold

> **[Phase 3A local engineering branch](../docs/reviews/a0.8-rc2/README.md) · ORDER HOLD / NO-GO.** Phase 2D CAD remains frozen. Use the Phase 3A action register and controlled order specification for unresolved work.

The current [shop specification](ORDER_SPECIFICATION.md) covers T2 and T3. The held bare archive differs from 2D only in Shop-notes.txt. The hand-assembly ZIP is unchanged. See the Phase 3A record for the C1–C6 drawing exception, Git checks and expected mechanical failures.

**A0.8 RC2 (Phase 3A) is an engineering candidate under ORDER HOLD / NO-GO.** Do **not** build superseded RC1 (`1c4f9fe6…`), the first A0.8 board (`7114dcc5…`, U18 pin error), or A0.7 (`9248e4f`, same U18 pin error). [Architecture](../docs/A0_8_ARCHITECTURE.md) · [Bench & assembly](BENCH.md) · [Buying delta](bom/BUYING_DELTA.md)

## Revision and post-integration hashes

| Item | SHA-256 / Value |
| --- | --- |
| [Routed PCB](kicad/neuronic_a08.kicad_pcb), exact bytes (Phase 2D post-`R148` + stackup) | `1365bfedbf29f49879dfc4fe4e62c9782c2524782c26dff8b3740b6e6f6dd529` *(pre-`R148` RC2 baseline: `9f188a80ca3ed951d7890868f440ca7f3d7e81b0467782d72ca73ade1374d17c`)* |
| Same PCB, CRLF folded to LF (manifest convention) | `9bac4b159f53cce45a0d02ac6ee876372addf55324aee4b43d0aa5bda89eeb3f` *(pre-`R148` RC2 baseline: `0029e79b42ecd6582be8405c62b74cd17a4590468c3607a28afda39b82c7ebb2`)* |
| `design-a08.json` / `interface-a08.json` | `971d301b856e69e79400e838b97a6121e9a68f7a82017d8143641b391b8f72dd` / `4e2ca0fdea2106e96e0f20d5ca7bedebc1a331d350cfa3a78030a42d92e9f5fc` |
| Schematic sheets (LF-normalized SHA-256, prefix) | guards `aa5e38fd`, inputs `cc42e307`, interface `882b4125`, marker `c2618440`, root `e11cf869`, power `3fbe6927`, stack `b1d65c7b` |
| [Bare-board review ZIP](fabrication/A0.8/Neuronic-A0.8-bare-board-review.zip) | `53e5c49ba7f780206a2c29d38a9943501aed2b87a3c34dc27498771fc042fba5` |
| [Hand-assembly ZIP](fabrication/A0.8/Neuronic-A0.8-hand-assembly.zip) | `43e2618ec5ace87e0ac33003d65ac5f0b2d27659c391d3e32b3dd56241a75c6e` |
| [Grouped purchasing BOM](bom/bom-a08-purchasing.csv) (`67` lines post-`R148`) | `285e1a93cbd3b9b5ae1337966c5ab3f35d114c05f1240e77802f6eadd625f2c4` |
| Zero-copper-change proof (`R148` `82R → 120R` + `JLC04161H-7628` stackup) | **PASS**: `2,953` tracks, `489` vias, `672` pads, `2` filled zones, `45` drawings `0` diffs; `447/447` protected copper unchanged (`0` added); `11/11` Gerber/drill files geometry-identical (identical excluding `CreationDate` timestamps; only `.gbrjob` & `Shop-notes.txt` changed) |

## Post-integration validator suite (Phase 3A)

Run all validators in a disposable clone. The table records the 3A checks alongside prior results.

| Check and tool | Pre-`R148` RC2 baseline (2C) | Phase 3A post-`R148` |
| --- | --- | --- |
| `check_fresh_a08.py` | `41/41` | **PASS `41/41`** |
| `check_erc_a08.py` | `0` errors, `0` warnings | **PASS `0/0`** (`4/4` justified ignored) |
| `check_a08_netlist.py` | `342/342` (`R148 = 82R`) | **PASS `342/342`** (`R148 = 120R / RC0603FR-07120RL`, `R146/147/149 = 82R`) |
| `test_netlist_a08.py` | `20/20` | **PASS `26/26`** (`1` pos + `25` negative mutants incl. stale `82R`/MPN & `R146/147/149`) |
| `check_padmap_a08.py` | `175/175` | **PASS `176/176`** (`GB-008` citations fixed) |
| `check_drc_a08.py` (as saved + zones refilled, parity) | `0/0/0/0/0` (both modes) | **PASS `2/2`** (`0/0/0/0/0/0` both modes) |
| `check_routing_a08.py` | `41/41` | **PASS `42/42`** (`In1.Cu = 0` tracks) |
| `check_placement_a08.py` | `30/30` | **PASS `30/30`** (fail-closed courtyards & DRC) |
| `check_mech_a08.py` | `32/32` | **5-state honest**: baseline `971120324` **exit `1`** (`5` active WC fails); sorted `971120354`+thin wrench **exit `2`** (`0` active fails, `13` open holds; `GB-007` slots + `0.55 mm` RC0603 verified) |
| `check_jlc_a08.py` | `21/21` (ref) | **PASS `31/31`** (incl. `JLC04161H-7628` stackup, ENIG, centerline, 4L PTH, all-text silk) |
| `bom_variants_a08.py --check` | `7/7` (`66` codes) | **PASS `7/7`** (`67` codes, `331` fitted: `201 + 130`; `202` SOLO) |
| check_candidate_a08.py / check_fab_a08.py | Historical 2D standalone 3/4 and 12/13 | Phase 3A Git 4/4 and 13/13. 146 pinned engineering files, 447 protected objects, 11 source hashes and independent raw board digest. |
| Mask screen (`489` vias, Gerbonara) | `0` open/near | **PASS `489` vias** (`y_flip=True`, `in_opening=0`, `within_0.15mm=0`) |

*(Note: Phase 2D replaced the legacy assumed-tolerance `32/32` mechanical check with the 5-state `check_mech_a08.py` using exact inch-derived Samtec ESQ dimensions and Würth ISO 2768-1m limits, and added the native KiCad `(stackup ...)` matching `JLC04161H-7628` `1.60 mm` ENIG so `.gbrjob` passes `G-006` while retaining `94.05 × 100.05 mm` stroked extent. Remaining open vendor/physical gates keep `ORDER HOLD / NO-GO` in force.)*

## Open holds and closure status

| ID / Gate | Status | Evidence / Required Action |
| --- | --- | --- |
| **V-07** (Sinelink `81000000040` / `850002-05` & `H88222-1.5` leads) | **`CLOSED — OWNER-CONFIRMED COMPATIBILITY`** | Kamen confirmed actual jack and electrode-lead compatibility is checked and acceptable. **No independent physical measurements claimed.** Do not reopen jack/lead selection without contradictory evidence. Retain incoming inspection, straightedge jack mounting, soldering, tab isolation, and assembled-board fit checks. |
| **V-08** (Samtec `ESQ` `J18`/`J19`) | **HOLD — OPEN** | Obtain controlled Samtec drawings/hand-solder profile, verify finished hole range, run spare-strip process coupon, never clip mating tails, check zero solder wicking. |
| **V-09 / USB-01** (USB physical exclusion) | **HOLD — OPEN** | Verify two-way mechanical exclusion: all controller power, ground, and signals (including `TP10`) disconnect before USB can mate, and inserted USB blocks docking. |
| **V-10** (standoffs, gap & tilt/twist) | **HOLD — OPEN** | Stock `971120324` (`6 mm` stud) has `−3 µm` worst-case fillet reserve and `−0.037 mm` lead; evaluate trial Würth `971120354` (`8 mm` stud), flat-anvil sorting (`11.98–12.02 mm` illustrative reading screen at U = 0.01 mm with 0.001 mm resolution), asymmetric captive guide fixture, and wrench clearance at `H1–J10`/`H4–J9`. |
| **P-03 / P-05 / P-09** (power, shutdown, dips) | **HOLD — OPEN** | Dummy-fixture bench qualification required (`BENCH.md`). Static `TPS3702` Note 2 clear thresholds: UV clear max `4.8816 V` (`+8.40 mV` margin to `4.890 V`), OV clear min `5.1116 V` (`+1.60 mV` margin to `5.110 V`). Dynamic delays (`TPS3702` `tpd(HL)=19 µs` typ, `TPS3808` `MR=1 ns` typ / `150 ns` typ, no MAX) are **unverified**; no physical measurements exist yet. |
| **Production-file CAM approval** | **HOLD — OPEN** | Confirm `JLC04161H-7628`, `1.60 mm`, ENIG, green mask, tented vias, `94.00 × 100.00 mm` centerline outline, isolated plated slots, `In2.Cu` `ADS_PWDN_N` pocket, `R145` acute cusps, and unchanged Phase 1B same-net features. |
| **GB-004 / GB-002** | **Local Git checks passed** | Held package 13/13 and candidate 4/4. Repeat on each freeze. Supplier release is separate. |
| **Battery hold / human use / auth** | **HOLD — OPEN** | **ORDER HOLD / NO-GO.** No purchasing, fabrication, assembly, powering, battery, or human/animal use authorized. |

## Historical RC1 verification record (2026-12-13 — preserved)

RC1 (PCB raw SHA-256 `1c4f9fe6a966bc9462174d05eb4b55768663a7850830e95adb25e9cd0df8f0a7`, LF `4827a20b…`, bare ZIP `c8ecff83…`, hand-assembly ZIP `3e6bbf61…`, RC1 purchasing BOM `b840592a…`, `62` codes, `315` fitted parts) passed KiCad `10.0.7` ERC (`0/0`), netlist `309/309`, pad map `175/175`, candidate `4/4`, DRC parity (`0/0/0/0/0`), routing `41/41` (`2,858` segments, `490` vias), placement `30/30`, mechanics `32/32`, release model, contact faults, BOM `7/7`, JLC `17/17`, and fab `10/10`. It kept `2,928` of `3,371` A0.7 records including `447` protected analog objects. That RC1 snapshot is superseded by RC2 (Phase 2D) above. The superseded first A0.8 board is archived at [superseded-A0.8-7114dcc5.zip](../docs/reviews/a0.8-release/superseded-A0.8-7114dcc5.zip).
