# A0.8 RC2 (Phase 3A) two-board buying delta

> **No current purchase recommendation. ORDER HOLD / NO-GO** remains in force for purchasing, bare-PCB fabrication, battery operation, and firmware release. [Section 3.1 of the order specification](../ORDER_SPECIFICATION.md) governs T2/T3. Record one accepted tolerance, with documented approval and fit evidence for any standard fallback. **Live cart reconciliation is deferred to Phase 4.** Do **not** modify or order directly from the historical RC1 workbook (`docs/procurement/a0.8-release/A0.8_RC1_cart_changes.xlsx`, `62` codes, `315` fitted parts).

## Post-`R148` CAD purchasing BOM counts (frozen from Phase 2D; unchanged in Phase 3A)

| Metric | A0.7 (historical) | A0.8 RC1 (historical) | A0.8 RC2 pre-`R148` | **A0.8 RC2 Phase 2D / 3A (post-`R148`)** |
| --- | ---: | ---: | ---: | ---: |
| Distinct fitted purchasing codes | `64` | `62` | `66` | **`67`** (`+1`) |
| `SLOT1` (base) fitted parts | — | — | `201` | **`201`** |
| `SLOT2` (expansion) fitted parts | — | — | `130` | **`130`** |
| 2-board stack total fitted (`SLOT1 + SLOT2`) | `310` | `315` | `331` | **`331`** |
| `SOLO` standalone fitted parts | — | — | `202` | **`202`** |
| Schematic / XML components (incl. 10 test points) | — | — | `220` | **`220`** |
| Nets | — | — | `151` | **`151`** |

*(Exact post-integration SHA-256 of regenerated 67-line `bom-a08-purchasing.csv`: `285e1a93cbd3b9b5ae1337966c5ab3f35d114c05f1240e77802f6eadd625f2c4`.)*

### Variant population & connector cross-check (P3-01 / P3-07)

- **`SLOT1` (`201` fitted / `9` DNP):** Fits `R80`, `R83`, `R114`; leaves `R81`, `R82`, `R84`, `R106`, `R107`, `R113` and permanent DNPs `R58`, `R72`, `R98` empty.
- **`SLOT2` (`130` fitted / `80` DNP):** Fits `R81`, `R82`, `R84`, `R106`, `R107`; omits 76 base-only parts including `J11`, `J12`, `J17`, `SW1`, `F1`, `D10`, `U4`, `U5`, `U7`, `U8`, `U10`, `U11`, `U22`, `Y1`, `R41`, `R101`, `R114`.
- **`SOLO` (`202` fitted / `8` DNP):** `SLOT1` plus temporary `R113` (`RC0805FR-071KL`, `1 kΩ`). Remove `R113` before stacking with `SLOT2`; the `331`-part fitted stack count is **not** modified.
- **`J12` & `J17` (`B2B-XH-A`, P3-01):** Both `J12` (`BATTERY_6AA`: pin 1 `VBAT_RAW`, pin 2 `GND`) and `J17` (`MARKER_BENCH_ONLY`: pin 1 `MARK_IN`, pin 2 `GND`) are **2-position `2.50 mm` JST XH headers (`B2B-XH-A`; qty `2` base/`SOLO`, `0` `SLOT2`, `2` 12-ch)**. Cross-check all mating harnesses against `B2B-XH-A` pin functions before any order; label `J12` and block `J17` with a removable blank during initial qualification.

### Phase 2D delta (`R148: 82 Ω → 120 Ω`, `66 → 67` lines)

| MPN | Value / Pkg | `SLOT1` | `SLOT2` | `SOLO` | `12-ch` | Refs | Note |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| **`RC0603FR-0782RL`** | `82 Ω`, 1%, `0603` | `4 → 3` | `4 → 3` | `4 → 3` | `8 → 6` | `R146, R147, R149` | `R148` split out; `R146/147/149` stay `82 Ω`. |
| **`RC0603FR-07120RL`** *(NEW)* | `120 Ω`, 1%, `0603`, `0.1 W`, max h `0.55 mm` | `0 → 1` | `0 → 1` | `0 → 1` | `0 → 2` | `R148` | Drop-in `0603` replacement for `R148` (`ADC_RESET_N`) on all variants. Zero copper change. |

**Kitting & bag-separation rule (mandatory):** Keep **`RC0603FR-07120RL` (`0603 120R`)**, **`RC0603FR-0782RL` (`0603 82R`)**, and **`RC0805FR-0782RL` (`0805 82R`, `R144/R145`)** in strictly separate labeled bags.

Other unchanged damping & pull-up lines: `R150 = 73.2 Ω` (`RC0603FR-0773R2L`, `0603`, qty `1/1/1/2`), `R151 = 47 Ω` (`RC0603FR-0747RL`, `0603`, qty `1/1/1/2`), `R41 = 100 Ω` (`RC0805FR-13100RL`, `0805`, qty `10/1/10/11` total `100R` line), `R101 = 10 kΩ` (`RC0805FR-0710KL`, `0805`, qty `15/4/15/19` total `10k` line).

## Spares, coupons, temporary qualification parts and trial mechanical items (SEPARATE from CAD BOM)

Do **not** mix these with the `67`-line CAD-generated `bom-a08-purchasing.csv` (`331` fitted stack count remains unchanged). **No current purchase recommendation** (`ORDER HOLD / NO-GO`):

| Item | Order code / Spec | Qty (beyond 2-board fitted stack) | Purpose / Gate |
| --- | --- | --- | --- |
| **Temporary `R113` (`SOLO` bring-up)** | `Yageo RC0805FR-071KL` (`1 kΩ`, 1%, `0805`) | **`+1` consumed** (`≥ 16` total consumed vs `15` fitted in stack, before normal spares) | **P3-07:** Fitted stack uses `15` (`8` `SLOT1` + `7` `SLOT2`; `SOLO` uses `9`). Allocate `+1` for temporary `R113` during `SOLO` testing, then remove and discard before stacking; preserves `331` fitted count. |
| **Separate `Y1` process coupon** | `SiTime SiT8008BIF11-33E-2.048000G` (or dedicated `2520` mechanical/dummy-footprint coupon matching `Oscillator_SiT8008_2520`) | **`+1`** (strictly separate from the `1` fitted base oscillator) | **P3-07:** Qualify `2520` solder/reflow profile on a coupon before populating the single flight `Y1`; verify `±20 ppm` code `1` and suffix `G` on the flight unit. |
| Spare `ESQ` 2×12 socket | `Samtec ESQ-112-13-G-D` | `+1` (+ spare PCB gauge/coupon) | **`V-08` / P3-04:** Solder/wicking/perpendicularity/dry-fit coupon before populating boards; resolve `.435"` vs `.535"`, resin/lead-wave conflict, and `0.025"` REF post geometry with Samtec before order. |
| Spare `ESQ` 2×6 socket | `Samtec ESQ-106-13-G-D` | `+1` (+ spare PCB gauge/coupon) | **`V-08` / P3-04:** Same coupon and Samtec verification gates. |
| Spare `F1` PTC fuse | `Bourns MF-MSMF020/33X-2` | `+1` (or small spare strip) | `F1` soldering/reflow process qualification coupon before populating base. |
| Optional `100 Ω` `0603` fallback | `Yageo RC0603FR-07100RL` | Bench strip (e.g. `5–10` pcs) | Optional `R148` A/B bench fallback (`0805` `RC0805FR-13100RL` is **NOT** footprint-compatible). |
| Conditional `13 kΩ` `0805` fallback | `13 kΩ ±1% 0805` (e.g. `Yageo RC0805FR-0713KL`) | Optional (`2–5` pcs) | Conditional `R101` fallback ONLY if TI mandates `R_eff ≥ 10 kΩ`. |
| Trial standoff (`8 mm` stud) & matching feet | `Würth 971120354` (`M3 × 12 ±0.20`, `8 ±0.20` stud, `Tli 8 ±0.20`, `AF 5.0`) + `971100354` feet | Trial lot (sort with validated `0 ≤ U < 0.03 mm`, e.g. `11.98–12.02 mm` at `U = 0.01 mm`) | **`V-10` / P3-05:** Candidate vs `971120324` (`6 mm` stud, `AF 5.5`) baseline. Sorting alone does not close `V-10` — must also verify local installed gaps (`11.803–12.210 mm`) at both ends of `J18`/`J19`. **Never mix `971100354` foot into `971120324` standoff (`−0.86 mm` bottom-out).** |
| `J12` power cable & `J17` blank | `JST XH` 2-pin (`2.50 mm`, e.g. `XHP-2` / `SXH-001T-P0.6`) + removable blocking blank | `1` labeled `J12` bench cable + `1` `J17` blank | **P3-01:** Prevents `VBAT` power plug mis-mating into `J17` (`MARK_IN`) during qualification. |

## Outside these CAD BOM lines

- **Touch-proof jacks & leads (`V-07`: `CLOSED — OWNER-CONFIRMED COMPATIBILITY`):** Sinelink `81000000040` / `850002-05` × `14` (Alibaba; `8` base + `6` expansion) and eBay `H88222-1.5` electrode leads (`2 × 10`). No independent physical measurements claimed; retain incoming inspection, straightedge mounting, soldering quality, tab isolation, and assembled-board fit checks.
- **Mechanical, bench-fixture & consumables:** `971120324` baseline / `971120354`+`971100354` trial standoffs, nuts/washers, thin insulated open-end wrench, `Ten20` paste (non-human/post-qualification only — human/animal connection prohibited on A0.8 RC2), `6 × AA` cells/holder (**independent Battery Operation Hold** — NOT authorized for initial bench bring-up; use protected current-limited bench supplies and dummy loads only), owned `SW1` shunt, owned `ESP32-S3-Zero`, protected bench harness & two-way mechanical USB-exclusion carrier (`V-09/USB-01`), and bare PCB (JLCPCB, `5` pcs, `94.00 × 100.00 mm` centerline, `1.60 mm` `JLC04161H-7628`, ENIG `1 µin`, green mask, white legend, tented vias, `16` floating plated slots retained as PTH, `T3 = 1.02 mm` (`36 ×`) and `T2 = 1.00 mm` (`4 ×`) with tighter `±0.05 mm` inquiry per **P3-04** and one recorded accepted finished-hole tolerance — **only after** written CAM approval, `GB-004` clean Git provenance, and release of all holds).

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
