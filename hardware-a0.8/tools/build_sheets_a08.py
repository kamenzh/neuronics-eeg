#!/usr/bin/env python3
"""A0.8 build sheets: one set of pages per build (base, expansion), one stage after the other.

Each page shows the board as saved, with the parts of the current stage in colour, the parts
already fitted in grey and the later ones as thin outlines. The list under the drawing gives
value, count and references for every step. Stage data comes from assembly-a08.json through
assembly_data_a08.py, geometry from the saved board (loaded, never saved).

    python hardware-a0.8/tools/build_sheets_a08.py [OUT.pdf] [--png DIR]
"""
import csv
import sys
import textwrap
from pathlib import Path

from a08_common import A08, mpn_for
from assembly_data_a08 import Model
from assembly_drawing_a08 import POLARISED, POLARISED_REFS, dump

OUT = A08 / 'assembly' / 'Build-sheets.pdf'
COLOURS = ['#0072b2', '#d55e00', '#009e73', '#b8860b', '#cc4c99', '#56a0d3', '#7a4fb5']      # one per step, colour-blind safe order
PAPER = (210, 297)
MAX_PARTS = 45            # a stage with more parts is split into board quarters
READINGS = 'Meter-readings.csv'                    # its name in the hand-assembly archive
EXTRA_PIN = ('expansion', '1.4', 'SW1', '2')       # single pin of the extras list, a contact for the tests
NAMES = {'base': 'BASE (top of the stack, or used alone)', 'expansion': 'EXPANSION (below the base)'}


def group_text(model, slot, refs):
    """[(value, mpn, marking, refs)] in list order, same MPN together."""
    out = []
    for r in refs:
        g = model.group[r]
        mpn = mpn_for(g, slot)
        if out and out[-1][1] == mpn:
            out[-1][3].append(r)
        else:
            out.append([g['value'], mpn, model.src['markings'].get(mpn, {}).get('marking', ''), [r]])
    return out


def meter_text(readings, build, stage):
    """Which steps of this stage end with meter readings, in the words of the page footer."""
    steps = sorted({r['After step'] for r in readings if r['Build'] == build and r['After step'].split('.')[0] == stage and '.' in r['After step']})
    if not steps:
        return 'No meter checks after this stage. Go on without power.'
    return (f'Meter checks without power after step {" and after step ".join(steps)}: see {READINGS} (in the project: assembly/readings-a08.csv).\n'
            'If a resistance is too low, swap the leads: the higher reading counts.')


def plot(d, out, png=None):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    from matplotlib.patches import Circle, Polygon
    model = Model()
    parts = {p['ref']: p for p in d['parts']}
    with open(A08 / 'assembly' / 'readings-a08.csv', encoding='utf-8-sig', newline='') as f:
        readings = list(csv.DictReader(f))
    corners = next(pts for n, pts in parts[EXTRA_PIN[2]]['pads'] if n == EXTRA_PIN[3])
    pin = tuple(sum(q[j] for q in corners) / len(corners) for j in (0, 1))
    meta = {'Title': 'Neuronic A0.8 RC3.1 build sheets (review candidate, held)', 'Creator': 'build_sheets_a08.py',
            'Producer': None, 'CreationDate': None, 'ModDate': None}
    pages, problems, smallest = 0, [], 99.0
    with PdfPages(out, metadata=meta) as pdf:
        for build in model.src['builds']:
            have, slot, done, drawn = model.refs(build), model.slots(build)[0], set(), set()
            for st in model.src['stages']:
                steps = [(s, [r for r in s['refs'] if r in have]) for s in st['steps']]
                now = [r for _, refs in steps for r in refs]
                if len(now) > MAX_PARTS:
                    views = [('upper left', 48, 49, 98, 101), ('upper right', 95, 49, 145, 101),
                             ('lower left', 48, 99, 98, 151), ('lower right', 95, 99, 145, 151)]
                else:
                    b = [parts[r]['bbox'] for r in now]
                    if build == EXTRA_PIN[0] and str(st['stage']) == EXTRA_PIN[1][0]:
                        b.append((*pin, *pin))
                    x0, y0, x1, y1 = min(q[0] for q in b) - 4, min(q[1] for q in b) - 4, max(q[2] for q in b) + 4, max(q[3] for q in b) + 4
                    grow = max(0, 40 - (x1 - x0)) / 2, max(0, 32 - (y1 - y0)) / 2
                    views = [('', max(48, x0 - grow[0]), max(49, y0 - grow[1]), min(145, x1 + grow[0]), min(151, y1 + grow[1]))]
                lines = []
                for i, (s, refs) in enumerate(steps):
                    if not refs:
                        continue
                    lines.append((COLOURS[i], 'bold', f'{s["step"]}  {s["name"]}  ({len(refs)})'))
                    if s.get('note'):
                        lines += [(None, 'italic', t) for t in textwrap.wrap(s['note'], 132, initial_indent='      ', subsequent_indent='      ')]
                    for value, mpn, marking, rr in group_text(model, slot, refs):
                        text = f'{len(rr)} x {value}  [{mpn}{", marked " + marking if marking else ""}]: ' + ' '.join(rr)
                        lines += [(None, 'normal', t) for t in textwrap.wrap(text, 128, initial_indent='      ', subsequent_indent='            ')]
                step_colour = {r: COLOURS[i] for i, (_, refs) in enumerate(steps) for r in refs}
                room = 24                               # list lines that fit under a drawing
                chunks = [lines[i:i + (room if i == 0 else 78)] for i in ([0] if len(lines) <= room else [0])]
                rest = lines[room:]
                for v, (vname, x0, y0, x1, y1) in enumerate(views):
                    fig = plt.figure(figsize=(PAPER[0] / 25.4, PAPER[1] / 25.4))
                    listing = chunks[0] if v == 0 else []
                    bottom = .05 + (.0118 * len(listing) + .015 if listing else .0)
                    area = (.03, bottom, .94, .915 - bottom)
                    ax = fig.add_axes(area)
                    top_side = st['side'] == 'F'
                    ax.set_xlim(*((x0, x1) if top_side else (x1, x0)))
                    ax.set_ylim(y1, y0)
                    ax.set_aspect('equal')
                    ax.axis('off')
                    k = min(area[2] * PAPER[0] / (x1 - x0), area[3] * PAPER[1] / (y1 - y0))
                    ax.apply_aspect()
                    frame = ax.get_window_extent(fig.canvas.get_renderer())
                    for a, c in d['edges']:
                        ax.plot([a[0], c[0]], [a[1], c[1]], color='black', lw=1.0)
                    for p in d['parts']:
                        r = p['ref']
                        if p['side'] != st['side'] or (r not in have and p['variant'] != 'ALL' and r[:2] != 'TP' and r not in model.parts):
                            continue
                        colour = step_colour.get(r)
                        old = r in done
                        fc, ec, lw = (colour, colour, .8) if colour else ('#bdbdbd', '#9a9a9a', .5) if old else ('#f0f0f0', '#cfcfcf', .4)
                        for _, pts in p['pads']:
                            ax.add_patch(Polygon(pts, closed=True, fc=fc, ec=ec, lw=.3, alpha=.7 if colour else .8, zorder=2))
                        for pts in p['fab']:
                            ax.plot([q[0] for q in pts], [q[1] for q in pts], color=ec if colour or old else '#d5d5d5', lw=lw, zorder=3)
                        bx0, by0, bx1, by1 = p['bbox']
                        if not colour or bx0 < x0 - .5 or bx1 > x1 + .5 or by0 < y0 - .5 or by1 > y1 + .5:
                            continue
                        one = [pts for n, pts in p['pads'] if n == '1']
                        if one and (r.startswith(POLARISED) or r in POLARISED_REFS):
                            cx, cy = (sum(q[j] for q in one[0]) / len(one[0]) for j in (0, 1))
                            ax.add_patch(Circle((cx, cy), .3, fc='black', ec='white', lw=.5, zorder=9))
                        w, h = bx1 - bx0, by1 - by0
                        chip = r[0] in 'UQDY'                   # leave the pads and the pin-1 dot of a chip visible
                        size = max(min(min(w, h) * (.36 if chip else .6), max(w, h) * (.6 if chip else 1) / (.68 * len(r))) * k / .3528, 4.5)
                        size = min(size, 11)
                        ax.text((bx0 + bx1) / 2, (by0 + by1) / 2, r, ha='center', va='center', fontsize=size, fontweight='bold',
                                rotation=90 if h > 1.4 * w else 0, zorder=8, clip_on=True,
                                bbox=dict(boxstyle='square,pad=0.02', fc='white', ec='none', alpha=.6))
                        smallest = min(smallest, size)
                        drawn.add(r)
                    if build == EXTRA_PIN[0] and str(st['stage']) == EXTRA_PIN[1][0]:
                        ax.add_patch(Circle(pin, .9, fc='none', ec='#a02b23', lw=2, zorder=10))
                        ax.annotate(f'Step {EXTRA_PIN[1]}:\nextra pin\nin hole {EXTRA_PIN[3]}\nof {EXTRA_PIN[2]}', pin, (pin[0] - 11, pin[1]), ha='center', va='center',
                                    fontsize=8, fontweight='bold', color='#a02b23', zorder=11, arrowprops=dict(arrowstyle='-|>', color='#a02b23', lw=1.6),
                                    bbox=dict(boxstyle='round,pad=0.25', fc='white', ec='#a02b23'))
                    side = 'top side' if top_side else 'underside, board flipped like a book'
                    fig.text(.04, .966, f'Neuronic A0.8 RC3.1 build sheet  |  {NAMES[build]}', fontsize=11.5, fontweight='bold')
                    fig.text(.04, .947, f'Stage {st["stage"]}: {st["name"]}{", " + vname if vname else ""}', fontsize=10.5, fontweight='bold')
                    fig.text(.04, .932, f'{side}, about {k:.1f}:1 on A4. Colour: this stage. Grey: already fitted. Black dot: pin 1.', fontsize=8)
                    fig.text(.04, .919, 'FABRICATION HOLD. Bench prototype, dummy signals only. No body connection.', fontsize=8, fontweight='bold', color='#a02b23')
                    y = bottom - .012
                    for colour, style, text in listing:
                        fig.text(.04, y, text, fontsize=7, color=colour or 'black', fontweight='bold' if style == 'bold' else 'normal',
                                 fontstyle='italic' if style == 'italic' else 'normal')
                        y -= .0118
                    if rest and v == 0:
                        fig.text(.04, .034, 'The list continues on the last page of this stage.', fontsize=7, fontstyle='italic')
                    fig.text(.04, .013, meter_text(readings, build, str(st['stage'])), fontsize=6.5, linespacing=1.35)
                    pages += 1
                    pdf.savefig(fig)
                    if png:
                        fig.savefig(str(Path(png) / f'build-{build}-{st["stage"]}-{v + 1}.png'), dpi=110)
                    plt.close(fig)
                if rest:
                    fig = plt.figure(figsize=(PAPER[0] / 25.4, PAPER[1] / 25.4))
                    fig.text(.04, .966, f'Neuronic A0.8 RC3.1 build sheet  |  {NAMES[build]}', fontsize=11.5, fontweight='bold')
                    fig.text(.04, .947, f'Stage {st["stage"]}: {st["name"]}, list continued', fontsize=10.5, fontweight='bold')
                    fig.text(.04, .932, 'FABRICATION HOLD. Bench prototype, dummy signals only. No body connection.', fontsize=8, fontweight='bold', color='#a02b23')
                    y = .912
                    for colour, style, text in rest:
                        fig.text(.04, y, text, fontsize=7.5, color=colour or 'black', fontweight='bold' if style == 'bold' else 'normal',
                                 fontstyle='italic' if style == 'italic' else 'normal')
                        y -= .0125
                    if y < .03:
                        problems.append(f'{build} stage {st["stage"]}: the list does not fit')
                    pages += 1
                    pdf.savefig(fig)
                    if png:
                        fig.savefig(str(Path(png) / f'build-{build}-{st["stage"]}-list.png'), dpi=110)
                    plt.close(fig)
                done |= set(now)
            if drawn != have:
                problems.append(f'{build}: not labelled on any page: {sorted(have - drawn)}')
    if smallest < 3.2:
        problems.append(f'smallest label {smallest:.1f} pt')
    return pages, problems, smallest


def main():
    args = sys.argv[1:]
    png = None
    if '--png' in args:
        i = args.index('--png')
        png = args[i + 1]
        del args[i:i + 2]
        Path(png).mkdir(parents=True, exist_ok=True)
    out = Path(args[0]) if args else OUT
    out.parent.mkdir(exist_ok=True)
    pages, problems, smallest = plot(dump(), out, png)
    for p in problems:
        print('  FAIL', p)
    print(f'build sheets {"FAIL" if problems else "PASS"}: {pages} A4 pages, smallest label {smallest:.1f} pt; written {out.name}')
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
