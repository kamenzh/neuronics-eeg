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
}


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


def add_items(b, items):
    for item in items:
        net = b.FindNet(item[1])
        if net is None:
            raise SystemExit(f'Unknown net {item[1]}')
        if item[0] == 'V':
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
        if any(not isinstance(t, k.PCB_VIA) and t.GetLayer() == k.In1_Cu for t in b.GetTracks()):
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
    if len(sys.argv) < 2 or sys.argv[1] not in ('add', 'lock', 'unlock', 'list', 'guard-zone'):
        raise SystemExit(__doc__)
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
        for name, items in ROUTES.items():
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
    unknown = [n for n in names if n not in ROUTES]
    if not names or unknown:
        raise SystemExit(f'Name routes to add from {sorted(ROUTES)}; unknown {unknown}')

    def edit(b):
        for n in names:
            if any(present(b, item) for item in ROUTES[n]):
                raise SystemExit(f'Route {n} (or part of it) is already on the board')
            add_items(b, ROUTES[n])
    guarded_write(edit, 'add ' + ' '.join(names))


if __name__ == '__main__':
    main()
