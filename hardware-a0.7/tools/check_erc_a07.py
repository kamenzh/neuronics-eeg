#!/usr/bin/env python3
"""A0.7 ERC check (prompt M2 step 3): kicad-cli ERC on the schematic, 0 errors and 0 warnings.

Runs `kicad-cli sch erc --severity-all` on hardware-a0.7/kicad/neuronic_a07.kicad_sch, saves the
report to hardware-a0.7/validation/erc-a07.rpt and requires:
  - "ERC messages: 0  Errors 0  Warnings 0";
  - the ignored ERC rules are exactly the justified set below, no more. They are inherited
    from A0.6 and justified in docs/A0_7_RUN_PLAN.md ("ERC ignored rules"):
      * "Global label only appears once": every part is drawn with pin stubs and global
        labels, so one-pin nets would hide here; check_a07_netlist.py instead requires every
        named net to reach at least two pins.
      * "Four connection points are joined together": stubs meet at power symbols by design.
      * "SPICE model issue": no simulation models are used.
      * "Assigned footprint doesn't match footprint filters": bundled footprints carry the
        Neuronic: prefix; check_padmap_a07.py checks every footprint against its symbol.

Usage:  python hardware-a0.7/tools/check_erc_a07.py [--report PATH]
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from a07_common import A07, KICAD_CLI, SCH  # noqa: E402

ALLOWED_IGNORED = {
    'Global label only appears once in the schematic',
    'Four connection points are joined together',
    'SPICE model issue',
    "Assigned footprint doesn't match footprint filters",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--report', default=str(A07 / 'validation/erc-a07.rpt'))
    a = ap.parse_args()
    rpt = Path(a.report)
    rpt.parent.mkdir(parents=True, exist_ok=True)
    rpt.unlink(missing_ok=True)   # never read a stale report after a failed run (review MR-03)
    p = subprocess.run([KICAD_CLI, 'sch', 'erc', '--severity-all', '--format', 'report', '-o', str(rpt), str(SCH)],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    if p.returncode != 0 or not rpt.exists():
        print(f'erc FAIL: kicad-cli wrote no report (exit {p.returncode}): {(p.stdout + p.stderr).strip()[:300]}')
        return 1
    text = rpt.read_text(encoding='utf-8', errors='replace')
    m = re.search(r'ERC messages:\s*(\d+)\s+Errors\s+(\d+)\s+Warnings\s+(\d+)', text)
    if not m:
        print('erc FAIL: no "ERC messages" summary line in the report')
        return 1
    total, errors, warnings = (int(x) for x in m.groups())
    ignored = set()
    for block in re.findall(r'\*\* Ignored checks:\n((?:\s+- .*\n?)+)', text):
        ignored |= {line.strip()[2:].strip() for line in block.splitlines() if line.strip().startswith('- ')}
    extra = sorted(ignored - ALLOWED_IGNORED)
    problems = []
    if total or errors or warnings:
        problems.append(f'{errors} errors, {warnings} warnings ({total} messages)')
        problems += [l.strip() for l in text.splitlines() if l.startswith('[')][:10]
    if extra:
        problems.append('unjustified ignored ERC rules: ' + '; '.join(extra))
    if problems:
        print(f'erc FAIL: ' + problems[0])
        for line in problems[1:]:
            print('  ' + line)
        return 1
    print(f'erc PASS: 0 errors, 0 warnings; ignored rules {len(ignored)}/{len(ALLOWED_IGNORED)} justified; '
          f'report {rpt.relative_to(A07.parent).as_posix() if rpt.is_relative_to(A07.parent) else rpt}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
