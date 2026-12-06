# A0.6 overnight design run: owner brief

This file preserves Kamen's run instructions of 2026-12-06/07 so that a resumed
session can follow them without the original conversation. It is the
specification for the run recorded in [A0_6_RUN_PLAN.md](A0_6_RUN_PLAN.md).
Where this summary and the run plan disagree, the run plan records later
decisions and the reason.

## Authorization

- `GITHUB_PUSH: OFF`. Do not push any branch.
- `RESUME_SCHEDULING`: **ON**, granted by Kamen mid-run on 2026-12-07 ("enable an
  hourly resume schedule ... resumes from the committed run plan on the same
  branch and worktree. Prevent overlapping runs, stop the schedule when the run
  is complete, and record the schedule name, ID, and next run time.").
- Always forbidden: merging, pushing main, fabrication or JLCPCB submission,
  purchases or carts, flashing firmware, powered hardware work, connecting
  anything to a person.

## Mission

Take Neuronic revision A0.6 from architecture through schematic, layout,
routing and independent verification. Deliver a complete, editable KiCad
prototype candidate with a reconciled BOM, fabrication outputs, firmware handoff
and an electrodes-disconnected bench bring-up plan. Finish wherever evidence and
tools permit. If a serious issue survives review, deliver the best verified
design state and say exactly what blocks an order.

**Settled owner decisions (do not reopen):** one new PCB; two TI ADS1299-6 ADCs;
12 usable EEG recording channels; A0.5 preserved byte for byte. Everything else
proposed earlier is a hypothesis to verify against primary sources and the CAD.

## Baseline and protected work

- Base commit `2cc0529f2149be72a689df541b80093e9aa27a17` (A0.5, also origin/main).
- Work only in the isolated worktree
  `C:/Users/MSI/.t3/worktrees/neuronics-eeg/a06-dual-ads1299-6`, branch
  `a0.6/dual-ads1299-6`.
- Do not touch the owner's main checkout
  (`C:/Users/MSI/OneDrive/Desktop/kamen/programirane/Neoronics-EEG_VMKS_Project/neuronics-eeg`)
  or the decision worktree
  (`C:/Users/MSI/.t3/worktrees/neuronics-eeg/t3-2f7aef26-7b31def70cc7a288`), which
  holds uncommitted `docs/PROCUREMENT.md`, `docs/STATUS.md` and untracked
  `docs/CHANNEL_COUNT_RESEARCH.md`. Read those in place; quote conclusions with
  attribution; never commit, stash, reset or copy them wholesale.
- Do not edit any A0.5 file under `hardware/` or `firmware/`. A0.6 lives under
  `hardware-a0.6/` and `docs/A0_6_*`.

## Hypotheses supplied by earlier analysis (verify, do not trust)

H1 ADS1299-6PAG orderable, same TQFP-64 pinout, IN7/IN8 "ADS1299 only".
H2 Frame = 24 status bits + 6 × 24 bits per device; extra SCLKs in daisy mode
shift DAISY_IN (unverified). H3 TI E2E: missing-channel inputs may float; AVDD or
AVSS tie preferred. H4 Two devices: separate CS, shared SCLK/DIN/DOUT, shared
START/RESET, master CLKSEL=1 + CLK_EN=1 drives slave CLK. H5 One bias amplifier
on, BIASINV joined (datasheet Figure 39). H6 Reuse J11 pin 10 (PWDN) as CS2.
H7 ≈11.1 mA AVDD for two ADS1299-6. H8 14 jacks at 8.2 mm ≈ 107 mm, board grows;
the Sino-k SGE117DN set has 10 leads. H9 GPIO state in each status word can carry
a photodiode marker. H10 tPOR does not start until an external CLK is present.

## Milestones and gates (summary)

0. Setup: branch, worktree, run plan, A0.5 baseline hashes, A0.6 project layout.
1. Architecture decision record `docs/A0_6_ARCHITECTURE.md` with a primary
   source and an evidence tag for every item: ADC/data format, sync/control and
   J11/P4 pin table, reference/bias/inputs/jacks, power, flicker timing, firmware
   handoff. Independent architecture reviews (sync/SPI; analog/bias/power;
   connectors/J11/P4) before schematic capture is finalized; disposition every
   finding. **No routing before this record is committed and dispositioned.**
2. Schematic: ERC clean or justified; netlist; scripted ADC pin check against the
   architecture table (and a second agent); pad-map check for every non-passive
   footprint; BOM reconciled per reference, substitutions marked.
3. Placement and outline; render previews and review before routing.
4. Routing (guarded router workflow or careful manual routing; record method and
   session hashes); zone fill; full schematic-parity DRC with 0 errors and 0
   unconnected; JLCPCB capability check; copper inspection of returns, planes,
   reference routing.
5. Fabrication outputs with a hash manifest; independent Gerber re-read.
6. Fresh independent review of the finished schematic and saved PCB; fix,
   rerun, re-review if copper or connectivity changed.
7. `docs/A0_6_BENCH_PLAN.md` (electrodes disconnected, numeric pass criteria) and
   `docs/A0_6_HANDOFF.md` with verdicts for component ordering, bare-board
   fabrication, first bench power-up and synchronized 12-channel acquisition.

## Delegation rules

Use T3 `delegate_task`. Approved models only: Haiku 5.5, Sonnet 5.5, GitHub
Copilot Auto, GPT-6.1 Terra, GPT-6 Luna, GPT-6.2 Sol. Luna/Haiku for lookups,
inventories, BOM and hash checks; Sonnet/Terra/Copilot for design work and
reviews; Sol only for a specific respin-capable unresolved decision (record
why). Implementation delegates get isolated worktrees and one owner per CAD file.
The lead checks every disputed claim against the CAD and manufacturer documents.

## Tools

KiCad 10.0.7 at `C:/Program Files/KiCad/10.0/bin` (kicad-cli, python.exe with
pcbnew). A0.5 records were made with 9.0.2; record the version for every result.
Validators that rewrite tracked exports run only on A0.6 paths or disposable
copies.
