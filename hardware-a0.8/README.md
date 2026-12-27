# Neuronic A0.8 RC3.1

**No board of this design has been built and tested yet. The first one is being built in January 2027. If you build now, you are a tester.**

**Safety: this is a bench instrument.** Use dummy signals only. No electrodes on a person until the checks for that are done, and never with a mains supply or USB connected. Electrodes stay off people and animals: the boards have no isolation, and no safety review of the complete system exists.

RC3.1 is a finished design, not a tested instrument. Nothing was measured. Some checks of the design are still open, see [Open holds](#open-holds).

One four-layer board, 94.00 x 100.00 mm, is used twice: as the **base** on top and as the **expansion** below it. Each has one `ADS1299-6PAG` with six channels, so a stack records 12. The base also works alone with six channels. An ESP32-S3-Zero on a small carrier board reads the data through a ribbon cable.

RC3.1 is RC3 with one more capacitor on each board, `C120`. **The print on the board still reads "NEURONIC A0.8 RC3".** You recognise an RC3.1 board by the place for `C120` above `R157`. The back also carries the brain drawing of A0.5, "NEURONIC A0.8" and "kamenzh". The front reads "kamenzh" where "BENCH ONLY / NO BODY CONNECTION" was. **The rule itself has not changed: electrodes stay off people and animals.**

Do not build older boards. RC3 without `C120` can pass its supply test and still destroy an ADC. RC2 has known faults in the supply and the SPI clock. A0.7 and the first A0.8 have a wrong pin map at `U18`.

## The file to order

Upload **[Neuronic-A0.8-RC3.1-brain-print-bare-board.zip](fabrication/order/Neuronic-A0.8-RC3.1-brain-print-bare-board.zip)** to the board factory. It is the only file of this repository that you order from.

SHA-256: `c76ffd67cea6ecd7bd49c536ffac586f8062190922e51d09be7cc5cd3492c330`

It holds the Gerber and drill files of the bare board. The same board is used twice. Read [ORDER_SPECIFICATION.md](ORDER_SPECIFICATION.md) before you upload it: the factory needs more settings than it reads from the files. More about the folder: [fabrication/README.md](fabrication/README.md).

## Start here

| Question | Page |
| --- | --- |
| How do I order the board? | [ORDER_SPECIFICATION.md](ORDER_SPECIFICATION.md) and the [order page of the guide](../build/01-boards.md) |
| Which parts do I need? | [Parts page of the guide](../build/02-parts.md), [part list of the boards](bom/bom-a08-purchasing.csv), [extras list](bom/extras-a08.csv) |
| How do I build it? | [ASSEMBLY.md](ASSEMBLY.md), or step by step in the [build guide](../build/README.md) |
| How do I test it? | [BENCH.md](BENCH.md) |
| How does the controller connect? | [harness/HARNESS.md](harness/HARNESS.md). [interface-a08.json](interface-a08.json) lists the pin map and carrier requirements |
| Which firmware? | [firmware/neuronic_s3](../firmware/neuronic_s3/README.md). It has never run on real hardware |
| What was checked, and what is still open? | [VERIFICATION.md](VERIFICATION.md) |

**Keep the carrier input and module supply separate.** The HOST lead takes 8.5 V from its own floating supply with a 500 mA limit. The regulator on the carrier makes 5 V for the module. Never connect 8.5 V to the module. Use the 36 mm printed USB guard and L6 key. Follow the [loaded socket test and exclusion checks](harness/HARNESS.md) before docking. The [original release interface](validation/release-sources/interface-a08.json) is archived solely for reproducing the fabrication manifest.

Design files: [schematic](kicad/neuronic_a08.kicad_sch), eight sheets, and [routed board](kicad/neuronic_a08.kicad_pcb). Open the project `kicad/neuronic_a08.kicad_pro` in KiCad 10.

## The board in numbers

| | |
| --- | --- |
| Fitted parts | base 219, expansion 148, stack 367 |
| Part numbers | 76 |
| Never fitted | `J17`, `R58`, `R72`, `R98`, `R113` |
| Nets, tracks, vias | 162, 3,016, 505 |
| Supply | 8.0 to 9.0 V at `J12` from a bench supply, limit 100 mA for one board and 200 mA for the stack |
| Rails, made on each board | 5 V analog, 3.3 V digital |
| Protection of the supply | `U23`, a switch with a slow start, with `C119`, `C120` and `R166`, on each board |
| Clock | 2.048 MHz, `Y1` on the base, used by both boards |
| SPI | mode 1, 1 MHz. No faster speed is released |
| Sampling | 250 per second and channel for the first tests |
| Controller supply | its own 8.5 V. A regulator on the carrier makes 5 V. It never shares the EEG supply |

## Changing the design

- The **schematic** is generated. Edit `design-a08.json` and `parts-a08.json`, then run `python hardware-a0.8/tools/generate_a08.py --overwrite` from the repository root. Changes made by hand in the schematic get lost.
- The **board** is never generated. The saved `neuronic_a08.kicad_pcb` is the only source of the copper. Edit it in KiCad.
- The part tables are made by `tools/bom_variants_a08.py`, the stage lists by `tools/assembly_data_a08.py`. With `--check` both only compare.
- `tools/check_consistency_a08.py` compares the schematic, board, part tables, stage lists, harness tables, drawings and ZIP with each other. `tools/check_pages_a08.py` compares the pages with them. It needs private design documents and does not run in this repository, see [VERIFICATION.md](VERIFICATION.md#how-to-repeat-the-checks). `tools/check_gerber_netlist_a08.py` compares the packed factory files with the schematic.
- The **carrier** has one source, `tools/carrier_a08.py`. With `--write` it makes the solder list and the USB guard. `tools/check_carrier_a08.py` checks the wiring and moves a module with a USB plug through all positions in front of the guard. `tools/carrier_drawings_a08.py` draws the pictures.
- Several checks rewrite files in `validation/` and `fabrication/`. Run them in a copy of the repository, not in your working folder.
- Keep `In1.Cu` a ground plane without tracks.
- `footprints/` holds old copies that nothing uses. The active library is `kicad/Neuronic.pretty`.

## Open holds

V-08 sockets, V-09/USB-01 USB rule, V-10 stack height, P-03/P-05/P-09 power tests, F-01 interrupted supply, answers of the board factory, GB-004 clean release export, battery hold. V-07, the jacks and leads, is closed: the designer checked that they fit. No independent measurement was made, so check yours on arrival. [Details](VERIFICATION.md)

## License

The original work is under the [MIT license](../LICENSE). Symbols and footprints from the KiCad libraries keep their own license, see [licenses](licenses/).
