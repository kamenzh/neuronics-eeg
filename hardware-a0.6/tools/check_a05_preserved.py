#!/usr/bin/env python3
"""Prove the A0.5 design is untouched: compare blob IDs against hardware-a0.6/baseline-a0.5.txt.

Checks, for hardware/kicad, hardware/bom, hardware/fabrication/A0.5, hardware/validation
and firmware:
  1. `git ls-tree -r HEAD` lists exactly the baseline blobs (same paths, modes, SHA-1s);
  2. the working tree has no modified, deleted or untracked files under those paths;
  3. every working-tree file hashes (`git hash-object`) to its baseline blob;
  4. across the whole repository, nothing outside hardware-a0.6/ and docs/ differs from the
     baseline commit, in HEAD or in the working tree (tracked or untracked).
Writes hardware-a0.6/validation/a05-preservation.json; exits non-zero on any difference.
"""
import json
import subprocess
import sys
from pathlib import Path

A06 = Path(__file__).resolve().parents[1]
ROOT = A06.parent


def git(*args):
    return subprocess.run(['git', '-C', str(ROOT), *args], capture_output=True, text=True, check=True).stdout


def main():
    lines = (A06 / 'baseline-a0.5.txt').read_text(encoding='utf-8').splitlines()
    commit = lines[0].split()[-1]
    paths = lines[1].split('--', 1)[1].split()
    base = {}
    for line in lines:
        if line.startswith('#') or not line.strip():
            continue
        meta, path = line.split('\t', 1)
        mode, kind, blob = meta.split()
        base[path] = (mode, blob)
    head = {}
    for line in git('ls-tree', '-r', 'HEAD', '--', *paths).splitlines():
        meta, path = line.split('\t', 1)
        mode, kind, blob = meta.split()
        head[path] = (mode, blob)
    status = git('status', '--porcelain', '--untracked-files=all', '--', *paths).splitlines()
    work = {}
    files = [p for p in base if (ROOT / p).is_file()]
    if files:
        out = git('hash-object', '--', *files).split()
        work = dict(zip(files, out))
    problems = []
    for p in sorted(set(base) | set(head)):
        if base.get(p) != head.get(p):
            problems.append(f'HEAD differs: {p} baseline {base.get(p)} head {head.get(p)}')
    for p, (mode, blob) in base.items():
        if work.get(p) != blob:
            problems.append(f'working tree differs: {p}')
    problems += [f'status: {s}' for s in status]
    # Whole-repository scope: since the baseline, A0.6 work may only add or change files under
    # hardware-a0.6/ and docs/; nothing else (hardware/, tools/, firmware/, software/, ...) moves.
    changed = git('diff', '--name-only', commit, 'HEAD').splitlines()
    changed += [s[3:] for s in git('status', '--porcelain', '--untracked-files=all').splitlines()]
    outside = sorted({p for p in changed if not p.startswith(('hardware-a0.6/', 'docs/'))})
    problems += [f'changed outside hardware-a0.6/ and docs/: {p}' for p in outside]
    result = {'baseline_commit': commit, 'head': git('rev-parse', 'HEAD').strip(), 'paths': paths,
              'files_compared': len(base), 'outside_changes': outside,
              'identical': not problems, 'problems': problems}
    (A06 / 'validation' / 'a05-preservation.json').write_text(json.dumps(result, indent=2) + '\n',
                                                               encoding='utf-8', newline='\n')
    print(f'A0.5 preservation: {len(base)} files under {", ".join(paths)} vs {commit[:7]}, '
          f'and no change outside hardware-a0.6/ and docs/: '
          f'{"identical" if not problems else str(len(problems)) + " differences"}')
    for p in problems[:20]:
        print(' ', p)
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
