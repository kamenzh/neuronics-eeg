# RC3.1 release input only

This [snapshot](interface-a08.json) is the original interface from `db7e99d`. It preserves the exact source hashed in the [fabrication manifest](../../fabrication/A0.8/manifest.json). Its USB exclusion wording is obsolete. Do not build from it.

Use the [current interface](../../interface-a08.json) and [harness instructions](../../harness/HARNESS.md). The single change replaces the obsolete carrier description with the printed guard, L6 key, plug exclusion in both directions and undocking before USB. The fabrication checker verifies the archived input and the active field separately, including the Git blobs. No pin, copper or archived fabrication package changed.
