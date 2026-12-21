> [!NOTE]
> **HISTORICAL — A0.5 PROCUREMENT HANDOFF (2026-12-06).**
> This document records the historical 8-channel A0.5 single-board sourcing snapshot (`110` fitted parts, `ADS1299IPAG`, `ESP32-P4-WIFI6-DB`, P1/Sinelink/Sino-k comparison). For the active 12-channel **A0.8 RC2 (Phase 2D)** candidate (`67` distinct fitted purchasing codes post-`R148 = 120 Ω`, `331` fitted parts, separate spares/coupons/trial mechanicals, live cart reconciliation deferred to Phase 4), see [`hardware-a0.8/bom/BUYING_DELTA.md`](../hardware-a0.8/bom/BUYING_DELTA.md). Note **`V-07`** (Sinelink `81000000040` / `850002-05` + `H88222-1.5`) is **`CLOSED — OWNER-CONFIRMED COMPATIBILITY`**. Original A0.5 document is preserved verbatim below.

---
# Parts and sourcing handoff

Updated 2026-12-06 for one hand-assembled A0.5 board delivered to Bulgaria. The [grouped PCB BOM](../hardware/bom/bom-candidates.csv) has 110 fitted electrical components in 29 groups with 27 distinct MPNs. The December 5 conversation reviewed a newer private DigiKey export. It accounted for 99 of the 110 fitted positions, with U1 and all ten jacks intentionally absent. R41–R48 were present in that export. An earlier cart lacked them. Recheck quantities against the exact cart being ordered.

## Outstanding purchases

| Item | Last evidence from the conversation | What would resolve it |
| --- | --- | --- |
| U1, quantity 1 | TI `ADS1299IPAG` and `ADS1299IPAGR` use the same eight-channel PAG footprint. Kamen saw no TI direct stock, a 2027 DigiKey.bg replenishment, and a Fly-Wing total of about US$108 before tax. Newark showed a lead time. He contacted ComSIT. Heisener offered an RFQ. | A traceable single-piece offer with VAT, freight and arrival in Bulgaria within the requested three weeks. No firm delivered quote or purchase is recorded. Recheck live availability. |
| J1–J10, quantity 10 | The PCB uses P1 black `8R003661901F`. Red `8R003661902F` shares the 36619 drawing. Kamen's DigiKey.bg cart removed the Marketplace line even in USD. A separate guest-cart result differed. The cause for his account and free-shipping eligibility remain unconfirmed. | Delivered quote for ten, plus physical fit with two adjacent lead plugs at 8.20 mm pitch. One tail is the electrical contact and two mounting tabs enter isolated plated slots. |
| Lower-cost jack | Sinelink `81000000040`, 3P, was the last recommended sample candidate. The December 5 drawing comparison found 10.15 mm nominal signal-to-tab spacing versus 10.16 mm on the PCB, and 5.0 mm versus 5.08 mm across tabs. The seller showed about US$23.50 for ten red jacks with standard shipping before tax. | Check the exact variant, terminal identity, tab dimensions, seating, retention and shroud clearance on a sample. Stäubli `65.3300-21` / `65.3301-21` are panel alternatives requiring different mechanical support and wiring. The A0.5 footprint remains P1. |
| Electrodes | One Sino-k `SGE117DN` set supplies eight recording contacts, REF and BIAS. Kamen identifies the instrument-end connector as a **female 1.5 mm DIN 42802 touchproof socket**. The P1 family has the complementary contact. | Verify actual mating, adjacent plug access and cable strain. A supplier reply or physical trial has yet to be recorded. |

Sources for a fresh parts check include [TI package details](https://www.ti.com/product/ADS1299/part-details/ADS1299IPAG), the [P1 drawing](https://catalog.p1tec.com/dash50/36619_dash50.pdf), [Sinelink specifications](https://www.sine-link.com/medical-cable-accessories/3-pin-socket-for-din42802), the [seller's drawing and variant](https://www.alibaba.com/product-detail/3-PIN-Socket-Female-Socket-for_62497934533.html) and the [SGE117DN selection](https://www.sinokmed.com/collections/ecg-cables/products/eeg-cable-10-leadwires-golden-plated-cup-electrodes?variant=42757052924081). Prices above describe the old comparison. Stock, freight and delivery need a fresh checkout or written quote.

## December cart substitutions

These were desk assessments for purchasing. The original component catalog and manufacturing files still identify the A0.5 parts. Record the actual installed MPNs when assembling.

| Positions | A0.5 BOM | December cart and disposition |
| --- | --- | --- |
| C37 ×1 | `C0805C106K3PACTU` | Keep `TMK212BBJ106KG-T`. Kamen reported it became available. Both are 10 µF, 25 V, X5R, 0805. Effective capacitance on the 5 V rail remains a bench check. |
| C29, C42 ×2 total | `C1210C226K3RACTU`, X7R | Keep `C1210C226K3PACTU`, X5R, for the intended room-temperature build. Same 22 µF, 25 V, 1210 footprint. The exact part's typical bias curve supports the pair at the 4.5 V reference. The original aging/temperature calculation belongs to the X7R part. Verify effective capacitance and startup on the assembly. |
| C24 ×1 | `T491B107M006AT` | `T491B107K006AT` has the same 100 µF, 6.3 V polarized B case and tighter initial tolerance. Check polarity at assembly. |
| R50, R52 ×2 total | `RC0805FR-07499RL` | `AC0805FR-07499RL` matches 499 Ω, 1%, ⅛ W, 0805. R1–R18 in the newer cart were already the specified 0.1% input resistors. |
| J12 ×1 | `B2B-XH-A(LF)(SN)` | The shortened JST base designation appeared in the cart. Confirm the full orderable header and finish on the seller line. The cable needs the mating two-position housing and contacts. |

The [reference capacitor sheet](https://search.kemet.com/component-documentation/download/specsheet/C1210C226K3PACTU) and [TI reference requirement](https://www.ti.com/lit/ds/symlink/ads1299.pdf) support the reference-pair assessment. None of these five cart lines called for a copper change in the desk review.

## Off-board items and order sequence

Kamen removed the extra ESP32 DevKit from the cart. The selected **ESP32-P4-WIFI6-DB** is a separate purchase. He owns an ESP32-WROOM and an S3-Zero and reports no S3-Nano. The six-AA alkaline pack is nominally 9 V. J12 feeds the EEG board's onboard 5 V and 3.3 V regulators. The P4 needs its own protected branch. The historical Nano VIN, fuse and diode assumptions cannot size that branch. [Controller and power requirements](CONTROLLER_AND_ELECTRODES.md)

1. Resolve the ADC offer and obtain connector fit evidence before freezing the bare PCB order.
2. Budget the covered holder and six cells, master switch, branch protection/regulation, keyed J11 cable, J12 mate, SW1 shunt if used, strain relief and assembly consumables. Freeze controller-side parts after checking P4 input, peak current and service access.
3. Compare the delivered cart, controller, leads and fabrication costs. Kamen plans to defer the enclosure and has no experienced body-connected electronics reviewer lined up. Service exclusion and complete-system qualification remain open even if the PCB parts can be sourced.
