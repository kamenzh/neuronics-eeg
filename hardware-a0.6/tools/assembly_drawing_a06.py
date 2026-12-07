#!/usr/bin/env python3
"""Draw the A0.6 hand-assembly drawing: a whole-board page and enlarged detail pages.

Review L-04 (milestone 6) found the single-page KiCad F.Fab plot too small and pale at
the ADC and decoupling clusters. This tool draws, from the saved board, black on white:
the board outline, every top-side footprint's F.Fab body and its pads, the reference
designator at the centre of the part's outline (scaled to the part), a filled pin-1 mark on polarised
and multi-pin parts, and a red cross over do-not-populate parts. Pages: whole board,
then detail views of the U1 and U6 clusters and of the host/power and clock/marker areas.

Two steps, because pcbnew and matplotlib live in different interpreters:

  "C:/Program Files/KiCad/10.0/bin/python.exe" assembly_drawing_a06.py dump OUT.json
  python assembly_drawing_a06.py plot OUT.json OUT.pdf   (OUT.png: one PNG per page, for review)

export_fab_a06.py runs both. The board is loaded, never saved.
"""
import contextlib
import json
import sys
from pathlib import Path

A06 = Path(__file__).resolve().parents[1]
PCB = A06 / 'kicad' / 'neuronic_a06.kicad_pcb'
KICAD_PY = 'C:/Program Files/KiCad/10.0/bin/python.exe'

# (title, x0, y0, x1, y1) in board millimetres.
PAGES = [
    ('Whole board, top side', 48.0, 50.0, 141.0, 194.0),  # jack bodies reach x = 48.97 mm
    ('Detail A: U1 (CH1-CH6, REF, bias) and its input column', 64.0, 55.0, 114.0, 121.0),
    ('Detail B: U6 (CH7-CH12) and its input column', 64.0, 124.0, 114.0, 190.0),
    ('Detail C: supplies, J11 host buffers, J12 battery', 101.0, 52.0, 141.0, 126.0),
    ('Detail D: Y1 clock, U8 and J17 marker input, U6 supply', 101.0, 120.0, 141.0, 192.0),
]
POLARISED = ('U', 'D', 'Y', 'J', 'Q')
POLARISED_REFS = {'C24', 'C124'}


def dump(out):
    import pcbnew as k
    mm = k.ToMM
    b = k.LoadBoard(str(PCB))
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
        part = {'ref': fp.GetReference(), 'value': fp.GetValue(), 'dnp': bool(attrs & k.FP_DNP),
                'xy': [mm(fp.GetPosition().x), mm(fp.GetPosition().y)], 'rot': fp.GetOrientationDegrees(),
                'fab': [], 'pads': []}
        for g in fp.GraphicalItems():
            if g.GetLayer() != fab or not isinstance(g, k.PCB_SHAPE):
                continue
            ps = k.SHAPE_POLY_SET()
            if g.GetShape() == k.SHAPE_T_SEGMENT:
                part['fab'].append([[mm(g.GetStart().x), mm(g.GetStart().y)], [mm(g.GetEnd().x), mm(g.GetEnd().y)]])
                continue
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
                part['pads'].append([p.GetNumber(), [[mm(ol.CPoint(j).x), mm(ol.CPoint(j).y)]
                                                     for j in range(ol.PointCount())]])
        bb = fp.GetBoundingBox(False)
        part['bbox'] = [mm(bb.GetX()), mm(bb.GetY()), mm(bb.GetRight()), mm(bb.GetBottom())]
        d['parts'].append(part)
    Path(out).write_text(json.dumps(d), encoding='utf-8')


def plot(src, out):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    from matplotlib.patches import Circle, Polygon
    d = json.loads(Path(src).read_text(encoding='utf-8'))
    dnp = sorted(p['ref'] for p in d['parts'] if p['dnp'])
    png = str(out).endswith('.png')
    meta = {'Title': 'Neuronic A0.6 assembly drawing, top side', 'Creator': 'assembly_drawing_a06.py',
            'Producer': None, 'CreationDate': None, 'ModDate': None}
    labelled = set()  # references drawn on the board page
    with contextlib.nullcontext() if png else PdfPages(out, metadata=meta) as pdf:
        for page, (title, x0, y0, x1, y1) in enumerate(PAGES, 1):
            w, h = x1 - x0, y1 - y0
            fig = plt.figure(figsize=(8.27, 11.69))  # A4 portrait
            ax = fig.add_axes((0.04, 0.07, 0.92, 0.86))
            ax.set_xlim(x0, x1); ax.set_ylim(y1, y0); ax.set_aspect('equal'); ax.axis('off')
            # paper millimetres per board millimetre, for text sizing
            k = min(0.92 * 210 / w, 0.86 * 297 / h)
            for a, c in d['edges']:
                ax.plot([a[0], c[0]], [a[1], c[1]], color='black', lw=1.2)
            ax.apply_aspect()  # the equal-aspect box, so the frame below is the drawn page area
            renderer = fig.canvas.get_renderer()
            frame = ax.get_window_extent(renderer)

            def keep_inside(t):
                """Review R-03: drop a label the page edge would cut; the part is labelled whole elsewhere."""
                e = t.get_window_extent(renderer)
                if e.x0 < frame.x0 or e.x1 > frame.x1 or e.y0 < frame.y0 or e.y1 > frame.y1:
                    t.remove()
                    return False
                return True
            for p in d['parts']:
                bx0, by0, bx1, by1 = p['bbox']
                if bx1 < x0 or bx0 > x1 or by1 < y0 or by0 > y1:
                    continue
                # A part cut by a detail-page edge is drawn faded and unlabelled (review R-03);
                # it appears whole, with its reference, on the board page (page 1).
                whole = bx0 >= x0 and bx1 <= x1 and by0 >= y0 and by1 <= y1
                fade = 1.0 if whole else 0.35
                for num, pts in p['pads']:
                    ax.add_patch(Polygon(pts, closed=True, fc='#d9d9d9', ec='#555555', lw=0.3, zorder=1, alpha=fade))
                for pts in p['fab']:
                    ax.plot([q[0] for q in pts], [q[1] for q in pts], color='black', lw=0.6, zorder=2, alpha=fade)
                ref = p['ref']
                if p['dnp']:
                    # Cross under the reference (review R-03), so the reference stays readable.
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
                # reference: fit to the smaller body side, 1.6 mm paper text at most for passives
                side = max(0.6, min(bx1 - bx0, by1 - by0))
                size_mm = min(side * 0.55 * k, 4.0 if ref.startswith(('U', 'J', 'Y')) else 2.6)
                if len(ref) > 3:
                    size_mm *= 0.85
                pt = max(size_mm / 0.3528, 3.0)
                if keep_inside(ax.text((bx0 + bx1) / 2, (by0 + by1) / 2, ref, ha='center', va='center', fontsize=pt,
                                       color='black', fontweight='bold', zorder=5,
                                       rotation=90 if (by1 - by0) > 1.6 * (bx1 - bx0) else 0,
                                       bbox=dict(boxstyle='square,pad=0.05', fc='white', ec='none',
                                                 alpha=1.0 if p['dnp'] else 0.75))) and page == 1:
                    labelled.add(ref)
                if p['dnp']:
                    for x, ha in ((bx1, 'left'), (bx0, 'right')):  # beside the body, whichever side fits
                        if keep_inside(ax.text(x, by0, ' DNP ', color='#d00000', fontsize=max(pt * 0.8, 3.0),
                                               fontweight='bold', ha=ha, va='bottom', zorder=6)):
                            break
            fig.text(0.04, 0.965, f'Neuronic A0.6  |  {title}', fontsize=12, fontweight='bold')
            fig.text(0.04, 0.945, f'Top side, viewed from above. Board mm x {x0:g}-{x1:g}, y {y0:g}-{y1:g}; '
                                  f'scale about {k:.1f}:1 on A4.', fontsize=8)
            fig.text(0.04, 0.035, 'Black dot = pin 1 (ICs, diodes, connectors, Y1, tantalum +). Red cross = do not '
                                  f'populate: {", ".join(dnp)}. Read Polarity-notes.txt with this drawing.', fontsize=7.5)
            fig.text(0.04, 0.02, 'Bench prototype. No body connection. Generated from the saved board by '
                                 'hardware-a0.6/tools/assembly_drawing_a06.py.', fontsize=7.5)
            if png:
                fig.savefig(str(out)[:-4] + f'-{page}.png', dpi=110)
            else:
                pdf.savefig(fig)
            plt.close(fig)
            if page == 1:
                # Review R2-01: the board page must carry every reference, whole.
                missing = sorted({p['ref'] for p in d['parts']} - labelled)
                if missing:
                    raise SystemExit(f'Board page lacks references {missing}; widen PAGES[0]')


if __name__ == '__main__':
    if len(sys.argv) >= 3 and sys.argv[1] == 'dump':
        dump(sys.argv[2])
    elif len(sys.argv) >= 4 and sys.argv[1] == 'plot':
        plot(sys.argv[2], sys.argv[3])
    else:
        raise SystemExit(__doc__)
