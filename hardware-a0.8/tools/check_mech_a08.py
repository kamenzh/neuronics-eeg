#!/usr/bin/env python3
"""A0.8 RC2 (Phase 2D + P3-05) stack mechanics validator — 5-state classification.

Run with KiCad's Python:
    "C:/Program Files/KiCad/10.0/bin/python.exe" check_mech_a08.py [options]

Options:
  --project-dir PATH    hardware-a0.8 directory (default: parent of tools/)
  --mechanics PATH      mechanics-a08.json path (default: <project-dir>/mechanics-a08.json)
  --out PATH            output JSON path (default: <project-dir>/validation/mech-a08.json)
  --config MODE         baseline | trial_stock | trial_sorted (default: baseline)
  --wrench TOOL         nut_driver_od8p5 | open_end_thin (default: nut_driver_od8p5)
  --meas-U FLOAT        expanded measurement uncertainty in mm for trial_sorted (default: 0.01;
                        must be finite and >= 0 in all modes, and < sorted_target_tol when guardbanded)
  --meas-res FLOAT      instrument resolution in mm for inward rounding of accept_band_mm (default: 0.0001;
                        must be finite and > 0)
  --no-guardband        do not guardband sorted readings (adds meas-U to effective G tolerance)

Classification states (every result carries exactly one):
  - GUARANTEED_COMPLIANCE           Linear worst-case verified with sourced limits.
  - ASSUMPTION_DEPENDENT_COMPLIANCE Passes only under explicit assumptions (e.g., zero bow/lift,
                                    assumed chamfer, assumed jack height, parallel approach).
  - INSUFFICIENT_EVIDENCE           Missing vendor specification or untoleranced dimension.
  - PHYSICAL_QUALIFICATION_REQUIRED Open physical build/bench gate (V-07 retained build checks,
                                    V-08, V-09, V-10, USB-01).
  - CONFIRMED_FAILURE               Linear worst-case failure or geometric interference.

Exit codes (never weakens limits to fabricate PASS):
  0 = Zero CONFIRMED_FAILURE, zero INSUFFICIENT_EVIDENCE, zero PHYSICAL_QUALIFICATION_REQUIRED.
  1 = At least one CONFIRMED_FAILURE in active_config, or invalid input / runtime error.
  2 = Zero CONFIRMED_FAILURE in active_config, but open INSUFFICIENT_EVIDENCE or
      PHYSICAL_QUALIFICATION_REQUIRED holds remain.

NOTE: RSS values are reported strictly as SUPPLEMENTAL_ONLY and are NEVER used for pass/fail.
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
VALID_STATES = (
    'GUARANTEED_COMPLIANCE',
    'ASSUMPTION_DEPENDENT_COMPLIANCE',
    'INSUFFICIENT_EVIDENCE',
    'PHYSICAL_QUALIFICATION_REQUIRED',
    'CONFIRMED_FAILURE',
)
EPS = 1e-9  # IEEE-754 rounding guard only; never relaxes acceptance limits
DEFAULT_MEAS_RES_MM = 0.0001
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


def rss(*vals):
    return math.sqrt(sum(v * v for v in vals))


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


def compute_accept_band(nominal, target_tol, meas_u, guardbanded, resolution=DEFAULT_MEAS_RES_MM):
    """Compute sorting acceptance band [lo, hi] in mm, rounded strictly inward to resolution."""
    if not isinstance(guardbanded, bool):
        raise ValueError(f'guardbanded must be bool, got {guardbanded!r}')
    nom = float(nominal)
    tol = float(target_tol)
    if not math.isfinite(nom) or nom <= 0.0:
        raise ValueError(f'Invalid nominal length {nominal!r}: must be finite and > 0')
    if not math.isfinite(tol) or tol <= 0.0:
        raise ValueError(f'Invalid sorted_target_tol {target_tol!r}: must be finite and > 0')

    u_val = parse_meas_u(meas_u)
    res_val = parse_meas_resolution(resolution)

    with localcontext() as ctx:
        ctx.prec = 50
        try:
            nom_d = Decimal(str(nom))
            tol_d = Decimal(str(tol))
            u_d = Decimal(str(u_val))
            res_d = Decimal(str(res_val))

            if guardbanded:
                if u_d >= tol_d:
                    raise ValueError(
                        f'Expanded uncertainty U={u_val} >= target_tol={tol}: empty guardbanded band'
                    )
                half_d = tol_d - u_d
            else:
                half_d = tol_d

            lo_exact = nom_d - half_d
            hi_exact = nom_d + half_d

            q_lo, r_lo = divmod(lo_exact, res_d)
            lo_q = (q_lo + (1 if lo_exact >= 0 and r_lo > 0 else 0)) * res_d
            q_hi, r_hi = divmod(hi_exact, res_d)
            hi_q = (q_hi - (1 if hi_exact < 0 and r_hi < 0 else 0)) * res_d
        except InvalidOperation as exc:
            raise ValueError(
                f'Numeric overflow computing acceptance band for resolution {res_val} mm'
            ) from exc

        if lo_q < lo_exact or hi_q > hi_exact:
            raise ValueError(
                f'Internal error: acceptance band [{lo_q}, {hi_q}] escaped exact bounds [{lo_exact}, {hi_exact}]'
            )
        if lo_q >= hi_q:
            mode = 'guardbanded' if guardbanded else 'unguarded'
            raise ValueError(
                f'Empty {mode} acceptance band after inward rounding to resolution {res_val} mm '
                f'(exact [{lo_exact}, {hi_exact}] -> rounded [{lo_q}, {hi_q}])'
            )
        band = [float(lo_q), float(hi_q)]
        if (band[0] >= band[1] or Decimal(str(band[0])) != lo_q or Decimal(str(band[1])) != hi_q
                or (guardbanded and u_d > 0 and half_d == tol_d)):
            raise ValueError('Measurement precision is outside the supported numeric range')
        return band


def stack_64_corners(g_nom, g_tol, s_nom, s_tol, c_nom, d_nom, esq_tol, t_nom, t_tol,
                     ins_min, ins_max, fillet_allow, fillet_target, nut_h, washer_h,
                     tli_nom, tli_tol, s_l=0.0, s_u=0.0, bow_extra=0.0, axial_chamfer=0.0):
    """Exact 2^6 = 64-corner linear worst-case evaluation + supplemental RSS."""
    vals_i, vals_f, vals_l, vals_exp = [], [], [], []
    for a, b, c, d, e, f in itertools.product((-1.0, 1.0), repeat=6):
        t = t_nom + a * t_tol
        g = g_nom + b * (g_tol + bow_extra)
        c_lo = c_nom + c * esq_tol
        d_up = d_nom + d * esq_tol
        c_up = c_nom + e * esq_tol
        s = s_nom + f * s_tol
        fil = g - c_lo - s_l
        ins = d_up - c_up - t - s_u - fil
        lead = s - ins
        vals_f.append(fil)
        vals_i.append(ins)
        vals_l.append(lead)
        vals_exp.append(s - t)

    i_nom = d_nom - t_nom - g_nom + s_l - s_u
    f_nom = g_nom - c_nom - s_l
    l_nom = s_nom - i_nom
    l_rss = l_nom - rss(s_tol, g_tol + bow_extra, esq_tol, esq_tol, esq_tol, t_tol)
    i_min, i_max = min(vals_i), max(vals_i)
    f_min, f_max = min(vals_f), max(vals_f)
    l_tip_wc = min(vals_l)
    exp_min, exp_max = min(vals_exp), max(vals_exp)
    return {
        'I_nom': i_nom,
        'I_min_wc': i_min,
        'I_max_wc': i_max,
        'margin_I_low': i_min - ins_min,
        'margin_I_high': ins_max - i_max,
        'F_nom': f_nom,
        'F_min_wc': f_min,
        'F_max_wc': f_max,
        'fillet_res_0p50': f_min - fillet_allow,
        'fillet_res_target': f_min - fillet_target,
        'L_nom': l_nom,
        'L_rss_supplemental': l_rss,
        'L_tip_wc': l_tip_wc,
        'L_after_axial_wc': l_tip_wc - axial_chamfer,
        'stud_exp_min': exp_min,
        'stud_exp_max': exp_max,
        'above_nut_min': exp_min - nut_h,
        'above_nut_max': exp_max - nut_h,
        'above_nut_washer_min': exp_min - nut_h - washer_h,
        'above_nut_washer_max': exp_max - nut_h - washer_h,
        'blind_Tli_clear_3bd_min': (tli_nom - tli_tol) - exp_max,
    }


def resolve_config(st, config, meas_u, guardbanded, resolution=DEFAULT_MEAS_RES_MM):
    if config not in ('baseline', 'trial_stock', 'trial_sorted'):
        raise ValueError(f'Unknown config {config!r}')
    meas_u_val = parse_meas_u(meas_u)
    res_val = parse_meas_resolution(resolution)

    so = st['standoff']
    foot = st['foot']
    stud = st['stud']
    trial = st['trial_hardware']
    so_t = trial['standoff_971120354']
    ft_t = trial['foot_971100354']

    if config == 'baseline':
        return {
            'name': 'baseline_971120324',
            'so_mpn': so.get('mpn', '971120324'),
            'foot_mpn': foot.get('mpn', '971100324'),
            'g_nom': float(so['length']),
            'g_tol': float(so['tol']),
            's_nom': float(stud['length']),
            's_tol': float(stud['tol']),
            'tli_nom': float(so.get('tli', 6.0)),
            'tli_tol': float(so.get('tli_tol', 0.1)),
            'hex_af': float(so.get('hex_af', st['hex_af'])),
            'foot_len': float(foot['length']),
            'foot_tol': float(foot['tol']),
            'foot_tlo': float(foot.get('stud_length', 6.0)),
            'foot_tlo_tol': float(foot.get('stud_tol', 0.1)),
            'sorted': False,
            'meas_U': 0.0,
            'guardbanded': False,
            'accept_band_mm': None,
        }
    elif config == 'trial_stock':
        return {
            'name': 'trial_971120354_stock',
            'so_mpn': so_t['mpn'],
            'foot_mpn': ft_t['mpn'],
            'g_nom': float(so_t['length']),
            'g_tol': float(so_t['tol']),
            's_nom': float(so_t['stud_length']),
            's_tol': float(so_t['stud_tol']),
            'tli_nom': float(so_t['tli']),
            'tli_tol': float(so_t['tli_tol']),
            'hex_af': float(so_t['hex_af']),
            'foot_len': float(ft_t['length']),
            'foot_tol': float(ft_t['tol']),
            'foot_tlo': float(ft_t['stud_length']),
            'foot_tlo_tol': float(ft_t['stud_tol']),
            'sorted': False,
            'meas_U': 0.0,
            'guardbanded': False,
            'accept_band_mm': None,
        }
    else:  # trial_sorted
        target_tol = float(so_t['sorted_target_tol'])
        band = compute_accept_band(
            float(so_t['length']), target_tol, meas_u_val, guardbanded, resolution=res_val
        )
        g_eff_tol = target_tol if guardbanded else (target_tol + meas_u_val)
        return {
            'name': 'trial_971120354_sorted',
            'so_mpn': so_t['mpn'],
            'foot_mpn': ft_t['mpn'],
            'g_nom': float(so_t['length']),
            'g_tol': g_eff_tol,
            's_nom': float(so_t['stud_length']),
            's_tol': float(so_t['stud_tol']),
            'tli_nom': float(so_t['tli']),
            'tli_tol': float(so_t['tli_tol']),
            'hex_af': float(so_t['hex_af']),
            'foot_len': float(ft_t['length']),
            'foot_tol': float(ft_t['tol']),
            'foot_tlo': float(ft_t['stud_length']),
            'foot_tlo_tol': float(ft_t['stud_tol']),
            'sorted': True,
            'meas_U': meas_u_val,
            'guardbanded': guardbanded,
            'accept_band_mm': band,
        }


def _normalize_argv(argv):
    """Attach negative/special value tokens (e.g. -inf, -1e-6) to value flags before argparse runs."""
    out = []
    i = 0
    while i < len(argv):
        tok = argv[i]
        if tok in VALUE_FLAGS and i + 1 < len(argv):
            nxt = argv[i + 1]
            if nxt != '-h' and not nxt.startswith('--'):
                out.append(f'{tok}={nxt}')
                i += 2
                continue
        out.append(tok)
        i += 1
    return out


def parse_args(argv=None):
    default_a08 = Path(__file__).resolve().parents[1]
    ap = argparse.ArgumentParser(description='A0.8 RC2 5-state mechanical validator')
    ap.add_argument('--project-dir', type=Path, default=default_a08)
    ap.add_argument('--mechanics', type=Path, default=None)
    ap.add_argument('--out', type=Path, default=None)
    ap.add_argument('--config', choices=('baseline', 'trial_stock', 'trial_sorted'), default='baseline')
    ap.add_argument('--wrench', choices=('nut_driver_od8p5', 'open_end_thin'), default='nut_driver_od8p5')
    ap.add_argument('--meas-U', nargs='?', const='', type=str, default='0.01', dest='meas_u')
    ap.add_argument('--meas-res', nargs='?', const='', type=str, default=str(DEFAULT_MEAS_RES_MM), dest='meas_res')
    ap.add_argument('--no-guardband', action='store_true')
    raw_argv = sys.argv[1:] if argv is None else list(argv)
    return ap.parse_args(_normalize_argv(raw_argv))


def main(argv=None):
    args = parse_args(argv)
    a08 = args.project_dir.resolve()
    out_path = (args.out or (a08 / 'validation/mech-a08.json')).resolve()
    if out_path.suffix.lower() != '.json' or out_path in {
        (a08 / name).resolve() for name in ('design-a08.json', 'parts-a08.json', 'mechanics-a08.json', 'interface-a08.json')
    } or (args.mechanics and out_path == args.mechanics.resolve()):
        raise ValueError('Specify a separate JSON report file')
    if out_path.exists():
        out_path.unlink()  # never leave stale output on early error or bad input

    meas_u = parse_meas_u(args.meas_u)
    meas_res = parse_meas_resolution(args.meas_res)
    guardbanded = not args.no_guardband

    sys.path.insert(0, str(a08 / 'tools'))
    import a08_common as c  # noqa: E402

    pcb = a08 / 'kicad/neuronic_a08.kicad_pcb'
    mech_path = (args.mechanics or (a08 / 'mechanics-a08.json')).resolve()

    mech = json.loads(mech_path.read_text(encoding='utf-8'))
    st = mech['stack']
    esq = st['esq']
    stud = st['stud']

    # Validate active config and trial_sorted comparison upfront before board load
    cfg = resolve_config(st, args.config, meas_u, guardbanded, resolution=meas_res)
    resolve_config(st, 'trial_sorted', meas_u, guardbanded, resolution=meas_res)

    b = k.LoadBoard(str(pcb))
    fps = {fp.GetReference(): fp for fp in b.GetFootprints()}
    design_data = json.loads((a08 / 'design-a08.json').read_text(encoding='utf-8'))
    parts_data = json.loads((a08 / 'parts-a08.json').read_text(encoding='utf-8'))
    variant = {p['ref']: p['variant'] for p in design_data['parts']}
    mpn = {r: g['mpn'] for g in parts_data['groups'] for r in g['references']}

    results = []

    def emit(rule, status, detail, scope='active_config'):
        assert status in VALID_STATES, f'Invalid status {status}'
        ok = True if status in ('GUARANTEED_COMPLIANCE', 'ASSUMPTION_DEPENDENT_COMPLIANCE') else (
            False if status == 'CONFIRMED_FAILURE' else None
        )
        results.append({'rule': rule, 'status': status, 'ok': ok, 'scope': scope, 'detail': detail})

    # Tolerance limits (exact inch-derived ESQ dimensions)
    t_nom, t_tol = float(st['pcb_t']), float(st['pcb_tol'])
    t_min, t_max = t_nom - t_tol, t_nom + t_tol
    c_nom, d_nom = float(esq['body']), float(esq['overall'])
    esq_tol = float(esq['body_tol'])
    if abs(float(esq['overall_tol']) - esq_tol) > EPS:
        raise ValueError('body_tol and overall_tol differ; update 64-corner evaluator for distinct tolerances')
    body_min, body_max = c_nom - esq_tol, c_nom + esq_tol
    tail_min = (d_nom - esq_tol) - body_max
    tail_max = (d_nom + esq_tol) - body_min
    ins_lo, ins_hi = float(esq['insertion'][0]), float(esq['insertion'][1])
    margin = float(st['margin'])
    fillet_allow = float(st['fillet_max'])
    fillet_target = float(st.get('fillet_target_hand', 0.30))
    nut_h = float(st['nut_h'])
    washer_h = float(st.get('washer_h', 0.50))
    axial_sens = float(stud.get('axial_chamfer_sensitivity', 0.30))
    ipc_pct = float(st.get('ipc6012_bow_twist_pct', 0.75))
    driver_od = float(st.get('nut_driver_barrel_od', 8.50))
    driver_r = driver_od / 2.0

    gap_min = cfg['g_nom'] - cfg['g_tol']
    gap_max = cfg['g_nom'] + cfg['g_tol']

    # Board outline & mounting holes
    edges = [d for d in b.GetDrawings() if d.GetLayer() == k.Edge_Cuts]
    ends = [q for d in edges for q in ((mm(d.GetStart().x), mm(d.GetStart().y)), (mm(d.GetEnd().x), mm(d.GetEnd().y)))]
    x_min, x_max = min(p[0] for p in ends), max(p[0] for p in ends)
    y_min, y_max = min(p[1] for p in ends), max(p[1] for p in ends)
    cx, cy = (x_min + x_max) / 2.0, (y_min + y_max) / 2.0
    board_diag = math.hypot(x_max - x_min, y_max - y_min)

    hole_fps = [fps[r] for r in sorted(fps) if str(fps[r].GetFPID().GetLibItemName()).startswith('MountingHole')]
    holes_map = {fp.GetReference(): xy(fp) for fp in hole_fps}
    holes = [xy(fp) for fp in hole_fps]
    span_h3_h4 = math.dist(holes_map['H3'], holes_map['H4'])
    bow_h3_h4 = span_h3_h4 * ipc_pct / 100.0
    bow_diag = board_diag * ipc_pct / 100.0

    j18_pads = [xy(p) for p in fps['J18'].Pads()]
    j19_pads = [xy(p) for p in fps['J19'].Pads()]
    lever_h1_j18 = max(math.dist(holes_map['H1'], p) for p in j18_pads)
    lever_h2_j19 = max(math.dist(holes_map['H2'], p) for p in j19_pads)

    # 1. Height table completeness + sourcing audit
    table, missing, bad_clip, assumed_mpns = {}, [], [], set()
    for r, fp in sorted(fps.items()):
        if str(fp.GetFPID().GetLibItemName()) in mech['pad_only']:
            continue
        m = mpn.get(r)
        e = mech['parts'].get(m)
        if e is None or not e.get('source') or 'h' not in e or 'below' not in e:
            missing.append(f'{r} ({m})')
            continue
        table[r] = e
        if e.get('clip') and variant.get(r) != 'BASE':
            bad_clip.append(r)
        if '[assume]' in e['source'].lower() or 'assumed' in e['source'].lower():
            assumed_mpns.add(m)
    unused = sorted(set(mech['parts']) - set(mpn.values()))
    esq_rows = {m: e for m, e in mech['parts'].items() if e.get('esq')}
    esq_bad = [m for m, e in esq_rows.items()
               if abs(e['h'] - body_max) > 0.001 or abs(e['below'] - tail_max) > 0.001]
    ht_ok = not missing and not unused and not bad_clip and not esq_bad and len(esq_rows) == 2
    emit(
        'height table completeness',
        'GUARANTEED_COMPLIANCE' if ht_ok else 'CONFIRMED_FAILURE',
        f'{len(table)} footprints mapped; missing {missing or "none"}; unused {unused or "none"}; '
        f'clipped leads off base {bad_clip or "none"}; ESQ rows off exact inch limits '
        f'({body_max:.3f}/{tail_max:.3f} mm) {esq_bad or "none"}',
    )
    emit(
        'component height sourcing',
        'ASSUMPTION_DEPENDENT_COMPLIANCE' if assumed_mpns else 'GUARANTEED_COMPLIANCE',
        f'{len(assumed_mpns)} fitted MPN(s) retain assumed height/notes (incl. 81000000040 vertical h=6.70 mm '
        f'and RC0805 [assume] entries): {sorted(assumed_mpns) or "none"}',
    )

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
        cy_obj = fp.GetCourtyard(k.B_CrtYd if fp.IsFlipped() else k.F_CrtYd)
        yard[r] = box(cy_obj.BBox()) if cy_obj.OutlineCount() else box(fp.GetBoundingBox(False))
        tht[r] = [box(p.GetBoundingBox()) for p in fp.Pads() if p.GetAttribute() == k.PAD_ATTRIB_PTH]

    # 2. Maximum underside protrusion (checked even against IPC-6012 diagonal bow!)
    for slot in ('SLOT1', 'SLOT2'):
        h, ref = max((protrusion(r), r) for r in table if c.fitted(variant[r], slot))
        slack_flat = gap_min - (h + margin)
        slack_bow = (gap_min - bow_diag) - (h + margin)
        st_name = (
            'GUARANTEED_COMPLIANCE' if slack_bow >= -EPS
            else ('ASSUMPTION_DEPENDENT_COMPLIANCE' if slack_flat >= -EPS else 'CONFIRMED_FAILURE')
        )
        emit(
            f'maximum underside protrusion ({slot})',
            st_name,
            f'{slot}: {ref} extends {h:.3f} mm + {margin:.2f} mm margin vs gap_min {gap_min:.3f} mm '
            f'(flat slack {slack_flat:+.3f} mm; with IPC-6012 diag bow {bow_diag:.3f} mm: {slack_bow:+.3f} mm)',
        )

    # 3. Heights SLOT2 under SLOT1
    rows = []
    worst, viol, n = None, [], 0
    for r, e in table.items():
        if fps[r].IsFlipped() or not c.fitted(variant[r], 'SLOT2'):
            continue
        n += 1
        above = [(u, protrusion(u)) for u in table
                 if c.fitted(variant[u], 'SLOT1') and protrusion(u) > 0
                 and not (e.get('esq') and u == r)
                 and any(overlap(yard[r], bx) for bx in ([yard[u]] if fps[u].IsFlipped() else tht[u]))]
        who, p = max(above, key=lambda t: t[1]) if above else ('flat underside', 0.0)
        slack = gap_min - (e['h'] + p + margin)
        rows.append({'pair': 'SLOT2 under SLOT1', 'ref': r, 'mpn': mpn[r], 'h': round(e['h'], 3),
                     'above': who, 'protrusion': round(p, 3), 'slack': round(slack, 3)})
        if worst is None or slack < worst[0]:
            worst = (slack, r, e['h'], who, p)
        if slack < -EPS:
            viol.append(f'{r} {e["h"]:.3f} + {who} {p:.3f} (slack {slack:+.3f})')
    s_w, r_w, h_w, who_w, p_w = worst
    emit(
        'heights SLOT2 under SLOT1',
        'CONFIRMED_FAILURE' if viol else 'ASSUMPTION_DEPENDENT_COMPLIANCE',
        f'{n} parts; least slack {s_w:+.3f} mm at {r_w} ({h_w:.3f} + {who_w} {p_w:.3f} + {margin:.2f} vs '
        f'gap_min {gap_min:.3f} mm; zero bow/lift assumed); violations {viol or "none"}',
    )

    # Legacy 11.049 mm nominal ESQ body envelope (non-ESQ parts)
    over = [f'{x["ref"]}' for x in rows
            if not table[x['ref']].get('esq') and table[x['ref']]['h'] + x['protrusion'] + margin > c_nom + EPS]
    worst_non = min((x for x in rows if not table[x['ref']].get('esq')),
                    key=lambda x: c_nom - (table[x['ref']]['h'] + x['protrusion'] + margin))
    non_slack = c_nom - (worst_non['h'] + worst_non['protrusion'] + margin)
    emit(
        'heights within nominal ESQ body (11.049 mm)',
        'CONFIRMED_FAILURE' if over else 'ASSUMPTION_DEPENDENT_COMPLIANCE',
        f'non-ESQ h + lead + {margin:.2f} <= {c_nom:.3f} mm (0.435 in); least slack {non_slack:+.3f} mm at '
        f'{worst_non["ref"]} under {worst_non["above"]} (81000000040 h=6.70 mm assumed); over {over or "none"}',
    )

    tall = sorted((x for x in rows if x['above'] != 'flat underside'), key=lambda x: x['slack'])[:3]
    emit(
        'heights under lead ends',
        'CONFIRMED_FAILURE' if any(x['slack'] < -EPS for x in tall) else 'ASSUMPTION_DEPENDENT_COMPLIANCE',
        'least slack first (81000000040 h=6.70 mm assumed): '
        + '; '.join(f'{x["ref"]} under {x["above"]} slack {x["slack"]:+.3f}' for x in tall),
    )

    # 4. ESQ mating (exact 64-corner linear WC)
    sc = stack_64_corners(
        cfg['g_nom'], cfg['g_tol'], cfg['s_nom'], cfg['s_tol'],
        c_nom, d_nom, esq_tol, t_nom, t_tol, ins_lo, ins_hi,
        fillet_allow, fillet_target, nut_h, washer_h,
        cfg['tli_nom'], cfg['tli_tol'], axial_chamfer=axial_sens,
    )
    ins_ok = sc['margin_I_low'] >= -EPS and sc['margin_I_high'] >= -EPS
    emit(
        'ESQ mating insertion (64-corner linear WC)',
        'ASSUMPTION_DEPENDENT_COMPLIANCE' if ins_ok else 'CONFIRMED_FAILURE',
        f'[{cfg["name"]}] I_nom={sc["I_nom"]:.3f}, I_wc=[{sc["I_min_wc"]:.3f}, {sc["I_max_wc"]:.3f}] mm '
        f'vs [{ins_lo:.3f}, {ins_hi:.3f}] (low margin {sc["margin_I_low"]:+.3f}, high {sc["margin_I_high"]:+.3f}); '
        f'assumes zero lift sU=sL=0, zero bow, parallel mating',
    )
    emit(
        'ESQ fillet reserve vs 0.50 mm allowance',
        'ASSUMPTION_DEPENDENT_COMPLIANCE' if sc['fillet_res_0p50'] >= -EPS else 'CONFIRMED_FAILURE',
        f'[{cfg["name"]}] F_min_wc={sc["F_min_wc"]:.3f} mm vs {fillet_allow:.2f} mm allowance '
        f'(reserve {sc["fillet_res_0p50"]:+.3f} mm); zero lower lift & bow assumed',
    )
    emit(
        'ESQ fillet reserve vs 0.30 mm hand-solder target',
        'ASSUMPTION_DEPENDENT_COMPLIANCE' if sc['fillet_res_target'] >= -EPS else 'CONFIRMED_FAILURE',
        f'[{cfg["name"]}] F_min_wc={sc["F_min_wc"]:.3f} mm vs {fillet_target:.2f} mm target '
        f'(reserve {sc["fillet_res_target"]:+.3f} mm; target does NOT replace 0.50 mm allowance)',
        scope='sensitivity',
    )

    # Bow sensitivity (IPC-6012 0.75% over H3-H4)
    sc_bow = stack_64_corners(
        cfg['g_nom'], cfg['g_tol'], cfg['s_nom'], cfg['s_tol'],
        c_nom, d_nom, esq_tol, t_nom, t_tol, ins_lo, ins_hi,
        fillet_allow, fillet_target, nut_h, washer_h,
        cfg['tli_nom'], cfg['tli_tol'], bow_extra=bow_h3_h4, axial_chamfer=axial_sens,
    )
    bow_ok = (sc_bow['margin_I_low'] >= -EPS and sc_bow['margin_I_high'] >= -EPS
              and sc_bow['fillet_res_0p50'] >= -EPS and sc_bow['L_tip_wc'] > EPS)
    emit(
        'ESQ sensitivity: IPC-6012 0.75% H3-H4 bow',
        'ASSUMPTION_DEPENDENT_COMPLIANCE' if bow_ok else 'CONFIRMED_FAILURE',
        f'[{cfg["name"]}] bow={bow_h3_h4:.3f} mm across {span_h3_h4:.1f} mm: '
        f'I_wc=[{sc_bow["I_min_wc"]:.3f}, {sc_bow["I_max_wc"]:.3f}], '
        f'F_res(0.50)={sc_bow["fillet_res_0p50"]:+.3f}, L_tip_wc={sc_bow["L_tip_wc"]:+.3f} mm',
        scope='sensitivity',
    )

    # 5. Exact installed board gap window
    g_req_min = body_max + fillet_allow
    g_req_max = (d_nom - esq_tol) - body_max + body_min - t_max - ins_lo
    g_center = 0.5 * (g_req_min + g_req_max)
    g_hw = 0.5 * (g_req_max - g_req_min)
    emit(
        'installed board gap window (exact inches)',
        'ASSUMPTION_DEPENDENT_COMPLIANCE',
        f'simultaneous I_min>={ins_lo:.3f} & F_min>={fillet_allow:.2f} (zero lift/bow) requires '
        f'{g_req_min:.3f} < G < {g_req_max:.3f} mm (center {g_center:.4f}, half-width {g_hw:.4f} mm); '
        f'active G=[{gap_min:.3f}, {gap_max:.3f}] mm',
    )

    # 6. Keying poses & guard lead
    contacts = [xy(p) for r in STACK_CONNECTORS for p in fps[r].Pads()]
    drill = min(mm(p.GetDrillSize().x) for fp in hole_fps for p in fp.Pads())
    capture = (drill - float(stud['diameter'])) / 2.0 + float(stud['lead_in'])
    keep, pitch = float(st['contact_keepout']), float(st['pitch'])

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
                    ok_p = min(near) >= keep and blocked
                    emit(
                        f'keying rotated ({name})',
                        'ASSUMPTION_DEPENDENT_COMPLIANCE' if ok_p else 'CONFIRMED_FAILURE',
                        f'nearest tail {min(near):.2f} mm (>= {keep}); stud miss {miss:.2f} mm '
                        f'(> {capture:.2f} assumed capture; blocking still depends on guard lead & tilt)',
                    )
                else:
                    emit(
                        f'keying offset ({name})',
                        'ASSUMPTION_DEPENDENT_COMPLIANCE' if blocked else 'CONFIRMED_FAILURE',
                        f'{engaged} tails align if unblocked; stud miss {miss:.2f} mm '
                        f'(> {capture:.2f} assumed capture; blocking still depends on guard lead & tilt)',
                    )

    emit(
        'keying guard lead (tip, 64-corner linear WC)',
        'ASSUMPTION_DEPENDENT_COMPLIANCE' if sc['L_tip_wc'] > EPS else 'CONFIRMED_FAILURE',
        f'[{cfg["name"]}] S={cfg["s_nom"]:.1f}+/-{cfg["s_tol"]:.2f}: '
        f'L_nom={sc["L_nom"]:+.3f}, L_wc={sc["L_tip_wc"]:+.3f} mm '
        f'[supplemental RSS ONLY: {sc["L_rss_supplemental"]:+.3f} mm]; parallel zero-tilt assumed '
        f'(crit tilt H1->J18 {lever_h1_j18:.1f} mm: '
        f'{math.degrees(math.atan(sc["L_tip_wc"]/lever_h1_j18)) if sc["L_tip_wc"]>0 else 0.0:.3f} deg)',
    )
    emit(
        'keying guard lead (after 0.30 mm axial chamfer)',
        'ASSUMPTION_DEPENDENT_COMPLIANCE' if sc['L_after_axial_wc'] > EPS else 'CONFIRMED_FAILURE',
        f'[{cfg["name"]}] L_after_axial_wc={sc["L_after_axial_wc"]:+.3f} mm '
        f'(sensitivity treating assumed {axial_sens:.2f} mm chamfer as axial loss)',
        scope='sensitivity',
    )

    # 7. Standoff keepout & tool access
    r_keep = cfg['hex_af'] / math.sqrt(3.0) + float(st['keepout_tol'])
    for fp, h in zip(hole_fps, holes):
        near = []
        for r, f in fps.items():
            if f is fp:
                continue
            f.BuildCourtyardCaches()
            cyd = f.GetCourtyard(k.B_CrtYd if f.IsFlipped() else k.F_CrtYd)
            if r in ('J1', 'J2', 'J3', 'J4', 'J5', 'J6', 'J9', 'J10'):
                x, y = xy(f)
                bx = [(x - 18.1, y - 3.5, x - 2.54, y + 3.5)]
                distances = [point_box(h, q) for q in bx]
                for pad in f.Pads():
                    if pad.GetNumber() == '1':
                        distances.append(math.dist(h, xy(pad)) - 1.55)
                    else:
                        px, py = xy(pad)
                        distances.append(math.hypot(max(abs(h[0] - px) - 1.05, 0.0), h[1] - py) - 1.45)
                near.append((min(distances), r))
            else:
                bx = [box(cyd.BBox())] if cyd.OutlineCount() else []
                bx += [box(p.GetBoundingBox()) for p in f.Pads()]
                if bx:
                    near.append((min(point_box(h, q) for q in bx), r))
        d_min, r_min = min(near)
        is_jack = r_min in ('J1', 'J2', 'J3', 'J4', 'J5', 'J6', 'J9', 'J10')
        st_k = 'CONFIRMED_FAILURE' if d_min < r_keep - EPS else (
            'ASSUMPTION_DEPENDENT_COMPLIANCE' if is_jack else 'GUARANTEED_COMPLIANCE'
        )
        emit(
            f'standoff keepout ({fp.GetReference()})',
            st_k,
            f'{fp.GetReference()} at ({h[0]:.1f}, {h[1]:.1f}): nearest {r_min} at {d_min:.3f} mm '
            f'vs SW {cfg["hex_af"]:.1f} keepout {r_keep:.3f} mm (margin {d_min - r_keep:+.3f} mm'
            f'{"; jack body width 6.4+/-0.3+0.15 assumed" if is_jack else ""})',
        )
        if fp.GetReference() in ('H1', 'H4'):
            drv_clear = d_min - driver_r
            if args.wrench == 'nut_driver_od8p5':
                emit(
                    f'tool access OD 8.5 mm driver ({fp.GetReference()}-{r_min})',
                    'CONFIRMED_FAILURE' if drv_clear < -EPS else 'ASSUMPTION_DEPENDENT_COMPLIANCE',
                    f'OD {driver_od:.1f} mm nut-driver barrel (r={driver_r:.2f} mm) vs {d_min:.3f} mm body distance '
                    f'-> {drv_clear:+.3f} mm interference; assemble before end jacks or use thin open-end wrench',
                )
            else:
                emit(
                    f'tool access thin open-end wrench ({fp.GetReference()}-{r_min})',
                    'ASSUMPTION_DEPENDENT_COMPLIANCE',
                    f'open_end_thin selected (SW {cfg["hex_af"]:.1f}, body margin {d_min - r_keep:+.3f} mm); '
                    f'verify actual jaw OD and insulate exposed metal (OD {driver_od:.1f} mm barrel would interfere '
                    f'by {drv_clear:+.3f} mm)',
                )

    # 8. Thread engagement, exposed stud & foot pairing
    emit(
        'exposed stud & 3-board blind thread depth',
        'CONFIRMED_FAILURE' if sc['blind_Tli_clear_3bd_min'] <= EPS else 'ASSUMPTION_DEPENDENT_COMPLIANCE',
        f'[{cfg["name"]}] raw stud above PCB [{sc["stud_exp_min"]:.2f}, {sc["stud_exp_max"]:.2f}] mm; '
        f'above DIN 934 nut ({nut_h:.1f} mm) [{sc["above_nut_min"]:.2f}, {sc["above_nut_max"]:.2f}] mm '
        f'(w/ {washer_h:.1f} mm washer [{sc["above_nut_washer_min"]:.2f}, {sc["above_nut_washer_max"]:.2f}] mm); '
        f'3-board Tli={cfg["tli_nom"]:.1f}+/-{cfg["tli_tol"]:.2f} clear {sc["blind_Tli_clear_3bd_min"]:+.2f} mm '
        f'(blind cap-nut depth & usable full thread runout unverified)',
    )
    foot_stud_exp_max = (cfg['foot_tlo'] + cfg['foot_tlo_tol']) - t_min
    foot_pair_clear = (cfg['tli_nom'] - cfg['tli_tol']) - foot_stud_exp_max
    emit(
        f'foot-to-standoff pairing ({cfg["foot_mpn"]} -> {cfg["so_mpn"]})',
        'CONFIRMED_FAILURE' if foot_pair_clear <= EPS else 'ASSUMPTION_DEPENDENT_COMPLIANCE',
        f'foot Tlo max protrusion {foot_stud_exp_max:.2f} mm into standoff Tli min '
        f'{cfg["tli_nom"] - cfg["tli_tol"]:.2f} mm -> clear {foot_pair_clear:+.2f} mm '
        f'(usable full thread depth unverified)',
    )
    # Cross-pairing warning: 971100354 foot into 971120324 standoff
    cross_exp_max = (8.0 + 0.20) - t_min
    cross_clear = (6.0 - 0.10) - cross_exp_max
    emit(
        'cross-pairing advisory (971100354 foot -> 971120324 standoff)',
        'CONFIRMED_FAILURE',
        f'DO NOT MIX: 971100354 stud (Tlo=8+/-0.20, max protrusion {cross_exp_max:.2f} mm) bottoms out in '
        f'971120324 (Tli=6+/-0.10, min {6.0 - 0.10:.2f} mm) by {cross_clear:+.2f} mm',
        scope='cross_pairing_advisory',
    )

    # 9. Feet height clearance (even under IPC-6012 diagonal bow!)
    foot_min = cfg['foot_len'] - cfg['foot_tol']
    for n_b, bottom in ((1, 'SOLO'), (2, 'SLOT2')):
        p, r = max((protrusion(r), r) for r in table if c.fitted(variant[r], bottom))
        slack_f = foot_min - (p + margin)
        slack_fb = (foot_min - bow_diag) - (p + margin)
        emit(
            f'feet clearance ({n_b} board {bottom})',
            'GUARANTEED_COMPLIANCE' if slack_fb >= -EPS else (
                'ASSUMPTION_DEPENDENT_COMPLIANCE' if slack_f >= -EPS else 'CONFIRMED_FAILURE'
            ),
            f'{cfg["foot_mpn"]} foot_min={foot_min:.2f} mm vs {r} {p:.3f} + {margin:.2f} mm '
            f'(flat slack {slack_f:+.3f} mm; w/ IPC-6012 diag bow {bow_diag:.3f} mm: {slack_fb:+.3f} mm)',
        )

    # 9b. Plated jack mechanical slots (GB-007 / M07 regression guard)
    jack_slots = []
    for ref_j in ('J1', 'J2', 'J3', 'J4', 'J5', 'J6', 'J9', 'J10'):
        if ref_j not in fps:
            continue
        for pad in fps[ref_j].Pads():
            d = pad.GetDrillSize()
            if d.x > 0 and d.y > 0 and d.x != d.y and pad.GetAttribute() == k.PAD_ATTRIB_PTH:
                jack_slots.append((round(min(mm(d.x), mm(d.y)), 3), round(max(mm(d.x), mm(d.y)), 3),
                                   f'{ref_j}.{pad.GetNumber()}'))
    bad_slots = [s for s in jack_slots if abs(s[0] - 2.10) > 0.02 or abs(s[1] - 4.20) > 0.02]
    slots_ok = (len(jack_slots) == 16 and not bad_slots)
    emit(
        'jack plated slots (GB-007)',
        'GUARANTEED_COMPLIANCE' if slots_ok else 'CONFIRMED_FAILURE',
        f'{len(jack_slots)}/16 plated slots across J1-J6/J9/J10 (expected 2.10 x 4.20 mm); bad {bad_slots or "none"}',
    )

    # 10. Solder jig
    p_min = tail_min - t_max
    need = nut_h + t_max
    jig_slack = p_min - need
    emit(
        'solder jig protrusion',
        'GUARANTEED_COMPLIANCE' if jig_slack >= -EPS else 'CONFIRMED_FAILURE',
        f'shortest ESQ tail protrusion {p_min:.3f} mm vs DIN 934 nut {nut_h:.2f} + gauge PCB max {t_max:.2f} = '
        f'{need:.2f} mm (slack {jig_slack:+.3f} mm; with {washer_h:.2f} mm washer: {jig_slack - washer_h:+.3f} mm)',
    )

    # 11. Explicit INSUFFICIENT_EVIDENCE vendor / spec gaps
    evidence_gaps = [
        ('vendor gap: Samtec .535 vs .435 in title',
         'ESQ-106-13-G-D product page lists .535 in height + .290 tail (inconsistent with D=.725; '
         'print CN gives C=.435 in). Real .535 in interferes by 1.589 mm at 12 mm; quarantine lots.'),
        ('vendor gap: Samtec resin & lead-free soldering',
         'Print CN says LCP UL94 V-0; catalog F-226 rev 16JUN26 says Black Glass Filled Polyester, '
         '"Lead-Free Solderable: No, Lead Wave only". Written hand-solder/rework limits missing.'),
        ('vendor gap: Samtec first-touch contact depth',
         'Internal contact-beam entry depth where electrical first touch occurs and tail-tip chamfer '
         'are unpublished; required to bound live/offset contact timing.'),
        ('vendor gap: Samtec ESQ-into-ESQ mating',
         'Catalog mates list names header families; confirm G tail finish, wipe, force, and cycle life.'),
        ('vendor gap: Samtec C/D statistical correlation',
         'Sheet 3 shows independent press operations; worst-case independent bounds used (no RSS guarantee).'),
        ('vendor gap: Würth 971xxxxx4 drawing currency & thread depth',
         'Drawing Rev 1.0 (2014-10-01); usable full thread depth, thread runout, and stud-tip chamfer '
         'datum are not separately dimensioned.'),
        ('vendor gap: Sinelink 850002-05 incomplete tolerancing',
         'Rev A0 blank date/general tol; dim 8 untoleranced; vertical housing height not printed '
         '(6.70 mm assumes square 6.4+/-0.3 mm).'),
        ('vendor gap: PCB fabricator PTH/NPTH/flatness confirmation',
         'Request T3 0.97-1.07 and T2 0.95-1.05 mm. Standard 0.94-1.15 and 0.92-1.13 require explicit disposition. 3.20 mm NPTH '
         'and delivered bow/twist below IPC-6012 0.75% require fab confirmation.'),
    ]
    for rule, detail in evidence_gaps:
        emit(rule, 'INSUFFICIENT_EVIDENCE', detail, scope='evidence_gap')

    # 12. Explicit PHYSICAL_QUALIFICATION_REQUIRED gates (incl. V-07 owner disposition)
    gates = mech.get('verification_gates', {})
    v07_status = gates.get('V-07', {}).get('status', 'CLOSED — OWNER-CONFIRMED COMPATIBILITY')
    emit(
        'gate V-07 retained physical build checks',
        'PHYSICAL_QUALIFICATION_REQUIRED',
        f'Compatibility status: {v07_status} (Kamen confirmed Sinelink 81000000040 / 850002-05 & H88222-1.5; '
        f'NO independent physical measurements claimed). Retain: incoming inspection, jack mounting & '
        f'straight-edge tacking, soldering, tab isolation / dummy continuity, assembled-board fit.',
        scope='physical_gate',
    )
    emit(
        'gate V-08 ESQ coupon & solder qualification',
        'PHYSICAL_QUALIFICATION_REQUIRED',
        'Spare ESQ strips required (missing in current purchasing BOM): test selected finished bores at both limits vs actual posts, 0.898026 mm reference '
        'diag & 2 deg sway, lot check against .535 in, hand-solder/wicking/fillet<=0.40 mm, Y1/F1 separate.',
        scope='physical_gate',
    )
    emit(
        'gate V-09 J11 / ESP32-S3-Zero harness contract',
        'PHYSICAL_QUALIFICATION_REQUIRED',
        'Confirm Waveshare ESP32-S3-Zero GPIO map, 14-pin J11 + TP10 (GPIO14 RUN_OK), protected power branch, J11.2 keyed/unwired blank, and removable harness.',
        scope='physical_gate',
    )
    emit(
        'gate V-10 standoff, installed gap & dry-mate',
        'PHYSICAL_QUALIFICATION_REQUIRED',
        f'Measure installed gap G in ({g_req_min:.3f}, {g_req_max:.3f}) mm at both ends of J18 and J19 under '
        f'final torque, PCB flatness/bow, seating lifts sU/sL, dry-mate tilt/offset/reverse, exposed stud/cap-nut '
        f'clearance, and tool access; sorting requires documented real measurement uncertainty and cannot alone close V-10.',
        scope='physical_gate',
    )
    emit(
        'gate USB-01 two-way physical exclusion',
        'PHYSICAL_QUALIFICATION_REQUIRED',
        'Verify unpowered: all controller power, ground, and signal contacts disconnect before USB can mate, '
        'and an inserted USB plug blocks docking before first contact.',
        scope='physical_gate',
    )

    # Side-by-side comparison table across all 3 hardware modes
    comparison = {}
    for mode_name in ('baseline', 'trial_stock', 'trial_sorted'):
        mc = resolve_config(st, mode_name, meas_u, guardbanded, resolution=meas_res)
        ms = stack_64_corners(
            mc['g_nom'], mc['g_tol'], mc['s_nom'], mc['s_tol'],
            c_nom, d_nom, esq_tol, t_nom, t_tol, ins_lo, ins_hi,
            fillet_allow, fillet_target, nut_h, washer_h,
            mc['tli_nom'], mc['tli_tol'], axial_chamfer=axial_sens,
        )
        comparison[mc['name']] = {
            'G_mm': [round(mc['g_nom'] - mc['g_tol'], 4), round(mc['g_nom'] + mc['g_tol'], 4)],
            'accept_band_mm': mc['accept_band_mm'],
            'S_mm': [round(mc['s_nom'] - mc['s_tol'], 3), round(mc['s_nom'] + mc['s_tol'], 3)],
            'I_wc_mm': [round(ms['I_min_wc'], 3), round(ms['I_max_wc'], 3)],
            'margin_I_low_mm': round(ms['margin_I_low'], 3),
            'margin_I_high_mm': round(ms['margin_I_high'], 3),
            'F_min_wc_mm': round(ms['F_min_wc'], 3),
            'fillet_res_0p50_mm': round(ms['fillet_res_0p50'], 3),
            'L_tip_wc_mm': round(ms['L_tip_wc'], 3),
            'L_after_axial_wc_mm': round(ms['L_after_axial_wc'], 3),
            'L_rss_supplemental_mm': round(ms['L_rss_supplemental'], 3),
            'above_nut_mm': [round(ms['above_nut_min'], 2), round(ms['above_nut_max'], 2)],
            'blind_Tli_clear_3bd_min_mm': round(ms['blind_Tli_clear_3bd_min'], 2),
            'hex_clear_J9_J10_mm': round(4.0 - (mc['hex_af'] / math.sqrt(3.0) + float(st['keepout_tol'])), 3),
        }

    # Counts
    counts_all = {s: sum(1 for r in results if r['status'] == s) for s in VALID_STATES}
    active_fails = [r for r in results if r['scope'] == 'active_config' and r['status'] == 'CONFIRMED_FAILURE']
    open_holds = [r for r in results if r['status'] in ('INSUFFICIENT_EVIDENCE', 'PHYSICAL_QUALIFICATION_REQUIRED')]

    if active_fails:
        exit_code = 1
        overall = 'FAIL_CONFIRMED_ACTIVE_CONFIG'
    elif open_holds:
        exit_code = 2
        overall = 'HOLD_OPEN_EVIDENCE_AND_PHYSICAL_GATES'
    else:
        exit_code = 0
        overall = 'PASS_UNQUALIFIED'

    heights = [round(n * t_nom + (n - 1) * cfg['g_nom'], 2) for n in (1, 2, 3)]
    payload = {
        'tool': 'hardware-a0.8/tools/check_mech_a08.py',
        'board': pcb.name,
        'mechanics_file': mech_path.name,
        'config': cfg,
        'measurement': {'U_mm': meas_u, 'resolution_mm': meas_res, 'guardbanded': guardbanded},
        'wrench': args.wrench,
        'overall_verdict': overall,
        'exit_code': exit_code,
        'limits_mm': {
            'gap_min': round(gap_min, 4),
            'gap_max': round(gap_max, 4),
            'installed_gap_window_zero_lift': [round(g_req_min, 3), round(g_req_max, 3)],
            'installed_gap_center': round(g_center, 4),
            'installed_gap_half_width': round(g_hw, 4),
            'pcb_min': round(t_min, 3),
            'pcb_max': round(t_max, 3),
            'esq_body_inch_mm': [round(body_min, 3), round(body_max, 3)],
            'esq_tail_ref_inch_mm': [round(tail_min, 3), round(tail_max, 3)],
            'esq_insertion_inch_mm': [round(ins_lo, 3), round(ins_hi, 3)],
            'stud_capture_assumed_radial': round(capture, 3),
            'hole_keepout': round(r_keep, 3),
            'driver_barrel_r': round(driver_r, 3),
            'ipc6012_bow_H3_H4': round(bow_h3_h4, 3),
            'ipc6012_bow_diag': round(bow_diag, 3),
            'lever_H1_J18_far': round(lever_h1_j18, 3),
            'lever_H2_J19_far': round(lever_h2_j19, 3),
        },
        'stack_heights_mm': heights,
        'verification_gates': gates,
        'summary_by_state': counts_all,
        'active_config_failures': len(active_fails),
        'comparison_baseline_vs_trial': comparison,
        'results': results,
        'poses': poses,
        'heights': rows,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=1, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')

    print(f'mech [{cfg["name"]} | wrench={args.wrench}] -> {overall} (exit {exit_code})')
    if cfg['sorted']:
        print(
            f'  Sorted accept band (inward-rounded to {meas_res} mm): {cfg["accept_band_mm"]} mm '
            f'(U={cfg["meas_U"]} mm, guardbanded={cfg["guardbanded"]}; sorting alone cannot close V-10)'
        )
    print('  States:', ' | '.join(f'{s}={counts_all[s]}' for s in VALID_STATES))
    print(f'  Active-config CONFIRMED_FAILURE: {len(active_fails)} | Open holds: {len(open_holds)}')
    for r in active_fails:
        print(f'  FAIL [active] {r["rule"]} | {r["detail"]}')
    for r in results:
        if r['scope'] in ('sensitivity', 'cross_pairing_advisory') and r['status'] == 'CONFIRMED_FAILURE':
            print(f'  FAIL [{r["scope"]}] {r["rule"]} | {r["detail"]}')
    print(f'  Gate V-07: {v07_status} (retained physical checks still active)')
    print('  Exit legend: 0=full pass; 1=active CONFIRMED_FAILURE; 2=no active failure, held by open gates/evidence')
    return exit_code


if __name__ == '__main__':
    try:
        sys.exit(main())
    except ValueError as exc:
        sys.exit(f'mechanical input error: {exc}')
