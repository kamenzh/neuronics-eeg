#!/usr/bin/env python3
"""Write the A0.8-specific footprints into hardware-a0.8/footprints (prompt M2 step 1, "Footprints").

Each footprint cites the drawing it follows. Stdlib only. The A0.5 and A0.6 footprints are never
modified; generate_a08.py copies them read-only and raises thin silkscreen strokes on the copy.

  Samtec_SSQ-112-G-D_2x12_P2.54mm            J18, digital and power stack socket
  Samtec_SSQ-106-G-D_2x06_P2.54mm            J19, analog stack socket
  Fuse_Radial_MF-R020_P5.08mm                F1, leaded resettable fuse
  Oscillator_SiT8008_2520                    Y1, land lengthened for an iron, pin-1 mark
  PinHeader_2x07_P2.54mm_Vertical_KeyShroud  J11, box header outline with its notch
  TestPin_1x01_P2.54mm                       TP1, TP10 and TP16, one square pin

The helpers (widen_silk, line, rect, text, footprint) are copied from
hardware-a0.6/tools/make_footprints.py (MIT, this project), which stays untouched.

Usage:  python hardware-a0.8/tools/make_footprints_a08.py
"""
import re
from pathlib import Path

A08 = Path(__file__).resolve().parents[1]
OUT = A08 / 'footprints'
SILK_MIN = 0.15            # JLCPCB legend minimum; prompt M2: all silkscreen strokes >= 0.15 mm

# Every 0.64 mm square pin on this board (J11, SW1, J18, J19, TP1, TP10, TP16) gets a 1.10 mm hole in a
# 1.70 mm pad. The smallest finished hole is then 1.02 mm (JLCPCB +0.13/-0.08 mm), which is the hole
# Samtec recommends (.040 [1.02]) and leaves 0.06 mm per side around the 0.898 mm pin diagonal.
PIN_DRILL = 1.10
PIN_PAD = 1.70
PITCH = 2.54
# Print SSQ-1XX-XX-XXX-X-XX-XXX-XX-X rev BH sheet 1: body .195 [4.95] wide (-D), length
# (No OF POS x .100 [2.54]) + .020 [0.51], body .335 [8.51] high, tails .104 [2.64] (-01) and
# .394 [10.01] (-03). The lead style changes only the tail, so both boards share one footprint.
SSQ_BODY_W = 4.95
SSQ_BODY_EXTRA = 0.51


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
        f'(footprint "{name}"', '\t(version 20241229)', '\t(generator "neuronic_a08_make_footprints")',
        '\t(layer "F.Cu")', f'\t(descr "{descr}")', f'\t(tags "{tags}")', *body,
        f'\t(attr {attr})', '\t(embedded_fonts no)', ')', ''])


def ssq(positions, series, ref):
    """Samtec SSQ -D socket strip, long axis along +X.

    "-D" numbering: pins 1 and 2 share the first column, 3 and 4 the second, and so on; odd pins in
    one row (y = 0), even pins in the other (y = 2.54). Pin 1 is at the origin.
    """
    cols = positions
    span = (cols - 1) * PITCH
    cx, cy = span / 2, PITCH / 2
    length = cols * PITCH + SSQ_BODY_EXTRA
    bx0, bx1 = cx - length / 2, cx + length / 2
    by0, by1 = cy - SSQ_BODY_W / 2, cy + SSQ_BODY_W / 2
    s = 0.11                                                   # silkscreen outside the body line
    body = [text('Reference', 'REF**', cx, by0 - 1.6, 'F.SilkS'),
            text('Value', series, cx, by1 + 1.6, 'F.Fab'),
            rect(round(bx0 - s, 3), round(by0 - s, 3), round(bx1 + s, 3), round(by1 + s, 3), 'F.SilkS', SILK_MIN),
            # pin 1 mark: a bar outside the body next to column 1, odd row
            line(round(bx0 - 0.6, 3), -0.8, round(bx0 - 0.6, 3), 0.8, 'F.SilkS', SILK_MIN),
            rect(round(bx0, 3), round(by0, 3), round(bx1, 3), round(by1, 3), 'F.Fab', 0.1),
            line(round(bx0, 3), round(by0 + 1.0, 3), round(bx0 + 1.0, 3), round(by0, 3), 'F.Fab', 0.1),
            rect(round(bx0 - 0.25, 3), round(by0 - 0.25, 3), round(bx1 + 0.25, 3), round(by1 + 0.25, 3), 'F.CrtYd', 0.05),
            text('user', '${REFERENCE}', cx, cy, 'F.Fab', size=0.8)]
    for i in range(2 * cols):
        num = i + 1
        body.append(pin(num, (i // 2) * PITCH, 0 if num % 2 else PITCH, 'rect' if num == 1 else 'circle'))
    name = f'Samtec_{series}_2x{cols:02d}_P2.54mm'
    descr = (f'{ref} Samtec {series} socket strip, 2x{cols}, 2.54 mm. Lead style -03 on the base and -01 on the '
             f'expansion. Holes 1.10 mm so the smallest finished hole is 1.02 mm; body 4.95 mm x (n x 2.54 + 0.51) mm '
             f'per print SSQ-1XX rev BH; -D numbering, pin 1 at the origin')
    return name, footprint(name, descr, f'Neuronic A0.8 Samtec SSQ {ref} stack 2x{cols:02d}', 'through_hole', body)


def pin(num, x, y, shape='circle', pad=PIN_PAD, drill=PIN_DRILL):
    return (f'\t(pad "{num}" thru_hole {shape} (at {x:g} {y:g}) (size {pad:g} {pad:g}) '
            f'(drill {drill:g}) (layers "*.Cu" "*.Mask") (remove_unused_layers no))')


def fuse():
    """F1. Bourns MF-R rev AR p.3: body 7.4 mm (A) x 3.1 mm (E), 12.7 mm high (B), leads 0.51 mm at 5.1 +/- 0.7 mm (C)."""
    name = 'Fuse_Radial_MF-R020_P5.08mm'
    body = [text('Reference', 'REF**', 0, -2.65, 'F.SilkS'), text('Value', 'MF-R020', 0, 2.65, 'F.Fab'),
            rect(-3.81, -1.66, 3.81, 1.66, 'F.SilkS', SILK_MIN), rect(-3.7, -1.55, 3.7, 1.55, 'F.Fab', 0.1),
            rect(-4.06, -1.91, 4.06, 1.91, 'F.CrtYd', 0.05), text('user', '${REFERENCE}', 0, 0, 'F.Fab', size=0.8),
            pin(1, -PITCH, 0, pad=1.8, drill=0.9), pin(2, PITCH, 0, pad=1.8, drill=0.9)]
    descr = ('F1 Bourns MF-R020 radial leaded PTC fuse, body 7.4 x 3.1 mm, 12.7 mm high, 0.51 mm leads at 5.1 +/- 0.7 mm '
             '(Bourns MF-R rev AR p.3). Holes 0.90 mm at 5.08 mm. Not polarised')
    return name, footprint(name, descr, 'Neuronic A0.8 F1 PTC resettable fuse radial', 'through_hole', body)


def oscillator():
    """Y1. SiTime SiT8008B rev. 1.08 p.10 land (1.10 x 1.00 mm at x = +/-0.95 mm), lengthened outwards to 1.70 mm."""
    name = 'Oscillator_SiT8008_2520'
    body = [text('Reference', 'REF**', 0, -2.7, 'F.SilkS'), text('Value', name, 0, 2.9, 'F.Fab'),
            line(-1.25, 0.60, -1.25, -1.00, 'F.Fab', 0.1), line(-1.25, -1.00, 1.25, -1.00, 'F.Fab', 0.1),
            line(1.25, -1.00, 1.25, 1.00, 'F.Fab', 0.1), line(1.25, 1.00, -0.85, 1.00, 'F.Fab', 0.1),
            line(-0.85, 1.00, -1.25, 0.60, 'F.Fab', 0.1),
            line(-1.45, 1.60, -0.55, 1.60, 'F.SilkS', SILK_MIN), line(-0.25, -1.55, 0.25, -1.55, 'F.SilkS', SILK_MIN),
            '\t(fp_poly (pts (xy -1.85 1.5) (xy -2.2 2.05) (xy -1.5 2.05)) (stroke (width 0.15) (type solid)) (fill solid) (layer "F.SilkS"))',
            rect(-2.35, -1.80, 2.35, 2.30, 'F.CrtYd', 0.05)]
    for num, x, y in ((1, -1.25, 0.75), (2, 1.25, 0.75), (3, 1.25, -0.75), (4, -1.25, -0.75)):
        body.append(f'\t(pad "{num}" smd rect (at {x:g} {y:g}) (size 1.7 1) (layers "F.Cu" "F.Paste" "F.Mask"))')
    descr = ('Y1 SiTime SiT8008B 2520, long axis horizontal, pad 1 at lower left in top view next to the filled triangle. '
             'Land of rev. 1.08 p.10 (1.10 x 1.00 mm at 0.95 mm) lengthened outwards to 1.70 mm at 1.25 mm so an iron reaches '
             'the pad ends. No stencil is used')
    return name, footprint(name, descr, 'SiTime 2520 oscillator MEMS 2.5x2.0', 'smd', body)


def box_header():
    """J11. Wuerth 612014235121: body 8.90 x 25.40 mm, 2x7 pins at 2.54 mm, 4.5 mm notch in the pin-1 row side."""
    name = 'PinHeader_2x07_P2.54mm_Vertical_KeyShroud'
    x0, y0, x1, y1, mid = -3.29, -5.19, 5.83, 20.43, 7.62
    w, notch, deep = SILK_MIN, 2.25, 1.2
    body = [text('Reference', 'REF**', 1.27, -6.2, 'F.SilkS'), text('Value', name, 1.27, 21.6, 'F.Fab'),
            line(x0, y0, x1, y0, 'F.SilkS', w), line(x1, y0, x1, y1, 'F.SilkS', w), line(x1, y1, x0, y1, 'F.SilkS', w),
            line(x0, y1, x0, mid + notch, 'F.SilkS', w), line(x0, mid + notch, x0 + deep, mid + notch, 'F.SilkS', w),
            line(x0, mid - notch, x0 + deep, mid - notch, 'F.SilkS', w), line(x0, mid - notch, x0, y0, 'F.SilkS', w),
            line(x0 - 0.35, -0.8, x0 - 0.35, 0.8, 'F.SilkS', w),               # pin 1 bar
            rect(-3.18, -5.08, 5.72, 20.32, 'F.Fab', 0.1), rect(-1.27, -1.27, 3.81, 16.51, 'F.Fab', 0.1),
            rect(-3.74, -5.58, 6.22, 20.82, 'F.CrtYd', 0.05), text('user', '${REFERENCE}', 1.27, 7.62, 'F.Fab')]
    for i in range(14):
        body.append(pin(i + 1, (i % 2) * PITCH, (i // 2) * PITCH, 'rect' if i == 0 else 'circle'))
    descr = ('J11 2x7 2.54 mm box header, Wuerth 612014235121, 8.90 x 25.40 mm. The gap in the outline is the notch, on the '
             'pin-1 row side. Holes 1.10 mm. Pad 2 is the keyed unconnected position')
    return name, footprint(name, descr, 'Neuronic A0.8 J11 box header 2x07 keyed', 'through_hole', body)


def test_pin():
    """TP1, TP10, TP16. Wuerth 61300111121: one 0.64 mm square pin, 2.54 mm body."""
    name = 'TestPin_1x01_P2.54mm'
    body = [text('Reference', 'REF**', 0, -2.4, 'F.SilkS'), text('Value', name, 0, 2.4, 'F.Fab'),
            rect(-1.27, -1.27, 1.27, 1.27, 'F.Fab', 0.1), rect(-1.52, -1.52, 1.52, 1.52, 'F.CrtYd', 0.05),
            pin(1, 0, 0)]
    descr = ('One 0.64 mm square pin, Wuerth 61300111121, round pad 1.70 mm, hole 1.10 mm. TP1 ground at the board edge, '
             'TP10 host RUN_OK, TP16 scope ground')
    return name, footprint(name, descr, 'Neuronic A0.8 single pin', 'through_hole', body)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    made = [ssq(12, 'SSQ-112-G-D', 'J18'), ssq(6, 'SSQ-106-G-D', 'J19'), fuse(), oscillator(), box_header(), test_pin()]
    for name, txt in made:
        (OUT / f'{name}.kicad_mod').write_text(txt, encoding='utf-8', newline='\n')
    print(f'footprints: wrote {len(made)} to {OUT}: ' + ', '.join(n for n, _ in made))


if __name__ == '__main__':
    main()
