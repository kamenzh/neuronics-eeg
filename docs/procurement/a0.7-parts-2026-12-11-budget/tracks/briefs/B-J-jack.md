# Track B-J: the cheapest real DIN 42802 PCB jack (line L15)

Read `briefs/common.md` (same folder) first; its boundaries, evidence rules and output schema apply.

## Question

The old plan used P1 Technologies `8R003661901F` (P1 36619 right-angle touch-proof jack) at USD 5.18 each from **DigiKey Marketplace**, which ships separately from the USA with its own freight and import fees. Kamen rejected it as too expensive. Find the **cheapest jack that is still a real DIN 42802 touch-proof Ø1.5 mm socket for PCB mounting**, delivered to Bulgaria, and say whether the PCB footprint must change.

Quantities: 8 / 14 / 20 fitted (6 / 12 / 18 ch) **plus 2–4 extra** for fit tests (so about 10–12 / 16–18 / 22–24).

## Hard requirements

1. Real DIN 42802 / IEC 60601-1 §8.5.2.3 touch-proof (shrouded) contact that mates with a **female DIN 42802 Ø1.5 mm** electrode-lead plug. Header pins, banana or 2 mm sockets are out.
2. PCB mounting (through-hole). Right-angle (plug faces the board edge, like P1 36619) is the current design; say if a candidate is vertical and what that changes.
3. Fits the board: **10.00 mm horizontal jack pitch with two plugs side by side**, and the **13.6 mm stack pitch** between boards (`hardware-a0.7/mechanics-a07.json`, `docs/A0_7_STACK_ARCHITECTURE.md`, REV-09 in the pre-order report). Give the body height above the board and the tail length below.
4. A dimensioned drawing, or a seller that will send one (draft the question).
5. Retention (insertion/extraction force) and mating-cycle life if published; write "not published" if not.

## Candidates to check, at least

- **Sinelink 81000000040** (Shenzhen Sinelink; Alibaba product 62497934533). The earlier run read its dimensioned drawing and found it within ≈ 0.1 mm of the P1 footprint (see `docs/procurement/a0.7-parts-2026-12-10/tracks/S-D-electrodes-run2-gpt-6.2-sol.md`). Re-check price, MOQ, shipping to Bulgaria and whether AliExpress also lists it.
- Other **AliExpress / Alibaba** DIN 42802 PCB sockets ("touch proof socket PCB", "DIN42802 socket", "1.5mm touchproof female socket PCB").
- Anything in the **main stock** (not Marketplace) of DigiKey BG, **Mouser BG**, **TME**, Farnell — these would ride in the primary parcel for free.
- **Conrad** (BG/DE) and **Reichelt** (EU, no import fees).
- Any other maker you find (e.g. Plastics One, Rotronic/Multi-Contact/Stäubli, Lemo-style medical sockets) — only if cheaper delivered.

## Parcel math (required)

For each serious candidate, give the **delivered cost to Bulgaria incl. VAT** for each build: unit price × qty + freight + VAT + (for non-EU) customs duty and courier handling. For non-EU low-value parcels, check and cite the EU rule now in force (IOSS VAT at checkout on AliExpress; the EU flat customs duty on low-value parcels if in force on 2026-12-11 — verify date and amount from an official EU source). State which numbers are read from a page and which are assumed. A jack from a cheap marketplace is acceptable (it is a mechanical part, not an IC), but it must either arrive in the same parcel as other items or be cheap enough that its own parcel still wins.

## Footprint

Read the current footprint `hardware-a0.7/kicad/Neuronic.pretty/P1_36619_Touchproof_RA.kicad_mod` (signal pad Ø2.1 mm drill at origin, two oval mounting slots 4.2 × 2.1 mm at (−10.16, ±2.54), body to x = −17.5, courtyard −18.03…2.2 × ±4.05). For your recommended jack give a table: feature | current footprint | candidate drawing | delta | fits? If it does not fit, give the data for a **footprint change request**: pin positions, hole and pad sizes, body outline, keep-outs, height above board, tail length. **Do not edit CAD.**

## Report file

`docs/procurement/a0.7-parts-2026-12-11-budget/tracks/B-J-jack-<model>.md` (replace `<model>` with your model id). Finish with a ranked shortlist (best 3) and one recommendation.
