<!-- Provenance: Milestone 6 review L (PCB, layout and CAM), delegated through T3
delegate_task to GPT-6.1 Terra (Codex, reasoning effort xhigh), task
…7993d1b2-8975-47ab-9982-ec51cde3cdd9, read-only review of commit ff20502, returned
2026-12-07. Saved verbatim below this comment by the scheduled resume session;
dispositions are in docs/A0_6_HANDOFF.md ("Milestone 6 review dispositions"). -->

# A0.6 routed-board review

**Reviewed commit:** `ff20502a117089bd3dde2d5230f7c85a5c1ec463`, branch `a0.6/dual-ads1299-6`. The saved board and fabrication archives were read-only throughout this review.

**Verdict:** hold bare-board fabrication pending **L-01**, which exposes a common via failure in the input-clamp return to the AVDD bleeds. Resolve the assembly-package inconsistency in **L-03** before using the package. Supplier CAM acceptance, physical connector fit, and bench performance remain unverified.

**Checks run**

- KiCad `kicad-cli 10.0.7`: `pcb drc --schematic-parity --severity-all --format json` on a temporary copy. Result: **0 violations, 0 unconnected items, 0 parity findings** under the project settings.
- Repeated DRC on the copy after enabling six normally ignored categories. It reported three `track_not_centered_on_via` warnings; the offsets were approximately 0.2 µm, with no other new findings.
- Gerbonara **1.6.3**: ran the package’s `verify_cam.py` against an extracted temporary copy. It verified the nine X2 Gerbers, layer attributes, 90 × 142 mm profile, drill classes and 28 plated slots. Gerbonara reported its `G90` header-position warning on both drill files.
- KiCad Python / `pcbnew`: inspected saved pads, tracks, vias and filled zones; sampled adjacent-plane coverage beneath outer-layer traces at approximately 0.1 mm intervals; and extended the existing AVDD graph cut check to individual pads.
- Recomputed all manifest source, archive and archive-member SHA-256 hashes: **all matched**. Rendered and inspected the assembly PDF. Read TI ADS1299 **SBAS499C §12.1, p.72**, the routing record, capability record and fabrication notes.

The plane-coverage sampling is a geometric screen, not an impedance or return-current simulation. JLCPCB’s current capabilities were not independently checked online.

## Findings

| ID | Severity | Location | Evidence and consequence | Concrete fix | Copper / connectivity change |
| --- | --- | --- | --- | --- | --- |
| L-01 | **High** | AVDD via **(97.45, 149.70)** and U6 clamp branch; [routing check](C:/Users/MSI/.t3/worktrees/neuronics-eeg/a06-dual-ads1299-6/hardware-a0.6/tools/check_routing_a06.py) | The cut test accepts a path to **any** AVDD pad on each ADC. Extending its graph to individual pads shows that removing this one via disconnects clamp supply pads **D7.2, D8.2 and D11.2–D14.2**, plus U6 pins 19/21/22, from all three bleeds in the external copper graph. The route runs through B.Cu via **(94.90, 169.45)** and onward to the clamp branch. Thus the stated single-via fault intent is not demonstrated for the six U6 input clamps. Resulting device-internal paths and fault voltages are unverified. | Provide a suitably independent AVDD return from the U6 clamp branch to the bleed network, then test **each clamp supply pad** and relevant ADC supply pad against the bleeds for every single via failure. Re-evaluate the fault model for the resulting copper and re-run DRC/CAM. | **Yes** |
| L-02 | **Medium** | `SPI_MOSI`, B.Cu **x = 107.96, y = 140.95–154.75**; `ADS_PWDN_N`, In2.Cu **x ≈ 107.887, y = 141.99–159.21** | About **13.8 mm** of MOSI runs almost directly over the In2 PWDN trace, rather than over the adjacent In2 ground pour. Sampling found **19.45 mm of 32.47 mm** of B.Cu MOSI without In2 GND directly beneath its centerline, including clearances and this overlap. PWDN is normally static, but clock rate alone does not establish edge-return or coupling performance. TI §12.1 calls for good return paths. | Prefer moving MOSI or PWDN so MOSI has continuous nearby ground reference and avoids the broadside overlap. If retained for this prototype, explicitly accept the geometry and measure MOSI/PWDN waveforms and acquisition noise with realistic edge rates. | **Yes** for rerouting; no for a documented, measured waiver |
| L-03 | **Medium** | C15, [fabrication package](C:/Users/MSI/.t3/worktrees/neuronics-eeg/a06-dual-ads1299-6/hardware-a0.6/fabrication/A0.6/README.md) | The notes say **leave C15 off initially**, but `Placement-top.csv` includes C15 and `BOM-by-reference.csv` marks it fitted. An assembler following the CSV can install the 10 pF part, changing the intended first-build reference match. | Mark C15 DNP for the initial build consistently in the placement file, per-reference and grouped BOM, and drawing; retain its MPN as optional trim stock. Regenerate the archive and manifest. | **No** |
| L-04 | **Low** | `Assembly-top.pdf` in the hand-assembly ZIP | The one-page A4 drawing places the board in a small portion of the page; dense component references are small, pale and sometimes overlapping. This makes the drawing difficult to use at the ADC and decoupling clusters. | Export a high-contrast, enlarged assembly drawing, preferably with separate U1 and U6 detail views and clear DNP marks. | **No** |
| L-05 | **Low** | Library footprint silkscreen | The recorded capability check reports **0.12 mm** strokes against its recorded **0.15 mm** JLC limit. The current supplier rule and actual legibility have not been independently verified. | Raise the affected strokes to the confirmed supplier minimum, or obtain a supplier waiver and accept possible loss of legend detail. Replot and check the package if changed. | **No copper**; silkscreen changes |

## Disposition of the five open routing items

| Item | Verdict | Reason |
| --- | --- | --- |
| `ADS_START` at x = 102.851 mm | **Accept** | The saved In2 segment crosses the inherited x = 103 mm boundary by approximately 0.15 mm. It is a static control during acquisition and remains separated from the x ≤ 98 mm input region. This is a bounded layout deviation, not a measured EMI result. |
| AVDD and REF crossings below `BIASINV_U6` | **Accept for the bench prototype, conditional on bias testing** | The B.Cu guard is split into **three** regions by the crossings, but each region has ground stitching vias. The small overlap estimate is plausible as an ideal parallel-plate estimate; fringe coupling and the effect on bias stability remain unmeasured. Test BIASOUT and noise with the clock and acquisition active. |
| F-09 bleed-via cut test | **Change** | The test’s “any ADC AVDD pad” criterion misses the disconnected clamp branch in **L-01**. The original common-failure concern therefore remains open. |
| C15 initially unfitted | **Accept as a first-build choice; change the package** | Zero is the nearest available nonnegative trim to the recorded −4.3 pF nominal calculation. The estimate and actual ADC input capacitances are uncertain, so the common-mode bench null remains necessary. Correct **L-03**. |
| 0.12 mm library silkscreen | **Change or obtain a supplier waiver** | It is below the limit recorded in the capability file. The actual current supplier capability and print quality are pending; see **L-05**. |

## Other checked evidence and limits

- **Planes and guard:** In1.Cu has no signal tracks and one filled ground outline. In2.Cu has two filled ground outlines; the narrow inner region has ground stitching. The B.Cu bias guard has three stitched regions. These observations do not establish high-frequency performance.
- **ADC pad and assembly geometry:** the closest inspected U6 via was approximately **0.062 mm** from the bounding box of its same-net pin 52 pad; it is not via-in-pad. The package calls for tented vias, but solder wicking and actual mask registration remain manufacturing/assembly checks. The DRC enabled for this review found no courtyard-overlap or starved-thermal violations; I did not perform a complete manual acid-trap, sliver or thermal-spoke audit.
- **Decoupling:** U6 has the corresponding U1 capacitor cluster, shifted by 70 mm. I checked placement and net names, but did **not** independently extract every capacitor-to-pin loop or verify all AVDD1/AVSS1 star connections.
- **Mechanical and CAM:** the CAM re-read checked jack pitch, slots, header and mounting-hole positions. J11’s PCB pad 2 is electrically unwired; physical keying of the actual mating harness and plug fit at 10 mm jack pitch remain unverified. Full hand-solderability and actual fabrication tolerances remain pending.
- **Clock and interfaces:** the saved clock and control copper was inspected at inventory level. Clock edge quality, skew at the pins, SPI timing, losses, return-current behavior, and crosstalk are **not physically measured**.
- **Manufacturing:** X2 attributes, drill split, slot encoding and hashes passed the checks above. Fabricator stack-up, finished-hole tolerances, mask registration, finish, current capability limits and CAM acceptance remain pending.

No assembled-board, noise, bias-stability, leakage or fault measurement was available for this revision.
