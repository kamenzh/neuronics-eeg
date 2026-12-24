#!/usr/bin/env python3
"""A0.8 netlist check (section 6 checks 16, 21 and 23 on the schematic; RC2 series damping; RC3 supply switch and SPI receiver).

Exports the schematic netlist with kicad-cli (KiCad XML) and asserts every expected connection.
Expectations come from the record, not from this file, wherever the record has a table:
  - U1, all 64 pins: A08_NETS in ads_pin_table_a08.py (= architecture Appendix A, typed from
    TI SBAS499C and cross-checked against A0.6 by the pin-table check);
  - J18 and J19 pad -> net: the two pin-map tables of architecture section 3.2 (check 16);
  - J11 pad -> net: the table of architecture section 4.6.
Lists the prompt states explicitly are asserted as exact member sets:
  - REF_FILTERED, REF_BUF, REF_MOD, BIASINV_OPT (check 21);
  - Active slot returns, local and base supervisors, and diode orientations (check 23).
Further assertions:
  - Every stack bus net reaches the ADC pin it should through U14 and ONLY through the explicitly
    allowlisted single series damping resistor on each of the eight RC2 paths (R144-R151); arbitrary
    resistors are never collapsed as wires; source side, load side, pull resistors (R86, R118-R123),
    ADS_CLK trunk members (R70, R71, TP2, J18.23), value, MPN, footprint, Device:R class, exact 2-pin
    count, non-DNP/ALL variant, and pin order are enforced fail-closed;
  - SPI_SCLK reaches U14.8 only through R152, the Schmitt buffer U24 and R153, on every board (RC3);
  - Each board has its own supply switch U23. Nothing may join VBAT to a regulator feed around it (RC3);
  - Every RC3 part has the exact value, MPN, footprint and population; J18 and J19 carry one MPN per board;
  - J17 and R113 are never fitted (RC3);
  - Each driven bus net has exactly its source resistor (section 6 check 22, netlist half);
  - Supervisor and REF buffer wiring by pin name, diode orientations, connectivity hygiene, and exact
    pin-for-pin data equivalence (design-a08.json).

Saves hardware-a0.8/validation/neuronic_a08.net.xml and netlist-checks-a08.json.
Usage:  python hardware-a0.8/tools/check_a08_netlist.py
"""
import json
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from a08_common import A08, design, export_netlist, j11_table, load_netlist, stack_pin_maps  # noqa: E402
from ads_pin_table_a08 import A08_NETS  # noqa: E402

VALID = A08 / 'validation'

# ---- exact member lists stated by the prompt (M2 step 3) -------------------------------------
REF_CHANNEL_INXN = {('U1', p) for p in ('5', '7', '9', '11', '13', '15')}
EXACT = {
    # "REF_FILTERED connects only to the second REF resistor, C9, C15, its BAV199, U11 +IN and R98."
    'REF_FILTERED': {('R18', '2'), ('C9', '1'), ('C15', '1'), ('D9', '3'), ('U11', '3'), ('R98', '1')},
    # "REF_BUF connects only to U11 through R96, J19.3, R97, R98 and its test point."
    'REF_BUF': {('U17', '3'), ('U17', '15'), ('J19', '3'), ('R98', '2'), ('TP7', '1')},
    'REF_BRANCH': {('U17', '2'), ('R97', '1')},
    'REF_DRIVE_SW': {('R96', '2'), ('U17', '14')},
    # "REF_MOD connects only to R97, C90 and the six INxN pins."
    'REF_MOD': {('R97', '2'), ('C90', '1')} | REF_CHANNEL_INXN,
    # "BIASINV_OPT connects only to J19.11 and R58."
    'BIASINV_OPT': {('J19', '11'), ('R58', '2')},
    'MODULE_OK': {('U10', '3'), ('TP9', '1'), ('U16', '2'), ('U17', '1'), ('U17', '16'), ('U21', '4'), ('R106', '1'), ('R117', '1')},
    'ROLE_IN': {('U21', '3'), ('R107', '2'), ('R114', '1'), ('R126', '1')},
    'Y1_OE': {('U10', '1'), ('Y1', '1'), ('R101', '1'), ('U7', '10')},
    'Y1_OUT': {('Y1', '3'), ('U22', '2'), ('R143', '1')},
    'CLK_DRV': {('U22', '4'), ('R70', '1')},
    'DVDD_SENSE_FAST': {('U13', '5'), ('R127', '2'), ('R128', '1'), ('R129', '2')},
    'AVDD_SENSE_FAST': {('U13', '3'), ('R102', '2'), ('R103', '1'), ('R104', '2')},
    'MON_1V25': {('U13', '2'), ('U13', '6'), ('U19', '2'), ('C106', '1')},
    'PG_LOCAL': {('U9', '1'), ('U9', '6'), ('U13', '1'), ('U13', '7'), ('U18', '2'), ('R87', '1'),
                 ('R85', '1'), ('TP8', '1'), ('R104', '1'), ('R129', '1'), ('U21', '6'), ('Q2', '1')},
    'BASE_PRESENT': {('J18', '8'), ('R92', '1'), ('R110', '1'), ('R107', '1')},
    'SLOT2_OK': {('J18', '5'), ('R113', '2'), ('R114', '2'), ('R106', '2'), ('R111', '1')},
    'DRDY2_STACK_N': {('J18', '15'), ('R82', '1'), ('R112', '1'), ('U7', '11')},
    'BUF_HOST_DRDY2_N': {('U7', '4'), ('R142', '1')},
    'HOST_ADS_DRDY2_N': {('R142', '2'), ('J11', '14')},
    'HOST_RUN_OK': {('U7', '5'), ('TP10', '1'), ('R124', '1')},
    # RC3 supply path: J12, F1, D10, SW1, VBAT bus, then one switch U23 and two separate feeds per board
    'VBAT_RAW': {('J12', '1'), ('F1', '1')},
    'VBAT_FUSED': {('F1', '2'), ('D10', '2')},
    'VBAT_DIODE': {('D10', '1'), ('SW1', '1')},
    'VBAT': {('SW1', '2'), ('J18', '1'), ('J18', '2'), ('R99', '1'), ('U23', '4'), ('R155', '1'), ('C117', '1')},
    'VBAT_SW': {('U23', '5'), ('C118', '1'), ('R159', '1'), ('R165', '1'), ('TP20', '1')},
    'U2_FEED': {('R159', '2'), ('D21', '2')},
    'U3_FEED': {('R165', '2'), ('D22', '2')},
    'EF_UV': {('U23', '3'), ('R155', '2'), ('R156', '1'), ('R157', '1'), ('C120', '1')},
    'EF_FLT_N': {('U23', '6'), ('R157', '2'), ('C120', '2')},
    'EF_SS': {('U23', '2'), ('C119', '1'), ('R166', '1')},
    'EF_ILIM': {('U23', '7'), ('R158', '1')},
    # RC3 SPI clock receiver, one per board
    'SPI_SCLK': {('J18', '20'), ('R41', '2'), ('R34', '1'), ('R152', '1')},
    'SCLK_FILT': {('R152', '2'), ('U24', '2')},
    'SCLK_BUF': {('U24', '4'), ('R153', '1')},
    'SPI_SCLK_U14': {('R153', '2'), ('U14', '8')},
    # RC3 bias amplifier feedback: C10 and R20 straight across it, the option branch only through R58
    'BIASINV': {('U1', '61'), ('C10', '2'), ('R20', '2'), ('R58', '1')},
    'BIASOUT': {('U1', '63'), ('C10', '1'), ('R20', '1'), ('R21', '1')},
    'U2_VIN': {('U2', '1'), ('C20', '1'), ('D19', '1'), ('D21', '1')},
    'U3_VIN': {('U3', '1'), ('U3', '3'), ('C22', '1'), ('D20', '1'), ('D22', '1')},
    'VBAT_SENSE': {('R99', '2'), ('R100', '1'), ('U10', '5')},
    'REF_BUF_DRV': {('U11', '1'), ('U11', '4'), ('R96', '1')},
}

# ---- RC2 explicit series-damping allowlist (exact 1 hop on each declared path only) ----------
# Arbitrary resistors are NEVER collapsed as wires. Every entry enforces:
#   - Device:R symbol, exactly 2 pins, non-DNP, Variant == 'ALL'
#   - Exact Value, Footprint, and Candidate_MPN (0805 vs 0603 kept strictly distinct)
#   - Pin 1 on source/trunk side, Pin 2 on load/branch side (distinct nets: no bypass)
#   - Exact 2-pin membership on the isolated U14 side (no extra loads, pulls, or chained R)
#   - Exact expected membership on the load/trunk side (incl. R86, R118-R123, TP11, R70, R71, TP2, J18.23)
SERIES_DAMPING = {
    'R144': dict(side='out', u14_pin='12', src_net='ADC_SCLK_DRV', dst_net='ADC_SCLK',
                 value='82R', fp='Neuronic:R_0805_2012Metric', mpn='RC0805FR-0782RL',
                 variant='ALL', far_members={('U1', '40'), ('R123', '1'), ('TP17', '1')}),
    'R145': dict(side='out', u14_pin='15', src_net='ADC_CLK_DRV', dst_net='ADC_CLK',
                 value='82R', fp='Neuronic:R_0805_2012Metric', mpn='RC0805FR-0782RL',
                 variant='ALL', far_members={('U1', '37'), ('R121', '1'), ('TP11', '1'), ('TP18', '1')}),
    'R146': dict(side='out', u14_pin='18', src_net='ADC_MOSI_DRV', dst_net='ADC_MOSI',
                 value='82R', fp='Neuronic:R_0603_1608Metric', mpn='RC0603FR-0782RL',
                 variant='ALL', far_members={('U1', '34'), ('R118', '1')}),
    'R147': dict(side='out', u14_pin='17', src_net='ADC_PWDN_N_DRV', dst_net='ADC_PWDN_N',
                 value='82R', fp='Neuronic:R_0603_1608Metric', mpn='RC0603FR-0782RL',
                 variant='ALL', far_members={('U1', '35'), ('R119', '1')}),
    'R148': dict(side='out', u14_pin='16', src_net='ADC_RESET_N_DRV', dst_net='ADC_RESET_N',
                 value='120R', fp='Neuronic:R_0603_1608Metric', mpn='RC0603FR-07120RL',
                 variant='ALL', far_members={('U1', '36'), ('R120', '1')}),
    'R149': dict(side='out', u14_pin='14', src_net='ADC_START_DRV', dst_net='ADC_START',
                 value='82R', fp='Neuronic:R_0603_1608Metric', mpn='RC0603FR-0782RL',
                 variant='ALL', far_members={('U1', '38'), ('R122', '1')}),
    'R150': dict(side='out', u14_pin='13', src_net='ADC_CS_N_DRV', dst_net='ADC_CS_N',
                 value='73R2', fp='Neuronic:R_0603_1608Metric', mpn='RC0603FR-0773R2L',
                 variant='ALL', far_members={('U1', '39'), ('U15', '1'), ('R86', '1')}),
    'R151': dict(side='in', u14_pin='5', src_net='ADS_CLK', dst_net='ADS_CLK_U14',
                 value='47R', fp='Neuronic:R_0603_1608Metric', mpn='RC0603FR-0747RL',
                 variant='ALL', far_members={('J18', '23'), ('R70', '2'), ('R71', '1'), ('TP2', '1')}),
}

# ---- RC3 parts: exact value, MPN, footprint and population. Slot order SLOT1, SLOT2, SOLO.
R0805, C0805, PAD = 'Neuronic:R_0805_2012Metric', 'Neuronic:C_0805_2012Metric', 'Neuronic:TestPoint_Pad_D1.5mm'
RC3_PARTS = {
    'U23': ('TPS25921ADR', 'TPS25921ADR', 'Neuronic:SOIC-8_3.9x4.9mm_P1.27mm', 'ALL'),      # retries; LDR latches
    'R155': ('47k', 'RC0805FR-0747KL', R0805, 'ALL'),
    'R156': ('14.3k', 'RT0805BRD0714K3L', R0805, 'ALL'),
    'R157': ('100k', 'RC0805FR-13100KL', R0805, 'ALL'),
    'R158': ('95.3k', 'RC0805FR-0795K3L', R0805, 'ALL'),
    'R159': ('3R3', 'ERJ-P08J3R3V', 'Neuronic:R_1206_3216Metric', 'ALL'),
    'R165': ('3R3', 'ERJ-P08J3R3V', 'Neuronic:R_1206_3216Metric', 'ALL'),
    'R166': ('2.4M', 'RC0805FR-072M4L', R0805, 'ALL'),
    'C117': ('1uF 25V', 'C0805C105K3RACTU', C0805, 'ALL'),
    'C118': ('220nF 50V', 'C0805C224K5RACTU', C0805, 'ALL'),
    'C119': ('47nF 50V', 'C0805C473K5RACTU', C0805, 'ALL'),
    'C120': ('4.7nF 50V C0G', 'C0805C472J5GACTU', C0805, 'ALL'),    # RC3.1: hold time of U23, ENUV to FLT, never to ground
    'R152': ('499R', 'CRCW0805499RFKEA', R0805, 'ALL'),
    'U24': ('SN74LVC1G17DBVR', 'SN74LVC1G17DBVR', 'Neuronic:SOT-23-5', 'ALL'),
    'R153': ('82R', 'RC0805FR-0782RL', R0805, 'ALL'),
    'C114': ('100nF 50V', 'C0805C104K5RACTU', C0805, 'ALL'),
    'R20': ('220k', 'RC0805FR-07220KL', R0805, 'BASE'),
    'C10': ('100pF C0G', 'C0805C101J5GACTU', C0805, 'BASE'),
    'R41': ('100R', 'RC0805FR-13100RL', R0805, 'BASE'),
    'R47': ('100R', 'RC0805FR-13100RL', R0805, 'BASE'),
    'R48': ('100R', 'RC0805FR-13100RL', R0805, 'BASE'),
    'R58': ('0R DNP', 'RC0805JR-070RL', R0805, 'DNP'),
    'R113': ('1k DNP', 'RC0805FR-071KL', R0805, 'DNP'),
    'J17': ('MARKER DNP', 'B2B-XH-A', 'Neuronic:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical', 'DNP'),
    'J12': ('EEG_SUPPLY', 'B2B-XH-A', 'Neuronic:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical', 'BASE'),
    'F1': ('200mA_HOLD', 'MF-R020', 'Neuronic:Fuse_Radial_MF-R020_P5.08mm', 'BASE'),
    'TP1': ('1 PIN', '61300111121', 'Neuronic:TestPin_1x01_P2.54mm', 'ALL'),
    'TP16': ('1 PIN', '61300111121', 'Neuronic:TestPin_1x01_P2.54mm', 'ALL'),
    'TP10': ('1 PIN', '61300111121', 'Neuronic:TestPin_1x01_P2.54mm', 'BASE'),
    'TP17': ('TP', '', PAD, 'ALL'), 'TP18': ('TP', '', PAD, 'ALL'),
    'TP20': ('TP', '', PAD, 'ALL'), 'TP21': ('TP', '', PAD, 'ALL'),
    'J18': ('SSQ-112', 'SSQ-112-03-G-D', 'Neuronic:Samtec_SSQ-112-G-D_2x12_P2.54mm', 'ALL'),
    'J19': ('SSQ-106', 'SSQ-106-03-G-D', 'Neuronic:Samtec_SSQ-106-G-D_2x06_P2.54mm', 'ALL'),
}
SLOT2_MPN = {'J18': 'SSQ-112-01-G-D', 'J19': 'SSQ-106-01-G-D'}      # expansion only; every other part has one MPN

# ---- stack bus: J18/J19 net -> ADC pin, directly or through one named part (architecture 3-4) --
# Bus net, physical U14 channel, U1 pin and exact single series link on input / output side.
BUFFERED_INPUTS = (
    ('SPI_MOSI', 1, '34', None, 'R146'),
    ('ADS_PWDN_N', 2, '35', None, 'R147'),
    ('ADS_RESET_N', 3, '36', None, 'R148'),
    ('ADS_CLK', 4, '37', 'R151', 'R145'),
    ('ADS_START', 5, '38', None, 'R149'),
    ('ADS_CS1_N', 6, '39', 'R80', 'R150'),
    ('ADS_CS2_N', 6, '39', 'R81', 'R150'),
    ('SPI_SCLK_U14', 7, '40', None, 'R144'),      # SPI_SCLK arrives through R152, U24 and R153 (section 5a)
    ('MARK', 8, '42', None, 'R76'),
)
# driven bus nets and their source resistor (section 6 check 22); the far side is the driver pin
SOURCE = {'SPI_SCLK': 'R41', 'SPI_MOSI': 'R42', 'ADS_CS1_N': 'R43', 'ADS_RESET_N': 'R44',
          'ADS_START': 'R45', 'ADS_PWDN_N': 'R46', 'ADS_CS2_N': 'R141', 'HOST_ADS_DRDY2_N': 'R142',
          'MARK': 'R95', 'ADS_CLK': 'R70'}
DRIVERS = {'U4', 'U5', 'U7', 'U8', 'U22', 'Y1'}
# Board-side CS pull-ups and both host-side pull-ups.
PULLS = {'ADS_CS1_N': ('R30', 'DVDD_3V3'), 'ADS_CS2_N': ('R130', 'DVDD_3V3'),
         'HOST_ADS_CS1_N': ('R56', 'HOST_3V3'), 'HOST_ADS_CS2_N': ('R57', 'HOST_3V3')}

# ---- wiring by pin name (datasheet names on the symbols; check_padmap_a08.py ties names to pads)
BY_NAME = {
    'U9': {'UV': 'PG_LOCAL', 'OV': 'PG_LOCAL', 'SENSE': 'AVDD_5V', 'SET': 'DVDD_3V3', 'VDD': 'DVDD_3V3', 'GND': 'GND'},
    'U10': {'~{RESET}': 'Y1_OE', 'SENSE': 'VBAT_SENSE', 'VDD': 'DVDD_3V3', 'GND': 'GND', '~{MR}': 'MODULE_OK', 'CT': None},
    'U7': {'A2': 'GND', 'A3Y': 'BUF_HOST_DRDY2_N', 'B3': 'DRDY2_STACK_N',
           'A4Y': 'HOST_RUN_OK', 'B4': 'Y1_OE', 'OE': 'IF_EN', 'B2Y': None},
    'U11': {'+IN': 'REF_FILTERED', '-IN': 'REF_BUF_DRV', 'OUT': 'REF_BUF_DRV', 'V+': 'AVDD_5V', 'V-': 'GND'},
    'Y1': {'OE': 'Y1_OE', 'OUT': 'Y1_OUT', 'VDD': 'DVDD_3V3', 'GND': 'GND'},
    # diodes: anode -> cathode (architecture 5, 8.5, 2.3)
    'D17': {'A': 'VREFP', 'K': 'AVDD_5V'},
    'D19': {'A': 'AVDD_5V', 'K': 'U2_VIN'},
    'D20': {'A': 'DVDD_3V3', 'K': 'U3_VIN'},
    'D21': {'A': 'U2_FEED', 'K': 'U2_VIN'},
    'D22': {'A': 'U3_FEED', 'K': 'U3_VIN'},
    'U23': {'GND': 'GND', 'SS': 'EF_SS', 'ENUV': 'EF_UV', 'IN': 'VBAT', 'OUT': 'VBAT_SW', '~{FLT}': 'EF_FLT_N',
            'ILIM': 'EF_ILIM', 'OVP': 'GND'},
    'D23': {'A': 'AVDD_5V', 'K': 'DUMP_HOLD'},
    'D15': {'A': 'DVDD_3V3', 'K': 'MARK_PU'},
}
TWO_PIN = {'R143': ('Y1_OUT', 'GND'), 'R71': ('ADS_CLK', 'GND'), 'R70': ('CLK_DRV', 'ADS_CLK'),
           'C113': ('DVDD_3V3', 'GND'), 'R127': ('DVDD_3V3', 'DVDD_SENSE_FAST'), 'R128': ('DVDD_SENSE_FAST', 'GND'),
           'R129': ('PG_LOCAL', 'DVDD_SENSE_FAST'), 'R102': ('AVDD_5V', 'AVDD_SENSE_FAST'),
           'R103': ('AVDD_SENSE_FAST', 'GND'), 'R104': ('PG_LOCAL', 'AVDD_SENSE_FAST'),
           'R99': ('VBAT', 'VBAT_SENSE'), 'R100': ('VBAT_SENSE', 'GND'), 'R92': ('BASE_PRESENT', 'DVDD_3V3'),
           'R101': ('Y1_OE', 'DVDD_3V3'),
           'R87': ('PG_LOCAL', 'DVDD_3V3'), 'R85': ('PG_LOCAL', 'GPIO2_PG'), 'R86': ('ADC_CS_N', 'DVDD_3V3'),
           'R97': ('REF_BRANCH', 'REF_MOD'), 'C90': ('REF_MOD', 'GND'), 'R96': ('REF_BUF_DRV', 'REF_DRIVE_SW'),
           'R58': ('BIASINV', 'BIASINV_OPT'), 'R98': ('REF_FILTERED', 'REF_BUF'),
           'R54': ('ADC_DOUT_BUF', 'SPI_MISO'), 'R82': ('ADS_DRDY_N', 'DRDY2_STACK_N'),
           'R112': ('DRDY2_STACK_N', 'GND'), 'R126': ('ROLE_IN', 'GND'),
           'R106': ('MODULE_OK', 'SLOT2_OK'), 'R107': ('BASE_PRESENT', 'ROLE_IN'),
           'R114': ('ROLE_IN', 'SLOT2_OK'), 'R113': ('DVDD_3V3', 'SLOT2_OK'),
           'R116': ('VREFP', 'VREF_DUMP'), 'R20': ('BIASOUT', 'BIASINV'), 'C10': ('BIASOUT', 'BIASINV'),
           'R155': ('VBAT', 'EF_UV'), 'R156': ('EF_UV', 'GND'), 'R157': ('EF_UV', 'EF_FLT_N'), 'R158': ('EF_ILIM', 'GND'),
           'R159': ('VBAT_SW', 'U2_FEED'), 'R165': ('VBAT_SW', 'U3_FEED'), 'R166': ('EF_SS', 'GND'),
           'C117': ('VBAT', 'GND'), 'C118': ('VBAT_SW', 'GND'), 'C119': ('EF_SS', 'GND'), 'C120': ('EF_UV', 'EF_FLT_N'), 'C114': ('DVDD_3V3', 'GND'),
           'R152': ('SPI_SCLK', 'SCLK_FILT'), 'R153': ('SCLK_BUF', 'SPI_SCLK_U14'),
           'R47': ('BUF_HOST_SPI_MISO', 'HOST_SPI_MISO'), 'R48': ('BUF_HOST_ADS_DRDY_N', 'HOST_ADS_DRDY_N')}


def pin_names_and_sources(path):
    t = ET.parse(path)
    lib = {(lp.get('lib'), lp.get('part')): {p.get('num'): p.get('name') for p in lp.findall('pins/pin')}
           for lp in t.findall('libparts/libpart')}
    names, libsrc = {}, {}
    for c in t.findall('components/comp'):
        src = c.find('libsource')
        key = (src.get('lib'), src.get('part')) if src is not None else ('', '')
        ref = c.get('ref')
        names[ref] = lib.get(key, {})
        libsrc[ref] = key
    return names, libsrc


def evaluate(netlist_path, design_data=None):
    """Run all A0.8 RC3 netlist assertions against a KiCad XML netlist. Returns (results, failed)."""
    pin, members, comps = load_netlist(netlist_path)
    names, libsrc = pin_names_and_sources(netlist_path)
    if design_data is None:
        design_data = design()
    results = []

    def check(section, ok, what):
        results.append(dict(section=section, ok=bool(ok), what=what))

    def net_of(ref, num):
        n = pin.get((ref, num))
        return None if n is None or n.startswith('unconnected-') else n

    def pins_of(ref):
        return {num for (r, num) in pin if r == ref}

    # 1. U1, 64 pins against the pin table
    for num, (net, _note) in sorted(A08_NETS.items()):
        got = net_of('U1', str(num))
        check('U1 pins (Appendix A)', got == net, f'U1.{num}: expected {net}, netlist {got}')

    # 2. J18/J19 against architecture 3.2 (check 16)
    maps = stack_pin_maps()
    for ref, table in sorted(maps.items()):
        npads = {'J18': 24, 'J19': 12}[ref]
        check('J18/J19 pin map (3.2)', len(table) == npads, f'{ref}: section 3.2 lists {len(table)} of {npads} pads')
        for num in sorted(table, key=int):
            got = net_of(ref, num)
            check('J18/J19 pin map (3.2)', got == table[num], f'{ref}.{num}: section 3.2 {table[num]}, netlist {got}')

    # 3. J11 against architecture 4.6
    for num, net in sorted(j11_table().items(), key=lambda kv: int(kv[0])):
        got = net_of('J11', num)
        check('J11 (4.6)', got == net, f'J11.{num}: section 4.6 {net}, netlist {got}')

    # 4. exact member lists (checks 21 and 23)
    for net, want in EXACT.items():
        got = members.get(net, set())
        extra, missing = sorted(got - want), sorted(want - got)
        check('exact lists (21, 23)', not extra and not missing,
              f'{net}: {len(got)} members' + (f'; extra {extra}' if extra else '') + (f'; missing {missing}' if missing else ''))

    # 5. Independently verify the local buffer channels and allowlisted single series damping resistors.
    for net, channel, adc, input_link, output_link in BUFFERED_INPUTS:
        u14_in_pin = str(1 + channel)
        u14_out_pin = str(19 - channel)
        input_net = net_of('U14', u14_in_pin)
        output_net = net_of('U14', u14_out_pin)
        adc_net = net_of('U1', adc)
        on_stack = any(r == 'J18' for r, _ in members.get('SPI_SCLK' if net == 'SPI_SCLK_U14' else net, ()))
        if input_link:
            in_ok = (input_link in comps
                     and pins_of(input_link) == {'1', '2'}
                     and {net_of(input_link, '1'), net_of(input_link, '2')} == {net, input_net}
                     and net != input_net)
        else:
            in_ok = input_net == net
        if output_link:
            out_ok = (output_link in comps
                      and pins_of(output_link) == {'1', '2'}
                      and {net_of(output_link, '1'), net_of(output_link, '2')} == {output_net, adc_net}
                      and output_net != adc_net)
        else:
            out_ok = output_net == adc_net
        check('bus reach', on_stack and in_ok and out_ok and input_net != output_net and input_net != adc_net,
              f'{net} through U14 channel {channel} ({input_link or "direct"} / {output_link or "direct"}) to U1.{adc}')

    # 5a. RC3: the SPI clock passes R152, the Schmitt buffer U24 and R153 in that order, and no part bridges a stage.
    chain = ('SPI_SCLK', 'SCLK_FILT', 'SCLK_BUF', 'SPI_SCLK_U14')
    check('SPI clock receiver (RC3)', [net_of('R152', '1'), net_of('R152', '2'), net_of('R153', '1'), net_of('R153', '2')] == list(chain),
          'R152 and R153 in series order, pin 1 on the source side')
    check('SPI clock receiver (RC3)', [net_of('U24', str(k)) for k in range(1, 6)] == [None, 'SCLK_FILT', 'GND', 'SCLK_BUF', 'DVDD_3V3'],
          'U24: 1 open, 2 input, 3 ground, 4 output, 5 local DVDD')
    allowed = {frozenset(chain[0:2]): {'R152'}, frozenset(chain[1:3]): {'U24'}, frozenset(chain[2:4]): {'R153'}}
    supply = ('VBAT', 'VBAT_SW', 'U2_FEED', 'U3_FEED', 'U2_VIN', 'U3_VIN', 'AVDD_5V', 'DVDD_3V3')
    allowed_supply = {frozenset(('VBAT', 'VBAT_SW')): {'U23'}, frozenset(('VBAT_SW', 'U2_FEED')): {'R159'},
                      frozenset(('VBAT_SW', 'U3_FEED')): {'R165'}, frozenset(('U2_FEED', 'U2_VIN')): {'D21'},
                      frozenset(('U3_FEED', 'U3_VIN')): {'D22'}, frozenset(('U2_VIN', 'AVDD_5V')): {'U2', 'D19'},
                      frozenset(('U3_VIN', 'DVDD_3V3')): {'U3', 'D20'},
                      frozenset(('U2_VIN', 'DVDD_3V3')): {'U2'},                 # U2 enable input
                      frozenset(('AVDD_5V', 'DVDD_3V3')): {'U1', 'U2', 'U9'}}
    for title, nets, table in (('SPI clock receiver (RC3)', chain, allowed), ('supply switch (RC3)', supply, allowed_supply)):
        for i, a in enumerate(nets):
            for b in nets[i + 1:]:
                # Every part that touches two stages is listed. Anything else is a bypass.
                got = {r for r, _ in members.get(a, ())} & {r for r, _ in members.get(b, ())}
                want = table.get(frozenset((a, b)), set())
                check(title, got == want, f'parts joining {a} and {b}: {sorted(got) or "none"}, expected {sorted(want) or "none"}')

    # 5d. RC3 part identity on every board
    for ref, (value, mpn, footprint, variant) in RC3_PARTS.items():
        comp = comps.get(ref) or {}
        got = (comp.get('value'), comp.get('mpn'), comp.get('footprint'), comp.get('variant'))
        check('RC3 parts', got == (value, mpn, footprint, variant) and comp.get('dnp') == (variant == 'DNP'),
              f'{ref}: {value} / {mpn or "no MPN"} / {variant}; netlist {got} dnp={comp.get("dnp")}')
    slot2 = {ref: c['mpn_slot2'] for ref, c in comps.items() if c['mpn_slot2']}
    check('RC3 parts', slot2 == SLOT2_MPN, f'parts with their own expansion MPN: {slot2}')

    # 5b. Fail-closed assertions on the 8 explicitly allowlisted RC2 series damping resistors (R144-R151).
    for ref, spec in sorted(SERIES_DAMPING.items()):
        comp = comps.get(ref)
        ref_pins = pins_of(ref)
        is_r = libsrc.get(ref) == ('Device', 'R') and ref_pins == {'1', '2'}
        meta_ok = (comp is not None
                   and comp['value'] == spec['value']
                   and comp['footprint'] == spec['fp']
                   and comp['mpn'] == spec['mpn']
                   and comp['variant'] == spec['variant']
                   and not comp['dnp']
                   and not comp['exclude_bom'])
        p1, p2 = net_of(ref, '1'), net_of(ref, '2')
        pins_ok = (p1 == spec['src_net'] and p2 == spec['dst_net'] and p1 != p2)
        check('series damping (RC2)', is_r and meta_ok,
              f'{ref}: Device:R 2-pin {spec["value"]} {spec["fp"]} {spec["mpn"]} variant={spec["variant"]} fitted '
              f'(got lib={libsrc.get(ref)} pins={sorted(ref_pins)} comp={comp})')
        check('series damping (RC2)', pins_ok,
              f'{ref}: pin1={p1} (want {spec["src_net"]}), pin2={p2} (want {spec["dst_net"]})')
        if spec['side'] == 'out':
            u14_side_want = {('U14', spec['u14_pin']), (ref, '1')}
            u14_side_got = members.get(spec['src_net'], set())
            load_side_want = {(ref, '2')} | spec['far_members']
            load_side_got = members.get(spec['dst_net'], set())
            no_bypass = ('U14', spec['u14_pin']) not in load_side_got
            check('series damping (RC2)', u14_side_got == u14_side_want and no_bypass,
                  f'{ref} driver net {spec["src_net"]}: got {sorted(u14_side_got)}, want {sorted(u14_side_want)}')
            check('series damping (RC2)', load_side_got == load_side_want,
                  f'{ref} load net {spec["dst_net"]}: got {sorted(load_side_got)}, want {sorted(load_side_want)}')
        else:
            # Input-side branch damping (R151 on ADS_CLK -> ADS_CLK_U14 -> U14.5)
            u14_side_want = {('U14', spec['u14_pin']), (ref, '2')}
            u14_side_got = members.get(spec['dst_net'], set())
            trunk_want = {(ref, '1')} | spec['far_members']
            trunk_got = members.get(spec['src_net'], set())
            no_bypass = ('U14', spec['u14_pin']) not in trunk_got
            check('series damping (RC2)', u14_side_got == u14_side_want and no_bypass,
                  f'{ref} U14 branch net {spec["dst_net"]}: got {sorted(u14_side_got)}, want {sorted(u14_side_want)}')
            check('series damping (RC2)', trunk_got == trunk_want,
                  f'{ref} trunk net {spec["src_net"]}: got {sorted(trunk_got)}, want {sorted(trunk_want)}')

    # 5c. RC3 population guard: these are never fitted, in the netlist and in the data
    for ref in ('R58', 'R113', 'J17'):
        comp = comps.get(ref) or {}
        data_variant = next((p.get('variant') for p in design_data['parts'] if p['ref'] == ref), None)
        check('never fitted (RC3)', comp.get('variant') == 'DNP' and comp.get('dnp') and data_variant == 'DNP',
              f'{ref} must never be fitted (netlist={comp.get("variant")!r} dnp={comp.get("dnp")}, data={data_variant!r})')

    critical_pins = {
        'U14': {'1': 'BUF_DISABLE', '10': 'GND', '19': 'BUF_DISABLE', '20': 'DVDD_3V3'},
        'U15': {'1': 'ADC_CS_N', '2': 'ADS_DOUT', '3': 'GND', '4': 'ADC_DOUT_BUF', '5': 'DVDD_3V3'},
        'U16': {'2': 'MODULE_OK', '4': 'BUF_DISABLE', '5': 'DVDD_3V3'},
        'U17': {'1': 'MODULE_OK', '2': 'REF_BRANCH', '3': 'REF_BUF', '4': 'GND', '5': 'GND',
                '13': 'AVDD_5V', '14': 'REF_DRIVE_SW', '15': 'REF_BUF', '16': 'MODULE_OK'},
        'U21': {'1': 'GND', '2': 'GND', '3': 'ROLE_IN', '4': 'MODULE_OK', '5': 'DVDD_3V3', '6': 'PG_LOCAL'},
        'U22': {'1': None, '2': 'Y1_OUT', '3': 'GND', '4': 'CLK_DRV', '5': 'DVDD_3V3'},
        'U23': {'1': 'GND', '2': 'EF_SS', '3': 'EF_UV', '4': 'VBAT', '5': 'VBAT_SW', '6': 'EF_FLT_N', '7': 'EF_ILIM', '8': 'GND'},
        'U18': {'1': 'GND', '2': 'PG_LOCAL', '3': 'DVDD_3V3'},
        'U13': {'1': 'PG_LOCAL', '2': 'MON_1V25', '3': 'AVDD_SENSE_FAST', '4': 'GND',
                '5': 'DVDD_SENSE_FAST', '6': 'MON_1V25', '7': 'PG_LOCAL', '8': 'DVDD_3V3'},
        'U19': {'1': 'DVDD_3V3', '2': 'MON_1V25', '3': 'GND'},
        'Q1': {'1': 'DUMP_GATE', '2': 'GND', '3': 'VREF_DUMP'},
        'Q2': {'1': 'PG_LOCAL', '2': 'GND', '3': 'DUMP_GATE'},
        'Y1': {'1': 'Y1_OE', '2': 'GND', '3': 'Y1_OUT', '4': 'DVDD_3V3'},
    }
    for ref, pins in critical_pins.items():
        for num, net in pins.items():
            check('guard wiring', net_of(ref, num) == net, f'{ref}.{num} expects {net}')
    check('bus reach', net_of('U1', '61') == 'BIASINV' and net_of('J19', '11') == 'BIASINV_OPT',
          'Optional passive BIAS feedback branch')

    # 6. source resistors: exactly one series resistor per driven bus net, its far side a driver pin
    for net, r in SOURCE.items():
        ends = {net_of(r, '1'), net_of(r, '2')}
        far = (ends - {net}).pop() if net in ends and len(ends) == 2 else None
        far_members = members.get(far, set()) if far else set()
        drivers = sorted(m for m in far_members if m[0] in DRIVERS)
        others = sorted(m for m in far_members if m[0] not in DRIVERS and m[0] != r)
        check('source resistors (22)', far and len(drivers) == 1 and not others,
              f'{net}: {r} far side {far} = driver {drivers}' + (f'; other loads {others}' if others else ''))
        on_net_drivers = sorted(m for m in members.get(net, ()) if m[0] in DRIVERS)
        check('source resistors (22)', not on_net_drivers,
              f'{net}: no driver pin directly on the bus net ({on_net_drivers or "none"})')
    for net, (r, rail) in PULLS.items():
        ok = {net_of(r, '1'), net_of(r, '2')} == {net, rail}
        check('CS pulls (4.2, 4.6)', ok, f'{net}: {r} to {rail}: {ok}')

    # 7. wiring by pin name
    for ref, want in BY_NAME.items():
        byname = {v: k for k, v in names.get(ref, {}).items()}
        for pname, net in want.items():
            num = byname.get(pname)
            got = net_of(ref, num) if num else 'no such pin'
            check('pin-name wiring', got == net, f'{ref} {pname} (pin {num}): expected {net}, netlist {got}')
    for ref, ends in TWO_PIN.items():
        got = {net_of(ref, '1'), net_of(ref, '2')}
        check('two-pin parts', got == set(ends), f'{ref}: expected {sorted(ends)}, netlist {sorted(map(str, got))}')

    # 8. connectivity hygiene
    named = {n: m for n, m in members.items() if not n.startswith('unconnected-')}
    lonely = sorted(n for n, m in named.items() if len(m) < 2)
    check('hygiene', not lonely, f'named nets with fewer than 2 pins: {lonely or "none"}')
    local = sorted(n for n in named if '/' in n)
    check('hygiene', not local, f'sheet-local nets (should be global labels): {local or "none"}')

    # 9. netlist equals the data, pin for pin
    data = {p['ref']: p['nets'] for p in design_data['parts']}
    check('data equivalence', set(data) == set(comps),
          f'components: data {len(data)}, netlist {len(comps)}; only data {sorted(set(data) - set(comps))}, '
          f'only netlist {sorted(set(comps) - set(data))}')
    mism = []
    for ref, nets in data.items():
        for num, net in nets.items():
            if net_of(ref, num) != net:
                mism.append(f'{ref}.{num} data {net} netlist {net_of(ref, num)}')
        extra = {n for (r, n) in pin if r == ref} - set(nets)
        mism += [f'{ref}.{n} in netlist only' for n in sorted(extra)]
    check('data equivalence', not mism, f'pin mismatches data vs netlist: {len(mism)}' + (f' ({mism[:5]})' if mism else ''))
    single = {m for n, ms in members.items() if n.startswith('unconnected-') for m in ms}
    declared = {(ref, num) for ref, nets in data.items() for num, net in nets.items() if net is None}
    check('data equivalence', single == declared,
          f'unconnected pins: data {len(declared)}, netlist {len(single)}; '
          f'differ {sorted(single ^ declared)[:6] or "none"}')

    failed = [r for r in results if not r['ok']]
    return results, failed


def main():
    VALID.mkdir(exist_ok=True)
    tmp = export_netlist()
    saved = VALID / 'neuronic_a08.net.xml'
    shutil.copyfile(tmp, saved)
    results, failed = evaluate(saved)
    (VALID / 'netlist-checks-a08.json').write_text(json.dumps(dict(
        tool='hardware-a0.8/tools/check_a08_netlist.py', netlist='hardware-a0.8/validation/neuronic_a08.net.xml',
        assertions=len(results), failed=len(failed), results=results), indent=1) + '\n', encoding='utf-8', newline='\n')
    sections = {}
    for r in results:
        s = sections.setdefault(r['section'], [0, 0])
        s[0] += r['ok']
        s[1] += 1
    detail = '; '.join(f'{k} {a}/{b}' for k, (a, b) in sections.items())
    if failed:
        print(f'netlist FAIL: {len(results) - len(failed)}/{len(results)} assertions ({detail})')
        for r in failed[:25]:
            print(f'  [{r["section"]}] {r["what"]}')
        return 1
    print(f'netlist PASS: {len(results)}/{len(results)} assertions ({detail})')
    return 0


if __name__ == '__main__':
    sys.exit(main())
