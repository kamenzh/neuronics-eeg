# Track B-D: ICs, Y1 and the primary-distributor choice

Read `briefs/common.md` (same folder) first; its boundaries, evidence rules and output schema apply.

## Lines (exact MPNs; quantities 6 / 12 / 18 ch under the new spare rule)

| Line | Ref | Required MPN | Approved alternates | Qty 6/12/18 (no spare) | Old plan (DigiKey BG, EUR ex VAT each) |
| --- | --- | --- | --- | --- | --- |
| L36 | U1 each board | ADS1299-6PAG | — | 1 / 2 / 3 | 70.95 |
| L37 | U2 each board | TPS7A2450DBVR | — | 1 / 2 / 3 (+1 if < €3) | 0.74 |
| L38 | U3 base | TPS7A2433DBVR | NCV8730ASN330T1G, NCP730ASN330T1G | 1 (+1) | 0.74 |
| L39 | U4 U5 U7 base | TXU0304PWR | — | 3 (+1) | 0.91 |
| L40 | U8 base | SN74LVC1G17DBVR | 74LVC1G17GV | 1 (+1) | 0.14 |
| L41 | U9 each board | TPS3702CX50DDCR | — | 1 / 2 / 3 (+1) | 2.59 |
| L42 | U10 base | TPS3808G33DBVR | TPS3808G33MDBVREP (Kamen-approved) | 1 (+1 if < €3) | 8.01 (EP twin; exact was out everywhere) |
| L43 | U11 base | OPA376AIDBVR | OPA388IDBVR / OPA388IDBVT | 1 (+1 if < €3) | 3.24 (OPA388IDBVT) |
| L44 | U12 base | TPS3808G01DBVR | — | 1 (+1) | 1.69 |
| L45 | Y1 base | SIT8008BI-33-33E-2.048000 | Geyer 12.94672 bench backup only | 1 (+1) | 1.87, DigiKey **factory order, NCNR** (0 on shelf) |
| L11 | D1–D6 D9 D16 | BAV199,215 | BAV199,235 | 10 / 16 / 22 | 0.118 |
| L12 | D10 | SS14-E3/61T | rule: SS14 1 A 40 V SMA | 3 | 0.43 |
| L13 | D15 D17–D19 | BAT54,215 | BAT54,235 | 6 / 9 / 12 | 0.08–0.13 |
| L14 | F1 | MF-MSMF020/33X-2 | none | 3 | 0.59 |

## Questions

1. **TI.com store** (manufacturer, authorised): price breaks and stock for every TI line above, especially **ADS1299-6PAG** (the single biggest cost: 2 × €70.95 ex VAT at DigiKey for 12 ch) and the exact **TPS3808G33DBVR** and **OPA376AIDBVR** (if TI has them, the EP twin at €8.01 and the OPA388 become unnecessary). Record whether TI.com sells to a private buyer in Bulgaria, shipping fee/threshold, and VAT handling.
2. **Mouser BG** (mouser.bg): stock and price for every line above, and **SiT8008BI-33-33E-2.048000 shelf stock** (shelf stock anywhere authorised would remove the NCNR factory order). Mouser product pages blocked automated reads last time: try the in-app browser; if blocked, use aggregators (Octopart, FindChips, OEMsecrets) as leads and label them as such.
3. **DigiKey BG**: re-check stock and price for each line (exact product pages). Note any line whose price or stock changed since 2026-12-10.
4. **TME** and **Farnell BG**: coverage of these lines (for the single-parcel comparison only).
5. Conclude: which **single authorised distributor** can carry every IC line above **in stock**, and the total for 6 / 12 / 18 ch at each (EUR ex and incl. VAT). Is a TI.com parcel worth it (savings vs its own shipping)?

## Tools and tips

- In-app browser tools are available via ToolSearch (`mcp__t3-code__preview_open`, `preview_navigate`, `preview_evaluate`, `preview_snapshot`, `t3_preview_close`). Open your own tab and close it when done.
- DigiKey BG product pages: `fetch()` the product URL inside a digikey.bg tab and parse `__NEXT_DATA__` → `props.pageProps.envelope.data` (`messages` has "In-Stock: N"; `priceQuantity.pricing[].mergedPricingTiers` has `brkQty`/`unitPrice` in EUR ex VAT). Space requests ≥ 7 s apart (HTTP 429 otherwise). Part-number searches can redirect to category pages; use exact product URLs (old ones are in `docs/procurement/a0.7-parts-2026-12-10/A0.7_parts_order.xlsx` hyperlinks and `evidence-log.csv`).

## Report file

`docs/procurement/a0.7-parts-2026-12-11-budget/tracks/B-D-ics-distributors-claude-opus-5-5.md`.
