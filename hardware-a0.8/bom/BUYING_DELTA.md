# A0.8 RC2 (Phase 2D) two-board buying delta

> **Live cart reconciliation is deferred to Phase 4.** Do **not** modify or order directly from the historical RC1 workbook (`docs/procurement/a0.8-release/A0.8_RC1_cart_changes.xlsx`, `62` codes, `315` fitted parts). **ORDER HOLD / NO-GO** remains in force for purchasing and PCB fabrication.

## Post-`R148` CAD purchasing BOM counts (Phase 2D)

| Metric | A0.7 (historical) | A0.8 RC1 (historical) | A0.8 RC2 pre-`R148` | **A0.8 RC2 Phase 2D (post-`R148`)** |
| --- | ---: | ---: | ---: | ---: |
| Distinct fitted purchasing codes | `64` | `62` | `66` | **`67`** (`+1`) |
| `SLOT1` (base) fitted parts | — | — | `201` | **`201`** |
| `SLOT2` (expansion) fitted parts | — | — | `130` | **`130`** |
| 2-board stack total fitted (`SLOT1 + SLOT2`) | `310` | `315` | `331` | **`331`** |
| `SOLO` standalone fitted parts | — | — | `202` | **`202`** |
| Schematic / XML components (incl. 10 test points) | — | — | `220` | **`220`** |
| Nets | — | — | `151` | **`151`** |

*(Exact post-integration SHA-256 of regenerated 67-line `bom-a08-purchasing.csv`: `285e1a93cbd3b9b5ae1337966c5ab3f35d114c05f1240e77802f6eadd625f2c4`.)*

### Phase 2D delta (`R148: 82 Ω → 120 Ω`, `66 → 67` lines)

| MPN | Value / Pkg | `SLOT1` | `SLOT2` | `SOLO` | `12-ch` | Refs | Note |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| **`RC0603FR-0782RL`** | `82 Ω`, 1%, `0603` | `4 → 3` | `4 → 3` | `4 → 3` | `8 → 6` | `R146, R147, R149` | `R148` split out; `R146/147/149` stay `82 Ω`. |
| **`RC0603FR-07120RL`** *(NEW)* | `120 Ω`, 1%, `0603`, `0.1 W`, max h `0.55 mm` | `0 → 1` | `0 → 1` | `0 → 1` | `0 → 2` | `R148` | Drop-in `0603` replacement for `R148` (`ADC_RESET_N`) on all variants. Zero copper change. |

**Kitting & bag-separation rule (mandatory):** Keep **`RC0603FR-07120RL` (`0603 120R`)**, **`RC0603FR-0782RL` (`0603 82R`)**, and **`RC0805FR-0782RL` (`0805 82R`, `R144/R145`)** in strictly separate labeled bags.

Other unchanged damping lines: `R150 = 73.2 Ω` (`RC0603FR-0773R2L`, `0603`, qty `1/1/1/2`), `R151 = 47 Ω` (`RC0603FR-0747RL`, `0603`, qty `1/1/1/2`), `R41 = 100 Ω` (`RC0805FR-13100RL`, `0805`, qty `10/1/10/11` total `100R` line).

## Spares, coupons and trial mechanical items (SEPARATE from CAD BOM)

Do **not** mix these with the `67`-line CAD-generated `bom-a08-purchasing.csv`:

| Item | Order code / Spec | Qty (beyond 2-board stack) | Purpose / Gate |
| --- | --- | --- | --- |
| Spare `ESQ` 2×12 socket | `Samtec ESQ-112-13-G-D` | `+1` (+ spare PCB gauge/coupon) | **`V-08`** solder/wicking/perpendicularity process coupon before populating boards |
| Spare `ESQ` 2×6 socket | `Samtec ESQ-106-13-G-D` | `+1` (+ spare PCB gauge/coupon) | **`V-08`** solder/wicking/perpendicularity process coupon before populating boards |
| Spare `F1` PTC fuse | `Bourns MF-MSMF020/33X-2` | `+1` (or small spare strip) | `F1` soldering/reflow process qualification coupon |
| Optional `100 Ω` `0603` fallback | `Yageo RC0603FR-07100RL` | Bench strip (e.g. `5–10` pcs) | Optional `R148` A/B bench fallback (`0805` `RC0805FR-13100RL` is **NOT** footprint-compatible) |
| Trial standoff (`8 mm` stud) | `Würth 971120354` (`M3 × 12 ±0.20`, `8 ±0.20` stud, `AF 5.0`) | Trial lot (sort for `11.98–12.02 mm`) | **`V-10`** candidate vs `971120324` (`6 mm` stud, `AF 5.5`) baseline |

## Outside these CAD BOM lines

- **Touch-proof jacks & leads (`V-07`: `CLOSED — OWNER-CONFIRMED COMPATIBILITY`):** Sinelink `81000000040` / `850002-05` × `14` (Alibaba; `8` base + `6` expansion) and eBay `H88222-1.5` electrode leads (`2 × 10`). Retain incoming inspection, straightedge mounting, tab isolation, and assembled-board fit checks.
- **Mechanical & consumables:** `971120324` baseline / `971120354` trial standoffs, nuts/washers, `Ten20` paste, `6 × AA` cells/holder (battery hold active), owned `SW1` shunt, `ESP32-S3-Zero` (owned), protected harness/USB-exclusion carrier (`V-09/USB-01`), and bare PCB (JLCPCB, `5` pcs, `94.00 × 100.00 mm`, `1.60 mm` `JLC04161H-7628`, ENIG, green mask, tented vias — **after** CAM approval and release of holds).

---

## Historical RC1 delta vs A0.7 (preserved — superseded by RC2 above)

*Note: Figures below describe the historical **A0.8 RC1** snapshot (`315` fitted parts, `62` codes, `31` ICs) prior to RC2's `R144–R151` damping additions.* [Per-code historical RC1 CSV](buying-delta-a08.csv) · [Historical RC1 cart-change workbook](../../docs/procurement/a0.8-release/A0.8_RC1_cart_changes.xlsx)

| Change (RC1 vs A0.7) | Two-board quantity |
| --- | --- |
| EP supervisor `TPS3808G33MDBVREP`, `SN74LVC1G11` and 4-pin header removed (`TPS3808G01` now `U10`) | `−1` each |
| `U13` `TLV9021` → **`TLV9022` dual** + `R127/R128/R129` | `2` `TLV9022`, `2+2+2` resistors |
| `U21` `SN74LVC1G08` → **`SN74LVC1G97`**; `U15` `SN74LVC1G125` → **`SN74AUP1G125`** | `2` each |
| **`U22` `SN74LVC1G17`** base clock buffer + `R143` | `+1` |
| `U18` `TLV803EA30DBZR` pin map corrected (`1` GND, `2` RESET, `3` VDD) | `0` |
| `U11` `OPA376` → **`OPA388IDBVT`**, `C15` `15 → 22 pF`, `R96` `100 → 680 Ω` | `1` each |
| `U7` `TXU0204` replaces one `TXU0304` | `+1 / −1` |
| `C104` X7R → `C1210C226K3PACTU` X5R; pull-downs `39k → 36k`, `R86` `2.7k` | `2`, `14`, `+1` |

*(Historical RC1 price-comparison notes against December carts are preserved in the RC1 workbook and Git history; live prices/stock require fresh Phase 4 checkout verification.)*

[Base FIT/DNP](bom-a08-slot1-base.csv) · [Expansion FIT/DNP](bom-a08-slot2.csv) · [Standalone FIT/DNP](bom-a08-standalone.csv)
