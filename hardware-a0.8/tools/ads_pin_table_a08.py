#!/usr/bin/env python3
"""ADS1299-6 64-pin reference table for A0.8 (prompt M1 step 2, architecture Appendix A).

TI_PINS was typed from the TI SBAS499C "Pin Functions" table, pp.6-7 (SHA-256 9ef66738...).
The script checks it against the A0.6 `ads_pin_names` (hardware-a0.6/design-a06.json, read only)
and prints the Markdown appendix with the A0.8 net on every module. The M2 netlist check imports
A08_NETS from here, so the appendix and the check cannot drift apart.

Usage:  python hardware-a0.8/tools/ads_pin_table_a08.py [--markdown]
Exit status 1 if any of the 64 names differs from A0.6.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# pin: (TI name, TI type, datasheet page)
TI_PINS = {
    1: ('IN8N', 'Analog input (ADS1299 only)', 6), 2: ('IN8P', 'Analog input (ADS1299 only)', 6),
    3: ('IN7N', 'Analog input (ADS1299 only)', 6), 4: ('IN7P', 'Analog input (ADS1299 only)', 6),
    5: ('IN6N', 'Analog input', 6), 6: ('IN6P', 'Analog input', 6),
    7: ('IN5N', 'Analog input', 6), 8: ('IN5P', 'Analog input', 6),
    9: ('IN4N', 'Analog input', 6), 10: ('IN4P', 'Analog input', 6),
    11: ('IN3N', 'Analog input', 6), 12: ('IN3P', 'Analog input', 6),
    13: ('IN2N', 'Analog input', 6), 14: ('IN2P', 'Analog input', 6),
    15: ('IN1N', 'Analog input', 6), 16: ('IN1P', 'Analog input', 6),
    17: ('SRB1', 'Analog input/output', 6), 18: ('SRB2', 'Analog input/output', 6),
    19: ('AVDD', 'Supply', 6), 20: ('AVSS', 'Supply', 6), 21: ('AVDD', 'Supply', 6),
    22: ('AVDD', 'Supply', 6), 23: ('AVSS', 'Supply', 6),
    24: ('VREFP', 'Analog input/output', 7), 25: ('VREFN', 'Analog input', 7),
    26: ('VCAP4', 'Analog output', 7), 27: ('NC', 'No connection', 6),
    28: ('VCAP1', 'Analog output', 7), 29: ('NC', 'No connection', 6),
    30: ('VCAP2', 'Analog output', 7), 31: ('RESV1', 'Digital input', 6),
    32: ('AVSS', 'Supply', 6), 33: ('DGND', 'Supply', 6), 34: ('DIN', 'Digital input', 6),
    35: ('~{PWDN}', 'Digital input', 7), 36: ('~{RESET}', 'Digital input', 6),
    37: ('CLK', 'Digital input', 6), 38: ('START', 'Digital input', 7),
    39: ('~{CS}', 'Digital input', 6), 40: ('SCLK', 'Digital input', 6),
    41: ('DAISY_IN', 'Digital input', 6), 42: ('GPIO1', 'Digital input/output', 6),
    43: ('DOUT', 'Digital output', 6), 44: ('GPIO2', 'Digital input/output', 6),
    45: ('GPIO3', 'Digital input/output', 6), 46: ('GPIO4', 'Digital input/output', 6),
    47: ('~{DRDY}', 'Digital output', 6), 48: ('DVDD', 'Supply', 6), 49: ('DGND', 'Supply', 6),
    50: ('DVDD', 'Supply', 6), 51: ('DGND', 'Supply', 6), 52: ('CLKSEL', 'Digital input', 6),
    53: ('AVSS1', 'Supply', 6), 54: ('AVDD1', 'Supply', 6), 55: ('VCAP3', 'Analog output', 7),
    56: ('AVDD', 'Supply', 6), 57: ('AVSS', 'Supply', 6),
    58: ('AVSS', 'Supply (charge-pump ground)', 6), 59: ('AVDD', 'Supply (charge-pump supply)', 6),
    60: ('BIASREF', 'Analog input', 6), 61: ('BIASINV', 'Analog input/output', 6),
    62: ('BIASIN', 'Analog input', 6), 63: ('BIASOUT', 'Analog output', 6),
    64: ('RESERVED', 'Analog output, leave open', 6),
}

# pin: (A0.8 net on every module, base/expansion note). None = no connection.
A08_NETS = {
    1: ('AVDD_5V', 'unused -6 input, tied to AVDD (p.6 note 2; A0.6 §A2)'),
    2: ('AVDD_5V', 'as pin 1'), 3: ('AVDD_5V', 'as pin 1'), 4: ('AVDD_5V', 'as pin 1'),
    5: ('REF_MOD', 'CH6 negative: module reference node (R97, C90)'), 6: ('EEG6', 'CH6 (slot CH6/12/18)'),
    7: ('REF_MOD', 'CH5 negative'), 8: ('EEG5', 'CH5'),
    9: ('REF_MOD', 'CH4 negative'), 10: ('EEG4', 'CH4'),
    11: ('REF_MOD', 'CH3 negative'), 12: ('EEG3', 'CH3'),
    13: ('REF_MOD', 'CH2 negative'), 14: ('EEG2', 'CH2'),
    15: ('REF_MOD', 'CH1 negative'), 16: ('EEG1', 'CH1 (slot CH1/7/13)'),
    17: (None, 'SRB1 unused (MISC1 = 0x00)'), 18: (None, 'SRB2 unused (CHnSET SRB2 = 0)'),
    19: ('AVDD_5V', ''), 20: ('GND', ''), 21: ('AVDD_5V', ''), 22: ('AVDD_5V', ''), 23: ('GND', ''),
    24: ('VREFP', 'local VREFP decoupling; D17 BAT54 to AVDD, fitted (§16 C-07)'), 25: ('GND', 'VREFN'),
    26: ('VCAP4', ''), 27: (None, ''), 28: ('VCAP1', ''), 29: (None, ''), 30: ('VCAP2', ''),
    31: ('GND', 'RESV1 to DGND (p.6)'), 32: ('GND', ''), 33: ('GND', ''),
    34: ('ADC_MOSI', 'U14 channel 1 from J18.17'),
    35: ('ADC_PWDN_N', 'U14 channel 2 from J18.11'),
    36: ('ADC_RESET_N', 'U14 channel 3 from J18.10'),
    37: ('ADC_CLK', 'U14 channel 4 from J18.23'),
    38: ('ADC_START', 'U14 channel 5 from J18.9'),
    39: ('ADC_CS_N', 'U14 channel 6 from the slot CS link, R86 local pull-up'),
    40: ('ADC_SCLK', 'U14 channel 7 from J18.20'), 41: ('GND', 'DAISY_IN to DGND'),
    42: ('GPIO1_MARK', 'R76 from U14 channel 8, R37 to GND'),
    43: ('ADS_DOUT', 'U15 drives R54 1 k to J18.16 when local CS is low'),
    44: ('GPIO2_PG', 'R85 1 k from PG_LOCAL'),
    45: ('GPIO3_SLOT', 'R39 10 k to GND; R83 1 k to DVDD fitted for a 1'),
    46: ('GPIO4_SLOT', 'R40 10 k to GND; R84 1 k to DVDD fitted for a 1'),
    47: ('ADS_DRDY_N', 'R88 100 k to DVDD, test point; base only: to the host buffer'),
    48: ('DVDD_3V3', ''), 49: ('GND', ''), 50: ('DVDD_3V3', ''), 51: ('GND', ''),
    52: ('CLKSEL', '10 k to GND; R72 (DNP) to DVDD'), 53: ('GND', 'AVSS1'), 54: ('AVDD_5V', 'AVDD1'),
    55: ('VCAP3', ''), 56: ('AVDD_5V', ''), 57: ('GND', ''), 58: ('GND', 'charge-pump AVSS'),
    59: ('AVDD_5V', 'charge-pump AVDD'), 60: (None, 'BIASREF internal (CONFIG3)'),
    61: ('BIASINV', 'base: R20 ∥ C10 to BIASOUT; R58 (DNP) to BIASINV_OPT (J19.11)'),
    62: ('GND', 'BIASIN to GND'),
    63: ('BIASOUT', 'base: R20 ∥ C10, R21 → R22 → J10; expansion: floats (parts not fitted)'),
    64: (None, 'reserved, open'),
}


def check():
    a06 = json.loads((ROOT / 'hardware-a0.6' / 'design-a06.json').read_text(encoding='utf-8'))
    names = {int(k): v for k, v in a06['ads_pin_names'].items()}
    bad = [p for p in range(1, 65) if names.get(p) != TI_PINS[p][0]]
    missing = [p for p in range(1, 65) if p not in A08_NETS]
    return names, bad, missing


def markdown():
    rows = ['| Pin | Name (SBAS499C) | Page | A0.8 net, every module | Base / expansion difference and notes |',
            '| ---: | --- | ---: | --- | --- |']
    for p in range(1, 65):
        name, _, page = TI_PINS[p]
        net, note = A08_NETS[p]
        rows.append(f'| {p} | {name.replace("~{", "/").replace("}", "")} | {page} | '
                    f'{"`" + net + "`" if net else "no connection"} | {note or "same on every module"} |')
    return '\n'.join(rows)


def main():
    names, bad, missing = check()
    if '--markdown' in sys.argv:
        print(markdown())
    print(f'ADS1299-6 pin table: 64 TI names (SBAS499C pp.6-7) vs A0.6 ads_pin_names: '
          f'{64 - len(bad)}/64 equal; A0.8 nets defined for {64 - len(missing)}/64 pins: '
          f'{"PASS" if not bad and not missing else "FAIL"}', file=sys.stderr)
    for p in bad:
        print(f'  pin {p}: TI {TI_PINS[p][0]} vs A0.6 {names.get(p)}', file=sys.stderr)
    return 1 if bad or missing else 0


if __name__ == '__main__':
    sys.exit(main())
