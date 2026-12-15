# Track B-L: parcels, shipping terms and the bare PCB price

Read `briefs/common.md` (same folder) first; its boundaries, evidence rules and output schema apply.

## Part 1: shipping and buyer terms to Bulgaria (private buyer)

For each seller, read the seller's own delivery/terms pages and record: does it sell to **private buyers in Bulgaria** (no VAT number)? Free-shipping threshold and the fee below it (ex or incl. VAT?), carrier, DDP or not, currency, typical transit, any surcharge rules. Cite the exact page and timestamp.

1. **Mouser BG** (mouser.bg): free-shipping threshold and fee for Bulgaria, DDP, B2C. (Mouser product pages blocked automated reads last time; the help/shipping pages may be readable. Use the browser if a fetch is blocked.)
2. **DigiKey BG** (digikey.bg): confirm free delivery from €75 ex VAT, €25 below (old evidence EV-018), DDP.
3. **TI.com store** (ti.com): does it ship to Bulgaria for a private buyer, shipping fee and free threshold, VAT handling (DDP / VAT at checkout?), currency.
4. **TME** (tme.eu, BG): B2C allowed? shipping fee to BG.
5. **Farnell BG / RS BG**: do they accept private buyers now? (Old run: B2B only.)
6. **LCSC**: shipping to BG, VAT/IOSS handling, cheapest method.
7. **AliExpress → Bulgaria**: IOSS VAT at checkout; **the EU customs duty on low-value parcels (≤ €150)** — is a flat duty (e.g. €3 per item/category) in force on 2026-12-11? Give the official EU/BG customs source, the amount and the start date. Any Bulgarian courier/postal handling fee.
8. **Conrad** (BG or DE shop) and **Reichelt**: shipping fee and threshold to Bulgaria.

## Part 2: JLCPCB bare boards (estimate only; V-07 open, do not order)

The old estimate (evidence EV-026 in `docs/procurement/a0.7-parts-2026-12-10/evidence-log.csv`): 5 pcs, FR-4, 4 layers, 94 × 100 mm, 1.6 mm, ENIG, JLC04161H-7628 stack-up, vias plugged → USD 25.70 + USD 25.08 UPS Express Saver DDP = ≈ €46.78.

1. Read `hardware-a0.7/fabrication/` (README / fab notes / Gerber job files, read-only) and the pre-order report for any **required** fabrication options (surface finish, stack-up, impedance, via treatment, colour, min quantity). List which options are required by the design and which are free choices.
2. Using JLCPCB's **public instant quote form** (no account, no upload, no cart), find the **cheapest valid configuration** and the **cheapest shipping method to Bulgaria** that delivers with VAT handled (e.g. Global Standard Direct Line or similar with IOSS/DDP vs UPS/DHL). Record each option's price and transit. If ENIG is not required by the fab notes, price HASL lead-free too, but flag the finish change as Kamen's decision (fine-pitch TQFP-64 0.5 mm and the ESQ through-holes matter).
3. Compare at least one other fab (e.g. PCBWay, JLC's EU options, Aisler) for the same spec, delivered to BG.
4. Give the cheapest delivered PCB total incl. VAT and the second-cheapest, with what each assumes.

## Report file

`docs/procurement/a0.7-parts-2026-12-11-budget/tracks/B-L-logistics-pcb-<model>.md`. Finish with a table: seller | B2C to BG? | threshold | fee below | DDP? | source | timestamp.
