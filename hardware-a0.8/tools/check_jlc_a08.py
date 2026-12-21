#!/usr/bin/env python3
"""Measure the A0.8 board against JLCPCB's published PCB capabilities (read-only; Phase 2D).

Verifies published JLCPCB 4-layer capabilities alongside project-exact constraints:
  - Centerline board outline (94.00 x 100.00 mm) alongside stroked bounding box (94.05 x 100.05 mm);
  - Native KiCad 10 `(stackup ...)` physical specification matching JLC04161H-7628:
      1.60 mm nominal thickness, ENIG finish, 1 oz (0.035 mm) outer copper, 0.5 oz finished
      (0.0152 mm) inner copper, 0.2104 / 1.065 / 0.2104 mm dielectrics, green mask, white silkscreen;
  - Via covering configuration: tenting yes/yes, plugging no/no (enforcing the 0.35 mm
    JLCPCB plugged-via prohibition against all F.Mask/B.Mask openings).

Run with KiCad's bundled Python. The board is loaded, never saved. Writes
validation/jlc-capability-a08.json ONLY when invoked on the saved repository board path.
Limits are from https://jlcpcb.com/capabilities/pcb-capabilities and https://jlcpcb.com/impedance
(4-layer JLC04161H-7628, 1 oz outer, 0.5 oz finished inner, verified 2026-12-20).
"""
import itertools
import json
import math
import re
import sys
from pathlib import Path

import pcbnew as k

A08 = Path(__file__).resolve().parents[1]
SAVED = A08 / 'kicad' / 'neuronic_a08.kicad_pcb'
PCB = Path(sys.argv[1]) if len(sys.argv) > 1 else SAVED
OUT = A08 / 'validation' / 'jlc-capability-a08.json'
COPPER_LAYERS = (('F.Cu', k.F_Cu), ('In1.Cu', k.In1_Cu), ('In2.Cu', k.In2_Cu), ('B.Cu', k.B_Cu))

LIMITS = {
    'track_width_mm': 0.09, 'clearance_mm': 0.09, 'via_drill_mm': 0.15, 'via_pad_mm': 0.25,
    'pth_annular_mm': 0.15, 'pth_annular_recommended_mm': 0.20, 'slot_width_mm': 0.5,
    'hole_gap_pad_mm': 0.45, 'hole_gap_via_mm': 0.2, 'copper_edge_mm': 0.2,
    'inner_plane_pth_mm': 0.3, 'inner_plane_via_mm': 0.2, 'mask_web_green_mm': 0.10,
    'silk_line_mm': 0.15, 'silk_text_height_mm': 1.0,
    'plugged_via_mask_min_mm': 0.35,
}
# Project-exact constraints (not relaxed JLC minimums)
PROJECT = {
    'via_ring_all_layers_mm': 0.10,
    'slot_count': 16,
    'slot_size_mm': (2.1, 4.2),
    'in1_tracks': 0,
    'outline_centerline_mm': [94.0, 100.0],
    'board_thickness_mm': 1.6,
    'copper_finish': 'ENIG',
    'stackup_copper_mm': {'F.Cu': 0.035, 'In1.Cu': 0.0152, 'In2.Cu': 0.0152, 'B.Cu': 0.035},
    'stackup_dielectric_mm': {'dielectric 1': 0.2104, 'dielectric 2': 1.065, 'dielectric 3': 0.2104},
    'mask_color': 'Green',
    'silk_color': 'White',
}


def mm(v):
    return round(k.ToMM(v), 4)


def parse_pcb_stackup_and_via_covering(pcb_path: Path) -> dict:
    """Parse (general (thickness ...)), (setup (stackup ...)), (tenting ...), (plugging ...)
    directly from the KiCad 10 S-expression header (read-only)."""
    head = pcb_path.read_text(encoding='utf-8', errors='replace')[:12000]
    m_thk = re.search(r'\(general\s+.*?\(thickness\s+([0-9.]+)\)', head, re.S)
    m_setup = re.search(r'\t\(setup\b.*?\n\t\)', head, re.S)
    setup_txt = m_setup.group(0) if m_setup else ''
    m_st = re.search(r'\(stackup\b(.*?)\n\t\t\)', setup_txt, re.S)
    st_txt = m_st.group(1) if m_st else ''

    layers = {}
    if st_txt:
        for m in re.finditer(r'\(layer\s+"([^"]+)"(.*?)\n\t\t\t\)', st_txt, re.S):
            name, body = m.group(1), m.group(2)
            entry = {}
            for key, pat in (
                ('type', r'\(type\s+"([^"]+)"\)'),
                ('color', r'\(color\s+"([^"]+)"\)'),
                ('material', r'\(material\s+"([^"]+)"\)'),
                ('thickness', r'\(thickness\s+([0-9.]+)\)'),
                ('epsilon_r', r'\(epsilon_r\s+([0-9.]+)\)'),
                ('loss_tangent', r'\(loss_tangent\s+([0-9.]+)\)'),
            ):
                mm_k = re.search(pat, body)
                if mm_k:
                    val = mm_k.group(1)
                    entry[key] = float(val) if key in ('thickness', 'epsilon_r', 'loss_tangent') else val
            layers[name] = entry

    m_fin = re.search(r'\(copper_finish\s+"([^"]+)"\)', st_txt)
    m_dc = re.search(r'\(dielectric_constraints\s+(yes|no)\)', st_txt)

    def parse_side_flags(token):
        m = re.search(rf'\({token}\s*\(front\s+(yes|no)\)\s*\(back\s+(yes|no)\)\s*\)', setup_txt, re.S)
        return {'front': m.group(1), 'back': m.group(2)} if m else None

    return {
        'present': bool(m_st),
        'general_thickness_mm': float(m_thk.group(1)) if m_thk else None,
        'copper_finish': m_fin.group(1) if m_fin else None,
        'dielectric_constraints': m_dc.group(1) if m_dc else None,
        'layers': layers,
        'tenting': parse_side_flags('tenting'),
        'plugging': parse_side_flags('plugging'),
    }


def holes(b):
    """(x, y, rmin, rmax, kind, ref, obj) for every drilled hole; slots use their half-width."""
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
    polys = [z.GetFilledPolysList(layer) for z in b.Zones() if z.IsOnLayer(layer) and z.IsFilled()]
    if not polys:
        return None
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
    if PCB.resolve() == SAVED.resolve() and OUT.exists():
        OUT.unlink()   # never leave stale PASS record on error
    b = k.LoadBoard(str(PCB))
    b.BuildConnectivity()
    res = {'board': PCB.name, 'kicad': k.Version(), 'limits': LIMITS}
    bb = b.GetBoardEdgesBoundingBox()
    res['outline_mm'] = [mm(bb.GetWidth()), mm(bb.GetHeight())]
    edges = [d for d in b.GetDrawings() if d.GetLayer() == k.Edge_Cuts]
    if edges:
        ex = [pt.x for d in edges for pt in (d.GetStart(), d.GetEnd())]
        ey = [pt.y for d in edges for pt in (d.GetStart(), d.GetEnd())]
        res['outline_centerline_mm'] = [mm(max(ex) - min(ex)), mm(max(ey) - min(ey))]
    else:
        res['outline_centerline_mm'] = None
    res['copper_layers'] = b.GetCopperLayerCount()
    res['stackup'] = parse_pcb_stackup_and_via_covering(PCB)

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
    res['via_pad_mm'] = sorted({mm(v.GetWidth(layer)) for v in vias for _, layer in COPPER_LAYERS})
    res['inner_tracks'] = {'In1.Cu': sum(t.GetLayer() == k.In1_Cu for t in tracks),
                           'In2.Cu': sum(t.GetLayer() == k.In2_Cu for t in tracks)}

    hs = holes(b)
    rings, slots = [], []
    for x, y, rmin, rmax, kind, ref, p in hs:
        if kind != 'pth':
            continue
        d = p.GetDrillSize()
        for lname, layer in COPPER_LAYERS:
            size = p.GetSize(layer)
            rings.append((mm(min(size.x - d.x, size.y - d.y) / 2), f'{ref}@{lname}'))
        if d.x != d.y:
            slots.append((mm(min(d.x, d.y)), mm(max(d.x, d.y)), ref))
    res['pth_annular_min_mm'] = min(rings) if rings else None
    res['slots'] = {'count': len(slots), 'sizes_mm': sorted({(s[0], s[1]) for s in slots}),
                    'length_over_width_min': round(min(s[1] / s[0] for s in slots), 3) if slots else None}

    gaps = {'pad-pad': (1e9, ''), 'via-via': (1e9, ''), 'via-pad': (1e9, '')}
    for a, c in itertools.combinations(hs, 2):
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
        max_w = max(v.GetWidth(layer) for _, layer in COPPER_LAYERS)
        dd = min(pnt.x - bb.GetLeft(), bb.GetRight() - pnt.x, pnt.y - bb.GetTop(), bb.GetBottom() - pnt.y) - max_w / 2
        edge = dd if edge is None else min(edge, dd)
    res['track_via_to_edge_min_mm'] = mm(edge) if edge is not None else None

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
        sa, sc = pa.GetEffectiveShape(la), pc.GetEffectiveShape(lc)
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
        exp = pa.GetSolderMaskExpansion(la) + pc.GetSolderMaskExpansion(lc)
        web = min(web, ((hi - exp) / 1e6, f'{ra}.{pa.GetNumber()} / {rc}.{pc.GetNumber()}'))
    res['mask_web_min_mm'] = [round(web[0], 4), web[1]] if web[0] < 1e8 else None

    # Plugged-via prohibition screen (JLCPCB >= 0.35 mm via-to-mask rule)
    drill_lt_350_vias = set()
    for mlay in (k.F_Mask, k.B_Mask):
        mpads = [p for _, p, l in pads if l == mlay]
        for v in vias:
            vp = v.GetPosition()
            vr = v.GetDrillValue() / 2.0
            for p in mpads:
                if (p.GetPosition() - vp).EuclideanNorm() > k.FromMM(6.0):
                    continue
                ps = k.SHAPE_POLY_SET()
                p.TransformShapeToPolygon(ps, mlay, p.GetSolderMaskExpansion(mlay), k.FromMM(0.002), k.ERROR_OUTSIDE)
                d_mm = (0 if ps.Contains(vp) else ps.Distance(vp) - vr) / 1e6
                if d_mm < LIMITS['plugged_via_mask_min_mm']:
                    drill_lt_350_vias.add(v.m_Uuid.AsString()[:8])
                    break
    res['vias_drill_lt_035_mask_count'] = len(drill_lt_350_vias)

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
    res['silk_text_min_stroke'] = sorted(texts, key=lambda t: (t[1], t[0]))[:3]

    L = LIMITS
    pa = res['pth_annular_min_mm'][0] if res['pth_annular_min_mm'] is not None else None
    plane = res['in1_plane_to_hole_min_mm']
    verdict = [
        ('track width', res['track_min_width_mm'], L['track_width_mm']),
        ('rule clearance', max(res['rule_min_clearance_mm'], min(res['netclass_clearance_mm'].values())), L['clearance_mm']),
        ('via drill', min(res['via_drill_mm']) if res['via_drill_mm'] else None, L['via_drill_mm']),
        ('via pad', min(res['via_pad_mm']) if res['via_pad_mm'] else None, L['via_pad_mm']),
        ('PTH annular ring (all layers)', pa, L['pth_annular_mm']),
        ('slot width', min((w for w, _ in res['slots']['sizes_mm']), default=None), L['slot_width_mm']),
        ('hole gap pad-pad', res['hole_gap_min_mm']['pad-pad'][0], L['hole_gap_pad_mm']),
        ('hole gap via-via', res['hole_gap_min_mm']['via-via'][0], L['hole_gap_via_mm']),
        ('hole gap via-pad', res['hole_gap_min_mm']['via-pad'][0], L['hole_gap_via_mm']),
        ('copper to edge', res['track_via_to_edge_min_mm'], L['copper_edge_mm']),
        ('In1 plane to PTH', plane['pth'][0] if plane['pth'] else None, L['inner_plane_pth_mm']),
        ('In1 plane to NPTH', plane['npth'][0] if plane['npth'] else None, L['inner_plane_pth_mm']),
        ('In1 plane to via', plane['via'][0] if plane['via'] else None, L['inner_plane_via_mm']),
        ('solder-mask web', res['mask_web_min_mm'][0] if res['mask_web_min_mm'] is not None else None, L['mask_web_green_mm']),
        ('silkscreen stroke', res['silk_line_min_mm'], L['silk_line_mm']),
        ('silkscreen text height', min((t[0] for t in texts), default=None), L['silk_text_height_mm']),
        ('silkscreen text stroke', min((t[1] for t in texts), default=None), L['silk_line_mm']),
    ]
    res['verdict'] = [{'item': n, 'value_mm': v, 'limit_mm': lim, 'ok': (v is not None and v >= lim - 1e-6)} for n, v, lim in verdict]
    rings_v = [(mm((v.GetWidth(layer) - v.GetDrillValue()) / 2), v.m_Uuid.AsString()[:8])
               for v in vias for layer in (k.F_Cu, k.In1_Cu, k.In2_Cu, k.B_Cu)]
    res['via_ring_min_all_layers_mm'] = min(rings_v) if rings_v else None
    res['via_pad_by_layer_mm'] = {name: sorted({mm(v.GetWidth(layer)) for v in vias})
                                  for name, layer in (('F.Cu', k.F_Cu), ('In1.Cu', k.In1_Cu), ('In2.Cu', k.In2_Cu), ('B.Cu', k.B_Cu))}

    st = res['stackup']
    st_layers = st.get('layers', {})
    cu_got = {k_: st_layers.get(k_, {}).get('thickness') for k_ in PROJECT['stackup_copper_mm']}
    di_got = {k_: st_layers.get(k_, {}).get('thickness') for k_ in PROJECT['stackup_dielectric_mm']}
    mask_colors = [st_layers.get('F.Mask', {}).get('color'), st_layers.get('B.Mask', {}).get('color')]
    silk_colors = [st_layers.get('F.SilkS', {}).get('color'), st_layers.get('B.SilkS', {}).get('color')]

    exact = [
        ('In1 signal tracks (project: 0)', res['inner_tracks']['In1.Cu'], PROJECT['in1_tracks']),
        ('plated slot count (project: 16)', res['slots']['count'], PROJECT['slot_count']),
        ('plated slot sizes (project: 2.10 x 4.20 mm)', res['slots']['sizes_mm'], [PROJECT['slot_size_mm']]),
        ('outline centerline (project: 94.00 x 100.00 mm)', res['outline_centerline_mm'], PROJECT['outline_centerline_mm']),
        ('physical stackup present', st['present'], True),
        ('board nominal thickness (1.60 mm)', st['general_thickness_mm'], PROJECT['board_thickness_mm']),
        ('copper surface finish (ENIG)', st['copper_finish'], PROJECT['copper_finish']),
        ('stackup copper thicknesses (1 oz / 0.5 oz finished)', cu_got, PROJECT['stackup_copper_mm']),
        ('stackup dielectric thicknesses (JLC04161H-7628)', di_got, PROJECT['stackup_dielectric_mm']),
        ('solder mask colors (Green/Green)', mask_colors, [PROJECT['mask_color'], PROJECT['mask_color']]),
        ('silkscreen colors (White/White)', silk_colors, [PROJECT['silk_color'], PROJECT['silk_color']]),
        ('via covering tented both sides', st['tenting'], {'front': 'yes', 'back': 'yes'}),
        ('via plugging disabled (prohibited by <0.35 mm rule)', st['plugging'], {'front': 'no', 'back': 'no'}),
    ]
    res['verdict'] += [{'item': n, 'value_mm': v, 'limit_mm': want, 'ok': v == want} for n, v, want in exact]
    res['verdict'].append({'item': 'via annular ring on every copper layer (project screen 0.10 mm)',
                           'value_mm': res['via_ring_min_all_layers_mm'][0] if rings_v else None,
                           'limit_mm': PROJECT['via_ring_all_layers_mm'],
                           'ok': bool(rings_v) and res['via_ring_min_all_layers_mm'][0] >= PROJECT['via_ring_all_layers_mm'] - 1e-6})
    if PCB.resolve() == (A08 / 'kicad' / 'neuronic_a08.kicad_pcb').resolve():   # only the saved board writes the record
        OUT.write_text(json.dumps(res, indent=2, default=str) + '\n', encoding='utf-8', newline='\n')
    for key, val in res.items():
        if key not in ('limits', 'verdict', 'stackup'):
            print(f'{key}: {val}')
    print(f"stackup_summary: present={st['present']}, finish={st['copper_finish']!r}, "
          f"thickness={st['general_thickness_mm']} mm, copper={cu_got}, dielectrics={di_got}")
    bad = [r for r in res['verdict'] if not r['ok']]
    for r in bad:
        print(f"  FAIL {r['item']}: {r['value_mm']} != {r['limit_mm']}")
    print(f"jlc {'FAIL' if bad else 'PASS'}: {len(res['verdict']) - len(bad)}/{len(res['verdict'])} limits met "
          f"(JLCPCB published capabilities + JLC04161H-7628 stackup, verified 2026-12-20)")
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
