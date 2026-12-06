#!/usr/bin/env python3
"""Guarded routing workflow for the A0.6 board (adapted from tools/route_hardware.py).

Run with KiCad's bundled Python (it needs pcbnew):

  export  Write a Specctra DSN plus a manifest binding it to the exact board,
          schematic, libraries and project. The DSN is exported from a disposable
          copy whose In2.Cu GND pour is removed, so the router sees In2 as an open
          signal layer; In1.Cu is a power layer carrying the GND plane, so the
          router reaches it with vias and never routes signals on it.
  import  Verify the manifest and the reviewed session SHA-256, import the SES into
          a disposable copy, refill zones and run full schematic-parity DRC. The
          working board is written only if DRC reports no violations and no parity
          findings and In1.Cu has no tracks. Unconnected items are refused unless
          --allow-unconnected is given (a partial pass to be completed by hand).
          A backup of the previous board is kept beside it.
  fill    Refill the zones of the working board.

Never regenerate the board over routed copper; generate_a06.py refuses to.
"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import pcbnew as k

A06 = Path(__file__).resolve().parents[1]
ROOT = A06.parent
PCB = A06 / 'kicad' / 'neuronic_a06.kicad_pcb'
CLI = 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe'


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dependencies():
    return sorted(p for p in (A06 / 'kicad').rglob('*') if p.is_file() and
                  (p.suffix in {'.kicad_sch', '.kicad_pro', '.kicad_sym', '.kicad_mod', '.kicad_dru'} or
                   p.name in {'fp-lib-table', 'sym-lib-table'}))


def dependency_hashes():
    return {p.relative_to(ROOT).as_posix(): digest(p) for p in dependencies()}


def drc(board, report, allow_unconnected=False):
    subprocess.run([CLI, 'pcb', 'drc', '--schematic-parity', '--severity-all', '--format', 'json',
                    '-o', str(report), str(board)], capture_output=True, text=True, check=False)
    data = json.loads(Path(report).read_text(encoding='utf-8'))
    counts = {key: len(data.get(key, [])) for key in ('violations', 'unconnected_items', 'schematic_parity')}
    ok = counts['violations'] == 0 and counts['schematic_parity'] == 0 and \
        (allow_unconnected or counts['unconnected_items'] == 0)
    return ok, counts, data


def in1_tracks(b):
    return [t for t in b.GetTracks() if not isinstance(t, k.PCB_VIA) and t.GetLayer() == k.In1_Cu]


def export(output_dir):
    output_dir.mkdir(parents=True, exist_ok=True)
    board_hash = digest(PCB)
    design_id = 'neuronic_a06_' + board_hash[:16]
    dsn = output_dir / (design_id + '.dsn')
    manifest = dsn.with_suffix('.json')
    if dsn.exists() or manifest.exists():
        raise FileExistsError('Routing job already exists; choose a fresh output directory')
    with tempfile.TemporaryDirectory(prefix='neuronic-a06-export-') as tmp:
        project = Path(tmp) / 'kicad'
        shutil.copytree(PCB.parent, project)
        b = k.LoadBoard(str(project / PCB.name))
        removed = []
        for z in list(b.Zones()):
            if z.GetLayer() != k.In1_Cu:
                removed.append(f'{z.GetNetname()} on {b.GetLayerName(z.GetLayer())}')
                b.Remove(z)
        if b.GetLayerType(k.In1_Cu) != k.LT_POWER:
            raise RuntimeError('In1.Cu must be a power layer before export')
        if not k.ExportSpecctraDSN(b, str(dsn)):
            raise RuntimeError('DSN export failed')
    data = {'schema': 1, 'design_id': design_id, 'board': PCB.relative_to(ROOT).as_posix(),
            'board_sha256': board_hash, 'dependency_sha256': dependency_hashes(),
            'dsn_file': dsn.name, 'dsn_sha256': digest(dsn),
            'export_transform': 'Zones not on In1.Cu removed from the disposable export copy: ' + '; '.join(removed),
            'kicad': k.GetBuildVersion(),
            'note': 'Keep this job unchanged. Review the session SHA-256 before import. No manufacture approval.'}
    manifest.write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(manifest)


def verify(session, manifest, session_sha256):
    data = json.loads(manifest.read_text(encoding='utf-8'))
    if data.get('schema') != 1:
        raise ValueError('Unknown routing manifest schema')
    if digest(PCB) != data['board_sha256']:
        raise ValueError('Board changed since export; refusing stale import')
    if dependency_hashes() != data['dependency_sha256']:
        raise ValueError('Schematic, libraries or project changed since export')
    if digest(manifest.parent / data['dsn_file']) != data['dsn_sha256']:
        raise ValueError('DSN changed since export')
    if digest(session) != session_sha256.lower():
        raise ValueError('Session SHA-256 does not match the reviewed file')
    m = re.search(r'\(base_design\s+(?:"([^"]+)"|([^\s)]+))\)', session.read_text(encoding='utf-8', errors='replace'))
    base = Path((m[1] or m[2]) if m else '').name
    if base.lower().endswith('.dsn'):
        base = base[:-4]
    if base != data['design_id']:
        raise ValueError(f'Session base_design {base!r} belongs to a different export')
    return data


def import_checked(session, manifest, session_sha256, allow_unconnected):
    verify(session, manifest, session_sha256)
    original = PCB.read_bytes()
    with tempfile.TemporaryDirectory(prefix='neuronic-a06-route-') as tmp:
        project = Path(tmp) / 'kicad'
        shutil.copytree(PCB.parent, project)
        candidate = project / PCB.name
        b = k.LoadBoard(str(candidate))
        if not k.ImportSpecctraSES(b, str(session.resolve())):
            raise RuntimeError('SES import failed')
        b.BuildConnectivity()
        k.ZONE_FILLER(b).Fill(b.Zones())
        k.SaveBoard(str(candidate), b)
        if in1_tracks(b):
            raise RuntimeError('Candidate routes on the reserved In1 ground plane; board unchanged')
        ok, counts, data = drc(candidate, Path(tmp) / 'drc.json', allow_unconnected)
        if not ok:
            kinds = sorted({v['type'] for v in data.get('violations', [])})
            raise RuntimeError(f'Candidate failed DRC {counts} {kinds}; board unchanged')
        if PCB.read_bytes() != original:
            raise RuntimeError('Working board changed during validation')
        backup = PCB.with_name(PCB.name + '.pre-import-' + hashlib.sha256(original).hexdigest()[:12] + '.bak')
        if not backup.exists():
            backup.write_bytes(original)
        PCB.write_bytes(candidate.read_bytes())
        print(f'Imported; DRC {counts}; backup {backup.name}')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('action', choices=['export', 'import', 'fill'])
    ap.add_argument('--output-dir', type=Path)
    ap.add_argument('--session', type=Path)
    ap.add_argument('--manifest', type=Path)
    ap.add_argument('--session-sha256')
    ap.add_argument('--allow-unconnected', action='store_true')
    args = ap.parse_args()
    if args.action == 'export':
        if not args.output_dir:
            ap.error('export requires --output-dir (outside the repository)')
        export(args.output_dir)
    elif args.action == 'import':
        if not all([args.session, args.manifest, args.session_sha256]):
            ap.error('import requires --session, --manifest and --session-sha256')
        import_checked(args.session, args.manifest, args.session_sha256, args.allow_unconnected)
    else:
        b = k.LoadBoard(str(PCB))
        b.BuildConnectivity()
        k.ZONE_FILLER(b).Fill(b.Zones())
        k.SaveBoard(str(PCB), b)
        print('zones refilled')


if __name__ == '__main__':
    main()
