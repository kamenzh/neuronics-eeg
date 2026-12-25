# How the instrument is built

Neuronic is an EEG amplifier for hand soldering, made as a school project in Bulgaria by [kamenzh](https://github.com/kamenzh). It should be cheap, work at the first try, and record so honestly that later experiments with brain-computer interfaces can trust the data. This page describes A0.8 RC3.1. [Status](STATUS.md) · [Decisions](DECISIONS.md)

## The parts

**Two boards from one drawing.** The same four-layer board, 94 x 100 mm, is fitted in two ways. The **base** lies on top, makes the clock, buffers the signals to the module and drives BIAS. The **expansion** lies below it. Two sockets, `J18` and `J19`, join them. Each board has its own `ADS1299-6` with six channels, its own 5 V and 3.3 V, and its own watchers for them. The base also works alone.

**Electrode side.** Six inputs on each board, one REF and one BIAS on the base. All channels are measured against REF, which goes through a buffer to both boards. Each recording input and REF has two resistors of 100 kohm, filtering capacitance (two parallel capacitors on REF) and a double diode; BIAS is protected by two 499 kohm resistors. They limit currents of a fault. **They are no isolation.**

**Clock and samples.** One oscillator of 2.048 MHz on the base runs both chips. Both work at 250 samples per second. SPI runs at 1 MHz, mode 1. The module stamps the edge of each chip with hardware. A sample counts only if it has exactly one edge of each chip at the right time.

**Module.** A Waveshare ESP32-S3-Zero sits on a carrier made from perfboard. A ribbon cable of 14 wires goes from `JH1` to `J11` of the base, one more wire carries `RUN_OK`. The line `RUN_OK` is high only while `IF_EN` is high and all supplies of the fitted boards are good. When it falls, the firmware switches all its outputs off at once, by interrupt.

**Two supplies.** The EEG boards get 8.0 to 9.0 V at `J12`. The module gets its own 8.5 V, and a regulator on the carrier makes 5 V from it. So the bursts of the radio do not load the analog supply. Grounds are joined through the ribbon cable. Both supplies must float.

**USB.** The module has USB only outside of the carrier. A printed guard blocks the plug while it is docked.

**PC.** The module makes its own Wi-Fi. The [PC program](../software/README.md) stores the raw bytes first and decodes them after that. It has a live view, a simulator and guided bench tests with limits.

## Which file is right

When two files disagree, the first one of this list wins:

| Question | Source |
| --- | --- |
| Which copper, pads and connections exist? | The [saved board](https://github.com/kamenzh/neuronics-eeg/blob/docs/build-yours/hardware-a0.8/kicad/neuronic_a08.kicad_pcb) and the netlist that KiCad exports from the schematic |
| Which part belongs where? | [design-a08.json](https://github.com/kamenzh/neuronics-eeg/blob/docs/build-yours/hardware-a0.8/design-a08.json) and [parts-a08.json](https://github.com/kamenzh/neuronics-eeg/blob/docs/build-yours/hardware-a0.8/parts-a08.json). The part lists are made from them |
| Which pin of the module does what? | [interface-a08.json](https://github.com/kamenzh/neuronics-eeg/blob/docs/build-yours/hardware-a0.8/interface-a08.json) and the [wiring table](https://github.com/kamenzh/neuronics-eeg/blob/docs/build-yours/hardware-a0.8/harness/wiring_table.csv) |
| In which order do I solder? | [ASSEMBLY.md](https://github.com/kamenzh/neuronics-eeg/blob/docs/build-yours/hardware-a0.8/ASSEMBLY.md) |
| Which reading is good? | [BENCH.md](https://github.com/kamenzh/neuronics-eeg/blob/docs/build-yours/hardware-a0.8/BENCH.md). The PC program uses a [copy](../software/tests/contract/BENCH.md) and tests its limits against it |
| How must the firmware behave? | [SPEC.md](../firmware/neuronic_s3/docs/SPEC.md) and [PROTOCOL.md](../firmware/neuronic_s3/PROTOCOL.md) |
| How does a board really behave? | Measured values of that board. There are none yet |

The A0.8 files are on the branch `docs/build-yours` until the first board has passed its tests.

## What comes after the board

The first aim is a clean recording of the alpha rhythm with eyes open and closed. After that simple tasks: flickering light (SSVEP), imagined movement, P300. No electrode positions and no classifier are fixed. [Experiments](../experiments/README.md) · [Evaluation](../ml/README.md)

Recordings of persons are private and never go into Git. [Rule](../data/README.md)

## How this repository was made

Programs and reviews were made with several AI assistants. Commits and reports name them. Important findings were checked by a second assistant, by a program or in the data sheet. Mistakes that were found are in the reports, for example `U18` in A0.7 and the missing capacitor `C120` in RC3.

[This page before A0.8](https://github.com/kamenzh/neuronics-eeg/blob/6bd3bac/docs/CONTEXT.md) · [All old documents](README.md#history)
