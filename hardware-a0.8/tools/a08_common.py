"""Shared helpers for the A0.8 checks: netlist export and parsing, architecture tables, data.

Read-only except export_netlist(), which writes only the path it is given.
"""
import json
import os
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

A08 = Path(__file__).resolve().parents[1]
ROOT = A08.parent
KICAD_CLI = os.environ.get('KICAD_CLI', 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe' if os.name == 'nt' else 'kicad-cli')
SCH = A08 / 'kicad/neuronic_a08.kicad_sch'
SLOTS = ('SLOT1', 'SLOT2', 'SOLO')


def design():
    return json.loads((A08 / 'design-a08.json').read_text(encoding='utf-8'))


def catalog():
    return json.loads((A08 / 'parts-a08.json').read_text(encoding='utf-8'))


def fitted(variant, slot):
    """True if a part with this Variant is fitted on the board in `slot` (SLOT1 is the base)."""
    if variant == 'ALL':
        return True
    if variant == 'BASE':
        return slot in ('SLOT1', 'SOLO')
    if variant == 'DNP':
        return False
    if isinstance(variant, list) and variant and all(v in SLOTS for v in variant):
        return slot in variant
    raise ValueError(f'unknown variant {variant!r}')


def mpn_for(group, slot):
    """MPN fitted in `slot`. J18 and J19 use long tails on the base and short tails on the expansion."""
    return group.get('mpn_by_slot', {}).get(slot, group['mpn'])


def slots_by_mpn(group):
    """{mpn: [slots]} in slot order: one entry, or one per MPN when base and expansion differ."""
    out = {}
    for slot in SLOTS:
        out.setdefault(mpn_for(group, slot), []).append(slot)
    return out


def assembly_links():
    """Fitted slot identity and ready-return links, in reading order."""
    refs = ('R80', 'R81', 'R82', 'R83', 'R84', 'R106', 'R107', 'R114')
    by_ref = {part['ref']: part for part in design()['parts']}
    return {slot: tuple(ref for ref in refs if fitted(by_ref[ref]['variant'], slot))
            for slot in SLOTS}


def export_netlist(dest=None):
    """Export the schematic netlist (KiCad XML) with kicad-cli; returns the path."""
    if dest is None:
        dest = Path(tempfile.mkdtemp(prefix='a08net-')) / 'net.xml'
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
                                   mpn_slot2=fields.get('Candidate_MPN_SLOT2', ''),
                                   dnp='dnp' in props, exclude_bom='exclude_from_bom' in props)
    return pin, members, comps


def strip_net(name):
    """KiCad prefixes global-label nets with nothing and local ones with a path; normalise."""
    return name.split('/')[-1] if name else name


def interface():
    return json.loads((A08 / 'interface-a08.json').read_text(encoding='utf-8'))


def stack_pin_maps():
    return {ref.upper(): {str(x['pin']): x['net'] for x in interface()[ref]}
            for ref in ('j18', 'j19')}


def j11_table():
    return {str(x['pin']): x['net'] for x in interface()['j11']}
