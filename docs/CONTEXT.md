# How the instrument is built

Neuronic is an EEG amplifier for hand soldering, made as a school project in Bulgaria by [kamenzh](https://github.com/kamenzh). It should be cheap, work at the first try, and record so honestly that later experiments with brain-computer interfaces can trust the data. This page describes A0.8 RC3.1. [Status](STATUS.md) · [Decisions](DECISIONS.md)

## The parts

**Two boards from one drawing.** The same four-layer board, 94 x 100 mm, is fitted in two ways. The **base** lies on top, makes the clock, buffers the signals to the module and drives BIAS. The **expansion** lies below it. Two sockets, `J18` and `J19`, join them. Each board has its own `ADS1299-6` with six channels, its own 5 V and 3.3 V, and its own watchers for them. The base also works alone.

**Electrode side.** Six inputs on each board, one REF and one BIAS on the base. All channels are measured against REF, which goes through a buffer to both boards. Each recording input and REF has two resistors of 100 kohm, filtering capacitance (two parallel capacitors on REF) and a double diode. Two 499 kohm resistors limit fault current in BIAS. **There is no galvanic isolation.**

**Clock and samples.** One oscillator of 2.048 MHz on the base runs both chips. Both work at 250 samples per second. SPI runs at 1 MHz, mode 1. The module stamps the edge of each chip with hardware. A sample counts only if it has exactly one edge of each chip at the right time.

**Module.** A Waveshare ESP32-S3-Zero sits on a carrier made from perfboard. A ribbon cable of 14 wires goes from `JH1` to `J11` of the base, one more wire carries `RUN_OK`. The line `RUN_OK` is high only while `IF_EN` is high and all supplies of the fitted boards are good. When it falls, the firmware switches all its outputs off at once, by interrupt.

**Two supplies.** The EEG boards get 8.0 to 9.0 V at `J12`. The HOST lead takes 8.5 V at a 500 mA limit to the carrier. Its regulator `UH1` makes 5 V at socket L1 relative to L2. Never apply 8.5 V to the module. The separate supply reduces loading by radio bursts. Grounds meet through the ribbon cable. Both outputs must float. See the [power and harness instructions](../hardware-a0.8/harness/HARNESS.md).

**USB.** Remove the module from the carrier before USB can mate. The printed guard must block a cable in the docked module and a connected plug must block docking. Both tests remain pending on the real assembly.

**PC.** The module makes its own Wi-Fi. The [PC program](../software/README.md) stores the raw bytes first and decodes them after that. It keeps protocol-4 sample counts, gaps, configuration, per-board status and near-rail flags. Transport completeness and signal quality have separate verdicts. The [offline demonstration](../software/README.md#find-the-fault-in-a-classroom) illustrates the difference. A dashboard, replay and verified TSV tables let a reviewer trace a flagged interval back to raw input.

## Which file is right

Use the source for the specific question. Stop and reconcile any discrepancy before relying on a limit or connection.

| Question | Source |
| --- | --- |
| Which copper, pads and connections exist? | The [saved board](../hardware-a0.8/kicad/neuronic_a08.kicad_pcb) and the netlist that KiCad exports from the schematic |
| Which part belongs where? | [design-a08.json](../hardware-a0.8/design-a08.json) and [parts-a08.json](../hardware-a0.8/parts-a08.json). The part lists are made from them |
| Which pin of the module does what? | [interface-a08.json](../hardware-a0.8/interface-a08.json) and the [wiring table](../hardware-a0.8/harness/wiring_table.csv) |
| Which supports and thread limits apply? | [Active model](../hardware-a0.8/mechanics-a08.json) and [both configurations](../hardware-a0.8/VERIFICATION.md). Original release inputs remain in [release-sources](../hardware-a0.8/validation/release-sources/) |
| How are hardware and software tied to a visit? | [Build identity and private register](VALIDATION.md) bind the release to a commit, hardware archives and firmware files. The [first-build report](BUILD_REPORT.md) records physical findings and retests |
| Where is the open CS startup question? | [ADC review](ADC_STARTUP.md) before either U1 bag is opened |
| How can I print results? | [Offline report](FIRST_BUILD.md#print-a-private-report) for a single recording epoch or bench record. The original measurements remain authoritative |
| In which order do I solder? | [ASSEMBLY.md](../hardware-a0.8/ASSEMBLY.md) |
| Which reading is good? | [BENCH.md](../hardware-a0.8/BENCH.md). The PC program uses a [copy](../software/tests/contract/BENCH.md) and tests its limits against it |
| How must the firmware behave? | [SPEC.md](../firmware/neuronic_s3/docs/SPEC.md) and [PROTOCOL.md](../firmware/neuronic_s3/PROTOCOL.md) |
| How does a board really behave? | Measured values of that board. There are none yet |

## What comes after the board

First collect a traceable six-channel dummy recording, repeat a noise measurement and show a detected fault. Repeat on the twelve-channel stack once its separate prerequisites pass. Keep the [first-build evidence](FIRST_BUILD.md) with the board and use the [six lab cards](LAB_CARDS.pdf) to identify each visit, fixture and capture.

The [public-data baseline](../ml/README.md) uses held-out sessions to test the evaluation procedure. It cannot characterize this amplifier. The current hardware is restricted to dummy sources. Any future human research requires a separate qualified whole-system safety review and actual fault and leakage measurements. [Experiment sequence](../experiments/README.md)

Keep recordings, credentials and identifying records outside Git. [Rule](../data/README.md)

## How this repository was made

Programs and reviews were made with several AI assistants. Commits and reports name them. Important findings were checked by a second assistant, by a program or in the data sheet. Mistakes that were found are in the reports, for example `U18` in A0.7 and the missing capacitor `C120` in RC3.

[This page before A0.8](https://github.com/kamenzh/neuronics-eeg/blob/6bd3bac/docs/CONTEXT.md) · [All old documents](README.md#history)
