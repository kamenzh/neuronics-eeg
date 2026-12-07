#!/usr/bin/env python3
"""Reconcile the A0.6 catalog, review BOM, schematic netlist and PCB.

Sources, all under hardware-a0.6/:
  parts-a06.json                 intended parts (catalog groups with references)
  bom/bom-a06-review.csv         review BOM written by generate_a06.py
  validation/neuronic_a06.net.xml schematic netlist exported by kicad-cli
  kicad/neuronic_a06.kicad_pcb   saved board (placement or routed)

For every reference the four sources must agree on presence, footprint, value,
candidate MPN, DNP and BOM inclusion. Board-only footprints (mounting holes) and
power flags are the only allowed one-sided items. Writes
validation/bom-reconciliation-a06.json and exits non-zero on any mismatch.
"""
import csv
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

A06 = Path(__file__).resolve().parents[1]
BOARD_ONLY = re.compile(r'^H\d+$')


def catalog():
    data = json.loads((A06 / 'parts-a06.json').read_text(encoding='utf-8'))
    groups = data['groups'] if isinstance(data, dict) else data
    out = {}
    for g in groups:
        for ref in g['references']:
            if ref in out:
                raise SystemExit(f'catalog lists {ref} twice')
            out[ref] = {'value': g['value'], 'fp': g['footprint'], 'mpn': '' if g.get('no_part') else g['mpn'],
                        'dnp': bool(g.get('dnp')), 'in_bom': not g.get('no_part')}
    return out


def bom():
    out = {}
    with (A06 / 'bom' / 'bom-a06-review.csv').open(encoding='utf-8', newline='') as f:
        for row in csv.DictReader(f):
            mpn = row['Proposed_MPN']
            out[row['Reference']] = {'value': row['Value'], 'fp': row['Footprint'],
                                     'mpn': '' if mpn == 'no part' else mpn,
                                     'dnp': row['DNP'] == 'yes', 'in_bom': row['In_BOM'] == 'yes'}
    return out


def schematic():
    out = {}
    root = ET.parse(A06 / 'validation' / 'neuronic_a06.net.xml').getroot()
    for comp in root.find('components'):
        ref = comp.attrib['ref']
        if ref.lstrip('#').startswith('FLG'):
            continue
        props = {p.attrib['name']: p.attrib.get('value', '') for p in comp.findall('property')}
        out[ref] = {'value': comp.findtext('value'), 'fp': comp.findtext('footprint'),
                    'mpn': props.get('Candidate_MPN', ''), 'dnp': 'dnp' in props,
                    'in_bom': 'exclude_from_bom' not in props}
    return out


def blocks(text, head):
    """Yield the top-level s-expression blocks of the board that start with head."""
    for m in re.finditer(r'\n\t\(' + head + r'\b', text):
        start, depth, quoted = m.start() + 2, 0, False
        for i in range(start, len(text)):
            ch = text[i]
            if ch == '"' and text[i - 1] != '\\':
                quoted = not quoted
            elif not quoted and ch == '(':
                depth += 1
            elif not quoted and ch == ')':
                depth -= 1
                if depth == 0:
                    yield text[start:i + 1]
                    break


def pcb():
    out = {}
    text = (A06 / 'kicad' / 'neuronic_a06.kicad_pcb').read_text(encoding='utf-8')
    for blk in blocks(text, 'footprint'):
        fpid = re.match(r'\(footprint "([^"]+)"', blk).group(1)
        prop = dict(re.findall(r'\(property "([^"]+)" "([^"]*)"', blk))
        attr = re.search(r'\(attr([^)]*)\)', blk)
        flags = attr.group(1).split() if attr else []
        out[prop['Reference']] = {'value': prop.get('Value', ''), 'fp': fpid, 'mpn': prop.get('Candidate_MPN', ''),
                                  'dnp': 'dnp' in flags, 'in_bom': 'exclude_from_bom' not in flags,
                                  'board_only': 'board_only' in flags}
    return out


def main():
    sources = {'catalog': catalog(), 'bom': bom(), 'schematic': schematic(), 'pcb': pcb()}
    failures, checks = [], 0
    board_only = sorted(r for r, p in sources['pcb'].items() if p.get('board_only'))
    for ref in board_only:
        checks += 1
        if not BOARD_ONLY.match(ref) or any(ref in sources[s] for s in ('catalog', 'bom', 'schematic')):
            failures.append(f'{ref}: unexpected board-only footprint')
    refs = set().union(*(set(s) for s in sources.values())) - set(board_only)
    for ref in sorted(refs):
        checks += 1
        missing = [name for name, s in sources.items() if ref not in s]
        if missing:
            failures.append(f'{ref}: missing from {", ".join(missing)}')
            continue
        for key in ('value', 'fp', 'mpn', 'dnp', 'in_bom'):
            checks += 1
            seen = {name: s[ref][key] for name, s in sources.items()}
            if len(set(seen.values())) != 1:
                failures.append(f'{ref}: {key} differs {seen}')
    fitted = [r for r, p in sources['catalog'].items() if p['in_bom'] and not p['dnp']]
    groups = Counter(sources['catalog'][r]['mpn'] for r in fitted)
    summary = {
        'references': len(refs), 'board_only': board_only, 'checks': checks, 'failures': failures,
        'fitted_positions': len(fitted), 'distinct_fitted_mpns': len(groups),
        'dnp': sorted(r for r, p in sources['catalog'].items() if p['dnp']),
        'no_part': sorted(r for r, p in sources['catalog'].items() if not p['in_bom']),
        'fitted_quantity_by_mpn': dict(sorted(groups.items())),
    }
    (A06 / 'validation' / 'bom-reconciliation-a06.json').write_text(json.dumps(summary, indent=2) + '\n',
                                                                     encoding='utf-8', newline='\n')
    for f in failures:
        print('FAIL', f)
    print(f'{len(refs)} references, {checks} checks, {len(failures)} failures; '
          f'{len(fitted)} fitted positions, {len(groups)} distinct MPNs, board-only {board_only}')
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main())
