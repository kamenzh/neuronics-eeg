#!/usr/bin/env python3
"""Prove that A0.7 work touches nothing outside its own paths (prompt section 2, item 3).

Protected scope: every file tracked at the base commit except the A0.7 paths
(hardware-a0.7/, docs/A0_7_*, docs/reviews/a0.7-*). That covers hardware/ (A0.5),
hardware-a0.6/ (A0.6), firmware/, software/, tools/, tests/ and the rest of docs/.

Usage (from anywhere; paths resolve from this file):
  python hardware-a0.7/tools/check_preserved_a07.py --init   # M0 only: write baseline-a07.txt once
  python hardware-a0.7/tools/check_preserved_a07.py          # every gate
  python hardware-a0.7/tools/check_preserved_a07.py --m7     # M7: docs/STATUS.md, DECISIONS.md,
                                                             # CONTEXT.md may also differ

Checks:
  1. `git ls-tree -r HEAD` lists exactly the baseline blobs for the protected scope
     (same paths, modes, SHA-1s);
  2. every protected file in the working tree hashes (`git hash-object`, Git's clean
     filter, so CRLF checkouts compare equal) to its baseline blob;
  3. across the whole repository, every path that differs from the base commit, in HEAD or
     in the working tree (tracked, untracked, deleted or renamed), is under hardware-a0.7/,
     docs/A0_7_* or docs/reviews/a0.7-* (plus the three status files with --m7).

Writes only hardware-a0.7/validation/preservation-a07.json. Exits non-zero on any difference.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

A07 = Path(__file__).resolve().parents[1]
ROOT = A07.parent
BASELINE = A07 / 'baseline-a07.txt'
RESULT = A07 / 'validation' / 'preservation-a07.json'
ALLOWED = ('hardware-a0.7/', 'docs/A0_7_', 'docs/reviews/a0.7-')
M7_FILES = ('docs/STATUS.md', 'docs/DECISIONS.md', 'docs/CONTEXT.md')


def git(*args):
    return subprocess.run(['git', '-C', str(ROOT), *args], capture_output=True, text=True,
                          check=True, encoding='utf-8').stdout


def allowed(path, m7):
    return path.startswith(ALLOWED) or (m7 and path in M7_FILES)


def parse_tree(text):
    out = {}
    for line in text.splitlines():
        if not line.strip() or line.startswith('#'):
            continue
        meta, path = line.split('\t', 1)
        mode, kind, blob = meta.split()
        out[path] = (mode, blob)
    return out


def init(base):
    if BASELINE.exists():
        print(f'refusing: {BASELINE.relative_to(ROOT).as_posix()} exists (written once at M0)')
        return 2
    tree = parse_tree(git('ls-tree', '-r', base))
    rows = [(p, m, b) for p, (m, b) in sorted(tree.items()) if not p.startswith(ALLOWED)]
    lines = [f'# A0.7 protected-path baseline blob IDs at {base}',
             f'# Command: git ls-tree -r {base} -- . excluding {" ".join(a + "*" for a in ALLOWED)}',
             '# Format: <mode> <type> <blob-sha1>\t<path>']
    lines += [f'{m} blob {b}\t{p}' for p, m, b in rows]
    BASELINE.write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')
    print(f'wrote {BASELINE.relative_to(ROOT).as_posix()}: {len(rows)} protected blobs at {base}')
    return 0


def status_paths():
    """All paths reported by `git status` (tracked changes, deletions, untracked), NUL-safe."""
    raw = git('status', '--porcelain=v1', '-z', '--untracked-files=all')
    items = raw.split('\0')
    paths, i = [], 0
    while i < len(items):
        entry = items[i]
        i += 1
        if not entry:
            continue
        code, path = entry[:2], entry[3:]
        paths.append(path)
        if code[0] in 'RC':          # rename/copy: the next item is the source path
            if i < len(items) and items[i]:
                paths.append(items[i])
            i += 1
    return paths


def check(m7):
    lines = BASELINE.read_text(encoding='utf-8').splitlines()
    base_commit = lines[0].split()[-1]
    base = parse_tree('\n'.join(lines))
    scope = {p: v for p, v in base.items() if not (m7 and p in M7_FILES)}
    head_all = parse_tree(git('ls-tree', '-r', 'HEAD'))
    head = {p: v for p, v in head_all.items() if not p.startswith(ALLOWED)
            and not (m7 and p in M7_FILES)}
    problems = []
    for p in sorted(set(scope) | set(head)):
        if scope.get(p) != head.get(p):
            problems.append(f'HEAD differs: {p} baseline {scope.get(p)} head {head.get(p)}')
    present = [p for p in scope if (ROOT / p).is_file()]
    work = {}
    for k in range(0, len(present), 200):
        chunk = present[k:k + 200]
        work.update(zip(chunk, git('hash-object', '--', *chunk).split()))
    for p, (mode, blob) in sorted(scope.items()):
        if work.get(p) != blob:
            problems.append(f'working tree differs: {p}' + ('' if p in work else ' (missing)'))
    changed = git('diff', '--name-only', '-z', base_commit, 'HEAD').split('\0')
    changed += status_paths()
    outside = sorted({p for p in changed if p and not allowed(p, m7)})
    problems += [f'changed outside the A0.7 paths: {p}' for p in outside]
    result = {
        'tool': 'hardware-a0.7/tools/check_preserved_a07.py',
        'baseline_commit': base_commit,
        'head': git('rev-parse', 'HEAD').strip(),
        'mode': 'M7 (status files may differ)' if m7 else 'standard',
        'allowed_prefixes': list(ALLOWED) + (list(M7_FILES) if m7 else []),
        'protected_files_compared': len(scope),
        'outside_changes': outside,
        'identical': not problems,
        'problems': problems,
    }
    RESULT.parent.mkdir(parents=True, exist_ok=True)
    RESULT.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8', newline='\n')
    verdict = 'PASS' if not problems else f'FAIL ({len(problems)} differences)'
    print(f'preservation: {len(scope)} protected blobs vs {base_commit[:7]}, nothing changed outside '
          f'the A0.7 paths{" (M7 mode)" if m7 else ""}: {verdict}')
    for p in problems[:25]:
        print('  ', p)
    return 1 if problems else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--init', action='store_true', help='write baseline-a07.txt once (M0)')
    ap.add_argument('--base', help='base commit for --init (default: the last commit that '
                    'touched docs/A0_7_STACK_PROMPT.md, as the prompt specifies)')
    ap.add_argument('--m7', action='store_true', help='allow the three status files (M7 only)')
    a = ap.parse_args()
    if a.init:
        # Prompt section 2 item 1: `git log -1 --format=%H -- docs/A0_7_STACK_PROMPT.md`
        base = a.base or git('log', '-1', '--format=%H', '--', 'docs/A0_7_STACK_PROMPT.md').strip()
        if not base:
            print('cannot find the commit that added docs/A0_7_STACK_PROMPT.md')
            return 2
        return init(base)
    if not BASELINE.exists():
        print('baseline-a07.txt missing: run with --init at M0')
        return 2
    return check(a.m7)


if __name__ == '__main__':
    sys.exit(main())
