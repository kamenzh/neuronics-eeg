# Neuronic decisions and rationale

Prepared 2026-12-01 against A0.5 at `77c3dc5cde632337d13722d3eafaf4a7848c5183`. This is a migration index over retained engineering records, not a replacement for their calculations. “Selected” means a documented design choice; “verified” means checked within the stated scope, never automatically physically proven.

## Current decisions

| Topic | Latest decision and reason | Alternatives/history and limits |
| --- | --- | --- |
| Outcome | Build a working affordable eight-channel EEG system, then demonstrate EEG and specific BCI tasks | Kamen rejected bench-only as the final goal. Bench-only describes the current evidence/use restriction, not a permanent product definition |
| Channels | Full eight-channel ADS1299; 8 recording + REF + BIAS =10 contacts | Earlier 5/6-ADC and four-channel options were discussed for cost. Eight channels preserve montage flexibility for later MI/P300/SSVEP work. REF/BIAS do not require a second ADC |
| AFE | One ADS1299IPAG or packaging-equivalent ADS1299IPAGR | Integrates low-noise PGAs and simultaneous ADCs. Separate high-gain preamp chain not assumed; stock shortages do not authorize a pin-incompatible substitution |
| Controller | Owned Waveshare ESP32-S3-Nano, external cable | Classic ESP32 DevKitC, S3-Zero and XIAO ESP32S3 are capable alternatives; Teensy 4.1 discussed but not selected. Accessible headers/buffering margin favored Nano over purchasing another board |
| Analog supply | Unipolar 5 V, separate 3.3 V ADC digital LDO | Avoids initial negative-rail generation. Cannot blindly copy ±2.5 V reference designs; PGA common-mode/offset headroom must be checked |
| Power | Six-AA alkaline candidate, separate protected AFE/Nano branches, no onboard charging | Do not feed Nano radio load from AFE LDOs. Nano documented VIN/onboard buck makes a separate 5 V buck unnecessary in principle. Pack droop/runtime/cutoff remain unqualified |
| Shared reference | Direct REF_FILTERED to all eight INxN; MISC1=0x00, SRB2 off | Valid connectivity, but eight input loads create CMRR/leakage sensitivity. No reference buffer added merely because a review suggested investigating one |
| Digital interface | Two TXU0304PWR buffers, separate supply ports, default-disabled IF_EN | Improves power-off GPIO behavior over direct host wiring. Does not isolate common ground or solve analog injection/all brownouts |
| Acquisition | Start at 250 SPS, gain 12, mode-1 SPI at 1 MHz | 500 SPS is a later configurable option. Gain field 101 is 12; 110 is 24. More gain trades away offset headroom |
| Software milestone | Raw, timestamped eight-channel recording and loss accounting before classifier/UI/control | No implemented firmware or selected framework. Models need reliable data first; preserve raw codes and visible gaps |
| Classification | Reproducible alpha first; then task-specific baseline and optional CNN | Conversation direction was SSVEP then MI/P300/robotic arm. No CNN/transformer architecture chosen; nominal channel count does not prove command accuracy |
| PCB/assembly | Four-layer 88 ×90 mm board, bare fabrication + hand assembly | Budget constraints motivated self-soldering. 0.5 mm ADS lead pitch still needs practice/inspection. Bare-board purchase does not include parts/assembly |
| Electrodes | Planned Sino-k SGE117DN ten-lead gold cups; P1 36619 / 8R003661901F PCB sockets | Old bench headers removed. Assumed DIN 42802/1.5 mm mating is not established by listing/drawings of only one side |
| Service/recording | Self-contained battery/wireless system with mechanically exclusive USB service access | Software modes, unplugging J11 alone or opening one switch do not eliminate every ground path. Supporting simultaneous wired service and electrodes would need a separately engineered isolation architecture |
| Data/validation | Private raw data, by-session/trial evaluation, independent tests with explicit limitations | Avoid overlapping-window train/test leakage, artifact-driven BCI claims and treating calculation/CAD passes as measurements |

## Revision history and supersession

| Checkpoint | Verified repository event | What future work should retain |
| --- | --- | --- |
| `ae7d76e` | Initial KiCad scaffold | Removed empty duplicate scaffolds remain in history; do not restore them as current project |
| `1b0b3a1` | A0.1 review/controller/electrode interface | Early scaffold review is historical |
| `558886f` | Routed A0.2 with touchproof sockets/revised power | Followed by review record `0d6456d`; not the current board |
| `577aad8a8dee0c60e3b7e949f6b8f7cf200fe180` | A0.3 routing/power-off interface fixes | Revised VREF/VCAP/AVDD1 routing, 10 kΩ control pulls, TXU buffers, reference capacitance and socket slots are actual CAD changes |
| `1367dec0899dac2f102ababbc832da4221518e8a` | Independent report/evidence for `577aad8` | Original report remains under `docs/reviews/independent-577aad8-2026-11-17/`; findings refer to that hardware SHA |
| `5f66e69` | Connector desk audit and working-system acceptance gates | Documents real physical uncertainties and corrects stale BOM prose; did not change A0.3 copper |
| `28ae3f751531006933af10b0016d3b9cb3ce4e8b` | A0.4 rail discharge/header drill changes and fabrication data | J11/SW1 holes enlarged; R50/R51 discharge loads added; previous strict footprint-filter warnings addressed |
| `77c3dc5cde632337d13722d3eafaf4a7848c5183` | A0.5 contact protection, extra analog discharge, PTC and harness keying, checked fabrication data | Current design baseline for this handover |

### Why A0.5 changed protection

A0.4's two 10 kΩ contact resistors and sole 1 kΩ AVDD bleed did not meet the LDO's `VOUT ≤ VIN +0.3 V` constraint in several modeled unpowered-input cases. One 5.1 V input with one resistor shorted gave about 0.472 V AVDD; nine intact 10.2 V paths gave about 3.21 V using an ideal zero-drop clamp model. The absence of a person in this model matters: it evaluates LDO rail injection, not body safety.

A0.5 uses two 100 kΩ 0.1% resistors per recording/REF path, two independent 499 Ω AVDD bleeds, and 1 kΩ DVDD bleed. F1 changed from MF-MSMF010-2 (100/300 mA hold/trip, R1max 15 Ω) to MF-MSMF014-2 (140/340 mA, R1max 6.5 Ω under stated conditions). The larger loads increase the AFE budget to 66 mA; lower PTC resistance improves conditional low-pack headroom. R52 has its own ground via, but common ground/copper faults are not independent.

The 138 positive steady-DC contact cases now stay below 0.3 V with the model's zero-drop clamps, VIN=0, no credit for other loads, −2% contact/+2% bleed resistance envelope and one listed resistor fault at a time. Worst actual model output is 0.2380112258737444 V; status rounds upward to 0.2381 V. See `hardware/validation/contact-faults.json`. This excludes capacitor charge, fast/negative transients, ESD/mains, common-ground/copper loss, both bleeds lost, faults ahead of resistors and USB/instrument leakage.

Increasing resistance lowers conditional fault current but raises noise, leakage offset and source-impedance/CMRR sensitivity. C1–C8 changed from 1 nF to 470 pF and C9 to 330 pF; the reference value compensates a *typical illustrative* extra 7 ×20 pF load, not a guaranteed input capacitance. A0.5 model predicts differential resistor noise 0.512 µV RMS over 0.5–40 Hz before other noise. At 60 Hz one corner gives 63.4 dB balanced rejection, 55.9 dB with 5 kΩ record-side imbalance; with 10 pF/input the balanced case falls to 44.5 dB. Physical measurements must decide acceptability; the model is not a full ADC/SPICE simulation or bias stability analysis.

Conditional body-path examples are separate: 5.1 V internal rail fault through an intact pair can permit 26.0 µA, one resistor short 52.0 µA; nine intact common-source/common-return paths about 234 µA aggregate. At 10.2 V with one 98 kΩ surviving resistor, about 104 µA is possible with either polarity. These are source/return assumptions, not safe-current approvals. Protection architecture remains subject to qualified complete-system review.

### Harness correction

An old reverse J11 insertion could place host 3V3 on grounded pin 2. A0.5 isolates pad 2 and requires removal of its exposed mating post, blocked socket cavity, no wire and a captive guide against offset mating. Pin 1 remains GND; pin 11 HOST_3V3 and pin 12 GPIO6/IF_EN supersede A0.2 values. Keying assembly/continuity and service carrier exclusion still need implementation and inspection.

## Findings disposition and lessons

The November 17 independent report's IR-01 through IR-10 are revision-local identifiers; older reviews reuse identifiers for other findings. Use the report path and SHA when discussing them.

- IR-01: complete-system protection/person-use readiness remains open. Fuses, touchproof sockets, batteries and buffers do not individually close it.
- IR-02: A0.5 improves a bounded positive DC injection problem; analog sequencing, transients, negative injection and all supply states still need testing.
- IR-03: reference/VCAP capacitance/layout improved in A0.3; effective capacitance, startup and noise need measurement. Typical derating curves are not guaranteed values.
- IR-04: shared reference/source impedance and CMRR remain open; do not declare a fatal shared-reference defect solely from a sensitivity model.
- IR-05: bias compensation/stability remains open. The 1 MΩ/1.5 nF feedback corner does not prove phase margin. Initial tests keep bias/lead-off disabled.
- IR-06: drawing/CAD fit audit exists; Sino-k mating, sample/coupon fit and enclosure support remain open. J11/SW1 bore updates and J12 tolerance correction are newer evidence, not proof of actual assembly.
- IR-07: A0.3 strict-category DRC disclosed 13 footprint-filter warnings (J1–J10, J11, J12, F1), not shorts/unconnected nets. A0.4 documents exact footprint filters and enabling five formerly ignored categories to clear those warnings. Manufacturing process/CAM acceptance remains open even though A0.5 files exist.
- IR-08: acquisition/recorder still absent. A plausible pin/register contract is not a build or measured recording.
- IR-09: routing opportunities need edge/noise measurements; no established need for a wholesale reroute. The original measurements describe A0.3, not automatically A0.5.
- IR-10: stale BOM prose was corrected. A0.3 counts 107 components/25 groups/23 MPNs are historical; A0.4 had 109 components; current A0.5 is 110/29/27. Procurement is still separate.

CAD consistency guards share some generator assumptions; an independent physical pin/data-sheet audit is still necessary. Validation must start with a fresh KiCad netlist, not reuse failed/stale exports. Routed imports need revision/hash checks and must preserve working copper on failure. Nine workflow tests cover specific failures; they do not prove every router path or analog function. Do not rerun an archived partial SES to “restore” the board.

The old acceptance plan and several beginner/workspace/routing guides say no fabrication data exist or hardware is still A0.3. Those statements describe earlier work. Kamen later explicitly requested resolving concerns and preparing fabrication files, and A0.4/A0.5 archives now exist. Manufacturer selection, ordering, assembled-system testing and final person-use acceptance remain pending. For current values use A0.5 sources; preserve historical reviews rather than editing their findings retroactively.

## Open decisions, not silently settled

- Exact Sino-k plug/shroud dimensions and physical mating; supplier reply absent.
- Qualified whole-system fault/leakage requirements and implemented service enclosure/interlocks.
- Final battery holder, switch, cables, insulation, mechanical support, warm PTC/radio droop and undervoltage behavior.
- Whether measured noise/CMRR/bias behavior requires a buffered reference or other redesign.
- Final shop stack-up, copper weight, mask/finish, slots/holes tolerances and delivered quote.
- Live stock/price for ADS1299 and sockets; whether Panasonic ERA-6AEB104V can replace the selected 0.1% input resistor. No approved substitution is recorded.
- Firmware framework/toolchain, wireless protocol/schema, recorder format, pinned dependencies, exact montage and classifier experiment.

Carry forward user intent, not accidental promises: “final working board” does not guarantee a first-spin success, and no absence of bench evidence should be hidden by renaming the revision.
