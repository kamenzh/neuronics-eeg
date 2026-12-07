#!/usr/bin/env python3
"""Plot the A0.6 fabrication candidate into hardware-a0.6/fabrication/A0.6.

Uses kicad-cli, plus KiCad's Python (read only) and matplotlib for the assembly drawing; never writes the
board. Produces, as for A0.5:
  Neuronic-A0.6-bare-board-review.zip  9 X2 Gerbers, PTH/NPTH Excellon (mm), Shop-notes.txt
  Neuronic-A0.6-hand-assembly.zip      top placement CSV (DNP parts excluded), grouped and per-reference BOM,
                                       assembly drawing (whole board + four enlarged detail pages, drawn by
                                       assembly_drawing_a06.py), KiCad's own F.Fab plot, polarity notes
  manifest.json                        source, archive and per-file SHA-256
Refuses to plot unless the saved board passes schematic-parity DRC with 0 violations
and 0 unconnected items. Not an order: nothing is uploaded anywhere.
"""
import csv
import hashlib
import json
import subprocess
import sys
import tempfile
import zipfile
from collections import OrderedDict
from pathlib import Path

A06 = Path(__file__).resolve().parents[1]
ROOT = A06.parent
KICAD = A06 / 'kicad'
PCB = KICAD / 'neuronic_a06.kicad_pcb'
OUT = A06 / 'fabrication' / 'A0.6'
CLI = 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe'
KICAD_PY = 'C:/Program Files/KiCad/10.0/bin/python.exe'
LAYERS = ['F.Cu', 'In1.Cu', 'In2.Cu', 'B.Cu', 'F.Mask', 'B.Mask', 'F.Silkscreen', 'B.Silkscreen', 'Edge.Cuts']
STAMP = (2026, 12, 7, 0, 0, 0)
CRLF, LF = bytes((13, 10)), bytes((10,))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def sha_text(path):
    # Review R-04: hash text sources as Git stores them (CRLF folded to LF), so the value does
    # not depend on the checkout's line endings (core.autocrlf).
    return hashlib.sha256(Path(path).read_bytes().replace(CRLF, LF)).hexdigest()


def run(*args):
    r = subprocess.run([CLI, *map(str, args)], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f'kicad-cli {args[:3]} failed:\n{r.stdout}\n{r.stderr}')
    return r.stdout


def gate(tmp):
    report = tmp / 'drc.json'
    subprocess.run([CLI, 'pcb', 'drc', '--schematic-parity', '--severity-error', '--format', 'json',
                    '-o', str(report), str(PCB)], capture_output=True, text=True)
    d = json.loads(report.read_text(encoding='utf-8'))
    counts = {k: len(d.get(k, [])) for k in ('violations', 'unconnected_items', 'schematic_parity')}
    if any(counts.values()):
        raise SystemExit(f'DRC gate failed {counts}; nothing plotted')
    return counts


def write_zip(path, files):
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, data in files.items():
            info = zipfile.ZipInfo(name, STAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, data)


def grouped_bom():
    rows = list(csv.DictReader((A06 / 'bom' / 'bom-a06-review.csv').open(encoding='utf-8', newline='')))
    groups = OrderedDict()
    for r in rows:
        if r['In_BOM'] != 'yes':
            continue
        key = (r['Proposed_MPN'], r['Value'], r['Footprint'], r['DNP'])
        groups.setdefault(key, []).append(r['Reference'])
    out = [['Qty', 'References', 'Value', 'Footprint', 'Candidate_MPN', 'Fit']]
    for (mpn, value, fp, dnp), refs in groups.items():
        out.append([len(refs), ' '.join(refs), value, fp.split(':')[1], mpn, 'DNP' if dnp == 'yes' else 'fit'])
    lines = []
    for row in out:
        lines.append(','.join('"' + str(c).replace('"', '""') + '"' if ',' in str(c) or ' ' in str(c) else str(c)
                              for c in row))
    return ('\n'.join(lines) + '\n').encode('utf-8')


POLARITY = """NEURONIC A0.6 HAND-ASSEMBLY POLARITY AND ORIENTATION NOTES
Bench prototype. No body connection. Verify every item under magnification.

U1, U6  ADS1299-6PAG TQFP-64: pin 1 dot to the silkscreen pin-1 mark (top-left).
C24, C124  KEMET T491B 100 uF tantalum: + (band) to VCAP1, pad 1 (chamfered).
D10  SS14 SMA: cathode band to pad 1 (VBAT_DIODE side).
D1-D9, D11-D14, D16  BAV199 SOT-23: pin 1 GND, pin 2 rail, pin 3 node (KiCad footprint pin 1 mark).
D15  BAT54 SOT-23: pin 1 anode (R73 side), pin 2 n.c., pin 3 cathode (J17.1).
U2, U3  TPS7A24 SOT-23-5 (DBV): pin 1 mark to F.Fab pin 1.
U4, U5, U7  TXU0304PWR TSSOP-14: pin 1 to F.Fab pin 1 (footprints rotated 180 deg).
U8  SN74LVC1G17DBVR SOT-23-5: pin 1 mark to F.Fab pin 1.
Y1  SiT8008 5032: pin 1 (OE) bottom-left as drawn; dot on the package to pin 1.
J11  Wurth 61301421121 2x7 box header: key notch toward pad 2; pad 2 isolated (keyed, unwired).
J12, J17  JST XH: latch side toward the board outline as on the silkscreen; J17 BENCH ONLY.
R72  DNP (fallback clock option). TP1-TP6 are bare pads.
C15  DNP at first assembly (crossed out on the drawing, absent from the placement file): the
     routed-copper estimate is -4.3 pF (validation/routing-checks-a06.json). Keep the 10 pF part
     as trim stock; bench plan section 7 decides C15 (and C9 if needed).
Assembly-top.pdf: page 1 whole board, pages 2-5 enlarged detail views (U1, U6, supplies and
     host buffers, clock and marker). Black dot = pin 1.
"""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='neuronic-a06-fab-') as t:
        tmp = Path(t)
        counts = gate(tmp)
        cam = tmp / 'cam'; cam.mkdir()
        # --no-protel-ext: KiCad 10 otherwise names plots .gtl/.g2/... and they would be skipped below.
        run('pcb', 'export', 'gerbers', '--layers', ','.join(LAYERS), '--subtract-soldermask', '--no-protel-ext',
            '-o', str(cam) + '/', str(PCB))
        run('pcb', 'export', 'drill', '--format', 'excellon', '--excellon-separate-th', '--excellon-units', 'mm',
            '--excellon-zeros-format', 'decimal', '--drill-origin', 'absolute', '-o', str(cam) + '/', str(PCB))
        files = {p.name: p.read_bytes() for p in sorted(cam.iterdir()) if p.suffix in {'.gbr', '.drl'}}
        if len(files) != len(LAYERS) + 2:
            raise SystemExit(f'Expected {len(LAYERS)} Gerbers and 2 drill files, got {sorted(files)}')
        notes = (OUT / 'Shop-notes.txt')
        if not notes.exists():
            raise SystemExit('Write hardware-a0.6/fabrication/A0.6/Shop-notes.txt first')
        files['Shop-notes.txt'] = notes.read_bytes()
        bare = OUT / 'Neuronic-A0.6-bare-board-review.zip'
        write_zip(bare, files)
        pos = tmp / 'pos.csv'
        run('pcb', 'export', 'pos', '--format', 'csv', '--units', 'mm', '--side', 'front', '--exclude-dnp',
            '-o', str(pos), str(PCB))
        # Review L-04: enlarged, black-on-white drawing with detail pages; KiCad's plot kept as a cross-check.
        drawing, geometry = tmp / 'Assembly-top.pdf', tmp / 'assembly.json'
        tool = A06 / 'tools' / 'assembly_drawing_a06.py'
        subprocess.run([KICAD_PY, str(tool), 'dump', str(geometry)], check=True, capture_output=True)
        subprocess.run([sys.executable, str(tool), 'plot', str(geometry), str(drawing)], check=True, capture_output=True)
        kicad_fab = tmp / 'Assembly-top-kicad-fab.pdf'
        run('pcb', 'export', 'pdf', '--mode-single', '--layers', 'F.Fab,F.Silkscreen,Edge.Cuts', '--include-border-title',
            '--black-and-white', '--scale', '0', '--sketch-pads-on-fab-layers', '--crossout-DNP-footprints-on-fab-layers',
            '-o', str(kicad_fab), str(PCB))
        assembly = {'Placement-top.csv': pos.read_bytes(), 'BOM-grouped.csv': grouped_bom(),
                    'BOM-by-reference.csv': (A06 / 'bom' / 'bom-a06-review.csv').read_bytes(),
                    'Assembly-top.pdf': drawing.read_bytes(), 'Assembly-top-kicad-fab.pdf': kicad_fab.read_bytes(),
                    'Polarity-notes.txt': POLARITY.encode('utf-8')}
        hand = OUT / 'Neuronic-A0.6-hand-assembly.zip'
        write_zip(hand, assembly)
        sources = sorted(p for p in KICAD.glob('*') if p.suffix in {'.kicad_pcb', '.kicad_sch', '.kicad_pro'})
        manifest = {
            'revision': 'A0.6', 'tool': run('version').strip(), 'drc_gate': counts,
            'source_sha256': {p.relative_to(ROOT).as_posix(): sha_text(p) for p in sources},
            'source_hash_convention': 'SHA-256 of each source file with CRLF line ends folded to LF, which is '
                                      'the Git blob content; independent of checkout line endings (review R-04). '
                                      'Archive, CAM and assembly hashes are of the exact bytes.',
            'archives': {bare.name: sha(bare), hand.name: sha(hand)},
            'cam_files': {name: hashlib.sha256(data).hexdigest() for name, data in files.items()},
            'assembly_files': {name: hashlib.sha256(data).hexdigest() for name, data in assembly.items()},
            'note': 'Engineering review candidate. Not submitted to any fabricator. Gerber dates differ per plot; '
                    'compare hashes only against this manifest.',
        }
        (OUT / 'manifest.json').write_text(json.dumps(manifest, indent=1) + '\n', encoding='utf-8', newline='\n')
    print(f'Wrote {bare.name} ({len(files)} files), {hand.name} ({len(assembly)} files) and manifest.json')


if __name__ == '__main__':
    sys.exit(main())
