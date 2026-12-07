# Neuronic A0.7: stackable ADS1299-6 module

One PCB design with one TI ADS1299-6 (six channels). Identical boards stack through Samtec ESQ
sockets J18/J19 to make a 6-, 12- or 18-channel instrument with one REF and one BIAS electrode.
Assembly variants: base (slot 1, top of the stack) and expansion (slots 2 and 3).

**Status:** design run in progress. See [the run plan](../docs/A0_7_RUN_PLAN.md) for the gate
results and [the architecture record](../docs/A0_7_STACK_ARCHITECTURE.md) for the design. Nothing
is built, ordered, uploaded or flashed. A0.5 (`hardware/`) and A0.6 (`hardware-a0.6/`) are
preserved unchanged, which `tools/check_preserved_a07.py` checks against `baseline-a07.txt`.

| Path | Contents |
| --- | --- |
| `design-a07.json`, `parts-a07.json`, `interface-a07.json` | Design data the generator reads (M2 onward) |
| `kicad/` | Generated KiCad 10 project. Never hand-edit generated sheets; change the data and regenerate |
| `footprints/` | Board-specific footprints written by `tools/make_footprints_a07.py` |
| `bom/` | Variant BOMs and placement files from `tools/bom_variants_a07.py` |
| `fabrication/` | Gerbers, drill, job file and manifest (M5) |
| `validation/` | Check outputs, calculator output and mutation-test record |
| `tools/` | A0.7 tools. Copies of A0.6 tools carry an `_a07` suffix and A0.7 paths only |

## Change and check the design (Windows, from the repository root)

```
python hardware-a0.7/tools/generate_a07.py --overwrite      # schematic, libraries, footprints from the JSON
python hardware-a0.7/tools/bom_variants_a07.py               # slot 1/2/3 BOMs and the purchasing view
python hardware-a0.7/tools/run_checks_a07.py --milestone M2  # every check for the milestone, one table
python hardware-a0.7/tools/mutations_a07.py                  # proves each check can fail (disposable copies)
```

The checks read the saved files and the architecture tables and write only under
`validation/`. `bom/bom-a07-purchasing.csv` gives quantities for a 6-, 12- and 18-channel stack;
the per-slot BOMs mark every reference FIT or DNP.

Safety: bench prototype. The shared-ground buffers give no galvanic isolation. No electrode goes
on a person with this assembly (AGENTS.md).
