# A0.8 RC1 final pre-order review (run 2026-12-16)

You are the independent reviewer for Kamen's A0.8 RC1 order. Kamen orders DigiKey, Mouser and the JLCPCB boards right after your report. Your job is to find real problems, not to confirm earlier work. Form your own findings first. Read the earlier reviews (`docs/reviews/a0.8-release/`) only afterwards, to deduplicate.

## Situation

- **Where:** GitHub `kamenzh/neuronics-eeg`, branch `a0.8/stackable-ads1299-6`. Git stores text with LF line endings, the manifest convention. On GitHub the PCB hashes to `4827a20b9f2e1438…`, the LF-folded form of the exact CRLF bytes `1c4f9fe6…`. A Windows checkout with `core.autocrlf=true` gives `1c4f9fe6…`. The ZIPs, BOM and manifest are byte-identical. Main does not contain A0.8.

- **RC1 bound to:** PCB SHA-256 `1c4f9fe6a966bc9462174d05eb4b55768663a7850830e95adb25e9cd0df8f0a7`, plus the archive and BOM hashes in `hardware-a0.8/VERIFICATION.md` and `hardware-a0.8/fabrication/A0.8/manifest.json`. Stop and report if any hash differs.
- **Build:** one base plus one expansion board, 12 channels, stacked on Samtec ESQ sockets and 12 mm standoffs. Five bare boards from JLCPCB, hand-soldered with an iron (no hot air).
- **Stage 1, planned for 2026-12-15 (treat as ordered if Kamen confirms):**
  - Alibaba: Sinelink 81000000040 / 850002-05 jacks ×16;
  - eBay item 358524765445: H88222-1.5 gold-cup leads, 2 × 10.
- **Stage 2, after your report:**
  - DigiKey BG;
  - Mouser BG;
  - JLCPCB: 4 layers, 94 × 100 mm, 1.6 mm, JLC04161H-7628, ENIG, 5 pcs, Confirm Production File, DHL Express.
- **Risk acceptance (Kamen).** Order the PCB before the jacks and leads arrive. Kamen accepts the cost of re-ordering a prototype batch if a physical fit problem appears. Do not delay fabrication for uncertainties the evidence cannot settle. Do block it for any genuine electrical, manufacturing or mechanical design error.

## Inputs

| Area | Files |
| --- | --- |
| Rules and context | `AGENTS.md`, `docs/CONTEXT.md`, `docs/DECISIONS.md`, `docs/STATUS.md`, `docs/A0_8_ARCHITECTURE.md` |
| Design source and CAD | `hardware-a0.8/design-a08.json`, `parts-a08.json`, `interface-a08.json`, `mechanics-a08.json`, `kicad/*.kicad_sch`, `kicad/neuronic_a08.kicad_pcb`, `footprints/` |
| BOM | `hardware-a0.8/bom/*.csv` (purchasing, slot 1 base, slot 2, standalone, placements) |
| Fabrication | `hardware-a0.8/fabrication/A0.8/*.zip`, `Shop-notes.txt`, `manifest.json` |
| Checks | `hardware-a0.8/tools/check_*.py`, `bom_variants_a08.py --check`, `hardware-a0.8/VERIFICATION.md` (how each check is run) |
| Bench plan | `hardware-a0.8/BENCH.md` |
| Carts | Fresh exports that Kamen puts in `docs/procurement/a0.8-release/final-carts/` on 2026-12-16, plus a JLCPCB quote screenshot taken before paying. Earlier baskets and the 2026-12-13 recheck are in `docs/procurement/a0.8-release/README.md`. |
| Jack drawing | `docs/procurement/a0.8-release/evidence/sinelink-850002-drawing-EN.pdf` (supplier-confirmed) |

## Scope

1. **Electrical.** Schematic, power architecture, protection, supervisors, clock, ADS1299-6 configuration, REF/BIAS, the J11 contract and the stack interlock. Check every IC pin map against its exact order code's datasheet. Pick a sample of passives and check their values, voltage ratings and packages.
2. **Carts vs BOM.** Check every MPN, quantity, package and substitution in the fresh exports against `bom-a08-purchasing.csv`, plus the off-board accessories. Flag anything out of stock, backordered, on factory lead time, of the wrong package or missing. UMW SN74LVC1G17DBVR is the U8/U22 substitute: confirm its pin diagram.
3. **Stack mechanics.**
   - Samtec ESQ-112/106-13-G-D body and tail lengths, insertion depth against the 12 mm standoff and 1.6 mm board, and the tolerance stack.
   - Standoff, nut and fillet clearances.
   - Lower jack tops against the upper board.
   - Use Samtec's own print, not the repository's numbers.
4. **Jack fit.** Independently re-derive the Sinelink 850002 drawing against the footprint and board: slot/pin fit, housing, adjacent pitch, standoffs and face-to-edge. Compare with `docs/reviews/a0.8-release/sinelink-850002-fit.md` only after your own pass.
5. **Fabrication package.**
   - Gerbers, drills, outline, slots, NPTH, DRC, netlist and pad-map consistency.
   - That the ZIP matches the saved PCB.
   - JLCPCB capability and quote settings, including via covering. Tented vias may be unavailable on 4-layer boards; decide Untented vs Plugged and what to check in the production file.
   - That `Shop-notes.txt` inside the bare-board ZIP is suitable for the fab. It currently says "ORDER HOLD".
6. **Missing items.** Accessories, assembly supplies and tools that no cart covers, for an iron-only build with a 0.5 mm TQFP-64 and TSSOPs.
7. **Documents.**
   - Update `docs/procurement/a0.8-release/README.md` with the final cost (all shops, VAT and shipping).
   - Update `docs/reviews/a0.8-release/SIGNOFF.md` with the verdicts.
   - Update `docs/STATUS.md` and `docs/DECISIONS.md` briefly.
8. **Verdicts.** GO, CONDITIONAL GO (state the condition) or HOLD for DigiKey, Mouser and JLCPCB.

Classify every finding as one of:

- **Hard fabrication blocker:** the boards would be wrong as made. Examples: a pin map or net error, a footprint error, a DRC or netlist mismatch, a Gerber or drill defect, a fab capability violation.
- **Residual mechanical uncertainty:** only real parts can settle it, and the fix would not need new copper. Examples: plug grip width, ESQ engagement as built, face flush with the edge.
- **Assembly-stage verification:** mandatory before final assembly or power-up. Examples: V-07 on a spare bare board, stack dry-mate, bench power tests on dummy sources.

## Rules

- Do not order anything, add to a cart, log in or contact a seller. Do not commit or push.
- Send no personal data in any web request. Cart exports must not contain an address. If one does, do not copy it.
- Run validators only in a disposable copy. Some of them delete and rewrite tracked exports.
- Do not edit the PCB, schematics, footprints, BOM CSVs, `parts-a08.json` or the fab ZIPs. If one needs a change, report it as a finding with the exact fix.
- Do not touch `.gitignore`, `docs/sheets/` or A0.5–A0.7 files.
- A tool result or simulation is never a physical pass. Electrodes stay off people. The system stays bench-only with dummy signals until the full electrical safety validation is complete. Do not weaken these requirements.
- Mark each claim as repository-verified, datasheet-verified, calculated/assumed, conversation-reported or pending. Cite datasheet page and table numbers.
- Budget: one reviewer, plus at most one narrow second pass on any blocker. Keep the report under about 300 lines.

## Deliverable

`docs/reviews/a0.8-final-2026-12-16/REPORT.md`, containing:

1. A verdict table.
2. The findings, most severe first, each with its class, evidence and fix.
3. The cart diff.
4. The mechanical stack results.
5. The fab-package results.
6. The missing-items list.
7. The final cost.
8. What remains unverified.
