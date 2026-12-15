# Review of Kamen's 12-channel carts (2026-12-11)

**Carts reviewed** (both conversation-reported; neither file is copied into the repository, and neither holds personal data):

- the DigiKey export `2026-12-11T093639.xlsx`: 39 lines, €128.34 ex VAT;
- the Mouser basket `Basket_Dec11_0937AM.xls`, 09:37: 3 lines, €85.49 ex VAT, delivery €0.00.

**Checked against:** the 12-ch plan in [A0.7_parts_budget.xlsx](A0.7_parts_budget.xlsx) and the pre-order sign-off checklist (`docs/reviews/a0.7-preorder-d697a82/PREORDER_SIGN_OFF_REPORT.md` §7.C, REV-06).

**Live checks** (lead, in-app incognito browser, 2026-12-11):

- the DigiKey BG TPS3808G01 family;
- FindChips for Mouser stock, 16:3x UTC.

## Verdict

**The two carts can't build a working 12-channel stack yet.**

- **Fitted parts missing:**
  - three fitted parts on the board: U12, the BAT54 diodes and the SW1 header;
  - the stack's V-08 coupon pair;
  - every off-board item needed to switch the board on, power it and stack it.
- **No assembly spares:** every passive is at its exact fitted count, so one lost or tombstoned 0805 part stops the build.
- **Added cost:** about **€38.75 ex VAT at DigiKey and €12.81 at Mouser**.
- **Estimated 12-ch total:** about **€419 incl. VAT** with the jacks, the boards and all fees, plus AA cells you buy locally. That is **within the €430 stretch**.

Mouser's real prices are a little below the aggregator leads in the plan:

| Part | Real Mouser price | Plan lead |
| --- | ---: | ---: |
| ADS1299-6PAG | €68.53 | €71.61 |
| ESQ-112 | €5.36 | €5.56 |
| ESQ-106 | €3.12 | €3.23 |

## 1. Add to Mouser: [carts/mouser_add-to-kamen-cart_12ch.csv](carts/mouser_add-to-kamen-cart_12ch.csv)

| Add | Qty | Why |
| --- | ---: | --- |
| `595-TPS3808G01DBVR` TPS3808G01DBVR | 2 | **U12, the exact part.** DigiKey has 0 and quotes 26 weeks. Mouser shows **16,966 in stock**, $2.35 at 1 (FindChips lead, USD). **No substitute is needed.** Qty 1 fitted + 1 spare (IC under €3). |
| `200-ESQ11213GD` ESQ-112-13-G-D | +1 (→ 3) | V-08 coupon. The pre-order review blocks the first real assembly until the solder process is qualified on a spare bare board with one ESQ-112 and one ESQ-106. Your 2 + 2 are exactly the fitted count for 12 ch. |
| `200-ESQ10613GD` ESQ-106-13-G-D | +1 (→ 3) | Same |

**Why not one of DigiKey's suggested substitutes:**
- **TPS3808G01DBVT:** the same die and the right choice if Mouser runs out, but it is 0 at DigiKey.
- **TPS3808G01QDBVRQ1:** the automotive grade. It is equivalent but also 0, and its only in-stock version is the 2 × 2 mm WSON package, which does not fit the SOT-23-6 pads.
- **PT7M3808G01TAEX (Diodes):** a "similar" part from a different manufacturer. Its threshold, hysteresis and accuracy would need re-checking against U12's 5.43–5.67 V trip calculation (R99 127 kΩ / R100 10 kΩ). It is also 0 in stock.
- **"-TP" / "XBLW" clones at LCSC:** not authorised TI parts, so they are excluded under the project's no-broker rule.

**Assembly warning (REV-17):** U10 (`TPS3808G33MDBVREP`) and U12 (`TPS3808G01DBVR`) share the same SOT-23-6 footprint, and the silkscreen has no reference designators. Swapping them gives the wrong thresholds. They now arrive from different shops, so keep them in labelled bags and read the package marking before placing each one.

## 2. Add to DigiKey: [carts/digikey_add-to-kamen-cart_12ch.csv](carts/digikey_add-to-kamen-cart_12ch.csv)

Import the file in DigiKey's BOM Manager. Its quantities are *additions* to your cart, bringing each line to the plan's 12-ch order quantity.

| Group | Lines | EUR ex VAT | What breaks without it |
| --- | --- | ---: | --- |
| **Fitted, missing** | L13 `BAT54,235` × 10 (7 fitted: D15, D17, D18, D19); L35 `61300211121` × 2 (SW1 header, 1 fitted) | 1.04 | D18 joins each module to `STACK_PG`. D17/D19 are part of the P-03 power-off gate. SW1 is the series power link: with no header the board never powers. |
| **SW1 shunt** | A-01 `60900213621` × 2 | 0.56 | SW1 open means no power (REV-06). |
| **Battery power** | A-02a `XHP-2` × 3, A-02b pre-crimped XH leads × 3, A-04a 6 × AA holder | 7.28 | No way to connect the pack to J12/J17. |
| **Stacking** | A-06g 12 mm standoffs × 4, A-06f 10 mm feet × 4, A-06c M3 nuts × 4 | 4.96 | The two boards can't be stacked at the designed ESQ height. Measure one standoff on arrival (V-10). |
| **Assembly spares** | +10 % (min +2) on every passive, +1 on each IC under €3, +1 Y1 | 21.23 | Required by the pre-order checklist §7.C. One dropped part, or a tombstoned or overheated one, stops the board. |
| **Y1 backup** | L45b Geyer `12.94672` × 2 | 2.14 | Your Y1 (SiT8008) is on backorder as a factory order. If it is late, the Geyer lets bench bring-up go ahead after a P-05 re-check. |
| **C15 / R70 / R71 tuning stock** | T-01 … T-08 | 1.54 | REV-14: the C15 trim needs 12 / 18 / 22 pF on hand. |
| **Total** | | **38.75** | |

**Not in the file:**
- **AA cells (A-04b):** buy them locally. DigiKey's battery page warns that free shipping may not apply to batteries.
- **ADS1299-6PAG:** you already have one at each shop.
- **U12:** it goes to Mouser, as in section 1.

**Already correct in your carts:**
- every other fitted quantity, so all lines not listed above match the 12-ch fitted count, and L29 even has one extra;
- the J11 box header `612014235121` (the shrouded Würth part REV-03 asked for);
- both B2B-XH-A headers;
- the substituted L01, L02 and L06;
- the ADS1299-**6**PAG (not the -4 or the 8-channel part);
- both ESQ strings exactly `-13-G-D`.

**L10** is still the KEMET ±20 % part (`C0805C106M3PAC7210`). This was flagged earlier and still needs your OK.

## 3. Totals after the additions (12 ch)

| Item | EUR ex VAT | EUR incl. VAT |
| --- | ---: | ---: |
| DigiKey: your cart €128.34 + additions €38.75 (free shipping, ≥ €75) | 167.09 | 200.51 |
| Mouser: your basket €85.49 + ESQ coupon pair €8.48 + 2 × TPS3808G01 ≈ €4.33 (free shipping) | 98.30 | 117.96 |
| Jacks (16 × EE-B04, AliExpress, with fees) | | 53.32 |
| Bare PCB × 5 (JLCPCB, ENIG, with fees; after V-07 only) | | 47.08 |
| **Total** | | **≈ €418.87** + local AA cells |

**Optional saving:** after the additions, DigiKey without the ADS would still be about €96 ex VAT, above its €75 free-shipping line. Moving the DigiKey ADS to Mouser (€68.53 instead of €70.95) saves about **€2.90 incl. VAT**, and both orders still ship free. Your one-ADS-per-shop split is no longer needed for free shipping.

## 4. Can you add a third board later (18 ch)?

**Yes.** A0.7 takes **at most three modules (18 channels)** without changing J11, which has three chip-select lines (architecture §1). You already have 5 bare boards.

**A slot-3 module needs:**
- 1 × ADS1299-6PAG (Mouser €68.53);
- 1 × ESQ-112-13-G-D + 1 × ESQ-106-13-G-D;
- 6 EE-B04 jacks;
- 4 × 12 mm standoffs;
- the small per-board parts: L01 ×7, L05 ×3, L06, L07 ×11, L08 ×5, L09 ×2, L10, L11 ×6, L13 ×3, L20 ×12, L24 ×4, L25 ×2, L28 ×2, L29 ×5, L30, L31, L33, L37 (TPS7A2450), L41 (TPS3702) and the slot-3 strap set S3 = R82 + R83 + R84.

**Cost and ordering:**
- The DigiKey small parts are **about €15 ex VAT if added to this order**, versus a separate later order that would fall under €75 and pay DigiKey's €25 fee.
- Mouser's ADS + ESQ pair (≈ €77) clears its own free-shipping line later.
- The marginal cost with everything bought together is about €130 incl. VAT (Budget sheet, Summary row 32).

**Before slot 3 can work:**
- A0.7 firmware that drives three chip-selects (REV-02: no A0.7 firmware exists yet).
- A scope check of the shared clock at the farthest ADC (REV-13).
- Bus-edge tuning at slot 3 (P-04).
- Re-running the P-03/P-05 power gates with three boards.

## 5. Phase 2 paste

Ten20 from a shop in Sofia for **€10, picked up**, as Kamen reported. Phase 2 (leads + paste) falls to **€43.42 / €63.19 / €63.19** (6/12/18 ch) on the Phase 2 sheet. Check that it is genuine Weaver Ten20 and note the jar size: the earlier reference was 114 g.

**Electrodes stay off people.**
