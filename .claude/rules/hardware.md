---
paths:
  - "hardware/**"
  - "tools/*.py"
  - "tests/test_workflow_guards.py"
---

For circuit, BOM or layout work, use the [hardware workflow](../../hardware/README.md) to choose the checks for the files being changed. Inspect the saved board when discussing copper. For a read-only audit, use a disposable checkout if a validator writes reports. For sourcing, compare cart MPNs against the [procurement record](../../docs/PROCUREMENT.md) and the component's actual footprint and circuit role.
