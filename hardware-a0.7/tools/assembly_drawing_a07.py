#!/usr/bin/env python3
"""A0.7 hand-assembly drawing, one set of pages per slot (prompt section 6 check 10; M3 draft).

Copied from hardware-a0.6/tools/assembly_drawing_a06.py (reviews L-04, R-03, R2-01) with
A0.7 paths. Every board has the same copper, so each slot gets its own pages: a whole-board
page and four quadrant details. Black on white: the outline, every top-side footprint's
F.Fab body and pads, its reference at the body centre, a filled pin-1 mark on polarised and
multi-pin parts, and a red cross plus "NOT FITTED" over every part this slot leaves empty
(its Variant field, design-a07.json semantics: ALL, BASE, DNP or a slot list).

Check 10 (draft): every whole-board page must carry every reference whole, so every jack
and connector is labelled; the tool exits 1 otherwise. Scale is printed on every page.

    python hardware-a0.7/tools/assembly_drawing_a07.py [OUT.pdf] [--png DIR]

It dumps the board with KiCad's Python (the board is loaded, never saved), then plots with
matplotlib. Default output: hardware-a0.7/validation/assembly-a07-draft.pdf.
"""
import contextlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

A07 = Path(__file__).resolve().parents[1]
PCB = A07 / 'kicad' / 'neuronic_a07.kicad_pcb'
KICAD_PY = 'C:/Program Files/KiCad/10.0/bin/python.exe'
OUT = A07 / 'validation' / 'assembly-a07-draft.pdf'
SLOTS = {'SLOT1': 'slot 1 (base, top of stack)', 'SLOT2': 'slot 2 (expansion)', 'SLOT3': 'slot 3 (expansion)'}

# (title, x0, y0, x1, y1) in board millimetres; the first page of each slot is the whole board.
PAGES = [
    ('Whole board, top side', 48.0, 49.0, 145.0, 151.0),   # jack bodies reach x = 48.97 mm
    ('Detail A: jacks CH6-BIAS side, marker', 48.0, 49.0, 98.0, 101.0),
    ('Detail B: power entry, U1 top, J11 host interface', 95.0, 49.0, 145.0, 101.0),
    ('Detail C: jacks CH1-REF side, REF buffer, J19', 48.0, 99.0, 98.0, 151.0),
    ('Detail D: U1 bottom, supervisors, clock, J18', 95.0, 99.0, 145.0, 151.0),
]
POLARISED = ('U', 'D', 'Y', 'J', 'Q')
POLARISED_REFS = {'C24'}


def fitted(variant, slot):
    if variant == 'ALL':
        return True
    if variant == 'BASE':
        return slot == 'SLOT1'
    if variant == 'DNP':
        return False
    slots = variant.split(',')
    if slots and all(s in SLOTS for s in slots):
        return slot in slots
    raise SystemExit(f'unknown Variant {variant!r}')


DUMP = r'''
import json, sys
import pcbnew as k
mm = k.ToMM
b = k.LoadBoard(sys.argv[1])
fab = b.GetLayerID('F.Fab')
d = {'edges': [], 'parts': []}
for s in b.GetDrawings():
    if s.GetLayer() == k.Edge_Cuts and isinstance(s, k.PCB_SHAPE):
        d['edges'].append([[mm(s.GetStart().x), mm(s.GetStart().y)], [mm(s.GetEnd().x), mm(s.GetEnd().y)]])
for fp in b.GetFootprints():
    if fp.IsFlipped():
        continue
    attrs = fp.GetAttributes()
    if attrs & k.FP_BOARD_ONLY:
        continue
    f = fp.GetField('Variant')
    part = {'ref': fp.GetReference(), 'value': fp.GetValue(), 'dnp': bool(attrs & k.FP_DNP),
            'variant': f.GetText() if f else '', 'fab': [], 'pads': []}
    for g in fp.GraphicalItems():
        if g.GetLayer() != fab or not isinstance(g, k.PCB_SHAPE):
            continue
        if g.GetShape() == k.SHAPE_T_SEGMENT:
            part['fab'].append([[mm(g.GetStart().x), mm(g.GetStart().y)], [mm(g.GetEnd().x), mm(g.GetEnd().y)]])
            continue
        ps = k.SHAPE_POLY_SET()
        g.TransformShapeToPolygon(ps, fab, 0, k.FromMM(0.01), k.ERROR_INSIDE)
        for i in range(ps.OutlineCount()):
            ol = ps.Outline(i)
            pts = [[mm(ol.CPoint(j).x), mm(ol.CPoint(j).y)] for j in range(ol.PointCount())]
            part['fab'].append(pts + pts[:1])
    for p in fp.Pads():
        if not p.IsOnLayer(k.F_Cu):
            continue
        ps = k.SHAPE_POLY_SET()
        p.TransformShapeToPolygon(ps, k.F_Cu, 0, k.FromMM(0.01), k.ERROR_INSIDE)
        for i in range(ps.OutlineCount()):
            ol = ps.Outline(i)
            part['pads'].append([p.GetNumber(), [[mm(ol.CPoint(j).x), mm(ol.CPoint(j).y)] for j in range(ol.PointCount())]])
    bb = fp.GetBoundingBox(False)
    part['bbox'] = [mm(bb.GetX()), mm(bb.GetY()), mm(bb.GetRight()), mm(bb.GetBottom())]
    d['parts'].append(part)
open(sys.argv[2], 'w', encoding='utf-8').write(json.dumps(d))
'''


def dump():
    tmp = Path(tempfile.mkdtemp(prefix='a07asm-'))
    script, out = tmp / 'dump.py', tmp / 'board.json'
    script.write_text(DUMP, encoding='utf-8')
    p = subprocess.run([KICAD_PY, str(script), str(PCB), str(out)], capture_output=True, text=True)
    if p.returncode:
        raise SystemExit(f'board dump failed: {p.stderr.strip()[-400:]}')
    return json.loads(out.read_text(encoding='utf-8'))


def plot(d, out, png_dir=None, final=False):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    from matplotlib.patches import Circle, Polygon
    label = 'M5 release candidate' if final else 'M3 draft'
    meta = {'Title': f'Neuronic A0.7 assembly drawing ({label}), top side, per slot',
            'Creator': 'assembly_drawing_a07.py', 'Producer': None, 'CreationDate': None, 'ModDate': None}
    problems, n = [], 0
    min_pt, min_whole_scale, min_detail_scale = 999.0, 999.0, 999.0
    slot_table = 'Slot straps: S1(BASE)=R80,R83,R84(DNP:R81,R82) | S2=R81,R84(DNP:R80,R82,R83) | S3=R82,R83(DNP:R80,R81,R84)'
    jig_note = 'SOLDER J18/J19 LAST WITH THE JIG (stack only with power off; BASE = top of stack).'
    with PdfPages(out, metadata=meta) as pdf:
        for slot, slot_name in SLOTS.items():
            empty = sorted(p['ref'] for p in d['parts'] if not fitted(p['variant'], slot))
            for page, (title, x0, y0, x1, y1) in enumerate(PAGES, 1):
                n += 1
                labelled = set()
                w, h = x1 - x0, y1 - y0
                fig = plt.figure(figsize=(8.27, 11.69))  # A4 portrait
                ax = fig.add_axes((0.04, 0.085, 0.92, 0.84))
                ax.set_xlim(x0, x1); ax.set_ylim(y1, y0); ax.set_aspect('equal'); ax.axis('off')
                k = min(0.92 * 210 / w, 0.84 * 297 / h)    # paper mm per board mm
                if page == 1:
                    min_whole_scale = min(min_whole_scale, k)
                else:
                    min_detail_scale = min(min_detail_scale, k)
                for a, c in d['edges']:
                    ax.plot([a[0], c[0]], [a[1], c[1]], color='black', lw=1.2)
                ax.apply_aspect()
                renderer = fig.canvas.get_renderer()
                frame = ax.get_window_extent(renderer)

                def keep_inside(t):
                    e = t.get_window_extent(renderer)
                    if e.x0 < frame.x0 or e.x1 > frame.x1 or e.y0 < frame.y0 or e.y1 > frame.y1:
                        t.remove()
                        return False
                    return True
                for p in d['parts']:
                    bx0, by0, bx1, by1 = p['bbox']
                    if bx1 < x0 or bx0 > x1 or by1 < y0 or by0 > y1:
                        continue
                    whole = bx0 >= x0 and bx1 <= x1 and by0 >= y0 and by1 <= y1
                    fade = 1.0 if whole else 0.35
                    for num, pts in p['pads']:
                        ax.add_patch(Polygon(pts, closed=True, fc='#d9d9d9', ec='#555555', lw=0.3, zorder=1, alpha=fade))
                    for pts in p['fab']:
                        ax.plot([q[0] for q in pts], [q[1] for q in pts], color='black', lw=0.6, zorder=2, alpha=fade)
                    ref, off = p['ref'], not fitted(p['variant'], slot)
                    if off:
                        ax.plot([bx0, bx1], [by0, by1], color='#d00000', lw=1.2, zorder=4)
                        ax.plot([bx0, bx1], [by1, by0], color='#d00000', lw=1.2, zorder=4)
                    if not whole:
                        continue
                    if ref.startswith(POLARISED) or ref in POLARISED_REFS:
                        one = [pts for num, pts in p['pads'] if num == '1']
                        if one:
                            cx = sum(q[0] for q in one[0]) / len(one[0]); cy = sum(q[1] for q in one[0]) / len(one[0])
                            r = 0.22 if ref.startswith(('U', 'J')) else 0.3
                            ax.add_patch(Circle((cx, cy), r, fc='black', ec='white', lw=0.3, zorder=7))
                    side = max(0.6, min(bx1 - bx0, by1 - by0))
                    size_mm = min(side * 0.55 * k, 4.0 if ref.startswith(('U', 'J', 'Y')) else 2.6)
                    if len(ref) > 3:
                        size_mm *= 0.85
                    pt = max(size_mm / 0.3528, 3.0)
                    if keep_inside(ax.text((bx0 + bx1) / 2, (by0 + by1) / 2, ref, ha='center', va='center', fontsize=pt,
                                           color='black', fontweight='bold', zorder=5,
                                           rotation=90 if (by1 - by0) > 1.6 * (bx1 - bx0) else 0,
                                           bbox=dict(boxstyle='square,pad=0.05', fc='white', ec='none',
                                                     alpha=1.0 if off else 0.75))):
                        labelled.add(ref)
                        min_pt = min(min_pt, pt)
                    if off:
                        for x, ha in ((bx1, 'left'), (bx0, 'right')):
                            if keep_inside(ax.text(x, by0, ' NOT FITTED ', color='#d00000', fontsize=max(pt * 0.6, 3.0),
                                                   fontweight='bold', ha=ha, va='bottom', zorder=6)):
                                break
                fig.text(0.04, 0.965, f'Neuronic A0.7  |  {slot_name}  |  {title}', fontsize=12, fontweight='bold')
                fig.text(0.04, 0.945, f'Top side, viewed from above. Board mm x {x0:g}-{x1:g}, y {y0:g}-{y1:g}; '
                                      f'scale about {k:.1f}:1 on A4. {"Routed board (M5)." if final else "M3 DRAFT."}', fontsize=8)
                fig.text(0.04, 0.056, jig_note + '  |  V-08 STOP: qualify ESQ hand-solder coupon on a spare bare board before first assembly.', fontsize=7.5, fontweight='bold')
                fig.text(0.04, 0.041, slot_table, fontsize=7.5)
                fig.text(0.04, 0.026, f'Black dot = pin 1. Red cross = not fitted on {slot_name}: {len(empty)} parts. '
                                      'Tick each ref on the FIT/DNP sheet (architecture 3.5).', fontsize=7.5)
                fig.text(0.04, 0.012, 'Bench prototype. No body connection. Generated from the saved board by '
                                      'hardware-a0.7/tools/assembly_drawing_a07.py.', fontsize=7)
                pdf.savefig(fig)
                if png_dir:
                    fig.savefig(str(Path(png_dir) / f'asm-{slot.lower()}-{page}.png'), dpi=110)
                plt.close(fig)
                if page == 1:
                    missing = sorted({p['ref'] for p in d['parts']} - labelled)
                    if missing:
                        problems.append(f'{slot} board page lacks {missing[:8]}')
    # MR-02 readability bounds: printed text >= 3.0 pt (~1.06 mm), whole-board scale >= 1.8:1, details >= 3.5:1.
    if min_pt < 3.0 - 1e-6:
        problems.append(f'minimum reference text {min_pt:.2f} pt < 3.0 pt (MR-02)')
    if min_whole_scale < 1.8:
        problems.append(f'whole-board scale {min_whole_scale:.2f}:1 < 1.8:1 (MR-02)')
    if min_detail_scale < 3.5:
        problems.append(f'detail scale {min_detail_scale:.2f}:1 < 3.5:1 (MR-02)')
    return n, problems, {'min_pt': round(min_pt, 2), 'whole_scale': round(min_whole_scale, 2),
                         'detail_scale': round(min_detail_scale, 2)}


def main():
    args = sys.argv[1:]
    png_dir = None
    final = False
    if '--final' in args:
        final = True
        args.remove('--final')
    if '--png' in args:
        i = args.index('--png')
        png_dir = args[i + 1]
        del args[i:i + 2]
    out = Path(args[0]) if args else OUT
    d = dump()
    pages, problems, stats = plot(d, out, png_dir, final=final)
    for p in problems:
        print('  FAIL', p)
    jc = sorted(p['ref'] for p in d['parts'] if p['ref'].startswith('J'))
    print(f'assembly drawing {"FAIL" if problems else "PASS"}: {pages} A4 pages ({len(SLOTS)} slots x {len(PAGES)}), '
          f'{len(d["parts"])} parts, scale {stats["whole_scale"]}:1 whole / {stats["detail_scale"]}:1 detail, '
          f'min text {stats["min_pt"]} pt; every whole-board page labels every reference, including {len(jc)} jacks '
          f'and connectors; written {out.name}')
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
