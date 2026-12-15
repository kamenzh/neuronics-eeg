# A0.7 parts, budget plan (2026-12-11)

Plan for a **€400 cap, delivered, 20 % VAT and all fees included, JLCPCB boards included** (`docs/A0_7_PARTS_BUDGET_PROMPT.md`). This replaces the cost side of the 2026-12-10 plan, which is left unchanged in [../a0.7-parts-2026-12-10/](../a0.7-parts-2026-12-10/). Nothing was ordered, added to a cart or sent to a seller. No CAD, BOM, JSON or fabrication file was edited.

**Electrodes stay off people.** This assembly is unqualified and its shared-ground buffers provide no galvanic isolation. Phase 2 below prices leads for later bench work only.

> **Update 2026-12-11 (after Kamen's carts):** see [cart-review-2026-12-11.md](cart-review-2026-12-11.md). Kamen is building 12 ch with one ADS1299-6 from each shop. Real Mouser prices are below the leads, and the carts need about €51.56 ex VAT of additions:
> - U12 TPS3808G01DBVR, moved to Mouser, where it is in stock;
> - the BAT54 diodes and the SW1 header;
> - the ESQ coupon pair;
> - the power, stacking and bring-up items;
> - assembly spares.
>
> The estimated total is then **≈ €418.87** plus AA cells bought locally.

## 1. Verdict

| Build | Delivered incl. PCB | Without PCB | vs €400 | With levers D-1…D-5 | Phase 2 leads + paste (later) |
| --- | ---: | ---: | ---: | ---: | ---: |
| **12 ch** | **€426.60** | €379.51 | **€26.60 over**, inside the €430 stretch | **€396.31** (under €400) | €63.19 |
| 6 ch | €274.30 | €227.22 | €125.70 under | €245.66 | €43.42 |
| 18 ch | €556.41 | €509.33 | €156.41 over | €524.54 | €63.19 |

- **12 ch fits the €430 stretch as planned (€426.60). It fits €400 only if you take levers D-1 to D-5 (€396.31).** Every default in the budget prompt is already applied:
  - one DigiKey and one Mouser parcel, both free shipping, DDP and in the EU;
  - no spare ADS;
  - electrodes and paste moved to Phase 2;
  - a cheaper jack;
  - no ESQ for 6 ch;
  - spares only for ICs under €3;
  - passives +10 % (minimum +2).
- **6 ch is over the ≈ €250 A0.5 level once the PCB is included (€274.30), and under it without the PCB (€227.22).** With D-1 to D-5 it reaches €245.66 including the PCB. Section 7 explains why it still costs more than A0.5's €129.62 parts cart.
- **18 ch does not fit.** Use the staged path in section 4.

All figures are euros including VAT. They come from [A0.7_parts_budget.xlsx](A0.7_parts_budget.xlsx), sheets Budget, Summary and Logistics, where every total is a live formula. An independent audit (A-12, Antigravity Gemini) recomputed every shipment from the line sheets and **agrees to the cent** (12 ch €426.60, 6 ch €274.30, 18 ch €556.41). Recalculation found **0 formula errors in 3,065 cells**, and the workbook's two internal cross-checks are 0: "where the money goes" vs total, and the marginal cost vs the difference between totals.

## 2. Where the 12-ch money goes, and what pushes it over €400

| Item | EUR incl. VAT | Share |
| --- | ---: | ---: |
| 2 × ADS1299-6PAG (Mouser) | 171.86 | 40 % |
| Other board parts (DigiKey, 50+ lines) | 101.89 | 24 % |
| 16 EE-B04 jacks | 39.84 | 9 % |
| ESQ stack pair, 3 + 3 (2 fitted + V-08 coupon) | 31.67 | 7 % |
| Shipping and import fees (jack and PCB parcels) | 30.99 | 7 % |
| Bare PCB, 5 pcs, ENIG | 29.57 | 7 % |
| Additions + tuning stock | 20.76 | 5 % |
| **Total** | **426.60** | |

No single item pushes the total over; the two ADCs alone take 40 %. The **€26.60 over €400** is what three cautious defaults cost. They are worth €30.28 together:

| € over €400 spent on | EUR | Lever to drop it |
| --- | ---: | --- |
| ENIG finish instead of lead-free HASL. The pre-order review §7.B recommends it for the 0.5 mm TQFP-64 and the 1.02 mm ESQ holes. | 13.82 | D-1 |
| JLCPCB's regular Global Standard price, in case the $1.50 promo is not offered at checkout | 7.15 | D-5 |
| KEMET capacitors with known DC-bias instead of cheaper twins whose DC-bias is not yet checked: L05 €5.00, L09 €3.31, L10 €1.01 | 9.32 | D-2, D-3, D-4 |

**Recommendation:**
- Buy 12 ch in one go.
- **Keep ENIG.** Saving €13.82 on the finish raises the bridging risk on the €86 ADC you solder by hand.
- Take D-5 automatically if the promo shows at checkout.
- Take D-2 to D-4 only after their datasheet DC-bias curves are no worse than the BOM parts.

That gives **€410.13 to €426.60**, inside the stretch. If you need to be under €400, D-1 is the only lever large enough to get there.

## 3. Levers that need your decision (not applied)

Savings are in EUR including VAT. Source: Budget sheet, rows 26–32.

| # | Change | 6 ch | 12 ch | 18 ch | Trade-off |
| --- | --- | ---: | ---: | ---: | --- |
| D-1 | PCB finish ENIG → lead-free HASL | 13.82 | 13.82 | 13.82 | Against the pre-order review's ENIG advice. Higher bridging risk, and the ESQ holes may come out narrower. |
| D-2 | L05 → Taiyo Yuden TMK212AB7475KG-T | 4.70 | 5.00 | 6.00 | DC-bias not checked |
| D-3 | L09 → Samsung CL32B226KAJNNNE (X7R) | 2.21 | 3.31 | 3.64 | DC-bias and the 2.5 mm height not checked |
| D-4 | L10 → Cal-Chip GMC21X7R106K25NT (±10 %) | 0.76 | 1.01 | 1.26 | Clears the ±20 % flag on the KEMET part; DC-bias not checked |
| D-5 | JLCPCB promo shipping ($1.50) | 7.15 | 7.15 | 7.15 | Only if the promo appears at checkout |
| D-6 | Faster jacks (YMS LIFE, arrive ~3–9 Jan) | −4.05 | −6.48 | −8.91 | Costs more, but brings the V-07 jack fit check about a month earlier |

## 4. Staged paths (only if the cash has to be split)

| Path | Cost | vs buying at once |
| --- | ---: | ---: |
| 6 ch now (all 5 boards included) | €274.30 | |
| + slot 2 later (→ 12 ch) | €194.89 | |
| **12 ch in two steps** | **€469.20** | **+€42.60** vs €426.60 |
| 12 ch now + slot 3 later (→ 18 ch) | €426.60 + €172.43 = €599.02 | +€42.61 vs €556.41 |

These are approximate: they assume the combined-order price breaks, so a separate DigiKey re-order costs about €5–10 more (audit W-1). The step costs include the second jack parcel's fees and the DigiKey or Mouser small-order fee where the later order falls under €75. Buying 12 ch at once is cheaper and fits the stretch, so a two-step plan is not needed for 12 ch. For 18 ch, the cheapest route is to buy 12 ch now and add slot 3 when the money is there.

Marginal cost per expansion board, bought together:
- 6 → 12 ch: **€152.29**, of which ADS €86.72, ESQ pair + coupon €31.67, 6 jacks €14.94, other parts €18.51 and fees €0.44.
- 12 → 18 ch: **€129.82**.

## 5. Jack (L15): EMSLIFE EE-B04, footprint unchanged

- **Choice:** EMSLIFE EE-B04 right-angle DIN 42802 Ø1.5 mm PCB jack.
  - Seller: AliExpress, Ymslife Store, item 1005004050428720, SKU "black 1pcs".
  - Price: **€2.49 including VAT** (IOSS).
  - Stock: 311 available when the lead checked at 2026-12-11 07:27Z.
  - Arrival: about 11 Feb.
  - Quantities: 10 / 16 / 22 for 6 / 12 / 18 ch (fitted plus 2 fit-test spares).
- **Fit:** two independent tracks found the EE-B04 drawing matches the existing `P1_36619_Touchproof_RA` footprint within 0.05 mm. They are B-J on Antigravity (Gemini) and B-JX on native Claude, and B-JX did not read B-J. **No footprint change is needed, so there is no `jack-footprint-change-request.md`.**
- **P1 8R003661901F** is "no longer available" at DigiKey BG. The Marketplace listing would have cost about €124 delivered for 16 pieces.
- **Not verified:**
  - The seller publishes nominal dimensions only. There are no tolerances, retention force or mating-cycle rating, and it is not stated whether the front tabs are isolated from the signal pin. Seller message 1 asks for all of this.
  - Order the jacks **first**: V-07 cannot close until a real jack has been fitted to the footprint.
  - Do not shrink the REV-09 slot or change the footprint until physical samples have been measured.
- **Alternatives** (Alternatives sheet):
  - YMS LIFE listing, same part, faster (D-6);
  - HOD01, about €89 for 16 pieces;
  - Sinelink factory, RFQ only, see seller message 5.

## 6. Sellers and parcels

| Parcel | 6 ch | 12 ch | 18 ch | Terms |
| --- | --- | --- | --- | --- |
| DigiKey BG | all parts incl. 1 ADS, €157.73 ex VAT | all except ADS and ESQ, €102.21 | €117.18 | EU, DDP, free shipping at ≥ €75 ex VAT |
| Mouser BG | n/a | 2 ADS + ESQ pair, €169.61 | 3 ADS + ESQ, €250.02 | EU, DDP, free shipping "over €75" (ASSUMED ex VAT) |
| AliExpress (jacks) | €20.75 + €13.04 fees | €33.20 + €13.48 | €45.65 + €13.91 | China, IOSS. €3 duty + €2 UHF (+VAT, ASSUMED) + €2.70 BG Posts fee. |
| JLCPCB (boards, **after V-07 only**) | €24.64 + €17.51 | same | same | China, IOSS, Global Standard Direct Line, 12–16 business days |
| **Parcels** | **3** | **4** | **4** | |

**Why the parts aren't in one parcel:**
- The jacks and the boards can't come from a distributor. No authorised distributor stocks a DIN 42802 PCB jack at this price, and the boards come from the fab.
- For 12 and 18 ch the parts take two parcels, because DigiKey has every line except the Samtec ESQ pair.
  - The ESQ pair alone at Mouser (about €26) would pay Mouser's €25 fee.
  - So the ADCs move to Mouser to clear the €75 line. That costs €0.66 more per ADS than DigiKey (€71.61 vs €70.95) instead of €30 in fees.
- Other options, all priced on the Alternatives sheet:
  - Samtec direct: non-EU, roughly €35–45 more.
  - TME: no ADS1299-6 on the shelf and no -13 ESQ.
  - Farnell and RS: business customers only.
  - LCSC: not authorised for TI.
  - TI.com: about €15 cheaper per ADS, but TI's EMEA terms exclude private consumers. It is a lever only if the school orders.

Carts are in [carts/](carts/):
- `digikey_bom-manager_{6,12,18}ch.csv`: DigiKey BOM Manager import.
- `mouser_bom-upload_{12,18}ch.csv`: the three Mouser lines.
- `aliexpress_order-list_{N}ch.csv`
- `jlcpcb_quote-settings.txt`: correct the size to 94 × 100 mm. Tented vias are disabled on 4-layer boards, so follow REV-04. Tick "Confirm Production file".
- `mouser_price-check_*.csv`: full-BOM files made only for a price comparison. Do not order from them.

## 7. Cost bridge (Cost bridge sheet)

The old 6-ch plan was **€538.35** without a PCB. The new 6-ch plan is **€274.30** with the PCB.

| Step | EUR |
| --- | ---: |
| Four extra parcels removed (P1 Marketplace, Samtec, Sino-k, Mindfield) | −122.57 |
| Spare ADS → add-on | −85.14 |
| Electrode leads + paste → Phase 2 | −48.18 |
| P1 jacks removed / EE-B04 added | −45.70 / +24.90 |
| No ESQ for 6 ch | −22.04 |
| No spares for ICs over €3 (TPS3808-EP, OPA388) | −13.50 |
| Cheaper rule-compliant passives (L01, L02, L06) | −6.07 |
| J11 ribbon (A-05) deferred | −5.87 |
| Jack parcel fees | +13.04 |
| **PCB now inside the cap** | **+47.08** |
| Residual (price drift, rounding) | 0.00 |

**Why 6 ch is above A0.5's €129.62 Mouser parts cart:**
- circuits that are new in A0.7: Y1 clock and Geyer backup, supervisors, OPA388, buffers (€33.56);
- bench additions such as the battery holder, cells and XH leads (€18.05);
- jacks, which A0.5 bought separately (€24.90);
- attrition and spares (€8.04);
- plus the PCB and parcel fees.

## 8. Deferred, and the optional add-ons

| Item | 6 ch | 12 ch | 18 ch |
| --- | ---: | ---: | ---: |
| Phase 2: Pray-med gold-cup leads + Ten20 paste (€10, picked up from a shop in Sofia, as Kamen reported 2026-12-11) | 43.42 | 63.19 | 63.19 |
| O-01 spare ADS1299-6PAG | 85.14 | 85.14 | 85.14 |
| O-02 spare TPS3808G33MDBVREP | 9.61 | 9.61 | 9.61 |
| O-03 spare OPA388IDBVT | 3.89 | 3.89 | 3.89 |
| O-04 ESQ coupon pair for 6 ch (V-08) | 10.56 (+ Mouser fee if ordered alone) | n/a | n/a |
| O-05 J11 ribbon M3AAA-1406J (host end depends on the P4 carrier) | 5.87 | 5.87 | 5.87 |
| O-06 two more fit-test jacks (same parcel) | 4.98 | 4.98 | 4.98 |

Tick add-ons on the Add-ons sheet to see the new total.

## 9. Kept exactly as decided

- precision resistors and C0G parts;
- ADS1299-6PAG;
- regulators and supervisors;
- **TPS3808G33MDBVREP** (U10) and **OPA388** (U11);
- **Y1 SiT8008 as a DigiKey factory order**: 0 on the shelf, factory stock 7,891, non-cancellable and non-returnable, extra freight ASSUMED €0. The **Geyer 12.94672** is the bench backup.
- the F1 fuse;
- the Y1 interlock.

L10 remains the KEMET ±20 % part until you approve it, or choose D-4.

## 10. Not verified / assumed

- **Mouser:** every figure is an aggregator lead.
  - mouser.bg blocks automated reads, and you declined the API key.
  - ADS €71.61 at quantity 1 (346 in stock); ESQ-112 $6.04 (36 in stock); ESQ-106 $3.51 (47 in stock).
  - The free-shipping line is assumed to be ex VAT, and the €25 fee is conversation-reported.
  - Open the three pages yourself (seller message 2).
- **AliExpress shipping:** the page does not recompute shipping by quantity before checkout, so the higher track figures are used (€4.34 / €4.78 / €5.21).
- **VAT on the €3 duty and €2 UHF** is ASSUMED charged, about €1 per non-EU parcel. Logistics C18 switches it off.
- **JLCPCB:** the price is an estimate from the public quote form. The promo may not apply. The board is **not released (V-07 open)**.
- **Phase 2:** Mindfield freight to BG is ASSUMED €15.
- **Capacitors:** the DC-bias of the D-2 to D-4 alternates is not checked.
- **18-ch Mouser order** is over $200, so Mouser may add about €0.99 insurance unless waived; it is not included.
- **Spares rule:** "under €3" was read on DigiKey's ex-VAT price, so L41 TPS3702 (€2.59 ex VAT, €3.11 incl.) keeps its +1 spare. Drop it if you meant incl. VAT (−€3.11).
- **Workbook:** formulas have no cached values until opened and saved in Excel or LibreOffice.
- **Stock and prices** change. DigiKey was swept by the lead at 2026-12-11 07:58–08:09 UTC (EV-B01); **re-check on the day you order**.

## 11. What you need to do or decide before paying

1. Decide D-1 to D-6. My suggestion:
   - keep ENIG;
   - take D-5 if the promo is offered;
   - take D-2 to D-4 only after a DC-bias check;
   - take D-6 if you want V-07 sooner.
2. Approve the **EE-B04** substitution for L15, and the **L10 ±20 %** part (or D-4).
3. Check the three **Mouser** pages yourself: price, stock, and whether the €75 line is ex VAT.
4. Send **seller message 1** (jack tolerances and tab isolation). Messages 3–5 are for Phase 2 or optional.
5. Accept that Y1 is a non-cancellable, non-returnable factory order.
6. Order in this sequence:
   1. **jacks first**;
   2. then DigiKey and Mouser;
   3. **JLCPCB boards only after V-07 releases the PCB.**
7. Re-check stock and prices on order day.

## 12. How this was produced

- **Tracks:** 3 Antigravity (Gemini 4 Neon) and 3 native Claude subagents, plus one Antigravity audit of the totals (A-12: AGREE). See [tracks/TRACKS.md](tracks/TRACKS.md); reports are saved verbatim.
- **Lead checks:**
  - a full DigiKey BG sweep of every DigiKey line plus three alternates (61 pages);
  - the AliExpress jack pages;
  - the workbook build and a formula recalculation.
- **Evidence:** [evidence-log.csv](evidence-log.csv).
- **Seller drafts:** [seller-messages.md](seller-messages.md). They contain no personal data.
