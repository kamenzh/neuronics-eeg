#!/usr/bin/env python3
"""A0.7 netlist check (prompt M2 step 3; section 6 checks 16, 21 and 23 on the schematic).

Exports the schematic netlist with kicad-cli (KiCad XML) and asserts every expected connection.
Expectations come from the record, not from this file, wherever the record has a table:
  - U1, all 64 pins: A07_NETS in ads_pin_table_a07.py (= architecture Appendix A, typed from
    TI SBAS499C and cross-checked against A0.6 by the pin-table check);
  - J18 and J19 pad -> net: the two pin-map tables of architecture section 3.2 (check 16);
  - J11 pad -> net: the table of architecture section 4.6.
Lists the prompt states explicitly are asserted as exact member sets:
  - REF_FILTERED, REF_BUF, REF_MOD, BIASINV_OPT (check 21);
  - STACK_PG and D18's orientation (check 23).
Further assertions: every stack bus net reaches the ADC pin it should (directly or through the
named part), each driven bus net has exactly its source resistor (section 6 check 22, netlist
half), supervisor and REF buffer wiring by pin name, diode orientations, every named net reaches
two or more pins, the only one-pin nets are pins the data leaves unconnected, and the netlist
equals the data (design-a07.json) pin for pin.

Additions to the prompt's lists, recorded in the run plan (M2): TP9 on STACK_PG and TP7 on
REF_BUF are test points the record requires (section 6 check 5 legends "PG"; section 10 "TP
REF_BUF test point"). They are asserted here as listed members, not tolerated as extras.

Saves hardware-a0.7/validation/neuronic_a07.net.xml and netlist-checks-a07.json.
Usage:  python hardware-a0.7/tools/check_a07_netlist.py
"""
import json
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from a07_common import A07, design, export_netlist, j11_table, load_netlist, stack_pin_maps  # noqa: E402
from ads_pin_table_a07 import A07_NETS  # noqa: E402

VALID = A07 / 'validation'

# ---- exact member lists stated by the prompt (M2 step 3) -------------------------------------
REF_CHANNEL_INXN = {('U1', p) for p in ('5', '7', '9', '11', '13', '15')}
EXACT = {
    # "REF_FILTERED connects only to the second REF resistor, C9, C15, its BAV199, U11 +IN and R98."
    'REF_FILTERED': {('R18', '2'), ('C9', '1'), ('C15', '1'), ('D9', '3'), ('U11', '3'), ('R98', '1')},
    # "REF_BUF connects only to U11 through R96, J19.3, R97, R98 and its test point."
    'REF_BUF': {('R96', '2'), ('J19', '3'), ('R97', '1'), ('R98', '2'), ('TP7', '1')},
    # "REF_MOD connects only to R97, C90 and the six INxN pins."
    'REF_MOD': {('R97', '2'), ('C90', '1')} | REF_CHANNEL_INXN,
    # "BIASINV_OPT connects only to J19.11 and R58."
    'BIASINV_OPT': {('J19', '11'), ('R58', '2')},
    # C-11 (M6 review E2-01): STACK_PG feeds U10 MR_N so any local U9 AVDD fault stretches the clock
    # stop to U10's 12-28 ms delay; U10 RESET_N drives Y1 OE directly on base-only net Y1_OE with R101.
    'STACK_PG': {('J18', '8'), ('D18', '1'), ('R92', '1'), ('U10', '3'), ('U12', '1'), ('TP9', '1')},
    'Y1_OE': {('U10', '1'), ('Y1', '1'), ('R101', '1')},
    # architecture section 5: U9 UV and OV wired-OR with D18's cathode, R87 pull-up, R85 to GPIO2, TP8
    'PG_LOCAL': {('U9', '1'), ('U9', '6'), ('D18', '3'), ('R87', '1'), ('R85', '1'), ('TP8', '1')},
    # architecture section 5: U12 SENSE from the R99/R100 divider only
    'VBAT_SENSE': {('R99', '2'), ('R100', '1'), ('U12', '5')},
    'REF_BUF_DRV': {('U11', '1'), ('U11', '4'), ('R96', '1')},
}

# ---- stack bus: J18/J19 net -> ADC pin, directly or through one named part (architecture 3-4) --
BUS_TO_ADC = {
    'ADS_START': ('38', None), 'ADS_RESET_N': ('36', None), 'ADS_PWDN_N': ('35', None),
    'SPI_MOSI': ('34', None), 'SPI_SCLK': ('40', None), 'ADS_CLK': ('37', None),
    'SPI_MISO': ('43', 'R54'),                     # 1 k DOUT contention limiter
    'ADS_CS1_N': ('39', 'R80'), 'ADS_CS2_N': ('39', 'R81'), 'ADS_CS3_N': ('39', 'R82'),
    'MARK': ('42', 'R76'),
    'BIASINV_OPT': ('61', 'R58'),
}
# driven bus nets and their source resistor (section 6 check 22); the far side is the driver pin
SOURCE = {'SPI_SCLK': 'R41', 'SPI_MOSI': 'R42', 'ADS_CS1_N': 'R43', 'ADS_RESET_N': 'R44',
          'ADS_START': 'R45', 'ADS_PWDN_N': 'R46', 'ADS_CS2_N': 'R141', 'ADS_CS3_N': 'R142',
          'MARK': 'R95', 'ADS_CLK': 'R70'}
DRIVERS = {'U4', 'U5', 'U7', 'U8', 'Y1'}
# CS bus pull-downs (2.7 k, architecture 4.2) and the CS3 A-side pull-up (4.6)
PULLS = {'ADS_CS1_N': ('R30', 'GND'), 'ADS_CS2_N': ('R130', 'GND'), 'ADS_CS3_N': ('R89', 'GND'),
         'HOST_ADS_CS3_N': ('R90', 'HOST_3V3')}

# ---- wiring by pin name (datasheet names on the symbols; check_padmap_a07.py ties names to pads)
BY_NAME = {
    'U9': {'UV': 'PG_LOCAL', 'OV': 'PG_LOCAL', 'SENSE': 'AVDD_5V', 'SET': 'DVDD_3V3', 'VDD': 'DVDD_3V3', 'GND': 'GND'},
    'U10': {'~{RESET}': 'Y1_OE', 'SENSE': 'DVDD_3V3', 'VDD': 'DVDD_3V3', 'GND': 'GND', '~{MR}': 'STACK_PG', 'CT': None},
    'U12': {'~{RESET}': 'STACK_PG', 'SENSE': 'VBAT_SENSE', 'VDD': 'DVDD_3V3', 'GND': 'GND', '~{MR}': None, 'CT': None},
    'U11': {'+IN': 'REF_FILTERED', '-IN': 'REF_BUF_DRV', 'OUT': 'REF_BUF_DRV', 'V+': 'AVDD_5V', 'V-': 'GND'},
    'Y1': {'OE': 'Y1_OE', 'OUT': 'Y1_OUT', 'VDD': 'DVDD_3V3', 'GND': 'GND'},
    # diodes: anode -> cathode (architecture 5, 8.5, 2.3)
    'D18': {'A': 'STACK_PG', 'K': 'PG_LOCAL'},
    'D17': {'A': 'VREFP', 'K': 'AVDD_5V'},
    'D19': {'A': 'AVDD_5V', 'K': 'VBAT'},
    'D15': {'A': 'DVDD_3V3', 'K': 'MARK_PU'},
}
TWO_PIN = {'R99': ('VBAT', 'VBAT_SENSE'), 'R100': ('VBAT_SENSE', 'GND'), 'R92': ('STACK_PG', 'DVDD_3V3'),
           'R101': ('Y1_OE', 'DVDD_3V3'),
           'R87': ('PG_LOCAL', 'DVDD_3V3'), 'R85': ('PG_LOCAL', 'GPIO2_PG'), 'R86': ('ADS_CS_LOCAL_N', 'DVDD_3V3'),
           'R97': ('REF_BUF', 'REF_MOD'), 'C90': ('REF_MOD', 'GND'), 'R96': ('REF_BUF_DRV', 'REF_BUF'),
           'R58': ('BIASINV', 'BIASINV_OPT'), 'R98': ('REF_FILTERED', 'REF_BUF')}


def pin_names(path):
    t = ET.parse(path)
    lib = {(lp.get('lib'), lp.get('part')): {p.get('num'): p.get('name') for p in lp.findall('pins/pin')}
           for lp in t.findall('libparts/libpart')}
    out = {}
    for c in t.findall('components/comp'):
        src = c.find('libsource')
        out[c.get('ref')] = lib.get((src.get('lib'), src.get('part')), {})
    return out


def main():
    VALID.mkdir(exist_ok=True)
    tmp = export_netlist()
    saved = VALID / 'neuronic_a07.net.xml'
    shutil.copyfile(tmp, saved)
    pin, members, comps = load_netlist(saved)
    names = pin_names(saved)
    results = []

    def check(section, ok, what):
        results.append(dict(section=section, ok=bool(ok), what=what))

    def net_of(ref, num):
        n = pin.get((ref, num))
        return None if n is None or n.startswith('unconnected-') else n

    # 1. U1, 64 pins against the pin table
    for num, (net, _note) in sorted(A07_NETS.items()):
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

    # 5. bus nets reach J18/J19 and the right ADC pin
    for net, (adc, via) in BUS_TO_ADC.items():
        on_stack = any(r in ('J18', 'J19') for r, _ in members.get(net, ()))
        check('bus reach', on_stack, f'{net} on J18/J19: {on_stack}')
        if via is None:
            ok = ('U1', adc) in members.get(net, ())
            check('bus reach', ok, f'{net} -> U1.{adc} directly: {ok}')
        else:
            a, b = net_of(via, '1'), net_of(via, '2')
            far = b if a == net else a if b == net else None
            ok = far is not None and net_of('U1', adc) == far
            check('bus reach', ok, f'{net} -> {via} -> {far} -> U1.{adc} ({net_of("U1", adc)})')
    # STACK_PG reaches GPIO2 through D18 and R85 (architecture 5)
    ok = net_of('D18', '3') == 'PG_LOCAL' and {net_of('R85', '1'), net_of('R85', '2')} == {'PG_LOCAL', net_of('U1', '44')}
    check('bus reach', ok, f'STACK_PG -> D18 -> PG_LOCAL -> R85 -> U1.44 ({net_of("U1", "44")})')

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
    data = {p['ref']: p['nets'] for p in design()['parts']}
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
    (VALID / 'netlist-checks-a07.json').write_text(json.dumps(dict(
        tool='hardware-a0.7/tools/check_a07_netlist.py', netlist='hardware-a0.7/validation/neuronic_a07.net.xml',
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
