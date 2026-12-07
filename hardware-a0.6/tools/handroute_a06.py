#!/usr/bin/env python3
"""Add declared hand routes to the A0.6 board, guarded (run with KiCad's bundled Python).

Each route below is a list of copper segments and vias written out in millimetres, so
the copper added by hand is reviewable in Git. The tool works on a disposable copy:
it adds the declared items (all locked), refills zones, runs full schematic-parity DRC
and writes the working board only if DRC has no errors, no parity findings, no more
unconnected items or warnings than before, and In1.Cu still carries no tracks. A backup
of the previous board is kept beside it. It refuses to add a route twice.

  python handroute_a06.py add NAME [NAME ...]
  python handroute_a06.py lock      lock every track and via (before a router pass that
                                    must only add copper, never rip up reviewed routes)
  python handroute_a06.py guard-zone add the B.Cu GND pour under the In2 run of BIASINV_U6
  python handroute_a06.py unlock RE  unlock tracks and vias on nets matching RE (a router pass
                                    may then rip up and re-route those nets only)
  python handroute_a06.py list
  python handroute_a06.py dnp REF   set the do-not-populate attribute on one footprint (no copper
                                    change; the schematic symbol must carry the same flag)
  python handroute_a06.py silk-min  raise footprint silkscreen strokes below 0.15 mm to 0.15 mm,
                                    in Neuronic.pretty and on the board (review L-05)
  python handroute_a06.py field REF NAME VALUE  set one footprint field, e.g. Candidate_MPN
                                    (no copper change; keep the schematic field equal)

Sources of the geometry:
  biasinv_u1    A0.5 U1 pin 61 -> R20 route, copied verbatim (same coordinates in A0.6).
  avdd_u6_pins  Freerouting's A0.6 U1 route from AVDD pins 1-4 under the package to
                pin 59, shifted +70 mm in y to U6 (the clusters are identical, C1).
  biasinv_u6    A0.5's pin-61 escape shifted +70 mm, a via, then In2.Cu up the via-free
                column x = 89.8 mm to a via beside R58 pad 1 (architecture C3, review b
                F-05). A B.Cu GND pour under the In2 run is added by the zone step.
"""
import hashlib
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pcbnew as k

A06 = Path(__file__).resolve().parents[1]
PCB = A06 / 'kicad' / 'neuronic_a06.kicad_pcb'
sys.path.insert(0, str(Path(__file__).resolve().parent))
from route_a06 import drc  # noqa: E402

VIA = (0.6, 0.3)


def seg(net, layer, w, *pts):
    return [('T', net, layer, w, a, b) for a, b in zip(pts, pts[1:])]


def via(net, at):
    return [('V', net, at)]


def remove(net, layer, a, b):
    """Delete one existing track (a declared rip-up of router copper)."""
    return [('R', net, layer, a, b)]


def remove_via(net, at):
    """Delete one existing via (a declared rip-up of router copper)."""
    return [('RV', net, at)]


def shift(pts, dy):
    return [(x, round(y + dy, 4)) for x, y in pts]


A05_PIN61 = [(97.75, 86.338), (97.75, 85.545), (97.441, 85.237), (94.33, 85.237), (93.276, 84.182)]
U1_AVDD = [(94.338, 88.75), (97.038, 88.75), (98.163, 88.75), (98.838, 88.076),
           (98.838, 87.551), (98.75, 87.464), (98.75, 86.338)]

ROUTES = {
    'biasinv_u1': seg('BIASINV', 'F.Cu', 0.2, *A05_PIN61, (93.276, 81.637), (93.912, 81.0)),
    'avdd_u6_pins': seg('AVDD_5V', 'F.Cu', 0.25, *shift(U1_AVDD, 70)),
    'biasinv_u6': (seg('BIASINV_U6', 'F.Cu', 0.2, *shift(A05_PIN61, 70)) +
                   via('BIASINV_U6', (93.276, 154.182)) +
                   seg('BIASINV_U6', 'In2.Cu', 0.2, (93.276, 154.182), (89.8, 154.182),
                       (89.8, 76.25), (92.088, 76.25)) +
                   via('BIASINV_U6', (92.088, 76.25)) +
                   seg('BIASINV_U6', 'F.Cu', 0.2, (92.088, 76.25), (92.088, 75.0))),
    # Move the lower 6 mm of the router's ADS_START In2 trunk 0.3 mm right so CLKSEL_U6 (pin 52) can escape
    # to a via beside the pin; the trunk keeps its ends and layer.
    'ads_start_trunk_shift': (
        remove('ADS_START', 'In2.Cu', (102.8513, 94.1742), (102.8513, 155.5587)) +
        remove('ADS_START', 'In2.Cu', (102.8513, 155.5587), (104.6591, 157.3665)) +
        seg('ADS_START', 'In2.Cu', 0.2, (102.8513, 94.1742), (102.8513, 150.0), (103.15, 150.2987),
            (103.15, 155.8574), (104.6591, 157.3665))),
    # U6 pins 6, 8, 10 (EEG12, EEG11, EEG10): replace the router's capacitor-to-pin runs with
    # the U1 pattern for pins 6, 8, 10 (EEG6, EEG5, EEG4) shifted +70 mm. The input networks
    # are identical (C14/C13/C12 = C6/C5/C4 + 70 mm), and the U1 pattern leaves room for
    # EEG10, which the router left unconnected.
    'u6_inputs_pins_6_8_10': (
        remove('EEG12', 'F.Cu', (88.05, 155.0), (88.9015, 155.8515)) +
        remove('EEG12', 'F.Cu', (88.9015, 155.8515), (88.9015, 159.5295)) +
        remove('EEG12', 'F.Cu', (88.9015, 159.5295), (90.122, 160.75)) +
        remove('EEG12', 'F.Cu', (90.122, 160.75), (94.3375, 160.75)) +
        remove('EEG11', 'F.Cu', (88.05, 159.0), (88.05, 159.284)) +
        remove('EEG11', 'F.Cu', (88.05, 159.284), (90.516, 161.75)) +
        remove('EEG11', 'F.Cu', (90.516, 161.75), (94.3375, 161.75)) +
        seg('EEG12', 'F.Cu', 0.2, *shift([(88.05, 85.0), (93.2886, 90.2386), (93.2886, 90.4944),
                                          (93.5442, 90.75), (94.3375, 90.75)], 70)) +
        seg('EEG11', 'F.Cu', 0.2, *shift([(88.05, 89.0), (89.7448, 90.6948), (92.5262, 90.6948),
                                          (93.2661, 91.4347), (93.2661, 91.5227), (93.4934, 91.75),
                                          (94.3375, 91.75)], 70)) +
        seg('EEG10', 'F.Cu', 0.2, *shift([(88.05, 93.0), (89.0806, 91.9694), (91.7284, 91.9694),
                                          (92.509, 92.75), (94.3375, 92.75)], 70))),
    # Move the router's ADS_CS1_N via from (109.445, 90.330) down to (109.445, 92.800) so the
    # F.Cu row y = 90.25 opens for GPIO2_PD (U1 pin 44); the In2 run simply starts lower.
    'cs1_via_drop': (
        remove('ADS_CS1_N', 'F.Cu', (109.4448, 93.1427), (109.4448, 90.3297)) +
        remove_via('ADS_CS1_N', (109.4448, 90.3297)) +
        remove('ADS_CS1_N', 'In2.Cu', (109.4448, 90.3297), (109.4448, 85.5171)) +
        seg('ADS_CS1_N', 'F.Cu', 0.2, (109.4448, 93.1427), (109.4448, 92.8)) +
        via('ADS_CS1_N', (109.4448, 92.8)) +
        seg('ADS_CS1_N', 'In2.Cu', 0.2, (109.4448, 92.8), (109.4448, 85.5171))),
    # Move U6's ADS_PWDN_N via from (107.473, 163.248), where the pin-35 escape crossed in
    # front of pin 37, to (107.05, 165.3) right of pin 34; In2 then runs down x = 108.152 mm.
    # This opens the pocket right of pin 37 for the ADS_CLK escape via.
    'pwdn_u6_via_move': (
        remove('ADS_PWDN_N', 'F.Cu', (106.4731, 164.75), (106.8395, 164.3836)) +
        remove('ADS_PWDN_N', 'F.Cu', (106.8395, 164.3836), (106.8395, 163.8814)) +
        remove('ADS_PWDN_N', 'F.Cu', (106.8395, 163.8814), (107.4729, 163.248)) +
        remove_via('ADS_PWDN_N', (107.4729, 163.248)) +
        remove('ADS_PWDN_N', 'In2.Cu', (108.1521, 162.5688), (107.4729, 163.248)) +
        seg('ADS_PWDN_N', 'F.Cu', 0.2, (106.4731, 164.75), (106.7, 164.75), (107.05, 165.1), (107.05, 165.3)) +
        via('ADS_PWDN_N', (107.05, 165.3)) +
        seg('ADS_PWDN_N', 'In2.Cu', 0.2, (107.05, 165.3), (108.1521, 165.3), (108.1521, 162.5688))),
    # ADS_CLK escape from U6 pin 37 into that pocket: a via 1.5 mm from the pad end, clear of
    # the ADS_CS2_N vias. maze_ADS_CLK_u6 (maze_a06.py --start-via 107.2,163.6 --via-cost 40)
    # continues from it on B.Cu and F.Cu to the R70/R71 node; add both in one guarded write.
    'clk_u6_escape': (
        seg('ADS_CLK', 'F.Cu', 0.2, (105.6625, 163.75), (107.05, 163.75), (107.2, 163.6)) +
        via('ADS_CLK', (107.2, 163.6))),
    # Dead copper behind the four via_dangling warnings. The DVDD_3V3 (C39) and AVDD_5V (C35)
    # vias are seeded A0.5 stubs whose B.Cu continuations were not seeded; A0.6 reaches the
    # nearest U1 supply pins over the same paths as A0.5 (C35 -> pin 59 6.49 mm, C39 -> pin 48
    # 1.99 mm). The ADS_CS2_N stub and the GPIO3_PD via (a B.Cu-only pass-through) are
    # router leftovers.
    'tidy_dangling': (
        remove('DVDD_3V3', 'F.Cu', (107.7, 88.2), (108.5, 88.2)) + remove_via('DVDD_3V3', (108.5, 88.2)) +
        remove('AVDD_5V', 'F.Cu', (97.45, 81.5), (97.45, 79.7)) + remove_via('AVDD_5V', (97.45, 79.7)) +
        remove('ADS_CS2_N', 'F.Cu', (107.9584, 163.9212), (107.4412, 164.4384)) +
        remove('ADS_CS2_N', 'F.Cu', (108.1157, 163.9212), (107.9584, 163.9212)) +
        remove_via('ADS_CS2_N', (107.4412, 164.4384)) +
        remove_via('GPIO3_PD', (105.8567, 111.6312))),
    # Review L-02 (milestone 6): the 13.8 mm B.Cu MOSI run at x = 107.9625 sat 0.21 mm above
    # ADS_PWDN_N on In2 (x = 107.887) instead of over the In2 GND pour. Move it 1.94 mm east,
    # over the pour, between the DVDD_3V3 via (108.663, 152.518) and the GND via (110.95, 146.725).
    'mosi_off_pwdn': (
        remove('SPI_MOSI', 'B.Cu', (107.9625, 154.75), (107.9625, 140.95)) +
        seg('SPI_MOSI', 'B.Cu', 0.2, (107.9625, 154.75), (109.9, 152.8125), (109.9, 142.8875),
            (107.9625, 140.95))),
    # Same check, J11: B.Cu HOST_ADS_RESET_N shared the channel between the J11 pin columns
    # (x = 134.27) with In2 HOST_ADS_CS1_N for 2.45 mm. Leave the channel at once, between
    # J11.7 and J11.9, and rejoin the existing run at x = 129.31.
    'reset_off_cs1': (
        remove('HOST_ADS_RESET_N', 'B.Cu', (134.27, 96.89), (134.27, 98.5188)) +
        remove('HOST_ADS_RESET_N', 'B.Cu', (134.27, 98.5188), (133.4771, 99.3117)) +
        remove('HOST_ADS_RESET_N', 'B.Cu', (133.4771, 99.3117), (125.312, 99.3117)) +
        seg('HOST_ADS_RESET_N', 'B.Cu', 0.2, (134.27, 96.89), (131.7283, 96.89), (129.3066, 99.3117),
            (125.312, 99.3117))),
}


def json_routes():
    """Routes proposed by maze_a06.py and stored in handroutes-a06.json."""
    store = Path(__file__).resolve().parent / 'handroutes-a06.json'
    out = {}
    if store.exists():
        import json
        for name, r in json.loads(store.read_text(encoding='utf-8')).items():
            items = []
            for it in r['items']:
                if it[0] == 'V':
                    items += via(r['net'], (it[1], it[2]))
                elif it[0] == 'RV':
                    items += remove_via(r['net'], (it[1], it[2]))
                elif it[0] == 'R':
                    items += remove(r['net'], it[1], (it[2], it[3]), (it[4], it[5]))
                else:
                    items += seg(r['net'], it[1], r['width'], (it[2], it[3]), (it[4], it[5]))
            out[name] = items
    return out


# B.Cu GND pour under the In2 run of BIASINV_U6 (architecture C3, review b F-05): at least
# 1.5 mm each side of the In2 trace, which is 0.21 mm above B.Cu (JLC04161H-7628 prepreg),
# so B.Cu is its nearest reference. Island removal drops any piece without a GND via.
GUARD_ZONE = [(88.3, 74.75), (93.6, 74.75), (93.6, 77.75), (91.3, 77.75), (91.3, 152.7),
              (94.8, 152.7), (94.8, 155.7), (88.3, 155.7)]
GUARD_NAME = 'BIASINV_U6 B.Cu GND guard'


def add_guard_zone(b):
    if any(z.GetLayer() == k.B_Cu for z in b.Zones()):
        raise SystemExit('A B.Cu zone already exists')
    z = k.ZONE(b)
    z.SetLayer(k.B_Cu); z.SetNet(b.FindNet('GND')); z.SetZoneName(GUARD_NAME)
    outline = z.Outline(); outline.NewOutline()
    for x, y in GUARD_ZONE:
        outline.Append(k.FromMM(x), k.FromMM(y))
    z.SetLocalClearance(k.FromMM(0.25)); z.SetMinThickness(k.FromMM(0.2))
    z.SetPadConnection(k.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(k.FromMM(0.5)); z.SetThermalReliefSpokeWidth(k.FromMM(0.5))
    z.SetIslandRemovalMode(k.ISLAND_REMOVAL_MODE_ALWAYS)
    b.Add(z)


def mm(v):
    return k.FromMM(v)


def pt(p):
    return k.VECTOR2I(mm(p[0]), mm(p[1]))


def present(b, item):
    """True if an identical track or via already exists."""
    for t in b.GetTracks():
        if t.GetNetname() != item[1]:
            continue
        if item[0] == 'V' and isinstance(t, k.PCB_VIA) and t.GetPosition() == pt(item[2]):
            return True
        if item[0] == 'T' and not isinstance(t, k.PCB_VIA) and \
                {(t.GetStart().x, t.GetStart().y), (t.GetEnd().x, t.GetEnd().y)} == \
                {(pt(item[4]).x, pt(item[4]).y), (pt(item[5]).x, pt(item[5]).y)}:
            return True
    return False


IN1_TRACK = re.compile(r'\((?:segment|arc)\s+(?:\((?!layer )[^()]*\)\s*)*\(layer "In1\.Cu"\)')
GRAVE = []  # removed items stay referenced: freeing their SWIG wrappers corrupts later calls


def add_items(b, items):
    pool = list(b.GetTracks())  # snapshot once; KiCad 10 SWIG breaks GetTracks() after removals
    for item in items:
        net = b.FindNet(item[1])
        if net is None:
            raise SystemExit(f'Unknown net {item[1]}')
        if item[0] == 'RV':
            want = pt(item[2])
            hits = [t for t in pool if isinstance(t, k.PCB_VIA) and t.GetNetname() == item[1]
                    and abs(t.GetPosition().x - want.x) <= 1000 and abs(t.GetPosition().y - want.y) <= 1000]
            if len(hits) != 1:
                raise SystemExit(f'Declared via removal not found exactly once: {item}')
            b.Remove(hits[0]); pool.remove(hits[0]); GRAVE.append(hits[0])
        elif item[0] == 'R':
            def close(p, q):  # declared ends are rounded to 1 um in the source
                return abs(p.x - q.x) <= 1000 and abs(p.y - q.y) <= 1000
            a, e = pt(item[3]), pt(item[4])
            hits = [t for t in pool if not isinstance(t, k.PCB_VIA) and t.GetNetname() == item[1]
                    and b.GetLayerName(t.GetLayer()) == item[2]
                    and ((close(t.GetStart(), a) and close(t.GetEnd(), e)) or
                         (close(t.GetStart(), e) and close(t.GetEnd(), a)))]
            if len(hits) != 1:
                raise SystemExit(f'Declared removal not found exactly once: {item}')
            b.Remove(hits[0]); pool.remove(hits[0]); GRAVE.append(hits[0])
        elif item[0] == 'V':
            v = k.PCB_VIA(b)
            v.SetPosition(pt(item[2])); v.SetWidth(mm(VIA[0])); v.SetDrill(mm(VIA[1]))
            v.SetLayerPair(k.F_Cu, k.B_Cu); v.SetNet(net); v.SetLocked(True); b.Add(v)
        else:
            t = k.PCB_TRACK(b)
            t.SetStart(pt(item[4])); t.SetEnd(pt(item[5])); t.SetLayer(b.GetLayerID(item[2]))
            t.SetWidth(mm(item[3])); t.SetNet(net); t.SetLocked(True); b.Add(t)


def guarded_write(edit, label):
    original = PCB.read_bytes()
    with tempfile.TemporaryDirectory(prefix='neuronic-a06-hand-') as tmp:
        project = Path(tmp) / 'kicad'
        shutil.copytree(PCB.parent, project)
        candidate = project / PCB.name
        _, before, _ = drc(candidate, Path(tmp) / 'before.json', True)
        b = k.LoadBoard(str(candidate))
        edit(b)
        b.BuildConnectivity()
        k.ZONE_FILLER(b).Fill(b.Zones())
        k.SaveBoard(str(candidate), b)
        if IN1_TRACK.search(candidate.read_text(encoding='utf-8')):
            raise SystemExit('Refusing: a track on the In1 ground plane')
        _, after, data = drc(candidate, Path(tmp) / 'after.json', True)
        worse = [key for key in ('errors', 'schematic_parity', 'unconnected_items', 'warnings')
                 if after[key] > (0 if key in ('errors', 'schematic_parity') else before[key])]
        if worse:
            kinds = sorted({(v['type'], v['description'][:60]) for v in data.get('violations', [])
                            if v.get('severity') == 'error'})
            raise SystemExit(f'Refusing {label}: DRC {before} -> {after}; worse {worse} {kinds}')
        if PCB.read_bytes() != original:
            raise SystemExit('Working board changed during validation')
        backup = PCB.with_name(PCB.name + '.pre-hand-' + hashlib.sha256(original).hexdigest()[:12] + '.bak')
        if not backup.exists():
            backup.write_bytes(original)
        PCB.write_bytes(candidate.read_bytes())
        print(f'{label}: DRC {before} -> {after}; backup {backup.name}')


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ('add', 'lock', 'unlock', 'list', 'guard-zone', 'dnp', 'silk-min', 'field'):
        raise SystemExit(__doc__)
    if sys.argv[1] == 'dnp':
        if len(sys.argv) != 3:
            raise SystemExit('dnp needs one reference')

        def edit(b):
            fp = b.FindFootprintByReference(sys.argv[2])
            if fp is None:
                raise SystemExit(f'No footprint {sys.argv[2]}')
            fp.SetAttributes(fp.GetAttributes() | k.FP_DNP)
            print('marked', sys.argv[2], 'DNP')
        guarded_write(edit, 'dnp ' + sys.argv[2])
        return
    if sys.argv[1] == 'field':
        if len(sys.argv) != 5:
            raise SystemExit('field needs REF NAME VALUE')
        ref, name, value = sys.argv[2:5]

        def edit(b):
            fp = b.FindFootprintByReference(ref)
            if fp is None or not fp.HasField(name):
                raise SystemExit(f'No field {name} on {ref}')
            print(ref, name, fp.GetFieldText(name), '->', value)
            fp.SetField(name, value)
        guarded_write(edit, f'field {ref} {name}')
        return
    if sys.argv[1] == 'silk-min':
        # Review L-05: raise footprint silkscreen strokes to the legend minimum, in the bundled
        # library copies (text edit, so the files stay as reviewed) and on the board, together.
        from make_footprints import SILK_MIN, widen_silk
        saved = {p: p.read_bytes() for p in (PCB.parent / 'Neuronic.pretty').glob('*.kicad_mod')}
        for p, data in saved.items():
            p.write_bytes(widen_silk(data.decode('utf-8')).encode('utf-8'))

        def edit(b):
            n = 0
            for fp in b.GetFootprints():
                for g in fp.GraphicalItems():
                    if (g.GetLayer() in (k.F_SilkS, k.B_SilkS) and isinstance(g, k.PCB_SHAPE)
                            and 0 < g.GetWidth() < k.FromMM(SILK_MIN)):
                        g.SetWidth(k.FromMM(SILK_MIN)); n += 1
            print('widened', n, 'footprint silkscreen strokes to', SILK_MIN, 'mm')
        try:
            guarded_write(edit, 'silk-min')
        except SystemExit:
            for p, data in saved.items():
                p.write_bytes(data)
            raise
        return
    if sys.argv[1] == 'unlock':
        if len(sys.argv) != 3:
            raise SystemExit('unlock needs one net-name regular expression')
        pattern = re.compile(sys.argv[2])

        def edit(b):
            n = 0
            for t in b.GetTracks():
                if t.IsLocked() and pattern.search(t.GetNetname()):
                    t.SetLocked(False); n += 1
            print('unlocked', n, 'items on nets matching', pattern.pattern)
        guarded_write(edit, 'unlock')
        return
    if sys.argv[1] == 'guard-zone':
        guarded_write(add_guard_zone, 'guard-zone')
        return
    if sys.argv[1] == 'list':
        for name, items in {**ROUTES, **json_routes()}.items():
            print(name, len(items), 'items')
        return
    if sys.argv[1] == 'lock':
        def edit(b):
            n = 0
            for t in b.GetTracks():
                if not t.IsLocked():
                    t.SetLocked(True); n += 1
            print('locked', n)
        guarded_write(edit, 'lock')
        return
    names = sys.argv[2:]
    routes = {**ROUTES, **json_routes()}
    unknown = [n for n in names if n not in routes]
    if not names or unknown:
        raise SystemExit(f'Name routes to add from {sorted(routes)}; unknown {unknown}')

    def edit(b):
        for n in names:
            if any(present(b, item) for item in routes[n] if item[0] not in ('R', 'RV')):
                raise SystemExit(f'Route {n} (or part of it) is already on the board')
            add_items(b, routes[n])
    guarded_write(edit, 'add ' + ' '.join(names))


if __name__ == '__main__':
    main()
