#!/usr/bin/env python3
"""Two-way comparison of every A0.8 document that names a part. Read-only.

    python -B hardware-a0.8/tools/check_consistency_a08.py [--root DIR] [--netlist FILE]

The saved board is read with this file's own text parser and the schematic through a fresh KiCad
netlist, so nothing here shares code with the tools that write the lists. Compared both ways, for
reference, value, footprint, MPN per slot, population, X, Y, rotation and side:

    board <-> schematic (parts and every pad net)      board <-> design and parts data
    board <-> three slot BOMs <-> purchasing list      board <-> three placement files
    board <-> two stage lists, with the soldering order
    the same lists as copied into the held hand-assembly ZIP
    board <-> labels and NOT FITTED marks in the assembly PDF, and the build sheets per stage
    board legend <-> design data, and a printed name for every fitted part
    harness wiring table <-> schematic nets <-> interface-a08.json <-> carrier solder list <-> test list
    buying list <-> purchasing list, its sums and the cost table in BUYING_DELTA.md
    leads that the mechanics check counts as cut <-> the soldering step that says so

Exit 0 when everything agrees, 1 otherwise. Writes validation/consistency-a08.json unless --root
points elsewhere.
"""
import argparse
import collections
import csv
import io
import json
import math
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
CLI = 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe'
SLOTS = ('SLOT1', 'SLOT2', 'SOLO')
# Written out here, not read from any file under test.
EXPECTED_FITTED = {'SLOT1': 219, 'SLOT2': 148, 'SOLO': 219}
EXPECTED_BUYING_CODES = 76
ONLY_ONE_MAKER = {'SN74LVC1G17DBVR'}            # the SPI clock receiver: no other maker's part is approved
BOM_FILES = {'SLOT1': ('bom-a08-slot1-base.csv', 'BOM-slot1-base.csv'), 'SLOT2': ('bom-a08-slot2.csv', 'BOM-slot2.csv'),
             'SOLO': ('bom-a08-standalone.csv', 'BOM-standalone.csv')}
POS_FILES = {'SLOT1': ('pos-a08-slot1.csv', 'Placement-slot1.csv'), 'SLOT2': ('pos-a08-slot2.csv', 'Placement-slot2.csv'),
             'SOLO': ('pos-a08-solo.csv', 'Placement-standalone.csv')}
STAGE_FILES = {'SLOT1': ('stages-a08-base.csv', 'Stages-base.csv'), 'SLOT2': ('stages-a08-expansion.csv', 'Stages-expansion.csv')}
BUYING = ('bom-a08-purchasing.csv', 'BOM-purchasing.csv')
RING_MM = 3.0                                   # room for the iron and flux around U1
TITLES = {'SLOT1': 'slot 1 (base, top of stack)', 'SLOT2': 'slot 2 (expansion, below)', 'SOLO': 'base used alone'}
QTY12 = 'Qty 12 ch (slots 1-2)'
# Pads of the ESP32-S3-Zero counted from the USB end, from Waveshare's drawing.
MODULE = {f'{row}{i + 1}': pad for row, pads in
          (('L', '5V GND 3V3 GPIO1 GPIO2 GPIO3 GPIO4 GPIO5 GPIO6'), ('R', 'TX RX GPIO13 GPIO12 GPIO11 GPIO10 GPIO9 GPIO8 GPIO7'))
          for i, pad in enumerate(pads.split())}
# The supply side of the carrier. Terminal .1 is hole 1 of the part: anode, plus side or input. The regulator has .1 IN, .2 GND, .3 OUT.
CARRIER_SUPPLY = {'lead': {'LEAD+.1', 'FH1.1'}, 'fused': {'FH1.2', 'DH1.1'}, 'VIN': {'DH1.2', 'CH4.1', 'UH1.1'},
                  '5V': {'UH1.3', 'DH2.2', 'CH1.1', 'CH2.1', 'L1'},
                  'GND': {'LEAD-.1', 'UH1.2', 'CH4.2', 'DH2.1', 'CH1.2', 'CH2.2', 'CH3.2', 'L2', 'JH1.1'}, '3V3': {'CH3.1', 'L3', 'JH1.11'}}
COST_LINES = {'Five bare boards': 'BOARDS', 'Spacers and feet': 'STACK', 'Controller carrier': 'CARRIER', 'Cables': 'CABLES',
              'Supply leads': 'LEADS', 'Links and shunt': 'LINKS', 'Test parts, with 20 electrode leads': 'TEST',
              'Tuning parts': 'TUNING', 'Practice chips': 'PRACTICE'}


def natural(ref):
    m = re.match(r'([A-Za-z]+)(\d+)$', ref)
    return (m[1], int(m[2])) if m else (ref, 0)


def names(refs, n=8):
    refs = sorted(refs, key=natural)
    return ' '.join(refs[:n]) + (f' and {len(refs) - n} more' if len(refs) > n else '')


def fitted(variant, slot):
    table = {'ALL': SLOTS, 'BASE': ('SLOT1', 'SOLO'), 'DNP': ()}
    slots = table.get(variant, tuple(variant.split(',')))
    if not set(slots) <= set(SLOTS) or variant == '':
        raise ValueError(f'unknown variant {variant!r}')
    return slot in slots


def turn(dx, dy, degrees):
    a = math.radians(degrees)
    return dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)


def unquote(text):
    return text.replace('\\"', '"').replace('\\n', '\n').replace('\\\\', '\\')


STRING = r'"((?:[^"\\]|\\.)*)"'


def read_board(path):
    """{ref: record} and the board texts, from the KiCad file text."""
    text = path.read_bytes().decode('utf-8').replace('\r\n', '\n')
    blocks = re.findall(r'\n\t\(footprint (.*?)\n\t\)(?=\n)', text, re.S)
    if len(blocks) != text.count('\n\t(footprint '):
        raise ValueError('footprint blocks not recognised')
    parts, texts = {}, []
    for b in blocks:
        props = {unquote(k): (unquote(v), rest) for k, v, rest in
                 re.findall(r'\n\t\t\(property ' + STRING + ' ' + STRING + r'(.*?)\n\t\t\)', b, re.S)}
        ref = props['Reference'][0]
        at = [float(x) for x in re.search(r'\n\t\t\(at ([^)]*)\)', b)[1].split()]
        x, y, rot = at[0], at[1], at[2] if len(at) > 2 else 0.0
        side = {'F.Cu': 'top', 'B.Cu': 'bottom'}[re.search(r'\n\t\t\(layer "([^"]*)"\)', b)[1]]
        attr = (re.search(r'\n\t\t\(attr ([^)]*)\)', b) or ['', ''])[1].split()
        pads = []
        for number, kind, body in re.findall(r'\n\t\t\(pad ' + STRING + r' (\w+)(.*?)\n\t\t\)', b, re.S):
            p = [float(v) for v in re.search(r'\(at ([^)]*)\)', body)[1].split()]
            size = [float(v) for v in re.search(r'\(size ([^)]*)\)', body)[1].split()]
            net = re.search(r'\(net ' + STRING + r'\)', body)
            dx, dy = turn(p[0], p[1], rot)
            pads.append(dict(number=number, x=x + dx, y=y + dy, rot=p[2] if len(p) > 2 else 0.0, size=size,
                             net=unquote(net[1]) if net else None, npth=kind == 'np_thru_hole'))
        shown = {k: ('(hide yes)' not in rest, (re.search(r'\(layer "([^"]*)"', rest) or ['', ''])[1])
                 for k, (_, rest) in props.items()}
        if ref in parts:
            raise ValueError(f'{ref} appears twice on the board')
        parts[ref] = dict(footprint=unquote(re.match(STRING, b)[1]), value=props['Value'][0],
                          mpn=props.get('Candidate_MPN', ('',))[0], mpn_slot2=props.get('Candidate_MPN_SLOT2', ('',))[0],
                          variant=props.get('Variant', ('',))[0], x=x, y=y, rot=rot % 360, side=side, attr=attr, pads=pads,
                          printed=shown['Reference'][0] and shown['Reference'][1] in ('F.SilkS', 'B.SilkS'),
                          printed_side={'F.SilkS': 'top', 'B.SilkS': 'bottom'}.get(shown['Reference'][1]))
    for t, body in re.findall(r'\n\t\(gr_text ' + STRING + r'(.*?)\n\t\)', text, re.S):
        at = [float(v) for v in re.search(r'\(at ([^)]*)\)', body)[1].split()]
        texts.append((unquote(t), round(at[0], 3), round(at[1], 3), re.search(r'\(layer "([^"]*)"', body)[1]))
    return parts, texts


def read_netlist(path):
    tree = ET.parse(path)
    parts, pins = {}, {}
    for c in tree.findall('components/comp'):
        f = {x.get('name'): x.text or '' for x in c.findall('fields/field')}
        flags = {p.get('name') for p in c.findall('property')}
        parts[c.get('ref')] = dict(value=c.findtext('value'), footprint=c.findtext('footprint'), mpn=f.get('Candidate_MPN', ''),
                                   mpn_slot2=f.get('Candidate_MPN_SLOT2', ''), variant=f.get('Variant', ''),
                                   dnp='dnp' in flags, no_bom='exclude_from_bom' in flags)
    for net in tree.findall('nets/net'):
        for node in net.findall('node'):
            pins[node.get('ref'), node.get('pin')] = net.get('name')
    return parts, pins


def fresh_netlist(root):
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / 'net.xml'
        subprocess.run([CLI, 'sch', 'export', 'netlist', '--format', 'kicadxml', '-o', str(out),
                        str(root / 'kicad/neuronic_a08.kicad_sch')], check=True, capture_output=True)
        return read_netlist(out)


class Report:
    def __init__(self):
        self.results = []

    def add(self, name, problems, count):
        problems = list(problems)
        self.results.append(dict(check=name, ok=not problems, compared=count, problems=problems[:12], problem_count=len(problems)))


def differences(label, a, b):
    """Two dicts key -> dict of fields; every key and every shared field, both ways."""
    out = [f'{label}: {names(set(a) - set(b))} only on the board' for _ in [0] if set(a) - set(b)]
    out += [f'{label}: {names(set(b) - set(a))} not on the board' for _ in [0] if set(b) - set(a)]
    for key in sorted(set(a) & set(b), key=lambda k: natural(k if isinstance(k, str) else k[0])):
        for field in b[key]:
            x, y = a[key][field], b[key][field]
            same = abs(x - y) < 5e-4 if isinstance(x, float) and isinstance(y, float) else x == y
            if not same:
                out.append(f'{label}: {key} {field}: board {x!r}, list {y!r}')
    return out


def table(data):
    rows = list(csv.reader(io.StringIO(data.decode('utf-8'))))
    head, body = rows[0], rows[1:]
    if any(len(r) != len(head) for r in body):
        raise ValueError('a row has the wrong number of columns')
    return [dict(zip(head, r)) for r in body]


def keyed(rows, column, label, problems):
    seen = collections.Counter(r[column] for r in rows)
    twice = [r for r, n in seen.items() if n > 1]
    if twice:
        problems.append(f'{label}: {names(twice)} listed more than once')
    return {r[column]: r for r in rows}


def lists(rep, source, read, board, body):
    """The BOM, placement and stage lists of one place: the project folder or the ZIP."""
    slot = SLOTS[0]
    def mpn(ref, slot):
        p = board[ref]
        return p['mpn_slot2'] if slot == 'SLOT2' and p['mpn_slot2'] else p['mpn']
    fit = {s: {r for r in body if fitted(board[r]['variant'], s)} for s in SLOTS}
    short = lambda r: board[r]['footprint'].split(':')[-1]
    boms, problems, n = {}, [], 0
    for slot, files in BOM_FILES.items():
        rows = keyed(table(read('bom', files)), 'Reference', files[0], problems)
        want = {r: dict(Value=board[r]['value'], Footprint=short(r), MPN=mpn(r, slot), Variant=board[r]['variant'],
                        Fit='FIT' if r in fit[slot] else 'DNP') for r in body}
        got = {r: {k: v[k] for k in ('Value', 'Footprint', 'MPN', 'Variant', 'Fit')} for r, v in rows.items()}
        problems += differences(files[0], want, got)
        boms[slot] = rows
        n += len(rows)
    rep.add(f'{source}: slot BOMs equal the board, both ways', problems, n)

    problems, n = [], 0
    for slot, files in POS_FILES.items():
        rows = keyed(table(read('bom', files)), 'Ref', files[0], problems)
        # KiCad's position file: Y up, rotation as stored in the board on both sides, page origin.
        want = {r: dict(Val=board[r]['value'], Package=short(r), PosX=board[r]['x'], PosY=-board[r]['y'], Rot=board[r]['rot'],
                        Side=board[r]['side']) for r in fit[slot]}
        got = {r: dict(Val=v['Val'], Package=v['Package'], PosX=float(v['PosX']), PosY=float(v['PosY']),
                       Rot=float(v['Rot']) % 360, Side=v['Side']) for r, v in rows.items()}
        problems += differences(files[0], want, got)
        n += len(rows)
    rep.add(f'{source}: placement files equal the board, both ways', problems, n)

    problems, n = [], 0
    for slot, files in STAGE_FILES.items():
        raw = table(read('assembly', files))
        rows = keyed(raw, 'Reference', files[0], problems)
        want = {r: {'Value': board[r]['value'], 'MPN': mpn(r, slot), 'Side': board[r]['side'], 'X mm': board[r]['x'],
                    'Y mm': board[r]['y'], 'Rotation': board[r]['rot']} for r in fit[slot]}
        got = {r: {'Value': v['Value'], 'MPN': v['MPN'], 'Side': v['Side'], 'X mm': float(v['X mm']), 'Y mm': float(v['Y mm']),
                   'Rotation': float(v['Rotation'])} for r, v in rows.items()}
        problems += differences(files[0], want, got)
        problems += order(files[0], raw, board)
        n += len(rows)
    rep.add(f'{source}: stage lists equal the board, both ways, in a safe order', problems, n)

    buying = table(read('bom', BUYING))
    want = collections.defaultdict(lambda: dict.fromkeys(SLOTS, 0))
    makers, substitutes = collections.defaultdict(set), []
    for slot, rows in boms.items():
        for r in rows.values():
            want[r['MPN']][slot] += r['Fit'] == 'FIT'
            makers[r['MPN']].add(r['Manufacturer'])
    problems = []
    columns = dict(zip(SLOTS, ('Qty slot 1 (base)', 'Qty slot 2', 'Qty 6 ch standalone')))
    got = keyed(buying, 'MPN', BUYING[0], problems)
    if set(got) != set(want):
        problems.append(f'purchasing codes differ: only in slot BOMs {sorted(set(want) - set(got))}, only in purchasing {sorted(set(got) - set(want))}')
    for code in sorted(set(got) & set(want)):
        q = {s: int(got[code][columns[s]]) for s in SLOTS}
        if q != want[code]:
            problems.append(f'{code}: purchasing {q}, slot BOMs {want[code]}')
        if int(got[code][QTY12]) != q['SLOT1'] + q['SLOT2']:
            problems.append(f'{code}: the 12-channel total is not slot 1 plus slot 2')
        if {got[code]['Manufacturer']} != makers[code]:
            problems.append(f'{code}: manufacturer {got[code]["Manufacturer"]!r} against {sorted(makers[code])}')
        refs = {r for s in SLOTS for r in body if mpn(r, s) == code}
        if set(got[code]['References'].split()) != refs:
            problems.append(f'{code}: references {names(set(got[code]["References"].split()) ^ refs)} differ')
        if code in ONLY_ONE_MAKER and got[code]['Substitute']:
            problems.append(f'{code}: a substitute is listed for the SPI clock receiver')
    bought = sum(1 for q in want.values() if q['SLOT1'] + q['SLOT2'])
    if bought != EXPECTED_BUYING_CODES:
        problems.append(f'{bought} buying codes with a quantity, expected {EXPECTED_BUYING_CODES}')
    rep.add(f'{source}: purchasing list equals the slot BOMs', problems, len(got))
    return fit


def order(label, rows, board):
    """Rules that protect the build: no blocked chip, no finished connector in the way, power first."""
    rows = [r for r in rows if r['Reference'] in board]          # parts not on the board are reported by the caller
    if 'U1' not in board:
        return [f'{label}: U1 is not on the board']
    out, u1 = [], board['U1']['pads']
    step = {r['Reference']: tuple(int(v) for v in r['Step'].split('.')) + (int(r['Order']),) for r in rows}
    turns = [k[2] for k in step.values()]
    if sorted(step.values()) != list(step.values()) or any(b <= a for a, b in zip(turns, turns[1:])):
        out.append(f'{label}: rows are not in soldering order')
    if 'U1' not in step:
        return out + [f'{label}: U1 missing']
    near = [r for r in step if r != 'U1' and board[r]['side'] == 'top' and step[r] < step['U1'] and gap(board[r]['pads'], u1) < RING_MM]
    if near:
        out.append(f'{label}: {names(near)} within {RING_MM} mm of U1 and soldered before it')
    for r in ('J18', 'J19'):
        if r in step and any(step[o][0] > step[r][0] for o in step):
            out.append(f'{label}: {r} is not in the last stage')
    for r in ('U23', 'U2', 'U3', 'R166', 'C119', 'C120'):
        if r not in step or step[r][0] != 1:
            out.append(f'{label}: {r} is not in stage 1')
    for r in ('R155', 'R156', 'R158', 'R166', 'C119', 'C120'):
        if r in step and 'U23' in step and step[r] > step['U23']:
            out.append(f'{label}: {r} comes after U23, so it can no longer be measured alone')
    return out


def box(p):
    w, h = p['size']
    a = math.radians(p['rot'])
    bw, bh = abs(w * math.cos(a)) + abs(h * math.sin(a)), abs(w * math.sin(a)) + abs(h * math.cos(a))
    return p['x'] - bw / 2, p['y'] - bh / 2, p['x'] + bw / 2, p['y'] + bh / 2


def gap(pads_a, pads_b):
    best = 1e9
    for a in map(box, pads_a):
        for b in map(box, pads_b):
            dx, dy = max(a[0] - b[2], b[0] - a[2], 0), max(a[1] - b[3], b[1] - a[3], 0)
            best = min(best, math.hypot(dx, dy))
    return best


def words(page):
    """[(text, x, y)] of each text run on a PDF page, at its centre."""
    out = []
    for block in page.get_text('dict')['blocks']:
        for line in block.get('lines', []):
            t = ''.join(s['text'] for s in line['spans']).strip()
            if t:
                x0, y0, x1, y1 = line['bbox']
                out.append((t, (x0 + x1) / 2, (y0 + y1) / 2))
    return out


def fit_axis(pairs):
    """Least-squares scale and offset: board = k * page + c."""
    n = len(pairs)
    mx, my = sum(p for p, _ in pairs) / n, sum(b for _, b in pairs) / n
    k = sum((p - mx) * (b - my) for p, b in pairs) / sum((p - mx) ** 2 for p, _ in pairs)
    return k, my - k * mx


def drawings(rep, pdf, board, body, fit):
    """Whole-board pages: every label over its own part, and NOT FITTED exactly on the empty ones."""
    problems, n, seen = [], 0, collections.Counter()
    for page in pdf:
        ws = words(page)
        head = ' '.join(t for t, _, _ in ws)
        slot = next((s for s in SLOTS if TITLES[s] in head), None)
        if slot is None or 'Whole board' not in head:
            continue
        side = 'bottom' if 'bottom side' in head else 'top'
        seen[slot, side] += 1
        labels = [(t, x, y) for t, x, y in ws if t in board]
        want = {r for r in board if board[r]['side'] == side and 'board_only' not in board[r]['attr']}
        got = collections.Counter(t for t, _, _ in labels)
        if set(got) != want or max(got.values(), default=0) != 1:
            problems.append(f'{slot} {side}: labels differ from the board: {names(set(got) ^ want)}')
            continue
        centre = {r: ((min(box(p)[0] for p in board[r]['pads']) + max(box(p)[2] for p in board[r]['pads'])) / 2,
                      (min(box(p)[1] for p in board[r]['pads']) + max(box(p)[3] for p in board[r]['pads'])) / 2) for r in want}
        plain = [l for l in labels if not l[0].startswith('J')]      # jack bodies reach far beyond their pads
        kx, cx = fit_axis([(x, centre[t][0]) for t, x, _ in plain])
        ky, cy = fit_axis([(y, centre[t][1]) for t, _, y in plain])
        if (kx > 0) != (side == 'top') or ky < 0 or abs(abs(kx) / ky - 1) > 0.005:
            problems.append(f'{slot} {side}: page is not a plain view of this side (scale {kx:.4f}, {ky:.4f})')
        off = [t for t, x, y in plain if math.hypot(kx * x + cx - centre[t][0], ky * y + cy - centre[t][1]) > 1.0]
        off += [t for t, x, y in labels if t.startswith('J') and gap([dict(x=kx * x + cx, y=ky * y + cy, size=(0, 0), rot=0)], board[t]['pads']) > 6]
        if off:
            problems.append(f'{slot} {side}: labels away from their parts: {names(off)}')
        # A red cross is two lines through the middle of the part, where its label is.
        middle = [((i[1].x + i[2].x) / 2, (i[1].y + i[2].y) / 2) for d in page.get_drawings() for i in d['items']
                  if i[0] == 'l' and d.get('color') and d['color'][0] > 0.7 and max(d['color'][1:]) < 0.1]
        crossed = collections.Counter(min(labels, key=lambda l: math.hypot(l[1] - mx, l[2] - my))[0] for mx, my in middle)
        marks = [t for t, _, _ in ws if t == 'NOT FITTED']
        empty = {r for r in want & body if r not in fit[slot]}
        if set(crossed) != empty or set(crossed.values()) - {2}:
            problems.append(f'{slot} {side}: crossed out {names(crossed)}, expected {names(empty)}')
        if len(marks) != len(empty):
            problems.append(f'{slot} {side}: {len(marks)} NOT FITTED marks for {len(empty)} empty positions')
        n += len(labels) + len(marks)
    missing = [k for k in ((s, side) for s in SLOTS for side in ('top', 'bottom')) if seen[k] != 1]
    if missing:
        problems.append(f'whole-board pages missing or repeated: {missing}')
    rep.add('assembly PDF: labels and NOT FITTED marks equal the board', problems, n)


def sheets(rep, pdf, stage_rows):
    """Build sheets: the parts named for each stage are exactly those of the stage list."""
    got, problems = collections.defaultdict(set), []
    for page in pdf:
        text = page.get_text()
        m = re.search(r'\|\s+(BASE|EXPANSION)\b.*?\nStage (\d)', text, re.S)
        if not m:
            problems.append(f'page {page.number + 1} names no build and stage')
            continue
        key = ({'BASE': 'SLOT1', 'EXPANSION': 'SLOT2'}[m[1]], int(m[2]))
        for count, value, refs in re.findall(r'^\s*(\d+) x (.*?)\]:((?:\s+[A-Z]+\d+)+)', text, re.M):
            refs = refs.split()
            if len(refs) != int(count):
                problems.append(f'{key}: "{count} x {value}" lists {len(refs)} parts')
            got[key] |= set(refs)
    want = collections.defaultdict(set)
    for slot, rows in stage_rows.items():
        for r in rows:
            want[slot, int(r['Step'].split('.')[0])].add(r['Reference'])
    for key in sorted(set(want) | set(got)):
        if want[key] != got[key]:
            problems.append(f'{key[0]} stage {key[1]}: {names(want[key] ^ got[key])} differ between the sheets and the stage list')
    rep.add('build sheets: parts per stage equal the stage lists', problems, sum(map(len, got.values())))


def sheet_readings(rep, pdf, readings, members):
    """A build sheet may only ask for meter readings that the archived list has, and only name files of the archive."""
    problems, asked = [], 0
    have = collections.defaultdict(set)
    for r in readings:
        have[r['Build'], r['After step'].split('.')[0]].add(r['After step'])
    for page in pdf:
        text = ' '.join(page.get_text().split())
        m = re.search(r'\|\s+(BASE|EXPANSION)\b.*?Stage (\d)', text)
        if not m or 'list continued' in text:
            continue
        said = re.search(r'Meter checks without power after step ([\d. a-z]*?): see (\S+)', text)
        steps = set(re.findall(r'\d\.\d', said[1])) if said else set()
        want = {s for s in have[m[1].lower(), m[2]] if '.' in s}
        asked += len(steps)
        if steps != want:
            problems.append(f'{m[1]} stage {m[2]}: the page asks for {sorted(steps)}, the list has {sorted(want)}')
        problems += [f'{m[1]} stage {m[2]}: {n} is not in the archive' for n in re.findall(r'[\w-]+\.csv', re.sub(r'\(in the project: \S+\)', '', text)) if n not in members]
        if not said and 'No meter checks after this stage' not in text:
            problems.append(f'{m[1]} stage {m[2]}: the page does not say if anything is measured')
    rep.add('build sheets: they ask only for readings of the archived list', problems, asked)


def cut_leads(rep, root, board):
    """The mechanics check counts on short leads below the base. The step that solders such a part must ask for the cut."""
    load = lambda name: json.loads((root / name).read_text(encoding='utf-8'))
    heights = load('mechanics-a08.json')['parts']
    steps = [s for stage in load('assembly-a08.json')['stages'] for s in stage['steps']]
    refs = sorted((r for r, p in board.items() if p['variant'] != 'DNP' and heights.get(p['mpn'], {}).get('clip')), key=natural)
    problems = [] if refs else ['no part with cut leads found']
    for r in refs:
        step = next(s for s in steps if r in s['refs'])
        asks = [t for t in re.split(r'(?<=[a-z])\. ', step.get('note', '')) if t.startswith('Trim')]
        named = [set(re.findall(r'\b[A-Z]+\d+\b', t)) for t in asks]        # a request without names covers the whole step
        if not any(not n or r in n for n in named):
            problems.append(f'{r}: step {step["step"]} does not ask to cut its leads')
    rep.add('every lead that must be cut is named in its soldering step', problems, len(refs))


def holes(text):
    return [tuple(map(int, h)) for h in re.findall(r'(\d+)/(\d+)', text)]


def carrier_groups(parts, links):
    """What the solder list really joins: {terminal: hole}, {hole: group} and the links that close a loop."""
    at, loops = {}, []
    for p in parts:
        a, b = holes(p['Hole 1']), holes(p['Hole 2'])
        if p['Part'] == 'JH1':                                  # two columns, odd pins on the notch side
            at.update({f'JH1.{n}': (a[0][0] + (n - 1) % 2, a[0][1] + (n - 1) // 2) for n in range(1, 15)})
        elif p['Part'].startswith('XH-'):
            at.update({f'{p["Part"][-1]}{i + 1}': (a[0][0], a[0][1] + i) for i in range(b[0][1] - a[0][1] + 1)})
        elif p['Part'] == 'JH2':
            at['JH2'] = a[0]
        elif p['Part'] not in ('GUARD', 'TIE', 'FEET'):
            at.update({f'{p["Part"]}.{i + 1}': h for i, h in enumerate(a + b)})
    root = {}

    def find(h):
        while root.setdefault(h, h) != h:
            h = root[h]
        return h
    for l in links:
        path = holes(' '.join((l['From hole'], l['Via holes'], l['To hole'])))
        if l['Kind'].startswith('bare'):                        # a bare wire touches every hole it passes
            path = [(x, y) for (x0, y0), (x1, y1) in zip(path, path[1:])
                    for x in range(min(x0, x1), max(x0, x1) + 1) for y in range(min(y0, y1), max(y0, y1) + 1)]
        if all(find(h) == find(path[0]) for h in path):
            loops.append(l['Net'])
        for h in path[1:]:
            root[find(path[0])] = find(h)
    return at, {h: find(h) for h in [*root, *at.values()]}, loops


def harness(rep, root, pins):
    """The four harness tables against the schematic, the interface data and each other."""
    wires, parts, links, tests = (table((root / 'harness' / n).read_bytes()) for n in
                                  ('wiring_table.csv', 'carrier_parts.csv', 'carrier_solder_list.csv', 'continuity_test.csv'))
    data = json.loads((root / 'interface-a08.json').read_text(encoding='utf-8'))
    problems = []
    board_side = keyed([w for w in wires if w['Board pin']], 'Board pin', 'wiring table', problems)
    run_ok = data['controller']['fault_input']
    want = {f'J11.{j["pin"]}': (j['net'], j['gpio'], j['direction']) for j in data['j11']}
    want['TP10'] = ('HOST_RUN_OK', run_ok['gpio'], run_ok['direction'])
    if set(board_side) != set(want):
        problems.append(f'board pins differ from the interface data: {sorted(set(board_side) ^ set(want))}')
    for pin in sorted(set(board_side) & set(want)):
        w, (net, gpio, direction) = board_side[pin], want[pin]
        saved = pins.get(tuple(pin.split('.')) if '.' in pin else (pin, '1'))
        saved = None if saved and saved.startswith('unconnected-') else saved
        if not saved == net == (None if w['Net'] == 'KEY' else w['Net']):
            problems.append(f'{pin}: schematic {saved!r}, interface data {net!r}, wiring table {w["Net"]!r}')
        if w['Carrier pin'] != pin.replace('J11.', 'JH1.').replace('TP10', 'JH2'):
            problems.append(f'{pin}: goes to {w["Carrier pin"]}')
        if gpio is not None and (w['Module pad'], w['Direction']) != (f'GPIO{gpio}', direction):
            problems.append(f'{pin}: wiring table {w["Module pad"]} {w["Direction"]}, interface data GPIO{gpio} {direction}')
        node = w['Board test node']
        if net and pins.get(tuple(node.split('.'))) != net:
            problems.append(f'{pin}: test node {node} is on {pins.get(tuple(node.split(".")))!r}, not on {net}')
    for w in wires:
        if w['Module position'] and MODULE.get(w['Module position']) != w['Module pad']:
            problems.append(f'{w["Net"]}: {w["Module pad"]} is not at {w["Module position"]}')
    places = [w['Module position'] for w in wires if w['Module position']]
    if sorted(places) != sorted(MODULE):
        problems.append('the wiring table does not list every module pad once')
    rep.add('harness: wiring table equals the schematic and the interface data', problems, len(wires))

    # Expected joints: one resistor in every signal, the rest as drawn. Everything else must stay alone.
    signals = {w['Net']: (w['Carrier pin'], w['Carrier part'].split()[0], w['Module position'])
               for w in board_side.values() if w['Carrier part'].startswith('RH')}
    joints = {name: set(t) for name, t in CARRIER_SUPPLY.items()}
    for net, (pin, resistor, place) in signals.items():
        joints[net], joints[net + ' (module side)'] = {pin, resistor + '.1'}, {resistor + '.2', place}
    at, group, loops = carrier_groups(parts, links)
    twice = [t for t, h in at.items() if list(at.values()).count(h) > 1]
    problems = [f'two leads in one hole: {" ".join(twice)}'] if twice else []
    made = collections.defaultdict(set)
    for t, h in at.items():
        made[group[h]].add(t)
    wanted = {t: name for name, ts in joints.items() for t in ts}
    for ts in made.values():
        names_here = {wanted.get(t, f'open {t}') for t in ts}
        if len(names_here) > 1:
            problems.append(f'joined by mistake: {sorted(names_here)}')
    for name, ts in joints.items():
        if len({group.get(at.get(t)) for t in ts}) != 1:
            problems.append(f'{name}: not all of {" ".join(sorted(ts))} are joined')
    for l in links:
        there = {wanted.get(t) for t in made[group[holes(l['From hole'])[0]]]}
        if there != {l['Net']}:
            problems.append(f'step {l["Step"]}: named {l["Net"]}, belongs to {sorted(map(str, there))}')
    if loops != ['GND']:                                        # the return path of the ribbon is doubled on purpose
        problems.append(f'parallel wires {loops}, expected only the second ground wire')
    if len(signals) != 12 or {r for _, r, _ in signals.values()} != {p['Part'] for p in parts if p['Part'].startswith('RH')}:
        problems.append('not exactly one 470 ohm resistor for each of the 12 signals')
    rep.add('harness: the carrier wires join exactly what the wiring table asks for', problems, len(links) + len(at))

    done = collections.Counter((t['Part of the test'][0], t['From'], t['To'], t['Pass if'].split(' (')[0]) for t in tests)
    need = {('A', f'ribbon socket 1 position {n}', f'ribbon socket 2 position {n}', 'less than 1 ohm') for n in range(1, 15)}
    need.add(('A', 'RUN_OK wire, one end', 'RUN_OK wire, other end', 'less than 1 ohm'))
    for w in board_side.values():
        if not w['Module pad']:
            continue
        socket = f'module socket {w["Module position"]} ({w["Module pad"]})'
        limit = '460 to 480 ohm' if w['Carrier part'].startswith('RH') else 'less than 1 ohm'
        need |= {('B', w['Carrier pin'].replace('.', ' pin '), socket, limit), ('C', socket, f'board node {w["Board test node"]}', limit)}
        if w['Module pad'] != 'GND':
            need.add(('D', f'module pad {w["Module pad"]}', f'board node {w["Board test node"]}', limit))
    problems = [f'missing: {k}' for k in sorted(need - set(done))] + [f'listed twice: {k}' for k, n in done.items() if n > 1]
    problems += [f'no such signal: {k}' for k in sorted(set(done) - need) if k[3] == '460 to 480 ohm']
    if [int(t['No']) for t in tests] != list(range(1, len(tests) + 1)):
        problems.append('test numbers are not 1, 2, 3 and so on')
    rep.add('harness: the test list measures every connection', problems, len(tests))


def shopping(rep, root):
    """The buying list against the purchasing list, and the printed sums against both buying files."""
    problems, read = [], lambda name: table((root / 'bom' / name).read_bytes())
    bom = {r['MPN']: r for r in read(BUYING[0]) if int(r[QTY12])}
    rows = keyed(read('buying-list-a08.csv'), 'MPN', 'buying list', problems)
    now = {k: r for k, r in rows.items() if int(r['RC3.1 need'])}
    problems += [f'{k}: in the purchasing list, not in the buying list' for k in sorted(set(bom) - set(now))]
    problems += [f'{k}: in the buying list, not in the purchasing list' for k in sorted(set(now) - set(bom))]
    for k in sorted(set(bom) & set(now)):
        for mine, theirs in (('Manufacturer',) * 2, ('Value',) * 2, ('References',) * 2, ('RC3.1 need', QTY12)):
            if now[k][mine] != bom[k][theirs]:
                problems.append(f'{k}: {mine} {now[k][mine]!r}, purchasing list {bom[k][theirs]!r}')
    extras = read('extras-a08.csv')
    lines = [(r['MPN'], int(r['RC3.1 need']), int(r['Spares']), r) for r in rows.values()]
    for name, need, spare, r in lines + [(r['Item'], int(r['Need']), int(r['Spare']), r) for r in extras]:
        price, total = r['EUR each ex VAT'], r['EUR total ex VAT']
        if 'MPN' in r and (int(r['Buy in total']) != need + spare
                           or int(r['Missing in the RC1 carts']) != max(0, need + spare - int(r['RC1 carts cover'])) * (need > 0)):
            problems.append(f'{name}: quantities do not add up')
        if price and (abs(float(total) - (need + spare) * float(price)) > 0.00501 or not r['Price basis']):
            problems.append(f'{name}: total or price source is wrong')
        if not price and need and r.get('Status', 'buy') not in ('reported as owned', 'own or borrow'):
            problems.append(f'{name}: no price')
    cost = collections.defaultdict(float)
    for name, need, spare, r in lines:
        if r['EUR each ex VAT']:
            cost['Board parts for 12 channels'] += need * float(r['EUR each ex VAT'])
            cost['Spares of board parts'] += spare * float(r['EUR each ex VAT'])
    for label, group in COST_LINES.items():
        cost[label] = sum(float(r['EUR total ex VAT'] or 0) for r in extras if r['Group'] == group and r['Status'] not in ('optional', 'not now'))
    if {r['Group'] for r in extras} - set(COST_LINES.values()) != {'EQUIPMENT', 'LATER'}:
        problems.append('an extras group is missing in the cost table')
    cost = {k: round(v, 2) for k, v in cost.items()}    # a reader adds the printed numbers
    cost['**Sum**'] = sum(cost.values())
    cost['**With 20 % VAT**'] = 1.2 * cost['**Sum**']
    page = (root / 'bom/BUYING_DELTA.md').read_text(encoding='utf-8')
    printed = {k: float(v) for k, v in re.findall(r'^\| ([^|]+?) \| \**(\d+\.\d\d)\** \|$', page, re.M)}
    problems += [f'BUYING_DELTA.md: {k} is {printed.get(k)}, the lists give {v:.2f}' for k, v in cost.items()
                 if abs(printed.get(k, -1) - v) > 0.0051]
    new = sum(int(r['RC1 carts cover']) == 0 for r in now.values())
    if f'For {new} board part numbers the carts cover nothing' not in page:
        problems.append(f'BUYING_DELTA.md: the carts cover nothing for {new} part numbers')
    rep.add('buying lists equal the purchasing list and the printed sums', problems, len(rows) + len(extras))


def clamp(rep, root, board, texts):
    """The bench plan names a print and a depth for the vise. Nothing on the outer layers may lie under the jaws."""
    page = (root / 'BENCH.md').read_text(encoding='utf-8')
    m = re.search(r'\*\*upper edge\*\*, at the print `([^`]+)`.*?at most (\d+) mm wide and hold at most ([\d.]+) mm', page)
    spot = [x for t, x, y, layer in texts if m and t == m[1]]
    if len(spot) != 1:
        return rep.add('bench plan: nothing lies under the jaws of the vise', ['clamping place not found'], 1)
    half, low = int(m[2]) / 2, 50 + float(m[3])    # the upper edge is at y = 50
    items = [(f'{r}.{q["number"]}', q['x'], q['y'], max(q['size']) / 2) for r, p in board.items() for q in p['pads']]
    text = (root / 'kicad/neuronic_a08.kicad_pcb').read_bytes().decode('utf-8').replace('\r\n', '\n')
    for body in re.findall(r'\n\t\((?:segment|via)\n(.*?)\n\t\)', text, re.S):
        if '(layer "In' in body:
            continue
        ends = re.findall(r'\((?:start|end|at) ([\d.]+) ([\d.]+)\)', body)
        wide = float(re.search(r'\((?:width|size) ([\d.]+)\)', body)[1]) / 2
        items.append((f'track or via at {ends[0]}', min(float(e[0]) for e in ends), min(float(e[1]) for e in ends), wide))
        items.append((f'track or via at {ends[-1]}', max(float(e[0]) for e in ends), min(float(e[1]) for e in ends), wide))
    rep.add('bench plan: nothing lies under the jaws of the vise',
            sorted({n for n, x, y, r in items if abs(x - spot[0]) < half + r and y - r < low}), len(items))


def check(root, netlist=None):
    rep = Report()
    board, texts = read_board(root / 'kicad/neuronic_a08.kicad_pcb')
    sch, pins = read_netlist(netlist) if netlist else fresh_netlist(root)
    design = json.loads((root / 'design-a08.json').read_text(encoding='utf-8'))
    catalogue = json.loads((root / 'parts-a08.json').read_text(encoding='utf-8'))
    holes = {r for r, p in board.items() if 'board_only' in p['attr']}
    electrical = {r: p for r, p in board.items() if r not in holes}
    body = {r for r, p in electrical.items() if 'exclude_from_bom' not in p['attr']}
    bare = set(electrical) - body

    fields = ('value', 'footprint', 'mpn', 'mpn_slot2', 'variant')
    problems = differences('schematic', electrical, {r: {k: p[k] for k in fields} for r, p in sch.items()})
    problems += [f'{r}: do-not-populate flag differs' for r in set(electrical) & set(sch)
                 if not (sch[r]['dnp'] == ('dnp' in board[r]['attr']) == (board[r]['variant'] == 'DNP'))]
    problems += [f'{r}: BOM exclusion differs' for r in set(electrical) & set(sch) if sch[r]['no_bom'] != (r in bare)]
    problems += [f'{r}: not a bare test pad or mounting hole, but outside the BOM' for r in bare
                 if not (r.startswith('TP') and board[r]['footprint'].endswith('TestPoint_Pad_D1.5mm') and not board[r]['mpn'])]
    if len(holes) != 4 or not all(re.match(r'H\d$', r) for r in holes):
        problems.append(f'mounting holes: {names(holes)}')
    rep.add('board and schematic list the same parts', problems, len(electrical) * len(fields))

    pad_net = {}
    problems = []
    for r, p in electrical.items():
        for q in p['pads']:
            if q['npth'] or q['number'] == '':
                continue
            if pad_net.setdefault((r, q['number']), q['net']) != q['net']:
                problems.append(f'{r}.{q["number"]}: two pads with this number on different nets')
    problems += [f'{r}.{n}: pad has no schematic pin' for r, n in set(pad_net) - set(pins)]
    problems += [f'{r}.{n}: schematic pin has no pad' for r, n in set(pins) - set(pad_net)]
    problems += [f'{r}.{n}: board {pad_net[r, n]!r}, schematic {pins[r, n]!r}' for r, n in set(pins) & set(pad_net) if pins[r, n] != pad_net[r, n]]
    rep.add('every pad has the net of its schematic pin', problems, len(pad_net))

    data = {}
    for g in catalogue['groups']:
        for r in g['references']:
            data[r] = dict(value=g['value'], footprint=g['footprint'], mpn='' if g.get('no_part') else g['mpn'],
                           mpn_slot2=g.get('mpn_by_slot', {}).get('SLOT2', ''))
    for p in design['parts']:
        v = p['variant']
        data.setdefault(p['ref'], {})['variant'] = ','.join(v) if isinstance(v, list) else v
        data[p['ref']]['side'] = 'bottom' if p.get('pcb_side') == 'B' else 'top'
    rep.add('board and source data list the same parts', differences('source data', electrical, data), len(data) * 6)

    problems = [f'{s}: {sum(fitted(board[r]["variant"], s) for r in body)} fitted, expected {n}' for s, n in EXPECTED_FITTED.items()
                if sum(fitted(board[r]['variant'], s) for r in body) != n]
    problems += [f'{r}: base and base used alone differ' for r in body if fitted(board[r]['variant'], 'SLOT1') != fitted(board[r]['variant'], 'SOLO')]
    rep.add('population: 219 on the base, 148 on the expansion', problems, len(body))

    want = collections.Counter((t['text'], round(float(t['xy'][0]), 3), round(float(t['xy'][1]), 3),
                                t.get('layer', 'B.SilkS' if t.get('side') == 'B' else 'F.SilkS')) for t in design['board']['texts'])
    got = collections.Counter(texts)
    problems = [f'printed but not in the design data: {k}' for k in (got - want)] + [f'in the design data but not printed: {k}' for k in (want - got)]
    unprinted = {r for r, p in electrical.items() if not p['printed'] and not r.startswith('TP')}
    listed = set(design['board']['ref_text']['fab'])
    if unprinted != listed:
        problems.append(f'parts without a printed name differ from the listed ones: {names(unprinted ^ listed)}')
    problems += [f'{r}: name printed on the other side' for r, p in electrical.items() if p['printed'] and p['printed_side'] != p['side']]
    rep.add('board legend equals the design data', problems, len(texts) + len(electrical))

    def project(folder, files):
        return (root / folder / files[0]).read_bytes()
    fit = lists(rep, 'project', project, board, body)
    stage_rows = {s: table(project('assembly', f)) for s, f in STAGE_FILES.items()}

    zip_path = root / 'fabrication/A0.8/Neuronic-A0.8-hand-assembly.zip'
    harness(rep, root, pins)
    if (root / 'bom/buying-list-a08.csv').exists():     # not in the public repository
        shopping(rep, root)
    else:
        print('SKIP buying lists: bom/buying-list-a08.csv is not there')
    cut_leads(rep, root, electrical)
    clamp(rep, root, board, texts)
    with zipfile.ZipFile(zip_path) as z:
        members = {n: z.read(n) for n in z.namelist()}
    want = {f[1] for f in (*BOM_FILES.values(), *POS_FILES.values(), *STAGE_FILES.values(), BUYING)} | {'Assembly-per-slot.pdf', 'Build-sheets.pdf', 'Meter-readings.csv'}
    rep.add('hand-assembly ZIP: every compared file is there', [f'missing: {n}' for n in sorted(want - set(members))], len(want))
    if want - set(members):
        return rep.results
    lists(rep, 'hand-assembly ZIP', lambda folder, files: members[files[1]], board, body)
    import pymupdf
    drawings(rep, pymupdf.open(stream=members['Assembly-per-slot.pdf'], filetype='pdf'), board, body, fit)
    pages = pymupdf.open(stream=members['Build-sheets.pdf'], filetype='pdf')
    sheets(rep, pages, stage_rows)
    sheet_readings(rep, pages, table(members['Meter-readings.csv']), set(members))
    return rep.results


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--root', type=Path, default=HERE, help='a hardware-a0.8 folder')
    ap.add_argument('--netlist', type=Path, help='KiCad XML netlist exported from the same schematic')
    a = ap.parse_args()
    results = check(a.root, a.netlist)
    bad = [r for r in results if not r['ok']]
    for r in bad:
        print(f"FAIL {r['check']}: " + '; '.join(r['problems']))
    if a.root.resolve() == HERE:
        (HERE / 'validation/consistency-a08.json').write_text(json.dumps(
            {'tool': 'hardware-a0.8/tools/check_consistency_a08.py', 'results': results}, indent=1) + '\n', encoding='utf-8', newline='\n')
    print(f"consistency {'FAIL' if bad else 'PASS'}: {len(results) - len(bad)}/{len(results)} comparisons agree, "
          f"{sum(r['compared'] for r in results)} items")
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
