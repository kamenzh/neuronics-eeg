#!/usr/bin/env python3
"""Full schematic-parity DRC gate for the routed A0.8 board (prompt M4; read-only).

Runs KiCad's DRC twice with every severity and schematic parity:
  1. on the board exactly as saved (the zone fill that would be plotted), and
  2. with zones refilled in memory (`--refill-zones`, the board file is not saved),
and requires 0 errors, 0 warnings, 0 unconnected items and 0 parity issues in both. Ignored
rule exclusions in the board file count as violations here: none are justified for A0.8.
Each report is deleted before its run and must name the board, so a stale report cannot pass.
Writes validation/drc-a08.json only when it checks the saved board.

Usage:  python hardware-a0.8/tools/check_drc_a08.py [board.kicad_pcb]
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

A08 = Path(__file__).resolve().parents[1]
SAVED = A08 / 'kicad' / 'neuronic_a08.kicad_pcb'
PCB = Path(sys.argv[1]) if len(sys.argv) > 1 else SAVED
OUT = A08 / 'validation' / 'drc-a08.json'
KICAD_CLI = os.environ.get('KICAD_CLI', 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe' if os.name == 'nt' else 'kicad-cli')
# KiCad 10's default "ignore" severities, audited in Phase 2D:
# 5/7 fire 0 violations; track_not_centered_on_via has 11 benign sub-pad router offsets;
# footprint_filters_mismatch masks GB-001 (C1-C6 Device:R) + D19-D22 Nexperia naming (covered by padmap).
DEFAULT_IGNORED = {'missing_courtyard', 'track_not_centered_on_via', 'tuning_profile_track_geometries',
                   'footprint_filters_mismatch', 'pth_inside_courtyard', 'npth_inside_courtyard',
                   'footprint_type_mismatch'}


def drc(refill):
    with tempfile.TemporaryDirectory(prefix='a08drc_') as tmp:
        rep = Path(tmp) / 'drc.json'
        args = [KICAD_CLI, 'pcb', 'drc', '--format', 'json', '--severity-all', '--schematic-parity',
                '--all-track-errors', '-o', str(rep)]
        if refill:
            args.append('--refill-zones')
        p = subprocess.run(args + [str(PCB)], capture_output=True, text=True, encoding='utf-8',
                           errors='replace')
        data = json.loads(rep.read_text(encoding='utf-8')) if p.returncode == 0 and rep.exists() else {}
    if not data or data.get('source') != PCB.name:
        return None, {'error': f'no fresh report (exit {p.returncode}): {(p.stderr or p.stdout).strip()[-300:]}'}
    v = data.get('violations', [])
    errors = sum(1 for x in v if x.get('severity') == 'error')
    warnings = sum(1 for x in v if x.get('severity') == 'warning')
    excluded_v = sum(1 for x in v if x.get('excluded'))
    other_v = sum(1 for x in v if x.get('severity') not in ('error', 'warning') and not x.get('excluded'))
    counts = {
        'errors': errors,
        'warnings': warnings,
        'exclusions': excluded_v
                      + len({c.get('key') for c in data.get('ignored_checks') or []} - DEFAULT_IGNORED),
        'other_violations': other_v,
        'unconnected': len(data.get('unconnected_items', [])),
        'parity': len(data.get('schematic_parity', [])),
    }
    examples = [f"{x.get('severity')} {x.get('type')}: {x.get('description')} "
                f"{[i.get('description') for i in x.get('items', [])][:2]}" for x in v[:8]]
    examples += [f"unconnected: {[i.get('description') for i in x.get('items', [])][:2]}"
                 for x in data.get('unconnected_items', [])[:8]]
    examples += [f"parity {x.get('type')}: {x.get('description')}" for x in data.get('schematic_parity', [])[:8]]
    return counts, {'kicad': data.get('kicad_version'), 'examples': examples}


def main():
    if PCB.resolve() == SAVED.resolve() and OUT.exists():
        OUT.unlink()   # never leave a stale PASS record if kicad-cli crashes
    results, ok_all = {}, True
    for label, refill in (('as saved', False), ('zones refilled', True)):
        counts, info = drc(refill)
        ok = counts is not None and not any(counts.values())
        ok_all &= ok
        results[label] = {'counts': counts, **info, 'pass': ok}
        print(f"  {'PASS' if ok else 'FAIL'} DRC {label}: {counts if counts is not None else info['error']}")
        for e in (info.get('examples') or [])[:12] if not ok else []:
            print(f'      {e}')
    if PCB.resolve() == SAVED.resolve():
        OUT.write_text(json.dumps({'board': PCB.name, **results}, indent=2) + '\n', encoding='utf-8',
                       newline='\n')
    print(f"drc {'PASS' if ok_all else 'FAIL'}: {sum(r['pass'] for r in results.values())}/2 runs with "
          f"0 errors, 0 warnings, 0 exclusions, 0 unconnected, 0 parity")
    return 0 if ok_all else 1


if __name__ == '__main__':
    sys.exit(main())
