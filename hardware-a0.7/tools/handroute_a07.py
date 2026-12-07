#!/usr/bin/env python3
"""The only tool that writes copper to the A0.7 board (run with KiCad's bundled Python).

Every copper edit is a named, idempotent operation, written out in millimetres so the copper
added by hand is reviewable in Git. Each command works on a disposable copy of the project:
it makes the edit (new items locked), refills zones, runs full schematic-parity DRC and writes
the working board only if DRC has no errors, no parity findings, no more unconnected items or
warnings than before, and In1.Cu still carries no tracks. A backup of the previous board is
kept beside it (`*.pre-hand-*.bak`, untracked). It refuses to add a route twice. Autorouter
output enters only through route_a07.py's guarded import, which records the session hash.

  python handroute_a07.py zones          In1.Cu as a power layer with the solid GND plane, and the
                                         In2.Cu GND pour, both on design-a07.json board.pour (they
                                         start at x = 69 mm, behind the jack zone; check 15)
  python handroute_a07.py add NAME [NAME ...]   add declared routes (ROUTES below, or the
                                         proposals stored in handroutes-a07.json)
  python handroute_a07.py list
  python handroute_a07.py lock           lock every track and via (before a router pass that
                                         must only add copper)
  python handroute_a07.py unlock RE      unlock tracks and vias on nets matching RE
  python handroute_a07.py tidy-overlaps  delete track pieces lying wholly inside another track of
                                         the same net, layer and width or wider, and zero-length
                                         pieces (no electrical change; check 4)

Proposals in handroutes-a07.json come from seed_a07.py (A0.6 copper reused where A0.7 kept
A0.6's placement, GND fanout) and maze_a07.py (single connections). Each item there is
["T", net, layer, width, x1, y1, x2, y2], ["V", net, x, y] (0.6/0.3 mm via, through),
["R", net, layer, x1, y1, x2, y2] (declared removal) or ["RV", net, x, y].
"""
import hashlib
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

import pcbnew as k

A07 = Path(__file__).resolve().parents[1]
PCB = A07 / 'kicad' / 'neuronic_a07.kicad_pcb'
STORE = Path(__file__).resolve().parent / 'handroutes-a07.json'
sys.path.insert(0, str(Path(__file__).resolve().parent))
from route_a07 import drc  # noqa: E402

VIA = (0.6, 0.3)


def seg(net, layer, w, *pts):
    return [('T', net, layer, w, a, b) for a, b in zip(pts, pts[1:])]


def via(net, at):
    return [('V', net, at)]


def remove(net, layer, a, b):
    return [('R', net, layer, a, b)]


def remove_via(net, at):
    return [('RV', net, at)]


# ---- declared hand routes ------------------------------------------------------------------
ROUTES = {}
# ref_filtered (check 1): the base REF node, all F.Cu, no via. R18.2 -> D9.3 -> C9.1 in a line at
# y = 135 (as the channel chains run R2 -> clamp -> 470 pF), C9.1 -> C15.1 straight down, and
# C9.1 -> U11 +IN (pin 3) over the top of C9: C9.2 and C15.2 leave a 1.15 mm gap, too narrow for a
# 0.2 mm track with 0.5 mm each side, so the path climbs out of C9.1, runs east at y = 133.55,
# drops at x = 93.05 west of U11 pins 1 and 2 and enters pin 3 from the west. Length 9.37 mm
# (<= 10); nearest other copper by construction 0.54 mm (U11 pin 2), 0.62 mm (C9.2), 0.56 mm
# (U11 pins 1-2 from the x = 93.05 run). R98.1 (DNP fallback) hangs off U11.3.
ROUTES['ref_filtered'] = (
    seg('REF_FILTERED', 'F.Cu', 0.2, (75.912, 135.0), (84.438, 135.0), (88.05, 135.0), (88.05, 137.6)) +
    seg('REF_FILTERED', 'F.Cu', 0.2, (88.05, 135.0), (88.05, 134.1), (88.6, 133.55), (92.65, 133.55),
        (93.05, 133.95), (93.05, 135.55), (93.45, 135.95), (94.362, 135.95)) +
    seg('REF_FILTERED', 'F.Cu', 0.2, (94.362, 135.95), (94.588, 138.4)))
# ref_mod: the module REF node joins the six INxN pins (5, 7, ..., 15) of U1. The A0.6 pattern of
# 0.15 mm stubs inward under the package to x = 96.4 mm is kept (three stubs and the 103.25-102.25
# jog came over in a06_copy), but the bus joining them stays on F.Cu under the package: in A0.7
# the node ends at C90/R97 beside U1, not at a second ADC, so the A0.6 vias and B.Cu bus are
# removed. Pin 15 then runs outward to R97.2, and C90.1 sits straight above R97.2.
ROUTES['ref_mod'] = (
    remove('REF_MOD', 'B.Cu', (96.4, 98.25), (96.4, 103.25)) +
    remove_via('REF_MOD', (96.4, 98.25)) + remove_via('REF_MOD', (96.4, 103.25)) +
    seg('REF_MOD', 'F.Cu', 0.15, (94.3375, 99.25), (96.4, 99.25)) +
    seg('REF_MOD', 'F.Cu', 0.15, (94.3375, 100.25), (96.4, 100.25)) +
    seg('REF_MOD', 'F.Cu', 0.15, (94.3375, 101.25), (96.4, 101.25)) +
    seg('REF_MOD', 'F.Cu', 0.2, (96.4, 98.25), (96.4, 99.25), (96.4, 100.25), (96.4, 101.25), (96.4, 102.25)) +
    seg('REF_MOD', 'F.Cu', 0.15, (94.3375, 103.25), (93.238, 103.25), (92.6, 103.888), (91.8, 103.888)) +
    seg('REF_MOD', 'F.Cu', 0.2, (91.8, 103.888), (91.8, 102.15)))


def json_routes():
    out = {}
    if STORE.exists():
        for name, r in json.loads(STORE.read_text(encoding='utf-8'))['routes'].items():
            items = []
            for it in r['items']:
                kind, net = it[0], it[1]
                if kind == 'T':
                    items += seg(net, it[2], it[3], (it[4], it[5]), (it[6], it[7]))
                elif kind == 'V':
                    items += via(net, (it[2], it[3]))
                elif kind == 'R':
                    items += remove(net, it[2], (it[3], it[4]), (it[5], it[6]))
                elif kind == 'RV':
                    items += remove_via(net, (it[2], it[3]))
                else:
                    raise SystemExit(f'unknown item kind in {STORE.name} route {name}: {it}')
            out[name] = items
    return out


# ---- board edits ------------------------------------------------------------------------------
def mm(v):
    return k.FromMM(v)


def pt(p):
    return k.VECTOR2I(mm(p[0]), mm(p[1]))


def add_zones(b):
    if any(z.GetLayer() in (k.In1_Cu, k.In2_Cu) for z in b.Zones()):
        raise SystemExit('Inner-layer zones already exist; zones refused')
    pour = json.loads((A07 / 'design-a07.json').read_text(encoding='utf-8'))['board']['pour']
    gnd = b.FindNet('GND')
    b.SetLayerType(k.In1_Cu, k.LT_POWER)
    for layer in (k.In1_Cu, k.In2_Cu):
        z = k.ZONE(b)
        z.SetLayer(layer); z.SetNet(gnd); z.SetAssignedPriority(0)
        x0, y0, x1, y1 = pour
        outline = z.Outline(); outline.NewOutline()
        for x, y in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]:
            outline.Append(mm(x), mm(y))
        z.SetLocalClearance(mm(0.25)); z.SetMinThickness(mm(0.2))
        z.SetPadConnection(k.ZONE_CONNECTION_THERMAL)
        z.SetThermalReliefGap(mm(0.5)); z.SetThermalReliefSpokeWidth(mm(0.5))
        z.SetIslandRemovalMode(k.ISLAND_REMOVAL_MODE_ALWAYS)
        b.Add(z)
    print(f'zones: In1.Cu (power layer) GND plane and In2.Cu GND pour on {pour}')


def present(b, item):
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


def close(p, q):
    return abs(p.x - q.x) <= 1000 and abs(p.y - q.y) <= 1000   # declared ends are rounded to 1 um


def add_items(b, items):
    pool = list(b.GetTracks())  # snapshot once; KiCad 10 SWIG breaks GetTracks() after removals
    for item in items:
        net = b.FindNet(item[1])
        if net is None:
            raise SystemExit(f'Unknown net {item[1]}')
        if item[0] == 'RV':
            hits = [t for t in pool if isinstance(t, k.PCB_VIA) and t.GetNetname() == item[1]
                    and close(t.GetPosition(), pt(item[2]))]
            if len(hits) != 1:
                raise SystemExit(f'Declared via removal not found exactly once: {item}')
            b.Remove(hits[0]); pool.remove(hits[0]); GRAVE.append(hits[0])
        elif item[0] == 'R':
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
            if item[2] == 'In1.Cu':
                raise SystemExit(f'Refusing a track on the In1 ground plane: {item}')
            t = k.PCB_TRACK(b)
            t.SetStart(pt(item[4])); t.SetEnd(pt(item[5])); t.SetLayer(b.GetLayerID(item[2]))
            t.SetWidth(mm(item[3])); t.SetNet(net); t.SetLocked(True); b.Add(t)


def guarded_write(edit, label):
    original = PCB.read_bytes()
    with tempfile.TemporaryDirectory(prefix='neuronic-a07-hand-') as tmp:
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
            kinds = sorted({(v['type'], v['description'][:60],
                             tuple((round(i['pos']['x'], 2), round(i['pos']['y'], 2)) for i in v.get('items', [])[:2]))
                            for v in data.get('violations', [])
                            if v.get('severity') == 'error' or 'warnings' in worse})
            raise SystemExit(f'Refusing {label}: DRC {before} -> {after}; worse {worse} {kinds[:12]}')
        if PCB.read_bytes() != original:
            raise SystemExit('Working board changed during validation')
        backup = PCB.with_name(PCB.name + '.pre-hand-' + hashlib.sha256(original).hexdigest()[:12] + '.bak')
        if not backup.exists():
            backup.write_bytes(original)
        PCB.write_bytes(candidate.read_bytes())
        print(f'{label}: DRC {before} -> {after}; backup {backup.name}')


def contained_pieces(b):
    """Tracks lying wholly inside another track of the same net, layer and width or wider
    (collinear, both ends on it), plus zero-length tracks."""
    tracks = [t for t in b.GetTracks() if t.GetClass() == 'PCB_TRACK']
    out = []
    for t in tracks:
        a, e = t.GetStart(), t.GetEnd()
        if a == e:
            out.append(t)
            continue
        for c in tracks:
            if c is t or c in out or c.GetNetCode() != t.GetNetCode() or c.GetLayer() != t.GetLayer() \
                    or c.GetWidth() < t.GetWidth():
                continue
            p, q = c.GetStart(), c.GetEnd()
            dx, dy = q.x - p.x, q.y - p.y
            L2 = dx * dx + dy * dy
            if L2 == 0:
                continue

            def on(v):
                cross = (v.x - p.x) * dy - (v.y - p.y) * dx
                if abs(cross) > 1000 * L2 ** 0.5:
                    return False
                s = ((v.x - p.x) * dx + (v.y - p.y) * dy) / L2
                return -1e-6 <= s <= 1 + 1e-6
            if on(a) and on(e):
                out.append(t)
                break
    return out


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'zones':
        guarded_write(add_zones, 'zones')
    elif cmd == 'list':
        for name, items in {**ROUTES, **json_routes()}.items():
            print(name, len(items), 'items')
    elif cmd == 'lock':
        def edit(b):
            n = 0
            for t in b.GetTracks():
                if not t.IsLocked():
                    t.SetLocked(True); n += 1
            print('locked', n)
        guarded_write(edit, 'lock')
    elif cmd == 'unlock' and len(sys.argv) == 3:
        pattern = re.compile(sys.argv[2])

        def edit(b):
            n = 0
            for t in b.GetTracks():
                if t.IsLocked() and pattern.search(t.GetNetname()):
                    t.SetLocked(False); n += 1
            print('unlocked', n, 'items on nets matching', pattern.pattern)
        guarded_write(edit, 'unlock ' + sys.argv[2])
    elif cmd == 'tidy-overlaps':
        def edit(b):
            pieces = contained_pieces(b)
            for t in pieces:
                print('  remove', t.GetNetname(), b.GetLayerName(t.GetLayer()),
                      (round(t.GetStart().x / 1e6, 4), round(t.GetStart().y / 1e6, 4)),
                      (round(t.GetEnd().x / 1e6, 4), round(t.GetEnd().y / 1e6, 4)))
            for t in pieces:
                b.Remove(t); GRAVE.append(t)
            print('removed', len(pieces), 'contained or zero-length track pieces')
        guarded_write(edit, 'tidy-overlaps')
    elif cmd == 'add':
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
    else:
        raise SystemExit(__doc__)


if __name__ == '__main__':
    main()
