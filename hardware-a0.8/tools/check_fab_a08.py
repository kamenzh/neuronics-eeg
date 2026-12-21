#!/usr/bin/env python3
"""Verify the A0.8 M5 fabrication outputs (prompt M5; checks 9, 10, 12, 13, Gerber re-read, via-mask).

Checks:
  - Check 12: manifest.json LF-normalised source SHA-256 matches disk (LF-folded) and `git show`
    blob content for every unmodified tracked source (GB-004: exact 11-file set, no skipped git
    checks); archive and inner-file hashes match bytes.
  - Release gate (F-01, Phase 2D owner decision): require fabrication_verdict == 'NO-GO', require
    Shop-notes.txt ORDER HOLD, require all remaining open gates (V-08, V-09/USB-01, V-10,
    Production-file approval, P-03/P-05/P-09 qualification), reject stale V-07 in open_release_gates,
    and require closed_release_gates['V-07'] to record CLOSED — OWNER-CONFIRMED COMPATIBILITY with
    independent_physical_measurement=false and all 5 retained physical requirements.
  - Check 13: bare-board zip contains the exact 9 X2 Gerbers, .gbrjob, PTH/NPTH drills and
    Shop-notes.txt (13 files). Every Gerber and drill is re-read with Gerbonara (in the scratch
    venv via `python -I`), verifying outline dimensions (94 x 100 mm), 4-layer .gbrjob with
    JLC04161H-7628 stackup and ENIG finish (G-006), the complete PTH/NPTH drill-tool
    diameter/count distribution and all 16 plated-slot dimensions (4.20 x 2.10 mm, F-03).
  - CAM-to-PCB binding (F-03): runs a fresh temporary kicad-cli Gerber + Excellon export from
    the saved PCB and asserts exact agreement with every archived Gerber and drill file (ignoring
    only KiCad CreationDate / date header lines).
  - Via-mask CAM cross-check (F-04): runs check_cam_via_mask_a08.py at the full conservative
    0.30 mm radius (0.15 mm drill radius + 0.15 mm clearance) on F_Mask / B_Mask.
  - Checks 9 & 10 + V-08 prerequisite (F-05): hand-assembly zip contains all 3 slot BOMs,
    purchasing BOM, all 3 placement CSVs (matching hardware-a0.8/bom/ byte for byte),
    Polarity-notes.txt, a labelled location reference, and the 21-page top/bottom assembly PDF.

Writes hardware-a0.8/validation/fab-a08.json. Exits non-zero on any FAIL.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

A08 = Path(__file__).resolve().parents[1]
ROOT = A08.parent
PCB = A08 / 'kicad' / 'neuronic_a08.kicad_pcb'
FAB = A08 / 'fabrication' / 'A0.8'
OUT = A08 / 'validation' / 'fab-a08.json'
CLI = 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe'
CAM_PY = os.environ.get('A08_CAM_PY', sys.executable)
LAYERS = ['F.Cu', 'In1.Cu', 'In2.Cu', 'B.Cu', 'F.Mask', 'B.Mask', 'F.Silkscreen', 'B.Silkscreen', 'Edge.Cuts']
EXPECTED_CAM = {f'neuronic_a08-{l.replace(".", "_")}.gbr' for l in LAYERS} | {
    'neuronic_a08-job.gbrjob', 'neuronic_a08-PTH.drl', 'neuronic_a08-NPTH.drl', 'Shop-notes.txt',
}
EXPECTED_ASM = {
    'BOM-slot1-base.csv', 'BOM-slot2.csv', 'BOM-standalone.csv', 'BOM-purchasing.csv',
    'Placement-slot1.csv', 'Placement-slot2.csv', 'Placement-standalone.csv',
    'Assembly-per-slot.pdf', 'Location-reference.pdf', 'Polarity-notes.txt',
}
BOM_MAP = {
    'BOM-slot1-base.csv': 'bom-a08-slot1-base.csv',
    'BOM-slot2.csv': 'bom-a08-slot2.csv',
    'BOM-standalone.csv': 'bom-a08-standalone.csv',
    'BOM-purchasing.csv': 'bom-a08-purchasing.csv',
    'Placement-slot1.csv': 'pos-a08-slot1.csv',
    'Placement-slot2.csv': 'pos-a08-slot2.csv',
    'Placement-standalone.csv': 'pos-a08-solo.csv',
}
# GB-004 (2A): the package must bind exactly these sources and verify each against git show.
EXPECTED_SOURCES = {
    'hardware-a0.8/kicad/guards.kicad_sch', 'hardware-a0.8/kicad/inputs.kicad_sch', 'hardware-a0.8/kicad/interface.kicad_sch',
    'hardware-a0.8/kicad/marker.kicad_sch', 'hardware-a0.8/kicad/neuronic_a08.kicad_pcb', 'hardware-a0.8/kicad/neuronic_a08.kicad_pro',
    'hardware-a0.8/kicad/neuronic_a08.kicad_sch', 'hardware-a0.8/kicad/power.kicad_sch', 'hardware-a0.8/kicad/stack.kicad_sch',
    'hardware-a0.8/design-a08.json', 'hardware-a0.8/parts-a08.json',
}
# Phase 2D owner decision: V-07 closed by owner confirmation (no independent measurement claimed),
# while NO-GO and ORDER HOLD remain strictly in force for all remaining open release gates.
REQUIRED_OPEN_GATES = {
    'V-08', 'V-09/USB-01', 'V-10', 'Production-file approval', 'P-03/P-05/P-09 qualification',
}
V07_CLOSED_STATUS = 'CLOSED — OWNER-CONFIRMED COMPATIBILITY'
V07_RETAINED_REQUIREMENTS = {
    'incoming_inspection', 'jack_mounting', 'soldering', 'tab_isolation', 'assembled_board_fit',
}
EXPECTED_PTH_COMPONENT_ROUND = {'1.00': 4, '1.02': 36, '1.10': 16, '2.10': 8}
EXPECTED_NPTH_ROUND = {'3.20': 4}
EXPECTED_SLOTS = {'count': 16, 'width_mm': 2.10, 'length_mm': 4.20}
CRLF, LF = bytes((13, 10)), bytes((10,))

GERBONARA_READER = r'''
import collections, json, math, sys, warnings
from pathlib import Path
warnings.filterwarnings('ignore')
import pymupdf
from gerbonara import ExcellonFile, GerberFile
from gerbonara.graphic_objects import Flash, Line
from gerbonara.utils import MM

cam_dir, asm_pdf = Path(sys.argv[1]), Path(sys.argv[2])
out = {'gerbers': {}, 'drills': {}, 'pdf': {}}
for g in sorted(cam_dir.glob('*.gbr')):
    gf = GerberFile.open(g)
    bb = gf.bounding_box(unit=MM)
    w = round(bb[1][0] - bb[0][0], 3) if bb else 0.0
    h = round(bb[1][1] - bb[0][1], 3) if bb else 0.0
    out['gerbers'][g.name] = {'objects': len(gf.objects), 'w_mm': w, 'h_mm': h}
for d in sorted(cam_dir.glob('*.drl')):
    ef = ExcellonFile.open(d)
    rounds = collections.Counter()
    slots, locations = [], []
    for o in ef.objects:
        if isinstance(o, Flash):
            dia = o.aperture.diameter if o.unit is None else o.unit.convert_to(MM, o.aperture.diameter)
            rounds[f'{dia:.2f}'] += 1
            if abs(dia - 3.2) < .001:
                locations.append([round(o.unit.convert_to(MM, o.x), 3),
                                  round(o.unit.convert_to(MM, o.y), 3)])
        elif isinstance(o, Line):
            w = o.aperture.diameter if o.unit is None else o.unit.convert_to(MM, o.aperture.diameter)
            x1 = o.x1 if o.unit is None else o.unit.convert_to(MM, o.x1)
            y1 = o.y1 if o.unit is None else o.unit.convert_to(MM, o.y1)
            x2 = o.x2 if o.unit is None else o.unit.convert_to(MM, o.x2)
            y2 = o.y2 if o.unit is None else o.unit.convert_to(MM, o.y2)
            length = math.hypot(x2 - x1, y2 - y1) + w
            slots.append([round(w, 3), round(length, 3), round((x1+x2)/2, 3), round((y1+y2)/2, 3)])
    out['drills'][d.name] = {'objects': len(ef.objects), 'round_by_dia_mm': dict(sorted(rounds.items())),
                             'slots': slots, 'mounting_centers': locations}
doc = pymupdf.open(asm_pdf)
p1 = doc[0].get_text() if len(doc) else ''
location = pymupdf.open(asm_pdf.parent / 'Location-reference.pdf')
out['pdf'] = {'pages': len(doc), 'has_jig_note': 'SOLDER J18/J19 LAST WITH THE JIG' in p1,
              'has_v08_note': 'V-08 STOP' in p1,
              'has_slot_table': all(line in p1 for line in ('Base R80, R83, R114', 'Expansion R81, R82, R84, R106, R107',
                  'Standalone R80, R83, R113, R114')),
              'has_bottom_views': sum('Bottom view, board flipped like a book' in page.get_text() for page in doc) == 6,
              'has_top_views': sum('Top view. Board mm' in page.get_text() for page in doc) == 15,
              'has_fabrication_hold': all('FABRICATION HOLD.' in page.get_text() for page in doc),
              'labelled_location_reference': len(location) == 2 and
                  all('LOCATION REFERENCE ONLY' in page.get_text() for page in location),
              'has_draft': 'M3 DRAFT' in p1}
print(json.dumps(out))
'''


def sha(data):
    return hashlib.sha256(data).hexdigest()


def sha_lf(path):
    return sha(Path(path).read_bytes().replace(CRLF, LF))


def count_cad_vias(pcb_path):
    return len(re.findall(r'(?m)^\s*\(via(?:\s|$)', pcb_path.read_text(encoding='utf-8')))


def strip_cam_timestamps(name, raw_bytes):
    text = raw_bytes.decode('utf-8', errors='replace').replace('\r\n', '\n')
    if name.endswith('.gbrjob'):
        data = json.loads(text)
        if 'Header' in data and 'CreationDate' in data['Header']:
            data['Header']['CreationDate'] = '<STRIPPED>'
        return json.dumps(data, sort_keys=True)
    lines = []
    for line in text.splitlines():
        if (line.startswith('%TF.CreationDate,') or line.startswith('G04 Created by KiCad (')
                or line.startswith('; DRILL file ') or line.startswith('; #@! TF.CreationDate,')):
            continue
        lines.append(line)
    return '\n'.join(lines)


def git_blob_sha(rel):
    st = subprocess.run(['git', '-C', str(ROOT), 'status', '--porcelain', '--', rel],
                        capture_output=True, text=True, encoding='utf-8')
    if st.returncode != 0 or st.stdout.strip():
        return None   # modified, untracked, or non-git; GB-004 check fails closed below
    p = subprocess.run(['git', '--no-replace-objects', '-C', str(ROOT), 'cat-file', 'blob', f'HEAD:{rel}'], capture_output=True)
    return sha(p.stdout.replace(b'\r\n', b'\n')) if p.returncode == 0 else None


def check_gbrjob_stackup(gbrjob):
    """Validate G-006: JLC04161H-7628 4-layer stackup (0.2104/1.065/0.2104, 1oz/0.5oz) and ENIG finish."""
    issues = []
    gs = gbrjob.get('GeneralSpecs', {})
    finish = str(gs.get('Finish') or '')
    if not ('enig' in finish.lower() or 'immersion gold' in finish.lower()):
        issues.append(f'Finish={finish!r} (expected ENIG / Immersion Gold)')
    thickness = gs.get('BoardThickness')
    if not isinstance(thickness, (int, float)) or not (1.50 <= thickness <= 1.70):
        issues.append(f'BoardThickness={thickness!r} (expected 1.50..1.70 mm)')
    stack = gbrjob.get('MaterialStackup', [])
    coppers = [item for item in stack if item.get('Type') == 'Copper']
    diels = [item for item in stack if item.get('Type') == 'Dielectric']
    if len(coppers) != 4:
        issues.append(f'copper layer count={len(coppers)} (expected 4)')
    else:
        cu_t = [c.get('Thickness') for c in coppers]
        if not all(isinstance(v, (int, float)) for v in cu_t):
            issues.append(f'non-numeric copper thicknesses={cu_t}')
        else:
            if not (0.030 <= cu_t[0] <= 0.040 and 0.030 <= cu_t[3] <= 0.040):
                issues.append(f'outer copper={cu_t[0]},{cu_t[3]} mm (expected 1 oz ~0.035 mm)')
            if not (0.014 <= cu_t[1] <= 0.020 and 0.014 <= cu_t[2] <= 0.020):
                issues.append(f'inner copper={cu_t[1]},{cu_t[2]} mm (expected 0.5 oz ~0.0152-0.0175 mm)')
    if len(diels) != 3:
        issues.append(f'dielectric layer count={len(diels)} (expected 3)')
    else:
        d_t = [d.get('Thickness') for d in diels]
        if not all(isinstance(v, (int, float)) for v in d_t):
            issues.append(f'non-numeric dielectric thicknesses={d_t}')
        else:
            if not (0.195 <= d_t[0] <= 0.225 and 0.195 <= d_t[2] <= 0.225):
                issues.append(f'outer prepregs={d_t[0]},{d_t[2]} mm (expected JLC04161H-7628 0.2104 +/-0.015 mm)')
            if not (1.00 <= d_t[1] <= 1.13):
                issues.append(f'core dielectric={d_t[1]} mm (expected JLC04161H-7628 1.065 +/-0.05 mm)')
    return not issues, issues


def run_cam_subprocess(args):
    """Fail closed cleanly if A08_CAM_PY is missing or unexecutable (no raw traceback)."""
    try:
        return subprocess.run(args, capture_output=True, text=True, encoding='utf-8', errors='replace'), None
    except OSError as exc:
        return None, f'CAM_PY invocation failed ({args[0]!r}): {exc}'


def unique_keys(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f'duplicate key {key!r}')
        result[key] = value
    return result


def main():
    results = []

    def check(cid, rule, ok, detail=''):
        results.append({'check': cid, 'rule': rule, 'ok': bool(ok), 'detail': detail})

    if OUT.exists():
        OUT.unlink()   # GB-004: never leave a stale PASS record behind an early exit
    mpath = FAB / 'manifest.json'
    if not mpath.exists():
        print('fab FAIL: manifest.json missing')
        return 1
    try:
        manifest = json.loads(mpath.read_text(encoding='utf-8'), object_pairs_hook=unique_keys)
    except ValueError as exc:
        print(f'fab FAIL: invalid manifest: {exc}')
        return 1

    # ---- Release gate (F-01, updated for Phase 2D Owner V-07 decision) ----
    open_gates = manifest.get('open_release_gates', [])
    closed_gates = manifest.get('closed_release_gates', {})
    verdict = manifest.get('fabrication_verdict')
    v07_rec = closed_gates.get('V-07') if isinstance(closed_gates, dict) else None
    v07_retained = set(v07_rec.get('retained_requirements', [])) if isinstance(v07_rec, dict) else set()
    v07_closed_ok = (
        isinstance(v07_rec, dict)
        and v07_rec.get('status') == V07_CLOSED_STATUS
        and v07_rec.get('independent_physical_measurement') is False
        and V07_RETAINED_REQUIREMENTS <= v07_retained
    )
    stale_v07_open = 'V-07' in open_gates
    open_ok = isinstance(open_gates, list) and REQUIRED_OPEN_GATES <= set(open_gates)
    gate_issues = []
    if verdict != 'NO-GO':
        gate_issues.append(f'fabrication_verdict={verdict!r} (must be NO-GO)')
    if stale_v07_open:
        gate_issues.append('stale V-07 still listed in open_release_gates')
    if not open_ok:
        gate_issues.append(f'missing open_release_gates={sorted(REQUIRED_OPEN_GATES - set(open_gates))}')
    if not v07_closed_ok:
        gate_issues.append(f'invalid closed_release_gates.V-07={v07_rec!r}')
    check(12, 'manifest enforces NO-GO, open gates (V-08/V-09/V-10/Production-file/P-03..P-09) and owner-confirmed V-07 closure',
          verdict == 'NO-GO' and not stale_v07_open and open_ok and v07_closed_ok,
          '; '.join(gate_issues) if gate_issues else
          f'fabrication_verdict={verdict!r}, open_release_gates={open_gates}, V-07={V07_CLOSED_STATUS!r}')

    # ---- Check 12: LF-normalised source hashes equal disk and git show ----
    src_bad, git_checked = [], 0
    # Require exact board bytes independently of the LF-normalised Git comparisons.
    if not PCB.is_file() or manifest.get('pcb_exact_sha256') != sha(PCB.read_bytes()):
        src_bad.append('pcb_exact_sha256: raw PCB mismatch')
    for rel, want in manifest.get('source_sha256', {}).items():
        if rel not in EXPECTED_SOURCES:
            continue
        p = ROOT / rel
        if not p.exists():
            src_bad.append(f'{rel}: missing')
            continue
        got = sha_lf(p)
        if got != want:
            src_bad.append(f'{rel}: disk LF hash != manifest')
        gsha = git_blob_sha(rel)
        if gsha is not None:
            git_checked += 1
            if gsha != want:
                src_bad.append(f'{rel}: git show blob hash != manifest')
    srcset = set(manifest.get('source_sha256', {}))
    check(12, 'manifest binds exactly the expected source set (GB-004)', srcset == EXPECTED_SOURCES,
          f'missing {sorted(EXPECTED_SOURCES - srcset)}; unexpected {sorted(srcset - EXPECTED_SOURCES)}')
    check(12, 'every manifest source was compared with its git show blob (GB-004: no skipped git check)',
          git_checked == len(srcset) and git_checked > 0, f'{git_checked}/{len(srcset)} compared with git show')
    check(12, 'raw pcb_exact_sha256 matches and LF-normalised source hashes match disk and Git',
          bool(manifest.get('source_sha256')) and not src_bad,
          f'{len(manifest.get("source_sha256", {}))} sources ({git_checked} matched git show); '
          + ('; '.join(src_bad[:6]) if src_bad else 'all match'))

    # ---- Archives and Check 13 file sets ----
    bare = FAB / 'Neuronic-A0.8-bare-board-review.zip'
    hand = FAB / 'Neuronic-A0.8-hand-assembly.zip'
    arch_bad = []
    for zpath in (bare, hand):
        if not zpath.exists():
            arch_bad.append(f'{zpath.name}: missing')
        elif sha(zpath.read_bytes()) != manifest.get('archives', {}).get(zpath.name):
            arch_bad.append(f'{zpath.name}: archive hash mismatch')
    check(12, 'archive SHA-256 hashes match manifest', not arch_bad,
          '; '.join(arch_bad) if arch_bad else 'both archives match')

    if arch_bad:
        for r in results:
            if not r['ok']:
                print(f'  FAIL check {r["check"]}: {r["rule"]} | {r["detail"]}')
        print('fab FAIL: archive missing or corrupt')
        return 1

    with tempfile.TemporaryDirectory(prefix='a08fabchk-') as t:
        tmp = Path(t)
        cam_dir, asm_dir, fresh_dir = tmp / 'cam', tmp / 'asm', tmp / 'fresh'
        cam_dir.mkdir(); asm_dir.mkdir(); fresh_dir.mkdir()
        with zipfile.ZipFile(bare) as z:
            cam_names = set(z.namelist())
            if (len(z.namelist()) != len(cam_names) or cam_names != EXPECTED_CAM
                    or set(manifest.get('cam_files', {})) != EXPECTED_CAM):
                print('fab FAIL: duplicate or unexpected cam members or manifest inventory')
                return 1
            z.extractall(cam_dir)
        with zipfile.ZipFile(hand) as z:
            asm_names = set(z.namelist())
            if (len(z.namelist()) != len(asm_names) or asm_names != EXPECTED_ASM
                    or set(manifest.get('assembly_files', {})) != EXPECTED_ASM):
                print('fab FAIL: duplicate or unexpected asm members or manifest inventory')
                return 1
            z.extractall(asm_dir)

        # Check 13: exact CAM file list, inner hashes, and Shop-notes ORDER HOLD
        cam_hash_bad = [n for n in sorted(cam_names)
                        if sha((cam_dir / n).read_bytes()) != manifest.get('cam_files', {}).get(n)]
        shop_txt = (cam_dir / 'Shop-notes.txt').read_text(encoding='utf-8', errors='replace') if (cam_dir / 'Shop-notes.txt').exists() else ''
        shop = FAB / 'Shop-notes.txt'
        shop_hold_ok = ('ORDER HOLD' in shop_txt and 'Electrodes stay off people' in shop_txt
                        and shop.is_file() and shop.read_bytes() == (cam_dir / shop.name).read_bytes())
        check(13, 'bare-board zip has exact 9 Gerbers, .gbrjob, PTH/NPTH drills and Shop-notes.txt with ORDER HOLD',
              cam_names == EXPECTED_CAM and not cam_hash_bad and shop_hold_ok,
              f'{len(cam_names)}/{len(EXPECTED_CAM)} files; shop_hold_ok={shop_hold_ok}; '
              + (f'diff {sorted(cam_names ^ EXPECTED_CAM)}; ' if cam_names != EXPECTED_CAM else '')
              + (f'hash mismatch {cam_hash_bad}' if cam_hash_bad else 'all inner hashes match'))

        # F-03: Fresh temporary CAM export from saved PCB must match archived CAM byte-for-byte (minus timestamps)
        p_g = subprocess.run([CLI, 'pcb', 'export', 'gerbers', '--layers', ','.join(LAYERS),
                              '--subtract-soldermask', '--no-protel-ext', '-o', str(fresh_dir) + '/', str(PCB)],
                             capture_output=True, text=True, encoding='utf-8', errors='replace')
        p_d = subprocess.run([CLI, 'pcb', 'export', 'drill', '--format', 'excellon', '--excellon-separate-th',
                              '--excellon-units', 'mm', '--excellon-zeros-format', 'decimal',
                              '--drill-origin', 'absolute', '-o', str(fresh_dir) + '/', str(PCB)],
                             capture_output=True, text=True, encoding='utf-8', errors='replace')
        cam_drift = []
        if p_g.returncode != 0 or p_d.returncode != 0:
            cam_drift.append(f'kicad-cli export failed: rc=({p_g.returncode},{p_d.returncode})')
        else:
            for name in sorted(EXPECTED_CAM - {'Shop-notes.txt'}):
                fp = fresh_dir / name
                ap = cam_dir / name
                if not fp.exists() or not ap.exists():
                    cam_drift.append(f'{name}: missing')
                elif strip_cam_timestamps(name, fp.read_bytes()) != strip_cam_timestamps(name, ap.read_bytes()):
                    cam_drift.append(f'{name}: differs from fresh PCB export')
        check(13, 'archived Gerbers, .gbrjob and drills match a fresh export from saved PCB (F-03)',
              not cam_drift, '; '.join(cam_drift) if cam_drift else '12/12 CAM files match fresh PCB export')

        # Parse .gbrjob: outline/layer count AND JLC04161H-7628 stackup + ENIG finish (G-006)
        gbrjob = json.loads((cam_dir / 'neuronic_a08-job.gbrjob').read_text(encoding='utf-8'))
        layers_n = gbrjob.get('GeneralSpecs', {}).get('LayerNumber')
        size_xy = gbrjob.get('GeneralSpecs', {}).get('Size', {})
        check(13, 'gbrjob reports 4 copper layers and 94 x 100 mm outline',
              layers_n == 4 and abs(size_xy.get('X', 0) - 94.0) < 0.2 and abs(size_xy.get('Y', 0) - 100.0) < 0.2,
              f'LayerNumber={layers_n}, Size={size_xy}')
        stack_ok, stack_issues = check_gbrjob_stackup(gbrjob)
        check(13, 'gbrjob stackup matches JLC04161H-7628 (0.2104/1.065/0.2104, 1oz/0.5oz) and ENIG finish (G-006)',
              stack_ok, '; '.join(stack_issues) if stack_issues else
              f'Finish={gbrjob.get("GeneralSpecs", {}).get("Finish")!r}, '
              f'BoardThickness={gbrjob.get("GeneralSpecs", {}).get("BoardThickness")} mm, stackup matches JLC04161H-7628')

        # Check 9 & 10 + F-05: hand-assembly zip contents, BOM/placement agreement, V-08 prerequisite
        asm_hash_bad = [n for n in sorted(asm_names)
                        if sha((asm_dir / n).read_bytes()) != manifest.get('assembly_files', {}).get(n)]
        bom_mismatch = []
        for n, src in BOM_MAP.items():
            src_path = A08 / 'bom' / src
            if not src_path.exists():
                bom_mismatch.append(f'{n}: missing source {src}')
            elif (asm_dir / n).exists() and (asm_dir / n).read_bytes() != src_path.read_bytes():
                bom_mismatch.append(n)
        pol_txt = (asm_dir / 'Polarity-notes.txt').read_text(encoding='utf-8') if (asm_dir / 'Polarity-notes.txt').exists() else ''
        has_v08_pol = all(needle in pol_txt for needle in
                          ('V-08', 'five power-off mates', 'R80, R83, R114.', 'R80, R83, R113, R114.',
                           'R81, R82, R84, R106, R107.', 'D19-D22 cathodes are pad 1',
                           'SiT8008BIF11-33E-2.048000G'))
        check(9, 'hand-assembly zip has exact 10 files, matches BOMs/pos, and carries V-08 & D17/D19 notes (F-05)',
              asm_names == EXPECTED_ASM and not asm_hash_bad and not bom_mismatch and has_v08_pol,
              f'{len(asm_names)}/{len(EXPECTED_ASM)} files; v08_and_diode_notes={has_v08_pol}; '
              + (f'diff {sorted(asm_names ^ EXPECTED_ASM)}; ' if asm_names != EXPECTED_ASM else '')
              + (f'hash mismatch {asm_hash_bad}; ' if asm_hash_bad else '')
              + (f'bom/pos mismatch {bom_mismatch}' if bom_mismatch else 'all BOMs/pos match'))

        # Gerbonara re-read & PDF check (isolated scratch venv; fail closed cleanly if CAM_PY missing/lacks deps)
        reader = tmp / 'read_cam.py'
        reader.write_text(GERBONARA_READER, encoding='utf-8')
        p_gr, gr_err = run_cam_subprocess([CAM_PY, '-I', str(reader), str(cam_dir), str(asm_dir / 'Assembly-per-slot.pdf')])
        if gr_err is not None or p_gr.returncode != 0:
            detail = gr_err if gr_err is not None else f'exit {p_gr.returncode}: {(p_gr.stderr or p_gr.stdout).strip()[-300:]}'
            check(13, 'Gerbonara re-read of all 9 Gerbers and 2 drill files', False,
                  f'A08_CAM_PY unavailable or failed (set A08_CAM_PY to venv with gerbonara + pymupdf): {detail}')
            check(10, 'Assembly PDF has 21 top/bottom pages and corrected slot recipes; location reference labelled', False,
                  'blocked: PyMuPDF/Gerbonara reader did not succeed')
            cam_info = {}
        else:
            cam_info = json.loads(p_gr.stdout)
            edge = cam_info['gerbers'].get('neuronic_a08-Edge_Cuts.gbr', {})
            in1 = cam_info['gerbers'].get('neuronic_a08-In1_Cu.gbr', {})
            pth = cam_info['drills'].get('neuronic_a08-PTH.drl', {})
            npth = cam_info['drills'].get('neuronic_a08-NPTH.drl', {})
            nonempty = all(v['objects'] > 0 for k_, v in cam_info['gerbers'].items() if 'B_Silkscreen' not in k_)
            slots = pth.get('slots', [])
            slots_ok = (len(slots) == EXPECTED_SLOTS['count']
                        and all(abs(w - EXPECTED_SLOTS['width_mm']) <= 0.02
                                and abs(l - EXPECTED_SLOTS['length_mm']) <= 0.02 for w, l, _, _ in slots)
                        and {(x, y) for _, _, x, y in slots} ==
                        {(56.866, -round(61.5 + 11 * i + off, 2)) for i in range(8) for off in (-2.54, 2.54)})
            expected_pth = dict(EXPECTED_PTH_COMPONENT_ROUND)
            expected_pth['0.30'] = count_cad_vias(PCB)
            holes = {tuple(p) for p in npth.get('mounting_centers', [])}
            drills_ok = (pth.get('round_by_dia_mm') == expected_pth
                         and npth.get('round_by_dia_mm') == EXPECTED_NPTH_ROUND
                         and holes == {(61, -54), (140, -54), (140, -146), (63, -146)}
                         and not npth.get('slots') and slots_ok)
            ok_geo = (len(cam_info['gerbers']) == 9 and nonempty
                      and abs(edge.get('w_mm', 0) - 94.0) < 0.2 and abs(edge.get('h_mm', 0) - 100.0) < 0.2
                      and in1.get('objects', 0) > 0 and drills_ok)
            check(13, 'Gerbonara re-read: 9 Gerbers, 94x100 mm edge, full PTH/NPTH tool table & 16 slots 4.2x2.1 mm (F-03)',
                  ok_geo,
                  f'edge {edge.get("w_mm")}x{edge.get("h_mm")} mm, PTH round={pth.get("round_by_dia_mm")}, '
                  f'slots={len(slots)} ({slots[0] if slots else "none"}), NPTH={npth.get("round_by_dia_mm")}')
            pdf = cam_info['pdf']
            ok_pdf = (pdf.get('pages') == 21 and pdf.get('has_jig_note') and pdf.get('has_v08_note')
                      and pdf.get('has_slot_table') and pdf.get('has_bottom_views')
                      and pdf.get('has_top_views') and pdf.get('has_fabrication_hold')
                      and pdf.get('labelled_location_reference') and not pdf.get('has_draft'))
            check(10, 'Assembly PDF has 21 top/bottom pages and corrected slot recipes; location reference labelled',
                  ok_pdf, str(pdf))

        # Gerber-level via-mask check (F-04 full 0.30 mm conservative radius)
        cad_vias = count_cad_vias(PCB)
        p_vm, vm_err = run_cam_subprocess([CAM_PY, '-I', str(A08 / 'tools' / 'check_cam_via_mask_a08.py'),
                                           str(cam_dir), str(tmp / 'vm'), str(cad_vias)])
        if vm_err is not None:
            vm_ok, vm_line = False, vm_err
        else:
            vm_ok = p_vm.returncode == 0
            vm_line = (p_vm.stdout or p_vm.stderr).strip().splitlines()[-1] if (p_vm.stdout or p_vm.stderr).strip() else ''
        check(3, 'Gerber-level via-mask check clean (0 via drills within conservative 0.15 mm of mask, F-04)',
              vm_ok, vm_line)

    failed = [r for r in results if not r['ok']]
    OUT.write_text(json.dumps({'tool': 'hardware-a0.8/tools/check_fab_a08.py', 'results': results,
                               'cam_summary': cam_info}, indent=2) + '\n', encoding='utf-8', newline='\n')
    for r in failed:
        print(f'  FAIL check {r["check"]}: {r["rule"]} | {r["detail"]}')
    print(f'fab {"FAIL" if failed else "PASS"}: {len(results) - len(failed)}/{len(results)} checks '
          f'(NO-GO gate + V-07 owner-confirmed closure, GB-004 git hashes, fresh CAM match, G-006 stackup/ENIG, '
          f'full drill/slot table, 0.15 mm via-mask, V-08 assembly)')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
