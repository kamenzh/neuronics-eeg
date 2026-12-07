#!/usr/bin/env python3
"""Check the A0.7 calculator results that the design depends on (prompt §6 checks 20 and 23).

Runs hardware-a0.7/tools/stack_calcs_a07.py and asserts:
  - both fixed supervisors (AVDD G50, DVDD G33) "always release" and the G33 trips above 2.97 V;
  - the VBAT supervisor margin above the AVDD regulators' need is > 0.2 V and a 7.2 V pack releases it;
  - the STACK_PG low level is < 0.99 V (SiT8008 OE VIL);
  - every power-off injection case is < 0.25 V (check 20 threshold) and marked pass;
  - hardware-a0.7/validation/stack-calcs-a07.txt equals the current output (saved output is fresh).
Prints PASS or FAIL with the numbers; exits non-zero on FAIL. Writes nothing.
"""
import re
import subprocess
import sys
from pathlib import Path

A07 = Path(__file__).resolve().parents[1]


def main():
    out = subprocess.run([sys.executable, str(A07 / 'tools' / 'stack_calcs_a07.py')], capture_output=True,
                         text=True, encoding='utf-8', check=True).stdout
    fails = []
    releases = out.count('always releases')
    if releases != 2 or 'MAY NEVER RELEASE' in out:
        fails.append(f'fixed supervisors releasing: {releases}/2')
    if 'SiT8008 -33 minimum): yes' not in out:
        fails.append('G33 does not trip above 2.97 V')
    m = re.search(r'-> margin (-?\d+\.\d+) V; a 7\.2 V pack gives about (\d+\.\d+) V on VBAT at 100 mA \((releases|does NOT release)\)', out)
    vbat_margin = float(m.group(1)) if m else None
    if not m or vbat_margin <= 0.2 or m.group(3) != 'releases':
        fails.append(f'VBAT margin {vbat_margin} V (need > 0.2) or pack does not release')
    m = re.search(r'= <= (\d+\.\d+) V against SiT8008 OE VIL 0\.99 V', out)
    pg_low = float(m.group(1)) if m else None
    if pg_low is None or pg_low >= 0.99:
        fails.append(f'STACK_PG low {pg_low} V (need < 0.99)')
    inj = [(float(v), verdict) for v, verdict in re.findall(r'AVDD = (\d+\.\d+) V \((pass|FAIL)\)', out)]
    worst = max(v for v, _ in inj) if inj else None
    if len(inj) != 6 or worst >= 0.25 or any(vd != 'pass' for _, vd in inj):
        fails.append(f'injection cases {len(inj)}/6, worst {worst} V (need < 0.25)')
    saved = (A07 / 'validation' / 'stack-calcs-a07.txt').read_text(encoding='utf-8').replace('\r\n', '\n')
    if saved != out.replace('\r\n', '\n'):
        fails.append('validation/stack-calcs-a07.txt is stale: rerun and save the calculator output')
    print(f'calculator: supervisors releasing {releases}/2, VBAT margin {vbat_margin} V, STACK_PG low '
          f'{pg_low} V, injection worst {worst} V over {len(inj)} cases, saved output '
          f'{"fresh" if "stale" not in " ".join(fails) else "stale"}: {"PASS" if not fails else "FAIL"}')
    for f in fails:
        print('  ', f)
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
