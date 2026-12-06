#!/usr/bin/env python3
"""Inventory the saved A0.6 copper and check the layout rules from A0_6_ARCHITECTURE.md.

Run with KiCad's bundled Python. Writes validation/routing-checks-a06.json.
KiCad DRC (clearance, connectivity, schematic parity) is separate; this script
covers what DRC cannot express:

  - In1.Cu carries no tracks; In1/In2 GND zones exist and are filled
  - host digital nets stay right of x = 103 mm, input nets left of x = 98 mm
  - R50, R52 and R53 each reach AVDD and GND through their own vias (review b F-09)
  - BIASINV_U6 layers, length and B.Cu GND coverage under its In2 segments (review b F-05)
  - stray capacitance of REF_FILTERED versus the EEG nets, and the C15 value that
    restores the 490 pF match (review b F-01). This is an estimate (+/-30 %),
    not a measurement; the bench common-mode null is the final trim.

Stack-up assumed for the estimate: JLCPCB JLC04161H-7628, prepreg 0.2104 mm
(L1-L2, L3-L4), core 1.065 mm, er 4.4. Not a fabricator commitment.
"""
import collections
import json
import math
import re
from pathlib import Path

import pcbnew as k

A06 = Path(__file__).resolve().parents[1]
PCB = A06 / 'kicad' / 'neuronic_a06.kicad_pcb'
ER, PREPREG, CORE, T_OUT, T_IN = 4.4, 0.2104, 1.065, 0.035, 0.0152
E0 = 8.854e-3  # pF/mm

HOST_DIGITAL = ['ADS_CS1_N', 'ADS_CS2_N', 'ADS_DRDY1_N', 'ADS_DRDY2_N', 'ADS_PWDN_N', 'ADS_RESET_N', 'ADS_START',
                'ADS_CLK', 'SPI_SCLK', 'SPI_MOSI', 'ADS_DOUT1', 'ADS_DOUT2', 'SPI_MISO', 'IF_EN', 'HOST_3V3']
INPUT_PREFIX = re.compile(r'^(CONTACT_\d+|EEG\d+|CONTACT_REF|REF_.*|CONTACT_BIAS)$')


def microstrip_pf_per_mm(w, h, t, er):
    """Hammerstad/Wheeler microstrip capacitance per mm (IPC-2141 form)."""
    z0 = 87.0 / math.sqrt(er + 1.41) * math.log(5.98 * h / (0.8 * w + t))
    eeff = (er + 1) / 2 + (er - 1) / 2 / math.sqrt(1 + 12 * h / w)
    return math.sqrt(eeff) / (299.792458 * z0) * 1e3  # pF/mm


def stripline_pf_per_mm(w, h1, h2, t, er):
    """Asymmetric stripline approximated as two embedded microstrips in parallel."""
    return sum(math.sqrt(er) / (299.792458 * 87.0 / math.sqrt(er + 1.41) *
                                math.log(5.98 * h / (0.8 * w + t))) * 1e3 for h in (h1, h2))


def main():
    b = k.LoadBoard(str(PCB))
    mm = k.ToMM
    tracks = [t for t in b.GetTracks() if not isinstance(t, k.PCB_VIA)]
    vias = [t for t in b.GetTracks() if isinstance(t, k.PCB_VIA)]
    layer = b.GetLayerName
    nets = collections.defaultdict(lambda: {'length_mm': collections.Counter(), 'vias': 0, 'x_min': 1e9, 'x_max': -1e9})
    for t in tracks:
        n = nets[t.GetNetname()]
        n['length_mm'][layer(t.GetLayer())] += mm(t.GetLength())
        for p in (t.GetStart(), t.GetEnd()):
            n['x_min'] = min(n['x_min'], mm(p.x)); n['x_max'] = max(n['x_max'], mm(p.x))
    for v in vias:
        nets[v.GetNetname()]['vias'] += 1
    zones = [{'net': z.GetNetname(), 'layer': layer(z.GetLayer()), 'filled': z.IsFilled(),
              'filled_area_mm2': round(z.GetFilledArea() / 1e12, 1) if z.IsFilled() else 0} for z in b.Zones()]
    checks = []

    def check(name, ok, detail=''):
        checks.append({'name': name, 'passed': bool(ok), 'detail': detail})

    check('Tracks and vias exist', tracks and vias, f'{len(tracks)} tracks, {len(vias)} vias')
    in1 = [t for t in tracks if t.GetLayer() == k.In1_Cu]
    check('In1.Cu carries no tracks', not in1, f'{len(in1)} tracks on In1')
    zl = {(z['net'], z['layer']) for z in zones if z['filled']}
    check('GND plane on In1 and GND pour on In2 are filled', {('GND', 'In1.Cu'), ('GND', 'In2.Cu')} <= zl, str(sorted(zl)))
    narrow = [t for t in tracks if mm(t.GetWidth()) < 0.15 - 1e-6]
    check('No track narrower than 0.15 mm', not narrow, f'{len(narrow)} narrow')
    bad = [n for n in HOST_DIGITAL if n in nets and nets[n]['x_min'] < 103.0]
    check('Host digital nets stay right of x = 103 mm', not bad,
          ', '.join(f'{n} {nets[n]["x_min"]:.1f}' for n in bad))
    bad = [n for n in nets if INPUT_PREFIX.match(n) and nets[n]['x_max'] > 98.0]
    check('Input nets stay left of x = 98 mm', not bad, ', '.join(f'{n} {nets[n]["x_max"]:.1f}' for n in bad))

    # Separate vias per bleed resistor pad (review b F-09).
    fps = {f.GetReference(): f for f in b.GetFootprints()}
    detail, ok = [], True
    for ref in ('R50', 'R52', 'R53'):
        for pad in fps[ref].Pads():
            net = pad.GetNetname()
            near = [v for v in vias if v.GetNetname() == net and
                    (v.GetPosition() - pad.GetPosition()).EuclideanNorm() <= k.FromMM(3.0)]
            detail.append(f'{ref}.{pad.GetNumber()} {net}: {len(near)} via(s) within 3 mm')
            ok &= bool(near)
    seen = collections.Counter()
    for ref in ('R50', 'R52', 'R53'):
        for pad in fps[ref].Pads():
            for v in vias:
                if v.GetNetname() == pad.GetNetname() and \
                        (v.GetPosition() - pad.GetPosition()).EuclideanNorm() <= k.FromMM(1.5):
                    seen[(v.m_Uuid.AsString(), ref)] += 1
    shared = collections.Counter(u for u, _ in seen)
    ok &= not any(c > 1 for c in shared.values())
    check('R50, R52, R53 each have their own AVDD and GND vias', ok, '; '.join(detail))

    # BIASINV_U6 routing and B.Cu GND coverage below In2 segments.
    bi = nets.get('BIASINV_U6')
    cover = None
    bcu = [z for z in b.Zones() if z.GetLayer() == k.B_Cu and z.GetNetname() == 'GND' and z.IsFilled()]
    in2 = [t for t in tracks if t.GetNetname() == 'BIASINV_U6' and t.GetLayer() == k.In2_Cu]
    if in2:
        total = covered = 0.0
        for t in in2:
            s, e = t.GetStart(), t.GetEnd()
            n = max(2, int(mm(t.GetLength()) / 0.25))
            for i in range(n):
                p = k.VECTOR2I(int(s.x + (e.x - s.x) * (i + 0.5) / n), int(s.y + (e.y - s.y) * (i + 0.5) / n))
                total += 1
                covered += any(z.GetFilledPolysList(k.B_Cu).Contains(p) for z in bcu)
        cover = covered / total if total else 0
    check('BIASINV_U6 routed; any In2 length has B.Cu GND below it', bi and (not in2 or (cover or 0) >= 0.9),
          f'layers {dict(bi["length_mm"]) if bi else None}, B.Cu cover of In2 length {cover}')

    # Stray capacitance estimate for the REF match.
    cms = {k.F_Cu: lambda w: microstrip_pf_per_mm(w, PREPREG, T_OUT, ER),
           k.B_Cu: lambda w: microstrip_pf_per_mm(w, PREPREG, T_OUT, ER),
           k.In2_Cu: lambda w: stripline_pf_per_mm(w, CORE, PREPREG, T_IN, ER)}
    pad_pf = ER * E0 / PREPREG  # pF per mm2 of outer pad over the In1 plane

    def stray(net):
        c = sum(mm(t.GetLength()) * cms[t.GetLayer()](mm(t.GetWidth())) for t in tracks
                if t.GetNetname() == net and t.GetLayer() in cms)
        c += 0.3 * sum(1 for v in vias if v.GetNetname() == net)  # through via ~0.3 pF
        for f in b.GetFootprints():
            for pad in f.Pads():
                if pad.GetNetname() == net and pad.GetPosition().x >= k.FromMM(69):
                    c += pad_pf * mm(pad.GetSizeX()) * mm(pad.GetSizeY())
        return c

    eeg = {f'EEG{i}': stray(f'EEG{i}') for i in range(1, 13)}
    ref = stray('REF_FILTERED')
    mean = sum(eeg.values()) / len(eeg)
    c15 = 10.0 + mean - ref
    e12 = [0, 1.0, 1.2, 1.5, 1.8, 2.2, 2.7, 3.3, 3.9, 4.7, 5.6, 6.8, 8.2, 10, 12, 15]
    pick = min(e12, key=lambda v: abs(v - c15)) if c15 > 0.5 else 0
    estimate = {'eeg_stray_pf': {n: round(v, 2) for n, v in eeg.items()}, 'eeg_mean_pf': round(mean, 2),
                'eeg_spread_pf': round(max(eeg.values()) - min(eeg.values()), 2),
                'ref_filtered_stray_pf': round(ref, 2), 'c15_exact_pf': round(c15, 2), 'c15_nearest_pf': pick,
                'equation': 'C9 240 + C15 + 12 x 20 + C_REF = 490 + C_EEG(mean)',
                'scope': 'Estimate from saved copper, +/-30 %. Bench null of common-mode drive decides C15.'}
    result = {'manufacture_ready': False, 'board': PCB.name, 'kicad': k.GetBuildVersion(),
              'checks': checks, 'tracks': len(tracks), 'vias': len(vias), 'zones': zones,
              'tracks_mm_by_layer': {lname: round(v, 1) for lname, v in sum(
                  (n['length_mm'] for n in nets.values()), collections.Counter()).items()},
              'ref_match_estimate': estimate,
              'nets': {name: {'length_mm': {l: round(v, 2) for l, v in n['length_mm'].items()}, 'vias': n['vias'],
                              'x_range_mm': [round(n['x_min'], 2), round(n['x_max'], 2)]}
                       for name, n in sorted(nets.items())},
              'scope': 'Copper inventory and layout-rule checks; not a noise, return-current or impedance validation.'}
    (A06 / 'validation' / 'routing-checks-a06.json').write_text(json.dumps(result, indent=2) + '\n',
                                                               encoding='utf-8', newline='\n')
    passed = sum(c['passed'] for c in checks)
    print(f'{len(tracks)} tracks, {len(vias)} vias; routing checks {passed}/{len(checks)}')
    for c in checks:
        if not c['passed']:
            print('FAIL:', c['name'], '|', c['detail'])
    print(f'REF stray {ref:.1f} pF, EEG mean {mean:.1f} pF (spread {estimate["eeg_spread_pf"]}); '
          f'C15 exact {c15:.1f} pF -> {pick} pF')
    raise SystemExit(0 if passed == len(checks) else 1)


if __name__ == '__main__':
    main()
