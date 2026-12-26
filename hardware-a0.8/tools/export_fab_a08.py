#!/usr/bin/env python3
"""Plot the A0.8 RC3.1 review candidate into hardware-a0.8/fabrication/A0.8.

Uses kicad-cli, plus KiCad's Python (read-only) and matplotlib for the assembly drawings; never
writes the board. Produces two held review archives:
  Neuronic-A0.8-bare-board-review.zip  9 X2 Gerbers, Gerber job file (.gbrjob),
                                       PTH/NPTH Excellon (mm), Shop-notes.txt
  Neuronic-A0.8-hand-assembly.zip      3 slot placement CSVs, 3 slot BOMs + purchasing BOM,
                                       Assembly-per-slot.pdf (top and bottom), location reference,
                                       Build-sheets.pdf, 2 stage lists, 2 meter lists, Polarity-notes.txt
  manifest.json                        LF-normalised source SHA-256 (check 12), archive and
                                       per-file SHA-256

Refuses to plot unless full schematic-parity DRC passes with 0 errors, 0 warnings, 0 exclusions,
0 unconnected and 0 parity (as saved and refilled). Not an order: nothing is uploaded anywhere.
"""
import hashlib
import json
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from a08_common import assembly_links

A08 = Path(__file__).resolve().parents[1]
ROOT = A08.parent
KICAD = A08 / 'kicad'
PCB = KICAD / 'neuronic_a08.kicad_pcb'
OUT = A08 / 'fabrication' / 'A0.8'
CLI = 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe'
LAYERS = ['F.Cu', 'In1.Cu', 'In2.Cu', 'B.Cu', 'F.Mask', 'B.Mask', 'F.Silkscreen', 'B.Silkscreen', 'Edge.Cuts']
EXPECTED_CAM = {f'neuronic_a08-{l.replace(".", "_")}.gbr' for l in LAYERS} | {
    'neuronic_a08-job.gbrjob', 'neuronic_a08-PTH.drl', 'neuronic_a08-NPTH.drl', 'Shop-notes.txt',
}
STAMP = (2026, 12, 23, 0, 0, 0)
JSON_SOURCES = ('design', 'parts', 'interface', 'mechanics', 'assembly')
CRLF, LF = bytes((13, 10)), bytes((10,))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def sha_text(path):
    # Check 12 (review R-04): hash text sources as Git stores them (CRLF folded to LF).
    return hashlib.sha256(Path(path).read_bytes().replace(CRLF, LF)).hexdigest()


def run(*args):
    r = subprocess.run([CLI, *map(str, args)], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode != 0:
        raise RuntimeError(f'kicad-cli {args[:3]} failed:\n{r.stdout}\n{r.stderr}')
    return r.stdout


def gate():
    p = subprocess.run([sys.executable, str(A08 / 'tools' / 'check_drc_a08.py')],
                       cwd=str(ROOT), capture_output=True, text=True, encoding='utf-8', errors='replace')
    if p.returncode != 0:
        raise SystemExit(f'DRC gate failed; nothing plotted:\n{p.stdout}\n{p.stderr}')
    return json.loads((A08 / 'validation' / 'drc-a08.json').read_text(encoding='utf-8'))


def write_zip(path, files):
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(name, STAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, data)


def polarity_notes():
    links = {slot: ', '.join(refs) for slot, refs in assembly_links().items()}
    if links['SLOT1'] != links['SOLO']:
        raise SystemExit('The base in the stack and the base used alone must have the same links')
    return f"""NEURONIC A0.8 RC3.1 HAND ASSEMBLY NOTES
ORDER HOLD / NO-GO. Bench prototype. Use dummy signals. Electrodes stay off people.
Work from Build-sheets.pdf, one stage after the other. Stage lists and meter
limits are in the CSV files of this archive. The full guide is
hardware-a0.8/ASSEMBLY.md in the project.

1. WHICH BUILD
   Base, top of the stack: {links['SLOT1']}.
   Expansion, below the base: {links['SLOT2']}.
   Base used alone: the same parts as the base. Plug a wire from J18.5 to J18.8,
   away from the VBAT pins 1 and 2. Take it out before stacking. With the wire
   left in, the expansion cannot start.
   Never fit J17, R58, R72, R98 or R113 on any board.
   Fit exactly one chip select link: R80 on the base or R81 on the expansion.
   Location-reference.pdf shows every position, not what to fit.

2. PARTS THAT LOOK ALIKE
   U2 (5 V) is marked 1XGF, U3 (3.3 V) is marked 1XHF.
   U23 must be marked 25921A. A part marked 25921L latches off and is wrong.
   R158 is 95.3 kohm (RC0805FR-0795K3L), not 95.3 ohm. R166 is 2.4 Mohm.
   C119 is 47 nF and C120, above R157, is 4.7 nF. Never swap them, and never
   fit 47 nF at C120.
   82 ohm comes in two sizes: R144, R145 and R153 are 0805, R146, R147 and R149
   are 0603. R148 is the only 120 ohm part, R150 is 73.2 ohm, R151 is 47 ohm.
   J18 and J19: SSQ-112-03-G-D and SSQ-106-03-G-D (long tails) on the base,
   SSQ-112-01-G-D and SSQ-106-01-G-D (short tails) on the expansion.
   BAV199 and BAT54 look the same. Ceramic capacitors carry no marking: measure
   one from every strip before soldering.

3. POLARITY AND PIN 1
   U1, U9, U10 and U23 have pin 1 upper left on the top side.
   U4, U5 and U7 have pin 1 lower right on the top side.
   Seen from the underside, U14, U17 and U21 have pin 1 upper left and U13 has
   pin 1 lower right, at the filled triangle.
   Y1 pin 1 (OE) is lower left at the filled triangle. Y1 is on the base only.
   C24: the band is plus. It goes to pad 1, at the printed +.
   D10 pad 1 is its cathode. D19-D22 cathodes are pad 1. Match the band.
   BAT54 (D15, D17, D23): anode pad 1, cathode pad 3, pad 2 open.
   J11: the notch faces left, at the printed notch. Pull post 2 out first.

4. STACK SOCKETS, GATE V-08
   Dry-fit all four sockets in bare boards without force before anything is
   soldered. Solder J18 and J19 last. Hold the long pins of the base straight
   with a spare bare board. Keep solder and flux off the outer 6 mm of the pins.
   Never trim the tails of J18 or J19. After soldering, mate and separate the
   unpowered stack five times and check all 36 contacts.
   Clip the tails of J11, J12, SW1, F1, TP1, TP10 and TP16 to 1.5 mm, on the
   expansion also the tail of the extra pin in hole 2 of SW1.

5. SUPPLY
   J12 takes 8 to 9 V from a floating, current-limited bench supply: pin 1 is
   plus, pin 2 is minus. No battery. The controller carrier has its own supply.
   Stack, connect and move SW1 only with both supplies off.
   Fit U1 only after the interruption tests of the power section have passed.
"""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    drc_info = gate()
    # Ensure BOM and placement files match the saved board before packaging.
    p_bom = subprocess.run([sys.executable, str(A08 / 'tools' / 'bom_variants_a08.py'), '--check'],
                           cwd=str(ROOT), capture_output=True, text=True, encoding='utf-8', errors='replace')
    if p_bom.returncode != 0:
        raise SystemExit(f'BOM/placement check failed before export:\n{p_bom.stdout}\n{p_bom.stderr}')
    with tempfile.TemporaryDirectory(dir=A08, prefix='neuronic-a08-fab-') as t:
        tmp = Path(t)
        cam = tmp / 'cam'
        cam.mkdir()
        # Check 13: --no-protel-ext and generate .gbrjob; assert exact file set and layer list.
        run('pcb', 'export', 'gerbers', '--layers', ','.join(LAYERS), '--subtract-soldermask',
            '--no-protel-ext', '-o', str(cam) + '/', str(PCB))
        run('pcb', 'export', 'drill', '--format', 'excellon', '--excellon-separate-th', '--excellon-units', 'mm',
            '--excellon-zeros-format', 'decimal', '--drill-origin', 'absolute', '-o', str(cam) + '/', str(PCB))
        files = {p.name: p.read_bytes() for p in sorted(cam.iterdir()) if p.suffix in {'.gbr', '.drl', '.gbrjob'}}
        notes = OUT / 'Shop-notes.txt'
        if not notes.exists():
            raise SystemExit('Write hardware-a0.8/fabrication/A0.8/Shop-notes.txt first')
        files['Shop-notes.txt'] = notes.read_bytes()
        if set(files) != EXPECTED_CAM:
            raise SystemExit(f'CAM file set mismatch (check 13): got {sorted(files)}, expected {sorted(EXPECTED_CAM)}')
        bare = OUT / 'Neuronic-A0.8-bare-board-review.zip'

        # Per-slot top and bottom views with the same FIT/DNP data as the BOM
        lists = subprocess.run([sys.executable, str(A08 / 'tools' / 'assembly_data_a08.py'), '--check'],
                               cwd=str(ROOT), capture_output=True, text=True, encoding='utf-8', errors='replace')
        if lists.returncode != 0:
            raise SystemExit(f'Assembly list check failed before export:\n{lists.stdout}\n{lists.stderr}')
        drawing = tmp / 'Assembly-per-slot.pdf'
        p_asm = subprocess.run([sys.executable, str(A08 / 'tools' / 'assembly_drawing_a08.py'), '--final', str(drawing)],
                               cwd=str(ROOT), capture_output=True, text=True, encoding='utf-8', errors='replace')
        if p_asm.returncode != 0:
            raise SystemExit(f'Final assembly drawing failed:\n{p_asm.stdout}\n{p_asm.stderr}')
        locations = tmp / 'Location-reference.pdf'
        subprocess.run([sys.executable, str(A08 / 'tools' / 'assembly_drawing_a08.py'),
                        '--locations', str(locations)], cwd=ROOT, check=True)
        sheets = tmp / 'Build-sheets.pdf'
        subprocess.run([sys.executable, str(A08 / 'tools' / 'build_sheets_a08.py'), str(sheets)], cwd=ROOT, check=True)
        bom_dir, asm_dir = A08 / 'bom', A08 / 'assembly'
        assembly = {
            'BOM-slot1-base.csv': (bom_dir / 'bom-a08-slot1-base.csv').read_bytes(),
            'BOM-slot2.csv': (bom_dir / 'bom-a08-slot2.csv').read_bytes(),
            'BOM-standalone.csv': (bom_dir / 'bom-a08-standalone.csv').read_bytes(),
            'BOM-purchasing.csv': (bom_dir / 'bom-a08-purchasing.csv').read_bytes(),
            'Placement-slot1.csv': (bom_dir / 'pos-a08-slot1.csv').read_bytes(),
            'Placement-slot2.csv': (bom_dir / 'pos-a08-slot2.csv').read_bytes(),
            'Placement-standalone.csv': (bom_dir / 'pos-a08-solo.csv').read_bytes(),
            drawing.name: drawing.read_bytes(),
            locations.name: locations.read_bytes(),
            sheets.name: sheets.read_bytes(),
            'Stages-base.csv': (asm_dir / 'stages-a08-base.csv').read_bytes(),
            'Stages-expansion.csv': (asm_dir / 'stages-a08-expansion.csv').read_bytes(),
            'Meter-readings.csv': (asm_dir / 'readings-a08.csv').read_bytes(),
            'Resistor-readings.csv': (asm_dir / 'resistors-a08.csv').read_bytes(),
            'Polarity-notes.txt': polarity_notes().encode('utf-8'),
        }
        for path in (drawing, locations):
            (A08 / 'validation' / path.name).write_bytes(path.read_bytes())
        (asm_dir / sheets.name).write_bytes(sheets.read_bytes())
        hand = OUT / 'Neuronic-A0.8-hand-assembly.zip'
        write_zip(bare, files)
        write_zip(hand, assembly)

        # Every input the board and the lists come from: board, project, all sheets, libraries, data files.
        sources = sorted(p for p in KICAD.glob('*') if p.suffix in {'.kicad_pcb', '.kicad_sch', '.kicad_pro', '.kicad_sym'})
        sources += [KICAD / 'fp-lib-table', KICAD / 'sym-lib-table', *sorted((KICAD / 'Neuronic.pretty').glob('*.kicad_mod'))]
        sources += [A08 / f'{name}-a08.json' for name in JSON_SOURCES]
        manifest = {
            'revision': 'A0.8 RC3.1 review candidate, held',
            'rc2_commit': 'e8ec30a2cc7637168880a8a14cc9b98072c70aae',
            'rc2_pcb_sha256': '1365bfedbf29f49879dfc4fe4e62c9782c2524782c26dff8b3740b6e6f6dd529',
            'rc3_commit': '2073edd6edfefd62b0d27f696812aa817253902f',
            'rc3_pcb_sha256': '684648c8045425027da2647f8def2642aba2abeae28e38a37343a43f05afb6ee',
            'baseline': '9248e4ffb870bda6a9f56426a7d55086bb69d47c',
            'saved_a07_pcb_sha256': 'c1a52891d954868db3de07a4ae4deaf2bd387a4e2c2626c8358b5c2d2a10303c',
            'pcb_exact_sha256': sha(PCB),
            'tool': run('version').strip(),
            'drc_gate': {k: v['counts'] for k, v in drc_info.items() if k in ('as saved', 'zones refilled')},
            'gerber_layers': LAYERS,
            'expected_cam_file_count': len(EXPECTED_CAM),
            'source_sha256': {p.relative_to(ROOT).as_posix(): sha_text(p) for p in sources},
            'source_hash_convention': 'SHA-256 of each text source file with CRLF folded to LF, matching '
                                      'Git blob content (check 12 / review R-04). Archive, CAM and assembly '
                                      'hashes are of the exact bytes.',
            'archives': {bare.name: sha(bare), hand.name: sha(hand)},
            'cam_files': {name: hashlib.sha256(data).hexdigest() for name, data in sorted(files.items())},
            'assembly_files': {name: hashlib.sha256(data).hexdigest() for name, data in sorted(assembly.items())},
            'assembly_drawing_summary': p_asm.stdout.strip().splitlines()[-1],
            'open_release_gates': [
                'V-08',
                'V-09/USB-01',
                'V-10',
                'Production-file approval',
                'P-03/P-05/P-09 qualification',
                'F-01 supply interruption tests before U1',
            ],
            'closed_release_gates': {
                'V-07': {
                    'status': 'CLOSED — OWNER-CONFIRMED COMPATIBILITY',
                    'independent_physical_measurement': False,
                    'retained_requirements': [
                        'incoming_inspection',
                        'jack_mounting',
                        'soldering',
                        'tab_isolation',
                        'assembled_board_fit',
                    ],
                    'note': (
                        'Owner-confirmed compatibility for Sinelink 81000000040 / 850002-05 jack and '
                        'H88222-1.5 leads; no independent physical measurements claimed. Incoming inspection, '
                        'jack mounting, soldering, tab isolation, and assembled-board fit remain mandatory.'
                    ),
                },
            },
            'fabrication_verdict': 'NO-GO',
            'status': 'ORDER HOLD / NO-GO pending V-08, V-09/USB-01, V-10, P-03/P-05/P-09 qualification, F-01 supply interruption tests, production-file CAM approval, and renewed GB-004 provenance for any future release.',
            'note': 'RC3.1 engineering candidate from Phase 4A: RC3 plus C120. Two populations of one board, JLC04161H-7628 stackup. Not submitted to any fabricator. Nothing is measured. Fabrication verdict remains NO-GO.',
        }
        (OUT / 'manifest.json').write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
    print(f'export_fab PASS: wrote {bare.name} ({len(files)} files), {hand.name} ({len(assembly)} files) and manifest.json')
    return 0


if __name__ == '__main__':
    sys.exit(main())
