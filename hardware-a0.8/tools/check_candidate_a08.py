#!/usr/bin/env python3
"""Verify build populations and the saved A0.7 inputs. Use KiCad Python for copper."""
import csv
import hashlib
import json
import sys

import pcbnew as k

from a08_common import A08, ROOT, interface

BASELINE = A08 / 'validation/a07-baseline.json'
OLD = ROOT / 'hardware-a0.7/kicad/neuronic_a07.kicad_pcb'
SAVED = A08 / 'kicad/neuronic_a08.kicad_pcb'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tracks(board):
    results = {}
    for t in board.GetTracks():
        if isinstance(t, k.PCB_VIA):
            geometry = (t.GetViaType(), t.TopLayer(), t.BottomLayer(),
                        tuple(t.GetWidth(layer) for layer in (k.F_Cu, k.In1_Cu, k.In2_Cu, k.B_Cu)),
                        t.GetDrillValue())
        else:
            geometry = (t.GetLayer(), t.GetWidth())
        results[t.m_Uuid.AsString()] = (t.GetNetname(), tuple(t.GetStart()), tuple(t.GetEnd()), geometry)
    return results


def geometry(board, refs):
    return {f.GetReference(): (tuple(f.GetPosition()), f.GetOrientationDegrees(), f.GetLayer(),
                               sorted((p.GetNumber(), tuple(p.GetPosition()), tuple(p.GetSize()),
                                       tuple(p.GetDrillSize())) for p in f.Pads()))
            for f in board.GetFootprints() if f.GetReference() in refs}


def read_bom(path):
    with path.open(encoding='utf-8', newline='') as source:
        rows = list(csv.DictReader(source))
    return {r['Reference'] for r in rows if r['Fit'] == 'FIT'}


def main():
    baseline = json.loads(BASELINE.read_text(encoding='utf-8'))
    changed = [name for name, digest in baseline['sha256'].items()
               if not (ROOT / name).is_file() or sha(ROOT / name) != digest]
    # Session preferences are written by the GUI. Report their state independently
    # while keeping the legacy inventory intact and gating every design input.
    preferences = [name for name in changed if name == 'hardware-a0.7/kicad/neuronic_a07.kicad_prl']
    design_changes = [name for name in changed if name not in preferences]
    old, new = k.LoadBoard(str(OLD)), k.LoadBoard(str(SAVED))
    before, after = tracks(old), tracks(new)
    protected = {uid: record for uid, record in before.items()
                 if record[0].startswith(('EEG', 'JACK', 'VCAP', 'REF_FILTERED'))
                 or record[0] in ('REF_MOD', 'REF_BRANCH', 'REF_DRIVE_SW', 'REF_BUF',
                                  'BIASINV', 'BIASINV_OPT', 'BIASOUT', 'AVDD_5V', 'VREFP')}
    footprint_refs = {'J1', 'J2', 'J3', 'J4', 'J5', 'J6', 'J9', 'J10', 'J11', 'J12', 'J17',
                      'J18', 'J19', 'H1', 'H2', 'H3', 'H4', 'U1', 'U2', 'U3', 'U11', 'U17', 'Y1'}
    new_same = sum(after.get(uid) == data for uid, data in before.items())
    profiles = {
        'slot1-base': ({'R80', 'R83', 'R114'}, 'SLOT1'),
        'slot2': ({'R81', 'R82', 'R84', 'R106', 'R107'}, 'SLOT2'),
        'standalone': ({'R80', 'R83', 'R113', 'R114'}, 'SOLO'),
    }
    all_straps = set().union(*(s for s, _ in profiles.values()))
    pop = {}
    for name, (want, slot) in profiles.items():
        actual = read_bom(A08 / f'bom/bom-a08-{name}.csv') & all_straps
        wiring = interface()['slots'][slot]
        expected = {wiring[k] for k in ('cs_link', 'role_link', 'ready_link', 'drdy_link', 'bypass')
                    if k in wiring} | set(wiring['fitted_straps'])
        pop[name] = {'fitted': sorted(actual), 'identity': wiring['gpio4_3_code'],
                     'pass': actual == expected == want}
    checks = {
        'saved_a07_design_and_evidence_byte_equal': not design_changes,
        'exact_protected_copper': all(after.get(uid) == record for uid, record in protected.items()),
        'retained_mechanical_and_analog_placement': geometry(old, footprint_refs) == geometry(new, footprint_refs),
        'populations_match_harness_contract': all(row['pass'] for row in pop.values()),
    }
    evidence = {'base_commit': baseline['head'], 'board_sha256': sha(SAVED),
                'checked_a07_file_count': len(baseline['sha256']), 'changed_a07_files': changed,
                'changed_gui_preferences': preferences, 'changed_design_or_evidence': design_changes,
                'same_exact_track_or_via': new_same, 'baseline_copper_objects': len(before),
                'candidate_copper_objects': len(after), 'protected_objects': len(protected),
                'populations': pop, 'checks': checks}
    (A08 / 'validation/candidate-a08.json').write_text(json.dumps(evidence, indent=2) + '\n', encoding='utf-8')
    print(f'candidate {sum(checks.values())}/{len(checks)} checks; retained {new_same}/{len(before)} track/via records')
    for name, result in checks.items():
        print(f'{name} = {result}')
    return 0 if all(checks.values()) else 1


if __name__ == '__main__':
    sys.exit(main())
