#!/usr/bin/env python3
"""Input and fault tests for check_mech_a08.py.

Run with KiCad's Python:
    "C:/Program Files/KiCad/10.0/bin/python.exe" test_mech_input_a08.py [--project-dir PATH]

Covers:
  - the acceptance window for the gap reading: guard band, inward rounding, empty windows
  - negative, NaN, infinite and malformed uncertainty or resolution
  - the expected RC3 result: no active failure, held open by evidence and physical gates (exit 2)
  - mechanical faults on disposable copies: each must fail with exit 1 at the named rule
  - an old report never survives a failed run
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TOOL_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOL_DIR))
import check_mech_a08 as mech_mod  # noqa: E402

RC3_COUNTS = {'GUARANTEED_COMPLIANCE': 10, 'ASSUMPTION_DEPENDENT_COMPLIANCE': 33, 'INSUFFICIENT_EVIDENCE': 7,
              'PHYSICAL_QUALIFICATION_REQUIRED': 7, 'CONFIRMED_FAILURE': 1}
WINDOW = (11.4066, 12.3936)       # tails .394 in, body .335 in, board 1.6 mm, Samtec range 0.145 to 0.250 in, one socket up to 0.3 mm high


def _assert(cond, msg):
    if not cond:
        raise AssertionError(msg)


def _rejects(fn, label):
    try:
        res = fn()
    except ValueError:
        return
    raise AssertionError(f'{label}: expected ValueError, got {res!r}')


def run_unit_tests(st):
    checks = []

    def window():
        cfg = mech_mod.resolve_config(st, 'rc3', 0.0, True)
        _assert(cfg['window'] == WINDOW, cfg['window'])
        # the same limits by hand: tail + body - board - gap must stay inside the insertion range at every corner
        q, t = st['ssq'], (st['pcb_t'], st['pcb_tol'])
        by_hand = (q['tail_long'] + q['tail_tol'] + q['body'] + q['body_tol'] - (t[0] - t[1]) - q['insertion'][1] + .3,
                   q['tail_long'] - q['tail_tol'] + q['body'] - q['body_tol'] - (t[0] + t[1]) - q['insertion'][0] - .3)
        _assert(max(abs(a - b) for a, b in zip(by_hand, WINDOW)) < 1e-6, by_hand)
    checks.append(('window from the prints', window))

    def lift():
        # the window must follow the lift, and at both of its ends the pins must still be in range with either socket high
        for value, want in ((0.0, (11.1066, 12.6936)), (0.3, WINDOW), (0.5, (11.6066, 12.1936))):
            cfg = mech_mod.resolve_config(dict(st, socket_lift_max=value), 'rc3', 0.0, True)
            _assert(max(abs(a - b) for a, b in zip(cfg['window'], want)) < 1e-6, (value, cfg['window']))
            q = st['ssq']
            for gap in cfg['window']:
                for up, down in ((value, 0.0), (0.0, value)):
                    c = mech_mod.corners((gap, 0.0), (q['tail_long'], q['tail_tol']), (q['body'], q['body_tol']),
                                         (st['pcb_t'], st['pcb_tol']), (8.0, 0.2), lift_upper=up, lift_lower=down)
                    _assert(c['ins'][0] >= q['insertion'][0] - 1e-6 and c['ins'][2] <= q['insertion'][1] + 1e-6, (value, gap, c))
                    _assert(c['space'][0] >= st['fillet_max'] - 1e-6, (value, gap, c))
        old = mech_mod.corners((12.64, 0.0), (st['ssq']['tail_long'], st['ssq']['tail_tol']), (st['ssq']['body'], st['ssq']['body_tol']),
                               (st['pcb_t'], st['pcb_tol']), (8.0, 0.2), lift_upper=st['socket_lift_max'])
        _assert(old['ins'][0] < st['ssq']['insertion'][0], 'the RC3 limit 12.64 mm was good after all')
        for bad in (-0.1, float('nan'), None, 0.8):
            _rejects(lambda: mech_mod.resolve_config(dict(st, socket_lift_max=bad), 'rc3', 0.0, True), f'lift {bad!r}')
    checks.append(('window follows the socket lift', lift))

    def rounding():
        for (lo, hi, u, gb, res), want in (
            ((11.1066, 12.6936, 0.0, True, 0.01), [11.11, 12.69]),
            ((11.1066, 12.6936, 0.05, True, 0.01), [11.16, 12.64]),
            ((11.1066, 12.6936, 0.05, False, 0.01), [11.11, 12.69]),
            ((11.1066, 12.6936, -0.0, True, 0.1), [11.2, 12.6]),
            ((11.1066, 12.6936, 0.01234, True, 0.001), [11.119, 12.681]),
            ((11.0, 12.0, 0.01234, True, 0.005), [11.015, 11.985]),
            ((11.0, 12.0, 1e-9, True, 0.0001), [11.0001, 11.9999]),
            ((11.0, 12.0, 0.0, True, 0.25), [11.0, 12.0]),
        ):
            got = mech_mod.accept_window(lo, hi, u, gb, res)
            _assert(got == want, f'{(lo, hi, u, gb, res)}: {got}, expected {want}')
            _assert(got[0] >= lo + (u if gb else 0) - 1e-12 and got[1] <= hi - (u if gb else 0) + 1e-12, 'rounded outward')
        _assert(math.copysign(1.0, mech_mod.parse_meas_u(-0.0)) == 1.0, 'normalized -0.0 must be +0.0')
    checks.append(('inward rounding', rounding))

    def bad_u():
        for bad in (-0.05, -1e-15, float('nan'), float('inf'), float('-inf'), 'nan', '-nan', 'inf', '-inf', 'Infinity',
                    '', '   ', 'abc', '0.01mm', None, True, False):
            _rejects(lambda: mech_mod.parse_meas_u(bad), f'U {bad!r}')
            for mode in ('rc3', 'stud6'):
                for gb in (True, False):
                    _rejects(lambda: mech_mod.resolve_config(st, mode, bad, gb), f'{mode} U {bad!r} guard {gb}')
    checks.append(('bad uncertainty rejected in every mode', bad_u))

    def bad_resolution():
        for bad in (0.0, -0.0001, -1.0, float('nan'), float('inf'), '', 'abc', None, True):
            _rejects(lambda: mech_mod.parse_meas_resolution(bad), f'resolution {bad!r}')
            _rejects(lambda: mech_mod.resolve_config(st, 'rc3', 0.01, True, resolution=bad), f'config resolution {bad!r}')
    checks.append(('bad resolution rejected', bad_resolution))

    def empty():
        for lo, hi, u, gb, res in ((11.1066, 12.6936, 0.7935, True, 0.01), (11.1066, 12.6936, 0.79, True, 0.01), (11.1066, 12.6936, 5.0, True, 0.01),
                                   (11.1066, 12.6936, 0.0, False, 2.0), (12.0, 12.0, 0.0, True, 0.01), (12.5, 12.0, 0.0, True, 0.01)):
            _rejects(lambda: mech_mod.accept_window(lo, hi, u, gb, res), f'empty {(lo, hi, u, gb, res)}')
        _rejects(lambda: mech_mod.accept_window(11.0, 12.0, 0.0, 1), 'guardbanded must be bool')
        _rejects(lambda: mech_mod.resolve_config(st, 'baseline', 0.0, True), 'RC2 mode name')
    checks.append(('empty windows rejected', empty))

    def threads():
        fallback, other = st['fallback_standoff'], st['wrong_foot']
        t_min = st['pcb_t'] - st['pcb_tol']
        _assert(st['foot']['tli'] == 6 and fallback['tli'] == 7, 'part-specific internal lengths')
        for length, state, expected in ((7, 'clearance', .04), (6.96, 'zero', 0), (6, 'interference', -.96)):
            pair = mech_mod.excluded_pair(dict(fallback, tli=length), other, t_min)
            _assert(pair['geometry'] == state and pair['drawing_reserve_mm'] == expected, pair)
            _assert(pair['permitted'] is False, 'positive clearance must not authorize the pair')
        _rejects(lambda: mech_mod.excluded_pair(dict(fallback, tli=float('nan')), other, t_min), 'nonfinite Tli')
    checks.append(('separate clearance sign and part exclusion', threads))

    for _, fn in checks:
        fn()
    return [name for name, _ in checks]


def _project_copy(src, dst):
    for rel in ('design-a08.json', 'parts-a08.json', 'mechanics-a08.json', 'interface-a08.json', 'tools/a08_common.py', 'kicad/neuronic_a08.kicad_pcb'):
        (dst / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src / rel, dst / rel)


def _run(project, out, extra):
    return subprocess.run([sys.executable, '-B', str(TOOL_DIR / 'check_mech_a08.py'), '--project-dir', str(project), '--out', str(out), *extra],
                          capture_output=True, text=True, encoding='utf-8', errors='replace', check=False)


def _edit_json(name, fn):
    def apply(project):
        path = project / name
        data = json.loads(path.read_text(encoding='utf-8'))
        fn(data)
        path.write_text(json.dumps(data), encoding='utf-8')
    return apply


def _edit_board(ref, pattern, new):
    """Replace a pad property inside one footprint of a disposable board."""
    def apply(project):
        path = project / 'kicad/neuronic_a08.kicad_pcb'
        text = path.read_bytes().decode('utf-8')
        at = text.index(f'(property "Reference" "{ref}"')
        end = text.find('\n\t(footprint ', at)
        block = text[at:end if end > 0 else len(text)]
        changed, n = re.subn(pattern, new, block, count=1)
        _assert(n == 1, f'{ref}: {pattern} not found')
        path.write_bytes((text[:at] + changed + text[at + len(block):]).encode('utf-8'))
    return apply


def _slot_mpn(ref, slot, mpn):
    def fn(data):
        next(g for g in data['groups'] if ref in g['references'])['mpn_by_slot'][slot] = mpn
    return _edit_json('parts-a08.json', fn)


def _stack(path, value):
    def fn(data):
        node = data['stack']
        for key in path[:-1]:
            node = node[key]
        _assert(path[-1] in node, path)
        node[path[-1]] = value
    return _edit_json('mechanics-a08.json', fn)


def _part(mpn, **new):
    return _edit_json('mechanics-a08.json', lambda d: d['parts'][mpn].update(new) if new else d['parts'].pop(mpn))


FAULTS = (
    ('RC2 hole 1.02 mm at one pin', 'connector holes', _edit_board('J18', r'\(drill 1\.1\)', '(drill 1.02)')),
    ('pad 1.60 mm at one pin', 'connector holes', _edit_board('J19', r'\(size 1\.7 1\.7\)', '(size 1.6 1.6)')),
    ('long tails on the expansion', 'socket per board', _slot_mpn('J18', 'SLOT2', 'SSQ-112-03-G-D')),
    ('short tails on the base', 'socket per board', _slot_mpn('J19', 'SLOT1', 'SSQ-106-01-G-D')),
    ('spacer 13 mm', 'pin inside the socket', _stack(('standoff', 'length'), 13.0)),
    ('spacer 11 mm', 'pin inside the socket', _stack(('standoff', 'length'), 11.0)),
    ('tall socket body as ESQ', 'pin inside the socket', _stack(('ssq', 'body'), 11.049)),
    ('stud 5 mm', 'studs enter before the pins', _stack(('standoff', 'stud_length'), 5.0)),
    ('thread depth 5 mm', 'foot 971100324 in spacer 971120354', _stack(('standoff', 'tli'), 4.5)),
    ('U23 without a height', 'height table', _part('TPS25921ADR')),
    ('left-over height row', 'height table', _edit_json('mechanics-a08.json', lambda d: d['parts'].update({'ESQ-112-13-G-D': dict(h=1, below=0, source='x')}))),
    ('fuse 12.7 mm also on the expansion', 'expansion parts under the base',
     _edit_json('design-a08.json', lambda d: next(p for p in d['parts'] if p['ref'] == 'F1').update(variant='ALL'))),
    ('part too tall for the gap', 'expansion parts under the base', _part('TPS25921ADR', h=11.5)),
    ('lift that the spacers cannot hold', 'gap beside the connectors', _stack(('socket_lift_max',), 0.7)),
    ('extra pin too tall', 'expansion parts under the base', _part('61300111121', h=10.0)),
    ('extra pin in an occupied hole', 'expansion parts under the base', _stack(('extra_pins', 0, 'slot'), 'SLOT1')),
    ('jack slot too narrow', 'jack plated slots (GB-007)', _edit_board('J1', r'\(drill oval 4\.2 2\.1\)', '(drill oval 4.2 1.9)')),
)
BAD_INPUT = (
    ('negative U', ['--meas-U', '-0.05']), ('negative U without guard band', ['--no-guardband', '--meas-U', '-0.05']),
    ('negative U stud6', ['--config', 'stud6', '--meas-U', '-0.05']), ('negative U scientific', ['--meas-U', '-1e-6']),
    ('negative U underflow', ['--meas-U', '-1e-500']), ('U without value', ['--meas-U']), ('resolution without value', ['--meas-res']),
    ('U nan', ['--meas-U', 'nan']), ('U NaN without guard band', ['--no-guardband', '--meas-U', 'NaN']), ('U inf', ['--meas-U', 'inf']),
    ('U -inf after a space', ['--meas-U', '-inf']), ('U -inf with equals', ['--no-guardband', '--meas-U=-inf']), ('U letters', ['--meas-U', 'abc']),
    ('U wider than the window', ['--meas-U', '0.5']), ('resolution wider than the window', ['--meas-res', '2']),
    ('resolution zero', ['--meas-res', '0']), ('resolution negative', ['--meas-res', '-0.001']), ('resolution nan', ['--meas-res', 'nan']),
)


def run_cli_tests(project):
    done = []
    with tempfile.TemporaryDirectory(prefix='mech_rc3_') as tmp_str:
        tmp = Path(tmp_str)

        def normal():
            out = tmp / 'rc3.json'
            p = _run(project, out, [])
            _assert(p.returncode == 2, f'RC3 exit {p.returncode}: {p.stdout} {p.stderr}')
            d = json.loads(out.read_text(encoding='utf-8'))
            _assert(d['overall_verdict'] == 'HOLD_OPEN_EVIDENCE_AND_PHYSICAL_GATES' and d['active_config_failures'] == 0, d['overall_verdict'])
            _assert(d['summary_by_state'] == RC3_COUNTS, d['summary_by_state'])
            _assert(d['config']['accept_reading_mm'] == [11.46, 12.34], d['config'])
            _assert(any(h['ref'] == 'extra pin SW1.2' and h['above'] == 'SW1' and h['slack'] > 0 for h in d['heights']), 'extra pin at SW1')
            for gate in ('gate V-07', 'gate V-08', 'gate V-09', 'gate V-10', 'gate USB-01', 'row spacing, long tails'):
                row = [r for r in d['results'] if r['rule'] == gate]
                _assert(len(row) == 1 and row[0]['status'] == 'PHYSICAL_QUALIFICATION_REQUIRED', (gate, row))
            return ['RC3 result is a hold with the expected counts'], out.read_text(encoding='utf-8')

        names, seed = normal()
        done += names

        def options():
            out = tmp / 'opt.json'
            p = _run(project, out, ['--config', 'stud6'])
            d = json.loads(out.read_text(encoding='utf-8'))
            _assert(p.returncode == d['exit_code'] == 2 and not d['active_config_failures'], d['overall_verdict'])
            _assert(d['config']['spacer'] == '971120324' and d['config']['foot'] == '971100324', d['config'])
            _assert(d['summary_by_state'] == dict(RC3_COUNTS, ASSUMPTION_DEPENDENT_COMPLIANCE=32,
                                                  CONFIRMED_FAILURE=2), d['summary_by_state'])
            _assert(d['config']['accept_reading_mm'] == [11.46, 12.34], d['config'])
            _assert(d['excluded_pair']['geometry'] == 'clearance' and not d['excluded_pair']['permitted'], d['excluded_pair'])
            by_rule = {r['rule']: r for r in d['results']}
            _assert('+2.14 mm' in by_rule['foot 971100324 in spacer 971120324']['detail'], 'wrong internal depth')
            _assert(by_rule['sensitivity: studs with a 0.3 mm blunt tip']['status'] == 'CONFIRMED_FAILURE', 'blunt tip')
            p = _run(project, out, ['--config', 'stud6', '--meas-U', '0', '--meas-res', '0.1'])
            d = json.loads(out.read_text(encoding='utf-8'))
            _assert(p.returncode == 2 and d['config']['spacer'] == '971120324' and d['config']['accept_reading_mm'] == [11.5, 12.3], (p.returncode, d['config']))
            _assert(d['comparison']['stud6 971120324']['stud_lead_mm'][0] == 0.243, d['comparison'])
            p = _run(project, out, ['--wrench', 'nut_driver_od8p5'])
            d = json.loads(out.read_text(encoding='utf-8'))
            bad = [r['rule'] for r in d['results'] if r['status'] == 'CONFIRMED_FAILURE' and r['scope'] == 'active_config']
            _assert(p.returncode == 1 and bad == ['tool at H1', 'tool at H4'], (p.returncode, bad))
            return 'fallback spacer accepted, nut driver rejected'

        def excluded():
            copy = tmp / 'excluded'
            _project_copy(project, copy)
            _stack(('foot', 'mpn'), '971100354')(copy)
            out = copy / 'report.json'
            p = _run(copy, out, ['--config', 'stud6'])
            d = json.loads(out.read_text(encoding='utf-8'))
            _assert(p.returncode == 1 and any(r['rule'] == 'excluded foot and spacer combination' and
                    r['status'] == 'CONFIRMED_FAILURE' for r in d['results']), 'excluded active foot')
            return 'rejected an excluded foot even with clearance'

        def fault(case):
            name, rule, change = case
            copy = tmp / re.sub(r'\W+', '_', name)
            _project_copy(project, copy)
            change(copy)
            out = copy / 'report.json'
            p = _run(copy, out, [])
            _assert(p.returncode == 1 and out.exists(), f'{name}: exit {p.returncode}, {p.stderr[-400:]}')
            d = json.loads(out.read_text(encoding='utf-8'))
            failed = [r['rule'] for r in d['results'] if r['status'] == 'CONFIRMED_FAILURE' and r['scope'] == 'active_config']
            _assert(rule in failed, f'{name}: expected {rule!r}, failed {failed}')
            shutil.rmtree(copy, ignore_errors=True)
            return f'fault found: {name}'

        def bad_input(case):
            name, extra = case
            stale = tmp / f'{re.sub(r"[^a-zA-Z0-9]+", "_", name)}.json'
            stale.write_text(seed, encoding='utf-8')
            p = _run(project, stale, extra)
            _assert(p.returncode == 1, f'{name}: exit {p.returncode}; {p.stdout!r}; {p.stderr!r}')
            _assert(not stale.exists(), f'{name}: an old report survived')
            _assert(bool(p.stderr.strip()), f'{name}: no message')
            return f'input rejected: {name}'

        with ThreadPoolExecutor(max_workers=6) as pool:
            jobs = [pool.submit(options), pool.submit(excluded)] + [pool.submit(fault, x) for x in FAULTS] + [pool.submit(bad_input, x) for x in BAD_INPUT]
            done += [j.result() for j in jobs]
    return done


def main(argv=None):
    ap = argparse.ArgumentParser(description='Input and fault tests for check_mech_a08.py')
    ap.add_argument('--project-dir', type=Path, default=TOOL_DIR.parent)
    project = ap.parse_args(argv).project_dir.resolve()
    st = json.loads((project / 'mechanics-a08.json').read_text(encoding='utf-8'))['stack']
    done = run_unit_tests(st) + run_cli_tests(project)
    for name in done:
        print(f'  [PASS] {name}')
    print(f'test_mech_input_a08: {len(done)}/{len(done)} checks passed')
    return 0


if __name__ == '__main__':
    sys.exit(main())
