---
paths:
  - "hardware/**"
  - "hardware-a0*/**"
  - "tools/*.py"
  - "tests/test_workflow_guards.py"
---

The active board is A0.8 in `hardware-a0.8`, on the branch `docs/build-yours` until the first board has passed its tests. Its README says which files are sources and which are generated. `hardware`, `hardware-a0.6` and `hardware-a0.7` are history: read them, do not change them, do not build them. For circuit, BOM or layout work choose the checks for the files being changed. Inspect the saved board when discussing copper. For a read-only audit, use a disposable checkout if a validator writes reports. For sourcing, compare MPNs against `parts-a08.json`, the actual footprint and the role in the circuit.
