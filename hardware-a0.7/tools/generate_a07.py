#!/usr/bin/env python3
"""Generate the Neuronic A0.7 schematic and project from data (prompt M2 step 1, "Generator").

A0.7: one TI ADS1299-6 per board; identical boards stack through Samtec ESQ sockets J18/J19.
Not a manufacturing release.

Derived from hardware-a0.6/tools/generate_a06.py (MIT, this project), which stays untouched.
Differences: the design is read from hardware-a0.7/design-a07.json (topology, schematic
placement, assembly variants) and parts-a07.json (values, footprints, MPNs) instead of being
coded here; every symbol carries a Variant field; outputs go to hardware-a0.7/ only and the
design JSON is never written. Change the data, then regenerate; never hand-edit sheets.

Usage (any Python 3.10+ for the schematic; KiCad 10 bundled Python for --board):
  python hardware-a0.7/tools/generate_a07.py [--overwrite]          schematic, libraries, footprints
  "C:/Program Files/KiCad/10.0/bin/python.exe" hardware-a0.7/tools/generate_a07.py --board [--overwrite]
Existing generated files require --overwrite. A board with tracks, vias or zones is never replaced.
"""
import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

A07 = Path(__file__).resolve().parents[1]
ROOT = A07.parent
OUT = A07 / 'kicad'
DATA = Path(os.environ.get('KICAD_DATA', 'C:/Program Files/KiCad/10.0/share/kicad'))
KICAD_CLI = os.environ.get('KICAD_CLI', 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe')
NS = uuid.UUID('3b8f6d2e-7a41-4c09-b5e3-a07c51d0e7a9')      # new namespace for A0.7
REVISION = 'A0.7'
PROJECT = 'neuronic_a07'
DATE = '2026-12-12'
sys.path.insert(0, str(A07 / 'tools'))
from make_footprints_a07 import widen_silk  # noqa: E402


def uid(key): return str(uuid.uuid5(NS, key))
def q(s): return json.dumps(str(s))
def n(x): return f'{x:.4f}'.rstrip('0').rstrip('.') if x else '0'
def grid(x): return round(round(x / 1.27) * 1.27, 4)


def block(text, start):
    level = 0
    quoted = escaped = False
    for i in range(start, len(text)):
        c = text[i]
        if quoted:
            if escaped: escaped = False
            elif c == '\\': escaped = True
            elif c == '"': quoted = False
        elif c == '"': quoted = True
        elif c == '(': level += 1
        elif c == ')':
            level -= 1
            if not level: return text[start:i + 1]
    raise ValueError('Unclosed s-expression')


def lib_symbol(lib, name):
    text = (DATA / f'symbols/{lib}.kicad_sym').read_text(encoding='utf-8')
    token = f'(symbol "{name}"'
    start = text.find(token)
    if start < 0: raise ValueError(f'Missing {lib}:{name}')
    s = block(text, start)
    if '(extends ' in s: raise ValueError('Use the base library symbol explicitly')
    return s.replace(token, f'(symbol "{lib}:{name}"', 1)


LIB = {}
PARTS = []
SHEETS = {}
DESIGN = json.loads((A07 / 'design-a07.json').read_text(encoding='utf-8'))
CATALOG = json.loads((A07 / 'parts-a07.json').read_text(encoding='utf-8'))
BY_REF = {ref: g for g in CATALOG['groups'] for ref in g['references']}


def custom_symbol(name, pins, halfwidth=15.24, halfheight=12.7, desc='', ref='U'):
    p = [f'(symbol "Neuronic:{name}" (pin_names (offset 1.016)) (in_bom yes) (on_board yes)',
         f'(property "Reference" "{ref}" (at 0 0 0) (effects (font (size 1.27 1.27))))',
         f'(property "Value" {q(name)} (at 0 0 0) (effects (font (size 1.27 1.27))))',
         f'(property "ki_description" {q(desc)} (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
         f'(symbol "{name}_0_1" (rectangle (start {-halfwidth} {halfheight}) (end {halfwidth} {-halfheight}) (stroke (width 0.254) (type default)) (fill (type background))))',
         f'(symbol "{name}_1_1"']
    for num, pname, typ, x, y, angle in pins:
        p.append(f'(pin {typ} line (at {n(x)} {n(y)} {angle}) (length 2.54) (name {q(pname)} (effects (font (size 1.016 1.016)))) (number {q(num)} (effects (font (size 1.016 1.016)))))')
    p += ['))']
    return '\n'.join(p)


# TI SBAS499C p.5 pinout (shared by ADS1299, -6 and -4); pins 1-4 are IN8N, IN8P, IN7N, IN7P,
# which exist only on the eight-channel device (p.6 Pin Functions). Equal to A0.6 and Appendix A.
PIN_NAMES = {
    **{str(16 - 2 * i): f'IN{i + 1}P' for i in range(8)},
    **{str(15 - 2 * i): f'IN{i + 1}N' for i in range(8)},
    '17': 'SRB1', '18': 'SRB2', '19': 'AVDD', '20': 'AVSS', '21': 'AVDD', '22': 'AVDD',
    '23': 'AVSS', '24': 'VREFP', '25': 'VREFN', '26': 'VCAP4', '27': 'NC', '28': 'VCAP1',
    '29': 'NC', '30': 'VCAP2', '31': 'RESV1', '32': 'AVSS', '33': 'DGND', '34': 'DIN',
    '35': '~{PWDN}', '36': '~{RESET}', '37': 'CLK', '38': 'START', '39': '~{CS}', '40': 'SCLK',
    '41': 'DAISY_IN', '42': 'GPIO1', '43': 'DOUT', '44': 'GPIO2', '45': 'GPIO3', '46': 'GPIO4',
    '47': '~{DRDY}', '48': 'DVDD', '49': 'DGND', '50': 'DVDD', '51': 'DGND', '52': 'CLKSEL',
    '53': 'AVSS1', '54': 'AVDD1', '55': 'VCAP3', '56': 'AVDD', '57': 'AVSS', '58': 'AVSS',
    '59': 'AVDD', '60': 'BIASREF', '61': 'BIASINV', '62': 'BIASIN', '63': 'BIASOUT', '64': 'RESERVED'}

FP_FILTERS = {
    'Connector_Generic:Conn_01x01': 'P1_36619_Touchproof_RA',
    'Connector_Generic:Conn_01x02': 'JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical',
    'Connector_Generic:Conn_02x07_Odd_Even': 'PinHeader_2x07_P2.54mm_Vertical_KeyShroud',
    'Connector_Generic:Conn_02x12_Odd_Even': 'Samtec_ESQ-112-13-G-D_2x12_P2.54mm',
    'Connector_Generic:Conn_02x06_Odd_Even': 'Samtec_ESQ-106-13-G-D_2x06_P2.54mm',
    'Device:Polyfuse': 'Fuse_1812_4532Metric',
    'Connector:TestPoint': 'TestPoint_Pad_D1.5mm',
}

# Pin contracts of the custom symbols; the M2 pad-map check compares these with the datasheets.
TPS3702_PINS = [('1', 'UV', 'open_collector', -10.16, 2.54, 0), ('2', 'GND', 'power_in', 0, -10.16, 90),
                ('3', 'SENSE', 'input', -10.16, -2.54, 0), ('4', 'SET', 'input', 10.16, -2.54, 180),
                ('5', 'VDD', 'power_in', 0, 10.16, 270), ('6', 'OV', 'open_collector', 10.16, 2.54, 180)]
TPS3808_PINS = [('1', '~{RESET}', 'open_collector', 10.16, 2.54, 180), ('2', 'GND', 'power_in', 0, -10.16, 90),
                ('3', '~{MR}', 'input', -10.16, 2.54, 0), ('4', 'CT', 'passive', -10.16, -2.54, 0),
                ('5', 'SENSE', 'input', -10.16, 0, 0), ('6', 'VDD', 'power_in', 0, 10.16, 270)]
OPA376_PINS = [('1', 'OUT', 'output', 10.16, 0, 180), ('2', 'V-', 'power_in', 0, -10.16, 90),
               ('3', '+IN', 'input', -10.16, 2.54, 0), ('4', '-IN', 'input', -10.16, -2.54, 0),
               ('5', 'V+', 'power_in', 0, 10.16, 270)]


def guard_symbols():
    def layout(side, pins):
        x, angle = (-12.7, 0) if side == 'left' else (12.7, 180)
        middle = (len(pins) - 1) / 2
        return [(str(number), name, kind, x, (middle - i) * 5.08, angle)
                for i, (number, name, kind) in enumerate(pins)]

    # Pin numbers are the physical DBV/DBZ pins, not the schematic order.
    small = {
        'TLV9021_DBV': ([(3, 'IN+', 'input'), (4, 'IN-', 'input'), (2, 'V-', 'power_in')],
                        [(5, 'V+', 'power_in'), (1, 'OUT', 'open_collector')]),
        'LVC1G125_DBV': ([(1, '~{OE}', 'input'), (2, 'A', 'input'), (3, 'GND', 'power_in')],
                          [(5, 'VCC', 'power_in'), (4, 'Y', 'tri_state')]),
        'LVC1G04_DBV': ([(1, 'NC', 'no_connect'), (2, 'A', 'input'), (3, 'GND', 'power_in')],
                         [(5, 'VCC', 'power_in'), (4, 'Y', 'output')]),
        'LVC1G11_DBV': ([(1, 'A', 'input'), (3, 'B', 'input'), (6, 'C', 'input'), (2, 'GND', 'power_in')],
                         [(5, 'VCC', 'power_in'), (4, 'Y', 'output')]),
        'LVC1G08_DBV': ([(1, 'A', 'input'), (2, 'B', 'input'), (3, 'GND', 'power_in')],
                         [(5, 'VCC', 'power_in'), (4, 'Y', 'output')]),
        'TLV803E_DBZ': ([(3, 'VDD', 'power_in'), (2, 'GND', 'power_in')],
                          [(1, '~{RESET}', 'open_collector')]),
        'REF3312_DBZ': ([(1, 'IN', 'power_in'), (3, 'GND', 'power_in')],
                          [(2, 'OUT', 'power_out')]),
        'AO3400A': ([(1, 'G', 'input')], [(3, 'D', 'passive'), (2, 'S', 'passive')]),
    }
    for name, (left, right) in small.items():
        LIB[f'Neuronic:{name}'] = custom_symbol(
            name, layout('left', left) + layout('right', right), 10.16, 10.16,
            ref='Q' if name == 'AO3400A' else 'U')

    left = [(1, '~{OE1}', 'input')] + [(i + 1, f'A{i}', 'input') for i in range(1, 9)]
    right = [(20, 'VCC', 'power_in')] + [(19 - i, f'Y{i}', 'tri_state') for i in range(1, 9)]
    pins = layout('left', left) + layout('right', right)
    pins += [('10', 'GND', 'power_in', 0, -27.94, 90), ('19', '~{OE2}', 'input', 0, 27.94, 270)]
    LIB['Neuronic:LVC541_PW'] = custom_symbol('LVC541_PW', pins, 10.16, 25.4)

    pin_names = ('IN1', 'D1', 'S1', 'VSS', 'GND', 'S4', 'D4', 'IN4',
                 'IN3', 'D3', 'S3', 'NC', 'VDD', 'S2', 'D2', 'IN2')
    kinds = {'I': 'input', 'D': 'passive', 'S': 'passive', 'V': 'power_in',
             'G': 'power_in', 'N': 'no_connect'}
    pins = [(number, name, kinds[name[0]]) for number, name in enumerate(pin_names, 1)]
    LIB['Neuronic:ADG4612_RU'] = custom_symbol(
        'ADG4612_RU', layout('left', pins[:8]) + layout('right', pins[8:][::-1]), 10.16, 20.32)


def initialize():
    OUT.mkdir(parents=True, exist_ok=True)
    for lib, name in [('Device', 'R'), ('Device', 'C'), ('Device', 'C_Polarized'), ('Device', 'D_Schottky'),
                      ('Connector_Generic', 'Conn_01x01'), ('Connector_Generic', 'Conn_01x02'),
                      ('Connector_Generic', 'Conn_02x07_Odd_Even'), ('Connector_Generic', 'Conn_02x12_Odd_Even'),
                      ('Connector_Generic', 'Conn_02x06_Odd_Even'),
                      ('Connector_Generic', 'Conn_02x02_Odd_Even'),
                      ('Connector', 'TestPoint'), ('Device', 'Polyfuse'), ('Switch', 'SW_SPST'),
                      ('power', 'PWR_FLAG')]:
        LIB[f'{lib}:{name}'] = lib_symbol(lib, name)
    guard_symbols()
    for key, footprint in FP_FILTERS.items():
        LIB[key] = LIB[key].replace('(property "ki_fp_filters" "', f'(property "ki_fp_filters" "Neuronic:{footprint} ')
    pins = []
    for i in range(1, 65):
        side = i <= 32
        y = 39.37 - ((i - 1) if side else (64 - i)) * 2.54
        name = PIN_NAMES[str(i)]
        typ = 'input'
        if name.startswith(('AVDD', 'AVSS', 'DVDD', 'DGND')): typ = 'power_in'
        elif name in ['DOUT', '~{DRDY}', 'BIASOUT'] or name.startswith('VCAP'): typ = 'output'
        elif name.startswith('GPIO') or name in ['SRB1', 'SRB2', 'VREFP', 'BIASINV', 'CLK']: typ = 'bidirectional'
        elif name in ['NC', 'RESERVED']: typ = 'no_connect'
        pins.append((str(i), name, typ, -22.86 if side else 22.86, y, 0 if side else 180))
    LIB['Neuronic:ADS1299-6PAG'] = custom_symbol('ADS1299-6PAG', pins, 20.32, 43.18,
        'TI ADS1299-6 six-channel PAG64; pin numbers from SBAS499C p.5; pins 1-4 (IN7/IN8) are ADS1299 only, tie to AVDD (p.6 note 2)')
    LIB['Neuronic:TPS7A24_FIXED'] = custom_symbol('TPS7A24_FIXED', [('1', 'IN', 'power_in', -12.7, 5.08, 0), ('2', 'GND', 'power_in', 0, -10.16, 90), ('3', 'EN', 'input', -12.7, -2.54, 0), ('4', 'NC_GND', 'passive', 5.08, -10.16, 90), ('5', 'OUT', 'power_out', 12.7, 5.08, 180)], 10.16, 7.62, 'TI TPS7A24 DBV fixed pin contract, SBVS386E table 5-1')
    LIB['Neuronic:TXU0304_PW'] = custom_symbol('TXU0304_PW', [
        ('1', 'VCCA', 'power_in', -15.24, 15.24, 0), ('2', 'A1', 'input', -15.24, 10.16, 0),
        ('3', 'A2', 'input', -15.24, 5.08, 0), ('4', 'A3', 'input', -15.24, 0, 0),
        ('5', 'A4Y', 'tri_state', -15.24, -5.08, 0), ('6', 'NC', 'no_connect', -7.62, -20.32, 90),
        ('7', 'GND', 'power_in', 0, -20.32, 90), ('8', 'OE', 'input', -15.24, -15.24, 0),
        ('9', 'NC', 'no_connect', 7.62, -20.32, 90), ('10', 'B4', 'input', 15.24, -5.08, 180),
        ('11', 'B3Y', 'tri_state', 15.24, 0, 180), ('12', 'B2Y', 'tri_state', 15.24, 5.08, 180),
        ('13', 'B1Y', 'tri_state', 15.24, 10.16, 180), ('14', 'VCCB', 'power_in', 15.24, 15.24, 180)],
        12.7, 17.78, 'TI TXU0304 PW14, SCES935A Table 6-1; A host, B AFE; not galvanic isolation')
    LIB['Neuronic:BAV199'] = custom_symbol('BAV199', [
        ('1', 'A1', 'passive', -7.62, 2.54, 0), ('2', 'K2', 'passive', 7.62, 2.54, 180),
        ('3', 'K1_A2', 'passive', 0, -7.62, 90)], 5.08, 5.08,
        'Series low leakage diodes: pin1 anode to GND, pin2 cathode to AVDD, pin3 input', ref='D')
    LIB['Neuronic:SN74LVC1G17_DBV'] = custom_symbol('SN74LVC1G17_DBV', [
        ('1', 'NC', 'no_connect', -10.16, 2.54, 0), ('2', 'A', 'input', -10.16, -2.54, 0),
        ('3', 'GND', 'power_in', 0, -7.62, 90), ('4', 'Y', 'output', 10.16, -2.54, 180),
        ('5', 'VCC', 'power_in', 0, 7.62, 270)], 7.62, 5.08,
        'TI SN74LVC1G17 DBV, SCES351Y pin configuration: 1 NC, 2 A, 3 GND, 4 Y, 5 VCC')
    LIB['Neuronic:SIT8008_OE'] = custom_symbol('SIT8008_OE', [
        ('1', 'OE', 'input', -10.16, -2.54, 0), ('2', 'GND', 'power_in', 0, -7.62, 90),
        ('3', 'OUT', 'output', 10.16, -2.54, 180), ('4', 'VDD', 'power_in', 0, 7.62, 270)], 7.62, 5.08,
        'SiTime SiT8008 rev 1.11 p.2: 1 OE (low = output high impedance), 2 GND, 3 OUT, 4 VDD', ref='Y')
    LIB['Neuronic:BAT54_SOT23'] = custom_symbol('BAT54_SOT23', [
        ('1', 'A', 'passive', -7.62, 0, 0), ('2', 'NC', 'no_connect', 0, -7.62, 90),
        ('3', 'K', 'passive', 7.62, 0, 180)], 5.08, 5.08,
        'Nexperia BAT54 single Schottky, SOT-23: 1 anode, 2 not connected, 3 cathode', ref='D')
    LIB['Neuronic:TPS3702_DDC'] = custom_symbol('TPS3702_DDC', TPS3702_PINS, 7.62, 7.62,
        'TI TPS3702 window supervisor, DDC: 1 UV, 2 GND, 3 SENSE, 4 SET, 5 VDD, 6 OV (SBVS251A pin functions)')
    LIB['Neuronic:TPS3808_DBV'] = custom_symbol('TPS3808_DBV', TPS3808_PINS, 7.62, 7.62,
        'TI TPS3808 supervisor, DBV: 1 RESET, 2 GND, 3 MR, 4 CT, 5 SENSE, 6 VDD (SBVS050N section 5)')
    LIB['Neuronic:OPA376_DBV'] = custom_symbol('OPA376_DBV', OPA376_PINS, 7.62, 7.62,
        'TI OPA376 DBV: 1 OUT, 2 V-, 3 +IN, 4 -IN, 5 V+ (SBOS406G p.3); OPA388 DBV alternate has the same pinout')


def symbol_pins(s):
    out = []
    for m in re.finditer(r'\(pin\s+(?:input|output|bidirectional|tri_state|passive|free|unspecified|power_in|power_out|open_collector|open_emitter|no_connect)\s+', s):
        b = block(s, m.start())
        num = re.search(r'\(number "([^"]+)"', b).group(1)
        a = re.search(r'\(at ([\-\d.]+) ([\-\d.]+) ([\d.]+)\)', b)
        out.append((num, float(a[1]), float(a[2]), float(a[3])))
    return out


def instance_path(sheet):
    return f'/{uid(PROJECT)}' + ('' if sheet == PROJECT else f'/{uid("sheet-" + sheet)}')


SMALL_ICS = {'Neuronic:TPS3702_DDC', 'Neuronic:TPS3808_DBV', 'Neuronic:OPA376_DBV', 'Neuronic:SIT8008_OE',
             'Neuronic:SN74LVC1G17_DBV', 'Neuronic:BAT54_SOT23', 'Neuronic:TPS7A24_FIXED'}


def variant_text(v):
    return v if isinstance(v, str) else ','.join(v)


class Sheet:
    def __init__(self, name, title, page):
        self.name = name; self.title = title; self.page = page; self.id = uid(name); self.items = []; self.used = set(); self.serial = 0
        SHEETS[name] = self

    def ident(self):
        self.serial += 1; return uid(f'{self.name}-{self.serial}')

    def text(self, t, x, y, size=1.27):
        self.items.append(f'(text {q(t)} (at {n(x)} {n(y)} 0) (effects (font (size {size} {size})) (justify left)) (uuid {self.ident()}))')

    def wire(self, a, b):
        a = tuple(map(grid, a)); b = tuple(map(grid, b))
        if a == b: return
        self.items.append(f'(wire (pts (xy {n(a[0])} {n(a[1])}) (xy {n(b[0])} {n(b[1])})) (stroke (width 0) (type default)) (uuid {self.ident()}))')

    def label(self, t, x, y, angle=0):
        x, y = grid(x), grid(y)
        self.items.append(f'(global_label {q(t)} (shape bidirectional) (at {n(x)} {n(y)} {angle}) (effects (font (size 1.016 1.016)) (justify {"left" if angle in [0, 90] else "right"})) (uuid {self.ident()}) (property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {n(x)} {n(y)} {angle}) (effects (font (size 1.016 1.016)) hide)))')

    def part(self, ref, lib, x, y, nets, angle=0, variant='ALL', power_symbol=False):
        x, y = grid(x), grid(y)
        self.used.add(lib)
        symid = uid(ref)
        if power_symbol:
            value, fp, mpn, note, dnp, in_bom = 'PWR_FLAG', '', '', '', False, False
        else:
            g = BY_REF.get(ref)
            if g is None: raise ValueError(f'No catalog entry for {ref}')
            value, fp, mpn = g['value'], g['footprint'], g['mpn']
            note = g.get('review', '')
            dnp = variant == 'DNP'
            if bool(g.get('dnp')) != dnp:
                raise ValueError(f'{ref}: catalog dnp={g.get("dnp")} but design variant {variant}')
            in_bom = not g.get('no_part')
        rx, ry, vx, vy = x + 2.54, y - 5.08, x + 2.54, y - 2.54
        justify = ' (justify left)'
        if lib in ('Device:R', 'Device:C', 'Device:C_Polarized', 'Device:Polyfuse') and angle == 0:
            rx, ry, vx, vy = x + 2.54, y - 2.54, x + 2.54, y
        if angle == 90:
            rx, ry, vx, vy = x, y - 5.08, x, y - 2.54
            justify = ''
        if lib in ('Neuronic:BAV199', 'Connector_Generic:Conn_02x07_Odd_Even', 'Connector_Generic:Conn_02x12_Odd_Even',
                   'Connector_Generic:Conn_02x06_Odd_Even'):
            rx, ry, vx, vy = x, y - (20.32 if '02x12' in lib else 12.7), x, y - (17.78 if '02x12' in lib else 10.16)
            justify = ''
        if lib == 'Neuronic:ADS1299-6PAG': justify = ''
        if lib in SMALL_ICS and angle == 0:
            # Small ICs: reference above the body and value below it, beside the vertical pins.
            m = re.search(r'\(rectangle \(start [\-\d.]+ ([\-\d.]+)\)', LIB[lib])
            hh = abs(float(m.group(1)))
            rx, ry, vx, vy = x + 2.54, y - hh - 1.27, x + 2.54, y + hh + 2.54
        field_angle = angle % 180
        var = variant_text(variant) if not power_symbol else ''
        self.items.append(
            f'(symbol (lib_id {q(lib)}) (at {n(x)} {n(y)} {angle}) (unit 1) (in_bom {"yes" if in_bom else "no"}) (on_board yes) (dnp {"yes" if dnp else "no"}) (uuid {symid})\n'
            f'(property "Reference" {q(ref)} (at {n(rx)} {n(ry)} {field_angle}) (effects (font (size 1.016 1.016)){justify}))\n'
            f'(property "Value" {q(value)} (at {n(vx)} {n(vy)} {field_angle}) (effects (font (size 1.016 1.016)){justify}))\n'
            f'(property "Footprint" {q(fp)} (at {n(x)} {n(y)} 0) (effects (font (size 1.016 1.016)) hide))\n'
            f'(property "Candidate_MPN" {q(mpn)} (at {n(x)} {n(y)} 0) (effects (font (size 1.016 1.016)) hide))\n'
            + (f'(property "Variant" {q(var)} (at {n(x)} {n(y)} 0) (effects (font (size 1.016 1.016)) hide))\n' if not power_symbol else '')
            + f'(instances (project {q(PROJECT)} (path "{instance_path(self.name)}" (reference {q(ref)}) (unit 1)))))')
        theta = math.radians(angle)
        for num, px, py, pa in symbol_pins(LIB[lib]):
            wx = x + px * math.cos(theta) - py * math.sin(theta)
            wy = y - px * math.sin(theta) - py * math.cos(theta)
            if num not in nets:
                raise ValueError(f'{ref}: symbol pin {num} missing from the data')
            net = nets.get(num)
            if net is None:
                self.items.append(f'(no_connect (at {n(wx)} {n(wy)}) (uuid {self.ident()}))')
                continue
            outward = math.radians(pa + angle)
            end = (round(wx - 5.08 * math.cos(outward), 4), round(wy + 5.08 * math.sin(outward), 4))
            self.wire((wx, wy), end)
            if abs(math.cos(outward)) < 0.5:
                right = math.sin(outward) > 0
                bent = (round(end[0] + (5.08 if right else -5.08), 4), end[1])
                self.wire(end, bent)
                self.label(net, *bent, 0 if right else 180)
            else:
                self.label(net, *end, 180 if math.cos(outward) > 0 else 0)
        extra = set(nets) - {num for num, *_ in symbol_pins(LIB[lib])}
        if extra:
            raise ValueError(f'{ref}: data pins {sorted(extra)} not on symbol {lib}')
        if not power_symbol:
            PARTS.append(dict(ref=ref, lib=lib, value=value, nets=nets, fp=fp, mpn=mpn, note=note, dnp=dnp,
                              in_bom=in_bom, sheet=self.name, uuid=symid, variant=variant))

    def save(self, root=False):
        lib = '\n'.join(LIB[k] for k in sorted(self.used))
        txt = (f'(kicad_sch (version 20250114) (generator eeschema) (uuid {self.id}) (paper "A3")\n'
               f'(title_block (title {q(self.title)}) (date "{DATE}") (rev "{REVISION}") (company "Neuronic") '
               f'(comment 1 "BENCH DEVELOPMENT ONLY - NOT FOR BODY CONNECTION") (comment 2 "Generated by hardware-a0.7/tools/generate_a07.py from design-a07.json"))\n'
               f'(lib_symbols\n{lib}\n)\n' + '\n'.join(self.items))
        if root: txt += '\n(sheet_instances (path "/" (page "1")))'
        txt += '\n)\n'
        (OUT / f'{self.name}.kicad_sch').write_text(txt, encoding='utf-8', newline='\n')


def build_from_data():
    sheets = DESIGN['sheets']
    if sheets[0]['name'] != PROJECT:
        raise ValueError('first sheet must be the root sheet')
    for s in sheets:
        Sheet(s['name'], s['title'], s['page'])
    root = SHEETS[PROJECT]
    for k, s in enumerate(sheets[1:]):
        name = s['name']
        x = 20 + (k % 3) * 125; y = 26 + (k // 3) * 16
        root.items.append(f'(sheet (at {x} {y}) (size 110 10) (fields_autoplaced) (stroke (width 0.1524) (type default)) (fill (color 0 0 0 0)) (uuid {uid("sheet-" + name)}) (property "Sheetname" {q(s["title"])} (at {x} {y - 1.37} 0) (effects (font (size 1.27 1.27)) (justify left bottom))) (property "Sheetfile" "{name}.kicad_sch" (at {x} {y + 10.63} 0) (effects (font (size 1.27 1.27)) (justify left top))) (instances (project {q(PROJECT)} (path "/{root.id}" (page "{s["page"]}")))))')
    for t in DESIGN['texts']:
        SHEETS[t['sheet']].text(t['text'], t['xy'][0], t['xy'][1], t.get('size', 1.27))
    for i, f in enumerate(DESIGN['flags']):
        SHEETS[f['sheet']].part(f'#FLG{i + 1:02d}', 'power:PWR_FLAG', f['xy'][0], f['xy'][1], {'1': f['net']},
                                power_symbol=True)
    for p in DESIGN['parts']:
        x, y, rot = p['sch']
        SHEETS[p['sheet']].part(p['ref'], p['lib'], x, y, p['nets'], angle=rot, variant=p['variant'])
    missing = set(BY_REF) - {p['ref'] for p in PARTS}
    if missing:
        raise ValueError(f'catalog references not in the design: {sorted(missing)}')
    for s in SHEETS.values():
        s.save(s is root)


def bundle_libraries(licenses=True):
    used = sorted({p['fp'].split(':')[1] for p in PARTS} | {'MountingHole_3.2mm_M3'})
    pretty = OUT / 'Neuronic.pretty'; pretty.mkdir(exist_ok=True)
    origins = {}
    for path in DATA.glob('footprints/*.pretty/*.kicad_mod'):
        if path.stem in used: origins[path.stem] = path
    for path in (ROOT / 'hardware/kicad/Neuronic.pretty').glob('*.kicad_mod'):   # A0.5, read only
        if path.stem in used: origins[path.stem] = path
    for path in (ROOT / 'hardware-a0.6/footprints').glob('*.kicad_mod'):        # A0.6, read only
        if path.stem in used: origins[path.stem] = path
    for path in (A07 / 'footprints').glob('*.kicad_mod'):
        if path.stem in used: origins[path.stem] = path
    for name in used:
        if name not in origins: raise FileNotFoundError(name)
        # Copied with silkscreen strokes raised to the 0.15 mm legend minimum (A0.6 review L-05).
        (pretty / f'{name}.kicad_mod').write_text(widen_silk(origins[name].read_text(encoding='utf-8')),
                                                 encoding='utf-8', newline='\n')
    for stale in pretty.glob('*.kicad_mod'):
        if stale.stem not in used: stale.unlink()
    libraries = sorted({key.split(':')[0] for key in LIB})
    for library in libraries:
        syms = '\n'.join(v.replace(f'(symbol "{library}:', '(symbol "', 1) for k, v in LIB.items() if k.startswith(library + ':'))
        (OUT / f'{library}.kicad_sym').write_text(f'(kicad_symbol_lib (version 20241209) (generator kicad_symbol_editor)\n{syms}\n)\n', encoding='utf-8', newline='\n')
    (OUT / 'sym-lib-table').write_text('(sym_lib_table\n' + ''.join(f'(lib (name "{lib}")(type "KiCad")(uri "${{KIPRJMOD}}/{lib}.kicad_sym")(options "")(descr "Project symbol subset"))\n' for lib in libraries) + ')\n', encoding='utf-8', newline='\n')
    (OUT / 'fp-lib-table').write_text('(fp_lib_table (lib (name "Neuronic")(type "KiCad")(uri "${KIPRJMOD}/Neuronic.pretty")(options "")(descr "Bundled footprints: A0.5/A0.6 copies, A0.7 additions, KiCad library"))\n)\n', encoding='utf-8', newline='\n')
    if not licenses: return
    lic = A07 / 'licenses'; lic.mkdir(exist_ok=True)
    for path in (ROOT / 'hardware/licenses').glob('*'):
        if path.is_file(): shutil.copyfile(path, lic / path.name)


def save_project():
    base = json.loads((ROOT / 'hardware-a0.6/kicad/neuronic_a06.kicad_pro').read_text(encoding='utf-8'))   # read only
    target = OUT / f'{PROJECT}.kicad_pro'
    pro = json.loads(target.read_text(encoding='utf-8')) if target.exists() else base
    pro['meta'] = {'filename': f'{PROJECT}.kicad_pro', 'version': pro.get('meta', {}).get('version', 3)}
    pro.setdefault('text_variables', {})['REVISION'] = REVISION
    pro['sheets'] = [[uid(PROJECT), 'Root']] + [[uid('sheet-' + s), SHEETS[s].title] for s in SHEETS if s != PROJECT]
    ns = pro.setdefault('net_settings', {})
    classes = [c for c in ns.get('classes', []) if c.get('name') != 'Power']
    default = next(c for c in classes if c.get('name') == 'Default')
    power = dict(default); power.update(name='Power', track_width=0.25, priority=0)
    ns['classes'] = classes + [power]
    ns['netclass_patterns'] = [{'netclass': 'Power', 'pattern': p} for p in
                               ['VBAT*', 'U2_VIN', 'U3_VIN', 'AVDD_5V', 'DVDD_3V3', 'HOST_3V3', 'GND']]
    target.write_text(json.dumps(pro, indent=2) + '\n', encoding='utf-8', newline='\n')


def board(k):
    """Build the unrouted board from data (M3): footprints at design-a07.json "pcb" [x, y, rot],
    outline, M3 holes and silkscreen from DESIGN["board"]. No zones and no copper: those are M4.
    Pad nets come from a netlist export of the saved schematic and must equal the data."""
    import xml.etree.ElementTree as ET
    spec = DESIGN.get('board')
    if not spec:
        raise ValueError('design-a07.json has no "board" section (outline, holes, texts)')
    with tempfile.TemporaryDirectory() as temporary:
        netfile = Path(temporary) / 'net.xml'
        subprocess.run([KICAD_CLI, 'sch', 'export', 'netlist', '--format', 'kicadxml', '-o', str(netfile),
                        str(OUT / f'{PROJECT}.kicad_sch')], check=True, capture_output=True)
        pin_nets = {(node.attrib['ref'], node.attrib['pin']): net.attrib['name']
                    for net in ET.parse(netfile).findall('nets/net') for node in net.findall('node')}
    placed = {p['ref']: p.get('pcb') for p in DESIGN['parts']}
    back = {p['ref'] for p in DESIGN['parts'] if p.get('pcb_side') == 'B'}
    missing = sorted(r for r, xy in placed.items() if not xy)
    if missing:
        raise ValueError(f'no "pcb" placement for {missing}')
    for p in PARTS:
        for num, net in p['nets'].items():
            got = pin_nets.get((p['ref'], num))
            got = None if got is None or got.startswith('unconnected-') else got
            if got != net:
                raise ValueError(f'saved schematic differs from the data at {p["ref"]}.{num}: {got} vs {net}; regenerate first')
    b = k.BOARD(); b.SetCopperLayerCount(4)
    tb = b.GetTitleBlock(); tb.SetTitle('Neuronic A0.7: stackable ADS1299-6 module, 6 channels per board')
    tb.SetRevision(REVISION); tb.SetDate(DATE); tb.SetComment(0, 'Bench prototype. No body connection.')
    tb.SetComment(1, 'Generated by hardware-a0.7/tools/generate_a07.py from design-a07.json')
    b.SetTitleBlock(tb)
    nets = {}
    for name in sorted(set(pin_nets.values())):
        net = k.NETINFO_ITEM(b, name); b.Add(net); nets[name] = net
    lib = str(OUT / 'Neuronic.pretty')
    for p in PARTS:
        name = p['fp'].split(':')[1]
        fp = k.FootprintLoad(lib, name)
        if fp is None: raise ValueError(p['fp'])
        x, y, rot = placed[p['ref']]
        fp.SetReference(p['ref']); fp.SetValue(p['value'])
        fp.SetFPID(k.LIB_ID('Neuronic', name))
        fp.SetPath(k.KIID_PATH(instance_path(p['sheet']) + '/' + p['uuid']))
        fp.SetPosition(k.VECTOR2I(k.FromMM(x), k.FromMM(y)))
        b.Add(fp)
        if p['ref'] in back:
            fp.Flip(fp.GetPosition(), False)
        fp.SetOrientationDegrees(rot)
        for pad in fp.Pads():
            net = pin_nets.get((p['ref'], pad.GetNumber()))
            if net: pad.SetNet(nets[net])
        attrs = fp.GetAttributes()
        if p['dnp']: attrs |= k.FP_DNP
        if not p['in_bom']: attrs |= k.FP_EXCLUDE_FROM_BOM
        fp.SetAttributes(attrs)
        for field, value in (('Candidate_MPN', p['mpn']), ('Variant', p['variant'] if isinstance(p['variant'], str)
                                                                    else ','.join(p['variant']))):
            fp.SetField(field, value)
            f = fp.GetField(field)
            if f: f.SetVisible(False)
        # Silkscreen text meets JLCPCB's 1.0 mm height / 0.15 mm stroke; F.Fab text stays 0.8 mm.
        fp.Reference().SetTextSize(k.VECTOR2I(k.FromMM(1.0), k.FromMM(1.0)))
        fp.Reference().SetTextThickness(k.FromMM(0.15))
        fp.Value().SetVisible(False)
        # As on A0.5/A0.6: small passive references live on F.Fab (assembly drawing); ICs,
        # connectors and the oscillator keep silkscreen references. Test points carry their
        # function legend on the silkscreen (check 5) and their reference on F.Fab.
        def to_fab(ref):
            ref.SetLayer(k.F_Fab)
            ref.SetTextSize(k.VECTOR2I(k.FromMM(0.8), k.FromMM(0.8)))
            ref.SetTextThickness(k.FromMM(0.12))
        if re.match(r'^(R|C|D|TP)\d', p['ref']) and p['ref'] != 'D10':
            to_fab(fp.Reference())
        # board "ref_text": [x, y] moves the reference; [x, y, "silk"] also puts a drawing-only
        # reference on the silkscreen (0.8 mm wide, 1.0 mm tall, as A0.6's silk references);
        # an optional fourth value is the text angle; "fab" makes a silkscreen reference drawing-only.
        ref_xy = spec.get('ref_text', {}).get(p['ref'])
        if ref_xy == 'fab':
            to_fab(fp.Reference())
        elif ref_xy:
            fp.Reference().SetPosition(k.VECTOR2I(k.FromMM(ref_xy[0]), k.FromMM(ref_xy[1])))
            if len(ref_xy) > 2 and ref_xy[2] == 'silk':
                fp.Reference().SetLayer(k.F_SilkS)
                fp.Reference().SetTextSize(k.VECTOR2I(k.FromMM(0.8), k.FromMM(1.0)))
                fp.Reference().SetTextThickness(k.FromMM(0.15))
            if len(ref_xy) > 3:
                fp.Reference().SetTextAngleDegrees(ref_xy[3])
    x0, y0, x1, y1 = spec['outline']
    for a, c in [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]:
        s = k.PCB_SHAPE(); s.SetShape(k.SHAPE_T_SEGMENT); s.SetLayer(k.Edge_Cuts); s.SetWidth(k.FromMM(0.05))
        s.SetStart(k.VECTOR2I(k.FromMM(a[0]), k.FromMM(a[1]))); s.SetEnd(k.VECTOR2I(k.FromMM(c[0]), k.FromMM(c[1]))); b.Add(s)
    for t in spec.get('texts', []):
        txt = k.PCB_TEXT(b); txt.SetText(t['text'])
        txt.SetPosition(k.VECTOR2I(k.FromMM(t['xy'][0]), k.FromMM(t['xy'][1])))
        size = max(t.get('size', 1.0), 1.0)
        txt.SetTextSize(k.VECTOR2I(k.FromMM(size), k.FromMM(size))); txt.SetTextThickness(k.FromMM(0.15))
        txt.SetTextAngleDegrees(t.get('rot', 0))
        if t.get('justify') == 'left':
            txt.SetHorizJustify(k.GR_TEXT_H_ALIGN_LEFT)
        side = k.B_SilkS if t.get('side') == 'B' else k.F_SilkS
        txt.SetLayer(side)
        txt.SetMirrored(side == k.B_SilkS)
        b.Add(txt)
    for num, xy in enumerate(spec['holes']):
        fp = k.FootprintLoad(lib, 'MountingHole_3.2mm_M3'); fp.SetReference(f'H{num + 1}'); fp.SetValue('M3')
        fp.SetFPID(k.LIB_ID('Neuronic', 'MountingHole_3.2mm_M3'))
        fp.SetPosition(k.VECTOR2I(k.FromMM(xy[0]), k.FromMM(xy[1])))
        fp.Reference().SetVisible(False); fp.Value().SetVisible(False)
        fp.SetLocalClearance(k.FromMM(0.5))  # keep plane copper 0.5 mm from the NPTH wall
        fp.SetAttributes(k.FP_BOARD_ONLY | k.FP_EXCLUDE_FROM_BOM | k.FP_EXCLUDE_FROM_POS_FILES); b.Add(fp)
    # In1.Cu: solid GND plane, never signal tracks (AGENTS.md); marked as a power layer. Zones are M4.
    b.SetLayerType(k.In1_Cu, k.LT_POWER)
    b.BuildConnectivity()
    k.SaveBoard(str(OUT / f'{PROJECT}.kicad_pcb'), b)
    k.LoadBoard(str(OUT / f'{PROJECT}.kicad_pcb'))
    print(f'PCB saved and reloaded by KiCad {k.GetBuildVersion()}: {len(PARTS)} footprints, '
          f'{len(spec["holes"])} holes, unrouted placement (M3).')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--board', action='store_true'); parser.add_argument('--overwrite', action='store_true')
    parser.add_argument('--out', help='write the schematic and libraries to this directory instead (freshness check)')
    args = parser.parse_args()
    global OUT
    if args.out:   # freshness check: rebuild into another directory, write nothing tracked
        OUT = Path(args.out); OUT.mkdir(parents=True, exist_ok=True)
        initialize(); build_from_data(); bundle_libraries(licenses=False)
        print(f'Generated {len(PARTS)} components, {len(SHEETS)} schematic sheets at {OUT} (check copy)')
        return
    if args.board:   # board only (KiCad's Python); the schematic must already be generated and saved
        import pcbnew as k
        pcb = OUT / f'{PROJECT}.kicad_pcb'
        if pcb.exists():
            if not args.overwrite:
                parser.error('Existing board: pass --overwrite to replace an unrouted placement.')
            existing = k.LoadBoard(str(pcb))
            if len(existing.GetTracks()) or existing.GetAreaCount():
                parser.error('Refusing to replace a PCB containing tracks, vias or zones. Edit that PCB in KiCad.')
        real, OUT = OUT, Path(tempfile.mkdtemp(prefix='a07parts-'))
        initialize(); build_from_data()          # parts list only; these sheets are thrown away
        shutil.rmtree(OUT, ignore_errors=True)
        OUT = real
        board(k)
        return
    if (OUT / f'{PROJECT}.kicad_sch').exists() and not args.overwrite:
        parser.error('Existing design: commit edits first and explicitly pass --overwrite.')
    initialize(); build_from_data(); bundle_libraries(); save_project()
    print(f'Generated {len(PARTS)} components, {len(SHEETS)} schematic sheets at {OUT}')


if __name__ == '__main__':
    main()
