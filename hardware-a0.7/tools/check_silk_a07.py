#!/usr/bin/env python3
"""A0.7 silkscreen checks on the saved board (prompt section 6 checks 5, 6 and 11).

Run with KiCad's Python:
    "C:/Program Files/KiCad/10.0/bin/python.exe" hardware-a0.7/tools/check_silk_a07.py

Check 5 (K-07, legends):
  - the required legends exist: GND, CLK, DRDY, AVDD, DVDD, PG, the slot table,
    "BASE = TOP OF STACK", "STACK ONLY WITH POWER OFF", "J17 MARKER BENCH ONLY";
  - the slot table rows equal architecture 2.2 (CS link and straps per slot);
  - every test point has its function legend on its own row (same y within 0.3 mm), nearer
    to it than to any other test point; the function follows from its net;
  - every DNP part has a silkscreen text "<ref> DNP";
  - every slot jumper (R80-R84, the slot table's parts) and every connector has a
    silkscreen text naming it: its reference, or a legend that starts with the designator;
  - every jack has its channel label (BIAS, CH6 ... CH1, REF from its contact net) as the
    nearest jack label, so the labels also prove the jack order.
Check 6 (K-08, R3-01, reference ambiguity): every silkscreen reference, and every legend that
  starts with a designator followed by words ("R98 DNP"), sits nearer its own part: distance from the text centre to the own
  pads' bounding box <= 0.6 x the distance to any other footprint's pads (A0.6's
  SILK_REF_ASSOC rule). References on F.Fab are listed as drawing-only.
Check 11 (L-05): every silkscreen stroke and text stroke >= 0.15 mm, text height >= 1.0 mm.

Writes hardware-a0.7/validation/silk-a07.json. Exit 1 on any FAIL.
"""
import json
import math
import re
import sys
from pathlib import Path

import pcbnew as k

sys.path.insert(0, str(Path(__file__).resolve().parent))
from a07_common import slot_table  # noqa: E402

A07 = Path(__file__).resolve().parents[1]
PCB = A07 / 'kicad/neuronic_a07.kicad_pcb'
OUT = A07 / 'validation/silk-a07.json'
ASSOC = 0.6
REQUIRED = ['GND', 'CLK', 'DRDY', 'AVDD', 'DVDD', 'PG', 'BASE = TOP OF STACK', 'STACK ONLY WITH POWER OFF',
            'J17 MARKER BENCH ONLY', 'SLOT', 'CS', 'STRAPS', 'SLOT [ ]1 [ ]2 [ ]3']
TP_LEGEND = {'GND': 'GND', 'ADS_CLK': 'CLK', 'ADS_DRDY_N': 'DRDY', 'AVDD_5V': 'AVDD', 'DVDD_3V3': 'DVDD',
             'PG_LOCAL': 'PG', 'STACK_PG': 'SPG', 'REF_BUF': 'REF BUF', 'HOST_RUN_OK': 'RUN OK',
             'ADC_CLK': 'ADC CLK'}
JUMPERS = ['R80', 'R81', 'R82', 'R83', 'R84']
DESIGNATOR = re.compile(r'^(R|C|D|U|J|TP|Y|F|SW)\d+(?=\s+\S)')


def mm(v):
    return k.ToMM(v)


def box(bb):
    return (mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()))


def box_dist(c, r):
    return math.hypot(max(r[0] - c[0], 0.0, c[0] - r[2]), max(r[1] - c[1], 0.0, c[1] - r[3]))


def pad_box(fp, layer):
    bbs = [box(p.GetBoundingBox()) for p in fp.Pads() if p.IsOnLayer(layer)]
    if not bbs:
        return None
    return (min(b[0] for b in bbs), min(b[1] for b in bbs), max(b[2] for b in bbs), max(b[3] for b in bbs))


def main():
    b = k.LoadBoard(str(PCB))
    fps = {fp.GetReference(): fp for fp in b.GetFootprints()}
    parts = {r: fp for r, fp in fps.items() if not r.startswith('H')}
    boxes_by_side = {}
    for silk, copper in ((k.F_SilkS, k.F_Cu), (k.B_SilkS, k.B_Cu)):
        boxes_by_side[silk] = {r: bounds for r, fp in fps.items() if (bounds := pad_box(fp, copper))}
    results = []

    def check(group, ok, detail):
        results.append({'group': group, 'ok': bool(ok), 'detail': detail})

    # all silkscreen texts: board texts and visible footprint references on the silkscreen
    texts = []   # (text, centre, owner ref or None, kind)
    for d in b.GetDrawings():
        if d.GetLayer() in (k.F_SilkS, k.B_SilkS) and isinstance(d, k.PCB_TEXT):
            p = d.GetPosition()
            texts.append((d.GetText(), (mm(p.x), mm(p.y)), None, 'legend', d))
    drawing_only = []
    for r, fp in parts.items():
        t = fp.Reference()
        silk = k.B_SilkS if fp.GetLayer() == k.B_Cu else k.F_SilkS
        if t.GetLayer() == silk and t.IsVisible():
            p = t.GetPosition()
            texts.append((r, (mm(p.x), mm(p.y)), r, 'reference', t))
        else:
            drawing_only.append(r)
        for g in fp.GraphicalItems():
            if isinstance(g, k.PCB_TEXT) and g.GetLayer() == silk and g.GetText() == '${REFERENCE}':
                p = g.GetPosition()
                texts.append((r, (mm(p.x), mm(p.y)), r, 'reference', g))
                if r in drawing_only:
                    drawing_only.remove(r)

    # ---- check 11: strokes and heights
    thin = []
    for d in b.GetDrawings():
        if d.GetLayer() in (k.F_SilkS, k.B_SilkS):
            w = mm(d.GetTextThickness()) if isinstance(d, k.PCB_TEXT) else mm(d.GetWidth())
            if w < 0.15 - 1e-6:
                thin.append(f'board {d.GetClass()} {w:.3f}')
    for r, fp in fps.items():
        for g in list(fp.GraphicalItems()) + [fp.Reference(), fp.Value()]:
            if g.GetLayer() not in (k.F_SilkS, k.B_SilkS):
                continue
            if isinstance(g, (k.PCB_TEXT, k.PCB_FIELD)):
                if not g.IsVisible():
                    continue
                w = mm(g.GetTextThickness())
            else:
                w = mm(g.GetWidth())
                if w <= 0 and getattr(g, 'IsSolidFill', lambda: False)():
                    continue   # filled polygon: no stroke
            if w < 0.15 - 1e-6:
                thin.append(f'{r} {g.GetClass()} {w:.3f}')
    low = [f'{t[0]} {mm(t[4].GetTextHeight()):.2f}' for t in texts if mm(t[4].GetTextHeight()) < 1.0 - 1e-6]
    check('11 strokes', not thin, f'{len(thin)} silkscreen strokes under 0.15 mm{": " + ", ".join(thin[:6]) if thin else ""}')
    check('11 text height', not low, f'{len(low)} silkscreen texts under 1.0 mm{": " + ", ".join(low[:6]) if low else ""}')

    # ---- check 5: legends
    legends = [t for t in texts if t[3] == 'legend']
    have = {t[0] for t in legends}
    missing = [s for s in REQUIRED if s not in have]
    check('5 required', not missing, f'{len(REQUIRED) - len(missing)}/{len(REQUIRED)} required legends'
          f'{" (missing " + ", ".join(missing) + ")" if missing else ""}')
    for slot, row in slot_table().items():
        n = slot[-1]
        first = [t for t in legends if t[0] == (f'{n} BASE' if n == '1' else n)]
        cells = sorted((t for t in legends for f in first
                        if abs(t[1][1] - f[1][1]) < 0.3 and 0 < t[1][0] - f[1][0] < 20),
                       key=lambda t: t[1][0])
        straps = '+'.join(r for r, bit in (('R83', row['gpio3']), ('R84', row['gpio4'])) if bit)
        got = [t[0] for t in cells]
        check('5 slot table', len(first) == 1 and got == [row['cs'], straps],
              f'slot {n}: silkscreen row {[f[0] for f in first] + got}, architecture 2.2 gives CS {row["cs"]}, straps {straps}')
    tps = {r: fp for r, fp in parts.items() if r.startswith('TP')}
    for r, fp in sorted(tps.items()):
        net = fp.Pads()[0].GetNetname()
        want = TP_LEGEND.get(net)
        c = (mm(fp.GetPosition().x), mm(fp.GetPosition().y))
        silk = k.B_SilkS if fp.GetLayer() == k.B_Cu else k.F_SilkS
        row = [t for t in legends if t[0] == want and t[4].GetLayer() == silk and abs(t[1][1] - c[1]) <= 0.3]
        ok = False
        if row:
            t = min(row, key=lambda t: math.dist(t[1], c))
            same_side = [q for q, other in tps.items() if other.GetLayer() == fp.GetLayer()]
            nearest_tp = min(same_side,
                             key=lambda q: math.dist(t[1], (mm(tps[q].GetPosition().x), mm(tps[q].GetPosition().y))))
            ok = nearest_tp == r
        check('5 test points', ok, f'{r} ({net}): legend "{want}" {"on its row and nearest" if ok else "missing or not nearest"}')
    dnp_refs = {r for r, fp in parts.items() if fp.GetAttributes() & k.FP_DNP}
    for r in sorted(dnp_refs):
        ok = any(t[0] == f'{r} DNP' for t in legends)
        check('5 DNP', ok, f'{r}: legend "{r} DNP" {"present" if ok else "missing"}')
    stale_dnp = [t[0] for t in legends if re.fullmatch(r'[A-Z]+\d+ DNP', t[0]) and t[0].split()[0] not in dnp_refs]
    check('5 DNP', not stale_dnp, f'no stale "REF DNP" legends on fitted parts (found: {stale_dnp or "none"})')
    for r in JUMPERS + sorted(q for q in parts if q.startswith('J') and int(re.sub(r'\D', '', q)) > 10):
        ok = any(t[2] == r for t in texts) or any(re.match(rf'^{r}\b', t[0]) for t in legends)
        check('5 jumpers and connectors', ok, f'{r}: {"named on the silkscreen" if ok else "no silkscreen text names it"}')
    jack_labels = [t for t in legends if re.fullmatch(r'BIAS|REF|CH[1-6]', t[0])]
    for r, fp in sorted(parts.items()):
        if fp.GetFPID().GetLibItemName().wx_str().startswith('P1_36619'):
            net = [p.GetNetname() for p in fp.Pads() if p.GetNumber() == '1'][0]
            want = {'CONTACT_BIAS': 'BIAS', 'CONTACT_REF': 'REF'}.get(net, 'CH' + net.split('_')[-1])
            sig = [p for p in fp.Pads() if p.GetNumber() == '1'][0].GetPosition()
            c = (mm(sig.x), mm(sig.y))
            t = min(jack_labels, key=lambda t: math.dist(t[1], c)) if jack_labels else None
            ok = t is not None and t[0] == want
            check('5 jack labels', ok, f'{r} ({net}): nearest label "{t[0] if t else None}", expected "{want}"')

    # ---- check 6: association of references and designator legends
    assoc = []
    for t in texts:
        boxes = boxes_by_side[t[4].GetLayer()]
        owner = t[2]
        if owner is None:
            m = DESIGNATOR.match(t[0])
            if not m or m.group(0) not in boxes:
                continue
            owner = m.group(0)
        if owner not in boxes:
            check('6 association', False, f'"{t[0]}" names a part with no pads on this side')
            continue
        own = box_dist(t[1], boxes[owner])
        other, oref = min((box_dist(t[1], bx), r) for r, bx in boxes.items() if r != owner and not r.startswith('H'))
        ratio = own / max(other, 1e-3)
        assoc.append({'text': t[0], 'owner': owner, 'own_mm': round(own, 2), 'nearest_other': oref,
                      'other_mm': round(other, 2), 'ratio': round(ratio, 3)})
        check('6 association', ratio <= ASSOC, f'"{t[0]}" -> {owner}: own {own:.2f} mm, nearest other {oref} '
              f'{other:.2f} mm, ratio {ratio:.2f} (limit {ASSOC})')

    failed = [r for r in results if not r['ok']]
    groups = {}
    for r in results:
        g = groups.setdefault(r['group'], [0, 0])
        g[0] += r['ok']; g[1] += 1
    OUT.write_text(json.dumps({'tool': 'hardware-a0.7/tools/check_silk_a07.py', 'board': PCB.name,
                               'association_limit': ASSOC, 'drawing_only_references': sorted(drawing_only),
                               'association': assoc, 'results': results}, indent=1) + '\n',
                   encoding='utf-8', newline='\n')
    for r in failed:
        print('  FAIL', r['group'], '|', r['detail'])
    summary = '; '.join(f'{g} {a}/{n}' for g, (a, n) in groups.items())
    print(f'silk {"FAIL" if failed else "PASS"}: {len(results) - len(failed)}/{len(results)} assertions ({summary}); '
          f'{len(drawing_only)} references drawing-only')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
