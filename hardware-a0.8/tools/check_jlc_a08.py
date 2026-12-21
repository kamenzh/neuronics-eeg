#!/usr/bin/env python3
"""Measure the A0.8 board against JLCPCB's published PCB capabilities (read-only; prompt M4 step 4).

A copy of the A0.6 capability check with A0.8 paths. A0.8 adds a verdict: every measured
value is compared with its limit, failures are printed and the exit status is 1 on any FAIL.

Run with KiCad's bundled Python. The board is loaded, never saved. Results go to
validation/jlc-capability-a08.json and are printed as a table. Limits are from
https://jlcpcb.com/capabilities/pcb-capabilities as read for A0.5 on 2026-12-06
(4-layer, 1 oz outer, 0.5 oz inner); they are repeated here so a change is visible.
"""
import itertools
import json
import math
import sys
from pathlib import Path

import pcbnew as k

A08 = Path(__file__).resolve().parents[1]
PCB = Path(sys.argv[1]) if len(sys.argv) > 1 else A08 / 'kicad' / 'neuronic_a08.kicad_pcb'
OUT = A08 / 'validation' / 'jlc-capability-a08.json'

LIMITS = {
    'track_width_mm': 0.09, 'clearance_mm': 0.09, 'via_drill_mm': 0.15, 'via_pad_mm': 0.25,
    'pth_annular_mm': 0.15, 'pth_annular_recommended_mm': 0.20, 'slot_width_mm': 0.5,
    'hole_gap_pad_mm': 0.45, 'hole_gap_via_mm': 0.2, 'copper_edge_mm': 0.2,
    'inner_plane_pth_mm': 0.3, 'inner_plane_via_mm': 0.2, 'mask_web_green_mm': 0.10,
    'silk_line_mm': 0.15, 'silk_text_height_mm': 1.0,
}
# GB-007 (2A): project rules checked exactly (not JLC limits): every via keeps the 0.10 mm annular-ring screen
# (board rule min_via_annular_width) on every copper layer, 16 plated slots 2.10 x 4.20 mm, no In1 tracks.
PROJECT = {'via_ring_all_layers_mm': 0.10, 'slot_count': 16, 'slot_size_mm': (2.1, 4.2), 'in1_tracks': 0}


def mm(v):
    return round(k.ToMM(v), 4)


def holes(b):
    """(x, y, radius, kind, ref) for every drilled hole; slots use their half-width."""
    out = []
    for f in b.GetFootprints():
        for p in f.Pads():
            d = p.GetDrillSize()
            if d.x <= 0:
                continue
            kind = 'npth' if p.GetAttribute() == k.PAD_ATTRIB_NPTH else 'pth'
            out.append((p.GetPosition().x, p.GetPosition().y, min(d.x, d.y) / 2, max(d.x, d.y) / 2,
                        kind, f'{f.GetReference()}.{p.GetNumber()}', p))
    for t in b.GetTracks():
        if isinstance(t, k.PCB_VIA):
            r = t.GetDrillValue() / 2
            out.append((t.GetPosition().x, t.GetPosition().y, r, r, 'via', t.GetNetname(), t))
    return out


def plane_gap(b, layer, x, y, r):
    """Distance from a hole wall to the nearest filled copper of zones on the layer (mm)."""
    lo, hi = 0, k.FromMM(3)
    polys = [z.GetFilledPolysList(layer) for z in b.Zones() if z.IsOnLayer(layer)]
    p = k.VECTOR2I(int(x), int(y))
    if not any(ps.Collide(p, int(r + hi)) for ps in polys):
        return None
    while hi - lo > 1000:  # 1 um
        mid = (lo + hi) // 2
        if any(ps.Collide(p, int(r + mid)) for ps in polys):
            hi = mid
        else:
            lo = mid
    return mm(hi)


def main():
    b = k.LoadBoard(str(PCB))
    b.BuildConnectivity()
    res = {'board': PCB.name, 'kicad': k.Version(), 'limits': LIMITS}
    bb = b.GetBoardEdgesBoundingBox()
    res['outline_mm'] = [mm(bb.GetWidth()), mm(bb.GetHeight())]
    res['copper_layers'] = b.GetCopperLayerCount()
    ds = b.GetDesignSettings()
    res['rule_min_clearance_mm'] = mm(ds.m_MinClearance)
    res['rule_copper_edge_mm'] = mm(ds.m_CopperEdgeClearance)
    netclasses = ds.m_NetSettings.GetNetclasses()
    res['netclass_clearance_mm'] = {str(n): mm(c.GetClearance()) for n, c in netclasses.items()}
    res['netclass_clearance_mm']['Default'] = mm(ds.m_NetSettings.GetDefaultNetclass().GetClearance())

    tracks = [t for t in b.GetTracks() if not isinstance(t, k.PCB_VIA)]
    vias = [t for t in b.GetTracks() if isinstance(t, k.PCB_VIA)]
    res['track_count'] = len(tracks)
    res['track_min_width_mm'] = min(mm(t.GetWidth()) for t in tracks)
    res['track_widths_mm'] = sorted({mm(t.GetWidth()) for t in tracks})
    res['via_count'] = len(vias)
    res['via_drill_mm'] = sorted({mm(v.GetDrillValue()) for v in vias})
    res['via_pad_mm'] = sorted({mm(v.GetWidth(k.F_Cu)) for v in vias})
    res['inner_tracks'] = {'In1.Cu': sum(t.GetLayer() == k.In1_Cu for t in tracks),
                           'In2.Cu': sum(t.GetLayer() == k.In2_Cu for t in tracks)}

    hs = holes(b)
    rings, slots = [], []
    for x, y, rmin, rmax, kind, ref, p in hs:
        if kind != 'pth':
            continue
        size = p.GetSize(k.F_Cu)
        d = p.GetDrillSize()
        rings.append((mm(min(size.x - d.x, size.y - d.y) / 2), ref))
        if d.x != d.y:
            slots.append((mm(min(d.x, d.y)), mm(max(d.x, d.y)), ref))
    res['pth_annular_min_mm'] = min(rings)
    res['slots'] = {'count': len(slots), 'sizes_mm': sorted({(s[0], s[1]) for s in slots}),
                    'length_over_width_min': round(min(s[1] / s[0] for s in slots), 3) if slots else None}

    gaps = {'pad-pad': (1e9, ''), 'via-via': (1e9, ''), 'via-pad': (1e9, '')}
    for a, c in itertools.combinations(hs, 2):
        # Wall-to-wall distance; slots are treated as circles of their half-width at the
        # centre, which over-estimates gaps only along the slot axis (checked below).
        dist = math.hypot(a[0] - c[0], a[1] - c[1]) - a[3] - c[3]
        key = 'via-via' if a[4] == c[4] == 'via' else 'via-pad' if 'via' in (a[4], c[4]) else 'pad-pad'
        if dist < gaps[key][0]:
            gaps[key] = (dist, f'{a[5]} / {c[5]}')
    res['hole_gap_min_mm'] = {key: [mm(v[0]), v[1]] for key, v in gaps.items()}

    edge = None
    for t in tracks:
        for pnt in (t.GetStart(), t.GetEnd()):
            dd = min(pnt.x - bb.GetLeft(), bb.GetRight() - pnt.x, pnt.y - bb.GetTop(), bb.GetBottom() - pnt.y) - t.GetWidth() / 2
            edge = dd if edge is None else min(edge, dd)
    for v in vias:
        pnt = v.GetPosition()
        dd = min(pnt.x - bb.GetLeft(), bb.GetRight() - pnt.x, pnt.y - bb.GetTop(), bb.GetBottom() - pnt.y) - v.GetWidth(k.F_Cu) / 2
        edge = min(edge, dd)
    res['track_via_to_edge_min_mm'] = mm(edge)

    plane = {}
    for kind in ('pth', 'npth', 'via'):
        worst = None
        for x, y, rmin, rmax, kd, ref, p in hs:
            if kd != kind or (kind != 'npth' and p.GetNetname() == 'GND'):
                continue
            g = plane_gap(b, k.In1_Cu, x, y, rmax)
            if g is not None and (worst is None or g < worst[0]):
                worst = (g, ref)
        plane[kind] = worst
    res['in1_plane_to_hole_min_mm'] = plane

    web = (1e9, '')
    pads = [(f.GetReference(), p, layer) for layer in (k.F_Mask, k.B_Mask)
            for f in b.GetFootprints() for p in f.Pads() if p.IsOnLayer(layer)]
    for (ra, pa, la), (rc, pc, lc) in itertools.combinations(pads, 2):
        if la != lc:
            continue
        if abs(pa.GetPosition().x - pc.GetPosition().x) > k.FromMM(5) or \
                abs(pa.GetPosition().y - pc.GetPosition().y) > k.FromMM(5):
            continue
        sa, sc = pa.GetEffectiveShape(la), pc.GetEffectiveShape(la)
        lo, hi = 0, k.FromMM(1)
        if sa.Collide(sc, 0):
            web = min(web, (0, f'{ra}.{pa.GetNumber()} / {rc}.{pc.GetNumber()}'))
            continue
        if not sa.Collide(sc, hi):
            continue
        while hi - lo > 1000:
            mid = (lo + hi) // 2
            if sa.Collide(sc, mid):
                hi = mid
            else:
                lo = mid
        exp = pa.GetSolderMaskExpansion(la) + pc.GetSolderMaskExpansion(la)
        web = min(web, ((hi - exp) / 1e6, f'{ra}.{pa.GetNumber()} / {rc}.{pc.GetNumber()}'))
    res['mask_web_min_mm'] = [round(web[0], 4), web[1]]

    silk_lines, texts = [], []
    for d in list(b.GetDrawings()) + [d for f in b.GetFootprints() for d in f.GraphicalItems()]:
        if d.GetLayer() not in (k.F_SilkS, k.B_SilkS):
            continue
        if isinstance(d, (k.PCB_TEXT, k.PCB_TEXTBOX)):
            texts.append((mm(d.GetTextHeight()), mm(d.GetTextThickness()), d.GetText()[:24]))
        elif hasattr(d, 'GetWidth') and d.GetWidth() > 0:
            silk_lines.append(mm(d.GetWidth()))
    for f in b.GetFootprints():
        for t in (f.Reference(), f.Value()):
            if t.IsVisible() and t.GetLayer() in (k.F_SilkS, k.B_SilkS):
                texts.append((mm(t.GetTextHeight()), mm(t.GetTextThickness()), t.GetText()[:24]))
    res['silk_line_min_mm'] = min(silk_lines) if silk_lines else None
    res['silk_text_min'] = sorted(texts)[:3]

    L = LIMITS
    pa = res['pth_annular_min_mm'][0]
    plane = res['in1_plane_to_hole_min_mm']
    verdict = [
        ('track width', res['track_min_width_mm'], L['track_width_mm']),
        # the board minimum is a floor (0 = unset); the netclass clearance is what DRC enforces above it
        ('rule clearance', max(res['rule_min_clearance_mm'], min(res['netclass_clearance_mm'].values())), L['clearance_mm']),
        ('via drill', min(res['via_drill_mm']), L['via_drill_mm']),
        ('via pad', min(res['via_pad_mm']), L['via_pad_mm']),
        ('PTH annular ring', pa, L['pth_annular_mm']),
        ('slot width', min((w for w, _ in res['slots']['sizes_mm']), default=9.9), L['slot_width_mm']),
        ('hole gap pad-pad', res['hole_gap_min_mm']['pad-pad'][0], L['hole_gap_pad_mm']),
        ('hole gap via-via', res['hole_gap_min_mm']['via-via'][0], L['hole_gap_via_mm']),
        ('hole gap via-pad', res['hole_gap_min_mm']['via-pad'][0], L['hole_gap_via_mm']),
        ('copper to edge', res['track_via_to_edge_min_mm'], L['copper_edge_mm']),
        ('In1 plane to PTH', plane['pth'][0] if plane['pth'] else 9.9, L['inner_plane_pth_mm']),
        ('In1 plane to NPTH', plane['npth'][0] if plane['npth'] else 9.9, L['inner_plane_pth_mm']),
        ('In1 plane to via', plane['via'][0] if plane['via'] else 9.9, L['inner_plane_via_mm']),
        ('solder-mask web', res['mask_web_min_mm'][0], L['mask_web_green_mm']),
        ('silkscreen stroke', res['silk_line_min_mm'] if res['silk_line_min_mm'] is not None else 9.9, L['silk_line_mm']),
        ('silkscreen text height', min((t[0] for t in res['silk_text_min']), default=9.9), L['silk_text_height_mm']),
        ('silkscreen text stroke', min((t[1] for t in res['silk_text_min']), default=9.9), L['silk_line_mm']),
    ]
    res['verdict'] = [{'item': n, 'value_mm': v, 'limit_mm': lim, 'ok': v >= lim - 1e-6} for n, v, lim in verdict]
    rings_v = [(mm((v.GetWidth(layer) - v.GetDrillValue()) / 2), v.m_Uuid.AsString()[:8])
               for v in vias for layer in (k.F_Cu, k.In1_Cu, k.In2_Cu, k.B_Cu)]
    res['via_ring_min_all_layers_mm'] = min(rings_v) if rings_v else None
    res['via_pad_by_layer_mm'] = {name: sorted({mm(v.GetWidth(layer)) for v in vias})
                                  for name, layer in (('F.Cu', k.F_Cu), ('In1.Cu', k.In1_Cu), ('In2.Cu', k.In2_Cu), ('B.Cu', k.B_Cu))}
    exact = [
        ('In1 signal tracks (project: 0)', res['inner_tracks']['In1.Cu'], PROJECT['in1_tracks']),
        ('plated slot count (project: 16)', res['slots']['count'], PROJECT['slot_count']),
        ('plated slot sizes (project: 2.10 x 4.20 mm)', res['slots']['sizes_mm'], [PROJECT['slot_size_mm']]),
    ]
    res['verdict'] += [{'item': n, 'value_mm': v, 'limit_mm': want, 'ok': v == want} for n, v, want in exact]
    res['verdict'].append({'item': 'via annular ring on every copper layer (project screen 0.10 mm)',
                           'value_mm': res['via_ring_min_all_layers_mm'][0] if rings_v else None,
                           'limit_mm': PROJECT['via_ring_all_layers_mm'],
                           'ok': bool(rings_v) and res['via_ring_min_all_layers_mm'][0] >= PROJECT['via_ring_all_layers_mm'] - 1e-6})
    if PCB.resolve() == (A08 / 'kicad' / 'neuronic_a08.kicad_pcb').resolve():   # only the saved board writes the record
        OUT.write_text(json.dumps(res, indent=2, default=str) + '\n', encoding='utf-8', newline='\n')
    for key, val in res.items():
        if key not in ('limits', 'verdict'):
            print(f'{key}: {val}')
    bad = [r for r in res['verdict'] if not r['ok']]
    for r in bad:
        print(f"  FAIL {r['item']}: {r['value_mm']} mm < {r['limit_mm']} mm")
    print(f"jlc {'FAIL' if bad else 'PASS'}: {len(res['verdict']) - len(bad)}/{len(res['verdict'])} limits met "
          f"(JLCPCB published capabilities as read 2026-12-06)")
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
