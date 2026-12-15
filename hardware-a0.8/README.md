# Neuronic A0.8

**Current files are A0.8 RC1** (PCB SHA-256 `1c4f9fe6…`, 2026-12-13). Do not build the earlier A0.8 board `7114dcc5…`: its U18 supervisor had RESET on the ground pin. Engineering files are released for review; the PCB and part order stay on hold until the jack/plug fit and fabricator CAM checks pass. [Sign-off](../docs/reviews/a0.8-release/SIGNOFF.md) · [Cart changes](../docs/procurement/a0.8-release/README.md)

One board artwork serves the six-channel base, six-channel expansion and optional standalone base. The PCB is forked from the saved A0.7 sourcing worktree. Two A0.8 boards use one electrode REF, one base BIAS driver when enabled and one clock, with a data-ready return from each ADC. Keep electrodes off people and mate the stack with power off.

- [Architecture comparison and electrical bounds](../docs/A0_8_ARCHITECTURE.md)
- [KiCad schematic](kicad/neuronic_a08.kicad_sch) · [Routed PCB](kicad/neuronic_a08.kicad_pcb)
- [Population and buying delta](bom/BUYING_DELTA.md)
- [Controller mapping, recorder contract and bench qualification](BENCH.md) · [Machine-readable interface](interface-a08.json)
- [Verification and fabrication status](VERIFICATION.md)

For a two-board build, fit R80/R83/R114 on the base and R81/R82/R84/R106/R107 on the expansion. R113 fits only for the standalone base. RC1 fits U13 as a TLV9022 dual comparator (fast AVDD and DVDD undervoltage) and U15 as an AUP1G125 DOUT gate on every board, and U22 as the base clock buffer. Use the variant assembly drawing for placement and polarity. Label the cable and both boards A0.8. J11.14 is a host input on GPIO15, and mixing A0.7 and A0.8 stack modules can connect driven lines together.

The schematic is generated from `design-a08.json` and `parts-a08.json`. From the repository root run `python hardware-a0.8/tools/generate_a08.py --overwrite` for schematic and library changes. The generator rejects all board-generation commands. Keep the saved PCB and use the A0.8 guarded layout workflow for deliberate routing changes. Its scratch board imports only after both DRC modes pass. `hardware-a0.8/tools/bom_variants_a08.py --check` compares the BOM and placement exports with current source files.
