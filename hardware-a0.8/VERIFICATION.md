# A0.8 RC3.1 verification and open holds

**No board of this design has been built and tested yet. The first one is being built in January 2027. If you build now, you are a tester.** This page says what was checked in the RC3.1 design files and what no check can show. Nothing was measured. Checked on 2026-12-23 with KiCad 10.0.7.

[Overview](README.md) · [Building](ASSEMBLY.md) · [Testing](BENCH.md)

The review records of the design are not part of this repository. Where this page names a review, only its result is given.

## Revision

| Item | SHA-256 or commit |
| --- | --- |
| [Routed board](kicad/neuronic_a08.kicad_pcb), exact bytes | `cc795d9a6389738389ecd7b0104839cd12cadcba756ae59caafa39eb8fb63e03` |
| The same board with LF line ends | `fee316405267ebe5c8bffa0aa5b6a78f29558f5e9a8888d6aee905e37d3665f6` |
| [Order ZIP](fabrication/order/Neuronic-A0.8-RC3.1-brain-print-bare-board.zip), the one to upload. Compared file by file with the review ZIP: the 12 Gerber, drill and job files differ only in their creation date | `c76ffd67cea6ecd7bd49c536ffac586f8062190922e51d09be7cc5cd3492c330` |
| [Bare-board review ZIP](fabrication/A0.8/Neuronic-A0.8-bare-board-review.zip), the record that the checks read. Not for upload | `a673a8437bdcebc34b1230e53f01cfccd05272b832c3861ed64eeeed52507bf4` |
| [Hand-assembly ZIP](fabrication/A0.8/Neuronic-A0.8-hand-assembly.zip), held | `a3912129ae571745c5aada3c2be5700a6c01499b1eedbc657143286f5b8b11cb` |
| Commit of the design files, in the private history of the project, not in this repository | `f78166cf7318118612fbeea0a00af4b35e11620e` |
| Each of the 51 source files | [manifest](fabrication/A0.8/manifest.json) |

**Working inputs, 2026-12-27.** Two release inputs have newer working copies. The [original mechanical inputs](validation/release-sources/mechanics-a08.json) remain available beside the [current model](mechanics-a08.json). The [original interface](validation/release-sources/interface-a08.json) retains the hash in the 51-file manifest. The [active interface](interface-a08.json) corrects the HOST lead setting (8.5 V at 500 mA, regulated to 5 V for the module) and USB exclusion. Use the printed guard and keyed L6 socket in [HARNESS](harness/HARNESS.md). Check both directions of exclusion on the real unpowered assembly. `check_fab_a08.py` checks the archived and current versions against disk and Git. The routed board and all three archives are unchanged. The manifest records the original release gates at the time of export.

The board file has CRLF line ends. Its exact bytes count, so Git must not convert it. `.gitattributes` takes care of that.

## What was checked

Every check ran in a fresh copy of that commit with an empty KiCad profile. The reports are in [validation](validation/).

| Question | Check | Result |
| --- | --- | --- |
| Does KiCad find a fault in the schematic? | `check_erc` | 0 errors, 0 warnings |
| Does the board keep all rules, and does it match the schematic? Tested as saved and with the copper areas filled again | `check_drc` | 0 errors, 0 warnings, 0 open connections, 0 differences |
| Do the sheets, symbols and footprints equal the data files? | `check_fresh` | 44 of 44 files |
| Is the netlist that KiCad exports the intended circuit? | `check_a08_netlist` | 467 of 467. Its test finds 89 of 89 deliberate faults |
| Do symbol pins and pads match the data sheets? | `check_padmap` | 195 of 195, for 32 part numbers |
| Are holes, jacks, small capacitors and test points where they must be? | `check_placement` | 30 of 30 |
| Is the copper as planned? Ground plane without tracks, supply widths, clock and input paths | `check_routing` | 77 of 77 |
| Can the factory make it? Compared with the published limits of JLCPCB | `check_jlc` | 31 of 31 |
| Is the protected input copper of A0.7 still there? | `check_candidate` | 447 of 447 objects. 146 of 146 old files unchanged |
| Does the stack fit? | `check_mech` | **HOLD**, see below. Its test: 45 of 45 |
| Do the supply monitors work at the calculated limits? | `check_release_model` | All required margins positive. The smallest is 1.6 mV |
| Can a voltage on the contacts feed a board without power? | `check_contact_faults` | Highest rail 0.213 V, limit 0.25 V |
| Do part lists, placement files and stage lists equal the schematic and the board, in both directions? | `bom_variants`, `assembly_data`, `check_consistency` | 7 of 7, 4 of 4, 23 of 23. The test finds 82 of 82 deliberate faults |
| Do the harness tables equal the schematic? Do the buying lists equal the part lists? | `check_consistency` | Yes, part of the 23 above. It also checks that no part lies where the bench plan puts the vise |
| Is the carrier wired as the schematic asks? Can a module with a USB plug reach a socket, in any position? | `check_carrier` | 22 of 22. The lowest pin stays 2.3 mm above its socket. It finds 11 of 11 deliberate faults |
| Were the factory files made from this board? They are plotted again and read back by a second program | `check_fab` | 15 of 15. 12 of 12 plots equal, 51 of 51 release inputs equal |
| Do the packed Gerber and drill files really form the circuit of the schematic? Read without KiCad, as a factory tests a netlist | `check_gerber_netlist` | 162 nets, 714 pads, 590 plated holes: no open, no short, no covered pad. The same if every copper edge moves 0.042 mm out or in. Its test finds 13 of 13 deliberate faults |
| Does solder mask cover every via? | `check_cam_via_mask` | 505 vias, none closer than 0.15 mm to an opening |
| Does a changed file, a wrong hash or a missing history get noticed? | `test_provenance` | 38 of 38 |
| Do the pages say the same as the files? | `check_pages` | No difference. Its test finds 19 of 19 deliberate faults |

**HOLD for both spacer options.** Seven items lack evidence and seven require real parts. Neither configuration has a confirmed failure with the specified foot. Board bow and a blunt tip remain important failure cases. Keep boards flat and verify the actual fit. The model includes up to 0.30 mm of socket stand-off.

Use only the 10 mm foot [971100324](https://www.we-online.com/components/products/datasheet/971100324.pdf) with a 6 mm stud. The 12 mm spacer takes an 8 mm stud ([971120354](https://www.we-online.com/components/products/datasheet/971120354.pdf), default) or a 6 mm stud ([971120324](https://www.we-online.com/components/products/datasheet/971120324.pdf), `--config stud6`). Their minimum estimated stud leads are 2.143 and 0.243 mm respectively. A hypothetical 0.30 mm ineffective tip can erase the shorter lead. Confirm **all four studs enter before the pins make contact**. Stop if alignment is uncertain. Never pull the boards together with nuts.

The drawings list internal thread lengths of 8 mm for 971120354, 7 mm for 971120324 and 6 mm for 971100324. Usable depths remain unverified. The excluded [971100354](https://www.we-online.com/components/products/datasheet/971100354.pdf) foot on 971120324 has only 0.04 mm calculated reserve before thread runout and seating allowances. This is too little to qualify it and does not prove bottoming. The [test](tools/test_mech_input_a08.py) checks the sign separately from the exclusion. Use `--out` with separate filenames when comparing configurations. Check seating and gap on the actual parts under [V-08 to V-10](../docs/FIRST_BUILD.md).

**Silent rules.** By default KiCad does not report 4 of its schematic rules and 7 of its board rules. They were switched on once in a copy. Result: 9 tracks end up to 0.112 mm beside the centre of a 0.60 mm via, still inside its copper. The footprint names of `D19` to `D22` do not match KiCad's name filter. Nothing else came up.

## What the checks do not show

- **Interrupted supply, F-01.** RC3 without `C120` fails in 133 of 288 hard cases of the model. With `C120` none fails, in two separately written models. But TI gives no limits for the overshoot of the regulators, for the discharge of `C119` and for the speed of the fault pin that `C120` needs. Only Test A4 on each board decides, before `U1` is fitted.
- **Two 5 V monitors are tight.** `U9` lets the board start with 8.4 mV of margin at the lower and 1.6 mV at the upper limit. `U13`, the fast monitor, can ask for 14.4 mV more than the lowest allowed 5 V, over the full temperature range. A board may then refuse to start. That is why each board is started 20 times and `TP5` is measured.
- **Clock and data edges.** The timing is calculated with chip models. The SPI clock at `U1.40` can still step back by up to 0.57 V in the worst case. SPI stays at 1 MHz until a register test on real boards passes.
- **Start of the ADC.** TI asks for low digital inputs. `R86` holds chip select high. This is known and not solved.
- **Short dips inside a rail** are not covered by a test.
- **Noise, leakage, BIAS on a real load, contact resistance.** Nothing of this was measured.
- **Work of the factory.** It can change files. Compare the returned files and ask the questions of the [order page](ORDER_SPECIFICATION.md).
- **Shops.** Stock and prices were not checked.
- **Safety.** The boards have no isolation. No check here allows contact with a person or an animal.
- **The carrier.** It was drawn and calculated, never built. The guard was never printed.
- **Errors in thinking.** Design and checks come from the same work. If a data sheet was read wrongly, both can be wrong. A later review found such a mistake in RC3. `C120` had its own review, by a second AI model. It did not break it, but it is still a review and no measurement.

## Open holds

| Hold | What is known | What closes it |
| --- | --- | --- |
| **F-01** interrupted supply | Calculated only | Test A4 on each board |
| **V-08** sockets `J18`, `J19` | The long pins can move 0.077 mm sideways in the smallest hole, but their rows may be off by up to 0.155 mm. Samtec gives no limits for hand soldering | Dry fit without force, practice joints, five plug cycles with all 36 contacts good |
| **V-09 / USB-01** USB rule | The carrier and its printed guard are drawn and calculated, not built | On the real parts: a plugged USB cable blocks docking, and docking blocks USB |
| **V-10** stack height | Pin depth is calculated as 4.18 to 5.66 mm, without the lift of a socket | Flat boards, and a gap of 11.46 to 12.34 mm beside the sockets |
| **P-03, P-05, P-09** power faults | Static limits only | Tests C6, E and F with dummy signals |
| **Production CAM** | Held review files exist | Written answers of the factory and a check of its returned files |
| **GB-004** release export | The review export is bound to a clean commit | A new export for a release, after all other holds |
| **Batteries** | On hold | A separate decision. Until then only floating bench supplies |
| **People and animals** | Not allowed | A safety review of the complete system |

**V-07**, the jacks and leads: `CLOSED — OWNER-CONFIRMED COMPATIBILITY`, which means the designer checked that they fit. No independent measurement is claimed. Checks on arrival, straight mounting, soldering, free tabs and the fit on the finished board stay necessary.

## How to repeat the checks

Several checks rewrite their reports or make copies. Run them in a separate clone, never in your working folder. Use Git Bash. All of it takes a few minutes. `A08_CAM_PY` must be the Python of a virtual environment: packages installed for your user only are not seen there. It needs three packages: `gerbonara` 1.6.3, `pymupdf` and `numpy`.

```bash
git clone --no-hardlinks -c core.autocrlf=false PATH_TO_THIS_REPOSITORY a08-check
cd a08-check
export A08_CAM_PY=PATH_TO_A_PYTHON_WITH_GERBONARA_1.6.3_PYMUPDF_AND_NUMPY
KPY="C:/Program Files/KiCad/10.0/bin/python.exe"
T=hardware-a0.8/tools
for t in check_fresh_a08 check_erc_a08 check_drc_a08 check_a08_netlist test_netlist_a08 check_release_model_a08 \
         check_contact_faults_a08 check_fab_a08; do
  python -B $T/$t.py; echo "$t exit $?"; done
for t in check_consistency_a08 test_consistency_a08; do
  "$A08_CAM_PY" -B $T/$t.py; echo "$t exit $?"; done
python -B $T/bom_variants_a08.py --check; echo "exit $?"
"$A08_CAM_PY" -B $T/assembly_data_a08.py --check; echo "exit $?"
"$A08_CAM_PY" -B $T/check_gerber_netlist_a08.py --self-test; echo "exit $?"
mkdir ../a08-bare && unzip -q hardware-a0.8/fabrication/A0.8/Neuronic-A0.8-bare-board-review.zip -d ../a08-bare
"$A08_CAM_PY" -B $T/check_cam_via_mask_a08.py ../a08-bare ../a08-mask 0.30=500,0.40=5; echo "exit $?"
for t in check_padmap_a08 check_placement_a08 check_routing_a08 check_jlc_a08 check_mech_a08 \
         test_mech_input_a08; do
  "$KPY" -B $T/$t.py; echo "$t exit $?"; done
"$KPY" -B $T/check_carrier_a08.py --self-test; echo "exit $?"
```

Every check must end with exit 0, except `check_mech`: exit 2 means HOLD, exit 1 means a real failure.

**Some checks of the table do not run in this repository.** They read files that are not published here.

| Check | What it misses here |
| --- | --- |
| `check_pages_a08` | The private documents and review records of the design |
| `check_candidate_a08`, `test_provenance_a08` | The A0.7 files as they were when A0.8 started. The A0.7 folder here is a later state, so the comparison of the protected copper fails |

Their results in the table come from the history of the design. The public copy cannot repeat them.

`check_consistency_a08` runs here without the buying lists of the design, because they are not published. The current public run passes 22 of 22 comparisons and detects 85 of 85 planted faults. The figures in the table for the original design include private buying lists and an earlier test suite.

`validation/neuronic_a08.net.xml` is not in the repository. No check above needs it. `check_a08_netlist` exports it again from the schematic.

## History

Do not build older boards. Their files are not in `hardware-a0.8`.

| Revision | Why not |
| --- | --- |
| RC3 (the board without `C120`) | It can pass its supply test and still destroy an ADC |
| RC2 | Known faults in the supply and the SPI clock |
| RC1 | Replaced by RC2 |
| The first A0.8 board and A0.7 | Wrong pin map at `U18`. The A0.7 folder of this repository is a record only |
