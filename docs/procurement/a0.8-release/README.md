# A0.8 RC1 cart changes (DigiKey BG and Mouser BG)

**[A0.8_RC1_cart_changes.xlsx](A0.8_RC1_cart_changes.xlsx)** lists only the changes to make in your saved carts for one base plus one expansion (12 channels) on A0.8 RC1 (PCB SHA-256 `1c4f9fe6…`). It is not a new full cart. No order, login, cart action or seller contact was made. As of 2026-12-15 the parts orders are cleared. Only the PCB waits for the jack/plug fit (V-07) and the fabricator CAM review. [Order plan](#order-plan-2026-12-15) [Sign-off](../../reviews/a0.8-release/SIGNOFF.md)

| Tab | Contents |
| --- | --- |
| Summary | Saved totals, net change, VAT estimate, baselines, evidence and order gate |
| DigiKey BG Changes | 35 rows against the saved DigiKey export: 17 line edits (replace, quantity, remove) and 18 additions |
| Mouser BG Changes | 3 additions against the saved Mouser export |
| Coverage check | Every fitted RC1 part: need, saved quantity, changes, final quantity and spare |

## Baselines

- **DigiKey:** your export `2026-12-12T090640.xlsx` from Downloads, saved 2026-12-12 17:17, 48 lines, €144.57. [Copy](baseline/digikey_cart_export_2026-12-12T090640.xlsx). It is newer than the copy in `a0.7-parts-2026-12-11-budget/kamen-final-carts/` (11:40): the two fuse lines are merged (still 2), B2B-XH-A is 1 instead of 2, and XHP-2 ×1 was added.
- **Mouser:** `kamen-final-carts/mouser_shopping_cart.xls`, export stamp 12-Dec-26 03:40:58, 5 lines, €101.34.
- Suggestions from later chats were not treated as cart contents. If your live cart has changed since these exports, set each line to the workbook's target quantity rather than applying the delta.

## Totals (before VAT and shipping)

| | DigiKey BG | Mouser BG |
| --- | ---: | ---: |
| Saved cart | €144.57 | €101.34 |
| Net change | +€10.52 | +€10.49 |
| New subtotal (estimate) | €155.09 | €111.83 |
| Bulgarian VAT 20 % (estimate) | €31.02 | €22.37 |
| Estimated total | €186.11 | €134.20 |

Shipping is assumed free because each cart keeps one ADS1299-6PAG above the free-delivery threshold; confirm at checkout. Cross-supplier moves share an ID: **X1** moves the 10 µF part to Mouser (C0805C106K3PACTU, out of stock at DigiKey), **X2** moves the clock to Mouser (SiT8008BIF11 2520, replacing the backordered 5032 line). Do both halves of each.

The net is positive because the saved carts predate the guard and reference parts, which A0.7 needed as well. Identified savings from part choices are about €19.8–20.7. [Breakdown](../../../hardware-a0.8/bom/BUYING_DELTA.md)

## Evidence and checkout uncertainty

- Saved lines use the export prices. New lines use dated search-index snapshots of public DigiKey/Mouser product pages, retrieved 2026-12-13 13:38 UTC, with crawl ages from "today" to five months. Where EU sites differed, the workbook uses the digikey.bg row if present, otherwise the highest price. [Snapshot rows](evidence/indexed-snapshots-2026-12-13.csv)
- Direct live reads of all 12 checked product pages were blocked by DigiKey and Mouser anti-bot pages. [Live-check log](evidence/live-check-2026-12-13.md). **Stock and price at your checkout are unverified.** Before paying, confirm "In stock" for the full quantity on every new line and reject any factory lead time.
- Rows with specific caveats: ADG4612BRUZ at Mouser (an older snapshot showed €5.62; buy at DigiKey if Mouser shows more than €5.24), SN74LVC1G17DBVR (use DigiKey 4518-SN74LVC1G17DBVRCT-ND if 296-11933-1-ND cannot ship 2), and the SiT8008BIF11 (last seen 579 in stock at Mouser Europe on 2026-12-12).

## Not in these carts

Touch-proof jacks 81000000040 ×14 (Alibaba, fit gate V-07 open), electrode leads (eBay H88222-1.5, 2 × 10; this replaced Sino-k on 2026-12-15, see the order plan below), Ten20 paste, AA cells, the SW1 header you already own, and the PCB (JLCPCB, after production-file approval). Optional and not added: one ESQ-106-13-G-D practice strip (+€3.12 at Mouser).

## Basket review, 2026-12-13

Kamen's carts after applying the workbook (DigiKey export 09:48, Mouser basket 09:51, local time) were checked against the RC1 purchasing BOM. Subtotals before VAT: DigiKey €154.76, Mouser €114.95, Mouser delivery €0.00. Nothing has been ordered.

- **Coverage.** Every fitted RC1 part is covered except the jacks and the owned SW1 header. The DigiKey export lists all lines as available except line 30, SN74LVC1G17DBVR (0 available, 2 on backorder). The Mouser export has no stock column. It prices ADG4612BRUZ at €3.23, which settles the price conflict above.
- **U8/U22 replacement.** Either TI SN74LVC1G17DBVT (same die and DBV package, small reel) or UMW SN74LVC1G17DBVR (DigiKey 4518-SN74LVC1G17DBVRCT-ND, the fallback named above). The UMW datasheet could not be downloaded here. Before buying, confirm its pin diagram: 1 NC, 2 A, 3 GND, 4 Y, 5 VCC. Neither position relies on partial-power-down (Ioff). U8's input is the bench marker through R75 47 kΩ, with the D16 BAV199 rail clamp. U22's input is Y1 on the same DVDD rail. The 2.048 MHz clock is far inside the speed of any LVC1G17.
- **Battery lead (Kamen's decision, 2026-12-13).** Owned jumper wires replace ASXHSXH22K305, so the XHP-2 housing on DigiKey line 40 is unused. Precautions:
  - solder and insulate each join separately;
  - mark J12.1 as positive;
  - check polarity with a meter before fitting the SW1 shunt;
  - make the connection with the cells out or the shunt removed.

  A loose lead can short upstream of F1.
- **Optional.** The third ESQ-106-13-G-D (Mouser line 2) is the practice strip, −€3.12 if dropped. Line 49 has 2.2 kΩ ×25 where 2 are needed; dropping to 2 saves €0.47.
- **Removed by Kamen.** The Geyer 12.94672 and 74HC00PW practice parts.

### Recheck of the 11:02 DigiKey and 11:01 Mouser carts

- **DigiKey:** 59 lines, €78.91. Every line is available and nothing is on backorder. U8/U22 now use UMW SN74LVC1G17DBVR ×2 (4518-SN74LVC1G17DBVRCT-ND); its pin diagram check above still applies. 2.2 kΩ is ×2.
- **Battery lead:** ASXHSXH22K305 is back in with XHP-2. This supersedes the jumper-wire plan. Cut the lead in half and put both contacts in the one housing.
- **Mouser:** 9 lines, €188.58, delivery €0.00. Both ADS1299-6PAG are here (×2 at €68.53), and REF3312AIDBZT moved here (×2 at €2.55).
- **Total:** €267.49 before VAT.
- **Coverage:** every fitted RC1 part is covered except the jacks and the owned SW1 header. The third ESQ-106 practice strip is still optional.
- **At checkout:** confirm Mouser stock for every line (the export has no stock column) and confirm that DigiKey shipping is still free.

## Order plan, 2026-12-15

Kamen's decisions (conversation-reported, 2026-12-15):

- **Jacks.** Buy the original Sinelink jacks from Alibaba item 62497934533. The seller sent the official drawing, 850002 (black = 850002-05), and confirmed that the listing is the product in the drawing. [Drawing copy](evidence/sinelink-850002-drawing-EN.pdf)
- **Electrodes.** Buy two sets of 10 gold-plated cup leads from eBay item 358524765445 (model H88222-1.5, DIN 1.5 mm, 150 cm TPU). The price is about US$50.50 for 20 with free shipping to Bulgaria, before tax, with estimated delivery 2026-12-28 to 2027-01-08. This **replaces Sino-k SGE227DN**. eBay refused automated access, so these listing details come from Kamen and were not read here.

The drawing was checked against the saved RC1 board. It fits every printed tolerance, so **no PCB or footprint change is needed.** [Fit review](../../reviews/a0.8-release/sinelink-850002-fit.md)

### Project cost

The cost uses an exchange rate of 0.92 EUR per USD, the early-December 2026 average. VAT is 20 %.

| Order | When | Before VAT | With VAT | Basis |
| --- | --- | ---: | ---: | --- |
| DigiKey BG, 59 lines | Now | €78.91 | €94.69 | Cart export 11:02, 2026-12-13 |
| Mouser BG, 9 lines | Now | €188.58 | €226.30 | Basket 11:01, 2026-12-13; delivery €0.00 |
| Alibaba, Sinelink 81000000040 black, about 16 | Now | about €30.91 | about €37.09 | **Placeholder.** Unverified historical US$1.35 each plus about US$12 shipping. Replace it with your checkout total. |
| eBay, H88222-1.5, 2 × 10 | Now | €46.46 | €55.75 | US$50.50, conversation-reported |
| Arrival fees, two parcels from China | On delivery | | about €16 | Assumed €3 EU duty plus handling, per parcel (2026-12-11 research) |
| **Orders now** | | **€344.86** | **about €430** | |
| JLCPCB, 5 boards, ENIG | **Hold** | | about €42 | 2026-12-11 public quote-form estimate, not re-quoted |
| Local: Ten20 paste €10 (Kamen), AA cells, flux, solder wick | Later | | about €20–25 | |
| **All-in estimate** | | | **about €495** | |

**Compared with Sino-k.** Sino-k was one set of 10 at US$32.90 before shipping, with import VAT due on delivery. The eBay order is 20 leads delivered for US$50.50, which is US$2.53 a lead instead of US$3.29. It also settles the Sino-k lead-count conflict (10 vs 22).

### Verdict

| Shop | Verdict | Check before paying |
| --- | --- | --- |
| DigiKey | **Order** | The UMW SN74LVC1G17DBVR pin diagram (1 NC, 2 A, 3 GND, 4 Y, 5 VCC), free shipping, and a VAT line |
| Mouser | **Order** | "In stock" for every line, especially ADS1299-6PAG ×2 and SiT8008BIF11, and a VAT line |
| Alibaba | **Order** | The order names 81000000040 / 850002-05, black, 3-pin; at least 14 pieces (16 recommended); VAT shown |
| eBay | **Order** | Listing photos show a shrouded female touch-proof plug (a plastic sleeve with a hole, no bare pin); quantity 2 sets; VAT shown; returns policy |
| JLCPCB | **Hold** | G-01: the V-07 fit with real jacks and eBay leads. G-03: the ESQ and standoff length check. G-02: the production-file review before paying. |

### Staged ordering (Kamen's decision, 2026-12-15)

- **Stage 1, 2026-12-15.** Alibaba jacks ×16 (14 plus 2 spares), with a delivery window of 2027-01-05 to 01-30. eBay leads 2 × 10, estimated to arrive 2026-12-28 to 2027-01-08. These go first because they take longest.
- **Stage 2, 2026-12-16, after one final independent review.**
  - DigiKey BG, estimated 12-18 to 12-22.
  - Mouser BG, estimated 12-18 to 12-23.
  - JLCPCB, 5 boards: 4-day build, DHL Express, Confirm Production File. Estimated arrival 12-29 to 12-31, or 01-04 to 01-06 if delayed by the Bulgarian holidays (12-24 to 12-28, 01-01 and the weekend after).

  [Review brief](../../A0_8_FINAL_REVIEW_PROMPT.md)
- **Risk acceptance.** Kamen orders the PCB before the jacks and leads arrive and accepts the cost of re-ordering a prototype batch if a fit problem appears. If the final review finds no hard fabrication blocker, then:
  - V-07 (G-01) becomes a mandatory assembly-stage check, done on a spare bare board;
  - the ESQ/standoff check (G-03) also becomes an assembly-stage check;
  - the CAM review (G-02) happens in JLCPCB's production-file confirmation, before production starts.
- **Before the review.** Put fresh DigiKey and Mouser exports and a JLCPCB quote screenshot (taken before paying) in [final-carts/](final-carts/).

### Not changed, and why

- The purchasing BOM already lists `81000000040` ×14, and electrode leads are not on the PCB BOM. `bom-a08-purchasing.csv` is copied byte-for-byte into the hand-assembly ZIP and checked against it, so it was not edited.
- `parts-a08.json` still says "Sino-k SGE227DN plug" in the jack's review note. It is a generator input, so leave it for the next regeneration (RC2 or post-V-07).
