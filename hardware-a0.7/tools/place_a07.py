#!/usr/bin/env python3
"""A0.7 placement (prompt M3 step 1): writes the "pcb" [x, y, rot] of every part and the
"board" section (outline, holes, silkscreen texts) into hardware-a0.7/design-a07.json.

The JSON stays the generator's only source; this script is the editor for its placement keys
and touches nothing else. Change placement here and rerun, then rebuild the unrouted board:
    python hardware-a0.7/tools/place_a07.py
    "C:/Program Files/KiCad/10.0/bin/python.exe" hardware-a0.7/tools/generate_a07.py --board --overwrite
It refuses to run once the board has copper (tracks, vias or zones): from M4 on, placement
changes are made in KiCad and the board is the record.

Coordinates: mm in the KiCad page frame, board outline x 50-144, y 50-150 (94 x 100 mm).
Start: the A0.6 U1 side (same designators, same jack order, `hardware-a0.6/kicad/neuronic_a06.kicad_pcb`,
read only) moved 8 mm down so the jack row is centred between the corner holes, and the
host interface 4 mm right. Parts new in
A0.7 or moved for the stack are listed explicitly below.
"""
import json
import re
import sys
from pathlib import Path

A07 = Path(__file__).resolve().parents[1]
ROOT = A07.parent
DESIGN = A07 / 'design-a07.json'
A06_PCB = ROOT / 'hardware-a0.6/kicad/neuronic_a06.kicad_pcb'

X0, Y0, X1, Y1 = 50.0, 50.0, 144.0, 150.0
# H1 sits 2.0 mm right of the symmetric pattern (architecture 16 C-06): a board turned 180 degrees cannot
# pass the standoff studs.
HOLES = [(56.0, 54.0), (140.0, 54.0), (140.0, 146.0), (54.0, 146.0)]
DY = 8.0                       # A0.6 -> A0.7 shift, all inherited parts
DX_RIGHT = 4.0                 # extra x shift for the host interface and the right power group
RIGHT = {'R41', 'R42', 'R43', 'R44', 'R45', 'R46', 'R47', 'R48', 'R49', 'R56', 'R57', 'U4', 'U5', 'U7',
         'C43', 'C44', 'C45', 'C46', 'C47', 'J11', 'R141', 'U3', 'C22', 'C23', 'R51', 'J12'}
JACK_X, JACK_PITCH, JACK_Y0 = 67.026, 10.0, 65.0
JACK_ORDER = ['BIAS'] + [f'CH{c}' for c in range(6, 0, -1)] + ['REF']


def jack_y(label):
    return JACK_Y0 + JACK_ORDER.index(label) * JACK_PITCH


def a06_positions():
    s = A06_PCB.read_text(encoding='utf-8')
    out = {}
    for m in re.finditer(r'\n\t\(footprint "([^"]+)"(.*?)\n\t\)', s, re.S):
        body = m.group(2)
        at = re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', body)
        ref = re.search(r'\(property "Reference" "([^"]+)"', body)
        if at and ref:
            out[ref.group(1)] = (float(at.group(1)), float(at.group(2)), float(at.group(3) or 0),
                                 m.group(1).split(':')[-1])
    return out


# ---- A0.7 placement: new parts and parts moved from their A0.6 spot -------------------------
J18_PIN1 = (102.5, 143.5)       # 2x12 along the bottom edge, digital side; pin 1 (VBAT) at the left
J19_PIN1 = (80.0, 122.0)        # 2x6 between the REF buffer and the ADC's INxN pins
MOVES = {
    # stack connectors (footprint long axis along +X, odd row at the pin-1 y)
    'J18': (*J18_PIN1, 0), 'J19': (*J19_PIN1, 0),
    # chip select: CS links and the local pull-up in one column beside U1 pin 39
    'R80': (110.2, 102.0, 0), 'R81': (110.2, 104.6, 0), 'R82': (110.2, 107.2, 0), 'R86': (110.2, 109.8, 0),
    # source resistors within 3 mm of their TXU0304 driver pins (check 22); pin 1, the driver side, faces the chip
    'R43': (118.0, 94.4, 180), 'R42': (118.0, 96.6, 180), 'R41': (118.0, 98.8, 180),
    'R46': (118.0, 109.4, 180), 'R45': (118.0, 111.6, 180), 'R44': (118.0, 113.8, 180),
    'R142': (118.0, 126.4, 180), 'R141': (118.0, 128.6, 180),
    # TXU0304 VCCB (DVDD) decoupling just below pin 14 of U4, U5 and U7
    'C45': (121.6, 100.0, 0), 'C46': (121.6, 115.0, 0), 'C48': (121.6, 131.4, 0),
    # MARK series resistor towards U1 GPIO1
    'R76': (113.5, 95.6, 0),
    # DOUT series resistor: 0.5 mm closer to U1 pin 43 than A0.6, so check 22's 3.0 mm limit has margin
    'R54': (109.0, 99.0, 0),
    # bus defaults (base) and CS bus pull-downs in one row above J18
    'R31': (101.2, 140.0, 90), 'R32': (103.6, 140.0, 90), 'R33': (106.0, 140.0, 90), 'R34': (108.4, 140.0, 90),
    'R35': (110.8, 140.0, 90), 'R30': (113.2, 140.0, 90), 'R130': (115.6, 140.0, 90), 'R89': (118.0, 140.0, 90),
    # slot straps, their pull-downs and the GPIO1 pull-down in one column
    'R83': (113.0, 114.0, 0), 'R39': (113.0, 116.4, 0), 'R84': (113.0, 118.8, 0), 'R40': (113.0, 121.2, 0),
    'R37': (113.0, 123.6, 0),
    # DRDY pull-up near U5's B4 input
    'R88': (117.5, 116.5, 0),
    # REF buffer at the end of the base REF chain
    'U11': (95.5, 135.0, 0), 'C91': (95.5, 131.8, 0), 'R96': (100.0, 135.0, 0), 'R98': (95.5, 138.4, 0),
    'TP7': (98.5, 147.0, 0),
    # module REF node: R97 and C90 within 5 mm of the INxN pins
    'R97': (91.8, 104.8, 90), 'C90': (91.8, 101.2, 90),
    # VREFP clamp below the VREFP capacitors, and the DNP regulator clamp
    'D17': (103.5, 119.6, 0), 'D19': (120.5, 86.5, 0),
    # AVDD window monitor, its pull-ups and the STACK_PG diode, close together
    'U9': (105.0, 131.0, 0), 'C92': (105.0, 127.6, 0), 'R85': (101.6, 131.0, 90), 'R87': (108.4, 131.0, 90),
    'D18': (106.0, 135.8, 0),
    # base supervisors next to Y1 and R92
    'U12': (112.3, 135.8, 0), 'R99': (113.4, 131.6, 90), 'R100': (110.9, 131.6, 90),
    'U10': (118.7, 135.8, 0), 'C93': (115.5, 132.6, 90), 'R92': (121.8, 138.8, 0),
    'Y1': (127.0, 136.4, 0), 'C70': (123.0, 135.4, 90), 'R70': (131.9, 135.1, 0), 'R71': (131.9, 137.5, 0),
    # A-side pulls at U7
    'R56': (132.5, 123.5, 0), 'R57': (132.5, 125.9, 0), 'R90': (132.5, 128.3, 0),
    # test points within 10 mm of the right edge, between J11 and the corner hole
    'TP1': (142.0, 119.0, 0), 'TP2': (142.0, 122.3, 0), 'TP3': (142.0, 125.6, 0), 'TP5': (142.0, 128.9, 0),
    'TP6': (142.0, 132.2, 0), 'TP8': (142.0, 135.5, 0), 'TP9': (142.0, 138.8, 0),
    # battery entry: F1 left of its A0.6 spot, clear of J12's reference
    'F1': (120.5, 68.0, 180),
    # marker (base only) at the top, bench-only J17 by the top edge
    'J17': (88.0, 57.0, 0), 'D15': (96.0, 57.5, 0), 'R74': (96.0, 61.4, 0), 'R75': (90.0, 63.0, 0),
    'D16': (85.5, 63.0, 0), 'U8': (100.5, 61.5, 0), 'C71': (103.6, 61.5, 90), 'R95': (100.5, 64.6, 180),
}

TEXTS = [
    {'text': 'NEURONIC A0.7 / BENCH ONLY', 'xy': [120.0, 59.0], 'size': 1.2},
    {'text': 'NO BODY CONNECTION', 'xy': [120.0, 61.2], 'size': 1.0},
    {'text': 'BASE = TOP OF STACK', 'xy': [77.5, 66.5], 'size': 1.0, 'justify': 'left'},
] + [{'text': cell, 'xy': [x, y], 'size': 1.0, 'justify': 'left'}          # slot table (architecture 2.2)
     for y, row in ((69.0, ('SLOT', 'CS', 'STRAPS')), (70.8, ('1 BASE', 'R80', 'R83')), (72.6, ('2', 'R81', 'R84')),
                    (74.4, ('3', 'R82', 'R83+R84')))
     for x, cell in zip((77.5, 84.5, 89.5), row)] + [
    {'text': 'SLOT [ ]1 [ ]2 [ ]3', 'xy': [77.5, 76.6], 'size': 1.0, 'justify': 'left'},
    {'text': 'STACK ONLY WITH POWER OFF', 'xy': [118.0, 149.0], 'size': 1.0},
    {'text': 'J17 MARKER BENCH ONLY', 'xy': [88.0, 52.3], 'size': 1.0},
    {'text': 'GND', 'xy': [138.4, 119.0], 'size': 1.0}, {'text': 'CLK', 'xy': [138.4, 122.3], 'size': 1.0},
    {'text': 'DRDY', 'xy': [137.9, 125.6], 'size': 1.0}, {'text': 'AVDD', 'xy': [137.9, 128.9], 'size': 1.0},
    {'text': 'DVDD', 'xy': [137.9, 132.2], 'size': 1.0}, {'text': 'PG', 'xy': [138.9, 135.5], 'size': 1.0},
    {'text': 'SPG', 'xy': [138.4, 138.8], 'size': 1.0}, {'text': 'REF BUF', 'xy': [93.8, 147.0], 'size': 1.0},
    {'text': 'J11 KEY 2', 'xy': [139.0, 90.4], 'size': 1.0}, {'text': '1+ 2-', 'xy': [138.0, 73.0], 'size': 1.0},
    {'text': 'POWER SW', 'xy': [104.0, 73.6], 'size': 1.0},
    {'text': 'R58 DNP', 'xy': [93.0, 81.2], 'size': 1.0}, {'text': 'R72 DNP', 'xy': [105.4, 83.6], 'size': 1.0},
    {'text': 'D19 DNP', 'xy': [120.5, 89.8], 'size': 1.0}, {'text': 'R98 DNP', 'xy': [95.5, 140.3], 'size': 1.0},
    {'text': '▲ JACKS THIS SIDE', 'xy': [79.5, 100.0], 'size': 1.0, 'rot': 90},
] + [{'text': lbl, 'xy': [73.0, jack_y(lbl) - 2.4], 'size': 1.0} for lbl in JACK_ORDER]


REF_TEXT = {
    # slot jumpers on the silkscreen beside their pads (slot table, check 5)
    'R80': [112.4, 102.0, 'silk', 90], 'R81': [112.4, 104.6, 'silk', 90], 'R82': [112.4, 107.2, 'silk', 90],
    'R83': [110.9, 114.0, 'silk', 90], 'R84': [110.9, 118.8, 'silk', 90],
    # connector references the legends already carry, or that sit off their pads
    'J11': 'fab', 'J17': 'fab', 'J18': [133.5, 144.8],
    # ICs placed above or beside their bodies; crowded supervisors are drawing-only
    'U4': [124.0, 92.2], 'U5': [124.0, 107.2], 'U7': [124.0, 123.0], 'Y1': [126.4, 132.6], 'U1': [100.0, 100.0],
    'SW1': [101.4, 69.27, 'keep', 90],
    'U9': 'fab', 'U10': 'fab', 'U11': 'fab', 'U12': 'fab', 'U8': [100.5, 58.6], 'U3': [127.4, 82.2],
}

def placement(design):
    a06 = a06_positions()
    fps = {g_ref: g['footprint'].split(':')[1]
           for g in json.loads((A07 / 'parts-a07.json').read_text(encoding='utf-8'))['groups']
           for g_ref in g['references']}
    out = {}
    for p in design['parts']:
        ref = p['ref']
        if ref in MOVES:
            out[ref] = list(MOVES[ref])
        elif ref in a06 and a06[ref][3] == fps[ref] and a06[ref][1] < 141:
            x, y, r, _ = a06[ref]
            out[ref] = [round(x + (DX_RIGHT if ref in RIGHT else 0.0), 3), round(y + DY, 3), r]
        else:
            raise SystemExit(f'no placement for {ref} (not on the A0.6 U1 side and not in MOVES)')
    return out


def main():
    pcb = A07 / 'kicad/neuronic_a07.kicad_pcb'
    if pcb.exists():
        s = pcb.read_text(encoding='utf-8')
        if re.search(r'\n\t\((segment|via|arc|zone) ', s):
            raise SystemExit('the board has copper: placement now lives in the board (M4); refusing to edit')
    design = json.loads(DESIGN.read_text(encoding='utf-8'))
    pos = placement(design)
    for p in design['parts']:
        p['pcb'] = [round(v, 3) for v in pos[p['ref']]]
    design['board'] = {'outline': [X0, Y0, X1, Y1], 'holes': [list(h) for h in HOLES], 'jack_order': JACK_ORDER,
                       'texts': TEXTS, 'ref_text': REF_TEXT}
    DESIGN.write_text(json.dumps(design, indent=1, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
    print(f'placement: {len(pos)} parts, outline {X1 - X0:g} x {Y1 - Y0:g} mm, {len(HOLES)} holes -> {DESIGN.name}')


if __name__ == '__main__':
    sys.exit(main())
