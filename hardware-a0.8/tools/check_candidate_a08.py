#!/usr/bin/env python3
"""Verify build populations and the saved A0.7 inputs. Use KiCad Python for copper."""
import csv
import hashlib
import json
import subprocess
import sys

import pcbnew as k

from a08_common import A08, ROOT, interface

BASELINE = A08 / 'validation/a07-baseline.json'
OUT = A08 / 'validation/candidate-a08.json'
# GB-002 (2A): content is bound to the git blob of the pinned A0.8 base commit with CRLF folded to LF (the manifest
# convention). The recorded raw digest must then also be reproduced by one explicit convention: exact bytes, LF-folded
# or CRLF-folded. These eleven files were recorded from a working copy whose line endings no single convention
# reproduces (they were committed after the A0.7 baseline commit 9248e4f); their content is bound by the git blob only,
# and they are listed by name so that nothing is skipped silently.
PIN = '3284d3394001b2736c7c1d513f856f2fbefc9b91'
LEGACY_RAW_DIGEST = {
    'docs/reviews/a0.7-final-9248e4f/SHOPPING_LIST_AUDIT.md', 'docs/reviews/a0.7-final-9248e4f/T1-analog.md',
    'docs/reviews/a0.7-final-9248e4f/T2-power.md', 'docs/reviews/a0.7-final-9248e4f/T3-digital.md',
    'docs/reviews/a0.7-final-9248e4f/T4-routing.md', 'docs/reviews/a0.7-final-9248e4f/T5-footprints.md',
    'docs/reviews/a0.7-final-9248e4f/T6-fabrication.md', 'docs/reviews/a0.7-final-9248e4f/T7-shopping.md',
    'docs/reviews/a0.7-final-9248e4f/T8-system.md', 'hardware-a0.7/footprints/Oscillator_SiT8008_2520.kicad_mod',
    'hardware-a0.7/tools/prefab_model_a07.py',
}
PROTECTED_PREFIXES = ('EEG', 'JACK', 'VCAP', 'REF_FILTERED')
PROTECTED_EXACT = (
    'REF_MOD', 'REF_BRANCH', 'REF_DRIVE_SW', 'REF_BUF',
    'BIASINV', 'BIASINV_OPT', 'BIASOUT', 'AVDD_5V', 'VREFP',
)


def is_protected_net(netname):
    return netname.startswith(PROTECTED_PREFIXES) or netname in PROTECTED_EXACT


def lf(data):
    return data.replace(b'\r\n', b'\n')


GUI = 'hardware-a0.7/kicad/neuronic_a07.kicad_prl'
HISTORICAL_HEAD = '9248e4ffb870bda6a9f56426a7d55086bb69d47c'


def pinned_blob(name):
    try:
        p = subprocess.run(['git', '--no-replace-objects', '-C', str(ROOT), 'cat-file', 'blob',
                            f'{PIN}:{name}'], capture_output=True)
    except OSError:
        return None
    return p.stdout if p.returncode == 0 else None


def trusted_inventory():
    """Only parse the fixed RC1 inventory. No candidate-selected paths or exceptions."""
    ref = pinned_blob(BASELINE.relative_to(ROOT).as_posix())
    if ref is None:
        raise ValueError('pinned RC1 inventory unavailable')
    if not BASELINE.is_file() or lf(BASELINE.read_bytes()) != lf(ref):
        raise ValueError('missing or altered RC1 inventory')
    inventory = json.loads(ref)
    names = set(inventory['sha256'])
    if (inventory['head'] != HISTORICAL_HEAD or GUI not in names or len(names - {GUI}) != 146
            or not LEGACY_RAW_DIGEST <= names):
        raise ValueError('unexpected pinned inventory')
    return inventory


def a07_compare(baseline):
    """(changed, conventions, legacy) under the explicit GB-002 convention; fails closed without git."""
    changed, conventions, legacy = [], {'exact': 0, 'lf': 0, 'crlf': 0}, []
    for name, digest in baseline['sha256'].items():
        path = ROOT / name
        if name == GUI:
            if not path.is_file() or sha(path) != digest:
                changed.append(name)
            continue
        blob = pinned_blob(name)
        if not path.is_file() or blob is None or lf(path.read_bytes()) != lf(blob):
            changed.append(name)
            continue
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() == digest:
            conventions['exact'] += 1
        elif hashlib.sha256(lf(data)).hexdigest() == digest:
            conventions['lf'] += 1
        elif hashlib.sha256(lf(data).replace(b'\n', b'\r\n')).hexdigest() == digest:
            conventions['crlf'] += 1
        elif name in LEGACY_RAW_DIGEST:
            legacy.append(name)
        else:
            changed.append(name)
    return changed, conventions, legacy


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


# RC3 land changes on parts that must not move: larger holes at J18 and J19, longer outer ends at Y1. Nothing else.
STACK_DRILL = {'J18', 'J19'}


def approved(ref, record):
    """The A0.7 geometry record of J18, J19 or Y1 with exactly the approved RC3 land change applied."""
    at, angle, layer, pads = record
    out = []
    for number, xy, size, drill in pads:
        if ref in STACK_DRILL:
            if drill != (k.FromMM(1.02),) * 2 or size != (k.FromMM(1.70),) * 2:
                raise ValueError(f'{ref}.{number}: unexpected A0.7 land {size} {drill}')
            drill = (k.FromMM(1.10),) * 2
        elif ref == 'Y1':
            if angle != 0 or size != (k.FromMM(1.10), k.FromMM(1.00)):
                raise ValueError(f'Y1.{number}: unexpected A0.7 land {size}')
            xy = (xy[0] + k.FromMM(0.30) * (1 if xy[0] > at[0] else -1), xy[1])
            size = (k.FromMM(1.70), k.FromMM(1.00))
        out.append((number, xy, size, drill))
    return at, angle, layer, sorted(out)


def read_bom(path):
    with path.open(encoding='utf-8', newline='') as source:
        rows = list(csv.DictReader(source))
    return {r['Reference'] for r in rows if r['Fit'] == 'FIT'}


def main():
    if OUT.exists():
        OUT.unlink()   # never leave a stale PASS record if an input file is missing or unreadable
    try:
        baseline = trusted_inventory()
    except (OSError, ValueError) as err:
        print(f'candidate FAIL: {err}')
        return 1
    changed, conventions, legacy = a07_compare(baseline)
    matched = sum(conventions.values()) + len(legacy)
    # Session preferences are written by the GUI. Report their state independently
    # while keeping the legacy inventory intact and gating every design input.
    preferences = [name for name in changed if name == 'hardware-a0.7/kicad/neuronic_a07.kicad_prl']
    design_changes = [name for name in changed if name not in preferences]
    old, new = k.LoadBoard(str(OLD)), k.LoadBoard(str(SAVED))
    before, after = tracks(old), tracks(new)
    # D1-14: enforce TWO-SIDED exact equality on protected nets (reject deletions, modifications, AND additions).
    protected = {uid: record for uid, record in before.items() if is_protected_net(record[0])}
    protected_after = {uid: record for uid, record in after.items() if is_protected_net(record[0])}
    missing_or_modified_protected = sorted(uid for uid, record in protected.items() if after.get(uid) != record)
    added_protected = sorted((uid, record[0]) for uid, record in protected_after.items() if uid not in protected)

    footprint_refs = {'J1', 'J2', 'J3', 'J4', 'J5', 'J6', 'J9', 'J10', 'J11', 'J12', 'J17',
                      'J18', 'J19', 'H1', 'H2', 'H3', 'H4', 'U1', 'U2', 'U3', 'U11', 'U17', 'Y1'}
    geom_old, geom_new = geometry(old, footprint_refs), geometry(new, footprint_refs)
    new_same = sum(after.get(uid) == data for uid, data in before.items())
    profiles = {
        'slot1-base': ({'R80', 'R83', 'R114'}, 'SLOT1'),
        'slot2': ({'R81', 'R82', 'R84', 'R106', 'R107'}, 'SLOT2'),
        'standalone': ({'R80', 'R83', 'R114'}, 'SOLO'),
    }
    all_straps = set().union({'R113'}, *(s for s, _ in profiles.values()))      # R113 is watched: it is never fitted
    pop = {}
    for name, (want, slot) in profiles.items():
        actual = read_bom(A08 / f'bom/bom-a08-{name}.csv') & all_straps
        wiring = interface()['slots'][slot]
        expected = {wiring[k] for k in ('cs_link', 'role_link', 'ready_link', 'drdy_link', 'bypass')
                    if k in wiring} | set(wiring['fitted_straps'])
        if slot == 'SOLO' and 'J18.5 to J18.8' not in wiring.get('ready_wire', ''):
            expected = None        # the plug-in wire replaces R113 on a base used alone
        pop[name] = {'fitted': sorted(actual), 'identity': wiring['gpio4_3_code'],
                     'pass': actual == expected == want}
    checks = {
        'saved_a07_design_and_evidence_byte_equal': matched == 146 and not design_changes,
        'exact_protected_copper': bool(protected) and protected_after == protected,
        'retained_mechanical_and_analog_placement': (
            set(geom_old) == footprint_refs == set(geom_new)
            and all(geom_new[r] == (approved(r, g) if r in STACK_DRILL | {'Y1'} else g) for r, g in geom_old.items())),
        'populations_match_harness_contract': all(row['pass'] for row in pop.values()),
    }
    evidence = {
        'base_commit': baseline['head'], 'board_sha256': sha(SAVED),
        'inventory_pin': PIN, 'checked_a07_file_count': len(baseline['sha256']) - 1,
        'matched_a07_engineering_files': matched, 'changed_a07_files': changed,
        'a07_hash_convention': {'content': f'LF-folded working file == LF-folded git blob at {PIN}',
                                'recorded_digest_matches': conventions,
                                'legacy_raw_digest_by_name': sorted(legacy)},
        'changed_gui_preferences': preferences, 'changed_design_or_evidence': design_changes,
        'same_exact_track_or_via': new_same, 'baseline_copper_objects': len(before),
        'candidate_copper_objects': len(after),
        'protected_objects': len(protected),
        'protected_objects_after': len(protected_after),
        'missing_or_modified_protected': missing_or_modified_protected,
        'added_protected_objects': added_protected,
        'approved_land_changes': {'J18, J19': 'hole 1.02 to 1.10 mm, pad 1.70 mm and positions unchanged',
                                  'Y1': 'pads 1.10 to 1.70 mm long, 0.60 mm longer at the outer ends only'},
        'populations': pop, 'checks': checks,
    }
    OUT.write_text(json.dumps(evidence, indent=2) + '\n', encoding='utf-8')
    print(f'candidate {sum(checks.values())}/{len(checks)} checks; retained {new_same}/{len(before)} track/via records '
          f'(protected {len(protected_after)}/{len(protected)}, added {len(added_protected)})')
    for name, result in checks.items():
        print(f'{name} = {result}')
    return 0 if all(checks.values()) else 1


if __name__ == '__main__':
    sys.exit(main())
