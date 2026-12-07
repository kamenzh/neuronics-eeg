<!-- Provenance: Milestone 6 second focused re-review R2 (closure of R-01 to R-04, the two
via-in-pad exceptions, regressions), delegated through T3 delegate_task to GPT-6.1 Terra
(Codex, reasoning effort xhigh), task …58ed431f-4e47-427e-9260-d5c783a4b19f, read-only
review of commit ad72048 against 4977e6b, returned 2026-12-07. Saved verbatim below this
comment by the scheduled resume session; dispositions are in docs/A0_6_HANDOFF.md
("Milestone 6 review dispositions", R2 table). -->

**Verdict: Release the bare-board package for supplier CAM review.** The two remaining via-in-pad holes are an assembly risk that can be managed for a hand-built prototype, subject to the stated inspection and electrical checks. Correct the jack labels before using the assembly drawing.

Reviewed commit **`ad72048c4aa2c2d490a392d18e60e02bf8a26b71`**, compared with `4977e6b`. The worktree advanced during the review; all CAD and package checks below used a disposable archive of the requested commit. The worktree remained clean and was not modified.

Checks run:

- **KiCad CLI 10.0.7:** full `pcb drc --schematic-parity --severity-all` on the copied project: **0 violations, 0 unconnected items, 0 parity issues**.
- **KiCad pcbnew 10.0.7 and CLI:** removed each of the **16 AVDD vias** individually on copies and ran DRC; none produced an unconnected item. As a positive control, removing the original TP5 via from `4977e6b` produced one unconnected item. The cut test checks saved-board connectivity, not physical via reliability.
- **pcbnew and Gerbonara 1.6.3:** scanned all **259 vias** against pad openings; independently raster-checked the extracted mask and drills at **1,200 dpi**. Both methods found two exposed drills. An additional ring scan found 15 via rings meeting front-mask openings, including those two.
- Checked the eight declared new or relocated vias and their stubs against saved CAD. Each new via is at least approximately **0.370 mm from the nearest SMD mask opening**, measured center to opening, versus a **0.300 mm via-ring radius**. Sampled In1/In2 GND at radii through 0.4 mm: the seven non-GND vias had antipads; the GND via connected to the planes. DRC found no clearance violations. The changed stubs and overlaps are noted below.
- Ran the repository’s restricted straight-stub `maze_a06.py twin --move --max-r 4` search on copies for both exceptions; it found no candidate for either. This confirms that search result, not that every possible reroute is impossible.
- **Gerbonara 1.6.3:** `verify_cam.py` passed on the extracted bare-board archive. Gerbonara issued its `G90` header-position warning for both drill files.
- **PyMuPDF 2.2:** rendered and visually inspected all five pages of `Assembly-top.pdf`; compared the whole-board page’s extracted references with the PCB footprint references.
- Recomputed SHA-256 for all **8 source Git blobs**, **2 archives**, and all **18 archive members**: all matched the manifest; neither archive had unlisted members.

| Previous finding | Closure | Evidence |
| --- | --- | --- |
| **R-01** | **Closed for the two capacitor holes; exceptions remain** | The C31.1 and C131.1 replacement drills and rings are outside their openings. The only drills found reaching openings are R41.2 at `(114.9559, 87.9811)` and R141.2 at `(115.2625, 118.65)` mm. See R2-02 for the remaining assembly risk and other exposed rings. |
| **R-02** | **Closed for the stated single-via connectivity criterion** | All 16 individual AVDD cuts passed, including both TP5 paths; the old TP5 cut reproduced the disconnection. |
| **R-03** | **Partly closed** | The C15 and R72 labels are readable and detail-edge fragments are suppressed, but the fix removes all 14 electrode-jack references from the drawing; see R2-01. |
| **R-04** | **Closed for this commit and package** | All eight manifest source hashes match Git blob bytes; archive and member hashes match their exact bytes. |

| ID | Severity | Location and evidence | Concrete fix | Copper or connectivity change |
| --- | --- | --- | --- | --- |
| **R2-01** | **Medium** | [Assembly drawing generator](C:/Users/MSI/.t3/worktrees/neuronics-eeg/a06-dual-ads1299-6/hardware-a0.6/tools/assembly_drawing_a06.py) and packaged `Assembly-top.pdf`: page 1 shows **175 of 189** non-board-only references. J1–J10 and J13–J16 are absent from page 1 and from all four detail pages. The [handoff](C:/Users/MSI/.t3/worktrees/neuronics-eeg/a06-dual-ads1299-6/docs/A0_6_HANDOFF.md) says those jacks are labelled on page 1, which the PDF contradicts. | Expand the whole-board drawing bounds or position jack labels within them, regenerate the assembly archive and manifest, and verify all 189 references again. Correct the handoff claim. | **No.** |
| **R2-02** | **Low** | R41.2 and R141.2 retain open drilled holes in their solder pads. Prefilling and hand soldering are reasonable for this prototype, but a visible fillet alone does not establish a sound joint or complete barrel fill. Separately, the ring scan found **13 other rings** intersecting front-mask openings without their nominal drills reaching the openings; for example, the existing AVDD via at `(97.6061, 150.4846)` meets C135.1’s opening. These 13 are not among the eight changed via positions. | Retain the documented pre-tinning step, inspect the joints, and perform continuity and functional register-read checks after assembly; record any rework. Treat this as a prototype assembly exception. For a later layout, reroute the surrounding copper and move both resistor vias fully outside the openings, then repeat DRC and CAM checks. | **No** for the prototype procedure; **yes** for a later via relocation and reroute. |
| **R2-03** | **Note** | Two new stubs overlap existing same-net tracks: approximately **0.495 mm** on F.Cu at the R44.2 RESET route and **0.700 mm** on B.Cu at the BUF_SPI_SCLK route. DRC passes; these overlaps do not establish a connectivity defect. | Optionally merge the overlapping segments during a future routing cleanup and rerun DRC. | **Yes**, track-object geometry; intended connectivity unchanged. |

The restricted search supports the claim that these two vias are boxed in **under that search’s straight-stub and clearance constraints**. It does not prove that a broader reroute cannot move them. I did not exhaustively assess acute angles or every possible same-net geometry, perform supplier DFM acceptance, inspect physical boards or joints, or verify electrical performance, signal integrity, or whole-system safety.
