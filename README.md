# Neuronic

> **[Phase 3A local engineering branch](docs/reviews/a0.8-rc2/README.md) · ORDER HOLD / NO-GO.** Phase 2D CAD remains frozen. Use the Phase 3A action register and controlled order specification for unresolved work.

Neuronic is an affordable, hand-assembled **12-channel** wireless ADS1299-6 EEG instrument in development for a TUES/VMKS school project in Bulgaria. The current engineering candidate is **A0.8 RC2 (Phase 3A)** — two identical stacked four-layer PCBs (`94.00 × 100.00 mm` centerline), each carrying one `ADS1299-6PAG` (six channels per board: Slot 1 upper base + Slot 2 lower expansion, plus a six-channel `SOLO` bring-up fit), interfacing with a Waveshare **ESP32-S3-Zero** over keyed 14-pin `J11`. No board has been fabricated, assembled, or qualified for connection to a person or animal.

> **Current order status:** **ORDER HOLD / NO-GO.** `V-07` (Sinelink jack / `H88222-1.5` lead compatibility) is **`CLOSED — OWNER-CONFIRMED COMPATIBILITY`**, while incoming inspection, jack mounting, soldering, tab isolation, and assembled-board fit checks remain required. All other holds remain in force: `V-08`, `V-09/USB-01`, `V-10`, `P-03/P-05/P-09`, production-file CAM approval, renewed release provenance, battery hold, no human/animal use, and no purchasing, fabrication, or power authorization.

| Start here | Use it for |
| --- | --- |
| [Current status](docs/STATUS.md) | What exists in A0.8 RC2 Phase 2D, what is held, and the next engineering gates |
| [A0.8 candidate overview](hardware-a0.8/README.md) | Active CAD pointers, population variants, and assembly instructions |
| [A0.8 verification & holds](hardware-a0.8/VERIFICATION.md) | Phase 2D verification status, open holds, and post-integration digests |
| [A0.8 architecture](docs/A0_8_ARCHITECTURE.md) | 12-channel stack architecture, electrical bounds, `TPS3702` thresholds, and `R148 = 120 Ω` |
| [A0.8 bench & recorder handoff](hardware-a0.8/BENCH.md) | J11 pinout, `S3-Zero` mapping, assembly/bring-up sequence, dip matrix, and firmware contract |
| [A0.8 buying delta](hardware-a0.8/bom/BUYING_DELTA.md) | `67`-line CAD purchasing BOM, `331` fitted parts, spares/coupons, and Phase 4 cart note |
| [Context](docs/CONTEXT.md) and [decisions](docs/DECISIONS.md) | Architecture, revision history, and evidence sources |
| [T3 Code setup](docs/T3_CODE.md) | Continue a chat with Codex or Claude and use the shared project instructions |
| [Historical A0.5 sourcing](docs/PROCUREMENT.md) and [KiCad guide](docs/START_HERE.md) | Historical A0.5 records preserved for reference |

## Active A0.8 RC2 (Phase 2D) system

```mermaid
flowchart TD
    E["12 recording contacts + 1 shared REF + 1 base BIAS"] --> P["Input protection & switches"]
    P --> A1["Slot 1 base: ADS1299-6PAG (6 ch, upper)"]
    P --> A2["Slot 2 expansion: ADS1299-6PAG (6 ch, lower)"]
    Y["Base Y1: 2.048 MHz MEMS clock"] -->|"U22 + R70 + stack"| A1
    Y -->|"U22 + R70 + stack"| A2
    A1 -->|"3.3 V SPI (CS1_N, DRDY1_N)"| M["Waveshare ESP32-S3-Zero"]
    A2 -->|"3.3 V SPI (CS2_N, DRDY2_N)"| M
    M -->|"Wireless (planned)"| C["PC: raw recorder & later BCI"]
    V["Protected battery pack (hold)"] --> R1["Local TPS7A24 5 V & 3.3 V per board"]
    R1 --> A1
    R1 --> A2
```

| Parameter | A0.8 RC2 (Phase 2D) design target |
| --- | --- |
| Recording channels | **12 simultaneous** (`6` per board × `2` identical boards; `6`-ch `SOLO` bring-up option) |
| Contacts | `12` recording (`J1–J6` per board) + `1` shared buffered `REF` (`J9`/`U11`/switched `U17`) + `1` base-only provisioned active `BIAS` (`J10`, disabled at boot, `R58` DNP) |
| Front end | Two `ADS1299-6PAG` (TQFP-64), programmable gain, 24-bit output |
| Initial rate & SPI | `250 SPS/ch` initial, `1 MHz` initial SPI mode 1, separate `CS` and `DRDY` per slot |
| Clock | Common `2.048 MHz` external oscillator `Y1` (`SiT8008BIF11-33E-2.048000G`) on base |
| Local rails | Independent local `TPS7A24` `5 V` (`AVDD`) and `3.3 V` (`DVDD`) regulators per board |
| Controller interface | Waveshare `ESP32-S3-Zero` via keyed 14-pin `J11` (`1` GND, `2` unwired key, `11` host 3V3, `12` `IF_EN`, `13` `CS2_N`, `14` `DRDY2_N`) + `TP10` (`GPIO14` `RUN_OK`) |
| PCB | `94.00 × 100.00 mm` centerline, `1.60 mm` nominal, 4-layer `JLC04161H-7628`, ENIG, green mask, tented vias, `In1.Cu` ground plane |
| Design & BOM counts (post-`R148`) | `220` schematic/XML components (`210` BOM refs + `10` test points), `151` nets, `331` fitted components (`201` SLOT1 + `130` SLOT2; `202` SOLO), `67` distinct fitted purchasing codes |
| Series damping (`R148` updated) | `R148 = 120 Ω` (`Yageo RC0603FR-07120RL`, 0603, 1%, 0.1 W, max h 0.55 mm) on all variants; `R41=100 Ω`, `R144/R145=82 Ω (0805)`, `R146/R147/R149=82 Ω (0603)`, `R150=73.2 Ω (0603)`, `R151=47 Ω (0603)` |

The ADS1299-6 supplies the amplification and simultaneous conversion. An additional high-gain analog amplifier chain is not assumed. Nominal ADC bit depth is not a claim of noise-free resolution, and more gain can reduce offset headroom.

## Repository map

| Path | Contents |
| --- | --- |
| `hardware-a0.8/` | **Active A0.8 RC2 candidate:** KiCad project, 7 sheets, routed PCB, BOM/POS exports, verification, bench handoff, and fabrication review package |
| `hardware-a0.7/` | **Historical** stackable A0.7 fallback (do NOT build as-is: contains U18 pin-map error) |
| `hardware-a0.6/` | **Historical** single-board 12-channel A0.6 prototype candidate |
| `hardware/` | **Historical A0.5** 8-channel baseline (preserved; `hardware/interface.json` binds historical Nano/A0.5 signals) |
| `firmware/` | **Historical A0.5 / ESP32-P4** milestone-1 firmware draft — **do NOT flash onto A0.8**; A0.8 firmware is postponed until after PCB/components are ordered (docs-only contract in `2B4/FIRMWARE_ADDENDUM.md`) |
| `software/` | **Historical A0.5 / ESP32-P4** milestone-1 PC recorder draft (A0.8 dual-slot recorder updates pending) |
| `ml/` | Evaluation plan; no trained classifier yet |
| `experiments/` | Recording and validation protocols |
| `docs/` | Architecture, decisions, status, open holds, historical reviews, and guides |
| `tools/` | Reproducible A0.5 hardware generator and validation commands |
| `data/` | Local private recordings; contents ignored by Git |

The old CortexLink README is retained in `docs/archive/initial-README.md`. The empty duplicate KiCad scaffolds were removed; their originals remain in the repository history at `ae7d76e`.

## Verification

Read [A0.8 verification](hardware-a0.8/VERIFICATION.md) before using the A0.8 files. Saved checks compare the **actual KiCad-exported netlist** with the source, component footprints, and physical pin contract. They do not prove analog performance, layout quality, dynamic protection timing, or body safety. Run destructive validators only in a disposable copy for a read-only review.

- **A0.8 RC2 (Phase 3A) post-integration verification:** PCB raw `1365bfedbf29f49879dfc4fe4e62c9782c2524782c26dff8b3740b6e6f6dd529` / LF `9bac4b159f53cce45a0d02ac6ee876372addf55324aee4b43d0aa5bda89eeb3f` (`0` copper/pad/via/track/zone/drill diff vs `9f188a80…`, `11/11` Gerbers/drills geometry-identical excluding `CreationDate` timestamps, `447/447` protected copper unchanged); `41/41` fresh, `0/0` ERC, `2/2` parity DRC, `342/342` netlist, `26/26` (1 control + 25 negative), `176/176` padmap, `30/30` placement, `42/42` routing, `31/31` JLC+stackup, `7/7` BOM/POS (`67` codes, `331` fitted), `489` via-mask clean, `check_release_model` (`+8.40/+1.60 mV`), `check_contact_faults` PASS; 5-state `check_mech` honest exit `1` (baseline) / exit `2` (sorted trial); Phase 3A local Git fab 13/13 and candidate 4/4.
- **Historical A0.5 validation commands** (KiCad 9; preserved in `hardware/validation/STATUS.md`):

```bash
/usr/bin/python3 tools/validate_kicad.py
python3 tools/prepare_bom.py
python3 tools/review_electrical.py
python3 tools/check_contact_faults.py
python3 tools/simulate_input.py
/usr/bin/python3 -m unittest discover -s tests -v
```

## Roadmap

- [x] Consolidate project and preserve A0.5, A0.6, and A0.7 engineering history.
- [x] Complete A0.8 RC1 review and A0.8 RC2 routing/recovery/SI analysis.
- [x] Close **V-07** (`CLOSED — OWNER-CONFIRMED COMPATIBILITY`: Sinelink `81000000040` / `850002-05` & `H88222-1.5` leads).
- [x] Specify `R148 = 120 Ω` (`RC0603FR-07120RL`) drop-in BOM change across all variants (`66 → 67` purchasing codes).
- [x] Integrate Phase 2D changes and record final hashes/validator results (PCB raw `1365bfedbf29…`, zero copper change; `ORDER HOLD / NO-GO` preserved pending Phase 3 review and open gates).
- [ ] Reconcile live shopping carts in **Phase 4** (separate from CAD BOM).
- [ ] Close remaining holds: `V-08`, `V-09/USB-01`, `V-10`, `P-03/P-05/P-09`, production-file CAM approval, renewed release provenance, and battery hold.
- [ ] Authorize and complete bare-PCB fabrication, incoming inspection, coupons, and assembly.
- [ ] Implement A0.8 dual-slot firmware (postponed until after PCB/components are ordered; docs-only contract active now) and raw PC recorder updates.
- [ ] Complete dummy-fixture bench qualification and whole-system electrical safety review before any scalp testing.
- [ ] Record repeatable EEG, then evaluate baselines and a CNN across sessions.

## Experiments and safety

The immediate target is trustworthy 12-channel dummy-input acquisition and, later, a repeatable alpha experiment. Intentional command classification follows measured signal quality. EEG does not directly reveal arbitrary thoughts. Eye and muscle artifacts must be checked, and train/test data must be separated by complete trials/sessions.

This is a body-connected engineering project, not a diagnostic device. **Do not attach electrodes or any assembly to a person or animal.** Shared-ground buffers provide **no galvanic isolation**. All controller power, ground, and signals (including `TP10`) must disconnect before USB can mate, and a connected USB plug must block docking. Battery power, ERC, DRC, and simulations alone do not establish safety.

## Sources and licensing

See [current decisions](docs/DECISIONS.md), [open work](docs/STATUS.md), and [third-party notices](hardware/licenses/). The repository's existing MIT license is preserved for original work. Bundled KiCad library assets retain their own license and design-use exception. No third-party EEG hardware project has been silently relicensed or included.
