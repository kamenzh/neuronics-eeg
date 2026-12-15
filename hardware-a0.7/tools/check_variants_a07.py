#!/usr/bin/env python3
"""A0.7 variant check (prompt M2 step 3; section 6 checks 9 and 19 on the schematic and BOMs).

Every board has the same copper; what is fitted depends on the slot. This check compares four
independent views of the fitting state and requires them to agree:
  - the data (design-a07.json Variant, parts-a07.json dnp);
  - the schematic (each symbol's Variant field and DNP attribute, from a fresh netlist export);
  - the three per-slot BOMs and the purchasing view in hardware-a0.7/bom/ (files on disk);
  - the record: architecture section 10 ("Fitted on") and the slot table of section 2.2.
Assertions:
  - the base BOM fits every BASE part; the expansion BOMs fit none of them;
  - each slot fits exactly one CS link and it joins the local CS pin to that slot's CS line,
    and the fitted strap pull-ups give that slot's GPIO4/GPIO3 pattern (section 2.2), traced
    through the netlist;
  - the parts the record keeps unfitted (R58, R72, R98) are DNP in every output;
  - D17 and D19 are fitted on every board and C15 on the base (record sections 8.5 and 6.2; all
    three deviate from the prompt's early DNP list and are flagged for Kamen in the run plan);
  - purchasing quantities equal the per-slot BOM sums;
  - from milestone M3 (once the board exists) the three placement files list exactly the
    fitted parts of each slot, and every board footprint carries the data's Variant field,
    with KiCad's DNP attribute set exactly on the DNP parts (check 9 on the board).

Usage:  python hardware-a0.7/tools/check_variants_a07.py
"""
import csv
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from a07_common import (A07, SLOTS, catalog, design, designator_table, export_netlist, fitted,  # noqa: E402
                        load_netlist, slot_table)
from bom_variants_a07 import PLACEMENT, PURCHASING, SLOT_FILES  # noqa: E402

RECORD_DNP = ('R58', 'R72', 'R98')             # architecture sections 6.6, 7, 10 (D19 fitted per C-12)
RECORD_FIT = {'D17': SLOTS, 'D19': SLOTS, 'D20': SLOTS, 'D21': SLOTS, 'D22': SLOTS, 'U3': SLOTS,
              'R106': ('SLOT2',), 'R107': ('SLOT3',), 'J20': ('SLOT1',), 'Y1': ('SLOT1',), 'C15': ('SLOT1',)}  # architecture 8.5 (C-07, C-12) and 6.2
PROMPT_DNP = ('R58', 'R72', 'R98', 'D17', 'C15')


def read_csv(path):
    with open(path, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def vtext(v):
    return ','.join(v) if isinstance(v, list) else v


def main():
    results = []

    def check(section, ok, what):
        results.append((section, bool(ok), what))

    parts = {p['ref']: p['variant'] for p in design()['parts']}
    groups = {r: g for g in catalog()['groups'] for r in g['references']}
    listed = {r for r in parts if not groups[r].get('no_part')}
    pin, members, comps = load_netlist(export_netlist())

    # 1. data and catalog agree; schematic Variant field and DNP attribute equal the data
    for ref, v in sorted(parts.items()):
        cat_dnp = bool(groups[ref].get('dnp'))
        if cat_dnp != (v == 'DNP'):
            check('data', False, f'{ref}: catalog dnp {cat_dnp}, Variant {vtext(v)}')
        c = comps.get(ref)
        if c is None:
            check('schematic', False, f'{ref} missing from the schematic')
            continue
        if c['variant'] != vtext(v) or c['dnp'] != (v == 'DNP'):
            check('schematic', False, f'{ref}: schematic Variant {c["variant"]!r} dnp {c["dnp"]}, data {vtext(v)!r}')
    n_bad = sum(1 for s, ok, _ in results if not ok)
    check('schematic', n_bad == 0, f'{len(parts)} parts: schematic Variant and DNP equal the data ({n_bad} differ)')

    # 2. per-slot BOMs
    boms = {}
    for slot, name in SLOT_FILES.items():
        path = A07 / 'bom' / name
        if not path.exists():
            check('BOM', False, f'{name} missing (run bom_variants_a07.py)')
            continue
        rows = read_csv(path)
        boms[slot] = {r['Reference']: r for r in rows}
        refs = [r['Reference'] for r in rows]
        dup = [r for r, k in Counter(refs).items() if k > 1]
        check('BOM', set(refs) == listed and not dup,
              f'{name}: {len(refs)} rows, every listed part once (missing {sorted(listed - set(refs))}, '
              f'extra {sorted(set(refs) - listed)}, duplicated {dup})')
        wrong = [r for r in rows if r['Reference'] in parts and
                 (r['Fit'] == 'FIT') != fitted(parts[r['Reference']], slot)]
        check('BOM', not wrong, f'{name}: FIT/DNP equals the Variant for every row ({len(wrong)} differ'
              + (f': {[w["Reference"] for w in wrong[:6]]}' if wrong else '') + ')')
        vwrong = [r['Reference'] for r in rows if r['Reference'] in parts and r['Variant'] != vtext(parts[r['Reference']])]
        check('BOM', not vwrong, f'{name}: Variant column equals the data ({len(vwrong)} differ)')
        for r in rows:
            g = groups.get(r['Reference'])
            if g and (r['MPN'] != g['mpn'] or r['Value'] != g['value']):
                check('BOM', False, f'{name}: {r["Reference"]} MPN/value {r["MPN"]}/{r["Value"]} vs catalog {g["mpn"]}/{g["value"]}')

    # 3. base-only parts: fitted on the base, on no expansion
    base_only = sorted(r for r, v in parts.items() if v == 'BASE' and r in listed)
    if len(boms) == 3:
        miss = [r for r in base_only if boms['SLOT1'][r]['Fit'] != 'FIT']
        check('base-only', not miss, f'base BOM fits all {len(base_only)} BASE parts (missing {miss})')
        for slot in ('SLOT2', 'SLOT3'):
            leak = [r for r in base_only if boms[slot][r]['Fit'] == 'FIT']
            check('base-only', not leak, f'{SLOT_FILES[slot]} fits none of the BASE parts (fitted {leak})')

    # 4. record section 10 "Fitted on" equals the data
    kinds = {'all': 'ALL', 'base': 'BASE', 'DNP': 'DNP'}
    for ref, kind in sorted(designator_table().items()):
        v = parts.get(ref)
        if kind == '—':
            check('record 10', v is None, f'{ref}: section 10 says removed; data {vtext(v) if v else "absent"}')
        elif kind in kinds:
            check('record 10', v == kinds[kind], f'{ref}: section 10 {kind}, data {vtext(v)}')
        elif kind == 'one per board':
            check('record 10', isinstance(v, list) and len(v) == 1, f'{ref}: section 10 one slot, data {vtext(v)}')
        elif kind == 'per slot table':
            check('record 10', isinstance(v, list), f'{ref}: section 10 per slot table, data {vtext(v)}')
        else:
            check('record 10', False, f'{ref}: unparsed section 10 entry {kind!r}')

    # 5. CS links and slot straps, traced through the netlist (section 2.2)
    def nets(ref):
        return {pin.get((ref, '1')), pin.get((ref, '2'))}

    links = [r for r in parts if 'ADS_CS_LOCAL_N' in nets(r)
             and nets(r) & {'ADS_CS1_N', 'ADS_CS2_N', 'ADS_CS3_N'}]
    straps = {g: [r for r in parts if f'{g}_SLOT' in nets(r) and 'DVDD_3V3' in nets(r)] for g in ('GPIO3', 'GPIO4')}
    pulldowns = {g: [r for r in parts if f'{g}_SLOT' in nets(r) and 'GND' in nets(r)] for g in ('GPIO3', 'GPIO4')}
    check('slots', len(links) == 3, f'CS links on ADS_CS_LOCAL_N: {sorted(links)}')
    for g in ('GPIO3', 'GPIO4'):
        check('slots', len(straps[g]) == 1 and len(pulldowns[g]) == 1 and parts[pulldowns[g][0]] == 'ALL',
              f'{g}: strap pull-up {straps[g]}, pull-down {pulldowns[g]} (fitted on all)')
    table = slot_table()
    for slot in SLOTS:
        fit_links = [r for r in links if fitted(parts[r], slot)]
        cs_net = f'ADS_CS{slot[-1]}_N'
        ok = len(fit_links) == 1 and cs_net in nets(fit_links[0]) and fit_links[0] == table[slot]['cs']
        check('slots', ok, f'{slot}: fitted CS links {fit_links}, expected {table[slot]["cs"]} to {cs_net}')
        for g in ('GPIO3', 'GPIO4'):
            bit = int(any(fitted(parts[r], slot) for r in straps[g]))
            want = table[slot][g.lower()]
            check('slots', bit == want, f'{slot}: {g} reads {bit}, section 2.2 {want}')
        if slot in boms:
            for r in links + straps['GPIO3'] + straps['GPIO4']:
                check('slots', (boms[slot][r]['Fit'] == 'FIT') == fitted(parts[r], slot),
                      f'{SLOT_FILES[slot]}: {r} {boms[slot][r]["Fit"]}')

    # 6. record DNP and FIT lists
    for ref in RECORD_DNP:
        states = [parts.get(ref) == 'DNP', comps.get(ref, {}).get('dnp') is True] + \
                 [boms[s][ref]['Fit'] == 'DNP' for s in boms]
        check('DNP list', all(states) and len(boms) == 3, f'{ref}: DNP in data, schematic and {len(boms)} BOMs: {all(states)}')
    for ref, slots in RECORD_FIT.items():
        ok = all(fitted(parts[ref], s) == (s in slots) for s in SLOTS) and not comps[ref]['dnp'] and \
            all((boms[s][ref]['Fit'] == 'FIT') == (s in slots) for s in boms)
        check('FIT list', ok, f'{ref}: fitted on {"+".join(slots)} in data, schematic and BOMs: {ok}')

    # 7. purchasing view equals the BOM sums
    path = A07 / 'bom' / PURCHASING
    if path.exists() and len(boms) == 3:
        rows = read_csv(path)
        want = Counter()
        for slot, rows_s in boms.items():
            for r in rows_s.values():
                if r['Fit'] == 'FIT':
                    want[(r['MPN'], slot)] += 1
        bad = []
        for r in rows:
            q = [int(r['Qty slot 1 (base)']), int(r['Qty slot 2']), int(r['Qty slot 3'])]
            if q != [want[(r['MPN'], s)] for s in SLOTS] or int(r['Qty 18 ch (slots 1-3)']) != sum(q) or \
                    int(r['Qty 12 ch (slots 1-2)']) != q[0] + q[1]:
                bad.append(r['MPN'])
        mpns = {r['MPN'] for r in rows}
        check('purchasing', not bad and mpns == {groups[r]['mpn'] for r in listed},
              f'{len(rows)} MPN rows equal the per-slot sums ({len(bad)} differ{": " + ", ".join(bad[:5]) if bad else ""})')
    else:
        check('purchasing', False, f'{PURCHASING} missing')

    # 8. placement files (from M3)
    if (A07 / 'kicad/neuronic_a07.kicad_pcb').exists():
        for slot, name in PLACEMENT.items():
            path = A07 / 'bom' / name
            if not path.exists():
                check('placement', False, f'{name} missing')
                continue
            refs = {r.get('Ref') or r.get('Reference') for r in read_csv(path)}
            want = {r for r in listed if fitted(parts[r], slot)}
            check('placement', refs == want, f'{name}: {len(refs)} parts, fitted {len(want)}; '
                  f'extra {sorted(refs - want)[:5]}, missing {sorted(want - refs)[:5]}')
        placement = 'placement checked'
        # 9. the board: Variant field and DNP attribute per footprint
        text = (A07 / 'kicad/neuronic_a07.kicad_pcb').read_text(encoding='utf-8')
        board = {}
        for m in re.finditer(r'\n\t\(footprint "[^"]+"(.*?)\n\t\)', text, re.S):
            body = m.group(1)
            ref = re.search(r'\(property "Reference" "([^"]+)"', body)
            var = re.search(r'\(property "Variant" "([^"]*)"', body)
            attr = re.search(r'\n\t\t\(attr([^)]*)\)', body)
            if ref and not ref.group(1).startswith('H'):
                board[ref.group(1)] = (var.group(1) if var else None, bool(attr and 'dnp' in attr.group(1).split()))
        check('board', set(board) == set(parts), f'board footprints {len(board)}, data parts {len(parts)}; '
              f'extra {sorted(set(board) - set(parts))[:5]}, missing {sorted(set(parts) - set(board))[:5]}')
        wrong = [r for r, (v, dnp) in board.items() if r in parts and (v != vtext(parts[r]) or dnp != (parts[r] == 'DNP'))]
        check('board', not wrong, f'Variant field and DNP attribute equal the data on {len(board) - len(wrong)}/{len(board)} '
              f'footprints{"; differ: " + ", ".join(wrong[:6]) if wrong else ""}; board DNP: '
              f'{sorted(r for r, (v, dnp) in board.items() if dnp)}')
    else:
        placement = 'placement files pending M3'

    failed = [r for r in results if not r[1]]
    counts = Counter(s for s, _, _ in results)
    passed = Counter(s for s, ok, _ in results if ok)
    detail = '; '.join(f'{s} {passed[s]}/{counts[s]}' for s in counts)
    deviation = f'prompt DNP list {",".join(PROMPT_DNP)}: D17 and C15 fitted per record (flagged for Kamen)'
    if failed:
        print(f'variants FAIL: {len(results) - len(failed)}/{len(results)} assertions ({detail})')
        for s, _, what in failed[:25]:
            print(f'  [{s}] {what}')
        return 1
    print(f'variants PASS: {len(results)}/{len(results)} assertions ({detail}); {placement}; {deviation}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
