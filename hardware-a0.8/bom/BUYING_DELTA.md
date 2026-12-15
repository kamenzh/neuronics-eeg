# A0.8 RC1 two-board buying delta

The base plus one expansion uses **315 fitted parts, 62 distinct fitted order codes and 31 IC packages**. Saved A0.7 uses 310, 64 and 32. The counts come from the fitted BOMs. Pad counts were not recounted for RC1. [Per-code delta with reasons](buying-delta-a08.csv) · [Grouped buying quantities](bom-a08-purchasing.csv)

To make your existing carts against RC1, use the [cart-change workbook](../../docs/procurement/a0.8-release/A0.8_RC1_cart_changes.xlsx). It lists only the lines to add, remove or change in your saved DigiKey and Mouser exports.

## What changed from A0.7

| Change | Two-board quantity |
| --- | --- |
| EP supervisor TPS3808G33MDBVREP, SN74LVC1G11 and the 4-pin header removed with the third-slot circuitry. The adjustable TPS3808G01 is now U10. | −1 each |
| U13 TLV9021 → **TLV9022 dual** (fast AVDD and DVDD undervoltage on one part), with new DVDD divider R127/R128/R129 | 2 TLV9022, 2 + 2 + 2 resistors |
| U21 SN74LVC1G08 → **SN74LVC1G97** (Schmitt input for the slow PG_LOCAL rise); U15 SN74LVC1G125 → **SN74AUP1G125** | 2 each |
| **U22 SN74LVC1G17** base clock buffer between Y1 and R70; R143 Y1 output pull-down | +1 |
| U18 TLV803EA30DBZR pin map corrected (1 GND, 2 RESET, 3 VDD). Same part. | 0 |
| U11 OPA376 (out of stock) → **OPA388IDBVT**, C15 15 → 22 pF, R96 100 → 680 Ω | 1 each |
| U7 TXU0204 replaces one TXU0304 | +1 / −1 |
| C104 AVDD hold-up X7R → the same X5R part as the VREFP pair | 2 |
| ADC control pull-downs 39k → 36k, R86 2.7k local CS pull-up | 14, +1 |

The rest of the code changes use parts already in your saved carts instead of new codes: 470 pF and 430 pF C0G, 100k 0.1 % input resistors, 100 µF tantalum, 100k and 100 Ω 1 %, 499 Ω, BAT54,235 and B2B-XH-A. Each was checked for value, tolerance, rating and footprint in the part records.

## Savings from part choices

Prices exclude VAT and freight. They are saved-cart prices or dated search-index snapshots, not a live checkout.

| Choice | Saving |
| --- | ---: |
| Remove TPS3808G33MDBVREP (saved DigiKey line 36) | €8.01 |
| C23/C37: C0805C106K3PACTU at Mouser €0.444 instead of the saved C0805C106M3PAC7210 at €1.45, ×4 | €4.02 |
| ADG4612BRUZ at Mouser €3.23 instead of DigiKey €5.24–5.71, ×2 (only if Mouser's price holds at checkout) | €4.02–4.96 |
| C104 X5R C1210C226K3PACTU at €1.16 instead of the X7R at Mouser €2.70, ×2 (X7R out of stock at DigiKey) | €3.08 |
| PMEG2010ER ×10 at the 10-piece tier (€2.18) instead of ×8 (€2.88) | €0.70 |
| **Identified savings** | **about €19.8–20.7** |

**Net change against your saved carts is still +€21.01 before VAT** (DigiKey +€10.52, Mouser +€10.49). The saved carts were made before the guard and reference parts were added: TLV9022, REF3312, TLV803, AO3400A, ADG4612 and the logic gates were needed for A0.7 as well, and are not in either export. The workbook shows each line.

## Outside these carts

Touch-proof jacks 81000000040 ×14 (Alibaba, fit gate V-07 open), electrode leads (eBay H88222-1.5, 2 × 10; replaced Sino-k on 2026-12-15), Ten20 paste, AA cells, the SW1 header you already own, and the PCB itself (JLCPCB, 5 pcs, four layers, after production-file approval). The standalone BOM adds one 1 kΩ at R113 on the same PCB.

[Base FIT/DNP](bom-a08-slot1-base.csv) · [Expansion FIT/DNP](bom-a08-slot2.csv) · [Standalone FIT/DNP](bom-a08-standalone.csv)
