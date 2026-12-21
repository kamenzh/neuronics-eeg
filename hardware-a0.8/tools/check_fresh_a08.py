#!/usr/bin/env python3
"""A0.8 schematic freshness check: the saved schematic is exactly what the data generates.

The prompt forbids hand-editing generated sheets (M2 step 1, "Change the data, then
regenerate"). This check rebuilds the schematic, symbol libraries and bundled footprints from
design-a08.json and parts-a08.json into a temporary directory (generate_a08.py --out) and
requires every generated file to equal the saved file in hardware-a0.8/kicad/ byte for byte
(after normalising CRLF to LF), and no stale generated-type file (sheet, symbol library, footprint) to remain there.

Usage:  python hardware-a0.8/tools/check_fresh_a08.py
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from a08_common import A08  # noqa: E402

KICAD = A08 / 'kicad'
GENERATED = ('*.kicad_sch', '*.kicad_sym', 'Neuronic.pretty/*.kicad_mod', 'sym-lib-table', 'fp-lib-table')


def lf(path):
    return path.read_bytes().replace(b'\r\n', b'\n')


def main():
    tmp = Path(tempfile.mkdtemp(dir=A08, prefix='a08fresh-'))
    try:
        p = subprocess.run([sys.executable, str(A08 / 'tools/generate_a08.py'), '--out', str(tmp / 'k')],
                           capture_output=True, text=True, encoding='utf-8', errors='replace')
        if p.returncode:
            print(f'fresh FAIL: generator exit {p.returncode}: {(p.stdout + p.stderr).strip()[-300:]}')
            return 1
        made = {f.relative_to(tmp / 'k').as_posix() for pat in GENERATED for f in (tmp / 'k').glob(pat)}
        saved = {f.relative_to(KICAD).as_posix() for pat in GENERATED for f in KICAD.glob(pat)}
        if not made:
            print('fresh FAIL: generator produced 0 expected files (vacuous check rejected)')
            return 1
        # Line endings are normalised: with core.autocrlf a Windows checkout holds CRLF copies of
        # the LF files the generator writes (A0.6 lesson R-04).
        differ = sorted(n for n in made & saved if lf(tmp / 'k' / n) != lf(KICAD / n))
        missing = sorted(made - saved)
        stale = sorted(saved - made)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    problems = [f'differs: {n}' for n in differ] + [f'missing: {n}' for n in missing] + [f'stale: {n}' for n in stale]
    if problems:
        print(f'fresh FAIL: {len(problems)} of {len(made | saved)} generated files out of date')
        for line in problems[:20]:
            print('  ' + line)
        return 1
    print(f'fresh PASS: {len(made)}/{len(made)} saved schematic, library and footprint files equal a fresh '
          f'build from the data')
    return 0


if __name__ == '__main__':
    sys.exit(main())
