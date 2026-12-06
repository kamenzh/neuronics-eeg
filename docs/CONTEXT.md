# Neuronic project context

Prepared 2026-12-01. Repository-verified baseline: `main`, full SHA `77c3dc5cde632337d13722d3eafaf4a7848c5183`, commit subject “Harden A0.5 EEG contact protection and Nano harness, validate PCB and fabrication data”, dated 2026-11-21. Repository: https://github.com/kamenzh/neuronics-eeg. Supplied project attachment `Github-repo.txt` identifies this repository.

## Scope and evidence

This handover combines the checked-out repository with the available conversation history/excerpts and memory summary. It cannot certify access to every historical turn, attachment or supplier email. Repository files were inspected directly; physical status and user intent from chat are labeled separately. Existing detailed reviews and machine-readable evidence remain authoritative within their recorded revision/scope. No new electrical design or medical compliance determination was performed during migration.

## Purpose and requirements

**Conversation-reported:** Kamen wants an affordable working EEG/BCI project for TUES/VMKS, demonstrations and possible research/awards, eventually controlling left/right/up/down and potentially a robotic arm. Earlier discussion favored SSVEP first, then motor imagery/P300; these are directions, not an implemented protocol. CNNs/transformers were discussed but no architecture was chosen. The current repository puts trustworthy acquisition and repeatable eyes-open/closed alpha ahead of command classification.

The selected system has eight simultaneous recording channels, one shared reference and one bias contact: ten physical electrodes but only one eight-channel ADS1299. Initial acquisition target is 250 SPS/channel, gain 12, 24-bit signed output. The desired product is battery powered and wirelessly records to a PC; Raspberry Pi 4B is a possible later host from conversation, not an implemented dependency. Training is planned on the PC. Reliability, raw data integrity and honest task-specific evaluation precede ML/live robotics.

**Budget/ownership from conversation and repository:** self-solder bare boards; Kamen has a soldering tool, flux and solder wire. Delivery to Bulgaria. Earlier total estimates of roughly €220–445 and four-channel chip discussion around €48 are historical planning, not current quotes. No order has been placed according to the last available project records. Reconfirm before buying. The selected P4 connects externally through J11.

## End-to-end architecture

Electrode contacts → protection/filter networks → ADS1299 internal PGAs and simultaneous ADCs → buffered 3.3 V SPI → external Waveshare ESP32-P4-WIFI6-DB with ESP32-C5 radio → wireless packets → PC raw recorder/plots → later preprocessing and task classifier/control.

The ADS1299 already provides amplification and conversion; no extra high-gain AFE is assumed. The MCU's internal ADC does not measure EEG. Nominal 24-bit output does not imply 24 noise-free bits. REF is the shared measurement reference, not PCB ground; BIAS is an output, not protective earth. All eight INxN pins are directly tied to `REF_FILTERED`; SRB1/SRB2 are unused.

## Current hardware: A0.5

| Block | Exact current selection/configuration | Evidence/limit |
| --- | --- | --- |
| U1 | ADS1299IPAG, TQFP-64, 10 × 10 mm, 0.5 mm pitch | One eight-channel IC; ADS1299IPAGR is the same PAG package with reel packaging |
| Recording/REF resistance | R1–R18: 18 × RT0805BRD07100KL, 100 kΩ, 0.1%, thin film, 0805; two in series per contact | A0.5 supersedes 10 kΩ pairs |
| Input capacitors | C1–C8: C0805C471F5GACTU, 470 pF, 1% C0G; C9: C0805C331F5GACTU, 330 pF, 1% C0G | C9 compensates an illustrative shared-reference loading model; not measured |
| D1–D9 | BAV199,215 dual rail-clamp networks | Leakage/offset, internal clamp stress and transients remain to qualify |
| Bias | R20 1 MΩ with C10 C0805C152J5GACTU 1.5 nF; R21/R22 each 499 kΩ RC0805FR-07499KL in output | Internal midpoint around 2.5 V; initial bias amplifier/lead-off disabled |
| Analog regulator | U2 TPS7A2450DBVR, fixed 5 V | Unipolar analog rails; noise/thermal/startup unmeasured |
| Digital regulator | U3 TPS7A2433DBVR, fixed 3.3 V | AFE/buffer-side supply, not the controller radio supply |
| Discharge loads | R50/R52 each RC0805FR-07499RL, 499 Ω, 1%, 0.125 W AVDD→GND; R51 RC0805FR-071KL, 1 kΩ DVDD→GND | Two analog paths; R52 has separate ground via; common copper/ground still shared |
| Battery branch | F1 Bourns MF-MSMF014-2, 1812; D10 SS14-E3/61T; SW1 external-switch header | PTC hold/trip 140/340 mA at 23 °C, R1max 6.5 Ω at specified conditions; not electrode current limiter |
| Interface buffers | U4/U5 TXU0304PWR, separate HOST_3V3/DVDD_3V3 ports | Power-off tolerant digital buffering, default disabled; no galvanic isolation |
| Logic conditioning | R30–R35 10 kΩ default pulls; R41–R48 RC0805FR-0733RL 33 Ω damping; R49 10 kΩ | Startup/edge behavior needs bench checks |
| Reference/reservoirs | C29/C42 C1210C226K3RACTU, 22 µF each; C24 T491B107M006AT, 100 µF; selected LDO outputs 4.7 µF | 44 µF reference nominal; modeled 20.44845 µF corner is not guaranteed effective capacitance |
| Electrode jacks | J1–J10 P1 Technologies 36619 / 8R003661901F | Eight channel jacks, J9 REF, J10 BIAS; real mating unverified |
| Headers | J11 Würth 61301221121, 2 × 6 at 2.54 mm; SW1 61300211121; J12 JST B2B-XH-A(LF)(SN), 2.50 mm | SW1 BOM item is a header, not the offboard switch |
| PCB | 88 × 90 mm, four copper layers; 110 electrical components + H1–H4 mechanical holes | Current candidate, no manufactured board |

Complete remaining capacitor/passive choices and quantities are in `hardware/bom/bom-review.csv` and `hardware/bom/bom-candidates.csv`: 29 groups, 27 distinct candidate MPNs. Do not reconstruct a purchasing list from this abbreviated table. `hardware/parts.json` is the editable candidate catalog; `hardware/design.json` records generated components/nets/placement.

Layer roles: F.Cu components/local signals, In1.Cu dedicated continuous ground plane with no signal tracks, In2.Cu crossovers plus ground fill, B.Cu other signals/shared reference. Ground pours begin behind raw connector terminals around x=69 mm; host digital routing is constrained right of x=103 mm. Nominal project rules include 0.20 mm clearance, 0.15 mm minimum trace and 0.60/0.30 mm vias. Shop process/stack-up acceptance remains open.

Socket geometry: one 2.10 mm signal hole plus two isolated 4.20 × 2.10 mm plated slots per jack; slot centers 10.16 mm longitudinal and ±2.54 mm transverse from signal, adjacent jack pitch 8.20 mm. J11/SW1 holes are nominal 1.10 mm, 1.70 mm pads; drawings recommend 1.10 ±0.15 mm. J12 finished holes require 1.00–1.05 mm (1.00 +0.05/−0, not ±0.05). Physical seating, adjacent plug clearance, extraction-load support and fabricator tolerances remain open.

## Controller and cable contract

Kamen selected the Waveshare ESP32-P4-WIFI6-DB on 2026-12-06 and reports owning an ESP32-WROOM and an S3-Zero. P4 purchase is unconfirmed. The [controller integration record](CONTROLLER_AND_ELECTRODES.md) lists the EEG-side J11 functions. The GPIO numbers in `hardware/interface.json` belong to the historical Nano harness. P4 pin allocation and verification are pending.

## Power and service concept

The six-AA candidate feeds the AFE at J12.1 positive/J12.2 ground. A separate protected P4 branch requires input, regulator, fuse and total-load review. The previous Nano VIN calculation does not cover the P4.

A0.5 AFE budgets: 52 mA analog +14 mA digital =66 mA. At 7.2 V pack, 6.5 Ω PTC, 0.5 V diode and 0.1 V wiring drop, modeled regulator input is 6.171 V. Upper dissipation estimates: U2 0.276 W, U3 0.098 W; U2 temperature-rise estimate 46 °C uses a datasheet board, not measured Neuronic thermal performance.

Future recording/service separation is a **pending mechanical requirement**: removable P4 carrier disconnects every signal, supply and ground before an insulating wall permits USB insertion; a USB plug prevents docking. Cover other service/test ports. Verify partial insertion and absence of continuity in service position, then perform appropriate insulation/leakage qualification. Ordinary ribbon wiring or a software mode cannot implement this exclusion. Shared-ground buffers are not an isolation barrier. See `A0_5_PROTECTION.md`.

## Electrodes and procurement questions

Planned, unpurchased lead set: Sino-k SGE117DN, ten gold-plated cup leadwires, product variant `42757052924081`: https://www.sinokmed.com/collections/ecg-cables/products/eeg-cable-10-leadwires-golden-plated-cup-electrodes?variant=42757052924081 . Allocate eight to channels, one REF, one BIAS. Lead colors do not define scalp positions. Assumed 1.5 mm touchproof/DIN 42802 compatibility with P1 sockets is **unverified**. Listing text “cable diameter:1.9m” is ambiguous, not a valid dimension/capacitance input. Kamen reported emailing Sino-k for mating dimensions; reply is not available in the inspected sources.

Historical questions: ADS1299IPAGR out of stock at Digi-Key, ten 8R003661901F sockets around €50, TME shipping around €12 for RT0805BRD07100KL, and proposed Panasonic ERA-6AEB104V from Digi-Key. These are conversation-reported procurement concerns, not current availability or approved replacements. Current A0.5 catalog still specifies RT0805BRD07100KL; do not silently substitute ERA-6AEB104V. Confirm tolerance, noise, package and fault assumptions before any substitution. Signa Gel/Spectra 360 were discussed; no conductive paste/gel choice is frozen. A historical shopping spreadsheet is not a release BOM.

## Acquisition implementation contract (not runnable software)

SPI mode 1, MSB first, initially 1 MHz. A frame is 3 status +8 ×3 channel bytes =27 bytes, 6,750 raw bytes/s at 250 SPS before metadata; ideal transfer 216 µs per nominal 4 ms period. Validate status prefix `1100`, preserve channel order, sign-extend 24-bit two's complement. Register readback must mask reserved/read-only bits correctly.

| Register/mode | Initial intended value |
| --- | --- |
| CONFIG1 | 0x96, nominal 250 SPS |
| CONFIG2 internal test / short-or-external | 0xD0 / 0xC0 |
| CONFIG3 | 0xE8, reference on, internal bias reference, amplifier off |
| CH1SET–CH8SET internal test / internal short / external | 0x55 / 0x51 / 0x50 |
| BIAS_SENSP/N, LOFF_SENSP/N, LOFF_FLIP | 0x00 |
| GPIO | 0x0F, inputs |
| MISC1, MISC2, CONFIG4 | 0x00 |

Gain 12 uses field `101`, not gain-24 field `110`; SRB2 stays off. Verify against TI tables before implementation. At boot IF_EN and six host outputs stay LOW, conversions require explicit bench wake/configure. After verified supplies, enable buffers, release PWDN, satisfy TI startup interval **and VCAP1 >1.1 V** (no firmware monitor exists), reset, issue SDATAC before register access, verify `(id & 0x1f) == 0x1e`, configure/read back, settle reference and start acquisition. Do not require a fixed ID byte 0x3E. Reference expected near 4.5 V when enabled; valid analog common mode is around 2.5 V, not automatically ground. Shutdown stops conversions, asserts RESET/PWDN LOW, disables IF_EN, then removes power.

Keep DRDY ISR short; bounded acquisition queue and separate network task. Count missed events, overlapping reads, queue overruns and timing gaps; ISR counts alone do not prove all edges were serviced. PC records raw codes, unmodified frames, channel order, gain/reference configuration, device/acquisition and arrival times, sessions/counters, losses, duplicates/reorders. Display filtering cannot overwrite originals. No packet transport/schema, pinned firmware framework or runnable build is selected. Vouch's PlatformIO/MQTT details do not apply here.

## Software and experiments

`firmware/`, `software/`, `ml/`, `experiments/` contain README specifications, not implemented acquisition, a recorder or trained models. Receiver milestone: raw capture, plots, clipping/noise indicators, loss/timing report. Then repeatable alpha with artifact checks after system acceptance; then a specific task and spectral/CSP/linear baseline, with CNN only when justified. Split by complete trials/sessions; report montage, calibration, held-out-session results, confusion matrix, latency and false commands during idle. Eye/muscle confounds must be tested. Motor imagery and SSVEP need different montage coverage; no fixed montage is selected. Arbitrary thought reading or dexterous arm control is not guaranteed by eight channels. Public datasets can support software work while hardware is pending.

## Repository map and toolchain

| Path | Role |
| --- | --- |
| `hardware/kicad/neuronic.kicad_pro` | Open with KiCad 9; main `.kicad_sch` plus `inputs`, `power`, `interface` child sheets and authoritative routed `.kicad_pcb` |
| `hardware/kicad/Neuronic.kicad_sym`, `Neuronic.pretty/`, library tables | Bundled symbols/footprints; original derived socket footprint; not vendor validation |
| `hardware/interface.json`, `parts.json`, `design.json` | Interface contract, editable catalog, generated design record |
| `hardware/bom/` | Per-reference/grouped candidate BOMs |
| `hardware/validation/` | Netlist, CLI/hash records, connectivity/pad/routing checks, electrical/contact/input models, previews; `measurements/` for actual measurements |
| `hardware/fabrication/A0.5/` | Current bare-board/hand-assembly candidates, manifests and Gerbonara verifier; A0.4 is historical |
| `docs/reviews/independent-577aad8-2026-11-17/` | Original independent report, ENGINEERING, SOURCES, VERIFICATION_PLAN and evidence |
| `tools/` | Generation, validation, models, preview and guarded routing tools |
| `tests/test_workflow_guards.py` | Nine existing workflow regression tests |
| `hardware/licenses/`, `LICENSE` | KiCad asset notices and original MIT licensing |
| `docs/archive/initial-README.md` | Historical CortexLink README; current project is Neuronic |
| `data/` | Private raw recordings intended to stay out of Git |

Historical verified toolchain is KiCad 9.0.2 with compatible `pcbnew` Python bindings, typically Linux `/usr/bin/python3`; generic runtime Python may lack pcbnew. Gerbonara 1.6.3 independently parses CAM. Historic intermediate routing used Freerouting 2.1.0/Java 21; see `hardware/routing/README.md` for provenance, not a requirement to reroute. There is no pinned firmware or ML environment yet. New KiCad saves may upgrade files; preserve coherent sources/libraries together. 3D bodies are not all bundled.

Run from repository root when authorized to refresh generated evidence:

```bash
/usr/bin/python3 tools/validate_kicad.py
/usr/bin/python3 tools/check_routing.py
python3 tools/prepare_bom.py
python3 tools/review_electrical.py
python3 tools/check_contact_faults.py
python3 tools/simulate_input.py
/usr/bin/python3 -m unittest discover -s tests -v
python3 tools/render_previews.py
```

Windows CLI example (substitute installed path and available Python launcher):

```powershell
py tools/validate_kicad.py --kicad-cli "C:\Program Files\KiCad\9.0\bin\kicad-cli.exe"
```

These scripts can overwrite tracked evidence. For inspection/docs-only checks use a disposable copy or read recorded results. For intentional copper edits only: `/usr/bin/python3 tools/route_hardware.py fill` or KiCad `B` refills zones and changes hashes. Guarded routing examples:

```bash
/usr/bin/python3 tools/route_hardware.py export --output-dir /tmp/neuronic-routing-job
/usr/bin/python3 tools/route_hardware.py import --manifest /path/job.json --session /path/job.ses --session-sha256 ACTUAL_SHA256
```

CAM verifier: extract `Neuronic-A0.5-bare-board-review.zip` to a temporary directory, then run `python3 hardware/fabrication/A0.5/verify_cam.py /path/to/extracted-cam`. It requires Gerbonara. Inspect `manifest.json` hashes before using output. Neither generation nor routing should run simply to open or migrate the project.

Primary sources and exact prior checks are linked in `DESIGN_DECISIONS.md`, `CONTROLLER_AND_ELECTRODES.md`, `A0_5_PROTECTION.md` and the independent review `SOURCES.md`. Source URLs are preserved references; current availability/specification changes were not re-researched in this documentation migration.
