# Decisions

Accepted choices and their reasons. [Status](STATUS.md) lists what is open. "Calculated" and "model" mean: not measured.

## The instrument, A0.8

| Decision | Reason and limit |
| --- | --- |
| Two equal boards with one `ADS1299-6` each, 12 channels together (December 2026) | A fault is found on one small board and costs one chip, not two. The base works alone with 6 channels |
| Everything can be soldered by hand: parts in 0805 and larger where possible, few in 0603, chips with legs | The owner builds it with an iron and hot air. The one exception is the oscillator `Y1` with four pads under its body |
| `ESP32-S3-Zero` as the module, on a carrier of its own | Small, cheap, with Wi-Fi, and it has enough pins with real headers. The carrier can be repaired without touching the boards |
| The carrier has its own floating input at 8.5 V, limit 500 mA. `UH1` supplies 5 V to the module | Radio bursts have their own supply path. The current limits differ between HOST, one EEG board and the stack. Label leads and check polarity. Never exchange leads or apply 8.5 V to the module |
| Use the printed USB guard and L6 key | The geometry in [HARNESS](../hardware-a0.8/harness/HARNESS.md) and `check_carrier_a08.py` relies on 0.6 mm play. Verify exclusion in both directions on the unpowered assembly. A post or hand-shaped substitute cannot establish this |
| 250 samples per second, gain 12, SPI at 1 MHz in mode 1 | Enough for EEG, and the clock line has a safe reserve. No faster speed is released |

## The circuit, RC3 and RC3.1

| Decision | Reason and limit |
| --- | --- |
| A supply switch on each board: `U23` `TPS25921A` with `C119` = 47 nF and two resistors of 3.3 ohm | After a short interruption of the supply the regulators can overshoot and destroy the ADC. Two properties of the real chip are not guaranteed, so Test A4 must pass before `U1` is soldered |
| `R166` = 2.4 Mohm across `C119` | Without it the models still find dangerous cases |
| `C120` = 4.7 nF C0G across `R157` (RC3.1) | Without `C120`, if the supply came back before `C119` had discharged, `U23` could start again too early: 133 of 288 hard cases failed in the model, 0 with `C120` (`VERIFICATION.md`) |
| No other values for `C119`, `C120` and `R166` without a new calculation. A failed Test A4 stops the board | Nobody has checked other values with their tolerances |
| `U24` with an RC filter cleans the SPI clock on each board. Texas Instruments only | The clock edge in the stack stepped back in the pre-`U24` design model (`VERIFICATION.md` records the remaining step-back at 0.57 V with `U24`). Other makers do not guarantee the switching levels |
| BIAS with `R20` = 220 kohm and `C10` = 100 pF | The older values left too little stability. The price is lower 50 Hz suppression from the smaller feedback impedance. Test G decides |
| Samtec `SSQ` sockets, holes of 1.10 mm, spacers of 12 mm | They may be soldered by hand. The older `ESQ` sockets are made for wave soldering |
| `J17`, `R58`, `R72`, `R98` and `R113` stay empty on every board | `J17` has the same connector as the supply. `R113` could imitate an expansion |
| Vias covered with solder mask ("tented"), never open | An open via beside a pad can make a bridge during hand soldering |
| The warning "BENCH ONLY / NO BODY CONNECTION" is not printed on the board any more | Wish of the owner. **The rule stays:** no person and no animal until the complete system has passed a safety review |

## Building and testing

| Decision | Reason and limit |
| --- | --- |
| Assemble the supply first. Fit `U1` only after the same board's full Test A, Test B for the base and a [written startup review](ADC_STARTUP.md) | Wrong rail behavior could damage the ADC. R86 raises CS with DVDD even with the driver disabled. The device sequencing question remains open |
| Retain the 10 mm foot `971100324` for both [spacer variants](../hardware-a0.8/VERIFICATION.md) | The longer alternative foot has insufficient verified thread reserve. A positive nominal clearance cannot qualify seating or engagement |
| Keep signal review outside the recorder and firmware | A [read-only report](FIRST_BUILD.md#print-a-private-report) preserves verdicts and separates synthetic, incomplete and recorded data. New summaries cannot change the capture or release a hardware gate |
| Record build identity, measured values and reviewer decisions separately | The [validation dashboard](VALIDATION.md) retains pending items. A matched binary or replay cannot establish the fixture, safety or fitness of a physical board |
| Use the recorder’s Test G calculation for two-run comparisons | The short epoch preview uses different windows. Replaying the originals and reusing the 60 s method keeps the reconnect comparison reproducible. It has no new acceptance limit |
| First the finished base, then the expansion | A fault in the design is then found on one board and not on two |
| Dummy signals only | The boards have no isolation |
| Recheck both outputs each visit and after changes | The supply manual and all three resistance checks are required. A separate 330 ohm load tests polarity and voltage. At 8.5 V it draws about 26 mA, far below even the single-board limit. Verify the limit as specified by the supply maker |
| Preserve the original interface file with the fabrication record | The [archived input](../hardware-a0.8/validation/release-sources/interface-a08.json) identifies the released files. The [active instructions](../hardware-a0.8/interface-a08.json) correct the HOST voltage and printed guard. A [comparison](../hardware-a0.8/tools/interface_record_a08.py) checks that only these two instructions changed |
| Save evidence before a retest | Both boards require their own A4 measurements and calibrated scope proof. Corrected peak plus remaining error must stay at or below +0.25 V in the reverse-voltage tests. An unknown error leaves the result open |
| Publish A0.8 RC3.1 hardware files and the build guide directly on `main` (2026-12-26) | Keeps the active PCB design, firmware, recorder and build guide in one place on `main`, while keeping prominent notices that no board has been built or measured yet (anyone building early is a tester) |

## Firmware and PC program

| Decision | Reason and limit |
| --- | --- |
| A0.8 firmware for the ESP32-S3-Zero with ESP-IDF 5.5.7 and protocol 4 (2026-12-24) | One sample needs one exact edge of each chip, stamped by hardware. Anything else ends the recording, and nothing is repeated or guessed. The core has no ESP code, so the same code runs in the tests against a separate model of the board. 250 samples per second is the only rate. All decisions with their reasons: [firmware](../firmware/neuronic_s3/docs/DECISIONS.md), [specification](../firmware/neuronic_s3/docs/SPEC.md) |
| The PC program writes the raw bytes first and decodes them after that | A mistake in the decoder can be repaired later, a lost byte cannot |
| Match the recorder's frozen plan to the [active bench plan](../hardware-a0.8/BENCH.md) | The tests bind both files and the report to the same revision. Failures, missing prerequisites and unconfirmed shutdowns stop a batch |
| Check each status word independently of the firmware | A low power-good bit, wrong slot or prefix, or near-rail signal can invalidate an otherwise complete stream. Preserve the raw codes, status, marker and loss counts |
| Require a successful reference for G2, G3 and G10 | Compare against the exact G1 attempt, board IDs, visit, settings, firmware and bench plan. A retest invalidates old comparisons. Simulation stays separate from measurements |
| Evaluate on entire held-out sessions | A random window split can leak session effects. Report false commands and abstention as well as forced-choice accuracy, and distinguish pre-cue windows from continuous idle |

## This repository

| Decision | Reason and limit |
| --- | --- |
| Old documents stay where they are (2026-12-24) | Check scripts of the old boards name their paths and checksums. The [index](README.md) sorts them |
| One set of instructions for all AI assistants, in [AGENTS.md](../AGENTS.md) | They work from the same decisions and sources |

# Decisions before A0.8

History. Where these rows and the ones above differ, the ones above are right.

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
| Explore A0.7: stackable boards, one ADS1299-6 each, sharing REF and BIAS through built-in connectors (2026-12-07) | Kamen's direction: start with one six-channel board and add identical boards when more channels are needed. The detailed choices in the [architecture proposal](A0_7_STACK_ARCHITECTURE.md) are proposals until its independent reviews are dispositioned. They are the base on top, ESQ -13 connectors, a buffered REF (OPA376) so that matching does not depend on stack height, base-only bias, shared DVDD and per-module AVDD, a stack-wide power-good line (`STACK_PG`, every module plus DVDD and VBAT supervisors) that gates the clock, J11 pin 14 as CS3 and MF-MSMF020-2. A0.6 stays a finished, reviewed alternative. Design-run delegation goes to GitHub Copilot subagents first (Kamen, 2026-12-07). [Implementation prompt](A0_7_STACK_PROMPT.md) |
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
