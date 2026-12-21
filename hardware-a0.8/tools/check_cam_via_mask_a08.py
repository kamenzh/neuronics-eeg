#!/usr/bin/env python3
"""Gerber-level via-mask check for A0.8 (prompt M5; section 6 check 3 cross-check).

Independent of KiCad: parses the extracted PTH drill plot, Edge.Cuts, F.Mask and B.Mask
Gerbers with Gerbonara, rasterises them on the exact Edge.Cuts bounds at 1200 dpi
(~0.021 mm/px), and tests every 0.30 mm via drill against F.Mask and B.Mask:
  - drill_in_opening: 0.15 mm radius around via centre (must be 0; solder wicking);
  - drill_near_opening: 0.30 mm radius around via centre (0.15 mm drill radius + full 0.15 mm
    clearance, rounded UP via math.ceil so raster pixel rounding is conservative; must be 0).

Usage: python -I check_cam_via_mask_a08.py <extracted bare-board dir> <scratch dir> [expected CAD via count]
GB-006 (2A): zero 0.30 mm via drills is a FAIL, and when the CAD via count is given the drill file must hold exactly
that many 0.30 mm via drills (a changed via drill tool can no longer pass with 0 inspected vias).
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

    vias = []
    for o in drill.objects:
        if isinstance(o, Flash):
            dia = o.aperture.diameter if o.unit is None else o.unit.convert_to(MM, o.aperture.diameter)
            if abs(dia - 0.30) < 0.01:
                vias.append((o.unit.convert_to(MM, o.x), o.unit.convert_to(MM, o.y)))
    expected = int(sys.argv[3]) if len(sys.argv) > 3 else None
    if not vias or (expected is not None and len(vias) != expected):
        print(f'cam-via-mask FAIL: {len(vias)} via drills of 0.30 mm found'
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

    hits = {flip: sum(dark(dpix, x, y, flip) for x, y in vias) for flip in (True, False)}
    flip = max(hits, key=hits.get)
    assert hits[flip] == len(vias), f'drill calibration mismatch: {hits} vs {len(vias)}'

    in_opening, near_opening = [], []
    for side in ('F_Mask', 'B_Mask'):
        m = raster(GerberFile.open(next(d.glob(f'*-{side}.gbr'))), side)
        assert (m.width, m.height) == (W, H)
        for x, y in vias:
            if dark(m, x, y, flip, 0.15):
                in_opening.append((side, round(x, 4), round(y, 4)))
            elif dark(m, x, y, flip, 0.30):
                near_opening.append((side, round(x, 4), round(y, 4)))

    bad = in_opening + near_opening
    print(f'cam-via-mask {"FAIL" if bad else "PASS"}: {len(vias)} via drills; y_flip={flip}; '
          f'in_opening={len(in_opening)}, within_0.15mm={len(near_opening)}')
    for item in bad[:10]:
        print('  FAIL', item)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
