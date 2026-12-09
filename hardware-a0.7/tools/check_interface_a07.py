#!/usr/bin/env python3
"""Verify hardware-a0.7/interface-a07.json pin-for-pin against the saved schematic netlist (prompt M7, review E-01).

Compares every J11, J18, J19 pin entry, slot CS link and GPIO3/GPIO4 strap mapping, GPIO49 safety
rule, and C-11 power-good interlock nets (STACK_PG, Y1_OE) against validation/neuronic_a07.net.xml
and design-a07.json. Exits non-zero on any mismatch. Writes nothing.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from a07_common import A07, design, fitted, load_netlist  # noqa: E402

IFACE = A07 / 'interface-a07.json'
NETXML = A07 / 'validation' / 'neuronic_a07.net.xml'


def main():
    if not IFACE.exists():
        print('interface FAIL: hardware-a0.7/interface-a07.json missing')
        return 1
    if not NETXML.exists():
        print('interface FAIL: validation/neuronic_a07.net.xml missing (run check_a07_netlist.py first)')
        return 1

    iface = json.loads(IFACE.read_text(encoding='utf-8'))
    pin, members, comps = load_netlist(NETXML)
    parts = {p['ref']: p for p in design()['parts']}
    fails = []
    checks = 0

    def check(ok, msg):
        nonlocal checks
        checks += 1
        if not ok:
            fails.append(msg)

    # 1. Connector pin-for-pin checks: J11 (14), J18 (24), J19 (12)
    for key, ref, expected_n in (('j11', 'J11', 14), ('j18', 'J18', 24), ('j19', 'J19', 12)):
        rows = iface.get(key, [])
        check(len(rows) == expected_n, f'{ref}: expected {expected_n} pins in interface-a07.json, got {len(rows)}')
        seen = set()
        for row in rows:
            pnum = str(row['pin'])
            seen.add(pnum)
            want = row['net']
            got = pin.get((ref, pnum))
            if got and got.startswith('unconnected-('):
                got = None
            check(got == want, f'{ref}.{pnum}: interface says {want!r}, netlist has {got!r}')
        check(seen == {str(i) for i in range(1, expected_n + 1)}, f'{ref}: pin numbers incomplete {sorted(seen)}')

    # 2. J11 pin 14 reversal & GPIO49 safety contract
    p14 = next((r for r in iface.get('j11', []) if r.get('pin') == 14), {})
    check(p14.get('net') == 'HOST_ADS_CS3_N' and p14.get('gpio') == 49 and p14.get('direction') == 'host to board',
          f'J11.14 contract wrong: {p14}')
    rules_txt = ' '.join(iface.get('controller', {}).get('host_rules', []))
    check('GPIO49' in rules_txt and 'slot code 01' in rules_txt, 'GPIO49 input-until-slot-01 rule missing')
    check('START is low' in rules_txt, 'E2-02 startup DRDY/START rule missing')
    check('U10 MR_N' in rules_txt and '12-28 ms' in rules_txt, 'E2-01/C-11 U10 MR_N stretcher rule missing')
    check('R72' in rules_txt and 'BENCH-ONLY' in rules_txt, 'E2-05 R72 bench-only restriction missing')

    # 3. Slot CS links and GPIO3/GPIO4 strap agreement with design-a07.json & netlist
    for slot, cfg in sorted(iface.get('slots', {}).items()):
        cs_ref = cfg['cs_link']
        cs_net = cfg['cs_net']
        check(fitted(parts[cs_ref]['variant'], slot), f'{slot}: {cs_ref} not fitted in design-a07.json')
        cs_pins = {pin.get((cs_ref, '1')), pin.get((cs_ref, '2'))}
        check(cs_pins == {cs_net, 'ADS_CS_LOCAL_N'}, f'{slot}: {cs_ref} nets {cs_pins} != {{{cs_net}, ADS_CS_LOCAL_N}}')
        expected_straps = set(cfg['fitted_straps'])
        actual_straps = {r for r in ('R83', 'R84') if fitted(parts[r]['variant'], slot)}
        check(actual_straps == expected_straps, f'{slot}: fitted straps {actual_straps} != interface {expected_straps}')
        code = ('1' if 'R84' in actual_straps else '0') + ('1' if 'R83' in actual_straps else '0')
        check(code == cfg['gpio4_3_code'], f'{slot}: strap code {code} != {cfg["gpio4_3_code"]}')

    # 4. C-11 power-good interlock nets in netlist
    pg = iface.get('power_good_interlock', {})
    check(pg.get('bus_net') == 'STACK_PG' and ('U10', '3') in members.get('STACK_PG', set()),
          'STACK_PG -> U10.3 (MR_N) missing in netlist or interface')
    check(pg.get('clock_enable_net') == 'Y1_OE'
          and {('U10', '1'), ('Y1', '1'), ('R101', '1')} == members.get('Y1_OE', set()),
          f'Y1_OE netlist members {members.get("Y1_OE")} mismatch')

    # 5. Release verdict consistency
    check(iface.get('fabrication_verdict') == 'NO-GO' and 'V-07' in iface.get('open_release_gates', []),
          'interface-a07.json must state fabrication_verdict NO-GO while V-07 is open')

    for f in fails:
        print('  FAIL', f)
    print(f'interface {"FAIL" if fails else "PASS"}: {checks - len(fails)}/{checks} assertions '
          f'(J11 14 pins, J18 24 pins, J19 12 pins, 3 slots, GPIO49 & C-11 interlock rules match netlist)')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
