#!/usr/bin/env python3
"""Controller carrier on a BusBoard PAD1 board: hole map, wire list and the plastic USB guard.

python -B carrier_a08.py --write     writes harness/carrier_solder_list.csv and harness/usb_guard.stl

Columns 1 to 31 run left to right, rows 1 to 19 top to bottom, seen from the component side. The USB
end of the module points to row 1. Every wire is on the solder side. All sizes are millimetres from
drawings; nothing was built or measured. check_carrier_a08.py tests this file and the saved tables.
"""
import argparse
import csv
import io
import math
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parents[1] / 'harness'
P = 2.54


def table(name):
    with open(HERE / name, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


HOLE = {**{f'L{i}': (21, 10 + i) for i in range(1, 10)}, **{f'R{i}': (27, 10 + i) for i in range(1, 10)},
        **{f'JH1.{n}': (10 if n % 2 else 11, 11 + (n - 1) // 2) for n in range(1, 15)}, 'JH2': (11, 7),
        **{f'RH{n}.1': (14, 7 + n) for n in range(1, 13)}, **{f'RH{n}.2': (18, 7 + n) for n in range(1, 13)},
        'LEAD+': (6, 3), 'LEAD-': (6, 4), 'FH1.1': (7, 3), 'FH1.2': (9, 3), 'DH1.A': (10, 3), 'DH1.K': (14, 3),
        'CH4.+': (16, 3), 'CH4.-': (16, 4), 'UH1.IN': (19, 3), 'UH1.GND': (20, 3), 'UH1.OUT': (21, 3),
        'DH2.A': (17, 5), 'DH2.K': (21, 5), 'CH1.+': (21, 7), 'CH1.-': (20, 7), 'CH2.1': (23, 11), 'CH2.2': (23, 12),
        'CH3.1': (7, 16), 'CH3.2': (7, 15)}
# 3.2 mm holes. The four corner holes are there already, the guard uses the one at 30/18.
DRILL = {'foot 1': (2, 2), 'foot 2': (30, 2), 'foot 3': (2, 18), 'foot 4': (30, 18), 'guard screw': (24, 7), 'cable tie': (4, 3)}
BARE = [('5 V bus', '5V', [(21, 3), (21, 11)]), ('5 V to CH2', '5V', [(21, 11), (23, 11)]),
        ('GND bus', 'GND', [(20, 12), (20, 4), (6, 4)]), ('GND to the module pin and CH2', 'GND', [(20, 12), (23, 12)]),
        ('GND to UH1', 'GND', [(20, 4), (20, 3)]), ('GND to DH2', 'GND', [(17, 4), (17, 5)]),
        ('host lead to FH1', 'lead', [(6, 3), (7, 3)]), ('FH1 to DH1', 'fused', [(9, 3), (10, 3)]),
        ('DH1 to CH4 and UH1', 'VIN', [(14, 3), (19, 3)]), ('3V3 to CH3', '3V3', [(10, 16), (7, 16)]),
        ('GND to CH3', 'GND', [(7, 15), (7, 11), (10, 11)])]
SUPPLY = {'lead': ['FH1.1', 'LEAD+'], 'fused': ['DH1.A', 'FH1.2'], 'VIN': ['CH4.+', 'DH1.K', 'UH1.IN'],
          '5V': ['CH1.+', 'CH2.1', 'DH2.K', 'L1', 'UH1.OUT'], '3V3': ['CH3.1', 'JH1.11', 'L3'],
          'GND': ['CH1.-', 'CH2.2', 'CH3.2', 'CH4.-', 'DH2.A', 'JH1.1', 'L2', 'LEAD-', 'UH1.GND']}

# ---- the module, seen from above, first pin row at row 11. From Waveshare's drawing and assumed heights.
MOD = dict(length=23.5, width=18.0, edge=1.59, over=1.5, pcb=1.0, port=3.2, port_w=9.0, port_in=5.8, plastic=2.54)
SOCKET = 8.51                                   # Samtec SSW-109
CX, Y1 = 23 * P, 10 * P                         # middle of the module, first pin row, in mm from hole 1/1
# ---- the guard: walls around the module, higher than any plug could pass
GUARD = dict(height=36.0, gap=0.6, wall=2.0, bay=1.5, bay_w=10.5, notch=16.0, sill=8.5, foot=3.0, screw=3.4)


def guard_walls(skip=(), **change):
    """{side: [(x0, x1, y0, y1, height)]}"""
    g = {**GUARD, **change}
    h, t, notch, sill = g['height'], g['wall'], g['notch'], g['sill']
    x0, x1 = CX - MOD['width'] / 2 - g['gap'], CX + MOD['width'] / 2 + g['gap']
    y0 = Y1 - MOD['edge'] - g['gap']
    y1 = y0 + MOD['length'] + 2 * g['gap']
    yp, m, w = y0 - g['bay'], (y0 + y1) / 2, g['bay_w'] / 2
    sides = {'front': [(x0 - t, CX - w, yp - t, y0, h), (CX + w, x1 + t, yp - t, y0, h), (CX - w, CX + w, yp - t, yp, h)],
             'rear': [(x0 - t, x1 + t, y1, y1 + t, h)]}
    for side, a, b in (('left', x0 - t, x0), ('right', x1, x1 + t)):
        sides[side] = [(a, b, y0, m - notch / 2, h), (a, b, m + notch / 2, y1, h), (a, b, m - notch / 2, m + notch / 2, sill)]
    return {k: v for k, v in sides.items() if k not in skip}


def guard_feet():
    """[(x0, x1, y0, y1, height, screw hole centre)]"""
    walls = guard_walls()
    front, right = min(b[2] for b in walls['front']), max(b[1] for b in walls['right'])
    (a, b), (c, d) = (((q[0] - 1) * P, (q[1] - 1) * P) for q in (DRILL['guard screw'], DRILL['foot 4']))
    return [(a - 5, a + 5, b - 4, front, GUARD['foot'], (a, b)), (right, c + 4, d - 4, d + 4, GUARD['foot'], (c, d))]


def guard_stl():
    """The guard as a closed binary STL: the union of all blocks on a grid of their own edges."""
    solids = [(*b[:4], 0.0, b[4]) for v in guard_walls().values() for b in v] + [(*f[:4], 0.0, f[4]) for f in guard_feet()]
    r = GUARD['screw'] / 2
    empty = [(q[0] - r, q[0] + r, q[1] - r, q[1] + r, 0.0, GUARD['foot']) for *_, q in guard_feet()]
    cut = [sorted({round(s[k], 4) for s in solids + empty for k in (2 * i, 2 * i + 1)}) for i in range(3)]
    mid = [[(a + b) / 2 for a, b in zip(c, c[1:])] for c in cut]
    inside = lambda s, q: all(s[2 * i] < q[i] < s[2 * i + 1] for i in range(3))
    full = {(i, j, k) for i, x in enumerate(mid[0]) for j, y in enumerate(mid[1]) for k, z in enumerate(mid[2])
            if any(inside(s, (x, y, z)) for s in solids) and not any(inside(s, (x, y, z)) for s in empty)}
    faces = []
    for cell in sorted(full):
        for axis in range(3):
            for up in (0, 1):
                other = list(cell)
                other[axis] += 2 * up - 1
                if tuple(other) in full:
                    continue
                u, v = (axis + 1) % 3, (axis + 2) % 3
                corner = []
                for du, dv in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    q = [0, 0, 0]
                    q[axis], q[u], q[v] = cut[axis][cell[axis] + up], cut[u][cell[u] + du], cut[v][cell[v] + dv]
                    corner.append(tuple(q))
                if not up:
                    corner.reverse()
                n = [0.0, 0.0, 0.0]
                n[axis] = 2.0 * up - 1
                faces += [(n, corner[0], corner[1], corner[2]), (n, corner[0], corner[2], corner[3])]
    # The board map has y pointing down. Turned about the x axis the part would be mirrored, so y is negated and the order reversed.
    out = [b'Neuronic A0.8 RC3.1 USB guard, millimetres'.ljust(80, b' '), struct.pack('<I', len(faces))]
    for n, a, b, c in faces:
        out.append(struct.pack('<12fH', n[0], -n[1], n[2], *(w for q in (a, c, b) for w in (q[0], -q[1], q[2])), 0))
    return b''.join(out), faces


def wires():
    """(name, net, from, hole, to, hole, colour): two ground wires, 3V3, then both ends of every signal resistor."""
    w = [('GND 1', 'GND', 'link GND beside L2', (20, 12), 'JH1.1', (10, 11), 'black'), ('GND 2', 'GND', 'link GND beside L1 (not L1)', (20, 11), 'link GND to CH3', (8, 11), 'black')]
    for r in table('wiring_table.csv'):
        pin, part, pos, net = r['Carrier pin'], r['Carrier part'].split()[0], r['Module position'], r['Net']
        if net == 'HOST_3V3':
            w.append(('3V3', '3V3', pos, HOLE[pos], pin, HOLE[pin], r['Wire colour']))
        elif part.startswith('RH'):
            w.append((f'{part} to {r["Module pad"]}', f'{net} (module side)', pos, HOLE[pos], f'{part}.2', HOLE[f'{part}.2'], r['Wire colour']))
            w.append((f'{part} to {pin}', net, f'{part}.1', HOLE[f'{part}.1'], pin, HOLE[pin], r['Wire colour']))
    return w


def route(w):
    """Wire path between the pads, never over another joint. Odd JH1 pins are reached between the two even pins."""
    name, _, a, h, b, k, _ = w
    (c, r), (e, q) = h, k
    if name == 'GND 1':
        return [h, (19.4, 11.5), (13.4, 11.5), (12, 10.5), (10.5, 10.5), k]
    if name == 'GND 2':
        return [h, (19.4, 10.5), (13.4, 10.5), (12, 9.5), (8.5, 9.5), (8, 10), k]
    if name == '3V3':
        return [h, (20.3, 13), (19.85, 13.5), (19.85, 15), (19.4, 15.5), (10.5, 15.5), k]
    if b.startswith('JH'):
        return [h, (13.4, r), (12, q), k] if e == 11 else [h, (13.4, r), (12, q - 0.5), (10.5, q - 0.5), k]
    if a[0] == 'R':
        x = 22.3 + 0.6 * (9 - int(a[1:]))
        return [h, (x, r), (x, q + 0.5), (18.6, q + 0.5), k]
    x = {'L4': 19.6, 'L5': 19.6, 'L7': 19.3, 'L8': 19.0, 'L9': 18.7}[a]
    s = 1 if q > r else -1
    return [h, (20.4, r), (x, r + s * (20.4 - x)), (x, q - s * (x - 18.2)), (18.2, q), k]


def length(path):
    return sum(math.dist(a, b) for a, b in zip(path, path[1:])) * P


def solder_list():
    hole = lambda h: f'{h[0]}/{h[1]}'
    rows = [['bare wire or solder bridge', name, net, hole(p[0]), ' '.join(map(hole, p[1:-1])), hole(p[-1]), '', '', 'bare', round(length(p))]
            for name, net, p in BARE]
    rows += [['insulated wire', w[0], w[1], hole(w[3]), '', hole(w[5]), w[2], w[4], w[6], round(length(route(w)))] for w in wires()]
    out = io.StringIO()
    csv.writer(out, lineterminator='\n').writerows(
        [['Step', 'Kind', 'Name', 'Net', 'From hole', 'Via holes', 'To hole', 'From', 'To', 'Colour', 'Length mm', 'Done']]
        + [[i, *r, ''] for i, r in enumerate(rows, 1)])
    return out.getvalue().encode('utf-8')


def solder_list_matches(data):
    """Allow Git's Windows checkout ending while comparing every generated field."""
    return data.replace(b'\r\n', b'\n') == solder_list()


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--write', action='store_true', required=True)
    ap.parse_args()
    (HERE / 'carrier_solder_list.csv').write_bytes(solder_list())
    (HERE / 'usb_guard.stl').write_bytes(guard_stl()[0])
    print('written', len(BARE), 'bare links,', len(wires()), 'insulated wires,', len(guard_stl()[1]), 'guard triangles')
