#!/usr/bin/env python3
"""Gerber-level via-mask check for A0.8 (prompt M5; section 6 check 3 cross-check).

Independent of KiCad: parses the extracted PTH drill plot, Edge.Cuts, F.Mask and B.Mask
Gerbers with Gerbonara, rasterises them on the exact Edge.Cuts bounds at 1200 dpi
(~0.021 mm/px), and tests every via drill (0.30 mm, and 0.40 mm on the RC3 supply vias) against
F.Mask and B.Mask:
  - drill_in_opening: the drill radius around the via centre (must be 0; solder wicking);
  - drill_near_opening: the drill radius plus the full 0.15 mm clearance, rounded UP via math.ceil
    so raster pixel rounding is conservative (must be 0).

Usage: python -I check_cam_via_mask_a08.py <extracted bare-board dir> <scratch dir> [0.30=500,0.40=5]
GB-006 (2A + 2D): no 0.30 mm via drill is a FAIL; any via-sized round drill (< 0.80 mm) of another
size is a FAIL even without the count argument; and when the CAD counts are given, the drill file
must hold exactly that many of each size and no other size.
Needs gerbonara==1.6.3 and pymupdf; writes only SVG files into the scratch directory.
Exits non-zero if any via drill reaches or encroaches on a mask opening.
"""
import math
import sys
import warnings
from pathlib import Path

warnings.filterwarnings('ignore')
import pymupdf
from gerbonara import ExcellonFile, GerberFile
from gerbonara.graphic_objects import Flash
from gerbonara.utils import MM

DPI = 1200
VIA_DIA_MM = (0.30, 0.40)
VIA_DIA_TOL_MM = 0.01
CLEARANCE_MM = 0.15
SMALLEST_COMPONENT_PTH_MM = 0.80


def main():
    d, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    drill = ExcellonFile.open(next(d.glob('*-PTH.drl')))
    edge = GerberFile.open(next(d.glob('*-Edge_Cuts.gbr')))
    (x0, y0), (x1, y1) = edge.bounding_box(unit=MM)
    bounds = ((x0, y0), (x1, y1))

    def raster(layer, name):
        svg = str(layer.to_svg(force_bounds=bounds, arg_unit=MM, svg_unit=MM, fg='black', bg='white', margin=0))
        p = out / f'{name}.svg'
        p.write_text(svg, encoding='utf-8')
        return pymupdf.open(p)[0].get_pixmap(dpi=DPI, colorspace=pymupdf.csGRAY)

    vias, unexpected_small = [], []
    for o in drill.objects:
        if isinstance(o, Flash):
            dia = o.aperture.diameter if o.unit is None else o.unit.convert_to(MM, o.aperture.diameter)
            ox = o.x if o.unit is None else o.unit.convert_to(MM, o.x)
            oy = o.y if o.unit is None else o.unit.convert_to(MM, o.y)
            size = next((v for v in VIA_DIA_MM if abs(dia - v) < VIA_DIA_TOL_MM), None)
            if size is not None:
                vias.append((ox, oy, size))
            elif dia < SMALLEST_COMPONENT_PTH_MM:
                unexpected_small.append((round(dia, 4), round(ox, 3), round(oy, 3)))
    found = {f'{v:.2f}': sum(size == v for _, _, size in vias) for v in VIA_DIA_MM}
    found = {k: n for k, n in found.items() if n}
    expected = {k: int(n) for k, n in (item.split('=') for item in sys.argv[3].split(','))} if len(sys.argv) > 3 else None
    if unexpected_small:
        print(f'cam-via-mask FAIL: {len(unexpected_small)} unexpected via-sized drill(s), not one of {VIA_DIA_MM} mm '
              f'(sample: {unexpected_small[:5]}) (GB-006)')
        return 1
    if '0.30' not in found or (expected is not None and found != expected):
        print(f'cam-via-mask FAIL: via drills found {found}'
              + (f', CAD has {expected}' if expected is not None else '') + ' (GB-006)')
        return 1
    dpix = raster(drill, 'pth')
    W, H = dpix.width, dpix.height

    def to_px(x, y, flip):
        px = (x - x0) / (x1 - x0) * (W - 1)
        py = ((y1 - y) if flip else (y - y0)) / (y1 - y0) * (H - 1)
        return int(round(px)), int(round(py))

    def dark(pix, x, y, flip, r_mm=0.0):
        r = math.ceil(r_mm / 25.4 * DPI) if r_mm > 0 else 0
        cx, cy = to_px(x, y, flip)
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if dx * dx + dy * dy <= r * r and 0 <= cx + dx < W and 0 <= cy + dy < H:
                    if pix.pixel(cx + dx, cy + dy)[0] < 128:
                        return True
        return False

    hits = {flip: sum(dark(dpix, x, y, flip) for x, y, _ in vias) for flip in (True, False)}
    flip = max(hits, key=hits.get)
    if hits[flip] != len(vias):
        print(f'cam-via-mask FAIL: drill calibration mismatch: {hits} vs {len(vias)}')
        return 1

    in_opening, near_opening = [], []
    for side in ('F_Mask', 'B_Mask'):
        m = raster(GerberFile.open(next(d.glob(f'*-{side}.gbr'))), side)
        if (m.width, m.height) != (W, H):
            print(f'cam-via-mask FAIL: raster dimension mismatch on {side}: {(m.width, m.height)} != {(W, H)}')
            return 1
        for x, y, size in vias:
            if dark(m, x, y, flip, size / 2):
                in_opening.append((side, round(x, 4), round(y, 4)))
            elif dark(m, x, y, flip, size / 2 + CLEARANCE_MM):
                near_opening.append((side, round(x, 4), round(y, 4)))

    bad = in_opening + near_opening
    print(f'cam-via-mask {"FAIL" if bad else "PASS"}: {len(vias)} via drills {found}; y_flip={flip}; '
          f'in_opening={len(in_opening)}, within_0.15mm={len(near_opening)}')
    for item in bad[:10]:
        print('  FAIL', item)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
