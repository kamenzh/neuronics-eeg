#!/usr/bin/env python3
"""Render a preview of the saved A0.7 copper (F.Cu, In2.Cu, B.Cu) to validation/pcb-routed-a07.png.

Two steps, because pcbnew and matplotlib live in different interpreters:

  "C:/Program Files/KiCad/10.0/bin/python.exe" preview_routed_a07.py dump OUT.json
  python preview_routed_a07.py plot OUT.json [PNG]

The board is loaded, never saved. A visual aid for copper inspection, not a check.
"""
import json
import sys
from pathlib import Path

A07 = Path(__file__).resolve().parents[1]
PCB = A07 / 'kicad' / 'neuronic_a07.kicad_pcb'


def dump(out):
    import pcbnew as k
    b = k.LoadBoard(str(PCB))
    mm = k.ToMM
    L = ['F.Cu', 'In2.Cu', 'B.Cu', 'In1.Cu']
    d = {'tracks': [], 'vias': [], 'pads': [], 'zones': [], 'edges': []}
    for t in b.GetTracks():
        if isinstance(t, k.PCB_VIA):
            d['vias'].append([t.GetNetname(), mm(t.GetPosition().x), mm(t.GetPosition().y),
                              mm(t.GetWidth(k.F_Cu)), mm(t.GetDrillValue())])
        else:
            d['tracks'].append([t.GetNetname(), b.GetLayerName(t.GetLayer()),
                                mm(t.GetStart().x), mm(t.GetStart().y),
                                mm(t.GetEnd().x), mm(t.GetEnd().y), mm(t.GetWidth())])
    for fp in b.GetFootprints():
        for p in fp.Pads():
            for n in L:
                lid = b.GetLayerID(n)
                if p.IsOnLayer(lid) and p.FlashLayer(lid):
                    ps = k.SHAPE_POLY_SET()
                    p.TransformShapeToPolygon(ps, lid, 0, k.FromMM(0.005), k.ERROR_OUTSIDE)
                    for i in range(ps.OutlineCount()):
                        ol = ps.Outline(i)
                        d['pads'].append([p.GetNetname(), n, fp.GetReference() + '.' + p.GetNumber(),
                                          [(mm(ol.CPoint(j).x), mm(ol.CPoint(j).y)) for j in range(ol.PointCount())]])
            if p.GetDrillSizeX() > 0:
                d.setdefault('holes', []).append([mm(p.GetPosition().x), mm(p.GetPosition().y),
                                                  mm(max(p.GetDrillSizeX(), p.GetDrillSizeY()))])
    for z in b.Zones():
        lay = b.GetLayerName(z.GetLayer())
        fp = z.GetFilledPolysList(z.GetLayer())
        for i in range(fp.OutlineCount()):
            ol = fp.Outline(i)
            d['zones'].append([z.GetNetname(), lay,
                               [(mm(ol.CPoint(j).x), mm(ol.CPoint(j).y)) for j in range(ol.PointCount())]])
    Path(out).write_text(json.dumps(d), encoding='utf-8')


def plot(src, out):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Circle, Polygon
    d = json.loads(Path(src).read_text(encoding='utf-8'))
    x0, x1, y0, y1 = 49.0, 145.0, 49.0, 151.0
    layers = ['F.Cu', 'In2.Cu', 'B.Cu']
    COL = {'GND': '#3a9a5a', 'AVDD_5V': '#d0702a', 'DVDD_3V3': '#c9a227',
           'REF_FILTERED': '#8e44ad', 'REF_BUF': '#a569bd', 'REF_MOD': '#6c3483',
           'ADS_CLK': '#e0245e', 'SPI_SCLK': '#d63031',
           'BIASINV': '#1f8fd6', 'BIASOUT': '#1f8fd6', 'BIASINV_OPT': '#1f8fd6'}
    fig, axs = plt.subplots(1, 3, figsize=(18, 7.2))
    for ax, L in zip(axs, layers):
        ax.set_title(L, fontsize=11); ax.set_xlim(x0, x1); ax.set_ylim(y1, y0); ax.set_aspect('equal')
        ax.tick_params(labelsize=7)
        for net, lay, pts in d['zones']:
            if lay == L:
                ax.add_patch(Polygon(pts, closed=True, fc='#cfe8d6', ec='none', zorder=0))
        for net, lay, ref, pts in d['pads']:
            if lay == L:
                ax.add_patch(Polygon(pts, closed=True, fc='#9a9a9a', ec='none', zorder=2))
        for net, lay, xa, ya, xb, yb, w in d['tracks']:
            if lay == L:
                ax.plot([xa, xb], [ya, yb], color=COL.get(net, '#34407a'),
                        lw=max(0.5, w * 3.0), solid_capstyle='round', zorder=3)
        for net, x, y, w, dr in d['vias']:
            ax.add_patch(Circle((x, y), w / 2, fc=COL.get(net, '#e8a33a'), ec='none', zorder=4))
        for x, y, dr in d.get('holes', []):
            ax.add_patch(Circle((x, y), dr / 2, fc='white', ec='#555', lw=0.3, zorder=5))
    h = [Line2D([0], [0], color=c, lw=3, label=n) for n, c in [
        ('GND', COL['GND']), ('AVDD_5V', COL['AVDD_5V']), ('DVDD_3V3', COL['DVDD_3V3']),
        ('REF nets', COL['REF_FILTERED']), ('ADS_CLK', COL['ADS_CLK']),
        ('SPI_SCLK', COL['SPI_SCLK']), ('BIAS nets', COL['BIASOUT']), ('other signals', '#34407a')]]
    fig.legend(handles=h, loc='lower center', ncol=8, fontsize=9, frameon=False)
    fig.suptitle('Neuronic A0.7 routed copper (In1.Cu = solid GND plane, not shown; green fill = In2 GND pour)', fontsize=11)
    plt.tight_layout(rect=(0, 0.04, 1, 0.96))
    plt.savefig(out, dpi=150)


if __name__ == '__main__':
    if len(sys.argv) >= 3 and sys.argv[1] == 'dump':
        dump(sys.argv[2])
    elif len(sys.argv) >= 3 and sys.argv[1] == 'plot':
        plot(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else A07 / 'validation' / 'pcb-routed-a07.png')
    else:
        raise SystemExit(__doc__)
