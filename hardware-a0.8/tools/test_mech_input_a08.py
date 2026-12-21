#!/usr/bin/env python3
"""Portable input-validation & boundary test suite for check_mech_a08.py (P3-05).

Run with KiCad's Python inside a disposable hardware-a0.8/tools directory:
    "C:/Program Files/KiCad/10.0/bin/python.exe" test_mech_input_a08.py [--project-dir PATH]

Covers:
  - Negative, NaN, infinite, and malformed measurement uncertainty U in both
    guardbanded and unguarded modes (and across all config modes).
  - Empty / collapsed guardbanded and inward-rounded acceptance bands.
  - Strict inward rounding of printed acceptance bounds across resolutions.
  - Preservation of existing physical tolerances, gate states, and valid outputs.
  - Guaranteed removal of stale positive JSON outputs after any failed invocation.
"""
import argparse
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

TOOL_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOL_DIR))
import check_mech_a08 as mech_mod  # noqa: E402


def _assert(cond, msg):
    if not cond:
        raise AssertionError(msg)


def _assert_raises_value_error(fn, label):
    try:
        res = fn()
    except ValueError:
        return
    raise AssertionError(f'{label}: expected ValueError, got {res!r}')


def run_unit_tests(stack_cfg):
    checks = []

    def record(name, fn):
        fn()
        checks.append((name, 'PASS'))

    # 1. Valid guardbanded boundary & normal values (default 0.0001 mm resolution)
    def t_valid_guardbanded():
        c0 = mech_mod.resolve_config(stack_cfg, 'trial_sorted', 0.0, True)
        _assert(c0['accept_band_mm'] == [11.97, 12.03], f'U=0 band {c0["accept_band_mm"]}')
        _assert(c0['g_tol'] == 0.03 and c0['meas_U'] == 0.0, f'U=0 cfg {c0}')

        c_neg0 = mech_mod.resolve_config(stack_cfg, 'trial_sorted', -0.0, True)
        _assert(c_neg0['accept_band_mm'] == [11.97, 12.03], f'U=-0.0 band {c_neg0["accept_band_mm"]}')
        _assert(math.copysign(1.0, c_neg0['meas_U']) == 1.0, 'normalized -0.0 must be +0.0')

        c1 = mech_mod.resolve_config(stack_cfg, 'trial_sorted', 0.01, True)
        _assert(c1['accept_band_mm'] == [11.98, 12.02], f'U=0.01 band {c1["accept_band_mm"]}')
        _assert(c1['g_tol'] == 0.03, f'U=0.01 g_tol {c1["g_tol"]}')

        c2 = mech_mod.resolve_config(stack_cfg, 'trial_sorted', 0.02, True)
        _assert(c2['accept_band_mm'] == [11.99, 12.01], f'U=0.02 band {c2["accept_band_mm"]}')

        c_edge = mech_mod.resolve_config(stack_cfg, 'trial_sorted', 0.0299, True)
        _assert(c_edge['accept_band_mm'] == [11.9999, 12.0001], f'U=0.0299 band {c_edge["accept_band_mm"]}')

    record('unit_valid_guardbanded_boundaries', t_valid_guardbanded)

    # 2. Strict inward rounding (must never expand beyond exact guardbanded limits)
    def t_inward_rounding():
        # Exact for U=0.01234: [11.98234, 12.01766]. Nearest-even would widen to [11.9823, 12.0177].
        b4 = mech_mod.compute_accept_band(12.0, 0.03, 0.01234, True, resolution=0.0001)
        _assert(b4 == [11.9824, 12.0176], f'res=0.0001 inward band {b4}')
        _assert(b4[0] >= 11.98234 and b4[1] <= 12.01766, f'expanded outward: {b4}')

        # Tiny U=1e-9 must round inward to [11.9701, 12.0299], not outward to [11.97, 12.03].
        btiny = mech_mod.compute_accept_band(12.0, 0.03, 1e-9, True, resolution=0.0001)
        _assert(btiny == [11.9701, 12.0299], f'U=1e-9 inward band {btiny}')

        # 1 um micrometer resolution (0.001 mm)
        b3 = mech_mod.compute_accept_band(12.0, 0.03, 0.01234, True, resolution=0.001)
        _assert(b3 == [11.983, 12.017], f'res=0.001 inward band {b3}')

        # 0.01 mm caliper resolution on U=0.015 -> exact [11.985, 12.015] -> [11.99, 12.01]
        b2 = mech_mod.compute_accept_band(12.0, 0.03, 0.015, True, resolution=0.01)
        _assert(b2 == [11.99, 12.01], f'res=0.01 inward band {b2}')

        # Non-power-of-10 step (0.005 mm)
        b5 = mech_mod.compute_accept_band(12.0, 0.03, 0.01234, True, resolution=0.005)
        _assert(b5 == [11.985, 12.015], f'res=0.005 inward band {b5}')

        # Unguarded mode also rounds inward when step does not divide bounds
        bu = mech_mod.compute_accept_band(12.0, 0.03, 0.02, False, resolution=0.02)
        _assert(bu == [11.98, 12.02], f'unguarded res=0.02 inward band {bu}')

    record('unit_inward_rounding', t_inward_rounding)

    # 3. Valid unguarded mode (adds U to effective tolerance, keeps printed band within +/-target_tol)
    def t_valid_unguarded():
        for u_val in (0.0, 0.01, 0.02, 0.05):
            cfg = mech_mod.resolve_config(stack_cfg, 'trial_sorted', u_val, False)
            _assert(cfg['accept_band_mm'] == [11.97, 12.03], f'unguarded U={u_val} band {cfg["accept_band_mm"]}')
            _assert(abs(cfg['g_tol'] - (0.03 + u_val)) < 1e-12, f'unguarded U={u_val} g_tol {cfg["g_tol"]}')
            _assert(cfg['guardbanded'] is False, 'guardbanded should be False')

    record('unit_valid_unguarded', t_valid_unguarded)

    # 4. Reject negative, NaN, infinite, and malformed U in BOTH guardbanded & unguarded modes
    def t_reject_bad_u():
        bad_vals = [
            -0.05, -0.001, -1e-9, -1e-15,
            float('nan'), float('inf'), float('-inf'),
            'nan', 'NaN', '-nan', 'inf', '+inf', '-inf', 'Infinity', '-Infinity',
            '', '   ', 'abc', '0.01mm', None, True, False,
        ]
        for bad in bad_vals:
            _assert_raises_value_error(lambda v=bad: mech_mod.parse_meas_u(v), f'parse_meas_u({bad!r})')
            for mode in ('baseline', 'trial_stock', 'trial_sorted'):
                for gb in (True, False):
                    _assert_raises_value_error(
                        lambda m=mode, v=bad, g=gb: mech_mod.resolve_config(stack_cfg, m, v, g),
                        f'resolve_config({mode}, {bad!r}, gb={gb})',
                    )

    record('unit_reject_bad_u_all_modes', t_reject_bad_u)

    # 5. Reject empty / collapsed bands (U >= target_tol or inward rounding collapses lo >= hi)
    def t_reject_empty_band():
        for u_val, res, gb in [
            (0.03, 0.0001, True),       # exact target_tol boundary
            (0.030001, 0.0001, True),   # just above target_tol
            (0.05, 0.0001, True),       # well above target_tol
            (0.02995, 0.0001, True),    # collapses to [12.0, 12.0] at 0.0001 mm
            (0.02999, 0.0001, True),    # collapses to [12.0, 12.0] at 0.0001 mm
            (0.0295, 0.001, True),      # collapses to [12.0, 12.0] at 0.001 mm
            (0.025, 0.01, True),        # collapses to [12.0, 12.0] at 0.01 mm
            (0.01, 0.05, False),        # resolution coarser than unguarded half-width
        ]:
            _assert_raises_value_error(
                lambda u=u_val, r=res, g=gb: mech_mod.resolve_config(
                    stack_cfg, 'trial_sorted', u, g, resolution=r
                ),
                f'empty band U={u_val} res={res} gb={gb}',
            )

    record('unit_reject_empty_bands', t_reject_empty_band)

    # 6. Reject malformed or non-positive resolution
    def t_reject_bad_resolution():
        for bad in (0.0, -0.0001, -1.0, float('nan'), float('inf'), float('-inf'), '', 'abc', None, True):
            _assert_raises_value_error(
                lambda v=bad: mech_mod.parse_meas_resolution(v),
                f'parse_meas_resolution({bad!r})',
            )
            _assert_raises_value_error(
                lambda v=bad: mech_mod.resolve_config(stack_cfg, 'trial_sorted', 0.01, True, resolution=v),
                f'resolve_config bad resolution={bad!r}',
            )

    record('unit_reject_bad_resolution', t_reject_bad_resolution)

    return checks


def _run_cli(mech_script, project_dir, out_path, extra_args):
    cmd = [
        sys.executable,
        str(mech_script),
        '--project-dir', str(project_dir),
        '--out', str(out_path),
        *extra_args,
    ]
    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def run_cli_tests(mech_script, project_dir):
    checks = []

    with tempfile.TemporaryDirectory(prefix='mech_p3_05_') as tmp_str:
        tmp = Path(tmp_str)

        # 1. Baseline regression: physical tolerances, counts, verdict, exit=1
        out_base = tmp / 'baseline.json'
        p = _run_cli(mech_script, project_dir, out_base, ['--config', 'baseline', '--wrench', 'nut_driver_od8p5'])
        _assert(p.returncode == 1, f'baseline exit={p.returncode}, stderr={p.stderr}')
        _assert(out_base.exists(), 'baseline JSON missing')
        d_base = json.loads(out_base.read_text(encoding='utf-8'))
        _assert(d_base['overall_verdict'] == 'FAIL_CONFIRMED_ACTIVE_CONFIG', d_base['overall_verdict'])
        _assert(d_base['active_config_failures'] == 5, d_base['active_config_failures'])
        _assert(d_base['summary_by_state'] == {
            'GUARANTEED_COMPLIANCE': 9,
            'ASSUMPTION_DEPENDENT_COMPLIANCE': 27,
            'INSUFFICIENT_EVIDENCE': 8,
            'PHYSICAL_QUALIFICATION_REQUIRED': 5,
            'CONFIRMED_FAILURE': 8,
        }, f'baseline summary mismatch: {d_base["summary_by_state"]}')
        _assert(
            d_base['comparison_baseline_vs_trial']['trial_971120354_sorted']['accept_band_mm'] == [11.98, 12.02],
            d_base['comparison_baseline_vs_trial']['trial_971120354_sorted'],
        )
        checks.append(('cli_baseline_regression', 'PASS'))

        # 2. Valid trial_sorted default U=0.01: exit=2 (HOLD), V-10 stays open
        out_sorted = tmp / 'sorted_default.json'
        p = _run_cli(mech_script, project_dir, out_sorted, ['--config', 'trial_sorted', '--wrench', 'open_end_thin'])
        _assert(p.returncode == 2, f'trial_sorted exit={p.returncode}, stderr={p.stderr}')
        _assert(out_sorted.exists(), 'trial_sorted JSON missing')
        d_sort = json.loads(out_sorted.read_text(encoding='utf-8'))
        _assert(d_sort['overall_verdict'] == 'HOLD_OPEN_EVIDENCE_AND_PHYSICAL_GATES', d_sort['overall_verdict'])
        _assert(d_sort['active_config_failures'] == 0, d_sort['active_config_failures'])
        _assert(d_sort['config']['accept_band_mm'] == [11.98, 12.02], d_sort['config'])
        _assert(d_sort['config']['g_tol'] == 0.03, d_sort['config'])
        v10_rows = [r for r in d_sort['results'] if r['rule'].startswith('gate V-10')]
        _assert(len(v10_rows) == 1 and v10_rows[0]['status'] == 'PHYSICAL_QUALIFICATION_REQUIRED', v10_rows)
        checks.append(('cli_trial_sorted_default_hold', 'PASS'))

        # 3. Valid trial_sorted U=0.0 boundary
        out_u0 = tmp / 'sorted_u0.json'
        p = _run_cli(
            mech_script, project_dir, out_u0,
            ['--config', 'trial_sorted', '--wrench', 'open_end_thin', '--meas-U', '0.0'],
        )
        _assert(p.returncode == 2, f'U=0 exit={p.returncode}, stderr={p.stderr}')
        d_u0 = json.loads(out_u0.read_text(encoding='utf-8'))
        _assert(d_u0['config']['accept_band_mm'] == [11.97, 12.03], d_u0['config'])
        _assert(d_u0['config']['g_tol'] == 0.03, d_u0['config'])
        checks.append(('cli_trial_sorted_u0_boundary', 'PASS'))

        # 4. Valid trial_sorted inward rounding (default 0.0001 mm & explicit 0.001 mm)
        out_inward = tmp / 'sorted_inward.json'
        p = _run_cli(
            mech_script, project_dir, out_inward,
            ['--config', 'trial_sorted', '--wrench', 'open_end_thin', '--meas-U', '0.01234'],
        )
        _assert(p.returncode == 2, f'inward exit={p.returncode}, stderr={p.stderr}')
        d_inw = json.loads(out_inward.read_text(encoding='utf-8'))
        _assert(d_inw['config']['accept_band_mm'] == [11.9824, 12.0176], d_inw['config'])

        p = _run_cli(
            mech_script, project_dir, out_inward,
            ['--config', 'trial_sorted', '--wrench', 'open_end_thin', '--meas-U', '0.01234', '--meas-res', '0.001'],
        )
        _assert(p.returncode == 2, f'inward res=0.001 exit={p.returncode}, stderr={p.stderr}')
        d_inw3 = json.loads(out_inward.read_text(encoding='utf-8'))
        _assert(d_inw3['config']['accept_band_mm'] == [11.983, 12.017], d_inw3['config'])
        checks.append(('cli_trial_sorted_inward_rounding', 'PASS'))

        # 5. Valid unguarded mode U=0.02 -> g_tol=0.05, accept_band=[11.97, 12.03], exit=2
        out_nogb = tmp / 'sorted_nogb.json'
        p = _run_cli(
            mech_script, project_dir, out_nogb,
            ['--config', 'trial_sorted', '--wrench', 'open_end_thin', '--no-guardband', '--meas-U', '0.02'],
        )
        _assert(p.returncode == 2, f'nogb U=0.02 exit={p.returncode}, stderr={p.stderr}')
        d_nogb = json.loads(out_nogb.read_text(encoding='utf-8'))
        _assert(d_nogb['config']['accept_band_mm'] == [11.97, 12.03], d_nogb['config'])
        _assert(abs(d_nogb['config']['g_tol'] - 0.05) < 1e-12, d_nogb['config'])
        checks.append(('cli_trial_sorted_unguarded_valid', 'PASS'))

        # 6. Negative CLI cases: reject with exit=1 AND delete pre-existing positive JSON
        valid_seed_text = out_sorted.read_text(encoding='utf-8')
        stale_path = tmp / 'stale_guard.json'
        neg_cases = [
            ('neg_u_minus_0p05_guardbanded', ['--config', 'trial_sorted', '--meas-U', '-0.05']),
            ('neg_u_minus_0p05_unguarded', ['--config', 'trial_sorted', '--no-guardband', '--meas-U', '-0.05']),
            ('neg_u_minus_0p05_baseline', ['--config', 'baseline', '--meas-U', '-0.05']),
            ('neg_u_sci_negative', ['--config', 'trial_sorted', '--meas-U', '-1e-6']),
            ('negative_underflow', ['--meas-U', '-1e-500']),
            ('missing_u', ['--meas-U']),
            ('missing_resolution', ['--meas-res']),
            ('neg_u_nan_guardbanded', ['--config', 'trial_sorted', '--meas-U', 'nan']),
            ('neg_u_nan_unguarded', ['--config', 'trial_sorted', '--no-guardband', '--meas-U', 'NaN']),
            ('neg_u_pos_inf_guardbanded', ['--config', 'trial_sorted', '--meas-U', 'inf']),
            ('neg_u_pos_inf_unguarded', ['--config', 'trial_sorted', '--no-guardband', '--meas-U', 'inf']),
            ('neg_u_neg_inf_space', ['--config', 'trial_sorted', '--meas-U', '-inf']),
            ('neg_u_neg_inf_eq_unguarded', ['--config', 'trial_sorted', '--no-guardband', '--meas-U=-inf']),
            ('neg_u_malformed_alpha', ['--config', 'trial_sorted', '--meas-U', 'abc']),
            ('neg_u_empty_band_0p03', ['--config', 'trial_sorted', '--meas-U', '0.03']),
            ('neg_u_empty_band_0p05', ['--config', 'trial_sorted', '--meas-U', '0.05']),
            ('neg_u_collapsed_inward_0p02995', ['--config', 'trial_sorted', '--meas-U', '0.02995']),
            ('neg_u_collapsed_caliper_0p01', ['--config', 'trial_sorted', '--meas-U', '0.025', '--meas-res', '0.01']),
            ('neg_res_zero', ['--config', 'trial_sorted', '--meas-res', '0']),
            ('neg_res_negative', ['--config', 'trial_sorted', '--meas-res', '-0.001']),
            ('neg_res_nan', ['--config', 'trial_sorted', '--meas-res', 'nan']),
        ]
        for name, extra in neg_cases:
            stale_path.write_text(valid_seed_text, encoding='utf-8')
            _assert(stale_path.exists(), f'{name}: failed to seed stale JSON')
            p = _run_cli(mech_script, project_dir, stale_path, extra)
            _assert(
                p.returncode == 1,
                f'{name}: expected exit 1, got {p.returncode}; stdout={p.stdout!r}; stderr={p.stderr!r}',
            )
            _assert(
                not stale_path.exists(),
                f'{name}: stale positive JSON survived failed invocation at {stale_path}',
            )
            _assert(
                bool(p.stderr.strip()),
                f'{name}: expected diagnostic error message on stderr',
            )
            checks.append((f'cli_{name}', 'PASS'))

    return checks


def main(argv=None):
    ap = argparse.ArgumentParser(description='P3-05 input-guard & boundary tests for check_mech_a08.py')
    ap.add_argument('--project-dir', type=Path, default=TOOL_DIR.parent)
    args = ap.parse_args(argv)

    project_dir = args.project_dir.resolve()
    mech_script = TOOL_DIR / 'check_mech_a08.py'
    mech_json = project_dir / 'mechanics-a08.json'
    _assert(mech_script.is_file(), f'Missing check_mech_a08.py at {mech_script}')
    _assert(mech_json.is_file(), f'Missing mechanics-a08.json at {mech_json}')

    stack_cfg = json.loads(mech_json.read_text(encoding='utf-8'))['stack']
    unit_results = run_unit_tests(stack_cfg)
    cli_results = run_cli_tests(mech_script, project_dir)
    all_results = unit_results + cli_results

    for name, state in all_results:
        print(f'  [{state}] {name}')
    print(f'test_mech_input_a08: {len(all_results)}/{len(all_results)} checks passed')
    return 0


if __name__ == '__main__':
    sys.exit(main())
