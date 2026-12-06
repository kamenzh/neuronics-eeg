# Current status and handoff

Updated 2026-12-06. Neuronic has a routed A0.5 EEG PCB, candidate parts and fabrication files. Assembly, working acquisition and person-connected qualification are pending. The selected host is the **Waveshare ESP32-P4-WIFI6-DB**. The first engineering task for the new host is to resolve its protected power input and nine J11 signals. The immediate purchasing questions are one traceable ADS1299 and ten affordable, mechanically compatible jacks.

## Evidence at this handoff

| Evidence | What it establishes |
| --- | --- |
| Repository-verified | At documentation baseline `207644c6861b81567ae1ba0854afe0e5a8d1773a`, the six Git-stored KiCad source files and two on-disk ZIPs match the SHA-256 values in the [A0.5 manifest](../hardware/fabrication/A0.5/manifest.json). Hardware baseline is `77c3dc5cde632337d13722d3eafaf4a7848c5183`. |
| Previously run | KiCad 9.0.2 ERC and full schematic-parity DRC passed. The [validation record](../hardware/validation/STATUS.md) reports zero unconnected items, 613 netlist checks, 451 pad/footprint checks, 1,187 segments, 124 vias, two filled zones and nine passing workflow tests. These results belong to the saved EEG design and historical host contract. |
| Calculated/assumed | The positive DC rail-injection model covers 138 cases and gives at most 0.2381 V unpowered AVDD under its assumptions. The AFE load budget is 66 mA. The model omits fast transients, many faults and conductive paths through the complete instrument. [Model and limits](A0_5_PROTECTION.md) |
| Conversation-reported | The December 5 DigiKey export omitted U1 and all ten jacks. Kamen later reported C37 available, removed the spare DevKit and selected the P4. See [parts and supplier follow-up](PROCUREMENT.md) for the capacitor decisions, prices and connector alternatives. |
| Physically measured | No assembled board, lead-fit result, raw acquisition or leakage/noise measurement is recorded. The [firmware](../firmware/README.md), [recorder](../software/README.md) and [ML](../ml/README.md) directories contain specifications. Manufacturing release and person-use approval remain open. |

## Open work in dependency order

1. **Controller and harness.** Confirm the P4 revision and power entry from its schematic. Map nine free 3.3 V GPIOs to J11, reserving the C5 bus and wake/reset pins. Check disabled startup and DRDY interrupt support. Size the regulator and fuses over the pack range and radio peaks. Design the keyed cable, strain relief and USB service exclusion. [P4 integration record](CONTROLLER_AND_ELECTRODES.md)
2. **Order preparation.** Obtain a delivered ADC quote and establish lead/jack fit. Review the cart against fitted quantities, off-board items and exact substitutions. Confirm plated slots, hole tolerances, mask, stack-up and CAM with the fabricator before releasing a board order. [Parts handoff](PROCUREMENT.md) · [Shop notes](../hardware/fabrication/A0.5/Shop-notes.txt)
3. **Acquisition.** Pin the P4 build environment and compatible C5 firmware. Implement raw acquisition, startup/readback, test/short modes, counters and loss reporting. Build the PC recorder. [Firmware contract](../firmware/README.md)
4. **Qualification.** On an electrode-disconnected fixture, measure rail sequencing/brownout, reference startup, all-channel gain, noise, CMRR, bias stability and radio timing. Archive raw evidence with revision and test conditions. The ten-minute integrity run and noise/CMRR targets are planned tests. Qualified complete-system review and physical fault/leakage evidence precede any person connection. [Bench plan](BENCH_TEST_PLAN.md) · [Acceptance plan](SYSTEM_ACCEPTANCE_PLAN.md)

The [earlier detailed status](https://github.com/kamenzh/neuronics-eeg/blob/207644c6861b81567ae1ba0854afe0e5a8d1773a/docs/STATUS.md) preserves the revision comparisons and original migration scope.
