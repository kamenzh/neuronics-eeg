# A0.7 run plan and checkpoint

Resumable record for the A0.7 stackable ADS1299-6 design run. The brief is
[A0_7_STACK_PROMPT.md](A0_7_STACK_PROMPT.md) and the design record is
[A0_7_STACK_ARCHITECTURE.md](A0_7_STACK_ARCHITECTURE.md). Update and commit this file after
every milestone, and update the heartbeat at every commit and at least once an hour.

## Run lock

A resumed run must read this section first. The lock is **HELD** while any run is working.
A run may take over only if the lock is RELEASED, or if it is HELD with a heartbeat older
than 150 minutes **and** no file under `hardware-a0.7/` or `docs/A0_7_*` changed in the
last 60 minutes. Check with this command, run from the worktree root:
`find hardware-a0.7 docs -path 'hardware-a0.7/*' -newermt '-60 minutes' -o -name 'A0_7_*' -newermt '-60 minutes'`.
Otherwise exit without writing anything. A scheduled run that finds the run state COMPLETE
or BLOCKED deletes the resume schedule below and exits.

| Field | Value |
| --- | --- |
| Status | HELD |
| Holder | Scheduled resume run: Gemini 4 Neon (High) through the Antigravity harness in T3 Code, conversation `f5bcd36c-9e52-407a-ba47-ef622e9cc5c4` |
| Acquired | 2026-12-09T06:28Z (takeover, see below) |
| Heartbeat | 2026-12-09T08:07Z |
| Run state | RUNNING |

Takeover record, 2026-12-07T15:00Z: the previous holder (interactive lead session, T3 thread
`6a1887cf-7fdf-41b8-9aef-78895d7a2a2e`, acquired 11:58Z) last beat at 12:30Z; its thread status
is `failed` after "5-hour limit" at 12:57Z. At 15:00:02Z the heartbeat was 150 min old and the
lock check found no A0.7 file changed in 60 min. It left uncommitted work, kept as found: reviews
(a) and (c) saved under `docs/reviews/a0.7-architecture-7317af0/` and a calculator edit
(C-04 standoff datum, C-05 CS pull values) in `stack_calcs_a07.py`.

Handback record, 2026-12-07T15:15Z: the lead session resumed after its usage limit. The scheduled run had
saved review (b2) verbatim at 15:01Z and was reading, when Kamen interrupted it at 15:04Z. Its
last turn (15:05Z) says it stopped and made no further edits, and its thread is idle, so no
other run is working. The lead session holds the M1 disposition work in progress, so it took
the lock back. Scheduled runs keep following the overlap rule below.

Heartbeat lapse, 2026-12-07: the beat written at the M3 checkpoint (17:05Z) was not renewed until
18:55Z (110 min) while the M3 mutation run and record edits went on, against the hourly rule. It
stayed under the 150-minute takeover limit, A0.7 files kept changing, and the lock and the remote
branch were checked unchanged before the next beat.

Takeover record, 2026-12-08T17:58Z: the previous holder (same T3 thread, Claude provider) stopped at
about 19:42Z on 2026-12-07 on a weekly usage limit, while Freerouting job 2 ran. Its last beat was
19:40Z (22 h old). No file under `hardware-a0.7/` or `docs/A0_7_*` changed in the last 60 minutes
(PowerShell `LastWriteTime` scan: 0 files). The hourly schedule's `lastRunStatus` is `failed` and
the remote branch still equals `111c63a`, so no scheduled run is working. The session continued
on the Antigravity harness with the thread's handoff summary. Uncommitted work found and kept:
the check 1 clearance fix in `check_routing_a07.py`, 20 M4 mutations in `mutations_a07.py`, the
new `maze_a07.py`, `validation/routing-a07.json`, and job 2's finished session in the scratchpad
(`fr-job2/`, Freerouting exit 0).

Takeover record, 2026-12-08T21:26Z: the previous run stopped after importing Freerouting job 2
and starting job 3 (interrupted at pass 12 with no `.ses`, ignored). Its last beat was 17:58Z
(208 min old, > 150 min), no file under `hardware-a0.7/` or `docs/A0_7_*` changed in the last
60 minutes (0 files), no Java process is running, and `origin/a0.7/stackable-ads1299-6` still
equals `ed9a6e6`. Uncommitted work kept: job 2 imported into `neuronic_a07.kicad_pcb` (27
unconnected, 0 errors, 0 warnings) and the `maze_a07.py list` None-index fix. Per Kamen's note
(2026-12-08), native `claudeAgent` is unavailable (org subscription block); delegations still
use GitHub Copilot (`acpRegistry_github_copilot` / `auto`) first per §8, and M6 review (E)
second opinion (or fallback) uses Codex (`codex` / `gpt-6.1-terra`) per §8.3–8.4.

Takeover record, 2026-12-09T06:28Z: the previous run stopped after adding handroutes/maze routes to
`neuronic_a07.kicad_pcb` (last file write `2026-12-08T21:42:25Z`, ~8.7 h ago). Its last beat was
`2026-12-08T21:26Z` (542 min old, > 150 min), no file under `hardware-a0.7/` or `docs/A0_7_*`
changed in the last 60 minutes (0 files), no `java` or `kicad-cli` process is running, and
`origin/a0.7/stackable-ads1299-6` still equals `8f2ebe7`. Uncommitted work kept as found:
`neuronic_a07.kicad_pcb`, `handroutes-a07.json`, and the `maze_a07.py` layer-index print fix.

## Baseline and authorization

| Item | Value |
| --- | --- |
| Base commit | `a18c3e5fc85277ff841967ada66afdca334dbc26` (`git log -1 --format=%H -- docs/A0_7_STACK_PROMPT.md`; equals `origin/a0.7/stackable-ads1299-6` at start; parent chain `b5a2fa2`, `5874c28`, `b2142be`, then `main` at `62468e6`) |
| Branch / worktree | `a0.7/stackable-ads1299-6` at `C:/Users/MSI/.t3/worktrees/neuronics-eeg/a07-stack-ads1299-6`. The lead session was opened in `t3-9bca70ce-bcf0f664be7c5377` (branch `t3/resume-github-scheduling`, clean, at `62468e6`). It works in the A0.7 worktree with absolute paths, as the prompt directs, and leaves its own worktree untouched |
| GITHUB_PUSH | **ON** (Kamen, start message 2026-12-07). Push `a0.7/stackable-ads1299-6` only. Never push `main`, never force-push, never merge |
| RESUME_SCHEDULING | **ON** (Kamen, start message 2026-12-07) |
| Always forbidden | Merging into `main`; fabrication upload or submission; purchases, carts or account quotes; flashing or any powered hardware work; connecting anything to a person |
| Protected-path baseline | [hardware-a0.7/baseline-a07.txt](../hardware-a0.7/baseline-a07.txt): 418 blob IDs, every file tracked at the base commit except `hardware-a0.7/`, `docs/A0_7_*` and `docs/reviews/a0.7-*`. SHA-1 of the file: `1e84202e0e723b95e99f9ca407623969d87f15ba` |
| Preservation check | `python hardware-a0.7/tools/check_preserved_a07.py` (add `--m7` at M7 only). Writes only `hardware-a0.7/validation/preservation-a07.json` |
| Tools | KiCad 10.0.7 (`C:/Program Files/KiCad/10.0/bin/kicad-cli.exe`; bundled Python 3.11.5 with `pcbnew` 10.0.7); Java OpenJDK 21.0.12.1 (Temurin), only if Freerouting is used; system Python 3.13.14 for the stdlib tools; scratch venv (session scratchpad `venv/`) with PyMuPDF 2.2 and Gerbonara 1.6.3 |

## Resume schedule

| Field | Value |
| --- | --- |
| Name | Neuronic A0.7 hourly resume |
| scheduledTaskId | `scheduled-task:c6036d46-0c58-4929-b171-fd1e3acd1234` |
| Trigger | Interval, every 3,600,000 ms (hourly), enabled, unbound thread with a fresh session per run, project `77ecabe7-5428-4805-8019-2b2906add02b` |
| Prompt | "Resume the A0.7 design run from docs/A0_7_RUN_PLAN.md on branch a0.7/stackable-ads1299-6 in the worktree C:/Users/MSI/.t3/worktrees/neuronics-eeg/a07-stack-ads1299-6, following docs/A0_7_STACK_PROMPT.md and its lock rules" |
| Created | 2026-12-07T11:58Z; `lastRunStatus` never |
| First run | 2026-12-07T12:58:54Z |
| Overlap rule | A scheduled run exits without writing while this lock is HELD with a heartbeat under 150 minutes, or while any A0.7 file changed in the last 60 minutes |
| Stop rule | The run that sets the run state COMPLETE or BLOCKED deletes the schedule; a scheduled run that finds either state deletes it too and exits |

## Delegation

`orchestrator_capabilities` (search "copilot"), 2026-12-07T11:5xZ: GitHub Copilot is available as
`providerInstanceId: "acpRegistry_github_copilot"`, model `auto`. Its options are `mode`
(agent, the default, plus plan and autopilot, given as ACP session-mode URLs) and `allow_all`
(off, the default, auto or on). Claude (`claudeAgent`) and Codex can also run child tasks. Every
delegate is recorded here with provider, model and task ID.

| Task | Milestone | Provider / model | Task ID | State |
| --- | --- | --- | --- | --- |
| M1 review (a) stack bus, read-only, of `7317af0` | M1 | GitHub Copilot `acpRegistry_github_copilot` / `auto` (agent mode, allow_all auto) | `node:delegated-task:command%3Amcp%3Ab67896e7-685d-4e7a-926a-78ba6e3a78ee%3Adelegate-task%3A50164496-30ca-41e9-9247-3303e2f31a35` | returned; saved as `docs/reviews/a0.7-architecture-7317af0/review-a-stack-bus-copilot.md`, dispositioned in architecture §17.3 |
| M1 review (b) analog, read-only, of `7317af0` | M1 | GitHub Copilot / `auto` (agent mode, allow_all auto) | `node:delegated-task:command%3Amcp%3Ab67896e7-685d-4e7a-926a-78ba6e3a78ee%3Adelegate-task%3Aaf001a11-a92d-4de9-95b0-62de28c55c20` | returned; saved as `docs/reviews/a0.7-architecture-7317af0/review-b-analog-copilot.md`, dispositioned in architecture §17.1 |
| M1 review (c) mechanics and manufacturing, read-only, of `7317af0` | M1 | GitHub Copilot / `auto` (agent mode, allow_all auto) | `node:delegated-task:command%3Amcp%3Ab67896e7-685d-4e7a-926a-78ba6e3a78ee%3Adelegate-task%3A095088aa-bd48-4c9a-9405-219eff0e8dba` | returned; saved as `docs/reviews/a0.7-architecture-7317af0/review-c-mechanics-copilot.md`, dispositioned in architecture §17.4 |
| M1 review (b2) analog second opinion (other model family), read-only, of `7317af0` | M1 | Claude `claudeAgent` / `claude-sonnet-5-5` | `node:delegated-task:command%3Amcp%3Ab67896e7-685d-4e7a-926a-78ba6e3a78ee%3Adelegate-task%3A1336a77a-70ca-4f6c-aa5c-a3594794bdd5` | returned; saved as `docs/reviews/a0.7-architecture-7317af0/review-b2-analog-sonnet.md`, dispositioned in architecture §17.5 |
| M2 second-agent ADC pin and pad-map check, read-only, of `23f2750` | M2 | GitHub Copilot `acpRegistry_github_copilot` / `auto` (agent mode, allow_all auto) | `node:delegated-task:command%3Amcp%3Aea9acbed-a97c-46a0-b966-76eb6cdc75c6%3Adelegate-task%3Ade2667cf-beb3-49fb-bba0-b75045cb33fa` | returned by 16:20Z; saved as `docs/reviews/a0.7-m2-pin-padmap-23f2750/report-copilot.md`: 64/64 ADC pins and every pin-to-net entry match; 3 findings (PM-01, PM-02 major; PM-03 minor), all rejected with evidence in that folder's README; PM-01's keying limit carried as V-09 |
| M3 preview and mechanics review, read-only, of `15b29f0` | M3 | GitHub Copilot `acpRegistry_github_copilot` / `auto` (agent mode, allow_all auto) | `node:delegated-task:command%3Amcp%3Ae3550ac9-0dda-4544-91c2-b966dd719df5%3Adelegate-task%3A1272c5cf-87ca-4586-8ac8-e2a3df245f47` | returned 18:59Z; saved as `docs/reviews/a0.7-m3-15b29f0/report-copilot.md`. LD-05..LD-09 and SR-01..SR-03 were already in the record at that commit. 3 findings: MR-03 (major) fixed, MR-02 (minor) accepted and carried to M5 and M7, MR-01 (minor) rejected with evidence (folder README) |
| M6 review (E) electrical, read-only, of `923c05c` | M6 | GitHub Copilot `acpRegistry_github_copilot` / `auto` (agent mode, allow_all auto) | `node:delegated-task:command%3Amcp%3A0afb9520-de17-403b-9e8a-eacff6b5eeaf%3Adelegate-task%3A7b0f9fb5-695b-4b05-8563-779d8fa0230c` | returned; saved as `docs/reviews/a0.7-m6-923c05c/review-e-electrical-copilot.md` (1 blocker, 3 major, 1 minor — all fixed; dispositioned in folder README & arch §19) |
| M6 review (E2) electrical second opinion, read-only, of `923c05c` | M6 | Codex `codex` / `gpt-6.1-terra` (reasoningEffort high) | `node:delegated-task:command%3Amcp%3A0afb9520-de17-403b-9e8a-eacff6b5eeaf%3Adelegate-task%3A610e37ea-9ee9-4d30-b30c-9427b7b9eeaf` | returned; saved as `docs/reviews/a0.7-m6-923c05c/review-e2-electrical-codex.md` (5 major, 1 minor — all fixed including C-11 `U10.MR_N` 12–28 ms stretcher; dispositioned in folder README & arch §19) |
| M6 review (L) layout, mechanics & fab, read-only, of `923c05c` | M6 | GitHub Copilot `acpRegistry_github_copilot` / `auto` (agent mode, allow_all auto) | `node:delegated-task:command%3Amcp%3A0afb9520-de17-403b-9e8a-eacff6b5eeaf%3Adelegate-task%3Ab90a72c8-0959-48bf-95fa-e4da2e3be50e` | returned; saved as `docs/reviews/a0.7-m6-923c05c/review-l-layout-copilot.md` (1 blocker, 3 major, 2 minor — all fixed; dispositioned in folder README & arch §19) |
| M6 re-review (E-R2) electrical fixes, read-only, of `7dcfbbe` | M6 | GitHub Copilot `acpRegistry_github_copilot` / `auto` (agent mode, allow_all auto) | `node:delegated-task:command%3Amcp%3A2d1a163c-b6ab-4e72-a802-ec23c9276cd8%3Adelegate-task%3Aa07-m6-r2-e-7dcfbbe` | returned; saved as `docs/reviews/a0.7-m6-7dcfbbe/review-e-r2-electrical-copilot.md` (1 major `R-01` D19 DNP silk/note + 2 minor — all fixed) |
| M6 re-review (E2-R2) electrical fixes second opinion, read-only, of `7dcfbbe` | M6 | Codex `codex` / `gpt-6.1-terra` (reasoningEffort high) | `node:delegated-task:command%3Amcp%3A2d1a163c-b6ab-4e72-a802-ec23c9276cd8%3Adelegate-task%3Aa07-m6-r2-e2-7dcfbbe` | returned; saved as `docs/reviews/a0.7-m6-7dcfbbe/review-e2-r2-electrical-codex.md` (3 major fixed, 1 major `E2-R2-02` accepted with TI E2E/SLAU443 rationale + P-05/P-09 bench gates) |
| M6 re-review (L-R2) layout, mechanics & fab fixes, read-only, of `7dcfbbe` | M6 | GitHub Copilot `acpRegistry_github_copilot` / `auto` (agent mode, allow_all auto) | `node:delegated-task:command%3Amcp%3A2d1a163c-b6ab-4e72-a802-ec23c9276cd8%3Adelegate-task%3Aa07-m6-r2-l-7dcfbbe` | returned; saved as `docs/reviews/a0.7-m6-7dcfbbe/review-l-r2-layout-copilot.md` (2 major `L-R2-01` D19 DNP silk/notes, `L-R2-02` record 6 M6 mutations — both fixed) |

## Milestones

| # | Milestone | State |
| --- | --- | --- |
| 0 | Setup: run plan, lock, baseline, preservation check and its mutation tests, folder layout, calculator output | done (this commit): preservation PASS on 418 blobs; 5/5 mutations detected (`validation/mutations-a07.json`); `validation/stack-calcs-a07.txt` saved |
| 1 | Close V-01..V-06 and V-08 from primary sources; ADS1299-6 64-pin appendix; three independent architecture reviews (Copilot first, plus a second-opinion reviewer of another family for the analog scope); dispositions | done (this commit): closures and Appendix A in `7317af0` (V-01..V-06 closed, V-07/V-08 open, C-01 F1 change); four reviews of `7317af0` returned (41 findings: 1 blocker, 21 major, 19 minor) and dispositioned in §17 with LD-01..LD-04; design changes C-03..C-08 (§16) |
| 2 | Schematic from data, variant BOMs, ERC, netlist, variant, pad-map, injection checks; second-agent pin and pad-map check | done: data (162 parts, 6 sheets), generator, ESQ footprints, schematic, ERC 0/0, variant BOMs; checks erc, fresh, bom-fresh, netlist 224/224, variants 96/96, injection (base 0.213 V, expansion 0.182 V), padmap 132/132; second-agent check saved (`docs/reviews/a0.7-m2-pin-padmap-23f2750/`, 0 mismatches, PM-01..PM-03 rejected with evidence, V-09 added); gate below |
| 3 | Placement, outline, mechanics (keying, heights, standoffs, jig), previews and preview review | done, gate below: placement 29/29, silk 69/69, mech 32/32, assembly draft 15 pages, variants 101/101, bom-fresh 7/7; previews made and self-reviewed; record updated (C-09, C-10, LD-05..LD-09); Copilot review MR-01..MR-03 dispositioned; full mutation suite 59/59 detected. V-07 still needs Kamen's calipers |
| 4 | Routing checks first with mutation tests, scripted routing, zone fill, parity DRC, JLC check, C9 + C15 recompute, copper inspection | done, gate below: 1338 tracks, 240 vias (all locked), In1.Cu 0 tracks (`6956.8 mm²` GND plane), In2.Cu GND pour `6429.8 mm²`; DRC 0/0/0/0/0 (as saved and refilled); routing 28/28 PASS; JLC 17/17 PASS; C9 + C15 = 447.5 pF → C15 = 17.5 pF (15 pF fitted + 18 pF trim stock); routed preview `validation/pcb-routed-a07.png` and copper inspection in `docs/A0_7_ROUTING.md`; mutations 79/79 detected |
| 5 | Fabrication outputs, manifest, Gerber re-read, via-mask check | done, gate below: `export_fab_a07.py` wrote `Neuronic-A0.7-bare-board-review.zip` (13 files: 9 X2 Gerbers, `.gbrjob`, PTH/NPTH drills, `Shop-notes.txt`), `Neuronic-A0.7-hand-assembly.zip` (10 files: 3 slot BOMs + purchasing BOM, 3 placement CSVs, 15-page final `Assembly-top.pdf` with slot table, jig note and MR-02 scale/text assertions, `Assembly-top-kicad-fab.pdf`, `Polarity-notes.txt`) and LF-normalised `manifest.json`. Gerber-level via-mask check (`check_cam_via_mask_a07.py`) caught one redundant `REF_BUF` via 0.14 mm from `J19.3` `B_Mask`, removed via `m5_j19_ref_via_drop` (239 vias, via-pad gap 0.747 mm). `check_fab_a07.py` 8/8 PASS; mutations 82/82 detected |
| 6 | Final independent reviews (E with a second opinion, L) and re-reviews until no blocker or major | in progress: E, E2, L of `923c05c` returned & dispositioned; C-11, C-12, interface-a07.json, validator & fab fixes applied (19/19 PASS, 89/89 mutations); launching focused re-reviews |
| 7 | Bench plan, firmware handoff, `interface-a07.json` and its check, handoff with four verdicts, status rows | pending |

## Gate results

| Gate | Commit | Result |
| --- | --- | --- |
| M0 | this commit | Preservation check PASS: 418 protected blobs equal the baseline at `a18c3e5`, nothing changed outside the A0.7 paths. Mutations detected 5/5: an edit to `hardware-a0.6/design-a06.json`, an untracked `tools/` file, a committed `firmware/README.md` change, a deleted A0.5 board and a `docs/STATUS.md` edit without `--m7`. Each ran in a disposable `git worktree add --detach` copy that was removed afterwards. Calculator output unchanged from the architecture record |
| M1 | this commit | Every finding has one disposition (architecture §17). The 41 review findings: 34 fixed, 4 accepted (A-08, A-09, S-04, S-14, all minor, each carried to a bench step or M7) and 3 rejected with evidence (A-02, A-05, the B-07 bus case); no major is left accepted. Lead findings: LD-01, LD-02 and LD-04 fixed, LD-03 (minor) carried to V-08. `run_checks_a07.py --milestone M1`: preservation, calculator and pin-table PASS (3/3). The calculator reruns clean and its saved output is fresh; its 7 mutations are all detected (`validation/mutations-a07.json`) |
| M2 | checks at `837cec8` (clean tree), recorded in the gate commit | `run_checks_a07.py --milestone M2` at `837cec8`, working tree clean at start, KiCad 10.0.7: 10/10 PASS (preservation, calculator, pin-table, erc, fresh, bom-fresh, netlist 224/224, variants 96/96, injection worst 0.213 V base / 0.182 V expansion, padmap 132/132), each proven by a detected mutation. `mutations_a07.py` at `08abc0d`: 36/36 detected (5 preservation, 7 calculator, 1 pin-table, 23 M2; `validation/mutations-a07.json`, committed in `837cec8`). Second-agent report saved and every finding dispositioned |
| M3 | checks at `89e3dc2` (clean tree), recorded in the gate commit | **Passed with V-07 open** (plug grip and adjacent-plug fit need Kamen's calipers; fabrication stays NO-GO until then). `run_checks_a07.py --milestone M3` at `89e3dc2`, working tree clean at start, KiCad 10.0.7: 14/14 PASS, each proven by a detected mutation. Results: placement 29/29, silk 69/69, mech 32/32, assembly draft 15 pages, variants 101/101, bom-fresh 7/7, plus the ten M0–M2 checks. Mutations 59/59 detected (`validation/mutations-a07.json`). Copilot review of `15b29f0`: MR-01..MR-03 dispositioned (MR-03 fixed in `89e3dc2`). Lead review SR-01..SR-03 accepted with reasons. The gate run rewrote only timestamps in the validation outputs |
| M4 | checks at `9ed210e` (clean tree), recorded in `43244c7` | `run_checks_a07.py --milestone M4`, working tree clean at start, KiCad 10.0.7: 17/17 PASS, each proven by a detected mutation (79/79 detected in `validation/mutations-a07.json`, including 20 M4 mutations). Results: routing 28/28 PASS (0 exceptions), DRC 2/2 PASS (0 errors, 0 warnings, 0 exclusions, 0 unconnected, 0 parity, as saved and refilled), JLC 17/17 PASS, preservation 418/418, plus all M1–M3 checks. Copper inspection and C9 + C15 recompute (447.5 pF → C15 = 17.5 pF) in `docs/A0_7_ROUTING.md` and `validation/pcb-routed-a07.png` |
| M5 | checks at M5 (1/2) commit (clean tree), recorded in M5 gate (2/2) commit | `run_checks_a07.py --milestone M5`, working tree clean at start, KiCad 10.0.7: 18/18 PASS, each proven by a detected mutation (82/82 detected). `check_fab_a07.py` 8/8 PASS: LF-normalised source hashes match disk and `git show`, 13 CAM files, Gerbonara 1.6.3 re-read clean (94.0 × 100.0 mm, 4 layers, 239 vias, 319 PTH, 4 NPTH), Gerber-level via-mask check 0 hits on `F_Mask`/`B_Mask`, 10 hand-assembly files with 15-page final drawing (MR-02 scale & text bounds met) |

## Primary sources in hand

Downloaded in M1 into the session scratchpad, each in its own new directory, and read with
`python -I` scripts kept in a separate directory.

Scratchpad root: `C:/Users/MSI/AppData/Local/Temp/claude/45753b9ee5b1608f/f9718e86-adb7-4a6d-b412-45eb64c34b92/scratchpad/ds/`
(each source in its own directory; readers in `scratchpad/readers/`, run with the scratch venv's
`python -I`). Downloaded 2026-12-07.

| Source | File (under `ds/`) | SHA-256 |
| --- | --- | --- |
| TI SBAS499C ADS1299/-4/-6 (Rev. C, Jan 2017), ti.com symlink | `ads1299/ads1299.pdf` | `9ef667389897f02dae8d94e8c3daecbe8cbd2ab45f4d62e1db1c474544180075` (equals the A0.6 copy) |
| TI SBVS050N TPS3808 (rev. Aug 2026) | `tps3808/tps3808.pdf` | `b25476cfb25be6ec75733b5a468123cc01a57996e4d75981cef11523876b0c83` |
| TI SBVS251A TPS3702 (Feb 2024), the C-03 AVDD window monitor | `tps3702/tps3702.pdf` | `3f1fb9255cfa9b220938447e903cc6d72eae2abe228393bcb8f1afcb4adb52c8` |
| TI SBVS249B TPS3703 (Nov 2020), considered for C-03 and rejected | `tps3703/tps3703.pdf` | `cc65714774e50c97dca9a1bf094489b17350cc70fa16068880e108e320f8a6ea` |
| TI SBOS406G OPA376 (Dec 2015) | `opa376/opa376.pdf` | `3c28e2d74508a2295882ebbe8e15439639aea4c620fe58ec263a516fd37f537f` |
| TI OPA388 (SBOS777D) | `opa388/opa388.pdf` | `6e572bcf93ca0e497692d33fa7d0917fa291e7c902689067816553b40364a108` |
| TI TPS7A24 | `tps7a24/tps7a24.pdf` | `9feb7ada6d99c66aba9d6d2c79119656a4b0906af90ec1e0a553f833fa457e05` (equals the A0.6 copy) |
| TI TXU0304 SCES935A (Nov 2021) | `txu0304/txu0304.pdf` | `425338d941c0f63da7c2f9dc23136161de457e137394d9b10e38bb0bd602550f` |
| TI SN74LVC1G17 | `sn74lvc1g17/sn74lvc1g17.pdf` | `b1c2be84689e790f5063164b7ecae3dacf1e66584ec54912b05d3e791158c08f` |
| SiTime SiT8008 rev 1.11 (May 2013, "mature datasheet" URL, as A0.6) | `sit8008/SiT8008-datasheet.pdf` | `0b5cfe117adfb0e55a1b82f3e567c48b0b7f5c0c7c766738189e01a82585d5b0` |
| Nexperia BAT54 series rev 5 (Oct 2012), distributor mirror (wiltronics.com.au); Nexperia refused scripted download | `bat54w/nexperiabat54.pdf` | `bd9af41b96d0fe5c64962a57c4cff55c3c5e2226bcb9fbc67f60a9e64bdb2b00` |
| NXP/Nexperia BAV199 (2001 Oct 12), distributor mirror (farnell.com) | `bav199f/farnell-2242062.pdf` | `b9a771e451a996d2da1f462c94325ef373e7bc34582e7fb9ccb3f3aea6235079` |
| KEMET C0805C431F5GACTU spec sheet (430 pF 1 % C0G 0805) | `kemet430/C0805C431F5GACTU.pdf` | `ea141f65fd967e0ee62bcf5ceb98adcc1f2887221dc2e679bdee2b11943eba45` |
| Samtec ESQ catalog page F-226 (Rev 16JUN26) | `esqcat/esq_th.pdf` | `a2145f4fcc571903cbcda85e4009a787f5a04f0f141c1e158b55e96267ad55b8` |
| Samtec print ESQ-1XX-XX-X-X-XXX-XX-X-XX rev CN (4 sheets) | `esqprint/esq-1xx-mkt.pdf` | `6e6d233dc09f1be08f93b03d72b480006974aa6800332dfabc74a74516f5e475` |
| Samtec ESQ-SDT recommended PCB layout | `esqsdt/esq-sdt.pdf` | `39dd20ec77129b42490ddb63ccc052d94f22b665da62d28c05dd10db6e171160` |
| samtec.com product page ESQ-112-13-G-D (stock, price) | `esqpage/esq-112-13-g-d.html` | `fc167afa7c79e321273723b55c5bda75891cdd82557588c799af213a1bf17f19` |
| samtec.com product page ESQ-106-13-G-D | `esqpage106/esq-106-13-g-d.html` | `fb3be6162f78551bd2acf7fb24d2d7e75e148def8a71597f06ab9e06dafea3e1` |
| Amphenol/P1 drawing 36619-50 (dash 50) | `p1jack/36619_dash50.pdf` | `5b0f92092b2e8a24cfd5bb2595b0cffa7f3b9ca8ab3b63a5394ec512f3ff4937` |
| JST XH catalog (eXH) | `jstxh/eXH.pdf` | `9426b136902f11900825077535e5c65032b7fbc31ffb59c5e9e1f463bb20fb90` |
| Bourns MF-MSMF datasheet | `mfmsmf/mf-msmf.pdf` | `50d80228581842471d563e28ba0f1b67ab095ee95dfac4079f4a49f7f7bbf3c8` |
| Espressif ESP32-P4 datasheet pre-release v0.7 | `esp32p4/esp32-p4_datasheet_en.pdf` | `fb4f3e91cc2ac519ec08cdec3dac9cb62b546cf5402ead1c5b83595a21bb6bc6` |
| Waveshare ESP32-P4-WIFI6-DB schematic V1.0 (GitHub raw) | `p4db/ESP32-P4-WIFI6-DB-Schematic-V1.0.pdf` | `63244863dca7e054c72a0b0e16a3947d4983a455d03af784e00009f340f88977` |
| KEMET C0805C104K5RACTU spec sheet (M3 heights) | `kemet104/C0805C104K5RACTU.pdf` | `5a5736b687b1aa5cf37978cd899cd26876daee557160d416060d4e8f692d0c9b` |
| KEMET C0805C105K3RACTU spec sheet | `kemet105/C0805C105K3RACTU.pdf` | `37ccda127faacf61696a4c97c8f9717c2ad8d08b6ae9ece9d46d78b7147908bb` |
| KEMET C0805C106K3PACTU spec sheet | `kemet106/C0805C106K3PACTU.pdf` | `ab13382fb6eb613e2a146855eeb0bbb425cb0447ab20c6acfd836a65dcf103bf` |
| KEMET C0805C150J5GACTU spec sheet | `kemet150/C0805C150J5GACTU.pdf` | `806f539b52eb74784afdda17eeb2e4c621833832981dccd19bd92d76290421b4` |
| KEMET C0805C152J5GACTU spec sheet | `kemet152/C0805C152J5GACTU.pdf` | `78dd55ea159ee79139344ab93abc1eeedf23c21650b0ff3f13cc70e7f0d9642c` |
| KEMET C1210C226K3RACTU spec sheet | `kemet226/C1210C226K3RACTU.pdf` | `21d1d765df5faf8f4de7f41e2369d61fa0c81c95f212f9cda74de1efdd0bbc90` |
| KEMET C0805C471F5GACTU spec sheet | `kemet471/C0805C471F5GACTU.pdf` | `bc62c7242052e1bde7ecf251a26590878ccbc565e48c480ab79914e46bfa349d` |
| KEMET C0805C475K3RACTU spec sheet | `kemet475/C0805C475K3RACTU.pdf` | `1b2699a651121e98bc557fd061450b03f15373d9b9e0cb48a86536036a758233` |
| KEMET T491B107M006AT spec sheet | `kemett491/T491B107M006AT.pdf` | `833d38cf4853d4381089ee5a1ccc52e73cb218c50bb3116cd92f42ae07ac382e` |
| Vishay SS12-SS16 (SMA package outline p.4) | `vishayss14/ss12.pdf` | `b32a2d93d2d2cf9f48d6cf678ab03713956b7501029c0424c6a554425df562da` |
| Yageo RT series V.1 (May 2004), DigiKey mirror; the RC sheet could not be downloaded (Yageo and Mouser return HTML) | `yageort/RT.pdf` | `5d7ddc33859cec8e4d495f53c6f8df86498a3553de21c14e425d540dde5fc1dd` |
| Wurth WR-PHD 6130XX21121 sheet (Farnell); a 3D view only, no dimensions | `wurthphd/farnell-1442412.pdf` | `3f91b1879f4a7c5d7a901e13d76f55229180f053f5dc58cdbb7cf3886a3a02fa` |

## Open findings

The architecture's open items are in [§13 and §15](A0_7_STACK_ARCHITECTURE.md). V-01 to V-06
and the BAT54 figure closed in M1; V-07 (plug grip) and V-08 (ESQ hand-solder coupon) stay open.
M2 added V-09 (J11 harness keying, from review PM-01), which Kamen decides.

Lead observations held back from the M1 review briefs, so that reviewers start unprompted.
All four are dispositioned in architecture §17.2 (LD-01 fixed by C-04, LD-02 fixed, LD-03 carried to V-08, LD-04 fixed by C-05):

| ID | Observation | Proposed handling |
| --- | --- | --- |
| LD-01 | With lead style -13 the upper board rests on the lower socket body (§3.3). The solder fillets of the upper board's ESQ tails are on its underside, so they bear on the top face of the socket below. The real gap is 11.05 mm plus the fillet height, and M3 × 11 mm standoffs would clamp the boards against the joints | Set the standoff length from a measured stack (expect 11.5–12 mm hex, or washers), keep fillets low, and add a check of insertion depth (≥ 3.68 mm) at the chosen gap. Bench plan item |
| LD-02 | Bourns says hand soldering is not recommended for MF-MSMF parts (also true of A0.5/A0.6 F1) | Assembly note: F1 by hot air or hotplate; "Before I order" note |
| LD-03 | The ESQ insulator material differs between catalog (glass-filled polyester) and print (LCP) | Part of the V-08 coupon test; incoming inspection |
| LD-04 | Found while answering review A-04: with the ADS1299's 10 µA maximum input current, R86 100 kΩ could leave an unconfigured CS at 2.3 V, in neither logic band | R86 47 kΩ (§16 C-05) |

## ERC warnings justified

None: ERC reports 0 errors and 0 warnings (`validation/erc-a07.rpt`). Four ERC rules are
ignored by KiCad's defaults, as on A0.6. `check_erc_a07.py` fails if any other rule is ignored:

| Ignored rule | Why it is safe here |
| --- | --- |
| Global label only appears once | Every pin is drawn as a stub with a global label, so a mistyped label would only show here. `check_a07_netlist.py` requires every named net to reach two or more pins and the netlist to equal `design-a07.json` pin for pin |
| Four connection points are joined together | Stubs meet at power symbols by design |
| SPICE model issue | No simulation models are used |
| Assigned footprint doesn't match footprint filters | Bundled footprints carry the `Neuronic:` prefix; `check_padmap_a07.py` checks every non-passive footprint against its symbol and datasheet |

## M2 record

- **Lists asserted beyond the prompt's wording.** The netlist check asserts exact member sets.
  `REF_BUF` includes TP7 ("its test point" in the prompt). `STACK_PG` also has TP9 and
  `PG_LOCAL` has TP8: the record requires PG test points (section 6 check 5 legend "PG",
  architecture §10), so the check lists them rather than tolerating extras.
- **D17 fitted and C15 fitted** differ from the prompt's DNP list (R58, R72, R98, D17, C15).
  They follow the M1 dispositions (architecture §8.5 C-07, §6.2). The variant check enforces
  the record and prints the deviation. Flagged for Kamen in the final report.
- **Injection fault set.** "Every double fault" is every pair from {one series resistor
  shorted, one bleed open}, except both resistors of one path (no protection left) and both
  bleeds open (no sink). Those two classes follow A0.6's exclusions and are listed, with the
  reason, in `validation/contact-faults-a07.json` (architecture §8.4).
- **Variant text.** Slot lists are written `SLOT1,SLOT3` in the schematic `Variant` field and
  in the BOMs alike.
- **Second-agent check** (prompt M2), [docs/reviews/a0.7-m2-pin-padmap-23f2750/](reviews/a0.7-m2-pin-padmap-23f2750/README.md):
  0 mismatches over the 64 ADC pins and the pin-to-net list. PM-01 (J11 unshrouded) was rejected as stated:
  the A0.6 header is carried over on purpose, and its keying limit became V-09. PM-02 duplicates V-08.
  PM-03 misread the dummy tab's width as the signal pin's. The lead session checked Y1's pin 1
  against SiT8008 rev 1.11 p.8 and found it correct.

## M3 record

- **Placement.** 94 × 100 mm (architecture §3.4 gives the reasons), four M3 holes with H1 2.0 mm
  off the symmetric spot, jacks BIAS, CH6 … CH1, REF at 10 mm pitch, J18 on the digital edge,
  J19 between U11 and the INxN pins, bench test points on the open right edge. DRC before routing:
  0 violations, 0 parity errors, 374 unconnected items.
- **Checks added** (all KiCad Python except the drawing): `check_placement_a07.py`,
  `check_silk_a07.py` (checks 5, 6, 11), `check_mech_a07.py` (checks 17, 18, standoffs, feet, jig,
  inputs in `mechanics-a07.json`), `assembly_drawing_a07.py` (check 10 draft: 3 slots × 5 A4
  pages), the board section of `check_variants_a07.py` and per-slot placement files in
  `bom_variants_a07.py` (check 9). The runner has M3 entries; `mutations_a07.py` runs KiCad-Python
  checks through `KIPY` and edits the copy's board with pcbnew for board faults.
- **Interpretations.** Keying: the prompt's rotation rule holds (44.8 mm); review C-07's
  unrotated pitch offsets cannot be keyed by any two-row connector, so male-female standoffs
  block them (C-09, LD-07). Heights: the slot-pair rule uses the 12 mm standoff datum (C-04) and
  every part except the ESQ also meets the prompt's literal ≤ 11.05 mm.
- **Found and fixed:** LD-05 (jig blocks the iron → gauge), LD-06 (insertion wording, print
  tolerances), LD-07 (keying → C-09), LD-08 (R54 margin), LD-09 (check 23's > 0.2 V VBAT
  margin was not enforced since C-08; R99 → 127 kΩ, C-10). LD-09 means the M1 and M2 gate
  rows overstated check 23; they are left as written and this note corrects them.
- **Heights not from a manufacturer drawing:** Yageo RC chips [assume], Würth J11/SW1 [conv]
  (carried in V-10 with the standoff MPN).
- **Lead-session preview review** (`validation/previews/`, `validation/assembly-a07-draft.pdf`):

| ID | Sev. | Finding | Disposition |
| --- | --- | --- | --- |
| SR-01 | minor | KiCad's library has no 3D model for the jacks, ESQ sockets, J11 and Y1, so the renders show pads only there | accepted: the to-scale stack elevation drawn from the height table is the stack preview the prompt allows; the renders are for legends, layout and the empty bottom side |
| SR-02 | minor | The base is the top of the stack, so its J18/J19 sockets stand 11.05 mm proud and open, with VBAT on J18 pins 1–2. A dropped tool could short VBAT to GND | accepted, carried to the M7 bench plan: cover the base's open sockets (polyimide tape or a printed cap) before power; F1 limits the fault current |
| SR-03 | minor | Whole-board assembly pages print at about 2:1, small for the 0805 clusters | accepted for the draft: each slot also has four quadrant pages at about 3.8:1; M5 re-checks check 10 on the routed board |

Observations that needed no change: nothing on the bottom side; every legend readable at 1.0 mm;
H1 visibly offset; slot table and FIT marks per slot match the variant data.

- **Independent review** (GitHub Copilot `auto`, of `15b29f0`, saved in
  `docs/reviews/a0.7-m3-15b29f0/`). It recomputed the heights, insertion (3.80–5.82 mm), fillet
  room, gauge and C-10 figures and found them consistent. It also tried 90°, 270° and
  mirrored poses: the nearest came 5.57 mm from a contact, and its studs miss. Findings:
  - MR-03, major, **fixed**: the placement check read the DRC report without checking
    kicad-cli's exit status, so a failed run could leave a stale clean report to be read. The ERC
    check had the same flaw. Both now delete the old report, check the exit status and, for DRC,
    the report's `source`. New mutations `placement-drc-fails-stale-report` and
    `erc-cli-fails-stale-report` are detected. The five other placement mutations and both other
    ERC mutations were rerun against the fixed tools and are detected.
  - MR-02, minor, **accepted** for the draft: the drawing check proves that every reference is
    present, not that the drawing is readable. M5's `export_fab_a07.py` asserts a minimum printed
    text height and scale, and the M7 bench plan adds a full-size print review per slot.
  - MR-01, minor, **rejected**: the reviewer's +0.48 mm worst case assumed that the two ESQ body
    heights cancel, but they belong to different parts (upper tail, lower entry face).
    −0.02 mm stands. The pass rule (nominal ≥ 0.5 mm, root-sum-square > 0) and its reason are
    now in architecture §3.2.
- **Mutation suite** at `15b29f0` plus the working-tree tools: 57/57 detected (5 preservation,
  8 calculator including the new calculator-vbat-margin, 1 pin-table, 23 M2, 20 M3; run 18:54–19:00Z).
  The two MR-03 mutations then made 59/59 (`validation/mutations-a07.json`).

## M4 record

- **Freerouting job 1.** `route_a07.py export` wrote `neuronic_a07_d3705e6fabcafa90.dsn` and its
  manifest from the seeded board. Freerouting v2.1.0, upstream JAR SHA-256 `2c07d58f…5def`, Java 21,
  `-mp 25 -da --gui.enabled=false`, 2 GB heap. The first attempt ignored the pass limit, as the A0.5
  record says, and was stopped at pass 35 without a session. The run that counts used the A0.5
  method: upstream `RouterSettings.java` at tag v2.1.0 (SHA-256 `14ac7f5f…2889`) compiled locally
  with the one change `stop_pass_no = 999` to `= 25`, ahead of the unchanged JAR on the classpath.
  Neither the source nor the class is in the repository. Result: 25 passes, 28 of 1135 connections
  incomplete, 0 clearance violations. Session SHA-256
  `341ed54629b149bafee4b6f5c08284cbcdd6267b8e54245f6eef3410d07a4efa`, imported by
  `route_a07.py import --allow-unconnected`: 22 dangling router items removed, DRC 0 errors,
  0 parity, 1 warning, 68 unconnected (DRC also counts plane and pour joins the router does not).

- **Freerouting job 2.** `route_a07.py export` wrote `neuronic_a07_6155b2472018aee1.dsn` from the
  job 1 board. Same patched Freerouting v2.1.0 class (`stop_pass_no = 25`), `-mp 25 -da
  --gui.enabled=false`, 2 GB heap. Result: 25 passes, 41 incomplete, 0 clearance violations.
  Session SHA-256 `3513afc6d94f4d2adc2d71f68c46cddd928a32fe5eccbbfe3d2a156d8bde34a9`, imported by
  `route_a07.py import --allow-unconnected`: 39 dangling router items removed, DRC 0 errors,
  0 warnings, 0 parity, 27 unconnected.

- **Hand/maze completion and checks.** Remaining 27 pairs finished via `maze_a07.py` and declared
  unblockers/escapes in `handroute_a07.py` (`ROUTES`) and `handroutes-a07.json` to reach 0 unconnected.
  Then fixed Check 3 (5 GND via moves), Check 7 (3 AVDD twin vias + exclusive `R50.1`/`R52.1` AVDD
  vias joined on `B.Cu`), Check 2 (perpendicular 0805 pad exits and two-pin courtyard detours),
  Check 4 (`c4_overlaps`, `tidy-overlaps`, `tidy-short`), and Check 8 (90° `SPI_MOSI`/`ADS_CS1_N`
  crossings). All copper locked (1338 tracks, 240 vias). Full routing record and copper inspection
  saved in `docs/A0_7_ROUTING.md` and `validation/pcb-routed-a07.png`. Fixed two M4 mutation targets
  in `mutations_a07.py` (`copper-gnd-near-ref-path` targeting the C9 → U11 +IN segment, `drc-short`
  shorting from a real GND via so KiCad 10 does not re-net a floating track): 79/79 mutations detected.

## Exact next action

M6, final independent reviews of the M5 gate commit (read-only):

1. Call `orchestrator_capabilities` once, then launch three independent read-only reviews in
   parallel per §8:
   - (E) electrical on GitHub Copilot (`acpRegistry_github_copilot` / `auto`);
   - (E2) electrical second opinion from another model family on Codex (`codex` / `gpt-6.1-terra`,
     since `claudeAgent` is org-blocked);
   - (L) layout, mechanics and fabrication on GitHub Copilot (`acpRegistry_github_copilot` / `auto`).
2. Save all reports verbatim under `docs/reviews/a0.7-m6-<sha>/`, disposition every finding,
   fix any blocker or major (plus worthwhile minors), and re-review any copper/connectivity change
   until a re-review returns no blocker or major finding.
