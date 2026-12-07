# A0.6 handoff: two ADS1299-6, 12 EEG channels

> **DRAFT (Milestone 7 not complete).** The verdicts and the Milestone 6 dispositions
> below are pending reviews E and R; see the run plan. Do not act on this file yet.

Owner brief: [A0_6_MISSION.md](A0_6_MISSION.md). Decisions: [A0_6_ARCHITECTURE.md](A0_6_ARCHITECTURE.md).
Routing: [A0_6_ROUTING.md](A0_6_ROUTING.md). Bench: [A0_6_BENCH_PLAN.md](A0_6_BENCH_PLAN.md).
Run history: [A0_6_RUN_PLAN.md](A0_6_RUN_PLAN.md).

**Safety.** This is a bench prototype. The shared-ground buffers give no galvanic
isolation. Keep electrodes off people on this assembly. Before any body contact, all
controller power, ground and signals must disconnect before USB can mate, and a
connected plug must block docking. That carrier, a whole-system fault and leakage
review, and bench measurements are all still pending (AGENTS.md).

## Verdicts

<!-- M6-VERDICTS -->
PENDING: filled after the Milestone 6 review dispositions.

## What was delivered

| Item | Location | Evidence |
| --- | --- | --- |
| Architecture record, 30 review findings dispositioned | `docs/A0_6_ARCHITECTURE.md`, `docs/reviews/a0.6-architecture-a15266b/` | three independent reviews (Milestone 1) |
| Schematic (6 sheets), ERC, netlist | `hardware-a0.6/kicad/*.kicad_sch`, `validation/erc-a06.rpt`, `validation/neuronic_a06.net.xml` | ERC 0 [repo]; netlist checks 504/504 [repo]; second-agent pin and pad-map check 128/128 (`docs/reviews/a0.6-m2-pin-padmap-2f52e2b/`) |
| BOM | `hardware-a0.6/bom/bom-a06-review.csv` | 181 fitted positions, 34 distinct fitted MPNs; R72 and C15 DNP (C15's 10 pF part kept as trim stock); catalog, BOM, netlist and PCB reconciliation 1138/1138 [repo] |
| Routed board, 90 × 142 mm, 4 layers | `hardware-a0.6/kicad/neuronic_a06.kicad_pcb` | parity DRC 0/0/0/0, routing checks 9/9, all recorded JLCPCB limits met [repo] |
| Fabrication and assembly package | `hardware-a0.6/fabrication/A0.6/` | assembly drawing with enlarged detail pages; manifest verified, Gerbonara re-read passed [repo] |
| Bench plan, electrodes disconnected | `docs/A0_6_BENCH_PLAN.md` | numeric pass criteria; all results [pending] |
| Firmware handoff (documentation only) | `docs/A0_6_ARCHITECTURE.md` §F, `hardware-a0.6/interface-a06.json` | no firmware was written or flashed in this run |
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
5. **Parts:** `ADS1299-6PAG` (tray; Mouser 389 in stock on 2026-12-06 [conv]),
   `SIT8008BI-33-33E-2.048000` (DigiKey DE 7,891 on 2026-12-07 [conv]); recheck
   stock and lifecycle on the day. Buy C15's 10 pF C0G part although it is DNP
   (trim stock), plus C0G 0805 4.7 pF, 15 pF and 22 pF and one 220 pF C0G 1 %
   for the REF match (bench §7).
6. **Milestone 6 items** marked "before ordering" in the dispositions below.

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
(architecture §F). Bias and lead-off stay disabled by default. The raw recorder must
keep signed codes, both status words, counters and the configuration per epoch.
Nothing was implemented or flashed in this run.

## Milestone 6 review dispositions

<!-- M6-DISPOSITIONS -->
PENDING.

## Reproduce the checks

```powershell
$py = "C:/Program Files/KiCad/10.0/bin/python.exe"
& $py hardware-a0.6/tools/check_a05_preserved.py
& $py hardware-a0.6/tools/check_routing_a06.py
& $py hardware-a0.6/tools/check_jlc_a06.py
& $py hardware-a0.6/tools/check_a06_netlist.py
& $py hardware-a0.6/tools/check_bom_a06.py
python hardware-a0.6/tools/export_fab_a06.py       # system Python with matplotlib; re-plots; refuses unless parity DRC is clean
```

DRC belongs on a copy of `hardware-a0.6/kicad` (see the routing record). Several
tools rewrite tracked files under `hardware-a0.6/validation` and `fabrication`; for a
read-only review, run them in a disposable copy.
