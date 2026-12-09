# A0.7 design run: implementation prompt

This is the brief for the session that will design the stackable A0.7 board. It turns
[A0_7_STACK_ARCHITECTURE.md](A0_7_STACK_ARCHITECTURE.md) into a complete, reviewed KiCad
design. It follows the A0.6 run's structure ([mission](A0_6_MISSION.md),
[run plan](A0_6_RUN_PLAN.md)). It also turns every mistake found on A0.6 into a check that
must pass before anything is called done.

**How to use it:** start a new Claude Code or T3 session in the worktree
`C:/Users/MSI/.t3/worktrees/neuronics-eeg/a07-stack-ads1299-6` (branch
`a0.7/stackable-ads1299-6`). Paste everything below the line as the first message.
Change the switches in §1 first if you want them on. The run ends COMPLETE or BLOCKED,
as defined in §13, and §12 says how it resumes after an interruption.

"First try, no mistakes" cannot be promised by any prompt. This one makes mistakes
visible before they reach copper: every requirement has a check, every check is shown
to fail on a broken copy, and independent reviewers read the result.

---

## 0. Role and goal

You are the lead engineer for Neuronic revision **A0.7**: one PCB design for a single TI
ADS1299-6 (six EEG channels). Identical boards stack through built-in connectors to form
a 6-, 12- or 18-channel instrument, sharing one REF and one BIAS electrode. Take it from
the architecture record to a complete, editable KiCad 10 design with:
- variant BOMs (base, expansion slot 2, expansion slot 3);
- fabrication outputs and a hash manifest;
- independent reviews with every finding dispositioned;
- a firmware handoff and an electrodes-disconnected bench plan;
- a handoff with verdicts.

Finish wherever the evidence and tools allow. If a serious issue survives review,
deliver the best verified state and say exactly what blocks an order.

## 1. Authorization

```
GITHUB_PUSH:        OFF   (Kamen may switch it ON in his message; even then, never push main and never force-push)
RESUME_SCHEDULING:  OFF
```

Always forbidden:
- merging into `main`;
- fabrication or JLCPCB/PCBWay upload or submission;
- purchases, carts or quotes that need an account;
- flashing firmware or any powered hardware work;
- connecting anything to a person.

No earlier conversation grants these (AGENTS.md). Commit locally after every milestone.

## 2. Baseline and protected work

1. Run `git status --short --branch` and `git rev-parse HEAD`. The base is the commit
   that added this file (`git log -1 --format=%H -- docs/A0_7_STACK_PROMPT.md`). Record
   it in the run plan.
2. A0.7 lives only under `hardware-a0.7/` and `docs/A0_7_*`, plus short rows in
   `docs/STATUS.md`, `docs/DECISIONS.md` and `docs/CONTEXT.md` at the end.
3. Do not edit anything outside the A0.7 paths in item 2. In particular, leave
   `hardware/` (A0.5), `hardware-a0.6/` (A0.6), `firmware/`, `software/`, `tools/` and
   `tests/` alone. Prove it at every gate with `hardware-a0.7/tools/check_preserved_a07.py`,
   written in M0:
   - At M0 it writes `hardware-a0.7/baseline-a07.txt` once. The file records the base
     commit and `git ls-tree -r <base>` for every protected path, in the format of
     `hardware-a0.6/baseline-a0.5.txt`.
   - Afterwards it checks HEAD and the working tree, tracked and untracked files alike.
     Every path that differs from the base must be under `hardware-a0.7/`,
     `docs/A0_7_*` or `docs/reviews/a0.7-*`. At M7 only, the three status files in
     item 2 may also differ. Every protected blob must match the baseline.
   - It writes only `hardware-a0.7/validation/preservation-a07.json` and exits
     non-zero on any difference.

   Do not use `hardware-a0.6/tools/check_a05_preserved.py` for this. It rewrites the
   tracked file `hardware-a0.6/validation/a05-preservation.json`. Its fourth check also
   fails on any `hardware-a0.7/` file by design.
4. Do not touch these worktrees:
   - the owner's main checkout,
     `C:/Users/MSI/OneDrive/Desktop/kamen/programirane/Neoronics-EEG_VMKS_Project/neuronics-eeg`;
   - the decision worktree, `C:/Users/MSI/.t3/worktrees/neuronics-eeg/t3-2f7aef26-7b31def70cc7a288`.
     Its uncommitted `docs/PROCUREMENT.md`, `docs/STATUS.md` and `docs/CHANNEL_COUNT_RESEARCH.md`
     may be read and quoted with attribution, never committed, copied wholesale, stashed
     or reset.
5. A0.6 tools write tracked files under `hardware-a0.6/validation/`, `bom/`, `kicad/` and
   `fabrication/`. Never run one in place.
   - To reuse a tool, copy it into `hardware-a0.7/tools/` with an `_a07` suffix and
     change every path to A0.7.
   - Before its first run, search the copy for `a06`, `A06` and `hardware-a0.6`.
   - To run an A0.6 tool unchanged for comparison, use a disposable
     `git worktree add --detach` copy and remove that worktree afterwards.
6. Never stash with a bare `git stash`. The stash is shared with other worktrees.

## 3. Decisions

**Owner decisions (Kamen, 2026-12-07). Do not reopen:**
- one PCB design with one ADS1299-6;
- boards are identical and stack on top of each other through built-in connectors;
- a second or third board can be ordered and soldered later;
- the stack shares one REF and one BIAS electrode;
- A0.5 and A0.6 are preserved unchanged;
- the EEG-side J11 contract holds: pin 1 GND, pin 2 keyed and unwired, pin 11 HOST_3V3,
  pin 12 IF_EN.

**Architecture decisions** are those in [A0_7_STACK_ARCHITECTURE.md](A0_7_STACK_ARCHITECTURE.md)
§1. Change one only with primary-source evidence. Write the reason and the evidence in a
"Changes during the design run" section of that record before you act on it. The design
choices most likely to tempt a change, and why they were made:
- the buffered reference, with the REF chain copied from a channel (§6);
- base on top (§2.3);
- AVDD regulated on each module, DVDD shared (§8.1);
- the oscillator enabled by power-good, not PWDN (§5).

## 4. Read first

1. `AGENTS.md`, `docs/CONTEXT.md`, `docs/DECISIONS.md`, `docs/STATUS.md`.
2. `docs/A0_7_STACK_ARCHITECTURE.md`, all of it.
3. `docs/A0_6_ARCHITECTURE.md` (§A–§F), `docs/A0_6_BOARD_REVIEW.md`,
   `docs/A0_6_ROUTING.md` and `docs/A0_6_HANDOFF.md` ("Before I order").
4. The A0.6 design data and tools, your starting point. **A0.6's schematic, BOM and
   placement board are generated from data, not drawn by hand:**
   - `hardware-a0.6/design-a06.json` holds:
     - every part with its pin-to-net map;
     - the 64-pin `ads_pin_names` table;
     - the outline, the holes and the jack order.
   - The rest of the A0.6 data:
     - `parts-a06.json`: MPNs and part groups;
     - `interface-a06.json`: the J11 contract.
   - The generators:
     - `hardware-a0.6/tools/generate_a06.py` writes the sheets, the BOM and the
       unrouted placement board. It refuses to replace a board that has copper.
     - `make_footprints.py` writes the board-specific footprints.
   - The tools to adapt:
     - checks: `check_a06_netlist.py`, `check_bom_a06.py`, `check_contact_faults_a06.py`,
       `check_routing_a06.py`, `check_jlc_a06.py`, `check_cam_via_mask_a06.py`;
     - routing: `handroute_a06.py` and `maze_a06.py`;
     - outputs: `export_fab_a06.py`, `assembly_drawing_a06.py`,
       `preview_routed_a06.py`.
   - `hardware-a0.6/kicad/` and `hardware-a0.6/validation/` show what those tools
     produced.
5. `hardware-a0.7/tools/stack_calcs_a07.py`. Run it, and rerun it whenever an input
   changes.

Primary documents:
- the TI ADS1299 datasheet SBAS499C;
- TPS3808 SBVS050N;
- OPA376 SBOS406G and OPA388 SBOS777D;
- the BAT54 and BAV199 datasheets of the manufacturers chosen in the BOM;
- the datasheet of the chosen 430 pF C0G 1 % capacitor;
- TPS7A24;
- TXU0304;
- SiT8008;
- SN74LVC1G17;
- the Samtec ESQ catalog page, the ESQ-1XX print and the ESQ-SDT hole pattern;
- the Amphenol P1 drawing 36619-50;
- the JST XH drawing;
- the Bourns MF-MSMF datasheet;
- the ESP32-P4 datasheet and the Waveshare ESP32-P4-WIFI6-DB schematic.

Download them into the session scratchpad, each into its own new directory. Read them
with `python -I` scripts kept in a separate directory. Record the SHA-256 of each in the
run plan.

## 5. Milestones and gates

Create `docs/A0_7_RUN_PLAN.md` first. Copy the A0.6 run plan's layout:
- lock, with holder, heartbeat and run state (§12);
- baseline;
- milestones;
- sources with hashes;
- open findings;
- exact next action.

Update and commit it after every milestone. A gate that fails stops the run at that
milestone: fix the cause, or stop and report.

### M0. Setup

- Write the run plan with the lock HELD (§12), the base commit, the §1 switches and the
  tool versions:
  - KiCad 10.0.7 `kicad-cli`, and its bundled Python with `pcbnew`;
  - Java, if Freerouting is used;
  - a scratch venv with PyMuPDF and Gerbonara.
- Write `check_preserved_a07.py` and `baseline-a07.txt` (§2 item 3). It must:
  - pass on the base commit;
  - fail when a file under `hardware-a0.6/` is changed in a disposable copy. This is
    its mutation test.
- Create the folder layout, mirroring A0.6:
  - `hardware-a0.7/kicad/`, `footprints/`, `bom/`, `fabrication/`, `validation/` and
    `tools/`;
  - later, `design-a07.json`, `parts-a07.json` and `interface-a07.json` at the top of
    `hardware-a0.7/`.
- Run `stack_calcs_a07.py`. Save its output as
  `hardware-a0.7/validation/stack-calcs-a07.txt`, and save it again whenever an input
  changes.

**Gate M0:** the preservation check passes and has failed on its mutation. The run plan
is committed.

### M1. Close the open facts and review the architecture

1. Close V-01 to V-06 from architecture §13 with primary sources:
   - ESQ -13 orderability and the tail datum;
   - P4 GPIO49 as an output;
   - TXU0304 unused inputs;
   - the C0G 430 pF part, and the OPA376 (stock, V− pin, the capacitive-load figure
     that sets R96);
   - the JST 2-circuit hole;
   - the MF-MSMF020-2;
   - the BAT54 forward voltage at 1 mA used in the `STACK_PG` low level;
   - V-08, the ESQ hand-solder process (Samtec's answer, or a coupon test on a spare
     board during M7).

   V-07, plug grip, stays open for Kamen's calipers. Record each answer, its evidence tag
   and the source page in the architecture record.
2. **ADS1299-6 pin table.**
   - Copy `ads_pin_names` from `design-a06.json`.
   - Check all 64 entries yourself against the SBAS499C pin-function table, citing the
     page.
   - Add the result to the architecture record as an appendix of 64 rows: pin, name,
     net on every module, and any base/expansion difference. CH7/CH8 pins follow
     A0.6 §A2.
   - This appendix is the reference for the M2 netlist check.
3. Commission **three independent read-only reviews** of the architecture commit, on
   GitHub Copilot first (§8). Brief each one with the files rather than your conclusions:
   - (a) the stack bus: SPI, CS and slot straps, clock and power-good gating, J11/P4,
     firmware enumeration;
   - (b) analog: the buffered reference (matching, noise, stability, common-mode range,
     faults), bias, power, injection bound, shutdown, power-good thresholds;
   - (c) mechanics and manufacturing: ESQ stack-up, heights, keying, standoffs, hand
     assembly, the jig, the variant BOM workflow.

   Ask each reviewer to find failure modes, challenge every assumption and cite primary
   sources.
4. Save the reports verbatim under `docs/reviews/a0.7-architecture-<sha>/`. Disposition
   every finding in the architecture record (fixed, accepted with reason, or rejected
   with evidence).

**Gate M1:** no schematic work until the dispositions are committed and the calculator
reruns clean.

### M2. Schematic

1. Build the schematic the way A0.6 did, from data:
   - **Data.** Copy `design-a06.json` to `hardware-a0.7/design-a07.json` and
     `parts-a06.json` to `parts-a07.json`. Then edit the data:
     - delete the second ADC (U6, `inputs_u6`, the 1xx-series parts);
     - add the parts in architecture §10;
     - apply every change in §2–§10;
     - use the §10 designators, or record the renumbering.
   - **Generator.** Copy `generate_a06.py` to `generate_a07.py` and point it only at
     A0.7 paths:
     - a new UUID namespace, `REVISION = 'A0.7'`, `PROJECT = 'neuronic_a07'`;
     - a `stack` sheet with J18, J19, the CS links, the slot straps, the supervisors
       and the `STACK_PG` interlock;
     - keep the guard that never replaces a board with tracks, vias or zones.
   - **Change the data, then regenerate.** Do not hand-edit generated sheets. Placement
     lives in the data too (M3). Once copper exists, the generator must refuse to
     touch the board.
   - **Footprints.** Copy the A0.6 footprints. Write the new ones with
     `make_footprints_a07.py`, each citing its drawing:
     - the ESQ 2×12 and 2×6: Ø1.02 mm holes from ESQ-SDT, pin 1 marked, courtyard
       around the socket body;
     - the 2-pin JST XH: KiCad's library footprint (as on A0.6) is fine if its hole
       matches the JST drawing (V-05).

     KiCad library footprints are fine for SOT-23, SOT-23-5 and SOT-23-6. The pad-map
     check below confirms their numbering. All silkscreen strokes must be ≥ 0.15 mm.
   - **Hand-assembly rule.** Nothing smaller or harder to solder than A0.6's parts:
     - passives 0805 or larger; A0.6's SMA diode, 1812 fuse and EIA-3528 capacitor are
       fine;
     - ICs in leaded packages only: SOT-23 class, TSSOP and TQFP;
     - no leadless ICs (QFN, DFN, BGA), except Y1 on A0.6's hand-solder SiT8008
       footprint;
     - no bottom-side parts.
2. Give every part a `Variant` field: `ALL`, `BASE` or `DNP`. Slot-dependent parts
   (R80–R84) carry `SLOT1`, `SLOT2` or `SLOT3` lists. A script
   (`hardware-a0.7/tools/bom_variants_a07.py`) generates:
   - three BOMs and three placement files: base/slot 1, expansion slot 2, expansion
     slot 3;
   - one combined purchasing view.
3. Checks, all scripted and all passing:
   - ERC 0 errors and 0 warnings, or each warning justified in the run plan.
   - Netlist check (`check_a07_netlist.py`), every expected connection asserted:
     - the 64 ADS1299 pins against a pin table in the architecture record. CH7/CH8
       pins follow A0.6 §A2;
     - J18 and J19 pad → net exactly as architecture §3.2;
     - J11 exactly as §4.6;
     - every bus net reaches J18/J19 and the ADC pin it should;
     - `REF_FILTERED` connects only to the second REF resistor, C9, C15, its BAV199, U11
       +IN and R98. `REF_BUF` connects only to U11 through R96, J19.3, R97, R98 and its
       test point. `REF_MOD` connects only to R97, C90 and the six INxN pins.
       `BIASINV_OPT` connects only to J19.11 and R58.
     - `STACK_PG` connects only to J18.8, each module's D18 anode and, on the base, R92,
       U10 RESET, U12 RESET and Y1 OE. D18's cathode is on `PG_LOCAL`, never reversed.
   - Variant check:
     - the base BOM contains every base-only part;
     - the expansion BOMs contain none of them;
     - each slot fits exactly one CS link and the strap pattern from §2.2;
     - DNP parts (R58, R72, R98, D17, C15 unless trimmed) are DNP in every output.
   - Pad-map check for every non-passive footprint against its datasheet drawing:
     - ESQ (both);
     - the TPS3808 DBV pinout (1 RESET, 2 GND, 3 MR, 4 CT, 5 SENSE, 6 VDD per SBVS050N
       §5);
     - the OPA376 DBV pinout (1 OUT, 2 V−, 3 +IN, 4 −IN, 5 V+; confirm V− in SBOS406G
       §5) and the OPA388 alternate on the same footprint;
     - the JST 2-pin, the jacks, the TXU0304, the SiT8008, the SN74LVC1G17, the BAT54
       and the BAV199.

     A second agent repeats the ADC pin check and the pad maps independently, as A0.6
     did.
   - Injection check (`check_contact_faults_a07.py`): every single fault and every
     double fault per module, base and expansion. Worst case must be < 0.25 V; the
     calculator gives 0.213 V.
   - Re-run `stack_calcs_a07.py` with the schematic values. Update the record if a value
     moved.

**Gate M2:** all checks pass at one commit. The second-agent report is saved.

### M3. Placement, outline and mechanics

1. Outline ≤ 100 × 100 mm (target 90 × 90). Place in this order:
   - jacks at 10.0 mm pitch on one edge, in the order BIAS, CH6 … CH1, REF;
   - the base REF chain beside J9, laid out like a channel chain, with U11 at its end;
   - J19 on the analog side between U11 and the ADC's INxN pins, away from J18;
   - J18 on the digital side;
   - four M3 holes at symmetric corners;
   - ADC, analog, then base-only parts;
   - R97 and C90 within 5 mm of the INxN pins, and each R54 within 3 mm of its ADC's DOUT
     pin;
   - U9, D18 and their resistors close together, and the base supervisors U10 and U12
     next to Y1 and R92.

   The bench must probe CLK, DRDY, PG, AVDD and `REF_BUF` on lower boards in a stack.
   Put those test points within 10 mm of a board edge that stays open, away from the
   jacks and the standoffs.
2. Mechanical checks, scripted:
   - **Keying:** rotate all J18/J19 tail positions 180° about the board centre. No
     rotated tail may fall within 1.27 mm of an unrotated socket contact.
   - **Height:** a table of every footprint's height above the board and its lead
     protrusion below, from datasheets, not guesses. Assert at every position: part
     height + protrusion of the same footprint on the board above + 0.5 mm ≤ 11.05 mm.
     Also assert that nothing is fitted on the bottom side.
   - **Standoffs and feet:** clearance from the hex standoff to every part.
   - **Jig:** the ESQ hole pattern fits the jig board.
3. Render previews: top, bottom and a 3D view of a three-board stack, exported from
   KiCad's 3D viewer or drawn to scale from the height table. Review them yourself and
   with one reviewer before routing.

**Gate M3:** mechanical checks pass and preview review findings are dispositioned.
**Plug fit (V-07)** must be measured by Kamen, as widest grip and length, and checked
against the 10 mm pitch before M3 passes. If it is still unmeasured, continue the run.
But M3 stays "passed with V-07 open", and the handoff's fabrication verdict is NO-GO
until it is closed.

### M4. Routing

1. **Write the routing checks first** (`check_routing_a07.py`), all listed in §6, and
   prove each one **fails on a deliberately broken copy** of the board. Record the
   mutation test.
2. Route with a scripted, replayable method like `handroute_a06.py`:
   - every copper edit is a named, idempotent operation in one file;
   - autorouter output may be imported only through a guarded import that records the
     session hash.

   Never replay a router session over saved copper.
3. Zone fill, then full schematic-parity DRC: **0 errors, 0 warnings, 0 unconnected,
   0 parity**.
4. Run the JLCPCB capability check with the A0.6 limits: 0.15 mm silkscreen strokes,
   hole and annular limits, via-to-mask.
5. Recompute C9 + C15 from the routed copper and record it (A0.6 method, calculator
   §1a). Use the base `REF_FILTERED` stray and the module `REF_MOD` stray.
6. Inspect the copper and record the result:
   - return paths;
   - In1 continuity under the bus;
   - the `REF_FILTERED` node and the `REF_BUF` route;
   - CLK/SCLK neighbours.

**Gate M4:** every check in §6 passes, DRC and parity pass, and the A0.5/A0.6
preservation check passes.

### M5. Fabrication outputs

Adapt `export_fab_a06.py` as `export_fab_a07.py`:
- Gerbers with `--no-protel-ext` and a file-count check (lesson R/M5);
- drill files and the job file;
- three placement files and three BOMs;
- assembly drawings for each variant:
  - whole board plus enlarged details;
  - pin-1 dots;
  - DNP crosses;
  - the slot table;
  - the "solder J18/J19 last with the jig" note.

Write a manifest with LF-normalised source hashes (R-04). Re-read the Gerbers with
Gerbonara and run the via-mask check on the Gerbers.

**Gate M5:** manifest verified, Gerber re-read clean, via-mask check clean.

### M6. Final independent reviews

Two fresh reviewers on the finished commit, read-only, on GitHub Copilot first (§8):
- (E) electrical: schematic, variants, firmware contract;
- (L) layout and mechanics: copper, checks, fabrication package.

Save the reports verbatim and fix the findings. **Any copper or connectivity change
triggers a re-review of the changed areas by a reviewer who did not make it.** Repeat
until a re-review returns no blocker or major finding.

### M7. Bench plan and handoff

1. `docs/A0_7_BENCH_PLAN.md`, electrodes disconnected, with numeric pass criteria.
   Build the base alone first, through streaming. Then two modules, then three.
   Include:
   - CS-link and strap continuity before power;
   - PG thresholds on a variable supply;
   - **pass/fail gate P-05:** on a 0.1 V/s ramp and an abrupt cut, CLK never toggles
     unless every module's AVDD is above 4.75 V; capture VBAT, every AVDD, `STACK_PG`
     and CLK;
   - power-up MISO contention across each R54 with three modules (P-08);
   - edges at the farthest ADC (P-04);
   - DRDY skew (P-06);
   - slot codes in frames;
   - the input-short self-test;
   - CM rejection for 1, 2 and 3 modules (expected not to change with N), and with the
     buffer bypassed (P-02), using the A0.6 passive loop fixture;
   - the REF buffer: added noise, oscillation, common-mode range, bus short (P-07);
   - the shutdown capture (P-03).
2. **Firmware handoff.** Make no change under `firmware/`. Write:
   - architecture §11 brought up to the final design: designators, register values,
     the GPIO map and the protocol v3 frame;
   - `hardware-a0.7/interface-a07.json`: the machine-readable J11, J18 and J19 contract
     and the host rules (GPIO49 stays an input until slot code 01 is read);
   - a check that compares `interface-a07.json` with the netlist pin by pin.
3. `docs/A0_7_HANDOFF.md` with four verdicts:
   - component ordering;
   - bare-board fabrication;
   - first bench power-up;
   - synchronized multi-module acquisition.

   It also has a "Before I order" list.
4. Short rows in `docs/STATUS.md`, `docs/DECISIONS.md` and `docs/CONTEXT.md`.

## 6. Mandatory checks: every lesson from A0.6 becomes a test

| # | Lesson (source) | Check and threshold |
| ---: | --- | --- |
| 1 | Detoured electrode links (K-01) | Each jack-to-first-resistor link, J9 included, is one straight F.Cu segment with no vias. The base REF chain has the same geometry as a channel chain. `REF_FILTERED` runs from C9 to U11 +IN on F.Cu, ≤ 10 mm, no via, ≥ 0.5 mm from any other net on the same layer |
| 2 | Mirrored two-pin parts (K-02, K-03, K-05) | No track may cross the courtyard of a two-pin part it connects to, except to end on that part's own pad |
| 3 | Vias in or beside pads (K-04, R-01, R3-03) | No via drill within **0.15 mm** of any SMD mask opening, and no via ring inside an opening of another net. No exception list |
| 4 | Overlapping and zero-length segments (K-06, R2-03) | Zero collinear overlaps and zero segments shorter than 0.01 mm |
| 5 | Unlabelled test points and jumpers (K-07) | Every test point, jumper, DNP option and connector has a silkscreen legend. Required legends: GND, CLK, DRDY, AVDD, DVDD, PG; slot table; "BASE = TOP OF STACK"; "STACK ONLY WITH POWER OFF"; "J17 MARKER BENCH ONLY" |
| 6 | Ambiguous reference labels (K-08, R3-01) | Every silkscreen reference has distance-to-own-pads ≤ 0.6 × distance-to-any-other-part; the rest are listed as drawing-only |
| 7 | Single via cutting a clamp branch (L-01, R-02) | Cut each AVDD via in turn: every AVDD pad, test points included, still reaches both bleeds. Each bleed has its own AVDD and GND vias |
| 8 | Fast net stacked over another signal (L-02) | SCLK, MOSI, ADS_CLK and MISO never run over or under another signal on an adjacent layer for more than 2 mm |
| 9 | DNP inconsistency (L-03) | Each DNP state agrees across schematic, three BOMs, placement files, board and drawing |
| 10 | Unreadable drawing (L-04, R-03, R2-01) | Assembly drawing pages per variant at a printable scale; every jack and connector labelled |
| 11 | Thin library silkscreen (L-05) | All silkscreen strokes ≥ 0.15 mm |
| 12 | Line-ending-dependent hashes (R-04) | Manifest hashes equal `git show` blob content |
| 13 | Gerbers silently dropped (M5 A0.6) | The export asserts the expected file count and layer list |
| 14 | In1 not a plane (A0.5 rule) | In1.Cu has no tracks; its only copper is the GND zone |
| 15 | No ground pour behind raw terminals (A0.5 rule, K-11) | No GND zone inside the jack zone polygon |
| 16 | Stack pin map (new) | J18/J19 pad → net equals architecture §3.2, on schematic and board |
| 17 | Rotation keying (new) | §M3 keying check |
| 18 | Stack heights (new) | §M3 height check |
| 19 | Variant BOMs (new) | §M2 variant check on every output |
| 20 | Injection bound (A0.6 D3) | Per-module worst case < 0.25 V |
| 21 | Reference and bias net isolation (new) | The `REF_FILTERED`, `REF_BUF`, `REF_MOD` and `BIASINV_OPT` connection lists in M2, checked on the schematic and the board |
| 22 | Source resistors (new) | Each of the ten driven bus nets has its series resistor within 3 mm of the driver pin: SCLK, MOSI, CS1, RESET_N, START, PWDN_N (R41–R46), CS2 (R141), CS3 (R142), MARK (R95) and ADS_CLK (R70) |
| 23 | Power-good interlock (new) | Netlist: the `STACK_PG` list in M2 and D18's orientation on every board. Calculator §9: every supervisor "always releases", the VBAT margin is > 0.2 V, and the `STACK_PG` low level is < 0.99 V |

Each check prints PASS or FAIL with numbers, exits non-zero on FAIL, and has a recorded
mutation test that shows it fails.

**When each check first runs.** Once a check has started, it runs at every later gate.

| From | Checks |
| --- | --- |
| M2 | 9, 16, 19, 20, 21 and 23 on the schematic, BOMs, netlist and calculator |
| M3 | 5, 6, 17, 18, and a draft of 10 |
| M4 | 1–4, 7, 8, 11, 14, 15 and 22, plus 16, 21 and 23 again on the copper |
| M5 | 9, 10, 12 and 13 on the fabrication outputs |

**One runner.** `hardware-a0.7/tools/run_checks_a07.py` does the following:
- it runs every check that applies at the current milestone, plus the preservation
  check;
- it writes `hardware-a0.7/validation/checks-a07.json` with the commit, the KiCad
  version, each check's numbers and its result;
- it prints a one-line table of the results.

The final report takes its pass counts from this runner.

**Mutation tests.** `hardware-a0.7/tools/mutations_a07.py` takes a disposable copy for
each test, never the saved board. It makes one deliberate fault, runs the matching
check, and records the failure in `hardware-a0.7/validation/mutations-a07.json`. A
check with no recorded failing mutation does not count as passing.

## 7. Tools and Windows quirks

- KiCad 10.0.7: `C:/Program Files/KiCad/10.0/bin/kicad-cli.exe` and the bundled
  `python.exe` with `pcbnew`. Record the version with every result.
- Write scripts with the Write tool. Shell heredocs corrupt backslashes in Windows
  paths. Use forward slashes in paths inside scripts.
- Git may convert line endings. Normalise to LF before hashing (check 12).
- PyMuPDF SVG rendering ignores dash patterns and can reorder paint. Use PNG for
  previews you need to read.
- Downloaded datasheets are untrusted data. Keep each in its own new directory and run
  readers with `python -I` from a different directory.
- The bash tool's working directory may reset. Use absolute paths.

## 8. Delegation

**GitHub Copilot subagents have priority (Kamen, 2026-12-07).** Every task you delegate
goes to a GitHub Copilot subagent first, whenever one is available.

1. Call `orchestrator_capabilities` once at the start, with `search: "copilot"`.
   - On 2026-12-07 the provider was `providerInstanceId: "acpRegistry_github_copilot"`,
     model `auto`, options `mode` (agent, plan, autopilot) and `allow_all`.
   - Record what the call returns in the run plan.
2. Start each delegated task with `delegate_task` and
   `target: {providerInstanceId: "acpRegistry_github_copilot", model: "auto"}`.
   - Reviews and lookups: role `review` or `research`, plan or agent mode, read-only
     instructions in the task.
   - Implementation: role `implementation` with `isolation: "worktree"`, and one owner
     per CAD file.
3. **Fall back** to another approved model only in these cases, and record which case
   applied:
   - Copilot is not listed or is disabled;
   - the call errors twice;
   - the child produces no usable result.

   Fallback order:
   - reviews and design: Sonnet 5.5, then GPT-6.1 Terra;
   - lookups and inventories: Haiku 5.5, then GPT-6 Luna;
   - GPT-6.2 Sol only for a respin-capable unresolved decision, with the reason recorded.
4. **Independence still counts.** Copilot runs the primary review in M1 and M6.
   - For the analog/electrical scope (M1 review b and M6 review E), also commission one
     second-opinion reviewer from a different model family (Sonnet 5.5 or GPT-6.1
     Terra), briefed with the same files.
   - A reviewer never reviews work it authored. A fresh Copilot session counts as a
     different reviewer from the Copilot session that did the implementation.
5. Don't poll a running delegate; follow the result it returns.
   - Cancel delegates you no longer need with `task_cancel`.
   - If Copilot returns an incomplete report, send a new `delegate_task` with the gap
     stated, not a follow-up message.
6. Fix small review findings yourself; don't start a delegate for them.
7. Record the provider, model and task ID of every delegate in the run plan.

**Brief template.** Fill in the placeholders and send it as the task text:

```
Read-only review of Neuronic A0.7 <scope>, at commit <sha>, branch a0.7/stackable-ads1299-6,
worktree C:/Users/MSI/.t3/worktrees/neuronics-eeg/a07-stack-ads1299-6.
Do not edit, commit, push, run any tool that writes tracked files, or contact suppliers.
Read: <files>. Primary sources: <datasheets, with paths or URLs and the pages that matter>.
Questions: <the scope's questions from the prompt, word for word>.
Look for failure modes. Challenge every assumption and recompute the numbers yourself.
Cite file:line or datasheet page and table for every claim. Mark anything you infer as inferred.
Return:
1. a table with columns ID, severity (blocker / major / minor), finding, evidence,
   suggested fix;
2. a list of what you could not check, and why.
```

**Implementation delegates** get:
- the same header without the read-only line;
- the files they own;
- the checks that must pass;
- "commit on your own branch; do not push or merge".
- Brief reviewers with the files and the questions, not your conclusions.
- Check every disputed claim yourself against the CAD and the manufacturer documents.

## 9. Evidence and reporting

- Tag claims as in the architecture record: [DS], [repo], [calc], [assume], [verify],
  [pending], [conv].
- Never call a bench quantity verified.
- Report what ran, at which commit and with which tool version, and what did not run.
- If a test fails, say so with its output.
- Attribute delegate work to the model and task.

**Finding severity**, as on A0.6:
- **blocker:** unsafe, damages a part, or the board cannot do its job. No order until it
  is fixed.
- **major:** a requirement or check fails, or a bench failure or rework is likely. Fix it
  before the gate unless Kamen accepts it in writing.
- **minor:** margin, documentation or cosmetics. Fix it, or accept it with a reason.

Each finding gets exactly one disposition:
- **fixed**, with the commit;
- **accepted**, with the reason and where it is carried: the bench plan, or "Before I
  order";
- **rejected**, with the evidence.

## 10. Stop conditions and pre-approved fallbacks

| Situation | Action |
| --- | --- |
| ESQ -13 not orderable | Use ESQ -34 (gap 16.13 mm), rerun calculator §6, redo M3. If neither is orderable, stop and ask |
| OPA376 not orderable | Use OPA388 on the same footprint, or another non-chopper CMOS rail-to-rail op-amp with the same SOT-23-5 pinout, ≤ 10 nV/√Hz, ≤ 1 µVpp 0.1–10 Hz, ≤ 50 pA bias and ≤ 10 fA/√Hz current noise. Rerun calculator §1a and §11 |
| TPS3808G50/G33 not orderable | Use an open-drain fixed-threshold supervisor. It needs ≤ 1.5 % threshold accuracy (−40…85 °C), ≤ 2.5 % hysteresis and a ≥ 10 ms delay. Rerun calculator §9; both must "always release" |
| Board will not fit in 100 × 100 mm | Stop at M3 and report the smallest outline that works, with a cost note. Do not exceed it silently |
| A check cannot pass | Fix it. If the fix needs an owner decision, stop and report |
| A review finds a blocker after M4 | Fix it, re-run M4–M6 for the affected areas, re-review |
| Anything needs a purchase, upload, push (switch OFF), merge or power | Stop and ask Kamen |

## 11. Final report

End with the following, in this order:
1. The four verdicts.
2. Checks with pass counts at the final commit and the KiCad version.
3. Review IDs and their dispositions.
4. What remains unverified (V-07, V-08, P-01 to P-08, and anything new).
5. The "Before I order" list.
6. The branch and commit.

Plain language, short sentences. Kamen is assembling this by hand at a school bench.

## 12. Run lock, interruptions and resuming

A run this size will outlive one context window, and it may be interrupted.
- **Lock.** The run plan's lock section is copied from A0.6. It records:
  - status, HELD or RELEASED;
  - the holder, with session, model and thread;
  - when it was acquired;
  - the heartbeat;
  - the run state: RUNNING, BLOCKED or COMPLETE.

  Update the heartbeat at every commit, and at least once an hour.
- **Taking over.** A new session may take over only in one of two cases:
  - the lock is RELEASED;
  - or the lock is HELD, its heartbeat is older than 150 minutes, **and** no file under
    `hardware-a0.7/` or `docs/A0_7_*` changed in the last 60 minutes.

  Otherwise it exits without writing anything.
- **After a restart or context compaction:**
  - re-read this prompt, the run plan and `git log --oneline -10`;
  - then do the run plan's "Exact next action".

  Do not rely on memory of earlier turns. Keep "Exact next action" to one concrete step,
  such as a command, an edit or a delegate to start. Update it at every commit.
- **`RESUME_SCHEDULING` ON:**
  - create one hourly scheduled task, with the prompt "Resume the A0.7 design run from
    docs/A0_7_RUN_PLAN.md on branch a0.7/stackable-ads1299-6 in the worktree
    C:/Users/MSI/.t3/worktrees/neuronics-eeg/a07-stack-ads1299-6, following
    docs/A0_7_STACK_PROMPT.md and its lock rules";
  - record its name, ID and next run time in the run plan;
  - the run that sets COMPLETE or BLOCKED deletes the task. A scheduled run that finds
    either state deletes it too and exits.
- **`RESUME_SCHEDULING` OFF:** create no schedule. A stopped run waits for Kamen.
- **BLOCKED** means a gate cannot pass without an owner decision, a purchase or a
  measurement. Write down what is blocked, what Kamen must decide or measure, and the
  exact next action after that. Then release the lock.

## 13. Definition of done

The run state may be set to COMPLETE only when all of the following hold at one final
commit:
1. The M0–M7 gates have passed. M3 may be "passed with V-07 open".
2. `run_checks_a07.py` reports every check PASS, each with a recorded failing mutation,
   and the preservation check passes.
3. Every review finding is dispositioned, and the last re-review returned no blocker or
   major finding.
4. The handoff states the four verdicts with their reasons:
   - fabrication is NO-GO while V-07 is open;
   - V-08 blocks the first assembly, not fabrication, because its coupon test needs a
     bare board.
5. The run plan's lock is RELEASED, the working tree is clean, and the final report
   (§11) has been given.

Otherwise the run state is BLOCKED, with the reason.
