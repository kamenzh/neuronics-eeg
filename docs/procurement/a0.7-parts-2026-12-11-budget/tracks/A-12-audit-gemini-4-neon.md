**VERDICT: AGREE with the workbook's 12-ch delivered total of €426.60 — independent recomputation: €426.60 (`€426.5952` incl. 20 % BG VAT, all shipping and import fees, and JLCPCB bare boards; diff vs `Summary!E13`: `€0.0000`).**

> **Audit scope & metadata:** Independent read-only file audit of `docs/procurement/a0.7-parts-2026-12-11-budget/A0.7_parts_budget.xlsx`, `carts/*`, `evidence-log.csv`, `seller-messages.md`, `tracks/*.md`, `docs/procurement/a0.7-parts-2026-12-10/quantities.csv`, and `hardware-a0.7/bom/bom-a07-slot*.csv` at commit `9248e4ffb870bda6a9f56426a7d55086bb69d47c` on branch `t3/a0-7-parts-sourcing` `[repo-verified]`. All 470 workbook formulas (none cached in the `.xlsx` XML) were parsed and evaluated directly from the OOXML sheets alongside an independent exact `Decimal` recomputation from raw input cells. No files other than this report were created or edited; no web browsing or git writes occurred.
>
> **Budget cap check:** At **€426.60**, the default 12-ch plan exceeds the **€400** hard cap by **€26.60**, sits inside the **€430** 12-ch stretch with **€3.40** headroom, and drops to **€396.31** (`Budget!C32`; exact unrounded levers **€396.30**) if decisions **D-1 to D-5** are accepted. Without the JLCPCB bare boards (`Summary!E14`), 12 ch is **€379.51**.

---

## 1. Independent Recomputation per Shipment (12-Channel Build)

Recomputed directly from raw `Order 12ch × Unit 12ch` across all 66 line rows (`BOM order!5:51`, `Additions and mechanical!5:12`, `Tuning stock!5:14`, `PCB (bare boards)!5:5`) and the inputs on `Logistics!C4:C18` (`VAT = 20 %`, `ECB = 1.0855 USD/EUR`, `DigiKey ≥ €75 / €25`, `Mouser > €75 / €25`, `duty = €3`, `UHF = €2`, `BG Posts H7 = €2.70`, `VAT on duty+UHF = 1`) `[calculated]`:

| Shipment (12 ch) | Line rows / SKUs | Goods ex VAT (€) | Goods incl. 20 % VAT (€) | Freight ex VAT (€) | VAT on freight (€) | Import fees incl. VAT on duty+UHF (€) | Ship + fees incl. VAT (€) | **Delivered total incl. VAT (€)** | Free-ship / import check |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **1. DigiKey BG** | 59 rows / 56 SKUs | 102.21 *(102.2140)* | 122.66 *(122.6568)* | 0.00 | 0.00 | 0.00 | 0.00 | **122.66** *(122.6568)* | `€102.21 ≥ €75` → free DDP |
| **2. Mouser BG** | 3 rows / 3 SKUs (2× ADS1299-6 + 3× ESQ-112 + 3× ESQ-106) | 169.61 *(169.6134)* | 203.54 *(203.5360)* | 0.00 | 0.00 | 0.00 | 0.00 | **203.54** *(203.5360)* | `€169.61 > €75` → free DDP *(leads)* |
| **3. AliExpress (Ymslife Store)** | 1 row / 1 SKU (16× EE-B04 `black 1pcs`) | 33.20 *(33.2000)* | 39.84 *(39.8400)* | 3.98 *(3.9833)* | 0.80 *(0.7967)* | 8.70 *(8.7000)* | 13.48 *(13.4800)* | **53.32** *(53.3200)* | `€33.20 ≤ €150`, 1 cat; freight `€4.78` incl. VAT |
| **4. JLCPCB (bare boards, est.)** | 1 row / 5 pcs ENIG + Confirm ($26.75) | 24.64 *(24.6430)* | 29.57 *(29.5716)* | 7.34 *(7.3422)* | 1.47 *(1.4684)* | 8.70 *(8.7000)* | 17.51 *(17.5107)* | **47.08** *(47.0823)* | `€24.64 ≤ €150`, 1 cat; freight `$7.97` ex VAT |
| **TOTAL (incl. PCB)** | **64 active rows / 4 parcels** | **329.67** *(329.6704)* | **395.60** *(395.6045)* | **11.33** *(11.3256)* | **2.27** *(2.2651)* | **17.40** *(17.4000)* | **30.99** *(30.9907)* | **426.60** *(426.5952)* | Matches `Summary!E13 = €426.5952` (`Δ = €0.0000`) |
| *Subtotal without PCB* | *63 active rows / 3 parcels* | *305.03* *(305.0274)* | *366.03* *(366.0328)* | *3.98* *(3.9833)* | *0.80* *(0.7967)* | *8.70* *(8.7000)* | *13.48* *(13.4800)* | ***379.51*** *(379.5128)* | Matches `Summary!E14 = €379.5128` (`Δ = €0.0000`) |

*(Rows with `Order 12ch = 0`: `BOM order` row 40 `L36` DigiKey ADS1299-6PAG — moved to row 41 `L36-M` at Mouser. Total rows across the 4 line sheets = 66, of which 65 have positive 12-ch qty, including 59 DigiKey rows merged into 56 unique SKUs via `L24+T-07`, `L27+T-04`, and `L31+T-09+T-10`. Category sums also match `Summary!D7:E11` to `€0.0000`: PCB components `€287.7254` ex / `€345.2704` incl., Required additions `€15.5000` / `€18.6000`, Tuning stock `€1.8020` / `€2.1624`, Bare PCB `€24.6430` / `€29.5716`.)*

### Non-EU Import & Double-Counting Verification (12 ch)
- **JLCPCB €2 UHF:** **Not double-counted.** `PCB (bare boards)!X5:Z5` contains only the fab quote (`$26.75 / 1.0855 = €24.6430`), and `Logistics!I26` contains only Global Standard Direct Line freight (`$7.97 / 1.0855 = €7.3422`). The €2 UHF that JLCPCB collects at checkout is counted **once** inside `Logistics!N26`: `(€3.00 duty + €2.00 UHF) × 1.20 + €2.70 BG Posts H7 = €8.70`. Total JLCPCB delivered = `€29.5716 + €8.8107 + €8.7000 = €47.0823`, matching Track B-L's `€47.08` `[repo-verified tracks/B-L-logistics-pcb-gemini-4-neon.md:188,194]`.
- **AliExpress VAT on goods & freight:** **Not double-counted.** Goods enter ex VAT (`€2.49 / 1.20 = €2.075` in `BOM order!Y19`) and multiply by `1.20` on `Summary` (`€39.84`). Freight (`Logistics!C14 = €4.78` incl. VAT) is divided by `1.20` in `Logistics!I25` (`€3.9833`) and multiplied back by `1.20` in `Logistics!Q25` (`€4.7800 + €8.7000 = €13.4800`).
- **Cross-shipment duplication:** **None.** Every line row has exactly one `Seller` (`K` column) matching one of the four `Logistics!C23:C26` rows, and every `Category` (`I` column) matches one of the four `Summary!A7:A10` categories; zero rows sit outside `SUMIFS` ranges. `ADS1299-6PAG` is `0` at DigiKey (`BOM order!V40`) and `2` at Mouser (`BOM order!V41`).

---

## 2. Brief Check of 6-Channel and 18-Channel Builds (Steps 1–2)

| Build & Shipment | Goods ex VAT (€) | Goods incl. VAT (€) | Freight ex VAT (€) | VAT on freight (€) | Import fees (€) | Ship + fees incl. VAT (€) | **Delivered total (€)** | Threshold / workbook diff |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **6 ch — DigiKey BG** | 157.74 *(157.7350)* | 189.28 | 0.00 | 0.00 | 0.00 | 0.00 | **189.28** | `≥ €75` free DDP (incl. 1× ADS) |
| **6 ch — Mouser BG** | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | **0.00** | No parcel (`0` ESQ, `0` ADS) |
| **6 ch — AliExpress (10 jacks)** | 20.75 | 24.90 | 3.62 *(3.6167)* | 0.72 *(0.7233)* | 8.70 | 13.04 | **37.94** | `€20.75 ≤ €150`, freight `€4.34` incl. |
| **6 ch — JLCPCB (5 PCBs)** | 24.64 | 29.57 | 7.34 *(7.3422)* | 1.47 *(1.4684)* | 8.70 | 17.51 | **47.08** | `€24.64 ≤ €150`, freight `$7.97` ex |
| **6 ch TOTAL (3 parcels)** | **203.13** *(203.1280)* | **243.75** *(243.7536)* | **10.96** *(10.9589)* | **2.19** *(2.1918)* | **17.40** | **30.55** *(30.5507)* | **274.30** *(274.3043)* | Matches `Summary!C13` (`Δ = €0.0000`); fits `≤ €400` (`+€125.70`) |
| **18 ch — DigiKey BG** | 117.18 *(117.1810)* | 140.62 | 0.00 | 0.00 | 0.00 | 0.00 | **140.62** | `≥ €75` free DDP |
| **18 ch — Mouser BG** | 250.02 *(250.0212)* | 300.03 | 0.00 | 0.00 | 0.00 | 0.00 | **300.03** | `> €75` free DDP *(see Finding W-3 re $0.90 insurance)* |
| **18 ch — AliExpress (22 jacks)** | 45.65 | 54.78 | 4.34 *(4.3417)* | 0.87 *(0.8683)* | 8.70 | 13.91 | **68.69** | `€45.65 ≤ €150`, freight `€5.21` incl. |
| **18 ch — JLCPCB (5 PCBs)** | 24.64 | 29.57 | 7.34 *(7.3422)* | 1.47 *(1.4684)* | 8.70 | 17.51 | **47.08** | `€24.64 ≤ €150`, freight `$7.97` ex |
| **18 ch TOTAL (4 parcels)** | **437.50** *(437.4952)* | **524.99** *(524.9942)* | **11.68** *(11.6839)* | **2.34** *(2.3368)* | **17.40** | **31.42** *(31.4207)* | **556.41** *(556.4149)* | Matches `Summary!G13` (`Δ = €0.0000`); over `€400` by `€156.41` |

*(Without PCB: 6 ch `Summary!C14 = €227.22`, 18 ch `Summary!G14 = €509.33` — both match independent recomputation to `€0.0000`.)*

---

## 3. Verification Summary of Carts, Quantities, and Price Breaks

- **Carts (Step 3) — PASS:**
  - `carts/digikey_bom-manager_12ch.csv`: **56 unique SKUs** match all 59 active DigiKey line rows across `BOM order`, `Additions and mechanical`, and `Tuning stock` with exact merged quantities (`L24+T-07 = 23+2 = 25`, `L27+T-04 = 8+2 = 10`, `L31+T-09+T-10 = 6+2+2 = 10`), exact MPNs, zero missing lines, zero duplicates, and **no `ADS1299-6PAG`**.
  - `carts/mouser_bom-upload_12ch.csv`: **3 unique SKUs** (`200-ESQ11213GD` ×3, `200-ESQ10613GD` ×3, `595-ADS1299-6PAG` ×2) match `BOM order` rows 22, 23, and 41 exactly. `ADS1299-6PAG` is bought **exactly twice** for 12 ch.
  - `carts/aliexpress_order-list_12ch.csv`: `EE-B04 (black 1pcs)` ×**16** matches `BOM order!V19`.
  - 6-ch and 18-ch carts (`digikey_bom-manager_{6,18}ch.csv`, `mouser_bom-upload_18ch.csv`, `aliexpress_order-list_{6,18}ch.csv`) also match 1-to-1 with zero mismatches.
- **Price breaks & tiers — PASS:** Every DigiKey unit price in `X:Z` matches the stated tier in column `P` at the merged SKU quantity; all 24 quantity bumps above minimum (`L01` 6ch, `L05` 12ch, `L07` 18ch, `L09` 18ch, `L13` 12ch, `L22/L23/L27/L30` all, `L24` 12ch, `L25` 6/12ch, `L28` 12/18ch, `L29` 6ch, `L31` 6ch) strictly lower total line cost, and zero price-break savings were missed.
- **Fitted counts vs CAD slot BOMs — PASS:** Checked `BOM order!Q5:S51` against `hardware-a0.7/bom/bom-a07-slot{1-base,2,3}.csv` (`Fit == FIT`). Every MPN matches across 6/12/18 ch except `L18`/`L19` at 6 ch, which intentionally drop from `1` to `0` per `common.md:53` ("6 ch: no ESQ pair").
- **Quantity rules (`common.md:49-54`) — PASS with two warnings (see W-2):**
  - No spare ADS1299-6 (`1 / 2 / 3` ordered = fitted) — PASS.
  - Passives (`L01–L10`, `L20–L34`) and discretes (`L11–L14`) all meet or exceed `fitted + max(2, ceil(0.10 × fitted))` — PASS.
  - Jacks (`L15`): `10 / 16 / 22` = `fitted (8 / 14 / 20) + 2` — PASS.
  - ESQ (`L18`, `L19`): `0 / 3 / 4` (`2 fitted + 1 V-08 coupon` at 12 ch; `3 + 1` at 18 ch) — PASS.
  - ICs under €3: `L37`, `L38`, `L39`, `L40`, `L44`, `L45` are all `≤ €2.24` incl. VAT and correctly get `+1`; `L42` (€8.01 ex) and `L43` (€3.24 ex) correctly get `+0`; **`L41` (€2.59 ex / €3.11 incl.) and `L45b` (qty 2) are flagged in Finding W-2**.

---

## 4. Findings

### Errors

#### E-1 (`error`) — Unwired editable input cell `Logistics!C17` (`Y1 factory-order extra freight`)
- **Reference:** `Logistics!C17`, `Logistics!H23:J23` (compare `Logistics!A2`, `Logistics!B36`).
- **Evidence:** `Logistics!C17` is presented as a yellow editable input (`"Y1 factory-order extra freight (EUR ex VAT) — ASSUMED"`, currently `0`), with `Logistics!A2` stating *"Yellow cells are ASSUMED or editable inputs; replace them with the checkout figure before paying. Everything else is a formula."* Searching all 470 formulas across all 12 sheets finds **zero references to `C17`**. `Logistics!H23:J23` evaluate only `=IF(E23=0,0,IF(E23>=Logistics!$C$6,0,Logistics!$C$7))` (and `F23`/`G23`).
- **Impact:** Zero effect while `C17 = 0`, so `€426.60` is unaffected today. However, if DigiKey assesses a separate delivery fee (e.g., €25 ex / €30 incl. VAT) when shipping the factory-order SiT8008 (`L45`) later and the buyer replaces `0` in `Logistics!C17`, no total in `Logistics`, `Summary`, or `Budget` will update. Fix: add `+IF(E23>0,Logistics!$C$17,0)` (and `F23`/`G23`) to `Logistics!H23:J23`.

#### E-2 (`error`) — "Ex VAT" delivered totals on `Summary` include VAT on non-EU import fees
- **Reference:** `Summary!B12`, `D12`, `F12`, `B13`, `D13`, `F13`; `Logistics!E32:G32`, `M25:O26`.
- **Evidence:** Columns `B`, `D`, and `F` on `Summary` are labelled `"6 ch ex VAT"`, `"12 ch ex VAT"`, and `"18 ch ex VAT"`. Row 12 defines `Summary!D12 = Logistics!F30 + Logistics!F32 = €11.3256 + €17.4000 = €28.7256`, making `Summary!D13 = €358.40`. Yet `Logistics!N25` and `N26` (summed into `Logistics!F32 = €17.40`) each compute `($L25*$C$10+$C$11)*(1+$C$18*$C$4)+$C$12 = (€3 + €2) × 1.20 + €2.70 = €8.70` — explicitly embedding **`€1.00` per parcel (`€2.00` total) of 20 % import VAT on the €3 duty + €2 UHF** (and `€2.70` is BG Posts' consumer tariff, not stripped of VAT). Consequently, `Summary!E12 − Summary!D12 = €2.2651` reflects only VAT on freight (`Logistics!F31`), while `€2.00` of import-fee VAT is misclassified into the "ex VAT" column.
- **Impact:** Does **not** affect or double-count the VAT-inclusive delivered totals (`Summary!C13 = €274.30`, `E13 = €426.60`, `G13 = €556.41`), which correctly sum `(goods + freight) × 1.20 + €17.40`. It overstates the reported "ex VAT" delivered totals (`Summary!B13`, `D13`, `F13`) by **€2.00** (e.g., 12 ch `€358.40` vs `€356.40` excluding VAT on duty+UHF, or `€355.50` if BG Posts' €2.70×2 also embeds 20 % VAT).

---

### Warnings

#### W-1 (`warning`) — Staged-path formulas (`Budget!B37` and `Budget!B39`) have a €0.79 ADC switch artifact and understate standalone DigiKey re-order prices
- **Reference:** `Budget!B37`, `B38`, `B39`, `B40`, `C37`.
- **Evidence:**
  1. **+€0.79 ADC switch artifact in Step B (`Budget!B37 = €194.89`, `A+B = €469.20`):** The goods term `Summary!E11 − Summary!C11` computes `(2 × €71.61 − 1 × €70.95) × 1.20 = €86.72` for the second ADS1299-6PAG, even though Step A already bought board 1's ADC at DigiKey (€70.95) and Step B buys only **1** ADC at Mouser (`€71.61 × 1.20 = €85.93`, **€0.79** less).
  2. **Price-break loss on standalone later DigiKey orders (understates Step B and Step C):** Using `E11 − C11` and `G11 − E11` prices incremental DigiKey parts at the *combined* 12-ch / 18-ch volume breaks rather than standalone order tiers (e.g., Step B `L05` marginal is only `€0.25` ex VAT for +4 pcs because 10 pcs hit the 10-break, whereas buying 4 pcs later costs `4 × €0.87 = €3.48` ex VAT; Step C `L09` marginal is `€0.43` ex VAT for +4 pcs vs `4 × €1.16 = €4.64` ex VAT standalone; plus `L01`, `L08`, `L11`, `L13`, `L24`, `L28`, `L29`, `L31`).
     - Re-pricing exact incremental order deltas (`q12 − q6`, `q18 − q12`) at standalone DigiKey tiers gives `€25.79` vs formula `€18.51` (**+€7.28** incl. VAT) in Step B, and `€27.56` vs `€17.96` (**+€9.60** incl. VAT) in Step C.
     - Even reusing leftover spares from the first order (buying only `max(0, min_req_next − q_prev)` at optimal standalone DigiKey tiers) gives `€24.33` (**+€5.81** incl. VAT) in Step B and `€23.21` (**+€5.25** incl. VAT) in Step C.
     - Net of the `-€0.79` ADC artifact, Step B (`Budget!B37`) is understated by roughly **€5.02–€6.49** incl. VAT if DigiKey is used separately (though operationally, adding those ~€20 of slot-2 parts to Step B's already-free `€98.00` Mouser order would avoid DigiKey's €30 fee altogether).
  3. **Hardcoded Mouser threshold omission in `Budget!B37`:** Unlike `Budget!B39`, `Budget!B37` has no `IF(...<Logistics!$C$8,...)` guard for Mouser. At current inputs, Step B Mouser goods (`1× ADS + 3× ESQ-112 + 3× ESQ-106`) = `€98.00` ex VAT (`> €75`), so the fee is indeed €0 today, but `B37` will not react if `Logistics!C8` is raised above €98.
  4. **Jack freight proxy:** Both `B37` and `B39` use `Logistics!$C$13` (`€4.34`, the 10-pc freight) for a 6-jack follow-up parcel (conservative and reasonable given 6-pc shipping was not read; `B38 − B9 = €42.60` correctly reflects `€30 DK + €8.70 import + (€4.34 + €4.34 − €4.78)` freight).

#### W-2 (`warning`) — Ambiguity on the "ICs under €3" threshold (`L41`) and undocumented qty 2 on `L45b` (Geyer backup)
- **Reference:** `BOM order` row 46 (`L41`), row 51 (`L45b`); `tracks/briefs/common.md:3,40,51`; `tracks/B-D-ics-distributors-claude-opus-5-5.md:37,60,137,172`.
- **Evidence:**
  1. **`L41` (`TPS3702CX50DDCR`, U9):** Costs **€2.59 ex VAT**, which is **€3.11 incl. 20 % VAT**. `BOM order` row 46 assigns a `+1` spare (`order = 2 / 3 / 4` for `1 / 2 / 3` fitted), applying the `< €3` cutoff ex VAT (matching Track B-D). Because `common.md:51` does not state whether `€3` is ex VAT or incl. VAT (while `common.md:3` requires end figures incl. 20 % VAT), this is the one borderline IC: if `< €3` meant incl. VAT, dropping the 1 spare saves **€3.11 incl. VAT** (reducing 12 ch to **€423.49**).
  2. **`L45b` (`12.94672`, Geyer bench backup):** `BOM order` row 51 orders **2 pcs** (`€2.14` ex / `€2.57` incl. VAT) for all builds while leaving `Fitted` (`Q51:S51`) and `Attrition rule` (`T51`) blank. `L45` (exact SiT8008) already carries `1 + 1 = 2`, and Track B-D priced the Geyer backup at **`1 (optional)`** (`€1.07` ex / `€1.28` incl.). Carrying qty 2 from the 2026-12-10 workbook is defensible as a spare for the backup oscillator, but adds €1.28–€2.57 incl. VAT without an explicit rule in `Q51:T51`.

#### W-3 (`warning`) — Unverified Mouser leads (47.7 % of 12-ch total), omitted 18-ch Mouser insurance surcharge, and checkout-sensitive shipping assumptions
- **Reference:** `BOM order` rows 22–23 & 41; `Additions and mechanical` row 11 (`A-04b`); `Logistics!C8:C9`, `H24:J24`, `F24`, `G24`; `Evidence log` `EV-B06..B08`, `EV-B14`; `tracks/B-L-logistics-pcb-gemini-4-neon.md:66,74-75`; `tracks/B-D-ics-distributors-claude-opus-5-5.md:204`.
- **Evidence:**
  1. **Mouser figures (`€203.54` incl. VAT at 12 ch) are aggregator leads only** (`mouser.bg` blocked by PerimeterX; no API key used). In addition, `L36-M` (`€71.61`) uses FindChips' internal EUR conversion (~`1.0776 USD/EUR`), whereas `L18`/`L19` (`$6.04`/`$3.51`) convert USD via the ECB rate `1.0855`.
  2. **18-ch Mouser insurance surcharge omitted:** Per `B-L:66`, Mouser charges `$0.90` insurance on orders `≥ $200` (plus `$0.90` per additional `$100`, waivable via support). At 12 ch, Mouser is `€169.61 × 1.0855 = $184.12` (`< $200`, €0 surcharge); at **18 ch**, Mouser is `€250.02 × 1.0855 = $271.40` (`≥ $200`), adding **`$0.90` (`€0.83` ex / `€0.99` incl. VAT)** unless waived.
  3. **Mouser threshold operator (`>` vs `>=`):** `mouser.bg` states *"over €75"* (`>`), assumed ex VAT; `Logistics!H24:J24` uses `>=Logistics!$C$8` (and `Budget!B39` uses `<Logistics!$C$8`). Harmless at current subtotals (`€0 / €169.61 / €250.02`), but inconsistent with strict `>` at the exact boundary.
  4. **DDP & > €150 parcels:** DigiKey 6 ch (`€157.74` ex VAT) and Mouser 12/18 ch (`€169.61` / `€250.02` ex VAT) exceed the €150 threshold; both rely on seller **DDP** at checkout (select UPS/FedEx, not DHL CPT, on DigiKey; confirm `A-04b` AA cells do not trigger a DigiKey shipping surcharge — deleting `A-04b` (`€2.70` ex) still leaves DigiKey 12 ch at `€99.51 ≥ €75`). Both non-EU parcels (AliExpress `€20.75/€33.20/€45.65`, JLCPCB `€24.64`) stay well under €150 across all builds.

---

### Notes

#### N-1 (`note`) — Budget levers (`D-1` to `D-5`) and `Budget!C32` arithmetic verified (1-cent rounding difference only; DigiKey stays above €75)
- **Reference:** `Budget!B26:D32`; `tracks/B-L-logistics-pcb-gemini-4-neon.md:193-194`; `tracks/B-P-passives-connectors-claude-opus-5-5.md:30-31,44-45,48-49`.
- **Evidence:** All six levers are hardcoded EUR incl. VAT values that match independent recomputation to the cent:
  - `D-1` (ENIG → LF HASL, `$12.50 / 1.0855 × 1.20`): exact `€13.8185` vs hardcoded `13.82`.
  - `D-2` (`L05` KEMET → Taiyo Yuden `TMK212AB7475KG-T`): 6/12/18 ch exact `€4.7040 / €5.0040 / €6.0048` vs `4.70 / 5.00 / 6.00`.
  - `D-3` (`L09` KEMET → Samsung `CL32B226KAJNNNE`): 6/12/18 ch exact `€2.2080 / €3.3120 / €3.6360` vs `2.21 / 3.31 / 3.64`.
  - `D-4` (`L10` KEMET → Cal-Chip `GMC21X7R106K25NT`): 6/12/18 ch exact `€0.7560 / €1.0080 / €1.2600` vs `0.76 / 1.01 / 1.26`.
  - `D-5` (JLCPCB promo freight `$7.97 → $1.50`, `$6.47 / 1.0855 × 1.20`): exact `€7.1525` vs `7.15`.
  - `D-6` (faster YMS LIFE jacks, `1005003993455645` vs `1005004050428720` using B-J's higher shipping): 6/12/18 ch exact `-€4.05 / -€6.48 / -€8.91` vs `-4.05 / -6.48 / -8.91`.
  - **Sum & threshold check:** `SUM(C26:C30) = €30.29` vs exact `€30.2950`, yielding `Budget!C32 = €426.5952 − €30.29 = €396.3052` (**€396.31**) vs exact unrounded **€396.30** (`€396.3002`) — a 1-cent rounding delta. Taking `D-2..D-4` reduces DigiKey 12-ch goods ex VAT by `€7.77` (`€102.2140 → €94.4440`), staying **€19.44 above** DigiKey's €75 free-shipping line.

#### N-2 (`note`) — Workbook stores zero cached formula values
- **Reference:** All 470 formula cells in `A0.7_parts_budget.xlsx`.
- **Evidence:** Every formula cell lacks a cached `<v>` value in the XML (`openpyxl` write without Excel/LibreOffice recalculation). Excel/LibreOffice recalculate on open, but `openpyxl(..., data_only=True)` and preview tools that rely on cached values will read blanks/nulls until the workbook is opened and saved in a spreadsheet engine.

#### N-3 (`note`) — Minor cross-sheet display & reference inconsistencies (no effect on 12-ch total)
- **Reference:** `Budget!G8, G10`; `Alternatives!C16`; `Phase 2 electrodes!H5:J5, H12:J12`; `Add-ons!G7, H9:J9`; `Additions and mechanical` row 7 (`A-02b`); `carts/mouser_price-check_*.csv`.
- **Evidence:**
  1. `Budget!G8` and `G10` reuse the 12-ch stretch formula (`IF(B<=400,...,IF(B<=430,"OVER €400, within €430 stretch","OVER"))`) although `Budget!A2` restricts the €430 stretch to 12 ch only (currently harmless since `6 ch = €274.30` and `18 ch = €556.41`).
  2. `Alternatives!C16` states `"≈ €52 incl. fees"` (from `B-J`'s `€51.75` using the old `€1.53` BG Posts fee and no VAT on UHF), whereas the workbook's own 12-ch delivered jack cost (`BOM order!AB19 × 1.20 + Logistics!Q25`) is **€53.32**.
  3. `Phase 2 electrodes` live row `P2-01` (`H5:J5`) uses `€8.70` import fees (`€63.45` / `€83.22` total), whereas hardcoded baseline `Sino-k + Mindfield` (`H12:J12 = €84.11 / €117.26`) was copied from `B-E` using `€6.53` import fees (a `€2.17` basis mismatch).
  4. `Add-ons!G7` (`O-04`) hardcodes `8.7978` instead of `=(6.04+3.51)/Logistics!$C$5` (`8.797789`); `Add-ons!H9:J9` (`O-06`, +2 fit-test jacks = `€4.98`) omits the ~`€0.14` incremental AliExpress freight per `B-J:102-103`.
  5. `Additions and mechanical` row 7 (`A-02b`) kept `ASXHSXH22K305` (305 mm, `€0.83`) instead of Track `B-P`'s rule-compliant `ASXHSXH22K152` (152 mm, `€0.71`), forgoing a small `€0.36 ex / €0.43 incl. VAT` saving (acceptable if longer pigtails are preferred).
  6. `carts/mouser_price-check_{6,12,18}ch.csv` are whole-BOM price-check upload helpers (separate from `mouser_bom-upload_12ch.csv`); they intentionally use exact BOM MPNs (`TPS3808G33DBVR` ×2, `OPA376AIDBVR` ×2), un-bumped minimum quantities, and include deferred `A-05` (`M3AAA-1406J`).
