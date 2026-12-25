---
paths:
  - "firmware/**"
  - "software/**"
  - "experiments/**"
  - "ml/**"
---

Active: `firmware/neuronic_s3` (A0.8, ESP32-S3-Zero, protocol 4) with its [specification](../../firmware/neuronic_s3/docs/SPEC.md) and [protocol](../../firmware/neuronic_s3/PROTOCOL.md). `firmware/neuronic_p4` (A0.5, protocol 1) is history: its pin numbers drive other functions on the S3. The core in `components/neuronic_core` stays free of ESP headers and is tested in `test_host` against a separate model of the board. The limits of the bench tests are in `software/neuronic_recorder/limits.py` and are compared with the copy of the bench plan in `software/tests/contract`. At the recorder boundary, check raw-frame order, timestamps and explicit loss reporting. For classifier work, split data by complete trials or sessions before windowing.
