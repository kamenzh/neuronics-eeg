# A0.7 parts order: report (2026-12-10)

> **Safety.** Nothing is connected to a person on this unqualified assembly. The shared-ground host buffers give no galvanic isolation, and the carrier, the whole-system fault/leakage review and the bench measurements are still pending. Electrodes stay off people. All electrode fit and contact checks below are bench-only.

> **PCB.** The board is not released for fabrication: gate V-07 is open. This plan includes no PCB order. The JLCPCB figure on the *System items* sheet is a budget estimate only.

Prepared by the lead (Claude Opus 5.5) at `9248e4f` on branch `t3/a0-7-parts-sourcing`. Nothing was committed or pushed. No cart was filled, no login used and no seller contacted.

The seller research tracks ran as separate subagents, listed in [tracks/TRACKS.md](tracks/TRACKS.md). The lead re-checked every recommended DigiKey line on its own product page on **2026-12-10 19:26–19:54 UTC**.

**Re-check stock and prices on the day you order.**

## 1. Verdict

**Recommended build: 12 channels (base + slot 2), bought from DigiKey Bulgaria plus four small off-board parcels.**

All lines are in stock now except Y1. You chose Y1 as a flagged DigiKey factory order (non-cancellable, non-returnable), with a stocked Geyer bench backup. The plan is ready to order once the before-you-pay checklist (§11) clears. The checklist resolves the unknown freight, VAT and acceptance terms at Samtec, the P1 Marketplace line and Sino-k.

| Build | Goods ex VAT | Goods incl. VAT | Shipping + import fees (incl. VAT; partly ASSUMED) | **Delivered total incl. VAT** | Parcels |
| --- | ---: | ---: | ---: | ---: | ---: |
| 6 ch (base only) | €346.48 | €415.78 | €122.57 | **€538.35** | 5 |
| **12 ch (base + slot 2)** | €499.04 | €598.84 | €122.57 | **€721.42** | 5 |
| 18 ch (base + slots 2, 3) | €623.61 | €748.33 | €122.57 | **€870.91** | 5 |

Split by category (EUR incl. VAT; ex-VAT figures are in the workbook):

| Category | 6 ch | 12 ch | 18 ch |
| --- | ---: | ---: | ---: |
| PCB components | €297.98 | €410.91 | €523.40 |
| Required additions | €21.78 | €24.47 | €27.16 |
| Tuning stock | €2.14 | €2.16 | €2.20 |
| Electrode system | €93.87 | €161.30 | €195.57 |
| Shipping + import fees | €122.57 | €122.57 | €122.57 |
| System items (not in totals): JLCPCB 5 bare boards incl. DDP shipping, estimate | €46.78 | €46.78 | €46.78 |

**Marginal delivered cost of each expansion board** (EUR incl. VAT):

| | 6 → 12 ch | 12 → 18 ch |
| --- | ---: | ---: |
| ESQ pair (J18 + J19) | €11.02 | €11.02 |
| 6 jacks (L15) | €34.27 | €34.27 |
| Electrode leads + paste | €33.15 | €0.00 |
| Other board parts (ADC, regulator, supervisor, passives) | €104.62 | €104.20 |
| Shipping/fee change | €0.00 | €0.00 |
| **Total** | **€183.07** | **€149.49** |

Shipping barely changes between builds: the DigiKey order clears the €75 free-delivery threshold in every build, and each extra parcel costs the same whatever its size. The 12 → 18 step needs no new electrode pack, because two packs of 10 leads cover 20 positions.

### Why 12 channels

- It is the smallest build that meets the original eight-channel goal.
- It tests every stack interface in one order: the ESQ pair, the slot links, the shared clock, SPI, and BIAS/REF.
- With the +1 spare ADS1299-6, it already holds the most expensive part of a third board.
- The third board's other parts cost about €149.49 delivered, and they can wait until the two-board stack passes V-07 to V-10. Committing them now would put money into an unreleased PCB.
- Buying them later costs about one extra set of Samtec, P1 and Sino-k parcels. DigiKey shipping stays free for any order of €75 or more.

### J18/J19 for the 6-ch build: buy them (2 each)

A base-only board does not need J18/J19 fitted. Buy one of each anyway, plus the +1 coupon spare (2 each, ≈ €22.04 incl. VAT):

1. The V-08 solder coupon needs one of each in any case.
2. They are the scarcest connectors in the plan: DigiKey holds factory stock only, with a 522-piece minimum for ESQ-112.
3. Buying them later means a second Samtec parcel (≈ €25 freight plus possible import fees) for about €10 of parts.

### Spare ADS1299-6PAG (§12 trade-off): buy it

The spare costs €85.14 incl. VAT per build, and it is included in every plan. One bridged or overheated 0.5 mm-pitch TQFP-64 stops a board. DigiKey had only 120 at the check, and this is the single most expensive part.

Skipping the spare saves exactly that amount, at the risk of a stalled board while you wait for a restock.

## 2. Sellers, shipments and the primary distributor (§8.3)

| Parcel | Seller | What | Freight basis |
| --- | --- | --- | --- |
| 1 | **DigiKey BG** (primary) | 42 of 45 BOM lines (incl. the Y1 factory line), all additions, tuning stock | Free at ≥ €75 goods ex VAT (EV-018). Order in **EUR** and choose UPS/FedEx **DDP** (EV-019). |
| (1b) | DigiKey factory line | Y1 SIT8008, NCNR | Same order, ships when built. Extra freight ASSUMED €0. |
| 2 | DigiKey Marketplace (P1 Technologies, USA) | L15 touch-proof jacks | Ships separately (~5 days), with its own fee. Freight, import VAT, duty and courier fee **ASSUMED**. |
| 3 | Samtec direct | L18/L19 ESQ | Freight prepaid and invoiced (EXW). Freight and import fees **ASSUMED**. |
| 4 | Sino-k | SGE117DN electrode leads | Not DDP, no IOSS. Freight and import fees **ASSUMED**. |
| 5 | Mindfield (Germany, EU) | Ten20 paste 114 g | No import fees. Freight **ASSUMED**. Ten20 is listed at neither DigiKey BG nor TME BG (G-1). |

Every ASSUMED figure is a yellow input on the *Logistics* sheet, and the totals recalculate when you change one.

**Primary-distributor comparison**

The same answer holds for all three builds.

| Candidate | Delivered total | Missing lines | Why |
| --- | --- | --- | --- |
| **DigiKey BG** | 6 ch €538.35 · 12 ch €721.42 · 18 ch €870.91 | 3: L18/L19 have factory stock only (Samtec direct used); L45 is a factory order | Lead-verified stock on every other line, DDP, accepts private buyers |
| Mouser BG | not computable | unknown (the tracks confirmed 8 lines) | Pages are blocked to automated reads, and there is no API key (you declined) |
| TME | not viable | ≈ 20, including every TI IC and the ADS1299 | No TI franchise. The TI lines would still need DigiKey, so there would be two parcels |
| Farnell BG / RS BG | excluded | | B2B only (EV log; RS clause 1.5) |
| LCSC (cost check) | not viable | ADS1299/TI not authorised (§5) | Non-EU and not DDP: 20 % VAT + €3 per tariff category + €2 UHF + courier fee (S-E) cancel out its cheaper passives |

No second plan comes within about €5 with equal stock and reliability, so only one plan is shown (§12).

## 3. Electrode decision and evidence

**Decision: E1.**

- **Jacks:** P1 Technologies `8R003661901F` touch-proof jacks, already the PCB footprint, so no PCB change.
- **Leads:** Sino-k `SGE117DN` gold-cup leads, with female DIN 42802 Ø1.5 mm plugs. You need 1 / 2 / 2 packs of 10.
- **Paste:** Ten20.

E1 costs €93.87 / €161.30 / €195.57 incl. VAT before its parcels.

Two independent runs reached this decision:

- **S-D run 1:** Google Gemini, `gemini-4-neon`.
- **S-D run 2:** OpenAI, `gpt-6.2-sol`. It was given nothing from run 1.

| Point | Run 1 | Run 2 | Adjudication |
| --- | --- | --- | --- |
| Pick | E1 for bring-up; E4c sintered Ag/AgCl as best-signal upgrade | E1 now; E2 as a sample candidate | **Agree: E1.** E4c stays the upgrade path. |
| 6-ch delivered cost | ≈ €175 (≈ €95 parts) | €132.63 illustrative (€93.87 parts) | Both parts figures match the lead's re-priced €93.87. The freight differences are only assumptions. The workbook uses its own editable ASSUMED inputs. |
| Header contacts' noise | Claims connector artifacts and tin-on-gold fretting | An intact contact adds little series noise (Harwin M20 20/30 mΩ max). Electrode–electrolyte offset (~20 mV gold vs < 5 mV sintered Ag/AgCl, Tallgren 2005) dominates | **Run 2 is better supported.** The real header risks are mechanical (see §4), not steady-state noise. |
| E2 Sinelink | Not answerable (drawing blocked) | Dimensioned drawing read; nominal fit OK; tolerances, retention and terminal identity unverified | Sample only (seller message #5). Saves ≈ €19.72 / €43.60 / €62.28. |
| Sino-k grip and drawing | Visual estimate | No drawing or grip limit published | **Open.** Check it with seller message #4, or test with calipers on arrival in two adjacent jacks and two stack rows (V-07/REV-09). |

## 4. Header/jumper electrode leads: research findings

Header-style leads (E3: 2.54 mm headers with crimped female jumper cups) **lose**. This is not because an intact contact is noisy. The reasons are these:

- **Retention.** A Harwin M20 female crimp is specified at ≥ 0.8 N withdrawal per contact, with 300 gold or 50 tin cycles (Harwin C00120 §2.4). The P1 36619 jack is rated at 8.9–31.1 N extraction and 1000+ insertions. A single friction-fit socket can unplug under cable sway long before its crimp fails. The result is intermittent channels and REF micro-opens during motion.
- **Exposure and mis-plugging.** Bare 2.54 mm pins and loose single leads allow one-pin shifts, swapped channels and exposed live contacts. A keyed multi-pin housing fixes the shifts but removes per-lead swapping.
- **Safety path.** IEC 60601-1 Ed. 3.2 §8.5.2.3 is the touch-proof requirement for patient leads. A 2.54 mm jumper is not shown to pass it: the 100 mm plate, the 0.5 mm clearance and the 10 N straight-probe tests are all unverified. Moving to headers would make a later human-use qualification need a respin back to DIN 42802.
- **Cost.** E3 needs a PCB/harness respin, new footprints and re-review. Its apparent parts saving is consumed by that work and by shipping.
- **Signal.** An intact header contact is electrically quiet, with tens of mΩ. Interface offset and drift from the electrode and paste are much larger than the connector's contribution. Lead shielding, cable motion and strain relief matter more than the contact style.

## 5. Substitutions made (all within §5, or your decisions)

| Line | Required | Ordered | Basis | Assembly note (REV-17) |
| --- | --- | --- | --- | --- |
| L01 C1–C6, C90 | KEMET C0805C471F5GACTU | KYOCERA AVX KGM21BCG1H471FT | 470 pF ±1 % C0G 50 V 0805: rule-compliant. The exact part costs €0.98 each | Unmarked MLCC: keep the strip labelled |
| L09 C29, C42 | C1210C226K3RACTU (X7R) | C1210C226K3PACTU (X5R) | Exact X7R not stocked. KEMET DC-bias loss is better than the BOM part at both bias points (S-B) | 2.80 mm max height |
| L10 C37 | C0805C106K3PACTU | KEMET C0805C106M3PAC7210 (±20 %) | **Flagged for your confirmation.** Same 10 µF, 25 V, X5R, 0805. KEMET's DC-bias chart is byte-identical to the BOM part (G-1), so the §5 MLCC rule is met; only the tolerance is ±20 % instead of ±10 %. No ±10 % part at DigiKey passes the DC-bias rule today. Fallbacks: the exact-design ±10 % C0805C106K3PAC7210 is expected at DigiKey on 15 Dec 2026 (an estimate, not stock), or TME's 4 × Kyocera KGM21AR51E106KU (±10 %, 6/12 ch only, an extra parcel) | |
| L13 D15, D17–D19 | BAT54,215 | BAT54,235 | Same part on a 10 k reel. ,215 is out of stock | Marking L4 (same) |
| L16 J11 | 61301421121 | Würth 612014235121 WR-BHD shrouded | Matches the KeyShroud footprint (S-C) | Remove post 2 (keyed, NC); V-09 key test |
| L20 R1–R12, R17, R18 | Yageo RT0805BRD07100KL | Susumu RG2012P-104-B-T5 | 100 k ±0.1 %, 25 ppm, thin film: rule-compliant. Exact Yageo out of stock | **Keep apart from L25 100 k 1 %.** Different maker and marking: place from the labelled strip |
| L25 / L26 | RC0805FR-07… | RC0805FR-13… | Same part on a 13-inch reel | — |
| L28 R50, R52 | RC0805FR-07499RL | Vishay CRCW0805499RFKEA | 499 Ω 1 % 0805. Yageo went to 0 during the lead check (EV-024) | — |
| L42 U10 | TPS3808G33DBVR | **TPS3808G33MDBVREP** | **Your decision (EV-014).** Same pinout. VIT ±1.7 % vs ±1.5 % gives a DVDD release margin of +34 mV vs +40 mV [calculated]. Record it for gate P-05 | **Marking CHK, not AVO.** Must not swap with U12 (AVW). Second person checks U10/U12 |
| L43 U11 | OPA376AIDBVR | OPA388IDBVT | Pre-approved OPA388; DBVT small-reel suffix (your OK, EV-016) | Marking differs from OPA376: check pin 1 |
| L45 Y1 | SIT8008BI-33-33E-2.048000 | Same, **factory order** + Geyer 12.94672 ×2 backup | **Your decision (EV-011).** NCNR; factory stock 7,891 | Geyer is bench-only and needs P-05 re-qualification before use |
| J11 harness | IDC socket + bulk ribbon | 3M M3AAA-1406J socket–socket assembly (152 mm) | DigiKey's 3M 3365/14 bulk ribbon "ships independently and will incur its own shipping charge" (EV-023) | Block socket cavity 2 to match the J11 key; V-09 dry-fit |

No precision, IC or safety part was changed beyond §5 without your decision.

## 6. Lead verification (§10)

- **Quantities.** Re-derived from the slot BOMs (fitted parts only) into `quantities.csv`, with +10 % (min +2) on passives and +1 per IC. True DNP parts on every slot are R58 and R98 (0 Ω) and R72 (10 k). The attrition spares of L30 and L24 already cover them, so no extra order is needed.
- **Stock and price.** Every DigiKey line was re-opened on its product page on 2026-12-10 19:26–19:54 UTC (stock and tiers at the order quantity). The Samtec, Sino-k and Mindfield figures come from the track browser reads (18:37–18:42Z). G-2's off-board parts were read 19:29–19:32Z.
- **Lines that failed and were replaced:**
  - L28 Yageo went to 0 → Vishay (EV-024).
  - J11 bulk ribbon ships separately → 3M assembly (EV-023).
  - U10, U11 and BAT54,215 were out everywhere authorised → your decisions (EV-012 to EV-017).
- **Track claim refuted:** S-A said SN74LVC1G17DBVR was 0 at DigiKey; it has 850 (EV-025).
- **Price-break optimisation:** each SKU is merged across BOM and tuning lines, and the cheapest total quantity ≥ need is chosen. Ties go to the larger quantity.
- **Final sweep.** Every recommended line has an exact product link and a timestamp. No out-of-stock line is in a recommended cart except Y1: you approved its factory order, and it is flagged red.

## 7. Blockers

1. **PCB not released (V-07).** Do not order boards, and order parts only when you accept that the PCB may still change.
2. **Unknown terms at three sellers.**
   - Samtec: B2C acceptance, shipping entity, freight, VAT/duty, tariff surcharge, returns.
   - P1 Marketplace: freight and import fees.
   - Sino-k: freight, plug drawing and grip width.
   - Send seller messages 1, 3 and 4 first.
3. **Y1 is a factory order (NCNR)** with no firm ship date. The Geyer backup lets bench work start, but it needs P-05 re-qualification.
4. **AA cells.** The DigiKey page warns that "Set rate or free shipping may not apply…". If a surcharge appears at checkout, buy the cells from Elimex instead.

## 8. What is unverified

- Every yellow ASSUMED cell on *Logistics*: P1, Samtec and Sino-k freight and Mindfield freight, the courier clearance fee, and whether each parcel is DDP.
- Sino-k stock count, plug grip, contact plating and lead length.
- The E2 Sinelink jack (sample only).
- Mouser BG prices and stock: blocked, no API key.
- The V-10 standoff length tolerance and shoulder (Würth 971120324/971100324); the Keystone 4708 nut matches by dimensions only.
- The fit of the J11 cable's 3M socket bump in the Würth shroud, and the cavity-2 block (V-09).
- Physical fit of the P1 jack with two Sino-k plugs side by side (V-07/REV-09).

## 9. Ordering sequence

1. **Send seller messages 1, 3 and 4** ([seller-messages.md](seller-messages.md)). Put the replies into the yellow cells.
2. **Buy first (scarce):**
   - the DigiKey order (contains ADS1299-6PAG, C9, R99 and the Y1 factory line);
   - Samtec ESQ;
   - the P1 jacks;
   - Sino-k leads and paste, once their terms are known.
3. **Safe to buy now:** everything tagged so, in the same DigiKey order.
4. **Depends on a decision:**
   - Geyer Y1 backup: keep only if the factory date is late.
   - Standoffs: V-10.
   - J11 harness: host end.

   They are cheap, so they are in the DigiKey order. Remove them if you prefer to wait.
5. **After V-07 releases the PCB,** order the boards (JLCPCB estimate on *System items*).
6. **Later, if you go to 18 ch:** re-run the third board's lines. The ADS spare already covers its ADC.

## 10. Files

- [A0.7_parts_order.xlsx](A0.7_parts_order.xlsx). Sheets: Summary, BOM order, Additions and mechanical, Tuning stock, Electrode system, System items, Alternatives, Logistics, Evidence log.
- Cart files in [carts/](carts/), one per seller per build:
  - DigiKey BOM Manager CSV (the P1 Marketplace line has its own DigiKey file);
  - plain order lists for Samtec, Sino-k and Mindfield, which publish no import format.
  - No TME, LCSC or Mouser file is produced, because no line is bought there.
- [seller-messages.md](seller-messages.md), [evidence-log.csv](evidence-log.csv), [quantities.csv](quantities.csv), and the verbatim track reports in [tracks/](tracks/).
- Optional consumable, not in the totals: leaded solder Chip Quik NC2SW.031 0.5OZ (DigiKey 315-NC2SW.0310.5OZ-ND, €2.70 ex / €3.24 incl.). Add it to the DigiKey cart if you have no leaded solder for the V-08 coupon.

## 11. Before-you-pay checklist

- [ ] Re-check stock and price on every line on the day you order. The ADS1299-6PAG had 120 at the check, the J11 header 189 and the TPS3808-EP 7,449.
- [ ] DigiKey: currency **EUR**, carrier **UPS/FedEx DDP** (not DHL CPT), goods ≥ €75 ex VAT, so delivery is free.
- [ ] Y1 line shows "Factory Stock / Non-Cancelable/Non-Returnable". Accept it knowingly, and check the quoted ship date.
- [ ] AA cells: no surcharge added at checkout. If one is added, remove the line and buy at Elimex.
- [ ] Samtec: B2C accepted, freight and VAT/duty known, returns status known.
- [ ] P1 Marketplace: freight and import terms known.
- [ ] Sino-k: freight known, plug grip ≤ about 9.6 mm, female Ø1.5 mm DIN 42802 confirmed.
- [ ] No personal data in any message beyond what checkout needs.
- [ ] You hold U10 (CHK) and U12 (AVW) markings, the 0.1 % / 1 % 100 k reels and the BAT54/BAV199 reels separately, labelled (REV-17).
- [ ] Electrodes stay off people. Bench only.
