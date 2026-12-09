# A0.7 architecture reviews of commit 7317af0

Independent, read-only reviews of [the A0.7 stack architecture](../../A0_7_STACK_ARCHITECTURE.md)
and its calculator at commit `7317af00f8587214be46aa6b80bad884564161e6` on
`a0.7/stackable-ads1299-6`, requested in M1 of the [A0.7 design run](../../A0_7_RUN_PLAN.md).
Each report is kept exactly as the reviewer returned it. The lead session dispositions every
finding in architecture §17.

Every brief said: "Do not edit, commit, push, run any tool that writes tracked files, or
contact suppliers." The lead session's own findings (LD-01 to LD-03) were left out of the
briefs, so that reviewers started unprompted. LD-04 was found later, while answering review (a).

| Report | Scope | Provider / model | Task ID (T3 `delegate_task`) | Returned |
| --- | --- | --- | --- | --- |
| [review-b-analog-copilot.md](review-b-analog-copilot.md) | Analog and electrical: REF buffer and delay match, common mode, supervisors and the 4.75 V question, VREFP shutdown, power-off injection, bias, fuse | GitHub Copilot (`acpRegistry_github_copilot`) / `auto`, agent mode, allow_all auto | `…delegate-task%3Aaf001a11-a92d-4de9-95b0-62de28c55c20` | 2026-12-07, 9 findings (6 major, 3 minor) |
| [review-a-stack-bus-copilot.md](review-a-stack-bus-copilot.md) | Stack bus: cascaded SPI, chip selects and slot straps, shared control lines, timing, J11, `STACK_PG` logic | GitHub Copilot / `auto`, agent mode, allow_all auto | `…delegate-task%3A50164496-30ca-41e9-9247-3303e2f31a35` | 2026-12-07, 9 findings (1 blocker, 5 major, 3 minor) |
| [review-c-mechanics-copilot.md](review-c-mechanics-copilot.md) | Mechanics and manufacturing: ESQ sockets, heights, keying, standoffs, assembly jig, hand-solder process | GitHub Copilot / `auto`, agent mode, allow_all auto | `…delegate-task%3A095088aa-bd48-4c9a-9405-219eff0e8dba` | 2026-12-07, 9 findings (8 major, 1 minor) |
| [review-b2-analog-sonnet.md](review-b2-analog-sonnet.md) | Analog second opinion from another model family, same scope as (b) | Claude (`claudeAgent`) / `claude-sonnet-5-5` | `…delegate-task%3A1336a77a-70ca-4f6c-aa5c-a3594794bdd5` | 2026-12-07, 14 findings (2 major, 12 minor) |

The full task IDs start `node:delegated-task:command%3Amcp%3Ab67896e7-685d-4e7a-926a-78ba6e3a78ee%3A`
and are listed in the run plan's delegation table. Review (b2) was first saved by the
scheduled resume run at 15:01Z and checked against the delegate's output by the lead session.
