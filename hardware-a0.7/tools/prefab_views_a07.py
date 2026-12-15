#!/usr/bin/env python3
"""Draw the saved A0.7 placement and the provisional jack/plug fit envelope."""
import json
import math
import subprocess
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

A07 = Path(__file__).resolve().parents[1]
PCB = A07 / 'kicad' / 'neuronic_a07.kicad_pcb'
OUT = A07 / 'validation' / 'previews' / 'prefab-fit-a07.png'
KICAD_PY = 'C:/Program Files/KiCad/10.0/bin/python.exe'
JACKS = ('J10', 'J6', 'J5', 'J4', 'J3', 'J2', 'J1', 'J9')
DUMP = """
import json, sys, pcbnew as k
b=k.LoadBoard(sys.argv[1])
def xy(item):
    p=item.GetPosition()
    return [k.ToMM(p.x),k.ToMM(p.y)]
out={}
for f in b.GetFootprints():
    out[f.GetReference()]=dict(at=xy(f), back=f.IsFlipped(), pads=[xy(p) for p in f.Pads()])
print(json.dumps(out))
"""
INK = '#182a3b'
BLUE = '#236485'
FAINT = '#d6e8ed'
COPPER = '#b4783e'
FAULT = '#9b4736'


def arrow(ax, a, b, label, offset=(0, 0), angle=0):
    ax.annotate('', b, a, arrowprops={'arrowstyle': '<->', 'color': INK, 'lw': 1})
    pos = ((a[0] + b[0]) / 2 + offset[0], (a[1] + b[1]) / 2 + offset[1])
    ax.text(*pos, label, color=INK, fontsize=9, ha='center', va='center', rotation=angle,
            bbox={'boxstyle': 'square,pad=.2', 'fc': 'white', 'ec': 'none'})


def jack(ax, signal, emphasis=False):
    x, y = signal
    ax.add_patch(Rectangle((x - 17.55, y - 3.35), 15.01, 6.7, fill=False, lw=1.0,
                           edgecolor=BLUE, linestyle='-' if emphasis else '--'))
    ax.add_patch(Circle((x, y), 1.55, fc=COPPER, ec='none', alpha=.9))
    ax.add_patch(Circle((x, y), 1.05, fc='white', ec='none'))
    for dy in (-2.54, 2.54):
        ax.add_patch(FancyBboxPatch((x - 12.66, y + dy - 1.45), 5, 2.9,
                                   boxstyle='round,pad=0,rounding_size=1.45', fc=COPPER, ec='none'))
        ax.add_patch(FancyBboxPatch((x - 12.26, y + dy - 1.05), 4.2, 2.1,
                                   boxstyle='round,pad=0,rounding_size=1.05', fc='white', ec='none'))


def callout(ax, text, xy, xytext):
    ax.annotate(text, xy, xytext=xytext, fontsize=8.5, color=INK,
                arrowprops={'arrowstyle': '-', 'lw': .9, 'color': BLUE},
                bbox={'boxstyle': 'square,pad=.2', 'fc': 'white', 'ec': 'none'})


def main():
    info = json.loads(subprocess.run([KICAD_PY, '-c', DUMP, str(PCB)], check=True,
                                    capture_output=True, text=True).stdout)
    fig = plt.figure(figsize=(14, 8.6), layout='constrained')
    grid = fig.add_gridspec(2, 2, width_ratios=(1.23, 1))
    top = fig.add_subplot(grid[:, 0])
    zoom = fig.add_subplot(grid[0, 1])
    stack = fig.add_subplot(grid[1, 1])
    fig.suptitle('Neuronic A0.7 pre-fabrication geometry', fontsize=17, weight='bold', color=INK)
    for ax in (top, zoom, stack):
        ax.set_aspect('equal')
        ax.axis('off')

    top.set_title('Board top and functional areas', loc='left', weight='bold', color=INK)
    top.add_patch(Rectangle((50, 50), 94, 100, facecolor='#edf5f5', edgecolor=INK, lw=1.4))
    for ref, part in info.items():
        if ref[0] == 'H' or ref in JACKS:
            continue
        x, y = part['at']
        top.scatter(x, y, s=6 if ref[0] in 'RC' else 12, color=BLUE if not part['back'] else '#8b7663',
                    alpha=.55, zorder=2)
    for ref, y in (('BIAS', 61.5), ('CH6', 72.5), ('CH5', 83.5), ('CH4', 94.5),
                   ('CH3', 105.5), ('CH2', 116.5), ('CH1', 127.5), ('REF', 138.5)):
        top.text(72, y, ref, va='center', fontsize=8, color=INK)
    for ref in JACKS:
        jack(top, info[ref]['at'])
    for ref in ('H1', 'H2', 'H3', 'H4'):
        x, y = info[ref]['at']
        top.add_patch(Circle((x, y), 1.6, fc='white', ec=INK, lw=1))
        top.text(x, y - 2.15 if y > 100 else y + 3.7, ref, fontsize=8, color=INK, ha='center')
    arrow(top, (50, 155), (144, 155), '94.00 mm')
    arrow(top, (43, 50), (43, 150), '100.00 mm', angle=90)
    arrow(top, (47, 72.5), (47, 83.5), '11.00', angle=90)
    callout(top, 'Protected pack inlet', info['J12']['at'], (106, 57))
    callout(top, 'Host harness', info['J11']['at'], (113, 90))
    callout(top, 'ADS1299-6', info['U1']['at'], (81, 85))
    callout(top, 'Local bus guard (back)', info['U14']['at'], (105, 121))
    callout(top, '2520 clock and bypass', info['Y1']['at'], (111, 132))
    callout(top, 'REF guard (back)', info['U17']['at'], (74, 143))
    top.set_xlim(39, 151)
    top.set_ylim(160, 45)

    zoom.set_title('Front upper corner · top view', loc='left', weight='bold', color=INK)
    zoom.plot([50, 74], [50, 50], color=INK, lw=1.3)
    zoom.plot([50, 50], [50, 78], color=INK, lw=1.3)
    for ref in JACKS[:2]:
        jack(zoom, info[ref]['at'], True)
    h = info['H1']['at']
    zoom.add_patch(Circle(h, 1.6, fc='white', ec=INK, lw=1))
    zoom.add_patch(Circle(h, 5.5 / math.sqrt(3) + .3, fc='none', ec=FAULT, linestyle='--', lw=1.1))
    callout(zoom, 'H1 Ø3.20 mm NPTH\n(61, 54)', h, (64.0, 54.0))
    callout(zoom, '4.20 × 2.10 mm\nplated slots', (55.7, 64.0), (65.5, 65.7))
    arrow(zoom, (52.1, 61.5), (52.1, 72.5), '11.00 mm', angle=90)
    zoom.text(50.7, 77.3, 'Dashed red circle includes standoff corners and tolerance.',
              color=FAULT, fontsize=8)
    zoom.set_xlim(48, 77)
    zoom.set_ylim(78.6, 49.1)

    stack.set_title('Front edge · section through one socket column', loc='left', weight='bold', color=INK)
    for z in (0, 13.6):
        stack.add_patch(Rectangle((0, z - 1.6), 13, 1.6, fc=BLUE, ec=INK, lw=.5))
        stack.add_patch(Rectangle((-.52, z), 11.0, 6.7, fc=FAINT, ec=INK, lw=.8))
        stack.add_patch(Rectangle((-10, z + 3.35 - 12.84 / 2), 9.48, 12.84,
                                  fc='none', linestyle='--', ec=FAULT, lw=1))
    arrow(stack, (-13, 3.35), (-13, 16.95), '13.60 mm nominal', angle=90)
    arrow(stack, (15, 0), (15, 12), '12.00 mm spacer', angle=90)
    stack.text(-9.8, 25.9, 'Provisional grip and boot envelope', fontsize=9, color=FAULT)
    stack.text(-9.8, 24.4, '10.60 mm across the row × 12.84 mm high', fontsize=8.5, color=FAULT)
    stack.text(.2, -3.1, '1.60 mm PCB. V-07 sample seating pending.', fontsize=8.5, color=INK)
    stack.set_xlim(-16.5, 18)
    stack.set_ylim(-4, 27)
    OUT.parent.mkdir(exist_ok=True, parents=True)
    fig.savefig(OUT, dpi=170, facecolor='white')
    print(OUT)


if __name__ == '__main__':
    main()

