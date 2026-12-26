#!/usr/bin/env python3
"""Adversarial negative & positive test suite for check_a08_netlist.py (RC2 series damping, RC3 supply switch and SPI receiver).

Each negative mutant updates BOTH the KiCad XML netlist AND design_data in lockstep so that
failures prove the semantic rules (bus reach, series damping RC2, slot population, guard wiring,
source resistors, two-pin parts) themselves fail closed — not merely data-equivalence drift.
The RC3 mutants (26 and up) also name the section that must catch them.

Usage:  python hardware-a0.8/tools/test_netlist_a08.py
"""
import copy
import json
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_a08_netlist as chk  # noqa: E402
from a08_common import A08, design, export_netlist  # noqa: E402


def _sync_design_from_xml(root, d):
    """Synchronize design_data['parts'] nets & ref set from mutated XML so semantic checks are tested directly."""
    d = copy.deepcopy(d)
    pin_map = {}
    for net in root.findall('nets/net'):
        nname = net.get('name')
        for node in net.findall('node'):
            pin_map.setdefault(node.get('ref'), {})[node.get('pin')] = None if nname.startswith('unconnected-') else nname
    xml_refs = {c.get('ref'): c for c in root.findall('components/comp')}
    parts_by_ref = {p['ref']: p for p in d['parts']}
    new_parts = []
    for ref, c in xml_refs.items():
        if ref in parts_by_ref:
            p = copy.deepcopy(parts_by_ref[ref])
            p['nets'] = dict(pin_map.get(ref, {}))
            new_parts.append(p)
        else:
            fmap = {f.get('name'): (f.text or '') for f in c.findall('fields/field')}
            new_parts.append(dict(ref=ref, lib='Device:R', variant=fmap.get('Variant', 'ALL'),
                                  nets=dict(pin_map.get(ref, {}))))
    d['parts'] = new_parts
    return d


def _move_node(root, ref, pin, new_net_name):
    for net in root.findall('nets/net'):
        for node in list(net.findall('node')):
            if node.get('ref') == ref and node.get('pin') == pin:
                net.remove(node)
    target = None
    for net in root.findall('nets/net'):
        if net.get('name') == new_net_name:
            target = net
            break
    if target is None:
        nets_el = root.find('nets')
        target = ET.SubElement(nets_el, 'net', code='9999', name=new_net_name)
    ET.SubElement(target, 'node', ref=ref, pin=pin, pintype='passive')


def _remove_comp(root, ref):
    comps = root.find('components')
    for c in list(comps.findall('comp')):
        if c.get('ref') == ref:
            comps.remove(c)
    for net in root.findall('nets/net'):
        for node in list(net.findall('node')):
            if node.get('ref') == ref:
                net.remove(node)


def _add_resistor(root, ref, value, fp, mpn, variant, net1, net2, lib='Device', part='R', extra_pin3_net=None):
    comps = root.find('components')
    c = ET.SubElement(comps, 'comp', ref=ref)
    ET.SubElement(c, 'value').text = value
    ET.SubElement(c, 'footprint').text = fp
    fields = ET.SubElement(c, 'fields')
    ET.SubElement(fields, 'field', name='Candidate_MPN').text = mpn
    ET.SubElement(fields, 'field', name='Variant').text = variant
    ET.SubElement(c, 'libsource', lib=lib, part=part)
    _move_node(root, ref, '1', net1)
    _move_node(root, ref, '2', net2)
    if extra_pin3_net is not None:
        _move_node(root, ref, '3', extra_pin3_net)


def _comp(root, ref):
    for c in root.findall('components/comp'):
        if c.get('ref') == ref:
            return c
    raise KeyError(ref)


def _set(root, ref, value=None, mpn=None, variant=None, footprint=None, slot2=None, dnp=None):
    """Change the identity of one part in the netlist."""
    c = _comp(root, ref)
    if value is not None:
        c.find('value').text = value
    if footprint is not None:
        c.find('footprint').text = footprint
    fields = {f.get('name'): f for f in c.findall('fields/field')}
    for name, new in (('Candidate_MPN', mpn), ('Variant', variant), ('Candidate_MPN_SLOT2', slot2)):
        if new is not None:
            f = fields[name] if name in fields else ET.SubElement(c.find('fields'), 'field', name=name)
            f.text = new
    for p in list(c.findall('property')):
        if p.get('name') == 'dnp' and dnp is False:
            c.remove(p)
    if dnp:
        ET.SubElement(c, 'property', name='dnp', value='')


def _merge(root, a, b):
    """Short net b onto net a."""
    for net in root.findall('nets/net'):
        if net.get('name') == b:
            for node in list(net.findall('node')):
                _move_node(root, node.get('ref'), node.get('pin'), a)


def _add_cap(root, ref, value, net1, net2='GND'):
    _add_resistor(root, ref, value, 'Neuronic:C_0805_2012Metric', 'TEST', 'ALL', net1, net2, part='C')


# RC3 faults: (name, section that must catch it, mutation)
RC3_MUTANTS = (
    # supply switch: bypasses, wrong pins, missing or wrong parts
    ('26_U23_bypass_R159_to_VBAT', 'supply switch (RC3)', lambda r: _move_node(r, 'R159', '1', 'VBAT')),
    ('27_D21_back_on_VBAT_as_RC2', 'supply switch (RC3)', lambda r: _move_node(r, 'D21', '2', 'VBAT')),
    ('28_D22_back_on_VBAT_as_RC2', 'supply switch (RC3)', lambda r: _move_node(r, 'D22', '2', 'VBAT')),
    ('29_wire_across_U23', 'supply switch (RC3)', lambda r: _add_resistor(r, 'R999', '0R', 'Neuronic:R_0805_2012Metric', 'TEST', 'ALL', 'VBAT', 'VBAT_SW')),
    ('30_feeds_joined', 'exact lists (21, 23)', lambda r: _merge(r, 'U2_FEED', 'U3_FEED')),
    ('31_U23_in_out_swapped', 'guard wiring', lambda r: (_move_node(r, 'U23', '4', 'VBAT_SW'), _move_node(r, 'U23', '5', 'VBAT'))),
    ('32_U23_ovp_open', 'guard wiring', lambda r: _move_node(r, 'U23', '8', 'unconnected-(U23-OVP-Pad8)')),
    ('33_U23_ovp_on_ENUV', 'exact lists (21, 23)', lambda r: _move_node(r, 'U23', '8', 'EF_UV')),
    ('34_U23_SS_and_ENUV_swapped', 'guard wiring', lambda r: (_move_node(r, 'U23', '2', 'EF_UV'), _move_node(r, 'U23', '3', 'EF_SS'))),
    ('35_U23_ILIM_grounded', 'exact lists (21, 23)', lambda r: _move_node(r, 'U23', '7', 'GND')),
    ('36_U23_latching_type', 'RC3 parts', lambda r: _set(r, 'U23', value='TPS25921LDR', mpn='TPS25921LDR')),
    ('37_U23_missing', 'exact lists (21, 23)', lambda r: _remove_comp(r, 'U23')),
    ('38_U23_base_only', 'RC3 parts', lambda r: _set(r, 'U23', variant='BASE')),
    ('39_R155_36k', 'RC3 parts', lambda r: _set(r, 'R155', value='36k', mpn='RC0805FR-0736KL')),
    ('40_R156_1_percent', 'RC3 parts', lambda r: _set(r, 'R156', mpn='RC0805FR-0714K3L')),
    ('41_R157_no_FLT_feedback', 'exact lists (21, 23)', lambda r: _remove_comp(r, 'R157')),
    ('42_R157_to_ground', 'two-pin parts', lambda r: _move_node(r, 'R157', '2', 'GND')),
    ('43_R158_95R3', 'RC3 parts', lambda r: _set(r, 'R158', value='95.3R', mpn='RC0805FR-0795R3L')),
    ('44_R159_ordinary_thick_film', 'RC3 parts', lambda r: _set(r, 'R159', mpn='RC1206FR-073R3L')),
    ('45_R165_zero_ohm', 'RC3 parts', lambda r: _set(r, 'R165', value='0R')),
    ('46_R166_missing', 'exact lists (21, 23)', lambda r: _remove_comp(r, 'R166')),
    ('47_R166_2k4', 'RC3 parts', lambda r: _set(r, 'R166', value='2.4k', mpn='RC0805FR-072K4L')),
    ('48_C119_missing', 'exact lists (21, 23)', lambda r: _remove_comp(r, 'C119')),
    ('49_C119_4n7', 'RC3 parts', lambda r: _set(r, 'C119', value='4.7nF 50V', mpn='C0805C472K5RACTU')),
    ('50_C118_10uF', 'RC3 parts', lambda r: _set(r, 'C118', value='10uF 25V')),
    ('51_capacitor_on_EF_UV', 'exact lists (21, 23)', lambda r: _add_cap(r, 'C999', '1nF', 'EF_UV')),
    ('52_extra_output_capacitor', 'exact lists (21, 23)', lambda r: _add_cap(r, 'C999', '10uF', 'VBAT_SW')),
    ('53_resistor_from_VBAT_to_AVDD', 'supply switch (RC3)', lambda r: _add_resistor(r, 'R999', '1k', 'Neuronic:R_0805_2012Metric', 'TEST', 'ALL', 'VBAT', 'AVDD_5V')),
    ('54_F1_old_1812_part', 'RC3 parts', lambda r: _set(r, 'F1', mpn='MF-MSMF020/60-2', footprint='Neuronic:Fuse_1812_4532Metric')),
    ('55_D10_shorted', 'exact lists (21, 23)', lambda r: _merge(r, 'VBAT_FUSED', 'VBAT_DIODE')),
    # SPI clock receiver
    ('56_SCLK_direct_to_U14', 'exact lists (21, 23)', lambda r: _move_node(r, 'U14', '8', 'SPI_SCLK')),
    ('57_wire_across_U24', 'SPI clock receiver (RC3)', lambda r: _add_resistor(r, 'R999', '0R', 'Neuronic:R_0805_2012Metric', 'TEST', 'ALL', 'SCLK_FILT', 'SCLK_BUF')),
    ('58_wire_across_whole_receiver', 'SPI clock receiver (RC3)', lambda r: _add_resistor(r, 'R999', '0R', 'Neuronic:R_0805_2012Metric', 'TEST', 'ALL', 'SPI_SCLK', 'SPI_SCLK_U14')),
    ('59_U24_reversed', 'SPI clock receiver (RC3)', lambda r: (_move_node(r, 'U24', '2', 'SCLK_BUF'), _move_node(r, 'U24', '4', 'SCLK_FILT'))),
    ('60_U24_on_AVDD', 'SPI clock receiver (RC3)', lambda r: _move_node(r, 'U24', '5', 'AVDD_5V')),
    ('61_U24_other_maker', 'RC3 parts', lambda r: _set(r, 'U24', value='74LVC1G17GV', mpn='74LVC1G17GV,125')),
    ('62_U24_plain_buffer', 'RC3 parts', lambda r: _set(r, 'U24', value='SN74LVC1G34DBVR', mpn='SN74LVC1G34DBVR')),
    ('63_15pF_on_SCLK_FILT', 'exact lists (21, 23)', lambda r: _add_cap(r, 'C999', '15pF', 'SCLK_FILT')),
    ('64_R152_and_R153_swapped', 'RC3 parts', lambda r: (_set(r, 'R152', value='82R', mpn='RC0805FR-0782RL'), _set(r, 'R153', value='499R', mpn='CRCW0805499RFKEA'))),
    ('65_C114_missing', 'two-pin parts', lambda r: _remove_comp(r, 'C114')),
    ('66_receiver_base_only', 'RC3 parts', lambda r: _set(r, 'U24', variant='BASE')),
    # stale RC2 values, populations and board-specific connectors
    ('67_R47_stale_33R', 'RC3 parts', lambda r: _set(r, 'R47', value='33R', mpn='RC0805FR-1333RL')),
    ('68_R20_stale_1M', 'RC3 parts', lambda r: _set(r, 'R20', value='1M', mpn='RC0805FR-071ML')),
    ('69_C10_stale_1n5', 'RC3 parts', lambda r: _set(r, 'C10', value='1.5nF C0G', mpn='C0805C152J5GACTU')),
    ('70_R113_fitted_on_SOLO_as_RC2', 'never fitted (RC3)', lambda r: _set(r, 'R113', variant='SOLO', dnp=False)),
    ('71_J17_fitted_as_RC2', 'never fitted (RC3)', lambda r: _set(r, 'J17', variant='BASE', dnp=False)),
    ('72_R58_fitted', 'never fitted (RC3)', lambda r: _set(r, 'R58', variant='BASE', dnp=False)),
    ('73_long_tails_on_expansion', 'RC3 parts', lambda r: _set(r, 'J18', slot2='SSQ-112-03-G-D')),
    ('74_short_tails_on_base', 'RC3 parts', lambda r: _set(r, 'J19', mpn='SSQ-106-01-G-D')),
    ('75_old_ESQ_connector', 'RC3 parts', lambda r: _set(r, 'J18', mpn='ESQ-112-13-G-D', footprint='Neuronic:Samtec_ESQ-112-13-G-D_2x12_P2.54mm')),
    ('76_TP1_pad_without_pin', 'RC3 parts', lambda r: _set(r, 'TP1', value='TP', mpn='', footprint='Neuronic:TestPoint_Pad_D1.5mm')),
    ('77_TP17_on_the_driver_side', 'series damping (RC2)', lambda r: _move_node(r, 'TP17', '1', 'ADC_SCLK_DRV')),
    ('78_BIAS_feedback_split', 'exact lists (21, 23)', lambda r: _move_node(r, 'C10', '2', 'BIASINV_OPT')),
    # RC3.1: C120 between ENUV and FLT of U23, and nothing else on these two nets
    ('80_C120_missing', 'exact lists (21, 23)', lambda r: _remove_comp(r, 'C120')),
    ('81_C120_to_ground', 'two-pin parts', lambda r: _move_node(r, 'C120', '2', 'GND')),
    ('82_C120_47nF', 'RC3 parts', lambda r: _set(r, 'C120', value='47nF 50V', mpn='C0805C473K5RACTU')),
    ('83_C119_and_C120_swapped', 'two-pin parts', lambda r: (_move_node(r, 'C119', '1', 'EF_UV'), _move_node(r, 'C119', '2', 'EF_FLT_N'),
                                                             _move_node(r, 'C120', '1', 'EF_SS'), _move_node(r, 'C120', '2', 'GND'))),
    ('84_C120_X7R', 'RC3 parts', lambda r: _set(r, 'C120', mpn='C0805C472K5RACTU')),
    ('85_C120_base_only', 'RC3 parts', lambda r: _set(r, 'C120', variant='BASE')),
    ('86_C120_never_fitted', 'RC3 parts', lambda r: _set(r, 'C120', dnp=True)),
    ('87_C120_on_VBAT', 'two-pin parts', lambda r: _move_node(r, 'C120', '1', 'VBAT')),
    ('88_extra_capacitor_on_FLT', 'exact lists (21, 23)', lambda r: _add_cap(r, 'C999', '1nF', 'EF_FLT_N')),
    ('89_second_capacitor_beside_C120', 'exact lists (21, 23)', lambda r: _add_cap(r, 'C999', '47nF', 'EF_UV', 'EF_FLT_N')),
)


def build_mutants():
    """Return list of (name, mutator_fn(root, design_data) -> design_data_or_None)."""
    mutants = []

    # 1. Direct bypass (U14.18 wired directly to ADC_MOSI, R146 removed)
    def m01_direct_bypass_r146(root, d):
        _remove_comp(root, 'R146')
        _move_node(root, 'U14', '18', 'ADC_MOSI')
    mutants.append(('01_direct_bypass_R146', m01_direct_bypass_r146))

    # 2. Parallel bypass jumper alongside R150 (U14.13 also shorted to ADC_CS_N via extra R999)
    def m02_parallel_jumper_r150(root, d):
        _add_resistor(root, 'R999', '0R', 'Neuronic:R_0603_1608Metric', 'RC0603JR-070RL', 'ALL',
                      'ADC_CS_N_DRV', 'ADC_CS_N')
    mutants.append(('02_parallel_jumper_R150', m02_parallel_jumper_r150))

    # 3. Missing series resistor R147 (leaves ADC_PWDN_N_DRV dangling)
    def m03_missing_r147(root, d):
        _remove_comp(root, 'R147')
    mutants.append(('03_missing_R147', m03_missing_r147))

    # 4. Double series resistor chain (R146 -> MID -> R998 -> ADC_MOSI)
    def m04_double_resistor_r146(root, d):
        _move_node(root, 'R146', '2', 'ADC_MOSI_MID')
        _add_resistor(root, 'R998', '82R', 'Neuronic:R_0603_1608Metric', 'RC0603FR-0782RL', 'ALL',
                      'ADC_MOSI_MID', 'ADC_MOSI')
    mutants.append(('04_double_series_R146_R998', m04_double_resistor_r146))

    # 5. Wrong side: pull-up R86 moved onto driver side (ADC_CS_N_DRV instead of ADC_CS_N)
    def m05_wrong_side_r86(root, d):
        _move_node(root, 'R86', '1', 'ADC_CS_N_DRV')
    mutants.append(('05_wrong_side_R86_on_driver', m05_wrong_side_r86))

    # 6. Wrong side: pull-down R118 moved onto driver side (ADC_MOSI_DRV instead of ADC_MOSI)
    def m06_wrong_side_r118(root, d):
        _move_node(root, 'R118', '1', 'ADC_MOSI_DRV')
    mutants.append(('06_wrong_side_R118_on_driver', m06_wrong_side_r118))

    # 7. Wrong side: ADS_CLK trunk member TP2 moved behind R151 onto ADS_CLK_U14
    def m07_wrong_side_tp2_clk(root, d):
        _move_node(root, 'TP2', '1', 'ADS_CLK_U14')
    mutants.append(('07_wrong_side_TP2_on_U14_branch', m07_wrong_side_tp2_clk))

    # 8. Wrong side: R70 moved behind R151 onto ADS_CLK_U14
    def m08_wrong_side_r70_clk(root, d):
        _move_node(root, 'R70', '2', 'ADS_CLK_U14')
    mutants.append(('08_wrong_side_R70_on_U14_branch', m08_wrong_side_r70_clk))

    # 9. Wrong receiver: U15.1 moved onto ADC_CS_N_DRV (before R150)
    def m09_wrong_receiver_u15_on_driver(root, d):
        _move_node(root, 'U15', '1', 'ADC_CS_N_DRV')
    mutants.append(('09_wrong_receiver_U15_on_driver', m09_wrong_receiver_u15_on_driver))

    # 10. Swapped receiver channels (R146.2 -> ADC_START, R149.2 -> ADC_MOSI)
    def m10_swapped_receivers_mosi_start(root, d):
        _move_node(root, 'R146', '2', 'ADC_START')
        _move_node(root, 'R149', '2', 'ADC_MOSI')
    mutants.append(('10_swapped_receivers_R146_R149', m10_swapped_receivers_mosi_start))

    # 11. Wrong value on R150 (changed 73R2 -> 0R)
    def m11_wrong_value_r150(root, d):
        _comp(root, 'R150').find('value').text = '0R'
    mutants.append(('11_wrong_value_R150_0R', m11_wrong_value_r150))

    # 12. Wrong footprint/package on R146 (0603 swapped to 0805)
    def m12_wrong_footprint_r146(root, d):
        _comp(root, 'R146').find('footprint').text = 'Neuronic:R_0805_2012Metric'
    mutants.append(('12_wrong_footprint_R146_0805', m12_wrong_footprint_r146))

    # 13. DNP property set on R151
    def m13_dnp_property_r151(root, d):
        ET.SubElement(_comp(root, 'R151'), 'property', name='dnp', value='')
    mutants.append(('13_dnp_property_R151', m13_dnp_property_r151))

    # 14. Slot-only Variant on R148 (SLOT1 instead of ALL)
    def m14_slot_only_variant_r148(root, d):
        c = _comp(root, 'R148')
        for f in c.findall('fields/field'):
            if f.get('name') == 'Variant':
                f.text = 'SLOT1'
    mutants.append(('14_slot_only_variant_R148', m14_slot_only_variant_r148))

    # 15. Arbitrary unallowlisted resistor bridging SPI_MOSI -> U14.2 (must NOT collapse arbitrary R)
    def m15_unallowlisted_resistor_as_wire(root, d):
        _move_node(root, 'U14', '2', 'SPI_MOSI_ROGUE')
        _add_resistor(root, 'R200', '82R', 'Neuronic:R_0603_1608Metric', 'RC0603FR-0782RL', 'ALL',
                      'SPI_MOSI', 'SPI_MOSI_ROGUE')
    mutants.append(('15_unallowlisted_R200_as_wire', m15_unallowlisted_resistor_as_wire))

    # 16. Swapped pin order on R150 (pin 1 <-> pin 2)
    def m16_swapped_pins_r150(root, d):
        _move_node(root, 'R150', '1', 'ADC_CS_N')
        _move_node(root, 'R150', '2', 'ADC_CS_N_DRV')
    mutants.append(('16_swapped_pins_R150', m16_swapped_pins_r150))

    # 17. Three-pin component / non-R device in allowlist slot R144 (2A 0805 regression check too)
    def m17_non_resistor_3pin_r144(root, d):
        c = _comp(root, 'R144')
        c.find('libsource').set('part', 'C')
        _move_node(root, 'R144', '3', 'GND')
    mutants.append(('17_non_R_3pin_R144', m17_non_resistor_3pin_r144))

    # 18. R145 (0805) with the 0603 MPN. The RC2 half of this mutant (R113 population) is now mutant 70.
    def m18_r145_mpn(root, d):
        _set(root, 'R145', mpn='RC0603FR-0782RL')
    mutants.append(('18_R145_0603_MPN', m18_r145_mpn))

    # 19. Cross-short between two driver nets (ADC_MOSI_DRV merged with ADC_START_DRV)
    def m19_cross_short_drv_nets(root, d):
        _move_node(root, 'U14', '14', 'ADC_MOSI_DRV')
        _move_node(root, 'R149', '1', 'ADC_MOSI_DRV')
    mutants.append(('19_cross_short_MOSI_START_DRV', m19_cross_short_drv_nets))

    # 20. Stale value 82R on R148 (Phase 2D regression guard: R148 must be 120R)
    def m20_stale_value_r148_82r(root, d):
        _comp(root, 'R148').find('value').text = '82R'
    mutants.append(('20_stale_value_R148_82R', m20_stale_value_r148_82r))

    # 21. Stale MPN RC0603FR-0782RL on R148 (Phase 2D regression guard: R148 must be RC0603FR-07120RL)
    def m21_stale_mpn_r148_82r(root, d):
        c = _comp(root, 'R148')
        for f in c.findall('fields/field'):
            if f.get('name') == 'Candidate_MPN':
                f.text = 'RC0603FR-0782RL'
    mutants.append(('21_stale_mpn_R148_RC0603FR_0782RL', m21_stale_mpn_r148_82r))

    # 22. Accidental 120R on R146 (R146 must stay 82R / RC0603FR-0782RL)
    def m22_accidental_120r_on_r146(root, d):
        _comp(root, 'R146').find('value').text = '120R'
    mutants.append(('22_accidental_120R_on_R146', m22_accidental_120r_on_r146))

    # 23. Accidental 120R on R147 (R147 must stay 82R / RC0603FR-0782RL)
    def m23_accidental_120r_on_r147(root, d):
        _comp(root, 'R147').find('value').text = '120R'
    mutants.append(('23_accidental_120R_on_R147', m23_accidental_120r_on_r147))

    # 24. Accidental 120R on R149 (R149 must stay 82R / RC0603FR-0782RL)
    def m24_accidental_120r_on_r149(root, d):
        _comp(root, 'R149').find('value').text = '120R'
    mutants.append(('24_accidental_120R_on_R149', m24_accidental_120r_on_r149))

    # 25. Accidental 120R MPN RC0603FR-07120RL on R146 (prevents silent BOM cross-contamination)
    def m25_accidental_120r_mpn_on_r146(root, d):
        c = _comp(root, 'R146')
        for f in c.findall('fields/field'):
            if f.get('name') == 'Candidate_MPN':
                f.text = 'RC0603FR-07120RL'
    mutants.append(('25_accidental_120R_mpn_on_R146', m25_accidental_120r_mpn_on_r146))

    # 79. A never-fitted part fitted in the data only
    def m79_r113_fitted_in_data(root, d):
        d2 = _sync_design_from_xml(root, d)
        next(p for p in d2['parts'] if p['ref'] == 'R113')['variant'] = 'ALL'
        return d2

    def wrap(fn):
        def mutate(root, d):
            fn(root)
        return mutate
    return ([(name, None, fn) for name, fn in mutants] + [(name, section, wrap(fn)) for name, section, fn in RC3_MUTANTS]
            + [('79_R113_fitted_in_data_only', 'never fitted (RC3)', m79_r113_fitted_in_data)])


def main():
    base_xml = export_netlist()
    base_bytes = base_xml.read_bytes()
    base_design = design()

    report = {'positive_control': None, 'mutants': [], 'passed': 0, 'failed': 0}

    # Positive control: unmodified RC3 netlist MUST PASS with 0 failures
    res, failed = chk.evaluate(base_xml, base_design)
    pos_ok = len(failed) == 0
    report['positive_control'] = {'ok': pos_ok, 'assertions': len(res), 'failed': len(failed)}
    if pos_ok:
        report['passed'] += 1
    else:
        report['failed'] += 1
        print(f'FAIL positive_control: {len(failed)} unexpected failures: {failed[:5]}')

    # Negative controls: every mutant MUST FAIL on at least one semantic (non-data-equivalence) check
    with tempfile.TemporaryDirectory(prefix='a08nettest-') as td:
        for name, section, fn in build_mutants():
            root = ET.fromstring(base_bytes)
            custom_d = fn(root, base_design)
            mut_design = custom_d if custom_d is not None else _sync_design_from_xml(root, base_design)
            mp = Path(td) / f'{name}.xml'
            ET.ElementTree(root).write(mp, encoding='utf-8', xml_declaration=True)
            _, mfailed = chk.evaluate(mp, mut_design)
            semantic_fails = [f for f in mfailed if f['section'] != 'data equivalence']
            sections = sorted({f['section'] for f in semantic_fails})
            ok = bool(sections) and (section is None or section in sections)
            report['mutants'].append({
                'name': name,
                'ok': ok,
                'expected_section': section,
                'failing_sections': sections,
                'semantic_failures': len(semantic_fails),
                'total_failures': len(mfailed),
                'sample_failure': semantic_fails[0] if semantic_fails else None,
            })
            if ok:
                report['passed'] += 1
            else:
                report['failed'] += 1
                print(f'FAIL mutant {name}: expected {section or "any semantic check"}, failing {sections or "none"}')

    out = A08 / 'validation' / 'netlist-negative-tests-a08.json'
    out.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8', newline='\n')
    total = report['passed'] + report['failed']
    print(f'netlist-tests {"PASS" if report["failed"] == 0 else "FAIL"}: {report["passed"]}/{total} '
          f'(1 positive control + {len(report["mutants"])} adversarial negative mutants)')
    return 0 if report['failed'] == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
