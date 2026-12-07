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
| Holder | Interactive lead session (Claude Opus 5.5, `claude-opus-5-5`), T3 thread `6a1887cf-7fdf-41b8-9aef-78895d7a2a2e` |
| Acquired | 2026-12-07T11:58Z |
| Heartbeat | 2026-12-07T11:58Z |
| Run state | RUNNING |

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
| — | — | — | — | none yet |

## Milestones

| # | Milestone | State |
| --- | --- | --- |
| 0 | Setup: run plan, lock, baseline, preservation check and its mutation tests, folder layout, calculator output | done (this commit): preservation PASS on 418 blobs; 5/5 mutations detected (`validation/mutations-a07.json`); `validation/stack-calcs-a07.txt` saved |
| 1 | Close V-01..V-06 and V-08 from primary sources; ADS1299-6 64-pin appendix; three independent architecture reviews (Copilot first, plus a second-opinion reviewer of another family for the analog scope); dispositions | next |
| 2 | Schematic from data, variant BOMs, ERC, netlist, variant, pad-map, injection checks; second-agent pin and pad-map check | pending |
| 3 | Placement, outline, mechanics (keying, heights, standoffs, jig), previews and preview review | pending (V-07 needs Kamen's calipers) |
| 4 | Routing checks first with mutation tests, scripted routing, zone fill, parity DRC, JLC check, C9 + C15 recompute, copper inspection | pending |
| 5 | Fabrication outputs, manifest, Gerber re-read, via-mask check | pending |
| 6 | Final independent reviews (E with a second opinion, L) and re-reviews until no blocker or major | pending |
| 7 | Bench plan, firmware handoff, `interface-a07.json` and its check, handoff with four verdicts, status rows | pending |

## Gate results

| Gate | Commit | Result |
| --- | --- | --- |
| M0 | this commit | Preservation check PASS: 418 protected blobs equal the baseline at `a18c3e5`, nothing changed outside the A0.7 paths. Mutations detected 5/5: an edit to `hardware-a0.6/design-a06.json`, an untracked `tools/` file, a committed `firmware/README.md` change, a deleted A0.5 board and a `docs/STATUS.md` edit without `--m7`. Each ran in a disposable `git worktree add --detach` copy that was removed afterwards. Calculator output unchanged from the architecture record |

## Primary sources in hand

Downloaded in M1 into the session scratchpad, each in its own new directory, and read with
`python -I` scripts kept in a separate directory.

| Source | Location (not in Git) | SHA-256 |
| --- | --- | --- |
| — | — | pending (M1) |

## Open findings

None yet. The architecture's open items V-01 to V-08 and P-01 to P-08 are listed in
[A0_7_STACK_ARCHITECTURE.md §13](A0_7_STACK_ARCHITECTURE.md).

## ERC warnings justified

None yet (M2).

## Exact next action

M1 step 1: download the primary sources listed in prompt §4 into the session scratchpad,
each into its own new directory, and record their SHA-256 here. Start with the Samtec ESQ
catalog page, the ESQ-1XX print and ESQ-SDT (V-01), then TPS3808, OPA376, BAT54 and the
others.
