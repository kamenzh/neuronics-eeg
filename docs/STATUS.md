# Status

Updated 2026-12-25. **The current design is A0.8, revision RC3.1: two stacked boards, 12 channels, an ESP32-S3-Zero. No board of it has been built and tested yet.** The first one is being built in January 2027. [How it is built](CONTEXT.md) · [Why](DECISIONS.md)

Words used here: **checked** means by a program or a reviewer, on files. **Calculated** means from data sheets, with stated assumptions. **Measured** means on a real board. Nothing is measured yet.

## What exists

| Part | State | Evidence |
| --- | --- | --- |
| Board A0.8 RC3.1 | Checked: electrical and design rules without errors, netlist, pads, routing, factory files read back by a second program. Calculated: supply protection in the worst case | [Verification](https://github.com/kamenzh/neuronics-eeg/blob/docs/build-yours/hardware-a0.8/VERIFICATION.md) on the branch `docs/build-yours` |
| Carrier for the module, cables, USB guard | Checked as drawings, with the wiring compared to the schematic. Never built | [Harness](https://github.com/kamenzh/neuronics-eeg/blob/docs/build-yours/hardware-a0.8/harness/HARNESS.md) |
| Firmware | Checked: unit tests, faults at any moment against a separate model of the board, 24 simulated hours and 350 planted mistakes (local nightly set), random commands, three sessions in the chip emulator | [Firmware](../firmware/neuronic_s3/README.md), [open points](../firmware/neuronic_s3/docs/OPEN_POINTS.md) |
| PC program | Checked against a simulated device and against the limits of the bench plan | [PC program](../software/README.md) |
| Build guide | Written and compared with the design files. No person has built a board with it | [Guide](https://github.com/kamenzh/neuronics-eeg/tree/docs/build-yours/build) |
| Classifier, experiments | Plans only | [Experiments](../experiments/README.md), [evaluation](../ml/README.md) |

GitHub repeats the fast set of the firmware and PC program tests on every pull request (unit tests, fault tests, emulator sessions, 2 simulated hours, 200k random steps, and 35 sampled planted mistakes); the full 24-hour and 350-mutant nightly set runs locally.

## What is open

| Point | What closes it |
| --- | --- |
| **F-01** A short interruption of the supply must never push the 5 V rail above its limit. Calculated only | Bench Test A4 on each board, before its `ADS1299-6` is soldered |
| **V-08** Long sockets between the boards: fit and hand soldering | Dry fit without force, then the tests of the stack |
| **V-09** The USB guard must block a cable while the module is docked | The real printed part |
| **V-10** Height of the stack | Measured gap on the real stack |
| Pins, SPI, time stamps, Wi-Fi under load | The real module and board, [list](../firmware/neuronic_s3/docs/HARDWARE_ONLY.md) |
| Noise, hum, leakage, the BIAS circuit | Bench Test G with a dummy source |
| Batteries instead of a bench supply | A decision of its own, later |
| **Electrodes on a person** | Not allowed. It needs a safety review of the complete system by a qualified person, and measurements of faults and leakage |

## Next steps, in this order

1. Solder the supply part of both boards, then Test A. No `ADS1299-6` before Test A4 has passed.
2. Finish the base alone: Tests B, C and G.
3. Finish the expansion: Test D. Then the stack: Tests E, F and G.
4. Write the measured values into this file, correct the guide, and merge `docs/build-yours`.
5. Decide about batteries, housing and the safety review.

The tests are in the [bench plan](https://github.com/kamenzh/neuronics-eeg/blob/docs/build-yours/hardware-a0.8/BENCH.md).

## Older boards

A0.5, A0.6 and A0.7 were never built and must not be built. A0.7 and the first A0.8 have a wrong pin map at `U18`. [All old documents](README.md#history) · [Status page before this one](https://github.com/kamenzh/neuronics-eeg/blob/6bd3bac/docs/STATUS.md)
