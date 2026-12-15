# A0.7 shopping list for the 12-channel stack

One base and one expansion. The [line-by-line reconciliation](a0.7-layout-shopping-list.csv) compares 64 fitted groups from the [current purchasing BOM](../../hardware-a0.7/bom/bom-a07-purchasing.csv) with the two [saved cart exports](a0.7-parts-2026-12-11-budget/kamen-final-carts/). It credits usable quantities, exact parts already owned, and equivalents checked in the [original cart audit](../reviews/a0.7-final-9248e4f/SHOPPING_LIST_AUDIT.md). Thirty-four groups are covered, 29 require additions, and the jack row awaits sample fit. Cart quantities and prices are from the saved exports. Check allocation and delivered prices at checkout.

## Add to the carts

| Part or order code | Add | Use |
| --- | ---: | --- |
| `ESQ-106-13-G-D` (Mouser `200-ESQ10613GD`) | 1 | Three short strips total. Two fit J19 and the third is for the iron coupon. Keep the two long `ESQ-112-13-G-D` for J18. The short strip was €3.12 before VAT in the saved Mouser cart. |
| `SiT8008BIF11-33E-2.048000G` (Mouser `788-88BIF1133E248G`) | 1 | Base Y1. Remove the backordered DigiKey `SIT8008BI-33-33E-2.048000` line. The Geyer 5032 part serves as practice stock on a matching practice footprint. |
| `C0805C105K3RACTU`, `C0805C104K5RACTU`, `C1210C226K3RACTU` | 2, 11, 2 | Brings the 1 µF and 100 nF totals to 24 and 31. Buy the two exact X7R 22 µF parts for C104. The four checked cart X5Rs serve C29 and C42 with P-03 verification. |
| `PMEG2010ER,115`, `AO3400A`, `TPS7A2433DBVR` | 8, 4, 1 | D19–D22, Q1/Q2, and the second 3.3 V regulator. The ten cart BAT54s cover the five fitted BAT54s. |
| `61300421121` | 1 | J20 slot-bypass header. Use the existing cart shunts for SW1 and J20 pins 3–4 in the two-board stack. |
| `RC0805FR-07100KL`, `RC0805FR-07100RL`, `RC0805FR-071KL`, `RC0805FR-0739KL` | 2, 1, 4, 14 | Top up the 100 kΩ, 100 Ω and 1 kΩ groups. The 39 kΩ group includes the new ADC-side pulls. |
| `RT0805BRD07140KL`, `RT0805BRD0733K2L`, `RT0805BRD0711K5L` | 1, 2, 2 | R99, R102, R103. The old 127 kΩ R99 cart line is surplus to this build. |
| `RC0805FR-074M7L`, `RC0805FR-074K7L`, `RC0805FR-072K2L`, `ERJ-P08J100V` | 2, 1, 2, 2 | R104, R105, R115, and the R116 discharge resistor. |
| `TLV9021DBVR`, `SN74LVC541APWR`, `SN74LVC1G125DBVR`, `SN74LVC1G04DBVR` | 2 each | U13–U16 on both boards. |
| `ADG4612BRUZ`, `TLV803EA30DBZR`, `REF3312AIDBZR`, `SN74LVC1G08DBVR`, `SN74LVC1G11DBVR` | 2, 2, 2, 2, 1 | U17–U19 and U21 on both boards. U20 is base only. |

Keep one ADS1299-6PAG in each cart. The Mouser cart already has U12. The two exact DigiKey fuses cover one fitted F1 and one coupon. The owned SW1 header covers its BOM row. Keep the six-AA holder, stack hardware, solder, and selected practice ICs from the existing lists.

## Wiring and off-board items

- Use the owned, short female-to-female jumpers for first bench wiring. The J12 and J17 board-side XH headers are in the cart. Keep J17 open for initial tests. For J12, verify the jumper contact fit, insulate and strain-relieve the supply joins, check J12.1 positive and J12.2 return, and use the protected source and current limit. The current bench cart needs no separate JST crimp-lead set.
- Set up the owned S3-Zero on the protected 5 V buck branch and use the [A0.7 host pinout](../A0_7_PREFAB_HANDOFF.md#s3-zero-and-protected-shared-pack). The detachable keyed harness and service exclusion remain separate system build items. The buck model and branch protection still need selection and bench verification.
- Sample the exact black Sinelink `81000000040` and the selected Sino-k lead first. The two-board fit count is 14 jacks and 14 leads. Confirm the seated boot envelope at 11 mm pitch and the worst-case spacing between boards before ordering the full quantity.
- Retain the five bare boards, four spacers and four feet in the build plan. Use one spare bare board and the extra short ESQ for the soldering practice. Inspect the fitted long and short connectors separately on the assembled boards. The PCB order remains on hold for the jack and plug fit and actual production-file approval.

