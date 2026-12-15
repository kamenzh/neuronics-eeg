# Sinelink 850002 drawing vs the RC1 jack footprint

Date 2026-12-15. Lead: Claude Opus 5.5. PCB SHA-256 `1c4f9fe6a966bc9462174d05eb4b55768663a7850830e95adb25e9cd0df8f0a7`; the PCB was not changed. [Supplier drawing](../../procurement/a0.8-release/evidence/sinelink-850002-drawing-EN.pdf) · [Check script](evidence/jack_fit_850002.py) · [Script output](evidence/jack_fit_850002_output.txt)

**Verdict: no PCB or footprint change is needed.** The `P1_36619_Touchproof_RA` land pattern fits the Sinelink 850002 jack within every printed tolerance. The real jack and lead must still be test-fitted (V-07, gate G-01) before the PCB order.

## Evidence classes

| Source | Class |
| --- | --- |
| Shenzhen Sinelink drawing "DIN-1.5MM SOCKET" 850002; black variant 850002-05. Sent by the Alibaba seller of item 62497934533 (`81000000040`), who wrote: "Yes, the information on Alibaba is for the product shown in the drawings." | Vendor document, supplier-confirmed (conversation-reported by Kamen) |
| Pad positions, drills, outline, mounting holes and pitch | Repository-verified: read from the saved PCB with KiCad 10.0.7 Python, on a scratch copy |
| JLCPCB finished-hole tolerance: round PTH −0.08 mm, plated slot ±0.15 mm | Assumed, from the fabricator's published capabilities |
| Face position tolerance. The "8" dimension has no printed tolerance; ±0.30 mm is assumed for it. | Calculated/assumed |
| Anything measured on a real jack or plug | **Pending.** Nothing has been measured. |

## How the drawing was read

The drawing is a raster image, so values were read from a 600 dpi render.

- The "10.15 ±0.3" signal-to-tab dimension ends at the tab centre.
- The bottom-view "8" runs from the tab's rear edge (the edge nearer the signal pin) to the front face.
- Face distance from the signal pin = 10.15 − 0.60 + 8 = **17.55 mm** nominal. This agrees with the overall length (19 ±0.5) minus about 1.5 mm behind the pin, and with the A0.7 review.
- The housing body is 15 ±0.3 mm long and starts about 2.55 mm in front of the pin, which matches the footprint's F.Fab body (−2.54 to −17.53 mm).
- The front view shows a square housing, 6.4 ±0.3 mm wide and about the same height, so the pin axis sits about 3.2 mm above the board.
- "4 ±0.3" is the tail length below the seating plane.

## Footprint fit, worst case

| Feature | Drawing | RC1 footprint (all 8 jacks) | Worst case | Result |
| --- | --- | --- | --- | --- |
| Signal pin to tab centre | 10.15 ±0.30 | 10.16 | Offset ≤ 0.31, plus pin play 0.205, = 0.52. Slot X play is 1.28 | Fits |
| Tab spacing | 5.00 ±0.20 | 5.08 | Offset ≤ 0.14 per tab. Slot Y play is 0.70 | Fits |
| Tab section (T-pin 5.5 × 1.2 × 0.5) | 1.2 ±0.1 × 0.5 ±0.05 | Oval slot 4.2 × 2.1 drill, 5.0 × 2.9 land | Largest tab 1.30 × 0.55 in smallest finished slot 4.05 × 1.95 | Fits |
| Signal pin | Ø1.5 +0.11/−0 | Ø2.1 drill, Ø3.1 land | 1.61 pin in a 2.02 finished hole: 0.205 radial clearance | Fits |
| Tail below seat | 4 ±0.3 | 1.6 mm board | 2.1–2.9 mm below the bottom copper | OK. Tails may be trimmed |
| Housing width | 6.4 ±0.3 | F.Fab 6.35; courtyard ±4.05 | 6.7 max, plus ±0.15 placement | Inside the courtyard |
| Rear bend cover | about 1.6 behind the pin, plus length tolerance | Courtyard +2.2 | — | Fits |
| Face vs board edge | 17.55 from the pin | Pin 17.026 from the outline | Overhang +0.52 nominal, −0.13 to +1.17 | Same as A0.7. Check on the bench |
| Nose / bore / pin recess | Ø6.3 ±0.2 / Ø4.6 ±0.2 / 2.0 ±0.5 | — | Bore min 4.4 | Sets the plug check below |

## Board-level checks (saved RC1 PCB)

- J1–J6, J9 and J10 are all at x = 67.026 mm on F.Cu, rotation 0°, with an 11.000 mm pitch. Drills are 2.1 mm and 4.2 × 2.1 mm, matching the library footprint.
- No other pad and no via lies inside any jack's worst-case housing envelope (6.7 mm plus placement, face to rear cover).
- The end jacks clear the H1 and H4 standoff hex by 0.525 mm (5.5 mm across flats, 3.475 mm corner radius including the 0.30 mm allowance), as in the A0.7 handoff.
- Neighbouring housings are at least 4.00 mm apart and noses at least 4.20 mm apart, worst case including placement.
- Stack: lower jack top 6.70 mm max, upper jack tail 2.86 mm max (thinnest board). This leaves 2.44 mm clearance at a 12.0 mm standoff and 2.24 mm at 11.8 mm.

## Assembly finding: jack twist

The slots are about 1.6 mm wider than the 0.5 mm tabs. Before soldering, a jack can rotate about its signal pin by up to about 6° with nominal parts, or 4.3° with the tightest-tolerance parts. That moves its face sideways by up to ±1.9 mm. Two neighbours twisted toward each other would shrink the 11 mm plug spacing to about 7 mm at the faces.

This is an assembly control, not a footprint defect. Press a steel ruler flat against all eight front faces, tack one tab of each jack, check, then solder the rest. A tighter slot would trade this for interference risk at the fabricator's ±0.15 mm slot tolerance and would change copper, so it is not justified.

## Plug compatibility: eBay H88222-1.5 leads

- **Jack side (vendor drawing).** The Sinelink jack is the panel side of DIN 42802: a male 1.5 mm pin, recessed 2.0 ±0.5 mm, in a Ø4.6 ±0.2 mm bore. It mates with a female DIN 42802 touch-proof leadwire plug.
- **Leads (conversation-reported).** eBay item 358524765445: model H88222-1.5, gold-plated copper cups, "DIN 1.5 mm" connectors, 150 cm soft TPU cable, two sets of 10. eBay refused automated access, so the listing was not read in this review.
- **Assumed.** "DIN 1.5 mm" means the standard female DIN 42802 touch-proof plug. Comparable gold-cup leads describe theirs as "1.5 mm female DIN 42802 touchproof" (Greentek, Natus/Grass, Besdata). This listing's plug geometry is not confirmed.
- **Count.** 20 leads cover the 14 needed for 12 channels plus REF and BIAS, with 6 spare.

**Must be measured in V-07** (two jacks in an 11 mm jig, then both rows at the minimum stack pitch):

1. The plug sleeve enters the bore fully. Its OD must be ≤ 4.4 mm, the minimum bore.
2. The contact reaches a pin recessed up to 2.5 mm, and retention feels firm.
3. The grip or boot is at most 10.6 mm wide and 12.84 mm tall, and neighbouring plugs do not touch.
4. The plug shoulder is not stopped by the board edge. In the worst case the face can sit 0.13 mm behind the edge.
5. There is continuity from the cup to the signal tail, and none to either retention tab.

Electrodes stay off people. The system remains bench-only until the full electrical safety validation is complete.

## Not done

No PCB, footprint, BOM CSV or `parts-a08.json` edit. No order, cart action, login or seller contact. No physical measurement.
