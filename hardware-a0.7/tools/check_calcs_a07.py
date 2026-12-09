#!/usr/bin/env python3
"""Check the A0.7 calculator results that the design depends on (prompt §6 checks 20 and 23).

Runs hardware-a0.7/tools/stack_calcs_a07.py and asserts:
  - the DVDD G33 and the AVDD TPS3702 window "always release"; the G33 trips above 2.97 V; the TPS3702
    UV always trips above 4.75 V, its OV never trips on a healthy regulator and trips at or below 5.25 V;
  - the VBAT supervisor trips more than 0.2 V above the AVDD regulators' need (prompt check 23), a
    7.2 V pack releases it, and the headroom left for host-induced sag is >= 0.55 V (the carrier
    requirement: pack plus wiring <= 1.1 ohm at a 0.5 A host peak, architecture 16 C-10);
  - the CS power-up defaults (one module, three duplicate links, unconfigured module) all pass;
  - the ESQ insertion at the chosen standoff length is inside Samtec's range;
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
    for phrase, what in (('trips above 4.75 V (ADS1299 AVDD minimum): yes', 'TPS3702 UV can trip below 4.75 V'),
                         ('OV never trips on a healthy regulator: yes', 'TPS3702 OV can trip on a healthy regulator'),
                         ('trips at or below 5.25 V (ADS1299 recommended maximum): yes', 'TPS3702 OV above 5.25 V')):
        if phrase not in out:
            fails.append(what)
    m = re.search(r'-> margin (-?\d+\.\d+) V; a 7\.2 V pack gives about (\d+\.\d+) V on VBAT at 100 mA '
                  r'\((releases|does NOT release)\), headroom (-?\d+\.\d+)-(-?\d+\.\d+) V', out)
    vbat_margin = float(m.group(1)) if m else None
    headroom = float(m.group(4)) if m else None
    if not m or vbat_margin <= 0.2 or m.group(3) != 'releases' or headroom < 0.55:
        fails.append(f'VBAT margin {vbat_margin} V (need > 0.2), headroom {headroom} V (need >= 0.55) '
                     'or pack does not release')
    cs = re.findall(r'(VIL \d+\.\d+ V|VIH \d+\.\d+ V): (pass|FAIL)', out)
    if len(cs) != 3 or any(v != 'pass' for _, v in cs):
        fails.append(f'CS defaults {cs} (need 3 x pass)')
    m = re.search(r'insertion (\d+\.\d+) mm \(allowed [\d.]+-[\d.]+\): (pass|FAIL)', out)
    if not m or m.group(2) != 'pass':
        fails.append(f'ESQ insertion at the chosen standoff: {m.group(0) if m else "missing"}')
    m = re.search(r'STACK_PG \(U10 MR_N, C-11\).*<= (\d+\.\d+) V at -40 C .* against U10 MR VIL (\d+\.\d+) V .*: (pass|FAIL)', out)
    pg_low = float(m.group(1)) if m else None
    vil_min = float(m.group(2)) if m else None
    if not m or pg_low >= vil_min or m.group(3) != 'pass':
        fails.append(f'STACK_PG cold low {pg_low} V vs VIL {vil_min} V')
    m2 = re.search(r'Y1_OE \(U10 RESET_N -> Y1 OE, C-11\): direct <= (\d+\.\d+) V .* against SiT8008 OE VIL (\d+\.\d+) V .*: (pass|FAIL)', out)
    if not m2 or float(m2.group(1)) >= float(m2.group(2)) or m2.group(3) != 'pass':
        fails.append('Y1_OE low level margin check failed')
    inj = [(float(v), verdict) for v, verdict in re.findall(r'AVDD = (\d+\.\d+) V \((pass|FAIL)\)', out)]
    worst = max(v for v, _ in inj) if inj else None
    if len(inj) != 6 or worst >= 0.25 or any(vd != 'pass' for _, vd in inj):
        fails.append(f'injection cases {len(inj)}/6, worst {worst} V (need < 0.25)')
    saved = (A07 / 'validation' / 'stack-calcs-a07.txt').read_text(encoding='utf-8').replace('\r\n', '\n')
    if saved != out.replace('\r\n', '\n'):
        fails.append('validation/stack-calcs-a07.txt is stale: rerun and save the calculator output')
    print(f'calculator: supervisors releasing {releases}/2, VBAT margin {vbat_margin} V, headroom {headroom} V, '
          f'CS defaults {sum(v == "pass" for _, v in cs)}/3, STACK_PG low '
          f'{pg_low} V, injection worst {worst} V over {len(inj)} cases, saved output '
          f'{"fresh" if "stale" not in " ".join(fails) else "stale"}: {"PASS" if not fails else "FAIL"}')
    for f in fails:
        print('  ', f)
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
