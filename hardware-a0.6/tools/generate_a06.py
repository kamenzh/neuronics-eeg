#!/usr/bin/env python3
"""Generate the Neuronic A0.6 schematic, BOM and unrouted placement board.

A0.6: two TI ADS1299-6 (12 EEG channels), shared external 2.048 MHz clock,
2 x 7 host header J11, photodiode marker input J17. Not a manufacturing release.

Derived from tools/generate_hardware.py (A0.5, MIT), which stays untouched. The
A0.5 footprints are copied from hardware/kicad/Neuronic.pretty (read only), with
silkscreen strokes raised to 0.15 mm on the copy (review L-05).
Outputs go to hardware-a0.6/ only.

Usage (KiCad 10 bundled Python for --board, any Python 3.10+ otherwise):
  python hardware-a0.6/tools/generate_a06.py [--overwrite] [--board]
Set KICAD_DATA to the KiCad share directory if it is not the Windows default.
Existing generated files require --overwrite. A board with tracks, vias or
zones is never replaced.
"""
import argparse
import csv
import json
import math
import os
import re
import shutil
import subprocess
import tempfile
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
A06 = ROOT / 'hardware-a0.6'
OUT = A06 / 'kicad'
DATA = Path(os.environ.get('KICAD_DATA', 'C:/Program Files/KiCad/10.0/share/kicad'))
KICAD_CLI = os.environ.get('KICAD_CLI', 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe')
NS = uuid.UUID('6f1c2a8e-4b0d-4f7e-9a36-a06d0a1e5c12')
REVISION = 'A0.6'
PROJECT = 'neuronic_a06'
DATE = '2026-12-07'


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
CATALOG = json.loads((A06 / 'parts-a06.json').read_text(encoding='utf-8'))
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


# TI SBAS499C p.5 pinout (shared by ADS1299, -6 and -4); pins 1-4 are IN8N, IN8P,
# IN7N, IN7P, which exist only on the eight-channel device (p.6 Pin Functions).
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
    'Connector_Generic:Conn_01x03': 'JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical',
    'Connector_Generic:Conn_02x07_Odd_Even': 'PinHeader_2x07_P2.54mm_Vertical_KeyShroud',
    'Device:Polyfuse': 'Fuse_1812_4532Metric',
    'Connector:TestPoint': 'TestPoint_Pad_D1.5mm',
}


def initialize():
    OUT.mkdir(parents=True, exist_ok=True)
    for lib, name in [('Device', 'R'), ('Device', 'C'), ('Device', 'C_Polarized'), ('Device', 'D_Schottky'),
                      ('Connector_Generic', 'Conn_01x01'), ('Connector_Generic', 'Conn_01x02'),
                      ('Connector_Generic', 'Conn_01x03'), ('Connector_Generic', 'Conn_02x07_Odd_Even'),
                      ('Connector', 'TestPoint'), ('Device', 'Polyfuse'), ('Switch', 'SW_SPST'),
                      ('power', 'PWR_FLAG')]:
        LIB[f'{lib}:{name}'] = lib_symbol(lib, name)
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

    def part(self, ref, lib, x, y, nets, angle=0, labels=True, power_symbol=False):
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
            dnp = bool(g.get('dnp'))
            in_bom = not g.get('no_part')
        rx, ry, vx, vy = x + 2.54, y - 5.08, x + 2.54, y - 2.54
        justify = ' (justify left)'
        if lib in ('Device:R', 'Device:C', 'Device:C_Polarized', 'Device:Polyfuse') and angle == 0:
            rx, ry, vx, vy = x + 2.54, y - 2.54, x + 2.54, y
        if angle == 90:
            rx, ry, vx, vy = x, y - 5.08, x, y - 2.54
            justify = ''
        if lib in ('Neuronic:BAV199', 'Connector_Generic:Conn_02x07_Odd_Even'):
            rx, ry, vx, vy = x, y - 12.7, x, y - 10.16
            justify = ''
        if lib == 'Neuronic:ADS1299-6PAG': justify = ''
        field_angle = angle % 180
        self.items.append(
            f'(symbol (lib_id {q(lib)}) (at {n(x)} {n(y)} {angle}) (unit 1) (in_bom {"yes" if in_bom else "no"}) (on_board yes) (dnp {"yes" if dnp else "no"}) (uuid {symid})\n'
            f'(property "Reference" {q(ref)} (at {n(rx)} {n(ry)} {field_angle}) (effects (font (size 1.016 1.016)){justify}))\n'
            f'(property "Value" {q(value)} (at {n(vx)} {n(vy)} {field_angle}) (effects (font (size 1.016 1.016)){justify}))\n'
            f'(property "Footprint" {q(fp)} (at {n(x)} {n(y)} 0) (effects (font (size 1.016 1.016)) hide))\n'
            f'(property "Candidate_MPN" {q(mpn)} (at {n(x)} {n(y)} 0) (effects (font (size 1.016 1.016)) hide))\n'
            f'(instances (project {q(PROJECT)} (path "{instance_path(self.name)}" (reference {q(ref)}) (unit 1)))))')
        theta = math.radians(angle)
        for num, px, py, pa in symbol_pins(LIB[lib]):
            wx = x + px * math.cos(theta) - py * math.sin(theta)
            wy = y - px * math.sin(theta) - py * math.cos(theta)
            net = nets.get(num)
            if net is None:
                self.items.append(f'(no_connect (at {n(wx)} {n(wy)}) (uuid {self.ident()}))')
                continue
            if not labels: continue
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
        if not power_symbol:
            PARTS.append(dict(ref=ref, lib=lib, value=value, nets=nets, fp=fp, mpn=mpn, note=note, dnp=dnp,
                              in_bom=in_bom, sheet=self.name, uuid=symid, xy=None, rot=0))

    def save(self, root=False):
        lib = '\n'.join(LIB[k] for k in sorted(self.used))
        txt = (f'(kicad_sch (version 20250114) (generator eeschema) (uuid {self.id}) (paper "A3")\n'
               f'(title_block (title {q(self.title)}) (date "{DATE}") (rev "{REVISION}") (company "Neuronic") '
               f'(comment 1 "BENCH DEVELOPMENT ONLY - NOT FOR BODY CONNECTION") (comment 2 "Generated by hardware-a0.6/tools/generate_a06.py"))\n'
               f'(lib_symbols\n{lib}\n)\n' + '\n'.join(self.items))
        if root: txt += '\n(sheet_instances (path "/" (page "1")))'
        txt += '\n)\n'
        (OUT / f'{self.name}.kicad_sch').write_text(txt, encoding='utf-8', newline='\n')


def rc(sh, ref, net1, net2, x, y, kind='R'):
    if ref in ('C24', 'C124'): kind = 'C_Polarized'
    sh.part(ref, f'Device:{kind}', x, y, {'1': net1, '2': net2})


# ---------------------------------------------------------------------------
# Channel and net assignment
# ---------------------------------------------------------------------------
def channel_refs(ch):
    """Designators for EEG channel ch (1-12). A0.5 numbering kept for CH1-CH8."""
    if ch <= 8:
        return dict(j=f'J{ch}', ra=f'R{2 * ch - 1}', rb=f'R{2 * ch}', c=f'C{ch}', d=f'D{ch}')
    k = ch - 9
    return dict(j=f'J{ch + 4}', ra=f'R{101 + 2 * k}', rb=f'R{102 + 2 * k}', c=f'C{ch + 2}', d=f'D{ch + 2}')


REF_REFS = dict(j='J9', ra='R17', rb='R18', c='C9', d='D9')


def ads_nets(dev):
    """Pin-to-net map for U1 (dev 1, CH1-CH6) or U6 (dev 2, CH7-CH12)."""
    s = '' if dev == 1 else '_U6'
    u = 'U1' if dev == 1 else 'U6'
    base = 0 if dev == 1 else 6
    nets = {}
    for i in range(6):
        nets[str(16 - 2 * i)] = f'EEG{base + i + 1}'
        nets[str(15 - 2 * i)] = 'REF_FILTERED'
    for p in ('1', '2', '3', '4'):
        nets[p] = 'AVDD_5V'          # unused IN7/IN8 tied to AVDD, SBAS499C p.6 note 2
    nets.update({
        '17': None, '18': None, '19': 'AVDD_5V', '20': 'GND', '21': 'AVDD_5V', '22': 'AVDD_5V',
        '23': 'GND', '24': 'VREFP' + s, '25': 'GND', '26': 'VCAP4' + s, '27': None, '28': 'VCAP1' + s,
        '29': None, '30': 'VCAP2' + s, '31': 'GND', '32': 'GND', '33': 'GND', '34': 'SPI_MOSI',
        '35': 'ADS_PWDN_N', '36': 'ADS_RESET_N', '37': 'ADS_CLK', '38': 'ADS_START',
        '39': f'ADS_CS{dev}_N', '40': 'SPI_SCLK', '41': 'GND', '42': f'GPIO1_{u}', '43': f'ADS_DOUT{dev}',
        '44': 'GPIO2_PD' + s, '45': 'GPIO3_PD' + s, '46': 'GPIO4_PD' + s, '47': f'ADS_DRDY{dev}_N',
        '48': 'DVDD_3V3', '49': 'GND', '50': 'DVDD_3V3', '51': 'GND', '52': f'CLKSEL_{u}',
        '53': 'GND', '54': 'AVDD_5V', '55': 'VCAP3' + s, '56': 'AVDD_5V', '57': 'GND', '58': 'GND',
        '59': 'AVDD_5V', '60': None, '61': 'BIASINV' if dev == 1 else 'BIASINV_U6', '62': 'GND',
        '63': 'BIASOUT' if dev == 1 else None, '64': None})
    return nets


J11_NETS = {'1': 'GND', '2': None, '3': 'HOST_SPI_SCLK', '4': 'HOST_SPI_MOSI', '5': 'HOST_SPI_MISO',
            '6': 'HOST_ADS_CS1_N', '7': 'HOST_ADS_DRDY1_N', '8': 'HOST_ADS_RESET_N', '9': 'HOST_ADS_START',
            '10': 'HOST_ADS_PWDN_N', '11': 'HOST_3V3', '12': 'IF_EN', '13': 'HOST_ADS_CS2_N',
            '14': 'HOST_ADS_DRDY2_N'}


def make_design():
    root = Sheet(PROJECT, '01 - Two ADS1299-6, clock and host header', 1)
    inp = Sheet('inputs_u1', '02 - CH1-CH6 and shared reference (U1)', 2)
    inp2 = Sheet('inputs_u6', '03 - CH7-CH12 (U6)', 3)
    power = Sheet('power', '04 - Battery, regulators, decoupling and bias', 4)
    io = Sheet('interface', '05 - Power-off protected host interface', 5)
    mark = Sheet('marker', '06 - Flicker marker input and test points', 6)

    # ---------------- root sheet ----------------
    root.text('NEURONIC / A0.6 BENCH REVIEW - 12 synchronous EEG channels', 20, 12, 2)
    root.text('Two ADS1299-6 in cascaded mode: shared SCLK/DIN/DOUT, separate CS. One 2.048 MHz oscillator Y1 clocks both (CLKSEL low); Y1 enabled by PWDN.', 20, 56)
    root.text('IN7/IN8 pins 1-4 of both ADCs tied to AVDD (SBAS499C p.6 note 2). REF_FILTERED drives all 12 INxN. MISC1=0x00, SRB1/SRB2 NC.', 20, 61)
    for k, (name, title) in enumerate([('inputs_u1', 'CH1-CH6 + REF (U1)'), ('inputs_u6', 'CH7-CH12 (U6)'),
                                        ('power', 'Power / decoupling / bias'), ('interface', 'Host interface buffers'),
                                        ('marker', 'Marker / test points')]):
        x = 20 + (k % 3) * 125; y = 22 + (k // 3) * 16
        root.items.append(f'(sheet (at {x} {y}) (size 110 10) (fields_autoplaced) (stroke (width 0.1524) (type default)) (fill (color 0 0 0 0)) (uuid {uid("sheet-" + name)}) (property "Sheetname" {q(title)} (at {x} {y - 1.37} 0) (effects (font (size 1.27 1.27)) (justify left bottom))) (property "Sheetfile" "{name}.kicad_sch" (at {x} {y + 10.63} 0) (effects (font (size 1.27 1.27)) (justify left top))) (instances (project {q(PROJECT)} (path "/{root.id}" (page "{SHEETS[name].page}")))))')
    root.part('U1', 'Neuronic:ADS1299-6PAG', 95, 118, ads_nets(1))
    root.part('U6', 'Neuronic:ADS1299-6PAG', 215, 118, ads_nets(2))
    root.text('U1: CH1-CH6, active bias amplifier', 75, 167)
    root.text('U6: CH7-CH12, bias amplifier off (PD_BIAS)', 192, 167)
    root.part('J11', 'Connector_Generic:Conn_02x07_Odd_Even', 340, 82, J11_NETS)
    root.text('J11 2x7: pins 1-12 = A0.5 contract; 13 CS2, 14 DRDY2.', 300, 105)
    root.text('Pin 2 keyed: pad isolated, post removed, cavity blocked.', 300, 110)
    root.text('Host ESP32-P4-WIFI6-DB; see hardware-a0.6/interface-a06.json.', 300, 115)
    root.part('Y1', 'Neuronic:SIT8008_OE', 340, 140, {'1': 'ADS_PWDN_N', '2': 'GND', '3': 'Y1_OUT', '4': 'DVDD_3V3'})
    root.text('Y1 OE = PWDN: clock off while the ADCs are powered down (SBAS499C 9.3.2.2).', 300, 155)
    root.text('Fallback: omit Y1/R70, remove R36, fit R72 -> U1 internal clock master.', 300, 160)
    rows = [('R30', 'ADS_CS1_N', 'GND'), ('R130', 'ADS_CS2_N', 'GND'), ('R31', 'ADS_RESET_N', 'GND'),
            ('R32', 'ADS_PWDN_N', 'GND'), ('R33', 'ADS_START', 'GND'), ('R34', 'SPI_SCLK', 'GND'),
            ('R35', 'SPI_MOSI', 'GND'), ('R36', 'CLKSEL_U1', 'GND'), ('R136', 'CLKSEL_U6', 'GND'),
            ('R72', 'CLKSEL_U1', 'DVDD_3V3'), ('R37', 'GPIO1_U1', 'GND'), ('R137', 'GPIO1_U6', 'GND'),
            ('R38', 'GPIO2_PD', 'GND'), ('R39', 'GPIO3_PD', 'GND'), ('R40', 'GPIO4_PD', 'GND'),
            ('R138', 'GPIO2_PD_U6', 'GND'), ('R139', 'GPIO3_PD_U6', 'GND'), ('R140', 'GPIO4_PD_U6', 'GND'),
            ('R54', 'ADS_DOUT1', 'SPI_MISO'), ('R55', 'ADS_DOUT2', 'SPI_MISO'), ('R70', 'Y1_OUT', 'ADS_CLK'),
            ('R71', 'ADS_CLK', 'GND')]
    for i, (ref, a, b) in enumerate(rows):
        rc(root, ref, a, b, 30 + (i % 6) * 52, 180 + (i // 6) * 24)
    rc(root, 'C70', 'DVDD_3V3', 'GND', 30 + 4 * 52, 180 + 3 * 24, kind='C')
    root.text('Defaults: CS1, CS2, RESET, PWDN, START, SCLK, MOSI low (SBAS499C 11.1). Host raises CS1/CS2 before PWDN/RESET.', 20, 276)
    root.text('R54/R55 1k limit DOUT contention if both CS are low. Firmware never asserts both CS together.', 20, 281)

    # ---------------- input sheets ----------------
    def input_rows(sh, rowspec):
        sh.text('INPUT NETWORKS: P1 36619 touchproof jacks; physical plug fit at 10.0 mm pitch pending', 18, 16, 1.8)
        sh.text('Each contact: 2 x 100k 0.1% then 470pF C0G 1% (REF: 240pF) and BAV199 to AVDD/GND.', 18, 24)
        sh.text('Bounded low-energy bench faults only. Body-connected use is not qualified.', 18, 31)
        for i, (title, refs, raw, mid, out, cval) in enumerate(rowspec):
            y = 47 + i * 30
            sh.text(title, 18, y - 5)
            sh.part(refs['j'], 'Connector_Generic:Conn_01x01', 45, y, {'1': raw}, angle=180, labels=False)
            sh.part(refs['ra'], 'Device:R', 95, y, {'1': raw, '2': mid}, angle=90, labels=False)
            sh.part(refs['rb'], 'Device:R', 160, y, {'1': mid, '2': out}, angle=90, labels=False)
            sh.part(refs['c'], 'Device:C', 225, y + 6.35, {'1': out, '2': 'GND'}, labels=False)
            sh.wire((50.08, y), (91.19, y)); sh.label(raw, 56, y, 0)
            sh.wire((98.81, y), (156.19, y)); sh.label(mid, 112, y, 0)
            sh.wire((163.81, y), (225, y)); sh.wire((225, y), (245, y)); sh.label(out, 245, y, 0)
            sh.wire((225, y), (225, y + 2.54))
            sh.items.append(f'(junction (at {n(grid(225))} {n(grid(y))}) (diameter 0) (color 0 0 0 0) (uuid {sh.ident()}))')
            sh.wire((225, y + 10.16), (225, y + 13.97)); sh.wire((225, y + 13.97), (235.16, y + 13.97)); sh.label('GND', 235.16, y + 13.97, 0)
            sh.part(refs['d'], 'Neuronic:BAV199', 335, y, {'1': 'GND', '2': 'AVDD_5V', '3': out})
    spec1 = [(f'CH{ch} (U1 IN{ch})', channel_refs(ch), f'CONTACT_{ch}', f'INPUT_RMID_{ch}', f'EEG{ch}', '470pF') for ch in range(1, 7)]
    spec1.append(('REFERENCE (all 12 INxN)', REF_REFS, 'CONTACT_REF', 'INPUT_RMID_REF', 'REF_FILTERED', '240pF'))
    input_rows(inp, spec1)
    inp.text('C9 240 pF + C15 trim + 12 x 20 pF + REF trace = 490 pF + EEG trace: 470 + 20 pF per channel (SBAS499C p.9).', 18, 262)
    inp.text('C15 DNP at first build: routed estimate -4.3 pF (review L-03). Bench common-mode null decides C15 or C9 (review b F-01).', 18, 267)
    rc(inp, 'C15', 'REF_FILTERED', 'GND', 290, 240, kind='C')
    spec2 = [(f'CH{ch} (U6 IN{ch - 6})', channel_refs(ch), f'CONTACT_{ch}', f'INPUT_RMID_{ch}', f'EEG{ch}', '470pF') for ch in range(7, 13)]
    input_rows(inp2, spec2)
    inp2.text('Designators: CH7-CH8 keep A0.5 J7/J8, R13-R16, C7/C8, D7/D8. CH9-CH12 use J13-J16, R101-R108, C11-C14, D11-D14.', 18, 230)

    # ---------------- power sheet ----------------
    power.text('BENCH POWER: 6 x AA (7.2-10.2 V) -> TPS7A2450 AVDD 5 V and TPS7A2433 DVDD 3.3 V', 18, 17, 1.8)
    power.text('ESP32-P4 has its own supply. No onboard charging. Three 499R AVDD bleeds keep the power-off injection bound.', 18, 25)
    power.part('J12', 'Connector_Generic:Conn_01x02', 40, 48, {'1': 'VBAT_RAW', '2': 'GND'})
    power.part('F1', 'Device:Polyfuse', 100, 48, {'1': 'VBAT_RAW', '2': 'VBAT_FUSED'})
    power.part('D10', 'Device:D_Schottky', 162, 48, {'2': 'VBAT_FUSED', '1': 'VBAT_DIODE'})
    power.part('SW1', 'Switch:SW_SPST', 220, 48, {'1': 'VBAT_DIODE', '2': 'VBAT'})
    for i, (ref, rail) in enumerate([('U2', 'AVDD_5V'), ('U3', 'DVDD_3V3')]):
        power.part(ref, 'Neuronic:TPS7A24_FIXED', 95 + 155 * i, 86, {'1': 'VBAT', '2': 'GND', '3': 'VBAT', '4': 'GND', '5': rail})
    rc(power, 'R50', 'AVDD_5V', 'GND', 320, 76)
    rc(power, 'R52', 'AVDD_5V', 'GND', 345, 76)
    rc(power, 'R53', 'AVDD_5V', 'GND', 370, 76)
    rc(power, 'R51', 'DVDD_3V3', 'GND', 395, 76)
    power.part('#FLG01', 'power:PWR_FLAG', 330, 48, {'1': 'VBAT'}, power_symbol=True)
    power.part('#FLG02', 'power:PWR_FLAG', 365, 48, {'1': 'GND'}, power_symbol=True)
    bypass = [('C20', 'VBAT'), ('C21', 'AVDD_5V'), ('C22', 'VBAT'), ('C23', 'DVDD_3V3')]
    for dev, s, off in [(1, '', 0), (2, '_U6', 100)]:
        c = lambda k: f'C{k + off}'
        bypass += [(c(24), 'VCAP1' + s), (c(25), 'VCAP2' + s), (c(26), 'VCAP3' + s), (c(27), 'VCAP3' + s),
                   (c(28), 'VCAP4' + s), (c(29), 'VREFP' + s), (c(42), 'VREFP' + s), (c(30), 'VREFP' + s)]
        bypass += [(c(31 + j), 'AVDD_5V') for j in range(6)]
        bypass += [(c(37), 'AVDD_5V'), (c(38), 'AVDD_5V'), (c(39), 'DVDD_3V3'), (c(40), 'DVDD_3V3'), (c(41), 'DVDD_3V3')]
    for j, (ref, net) in enumerate(bypass):
        rc(power, ref, net, 'GND', 30 + (j % 8) * 48, 118 + (j // 8) * 24, kind='C')
    power.text('U1 set C24-C42 and U6 set C124-C142 per SBAS499C Figure 77. VREFP and VCAP1-4 are separate nets per ADC.', 18, 108)
    power.text('Bias: U1 BIASOUT drives J10 through 2 x 499k; U6 bias amplifier powered down; BIASINV joined through R58 (SBAS499C Figure 39).', 18, 244)
    rc(power, 'R20', 'BIASOUT', 'BIASINV', 40, 262)
    rc(power, 'C10', 'BIASOUT', 'BIASINV', 90, 262, kind='C')
    rc(power, 'R21', 'BIASOUT', 'BIAS_LIMIT_MID', 140, 262)
    rc(power, 'R22', 'BIAS_LIMIT_MID', 'CONTACT_BIAS', 190, 262)
    rc(power, 'R58', 'BIASINV_U6', 'BIASINV', 240, 262)
    power.part('J10', 'Connector_Generic:Conn_01x01', 300, 262, {'1': 'CONTACT_BIAS'})
    power.text('Bias is not protective earth. Bias and lead-off stay disabled by default.', 18, 282)

    # ---------------- interface sheet ----------------
    io.text('A0.6 POWER-OFF BUFFERING - SHARED GROUND, NOT GALVANIC ISOLATION', 18, 18, 1.8)
    io.text('J11.11 = host 3V3 (VCCA). J11.12 = IF_EN, default low (R49). Three TXU0304: U4/U5 as A0.5, U7 adds CS2 and DRDY2.', 18, 26)
    io.text('R56/R57 hold host-side CS1/CS2 high when the host does not drive them (A0.5 12-way harness leaves pin 13 open).', 18, 33)
    for j, (ref, host, afe) in enumerate([
            ('U4', ['SPI_SCLK', 'SPI_MOSI', 'ADS_CS1_N', 'SPI_MISO'], ['SPI_SCLK', 'SPI_MOSI', 'ADS_CS1_N', 'SPI_MISO']),
            ('U5', ['ADS_RESET_N', 'ADS_START', 'ADS_PWDN_N', 'ADS_DRDY1_N'], ['ADS_RESET_N', 'ADS_START', 'ADS_PWDN_N', 'ADS_DRDY1_N'])]):
        x = 80 + 130 * j
        nets = {'1': 'HOST_3V3', '2': 'HOST_' + host[0], '3': 'HOST_' + host[1], '4': 'HOST_' + host[2],
                '5': 'BUF_HOST_' + host[3], '6': None, '7': 'GND', '8': 'IF_EN', '9': None,
                '10': afe[3], '11': 'BUF_' + afe[2], '12': 'BUF_' + afe[1], '13': 'BUF_' + afe[0], '14': 'DVDD_3V3'}
        io.part(ref, 'Neuronic:TXU0304_PW', x, 85, nets)
        for i, net in enumerate(afe[:3]):
            rc(io, f'R{41 + j * 3 + i}', 'BUF_' + net, net, 40 + 60 * i, 150 + j * 25)
        rc(io, f'R{47 + j}', 'BUF_HOST_' + host[3], 'HOST_' + host[3], 220 + 60 * j, 150 + j * 25)
    io.part('U7', 'Neuronic:TXU0304_PW', 340, 85, {
        '1': 'HOST_3V3', '2': 'HOST_ADS_CS2_N', '3': 'GND', '4': 'GND', '5': 'BUF_HOST_ADS_DRDY2_N',
        '6': None, '7': 'GND', '8': 'IF_EN', '9': None, '10': 'ADS_DRDY2_N', '11': None, '12': None,
        '13': 'BUF_ADS_CS2_N', '14': 'DVDD_3V3'})
    rc(io, 'R141', 'BUF_ADS_CS2_N', 'ADS_CS2_N', 40, 205)
    rc(io, 'R147', 'BUF_HOST_ADS_DRDY2_N', 'HOST_ADS_DRDY2_N', 100, 205)
    rc(io, 'R49', 'IF_EN', 'GND', 160, 205)
    rc(io, 'R56', 'HOST_ADS_CS1_N', 'HOST_3V3', 220, 205)
    rc(io, 'R57', 'HOST_ADS_CS2_N', 'HOST_3V3', 280, 205)
    for j, (ref, net) in enumerate([('C43', 'HOST_3V3'), ('C44', 'HOST_3V3'), ('C47', 'HOST_3V3'),
                                    ('C45', 'DVDD_3V3'), ('C46', 'DVDD_3V3'), ('C48', 'DVDD_3V3')]):
        rc(io, ref, net, 'GND', 40 + 60 * j, 240, kind='C')
    io.part('#FLG03', 'power:PWR_FLAG', 30, 70, {'1': 'HOST_3V3'}, power_symbol=True)
    io.text('U7 A2/A3 unused inputs tied to GND; B2Y/B3Y unused outputs open.', 18, 265)
    io.text('No USB or grounded instruments during any body-connected use. No body use approved for this prototype.', 18, 275)

    # ---------------- marker sheet ----------------
    mark.text('FLICKER MARKER (BENCH ONLY): off-board phototransistor between J17.1 and J17.2', 18, 18, 1.8)
    mark.text('Shared EEG ground, not isolated: never connect J17 while electrodes are on a person (review A06-R7).', 18, 26)
    mark.text('U8 output reaches GPIO1 of both ADCs; the level appears in each 24-bit status word (SBAS499C 9.4.4).', 18, 33)
    mark.part('J17', 'Connector_Generic:Conn_01x03', 40, 70, {'1': 'MARK_3V3', '2': 'MARK_IN', '3': 'GND'})
    rc(mark, 'R73', 'DVDD_3V3', 'MARK_R', 100, 60)
    mark.part('D15', 'Neuronic:BAT54_SOT23', 140, 50, {'1': 'MARK_R', '2': None, '3': 'MARK_3V3'})
    rc(mark, 'R74', 'MARK_IN', 'GND', 100, 90)
    rc(mark, 'R75', 'MARK_IN', 'MARK_SCHMITT', 150, 75)
    mark.part('D16', 'Neuronic:BAV199', 180, 110, {'1': 'GND', '2': 'DVDD_3V3', '3': 'MARK_SCHMITT'})
    mark.text('D15 blocks back-feed into DVDD from J17.1; R75 47k + D16 bound J17.2 faults (review b F-03).', 18, 135)
    mark.part('U8', 'Neuronic:SN74LVC1G17_DBV', 215, 75, {'1': None, '2': 'MARK_SCHMITT', '3': 'GND', '4': 'MARK_OUT', '5': 'DVDD_3V3'})
    rc(mark, 'C71', 'DVDD_3V3', 'GND', 215, 115, kind='C')
    rc(mark, 'R76', 'MARK_OUT', 'GPIO1_U1', 290, 65)
    rc(mark, 'R77', 'MARK_OUT', 'GPIO1_U6', 290, 95)
    mark.text('TEST POINTS (bare pads, not in BOM)', 18, 150, 1.5)
    for i, (ref, net) in enumerate([('TP1', 'GND'), ('TP2', 'ADS_CLK'), ('TP3', 'ADS_DRDY1_N'),
                                    ('TP4', 'ADS_DRDY2_N'), ('TP5', 'AVDD_5V'), ('TP6', 'DVDD_3V3')]):
        mark.part(ref, 'Connector:TestPoint', 40 + i * 55, 175, {'1': net})

    for s in SHEETS.values(): s.save(s is root)
    return PARTS


# ---------------------------------------------------------------------------
# Placement (Milestone 3). Coordinates in mm, KiCad page frame. Board outline
# x 50-140, y 51-193 (90 x 142 mm). U1 sits where A0.5 placed it; its local
# cluster reuses the A0.5 offsets, and U6 repeats them 70 mm lower.
# ---------------------------------------------------------------------------
OUTLINE = (50.0, 51.0, 140.0, 193.0)
U1_XY = (100.0, 92.0)
U6_XY = (100.0, 162.0)
JACK_X = 67.026
JACK_PITCH = 10.0
# top to bottom: BIAS, CH6..CH1 (U1 pin order), REF, CH12..CH7 (U6 pin order)
JACK_ORDER = ['BIAS'] + [f'CH{c}' for c in range(6, 0, -1)] + ['REF'] + [f'CH{c}' for c in range(12, 6, -1)]
JACK_Y0 = 57.0

# A0.5 offsets of the decoupling and pull-down cluster relative to U1 (read
# from hardware/kicad/neuronic.kicad_pcb at 2cc0529); suffix-free keys.
ADC_CLUSTER = {
    24: (4.0, 12.7, 270), 25: (6.2, 6.7, 0), 26: (0.0, -9.0, 180), 27: (0.0, -11.2, 180),
    28: (0.75, 12.0, 270), 29: (1.5, 8.4, 0), 30: (-1.85, 8.8, 270), 31: (-3.9, 8.4, 270),
    32: (-3.9, 12.0, 270), 33: (-6.2, 10.2, 270), 34: (-4.0, -7.8, 180), 35: (-3.5, -10.5, 180),
    36: (3.5, -8.3, 0), 37: (10.0, -14.0, 0), 38: (10.0, -11.0, 0), 39: (8.6, -3.75, 0),
    40: (4.5, -11.2, 90), 41: (10.0, -7.5, 0), 42: (-1.0, 16.2, 0),
}


def jack_y(label): return JACK_Y0 + JACK_ORDER.index(label) * JACK_PITCH


def placement():
    fixed = {}
    ux, uy = U1_XY; vx, vy = U6_XY
    fixed['U1'] = (ux, uy, 0); fixed['U6'] = (vx, vy, 0)
    for k, (dx, dy, r) in ADC_CLUSTER.items():
        fixed[f'C{k}'] = (ux + dx, uy + dy, r)
        fixed[f'C{k + 100}'] = (vx + dx, vy + dy, r)
    # input chains: R pair on the jack row; D and C in a 4 mm column beside the ADC
    for ch in range(1, 13):
        refs = channel_refs(ch)
        y = jack_y(f'CH{ch}')
        fixed[refs['j']] = (JACK_X, y, 0)
        fixed[refs['ra']] = (71.0, y, 0); fixed[refs['rb']] = (75.0, y, 0)
        idx, cy = (ch - 1, uy) if ch <= 6 else (ch - 7, vy)
        dcy = cy + 13.0 - 4.0 * idx
        fixed[refs['d']] = (83.5, dcy, 0); fixed[refs['c']] = (89.0, dcy, 0)
    yr = jack_y('REF')
    fixed['J9'] = (JACK_X, yr, 0); fixed['R17'] = (71.0, yr, 0); fixed['R18'] = (75.0, yr, 0)
    fixed['D9'] = (83.5, yr, 0); fixed['C9'] = (89.0, yr, 0); fixed['C15'] = (89.0, yr + 2.6, 0)
    yb = jack_y('BIAS')
    fixed['J10'] = (JACK_X, yb, 0); fixed['R22'] = (71.0, yb, 0); fixed['R21'] = (75.0, yb, 0)
    fixed['R20'] = (93.0, 81.0, 0); fixed['C10'] = (93.0, 78.0, 0); fixed['R58'] = (93.0, 75.0, 0)
    # power entry and regulators: A0.5 positions
    fixed.update({'J12': (126, 65, 0), 'F1': (121, 60, 0), 'D10': (112, 60, 0), 'SW1': (104, 60, 0),
                  'U2': (110, 71, 0), 'U3': (124, 71, 0), 'C20': (106, 70, 90), 'C21': (114, 70, 90),
                  'C22': (120, 70, 90), 'C23': (128, 72, 90), 'R50': (116.5, 70, 90), 'R51': (130.5, 72, 90),
                  'R52': (116.5, 74.2, 270), 'R53': (119.5, 76.0, 0)})
    # U1 control pull-downs (A0.5 positions) and U6 copies
    for ref, (x, y, r) in {'R30': (109.5, 94, 0), 'R31': (109.5, 96.5, 0), 'R32': (110.2, 99.8, 0),
                           'R33': (110.2, 102.3, 0), 'R34': (109.5, 106, 0), 'R35': (109.5, 108.4, 0),
                           'R36': (107, 82, 90), 'R37': (114, 112, 0), 'R38': (119, 112, 0),
                           'R39': (124, 112, 0), 'R40': (129, 112, 0)}.items():
        fixed[ref] = (x, y, r)
    fixed['R72'] = (107.0, 78.5, 90)
    fixed['R54'] = (109.5, 91.4, 0)
    fixed['R130'] = (vx + 9.5, vy + 2.0, 0); fixed['R55'] = (vx + 9.5, vy - 0.6, 0)
    fixed['R136'] = (vx + 7.0, vy - 10.0, 90)
    for k, x in [(137, 114), (138, 119), (139, 124), (140, 129)]:
        fixed[f'R{k}'] = (x, vy + 20.0, 0)
    # host interface: U4/U5 at A0.5 positions; U7 below; J11 shifted 2 mm right
    fixed.update({'U4': (120, 88, 180), 'U5': (120, 103, 180), 'U7': (120, 119, 180),
                  'C43': (125, 90, 90), 'C44': (125, 105, 90), 'C47': (125, 121, 90),
                  'C45': (115, 90, 90), 'C46': (115, 105, 90), 'C48': (115, 121, 90),
                  'R41': (114, 87.3, 0), 'R42': (114, 85.1, 0), 'R43': (114, 82.9, 0),
                  'R44': (114, 102.3, 0), 'R45': (114, 100.1, 0), 'R46': (114, 97.9, 0),
                  'R47': (126.7, 87.35, 0), 'R48': (126.7, 102.35, 0), 'R49': (127, 108, 0),
                  'R141': (114, 118.3, 0), 'R147': (126.7, 118.35, 0),
                  'R56': (131.0, 115.5, 0), 'R57': (131.0, 118.0, 0), 'J11': (133, 88, 0)})
    # clock between the ADCs
    fixed.update({'Y1': (112.0, 133.0, 0), 'C70': (112.0, 129.0, 0), 'R70': (117.5, 134.0, 90),
                  'R71': (120.5, 134.0, 90)})
    # marker on the right edge between the clusters
    fixed.update({'J17': (130.0, 150.0, 0), 'R73': (124.5, 144.5, 0), 'D15': (129.5, 144.5, 0),
                  'R74': (124.5, 153.5, 0), 'R75': (124.5, 156.0, 0), 'D16': (119.5, 156.0, 0),
                  'U8': (119.0, 150.0, 0), 'C71': (119.0, 146.0, 0),
                  'R76': (113.5, 147.0, 0), 'R77': (113.5, 153.0, 0)})
    for i in range(6):
        fixed[f'TP{i + 1}'] = (136.0, 122.0 + 4.0 * i, 0)
    return fixed


HOLES = [(87.0, 56.5), (136.0, 55.0), (136.0, 189.0), (90.0, 189.0)]


def apply_placement():
    fixed = placement()
    missing = [p['ref'] for p in PARTS if p['ref'] not in fixed]
    if missing: raise ValueError(f'No placement for {missing}')
    for p in PARTS:
        x, y, r = fixed[p['ref']]; p['xy'] = (x, y); p['rot'] = r


def bundle_libraries():
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from make_footprints import widen_silk
    used = sorted({p['fp'].split(':')[1] for p in PARTS} | {'MountingHole_2.7mm_M2.5'})
    pretty = OUT / 'Neuronic.pretty'; pretty.mkdir(exist_ok=True)
    origins = {}
    for path in DATA.glob('footprints/*.pretty/*.kicad_mod'):
        if path.stem in used: origins[path.stem] = path
    for path in (ROOT / 'hardware/kicad/Neuronic.pretty').glob('*.kicad_mod'):   # A0.5, read only
        if path.stem in used: origins[path.stem] = path
    for path in (A06 / 'footprints').glob('*.kicad_mod'):
        if path.stem in used: origins[path.stem] = path
    for name in used:
        if name not in origins: raise FileNotFoundError(name)
        # Copied with silkscreen strokes raised to the 0.15 mm legend minimum (review L-05).
        (pretty / f'{name}.kicad_mod').write_text(widen_silk(origins[name].read_text(encoding='utf-8')),
                                                 encoding='utf-8', newline='\n')
    libraries = sorted({key.split(':')[0] for key in LIB})
    for library in libraries:
        syms = '\n'.join(v.replace(f'(symbol "{library}:', '(symbol "', 1) for k, v in LIB.items() if k.startswith(library + ':'))
        (OUT / f'{library}.kicad_sym').write_text(f'(kicad_symbol_lib (version 20241209) (generator kicad_symbol_editor)\n{syms}\n)\n', encoding='utf-8', newline='\n')
    (OUT / 'sym-lib-table').write_text('(sym_lib_table\n' + ''.join(f'(lib (name "{lib}")(type "KiCad")(uri "${{KIPRJMOD}}/{lib}.kicad_sym")(options "")(descr "Project symbol subset"))\n' for lib in libraries) + ')\n', encoding='utf-8', newline='\n')
    (OUT / 'fp-lib-table').write_text('(fp_lib_table (lib (name "Neuronic")(type "KiCad")(uri "${KIPRJMOD}/Neuronic.pretty")(options "")(descr "Bundled footprints: A0.5 copies, A0.6 additions, KiCad library"))\n)\n', encoding='utf-8', newline='\n')
    lic = A06 / 'licenses'; lic.mkdir(exist_ok=True)
    for path in (ROOT / 'hardware/licenses').glob('*'):
        if path.is_file(): shutil.copyfile(path, lic / path.name)


def save_project():
    base = json.loads((ROOT / 'hardware/kicad/neuronic.kicad_pro').read_text(encoding='utf-8'))   # A0.5 rules, read only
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
                               ['VBAT*', 'AVDD_5V', 'DVDD_3V3', 'HOST_3V3', 'GND']]
    target.write_text(json.dumps(pro, indent=2) + '\n', encoding='utf-8', newline='\n')


def save_bom():
    d = A06 / 'bom'; d.mkdir(exist_ok=True)
    with (d / 'bom-a06-review.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['Reference', 'Value', 'Footprint', 'Proposed_MPN', 'DNP', 'In_BOM', 'Review_notes'])
        for p in sorted(PARTS, key=lambda p: (re.sub(r'\d', '', p['ref']), int(re.sub(r'\D', '', p['ref'])))):
            w.writerow([p['ref'], p['value'], p['fp'], p['mpn'] or 'no part', 'yes' if p['dnp'] else 'no',
                        'yes' if p['in_bom'] else 'no', p['note']])
    (A06 / 'design-a06.json').write_text(json.dumps({'revision': REVISION, 'parts': PARTS, 'ads_pin_names': PIN_NAMES,
                                                     'outline': OUTLINE, 'holes': HOLES, 'jack_order': JACK_ORDER},
                                                    indent=2) + '\n', encoding='utf-8', newline='\n')


def board():
    import pcbnew as k
    import xml.etree.ElementTree as ET
    with tempfile.TemporaryDirectory() as temporary:
        netfile = Path(temporary) / 'net.xml'
        subprocess.run([KICAD_CLI, 'sch', 'export', 'netlist', '--format', 'kicadxml', '-o', str(netfile),
                        str(OUT / f'{PROJECT}.kicad_sch')], check=True)
        pin_nets = {(node.attrib['ref'], node.attrib['pin']): net.attrib['name']
                    for net in ET.parse(netfile).findall('nets/net') for node in net.findall('node')}
    b = k.BOARD(); b.SetCopperLayerCount(4)
    tb = b.GetTitleBlock(); tb.SetTitle('Neuronic A0.6: two ADS1299-6, 12 EEG channels')
    tb.SetRevision(REVISION); tb.SetDate(DATE); tb.SetComment(0, 'Bench prototype. No body connection.')
    b.SetTitleBlock(tb)
    nets = {}
    for name in sorted(set(pin_nets.values())):
        net = k.NETINFO_ITEM(b, name); b.Add(net); nets[name] = net
    for p in PARTS:
        fp = k.FootprintLoad(str(OUT / 'Neuronic.pretty'), p['fp'].split(':')[1])
        if fp is None: raise ValueError(p['fp'])
        fp.SetReference(p['ref']); fp.SetValue(p['value'])
        fp.SetFPID(k.LIB_ID('Neuronic', p['fp'].split(':')[1]))
        fp.SetPath(k.KIID_PATH(instance_path(p['sheet']) + '/' + p['uuid']))
        fp.SetPosition(k.VECTOR2I(k.FromMM(p['xy'][0]), k.FromMM(p['xy'][1])))
        fp.SetOrientationDegrees(p['rot'])
        for pad in fp.Pads():
            net = pin_nets.get((p['ref'], pad.GetNumber()))
            if net: pad.SetNet(nets[net])
        attrs = fp.GetAttributes()
        if p['dnp']: attrs |= k.FP_DNP
        if not p['in_bom']: attrs |= k.FP_EXCLUDE_FROM_BOM | k.FP_EXCLUDE_FROM_POS_FILES
        fp.SetAttributes(attrs)
        fp.SetField('Candidate_MPN', p['mpn'])
        field = fp.GetField('Candidate_MPN')
        if field: field.SetVisible(False)
        b.Add(fp)
        # Silkscreen text meets JLCPCB's 1.0 mm height / 0.15 mm stroke; F.Fab text stays 0.8 mm.
        fp.Reference().SetTextSize(k.VECTOR2I(k.FromMM(1.0), k.FromMM(1.0)))
        fp.Reference().SetTextThickness(k.FromMM(0.15))
        fp.Value().SetVisible(False)
        # As on A0.5: small passive references live on F.Fab (assembly drawing);
        # ICs, connectors, the oscillator and test points keep silkscreen references.
        if re.match(r'^(R|C|D)\d', p['ref']) and p['ref'] != 'D10':
            fp.Reference().SetLayer(k.F_Fab)
            fp.Reference().SetTextSize(k.VECTOR2I(k.FromMM(0.8), k.FromMM(0.8)))
            fp.Reference().SetTextThickness(k.FromMM(0.12))
        if p['ref'] in REF_TEXT:
            fp.Reference().SetPosition(k.VECTOR2I(k.FromMM(REF_TEXT[p['ref']][0]), k.FromMM(REF_TEXT[p['ref']][1])))
    x0, y0, x1, y1 = OUTLINE
    for a, c in [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]:
        s = k.PCB_SHAPE(); s.SetShape(k.SHAPE_T_SEGMENT); s.SetLayer(k.Edge_Cuts); s.SetWidth(k.FromMM(0.05))
        s.SetStart(k.VECTOR2I(k.FromMM(a[0]), k.FromMM(a[1]))); s.SetEnd(k.VECTOR2I(k.FromMM(c[0]), k.FromMM(c[1]))); b.Add(s)
    labels = [('NEURONIC A0.6 / BENCH ONLY', (114, 186), 1.2), ('NO BODY CONNECTION', (114, 189.5), 1.0),
              ('12CH + REF + BIAS', (114, 184.4), 0.9), ('J11 KEY 2', (133, 84.6), 0.8),
              ('J12 1+ 2-', (129.2, 59.3), 0.8), ('J17 MARKER', (133.5, 155.2), 0.8),
              ('BENCH ONLY', (133.5, 156.5), 0.8)]
    for label in JACK_ORDER:
        labels.append((label, (73.0, jack_y(label) - 2.4), 0.8))
    for txt, xy, size in labels:
        t = k.PCB_TEXT(b); t.SetText(txt); t.SetPosition(k.VECTOR2I(k.FromMM(xy[0]), k.FromMM(xy[1])))
        size = max(size, 1.0)
        t.SetTextSize(k.VECTOR2I(k.FromMM(size), k.FromMM(size))); t.SetTextThickness(k.FromMM(0.15)); t.SetLayer(k.F_SilkS); b.Add(t)
    for num, xy in enumerate(HOLES):
        fp = k.FootprintLoad(str(OUT / 'Neuronic.pretty'), 'MountingHole_2.7mm_M2.5'); fp.SetReference(f'H{num + 1}'); fp.SetValue('M2.5')
        fp.SetFPID(k.LIB_ID('Neuronic', 'MountingHole_2.7mm_M2.5')); fp.SetPosition(k.VECTOR2I(k.FromMM(xy[0]), k.FromMM(xy[1])))
        fp.Reference().SetVisible(False); fp.Value().SetVisible(False)
        fp.SetLocalClearance(k.FromMM(0.5))  # keep plane copper 0.5 mm from the NPTH wall
        fp.SetAttributes(k.FP_BOARD_ONLY | k.FP_EXCLUDE_FROM_BOM | k.FP_EXCLUDE_FROM_POS_FILES); b.Add(fp)
    # In1.Cu: solid GND plane, never signal tracks (AGENTS.md). Marked as a power
    # layer so the Specctra export keeps the autorouter off it. Pours start at
    # x = 69 mm, behind the raw contact terminals, as on A0.5.
    b.SetLayerType(k.In1_Cu, k.LT_POWER)
    add_zone(k, b, nets['GND'], k.In1_Cu, priority=0)
    # In2.Cu carries signals (as on A0.5) with a GND pour filling the rest.
    add_zone(k, b, nets['GND'], k.In2_Cu, priority=0)
    b.BuildConnectivity()
    k.SaveBoard(str(OUT / f'{PROJECT}.kicad_pcb'), b)
    k.LoadBoard(str(OUT / f'{PROJECT}.kicad_pcb'))
    print(f'PCB saved and reloaded by KiCad {k.GetBuildVersion()}: unrouted placement checkpoint.')


POUR = (69.0, 51.6, 139.4, 192.4)
# Reference text moved off neighbouring copper and silkscreen (absolute board mm).
REF_TEXT = {'U3': (124.0, 74.0), 'Y1': (112.0, 136.6)}


def add_zone(k, b, net, layer, priority=0):
    z = k.ZONE(b)
    z.SetLayer(layer); z.SetNet(net); z.SetAssignedPriority(priority)
    x0, y0, x1, y1 = POUR
    outline = z.Outline(); outline.NewOutline()
    for x, y in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]:
        outline.Append(k.FromMM(x), k.FromMM(y))
    z.SetLocalClearance(k.FromMM(0.25)); z.SetMinThickness(k.FromMM(0.2))
    z.SetPadConnection(k.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(k.FromMM(0.5)); z.SetThermalReliefSpokeWidth(k.FromMM(0.5))
    z.SetIslandRemovalMode(k.ISLAND_REMOVAL_MODE_ALWAYS)
    b.Add(z)
    return z


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--board', action='store_true'); parser.add_argument('--overwrite', action='store_true')
    args = parser.parse_args()
    if (OUT / f'{PROJECT}.kicad_sch').exists() and not args.overwrite:
        parser.error('Existing design: commit edits first and explicitly pass --overwrite.')
    pcb = OUT / f'{PROJECT}.kicad_pcb'
    if args.board and pcb.exists():
        import pcbnew as k
        existing = k.LoadBoard(str(pcb))
        if len(existing.GetTracks()) or existing.GetAreaCount():
            parser.error('Refusing to replace a PCB containing tracks, vias or zones. Edit that PCB in KiCad.')
    initialize(); make_design(); apply_placement(); bundle_libraries(); save_project(); save_bom()
    if args.board: board()
    print(f'Generated {len(PARTS)} components, {len(SHEETS)} schematic sheets and BOM at {OUT}')


if __name__ == '__main__':
    main()
