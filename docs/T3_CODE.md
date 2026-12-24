# Continue Neuronic in T3 Code

Open the repository root on the Windows machine where the agents run. In a terminal at that root, `t3 app .` opens the folder in the running desktop app. The existing project is called **neuronics-eeg**. A fresh clone gets the shared instructions, project records and actions from Git. [T3 installation and project opening](https://t3.codes/docs/install)

## Providers and instructions

1. In **Settings → Providers**, select the local environment. For Codex, choose **Connect with ChatGPT** and the account with Plus, or use the existing signed-in Codex CLI. For Claude, select **Claude Code** and sign in with the account that has Pro. The Welcome page shows whether each provider is ready. Subscription sign-in is sufficient for this setup. Keep authentication in the providers' local stores. [T3 Codex](https://t3.codes/docs/providers-codex) · [T3 Claude](https://t3.codes/docs/providers-claude) · [Claude authentication](https://code.claude.com/docs/en/authentication)
2. Choose the provider in the chat's model picker. Keep routine edits on the usual coding model. Use higher reasoning effort or a stronger model when tracing electrical assumptions, reviewing a proposed GPIO map or diagnosing a failing check. For a second opinion, give the other provider the exact commit or diff and the claim to verify.
3. [AGENTS.md](../AGENTS.md) holds the shared working instructions. [CLAUDE.md](../CLAUDE.md) imports that file. Claude also loads the matching [hardware](../.claude/rules/hardware.md) or [acquisition](../.claude/rules/acquisition.md) rule when working in those paths. The detailed engineering sources stay available on demand. [Codex project instructions](https://developers.openai.com/codex/guides/agents-md/) · [Claude project instructions](https://code.claude.com/docs/en/memory)

## Working with both providers

The checked-in [T3 project configuration](../t3.json) defaults new chats to a Git worktree. This lets two agents inspect or change separate checkouts without sharing half-written KiCad files. Start the second checkout from the commit you want reviewed. Select **Current checkout** when you need local, uncommitted material. Existing T3 project/environment overrides can take precedence. [T3 project configuration](https://t3.codes/docs/t3-json)

Two manual actions are available from the project actions menu. **Check patch whitespace** checks tracked edits against HEAD. **Compare design with A0.5** shows a diffstat for the design and fabrication files against the A0.5 hardware commit. Both are read-only. A0.5 is history. The checks of the current board are listed in the [status](STATUS.md).

## Conversation handoff

For a **project-wide** history import, T3 offers **Settings → Projects → Import projects and their threads**. Review the selection before importing. T3 documents a best-effort import of recent visible messages, up to 200 per conversation, omitting attachments and tool activity. Switching providers also transfers a bounded conversation history. Use the repository records for details beyond those limits. [T3 import behavior](https://t3.codes/docs/welcome-page) · [Provider handoffs](https://t3.codes/docs/portable-handoffs)

A short first message for a fresh chat:

> Continue Neuronic from the current status. Read the shared instructions and the project context, decisions and status. Tell me which board revision is current, what has been measured on it, and which step of the bench plan comes next. Cite the files and wait for my next task.

At the end of significant work, record the accepted decision, revision, checks actually run and next unresolved dependency in the appropriate project records. This keeps future chats usable even when the previous provider history is unavailable.
