# Status

Updated 28 December 2026. **A0.8 RC3.1 uses an ESP32-S3-Zero and two six-channel boards. No physical results have been recorded for this design.** The planned first build starts with the six-channel base. Use dummy sources only. [Design](CONTEXT.md) · [Decisions](DECISIONS.md) · [Evidence checklist](FIRST_BUILD.md)

[First hardware validation](VALIDATION.md) tracks base and expansion results separately. The [build report](BUILD_REPORT.md) is blank. The offline rehearsal covers six and twelve synthetic channels, a lost packet and excessive skew. No exercise counts as a physical result.

## Available evidence

| Area | Completed on files, models or existing data | Evidence |
| --- | --- | --- |
| A0.8 RC3.1 | KiCad electrical and design rules, netlist, pads, routing, BOMs and archived file checks. Supply protection is calculated | [Hardware verification](../hardware-a0.8/VERIFICATION.md) |
| Carrier and cables | The active instructions specify 8.5 V at the HOST lead, 5 V at L1 relative to L2, printed guard and L6 key. The original interface file remains with the release evidence | [Harness](../hardware-a0.8/harness/HARNESS.md), [comparison](../hardware-a0.8/tools/interface_record_a08.py) |
| Firmware | ESP-IDF 5.5.7 release, debug, emulator and pulse-source builds. The larger local suite used 1.1 million random steps and 24 simulated hours. 307 of 315 compiled code changes were detected. Eight were reviewed and 35 did not compile | [Firmware](../firmware/neuronic_s3/README.md), [fault results](../firmware/neuronic_s3/test_host/adversary/README.md#local-reference-run-27-december-2026) |
| PC program | Synthetic streams, raw replay, status and loss detection, verified TSV tables and guided tests against the [same bench plan](../software/tests/contract/BENCH.md) | [Seven challenges](../software/README.md#find-the-fault-in-a-classroom), [recorder](../software/README.md) |
| Build guide | 482 entries including troubleshooting, 438 readings and 449 worksheet rows. The printed tables and guide have no automatic interlocks | [Guide](../build/README.md), [six lab cards](LAB_CARDS.pdf), [readings](../build/record/record-sheet.pdf) |
| Analysis | Nine public training and evaluation session pairs. Many false commands in pre-cue windows and frequent abstentions on tasks. The results are unsuitable for control | [Protocol and limitations](../ml/README.md), [aggregate data](../ml/results.json) |

The [mechanical regression](../hardware-a0.8/tools/test_mech_input_a08.py) passed 45 checks. Both configurations remain on HOLD with seven evidence gaps and seven physical checks each. The [report tests](../tools/test_review_bench.py) exercise synthetic output, print summaries, fault suppression and changed input. The [paired analysis](../ml/README.md) found 53 additional correct and 54 additional wrong task commands with the exploratory model. Keep control disabled.

### Reproduce the checks

From the repository root, `python tools/check_rc31.py` checks the 51 original release inputs, PCB and archive hashes, the current supply, guard and mechanical inputs, local links, worksheet consistency and required steps. With PyMuPDF installed, add `--pdf` to compare the printed tables with the CSV and check the six cards. With pytest, run `python -m pytest -q tools/test_rc31.py` to challenge those checks with altered inputs. In the recorder environment run `python -m pytest -q tools/test_review_bench.py tools/test_compare_runs.py tools/test_first_build.py` for [offline reports](FIRST_BUILD.md#print-a-private-report), timing, replay, the register, startup paths and release checks.

The [pull request workflow](../.github/workflows/checks.yml) also runs the KiCad checks in a disposable checkout, regenerates the BOMs in memory, exercises the firmware, tests the PC program on Windows and Linux and runs the offline analysis tests. The larger local firmware run and the [public dataset experiment](../ml/README.md#reproduce-the-run) are separate. The dataset, actual recordings and bench evidence stay outside the repository.

## What is open

| Point | What closes it |
| --- | --- |
| **F-01** A short interruption of the supply must never push the 5 V rail above its limit. Calculated only | Bench Test A4 on each board, before its `ADS1299-6` is soldered |
| **ADC startup** R86 and a board-ID input can follow rising DVDD | [Written decision](ADC_STARTUP.md) for the actual circuit before opening either ADC bag |
| **V-08** Long sockets between the boards: fit and hand soldering | Practice on separate stock, dry fit without force, then verify all 36 contacts in each of five mating cycles |
| **V-09** USB exclusion | Test on unpowered parts. Docking must block USB and a plug must block docking |
| **V-10** Height of the stack | Check flatness, lift, screw bottoming and a gap of 11.46 to 12.34 mm at each connector-side position with the assumed 0.05 mm expanded uncertainty and 0.01 mm resolution. Recalculate for other instruments |
| Pins, SPI, time stamps, Wi-Fi under load | The real module and board, [list](../firmware/neuronic_s3/docs/HARDWARE_ONLY.md) |
| Noise, hum, input leakage and BIAS | Bench Test G with a dummy source. This does not address whole-system safety |
| Batteries instead of a bench supply | A decision of its own, later |
| **Electrodes on a person** | Not allowed. It needs a safety review of the complete system by a qualified person, and measurements of faults and leakage |

## Next steps, in this order

1. Arrange the [startup review](ADC_STARTUP.md) and reserve six Test A visits plus contingency. Inspect incoming boards and parts. Prepare the fixtures, then do Test A on each board after stage 1. No `ADS1299-6` before that board passes A4 and its remaining prerequisites.
2. Complete Test B on the base before fitting its ADC. Then run C and G on the base. Save the first traceable dummy recording and repeat G1 after reconnecting.
3. Finish the expansion and run Test D. Check mechanical fit before stacking. Then run Tests E, F and G.
4. Keep original results and serials in the private visit folder. Publish only reviewed, sanitized dummy-load evidence and update the guide from actual findings.
5. Decide about batteries, housing and the safety review.

The tests are in the [bench plan](../hardware-a0.8/BENCH.md).

## Older boards

A0.5, A0.6 and A0.7 were never built and must not be built. A0.7 and the first A0.8 have a wrong pin map at `U18`. [All old documents](README.md#history) · [Status page before this one](https://github.com/kamenzh/neuronics-eeg/blob/6bd3bac/docs/STATUS.md)
