# Track B-P: passives, connectors, the ESQ pair and additions in one parcel

Read `briefs/common.md` (same folder) first; its boundaries, evidence rules and output schema apply.

## Scope

The old plan's line list with chosen MPNs, DigiKey SKUs, quantities and prices is in `docs/procurement/a0.7-parts-2026-12-10/A0.7_parts_order.xlsx` (sheets *BOM order*, *Additions and mechanical*, *Tuning stock*) and `quantities.csv`. Your lines:

- **Passives:** L01–L10, L20–L34 (capacitors and resistors, incl. the precision 0.1 % resistors and ±1 % C0G parts) and tuning stock T-01…T-10.
- **Connectors:** L16 (J11 shrouded 2×7), L17 (JST XH), **L18/L19 Samtec ESQ-112-13-G-D / ESQ-106-13-G-D**, L35 (SW1 header).
- **Additions:** A-01 shunt, A-02a/b JST XHP-2 + pre-crimped leads, A-04a 6×AA holder, A-04b AA cells, A-05 J11 IDC ribbon assembly, A-06 standoffs/nuts.

## Questions

1. **ESQ pair (most important).** 12 ch needs 3 × ESQ-112-13-G-D + 3 × ESQ-106-13-G-D (2 fitted + 1 V-08 coupon); 18 ch needs 4 + 4. The old plan bought them from Samtec direct (USD 6.037 / 3.931, separate parcel, terms unknown) because DigiKey had factory stock only (MOQ 522). Find an **in-stock** source that rides in the primary parcel: Mouser BG (stocks Samtec), DigiKey BG (re-check), TME, Farnell. If no exact part is in stock anywhere in the EU-delivered distributors, look for a **form-fit equivalent** (2.54 mm pitch, 2 rows, 12 and 6 positions, elevated socket with through tails; must match body height, overall length and tail/insertion data in `hardware-a0.7/mechanics-a07.json` → `stack.esq`, and the footprints `hardware-a0.7/footprints/Samtec_ESQ-1*.kicad_mod`). Any equivalent is a flagged decision for Kamen, with a dimension-by-dimension comparison.
2. **Mouser BG coverage.** For every line in scope, Mouser BG stock and price for the exact or a rule-compliant part. Mouser product pages blocked automated reads last time: try the in-app browser; if blocked, use aggregators (Octopart, FindChips, OEMsecrets) as leads and label them as such.
3. **DigiKey BG re-check.** Re-read each chosen DigiKey line's product page (stock + tiers). Flag changes since 2026-12-10. Find any **cheaper rule-compliant equivalents at DigiKey BG** (same parcel), especially for the lines that cost most: L02 (430 pF ±1 % C0G, €1.72), L05, L06 tantalum, L09, L10 (KEMET ±20 % twin flagged for Kamen; is the ±10 % C0805C106K3PAC7210 in stock yet?), A-04a holder, A-05 ribbon, A-02b leads.
4. **TME** coverage of the same lines (for the single-parcel comparison).
5. For each of DigiKey BG, Mouser BG and TME: how many of your lines it carries in stock, and the total for 6 / 12 / 18 ch (EUR ex VAT), so the lead can pick one distributor for the whole order.
6. Mark any addition that bench bring-up does not need yet (can wait for a later order).

## Tools and tips

- In-app browser tools are available via ToolSearch (`mcp__t3-code__preview_open`, `preview_navigate`, `preview_evaluate`, `preview_snapshot`, `t3_preview_close`). Open your own tab and close it when done.
- DigiKey BG product pages: `fetch()` the product URL inside a digikey.bg tab and parse `__NEXT_DATA__` → `props.pageProps.envelope.data` (`messages` has "In-Stock: N"; `priceQuantity.pricing[].mergedPricingTiers` has `brkQty`/`unitPrice` in EUR ex VAT). Space requests ≥ 7 s apart (HTTP 429 otherwise). Part-number searches for resistors redirect to category pages; use exact product URLs (in the old workbook's hyperlinks and `evidence-log.csv`).

## Report file

`docs/procurement/a0.7-parts-2026-12-11-budget/tracks/B-P-passives-connectors-claude-opus-5-5.md`.
