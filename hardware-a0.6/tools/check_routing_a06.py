#!/usr/bin/env python3
"""Inventory the saved A0.6 copper and check the layout rules from A0_6_ARCHITECTURE.md.

Run with KiCad's bundled Python. Writes validation/routing-checks-a06.json. With a board
path argument it checks that board instead and writes nothing (negative tests on backups).
KiCad DRC (clearance, connectivity, schematic parity) is separate; this script
covers what DRC cannot express:

  - In1.Cu carries no tracks; In1/In2 GND zones exist and are filled
  - host digital nets stay right of x = 103 mm (the A0.5 rule; ACCEPTED_DEVIATIONS lists
    each exception with its bound and reason), input nets left of x = 98 mm
  - review b F-09 / L-01, "one cracked via cannot disconnect two bleeds": no single AVDD_5V
    via failure cuts any AVDD pad (ADC supply pins, input-clamp rails, decoupling and, since
    review R-02, test point TP5) off the bleed cluster R50/R52/R53, by a connectivity cut
    test over the saved copper; and each bleed's GND pad has its own GND via
  - review L-02: no fast digital net runs stacked over another signal between B.Cu and In2
  - review R-01: no via drill inside an SMD pad's solder-mask opening, except the listed
    VIA_IN_PAD_EXCEPTIONS (DRC does not flag a same-net via in a pad)
  - BIASINV_U6 layers, length and B.Cu GND coverage under its In2 segments (review b F-05)
  - stray capacitance of REF_FILTERED versus the EEG nets, and the C15 value that
    restores the 490 pF match (review b F-01). This is an estimate (+/-30 %),
    not a measurement; the bench common-mode null is the final trim.

Stack-up assumed for the estimate: JLCPCB JLC04161H-7628, prepreg 0.2104 mm
(L1-L2, L3-L4), core 1.065 mm, er 4.4. Not a fabricator commitment.
"""
import collections
import json
import math
import re
import sys
from pathlib import Path

import pcbnew as k

A06 = Path(__file__).resolve().parents[1]
PCB = A06 / 'kicad' / 'neuronic_a06.kicad_pcb'
ER, PREPREG, CORE, T_OUT, T_IN = 4.4, 0.2104, 1.065, 0.035, 0.0152
E0 = 8.854e-3  # pF/mm

HOST_DIGITAL = ['ADS_CS1_N', 'ADS_CS2_N', 'ADS_DRDY1_N', 'ADS_DRDY2_N', 'ADS_PWDN_N', 'ADS_RESET_N', 'ADS_START',
                'ADS_CLK', 'SPI_SCLK', 'SPI_MOSI', 'ADS_DOUT1', 'ADS_DOUT2', 'SPI_MISO', 'IF_EN', 'HOST_3V3']
INPUT_PREFIX = re.compile(r'^(CONTACT_\d+|EEG\d+|CONTACT_REF|REF_.*|CONTACT_BIAS)$')
# Host digital nets allowed left of x = 103 mm, with the new bound (mm) and the reason.
ACCEPTED_DEVIATIONS = {
    'ADS_START': (102.85, 'inter-ADC In2 run U1 -> U6 at x = 102.851 mm, boxed in on the right by '
                          'U1 ADS_RESET_N and GND fanout vias; START is static during acquisition; '
                          '4.85 mm from the input-net limit (A0_6_ARCHITECTURE.md, routing record)'),
}
BLEEDS = ('R50', 'R52', 'R53')
# Vias whose drill may stay inside an SMD pad's mask opening (review R-01): pad, via
# position (mm) and the reason. Anything else found by the check fails it.
VIA_IN_PAD_EXCEPTIONS = {
    'R41.2': ((114.9559, 87.9811), 'SPI_SCLK router via in the ADS-side pad of an 0805 series '
              'resistor; the pad is enclosed on F.Cu by R41.1, BUF_SPI_MOSI, C45.2 (GND) and R42.2 (SPI_MOSI), and '
              'the via must clear the In2 SPI_MISO run, so "maze_a06.py twin --move --max-r 4" finds no '
              'position; via filled with solder before placement and joint inspected and measured through the part (bench plan steps 0.5, 1.1 and 1.11)'),
    'R141.2': ((115.2625, 118.65), 'ADS_CS2_N router via in the ADS-side pad of an 0805 series '
               'resistor; the pad is enclosed on F.Cu by BUF_ADS_CS2_N (which wraps it) and C48.2 (GND), '
               'and the via must clear the In2 SPI_MISO run, so "maze_a06.py twin --move --max-r 4" finds '
               'no position; via filled with solder before placement and joint inspected and measured through the part (bench plan steps 0.5, 1.1 and 1.11)'),
}


def seg_dist(p, a, c):
    dx, dy = c[0] - a[0], c[1] - a[1]
    ll = dx * dx + dy * dy
    t = 0 if ll == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / ll))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def net_graph(b, net):
    """Contact graph of one net's tracks, vias and pads (same copper layer, touching copper)."""
    mm = k.ToMM
    items = [t for t in b.GetTracks() if t.GetNetname() == net]
    items += [p for f in b.GetFootprints() for p in f.Pads() if p.GetNetname() == net]

    def layers(o):
        if isinstance(o, k.PCB_VIA):
            return {k.F_Cu, k.In1_Cu, k.In2_Cu, k.B_Cu}
        if isinstance(o, k.PAD):
            return {l for l in o.GetLayerSet().Seq() if k.IsCopperLayer(l)}
        return {o.GetLayer()}

    def xy(v):
        return (mm(v.x), mm(v.y))

    def touch(o1, o2):
        if not layers(o1) & layers(o2):
            return False
        for a_, b_ in ((o1, o2), (o2, o1)):
            if isinstance(a_, k.PCB_TRACK) and not isinstance(a_, k.PCB_VIA):
                s, e, w = xy(a_.GetStart()), xy(a_.GetEnd()), mm(a_.GetWidth()) / 2
                if isinstance(b_, k.PCB_VIA):
                    return seg_dist(xy(b_.GetPosition()), s, e) < w + mm(b_.GetWidth(k.F_Cu)) / 2
                if isinstance(b_, k.PAD):  # sample the centre line: tracks may cross a pad
                    n = max(1, int(math.dist(s, e) / 0.05))
                    return any(b_.HitTest(k.VECTOR2I(k.FromMM(s[0] + (e[0] - s[0]) * i / n),
                                                     k.FromMM(s[1] + (e[1] - s[1]) * i / n)))
                               for i in range(n + 1))
                s2, e2, w2 = xy(b_.GetStart()), xy(b_.GetEnd()), mm(b_.GetWidth()) / 2
                return min(seg_dist(s2, s, e), seg_dist(e2, s, e), seg_dist(s, s2, e2), seg_dist(e, s2, e2)) <= max(w, w2)
        via, pad = (o1, o2) if isinstance(o1, k.PCB_VIA) else (o2, o1)
        return isinstance(via, k.PCB_VIA) and isinstance(pad, k.PAD) and pad.HitTest(via.GetPosition())
    adj = {i: set() for i in range(len(items))}
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            if touch(items[i], items[j]):
                adj[i].add(j)
                adj[j].add(i)
    return items, adj


def reach(adj, start, dead):
    seen, stack = {start}, [start]
    while stack:
        for y in adj[stack.pop()]:
            if y not in seen and y != dead:
                seen.add(y)
                stack.append(y)
    return seen


def microstrip_pf_per_mm(w, h, t, er):
    """Hammerstad/Wheeler microstrip capacitance per mm (IPC-2141 form)."""
    z0 = 87.0 / math.sqrt(er + 1.41) * math.log(5.98 * h / (0.8 * w + t))
    eeff = (er + 1) / 2 + (er - 1) / 2 / math.sqrt(1 + 12 * h / w)
    return math.sqrt(eeff) / (299.792458 * z0) * 1e3  # pF/mm


def stripline_pf_per_mm(w, h1, h2, t, er):
    """Asymmetric stripline approximated as two embedded microstrips in parallel."""
    return sum(math.sqrt(er) / (299.792458 * 87.0 / math.sqrt(er + 1.41) *
                                math.log(5.98 * h / (0.8 * w + t))) * 1e3 for h in (h1, h2))


def main():
    board = Path(sys.argv[1]) if len(sys.argv) > 1 else PCB
    b = k.LoadBoard(str(board))
    mm = k.ToMM
    tracks = [t for t in b.GetTracks() if not isinstance(t, k.PCB_VIA)]
    vias = [t for t in b.GetTracks() if isinstance(t, k.PCB_VIA)]
    layer = b.GetLayerName
    nets = collections.defaultdict(lambda: {'length_mm': collections.Counter(), 'vias': 0, 'x_min': 1e9, 'x_max': -1e9})
    for t in tracks:
        n = nets[t.GetNetname()]
        n['length_mm'][layer(t.GetLayer())] += mm(t.GetLength())
        for p in (t.GetStart(), t.GetEnd()):
            n['x_min'] = min(n['x_min'], mm(p.x)); n['x_max'] = max(n['x_max'], mm(p.x))
    for v in vias:
        nets[v.GetNetname()]['vias'] += 1
    zones = [{'net': z.GetNetname(), 'layer': layer(z.GetLayer()), 'filled': z.IsFilled(),
              'filled_area_mm2': round(z.GetFilledArea() / 1e12, 1) if z.IsFilled() else 0} for z in b.Zones()]
    checks = []

    def check(name, ok, detail=''):
        checks.append({'name': name, 'passed': bool(ok), 'detail': detail})

    check('Tracks and vias exist', tracks and vias, f'{len(tracks)} tracks, {len(vias)} vias')
    in1 = [t for t in tracks if t.GetLayer() == k.In1_Cu]
    check('In1.Cu carries no tracks', not in1, f'{len(in1)} tracks on In1')
    zl = {(z['net'], z['layer']) for z in zones if z['filled']}
    check('GND plane on In1 and GND pour on In2 are filled', {('GND', 'In1.Cu'), ('GND', 'In2.Cu')} <= zl, str(sorted(zl)))
    narrow = [t for t in tracks if mm(t.GetWidth()) < 0.15 - 1e-6]
    check('No track narrower than 0.15 mm', not narrow, f'{len(narrow)} narrow')
    bad = [n for n in HOST_DIGITAL if n in nets and nets[n]['x_min'] < ACCEPTED_DEVIATIONS.get(n, (103.0,))[0]]
    used = [n for n in ACCEPTED_DEVIATIONS if n in nets and nets[n]['x_min'] < 103.0]
    check('Host digital nets stay right of x = 103 mm', not bad, '; '.join(
        [f'{n} {nets[n]["x_min"]:.3f}' for n in bad] +
        [f'accepted deviation {n} x_min {nets[n]["x_min"]:.3f} >= {ACCEPTED_DEVIATIONS[n][0]}: '
         f'{ACCEPTED_DEVIATIONS[n][1]}' for n in used]))
    bad = [n for n in nets if INPUT_PREFIX.match(n) and nets[n]['x_max'] > 98.0]
    check('Input nets stay left of x = 98 mm', not bad, ', '.join(f'{n} {nets[n]["x_max"]:.1f}' for n in bad))

    # Review b F-09 as sharpened by review L-01: no single via failure may cut any AVDD pad
    # (ADC supply pins, input-clamp rails, decoupling) off the bleed cluster R50/R52/R53.
    fps = {f.GetReference(): f for f in b.GetFootprints()}
    items, adj = net_graph(b, 'AVDD_5V')
    pad_i = {f'{f.GetParentFootprint().GetReference()}.{f.GetNumber()}': i for i, f in enumerate(items)
             if isinstance(f, k.PAD)}
    bleed = [pad_i[f'{r}.1'] for r in BLEEDS]
    guarded = {n: i for n, i in pad_i.items() if i not in bleed}  # test points included (review R-02)

    def from_bleeds(dead):
        r = set()
        for i in bleed:
            r |= reach(adj, i, dead)
        return r
    base = from_bleeds(None)
    detail, ok = [], True
    unreached = sorted(n for n, i in guarded.items() if i not in base)
    ok &= not unreached
    cuts = {}
    for vi in (i for i, o in enumerate(items) if isinstance(o, k.PCB_VIA)):
        r = from_bleeds(vi)
        lost = sorted(n for n, i in guarded.items() if i in base and i not in r)
        if lost:
            o = items[vi]
            cuts[f'({k.ToMM(o.GetPosition().x):.3f}, {k.ToMM(o.GetPosition().y):.3f})'] = lost
    ok &= not cuts
    nvia = sum(isinstance(o, k.PCB_VIA) for o in items)
    detail.append(f'{len(guarded)} AVDD pads (test points included) reach the bleeds; '
                  f'{nvia} AVDD vias, single-via cuts: {cuts or "none"}' + (f'; unreached {unreached}' if unreached else ''))
    seen = collections.Counter()
    for ref in BLEEDS:
        pad = [p for p in fps[ref].Pads() if p.GetNetname() == 'GND'][0]
        near = [v for v in vias if v.GetNetname() == 'GND' and
                (v.GetPosition() - pad.GetPosition()).EuclideanNorm() <= k.FromMM(3.0)]
        for v in near:
            if (v.GetPosition() - pad.GetPosition()).EuclideanNorm() <= k.FromMM(1.5):
                seen[v.m_Uuid.AsString()] += 1
        detail.append(f'{ref}.{pad.GetNumber()} GND: {len(near)} via(s) within 3 mm')
        ok &= bool(near)
    ok &= not any(c > 1 for c in seen.values())
    check('No single via failure cuts any AVDD pad, test points included, off the bleeds R50/R52/R53 '
          '(review b F-09, L-01, R-02)', ok, '; '.join(detail))

    # Review L-02: a fast digital net must not run stacked (centre lines within 0.3 mm in
    # plan, 0.21 mm apart in depth) over or under another signal net between B.Cu and In2.
    # Perpendicular crossings measure about 0.4-0.6 mm by this test; 2 mm admits them only.
    def samples(t, step=0.05):
        s, e = t.GetStart(), t.GetEnd()
        a, c = (mm(s.x), mm(s.y)), (mm(e.x), mm(e.y))
        n = max(1, int(math.dist(a, c) / step))
        return [((a[0] + (c[0] - a[0]) * (i + 0.5) / n, a[1] + (c[1] - a[1]) * (i + 0.5) / n), math.dist(a, c) / n)
                for i in range(n)]
    grid = collections.defaultdict(list)
    for t in tracks:
        if t.GetLayer() == k.In2_Cu and t.GetNetname() != 'GND':
            s, e = t.GetStart(), t.GetEnd()
            ends = ((mm(s.x), mm(s.y)), (mm(e.x), mm(e.y)))
            for gx in range(int(min(mm(s.x), mm(e.x))) - 1, int(max(mm(s.x), mm(e.x))) + 2):
                for gy in range(int(min(mm(s.y), mm(e.y))) - 1, int(max(mm(s.y), mm(e.y))) + 2):
                    grid[(gx, gy)].append((t.GetNetname(), ends))
    stacked = collections.Counter()
    for t in tracks:
        if t.GetLayer() != k.B_Cu or t.GetNetname() == 'GND':
            continue
        for p, dl in samples(t):
            for net2, (a, c) in grid[(int(p[0]), int(p[1]))]:
                if net2 != t.GetNetname() and seg_dist(p, a, c) <= 0.3:
                    stacked[(t.GetNetname(), net2)] += dl
                    break
    fast = re.compile(r'SPI_|ADS_CLK|ADS_CS|ADS_DRDY|ADS_DOUT')
    bad = {p: v for p, v in stacked.items() if v > 2.0 and (fast.search(p[0]) or fast.search(p[1]))}
    worst = ', '.join(f'{a} over {c} {v:.2f}' for (a, c), v in stacked.most_common(4))
    check('No fast digital net runs stacked over or under another signal between B.Cu and In2 for more than 2 mm '
          '(review L-02)', not bad,
          (f'over the limit: {bad}; ' if bad else '') + f'longest stacked runs (mm): {worst}')

    # Review R-01: a via drill inside an SMD pad's mask opening lets solder wick down the
    # barrel; the board tents vias, but no tent covers a hole inside an opening. DRC does not
    # flag a same-net via in a pad. The opening is the pad copper grown by its mask expansion;
    # growing it by the drill radius finds every drill that reaches into it.
    smd = [(f'{f.GetReference()}.{p.GetNumber()}', p, lay) for f in b.GetFootprints() for p in f.Pads()
           if p.GetAttribute() == k.PAD_ATTRIB_SMD for lay in (k.F_Cu, k.B_Cu) if p.IsOnLayer(lay)]
    in_pad = []
    for v in vias:
        c = v.GetPosition()
        for name, p, lay in smd:
            if (p.GetPosition() - c).EuclideanNorm() > k.FromMM(6):
                continue
            ps = k.SHAPE_POLY_SET()
            p.TransformShapeToPolygon(ps, lay, max(0, p.GetSolderMaskExpansion(lay)) + v.GetDrillValue() // 2,
                                      k.FromMM(0.005), k.ERROR_OUTSIDE)
            if ps.Contains(c):
                in_pad.append((name, v.GetNetname(), (round(mm(c.x), 4), round(mm(c.y), 4))))
    allowed = [h for h in in_pad if h[0] in VIA_IN_PAD_EXCEPTIONS and
               math.dist(h[2], VIA_IN_PAD_EXCEPTIONS[h[0]][0]) < 0.002]
    bad = [h for h in in_pad if h not in allowed]
    check("No via drill inside an SMD pad's solder-mask opening, except the listed exceptions (review R-01)",
          not bad, (f'in a pad: {bad}; ' if bad else '') + f'{len(vias)} vias scanned; accepted exceptions: ' +
          ('; '.join(f'{n} {net} {xy}: {VIA_IN_PAD_EXCEPTIONS[n][1]}' for n, net, xy in allowed) or 'none'))

    # BIASINV_U6 routing and B.Cu GND coverage below In2 segments.
    bi = nets.get('BIASINV_U6')
    cover = None
    bcu = [z for z in b.Zones() if z.GetLayer() == k.B_Cu and z.GetNetname() == 'GND' and z.IsFilled()]
    in2 = [t for t in tracks if t.GetNetname() == 'BIASINV_U6' and t.GetLayer() == k.In2_Cu]
    if in2:
        total = covered = 0.0
        for t in in2:
            s, e = t.GetStart(), t.GetEnd()
            n = max(2, int(mm(t.GetLength()) / 0.25))
            for i in range(n):
                p = k.VECTOR2I(int(s.x + (e.x - s.x) * (i + 0.5) / n), int(s.y + (e.y - s.y) * (i + 0.5) / n))
                total += 1
                covered += any(z.GetFilledPolysList(k.B_Cu).Contains(p) for z in bcu)
        cover = covered / total if total else 0
    check('BIASINV_U6 routed; any In2 length has B.Cu GND below it', bi and (not in2 or (cover or 0) >= 0.9),
          f'layers {dict(bi["length_mm"]) if bi else None}, B.Cu cover of In2 length {cover}')

    # Stray capacitance estimate for the REF match.
    cms = {k.F_Cu: lambda w: microstrip_pf_per_mm(w, PREPREG, T_OUT, ER),
           k.B_Cu: lambda w: microstrip_pf_per_mm(w, PREPREG, T_OUT, ER),
           k.In2_Cu: lambda w: stripline_pf_per_mm(w, CORE, PREPREG, T_IN, ER)}
    pad_pf = ER * E0 / PREPREG  # pF per mm2 of outer pad over the In1 plane

    def stray(net):
        c = sum(mm(t.GetLength()) * cms[t.GetLayer()](mm(t.GetWidth())) for t in tracks
                if t.GetNetname() == net and t.GetLayer() in cms)
        c += 0.3 * sum(1 for v in vias if v.GetNetname() == net)  # through via ~0.3 pF
        for f in b.GetFootprints():
            for pad in f.Pads():
                if pad.GetNetname() == net and pad.GetPosition().x >= k.FromMM(69):
                    c += pad_pf * mm(pad.GetSizeX()) * mm(pad.GetSizeY())
        return c

    eeg = {f'EEG{i}': stray(f'EEG{i}') for i in range(1, 13)}
    ref = stray('REF_FILTERED')
    mean = sum(eeg.values()) / len(eeg)
    c15 = 10.0 + mean - ref
    e12 = [0, 1.0, 1.2, 1.5, 1.8, 2.2, 2.7, 3.3, 3.9, 4.7, 5.6, 6.8, 8.2, 10, 12, 15]
    pick = min(e12, key=lambda v: abs(v - c15)) if c15 > 0.5 else 0
    estimate = {'eeg_stray_pf': {n: round(v, 2) for n, v in eeg.items()}, 'eeg_mean_pf': round(mean, 2),
                'eeg_spread_pf': round(max(eeg.values()) - min(eeg.values()), 2),
                'ref_filtered_stray_pf': round(ref, 2), 'c15_exact_pf': round(c15, 2), 'c15_nearest_pf': pick,
                'equation': 'C9 240 + C15 + 12 x 20 + C_REF = 490 + C_EEG(mean)',
                'scope': 'Estimate from saved copper, +/-30 %. Bench null of common-mode drive decides C15.'}
    result = {'manufacture_ready': False, 'board': board.name, 'kicad': k.GetBuildVersion(),
              'checks': checks, 'tracks': len(tracks), 'vias': len(vias), 'zones': zones,
              'tracks_mm_by_layer': {lname: round(v, 1) for lname, v in sum(
                  (n['length_mm'] for n in nets.values()), collections.Counter()).items()},
              'ref_match_estimate': estimate,
              'nets': {name: {'length_mm': {l: round(v, 2) for l, v in n['length_mm'].items()}, 'vias': n['vias'],
                              'x_range_mm': [round(n['x_min'], 2), round(n['x_max'], 2)]}
                       for name, n in sorted(nets.items())},
              'scope': 'Copper inventory and layout-rule checks; not a noise, return-current or impedance validation.'}
    if board == PCB:
        (A06 / 'validation' / 'routing-checks-a06.json').write_text(json.dumps(result, indent=2) + '\n',
                                                                   encoding='utf-8', newline='\n')
    else:
        print('checked', board, '(nothing written)')
    passed = sum(c['passed'] for c in checks)
    print(f'{len(tracks)} tracks, {len(vias)} vias; routing checks {passed}/{len(checks)}')
    for c in checks:
        if not c['passed']:
            print('FAIL:', c['name'], '|', c['detail'])
    print(f'REF stray {ref:.1f} pF, EEG mean {mean:.1f} pF (spread {estimate["eeg_spread_pf"]}); '
          f'C15 exact {c15:.1f} pF -> {pick} pF')
    raise SystemExit(0 if passed == len(checks) else 1)


if __name__ == '__main__':
    main()
