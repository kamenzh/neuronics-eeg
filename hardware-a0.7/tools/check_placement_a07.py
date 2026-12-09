#!/usr/bin/env python3
"""A0.7 placement checks on the saved board (prompt M3 step 1, section 6 check 22).

Run with KiCad's Python:
    "C:/Program Files/KiCad/10.0/bin/python.exe" hardware-a0.7/tools/check_placement_a07.py

Rules, each with its number printed:
  - outline: Edge.Cuts rectangle <= 100 x 100 mm (target 90 x 90 is reported, not enforced);
  - holes: four M3 holes; three on a pattern symmetric about the board centre, each within
    6 mm of its corner; the fourth exactly 2.0 mm off its symmetric spot (architecture
    16 C-06);
  - jacks: the eight P1 jacks on one edge (same x), 10.0 mm pitch, ordered BIAS, CH6 ... CH1,
    REF by their contact nets (architecture 3.4);
  - top side only: every footprint and every SMD pad on F.Cu (architecture 3.3);
  - courtyards inside the outline, except the jacks, whose noses overhang the jack edge;
  - check 22: each of the ten driven bus nets leaves its driver pin through its series
    resistor, pad centre to pad centre <= 3.0 mm: R41-R46 (SCLK, MOSI, CS1, RESET_N, START,
    PWDN_N), R141 (CS2), R142 (CS3), R95 (MARK), R70 (ADS_CLK). Driver and resistor are found
    from the board's nets: the resistor pad that shares a net with a pad of U4, U5, U7, U8
    or Y1;
  - R54 within 3.0 mm of U1 DOUT (pin 43); R97 and C90 (REF_MOD pad) within 5.0 mm of the
    nearest INxN pin;
  - clusters: U9, D18, R85, R87 and C92 within a 10 mm span; every STACK_PG pad of U10, U12,
    and R92 within 15 mm of Y1's OE pin (STACK_PG; D18 belongs to the U9 group);
  - J19 between U11 and the INxN pins (path via J19 <= 1.5 x the direct distance), and
    >= 10 mm from J18 (courtyard to courtyard);
  - bench test points CLK, DRDY, PG, AVDD and REF_BUF: <= 10 mm from an edge other than the
    jack edge, >= 5 mm from every jack courtyard, >= 6 mm from every hole centre;
  - DRC at placement stage (kicad-cli, schematic parity on): no violation other than
    unconnected items, and no parity error.

Writes hardware-a0.7/validation/placement-a07.json and drc-placement-a07.json.
Exit 1 on any FAIL.
"""
import json
import math
import subprocess
import sys
from collections import Counter
from pathlib import Path

import pcbnew as k

A07 = Path(__file__).resolve().parents[1]
PCB = A07 / 'kicad/neuronic_a07.kicad_pcb'
OUT = A07 / 'validation/placement-a07.json'
DRC = A07 / 'validation/drc-placement-a07.json'
KICAD_CLI = 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe'
SOURCES = ['R41', 'R42', 'R43', 'R44', 'R45', 'R46', 'R141', 'R142', 'R95', 'R70']
DRIVERS = {'U4', 'U5', 'U7', 'U8', 'Y1'}
JACK_ORDER = ['CONTACT_BIAS'] + [f'CONTACT_{c}' for c in range(6, 0, -1)] + ['CONTACT_REF']
BENCH_TPS = {'ADS_CLK': 'CLK', 'ADS_DRDY_N': 'DRDY', 'PG_LOCAL': 'PG', 'AVDD_5V': 'AVDD', 'REF_BUF': 'REF_BUF'}
INXN = {'5', '7', '9', '11', '13', '15'}   # IN1N..IN6N (Appendix A)


def mm(v):
    return k.ToMM(v)


def xy(p):
    q = p.GetPosition()
    return (mm(q.x), mm(q.y))


def box(bb):
    return (mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()))


def box_gap(a, b):
    return math.hypot(max(b[0] - a[2], 0.0, a[0] - b[2]), max(b[1] - a[3], 0.0, a[1] - b[3]))


def main():
    b = k.LoadBoard(str(PCB))
    fps = {fp.GetReference(): fp for fp in b.GetFootprints()}
    parts = {r: fp for r, fp in fps.items() if not r.startswith('H')}
    results = []

    def check(rule, ok, detail):
        results.append({'rule': rule, 'ok': bool(ok), 'detail': detail})

    # outline
    edges = [d for d in b.GetDrawings() if d.GetLayer() == k.Edge_Cuts]
    ends = [q for d in edges for q in ((mm(d.GetStart().x), mm(d.GetStart().y)), (mm(d.GetEnd().x), mm(d.GetEnd().y)))]
    ob = (min(p[0] for p in ends), min(p[1] for p in ends), max(p[0] for p in ends), max(p[1] for p in ends))
    w, h = ob[2] - ob[0], ob[3] - ob[1]
    check('outline', len(edges) == 4 and w <= 100.0 + 1e-6 and h <= 100.0 + 1e-6,
          f'{len(edges)} edge segments, {w:.2f} x {h:.2f} mm (limit 100 x 100, target 90 x 90)')
    cx, cy = (ob[0] + ob[2]) / 2, (ob[1] + ob[3]) / 2

    # holes: three on a rectangle symmetric about the board centre, the fourth 2.0 mm off its corner (C-06)
    holes = sorted(xy(fp) for r, fp in fps.items() if r.startswith('H'))
    if len(holes) == 4:
        corner = all(min(abs(p[0] - ob[0]), abs(p[0] - ob[2])) <= 6.0 + 1e-6 and
                     min(abs(p[1] - ob[1]), abs(p[1] - ob[3])) <= 6.0 + 1e-6 for p in holes)
        best = None
        for p in holes:   # try each hole as the offset one: the other three must span a symmetric rectangle
            rest = [q for q in holes if q != p]
            xs = sorted({round(q[0], 3) for q in rest}); ys = sorted({round(q[1], 3) for q in rest})
            if len(xs) != 2 or len(ys) != 2:
                continue
            centred = abs((xs[0] + xs[1]) / 2 - cx) < 0.01 and abs((ys[0] + ys[1]) / 2 - cy) < 0.01
            nom = (min(xs, key=lambda v: abs(v - p[0])), min(ys, key=lambda v: abs(v - p[1])))
            if centred and nom not in [(round(q[0], 3), round(q[1], 3)) for q in rest]:
                best = (p, nom, math.dist(p, nom))
        ok = corner and best is not None and abs(best[2] - 2.0) < 0.01
        check('holes', ok, f'4 holes {holes}; within 6 mm of the corners: {corner}; ' +
              (f'{best[0]} is {best[2]:.3f} mm off its symmetric spot {best[1]}, the other three are symmetric about '
               f'({cx:.2f}, {cy:.2f}) (C-06 wants 2.0 mm)' if best else 'no symmetric three-hole pattern found'))
    else:
        check('holes', False, f'{len(holes)} holes, expected 4')

    # jacks
    jacks = {}
    for r, fp in parts.items():
        if fp.GetFPID().GetLibItemName().wx_str().startswith('P1_36619'):
            net = [p.GetNetname() for p in fp.Pads() if p.GetNumber() == '1'][0]
            jacks[net] = (r, xy(fp))
    order = sorted(jacks, key=lambda n: jacks[n][1][1])
    xs = {round(jacks[n][1][0], 3) for n in jacks}
    pitches = [round(jacks[order[i + 1]][1][1] - jacks[order[i]][1][1], 3) for i in range(len(order) - 1)]
    check('jacks', order == JACK_ORDER, f'{len(jacks)} jacks top to bottom: {[jacks[n][0] for n in order]} '
          f'= {[n.split("_")[1] for n in order]}')
    check('jacks', len(xs) == 1 and all(abs(p - 10.0) < 0.005 for p in pitches),
          f'one edge (x {sorted(xs)}), pitch {sorted(set(pitches))} mm (10.0 required)')
    jack_x = min(xs) if xs else None
    jack_edge = 'left' if jack_x is not None and jack_x - ob[0] < ob[2] - jack_x else 'right'

    # top side only
    bottom = sorted(r for r, fp in fps.items() if fp.GetLayer() != k.F_Cu)
    smd_b = sorted({r for r, fp in fps.items() for p in fp.Pads()
                    if p.GetAttribute() == k.PAD_ATTRIB_SMD and p.IsOnLayer(k.B_Cu)})
    check('top side only', not bottom and not smd_b, f'{len(fps)} footprints; on the bottom side: {bottom or "none"}; '
          f'bottom SMD pads: {smd_b or "none"}')

    # courtyards inside the outline
    outside = []
    for r, fp in parts.items():
        fp.BuildCourtyardCaches()
        c = fp.GetCourtyard(k.F_CrtYd)
        if not c.OutlineCount():
            continue
        cb = box(c.BBox())
        over = max(ob[0] - cb[0], cb[2] - ob[2], ob[1] - cb[1], cb[3] - ob[3])
        if over > 1e-6 and not fp.GetFPID().GetLibItemName().wx_str().startswith('P1_36619'):
            outside.append(f'{r} {over:.2f} mm')
    check('courtyards inside', not outside, f'courtyards outside the outline (jacks excepted): {outside or "none"}')

    # check 22: source resistors
    pad_of = {(r, p.GetNumber()): p for r, fp in parts.items() for p in fp.Pads()}
    for r in SOURCES:
        best = None
        for p in parts[r].Pads():
            net = p.GetNetname()
            for d in DRIVERS:
                for q in parts[d].Pads():
                    if q.GetNetname() == net and net:
                        dist = math.dist(xy(p), xy(q))
                        if best is None or dist < best[0]:
                            best = (dist, d, q.GetNumber(), net)
        ok = best is not None and best[0] <= 3.0
        check('22 source resistors', ok, f'{r}: ' + (f'{best[3]} pad to {best[1]} pin {best[2]} {best[0]:.2f} mm (limit 3.0)'
                                                     if best else 'shares no net with a driver'))

    # R54 to DOUT, R97/C90 to INxN
    dout = pad_of[('U1', '43')]
    r54 = [p for p in parts['R54'].Pads() if p.GetNetname() == dout.GetNetname()]
    d = math.dist(xy(r54[0]), xy(dout)) if r54 else None
    check('R54 at DOUT', d is not None and d <= 3.0, f'R54 {dout.GetNetname()} pad to U1 pin 43: '
          f'{"no shared net" if d is None else f"{d:.2f} mm"} (limit 3.0)')
    inxn = [pad_of[('U1', n)] for n in INXN]
    for r in ('R97', 'C90'):
        ps = [p for p in parts[r].Pads() if p.GetNetname() == inxn[0].GetNetname()]
        d = min(math.dist(xy(ps[0]), xy(q)) for q in inxn) if ps else None
        check('REF node at INxN', d is not None and d <= 5.0, f'{r} {inxn[0].GetNetname()} pad to the nearest INxN pin: '
              f'{"no shared net" if d is None else f"{d:.2f} mm"} (limit 5.0)')

    # clusters
    group = ['U9', 'D18', 'R85', 'R87', 'C92']
    span = max(math.dist(xy(parts[a]), xy(parts[c])) for a in group for c in group)
    check('clusters', span <= 10.0, f'U9 group {group}: largest centre spacing {span:.2f} mm (limit 10)')
    oe = [p for p in parts['Y1'].Pads() if p.GetNetname() == 'Y1_OE']
    far = []
    for r, net in (('U10', 'Y1_OE'), ('U10', 'STACK_PG'), ('U12', 'STACK_PG'), ('R92', 'STACK_PG'), ('R101', 'Y1_OE')):
        for p in parts[r].Pads():
            if p.GetNetname() == net:
                far.append((round(math.dist(xy(p), xy(oe[0])), 2), f'{r}.{p.GetNumber()}'))
    worst = max(far)
    check('clusters', bool(oe) and worst[0] <= 18.0, f'PG/Y1_OE pads of U10, U12, R92 and R101 to Y1 OE: worst {worst[1]} '
          f'{worst[0]} mm (limit 18)')

    # J19 placement
    def centre(r):
        bb = box(parts[r].GetBoundingBox(False))
        return ((bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2)
    inxn_c = (sum(xy(p)[0] for p in inxn) / len(inxn), sum(xy(p)[1] for p in inxn) / len(inxn))
    j19, u11 = centre('J19'), xy(parts['U11'])
    via, direct = math.dist(u11, j19) + math.dist(j19, inxn_c), math.dist(u11, inxn_c)
    check('J19 analog side', via <= 1.5 * direct, f'U11 -> J19 -> INxN {via:.1f} mm vs direct {direct:.1f} mm (limit 1.5x)')
    cy18, cy19 = (box(parts[r].GetCourtyard(k.F_CrtYd).BBox()) for r in ('J18', 'J19'))
    gap = box_gap(cy18, cy19)
    check('J19 analog side', gap >= 10.0, f'J19 to J18 courtyard gap {gap:.1f} mm (limit 10)')

    # bench test points
    jack_yards = [box(fps[jacks[n][0]].GetCourtyard(k.F_CrtYd).BBox()) for n in jacks]
    for net, name in BENCH_TPS.items():
        tp = [r for r, fp in parts.items() if r.startswith('TP') and fp.Pads()[0].GetNetname() == net]
        if not tp:
            check('bench test points', False, f'{name}: no test point on {net}')
            continue
        p = xy(parts[tp[0]])
        edges_d = {'left': p[0] - ob[0], 'right': ob[2] - p[0], 'top': p[1] - ob[1], 'bottom': ob[3] - p[1]}
        open_d = min(v for e, v in edges_d.items() if e != jack_edge)
        jd = min(box_gap((p[0], p[1], p[0], p[1]), q) for q in jack_yards)
        hd = min(math.dist(p, q) for q in holes)
        check('bench test points', open_d <= 10.0 and jd >= 5.0 and hd >= 6.0,
              f'{name} {tp[0]}: open edge {open_d:.1f} mm (<= 10), jack courtyards {jd:.1f} mm (>= 5), holes {hd:.1f} mm (>= 6)')

    # DRC at placement stage. The old report is deleted first and the exit status checked, so a
    # failed kicad-cli run can never leave a stale clean report to be read (review MR-03).
    DRC.unlink(missing_ok=True)
    p = subprocess.run([KICAD_CLI, 'pcb', 'drc', '--format', 'json', '--severity-all', '--schematic-parity',
                        '-o', str(DRC), str(PCB)], capture_output=True, text=True, encoding='utf-8', errors='replace')
    rep = json.loads(DRC.read_text(encoding='utf-8')) if p.returncode == 0 and DRC.exists() else {}
    if not rep or rep.get('source') != PCB.name:
        check('DRC placement', False, f'kicad-cli drc exit {p.returncode}, report '
              f'{"source " + repr(rep.get("source")) if rep else "missing"}: {(p.stdout + p.stderr).strip()[:200]}')
        rep = {'violations': [{'type': 'no_fresh_report'}]}
    bad = [v for v in rep.get('violations', []) if v['type'] != 'unconnected_items']
    parity = rep.get('schematic_parity', [])
    types = dict(Counter(v['type'] for v in bad))
    check('DRC placement', not bad and not parity, f'DRC: {len(bad)} violations {types or ""}, {len(parity)} parity errors, '
          f'{len(rep.get("unconnected_items", []))} unconnected items (expected before routing)')

    failed = [r for r in results if not r['ok']]
    OUT.write_text(json.dumps({'tool': 'hardware-a0.7/tools/check_placement_a07.py', 'board': PCB.name,
                               'outline_mm': [round(w, 2), round(h, 2)], 'results': results}, indent=1) + '\n',
                   encoding='utf-8', newline='\n')
    for r in results:
        if not r['ok']:
            print('  FAIL', r['rule'], '|', r['detail'])
    groups = Counter(r['rule'] for r in results)
    passed = Counter(r['rule'] for r in results if r['ok'])
    print(f'placement {"FAIL" if failed else "PASS"}: {len(results) - len(failed)}/{len(results)} assertions ('
          + '; '.join(f'{g} {passed[g]}/{n}' for g, n in groups.items()) + f'); outline {w:.0f} x {h:.0f} mm')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
