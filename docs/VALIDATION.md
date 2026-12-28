# RC3.1 first hardware validation

**28 December 2026 · Awaiting parts.** All physical results are pending. The first milestone is a traceable recording from the six-channel base on a dummy source, a repeat after reconnecting and a captured fault that the system detects. Twelve-channel work follows the base checks. Keep electrodes off people and animals.

[Bench plan](../hardware-a0.8/BENCH.md) · [Assembly order](../hardware-a0.8/ASSEMBLY.md#3-order-of-work) · [Startup decision](ADC_STARTUP.md) · [First visit](FIRST_BUILD.md) · [Blank report](BUILD_REPORT.md)

## Dashboard

The fourth column describes the strongest relevant preparation available before delivery. Only the last column records reviewed outcomes for a particular build. Keep failed attempts alongside any correction. This index does not replace the numbered steps, instrument checks or stop conditions.

| ID | Scope | Review item | Before delivery | Reviewed outcome |
| --- | --- | --- | --- | --- |
| LAB | Shared | Lab setup, fixture and instrument checks | Planned | Pending |
| USB | Shared | Carrier, harness, L6 key and both USB exclusion checks (V-09) | Geometry checked | Pending |
| B-IN | Base | Receiving, C120 footprint, parts and soldering practice | Files checked | Pending |
| B-CS | Base | Written startup decision covering the base | Open | Pending |
| B-A4 | Base | A4 interruptions, F-01 | Simulated | Pending |
| B-A | Base | Full Test A including A4 | Calculated | Pending |
| B-B | Base | Test B with U1 absent | Design checked | Pending |
| B-C | Base | Test C including C3, C4, C5 and C6 | Simulated logic | Pending |
| B-G | Base | Test G on six channels and G1 repeat after reconnect | Synthetic practice | Pending |
| X-IN | Expansion | Receiving, C120 footprint and fitted options | Files checked | Pending |
| X-CS | Expansion | Written startup decision covering the expansion | Open | Pending |
| X-A4 | Expansion | A4 interruptions, F-01 | Simulated | Pending |
| X-A | Expansion | Full Test A including A4 | Calculated | Pending |
| X-D | Expansion | Test D alone with test plug | Design checked | Pending |
| FIT | Stack | Socket practice, five mating cycles, seating and height (V-08, V-10) | Calculated | Pending |
| S-E | Stack | Test E including shared clock, skew and recovery | Simulated logic | Pending |
| S-F | Stack | Test F including the common stop | Simulated logic | Pending |
| S-G | Stack | Test G on twelve channels | Synthetic practice | Pending |
| SAFETY | System | Fault and leakage review of the complete system | Open | Pending |

See the [hardware evidence](../hardware-a0.8/VERIFICATION.md), [simulation results](STATUS.md) and [remaining firmware tests](../firmware/neuronic_s3/docs/HARDWARE_ONLY.md). A4 on one board says nothing about A4 on another. An accepted startup decision must name the applicable variants. Keep U1 sealed pending that decision and each board’s prerequisites. Repeat the setup checks on every visit. Never repeat A or B with U1 fitted.

## Rehearse without equipment

From the repository root in the [recorder environment](../software/README.md), choose a new folder outside the checkout and all real visits.

```powershell
$practice = "$HOME\Neuronic-practice\rc31-01"
python tools/rehearse.py "$practice"
Invoke-Item "$practice\base.html"
```

Open `stack.html` to compare the twelve protocol triangles. Every frequency peak should match its channel number in hertz. The two clean synthetic runs have equal amplitudes. Both `loss.html` and `skew.html` must withhold the spectrum. Inspect the missing indices in the former and the timestamp difference in the latter. These files are exercises only.

## Record the build identity

Use the exact commit of the firmware run. Its release artifact includes the five files for the module and `rc31-build.json`. Download that artifact from the trusted workflow for the commit being used and expand it into a new private folder. Check the recorded commit against the run. A pull request build and the resulting main build can have different revisions. Keep the matching checkout, artifact and visit together.

```powershell
$bundle = "$HOME\Neuronic-lab\release"
python tools/build_manifest.py check "$bundle"
```

For a fresh local ESP-IDF 5.5.7 [release build](../firmware/neuronic_s3/README.md), use `python tools/build_manifest.py make firmware/neuronic_s3/build/release` once after building from a clean checkout. The [manifest tool](../tools/build_manifest.py) checks the released PCB and archives, the SDK configuration on creation, the firmware revision in the app, its ELF digest, flash layout and artifact hashes. It records Git trees for the hardware, firmware, pulse source, recorder, guide and tools. Keep the exact binaries. Recompiling elsewhere can change binary bytes. These checks establish consistency with a chosen source and artifact. They cannot authenticate the publisher, inspect a flashed device or qualify the hardware.

## Keep a private first-build report

Reserve two different labels. Replace the example paths and labels below. Run the first command once. When preparing a source-only register before a binary exists, omit `--bundle` and keep the later verified binary manifest with the visit. Check the actual module’s HELLO revision, build and dirty flag against the selected artifact when testing becomes possible.

```powershell
$lab = "$HOME\Neuronic-lab\rc31-pair-01"
python tools/first_build.py init "$lab" --base B01 --expansion X01 --bundle "$bundle"
python tools/first_build.py report "$lab" --out "$lab\before.html"
```

The [register](../tools/first_build.py) creates `build.json`, `findings.md`, `attempts.jsonl` and an empty `visits` directory. Keep the numbered visit folders there, with originals, reviewer decisions, measurements, settings, photos and captures. Record the setup check every visit on the visit sheet. Use LAB in the register for the overall fixture review. Use a completed human review note such as Markdown or a signed PDF. Keep machine output alongside it. Enter a reviewed visit summary only when the corresponding evidence exists. For example, after a real A4 measurement awaiting review, with the correct names substituted, run

```powershell
python tools/first_build.py record "$lab" B-A4 MEASURED --file "visits/01/A4.md" --reviewer "reviewer ID" --note "visit 01, base B01, scope settings and traces in A4.md"
python tools/first_build.py report "$lab" --out "$lab\after-01.html"
```

MEASURED means a real observation awaits a decision. PASS and FAIL transcribe a reviewer’s written decision. For B-CS and X-CS use a decision covering that variant. A deferred review stays pending. Use a new summary file for every decision or retest. Never enter a synthetic example as a real result. The report checks referenced files for changes and marks missing or newer prerequisites for review. It trusts the reviewer’s identity, scope and interpretation. It cannot authorize assembly, decide whole-system safety or detect an omitted attempt. Back up the entire register independently. If a board, configuration or build changes, retain the previous register and start a separate one. Do not repeat an unsafe procedure to fill a row.

## Compare two dummy recordings

Use the [single-epoch report](FIRST_BUILD.md#print-a-private-report) first. Then select two different finalized boot folders from recordings made under the same G1 conditions, before and after the planned reconnect. Confirm the same physical boards, divider, dummy source, gain, firmware, radio state and instrumentation. A setup label only records that check.

```powershell
$first = "$lab\visits\first\capture\boot-folder"
$repeat = "$lab\visits\repeat\capture\boot-folder"
python tools/compare_runs.py "$first" "$repeat" --setup "B01 fixture 1" --out "$lab\repeat.html"
```

The [comparison](../tools/compare_runs.py) requires raw.bin and the matching decoded files in each capture. It replays the bytes into temporary space, compares decoded files, checks the entire capture for transport problems and checks the selected epochs for quality and timing faults. It accepts only matching origins and configurations with normal inputs, gain 12 and BIAS off. Hardware comparisons require a clean release HELLO, matching ADC revisions and one CONFIG readback per board consistent with [the firmware register image](../firmware/neuronic_s3/components/neuronic_core/src/regs.c). A blocked comparison leaves the individual reports available for diagnosis.

It uses [Test G processing](../software/neuronic_recorder/noise.py) on exactly 15,000 samples after the first 500. Check the 0.5–40 Hz RMS, 49–51 Hz energy, channel offsets and common share. DRDY periods use consecutive samples only. Stack skew includes timestamp uncertainty when checked against the recorder limit. Reconnect differences have no automatic threshold. The separate G10 limit applies to its own BIAS procedure. Neither analysis changes the recorder’s verdict.

## Publish only after review

Keep the entire private register out of Git. Prepare a separate [first-build report](BUILD_REPORT.md) with anonymized board codes, revision, instrument uncertainty, relevant limits, sanitized dummy results, failed attempts, repairs and outstanding limitations. Check that the summary matches the originals before updating this table in a reviewed change. Link each outcome to that report. Leave unresolved or unmeasured items open.
