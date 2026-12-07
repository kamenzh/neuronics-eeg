#!/usr/bin/env python3
"""Check the exported A0.6 netlist against the written design contract.

Independent sources compared with hardware-a0.6/validation/neuronic_a06.net.xml:
  * the 64-pin ADC table in docs/A0_6_ARCHITECTURE.md (section A4), for U1 and U6;
  * the J11 table in hardware-a0.6/interface-a06.json;
  * buffer channel maps written out below from architecture section B5;
  * the parts catalog hardware-a0.6/parts-a06.json (references, values, footprints, MPNs);
  * structural invariants (reference sharing, defaults, clock, bias, decoupling).
Writes hardware-a0.6/validation/netlist-checks-a06.json and exits non-zero on any failure.
"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
A06 = ROOT / 'hardware-a0.6'
NETLIST = A06 / 'validation/neuronic_a06.net.xml'
ARCH = ROOT / 'docs/A0_6_ARCHITECTURE.md'

results = []


def check(name, ok, detail=''):
    results.append(dict(check=name, ok=bool(ok), detail=detail))


def load():
    t = ET.parse(NETLIST)
    pin = {}
    members = defaultdict(set)
    for net in t.findall('nets/net'):
        for node in net.findall('node'):
            pin[node.get('ref'), node.get('pin')] = net.get('name')
            members[net.get('name')].add((node.get('ref'), node.get('pin')))
    comps = {}
    for c in t.findall('components/comp'):
        fields = {f.get('name'): (f.text or '') for f in c.findall('fields/field')}
        props = {p.get('name'): p.get('value') for p in c.findall('property')}
        comps[c.get('ref')] = dict(value=c.findtext('value'), footprint=c.findtext('footprint'),
                                   mpn=fields.get('Candidate_MPN', ''), dnp='dnp' in props,
                                   exclude_bom='exclude_from_bom' in props)
    return pin, members, comps


def arch_pin_table():
    text = ARCH.read_text(encoding='utf-8')
    start = text.index('### A4. ADC pin table')
    rows = {}
    for line in text[start:].splitlines()[1:]:
        if line.startswith('### ') or line.startswith('## '): break
        m = re.match(r'\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|', line)
        if m:
            rows[m[1]] = (m[2], m[3].strip('` '), m[4].strip('` '))
    return rows


def main():
    pin, members, comps = load()
    norm = lambda net: None if net is None or net.startswith('unconnected-') else net

    # 1. ADC pins against the architecture table
    table = arch_pin_table()
    check('architecture pin table has 64 rows', len(table) == 64, f'{len(table)} rows')
    for p in map(str, range(1, 65)):
        name, n1, n6 = table.get(p, ('?', '?', '?'))
        for ref, want in (('U1', n1), ('U6', n6)):
            want = None if want in ('NC', '—', '-') else want
            got = norm(pin.get((ref, p)))
            check(f'{ref} pin {p} {name}', got == want, f'netlist {got}, table {want}')

    # 2. J11 against interface-a06.json
    iface = json.loads((A06 / 'interface-a06.json').read_text(encoding='utf-8'))
    for row in iface['j11']:
        got = norm(pin.get(('J11', str(row['pin']))))
        check(f'J11 pin {row["pin"]}', got == row['net'], f'netlist {got}, contract {row["net"]}')
    gpios = [r['gpio'] for r in iface['j11'] if r['gpio'] is not None]
    check('J11 host GPIOs unique and outside GPIO2-5 / GPIO39-48', len(set(gpios)) == len(gpios) and
          not any(2 <= g <= 5 or 39 <= g <= 48 for g in gpios), str(gpios))

    # 3. Buffer channel maps (architecture B5 table)
    buf = {
        'U4': {'1': 'HOST_3V3', '2': 'HOST_SPI_SCLK', '3': 'HOST_SPI_MOSI', '4': 'HOST_ADS_CS1_N', '5': 'BUF_HOST_SPI_MISO',
               '7': 'GND', '8': 'IF_EN', '10': 'SPI_MISO', '11': 'BUF_ADS_CS1_N', '12': 'BUF_SPI_MOSI', '13': 'BUF_SPI_SCLK', '14': 'DVDD_3V3'},
        'U5': {'1': 'HOST_3V3', '2': 'HOST_ADS_RESET_N', '3': 'HOST_ADS_START', '4': 'HOST_ADS_PWDN_N', '5': 'BUF_HOST_ADS_DRDY1_N',
               '7': 'GND', '8': 'IF_EN', '10': 'ADS_DRDY1_N', '11': 'BUF_ADS_PWDN_N', '12': 'BUF_ADS_START', '13': 'BUF_ADS_RESET_N', '14': 'DVDD_3V3'},
        'U7': {'1': 'HOST_3V3', '2': 'HOST_ADS_CS2_N', '3': 'GND', '4': 'GND', '5': 'BUF_HOST_ADS_DRDY2_N',
               '7': 'GND', '8': 'IF_EN', '10': 'ADS_DRDY2_N', '11': None, '12': None, '13': 'BUF_ADS_CS2_N', '14': 'DVDD_3V3'},
    }
    for ref, m in buf.items():
        for p, want in m.items():
            check(f'{ref} pin {p}', norm(pin.get((ref, p))) == want, f'{norm(pin.get((ref, p)))} vs {want}')
    series = {'R41': ('BUF_SPI_SCLK', 'SPI_SCLK'), 'R42': ('BUF_SPI_MOSI', 'SPI_MOSI'), 'R43': ('BUF_ADS_CS1_N', 'ADS_CS1_N'),
              'R44': ('BUF_ADS_RESET_N', 'ADS_RESET_N'), 'R45': ('BUF_ADS_START', 'ADS_START'), 'R46': ('BUF_ADS_PWDN_N', 'ADS_PWDN_N'),
              'R47': ('BUF_HOST_SPI_MISO', 'HOST_SPI_MISO'), 'R48': ('BUF_HOST_ADS_DRDY1_N', 'HOST_ADS_DRDY1_N'),
              'R141': ('BUF_ADS_CS2_N', 'ADS_CS2_N'), 'R147': ('BUF_HOST_ADS_DRDY2_N', 'HOST_ADS_DRDY2_N')}
    for ref, nets in series.items():
        got = (pin.get((ref, '1')), pin.get((ref, '2')))
        check(f'{ref} 33R series', got == nets and comps[ref]['value'] == '33R', f'{got} {comps[ref]["value"]}')

    # 4. Defaults and two-terminal parts (architecture B2, B3, B6, E, D3)
    two = {
        'R30': ('ADS_CS1_N', 'GND', '10k'), 'R130': ('ADS_CS2_N', 'GND', '10k'), 'R31': ('ADS_RESET_N', 'GND', '10k'),
        'R32': ('ADS_PWDN_N', 'GND', '3.3k'), 'R33': ('ADS_START', 'GND', '10k'), 'R34': ('SPI_SCLK', 'GND', '10k'),
        'R35': ('SPI_MOSI', 'GND', '10k'), 'R49': ('IF_EN', 'GND', '10k'), 'R36': ('CLKSEL_U1', 'GND', '10k'),
        'R136': ('CLKSEL_U6', 'GND', '10k'), 'R72': ('CLKSEL_U1', 'DVDD_3V3', '10k DNP'),
        'R56': ('HOST_ADS_CS1_N', 'HOST_3V3', '100k'), 'R57': ('HOST_ADS_CS2_N', 'HOST_3V3', '100k'),
        'R54': ('ADS_DOUT1', 'SPI_MISO', '1k'), 'R55': ('ADS_DOUT2', 'SPI_MISO', '1k'),
        'R70': ('Y1_OUT', 'ADS_CLK', '33R'), 'R71': ('ADS_CLK', 'GND', '100k'),
        'R37': ('GPIO1_U1', 'GND', '100k'), 'R137': ('GPIO1_U6', 'GND', '100k'),
        'R38': ('GPIO2_PD', 'GND', '10k'), 'R39': ('GPIO3_PD', 'GND', '10k'), 'R40': ('GPIO4_PD', 'GND', '10k'),
        'R138': ('GPIO2_PD_U6', 'GND', '10k'), 'R139': ('GPIO3_PD_U6', 'GND', '10k'), 'R140': ('GPIO4_PD_U6', 'GND', '10k'),
        'R50': ('AVDD_5V', 'GND', '499R'), 'R52': ('AVDD_5V', 'GND', '499R'), 'R53': ('AVDD_5V', 'GND', '499R'),
        'R51': ('DVDD_3V3', 'GND', '1k'), 'R20': ('BIASOUT', 'BIASINV', '1M'), 'C10': ('BIASOUT', 'BIASINV', '1.5nF C0G'),
        'R21': ('BIASOUT', 'BIAS_LIMIT_MID', '499k'), 'R22': ('BIAS_LIMIT_MID', 'CONTACT_BIAS', '499k'),
        'R58': ('BIASINV_U6', 'BIASINV', '0R'), 'R73': ('DVDD_3V3', 'MARK_R', '1k'), 'R74': ('MARK_IN', 'GND', '47k'),
        'R75': ('MARK_IN', 'MARK_SCHMITT', '47k'), 'C15': ('REF_FILTERED', 'GND', '10pF C0G'), 'R76': ('MARK_OUT', 'GPIO1_U1', '1k'), 'R77': ('MARK_OUT', 'GPIO1_U6', '1k'),
        'C70': ('DVDD_3V3', 'GND', '100nF 50V'), 'C71': ('DVDD_3V3', 'GND', '100nF 50V'),
    }
    for ref, (a, b, v) in two.items():
        got = (pin.get((ref, '1')), pin.get((ref, '2')))
        check(f'{ref} {v} {a}-{b}', got == (a, b) and comps[ref]['value'] == v, f'{got} {comps[ref]["value"]}')
    check('R72 marked DNP', comps['R72']['dnp'])
    check('C15 marked DNP for the first build (routed estimate -4.3 pF, review L-03)', comps['C15']['dnp'])
    for ref, m in {'Y1': {'1': 'ADS_PWDN_N', '2': 'GND', '3': 'Y1_OUT', '4': 'DVDD_3V3'},
                   'U8': {'1': None, '2': 'MARK_SCHMITT', '3': 'GND', '4': 'MARK_OUT', '5': 'DVDD_3V3'},
                   'J17': {'1': 'MARK_3V3', '2': 'MARK_IN', '3': 'GND'},
                   'D15': {'1': 'MARK_R', '2': None, '3': 'MARK_3V3'},
                   'D16': {'1': 'GND', '2': 'DVDD_3V3', '3': 'MARK_SCHMITT'},
                   'U2': {'1': 'VBAT', '2': 'GND', '3': 'VBAT', '4': 'GND', '5': 'AVDD_5V'},
                   'U3': {'1': 'VBAT', '2': 'GND', '3': 'VBAT', '4': 'GND', '5': 'DVDD_3V3'},
                   'J12': {'1': 'VBAT_RAW', '2': 'GND'}, 'J10': {'1': 'CONTACT_BIAS'}}.items():
        for p, want in m.items():
            check(f'{ref} pin {p}', norm(pin.get((ref, p))) == want, f'{norm(pin.get((ref, p)))} vs {want}')

    # 5. Input chains and reference sharing (architecture C1, C2)
    def chain(ch):
        if ch <= 8: return f'J{ch}', f'R{2 * ch - 1}', f'R{2 * ch}', f'C{ch}', f'D{ch}'
        k = ch - 9; return f'J{ch + 4}', f'R{101 + 2 * k}', f'R{102 + 2 * k}', f'C{ch + 2}', f'D{ch + 2}'
    for ch in range(1, 13):
        j, ra, rb, c, d = chain(ch)
        adc, inp = ('U1', ch) if ch <= 6 else ('U6', ch - 6)
        want = {(rb, '2'), (c, '1'), (d, '3'), (adc, str(18 - 2 * inp))}
        check(f'EEG{ch} members', members[f'EEG{ch}'] == want, str(sorted(members[f'EEG{ch}'])))
        check(f'CH{ch} chain', pin[j, '1'] == f'CONTACT_{ch}' == pin[ra, '1'] and pin[ra, '2'] == f'INPUT_RMID_{ch}' == pin[rb, '1']
              and comps[ra]['value'] == comps[rb]['value'] == '100k' and comps[c]['value'] == '470pF C0G'
              and pin[c, '2'] == 'GND' and pin[d, '1'] == 'GND' and pin[d, '2'] == 'AVDD_5V', ch)
    ref_members = members['REF_FILTERED']
    want = {('R18', '2'), ('C9', '1'), ('C15', '1'), ('D9', '3')} | {(u, str(p)) for u in ('U1', 'U6') for p in (5, 7, 9, 11, 13, 15)}
    check('REF_FILTERED drives 12 INxN plus R18, C9, C15, D9', ref_members == want, str(sorted(ref_members - want)) + str(sorted(want - ref_members)))
    check('C9 is 240 pF C0G', comps['C9']['value'] == '240pF C0G')
    check('J9 REF chain', pin['J9', '1'] == 'CONTACT_REF' == pin['R17', '1'] and pin['R17', '2'] == 'INPUT_RMID_REF' == pin['R18', '1'])

    # 6. Clock, bias and bus membership
    check('ADS_CLK members', members['ADS_CLK'] == {('U1', '37'), ('U6', '37'), ('R70', '2'), ('R71', '1'), ('TP2', '1')}, str(sorted(members['ADS_CLK'])))
    check('ADS_PWDN_N reaches both ADCs, Y1 OE, R32, R46', members['ADS_PWDN_N'] == {('U1', '35'), ('U6', '35'), ('Y1', '1'), ('R32', '1'), ('R46', '2')}, str(sorted(members['ADS_PWDN_N'])))
    check('SPI_MISO members', members['SPI_MISO'] == {('U4', '10'), ('R54', '2'), ('R55', '2')}, str(sorted(members['SPI_MISO'])))
    check('BIASINV members', members['BIASINV'] == {('U1', '61'), ('R20', '2'), ('C10', '2'), ('R58', '2')}, str(sorted(members['BIASINV'])))
    check('BIASINV_U6 members', members['BIASINV_U6'] == {('U6', '61'), ('R58', '1')}, str(sorted(members['BIASINV_U6'])))
    check('BIASOUT members', members['BIASOUT'] == {('U1', '63'), ('R20', '1'), ('C10', '1'), ('R21', '1')}, str(sorted(members['BIASOUT'])))
    check('GPIO1_U1 members', members['GPIO1_U1'] == {('U1', '42'), ('R37', '1'), ('R76', '2')})
    check('GPIO1_U6 members', members['GPIO1_U6'] == {('U6', '42'), ('R137', '1'), ('R77', '2')})

    # 7. Decoupling per net (architecture D4, TI Figure 77)
    def caps(net, value=None):
        return sorted(r for r, p in members[net] if r.startswith('C') and (value is None or comps[r]['value'] == value))
    for s in ('', '_U6'):
        check(f'VCAP1{s} 100 uF', caps('VCAP1' + s) == [x for x in caps('VCAP1' + s)] and [comps[c]['value'] for c in caps('VCAP1' + s)] == ['100uF 6.3V'], str(caps('VCAP1' + s)))
        check(f'VCAP2{s} 1 uF', [comps[c]['value'] for c in caps('VCAP2' + s)] == ['1uF 25V'])
        check(f'VCAP3{s} 1 uF + 100 nF', sorted(comps[c]['value'] for c in caps('VCAP3' + s)) == ['100nF 50V', '1uF 25V'])
        check(f'VCAP4{s} 1 uF', [comps[c]['value'] for c in caps('VCAP4' + s)] == ['1uF 25V'])
        check(f'VREFP{s} 2 x 22 uF + 100 nF', sorted(comps[c]['value'] for c in caps('VREFP' + s)) == ['100nF 50V', '22uF 25V', '22uF 25V'])
    check('AVDD_5V decoupling: 12 x 1 uF, 2 x 10 uF, 2 x 100 nF, 1 x 4.7 uF', sorted(comps[c]['value'] for c in caps('AVDD_5V')) ==
          sorted(['1uF 25V'] * 12 + ['10uF 25V'] * 2 + ['100nF 50V'] * 2 + ['4.7uF 25V']), str(sorted(comps[c]['value'] for c in caps('AVDD_5V'))))
    check('C24/C124 polarity: pad 1 on VCAP1', pin['C24', '1'] == 'VCAP1' and pin['C124', '1'] == 'VCAP1_U6')

    # 8. Catalog reconciliation
    cat = json.loads((A06 / 'parts-a06.json').read_text(encoding='utf-8'))
    by_ref = {r: g for g in cat['groups'] for r in g['references']}
    refs = {r for r in comps if not r.lstrip('#').startswith('FLG')}
    check('catalog references equal netlist components', set(by_ref) == refs, f'missing {sorted(refs - set(by_ref))}, extra {sorted(set(by_ref) - refs)}')
    for r in sorted(refs & set(by_ref)):
        g = by_ref[r]; c = comps[r]
        ok = c['value'] == g['value'] and c['footprint'] == g['footprint'] and c['mpn'] == g['mpn']
        check(f'{r} catalog match', ok, f"{c['value']}|{c['footprint']}|{c['mpn']} vs {g['value']}|{g['footprint']}|{g['mpn']}")
    dup = [r for g in cat['groups'] for r in g['references']]
    check('catalog has no duplicate references', len(dup) == len(set(dup)))

    # 9. No accidental single-node nets
    allowed = {('J11', '2'), ('U8', '1'), ('D15', '2')} | {(u, p) for u in ('U1', 'U6') for p in ('17', '18', '27', '29', '60', '64')} | \
              {('U6', '63')} | {(u, p) for u in ('U4', 'U5', 'U7') for p in ('6', '9')} | {('U7', '11'), ('U7', '12')}
    singles = {next(iter(m)) for net, m in members.items() if len(m) == 1}
    check('single-node nets are exactly the intended no-connects', singles == allowed, f'unexpected {sorted(singles - allowed)}, missing {sorted(allowed - singles)}')

    out = dict(revision='A0.6', netlist=str(NETLIST.relative_to(ROOT)), checks=len(results),
               failures=[r for r in results if not r['ok']], results=results)
    (A06 / 'validation/netlist-checks-a06.json').write_text(json.dumps(out, indent=1) + '\n', encoding='utf-8')
    print(f'{len(results)} checks, {len(out["failures"])} failures')
    for f in out['failures'][:40]: print('FAIL', f['check'], '-', f['detail'])
    sys.exit(1 if out['failures'] else 0)


if __name__ == '__main__':
    main()
