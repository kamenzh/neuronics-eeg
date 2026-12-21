#!/usr/bin/env python3
"""A0.8 injection check (prompt M2 step 3; section 6 check 20): power-off contact-fault DC bound.

Copied from hardware-a0.6/tools/check_contact_faults_a06.py (read only) and changed for one
ADS1299-6 per module. Same model (A0.6 D3, architecture 8.4): steady positive DC drives the
contacts relative to PCB GND with the battery input at 0 V; ideal zero-drop clamps feed AVDD
(the BAV199 on every filtered node, and a conservative path from BIASOUT through the ADC); the
only AVDD loads are the module's two 499 ohm bleeds R50 and R52. Series resistors take -2 %,
bleeds +2 %. Every module is evaluated separately:
  - expansion: its 6 channel paths (REF arrives buffered through R97, BIAS is base only);
  - base: 6 channels + REF + BIAS.
Fault set per module: each series resistor shorted, each bleed open. Cases: intact, every single
fault, and every double fault, except two classes the record excludes (listed with their values
in the output, never silently): both resistors of one path shorted (the path has no protection
left, A0.6 "fault ahead of series resistors") and both bleeds open (A0.6 "loss of two or more
bleeds"). Pass: worst case < 0.25 V (prompt; the TPS7A24 limit is 0.3 V).

Live combined case (review S-12, architecture 8.4): conservatively force U17 conducting.
Base on, one expansion's AVDD dead, REF_BUF
at 2.5 V into its six INxN pins through R97 (10 k, -0.2 %) and a dummy fixture at 2.5 V through its six
contact paths, with one bleed open. VIN is live, so the limit is the ADC input rating (10 mA per
pin, SBAS499C p.7); the AVDD rise is also held to the 0.25 V bound. Its double-fault companion
(R97 short, R96 still present) is evaluated separately for pin current. No equal sharing,
clamp voltage or acceptable rail lift is assumed for that case. Stored energy is excluded.

J17 marker (base only): +-10.2 V on pin 1 reaches DVDD through R75 and the D16 upper diode, or
pulls it negative through R74 and D15; the only DVDD load counted is R51. Limit 0.3 V.

Reads a fresh netlist export; saves hardware-a0.8/validation/contact-faults-a08.json.
Usage:  python hardware-a0.8/tools/check_contact_faults_a08.py
"""
import itertools
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from a08_common import A08, export_netlist, load_netlist  # noqa: E402

OUT = A08 / 'validation/contact-faults-a08.json'
LIMIT = 0.25          # V, prompt M2 injection bound
LDO_LIMIT = 0.3       # V, TPS7A24 VOUT <= VIN + 0.3 V
PIN_LIMIT_A = 10e-3   # A, ADS1299 input current rating [DS SBAS499C p.7]
SOURCES = (5.1, 10.2)
SER, BLEED = 0.98, 1.02


def value_ohm(text):
    v = text.split()[0]
    mult = {'R': 1, 'k': 1e3, 'M': 1e6}[v[-1]]
    return float(v[:-1]) * mult


def main():
    if OUT.exists():
        OUT.unlink()   # never leave a stale PASS record if netlist checks fail early
    pin, members, comps = load_netlist(export_netlist())
    problems, value_notes = [], []

    def require_fitted(ref, expected_variant=None):
        c = comps.get(ref)
        if c is None:
            problems.append(f'{ref}: missing from netlist')
            return
        if c['dnp'] or c['exclude_bom']:
            problems.append(f'{ref}: marked DNP/excluded in schematic (must be fitted)')
        if expected_variant is not None and c['variant'] != expected_variant:
            problems.append(f'{ref}: variant {c["variant"]!r}, expected {expected_variant!r}')

    def resistor(ref, value, nets, expected_variant=None):
        """Topology must match the model; the value used is the schematic's (record value noted)."""
        if ref not in comps:
            problems.append(f'{ref}: missing from netlist')
            return 1.0
        require_fitted(ref, expected_variant)
        got = [pin.get((ref, '1')), pin.get((ref, '2'))]
        if got != nets:
            problems.append(f'{ref}: expected {nets}, netlist {got}')
        actual = comps[ref]['value'].split()[0]
        if actual != value:
            value_notes.append(f'{ref}: schematic {actual}, record {value}')
        return value_ohm(actual)

    def clamp(ref, node, rail, expected_variant=None):
        require_fitted(ref, expected_variant)
        got = [pin.get((ref, str(i))) for i in (1, 2, 3)]
        if got != ['GND', rail, node]:
            problems.append(f'{ref}: clamp on {node} expected [GND, {rail}, {node}], netlist {got}')

    def variant(ref):
        return comps[ref]['variant'] if ref in comps else None

    channels = []
    for ch in range(1, 7):
        j, ra, rb = f'J{ch}', f'R{2 * ch - 1}', f'R{2 * ch}'
        raw, mid, out_n = f'CONTACT_{ch}', f'INPUT_RMID_{ch}', f'EEG{ch}'
        if pin.get((j, '1')) != raw:
            problems.append(f'{j}.1 on {pin.get((j, "1"))}, expected {raw}')
        channels.append((f'CH{ch}', resistor(ra, '100k', [raw, mid], 'ALL'), resistor(rb, '100k', [mid, out_n], 'ALL'),
                         {variant(j), variant(ra), variant(rb)}))
        clamp(f'D{ch}', out_n, 'AVDD_5V', 'ALL')
    ref_path = ('REF', resistor('R17', '100k', ['CONTACT_REF', 'INPUT_RMID_REF'], 'BASE'),
                resistor('R18', '100k', ['INPUT_RMID_REF', 'REF_FILTERED'], 'BASE'),
                {variant('J9'), variant('R17'), variant('R18')})
    clamp('D9', 'REF_FILTERED', 'AVDD_5V', 'BASE')
    bias_path = ('BIAS', resistor('R21', '499k', ['BIASOUT', 'BIAS_LIMIT_MID'], 'BASE'),
                 resistor('R22', '499k', ['BIAS_LIMIT_MID', 'CONTACT_BIAS'], 'BASE'),
                 {variant('J10'), variant('R21'), variant('R22')})
    bleeds = [resistor(r, '499R', ['AVDD_5V', 'GND'], 'ALL') for r in ('R50', 'R52')]
    if any(variant(r) != 'ALL' for r in ('R50', 'R52')):
        problems.append('R50/R52 must be fitted on every module')
    if any(v != {'ALL'} for *_, v in channels):
        problems.append('channel paths must be fitted on every module')
    if ref_path[3] != {'BASE'} or bias_path[3] != {'BASE'}:
        problems.append(f'REF and BIAS chains must be base only: {ref_path[3]}, {bias_path[3]}')
    r97 = resistor('R97', '10k', ['REF_BRANCH', 'REF_MOD'], 'ALL')
    r96 = resistor('R96', '680R', ['REF_BUF_DRV', 'REF_DRIVE_SW'], 'BASE')
    if len(members.get('REF_MOD', ())) != 8:
        problems.append('REF_MOD must reach exactly R97, C90 and six INxN pins')
    # Bypass jumpers R98 (REF_FILTERED -> REF_BUF) and R58 (BIASINV -> BIASINV_OPT) must remain DNP.
    for bypass_ref in ('R98', 'R58'):
        bc = comps.get(bypass_ref)
        if bc is None or bc['variant'] != 'DNP':
            problems.append(f'{bypass_ref}: bypass jumper must remain DNP (got {bc and bc["variant"]!r})')
    r74 = resistor('R74', '47k', ['MARK_PU', 'MARK_IN'], 'BASE')
    r75 = resistor('R75', '47k', ['MARK_IN', 'MARK_SCHMITT'], 'BASE')
    r51 = resistor('R51', '1k', ['DVDD_3V3', 'GND'], 'BASE')
    clamp('D16', 'MARK_SCHMITT', 'DVDD_3V3', 'BASE')
    require_fitted('D15', 'BASE')
    if [pin.get(('D15', '1')), pin.get(('D15', '3'))] != ['DVDD_3V3', 'MARK_PU'] or pin.get(('J17', '1')) != 'MARK_IN':
        problems.append('marker: D15 must be DVDD (A) -> MARK_PU (K), J17.1 on MARK_IN')
    problems.extend(value_notes)
    if problems:
        print(f'contact-faults FAIL: netlist does not match the model ({len(problems)} problems)')
        for p in problems[:20]:
            print('  ' + p)
        return 1

    modules = {'expansion': [c[:3] for c in channels], 'base': [c[:3] for c in channels] + [ref_path[:3], bias_path[:3]]}
    out = {'revision': 'A0.8', 'model': __doc__.strip().split('\n\n')[1], 'limit_v': LIMIT, 'modules': {}}
    worst_all = None
    for mod, paths in modules.items():
        faults = [('short', i, j) for i in range(len(paths)) for j in (0, 1)] + [('open', k) for k in range(len(bleeds))]

        def label(f):
            return f'{paths[f[1]][0]}_R{f[2] + 1}_short' if f[0] == 'short' else f'bleed_{f[1] + 1}_open'

        cases = [()] + [(f,) for f in faults] + list(itertools.combinations(faults, 2))
        rows, excluded = [], []
        for case in cases:
            shorts = {(f[1], f[2]) for f in case if f[0] == 'short'}
            opens = {f[1] for f in case if f[0] == 'open'}
            r_path = [sum(r * SER for j, r in enumerate(p[1:]) if (i, j) not in shorts) for i, p in enumerate(paths)]
            sink = sum(1 / (r * BLEED) for k, r in enumerate(bleeds) if k not in opens)
            name = '+'.join(label(f) for f in case) or 'intact'
            reason = None
            if any(r == 0 for r in r_path):
                reason = 'both resistors of one path shorted (no protection left)'
            elif sink == 0:
                reason = 'both bleeds open (no AVDD sink)'
            order = sorted(range(len(paths)), key=lambda i: r_path[i] if r_path[i] else 0)
            for count in sorted({1, 6, len(paths)}):
                for v_src in SOURCES:
                    if reason:
                        continue
                    g = sum(1 / r_path[i] for i in order[:count])
                    v = v_src * g / (g + sink)
                    rows.append(dict(fault=name, faults=len(case), driven=count, source_v=v_src, avdd_v=round(v, 5)))
            if reason:
                excluded.append(dict(fault=name, reason=reason))
        worst = max(rows, key=lambda r: r['avdd_v'])
        single = max((r for r in rows if r['faults'] <= 1), key=lambda r: r['avdd_v'])
        out['modules'][mod] = dict(paths=[p[0] for p in paths], cases=len(cases) - len(excluded),
                                   evaluations=len(rows), worst=worst, worst_single=single,
                                   excluded=excluded, rows=rows)
        if worst_all is None or worst['avdd_v'] > worst_all[1]['avdd_v']:
            worst_all = (mod, worst)

    # live combined case S-12 and its R97-short companion
    g_dummy = 6 / (2 * 100e3 * SER)
    live = []
    for name, r_ref, opens in (('S-12: expansion AVDD dead, REF_BUF via R97, dummy at 2.5 V, one bleed open', r97 * 0.998, 1),
                               ('S-12 + R97 shorted: REF_BUF via R96 only, one bleed open', r96 * SER, 1),
                               ('expansion AVDD dead, both bleeds intact', r97 * 0.998, 0)):
        sink = sum(1 / (r * BLEED) for k, r in enumerate(bleeds) if k >= opens)
        g = 1 / r_ref + g_dummy
        v = 2.5 * g / (g + sink)
        i_ref = (2.5 - v) / r_ref
        live.append(dict(case=name, avdd_v=round(v, 4), ref_current_ma=round(i_ref * 1e3, 3),
                         one_pin_ma_at_zero_rail=round(2.5 / r_ref * 1e3, 4),
                         rail_lift_screen_only_above_250mv=(v >= LIMIT),
                         conservative_avdd_v=round((2.5 / r_ref + 2.5 * g_dummy) / sink, 4) if r_ref > 1e3 else None))
    s12 = live[0]
    # Hard sink and a single pin. Include the possible R96 short in the intact-R97 case.
    stress = []
    for name, r in [('intact', r96 * SER + r97 * .998), ('R97 shorted', r96 * SER), ('R96 shorted', r97 * .998)]:
        for v in (2.5, 4.7, 5.25, 5.5):
            stress.append(dict(case=name, source_v=v, one_pin_upper_ma=round(1000 * v / r, 4),
                               series_power_mw=round(1000 * v * v / r, 3)))
    out.update(forced_on_one_pin=stress,
               scope='DC current screen only. R97-short case may lift the rail above 0.25 V. No backfeed, transient or isolation approval.')

    # J17 marker against DVDD
    marker = []
    for v_src in SOURCES:
        marker.append(dict(case=f'J17.1 at +{v_src} V via R75 and D16', dvdd_v=round(v_src * r51 * BLEED / (r51 * BLEED + r75 * SER), 4)))
        marker.append(dict(case=f'J17.1 at -{v_src} V via D15 and R74', dvdd_v=round(-v_src * r51 * BLEED / (r51 * BLEED + r74 * SER), 4)))
    m_worst = max(marker, key=lambda r: abs(r['dvdd_v']))
    out.update(value_notes=value_notes, live_cases=live, marker=marker, exclusions_a06=[
        'stored charge and fast transients', 'open common copper/ground', 'any triple fault',
        'negative injection, ESD and external mains (marker: both polarities checked)',
        'USB or instrument ground leakage', 'person safety'])
    OUT.write_text(json.dumps(out, indent=1) + '\n', encoding='utf-8', newline='\n')

    fails = []
    mod, w = worst_all
    if w['avdd_v'] >= LIMIT:
        fails.append(f'{mod} worst {w["avdd_v"]:.3f} V >= {LIMIT} V ({w["fault"]}, {w["driven"]} driven, {w["source_v"]} V)')
    for c in live:
        if c['one_pin_ma_at_zero_rail'] >= PIN_LIMIT_A * 1e3:
            fails.append(f'live case "{c["case"]}": {c["one_pin_ma_at_zero_rail"]} mA per INxN pin >= 10 mA')
    if max(c['one_pin_upper_ma'] for c in stress) >= PIN_LIMIT_A * 1e3:
        fails.append('single-pin stress above absolute current rating')
    if s12['conservative_avdd_v'] >= LIMIT:
        fails.append(f'S-12 AVDD {s12["conservative_avdd_v"]} V >= {LIMIT} V')
    if abs(m_worst['dvdd_v']) >= LDO_LIMIT:
        fails.append(f'marker {m_worst["case"]}: DVDD {m_worst["dvdd_v"]} V beyond 0.3 V')
    e, b = out['modules']['expansion'], out['modules']['base']
    summary = (f'expansion worst {e["worst"]["avdd_v"]:.3f} V ({e["cases"]} cases), base worst {b["worst"]["avdd_v"]:.3f} V '
               f'({b["worst"]["fault"]}; {b["cases"]} cases); excluded {len(e["excluded"]) + len(b["excluded"])} '
               f'(same-path double short, both bleeds open); S-12 {s12["conservative_avdd_v"]:.2f} V, '
               f'R97-short companion {live[1]["one_pin_ma_at_zero_rail"]:.2f} mA at 2.5 V, rail lift unqualified; J17 DVDD {abs(m_worst["dvdd_v"]):.3f} V')
    if fails:
        print('contact-faults FAIL: ' + fails[0])
        for f in fails[1:]:
            print('  ' + f)
        print('  ' + summary)
        return 1
    notes = f'; values differ from the record: {value_notes}' if value_notes else ''
    print(f'contact-faults limited DC checks PASS: {summary}; limit {LIMIT} V{notes}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
