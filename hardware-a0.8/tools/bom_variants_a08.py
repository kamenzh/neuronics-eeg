#!/usr/bin/env python3
"""A0.8 assembly variants: three per-slot BOMs and one purchasing view (prompt M2 step 2).

Source: hardware-a0.8/design-a08.json (Variant per reference) and parts-a08.json (value,
footprint, MPN, manufacturer). Every board has the same copper; the Variant field says what is
fitted on which slot (SLOT1 = base, top of the stack). Test points (no_part) are not listed.

Writes hardware-a0.8/bom/:
  bom-a08-slot1-base.csv, bom-a08-slot2.csv, bom-a08-standalone.csv   one row per reference, FIT/DNP
  bom-a08-purchasing.csv                                          one row per MPN, quantities per
                                                                   slot and per stack size
From milestone M3, once the board exists, also
  pos-a08-slot1.csv, pos-a08-slot2.csv, pos-a08-solo.csv      placement per slot: KiCad's two-sided
                                                                   position export (mm), filtered
                                                                   to that slot's fitted references

Usage:  python hardware-a0.8/tools/bom_variants_a08.py           write the files
        python hardware-a0.8/tools/bom_variants_a08.py --check   compare with the saved files
                                                                   and write nothing
"""
import argparse
import csv
import io
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from a08_common import A08, KICAD_CLI, SLOTS, catalog, design, fitted, mpn_for, slots_by_mpn  # noqa: E402

BOM = A08 / 'bom'
SLOT_FILES = {'SLOT1': 'bom-a08-slot1-base.csv', 'SLOT2': 'bom-a08-slot2.csv', 'SOLO': 'bom-a08-standalone.csv'}
PURCHASING = 'bom-a08-purchasing.csv'
PLACEMENT = {s: f'pos-a08-{s.lower()}.csv' for s in SLOTS}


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
    seen_design = set()
    out = []
    for p in design()['parts']:
        ref = p['ref']
        if ref in seen_design:
            raise SystemExit(f'FAIL: duplicate reference {ref} in design-a08.json')
        seen_design.add(ref)
        g = groups.get(ref)
        if g is None:
            raise SystemExit(f'FAIL: {ref} has no catalog group')
        if g.get('no_part'):
            continue
        out.append((ref, g, p['variant']))
    orphans = sorted(set(groups) - seen_design)
    if orphans:
        raise SystemExit(f'FAIL: orphan references in parts-a08.json not in design-a08.json: {orphans[:10]}')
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
            t.append([ref, g['value'], g['footprint'].split(':')[-1], mpn_for(g, slot), g['manufacturer'],
                      variant_text(v), 'FIT' if fitted(v, slot) else 'DNP'])
        files[name] = render(t)
    by_mpn = {}
    for ref, g, v in parts:
        for mpn, slots in slots_by_mpn(g).items():
            e = by_mpn.setdefault(mpn, dict(g=g, refs=[], q={s: 0 for s in SLOTS}, dnp=[]))
            if e['g'].get('dnp') and not g.get('dnp'):
                e['g'] = g                   # describe the row by a fitted group (value text)
            e['refs'].append(ref)
            for s in slots:
                e['q'][s] += fitted(v, s)
            if v == 'DNP':
                e['dnp'].append(ref)
    t = [['MPN', 'Manufacturer', 'Value', 'Footprint', 'Qty slot 1 (base)', 'Qty slot 2', 'Qty 6 ch standalone',
          'Qty 12 ch (slots 1-2)', 'References', 'Not fitted',
          'Substitute']]
    for mpn, e in sorted(by_mpn.items(), key=lambda kv: natural(kv[1]['refs'][0])):
        q1, q2, q3 = (e['q'][s] for s in SLOTS)
        t.append([mpn, e['g']['manufacturer'], e['g']['value'], e['g']['footprint'].split(':')[-1],
                  q1, q2, q3, q1 + q2, ' '.join(e['refs']), ' '.join(e['dnp']),
                  e['g'].get('substitute', '')])
    files[PURCHASING] = render(t)
    board = A08 / 'kicad/neuronic_a08.kicad_pcb'
    if board.exists():
        files.update(placement(board, parts))
    return files


def placement(board, parts):
    """Per-slot placement files: KiCad's two-sided position export, rows of fitted parts only."""
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / 'pos.csv'
        subprocess.run([KICAD_CLI, 'pcb', 'export', 'pos', '--format', 'csv', '--units', 'mm', '--side', 'both',
                        '-o', str(out), str(board)], check=True, capture_output=True)
        table = list(csv.reader(out.read_text(encoding='utf-8').splitlines()))
    if not table:
        raise SystemExit('FAIL: kicad-cli pcb export pos produced an empty file')
    head, body = table[0], table[1:]
    variant = {ref: v for ref, g, v in parts}
    files = {}
    for slot, name in PLACEMENT.items():
        want_refs = {ref for ref, v in variant.items() if fitted(v, slot)}
        keep = [r for r in body if r and r[0] in want_refs]
        got_refs = {r[0] for r in keep}
        if got_refs != want_refs or len(keep) != len(want_refs):
            missing = sorted(want_refs - got_refs)
            raise SystemExit(f'FAIL: placement export for {slot} incomplete '
                             f'({len(keep)} rows vs {len(want_refs)} fitted BOM parts; missing {missing[:10]})')
        files[name] = render([head] + sorted(keep, key=lambda r: natural(r[0])))
    return files


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--check', action='store_true', help='compare with the saved files; write nothing')
    ap.add_argument('--allow-no-pcb', action='store_true',
                    help='pre-layout only: allow --check without the routed PCB (placement files then unchecked)')
    a = ap.parse_args()
    if a.check and not (A08 / 'kicad/neuronic_a08.kicad_pcb').exists() and not a.allow_no_pcb:
        print('bom-variants FAIL: routed PCB missing, placement files cannot be checked (GB-005; use --allow-no-pcb only before layout)')
        return 1
    files = build()
    board = A08 / 'kicad/neuronic_a08.kicad_pcb'
    note = ('placement files: ' + ', '.join(PLACEMENT.values())) if board.exists() else \
        'placement files: pending M3 (no board yet)'
    if a.check:
        stale = [name for name, text in files.items()
                 if not (BOM / name).exists() or (BOM / name).read_text(encoding='utf-8') != text]
        n = len(files)
        if stale:
            print(f'bom-variants FAIL: {len(stale)} of {n} BOM and placement files stale or missing: {", ".join(stale)}; {note}')
            return 1
        print(f'bom-variants PASS: {n}/{n} BOM and placement files equal a fresh build from the data and board; {note}')
        return 0
    BOM.mkdir(exist_ok=True)
    for name, text in files.items():
        (BOM / name).write_text(text, encoding='utf-8', newline='\n')
    print(f'bom-variants: wrote {len(files)} files to {BOM}; {note}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
