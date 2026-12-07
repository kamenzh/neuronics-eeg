#!/usr/bin/env python3
"""Mutation tests for the A0.7 checks (prompt section 6, "Mutation tests").

Every test runs in a disposable `git worktree add --detach` copy of HEAD, never in the saved
design. The current hardware-a0.7/ tree (committed or not) is copied over the disposable copy so
the tools under test are the ones on disk. For each test the runner:
  1. runs the matching check on the unmodified copy and requires PASS (exit 0);
  2. makes one deliberate fault;
  3. runs the check again and requires FAIL (non-zero exit);
  4. records both results in hardware-a0.7/validation/mutations-a07.json.
The disposable worktree is removed afterwards. A check with no recorded failing mutation does
not count as passing (run_checks_a07.py reads this file).

Usage:  python hardware-a0.7/tools/mutations_a07.py [--only NAME ...] [--keep]
"""
import argparse
import datetime
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

A07 = Path(__file__).resolve().parents[1]
ROOT = A07.parent
RECORD = A07 / 'validation' / 'mutations-a07.json'
PY = sys.executable


def git(*args, cwd=ROOT, check=True):
    return subprocess.run(['git', '-C', str(cwd), *args], capture_output=True, text=True,
                          encoding='utf-8', check=check).stdout


def run(cmd, cwd):
    p = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, encoding='utf-8',
                       errors='replace')
    out = (p.stdout + p.stderr).strip().splitlines()
    return p.returncode, out


# ---- mutation definitions -------------------------------------------------------------------
# Each entry: name -> (check id, check command relative to the copy, mutation function, text).
# A mutation function receives the copy's root Path and makes exactly one fault.

def _edit_a06_file(root):
    p = root / 'hardware-a0.6' / 'design-a06.json'
    p.write_text(p.read_text(encoding='utf-8') + ' ', encoding='utf-8')


def _untracked_in_tools(root):
    (root / 'tools' / 'mutation_probe.txt').write_text('probe\n', encoding='utf-8')


def _commit_firmware_change(root):
    p = root / 'firmware' / 'README.md'
    p.write_text(p.read_text(encoding='utf-8') + '\nmutation\n', encoding='utf-8')
    git('add', 'firmware/README.md', cwd=root)
    git('-c', 'user.name=mutation', '-c', 'user.email=mutation@invalid', 'commit', '-q', '-m',
        'mutation: firmware change', cwd=root)


def _delete_a05_file(root):
    (root / 'hardware' / 'kicad' / 'neuronic.kicad_pcb').unlink()


def _status_file_without_m7(root):
    p = root / 'docs' / 'STATUS.md'
    p.write_text(p.read_text(encoding='utf-8') + '\nmutation\n', encoding='utf-8')


def _replace_in(root, rel, old, new):
    p = root / rel
    s = p.read_text(encoding='utf-8')
    if s.count(old) != 1:
        raise RuntimeError(f'mutation anchor not unique in {rel}: {old!r}')
    p.write_text(s.replace(old, new), encoding='utf-8', newline='\n')


CALC = 'hardware-a0.7/tools/stack_calcs_a07.py'


def _calc_vbat_divider(root):
    # 140 k top resistor: the VBAT trip rises to 5.94-6.21 V, leaving < 0.75 V for host-induced sag.
    _replace_in(root, CALC, 'r_top, r_bot = 121e3, 10e3', 'r_top, r_bot = 140e3, 10e3')


def _calc_avdd_window(root):
    # a 4.75 V UV threshold: the TPS3702 could trip below the ADS1299's 4.75 V minimum.
    _replace_in(root, CALC, 'UV_NOM, OV_NOM, W_ACC, W_HYS = 4.80,', 'UV_NOM, OV_NOM, W_ACC, W_HYS = 4.75,')


def _calc_cs_pulldown(root):
    # back to a 10 k CS pull-down: three duplicate links leave CS above VIL at power-up.
    _replace_in(root, CALC, 'R_CS_PULLDOWN = 2.7e3', 'R_CS_PULLDOWN = 10e3')


def _calc_standoff(root):
    # 14 mm standoffs: the ESQ tails engage the socket below by less than the 3.68 mm minimum.
    _replace_in(root, CALC, 'STANDOFF = 12.0', 'STANDOFF = 14.0')


def _calc_one_bleed(root):
    # a 1 k bleed instead of 499 ohm: the power-off injection bound exceeds 0.25 V.
    _replace_in(root, CALC, 'R_BLEED_HIGH = 509.0', 'R_BLEED_HIGH = 1020.0')


def _calc_bat54_vf(root):
    # a 0.8 V diode: STACK_PG low reaches 1.05 V (TPS3702 VOL + VF), above the oscillator's OE VIL.
    _replace_in(root, CALC, 'BAT54_VF_1MA = 0.32', 'BAT54_VF_1MA = 0.80')


def _calc_stale_saved_output(root):
    p = root / 'hardware-a0.7' / 'validation' / 'stack-calcs-a07.txt'
    p.write_text(p.read_text(encoding='utf-8').replace('0.213 V', '0.203 V'), encoding='utf-8', newline='\n')


def _pins_rename(root):
    # a wrong pin name in the typed TI table (DOUT on pin 44) must be caught against A0.6.
    _replace_in(root, 'hardware-a0.7/tools/ads_pin_table_a07.py',
                "44: ('GPIO2', 'Digital input/output', 6)", "44: ('DOUT', 'Digital input/output', 6)")


PRESERVE = ['hardware-a0.7/tools/check_preserved_a07.py']
CALC_CHECK = ['hardware-a0.7/tools/check_calcs_a07.py']
PINS = ['hardware-a0.7/tools/ads_pin_table_a07.py']
MUTATIONS = {
    'preservation-a06-edit': ('preservation', PRESERVE, _edit_a06_file,
                              'append one space to hardware-a0.6/design-a06.json (working tree)'),
    'preservation-untracked-tools': ('preservation', PRESERVE, _untracked_in_tools,
                                     'add untracked tools/mutation_probe.txt'),
    'preservation-commit-firmware': ('preservation', PRESERVE, _commit_firmware_change,
                                     'commit a change to firmware/README.md'),
    'preservation-delete-a05': ('preservation', PRESERVE, _delete_a05_file,
                                'delete hardware/kicad/neuronic.kicad_pcb (A0.5 board)'),
    'preservation-status-before-m7': ('preservation', PRESERVE, _status_file_without_m7,
                                      'edit docs/STATUS.md without --m7'),
    'calculator-vbat-divider': ('calculator', CALC_CHECK, _calc_vbat_divider,
                                'VBAT divider top 121 k -> 140 k (host-sag headroom below 0.75 V)'),
    'calculator-avdd-window': ('calculator', CALC_CHECK, _calc_avdd_window,
                               'TPS3702 UV nominal 4.80 -> 4.75 V (can trip below 4.75 V)'),
    'calculator-cs-pulldown': ('calculator', CALC_CHECK, _calc_cs_pulldown,
                               'CS bus pull-down 2.7 k -> 10 k (three duplicate links above VIL)'),
    'calculator-standoff': ('calculator', CALC_CHECK, _calc_standoff,
                            'standoffs 12 -> 14 mm (ESQ insertion below 3.68 mm)'),
    'calculator-bleed': ('calculator', CALC_CHECK, _calc_one_bleed,
                         '499 ohm bleeds -> 1 k (injection bound above 0.25 V)'),
    'calculator-bat54': ('calculator', CALC_CHECK, _calc_bat54_vf,
                         'BAT54 VF 0.32 -> 0.80 V (STACK_PG low reaches 1.05 V)'),
    'calculator-stale-output': ('calculator', CALC_CHECK, _calc_stale_saved_output,
                                'saved calculator output edited (0.213 -> 0.203 V)'),
    'pin-table-wrong-name': ('pin-table', PINS, _pins_rename,
                             'typed TI name for pin 44 changed to DOUT'),
}


def make_copy(tmp):
    dest = Path(tmp) / 'copy'
    git('worktree', 'add', '--detach', '-q', str(dest), 'HEAD')
    # Bring the on-disk A0.7 tree (tools under test, uncommitted edits) into the copy.
    shutil.rmtree(dest / 'hardware-a0.7', ignore_errors=True)
    shutil.copytree(A07, dest / 'hardware-a0.7',
                    ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    return dest


def drop_copy(dest):
    git('worktree', 'remove', '--force', str(dest), check=False)
    shutil.rmtree(dest, ignore_errors=True)
    git('worktree', 'prune', check=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', nargs='*', help='mutation names to run (default: all)')
    ap.add_argument('--keep', action='store_true', help='keep the disposable copies (debug)')
    a = ap.parse_args()
    names = a.only or list(MUTATIONS)
    record = {}
    if RECORD.exists():
        record = json.loads(RECORD.read_text(encoding='utf-8'))
    record.setdefault('tool', 'hardware-a0.7/tools/mutations_a07.py')
    tests = record.setdefault('tests', {})
    head = git('rev-parse', 'HEAD').strip()
    dirty = bool(git('status', '--porcelain', '--', 'hardware-a0.7').strip())
    failures = 0
    for name in names:
        check_id, cmd, mutate, text = MUTATIONS[name]
        tmp = tempfile.mkdtemp(prefix='a07mut-')
        dest = make_copy(tmp)
        try:
            rc0, out0 = run([PY, *cmd], dest)
            mutate(dest)
            rc1, out1 = run([PY, *cmd], dest)
        finally:
            if not a.keep:
                drop_copy(dest)
                shutil.rmtree(tmp, ignore_errors=True)
        ok = rc0 == 0 and rc1 != 0
        failures += not ok
        tests[name] = {
            'check': check_id,
            'command': ' '.join(cmd),
            'mutation': text,
            'head': head,
            'a07_tree_uncommitted': dirty,
            'clean_exit': rc0,
            'clean_summary': next((l for l in out0 if 'PASS' in l or 'FAIL' in l), out0[-1:] or ''),
            'mutated_exit': rc1,
            'mutated_summary': next((l for l in out1 if 'FAIL' in l), out1[-1:] or ''),
            'mutated_first_problem': out1[1] if len(out1) > 1 else '',
            'result': 'mutation detected' if ok else 'NOT DETECTED',
            'utc': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'),
        }
        print(f'{name:34s} clean exit {rc0}, mutated exit {rc1}: '
              f'{"mutation detected" if ok else "NOT DETECTED"}')
    RECORD.parent.mkdir(parents=True, exist_ok=True)
    RECORD.write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8', newline='\n')
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main())
