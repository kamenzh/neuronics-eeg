# ADC startup review before fitting U1

**Open on both boards.** This project asks for a written circuit review before opening each ADC bag. Tests without the ADC can proceed under the [bench plan](../hardware-a0.8/BENCH.md). A successful simulation, register read or Test A does not resolve a component operating requirement. Do not fit U1 on the strength of this note.

## Why this matters

[TI ADS1299-x, revision C, section 11.1 and Figure 76](https://www.ti.com/lit/ds/symlink/ads1299.pdf#page=70) requires low digital and analog inputs through supply stabilization. The external master clock follows stable rails. The initialization reset must wait for **both** the specified tPOR and VCAP1 above 1.1 V. Use Table 30 and the actual clock and capacitor conditions. A delay measured only from controller boot cannot establish those conditions.

In the [RC3.1 schematic](../hardware-a0.8/kicad/neuronic_a08.kicad_sch), R86 (2.7 kΩ) connects ADC_CS_N to DVDD_3V3. That node reaches U1 pin 39 and U15 pin 1. U14 drives through R150. Check the [pin assertions](../hardware-a0.8/tools/check_a08_netlist.py). The passive pull-up tends to take CS high with DVDD even with the controller disconnected. High CS also keeps the active-low DOUT buffer enable inactive. Firmware cannot guarantee low CS while its driver is disabled. Neither removing R86 nor driving the line low is an approved remedy.

## Question for TI or a qualified reviewer

> For ADS1299-6PAG with unipolar 5 V analog and 3.3 V digital rails, does section 11.1 allow CS to track its own rising DVDD through 2.7 kΩ while the SPI driver is high impedance? The same node disables a shared DOUT buffer when high. Please specify any conditions on rail order, input levels, clock start, reset and recovery from interrupted power. If the pull-up conflicts with the requirement, what circuit approach keeps the shared output disabled throughout startup and shutdown while meeting it?

Include just the relevant circuit excerpt, rail sequence, driver enables and clock/reset timing for the exact revision. Ask separately about any other non-low ADC inputs found in the complete pin review. Record the source, date and conditions of any answer. No manufacturer exception is assumed.

## Evidence and decision

1. Identify PCB revision, board ID, fitted options, supply, temperature and reviewer. Review **all** ADC input paths including straps and analog bias paths, both controller states, base alone and both stack positions. Check for back-power paths with either side unpowered.
2. Collect the existing same-board A records including A4 and, on the base, B results with U1 absent. Distinguish those traces from loaded behavior. Use the existing approved capture points, probe loading limits and shutdown sequence. Never attach an ordinary probe to a restricted clock or bus node. Do not repeat A or B with U1 fitted.
3. Attach a timing diagram for supply validity, CS, driver enables, master clock, reset, VCAP1 and first command. Separate measured events, modeled bounds and unknowns. A missing ADC cannot establish the VCAP1 trajectory. Identify any evidence that would require a separately reviewed, instrumented dummy-load experiment.
4. Record the exact configuration covered, reviewer, evidence references, limitations and decision. If unresolved or incompatible, keep the bag sealed. If a hardware change is required, review it separately before touching the board. If accepted, all existing same-board gates still apply. Record the scope of any remaining powered checks and the conditions for stopping.

Use [first-build records](FIRST_BUILD.md) for all visits. No human or animal connections. The carrier, power, leakage and fault checks remain open.
