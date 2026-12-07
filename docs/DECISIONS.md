# Project decisions

Use this record for accepted choices and their reasons. The [status page](STATUS.md) tracks pending evidence, and the [purchasing handoff](PROCUREMENT.md) tracks candidate substitutions.

| Decision | Reason and boundary |
| --- | --- |
| Build a working eight-channel wireless EEG instrument, then evaluate BCI | Kamen wants a usable final instrument and a good first board. Bench qualification is a development phase. |
| Use one ADS1299IPAG or packaging-equivalent ADS1299IPAGR | Eight simultaneous channels with integrated gain. REF and BIAS account for the other two physical contacts. |
| Use the routed four-layer A0.5 EEG board as the baseline | 88 × 90 mm, hand assembly, continuous In1 ground. The saved PCB defines copper. The A0.5 fabrication and assembly archives are candidates for review. |
| Use unipolar 5 V analog and 3.3 V digital rails on the EEG PCB | U2/U3 regulate the protected battery input. Keep the controller's radio load on its own supply branch. |
| Keep a shared REF, separate BIAS and two default-disabled TXU0304 buffers | All eight INxN pins share REF. Source impedance, leakage, noise rejection and bias stability need measurement. Buffer grounds are common. |
| Start at 250 SPS, gain 12, mode-1 SPI at 1 MHz | Preserve raw acquisition and visible loss before plotting, filtering or classification. |
| Use ESP-IDF 5.5.6 and binary protocol v1 as the milestone-1 working baseline (2026-12-06) | Waveshare's P4/C5 examples use ESP-IDF 5.5.6. The protocol keeps the raw 27-byte frames, ISR DRDY index and timestamp, flags, STATS and register dumps, and creates a session ID at START. GitHub Copilot drafted it, and it was corrected in [review](reviews/independent-d7856b6-2026-12-06/SUBAGENT_CODE_REVIEW.md). Revisit after the first ESP-IDF build and bench session. [Protocol](../firmware/PROTOCOL.md) |
| Select Waveshare ESP32-P4-WIFI6-DB on 2026-12-06 | Kamen wants this board for EEG and future projects. The P4 handles acquisition and the C5 wireless. Kamen owns an ESP32-WROOM and S3-Zero and corrected the earlier S3-Nano ownership assumption. No P4 purchase is recorded. |
| Keep the EEG-side J11 functions and design a new host cable | J11.1 is GND, J11.2 keyed NC, J11.11 HOST_3V3, J11.12 IF_EN. The older Nano map would assign IF_EN to a P4 radio wake pin. The Nano direct-VIN power scheme is superseded. |
| Remove the on-board warning text and add author art (2026-12-06) | Kamen chose a front silkscreen with "NEURONIC A0.5", "kamenzh" and a brain drawing instead of "BENCH ONLY / NO BODY CONNECTION". The change is silkscreen-only. The bench-only rule in this repository still applies: no person may be connected until the qualification and safety review pass. [Fabrication note](../hardware/fabrication/A0.5/README.md) |
| Design A0.6: one new PCB with two ADS1299-6 for 12 recording channels, A0.5 preserved byte for byte (2026-12-06/07) | Kamen's owner brief ([A0_6_MISSION.md](A0_6_MISSION.md)). The design is a prototype candidate in `hardware-a0.6/`, and ordering still waits on its "Before I order" items. [Architecture](A0_6_ARCHITECTURE.md) · [Handoff](A0_6_HANDOFF.md) |
| Fix the A0.6 board from the 2026-12-07 board review | No vias in pads, straight electrode links, no mirrored two-pin parts, and visible reference designators where they fit. R32 is 3.3 kΩ, so PWDN rests near 0.12 V against the SiT8008's typical OE pull-up. SiTime states no minimum, so this is checked on every board (bench §2.5), and A0.7 gets a PWDN default that does not depend on Y1. Reference labels go on the silkscreen only where they are clearly nearest their own part; the rest stay on the assembly drawing. The firmware turns the ADC reference on before it reads the MVDD supply monitor. A power-good signal and J17 negative-fault protection wait for A0.7. [Board review](A0_6_BOARD_REVIEW.md) |
| Explore A0.7: stackable boards, one ADS1299-6 each, sharing REF and BIAS through built-in connectors (2026-12-07) | Kamen's direction: start with one six-channel board and add identical boards when more channels are needed. The detailed choices in the [architecture proposal](A0_7_STACK_ARCHITECTURE.md) are proposals until its independent reviews are dispositioned. They are the base on top, ESQ -13 connectors, per-module REF networks, base-only bias, shared DVDD and per-module AVDD, power-good gating of the clock, J11 pin 14 as CS3 and MF-MSMF020-2. A0.6 stays a finished, reviewed alternative. [Implementation prompt](A0_7_STACK_PROMPT.md) |
| Retain the physical service exclusion requirement | Kamen plans to defer an enclosure. An unplugged controller carrier and blocked USB access while docked still require mechanical design and verification. |
| Keep a single repository handoff for Codex and Claude (2026-12-06) | Both providers use the same project decisions. Local conversation import supplies history. Domain-specific records supply durable engineering evidence, including the contents of prior attachment discussions. |

## Hardware history

| Revision | Change and original evidence |
| --- | --- |
| A0.2 | [Protection, power and socket review](PROTECTION_POWER_REVIEW_A0_2.md) at the [hardware checkpoint](https://github.com/kamenzh/neuronics-eeg/commit/558886f). |
| A0.3 | [Fixes](REVIEW_FIXES_A0_3.md) and [independent review](reviews/independent-577aad8-2026-11-17/REPORT.md) cover routing, buffers, reference capacitance and jack slots. Its 107 fitted parts and strict DRC findings are revision-specific. |
| A0.4 | [Rail discharge and header changes](A0_4_DESIGN_REVIEW.md) include J11/SW1 hole corrections and footprint-filter fixes. |
| A0.5 | [Protection review](A0_5_PROTECTION.md) and [hardware commit](https://github.com/kamenzh/neuronics-eeg/commit/77c3dc5cde632337d13722d3eafaf4a7848c5183). Two 100 kΩ resistors per recording/REF path, revised input capacitors, a second 499 Ω AVDD bleed, revised PTC and J11 keying improved bounded fault behavior. |

For the numerical comparisons, historical commit sequence and IR-01 through IR-10 dispositions, see the [detailed decision history at the handoff](https://github.com/kamenzh/neuronics-eeg/blob/207644c6861b81567ae1ba0854afe0e5a8d1773a/docs/DECISIONS.md). Cite review findings with their report and revision because earlier reviews reused the same identifiers.
