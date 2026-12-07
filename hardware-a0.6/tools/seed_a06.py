#!/usr/bin/env python3
"""Seed deliberate A0.6 copper on the unrouted placement board before autorouting.

Run with KiCad's bundled Python. Refuses to run if the board already carries any
track or via, so it can never overwrite routed copper. What it adds, following the
A0.3/A0.5 practice of seeding critical copper by hand (hardware/routing/a0_3):

  1. Shared electrode reference bus (A0.5 pattern): for each ADC, a 0.15 mm F.Cu
     stub from every INxN pad (pins 5, 7, ..., 15) inward under the package to a
     via 3.6 mm from the package centre, and a 0.2 mm B.Cu bus joining the vias.
     The alternating P/N pins cannot be joined on the outer side without crossing
     the INxP escapes.
  2. A B.Cu trunk joining the U1 and U6 buses, with a branch and via to C9/C15,
     so REF_FILTERED is one deliberate line instead of a router meander.
  3. The four AVDD-tied pins 1-4 of each ADS1299-6 (IN8N/IN8P/IN7N/IN7P, SBAS499C
     p.6 note 2) joined along their pad centres.
  4. The A0.5 ADC power cluster copper, reused read-only from the saved A0.5 board:
     U1, C24-C42, R30 and R36 sit at the same coordinates on A0.6, and U6 with
     C124-C142, R130 and R136 sits exactly 70 mm lower. Tracks and vias of AVDD_5V,
     DVDD_3V3, GND, VCAP1-4 and VREFP lying wholly inside the cluster are copied
     (VCAP/VREFP renamed with _U6 for the lower copy). Every copied item must land on
     same-net A0.6 pads, clear all other copper by 0.2 mm, and not dangle; others are
     dropped. This keeps A0.5's reviewed AVDD star, VCAP and ground fanout.
  5. GND via fanout: every SMD GND pad not yet connected gets a 0.25 mm stub and a
     0.6/0.3 mm via to the In1 plane at the first position that clears all other
     copper by 0.2 mm, holes by 0.25 mm and the edge by 0.5 mm.

Everything else is left to Freerouting through tools/route_a06.py.
"""
from pathlib import Path

import pcbnew as k

A06 = Path(__file__).resolve().parents[1]
PCB = A06 / 'kicad' / 'neuronic_a06.kicad_pcb'
A05 = A06.parent / 'hardware' / 'kicad' / 'neuronic.kicad_pcb'  # read only, never saved
CLUSTER = ['U1', 'R30', 'R36'] + [f'C{n}' for n in range(24, 43)]
CLUSTER_NETS = ['AVDD_5V', 'DVDD_3V3', 'GND', 'VCAP1', 'VCAP2', 'VCAP3', 'VCAP4', 'VREFP']
CLEAR, HOLE_GAP, EDGE = 0.2, 0.25, 0.5
OUTLINE = (50.0, 51.0, 140.0, 193.0)
VIA_X_OFFSET = -3.6  # mm from the ADC centre, under the package body (A0.5: 96.4 for U1 at x = 100)


def mm(v):
    return k.FromMM(v)


def track(b, net, layer, a, c, width):
    t = k.PCB_TRACK(b)
    t.SetStart(k.VECTOR2I(mm(a[0]), mm(a[1]))); t.SetEnd(k.VECTOR2I(mm(c[0]), mm(c[1])))
    t.SetLayer(layer); t.SetWidth(mm(width)); t.SetNet(net); t.SetLocked(True)  # exported as protected
    b.Add(t)


def via(b, net, xy):
    v = k.PCB_VIA(b)
    v.SetPosition(k.VECTOR2I(mm(xy[0]), mm(xy[1])))
    v.SetWidth(mm(0.6)); v.SetDrill(mm(0.3)); v.SetLayerPair(k.F_Cu, k.B_Cu); v.SetNet(net); v.SetLocked(True)
    b.Add(v)


def pad_xy(fp, number, net):
    p = fp.FindPadByNumber(str(number))
    if p is None or p.GetNetname() != net:
        raise ValueError(f'{fp.GetReference()} pad {number} is not on {net}')
    return k.ToMM(p.GetPosition().x), k.ToMM(p.GetPosition().y)


def copper_items(b):
    """(item, layers, net) for every pad, track and via on the board."""
    out = []
    for f in b.GetFootprints():
        for p in f.Pads():
            out.append((p, [l for l in (k.F_Cu, k.In1_Cu, k.In2_Cu, k.B_Cu) if p.IsOnLayer(l)], p.GetNetname()))
    for t in b.GetTracks():
        layers = [k.F_Cu, k.In1_Cu, k.In2_Cu, k.B_Cu] if isinstance(t, k.PCB_VIA) else [t.GetLayer()]
        out.append((t, layers, t.GetNetname()))
    return out


def clashes(items, shape, layers, netname, skip=()):
    for it, ils, n in items:
        if n == netname or it in skip:
            continue
        for l in layers:
            if l in ils and it.GetEffectiveShape(l).Collide(shape, mm(CLEAR)):
                return it
    return None


def holes(b):
    out = []
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.GetDrillSizeX() > 0:
                out.append((p.GetPosition(), max(p.GetDrillSizeX(), p.GetDrillSizeY()) / 2))
    for t in b.GetTracks():
        if isinstance(t, k.PCB_VIA):
            out.append((t.GetPosition(), t.GetDrillValue() / 2))
    return out


def via_ok(b, items, xy, netname, skip=()):
    x, y = xy
    if not (OUTLINE[0] + EDGE + 0.3 <= x <= OUTLINE[2] - EDGE - 0.3 and OUTLINE[1] + EDGE + 0.3 <= y <= OUTLINE[3] - EDGE - 0.3):
        return False
    c = k.VECTOR2I(mm(x), mm(y))
    for pos, r in holes(b):
        if (pos - c).EuclideanNorm() < r + mm(0.15) + mm(HOLE_GAP):
            return False
    return clashes(items, k.SHAPE_CIRCLE(c, mm(0.3)), [k.F_Cu, k.In2_Cu, k.B_Cu], netname, skip) is None


def reuse_a05_cluster(b):
    a5 = k.LoadBoard(str(A05))
    fps5 = {f.GetReference(): f for f in a5.GetFootprints()}
    xs, ys = [], []
    for ref in CLUSTER:  # union of the cluster's pad extents, plus 1 mm
        for pad in fps5[ref].Pads():
            bb = pad.GetBoundingBox()
            xs += [bb.GetX(), bb.GetRight()]; ys += [bb.GetY(), bb.GetBottom()]
    x0, x1, y0, y1 = min(xs) - mm(1.0), max(xs) + mm(1.0), min(ys) - mm(1.0), max(ys) + mm(1.0)

    def inside(p):
        return x0 <= p.x <= x1 and y0 <= p.y <= y1
    src = [t for t in a5.GetTracks() if t.GetNetname() in CLUSTER_NETS and
           (inside(t.GetPosition()) if isinstance(t, k.PCB_VIA) else inside(t.GetStart()) and inside(t.GetEnd()))]
    added = []
    for dy, suffix in ((0, ''), (70, '_U6')):
        for t in src:
            name = t.GetNetname()
            name = name + suffix if suffix and name.startswith(('VCAP', 'VREFP')) else name
            net = b.FindNet(name)
            if net is None:
                raise ValueError(f'A0.6 has no net {name}')
            off = k.VECTOR2I(0, mm(dy))
            if isinstance(t, k.PCB_VIA):
                n = k.PCB_VIA(b); n.SetPosition(t.GetPosition() + off); n.SetWidth(t.GetWidth(k.F_Cu))
                n.SetDrill(t.GetDrillValue()); n.SetLayerPair(k.F_Cu, k.B_Cu)
            else:
                n = k.PCB_TRACK(b); n.SetStart(t.GetStart() + off); n.SetEnd(t.GetEnd() + off)
                n.SetLayer(t.GetLayer()); n.SetWidth(t.GetWidth())
            n.SetNet(net); n.SetLocked(True); b.Add(n); added.append(n)
    # Drop copies that clash with A0.6 copper of another net, or that land on a pad of another net.
    items = copper_items(b)
    dropped = 0
    for n in list(added):
        layers = [k.F_Cu, k.In2_Cu, k.B_Cu] if isinstance(n, k.PCB_VIA) else [n.GetLayer()]
        if n.GetLayer() == k.In1_Cu and not isinstance(n, k.PCB_VIA):
            bad = True
        else:
            bad = clashes(items, n.GetEffectiveShape(layers[0]) if not isinstance(n, k.PCB_VIA) else
                          k.SHAPE_CIRCLE(n.GetPosition(), n.GetWidth(k.F_Cu) // 2), layers, n.GetNetname()) is not None
        if bad:
            b.Remove(n); added.remove(n); dropped += 1
            items = [i for i in items if i[0] is not n]
    # Remove copies that dangle (KiCad connectivity, with the In1 GND plane filled), until stable.
    changed = True
    while changed:
        changed = False
        k.ZONE_FILLER(b).Fill(b.Zones())
        b.BuildConnectivity()
        c = b.GetConnectivity()
        for n in list(added):
            if isinstance(n, k.PCB_VIA):
                bad = len(c.GetConnectedItems(n)) < 2
            else:
                bad = c.TestTrackEndpointDangling(n, False)
            if bad:
                b.Remove(n); added.remove(n); dropped += 1; changed = True
    return len(added), dropped


def gnd_fanout(b):
    gnd = b.FindNet('GND')
    items = copper_items(b)
    b.BuildConnectivity()
    conn = b.GetConnectivity()
    tracks = []
    added = failed = 0
    misses = []
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.GetNetname() != 'GND' or p.GetDrillSizeX() > 0 or not p.IsOnLayer(k.F_Cu):
                continue
            if any(isinstance(i, (k.PCB_TRACK, k.PCB_VIA)) for i in conn.GetConnectedItems(p)):
                continue
            cx, cy = k.ToMM(p.GetPosition().x), k.ToMM(p.GetPosition().y)
            bb = p.GetBoundingBox()
            hx, hy = k.ToMM(bb.GetWidth()) / 2, k.ToMM(bb.GetHeight()) / 2
            done = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1), (-1, 1), (1, 1)):
                for extra in (0.55, 0.75, 1.0, 1.3):
                    vx = cx + dx * (hx + extra) if dx else cx
                    vy = cy + dy * (hy + extra) if dy else cy
                    if not via_ok(b, items, (vx, vy), 'GND'):
                        continue
                    t = k.PCB_TRACK(b)
                    t.SetStart(p.GetPosition()); t.SetEnd(k.VECTOR2I(mm(vx), mm(vy)))
                    t.SetLayer(k.F_Cu); t.SetWidth(mm(0.25)); t.SetNet(gnd)
                    if clashes(items, t.GetEffectiveShape(k.F_Cu), [k.F_Cu], 'GND') is not None:
                        continue
                    t.SetLocked(True); b.Add(t)
                    v = k.PCB_VIA(b); v.SetPosition(t.GetEnd()); v.SetWidth(mm(0.6)); v.SetDrill(mm(0.3))
                    v.SetLayerPair(k.F_Cu, k.B_Cu); v.SetNet(gnd); v.SetLocked(True); b.Add(v)
                    items += [(t, [k.F_Cu], 'GND'), (v, [k.F_Cu, k.In1_Cu, k.In2_Cu, k.B_Cu], 'GND')]
                    tracks += [t, v]
                    added += 1; done = True
                    break
                if done:
                    break
            if not done:
                failed += 1; misses.append(f'{f.GetReference()}.{p.GetNumber()}')
    return added, failed, misses


def main():
    b = k.LoadBoard(str(PCB))
    if len(b.GetTracks()):
        raise SystemExit('Board already has tracks or vias; seeding refused (never overwrite routed copper).')
    fps = {f.GetReference(): f for f in b.GetFootprints()}
    net = {n: b.FindNet(n) for n in ('REF_FILTERED', 'AVDD_5V')}
    bus = {}
    for ref in ('U1', 'U6'):
        fp = fps[ref]
        cx = k.ToMM(fp.GetPosition().x)
        vx = round(cx + VIA_X_OFFSET, 3)
        ys = []
        for pin in (5, 7, 9, 11, 13, 15):
            x, y = pad_xy(fp, pin, 'REF_FILTERED')
            if x >= cx:
                raise ValueError(f'{ref} pin {pin} is not on the left side')
            track(b, net['REF_FILTERED'], k.F_Cu, (x, y), (vx, y), 0.15)
            via(b, net['REF_FILTERED'], (vx, y))
            ys.append(y)
        track(b, net['REF_FILTERED'], k.B_Cu, (vx, min(ys)), (vx, max(ys)), 0.2)
        bus[ref] = (vx, min(ys), max(ys))
        avdd = [pad_xy(fp, pin, 'AVDD_5V') for pin in (1, 2, 3, 4)]
        track(b, net['AVDD_5V'], k.F_Cu, avdd[0], avdd[-1], 0.15)
    (x1, _, y1_bottom), (x6, y6_top, _) = bus['U1'], bus['U6']
    if abs(x1 - x6) > 1e-6:
        raise ValueError('ADC buses are not aligned; trunk would need a jog')
    track(b, net['REF_FILTERED'], k.B_Cu, (x1, y1_bottom), (x6, y6_top), 0.2)
    # Branch to C9 pad 1 (REF side, left pad): B.Cu west at the C9 row, via 1.0 mm east of C9,
    # then F.Cu between the C9 pads is avoided by entering C9 pad 1 from below via C15 pad 1.
    c9 = pad_xy(fps['C9'], 1, 'REF_FILTERED')
    c15 = pad_xy(fps['C15'], 1, 'REF_FILTERED')
    branch_y = round((c9[1] + c15[1]) / 2, 3)
    vxy = (round(c9[0] + 0.0, 3), branch_y)
    track(b, net['REF_FILTERED'], k.B_Cu, (x1, branch_y), vxy, 0.2)
    via(b, net['REF_FILTERED'], vxy)
    track(b, net['REF_FILTERED'], k.F_Cu, vxy, c9, 0.2)
    track(b, net['REF_FILTERED'], k.F_Cu, vxy, c15, 0.2)
    kept, dropped = reuse_a05_cluster(b)
    fan, failed, misses = gnd_fanout(b)
    b.BuildConnectivity()
    k.SaveBoard(str(PCB), b)
    n = len(b.GetTracks())
    print(f'Seeded {n} items: REF buses at x = {x1} mm, trunk, C9/C15 branch at y = {branch_y} mm, AVDD pins 1-4; '
          f'A0.5 cluster copper {kept} kept, {dropped} dropped; GND fanout {fan} vias, {failed} pads left to the router '
          f'{misses}.')


if __name__ == '__main__':
    main()
