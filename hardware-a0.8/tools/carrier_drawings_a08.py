#!/usr/bin/env python3
"""Draws harness/wiring_diagram.png, carrier_hole_map.png and usb_guard.png from wiring_table.csv and carrier_a08.py.

python -B carrier_drawings_a08.py [wiring|holes|guard]     needs matplotlib and Pillow
"""
import io
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PatchCollection
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle
from PIL import Image

import carrier_a08 as c
from check_carrier_a08 import bodies

plt.rcParams.update({'font.family': 'DejaVu Sans'})
COL = {'black': '#111111', 'brown': '#8b5a2b', 'yellow': '#e0b000', 'blue': '#1f6fd6', 'green': '#2a9d3a', 'white': '#ffffff', 'violet': '#8e44ad',
       'grey': '#8a8a8a', 'orange': '#f07c00', 'red': '#d62728', 'bare': '#b8bcc4'}
INK, SOFT, PLASTIC = '#1a1a1a', '#5c6068', '#7fb7a4'
P = c.P
WT = c.table('wiring_table.csv')


def wire(ax, x, y, colour, lw=2.2, z=3):
    ax.plot(x, y, color='#333333', lw=lw + 1.4, solid_capstyle='round', solid_joinstyle='round', zorder=z)
    ax.plot(x, y, color=COL[colour], lw=lw, solid_capstyle='round', solid_joinstyle='round', zorder=z + 0.1)


def box(ax, x, y, w, h, fc='#ffffff', ec=INK, lw=1.2, z=4):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0,rounding_size=0.6', fc=fc, ec=ec, lw=lw, zorder=z))


def save(fig, name):
    raw = io.BytesIO()
    fig.savefig(raw, format='png', dpi=130, facecolor='white')
    plt.close(fig)
    q = Image.open(raw).convert('RGB')               # all colours kept: fewer colours merged two wires
    q.save(c.HERE / f'{name}.png', optimize=True)
    print(name, q.size)


def wiring():
    fig = plt.figure(figsize=(16, 12.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 160), ax.set_ylim(124, 0), ax.axis('off')
    T = lambda x, y, s, size=9, **k: ax.text(x, y, s, fontsize=size, va=k.pop('va', 'center'), color=k.pop('color', INK), zorder=9, **k)
    T(4, 4, 'Host harness for RC3.1: ESP32-S3-Zero to J11 and TP10', 16, weight='bold')
    T(4, 7.4, 'Nothing built or measured. One ready-made 14-way ribbon, 152 mm, and one ready-made single wire, 200 mm: nothing is crimped. All hand-soldered joints are on the carrier.', 9.5, color=SOFT)
    y0, dy = 16, 4.15
    Y = lambda i: y0 + dy * i
    pin = [r for r in WT if r['Carrier pin']]
    bot = Y(len(pin) - 1) + 3
    for x, w, t, fc in ((4, 21, 'MODULE (pad, position)', '#eef3fb'), (25, 37, 'HOST CARRIER', '#f6f6f3'), (62, 24, 'RIBBON (wire = pin)', '#ffffff'), (86, 70, 'EEG BASE BOARD, J11 and TP10', '#eef8f0')):
        ax.add_patch(Rectangle((x, 10.5), w, bot - 10.5, fc=fc, ec='#c9ccd2', lw=0.8, zorder=0))
        T(x + w / 2, 12, t, 9, ha='center', weight='bold')
    for i, r in enumerate(pin):
        y = Y(i)
        if r['Net'] == 'KEY':
            ax.plot([62, 86], [y, y], color='#d5d8dd', lw=2.4, zorder=2)
            T(92, y, 'key', 9, weight='bold', color=SOFT), T(112, y, 'No net on the board. Leave JH1 pin 2 open.', 7.6, color=SOFT)
            for x in (58, 86):
                box(ax, x, y - 1.3, 4, 2.6, '#eeeeee'), T(x + 2, y, '2', 9, ha='center', color=SOFT)
            continue
        T(6, y, r['Module pad'], 9.5, weight='bold'), T(23.6, y, r['Module position'], 8.5, ha='right', color=SOFT)
        wire(ax, [25, 58], [y, y], r['Wire colour'])
        if r['Carrier part'].startswith('RH'):
            box(ax, 36, y - 1.15, 12, 2.3), T(42, y, r['Carrier part'], 8, ha='center')
        if r['Net'] == 'HOST_3V3':
            T(42, y + 1.5, 'CH3 100 nF to GND at JH1', 7.5, ha='center', color=SOFT)
        for x, key in ((58, 'Carrier pin'), (86, 'Board pin')):
            s = r[key]
            box(ax, x, y - 1.3, 4, 2.6, '#fff7dc'), T(x + 2, y, s.split('.')[1] if '.' in s else s, 9 if '.' in s else 7.6, ha='center', weight='bold')
        ax.plot([62, 86], [y, y], color='#d62728' if i == 0 else COL['brown'] if r['Board pin'] == 'TP10' else '#9aa0a8', lw=2.4, zorder=2)
        if r['Direction'] != 'common':
            a, b = (71, 78) if r['Direction'] == 'host to board' else (78, 71)
            ax.annotate('', (b, y), (a, y), arrowprops=dict(arrowstyle='-|>', lw=2, color=INK), zorder=6)
        T(92, y, r['Net'], 9, weight='bold'), T(112, y - 0.75, r['Board circuit'], 7.6), T(112, y + 0.95, 'Without firmware: ' + r['State without firmware'], 7.2, color=SOFT)
    T(74, Y(0) - 1.5, 'red stripe', 7.5, ha='center', color='#d62728'), T(74, Y(len(pin) - 1) + 1.7, 'own wire, 200 mm, any colour', 7.5, ha='center', color=SOFT)
    y = bot + 3.2
    T(4, y, 'Not on the ribbon:', 9, weight='bold')
    T(21, y, 'GPIO3 (L6): pin cut from the module, cut pin glued into the socket (key).   RX (R2) and TX (R1): nothing connected.   GPIO14, 15, 16: not used (pads beside the antenna).', 9)
    y = bot + 12
    ax.add_patch(Rectangle((2, bot + 6), 156, 18.4, fc='#fdf3f1', ec='#e3c5bf', lw=0.8, zorder=0)), T(4, bot + 7.8, 'HOST SUPPLY, floating', 9.5, weight='bold')
    box(ax, 4, y - 1.8, 19, 9), T(13.5, y - 0.2, 'Bench supply 2', 9, ha='center', weight='bold'), T(13.5, y + 2.2, '8.5 V, limit 500 mA', 8.5, ha='center')
    T(13.5, y + 4.8, 'minus: not joined to supply 1', 7.5, ha='center', color='#b03020')
    wire(ax, [23, 128], [y, y], 'red'), wire(ax, [23, 128], [y + 6, y + 6], 'black')
    for x, w, s in ((38, 13, 'FH1 0.5 A'), (54, 13, 'DH1 1N5819')):
        box(ax, x, y - 1.3, w, 2.6), T(x + w / 2, y, s, 8, ha='center')
    ax.plot([84.5, 84.5], [y, y + 6], color=INK, lw=1.4, zorder=2), box(ax, 78, y - 1.8, 13, 4.6, '#fff7dc'), T(84.5, y - 0.4, 'UH1 L7805CV', 8, ha='center', weight='bold'), T(84.5, y + 1.6, '8 V in, 5 V out', 7.4, ha='center')
    for x, w, s in ((72.5, 9, 'CH4\n10 µF'), (99.5, 13, 'DH2 5.6 V zener\n(backup)'), (111, 8, 'CH1\n100 µF'), (121, 8, 'CH2\n100 nF')):
        ax.plot([x, x], [y, y + 6], color=INK, lw=1.4, zorder=2), box(ax, x - w / 2, y + (3.0 if x < 80 else 1.3), w, 2.6 if x < 80 else 3.4), T(x, y + (4.3 if x < 80 else 3), s.replace('\n', ' ') if x < 80 else s, 7.2, ha='center')
    T(30.5, y - 1.6, 'captive lead', 8, ha='center', color=SOFT), box(ax, 128, y - 1.8, 27, 9, '#eef3fb')
    T(141.5, y, 'module pad 5V (L1)', 9, ha='center', weight='bold'), T(141.5, y + 6, 'module pad GND (L2)', 9, ha='center', weight='bold')
    T(80, y + 10.2, 'Both supplies are set to 8.5 V, so exchanged leads do no harm.', 9, ha='center', weight='bold')
    y = bot + 31
    ax.add_patch(Rectangle((2, bot + 25.4), 156, 14.6, fc='#f1f6fd', ec='#c4d3e8', lw=0.8, zorder=0)), T(4, bot + 27, 'EEG SUPPLY, floating', 9.5, weight='bold')
    box(ax, 4, y - 1.8, 19, 9), T(13.5, y - 0.2, 'Bench supply 1', 9, ha='center', weight='bold'), T(13.5, y + 2.2, '8.5 V (8 to 9 V)', 8.5, ha='center'), T(13.5, y + 4.8, '100 mA, two boards 200 mA', 7.5, ha='center')
    wire(ax, [23, 60], [y, y], 'red'), wire(ax, [23, 60], [y + 6, y + 6], 'black'), T(41, y + 3, '305 mm lead, JST XHP-2 plug\nred sleeve at pin 1, both ends', 8, ha='center', color=SOFT)
    box(ax, 60, y - 1.8, 16, 9, '#fff7dc'), T(68, y, 'J12.1  +', 9, ha='center', weight='bold'), T(68, y + 6, 'J12.2  −', 9, ha='center', weight='bold')
    ax.annotate('', (96, y), (76, y), arrowprops=dict(arrowstyle='-|>', lw=1.6, color=INK)), T(86, y - 1.5, 'input protection', 7.6, ha='center', color=SOFT)
    box(ax, 96, y - 1.6, 20, 3.2), T(106, y, 'SW1 with shunt', 8.5, ha='center'), T(118, y, 'fit or remove only with the supply output off', 8, color=SOFT)
    T(86, y + 6, 'J17 (marker): NOT FITTED, so J12 is the only place on the board where this plug fits.', 9, weight='bold')
    save(fig, 'wiring_diagram')


def holes():
    fig, axs = plt.subplots(2, 1, figsize=(14, 18.9))
    fig.subplots_adjust(left=0.03, right=0.985, top=0.965, bottom=0.018, hspace=0.1)
    used = set(c.HOLE.values())
    for k, ax in enumerate(axs):
        mir = k == 1
        X = (lambda v: 32 - v) if mir else (lambda v: v)
        ax.set_xlim(-0.4, 32.4), ax.set_ylim(21.1, -0.9), ax.set_aspect('equal'), ax.axis('off')
        ax.add_patch(Rectangle((1 - 1.9 / P, 1 - 2.14 / P), 80 / P, 50 / P, fc='#fbf6ea', ec='#8a7a55', lw=1.4, zorder=0))
        pad, small, big = [], [], []
        for x in range(1, 32):
            ax.text(X(x), -0.25, x, ha='center', va='center', fontsize=8, color=SOFT)
            for r in range(1, 20):
                if any(abs(x - q[0]) < 1 and abs(r - q[1]) < 1 for q in c.DRILL.values()):
                    continue
                pad.append(Rectangle((X(x) - 0.33, r - 0.33), 0.66, 0.66) if x % 5 == 1 or r % 5 == 0 else Circle((X(x), r), 0.35))
                (big if (x, r) in used else small).append(Circle((X(x), r), 0.19))
        for q, fc, z in ((pad, '#e3c98f', 1), (small, 'white', 1.5), (big, INK, 6)):
            ax.add_collection(PatchCollection(q, facecolor=fc, edgecolor='none', zorder=z))
        for r in range(1, 20):
            for x in (-0.15, 32.15):
                ax.text(x, r, r, ha='center', va='center', fontsize=8, color=SOFT)
        for n, q in c.DRILL.items():
            ax.add_patch(Circle((X(q[0]), q[1]), 1.6 / P, fc='white', ec=INK, lw=1.2, zorder=6.5))
            ax.text(X(q[0]), q[1], {'guard screw': 'screw', 'cable tie': 'tie'}.get(n, 'foot'), ha='center', va='center', fontsize=7.5, zorder=7)
        ax.set_title('Component side: parts' if not mir else 'Solder side (board turned over left to right): wires. Black dots are the leads and pins from above.', fontsize=13, weight='bold', loc='left', pad=4)
    ax = axs[0]
    for n, b in bodies().items():
        if 'screw' in n:
            continue
        if n.startswith('guard'):
            ax.add_patch(Rectangle((b[0], b[1]), b[2] - b[0], b[3] - b[1], fc=PLASTIC, ec='#2f6f5b', lw=0.9, zorder=5.8 if 'wall' in n else 1.8, alpha=1 if 'wall' in n else 0.75))
            continue
        fc = {'X': '#3b3f46', 'J': '#3b3f46', 'R': '#a9cbe8', 'F': '#f3c14b', 'D': '#555b66', 'C': '#c7d9c0', 'U': '#d9c6e6'}[n[0]]
        w, h = b[2] - b[0], b[3] - b[1]
        m = 0.06 if n.startswith('RH') else 0
        ax.add_patch(Circle(((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), w / 2, fc=fc, ec=INK, lw=1, zorder=4, alpha=0.95) if n in ('CH1', 'CH4') else
                     Rectangle((b[0], b[1] + m), w, h - 2 * m, fc=fc, ec=INK, lw=1, zorder=4, alpha=0.95))
        if n[:2] in ('RH', 'FH', 'DH', 'CH'):
            ax.text((b[0] + b[2]) / 2, (b[1] + b[3]) / 2, n, ha='center', va='center', fontsize=9, zorder=8, weight='bold', color='white' if n[0] == 'D' else INK, rotation=90 if n in ('CH2', 'CH3') else 0)
    b = bodies()['UH1']
    ax.add_patch(Rectangle((b[0], b[1]), b[2] - b[0], 0.42, fc='#8d8f96', ec=INK, lw=0.8, zorder=4.5))
    ax.text(20, b[1] - 0.25, 'UH1, metal tab on this side', ha='center', va='center', fontsize=8.5, weight='bold', zorder=9)
    for x, s in ((19, 'IN'), (20, 'GND'), (21, 'OUT')):
        ax.text(x, 3.5, s, ha='center', va='center', fontsize=8, zorder=9, weight='bold')
    for d in ('DH1', 'DH2'):
        b, a, q = bodies()[d], c.HOLE[d + '.A'], c.HOLE[d + '.K']
        ax.add_patch(Rectangle((b[2] - 0.42, b[1]), 0.22, b[3] - b[1], fc='white', ec='none', zorder=5))
        ax.plot([a[0], q[0]], [a[1], q[1]], color='#777', lw=2, zorder=3)
    for n in range(1, 13):
        ax.plot([14, 18], [7 + n, 7 + n], color='#777', lw=2, zorder=3)
    ax.plot([7, 9], [3, 3], color='#777', lw=2, zorder=3)
    ax.text(21.9, 7, '+', fontsize=13, weight='bold', ha='center', va='center', zorder=9), ax.text(16, 2.2, '+', fontsize=13, weight='bold', ha='center', va='center', zorder=9)
    ax.add_patch(Rectangle((21 - 1.38 / P, 11 - 1.59 / P), 18 / P, 23.5 / P, fc='#cfe0f7', alpha=0.45, ec='#1f4e8c', lw=1.6, ls='--', zorder=5))
    ax.add_patch(Rectangle((24 - 1.76, 11 - 3.09 / P), 3.52, 2.6, fc='#c9ccd2', ec=INK, lw=1, zorder=5.5, alpha=0.75)), ax.text(24, 10.35, 'USB-C port', ha='center', va='center', fontsize=9, zorder=9)
    ax.text(24, 14.6, 'ESP32-S3-Zero\non top, chip side up', ha='center', va='center', fontsize=10, zorder=9, weight='bold'), ax.text(24, 18.6, 'antenna at the board edge', ha='center', va='center', fontsize=8.5, zorder=9)
    ax.text(26.35, 7, 'USB guard,\n36 mm high', ha='left', va='center', fontsize=9.5, weight='bold', color='#2f6f5b', zorder=9), ax.text(30.4, 14.5, 'finger\nnotch', ha='center', va='center', fontsize=8.5, color='#2f6f5b', zorder=9)
    ax.annotate('', (28.7, 14.5), (29.7, 14.5), arrowprops=dict(arrowstyle='-|>', lw=1.4, color='#2f6f5b'), zorder=9)
    for r in WT:
        q = c.HOLE.get(r['Module position'])
        if q:
            left = q[0] == 21
            s = 'KEY' if r['Net'] == 'SOCKET_KEY' else r['Module pad'].replace('GPIO', '')
            ax.text(q[0] + (0.62 if left else -0.62), q[1], s, ha='left' if left else 'right', va='center', fontsize=8.5, zorder=9, weight='bold', color='#b03020' if s == 'KEY' else INK)
    for n in range(1, 15):
        q = c.HOLE[f'JH1.{n}']
        ax.text(q[0] + (-0.62 if n % 2 else 0.62), q[1], n, ha='right' if n % 2 else 'left', va='center', fontsize=8.5, color='white', zorder=9, weight='bold')
    ax.add_patch(Rectangle((8.62, 13.1), 0.26, 1.8, fc='#fbf6ea', ec=INK, lw=0.8, zorder=6)), ax.text(8.4, 14, 'notch', rotation=90, ha='right', va='center', fontsize=8, zorder=9), ax.text(10.5, 9.8, 'JH1', ha='center', va='center', fontsize=10, weight='bold', color='white', zorder=9)
    ax.text(10.2, 7, 'JH2 (RUN_OK wire to TP10)', ha='right', va='center', fontsize=9.5, weight='bold', zorder=9)
    ax.annotate('ribbon leaves\nto the left, over\nthe carrier edge,\nto J11', (0.4, 13), (4.6, 13), fontsize=9.5, ha='center', va='center', arrowprops=dict(arrowstyle='-|>', lw=1.8, color=INK), zorder=9)
    for y, col in ((3, 'red'), (4, 'black')):
        ax.plot([-0.1, 6], [y, y], color=COL[col], lw=3.2, zorder=4)
    ax.text(6.6, 1.5, 'host lead 8.5 V: red 6/3, black 6/4', fontsize=9.5, ha='center', zorder=9, bbox=dict(boxstyle='round,pad=0.12', fc='white', ec='none', alpha=0.85))
    ax = axs[1]
    for n, net, path in c.BARE:
        wire(ax, [32 - x for x, _ in path], [r for _, r in path], 'bare', 4.2, 3)
    for w in c.wires():
        q = c.route(w)
        wire(ax, [32 - x for x, _ in q], [r for _, r in q], w[6], 2.0, 4)
    lab = dict(fontsize=8, zorder=9, va='center', bbox=dict(boxstyle='round,pad=0.12', fc='white', ec='none', alpha=0.8))
    for r in WT:
        q = c.HOLE.get(r['Module position'])
        if q:
            left = q[0] == 21
            g = f"{r['Module position']}  {'key' if r['Net'] == 'SOCKET_KEY' else r['Module pad']}"
            ax.text(32 - q[0] - 0.42, q[1] - (0.4 if left else 0), g, ha='right', **lab)
    for n in range(1, 13):
        ax.text(16, 7 + n, f'RH{n}', ha='center', **lab)
    ax.text(32 - 10.4, 7, 'JH2', ha='left', **lab)
    for n in range(1, 15):
        q = c.HOLE[f'JH1.{n}']
        ax.text(32 - q[0] + (0.55 if n % 2 else 0), q[1] - (0 if n % 2 else 0.42), n, ha='left' if n % 2 else 'center', **lab)
    for s, x, r, ha in (('red lead', 5.6, 2.45, 'left'), ('black lead', 5.6, 4.6, 'left'), ('FH1', 8, 2.35, 'center'), ('DH1', 12, 2.35, 'center'), ('+ CH4', 16, 2.35, 'center'), ('IN', 19, 2.35, 'center'), ('GND', 20, 2.35, 'center'),
                        ('OUT', 21, 2.35, 'center'), ('DH2', 19, 5, 'center'), ('+ CH1 −', 20.5, 6.45, 'center'), ('CH2', 23.6, 11.5, 'right'), ('CH3', 6.6, 15.5, 'left'), ('5 V bus', 21.45, 5.9, 'right'), ('GND bus', 19.55, 8.6, 'left')):
        ax.text(32 - x, r, s, ha=ha, **lab)
    save(fig, 'carrier_hole_map')


def guard():
    """Side view to scale: docked, plug in the port straight, plug in the port at the worst tilt."""
    m, g = c.MOD, c.GUARD
    pin, z1 = 6.1, m['plastic'] + 6.1
    fig, axs = plt.subplots(1, 3, figsize=(19, 7.2))
    fig.subplots_adjust(left=0.01, right=0.995, top=0.86, bottom=0.03, wspace=0.03)
    front, rear = c.guard_walls()['front'][2], c.guard_walls()['rear'][0]
    f = c.Y1 - m['edge']
    # module side view, tips at height 0, y along the board
    plug = [(f - m['over'] - 24, f - m['over'] - 6.4, z1 + 1 + 1.6 - 3.25, z1 + 1 + 1.6 + 3.25, '#eeeeee'), (f - m['over'] - 6.4, f - m['over'] + .3, z1 + 1.4, z1 + 3.8, '#b9bdc6')]
    thin = [(f - m['over'] - 8, f - m['over'] + .3, z1 + 1.4, z1 + 3.8, '#b9bdc6')]
    base = [(c.Y1 + i * P - .32, c.Y1 + i * P + .32, 0, pin, '#e8c559') for i in range(9)]
    base += [(c.Y1 - P / 2, c.Y1 + 8.5 * P, pin, z1, '#22252b'), (f, f + m['length'], z1, z1 + 1, '#2f6db3'), (f - m['over'], f + m['port_in'], z1 + 1, z1 + 4.2, '#c9ccd2')]
    import math
    from check_carrier_a08 import module, turn
    import numpy as np
    pts, tips = module(pin, m['plastic'], 1.0, 3.2, (2.4, 8.3, 8.0))

    def rest(tilt):
        """lowest position of the tilted module between the walls, moved along the board only"""
        walls = [w for v in c.guard_walls().values() for w in v]
        hit = lambda y, w: (y > w[2]) & (y < w[3]) & (q[:, 0] + c.CX > w[0]) & (q[:, 0] + c.CX < w[1])
        r = turn(0, tilt, 0)
        q, t = pts @ r.T, tips @ r.T
        best = (99, 0)
        for d in np.arange(-6, 6.01, 0.1):
            y = q[:, 1] + d + c.Y1 + 4 * P
            z = max([-t[:, 2].min()] + [w[4] - q[hit(y, w), 2].min() for w in walls if hit(y, w).any()])
            best = min(best, (z + t[:, 2].min(), d, z))
        return best
    tilts = [(rest(-a), -a) for a in range(8, 33)]
    worst = min(tilts)
    for k, ax in enumerate(axs):
        ax.set_xlim(-4, 56), ax.set_ylim(-5, 48), ax.set_aspect('equal'), ax.axis('off')
        ax.add_patch(Rectangle((8, -1.6), c.Y1 + 18 * 0 + 8 * P + 2.14 - 8 + 0, 1.6, fc='#dcc894', ec=INK)), ax.text(30, -3.4, 'carrier board', ha='center', fontsize=10)
        for w in (front, rear):
            ax.add_patch(Rectangle((w[2], 0), w[3] - w[2], w[4], fc=PLASTIC, ec='#2f6f5b', zorder=4))
        ax.add_patch(Rectangle((c.guard_feet()[0][2], 0), front[2] - c.guard_feet()[0][2], 3, fc=PLASTIC, ec='#2f6f5b', zorder=4))
        for i in range(9):
            y = c.Y1 + P * i
            ax.add_patch(Rectangle((y - P / 2, 0), P, c.SOCKET, fc='#3b3f46', ec='#777', lw=0.6, zorder=3))
            if i == 5:
                ax.add_patch(Rectangle((y - .32, c.SOCKET - 5), .64, 5, fc='#e04b3a', ec='none', zorder=5))
        if k == 0:
            tilt, d, z = 0, 0, c.SOCKET - pin
        elif k == 1:
            tilt, d, z = 0, 0, g['height'] - (z1 + 1.6 + 1 - 3.25)
        else:
            (low, d, z), tilt = worst
        a = math.radians(tilt)
        o = c.Y1 + 4 * P
        turned = lambda y, h: ((y - o) * math.cos(a) - h * math.sin(a) + o + d, (y - o) * math.sin(a) + h * math.cos(a) + z)
        for i, (y0, y1, h0, h1, fc) in enumerate(base + ([] if k == 0 else plug if k == 1 else thin)):
            if k == 0 and i == 5:
                continue
            ax.add_patch(Polygon([turned(*q) for q in ((y0, h0), (y1, h0), (y1, h1), (y0, h1))], closed=True, fc=fc, ec=INK if h1 - h0 < 4 or fc[1] in '2e' else 'none', lw=0.8, zorder=5 if fc != '#e8c559' else 2.8 if k == 0 else 5))
        if k == 0:
            ax.annotate('', (front[3], 20), (f - m['over'], 20), arrowprops=dict(arrowstyle='<->', lw=1.2), zorder=9), ax.text(35.5, 31, '0.6 mm free in front\nof the port, a plug\nneeds more than 6 mm', ha='center', va='center', fontsize=11)
            ax.annotate('', ((front[3] + f - m['over']) / 2, 20.4), (29, 28), arrowprops=dict(arrowstyle='-|>', lw=1.2), zorder=9)
            ax.set_title('Module docked: no plug can reach the port', fontsize=13, weight='bold')
        else:
            low = min(turned(q[1], 0)[1] for q in [(0, c.Y1 + i * P) for i in range(9)])
            ax.plot([20, 52], [c.SOCKET, c.SOCKET], color=INK, lw=0.8, ls=':'), ax.plot([20, 52], [low, low], color=INK, lw=0.8, ls=':', zorder=9)
            ax.annotate('', (51.5, c.SOCKET), (51.5, low), arrowprops=dict(arrowstyle='<->', lw=1.4)), ax.text(52.2, (c.SOCKET + low) / 2, f'{low - c.SOCKET:.1f}\nmm', ha='left', va='center', fontsize=10)
            ax.set_title('Plug in the port: it rests on the front wall' if k == 1 else f'Thinnest plug, tilted {-tilt}°: the pins still stay above the sockets', fontsize=13, weight='bold')
        ax.text(c.Y1 + 5 * P, 1.2, 'key', color='#e04b3a', fontsize=9, ha='center', zorder=9, weight='bold')
    fig.text(0.012, 0.95, 'USB guard, 36 mm high, section through the middle, to scale. Pins of 6.1 mm drawn. Module thickness, port height and pin length are assumed: check them on the real module.', fontsize=11, color=SOFT)
    save(fig, 'usb_guard')


if __name__ == '__main__':
    todo = dict(wiring=wiring, holes=holes, guard=guard)
    for n in sys.argv[1:] or todo:
        todo[n]()
