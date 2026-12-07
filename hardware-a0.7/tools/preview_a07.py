#!/usr/bin/env python3
"""A0.7 M3 previews: KiCad 3D renders of one board and a to-scale three-board stack elevation.

    python hardware-a0.7/tools/preview_a07.py

Writes hardware-a0.7/validation/previews/:
  - top-a07.png, bottom-a07.png, iso-a07.png: kicad-cli 3D renders of the saved board. Parts
    without a 3D model in KiCad's library (jacks, ESQ sockets, J11, Y1) show as pads only;
  - stack-a07.png: a three-board stack drawn to scale from mechanics-a07.json (prompt M3
    step 3, "drawn to scale from the height table"). Two elevations, seen from the jack edge
    (board y horizontal) and from the J18 edge (board x horizontal). Every fitted part is a box
    of its tabulated maximum height; THT lead ends are drawn below each board; standoffs, studs,
    nuts and feet at the holes. Nominal dimensions (12.0 mm standoffs, 1.6 mm boards).

Two steps, because pcbnew and matplotlib live in different interpreters: the board is dumped
with KiCad's Python (loaded, never saved), then plotted with matplotlib.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

A07 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(A07 / 'tools'))
import a07_common as c  # noqa: E402

PCB = A07 / 'kicad' / 'neuronic_a07.kicad_pcb'
OUT = A07 / 'validation' / 'previews'
KICAD_PY = 'C:/Program Files/KiCad/10.0/bin/python.exe'
KICAD_CLI = 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe'

DUMP = r'''
import json, sys
import pcbnew as k
mm = k.ToMM
b = k.LoadBoard(sys.argv[1])
d = {'parts': {}, 'holes': []}
for fp in b.GetFootprints():
    name = str(fp.GetFPID().GetLibItemName())
    if name.startswith('MountingHole'):
        p = fp.GetPosition(); d['holes'].append([mm(p.x), mm(p.y)]); continue
    fp.BuildCourtyardCaches()
    cy = fp.GetCourtyard(k.F_CrtYd)
    bb = cy.BBox() if cy.OutlineCount() else fp.GetBoundingBox(False)
    tht = [[mm(q.GetBoundingBox().GetLeft()), mm(q.GetBoundingBox().GetTop()), mm(q.GetBoundingBox().GetRight()),
            mm(q.GetBoundingBox().GetBottom())] for q in fp.Pads() if q.GetAttribute() == k.PAD_ATTRIB_PTH]
    d['parts'][fp.GetReference()] = {'box': [mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())],
                                     'tht': tht, 'fp': name}
xs, ys = [], []
for s in b.GetDrawings():
    if s.GetLayer() == k.Edge_Cuts:
        for q in (s.GetStart(), s.GetEnd()):
            xs.append(mm(q.x)); ys.append(mm(q.y))
d['outline'] = [min(xs), min(ys), max(xs), max(ys)]
open(sys.argv[2], 'w', encoding='utf-8').write(json.dumps(d))
'''


def dump():
    tmp = Path(tempfile.mkdtemp(prefix='a07prev-'))
    (tmp / 'dump.py').write_text(DUMP, encoding='utf-8')
    p = subprocess.run([KICAD_PY, str(tmp / 'dump.py'), str(PCB), str(tmp / 'b.json')], capture_output=True, text=True)
    if p.returncode:
        raise SystemExit(f'board dump failed: {p.stderr.strip()[-400:]}')
    return json.loads((tmp / 'b.json').read_text(encoding='utf-8'))


def renders():
    jobs = [('top-a07.png', ['--side', 'top']), ('bottom-a07.png', ['--side', 'bottom']),
            ('iso-a07.png', ['--rotate', '-60,0,-30', '--perspective'])]
    for name, extra in jobs:
        p = subprocess.run([KICAD_CLI, 'pcb', 'render', '--background', 'opaque', '--width', '1400', '--height',
                            '1400', *extra, '-o', str(OUT / name), str(PCB)], capture_output=True, text=True)
        if p.returncode:
            raise SystemExit(f'render {name} failed: {p.stderr.strip()[-300:]}')


def stack(d):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    mech = json.loads((A07 / 'mechanics-a07.json').read_text(encoding='utf-8'))
    st = mech['stack']
    variant = {p['ref']: p['variant'] for p in c.design()['parts']}
    mpn = {r: g['mpn'] for g in c.catalog()['groups'] for r in g['references']}
    t, gap = st['pcb_t'], st['standoff']['length']
    esq = st['esq']
    tail = esq['overall'] - esq['body'] - t          # nominal protrusion below the board
    levels = [('SLOT3', 0.0), ('SLOT2', t + gap), ('SLOT1', 2 * (t + gap))]   # z of each board's underside
    x0, y0, x1, y1 = d['outline']
    fig, axes = plt.subplots(2, 1, figsize=(16.5, 11.7))
    colours = {'esq': '#4a6fa5', 'jack': '#555555', 'tht': '#b07d2b', 'ic': '#222222', 'smt': '#a0522d'}
    for ax, (axis, lo, hi, label) in zip(axes, ((1, y0, y1, 'board y (mm), seen from the jack edge (x = 50)'),
                                                (0, x0, x1, 'board x (mm), seen from the J18 edge (y = 150)'))):
        for slot, z in levels:
            ax.add_patch(Rectangle((lo, z), hi - lo, t, fc='#2e6b3a', ec='black', lw=0.6, zorder=3))
            ax.text(hi + 1.5, z + t / 2, {'SLOT1': 'slot 1 (base)', 'SLOT2': 'slot 2', 'SLOT3': 'slot 3'}[slot],
                    va='center', fontsize=9)
            top = z + t
            for ref, p in d['parts'].items():
                e = mech['parts'].get(mpn.get(ref))
                if e is None or not c.fitted(variant[ref], slot):
                    continue
                a0, a1 = (p['box'][1], p['box'][3]) if axis == 1 else (p['box'][0], p['box'][2])
                kind = ('esq' if e.get('esq') else 'jack' if mpn[ref] == '8R003661901F' else
                        'tht' if e['below'] > 0 else 'ic' if ref.startswith(('U', 'Y')) else 'smt')
                h = esq['body'] if e.get('esq') else e['h']
                ax.add_patch(Rectangle((a0, top), a1 - a0, h, fc=colours[kind], ec='none',
                                       alpha=0.85 if kind in ('esq', 'jack') else 0.45, zorder=2))
                if e['below'] > 0:
                    below = tail if e.get('esq') else min(e['below'] - t, st['clipped_lead_max']) if e.get('clip') \
                        else e['below'] - t
                    for q in p['tht']:
                        b0, b1 = (q[1], q[3]) if axis == 1 else (q[0], q[2])
                        mid = (b0 + b1) / 2
                        ax.add_patch(Rectangle((mid - 0.32, z - below), 0.64, below, fc='#c9a227', ec='none',
                                               zorder=4))
            for hx, hy in d['holes']:
                hc = hy if axis == 1 else hx
                ax.add_patch(Rectangle((hc - 2.75, top), 5.5, gap if slot != 'SLOT1' else 2.4, fc='#9e9e9e',
                                       ec='black', lw=0.4, zorder=1))
                ax.add_patch(Rectangle((hc - 1.5, z - (st['foot']['length'] if slot == 'SLOT3' else 0)), 3.0,
                                       t + (st['foot']['length'] if slot == 'SLOT3' else 0), fc='none', ec='#666666',
                                       lw=0.5, ls='--', zorder=5))
                if slot == 'SLOT3':
                    ax.add_patch(Rectangle((hc - 2.75, -st['foot']['length']), 5.5, st['foot']['length'],
                                           fc='#bdbdbd', ec='black', lw=0.4, zorder=1))
        ax.axhline(-st['foot']['length'], color='black', lw=1.0)
        ax.text(lo, -st['foot']['length'] - 2.2, 'table', fontsize=8)
        ax.set_xlim(lo - 4, hi + 14)
        ax.set_ylim(-st['foot']['length'] - 4, levels[-1][1] + t + 14)
        ax.set_aspect('equal')
        ax.set_xlabel(label)
        ax.set_ylabel('height (mm)')
        ax.grid(True, lw=0.3, alpha=0.4)
    axes[0].set_title('Neuronic A0.7 three-board stack, to scale from mechanics-a07.json (nominal: 12.0 mm standoffs, '
                      '1.6 mm boards).' + chr(10) + 'Blue ESQ, grey jacks, brown THT, dark ICs, light SMT; gold = lead ends; grey '
                      'blocks = standoffs, top nuts and feet; dashed = studs', fontsize=10)
    fig.text(0.01, 0.01, f'Checked numbers (check_mech_a07.py, worst case): jack over jack slack 1.87 mm; ESQ fillet room '
                         f'0.60 mm, insertion 3.80-5.82 mm; feet slack 2.98 mm;' + chr(10) + f'stack 28.8 mm from the bottom board\'s '
                         f'underside to the base top surface. Generated by hardware-a0.7/tools/preview_a07.py.',
             fontsize=9)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(str(OUT / 'stack-a07.png'), dpi=110)
    plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    d = dump()
    renders()
    stack(d)
    print(f'previews written to {OUT.relative_to(A07.parent)}: top-a07.png, bottom-a07.png, iso-a07.png, stack-a07.png')
    return 0


if __name__ == '__main__':
    sys.exit(main())
