# Neuronic A0.7: stackable ADS1299-6 module

One PCB design with one TI ADS1299-6 (six channels). Identical boards stack through Samtec ESQ
sockets J18/J19 to make a 6-, 12- or 18-channel instrument with one REF and one BIAS electrode.
Assembly variants: base (slot 1, top of the stack) and expansion (slots 2 and 3).

**Status:** the saved board passes KiCad DRC, routing and mechanical checks. Keep
fabrication on hold for V-07 jack and plug fit and production-file approval. The
[pre-fab handoff](../docs/A0_7_PREFAB_HANDOFF.md) records the current files and
remaining measurements. The [architecture record](../docs/A0_7_STACK_ARCHITECTURE.md)
describes the design. The review archives and manifest cover the saved revision
based on `9248e4f`.
The [historical run plan](../docs/A0_7_RUN_PLAN.md) documents those gates.

| Path | Contents |
| --- | --- |
| `design-a07.json`, `parts-a07.json`, `interface-a07.json` | Design data the generator reads (M2 onward) |
| `kicad/` | Generated KiCad 10 project. Never hand-edit generated sheets; change the data and regenerate |
| `footprints/` | Board-specific footprints written by `tools/make_footprints_a07.py` |
| `bom/` | Variant BOMs and placement files from `tools/bom_variants_a07.py` |
| `fabrication/` | Current review Gerbers, drills, job file, assembly archive, shop notes and manifest |
| `validation/` | Current pre-fab review outputs and historical validation records |
| `tools/` | A0.7 tools. Copies of A0.6 tools carry an `_a07` suffix and A0.7 paths only |

## Change and check the design (Windows, from the repository root)

```
python hardware-a0.7/tools/generate_a07.py --overwrite      # schematic, libraries, footprints from the JSON
python hardware-a0.7/tools/place_a07.py                      # M3 only: placement keys and board section of the JSON
"C:/Program Files/KiCad/10.0/bin/python.exe" hardware-a0.7/tools/generate_a07.py --board --overwrite
                                                             # unrouted board from the JSON (refuses once copper exists)
python hardware-a0.7/tools/bom_variants_a07.py               # slot 1/2/3 BOMs, purchasing view, per-slot placement files
python hardware-a0.7/tools/preview_a07.py                    # 3D renders and the to-scale stack elevation
python hardware-a0.7/tools/run_checks_a07.py --milestone M3  # every check for the milestone, one table
python hardware-a0.7/tools/mutations_a07.py                  # proves each check can fail (disposable copies)
```

`mechanics-a07.json` holds the stack hardware, tolerances and the sourced height of every MPN
that `tools/check_mech_a07.py` uses. From M4 on, the routed board is the record: change placement
in KiCad, not with `place_a07.py`.

The checks read the saved files and the architecture tables and write only under
`validation/`. `bom/bom-a07-purchasing.csv` gives quantities for a 6-, 12- and 18-channel stack;
the per-slot BOMs mark every reference FIT or DNP.

Safety: bench prototype. The shared-ground buffers give no galvanic isolation. No electrode goes
on a person with this assembly (AGENTS.md).
