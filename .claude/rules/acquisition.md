---
paths:
  - "firmware/**"
  - "software/**"
  - "experiments/**"
  - "ml/**"
---

Use the [P4 interface record](../../docs/CONTROLLER_AND_ELECTRODES.md) for controller work and the [firmware contract](../../firmware/README.md) for startup and frame format. The saved Nano GPIO numbers would drive different functions on the P4. At the recorder boundary, check raw-frame order, timestamps and explicit loss reporting. For classifier work, split data by complete trials or sessions before windowing.
