#!/usr/bin/env python3
"""A0.7 assembly variants: three per-slot BOMs and one purchasing view (prompt M2 step 2).

Source: hardware-a0.7/design-a07.json (Variant per reference) and parts-a07.json (value,
footprint, MPN, manufacturer). Every board has the same copper; the Variant field says what is
fitted on which slot (SLOT1 = base, top of the stack). Test points (no_part) are not listed.

Writes hardware-a0.7/bom/:
  bom-a07-slot1-base.csv, bom-a07-slot2.csv, bom-a07-slot3.csv   one row per reference, FIT/DNP
  bom-a07-purchasing.csv                                          one row per MPN, quantities per
                                                                   slot and per stack size
Placement files (pick-and-place per slot) come from the board, which exists from milestone M3.

Usage:  python hardware-a0.7/tools/bom_variants_a07.py           write the files
        python hardware-a0.7/tools/bom_variants_a07.py --check   compare with the saved files
                                                                   and write nothing
"""
import argparse
import csv
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from a07_common import A07, SLOTS, catalog, design, fitted  # noqa: E402

BOM = A07 / 'bom'
SLOT_FILES = {'SLOT1': 'bom-a07-slot1-base.csv', 'SLOT2': 'bom-a07-slot2.csv', 'SLOT3': 'bom-a07-slot3.csv'}
PURCHASING = 'bom-a07-purchasing.csv'
PLACEMENT = {s: f'pos-a07-{s.lower()}.csv' for s in SLOTS}


def natural(ref):
    head = ref.rstrip('0123456789')
    return head, int(ref[len(head):] or 0)


def variant_text(v):
    return ','.join(v) if isinstance(v, list) else v


def rows():
    """[(ref, group, variant)] for every listed part, natural order."""
    groups = {}
    for g in catalog()['groups']:
        for ref in g['references']:
            if ref in groups:
                raise SystemExit(f'FAIL: {ref} in two catalog groups')
            groups[ref] = g
    out = []
    for p in design()['parts']:
        g = groups.get(p['ref'])
        if g is None:
            raise SystemExit(f'FAIL: {p["ref"]} has no catalog group')
        if g.get('no_part'):
            continue
        out.append((p['ref'], g, p['variant']))
    return sorted(out, key=lambda r: natural(r[0]))


def render(table):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator='\n')
    w.writerows(table)
    return buf.getvalue()


def build():
    parts = rows()
    files = {}
    for slot, name in SLOT_FILES.items():
        t = [['Reference', 'Value', 'Footprint', 'MPN', 'Manufacturer', 'Variant', 'Fit']]
        for ref, g, v in parts:
            t.append([ref, g['value'], g['footprint'].split(':')[-1], g['mpn'], g['manufacturer'],
                      variant_text(v), 'FIT' if fitted(v, slot) else 'DNP'])
        files[name] = render(t)
    by_mpn = {}
    for ref, g, v in parts:
        e = by_mpn.setdefault(g['mpn'], dict(g=g, refs=[], q={s: 0 for s in SLOTS}, dnp=[]))
        if e['g'].get('dnp') and not g.get('dnp'):
            e['g'] = g                       # describe the row by a fitted group (value text)
        e['refs'].append(ref)
        for s in SLOTS:
            e['q'][s] += fitted(v, s)
        if v == 'DNP':
            e['dnp'].append(ref)
    t = [['MPN', 'Manufacturer', 'Value', 'Footprint', 'Qty slot 1 (base)', 'Qty slot 2', 'Qty slot 3',
          'Qty 6 ch (slot 1)', 'Qty 12 ch (slots 1-2)', 'Qty 18 ch (slots 1-3)', 'References', 'Not fitted',
          'Substitute']]
    for mpn, e in sorted(by_mpn.items(), key=lambda kv: natural(kv[1]['refs'][0])):
        q1, q2, q3 = (e['q'][s] for s in SLOTS)
        t.append([mpn, e['g']['manufacturer'], e['g']['value'], e['g']['footprint'].split(':')[-1],
                  q1, q2, q3, q1, q1 + q2, q1 + q2 + q3, ' '.join(e['refs']), ' '.join(e['dnp']),
                  e['g'].get('substitute', '')])
    files[PURCHASING] = render(t)
    return files


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--check', action='store_true', help='compare with the saved files; write nothing')
    a = ap.parse_args()
    files = build()
    board = A07 / 'kicad/neuronic_a07.kicad_pcb'
    placement = 'placement files: pending M3 (no board yet)' if not board.exists() else \
        'placement files: ' + ', '.join(PLACEMENT.values())
    if a.check:
        stale = []
        for name, text in files.items():
            path = BOM / name
            if not path.exists() or path.read_text(encoding='utf-8') != text:
                stale.append(name)
        if board.exists():
            stale += [n for n in PLACEMENT.values() if not (BOM / n).exists()]
        n = len(files)
        if stale:
            print(f'bom-variants FAIL: {len(stale)} of {n} BOM files stale or missing: {", ".join(stale)}; {placement}')
            return 1
        print(f'bom-variants PASS: {n}/{n} BOM files equal a fresh build from the data; {placement}')
        return 0
    BOM.mkdir(exist_ok=True)
    for name, text in files.items():
        (BOM / name).write_text(text, encoding='utf-8', newline='\n')
    print(f'bom-variants: wrote {len(files)} files to {BOM}; {placement}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
