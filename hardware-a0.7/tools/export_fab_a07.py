#!/usr/bin/env python3
"""Plot the A0.7 fabrication candidate into hardware-a0.7/fabrication/A0.7 (prompt M5).

Uses kicad-cli, plus KiCad's Python (read-only) and matplotlib for the per-slot assembly
drawing; never writes the board. Produces:
  Neuronic-A0.7-bare-board-review.zip  9 X2 Gerbers, Gerber job file (.gbrjob),
                                       PTH/NPTH Excellon (mm), Shop-notes.txt
  Neuronic-A0.7-hand-assembly.zip      3 slot placement CSVs, 3 slot BOMs + purchasing BOM,
                                       15-page per-slot Assembly-top.pdf (final, MR-02 checked),
                                       KiCad F.Fab plot, Polarity-notes.txt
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

A07 = Path(__file__).resolve().parents[1]
ROOT = A07.parent
KICAD = A07 / 'kicad'
PCB = KICAD / 'neuronic_a07.kicad_pcb'
OUT = A07 / 'fabrication' / 'A0.7'
CLI = 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe'
LAYERS = ['F.Cu', 'In1.Cu', 'In2.Cu', 'B.Cu', 'F.Mask', 'B.Mask', 'F.Silkscreen', 'B.Silkscreen', 'Edge.Cuts']
EXPECTED_CAM = {f'neuronic_a07-{l.replace(".", "_")}.gbr' for l in LAYERS} | {
    'neuronic_a07-job.gbrjob', 'neuronic_a07-PTH.drl', 'neuronic_a07-NPTH.drl', 'Shop-notes.txt',
}
STAMP = (2026, 12, 9, 0, 0, 0)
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
    p = subprocess.run([sys.executable, str(A07 / 'tools' / 'check_drc_a07.py')],
                       cwd=str(ROOT), capture_output=True, text=True, encoding='utf-8', errors='replace')
    if p.returncode != 0:
        raise SystemExit(f'DRC gate failed; nothing plotted:\n{p.stdout}\n{p.stderr}')
    return json.loads((A07 / 'validation' / 'drc-a07.json').read_text(encoding='utf-8'))


def write_zip(path, files):
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(name, STAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, data)


POLARITY = """NEURONIC A0.7 HAND-ASSEMBLY POLARITY, VARIANT AND ORIENTATION NOTES
Bench prototype. No body connection. Verify every item under magnification.
V-08 STOP CONDITION (architecture 3.1, 13): BEFORE ASSEMBLING ANY REAL BOARD,
qualify hand soldering of Samtec ESQ-112-13-G-D / ESQ-106-13-G-D on a spare bare
board using the intended alloy and iron. Record iron temperature and dwell; pass
requires zero insulator deformation, clean tail alignment in the alignment gauge,
mechanical retention, and electrical continuity after 5 mate/unmate cycles.
SOLDER J18 AND J19 LAST WITH THE ALIGNMENT JIG (architecture 3.5).
STACK ONLY WITH POWER OFF. BASE (SLOT 1) SITS AT THE TOP OF THE STACK.

1. SLOT STRAPS AND CS LINKS (fit per slot; cross-check bom-a07-slot*.csv):
   Slot 1 (base, top of stack): FIT R80 (CS1), R83, R84. DNP R81, R82. Fit ALL + BASE parts.
   Slot 2 (expansion):          FIT R81 (CS2), R84.      DNP R80, R82, R83. Fit ALL parts only.
   Slot 3 (expansion):          FIT R82 (CS3), R83.      DNP R80, R81, R84. Fit ALL parts only.
   Always DNP (all slots):      R58 (BIASINV_OPT), R72 (CLKSEL bench-only fallback), R98 (REF_BUF bypass).
   Fitted deviations from the early prompt DNP list (per M1/M6 dispositions C-07, C-12, §6.2):
     D17 (BAT54, VREFP -> AVDD clamp) and D19 (BAT54, AVDD -> VBAT TPS7A24 clamp) are FITTED on ALL slots.
     C15 (15 pF C0G start; routed model estimate 17.5 pF -> keep 12/15/18/22 pF trim stock for P-02) is FITTED on base.

2. POLARITY AND PIN 1 (all parts are top-side; nothing on bottom side):
   U1        ADS1299-6PAG TQFP-64 (all): pin 1 dot to silkscreen pin-1 mark (top-left).
   U2        TPS7A2450DBVR SOT-23-5 (AVDD, all): pin 1 to F.Fab pin-1 dot.
   U3        TPS7A2433DBVR SOT-23-5 (DVDD, base): pin 1 to F.Fab pin-1 dot.
   U4,U5,U7  TXU0304PWR TSSOP-14 (base): pin 1 to F.Fab pin-1 dot (rotated 180 deg).
   U8        SN74LVC1G17DBVR SOT-23-5 (base): pin 1 to F.Fab pin-1 dot.
   U9        TPS3702CX50DDCR SOT-23-6 (AVDD window monitor, all): pin 1 to F.Fab dot.
   U10, U12  TPS3808G33DBVR / TPS3808G01DBVR SOT-23-6 (base): pin 1 to F.Fab dot (U10 MR_N=STACK_PG, RESET_N=Y1_OE; R101 pull-up).
   U11       OPA376AIDBVR SOT-23-5 (REF buffer, base): pin 1 to F.Fab dot.
   Y1        SiT8008 5032 (base): pin 1 (Y1_OE) bottom-left as drawn; dot on package to pin 1.
   C24       KEMET T491B 100 uF tantalum (all): + band to VCAP1 pad 1 (chamfered).
   D10       SS14 SMA (base): cathode band to pad 1 (VBAT_DIODE side), pad 2 anode (VBAT_FUSED).
   D1-D9,D11-D14,D16  BAV199 SOT-23: pin 1 GND, pin 2 rail, pin 3 node (D9/D14/D16 base only).
   D15       BAT54 SOT-23 (base): pin 1 anode (DVDD_3V3), pin 2 NC, pin 3 cathode (MARK_PU).
   D17       BAT54 SOT-23 (all):  pin 1 anode (VREFP), pin 2 NC, pin 3 cathode (AVDD_5V).
   D18       BAT54 SOT-23 (all):  pin 1 anode (STACK_PG), pin 2 NC, pin 3 cathode (PG_LOCAL).
             NEVER REVERSE D18: verify diode orientation before power-up.
   D19       BAT54 SOT-23 (all):  pin 1 anode (AVDD_5V), pin 2 NC, pin 3 cathode (VBAT).
   F1        MF-MSMF020/33X-2 1812 (base): reflow with hot air or hotplate (Bourns advises against hand iron).
   J11       Wurth 2x7 header (base): pin 2 post removed / socket cavity 2 blocked; clip leads <= 1.5 mm (see V-09).
   J12, J17  JST XH 2-pin (base): latch toward board outline; J17 BENCH ONLY; clip leads <= 1.5 mm.
   SW1       2-pin header (base): clip leads <= 1.5 mm.
   J18, J19  Samtec ESQ-112-13-G-D / ESQ-106-13-G-D (all): QUALIFY V-08 COUPON FIRST; SOLDER LAST WITH ALIGNMENT JIG;
             keep bottom-side solder fillets <= 0.5 mm high (M3 height clearance).
   Assembly-top.pdf: 15 A4 pages (3 slots x 5 pages: whole board + 4 enlarged quadrants).
"""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    drc_info = gate()
    # Ensure BOM and placement files match the saved board before packaging.
    p_bom = subprocess.run([sys.executable, str(A07 / 'tools' / 'bom_variants_a07.py'), '--check'],
                           cwd=str(ROOT), capture_output=True, text=True, encoding='utf-8', errors='replace')
    if p_bom.returncode != 0:
        raise SystemExit(f'BOM/placement check failed before export:\n{p_bom.stdout}\n{p_bom.stderr}')
    with tempfile.TemporaryDirectory(prefix='neuronic-a07-fab-') as t:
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
            raise SystemExit('Write hardware-a0.7/fabrication/A0.7/Shop-notes.txt first')
        files['Shop-notes.txt'] = notes.read_bytes()
        if set(files) != EXPECTED_CAM:
            raise SystemExit(f'CAM file set mismatch (check 13): got {sorted(files)}, expected {sorted(EXPECTED_CAM)}')
        bare = OUT / 'Neuronic-A0.7-bare-board-review.zip'
        write_zip(bare, files)

        # Final 15-page per-slot assembly drawing (check 10 + MR-02 scale/text checks)
        drawing = tmp / 'Assembly-top.pdf'
        p_asm = subprocess.run([sys.executable, str(A07 / 'tools' / 'assembly_drawing_a07.py'), '--final', str(drawing)],
                               cwd=str(ROOT), capture_output=True, text=True, encoding='utf-8', errors='replace')
        if p_asm.returncode != 0:
            raise SystemExit(f'Final assembly drawing failed:\n{p_asm.stdout}\n{p_asm.stderr}')
        kicad_fab = tmp / 'Assembly-top-kicad-fab.pdf'
        run('pcb', 'export', 'pdf', '--mode-single', '--layers', 'F.Fab,F.Silkscreen,Edge.Cuts',
            '--include-border-title', '--black-and-white', '--scale', '0', '--sketch-pads-on-fab-layers',
            '--crossout-DNP-footprints-on-fab-layers', '-o', str(kicad_fab), str(PCB))
        bom_dir = A07 / 'bom'
        assembly = {
            'BOM-slot1-base.csv': (bom_dir / 'bom-a07-slot1-base.csv').read_bytes(),
            'BOM-slot2.csv': (bom_dir / 'bom-a07-slot2.csv').read_bytes(),
            'BOM-slot3.csv': (bom_dir / 'bom-a07-slot3.csv').read_bytes(),
            'BOM-purchasing.csv': (bom_dir / 'bom-a07-purchasing.csv').read_bytes(),
            'Placement-slot1.csv': (bom_dir / 'pos-a07-slot1.csv').read_bytes(),
            'Placement-slot2.csv': (bom_dir / 'pos-a07-slot2.csv').read_bytes(),
            'Placement-slot3.csv': (bom_dir / 'pos-a07-slot3.csv').read_bytes(),
            'Assembly-top.pdf': drawing.read_bytes(),
            'Assembly-top-kicad-fab.pdf': kicad_fab.read_bytes(),
            'Polarity-notes.txt': POLARITY.encode('utf-8'),
        }
        hand = OUT / 'Neuronic-A0.7-hand-assembly.zip'
        write_zip(hand, assembly)

        sources = sorted(p for p in KICAD.glob('*') if p.suffix in {'.kicad_pcb', '.kicad_sch', '.kicad_pro'})
        sources += [A07 / 'design-a07.json', A07 / 'parts-a07.json']
        manifest = {
            'revision': 'A0.7',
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
            'open_release_gates': ['V-07'],
            'fabrication_verdict': 'NO-GO',
            'status': 'NOT RELEASED FOR FABRICATION: hold pending V-07 plug-grip caliper check (and V-08 ESQ coupon before first assembly).',
            'note': 'Engineering review candidate. Not submitted to any fabricator. Fabrication verdict '
                    'remains NO-GO while V-07 (plug grip) is open.',
        }
        (OUT / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(f'export_fab PASS: wrote {bare.name} ({len(files)} files), {hand.name} ({len(assembly)} files) and manifest.json')
    return 0


if __name__ == '__main__':
    sys.exit(main())
