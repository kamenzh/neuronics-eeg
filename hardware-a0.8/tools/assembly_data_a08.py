#!/usr/bin/env python3
"""A0.8 hand-assembly lists, one set per build (base and expansion).

Sources: assembly-a08.json (stages, checks, markings), design-a08.json (nets, positions, Variant)
and parts-a08.json (values, MPNs). Writes hardware-a0.8/assembly/:
  stages-a08-base.csv, stages-a08-expansion.csv   every fitted part in soldering order
  readings-a08.csv      unpowered meter checks with limits, per build and step
  resistors-a08.csv     what a meter shows across every fitted resistor, in circuit

Readings come from the resistor network of the parts fitted up to that step. Chips count as open.
Limits use the part tolerance, the meter error and the temperature allowance of assembly-a08.json.
Resistance between two nodes rises with every resistor in the network, so all-low and all-high
values give the true limits. Nothing here is measured.

Usage:  python hardware-a0.8/tools/assembly_data_a08.py           write the files
        python hardware-a0.8/tools/assembly_data_a08.py --check   compare with the saved files, write nothing
"""
import csv
import io
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from a08_common import A08, SLOTS, catalog, design, fitted, mpn_for  # noqa: E402

OUT = A08 / 'assembly'
OPEN_OHM = 1e6                 # a meter reading above this passes an "open" check
LINK_OHM = .05


def source():
    return json.loads((A08 / 'assembly-a08.json').read_text(encoding='utf-8'))


def natural(ref):
    head = ref.rstrip('0123456789')
    return head, int(ref[len(head):] or 0)


def ohm(text):
    m = re.match(r'^([\d.]+)([RkM]?)(\d*)', text)
    x = float(m[1] + ('.' + m[3] if m[3] else '')) * {'': 1, 'R': 1, 'k': 1e3, 'M': 1e6}[m[2]]
    return max(x, LINK_OHM)


def farad(text):
    m = re.match(r'^([\d.]+)([pnu])F', text)
    return float(m[1]) * {'p': 1e-12, 'n': 1e-9, 'u': 1e-6}[m[2]]


def tolerance(group):
    """Part tolerance in percent, from the catalogue text. A missing number is an error, not a guess."""
    if group['value'].startswith('0R'):
        return 0.0
    known = {'RT0805B': .1, 'RG2012P-104-B': .1, 'RC0805F': 1, 'RC0603F': 1, 'RC1206F': 1, 'CRCW0805499RF': 1, 'RMCF0805F': 1,
             'ERJ-P08J': 5}
    hits = [t for prefix, t in known.items() if group['mpn'].startswith(prefix)]
    if len(hits) != 1:
        raise SystemExit(f'FAIL: no tolerance rule for {group["mpn"]}')
    return hits[0]


def between(resistors, a, b):
    """Resistance between nets a and b of [(net, net, ohm)], or None when nothing connects them."""
    if a == b:
        return 0.0
    near, todo = {b}, [b]
    links = {}
    for x, y, r in resistors:
        links.setdefault(x, []).append(y)
        links.setdefault(y, []).append(x)
    while todo:
        for n in links.get(todo.pop(), []):
            if n not in near:
                near.add(n)
                todo.append(n)
    if a not in near:
        return None
    index = {n: i for i, n in enumerate(sorted(near - {b}))}
    g = np.zeros((len(index), len(index)))
    for x, y, r in resistors:
        if x not in near:
            continue
        for p, q in ((x, y), (y, x)):
            if p in index:
                g[index[p], index[p]] += 1 / r
                if q in index:
                    g[index[p], index[q]] -= 1 / r
    rhs = np.zeros(len(index))
    rhs[index[a]] = 1.0
    return float(np.linalg.solve(g, rhs)[index[a]])


def eng(value, unit):
    if value is None:
        return 'open'
    if unit == 'ohm' and value <= LINK_OHM:
        return '0 ohm'
    for scale, prefix in ((1e6, 'M'), (1e3, 'k'), (1, ''), (1e-6, 'u'), (1e-9, 'n'), (1e-12, 'p')):
        if value >= scale * .9995:
            return f'{value / scale:.4g} {prefix}{unit}'
    return f'{value:.2f} {unit}'


class Model:
    def __init__(self):
        self.src, self.parts = source(), {p['ref']: p for p in design()['parts']}
        self.group = {r: g for g in catalog()['groups'] for r in g['references']}
        self.steps = [(st, s) for st in self.src['stages'] for s in st['steps']]
        self.step_of = {}
        for st, s in self.steps:
            for r in s['refs']:
                if r in self.step_of:
                    raise SystemExit(f'FAIL: {r} is in two assembly steps')
                self.step_of[r] = s['step']
        self.net = {f'{r}.{n}': v for r, p in self.parts.items() for n, v in p['nets'].items()}
        self.verify()

    def slots(self, build):
        return self.src['builds'][build]['slots']

    def refs(self, build):
        sets = [{r for r, p in self.parts.items() if not self.group[r].get('no_part') and fitted(p['variant'], s)} for s in self.slots(build)]
        if any(s != sets[0] for s in sets):
            raise SystemExit(f'FAIL: the slots of build {build} have different populations')
        return sets[0]

    def verify(self):
        if sorted(s for b in self.src['builds'] for s in self.slots(b)) != sorted(SLOTS):
            raise SystemExit('FAIL: the builds do not cover the three slots once')
        need = set().union(*(self.refs(b) for b in self.src['builds']))
        never = {r for r, p in self.parts.items() if p['variant'] == 'DNP'}
        problems = [f'not in any step: {sorted(need - set(self.step_of), key=natural)}'] if need - set(self.step_of) else []
        if set(self.step_of) - need:
            problems.append(f'in a step but never fitted: {sorted(set(self.step_of) - need, key=natural)}')
        if never != set(self.src['never_fitted']):
            problems.append(f'never_fitted differs from the DNP parts: {sorted(never ^ set(self.src["never_fitted"]))}')
        for st, s in self.steps:
            wrong = [r for r in s['refs'] if self.parts[r].get('pcb_side', 'F') != st['side']]
            if wrong:
                problems.append(f'step {s["step"]} holds parts of the other side: {wrong}')
            if 'one value at a time' in s['name']:
                seen, last = set(), None
                for r in s['refs']:
                    m = self.group[r]['mpn']
                    if m != last and m in seen:
                        problems.append(f'step {s["step"]}: {m} is split')
                    seen.add(m)
                    last = m
        if problems:
            raise SystemExit('FAIL: ' + '; '.join(problems))

    def resistors(self, refs, corner=0):
        """[(net, net, ohm)] of the fitted resistors. corner -1 or +1 puts every part at its limit."""
        out = []
        for r in refs:
            if not re.fullmatch(r'R\d+', r):
                continue
            g, n = self.group[r], self.parts[r]['nets']
            pct = tolerance(g) + (self.src['meter']['temperature_pct'] if tolerance(g) else 0)
            out.append((n['1'], n['2'], ohm(g['value']) * (1 + corner * pct / 100)))
        return out

    def upto(self, build, step):
        """Fitted parts once `step` is finished; '0' is the bare board, None the complete board."""
        order = [s['step'] for _, s in self.steps]
        done = set(order if step is None else [] if step == '0' else order[:order.index(step) + 1])
        return {r for r in self.refs(build) if self.step_of[r] in done}

    def network(self, build, step, corner=0):
        if build == 'stack':
            # J18 and J19 join nets of equal name. Every other net of the expansion is its own.
            joined = {n for r in ('J18', 'J19') for n in self.parts[r]['nets'].values() if n}
            lower = [tuple(n if n in joined else 'EXP ' + n for n in e[:2]) + e[2:]
                     for e in self.resistors(self.refs('expansion'), corner)]
            return self.resistors(self.refs('base'), corner) + lower
        extra = [(self.net['J18.5'], self.net['J18.8'], LINK_OHM)] if step == 'wire' else []
        return self.resistors(self.upto(build, None if step == 'wire' else step), corner) + extra

    def node(self, name):
        """Net at a probe place. A test point has one pad, so TP5 means TP5.1."""
        return self.net[name if '.' in name else name + '.1']

    def reading(self, build, c):
        a, b = self.node(c['red']), self.node(c['black'])
        err = self.src['meter']['resistance_pct'] / 100
        if c['kind'] == 'cap':
            g = self.group[c['value']]
            v, tol = farad(g['value']), 10 + self.src['meter']['capacitance_pct']
            return eng(v, 'F'), eng(v * (1 - tol / 100), 'F'), eng(v * (1 + tol / 100), 'F')
        if c['kind'] == 'diode':
            return 'diode mode', '0.15 V', '0.45 V'
        if c['kind'] == 'blocked':
            return 'no reading in diode mode', '', ''
        if c['kind'] == 'noshort':
            return 'high, not steady', '20 kohm', ''
        step = None if c['after'] in ('stack', 'wire') else c['after']
        v, lo, hi = (between(self.network(build, c['after'] if c['after'] in ('wire',) else step, k), a, b) for k in (0, -1, 1))
        if c['kind'] == 'open' or v is None:
            if v is not None and v < OPEN_OHM:
                raise SystemExit(f'FAIL: {c["red"]} to {c["black"]} on {build} reads {v:.0f} ohm, not open')
            return 'open', '1 Mohm', ''
        if v < 1:
            return 'below 1 ohm', '', '1 ohm'
        return eng(v, 'ohm'), eng(lo * (1 - err), 'ohm'), eng(hi * (1 + err), 'ohm')


def render(rows):
    buf = io.StringIO()
    csv.writer(buf, lineterminator='\n').writerows(rows)
    return buf.getvalue()


def build_files():
    m, files = Model(), {}
    mark = {k: v['marking'] for k, v in m.src['markings'].items()}
    for build in m.src['builds']:
        slot, have = m.slots(build)[0], m.refs(build)
        rows = [['Step', 'Order', 'Reference', 'Value', 'MPN', 'Marking', 'Side', 'X mm', 'Y mm', 'Rotation', 'Step name']]
        n = 0
        for st, s in m.steps:
            for r in s['refs']:
                if r not in have:
                    continue
                n += 1
                g, p = m.group[r], m.parts[r]['pcb']
                mpn = mpn_for(g, slot)
                rows.append([s['step'], n, r, g['value'], mpn, mark.get(mpn, ''), 'bottom' if st['side'] == 'B' else 'top',
                             f'{p[0]:.10g}', f'{p[1]:.10g}', f'{p[2] % 360:g}', s['name']])
        files[f'stages-a08-{build}.csv'] = render(rows)
    rows = [['Build', 'After step', 'Red lead', 'Black lead', 'Expected', 'Low limit', 'High limit', 'What it proves', 'Remark']]
    for c in m.src['checks']:
        for build in c['builds']:
            rows.append([build, c['after'], c['red'], c['black'], *m.reading(build, c), c['proves'], c.get('chip', '')])
    files['readings-a08.csv'] = render(rows)
    rows = [['Reference', 'Side', 'Step', 'Marked value', 'Base, after its stage', 'Base, finished', 'Expansion, after its stage', 'Expansion, finished']]
    last_step = {st['stage']: st['steps'][-1]['step'] for st in m.src['stages']}
    every = set().union(*(m.refs(b) for b in m.src['builds']))
    for r in sorted((x for x in every if re.fullmatch(r'R\d+', x)), key=natural):
        n, cells = m.parts[r]['nets'], []
        for build in ('base', 'expansion'):
            for step in (last_step[int(m.step_of[r].split('.')[0])], None):
                cells.append(eng(between(m.network(build, step), n['1'], n['2']), 'ohm') if r in m.refs(build) else 'empty')
        rows.append([r, 'bottom' if m.parts[r].get('pcb_side') == 'B' else 'top', m.step_of[r], m.group[r]['value'], *cells])
    files['resistors-a08.csv'] = render(rows)
    return files


def main():
    files = build_files()
    if '--check' in sys.argv[1:]:
        stale = [n for n, t in files.items() if not (OUT / n).is_file() or (OUT / n).read_text(encoding='utf-8') != t]
        extra = sorted(p.name for p in OUT.glob('*-a08*.csv') if p.name not in files)
        if stale or extra:
            print(f'assembly-data FAIL: stale or missing {stale}, unexpected {extra}')
            return 1
        print(f'assembly-data PASS: {len(files)}/{len(files)} lists equal a fresh build from the source data')
        return 0
    OUT.mkdir(exist_ok=True)
    for name, text in files.items():
        (OUT / name).write_text(text, encoding='utf-8', newline='\n')
    print(f'assembly-data: wrote {len(files)} files to {OUT}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
