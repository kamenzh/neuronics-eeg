# Track B-JX: independent check of the electrode jack (L15)

Author: Claude Opus 5.5 (research track B-JX, independent of B-J). Written 2026-12-11, web evidence read 07:23–07:41 UTC. Repository at `9248e4f` (branch `t3/a0-7-parts-sourcing`, only `docs/procurement/` untracked). I did not read any `B-J-*` file.

**Safety:** these jacks and any leads are for bench fit and pull tests only. Electrodes stay off people on this unqualified assembly.

## Answer in one paragraph

Buy the **right-angle 1.5 mm DIN 42802 PCB socket "EE-B04"** on AliExpress. It is the same moulding as Sinelink `81000000040`, with byte-identical photos and the same dimensioned drawing. Two stores sell it: **YMS LIFE Store** (faster, €2.36 each) and **Ymslife Store** (cheapest, €2.49 each or €58.69 for 24, but delivery is about 11 Feb). Delivered to Bulgaria, including VAT and the EU €3 duty plus €2 handling fee, it costs about **€41 / €55 / €69** for 12 / 18 / 24 pieces. **The footprint does not need to change.** By my reading of the drawing, the geometry is within about 0.05 mm of `P1_36619_Touchproof_RA`, and even the less favourable reading still lands the tabs inside the existing slots. No main-stock distributor that I could read (DigiKey BG, TME, Reichelt, Conrad) has any DIN 42802 PCB jack, so the jacks cannot ride in the primary parcel. The old P1 `8R003661901F` page on DigiKey BG now says *"This product is no longer available at DigiKey"*.

## Offer table

Line ID L15 = J1–J6 on every board plus J9/J10 on the base. Required spec for every row: a real DIN 42802 touch-proof Ø1.5 mm shrouded male-pin PCB jack, through-hole, right angle, mating with a female DIN 42802 lead plug, fitting the 10.00 mm jack pitch and the 13.6 mm stack pitch.

| line ID | reference designators | required spec | MPN offered | manufacturer | package | seller | seller SKU | product URL | stock shown | price breaks | unit price at chosen qty | chosen qty | currency | VAT included? | timestamp (UTC) | evidence method | substitution status | notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L15 | J1–J6 (each board), J9, J10 | as above | EE-B04 "3 Pin Socket … Male PWB Socket for DIN 1.5mm" (= Sinelink 81000000040 moulding) | not stated (drawing watermark "EMSLIFE"; same photos as Sinelink) | THT right angle, 1 signal tail + 2 blade tabs | AliExpress, YMS LIFE Store (Trader) | item 1005003993455645, colours WHITE / Red (black sold out) | https://www.aliexpress.com/item/1005003993455645.html | Red 521, White 263, Black "Sold out" | €2.36 for 1+; extra 5 % off at 50+. Shipping to BG: €0.74 (1), €1.20 (2), €6.04 (4), €7.26 (6–50). One reading at qty 12 showed €10.90, but repeated reads at 12 gave €7.26 | €2.36 | 12 / 18 / 24 | EUR | yes ("Price includes VAT \| Import charges will apply") | 2026-12-11T07:24:59Z–07:28:23Z | browser, region cookie `region=BG`, `c_tp=EUR`, quantity field changed on the product page (no cart) | needs approval | **Recommended.** Delivery Dec 31–Jan 13 at qty ≥ 6. The gallery holds a dimensioned drawing with no tolerances. Model EE-B04 per spec block. 231 sold, 2 reviews |
| L15 | same | same | EE-B04 (same photos, byte-identical image files) | as above | as above | AliExpress, Ymslife Store | item 1005004050428720, SKUs "black/red/white 1pcs" and "… 24pcs" | https://www.aliexpress.com/item/1005004050428720.html | 1pcs SKUs: black 311, red 324, white 549. 24pcs packs: black 933, red 603, white 614 | €2.49 per piece (1pcs SKU); €58.69 per 24-pack (€2.445/pc). Shipping €2.44 at qty 1, 12 and 24 | €2.49 (10–22 pcs) or €2.445 (24-pack) | 12 / 18 / 24 | EUR | yes | 2026-12-11T07:30:54Z–07:31:34Z | browser, as above | needs approval | **Cheapest delivered.** Delivery estimate **Feb 11** (about 2 months). Black available. Gallery has the same drawing without the watermark |
| L15 | same | same | "din 1.5mm male PCB socket" HOD01-x | not stated | THT right angle, same form (gold-plated tabs in photos) | AliExpress, ECGEKGEEGEMG Store | item 4001044659086, colours HOD01-Y/B/R/W/G/BL | https://www.aliexpress.com/item/4001044659086.html | 961 available (default colour) | €19.99 per lot of 5; extra 20 % off at 100+ pcs. Shipping €4.51 at 1, 3, 4 and 5 lots | €4.00/pc | 15 / 20 / 25 (whole lots) | EUR | yes | 2026-12-11T07:38:58Z–07:39:24Z | browser | needs approval | Six colours. No drawing in gallery. Delivery Dec 31–Jan 13. Twice the unit price |
| L15 | same | same | 81000000040 | Shenzhen Sinelink Electronics | THT right angle | Alibaba.com, Sinelink | product 62497934533 | https://www.alibaba.com/product-detail/3-Pin-DIN42802-1-5-mm_62497934533.html | not readable (captcha) | yesterday's search card, not re-verified: US$1.35–2.35, MOQ 10 (2026-12-10 run, S-D track line 165) | not verified | — | USD | unknown | 2026-12-11T07:32:48Z, 07:33:02Z, ~07:40Z | browser and curl (desktop, m., german. mirrors and store page): all captcha | needs approval | Manufacturer page needs an inquiry (no price). Alibaba freight to BG unknown. Not price-competitive unless freight < ≈ €4 [calculated below] |
| L15 | same | same | 8R003661901F (P1 36619) | P1 Technologies | THT right angle (current footprint) | DigiKey Marketplace | — | https://www.digikey.bg/en/products/detail/p1-technologies/8R003661901F/26236181 | page says "This product is no longer available at DigiKey" | — (old plan: US$5.18) | — | — | USD | — | 2026-12-11T07:36:02Z | browser | exact | Baseline only. The P1 catalogue's "Buy It Now" links point to DigiKey, so there is no other retail route [seller-listed https://catalog.p1tec.com/?FILTER_FINDUSTRY=Medical&FILTER_FCATEGORY=Jacks&FILTER_FTYPE=PCB+Mount] |
| L15 | same | same | "2PCS Original MC DIN42802 … 65.3301 panel installation MLB1.5" | Stäubli (Multi-Contact) per title | **panel mount**, rear Ø1.9 mm pin | AliExpress (search card only) | item 1005011666496423 | https://www.aliexpress.com/item/1005011666496423.html | not opened | €26.99 per 2 (card) | €13.50/pc | — | EUR | yes (card) | 2026-12-11T07:24Z (search card) | browser search card | needs approval | **Rejected:** not a PCB part (Stäubli catalogue: panel terminal MLB1,5-R, Ø1.9 mm round connecting pin) and 5–6× the price [DS-verified Stäubli Medicalline catalogue, RS-hosted PDF, p. with "MLB1,5-R"] |

### Distributor main stock (would ride in the primary parcel)

| Seller | Query | Result | Timestamp (UTC) | Method |
| --- | --- | --- | --- | --- |
| DigiKey BG | `touchproof` | 43 results, only fuseholders, terminal-block accessories, 1 binding post and 1 banana item. No DIN 42802 jack | 07:35:38Z | browser |
| DigiKey BG | `touch proof jack` | "0 Results" | 07:35:12Z | browser |
| TME BG | `DIN 42802` (normal and full-data) | 1–2 hits: a HARTING DIN 41612 plug and a screwdriver. No jack | 07:34:14Z, 07:34:29Z | browser |
| TME BG | `touch proof` | 12 Fluke LAN testers only | 07:33:51Z | browser |
| Reichelt | `1.5mm touch proof`, `DIN 42802` | "had 0 results" (page titles) | ≈07:37Z | browser |
| Conrad DE | `DIN 42802` | 90 hits, all DIN screws, nuts and folders | 07:37:25Z | browser |
| Mouser BG | `touch proof` | **Access Denied** (bot rule) | 07:36:14Z | browser |
| Farnell BG | `touch proof 1.5mm` | **403** | 07:37:38Z | browser |
| FindChips | `8R003661901F` | "No results were found" | ≈07:38Z | direct fetch |

## 1. Findings and recommendation

### What the part is

- **It is a real DIN 42802 touch-proof jack of the same type as P1 36619.** The drawing shows a Ø1.5 mm male pin inside a Ø4.6 mm insulating bore (shroud OD Ø6.3), recessed **2 mm** behind the face. That is the shrouded male receptacle that accepts a female DIN 42802 lead plug. P1 36619's pin setback is 0.08 in ≈ 2.03 mm [DS-verified listing drawing, image `S2d331bd5bb8c4e8bbf643935b5d637f8H.jpg` on item 1005004050428720 and `S06f37db1bdc84f039198dea5e144eb4fQ.jpg` on item 1005003993455645] [repo-verified docs/procurement/a0.7-parts-2026-12-10/tracks/S-D-electrodes-run2-gpt-6.2-sol.md:45]. The listings call it "Designed for DIN 42802 1.5mm" (AI overview on the page) and "Male PWB Socket for DIN 1.5mm" (title). Neither cites a test report, so DIN 42802 / IEC 60601-1 §8.5.2.3 conformity is **seller-claimed, not certified** [seller-listed] [unverified].
- **It is the Sinelink 81000000040 moulding.** The drawing's numbers (19 overall, 6.4 square body, Ø6.3 shroud, Ø4.6 bore, 1.2 × 0.5 tabs, 8 mm tab-to-face, 2 mm setback) match the Sinelink drawing read on 2026-12-10, and the red-jack photo matches Sinelink's own. Both AliExpress stores use byte-identical image files (MD5-compared), so they are very likely the same source [calculated] [repo-verified S-D track line 37, 43–45].
- **Housing material is unknown.** The listing says "metal" (the contacts). Sinelink's page gives both PBT and PVC [seller-listed https://www.sine-link.com/medical-cable-accessories/3-pin-socket-for-din42802]. "High Temperature" is in the title, which suggests the resin is meant for soldering.
- **Retention force and mating-cycle life: not published** by any of the three AliExpress listings, the Sinelink page or the Alibaba card. P1 36619 publishes 2–7 lbf (8.9–31.1 N) and 1000+ cycles [repo-verified S-D track line 70]. The jack must earn its rating on the bench (REV-09: about 30 N, 50 cycles).
- **"3 PIN" means one signal tail and two blade tabs.** Whether the tabs are electrically isolated from the pin is not stated. The footprint's tab pads have no net, so either way works electrically, but check continuity on arrival.

### Delivered cost to Bulgaria (EUR incl. 20 % VAT)

Rules in force on 2026-12-11:

- **IOSS VAT** is charged in the listed price ("Price includes VAT") [seller-listed].
- **€3 EU customs duty per item** applies to consignments ≤ €150 from 1 July 2026 until 1 July 2028. An "item" is a tariff classification, not a quantity: five T-shirts = €3. The legal basis is Council Regulation (EU) 2026/382 [DS-verified https://taxation-customs.ec.europa.eu/news/guidance-and-legal-text-temporary-flat-fee-low-value-imports-which-will-apply-until-1-july-2028-2026-06-08_en] [DS-verified https://commission.europa.eu/news-and-media/news/ensuring-fairness-and-safety-eur3-customs-duty-low-value-parcels-2026-06-29_en]. Bulgarian Posts confirms "a fixed customs fee of EUR 3 per item" from 1 July 2026 [seller-listed https://www.bgpost.bg/en/news/messages/7618].
- **€2 Union handling fee** applies from 1 November 2026 ("From 1 November 2026, the EU will apply the €2 Union handling fee") [DS-verified https://taxation-customs.ec.europa.eu/customs/eu-customs-reform_en]. A search snippet says the delegated act is Commission Delegated Regulation (EU) 2026/2152 at €2 per item, but EUR-Lex returned an empty page, so the per-item wording is [unverified].
- All jacks share one tariff line, so one order costs **€5.00 of import charges** [calculated], or **€6.00** if 20 % VAT is levied on them [assumed upper bound]. AliExpress shows these at checkout, which I did not open (it needs an account). The model below uses €5.00 and gives the €6.00 case in brackets. I assume no Bulgarian courier clearance fee under IOSS [assumed].
- Shipping is assumed VAT-inclusive, like the item price [assumed].

| Build (fitted + fit-test spares) | YMS LIFE EE-B04 (€2.36, ship €7.26) | Ymslife EE-B04 (€2.49 or 24-pack €58.69, ship €2.44) | ECGEKGEEGEMG HOD01 (€19.99/5, ship €4.51) |
| --- | --- | --- | --- |
| 6 ch: 10 pcs | 23.60 + 7.26 + 5 = **€35.86** (36.86) | 24.90 + 2.44 + 5 = **€32.34** (33.34) | 2 lots: 39.98 + 4.51 + 5 = €49.49 |
| 6 ch: 12 pcs | 28.32 + 7.26 + 5 = **€40.58** (41.58) | 29.88 + 2.44 + 5 = **€37.32** (38.32) | 3 lots (15): 59.97 + 4.51 + 5 = €69.48 |
| 12 ch: 16 pcs | 37.76 + 7.26 + 5 = **€50.02** (51.02) | 39.84 + 2.44 + 5 = **€47.28** (48.28) | 4 lots (20): 79.96 + 4.51 + 5 = €89.47 |
| 12 ch: 18 pcs | 42.48 + 7.26 + 5 = **€54.74** (55.74) | 44.82 + 2.44 + 5 = **€52.26** (53.26) | 4 lots (20): €89.47 |
| 18 ch: 22 pcs | 51.92 + 7.26 + 5 = **€64.18** (65.18) | 54.78 + 2.44 + 5 = **€62.22** (63.22) | 5 lots (25): 99.95 + 4.51 + 5 = €109.46 |
| 18 ch: 24 pcs | 56.64 + 7.26 + 5 = **€68.90** (69.90) | 58.69 + 2.44 + 5 = **€66.13** (67.13) | 5 lots (25): €109.46 |
| Ex-VAT, 12 pcs | goods 23.60 + ship 6.05 = €29.65, plus €5 charges | goods 24.90 + ship 2.03 = €26.93, plus €5 | — |
| Delivery shown | Dec 31 – Jan 13 | **Feb 11** | Dec 31 – Jan 13 |

All of the above is [calculated] from [seller-listed] page figures, except the €5/€6 import charges and the shipping VAT, which are [assumed] as described.

**Comparisons**

- **P1 baseline:** US$5.18 ÷ 1.0855 (ECB, 2026-12-10, the latest published at 07:39Z; today's rate comes out in the afternoon) = €4.77 ex VAT, €5.73 incl. VAT per jack. For 16 jacks that is €91.63 in parts alone, before Marketplace freight and import fees [calculated], and DigiKey BG now lists the part as unavailable.
- **Sinelink direct via Alibaba (unverified card):** at the top of the card range, US$2.35 → €2.16 ex VAT → €2.60 incl. VAT, so 16 pcs = €41.57 + freight F + €5. It only beats YMS LIFE for 16 pcs (€50.02) if F < €3.45 [calculated]. That is implausible for Alibaba courier freight [assumed], and the page could not be read.

**Does its own parcel win?** There is no alternative. No main-stock distributor I could read lists any DIN 42802 PCB jack, so the jack always costs a separate parcel. That parcel (€7.26 + €5) is still far cheaper than the P1 parts alone. It saves about €41–€45 against P1 parts-only at 16 pcs, more once P1 freight is added [calculated]. If track B-E buys DIN 1.5 mm electrode leads on AliExpress, both YMS stores also sell leads (seen as related items), so the jacks could share that parcel. A second tariff line would then add another €3 + €2 [DS-verified EU guidance: per item, by tariff classification].

### Recommendation

1. **YMS LIFE Store, item 1005003993455645 (EE-B04, white + red).** About €3 more than Ymslife, but it arrives about a month sooner. That matters because the footprint note says "Verify sample and finished slot fit before fabrication" [repo-verified hardware-a0.7/kicad/Neuronic.pretty/P1_36619_Touchproof_RA.kicad_mod:3], and V-07/REV-09 depend on a real jack. Buy **18 for 12 ch** (14 fitted + 4 fit-test), **€54.74** delivered (≤ €55.74). Black is sold out at this store, but jack colour is cosmetic: lead plugs carry the colour code.
2. **Ymslife Store, item 1005004050428720.** Choose this if a February arrival is acceptable or black jacks are wanted. 18 pcs = **€52.26** (≤ €53.26), and a 24-pack is €58.69.
3. **ECGEKGEEGEMG Store, item 4001044659086 (HOD01, 5-pack).** A fallback if both YMS stores run dry: same form, six colours, gold-plated tabs in photos, but €4.00/pc and no drawing in the gallery.

Before relying on a lot, measure on arrival: tail Ø and length, signal-to-tab X, tab spacing, face-to-signal distance, body height, and tab-to-pin continuity. Then run the REV-09 pull/cycle test and the V-07 two-adjacent-plug test with the chosen leads. These parts are **substitution status: needs approval** (not the CAD MPN, though footprint-compatible).

## Footprint check (no CAD change needed)

The current footprint is in [repo-verified hardware-a0.7/kicad/Neuronic.pretty/P1_36619_Touchproof_RA.kicad_mod:8–16]. Candidate numbers come from the untoleranced listing drawing (same drawing on both YMS stores). The X position assumes the "18.3" dimension runs from the far edge of the Ø1.5 tail to the face, which matches a pixel-scale check: 12.2 px/mm, so the 18.3 line ends about 0.7 mm behind the tail centre [calculated]. Plug faces −X.

| Feature | Current footprint | Candidate drawing | Delta | Fits? |
| --- | --- | --- | --- | --- |
| Signal tail / hole | (0,0), drill Ø2.10, pad Ø3.10 | tail Ø1.5 (no tol.) | 0.30 mm radial clearance | yes |
| Tab centre X | −10.16 | −(18.3 − 0.75 − 8 + 0.6) = **−10.15** | 0.01 | yes |
| Tab centre X, other reading of "18.3" (to tail centre) | −10.16 | −10.90 | 0.74 | **still yes:** blade X span 10.30–11.50 lies inside the slot span 8.06–12.26. The face would then overhang the edge 1.27 mm instead of 0.52 |
| Tab Y | ±2.54 (5.08 apart) | 5.0 apart → ±2.50 | 0.04 per tab | yes |
| Tab blade vs slot | slot 4.20 × 2.10, pad 5.0 × 2.9, no net | blade 1.2 × 0.5 | 1.50 mm (X) and 0.80 mm (Y) per side | yes, **loose**, same as P1. REV-09 applies unchanged (optional shrink to about 2.0 × 1.2 finished) |
| Face position | F.Fab face −17.526 → x = 49.50, 0.50 proud of edge x = 50.0 | 18.3 − 0.75 = **−17.55** → x = 49.476 | 0.024 | yes, 0.524 proud |
| Body length / rear | F.Fab −17.526…−2.54. Courtyard −18.03…+2.20 | body 14.95 → rear at −2.60. Bent-tail hood to 19 − 17.55 = **+1.45** | 0.06 / inside | yes |
| Body width | F.Fab ±3.175. Courtyard ±4.05 | 6.4 → ±3.20 (shroud Ø6.3) | 0.025 per side | yes, 3.6 mm between bodies at 10.00 pitch |
| Body height above board | 6.4 mm (P1, architecture §3.3) | 6.4 | 0 | yes |
| Tail length below body | ≈4.0 (P1) | 4.1 | +0.1 | yes |
| Protrusion below 1.6 mm board | ≈2.4 | 2.5 | +0.1 | yes |
| Pin axis above board | ≈3.2 (P1, centred) | ≈3.2 (centred in 6.4 square front view) [calculated] | ≈0 | yes, plug-to-plug geometry unchanged |
| Mating face | Ø1.5 male, 2.03 setback (P1) | Ø1.5 male, Ø4.6 bore, 2 setback | ≈0 | yes, by drawing |

**Stack check.**

- Nominal jack-over-jack clearance: 12.0 − 6.4 − 2.5 = **3.1 mm**, against 3.20 mm with P1 [repo-verified docs/A0_7_STACK_ARCHITECTURE.md:284–286] [calculated].
- Worst case, using the architecture's short 11.9 mm gap and thin 1.44 mm board, with ±0.3 mm assumed on body height and tail (the Sinelink drawing read yesterday gave ±0.3): 11.9 − 6.7 − (4.4 − 1.44) − 0.5 fillet = **1.74 mm** slack, against 1.87 mm with P1 [repo-verified docs/A0_7_STACK_ARCHITECTURE.md:306–308] [calculated] [assumed tolerances].
- The height rule `6.4 + 2.5 + 0.5 = 9.4 ≤ 12.0` passes [calculated].
- Horizontal 10.00 mm and vertical 13.6 mm plug pitch are set by the plug grip (V-07), not the jack. The jack's pin axis sits at the same height as P1's, so V-07 is unchanged.

**Conclusion:** no footprint change request is needed. If Kamen accepts REV-09's optional slot shrink, the same 2.0 × 1.2 mm finished slots suit this jack (blade 1.2 × 0.5), *only if* a measured sample confirms tab X = 10.15 ± 0.3. The other drawing reading (10.90) would not fit a 2.0 mm slot. **Do not shrink the slots before a sample is measured.**

## 2. Pages I could not read

- Alibaba product 62497934533 (desktop URL with both slugs, `m.alibaba.com`, `german.alibaba.com`) and store `sinelink.en.alibaba.com`: slider captcha (browser 07:32:48Z, 07:33:02Z; curl ≈07:40Z). Alibaba search HTML: captcha (≈07:40Z).
- Tradees Sinelink listing 637776: HTTP 404.
- Mouser BG search: "Access Denied" bot page (07:36:14Z). Farnell BG search: 403 (07:37:38Z). Octopart search: 403. Mouser and Farnell main stock are therefore **unverified**. No web search turned up a DIN 42802 PCB jack at either, and the P1 catalogue routes only to DigiKey.
- EUR-Lex Delegated Regulation 2026/2152: empty page. The €2 handling fee rests on the Commission's customs-reform page.
- AliExpress item 1005003864113968 (the EE-B04 listing found by web search): "page … can not be found". Item 1005004050452559 ("Multicolor 1 PIN Socket", €19.19): content did not load. Item 1005010159647486 ("1 PIN - DIN 1.5mm Red and Black", €43.69): not opened, the price is far above the shortlist.
- AliExpress checkout (exact import charges, combined shipping for mixed colours): needs an account. Not opened.
- Sinelink manufacturer page: readable, but no price, MOQ or downloadable drawing ("Send Inquiry" only).

## 3. Draft questions for sellers (not sent)

**To YMS LIFE Store / Ymslife Store (AliExpress messages):**

> Hello. For item 1005003993455645 / 1005004050428720 (3-pin DIN 1.5 mm PCB socket, model EE-B04):
>
> 1. Is this the same part as Sinelink 81000000040?
> 2. Please send the dimensioned drawing with tolerances. In the drawing, is "18.3" measured to the centre or to the edge of the Ø1.5 mm rear tail? Is "5" the centre distance between the two flat tabs?
> 3. What are the insertion and withdrawal forces with a standard female DIN 42802 lead plug, and how many mating cycles is it rated for?
> 4. Is it tested to DIN 42802 / IEC 60601-1 touch-proof requirements, and is there a report?
> 5. What is the housing material (PBT or PVC)? What is the contact plating, and the maximum soldering temperature and time?
> 6. Are the two flat tabs electrically connected to the pin?
> 7. For 18 pieces in mixed colours (white/red), is shipping to Bulgaria one parcel at €7.26 / €2.44, and are the EU import charges collected at checkout?

**To Sinelink (only if a direct order is considered):** the same questions 2–6 for 81000000040, plus: the price for 20 pcs, total freight to Bulgaria for a private buyer, and whether EU VAT and duty are collected at checkout (IOSS).

## Ranked shortlist

| Rank | Offer | 12 pcs / 18 pcs / 24 pcs delivered (incl. VAT, €5 import charges; €6 case +€1) | Footprint | Why |
| --- | --- | --- | --- | --- |
| **1 (recommended)** | YMS LIFE Store, AliExpress 1005003993455645, EE-B04 | **€40.58 / €54.74 / €68.90** | unchanged | Cheapest with a December–January arrival, dimensioned drawing in the gallery, 784 pcs in red/white |
| 2 | Ymslife Store, AliExpress 1005004050428720, EE-B04 | **€37.32 / €52.26 / €66.13** | unchanged | Cheapest delivered, black available, but arrives about Feb 11 |
| 3 | ECGEKGEEGEMG Store, AliExpress 4001044659086, HOD01 5-pack | €69.48 (15) / €89.47 (20) / €109.46 (25) | unchanged by photos, no drawing | Fallback stock (961), same form, twice the price |

For 10 / 16 / 22 pieces the rank-1 offer is €35.86 / €50.02 / €64.18, and rank 2 is €32.34 / €47.28 / €62.22.

**Recommendation:** order 18 × EE-B04 from YMS LIFE Store for the 12-channel build (**€54.74 delivered**, ≤ €55.74 if VAT is charged on the import fees). Keep the `P1_36619_Touchproof_RA` footprint unchanged. Measure a sample before deciding on the optional REV-09 slot shrink, and treat retention and cycle life as unproven until the bench pull test. This is a recommendation only. Nothing was ordered, carted or messaged.
