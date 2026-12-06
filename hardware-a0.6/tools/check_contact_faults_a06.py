"""A0.6 power-off contact-fault DC envelope, read from the exported A0.6 netlist.

Adapted from tools/check_contact_faults.py (A0.5, unchanged). Same model: steady
positive DC drives contacts relative to PCB GND with the battery input held at
0 V; ideal zero-drop clamps feed AVDD (BAV199 to AVDD on every filtered node, and
a conservative path from BIASOUT); the only AVDD loads are the 499 ohm bleeds.
Resistors take independent -2 % (series) and +2 % (bleed) envelopes; one listed
resistor fault at a time. Pass limit: AVDD < 0.3 V (TPS7A24 VOUT <= VIN + 0.3 V).
A0.6 has 12 channel paths + REF + BIAS and three bleeds R50, R52, R53.
"""
import json
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VAL = ROOT / 'hardware-a0.6/validation'


def channel_refs(ch):
    if ch <= 8:
        return f'J{ch}', f'R{2 * ch - 1}', f'R{2 * ch}'
    k = ch - 9
    return f'J{ch + 4}', f'R{101 + 2 * k}', f'R{102 + 2 * k}'


def analyze(netlist):
    tree = ET.parse(netlist)
    nets = {(n.get('ref'), n.get('pin')): net.get('name')
            for net in tree.findall('.//nets/net') for n in net.findall('node')}
    comps = {c.get('ref'): c.findtext('value') for c in tree.findall('.//components/comp')}

    def resistor(ref, value, pins):
        actual = [nets[ref, str(i)] for i in (1, 2)]
        if actual != pins or comps[ref] != value:
            raise ValueError(f'{ref}: expected {value} {pins}, found {comps[ref]} {actual}')
        return float(value[:-1]) * {'R': 1, 'k': 1000}[value[-1]]

    paths, names = [], []
    for ch in range(1, 13):
        j, ra, rb = channel_refs(ch)
        raw, mid, out = f'CONTACT_{ch}', f'INPUT_RMID_{ch}', f'EEG{ch}'
        assert nets[j, '1'] == raw, (j, nets[j, '1'])
        paths.append((resistor(ra, '100k', [raw, mid]), resistor(rb, '100k', [mid, out])))
        names.append(f'CH{ch}')
    assert nets['J9', '1'] == 'CONTACT_REF'
    paths.append((resistor('R17', '100k', ['CONTACT_REF', 'INPUT_RMID_REF']),
                  resistor('R18', '100k', ['INPUT_RMID_REF', 'REF_FILTERED'])))
    names.append('REF')
    paths.append((resistor('R21', '499k', ['BIASOUT', 'BIAS_LIMIT_MID']),
                  resistor('R22', '499k', ['BIAS_LIMIT_MID', nets['J10', '1']])))
    names.append('BIAS')
    bleeds = [resistor(ref, '499R', ['AVDD_5V', 'GND']) for ref in ('R50', 'R52', 'R53')]
    cases = {'intact': (None, None)}
    for i in range(len(paths)):
        for j in (0, 1):
            cases[f'{names[i]}_series_{j + 1}_short'] = ((i, j), None)
    for i in range(len(bleeds)):
        cases[f'bleed_{i + 1}_open'] = (None, i)
    results = []
    for name, (short, opened) in cases.items():
        resistances = [sum(r * .98 for j, r in enumerate(pair) if (i, j) != short) for i, pair in enumerate(paths)]
        sink = sum(1 / (r * 1.02) for i, r in enumerate(bleeds) if i != opened)
        order = sorted(range(len(paths)), key=lambda i: resistances[i])   # lowest-resistance contacts first
        for count in [1, 13, 14]:
            chosen = order[:count]
            for source in [5.1, 10.2]:
                drive = sum(1 / resistances[i] for i in chosen)
                v = source * drive / (drive + sink)
                results.append(dict(fault=name, driven_contacts=count, source_v=source, avdd_v=v,
                                    peak_branch_current_ua=(source - v) / min(resistances[i] for i in chosen) * 1e6))
    worst = max(results, key=lambda row: row['avdd_v'])
    if worst['avdd_v'] >= .3:
        raise ValueError(f'DC envelope crosses the LDO stress limit: {worst}')
    return dict(revision='A0.6', description=__doc__.strip(), worst=worst,
                exclusions=['Stored charge and fast transients', 'open common copper/ground', 'loss of two or more bleeds',
                            'fault ahead of series resistors', 'negative injection, ESD and external mains',
                            'USB or instrument ground leakage', 'digital-input and J17 marker paths (see A0_6_ARCHITECTURE.md D3)',
                            'person safety'],
                cases=results)


if __name__ == '__main__':
    result = analyze(VAL / 'neuronic_a06.net.xml')
    (VAL / 'contact-faults-a06.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    w = result['worst']
    print(f"{len(result['cases'])} DC cases. Worst AVDD {w['avdd_v']:.4f} V ({w['fault']}, {w['driven_contacts']} contacts, {w['source_v']} V).")
