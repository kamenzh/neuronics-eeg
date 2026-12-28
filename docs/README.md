# Documents

**The current design is A0.8 RC3.1.** Start with the first table. The history below it records earlier revisions and decisions.

## Now

| Question | Document |
| --- | --- |
| What works, what is open? | [STATUS.md](STATUS.md) |
| How do I rehearse and document the first build? | [Validation dashboard](VALIDATION.md) · [Report template](BUILD_REPORT.md) |
| How is the instrument built, and which file is right when two disagree? | [CONTEXT.md](CONTEXT.md) |
| Why is it like this? | [DECISIONS.md](DECISIONS.md) |
| How do I open the board in KiCad, or run the programs? | [START_HERE.md](START_HERE.md) |
| How do I build one? | [Build guide](../build/README.md) and [hardware-a0.8](../hardware-a0.8/README.md) |
| What should I print and record? | [First-build checklist](FIRST_BUILD.md), [startup decision](ADC_STARTUP.md), [offline reports](FIRST_BUILD.md#print-a-private-report), [six lab cards](LAB_CARDS.pdf) and [measurement sheet](../build/record/record-sheet.pdf) |
| Can I demonstrate it without a board? | [Seven synthetic challenges](../software/README.md#find-the-fault-in-a-classroom) and [public-data baseline](../ml/README.md) |
| Which files and checks can be reproduced? | [Release and guide checks](../tools/check_rc31.py), [fault tests](../tools/test_rc31.py) and [workflow](../.github/workflows/checks.yml) |
| Firmware: how it works, its rules, its open points | [Architecture](../firmware/neuronic_s3/docs/ARCHITECTURE.md), [specification](../firmware/neuronic_s3/docs/SPEC.md), [decisions](../firmware/neuronic_s3/docs/DECISIONS.md), [open points](../firmware/neuronic_s3/docs/OPEN_POINTS.md), [only on hardware](../firmware/neuronic_s3/docs/HARDWARE_ONLY.md) |
| Language between module and PC | [Protocol 4](../firmware/neuronic_s3/PROTOCOL.md) |
| How do AI assistants work in this repository? | [T3_CODE.md](T3_CODE.md), [AGENTS.md](../AGENTS.md) |

## History

These files stay as they were written. Check scripts of the old boards compare some of them word for word. Finding numbers like IR-01 or R3-02 belong to one report only: other reports use the same numbers for other things.

| Board | What it was | Documents |
| --- | --- | --- |
| **A0.7** (December 2026) | First stackable board, one `ADS1299-6` each. **Do not build it: wrong pin map at `U18`.** A0.8 grew out of it | [Architecture](A0_7_STACK_ARCHITECTURE.md), [design brief](A0_7_STACK_PROMPT.md), [run plan](A0_7_RUN_PLAN.md), [routing](A0_7_ROUTING.md), [firmware brief](A0_7_FIRMWARE_PROMPT.md), [review brief](A0_7_PREORDER_REVIEW_PROMPT.md). Reviews: [architecture](reviews/a0.7-architecture-7317af0), [pins](reviews/a0.7-m2-pin-padmap-23f2750), [netlist](reviews/a0.7-m3-15b29f0), [layout 1](reviews/a0.7-m6-923c05c), [layout 2](reviews/a0.7-m6-7dcfbbe), [before the order](reviews/a0.7-preorder-d697a82) |
| **A0.6** (December 2026) | One large board with two `ADS1299-6`, 12 channels. Never built | [Handoff](A0_6_HANDOFF.md), [architecture](A0_6_ARCHITECTURE.md), [routing](A0_6_ROUTING.md), [bench plan](A0_6_BENCH_PLAN.md), [board review](A0_6_BOARD_REVIEW.md), [mission](A0_6_MISSION.md), [run plan](A0_6_RUN_PLAN.md). Reviews: [architecture](reviews/a0.6-architecture-a15266b), [pins](reviews/a0.6-m2-pin-padmap-2f52e2b), [board 1](reviews/a0.6-m6-ff20502), [board 2](reviews/a0.6-m6-f21fc47), [board 3](reviews/a0.6-m6-ad72048), [electrical](reviews/a0.6-m7-4290737), [copper](reviews/a0.6-r3-9e5e2a6) |
| **A0.5** (December 2026) | Eight channels with one `ADS1299`, planned for an ESP32-P4. Never built | [Protection](A0_5_PROTECTION.md), [controller and electrodes](CONTROLLER_AND_ELECTRODES.md), [parts](PROCUREMENT.md), [next steps](NEXT_STEPS.md), [bench plan](BENCH_TEST_PLAN.md), [acceptance plan](SYSTEM_ACCEPTANCE_PLAN.md), [drawing of the system](diagrams/neuronic-system-a0.5.png), [review of d7856b6](reviews/independent-d7856b6-2026-12-06/REPORT.md), [workspace](WORKSPACE.md), [example task](VIBE_CODING_PROMPT.md) |
| **A0.4** (November 2026) | Discharge of the supply rails, new headers | [Design review](A0_4_DESIGN_REVIEW.md) |
| **A0.3** (November 2026) | New buffers, reference and jack slots | [Fixes](REVIEW_FIXES_A0_3.md), [open work](REVIEW_BLOCKERS.md), [connectors](CONNECTOR_VERIFICATION_A0_3.md), [power and cables](POWER_HARNESS_A0_3.md), [review](INDEPENDENT_REVIEW_A0_3.md), [review of 577aad8](reviews/independent-577aad8-2026-11-17/REPORT.md) |
| **A0.1, A0.2** (November 2026) | First schematic and first layout | [First review](SCHEMATIC_REVIEW_A0_1.md), [decisions](DESIGN_DECISIONS.md), [handoff](REVIEW_HANDOFF_A0_2.md), [review](INDEPENDENT_REVIEW_A0_2.md), [protection and power](PROTECTION_POWER_REVIEW_A0_2.md) |
| Before that | The project was called CortexLink | [Old README](archive/initial-README.md) |
