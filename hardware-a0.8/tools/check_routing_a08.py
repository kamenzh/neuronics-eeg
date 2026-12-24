#!/usr/bin/env python3
"""A0.8 routing checks on the saved copper (prompt M4 step 1; section 6 checks 1-4, 7, 8, 14, 15,
and 16, 21, 23 again on the board).

Run with KiCad's bundled Python. Writes validation/routing-a08.json for the saved board; with a
board path argument it checks that board and writes nothing (used on disposable copies).
KiCad DRC (clearance, connectivity, schematic parity) runs separately; this covers what DRC cannot
express. Adapted from hardware-a0.6/tools/check_routing_a06.py (net graph, cut test, stacked-run
and stray-capacitance methods); the rules are those of A0_7_STACK_PROMPT.md section 6.
"""
import collections
import json
import math
import re
import sys
from pathlib import Path

import pcbnew as k

sys.path.insert(0, str(Path(__file__).resolve().parent))
from a08_common import A08, design, stack_pin_maps  # noqa: E402
from check_a08_netlist import EXACT  # noqa: E402

# C0G input filters, ADS1299 nominal input capacitance and OPA388 model.
C_FILT, C_PIN, C_MOD, C_BUF_IN = 470e-12, 20e-12, 470e-12, 4.5e-12
RS, R_MOD, PINS_PER_MODULE = 200e3, 10e3, 6

PCB = A08 / 'kicad' / 'neuronic_a08.kicad_pcb'
OUT = A08 / 'validation' / 'routing-a08.json'
ER, PREPREG, CORE, T_OUT, T_IN = 4.4, 0.2104, 1.065, 0.035, 0.0152
E0 = 8.854e-3                          # pF/mm
FAST = re.compile(r'SCLK|MOSI|MISO|(?:ADS|ADC)_CLK|Y1_OUT|CLK_DRV|(?:ADS|ADC)_DOUT')
REF_PATH_MAX, REF_CLEAR = 10.0, 0.5    # check 1
VIA_MASK_GAP = 0.15                    # check 3
MIN_SEG = 0.01                         # check 4
STACK_LIMIT, STACK_NEAR = 2.0, 0.3     # check 8
BLEED_VIA_R = 2.0                      # check 7
C9_START = 430.0                       # pF, C9 C0G 1 % (calculator 1a)
mm = k.ToMM


def xy(v):
    return (mm(v.x), mm(v.y))


def vec(p):
    return k.VECTOR2I(k.FromMM(p[0]), k.FromMM(p[1]))


def seg_dist(p, a, c):
    dx, dy = c[0] - a[0], c[1] - a[1]
    ll = dx * dx + dy * dy
    t = 0 if ll == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / ll))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def seg_seg(a, b, c, d):
    """Distance between segments ab and cd (0 if they cross)."""
    def orient(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    o1, o2, o3, o4 = orient(a, b, c), orient(a, b, d), orient(c, d, a), orient(c, d, b)
    if o1 * o2 < 0 and o3 * o4 < 0:
        return 0.0
    return min(seg_dist(c, a, b), seg_dist(d, a, b), seg_dist(a, c, d), seg_dist(b, c, d))


def is_via(t):
    return isinstance(t, k.PCB_VIA)


def copper_layers(o):
    if is_via(o):
        return {k.F_Cu, k.In1_Cu, k.In2_Cu, k.B_Cu}
    if isinstance(o, k.PAD):
        return {l for l in o.GetLayerSet().Seq() if k.IsCopperLayer(l)}
    return {o.GetLayer()}


def touch(o1, o2):
    """Copper contact of two same-net items (track, via, pad) on a shared layer."""
    if not copper_layers(o1) & copper_layers(o2):
        return False
    for a_, b_ in ((o1, o2), (o2, o1)):
        if isinstance(a_, k.PCB_TRACK) and not is_via(a_):
            s, e, w = xy(a_.GetStart()), xy(a_.GetEnd()), mm(a_.GetWidth()) / 2
            if is_via(b_):
                return seg_dist(xy(b_.GetPosition()), s, e) < w + mm(b_.GetWidth(a_.GetLayer())) / 2
            if isinstance(b_, k.PAD):   # sample the centre line: a track may cross a pad
                n = max(1, int(math.dist(s, e) / 0.05))
                return any(b_.HitTest(vec((s[0] + (e[0] - s[0]) * i / n, s[1] + (e[1] - s[1]) * i / n)))
                           for i in range(n + 1))
            s2, e2, w2 = xy(b_.GetStart()), xy(b_.GetEnd()), mm(b_.GetWidth()) / 2
            return seg_seg(s, e, s2, e2) <= max(w, w2)
    if is_via(o1) and is_via(o2):
        return math.dist(xy(o1.GetPosition()), xy(o2.GetPosition())) < (mm(o1.GetWidth(k.F_Cu)) + mm(o2.GetWidth(k.F_Cu))) / 2
    via, pad = (o1, o2) if is_via(o1) else (o2, o1)
    return is_via(via) and isinstance(pad, k.PAD) and pad.HitTest(via.GetPosition())


def net_graph(b, net, near=None):
    """Contact graph of one net's tracks, vias and pads; `near` = (point, radius) limits it."""
    items = [t for t in b.GetTracks() if t.GetNetname() == net]
    items += [p for f in b.GetFootprints() for p in f.Pads() if p.GetNetname() == net]
    if near:
        c, r = near

        def close(o):
            if isinstance(o, k.PCB_TRACK) and not is_via(o):
                return seg_dist(c, xy(o.GetStart()), xy(o.GetEnd())) <= r
            return math.dist(c, xy(o.GetPosition())) <= r
        items = [o for o in items if close(o)]
    adj = {i: set() for i in range(len(items))}
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            if touch(items[i], items[j]):
                adj[i].add(j)
                adj[j].add(i)
    return items, adj


def reach(adj, start, dead=None):
    seen, stack = {start}, [start]
    while stack:
        for y in adj[stack.pop()]:
            if y not in seen and y != dead:
                seen.add(y)
                stack.append(y)
    return seen


def pad_name(p):
    return f'{p.GetParentFootprint().GetReference()}.{p.GetNumber()}'


def microstrip_pf_per_mm(w, h, t, er):
    z0 = 87.0 / math.sqrt(er + 1.41) * math.log(5.98 * h / (0.8 * w + t))
    eeff = (er + 1) / 2 + (er - 1) / 2 / math.sqrt(1 + 12 * h / w)
    return math.sqrt(eeff) / (299.792458 * z0) * 1e3


def stripline_pf_per_mm(w, h1, h2, t, er):
    return sum(math.sqrt(er) / (299.792458 * 87.0 / math.sqrt(er + 1.41) *
                                math.log(5.98 * h / (0.8 * w + t))) * 1e3 for h in (h1, h2))


def poly_seg_dist(poly, s, e):
    """Least distance (mm) from segment s-e to the outlines of a SHAPE_POLY_SET; 0 if an end is inside."""
    if any(poly.Contains(vec(q)) for q in (s, e)):
        return 0.0
    best = 1e9
    for oi in range(poly.OutlineCount()):
        ol = poly.COutline(oi)
        pts = [xy(ol.CPoint(j)) for j in range(ol.PointCount())]
        for a, c in zip(pts, pts[1:] + pts[:1]):
            best = min(best, seg_seg(s, e, a, c))
    return best


def main():
    board = Path(sys.argv[1]) if len(sys.argv) > 1 else PCB
    if board.resolve() == PCB.resolve() and OUT.exists():
        OUT.unlink()   # never leave a stale PASS artifact on crash
    b = k.LoadBoard(str(board))
    lname = b.GetLayerName
    tracks = [t for t in b.GetTracks() if not is_via(t)]
    vias = [t for t in b.GetTracks() if is_via(t)]
    fps = {f.GetReference(): f for f in b.GetFootprints()}
    pads_by_net = collections.defaultdict(list)
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.GetNetname():
                pads_by_net[p.GetNetname()].append(p)
    tracks_by_net = collections.defaultdict(list)
    for t in tracks:
        tracks_by_net[t.GetNetname()].append(t)
    results = []

    def check(cid, rule, ok, detail=''):
        results.append({'check': cid, 'rule': rule, 'ok': bool(ok), 'detail': detail})

    check(0, 'copper exists', tracks and vias, f'{len(tracks)} tracks, {len(vias)} vias')

    # ---- check 1: jack links, REF chain, REF_FILTERED --------------------------------------
    jacks = sorted((f for f in b.GetFootprints() if f.GetFPID().GetLibItemName().wx_str().startswith('P1_36619')),
                   key=lambda f: f.GetPosition().y)
    check(1, 'all 8 touch-proof jacks present', len(jacks) == 8, f'{len(jacks)}/8 jacks found')
    links = {}
    for j in jacks:
        jp = [p for p in j.Pads() if p.GetNumber() == '1'][0]
        net = jp.GetNetname()
        others = [p for p in pads_by_net[net] if pad_name(p) != pad_name(jp)]   # SWIG proxies: compare names
        ts = tracks_by_net[net]
        nv = sum(1 for v in vias if v.GetNetname() == net)
        ok = (len(others) == 1 and len(ts) == 1 and nv == 0 and ts[0].GetLayer() == k.F_Cu and
              ((jp.HitTest(ts[0].GetStart()) and others[0].HitTest(ts[0].GetEnd())) or
               (jp.HitTest(ts[0].GetEnd()) and others[0].HitTest(ts[0].GetStart()))))
        length = mm(ts[0].GetLength()) if len(ts) == 1 else None
        links[j.GetReference()] = {'net': net, 'to': pad_name(others[0]) if len(others) == 1 else None,
                                   'segments': len(ts), 'vias': nv, 'length_mm': round(length, 3) if length else None}
        check(1, 'jack link straight F.Cu, no via', ok,
              f'{j.GetReference()}.1 {net} -> {links[j.GetReference()]["to"]}: {len(ts)} segment(s) '
              f'{",".join(sorted({lname(t.GetLayer()) for t in ts}))}, {nv} via(s)'
              + (f', {length:.3f} mm' if length else ''))

    def rel(ref, base):
        return tuple(round(a - c, 3) for a, c in zip(xy(fps[ref].GetPosition()), xy(base))) + \
            (round(fps[ref].GetOrientationDegrees() % 360, 1),)

    def link_geom(net):
        ts = tracks_by_net[net]
        return (len(ts), tuple(sorted(lname(t.GetLayer()) for t in ts)),
                round(sum(mm(t.GetLength()) for t in ts), 2), sum(1 for v in vias if v.GetNetname() == net))
    ref_chain = (rel('R18', fps['R17'].GetPosition()), link_geom('INPUT_RMID_REF'))
    ch_chain = (rel('R2', fps['R1'].GetPosition()), link_geom('INPUT_RMID_1'))
    check(1, 'REF series pair matches the channel 1 series pair', ref_chain == ch_chain,
          f'R17–R18 {ref_chain} and R1–R2 {ch_chain} (offset, angle, segments, layers, length and vias)')

    rf = 'REF_FILTERED'
    rf_vias = [v for v in vias if v.GetNetname() == rf]
    rf_layers = sorted({lname(t.GetLayer()) for t in tracks_by_net[rf]})
    items, adj = net_graph(b, rf)
    idx = {pad_name(o): i for i, o in enumerate(items) if isinstance(o, k.PAD)}
    path, plen = None, None
    if 'C9.1' in idx and 'U11.3' in idx:
        import heapq
        dist, prev = {idx['C9.1']: 0.0}, {}
        heap = [(0.0, idx['C9.1'])]
        while heap:
            d, i = heapq.heappop(heap)
            if d > dist.get(i, 1e9):
                continue
            if i == idx['U11.3']:
                break
            for j in adj[i]:
                o = items[j]
                if isinstance(o, k.PAD) and j != idx['U11.3']:
                    continue       # the path must not run through another part's pad
                w = mm(o.GetLength()) if isinstance(o, k.PCB_TRACK) and not is_via(o) else 0.0
                if d + w < dist.get(j, 1e9):
                    dist[j], prev[j] = d + w, i
                    heapq.heappush(heap, (d + w, j))
        if idx['U11.3'] in dist:
            plen = dist[idx['U11.3']]
            path, i = [], idx['U11.3']
            while i in prev:
                i = prev[i]
                if isinstance(items[i], k.PCB_TRACK):
                    path.append(items[i])
    clear = None
    if path:
        others = [t for t in tracks if t.GetLayer() == k.F_Cu and t.GetNetname() != rf]
        opads = [p for f in b.GetFootprints() for p in f.Pads() if p.IsOnLayer(k.F_Cu) and p.GetNetname() != rf]
        clear = 1e9
        for t in path:
            s, e, w = xy(t.GetStart()), xy(t.GetEnd()), mm(t.GetWidth()) / 2
            for o in others:
                if seg_dist(s, xy(o.GetStart()), xy(o.GetEnd())) > 6 and seg_dist(e, xy(o.GetStart()), xy(o.GetEnd())) > 6:
                    continue
                clear = min(clear, seg_seg(s, e, xy(o.GetStart()), xy(o.GetEnd())) - w - mm(o.GetWidth()) / 2)
            for p in opads:
                if seg_dist(xy(p.GetPosition()), s, e) > 6:
                    continue
                poly = k.SHAPE_POLY_SET()
                p.TransformShapeToPolygon(poly, k.F_Cu, 0, k.FromMM(0.005), k.ERROR_OUTSIDE)
                clear = min(clear, poly_seg_dist(poly, s, e) - w)
            for z in b.Zones():
                if z.GetLayer() == k.F_Cu and z.GetNetname() != rf and z.IsFilled():
                    clear = min(clear, poly_seg_dist(z.GetFilledPolysList(k.F_Cu), s, e) - w)
    ok = (not rf_vias and rf_layers == ['F.Cu'] and plen is not None and plen <= REF_PATH_MAX and
          clear is not None and clear >= REF_CLEAR - 1e-4)
    check(1, 'REF_FILTERED C9 -> U11 +IN on F.Cu, <= 10 mm, no via, >= 0.5 mm from other nets', ok,
          f'{len(rf_vias)} vias on {rf}, layers {rf_layers}; C9.1 -> U11.3 path '
          f'{"none" if plen is None else f"{plen:.2f} mm (<= {REF_PATH_MAX})"}, nearest other-net F.Cu copper '
          f'{"n/a" if clear is None else f"{clear:.3f} mm (>= {REF_CLEAR})"}')

    # ---- check 2: tracks across two-pin courtyards ----------------------------------------
    bad2, scanned = [], 0
    for f in b.GetFootprints():
        pads = [p for p in f.Pads() if p.GetNetname()]
        if len(f.Pads()) != 2 or len(pads) != 2 or pads[0].GetNetname() == pads[1].GetNetname():
            continue
        side = f.GetLayer()
        cy = f.GetCourtyard(k.B_CrtYd if side == k.B_Cu else k.F_CrtYd)
        if cy.OutlineCount() == 0:
            continue
        scanned += 1
        bb = cy.BBox()
        c0, c1 = xy(pads[0].GetPosition()), xy(pads[1].GetPosition())
        mid = ((c0[0] + c1[0]) / 2, (c0[1] + c1[1]) / 2)
        for own, oc in ((pads[0], c0), (pads[1], c1)):
            ax = (oc[0] - mid[0], oc[1] - mid[1])
            an = math.hypot(*ax) or 1.0
            ax = (ax[0] / an, ax[1] / an)
            segs = [t for t in tracks_by_net[own.GetNetname()]
                    if t.GetLayer() == side and bb.Intersects(t.GetBoundingBox())]
            inside, accepted = {}, set()
            for i, t in enumerate(segs):
                s, e = xy(t.GetStart()), xy(t.GetEnd())
                n = max(1, int(math.dist(s, e) / 0.02))
                pts = [(s[0] + (e[0] - s[0]) * q / n, s[1] + (e[1] - s[1]) * q / n) for q in range(n + 1)]
                pin = [p for p in pts if cy.Contains(vec(p))]
                if pin:
                    inside[i] = pin
                    if own.HitTest(t.GetStart()) or own.HitTest(t.GetEnd()):
                        accepted.add(i)
            grew = True
            while grew:
                grew = False
                for i in inside:
                    if i in accepted:
                        continue
                    ends = [xy(segs[i].GetStart()), xy(segs[i].GetEnd())]
                    for a in accepted:
                        if any(math.dist(p, q) < 0.002 and cy.Contains(vec(p))
                               for p in ends for q in (xy(segs[a].GetStart()), xy(segs[a].GetEnd()))):
                            accepted.add(i)
                            grew = True
                            break
            for i, pin in inside.items():
                wrong_half = min(((p[0] - mid[0]) * ax[0] + (p[1] - mid[1]) * ax[1]) for p in pin)
                if i not in accepted or wrong_half < -0.01:
                    bad2.append(f'{f.GetReference()} {own.GetNetname()} '
                                f'{"not ending on its pad" if i not in accepted else f"crosses to the other pad by {-wrong_half:.2f} mm"}'
                                f' at ({pin[0][0]:.2f}, {pin[0][1]:.2f})')
    check(2, 'no track crosses the courtyard of a two-pin part it connects to', not bad2,
          f'{scanned} two-pin parts scanned; ' + ('; '.join(bad2[:8]) if bad2 else 'none'))
    no_cy = []
    for f in b.GetFootprints():
        f.BuildCourtyardCaches()
        if not f.GetCourtyard(k.B_CrtYd if f.GetLayer() == k.B_Cu else k.F_CrtYd).OutlineCount():
            no_cy.append(f.GetReference())
    check(2, 'every footprint has a courtyard on its mounting side', not no_cy,
          f'{len(no_cy)} without: {no_cy[:8] or "none"}')

    # ---- check 3: vias and SMD mask openings (use layer-specific via ring width) -----------
    smd = [(pad_name(p), p, lay) for f in b.GetFootprints() for p in f.Pads()
           if p.GetAttribute() == k.PAD_ATTRIB_SMD for lay in (k.F_Cu, k.B_Cu) if p.IsOnLayer(lay)]
    bad3 = []
    for v in vias:
        c = v.GetPosition()
        for name, p, lay in smd:
            if (p.GetPosition() - c).EuclideanNorm() > k.FromMM(6):
                continue
            exp = max(0, p.GetSolderMaskExpansion(lay))
            ps = k.SHAPE_POLY_SET()
            p.TransformShapeToPolygon(ps, lay, exp + v.GetDrillValue() // 2 + k.FromMM(VIA_MASK_GAP),
                                      k.FromMM(0.002), k.ERROR_OUTSIDE)
            if ps.Contains(c):
                bad3.append(f'drill {v.GetNetname()} ({mm(c.x):.3f}, {mm(c.y):.3f}) within {VIA_MASK_GAP} mm of {name}')
                continue
            if p.GetNetname() != v.GetNetname():
                ps = k.SHAPE_POLY_SET()
                p.TransformShapeToPolygon(ps, lay, exp + v.GetWidth(lay) // 2, k.FromMM(0.002), k.ERROR_OUTSIDE)
                if ps.Contains(c):
                    bad3.append(f'ring {v.GetNetname()} ({mm(c.x):.3f}, {mm(c.y):.3f}) in the opening of {name}')
    check(3, 'no via drill within 0.15 mm of an SMD mask opening; no ring in another net\'s opening', not bad3,
          f'{len(vias)} vias x {len(smd)} SMD pad sides; ' + ('; '.join(bad3[:8]) if bad3 else 'none'))

    # ---- check 4: overlaps and short segments ---------------------------------------------
    short = [t for t in tracks if mm(t.GetLength()) < MIN_SEG]
    grid = collections.defaultdict(list)
    for t in tracks:
        s, e = xy(t.GetStart()), xy(t.GetEnd())
        for gx in range(int(min(s[0], e[0])), int(max(s[0], e[0])) + 1):
            for gy in range(int(min(s[1], e[1])), int(max(s[1], e[1])) + 1):
                grid[(t.GetLayer(), t.GetNetname(), gx, gy)].append(t)
    overlaps, seen = [], set()
    for cell in grid.values():
        for i in range(len(cell)):
            for j in range(i + 1, len(cell)):
                a, c = cell[i], cell[j]
                key = tuple(sorted((a.m_Uuid.AsString(), c.m_Uuid.AsString())))
                if key in seen:
                    continue
                seen.add(key)
                a0, a1, c0, c1 = xy(a.GetStart()), xy(a.GetEnd()), xy(c.GetStart()), xy(c.GetEnd())
                la = math.dist(a0, a1)
                if la < 1e-6:
                    continue
                ux, uy = (a1[0] - a0[0]) / la, (a1[1] - a0[1]) / la
                off = [abs((p[0] - a0[0]) * uy - (p[1] - a0[1]) * ux) for p in (c0, c1)]
                if max(off) > 0.001:
                    continue
                tc = sorted(((p[0] - a0[0]) * ux + (p[1] - a0[1]) * uy) for p in (c0, c1))
                ov = min(la, tc[1]) - max(0.0, tc[0])
                if ov > 0.001:
                    overlaps.append(f'{a.GetNetname()} {lname(a.GetLayer())} ({a0[0]:.3f}, {a0[1]:.3f}) {ov:.3f} mm')
    check(4, 'no collinear overlaps; no segment shorter than 0.01 mm', not short and not overlaps,
          f'{len(overlaps)} overlaps, {len(short)} short segments' +
          (': ' + '; '.join(overlaps[:5] + [f'short {t.GetNetname()} {mm(t.GetLength()):.4f} mm' for t in short[:5]])
           if overlaps or short else ''))

    # ---- check 7: AVDD single-via cut test, bleeds' own vias -------------------------------
    bleeds = sorted(r for r, f in fps.items() if f.GetValue() in ('499R', '499') and
                    {p.GetNetname() for p in f.Pads()} == {'AVDD_5V', 'GND'})
    items, adj = net_graph(b, 'AVDD_5V')
    pad_i = {pad_name(o): i for i, o in enumerate(items) if isinstance(o, k.PAD)}
    bleed_i = [pad_i[f'{r}.' + [p.GetNumber() for p in fps[r].Pads() if p.GetNetname() == 'AVDD_5V'][0]]
               for r in bleeds]
    detail, ok = [f'bleeds {bleeds}'], len(bleeds) == 2

    def unreached(dead):
        lost = set()
        for bi in bleed_i:
            r = reach(adj, bi, dead)
            lost |= {n for n, i in pad_i.items() if i not in r}
        return sorted(lost)
    base_lost = unreached(None)
    ok &= not base_lost
    cuts = {}
    for vi in (i for i, o in enumerate(items) if is_via(o)):
        lost = unreached(vi)
        if lost:
            cuts[f'({mm(items[vi].GetPosition().x):.3f}, {mm(items[vi].GetPosition().y):.3f})'] = lost
    ok &= not cuts
    detail.append(f'{len(pad_i)} AVDD pads (test points included) reach both bleeds; '
                  f'{sum(is_via(o) for o in items)} AVDD vias; single-via cuts: {cuts or "none"}'
                  + (f'; unreached with no cut: {base_lost}' if base_lost else ''))
    owners = collections.defaultdict(set)
    for r in bleeds:
        for p in fps[r].Pads():
            c = xy(p.GetPosition())
            its, ad = net_graph(b, p.GetNetname(), near=(c, BLEED_VIA_R + 1.0))
            pi = [i for i, o in enumerate(its) if isinstance(o, k.PAD) and pad_name(o) == pad_name(p)]
            near_vias = []
            if pi:
                for i in reach(ad, pi[0]):
                    o = its[i]
                    if is_via(o) and math.dist(xy(o.GetPosition()), c) <= BLEED_VIA_R:
                        near_vias.append(o.m_Uuid.AsString())
                        owners[o.m_Uuid.AsString()].add(r)
            detail.append(f'{pad_name(p)} {p.GetNetname()}: {len(near_vias)} own via(s) within {BLEED_VIA_R} mm')
            ok &= bool(near_vias)
    shared = [u for u, rs in owners.items() if len(rs) > 1]
    ok &= not shared
    if shared:
        detail.append(f'{len(shared)} via(s) shared by both bleeds')
    check(7, 'no single AVDD via cuts any AVDD pad off either bleed; each bleed has its own vias', ok, '; '.join(detail))

    # ---- check 8: fast nets stacked between B.Cu and In2.Cu --------------------------------
    ggrid = collections.defaultdict(list)
    for t in tracks:
        if t.GetLayer() == k.In2_Cu and t.GetNetname() != 'GND':
            s, e = xy(t.GetStart()), xy(t.GetEnd())
            for gx in range(int(min(s[0], e[0])) - 1, int(max(s[0], e[0])) + 2):
                for gy in range(int(min(s[1], e[1])) - 1, int(max(s[1], e[1])) + 2):
                    ggrid[(gx, gy)].append((t.GetNetname(), s, e))
    stacked = collections.Counter()
    for t in tracks:
        if t.GetLayer() != k.B_Cu or t.GetNetname() == 'GND':
            continue
        s, e = xy(t.GetStart()), xy(t.GetEnd())
        n = max(1, int(math.dist(s, e) / 0.05))
        for i in range(n):
            p = (s[0] + (e[0] - s[0]) * (i + 0.5) / n, s[1] + (e[1] - s[1]) * (i + 0.5) / n)
            for net2, a, c in ggrid[(int(p[0]), int(p[1]))]:
                if net2 != t.GetNetname() and seg_dist(p, a, c) <= STACK_NEAR:
                    stacked[(t.GetNetname(), net2)] += math.dist(s, e) / n
                    break
    bad8 = {pr: v for pr, v in stacked.items() if v > STACK_LIMIT and (FAST.search(pr[0]) or FAST.search(pr[1]))}
    worst = ', '.join(f'{a} over {c} {v:.2f}' for (a, c), v in stacked.most_common(4)) or 'none'
    check(8, 'no fast net stacked over or under another signal (B.Cu/In2.Cu) for more than 2 mm', not bad8,
          (f'over the limit: {bad8}; ' if bad8 else '') + f'longest stacked runs (mm): {worst}')

    # ---- check 14: In1.Cu (plus F-02 connected-region & bus-corridor continuity check) --------
    in1_tracks = [t for t in b.GetTracks() if not is_via(t) and t.GetLayer() == k.In1_Cu]
    in1_draw = [d for d in b.GetDrawings() if d.GetLayer() == k.In1_Cu]
    in1_fp = [g for f in b.GetFootprints() for g in f.GraphicalItems() if g.GetLayer() == k.In1_Cu]
    in1_zones = [z for z in b.Zones() if z.GetLayer() == k.In1_Cu or z.IsOnLayer(k.In1_Cu)]
    in2_gnd = [z for z in b.Zones() if z.IsOnLayer(k.In2_Cu) and z.GetNetname() == 'GND' and z.IsFilled()]
    ok = (not in1_tracks and not in1_draw and not in1_fp and len(in1_zones) == 1 and
          all(z.GetNetname() == 'GND' and z.IsFilled() and not z.GetIsRuleArea() for z in in1_zones))
    check(14, 'In1.Cu: no tracks or graphics; only copper is the single filled GND zone', ok,
          f'{len(in1_tracks)} tracks, {len(in1_draw) + len(in1_fp)} graphics, zones '
          f'{[(z.GetNetname(), z.IsFilled(), round(z.GetFilledArea() / 1e12, 1)) for z in in1_zones]}; '
          f'In2.Cu GND pour filled: {bool(in2_gnd)}')
    in1_cont_ok, in1_cont_detail = False, 'no single filled In1.Cu GND zone'
    if len(in1_zones) == 1 and in1_zones[0].IsFilled() and in1_zones[0].GetNetname() == 'GND':
        polys = in1_zones[0].GetFilledPolysList(k.In1_Cu)
        areas = [polys.Outline(i).Area() / 1e12 for i in range(polys.OutlineCount())]
        tot_a = sum(areas) if areas else 0.0
        main_i = max(range(len(areas)), key=lambda i: areas[i]) if areas else -1
        main_frac = (areas[main_i] / tot_a) if tot_a > 0 else 0.0
        gnd_items = ([(p.GetPosition(), max(p.GetSize(k.In1_Cu).x, p.GetSize(k.In1_Cu).y) // 2 + k.FromMM(0.25))
                      for p in pads_by_net['GND']]
                     + [(v.GetPosition(), v.GetWidth(k.In1_Cu) // 2 + k.FromMM(0.1)) for v in vias if v.GetNetname() == 'GND'])
        floating = 0
        for i in range(polys.OutlineCount()):
            if i == main_i:
                continue
            sub = k.SHAPE_POLY_SET()
            sub.AddOutline(polys.Outline(i))
            if not any(sub.Contains(pt) or sub.Distance(pt) <= rad for pt, rad in gnd_items):
                floating += 1
        main_poly = k.SHAPE_POLY_SET()
        if main_i >= 0:
            main_poly.AddOutline(polys.Outline(main_i))
        anchors = {
            'U1_gnd': k.VECTOR2I(k.FromMM(100.0), k.FromMM(100.0)),
            'bus_corridor': k.VECTOR2I(k.FromMM(118.0), k.FromMM(132.0)),
            'J18_edge': k.VECTOR2I(k.FromMM(115.0), k.FromMM(148.5)),
            'J19_side': k.VECTOR2I(k.FromMM(86.0), k.FromMM(118.0)),
            'J11_edge': k.VECTOR2I(k.FromMM(140.0), k.FromMM(100.0)),
        }
        miss_anc = [nm for nm, pt in anchors.items() if not main_poly.Contains(pt)]
        in1_cont_ok = (main_frac >= 0.99 and floating == 0 and not miss_anc)
        in1_cont_detail = (f'{len(areas)} outlines; main sheet {areas[main_i]:.1f}/{tot_a:.1f} mm2 '
                           f'({main_frac * 100:.2f}%); {floating} floating minor islands; '
                           f'anchors missing: {miss_anc or "none"}')
    check(14, 'In1.Cu continuity: one main GND sheet (>=99% area), 0 floating islands, continuous under bus',
          in1_cont_ok, in1_cont_detail)

    # ---- check 15: no zone inside the jack zone ---------------------------------------------
    x0, y0, x1, y1 = design()['board']['jack_zone']
    jz = k.SHAPE_POLY_SET()
    jz.NewOutline()
    for p in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        jz.Append(k.FromMM(p[0]), k.FromMM(p[1]))
    hits = []
    for z in b.Zones():
        if z.GetIsRuleArea():
            continue
        for lay in z.GetLayerSet().Seq():
            polys = [('outline', z.Outline())] + ([('fill', z.GetFilledPolysList(lay))] if z.IsFilled() else [])
            for what, poly in polys:
                inter = k.SHAPE_POLY_SET(poly)
                inter.BooleanIntersection(jz)
                area = inter.Area() / 1e12
                if area > 1e-4:
                    hits.append(f'{z.GetNetname()} {lname(lay)} {what} {area:.2f} mm2')
    check(15, 'no zone inside the jack zone', not hits,
          f'jack zone x {x0}-{x1}, y {y0}-{y1} mm; ' + ('; '.join(hits) if hits else
                                                      f'{len(list(b.Zones()))} zones, none inside'))

    # ---- checks 16, 21, 23 on the board -------------------------------------------------------
    maps = stack_pin_maps()
    bad16 = []
    for ref, mp in maps.items():
        got = {p.GetNumber(): p.GetNetname() for p in fps[ref].Pads()} if ref in fps else {}
        got = {pin: net for pin, net in got.items() if net and not net.startswith('unconnected-')}
        for pin, net in mp.items():
            if got.get(pin) != net:
                bad16.append(f'{ref}.{pin} {got.get(pin)} (expected {net})')
        extra = set(got) - set(mp)
        if extra:
            bad16.append(f'{ref} extra pads {sorted(extra)}')
    check(16, 'J18/J19 pad -> net on the board equals the interface contract', not bad16,
          f'{sum(len(m) for m in maps.values())} pads; ' + ('; '.join(bad16[:8]) if bad16 else 'all match'))

    def members(net):
        return {(p.GetParentFootprint().GetReference(), p.GetNumber()) for p in pads_by_net[net]}

    def one_piece(net):
        its, ad = net_graph(b, net)
        pi = [i for i, o in enumerate(its) if isinstance(o, k.PAD)]
        return bool(pi) and all(i in reach(ad, pi[0]) for i in pi)

    for cid, nets in ((21, ('REF_FILTERED', 'REF_BUF', 'REF_BRANCH', 'REF_DRIVE_SW', 'REF_MOD', 'BIASINV_OPT')),
                      (23, ('MODULE_OK', 'ROLE_IN', 'Y1_OE', 'PG_LOCAL', 'VBAT_SENSE', 'DRDY2_STACK_N', 'HOST_ADS_DRDY2_N'))):
        for net in nets:
            got, want = members(net), EXACT[net]
            whole = one_piece(net) if cid == 21 or net in ('MODULE_OK', 'ROLE_IN', 'Y1_OE', 'DRDY2_STACK_N', 'HOST_ADS_DRDY2_N') else True
            check(cid, f'{net} pad list on the board' + (' and one piece of copper' if cid == 21 or net in ('MODULE_OK', 'ROLE_IN', 'Y1_OE', 'DRDY2_STACK_N', 'HOST_ADS_DRDY2_N') else ''),
                  got == want and whole,
                  f'{len(got)} pads' + (f'; missing {sorted(want - got)}' if want - got else '') +
                  (f'; extra {sorted(got - want)}' if got - want else '') + ('' if whole else '; copper in pieces'))
    check(23, 'Base U10 MR and the local guards share MODULE_OK; local PG stays separate',
          one_piece('MODULE_OK') and one_piece('PG_LOCAL')
          and fps['U10'].FindPadByNumber('3').GetNetname() == 'MODULE_OK',
          'MODULE_OK and PG_LOCAL both connected')

    y1 = fps['Y1']
    cx, cy = xy(y1.GetPosition())
    land = {'1': (-1.25, 0.75, 'Y1_OE'), '2': (1.25, 0.75, 'GND'),
            '3': (1.25, -0.75, 'Y1_OUT'), '4': (-1.25, -0.75, 'DVDD_3V3')}
    actual_land = {}
    for p in y1.Pads():
        x, y = xy(p.GetPosition())
        actual_land[p.GetNumber()] = (round(x - cx, 3), round(y - cy, 3), p.GetNetname())
    nominal_lands = all(p.GetShape() == k.PAD_SHAPE_RECT and tuple(round(v, 3) for v in xy(p.GetSize())) ==
                        (1.70, 1.00) for p in y1.Pads())
    check(24, 'Y1 2520 top-view land pattern, nets and pin 1', y1.GetLayer() == k.F_Cu and
          actual_land == land and nominal_lands and y1.GetValue() == 'SiT8008BIF11-33E-2.048000G',
          f'offsets and nets {actual_land}; nominal pad sizes {nominal_lands}')
    for src, other, ypad, opad, limit in (
            ('Y1', 'C70', '4', '1', 3.5), ('Y1', 'U22', '3', '2', 5.0),
            ('U22', 'R70', '4', '1', 3.2), ('U22', 'C113', '5', '1', 3.0),
            ('Y1', 'R143', '3', '1', 3.0)):
        a = fps[src].FindPadByNumber(ypad)
        z = fps[other].FindPadByNumber(opad)
        distance = math.dist(xy(a.GetPosition()), xy(z.GetPosition()))
        nearby = [t for t in tracks_by_net[a.GetNetname()] if t.GetLayer() == k.F_Cu and
                  all(math.dist(xy(a.GetPosition()), q) <= limit + 0.6
                      for q in (xy(t.GetStart()), xy(t.GetEnd())))]
        items = [a, z, *nearby]
        adjacent = {i: {j for j, candidate in enumerate(items) if j != i and touch(item, candidate)}
                    for i, item in enumerate(items)}
        check(24, f'{src}.{ypad} and {other}.{opad} have short local top copper',
              1 in reach(adjacent, 0) and a.GetNetname() == z.GetNetname() and distance <= limit and
              (one_piece('Y1_OUT') and one_piece('CLK_DRV')), f'{distance:.2f} mm pad center spacing, limit {limit:.2f} mm')

    # ---- RC3: supply switch and SPI clock receiver on the board ---------------------------------
    for net in ('VBAT_RAW', 'VBAT_FUSED', 'VBAT_DIODE', 'VBAT', 'VBAT_SW', 'U2_FEED', 'U3_FEED', 'EF_UV', 'EF_FLT_N', 'EF_SS', 'EF_ILIM',
                'SPI_SCLK', 'SCLK_FILT', 'SCLK_BUF', 'SPI_SCLK_U14'):
        got, want = members(net), EXACT[net]
        check(25, f'{net} pad list on the board and one piece of copper', got == want and one_piece(net),
              f'{len(got)} pads' + (f'; missing {sorted(want - got)}' if want - got else '') + (f'; extra {sorted(got - want)}' if got - want else ''))

    def pad_xy(ref, num):
        return xy(fps[ref].FindPadByNumber(num).GetPosition())

    # Narrowest cut of the supply path between two pads: the path must exist with every thinner track removed.
    def width_path(net, a_, z_, least):
        items = [t for t in b.GetTracks() if t.GetNetname() == net and (is_via(t) or mm(t.GetWidth()) >= least - 1e-6)]
        items += pads_by_net[net]
        adj_ = {i: {j for j in range(len(items)) if j != i and touch(items[i], items[j])} for i in range(len(items))}
        at_ = {pad_name(o): i for i, o in enumerate(items) if isinstance(o, k.PAD)}
        return at_[z_] in reach(adj_, at_[a_])
    for net, a_, z_, least in (('VBAT', 'SW1.2', 'U23.4', 0.5), ('VBAT', 'SW1.2', 'J18.1', 0.25), ('VBAT', 'J18.1', 'U23.4', 0.25),
                               ('VBAT_SW', 'U23.5', 'R159.1', 0.5), ('VBAT_SW', 'U23.5', 'R165.1', 0.5), ('VBAT_SW', 'U23.5', 'C118.1', 0.5),
                               ('U2_FEED', 'R159.2', 'D21.2', 0.25), ('U3_FEED', 'R165.2', 'D22.2', 0.5)):
        check(25, f'{net} {a_} to {z_} at least {least:.2f} mm wide', width_path(net, a_, z_, least), 'tracks below the limit ignored')
    for a_, z_, limit, why in (
            (('C117', '1'), ('U23', '4'), 6.5, 'input capacitor'), (('C118', '1'), ('U23', '5'), 4.0, 'output capacitor'),
            (('C119', '1'), ('U23', '2'), 3.5, 'soft-start capacitor'), (('R166', '1'), ('C119', '1'), 3.5, 'soft-start resistor'),
            (('C120', '1'), ('U23', '3'), 9.0, 'hold capacitor'), (('C120', '2'), ('U23', '6'), 9.0, 'hold capacitor'),
            (('R155', '2'), ('U23', '3'), 4.0, 'threshold divider'), (('R158', '1'), ('U23', '7'), 4.0, 'current limit resistor'),
            (('R152', '2'), ('U24', '2'), 3.0, 'clock filter'), (('U24', '4'), ('R153', '1'), 3.0, 'clock series resistor'),
            (('C114', '1'), ('U24', '5'), 3.0, 'clock receiver supply')):
        d_ = math.dist(pad_xy(*a_), pad_xy(*z_))
        check(25, f'{why}: {a_[0]}.{a_[1]} near {z_[0]}.{z_[1]}', d_ <= limit, f'{d_:.2f} mm between pad centres, limit {limit:.1f} mm')
    long_ = {net: round(sum(mm(t.GetLength()) for t in tracks_by_net[net]), 2) for net in ('SCLK_FILT', 'SCLK_BUF')}
    check(25, 'clock filter and driver nodes stay short, on the top layer and without a via',
          all(v <= 6.0 for v in long_.values()) and not [v for v in vias if v.GetNetname() in long_]
          and {t.GetLayer() for net in long_ for t in tracks_by_net[net]} == {k.F_Cu}, f'track lengths {long_} mm')

    # ---- C9 + C15 from the routed copper (calculator 1a) ---------------------------------------
    cms = {k.F_Cu: lambda w: microstrip_pf_per_mm(w, PREPREG, T_OUT, ER),
           k.B_Cu: lambda w: microstrip_pf_per_mm(w, PREPREG, T_OUT, ER),
           k.In2_Cu: lambda w: stripline_pf_per_mm(w, CORE, PREPREG, T_IN, ER)}
    pad_pf = ER * E0 / PREPREG
    pour_x = design()['board']['jack_zone'][2]

    def stray(net):
        c = sum(mm(t.GetLength()) * cms[t.GetLayer()](mm(t.GetWidth())) for t in tracks_by_net[net] if t.GetLayer() in cms)
        c += 0.3 * sum(1 for v in vias if v.GetNetname() == net)
        for p in pads_by_net[net]:
            if mm(p.GetPosition().x) >= pour_x:
                c += pad_pf * mm(p.GetSize(k.F_Cu).x) * mm(p.GetSize(k.F_Cu).y)
        return c
    eeg = {f'EEG{i}': stray(f'EEG{i}') for i in range(1, 7)}
    mean = sum(eeg.values()) / len(eeg)
    s_ref, s_mod = stray('REF_FILTERED'), stray('REF_MOD')
    c_node = (C_FILT + C_PIN) * 1e12 + mean
    load_pf = (C_MOD + PINS_PER_MODULE * C_PIN) * 1e12 + s_mod
    per_slot_pf = stray('REF_BUF') + stray('REF_BRANCH') + stray('REF_DRIVE_SW') + 2 * 50.0
    r_common, r_branch = 680 + 17, R_MOD + 17

    def trim(n):
        elmore = n * r_common * (load_pf + per_slot_pf) + r_branch * load_pf
        return c_node - elmore / RS - C_BUF_IN * 1e12 - s_ref - C9_START
    c_ref_node = trim(2) + C9_START + C_BUF_IN * 1e12 + s_ref
    c9_c15 = c_ref_node - C_BUF_IN * 1e12 - s_ref
    c15 = c9_c15 - C9_START
    e12 = [0, 1.0, 1.2, 1.5, 1.8, 2.2, 2.7, 3.3, 3.9, 4.7, 5.6, 6.8, 8.2, 10, 12, 15, 18, 22, 27, 33, 39, 47]
    estimate = {'eeg_stray_pf': {n: round(v, 2) for n, v in eeg.items()}, 'eeg_mean_pf': round(mean, 2),
                'eeg_spread_pf': round(max(eeg.values()) - min(eeg.values()), 2),
                'ref_filtered_stray_pf': round(s_ref, 2), 'ref_mod_stray_pf': round(s_mod, 2),
                'c9_plus_c15_pf': round(c9_c15, 1), 'c15_exact_pf': round(c15, 1),
                'c15_nearest_e12_pf': min(e12, key=lambda v: abs(v - c15)) if c15 > 0.5 else 0,
                'branch_load_pf': round(load_pf, 3), 'bus_pf_per_board': round(per_slot_pf, 3),
                'single_module_c15_pf': round(trim(1), 2),
                'equation': 'C9+C15 = Cnode - [N*(680+17)*(Cload+Cbus)+(10000+17)*Cload]/200000 - Cbuf - Cstray_REF',
                'assumptions': 'N=2, 50 pF per U17 switch, 17 ohm per active path, no pole from U11 or external contacts.',
                'scope': 'Estimate from saved copper, +/-30 %. The bench common-mode null decides C15.'}

    failed = [r for r in results if not r['ok']]
    per = collections.Counter(r['check'] for r in results)
    good = collections.Counter(r['check'] for r in results if r['ok'])
    summary = ' '.join(f'{c}:{good[c]}/{n}' for c, n in sorted(per.items()) if c)
    if board.resolve() == PCB.resolve():
        layer_mm = collections.Counter()
        for t in tracks:
            layer_mm[lname(t.GetLayer())] += mm(t.GetLength())
        OUT.write_text(json.dumps({
            'tool': 'hardware-a0.8/tools/check_routing_a08.py', 'board': board.name, 'kicad': k.GetBuildVersion(),
            'tracks': len(tracks), 'vias': len(vias), 'tracks_mm_by_layer': {n: round(v, 1) for n, v in layer_mm.items()},
            'zones': [{'net': z.GetNetname(), 'layer': lname(z.GetLayer()), 'filled': z.IsFilled(),
                       'filled_area_mm2': round(z.GetFilledArea() / 1e12, 1) if z.IsFilled() else 0} for z in b.Zones()],
            'jack_links': links, 'ref_match_estimate': estimate, 'results': results,
            'scope': 'Layout-rule checks on the saved copper; does not detect non-overlapping same-net etch slits (GA-001) '
                     'and is not a noise, return-current or impedance validation.'},
            indent=1) + '\n', encoding='utf-8', newline='\n')
    else:
        print('checked', board, '(nothing written)')
    for r in failed:
        print(f'  FAIL check {r["check"]}: {r["rule"]} | {r["detail"]}')
    print(f'REF_FILTERED stray {s_ref:.1f} pF, REF_MOD stray {s_mod:.1f} pF, EEG mean {mean:.1f} pF '
          f'(spread {estimate["eeg_spread_pf"]}); C9 + C15 = {c9_c15:.1f} pF -> C15 {c15:.1f} pF with C9 {C9_START:.0f} pF')
    print(f'routing {"FAIL" if failed else "PASS"}: {len(results) - len(failed)}/{len(results)} assertions '
          f'(by check {summary}); {len(tracks)} tracks, {len(vias)} vias')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
