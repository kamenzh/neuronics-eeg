# ADC startup review before fitting U1

**Open on both boards.** This project asks for a written circuit review before opening each ADC bag. Tests without the ADC can proceed under the [bench plan](../hardware-a0.8/BENCH.md). A successful simulation, register read or Test A does not resolve a component operating requirement. Do not fit U1 on the strength of this note.

## Why this matters

[TI ADS1299-x, revision C, section 11.1 and Figure 76](https://www.ti.com/lit/ds/symlink/ads1299.pdf#page=70) requires low digital and analog inputs through supply stabilization. The external master clock follows stable rails. The initialization reset must wait for **both** the specified tPOR and VCAP1 above 1.1 V. Use Table 30 and the actual clock and capacitor conditions. A delay measured only from controller boot cannot establish those conditions.

In the [RC3.1 schematic](../hardware-a0.8/kicad/neuronic_a08.kicad_sch), R86 (2.7 kΩ) connects ADC_CS_N to DVDD_3V3. That node reaches U1 pin 39 and U15 pin 1. U14 drives through R150. Check the [pin assertions](../hardware-a0.8/tools/check_a08_netlist.py). The passive pull-up tends to take CS high with DVDD even with the controller disconnected. High CS also keeps the active-low DOUT buffer enable inactive. Firmware cannot guarantee low CS while its driver is disabled. Neither removing R86 nor driving the line low is an approved remedy.

## Circuit review before delivery

The [TI evaluation schematic, Figure 58](https://www.ti.com/lit/ug/slau443b/slau443b.pdf#page=50) and [fitted BOM](https://www.ti.com/lit/ug/slau443b/slau443b.pdf#page=57) show R75, 10 kΩ from DVDD to pin 39 on the eight-channel ADS1299. The [controller connection](https://www.ti.com/lit/ug/slau443b/slau443b.pdf#page=53) leaves the actual level during startup unknown. This guide predates the 2017 data sheet. It supports the choice of a pull-up while leaving the exact operating conditions open. Substituting 10 kΩ would still bias CS high.

The [SN74AUP1G125 data sheet](https://www.ti.com/lit/ds/symlink/sn74aup1g125.pdf#page=1) calls for pulling the output enable up to keep the driver high impedance during supply transitions. Pulling this shared CS and enable node low requests output drive on both boards. If low CS proves necessary, review separate output-enable control before considering any rework.

The following paths are from the [saved PCB](../hardware-a0.8/kicad/neuronic_a08.kicad_pcb) and [base](../hardware-a0.8/bom/bom-a08-slot1-base.csv) and [expansion](../hardware-a0.8/bom/bom-a08-slot2.csv) fit lists. They describe intended connections. Actual waveforms remain unknown.

| U1 pins | Circuit and review point |
| --- | --- |
| 39 | R86 to local DVDD, U14.13 through R150 (73.2 Ω), U15.1 on the same node. U15.4 feeds shared MISO through R54. Examine disabled and enabled U14 states and interrupted power. |
| 45, 46 | R39 and R40 pull down through 10 kΩ. R83 on the base or R84 on the expansion pulls one pin up through 1 kΩ. Ideal divider output is 10/11 of DVDD, or 3.0 V at 3.3 V. Include this input in the decision. |
| 34–38, 40, 42 | R118–R123 and R37 provide 36 kΩ pull-downs on DIN, PWDN, RESET, CLK, START, SCLK and GPIO1. Check when U14 becomes active via U16 and MODULE_OK. |
| 41, 44, 52 | DAISY_IN grounded. GPIO2 follows PG_LOCAL through R85 with R87 pulling the supervisor net up. Check the supervisor transition before assuming low levels. CLKSEL has R36 to ground and R72 omitted. |
| 1–4, 5–16 | The [pin table on page 6](https://www.ti.com/lit/ds/symlink/ads1299.pdf#page=6) explicitly directs unused analog inputs to AVDD. Pins 1–4 follow that rule. Include the six input networks, dummy fixture and switched REF path through U17, R97 and C90 in the ramp review. |
| 17, 18, 60–62 | SRB1, SRB2 and BIASREF have no external connections. BIASIN is grounded. R20 and C10 close the base BIAS feedback loop and are omitted on the expansion. Review these paths with BIAS disabled. |

## Timing to check

1. **Rising supplies.** Check AVDD and DVDD, local power-good, buffer enables and external clock order for cold start, short interruption and powered host. A pull-down describes the passive bias only. It cannot certify behavior below the parts’ operating voltages.
2. **Valid clock.** Table 30 requires 262,144 clock periods. At a nominal 2.048 MHz this is 128 ms, counted from a valid clock. VCAP1 must also exceed 1.1 V before the initialization reset.
3. **Firmware sequence.** The [state machine](../firmware/neuronic_s3/components/neuronic_core/src/core.c) and [limits](../firmware/neuronic_s3/components/neuronic_core/include/neu_limits.h) require RUN_OK stable for 35 ms, release PWDN and RESET, wait 10 s, pulse RESET low for 20 µs and wait 100 µs before identification. The last two delays exceed the bench minima. The timer cannot measure VCAP1. Keep the C3 voltage check at C24 pad 1.

## Scope of the written review

For the unipolar 5 V analog and 3.3 V digital supplies, the decision must address both the local CS pull-up and the board-ID divider during rail stabilization. Document whether the controller must override a passive pull-up, which rail order and ramp conditions apply, and when the clock and reset may change. Include recovery from a short interruption with the host still powered. If low CS is required, the review must also address how to keep the shared output disabled.

Record the source, date and conditions of the interpretation. No manufacturer exception is assumed.

## Evidence and decision

1. Identify PCB revision, board ID, fitted options, supply, temperature and reviewer. Review **all** ADC input paths including straps and analog bias paths, both controller states, base alone and both stack positions. Check for back-power paths with either side unpowered.
2. Collect the existing same-board A records including A4 and, on the base, B results with U1 absent. Distinguish those traces from loaded behavior. Use the existing approved capture points, probe loading limits and shutdown sequence. Never attach an ordinary probe to a restricted clock or bus node. Do not repeat A or B with U1 fitted.
3. Attach a timing diagram for supply validity, CS, driver enables, master clock, reset, VCAP1 and first command. Separate measured events, modeled bounds and unknowns. A missing ADC cannot establish the VCAP1 trajectory. Identify any evidence that would require a separately reviewed, instrumented dummy-load experiment.
4. Record the exact configuration covered, reviewer, evidence references, limitations and decision. If unresolved or incompatible, keep the bag sealed. If a hardware change is required, review it separately before touching the board. If accepted, all existing same-board gates still apply. Record the scope of any remaining powered checks and the conditions for stopping.

Use [first-build records](FIRST_BUILD.md) for all visits. No human or animal connections. The carrier, power, leakage and fault checks remain open.
