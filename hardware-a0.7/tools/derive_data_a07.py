#!/usr/bin/env python3
"""One-time derivation of the A0.7 design data (prompt M2 step 1, "Data").

Reads the A0.6 data read-only (hardware-a0.6/design-a06.json, parts-a06.json) and writes
hardware-a0.7/design-a07.json (topology, schematic placement, variants) and
hardware-a0.7/parts-a07.json (the parts catalog). It applies architecture sections 2-10 and the
M1 changes C-03..C-08: one ADC, no U6 side; the stack sheet with J18/J19, CS links, slot straps,
supervisors and the STACK_PG interlock; the buffered reference; the A0.7 marker and host header.

After the first run the JSON files are the source: edit them and regenerate with
generate_a07.py. This script refuses to overwrite them, so it is kept only as the audit trail
of what changed from A0.6.

Usage:  python hardware-a0.7/tools/derive_data_a07.py
"""
import json
import sys
from pathlib import Path

A07 = Path(__file__).resolve().parents[1]
ROOT = A07.parent
A06 = ROOT / 'hardware-a0.6'
sys.path.insert(0, str(A07 / 'tools'))
from ads_pin_table_a07 import A07_NETS  # noqa: E402  (Appendix A, the netlist reference)

DESIGN = A07 / 'design-a07.json'
CATALOG = A07 / 'parts-a07.json'

SHEETS = [
    ('neuronic_a07', '01 - ADS1299-6 module: ADC, clock, defaults and host header', 1),
    ('inputs', '02 - CH1-CH6 inputs, REF chain and REF buffer', 2),
    ('power', '03 - Battery, regulators, decoupling, bias, VREFP clamp', 3),
    ('interface', '04 - Power-off protected host interface (base only)', 4),
    ('marker', '05 - Flicker marker (base only) and test points', 5),
    ('stack', '06 - Stack connectors, chip select, slot straps, power-good interlock', 6),
]

PARTS = []
TEXTS = []
FLAGS = []


def add(ref, lib, nets, sheet, x, y, variant='ALL', rot=0):
    if any(p['ref'] == ref for p in PARTS):
        raise ValueError(f'duplicate {ref}')
    PARTS.append(dict(ref=ref, lib=lib, nets=nets, sheet=sheet, sch=[x, y, rot], variant=variant))


def rc(ref, a, b, sheet, x, y, variant='ALL', kind='R'):
    add(ref, f'Device:{kind}', {'1': a, '2': b}, sheet, x, y, variant)


def text(sheet, t, x, y, size=1.27):
    TEXTS.append(dict(sheet=sheet, text=t, xy=[x, y], size=size))


def grid_rc(rows, sheet, x0, y0, cols=7, dx=52, dy=24, kind='R'):
    for i, row in enumerate(rows):
        ref, a, b, variant = (row + ('ALL',))[:4]
        k = 'C' if ref.startswith('C') else kind
        rc(ref, a, b, sheet, x0 + (i % cols) * dx, y0 + (i // cols) * dy, variant, kind=k)


# ---------------------------------------------------------------------------------------------
# 01 root: ADC, clock, defaults, host header
# ---------------------------------------------------------------------------------------------
R = 'neuronic_a07'
text(R, 'NEURONIC / A0.7 STACKABLE MODULE - one ADS1299-6, 6 channels per board, up to 3 boards', 20, 12, 2)
text(R, 'Every board has the same copper. The Variant field says what is fitted: ALL, BASE (slot 1, top of the stack), DNP, or a SLOT list (R80-R84).', 20, 56)
text(R, 'Cascaded SPI: shared SCLK/DIN/DOUT and one CS per board (TI Figure 70a). IN7/IN8 (pins 1-4) tied to AVDD (SBAS499C p.6 note 2). INxN = REF_MOD.', 20, 61)
u1 = {str(p): net for p, (net, _note) in A07_NETS.items()}
add('U1', 'Neuronic:ADS1299-6PAG', u1, R, 95, 125)
text(R, 'U1: base runs the bias amplifier; expansions keep it powered down (CONFIG3 0xE8) with BIASOUT/BIASINV floating.', 40, 176)
add('J11', 'Connector_Generic:Conn_02x07_Odd_Even', {
    '1': 'GND', '2': None, '3': 'HOST_SPI_SCLK', '4': 'HOST_SPI_MOSI', '5': 'HOST_SPI_MISO',
    '6': 'HOST_ADS_CS1_N', '7': 'HOST_ADS_DRDY_N', '8': 'HOST_ADS_RESET_N', '9': 'HOST_ADS_START',
    '10': 'HOST_ADS_PWDN_N', '11': 'HOST_3V3', '12': 'IF_EN', '13': 'HOST_ADS_CS2_N',
    '14': 'HOST_ADS_CS3_N'}, R, 340, 82, 'BASE')
text(R, 'J11 2x7 (base only): pins 1-13 as A0.6; pin 14 is now CS3 (host -> board), was DRDY2.', 300, 105)
text(R, 'Pin 2 keyed: pad isolated, post removed, cavity blocked. A0.7 J11 contract: interface-a07.json (M7).', 300, 110)
add('Y1', 'Neuronic:SIT8008_OE', {'1': 'STACK_PG', '2': 'GND', '3': 'Y1_OUT', '4': 'DVDD_3V3'}, R, 340, 140, 'BASE')
text(R, 'Y1 OE = STACK_PG: the clock runs only while every AVDD, the DVDD and VBAT are good (architecture 5).', 300, 155)
text(R, 'Fallback: omit Y1/R70, fit R72 on the base -> U1 internal clock; architecture 6.6.', 300, 160)
grid_rc([
    ('R30', 'ADS_CS1_N', 'GND', 'BASE'), ('R130', 'ADS_CS2_N', 'GND', 'BASE'), ('R89', 'ADS_CS3_N', 'GND', 'BASE'),
    ('R31', 'ADS_RESET_N', 'GND', 'BASE'), ('R32', 'ADS_PWDN_N', 'GND', 'BASE'), ('R33', 'ADS_START', 'GND', 'BASE'),
    ('R34', 'SPI_SCLK', 'GND', 'BASE'), ('R35', 'SPI_MOSI', 'GND', 'BASE'), ('R70', 'Y1_OUT', 'ADS_CLK', 'BASE'),
    ('R71', 'ADS_CLK', 'GND', 'BASE'), ('C70', 'DVDD_3V3', 'GND', 'BASE'),
    ('R36', 'CLKSEL', 'GND'), ('R72', 'CLKSEL', 'DVDD_3V3', 'DNP'), ('R37', 'GPIO1_MARK', 'GND'),
    ('R39', 'GPIO3_SLOT', 'GND'), ('R40', 'GPIO4_SLOT', 'GND'), ('R54', 'ADS_DOUT', 'SPI_MISO'),
], R, 30, 200)
text(R, 'Base defaults (SBAS499C 11.1): CS1-CS3 low through 2.7k (R30, R130, R89; architecture 4.2), RESET, PWDN, START, SCLK, MOSI low through 10k.', 20, 276)
text(R, 'R54 1k limits DOUT contention if two CS are low. Firmware never asserts two CS together. R70 is the ADS_CLK source resistor (100R start value).', 20, 281)

# ---------------------------------------------------------------------------------------------
# 02 inputs: six channels, REF chain (base), REF buffer (base), module REF network (all)
# ---------------------------------------------------------------------------------------------
I = 'inputs'
text(I, 'INPUT NETWORKS: P1 36619 touchproof jacks at 10.0 mm pitch (plug fit V-07 pending)', 18, 16, 1.8)
text(I, 'Each contact: 2 x 100k 0.1% then 470pF C0G 1% and BAV199 to AVDD/GND (A0.5 chain). Bounded bench faults only; no body use.', 18, 24)
for ch in range(1, 7):
    y = 45 + (ch - 1) * 28
    text(I, f'CH{ch} (module-local; slot CH{ch}/{ch + 6}/{ch + 12})', 18, y - 6)
    add(f'J{ch}', 'Connector_Generic:Conn_01x01', {'1': f'CONTACT_{ch}'}, I, 40, y, rot=180)
    add(f'R{2 * ch - 1}', 'Device:R', {'1': f'CONTACT_{ch}', '2': f'INPUT_RMID_{ch}'}, I, 85, y, rot=90)
    add(f'R{2 * ch}', 'Device:R', {'1': f'INPUT_RMID_{ch}', '2': f'EEG{ch}'}, I, 140, y, rot=90)
    rc(f'C{ch}', f'EEG{ch}', 'GND', I, 190, y)
    add(f'D{ch}', 'Neuronic:BAV199', {'1': 'GND', '2': 'AVDD_5V', '3': f'EEG{ch}'}, I, 235, y)
y = 45 + 6 * 28
text(I, 'REFERENCE CHAIN (base only): identical to a channel, then the U11 buffer', 18, y - 6)
add('J9', 'Connector_Generic:Conn_01x01', {'1': 'CONTACT_REF'}, I, 40, y, 'BASE', rot=180)
add('R17', 'Device:R', {'1': 'CONTACT_REF', '2': 'INPUT_RMID_REF'}, I, 85, y, 'BASE', rot=90)
add('R18', 'Device:R', {'1': 'INPUT_RMID_REF', '2': 'REF_FILTERED'}, I, 140, y, 'BASE', rot=90)
rc('C9', 'REF_FILTERED', 'GND', I, 190, y, 'BASE', kind='C')
add('D9', 'Neuronic:BAV199', {'1': 'GND', '2': 'AVDD_5V', '3': 'REF_FILTERED'}, I, 235, y, 'BASE')
rc('C15', 'REF_FILTERED', 'GND', I, 275, y, 'BASE', kind='C')
add('U11', 'Neuronic:OPA376_DBV', {'1': 'REF_BUF_DRV', '2': 'GND', '3': 'REF_FILTERED', '4': 'REF_BUF_DRV',
                                   '5': 'AVDD_5V'}, I, 330, 70, 'BASE')
rc('C91', 'AVDD_5V', 'GND', I, 375, 70, 'BASE', kind='C')
add('R96', 'Device:R', {'1': 'REF_BUF_DRV', '2': 'REF_BUF'}, I, 330, 100, 'BASE', rot=90)
add('R98', 'Device:R', {'1': 'REF_FILTERED', '2': 'REF_BUF'}, I, 330, 125, 'DNP', rot=90)
add('R97', 'Device:R', {'1': 'REF_BUF', '2': 'REF_MOD'}, I, 330, 160, rot=90)
rc('C90', 'REF_MOD', 'GND', I, 375, 160, kind='C')
text(I, 'U11 OPA376 unity-gain buffer (base): REF_FILTERED -> R96 100R 1206 -> REF_BUF (J19.3). R98 0R DNP bypasses the buffer (fallback, 6.6).', 270, 40)
text(I, 'Every module: REF_BUF -> R97 10k 0.1% -> REF_MOD, C90 470pF C0G 1% -> the six INxN pins (5.95 us, independent of N).', 270, 185)
text(I, 'C9 430pF 1% + C15 = 445.7 pF nominal (13 pF U11 input, 5 pF copper assumed). C15 is fitted at first assembly with the M4 value (review S-05).', 18, 262)
text(I, 'REF_FILTERED has no test point (200k node). REF_BUF has TP7. On expansions J9, R17, R18, C9, C15, D9, U11, R96 are not fitted.', 18, 267)

# ---------------------------------------------------------------------------------------------
# 03 power: battery (base), regulators, decoupling, bias (base), D17/D19
# ---------------------------------------------------------------------------------------------
P = 'power'
text(P, 'BENCH POWER: 6 x AA (7.2-10.2 V) on the base -> VBAT (J18.1-2) -> every module. AVDD local per module, DVDD from the base (J18.5-6).', 18, 17, 1.8)
text(P, 'F1 MF-MSMF020/33X-2: hot air or hotplate only, never an iron (Bourns p.13). Two 499R AVDD bleeds per module keep the power-off injection bound.', 18, 25)
add('J12', 'Connector_Generic:Conn_01x02', {'1': 'VBAT_RAW', '2': 'GND'}, P, 40, 48, 'BASE')
add('F1', 'Device:Polyfuse', {'1': 'VBAT_RAW', '2': 'VBAT_FUSED'}, P, 100, 48, 'BASE')
add('D10', 'Device:D_Schottky', {'2': 'VBAT_FUSED', '1': 'VBAT_DIODE'}, P, 162, 48, 'BASE')
add('SW1', 'Switch:SW_SPST', {'1': 'VBAT_DIODE', '2': 'VBAT'}, P, 220, 48, 'BASE')
FLAGS.append(dict(sheet=P, net='VBAT', xy=[330, 48]))
FLAGS.append(dict(sheet=P, net='GND', xy=[365, 48]))
add('U2', 'Neuronic:TPS7A24_FIXED', {'1': 'VBAT', '2': 'GND', '3': 'VBAT', '4': 'GND', '5': 'AVDD_5V'}, P, 95, 86)
add('U3', 'Neuronic:TPS7A24_FIXED', {'1': 'VBAT', '2': 'GND', '3': 'VBAT', '4': 'GND', '5': 'DVDD_3V3'}, P, 250, 86, 'BASE')
grid_rc([('R50', 'AVDD_5V', 'GND'), ('R52', 'AVDD_5V', 'GND'), ('R51', 'DVDD_3V3', 'GND', 'BASE')], P, 320, 76, cols=3, dx=25)
bypass = [('C20', 'VBAT'), ('C21', 'AVDD_5V'), ('C22', 'VBAT', 'BASE'), ('C23', 'DVDD_3V3'),
          ('C24', 'VCAP1'), ('C25', 'VCAP2'), ('C26', 'VCAP3'), ('C27', 'VCAP3'), ('C28', 'VCAP4'),
          ('C29', 'VREFP'), ('C42', 'VREFP'), ('C30', 'VREFP')]
bypass += [(f'C{31 + j}', 'AVDD_5V') for j in range(6)]
bypass += [('C37', 'AVDD_5V'), ('C38', 'AVDD_5V'), ('C39', 'DVDD_3V3'), ('C40', 'DVDD_3V3'), ('C41', 'DVDD_3V3')]
for j, row in enumerate(bypass):
    ref, net, variant = (row + ('ALL',))[:3]
    rc(ref, net, 'GND', P, 30 + (j % 8) * 48, 118 + (j // 8) * 24, variant,
       kind='C_Polarized' if ref == 'C24' else 'C')
text(P, 'U1 decoupling C24-C42 per SBAS499C Figure 77. C20/C21 regulator caps on every module; C22 (U3 input) base only; C23 4.7uF DVDD on every module.', 18, 108)
add('D17', 'Neuronic:BAT54_SOT23', {'1': 'VREFP', '2': None, '3': 'AVDD_5V'}, P, 60, 205)
add('D19', 'Neuronic:BAT54_SOT23', {'1': 'AVDD_5V', '2': None, '3': 'VBAT'}, P, 140, 205, 'DNP')
text(P, 'D17 BAT54 VREFP -> AVDD fitted on every module (C-07): VREFP > AVDD + 0.3 V at every power-off. D19 AVDD -> VBAT DNP (TPS7A24 Fig 8-1; P-03 decides).', 18, 195)
text(P, 'Bias (base only): BIASOUT -> R20 1M || C10 1.5nF -> BIASINV; BIASOUT -> R21 -> R22 (499k each) -> J10. R58 0R DNP joins BIASINV to J19.11 (all or none).', 18, 236)
grid_rc([('R20', 'BIASOUT', 'BIASINV', 'BASE'), ('C10', 'BIASOUT', 'BIASINV', 'BASE'),
         ('R21', 'BIASOUT', 'BIAS_LIMIT_MID', 'BASE'), ('R22', 'BIAS_LIMIT_MID', 'CONTACT_BIAS', 'BASE'),
         ('R58', 'BIASINV', 'BIASINV_OPT', 'DNP')], P, 40, 255, cols=6, dx=50)
add('J10', 'Connector_Generic:Conn_01x01', {'1': 'CONTACT_BIAS'}, P, 300, 255, 'BASE')
text(P, 'Bias is not protective earth. Bias and lead-off stay disabled by default.', 18, 282)

# ---------------------------------------------------------------------------------------------
# 04 interface (base only): three TXU0304, source resistors, host-side pulls
# ---------------------------------------------------------------------------------------------
F = 'interface'
text(F, 'A0.7 POWER-OFF BUFFERING (base only) - SHARED GROUND, NOT GALVANIC ISOLATION', 18, 18, 1.8)
text(F, 'J11.11 = host 3V3 (VCCA). J11.12 = IF_EN, default low (R49). U4/U5 as A0.6; U7 carries CS2 (A1->B1) and CS3 (A2->B2).', 18, 26)
text(F, 'Every signal driven onto the stack leaves through a 100R source resistor within 3 mm of the driver (architecture 4.4): R41-R46, R141, R142.', 18, 33)
for j, (ref, host, afe) in enumerate([
        ('U4', ['SPI_SCLK', 'SPI_MOSI', 'ADS_CS1_N', 'SPI_MISO'], ['SPI_SCLK', 'SPI_MOSI', 'ADS_CS1_N', 'SPI_MISO']),
        ('U5', ['ADS_RESET_N', 'ADS_START', 'ADS_PWDN_N', 'ADS_DRDY_N'], ['ADS_RESET_N', 'ADS_START', 'ADS_PWDN_N', 'ADS_DRDY_N'])]):
    add(ref, 'Neuronic:TXU0304_PW', {
        '1': 'HOST_3V3', '2': 'HOST_' + host[0], '3': 'HOST_' + host[1], '4': 'HOST_' + host[2],
        '5': 'BUF_HOST_' + host[3], '6': None, '7': 'GND', '8': 'IF_EN', '9': None,
        '10': afe[3], '11': 'BUF_' + afe[2], '12': 'BUF_' + afe[1], '13': 'BUF_' + afe[0], '14': 'DVDD_3V3'},
        F, 80 + 130 * j, 85, 'BASE')
    for i, net in enumerate(afe[:3]):
        rc(f'R{41 + j * 3 + i}', 'BUF_' + net, net, F, 40 + 60 * i, 150 + j * 25, 'BASE')
    rc(f'R{47 + j}', 'BUF_HOST_' + host[3], 'HOST_' + host[3], F, 220 + 60 * j, 150 + j * 25, 'BASE')
add('U7', 'Neuronic:TXU0304_PW', {
    '1': 'HOST_3V3', '2': 'HOST_ADS_CS2_N', '3': 'HOST_ADS_CS3_N', '4': 'GND', '5': None,
    '6': None, '7': 'GND', '8': 'IF_EN', '9': None, '10': 'GND', '11': None, '12': 'BUF_ADS_CS3_N',
    '13': 'BUF_ADS_CS2_N', '14': 'DVDD_3V3'}, F, 340, 85, 'BASE')
grid_rc([('R141', 'BUF_ADS_CS2_N', 'ADS_CS2_N', 'BASE'), ('R142', 'BUF_ADS_CS3_N', 'ADS_CS3_N', 'BASE'),
         ('R49', 'IF_EN', 'GND', 'BASE'), ('R56', 'HOST_ADS_CS1_N', 'HOST_3V3', 'BASE'),
         ('R57', 'HOST_ADS_CS2_N', 'HOST_3V3', 'BASE'), ('R90', 'HOST_ADS_CS3_N', 'HOST_3V3', 'BASE')],
        F, 40, 205, cols=6, dx=60)
grid_rc([('C43', 'HOST_3V3', 'GND', 'BASE'), ('C44', 'HOST_3V3', 'GND', 'BASE'), ('C47', 'HOST_3V3', 'GND', 'BASE'),
         ('C45', 'DVDD_3V3', 'GND', 'BASE'), ('C46', 'DVDD_3V3', 'GND', 'BASE'), ('C48', 'DVDD_3V3', 'GND', 'BASE')],
        F, 40, 240, cols=6, dx=60)
FLAGS.append(dict(sheet=F, net='HOST_3V3', xy=[30, 70]))
text(F, 'U7: A3 and B4 (unused inputs) tied to GND (TXU0304 SCES935A p.6 note 3); A4Y and B3Y (unused outputs) open.', 18, 265)
text(F, 'R90 10k holds host-side CS3 high against the P4 45k internal pull-down (2.70 V; review A-06). R56/R57 100k hold CS1/CS2 high.', 18, 270)
text(F, 'No USB or grounded instruments during any body-connected use. No body use approved for this prototype.', 18, 278)

# ---------------------------------------------------------------------------------------------
# 05 marker (base) and test points (every module)
# ---------------------------------------------------------------------------------------------
M = 'marker'
text(M, 'FLICKER MARKER (BENCH ONLY, base): phototransistor collector on J17.1, emitter on J17.2; lit = 0 (active low)', 18, 18, 1.8)
text(M, 'Shared EEG ground, not isolated: never connect J17 while electrodes are on a person. Silkscreen "J17 MARKER BENCH ONLY".', 18, 26)
text(M, 'U8 -> R95 100R -> MARK (J18.12) -> each module R76 1k -> GPIO1; the level appears in every status word (SBAS499C 9.4.4).', 18, 33)
add('J17', 'Connector_Generic:Conn_01x02', {'1': 'MARK_IN', '2': 'GND'}, M, 40, 70, 'BASE')
add('D15', 'Neuronic:BAT54_SOT23', {'1': 'DVDD_3V3', '2': None, '3': 'MARK_PU'}, M, 100, 50, 'BASE')
grid_rc([('R74', 'MARK_PU', 'MARK_IN', 'BASE'), ('R75', 'MARK_IN', 'MARK_SCHMITT', 'BASE')], M, 100, 90, cols=2, dx=50)
add('D16', 'Neuronic:BAV199', {'1': 'GND', '2': 'DVDD_3V3', '3': 'MARK_SCHMITT'}, M, 180, 110, 'BASE')
add('U8', 'Neuronic:SN74LVC1G17_DBV', {'1': None, '2': 'MARK_SCHMITT', '3': 'GND', '4': 'MARK_OUT', '5': 'DVDD_3V3'},
    M, 215, 75, 'BASE')
rc('C71', 'DVDD_3V3', 'GND', M, 215, 115, 'BASE', kind='C')
rc('R95', 'MARK_OUT', 'MARK', M, 270, 65, 'BASE')
rc('R76', 'MARK', 'GPIO1_MARK', M, 320, 65)
text(M, 'Pull-up DVDD -> D15 -> R74 47k -> MARK_IN; R75 47k + D16 bound J17.1 faults to +/-0.21 V on DVDD with the board off (architecture 9).', 18, 135)
text(M, 'TEST POINTS on every module (bare pads, not in BOM): GND, CLK, DRDY, AVDD, DVDD, REF_BUF, PG_LOCAL, STACK_PG', 18, 150, 1.5)
for i, (ref, net) in enumerate([('TP1', 'GND'), ('TP2', 'ADS_CLK'), ('TP3', 'ADS_DRDY_N'), ('TP5', 'AVDD_5V'),
                                ('TP6', 'DVDD_3V3'), ('TP7', 'REF_BUF'), ('TP8', 'PG_LOCAL'), ('TP9', 'STACK_PG')]):
    add(ref, 'Connector:TestPoint', {'1': net}, M, 40 + i * 45, 175)

# ---------------------------------------------------------------------------------------------
# 06 stack: J18, J19, CS links, slot straps, supervisors and the STACK_PG interlock
# ---------------------------------------------------------------------------------------------
S = 'stack'
J18 = {'1': 'VBAT', '2': 'VBAT', '3': 'GND', '4': 'GND', '5': 'DVDD_3V3', '6': 'DVDD_3V3', '7': 'GND',
       '8': 'STACK_PG', '9': 'ADS_START', '10': 'ADS_RESET_N', '11': 'ADS_PWDN_N', '12': 'MARK',
       '13': 'ADS_CS1_N', '14': 'ADS_CS2_N', '15': 'ADS_CS3_N', '16': 'SPI_MISO', '17': 'SPI_MOSI',
       '18': 'GND', '19': 'GND', '20': 'SPI_SCLK', '21': 'GND', '22': 'GND', '23': 'ADS_CLK', '24': 'GND'}
J19 = {'1': 'GND', '2': 'GND', '3': 'REF_BUF', '4': 'GND', '5': 'GND', '6': 'GND', '7': 'GND', '8': 'GND',
       '9': 'GND', '10': 'GND', '11': 'BIASINV_OPT', '12': 'GND'}
text(S, 'STACK (every board): Samtec ESQ-112-13-G-D (J18) and ESQ-106-13-G-D (J19); pin maps = architecture 3.2. Stack only with power off.', 18, 16, 1.8)
text(S, 'Board gap 12.0 mm set by M3 x 12 mm standoffs (C-04). Base on top. Slot table: slot 1 R80 + R83; slot 2 R81 + R84; slot 3 R82 + R83 + R84.', 18, 24)
add('J18', 'Connector_Generic:Conn_02x12_Odd_Even', J18, S, 60, 110)
add('J19', 'Connector_Generic:Conn_02x06_Odd_Even', J19, S, 60, 215)
grid_rc([('R80', 'ADS_CS1_N', 'ADS_CS_LOCAL_N', ['SLOT1']), ('R81', 'ADS_CS2_N', 'ADS_CS_LOCAL_N', ['SLOT2']),
         ('R82', 'ADS_CS3_N', 'ADS_CS_LOCAL_N', ['SLOT3']), ('R86', 'ADS_CS_LOCAL_N', 'DVDD_3V3'),
         ('R83', 'DVDD_3V3', 'GPIO3_SLOT', ['SLOT1', 'SLOT3']), ('R84', 'DVDD_3V3', 'GPIO4_SLOT', ['SLOT2', 'SLOT3']),
         ('R88', 'ADS_DRDY_N', 'DVDD_3V3')], S, 140, 55, cols=4, dx=55)
text(S, 'CS link: fit exactly one of R80/R81/R82. R86 47k keeps an unconfigured module deselected (C-05). Straps: GPIO4 GPIO3 = slot code.', 140, 40)
add('U9', 'Neuronic:TPS3702_DDC', {'1': 'PG_LOCAL', '2': 'GND', '3': 'AVDD_5V', '4': 'DVDD_3V3', '5': 'DVDD_3V3',
                                   '6': 'PG_LOCAL'}, S, 170, 150)
grid_rc([('C92', 'DVDD_3V3', 'GND'), ('R87', 'PG_LOCAL', 'DVDD_3V3'), ('R85', 'PG_LOCAL', 'GPIO2_PG')],
        S, 220, 140, cols=3, dx=45)
add('D18', 'Neuronic:BAT54_SOT23', {'1': 'STACK_PG', '2': None, '3': 'PG_LOCAL'}, S, 360, 150)
text(S, 'U9 TPS3702CX50 window (every module, C-03): SENSE = AVDD, SET = DVDD (+/-4 %): UV 4.757-4.843 V, OV 5.153-5.247 V; UV and OV open drain to PG_LOCAL.', 140, 120)
text(S, 'D18 BAT54: anode STACK_PG, cathode PG_LOCAL. Any module stops the clock; one module cannot pull another module PG_LOCAL low.', 140, 175)
add('U10', 'Neuronic:TPS3808_DBV', {'1': 'STACK_PG', '2': 'GND', '3': None, '4': None, '5': 'DVDD_3V3',
                                    '6': 'DVDD_3V3'}, S, 170, 225, 'BASE')
add('U12', 'Neuronic:TPS3808_DBV', {'1': 'STACK_PG', '2': 'GND', '3': None, '4': None, '5': 'VBAT_SENSE',
                                    '6': 'DVDD_3V3'}, S, 260, 225, 'BASE')
grid_rc([('R92', 'STACK_PG', 'DVDD_3V3', 'BASE'), ('R99', 'VBAT', 'VBAT_SENSE', 'BASE'),
         ('R100', 'VBAT_SENSE', 'GND', 'BASE'), ('C93', 'DVDD_3V3', 'GND', 'BASE')], S, 320, 215, cols=2, dx=45)
text(S, 'Base only: U10 TPS3808G33 on DVDD and U12 TPS3808G01 on VBAT (R99 121k / R100 10k 0.1 %: trip 5.19-5.42 V, C-08); CT open (12-28 ms), MR open.', 18, 262)
text(S, 'R92 10k pulls STACK_PG (J18.8) up to DVDD on the base. STACK_PG low <= 0.57 V against Y1 OE VIL 0.99 V (calculator 9).', 18, 268)

# ---------------------------------------------------------------------------------------------
# Catalog
# ---------------------------------------------------------------------------------------------
A06G = json.loads((A06 / 'parts-a06.json').read_text(encoding='utf-8'))['groups']


def from06(mpn):
    g = next((g for g in A06G if g['mpn'] == mpn), None)
    if g is None:
        raise KeyError(mpn)
    return g


def group(refs, mpn=None, *, base=None, value=None, footprint=None, manufacturer=None, specification=None,
          source=None, origin=None, review=None, **extra):
    src = from06(base or mpn) if (base or (mpn and any(g['mpn'] == mpn for g in A06G))) else {}
    g = dict(references=refs, mpn=mpn if mpn is not None else src.get('mpn', ''),
             manufacturer=manufacturer or src.get('manufacturer', ''),
             value=value or src.get('value', ''), footprint=footprint or src.get('footprint', ''),
             specification=specification or src.get('specification', ''), source=source or src.get('source', ''),
             origin=origin or ('A0.6' if src and not value and not footprint else 'new' if not src else 'changed'),
             review=review if review is not None else src.get('review', ''))
    for k in ('substitute',):
        if k in src and k not in extra:
            g[k] = src[k]
    g.update(extra)
    return g


TI = 'Texas Instruments'
GROUPS = [
    group(['U1'], 'ADS1299-6PAG', review='Pin map = architecture Appendix A (A07_NETS). Pins 1-4 (IN7/IN8) tied to AVDD.'),
    group(['U2'], 'TPS7A2450DBVR', review='AVDD regulator on every module. Pin 1 IN, 2 GND, 3 EN tied to IN, 4 NC tied GND, 5 OUT.'),
    group(['U3'], 'TPS7A2433DBVR', review='DVDD regulator, base only; feeds every module through J18.5-6.'),
    group(['U4', 'U5', 'U7'], 'TXU0304PWR', review='Base only. A host side (HOST_3V3), B AFE side (DVDD). U7: CS2 A1->B1, CS3 A2->B2; A3 and B4 to GND.'),
    group(['U8'], 'SN74LVC1G17DBVR', review='Base only. Marker Schmitt buffer; output through R95 100R to the MARK bus.'),
    group(['Y1'], 'SIT8008BI-33-33E-2.048000', review='Base only. Pin 1 OE = STACK_PG (low = output high impedance), 2 GND, 3 OUT, 4 VDD.'),
    group(['U9'], 'TPS3702CX50DDCR', manufacturer=TI, value='TPS3702CX50DDCR', footprint='Neuronic:SOT-23-6',
          specification='Window voltage supervisor, 4.80/5.20 V (SET high, +/-4 %), +/-0.9 % accuracy, open-drain UV and OV, SOT-23-THIN (DDC)',
          source='https://www.ti.com/lit/ds/symlink/tps3702.pdf', origin='new',
          review='C-03. DDC pins 1 UV, 2 GND, 3 SENSE, 4 SET, 5 VDD, 6 OV (SBVS251A pin table). KiCad SOT-23-6 land pattern; the pad-map check confirms numbering.'),
    group(['U10'], 'TPS3808G33DBVR', manufacturer=TI, value='TPS3808G33DBVR', footprint='Neuronic:SOT-23-6',
          specification='Voltage supervisor, 3.3 V nominal (G33), open-drain RESET, CT delay, DBV SOT-23-6',
          source='https://www.ti.com/lit/ds/symlink/tps3808.pdf', origin='new',
          review='Base only. DVDD supervisor. DBV pins 1 RESET, 2 GND, 3 MR, 4 CT, 5 SENSE, 6 VDD (SBVS050N section 5). CT open: 12-28 ms.'),
    group(['U12'], 'TPS3808G01DBVR', manufacturer=TI, value='TPS3808G01DBVR', footprint='Neuronic:SOT-23-6',
          specification='Voltage supervisor, adjustable (G01, 0.405 V SENSE threshold), open-drain RESET, DBV SOT-23-6',
          source='https://www.ti.com/lit/ds/symlink/tps3808.pdf', origin='new',
          review='Base only. VBAT supervisor through R99/R100. DBV pins as U10.'),
    group(['U11'], 'OPA376AIDBVR', manufacturer=TI, value='OPA376AIDBVR', footprint='Neuronic:SOT-23-5',
          specification='Low-noise rail-to-rail CMOS op amp, 5.5 MHz, DBV SOT-23-5',
          source='https://www.ti.com/lit/ds/symlink/opa376.pdf', origin='new',
          review='Base only. REF buffer, unity gain. DBV pins 1 OUT, 2 V-, 3 +IN, 4 -IN, 5 V+ (SBOS406G p.3).',
          substitute='OPA388IDBVR (same DBV pinout, zero-crossover; pre-approved alternate)'),
    group(['D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'D9', 'D16'], 'BAV199,215',
          review='Pin 1 anode to GND, pin 2 cathode to AVDD (DVDD for D16), pin 3 the protected node. D9 and D16 base only.'),
    group(['D10'], 'SS14-E3/61T', review='Base only. Battery reverse-polarity diode.'),
    group(['D15', 'D17', 'D18'], 'BAT54,215',
          review='SOT-23: 1 anode, 2 NC, 3 cathode. D15 marker pull-up (base). D17 VREFP -> AVDD, every module (C-07). D18 STACK_PG -> PG_LOCAL, every module.'),
    group(['D19'], 'BAT54,215', value='BAT54 DNP', dnp=True,
          review='DNP footprint (C-07, review S-02): AVDD (anode) -> VBAT (cathode), TPS7A24 reverse-current clamp per SBVS386 Figure 8-1. P-03 decides.'),
    group(['F1'], 'MF-MSMF020/33X-2', base='MF-MSMF014-2', value='200mA_HOLD', manufacturer='Bourns',
          specification='PTC resettable fuse, 0.20 A hold, 0.40 A trip, 33 V, R1max 5.0 ohm, 1812',
          source='https://www.bourns.com/docs/Product-Datasheets/mf-msmf.pdf', origin='changed',
          review='Base only (C-01). Hot air or hotplate only; Bourns: hand soldering not recommended (p.13).'),
    group(['J1', 'J2', 'J3', 'J4', 'J5', 'J6', 'J9', 'J10'], '8R003661901F',
          review='Right-angle touchproof jack. J9 (REF) and J10 (BIAS) base only.'),
    group(['J11'], '61301421121', review='Base only. 2x7 shrouded header; pin 2 keyed. Pin 14 = HOST_ADS_CS3_N (A0.7).'),
    group(['J12'], 'B2B-XH-A(LF)(SN)', review='Base only. Battery: pin 1 positive, pin 2 ground. JST hole 1.0 mm for 2 circuits (V-05).'),
    group(['J17'], 'B2B-XH-A(LF)(SN)', value='MARKER_BENCH_ONLY',
          review='Base only. Two-wire marker: pin 1 MARK_IN (collector), pin 2 GND (emitter). Hole 1.0 mm (V-05). Bench only.'),
    group(['J18'], 'ESQ-112-13-G-D', manufacturer='Samtec', value='ESQ-112-13-G-D',
          footprint='Neuronic:Samtec_ESQ-112-13-G-D_2x12_P2.54mm',
          specification='Elevated socket strip, 2x12, 2.54 mm, lead style -13 (tail 7.37 mm, body 11.05 mm), gold, stack-through',
          source='https://suddendocs.samtec.com/catalog_english/esq_th.pdf', origin='new',
          review='Every board. Pin map = architecture 3.2. Hand-solder process unqualified until the V-08 coupon passes (review C-04).'),
    group(['J19'], 'ESQ-106-13-G-D', manufacturer='Samtec', value='ESQ-106-13-G-D',
          footprint='Neuronic:Samtec_ESQ-106-13-G-D_2x06_P2.54mm',
          specification='Elevated socket strip, 2x6, 2.54 mm, lead style -13, gold, stack-through',
          source='https://suddendocs.samtec.com/catalog_english/esq_th.pdf', origin='new',
          review='Every board. Pin map = architecture 3.2 (REF_BUF on pin 3, BIASINV_OPT on pin 11, the rest GND).'),
    group(['SW1'], '61300211121', review='Base only. Power switch jumper/header as A0.6.'),
    group(['R1', 'R2', 'R3', 'R4', 'R5', 'R6', 'R7', 'R8', 'R9', 'R10', 'R11', 'R12', 'R17', 'R18'], 'RT0805BRD07100KL',
          review='0.1 % input chain. R17/R18 (REF chain) base only.'),
    group(['R97', 'R100'], 'RT0805BRD0710KL', manufacturer='Yageo', value='10k 0.1%', footprint='Neuronic:R_0805_2012Metric',
          specification='Thin film resistor, 10 kohm, 0.1 %, 25 ppm/K, 0805', origin='new',
          source='https://www.yageo.com/upload/media/product/productsearch/datasheet/rchip/PYu-RT_1-to-0.01_RoHS_L_12.pdf',
          review='R97 REF_BUF -> REF_MOD on every module. R100 VBAT divider bottom (base).'),
    group(['R99'], 'RT0805BRD07121KL', manufacturer='Yageo', value='121k 0.1%', footprint='Neuronic:R_0805_2012Metric',
          specification='Thin film resistor, 121 kohm, 0.1 %, 25 ppm/K, 0805', origin='new',
          source='https://www.yageo.com/upload/media/product/productsearch/datasheet/rchip/PYu-RT_1-to-0.01_RoHS_L_12.pdf',
          review='Base only. VBAT divider top (C-08): U12 trips at VBAT 5.19-5.42 V.'),
    group(['R96'], 'RC1206FR-07100RL', manufacturer='Yageo', value='100R 1206', footprint='Neuronic:R_1206_3216Metric',
          specification='Thick film resistor, 100 ohm, 1 %, 0.25 W, 1206', origin='new',
          source='https://www.yageo.com/upload/media/product/productsearch/datasheet/rchip/PYu-RC_Group_51_RoHS_L_12.pdf',
          review='Base only. U11 output -> REF_BUF; 0.25 W survives an unlimited 47 mA bus short (B-07).'),
    group(['C1', 'C2', 'C3', 'C4', 'C5', 'C6', 'C90'], 'C0805C471F5GACTU',
          review='470 pF C0G 1 %. C90 on REF_MOD, every module (same part as the channels).'),
    group(['C9'], 'C0805C431F5GACTU', manufacturer='KEMET', value='430pF C0G', footprint='Neuronic:C_0805_2012Metric',
          specification='MLCC 430 pF, 1 %, C0G, 50 V, 0805', origin='new',
          source='https://search.kemet.com/component-edge/download/specsheet/C0805C431F5GACTU.pdf',
          review='Base only. REF node delay compensation (architecture 6.2): C9 + C15 = 445.7 pF nominal.'),
    group(['C15'], 'C0805C150J5GACTU', base='C0805C100J5GACTU', value='15pF C0G (M4)', manufacturer='KEMET',
          specification='MLCC C0G 50 V 0805, value set in M4 from the routed stray', origin='changed',
          review='Base only, fitted at first assembly (review S-05). 15 pF is the pre-route placeholder; M4 recomputes it and the bench nulls it with a +/-5 pF trim range.'),
    group(['C10'], 'C0805C152J5GACTU', review='Base only. Bias feedback.'),
    group(['R20'], 'RC0805FR-071ML', review='Base only. Bias feedback.'),
    group(['R21', 'R22'], 'RC0805FR-07499KL', review='Base only. Bias electrode current limit.'),
    group(['R80', 'R81', 'R82'], 'RC0805JR-070RL', base='RC0805JR-070RL', value='0R link',
          review='CS link: fit exactly one per board (slot 1 R80, slot 2 R81, slot 3 R82).', origin='changed'),
    group(['R58', 'R98'], 'RC0805JR-070RL', value='0R DNP', dnp=True, origin='changed',
          review='DNP. R58 BIASINV -> BIASINV_OPT (all boards or none, review S-08). R98 REF buffer bypass (fallback, architecture 6.6).'),
    group(['R31', 'R32', 'R33', 'R34', 'R35', 'R36', 'R39', 'R40', 'R49', 'R87', 'R90', 'R92'], 'RC0805FR-0710KL',
          review='R31-R35 bus defaults (base; R32 back to 10k, architecture 4.3). R36 CLKSEL, R39/R40 slot pull-downs, R87 PG_LOCAL pull-up (all). R49 IF_EN, R90 CS3 A-side pull-up, R92 STACK_PG pull-up (base).'),
    group(['R72'], 'RC0805FR-0710KL', value='10k DNP', dnp=True, review='DNP: internal-oscillator fallback (CLKSEL to DVDD).'),
    group(['R30', 'R130', 'R89'], 'RC0805FR-072K7L', base='RC0805FR-0710KL', value='2.7k', manufacturer='Yageo',
          specification='Thick film resistor, 2.7 kohm, 1 %, 0805', origin='changed',
          review='Base only. CS1-CS3 bus pull-downs (C-05): CS <= 0.57 V at power-up even with three duplicate links.'),
    group(['R37', 'R56', 'R57', 'R71', 'R88'], 'RC0805FR-07100KL',
          review='R37 GPIO1 pull-down and R88 DRDY pull-up (all). R56/R57 host-side CS1/CS2 pull-ups, R71 CLK hold-low (base).'),
    group(['R41', 'R42', 'R43', 'R44', 'R45', 'R46', 'R141', 'R142', 'R95', 'R70'], 'RC0805FR-07100RL',
          base='RC0805FR-0733RL', value='100R', specification='Thick film resistor, 100 ohm, 1 %, 0805', origin='changed',
          review='Base only. Source resistors within 3 mm of the driver (architecture 4.4, check 22); 100R is provisional, P-04 tunes it.'),
    group(['R47', 'R48'], 'RC0805FR-0733RL', review='Base only. Host-side series resistors (MISO, DRDY).'),
    group(['R50', 'R52'], 'RC0805FR-07499RL', review='Two AVDD bleeds per module, each with its own vias.'),
    group(['R51', 'R54', 'R76', 'R83', 'R84', 'R85'], 'RC0805FR-071KL',
          review='R51 DVDD bleed (base). R54 DOUT, R76 GPIO1, R85 PG_LOCAL -> GPIO2 (all). R83/R84 slot straps per slot table.'),
    group(['R74', 'R75', 'R86'], 'RC0805FR-0747KL',
          review='R74/R75 marker (base). R86 CS pin pull-up on every module (C-05).'),
    group(['C20', 'C21', 'C22', 'C23'], 'C0805C475K3RACTU',
          review='C20 U2 input, C21 U2 output, C23 DVDD at J18 (all). C22 U3 input (base).'),
    group(['C24'], 'T491B107M006AT', review='VCAP1.'),
    group(['C25', 'C26', 'C28', 'C31', 'C32', 'C33', 'C34', 'C35', 'C36', 'C39', 'C40'], 'C0805C105K3RACTU'),
    group(['C27', 'C30', 'C38', 'C41', 'C43', 'C44', 'C45', 'C46', 'C47', 'C48', 'C70', 'C71', 'C91', 'C92', 'C93'],
          'C0805C104K5RACTU',
          review='C91 U11 V+, C92 U9 VDD (all), C93 U10/U12 VDD (base); C43-C48, C70, C71 base only.'),
    group(['C37'], 'C0805C106K3PACTU'),
    group(['C29', 'C42'], 'C1210C226K3RACTU'),
    group(['TP1', 'TP2', 'TP3', 'TP5', 'TP6', 'TP7', 'TP8', 'TP9'], '', base=None, value='TP',
          footprint='Neuronic:TestPoint_Pad_D1.5mm', manufacturer='', specification='Bare probe pad, not a purchased part',
          source='', origin='A0.6', review='Every module: GND, CLK, DRDY, AVDD, DVDD, REF_BUF, PG_LOCAL, STACK_PG.', no_part=True),
]


def main():
    if DESIGN.exists() or CATALOG.exists():
        sys.exit('design-a07.json or parts-a07.json exists: edit the JSON instead (this script is the audit trail).')
    refs = [p['ref'] for p in PARTS]
    cat = [r for g in GROUPS for r in g['references']]
    dup = sorted({r for r in cat if cat.count(r) > 1})
    if dup or set(refs) != set(cat):
        sys.exit(f'catalog mismatch: duplicates {dup}, missing {sorted(set(refs) - set(cat))}, '
                 f'extra {sorted(set(cat) - set(refs))}')
    design = {
        'revision': 'A0.7',
        'note': 'Topology, schematic placement and assembly variants. Values, footprints and MPNs come from '
                'parts-a07.json. Edit this file and regenerate with tools/generate_a07.py; never hand-edit sheets.',
        'variants': {'ALL': 'every board', 'BASE': 'base (slot 1) only; DNP on expansions',
                     'DNP': 'not fitted on any board', 'SLOT1/SLOT2/SLOT3': 'fitted on the listed slots only'},
        'sheets': [dict(name=n, title=t, page=pg) for n, t, pg in SHEETS],
        'texts': TEXTS, 'flags': FLAGS, 'parts': PARTS,
    }
    DESIGN.write_text(json.dumps(design, indent=1, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
    catalog = {
        'revision': 'A0.7',
        'purpose': 'Candidate parts for the A0.7 stackable ADS1299-6 module. Not an order release: recheck live '
                   'stock, price and MPN suffixes at checkout. origin: A0.6 (group carried unchanged), changed, or new.',
        'groups': GROUPS,
    }
    CATALOG.write_text(json.dumps(catalog, indent=1, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
    n_var = {}
    for p in PARTS:
        k = p['variant'] if isinstance(p['variant'], str) else 'SLOT'
        n_var[k] = n_var.get(k, 0) + 1
    print(f'design-a07.json: {len(PARTS)} parts on {len(SHEETS)} sheets {n_var}; parts-a07.json: {len(GROUPS)} groups')


if __name__ == '__main__':
    main()
