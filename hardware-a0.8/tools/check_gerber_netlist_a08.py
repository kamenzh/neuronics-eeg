#!/usr/bin/env python3
"""Netlist test on the packed factory files, as a board factory does it. Read-only.

    A08_CAM_PY -B hardware-a0.8/tools/check_gerber_netlist_a08.py [--zip FILE] [--netlist XML] [--self-test]

Reads the Gerbers and the plated drill file of the held bare-board ZIP with Gerbonara, never with
KiCad. The copper of each layer becomes a picture of 0.021 mm per pixel. Touching copper is one piece,
and a plated hole joins the layers. Then every pad of the saved board is looked up:

    all pads of one net are one piece of copper (no open), two nets never share a piece (no short),
    the same is true when every copper edge moves out or in by 0.042 mm (etching tolerance),
    every leaded pad has its plated hole, and every component hole has a pad,
    every pad is free of solder mask, no opening is without a pad, no opening shows two nets,
    no piece of copper is without a pad, and each of the 16 jack tabs touches no net.

Nets come from a fresh KiCad netlist of the schematic, or from --netlist. Needs gerbonara 1.6.3,
pymupdf and numpy. Exit 0 when everything agrees.
"""
import argparse
import sys
import tempfile
import warnings
import zipfile
from pathlib import Path

warnings.filterwarnings('ignore')
import numpy as np
import pymupdf
from gerbonara import ExcellonFile, GerberFile
from gerbonara.graphic_objects import Flash
from gerbonara.utils import MM

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_consistency_a08 import HERE, fresh_netlist, read_board, read_netlist

DPI = 1200
PX = 25.4 / DPI
EDGE_PX = 2                                    # 0.042 mm
COPPER = ('F_Cu', 'In1_Cu', 'In2_Cu', 'B_Cu')
LARGEST_VIA_MM = 0.5


def label(dark):
    """Touching pixels get the same number. Runs per row, joined with the row above (union-find)."""
    h, w = dark.shape
    step = np.diff(np.pad(dark, ((0, 0), (1, 1))).astype(np.int8), axis=1)
    row, start = np.nonzero(step == 1)
    end = np.nonzero(step == -1)[1]
    parent = list(range(len(row)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    first = np.searchsorted(row, np.arange(h + 1))
    s, e = start.tolist(), end.tolist()
    for r in range(1, h):
        a, a_end, b, b_end = int(first[r - 1]), int(first[r]), int(first[r]), int(first[r + 1])
        while a < a_end and b < b_end:
            if s[b] <= e[a] and s[a] <= e[b]:  # corners count as touching
                i, j = find(a), find(b)
                if i != j:
                    parent[max(i, j)] = min(i, j)
            if e[a] < e[b]:
                a += 1
            else:
                b += 1
    roots = np.array([find(i) for i in range(len(row))], dtype=np.int64)
    names, number = np.unique(roots, return_inverse=True)
    paint = np.zeros(h * w + 1, dtype=np.int64)
    np.add.at(paint, row * w + start, number + 1)
    np.add.at(paint, row * w + end, -(number + 1))
    return np.cumsum(paint)[:-1].reshape(h, w).astype(np.int32), len(names)


def grow(dark, n):
    out = dark.copy()
    for dy in range(-n, n + 1):
        for dx in range(-n, n + 1):
            if (dx or dy) and dx * dx + dy * dy <= n * n:
                ys, yt = slice(max(0, -dy), dark.shape[0] - max(0, dy)), slice(max(0, dy), dark.shape[0] - max(0, -dy))
                xs, xt = slice(max(0, -dx), dark.shape[1] - max(0, dx)), slice(max(0, dx), dark.shape[1] - max(0, -dx))
                out[yt, xt] |= dark[ys, xs]
    return out


class Package:
    """Pictures of the copper and mask layers and the plated holes, from the ZIP only."""

    def __init__(self, path):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            with zipfile.ZipFile(path) as z:
                if any(Path(n).name != n for n in z.namelist()):
                    raise SystemExit('the ZIP has folders in it')
                z.extractall(tmp)
            edge = GerberFile.open(next(tmp.glob('*-Edge_Cuts.gbr')))
            bounds = edge.bounding_box(unit=MM)
            (self.x0, self.y0), (self.x1, self.y1) = bounds
            self.layers = {}
            for name in (*COPPER, 'F_Mask', 'B_Mask'):
                svg = GerberFile.open(next(tmp.glob(f'*-{name}.gbr'))).to_svg(
                    force_bounds=bounds, arg_unit=MM, svg_unit=MM, fg='black', bg='white', margin=0)
                (tmp / 'layer.svg').write_text(str(svg), encoding='utf-8')
                with pymupdf.open(tmp / 'layer.svg') as doc:
                    pix = doc[0].get_pixmap(dpi=DPI, colorspace=pymupdf.csGRAY)
                    self.layers[name] = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.stride)[:, :pix.width] < 128
            self.shape = self.layers['F_Cu'].shape
            self.known = {}
            self.holes = []                    # (x, y, x2, y2, width); a round hole has equal ends
            for o in ExcellonFile.open(next(tmp.glob('*-PTH.drl'))).objects:
                size = o.aperture.diameter if o.unit is None else o.unit.convert_to(MM, o.aperture.diameter)
                ends = (o.x, o.y, o.x, o.y) if isinstance(o, Flash) else (o.x1, o.y1, o.x2, o.y2)
                self.holes.append((*[v if o.unit is None else o.unit.convert_to(MM, v) for v in ends], size))

    def label(self, name, picture):
        """label(), kept for the pictures that are not changed."""
        if picture is not self.layers[name]:
            return label(picture)
        if name not in self.known:
            self.known[name] = label(picture)
        return self.known[name]

    def pixel(self, x, y):
        h, w = self.shape
        return round((x - self.x0) / (self.x1 - self.x0) * (w - 1)), round((self.y1 - y) / (self.y1 - self.y0) * (h - 1))

    def barrel(self, hole):
        """Pixels inside a plated hole: index arrays (rows, columns)."""
        ax, ay = self.pixel(hole[0], hole[1])
        bx, by = self.pixel(hole[2], hole[3])
        r = hole[4] / 2 / PX
        n = int(r) + 1
        ys, xs = np.mgrid[min(ay, by) - n:max(ay, by) + n + 1, min(ax, bx) - n:max(ax, bx) + n + 1]
        length = (bx - ax) ** 2 + (by - ay) ** 2
        t = np.clip(((xs - ax) * (bx - ax) + (ys - ay) * (by - ay)) / length, 0, 1) if length else 0
        inside = (xs - ax - t * (bx - ax)) ** 2 + (ys - ay - t * (by - ay)) ** 2 <= r * r
        return ys[inside], xs[inside]


def pieces(package, layers, holes):
    """One number per joined piece of copper: {layer: picture of piece numbers}."""
    out, total = {}, 0
    for name in COPPER:
        numbers, n = package.label(name, layers[name])
        out[name] = np.where(numbers > 0, numbers + total, 0)
        total += n
    parent = np.arange(total + 1)

    def find(i):
        while parent[i] != i:
            i = parent[i]
        return i
    for hole in holes:
        ys, xs = package.barrel(hole)
        touched = {find(int(i)) for name in COPPER for i in np.unique(out[name][ys, xs]) if i}
        if touched:
            low = min(touched)
            for i in touched:
                parent[i] = low
    root = np.array([find(i) for i in range(total + 1)])
    return {name: root[picture] for name, picture in out.items()}


def pads_of(parts, pins):
    """Every plated pad. A jack tab has no number: it counts as a net of its own."""
    for ref, part in parts.items():
        for i, p in enumerate(part['pads']):
            if not p['npth']:
                number = p['number'] or f'tab{i}'
                yield ref, number, p['x'], -p['y'], pins.get((ref, number), f'{ref} tab {i}' if not p['number'] else None), part


def connections(package, layers, holes, parts, pins, words=''):
    """Opens, shorts and copper without a pad."""
    joined = pieces(package, layers, holes)
    nets, owners, out = {}, {}, []
    for ref, number, x, y, net, part in pads_of(parts, pins):
        px, py = package.pixel(x, y)
        i = int(joined['F_Cu' if part['side'] == 'top' else 'B_Cu'][py, px])
        if not i:
            out.append(f'{words}no copper at {ref}.{number}')
            continue
        nets.setdefault(net, {}).setdefault(i, []).append(f'{ref}.{number}')
        owners.setdefault(i, {}).setdefault(net, f'{ref}.{number}')
    for net, found in nets.items():
        if len(found) > 1:
            groups = sorted(found.values(), key=len)
            out.append(f'{words}open: {net} is in {len(found)} pieces, one has only {" ".join(groups[0][:4])}')
    for i, found in owners.items():
        if len(found) > 1:
            out.append(f'{words}short: ' + ', '.join(f'{n} ({p})' for n, p in sorted(found.items(), key=str)[:4]))
    lonely = set(np.unique(np.concatenate([np.unique(p) for p in joined.values()]))) - {0} - set(owners)
    if lonely:
        out.append(f'{words}{len(lonely)} pieces of copper without a pad')
    return out, len(nets), joined


def check(package, parts, pins, layers=None, holes=None, tolerance=True):
    layers, holes = layers or package.layers, package.holes if holes is None else holes
    out, count, joined = connections(package, layers, holes, parts, pins)
    pads = list(pads_of(parts, pins))
    # leaded pads and plated holes, both ways
    middle = [((h[0] + h[2]) / 2, (h[1] + h[3]) / 2) for h in holes if h[4] > LARGEST_VIA_MM]
    leaded = [(ref, n, x, y) for ref, n, x, y, _, part in pads if 'through_hole' in part['attr']]
    for ref, n, x, y in leaded:
        if not any(abs(x - a) < .02 and abs(y - b) < .02 for a, b in middle):
            out.append(f'no plated hole at {ref}.{n}')
    for a, b in middle:
        if not any(abs(x - a) < .02 and abs(y - b) < .02 for _, _, x, y in leaded):
            out.append(f'plated hole without a pad at {a:.2f}, {-b:.2f}')
    # solder mask openings and pads, both ways
    for side, name in (('top', 'F'), ('bottom', 'B')):
        opening, n = package.label(name + '_Mask', layers[name + '_Mask'])
        used = set()
        for ref, number, x, y, _, part in pads:
            if part['side'] == side or 'through_hole' in part['attr']:
                px, py = package.pixel(x, y)
                if opening[py, px]:
                    used.add(int(opening[py, px]))
                else:
                    out.append(f'solder mask covers {ref}.{number} on the {side}')
        for part in parts.values():             # mounting holes
            for p in part['pads']:
                px, py = package.pixel(p['x'], -p['y'])
                if p['npth'] and opening[py, px]:
                    used.add(int(opening[py, px]))
        if n != len(used):
            out.append(f'{n - len(used)} mask openings without a pad on the {side}')
        both = (opening > 0) & (joined[name + '_Cu'] > 0)
        pairs = np.unique(np.stack([opening[both], joined[name + '_Cu'][both]]), axis=1)
        several = np.unique(pairs[0], return_counts=True)
        for i in several[0][several[1] > 1]:
            y, x = np.argwhere(opening == i)[0]
            out.append(f'one mask opening shows {several[1][several[0] == i][0]} nets on the {side} at '
                       f'{package.x0 + x * PX:.1f}, {-(package.y1 - y * PX):.1f}')
    if tolerance:
        copper = {k: layers[k] for k in COPPER}
        out += connections(package, {k: grow(v, EDGE_PX) for k, v in copper.items()}, holes, parts, pins, 'copper 0.042 mm wider: ')[0]
        out += connections(package, {k: ~grow(~v, EDGE_PX) for k, v in copper.items()}, holes, parts, pins, 'copper 0.042 mm narrower: ')[0]
    tabs = sum(str(net).startswith(f'{ref} tab') for ref, _, _, _, net, _ in pads)
    return out, dict(nets=count - tabs, tabs=tabs, pads=len(pads), leaded=len(leaded), holes=len(holes))


def self_test(package, parts, pins):
    """Faults made in the pictures, the hole list or the netlist. Each must be found by name."""
    pad = {(ref, n): (x, y) for ref, n, x, y, _, _ in pads_of(parts, pins)}

    def painted(name, where, value, size=(.1, .1)):
        x, y = package.pixel(*where)
        w, h = round(size[0] / PX), round(size[1] / PX)
        picture = package.layers[name].copy()
        picture[y - h:y + h + 1, x - w:x + w + 1] = value
        return dict(package.layers, **{name: picture})

    def between(a, b):
        return tuple((p + q) / 2 for p, q in zip(pad[a], pad[b]))
    r101 = [pad['R101', n] for n in ('1', '2')]
    tab = next(k for k in pad if k[0] == 'J10' and k[1].startswith('tab'))
    reach = tuple(abs(p - q) / 2 for p, q in zip(pad[tab], pad['J10', '1']))
    swapped = dict(pins)
    swapped['U1', '40'], swapped['U1', '43'] = swapped['U1', '43'], swapped['U1', '40']
    ground = min((h for h in package.holes if h[4] == .3), key=lambda h: abs(h[0] - pad['C119', '2'][0]) + abs(h[1] - pad['C119', '2'][1]))
    faults = [
        ('solder bridge U1.39 to U1.40', dict(layers=painted('F_Cu', between(('U1', '39'), ('U1', '40')), True, (.2, .2))), 'short'),
        ('copper of R101.1 cut off', dict(layers=painted('F_Cu', (r101[0][0], r101[0][1]), False, (.9, .9))), 'R101.1'),
        ('ground via at C119 not drilled', dict(holes=[h for h in package.holes if h is not ground]), 'open: GND'),
        ('no plated holes at all', dict(holes=[]), 'no plated hole at J11.1'),
        ('one hole of J18 missing', dict(holes=[h for h in package.holes if abs(h[0] - pad['J18', '5'][0]) + abs(h[1] - pad['J18', '5'][1]) > .02]), 'no plated hole at J18.5'),
        ('underside mirrored', dict(layers=dict(package.layers, B_Cu=package.layers['B_Cu'][:, ::-1])), 'U14'),
        ('ground plane missing', dict(layers=dict(package.layers, In1_Cu=np.zeros(package.shape, bool))), 'open: GND'),
        ('two pins of U1 swapped in the schematic', dict(pins=swapped), 'short'),
        ('solder mask over U23.3', dict(layers=painted('F_Mask', pad['U23', '3'], False, (1.2, .5))), 'solder mask covers U23.3'),
        ('no mask between U1.39 and U1.40', dict(layers=painted('F_Mask', between(('U1', '39'), ('U1', '40')), True, (.2, .2))), 'one mask opening shows 2 nets'),
        ('mask opening on bare laminate', dict(layers=painted('B_Mask', (142.0, -52.0), True, (.5, .5))), 'mask openings without a pad'),
        ('jack tab touches the contact pad', dict(layers=painted('F_Cu', between(tab, ('J10', '1')), True, reach)), 'J10 tab'),
        ('loose copper', dict(layers=painted('B_Cu', (142.9, -50.2), True, (.1, .1))), 'without a pad'),
    ]
    good = 0
    for name, change, words in faults:
        use = change.pop('pins', pins)
        found = [p for p in check(package, parts, use, tolerance=False, **change)[0] if words in p]
        good += bool(found)
        print(f"{'PASS' if found else 'FAIL'} {name}{': ' + found[0][:110] if found else ''}", flush=True)
    print(f"gerber-netlist-faults {'PASS' if good == len(faults) else 'FAIL'}: {good}/{len(faults)}")
    return good == len(faults)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--zip', type=Path, default=HERE / 'fabrication/A0.8/Neuronic-A0.8-bare-board-review.zip')
    ap.add_argument('--netlist', type=Path, help='KiCad XML netlist of the schematic; made fresh if not given')
    ap.add_argument('--self-test', action='store_true')
    a = ap.parse_args()
    package = Package(a.zip)
    parts, _ = read_board(HERE / 'kicad/neuronic_a08.kicad_pcb')
    _, pins = read_netlist(a.netlist) if a.netlist else fresh_netlist(HERE)
    problems, n = check(package, parts, pins)
    for p in problems[:40]:
        print('FAIL', p)
    print(f"gerber-netlist {'FAIL' if problems else 'PASS'}: {len(problems)} problems; {n['nets']} nets, {n['pads']} pads, "
          f"{n['leaded']} of them leaded, {n['tabs']} free jack tabs, {n['holes']} plated holes; the same with every copper edge 0.042 mm further out or in")
    ok = not problems
    if a.self_test:
        ok = self_test(package, parts, pins) and ok
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
