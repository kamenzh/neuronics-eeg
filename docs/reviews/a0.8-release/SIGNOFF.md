# A0.8 RC1 sign-off

Date 2026-12-13. Lead: Claude Opus 5.5, resuming the GPT-6.3 Astra Persistent run after its Codex quota stop. Bound to PCB SHA-256 `1c4f9fe6a966bc9462174d05eb4b55768663a7850830e95adb25e9cd0df8f0a7`, the schematic, BOM and archive hashes in [VERIFICATION](../../../hardware-a0.8/VERIFICATION.md#revision), and the [fab manifest](../../../hardware-a0.8/fabrication/A0.8/manifest.json). [Work log](CHECKPOINT.md) · [Baseline](baseline.json)

## Verdicts

| Gate | Verdict | Basis |
| --- | --- | --- |
| **Engineering file release** | **RELEASED FOR REVIEW (RC1)** | All file-level checks pass on RC1 and every release blocker found so far is fixed and rechecked. Open items below need hardware, vendor or fabricator evidence; none can be closed from files. |
| **Ordering the first prototype** | **Parts: GO · PCB: HOLD** (amended 2026-12-15) | Parts: DigiKey, Mouser, Alibaba jacks and eBay leads may be ordered, subject to the checkout checks in the [order plan](../../procurement/a0.8-release/README.md#order-plan-2026-12-15). PCB: wait for the V-07 jack/plug fit, the ESQ/standoff length check and the fabricator's production Gerbers (G-01…G-03). The 2026-12-13 verdict was HOLD for both. |
| **Assembled-system acceptance** | **NOT STARTED** | Needs the dummy-fixture [bench plan](../../../hardware-a0.8/BENCH.md): start-up screen, dip matrix, shutdown/restart, sync, noise and harness/USB exclusion. No tool result counts as a physical pass. Electrodes stay off people. |

## Punch list (most severe first)

### Fixed in RC1

| ID | Severity | Finding | Fix and recheck |
| --- | --- | --- | --- |
| F-01 | Blocker | U18 TLV803EA30DBZR had RESET on pin 1 (ground). TI SLVSES2J Table 6-1/12-1: 1 GND, 2 RESET, 3 VDD. Same error in the preserved A0.7 guard. | Pin map, symbol and netlist test corrected. Netlist 309/309, pad map 175/175. |
| F-02 | Major | Base DVDD fast-dip coverage lost when the EP supervisor was removed; U18 alone can miss a 20 µs dip. | U13 → TLV9022 with a DVDD channel (R127/R128/R129) into PG_LOCAL on every board. Release model: DVDD start margin +35.3 mV, fall margin +27.7 mV after 5 µs. |
| F-03 | Major | Slow open-drain PG_LOCAL rise fed a non-Schmitt AND. | U21 → SN74LVC1G97 as ROLE_IN AND PG_LOCAL (Table 7-1, B grounded). |
| F-04 | Major | Floating ADS DOUT into the old buffer while deselected. | U15 → SN74AUP1G125 gated by local CS; R86 2.7k holds CS high when U14 is off. |
| F-05 | Major (fab) | RC1 GND via beside U22 pin 3 inside the 0.15 mm drill-to-mask keep-off. | Via moved to y = 133.90 mm. DRC 0/0, CAM readback 10/10. |
| F-06 | Minor | OPA376 out of stock. | U11 → OPA388IDBVT (same DBV pinout), R96 680 Ω, C15 22 pF (21.1 pF from saved copper). |
| F-07 | Minor | C104 X7R out of stock at DigiKey and €2.70 at Mouser. | Same X5R part as the VREFP pair; no analysis credits X7R. |
| F-08 | Minor | Stale third-slot and U7 notes on the stack and host sheets. | Regenerated from the design source; fresh check 40/40. |

### Open, with owner and evidence required

| ID | Severity | Item | Evidence that closes it | Owner |
| --- | --- | --- | --- | --- |
| G-01 | Order gate (PCB) | V-07 jack/plug fit | Two Sinelink 81000000040 samples and the eBay H88222-1.5 lead lot (Sino-k until 2026-12-15) seated in an 11 mm jig, then both rows at the minimum stack pitch: full seating, retention, continuity, no tab contact. Pass limits are in the [drawing fit check](sinelink-850002-fit.md#plug-compatibility-ebay-h88222-15-leads). The drawing itself matches the footprint. | Kamen (bench) |
| G-02 | Order gate | Fabricator CAM | JLCPCB production Gerbers inspected: plated slots, NPTH, mask openings and the tight via-to-mask spots match the review ZIP. | Kamen, before payment |
| G-03 | Order gate | Stack dry-mate | ESQ engagement and the first-contact guide (−0.02 mm modelled worst-case lead) on real parts. | Kamen (bench) |
| G-04 | Acceptance | 5 V start-up margin | Per-board screen: MON_1V25 within ±0.45 %, AVDD 4.890–5.110 V, PG_LOCAL releases on 20 cycles at 10/25/40 °C. Calculated −14.4 mV at the unscreened full-temperature corner; failure is fail-safe (no start). | Kamen (bench) |
| G-05 | Acceptance | Rail dips and escape bound | Dip matrix in BENCH step 5, including each board's minimum detected width and proof that shorter dips leave codes within noise. | Kamen (bench) |
| G-06 | Acceptance | Shutdown and restart | P-03 differentials ≤ +0.25 V including uncertainty; the 5 mV/µs fall case exceeds the calculated VREFP screen and must be shown safe or excluded by the fixture. IF_EN restart order. | Kamen (bench) |
| G-07 | Acceptance | Sync, noise, REF/BIAS, Wi-Fi | Both DRDY streams, START phase, noise and common-mode null (final C15) on dummy sources. | Kamen + firmware |
| G-08 | Acceptance | Harness and USB exclusion | Removable carrier breaks every contact before USB can mate; a plugged USB blocks docking. | Kamen (mechanical) |
| G-09 | Purchase | Checkout stock and price | Live DigiKey/Mouser pages were blocked; confirm in-stock quantity for each new line, especially ADG4612 (Mouser price conflict), SN74LVC1G17 and SiT8008BIF11. | Kamen at checkout |
| G-10 | Document | Datasheet rechecks the RC1 reviewer could not download | Re-read the ADG4612 logic level, ON polarity and unpowered-terminal limits; Nexperia 74LVC541A-Q100 pin map and Ioff; SiTime decode of SiT8008BIF11-33E-2.048000G (2520, OE, ±20 ppm). The manufacturer sites blocked automated download this session. | Next review session or Kamen |

## Independent review

Earlier in this run a Claude Team analog review (frozen source) and a second Claude Team review (staged RC) found the U17 intermediate-rail, VREFP start-up, BIAS transient, population-note and recorder-contract items carried into F-02…F-08 and the bench plan. The final independent review of the RC1 guard and clock paths (Claude Sonnet 5.5, same PCB hash) is [independent-review-rc1-guards.md](independent-review-rc1-guards.md). It found **no blocker and no major**. All in-scope pins matched their exact order codes, the 636 PCB pad nets matched the netlist, the FIT/DNP tags matched all three BOMs, and its trip points agreed with the release model to within about 2 mV. Lead dispositions:

| Review item | Disposition |
| --- | --- |
| M-1 AVDD start-up margin (+17 mV stacked, +54 mV at the ±1.25 % corner; repo −14.4 mV judged pessimistic) | Agreed, no copper change. BENCH start-up screen now also records the AVDD level where PG releases (G-04). |
| M-2 AVDD fast-fall margin about 2–7 mV after 5 µs | Agreed. Already a fixture gate (G-05). |
| M-3 R87 10 kΩ PG pull-up current | No change. TPS3702 recommended operating conditions allow R_PU 2.2 kΩ–10 MΩ, and its application section suggests 10 kΩ–1 MΩ. |
| N-1…N-8 notes (hysteresis only from the 4.7 M resistors, BASE_PRESENT means base DVDD present, no pull-up on BUF_DISABLE, slow PG release into Q2, firmware keeps ADS GPIO2 an input, standalone SLOT2_OK) | No damage path found. BUF_DISABLE is driven push-pull by U16 on the same DVDD rail as U14. The recorder contract already sets ADS GPIO1–4 as inputs. |
| Unverified: ADG4612 datasheet, Nexperia 74LVC541A-Q100 datasheet, SiT8008 order-code decode and land pattern | Open document check G-10 below. U17 is unchanged from A0.7, whose handoff records the ADG4612 power-off behaviour, and R97 10 kΩ bounds the current even if the switch conducts. The SiT8008 2520 code and land pattern were checked in the A0.7 pre-fab work. |

## Amendment, 2026-12-15

- **Jack drawing.** The Alibaba seller confirmed the Sinelink 850002 drawing for item 62497934533. It was checked against the saved RC1 board (same PCB hash). It fits every printed tolerance; the finished-hole tolerances used are assumed values. No PCB or footprint change is needed. One assembly control was added to BENCH step 1: square the jacks against a ruler while soldering. [Fit review](sinelink-850002-fit.md)
- **Electrode leads.** Kamen replaced Sino-k SGE227DN with eBay H88222-1.5 (2 × 10). The female DIN 42802 plug geometry is assumed from the listing type and is not confirmed. G-01 measures it.
- **Staging and risk acceptance.** Kamen orders the jacks and leads on 2026-12-15. DigiKey, Mouser and JLCPCB follow on 2026-12-16 after a final independent review ([brief](../../A0_8_FINAL_REVIEW_PROMPT.md)). Kamen accepts the risk of re-ordering a prototype batch. If that review finds no hard fabrication blocker, G-01 and G-03 move from PCB order gates to mandatory assembly-stage checks, and G-02 is done in JLCPCB's production-file confirmation. The PCB verdict below stays HOLD until that review sets it.
- **Ordering.** The parts verdict changes to GO, with checkout checks. The PCB order stays on HOLD. No order, cart action, login or seller contact was made.

## Not done in this run

No commits, pushes, orders, cart actions, logins or seller contact. Live supplier pages could not be read. No hardware was built or measured.

On 2026-12-15, at Kamen's request, the A0.7 pre-fab and A0.8 RC1 work was committed to branch `a0.8/stackable-ads1299-6` and pushed to GitHub for the final review. It was not merged into main. Git stores text with LF line endings, which is the manifest convention. The GitHub copy of the PCB therefore hashes to `4827a20b9f2e1438…`, the LF-folded form of `1c4f9fe6…`. A Windows checkout with `core.autocrlf=true` restores the exact `1c4f9fe6…` bytes. The ZIPs and the purchasing BOM are byte-identical. The design is not validated for use on people.
