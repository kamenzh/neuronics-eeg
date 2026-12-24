#!/usr/bin/env python3
"""Deliberate faults for check_consistency_a08.py. Every fault is made in its own temporary copy.

    python -B hardware-a0.8/tools/test_consistency_a08.py

A fault passes only when the named comparison fails and says why. The untouched copy must agree
everywhere. Nothing in the project is written.
"""
import concurrent.futures as cf
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_consistency_a08 as cc  # noqa: E402

A08 = Path(__file__).resolve().parents[1]
WORKERS = min(6, max(1, (os.cpu_count() or 2) // 2))
PCB, ZIP = 'kicad/neuronic_a08.kicad_pcb', 'fabrication/A0.8/Neuronic-A0.8-hand-assembly.zip'
S1, S2 = 'bom/bom-a08-slot1-base.csv', 'bom/bom-a08-slot2.csv'
P1, P2 = 'bom/pos-a08-slot1.csv', 'bom/pos-a08-slot2.csv'
G1, G2 = 'assembly/stages-a08-base.csv', 'assembly/stages-a08-expansion.csv'
BUY, DESIGN, PARTS = 'bom/bom-a08-purchasing.csv', 'design-a08.json', 'parts-a08.json'
SCH, BOMS, POS, STAGES = 'same parts', 'slot BOMs equal', 'placement files', 'stage lists equal'
PADS, SOURCE, POP, LEGEND = 'every pad', 'source data', 'population', 'board legend'
BUYING, PDF, SHEETS, ASKED = 'purchasing list equals', 'assembly PDF', 'build sheets: parts per stage', 'build sheets: they ask only'
WIRES, SOLDER, TESTS, CARRIER = (f'harness/{n}.csv' for n in ('wiring_table', 'carrier_solder_list', 'continuity_test', 'carrier_parts'))
SHOP, FACE = 'bom/buying-list-a08.csv', 'interface-a08.json'
STEPS, HEIGHTS, CUT = 'assembly-a08.json', 'mechanics-a08.json', 'every lead that must be cut'
TABLE, JOINS, METER, MONEY = 'wiring table equals', 'carrier wires join', 'test list measures', 'buying lists equal'
JAWS = 'jaws of the vise'


def sub(path, old, new, near=None):
    """Replace one exact text. With `near`, the first match after that text (inside one part)."""
    def edit(root):
        p = root / path
        data = p.read_bytes()
        crlf = b'\r\n' in data
        text = data.decode('utf-8').replace('\r\n', '\n')
        start = text.index(near) if near else 0
        at = text.index(old, start)
        if near is None and text.count(old) != 1:
            raise AssertionError(f'{path}: {old!r} is not unique')
        text = text[:at] + new + text[at + len(old):]
        p.write_bytes((text.replace('\n', '\r\n') if crlf else text).encode('utf-8'))
    return edit


def footprint(ref, change):
    """Change the text block of one board part. change(block) returns the new block, or '' to remove it."""
    def edit(root):
        p = root / PCB
        text = p.read_bytes().decode('utf-8').replace('\r\n', '\n')
        i = text.index(f'(property "Reference" "{ref}"')
        a, b = text.rindex('\n\t(footprint ', 0, i), text.index('\n\t)\n', i) + 3
        new = change(text[a:b])
        if new == text[a:b]:
            raise AssertionError(f'{ref}: the fault changes nothing')
        p.write_bytes((text[:a] + new + text[b:]).replace('\n', '\r\n').encode('utf-8'))
    return edit


def swap(a, b):
    def edit(root):
        x, y = (root / a).read_bytes(), (root / b).read_bytes()
        (root / a).write_bytes(y)
        (root / b).write_bytes(x)
    return edit


def rows(path, change):
    def edit(root):
        lines = (root / path).read_text(encoding='utf-8').splitlines()
        new = change(list(lines))
        if new == lines:
            raise AssertionError(f'{path}: the fault changes nothing')
        (root / path).write_text('\n'.join(new) + '\n', encoding='utf-8', newline='\n')
    return edit


def drop(ref, column=0):
    return lambda lines: [l for l in lines if l.split(',')[column] != ref]


def again(ref, column=0):
    return lambda lines: lines + [l for l in lines if l.split(',')[column] == ref]


def to_front(ref):
    def change(lines):
        mine = [l for l in lines if l.split(',')[2] == ref]
        step = lines[1].split(',')[0]
        return [lines[0], step + ',0,' + mine[0].split(',', 2)[2]] + [l for l in lines[1:] if l not in mine]
    return change


def after(ref, other):
    """Give `ref` the step and an order just behind `other`."""
    def change(lines):
        mine = next(l for l in lines if l.split(',')[2] == ref)
        rest = [l for l in lines if l != mine]
        i = next(k for k, l in enumerate(rest) if l.split(',')[2] == other)
        step, n = rest[i].split(',')[:2]
        head = rest[:i + 1] + [f'{step},{int(n) + 1},' + mine.split(',', 2)[2]]
        return head + rest[i + 1:]
    return change


def member(name, change):
    """Replace one file inside the hand-assembly ZIP only."""
    def edit(root):
        p = root / ZIP
        with zipfile.ZipFile(p) as z:
            files = {n: z.read(n) for n in z.namelist()}
        old = files[name]
        files[name] = change(files)
        if files[name] == old:
            raise AssertionError(f'{name}: the fault changes nothing')
        with zipfile.ZipFile(p, 'w', zipfile.ZIP_DEFLATED) as z:
            for n, d in files.items():
                z.writestr(n, d)
    return edit


def no_member(root):
    p = root / ZIP
    with zipfile.ZipFile(p) as z:
        files = {n: z.read(n) for n in z.namelist() if n != 'Stages-base.csv'}
    with zipfile.ZipFile(p, 'w', zipfile.ZIP_DEFLATED) as z:
        for n, d in files.items():
            z.writestr(n, d)


def without_page(files):
    import pymupdf
    d = pymupdf.open(stream=files['Assembly-per-slot.pdf'], filetype='pdf')
    d.delete_page(7)
    return d.tobytes()


def old_sheets(files):
    import pymupdf
    d = pymupdf.open(stream=files['Build-sheets.pdf'], filetype='pdf')
    d.delete_page(1)
    return d.tobytes()


def ask_for_nothing(files):
    """The page of stage 2 asks for readings after a step that has none, as RC3 did."""
    import pymupdf
    d = pymupdf.open(stream=files['Build-sheets.pdf'], filetype='pdf')
    page = next(p for p in d if 'Stage 2' in p.get_text())
    page.insert_text((40, 830), 'Meter checks without power after step 2.3: see Meter-readings.csv', fontsize=6)
    return d.tobytes()


def swap_titles(root):
    cc.TITLES = dict(cc.TITLES, SLOT1=cc.TITLES['SLOT2'], SLOT2=cc.TITLES['SLOT1'])


def swap_nets(block):
    return block.replace('(net "SCLK_BUF")', '(net "#")').replace('(net "SPI_SCLK_U14")', '(net "SCLK_BUF")').replace('(net "#")', '(net "SPI_SCLK_U14")')


# (fault, edit, comparison that must fail, words it must give, needs a new netlist)
FAULTS = [
    ('board: R155 moved 0.2 mm, lists not renewed', footprint('R155', lambda b: b.replace('(at 110.9 62 90)', '(at 111.1 62 90)', 1)), 'project: ' + POS, 'R155 PosX', 0),
    ('board: the same move against the archived lists', footprint('R155', lambda b: b.replace('(at 110.9 62 90)', '(at 111.1 62 90)', 1)), 'ZIP: ' + POS, 'R155 PosX', 0),
    ('board: R155 moved 3 mm, old drawing', footprint('R155', lambda b: b.replace('(at 110.9 62 90)', '(at 113.9 62 90)', 1)), PDF, 'labels away from their parts: R155', 0),
    ('board: C24 turned around', footprint('C24', lambda b: b.replace('(at 104 112.7 -90)', '(at 104 112.7 90)', 1)), 'project: ' + POS, 'C24 Rot', 0),
    ('board: R155 on the other side', footprint('R155', lambda b: b.replace('(layer "F.Cu")', '(layer "B.Cu")', 1)), 'project: ' + POS, 'R155 Side', 0),
    ('board: R20 with its RC2 value', footprint('R20', lambda b: b.replace('"Value" "220k"', '"Value" "2.2M"', 1)), SCH, 'R20 value', 0),
    ('board: latching U23', footprint('U23', lambda b: b.replace('"Candidate_MPN" "TPS25921ADR"', '"Candidate_MPN" "TPS25921LDR"', 1)), SCH, 'U23 mpn', 0),
    ('board: R51 fitted on both boards', footprint('R51', lambda b: b.replace('"Variant" "BASE"', '"Variant" "ALL"', 1)), POP, 'SLOT2: 149', 0),
    ('board: J18 without its expansion part', footprint('J18', lambda b: b.replace('"SSQ-112-01-G-D"', '""', 1)), SCH, 'J18 mpn_slot2', 0),
    ('board: R153 nets exchanged', footprint('R153', swap_nets), PADS, 'R153.1', 0),
    ('board: R166 missing', footprint('R166', lambda b: ''), SCH, 'R166 not on the board', 0),
    ('board: an extra unlisted part', footprint('R166', lambda b: b + b.replace('"R166"', '"R999"')), SCH, 'R999 only on the board', 0),
    ('board: C119 twice', footprint('C119', lambda b: b + b), 'crash', 'C119 appears twice', 0),
    ('board: printed name hidden', footprint('R158', lambda b: b.replace('(property "Reference" "R158"', '(property "Reference" "R158"\n\t\t\t(hide yes)', 1)), LEGEND, 'R158', 0),
    ('board: changed legend', sub(PCB, '(gr_text "J17 DO NOT FIT"', '(gr_text "J17 FIT"'), LEGEND, 'J17 FIT', 0),
    ('slot 2 BOM: long-tail J18', sub(S2, 'SSQ-112-01-G-D', 'SSQ-112-03-G-D'), 'project: ' + BOMS, 'J18 MPN', 0),
    ('slot 1 BOM: old R20 value', sub(S1, 'R20,220k', 'R20,2.2M'), 'project: ' + BOMS, 'R20 Value', 0),
    ('slot 1 BOM: wrong F1 footprint', sub(S1, 'Fuse', 'Fuse_1812', near='\nF1,'), 'project: ' + BOMS, 'F1 Footprint', 0),
    ('slot 1 BOM: both chip select links', rows(S1, lambda ls: [l.replace('DNP', 'FIT') if l.startswith('R81,') else l for l in ls]), 'project: ' + BOMS, 'R81 Fit', 0),
    ('slot 1 BOM: R166 left out', rows(S1, drop('R166')), 'project: ' + BOMS, 'R166 only on the board', 0),
    ('slot 1 BOM: C119 listed twice', rows(S1, again('C119')), 'project: ' + BOMS, 'C119 listed more than once', 0),
    ('slot BOMs exchanged', swap(S1, S2), 'project: ' + BOMS, 'Fit', 0),
    ('slot 1 placement: R155 0.1 mm off', sub(P1, '110.900000,-62.0', '111.000000,-62.0'), 'project: ' + POS, 'R155 PosX', 0),
    ('slot 1 placement: U23 turned 90 degrees', sub(P1, '0.000000,top', '90.000000,top', near='\nU23,'), 'project: ' + POS, 'U23 Rot', 0),
    ('slot 1 placement: U13 on top', sub(P1, 'bottom', 'top', near='\nU13,'), 'project: ' + POS, 'U13 Side', 0),
    ('slot 1 placement: old value', sub(P1, 'R20,220k', 'R20,2.2M'), 'project: ' + POS, 'R20 Val', 0),
    ('slot 1 placement: old package', sub(P1, 'SOIC-8_3.9x4.9mm_P1.27mm', 'SO-8'), 'project: ' + POS, 'U23 Package', 0),
    ('slot 1 placement: C119 left out', rows(P1, drop('C119')), 'project: ' + POS, 'C119 only on the board', 0),
    ('slot placements exchanged', swap(P1, P2), 'project: ' + POS, 'not on the board', 0),
    ('purchasing: one R166 short', rows(BUY, lambda ls: [l.replace(',1,1,1,2,R166', ',1,0,1,1,R166') for l in ls]), 'project: ' + BUYING, 'RC0805FR-072M4L', 0),
    ('purchasing: a code left out', rows(BUY, drop('RC0805FR-072M4L')), 'project: ' + BUYING, 'purchasing codes differ', 0),
    ('purchasing: substitute for the clock receiver', rows(BUY, lambda ls: [l + '74LVC1G17GW' if l.startswith('SN74LVC1G17DBVR') else l for l in ls]), 'project: ' + BUYING, 'substitute', 0),
    ('base stages: C119 left out', rows(G1, drop('C119', 2)), 'project: ' + STAGES, 'C119 only on the board', 0),
    ('base stages: C119 twice', rows(G1, lambda ls: ls + [next(l for l in ls if l.split(',')[2] == 'C119')]), 'project: ' + STAGES, 'C119 listed more than once', 0),
    ('base stages: C119 after U23', rows(G1, after('C119', 'U23')), 'project: ' + STAGES, 'C119 comes after U23', 0),
    ('base stages: J18 first', rows(G1, to_front('J18')), 'project: ' + STAGES, 'J18 is not in the last stage', 0),
    ('base stages: C31 next to U1 fitted before it', rows(G1, to_front('C31')), 'project: ' + STAGES, 'within 3.0 mm of U1', 0),
    ('expansion stages: base list used', swap(G1, G2), 'project: ' + STAGES, 'not on the board', 0),
    ('stage lists changed, old build sheets', rows(G1, after('R51', 'R95')), SHEETS, 'R51', 0),
    ('ZIP: placement of the other slot', member('Placement-slot1.csv', lambda f: f['Placement-slot2.csv']), 'ZIP: ' + POS, 'only on the board', 0),
    ('ZIP: old value in a BOM', member('BOM-slot1-base.csv', lambda f: f['BOM-slot1-base.csv'].replace(b'R20,220k', b'R20,2.2M')), 'ZIP: ' + BOMS, 'R20 Value', 0),
    ('ZIP: old stage list', member('Stages-expansion.csv', lambda f: f['Stages-expansion.csv'].replace(b'R166', b'R999')), 'ZIP: ' + STAGES, 'R166', 0),
    ('ZIP: assembly PDF without a page', member('Assembly-per-slot.pdf', without_page), PDF, 'missing or repeated', 0),
    ('ZIP: slot drawings exchanged', swap_titles, PDF, 'crossed out', 0),
    ('ZIP: build sheet asks for readings of step 2.3', member('Build-sheets.pdf', ask_for_nothing), ASKED, "['2.3']", 0),
    ('ZIP: readings after step 1.1 missing in the archived list', member('Meter-readings.csv', lambda f: b''.join(l for l in f['Meter-readings.csv'].splitlines(True) if not l.startswith(b'base,1.1,'))), ASKED, 'BASE stage 1', 0),
    ('ZIP: build sheet page missing', member('Build-sheets.pdf', old_sheets), SHEETS, 'differ between', 0),
    ('data: R51 on the expansion too', sub(DESIGN, '"variant": "BASE"', '"variant": "ALL"', near='"ref": "R51"'), SOURCE, 'R51 variant', 0),
    ('data: wrong R158', sub(PARTS, 'RC0805FR-0795K3L', 'RC0805FR-0795R3L', near='"R158"'), SOURCE, 'R158 mpn', 0),
    ('ZIP: a stage list is missing', no_member, 'every compared file', 'Stages-base.csv', 0),
    ('harness: RUN_OK on the RC2 pad', sub(WIRES, 'GPIO1,L4', 'GPIO14,L4'), TABLE, 'TP10', 0),
    ('harness: DRDY2 on the RC2 pad in the interface data', sub(FACE, '"gpio": 2,', '"gpio": 15,'), TABLE, 'J11.14', 0),
    ('harness: RESET and START exchanged at J11', rows(WIRES, lambda ls: [l.replace('J11.8,', 'J11.#,').replace('J11.9,', 'J11.8,').replace('J11.#,', 'J11.9,') for l in ls]), TABLE, 'J11.8', 0),
    ('harness: test node of another signal', sub(WIRES, 'U5.2,', 'U5.3,'), TABLE, 'J11.8: test node U5.3', 0),
    ('harness: pad counted wrong', sub(WIRES, 'GPIO7,R9', 'GPIO7,R8'), TABLE, 'GPIO7 is not at R8', 0),
    ('harness: a signal left out', rows(WIRES, drop('J11.13')), TABLE, 'J11.13', 0),
    ('harness: 3.3 V wire soldered to the IF_EN pin', sub(SOLDER, '21/13,,10/16', '21/13,,11/16'), JOINS, 'joined by mistake', 0),
    ('harness: resistor wire one pin off', sub(SOLDER, '14/14,,11/14', '14/14,,11/15'), JOINS, 'HOST_ADS_PWDN_N', 0),
    ('harness: bare 5 V wire one hole too long', sub(SOLDER, '21/3,,21/11', '21/3,,21/12'), JOINS, "['5V', 'GND']", 0),
    ('harness: second ground wire left out', rows(SOLDER, drop('13')), JOINS, 'second ground wire', 0),
    ('harness: a wire to the key pin', sub(SOLDER, '20/12,,10/11', '20/12,,11/11'), JOINS, 'open JH1.2', 0),
    ('harness: DH1 the wrong way round', sub(CARRIER, 'DH1,1N5819,10/3,14/3', 'DH1,1N5819,14/3,10/3'), JOINS, 'joined by mistake', 0),
    ('harness: regulator the wrong way round', sub(CARRIER, '19/3 20/3 21/3', '21/3 20/3 19/3'), JOINS, 'joined by mistake', 0),
    ('harness: two parts in one hole', sub(CARRIER, 'CH2,100 nF,23/11', 'CH2,100 nF,21/7'), JOINS, 'two leads in one hole', 0),
    ('harness: a wire with the wrong name', rows(SOLDER, lambda ls: [l.replace('IF_EN,14/17', 'HOST_ADS_START,14/17') for l in ls]), JOINS, 'named HOST_ADS_START', 0),
    ('harness: a measurement left out', rows(TESTS, drop('96')), METER, 'GPIO9', 0),
    ('harness: a measurement at the wrong node', sub(TESTS, 'module socket R7 (GPIO9),board node U5.2', 'module socket R7 (GPIO9),board node U5.3'), METER, 'no such signal', 0),
    ('buying list: one C119 short', sub(SHOP, 'C119,0,0,2,3,5,5', 'C119,0,0,1,4,5,5'), MONEY, "C0805C473K5RACTU: RC3.1 need '1'", 0),
    ('buying list: 47 nF bought for C120', rows(SHOP, drop('C0805C472J5GACTU')), MONEY, 'C0805C472J5GACTU', 0),
    ('buying list: a code left out', rows(SHOP, drop('TPS25921ADR')), MONEY, 'TPS25921ADR', 0),
    ('buying list: clock receiver of another maker', rows(SHOP, lambda ls: [l.replace('Texas Instruments', 'UMW') if l.startswith('SN74LVC1G17DBVR') else l for l in ls]), MONEY, 'SN74LVC1G17DBVR: Manufacturer', 0),
    ('buying list: wrong line total', sub(SHOP, '0.170,0.85', '0.170,0.95', near='C0805C473K5RACTU'), MONEY, 'C0805C473K5RACTU: total', 0),
    ('buying list: old sum on the page', sub('bom/BUYING_DELTA.md', '| **476.82** |', '| **466.82** |'), MONEY, '**Sum**', 0),
    ('buying list: old number of missing codes on the page', sub('bom/BUYING_DELTA.md', 'For 23 board', 'For 20 board'), MONEY, 'nothing for 23', 0),
    ('bench plan: jaws 5 mm deep', sub('BENCH.md', 'at most 3.5 mm of the board', 'at most 5 mm of the board'), JAWS, 'track or via', 0),
    ('bench plan: vise at the title, over C120', sub('BENCH.md', 'at the print `J17 DO NOT FIT`', 'at the print `NEURONIC A0.8 RC3`'), JAWS, 'C120.1', 0),
    ('soldering step: leads of the fuse left long', sub(STEPS, 'Trim the leads of F1, J12 and SW1', 'Trim the leads of J12 and SW1'), CUT, 'F1: step 1.5', 0),
    ('soldering step: nothing said about J11', sub(STEPS, ' Trim the tails to 1.5 mm.', ''), CUT, 'J11: step 6.2', 0),
    ('schematic: old R20 value', sub('kicad/power.kicad_sch', '"Value" "220k"', '"Value" "2.2M"', near='"Reference" "R20"'), SCH, 'R20 value', 1),
    ('schematic: latching U23', sub('kicad/supply.kicad_sch', '"Candidate_MPN" "TPS25921ADR"', '"Candidate_MPN" "TPS25921LDR"', near='"Reference" "U23"'), SCH, 'U23 mpn', 1),
    ('schematic: R166 to VBAT_SW', None, PADS, 'R166', 1),
]


def rename_net(root):
    """Give the schematic label at R166 another net name: every EF_SS label but one stays."""
    p = root / 'kicad/supply.kicad_sch'
    text = p.read_text(encoding='utf-8')
    block = text.index('"Reference" "R166"')
    spots = [m for m in range(len(text)) if text.startswith('"EF_SS"', m)]
    xy = text[text.rindex('(symbol', 0, block):block]
    import re
    x, y = map(float, re.search(r'\(at ([\d.]+) ([\d.]+)', xy).groups())
    def far(m):
        lx, ly = map(float, re.search(r'\(at ([\d.]+) ([\d.]+)', text[m:]).groups())
        return (lx - x) ** 2 + (ly - y) ** 2
    m = min(spots, key=far)
    p.write_text(text[:m] + '"VBAT_SW"' + text[m + 7:], encoding='utf-8', newline='\n')


def one(job):
    name, index, base, net = job
    with tempfile.TemporaryDirectory(prefix='a08-consistency-', ignore_cleanup_errors=True) as tmp:
        root = Path(tmp) / 'hardware-a0.8'
        shutil.copytree(base, root)
        want = words = None
        try:
            if index is not None:
                _, edit, want, words, fresh = FAULTS[index]
                (edit or rename_net)(root)
                if fresh:
                    net = Path(tmp) / 'net.xml'
                    subprocess.run([cc.CLI, 'sch', 'export', 'netlist', '--format', 'kicadxml', '-o', str(net),
                                    str(root / 'kicad/neuronic_a08.kicad_sch')], check=True, capture_output=True)
            titles = cc.TITLES
        except AssertionError as e:
            return name, False, f'the fault could not be made: {e}'
        try:
            results = cc.check(root, net)
        except ValueError as e:
            return name, want == 'crash' and words in str(e), f'stopped with: {e}'
        finally:
            cc.TITLES = dict(cc.TITLES, SLOT1='slot 1 (base, top of stack)', SLOT2='slot 2 (expansion, below)')
        bad = {r['check']: ' ; '.join(r['problems']) for r in results if not r['ok']}
        if index is None:
            return name, not bad, '; '.join(f'{k}: {v}' for k, v in bad.items())
        hit = any(want in k and words in v for k, v in bad.items())
        return name, hit, 'not reported' if not bad else '; '.join(f'{k}: {v}'[:300] for k, v in bad.items())


def main():
    with tempfile.TemporaryDirectory(prefix='a08-consistency-base-', ignore_cleanup_errors=True) as tmp:
        base = Path(tmp) / 'hardware-a0.8'
        for rel in ('kicad', 'bom', 'assembly', 'harness'):
            shutil.copytree(A08 / rel, base / rel)
        for rel in (ZIP, DESIGN, PARTS, FACE, STEPS, HEIGHTS, 'BENCH.md'):
            (base / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(A08 / rel, base / rel)
        net = Path(tmp) / 'net.xml'
        subprocess.run([cc.CLI, 'sch', 'export', 'netlist', '--format', 'kicadxml', '-o', str(net),
                        str(base / 'kicad/neuronic_a08.kicad_sch')], check=True, capture_output=True)
        have = (base / SHOP).exists()      # without the buying list its faults cannot be made
        jobs = [('untouched copy agrees', None, base, net)] + [(f[0], i, base, net) for i, f in enumerate(FAULTS)
                                                               if have or f[2] != MONEY]
        print(f'{len(FAULTS) + 1 - len(jobs)} buying-list faults skipped')
        with cf.ProcessPoolExecutor(WORKERS) as pool:
            done = list(pool.map(one, jobs))
    for name, ok, why in done:
        print(f"{'PASS' if ok else 'FAIL'} {name}" + ('' if ok else f'  <- {why}'))
    n = sum(ok for _, ok, _ in done)
    print(f"consistency-faults {'PASS' if n == len(done) else 'FAIL'}: {n}/{len(done)} (every fault caught by the right comparison)")
    return 0 if n == len(done) else 1


if __name__ == '__main__':
    sys.exit(main())
