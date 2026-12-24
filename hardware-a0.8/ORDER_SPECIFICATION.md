# Order specification for the A0.8 RC3.1 bare board

**No board of this design has been built and tested yet. The first one is being built in January 2027. If you build now, you are a tester.** The design is not released for production: the holds of section 1 are open. If you order now, you order a first prototype. This page fixes every parameter of an order of the bare board.

Upload [the order ZIP](fabrication/order/Neuronic-A0.8-RC3.1-brain-print-bare-board.zip), SHA-256 `c76ffd67cea6ecd7bd49c536ffac586f8062190922e51d09be7cc5cd3492c330`. The [order page of the guide](../build/01-boards.md) shows the order form and the short remark for the factory. The long technical note of the design review is [Shop-notes.txt](fabrication/A0.8/Shop-notes.txt). It is not in the order ZIP, and you do not need to send it: it begins with a hold notice of the review and is kept unchanged. This page explains it and says what to do with the answers. The board is one design for both places in the stack. **The print on it reads "NEURONIC A0.8 RC3".** That is no mistake: RC3.1 adds only the place for `C120` and two short tracks.

## 1. What must be closed before an order

| Gate | Needed |
| --- | --- |
| V-08 | Samtec SSQ sockets: dry fit of all 36 contacts without force, a soldered practice piece, five plug cycles |
| V-09 / USB-01 | Controller carrier and the USB rule, both directions, without power |
| V-10 | Stack parts, flat boards, gap beside `J18` and `J19` |
| Production files | Written answers to section 5 and a comparison of the returned files |
| P-03, P-05, P-09 and F-01 | Bench tests of [BENCH.md](BENCH.md). They need built boards, so they stay open during a first prototype order. You decide if you accept that |
| GB-004 | A clean Git revision and a new export for a release. No release export exists |

V-07, the jacks and electrode leads, is **CLOSED, OWNER-CONFIRMED COMPATIBILITY**: the designer checked that they fit. No independent measurement is claimed. Checks on arrival stay necessary.

The board is for bench work with dummy signals. Electrodes stay off people and animals. It has no isolation.

## 2. Order form

| Field | Choice | In the Gerber job file |
| --- | --- | --- |
| Material | FR-4, 4 layers | FR4 7628 and NP-155F |
| Size | **94.00 x 100.00 mm**, centre of the outline | 94.05 x 100.05 mm, because the line itself is 0.05 mm wide |
| Quantity | 5 | |
| Thickness | 1.60 mm, 10 % tolerance | 1.6 |
| Stackup | **JLC04161H-7628** | layer thicknesses match, the name cannot be stored |
| Copper | outside 1 oz, inside 0.5 oz | 0.035 and 0.0152 mm |
| Finish | ENIG RoHS, gold 1 microinch | ENIG |
| Mask, legend | green, white | green, white |
| Via covering | **Tented**, both sides. Never untented. Only if the order form does not offer it: Plugged, with the remark that vias closer than 0.35 mm to a pad opening are covered and not plugged | no via openings in the mask files |
| Impedance test piece | no | |
| Panel, stencil, assembly | none | |
| Confirm production file | **yes** | |
| Order number on the board | remove, where offered | |

Stackup from top to bottom in mm: copper 0.035, prepreg 0.2104, copper 0.0152, core 1.065, copper 0.0152, prepreg 0.2104, copper 0.035. Sources: [JLCPCB capabilities](https://jlcpcb.com/capabilities/pcb-capabilities), [JLCPCB stackups](https://jlcpcb.com/impedance).

`In1.Cu` is the ground plane. It has no tracks. One single piece holds 99.75 % of its copper, and the other eight pieces are small. It must stay that way.

## 3. Holes

All sizes are finished sizes. Standard tolerance of the factory: +0.13 / -0.08 mm, position 0.075 mm.

| Tool | Size in mm | Count | Used for | Rule |
| --- | --- | ---: | --- | --- |
| T1 | 0.30 | 500 | vias | tented |
| T2 | 0.40 | 5 | supply vias, 0.80 mm pads | tented |
| T3 | 0.90 | 2 | `F1`, leaded MF-R020 | standard |
| T4 | 1.00 | 4 | `J12`, and `J17` which stays empty | section 3.1 |
| T5 | 1.10 | 55 | `J18` 24, `J19` 12, `J11` 14, `SW1` 2, `TP1`, `TP10`, `TP16` | standard, never smaller |
| T6 | 2.10 | 8 round, 16 slots 4.20 x 2.10 | jacks `J1` to `J6`, `J9`, `J10` | **all 16 slots stay plated and keep their pads** |
| NPTH T1 | 3.20 | 4 | `H1` to `H4` | not plated |

`J18` and `J19`: Samtec recommends 1.02 mm finished. With a 1.10 mm tool the smallest standard hole is 1.02 mm. RC2 used 1.02 mm and needed a special tolerance for 36 holes. RC3 does not.

### 3.1 Special tolerance for `J12` only

JST asks for 1.00 mm with 0.05 mm tolerance. The pin is 0.64 mm square, 0.905 mm across the corners.

1. Ask for 0.05 mm on the four T4 holes. Accept it only in writing.
2. If the factory declines: do not accept the standard range silently. The smallest standard hole of 0.92 mm leaves 0.015 mm. Write down a decision before etching, and try `J12` in the bare board without force.
3. This is a soldered part. It is not a press fit.

`J17` uses the same holes and stays empty. So the supply plug has only one place to go.

## 4. Numbers for the comparison

| Item | Value |
| --- | --- |
| Tracks on F, In1, In2, B | 1479, 0, 533, 1004 |
| Vias | 505: 500 with 0.30 mm, 5 with 0.40 mm |
| Smallest ring around a via | 0.100 mm, on 23 vias |
| Via drills closer than 0.35 mm to a mask opening | 106. That is why plugging ALL vias is forbidden. If the order form only offers "Plugged", these vias must stay tented (sections 2 and 5) |
| Via pads closer than 0.35 mm to a mask opening | 250 |
| Smallest drill to mask distance | 0.170 mm at `R106` pad 2 and `R115` pad 1 |
| Smallest mask bridge | 0.20 mm at `U1` and `U13` |
| Smallest track, smallest gap | 0.15 mm, 0.20 mm |

## 5. Before you approve the production files

Get a written answer **and** compare the returned files.

1. Size, stackup, thickness, finish, colours as in section 2.
2. `In1.Cu` is unbroken, without added tracks or cuts.
3. All 16 slots are in the plated drill file, 4.20 x 2.10 mm, with their 5.00 x 2.90 mm pads on both sides.
4. All 505 vias are tented. No via opening was added to a mask file. The 0.100 mm rings are intact. If the shop only offers "Plugged": no via closer than 0.35 mm to a pad opening is plugged. Compare the plug file with the pad openings.
5. The mask bridges of section 4 exist.
6. Hole sizes as in section 3, with the written answer for T4.
7. The eight sites of list A and the seven sites of list B in [Shop-notes.txt](fabrication/A0.8/Shop-notes.txt): accepted as they are, or filled with copper of the same net. Nothing else.
8. One general question for all other places where copper of one net nearly touches itself: accept or fill, without shaving a pad, thinning a track, changing the mask or removing a connection.

**Why some of these places matter**

| Site | Reason |
| --- | --- |
| P1-C2, two AVDD vias at (113.03, 75.20) | Keep both. If one is removed, a later fault of the other cuts `D19` off from both bleed resistors |
| P1-A4 beside `C29` | Part of the reference net. No thinner track, no larger mask opening |
| P1-A1 beside `J19` | Keep 0.20 mm to the connector pins 11 and 12 |
| N-2 at `U16` | Look at it together with P1-A3. No change of the mask opening |

If the factory insists on a change of copper, stop. Make a new candidate, run all checks again and compare the plots.

## 6. When the boards arrive

1. Do the stage 0 checks of [ASSEMBLY.md](ASSEMBLY.md).
2. Write down lot, gauges, hole sizes and the fit of all sockets.
3. Choose the two flattest boards.
4. Fit evidence from delivered boards comes after the order. It cannot be used to approve the order.
