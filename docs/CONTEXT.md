# Project context

Neuronic is an eight-channel, battery-powered wireless EEG project for TUES/VMKS. Kamen plans to buy a bare board, hand solder it, record on a PC, then use repeatable experiments for BCI. Cost and delivered availability in Bulgaria matter. A0.5 records the original eight-channel instrument. The next build is an A0.7 six-channel base and a six-channel expansion. [Status and next work](STATUS.md) · [Decision history](DECISIONS.md)

## Signal and power paths

Eight recording contacts and one shared REF feed protected inputs on a single TI ADS1299. All eight negative inputs join `REF_FILTERED`. REF is the measurement reference. BIAS, the tenth contact, is a driven output. The ADC supplies the gain and simultaneous conversion. The external controller receives digital frames.

**Planned acquisition:** ADS1299 → buffered 3.3 V SPI → Waveshare ESP32-P4-WIFI6-DB → onboard ESP32-C5 Wi-Fi → raw PC recorder. Initial settings are gain 12 and 250 samples/s/channel. Each frame has three status bytes and eight signed 24-bit samples, totaling 6,750 bytes/s before metadata. Milestone-1 drafts of the device firmware (`firmware/neuronic_p4`, ESP-IDF 5.5.6) and the PC recorder (`software/neuronic_recorder`) share the CRC-framed [protocol v1](../firmware/PROTOCOL.md). Neither has run on hardware. [Firmware register and timing contract](../firmware/README.md) · [Recorder](../software/README.md)

**Power:** Six AA alkaline cells provide a nominal 9 V. J12 pin 1 is positive and pin 2 is the return. PCB regulators U2 and U3 supply 5 V analog and 3.3 V digital. The controller needs its own protected branch to avoid loading the analog supply with radio bursts. Its input voltage, regulator, fuses and cable remain open. The 7.2–10.2 V pack range is an engineering assumption for the AFE calculations. [Controller and power interfaces](CONTROLLER_AND_ELECTRODES.md)

**Overview diagram:** The [whole-system diagram](diagrams/neuronic-system-a0.5.png) ([SVG](diagrams/neuronic-system-a0.5.svg)) labels the A0.5 parts and nets, the J11 pinout, the proposed P4 GPIOs, the protocol and the safety limits. `tools/render_system_diagram.py` draws it from values copied by hand from the netlist and firmware. The [netlist](../hardware/validation/neuronic.net.xml) and the [KiCad sheet exports](../hardware/validation/schematics/) remain authoritative.

## Where the engineering evidence lives

| Question | Authoritative source |
| --- | --- |
| What copper, pads and connections exist? | [KiCad project](../hardware/kicad/neuronic.kicad_pro), [saved PCB](../hardware/kicad/neuronic.kicad_pcb), and revision-matched [exported netlist](../hardware/validation/neuronic.net.xml). Use KiCad 9 with the bundled libraries. |
| Which components were designed in? | [Editable catalog](../hardware/parts.json), [component and net record](../hardware/design.json), [per-reference BOM](../hardware/bom/bom-review.csv). The [cart handoff](PROCUREMENT.md) records purchasing candidates separately. |
| Which side of the connector is settled? | The [A0.5 interface JSON](../hardware/interface.json) records EEG-side nets and the old Nano host. Use the [P4 record](CONTROLLER_AND_ELECTRODES.md) for the selected controller. |
| What has been checked and at what revision? | [Recorded validation](../hardware/validation/STATUS.md), [electrical assumptions](A0_5_PROTECTION.md), [fabrication manifest](../hardware/fabrication/A0.5/manifest.json) and [hardware commands](../hardware/README.md). |
| What is the twelve-channel A0.6 candidate? | `hardware-a0.6/` (KiCad 10, its own netlist, BOM, checks and fabrication package) with [handoff](A0_6_HANDOFF.md), [architecture](A0_6_ARCHITECTURE.md), [routing](A0_6_ROUTING.md), [bench plan](A0_6_BENCH_PLAN.md) and [board review](A0_6_BOARD_REVIEW.md). `hardware-a0.6/tools/handroute_a06.py` is the only supported way to edit its copper. |
| What is the current stackable A0.7 candidate? | [Pre-fab handoff](A0_7_PREFAB_HANDOFF.md), [architecture](A0_7_STACK_ARCHITECTURE.md) and [saved KiCad board](../hardware-a0.7/kicad/neuronic_a07.kicad_pcb). Every module has local analog and digital rails, one ADS1299-6 and protected stack buses. The build uses the owned Waveshare S3-Zero on its own protected 5 V buck branch. The layout and local review gates pass. Actual fit and production files still need approval. [Review pack manifest](../hardware-a0.7/fabrication/A0.7/manifest.json) |
| What counts as a working system? | [Acceptance plan](SYSTEM_ACCEPTANCE_PLAN.md), [bench test plan](BENCH_TEST_PLAN.md), [recorder](../software/README.md) and [measurement archive requirements](../hardware/validation/measurements/README.md). |
| What changes in A0.8? | [A0.8](../hardware-a0.8/README.md) forks the saved A0.7 into a base plus one expansion. It uses one PCB artwork, fewer base supervisor and slot-selection parts, and both ADCs' DRDY signals. The current files are **RC1** (PCB `1c4f9fe6…`): corrected U18, a dual TLV9022 for fast AVDD/DVDD detection, LVC1G97/AUP1G125 gates and a U22 clock buffer. [Architecture and RC1 changes](A0_8_ARCHITECTURE.md) · [Verification](../hardware-a0.8/VERIFICATION.md) · [Sign-off](reviews/a0.8-release/SIGNOFF.md) · [Cart changes](procurement/a0.8-release/README.md) |

## Experiments and provenance

The earlier school discussion of software roles does not establish implementation credit. Attribute firmware and recorder work when commits or equivalent evidence exist. GitHub Copilot delegates drafted the milestone-1 firmware and recorder (commit `4dd38f7`), and the [code review](reviews/independent-d7856b6-2026-12-06/SUBAGENT_CODE_REVIEW.md) records the corrections. The PlatformIO/MQTT choices from Kamen's unrelated Vouch project do not set Neuronic's toolchain or transport.

The first physiological milestone after complete-system qualification is repeatable eyes-open/closed alpha with artifact checks. SSVEP, motor imagery, P300 and later robotic control were discussed. No montage, classifier or control scheme is frozen. The [experiment plan](../experiments/README.md) and [ML evaluation plan](../ml/README.md) cover trial/session separation and held-out evaluation. Training is planned on the PC.

The December 1 handover used the repository, a repository pointer and available excerpts from an earlier ChatGPT Work conversation. The December 6 update incorporates the later Codex chat, including Kamen's controller and sourcing corrections. Earlier Work history and supplier correspondence were only partially available. The [previous detailed context](https://github.com/kamenzh/neuronics-eeg/blob/207644c6861b81567ae1ba0854afe0e5a8d1773a/docs/CONTEXT.md) remains available by commit.
