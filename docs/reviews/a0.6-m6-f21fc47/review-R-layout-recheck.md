<!-- Provenance: Milestone 6 focused re-review R (closure of layout findings L-01 to
L-05 and regressions), delegated through T3 delegate_task to GPT-6.1 Terra (Codex,
reasoning effort xhigh), task …e2fc7a44-09ae-4739-8150-442b6b8fee70, read-only review of
commit f21fc47 against ff20502, returned 2026-12-07. Saved verbatim below this comment
by the scheduled resume session; dispositions are in docs/A0_6_HANDOFF.md ("Milestone 6
review dispositions"). -->

# A0.6 focused layout re-review

**Reviewed:** commit `f21fc47971b811837c3dd9bee0752b67fc5c9ca2`, compared with `ff20502`. The target worktree and fabrication files were read only. All generated boards, reports and extracted archives were placed in a temporary directory.

**Verdict:** Hold bare-board fabrication pending **R-01**: two new AVDD vias place their drilled holes inside capacitor solder pads. The original clamp-branch single-via failure has been addressed, but the stated “every AVDD pad” criterion still excludes TP5.

**Checks actually run**

- KiCad CLI **10.0.7**, on a copied board: `pcb drc --schematic-parity --severity-all --format json`. Result: **0 violations, 0 unconnected items, 0 schematic-parity issues** under the project settings.
- KiCad `pcbnew`, Python **3.11.5**: independently removed each of the 15 AVDD vias in turn from copied boards and ran `pcb drc` on each. As a positive control, removing the original problematic via from `ff20502` produced an unconnected finding. Also compared old and new track/via geometry and footprint pad positions and nets, sampled ground-plane coverage and antipads, and compared board footprint silk stroke signatures with the bundled library.
- Gerbonara **1.6.3**, Python **3.13.14**: ran `verify_cam.py` on the extracted bare-board ZIP. It passed its nine-Gerber, outline, drill, slot, mask and selected connectivity checks. Both drill files produced Gerbonara’s `G90` header-position warning.
- Recomputed manifest hashes for both ZIPs and every listed extracted member. All **20 archive and member hashes** matched. Compared source hashes with Git blobs and working bytes; see **R-04**.
- PyMuPDF and NumPy: rendered and inspected all five assembly PDF pages; compared whole-board reference text with the 189 non-board-only footprints; raster-compared the plotted silk and mask layers at approximately **0.07 mm/pixel**.
- Independently sampled B.Cu MOSI over In2 ground and B.Cu/In2 signal proximity at approximately 0.02–0.025 mm steps.

I read the original [layout review](C:/Users/MSI/.t3/worktrees/neuronics-eeg/a06-dual-ads1299-6/docs/reviews/a0.6-m6-ff20502/review-L-layout.md), the changed routing and assembly scripts, schematic, BOM and package notes. I did not perform a full electromagnetic simulation, exhaustive manual polarity audit, manufacturing acceptance review, or physical measurement.

## Closure of L-01 to L-05

| Finding | Status | Evidence |
| --- | --- | --- |
| **L-01 — AVDD single-via failure** | **Partly closed** | Removing each of 14 vias produced no KiCad unconnected item. Removing the remaining via at **(134.9304, 139.0977) mm** isolated the AVDD test-point branch, TP5; see R-02. The old problematic via at **(97.45, 149.70) mm** now has a parallel route, and the same cut on the old board produced an unconnected finding. The seven added vias have 0.60 mm pads and 0.30 mm drills. Sampling found no In1/In2 GND within 0.49 mm of their centers, and DRC found no clearance violations. Two new vias nevertheless introduce the pad assembly problem in R-01. |
| **L-02 — broadside signal stacking** | **Closed as a layout screen** | Independently sampled MOSI has **8.13 mm of 34.08 mm** B.Cu centerline without In2 GND directly beneath it, compared with 19.45 mm reported in the earlier review. At a 0.3 mm centerline distance, aggregate MOSI/PWDN proximity is approximately **1.47 mm**, and host RESET/CS1 approximately **0.72 mm**. The longest pair was IF_EN/GPIO4_PD at **4.81 mm**. The 0.3 mm/2 mm rule is a useful screening heuristic, not a coupling limit: it omits edge rate, trace width, impedance, operating state and some geometries. IF_EN and GPIO4_PD are normally static, making the remaining stack less concerning during acquisition, but GPIO4 is configurable; startup transitions and any future GPIO switching remain unmeasured. |
| **L-03 — C15 first-build DNP** | **Closed** | C15 is DNP in the schematic, catalog, review BOM and board attribute; it is absent from placement, DNP in both packaged BOMs, crossed on the drawing and described as DNP in polarity notes. The catalog retains **C0805C100D5GACTU** as trim stock. The trim calculation remains an estimate; the bench null is pending. |
| **L-04 — assembly drawing** | **Partly closed** | The five-page drawing is substantially larger and higher contrast. Its whole-board page contains all **189** non-board-only footprint references, with no overlapping reference-text boxes detected there. The inspected U1/U6, C24/C124, Y1 and J11 pin-1 marks agree with their displayed footprint pads and applicable notes. Detail-page clipping and DNP reference obscuration remain; see R-03. I did not independently verify every polarity mark. |
| **L-05 — silkscreen** | **Closed for the checked geometry** | The minimum among **536** inspected footprint silk shapes and visible text strokes was **0.15 mm**. Board and bundled library silk stroke signatures matched for every loaded footprint. Gerber raster comparison found **zero silk/mask-opening overlap pixels** at approximately 0.07 mm/pixel; the bottom silk plot was empty. Subpixel slivers and actual print quality remain unverified. |

## Findings

| ID | Severity | Location and evidence | Concrete fix | Copper or connectivity change |
| --- | --- | --- | --- | --- |
| **R-01** | **High** | New vias at **(95.70, 99.45)** and **(95.70, 169.45) mm** lie inside the respective **C31.1 and C131.1** AVDD solder pads. Each has a 0.30 mm drilled hole within the pad’s plotted mask opening. The general instruction to tent vias cannot cover a hole inside that opening. Solder may wick into the barrel, compromising the capacitor joint; the actual assembly outcome is unmeasured. | Move both vias clear of the pad openings and preserve the redundant connections, then rerun the cut checks, parity DRC and CAM. Alternatively, obtain and specify a fabricator-supported filled and capped via-in-pad process and verify its suitability for this assembly. | **Yes** for relocation; a qualified filled/capped process changes fabrication requirements rather than the intended net connectivity. |
| **R-02** | **Low** | The pre-existing via at **(134.9304, 139.0977) mm** is the sole layer transition for **TP5**, so its removal disconnects that AVDD test point. The author’s cut test explicitly excludes test points. This does not reproduce the original clamp-branch failure, but it means the requested statement that *every* AVDD pad survives any one via failure is false. | Either add an independent TP5 path and include it in the test, or explicitly scope the acceptance criterion to protection and supply pads and document TP5 as a diagnostic exception. | **Yes** for redundancy; **no** for an explicit exception. |
| **R-03** | **Low** | [Assembly drawing generator](C:/Users/MSI/.t3/worktrees/neuronics-eeg/a06-dual-ads1299-6/hardware-a0.6/tools/assembly_drawing_a06.py): detail-page boundaries clip some references, including the jack references on pages 2–3 and partial resistor references at page edges. The red crosses also run through the C15 and R72 labels. The whole-board page and polarity notes provide alternate identification. | Place DNP crosses or labels so the reference remains readable, and adjust detail boundaries or suppress partially clipped labels. Re-export and inspect the pages. | **No.** |
| **R-04** | **Low** | [Manifest](C:/Users/MSI/.t3/worktrees/neuronics-eeg/a06-dual-ads1299-6/hardware-a0.6/fabrication/A0.6/manifest.json): the board source hash matches the CRLF working-file bytes but **not** the LF Git blob at `f21fc47`; the bytes match after line-ending normalization. The other seven source hashes match their Git blobs. All archive and archive-member hashes match. This makes an exact source-hash check dependent on checkout line endings. | Define a canonical byte convention for source hashes, preferably Git blob bytes, and regenerate or annotate the manifest accordingly. | **No.** |

The old/new object comparison found the declared MOSI and RESET reroutes, seven added AVDD vias and their stubs, with no footprint pad-position or pad-net differences. It did **not** establish geometric identity of every refilled-zone polygon or every footprint graphic beyond the checks described above.

At `f21fc47`, the fabrication package passes the stated DRC and CAM checks, and the original high-severity clamp-branch disconnection is addressed for the checked protection and supply network. **Do not release the bare board yet:** resolve the two exposed via-in-pad holes and repeat the relevant checks. Supplier CAM acceptance, stack-up and tolerances, physical assembly, electrical performance, and whole-system safety remain unverified.
