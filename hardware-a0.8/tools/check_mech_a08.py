#!/usr/bin/env python3
"""A0.8 RC3.1 stack mechanics check: base on top, expansion below, SSQ sockets on both top sides.

Run with KiCad's Python:
    "C:/Program Files/KiCad/10.0/bin/python.exe" check_mech_a08.py [options]

Options:
  --project-dir PATH    hardware-a0.8 directory (default: parent of tools/)
  --mechanics PATH      mechanics-a08.json path (default: <project-dir>/mechanics-a08.json)
  --out PATH            output JSON path (default: <project-dir>/validation/mech-a08.json)
  --config MODE         rc3 (spacer 971120354, 8 mm stud) | stud6 (fallback spacer 971120324, 6 mm stud)
  --wrench TOOL         open_end_5p5 (specified) | nut_driver_od8p5 (touches the jacks at H1 and H4)
  --meas-U FLOAT        expanded uncertainty in mm of the gap reading (default 0.05, a caliper; finite and >= 0)
  --meas-res FLOAT      instrument resolution in mm, limits are rounded inward to it (default 0.01; finite and > 0)
  --no-guardband        print the bare window without the uncertainty

Every result has one state:
  - GUARANTEED_COMPLIANCE           worst case holds with printed limits
  - ASSUMPTION_DEPENDENT_COMPLIANCE holds only with a stated assumption (flat boards, seated sockets, body tolerance)
  - INSUFFICIENT_EVIDENCE           the maker prints no limit
  - PHYSICAL_QUALIFICATION_REQUIRED only a test on real parts can decide
  - CONFIRMED_FAILURE               worst case fails, or parts collide

Exit codes:
  0 = nothing failed and nothing open
  1 = at least one CONFIRMED_FAILURE in the active configuration, or invalid input
  2 = no active failure, but evidence or physical gates are open. This is the expected RC3 result. It is a HOLD, not a pass.
"""
import argparse
from decimal import Decimal, InvalidOperation, localcontext
import itertools
import json
import math
import sys
from pathlib import Path

import pcbnew as k

STACK_CONNECTORS = ('J18', 'J19')
JACKS = ('J1', 'J2', 'J3', 'J4', 'J5', 'J6', 'J9', 'J10')
VALID_STATES = (
    'GUARANTEED_COMPLIANCE',
    'ASSUMPTION_DEPENDENT_COMPLIANCE',
    'INSUFFICIENT_EVIDENCE',
    'PHYSICAL_QUALIFICATION_REQUIRED',
    'CONFIRMED_FAILURE',
)
SURE, ASSUMED, NO_EVIDENCE, PHYSICAL, FAILED = VALID_STATES
EPS = 1e-9  # IEEE-754 rounding guard only; never relaxes acceptance limits
DEFAULT_MEAS_U_MM = 0.05
DEFAULT_MEAS_RES_MM = 0.01
VALUE_FLAGS = ('--meas-U', '--meas-res')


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


def _measurement(raw, *, positive):
    """Do not silently underflow a negative U to zero or discard decimal digits."""
    try:
        value = Decimal(str(raw).strip())
        number = float(value)
    except (InvalidOperation, ValueError, OverflowError) as exc:
        raise ValueError(f'Invalid measurement: {raw!r}') from exc
    if (not value.is_finite() or not math.isfinite(number) or value < 0
            or (positive and not value) or Decimal(str(number)) != value):
        raise ValueError(f'Measurement out of range or precision: {raw!r}')
    return number if number else 0.0


def parse_meas_u(raw):
    return _measurement(raw, positive=False)


def parse_meas_resolution(raw):
    return _measurement(raw, positive=True)


def accept_window(low, high, meas_u, guardbanded, resolution=DEFAULT_MEAS_RES_MM):
    """Readings [lo, hi] in mm that prove low <= true gap <= high: shrunk by U, rounded inward to the resolution."""
    if not isinstance(guardbanded, bool):
        raise ValueError(f'guardbanded must be bool, got {guardbanded!r}')
    low, high = float(low), float(high)
    if not (math.isfinite(low) and math.isfinite(high)) or not 0.0 < low < high:
        raise ValueError(f'Invalid window [{low}, {high}]')
    u_val, res_val = parse_meas_u(meas_u), parse_meas_resolution(resolution)
    with localcontext() as ctx:
        ctx.prec = 50
        try:
            u, res = Decimal(str(u_val if guardbanded else 0.0)), Decimal(str(res_val))
            lo, hi = Decimal(str(low)) + u, Decimal(str(high)) - u
            q, r = divmod(lo, res)
            lo_q = (q + (1 if r > 0 else 0)) * res
            hi_q = (hi // res) * res if hi > 0 else Decimal(-1)
        except InvalidOperation as exc:
            raise ValueError(f'Numeric overflow in the acceptance window for resolution {res_val} mm') from exc
        if lo_q >= hi_q:
            raise ValueError(f'Empty acceptance window: [{lo}, {hi}] mm after U={u_val} mm, resolution {res_val} mm')
        band = [float(lo_q), float(hi_q)]
        if band[0] >= band[1] or Decimal(str(band[0])) != lo_q or Decimal(str(band[1])) != hi_q or lo_q < lo or hi_q > hi:
            raise ValueError('Measurement precision is outside the supported numeric range')
    return band


def corners(gap, tail, body, board, stud, lift_upper=0.0, lift_lower=0.0, extra_gap=0.0):
    """Worst case over every tolerance corner. Arguments are (nominal, tolerance) in mm.

    insertion = tail + body - board - gap     the base tail inside the expansion socket
    space     = gap - body                    room for the solder joints under the base
    lead      = stud - insertion              the studs enter the base this much before a pin touches
    """
    ins, space, lead = [], [], []
    for sg, st, sb, sp, ss in itertools.product((-1.0, 0.0, 1.0), repeat=5):
        g = gap[0] + sg * gap[1] + extra_gap
        i = tail[0] + st * tail[1] + body[0] + sb * body[1] - (board[0] + sp * board[1]) - g + lift_lower - lift_upper
        ins.append(i)
        space.append(g - (body[0] + sb * body[1]) - lift_lower)
        lead.append(stud[0] + ss * stud[1] - i)
    return dict(ins=(min(ins), tail[0] + body[0] - board[0] - gap[0] - extra_gap + lift_lower - lift_upper, max(ins)),
                space=(min(space), gap[0] + extra_gap - body[0] - lift_lower), lead=(min(lead), stud[0] - (tail[0] + body[0] - board[0] - gap[0])))


def resolve_config(st, config, meas_u, guardbanded, resolution=DEFAULT_MEAS_RES_MM):
    """Spacer data of one configuration plus the gap window that keeps Samtec's insertion range and the solder space.

    One socket may stand up to socket_lift_max off its board and nobody can see which one. A high base socket pulls the pins out,
    a high expansion socket pushes them in and takes solder space. So the window shrinks by the lift at both ends.
    """
    if config not in ('rc3', 'stud6'):
        raise ValueError(f'Unknown config {config!r}')
    s = st['standoff'] if config == 'rc3' else st['fallback_standoff']
    q = st['ssq']
    t_min, t_max = st['pcb_t'] - st['pcb_tol'], st['pcb_t'] + st['pcb_tol']
    lift = parse_meas_u(st['socket_lift_max'])
    low = max(q['tail_long'] + q['tail_tol'] + q['body'] + q['body_tol'] - t_min - q['insertion'][1],
              q['body'] + q['body_tol'] + st['fillet_max']) + lift
    high = q['tail_long'] - q['tail_tol'] + q['body'] - q['body_tol'] - t_max - q['insertion'][0] - lift
    if not low < high:
        raise ValueError(f'No gap is left with a socket lift of {lift} mm')
    low, high = round(low, 6), round(high, 6)
    return dict(name=config, spacer=s['mpn'], foot=st['foot']['mpn'], gap=(float(s['length']), float(s['tol'])),
                stud=(float(s['stud_length']), float(s['stud_tol'])), tli=(float(s['tli']), float(s['tli_tol'])), hex_af=float(s['hex_af']),
                window=(low, high), accept_reading_mm=accept_window(low, high, meas_u, guardbanded, resolution),
                meas_U=parse_meas_u(meas_u), resolution=parse_meas_resolution(resolution), guardbanded=guardbanded)


def thread_reserve(depth, tolerance, foot, min_board):
    """Minimum drawing clearance. Does not account for the thread runout or stud tip."""
    dims = (depth, tolerance, foot['stud_length'], foot['stud_tol'], min_board)
    if any(isinstance(v, bool) or not math.isfinite(v) or v < 0 for v in dims):
        raise ValueError('Invalid thread dimension or tolerance')
    return depth - tolerance - (foot['stud_length'] + foot['stud_tol'] - min_board)


def excluded_pair(spacer, foot, min_board):
    reserve = thread_reserve(spacer['tli'], spacer['tli_tol'], foot, min_board)
    state = 'interference' if reserve < -EPS else 'clearance' if reserve > EPS else 'zero'
    return dict(spacer=spacer['mpn'], foot=foot['mpn'], permitted=False,
                drawing_reserve_mm=round(reserve, 6), geometry=state,
                reason='Usable engagement and seating are unverified. Use foot 971100324.')


def _normalize_argv(argv):
    """Attach negative or special values (-inf, -1e-6) to their flag before argparse sees them as options."""
    out, i = [], 0
    while i < len(argv):
        tok = argv[i]
        if tok in VALUE_FLAGS and i + 1 < len(argv) and argv[i + 1] != '-h' and not argv[i + 1].startswith('--'):
            out.append(f'{tok}={argv[i + 1]}')
            i += 2
            continue
        out.append(tok)
        i += 1
    return out


def parse_args(argv=None):
    ap = argparse.ArgumentParser(description='A0.8 RC3 stack mechanics check')
    ap.add_argument('--project-dir', type=Path, default=Path(__file__).resolve().parents[1])
    ap.add_argument('--mechanics', type=Path, default=None)
    ap.add_argument('--out', type=Path, default=None)
    ap.add_argument('--config', choices=('rc3', 'stud6'), default='rc3')
    ap.add_argument('--wrench', choices=('open_end_5p5', 'nut_driver_od8p5'), default='open_end_5p5')
    ap.add_argument('--meas-U', nargs='?', const='', type=str, default=str(DEFAULT_MEAS_U_MM), dest='meas_u')
    ap.add_argument('--meas-res', nargs='?', const='', type=str, default=str(DEFAULT_MEAS_RES_MM), dest='meas_res')
    ap.add_argument('--no-guardband', action='store_true')
    return ap.parse_args(_normalize_argv(sys.argv[1:] if argv is None else list(argv)))


def main(argv=None):
    args = parse_args(argv)
    a08 = args.project_dir.resolve()
    out_path = (args.out or (a08 / 'validation/mech-a08.json')).resolve()
    if out_path.suffix.lower() != '.json' or out_path in {
        (a08 / name).resolve() for name in ('design-a08.json', 'parts-a08.json', 'mechanics-a08.json', 'interface-a08.json',
                                             'validation/release-sources/mechanics-a08.json',
                                             'validation/release-sources/interface-a08.json')
    } or (args.mechanics and out_path == args.mechanics.resolve()):
        raise ValueError('Specify a separate JSON report file')
    if out_path.exists():
        out_path.unlink()  # never leave stale output on early error or bad input

    meas_u, meas_res, guardbanded = parse_meas_u(args.meas_u), parse_meas_resolution(args.meas_res), not args.no_guardband
    sys.path.insert(0, str(a08 / 'tools'))
    import a08_common as c  # noqa: E402

    pcb = a08 / 'kicad/neuronic_a08.kicad_pcb'
    mech_path = (args.mechanics or (a08 / 'mechanics-a08.json')).resolve()
    mech = json.loads(mech_path.read_text(encoding='utf-8'))
    st = mech['stack']
    ssq, holes_spec = st['ssq'], st['stack_holes']
    cfg = resolve_config(st, args.config, meas_u, guardbanded, resolution=meas_res)

    b = k.LoadBoard(str(pcb))
    fps = {fp.GetReference(): fp for fp in b.GetFootprints()}
    design = json.loads((a08 / 'design-a08.json').read_text(encoding='utf-8'))
    catalog = json.loads((a08 / 'parts-a08.json').read_text(encoding='utf-8'))
    variant = {p['ref']: p['variant'] for p in design['parts']}
    group = {r: g for g in catalog['groups'] for r in g['references']}

    results = []

    def emit(rule, status, detail, scope='active_config'):
        assert status in VALID_STATES, f'Invalid status {status}'
        ok = True if status in (SURE, ASSUMED) else (False if status == FAILED else None)
        results.append(dict(rule=rule, status=status, ok=ok, scope=scope, detail=detail))

    t_min, t_max = st['pcb_t'] - st['pcb_tol'], st['pcb_t'] + st['pcb_tol']
    board = (st['pcb_t'], st['pcb_tol'])
    body = (ssq['body'], ssq['body_tol'])
    tail = (ssq['tail_long'], ssq['tail_tol'])
    tail_short = (ssq['tail_short'], ssq['tail_tol'])
    ins_lo, ins_hi = ssq['insertion']
    margin = st['margin']
    gap_min, gap_max = cfg['gap'][0] - cfg['gap'][1], cfg['gap'][0] + cfg['gap'][1]

    # Board outline and mounting holes from the saved PCB
    edges = [d for d in b.GetDrawings() if d.GetLayer() == k.Edge_Cuts]
    ends = [q for d in edges for q in ((mm(d.GetStart().x), mm(d.GetStart().y)), (mm(d.GetEnd().x), mm(d.GetEnd().y)))]
    x_min, x_max = min(p[0] for p in ends), max(p[0] for p in ends)
    y_min, y_max = min(p[1] for p in ends), max(p[1] for p in ends)
    cx, cy = (x_min + x_max) / 2.0, (y_min + y_max) / 2.0
    hole_fps = [fps[r] for r in sorted(fps) if str(fps[r].GetFPID().GetLibItemName()).startswith('MountingHole')]
    at = {fp.GetReference(): xy(fp) for fp in hole_fps}
    holes = [xy(fp) for fp in hole_fps]
    span = math.dist(at['H3'], at['H4'])
    bow_span = span * st['ipc6012_bow_twist_pct'] / 100.0
    bow_diag = math.hypot(x_max - x_min, y_max - y_min) * st['ipc6012_bow_twist_pct'] / 100.0

    # 1. Part heights, per slot
    table, missing, bad_clip, assumed = {}, [], [], set()
    for r, fp in sorted(fps.items()):
        if str(fp.GetFPID().GetLibItemName()) in mech['pad_only']:
            continue
        for slot in c.SLOTS:
            m = c.mpn_for(group[r], slot) if r in group else None
            e = mech['parts'].get(m)
            if e is None or not e.get('source') or 'h' not in e or 'below' not in e:
                missing.append(f'{r} {slot} ({m})')
                continue
            table[r, slot] = e
            if e.get('clip') and c.fitted(variant[r], 'SLOT2'):
                bad_clip.append(r)
            if c.fitted(variant[r], slot) and '[assume]' in e['source'].lower():
                assumed.add(m)
    used = {c.mpn_for(g, s) for g in catalog['groups'] for s in c.SLOTS}
    unused = sorted(set(mech['parts']) - used)
    limits = {'long': tail[0] + tail[1], 'short': tail_short[0] + tail_short[1]}
    rows_ssq = {m: e for m, e in mech['parts'].items() if e.get('ssq')}
    bad_ssq = [m for m, e in rows_ssq.items() if abs(e['h'] - sum(body)) > 0.001 or abs(e['below'] - limits[e['ssq']]) > 0.001]
    emit('height table', FAILED if missing or unused or bad_clip or bad_ssq or len(rows_ssq) != 4 else SURE,
         f'{len({r for r, _ in table})} footprints; missing {missing[:4] or "none"}; unused {unused or "none"}; cut leads on the expansion {bad_clip or "none"}; '
         f'SSQ rows off the print {bad_ssq or "none"}')
    emit('height sources', ASSUMED if assumed else SURE, f'{len(assumed)} fitted part numbers with an assumed height: {sorted(assumed)}')

    # 2. Long tails on the base, short tails on the expansion
    wrong = [f'{slot} {r} {c.mpn_for(group[r], slot)}' for slot, want in st['slots'].items() for r, m in want.items() if c.mpn_for(group[r], slot) != m]
    emit('socket per board', FAILED if wrong else SURE, f'long tails SSQ-…-03 on SLOT1 and SOLO, short tails SSQ-…-01 on SLOT2; wrong {wrong or "none"}')

    # 3. Connector holes in the saved board
    size = {(round(mm(p.GetDrillSize().x), 3), round(mm(p.GetDrillSize().y), 3), round(mm(p.GetSize(k.F_Cu).x), 3)) for r in STACK_CONNECTORS for p in fps[r].Pads()}
    n_holes = sum(len(list(fps[r].Pads())) for r in STACK_CONNECTORS)
    want = {(holes_spec['drill'], holes_spec['drill'], holes_spec['pad'])}
    d_min = min(a for a, _, _ in size) - holes_spec['minus']
    emit('connector holes', SURE if size == want and n_holes == holes_spec['count'] and d_min > ssq['pin_diagonal'] else FAILED,
         f'{n_holes} holes {sorted(size)}; smallest finished {d_min:.2f} mm, pin diagonal {ssq["pin_diagonal"]:.3f} mm, free {d_min - ssq["pin_diagonal"]:.3f} mm')
    half = ssq['pin_square'] / 2.0
    free = math.sqrt((d_min / 2.0) ** 2 - half ** 2) - half
    row_long = max(abs(v) for v in ssq['row_spacing_long']) / 2.0
    row_short = max(abs(v) for v in ssq['row_spacing_short']) / 2.0
    emit('row spacing, short tails', ASSUMED if row_short <= free else PHYSICAL,
         f'sideways room {free:.3f} mm per pin in the smallest hole, row error {row_short:.3f} mm per row if centred; hole position error not included')
    emit('row spacing, long tails', PHYSICAL,
         f'sideways room {free:.3f} mm per pin in the smallest hole, row error up to {row_long:.3f} mm per row if centred. A rigid fit is not guaranteed: '
         'the long tails must flex a little. Try every socket in the bare board without force before soldering.', scope='physical_gate')
    lean = ssq['tail_long'] * math.tan(math.radians(ssq['sway_deg_hand']))
    emit('straightness of the long tails', PHYSICAL,
         f'{ssq["sway_deg_hand"]:.0f} deg allowed on the print is {lean:.2f} mm at the tip. A spare bare board must slide over all {holes_spec["count"]} pins before mating.', scope='physical_gate')

    def protrusion(r, slot):
        e = table[r, slot]
        if fps[r].IsFlipped():
            return e['h']
        if e['below'] <= 0:
            return 0.0
        p = e['below'] - t_min
        return min(p, st['clipped_lead_max']) if e.get('clip') else p

    refs = sorted({r for r, _ in table})
    yard, tht = {}, {}
    for r in refs:
        fp = fps[r]
        fp.BuildCourtyardCaches()
        cyd = fp.GetCourtyard(k.B_CrtYd if fp.IsFlipped() else k.F_CrtYd)
        yard[r] = box(cyd.BBox()) if cyd.OutlineCount() else box(fp.GetBoundingBox(False))
        tht[r] = [box(p.GetBoundingBox()) for p in fp.Pads() if p.GetAttribute() == k.PAD_ATTRIB_PTH]

    # 4. Underside of the base against the gap, connectors excluded (their tails belong inside the sockets)
    down, ref = max((protrusion(r, 'SLOT1'), r) for r in refs if c.fitted(variant[r], 'SLOT1') and r not in STACK_CONNECTORS)
    flat, curved = gap_min - down - margin, gap_min - bow_diag - down - margin
    emit('underside of the base', SURE if curved >= -EPS else (ASSUMED if flat >= -EPS else FAILED),
         f'{ref} reaches {down:.3f} mm down; room left {flat:.3f} mm, {curved:.3f} mm with {bow_diag:.2f} mm board bow, after {margin:.2f} mm margin')

    # 5. Every expansion part under the base
    rows, worst, viol = [], None, []
    for r in refs:
        if fps[r].IsFlipped() or not c.fitted(variant[r], 'SLOT2'):
            continue
        e = table[r, 'SLOT2']
        above = [(protrusion(u, 'SLOT1'), u) for u in refs if c.fitted(variant[u], 'SLOT1') and protrusion(u, 'SLOT1') > 0
                 and not (r in STACK_CONNECTORS and u == r)
                 and any(overlap(yard[r], bx) for bx in ([yard[u]] if fps[u].IsFlipped() else tht[u]))]
        p, who = max(above) if above else (0.0, 'flat underside')
        slack = gap_min - (e['h'] + p + margin)
        rows.append(dict(ref=r, mpn=c.mpn_for(group[r], 'SLOT2'), h=round(e['h'], 3), above=who, protrusion=round(p, 3), slack=round(slack, 3)))
        worst = min(worst or (slack, r, e['h'], who, p), (slack, r, e['h'], who, p))
        if slack < -EPS:
            viol.append(f'{r} {e["h"]:.3f} + {who} {p:.3f} (slack {slack:+.3f})')
    for x in st['extra_pins']:                 # pins that a build step adds to a hole that the BOM leaves empty
        e = mech['parts'][x['mpn']]
        pad = next(p for p in fps[x['ref']].Pads() if p.GetNumber() == x['pad'])
        px, py = xy(pad)
        half_x = st['pitch'] / 2.0
        area = (px - half_x, py - half_x, px + half_x, py + half_x)
        if c.fitted(variant[x['ref']], x['slot']) or pad.GetAttribute() != k.PAD_ATTRIB_PTH:
            viol.append(f'{x["ref"]}.{x["pad"]} on {x["slot"]} is not an empty hole')
        above = [(protrusion(u, 'SLOT1'), u) for u in refs if c.fitted(variant[u], 'SLOT1') and protrusion(u, 'SLOT1') > 0
                 and any(overlap(area, bx) for bx in ([yard[u]] if fps[u].IsFlipped() else tht[u]))]
        p, who = max(above) if above else (0.0, 'flat underside')
        slack = gap_min - (e['h'] + p + margin)
        name = f'extra pin {x["ref"]}.{x["pad"]}'
        rows.append(dict(ref=name, mpn=x['mpn'], h=e['h'], above=who, protrusion=round(p, 3), slack=round(slack, 3)))
        worst = min(worst, (slack, name, e['h'], who, p))
        if slack < -EPS:
            viol.append(f'{name} {e["h"]:.3f} + {who} {p:.3f} (slack {slack:+.3f})')
    s_w, r_w, h_w, who_w, p_w = worst
    emit('expansion parts under the base', FAILED if viol else ASSUMED,
         f'{len(rows)} parts; least room {s_w:+.3f} mm at {r_w} ({h_w:.3f} + {who_w} {p_w:.3f} + {margin:.2f} in {gap_min:.2f} mm, flat boards); too tall {viol or "none"}')
    tight = sorted((x for x in rows if x['above'] != 'flat underside'), key=lambda x: x['slack'])[:4]
    emit('expansion parts under lead ends', FAILED if any(x['slack'] < -EPS for x in tight) else ASSUMED,
         '; '.join(f'{x["ref"]} under {x["above"]} {x["slack"]:+.3f} mm' for x in tight))

    # 6. Pins inside the sockets, solder space, budget for bow and lift
    sc = corners(cfg['gap'], tail, body, board, cfg['stud'])
    low, high = sc['ins'][0] - ins_lo, ins_hi - sc['ins'][2]
    emit('pin inside the socket', ASSUMED if low >= -EPS and high >= -EPS else FAILED,
         f'{sc["ins"][0]:.3f} / {sc["ins"][1]:.3f} / {sc["ins"][2]:.3f} mm (min, nominal, max) in Samtec\'s {ins_lo:.3f} to {ins_hi:.3f}; '
         f'margins {low:+.3f} and {high:+.3f}; flat boards, seated sockets, body tolerance assumed')
    emit('space for solder joints under the base', ASSUMED if sc['space'][0] >= st['fillet_max'] - EPS else FAILED,
         f'{sc["space"][1]:.3f} mm nominal, {sc["space"][0]:.3f} mm least; a joint may be {st["fillet_max"]:.2f} mm high')
    lift = st['socket_lift_max']
    lifted = [corners(cfg['gap'], tail, body, board, cfg['stud'], lift_upper=u, lift_lower=v) for u, v in ((lift, 0.0), (0.0, lift))]
    ok_lift = lifted[0]['ins'][0] >= ins_lo - EPS and lifted[1]['ins'][2] <= ins_hi + EPS and lifted[1]['space'][0] >= st['fillet_max'] - EPS
    emit(f'one socket {lift:.1f} mm off the board', ASSUMED if ok_lift else FAILED,
         f'pin depth {lifted[0]["ins"][0]:.3f} mm least (base socket high), {lifted[1]["ins"][2]:.3f} mm most (expansion socket high)')
    bowed = corners(cfg['gap'], tail, body, board, cfg['stud'], extra_gap=bow_span)
    emit('sensitivity: one board bowed to the fabrication limit', ASSUMED if bowed['ins'][0] >= ins_lo - EPS else FAILED,
         f'{bow_span:.3f} mm bow over {span:.0f} mm between H3 and H4 leaves {bowed["ins"][0]:.3f} mm in the worst case, {bowed["ins"][1]:.3f} mm nominal. '
         f'All bow plus lift that opens the gap may total {low:.3f} mm. Choose flat boards and measure the gap beside the connectors.', scope='sensitivity')
    lo_r, hi_r = cfg['accept_reading_mm']
    emit('gap beside the connectors', ASSUMED if cfg['window'][0] <= gap_min and gap_max <= cfg['window'][1] else FAILED,
         f'allowed {cfg["window"][0]:.3f} to {cfg["window"][1]:.3f} mm; accept a reading of {lo_r} to {hi_r} mm (U {cfg["meas_U"]} mm, step {cfg["resolution"]} mm), with one socket up to {lift:.1f} mm off its board; '
         f'spacers give {gap_min:.2f} to {gap_max:.2f} mm')

    # 7. Wrong poses: no pin may touch while a stud is blocked
    contacts = [xy(p) for r in STACK_CONNECTORS for p in fps[r].Pads()]
    drill = min(mm(p.GetDrillSize().x) for fp in hole_fps for p in fp.Pads())
    capture = (drill - st['stud']['diameter']) / 2.0 + st['stud']['lead_in']
    keep, pitch = st['contact_keepout'], st['pitch']

    def pose(pt, rot, dx, dy):
        x, y = (2 * cx - pt[0], 2 * cy - pt[1]) if rot else pt
        return (x + dx, y + dy)

    poses = []
    for rot, dx, dy in itertools.product((0, 180), (-pitch, 0.0, pitch), (-pitch, 0.0, pitch)):
        if rot == 0 and dx == 0 and dy == 0:
            continue
        near = [min(math.dist(pose(q, rot, dx, dy), s) for s in contacts) for q in contacts]
        miss = max(min(math.dist(pose(h, rot, dx, dy), s) for h in holes) for s in holes)
        engaged = sum(1 for d in near if d < keep)
        blocked = miss > capture
        name = f'{"turned 180" if rot else "shifted"} dx {dx:+.2f} dy {dy:+.2f}'
        poses.append(dict(pose=name, nearest_tail_mm=round(min(near), 2), tails_in_contacts=engaged, worst_stud_miss_mm=round(miss, 2), blocked=blocked))
        good = blocked and (not rot or min(near) >= keep)
        emit(f'wrong pose ({name})', ASSUMED if good else FAILED,
             f'a stud misses its hole by {miss:.2f} mm (capture {capture:.2f} assumed), {engaged} pins would line up')
    lever = max(math.dist(at['H1'], xy(p)) for p in fps['J18'].Pads())
    lead = sc['lead']
    emit('studs enter before the pins', ASSUMED if lead[0] > EPS else FAILED,
         f'{lead[1]:.3f} mm nominal, {lead[0]:.3f} mm least, for parallel boards; tilt up to {math.degrees(math.atan(max(lead[0], 0) / lever)):.2f} deg over {lever:.0f} mm is covered')
    chamfer = st['stud']['axial_chamfer_sensitivity']
    emit('sensitivity: studs with a 0.3 mm blunt tip', ASSUMED if lead[0] - chamfer > EPS else FAILED, f'{lead[0] - chamfer:.3f} mm least', scope='sensitivity')

    # 8. Hardware around the mounting holes
    radius = {'spacer': cfg['hex_af'] / math.sqrt(3.0), 'foot': st['foot']['hex_af'] / math.sqrt(3.0), 'nut': st['nut_af'] / math.sqrt(3.0), 'washer': st['washer_od'] / 2.0}
    big = max(radius, key=radius.get)
    r_keep = radius[big] + st['keepout_tol']
    for fp, h in zip(hole_fps, holes):
        near = []
        for r, f in fps.items():
            if f is fp:
                continue
            f.BuildCourtyardCaches()
            if r in JACKS:
                x, y = xy(f)
                distances = [point_box(h, (x - 18.1, y - 3.5, x - 2.54, y + 3.5))]
                for pad in f.Pads():
                    px, py = xy(pad)
                    distances.append(math.dist(h, (px, py)) - 1.55 if pad.GetNumber() == '1'
                                     else math.hypot(max(abs(h[0] - px) - 1.05, 0.0), h[1] - py) - 1.45)
                near.append((min(distances), r))
            else:
                cyd = f.GetCourtyard(k.B_CrtYd if f.IsFlipped() else k.F_CrtYd)
                bx = ([box(cyd.BBox())] if cyd.OutlineCount() else []) + [box(p.GetBoundingBox()) for p in f.Pads()]
                if bx:
                    near.append((min(point_box(h, q) for q in bx), r))
        d_near, r_near = min(near)
        name = fp.GetReference()
        emit(f'hardware at {name}', FAILED if d_near < r_keep - EPS else (ASSUMED if r_near in JACKS else SURE),
             f'nearest {r_near} at {d_near:.3f} mm; {big} needs {r_keep:.3f} mm (left {d_near - r_keep:+.3f} mm)'
             + ('; jack width 6.4 mm assumed' if r_near in JACKS else ''))
        if name in ('H1', 'H4'):
            clear = d_near - st['nut_driver_barrel_od'] / 2.0
            driver = args.wrench == 'nut_driver_od8p5'
            emit(f'tool at {name}', FAILED if driver and clear < -EPS else ASSUMED,
                 f'{"nut driver, 8.5 mm barrel" if driver else "5.5 mm open spanner from the board edge"}; a nut driver would leave {clear:+.3f} mm to {r_near}')

    # 9. Threads
    exposed = cfg['stud'][0] - cfg['stud'][1] - t_max - st['washer_h'] - st['nut_h']
    emit('stud through board, washer and nut', ASSUMED if exposed > EPS else FAILED, f'{exposed:.2f} mm of stud left above the nut in the worst case')
    foot = st['foot']
    left = thread_reserve(*cfg['tli'], foot, t_min)
    engage = foot['stud_length'] - foot['stud_tol'] - t_max
    emit(f'foot {foot["mpn"]} in spacer {cfg["spacer"]}', ASSUMED if left > EPS and engage > EPS else FAILED,
         f'{engage:.2f} mm of thread overlap at least, {left:+.2f} mm drawing clearance. Check usable depth on the parts.')
    # The excluded pairing is a policy decision independent of the clearance calculation.
    wf, fb = st['wrong_foot'], st['fallback_standoff']
    advisory = excluded_pair(fb, wf, t_min)
    if (cfg['spacer'], cfg['foot']) == ('971120324', '971100354'):
        emit('excluded foot and spacer combination', FAILED, 'Use 971100324 as the foot with 971120324.')

    # 10. Height above the table. A base used alone stands on four spacers, not on the 10 mm feet.
    for title, slot, height in ((f'expansion on feet {foot["mpn"]}', 'SLOT2', foot['length'] - foot['tol']),
                                (f'base alone on spacers {cfg["spacer"]}', 'SOLO', gap_min)):
        p, r = max((protrusion(r, slot), r) for r in refs if c.fitted(variant[r], slot))
        room = height - p - margin
        emit(title, SURE if room - bow_diag >= -EPS else (ASSUMED if room >= -EPS else FAILED),
             f'{r} reaches {p:.3f} mm down, {height:.2f} mm of height: {room:.3f} mm left after {margin:.2f} mm margin, {room - bow_diag:.3f} mm with board bow')

    # 11. Plated slots of the jacks (GB-007)
    slots = [(round(min(mm(p.GetDrillSize().x), mm(p.GetDrillSize().y)), 3), round(max(mm(p.GetDrillSize().x), mm(p.GetDrillSize().y)), 3), f'{r}.{p.GetNumber()}')
             for r in JACKS if r in fps for p in fps[r].Pads() if p.GetDrillSize().x != p.GetDrillSize().y and p.GetAttribute() == k.PAD_ATTRIB_PTH]
    bad = [s for s in slots if abs(s[0] - 2.10) > 0.02 or abs(s[1] - 4.20) > 0.02]
    emit('jack plated slots (GB-007)', SURE if len(slots) == 16 and not bad else FAILED, f'{len(slots)} of 16 slots, 2.10 x 4.20 mm; bad {bad or "none"}')

    # 12. A spare bare board as pin gauge on the long tails
    short = tail[0] - tail[1] - t_max
    emit('spare board as pin gauge', SURE if short >= st['nut_h'] + t_max else FAILED,
         f'at least {short:.2f} mm of tail below the base, {st["nut_h"] + t_max:.2f} mm needed for a nut as distance and the gauge board')

    # 13. Missing maker data
    for rule, detail in (
        ('Samtec: SSQ body height tolerance', 'The print gives .335 in as reference only. +/-0.25 mm is assumed. Measure the delivered sockets.'),
        ('Samtec: hand-solder limits', 'The catalogue marks -D parts lead-free solderable with an LCP body. No iron temperature or time is published.'),
        ('Samtec: first contact depth', 'The depth at which a pin first touches is not published. Never mate or unmate with power.'),
        ('Samtec: SSQ tail into SSQ socket', 'The 0.64 mm square gold tail fits the socket by dimension. Contact force and wear of this pair are not published.'),
        ('Würth: usable thread and stud tip', 'Part drawings dated 2020-07-28 give thread lengths. Verify seating and stud entry before contact on the actual parts.'),
        ('Sinelink 850002-05: tolerances', 'Rev A0 has no date and no general tolerance. The housing height 6.70 mm is assumed.'),
        ('JLCPCB: delivered bow and unplated holes', 'The bow is only limited by IPC-6012 (0.75 %). Check delivered flatness and the 3.20 mm holes.'),
    ):
        emit(rule, NO_EVIDENCE, detail, scope='evidence_gap')

    # 14. Physical gates
    gates = mech['verification_gates']
    v07 = gates['V-07']['status']
    emit('gate V-07', PHYSICAL, f'{v07}. No independent measurement is claimed. Still to do: {"; ".join(gates["V-07"]["retained_requirements"])}', scope='physical_gate')
    for name in ('V-08', 'V-09', 'V-10', 'USB-01'):
        emit(f'gate {name}', PHYSICAL, '; '.join(gates[name]['items']), scope='physical_gate')

    comparison = {}
    for mode in ('rc3', 'stud6'):
        mc = resolve_config(st, mode, meas_u, guardbanded, resolution=meas_res)
        ms = corners(mc['gap'], tail, body, board, mc['stud'])
        comparison[f'{mode} {mc["spacer"]}'] = dict(pin_depth_mm=[round(v, 3) for v in ms['ins']], solder_space_mm=[round(v, 3) for v in ms['space']],
                                                    stud_lead_mm=[round(v, 3) for v in ms['lead']], accept_reading_mm=mc['accept_reading_mm'])

    counts = {s: sum(1 for r in results if r['status'] == s) for s in VALID_STATES}
    fails = [r for r in results if r['scope'] == 'active_config' and r['status'] == FAILED]
    holds = [r for r in results if r['status'] in (NO_EVIDENCE, PHYSICAL)]
    exit_code = 1 if fails else (2 if holds else 0)
    overall = {1: 'FAIL_CONFIRMED_ACTIVE_CONFIG', 2: 'HOLD_OPEN_EVIDENCE_AND_PHYSICAL_GATES', 0: 'PASS_UNQUALIFIED'}[exit_code]
    f, g, t = foot['length'], cfg['gap'][0], st['pcb_t']
    heights = dict(expansion_underside=f, expansion_top=f + t, base_underside=f + t + g, base_top=f + 2 * t + g,
                   top_of_sockets=round(f + 2 * t + g + body[0], 2), top_of_F1=round(f + 2 * t + g + mech['parts']['MF-R020']['h'], 2))
    payload = dict(
        tool='hardware-a0.8/tools/check_mech_a08.py', board=pcb.name, mechanics_file=mech_path.name, config=cfg,
        measurement=dict(U_mm=meas_u, resolution_mm=meas_res, guardbanded=guardbanded), wrench=args.wrench, overall_verdict=overall, exit_code=exit_code,
        limits_mm=dict(gap=[round(gap_min, 3), round(gap_max, 3)], gap_window_at_connectors=[round(v, 3) for v in cfg['window']],
                       opening_budget=round(low, 3), closing_budget=round(high, 3), pcb=[round(t_min, 3), round(t_max, 3)], smallest_finished_hole=round(d_min, 3),
                       sideways_room_per_pin=round(free, 3), bow_H3_H4=round(bow_span, 3), bow_diagonal=round(bow_diag, 3), stud_capture=round(capture, 3)),
        heights_above_table_mm=heights, verification_gates=gates, summary_by_state=counts, active_config_failures=len(fails),
        comparison=comparison, excluded_pair=advisory, results=results, poses=poses, heights=rows)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=1, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')

    print(f'mech [{cfg["name"]} {cfg["spacer"]} | {args.wrench}] -> {overall} (exit {exit_code})')
    print('  States:', ' | '.join(f'{s}={counts[s]}' for s in VALID_STATES))
    print(f'  pin depth {sc["ins"][0]:.2f}/{sc["ins"][1]:.2f}/{sc["ins"][2]:.2f} mm, solder space {sc["space"][0]:.2f} mm, stud lead {lead[0]:.2f} mm, '
          f'accept a gap reading of {lo_r} to {hi_r} mm beside J18 and J19')
    print(f'  Active-config CONFIRMED_FAILURE: {len(fails)} | Open holds: {len(holds)}')
    for r in results:
        if r['status'] == FAILED:
            print(f'  FAIL [{r["scope"]}] {r["rule"]} | {r["detail"]}')
    print(f'  EXCLUDED: foot {advisory["foot"]} with spacer {advisory["spacer"]}. '
          f'Drawing reserve {advisory["drawing_reserve_mm"]:+.3f} mm ({advisory["geometry"]}). {advisory["reason"]}')
    print('  Exit legend: 0 nothing open; 1 active failure; 2 no active failure, held by open evidence and physical gates')
    return exit_code


if __name__ == '__main__':
    try:
        sys.exit(main())
    except ValueError as exc:
        sys.exit(f'mechanical input error: {exc}')
