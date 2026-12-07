# A0.6 handoff: two ADS1299-6, 12 EEG channels

Owner brief: [A0_6_MISSION.md](A0_6_MISSION.md). Decisions: [A0_6_ARCHITECTURE.md](A0_6_ARCHITECTURE.md).
Routing: [A0_6_ROUTING.md](A0_6_ROUTING.md). Bench: [A0_6_BENCH_PLAN.md](A0_6_BENCH_PLAN.md).
Run history: [A0_6_RUN_PLAN.md](A0_6_RUN_PLAN.md). Board review of 2026-12-07:
[A0_6_BOARD_REVIEW.md](A0_6_BOARD_REVIEW.md).

**Safety.** This is a bench prototype. The shared-ground buffers give no galvanic
isolation. Keep electrodes off people on this assembly. Before any body contact, all
controller power, ground and signals must disconnect before USB can mate, and a
connected plug must block docking. That carrier, a whole-system fault and leakage
review, and bench measurements are all still pending (AGENTS.md).

## Verdicts

<!-- M6-VERDICTS -->
These are engineering verdicts on the saved design. None of them authorises a
purchase, an upload or powered work; each of those still needs Kamen's decision.

**Component ordering: conditional GO.**
- Nothing in the electrical design blocks it (review E).
- The C15 part-number and DNP findings are closed (E-01, E-02, L-03).
- Before buying, settle "Before I order" items 1–3: plug fit at 10 mm, the J11 hole and the P4 pad table. Each can change a connector or the harness.
- Recheck stock and lifecycle of `ADS1299-6PAG` and the SiT8008 on the day.
- Buy the C0G trim stock and the bench items outside the BOM with the parts.

**Bare-board fabrication: GO for supplier CAM review and a quote. Order boards only after "Before I order" items 1, 2 and 4.**
- Review R's blocker (R-01, vias in pads) is fixed in `0397714` and checked on both the board and the Gerbers [repo].
- Re-review R2 of `ad72048` recommends releasing the package for supplier CAM review. Its one medium finding, missing jack labels on the drawing, is fixed in `3053d28`, which changed no copper.
- The two vias that R2 accepted inside resistor pads (R41.2, R141.2) were moved out in the 2026-12-07 board review (K-04, K-05). That review also straightened six detoured electrode links, turned three mirrored parts, removed stray track pieces and added silkscreen labels (K-01 to K-08). Its copper is in `9e5e2a6`. Re-review R3 of that commit said "release with fixes"; its three findings (ambiguous labels, the R32 wording, one via's mask margin) were fixed afterwards, as recorded in the board review.
- Plug fit and the J11 hole can change footprints, so settle them before paying for boards. The fabricator check covers current capabilities, the quote and the stack-up.
- Uploading the package is Kamen's decision.

**First bench power-up, electrodes disconnected: GO with conditions.**
- Follow [the bench plan](A0_6_BENCH_PLAN.md) in order: §0 before soldering (including 0.6, the SW1 shunt), the §1 unpowered checks (including 1.11 and 1.12), then §2 from a current-limited supply with J11 open and every jack and J17 empty.
- Connect the controller only at §3, under the P4 power and ground rule, after the §3.0a back-feed and §3.0b ramp checks.
- No electrode and no person at any step.

**Synchronized 12-channel acquisition: supported by the design, not demonstrated.**
- Both devices share the 2.048 MHz clock, START, RESET and PWDN, and each has its own CS and DRDY line (architecture §B2, §B3, §F).
- The evidence must come from the bench: §4 register read-back on both devices, §5.4 DRDY agreement, the §6.6 external step seen on CH1 (U1) and CH7 (U6) together, and the §11 streaming-integrity run.
- These need an A0.6 firmware build. None was written or flashed in this run.

## What was delivered

| Item | Location | Evidence |
| --- | --- | --- |
| Architecture record, 30 review findings dispositioned | `docs/A0_6_ARCHITECTURE.md`, `docs/reviews/a0.6-architecture-a15266b/` | three independent reviews (Milestone 1) |
| Schematic (6 sheets), ERC, netlist | `hardware-a0.6/kicad/*.kicad_sch`, `validation/erc-a06.rpt`, `validation/neuronic_a06.net.xml` | ERC 0 [repo]; netlist checks 504/504 [repo]; second-agent pin and pad-map check 128/128 (`docs/reviews/a0.6-m2-pin-padmap-2f52e2b/`) |
| BOM | `hardware-a0.6/bom/bom-a06-review.csv` | 181 fitted positions, 35 distinct fitted MPNs (R32 3.3k added one, review E2-08); R72 and C15 DNP (C15's 10 pF part kept as trim stock); catalog, BOM, netlist and PCB reconciliation 1138/1138 [repo] |
| Routed board, 90 × 142 mm, 4 layers | `hardware-a0.6/kicad/neuronic_a06.kicad_pcb` | parity DRC 0/0/0/0, routing checks 10/10 with no via-in-pad exceptions (removed by board review K-04, K-05), all recorded JLCPCB limits met [repo] |
| Fabrication and assembly package | `hardware-a0.6/fabrication/A0.6/` | assembly drawing with enlarged detail pages; manifest verified (source hashes equal the Git blobs), Gerbonara re-read and Gerber via-in-mask check passed [repo] |
| Bench plan, electrodes disconnected | `docs/A0_6_BENCH_PLAN.md` | numeric pass criteria; all results [pending] |
| Firmware handoff (documentation only) | `docs/A0_6_ARCHITECTURE.md` §F, `hardware-a0.6/interface-a06.json` | no firmware was written or flashed in this run |
| Board review of 2026-12-07 | `docs/A0_6_BOARD_REVIEW.md`, `docs/reviews/a0.6-m7-4290737/`, `docs/reviews/a0.6-r3-9e5e2a6/` | 11 layout findings (K), 11 electrical findings (E2) and 3 re-review findings (R3); fixes in `9e5e2a6`, the R3 commit and the documents |
| A0.5 preserved | `hardware-a0.6/validation/a05-preservation.json` | 134 files identical to `2cc0529` [repo] |

## Before I order

Nothing has been ordered, carted, uploaded or submitted. Before any purchase:

1. **Plug fit at 10 mm pitch** (review c A06-R6): put a caliper on the real Sino-k
   SGE117DN plug grip, or test a coupon or printed jig, before ordering boards.
2. **J11 2 × 7 header hole** (A06-R5): confirm 1.10 mm on the Würth 613014 drawing.
3. **P4 header pad numbers** (A06-R3): build the harness from a pad table checked
   on the physical ESP32-P4-WIFI6-DB, with a full continuity test before mating.
4. **Fabricator:** re-read JLCPCB's current capabilities. Get a quote, because the
   board is over 100 × 100 mm. Confirm the JLC04161H-7628 stack-up (the REF and
   bias estimates assume it), and choose ENIG or lead-free HASL for the 0.5 mm-pitch ADCs.
5. **Bench items outside the BOM** (review E-13): JST XH 3-pin housing and crimps for J17, a phototransistor for the marker, the touchproof plugs (Sino-k `SGE117DN`) for the fixtures, the J11 harness parts with its P4 end, the 6 × AA pack and holder, and a 2.54 mm jumper shunt (or a wired switch) for SW1, which is only a bare 2-pin header in the BOM (review E2-11).
6. **Parts:** `ADS1299-6PAG` (tray; Mouser 389 in stock on 2026-12-06 [conv]),
   `SIT8008BI-33-33E-2.048000` (DigiKey DE 7,891 on 2026-12-07 [conv]); recheck
   stock and lifecycle on the day. Buy C15's 10 pF C0G part although it is DNP
   (trim stock), plus C0G 0805 4.7 pF, 15 pF and 22 pF and one 220 pF C0G 1 %
   for the REF match (bench §7).
7. **Supplier CAM review** of the bare-board package before paying. No via drill
   lies inside a pad opening any more (`check_cam_via_mask_a06.py`). Ask JLCPCB to
   confirm, with their registration and drill tolerance, the 15 tented vias whose
   drill edge is close to an SMD pad opening (`pad_to_mask_clearance` is 0): 13
   same-net vias from review R2-02 at 0.018–0.140 mm, and the SPI_SCLK via at R41.2
   (0.145 mm) and the ADS_CS2_N via at R141.2 (0.150 mm) (re-review R3-03, routing
   record). If they decline, the fallback is a per-pad mask expansion or a via move in
   a later layout pass.

## Harness (review c A06-R8)

J11 is a shrouded 2 × 7, 2.54 mm header. Pad numbers follow the J11 footprint
(pad 1 square). Pin 2 is the key: the pad is isolated, the post is removed and the
socket cavity is blocked. Signals and defaults are in architecture §B5; the
machine-readable contract is `hardware-a0.6/interface-a06.json`.

```
J11 pin   net                 P4 GPIO     P4 header pad
  1       GND                 GND         verify on the board (A06-R3)
  2       KEY (no wire)       -           -
  3       HOST_SPI_SCLK       20          verify
  4       HOST_SPI_MOSI       21          verify
  5       HOST_SPI_MISO       22          verify (pull-down in firmware)
  6       HOST_ADS_CS1_N      23          verify
  7       HOST_ADS_DRDY1_N    28          verify (pull-down in firmware)
  8       HOST_ADS_RESET_N    29          verify
  9       HOST_ADS_START      30          verify
 10       HOST_ADS_PWDN_N     31          verify
 11       HOST_3V3            P4 3V3      verify (buffers' VCCA only)
 12       IF_EN               32          verify
 13       HOST_ADS_CS2_N      33          verify
 14       HOST_ADS_DRDY2_N    49          verify (pull-down in firmware)
```

Inspect the finished cable against this table and do a pin-to-pin continuity test
(and a test for shorts between neighbouring pins) before mating it with either board.

## Firmware and recorder

The board needs an A0.6 build: two devices on CS1/CS2, ID `0x1D`, 21 bytes per device
per conversion, a shared START edge, both DRDY lines, and the two-device recovery
(architecture §F). Start-up writes CONFIG3 `0xE8` and waits 1 s for the reference
(§F step 7), then reads the supplies through MVDD on both devices at gain 1 with a
per-device correction (step 8, reviews E2-01 and E2-02), and reads the marker as status-word
bit 0 (`GPIO1`, mask `0x01` of byte 2). `CONFIG1 = 0x96` has DAISY_EN = 0, which the
register map defines as daisy-chain mode; with DAISY_IN grounded the 21-byte read holds. Bias and lead-off stay disabled by default. The raw recorder must
keep signed codes, both status words, counters and the configuration per epoch.
Nothing was implemented or flashed in this run.

## Milestone 6 review dispositions

Two read-only reviews of `ff20502`, kept verbatim in
`docs/reviews/a0.6-m6-ff20502/`: **L** (PCB, layout and CAM; GPT-6.1 Terra) and
**E** (schematic, electrical, bench plan and firmware handoff; Sonnet 5.5). Neither
found a blocker or a high-severity issue. Every finding was accepted; none was
rejected. Because the fixes changed copper, a focused re-review **R** of `f21fc47`
(GPT-6.1 Terra) checked the layout fixes; its result is below the table.

| ID | Severity | Finding (short) | Disposition | Where |
| --- | --- | --- | --- | --- |
| L-01 | medium | One AVDD via failure could isolate the input-clamp branch from the bleeds; the F-09 cut test checked only "any ADC AVDD pad" | **Fixed.** 7 twin AVDD vias; the cut test runs per pad: 51 pads, 15 vias, no single-via cut | `c126873`, routing record |
| L-02 | medium | 13.8 mm of B.Cu SPI_MOSI stacked over In2 ADS_PWDN_N | **Fixed.** MOSI moved over the In2 pour; new check 9 (no fast net stacked > 2 mm) also moved HOST_ADS_RESET_N off HOST_ADS_CS1_N at J11 | `c55242f`, routing record |
| L-03 | medium | C15 "leave off" in notes but fitted in placement and BOM | **Fixed.** C15 DNP in schematic, catalog, BOMs, board, placement and drawing; part kept as trim stock | `3886f78`, `f21fc47` |
| L-04 | low | Assembly drawing too small and pale | **Fixed.** New drawing: whole board plus four enlarged detail pages, pin-1 dots, DNP crosses | `f21fc47` |
| L-05 | low | 0.12 mm library silkscreen strokes | **Fixed.** 501 strokes raised to 0.15 mm on board and library | `f21fc47` |
| L (open item) | — | ADS_START In2 run at x = 102.851 mm | **Accepted** (reviewer and author): static during acquisition, 4.85 mm from the input region, bounded in check 5 | routing record |
| L (open item) | — | AVDD and REF cross under the BIASINV_U6 guard | **Accepted for the bench prototype**, conditional on bench §10.4 (BIASOUT and noise with acquisition running) | bench §10.4 |
| E-01 | medium | C15 MPN `C0805C100D5GACTU` uses a tolerance code KEMET lists only below 10 pF | **Fixed.** `C0805C100J5GACTU` (±5 % = ±0.5 pF) in all five sources; stock not checked | `22cce3e` |
| E-02 | medium | C15 fitted in the BOM at `ff20502`; sheet text said "10 pF fitted" | **Closed.** Sheet text corrected in `3886f78`; the re-plotted package lists C15 DNP (placement 181 rows, both BOMs) | fabrication README |
| E-03 | medium | Bench §5.5 cannot prove cross-device sync | **Fixed.** §5.5 is per device; new §5.7 applies one external step to CH1 (U1) and CH7 (U6) | bench §5.5, §5.7 |
| E-04 | medium | Bench plan silent on P4 power and ground | **Fixed.** New rule: USB only with every jack and J17 empty; from §6 the P4 runs from its own battery or isolated 5 V; record earthed instruments | bench rules |
| E-05 | medium | No bench step for back-feed and ramps | **Fixed.** §3.0a host-only back-feed, §3.0b turn-on ramp, §11.2 decay capture | bench §3, §11 |
| E-06 | low | AVDD − DVDD may dip below −2.1 V on the ramp | **Fixed as a measurement** in §3.0b (record the worst value; refer below −2.1 V) | bench §3.0b |
| E-07 | low–medium | 2 × 22 µF on each VREFP may need ~0.7 s, against a 500 ms wait | **Fixed.** Bench §5.2 passes below 1 s; firmware waits 1 s until measured | bench §5.2, architecture §F step 9 |
| E-08 | low | Bench windows: 3.2, 5.5, 2.7, 2.8, 1.4 | **Fixed.** ±50 ppm plus counter uncertainty; ±2 % around 1.875 mV; 2.7 record-only; 2.8 raises to 10.2 V; 1.4 names the meter range | bench plan |
| E-09 | low | DAISY_EN meaning, MVDD mapping, GPIO1 bit not stated | **Fixed.** Register-map meaning (0 = daisy-chain) stated and checked against SBAS499C; MVDD mapping, gain 1 and formula on both devices; GPIO1 = status bit 0 | architecture §F, handoff firmware notes |
| E-10 | low | Handoff untracked; trim-stock lists differ; mission says "photodiode" | **Fixed / noted.** Handoff committed; both lists now 4.7, 10, 15, 22 pF. The mission file is the owner's brief and is left as written; the design uses a **phototransistor** (architecture §E) | this file, bench §7 |
| E-11 | low | J17 pin 1 rests on D15 and R73; marker thresholds have little margin | **Accepted, bench only.** No copper change; J17 stays "BENCH ONLY"; §8.1 requires ≥ 45 µA on white and new §8.1b tests room light on black | bench §8 |
| E-12 | note | Output capacitance and F1 scope not tabulated | **Fixed.** AVDD 36.9 µF and DVDD 9.4 µF nominal, within TPS7A24's 1–100 µF; F1 protects only this board's regulators, and the P4 needs its own protected branch (carrier, pending) | architecture §D |
| E-13 | note | Bench items missing from the order list | **Fixed.** Added to "Before I order" item 5 | this file |

Re-review R of `f21fc47` (GPT-6.1 Terra, verbatim in
`docs/reviews/a0.6-m6-f21fc47/`) confirmed L-02, L-03 and L-05 closed and L-01 and
L-04 partly closed. Its verdict was to hold bare-board fabrication until R-01 was fixed.
All four findings were accepted and fixed in `0397714`:

<!-- M6-REREVIEW -->
| ID | Severity | Finding (short) | Disposition | Where |
| --- | --- | --- | --- | --- |
| R-01 | high | Two L-01 twin vias have their drills inside the C31.1 and C131.1 AVDD pad openings (solder wicking) | **Fixed, and widened.** A whole-board scan found 9 vias with the drill inside an SMD mask opening: the 2 twins and 7 from the router (A0.5 has 10). Both twins were placed again outside every opening, and 5 router vias were moved out. `maze_a06.py` now rejects any position whose via ring reaches an opening. New routing check 10 fails on any via drill in an opening; on `4977e6b` it lists 7. Two exceptions are listed by name (R41.2 SPI_SCLK, R141.2 ADS_CS2_N): each is enclosed by other copper, so a move needs re-routing; bench step 0.5 fills them with solder before assembly. A Gerber-level check finds 9 on the old package and the same 2 on the new one. The AVDD cut test still passes | `0397714`, routing record "Vias in pads", bench 0.5 |
| R-02 | low | The via at (134.93, 139.10) alone feeds TP5; the cut test excluded test points | **Fixed with redundancy.** TP5's branch has a second via, and the cut test now includes test points: 52 pads, 16 vias, no single-via cut. On `4977e6b` the test lists the TP5 via | `0397714` |
| R-03 | low | Detail pages clip some references; DNP crosses obscure the C15 and R72 labels | **Fixed.** The cross is drawn under an opaque label with "DNP" beside the part. A part cut by a page edge is drawn faded and unlabelled; it is labelled whole on page 1. That was not yet true for the 14 jacks; R2-01 below fixed it | `0397714` |
| R-04 | low | Manifest board hash matches CRLF working bytes, not the Git blob | **Fixed.** Source hashes are of LF-normalised bytes (the Git blob), and the manifest states this; all 8 match `git show HEAD:<path>` | `0397714`, fabrication README |

Because R-01 and R-02 changed copper again, a second focused re-review **R2** of
`0397714` checks those changes:

<!-- M6-REREVIEW2 -->
R2 (GPT-6.1 Terra, verbatim in `docs/reviews/a0.6-m6-ad72048/`) closed R-01 (with the
two exceptions), R-02 and R-04, and closed R-03 only in part. Its verdict was to
release the bare-board package for supplier CAM review.

| ID | Severity | Finding (short) | Disposition | Where |
| --- | --- | --- | --- | --- |
| R2-01 | medium | Page 1 of the drawing lacked all 14 jack references. Their bodies reach x = 48.97 mm, past the page bound of 49 mm, so the R-03 fix treated them as cut | **Fixed.** Page 1 starts at x = 48 mm. The generator now refuses to write the drawing if page 1 lacks any reference; with the old bound it refuses and lists the 14 jacks. Text extraction shows 189 of 189 references on page 1 of the packaged PDF | `3053d28` |
| R2-02 | low | R41.2 and R141.2 keep drilled holes in their pads, and a fillet alone does not prove the joint. Separately, 13 other via rings meet front-mask openings with the drill outside | **Accepted for the prototype, with checks.** Bench step 0.5 fills the vias with solder and 1.1 inspects the fillet. New step 1.11 measures through each resistor and its joints to the ADC pins (32–35 Ω) and to GND (> 1 kΩ). §4 read-back exercises both nets; record any rework. The 13 partly exposed rings keep their drills tented; they are listed in the routing record. Moving the two vias needs a re-route, left for a later layout pass | `3053d28`, bench 0.5, 1.11 |
| R2-03 | note | Two move stubs overlap same-net tracks (0.50 mm on F.Cu at R44.2, 0.70 mm on B.Cu on the BUF_SPI_SCLK route) | **Accepted.** Left in place, since changing them would change copper and need another re-review; merge them in a later routing cleanup | routing record |

No copper or connectivity changed after R2; only the drawing, the bench plan and the
records did. Milestone 6 is closed.

## Board review of 2026-12-07

After Milestone 7, Kamen reported that the board looked wrong in KiCad. The review that
followed found 11 layout issues (K-01 to K-11) and commissioned an independent
electrical review (E2-01 to E2-11, verbatim in `docs/reviews/a0.6-m7-4290737/`). Every
finding, its disposition and the checks are in [A0_6_BOARD_REVIEW.md](A0_6_BOARD_REVIEW.md).
In short:

- K-04 and K-05 supersede R2-02: neither via remains in a pad, and bench step 0.5 is now
  a check that no drill lies in either pad.
- K-06 closes R2-03: no same-net overlaps remain.
- E2-08 changed one part: R32 is 3.3 kΩ (`RC0805FR-073K3L`).
- E2-01 reordered the firmware start-up in architecture §F, and the other E2 findings
  changed the bench plan.
- Re-review R3 of `9e5e2a6` (verbatim in `docs/reviews/a0.6-r3-9e5e2a6/`): the reference
  labels were placed again so that each sits clearly nearest its own part (R3-01), the
  R32 start-up low is now described as typical rather than guaranteed (R3-02), and the
  R41 via moved for more mask margin, with the fabricator asked to confirm the remaining
  margins (R3-03, "Before I order" item 7).
- Still open for A0.7: a power-good signal (E2-02), J17 pin 1 negative-fault protection
  (E2-07), any shutdown discharge path the bench shows is needed (E2-03), and a PWDN
  default that does not depend on Y1's OE pull-up (R3-02).

## Reproduce the checks

```powershell
$py = "C:/Program Files/KiCad/10.0/bin/python.exe"
& $py hardware-a0.6/tools/check_a05_preserved.py
& $py hardware-a0.6/tools/check_routing_a06.py
& $py hardware-a0.6/tools/check_jlc_a06.py
& $py hardware-a0.6/tools/check_a06_netlist.py
& $py hardware-a0.6/tools/check_bom_a06.py
python hardware-a0.6/tools/export_fab_a06.py       # system Python with matplotlib; re-plots; refuses unless parity DRC is clean
# on an extracted copy of the bare-board ZIP, with gerbonara==1.6.3 and pymupdf:
python -I hardware-a0.6/fabrication/A0.6/verify_cam.py <folder>
python -I hardware-a0.6/tools/check_cam_via_mask_a06.py <folder> <scratch folder>
```

DRC belongs on a copy of `hardware-a0.6/kicad` (see the routing record). Several
tools rewrite tracked files under `hardware-a0.6/validation` and `fabrication`; for a
read-only review, run them in a disposable copy.

## Integration

This branch changes only `hardware-a0.6/` and `docs/` (the A0.6 records, the review
records under `docs/reviews/`, and short A0.6 entries in `docs/STATUS.md`,
`docs/DECISIONS.md` and `docs/CONTEXT.md` added at the board review);
`check_a05_preserved.py` confirms that nothing outside those changed.
