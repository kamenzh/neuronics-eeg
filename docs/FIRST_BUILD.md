# A0.8 RC3.1 first-build evidence

**Blank worksheet. No physical results have been entered.** Use this alongside the [build guide](../build/README.md), [bench plan](../hardware-a0.8/BENCH.md) and [six printable lab cards](LAB_CARDS.pdf). All electrical work here is for dummy loads only. Keep people and animals disconnected. A software pass cannot release a physical hold.

Use the [validation dashboard](VALIDATION.md) to rehearse, check release files and initialize a private record. Keep the [first-build report](BUILD_REPORT.md) with the visit folders.

## Preserve one chain of evidence

Use one physical label for each PCB, a separate label for each stack and a dated folder per visit outside Git. Keep the same serials throughout a report. On the first use of a stack record the base ID and the expansion ID separately. Record the supply model and terminals, meter and probe IDs, instrument accuracy, acquisition settings, ambient temperature and a wiring photograph. Give each attempt an ID. Retain the failed attempt alongside the correction and new capture.

- **Sheet 1** goes on the bench every visit. Record the starting state, last passed step and next permitted action. Open a new visit when equipment changes. Save a copy of the guide export, report JSON and Markdown, raw recorder files, scope captures and settings, then check those copies open.
- **Sheet 2** records the manual and three resistance checks. Confirm each current limit by the supply manual. The 330 ohm, 0.5 W resistor checks polarity and voltage only. It draws about 26 mA at 8.5 V. Switch off and verify below 0.1 V before wiring or removing this load. Verify all four pulse heights on each Test A visit. Include the two scope channels, both time bases, memory and peak detect. Check the lead for the particular board. Stop on unknown, stale or failed evidence.
- **Sheet 3** records [mechanical checks V-08 through V-10](../hardware-a0.8/VERIFICATION.md). Select flat boards, check actual spacers and feet against the BOM, and check for bottoming. The warning about `971100354` is specific to that part. A different part still needs a fit check. Require the printed guard and L6 key. Run the [unpowered USB exclusion tests](../hardware-a0.8/harness/HARNESS.md) in both directions. Remove the entire module before using USB.
- **Sheet 4** records the three ordered probe pairs for C5.2, E8 and F3 on the base. Keep real zero and uncertainty evidence. Compare the upper bound with +0.25 V. Follow the prompts for the deliberate host-on case. On a fault, shut down as specified in BENCH section 2.
- **Sheet 5** is additional [firmware evidence](../firmware/neuronic_s3/docs/HARDWARE_ONLY.md). TP8 to clock stop and TP8 to RUN_OK in C6 do not establish the delay from RUN_OK to IF_EN. Use a separate sheet for each combination of base or stack and continuous radio or SPITEST. Preserve at least 20 traces per combination, the longest measured interval, the associated `run_ok_off_ns` and the health report. A missed design target below 2 us calls for review. Above 5 us escalate with the capture and reported status. Use the specified test point, never substitute a pulled RUN_OK wire.
- **Sheet 6** records both post-E7 memory snapshots, radio loss and recovery, actual range and rate, reset cause and the bare-module USB tests. A missing health field stays pending. Keep the deliberate watchdog hang pending until a separate reviewed test build exists. Keep credentials, network identifiers, personal data and private board photos out of public releases.

## Plan visits around shutdown

Test A has about 20 hours of estimated work across both boards with one setup. The cold setup, scope check and interrupter trial take about 110 minutes before the first powered board step. Repeating those checks adds substantial time. Reserve six sessions of up to six hours if available, with extra time for the two-pass trigger method, repairs and repeats. Confirm lab hours, the output manual, scope memory, trigger input, holders and bench access before committing to a date.

The current time estimates total 555 minutes for base A2–A5 and 515 for expansion A2–A5. Across six visits, budget another 6 × 110 minutes for setup, 6 × 20 for shutdown and 4 × 15 for the extra board output checks. That gives 1,910 minutes (31 h 50 min) before restoring fixtures, repeating timing checks, breaks and retests. The remaining 250 minutes are shared. Book extra time if any complete sequence would run past safe shutdown.

On a return visit, use the saved diagram and step record. Repeat output checks with the board disconnected, restore the right fixture, common ground and probe settings with power off, then repeat the interrupter check where required. For interrupted sweep work repeat the matching t0 measurement after restoring the correct load state. Do not rely on an earlier trigger or a stored cursor setting. If the previous state cannot be reconstructed, stop for review.

Obtain a [written startup decision for R86](ADC_STARTUP.md) before opening either U1 bag. Start with the six-channel base. Do not fit its ADC until all of that board's required A and B evidence is good. Do not repeat the empty-board procedure after fitting the ADC. The expansion needs its own successful A tests, its own ADC and the preceding base checks.

Choose a stopping point with the lab lead before starting each block. Finish a complete step and save the evidence. Never pause a live sweep. For normal shutdown turn the generator off, stop conversions and set IF_EN low, switch EEG off then host, confirm both TP5 and TP6 below 0.1 V and disconnect. At restart, check the board identity, last safe state and wiring against photographs, repeat the setup checks with the correct program on the module, and repeat any incomplete measurement. If the preceding powered state cannot be restored from a documented start, return to that test's safe starting sequence.

## Mechanical hold before stacking

Obtain practice stock before soldering irreplaceable sockets. Use the dry gauge, inspect the joints and clean mating length, then demonstrate five unpowered mating cycles with all 36 contacts checked each time. Use an isolated per-contact fixture or an equivalent verified method. Common nets can make an open pin look connected. Keep V-08 open if individual contacts cannot be verified. Measure all four connector-side gaps and record any lift or bow. Nuts must never pull the boards together.

## First physical results

Copy these tables to the private visit folder. Publish only a reviewed, sanitized set of dummy-load evidence. Add a real photograph of the assembled device when available and label any render separately.

| Item | Observed value | Evidence file or unresolved issue |
| --- | --- | --- |
| Date, visit, base and expansion IDs | | |
| PCB revision, actual substitutions, carrier and guard | | |
| Firmware git, build type, dirty flag, recorder revision, plan digest | | |
| Instruments, uncertainties and dummy fixture | | |
| Supply limits, measured voltage and current | | |
| Setup and soldering hours, lab hours and rework | | |
| Actual cost, currency, shipping, spare stock and consumables | | |
| Passed steps, failed steps and pending checks | | |
| Stored, missing and repeated frames, slot and power-good errors | | |
| Longest RH1 to RH10 interval and firmware counter | | |
| E7 memory, disconnects, recovery and restart behavior | | |
| Reconnect and next-day repeatability | | |

### Per-channel evidence

Report the gain, sample rate, filter and bandwidth, usable duration, source impedance, board order, G1 attempt ID and any exclusions. Never substitute simulated values for the entries below.

| Physical channel | G1 RMS (uV) | Offset (uV) | G10 change (%) | Capture and repeat |
| --- | --- | --- | --- | --- |
| Base 1 | | | | |
| Base 2 | | | | |
| Base 3 | | | | |
| Base 4 | | | | |
| Base 5 | | | | |
| Base 6 | | | | |
| Expansion 1 | | | | |
| Expansion 2 | | | | |
| Expansion 3 | | | | |
| Expansion 4 | | | | |
| Expansion 5 | | | | |
| Expansion 6 | | | | |

The [card generator](../tools/build_lab_cards.py) uses ReportLab. Run `python tools/build_lab_cards.py` from the repository root to regenerate the blank PDF.

## Print a private report

Use the [recorder environment](../software/README.md) from the repository root. Replace the sample paths with the actual board folder and the finalized boot folder. Use a new output file outside this checkout for each report.

```powershell
$visit = "$HOME\Neuronic-lab\visit-01"
python tools/review_bench.py --bench "$visit\report.json" --out "$visit\bench.html"
python tools/review_bench.py --epoch "$visit\boot-folder" --out "$visit\epoch.html"
```

Open the HTML locally and print from the browser. The [report tool](../tools/review_bench.py) reads one input per file. Preserve the source JSON, raw capture, conditions and original images with it. Confirm the board, firmware and visit match before comparing two files. No identity match or hardware approval is inferred. The report can contain private identifiers.

- **Bench report.** Uses the recorder's own verdict rules, lists steps still pending and flags unconfirmed shutdown, stale results and previous attempts. The source of a reading and its limit remain visible. Review the original report for detailed history and any health or raw-data references.
- **Epoch report.** Checks table hashes and reads the full epoch. Capture-level CRC counters, if available, cover the whole parent capture. They cannot assign a cause to an individual gap. The report summarizes adjacent DRDY periods and inter-board skew. It withholds spectra on timing concerns, gaps, quality issues, invalid status or clipping. Use the existing [dashboard](../software/README.md#inspect-a-capture-or-export-it) to locate faults and replay the bytes when a table or summary disagrees.
- **Spectral estimates.** Mean removal and a Hann taper are applied separately to each complete nonoverlapping 500-sample block. The one-sided power density is averaged over blocks before integrating 1–40 Hz and 49–51 Hz, including edge bins. The final partial block contributes to checks only. Results use signed codes for synthetic data or nominal microvolts for a recorded ADC stream. Signal, drift and interference all contribute. For two runs under G1 conditions use the [reconnect comparison](VALIDATION.md#compare-two-dummy-recordings), which uses the recorder’s 60 s Test G method. The preview does not substitute for Test G1.
