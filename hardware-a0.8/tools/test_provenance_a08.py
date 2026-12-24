#!/usr/bin/env python3
"""Run with KiCad Python and A08_CAM_PY set, from a committed RC3 checkout.

All destructive fixtures are restricted to temporary independent clones, one per worker.
No test edits the source checkout. Tests use actual Git, CLI and validators.
"""
import concurrent.futures
import json
import os
from pathlib import Path
import queue
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
WORKERS = min(6, max(1, (os.cpu_count() or 2) // 2))
SOURCES = 51                       # must equal the written-out list in check_fab_a08.py
FAB_CHECKS = 13
GUI = 'hardware-a0.7/kicad/neuronic_a07.kicad_prl'


def dumps(d):
    return json.dumps(d).encode()


def cases(tree):
    """[(label, tool, expected reason or None, [(file, new content)])]. Content is built from a pristine clone."""
    hw = tree / 'hardware-a0.8'
    inv, fab = hw / 'validation/a07-baseline.json', hw / 'fabrication/A0.8'
    manifest, notes, board = fab / 'manifest.json', fab / 'Shop-notes.txt', hw / 'kicad/neuronic_a08.kicad_pcb'
    original, raw = json.loads(inv.read_bytes()), inv.read_bytes()
    hashes = original['sha256']
    name = next(n for n in hashes if n != GUI)
    less = {n: v for n, v in hashes.items() if n != name}
    m, mraw = json.loads(manifest.read_bytes()), manifest.read_bytes()
    out = [('complete inventory', 'candidate', None, []), ('correct held fabrication archive', 'fab', None, [])]
    for label, files in [('GUI preferences only', {GUI: hashes[GUI]}), ('single omission', less),
                         ('same-size substitution', {**less, 'invented.txt': hashes[name]}),
                         ('wrong digest', {**hashes, name: '0' * 64})]:
        out.append((label, 'candidate', 'altered RC1 inventory', [(inv, dumps(dict(original, sha256=files)))]))
    out += [
        ('truncated inventory', 'candidate', 'altered RC1 inventory', [(inv, raw[:20])]),
        ('duplicate inventory key', 'candidate', 'altered RC1 inventory', [(inv, raw.replace(b'{', b'{"head":"wrong",', 1))]),
        ('wrong historical head', 'candidate', 'altered RC1 inventory', [(inv, raw.replace(original['head'].encode(), b'0' * 40))]),
        ('actual historical change', 'candidate', 'saved_a07_design_and_evidence_byte_equal = False', [(tree / name, b'changed\n')]),
        ('false exact PCB hash', 'fab', 'raw PCB mismatch', [(manifest, dumps(dict(m, pcb_exact_sha256='0' * 64)))]),
        ('duplicate fab key', 'fab', 'duplicate key', [(manifest, mraw.replace(b'{', b'{"pcb_exact_sha256":"wrong",', 1))]),
        ('different standalone shop notes', 'fab', 'shop_hold_ok=False', [(notes, b'ORDER HOLD\n')]),
    ]
    # RC3 inputs: every source is bound, in both directions, and the copied lists must match the project.
    bound = m['source_sha256']
    for rel, label in [('kicad/supply.kicad_sch', 'supply sheet'), ('assembly-a08.json', 'assembly data'),
                       ('kicad/Neuronic.pretty/SOIC-8_3.9x4.9mm_P1.27mm.kicad_mod', 'U23 footprint')]:
        rel = 'hardware-a0.8/' + rel
        out.append((label + ' not bound', 'fab', f"missing ['{rel}']",
                    [(manifest, dumps(dict(m, source_sha256={k: v for k, v in bound.items() if k != rel})))]))
        out.append((label + ' with a wrong hash', 'fab', f'{rel}: disk LF hash != manifest',
                    [(manifest, dumps(dict(m, source_sha256=dict(bound, **{rel: '0' * 64}))))]))
    out.append(('extra source in the manifest', 'fab', "unexpected ['hardware-a0.8/README.md']",
                [(manifest, dumps(dict(m, source_sha256=dict(bound, **{'hardware-a0.8/README.md': '0' * 64}))))]))
    out.append(('open gate removed', 'fab', 'missing open_release_gates',
                [(manifest, dumps(dict(m, open_release_gates=[g for g in m['open_release_gates'] if not g.startswith('F-01')])))]))
    for rel, label in [('bom/pos-a08-slot2.csv', 'placement file'), ('assembly/stages-a08-base.csv', 'stage list')]:
        path = hw / rel
        out.append((label + ' edited after packaging', 'fab', 'differs from the project', [(path, path.read_bytes().replace(b'R155', b'R999', 1))]))
    source = board.read_bytes()
    eol = source.replace(b'\r\n', b'\n') if b'\r\n' in source else source.replace(b'\n', b'\r\n')
    out.append(('EOL-only raw board drift', 'fab', 'raw PCB mismatch', [(board, eol)]))
    out.append(('missing Git history', 'candidate', 'pinned RC1 inventory unavailable', 'hide git'))
    out.append(('missing Git fabrication sources', 'fab', f'0/{SOURCES} compared', 'hide git'))
    out += [('restored complete inventory', 'candidate', None, []), ('restored fabrication archive', 'fab', None, [])]
    return [(label, tool, reason, edits if isinstance(edits, str) else [(p.relative_to(tree), c) for p, c in edits])
            for label, tool, reason, edits in out], name


def main():
    with tempfile.TemporaryDirectory(prefix='a08-provenance-', ignore_cleanup_errors=True) as temp:
        temp = Path(temp)
        env = dict(os.environ, GIT_CEILING_DIRECTORIES=str(temp), PYTHONDONTWRITEBYTECODE='1')
        trees = queue.Queue()
        for i in range(WORKERS):
            tree = temp / str(i) / 'test'
            subprocess.run(['git', 'clone', '-q', '--no-hardlinks', '-c', 'core.autocrlf=false',
                            '--', str(ROOT), str(tree)], check=True, env=env)
            trees.put(tree)
        todo, name = cases(temp / '0' / 'test')

        def run(case):
            label, tool, reason, edits = case
            tree = trees.get()
            try:
                hw, hidden = tree / 'hardware-a0.8', tree / 'hidden-git'
                out = hw / 'validation' / f'{tool}-a08.json'
                keep = [] if edits == 'hide git' else [(tree / rel, (tree / rel).read_bytes()) for rel, _ in edits]
                out.write_text('{"stale":true}', encoding='utf8')
                try:
                    if edits == 'hide git':
                        (tree / '.git').rename(hidden)
                    else:
                        for rel, content in edits:
                            assert content != (tree / rel).read_bytes(), f'{label}: the edit changes nothing'
                            (tree / rel).write_bytes(content)
                    proc = subprocess.run([sys.executable, '-B', str(hw / 'tools' / f'check_{tool}_a08.py')],
                                          cwd=tree, env=env, capture_output=True, text=True, errors='replace', timeout=240)
                finally:
                    if edits == 'hide git':
                        hidden.rename(tree / '.git')
                    for path, content in keep:
                        path.write_bytes(content)
                log = proc.stdout + proc.stderr
                result = json.loads(out.read_bytes()) if out.exists() else {}
                if reason:
                    passed = proc.returncode == 1 and reason in log and 'stale' not in result
                    if result and tool == 'candidate':
                        passed &= name in result['changed_design_or_evidence']
                    if result and tool == 'fab':
                        passed &= any(not x['ok'] for x in result['results'])
                elif tool == 'candidate':
                    passed = (proc.returncode == 0 and result.get('matched_a07_engineering_files') == 146
                              and len(result['checks']) == 4 and all(result['checks'].values()))
                else:
                    passed = (proc.returncode == 0 and len(result['results']) == FAB_CHECKS
                              and all(r['ok'] for r in result['results']))
                return passed, label, '' if passed else f'code {proc.returncode}: {log}'
            finally:
                trees.put(tree)

        # The two "restored" cases must see trees that already carried faults, so they run last, on every tree.
        failed = 0
        for batch in (todo[:-2], [c for c in todo[-2:] for _ in range(WORKERS)]):
            with concurrent.futures.ThreadPoolExecutor(WORKERS) as pool:
                for passed, label, detail in pool.map(run, batch):
                    print(f'{"PASS" if passed else "FAIL"} {label}{" " + detail if detail else ""}', flush=True)
                    failed += not passed
        total = len(todo) - 2 + 2 * WORKERS
        print(f'provenance {"FAIL" if failed else "PASS"}: {total - failed}/{total} checks on {WORKERS} disposable clones')
        return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
