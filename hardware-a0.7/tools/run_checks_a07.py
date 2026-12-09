#!/usr/bin/env python3
"""One runner for every A0.7 check (prompt section 6, "One runner").

Runs every check that applies at the given milestone plus the preservation check, writes
hardware-a0.7/validation/checks-a07.json (commit, KiCad version, each check's numbers and
result) and prints a one-line table. A check passes only if its tool exits 0 AND a failing
mutation is recorded for it in validation/mutations-a07.json; otherwise it is UNPROVEN.

Usage:  python hardware-a0.7/tools/run_checks_a07.py --milestone M2 [--m7]
Exit status 0 only if every applicable check is PASS.

Check entries name a tool under hardware-a0.7/tools/. Tools that run inside KiCad's bundled
Python (pcbnew) set kicad=True. Every tool prints one summary line containing PASS or FAIL
and exits non-zero on FAIL.
"""
import argparse
import datetime
import json
import subprocess
import sys
from pathlib import Path

A07 = Path(__file__).resolve().parents[1]
ROOT = A07.parent
TOOLS = A07 / 'tools'
KICAD_PY = 'C:/Program Files/KiCad/10.0/bin/python.exe'
KICAD_CLI = 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe'
ORDER = ['M0', 'M1', 'M2', 'M3', 'M4', 'M5', 'M6', 'M7']

# id: (description, first milestone, tool and arguments, needs KiCad Python)
# Ids "C<n>" are the numbered checks of prompt section 6; others are run-plan checks.
CHECKS = {
    'preservation': ('A0.5/A0.6 and every protected path unchanged', 'M0',
                     ['check_preserved_a07.py'], False),
    'calculator': ('stack_calcs_a07.py: every supervisor releases, injection < 0.25 V, STACK_PG low < 0.99 V',
                   'M1', ['check_calcs_a07.py'], False),
    'pin-table': ('ADS1299-6 64-pin table equals SBAS499C and A0.6 names', 'M1',
                  ['ads_pin_table_a07.py'], False),
    'erc': ('ERC 0 errors, 0 warnings; ignored rules only the justified four', 'M2',
            ['check_erc_a07.py'], False),
    'fresh': ('saved schematic, libraries and footprints equal a fresh build from the data', 'M2',
              ['check_fresh_a07.py'], False),
    'bom-fresh': ('three slot BOMs and the purchasing view equal a fresh build from the data', 'M2',
                  ['bom_variants_a07.py', '--check'], False),
    'C16+C21+C23-netlist': ('netlist: U1 64 pins, J18/J19 (3.2), J11 (4.6), REF/BIAS lists, STACK_PG and D18, '
                            'bus reach, source resistors, data equivalence', 'M2', ['check_a07_netlist.py'], False),
    'C9+C19-variants': ('variants agree across data, schematic, BOMs and record 10; one CS link and the strap '
                        'pattern per slot; DNP list', 'M2', ['check_variants_a07.py'], False),
    'C20-injection': ('power-off injection < 0.25 V per module, every single and double fault; S-12; J17',
                      'M2', ['check_contact_faults_a07.py'], False),
    'padmap': ('every non-passive part: datasheet pinout = symbol pin names = footprint pads and numbering',
               'M2', ['check_padmap_a07.py'], False),
    'C22-placement': ('placement: outline <= 100 x 100, holes (C-06), jack order and pitch, top side only, courtyards, '
                      'source resistors <= 3 mm (check 22), R54, REF node, clusters, J19, bench test points, DRC',
                      'M3', ['check_placement_a07.py'], True),
    'C5+C6+C11-silk': ('silkscreen legends and slot table (5), reference association (6), strokes >= 0.15 mm and '
                       'text >= 1.0 mm (11)', 'M3', ['check_silk_a07.py'], True),
    'C17+C18-mech': ('keying: rotated poses disjoint, offsets blocked by studs, guard lead (17); heights from '
                     'datasheets per slot pair and within 11.05 mm, ESQ mating (18); standoff keepout, feet, jig',
                     'M3', ['check_mech_a07.py'], True),
    'C10-assembly': ('assembly drawing per slot at a printed scale; every reference, jack and connector labelled '
                     '(M3 draft)', 'M3', ['assembly_drawing_a07.py'], False),
    'C1-4+C7+C8+C14-16+C21+C23-copper': ('copper: jack links, REF chain and REF_FILTERED path (1), two-pin '
                                         'courtyards (2), via to mask (3), overlaps (4), bleed and AVDD vias (7), '
                                         'stacked runs (8), In1 (14), jack zone (15), J18/J19 (16), REF (21), '
                                         'STACK_PG (23)', 'M4', ['check_routing_a07.py'], True),
    'drc': ('full schematic-parity DRC 0/0/0/0, as saved and with zones refilled; no added exclusions', 'M4',
            ['check_drc_a07.py'], False),
    'jlc': ('JLCPCB published capabilities: widths, clearances, drills, rings, gaps, edge, plane, mask, silk',
            'M4', ['check_jlc_a07.py'], True),
    'C9+C10+C12+C13-fab': ('fabrication package: V-07 NO-GO gate, LF hashes (12), fresh CAM match & full drill/slot '
                           'table (13), 0.15 mm Gerber via-mask (3), V-08 hand-assembly & 15-page drawing (9, 10)',
                           'M5', ['check_fab_a07.py'], False),
    'interface': ('interface-a07.json matches netlist pin-for-pin on J11/J18/J19, slots, GPIO49 and C-11 interlock',
                  'M6', ['check_interface_a07.py'], False),
}


def git(*args):
    return subprocess.run(['git', '-C', str(ROOT), *args], capture_output=True, text=True,
                          encoding='utf-8').stdout.strip()


def kicad_version():
    try:
        return subprocess.run([KICAD_CLI, 'version'], capture_output=True, text=True).stdout.strip()
    except OSError:
        return 'not found'


def run_tool(args, kicad):
    tool = TOOLS / args[0]
    if not tool.exists():
        return None, [f'tool missing: {args[0]}']
    py = KICAD_PY if kicad else sys.executable
    p = subprocess.run([py, str(tool), *args[1:]], cwd=str(ROOT), capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    return p.returncode, (p.stdout + p.stderr).strip().splitlines()


def summary_line(lines):
    for line in reversed(lines):
        if 'PASS' in line or 'FAIL' in line:
            return line.strip()
    return lines[-1].strip() if lines else ''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--milestone', required=True, choices=ORDER)
    ap.add_argument('--m7', action='store_true', help='preservation in M7 mode (status files may differ)')
    ap.add_argument('--release', action='store_true',
                    help='enforce release gates (fails non-zero while V-07 or any release gate is open)')
    a = ap.parse_args()
    upto = ORDER.index(a.milestone)
    mutations = {}
    mpath = A07 / 'validation' / 'mutations-a07.json'
    if mpath.exists():
        for name, t in json.loads(mpath.read_text(encoding='utf-8')).get('tests', {}).items():
            if t.get('result') == 'mutation detected':
                mutations.setdefault(t['check'], []).append(name)
    head, clean = git('rev-parse', 'HEAD'), not git('status', '--porcelain')   # before any tool writes
    results = []
    for cid, (desc, first, args, kicad) in CHECKS.items():
        if ORDER.index(first) > upto:
            continue
        args = list(args)
        if cid == 'preservation' and (a.m7 or a.milestone == 'M7'):
            args.append('--m7')
        rc, lines = run_tool(args, kicad)
        proven = cid in mutations
        if rc is None:
            result = 'MISSING'
        elif rc != 0:
            result = 'FAIL'
        else:
            result = 'PASS' if proven else 'UNPROVEN'
        results.append({'id': cid, 'description': desc, 'from': first, 'tool': ' '.join(args),
                        'exit': rc, 'result': result, 'summary': summary_line(lines),
                        'mutations': mutations.get(cid, [])})
    # F-01: explicit open release gates from manifest/interface (V-07 stays open until caliper measurement)
    mfab = A07 / 'fabrication' / 'A0.7' / 'manifest.json'
    open_gates = json.loads(mfab.read_text(encoding='utf-8')).get('open_release_gates', ['V-07']) if mfab.exists() else ['V-07']
    fab_verdict = 'NO-GO' if open_gates else 'GO'
    record = {
        'tool': 'hardware-a0.7/tools/run_checks_a07.py',
        'milestone': a.milestone,
        'commit': head,
        'working_tree_clean_at_start': clean,
        'kicad': kicad_version(),
        'utc': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'),
        'fabrication_verdict': fab_verdict,
        'open_release_gates': open_gates,
        'counts': {k: sum(r['result'] == k for r in results) for k in ('PASS', 'FAIL', 'UNPROVEN', 'MISSING')},
        'checks': results,
    }
    out = A07 / 'validation' / 'checks-a07.json'
    out.write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(' | '.join(f'{r["id"]} {r["result"]}' for r in results))
    print(f'{a.milestone} at {record["commit"][:7]} (KiCad {record["kicad"]}): '
          f'{record["counts"]["PASS"]}/{len(results)} PASS, {record["counts"]["FAIL"]} FAIL, '
          f'{record["counts"]["UNPROVEN"]} UNPROVEN, {record["counts"]["MISSING"]} MISSING | '
          f'FABRICATION VERDICT: {fab_verdict}'
          + (f' (open gates: {", ".join(open_gates)})' if open_gates else ''))
    for r in results:
        if r['result'] != 'PASS':
            print(f'  {r["id"]}: {r["result"]}: {r["summary"]}')
    if a.release and open_gates:
        print(f'  RELEASE BLOCKED: open release gates {open_gates} (fabrication_verdict={fab_verdict})')
        return 1
    return 0 if all(r['result'] == 'PASS' for r in results) else 1


if __name__ == '__main__':
    sys.exit(main())
