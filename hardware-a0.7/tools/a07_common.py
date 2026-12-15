"""Shared helpers for the A0.7 checks: netlist export and parsing, architecture tables, data.

Read-only except export_netlist(), which writes only the path it is given.
"""
import json
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

A07 = Path(__file__).resolve().parents[1]
ROOT = A07.parent
ARCH = ROOT / 'docs/A0_7_STACK_ARCHITECTURE.md'
KICAD_CLI = 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe'
SCH = A07 / 'kicad/neuronic_a07.kicad_sch'
SLOTS = ('SLOT1', 'SLOT2', 'SLOT3')


def design():
    return json.loads((A07 / 'design-a07.json').read_text(encoding='utf-8'))


def catalog():
    return json.loads((A07 / 'parts-a07.json').read_text(encoding='utf-8'))


def fitted(variant, slot):
    """True if a part with this Variant is fitted on the board in `slot` (SLOT1 is the base)."""
    if variant == 'ALL':
        return True
    if variant == 'BASE':
        return slot == 'SLOT1'
    if variant == 'DNP':
        return False
    if isinstance(variant, list) and variant and all(v in SLOTS for v in variant):
        return slot in variant
    raise ValueError(f'unknown variant {variant!r}')


def assembly_links():
    """Fitted slot identity and ready-return links, in reading order."""
    refs = ('R80', 'R81', 'R82', 'R83', 'R84', 'R106', 'R107')
    by_ref = {part['ref']: part for part in design()['parts']}
    return {slot: tuple(ref for ref in refs if fitted(by_ref[ref]['variant'], slot))
            for slot in SLOTS}


def export_netlist(dest=None):
    """Export the schematic netlist (KiCad XML) with kicad-cli; returns the path."""
    if dest is None:
        dest = Path(tempfile.mkdtemp(prefix='a07net-')) / 'net.xml'
    subprocess.run([KICAD_CLI, 'sch', 'export', 'netlist', '--format', 'kicadxml', '-o', str(dest), str(SCH)],
                   check=True, capture_output=True)
    return Path(dest)


def load_netlist(path):
    t = ET.parse(path)
    pin = {}
    members = defaultdict(set)
    for net in t.findall('nets/net'):
        for node in net.findall('node'):
            pin[node.get('ref'), node.get('pin')] = net.get('name')
            members[net.get('name')].add((node.get('ref'), node.get('pin')))
    comps = {}
    for c in t.findall('components/comp'):
        fields = {f.get('name'): (f.text or '') for f in c.findall('fields/field')}
        props = {p.get('name'): p.get('value') for p in c.findall('property')}
        comps[c.get('ref')] = dict(value=c.findtext('value'), footprint=c.findtext('footprint'),
                                   mpn=fields.get('Candidate_MPN', ''), variant=fields.get('Variant', ''),
                                   dnp='dnp' in props, exclude_bom='exclude_from_bom' in props)
    return pin, members, comps


def strip_net(name):
    """KiCad prefixes global-label nets with nothing and local ones with a path; normalise."""
    return name.split('/')[-1] if name else name


def md_section(heading, text=None):
    text = text if text is not None else ARCH.read_text(encoding='utf-8')
    start = text.index(heading)
    level = len(heading) - len(heading.lstrip('#'))
    out = []
    for line in text[start:].splitlines()[1:]:
        m = re.match(r'^(#+) ', line)
        if m and len(m.group(1)) <= level:
            break
        out.append(line)
    return out


def md_tables(lines):
    """Yield tables (lists of cell lists) from Markdown lines."""
    table = []
    for line in lines + ['']:
        if line.startswith('|'):
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            if not all(re.fullmatch(r':?-+:?', c) for c in cells):
                table.append(cells)
        elif table:
            yield table
            table = []


def stack_pin_maps():
    """Architecture 3.2: {'J18': {pin: net}, 'J19': {pin: net}} from the two pin-map tables."""
    lines = md_section('### 3.2 Pin maps')
    maps, which = {}, None
    for i, line in enumerate(lines):
        if line.startswith('**J18'):
            which = 'J18'
        elif line.startswith('**J19'):
            which = 'J19'
        elif which and line.startswith('| Column'):
            rows = {}
            for row in lines[i + 2:]:
                if not row.startswith('|'):
                    break
                cells = [c.strip() for c in row.strip().strip('|').split('|')]
                for cell in cells[1:]:
                    m = re.fullmatch(r'(\d+) (\S+)', cell)
                    if not m:
                        raise ValueError(f'unparsed pin-map cell {cell!r}')
                    rows[m.group(1)] = m.group(2)
            maps[which] = rows
            which = None
    return maps


def j11_table():
    """Architecture 4.6: {pin: net or None}."""
    lines = md_section('### 4.6 J11')
    table = next(md_tables(lines))
    out = {}
    for cells in table[1:]:
        pin, net = cells[0], cells[1].replace('*', '')
        name = re.match(r'([A-Z][A-Z0-9_]+)', net)
        out[pin] = name.group(1) if name and not net.startswith('key') else None
    return out


def slot_table():
    """Architecture 2.2: {'SLOT1': {'cs': 'R80', 'gpio4': 0, 'gpio3': 1}, ...}."""
    table = next(md_tables(md_section('### 2.2 Slots')))
    out = {}
    for cells in table[1:]:
        if not cells[0].isdigit():
            continue
        cs = re.search(r'\((R8\d) fitted\)', cells[2]).group(1)
        g4, g3 = (int(b) for b in cells[3].split())
        out[f'SLOT{cells[0]}'] = dict(cs=cs, gpio4=g4, gpio3=g3)
    return out


def designator_table():
    """Architecture 10: {ref: 'all' | 'base' | 'DNP' | 'one per board' | 'per slot table' | '—'}."""
    table = next(md_tables(md_section('## 10. Designators')))
    out = {}
    for cells in table[1:]:
        refs, fit = cells[0], cells[2]
        fit_l = fit.lower()
        kind = ('DNP' if fit_l.startswith('dnp') else 'all' if fit_l.startswith('all') else
                'base' if fit_l.startswith('base') else fit_l)
        for part in re.split(r',\s*', refs):
            m = re.fullmatch(r'([A-Z]+)(\d+)[–-]\1?(\d+)', part)
            if m:
                for k in range(int(m.group(2)), int(m.group(3)) + 1):
                    out[f'{m.group(1)}{k}'] = kind
            elif re.fullmatch(r'[A-Z]+\d+', part):
                out[part] = kind
    return out
