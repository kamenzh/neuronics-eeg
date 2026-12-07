#!/usr/bin/env python3
"""Write the A0.7-specific footprints into hardware-a0.7/footprints (prompt M2 step 1, "Footprints").

Each footprint cites the drawing it follows. Stdlib only. The A0.5 and A0.6 footprints are never
modified; generate_a07.py copies them read-only and raises thin silkscreen strokes on the copy.

  Samtec_ESQ-112-13-G-D_2x12_P2.54mm   J18, digital and power stack socket
  Samtec_ESQ-106-13-G-D_2x06_P2.54mm   J19, analog stack socket

The helpers (widen_silk, line, rect, text, footprint) are copied from
hardware-a0.6/tools/make_footprints.py (MIT, this project), which stays untouched.

Usage:  python hardware-a0.7/tools/make_footprints_a07.py
"""
import re
from pathlib import Path

A07 = Path(__file__).resolve().parents[1]
OUT = A07 / 'footprints'
SILK_MIN = 0.15            # JLCPCB legend minimum; prompt M2: all silkscreen strokes >= 0.15 mm

# Samtec ESQ-SDT "Recommended P.C. board layout for ESQ (-S, -D & -T rows)": .040 [1.02] DIA (TYP),
# .100 [2.54] pitch, .100 [2.54] between rows for double row. Samtec gives no pad size; 1.70 mm
# round pads (0.34 mm annular ring) as KiCad's 2.54 mm socket strips.
ESQ_DRILL = 1.02
ESQ_PAD = 1.70
PITCH = 2.54
# Print ESQ-1XX-XX-X-X-XXX-XX-X-XX rev CN sheet 1: body .195 [4.95] wide (-D only), length
# (No OF POS x .100 [2.54]) + .020 [0.51] (cut tolerance, FIG 6).
ESQ_BODY_W = 4.95
ESQ_BODY_EXTRA = 0.51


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
        f'(footprint "{name}"', '\t(version 20241229)', '\t(generator "neuronic_a07_make_footprints")',
        '\t(layer "F.Cu")', f'\t(descr "{descr}")', f'\t(tags "{tags}")', *body,
        f'\t(attr {attr})', '\t(embedded_fonts no)', ')', ''])


def esq(positions, mpn, ref):
    """Samtec ESQ -D socket strip, long axis along +X.

    "-D" numbering (print rev CN): pins 1 and 2 share the first column, 3 and 4 the second, and so
    on; odd pins in one row (y = 0), even pins in the other (y = 2.54). Pin 1 is at the origin.
    """
    cols = positions
    span = (cols - 1) * PITCH
    cx, cy = span / 2, PITCH / 2
    length = cols * PITCH + ESQ_BODY_EXTRA
    bx0, bx1 = cx - length / 2, cx + length / 2
    by0, by1 = cy - ESQ_BODY_W / 2, cy + ESQ_BODY_W / 2
    s = 0.11                                                   # silkscreen outside the body line
    body = [text('Reference', 'REF**', cx, by0 - 1.6, 'F.SilkS'),
            text('Value', mpn, cx, by1 + 1.6, 'F.Fab'),
            rect(round(bx0 - s, 3), round(by0 - s, 3), round(bx1 + s, 3), round(by1 + s, 3), 'F.SilkS', SILK_MIN),
            # pin 1 mark: a bar outside the body next to column 1, odd row
            line(round(bx0 - 0.6, 3), -0.8, round(bx0 - 0.6, 3), 0.8, 'F.SilkS', SILK_MIN),
            rect(round(bx0, 3), round(by0, 3), round(bx1, 3), round(by1, 3), 'F.Fab', 0.1),
            line(round(bx0, 3), round(by0 + 1.0, 3), round(bx0 + 1.0, 3), round(by0, 3), 'F.Fab', 0.1),
            rect(round(bx0 - 0.25, 3), round(by0 - 0.25, 3), round(bx1 + 0.25, 3), round(by1 + 0.25, 3), 'F.CrtYd', 0.05),
            text('user', '${REFERENCE}', cx, cy, 'F.Fab', size=0.8)]
    for i in range(2 * cols):
        num = i + 1
        x = (i // 2) * PITCH
        y = 0 if num % 2 else PITCH
        shape = 'rect' if num == 1 else 'circle'
        body.append(f'\t(pad "{num}" thru_hole {shape} (at {x:g} {y:g}) (size {ESQ_PAD:g} {ESQ_PAD:g}) '
                    f'(drill {ESQ_DRILL:g}) (layers "*.Cu" "*.Mask") (remove_unused_layers no))')
    name = f'Samtec_{mpn}_2x{cols:02d}_P2.54mm'
    descr = (f'{ref} Samtec {mpn} stack-through socket strip, 2x{cols}, 2.54 mm. Holes 1.02 mm per Samtec ESQ-SDT; '
             f'body 4.95 mm x (n x 2.54 + 0.51) mm per print ESQ-1XX rev CN; -D numbering, pin 1 at the origin')
    return name, footprint(name, descr, f'Neuronic A0.7 Samtec ESQ {ref} stack 2x{cols:02d}', 'through_hole', body)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    made = [esq(12, 'ESQ-112-13-G-D', 'J18'), esq(6, 'ESQ-106-13-G-D', 'J19')]
    for name, txt in made:
        (OUT / f'{name}.kicad_mod').write_text(txt, encoding='utf-8', newline='\n')
    print(f'footprints: wrote {len(made)} to {OUT}: ' + ', '.join(n for n, _ in made))


if __name__ == '__main__':
    main()
