# Track S-D: Electrode and Electrode-Connector Engineering Research (A0.7)

- **Run ID:** `S-D-electrodes-run1-gemini-4-neon` (independent run; read-only)
- **Date / UTC window:** `2026-12-10T18:00Z` – `2026-12-10T18:18Z`
- **Repository baseline inspected:** branch `t3/a0-7-parts-sourcing`, HEAD `9248e4ffb870bda6a9f56426a7d55086bb69d47c` (with pre-order sign-off baseline `d697a82ece1c3616b0399901e335458a3846b3a7` in `docs/reviews/a0.7-preorder-d697a82/PREORDER_SIGN_OFF_REPORT.md`) `[repo-verified]`
- **FX reference rates:** European Central Bank daily reference rates dated **2026-12-10** (fetched `2026-12-10T18:02Z` from `https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml`):
  - `1 EUR = 1.0855 USD` (`1 USD = 0.92123 EUR`)
  - `1 EUR = 7.2427 CNY` (`1 CNY = 0.13807 EUR`)
  - `1 EUR = 0.83418 GBP` (`1 GBP = 1.19878 EUR`)
- **VAT rate used:** **20 %** standard Bulgarian VAT (confirmed live on TME Bulgaria road transport pricing `€6.90 net` / `€8.28 gross`, `8.28 / 6.90 = 1.200`, at `2026-12-10T18:11Z`) `[seller-listed https://www.tme.eu/bg/en/how-to-buy/7482/naczin-i-razhodi-za-transport-28/]`.

> **Safety statement:** Electrodes are bought for bench tests with dummy sources and future use; nothing is connected to a person on this unqualified assembly. `[repo-verified AGENTS.md]`

---

## 1. Executive Comparison and Recommendation

### 1.1 Options Comparison Table

All totals below are **EUR incl. 20 % Bulgarian VAT**, delivered to Bulgaria (see §4 Q8 for full itemized arithmetic, parts-only subtotals vs standalone shipping/customs, and bundled-order sensitivity).

| Option | Board Connector | Electrode Set + Paste | PCB Change? | V-07 / REV-09 Status | Delivered Total (6 / 12 / 18 ch, EUR incl. 20 % VAT) | Cost / Ch (6 / 12 / 18 ch) | Electrical / Mechanical / Safety Rating |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| **E1 (Baseline)** | P1 `8R003661901F` DIN 42802 RA jack (8 / 14 / 20 pcs) | Sino-k `SGE117DN` 10-lead gold cups (1 / 2 / 2 sets) + NFP Ten20 114 g | **None** | Both remain open until calipers + sample check (REV-09 optional slot tighten) | **€175.05 / €242.56 / €276.92** *(parts incl. VAT: €95.12 / €162.65 / €197.03)* `[calculated]` | €29.18 / €20.21 / €15.38 | High mechanical retention (8.9–31.1 N), DIN 42802 touch-proof, zero-respin upgrade path to E4b/E4c; P1 DigiKey.bg Marketplace shipping friction and unverified Sino-k plug OD |
| **E2 (Drop-in clone)** | Sinelink `81000000040` / Alibaba `62497934533` 3-pin DIN 42802 RA jack | Sino-k `SGE117DN` (1 / 2 / 2 sets) + NFP Ten20 114 g | **None** *(ONLY if drawing + sample pass)* | **Unqualified**: no primary drawing verified; Alibaba CAPTCHA-blocked; V-07 still open | **~€126.53 / ~€185.66 / ~€185.66** *(historical $23.50/10 unverified live)* `[calculated]` `[unverified]` | ~€21.09 / ~€15.47 / ~€10.31 | Same nominal DIN 42802 concept as E1, but zero verified dimensional drawing, PBT-vs-PVC contradiction on Sinelink's own page, unverified contact plating & retention |
| **E3 (2.54 mm header + jumper cups)** | 1×8 RA 2.54 mm gold header (`TE 825437-8` or `Samtec HTSW-108-08-L-S-RA`) | UDL Gold Cup Electrodes (Mouser BG blocked; Tindie no BG ship) — benchmarked with live OpenBCI `GCE` 1 m (1 / 2 / 2 sets) + NFP Ten20 114 g | **YES — full respin** (footprint, input routing, M2–M5 & pre-order re-review) | Both disappear; replaced by new header clearance, strain-relief & mis-plug gates | **€143.30 / €193.50 / €196.22** *(OpenBCI live; UDL Mouser BG unverified)* `[calculated]` | €23.88 / €16.13 / €10.90 | **Fails IEC 60601-1 §8.5.2.3 permanently**; 16×–100× weaker pull force (0.3–0.56 N min); tin-on-gold fretting risk on UDL crimps; all-black UDL leads invite mis-plugging; locks out DIN 42802 ecosystem |
| **E4a (Header + TP adapter)** | 1×8 RA 2.54 mm gold header (`TE 825437-8`) | OpenBCI Touch-Proof Adapter `TPE` (1 / 2 / 2) + Sino-k `SGE117DN` (1 / 2 / 2) + NFP Ten20 114 g | **YES — full respin** | V-07 / REV-09 disappear, replaced by header/adapter failures | **€194.19 / €272.02 / €274.74** `[calculated]` | €32.37 / €22.67 / €15.26 | **Strictly dominated**: costs more than E1 at 6 and 12 ch, forces a PCB respin, keeps the fragile 2.54 mm header on-board, adds 305 mm of dangling unshielded adapter lead and an extra contact |
| **E4b (P1 + EU clinical gold cups)** | P1 `8R003661901F` (8 / 14 / 20 pcs) | CNSAC `CE-073c` 100 cm 10 µm gold cups (1 / 2 / 2 sets) + CNSAC Ten20 `CR-002` (3×114 g) | **None** | Same as E1; datasheet-verified DIN 42802 (5,000 cycles, Kevlar-core tinsel wire) | **€269.30 / €434.46 / €468.82** `[calculated]` | €44.88 / €36.21 / €26.05 | Clinical EU traceability (ISO 13485), published electrical specs (≤30 mV offset, ±5 mV/10 min drift), single EU shipment for leads + paste; gold cups remain polarizable |
| **E4c (P1 + EU sintered Ag/AgCl shielded)** | P1 `8R003661901F` (8 / 14 / 20 pcs) | CNSAC `CE-124` 75 cm **shielded sintered Ag/AgCl** cups (1 / 2 / 2 sets) + CNSAC Ten20 `CR-002` (3×114 g) | **None** | Same as E1; shielded clinical DIN 42802 leads | **€354.50 / €604.86 / €639.22** `[calculated]` | €59.08 / €50.41 / €35.51 | **Highest EEG signal quality**: non-polarizable sintered Ag/AgCl (lowest drift/noise) + shielded 75 cm leads + DIN 42802 safety; highest cash cost |

### 1.2 Recommendation (Genuine Trade-Offs Only)

There is a genuine budget-versus-verification/performance trade-off **strictly within the zero-respin DIN 42802 architecture** (no PCB change):

1. **Pick for initial 6-channel bring-up: E1 (`P1 8R003661901F` + `Sino-k SGE117DN` + EU Ten20 paste).** Preserves the already signed-off (`CONDITIONAL GO`, `d697a82`) A0.7 copper, keeps DIN 42802 / IEC 60601-1 §8.5.2.3 compatibility for future body-use qualification, and keeps 6-channel delivered cost at ~€175 (~€95 parts incl. VAT) while leaving a zero-respin upgrade path to clinical electrodes later. Order 1 set of `SGE117DN` first to close **V-07** with calipers before lifting the bare-PCB order hold, and decide on the optional REV-09 slot-tightening (2.0 × 1.2 mm) before fab release.
2. **Conditional lower-cost jack fallback: E2 (`Sinelink 81000000040`), ONLY if verified before PCB/jack checkout.** Saves ~€49 at 6 ch and ~€91 at 18 ch vs E1, but is **NO-GO today** because neither Sinelink nor Alibaba supplied a readable mechanical drawing; pursue it only if Sinelink returns a full dimensional drawing matching §2 and a physical sample passes seating and pull tests.
3. **Performance upgrade path (zero PCB change): E4c (`CNSAC CE-124` shielded sintered Ag/AgCl + `CR-002` Ten20) on the same P1 jacks.** Costs ~€179 more than E1 at 6 ch (~€362 more at 18 ch), but delivers non-polarizable sintered Ag/AgCl stability and shielded leads from an ISO 13485 German supplier once A0.7 passes dummy-source bench bring-up and moves toward real EEG/BCI experiments.

**Why the other options lose:**
- **E3 (2.54 mm header + UDL/OpenBCI jumper leads)** loses because it throws away the signed-off A0.7 PCB (forcing a routing/mechanics respin and full re-review), degrades retention 16×–100×, creates tin-on-gold dry-circuit fretting corrosion risk on UDL crimps, makes IEC 60601-1 §8.5.2.3 body-use qualification impossible without spinning the board back to DIN 42802, and lacks a live-verified Bulgaria-deliverable UDL offer.
- **E4a (2.54 mm header + OpenBCI Touch-Proof Adapter + Sino-k)** loses on every axis: it costs *more* than E1 at 6 and 12 channels while still forcing a PCB respin and retaining a weak 2.54 mm header interface in series with every lead.
- **E4b (P1 + CNSAC Gold Cups)** sits awkwardly between E1 and E4c: +€94 over E1 at 6 ch buys better lead durability and EU traceability, yet still leaves polarizable gold cups rather than sintered Ag/AgCl.

*(No PCB change is recommended; the exact PCB-change specification for E3 is documented in §4 Q7 in case the buyer overrides this recommendation.)*

---

## 2. Drop-In Jack Dimensional Verification Against A0.7 Footprint (E2 vs E1)

Authoritative CAD footprint: `hardware-a0.7/kicad/Neuronic.pretty/P1_36619_Touchproof_RA.kicad_mod` `[repo-verified]`, placed at `J1–J6, J9, J10` with signal pad 1 at `x = 67.026 mm`, `y = 65, 75, 85, 95, 105, 115, 125, 135 mm` (`10.00 mm` pitch), facing `-X` toward the left board edge at `x = 50.000 mm` `[repo-verified hardware-a0.7/kicad/neuronic_a07.kicad_pcb]`.

| Parameter | A0.7 `.kicad_mod` (CAD) `[repo-verified]` | P1 `8R003661901F` (`36619-50` rev H) `[DS-verified]` | P1 `8R004182801F` (`41828-50` rev D, wave-solder sibling) `[DS-verified]` | Sinelink `81000000040` / Alibaba `62497934533` | Fit Assessment vs A0.7 CAD |
| --- | --- | --- | --- | --- | --- |
| **Signal pin position** | `(0, 0)` (board `x = 67.026`) | Origin datum | Origin datum | Origin datum `[assumed]` | P1 exact; Sinelink unverified |
| **Signal pin size vs hole** | Round PTH drill `Ø2.10 mm`, pad `Ø3.10 mm` | `Ø0.06 ± 0.01"` = `1.524 ± 0.254 mm` (`max 1.778 mm`) | `Ø0.06 ± 0.01"` = `1.524 ± 0.254 mm` (`max 1.778 mm`) | `[unverified]` (no drawing; photos show round gold pin) | P1 clears by `0.322 mm` min diametral `[calculated]`; Sinelink `[unverified]` |
| **Retention tab centers (X from signal)** | `-10.16 mm` (`x = 56.866`) | `0.40 ± 0.01"` = `10.160 ± 0.254 mm` (`[10.2]` metric) | `0.40 ± 0.01"` = `10.160 ± 0.254 mm` (`[10.2]` metric) | Historical A0.5 note: `10.15 mm` nom `[repo-verified docs/PROCUREMENT.md:11]` — **primary drawing `[unverified]`** | P1 exact; `0.01 mm` nominal delta on Sinelink would fit easily if drawing is authentic |
| **Retention tab centers (Y across axis)** | `±2.54 mm` (`5.08 mm` span) | `2× 0.10 ± 0.01"` = `±2.540 ± 0.254 mm` (`5.08 mm` span) | `2× 0.10 ± 0.01"` = `±2.540 ± 0.254 mm` (`5.08 mm` span) | Historical A0.5 note: `5.0 mm` span (`±2.50 mm`) `[repo-verified docs/PROCUREMENT.md:11]` — **primary drawing `[unverified]`** | `0.04 mm/side` offset fits inside `4.20 × 2.10 mm` slots, but tolerances are `[unverified]` |
| **Tab size vs plated slot** | Oval plated slot `4.20 × 2.10 mm`, pad `5.00 × 2.90 mm` | `0.046 ± 0.005"` × `0.02 ± 0.01"` = `1.168 ± 0.127` × `0.508 ± 0.254 mm` (`max 1.295 × 0.762 mm`) | `0.05 ± 0.01"` × `0.02 ± 0.01"` = `1.270 ± 0.254` × `0.508 ± 0.254 mm` (Note 9: `Ø1.3 mm` calc hole) | `[unverified]` (photos show two silver/nickel flat blades) | **REV-09:** A0.7 slots are oversized by `1.52 mm/side` (X) and `0.80 mm/side` (Y) nominally for P1 `[calculated]`. Sinelink blade size `[unverified]` |
| **Pin length below seating plane** | `mechanics-a07.json`: `4.32 mm` max (`2.88 mm` below `1.44 mm` PCB) | `0.16 ± 0.01"` = `4.064 ± 0.254 mm` (`max 4.318 mm`) | `0.16 ± 0.01"` = `4.064 ± 0.254 mm` (`max 4.318 mm`) | `[unverified]` | P1 passes stack height check (`1.87 mm` slack); Sinelink `[unverified]` |
| **Body width (Y) & clearance at 10.00 mm pitch** | F.Fab `6.35 mm` (`±3.175`); F.CrtYd `8.10 mm` (`±4.05`) → `1.90 mm` crtyd gap | `0.25 ± 0.01"` = `6.350 ± 0.254 mm` (`[6.4]`) → `3.65 mm` nom body gap | `0.31 ± 0.01"` = `7.874 ± 0.254 mm` (`[7.9]`, max `8.128 mm`) → `2.13 mm` nom gap (`1.62 mm` min) | `[unverified]` | P1 `36619` exact; P1 `41828` fits 10 mm pitch (`0.014 mm` over F.CrtYd at max tol, still `1.62 mm` clear of neighbor) but costs *more* ($6.04 vs $5.18); Sinelink `[unverified]` |
| **Body height (Z)** | `mechanics-a07.json`: `6.65 mm` max | `0.25 ± 0.01"` = `6.350 ± 0.254 mm` (`max 6.604 mm`) | `0.25 ± 0.01"` = `6.350 ± 0.254 mm` (`max 6.604 mm`) | `[unverified]` | P1 passes; Sinelink `[unverified]` |
| **Front face relative to board edge (`x = 50.0`)** | F.Fab front at `-17.526` (`x = 49.500`) → **`+0.500 mm` proud** | `0.40 + 0.29 = 0.69"` (`17.526 mm` inch; `[10.2+7.2 = 17.4]` metric) → **`+0.500 mm` proud** (inch nom) / `+0.374 mm` (metric) | `0.45 + 0.24 = 0.69"` (`17.526 mm` inch; `[17.4]` metric) → **`+0.500 mm` proud** | `[unverified]` | P1 passes nominally (`-0.2 mm` recessed only at simultaneous worst-case tolerances, REV-09); Sinelink `[unverified]` |
| **Insulator / Contact plating / Soldering** | PBT; signal Ni+Au; dummy Ni | PBT UL94 V-0/5V; signal soft Ni + soft Au; dummy soft Ni; **NOT wave solderable** (Note 8); `0.08"` pin setback (EN 60601); 2–7 lbf; 1000+ cycles | PBT UL94 V-0/5V; signal Ni + soft Au; dummy Ni; **WAVE SOLDERABLE** (Note 8); `0.08"` setback; 2–7 lbf; 1000+ cycles | **Self-contradictory** on `sine-link.com`: summary says `PBT Material`, table says `Material: PVC`! Photos show gold signal pin & matte-silver tabs; ratings `[unverified]` | **NO-GO for E2** without drawing + material confirmation + sample |

**Alibaba `62497934533` vs Sinelink `81000000040` identity check:**
- Direct HTTP fetch and browser load of `https://www.alibaba.com/product-detail/3-PIN-Socket-Female-Socket-for_62497934533.html` were both blocked by Alibaba's anti-bot CAPTCHA (`2026-12-10T18:03Z` and `18:05Z`). Therefore, whether the Alibaba listing `62497934533` is identical to Sinelink `81000000040` or merely a visually similar Shenzhen 3-pin P1-36619 clone is **`[unverified]`** in this run.
- `https://www.sine-link.com/medical-cable-accessories/3-pin-socket-for-din42802` was fetched directly (`2026-12-10T18:02Z`) and all three product photos were inspected: they show a right-angle 3-pin DIN 42802 PCB jack visually patterned after P1 `36619` (cylindrical front shroud with recessed gold male pin, rectangular body, rear rounded elbow with gold round signal pin, two flat silver/nickel retention tabs), available in 10 colors, ISO 13485:2016 claimed, **but no mechanical drawing, no tolerance table, no retention force, no mating-cycle rating, and a direct material contradiction (`PBT` vs `PVC`)** `[seller-listed https://www.sine-link.com/medical-cable-accessories/3-pin-socket-for-din42802]`.
- Other franchised DIN 42802 checks: Stäubli (`65.3300-21` / `65.3301-21` MEB1,5-R) are **panel-mount** sockets requiring a front panel and flying wires, not right-angle PCB drop-ins `[repo-verified docs/PROCUREMENT.md:11]` `[DS/web-verified]`. P1 `41828` (`8R004182801F`) is a verified drop-in wave-solderable P1 sibling, but costs *more* than `36619` (`$6.04` vs `$5.18` DigiKey Marketplace search lead) and is not a cost reducer.

---

## 3. Detailed Answers to Research Questions 1–9

### Q1. Exact Product Identification, Construction, Mating, and Pricing

1. **Sino-k `SGE117DN` — 10-Lead Gold-Plated Cup Electrodes** (`https://www.sinokmed.com/collections/ecg-cables/products/eeg-cable-10-leadwires-golden-plated-cup-electrodes?variant=42757052924081`, browser-verified `2026-12-10T18:04Z`):
   - **Count & allocation:** 10 individual leads in 10 distinct colors (yellow, white, brown, purple, green, black, blue, light grey, orange, red — verified visually from `SGE117DN` product photos; seller text misleadingly says `Cable Color: grey`, referring to the molded boots) `[seller-listed]`. Needs **1 set** for 6 ch (8 contacts + 2 spares), **2 sets** for 12 ch (14 contacts + 6 spares), and **2 sets** for 18 ch (20 contacts, 0 spares).
   - **Lead length & wire:** Seller text says `cable diameter: 1.9m` and `cable material: TPU Jacket`. Cross-checking Sino-k's sibling SKU `SGE227DN` (`Cable Diameter: 0.9m`, 22 leads) indicates `"cable diameter"` is a store-template mislabel for cable length (`1.9 m`), **still `[unverified]`** until confirmed in writing. Conductor alloy, strand gauge, and shielding are **not stated** (`[unverified]`; single thin unbundled lead wires are unshielded `[assumed]` pending seller reply).
   - **Cup material & plating:** Described only as `"Golden Plated Cup Electrodes"` with central paste hole visible in product photos; base metal (copper vs brass vs silver) and gold thickness (µm) are **`[unverified]`** (unlike sintered Ag/AgCl, gold-plated cups are polarizable metal electrodes — see Q2).
   - **Connector & V-07 check:** Visual inspection of close-up product photo `SGE117DN._800x.jpg` confirms **10 female 1.5 mm DIN 42802 touch-proof sockets** (insulated grey cylindrical nose with recessed gold-plated female spring contact, molded step ridge, waisted grip, slotted flexible strain-relief boot). This is the complementary gender to the P1 `36619` male recessed 1.5 mm pin (`DIN 42802 Type BU`). Proportionally against the DIN 42802-1 mating nose (~4.4–4.6 mm OD entering P1's `Ø6.35 mm` shroud), the stepped grip collar visually appears ~6.5–7.5 mm OD (`≤ 9.6 mm`), **HOWEVER no dimensional drawing is published**; widest grip diameter is **`[unverified]`** and **V-07 remains OPEN** until measured with calipers on received leads at `10.00 mm` pitch.
   - **Paste / gel:** **None included** (`Packaging Included: 1 x Compatible 10 leads EEG cable`) `[seller-listed]`.
   - **Price, stock & Bulgaria delivery:** **$29.99 USD** (€27.63 net / **€33.15 incl. 20 % BG VAT** `[calculated]`), Shopify `available: true` (exact stock count hidden; non-franchised Shenzhen seller). Shipping calculated at checkout (Air Mail 2–5 weeks or DHL/UPS/FedEx ~7 business days; policy states seller adds no VAT/duties — buyer pays 20 % BG import VAT + customs brokerage on arrival).

2. **P1 Technologies `8R003661901F` (BOM line `L15`) — Right-Angle DIN 42802 PCB Jack** (`https://catalog.p1tec.com/dash50/36619_dash50.pdf`, `[DS-verified P1 36619-50 rev H]`):
   - **Construction:** Black PBT UL94 V-0/5V housing, `1.5 mm` recessed male pin (`0.08"` / `2.03 mm` setback, EN 60601 touch-proof, DIN 42802 Type BU), signal contact plated **soft nickel then soft gold**, two dummy retention blades plated soft nickel, rated `2–7 lbf` (8.9–31.1 N) extraction, `1,000+` insertions, `1,000 VAC` hipot, `8 A`, `+5 °C to +60 °C`, **not recommended for wave soldering**.
   - **Price & stock:** DigiKey US (`https://www.digikey.com/en/products/detail/p1-technologies/8R003661901F/26236181`) was **blocked by Cloudflare** (`2026-12-10T18:05Z`, HTTP 403 / browser `"Just a moment..."`). Search-index lead only (not live proof): **$5.18 USD** @ 1 (`$3.06` @ 1000), DigiKey Marketplace SKU `4081-8R003661901F-ND`, ships direct from P1 Technologies (Roanoke, VA) `[unverified live stock]`. Prior project history (`docs/PROCUREMENT.md:10`) warns that DigiKey.bg dropped this Marketplace line from Kamen's cart; direct ordering from P1 Technologies or verifying DigiKey.bg Marketplace shipping is required.

3. **Upside Down Labs Gold Cup Electrodes (`UDL-GOLD-CUP-ELECTRODES`)** (Mouser BG blocked by Akamai `2026-12-10T18:06Z`; Crowd Supply blocked by Cloudflare `18:11Z`; direct-verified on UDL Store `18:05Z` and Tindie `18:07Z`):
   - **Count, cup & wire:** Pack of **10** gold-plated cups (`10 mm` contact diameter, central hole), **`1 m` cable length**, **all-black** unshielded leads with black heat-shrink strain relief at the cup (verified from 5 official UDL/Tindie product photos; UDL's own note warns: *"Electrodes must be replaced once the gold coat is visibly scratched or worn. An exposed metal substrate will cause undesirable galvanic noise in data"* — confirming plated base metal, exact substrate and gold thickness `[unverified]`) `[seller-listed https://store.upsidedownlabs.tech/product/gold-cup-electrodes/]`.
   - **Connector type, pitch & plating:** Visual inspection of official UDL close-up `2-2-1024x769.webp` (`udl_4.webp`) confirms **individual 1×1 black 2.54 mm pitch rectangular female crimp ("DuPont") housings**. Through the plastic locking-tab window, the crimp terminal visibly appears **silver/matte-tin colored** (not yellow gold); exact terminal alloy/plating is **not specified** on UDL's store or Tindie (`[unverified]`).
   - **Paste / gel:** UDL India Store (`₹2,999 INR`, 68 in stock, domestic India only) and Tindie (`$49.49 USD`, SKU `37404`, InStock, **"This item does not ship to Bulgaria"**) do **not** include paste (`"Gold Cup Electrodes require Ten20 Conductive Paste"`) `[seller-listed]`. Mouser/Crowd Supply search snippets report that the Crowd Supply SKU `UDL-GOLD-CUP-ELECTRODES` bundles **10 electrodes + one 15 g tube of Ten20 conductive paste** `[unverified — Mouser BG & Crowd Supply pages blocked]`.
   - **Delivered cost to Bulgaria:** **Unverifiable live** on Mouser BG (Akamai Access Denied) and Crowd Supply (Cloudflare), and **not shippable to Bulgaria** on Tindie (`2026-12-10T18:07Z`). Therefore, Q8 benchmarks E3 using live-verified **OpenBCI Gold Cup Electrodes (`GCE`, 1 m)** (same 10-lead 2.54 mm female header form factor) and notes the Mouser-bundled UDL sensitivity separately.

4. **OpenBCI Gold Cup Electrodes (`GCE`, 1 m) and Touch-Proof Adapter (`TPE`)** (`https://shop.openbci.com/products/openbci-gold-cup-electrodes` & `touch-proof-electrode-cable-adapter`, browser-verified `2026-12-10T18:06Z`–`18:08Z`):
   - **Gold Cup (`GCE`):** 10 passive gold-plated cups (`10 mm` Ø) on a **color-coded, pull-apart 10-wire ribbon cable**, `1 m` length (`1.5 m` `GCE-1.5` sold out), `26 AWG` stranded wire, unshielded, `PVC` insulation rated `80 °C`, `1.45 mm` OD, single `2.54 mm` female header pin per lead (contact plating unstated `[unverified]`), no paste included. Price: **$42.95 USD** (displayed `€42.95 EUR` on BG locale; policies explicitly state international orders **exclude** EU import VAT, duties, and customs brokerage), `available: true` `[seller-listed]`.
   - **Touch-Proof Adapter (`TPE`):** 10-wire color-coded `12 in` (`305 mm`) ribbon cable (`26 AWG`, `PVC 80 °C`, `1.45 mm` OD), male recessed DIN 42802 touch-proof pins on one end to single `2.54 mm` female header sockets on the other. Price: **$37.95 USD** (`€37.95` BG display, ex-import VAT), `available: true` `[seller-listed]`.

5. **CNSAC MedShop (Germany, EU — ISO 13485) Clinical Electrodes & Ten20 Paste** (browser-verified `2026-12-10T18:10Z`–`18:13Z`; primary datasheet `CNSAC_gold_cup_eeg_electrodes.pdf` `[DS-verified]`):
   - **CNSAC Gold Cup (`CE-073c`, 100 cm; also `CE-070c` 75 cm / `CE-071c` 150 cm):** 10 reusable cups (`10 mm` Ø × `2.8 mm` H), **10 µm gold plating over copper**, **Kevlar-core tinsel wire** (unshielded low-noise design), biocompatible **TPU** insulation, **DIN 42802** 1.5 mm touch-proof medical-PVC connector rated **5,000 mating cycles**, conduction resistance `≤ 5 Ω`, AC impedance `≤ 2.5 kΩ·cm²` at 10 Hz, DC offset `≤ 30 mV`, potential drift `≤ ±5 mV / 10 min`, 3-year shelf life. Price: **€109.00 EUR net** (`€130.80` incl. 20 % BG VAT) for 100 cm (`€106.00` net for 75 cm; `€112.00` net for 150 cm), `available: true` `[seller-listed]`.
   - **CNSAC Sintered Ag/AgCl Cup (`CE-124`, 75 cm; `CE-128`, 200 cm):** 10 reusable **sintered Ag/AgCl** cups on **shielded** connection cables with DIN 42802 1.5 mm touch-proof connectors. Price: **€180.00 EUR net** (`€216.00` incl. 20 % BG VAT) for 75 cm (`€195.00` net for 200 cm), `available: true` `[seller-listed]`.
   - **Weaver & Co. Ten20 Conductive Adhesive Paste:** Water-washable, non-drying conductive adhesive paste, **3-year shelf life** from manufacture stamped on every container, store at room temperature, do not freeze `[DS-verified https://www.weaverandcompany.com/products/ten20/]`.
     - **CNSAC `CR-002` (3 × 114 g tubes):** **€27.00 EUR net** (`€32.40` incl. 20 % BG VAT), `available: true` `[seller-listed]`.
     - **Neurofeedback Partner `10-20-114` (single 114 g jar):** **€16.13 EUR incl. 20 % BG VAT** (`228 g` `10-20-228`: €27.48 incl. VAT), `available: true` (`2026-12-10T18:09Z`) `[seller-listed]`.

6. **Olimex (Plovdiv, Bulgaria) Local Check (`EEG-PE` €5 / `EEG-AE` €9):** Direct-fetched `2026-12-10T18:07Z`. Built for OpenEEG `EEG-SMT` (3.5 mm TRS / active op-amp powered by EEG-SMT bias), **not** passive DIN 42802 cup electrodes compatible with A0.7's passive ADS1299 inputs without re-termination/circuit changes `[seller-listed https://www.olimex.com/Products/EEG/Electrodes/EEG-PE/]`.

---

### Q2. Signal Quality of Header/Jumper Contacts in the EEG Band (0.5–100 Hz)

Evaluating against Neuronic A0.7's front end (`2 × 100 kΩ` = `200 kΩ` series input resistance per channel + `470 pF` C0G shunt + `~20 pF` ADC pin + `~3.4 pF` stray ≈ `493 pF`, ADS1299-6 input impedance `1 GΩ` typ, input bias current `±300 pA` typ, internal noise `~1 µV_pp` `[DS-verified TI SBAS499C]` `[repo-verified docs/A0_7_STACK_ARCHITECTURE.md:636-640]`):

1. **Static contact resistance and thermal noise (NEGLIGIBLE when clean and seated):**
   - Rated initial contact resistance for 2.54 mm female crimp contacts is `10–30 mΩ` max (Molex SL `PS-70400`: `10–15 mΩ`; Amphenol Mini-PV `BUS-12-067`: `15 mΩ`; Harwin M20: `30 mΩ`) `[DS/spec-verified]`.
   - Over `BW = 0.5–100 Hz` (`99.5 Hz`) at `T = 300 K`, Johnson-Nyquist thermal noise $v_n = \sqrt{4 k_B T R \cdot \text{BW}}$ `[calculated]`:
     - Clean `30 mΩ` contact: **`0.22 nV_rms`**
     - Degraded `1 Ω` contact: **`1.28 nV_rms`**
     - Typical `10 kΩ` electrode–skin impedance: **`128.4 nV_rms`** (`0.128 µV_rms`)
     - A0.7 onboard `200 kΩ` protection pair (single-ended): **`574.2 nV_rms`** (`0.574 µV_rms`; `0.812 µV_rms` differential CH+REF)
   - Voltage division into the ADS1299's `1 GΩ` input is `1 Ω / 1 GΩ = 10⁻⁹` (`0.0000001 %`), and `300 pA × 1 Ω = 0.3 nV` DC drop `[calculated]`. Thus a **clean, undisturbed** 2.54 mm contact adds zero measurable static attenuation or thermal noise compared to A0.7's `200 kΩ` protection resistors and the `5–20 kΩ` skin interface.

2. **Fretting corrosion (tin-vs-gold mating) and dry-circuit intermittent pops (CRITICAL CONNECTOR FAILURE MODE):**
   - EEG leads operate in the extreme **dry-circuit regime** (`< 1 mV`, `< 1 nA`), orders of magnitude below the `~0.1–1 V` electrical fritting voltage needed to punch through insulating tin oxide (`SnO₂`).
   - Foundational AMP / TE Connectivity contact-physics studies (J. H. Whitley; R. S. Mroczkowski, *Electronic Connector Handbook*) establish that **mating a tin-plated contact to a gold-plated contact** (such as UDL's silver/tin-looking female crimp sockets mated onto a gold-plated PCB header) causes fretting micro-motions (`10–200 µm` from cable sway or thermal cycling) to transfer soft tin onto the harder gold surface, where it oxidizes into insulating `SnO₂` debris, driving contact resistance from `~20 mΩ` to **tens of kΩ, MΩ, or momentary open circuits** `[DS/lit-verified TE/AMP Whitley & Mroczkowski]`. Whitley's rules require `≥ 100 g` (`~1 N`) normal force and strictly forbid tin-to-gold mating; generic 2.54 mm DuPont crimps frequently fall below `1 N` after a few cycles.
   - **Quantitative impact on A0.7 when a fretted or loose contact jumps by `ΔZ` or momentarily opens `[calculated]`:**
     - Against `300 pA` ADC bias current alone, a `10 kΩ` resistance jump produces only `3 µV` — small.
     - **HOWEVER**, against ambient 50 Hz common-mode voltage (`V_CM = 100 mV_rms` typical on an unshielded body/lead) through A0.7's `C_in = 493 pF` input shunt, an added series resistance imbalance `ΔZ = 10 kΩ` creates a common-mode-to-differential 50 Hz interference term $V_{\text{diff}} \approx V_{\text{CM}} \cdot 2\pi(50\text{ Hz}) \cdot 493\text{ pF} \cdot \Delta Z = \mathbf{155\;\mu\text{V}_{\text{rms}}}$ (at `ΔZ = 100 kΩ`: **`1.55 mV_rms`** — completely swamping `10–100 µV` EEG!).
     - A **millisecond micro-open** under cable movement lets the input node charge via ADC bias/BAV199 leakage and cable capacitance, injecting tens of µV to tens of mV step transients ("pops") that ring through digital filters for seconds.
     - **Single-point REF/BIAS catastrophe:** On A0.7, `J9` (`REF_FILTERED`) has no DC return path (`[repo-verified PREORDER_SIGN_OFF_REPORT.md:524]`). A brief micro-open on the `REF` header pin lets `U11` drift and **simultaneously saturates all 6, 12, or 18 channels**.

3. **Thermoelectric (Seebeck) and galvanic offset/drift vs electrode–skin interface:**
   - Keithley *Low Level Measurements Handbook* Seebeck coefficients relative to copper `[lit-verified Keithley/Tektronix]`:
     - `Cu–Au`: **`~0.3 µV/°C`**
     - `Cu–Sn` (or `Sn/Pb`): **`1–3 µV/°C`**
     - Oxidized `Cu–CuO` / degraded oxide interface: up to **`~1,000 µV/°C`**
   - **Next to the electrode–skin interface:** Reusable gold-plated cups exhibit up to **`≤ 30 mV` DC offset** and **`≤ ±5 mV / 10 min` (`≤ 500 µV/min`)** electrochemical drift `[DS-verified CNSAC Gold Cup Electrodes p.2]`; Tallgren et al. (*Clin. Neurophysiol.* 2005) demonstrated that gold, silver, tin, and stainless cups are polarizable with large low-frequency drift and noise compared to non-polarizable sintered Ag/AgCl in chloride gel `[lit-verified Tallgren 2005]`, and Huigen et al. (*Med. Biol. Eng. Comput.* 2002) confirmed the skin–electrolyte interface dominates baseline electrode noise `[lit-verified Huigen 2002]`.
   - Therefore, a **clean** `Cu–Sn` thermoelectric drift (`1–3 µV` per `1 °C` slow drift, mostly `< 0.05 Hz`) is **insignificant** compared to the electrode–skin half-cell potential (`10–30 mV`) and is attenuated by standard `0.5 Hz` EEG high-pass filtering. **By contrast**, an *oxidized* contact (`~1,000 µV/°C`) under air drafts/hand touch, or **galvanic contamination** (`100–500 mV` electrochemical cell if Ten20 paste, sweat, or skin oils touch exposed 2.54 mm pins or scratched gold cups), directly corrupts the `0.5–100 Hz` EEG band.

4. **Separating connector effects from cable effects (and OpenBCI / UDL precedents):**
   - **Cable effects (independent of connector):** Unshielded leads (present on *both* Sino-k `SGE117DN`, UDL gold cups, and OpenBCI `GCE`) experience (a) **triboelectric noise** when conductor motion rubs against PVC/TPU insulation (Symeonidou et al., *Sensors* 2018 showed cable sway is a primary source of mobile EEG motion artifacts `[lit-verified Symeonidou 2018]`) and (b) **50 Hz capacitive mains pickup** proportional to unshielded lead length. Switching between DIN 42802 and 2.54 mm headers does *not* eliminate unshielded-cable noise — only shorter, twisted, strain-relieved, or **shielded** cables (as on CNSAC `CE-124`) reduce cable noise.
   - **OpenBCI & Upside Down Labs documentation:** OpenBCI's Cyton/Daisy boards use 2.54 mm pin headers (`N1P–N8P`, `SRB2`, `BIAS`) for maker-ecosystem low cost `[DS-verified https://docs.openbci.com/GettingStarted/Biosensing-Setups/EEGSetup/]`, and OpenBCI explicitly sells the `$37.95` Touch-Proof Adapter (`TPE`) specifically because clinical/research electrodes and caps use DIN 42802. OpenBCI and community documentation (e.g., Oostenveld / OpenBCI setup guides) repeatedly highlight that bare 2.54 mm header pins lack mechanical locking, require external cable taping/strain relief, and suffer catastrophic noise/railing if the `BIAS` or `SRB2` jumper loosens. Upside Down Labs' BioAmp / NPG Lite targets short-wire educational prototyping and notes in its own product listing that scratched gold cups immediately introduce galvanic noise `[seller-listed https://store.upsidedownlabs.tech/product/gold-cup-electrodes/]`.

---

### Q3. Mechanical Reliability: 2.54 mm Female Crimp vs DIN 42802

| Mechanical Property | DIN 42802 PCB Jack + Plug (E1 / E4b / E4c) | 2.54 mm Female Crimp on `0.64 mm` Square Post (E3) | Ratio / Operational Consequence |
| --- | --- | --- | --- |
| **Withdrawal / retention force** | **`8.9–31.1 N`** (`2–7 lbf`) `[DS-verified P1 36619-50 Note 5]` | **`0.30 N` min** (Harwin M20), **`0.56 N` min** (Molex SL `PS-70400`), **`~0.2–0.5 N`** generic DuPont `[DS/spec-verified]` | DIN 42802 holds **16× to 100×** harder than an unlatched single-pin 2.54 mm crimp |
| **Mating-cycle rating** | **`1,000+` cycles** (P1 `36619-50` Note 5); **`5,000` cycles** (CNSAC DIN 42802 plug `[DS-verified p.2]`) | **`25–50` cycles** (tin-plated Molex SL / Harwin M20 / generic DuPont); `50–300` cycles (gold-plated branded); up to `1,000` only for premium BeCu Mini-PV `[DS/spec-verified]` | Generic tin DuPont crimps lose spring tension after a few weeks of daily bench/EEG plugging |
| **Strain relief & bend support** | Long molded flexible slotted strain-relief boot on Sino-k & CNSAC plugs; rigid recessed barrel absorbs radial leverage | Zero molded strain relief on 1×1 DuPont housing (`udl_4.webp`); wire exits bare crimp barrel directly into hard plastic edge → copper fatigue fracture | Pulling or tangling a 1 m lead yanks directly on the crimp and bends unshrouded header posts |
| **Accidental unplugging in session** | Very unlikely under normal head movement (requires deliberate ~1–3 kgf axial pull) | **High risk**: the weight and swing of a 1 m cable (`~10–20 g`) plus a slight snag easily exceeds `0.3 N` (`~30 gf`), popping a single `CH`, `REF`, or `BIAS` lead mid-recording | Unacceptable for repeatable multi-channel acquisition unless every lead is externally clamped/taped to a fixture |

*(Note: P1's high `8.9–31.1 N` extraction force is also why **REV-09** matters on the PCB side — if the oversized `4.2 × 2.1 mm` retention slots are left unfilled, pulling plugs stresses the `Ø1.5 mm` signal pin joint. Filling both slots from both sides + adding structural adhesive under the jack body, or shrinking the slots to `2.0 × 1.2 mm` before ordering, keeps that force off the signal joint `[repo-verified PREORDER_SIGN_OFF_REPORT.md:436-445]`.)*

---

### Q4. Safety and Standards: IEC 60601-1 Clause 8.5.2.3 & DIN 42802

1. **Exact clause and test imposed:**
   - **IEC 60601-1 (3rd Edition / 3.1 / 3.2), Clause 8.5.2.3 (*Patient leads*)** — successor to 2nd Edition Subclause 56.3(c), which is legally enforced in the US via **FDA 21 CFR Part 898** (`898.12`, Performance Standard for Electrode Lead Wires and Patient Cables) `[DS/std-verified IEC 60601-1 §8.5.2.3; 21 CFR 898]`.
   - **Requirement:** Any connector at the equipment end of a patient lead whose conductive parts are not separated from patient connections by `1 MOPP` for maximum mains voltage **must be constructed so that it cannot be connected to earth or a hazardous voltage** (specifically AC supply mains socket-outlets) while electrodes remain attached to the patient.
   - **Physical tests imposed by Clause 8.5.2.3:**
     1. **Flat conductive plate test:** Conductive parts of the lead connector **must not contact a flat conductive plate `≥ 100 mm` in diameter**; minimum **`0.5 mm` air clearance** must be maintained between conductive parts and the flat surface.
     2. **Mains-socket non-insertion / touch-proof geometry:** Connectors must be unable to enter or make electrical contact inside standard AC mains receptacles (the historical electrocution hazard with exposed 2 mm pins) or contact live/earthed objects (tested with probes/rigid test finger where applicable unless excluded by ISO 14971 risk analysis).
   - **Purpose of DIN 42802-1:** Standardizes the `1.5 mm` recessed, shrouded touch-proof plug and socket (`0.08"` / `2.03 mm` pin setback on P1 `36619-50` Note 4, labeled `"EN 60601 TOUCHPROOF"`) specifically to satisfy IEC 60601-1 §8.5.2.3 and prevent accidental mains/earth contact.

2. **How a 2.54 mm female jumper lead and exposed board header pins fail:**
   - **Lead end (2.54 mm female crimp housing):** Although the metal contact sits slightly inside the `2.54 × 2.54 mm` square plastic sleeve, (a) the open square front mouth (`~1.0–1.5 mm` wide) and side locking-latch window (`udl_4.webp` literally shows bare metal flush near the outer housing surface!) **expose metal** to conductive edges, probe tips, metallic surfaces, or protruding earth prongs (`Schuko` protective earth clips on Bulgarian Type F 230 V sockets!), (b) a `2.54 mm` female socket has **no IEC 60601-1 / DIN 42802 compliance certification**, and (c) its slim `2.54 mm` profile can enter slots/apertures of unshuttered power strips or exposed earthed chassis hardware.
   - **Instrument end (exposed 2.54 mm male header pins on the PCB):** Bare protruding `0.64 mm` square metal pins connected directly to the patient-side input nodes (ahead of `R1–R12`) expose every electrode net to direct human touch, ESD strikes (`HBM ±1 kV` ADS1299 rating, REV-19), accidental bridging by tools/jewelry/metal standoffs, and shorting adjacent channels or `BIAS` to `REF`. Even a shrouded IDC box header leaves all 8–10 pins inside one open rectangular bay that fails DIN 42802 single-contact touch-proofing.

3. **Consequences for eventual body-use qualification:**
   - Even though Neuronic A0.7 is **currently unqualified for human use** (shared-ground host buffers, no enclosure/carrier USB interlock, REV-15), replacing DIN 42802 jacks with 2.54 mm headers **guarantees that A0.7 can never pass IEC 60601-1 Clause 8.5.2.3 inspection** and forces a mandatory hardware respin back to DIN 42802 before any future human-use qualification. Keeping DIN 42802 now means the patient-lead interface is already standards-aligned.

---

### Q5. Mis-Plugging and Channel Mapping with Individual Header Leads

With individual 1×1 2.54 mm female jumpers (and especially UDL's **all-black, unnumbered** leads):
1. **One-position offset shifting every channel:** Without individual mechanical keys, shifting the plug array by 1 pin (`2.54 mm`) silently remaps `CH1→CH2`, `CH2→CH3`, ..., `CH6→REF` or `BIAS`. Firmware cannot detect a channel permutation; recorded topography is silently corrupted.
2. **BIAS (output) landing on a channel input (or a scalp channel on BIAS):** On A0.7, `J10` (`BIAS`) is driven by the base ADS1299 bias amplifier through `R21 + R22 = 998 kΩ` (`2 × 499 kΩ`) `[repo-verified docs/A0_7_STACK_ARCHITECTURE.md:810]`.
   - When BIAS is enabled later, a scalp electrode accidentally plugged into `BIAS` drives common-mode current into the wrong site while leaving the intended `BIAS` electrode floating (or connected to a channel input), destabilizing the bias loop (REV-14) and degrading 50 Hz CMRR.
   - Because `BIAS` is current-limited by `998 kΩ` and channel inputs are clamped by `BAV199` behind `200 kΩ`, a swap is **non-destructive electrically** on the bench, but silently ruins acquisition.
3. **REF swapped with a channel (or left off by 1 pin):** `J9` (`REF`) feeds `U11` (`OPA376`) and drives `IN1N–IN6N` on **every stacked board** (`REF_BUF` across J19.3). Swapping `REF` with `CH1` re-references the entire 6/12/18-channel montage; missing `REF` by one pin leaves `REF_FILTERED` floating and rails **all channels simultaneously** (REV-14).
4. **Lead on a wrong pin (or spanning across stack levels):** With stacked boards at `13.6 mm` pitch, uncoded black leads reaching into a cramped 12 mm gap between boards are trivially plugged into the wrong board's header row.

**Mitigations and their limits:**
- **Shrouded/keyed 2×5 IDC box header (`DS1013-10RSIB`) + single 2×5 crimped female housing:** Eliminates 1-pin shifts and 180° flips, **ONLY IF** all 8 individual electrode leads are de-pinned and re-inserted into a single keyed 2×5 housing (defeating plug-and-play use of UDL/OpenBCI 1×1 jumpers, and preventing swapping one damaged electrode without re-pinning).
- **Color-coded leads + silkscreen legend + heat-shrink labels:** Reduces human error on OpenBCI's 10-color ribbon (`GCE`), but does nothing on UDL's all-black wires unless the builder labels every lead by hand, and gives zero physical keying.
- **Different pitch / keyed single-channel connectors (e.g., 2.0 mm JST PH / 2.50 mm JST XH):** Non-standard for EEG electrodes; requires cutting and crimping every purchased electrode set.

---

### Q6. Stack Fit (13.6 mm Vertical Pitch and Strict Height Rule)

From `hardware-a0.7/mechanics-a07.json` and `hardware-a0.7/tools/check_mech_a07.py` `[repo-verified]`:
- Board gap set by `M3 × 12 mm` standoffs: `gap_min = 11.90 mm` (`13.6 mm` board-to-board pitch on `1.60 mm` PCB; `t_min = 1.44 mm`).
- **Strict height rule (every part fitted on SLOT2/SLOT3 under an upper board):**
  $$\text{part height } h + \text{upper THT protrusion } p + 0.50\text{ mm margin} \le 11.90\text{ mm}\quad (\text{and } \le 11.05\text{ mm literal ESQ body limit})$$
  where $p = \max(0, \text{tail\_below} - 1.44\text{ mm})$ (clipped leads permitted on **base-only** parts, NOT on expansions).

| Candidate Connector (all slots, edge `x = 50`) | Height $h$ (mm) | Tail below $b$ (mm) | Protrusion $p$ (mm) | $h + p + 0.50$ (mm) | Slack vs `11.90 mm` | Slack vs `11.05 mm` | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **Baseline: P1 `8R003661901F` (RA DIN 42802)** `[DS/repo]` | 6.65 | 4.32 | 2.88 | **10.03** | **+1.87** | **+1.02** | **PASS** |
| **Vertical 1×8 header + mated DuPont plug + bend** `[calc]` | ~22.50 | 3.00 | 1.56 | **24.56** | **−12.66** | **−13.51** | **FAIL (impossible in stack)** |
| **Samtec `HTSW-108-08-L-S-RA` (1×8 RA, LCP)** `[DS Samtec F-226]` | 3.09 | 2.29 | 0.85 | **4.44** | **+7.46** | **+6.61** | **PASS (large margin)** |
| **TE `825437-8` (1×8 RA, AMPMODU MOD II)** `[seller TME]` | 6.70 | 3.20 | 1.76 | **8.96** | **+2.94** | **+2.09** | **PASS** |
| **Connfly `DS1013-10RSIB` (2×5 RA shrouded box)** `[assumed ~9.1 mm H]` | ~9.10 | ~3.00 | 1.56 | **11.16** | +0.74 | **−0.11** | **FAILS literal `11.05 mm` check** |

- **Where a header must go:** A **vertical** header cannot fit on any expansion board (`SLOT2`/`SLOT3`) because a mated DuPont housing (~14 mm) plus wire bend needs >20 mm inside a 12 mm gap. The header **must be right-angle (`90°`), mounted along the left board edge (`x = 50 mm`) facing `-X`**, matching the jack edge.
- **Effect on V-07 and REV-09:**
  - **V-07 (DIN plug grip ≤ 9.6 mm at 10 mm pitch):** **Disappears** (replaced by confirming 1×1 DuPont housings at `2.54 mm` pitch seat side-by-side cleanly without binding — standard 2.54 mm housings are `2.50–2.54 mm` wide, though cheap over-tolerance housings can bind in a 1×8 row!).
  - **REV-09 (oversized `4.2 × 2.1 mm` P1 retention slots & face setback):** **Disappears** (plated slots are removed completely and replaced by `Ø1.02 mm` round PTH holes).

---

### Q7. PCB-Change Scope for Option E3 (Specification Only — PCB NOT Edited)

Per `AGENTS.md` and `hardware-a0.7/README.md`, routed copper is authoritative and edits must use the guarded workflow (`design-a07.json` / `parts-a07.json` / `mechanics-a07.json` / `handroute_a07.py` on a disposable copy with full DRC/parity gating) `[repo-verified]`.

1. **Proposed header MPN, footprint, pitch, and orientation:**
   - **Recommended MPN (if E3 were chosen):** **Samtec `HTSW-108-08-L-S-RA`** — 1×8 right-angle (`90°`) through-hole header, `2.54 mm` pitch, `0.64 mm` square phosphor-bronze posts, `10 µ"` (`0.25 µm`) gold on mating post / matte tin on tail, **Natural LCP high-temp insulator (`Lead-Free Solderable: Yes`)**, post length `5.84 mm`, tail `2.29 mm`, height `3.09 mm`, `20.32 mm` span, recommended hole `Ø1.02 mm` `[DS-verified Samtec F-226 p.1–2]`. *(Note: avoid `TSW` PBT variant which is lead-wave only like ESQ; if using TME Europe instead of Samtec direct, TE `825437-8` is an in-stock selectively gold-plated 1×8 RA alternative at `6.70 mm` height.)*
   - **Footprint & placement:** Custom KiCad footprint `Neuronic:Samtec_HTSW-108-08-L-S-RA_1x08_P2.54mm_Horizontal`, `8 × Ø1.02 mm` PTH holes (`Ø1.70 mm` pad), placed near `x = 56–60 mm` (posts projecting out to `x ≈ 49–50 mm` along the `-X` edge, centered at `y = 100 mm`, spanning `y = 91.11..108.89 mm`). Pin order matching A0.7's existing jack order: pin 1 `BIAS` (base only; unpopulated or NC on expansions), pins 2–7 `CH6..CH1`, pin 8 `REF` (base only). *(Or a 1×10 with 1 blank key pin isolating `BIAS` and `REF` from `CH1–CH6` — strongly recommended if E3 is ever pursued, though still unkeyed against 1×1 jumpers.)*

2. **Input protection network (UNCHANGED):**
   - Every protection component stays electrically identical: `R1–R12` & `R17–R18` (`2 × 100 kΩ 0.1 %` per channel/REF), `R20` (`1 MΩ`), `R21–R22` (`2 × 499 kΩ` BIAS limit), `C1–C6` (`470 pF C0G 1 %`), `C9` (`430 pF`), `C15` (`15 pF` trim), `C10` (`1.5 nF`), and `D1–D6, D9` (`BAV199` dual clamps) `[repo-verified hardware-a0.7/parts-a07.json]`.

3. **Impact on input-column routing (`x = 50..76 mm`, `y = 65..135 mm`):**
   - Currently, `J1–J6, J9, J10` sit at `x = 67.026 mm`, `y = 65..135 mm` in `10.00 mm` steps, each connected by an identical **`3.062 mm` straight horizontal `F.Cu` track** (`w = 0.2 mm`, no vias) directly into the first `0805` input resistor column at `x = 71.0 mm`, inside a `19 mm` wide ground-pour keepout (`x = 50..69 mm`) `[repo-verified neuronic_a07.kicad_pcb]`.
   - **Layout conflict:** Compressing 8 pins from a `70.0 mm` span (`y = 65..135`) into a `17.78 mm` 1×8 header span (`y = 91.1..108.9`) creates two choices:
     - *Option A (keep resistors at `y = 65..135`, fan out raw electrode tracks):* **Breaks `check_routing_a07.py` Check 1** (*"Each jack-to-first-resistor link, J9 included, is one straight F.Cu segment with no via; base REF chain has the same placement and link geometry as channel 1"* `[repo-verified check_routing_a07.py:11-13]`). Adds `25–35 mm` long diagonal raw-electrode tracks running closely parallel in the `x = 58..70 mm` zone, introducing unequal stray capacitance, inter-channel crosstalk ahead of the `200 kΩ` filters, and requiring `C15` stray-capacitance re-estimation.
     - *Option B (compact the entire input column `R1–R12, R17–R18, R21–R22, D1–D6, D9, C1–C6, C9, C15` to match `2.54 mm` pitch, or shrink the board height):* Major re-placement and re-routing of the entire analog front end (all `CONTACT_*`, `INPUT_RMID_*`, `EEG1..6`, `REF_FILTERED`, `BIASOUT`, and `AVDD_5V` clamp rails), invalidating the reviewed `d697a82` copper and Check 1/Check 15 geometry.
     - *(Option C: eight separate 1×1 right-angle pins at `y = 65..135` preserves the straight `3.062 mm` input tracks, but single-pin headers have almost zero mechanical retention in the PCB and bend immediately under cable force.)*

4. **Checks, re-review, effort, and schedule risk:**
   - **Files & tools to update/re-run:** `design-a07.json`, `parts-a07.json`, `mechanics-a07.json`, `make_footprints_a07.py`, `generate_a07.py` (schematic + netlist), `handroute_a07.py` (guarded copper edit), `bom_variants_a07.py`, `export_fab_a07.py`, `run_checks_a07.py` (all M2–M5 checks: `check_erc_a07.py`, `check_drc_a07.py`, `check_a07_netlist.py`, `check_padmap_a07.py`, `check_placement_a07.py`, `check_mech_a07.py`, `check_routing_a07.py`, `check_contact_faults_a07.py`, `check_jlc_a07.py`, `check_cam_via_mask_a07.py`, `check_fab_a07.py`, `check_variants_a07.py`, `check_silk_a07.py`), plus a fresh independent pre-order Gerber/DFM/analog review.
   - **Realistic effort & risk:** **1–2 full engineering days** for CAD/generator/check updates + **1–2 days** for re-export and independent pre-order sign-off (vs **0 days** for E1, or ~2–3 hours for the optional footprint-only REV-09 slot shrink). High schedule/regression risk for a board that already achieved `CONDITIONAL GO` with 0 P0/P1 findings `[repo-verified PREORDER_SIGN_OFF_REPORT.md:22-24]`.

---

### Q8. Cost per Channel Delivered to Bulgaria (6, 12, and 18 Channels)

**Method and transparency:**
- Currency conversion uses ECB 2026-12-10 (`1 EUR = 1.0855 USD`).
- Bulgarian VAT = **20 %** applied to all ex-VAT goods and freight.
- Electrode sets come in packs of 10 (`ceil(8/10) = 1` set for 6 ch; `ceil(14/10) = 2` sets for 12 ch; `ceil(20/10) = 2` sets for 18 ch). One container of Ten20 paste (`114 g` NFP jar or `3 × 114 g` CNSAC tubes) suffices across 6, 12, and 18 ch.
- **Shipping & BG customs assumptions (standalone vendor orders, incl. 20 % VAT where applicable):**
  - TME Bulgaria Economy road (`≤ 15 kg`): **€8.28 gross** (`€6.90 net` `[seller-listed tme.eu]`).
  - DigiKey Marketplace P1 shipment (US → BG freight `~$35` × 1.20 VAT): **€38.69** `[assumed]` *(Marketplace does not combine with standard DigiKey free shipping; `docs/PROCUREMENT.md:10`)*.
  - Sino-k Shenzhen → BG standard shipping (`~$12` × 1.20 VAT) + BG postal/courier customs brokerage (`€10`): **€23.27** `[assumed]`.
  - Neurofeedback Partner (DE → BG standard EU parcel): **€18.00 gross** `[assumed]` *(zero customs — intra-EU)*.
  - CNSAC MedShop (DE → BG EU parcel, modeled on CNSAC's €18 net France tier × 1.20 BG VAT): **€21.60 gross** `[assumed]` *(zero customs — intra-EU; carries BOTH electrodes and Ten20 paste in one shipment!)*.
  - OpenBCI (US → BG courier `~$35` × 1.20 VAT + `€12` BG customs brokerage): **€50.69** `[assumed]`.
  - Alibaba/Sinelink (historical `$23.50 / 10 pcs` shipped ex-VAT × `ceil(qty/10)` × 1.20 VAT + `€10` BG customs brokerage) `[assumed]` `[unverified live]`.

#### Unit Prices Used (Converted to EUR incl. 20 % BG VAT)

| Item | Native Unit Price | VAT in Native? | EUR Net | EUR incl. 20 % BG VAT | Evidence |
| --- | --- | --- | ---: | ---: | --- |
| P1 `8R003661901F` (jack) | `$5.18 USD` @ 1 | No | €4.77 | **€5.73** | Search lead `[unverified live]` |
| Sinelink `81000000040` (lot of 10 shipped) | `$23.50 USD` / 10 | No | €21.65 / 10 | **€25.98 / 10** (+€10 customs) | Historical `PROCUREMENT.md:11` `[unverified live]` |
| TE `825437-8` (1×8 RA gold header) | `$2.46 USD` @ 1 | No | €2.27 | **€2.72** | TME BG live `18:11Z` |
| Samtec `HTSW-108-08-L-S-RA` (1×8 RA LCP) | `$0.880 USD` @ 1 | No | €0.81 | **€0.97** | Samtec direct live `18:15Z` |
| Sino-k `SGE117DN` (10 gold cups) | `$29.99 USD` | No | €27.63 | **€33.15** | Sino-k live `18:04Z` |
| OpenBCI `GCE` 1 m (10 gold cups, header) | `$42.95 USD` | No (intl) | €39.57 | **€47.48** | OpenBCI live `18:06Z` |
| OpenBCI `TPE` (10 TP-to-header adapters) | `$37.95 USD` | No (intl) | €34.96 | **€41.95** | OpenBCI live `18:08Z` |
| CNSAC `CE-073c` (10 gold cups, 100 cm) | `€109.00 EUR` | No (`+MwSt`) | €109.00 | **€130.80** | CNSAC live `18:13Z` |
| CNSAC `CE-124` (10 shielded sint. Ag/AgCl) | `€180.00 EUR` | No (`+MwSt`) | €180.00 | **€216.00** | CNSAC live `18:13Z` |
| NFP `10-20-114` (Ten20 114 g jar) | `€16.13 EUR` | Yes (BG 20 %) | €13.44 | **€16.13** | NFP live `18:09Z` |
| CNSAC `CR-002` (Ten20 3×114 g tubes) | `€27.00 EUR` | No (`+MwSt`) | €27.00 | **€32.40** | CNSAC live `18:13Z` |

#### Delivered Totals & Per-Channel Cost (EUR incl. 20 % BG VAT) `[calculated]`

| Option | 6 ch Parts (incl. VAT) | 6 ch Delivered Total (**EUR/ch**) | 12 ch Parts (incl. VAT) | 12 ch Delivered Total (**EUR/ch**) | 18 ch Parts (incl. VAT) | 18 ch Delivered Total (**EUR/ch**) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **E1** (P1 + Sino-k + NFP Ten20) | €95.12 | **€175.05 (€29.18/ch)** | €162.65 | **€242.56 (€20.21/ch)** | €197.03 | **€276.92 (€15.38/ch)** |
| **E2** (Sinelink hist. + Sino-k + NFP Ten20) | €75.26* | **~€126.53 (€21.09/ch)** | €134.39* | **~€185.66 (€15.47/ch)** | €134.39* | **~€185.66 (€10.31/ch)** |
| **E3** (TE RA hdr + OpenBCI GCE + NFP Ten20) | €66.33 | **€143.30 (€23.88/ch)** | €116.53 | **€193.50 (€16.13/ch)** | €119.25 | **€196.22 (€10.90/ch)** |
| **E4a** (TE RA hdr + OpenBCI TPE + Sino-k + Ten20) | €93.95 | **€194.19 (€32.37/ch)** | €171.78 | **€272.02 (€22.67/ch)** | €174.50 | **€274.74 (€15.26/ch)** |
| **E4b** (P1 + CNSAC Gold 100 cm + CNSAC Ten20) | €209.04 | **€269.30 (€44.88/ch)** | €374.20 | **€434.46 (€36.21/ch)** | €408.56 | **€468.82 (€26.05/ch)** |
| **E4c** (P1 + CNSAC Sint. Ag/AgCl 75 cm + Ten20) | €294.24 | **€354.50 (€59.08/ch)** | €544.60 | **€604.86 (€50.41/ch)** | €578.96 | **€639.22 (€35.51/ch)** |

*\*E2 parts figure includes historical Sinelink shipping ($23.50/10 shipped ex-VAT × 1.20 VAT); `€10` BG customs brokerage is added in the delivered total.*
*Bundled-order sensitivity for E3 (Mouser BG `UDL-GOLD-CUP-ELECTRODES`):* Mouser BG was blocked (price/stock `[unverified]`). If Mouser BG sells `UDL-GOLD-CUP-ELECTRODES` (10 cups + 15 g Ten20) near `€50–€60` incl. VAT and it ships free alongside the main A0.7 Mouser BOM order, plus `Samtec HTSW-108-08-L-S-RA` (€0.97 incl. VAT/board) riding on the Samtec ESQ order, E3's marginal cash outlay could drop to `~€55–€65` at 6 ch (`~€9–€11/ch`) — **before** accounting for the PCB respin, re-review effort, and permanent loss of DIN 42802 / IEC 60601-1 §8.5.2.3 compliance.

---

### Q9. Overall Performance Ranking

Ranked from best (**1**) to worst (**6**) across signal quality (noise, drift, stability), usability, and safety:

1. **E4c (P1 DIN 42802 + CNSAC Sintered Ag/AgCl 75 cm shielded + Ten20):** Best signal quality by a wide margin (non-polarizable sintered Ag/AgCl minimizes DC offset and slow drift per Tallgren 2005; shielded 75 cm cables suppress 50 Hz E-field pickup and cable sway artifacts; DIN 42802 touch-proof + 8.9–31.1 N retention; zero PCB change). Only drawback: highest cost.
2. **E4b (P1 DIN 42802 + CNSAC Gold Cup 100 cm + Ten20):** Best mechanical durability and EU clinical traceability among gold-cup options (10 µm gold over copper, Kevlar-core tinsel wire, 5,000-cycle DIN 42802 connector, verified specs; zero PCB change). Lower low-frequency stability than Ag/AgCl due to polarizable gold cups.
3. **E1 (P1 DIN 42802 + Sino-k `SGE117DN` + Ten20):** Same verified gold-plated P1 DIN 42802 board jack, same retention/safety/zero-respin upgrade path as E4b/E4c, at ~€94–€179 less than E4b/E4c at 6 ch; loses points only on unverified Sino-k gold thickness, unshielded leads, and open V-07 caliper gate.
4. **E2 (Sinelink `81000000040` + Sino-k `SGE117DN` + Ten20):** Potentially equivalent to E1 if sample-qualified, but currently ranked below E1 due to unverified PCB fit, unverified contact plating/extraction force, and PBT-vs-PVC contradiction.
5. **E4a (2.54 mm RA header + OpenBCI `TPE` adapter + Sino-k):** Retains DIN 42802 at the electrode end but breaks IEC 60601-1 §8.5.2.3 and mechanical reliability at the board header, adds an extra series contact + 305 mm of unshielded adapter wire, forces a PCB respin, and costs more than E1.
6. **E3 (2.54 mm RA header + UDL / OpenBCI jumper gold cups):** Worst mechanical reliability (0.3–0.56 N retention, 25–50 tin cycles), highest connector-artifact risk (tin-on-gold fretting pops, REF micro-opens), highest mis-plugging risk (especially UDL's all-black leads), permanently non-compliant with IEC 60601-1 §8.5.2.3, and requires a full PCB respin.

---

## 4. Candidate Offer Table (Required Schema)

All offers below were checked on **2026-12-10**. Prices on blocked sites are explicitly marked `[unverified live]` and NOT treated as in-stock proof.

| line ID | reference designators | required spec | MPN offered | manufacturer | package | seller | seller SKU | product URL | stock shown | price breaks | unit price at chosen qty | chosen qty | currency | VAT included? | timestamp (UTC) | evidence method | substitution status | notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---: | ---: | --- | --- | --- | --- | --- | --- |
| L15 | J1–J6, J9, J10 | Right-angle 1.5 mm DIN 42802 touch-proof PCB jack, Au signal pin, PBT, 10 mm pitch | 8R003661901F | P1 Technologies | THT RA 3-pin | DigiKey US (Marketplace) | 4081-8R003661901F-ND | https://www.digikey.com/en/products/detail/p1-technologies/8R003661901F/26236181 | Unverified live (Cloudflare block; search lead only) | 1+: 5.18; 1000+: 3.06; 5000+: 2.76 (search lead) | 5.18 | 8 | USD | No | 2026-12-10T18:05Z | aggregator / search lead (direct & browser blocked) | exact | Marketplace item (ships from P1 Roanoke, VA); DigiKey.bg cart dropped it historically (`docs/PROCUREMENT.md:10`). Choose qty 8 / 14 / 20 for 6 / 12 / 18 ch. |
| E-01 | J1–J6, J9, J10 (alt) | Right-angle 1.5 mm DIN 42802 touch-proof PCB jack, wave-solderable sibling | 8R004182801F | P1 Technologies | THT RA 3-pin (7.9 mm W) | DigiKey US (Marketplace) | 8R004182801F | https://www.digikey.com/en/products/detail/p1-technologies/8R004182801F/ | Unverified live (search lead says In Stock) | 1+: 6.04; 1000+: 3.99; 5000+: 3.66 (search lead) | 6.04 | 8 | USD | No | 2026-12-10T18:08Z | aggregator / search lead (`41828_dash50.pdf` DS-verified) | rule-compliant | Wave-solderable stamped version of 36619; same pin/tab pattern; body 7.87 mm W still clears 10 mm pitch; higher unit price than L15. |
| E-02 | J1–J6, J9, J10 (E2) | Lower-cost 3-pin DIN 42802 1.5 mm RA PCB jack (drop-in candidate) | 81000000040 | Shenzhen Sinelink Electronics | THT RA 3-pin | Sinelink Direct / Alibaba | 81000000040 / 62497934533 | https://www.sine-link.com/medical-cable-accessories/3-pin-socket-for-din42802 | Not shown (inquiry only; Alibaba page CAPTCHA-blocked) | Historical Dec-5 note: ~23.50 / 10 pcs shipped (unverified live) | 2.35 | 10 | USD | No | 2026-12-10T18:02Z | direct fetch (Sinelink) / blocked (Alibaba) | needs approval | **Non-franchised source.** No drawing published; PBT vs PVC contradiction on page; Alibaba `62497934533` CAPTCHA-blocked. NO-GO until drawing + sample verified. |
| E-03 | Off-board (E1/E2/E4a) | 10-lead reusable gold-plated cup EEG electrodes, female 1.5 mm DIN 42802 | SGE117DN | Sino-k Medical | Pack of 10 leads (PE bag, 200 g) | Sino-k Medical (sinokmed.com) | SGE117DN (variant 42757052924081) | https://www.sinokmed.com/collections/ecg-cables/products/eeg-cable-10-leadwires-golden-plated-cup-electrodes?variant=42757052924081 | Available (`available: true`; exact qty hidden) | 1+: 29.99 | 29.99 | 1 | USD | No | 2026-12-10T18:04Z | browser (`preview_evaluate` + Shopify `.js`) | needs approval | **Non-franchised source.** Female 1.5 mm DIN plugs visually verified; widest grip OD `[unverified]` (V-07 open); no paste; `"1.9m"` length/dia typo; choose qty 1 / 2 / 2 for 6 / 12 / 18 ch. |
| E-04 | Off-board (E3) | 10-lead gold-plated cup EEG electrodes, 2.54 mm female jumper, + 15 g Ten20 | UDL-GOLD-CUP-ELECTRODES | Upside Down Labs / Crowd Supply | Kit: 10 leads (1 m) + 15 g Ten20 (search lead) | Mouser Bulgaria | UDL-GOLD-CUP-ELECTRODES | https://www.mouser.bg/en/ProductDetail/Crowd-Supply/UDL-GOLD-CUP-ELECTRODES?qs=4dK74SdgGty%252BVJLgEsWxTQ%3D%3D | Unverified (Akamai Access Denied) | Unverified (blocked) | — | 1 | EUR | No | 2026-12-10T18:06Z | blocked (both HTTP & browser denied) | needs approval | Could not read live price or stock. Visually verified on UDL Store: all-black 1 m wires, 1×1 2.54 mm DuPont crimps (silver/tin-colored tangs). Requires PCB respin (E3). |
| E-05 | Off-board (E3 alt seller) | 10-lead gold-plated cup EEG electrodes, 2.54 mm female jumper (no paste) | UDL-GOLD-CUP-ELECTRODES | Upside Down Labs | Pack of 10 leads (1 m, all-black) | Tindie (Upside Down Labs) | 37404 | https://www.tindie.com/products/upsidedownlabs/gold-cup-electrodes-pack-of-10/ | In Stock (exact qty not shown) | 1+: 49.49 | 49.49 | 1 | USD | No | 2026-12-10T18:07Z | direct fetch | needs approval | **Does NOT ship to Bulgaria** (`"No rates are available for shipping to Bulgaria"`). Ships from India; paste not included; requires PCB respin. |
| E-06 | Off-board (E3 benchmark) | 10-lead gold-plated cup EEG electrodes, color-coded 1 m ribbon, 2.54 mm female header | GCE | OpenBCI | 10-wire ribbon, 1 m, 26 AWG PVC | OpenBCI Shop | GCE (variant 37345591591070) | https://shop.openbci.com/products/openbci-gold-cup-electrodes?variant=37345591591070 | Available (`available: true`; exact qty hidden) | 1+: 42.95 | 42.95 | 1 | USD | No | 2026-12-10T18:06Z | browser (`preview_evaluate` + Shopify `.js`) | needs approval | BG storefront shows `€42.95`, `.js` base `4295` ($42.95); policy explicitly states international prices exclude import VAT/customs. 1.5 m variant sold out. Requires PCB respin. |
| E-07 | J_ELEC (E3 PCB header) | 1×8 right-angle 2.54 mm THT pin header, 10 µ" Au post, high-temp LCP, lead-free | HTSW-108-08-L-S-RA | Samtec | THT RA 1×8, 3.09 mm H, 2.29 mm tail | Samtec Direct | HTSW-108-08-L-S-RA | https://www.samtec.com/products/htsw-108-08-l-s-ra | 245 pcs ("Ships Tomorrow") | 1+: 0.880; tier breaks down to 0.233 | 0.880 | 1 | USD | No | 2026-12-10T18:15Z | direct fetch (`tsw_th.pdf` DS-verified) | needs approval | Passes A0.7 height rule with +6.61 mm slack vs 11.05 mm; could ride on Samtec ESQ shipment. Requires E3 PCB respin (qty 1 / 2 / 3 for 6 / 12 / 18 ch). |
| E-08 | J_ELEC (E3 PCB header EU) | 1×8 right-angle 2.54 mm THT pin header, selectively gold-plated | 825437-8 | TE Connectivity | THT RA 1×8, 6.7 mm H, 3.2 mm tail | TME Bulgaria | 825437-8 | https://www.tme.eu/bg/en/details/825437-8/pin-headers/te-connectivity/ | 246 pcs in TME stock | 1+: 2.46; 25+: 1.88; 50+: 1.71 | 2.46 | 1 | USD | No | 2026-12-10T18:11Z | browser (`preview_evaluate`) | needs approval | EU stock (Poland); TME BG Economy shipping €6.90 net (€8.28 gross). Passes A0.7 height rule (+2.09 mm slack). Requires E3 PCB respin. |
| E-09 | J_ELEC (E3 shrouded alt) | 2×5 right-angle 2.54 mm shrouded IDC box header, gold-plated | DS1013-10RSIB | Connfly | THT RA 2×5 shrouded IDC | TME Bulgaria | ZL231-10KG | https://www.tme.eu/bg/en/details/zl231-10kg/idc-connectors/connfly/ds1013-10rsib/ | 52,597 pcs in TME stock | 5+: 0.181; 50+: 0.123 | 0.181 | 5 | USD | No | 2026-12-10T18:16Z | browser (`preview_evaluate`) | needs approval | MOQ 5 ($0.91 net). Keyed only if leads are re-pinned into one 2×5 IDC/crimp housing; ~9.1 mm body fails literal 11.05 mm stack check (-0.11 mm). Requires PCB respin. |
| E-10 | Off-board (E4a adapter) | 10-way DIN 42802 male pin to 2.54 mm female header adapter cable (305 mm) | TPE | OpenBCI | 10-wire ribbon, 12 in, 26 AWG PVC | OpenBCI Shop | TPE (variant 31007211715) | https://shop.openbci.com/products/touch-proof-electrode-cable-adapter?variant=31007211715 | Available (`available: true`; exact qty hidden) | 1+: 37.95 | 37.95 | 1 | USD | No | 2026-12-10T18:08Z | browser (`preview_evaluate` + Shopify `.js`) | needs approval | Strictly dominated (E4a costs more than E1 at 6/12 ch and still forces PCB respin). Ex-import VAT/customs per seller policy. |
| E-11 | Off-board (E4b clinical gold) | 10-lead clinical reusable gold cup EEG electrodes (10 µm Au/Cu, Kevlar, DIN 42802) | CE-073c | CNSAC MedShop | Pack of 10 leads, 100 cm | CNSAC MedShop GmbH (DE) | CE-073c (variant 57254804193545) | https://www.cnsac-medshop.com/en/products/cnsac-gold-cup-electrodes-eeg-psg?variant=57254804193545 | Available (`available: true`; exact qty hidden) | 1+: 109.00 (75 cm 106.00; 150 cm 112.00) | 109.00 | 1 | EUR | No | 2026-12-10T18:13Z | browser (`preview_evaluate` + DS PDF verified) | rule-compliant | ISO 13485 EU supplier (ships from Germany, no customs). Full DS verified (5,000 mating cycles, ≤30 mV offset). Zero PCB change (mates with L15). |
| E-12 | Off-board (E4c sintered Ag/AgCl) | 10-lead clinical sintered Ag/AgCl EEG cup electrodes, **shielded** 75 cm cable, DIN 42802 | CE-124 | CNSAC MedShop | Pack of 10 leads, 75 cm shielded | CNSAC MedShop GmbH (DE) | CE-124 (variant 56677212389641) | https://www.cnsac-medshop.com/en/products/cnsac-sintered-ag-agcl-cup-electrodes?variant=56677212389641 | Available (`available: true`; exact qty hidden) | 1+: 180.00 (200 cm CE-128: 195.00) | 180.00 | 1 | EUR | No | 2026-12-10T18:13Z | browser (`preview_evaluate`) | rule-compliant | Top electrical performance (non-polarizable sintered Ag/AgCl + shielded cables). ISO 13485 EU supplier; zero PCB change (mates with L15). |
| E-13 | Consumable (paste, single jar) | Weaver & Co. Ten20 conductive & adhesive EEG paste (114 g / 4 oz jar, 3 yr shelf life) | 10-20-114 | Weaver and Company | 114 g (4 oz) jar | Neurofeedback Partner GmbH (DE) | 10-20-114 (variant 55308545524046) | https://neurofeedback-partner.com/products/ten20-114-g-dose-elektrodenpaste?variant=55308545524046 | Available (`available: true`; exact qty hidden) | 1+: 16.13 (228 g: 27.48) | 16.13 | 1 | EUR | Yes (20 % BG) | 2026-12-10T18:09Z | browser (`preview_evaluate` + Shopify `.js`) | rule-compliant | Lowest single-jar EU outlay for E1/E2/E3; BG locale includes 20 % VAT, plus EU shipping. |
| E-14 | Consumable (paste, 3-pack) | Weaver & Co. Ten20 conductive & adhesive EEG paste (3 × 114 g tubes, 3 yr shelf life) | CR-002 | Weaver and Company | 3 × 114 g tubes | CNSAC MedShop GmbH (DE) | CR-002 (variant 50108794175753) | https://www.cnsac-medshop.com/en/products/ten20-eeg-conductive-adhesive-paste?variant=50108794175753 | Available (`available: true`; exact qty hidden) | 1+: 27.00 | 27.00 | 1 | EUR | No | 2026-12-10T18:13Z | browser (`preview_evaluate`) | rule-compliant | Best unit cost per gram (€9.00 net / €10.80 incl. VAT per 114 g tube); combines onto one EU shipment with E-11 or E-12. |

---

## 5. Pages That Could Not Be Read (and Why)

Every failed or blocked page attempt during this run is logged below (no CAPTCHA or anti-bot challenge was bypassed or waited out):

1. `https://www.alibaba.com/product-detail/3-PIN-Socket-Female-Socket-for_62497934533.html` — Blocked by Alibaba anti-bot CAPTCHA (`punish/qrcode` on direct HTTP fetch at `2026-12-10T18:03Z`; title `"CAPTCHA Verification"` in browser at `2026-12-10T18:05Z`).
2. `https://www.digikey.com/en/products/detail/p1-technologies/8R003661901F/26236181` — Blocked by Cloudflare (`HTTP 403 Forbidden` on direct HTTP fetch at `2026-12-10T18:03Z`; browser title `"Just a moment..."` Turnstile challenge at `2026-12-10T18:05Z`).
3. `https://www.mouser.bg/en/ProductDetail/Crowd-Supply/UDL-GOLD-CUP-ELECTRODES?qs=4dK74SdgGty%252BVJLgEsWxTQ%3D%3D` — Blocked by Akamai/PerimeterX WAF (`"Access to this page has been denied"`, Ref `#0.92c1102.1796925944.7f958643`, in both direct HTTP fetch at `18:03Z` and browser at `18:06Z`).
4. `https://www.crowdsupply.com/upside-down-labs/neuro-playground-lite` — Blocked by Cloudflare (`HTTP 403` on direct HTTP fetch at `18:08Z`; browser title `"Just a moment..."` at `18:11Z`).
5. `https://bg.farnell.com/en-BG/samtec/tsw-108-08-g-s-ra/header-2-54mm-r-a-8way/dp/2402070` — `HTTP 403 Forbidden` on direct HTTP fetch at `18:08Z`.
6. `https://www.tme.eu/Document/e6e7a19696d09d8df5763386628b12ef/AMPMODU-Europ-1773393.pdf` — Cloudflare challenge on direct scripted PDF download at `18:10Z` (TME product pages themselves loaded cleanly in browser).
7. `https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/productspecificationpdf/704/70400/PS-70400-001.pdf` — Connection timed out on direct HTTP fetch at `18:12Z`.
8. `https://cdn.amphenol-cs.com/media/wysiwyg/files/documentation/gs-12-160.pdf` — `HTTP 403 Forbidden` on direct HTTP fetch at `18:11Z`.
9. `https://cdn.harwin.com/pdfs/M20_Component_Specification.pdf` — `HTTP 404 Not Found` at `18:11Z`.
10. `https://suddendocs.samtec.com/prints/tsw-1xx-xx-x-x-xx-xxx-mkt.pdf`, `https://suddendocs.samtec.com/qualification/tsw_ssw_qr.pdf`, and `https://suddendocs.samtec.com/catalog_english/tst.pdf` — `HTTP 403 Forbidden` on direct HTTP fetch at `18:12Z` / `18:15Z` (`tsw_th.pdf` catalog downloaded and read cleanly).
11. `https://www.sinelinkmed.com/` — Connection timed out at `18:08Z` (`sine-link.com` fetched cleanly).
12. `https://docs.upsidedownlabs.tech/hardware/accessories/gold-cup-electrodes/index.html` — `HTTP 404 Not Found` at `18:08Z` (`store.upsidedownlabs.tech` product page fetched cleanly).

---

## 6. Draft Seller Questions (Text Only — Not Sent)

### Draft 1 — Sino-k Medical (`SGE117DN`, E1 / E2)
> Subject: Technical dimensions & Bulgaria shipping inquiry — EEG 10-lead Gold Cup Set `SGE117DN`
>
> Hello,
> Could you please confirm the following specifications for SKU `SGE117DN` (10-lead gold-plated cup EEG electrode set, variant `42757052924081`) before we place an order?
> 1. What is the **maximum outer diameter (widest grip collar)** of the 1.5 mm DIN 42802 female touch-proof plug in millimeters? (Our PCB jacks are spaced on a 10.00 mm pitch, so plugs must be ≤ 9.6 mm wide to mate side by side.)
> 2. Could you share a mechanical drawing of the connector and confirm compatibility with P1 Technologies `36619` (`8R003661901F`) 1.5 mm touch-proof PCB jacks?
> 3. The product page states `cable diameter: 1.9m`. Please confirm the actual **lead length** (in meters), **wire outer diameter** (in mm), conductor gauge, and whether the leads are shielded or unshielded.
> 4. What is the cup base metal (copper, brass, or silver) and gold plating thickness (µm)?
> 5. What are the shipping cost, carrier options, estimated transit time, and IOSS/VAT handling for 1 set and 2 sets shipped to **Bulgaria (EU)**?
>
> Thank you.

### Draft 2 — Shenzhen Sinelink Electronics (`81000000040`, E2)
> Subject: Dimensional drawing, material confirmation & sample quote — 3-Pin DIN 42802 PCB Socket `81000000040`
>
> Hello,
> We are evaluating your 90° 3-pin DIN 42802 1.5 mm PCB socket (`P/N 81000000040`) as a potential drop-in match for an existing PCB footprint. Could you please provide:
> 1. The official **2D mechanical drawing (PDF)** with tolerances showing: signal pin diameter, signal-to-retention-tab X spacing, retention-tab Y spacing, retention-tab blade dimensions (length × thickness), pin length below the seating plane, body width/height, and front-face distance from the signal pin.
> 2. Confirmation of the **housing material** (your web page lists both `PBT` and `PVC`) and soldering temperature rating (hand solder / wave solder).
> 3. Signal pin and retention-tab **contact plating** (gold thickness over nickel?), rated extraction force (N), and mating-cycle life.
> 4. Confirmation whether Alibaba listing `62497934533` is this exact part (`81000000040`), and delivered pricing + shipping options to **Bulgaria (EU)** for 10, 20, and 30 pieces (black).
>
> Thank you.

### Draft 3 — P1 Technologies (`8R003661901F`, L15 / E1)
> Subject: Small-quantity quote & EU/Bulgaria delivery — `8R003661901F` (36619 Black 1.5 mm PCB Touch-Proof Jack)
>
> Hello,
> We are designing a small-batch prototype using P1 Technologies `8R003661901F` (black right-angle 1.5 mm touch-proof PCB jack, drawing `36619-50`). DigiKey's Bulgarian portal previously removed this Marketplace item from checkout carts.
> Could you please confirm:
> 1. Whether we can order **10, 16, or 22 pieces** directly from P1 Technologies (or through an EU distributor) for delivery to **Bulgaria (EU)**, including unit price, MOQ, lead time, and shipping cost.
> 2. Whether `8R003661901F` and the wave-solderable `8R004182801F` are both currently in stock for immediate dispatch, and your recommended hand-soldering temperature/dwell for `8R003661901F`.
>
> Thank you.

### Draft 4 — CNSAC MedShop GmbH (`CE-073c` / `CE-124` / `CR-002`, E4b / E4c)
> Subject: Plug outer diameter & Bulgaria shipping quote — `CE-073c`, `CE-124`, and `CR-002`
>
> Hello,
> Could you please confirm the following for delivery to **Bulgaria (EU, private B2C customer)**:
> 1. What is the **widest outer diameter (mm)** of the DIN 42802 1.5 mm plug grip on `CE-073c` (Gold Cup 100 cm) and `CE-124` (Sintered Ag/AgCl 75 cm)? Our PCB jacks are at 10.00 mm pitch, so plugs must be ≤ 9.6 mm wide to fit side by side.
> 2. For `CE-124` (Sintered Ag/AgCl 75 cm), could you share its technical datasheet (shielding type, cup diameter, conduction resistance, DC offset/drift, and mating-cycle rating)?
> 3. What is the standard shipping cost and transit time to Bulgaria for 1–2 sets of electrodes plus 1× `CR-002` (Ten20 3×114 g tubes)?
>
> Thank you.

### Draft 5 — Upside Down Labs (optional, only if E3 is reconsidered)
> Subject: Connector contact plating & Bulgaria availability — `UDL-GOLD-CUP-ELECTRODES`
>
> Hello,
> Could you please confirm for your `UDL-GOLD-CUP-ELECTRODES` (10-pack):
> 1. Are the 2.54 mm female crimp contacts **tin-plated** or **gold-plated**, and are all 10 lead wires black or color-coded in the current Mouser / Crowd Supply batch?
> 2. Does the Mouser/Crowd Supply SKU `UDL-GOLD-CUP-ELECTRODES` currently include a 15 g tube of Ten20 paste, and what is the gold plating thickness and base metal of the cups?
>
> Thank you.
