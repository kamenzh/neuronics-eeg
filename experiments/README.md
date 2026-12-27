# Experiments

## Available now

- Run the [software demonstration](../software/README.md) with its invented data. Predict what a lost packet, incorrect slot or low power-good bit should look like, then compare the affected indices to the decoded report. A good synthetic run checks the software path only.
- Reproduce the [public EEG benchmark](../ml/README.md) on separate days. Record per-session errors, decision coverage and the duration used for the false-command denominator. The pre-cue screen leaves continuous idle behavior unknown.

## Hardware evidence still needed

1. Use the [assembly guide](../build/README.md) and [bench plan](../hardware-a0.8/BENCH.md) in order on the identified board. Record each hold and repeat. Keep electrodes off people and animals. The six-channel base is the first milestone.
2. After the applicable checks, compare a characterized bench source with the recovered codes. Keep the independent instrument trace, source, connection diagram, gain, input range, measurement uncertainty and settings. Compare timing and amplitude, count all losses and repeat after reconnecting on another day. Keep a separate shorted-input noise result. Use [the blank results record](../docs/FIRST_BUILD.md).
3. Repeat the required checks for the stack when both boards are available. Never join epochs or interpolate a gap into a successful test. Compare real and simulated examples with their origins visible.

## Later research

Any human acquisition requires independent whole-system safety review, qualification and a separate approved protocol. Only then consider repeatable eyes-open/closed alpha, a defined task and a separate idle evaluation before any live control. A channel count does not fix a montage. Record placement, reference, timing, protocol, hardware and firmware before collecting labels. Keep whole trials and sessions together and protect [private data](../data/README.md).
