# A0.7 cart additions for one base and one expansion

Compared with the [saved DigiKey and Mouser exports](../a0.7-parts-2026-12-11-budget/kamen-final-carts/) and [64-group reconciliation](../a0.7-layout-shopping-list.csv). These are **quantities to add to those exports**. Credit anything you have already added since then. There are 28 additions for fitted groups and one short stacking socket for practice. The battery plug and crimp lead are separate from the PCB BOM.

Public supplier results are inventory snapshots from different regions and can conflict. The links below identify the purchase codes. Use cut tape where offered and add a line only once your Bulgaria cart shows the required quantity available to ship. In particular, check the exact Y1, the existing U12, both ADS1299s and all stacking sockets. Factory stock and estimated replenishment dates do not confirm allocation.

## PCB parts

| Shop | Part | Add | What it is |
| --- | --- | ---: | --- |
| DigiKey | [C0805C105K3RACTU](https://www.digikey.bg/en/products/detail/kemet/C0805C105K3RACTU/3471727) | 2 | 1 µF capacitors, 24 total. |
| DigiKey | [C0805C104K5RACTU](https://www.digikey.bg/en/products/detail/kemet/C0805C104K5RACTU/411169) | 11 | 100 nF capacitors, 31 total. |
| Mouser | [C1210C226K3RACTU](https://www.mouser.bg/en/ProductDetail/KEMET/C1210C226K3RACTU?qs=BvpHGKeVh3rJwSKhageSfQ%3D%3D) | 2 | 22 µF X7R for C104. Keep the four cart X5Rs for C29/C42. |
| DigiKey | [PMEG2010ER,115](https://www.digikey.bg/en/products/detail/nexperia-usa-inc/PMEG2010ER-115/2119861) | 8 | Power diodes D19–D22 on both boards. |
| Mouser | [ESQ-106-13-G-D](https://www.mouser.bg/en/ProductDetail/Samtec/ESQ-106-13-G-D) | 1 | Short stacking socket, Mouser `200-ESQ10613GD`. Three total, including one for practice. |
| DigiKey | [61300421121](https://www.digikey.bg/en/products/detail/w%C3%BCrth-elektronik/61300421121/4846829) | 1 | Base slot-bypass pin header. Reuse an existing shunt on pins 3–4. |
| DigiKey | [AO3400A](https://www.digikey.bg/en/products/detail/alpha-omega-semiconductor-inc/AO3400A/1855772) | 4 | Alpha & Omega MOSFETs, Q1 and Q2 on both boards. |
| DigiKey | [RC0805FR-13100KL](https://www.digikey.bg/en/products/detail/yageo/RC0805FR-13100KL/13694447) | 2 | Same accepted 100 kΩ code as saved DigiKey row 26. 12 total. |
| DigiKey | [RC0805FR-07100RL](https://www.digikey.bg/en/products/detail/yageo/RC0805FR-07100RL/727543) | 1 | Design's 100 Ω code. The ten previously checked equivalents in DigiKey row 20 still count. 11 total. |
| DigiKey | [RC0805FR-071KL](https://www.digikey.bg/en/products/detail/yageo/RC0805FR-071KL/727444) | 4 | 1 kΩ, 14 total. |
| DigiKey | [RC0805FR-0739KL](https://www.digikey.bg/en/products/detail/yageo/RC0805FR-0739KL/727899) | 14 | 39 kΩ, 1%. |
| DigiKey | [RT0805BRD07140KL](https://www.digikey.bg/en/products/detail/yageo/RT0805BRD07140KL/1075599) | 1 | 140 kΩ, 0.1%, for the base battery supervisor. |
| DigiKey | [RT0805BRD0733K2L](https://www.digikey.bg/en/products/detail/yageo/RT0805BRD0733K2L/1075824) | 2 | 33.2 kΩ, 0.1%, one per board. |
| DigiKey | [RT0805BRD0711K5L](https://www.digikey.bg/en/products/detail/yageo/RT0805BRD0711K5L/1075564) | 2 | 11.5 kΩ, 0.1%, one per board. |
| DigiKey | [RC0805FR-074M7L](https://www.digikey.bg/en/products/detail/yageo/RC0805FR-074M7L/727930) | 2 | 4.7 MΩ, 1%, one per board. |
| DigiKey | [RC0805FR-074K7L](https://www.digikey.bg/en/products/detail/yageo/RC0805FR-074K7L/727929) | 1 | 4.7 kΩ, 1%, base only. |
| DigiKey | [RC0805FR-072K2L](https://www.digikey.bg/en/products/detail/yageo/RC0805FR-072K2L/730623) | 2 | 2.2 kΩ, 1%, one per board. |
| DigiKey | [ERJ-P08J100V](https://www.digikey.bg/en/products/detail/panasonic-industry/ERJ-P08J100V/525315) | 2 | 10 Ω pulse-rated 1206 discharge resistor, one per board. |
| DigiKey | [TPS7A2433DBVR](https://www.digikey.bg/en/products/detail/texas-instruments/TPS7A2433DBVR/11502221) | 1 | 3.3 V regulator, two total. |
| DigiKey | [TLV9021DBVR](https://www.digikey.bg/en/products/detail/texas-instruments/TLV9021DBVR/22168529) | 2 | Fast rail comparator, one per board. |
| Mouser | [SN74LVC541APWR](https://www.mouser.bg/en/ProductDetail/Texas-Instruments/SN74LVC541APWR?qs=DcvZ7Fltd5yUfWNWQTtNtQ%3D%3D) | 2 | Local ADC clock/control buffer. Check allocation first. |
| Mouser | [SN74LVC1G125DBVR](https://www.mouser.bg/en/ProductDetail/Texas-Instruments/SN74LVC1G125DBVR?qs=dT9u2OTAaVWCjkJK89JQQg%3D%3D) | 2 | TI DOUT buffer. Check allocation first. |
| Mouser | [SN74LVC1G04DBVR](https://www.mouser.bg/en/ProductDetail/Texas-Instruments/SN74LVC1G04DBVR) | 2 | TI inverter, one per board. |
| DigiKey | [ADG4612BRUZ](https://www.digikey.bg/en/products/detail/analog-devices-inc/ADG4612BRUZ/2507324) | 2 | Analog switch, one per board. |
| DigiKey | [TLV803EA30DBZR](https://www.digikey.bg/en/products/detail/texas-instruments/TLV803EA30DBZR/16553863) | 2 | Local 3.3 V supervisor, one per board. |
| Mouser | [REF3312AIDBZR](https://www.mouser.bg/en/ProductDetail/Texas-Instruments/REF3312AIDBZR?qs=7KoJEllG3D19c8Re6ZS37g%3D%3D) | 2 | 1.25 V reference, one per board. Check allocation first. |
| DigiKey | [SN74LVC1G11DBVR](https://www.digikey.bg/en/products/detail/texas-instruments/SN74LVC1G11DBVR/637182) | 1 | Base three-input guard gate. |
| DigiKey | [SN74LVC1G08DBVR](https://www.digikey.bg/en/products/detail/texas-instruments/SN74LVC1G08DBVR/385718) | 2 | Local two-input guard gate, one per board. |
| Mouser | [SiT8008BIF11-33E-2.048000G](https://www.mouser.bg/en/ProductDetail/SiTime/SiT8008BIF11-33E-2.048000G?qs=dMZC7um9hO8awfSEm%2Fq0qg%3D%3D) | 1 | Base Y1, Mouser `788-88BIF1133E248G`, 2520 / 2.048 MHz. |

The exact 22 µF X7R, TI `SN74LVC541APWR`, TI `SN74LVC1G125DBVR` and `REF3312AIDBZR` had mixed distributor snapshots, including zero-stock DigiKey results. Start with the linked Mouser listings and check their live allocation. Exact-part positive snapshots were visible for the [KEMET X7R](https://www.mouser.com/en/ProductDetail/KEMET/C1210C226K3RACTU?qs=BvpHGKeVh3rJwSKhageSfQ%3D%3D), [TI LVC541 buffer](https://www.mouser.sg/en/ProductDetail/Texas-Instruments/SN74LVC541APWR?qs=DcvZ7Fltd5yUfWNWQTtNtQ%3D%3D), [TI LVC125 buffer](https://www.mouser.ca/en/ProductDetail/Texas-Instruments/SN74LVC1G125DBVR?qs=dT9u2OTAaVWCjkJK89JQQg%3D%3D) and [TI 1.25 V reference](https://www.mouser.ca/en/c/semiconductors/power-management-ics/voltage-references/?series=REF3312). Those counts do not reserve parts for this order.

If DigiKey cannot allocate the 11.5 kΩ or 4.7 MΩ resistors, check the equivalent [Panasonic ERA-6AEB1152V](https://www.digikey.bg/en/products/detail/panasonic-industry/ERA-6AEB1152V/2025758) for the 11.5 kΩ, 0.1%, ±25 ppm/°C divider or [Stackpole RMCF0805FT4M70](https://www.digikey.bg/en/products/detail/stackpole-electronics-inc/RMCF0805FT4M70/1713118) for the 4.7 MΩ, 1% feedback. Both fit 0805 lands. Buy two of the selected code for each value and record the actual fitted lot for the power review.

### Remove or keep in the saved carts

- Remove the old DigiKey `SIT8008BI-33-33E-2.048000` and the old 127 kΩ `RT0805BRD07127KL` if still present. The new Y1 uses a smaller footprint and the new battery threshold uses 140 kΩ. The Geyer 5032 oscillator serves only as optional practice stock on a matching footprint.
- Keep the two ADS1299-6PAGs, two long `ESQ-112-13-G-D` strips, original two short `ESQ-106-13-G-D` strips, both board-side XH headers, two F1 fuses, holder, four 12 mm spacers and four feet. The fuses cover one fitted and one practice. The owned SW1 header and M3 nuts are credited. [Saved-cart audit](../../reviews/a0.7-final-9248e4f/SHOPPING_LIST_AUDIT.md)
- Keep the [existing Mouser U12 TPS3808G01DBVR](https://www.mouser.bg/en/ProductDetail/Texas-Instruments/TPS3808G01DBVR?qs=zwk82MlA57ZFbh4v6Meb8A%3D%3D) only if it ships with an acceptable date. If Mouser cannot allocate it, check the [same part at DigiKey](https://www.digikey.bg/en/products/detail/texas-instruments/TPS3808G01DBVR/666712) or the same IC in [250-piece reel packaging, TPS3808G01DBVT](https://www.mouser.bg/en/ProductDetail/Texas-Instruments/TPS3808G01DBVT). Buy one U12 total. If both exact-device variants are unavailable, have the power review evaluate the E-series electrical substitute against the new circuit before buying it. [TI ordering data](https://www.ti.com/lit/ds/symlink/tps3808.pdf)
- The existing cart credits the board-side ESP32 header `612014235121`. No additional mating plug or ribbon cable is needed for the owned-jumper choice on the dummy-signal fixture. Leave the optional marker socket open for bring-up. If you decide to use it later, your dry-contact button needs a separate mating XH plug with two terminals. It connects the marker input to ground when pressed.

## Battery plug and off-board items

| Item | Add or obtain | Link and decision |
| --- | ---: | --- |
| Battery connector housing | 1 | [JST XHP-2](https://www.digikey.bg/en/products/detail/jst-sales-america-inc/XHP-2/555485). This plugs into the battery header already in the cart. |
| Battery connector terminals and wire | 1 | [JST ASXHSXH22K305](https://www.digikey.bg/en/products/detail/jst-sales-america-inc/ASXHSXH22K305/6684932). One wire has a crimp terminal at each end. Cut it into two if about 15 cm per leg fits. Mark the positive and return legs and verify polarity before connecting. A single compatible two-wire JST XH 2.50 mm pigtail already fitted with its housing also covers these two rows. |
| Black three-terminal electrode jacks | 2 samples first, 14 usable total after fit | [Saved Alibaba listing](https://www.alibaba.com/product-detail/3-PIN-Socket-Female-Socket-for_62497934533.html) · [Sinelink drawing](https://s.alicdn.com/@sc04/kf/Hc2c36da69da346958785d2faa3c487b49.png). Exact code `81000000040`. Count the samples toward 14 if usable. Public stock, minimum order and shipping were unavailable to verify. |
| Matched leads | Smallest purchasable sample quantity first, 14 usable leads total | [Sino-k SGE227DN](https://www.sinokmed.com/products/eeg-cable-10-leadwires-golden-plated-cup-electrodes-din-1-5mm). The title says ten and the details say 22. One kit suffices at 14 or more verified compatible leads. Two are needed if the kit contains ten. Verify fit and delivered cost before ordering a second kit. |
| S3-Zero 5 V branch | 1 buck and protected, insulated split if not already owned | The converter and fuse ratings are open. Check an owned module before buying one. A [Pololu D24V10F5](https://www.pololu.com/product/2831) is a 5 V / 1 A candidate. Qualify 5 V regulation from 6.0–10.2 V under Wi-Fi load and select cutoff and fuse ratings for the real pack and wires. Budget for holder-side and branch protection, heat-shrink and strain relief where needed. [Shared-pack requirements](../../A0_7_PREFAB_HANDOFF.md#s3-zero-and-protected-shared-pack) |
| AA cells and paste | 6 matching AAs and Ten20 if needed | Local purchases as planned. Use dummy signals for qualification. Keep electrodes off people. |

Hold the [five bare boards from JLCPCB](https://jlcpcb.com/) until the actual jack/plug fit and power-path review are resolved and the production files are approved. Use the existing [dimensioned fit instructions](../../A0_7_PREFAB_HANDOFF.md#sockets-and-stack) with the actual spacers and connector samples. No production or checkout action was taken.
