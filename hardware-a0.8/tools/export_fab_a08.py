#!/usr/bin/env python3
"""Plot the A0.8 fabrication candidate into hardware-a0.8/fabrication/A0.8 (prompt M5).

Uses kicad-cli, plus KiCad's Python (read-only) and matplotlib for the per-slot assembly
drawing; never writes the board. Produces:
  Neuronic-A0.8-bare-board-review.zip  9 X2 Gerbers, Gerber job file (.gbrjob),
                                       PTH/NPTH Excellon (mm), Shop-notes.txt
  Neuronic-A0.8-hand-assembly.zip      3 slot placement CSVs, 3 slot BOMs + purchasing BOM,
                                       per-slot Assembly-per-slot.pdf (top and bottom),
                                       location reference, Polarity-notes.txt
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
STAMP = (2026, 12, 20, 0, 0, 0)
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
    labels = {'SLOT1': 'Base', 'SLOT2': 'Expansion', 'SOLO': 'Standalone'}
    recipes = '\n'.join(f'   {labels[slot]} link population: {", ".join(refs)}.'
                        for slot, refs in assembly_links().items())
    return f"""NEURONIC A0.8 PRE-FAB HAND ASSEMBLY
Use dummy signals. Electrodes stay off people.
V-08: qualify the iron and alloy on the extra short ESQ-106-13-G-D fitted
to a spare board. Check deformation, tail alignment, retention and continuity
over five power-off mates. Inspect both fitted connector lengths and verify
their mating depth, alignment and continuity on the real stack.
Solder J18 and J19 last with the alignment jig. Stack with power off.
Put the base at the top. Use exclusively boards from this candidate.

1. SLOT LINKS
{recipes}
   Fit exactly one select link and use the per-slot BOM for every position.
   R58, R72 and R98 stay empty. R113 fits on the standalone base only.
   Verify the base 01 and expansion 10 IDs and the selected population
   against readback. The all-positions PDF is a location reference only.
   RC2 damping resistors: R144/R145 are 0805 82R (B.Cu, RC0805FR-0782RL);
   R146, R147, R149 are 0603 82R (F.Cu, RC0603FR-0782RL); R148 is 0603 120R
   (F.Cu, RC0603FR-07120RL); R150 is 0603 73R2 (F.Cu, RC0603FR-0773R2L); R151
   is 0603 47R (F.Cu, RC0603FR-0747RL). Keep the 0805 82R, 0603 82R, and 0603
   120R bags strictly separate (R148 is the sole 0603 120R). Solder F.Cu 0603
   R146-R151 before B.Cu U14/R145 and before tall THT J11; use a fine-tip iron
   and avoid hot air on R146-R150 once B.Cu is populated.

2. POLARITY AND PROCESS
   Follow the pin-1 dots on the top and flipped bottom views.
   U1 is ADS1299-6PAG. U2 is the 5 V regulator and U3 the 3.3 V regulator.
   Fit U2 and U3 on every slot. Verify marks against the BOM before soldering.
   Y1 is SiT8008BIF11-33E-2.048000G, 2520. Pin 1 OE is lower left on the top
   view, adjacent to the silk mark. Pin 2 is ground, 3 is output and 4 is DVDD.
   Fit once on the base. Inspect the 2520 joints on a process coupon.
   U10 is the adjustable TPS3808G01DBVR. Fit TXU0204PWR at U7.
   U13 and U17 are on the bottom. U17 is the TSSOP REF switch.
   C24 tantalum positive band faces VCAP1, pad 1.
   D10 pad 1 is its cathode. D19-D22 cathodes are pad 1. Match the top band.
   BAT54 D15, D17, D23 have anode pad 1, cathode pad 3 and pad 2 open.
   BAV199 input clamps have a different pin map. Keep the bags separate.
   Qualify F1 using the spare fuse before making the first assembly.
   Clip J11, J12, J17 and SW1 underside leads to 1.5 mm maximum.
   Keep the ESQ mating-tail fillets at or below 0.3 mm where practicable.
   Power J12 from the protected keyed pack branch. Leave J17 open for initial tests.
   J11 pin 2 is unwired. Pin 11 takes 3.3 V from the S3-Zero and pin 14 is
   expansion DRDY to GPIO15. TP10 is the 3.3 V host-ready signal.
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
        drawing = tmp / 'Assembly-per-slot.pdf'
        p_asm = subprocess.run([sys.executable, str(A08 / 'tools' / 'assembly_drawing_a08.py'), '--final', str(drawing)],
                               cwd=str(ROOT), capture_output=True, text=True, encoding='utf-8', errors='replace')
        if p_asm.returncode != 0:
            raise SystemExit(f'Final assembly drawing failed:\n{p_asm.stdout}\n{p_asm.stderr}')
        locations = tmp / 'Location-reference.pdf'
        subprocess.run([sys.executable, str(A08 / 'tools' / 'assembly_drawing_a08.py'),
                        '--locations', str(locations)], cwd=ROOT, check=True)
        bom_dir = A08 / 'bom'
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
            'Polarity-notes.txt': polarity_notes().encode('utf-8'),
        }
        for path in (drawing, locations):
            (A08 / 'validation' / path.name).write_bytes(path.read_bytes())
        hand = OUT / 'Neuronic-A0.8-hand-assembly.zip'
        write_zip(bare, files)
        write_zip(hand, assembly)

        sources = sorted(p for p in KICAD.glob('*') if p.suffix in {'.kicad_pcb', '.kicad_sch', '.kicad_pro'})
        sources += [A08 / 'design-a08.json', A08 / 'parts-a08.json']
        manifest = {
            'revision': 'A0.8 RC2 pre-fab',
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
            'status': 'ORDER HOLD / NO-GO pending V-08, V-09/USB-01, V-10, P-03/P-05/P-09 qualification, production-file CAM approval, and renewed GB-004 provenance for any future release.',
            'note': 'Engineering review candidate (Phase 3A, Phase 2D board with R148=120R, JLC04161H-7628 stackup). Not submitted to any fabricator. Fabrication verdict remains NO-GO.',
        }
        (OUT / 'manifest.json').write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
    print(f'export_fab PASS: wrote {bare.name} ({len(files)} files), {hand.name} ({len(assembly)} files) and manifest.json')
    return 0


if __name__ == '__main__':
    sys.exit(main())
