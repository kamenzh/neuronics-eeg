#!/usr/bin/env python3
"""Checks the controller carrier: holes, bodies, wires, saved lists and the USB guard.

python -B check_carrier_a08.py [--self-test]

The guard check moves the module, with a USB plug in its port, through every sideways position and
tilt on a grid and asks how low the 18 pins can get. A pin may not come closer than 1 mm to the top of
a socket. Sizes come from drawings and assumptions, so a pass is a calculated result: V-09 stays open
until the real parts pass part E of the harness checks. --self-test plants faults which must be found.
"""
import argparse
import collections
import math
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import carrier_a08 as c
from carrier_a08 import BARE, CX, GUARD, HOLE, MOD, P, SOCKET, SUPPLY, Y1

CELL, SPAN = 0.4, 60                            # mm, and +-24 mm of sideways movement
TILT, KEEP = 32, 1.0                            # degrees, mm
PLUG = (2.4, 8.3, 8.0)                          # as thin as the metal shell and 8 mm outside the port: every real plug with a cable is larger
SMALL = dict(pin=5.6, plastic=2.4, pcb=0.8, port=3.0)
LARGE = dict(pin=9.0, plastic=2.7, pcb=1.2, port=3.4)
# Pins of middle length can be the worst: short enough for a steep tilt, long enough to get down.
SHAPES = [dict(pin=p, **t) for p in (6.6, 5.6, 6.1, 7.1, 7.6, 8.1, 9.0) for t in
          (dict(plastic=2.4, pcb=0.8, port=3.0), dict(plastic=2.54, pcb=1.0, port=3.2), dict(plastic=2.7, pcb=1.2, port=3.4))]
N = 340                                         # cells of the height field, 136 mm


def module(pin, plastic, pcb, port, plug=PLUG, step=0.3):
    """Points on the module, pin tips at height 0, and the 18 tips. The origin is the middle of the pin field."""
    f, z, mid = -4 * P - MOD['edge'], pin + plastic, MOD['port_w'] / 2
    boxes = [(-MOD['width'] / 2, MOD['width'] / 2, f, f + MOD['length'], z, z + pcb),
             (-mid, mid, f - MOD['over'], f + MOD['port_in'], z + pcb, z + pcb + port)]
    boxes += [(s * 3 * P - P / 2, s * 3 * P + P / 2, -4.5 * P, 4.5 * P, pin, z) for s in (-1, 1)]
    boxes += [(s * 3 * P - .32, s * 3 * P + .32, i * P - .32, i * P + .32, 0, pin) for s in (-1, 1) for i in range(-4, 5)]
    if plug:
        h, w, out = plug
        boxes.append((-w / 2, w / 2, f - MOD['over'] - out, f - MOD['over'], z + pcb + port / 2 - h / 2, z + pcb + port / 2 + h / 2))
    line = lambda a, b: np.linspace(a, b, max(2, math.ceil((b - a) / step) + 1))
    points = []
    for x0, x1, y0, y1, z0, z1 in boxes:
        x, y, h = line(x0, x1), line(y0, y1), line(z0, z1)
        for q in ((x, y, [z0]), (x, [y0, y1], h), ([x0, x1], y, h)):
            points.append(np.stack(np.meshgrid(*q, indexing='ij'), -1).reshape(-1, 3))
    return np.concatenate(points), np.array([(s * 3 * P, i * P, 0.0) for s in (-1, 1) for i in range(-4, 5)])


def turn(yaw, pitch, roll):
    a, b, g = np.radians([yaw, pitch, roll])
    s, k = np.sin, np.cos
    return (np.array([[k(a), -s(a), 0], [s(a), k(a), 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, k(b), -s(b)], [0, s(b), k(b)]])
            @ np.array([[k(g), 0, s(g)], [0, 1, 0], [-s(g), 0, k(g)]]))


def slide(a, n, axis):
    """Smallest value in every window of n cells."""
    k = 1
    while k < n:
        d = min(k, n - k)
        a = np.minimum(a[d:], a[:-d]) if axis == 0 else np.minimum(a[:, d:], a[:, :-d])
        k += d
    return a


def lowest(job):
    """(height of the lowest pin above the sockets, most pins at once inside contact holes, pose) for one list of tilts.
    key=True: the pin that would enter hole L6 of a turned module stands on the glued key."""
    walls, shape, angles, limit, key = job
    points, tips = module(**shape)
    cell = lambda v: int(math.floor(v / CELL + N / 2 + 0.5))
    blocks = [(cell(x0 - CX), max(1, round((x1 - x0) / CELL)), cell(y0 - Y1 - 4 * P), max(1, round((y1 - y0) / CELL)), h)
              for x0, x1, y0, y1, h in walls]
    best, most, k = (99.0, None), 0, limit
    for angle in angles:
        r = turn(*angle)
        q, t = points @ r.T, tips @ r.T
        field = np.full((N, N), 1e3)
        np.minimum.at(field, (np.floor(q[:, 0] / CELL + N / 2).astype(int), np.floor(q[:, 1] / CELL + N / 2).astype(int)), q[:, 2])
        z = np.full((2 * k + 1, 2 * k + 1), -t[:, 2].min())                 # the pins cannot sink into the board
        for i, ni, j, nj, h in blocks:
            part = slide(slide(field[i - k:i + k + ni, j - k:j + k + nj], ni, 0), nj, 1)
            z = np.maximum(z, h - part[::-1, ::-1])                         # moved by +d is the field read at -d
        if key:                                                             # R4, the fourth pin of the right row
            z = np.maximum(z, SOCKET - t[12, 2])
        below = np.zeros_like(z, dtype=int)
        for x, y, tz in t:
            for s in (-1, 1):
                a, b = (max(-k, math.ceil((s * 3 * P - P / 2 - x) / CELL)), min(k, math.floor((s * 3 * P + P / 2 - x) / CELL)))
                e, f = (max(-k, math.ceil((-4.5 * P - y) / CELL)), min(k, math.floor((4.5 * P - y) / CELL)))
                if a > b or e > f:
                    continue
                at = z[a + k:b + k + 1, e + k:f + k + 1] + tz - SOCKET
                dx = np.abs(np.arange(a, b + 1) * CELL + x - s * 3 * P)[:, None]
                dy = (np.arange(e, f + 1) * CELL + y) / P
                below[a + k:b + k + 1, e + k:f + k + 1] += (at < 0) & (dx < 0.5) & (np.abs(dy - np.round(dy)) * P < 0.5)[None, :]
                if at.min() < best[0]:
                    m = np.unravel_index(at.argmin(), at.shape)
                    best = (round(float(at.min()), 2), (*angle, round(float(a + m[0]) * CELL, 1), round(float(e + m[1]) * CELL, 1)))
        most = max(most, int(below.max()))
    return best[0], most, best[1]


def sweep(run, walls, shape, yaws, tilt=TILT, step=4, limit=SPAN, key=False):
    """Guard and module are the same left and right, so rolling to one side is enough with both signs of yaw."""
    shapes = shape if isinstance(shape, list) else [shape]
    angles = [(y, p, r) for y in yaws for p in range(-tilt, tilt + 1, step) for r in range(0, tilt + 1, 2 * step)]
    jobs = [(walls, s, angles[i::4], limit, key) for s in shapes for i in range(4)]
    parts = list(zip(run(lowest, jobs), jobs))
    (height, _, pose), job = min(parts, key=lambda r: r[0][0])
    return height, max(r[1] for r, _ in parts), (pose, f'pins {job[1]["pin"]} mm')


STRAIGHT = (-8, 0, 8, 172, 180, 188)            # only here can two or more pins of a row meet their sockets


def guard(run, walls, full=True):
    """List of problems. full=False stops after the first question, enough for a planted fault."""
    bad, text = [], []
    low, _, pose = sweep(run, walls, SHAPES if full else SHAPES[0], STRAIGHT)
    text.append(f'plug in the port, pins of 5.6 to 9 mm, tilt up to {TILT} degrees: lowest pin {low} mm above the sockets at yaw, pitch, roll, x, y = {pose}')
    if low < KEEP:
        bad.append(text[-1])
    if not full:
        return bad, text
    low, most, pose = sweep(run, walls, SMALL, [y for y in range(0, 360, 20) if y % 180 > 8 and y % 180 < 172], step=7)
    text.append(f'module turned sideways and leaned on the guard: at most {most} pin in a contact hole, up to {max(0, -low):.2f} mm deep, at {pose}')
    if most > 1:
        bad.append(text[-1])
    for name, shape in (('short pins', SMALL), ('long pins', LARGE)):
        low, _, pose = sweep(run, walls, {**shape, 'plug': None}, (172, 176, 180, 184, 188), tilt=12, step=3, key=True)
        text.append(f'module turned round, no plug, {name}: it cannot be pushed home, tilted pins get at most {max(0, -low):.1f} mm into the sockets')
        if low < -3:                            # the key at L6 stops it, so the supplies must be off while docking
            bad.append(text[-1])
    free = lowest((walls, {**SMALL, 'plug': None}, [(0, 0, 0)], 1, False))[0]
    if free != -SOCKET:
        bad.append(f'the module cannot be docked: pins stop at {free} mm')
    front = max(b[3] for b in walls if b[0] < CX < b[1] and b[3] < Y1)
    room = Y1 - MOD['edge'] - MOD['over'] - front
    text.append(f'module docked: {room:.2f} mm in front of the port')
    if not 0.3 < room < 1.5:
        bad.append(text[-1])
    return bad, text


def box(col, row, w, h):
    return col - w / 2 / P, row - h / 2 / P, col + w / 2 / P, row + h / 2 / P


def bodies():
    """Largest outlines from the data sheets, in hole pitches."""
    hole = lambda x: x / P + 1
    walls = [b for v in c.guard_walls().values() for b in v]
    out = {'XH-L': box(21, 15, 2.54, 22.9), 'XH-R': box(27, 15, 2.54, 22.9), 'JH1': box(10.5, 14, 8.9, 25.58), 'JH2 plug': box(11, 7, 2.6, 2.6),
           **{f'RH{n}': box(16, 7 + n, 6.8, 2.5) for n in range(1, 13)}, 'FH1': box(8, 3, 7.9, 3.0), 'DH1': box(12, 3, 5.2, 2.7),
           'DH2': box(19, 5, 5.2, 2.7), 'CH1': box(20.5, 7, 6.8, 6.8), 'CH2': box(23, 11.5, 2.54, 3.81), 'CH3': box(7, 15.5, 2.54, 3.81),
           'CH4': box(16, 3.5, 5.5, 5.5), 'UH1': (20 - 5.2 / P, 3 - 2.72 / P, 20 + 5.2 / P, 3 + 2.2 / P)}
    for i, b in enumerate(walls):
        out[f'guard wall {i + 1}'] = tuple(map(hole, (b[0], b[2], b[1], b[3])))
    for i, f in enumerate(c.guard_feet()):
        out[f'guard foot {i + 1}'] = tuple(map(hole, (f[0], f[2], f[1], f[3])))
    for name, (x, y) in c.DRILL.items():
        if name.startswith('foot'):
            out[name + ' screw'] = box(x, y, 6.0, 6.0)
    return out


def layout(rep):
    leads = list(HOLE.values())
    twice = [n for n, h in HOLE.items() if leads.count(h) > 1]
    rep('every lead has its own hole on the 31 x 19 board', twice + [n for n, (x, y) in HOLE.items() if not (1 <= x <= 31 and 1 <= y <= 19)])
    close = lambda h, q: max(abs(h[0] - q[0]), abs(h[1] - q[1])) <= 1
    run = {(n, h) for n, _, path in BARE for h in cells(path)} | set(HOLE.items())
    rep('no lead and no bare wire within one hole of a 3.2 mm hole', [f'{n} at {h} near {d}' for n, h in sorted(run) for d, q in c.DRILL.items() if close(h, q)])
    body, hit = bodies(), []
    names = list(body)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            pair = {a.split()[0], b.split()[0]}
            if pair == {'guard'} or (pair == {'guard', 'foot'} and 'foot 4 screw' in (a, b)):
                continue                        # one printed part, and the screw that holds it
            A, B = body[a], body[b]
            gap = max(max(A[0], B[0]) - min(A[2], B[2]), max(A[1], B[1]) - min(A[3], B[3])) * P
            if {a, b} == {'CH1', 'DH2'}:        # CH1 is round
                gap = math.dist((20.5, 7), (19 + 2.6 / P, 5 + 1.35 / P)) * P - 3.4
            if gap < -0.01:
                hit.append(f'{a} and {b} overlap by {-gap:.2f} mm')
    for part, r in (('CH1', 3.4), ('CH4', 2.75)):    # the bent leads of the neighbours, 0.4 mm thick from the middle
        x, y = (body[part][0] + body[part][2]) / 2, (body[part][1] + body[part][3]) / 2
        hit += [f'{part} touches the lead at {n}' for n, h in HOLE.items() if n.split('.')[0] != part and math.dist((x, y), h) * P < r + 0.5]
    rep('no two parts overlap', hit)
    inner = (21 - 1.38 / P, 11 - 1.59 / P, 27 + 1.38 / P, 19 + 1.59 / P)
    under = [n for n, b in body.items() if b[0] < inner[2] and b[2] > inner[0] and b[1] < inner[3] and b[3] > inner[1]]
    rep('only the two sockets and CH2 sit under the module', [] if set(under) == {'XH-L', 'XH-R', 'CH2'} else under)
    edge = [n for n, b in body.items() if n[:5] != 'guard' and (b[0] < 1 - 1.9 / P or b[1] < 1 - 2.14 / P or b[2] > 31 + 1.9 / P or b[3] > 19 + 2.14 / P)]
    rep('every part except the guard stays inside the board edge', edge)

    # connections
    up = {}

    def find(h):
        while up.setdefault(h, h) != h:
            h = up[h]
        return h
    for _, _, path in BARE:
        g = cells(path)
        for h in g[1:]:
            up[find(h)] = find(g[0])
    links = c.wires()
    for w in links:
        up[find(w[3])] = find(w[5])
    made = collections.defaultdict(list)
    for n, h in HOLE.items():
        made[find(h)].append(n)
    made = {tuple(sorted(v)) for v in made.values()}
    want = {tuple(sorted(v)) for v in SUPPLY.values()}
    for r in c.table('wiring_table.csv'):
        if r['Carrier part'].startswith('RH'):
            part = r['Carrier part'].split()[0]
            want |= {tuple(sorted((r['Carrier pin'], part + '.1'))), tuple(sorted((r['Module position'], part + '.2')))}
    want |= {(n,) for n in ('JH1.2', 'L6', 'R1', 'R2')}
    rep('the links join exactly what they should', [f'joined: {" ".join(x)}' for x in sorted(made - want)] + [f'missing: {" ".join(x)}' for x in sorted(want - made)])
    clear = min((min(off(h, a, b) for a, b in zip(c.route(w), c.route(w)[1:])) * P, w[0], n)
                for w in links for n, h in HOLE.items() if h not in (w[3], w[5]))
    rep('no insulated wire runs over a joint of another net', [] if clear[0] > 0.88 else [f'{clear[1]} passes {clear[2]} at {clear[0]:.2f} mm'])
    long = [(round(c.length(c.route(w))), w[0]) for w in links if c.length(c.route(w)) >= 45]
    rep('no insulated wire is longer than 45 mm', [str(x) for x in long])


def cells(path):
    """Every hole a bare wire runs over."""
    out = [path[0]]
    for a, b in zip(path, path[1:]):
        n = max(abs(a[0] - b[0]), abs(a[1] - b[1]))
        assert n and (a[0] == b[0] or a[1] == b[1]), path
        out += [(a[0] + (b[0] - a[0]) * i // n, a[1] + (b[1] - a[1]) * i // n) for i in range(1, n + 1)]
    return out


def off(p, a, b):
    vx, vy = b[0] - a[0], b[1] - a[1]
    n = vx * vx + vy * vy
    t = 0 if n == 0 else max(0, min(1, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / n))
    return math.hypot(p[0] - a[0] - t * vx, p[1] - a[1] - t * vy)


def saved(rep):
    """The saved tables and the guard file against this source."""
    text = lambda h: f'{h[0]}/{h[1]}'
    bad = []
    if not c.solder_list_matches((c.HERE / 'carrier_solder_list.csv').read_bytes()):
        bad.append('carrier_solder_list.csv differs from carrier_a08.py')
    ends = {'JH1': ('JH1.1', 'JH1.14'), 'XH-L': ('L1', 'L9'), 'XH-R': ('R1', 'R9'), 'UH1': ('UH1.IN', 'UH1.GND', 'UH1.OUT')}
    drill = {'GUARD': ('guard screw', 'foot 4'), 'TIE': ('cable tie',), 'FEET': ('foot 1', 'foot 2', 'foot 3', 'foot 4')}
    parts = c.table('carrier_parts.csv')
    for p in parts:
        n = p['Part']
        want = [c.DRILL[d] for d in drill[n]] if n in drill else [HOLE[k] for k in ends.get(n) or
                ([n] if n in HOLE else [k for k in HOLE if k.split('.')[0] == n])]
        if n in ('DH1', 'DH2') and want != [HOLE[n + '.A'], HOLE[n + '.K']]:
            bad.append(n)
        if f'{p["Hole 1"]} {p["Hole 2"]}'.split() != [text(h) for h in want]:
            bad.append(f'{n}: listed {p["Hole 1"]} {p["Hole 2"]}, drawn {" ".join(map(text, want))}')
    missing = {k.split('.')[0] for k in HOLE if k[0] not in 'LR' or k.startswith(('LEAD', 'RH'))} - {p['Part'] for p in parts}
    rep('carrier_parts.csv and carrier_solder_list.csv equal the drawing data', bad + [f'not listed: {n}' for n in sorted(missing)])
    data, faces = c.guard_stl()
    edges = collections.Counter()
    volume = 0.0
    for _, *t in faces:
        q = [(x, -y, z) for x, y, z in (t[0], t[2], t[1])]
        for a, b in zip(q, q[1:] + q[:1]):
            edges[a, b] += 1
        (a, b, d) = q
        volume += (a[0] * (b[1] * d[2] - b[2] * d[1]) - a[1] * (b[0] * d[2] - b[2] * d[0]) + a[2] * (b[0] * d[1] - b[1] * d[0])) / 6
    bad = [f'open edge {e}' for e, n in edges.items() if n != 1 or edges[e[1], e[0]] != 1][:3]
    if (c.HERE / 'usb_guard.stl').read_bytes() != data:
        bad.append('usb_guard.stl differs from carrier_a08.py')
    if not 5000 < volume < 14000:
        bad.append(f'volume {volume:.0f} mm3')
    rep(f'usb_guard.stl is one closed body of {volume / 1000:.1f} cm3 and equals the drawing data', bad)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--self-test', action='store_true')
    a = ap.parse_args()
    count = [0, 0]

    def rep(name, problems, note=''):
        count[bool(problems)] += 1
        print(f'{"FAIL" if problems else "PASS"}  {name}{note}')
        for p in problems[:6]:
            print('        ', p)
    layout(rep)
    saved(rep)
    flat = lambda **k: [b for v in c.guard_walls(**k).values() for b in v]
    with ProcessPoolExecutor(4) as pool:
        run = lambda f, jobs: list(pool.map(f, jobs))
        bad, text = guard(run, flat())
        rep('with a USB plug in the port no pin reaches a socket, and a docked module leaves no room for a plug', bad)
        for t in text:
            print('        ', t)
        if a.self_test:
            post = [(CX - 2.5, CX + 2.5, Y1 - 3 * P - 2.5, Y1 - 3 * P + 2.5, 25.0)]
            for name, walls in (('the brass post of RC3 alone', post), ('front wall missing', flat(skip=('front',))),
                                ('rear wall missing', flat(skip=('rear',))), ('left wall missing', flat(skip=('left',))),
                                ('walls only 30 mm high', flat(height=30.0)), ('walls 5 mm away from the module', flat(gap=5.0))):
                found = guard(run, walls, full=False)[0]
                rep(f'self-test: {name} is found', [] if found else ['accepted'])
            for name, change in (('CH2 on the ground pin', lambda: HOLE.update({'CH2.1': (22, 12)})), ('CH3 against JH1', lambda: HOLE.update({'CH3.1': (8, 16)})),
                                 ('regulator turned round', lambda: HOLE.update({'UH1.IN': (21, 3), 'UH1.OUT': (19, 3)})),
                                 ('5 V bus one hole too long', lambda: BARE.__setitem__(0, ('5 V bus', '5V', [(21, 3), (21, 12)]))),
                                 ('guard screw at the 5 V bus', lambda: c.DRILL.update({'guard screw': (22, 7)}))):
                keep, bare, drill = dict(HOLE), list(BARE), dict(c.DRILL)
                change()
                seen = []
                layout(lambda n, p, note='': seen.extend(p))
                saved(lambda n, p, note='': seen.extend(p))
                HOLE.clear(), HOLE.update(keep), c.DRILL.update(drill)
                BARE[:] = bare
                rep(f'self-test: {name} is found', [] if seen else ['accepted'])
    print(f'check_carrier_a08: {count[0]}/{sum(count)} checks passed. Calculated from drawings: V-09 stays open until part E of the harness checks.')
    return bool(count[1])


if __name__ == '__main__':
    sys.exit(main())
