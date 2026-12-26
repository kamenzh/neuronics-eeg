# Hardware workflow of A0.5

**History. A0.5 was never built. The current board is A0.8, see the [front page](../README.md).** This page explains how to read and check the old files.

Open [neuronic.kicad_pro](kicad/neuronic.kicad_pro) with KiCad 9 and its bundled libraries. The project includes the root sheet and the inputs, power and interface sheets. Use the saved [routed PCB](kicad/neuronic.kicad_pcb) for copper, the exported netlist for pin connectivity and the grouped/per-reference [BOM](bom/README.md) for fitted parts. The [P4 host selection](../docs/CONTROLLER_AND_ELECTRODES.md) supersedes the Nano host assumptions in `interface.json`.

## Review or edit

1. Record branch, full commit and hardware revision. Inspect the relevant sheets, actual footprint pad maps and saved tracks/zones. Compare against original datasheets and dimensioned drawings.
2. Keep the affected catalog, interface, schematic, symbols/footprints, copper, BOM and documentation consistent. `design.json` is a generated component/net/placement record. `tools/generate_hardware.py` can overwrite manual schematic edits. Never generate a board over routed copper. Preserve the refusal guard for tracks, vias and zones.
3. For deliberate copper changes, preserve the dedicated In1.Cu ground plane, refill zones, and run full schematic-parity DRC. Keep rule categories and justifications visible. For router imports, [use the guarded workflow](routing/README.md) with the matching board and dependency hashes, DSN manifest, session base design and explicit session SHA-256. Archived intermediate jobs cannot reproduce the final PCB.

## Select the relevant checks

Run commands from the repository root. Several scripts replace tracked exports, and the KiCad runner removes old results before export. Use a disposable checkout for inspection. Keep read-only documentation checks separate from circuit verification.

| Change or question | Check |
| --- | --- |
| Schematic, pad/net parity, ERC and DRC | `/usr/bin/python3 tools/validate_kicad.py` with KiCad 9 and `pcbnew`. Missing tools or failed exports leave checks incomplete. |
| Saved copper and layer policy | `/usr/bin/python3 tools/check_routing.py` |
| BOM, electrical, contact or filter assumptions | Use the applicable script in `tools/`: `prepare_bom.py`, `review_electrical.py`, `check_contact_faults.py`, `simulate_input.py`. Inspect its inputs, generated reports and diff. |
| Generator and import safeguards | `/usr/bin/python3 -m unittest discover -s tests -v` with KiCad's Python bindings. |
| Sheet and layout previews | `python3 tools/render_previews.py` for the relevant review. |
| CAM | After material CAD edits, re-export and independently inspect Gerbers, plated slots, hole tolerances, mask and stack-up. For A0.5 extract the bare-board ZIP to a temporary directory and run `python3 hardware/fabrication/A0.5/verify_cam.py <extracted-directory>` with Gerbonara 1.6.3. See the [package and manifest](fabrication/A0.5/). |

On Windows, the CLI path may be supplied explicitly to a Python environment with the required bindings. In KiCad use **Inspect → Electrical Rules Checker** and **Inspect → Design Rules Checker**, enabling schematic parity. The recorded tool version was 9.0.2. [Windows guide](../docs/START_HERE.md) · [Recorded results](validation/STATUS.md)

Revision manifests hash file bytes. A Windows checkout with Git text conversion may have CRLF bytes where the manifest used LF. Check `git ls-files --eol` when hashes differ. For an exact-byte reproduction use the Git blobs or extract `git archive` of the recorded revision in a disposable directory. Compare ZIPs as binary files. Record which bytes you checked.

Archive physical tests under [measurements](validation/measurements/README.md) with hardware revision, firmware SHA, fixture, instruments, settings, limits and raw-data reference. Keep original independent reviews intact and append current dispositions in the project records.
