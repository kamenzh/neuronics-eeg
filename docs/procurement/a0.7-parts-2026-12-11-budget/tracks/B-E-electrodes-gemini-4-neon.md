# Track B-E: Phase 2 Electrode Leads and Conductive Paste (A0.7 Budget Re-Plan)

- **Run ID:** `B-E-electrodes-gemini-4-neon` (read-only research; only this report file created)
- **Date / UTC window:** `2026-12-11T06:54Z` – `2026-12-11T07:23Z`
- **Repository baseline:** branch `t3/a0-7-parts-sourcing`, HEAD `9248e4ffb870bda6a9f56426a7d55086bb69d47c` `[repo-verified]`
- **Buyer profile:** Private individual (B2C, non-VAT-registered) in Bulgaria (EU, EUR currency since 1 Jan 2026, 20 % standard VAT).
- **Scope note:** Electrodes and paste move to a **Phase 2** order (not in the Phase 1 bench bring-up order, which uses test signals for gates V-07…V-10 and P-05). Header/jumper-style leads are **excluded** per §4 of `docs/procurement/a0.7-parts-2026-12-10/REPORT.md` `[repo-verified]`.
- **No actions outside bounds:** No purchases, carts, logins, account creations, quote requests, uploads, or seller messages were executed; no personal data was entered anywhere; the single incognito browser tab opened for public pages was closed after inspection.

> **Safety.** Electrodes stay off people on this unqualified assembly. Shared-ground host buffers give no galvanic isolation, and the controller carrier, whole-system fault/leakage review, and bench measurements remain pending. Any electrodes and paste in Phase 2 are for bench fit tests and future post-qualification use only. `[repo-verified AGENTS.md]`

---

## 1. Exchange Rates, VAT, and 2026 EU Import Rules (Verified Live 2026-12-11)

- **ECB reference rates** (fetched `2026-12-11T06:55Z` from `https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml`; latest published ECB date is **2026-12-10** because the 2026-12-11 fix is not published until ~16:00 CET) `[official-source https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml]`:
  - `1 EUR = 1.0855 USD` → `1 USD = 0.921234 EUR` `[calculated]`
  - `1 EUR = 1.6486 AUD` → `1 AUD = 0.606575 EUR` `[calculated]`
  - `1 EUR = 7.2427 CNY` → `1 CNY = 0.138070 EUR` `[calculated]`
- **Bulgaria VAT & currency:** Standard Bulgarian VAT is **20 %**; Bulgaria adopted the euro on 1 Jan 2026 at `€1 = 1.95583 BGN` `[repo-verified docs/procurement/a0.7-parts-2026-12-10/tracks/S-E-logistics-gemini-4-neon.md:71-74]`.
  - German gross prices (19 % MwSt.) normalized to Bulgaria B2C gross (20 % VAT): `price_DE_gross / 1.19 × 1.20` `[calculated]`.
  - Net EU prices normalized to Bulgaria B2C gross: `price_net × 1.20` `[calculated]`.
- **EU low-value non-EU parcel rules in force on 2026-12-11** (re-verified live `2026-12-11T06:56Z`):
  1. **IOSS VAT (≤ €150 intrinsic value):** Platforms such as AliExpress (`region=BG`, `c_tp=EUR`) and eBay collect 20 % Bulgarian VAT at checkout; non-IOSS sellers (e.g., Sino-k) collect 0 % VAT, so 20 % BG import VAT is charged on `(goods + freight)` at customs `[official-source https://vat-one-stop-shop.ec.europa.eu/eur-3-customs-duty-vat-guidelines-2026-06-16_en]`.
  2. **Temporary €3 flat customs duty (in force 1 July 2026 – 1 July 2028):** Council Regulation (EU) `2026/382` abolished the €150 duty-free exemption and imposes **€3.00 per tariff category (item)** on distance-sale imports ≤ €150 from outside the EU `[official-source https://taxation-customs.ec.europa.eu/news/guidance-and-legal-text-temporary-flat-fee-low-value-imports-which-will-apply-until-1-july-2028-2026-06-08_en]` `[official-source https://www.bgpost.bg/news/messages/7609]`. One or two identical sets of gold-cup electrode leads share **1 tariff category (€3.00 total)**; adding a different product class (e.g., PCB sockets) in the same non-EU parcel adds a **second €3.00 duty + €2.00 UHF = +€5.00** `[calculated]`.
  3. **€2 Union Handling Fee (UHF, in force 1 November 2026):** **€2.00 per distinct item** on all B2C third-country e-commerce imports regardless of value, separate from and **cumulative with** the €3 duty and 20 % VAT, non-refundable on returns `[official-source https://www.bgpost.bg/news/messages/7718]`.
  4. **Bulgarian carrier / postal clearance fees:**
     - **Bulgarian Posts (`bgpost.bg`):** H7 reduced-dataset customs declaration fee for ≤ €150 IOSS postal parcels = **3.00 BGN incl. VAT = €1.53** `[official-source https://www.bgpost.bg/news/messages/6612]` `[calculated: 3 / 1.95583 = 1.5339]`.
     - **Express couriers (DHL / UPS / FedEx non-DDP):** minimum **€12.27–€15.00** disbursement fee per shipment `[repo-verified docs/procurement/a0.7-parts-2026-12-10/tracks/S-E-logistics-gemini-4-neon.md:87-90]`.
  5. **Live marketplace checkout disclosures observed on 2026-12-11:**
     - **AliExpress (`region=BG`, `2026-12-11T07:06Z`):** Displays `"Price includes VAT | Import charges will apply"` with popup: *"VAT, duty and clearance fees may vary based on the destination's customs regulations. The final total will be confirmed before payment at check out page."* Therefore, AliExpress models conservatively include **`+€6.53`** (`€3.00 duty + €2.00 UHF + €1.53 BGPost H7`) on top of AliExpress goods + shipping (best case `+€5.00` if AliExpress pre-collects duty+UHF with no postal H7 fee).
     - **eBay.de CONTEC listing (`256115932069`, country=`Bulgarien`, `2026-12-11T07:19Z`):** Displays **`"Versand: Kostenlos eBay SpeedPAK Economy ... Bei diesem Artikel sind die anfallenden Einfuhrgebühren schon inbegriffen - nach der Bezahlung entstehen Ihnen keine weiteren Kosten. Einfuhrgebühren: Inklusive Einfuhrgebühren."`** Modeled as **`€0.00`** extra on delivery (DDP), with an explicit caveat to confirm at checkout because the seller's legacy HTML description template still contains an outdated boilerplate non-DDP sentence.
- **Required electrode lead quantities:** 6 ch = 8 leads (`CH1–6 + REF + BIAS`) → **1 set of 10** (2 spares); 12 ch = 14 leads → **2 sets of 10** (6 spares); 18 ch = 20 leads → **2 sets of 10** (0 spares) `[repo-verified docs/procurement/a0.7-parts-2026-12-11-budget/tracks/briefs/B-E-electrodes-phase2.md:9]`.
- **Mechanical pitch constraint (V-07):** Saved A0.7 board places DIN 42802 jacks on **`10.00 mm` horizontal pitch** and **`13.60 mm` vertical stack pitch** (`9.60 mm` nominal max plug grip OD for `0.40 mm` horizontal clearance) `[repo-verified docs/reviews/a0.7-preorder-d697a82/PREORDER_SIGN_OFF_REPORT.md:423-441]` `[repo-verified docs/procurement/a0.7-parts-2026-12-10/tracks/S-D-electrodes-run2-gpt-6.2-sol.md:95]`.

---

## 2. Candidate Offers Table

Quantities are shown as `6 ch / 12 ch / 18 ch`. Unit prices show **net / gross (incl. 20 % BG VAT)** where converted. All timestamps are `2026-12-11` UTC.

| line ID | reference designators | required spec | MPN offered | manufacturer | package | seller | seller SKU | product URL | stock shown | price breaks | unit price at chosen qty | chosen qty | currency | VAT included? | timestamp (UTC) | evidence method | substitution status | notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E-01 | CH1–6, REF, BIAS (Phase 2) | 10-lead gold-cup EEG set, female DIN 42802 Ø1.5 mm, grip ≤9.6 mm | PRB143-P-10-72 (1.2 m variant) | Shenzhen Pray-Med Technology (HEPUPU label) | 10 leads, multicolor, 1.2 m | AliExpress (ShenZhen Pray-med Tech Co. Store) | 1005007436482485 (`1.2m`) | [product](https://www.aliexpress.com/item/1005007436482485.html) | 697 available (500+ sold, 4.8★/24) | 1.2 m €16.79 · 1.5 m €17.09 (603) · 1.9 m €18.79 (899) · 2.5 m €21.39 (907) | 13.99 net / 16.79 gross | 1 / 2 / 2 | EUR | Yes (20 % BG VAT via IOSS; "Import charges will apply") | 2026-12-11T07:06Z | browser (incognito, `region=BG`) | rule-compliant (bench/Phase 2) | **Lowest delivered cost at 12/18 ch.** Live BG freight: **€7.93** (1 set) / **€10.91** (2 sets). Photo visually confirms 10 gold-colored cups w/ hole + grey female DIN 1.5 mm plugs. Plating µm, shielding & grip OD unverified. Identical sister listing `1005009727539101` (908 avail, `07:15Z`). |
| E-02 | CH1–6, REF, BIAS (Phase 2) | Same (10-lead gold-cup, female DIN 1.5 mm) | CONTEC 10-lead gold cup (MPN unstated) | Contec Medical Systems Co., Ltd. | 10 leads, multicolor | eBay.de (`michewan-0`, CONTEC official, VAT `DE 342971658`) | 256115932069 | [product](https://www.ebay.de/itm/256115932069) | >10 available (10 sold) | 1 set AU $46.80 (eBay disp. ca. €28.29; ECB €28.39) | 23.66 net / 28.39 gross (AU $46.80) | 1 / 2 / 2 | AUD (EUR disp.) | Yes (incl. VAT + **"Inklusive Einfuhrgebühren"** DDP) | 2026-12-11T07:19Z | browser (incognito, country=`Bulgarien`) | rule-compliant (bench/Phase 2) | **Lowest delivered cost at 6 ch.** Free `eBay SpeedPAK Economy` to BG (`1000`). Platform commits €0 extra import fees on delivery (legacy description text contradicts — verify at checkout). Length, cup substrate, plating µm, shielding & grip OD unverified. |
| E-03 | CH1–6, REF, BIAS (Phase 2) | Same (baseline re-check) | SGE117DN | Shenzhen Sino-K Medical | 10 leads, PE bag | Sino-k (`sinokmed.com`) | SGE117DN (`42757052924081`) | [product](https://www.sinokmed.com/products/eeg-cable-10-leadwires-golden-plated-cup-electrodes?variant=42757052924081) | available=true (count hidden) | 1 set $29.99 (no tiers) | 27.63 net / 33.15 gross ($29.99) | 1 / 2 / 2 | USD | No (non-IOSS, non-DDP; +20 % BG VAT + fees on import) | 2026-12-11T07:02Z | browser (incognito, Shopify `.js`) | rule-compliant (baseline) | **Previous baseline — beaten by E-01 & E-02.** Freight to BG unpublished (requires cart/zip; assumed €14.40 gross Air Mail). Typo `"cable diameter: 1.9m"`. Plating, shielding & grip OD unverified. Sibling `SGE227DN` ($32.90) contradicts itself ("10 Leadwires" title vs "22 leads" body). |
| E-04 | CH1–6, REF, BIAS (Phase 2) | Same | Unstated (1 m / 1.5 m / 2 m variants) | Unstated (China) | 10 leads, multicolor | AliExpress (`SpO2 accessories Store`) | 1005003431845612 (`1M`) | [product](https://www.aliexpress.com/item/1005003431845612.html) | 9,534 avail (1 m; 155 sold, 4.8★/6) | 1 m €25.99 · 1.5 m €27.09 · 2 m €30.29 | 21.66 net / 25.99 gross | 1 / 2 / 2 | EUR | Yes (20 % BG VAT via IOSS; "Import charges will apply") | 2026-12-11T07:14Z | browser (incognito, `region=BG`) | rule-compliant | Live BG freight: €6.11 (1 set) / €10.29 (2 sets). Dominated by E-01 (`€38.63 / €68.80` vs `€31.25 / €51.02`). Same store's `1005009301791760` (`KT485`) is €25.99 + €21.92 ship (`07:05Z`). |
| E-05 | CH1–6, REF, BIAS (Phase 2) | Same | Unstated (1.5 m) | Unstated (China) | 10 leads, multicolor | AliExpress (`healthy beautiful Store`) | 32886160953 | [product](https://www.aliexpress.com/item/32886160953.html) | 925 available | 10-pc lot €34.29 | 28.58 net / 34.29 gross | 1 / 2 / 2 | EUR | Yes (20 % BG VAT via IOSS; "Import charges will apply") | 2026-12-11T07:12Z | browser (incognito, `region=BG`) | rule-compliant | Free shipping to BG, but higher unit price makes it cost €40.82 / €75.11 incl. €6.53 import fees — dominated by E-01 & E-02. |
| E-06 | CH1–6, REF, BIAS (Phase 2) | Same | Unstated (1.5 m gold-plated) | Unstated (China) | 10 leads, multicolor | AliExpress (`Dymeds Medical Store`) | 1005013243011020 | [product](https://www.aliexpress.com/item/1005013243011020.html) | 100 available | 1 €24.13 · ≥9 €23.40 · ≥15 €22.91 | 20.11 net / 24.13 gross | 1 / 2 / 2 | EUR | Yes (20 % BG VAT via IOSS; "Import charges will apply") | 2026-12-11T07:21Z | browser (incognito, `region=BG`) | rule-compliant | Live BG freight €7.07 (1 set). Dominated by E-01. (Note: BESDATA `1005012074131805` at €14.99 carries €38.82 shipping at qty 2 — rejected.) |
| E-07 | CH1–6, REF, BIAS (Phase 2) | Same (EU clinical 1-parcel option) | Friendship Medical 10-color Gold Cup (100/150 cm) | Friendship Medical Electronics (EU rep: Friendship Europe ApS, DK) | 10 leads, 10 mm cup w/ 2 mm hole, Teflon wire | TerniMed (Wolfram Droh GmbH, DE — EU, B2C verified) | TER-5029 | [product](https://www.ternimed.de/p/gold-cup-elektroden-10-farben-set-100-und-150-cm-100-cm) | Auf Lager (count hidden) | 1 set €68.50 net (100 cm & 150 cm same price) | 68.50 net / 82.20 gross | 1 / 2 / 2 | EUR | No (+20 % BG VAT at checkout) | 2026-12-11T07:23Z | direct fetch + browser variant check | rule-compliant | **Best all-EU 1-parcel medical option.** Published BG freight **€15.00 net (€18.00 gross)** for the whole parcel (leads + Ten20 E-15 together), €0 customs/duty/UHF. Confirm DIN 42802 grip OD & cup substrate. |
| E-08 | CH1–6, REF, BIAS (Phase 2) | Same (EU clinical reference) | CE-070c (75 cm) / CE-073c (100 cm) | CNSAC MedShop GmbH (DE — EU, B2C verified) | 10 leads, 10 µm Au on Cu, Kevlar tinsel TPU | CNSAC MedShop (DE) | CE-070c / CE-073c | [product](https://www.cnsac-medshop.com/en/products/cnsac-gold-cup-electrodes-eeg-psg) | available=true (count hidden) | 75 cm €106 net · 100 cm €109 net · 150 cm €112 net | 106.00 net / 127.20 gross | 1 / 2 / 2 | EUR | No (shows `zzgl. 19 % MwSt.`; +20 % BG VAT modeled) | 2026-12-11T07:17Z | browser (Shopify `.js`) | rule-compliant | Published BG freight **€18.00** (conservatively €21.60 gross). Documented 10 µm gold plating, 5,000 mating cycles. Dominated on price by TerniMed E-07 by €47–€92. |
| E-09 | CH1–6, REF, BIAS (Phase 2) | Same (dual-item factory option w/ B-J jack) | 81001100003 | Shenzhen Sinelink Electronics (CN, ISO 13485) | 10-color gold-plated Cu/Ag 10 mm cup, 1.0–2.5 m, DIN 42802 | Sinelink direct (RFQ) / Alibaba | 81001100003 | [product](https://www.sine-link.com/eeg-electrode/eeg-cup-electrode-cable/reusable-cup-electrodes.html) | RFQ only (not shown) | RFQ only (unpublished) | unverified | 1 / 2 / 2 | USD (assumed) | No (non-EU RFQ) | 2026-12-11T06:59Z | direct fetch | needs approval (RFQ) | **Dual-item manufacturer:** also makes `81000000040` 3-pin DIN 42802 PCB jack (Track B-J). Potential 1-parcel China shipment if B-J picks Sinelink; ask for DDP quote + drawings. |
| E-10 | CH1–6, REF, BIAS (Phase 2) | Same (EU low-price check — OUT OF STOCK) | DEG101500-PC (150 cm PVC) | FSM / Friendship Medical | 10 leads, 10 colors, disposable/PVC | Neurowebshop.eu (C-Naps, BE — EU) | DEG101500-PC | [product](https://neurowebshop.webshopapp.com/en/eeg-gold-cup-electrode-150-cm-10-colors-pvc-wire.html) | **Out of stock** | €19.06 net (PVC) · €49.56 (Silicone) · €52.82 (Teflon) — all OOS | — (OOS) | — | EUR | No (excl. 21 % BE VAT) | 2026-12-11T07:12Z | direct fetch | not in stock | All six FSM gold-cup SKUs showed `Availability: Out of stock`; excluded from ranking. |
| E-11 | CH1–6, REF, BIAS (Phase 2) | Same (EU / BG single-lead references — too costly) | 630-007 (NFP, 45 cm) / TE/C22-434 (Ilan BG, Ag/AgCl) | BrainMaster / Technomed | 1 single lead | Neurofeedback Partner (DE) / Ilan Medical (BG) | 630-007 / TE/C22-434 | [NFP](https://neurofeedback-partner.com/en/products/gold-elektroden-din-art-18) ; [Ilan](https://www.ilan.bg/e-store/271/3110/) | available=true (counts hidden) | NFP €14.40 gross/ea · Ilan €21.00 gross/ea | 12.00/14.40 (NFP) · 17.50/21.00 (Ilan) | 8 / 14 / 20 | EUR | Yes (20 % BG VAT) | 2026-12-11T07:16Z / 07:00Z | browser / direct fetch | needs approval | Per-single pricing (€115–€420 for 8–20 leads) is far above 10-pack sets; NFP adds €30.00 EU shipping. Ilan `TE/C22-434` is Ag/AgCl, not gold cup. |
| E-12 | Consumable (Phase 2) | EEG conductive **adhesive** paste (1 jar/tube, baseline re-check) | Ten20 Conductive Paste (114 g jar) | Weaver and Company | 1 × 114 g jar | Mindfield Shop (DE — EU) | PAS-T20-114 | [product](https://mindfield-shop.com/en/product/ten-20-electrode-paste-conductive-paste-electrode-adhesive-paste-114g/) | InStock / Add to cart (count hidden) | 1 jar €14.90 incl. 19 % DE VAT | 12.52 net / 15.03 gross | 1 / 1 / 1 | EUR | 19 % DE shown; 20 % BG modeled | 2026-12-11T06:58Z | direct fetch | exact (baseline) | **Lowest verified-price single Ten20 jar from EU.** BG shipping via DHL Paket International is calculated only at checkout (assumed **€15.00 gross**; range €10–€18 → **€30.03** est. delivered). |
| E-13 | Consumable (Phase 2) | EEG conductive **adhesive** paste (1 jar/tube, published EU freight) | Ten20 Conductive Paste (114 g jar / tube) | Weaver and Company | 1 × 114 g jar (`70500004`) or tube (`70500005`) | evidENT-Shop (DE — EU, B2C verified) | 70500004 / 70500005 | [jar](https://www.evident-shop.de/TEN20-Conductive-Elektrodenpaste-114-g-Dose/70500004/) ; [tube](https://www.evident-shop.de/TEN20-Conductive-Elektrodenpaste-114-g-Tube/70500005/) | Sofort verfügbar (1–3 days; count hidden) | 1 jar/tube €16.90 incl. 19 % DE VAT | 14.20 net / 17.04 gross | 1 / 1 / 1 | EUR | 19 % DE shown; 20 % BG modeled | 2026-12-11T07:14Z | direct fetch | exact | **Cheapest single Ten20 jar with published EU shipping:** €17.00 net (€20.40 gross; check EU zone vs €29 net) → **€37.44 delivered**. Zero customs. |
| E-14 | Consumable (Phase 2) | EEG conductive **adhesive** paste (Bulgaria local — QUOTE REQUIRED) | Ten20 (114 g tube) / SAC2 (100 g tube) | Weaver and Company / Spes Medica | 1 × 114 g tube / 1 × 100 g tube | Ilan Medical Bulgaria (Sofia/Varna/Plovdiv/Pleven/Stara Zagora) | 28442 (`Ten20`) / 39007 (`SAC2`) | [Ten20](https://www.ilan.bg/e-store/271/28442/) ; [SAC2](https://www.ilan.bg/e-store/271/39007/) | Listed (inquiry button; count & price hidden) | Not published online (quote required) | unverified | 1 / 1 / 1 | EUR | Yes (BG domestic) | 2026-12-11T07:00Z | direct fetch | exact (`Ten20`) / rule-compliant (`SAC2`) | **Best local Bulgaria lead to check before paying DE shipping:** single tubes listed in Bulgaria (0 € international freight, 0 € customs; free BG delivery >€100, else ~€4 domestic courier or Sofia pickup). Draft BG email in §8. |
| E-15 | Consumable (Phase 2) | EEG conductive **adhesive** paste (3-pack, bundled w/ E-07) | Ten20 Conductive Paste (3 × 114 g jars) | Weaver and Company | 3 × 114 g jars (342 g) | TerniMed (DE — EU, B2C verified) | TER-510153 | [product](https://www.ternimed.de/p/ten20-elektroden-paste-3-dosen-mit-114-g-oder-228-114-g-dose) | Auf Lager (count hidden) | 3-pack €28.00 net (€9.33 net/jar) | 28.00 net / 33.60 gross | 1 / 1 / 1 | EUR | No (+20 % BG VAT at checkout) | 2026-12-11T07:23Z | direct fetch + browser variant check | exact | Published BG freight **€15.00 net (€18.00 gross)** → €51.60 standalone, or **€33.60 incremental** in the same parcel as E-07. (CNSAC `CR-002` 3×114 g tubes: €27 net + €18 net ship = €54.00 gross, 960 in stock, `07:17Z`.) |
| E-16 | Consumable (Phase 2) | EEG conductive **adhesive** paste (1 jar, high EU freight) | Ten20 Conductive Paste (114 g jar) | Weaver and Company | 1 × 114 g jar | Neurofeedback Partner GmbH (DE — EU) | 10-20-114 | [product](https://neurofeedback-partner.com/en/products/ten20-114-g-dose-elektrodenpaste) | available=true (count hidden) | 114 g €16.13 · 228 g €27.48 (incl. 20 % BG VAT) | 13.44 net / 16.13 gross | 1 / 1 / 1 | EUR | Yes (20 % BG VAT auto-applied) | 2026-12-11T07:16Z | browser (incognito, `Bulgaria`) | exact | Published EU freight **€25.00 net (€30.00 gross)** makes 1 jar cost **€46.13 delivered** — dominated by E-12 & E-13. |
| E-17 | Consumable (Phase 2) | **NON-adhesive** EEG conductive paste (Bulgaria local, bench/cap only) | AC Cream (`ACCREAM250V`, 250 g tube) | Spes Medica S.r.l. | 1 × 250 g tube | Ilan Medical Bulgaria | ACCREAM250V (`37929`) | [product](https://www.ilan.bg/e-store/271/37929/) | Add to cart shown (count hidden) | 1 tube €15.00 incl. 20 % BG VAT | 12.50 net / 15.00 gross | 1 / 1 / 1 | EUR | Yes (20 % BG VAT) | 2026-12-11T07:00Z | direct fetch | needs approval (non-adhesive) | **Cheapest live-priced paste in Bulgaria (~€19.00 incl. ~€4 domestic courier).** WARNING: conductive paste only — **not adhesive** (cannot glue loose cups to scalp without tape/cap/net, unlike Ten20/Elefix/SAC2). |
| E-18 | Consumable (reference) | Elefix EEG conductive **adhesive** paste (bulk packs only in EU) | Elefix (3 × 400 g tins) | Nihon Kohden | 3 × 400 g tins (1.2 kg) | CNSAC MedShop (DE — EU) | CR-013/2 | [product](https://www.cnsac-medshop.com/en/products/elefix-adhesive-paste-400g-tube) | available=true (count hidden) | 3 × 400 g €95.00 net | 95.00 net / 114.00 gross | 1 / 1 / 1 | EUR | No (+20 % BG VAT modeled) | 2026-12-11T07:17Z | browser (Shopify `.js`) | rule-compliant | True adhesive EEG paste, but sold only in clinical bulk packs across EU webshops (TerniMed `TER-7203281`: €109.70 net for 3×400 g; `10×180 g` promo €80 net). Impractical vs single 114 g Ten20. |
| E-19 | Reference (NOT paste — excluded) | Abrasive skin-prep gel (for comparison only) | Neurprep (`NPREP120T-3`, 120 g) / Nuprep (`TER-510152`, 3×114 g) | Spes Medica / Weaver & Co. | 120 g tube / 3×114 g | Ilan Medical (BG) / TerniMed (DE) | NPREP120T-3 / TER-510152 | [Ilan](https://www.ilan.bg/e-store/271/37973/) ; [TerniMed](https://www.ternimed.de/p/nuprep-gel-hautvorbereitungsgel-3x-114-g-tuben) | In stock / Add to cart | Ilan €10.50 gross · TerniMed €33.00 net | 8.75/10.50 (Ilan) | 0 | EUR | Yes (Ilan) / No (TerniMed) | 2026-12-11T07:00Z / 07:18Z | direct fetch | **excluded (not a paste)** | **Do not substitute for Ten20/Elefix:** mildly abrasive skin-prep gel to lower stratum-corneum impedance before applying conductive paste. |

*(Cross-reference for Track B-J — PCB-mount DIN 42802 sockets found at dual-item sellers on AliExpress, not part of Phase 2 totals: `Ymslife Store` [`1005004050428720`](https://www.aliexpress.com/item/1005004050428720.html) 3-pin DIN 1.5 mm PCB socket €2.49 incl. VAT, 344 sold, `07:09Z`; `YMS LIFE Store` [`1005003993455645`](https://www.aliexpress.com/item/1005003993455645.html) 3-pin DIN 1.5 mm PWB socket €2.36 incl. VAT, 231 sold, `07:10Z`; `ECGEKGEEGEMG Store` [`4001044659086`](https://www.aliexpress.com/item/4001044659086.html) 1-pin HOD01 PCB socket 5 pcs/lot €19.99 incl. VAT, 42 sold, `07:08Z`. See §5 for full dual-item seller audit.)*

---

## 3. Delivered Phase 2 Cost Comparison to Bulgaria (EUR incl. 20 % VAT)

All totals below include **electrode leads + 1 conductive paste supply + freight + 20 % BG VAT + applicable 2026 EU non-EU import charges** (`[calculated]` from §1–§2). Numbers read directly from a seller page are marked **(read)**; numbers estimated where a seller hides freight behind checkout/cart are marked **(assumed)**.

### 3.1 Paste Standalone Delivered Cost (Bulgaria, EUR)

| Paste Option | Type | Goods net / gross (20 % BG VAT) | Freight to BG (incl. VAT) | Import / Customs | **Delivered Total incl. VAT** | Status & Basis |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| **Ilan BG `Ten20` (114 g) or `SAC2` (100 g)** (`E-14`) | Conductive **adhesive** paste | `[unverified]` (quote) | ~€4.00 **(assumed)** or €0 Sofia pickup | €0.00 (BG domestic) | **`[unverified]` (~€15–€24 est.)** | Ask Ilan first (§8 draft #4); avoids DE international parcel completely |
| **Mindfield DE `PAS-T20-114` Ten20 114 g** (`E-12`, baseline) | Conductive **adhesive** paste | €12.52 / €15.03 **(read + VAT adj.)** | €15.00 **(assumed DHL DE→BG; range €10–€18)** | €0.00 (intra-EU) | **€30.03** *(range €25.03–€33.03)* | Lowest verified-price single Ten20 jar; exact DHL rate only shown in checkout |
| **evidENT-Shop DE `70500004`/`05` Ten20 114 g** (`E-13`) | Conductive **adhesive** paste | €14.20 / €17.04 **(read + VAT adj.)** | €20.40 **(read: €17 net EU tier)** | €0.00 (intra-EU) | **€37.44** *(€51.84 if €29 net EU zone)* | Cheapest single Ten20 jar with **published** EU shipping |
| **Neurofeedback Partner DE `10-20-114` Ten20 114 g** (`E-16`) | Conductive **adhesive** paste | €13.44 / €16.13 **(read BG gross)** | €30.00 **(read: €25 net EU flat)** | €0.00 (intra-EU) | **€46.13** | Flat €30 EU freight kills single-jar economics |
| **TerniMed DE `TER-510153` Ten20 3 × 114 g** (`E-15`) | Conductive **adhesive** paste | €28.00 / €33.60 **(read net × 1.20)** | €18.00 **(read: €15 net BG flat)** | €0.00 (intra-EU) | **€51.60** *(€33.60 w/ E-07)* | Best EU 3-jar deal; €0 incremental freight when bundled with E-07 |
| **CNSAC DE `CR-002` Ten20 3 × 114 g** | Conductive **adhesive** paste | €27.00 / €32.40 **(read net × 1.20)** | €21.60 **(read: €18 BG, modeled net)** | €0.00 (intra-EU) | **€54.00** *(€32.40 w/ E-08)* | 960 in stock; slightly pricier than TerniMed |
| **Ilan BG `ACCREAM250V` AC Cream 250 g** (`E-17`) | Conductive paste (**NON-adhesive**) | €12.50 / €15.00 **(read BG gross)** | €4.00 **(assumed BG courier)** | €0.00 (BG domestic) | **€19.00** *(€15.00 Sofia pickup)* | Live-priced local BG option, **but non-adhesive** (bench/cap/tape only) |

### 3.2 Complete Phase 2 Delivered Cost (Leads + Paste, 6 / 12 / 18 ch, EUR incl. 20 % BG VAT)

Default paste pairing for non-EU lead candidates is **Mindfield Ten20 114 g (€30.03 est. delivered)** so every option is directly comparable against the prior Sino-k + Mindfield baseline; sensitivity with **published-freight evidENT-Shop Ten20 (€37.44)** and **local non-adhesive Ilan AC Cream (€19.00)** is also shown.

| Rank / Candidate | Leads Price/Set (incl. 20 % VAT) | Sets (6/12/18 ch) | Leads Freight (1 / 2 sets) | Leads Duty + UHF + Clearance | Leads-Only Delivered (6 / 12 / 18 ch) | Paste Delivered (EU/BG) | **Phase 2 Delivered Total (6 / 12 / 18 ch)** | **Cost / Ch (6 / 12 / 18 ch)** | Parcels |
| --- | ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| **#1 (REC for 12/18 ch):** AliExpress Pray-med `1005007436482485` (1.2 m) + Mindfield Ten20 | €16.79 **(read)** | 1 / 2 / 2 | €7.93 / €10.91 **(read)** | €6.53 **(assumed: €3+€2+€1.53)** | €31.25 / €51.02 / €51.02 | €30.03 **(€15.03 read + €15.00 ass.)** | **€61.28 / €81.05 / €81.05** | €10.21 / €6.75 / €4.50 | 2 |
| *— Same leads (1.2 m) + evidENT-Shop Ten20 (all freight published)* | €16.79 **(read)** | 1 / 2 / 2 | €7.93 / €10.91 **(read)** | €6.53 **(assumed)** | €31.25 / €51.02 / €51.02 | €37.44 **(read)** | **€68.69 / €88.46 / €88.46** | €11.45 / €7.37 / €4.91 | 2 |
| *— Same leads (1.5 m variant, +€0.30/set) + Mindfield Ten20* | €17.09 **(read)** | 1 / 2 / 2 | €7.93 / €10.91 **(read)** | €6.53 **(assumed)** | €31.55 / €51.62 / €51.62 | €30.03 **(est.)** | **€61.58 / €81.65 / €81.65** | €10.26 / €6.80 / €4.54 | 2 |
| *— Same leads (1.2 m) + Ilan BG AC Cream 250 g (NON-adhesive)* | €16.79 **(read)** | 1 / 2 / 2 | €7.93 / €10.91 **(read)** | €6.53 **(assumed)** | €31.25 / €51.02 / €51.02 | €19.00 **(€15 read + €4 ass.)** | **€50.25 / €70.02 / €70.02** | €8.38 / €5.83 / €3.89 | 2 |
| **#2 (CHEAPEST at 6 ch / DDP):** eBay.de CONTEC `256115932069` + Mindfield Ten20 | €28.39 **(read AU$46.80 @ ECB)** | 1 / 2 / 2 | €0.00 **(read Free SpeedPAK)** | €0.00 **(read SpeedPAK DDP)** | €28.39 / €56.78 / €56.78 | €30.03 **(est.)** | **€58.41 / €86.80 / €86.80** | €9.74 / €7.23 / €4.82 | 2 |
| *— Same CONTEC leads + evidENT-Shop Ten20 (all freight published)* | €28.39 **(read)** | 1 / 2 / 2 | €0.00 **(read)** | €0.00 **(read DDP)** | €28.39 / €56.78 / €56.78 | €37.44 **(read)** | **€65.83 / €94.22 / €94.22** | €10.97 / €7.85 / €5.23 | 2 |
| **#3 (Best 1-parcel EU clinical):** TerniMed DE `TER-5029` + `TER-510153` (3×114 g Ten20) | €82.20 **(read €68.50 net)** | 1 / 2 / 2 | €18.00 **(read €15 net, 1 parcel)** | €0.00 **(intra-EU)** | €100.20 / €182.40 / €182.40 | €33.60 **(read €28 net, €0 extra ship)** | **€133.80 / €216.00 / €216.00** | €22.30 / €18.00 / €12.00 | **1** |
| **Other AliExpress:** `healthy beautiful Store` `32886160953` (1.5 m Free Ship) + Mindfield Ten20 | €34.29 **(read)** | 1 / 2 / 2 | €0.00 **(read)** | €6.53 **(assumed)** | €40.82 / €75.11 / €75.11 | €30.03 **(est.)** | **€70.85 / €105.14 / €105.14** | €11.81 / €8.76 / €5.84 | 2 |
| **Previous Baseline:** Sino-k `SGE117DN` (Air Mail est.) + Mindfield Ten20 | €33.15 **(read $29.99 ex VAT)** | 1 / 2 / 2 | €14.40 **(assumed €12 net)** | €6.53 **(assumed BGPost; €17–€20 if Express)** | €54.08 / €87.24 / €87.24 | €30.03 **(est.)** | **€84.11 / €117.26 / €117.26** | €14.02 / €9.77 / €6.51 | 2 |
| **Reference EU Clinical:** CNSAC DE `CE-070c` (75 cm) + `CR-002` (3×114 g Ten20) | €127.20 **(read €106 net)** | 1 / 2 / 2 | €21.60 **(read €18 BG, modeled net)** | €0.00 **(intra-EU)** | €148.80 / €276.00 / €276.00 | €32.40 **(read €27 net, €0 extra ship)** | **€181.20 / €308.40 / €308.40** | €30.20 / €25.70 / €17.13 | **1** |

*Ex-VAT goods + freight equivalents for the Top 3 (before non-VAT statutory €3 duty + €2 UHF):*
- **#1 AliExpress Pray-med (1.2 m) + Mindfield Ten20:** `€45.62` (6 ch) / `€62.09` (12 & 18 ch) ex VAT `[calculated: (16.79+7.93+30.03)/1.20 = 45.63; (33.58+10.91+30.03)/1.20 = 62.10]` plus €5.00 statutory duty+UHF and €1.28 ex-VAT H7 fee.
- **#2 eBay.de CONTEC + Mindfield Ten20:** `€48.68` (6 ch) / `€72.34` (12 & 18 ch) ex VAT `[calculated: 58.41/1.20; 86.80/1.20]`.
- **#3 TerniMed EU 1-parcel:** **`€111.50` (6 ch) / `€180.00` (12 & 18 ch) ex VAT** `[calculated: 68.50+28.00+15.00; 137.00+28.00+15.00]`.

---

## 4. Findings, Ranking, and Recommendation (Plain Words)

### Ranked Best Three

1. **Rank #1 — AliExpress `ShenZhen Pray-med Tech Co. Store` (`PRB143-P-10-72`, item `1005007436482485`, 1.2 m or 1.5 m) + Ten20 paste (Ilan BG quote first, else Mindfield `PAS-T20-114` / evidENT-Shop `70500004`) — €61.28 (6 ch) / €81.05 (12 & 18 ch) delivered incl. VAT.**
   - **Why it wins for 12/18 ch:** At €16.79 incl. 20 % BG VAT per 10-lead set (697 available, 500+ sold, 4.8★ across 24 verified reviews) plus €7.93 shipping for 1 set or €10.91 for 2 sets, Pray-med delivers two full 10-lead sets for **€51.02** even after budgeting the full 2026 EU non-EU import stack (`€3.00` duty + `€2.00` UHF + `€1.53` BGPost H7). That cuts **€36.21** off the previous Sino-k + Mindfield 12-ch Phase 2 baseline (€117.26 → €81.05) and eliminates Sino-k's opaque cart-only shipping and non-IOSS customs friction. Selecting the `1.5 m` variant costs only +€0.30/set (€81.65 for 12/18 ch).
2. **Rank #2 — eBay.de `CONTEC Medical Systems` (`michewan-0`, item `256115932069`) + Ten20 paste — €58.41 (6 ch) / €86.80 (12 & 18 ch) delivered incl. VAT.**
   - **Why it is #2 (and #1 for a 6-ch build):** Sold by CONTEC's official eBay store (99.8 % feedback, 10,555 items sold, EU VAT ID `DE 342971658`) with **free eBay SpeedPAK Economy shipping to Bulgaria** and an explicit platform-level **"Inklusive Einfuhrgebühren"** (all-in DDP) commitment. At 6 ch (1 set), its €28.39 all-in lead cost beats Pray-med (€31.25) by **€2.86** with zero post-office customs pickup hassle. At 12/18 ch (2 sets = €56.78), it trails Pray-med by €5.76, making it the best choice if Kamen wants DDP simplicity or orders only 1 set first to close V-07. *(Verify at checkout that eBay's SpeedPAK DDP overrides the seller's legacy boilerplate description; if €6.53 were charged on arrival, totals rise to €64.94 / €93.33.)*
3. **Rank #3 — TerniMed (`ternimed.de`, Germany EU, 1 parcel: `TER-5029` 10-color gold cups + `TER-510153` 3 × 114 g Ten20 + €15 net BG shipping) — €133.80 (6 ch) / €216.00 (12 & 18 ch) delivered incl. VAT.**
   - **Why it is the best all-EU clinical option:** Zero non-EU customs/duty/UHF, B2C explicitly accepted with 30-day statutory withdrawal, every single price and the **€15.00 net (€18.00 gross) Bulgaria parcel rate** published up front (zero assumed freight), EU-responsible medical importer (Friendship Europe ApS, Denmark) with tangle-free Teflon cables, and 3 × 114 g Ten20 jars riding free in the same parcel. It beats CNSAC's 1-parcel EU offer (€181.20 / €308.40) by **€47.40–€92.40**, though it costs €73–€135 more than the China marketplace options.

### Recommendation (One Clear Pick with Paste)

- **For the 12-channel budget plan, recommend Rank #1 (`AliExpress Pray-med 1005007436482485`, 2 × 10-lead sets, 1.2 m or 1.5 m) paired with 1 × 114 g Ten20 paste:**
  1. **Before ordering paste from Germany, send Draft #4 (§8) to Ilan Medical Bulgaria (`ilan.bg`, Sofia)** asking for the retail B2C price and Sofia pickup / domestic courier cost of their listed **Ten20 114 g tube (`28442`)** or **Spes Medica SAC2 100 g adhesive conductive paste (`39007`)**. If Ilan sells either locally for ~€15–€20 incl. VAT, total Phase 2 drops to **~€66–€75 delivered** for 12/18 ch!
  2. If Ilan declines B2C or quotes above ~€28 delivered, buy **Mindfield `PAS-T20-114` (Ten20 114 g jar, €15.03 incl. BG VAT)** if Mindfield's checkout DHL rate to Bulgaria is ≤ €22.40 gross (**est. €81.05 total for 12/18 ch**); otherwise use **evidENT-Shop `70500004`/`70500005`** (€37.44 published-freight total → **€88.46**).
  3. **If Kamen orders only 1 set first for V-07 caliper/fit testing (6-ch starter)**, **Rank #2 (`eBay.de CONTEC 256115932069`, €28.39 all-in DDP)** beats Pray-med by €2.86 and avoids Bulgarian Posts customs handling.
  4. **Wait on Phase 2 until Track B-J settles the PCB jack:** if Track B-J ends up ordering **`Sinelink 81000000040`** sockets directly from Sinelink via RFQ, ask Sinelink to quote **`81001100003`** gold-cup leads in the **same shipment** (§5 & §8 draft #1) — that could deliver matched sockets + leads in one parcel for even less.

### Paste vs. Abrasive Gel vs. Conductive Gel (Technical Classification)

| Product | Category | Adhesive? | Conductive? | Suitable as Phase 2 Cup-Electrode Paste? | Evidence |
| --- | --- | :---: | :---: | --- | --- |
| **Weaver Ten20** (`10-20-4`, 114 g jar/tube) | Conductive **adhesive** EEG paste | **Yes** | **Yes** | **Yes (recommended standard).** Holds cup electrodes in place without tape/cap; washable, non-drying; 3-yr shelf life stamped on jar. | `[DS-verified https://www.weaverandcompany.com/products/ten20/]` |
| **Nihon Kohden Elefix** (`Z-401CE` / `CR-013/2`) | Conductive **adhesive** EEG paste | **Yes** | **Yes** | **Yes technically, no on retail cost:** true Ten20 equivalent, but EU shops sell only 3×400 g or 10×180 g clinical boxes (€96–€132 gross). | `[seller-listed https://www.ternimed.de/p/nihon-kohden-elefix-elektrodenpaste-400-g-dose]` |
| **Spes Medica SAC2** (`39007` at Ilan BG) | Conductive **adhesive** EEG cream/paste | **Yes** | **Yes** | **Yes (strong Ten20 equivalent if Ilan quotes a fair single-tube price).** Water-washable, quick-setting adhesive cream for scalp cups. | `[seller-listed https://www.ilan.bg/e-store/271/39007/]` `[seller-listed https://www.ternimed.de/p/sac2-elektrodencreme-10x-100-g-tuben]` |
| **Grass / Natus EC2+** | Conductive **adhesive** electrode cream | **Yes** | **Yes** | **Yes technically, no on retail cost:** sold in clinical boxes (€99 net at Neurowebshop). | `[seller-listed https://neurowebshop.webshopapp.com/en/supplies/gels-and-pastes/]` |
| **Spes Medica AC Cream** (`ACCREAM250V` at Ilan BG, €15) | Conductive paste (**non-adhesive**) | **No** | **Yes** | **Bench/cap only (flagged).** Conducts inside cups, but does **not** hold loose cups on hair without a cap, net, or tape/SAC2 over-fixation. | `[seller-listed https://www.ilan.bg/e-store/271/37929/]` `[web-verified Spes Medica datasheet summary]` |
| **Weaver Nuprep** / **Spes Medica Neurprep** (`NPREP120T-3`) | **Abrasive skin-preparation gel** | **No** | Mild (prep only) | **NO — do not buy instead of paste.** Mildly abrasive scrub used *before* paste to lower skin impedance; cannot hold or bridge cup electrodes alone. | `[DS-verified https://www.weaverandcompany.com/products/nuprep/]` `[seller-listed https://www.ternimed.de/p/nuprep-gel-hautvorbereitungsgel-3x-114-g-tuben]` |
| **OneStep ClearGel / Neurgel / Saline (NaCl)** | Liquid / cap conductive gel or saline | **No** | **Yes** | **NO for loose gold cups.** Designed for syringe-filled EEG caps or felt-pad electrodes, not free-standing gold cups. | `[seller-listed https://www.ilan.bg/e-store/271/37977/]` `[seller-listed https://www.neurofeedback-partner.com/en/search?q=paste]` |

---

## 5. Dual-Item Sellers (Both Electrode Leads and PCB-Mount DIN 42802 Sockets)

| Seller | PCB-Mount DIN 42802 Socket Listed | Gold-Cup EEG Electrode Leads Listed | One-Parcel Verdict |
| --- | --- | --- | --- |
| **Shenzhen Sinelink Electronics (`sine-link.com` / Alibaba)** | **`81000000040`** (3-pin 90° DIN 42802 1.5 mm PCB socket — Track B-J drop-in E2 candidate) + `81000000041` panel socket `[seller-listed https://www.sine-link.com/medical-cable-accessories/3-pin-socket-for-din42802.html]` | **`81001100003`** (10-color gold-coated 10 mm copper/silver cup electrodes, 1.0–2.5 m, DIN 42802 1.5 mm) `[seller-listed https://www.sine-link.com/eeg-electrode/eeg-cup-electrode-cable/reusable-cup-electrodes.html]` | **BEST STRATEGIC MATCH.** RFQ-only (prices unverified live; Alibaba `62497934533` CAPTCHA-blocked). If B-J buys `81000000040` from Sinelink, add `81001100003` to the same shipment (note +€5 statutory EU duty+UHF for a 2nd tariff category if ≤€150, still cheaper than a second parcel). |
| **ECGEKGEEGEMG Store (`aliexpress.com/store/4689030`)** | **`4001044659086`** (`5pcs/lot din 1.5mm male PCB socket HOD01`, **1-pin**, €19.99/5 pcs) + `1005005447922646` double-row PCB socket `[seller-listed https://www.aliexpress.com/item/4001044659086.html]` | **`33002574927`** (€125.99) & **`32981084816`** (€127.39) — **50-pc packs only** (gold-plated copper cup, DIN 1.5 mm female plug) `[seller-listed https://www.aliexpress.com/store/4689030/pages/all-items.html?sortType=bestmatch_sort&SearchText=EEG&shop_sortType=bestmatch_sort]` | **Not economical / wrong jack footprint:** 1-pin HOD01 does not drop into the 3-pin P1 36619 footprint, and 50-pc electrode packs (€126) far exceed 1–2 sets at Pray-med (€17–€34). |
| **Ymslife Store (`aliexpress.com/store/912333459`)** *(sister: `YMS LIFE Store`, `store/1897422`)* | **`1005004050428720`** (`EE-B04` 3-pin DIN 1.5 mm PCB socket, €2.49/pc, 344 sold; sister `1005003993455645` €2.36/pc, 231 sold) `[seller-listed https://www.aliexpress.com/item/1005004050428720.html]` | **`1005009225185945`** (20 pcs gold-plated copper cup, €74.99) — **LISTED AS `2.0mm din style` (NOT 1.5 mm!)** `[seller-listed https://www.aliexpress.com/store/912333459/pages/all-items.html?sortType=bestmatch_sort&SearchText=EEG&shop_sortType=bestmatch_sort]` | **Incompatible leads as listed:** Do **not** bundle `1005009225185945` with DIN 42802 1.5 mm sockets unless seller confirms a 1.5 mm variant; €74.99 is also pricier than 2 × Pray-med sets. |

**Confirmed single-category sellers (do NOT sell PCB-mount DIN 42802 sockets — verified on 2026-12-11):**
- **Sino-k (`sinokmed.com`):** Leads only (no PCB sockets, no EEG paste).
- **AliExpress `ShenZhen Pray-med Tech Co. Store` (`store/1103601211`):** Leads/medical cables only (no PCB sockets, no paste).
- **Mindfield (`mindfield-shop.com`):** Ten20 paste & proprietary MindMaster/eSense accessories (no 10-pack gold cups, no PCB sockets).
- **TerniMed (`ternimed.de`), CNSAC (`cnsac-medshop.com`), Neurofeedback Partner (`neurofeedback-partner.com`), evidENT-Shop (`evident-shop.de`), Neurowebshop (`neurowebshop.webshopapp.com`), Ilan Medical (`ilan.bg`):** Medical consumables/electrodes/pastes only (no PCB-mount DIN 42802 sockets). *(Note: DigiKey BG and TME BG were already confirmed not to carry Ten20 paste in track G-1 `[repo-verified docs/procurement/a0.7-parts-2026-12-10/tracks/G-1-L10-and-paste-claude-opus-5-5.md:95]`.)*

---

## 6. Unknowns on Budget Marketplace Sets (Must Verify Before/At V-07)

| Unknown Parameter | Pray-med (`1005007436482485`) | CONTEC eBay (`256115932069`) | Sino-k (`SGE117DN`) | Why It Matters on A0.7 |
| --- | --- | --- | --- | --- |
| **Gold plating thickness (µm)** | `[unverified]` | `[unverified]` | `[unverified]` | Thin flash plating wears through after repeated cleaning, exposing substrate metal and causing galvanic DC offset/noise. |
| **Cup base material** | Copper (`[unverified]` on listing; catalog search mentions Cu/Ag-Cu) | `[unverified]` (title says `"Golden Plated Cup"`) | `[unverified]` | Brass/copper substrate corrodes faster if gold scratches compared to silver substrate. |
| **Cable shielding & conductor gauge** | `[unverified]` (assumed unshielded thin single TPU wire) | `[unverified]` (assumed unshielded) | `[unverified]` (assumed unshielded TPU) | Unshielded leads pick up 50 Hz mains and triboelectric cable-sway noise; requires bundling/strain relief on bench. |
| **Exact lead length** | Variant-selected (`1.2 m` / `1.5 m` / `1.9 m` / `2.5 m`) — verify received bag matches variant | `[unverified]` (omitted in title & description) | Contradictory (`"cable diameter: 1.9m"`; sibling `SGE227DN` contradicts 10 vs 22 leads) | Shorter leads (1.0–1.5 m) reduce 50 Hz capacitive pickup on the bench. |
| **Plug max grip width & boot OD (V-07!)** | **`[unverified]`** (photo shows slim grey molded DIN 1.5 mm female plugs, no dimensioned drawing) | **`[unverified]`** (no drawing) | **`[unverified]`** (no drawing) | **Critical gate V-07:** A0.7 jacks sit at **`10.00 mm` horizontal pitch** (`13.6 mm` stack pitch). Any plug grip/collar `> ~9.6 mm` wide will interfere side-by-side. Measure with calipers on arrival before releasing/locking final assembly. |
| **Plug contact plating & axial seating** | `[unverified]` | `[unverified]` | `[unverified]` | Must mate cleanly with P1 `8R003661901F` (or Sinelink `81000000040`) even if worst-case jack face sits 0.2 mm behind board edge (REV-09). |
| **Import-fee collection at checkout** | AliExpress warns `"Import charges will apply"`; confirm €3+€2 checkout vs BGPost pickup | eBay SpeedPAK states DDP `"Inklusive Einfuhrgebühren"`, but seller's old HTML description says non-DDP — verify checkout screen | Explicitly non-IOSS / non-DDP (buyer pays 20 % VAT + €3 + €2 + carrier fee on arrival) | Determines €0 vs €6.53 (postal) vs €17–€20 (express courier) extra cash on delivery. |

---

## 7. Pages That Could Not Be Read (and Why)

| URL | UTC Timestamp | Reason / Error | Impact / Mitigation |
| --- | --- | --- | --- |
| `https://www.alibaba.com/product-detail/3-PIN-Socket-Female-Socket-for_62497934533.html` | `2026-12-11T07:21Z` | Blocked by Alibaba `"CAPTCHA Verification"` slider in incognito browser (stopped immediately; CAPTCHA not touched) | Sinelink Alibaba live unit price/MOQ/shipping unverified; Sinelink manufacturer pages (`81000000040` & `81001100003`) read directly on `sine-link.com`. |
| `https://www.aliexpress.com/store/1897422/search?SearchText=EEG` (`YMS LIFE Store`) | `2026-12-11T07:11Z` | Redirected to AliExpress login wall (`/p/ug-login-page/login.html`; stopped immediately without logging in) | Product page `1005003993455645` was read directly, and sister store `Ymslife Store` (`store/912333459`) was read cleanly without login. |
| `https://www.sinokmed.com/products/...js` & `/products.json` (direct fetch) | `2026-12-11T06:57Z` | HTTP `429 Too Many Requests` on direct HTTP fetch | Read cleanly via incognito browser (`2026-12-11T07:02–07:03Z`). |
| `https://www.neurofeedback-partner.com/en/products/...` & `https://www.cnsac-medshop.com/en/products.json` (direct fetch) | `2026-12-11T06:59Z`–`07:06Z` | HTTP `429 Too Many Requests` on direct Shopify endpoints | Read cleanly via incognito browser (`2026-12-11T07:16–07:17Z`). |
| `https://www.spesmedica.com/en/products/ac-cream/` & `/sac2/` | `2026-12-11T07:06Z` | HTTP `403 Forbidden` on direct fetch | Verified AC Cream vs SAC2 function from Ilan BG, TerniMed product pages, and Spes Medica datasheet search summary. |
| `https://shop.somnomedics.de/en/Single-use-EEG-Cup-Electrodes-Silver-Silver-Chloride-Ag-AgCl/CE-101` | `2026-12-11T07:17Z` | Readable, but public price removed (`"Price on request" / "Request an offer"`) | Cannot price live today; excluded from active ranking. |
| `https://www.ilan.bg/e-store/271/28442/` (`Ten20`) & `/39007/` (`SAC2`) | `2026-12-11T07:00Z` | Readable, but no public price listed (inquiry only) | Covered by Draft Seller Question #4 (§8); `ACCREAM250V` (`37929`) and `Neurprep` (`37973`) did show live prices. |
| `https://mindfield-shop.com/en/shipping-costs/` (exact EUR fee to Bulgaria) & `https://www.sinokmed.com/pages/shipping-policy` (exact EUR/USD fee to Bulgaria) | `2026-12-11T06:58Z` / `06:57Z` | Intentionally not calculated in cart/checkout per no-cart / no-personal-data boundary | Modeled explicitly as **(assumed)** with ranges and sensitivity against published-freight sellers (`evidENT-Shop`, `TerniMed`, `AliExpress`, `eBay`). |
| `https://bgdent.com/` search (`EEG`, `Ten20`) & `https://orvosimuszer.eu/` search (`Ten20`) | `2026-12-11T06:59Z`–`07:14Z` | Search routes returned 0 matching product cards / redirected to generic gel category | No verified Ten20/gold-cup offer found there; excluded. |

---

## 8. Draft Questions for Sellers (Text Only — Not Sent)

Fill in bracketed fields before sending. Do not include personal data beyond what an inquiry requires. Electrodes remain bench-only until complete-system qualification passes.

### 1. Shenzhen Sinelink Electronics (`sales08@sinelink.com.cn`) — Combined 1-Parcel Quote (Jacks + Gold-Cup Leads)
> **Subject:** Combined sample quote to Bulgaria (EU): DIN 42802 PCB sockets `81000000040` + Gold-cup EEG leads `81001100003`
>
> Hello Sinelink Sales Team,
>
> For a university/school bench instrumentation prototype in Bulgaria (EU, private individual without VAT ID), I am evaluating ordering both of the following in one combined shipment:
> - **PCB sockets:** P/N `81000000040` (3-pin right-angle DIN 42802 1.5 mm PCB socket, black) — **16–18 pcs** (or 10–12 pcs / 22–24 pcs)
> - **Electrode leads:** P/N `81001100003` (10-color gold-plated 10 mm cup EEG electrode set, female DIN 42802 1.5 mm plugs, 1.0 m or 1.5 m cable) — **2 sets of 10** (or 1 set of 10)
>
> Could you please confirm:
> 1. Unit prices, MOQs, and stock availability for both part numbers, and whether they can ship together in one parcel.
> 2. Controlled mechanical drawings with tolerances for `81000000040` (confirming PBT vs PVC housing) and for the `81001100003` plug — specifically the **maximum outer width of the plug grip and flex boot** (two plugs must sit side by side at **10.00 mm pitch**).
> 3. For `81001100003`: cup base metal (copper vs silver), gold plating thickness (µm), conductor/shielding construction, and whether it has been tested mating directly into `81000000040`.
> 4. Shipping cost to Bulgaria, carrier, transit time, and whether you offer **DDP** delivery covering 20 % Bulgarian VAT, the EU €3/category customs duty, and the EU €2/item Union Handling Fee.
>
> Thank you,
> [first name]

### 2. AliExpress `ShenZhen Pray-med Tech Co. Store` (Item `1005007436482485`, `PRB143-P-10-72`)
> **Subject:** Technical specs & plug width for `PRB143-P-10-72` (1.2 m / 1.5 m, 10-piece EEG gold cup set)
>
> Hello,
>
> Before ordering 2 sets (1.2 m or 1.5 m) of listing `1005007436482485` (`PRB143-P-10-72`) to Bulgaria, could you please confirm:
> 1. Are all 10 cups **gold-plated** (10 mm diameter with central hole), and what are the cup base metal and gold plating thickness?
> 2. Are the instrument-end connectors standard **female Ø1.5 mm DIN 42802 touch-proof sockets**?
> 3. What is the **maximum outer diameter/width anywhere on the grey plug grip and strain-relief boot**? My PCB receptacles are spaced at **10.00 mm pitch**, so two plugs must fit side by side (`≤ 9.6 mm` max width).
> 4. Are the lead wires shielded or unshielded, and do you also sell 3-pin right-angle PCB-mount DIN 42802 1.5 mm sockets?
>
> Thank you,
> [first name]

### 3. eBay.de `michewan-0` / CONTEC Medical Systems (Item `256115932069`)
> **Subject:** Lead length, plug diameter & DDP confirmation for item `256115932069` to Bulgaria
>
> Hello CONTEC Team,
>
> I am looking at ordering 1 or 2 sets of `CONTEC EEG Cable 10-lead Leadwires Golden Plated Cup Electrodes Din 1.5mm` (`256115932069`) to Bulgaria. Could you please confirm:
> 1. What are the lead cable length, cup diameter, cup base metal/gold plating thickness, and whether the leads are shielded?
> 2. What is the **maximum outer width of the 1.5 mm DIN female plug grip/boot** (my board sockets are on a **10.00 mm pitch**)?
> 3. The eBay Bulgaria page shows **Free eBay SpeedPAK Economy** with **"Inklusive Einfuhrgebühren"** (all import charges included), while the older HTML description mentions buyers paying import duties. Can you confirm that shipping via eBay SpeedPAK to Bulgaria is fully DDP with no extra VAT, €3 duty, €2 EU handling fee, or courier clearance due on delivery?
>
> Thank you,
> [first name]

### 4. Ilan Medical Bulgaria (`office@ilan.bg` / `0700 17373`) — Local Paste Quote (Ten20 / SAC2)
> **Относно:** Запитване за цена и наличност за физическо лице — ЕЕГ паста `Ten20` (114 g) и `SAC2` (100 g)
>
> Здравейте,
>
> Планирам покупка като физическо лице за учебен инженерен проект (тестове на стенд) и се интересувам от единична бройка електропроводима лепяща паста от Вашия онлайн каталог:
> - **Електропроводима паста Ten20 (1 туба × 114 g)** — `ilan.bg/e-store/271/28442/`
> - **Лепяща електропроводима паста SAC2 (1 туба × 100 g)** — `ilan.bg/e-store/271/39007/`
>
> Бихте ли потвърдили:
> 1. Продават ли се по 1 бр. на физически лица и каква е цената с ДДС за всяка от двете пасти, както и актуалната наличност и срок на годност?
> 2. Каква е цената на доставката в България за поръчки под 100 € и възможно ли е лично получаване от офиса Ви в София (също и за `AC Cream 250g / ACCREAM250V`)?
>
> Поздрави,
> [име]

### 5. Mindfield Shop (`mindfield-shop.com`, Germany) — Exact DHL Shipping Cost to Bulgaria
> **Subject:** Shipping cost to Bulgaria for 1 × `PAS-T20-114` (Ten20 114 g jar)
>
> Hello Mindfield Support,
>
> As a private individual in Bulgaria (EU, no VAT ID), what is the exact DHL Paket International shipping cost (incl. 20 % Bulgarian VAT) for 1 × Ten20 Conductive & Adhesive Paste 114 g jar (`PAS-T20-114`), and what is the approximate remaining shelf life on current stock?
>
> Thank you,
> [first name]
