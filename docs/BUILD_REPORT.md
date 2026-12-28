# RC3.1 first-build report

**Blank template · no observations or approval.** Make a private copy for each build. Use [the dashboard](VALIDATION.md) and [visit sheets](FIRST_BUILD.md) alongside the originals. All tests are on dummy sources only. Keep people and animals disconnected.

## What was built

| Item | Record privately |
| --- | --- |
| Date, location, operator and reviewer | |
| Base, expansion, stack and fixture IDs | |
| RC3.1 identity including C120 above R157, options, markings and substitutions | |
| PCB and archive hashes, source commit, release manifest and run | |
| ESP-IDF, binary hash, HELLO version, git, dirty, build and protocol | |
| Recorder revision, dependencies, bench plan hash and guide revision | |
| Ambient conditions and instrument settings, manuals and uncertainties | |
| Startup decision, variants, conditions and remaining limitations | |

## What happened

Repeat this row for every attempt. Keep the original reading, full uncertainty calculation and trace. Mark unmeasured steps pending. Record a failure before any correction.

| Visit and item ID | Setup and board | Observation and units | Uncertainty and limit source | Outcome and reviewer | Evidence ID |
| --- | --- | --- | --- | --- | --- |
| | | | | Pending | |

- **Before U1.** Review each board’s A4 timing, worst corrected rail peaks including error, load, voltage, trigger, t0 and envelope evidence. Record the rest of A, base B and the written startup decision separately. Stop on any open prerequisite.
- **Base.** Record the real C3 timing and VCAP1, C4 bit errors and recording, C5 starts and C6 fault captures. Include the first six-channel dummy recording, its reconnect repeat and the separate G results.
- **Stack.** Preserve D, socket practice and fit records. Include E timing and skew, F protection and the second G run. Keep both board identities visible in the private record.
- **Data.** Include session settings, raw and replay identifiers, lost packets and missing samples, status and rail flags, per-channel noise and offsets, interference, common share, Wi-Fi behavior and a detected fault. Separate invalid intervals from usable data.

## What changed

| Finding and evidence | Cause or open hypothesis | Correction and guide step | Retest, reviewer and remaining limits |
| --- | --- | --- | --- |
| | | | |

## End of visit

- Shutdown and disconnected state, next permitted action and owner
- Outstanding failures, uncertainties and any hardware-only checks left open
- Independent backup, verification date and restore check

## Public summary for separate review

Write a new summary using only reviewed dummy-load results. Include anonymized configuration, limits, outcomes, failures and limitations. Exclude serials, people, lab identifiers, private paths, credentials, raw recordings and original photos. Never publish this working copy. A successful bench test cannot establish whole-system safety.
