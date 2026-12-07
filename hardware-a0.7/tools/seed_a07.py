#!/usr/bin/env python3
"""Propose seeded copper for the A0.7 board (run with KiCad's bundled Python).

Read-only for both boards: it writes only proposals into tools/handroutes-a07.json, which
handroute_a07.py adds to the board through its DRC guard ("add NAME").

  python seed_a07.py a06-copy     Reuse A0.6 copper where A0.7 kept A0.6's placement.
  python seed_a07.py gnd-fanout   A 0.25 mm stub and a 0.6/0.3 mm via to the In1 plane for every
                                  GND SMD pad on F.Cu that has no track yet.

a06-copy. A0.7's U1 half is A0.6's U1 half moved +8 mm in y: U1, the input chains (jacks, the
two 100 k resistors, BAV199 clamps, 470 pF capacitors), the U1 power cluster, U2, D10, SW1 and
more sit at the same place relative to U1 with the same rotation (the parts are listed in the
proposal). The saved, reviewed A0.6 copper (hardware-a0.6/kicad/neuronic_a06.kicad_pcb, never
written) is shifted by the U1 offset and filtered:
  1. Net by contact. Each shifted track or via takes the A0.7 net of the pads it touches on parts
     in A0.6 positions (touching a pad of any other part drops it);
     items touching no pad take the net of touching items, spreading along A0.6 copper of the
     same A0.6 net. An item reached by two different A0.7 nets is dropped (A0.6's shared
     REF_FILTERED bus is split this way: under U1 it becomes REF_MOD). REF_FILTERED itself is
     never copied: A0.7 check 1 forbids vias on it, so it is routed by hand.
  2. Inside the board outline less 0.5 mm, and nothing on In1.Cu.
  3. Clearance: every item keeps 0.2 mm from A0.7 pads of any other net (or none), vias keep
     0.25 mm from every drilled hole.
  4. No dangling: a track end must touch a same-net pad or a kept item; a via must touch two
     (a GND via one: the In1 plane). Repeated until stable.
  5. KiCad's connectivity on in-memory copies of the A0.7 board (never saved): tracks KiCad
     reports dangling and vias that join copper on fewer than two layers are dropped, until stable.
Everything else is left to the router (route_a07.py) and to declared hand routes.
"""
import collections
import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path

import pcbnew as k

A07 = Path(__file__).resolve().parents[1]
ROOT = A07.parent
PCB = A07 / 'kicad' / 'neuronic_a07.kicad_pcb'
A06 = ROOT / 'hardware-a0.6' / 'kicad' / 'neuronic_a06.kicad_pcb'   # read only, never saved
STORE = Path(__file__).resolve().parent / 'handroutes-a07.json'
CLEAR, HOLE_GAP, EDGE = 0.2, 0.25, 0.5
NOT_COPIED = {'REF_FILTERED'}
mm = k.ToMM


def fmm(v):
    return k.FromMM(v)


def r4(v):
    return round(v, 4)


def load_store():
    if STORE.exists():
        return json.loads(STORE.read_text(encoding='utf-8'))
    return {'note': 'Copper proposals for handroute_a07.py (added only through its DRC guard). '
                    'Items: ["T", net, layer, width, x1, y1, x2, y2], ["V", net, x, y], '
                    '["R", net, layer, x1, y1, x2, y2], ["RV", net, x, y].', 'routes': {}}


def save_store(store):
    STORE.write_text(json.dumps(store, indent=1) + '\n', encoding='utf-8', newline='\n')


def same_parts(b6, b7):
    f6 = {f.GetReference(): f for f in b6.GetFootprints()}
    f7 = {f.GetReference(): f for f in b7.GetFootprints()}
    u6, u7 = f6['U1'].GetPosition(), f7['U1'].GetPosition()
    off = u7 - u6
    same = []
    for r, f in f7.items():
        g = f6.get(r)
        if g is None or g.GetFPID().GetLibItemName() != f.GetFPID().GetLibItemName():
            continue
        if (g.GetPosition() + off - f.GetPosition()).EuclideanNorm() <= 5000 and \
                abs(g.GetOrientationDegrees() - f.GetOrientationDegrees()) < 0.01:
            same.append(r)
    return off, sorted(same, key=lambda r: (r.rstrip('0123456789'), int(r[len(r.rstrip('0123456789')):] or 0)))


def a06_copy():
    b7 = k.LoadBoard(str(PCB))
    if len(b7.GetTracks()):
        raise SystemExit('The A0.7 board already has tracks or vias; propose a06-copy only on the unrouted board')
    b6 = k.LoadBoard(str(A06))
    off, same = same_parts(b6, b7)
    ox, oy = mm(off.x), mm(off.y)
    outline = b7.GetBoardEdgesBoundingBox()
    bx0, by0 = mm(outline.GetLeft()) + EDGE, mm(outline.GetTop()) + EDGE
    bx1, by1 = mm(outline.GetRight()) - EDGE, mm(outline.GetBottom()) - EDGE

    # shifted A0.6 items as unattached A0.7 objects (never added to the board)
    items = []
    for t in b6.GetTracks():
        if isinstance(t, k.PCB_VIA):
            n = k.PCB_VIA(b7)
            n.SetPosition(t.GetPosition() + off); n.SetWidth(t.GetWidth(k.F_Cu)); n.SetDrill(t.GetDrillValue())
            n.SetLayerPair(k.F_Cu, k.B_Cu)
            pts = [(mm(n.GetPosition().x), mm(n.GetPosition().y))]
            r = mm(n.GetWidth(k.F_Cu)) / 2
        else:
            if t.GetLayer() == k.In1_Cu:
                continue
            n = k.PCB_TRACK(b7)
            n.SetStart(t.GetStart() + off); n.SetEnd(t.GetEnd() + off); n.SetLayer(t.GetLayer()); n.SetWidth(t.GetWidth())
            pts = [(mm(n.GetStart().x), mm(n.GetStart().y)), (mm(n.GetEnd().x), mm(n.GetEnd().y))]
            r = mm(n.GetWidth()) / 2
        if all(bx0 + r <= x <= bx1 - r and by0 + r <= y <= by1 - r for x, y in pts):
            items.append({'obj': n, 'net6': t.GetNetname(), 'via': isinstance(t, k.PCB_VIA), 'pts': pts, 'r': r,
                          'layers': ({k.F_Cu, k.In1_Cu, k.In2_Cu, k.B_Cu} if isinstance(t, k.PCB_VIA) else {t.GetLayer()})})

    def shape(it, layer):
        return it['obj'].GetEffectiveShape(layer)

    def seg_dist(p, a, c):
        dx, dy = c[0] - a[0], c[1] - a[1]
        ll = dx * dx + dy * dy
        t = 0 if ll == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / ll))
        return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)

    def on_item(p, it):
        if it['via']:
            return math.dist(p, it['pts'][0]) <= it['r'] + 1e-4
        return seg_dist(p, it['pts'][0], it['pts'][1]) <= it['r'] + 1e-4

    def bbox(it, grow):
        xs, ys = [p[0] for p in it['pts']], [p[1] for p in it['pts']]
        return (min(xs) - it['r'] - grow, min(ys) - it['r'] - grow, max(xs) + it['r'] + grow, max(ys) + it['r'] + grow)

    def boxes_meet(a, c):
        return a[0] <= c[2] and c[0] <= a[2] and a[1] <= c[3] and c[1] <= a[3]

    pads7 = []
    for f in b7.GetFootprints():
        for p in f.Pads():
            bb = p.GetBoundingBox()
            pads7.append({'pad': p, 'net': p.GetNetname(), 'same': f.GetReference() in same, 'box': (mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())),
                          'layers': {l for l in (k.F_Cu, k.In1_Cu, k.In2_Cu, k.B_Cu) if p.IsOnLayer(l)},
                          'hole': max(mm(p.GetDrillSizeX()), mm(p.GetDrillSizeY())) / 2})

    # 1. direct pad contact
    for it in items:
        it['touch'], it['clash'] = set(), False
        bx = bbox(it, CLEAR + 0.05)
        for pd in pads7:
            if not boxes_meet(bx, pd['box']):
                continue
            shared = it['layers'] & pd['layers']
            for l in shared:
                if pd['pad'].GetEffectiveShape(l).Collide(shape(it, l), 0):
                    if pd['net'] and pd['same']:
                        it['touch'].add(pd['net'])
                    else:          # a pad of a part A0.7 moved, or a pad with no net
                        it['clash'] = True
                    break
            if it['via'] and pd['hole'] > 0:
                c = it['obj'].GetPosition()
                if (pd['pad'].GetPosition() - c).EuclideanNorm() < fmm(pd['hole'] + it['obj'].GetDrillValue() / 2e6 + HOLE_GAP):
                    it['clash'] = True
    # A0.6 adjacency (same A0.6 net, touching copper)
    grid = collections.defaultdict(list)
    for i, it in enumerate(items):
        x0, y0, x1, y1 = bbox(it, 0.01)
        for gx in range(int(x0), int(x1) + 1):
            for gy in range(int(y0), int(y1) + 1):
                grid[(gx, gy)].append(i)
    adj = collections.defaultdict(set)
    for cell in grid.values():
        for a in cell:
            for c in cell:
                if a < c and items[a]['net6'] == items[c]['net6'] and c not in adj[a] and items[a]['layers'] & items[c]['layers']:
                    l = next(iter(items[a]['layers'] & items[c]['layers']))
                    if shape(items[a], l).Collide(shape(items[c], l), 0):
                        adj[a].add(c); adj[c].add(a)
    # spread nets from pad contacts; conflicts drop the item
    net7 = {}
    queue = collections.deque()
    for i, it in enumerate(items):
        if len(it['touch']) == 1:
            net7[i] = next(iter(it['touch'])); queue.append(i)
        elif len(it['touch']) > 1:
            net7[i] = None
    while queue:
        i = queue.popleft()
        for j in adj[i]:
            if j not in net7:
                net7[j] = net7[i]; queue.append(j)
            elif net7[j] is not None and net7[j] != net7[i] and not items[j]['touch']:
                net7[j] = None
    keep = {i for i, n in net7.items() if n and n not in NOT_COPIED and not items[i]['clash']}
    # 3. clearance to other-net A0.7 pads
    for i in list(keep):
        it = items[i]
        bx = bbox(it, CLEAR + 0.05)
        for pd in pads7:
            if pd['net'] == net7[i] or not boxes_meet(bx, pd['box']):
                continue
            if any(pd['pad'].GetEffectiveShape(l).Collide(shape(it, l), fmm(CLEAR) - 1) for l in it['layers'] & pd['layers']):
                keep.discard(i)
                break
    # 4. dangling removal
    changed = True
    while changed:
        changed = False
        for i in sorted(keep):
            it = items[i]
            same_pads = [pd for pd in pads7 if pd['same'] and pd['net'] == net7[i] and boxes_meet(bbox(it, 0.01), pd['box'])]
            nbrs = [j for j in adj[i] if j in keep and net7[j] == net7[i]]
            if it['via']:
                contacts = len(nbrs) + sum(1 for pd in same_pads
                                           if any(pd['pad'].GetEffectiveShape(l).Collide(shape(it, l), 0) for l in pd['layers']))
                ok = contacts >= (1 if net7[i] == 'GND' else 2)
            else:
                ok = True
                lay = it['obj'].GetLayer()
                ends = []
                for p in it['pts']:
                    v = k.VECTOR2I(fmm(p[0]), fmm(p[1]))
                    hits = {('pad', id(pd)) for pd in same_pads if lay in pd['layers'] and pd['pad'].HitTest(v)}
                    hits |= {('item', j) for j in nbrs if lay in items[j]['layers'] and on_item(p, items[j])}
                    ends.append(hits)
                    ok &= bool(hits)
                # a stub lying inside one pad, touching nothing else, joins nothing
                if ok and len(ends[0] | ends[1]) == 1 and next(iter(ends[0]))[0] == 'pad':
                    ok = False
            if not ok:
                keep.discard(i); changed = True
    # 5. KiCad's own connectivity on fresh in-memory copies of the board (never saved): drop
    # tracks KiCad reports dangling and vias joining copper on fewer than two layers, until stable.
    def kicad_dangling(kept):
        bb = k.LoadBoard(str(PCB))
        k.ZONE_FILLER(bb).Fill(bb.Zones())
        made = {}
        for i in kept:
            it, o = items[i], items[i]['obj']
            if it['via']:
                n = k.PCB_VIA(bb); n.SetPosition(o.GetPosition()); n.SetWidth(o.GetWidth(k.F_Cu))
                n.SetDrill(o.GetDrillValue()); n.SetLayerPair(k.F_Cu, k.B_Cu)
            else:
                n = k.PCB_TRACK(bb); n.SetStart(o.GetStart()); n.SetEnd(o.GetEnd()); n.SetLayer(o.GetLayer())
                n.SetWidth(o.GetWidth())
            n.SetNet(bb.FindNet(net7[i])); bb.Add(n); made[i] = n
        k.ZONE_FILLER(bb).Fill(bb.Zones())
        bb.BuildConnectivity()
        c = bb.GetConnectivity()
        bad = set()
        for i, n in made.items():
            if items[i]['via']:
                layers = set()
                for j, m in made.items():
                    if j != i and not items[j]['via'] and net7[j] == net7[i] and on_item(items[j]['pts'][0], items[i]) or                             j != i and not items[j]['via'] and net7[j] == net7[i] and on_item(items[j]['pts'][1], items[i]):
                        layers.add(m.GetLayer())
                for pd in pads7:
                    if pd['net'] == net7[i] and pd['pad'].HitTest(n.GetPosition()):
                        layers |= pd['layers']
                if net7[i] == 'GND':
                    layers |= {k.In1_Cu, k.In2_Cu}
                if len(layers) < 2:
                    bad.add(i)
            elif c.TestTrackEndpointDangling(n, False):
                bad.add(i)
        return bad
    for _ in range(20):
        bad = kicad_dangling(keep)
        if not bad:
            break
        keep -= bad
    else:
        raise SystemExit('dangling clean-up did not converge')
    out = []
    for i in sorted(keep, key=lambda i: (net7[i], items[i]['via'], items[i]['pts'])):
        it = items[i]
        if it['via']:
            out.append(['V', net7[i], r4(it['pts'][0][0]), r4(it['pts'][0][1])])
        else:
            o = it['obj']
            out.append(['T', net7[i], b7.GetLayerName(o.GetLayer()), r4(mm(o.GetWidth())),
                        r4(it['pts'][0][0]), r4(it['pts'][0][1]), r4(it['pts'][1][0]), r4(it['pts'][1][1])])
    blob = subprocess.run(['git', '-C', str(ROOT), 'rev-parse', 'HEAD:hardware-a0.6/kicad/neuronic_a06.kicad_pcb'],
                          capture_output=True, text=True).stdout.strip()
    store = load_store()
    store['routes']['a06_copy'] = {
        'source': f'seed_a07.py a06-copy: hardware-a0.6/kicad/neuronic_a06.kicad_pcb (git blob {blob}, sha256 '
                  f'{hashlib.sha256(A06.read_bytes()).hexdigest()}) shifted by ({ox:+.3f}, {oy:+.3f}) mm',
        'same_parts': same, 'items': out}
    save_store(store)
    nets = collections.Counter(it[1] for it in out)
    print(f'a06_copy: {len(out)} items kept of {len(items)} shifted A0.6 items on board '
          f'({sum(1 for it in out if it[0] == "V")} vias) for {len(same)} parts in A0.6 positions; '
          f'nets {dict(nets.most_common())}')


def gnd_fanout():
    b = k.LoadBoard(str(PCB))
    b.BuildConnectivity()
    conn = b.GetConnectivity()
    gnd_items = []
    copper = []
    for f in b.GetFootprints():
        for p in f.Pads():
            copper.append((p, {l for l in (k.F_Cu, k.In2_Cu, k.B_Cu) if p.IsOnLayer(l)}, p.GetNetname()))
    for t in b.GetTracks():
        copper.append((t, {k.F_Cu, k.In2_Cu, k.B_Cu} if isinstance(t, k.PCB_VIA) else {t.GetLayer()}, t.GetNetname()))
    holes = [(p.GetPosition(), max(p.GetDrillSizeX(), p.GetDrillSizeY()) / 2) for f in b.GetFootprints() for p in f.Pads()
             if p.GetDrillSizeX() > 0] + [(t.GetPosition(), t.GetDrillValue() / 2) for t in b.GetTracks() if isinstance(t, k.PCB_VIA)]
    smd_masks = [(p, l) for f in b.GetFootprints() for p in f.Pads() if p.GetAttribute() == k.PAD_ATTRIB_SMD
                 for l in (k.F_Cu, k.B_Cu) if p.IsOnLayer(l)]
    ob = b.GetBoardEdgesBoundingBox()

    def clash(shape, layers, skip=None):
        for it, ils, n in copper:
            if n == 'GND' or it is skip:
                continue
            if layers & ils and any(it.GetEffectiveShape(l).Collide(shape, fmm(CLEAR)) for l in layers & ils):
                return True
        return False

    def via_ok(c):
        x, y = mm(c.x), mm(c.y)
        if not (mm(ob.GetLeft()) + EDGE + 0.3 <= x <= mm(ob.GetRight()) - EDGE - 0.3 and
                mm(ob.GetTop()) + EDGE + 0.3 <= y <= mm(ob.GetBottom()) - EDGE - 0.3):
            return False
        if any((pos - c).EuclideanNorm() < r + fmm(0.15 + HOLE_GAP) for pos, r in holes):
            return False
        for p, l in smd_masks:   # check 3: drill edge >= 0.15 mm (plus 0.03 margin) from every mask opening
            if (p.GetPosition() - c).EuclideanNorm() > fmm(5):
                continue
            ps = k.SHAPE_POLY_SET()
            p.TransformShapeToPolygon(ps, l, max(0, p.GetSolderMaskExpansion(l)) + fmm(0.15 + 0.15 + 0.03),
                                      fmm(0.002), k.ERROR_OUTSIDE)
            if ps.Contains(c):
                return False
        return not clash(k.SHAPE_CIRCLE(c, fmm(0.3)), {k.F_Cu, k.In2_Cu, k.B_Cu})

    out, misses = [], []
    for f in sorted(b.GetFootprints(), key=lambda f: f.GetReference()):
        for p in f.Pads():
            if p.GetNetname() != 'GND' or p.GetAttribute() != k.PAD_ATTRIB_SMD or not p.IsOnLayer(k.F_Cu):
                continue
            if any(isinstance(i, (k.PCB_TRACK, k.PCB_VIA)) for i in conn.GetConnectedItems(p)):
                continue
            c0 = p.GetPosition()
            bb = p.GetBoundingBox()
            hx, hy = mm(bb.GetWidth()) / 2, mm(bb.GetHeight()) / 2
            done = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1), (-1, 1), (1, 1)):
                for extra in (0.65, 0.8, 1.0, 1.3, 1.6):
                    c = k.VECTOR2I(c0.x + int(dx * fmm(hx + extra)), c0.y + int(dy * fmm(hy + extra)))
                    if not via_ok(c):
                        continue
                    t = k.PCB_TRACK(b)
                    t.SetStart(c0); t.SetEnd(c); t.SetLayer(k.F_Cu); t.SetWidth(fmm(0.25))
                    if clash(t.GetEffectiveShape(k.F_Cu), {k.F_Cu}):
                        continue
                    v = k.PCB_VIA(b); v.SetPosition(c); v.SetWidth(fmm(0.6)); v.SetDrill(fmm(0.3))
                    copper.append((t, {k.F_Cu}, 'GND')); copper.append((v, {k.F_Cu, k.In2_Cu, k.B_Cu}, 'GND'))
                    holes.append((c, fmm(0.15)))
                    gnd_items.append((t, v))
                    out += [['T', 'GND', 'F.Cu', 0.25, r4(mm(c0.x)), r4(mm(c0.y)), r4(mm(c.x)), r4(mm(c.y))],
                            ['V', 'GND', r4(mm(c.x)), r4(mm(c.y))]]
                    done = True
                    break
                if done:
                    break
            if not done:
                misses.append(f'{f.GetReference()}.{p.GetNumber()}')
    store = load_store()
    store['routes']['gnd_fanout'] = {'source': 'seed_a07.py gnd-fanout on the board as saved', 'unplaced': misses,
                                     'items': out}
    save_store(store)
    print(f'gnd_fanout: {len(out) // 2} stub+via pairs; {len(misses)} GND pads left to the router {misses}')


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'a06-copy':
        a06_copy()
    elif cmd == 'gnd-fanout':
        gnd_fanout()
    else:
        raise SystemExit(__doc__)
