#!/usr/bin/env python3
"""Write the three A0.6-specific footprints into hardware-a0.6/footprints.

Each footprint cites the drawing it follows. Run with any Python 3; stdlib only.
The A0.5 footprints are never modified; generate_a06.py copies them read-only.

  PinHeader_2x07_P2.54mm_Vertical_KeyShroud  J11 (2 x 7, pad 2 isolated key)
  JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical     J17 marker connector
  Oscillator_SiT8008_5032_HandSolder         Y1 2.048 MHz oscillator
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'footprints'
# JLCPCB legend minimum line width. Review L-05 (milestone 6) raised every footprint
# silkscreen stroke from 0.12 mm; widen_silk() applies the same rule to the A0.5 copies.
SILK_MIN = 0.15


def widen_silk(text, minimum=SILK_MIN):
    """Raise silkscreen stroke widths below `minimum` in footprint or board S-expression text."""
    out, pos = [], 0
    for m in re.finditer(r'\((fp_line|fp_rect|fp_arc|fp_circle|fp_poly)\b', text):
        if m.start() < pos:
            continue
        depth, j = 0, m.start()
        while True:
            if text[j] == '(':
                depth += 1
            elif text[j] == ')':
                depth -= 1
                if depth == 0:
                    break
            j += 1
        block = text[m.start():j + 1]
        if re.search(r'\(layer "[FB]\.SilkS"\)', block):
            block = re.sub(r'\(width ([0-9.]+)\)', lambda w: f'(width {minimum:g})'
                           if 0 < float(w.group(1)) < minimum else w.group(0), block)
        out += [text[pos:m.start()], block]
        pos = j + 1
    return ''.join(out) + text[pos:]


def line(x1, y1, x2, y2, layer, width):
    return (f'\t(fp_line (start {x1:g} {y1:g}) (end {x2:g} {y2:g}) '
            f'(stroke (width {width:g}) (type solid)) (layer "{layer}"))')


def rect(x1, y1, x2, y2, layer, width):
    return '\n'.join([line(x1, y1, x2, y1, layer, width), line(x2, y1, x2, y2, layer, width),
                      line(x2, y2, x1, y2, layer, width), line(x1, y2, x1, y1, layer, width)])


def text(kind, value, x, y, layer, size=1.0, hide=False):
    h = ' (hide yes)' if hide else ''
    if kind == 'user':
        return (f'\t(fp_text user "{value}" (at {x:g} {y:g} 0) (layer "{layer}")'
                f' (effects (font (size {size:g} {size:g}) (thickness 0.15))))')
    return (f'\t(property "{kind}" "{value}" (at {x:g} {y:g} 0) (layer "{layer}"){h}'
            f' (effects (font (size {size:g} {size:g}) (thickness 0.15))))')


def footprint(name, descr, tags, attr, body):
    return '\n'.join([
        f'(footprint "{name}"', '\t(version 20241229)', '\t(generator "neuronic_a06_make_footprints")',
        '\t(layer "F.Cu")', f'\t(descr "{descr}")', f'\t(tags "{tags}")', *body,
        f'\t(attr {attr})', '\t(embedded_fonts no)', ')', ''])


def header_2x7():
    # Wuerth WR-PHD 2.54 mm dual header family drawing (61301221121 rev 002.000,
    # 2025-11-08, "Recommended Hole Pattern": 1.10 +/-0.15 mm finished hole,
    # 2.54 mm pitch). The 14-pin member 61301421121 uses the same family pattern
    # with Pl = 15.24 mm [assumption until the 613014 sheet is in hand].
    # Courtyard and F.Fab also cover a shrouded 2 x 7 box header (about
    # 25.4 x 8.9 mm body for 14 pins, assumption) so either part fits without a
    # respin. Pad 2 is the keyed, unconnected position (A0.5 contract).
    body = [text('Reference', 'REF**', 1.27, -6.2, 'F.SilkS'),
            text('Value', 'PinHeader_2x07_P2.54mm_Vertical_KeyShroud', 1.27, 21.6, 'F.Fab')]
    cx, cy = 1.27, 7.62
    body.append(rect(-1.38, -1.38, 3.92, 16.62, 'F.SilkS', SILK_MIN))
    body.append(line(-1.9, -1.9, -1.9, 0.0, 'F.SilkS', SILK_MIN))
    body.append(line(-1.9, -1.9, 0.0, -1.9, 'F.SilkS', SILK_MIN))
    body.append(rect(cx - 4.45, cy - 12.7, cx + 4.45, cy + 12.7, 'F.Fab', 0.1))
    body.append(rect(-1.27, -1.27, 3.81, 16.51, 'F.Fab', 0.1))
    body.append(rect(cx - 4.95, cy - 13.2, cx + 4.95, cy + 13.2, 'F.CrtYd', 0.05))
    body.append(text('user', '${REFERENCE}', cx, cy, 'F.Fab'))
    for i in range(14):
        num = i + 1
        x = 0 if num % 2 else 2.54
        y = (i // 2) * 2.54
        shape = 'rect' if num == 1 else 'circle'
        body.append(f'\t(pad "{num}" thru_hole {shape} (at {x:g} {y:g}) (size 1.7 1.7) (drill 1.1) '
                    f'(layers "*.Cu" "*.Mask") (remove_unused_layers no))')
    return footprint('PinHeader_2x07_P2.54mm_Vertical_KeyShroud',
                     'J11 2x7 2.54 mm vertical header, Wuerth WR-PHD 1.10 mm hole pattern; '
                     'courtyard admits a shrouded box header; pad 2 is the keyed unconnected position',
                     'Neuronic A0.6 J11 pin header 2x07 keyed', 'through_hole', body)


def jst_xh_3():
    # JST XH drawing eXH.pdf, top-entry PC board layout (p.1 of the copy read by the
    # second-agent check, 2026-12-07): 2.50 mm pitch; holes 0.9 +0.1/-0 mm for three
    # or more circuits (1.0 +0.1/-0 for two). 0.95 mm sits mid-tolerance and equals
    # the KiCad library B3B footprint.
    # Body outline follows the A0.5 B2B footprint (KiCad generator), widened by one pitch.
    body = [text('Reference', 'REF**', 2.5, -3.55, 'F.SilkS'),
            text('Value', 'JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical', 2.5, 4.6, 'F.Fab')]
    body.append(rect(-2.56, -2.46, 7.56, 3.51, 'F.SilkS', SILK_MIN))
    body.append(line(-2.85, -2.75, -2.85, -1.5, 'F.SilkS', SILK_MIN))
    body.append(line(-2.85, -2.75, -1.6, -2.75, 'F.SilkS', SILK_MIN))
    body.append(rect(-2.45, -2.35, 7.45, 3.4, 'F.Fab', 0.1))
    body.append(rect(-2.95, -2.85, 7.95, 3.9, 'F.CrtYd', 0.05))
    body.append(text('user', '${REFERENCE}', 2.5, 2.7, 'F.Fab'))
    for i in range(3):
        shape = 'roundrect (roundrect_rratio 0.147)' if i == 0 else 'oval'
        body.append(f'\t(pad "{i + 1}" thru_hole {shape} (at {2.5 * i:g} 0) (size 1.7 2) (drill 0.95) '
                    f'(layers "*.Cu" "*.Mask") (remove_unused_layers no))')
    return footprint('JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical',
                     'JST XH B3B-XH-A, 3 circuits, top entry, 0.95 mm holes (JST 0.9 +0.1/-0 for 3 or more circuits)',
                     'Neuronic A0.6 J17 JST XH vertical', 'through_hole', body)


def sit8008_5032():
    # SiTime SiT8008 datasheet rev 1.11 p.8, 5.0 x 3.2 mm package: recommended land
    # pattern 1.5 x 1.6 mm pads at 2.54 mm (x) by 2.2 mm (y) centres; top view pin 1
    # bottom left, pin 2 bottom right, pin 3 top right, pin 4 top left.
    # Pin functions p.2: 1 OE, 2 GND, 3 OUT, 4 VDD.
    # Hand-solder variant: each pad lengthened 0.4 mm outward in y (1.5 x 2.0 mm,
    # centres +/-1.3 mm), keeping the 0.6 mm inner gap of the recommended pattern.
    body = [text('Reference', 'REF**', 0, -3.4, 'F.SilkS'),
            text('Value', 'Oscillator_SiT8008_5032_HandSolder', 0, 3.6, 'F.Fab')]
    body.append(rect(-2.5, -1.6, 2.5, 1.6, 'F.Fab', 0.1))
    body.append(line(-2.5, 1.0, -1.9, 1.6, 'F.Fab', 0.1))
    body.append(line(-0.3, -1.75, 0.3, -1.75, 'F.SilkS', SILK_MIN))
    body.append(line(-0.3, 1.75, 0.3, 1.75, 'F.SilkS', SILK_MIN))
    body.append(line(-2.65, 1.75, -2.65, 2.55, 'F.SilkS', SILK_MIN))
    body.append(rect(-2.9, -2.6, 2.9, 2.6, 'F.CrtYd', 0.05))
    body.append(text('user', '${REFERENCE}', 0, 0, 'F.Fab', 0.8))
    for num, (x, y) in {1: (-1.27, 1.3), 2: (1.27, 1.3), 3: (1.27, -1.3), 4: (-1.27, -1.3)}.items():
        body.append(f'\t(pad "{num}" smd roundrect (at {x:g} {y:g}) (size 1.5 2) (layers "F.Cu" "F.Mask" "F.Paste") '
                    f'(roundrect_rratio 0.1))')
    return footprint('Oscillator_SiT8008_5032_HandSolder',
                     'SiTime SiT8008 5.0x3.2 mm, datasheet rev 1.11 p.8 land pattern, pads lengthened 0.4 mm outward for hand soldering',
                     'Neuronic A0.6 Y1 oscillator SiT8008 5032', 'smd', body)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, make in [('PinHeader_2x07_P2.54mm_Vertical_KeyShroud', header_2x7),
                       ('JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical', jst_xh_3),
                       ('Oscillator_SiT8008_5032_HandSolder', sit8008_5032)]:
        (OUT / f'{name}.kicad_mod').write_text(make(), newline='\n')
        print('wrote', name)


if __name__ == '__main__':
    main()
