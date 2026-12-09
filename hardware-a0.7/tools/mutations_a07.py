#!/usr/bin/env python3
"""Mutation tests for the A0.7 checks (prompt section 6, "Mutation tests").

Every test runs in a disposable `git worktree add --detach` copy of HEAD, never in the saved
design. The current hardware-a0.7/ tree (committed or not) is copied over the disposable copy so
the tools under test are the ones on disk. For each test the runner:
  1. runs the matching check on the unmodified copy and requires PASS (exit 0);
  2. makes one deliberate fault;
  3. runs the check again and requires FAIL (non-zero exit);
  4. records both results in hardware-a0.7/validation/mutations-a07.json.
The disposable worktree is removed afterwards. A check with no recorded failing mutation does
not count as passing (run_checks_a07.py reads this file).

Usage:  python hardware-a0.7/tools/mutations_a07.py [--only NAME ...] [--keep]
"""
import argparse
import datetime
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

A07 = Path(__file__).resolve().parents[1]
ROOT = A07.parent
RECORD = A07 / 'validation' / 'mutations-a07.json'
PY = sys.executable
KIPY = 'C:/Program Files/KiCad/10.0/bin/python.exe'   # checks that import pcbnew start with 'KIPY'


def interp(cmd):
    return [KIPY, *cmd[1:]] if cmd[0] == 'KIPY' else [PY, *cmd]


def git(*args, cwd=ROOT, check=True):
    return subprocess.run(['git', '-C', str(cwd), *args], capture_output=True, text=True,
                          encoding='utf-8', check=check).stdout


def run(cmd, cwd):
    p = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, encoding='utf-8',
                       errors='replace')
    out = (p.stdout + p.stderr).strip().splitlines()
    return p.returncode, out


# ---- mutation definitions -------------------------------------------------------------------
# Each entry: name -> (check id, check command relative to the copy, mutation function, text).
# A mutation function receives the copy's root Path and makes exactly one fault.

def _edit_a06_file(root):
    p = root / 'hardware-a0.6' / 'design-a06.json'
    p.write_text(p.read_text(encoding='utf-8') + ' ', encoding='utf-8')


def _untracked_in_tools(root):
    (root / 'tools' / 'mutation_probe.txt').write_text('probe\n', encoding='utf-8')


def _commit_firmware_change(root):
    p = root / 'firmware' / 'README.md'
    p.write_text(p.read_text(encoding='utf-8') + '\nmutation\n', encoding='utf-8')
    git('add', 'firmware/README.md', cwd=root)
    git('-c', 'user.name=mutation', '-c', 'user.email=mutation@invalid', 'commit', '-q', '-m',
        'mutation: firmware change', cwd=root)


def _delete_a05_file(root):
    (root / 'hardware' / 'kicad' / 'neuronic.kicad_pcb').unlink()


def _status_file_without_m7(root):
    p = root / 'docs' / 'STATUS.md'
    p.write_text(p.read_text(encoding='utf-8') + '\nmutation\n', encoding='utf-8')


def _replace_in(root, rel, old, new):
    p = root / rel
    s = p.read_text(encoding='utf-8')
    if s.count(old) != 1:
        raise RuntimeError(f'mutation anchor not unique in {rel}: {old!r}')
    p.write_text(s.replace(old, new), encoding='utf-8', newline='\n')


CALC = 'hardware-a0.7/tools/stack_calcs_a07.py'


def _calc_vbat_divider(root):
    # 140 k top resistor: the VBAT trip rises to 5.97-6.22 V, leaving < 0.55 V for host-induced sag.
    _replace_in(root, CALC, 'r_top, r_bot = 127e3, 10e3', 'r_top, r_bot = 140e3, 10e3')


def _calc_vbat_margin(root):
    # 124 k top resistor (the E96 step below): margin 0.19 V, under check 23's 0.2 V.
    _replace_in(root, CALC, 'r_top, r_bot = 127e3, 10e3', 'r_top, r_bot = 124e3, 10e3')


def _calc_avdd_window(root):
    # a 4.75 V UV threshold: the TPS3702 could trip below the ADS1299's 4.75 V minimum.
    _replace_in(root, CALC, 'UV_NOM, OV_NOM, W_ACC, W_HYS = 4.80,', 'UV_NOM, OV_NOM, W_ACC, W_HYS = 4.75,')


def _calc_cs_pulldown(root):
    # back to a 10 k CS pull-down: three duplicate links leave CS above VIL at power-up.
    _replace_in(root, CALC, 'R_CS_PULLDOWN = 2.7e3', 'R_CS_PULLDOWN = 10e3')


def _calc_standoff(root):
    # 14 mm standoffs: the ESQ tails engage the socket below by less than the 3.68 mm minimum.
    _replace_in(root, CALC, 'STANDOFF = 12.0', 'STANDOFF = 14.0')


def _calc_one_bleed(root):
    # a 1 k bleed instead of 499 ohm: the power-off injection bound exceeds 0.25 V.
    _replace_in(root, CALC, 'R_BLEED_HIGH = 509.0', 'R_BLEED_HIGH = 1020.0')


def _calc_bat54_vf(root):
    # a 0.8 V diode: STACK_PG low reaches 1.05 V (TPS3702 VOL + VF), above the oscillator's OE VIL.
    _replace_in(root, CALC, 'BAT54_VF_1MA = 0.32', 'BAT54_VF_1MA = 0.80')


def _calc_stale_saved_output(root):
    p = root / 'hardware-a0.7' / 'validation' / 'stack-calcs-a07.txt'
    p.write_text(p.read_text(encoding='utf-8').replace('0.213 V', '0.203 V'), encoding='utf-8', newline='\n')


def _pins_rename(root):
    # a wrong pin name in the typed TI table (DOUT on pin 44) must be caught against A0.6.
    _replace_in(root, 'hardware-a0.7/tools/ads_pin_table_a07.py',
                "44: ('GPIO2', 'Digital input/output', 6)", "44: ('DOUT', 'Digital input/output', 6)")


# ---- M2 helpers: edit the data in the copy, regenerate the copy's schematic (and BOMs) ---------

def _regen(root, bom=False):
    for args in [['hardware-a0.7/tools/generate_a07.py', '--overwrite']] + \
            ([['hardware-a0.7/tools/bom_variants_a07.py']] if bom else []):
        rc, out = run([PY, *args], root)
        if rc:
            raise RuntimeError(f'regeneration failed in the copy: {args[0]}: {out[-3:]}')


def _edit_json(root, rel, fn):
    p = root / rel
    d = json.loads(p.read_text(encoding='utf-8'))
    fn(d)
    p.write_text(json.dumps(d, indent=1, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')


def _part(d, ref):
    return next(x for x in d['parts'] if x['ref'] == ref)


def _group(d, ref):
    return next(g for g in d['groups'] if ref in g['references'])


DESIGN, PARTS = 'hardware-a0.7/design-a07.json', 'hardware-a0.7/parts-a07.json'


def _design(fn, regen=True, bom=False):
    def mutate(root):
        _edit_json(root, DESIGN, fn)
        if regen:
            _regen(root, bom)
    return mutate


def _swap_nets(ref, a, b):
    def fn(d):
        n = _part(d, ref)['nets']
        n[a], n[b] = n[b], n[a]
    return fn


def _set_net(ref, num, net):
    def fn(d):
        _part(d, ref)['nets'][num] = net
    return fn


def _set_variant(**variants):
    def fn(d):
        for ref, v in variants.items():
            _part(d, ref)['variant'] = v
    return fn


def _drop_vbat_flag(d):
    d['flags'] = [f for f in d['flags'] if f['net'] != 'VBAT']


def _erc_extra_ignore(root):
    _edit_json(root, 'hardware-a0.7/kicad/neuronic_a07.kicad_pro',
               lambda p: p.setdefault('erc', {}).setdefault('rule_severities', {}).update(power_pin_not_driven='ignore'))


def _fresh_hand_edit(root):
    _replace_in(root, 'hardware-a0.7/kicad/inputs.kicad_sch', '(property "Value" "100R 1206"', '(property "Value" "120R 1206"')


def _fresh_data_only(root):
    _edit_json(root, PARTS, lambda d: _group(d, 'R96').update(value='120R 1206'))


def _bom_hand_edit(root):
    _replace_in(root, 'hardware-a0.7/bom/bom-a07-slot2.csv', 'SLOT2,FIT', 'SLOT2,DNP')


def _r72_fitted(root):
    _edit_json(root, PARTS, lambda d: _group(d, 'R72').update(dnp=False, value='10k'))
    _edit_json(root, DESIGN, _set_variant(R72='ALL'))
    _regen(root, bom=True)


def _record_u11_all(root):
    _replace_in(root, 'docs/A0_7_STACK_ARCHITECTURE.md',
                '| U11 | OPA376AIDBVR REF buffer (alternate OPA388IDBVR) | base |',
                '| U11 | OPA376AIDBVR REF buffer (alternate OPA388IDBVR) | all |')


def _bleeds_1k(root):
    _edit_json(root, PARTS, lambda d: _group(d, 'R50').update(value='1k'))
    _regen(root)


def _series_47k(root):
    def fn(d):
        g = _group(d, 'R1')
        g['value'] = '47k'
    _edit_json(root, PARTS, fn)
    _regen(root)


def _footprint_edit(rel_fp, old, new):
    def mutate(root):
        _replace_in(root, f'hardware-a0.7/kicad/Neuronic.pretty/{rel_fp}.kicad_mod', old, new)
    return mutate


def _sot23_6_mirror(root):
    p = root / 'hardware-a0.7/kicad/Neuronic.pretty/SOT-23-6.kicad_mod'
    s = p.read_text(encoding='utf-8')
    s = s.replace('(pad "1" ', '(pad "X" ').replace('(pad "3" ', '(pad "1" ').replace('(pad "X" ', '(pad "3" ')
    p.write_text(s, encoding='utf-8', newline='\n')


def _tps3808_symbol(root):
    _replace_in(root, 'hardware-a0.7/tools/generate_a07.py', "('5', 'SENSE', 'input', -10.16, 0, 0), ('6', 'VDD',",
                "('5', 'VDD', 'input', -10.16, 0, 0), ('6', 'SENSE',")
    _regen(root)


# ---- M3 helpers: edit the copy's board (as a hand edit in KiCad would) or the mechanics data ----

BOARD = 'hardware-a0.7/kicad/neuronic_a07.kicad_pcb'
MECH = 'hardware-a0.7/mechanics-a07.json'
BOARD_EDIT_HEAD = '''import sys
import pcbnew as k
path = sys.argv[1]
b = k.LoadBoard(path)
fps = {f.GetReference(): f for f in b.GetFootprints()}
def at(x, y):
    return k.VECTOR2I(k.FromMM(x), k.FromMM(y))
def text(s):
    hits = [d for d in b.GetDrawings() if isinstance(d, k.PCB_TEXT) and d.GetText() == s]
    assert len(hits) == 1, s
    return hits[0]
'''


def _board(code):
    """Edit the copy's board with KiCad's Python; `code` sees b, k, fps, at() and text()."""
    def mutate(root):
        script = root.parent / 'board_mutation.py'
        script.write_text(BOARD_EDIT_HEAD + code + '\nk.SaveBoard(path, b)\n', encoding='utf-8')
        rc, out = run([KIPY, str(script), str(root / BOARD)], root)
        if rc:
            raise RuntimeError(f'board edit failed in the copy: {out[-3:]}')
    return mutate


def _mech(fn):
    def mutate(root):
        _edit_json(root, MECH, fn)
    return mutate


def _mech_set(mpn, **kv):
    return _mech(lambda d: d['parts'][mpn].update(kv))


def _asm_page_cut(root):
    # the whole-board page starts at x 55: the jack bodies (x >= 48.97) are cut, so J1-J10 lose their labels.
    _replace_in(root, 'hardware-a0.7/tools/assembly_drawing_a07.py', "('Whole board, top side', 48.0, 49.0,",
                "('Whole board, top side', 55.0, 49.0,")


def _drop_zip_member(root, rel_zip, drop_name):
    import zipfile
    zp = root / rel_zip
    with zipfile.ZipFile(zp, 'r') as zin:
        items = {n: zin.read(n) for n in zin.namelist() if n != drop_name}
    with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as zout:
        for n, data in items.items():
            zout.writestr(n, data)


CU_HELPERS = '''def xy(v):
    return (k.ToMM(v.x), k.ToMM(v.y))
def pts(t):
    return xy(t.GetStart()), xy(t.GetEnd())
def mid(t):
    (a, c), (d, e) = pts(t)
    return ((a + d) / 2, (c + e) / 2)
def longest(net, layer):
    ts = [t for t in b.GetTracks() if t.GetClass() == 'PCB_TRACK' and t.GetNetname() == net
          and (layer is None or b.GetLayerName(t.GetLayer()) == layer)]
    assert ts, f'no {net} track on {layer}'
    return max(ts, key=lambda t: t.GetLength())
def track(net, layer, w, a, c):
    t = k.PCB_TRACK(b); t.SetStart(at(*a)); t.SetEnd(at(*c)); t.SetLayer(b.GetLayerID(layer))
    t.SetWidth(k.FromMM(w)); t.SetNet(b.FindNet(net)); b.Add(t)
def via(net, p):
    v = k.PCB_VIA(b); v.SetPosition(at(*p)); v.SetWidth(k.FromMM(0.6)); v.SetDrill(k.FromMM(0.3))
    v.SetLayerPair(k.F_Cu, k.B_Cu); v.SetNet(b.FindNet(net)); b.Add(v)
'''


def _edit_zip_and_manifest(root, zip_rel, member, fn, manifest_bucket):
    import hashlib
    import zipfile
    zp = root / zip_rel
    with zipfile.ZipFile(zp) as z:
        items = {n: z.read(n) for n in z.namelist()}
    items[member] = fn(items[member])
    with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
        for n, data in sorted(items.items()):
            z.writestr(n, data)
    mp = root / 'hardware-a0.7' / 'fabrication' / 'A0.7' / 'manifest.json'
    m = json.loads(mp.read_text(encoding='utf-8'))
    m[manifest_bucket][member] = hashlib.sha256(items[member]).hexdigest()
    m['archives'][zp.name] = hashlib.sha256(zp.read_bytes()).hexdigest()
    mp.write_text(json.dumps(m, indent=2) + '\n', encoding='utf-8', newline='\n')


def _cu(code):
    """A copper fault on the copy's board (CU_HELPERS available)."""
    return _board(CU_HELPERS + code)


PLACE = ['KIPY', 'hardware-a0.7/tools/check_placement_a07.py']
COPPER = ['KIPY', 'hardware-a0.7/tools/check_routing_a07.py']
SILK = ['KIPY', 'hardware-a0.7/tools/check_silk_a07.py']
MECHCHK = ['KIPY', 'hardware-a0.7/tools/check_mech_a07.py']
PRESERVE = ['hardware-a0.7/tools/check_preserved_a07.py']
CALC_CHECK = ['hardware-a0.7/tools/check_calcs_a07.py']
PINS = ['hardware-a0.7/tools/ads_pin_table_a07.py']
MUTATIONS = {
    'preservation-a06-edit': ('preservation', PRESERVE, _edit_a06_file,
                              'append one space to hardware-a0.6/design-a06.json (working tree)'),
    'preservation-untracked-tools': ('preservation', PRESERVE, _untracked_in_tools,
                                     'add untracked tools/mutation_probe.txt'),
    'preservation-commit-firmware': ('preservation', PRESERVE, _commit_firmware_change,
                                     'commit a change to firmware/README.md'),
    'preservation-delete-a05': ('preservation', PRESERVE, _delete_a05_file,
                                'delete hardware/kicad/neuronic.kicad_pcb (A0.5 board)'),
    'preservation-status-before-m7': ('preservation', PRESERVE, _status_file_without_m7,
                                      'edit docs/STATUS.md without --m7'),
    'calculator-vbat-divider': ('calculator', CALC_CHECK, _calc_vbat_divider,
                                'VBAT divider top 127 k -> 140 k (host-sag headroom below 0.55 V)'),
    'calculator-vbat-margin': ('calculator', CALC_CHECK, _calc_vbat_margin,
                               'VBAT divider top 127 k -> 124 k (margin 0.19 V, check 23 needs > 0.2 V)'),
    'calculator-avdd-window': ('calculator', CALC_CHECK, _calc_avdd_window,
                               'TPS3702 UV nominal 4.80 -> 4.75 V (can trip below 4.75 V)'),
    'calculator-cs-pulldown': ('calculator', CALC_CHECK, _calc_cs_pulldown,
                               'CS bus pull-down 2.7 k -> 10 k (three duplicate links above VIL)'),
    'calculator-standoff': ('calculator', CALC_CHECK, _calc_standoff,
                            'standoffs 12 -> 14 mm (ESQ insertion below 3.68 mm)'),
    'calculator-bleed': ('calculator', CALC_CHECK, _calc_one_bleed,
                         '499 ohm bleeds -> 1 k (injection bound above 0.25 V)'),
    'calculator-bat54': ('calculator', CALC_CHECK, _calc_bat54_vf,
                         'BAT54 VF 0.32 -> 0.80 V (STACK_PG low reaches 1.05 V)'),
    'calculator-stale-output': ('calculator', CALC_CHECK, _calc_stale_saved_output,
                                'saved calculator output edited (0.213 -> 0.203 V)'),
    'pin-table-wrong-name': ('pin-table', PINS, _pins_rename,
                             'typed TI name for pin 44 changed to DOUT'),
    # ---- M2 ----
    'erc-no-vbat-flag': ('erc', ['hardware-a0.7/tools/check_erc_a07.py'], _design(_drop_vbat_flag),
                         'VBAT PWR_FLAG removed from the data, schematic regenerated'),
    'erc-extra-ignored-rule': ('erc', ['hardware-a0.7/tools/check_erc_a07.py'], _erc_extra_ignore,
                               'project file sets power_pin_not_driven to ignore'),
    'erc-cli-fails-stale-report': ('erc', ['hardware-a0.7/tools/check_erc_a07.py'],
                                   lambda root: _replace_in(root, 'hardware-a0.7/tools/check_erc_a07.py',
                                                            'from a07_common import A07, KICAD_CLI, SCH  # noqa: E402',
                                                            'from a07_common import A07, KICAD_CLI, SCH  # noqa: E402\n'
                                                            "KICAD_CLI = 'git'"),
                                   'ERC run fails (CLI replaced by a command that exits 1) after the clean run left a '
                                   'clean report (review MR-03)'),
    'fresh-hand-edit': ('fresh', ['hardware-a0.7/tools/check_fresh_a07.py'], _fresh_hand_edit,
                        'R96 value hand-edited in inputs.kicad_sch'),
    'fresh-data-not-regenerated': ('fresh', ['hardware-a0.7/tools/check_fresh_a07.py'], _fresh_data_only,
                                   'R96 value changed in parts-a07.json, schematic not regenerated'),
    'bom-stale': ('bom-fresh', ['hardware-a0.7/tools/bom_variants_a07.py', '--check'], _design(_set_variant(R83=['SLOT1']), regen=False),
                  'R83 variant changed in the data, BOMs not regenerated'),
    'bom-hand-edit': ('bom-fresh', ['hardware-a0.7/tools/bom_variants_a07.py', '--check'], _bom_hand_edit,
                      'slot 2 BOM hand-edited: R81 FIT -> DNP'),
    'netlist-j18-miso-mosi': ('C16+C21+C23-netlist', ['hardware-a0.7/tools/check_a07_netlist.py'], _design(_swap_nets('J18', '16', '17')),
                              'J18 pins 16/17 (MISO/MOSI) swapped in the data, regenerated'),
    'netlist-d18-reversed': ('C16+C21+C23-netlist', ['hardware-a0.7/tools/check_a07_netlist.py'], _design(_swap_nets('D18', '1', '3')),
                             'D18 anode and cathode swapped in the data, regenerated'),
    'netlist-tp7-on-ref-mod': ('C16+C21+C23-netlist', ['hardware-a0.7/tools/check_a07_netlist.py'], _design(_set_net('TP7', '1', 'REF_MOD')),
                               'TP7 moved from REF_BUF to REF_MOD in the data, regenerated'),
    'netlist-u1-cs-sclk': ('C16+C21+C23-netlist', ['hardware-a0.7/tools/check_a07_netlist.py'], _design(_swap_nets('U1', '39', '40')),
                           'U1 pins 39/40 (CS/SCLK) swapped in the data, regenerated'),
    'netlist-mark-no-source-r': ('C16+C21+C23-netlist', ['hardware-a0.7/tools/check_a07_netlist.py'], _design(_set_net('U8', '4', 'MARK')),
                                 'U8 output moved onto MARK (R95 bypassed) in the data, regenerated'),
    'variants-two-cs-links': ('C9+C19-variants', ['hardware-a0.7/tools/check_variants_a07.py'],
                              _design(_set_variant(R81=['SLOT1', 'SLOT2']), bom=True),
                              'R81 fitted on slot 1 too (two CS links), schematic and BOMs regenerated'),
    'variants-strap-swap': ('C9+C19-variants', ['hardware-a0.7/tools/check_variants_a07.py'],
                            _design(_set_variant(R83=['SLOT2', 'SLOT3'], R84=['SLOT1', 'SLOT3']), bom=True),
                            'R83/R84 slot lists swapped, schematic and BOMs regenerated'),
    'variants-r72-fitted': ('C9+C19-variants', ['hardware-a0.7/tools/check_variants_a07.py'], _r72_fitted,
                            'R72 (record: DNP) fitted on all boards, schematic and BOMs regenerated'),
    'variants-bom-hand-edit': ('C9+C19-variants', ['hardware-a0.7/tools/check_variants_a07.py'], _bom_hand_edit,
                               'slot 2 BOM hand-edited: R81 FIT -> DNP'),
    'variants-record-10': ('C9+C19-variants', ['hardware-a0.7/tools/check_variants_a07.py'], _record_u11_all,
                           'architecture section 10 says U11 fitted on all boards'),
    'injection-bleeds-1k': ('C20-injection', ['hardware-a0.7/tools/check_contact_faults_a07.py'], _bleeds_1k,
                            'R50/R52 bleeds 499R -> 1k, regenerated'),
    'injection-series-47k': ('C20-injection', ['hardware-a0.7/tools/check_contact_faults_a07.py'], _series_47k,
                             'channel series resistors 100k -> 47k, regenerated'),
    'injection-clamp-to-dvdd': ('C20-injection', ['hardware-a0.7/tools/check_contact_faults_a07.py'], _design(_set_net('D3', '2', 'DVDD_3V3')),
                                'D3 clamp moved from AVDD to DVDD in the data, regenerated'),
    'padmap-esq-drill': ('padmap', ['hardware-a0.7/tools/check_padmap_a07.py'],
                         _footprint_edit('Samtec_ESQ-112-13-G-D_2x12_P2.54mm', '(pad "7" thru_hole circle (at 7.62 0) (size 1.7 1.7) (drill 1.02)',
                                         '(pad "7" thru_hole circle (at 7.62 0) (size 1.7 1.7) (drill 0.9)'),
                         'ESQ 2x12 pad 7 drill 1.02 -> 0.9 in the bundled footprint'),
    'padmap-jst-drill': ('padmap', ['hardware-a0.7/tools/check_padmap_a07.py'],
                         _footprint_edit('JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical',
                                         '(at 2.5 0)\n\t\t(size 1.7 2)\n\t\t(drill 1)',
                                         '(at 2.5 0)\n\t\t(size 1.7 2)\n\t\t(drill 0.9)'),
                         'J12/J17 XH pad 2 drill 1.0 -> 0.9 (V-05)'),
    'padmap-sot23-6-mirror': ('padmap', ['hardware-a0.7/tools/check_padmap_a07.py'], _sot23_6_mirror,
                              'SOT-23-6 pads 1 and 3 exchanged in the bundled footprint'),
    'padmap-tps3808-symbol': ('padmap', ['hardware-a0.7/tools/check_padmap_a07.py'], _tps3808_symbol,
                              'TPS3808 symbol pin names 5/6 swapped in the generator, regenerated'),
    # ---- M3 ----
    'placement-source-r-far': ('C22-placement', PLACE, _board("fps['R42'].SetPosition(at(115.0, 96.6))"),
                               'R42 (MOSI source resistor) moved 3 mm away from U4 on the board (check 22)'),
    'placement-drc-fails-stale-report': ('C22-placement', PLACE,
                                         lambda root: _replace_in(root, 'hardware-a0.7/tools/check_placement_a07.py',
                                                                  "KICAD_CLI = 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe'",
                                                                  "KICAD_CLI = 'git'"),
                                         'DRC run fails (CLI replaced by a command that exits 1) after the clean run '
                                         'left a clean report (review MR-03)'),
    'placement-hole-symmetric': ('C22-placement', PLACE, _board("fps['H1'].SetPosition(at(54.0, 54.0))"),
                                 'H1 moved onto the symmetric pattern on the board (C-06 offset lost)'),
    'placement-jacks-swapped': ('C22-placement', PLACE,
                                _board("p1, p2 = fps['J1'].GetPosition(), fps['J2'].GetPosition()\n"
                                       "fps['J1'].SetPosition(p2)\nfps['J2'].SetPosition(p1)"),
                                'jacks J1 (CH1) and J2 (CH2) exchanged on the board (jack order)'),
    'placement-bottom-side': ('C22-placement', PLACE,
                              _board("f = fps['R31']\nf.Flip(f.GetPosition(), k.FLIP_DIRECTION_TOP_BOTTOM)"),
                              'R31 flipped to the bottom side on the board'),
    'placement-courtyard-overlap': ('C22-placement', PLACE, _board("fps['C39'].SetPosition(at(109.0, 98.8))"),
                                    'C39 moved onto R54 on the board (DRC courtyard overlap)'),
    'silk-legend-missing': ('C5+C6+C11-silk', SILK, _board("b.Remove(text('STACK ONLY WITH POWER OFF'))"),
                            'legend "STACK ONLY WITH POWER OFF" deleted from the board (check 5)'),
    'silk-slot-table-wrong': ('C5+C6+C11-silk', SILK, _board("text('R84').SetText('R83')"),
                              'slot table row 2 strap cell R84 -> R83 on the board (check 5)'),
    'silk-reference-ambiguous': ('C5+C6+C11-silk', SILK, _board("fps['R80'].Reference().SetPosition(at(112.4, 104.0))"),
                                 'R80 silkscreen reference moved beside R81 on the board (check 6)'),
    'silk-small-text': ('C5+C6+C11-silk', SILK,
                        _board("t = text('GND')\nt.SetTextSize(k.VECTOR2I(k.FromMM(0.8), k.FromMM(0.8)))"),
                        'test-point legend GND 1.0 -> 0.8 mm high on the board (check 11)'),
    'mech-height-missing': ('C17+C18-mech', MECHCHK, _mech(lambda d: d['parts'].pop('BAT54,215')),
                            'BAT54 row deleted from mechanics-a07.json (no sourced height)'),
    'mech-jack-taller': ('C17+C18-mech', MECHCHK, _mech_set('8R003661901F', h=9.0),
                         'jack height 6.65 -> 9.0 mm in mechanics-a07.json (hits the pins of the jack above)'),
    'mech-standoff-11': ('C17+C18-mech', MECHCHK, _mech(lambda d: d['stack']['standoff'].update(length=11.0)),
                         'standoffs 12 -> 11 mm in mechanics-a07.json (shorter than the ESQ body)'),
    'mech-holes-symmetric': ('C17+C18-mech', MECHCHK, _board("fps['H1'].SetPosition(at(54.0, 54.0))"),
                             'H1 moved onto the symmetric pattern on the board (a rotated board passes the studs)'),
    'mech-part-at-standoff': ('C17+C18-mech', MECHCHK, _board("fps['TP9'].SetPosition(at(142.0, 143.0))"),
                              'TP9 moved within 3 mm of H3 on the board (standoff hex keepout)'),
    'mech-clip-on-expansion': ('C17+C18-mech', MECHCHK, _mech_set('8R003661901F', clip=True),
                               'jack leads marked clipped in mechanics-a07.json (jacks are on every board)'),
    'variants-board-dnp-attribute': ('C9+C19-variants', ['hardware-a0.7/tools/check_variants_a07.py'],
                                     _board("fps['R58'].SetDNP(False)"),
                                     'R58 DNP attribute cleared on the board'),
    'variants-board-variant-field': ('C9+C19-variants', ['hardware-a0.7/tools/check_variants_a07.py'],
                                     _board("fps['R81'].SetField('Variant', 'SLOT1')"),
                                     'R81 Variant field SLOT2 -> SLOT1 on the board'),
    'bom-placement-stale': ('bom-fresh', ['hardware-a0.7/tools/bom_variants_a07.py', '--check'],
                            _board("fps['R31'].SetPosition(at(101.2, 139.5))"),
                            'R31 moved 0.5 mm on the board, placement files not regenerated'),
    'mech-tall-part-under-lead': ('C17+C18-mech', MECHCHK, _mech_set('8R003661901F', below=7.0),
                                  'jack pins 4.32 -> 7.0 mm below the body in mechanics-a07.json (11.05 mm limit)'),
    'assembly-page-cuts-jacks': ('C10-assembly', ['hardware-a0.7/tools/assembly_drawing_a07.py'], _asm_page_cut,
                                 'whole-board page starts at x 55 mm: jack labels cut'),
    # ---- M4 ----
    'copper-jack-link-via': ('C1-4+C7+C8+C14-16+C21+C23-copper', COPPER,
                             _cu("t = longest('CONTACT_3', 'F.Cu'); m = mid(t); via('CONTACT_3', m)"),
                             'a via added on the J3 jack link (CONTACT_3)'),
    'copper-ref-filtered-via': ('C1-4+C7+C8+C14-16+C21+C23-copper', COPPER,
                                _cu("t = longest('REF_FILTERED', 'F.Cu'); via('REF_FILTERED', mid(t))"),
                                'a via added on the REF_FILTERED path'),
    'copper-ref-chain-moved': ('C1-4+C7+C8+C14-16+C21+C23-copper', COPPER,
                               _cu("fps['R18'].Move(at(0.3, 0))"),
                               'R18 moved 0.3 mm: the REF chain no longer matches channel 1'),
    'copper-gnd-near-ref-path': ('C1-4+C7+C8+C14-16+C21+C23-copper', COPPER,
                                 _cu("t = max((x for x in b.GetTracks() if x.GetClass() == 'PCB_TRACK' and x.GetNetname() == 'REF_FILTERED'\n"
                                     "         and b.GetLayerName(x.GetLayer()) == 'F.Cu' and min(pts(x)[0][0], pts(x)[1][0]) >= 88.2),\n"
                                     "        key=lambda x: x.GetLength()); (sx, sy), (ex, ey) = pts(t)\n"
                                     "dx, dy = ex - sx, ey - sy; n = (dx * dx + dy * dy) ** 0.5\n"
                                     "off = 0.1 + 0.35 + 0.1\n"
                                     "track('GND', 'F.Cu', 0.2, (sx + dx * 0.3 - dy / n * off, sy + dy * 0.3 + dx / n * off),\n"
                                     "      (sx + dx * 0.7 - dy / n * off, sy + dy * 0.7 + dx / n * off))"),
                                 'a GND track 0.35 mm (edge to edge) beside the C9 -> U11 +IN REF_FILTERED path'),
    'copper-track-across-r1': ('C1-4+C7+C8+C14-16+C21+C23-copper', COPPER,
                               _cu("p1, p2 = fps['R1'].FindPadByNumber('1'), fps['R1'].FindPadByNumber('2')\n"
                                   "track(p1.GetNetname(), 'F.Cu', 0.2, xy(p1.GetPosition()), xy(p2.GetPosition()))"),
                               'a track of R1 pad 1 net running across R1 to pad 2'),
    'copper-via-in-c1-pad': ('C1-4+C7+C8+C14-16+C21+C23-copper', COPPER,
                             _cu("p = fps['C1'].FindPadByNumber('2'); via(p.GetNetname(), xy(p.GetPosition()))"),
                             'a via on C1 pad 2 (inside its mask opening)'),
    'copper-overlap': ('C1-4+C7+C8+C14-16+C21+C23-copper', COPPER,
                       _cu("t = longest('CONTACT_1', 'F.Cu'); (sx, sy), (ex, ey) = pts(t)\n"
                           "track('CONTACT_1', 'F.Cu', 0.2, (sx + (ex - sx) * 0.2, sy + (ey - sy) * 0.2), "
                           "(sx + (ex - sx) * 0.6, sy + (ey - sy) * 0.6))"),
                       'a CONTACT_1 segment duplicated over part of the jack link'),
    'copper-short-segment': ('C1-4+C7+C8+C14-16+C21+C23-copper', COPPER,
                             _cu("t = longest('SPI_MISO', None); (sx, sy), _ = pts(t)\n"
                                 "track('SPI_MISO', b.GetLayerName(t.GetLayer()), 0.2, (sx, sy), (sx + 0.005, sy))"),
                             'a 0.005 mm SPI_MISO segment'),
    'copper-bleed-via-removed': ('C1-4+C7+C8+C14-16+C21+C23-copper', COPPER,
                                 _cu("c = xy(fps['R50'].FindPadByNumber('1').GetPosition())\n"
                                     "vs = sorted((v for v in b.GetTracks() if v.GetClass() == 'PCB_VIA' and v.GetNetname() == 'AVDD_5V'),\n"
                                     "            key=lambda v: (xy(v.GetPosition())[0] - c[0]) ** 2 + (xy(v.GetPosition())[1] - c[1]) ** 2)\n"
                                     "b.Remove(vs[0])"),
                                 'the AVDD via nearest bleed R50 pad 1 removed'),
    'copper-stacked-sclk': ('C1-4+C7+C8+C14-16+C21+C23-copper', COPPER,
                            _cu("t = max((t for t in b.GetTracks() if t.GetClass() == 'PCB_TRACK' and t.GetLayer() == k.In2_Cu\n"
                                "         and t.GetNetname() not in ('SPI_SCLK', 'GND')), key=lambda t: t.GetLength())\n"
                                "assert t.GetLength() > k.FromMM(2.5), 'no In2 signal track long enough'\n"
                                "track('SPI_SCLK', 'B.Cu', 0.2, *pts(t))"),
                            'a B.Cu SPI_SCLK track laid over the longest In2.Cu signal track'),
    'copper-in1-track': ('C1-4+C7+C8+C14-16+C21+C23-copper', COPPER,
                         _cu("track('GND', 'In1.Cu', 0.2, (120.0, 140.0), (124.0, 140.0))"),
                         'a GND track on In1.Cu'),
    'copper-zone-in-jack-zone': ('C1-4+C7+C8+C14-16+C21+C23-copper', COPPER,
                                 _cu("z = k.ZONE(b); z.SetLayer(k.B_Cu); z.SetNet(b.FindNet('GND'))\n"
                                     "o = z.Outline(); o.NewOutline()\n"
                                     "[o.Append(k.FromMM(x), k.FromMM(y)) for x, y in ((55, 60), (60, 60), (60, 70), (55, 70))]\n"
                                     "b.Add(z)"),
                                 'a B.Cu GND zone inside the jack zone'),
    'copper-j18-pad-net': ('C1-4+C7+C8+C14-16+C21+C23-copper', COPPER,
                           _cu("fps['J18'].FindPadByNumber('5').SetNet(b.FindNet('GND'))"),
                           'J18 pad 5 moved from DVDD_3V3 to GND on the board'),
    'copper-tp7-net': ('C1-4+C7+C8+C14-16+C21+C23-copper', COPPER,
                       _cu("fps['TP7'].FindPadByNumber('1').SetNet(b.FindNet('GND'))"),
                       'TP7 moved from REF_BUF to GND on the board'),
    'copper-d18-swapped': ('C1-4+C7+C8+C14-16+C21+C23-copper', COPPER,
                           _cu("a, c = fps['D18'].FindPadByNumber('1'), fps['D18'].FindPadByNumber('3')\n"
                               "na, nc = a.GetNet(), c.GetNet(); a.SetNet(nc); c.SetNet(na)"),
                           'D18 anode and cathode nets exchanged on the board'),
    'drc-short': ('drc', ['hardware-a0.7/tools/check_drc_a07.py'],
                  _cu("t = longest('SPI_MOSI', 'F.Cu'); m = mid(t)\n"
                      "gv = min((v for v in b.GetTracks() if v.GetClass() == 'PCB_VIA' and v.GetNetname() == 'GND'),\n"
                      "         key=lambda v: (xy(v.GetPosition())[0] - m[0]) ** 2 + (xy(v.GetPosition())[1] - m[1]) ** 2)\n"
                      "track('GND', 'F.Cu', 0.2, xy(gv.GetPosition()), m)"),
                  'a GND track from the nearest GND via shorted onto an SPI_MOSI F.Cu track'),
    'drc-added-exclusion': ('drc', ['hardware-a0.7/tools/check_drc_a07.py'],
                            lambda root: _replace_in(root, 'hardware-a0.7/kicad/neuronic_a07.kicad_pro',
                                                     '"copper_edge_clearance": "error"', '"copper_edge_clearance": "ignore"'),
                            'copper-to-edge clearance set to ignore in the project'),
    'drc-cli-fails-stale-report': ('drc', ['hardware-a0.7/tools/check_drc_a07.py'],
                                   lambda root: _replace_in(root, 'hardware-a0.7/tools/check_drc_a07.py',
                                                            "KICAD_CLI = 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe'",
                                                            "KICAD_CLI = 'git'"),
                                   'kicad-cli replaced by a command that writes no report'),
    'jlc-thin-track': ('jlc', ['KIPY', 'hardware-a0.7/tools/check_jlc_a07.py'],
                       _cu("t = longest('SPI_MISO', None); t.SetWidth(k.FromMM(0.08))"),
                       'one SPI_MISO track 0.08 mm wide (JLC minimum 0.09 mm)'),
    'jlc-small-via': ('jlc', ['KIPY', 'hardware-a0.7/tools/check_jlc_a07.py'],
                      _cu("v = next(v for v in b.GetTracks() if v.GetClass() == 'PCB_VIA'); v.SetDrill(k.FromMM(0.12))"),
                      'one via drill 0.3 -> 0.12 mm (JLC minimum 0.15 mm)'),
    # ---- M5 ----
    'fab-manifest-stale': ('C9+C10+C12+C13-fab', ['hardware-a0.7/tools/check_fab_a07.py'],
                           lambda root: _replace_in(root, 'hardware-a0.7/parts-a07.json', '"value": "430pF C0G"', '"value": "431pF C0G"'),
                           'parts-a07.json changed without re-exporting manifest.json (check 12)'),
    'fab-dropped-gerber': ('C9+C10+C12+C13-fab', ['hardware-a0.7/tools/check_fab_a07.py'],
                           lambda root: _drop_zip_member(root, 'hardware-a0.7/fabrication/A0.7/Neuronic-A0.7-bare-board-review.zip',
                                                         'neuronic_a07-In1_Cu.gbr'),
                           'In1_Cu Gerber dropped from the bare-board zip (check 13)'),
    'fab-bom-mismatch': ('C9+C10+C12+C13-fab', ['hardware-a0.7/tools/check_fab_a07.py'],
                         lambda root: _replace_in(root, 'hardware-a0.7/bom/bom-a07-slot2.csv', 'R81', 'R80'),
                         'slot 2 BOM edited after hand-assembly zip was exported (check 9)'),
    # ---- M6 (review findings F-01, F-02, F-03, F-05, E-01) ----
    'copper-in1-split': ('C1-4+C7+C8+C14-16+C21+C23-copper', COPPER,
                         _cu("z0 = next(z for z in b.Zones() if z.IsOnLayer(k.In1_Cu))\n"
                             "o = z0.Outline(); o.RemoveAllContours(); o.NewOutline()\n"
                             "[o.Append(k.FromMM(x), k.FromMM(y)) for x, y in ((70, 51), (105, 51), (105, 149), (70, 149))]\n"
                             "o.NewOutline()\n"
                             "[o.Append(k.FromMM(x), k.FromMM(y)) for x, y in ((115, 51), (143, 51), (143, 149), (115, 149))]\n"
                             "k.ZONE_FILLER(b).Fill(b.Zones())"),
                         'In1.Cu GND plane split into two halves across x=105..115 mm (F-02)'),
    'fab-v07-verdict-go': ('C9+C10+C12+C13-fab', ['hardware-a0.7/tools/check_fab_a07.py'],
                           lambda root: _replace_in(root, 'hardware-a0.7/fabrication/A0.7/manifest.json',
                                                    '"fabrication_verdict": "NO-GO"', '"fabrication_verdict": "GO"'),
                           'manifest declares fabrication_verdict GO while V-07 is open (F-01)'),
    'fab-slot-mismatch': ('C9+C10+C12+C13-fab', ['hardware-a0.7/tools/check_fab_a07.py'],
                          lambda root: _edit_zip_and_manifest(
                              root, 'hardware-a0.7/fabrication/A0.7/Neuronic-A0.7-bare-board-review.zip',
                              'neuronic_a07-PTH.drl',
                              lambda b: b.replace(b'G85', b'G00', 1), 'cam_files'),
                          'one plated jack slot corrupted in archived PTH.drl with manifest hashes updated (F-03)'),
    'fab-cam-pcb-drift': ('C9+C10+C12+C13-fab', ['hardware-a0.7/tools/check_fab_a07.py'],
                          lambda root: _edit_zip_and_manifest(
                              root, 'hardware-a0.7/fabrication/A0.7/Neuronic-A0.7-bare-board-review.zip',
                              'neuronic_a07-F_Cu.gbr',
                              lambda b: b.replace(b'D01*', b'D02*', 1), 'cam_files'),
                          'archived F_Cu.gbr modified with matching manifest hashes to test fresh PCB export binding (F-03)'),
    'fab-v08-note-missing': ('C9+C10+C12+C13-fab', ['hardware-a0.7/tools/check_fab_a07.py'],
                             lambda root: _edit_zip_and_manifest(
                                 root, 'hardware-a0.7/fabrication/A0.7/Neuronic-A0.7-hand-assembly.zip',
                                 'Polarity-notes.txt',
                                 lambda b: b.replace(b'V-08 STOP CONDITION', b'NOTE'), 'assembly_files'),
                             'V-08 ESQ coupon prerequisite stripped from archived Polarity-notes.txt (F-05)'),
    'interface-j11-pin14-wrong': ('interface', ['hardware-a0.7/tools/check_interface_a07.py'],
                                  lambda root: _replace_in(root, 'hardware-a0.7/interface-a07.json',
                                                           '"net": "HOST_ADS_CS3_N"', '"net": "HOST_ADS_DRDY2_N"'),
                                  'J11 pin 14 reverted to A0.6 HOST_ADS_DRDY2_N in interface-a07.json (E-01)'),
    'interface-gpio49-rule-missing': ('interface', ['hardware-a0.7/tools/check_interface_a07.py'],
                                      lambda root: _replace_in(root, 'hardware-a0.7/interface-a07.json',
                                                               'until slot code 01 (A0.7 base) is confirmed on CS1',
                                                               'until any device answers on CS1'),
                                      'GPIO49 input-until-slot-01 safety rule weakened in interface-a07.json (E-01)'),
}


def make_copy(tmp):
    dest = Path(tmp) / 'copy'
    git('worktree', 'add', '--detach', '-q', str(dest), 'HEAD')
    # Bring the on-disk A0.7 tree (tools under test, uncommitted edits) into the copy.
    shutil.rmtree(dest / 'hardware-a0.7', ignore_errors=True)
    shutil.copytree(A07, dest / 'hardware-a0.7',
                    ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    # The A0.7 records the checks read (architecture tables) come from disk as well.
    for doc in (ROOT / 'docs').glob('A0_7_*.md'):
        shutil.copyfile(doc, dest / 'docs' / doc.name)
    return dest


def drop_copy(dest):
    git('worktree', 'remove', '--force', str(dest), check=False)
    shutil.rmtree(dest, ignore_errors=True)
    git('worktree', 'prune', check=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', nargs='*', help='mutation names to run (default: all)')
    ap.add_argument('--keep', action='store_true', help='keep the disposable copies (debug)')
    a = ap.parse_args()
    names = a.only or list(MUTATIONS)
    record = {}
    if RECORD.exists():
        record = json.loads(RECORD.read_text(encoding='utf-8'))
    record.setdefault('tool', 'hardware-a0.7/tools/mutations_a07.py')
    tests = record.setdefault('tests', {})
    head = git('rev-parse', 'HEAD').strip()
    dirty = bool(git('status', '--porcelain', '--', 'hardware-a0.7').strip())
    failures = 0
    for name in names:
        check_id, cmd, mutate, text = MUTATIONS[name]
        tmp = tempfile.mkdtemp(prefix='a07mut-')
        dest = make_copy(tmp)
        try:
            rc0, out0 = run(interp(cmd), dest)
            mutate(dest)
            rc1, out1 = run(interp(cmd), dest)
        finally:
            if not a.keep:
                drop_copy(dest)
                shutil.rmtree(tmp, ignore_errors=True)
        ok = rc0 == 0 and rc1 != 0
        failures += not ok
        tests[name] = {
            'check': check_id,
            'command': ' '.join(cmd),
            'mutation': text,
            'head': head,
            'a07_tree_uncommitted': dirty,
            'clean_exit': rc0,
            'clean_summary': next((l for l in out0 if 'PASS' in l or 'FAIL' in l), out0[-1:] or ''),
            'mutated_exit': rc1,
            'mutated_summary': next((l for l in out1 if 'FAIL' in l), out1[-1:] or ''),
            'mutated_first_problem': out1[1] if len(out1) > 1 else '',
            'result': 'mutation detected' if ok else 'NOT DETECTED',
            'utc': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'),
        }
        print(f'{name:34s} clean exit {rc0}, mutated exit {rc1}: '
              f'{"mutation detected" if ok else "NOT DETECTED"}')
    RECORD.parent.mkdir(parents=True, exist_ok=True)
    RECORD.write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8', newline='\n')
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main())
