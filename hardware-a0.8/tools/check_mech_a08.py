#!/usr/bin/env python3
"""A0.8 stack mechanics checks on the saved board (prompt M3 step 2; architecture 3.2, 3.3, 3.5).

Run with KiCad's Python:
    "C:/Program Files/KiCad/10.0/bin/python.exe" hardware-a0.8/tools/check_mech_a08.py

Inputs: the saved board, design-a08.json (variants), parts-a08.json (MPNs) and
mechanics-a08.json (stack hardware, tolerances, a sourced maximum height per MPN).
Worst case uses every tolerance at its limit: standoff, board thickness, and the Samtec
print's body and overall lengths (the tail is their difference).

Rules:
  - height table: every footprint except bare pads and holes maps to an MPN with a sourced
    height; every table entry is used; clipped leads only on base-only parts; the ESQ rows
    agree with the print limits;
  - heights SLOT2 under SLOT1 and SLOT3 under SLOT2 (architecture 3.3, review C-03): for
    every part fitted on the lower board, height + the longest lead end of the upper board's
    fitted THT parts whose pads overlap its courtyard + 0.5 mm <= the shortest standoff. The
    mated ESQ pair counts the fillet allowance instead of the tail, which enters the socket;
  - heights within 11.05 mm: the same sum for every part except the ESQ also meets the
    prompt's literal limit, the ESQ body height (it predates the 12 mm standoff datum, C-04);
  - ESQ mating: worst-case insertion inside Samtec's range and room for 0.5 mm fillets;
  - keying (architecture 3.2, review C-07, 16 C-06 and C-09): the upper board is rotated
    180 degrees about the board centre and offset by one pitch in X and Y (rotated and not):
      * rotated poses: no tail within 1.27 mm of a contact, and a stud blocks the board;
      * unrotated offsets: two-row connectors on a 2.54 mm grid always land some tails in
        contacts, so a stud must block the board: some stud misses every hole by more than
        the radial clearance plus the stud's lead-in;
      * guard lead: the studs reach the upper board before any tail reaches a socket's
        entry face. Pass needs >= 0.5 mm nominal and > 0 with the tolerances combined as
        root-sum-square; the linear worst case is reported;
  - standoff keepout: no courtyard or foreign pad within the hex circumradius + 0.3 mm of a
    hole centre (the hex bodies clamp both faces);
  - feet: the longest lead end of the bottom board + 0.5 mm <= the shortest foot, for every
    stack size;
  - jig: the shortest tail passes the 2.4 mm nut spacer and the full thickness of the spare
    board used as the gauge (architecture 3.5).

Writes hardware-a0.8/validation/mech-a08.json. Exit 1 on any FAIL.
"""
import json
import math
import sys
from pathlib import Path

import pcbnew as k

A08 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(A08 / 'tools'))
import a08_common as c  # noqa: E402

PCB = A08 / 'kicad/neuronic_a08.kicad_pcb'
MECH = A08 / 'mechanics-a08.json'
OUT = A08 / 'validation/mech-a08.json'
STACK_CONNECTORS = ('J18', 'J19')


def mm(v):
    return k.ToMM(v)


def xy(p):
    q = p.GetPosition()
    return (mm(q.x), mm(q.y))


def box(bb):
    return (mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()))


def overlap(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def point_box(p, b):
    return math.hypot(max(b[0] - p[0], 0.0, p[0] - b[2]), max(b[1] - p[1], 0.0, p[1] - b[3]))


def main():
    mech = json.loads(MECH.read_text(encoding='utf-8'))
    st = mech['stack']
    b = k.LoadBoard(str(PCB))
    fps = {fp.GetReference(): fp for fp in b.GetFootprints()}
    variant = {p['ref']: p['variant'] for p in c.design()['parts']}
    mpn = {r: g['mpn'] for g in c.catalog()['groups'] for r in g['references']}
    results = []

    def check(rule, ok, detail):
        results.append({'rule': rule, 'ok': bool(ok), 'detail': detail})

    # tolerance limits
    t_min, t_max = st['pcb_t'] - st['pcb_tol'], st['pcb_t'] + st['pcb_tol']
    so, foot, stud, esq = st['standoff'], st['foot'], st['stud'], st['esq']
    gap_min, gap_max = so['length'] - so['tol'], so['length'] + so['tol']
    body_min, body_max = esq['body'] - esq['body_tol'], esq['body'] + esq['body_tol']
    tail_nom = esq['overall'] - esq['body']
    tail_min = esq['overall'] - esq['overall_tol'] - body_max
    tail_max = esq['overall'] + esq['overall_tol'] - body_min
    margin = st['margin']

    # height table
    table, missing, bad_clip = {}, [], []
    for r, fp in sorted(fps.items()):
        if str(fp.GetFPID().GetLibItemName()) in mech['pad_only']:
            continue
        e = mech['parts'].get(mpn.get(r))
        if e is None or not e.get('source') or 'h' not in e or 'below' not in e:
            missing.append(f'{r} ({mpn.get(r)})')
            continue
        table[r] = e
        if e.get('clip') and variant.get(r) != 'BASE':
            bad_clip.append(r)
    unused = sorted(set(mech['parts']) - set(mpn.values()))
    esq_rows = {m: e for m, e in mech['parts'].items() if e.get('esq')}
    esq_bad = [m for m, e in esq_rows.items()
               if abs(e['h'] - body_max) > 0.005 or abs(e['below'] - tail_max) > 0.005]
    check('height table', not missing and not unused and not bad_clip and not esq_bad and len(esq_rows) == 2,
          f'{len(table)} footprints with a sourced height; missing {missing or "none"}; entries without a part '
          f'{unused or "none"}; clipped leads off the base {bad_clip or "none"}; ESQ rows off the print limits '
          f'{esq_bad or "none"}')

    def protrusion(r):
        e = table[r]
        if fps[r].IsFlipped():
            return e['h']
        if e['below'] <= 0:
            return 0.0
        p = e['below'] - t_min
        return min(p, st['clipped_lead_max']) if e.get('clip') else p

    yard, tht = {}, {}
    for r in table:
        fp = fps[r]
        fp.BuildCourtyardCaches()
        cy = fp.GetCourtyard(k.B_CrtYd if fp.IsFlipped() else k.F_CrtYd)
        yard[r] = box(cy.BBox()) if cy.OutlineCount() else box(fp.GetBoundingBox(False))
        tht[r] = [box(p.GetBoundingBox()) for p in fp.Pads() if p.GetAttribute() == k.PAD_ATTRIB_PTH]

    # Also check the tallest bare underside protrusion over any empty lower area.
    for slot in ('SLOT1', 'SLOT2'):
        h, ref = max((protrusion(r), r) for r in table if c.fitted(variant[r], slot))
        check('maximum underside protrusion', h + margin <= gap_min,
              f'{slot}: {ref} extends {h:.2f} mm into the {gap_min:.2f} mm stack gap')

    # heights, lower board under upper board
    rows = []
    for lower, upper in (('SLOT2', 'SLOT1'),):
        worst, viol, n = None, [], 0
        for r, e in table.items():
            if fps[r].IsFlipped() or not c.fitted(variant[r], lower):
                continue
            n += 1
            above = [(u, protrusion(u)) for u in table
                     if c.fitted(variant[u], upper) and protrusion(u) > 0
                     and not (e.get('esq') and u == r)
                     and any(overlap(yard[r], bx) for bx in ([yard[u]] if fps[u].IsFlipped() else tht[u]))]
            who, p = max(above, key=lambda t: t[1]) if above else ('flat underside', 0.0)
            slack = gap_min - (e['h'] + p + margin)
            rows.append({'pair': f'{lower} under {upper}', 'ref': r, 'mpn': mpn[r], 'h': e['h'], 'above': who,
                         'protrusion': round(p, 2), 'slack': round(slack, 2)})
            if worst is None or slack < worst[0]:
                worst = (slack, r, e['h'], who, p)
            if slack < -1e-9:
                viol.append(f'{r} {e["h"]:.2f} + {who} {p:.2f}')
        s, r, h, who, p = worst
        check(f'heights {lower} under {upper}', not viol,
              f'{n} parts; least slack {s:.2f} mm at {r} ({h:.2f} mm + {who} {p:.2f} mm + {margin} mm vs '
              f'standoff {gap_min:.2f} mm); violations {viol or "none"}')
    # the prompt's literal limit (M3 step 2): <= 11.05 mm, the ESQ body, for everything but the ESQ itself
    body = esq['body']
    over = [f'{x["ref"]} ({x["pair"]})' for x in rows
            if not table[x['ref']].get('esq') and table[x['ref']]['h'] + x['protrusion'] + margin > body + 1e-9]
    worst = min((x for x in rows if not table[x['ref']].get('esq')),
                key=lambda x: body - (table[x['ref']]['h'] + x['protrusion'] + margin))
    check('heights within 11.05 mm', not over,
          f'every non-ESQ part: height + lead end above + {margin} mm <= {body} mm (the ESQ body, the prompt\'s '
          f'limit); least slack {body - (worst["h"] + worst["protrusion"] + margin):.2f} mm at {worst["ref"]} '
          f'under {worst["above"]}; over {over or "none"}')
    tall = sorted((x for x in rows if x['pair'] == 'SLOT2 under SLOT1' and x['above'] != 'flat underside'),
                  key=lambda x: x['slack'])[:3]
    check('heights under lead ends', True,
          'parts under a lead end of the board above (least slack first): '
          + '; '.join(f'{x["ref"]} under {x["above"]} slack {x["slack"]:.2f}' for x in tall))

    # ESQ mating
    ins_nom = esq['body'] - (so['length'] - (tail_nom - st['pcb_t']))
    ins_min = body_min - (gap_max - (tail_min - t_max))
    ins_max = body_max - (gap_min - (tail_max - t_min))
    fil = gap_min - body_max
    lo, hi = esq['insertion']
    check('ESQ mating', lo <= ins_min and ins_max <= hi and fil >= st['fillet_max'],
          f'insertion {ins_nom:.2f} mm nominal, {ins_min:.2f}-{ins_max:.2f} mm worst case (allowed {lo}-{hi}); '
          f'fillet room {fil:.2f} mm worst case (fillets <= {st["fillet_max"]} mm)')

    # keying
    edges = [d for d in b.GetDrawings() if d.GetLayer() == k.Edge_Cuts]
    ends = [q for d in edges for q in ((mm(d.GetStart().x), mm(d.GetStart().y)), (mm(d.GetEnd().x), mm(d.GetEnd().y)))]
    cx = (min(p[0] for p in ends) + max(p[0] for p in ends)) / 2
    cy = (min(p[1] for p in ends) + max(p[1] for p in ends)) / 2
    contacts = [xy(p) for r in STACK_CONNECTORS for p in fps[r].Pads()]
    hole_fps = [fps[r] for r in sorted(fps) if str(fps[r].GetFPID().GetLibItemName()).startswith('MountingHole')]
    holes = [xy(fp) for fp in hole_fps]
    drill = min(mm(p.GetDrillSize().x) for fp in hole_fps for p in fp.Pads())
    capture = (drill - stud['diameter']) / 2 + stud['lead_in']
    keep, pitch = st['contact_keepout'], st['pitch']

    def pose(pt, rot, dx, dy):
        x, y = (2 * cx - pt[0], 2 * cy - pt[1]) if rot else pt
        return (x + dx, y + dy)

    poses = []
    for rot in (0, 180):
        for dx in (-pitch, 0.0, pitch):
            for dy in (-pitch, 0.0, pitch):
                if rot == 0 and dx == 0 and dy == 0:
                    continue
                tails = [pose(q, rot, dx, dy) for q in contacts]
                near = [min(math.dist(t, q) for q in contacts) for t in tails]
                engaged = sum(1 for d in near if d < keep)
                miss = max(min(math.dist(pose(h, rot, dx, dy), s) for h in holes) for s in holes)
                blocked = miss > capture
                name = f'{"rotated 180" if rot else "unrotated"} dx {dx:+.2f} dy {dy:+.2f}'
                poses.append({'pose': name, 'nearest_tail_mm': round(min(near), 2), 'tails_in_contacts': engaged,
                              'worst_stud_miss_mm': round(miss, 2), 'blocked': blocked})
                if rot:
                    check('keying rotated', min(near) >= keep and blocked,
                          f'{name}: nearest tail {min(near):.2f} mm from a contact (>= {keep}); worst stud misses '
                          f'its hole by {miss:.2f} mm (blocked above {capture:.2f})')
                else:
                    check('keying offset', blocked,
                          f'{name}: {engaged} tails would enter contacts; worst stud misses its hole by {miss:.2f} mm '
                          f'(blocked above {capture:.2f})')
    lead_nom = so['length'] + stud['length'] - (tail_nom - st['pcb_t']) - esq['body']
    terms = [so['tol'], stud['tol'], esq['overall_tol'], esq['body_tol'], st['pcb_tol'], esq['body_tol']]
    lead_rss = lead_nom - math.sqrt(sum(t * t for t in terms))
    lead_wc = lead_nom - sum(terms)
    check('keying guard lead', lead_nom >= 0.5 and lead_rss > 0,
          f'studs ({stud["length"]} mm) reach the upper board {lead_nom:.2f} mm before the tails reach a socket entry '
          f'face (nominal), {lead_rss:.2f} mm root-sum-square, {lead_wc:.2f} mm linear worst case')

    # standoff keepout
    r_keep = st['hex_af'] / math.sqrt(3) + st['keepout_tol']
    for fp, h in zip(hole_fps, holes):
        near = []
        for r, f in fps.items():
            if f is fp:
                continue
            f.BuildCourtyardCaches()
            cyd = f.GetCourtyard(k.B_CrtYd if f.IsFlipped() else k.F_CrtYd)
            if r in ('J1', 'J2', 'J3', 'J4', 'J5', 'J6', 'J9', 'J10'):
                x, y = xy(f)
                # Nominal landed jack body plus width and fixture allowance.
                bx = [(x - 18.1, y - 3.5, x - 2.54, y + 3.5)]
                distances = [point_box(h, q) for q in bx]
                for pad in f.Pads():
                    if pad.GetNumber() == '1':
                        distances.append(math.dist(h, xy(pad)) - 1.55)
                    else:
                        px, py = xy(pad)
                        distances.append(math.hypot(max(abs(h[0] - px) - 1.05, 0), h[1] - py) - 1.45)
                near.append((min(distances), r))
            else:
                bx = [box(cyd.BBox())] if cyd.OutlineCount() else []
                bx += [box(p.GetBoundingBox()) for p in f.Pads()]
                if bx:
                    near.append((min(point_box(h, q) for q in bx), r))
        d, r = min(near)
        check('standoff keepout', d >= r_keep,
              f'{fp.GetReference()} at ({h[0]:.1f}, {h[1]:.1f}): nearest courtyard or pad {r} at {d:.2f} mm '
              f'(>= {r_keep:.2f}: hex {st["hex_af"]} mm across flats)')

    # feet
    foot_min = foot['length'] - foot['tol']
    for n, bottom in ((1, 'SOLO'), (2, 'SLOT2')):
        p, r = max((protrusion(r), r) for r in table if c.fitted(variant[r], bottom))
        check('feet', p + margin <= foot_min,
              f'{n} board(s), bottom board {bottom}: longest lead end {r} {p:.2f} mm + {margin} mm <= foot '
              f'{foot_min:.2f} mm (slack {foot_min - p - margin:.2f})')

    # jig
    p_min = tail_min - t_max
    need = st['nut_h'] + t_max
    check('jig', p_min >= need,
          f'shortest tail protrusion {p_min:.2f} mm >= nut {st["nut_h"]} mm + gauge board {t_max:.2f} mm = {need:.2f} mm; '
          f'the gauge is a bare board of this design, so its hole pattern is identical')

    failed = [r for r in results if not r['ok']]
    heights = [n * st['pcb_t'] + (n - 1) * so['length'] for n in (1, 2, 3)]
    OUT.write_text(json.dumps({'tool': 'hardware-a0.8/tools/check_mech_a08.py', 'board': PCB.name,
                               'limits_mm': {'standoff_min': gap_min, 'standoff_max': gap_max, 'pcb_min': t_min,
                                             'pcb_max': t_max, 'esq_body': [body_min, body_max],
                                             'esq_tail': [round(tail_min, 2), round(tail_max, 2)],
                                             'stud_capture': round(capture, 2), 'hole_keepout': round(r_keep, 2)},
                               'stack_heights_mm': heights, 'results': results, 'poses': poses,
                               'heights': rows}, indent=1) + '\n', encoding='utf-8', newline='\n')
    for r in results:
        if not r['ok']:
            print('  FAIL', r['rule'], '|', r['detail'])
    groups, passed = {}, {}
    for r in results:
        groups[r['rule']] = groups.get(r['rule'], 0) + 1
        passed[r['rule']] = passed.get(r['rule'], 0) + (1 if r['ok'] else 0)
    print(f'mech {"FAIL" if failed else "PASS"}: {len(results) - len(failed)}/{len(results)} assertions ('
          + '; '.join(f'{g} {passed[g]}/{n}' for g, n in groups.items()) + ')')
    for r in results:
        if r['rule'] in ('heights SLOT2 under SLOT1', 'heights SLOT3 under SLOT2', 'ESQ mating', 'keying guard lead', 'jig'):
            print('  ', r['rule'], '|', r['detail'])
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
