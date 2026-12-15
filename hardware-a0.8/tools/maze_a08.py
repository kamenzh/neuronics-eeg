"""Clearance-aware route proposals for the guarded A0.8 scratch board.

Based on the A0.7 maze search. The proposal does not write CAD. Its caller
applies selected routes to scratch and gates import on KiCad DRC.
"""
import heapq
import math
from pathlib import Path

import numpy as np
import pcbnew as k

A08 = Path(__file__).resolve().parents[1]
PCB = A08 / 'kicad' / 'neuronic_a08.kicad_pcb'
CLI = 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe'
RES, CLEAR, SAFE, VIA_R, VIA_DRILL_R, HOLE_GAP, EDGE = 0.1, 0.2, 0.03, 0.3, 0.15, 0.25, 0.5
LAYER_COST = {'F.Cu': 1.0, 'B.Cu': 1.0, 'In2.Cu': 1.6}
VIA_COST, TURN45, TURN90 = 12.0, 0.6, 2.0
VIA_MASK_GAP = 0.15   # check 3: via drill edge to any SMD mask opening
DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]


def mm(v):
    return k.ToMM(v)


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
    best = np.full((L, f.ny, f.nx, 9), np.inf)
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
