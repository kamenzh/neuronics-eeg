#!/usr/bin/env python3
"""Generate the Neuronic A0.8 schematic and project from data (prompt M2 step 1, "Generator").

A0.8: one TI ADS1299-6 per board; identical boards stack through Samtec SSQ sockets J18/J19.
Not a manufacturing release.

Derived from hardware-a0.6/tools/generate_a06.py (MIT, this project), which stays untouched.
Differences: the design is read from hardware-a0.8/design-a08.json (topology, schematic
placement, assembly variants) and parts-a08.json (values, footprints, MPNs) instead of being
coded here; every symbol carries a Variant field; outputs go to hardware-a0.8/ only and the
design JSON is never written. Change the data, then regenerate; never hand-edit sheets.

Usage (any Python 3.10+ for the schematic; KiCad 10 bundled Python for --board):
  python hardware-a0.8/tools/generate_a08.py [--overwrite]          schematic, libraries, footprints
Existing schematic files require --overwrite. PCB creation is disabled for this routed fork.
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

A08 = Path(__file__).resolve().parents[1]
ROOT = A08.parent
OUT = A08 / 'kicad'
DATA = Path(os.environ.get('KICAD_DATA', 'C:/Program Files/KiCad/10.0/share/kicad'))
KICAD_CLI = os.environ.get('KICAD_CLI', 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe')
NS = uuid.UUID('3b8f6d2e-7a41-4c09-b5e3-a08c51d0e7a9')      # A0.7 namespace retained for surviving symbol UUIDs
REVISION = 'A0.8 RC3.1'
PROJECT = 'neuronic_a08'
DATE = '2026-12-23'
sys.path.insert(0, str(A08 / 'tools'))
from make_footprints_a08 import widen_silk  # noqa: E402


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
DESIGN = json.loads((A08 / 'design-a08.json').read_text(encoding='utf-8'))
CATALOG = json.loads((A08 / 'parts-a08.json').read_text(encoding='utf-8'))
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
    'Connector_Generic:Conn_02x12_Odd_Even': 'Samtec_SSQ-112-G-D_2x12_P2.54mm',
    'Connector_Generic:Conn_02x06_Odd_Even': 'Samtec_SSQ-106-G-D_2x06_P2.54mm',
    'Device:Polyfuse': 'Fuse_Radial_MF-R020_P5.08mm',
    'Connector:TestPoint': 'TestPoint_Pad_D1.5mm Neuronic:TestPin_1x01_P2.54mm',
}

# Pin contracts of the custom symbols; the M2 pad-map check compares these with the datasheets.
TPS3702_PINS = [('1', 'UV', 'open_collector', -10.16, 2.54, 0), ('2', 'GND', 'power_in', 0, -10.16, 90),
                ('3', 'SENSE', 'input', -10.16, -2.54, 0), ('4', 'SET', 'input', 10.16, -2.54, 180),
                ('5', 'VDD', 'power_in', 0, 10.16, 270), ('6', 'OV', 'open_collector', 10.16, 2.54, 180)]
TPS3808_PINS = [('1', '~{RESET}', 'open_collector', 10.16, 2.54, 180), ('2', 'GND', 'power_in', 0, -10.16, 90),
                ('3', '~{MR}', 'input', -10.16, 2.54, 0), ('4', 'CT', 'passive', -10.16, -2.54, 0),
                ('5', 'SENSE', 'input', -10.16, 0, 0), ('6', 'VDD', 'power_in', 0, 10.16, 270)]
OPA388_PINS = [('1', 'OUT', 'output', 10.16, 0, 180), ('2', 'V-', 'power_in', 0, -10.16, 90),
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
        'TLV9022_DDF': ([(3, 'IN1+', 'input'), (2, 'IN1-', 'input'), (5, 'IN2+', 'input'), (6, 'IN2-', 'input')],
                        [(8, 'V+', 'power_in'), (1, 'OUT1', 'open_collector'), (7, 'OUT2', 'open_collector'), (4, 'V-', 'power_in')]),
        'AUP1G125_DBV': ([(1, '~{OE}', 'input'), (2, 'A', 'input'), (3, 'GND', 'power_in')],
                          [(5, 'VCC', 'power_in'), (4, 'Y', 'tri_state')]),
        'LVC1G04_DBV': ([(1, 'NC', 'no_connect'), (2, 'A', 'input'), (3, 'GND', 'power_in')],
                         [(5, 'VCC', 'power_in'), (4, 'Y', 'output')]),
        'LVC1G11_DBV': ([(1, 'A', 'input'), (3, 'B', 'input'), (6, 'C', 'input'), (2, 'GND', 'power_in')],
                         [(5, 'VCC', 'power_in'), (4, 'Y', 'output')]),
        'LVC1G97_DBV': ([(3, 'A', 'input'), (1, 'B', 'input'), (6, 'C', 'input'), (2, 'GND', 'power_in')],
                         [(5, 'VCC', 'power_in'), (4, 'Y', 'output')]),
        'TLV803E_DBZ': ([(3, 'VDD', 'power_in'), (1, 'GND', 'power_in')],
                          [(2, '~{RESET}', 'open_collector')]),
        'REF3312_DBZ': ([(1, 'IN', 'power_in'), (3, 'GND', 'power_in')],
                          [(2, 'OUT', 'power_out')]),
        'AO3400A': ([(1, 'G', 'input')], [(3, 'D', 'passive'), (2, 'S', 'passive')]),
    }
    for name, (left, right) in small.items():
        LIB[f'Neuronic:{name}'] = custom_symbol(
            name, layout('left', left) + layout('right', right), 10.16, 10.16,
            ref='Q' if name == 'AO3400A' else 'U')

    left = [(1, '~{OE1}', 'input')] + [(i + 1, f'A{i-1}', 'input') for i in range(1, 9)]
    right = [(20, 'VCC', 'power_in')] + [(19 - i, f'Y{i-1}', 'tri_state') for i in range(1, 9)]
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
    LIB['Neuronic:TPS7A24_FIXED'] = custom_symbol('TPS7A24_FIXED', [('1', 'IN', 'power_in', -12.7, 5.08, 0), ('2', 'GND', 'power_in', 0, -10.16, 90), ('3', 'EN', 'input', -12.7, -2.54, 0), ('4', 'NC_GND', 'passive', 12.7, -2.54, 180), ('5', 'OUT', 'power_out', 12.7, 5.08, 180)], 10.16, 7.62, 'TI TPS7A24 DBV fixed pin contract, SBVS386E table 5-1')
    LIB['Neuronic:TPS25921A_D'] = custom_symbol('TPS25921A_D', [
        ('4', 'IN', 'power_in', -12.7, 7.62, 0), ('3', 'ENUV', 'input', -12.7, 2.54, 0),
        ('2', 'SS', 'passive', -12.7, -2.54, 0), ('8', 'OVP', 'input', -12.7, -7.62, 0),
        ('5', 'OUT', 'power_out', 12.7, 7.62, 180), ('6', '~{FLT}', 'open_collector', 12.7, 2.54, 180),
        ('7', 'ILIM', 'passive', 12.7, -2.54, 180), ('1', 'GND', 'power_in', 0, -12.7, 90)], 10.16, 10.16,
        'TI TPS25921A SOIC-8, SLVSCE1C p.3: 1 GND, 2 SS, 3 ENUV, 4 IN, 5 OUT, 6 FLT, 7 ILIM, 8 OVP')
    LIB['Neuronic:TXU0304_PW'] = custom_symbol('TXU0304_PW', [
        ('1', 'VCCA', 'power_in', -15.24, 15.24, 0), ('2', 'A1', 'input', -15.24, 10.16, 0),
        ('3', 'A2', 'input', -15.24, 5.08, 0), ('4', 'A3', 'input', -15.24, 0, 0),
        ('5', 'A4Y', 'tri_state', -15.24, -5.08, 0), ('6', 'NC', 'no_connect', -7.62, -20.32, 90),
        ('7', 'GND', 'power_in', 0, -20.32, 90), ('8', 'OE', 'input', -15.24, -15.24, 0),
        ('9', 'NC', 'no_connect', 7.62, -20.32, 90), ('10', 'B4', 'input', 15.24, -5.08, 180),
        ('11', 'B3Y', 'tri_state', 15.24, 0, 180), ('12', 'B2Y', 'tri_state', 15.24, 5.08, 180),
        ('13', 'B1Y', 'tri_state', 15.24, 10.16, 180), ('14', 'VCCB', 'power_in', 15.24, 15.24, 180)],
        12.7, 17.78, 'TI TXU0304 PW14, SCES935A Table 6-1; A host, B AFE; not galvanic isolation')
    LIB['Neuronic:TXU0204_PW'] = custom_symbol('TXU0204_PW', [
        ('1', 'VCCA', 'power_in', -15.24, 15.24, 0), ('2', 'A1', 'input', -15.24, 10.16, 0),
        ('3', 'A2', 'input', -15.24, 5.08, 0), ('4', 'A3Y', 'tri_state', -15.24, 0, 0),
        ('5', 'A4Y', 'tri_state', -15.24, -5.08, 0), ('6', 'NC', 'no_connect', -7.62, -20.32, 90),
        ('7', 'GND', 'power_in', 0, -20.32, 90), ('8', 'OE', 'input', -15.24, -15.24, 0),
        ('9', 'NC', 'no_connect', 7.62, -20.32, 90), ('10', 'B4', 'input', 15.24, -5.08, 180),
        ('11', 'B3', 'input', 15.24, 0, 180), ('12', 'B2Y', 'tri_state', 15.24, 5.08, 180),
        ('13', 'B1Y', 'tri_state', 15.24, 10.16, 180), ('14', 'VCCB', 'power_in', 15.24, 15.24, 180)],
        12.7, 17.78, 'TI TXU0204 PW14, SCES936A pin functions; A host, B AFE; not galvanic isolation')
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
    LIB['Neuronic:OPA388_DBV'] = custom_symbol('OPA388_DBV', OPA388_PINS, 7.62, 7.62,
        'TI OPA388 DBV: 1 OUT, 2 V-, 3 +IN, 4 -IN, 5 V+ (SBOS777D p.4)')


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


SMALL_ICS = {'Neuronic:' + name for name in ('TLV9022_DDF', 'LVC1G97_DBV', 'AUP1G125_DBV', 'TLV803E_DBZ',
              'REF3312_DBZ', 'AO3400A', 'LVC1G04_DBV', 'ADG4612_RU', 'LVC541_PW')} | {'Neuronic:TPS3702_DDC', 'Neuronic:TPS3808_DBV', 'Neuronic:OPA388_DBV', 'Neuronic:SIT8008_OE',
             'Neuronic:SN74LVC1G17_DBV', 'Neuronic:BAT54_SOT23', 'Neuronic:TPS7A24_FIXED', 'Neuronic:TPS25921A_D'}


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
            value, fp, mpn, note, dnp, in_bom, mpn2 = 'PWR_FLAG', '', '', '', False, False, ''
        else:
            g = BY_REF.get(ref)
            if g is None: raise ValueError(f'No catalog entry for {ref}')
            value, fp, mpn = g['value'], g['footprint'], g['mpn']
            note = g.get('review', '')
            dnp = variant == 'DNP'
            if bool(g.get('dnp')) != dnp:
                raise ValueError(f'{ref}: catalog dnp={g.get("dnp")} but design variant {variant}')
            in_bom = not g.get('no_part')
            mpn2 = g.get('mpn_by_slot', {}).get('SLOT2', '')
        rx, ry, vx, vy = x + 2.54, y - 5.08, x + 2.54, y - 2.54
        justify = ' (justify left)'
        if lib in ('Device:R', 'Device:C', 'Device:C_Polarized', 'Device:Polyfuse') and angle == 0:
            rx, ry, vx, vy = x + 2.54, y - 2.54, x + 2.54, y
        if angle == 90:
            rx, ry, vx, vy = x, y - 5.08, x, y - 2.54
            justify = ''
        if lib in ('Neuronic:BAV199', 'Connector_Generic:Conn_02x07_Odd_Even', 'Connector_Generic:Conn_02x12_Odd_Even',
                   'Connector_Generic:Conn_02x06_Odd_Even'):
            top = 17.78 if '02x12' in lib else 11.43 if '02x07' in lib else 10.16
            rx, ry, vx, vy = x, y - top - 2.54, x, y - top
            justify = ''
        if lib == 'Switch:SW_SPST':                     # clear of the pin numbers
            rx, ry, vx, vy = x - 2.54, y - 7.62, x - 2.54, y - 5.08
        if lib == 'Device:D_Schottky' and angle == 90:  # vertical diode: beside the body. KiCad mirrors the alignment
            rx, ry, vx, vy, justify = x + 2.54, y - 1.27, x + 2.54, y + 1.27, ' (justify right)'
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
            + (f'(property "Candidate_MPN_SLOT2" {q(mpn2)} (at {n(x)} {n(y)} 0) (effects (font (size 1.016 1.016)) hide))\n' if mpn2 else '')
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
               f'(comment 1 "BENCH DEVELOPMENT ONLY - NOT FOR BODY CONNECTION") (comment 2 "Generated by hardware-a0.8/tools/generate_a08.py from design-a08.json"))\n'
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
    for path in (A08 / 'footprints').glob('*.kicad_mod'):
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
    (OUT / 'fp-lib-table').write_text('(fp_lib_table (lib (name "Neuronic")(type "KiCad")(uri "${KIPRJMOD}/Neuronic.pretty")(options "")(descr "Bundled footprints: A0.5/A0.6 copies, A0.8 additions, KiCad library"))\n)\n', encoding='utf-8', newline='\n')
    if not licenses: return
    lic = A08 / 'licenses'; lic.mkdir(exist_ok=True)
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
                               ['VBAT*', 'U2_VIN', 'U3_VIN', 'U2_FEED', 'U3_FEED', 'AVDD_5V', 'DVDD_3V3', 'HOST_3V3', 'GND']]
    target.write_text(json.dumps(pro, indent=2) + '\n', encoding='utf-8', newline='\n')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--board', action='store_true'); parser.add_argument('--overwrite', action='store_true')
    parser.add_argument('--out', help='write the schematic and libraries to this directory instead (freshness check)')
    args = parser.parse_args()
    global OUT
    if args.out:   # freshness check: rebuild into another directory, write nothing tracked
        OUT = Path(args.out).resolve()
        if not OUT.is_relative_to(A08) or OUT == A08:
            parser.error('--out must be a directory inside hardware-a0.8')
        OUT.mkdir(parents=True, exist_ok=True)
        initialize(); build_from_data(); bundle_libraries(licenses=False)
        print(f'Generated {len(PARTS)} components, {len(SHEETS)} schematic sheets at {OUT} (check copy)')
        return
    if args.board:
        parser.error('A0.8 schematic generator cannot write a PCB.')
    if (OUT / f'{PROJECT}.kicad_sch').exists() and not args.overwrite:
        parser.error('Existing design: commit edits first and explicitly pass --overwrite.')
    initialize(); build_from_data(); bundle_libraries(); save_project()
    print(f'Generated {len(PARTS)} components, {len(SHEETS)} schematic sheets at {OUT}')


if __name__ == '__main__':
    main()
