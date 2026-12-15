## Context (budget re-plan, 2026-12-11)

Project: Neuronic, a hand-assembled, stackable EEG instrument (revision A0.7: one to three identical bare PCBs, each with a TI ADS1299-6 ADC; 6, 12 or 18 channels). Buyer: a **private individual (B2C) in Bulgaria** (EU, euro, 20 % VAT). All prices must end in **EUR incl. 20 % VAT**, with ex-VAT recorded too. The buyer owns tools only (no parts, no crimp tool).

A first sourcing plan (folder `docs/procurement/a0.7-parts-2026-12-10/`, read it for background: `REPORT.md`, `quantities.csv`, `evidence-log.csv`, `tracks/`) was **rejected on price** (12 ch €721 delivered). The new hard cap is **€400 total, delivered, incl. VAT, all shipping/duty/courier fees and the JLCPCB bare boards**, for the 12-channel build. The old plan spent ≈ €123 on four extra parcels (P1 jacks via DigiKey Marketplace from the USA, Samtec direct, Sino-k leads, Mindfield paste). The goal now is **one parcel** (two at most) carrying every IC, passive and connector. Every non-primary seller must save more than its own parcel costs.

Repository checkout (your working directory) is a git worktree of the project. Useful read-only sources:
- `AGENTS.md`, `docs/CONTEXT.md`, `docs/STATUS.md`, `docs/DECISIONS.md`
- `hardware-a0.7/bom/bom-a07-purchasing.csv` and slot BOMs `bom-a07-slot1-base.csv`, `bom-a07-slot2.csv`, `bom-a07-slot3.csv`
- `hardware-a0.7/parts-a07.json`, `hardware-a0.7/mechanics-a07.json` (heights, ESQ stack data)
- `hardware-a0.7/kicad/Neuronic.pretty/P1_36619_Touchproof_RA.kicad_mod` (current jack footprint)
- `docs/reviews/a0.7-preorder-d697a82/PREORDER_SIGN_OFF_REPORT.md` (gates V-07…V-10, REV-09 jack slot, REV-17 markings)
- `docs/procurement/a0.7-parts-2026-12-10/quantities.csv` (fitted quantities per build)

Today is 2026-12-11. Record real UTC timestamps (`date -u +%Y-%m-%dT%H:%MZ`) at the moment you read each page. Convert USD with the ECB reference rate of the day (record rate and date; if today's is not yet published use the latest and say so).

## Boundaries (non-negotiable)

- **Read-only** everywhere in the repository. The **only** file you may create is your own report file named in your task, inside `docs/procurement/a0.7-parts-2026-12-11-budget/tracks/`. Do not edit any other file, do not touch `.gitignore` or `docs/sheets/`, do not edit CAD/JSON/BOM/fabrication files, do not run validators or export scripts, and make **no git commits, pushes, branches or stashes**.
- **No purchases, carts, account creation, log-ins, quote requests, uploads, or messages/emails/chats to sellers.** Do not submit forms (public instant-price calculators that need no account and no upload are fine). Never enter personal data (name, email, address, school) anywhere. If a seller must be asked something, write the question as a draft in your report.
- **Browser use is authorised** for reading public product pages when plain fetching is blocked. Never log in. Close any tabs you open when done.
- Do not ask for or use API keys or credentials.
- **Safety:** nothing is connected to a person on this unqualified assembly. Electrodes are for bench fit tests and future use only. Electrodes stay off people.
- The PCB is not released (gate V-07 open). Do not plan a PCB order; a price estimate is fine.

## Rules of evidence

- Tag every claim: `[DS-verified <doc> p./§]`, `[repo-verified file:line]`, `[seller-listed URL]`, `[calculated]` (show arithmetic), `[assumed]`, `[unverified]`.
- Every price/stock figure records: exact product URL (never a search page), UTC timestamp, method (direct fetch / browser / official API / aggregator such as Octopart, FindChips, OEMsecrets), quantity shown. Aggregator data is a lead, not proof: confirm on the seller's own page whenever possible, and say clearly when you could not.
- **"In stock"** = seller shows available quantity ≥ order quantity, shippable now. Factory stock, on order, lead-time-only, backorder or "request quote" are **not** in stock.
- **Authorised distribution only** for ICs, the oscillator, the ADC and Samtec parts (manufacturer store or franchised distributor). Never marketplaces or brokers for ICs.
- Never write "probably in stock". If you could not see a page, say so and why (blocked, 403, captcha).

## Part acceptance rules (unchanged)

| Class | Rule |
| --- | --- |
| Package | Exact footprint: 0805/1206/1210 chip; EIA-3528 B case; SMA; 1812 PTC; SOT-23 / SOT-23-5 DBV / SOT-23-6 (TPS3702 is **DDC**); TSSOP-14; TQFP-64 PAG; 5032 oscillator; JST XH; Samtec ESQ |
| ICs | Exact MPN (cut tape or tray). Pre-approved alternates: U11 `OPA388IDBVR`/`OPA388IDBVT`; U3 `NCV8730ASN330T1G`/`NCP730ASN330T1G`; U8 `74LVC1G17GV`; D1–D9 `BAV199,235`; U10 `TPS3808G33MDBVREP` (Kamen-approved EP twin) — the exact `TPS3808G33DBVR` is preferred if in stock. Never `ADS1299PAG` or `ADS1299-4PAG`. Never mix U10 (TPS3808G33) and U12 (TPS3808G01) |
| Y1 | `SIT8008BI-33-33E-2.048000` (2.048 MHz, 3.3 V LVCMOS, 5032, pin 1 = OE active high, ±50 ppm or better, −40…85 °C). Kamen-approved: factory order at DigiKey if no shelf stock, plus Geyer 12.94672 bench backup. Shelf stock anywhere authorised is better |
| Precision R | R1–R12, R17, R18 100 k; R97, R100 10 k; R99 127 k: 0.1 %, ≤ 25 ppm/°C thin film, 0805 |
| C0G | C1–C6, C90 470 pF ±1 % C0G; C9 430 pF ±1 % C0G; C10 1.5 nF C0G ±5 %; C15 15 pF C0G; all ≥ 50 V |
| Other R | Same value, ≤ 1 %, ≥ 1/8 W, any reputable maker |
| MLCC X5R/X7R | Same C, voltage ≥ BOM, same case, X7R preferred; DC-bias derating at 5 V / 3.3 V no worse than the BOM part |
| C24 | 100 µF 6.3 V B case tantalum |
| F1 | Exact `MF-MSMF020/33X-2` |
| Samtec | Exactly `ESQ-112-13-G-D` and `ESQ-106-13-G-D`. A form-fit equivalent from another maker is allowed only as a flagged decision for Kamen if pitch, rows, positions, tail length, mated stack height (`mechanics-a07.json` → `stack.esq`) and the footprint all match |

## New quantity rules for this budget run

- No spare ADS1299-6 by default (price it as an optional add-on). IC spares (+1) only for ICs under €3 each; others are optional add-ons.
- Passive attrition stays: +10 %, min +2.
- 6 ch: no ESQ pair. 12 ch: 2 × ESQ-112 + 2 × ESQ-106 fitted, +1 of each for the V-08 solder coupon (3 each). 18 ch: 3 fitted + 1 coupon (4 each).
- Electrode jacks (J1–J6 each board, J9/J10 base): 8 / 14 / 20 fitted, plus 2–4 extra for fit tests.

## Output

Your report is a Markdown file. Include a table (or CSV block) with **one row per candidate offer**, columns in this order:

`line ID | reference designators | required spec | MPN offered | manufacturer | package | seller | seller SKU | product URL | stock shown | price breaks | unit price at chosen qty | chosen qty | currency | VAT included? | timestamp (UTC) | evidence method | substitution status | notes`

Line IDs: `L01`…`L45` from `quantities.csv`; `A-xx` additions, `T-xx` tuning, `E-xx` electrodes/paste, `S-xx` system items (PCB), `X-xx` consumables. Substitution status: `exact` / `pre-approved` / `rule-compliant` / `needs approval`.

After the table: (1) findings in plain words, with your recommendation and the numbers behind it, (2) every page you could **not** read and why, (3) draft questions for sellers (text only, not sent). End your final chat message with a short summary and your report's path.
