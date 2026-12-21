#!/usr/bin/env python3
"""Run with KiCad Python and A08_CAM_PY set, from a committed RC2 checkout.

All destructive fixtures are restricted to a temporary independent clone.
No test edits the source checkout. Tests use actual Git, CLI and validators.
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[2]


def main():
    with tempfile.TemporaryDirectory(prefix='a08-provenance-') as temp:
        tree = Path(temp) / 'test'
        env = dict(os.environ, GIT_CEILING_DIRECTORIES=temp, PYTHONDONTWRITEBYTECODE='1')
        subprocess.run(['git', 'clone', '-q', '--no-hardlinks', '-c', 'core.autocrlf=false',
                        '--', str(ROOT), str(tree)], check=True, env=env)
        hw = tree / 'hardware-a0.8'
        validation = hw / 'validation'
        inv = validation / 'a07-baseline.json'
        fab = hw / 'fabrication/A0.8'
        manifest = fab / 'manifest.json'
        original = json.loads(inv.read_bytes())
        gui = 'hardware-a0.7/kicad/neuronic_a07.kicad_prl'
        hashes = original['sha256']
        name = next(n for n in hashes if n != gui)
        cases = []

        def run(label, tool='candidate', reason=None):
            out = validation / (tool + '-a08.json')
            out.write_text('{"stale":true}', encoding='utf8')
            proc = subprocess.run([sys.executable, '-B', str(hw / 'tools' / f'check_{tool}_a08.py')],
                                  cwd=tree, env=env, capture_output=True, text=True, errors='replace', timeout=240)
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
                passed = (proc.returncode == 0 and len(result['results']) == 13
                          and all(r['ok'] for r in result['results']))
            if not passed:
                raise RuntimeError(f'{label} failed, code {proc.returncode}: {log}')
            cases.append(label)
            print(f'PASS {label}', flush=True)

        def altered(path, content, label, reason, tool='candidate'):
            old = path.read_bytes()
            try:
                path.write_bytes(content)
                run(label, tool, reason)
            finally:
                path.write_bytes(old)

        run('complete inventory')
        run('correct held fabrication archive', 'fab')
        less = {n: v for n, v in hashes.items() if n != name}
        for label, files in [('GUI preferences only', {gui: hashes[gui]}), ('single omission', less),
                             ('same-size substitution', {**less, 'invented.txt': hashes[name]}),
                             ('wrong digest', {**hashes, name: '0' * 64})]:
            altered(inv, json.dumps(dict(original, sha256=files)).encode(), label, 'altered RC1 inventory')
        altered(inv, inv.read_bytes()[:20], 'truncated inventory', 'altered RC1 inventory')
        altered(inv, inv.read_bytes().replace(b'{', b'{"head":"wrong",', 1),
                'duplicate inventory key', 'altered RC1 inventory')
        altered(inv, inv.read_bytes().replace(original['head'].encode(), b'0' * 40),
                'wrong historical head', 'altered RC1 inventory')
        altered(tree / name, b'changed\n', 'actual historical change',
                'saved_a07_design_and_evidence_byte_equal = False')
        altered(manifest, json.dumps(dict(json.loads(manifest.read_bytes()), pcb_exact_sha256='0'*64)).encode(),
                'false exact PCB hash', 'raw PCB mismatch', 'fab')
        altered(manifest, manifest.read_bytes().replace(b'{', b'{"pcb_exact_sha256":"wrong",', 1),
                'duplicate fab key', 'duplicate key', 'fab')
        altered(fab / 'Shop-notes.txt', b'ORDER HOLD\n', 'different standalone shop notes',
                'shop_hold_ok=False', 'fab')
        board = hw / 'kicad/neuronic_a08.kicad_pcb'
        source = board.read_bytes()
        eol = source.replace(b'\r\n', b'\n') if b'\r\n' in source else source.replace(b'\n', b'\r\n')
        altered(board, eol, 'EOL-only raw board drift', 'raw PCB mismatch', 'fab')
        hidden = tree / 'hidden-git'
        (tree / '.git').rename(hidden)
        try:
            run('missing Git history', reason='pinned RC1 inventory unavailable')
            run('missing Git fabrication sources', 'fab', '0/11 compared')
        finally:
            hidden.rename(tree / '.git')
        run('restored complete inventory')
        run('restored fabrication archive', 'fab')
        print(f'{len(cases)} provenance checks passed')


if __name__ == '__main__':
    main()
