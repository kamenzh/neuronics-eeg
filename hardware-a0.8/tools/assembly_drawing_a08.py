#!/usr/bin/env python3
"""A0.8 hand-assembly drawing, one set of pages per slot (prompt section 6 check 10; M3 draft).

Copied from hardware-a0.6/tools/assembly_drawing_a06.py (reviews L-04, R-03, R2-01) with
A0.8 paths. Every board has the same copper, so each slot gets its own pages: a whole-board
page and four quadrant details on top, plus whole-board and detail views on the bottom.
Black on white: the outline, each footprint's fabrication body and pads, its reference at the body centre, a filled pin-1 mark on polarised and
multi-pin parts, and a red cross plus "NOT FITTED" over every part this slot leaves empty
(its Variant field, design-a08.json semantics: ALL, BASE, DNP or a slot list).

Check 10 (draft): every whole-board page must carry every reference whole, so every jack
and connector is labelled; the tool exits 1 otherwise. Scale is printed on every page.

    python hardware-a0.8/tools/assembly_drawing_a08.py [OUT.pdf] [--png DIR]

It dumps the board with KiCad's Python (the board is loaded, never saved), then plots with
matplotlib. Default output: hardware-a0.8/validation/assembly-a08-draft.pdf.
"""
import contextlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from a08_common import assembly_links, fitted

A08 = Path(__file__).resolve().parents[1]
PCB = A08 / 'kicad' / 'neuronic_a08.kicad_pcb'
KICAD_PY = 'C:/Program Files/KiCad/10.0/bin/python.exe'
OUT = A08 / 'validation' / 'assembly-a08-draft.pdf'
SLOTS = {'SLOT1': 'slot 1 (base, top of stack)', 'SLOT2': 'slot 2 (expansion, below)', 'SOLO': 'base used alone'}

# (title, x0, y0, x1, y1) in board millimetres; the first page of each slot is the whole board.
TOP_PAGES = [
    ('Whole board, top side', 48.0, 49.0, 145.0, 151.0),   # jack bodies reach x = 48.97 mm
    ('Detail A: jacks CH6-BIAS side, marker', 48.0, 49.0, 98.0, 101.0),
    ('Detail B: power entry, upper U1, J11', 95.0, 49.0, 145.0, 101.0),
    ('Detail C: jacks CH1-REF side, REF buffer, J19', 48.0, 99.0, 98.0, 151.0),
    ('Detail D: lower U1, supervisors, clock, J18', 95.0, 99.0, 145.0, 151.0),
]
BOTTOM_PAGES = [
    ('Whole board, bottom side', 48.0, 49.0, 145.0, 151.0),
    ('Detail E: local bus, rail and reference guards', 78.0, 83.0, 134.0, 148.0),
]
PAGES = [('F', spec) for spec in TOP_PAGES] + [('B', spec) for spec in BOTTOM_PAGES]
POLARISED = ('U', 'D', 'Y', 'J', 'Q')
POLARISED_REFS = {'C24'}


DUMP = r'''
import json, sys
import pcbnew as k
mm = k.ToMM
b = k.LoadBoard(sys.argv[1])
d = {'edges': [], 'parts': []}
for s in b.GetDrawings():
    if s.GetLayer() == k.Edge_Cuts and isinstance(s, k.PCB_SHAPE):
        d['edges'].append([[mm(s.GetStart().x), mm(s.GetStart().y)], [mm(s.GetEnd().x), mm(s.GetEnd().y)]])
for fp in b.GetFootprints():
    side = 'B' if fp.IsFlipped() else 'F'
    fab = b.GetLayerID(side + '.Fab')
    copper = b.GetLayerID(side + '.Cu')
    attrs = fp.GetAttributes()
    if attrs & k.FP_BOARD_ONLY:
        continue
    f = fp.GetField('Variant')
    part = {'ref': fp.GetReference(), 'value': fp.GetValue(), 'dnp': bool(attrs & k.FP_DNP),
            'variant': f.GetText() if f else '', 'side': side, 'fab': [], 'pads': []}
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
        if not p.IsOnLayer(copper):
            continue
        ps = k.SHAPE_POLY_SET()
        p.TransformShapeToPolygon(ps, copper, 0, k.FromMM(0.01), k.ERROR_INSIDE)
        for i in range(ps.OutlineCount()):
            ol = ps.Outline(i)
            part['pads'].append([p.GetNumber(), [[mm(ol.CPoint(j).x), mm(ol.CPoint(j).y)] for j in range(ol.PointCount())]])
    bb = fp.GetBoundingBox(False)
    part['bbox'] = [mm(bb.GetX()), mm(bb.GetY()), mm(bb.GetRight()), mm(bb.GetBottom())]
    d['parts'].append(part)
open(sys.argv[2], 'w', encoding='utf-8').write(json.dumps(d))
'''


def dump():
    tmp = Path(tempfile.mkdtemp(prefix='a08asm-'))
    script, out = tmp / 'dump.py', tmp / 'board.json'
    script.write_text(DUMP, encoding='utf-8')
    p = subprocess.run([KICAD_PY, str(script), str(PCB), str(out)], capture_output=True, text=True)
    if p.returncode:
        raise SystemExit(f'board dump failed: {p.stderr.strip()[-400:]}')
    return json.loads(out.read_text(encoding='utf-8'))


def plot(d, out, png_dir=None, final=False, locations=False, review=False):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    from matplotlib.patches import Circle, Polygon
    label = 'review candidate, held' if final else 'draft'
    meta = {'Title': f'Neuronic A0.8 RC3.1 assembly drawing ({label}), top and bottom',
            'Creator': 'assembly_drawing_a08.py', 'Producer': None, 'CreationDate': None, 'ModDate': None}
    problems, n = [], 0
    min_pt, min_whole_scale, min_detail_scale = 999.0, 999.0, 999.0
    links = assembly_links()
    names = {'SLOT1': 'Base', 'SLOT2': 'Expansion', 'SOLO': 'Base alone'}
    slot_table = ' | '.join(f'{names[s]} {", ".join(refs)}' for s, refs in links.items())
    never = ', '.join(sorted((p['ref'] for p in d['parts'] if p['variant'] == 'DNP'), key=lambda r: (r[0], int(r[1:]))))
    jig_note = 'SOLDER J18/J19 LAST, pins held straight by a spare bare board. Stack with power off.'
    paper_width, paper_height = 210, 297
    drawing_area = (0.03, 0.085, 0.94, 0.825)
    with PdfPages(out, metadata=meta) as pdf:
        views = [(None, 'ALL POSITIONS — LOCATION REFERENCE ONLY')] if locations else SLOTS.items()
        for slot, slot_name in views:
            empty = {p['ref'] for p in d['parts'] if slot and not fitted(
                p['variant'] if p['variant'] in ('ALL', 'BASE', 'DNP') else p['variant'].split(','), slot)}
            pages = [PAGES[0], PAGES[len(TOP_PAGES)]] if locations else PAGES
            for page, (side, (title, x0, y0, x1, y1)) in enumerate(pages, 1):
                whole_board = title.startswith('Whole')
                n += 1
                labelled = set()
                w, h = x1 - x0, y1 - y0
                fig = plt.figure(figsize=(paper_width / 25.4, paper_height / 25.4))
                ax = fig.add_axes(drawing_area)
                ax.set_xlim(*( (x0, x1) if side == 'F' else (x1, x0)))
                ax.set_ylim(y1, y0); ax.set_aspect('equal'); ax.axis('off')
                k = min(drawing_area[2] * paper_width / w,
                        drawing_area[3] * paper_height / h)
                if whole_board:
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
                side_parts = [p for p in d['parts'] if p['side'] == side]
                for p in side_parts:
                    bx0, by0, bx1, by1 = p['bbox']
                    if bx1 < x0 or bx0 > x1 or by1 < y0 or by0 > y1:
                        continue
                    whole = bx0 >= x0 and bx1 <= x1 and by0 >= y0 and by1 <= y1
                    fade = 1.0 if whole else 0.35
                    for num, pts in p['pads']:
                        ax.add_patch(Polygon(pts, closed=True, fc='#d9d9d9', ec='#555555', lw=0.3, zorder=1, alpha=fade))
                    for pts in p['fab']:
                        ax.plot([q[0] for q in pts], [q[1] for q in pts], color='black', lw=0.6, zorder=2, alpha=fade)
                    ref = p['ref']
                    off = ref in empty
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
                    label_width_mm = max(0.6, min(bx1 - bx0, by1 - by0))
                    size_mm = min(label_width_mm * 0.55 * k, 4.0 if ref.startswith(('U', 'J', 'Y')) else 2.6)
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
                fig.text(0.04, 0.965, f'Neuronic A0.8 RC3.1  |  {slot_name}', fontsize=12, fontweight='bold')
                fig.text(0.04, 0.946, title, fontsize=10, fontweight='bold')
                side_note = 'Top view' if side == 'F' else 'Bottom view, board flipped like a book'
                fig.text(0.04, 0.931, f'{side_note}. Board mm x {x0:g}–{x1:g}, y {y0:g}–{y1:g}. '
                                      f'About {k:.1f}:1 on A4.', fontsize=8)
                if final:
                    fig.text(0.04, 0.916, 'FABRICATION HOLD. Pending V-08/V-09/V-10, power qualification, and production-file approval.',
                             fontsize=8, fontweight='bold', color='#a02b23')
                elif review:
                    fig.text(0.04, 0.916, 'LAYOUT REVIEW. Fabrication hold pending board checks.',
                             fontsize=8, fontweight='bold', color='#a02b23')
                fig.text(0.04, 0.056, jig_note + '  |  V-08 STOP: dry-fit all four sockets first.',
                         fontsize=7.5, fontweight='bold')
                fig.text(0.04, 0.041, slot_table, fontsize=7.5)
                note = ('Population appears on the per-slot drawing and BOM.'
                        if locations else 'Black dot marks pin 1. Red cross marks an empty position. Check the per-slot BOM.')
                fig.text(0.04, 0.026, note, fontsize=7.5)
                if not locations:
                    extra = {'SOLO': ' Same parts as slot 1. Plug a wire from J18.5 to J18.8, and remove it before stacking.',
                             'SLOT1': ' No wire in J18 when stacked.'}.get(slot, '')
                    fig.text(0.04, 0.069, f'Never fitted on any board: {never}.{extra}', fontsize=7.5)
                fig.text(0.04, 0.012, 'Bench prototype. No body connection. Generated from the saved board by '
                                      'hardware-a0.8/tools/assembly_drawing_a08.py.', fontsize=7)
                pdf.savefig(fig)
                if png_dir:
                    fig.savefig(str(Path(png_dir) / f'asm-{(slot or "locations").lower()}-{page}.png'), dpi=110)
                plt.close(fig)
                if whole_board:
                    missing = sorted({p['ref'] for p in side_parts} - labelled)
                    if missing:
                        problems.append(f'{slot} board page lacks {missing[:8]}')
    # MR-02 readability bounds: printed text >= 3.0 pt (~1.06 mm), whole-board scale >= 1.8:1, details >= 3.5:1.
    if min_pt < 3.0 - 1e-6:
        problems.append(f'minimum reference text {min_pt:.2f} pt < 3.0 pt (MR-02)')
    if min_whole_scale < 1.8:
        problems.append(f'whole-board scale {min_whole_scale:.2f}:1 < 1.8:1 (MR-02)')
    if not locations and min_detail_scale < 3.5:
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
    locations = '--locations' in args
    if locations:
        args.remove('--locations')
    review = '--review' in args
    if review:
        args.remove('--review')
    out = Path(args[0]) if args else OUT
    paths = [out, *([Path(png_dir)] if png_dir else [])]
    if any(not path.resolve().is_relative_to(A08) for path in paths):
        raise SystemExit('Assembly drawing outputs must stay in hardware-a0.8.')
    d = dump()
    pages, problems, stats = plot(d, out, png_dir, final=final, locations=locations, review=review)
    for p in problems:
        print('  FAIL', p)
    jc = sorted(p['ref'] for p in d['parts'] if p['ref'].startswith('J'))
    scale = f'{stats["whole_scale"]}:1 whole'
    if not locations:
        scale += f' / {stats["detail_scale"]}:1 detail'
    print(f'assembly drawing {"FAIL" if problems else "PASS"}: {pages} A4 pages, '
          f'{len(d["parts"])} parts, scale {scale}, '
          f'min text {stats["min_pt"]} pt; every whole-board page labels every reference, including {len(jc)} jacks '
          f'and connectors; written {out.name}')
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
