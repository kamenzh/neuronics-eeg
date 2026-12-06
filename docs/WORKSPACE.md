# Workspace and upstream

The canonical repository is [kamenzh/neuronics-eeg](https://github.com/kamenzh/neuronics-eeg). Open the repository root for both CAD and agent work. The [T3 Code guide](T3_CODE.md) covers providers, project actions and conversation import.

- [Current status](STATUS.md) identifies the reviewed revision, recorded checks and outstanding work.
- [Project context](CONTEXT.md) maps each question to the appropriate source.
- [Decisions](DECISIONS.md) links the hardware revisions and explains the P4 controller choice.
- [Hardware workflow](../hardware/README.md) covers KiCad 9, guarded routing and validation.
- [Procurement](PROCUREMENT.md) distinguishes the A0.5 BOM from the later DigiKey cart.

Start a local review with `git status --short --branch` and `git rev-parse HEAD`. A0.5 fabrication and assembly candidates are in [hardware/fabrication/A0.5](../hardware/fabrication/A0.5/).
