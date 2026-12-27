# 1. Order the boards

[All pages](README.md) | Next: [2. Order the parts](02-parts.md)

> [!IMPORTANT]
> **No board of this design has been built and tested yet. The first one is being built in January 2027. If you build now, you are a tester.** If you can wait, wait for the results of the first board.

You need two boards. The factory makes at least five. All five have a use: two to build, one as a gauge, two for practice.

## What to upload

[Neuronic-A0.8-RC3.1-brain-print-bare-board.zip](../hardware-a0.8/fabrication/order/Neuronic-A0.8-RC3.1-brain-print-bare-board.zip)

- [ ] Download the file. Do not unpack it.
- [ ] Check it: `Get-FileHash .\Neuronic-A0.8-RC3.1-brain-print-bare-board.zip` in PowerShell must show

  ```
  c76ffd67cea6ecd7bd49c536ffac586f8062190922e51d09be7cc5cd3492c330
  ```

The settings below have the names of the order form of JLCPCB, because the layer structure `JLC04161H-7628` belongs to this factory. Another factory is possible. Then its layers must have the same thickness, see [ORDER_SPECIFICATION.md](../hardware-a0.8/ORDER_SPECIFICATION.md).

## The order form

| Field | Choose |
| --- | --- |
| Base material | FR-4 |
| Layers | 4 |
| Dimensions | 94 x 100 mm. If the site reads 94.05 x 100.05, type 94 x 100 |
| PCB quantity | 5 |
| Product type | Industrial / consumer electronics. Not medical |
| Different design | 1 |
| Delivery format | Single PCB |
| PCB thickness | 1.6 mm |
| PCB colour | Green |
| Silkscreen | White |
| Material type | FR-4 TG 135 to 140 |
| Surface finish | **ENIG**, gold 1 u" |
| Outer copper | 1 oz |
| Inner copper | 0.5 oz |
| Specify stackup | **Yes: JLC04161H-7628** |
| Impedance control | No |
| Via covering | **Tented**. If the form does not offer it: **Plugged**, with the remark below. Never Untented |
| Min via hole / diameter | 0.3 mm / 0.4 mm or larger |
| Board outline tolerance | Regular, 0.2 mm |
| **Confirm production file** | **Yes** |
| "Confirm automatically", if you see it | **Off** |
| Mark on PCB, number of the order | Remove |
| Electrical test | Flying probe, full |
| Gold fingers, castellated holes, edge plating | No |
| Press-fit, countersunk or blind holes | No |
| PCB assembly, stencil | No |

> [!WARNING]
> The thin copper rings around the vias and the gold surface matter. Do not choose another surface: the 64 legs of `U1` need flat pads. "Untented" is wrong: an open metal ring beside a pad can make a bridge while you solder.

### Text for the field "PCB remark"

It fits the choice "Plugged". It has 196 characters. The field takes at most 200.

```
Plug vias, except vias within 0.35mm of pads: cover those with mask only. No open vias. 16 slots 4.2x2.1mm: PLATED, keep both pads. 1.10mm holes: min 1.02mm finished. Do not change copper or mask.
```

If the factory asks for more details, send this:

```
1) Vias: cover ALL vias with solder mask on both sides (tented). If you plug vias, do not plug vias closer than 0.35 mm to a pad opening, only cover them. No ink on pads. Do not open any via.
2) 16 slots 4.20 x 2.10 mm must be PLATED. Keep their pads on both sides, although they have no net.
3) The 1.10 mm holes: finished size not below 1.02 mm. They are not press-fit.
4) Layer 2 (In1_Cu) is a solid ground plane. Do not add or cut copper.
5) Narrow gaps between copper of the SAME net: leave them or fill them with copper. Do not shave pads, do not make tracks thinner, do not change the solder mask, do not delete vias.
6) Four 1.00 mm holes (J12, J17): 0.95 to 1.05 mm finished, if possible. If not possible, tell us before etching and wait for our confirmation.
7) Send the production file for confirmation before you start production.
```

## Look at the preview

| Top | Bottom |
| --- | --- |
| ![Top side of the board](../hardware-a0.8/fabrication/order/top.png) | ![Bottom side of the board](../hardware-a0.8/fabrication/order/bottom.png) |

- [ ] Top: `NEURONIC A0.8 RC3`, and `C120` above `R157`. The print says RC3 although this is RC3.1. That is on purpose.
- [ ] Bottom: a brain and `NEURONIC A0.8`. You can read it, it is not mirrored.
- [ ] Eight jacks at one side, each with one round hole and two slots.
- [ ] Four mounting holes, one of them 2 mm further in. That is on purpose.

## Answers for the factory

| Question | Answer |
| --- | --- |
| Slots have no net. Remove the pads or make them unplated? | No. Keep them plated, with pads on both sides |
| Vias are close to pads. Plug them? | No. Only cover them with solder mask |
| Small gaps or slivers in the same net? | Leave or fill with copper. Nothing else |
| `J12` and `J17` with 0.05 mm tolerance is not possible? | Do not accept standard tolerance silently. The smallest standard hole (0.92 mm) leaves 0.015 mm clearance. Write down your decision before etching; when the bare boards arrive, try `J12` in the holes without force |
| Any other change of copper, holes or mask? | Do not say yes. Ask in a [GitHub issue](https://github.com/kamenzh/neuronics-eeg/issues) |

| Fact of the board | |
| --- | --- |
| Smallest track / gap | 0.15 mm / 0.20 mm |
| Vias | 505: 500 with 0.30 mm holes, 5 with 0.40 mm |
| Smallest ring around a via | 0.10 mm |
| Round plated holes | 0.90 mm (2), 1.00 mm (4), 1.10 mm (55), 2.10 mm (8) |
| Plated slots | 16, 4.20 x 2.10 mm |
| Unplated holes | 4, 3.20 mm |
| Layer order | F_Cu, In1_Cu (ground), In2_Cu, B_Cu |

## Before you confirm the production file

The factory sends a file and waits. Compare it with the ZIP in a Gerber viewer, for example GerbView of KiCad. The full list is in [ORDER_SPECIFICATION.md](../hardware-a0.8/ORDER_SPECIFICATION.md), section 5.

- [ ] Size 94 x 100 mm, 1.6 mm thick, layers `JLC04161H-7628`, ENIG, green, white.
- [ ] The second layer is one whole area of copper without tracks.
- [ ] All 16 slots are plated, 4.20 x 2.10 mm, with pads on both sides.
- [ ] No via has an opening in the solder mask.
- [ ] Compare the returned CAM via treatment or plug list with the mask openings. Within 0.35 mm of any pad opening, require solder-mask cover only on both faces and no ink plug. Keep the written factory disposition with that order. Resolve any exception before approving a future run.
- [ ] 505 vias, 16 slots, 69 round plated holes and 4 unplated holes are there.
- [ ] Nothing was added, except a note of the factory outside of the board.

> [!NOTE]
> At incoming inspection check for ink on solderable pads under magnification, especially near U1. Photograph any suspect pads and set the board aside.

## When the boards come

The steps are on the page [Check the parts and choose the boards](04-check-parts.md), with pictures: [Check that these are the right bare boards](04-check-parts.md#board-01) and [Choose the two flattest boards](04-check-parts.md#board-02). In short:

- [ ] All five boards have the place `C120`.
- [ ] The pads are gold up to their edge, nothing green on them.
- [ ] Boards 1 and 2 do not rock on the glass.

[All pages](README.md) | Next: [2. Order the parts](02-parts.md)
