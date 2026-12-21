# Project decisions

> **[Phase 3A local engineering branch](reviews/a0.8-rc2/README.md) · ORDER HOLD / NO-GO.** Phase 2D CAD remains frozen. Use the Phase 3A action register and controlled order specification for unresolved work.

Preserve both P1-C2 power vias. For the prototype accept GB-001 only as a symbol drawing deviation. Keep R148 at 120 Ω and R101 at 10 kΩ pending electrical qualification. Keep RC1 and main separate.

Use this record for accepted choices and their reasons. The [status page](STATUS.md) tracks pending evidence and open holds. Historical A0.5/A0.6/A0.7/RC1 decisions are preserved below for audit traceability.

## Active A0.8 RC2 (Phase 3A) decisions

| Decision | Reason and boundary |
| --- | --- |
| Close **V-07** as **`CLOSED — OWNER-CONFIRMED COMPATIBILITY`** (2026-12-20, Phase 2D) | Kamen confirms actual Sinelink jack (`81000000040` / `850002-05`) and electrode-lead (`H88222-1.5`) compatibility has already been checked and is acceptable. Do **not** reopen jack/electrode selection without contradictory evidence. Do **not** claim independent physical measurements in the repository. Retain incoming inspection, straightedge jack mounting/alignment, soldering, tab isolation, and assembled-board fit requirements. |
| Adopt **`R148 = 120 Ω`** (`Yageo RC0603FR-07120RL`, 0603, 1%, 0.1 W, max h `0.55 mm`) across all variants (2026-12-20, Phase 2D) | Drop-in `0603` replacement for `RC0603FR-0782RL` on `ADC_RESET_N` (`SLOT1`, `SLOT2`, `SOLO`) — zero copper, drill, mask, or visible silkscreen changes. Improves simulated pad margin (from `−87.64 / −224.62 mV` at `82 Ω` to `+79.33 / +57.65 mV` at `120 Ω` per 2B4/2C) and reduces ideal sustained DC short dissipation at `3.376 V` and `−1%` tolerance from `140.40 mW` (`> 100 mW`) to `95.94 mW` (`109.09 mW` at `3.6 V` — not a short-circuit protection design; driver current, source impedance, duty, and thermal derating matter). `R146/R147/R149` remain `82 Ω (0603)`, `R144/R145` remain `82 Ω (0805)`, `R150=73.2 Ω (0603)`, `R151=47 Ω (0603)`, `R41=100 Ω (0805)`. Purchasing lines go `66 → 67`; fitted count stays `331`. Keep `100 Ω 0603` (`RC0603FR-07100RL`) as optional bench fallback. |
| Use **12-channel A0.8 RC2** (`94.00 × 100.00 mm`, 4-layer `JLC04161H-7628`, ENIG, green mask, tented vias) with Waveshare **`ESP32-S3-Zero`** (Phase 2D) | Two identical boards (`ADS1299-6PAG` each: Slot 1 upper base + Slot 2 lower expansion; plus `SOLO` 6-ch bring-up), keyed 14-pin `J11` (`CS2_N`/`DRDY2_N` on 13/14, `RUN_OK` on `TP10`/`GPIO14`), common `2.048 MHz` `Y1`, independent local `TPS7A24` `5 V` & `3.3 V` rails per board, one buffered `REF` (`J9`/`U11`/`U17`), one base-only provisioned `BIAS` (`R58` DNP). No mixing with A0.7 (`J18.15` changed from `CS3` to `DRDY2`). |
| Fix quarantine hold arithmetic documentation (Phase 2D) | At `250 SPS` (`4.00 ms` period), `4 periods + 50 µs` = **`16.05 ms`** minimum quarantine hold (NOT `= 20 ms`). `20.00 ms` (`5 periods`) is a deliberate conservative buffer above the `16.05 ms` minimum. |
| Defer A0.8 firmware implementation until after PCB/components are ordered (Phase 2D) | Keep firmware requirements as documentation only (`2B4/FIRMWARE_ADDENDUM.md`, `2C/PROTOTYPE_ROADMAP.md` §5). Do not implement firmware now and never flash legacy A0.5/P4 firmware onto A0.8. |
| Keep all remaining holds in force (Phase 2D) | **`V-08`** (ESQ coupon/solder process/hole tolerance), **`V-09/USB-01`** (two-way USB physical exclusion), **`V-10`** (standoff/gap/engagement tolerance — trial Würth `971120354` vs `971120324` baseline), **`P-03/P-05/P-09`** (power, shutdown, and rail-dip qualification), **production-file CAM approval**, **renewed release provenance** (clean-history/manifest provenance), **battery hold**, **no human/animal use**, and **no purchasing/fabrication/power authorization** remain active. Live cart reconciliation is deferred to **Phase 4**; historical `.xlsx` workbooks are untouched. |

## Historical decisions (preserved)

| Decision | Reason and boundary |
| --- | --- |
| Build a working eight-channel wireless EEG instrument, then evaluate BCI | Kamen wants a usable final instrument and a good first board. Bench qualification is a development phase. *(Historical A0.5 scope; superseded for active build by 12-channel A0.8 RC2.)* |
| Use one ADS1299IPAG or packaging-equivalent ADS1299IPAGR | Eight simultaneous channels with integrated gain. REF and BIAS account for the other two physical contacts. *(Historical A0.5.)* |
| Use the routed four-layer A0.5 EEG board as the baseline | 88 × 90 mm, hand assembly, continuous In1 ground. The saved PCB defines copper. The A0.5 fabrication and assembly archives are candidates for review. *(Historical A0.5.)* |
| Use unipolar 5 V analog and 3.3 V digital rails on the EEG PCB | U2/U3 regulate the protected battery input. Keep the controller's radio load on its own supply branch. |
| Keep a shared REF, separate BIAS and two default-disabled TXU0304 buffers | All eight INxN pins share REF. Source impedance, leakage, noise rejection and bias stability need measurement. Buffer grounds are common. *(Historical A0.5.)* |
| Start at 250 SPS, gain 12, mode-1 SPI at 1 MHz | Preserve raw acquisition and visible loss before plotting, filtering or classification. *(Carried forward into A0.8.)* |
| Use ESP-IDF 5.5.6 and binary protocol v1 as the milestone-1 working baseline (2026-12-06) | Waveshare's P4/C5 examples use ESP-IDF 5.5.6. Drafted by GitHub Copilot and corrected in [review](reviews/independent-d7856b6-2026-12-06/SUBAGENT_CODE_REVIEW.md). *(Historical A0.5/P4 draft; do NOT flash onto A0.8.)* [Protocol](../firmware/PROTOCOL.md) |
| Select Waveshare ESP32-P4-WIFI6-DB on 2026-12-06 | Historical A0.5 controller choice. Kamen owns an ESP32-WROOM and S3-Zero (no P4 purchase recorded). A0.7/A0.8 target the owned **ESP32-S3-Zero**. |
| Keep the EEG-side J11 functions and design a new host cable | Historical 12-pin A0.5 contract: J11.1 GND, J11.2 keyed NC, J11.11 HOST_3V3, J11.12 IF_EN. *(Extended to 14-pin on A0.8 with CS2_N on 13, DRDY2_N on 14, and RUN_OK on TP10/GPIO14.)* |
| Remove the on-board warning text and add author art (2026-12-06) | Historical A0.5 silkscreen choice. Bench-only rule still applies: no person may be connected until qualification and safety review pass. [Fabrication note](../hardware/fabrication/A0.5/README.md) |
| Design A0.6: one new PCB with two ADS1299-6 for 12 recording channels, A0.5 preserved byte for byte (2026-12-06/07) | Kamen's owner brief ([A0_6_MISSION.md](A0_6_MISSION.md)). Historical alternative in `hardware-a0.6/`. [Architecture](A0_6_ARCHITECTURE.md) · [Handoff](A0_6_HANDOFF.md) |
| Fix the A0.6 board from the 2026-12-07 board review | No vias in pads, straight electrode links, no mirrored two-pin parts, visible reference designators where they fit, R32 3.3 kΩ. [Board review](A0_6_BOARD_REVIEW.md) |
| Explore A0.7: stackable boards, one ADS1299-6 each, sharing REF and BIAS through built-in connectors (2026-12-07) | Historical proposal superseded by A0.8 RC1/RC2. [Architecture proposal](A0_7_STACK_ARCHITECTURE.md) · [Implementation prompt](A0_7_STACK_PROMPT.md) |
| Retain the physical service exclusion requirement | An unplugged controller carrier and blocked USB access while docked still require mechanical design and verification (`V-09/USB-01`). |
| Keep a single repository handoff for Codex and Claude (2026-12-06) | Both providers use the same project decisions and durable domain records. |
| Revise the A0.7 candidate before first fabrication (2026-12-12) | 94 × 100 mm outline, 11 mm socket pitch, local 3.3 V regulators, owned S3-Zero, 2520 SiT8008B. *(Pre-fab A0.7 contains U18 pin error — do not build.)* [Pre-fab handoff](A0_7_PREFAB_HANDOFF.md) |
| Close the A0.7 layout and prepare local review archives (2026-12-12) | Historical A0.7 checkpoint. [Handoff](A0_7_PREFAB_HANDOFF.md) · [Shopping list](procurement/A0_7_LAYOUT_CLOSE_SHOPPING_LIST.md) |
| Implement A0.8 as a separate base plus one expansion candidate (2026-12-13) | One shared artwork, freed CS3 contacts return expansion DRDY, standalone uses R113. [Architecture decision](A0_8_ARCHITECTURE.md) |
| Release A0.8 RC1 for engineering review; hold the order (2026-12-13) | Fixed U18 pin map, added TLV9022 DVDD fast detection, LVC1G97, AUP1G125, U22 clock buffer, OPA388. *(Historical RC1 — superseded by RC2.)* [Sign-off](reviews/a0.8-release/SIGNOFF.md) |
| Stage the orders and fabricate before the fit test (2026-12-15) | *Superseded by subsequent RC2 holds.* Jacks/leads selection (Sinelink `850002-05` + eBay `H88222-1.5`) retained and now closed under `V-07` owner confirmation; PCB ordering remains on hold pending Phase 2D/CAM gates. [Review brief](A0_8_FINAL_REVIEW_PROMPT.md) |
| Keep the RC1 jack footprint; buy Sinelink jacks from Alibaba and eBay H88222-1.5 leads (2026-12-15) | Drawing fit check passed; `V-07` later closed by owner confirmation (2026-12-20, Phase 2D). [Fit review](reviews/a0.8-release/sinelink-850002-fit.md) |
| Change carts by delta against the saved exports (2026-12-13) | Historical RC1 workbook (`A0.8_RC1_cart_changes.xlsx`) is preserved untouched; live cart reconciliation for RC2 (`67` lines post-`R148`) moves to **Phase 4**. [RC1 cart changes](procurement/a0.8-release/README.md) |

## Hardware history

| Revision | Change and original evidence |
| --- | --- |
| A0.2 | [Protection, power and socket review](PROTECTION_POWER_REVIEW_A0_2.md) at the [hardware checkpoint](https://github.com/kamenzh/neuronics-eeg/commit/558886f). |
| A0.3 | [Fixes](REVIEW_FIXES_A0_3.md) and [independent review](reviews/independent-577aad8-2026-11-17/REPORT.md) cover routing, buffers, reference capacitance and jack slots. |
| A0.4 | [Rail discharge and header changes](A0_4_DESIGN_REVIEW.md) include J11/SW1 hole corrections and footprint-filter fixes. |
| A0.5 | [Protection review](A0_5_PROTECTION.md) and [hardware commit](https://github.com/kamenzh/neuronics-eeg/commit/77c3dc5cde632337d13722d3eafaf4a7848c5183). |
| A0.8 RC1 | Fixed U18 pin map, dual TLV9022, LVC1G97/AUP1G125, U22 clock buffer, OPA388 (`62` codes, `315` fitted parts; superseded by RC2). |
| A0.8 RC2 (2B0–2C) | Added `R144/R145` (0805 `82 Ω`) and `R146–R151` (0603 series damping), `220` components, `151` nets, `331` fitted parts, `66` codes, PCB `9f188a80…`. |
| A0.8 RC2 (Phase 2D) | Updated `R148` to `120 Ω` (`RC0603FR-07120RL`, zero copper change), `67` codes, closed `V-07` (owner-confirmed compatibility), updated docs/assembly guidance. Post-integration PCB SHA: raw `1365bfedbf29f49879dfc4fe4e62c9782c2524782c26dff8b3740b6e6f6dd529` (LF `9bac4b159f53cce45a0d02ac6ee876372addf55324aee4b43d0aa5bda89eeb3f`, zero copper/drill change vs `9f188a80…`). |

For the numerical comparisons, historical commit sequence and IR-01 through IR-10 dispositions, see the [detailed decision history at the handoff](https://github.com/kamenzh/neuronics-eeg/blob/207644c6861b81567ae1ba0854afe0e5a8d1773a/docs/DECISIONS.md). Cite review findings with their report and revision because earlier reviews reused the same identifiers.
