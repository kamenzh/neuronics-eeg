#!/usr/bin/env python3
"""A0.8 pad-map check: every non-passive part against its datasheet pinout, for every MPN fitted in any slot.

Scope boundary (GB-009): validates schematic symbol pins against typed datasheet pinouts and
bundled library footprints (hardware-a0.8/kicad/Neuronic.pretty/*.kicad_mod). Embedded PCB
footprint parity is enforced by check_drc_a08.py (--schematic-parity) and check_routing_a08.py.

Usage:  python hardware-a0.8/tools/check_padmap_a08.py
"""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from a08_common import A08, catalog, export_netlist, slots_by_mpn  # noqa: E402
from ads_pin_table_a08 import TI_PINS  # noqa: E402

PRETTY = A08 / 'kicad/Neuronic.pretty'

# MPN -> (package geometry, {pad: datasheet pin name}, citation)
SOT3, SOT5, SOT6 = 'SOT-23', 'SOT-23-5', 'SOT-23-6'
TPS3808 = {'1': 'RESET', '2': 'GND', '3': 'MR', '4': 'CT', '5': 'SENSE', '6': 'VDD'}
TPS3808_CITE = 'TI SBVS050N, Figure 5-1 (DBV top view) and Table 5-1, p.4'
OPA_DBV = {'1': 'OUT', '2': 'V-', '3': '+IN', '4': '-IN', '5': 'V+'}
TPS7A24 = {'1': 'IN', '2': 'GND', '3': 'EN', '4': 'NC', '5': 'OUT'}
TPS7A24_CITE = 'TI SBVS386E, DBV pin functions (fixed output), p.3'
PINOUTS = {
    'TPS3808G01DBVR': (SOT6, TPS3808, TPS3808_CITE),
    'TPS3702CX50DDCR': (SOT6, {'1': 'UV', '2': 'GND', '3': 'SENSE', '4': 'SET', '5': 'VDD', '6': 'OV'},
                        'TI SBVS251A, Table 4-1 (DDC SOT-6), p.3'),
    'OPA388IDBVT': (SOT5, OPA_DBV, 'TI SBOS777D, Pin Functions: OPA388, DBV column, p.4'),
    'TPS7A2450DBVR': (SOT5, TPS7A24, TPS7A24_CITE),
    'TPS7A2433DBVR': (SOT5, TPS7A24, TPS7A24_CITE),
    'TPS25921ADR': ('SOIC-8', {'1': 'GND', '2': 'SS', '3': 'ENUV', '4': 'IN', '5': 'OUT', '6': 'FLT', '7': 'ILIM', '8': 'OVP'},
                    'TI SLVSCE1C, D package pin functions, p.3'),
    'SN74LVC1G17DBVR': (SOT5, {'1': 'NC', '2': 'A', '3': 'GND', '4': 'Y', '5': 'VCC'},
                        'TI SCES351Y, DBV pin functions, p.3'),
    'TXU0304PWR': ('TSSOP-14', {'1': 'VCCA', '2': 'A1', '3': 'A2', '4': 'A3', '5': 'A4', '6': 'NC', '7': 'GND',
                                '8': 'OE', '9': 'NC', '10': 'B4', '11': 'B3', '12': 'B2', '13': 'B1', '14': 'VCCB'},
                   'TI SCES935A, PW pin functions, p.4 (A1-A3 in / B1-B3 out; B4 in / A4 out)'),
    'TXU0204PWR': ('TSSOP-14', {'1': 'VCCA', '2': 'A1', '3': 'A2', '4': 'A3', '5': 'A4', '6': 'NC', '7': 'GND',
                                '8': 'OE', '9': 'NC', '10': 'B4', '11': 'B3', '12': 'B2', '13': 'B1', '14': 'VCCB'},
                   'TI SCES936A, PW pin functions, p.4 (A1/A2 in, A3/A4 out; GB-008 corrected)'),
    'SiT8008BIF11-33E-2.048000G': ('SiT8008', {'1': 'OE', '2': 'GND', '3': 'OUT', '4': 'VDD'},
                                    'SiTime SiT8008B rev. 1.08 pp.2 and 10'),
    'TLV9022DDFR': ('DDF8', dict(zip(map(str, range(1, 9)),
                       ('OUT1', 'IN1-', 'IN1+', 'V-', 'IN2+', 'IN2-', 'OUT2', 'V+'))), 'TI SNOSDA3H Table 4-2 and DDF0008A'),
    '74LVC541APW-Q100J': ('TSSOP-20', {'1': 'OE1', '10': 'GND', '19': 'OE2', '20': 'VCC',
                                     **{str(i + 1): f'A{i - 1}' for i in range(1, 9)},
                                     **{str(19 - i): f'Y{i - 1}' for i in range(1, 9)}}, 'Nexperia 74LVC541A-Q100 Rev 4 Table 2, SOT360-1'),
    'SN74AUP1G125DBVR': (SOT5, {'1': 'OE', '2': 'A', '3': 'GND', '4': 'Y', '5': 'VCC'}, 'TI SCES595N, DBV pin map'),
    'SN74LVC1G04DBVR': (SOT5, {'1': 'NC', '2': 'A', '3': 'GND', '4': 'Y', '5': 'VCC'}, 'TI SCES214, DBV pin map'),
    'ADG4612BRUZ': ('TSSOP-16', dict(zip(map(str, range(1, 17)),
                       ('IN1', 'D1', 'S1', 'VSS', 'GND', 'S4', 'D4', 'IN4',
                        'IN3', 'D3', 'S3', 'NC', 'VDD', 'S2', 'D2', 'IN2'))),
                     'ADI ADG4612 rev. 0 Figure 2 and Table 8, TSSOP'),
    'TLV803EA30DBZR': (SOT3, {'1': 'GND', '2': 'RESET', '3': 'VDD'}, 'TI SLVSES2J Fig 6-1 and Table 12-1, standard DBZ'),
    'REF3312AIDBZT': (SOT3, {'1': 'IN', '2': 'OUT', '3': 'GND'}, 'TI SBOS392I Table 5-1'),
    'SN74LVC1G97DBVR': (SOT6, {'1': 'B', '2': 'GND', '3': 'A', '4': 'Y', '5': 'VCC', '6': 'C'}, 'TI SCES416O Tables 4-1, 7-1'),
    'AO3400A': (SOT3, {'1': 'G', '2': 'S', '3': 'D'}, 'AOS AO3400A p.1'),
    'PMEG2010ER,115': ('SOD123W', {'1': 'K', '2': 'A'},
                       'Nexperia PMEG2010ER (2023-07-01) Table 2 (Pinning), p.2, cathode bar on pin 1 (GB-008 corrected)'),
    'BAT54,235': (SOT3, {'1': 'A', '2': 'NC', '3': 'K'}, 'Nexperia BAT54 series Rev 5, Table 2 (BAT54), p.1'),
    'BAV199,215': (SOT3, {'1': 'A1', '2': 'K2', '3': 'K1A2'},
                   'Nexperia/NXP BAV199 (2001 Oct 12) pinning p.2; onsemi BAV199L SOT-23 style 11'),
    'SS14-E3/61T': ('SMA', {'1': 'K', '2': 'A'}, 'Vishay SS14 DO-214AC, cathode band = pad 1 (KiCad D_SMA)'),
    'ADS1299-6PAG': ('TQFP-64', {str(k): v[0] for k, v in TI_PINS.items()}, 'TI SBAS499C, pin configuration p.5, pin functions pp.6-7'),
    **{f'SSQ-1{n:02d}-{tail}-G-D': (f'SSQ-{n}', {str(k): str(k) for k in range(1, 2 * n + 1)},
                                    'Samtec SSQ-1XX print rev BH, -D numbering')
       for n in (12, 6) for tail in ('03', '01')},
    '612014235121': ('HDR-2x7', {str(k): str(k) for k in range(1, 15)},
                    'Wurth 612014235121 Rev 002.001 p.1 2x7 shrouded header (rec 1.02 +/-0.05 mm; CAD 1.10 mm per GB-003)'),
    '61300211121': ('HDR-1x2', {'1': 'A', '2': 'B'}, 'Wurth 61300211121 1x2 header used as SW1 (SW_SPST A = pad 1, B = pad 2)'),
    'B2B-XH-A': ('XH-2', {'1': '1', '2': '2'}, 'JST eXH catalog: pitch 2.5, hole 1.0 +0.1/0 for 2 circuits (V-05)'),
    '81000000040': ('JACK', {'1': '1'},
                    'Sinelink black 3P gallery drawing, signal pin 1.5 mm, tab offset 10.15 mm'),
}
ALTERNATES = {'OPA376AIDBVT': ('OPA388IDBVT', OPA_DBV, 'TI SBOS406G, DBV column, p.3')}
PASSIVE_LIBS = ('Device:R', 'Device:C', 'Device:C_Polarized', 'Device:Polyfuse', 'Connector:TestPoint')
FOOTPRINT_OF = {'DDF8': 'TI_DDF0008A', SOT3: 'SOT-23', SOT5: 'SOT-23-5', SOT6: 'SOT-23-6', 'TSSOP-14': 'TSSOP-14_4.4x5mm_P0.65mm',
                'TQFP-64': 'TQFP-64_10x10mm_P0.5mm', 'SiT8008': 'Oscillator_SiT8008_2520',
                'SOIC-8': 'SOIC-8_3.9x4.9mm_P1.27mm',
                'SMA': 'D_SMA', 'SSQ-12': 'Samtec_SSQ-112-G-D_2x12_P2.54mm',
                'SSQ-6': 'Samtec_SSQ-106-G-D_2x06_P2.54mm', 'HDR-2x7': 'PinHeader_2x07_P2.54mm_Vertical_KeyShroud',
                'HDR-1x2': 'PinHeader_1x02_P2.54mm_Vertical', 'XH-2': 'JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical',
                'JACK': 'P1_36619_Touchproof_RA', 'SOD123W': 'Nexperia_CFP3_SOD-123W',
                'HDR-2x2': 'PinHeader_2x02_P2.54mm_Vertical',
                'TSSOP-16': 'TSSOP-16_4.4x5mm_P0.65mm', 'TSSOP-20': 'TSSOP-20_4.4x6.5mm_P0.65mm'}


def norm(name):
    """Symbol and datasheet names to one spelling: ~{RESET} = RESET, V– = V-, A4Y = A4, K1_A2 = K1A2."""
    n = name.replace('~{', '').replace('}', '').replace('–', '-').replace('−', '-').upper()
    n = re.sub(r'^(A\d|B\d)Y$', r'\1', n)
    n = n.replace('_', '')
    return {'NCGND': 'NC', 'PIN1': '1'}.get(n, re.sub(r'^PIN(\d+)$', r'\1', n))


def pads(fp):
    text = (PRETTY / f'{fp}.kicad_mod').read_text(encoding='utf-8')
    out = {}
    for m in re.finditer(r'\(pad "([^"]*)" (\w+) (\w+)\s*\(at ([-\d.]+) ([-\d.]+)(?: [-\d.]+)?\)\s*\(size ([-\d.]+) ([-\d.]+)\)'
                         r'(?:\s*\(drill (oval )?([-\d.]+)(?: ([-\d.]+))?\))?', text):
        num, kind, shape, x, y, sx, sy, oval, d1, d2 = m.groups()
        if num:
            out[num] = dict(kind=kind, shape=shape, x=float(x), y=float(y), sx=float(sx), sy=float(sy), drill=float(d1) if d1 else None)
    return out


def close(a, b, tol=0.011):
    return abs(a - b) <= tol


def geometry(pkg, p):
    """Return a list of problems with the pad positions for this package (empty = standard)."""
    probs = []

    def dual(n, pitch):
        half = n // 2
        left = [p[str(i)] for i in range(1, half + 1)]
        right = [p[str(i)] for i in range(half + 1, n + 1)]
        if not all(q['x'] < 0 for q in left) or not all(q['x'] > 0 for q in right):
            probs.append(f'pins 1-{half} not all on the left, {half + 1}-{n} not all on the right')
        ys_l, ys_r = [q['y'] for q in left], [q['y'] for q in right]
        if ys_l != sorted(ys_l) or ys_r != sorted(ys_r, reverse=True):
            probs.append('not counter-clockwise from pin 1 at top-left')
        if not all(close(b - a, pitch) for a, b in zip(ys_l, ys_l[1:])):
            probs.append(f'pitch is not {pitch}')

    if pkg == SOT3:
        if not (p['1']['x'] < 0 and p['2']['x'] < 0 and p['3']['x'] > 0 and p['1']['y'] < p['2']['y']
                and close(p['3']['y'], 0) and close(p['2']['y'] - p['1']['y'], 1.9)):
            probs.append('SOT-23: expected 1 top-left, 2 bottom-left, 3 right centre, 1.90 mm apart')
    elif pkg == SOT5:
        ok = (all(p[str(i)]['x'] < 0 for i in (1, 2, 3)) and p['4']['x'] > 0 and p['5']['x'] > 0 and
              p['1']['y'] < p['2']['y'] < p['3']['y'] and p['4']['y'] > p['5']['y'] and
              close(p['4']['y'], p['3']['y']) and close(p['5']['y'], p['1']['y']) and close(p['2']['y'] - p['1']['y'], 0.95))
        if not ok:
            probs.append('SOT-23-5: expected 1-3 down the left at 0.95, 4 bottom-right, 5 top-right')
    elif pkg == 'DDF8':
        dual(8, 0.65)
        for pin, pad in p.items():
            if not (close(abs(pad['x']), 1.3) and close(pad['sx'], 1.05) and close(pad['sy'], 0.45)):
                probs.append('TI DDF0008A pad ' + pin + ' land mismatch')
    elif pkg == SOT6:
        dual(6, 0.95)
    elif pkg == 'SOIC-8':
        dual(8, 1.27)
        for num, q in p.items():        # body 3.9, leads end at 2.90 to 3.10 mm from the middle
            if not (close(q['sy'], 0.6) and abs(q['x']) - q['sx'] / 2 <= 1.95 and abs(q['x']) + q['sx'] / 2 >= 3.4):
                probs.append(f'SOIC-8 pad {num} does not hold the lead with a 0.3 mm toe')
    elif pkg.startswith('TSSOP-'):
        dual(int(pkg.split('-')[1]), 0.65)
    elif pkg == 'TQFP-64':
        sides = [range(1, 17), range(17, 33), range(33, 49), range(49, 65)]
        l, b, r, t = ([p[str(i)] for i in s] for s in sides)
        if not (all(q['x'] < -5 for q in l) and all(q['y'] > 5 for q in b) and all(q['x'] > 5 for q in r)
                and all(q['y'] < -5 for q in t)):
            probs.append('TQFP-64: pins 1-16 left, 17-32 bottom, 33-48 right, 49-64 top expected')
        seqs = [[q['y'] for q in l], [q['x'] for q in b], [-q['y'] for q in r], [-q['x'] for q in t]]
        if any(s != sorted(s) for s in seqs):
            probs.append('TQFP-64: not counter-clockwise from pin 1 at top-left')
        if not all(close(s[i + 1] - s[i], 0.5) for s in seqs for i in range(15)):
            probs.append('TQFP-64: pitch is not 0.50')
    elif pkg == 'SiT8008':
        q = p
        if not (q['1']['x'] < 0 < q['2']['x'] and q['1']['y'] > 0 and q['2']['y'] > 0 and q['3']['x'] > 0 > q['3']['y']
                and q['4']['x'] < 0 and q['4']['y'] < 0):
            probs.append('SiT8008: expected 1 bottom-left, 2 bottom-right, 3 top-right, 4 top-left (top view)')
        # SiTime land pattern with the outer ends 0.6 mm longer, so an iron reaches the pads (inner edges unchanged)
        for num, (x, y) in {'1': (-1.25, 0.75), '2': (1.25, 0.75),
                            '3': (1.25, -0.75), '4': (-1.25, -0.75)}.items():
            pad = q[num]
            if not all(close(pad[k], expected, .001) for k, expected in
                       [('x', x), ('y', y), ('sx', 1.7), ('sy', 1.0)]):
                probs.append(f'SiT8008 2520: pad {num} differs from the lengthened SiTime land pattern')
    elif pkg in ('SMA', 'SOD123W'):
        if not p['1']['x'] < 0 < p['2']['x']:
            probs.append('SMA: pad 1 (cathode) expected on the left, the silkscreen band side')
    elif pkg.startswith('SSQ-'):
        n = int(pkg.split('-')[1])
        for k in range(1, 2 * n + 1):
            q = p[str(k)]
            want = ((k - 1) // 2 * 2.54, 0.0 if k % 2 else 2.54)
            if not (close(q['x'], want[0]) and close(q['y'], want[1])):
                probs.append(f'SSQ pad {k} at ({q["x"]}, {q["y"]}), expected {want} (-D numbering)')
            if q['kind'] != 'thru_hole' or not close(q['drill'] or 0, 1.10, 0.001) or not close(q['sx'], 1.70) or not close(q['sy'], 1.70):
                probs.append(f'SSQ pad {k}: drill {q["drill"]} pad {q["sx"]}x{q["sy"]}, expected 1.10 and 1.70')
        if p['1']['shape'] != 'rect':
            probs.append('SSQ pad 1 not marked (rect)')
    elif pkg in ('HDR-2x7', 'HDR-2x2'):
        for k in range(1, len(p) + 1):
            q = p[str(k)]
            want = (0.0 if k % 2 else 2.54, (k - 1) // 2 * 2.54)
            if not (close(q['x'], want[0]) and close(q['y'], want[1])):
                probs.append(f'2x7 pad {k} at ({q["x"]}, {q["y"]}), expected {want} (odd/even rows)')
        if p['1']['shape'] not in {'rect', 'roundrect'}:
            probs.append('2-row header pad 1 lacks the asymmetric mark')
    elif pkg == 'HDR-1x2':
        if not (close(p['2']['y'] - p['1']['y'], 2.54) and p['1']['shape'] == 'rect'):
            probs.append('1x2: expected 2.54 pitch and a square pad 1')
    elif pkg == 'XH-2':
        if not close(p['2']['x'] - p['1']['x'], 2.5):
            probs.append('XH: pitch is not 2.50')
        for k in ('1', '2'):
            if not close(p[k]['drill'] or 0, 1.0, 0.001):
                probs.append(f'XH pad {k}: drill {p[k]["drill"]}, V-05 requires 1.0 +0.1/0 for 2 circuits')
    elif pkg == 'JACK':
        if not (p['1']['kind'] == 'thru_hole' and (p['1']['drill'] or 0) >= 1.5 + 0.2):
            probs.append('jack: pin 1 hole must clear the 1.5 mm signal pin')
    return probs


def main():
    net = ET.parse(export_netlist())
    libpins = {(lp.get('lib'), lp.get('part')): {q.get('num'): q.get('name') for q in lp.findall('pins/pin')}
               for lp in net.findall('libparts/libpart')}
    groups = {r: g for g in catalog()['groups'] for r in g['references']}
    results = []

    def check(section, ok, what):
        results.append((section, bool(ok), what))

    def one(ref, mpn, fp, sym):
        if mpn not in PINOUTS:
            check('coverage', False, f'{ref} {mpn}: no datasheet pinout in this check')
            return
        pkg, pins, cite = PINOUTS[mpn]
        check('footprint', fp == FOOTPRINT_OF[pkg], f'{ref} {mpn}: footprint {fp}, expected {FOOTPRINT_OF[pkg]}')
        bad = [f'{k}:{sym.get(k)}!={v}' for k, v in pins.items() if norm(sym.get(k, '?')) != norm(v)]
        extra = sorted(set(sym) - set(pins))
        check('symbol vs datasheet', not bad and not extra,
              f'{ref} {mpn}: {len(pins)} symbol pin names = {cite}' + (f'; differ {bad[:6]}' if bad else '')
              + (f'; extra pins {extra}' if extra else ''))
        p = pads(fp)
        check('footprint pads', set(p) == set(pins), f'{ref} {fp}: pads {len(p)} = datasheet pins {len(pins)}'
              + (f'; differ {sorted(set(p) ^ set(pins))[:6]}' if set(p) != set(pins) else ''))

    # two-lead and one-lead parts that the library class treats as passive
    fuse, pin = pads('Fuse_Radial_MF-R020_P5.08mm'), pads('TestPin_1x01_P2.54mm')
    check('leaded parts', {k: (q['x'], q['y'], q['drill'], q['sx']) for k, q in fuse.items()} == {'1': (-2.54, 0, 0.9, 1.8), '2': (2.54, 0, 0.9, 1.8)},
          'F1: holes 5.08 mm apart, 0.90 mm hole for the 0.51 mm lead (Bourns MF-R rev AR p.3)')
    check('leaded parts', {k: (q['x'], q['y'], q['drill'], q['sx']) for k, q in pin.items()} == {'1': (0, 0, 1.1, 1.7)},
          'test pin: 1.10 mm hole for the 0.64 mm square pin (diagonal 0.905 mm)')
    use = {c.get('ref'): c.findtext('footprint').split(':')[-1] for c in net.findall('components/comp')}
    for ref, fp in (('F1', 'Fuse_Radial_MF-R020_P5.08mm'), ('TP1', 'TestPin_1x01_P2.54mm'), ('TP10', 'TestPin_1x01_P2.54mm'),
                    ('TP16', 'TestPin_1x01_P2.54mm')):
        check('leaded parts', use.get(ref) == fp, f'{ref} uses {use.get(ref)}, expected {fp}')

    seen_mpn, seen_fp = set(), set()
    for c in net.findall('components/comp'):
        ref = c.get('ref')
        src = c.find('libsource')
        lib = f'{src.get("lib")}:{src.get("part")}'
        if lib in PASSIVE_LIBS:
            continue
        fp = c.findtext('footprint').split(':')[-1]
        seen_fp.add(fp)
        for mpn in slots_by_mpn(groups[ref]):
            seen_mpn.add(mpn)
            one(ref, mpn, fp, libpins[(src.get('lib'), src.get('part'))])

    check('coverage', len(seen_mpn) > 0, f'non-passive MPNs inspected: {len(seen_mpn)} (must be > 0)')

    # package geometry, once per footprint
    for pkg, fp in FOOTPRINT_OF.items():
        if fp not in seen_fp:
            continue
        probs = geometry(pkg, pads(fp))
        check('geometry', not probs, f'{fp}: ' + ('standard numbering and pitch' if not probs else '; '.join(probs[:4])))
    uncovered = sorted(seen_fp - set(FOOTPRINT_OF.values()))
    check('coverage', not uncovered, f'non-passive footprints without a geometry check: {uncovered or "none"}')

    # pin-compatibility check only, no purchasing alternates
    for alt, (base, pins, cite) in ALTERNATES.items():
        check('alternates', PINOUTS[base][1] == pins and PINOUTS[base][0] == SOT5,
              f'{alt} ({cite}) has the same DBV pinout as {base}')

    failed = [r for r in results if not r[1]]
    sections = {}
    for s, ok, _ in results:
        sections.setdefault(s, [0, 0])
        sections[s][0] += ok
        sections[s][1] += 1
    detail = '; '.join(f'{k} {a}/{b}' for k, (a, b) in sections.items())
    scope = 'scope: schematic symbols vs library .kicad_mod (PCB parity requires check_drc_a08 + check_routing_a08)'
    if failed:
        print(f'padmap FAIL: {len(results) - len(failed)}/{len(results)} assertions ({detail}); {scope}')
        for s, _, what in failed[:25]:
            print(f'  [{s}] {what}')
        return 1
    print(f'padmap PASS: {len(results)}/{len(results)} assertions over {len(seen_mpn)} MPNs and {len(seen_fp)} '
          f'footprints ({detail}); {scope}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
