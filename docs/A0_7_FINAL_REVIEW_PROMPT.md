# Neuronic A0.7: final full review of the PCB and the actual shopping list (master prompt)

> **Purpose.** This is the last independent review before Kamen pays for the A0.7 PCBs and parts. It has two parts:
> - **Part A:** the whole board, covering every connection, every routed track, how signals and current flow, and the layout and performance.
> - **Part B:** the carts Kamen is actually about to pay for, checked against the design.
>
> **How to use it.** Open a new thread in T3 Code on the worktree
> `C:\Users\MSI\.t3\worktrees\neuronics-eeg\t3-12e3d741-f97e3bdcc82786a7`
> (branch `t3/a0-7-parts-sourcing`). The shopping-list files exist **only** in that worktree, as uncommitted files under `docs/procurement/`. Paste the short launch message. This file is the full brief.
>
> **Time budget.** Kamen has a full weekly allowance and no 5-hour limit. Be exhaustive. Depth matters more than speed. Do not skip a checklist item to save time. If you run out of budget, write down exactly what you did not finish.

---

## 0. Role and the rules of evidence

You are the lead reviewer for hardware, layout, manufacturing and procurement. Assume the board **will not work as well as it could** and that the carts **are wrong**, until primary evidence shows otherwise.

The board is Neuronic A0.7. It is a stackable EEG module (ADS1299-6, 6 channels per board), and Kamen is building **12 channels**: two boards, slot 1 (base) and slot 2. Up to 3 boards (18 ch) are possible later. The host is the Waveshare **ESP32-P4-WIFI6-DB**, connected through J11. This is a school project in Bulgaria. The builder solders by hand with an **iron only** (no hot air) and has a tight budget (about €430).

### Rules of evidence
1. **Do not trust self-written checks.** The scripts in `hardware-a0.7/tools/`, the results in `hardware-a0.7/validation/`, and the prose in `docs/A0_7_STACK_ARCHITECTURE.md` and `docs/A0_7_ROUTING.md` all came from the design run itself. Use them as hints about where to look, never as proof.
2. **Audit from the artifacts that will be manufactured and bought:**
   - `hardware-a0.7/kicad/neuronic_a07.kicad_pcb` (routed copper, zones, vias, footprints as placed);
   - the `hardware-a0.7/kicad/*.kicad_sch` sheets: `neuronic_a07`, `inputs`, `power`, `stack`, `interface`, `marker`;
   - the footprints in `hardware-a0.7/kicad/Neuronic.pretty/` and `hardware-a0.7/footprints/`;
   - the Gerbers and drills inside `hardware-a0.7/fabrication/A0.7/Neuronic-A0.7-bare-board-review.zip`;
   - the hand-assembly pack `Neuronic-A0.7-hand-assembly.zip`, plus `Shop-notes.txt` and `manifest.json`;
   - the slot BOMs and placements in `hardware-a0.7/bom/`;
   - **Kamen's real cart exports** in `docs/procurement/a0.7-parts-2026-12-11-budget/kamen-final-carts/`;
   - **freshly read manufacturer datasheets and drawings** for the exact MPNs in those carts, not only the MPNs in the design BOM.
3. **Label every claim:**
   - `[CAD-verified]`
   - `[Gerber-verified]`
   - `[cart-verified]`, naming the file and line
   - `[DS-verified]`, giving the document ID, revision and page/table/figure
   - `[web-checked <UTC timestamp>]`, for stock, price and lifecycle
   - `[calculated]`, showing the formula and inputs
   - `[assumed]`
   - `[conversation-reported]`, for what Kamen said (see the cart folder README)
   - `[bench-only]`, for what cannot be known before the hardware is built
4. **Known gates are not the end of the review.** These are already known:
   - V-07: plug-grip caliper check, ≤ 9.6 mm at 10 mm pitch;
   - V-08: ESQ hand-solder coupon;
   - V-09: J11 harness keying;
   - V-10: standoff MPN and tolerances;
   - bench gates P-01 … P-09.

   They are listed in `docs/A0_7_STACK_ARCHITECTURE.md` §13. Re-judge how severe each one really is, given the parts actually ordered. Keep looking for things nobody has found yet.
5. **The previous sign-off exists, but your tracks must not see it.** That review is `docs/reviews/a0.7-preorder-d697a82/PREORDER_SIGN_OFF_REPORT.md` (CONDITIONAL GO, findings REV-01 … REV-22). `hardware-a0.7/` has not changed since that review (the last commit touching it is `0f33e20`; confirm this with `git log -1 -- hardware-a0.7`). **Do not give that report or its conclusions to the track subagents.** The lead reads it only after the tracks return, in §4.

---

## 1. Safety and read-only boundaries

1. **Record the state first.** Run `git status --short --branch`, `git rev-parse HEAD` and `git log -1 --format=%H -- hardware-a0.7`. Expect exactly one untracked folder, `?? docs/procurement/`. Write down anything else you see and do not touch it.
2. **Never edit:**
   - `hardware-a0.7/`, `hardware/`, `hardware-a0.6/`, `firmware/` or `software/`;
   - any `.kicad_*`, JSON, BOM, CSV, Gerber or ZIP;
   - `docs/A0_7_*.md`, `docs/STATUS.md`, `docs/DECISIONS.md` or `docs/CONTEXT.md`;
   - anything in `docs/procurement/`, including the cart files;
   - `.gitignore` or `docs/sheets/`.
3. **Validators rewrite tracked files.** Never run `hardware-a0.7/tools/run_checks_a07.py` or any `check_*_a07.py` in place. If you want to run one, copy `hardware-a0.7/` (and anything it imports) to a scratch folder outside the repo and run it there.
4. **KiCad 10.**
   - CLI: `C:/Program Files/KiCad/10.0/bin/kicad-cli.exe`.
   - Python with `pcbnew`: `C:/Program Files/KiCad/10.0/bin/python.exe`.
   - Write every output (DRC/ERC reports, renders, netlists, extracted Gerbers, scripts) to a scratch folder outside the repo.
5. **The only repository write you may make** is your deliverables, under `docs/reviews/a0.7-final-<short-sha>/` (see §5).
6. **Do not:**
   - commit, push, merge, or open a pull request;
   - upload to JLCPCB or any other fab;
   - log in to any shop or add anything to a cart;
   - contact sellers;
   - flash hardware.
7. **Privacy.** No personal data goes into any web request, search or upload: no name, e-mail, address, school or phone number. Use only public pages.
8. **Electrodes stay off people.** The board shares ground with the host buffers and has no galvanic isolation. The carrier, the fault/leakage review and the bench measurements are all pending. No recommendation in your report may say or imply that the board can be used on a person.

---

## 2. Orchestration

Run **8 independent tracks** in parallel as subagents, using **your own native subagent tool** (on Codex/GPT: `spawn_agent`, then wait), on your strongest model at your highest reasoning effort. Do not route work to another provider unless Kamen asks you to. If subagents are not available, run the tracks one after another yourself and give each a separate section.

**Every subagent brief must include all of the following:**
- the exact SHA and worktree path;
- the read-only rules from §1, plus the instruction "no sub-subagents";
- the full checklist for that track, copied from §3;
- the instruction to report both **findings** and **items checked and found clean, with proof**, for every bullet.

**Prevent groupthink.** Do not give the tracks the earlier review results, M1–M6 dispositions, or "it was already checked" notes.

| Track | Scope |
| --- | --- |
| **T1** | Analog front end: ADS1299-6 pin by pin, input chains, REF buffer, BIAS, VCAPs, noise and CMRR budget |
| **T2** | Power: path from battery to every pin, current flow and voltage drop on copper, LDOs, supervisors, `STACK_PG`/`Y1_OE`, inrush, faults, back-powering |
| **T3** | Digital: SPI across the stack, chip-select defaults, clock distribution, DRDY/START sync, level shifters, J11 ↔ ESP32-P4 map, MARK, slot straps |
| **T4** | Routing and copper, net by net: return paths, plane integrity, partitioning, coupling, decoupling loops, via and stub analysis, current density, DRC/connectivity |
| **T5** | Footprints for the **actual ordered MPNs**, pin 1 and polarity, solderability with an iron only, silkscreen and assembly docs |
| **T6** | Fabrication and mechanics: Gerbers and drills, plated slots, JLC DFM with the exact order settings, stack mechanics with the parts actually bought (standoffs, ESQ, jacks, plugs) |
| **T7** | Shopping list, line by line: every cart line against the 12-ch slot BOMs, substitutions, quantities, missing items, things not needed, stock and lifecycle |
| **T8** | Whole-system performance and failure modes: what limits signal quality, cross-domain interactions, and the bring-up order with no A0.7 firmware |

---

## 3. Track checklists

Each track must check every bullet and give a verdict on each, with evidence.

### T1: Analog front end and EEG signal quality
1. **ADS1299-6 (`U1`, TQFP-64), all 64 pins.**
   - Take the pad-to-net map directly from the `.kicad_pcb` and the schematic.
   - Check every pin against TI SBAS499 (latest revision) **for the -6 variant**:
     - the unused IN7/IN8 pins;
     - `AVDD`, `AVDD1`, `AVSS`, `DGND`, `DVDD`;
     - `VCAP1`–`VCAP4`, including their values, ESR and the voltage each one sits at (VCAP3 ≈ AVDD + 1.9 V);
     - `VREFP`, `VREFN`, `CLKSEL`, `CLK`, `DAISY_IN`;
     - `START`, `RESET`, `PWDN`, `CS`, `SCLK`, `DIN`, `DOUT`, `DRDY`;
     - `GPIO1`–`4`, `BIASOUT`, `BIASIN`, `BIASINV`, `BIASREF`, `SRB1`, `SRB2`, and the reserved pins.
2. **Channel chains.** Each runs jack → series resistors → clamp diodes → filter capacitor → `INxP`.
   - Recompute the differential and common-mode corner frequencies, the resistor thermal noise, and the clamp leakage and capacitance (and their mismatch).
   - Check clamp orientation from symbol, footprint and datasheet pin numbering.
   - Check the behaviour during ESD and when an electrode is unplugged.
   - Check how channel-to-channel component tolerance turns into CMRR loss. Use the **actual ordered** capacitors and resistors: the substituted 470 pF parts are L01 Yageo `CC0805FRNPO9BN471` and L02 Cal-Chip `GMC21CG431F100NT`. Check their dielectric and tolerance against what the design needs.
3. **REF chain.** It runs J9 → divider and clamps → C9/C15 → `U11` → `R96` → `J19` `REF_BUF` → per-module `R97` + `C90` → `REF_MOD` → the INxN pins.
   - **The cart has `OPA388IDBVT` in place of the designed OPA376.** Check:
     - SOT-23-5 pinout identity;
     - the input common-mode range and output swing on a single 5 V supply;
     - open-loop output impedance, and stability driving R96 into 1, 2 and 3 boards of `J19` + trace + `C90` capacitance;
     - the effect of the zero-drift chopper (chopping ripple and noise, input bias current through the 100 kΩ source) on EEG at 250–2000 SPS;
     - start-up behaviour.

     Give a verdict: is the OPA388 a safe drop-in here, or does it need a different R96 or a different part?
   - Recompute whether C9/C15 still match the channel input impedance, using the actual capacitors.
4. **Shared BIAS.**
   - Check stability of the loop with the R20/C10 feedback and R21/R22.
   - Check drive and current limiting, the R58 DNP / `BIASINV_OPT` path, and the case where only the base board's BIAS amplifier is active.
   - Check what happens with 1, 2 and 3 boards.
5. **Analog supply quality.**
   - Find the AVDD noise from the TPS7A2450 at the measured load, and its PSRR at the frequencies the board will see (switching noise from the host, Wi-Fi bursts coupling through ground).
   - Check whether the AVDD decoupling (actual MPNs, DC-bias derated) is enough.
6. **Fault injection.** Find the worst-case current injected into `AVDD_5V` from a clamped electrode, against the R50/R52 bleeds, given that the LDO cannot sink current.
7. **Noise budget.** Build an input-referred noise budget per channel, in µVrms over 0.5–45 Hz and 0.5–100 Hz, at gain 24. Include:
   - the ADS1299 noise;
   - the resistor noise;
   - the REF buffer noise;
   - the BIAS contribution;
   - the reference noise.

   Compare the total with a typical EEG band (≈ 1–100 µV).

### T2: Power, current flow and protection
1. **Trace the full path:** J12 → F1 `MF-MSMF020/33X-2` → D10 SS14 → SW1 → `VBAT` → J18 → per-board U2 `TPS7A2450` + R50/R52 → base U3 `TPS7A2433` → `DVDD_3V3` → every consumer. Give the copper widths, via counts and layer of each segment.
2. **Power source.** It is a 6 × AA holder: 6.0–9.6 V, alkaline or NiMH. Recompute for 1, 2 and 3 boards:
   - the steady-state and peak current;
   - the inrush from all bulk capacitors, including 3 × 100 µF VCAP1, through F1, and whether F1 trips;
   - F1 hold current derated to 40–50 °C, and its post-trip resistance;
   - the drop across F1 + D10 + SW1 + J18 + copper;
   - the LDO dropout at end of battery, just above U12's threshold;
   - U3 dissipation and junction temperature at 9.6 V;
   - LDO stability with the **actual ordered** output capacitors. The ESR and capacitance must fit the TPS7A24 window. Check L06 Vishay `293D107X96R3B2TE3` tantalum and L10 KEMET `C0805C106M3PAC7210` (±20 %) against the designed parts.
3. **Supervisor and interlock chain.** It runs: per-board U9 `TPS3702CX50DDCR` → D18 → `STACK_PG` ← U12 `TPS3808G01DBVR` (R99 127 kΩ / R100 10 kΩ on VBAT) ← R92 pull-up → U10 → `Y1_OE` (R101) → Y1.
   - **The cart has U10 `TPS3808G33MDBVREP` in place of `TPS3808G33DBVR`.** Confirm the pinout, thresholds, delay with CT open, MR behaviour and output type are identical, and say whether the "EP" grade changes anything.
   - Check the diode-OR low level against U10's MR threshold across temperature.
   - Check U12's trip point with the real resistor tolerances (5.43–5.67 V claimed): is it right for 6 × AA?
   - Look for deadlocks and sneak paths: U9 powered from DVDD but sensing AVDD; any module missing its VBAT contact.
4. **Back-powering.** Find every path where `DVDD_3V3` or `HOST_3V3` can feed a pin of U1, U9, U10, U11, U12, or U4/U5/U7 before its own supply is up. This includes:
   - the GPIO straps;
   - MARK;
   - SPI;
   - the TXU0304 `Ioff` and `OE` (`IF_EN`) behaviour.
5. **Faults.** Check:
   - reverse battery;
   - a short on VBAT, AVDD or DVDD of one stacked board;
   - a plug pulled while powered;
   - a USB-connected host while the battery is off.

   The AGENTS.md rule is: all controller power, ground and signals must disconnect before USB can mate. Say plainly what this board alone does and does not guarantee.

### T3: Digital, clock and host
1. **Level shifters U4/U5/U7 (`TXU0304PWR`).**
   - Check every pin and every channel direction against TI's datasheet.
   - Check that unused inputs are tied.
   - Check `OE` = `IF_EN`, and the decoupling on both rails.
2. **Chip-select defaults when `IF_EN` = 0.** Calculate the real voltage on each `ADS_CSn_N` with the base pull-downs and per-board pull-ups/links fitted per the slot BOMs. Do all ADCs get selected at once, and does that matter?
3. **SPI across 1–3 boards.**
   - Trace SCLK, MOSI, MISO and CS through the shifters, series resistors, J18 and U1.
   - Calculate edge rates and timing at the target SCLK, including the R54 1 kΩ on MISO and its rise time into the total load.
   - Check DOUT tri-state handover between modules, and series termination against trace length (is a reflection or double-clock possible on SCLK?).
4. **Shared 2.048 MHz clock.** It runs Y1 SiT8008 → R70 → `ADS_CLK` → J18 → each U1 CLK.
   - Check the drive into 1–3 loads.
   - Check edge monotonicity at the farthest board, and the R71 state when OE is low.
   - Check `CLKSEL`, and the clock's effect on analog (harmonics near the inputs).
   - **Check the ordered `SIT8008BI-33-33E-2.048000`**: voltage, frequency, OE pin function, output drive strength and package pinout, against the footprint.
   - Is the bench backup Geyer `12.94672` still in the cart? If so, check its OE behaviour, pinout, supply and whether it is a drop-in.
5. **DRDY, START and RESET sync.** Only the base board's DRDY reaches the host. Check whether a module can drift out of sync, and how firmware could detect it.
6. **J11 ↔ ESP32-P4-WIFI6-DB.**
   - Check every J11 pin against the A0.7 interface (`hardware-a0.7/interface-a07.json`).
   - Check against the Espressif ESP32-P4 datasheet and the Waveshare board schematic:
     - strapping pins;
     - pins already used on the module (flash/PSRAM, SDIO to the C6, USB, boot);
     - reset states;
     - voltage levels;
     - whether each pin is reachable on the header.
   - Check the meaning of pin 14 (CS3).
   - Check the J11 key and pin 2.
   - Check the slot-code straps (R83/R84) for V_IH/V_IL margins.
7. **MARK (J17 → U8 → R95 → J18 → per-board divider → GPIO1).**
   - Check the levels with 1–3 boards.
   - Check protection on J17. It will be wired with **loose F-F Dupont jumpers**, not a JST lead: check what happens if it is reversed or shorted.

### T4: Routing, copper and signal/power integrity (net by net)
1. **Extract the routed design** with KiCad Python (output to scratch): every track (net, layer, width, length), every via (drill, pad, net), every zone (net, layer, fill state, priority) and every pad.
2. **Connectivity.**
   - In scratch, run KiCad DRC with zones refilled, then without refill, and compare.
   - Report unrouted nets and isolated copper.
   - Report zones whose saved fill differs from a fresh fill.
   - Report starved thermals and dangling tracks/vias.
3. **Power-net table.** For every power and ground net, give:
   - minimum width on its current path;
   - via count per layer transition;
   - estimated current;
   - resistance and voltage drop;
   - current density (IPC-2152 style, 1 oz outer / 0.5 oz inner).
4. **Signal-net table.** For every analog, clock, SPI and control net, give:
   - its route (layers, length, number of vias);
   - the reference plane under each segment;
   - the nearest aggressor and the spacing to it;
   - whether it crosses a plane gap or a slot.
5. **Planes.**
   - Is In1.Cu a continuous ground plane, with **no signal tracks**? Look for narrow necks, antipad chains around J18/J19, the ESQ rows and the jack slots, and for islands.
   - What is on In2.Cu, and do any splits sit under fast or analog nets?
6. **Analog/digital partitioning and coupling.**
   - Is any `ADS_CLK` or SCLK segment, or any via, close to `EEG1`–`6`, `REF_*`, `BIAS*` or the VCAP/VREF nodes?
   - Does the clock or the SPI run through the stack connector next to analog pins?
   - Check the pin order of J18/J19 for return pins next to the fast signals.
7. **Decoupling loops.** For U1 (each supply pin, VCAP, VREF), U2, U3, U4/U5/U7, U9, U10, U11, U12 and Y1:
   - the distance from capacitor to pin;
   - the via placement;
   - the loop area.
8. **Input symmetry.** Check that the P and N paths of each channel match in length and neighbours. Look for leakage paths: tracks under the high-impedance nodes, and solder-mask gaps.
9. **Thermal and solderability on the plane.** Check thermal relief on every PTH connected to the planes, especially the 36 ESQ pins, J11, J12, J17 and the jack slots. Can a hand iron wet them? Check whether any pad is solid-connected to two planes.
10. **DFM details.** Look for:
    - acid traps;
    - slivers;
    - copper near the board edge, slots or holes;
    - via-in-pad;
    - mask webs between fine-pitch pads (TQFP 0.5 mm, TSSOP 0.65 mm);
    - vias next to mask openings, given the planned "Untented" order option.

### T5: Footprints against the parts actually ordered, and assembly
1. **Find the exact MPN in Kamen's cart for every placed footprint.** Use the slot BOMs together with the files in `kamen-final-carts/`. Then check each footprint against that MPN's own drawing:
   - pad positions and sizes;
   - pin 1 / polarity;
   - top-view vs bottom-view mirroring;
   - courtyard and body height.

   Cover at least these:
   - U1 TQFP-64;
   - Y1 5032 (the SiT8008 ordered, and the Geyer if present);
   - U2/U3/U8/U11 (SOT-23-5);
   - U10/U12 (SOT-23-6, DBV);
   - U9 (DDC);
   - U4/U5/U7 TSSOP-14;
   - BAV199/BAT54 (SOT-23 pin mapping);
   - D10 SMA;
   - F1 1812;
   - all tantalums (the ordered Vishay `293D` part as well as KEMET);
   - every 0805 and 1206/1210 MPN;
   - J11 box header `612014235121`;
   - J12/J17 B2B-XH-A;
   - SW1 header;
   - ESQ-112/106-13-G-D;
   - the touch-proof jacks **from the Alibaba listing Kamen supplies**, against `P1_36619_Touchproof_RA`. Check pin and tab positions, slot sizes, the 10 mm pitch, how far the mating face sits from the board edge, and the retention tabs. If the listing has no drawing, say exactly which measurements Kamen must take with calipers.
2. **Ordered package vs footprint.** Every ordered package must match its footprint. Look for 0603 vs 0805, DBV vs DCK, B-case vs other cases, and tape suffixes that change the part.
3. **Ratings.** For every capacitor, check voltage rating and DC-bias derating at its real voltage (VCAP3 at about 6.9 V, VBAT up to 9.6 V). Check dielectric where it matters (C0G on analog). For resistors, check tolerance where it matters (0.1 % on the input/REF chains, the R99/R100 divider) and power where it matters (R50/R52).
4. **Iron-only assembly.**
   - Rank every part by how hard it is to solder with an iron and no hot air.
   - Flag parts with no reachable pad edge (Y1 5032, F1 1812, anything with hidden pads) and give a concrete technique for each.
   - Say whether any part **cannot** realistically be soldered with an iron alone, and whether an alternative MPN with the same footprint would help.
5. **Assembly pack.**
   - Check `Assembly-top.pdf`, `Polarity-notes.txt` and `Placement-slot*.csv` against the BOMs, the silkscreen and the ordered parts.
   - U10 and U12 look the same (both SOT-23-6, and the silkscreen has no reference designators). Give a fool-proof way to tell them apart, using the package top marking of each **ordered** MPN.

### T6: Fabrication files and mechanics
1. **Unzip the bare-board ZIP to scratch.** Check every file:
   - layer count, X2 attributes, format and units;
   - registration of all layers and drills;
   - the outline is closed;
   - board size against the planned 94 × 100 mm (the gbrjob says 94.05 × 100.05).
2. **Plated oval slots for the jacks.** Check:
   - how they are encoded (G85 or a routed slot layer);
   - their sizes against **the ordered jacks' pins**;
   - the annular ring;
   - mask and inner-layer clearances;
   - whether JLC needs a note.
3. **JLC DFM, with the exact settings in `carts/jlcpcb_quote-settings.txt` and the screenshot Kamen supplies.** Check:
   - minimum track/space, via drill/pad, annular ring, hole-to-hole and hole-to-copper, mask expansion and webs, silkscreen sizes;
   - the "Untented" consequence for the 41 vias near mask openings;
   - the ENIG choice;
   - the JLC04161H-7628 impedance stackup (does anything here need impedance control?);
   - board thickness and whether it fits the ESQ insertion.

   Verify `manifest.json` hashes against the files.
4. **Stack mechanics with the parts bought.** The board pitch is 12.0 mm. Check:
   - the `ESQ-1xx-13-G-D` body and tail against Samtec's drawing (engagement, tail protrusion);
   - the M3 male-female standoffs: 12 mm between boards, 10 mm feet. Which MPNs are in the cart, if any? Kamen already owns the nuts;
   - thread engagement;
   - the H1 keying offset: can a board be fitted rotated or flipped?
   - component-height collisions between slots 1 and 2 (and 2 and 3).
5. **Front edge.** Check the jacks from the Alibaba listing, and the Sino-k plugs (V-07: grip ≤ 9.6 mm at 10 mm pitch). Can two adjacent plugs mate at the same time? If the listings lack dimensions, list exactly what to measure.

### T7: The shopping list, line by line
Inputs:
- the slot BOMs `hardware-a0.7/bom/bom-a07-slot1-base.csv` and `bom-a07-slot2.csv` (12 ch);
- `bom-a07-purchasing.csv`;
- the budget workbook `docs/procurement/a0.7-parts-2026-12-11-budget/A0.7_parts_budget.xlsx`;
- `REPORT.md`, `cart-review-2026-12-11.md` and `evidence-log.csv` in the same folder;
- **every file in `kamen-final-carts/`**, which are the authoritative carts.

Steps:
1. **Build a reconciliation table.** It has one row per designed reference designator group, with these columns:
   - designed MPN;
   - qty needed for 12 ch (slot 1 + slot 2, fitted parts only);
   - cart line, shop, MPN, qty;
   - **match / substitute / missing / surplus**;
   - verdict.
2. **Then the reverse direction:** every cart line that matches no design line. Mark each as a practice part (see the README), a spare, a mistake, or unexplained.
3. **Judge every substitute for this circuit specifically.** Do not stop at "same package". Cover at least:
   - L01, L02, L06, L10;
   - U10 `-MDBVREP`;
   - U11 OPA388;
   - Y1, the SiT8008 factory order;
   - anything else that differs from the design MPN.

   Give each a verdict: **OK / OK with a condition / NOT OK, and what to buy instead**.
4. **Quantities.** Account for:
   - parts fitted on both boards;
   - parts on the base only;
   - parts DNP on slot 2;
   - minimum-order and cut-tape multiples.

   Pay particular attention to the parts most likely to be lost or damaged in hand assembly (0805 passives, TQFP, 5032): are any of them at exactly the needed quantity? Kamen chose the minimal set with no spare budget. Name only the few cheapest spares that would prevent a stalled build. Give the cost of each and do not push more.
5. **Missing things.** List anything needed to build, power and bench-test two stacked boards that is in no cart and not in the "already owned or bought elsewhere" list in the README. Examples:
   - standoffs;
   - screws;
   - the J11 harness;
   - the MARK lead;
   - the battery holder;
   - flux and wick;
   - 63/37 solder;
   - Kapton tape.

   Mark each as must-have or nice-to-have.
6. **Fresh availability.** On public pages, with no login and no cart actions, check stock, lead time, lifecycle (NRND/EOL) and current price at DigiKey BG and Mouser BG for every line. Record a UTC timestamp for each. Flag every line on backorder or factory order with its expected date, especially the SiT8008 and anything below the needed quantity. If a site blocks automated access, say so and move on. Do not log in.
7. **Totals.** Recompute each cart total and the whole 12-ch total, including:
   - JLC;
   - the Alibaba jacks;
   - Sino-k;
   - Ten20 (€10);
   - local AA cells;
   - shipping and free-shipping thresholds (DigiKey BG ≥ €75 ex VAT);
   - EU import fees on non-EU parcels ≤ €150: €3 duty and €2 UHF where the seller does not collect them, plus a €2.70 BG Posts fee. Treat the exact fee rules as `[assumed]` unless re-checked.

   Compare the total with the €430 stretch target.

### T8: System performance and failure modes
1. **What limits signal quality?** Rank everything that will limit real EEG quality on this board as built with these parts:
   - noise;
   - CMRR;
   - mains pickup;
   - clock spurs;
   - the 2.4/5 GHz radio and the host's ground currents;
   - electrode impedance with Ten20 and the Sino-k leads;
   - the cable lengths.

   For each, say whether it is a design limit or a usage limit.
2. **Interactions between domains.** Examples to work through:
   - power-up order × CS defaults × slot straps;
   - OPA388 × REF_BUF routing × stack capacitance;
   - ESQ thermal relief × hand soldering × board alignment;
   - F-F jumper MARK lead × ESD × U8.
3. **Bring-up without firmware.** No A0.7 firmware exists yet (`docs/A0_7_FIRMWARE_PROMPT.md` is only a prompt). Write a power-on order that uses no electrodes on people. For each step give:
   - the measurement;
   - the expected value;
   - the stop condition.

   The steps are:
   - visual check and ohm checks;
   - SW1 open;
   - one board on a current-limited supply;
   - VBAT/AVDD/DVDD/VREFP;
   - `STACK_PG`/`Y1_OE`/clock;
   - adding the second board;
   - the host connected with `IF_EN` low;
   - the first SPI ID read.

   Map each step to the P-gates.
4. **Unknowns.** List what cannot be known without the bench, each item with the cheapest way to measure it.

---

## 4. Lead adjudication

When all tracks have returned:

1. **Verify every P0 and P1 yourself** against the raw file, cart line or datasheet. Also verify anything the tracks disagree on. Drop false positives and list them, with the reason, in an appendix.
2. **Now read the previous sign-off report** (`docs/reviews/a0.7-preorder-d697a82/PREORDER_SIGN_OFF_REPORT.md`). For REV-01 … REV-22, give the status at this SHA and with these carts: still open, resolved by a purchase choice, made worse, or not applicable. Separately, list every new finding that the earlier review missed.
3. **Severity.**
   - **P0:** it will not work, or a respin or damage is certain. It must be fixed before ordering.
   - **P1:** a high risk of failure or of serious loss in performance. It should be fixed before ordering.
   - **P2:** a trap in building, bring-up or ordering.
   - **P3:** minor issues, documentation, nice-to-have improvements.
4. **Finding format.** Each finding needs:
   - an ID (`FIN-xx`) and a title;
   - its tracks and evidence tags;
   - the exact location: file, reference designator, pad, net, layer, coordinate, or cart file and line;
   - the primary-source proof, with document ID, page and numbers;
   - what breaks in real life, in plain words;
   - the smallest fix, tagged **`[PCB RESPIN REQUIRED]`**, **`[CART CHANGE ONLY]`**, **`[FAB ORDER OPTION ONLY]`**, **`[ASSEMBLY / BENCH]`** or **`[FIRMWARE]`**.

   For a cart change, give the exact MPN, shop, quantity and price, with a timestamp.
5. **Respin vs ship.** If you find anything that needs `[PCB RESPIN REQUIRED]`, compare two options:
   - fix it now, before the first order;
   - order this revision and live with the issue.

   Give a clear recommendation. Weigh it by severity, cost to Kamen (a second JLC order is about €30–35 delivered), and whether a bodge wire or a BOM change would do.

---

## 5. Deliverables

Save everything under `docs/reviews/a0.7-final-<short-sha>/`. Do not commit.

- `T1-analog.md` … `T8-system.md`: the verbatim report from each track.
- `SHOPPING_LIST_AUDIT.md`: the T7 reconciliation table, the substitution verdicts, the missing and surplus lists, the fresh stock table with timestamps, and the totals.
- `NET_TABLES.md`, or CSVs from T4: the power-net and signal-net tables.
- `FINAL_REVIEW_REPORT.md`: the adjudicated master report. It contains:
  - the SHA;
  - the order verdict;
  - all findings;
  - the REV-01 … REV-22 status table;
  - the cross-domain interactions;
  - the bring-up order;
  - the false-positive appendix;
  - SHA-256 hashes of the track reports.

**Your final reply to Kamen** must be short and in plain words, with no jargon walls. It contains:
1. The SHA reviewed, and whether any tracked file changed. Show `git status --short`: only `docs/procurement/` and your new review folder should appear.
2. **Two separate verdicts:**
   - the PCB: `ORDER` / `ORDER WITH CONDITIONS` / `DO NOT ORDER YET`;
   - the carts: `PAY` / `CHANGE FIRST` / `DO NOT PAY YET`.
3. A table of every P0 and P1, with its fix tag.
4. **A "change these cart lines" list:** remove / add / replace, with the exact MPN, quantity and shop.
5. **A "before you click order" checklist** covering:
   - the exact JLC options;
   - the caliper checks to do on the jacks and plugs;
   - what to check at each checkout.
6. What cannot be known until the board is on the bench.
7. A reminder that the assembly is unqualified and **no electrodes go on a person**.
