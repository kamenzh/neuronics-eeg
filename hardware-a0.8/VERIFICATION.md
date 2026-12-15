# A0.8 RC1 verification and order hold

**A0.8 RC1 is the engineering release candidate. Keep the PCB and the A0.8-only parts on hold** until the jack/plug fit sample (V-07) and the fabricator's production-file review pass. RC1 replaces the first A0.8 board (PCB `7114dcc5…`), which must not be built: its U18 3.3 V supervisor had RESET on the ground pin. [Sign-off and punch list](../docs/reviews/a0.8-release/SIGNOFF.md) · [Architecture and RC1 changes](../docs/A0_8_ARCHITECTURE.md#rc1-release-changes) · [Cart changes](../docs/procurement/a0.8-release/README.md)

## Revision

| Item | SHA-256 |
| --- | --- |
| [Routed PCB](kicad/neuronic_a08.kicad_pcb), exact bytes | `1c4f9fe6a966bc9462174d05eb4b55768663a7850830e95adb25e9cd0df8f0a7` |
| Same PCB with CRLF folded to LF (the manifest convention) | `4827a20b9f2e1438c3155a5385425297425f991c5409e92f364fe38ec85b1384` |
| Schematic sheets (exact bytes, prefix) | root `5357e0cd7d1345fa`, power `87fc7241a3b58858`, guards `8a1a91a0fad2a1d6`, stack `8ead1fb2dfd05f8c`, interface `901a68f451e87825`, inputs `bcd7af39fcd3a28e`, marker `f190f18cd6620f90` |
| [Bare-board review ZIP](fabrication/A0.8/Neuronic-A0.8-bare-board-review.zip) | `c8ecff83c5d64b2ad29398b5cff7c7e3338fb45966e9d613919fa5347a507ce3` |
| [Hand-assembly ZIP](fabrication/A0.8/Neuronic-A0.8-hand-assembly.zip) | `3e6bbf61e7c47af60f6319fc994b19b3c72a5c772767c5edcaadf5cda8158171` |
| [Grouped purchasing BOM](bom/bom-a08-purchasing.csv) | `b840592afa23da300bb96b5b53a38e7bac9ee4a9323e947d80eb038ef0b69f44` |

The [manifest](fabrication/A0.8/manifest.json) binds every Gerber, drill, BOM, placement and drawing file to these sources. The superseded board is kept only as a [backup archive](../docs/reviews/a0.8-release/superseded-A0.8-7114dcc5.zip).

RC1 keeps **2,928 of 3,371** A0.7 track/via records with the same UUID, net and geometry, including all **447** audited protected analog objects. Stack connectors, jacks, mounting holes, ADC, analog switches, regulators and oscillator stay in place. In1 is a continuous ground plane with no signal tracks. All 147 recorded A0.7 files still match byte for byte apart from the editor preference file `neuronic_a07.kicad_prl`, which differed before this work began. [Preservation check](validation/candidate-a08.json)

## Checks run on RC1 (KiCad 10.0.7, 2026-12-13)

Destructive validators ran on scratch copies. A separate fresh copy of the imported repository files reran ERC, fresh-generation, netlist, pad-map, DRC and BOM checks with the same results.

| Check and tool | Result |
| --- | --- |
| `check_fresh_a08.py`, `check_erc_a08.py` | 40/40 generated files match the generator. ERC 0 errors, 0 warnings. Four inherited ignored classes are listed in the [report](validation/erc-a08.rpt). |
| `check_a08_netlist.py`, `check_padmap_a08.py`, `check_candidate_a08.py` | 309/309 netlist assertions, 175/175 package and pin checks, 4/4 candidate checks. These cover the corrected U18 pin map, the U13 TLV9022 DDF pin map, U21 AND wiring, U15 DOUT gate and U22 clock buffer. [Netlist checks](validation/netlist-checks-a08.json) · [Candidate](validation/candidate-a08.json) |
| `check_drc_a08.py` | As saved and with zones refilled: 0 errors, 0 warnings, 0 exclusions, 0 unconnected, 0 schematic-parity differences. [DRC](validation/drc-a08.json) |
| `check_routing_a08.py` | 41/41. 2,858 track segments and 490 vias. Covers role and DRDY paths, clock path through U22 and R70, ground continuity and analog-area exclusion. The C15 estimate from saved copper is 21.1 pF (fit 22 pF); the bench common-mode null decides. [Routing](validation/routing-a08.json) |
| `check_placement_a08.py`, `check_mech_a08.py` | 30/30 and 32/32. The first-contact guide has a −0.02 mm linear worst-case lead and needs a real dry-mate check. [Placement](validation/placement-a08.json) · [Mechanical](validation/mech-a08.json) |
| `check_release_model_a08.py` | Computed screens pass. AVDD start margin +6.8 mV with the bench screen (−14.4 mV unscreened, fail-safe), DVDD start +35.3 mV, AVDD and DVDD fall-detection margins +5.7 mV and +27.7 mV after 5 µs. These are calculations only. [Limits](validation/limits-a08.json) |
| `check_contact_faults_a08.py` | Calculated ground-referenced DC model. Worst AVDD 0.213 V base, 0.182 V expansion, 0.221 V J17 DVDD against a 0.25 V limit. [Calculation](validation/contact-faults-a08.json) |
| `bom_variants_a08.py --check`, assembly drawing | 7/7 BOM and placement files. 21-page fit/DNP drawing with every reference labelled, and a separate location reference. [Assembly drawing](validation/Assembly-per-slot.pdf) · [Location reference](validation/Location-reference.pdf) |
| `check_jlc_a08.py`, `export_fab_a08.py`, `check_fab_a08.py` | 17/17 capability checks and 10/10 archive checks. Nine Gerbers, two drill files, four Ø3.20 mm NPTH, 16 plated slots and 490 vias. No via drill comes within the 0.15 mm mask keep-off. The fab readback found one RC1 via 0.17 mm from a U22 pad. It was moved and the board rechecked. [CAM readback](validation/fab-a08.json) |

Treat stackup and mask drawings as local evidence. The fabricator's production files are not reviewed yet.

## Still needs physical or vendor evidence

- **V-07 fit:** actual Sinelink 81000000040 jacks with the eBay H88222-1.5 lead lot (replaced Sino-k on 2026-12-15; drawing check passed, [fit review](../docs/reviews/a0.8-release/sinelink-850002-fit.md)), the ESQ stack dry-mate, standoffs, fillets and the USB carrier's all-contact break.
- **Fabricator CAM:** inspect JLCPCB's production Gerbers before paying.
- **Power and faults (P-03/P-05/P-09):** per-board AVDD/PG start-up screen, the 3.3 V and 5 V dip matrix, ordinary and fast shutdown, rapid restart and the IF_EN restart order, all on dummy fixtures. [Bench plan](BENCH.md)
- **Acquisition:** both DRDY streams, START phase, noise, REF/BIAS behaviour and Wi-Fi coupling on dummy sources.

No part order, fabricator upload, login, commit or push resulted from this work.
