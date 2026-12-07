"""Gerber-level cross-check of review R-01: which 0.30 mm via drills reach an F.Mask or
B.Mask opening? Independent of KiCad: rasterises the extracted mask plots and the PTH drill
plot on the same bounds (1200 dpi, about 0.02 mm per pixel) and tests a 0.15 mm radius
around each via centre. check_routing_a06.py check 10 is the board-side test; the two
should list the same vias (none since board review K-04/K-05; before it, R41.2 and R141.2).

usage: python -I check_cam_via_mask_a06.py <extracted bare-board directory> <scratch dir>
needs gerbonara==1.6.3 and pymupdf; writes only SVG files into the scratch directory.
"""
import sys
import warnings
from pathlib import Path

warnings.filterwarnings('ignore')
import pymupdf
from gerbonara import ExcellonFile, GerberFile
from gerbonara.graphic_objects import Flash
from gerbonara.utils import MM

d, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
DPI = 1200
drill = ExcellonFile.open(next(d.glob('*-PTH.drl')))
edge = GerberFile.open(next(d.glob('*-Edge_Cuts.gbr')))
(x0, y0), (x1, y1) = edge.bounding_box(unit=MM)
bounds = ((x0, y0), (x1, y1))


def raster(layer, name):
    svg = str(layer.to_svg(force_bounds=bounds, arg_unit=MM, svg_unit=MM, fg='black', bg='white', margin=0))
    p = out / f'{name}.svg'
    p.write_text(svg, encoding='utf-8')
    pix = pymupdf.open(p)[0].get_pixmap(dpi=DPI, colorspace=pymupdf.csGRAY)
    return pix


vias = []
for o in drill.objects:
    if isinstance(o, Flash):
        dia = o.aperture.diameter if o.unit is None else o.unit.convert_to(MM, o.aperture.diameter)
        if abs(dia - 0.30) < 0.01:
            vias.append((o.unit.convert_to(MM, o.x), o.unit.convert_to(MM, o.y)))
dpix = raster(drill, 'pth')
W, H = dpix.width, dpix.height


def to_px(x, y, flip):
    px = (x - x0) / (x1 - x0) * (W - 1)
    py = ((y1 - y) if flip else (y - y0)) / (y1 - y0) * (H - 1)
    return int(round(px)), int(round(py))


def dark(pix, x, y, flip, r_mm=0.0):
    r = int(r_mm / 25.4 * DPI)
    cx, cy = to_px(x, y, flip)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r and 0 <= cx + dx < W and 0 <= cy + dy < H:
                if pix.pixel(cx + dx, cy + dy)[0] < 128:
                    return True
    return False


# Calibrate the y direction: every drill centre must be dark in its own plot.
hits = {flip: sum(dark(dpix, x, y, flip) for x, y in vias) for flip in (True, False)}
flip = max(hits, key=hits.get)
assert hits[flip] == len(vias), hits
found = []
for side in ('F_Mask', 'B_Mask'):
    m = raster(GerberFile.open(next(d.glob(f'*-{side}.gbr'))), side)
    assert (m.width, m.height) == (W, H)
    for x, y in vias:
        if dark(m, x, y, flip, 0.15):
            found.append((side, round(x, 4), round(y, 4)))
print(f'{len(vias)} via drills; y flipped: {flip}; drill reaching a mask opening: {len(found)}')
for f in found:
    print('  ', f)
