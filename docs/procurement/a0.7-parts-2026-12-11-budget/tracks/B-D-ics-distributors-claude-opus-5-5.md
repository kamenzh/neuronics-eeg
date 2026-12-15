# Track B-D: ICs, Y1 and the primary-distributor choice

Researcher: Claude Opus 5.5. Research window: 2026-12-11 07:23Z to 07:43Z. Repository baseline: `9248e4ffb870bda6a9f56426a7d55086bb69d47c` on branch `t3/a0-7-parts-sourcing`. The only untracked folder was `docs/procurement/`. Nothing was bought, carted, logged into, quoted or messaged. No personal data was entered anywhere. I closed every browser tab I opened (two DigiKey tabs, one TI/aggregator tab).

**Currency:** the ECB reference rate is **1 EUR = 1.0855 USD**, dated 2026-12-10. I fetched `eurofxref-daily.xml` at 07:24Z and the 2026-12-11 rate had not yet been published. TI.com's own rate table (`/folders-inventory/api/v1/exchange-rates`, 07:25Z) gave EUR 0.92132 per USD, which is about 1.0854. The two agree.

**VAT:** DigiKey BG shows both prices, for example ADS1299-6PAG at €70.95 ex VAT and €85.14 incl. VAT, so it applies 20 %. For every other seller, the incl.-VAT figure is my projection: ex VAT × 1.20 [calculated].

**Quantities** follow the brief's new rule: no ADS1299-6 spare, and +1 only for ICs under €3. L13 is rounded up from 9 to 10 at 12 ch because 10 pieces at €0.080 cost less than 9 at €0.13 [calculated].

## Offer table

Prices are unit prices in the stated currency, ex VAT unless marked. "FC" means FindChips and "OEMs" means OEMsecrets. Aggregator rows are **leads**, not proof.

| line ID | reference designators | required spec | MPN offered | manufacturer | package | seller | seller SKU | product URL | stock shown | price breaks | unit price at chosen qty | chosen qty | currency | VAT included? | timestamp (UTC) | evidence method | substitution status | notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| L36 | U1 each board | ADS1299-6PAG | ADS1299-6PAG | Texas Instruments | TQFP-64 PAG | DigiKey BG | 296-45150-ND | https://www.digikey.bg/en/products/detail/texas-instruments/ADS1299-6PAG/6559368 | In-Stock: 120 | 1: 70.95; 10: 58.935; 25: 55.9352; 160: 51.78269 | 70.95 (85.14 incl.) | 1/2/3 | EUR | no (incl. shown) | 2026-12-11T07:36:25Z | browser in-page fetch of `__NEXT_DATA__` (incognito, EUR) | exact | Unchanged since 2026-12-10. Tray. |
| L36 | U1 | ADS1299-6PAG | ADS1299-6PAG | Texas Instruments | TQFP-64 PAG | TI.com | ADS1299-6PAG | https://www.ti.com/product/ADS1299-6/part-details/ADS1299-6PAG | **not visible: "Log in to view inventory"** | 1–99: 60.583; 100–249: 53.852; 250–999: 44.269; 1k+: 39.597 | 60.583 USD = **55.81 EUR** [calc 60.583/1.0855] (66.97 incl. projected) | 1/2/3 | USD (EUR at checkout per TI) | no | 2026-12-11T07:24Z | in-app browser, page text | exact | Ordering requires a myTI login, and stock cannot be seen without one. The ADS1299-6PAGR (1,500 reel) appears on the same page and is irrelevant. |
| L36 | U1 | ADS1299-6PAG | ADS1299-6PAG | Texas Instruments | TQFP-64 PAG | Mouser (lead) | 595-ADS1299-6PAG | https://www.mouser.bg/ProductDetail/Texas-Instruments/ADS1299-6PAG | FC 346; OEMs 335 | FC (EUR-converted): 1: 71.61; 10: 59.48; 25: 56.46; 100: 52.30. OEMs: 1 = 135.19 "лв" (≈ 69.12 EUR if BGN at 1.95583) | ≈ 69–72 [unverified] | 1/2/3 | EUR (converted) | no | FC 07:36:54–07:38:24Z; OEMs 07:35:45Z | aggregator | exact | Mouser page itself blocked (see §2). |
| L36 | U1 | ADS1299-6PAG | ADS1299-6PAG | Texas Instruments | TQFP-64 PAG | TME (lead) | ADS1299-6PAG | https://www.tme.eu/bg/en/details/ads1299-6pag/ | 0 (MOQ 160) | 160: 64.78 | — | — | EUR (FC-converted) | no | 07:36:54–07:38:24Z | aggregator (FC) | exact | Not in stock. |
| L37 | U2 each board | TPS7A2450DBVR | TPS7A2450DBVR | TI | SOT-23-5 DBV | DigiKey BG | 296-TPS7A2450DBVRCT-ND | https://www.digikey.bg/en/products/detail/texas-instruments/TPS7A2450DBVR/11502326 | In-Stock: 33,922 | 1: 0.74; 10: 0.526; 25: 0.472; 100: 0.4133 | 0.74 | 2/3/4 | EUR | no | 2026-12-11T07:36:09Z | browser page `__NEXT_DATA__` | exact | Unchanged. |
| L37 | U2 | TPS7A2450DBVR | TPS7A2450DBVR | TI | SOT-23-5 | TI.com | TPS7A2450DBVR | https://www.ti.com/product/TPS7A24/part-details/TPS7A2450DBVR | shows "Not available" (see §2: inventory API 403) | 1–99: 0.761 USD | 0.701 EUR [calc] | — | USD | no | 2026-12-11T07:25:48Z | browser page text | exact | Stock unknown. |
| L37 | U2 | TPS7A2450DBVR | TPS7A2450DBVR | TI | SOT-23-5 | Mouser (lead) | 595-TPS7A2450DBVR | https://www.mouser.bg/ProductDetail/Texas-Instruments/TPS7A2450DBVR | FC 325 | 1: 0.96 USD; 10: 0.687 USD | 0.884 EUR [calc /1.0855] | — | USD | no | 07:31–07:33Z | aggregator (FC, USD run) | exact | The EUR-currency FC run returned an empty page for this part. |
| L38 | U3 base | TPS7A2433DBVR | TPS7A2433DBVR | TI | SOT-23-5 | DigiKey BG | 296-TPS7A2433DBVRCT-ND | https://www.digikey.bg/en/products/detail/texas-instruments/TPS7A2433DBVR/11502221 | In-Stock: 19,505 | 1: 0.74; 10: 0.526 | 0.74 | 2 | EUR | no | 2026-12-11T07:36:34Z | browser in-page fetch | exact | Unchanged. |
| L38 | U3 | TPS7A2433DBVR | TPS7A2433DBVR | TI | SOT-23-5 | TI.com | TPS7A2433DBVR | https://www.ti.com/product/TPS7A24/part-details/TPS7A2433DBVR | "Not available" (artefact, §2) | 1–99: 0.761 USD | 0.701 EUR [calc] | — | USD | no | 07:26:02Z | browser | exact | — |
| L38 | U3 | TPS7A2433DBVR | TPS7A2433DBVR | TI | SOT-23-5 | Mouser (lead) | 595-TPS7A2433DBVR | https://www.mouser.bg/ProductDetail/Texas-Instruments/TPS7A2433DBVR | **0** (FC and OEMs agree) | 1: 0.8909 | — | — | EUR (FC) | no | FC 07:37Z; OEMs 07:42:21Z | aggregator | exact | Out of stock at Mouser. Use the pre-approved NCV8730 there. |
| L38 | U3 | alt | NCV8730ASN330T1G | onsemi | SOT-23-5 | DigiKey BG | 488-NCV8730ASN330T1GCT-ND | https://www.digikey.bg/en/products/detail/onsemi/NCV8730ASN330T1G/12181293 | In-Stock: 8,335 | 1: 0.96; 10: 0.685 | 0.96 | (2) | EUR | no | 07:39:09Z | browser in-page fetch | pre-approved | Not needed at DigiKey because the exact part is cheaper. |
| L38 | U3 | alt | NCP730ASN330T1G | onsemi | SOT-23-5 | DigiKey BG | 488-NCP730ASN330T1GCT-ND | https://www.digikey.bg/en/products/detail/onsemi/NCP730ASN330T1G/11592830 | In-Stock: 24,792 | 1: 0.86; 10: 0.617 | 0.86 | (2) | EUR | no | 07:39:18Z | browser in-page fetch | pre-approved | — |
| L38 | U3 | alt | NCV8730ASN330T1G | onsemi | SOT-23-5 | Mouser (lead) | 863-NCV8730ASN330T1G | https://www.mouser.bg/ProductDetail/onsemi/NCV8730ASN330T1G | FC 60,351 | 1: 0.5754; 10: 0.4956 | 0.5754 | 2 | EUR (FC) | no | 07:36:54–07:38:24Z | aggregator | pre-approved | Farnell (lead): 2,321 at 0.912 EUR. |
| L39 | U4 U5 U7 base | TXU0304PWR | TXU0304PWR | TI | TSSOP-14 PW | DigiKey BG | 296-TXU0304PWRCT-ND | https://www.digikey.bg/en/products/detail/texas-instruments/TXU0304PWR/14641423 | In-Stock: 4,575 | 1: 0.91; 10: 0.652; 25: 0.5884 | 0.91 | 4 | EUR | no | 07:36:43Z | browser in-page fetch | exact | Unchanged. |
| L39 | U4 U5 U7 | TXU0304PWR | TXU0304PWR | TI | TSSOP-14 | TI.com | TXU0304PWR | https://www.ti.com/product/TXU0304/part-details/TXU0304PWR | "Not available" (artefact) | 1–99: 1.062 USD | 0.978 EUR [calc] | — | USD | no | 07:26:26Z | browser | exact | More expensive than DigiKey. |
| L39 | U4 U5 U7 | TXU0304PWR | TXU0304PWR | TI | TSSOP-14 | Mouser (lead) | 595-TXU0304PWR | https://www.mouser.bg/ProductDetail/Texas-Instruments/TXU0304PWR | FC 8,061 | 1: 1.197; 10: 0.8677 | 1.197 | 4 | EUR (FC) | no | 07:37Z | aggregator | exact | — |
| L40 | U8 base | SN74LVC1G17DBVR | SN74LVC1G17DBVR | TI | SOT-23-5 | DigiKey BG | 296-11933-1-ND | https://www.digikey.bg/en/products/detail/texas-instruments/SN74LVC1G17DBVR/389051 | In-Stock: 761 | 1: 0.14; 10: 0.093 | 0.14 | 2 | EUR | no | 07:36:52Z | browser in-page fetch | exact | **Stock changed** from 850 (2026-12-10) to 761. Price unchanged. |
| L40 | U8 | SN74LVC1G17DBVR | SN74LVC1G17DBVR | TI | SOT-23-5 | TI.com | SN74LVC1G17DBVR | https://www.ti.com/product/SN74LVC1G17/part-details/SN74LVC1G17DBVR | "Not available" (artefact) | 1–99: 0.141 USD | 0.130 EUR [calc] | — | USD | no | 07:26:37Z | browser | exact | — |
| L40 | U8 | SN74LVC1G17DBVR | SN74LVC1G17DBVR | TI | SOT-23-5 | Mouser (lead) | 595-SN74LVC1G17DBVR | https://www.mouser.bg/ProductDetail/Texas-Instruments/SN74LVC1G17DBVR | FC 2,041 | 1: 0.2042; 10: 0.1299 | 0.2042 | 2 | EUR (FC) | no | 07:37Z | aggregator | exact | — |
| L40 | U8 | alt | 74LVC1G17GV,125 | Nexperia | SOT-753 | TME (lead) | 74LVC1G17GV.125 | https://www.tme.eu/bg/en/details/74lvc1g17gv.125/ | FC 11,888 | 1: 0.0835 | — | — | EUR (FC) | no | 07:37Z | aggregator | pre-approved | Mouser 0, Farnell 0 (FC). Not needed. |
| L41 | U9 each board | TPS3702CX50DDCR | TPS3702CX50DDCR | TI | SOT-23-6 **DDC** | DigiKey BG | 296-TPS3702CX50DDCRCT-ND | https://www.digikey.bg/en/products/detail/texas-instruments/TPS3702CX50DDCR/5226750 | In-Stock: 4,570 | CT 1: 2.59; 10: 1.927. Digi-Reel 1: 2.44 (+ reel fee) | 2.59 | 2/3/4 | EUR | no | 07:37:00Z | browser in-page fetch | exact | Unchanged. |
| L41 | U9 | TPS3702CX50DDCR | TPS3702CX50DDCR | TI | DDC | TI.com | TPS3702CX50DDCR | https://www.ti.com/product/TPS3702/part-details/TPS3702CX50DDCR | "Not available" (artefact) | 1–99: 2.371 USD | 2.184 EUR [calc] | — | USD | no | 07:26:51Z | browser | exact | — |
| L41 | U9 | TPS3702CX50DDCR | TPS3702CX50DDCR | TI | DDC | Mouser (lead) | 595-TPS3702CX50DDCR | https://www.mouser.bg/ProductDetail/Texas-Instruments/TPS3702CX50DDCR | FC 14,338 | 1: 2.96; 10: 2.209 | 2.96 | 2/3/4 | EUR (FC) | no | 07:37Z | aggregator | exact | — |
| L42 | U10 base | TPS3808G33DBVR | TPS3808G33DBVR | TI | SOT-23-6 DBV | DigiKey BG | 296-17195-1-ND | https://www.digikey.bg/en/products/detail/texas-instruments/TPS3808G33DBVR/666727 | **In-Stock: 0** | 1: 1.69; 10: 1.245 | — | — | EUR | no | 07:37:09Z | browser in-page fetch | exact | Still out. |
| L42 | U10 | TPS3808G33DBVR | TPS3808G33DBVR | TI | DBV | TI.com | — | https://www.ti.com/product/TPS3808/part-details/TPS3808G33DBVR | **page 404** ("We can't find this page") | — | — | — | — | — | 07:27:10Z | browser + fetch status 404 | exact | TI.com has no part page for this MPN. The G01DBVR, G33DBVT and EP pages all return 200. |
| L42 | U10 | TPS3808G33DBVR | TPS3808G33DBVR | TI | DBV | Mouser (lead) | 595-TPS3808G33DBVR | https://www.mouser.bg/ProductDetail/Texas-Instruments/TPS3808G33DBVR | **conflict: FC 0; OEMs 110 (cut tape)** | FC 1: 2.181; OEMs 1 = 4.1286 "лв" (≈ 2.11 EUR) | ≈ 2.1–2.2 [unverified] | (2) | EUR (conv.) | no | FC 07:37Z; OEMs 07:41:45Z | aggregator | exact | **Unconfirmed lead.** Only the Mouser page can settle it, and it is blocked. Arrow 0 and TME 0 (OEMs). |
| L42 | U10 | reel twin | TPS3808G33DBVT | TI | DBV (250 reel) | TME | TPS3808G33DBVT | https://www.tme.eu/bg/en/details/tps3808g33dbvt/watchdog-and-reset-circuits/texas-instruments/ | **108 in TME stock** | 1+: 1.99; 10+: 1.56; 25+: 1.40; 50+: 1.35 | 1.99 (2.39 incl. projected) | 2 | EUR | no | 2026-12-11T07:39:46Z | in-app browser, TME product page | **needs approval** (reel suffix, and TME's TI authorisation is unverified) | Same die and package as DBVR, 250-pc reel. This is the same logic Kamen accepted for OPA388IDBVT. TME says "Hardly available product". |
| L42 | U10 | reel twin | TPS3808G33DBVT | TI | DBV | DigiKey BG | 296-26945-1-ND | https://www.digikey.bg/en/products/detail/texas-instruments/TPS3808G33DBVT/1671560 | In-Stock: 0 | 1: 2.17 | — | — | EUR | no | 07:40:52Z | browser in-page fetch | needs approval | Out. Mouser 0 (FC). |
| L42 | U10 | reel twin | TPS3808G33DBVT | TI | DBV | TI.com | TPS3808G33DBVT | https://www.ti.com/product/TPS3808/part-details/TPS3808G33DBVT | "Not available" (artefact) | 1–99: 2.495 USD | 2.298 EUR [calc] | — | USD | no | 07:28:02Z | browser | needs approval | Stock unknown. |
| L42 | U10 | EP twin | TPS3808G33MDBVREP | TI | DBV | DigiKey BG | 296-23569-1-ND | https://www.digikey.bg/en/products/detail/texas-instruments/TPS3808G33MDBVREP/1888778 | In-Stock: 7,449 | 1: 8.01; 10: 6.215 | 8.01 (9.61 incl.) | 1 | EUR | no | 07:37:18Z | browser in-page fetch | pre-approved (Kamen) | Over €3, so no spare. Unchanged. |
| L42 | U10 | EP twin | TPS3808G33MDBVREP | TI | DBV | TI.com | TPS3808G33MDBVREP | https://www.ti.com/product/TPS3808-EP/part-details/TPS3808G33MDBVREP | "Not available" (artefact) | 1–99: 7.763 USD | 7.152 EUR [calc] | — | USD | no | 07:28:22Z | browser | pre-approved | — |
| L42 | U10 | EP twin | TPS3808G33MDBVREP | TI | DBV | Mouser (lead) | 595-PS3808G33MDBVREP | https://www.mouser.bg/ProductDetail/Texas-Instruments/TPS3808G33MDBVREP | FC 6,632 | 1: 9.234 | 9.234 | 1 | EUR (FC) | no | 07:37Z | aggregator | pre-approved | — |
| L43 | U11 base | OPA376AIDBVR | OPA376AIDBVR | TI | SOT-23-5 | DigiKey BG | 296-39130-1-ND | https://www.digikey.bg/en/products/detail/texas-instruments/OPA376AIDBVR/1899713 | **In-Stock: 0** | 1: 1.87 | — | — | EUR | no | 07:37:26Z | browser in-page fetch | exact | Still out. OPA376AIDBVT is also 0 (296-21982-1-ND, 07:41:02Z). |
| L43 | U11 | OPA376AIDBVR | OPA376AIDBVR | TI | SOT-23-5 | TI.com | OPA376AIDBVR | https://www.ti.com/product/OPA376/part-details/OPA376AIDBVR | "Not available" (artefact) | 1–99: 1.620 USD; DBVT 1–99: 2.139 USD | 1.492 EUR [calc] | — | USD | no | 07:28:40Z | browser | exact | Stock unknown (login). |
| L43 | U11 | OPA376AIDBVR | OPA376AIDBVR | TI | SOT-23-5 | Mouser / Arrow / TME (leads) | 595-OPA376AIDBVR | https://www.mouser.bg/ProductDetail/Texas-Instruments/OPA376AIDBVR | **0** at Mouser (FC and OEMs), Arrow 0, TME 0; DBVT, DBVRG4 and DBVTG4 also 0 at Mouser | Mouser 1: 1.884 | — | — | EUR (FC) | no | FC 07:37Z; OEMs 07:42:03Z | aggregator | exact | Out at every authorised seller checked. |
| L43 | U11 | alt | OPA388IDBVT | TI | SOT-23-5 (250 reel) | DigiKey BG | 296-53471-1-ND | https://www.digikey.bg/en/products/detail/texas-instruments/OPA388IDBVT/10060448 | In-Stock: 1,864 | 1: 3.24; 10: 2.439 | 3.24 (3.89 incl.) | 1 | EUR | no | 07:37:44Z | browser in-page fetch | pre-approved (Kamen 2026-12-10) | Over €3, so no spare. Unchanged. OPA388IDBVR is 0 at DigiKey (€3.04, 07:37:35Z). |
| L43 | U11 | alt | OPA388IDBVR / IDBVT | TI | SOT-23-5 | TI.com | OPA388IDBVR | https://www.ti.com/product/OPA388/part-details/OPA388IDBVR | "Not available" (artefact) | DBVR 1–99: 2.365 USD; DBVT 1–99: 2.715 USD | 2.179 / 2.501 EUR [calc] | — | USD | no | 07:28:58Z | browser | pre-approved | — |
| L43 | U11 | alt | OPA388IDBVT | TI | SOT-23-5 | Mouser (lead) | 595-OPA388IDBVT | https://www.mouser.bg/ProductDetail/Texas-Instruments/OPA388IDBVT | FC 4,916 | 1: 3.276; 10: 2.469 | 3.276 | 1 | EUR (FC) | no | 07:37Z | aggregator | pre-approved | TME (lead): 206 at 2.93 USD. Mouser OPA388IDBVR is 0. |
| L44 | U12 base | TPS3808G01DBVR | TPS3808G01DBVR | TI | DBV | DigiKey BG | 296-17188-1-ND | https://www.digikey.bg/en/products/detail/texas-instruments/TPS3808G01DBVR/666712 | In-Stock: 3,000 | 1: 1.69; 10: 1.245 | 1.69 | 2 | EUR | no | 07:37:52Z | browser in-page fetch | exact | Unchanged. |
| L44 | U12 | TPS3808G01DBVR | TPS3808G01DBVR | TI | DBV | TI.com | TPS3808G01DBVR | https://www.ti.com/product/TPS3808/part-details/TPS3808G01DBVR | "Not available" (artefact) | 1–99: 1.891 USD | 1.742 EUR [calc] | — | USD | no | 07:27:42Z | browser | exact | — |
| L44 | U12 | TPS3808G01DBVR | TPS3808G01DBVR | TI | DBV | Mouser (lead) | 595-TPS3808G01DBVR | https://www.mouser.bg/ProductDetail/Texas-Instruments/TPS3808G01DBVR | FC 13,697 | 1: 2.181; 10: 1.615 | 2.181 | 2 | EUR (FC) | no | 07:37Z | aggregator | exact | — |
| L45 | Y1 base | SIT8008BI-33-33E-2.048000 | SIT8008BI-33-33E-2.048000 | SiTime | 5032 QFN-4 | DigiKey BG | 1473-SIT8008BI-33-33E-2.048000-ND | https://www.digikey.bg/en/products/detail/sitime/SIT8008BI-33-33E-2-048000/14632852 | **0 on shelf: "Available To Order · Factory Stock: 7,891 · Non-Cancelable/Non-Returnable"** | Strip 1: 1.87; 10: 1.624 | 1.87 (2.244 incl.) | 2 | EUR | no | 07:38:01Z | browser in-page fetch | exact (Kamen-approved factory order, NCNR) | Unchanged since 2026-12-10. |
| L45 | Y1 | SIT8008BI-33-33E-2.048000 | SIT8008BI-33-33E-2.048000 | SiTime | 5032 | Verical (Arrow) (lead) | 76547741 | https://www.verical.com/ (product page not opened) | OEMs and FC: 2,184 "Americas", MOQ 100, "Ships in 7 days", origin MY | 100: 1.5045 USD; 500: 1.364 USD | — | 100 min | USD | no | OEMs 07:35:27Z; FC 07:31Z | aggregator | exact | This is the **only shelf stock anywhere** I found. MOQ 100 (about €139) plus a US parcel makes it pointless here. Mouser, TME and Farnell are not listed on FC or OEMs. |
| T-01 | Y1 bench backup | Geyer 12.94672 | 12.94672 | Geyer | 5032 | DigiKey BG | 4983-12.94672CT-ND | https://www.digikey.bg/en/products/detail/geyer-electronic-america-inc/12-94672/24818034 | In-Stock: 1,000 | 1: 1.07; 10: 0.923 | 1.07 | 1 (optional) | EUR | no | 07:38:10Z | browser in-page fetch | pre-approved as **bench backup only** (P-05 re-qualification) | Unchanged. |
| L11 | D1–D6 D9 D16 | BAV199,215 | BAV199,215 | Nexperia | SOT-23 | DigiKey BG | 1727-2909-1-ND | https://www.digikey.bg/en/products/detail/nexperia-usa-inc/BAV199-215/763223 | In-Stock: 33,934 | 1: 0.19; 10: 0.118; 50: 0.0836 | 0.118 | 10/16/22 | EUR | no | 07:38:18Z | browser in-page fetch | exact | BAV199,235 is also in stock (16,363, Digi-Reel 0.118 @10). Mouser (lead): ,215 is 0, ,235 is 222 at 0.1401 @10. |
| L12 | D10 | SS14-E3/61T | SS14-E3/61T | Vishay | SMA | DigiKey BG | SS14-E3/61TGICT-ND | https://www.digikey.bg/en/products/detail/vishay-general-semiconductor-diodes-division/SS14-E3-61T/1091538 | In-Stock: 167,110 | 1: 0.43; 10: 0.263 | 0.43 | 3 | EUR | no | 07:38:35Z | browser in-page fetch | exact | Mouser (lead) 232,001 at 0.4362. |
| L13 | D15 D17–D19 | BAT54,215 | BAT54,235 | Nexperia | SOT-23 | DigiKey BG | 1727-6381-1-ND | https://www.digikey.bg/en/products/detail/nexperia-usa-inc/BAT54-235/1232117 | In-Stock: 7,890 | 1: 0.13; 10: 0.08; 50: 0.057 | 0.13 / 0.08 | 6 / 10 / 12 | EUR | no | 07:38:52Z | browser in-page fetch | pre-approved (packing suffix) | BAT54,215 is 0 at DigiKey (07:38:44Z). **Mouser (lead): both ,215 and ,235 are 0.** TME (lead): ,215 is 41,603. |
| L14 | F1 | MF-MSMF020/33X-2 | MF-MSMF020/33X-2 | Bourns | 1812 | DigiKey BG | 118-MF-MSMF020/33X-2CT-ND | https://www.digikey.bg/en/products/detail/bourns-inc/MF-MSMF020-33X-2/26793275 | In-Stock: 1,472 | 1: 0.59; 5: 0.488; 10: 0.449 | 0.59 | 3 | EUR | no | 07:39:01Z | browser in-page fetch | exact | Mouser (lead) 10,136 at 0.45 USD. Farnell (lead) 1,190 at 0.329 EUR @10. |

## 1. Findings and recommendation

### 1.1 TI.com against DigiKey, part by part

TI.com list prices are converted at 1.0855. DigiKey prices are verified, EUR ex VAT, qty 1.

| Line | MPN | TI.com 1–99 | DigiKey | TI.com cheaper by | TI.com stock |
|---|---|---|---|---|---|
| L36 | ADS1299-6PAG | **€55.81** ($60.583) | €70.95 | **€15.14 / pc (21 %)** | hidden ("Log in to view inventory") |
| L37 | TPS7A2450DBVR | €0.701 | €0.74 | €0.04 | unknown |
| L38 | TPS7A2433DBVR | €0.701 | €0.74 | €0.04 | unknown |
| L39 | TXU0304PWR | €0.978 | €0.91 | −€0.07 (dearer) | unknown |
| L40 | SN74LVC1G17DBVR | €0.130 | €0.14 | €0.01 | unknown |
| L41 | TPS3702CX50DDCR | €2.184 | €2.59 | €0.41 | unknown |
| L42 | TPS3808G33DBVR | **no TI.com page (404)** | €1.69, 0 in stock | — | — |
| L42 alt | TPS3808G33DBVT | €2.298 | €2.17, 0 in stock | — | unknown |
| L42 EP | TPS3808G33MDBVREP | €7.152 | €8.01 | €0.86 | unknown |
| L43 | OPA376AIDBVR | €1.492 | €1.87, 0 in stock | — | unknown |
| L43 alt | OPA388IDBVR / IDBVT | €2.179 / €2.501 | 0 in stock / €3.24 | — | unknown |
| L44 | TPS3808G01DBVR | €1.742 | €1.69 | −€0.05 | unknown |

[seller-listed URLs in the table; calculated conversions]

**I could not read any TI.com stock figure.** Every part page calls `https://www.ti.com/folders-inventory/api/v1/opns/inventory?opn=…`, which returned **HTTP 403** to the anonymous browser. The pages then show "Not available". The same thing happens on a calibration part, LM358BIDR, which TI almost certainly stocks (07:29:11Z). So "Not available" here means **I could not see the stock**, not that TI has none. The ADS1299-6PAG page says "Log in to order / Log in to view inventory". **Only someone logged in to a myTI account can see TI.com stock or order.** I may not log in, so whether TI.com has the exact OPA376AIDBVR or the ADS1299-6PAG in stock is **unverified**.

**Bulgaria terms on TI.com** [seller-listed https://www.ti.com/en-us/support/shipping-payment-tax-information, 07:30:55Z, country selector set to Bulgaria]:
- Currencies: USD or EUR. Payment by bank transfer or credit card.
- Incoterms for registered businesses: DDP, FCA. Carriers: DHL or FedEx, International Economy.
- Shipping for 0–1,000 pieces: **EUR 13** (USD 12).
- VAT: "0% UPFRONT". The page says its table "is based on shipping to a registered business". It does not state the treatment for a **private buyer**, so whether TI charges 20 % BG VAT at checkout is [unverified].
- Stock may ship from TI's "warehouses in North America and Asia". Under DDP TI is importer of record, so no separate duty or courier fee should arrive, but this is [unverified for B2C].
- I found no statement on whether TI sells to private individuals; a myTI account is needed to order [unverified].

**Is a TI.com parcel for the ADC worth it?** [calculated] (60.583/1.0855 = 55.81; saving per chip 70.95 − 55.81 = 15.14):

| Build | ADCs | Saving ex VAT | Less €13 TI shipping | Net incl. VAT if VAT applies to both |
|---|---|---|---|---|
| 6 ch | 1 | €15.14 | **€2.14** | about €2.57 |
| 12 ch | 2 | €30.28 | **€17.28** | about €20.73 |
| 18 ch | 3 | €45.42 | **€32.42** | about €38.90 |

So it is worth it at 12 and 18 ch, **if** these three things hold:
1. Kamen is willing to create a myTI account himself; I could not.
2. TI.com shows ADS1299-6PAG in stock once logged in.
3. Checkout for a Bulgarian private buyer really is about €13 delivered with nothing billed on arrival.

At 6 ch the saving of about €2 does not justify a second parcel. Moving the ADC out of the DigiKey cart leaves about €34 of ICs and diodes at DigiKey (12 ch). The €75 free-delivery threshold, otherwise a €25 charge [repo-verified `docs/procurement/a0.7-parts-2026-12-10/evidence-log.csv`, DigiKey delivery page read 2026-12-10T19:22:55Z], must then still be met by the passives and connectors from the other tracks [assumed; check in the lead's merge]. **Adding the small TI parts to a TI.com order is not worth it:** together they save under €1.

### 1.2 Exact TPS3808G33DBVR (U10) and OPA376AIDBVR (U11)

- **OPA376AIDBVR is out at every authorised seller checked:**
  - DigiKey: 0 (verified 07:37:26Z); OPA376AIDBVT also 0 (07:41:02Z).
  - Mouser: 0 for DBVR, DBVT, DBVRG4 and DBVTG4 (FC 07:37Z and OEMs 07:42:03Z agree).
  - Arrow 0 and TME 0 (leads).
  - TI.com stock unknown (login).

  Keep the pre-approved **OPA388IDBVT** at DigiKey: €3.24, 1,864 in stock, verified.
- **TPS3808G33DBVR:**
  - DigiKey 0 (verified 07:37:09Z).
  - TI.com has **no part page** for it (HTTP 404, 07:27:10Z) while its sister OPNs have pages. TI.com appears not to sell this exact OPN [seller-listed; reason unknown].
  - Mouser is a **conflicting lead**: FindChips 0, OEMsecrets "110 in stock, cut tape, ≈ €2.11". It cannot be confirmed because mouser.bg blocks automation.
  - Two options keep the line at DigiKey and in one parcel:
    - **Keep the Kamen-approved EP twin TPS3808G33MDBVREP** at DigiKey, €8.01, verified in stock.
    - Or, if Kamen approves the reel-suffix twin **TPS3808G33DBVT** (same device on a 250-pc reel, the logic he accepted for OPA388IDBVT), TME has **108 in stock at €1.99** ex VAT [seller-listed TME page, 07:39:46Z]. That saves only about €4 against the EP twin (8.01 − 2 × 1.99) and would need a second parcel plus confirmation that TME is a TI-authorised channel. **Not recommended** under the budget rule: the saving is smaller than any parcel.

### 1.3 Y1 shelf stock

**There is no authorised shelf stock in Europe.**
- DigiKey BG: 0 on shelf, "Factory Stock: 7,891, Non-Cancelable/Non-Returnable", €1.87 (verified 07:38:01Z, unchanged).
- Mouser, TME and Farnell do not list the part on FindChips or OEMsecrets.

The only shelf stock anywhere is **Verical (Arrow)**: 2,184 pieces held in the Americas, **MOQ 100** at $1.5045 [aggregator lead: OEMsecrets 07:35:27Z, FindChips 07:31Z]. That is about €139 for 100 oscillators plus a US parcel, so it is not useful. **Keep Kamen's decision:** 2 × SiT8008 as a DigiKey factory order (NCNR), plus the optional Geyer 12.94672 bench backup (€1.07, 1,000 in stock).

### 1.4 Which single authorised distributor carries every line in stock

| Distributor | Covers every line in stock? | What is missing |
|---|---|---|
| **DigiKey BG** | **Yes** | Y1 is factory-only everywhere; Kamen has approved this. Uses the approved alternates OPA388IDBVT, TPS3808G33MDBVREP and BAT54,235. |
| Mouser (leads only) | No | No Y1 listing at all. TPS7A2433DBVR is 0 (NCV8730 would cover U3). BAT54,215 and ,235 are both 0. TPS3808G33DBVR is in conflict. Prices are unconfirmed. |
| TME (leads) | No | ADS1299-6PAG is 0 (MOQ 160). Most TI DBVR parts are 0 or reel-only. Its TI-authorised status is unverified. |
| Farnell (leads) | No | No ADS1299-6PAG or TI-supervisor offers on the aggregators. Farnell BG returned 403. |

**DigiKey BG totals for lines L11–L14 and L36–L45** [calculated from the verified prices above; quantities per the brief; Y1 included as the factory order]:

| Build | IC lines L36–L45 ex VAT | incl. 20 % | All 14 lines (+ diodes and F1) ex VAT | incl. 20 % |
|---|---|---|---|---|
| 6 ch | €101.38 | €121.66 | €106.40 | €127.68 |
| 12 ch | €175.66 | €210.79 | €181.41 | €217.69 |
| 18 ch | €249.94 | €299.93 | €256.56 | €307.87 |

Line arithmetic for 12 ch:
- L36: 2 × 70.95 = 141.90
- L37: 3 × 0.74 = 2.22
- L38: 2 × 0.74 = 1.48
- L39: 4 × 0.91 = 3.64
- L40: 2 × 0.14 = 0.28
- L41: 3 × 2.59 = 7.77
- L42: 1 × 8.01 = 8.01
- L43: 1 × 3.24 = 3.24
- L44: 2 × 1.69 = 3.38
- L45: 2 × 1.87 = 3.74
- L11: 16 × 0.118 = 1.888
- L12: 3 × 0.43 = 1.29
- L13: 10 × 0.08 = 0.80
- L14: 3 × 0.59 = 1.77

Optional add-ons, ex VAT each: spare ADS1299-6PAG +€70.95; spare EP twin +€8.01; spare OPA388IDBVT +€3.24; Geyer 12.94672 +€1.07.

**Mouser comparison**, IC lines it could cover (leads, FindChips EUR conversion, no Y1): 6 ch about €102.52, 12 ch about €177.97, 18 ch about €253.43 ex VAT. The DigiKey equivalents without Y1 are €97.64, €171.92 and €246.20. Mouser is about €5–7 dearer **and** incomplete [calculated; leads].

**Recommendation.** DigiKey BG stays the primary and only required authorised source for every IC, Y1, the diodes and F1. Prices and stock are unchanged since 2026-12-10 apart from SN74LVC1G17DBVR stock falling from 850 to 761, still ample. The one real saving is buying the ADS1299-6PAG from TI.com: about **€17 net at 12 ch** and €32 at 18 ch, after TI's €13 Bulgaria shipping. That needs Kamen to log in to myTI and confirm stock and B2C VAT before deciding. Do not split any other IC line off DigiKey.

### 1.5 Changes against 2026-12-10 (DigiKey)

Every L11–L14 and L36–L45 price matches the brief's "old plan" column. Stock changes:
- SN74LVC1G17DBVR: 850 → 761.
- BAV199,215: about 33,984 → 33,934.

TPS3808G33DBVR and OPA376AIDBVR are still 0, and Y1 is still factory-only.

**Caution on DigiKey currency:** one in-page fetch in the shared default-profile browser came back in **USD** (ADS1299-6PAG "$77.21"), probably because another session changed the currency setting. I discarded those numbers and re-read every line in a fresh incognito tab, where the page showed €70.95 / €85.14.

## 2. Pages I could not read

| Page | Time (UTC) | Result |
|---|---|---|
| https://www.mouser.bg/ProductDetail/Texas-Instruments/ADS1299-6PAG | 07:31:20Z | In-app browser: "Access to this page has been denied … automation tools" (PerimeterX). No Mouser page was read. Every Mouser figure is an aggregator lead. No API key was asked for. |
| TI.com inventory API `https://www.ti.com/folders-inventory/api/v1/opns/inventory?opn=…` | 07:25–07:29Z | HTTP 403. Stock is shown only after login. Part pages show "Not available" even for LM358BIDR. |
| https://www.ti.com/product/TPS3808/part-details/TPS3808G33DBVR | 07:27:10Z | HTTP 404, "We can't find this page". The …DBVRG4 variant is also 404. |
| https://octopart.com/search?q=SIT8008BI-33-33E-2.048000 | 07:35:00Z | PerimeterX captcha in the browser. curl returned 403 at 07:34Z. |
| https://www.oemsecrets.com/compare/SIT8008BI-33-33E-2.048000 (curl) | 07:34Z | HTTP 403. The in-app browser passed Cloudflare and was used instead. |
| https://bg.farnell.com/search?st=ADS1299-6PAG | 07:39Z (curl), 07:40:08Z (browser) | HTTP 403 / "Access Denied (Error 403)". I could not read Farnell BG directly. |
| https://www.tme.eu/bg/en/details/ads1299-6pag/ (curl) | 07:39Z | HTTP 403. The in-app browser worked, but I only opened the TPS3808G33DBVT page. Other TME figures are FindChips leads. |
| Verical product page for the SiT8008 | — | Not opened. Old evidence EV-009 recorded 404 and "Access Denied". |
| DigiKey batch fetches from the incognito tab | 07:30–07:33Z | Temporary HTTP 403 (Cloudflare challenge). Re-run after a page navigation at 07:36–07:41Z, all successful. |
| FindChips EUR pages for TPS7A2450DBVR, SIT8008BI…, MF-MSMF020/33X-2 | 07:37Z | Returned an empty result page (about 66 kB). The USD run at 07:31–07:33Z was used for those. |
| TI authorised-distributor list | 07:42Z | Several guessed TI URLs returned 404, and a web search did not surface the list. Whether TME is TI-authorised is unverified. |

**Aggregator caveats.** FindChips "EUR" prices are FindChips' own conversion of US list prices (about ×0.928), not mouser.bg's EUR price list. OEMsecrets labels its column "BGN · лв" but shows DigiKey at the bare USD figure. Its currency handling is inconsistent, so its Mouser euro equivalents (÷ 1.95583) are only indicative.

## 3. Draft questions for sellers (not sent)

**TI.com customer support:**
> Hello. I am a private (non-business) buyer in Bulgaria without a VAT number. (1) Can I order ADS1299-6PAG (qty 2–3, tray, cut quantity) on TI.com as an individual? (2) For a Bulgarian consumer, is the order shipped DDP with Bulgarian 20 % VAT charged at checkout, so nothing more is due on delivery? (3) Is the EUR 13 International Economy rate for 0–1,000 pieces the full delivered shipping cost? (4) Is TPS3808G33DBVR still sold on TI.com? Its part page returns "page not found".

**Mouser Bulgaria:**
> Hello. Could you confirm current shelf stock and EUR prices for 595-TPS3808G33DBVR (cut tape, qty 2) and 595-ADS1299-6PAG (qty 2)? Do you have, or can you obtain, SiTime SIT8008BI-33-33E-2.048000 in small quantities (qty 2)?

**TME:**
> Hello. Is TME an authorised (franchised) distributor of Texas Instruments, and is your stock of TPS3808G33DBVT (108 pcs) sourced directly from TI or TI's franchised channel?

## Method notes

- **DigiKey:** read in an incognito in-app browser tab by fetching each exact product URL and parsing `__NEXT_DATA__` → `props.pageProps.envelope.data` (`messages`, `priceQuantity.pricing[].mergedPricingTiers`), with requests 8 s apart.
- **TI.com:** part-details pages read as rendered text in the in-app browser.
- **Mouser, TME and Farnell:** read through FindChips `search/<MPN>?currency=EUR` (curl, with the HTML `data-stock` and `data-price` attributes parsed) and OEMsecrets compare pages (in-app browser). These are leads.
- **TME:** one direct product page was read (TPS3808G33DBVT).
- Raw aggregator HTML stayed in the session scratchpad and is not committed.
- **Safety:** nothing here changes the unqualified-assembly rule. Electrodes stay off people.
