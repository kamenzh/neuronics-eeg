# Starting an engineering task

Open the repository root. Codex and Claude share the [project instructions](../AGENTS.md). Use the [T3 Code handoff](T3_CODE.md) when resuming an existing conversation.

Example for the current controller integration work:

> Review the ESP32-P4-WIFI6-DB interface for A0.5. Start with the controller integration record and the Waveshare schematic for the exact board revision. Compare each EEG-side J11 signal with an available P4 pin, including direction, reset state and peripheral conflicts. Identify supported power entry and the missing current measurements. Return a proposed mapping and an evidence table for review. Keep CAD and fabrication files unchanged.

For another task, specify the outcome, affected revision and evidence needed. For a second-provider review, give it the commit or diff and the question to check.
