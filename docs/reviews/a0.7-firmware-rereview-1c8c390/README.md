# A0.7 firmware focused re-review at 1c8c390

- **What:** the focused re-review required by `docs/A0_7_FIRMWARE_PROMPT.md` §8, because the fixes
  for the first review ([`a0.7-firmware-c620c59`](../a0.7-firmware-c620c59/README.md)) changed
  start-up and bus rules. Run on 2026-12-09.
- **Reviewer:** Gemini 4 Neon through T3 Code `delegate_task` (provider AntiGravity; requested
  `gemini-4-neon`, the provider reported `gemini-4-neon-xhigh`), a different model family from the
  implementer (Claude Opus 5.5). It ran in its own worktree on branch
  `t3/a07-firmware-fix-review` at `1c8c390`.
- **Brief:** the fix diff `c620c59..1c8c390`, the first review report, the dispositions in
  `firmware/A0_7_FIRMWARE.md` §10, `hardware-a0.7/interface-a07.json`, the architecture, the
  firmware prompt and the SBAS499C datasheet. It was asked to check each disposition and to look
  for new defects in the fixes, not given the implementer's conclusions about them.
- **[REPORT.md](REPORT.md)** is the reviewer's final message, saved verbatim. Its `file:///` links
  point into the reviewer's temporary worktree; the line numbers refer to `1c8c390`.
- **Dispositions** of R-01 to R-07 are in
  [`firmware/A0_7_FIRMWARE.md` §10](../../../firmware/A0_7_FIRMWARE.md#10-independent-review-dispositions).
