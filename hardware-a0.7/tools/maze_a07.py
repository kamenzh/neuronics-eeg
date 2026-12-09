#!/usr/bin/env python3
"""Propose a route for one unconnected A0.7 connection with a grid maze search (read-only).

A copy of the A0.6 maze tool. A0.7 changes: paths; proposals are stored in the A0.7 route
format (tools/handroutes-a07.json, "routes" -> name -> items, each item carrying its net and,
for tracks, its width: ["T", net, layer, w, x1, y1, x2, y2], ["V", net, x, y], removals
["R", net, layer, x1, y1, x2, y2] and ["RV", net, x, y]); and a routed via must also meet
check 3 of check_routing_a07.py (drill edge >= 0.15 mm from every SMD mask opening, any net).

Run with KiCad's bundled Python (pcbnew and numpy). The board is never written: the
proposal is stored as a declared route in tools/handroutes-a07.json, and
handroute_a07.py adds it to the board only if full-parity DRC stays clean.

  python maze_a07.py list                 unconnected pairs from full-parity DRC
  python maze_a07.py route INDEX [--name N] [--layers F.Cu,B.Cu,In2.Cu] [--margin MM]
                          [--via-cost C] [--start-via X,Y]

  python maze_a07.py twin X,Y [--name N] [--replace STORED]   parallel via for the via at X,Y
  python maze_a07.py twin X,Y --move [--name N]                move the via at X,Y out of a pad

twin (review L-01): a second via beside an existing one, joined to it by a short stub on
every layer where the original via has a track, so one cracked via barrel cannot
disconnect the copper on either side. The nearest position (0.8-2.5 mm away) that clears
every other net is chosen. --replace STORED also declares the removal of an earlier
stored twin's via and stubs, so a misplaced twin can be re-proposed.

--move (review R-01): a via whose drill lies inside an SMD pad's solder-mask opening lets
solder wick down the barrel. The proposal places a new via outside the opening, adds a stub
from the old position to it on every layer the old via served (track ends and same-net
pads), and declares the removal of the old via. Both twin and move only accept positions
where the new via's whole ring (0.3 mm radius plus 0.05 mm) stays outside every SMD pad's
mask opening, of any net; the board tents vias on both sides, so the via is then fully
covered by mask.

--start-via starts the search from a via placed by hand at X,Y (declared separately in
handroute_a07.py, e.g. an escape from a pad boxed in on F.Cu) instead of the first item
of the pair; --via-cost raises the via penalty to favour fewer layer changes.

The search runs on a 0.1 mm grid over F.Cu, In2.Cu and B.Cu (never In1.Cu, the GND
plane). A grid point is usable for a track if every other net's copper is farther than
half the track width plus the 0.2 mm clearance plus a 0.03 mm discretisation margin;
a via (0.6/0.3 mm) needs 0.5 mm plus the margin on all three layers, 0.25 mm hole to
hole and to every drilled hole, and the 0.5 mm board-edge clearance. Bends and vias
carry penalties so proposals stay short and simple. Zones are ignored: the In2.Cu and
B.Cu GND pours re-flow around new copper when zones are refilled.
"""
import argparse
import heapq
import json
import math
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import pcbnew as k

A07 = Path(__file__).resolve().parents[1]
PCB = A07 / 'kicad' / 'neuronic_a07.kicad_pcb'
STORE = Path(__file__).resolve().parent / 'handroutes-a07.json'
CLI = 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe'
RES, CLEAR, SAFE, VIA_R, VIA_DRILL_R, HOLE_GAP, EDGE = 0.1, 0.2, 0.03, 0.3, 0.15, 0.25, 0.5
LAYER_COST = {'F.Cu': 1.0, 'B.Cu': 1.0, 'In2.Cu': 1.6}
VIA_COST, TURN45, TURN90 = 12.0, 0.6, 2.0
POWER_NETS = {'VBAT', 'VBAT_RAW', 'VBAT_FUSED', 'VBAT_DIODE', 'VBAT_SENSE', 'AVDD_5V', 'DVDD_3V3', 'HOST_3V3',
              'GND'}   # the A0.7 'Power' net class (0.25 mm), as exported to the router
VIA_MASK_GAP = 0.15   # check 3: via drill edge to any SMD mask opening
DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]


def mm(v):
    return k.ToMM(v)


def unconnected():
    with tempfile.TemporaryDirectory() as tmp:
        rep = Path(tmp) / 'drc.json'
        subprocess.run([CLI, 'pcb', 'drc', '--schematic-parity', '--severity-all', '--format', 'json',
                        '-o', str(rep), str(PCB)], capture_output=True, text=True)
        return json.loads(rep.read_text(encoding='utf-8'))['unconnected_items']


def load_store():
    return json.loads(STORE.read_text(encoding='utf-8')) if STORE.exists() else {'routes': {}}


def save_store(full):
    STORE.write_text(json.dumps(full, indent=1) + '\n', encoding='utf-8', newline='\n')


def find_item(b, uuid):
    for t in b.GetTracks():
        if t.m_Uuid.AsString() == uuid:
            return t
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.m_Uuid.AsString() == uuid:
                return p
    raise SystemExit(f'item {uuid} not found')


def copper_layers(b, item, names):
    return [n for n in names if item.IsOnLayer(b.GetLayerID(n))]


def anchors(b, item, names):
    if isinstance(item, k.PAD):
        return [((mm(item.GetPosition().x), mm(item.GetPosition().y)), copper_layers(b, item, names))]
    if isinstance(item, k.PCB_VIA):
        return [((mm(item.GetPosition().x), mm(item.GetPosition().y)), list(names))]
    out = []
    for p in (item.GetStart(), item.GetEnd()):
        # A track end on a via of the same net reaches every layer without a new via.
        on_via = any(isinstance(v, k.PCB_VIA) and v.GetNetname() == item.GetNetname() and
                     v.GetPosition() == p for v in b.GetTracks())
        out.append(((mm(p.x), mm(p.y)), list(names) if on_via else [b.GetLayerName(item.GetLayer())]))
    return out


def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    ll = dx * dx + dy * dy
    t = np.clip(((px - ax) * dx + (py - ay) * dy) / ll, 0, 1) if ll > 0 else 0
    return np.hypot(px - (ax + t * dx), py - (ay + t * dy))


class Field:
    """Distance (mm) from each grid point to the nearest foreign copper, per layer."""

    def __init__(self, x0, y0, nx, ny, names):
        self.x0, self.y0, self.nx, self.ny = x0, y0, nx, ny
        self.names = names
        self.d = {n: np.full((ny, nx), 99.0) for n in names}
        self.hole = np.full((ny, nx), 99.0)  # distance from grid point to nearest hole wall
        self.mask = np.full((ny, nx), 99.0)  # distance to the nearest SMD mask opening (check 3)
        self.reach = VIA_R + CLEAR + SAFE + 0.4

    def window(self, xa, ya, xb, yb):
        i0 = max(0, int(math.floor((xa - self.reach - self.x0) / RES)))
        i1 = min(self.nx, int(math.ceil((xb + self.reach - self.x0) / RES)) + 1)
        j0 = max(0, int(math.floor((ya - self.reach - self.y0) / RES)))
        j1 = min(self.ny, int(math.ceil((yb + self.reach - self.y0) / RES)) + 1)
        if i0 >= i1 or j0 >= j1:
            return None
        xs = self.x0 + RES * np.arange(i0, i1)
        ys = self.y0 + RES * np.arange(j0, j1)
        return (slice(j0, j1), slice(i0, i1)), np.meshgrid(xs, ys)

    def segment(self, layer, a, b_, half):
        w = self.window(min(a[0], b_[0]) - half, min(a[1], b_[1]) - half,
                        max(a[0], b_[0]) + half, max(a[1], b_[1]) + half)
        if w:
            sl, (px, py) = w
            np.minimum(self.d[layer][sl], seg_dist(px, py, a[0], a[1], b_[0], b_[1]) - half, out=self.d[layer][sl])

    def polygon(self, layer, pts, arr=None):
        arr = self.d[layer] if arr is None else arr
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        w = self.window(min(xs), min(ys), max(xs), max(ys))
        if not w:
            return
        sl, (px, py) = w
        dist = np.full(px.shape, 99.0)
        inside = np.zeros(px.shape, bool)
        for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
            dist = np.minimum(dist, seg_dist(px, py, ax, ay, bx, by))
            cross = ((ay > py) != (by > py)) & (px < (bx - ax) * (py - ay) / ((by - ay) or 1e-12) + ax)
            inside ^= cross
        np.minimum(arr[sl], np.where(inside, 0.0, dist), out=arr[sl])

    def drill(self, c, r):
        w = self.window(c[0] - r, c[1] - r, c[0] + r, c[1] + r)
        if w:
            sl, (px, py) = w
            np.minimum(self.hole[sl], np.hypot(px - c[0], py - c[1]) - r, out=self.hole[sl])


def pad_polygon(pad, layer_id):
    ps = k.SHAPE_POLY_SET()
    pad.TransformShapeToPolygon(ps, layer_id, 0, k.FromMM(0.005), k.ERROR_OUTSIDE)
    out = []
    for i in range(ps.OutlineCount()):
        ol = ps.Outline(i)
        out.append([(mm(ol.CPoint(j).x), mm(ol.CPoint(j).y)) for j in range(ol.PointCount())])
    return out


def mask_openings(b, centre, reach=6.0):
    """(pad name, net, copper layer id, pad) for every SMD pad within reach mm of centre."""
    out = []
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if p.GetAttribute() != k.PAD_ATTRIB_SMD:
                continue
            if math.dist((mm(p.GetPosition().x), mm(p.GetPosition().y)), centre) > reach:
                continue
            for lay in (k.F_Cu, k.B_Cu):
                if p.IsOnLayer(lay):
                    out.append((fp.GetReference() + '.' + p.GetNumber(), p.GetNetname(), lay, p))
    return out


def in_opening(pads, q, extra):
    """Name of the first SMD pad whose mask opening, grown by extra mm, contains point q."""
    c = k.VECTOR2I(k.FromMM(q[0]), k.FromMM(q[1]))
    for name, _, lay, p in pads:
        ps = k.SHAPE_POLY_SET()
        p.TransformShapeToPolygon(ps, lay, max(0, p.GetSolderMaskExpansion(lay)) + k.FromMM(extra),
                                  k.FromMM(0.005), k.ERROR_OUTSIDE)
        if ps.Contains(c):
            return name
    return None


def build(b, net, box, names, skip=()):
    x0, y0, x1, y1 = box
    nx, ny = int(round((x1 - x0) / RES)) + 1, int(round((y1 - y0) / RES)) + 1
    f = Field(x0, y0, nx, ny, names)
    lim = (x0 - 2, y0 - 2, x1 + 2, y1 + 2)

    def near(x, y):
        return lim[0] <= x <= lim[2] and lim[1] <= y <= lim[3]
    for t in b.GetTracks():
        same = t.GetNetname() == net
        if isinstance(t, k.PCB_VIA):
            c = (mm(t.GetPosition().x), mm(t.GetPosition().y))
            if not near(*c) or (same and any(math.dist(c, s) < 0.002 for s in skip)):
                continue  # skip: same-net vias this proposal removes
            f.drill(c, mm(t.GetDrillValue()) / 2)
            if not same:
                for n in names:
                    f.segment(n, c, c, mm(t.GetWidth(k.F_Cu)) / 2)
            continue
        if same:
            continue
        a, e = (mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y))
        lay = b.GetLayerName(t.GetLayer())
        if lay in names and (near(*a) or near(*e) or
                             (min(a[0], e[0]) < lim[2] and max(a[0], e[0]) > lim[0] and
                              min(a[1], e[1]) < lim[3] and max(a[1], e[1]) > lim[1])):
            f.segment(lay, a, e, mm(t.GetWidth()) / 2)
    for fp in b.GetFootprints():
        for p in fp.Pads():
            c = (mm(p.GetPosition().x), mm(p.GetPosition().y))
            if not near(*c):
                continue
            if p.GetDrillSizeX() > 0:
                f.drill(c, mm(max(p.GetDrillSizeX(), p.GetDrillSizeY())) / 2)
                if p.GetAttribute() == k.PAD_ATTRIB_NPTH:
                    for n in names:  # copper keeps the hole clearance from an NPTH wall
                        f.segment(n, c, c, mm(max(p.GetDrillSizeX(), p.GetDrillSizeY())) / 2 + HOLE_GAP - CLEAR)
            if p.GetAttribute() == k.PAD_ATTRIB_SMD:
                for lay in (k.F_Cu, k.B_Cu):
                    if p.IsOnLayer(lay):
                        ps = k.SHAPE_POLY_SET()
                        p.TransformShapeToPolygon(ps, lay, max(0, p.GetSolderMaskExpansion(lay)),
                                                  k.FromMM(0.005), k.ERROR_OUTSIDE)
                        for oi in range(ps.OutlineCount()):
                            ol = ps.Outline(oi)
                            f.polygon(None, [(mm(ol.CPoint(j).x), mm(ol.CPoint(j).y))
                                             for j in range(ol.PointCount())], f.mask)
            if p.GetNetname() == net:
                continue
            for n in names:
                lid = b.GetLayerID(n)
                if p.IsOnLayer(lid) and p.FlashLayer(lid):
                    for poly in pad_polygon(p, lid):
                        f.polygon(n, poly)
    bb = b.GetBoardEdgesBoundingBox()
    ex0, ey0, ex1, ey1 = mm(bb.GetLeft()) + 0.025, mm(bb.GetTop()) + 0.025, mm(bb.GetRight()) - 0.025, mm(bb.GetBottom()) - 0.025
    xs = x0 + RES * np.arange(nx)
    ys = y0 + RES * np.arange(ny)
    px, py = np.meshgrid(xs, ys)
    edge = np.minimum.reduce([px - ex0, ex1 - px, py - ey0, ey1 - py]) - (EDGE - CLEAR)
    for n in names:
        np.minimum(f.d[n], edge, out=f.d[n])
    return f


def search(f, start, goal, half, names):
    """A* over (layer, j, i, direction); returns the list of (layer, j, i)."""
    ok = {n: f.d[n] > half + CLEAR + SAFE for n in names}
    via_ok = np.logical_and.reduce([f.d[n] > VIA_R + CLEAR + SAFE for n in names]) & \
        (f.hole > VIA_DRILL_R + HOLE_GAP + SAFE) & (f.mask > VIA_DRILL_R + VIA_MASK_GAP + SAFE)
    L = len(names)
    idx = {n: i for i, n in enumerate(names)}

    def cell(p):
        return int(round((p[1] - f.y0) / RES)), int(round((p[0] - f.x0) / RES))
    (sj, si), (gj, gi) = cell(start[0]), cell(goal[0])
    for (p, lays), (j, i) in ((start, (sj, si)), (goal, (gj, gi))):
        for n in lays:
            ok[n][j, i] = True  # the anchor sits in its own copper
    best = np.full((L, f.ny, f.nx, 9), np.inf, dtype=np.float32)
    prev = {}
    heap = []
    cmin = min(LAYER_COST[n] for n in names)

    def h(j, i):
        dj, di = abs(j - gj), abs(i - gi)
        return cmin * (max(dj, di) + 0.41421356 * min(dj, di))
    for n in start[1]:
        s = (idx[n], sj, si, 8)
        best[s] = 0
        heapq.heappush(heap, (h(sj, si), 0.0, s))
    goal_layers = {idx[n] for n in goal[1]}
    while heap:
        _, g, s = heapq.heappop(heap)
        if g > best[s]:
            continue
        l, j, i, d = s
        if (j, i) == (gj, gi) and l in goal_layers:
            path = [s]
            while path[-1] in prev:
                path.append(prev[path[-1]])
            return [(names[p[0]], p[1], p[2]) for p in reversed(path)]
        lname = names[l]
        for nd, (di, dj) in enumerate(DIRS):
            if d != 8:
                turn = min((nd - d) % 8, (d - nd) % 8)
                if turn > 2:
                    continue
                tc = 0 if turn == 0 else TURN45 if turn == 1 else TURN90
            else:
                tc = 0
            jj, ii = j + dj, i + di
            if not (0 <= jj < f.ny and 0 <= ii < f.nx) or not ok[lname][jj, ii]:
                continue
            if di and dj and not (ok[lname][j, ii] or ok[lname][jj, i]):
                continue
            ng = g + LAYER_COST[lname] * (1.41421356 if di and dj else 1.0) + tc
            t = (l, jj, ii, nd)
            if ng < best[t]:
                best[t] = ng
                prev[t] = s
                heapq.heappush(heap, (ng + h(jj, ii), ng, t))
        if via_ok[j, i]:
            for l2 in range(L):
                if l2 == l or not ok[names[l2]][j, i]:
                    continue
                t = (l2, j, i, 8)
                ng = g + VIA_COST
                if ng < best[t]:
                    best[t] = ng
                    prev[t] = s
                    heapq.heappush(heap, (ng + h(j, i), ng, t))
    return None


def to_items(f, path, start, goal):
    items, pts, layer = [], [], path[0][0]

    def xy(j, i):
        return (round(f.x0 + i * RES, 4), round(f.y0 + j * RES, 4))
    run = [start[0]]
    for n, j, i in path:
        p = xy(j, i)
        if n != layer:
            items.append(('run', layer, run))
            items.append(('via', run[-1]))
            layer, run = n, [run[-1]]
        if p != run[-1]:
            run.append(p)
    if goal[0] != run[-1]:
        if len(run) > 1 and math.dist(goal[0], run[-1]) < 0.75 * RES:
            run[-1] = goal[0]  # snap the last grid point onto the anchor instead of a stub
        else:
            run.append(goal[0])
    items.append(('run', layer, run))
    out = []
    for it in items:
        if it[0] == 'via':
            out.append(['V', it[1][0], it[1][1]])
            continue
        pts = it[2]
        simp = [pts[0]]
        for a, c in zip(pts[1:], pts[2:] + [None]):
            if c is None:
                simp.append(a)
                break
            d1 = (round(a[0] - simp[-1][0], 4), round(a[1] - simp[-1][1], 4))
            d2 = (round(c[0] - a[0], 4), round(c[1] - a[1], 4))
            if abs(d1[0] * d2[1] - d1[1] * d2[0]) > 1e-9 or (d1[0] * d2[0] + d1[1] * d2[1]) < 0:
                simp.append(a)
        for a, c in zip(simp, simp[1:]):
            if a != c:
                out.append(['T', it[1], a[0], a[1], c[0], c[1]])
    return out


def twin(args):
    names = args.layers.split(',')
    px, py = (float(v) for v in args.index.split(','))
    b = k.LoadBoard(str(PCB))
    hits = [v for v in b.GetTracks() if isinstance(v, k.PCB_VIA) and
            math.dist((mm(v.GetPosition().x), mm(v.GetPosition().y)), (px, py)) < 0.002]
    if len(hits) != 1:
        raise SystemExit(f'No single via at {px},{py}')
    v = hits[0]
    net, p = v.GetNetname(), (mm(v.GetPosition().x), mm(v.GetPosition().y))
    full = load_store()
    store = full['routes']
    removals, skip = [], []
    if args.replace:  # undo an earlier stored twin of this via: its via and stubs go
        old = store.get(args.replace)
        if not old or old['net'] != net or math.dist(old['from'], p) > 0.002:
            raise SystemExit(f'{args.replace} is not a stored twin of the via at {p}')
        for it in old['items']:
            if it[0] == 'V':
                removals.append(['RV', net, it[2], it[3]]); skip.append((it[2], it[3]))
            elif it[0] == 'T':
                removals.append(['R', net, it[2], it[4], it[5], it[6], it[7]])

    def removed(t):
        e = [(mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y))]
        return any(r[0] == 'R' and r[2] == b.GetLayerName(t.GetLayer()) and
                   sorted(e) == sorted([(r[3], r[4]), (r[5], r[6])]) for r in removals)
    layers = {b.GetLayerName(t.GetLayer()) for t in b.GetTracks()
              if not isinstance(t, k.PCB_VIA) and t.GetNetname() == net and not removed(t) and
              any(math.dist((mm(e.x), mm(e.y)), p) < 0.002 for e in (t.GetStart(), t.GetEnd()))}
    pads = mask_openings(b, p)
    if args.move:  # the old via also serves any same-net pad its centre sits in
        cp = k.VECTOR2I(k.FromMM(p[0]), k.FromMM(p[1]))
        for _, pnet, lay, pad in pads:
            if pnet == net and pad.HitTest(cp, 0, lay):
                layers.add(b.GetLayerName(lay))
        removals.append(['RV', net, p[0], p[1]]); skip.append(p)
    layers = sorted(layers)
    if len(layers) < (1 if args.move else 2) or not set(layers) <= set(names):
        raise SystemExit(f'Via {p} joins layers {layers}; nothing to {"move" if args.move else "twin"}')
    width = 0.25 if net in POWER_NETS else 0.2
    half = width / 2
    m = args.max_r + 0.5
    f = build(b, net, (p[0] - m, p[1] - m, p[0] + m, p[1] + m), names, skip)

    def d_at(layer, x, y):
        j, i = int(round((y - f.y0) / RES)), int(round((x - f.x0) / RES))
        return f.d[layer][j, i], f.hole[j, i]
    best = None
    for r10 in range(5 if args.move else 8, int(round(args.max_r * 10)) + 1):
        r = r10 / 10
        for a in range(32):
            q = (round(p[0] + r * math.cos(a * math.pi / 16), 4), round(p[1] + r * math.sin(a * math.pi / 16), 4))
            if any(d_at(n, *q)[0] <= VIA_R + CLEAR + SAFE for n in names) or d_at(names[0], *q)[1] <= VIA_DRILL_R + HOLE_GAP + SAFE:
                continue
            if in_opening(pads, q, args.mask_clear):  # review R-01: the via stays under mask
                continue
            steps = max(2, int(r / (RES / 2)))
            if all(d_at(n, p[0] + (q[0] - p[0]) * s_ / steps, p[1] + (q[1] - p[1]) * s_ / steps)[0] > half + CLEAR + SAFE
                   for n in layers for s_ in range(steps + 1)):
                best = q
                break
        if best:
            break
    if not best:
        raise SystemExit(f'No {"move" if args.move else "twin"} position for the via at {p}')
    items = removals + [['V', net, best[0], best[1]]] + \
        [['T', net, n, width, p[0], p[1], best[0], best[1]] for n in layers]
    kind = 'move' if args.move else 'twin'
    name = args.name or f'{kind}_{net}_{p[0]:.2f}_{p[1]:.2f}'
    if name in store:
        raise SystemExit(f'{name} is already stored; pass --name')
    review = 'review R-01' if args.move or args.replace else 'review L-01'
    store[name] = {'net': net, 'width': width, 'from': list(p), 'to': list(best),
                   'source': f'maze_a07.py {kind} ({review}); accepted only through handroute_a07.py DRC guard',
                   'items': items}
    save_store(full)
    print(f'{name}: {kind} via at {best}, {math.dist(p, best):.2f} mm from {p}, stubs on {layers}, '
          f'removes {len(removals)} items')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('action', choices=['list', 'route', 'twin'])
    ap.add_argument('index', nargs='?', help='pair index (route) or X,Y of the via (twin)')
    ap.add_argument('--name')
    ap.add_argument('--layers', default='F.Cu,B.Cu,In2.Cu')
    ap.add_argument('--margin', type=float, default=6.0)
    ap.add_argument('--reverse', action='store_true', help='align the grid to the other end')
    ap.add_argument('--res', type=float, default=RES, help='grid pitch in mm (default 0.1)')
    ap.add_argument('--safe', type=float, default=SAFE, help='extra clearance margin in mm (default 0.03)')
    ap.add_argument('--via-cost', type=float, default=VIA_COST, help='via penalty (default 12)')
    ap.add_argument('--start-via', help='X,Y in mm of a hand-placed escape via to start from')
    ap.add_argument('--start-fcu', help='X,Y in mm of a hand-placed F.Cu stub end to start from')
    ap.add_argument('--width', type=float, help='override track width in mm (e.g. 0.15 for fine-pitch escape)')
    ap.add_argument('--move', action='store_true', help='twin: move the via out of a pad instead (review R-01)')
    ap.add_argument('--replace', help='twin: stored twin of this via whose via and stubs are removed')
    ap.add_argument('--max-r', type=float, default=2.5, help='twin/move: farthest new via position in mm (default 2.5)')
    ap.add_argument('--mask-clear', type=float, default=VIA_R + 0.05,
                    help='twin/move: least distance from via centre to any SMD mask opening (default 0.35, the ring plus 0.05)')
    args = ap.parse_args()
    globals().update(RES=args.res, SAFE=args.safe, VIA_COST=args.via_cost)
    if args.action == 'twin':
        return twin(args)
    args.index = int(args.index) if args.index is not None else None
    pairs = unconnected()
    if args.action == 'list':
        for n, u in enumerate(pairs):
            print(n, ' | '.join(f"{it['description'][:48]} @({it['pos']['x']:.3f},{it['pos']['y']:.3f})" for it in u['items']))
        return
    names = args.layers.split(',')
    b = k.LoadBoard(str(PCB))
    u = pairs[args.index]
    a_item, b_item = (find_item(b, it['uuid']) for it in u['items'][:2])
    net = a_item.GetNetname()
    ends = min(((p, q) for p in anchors(b, a_item, names) for q in anchors(b, b_item, names)),
               key=lambda pq: math.dist(pq[0][0], pq[1][0]))
    start, goal = (ends[1], ends[0]) if args.reverse else ends
    if args.start_via:
        start = (tuple(float(v) for v in args.start_via.split(',')), list(names))
    elif args.start_fcu:
        start = (tuple(float(v) for v in args.start_fcu.split(',')), ['F.Cu'])
    if not start[1] or not goal[1]:
        raise SystemExit('An end is not on a routing layer')
    # Net-class widths as exported to the router (route DSN classes kicad_default 0.2, Power 0.25).
    width = args.width if args.width is not None else (0.25 if net in POWER_NETS else 0.2)
    half = width / 2
    m = args.margin
    x0 = start[0][0] - RES * math.ceil((start[0][0] - min(start[0][0], goal[0][0]) + m) / RES)
    y0 = start[0][1] - RES * math.ceil((start[0][1] - min(start[0][1], goal[0][1]) + m) / RES)
    x1 = max(start[0][0], goal[0][0]) + m
    y1 = max(start[0][1], goal[0][1]) + m
    f = build(b, net, (x0, y0, x1, y1), names)
    path = search(f, start, goal, half, names)
    if not path:
        raise SystemExit(f'No path for {net} {start} -> {goal} within {m} mm margin')
    items = [['T', net, it[1], width, *it[2:]] if it[0] == 'T' else ['V', net, *it[1:]]
             for it in to_items(f, path, start, goal)]
    name = args.name or f'maze_{net}_{args.index}'
    full = load_store()
    if name in full['routes']:
        raise SystemExit(f'{name} is already stored; pass --name')
    full['routes'][name] = {'net': net, 'width': width, 'from': list(start[0]), 'to': list(goal[0]),
                            'source': 'maze_a07.py proposal; accepted only through handroute_a07.py DRC guard',
                            'items': items}
    save_store(full)
    print(f'{name}: {net} w{width} {len(items)} items, '
          f'{sum(1 for it in items if it[0] == "V")} vias, layers {sorted({it[2] for it in items if it[0] == "T"})}')
    for it in items:
        print('  ', it)


if __name__ == '__main__':
    main()
