#!/usr/bin/env python3
"""Stage explicit A0.8 routes and import only a parity- and DRC-clean candidate.

A record may also carry a schematic delta (A0.8 RC2): "add_parts" adds footprints that the regenerated schematic
has and the board lacks, and "pad_nets" reassigns the listed pads to their netlist nets. Both are guarded: before
the edit every other pad must already carry its netlist net. Pass a delta record with --record.
"""
import argparse
import hashlib
import json
import math
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

import pcbnew as k

import maze_a08 as maze
from a08_common import design

BASE = maze.PCB
SCRATCH = maze.A08 / '.routing'
WORK = SCRATCH / 'kicad' / BASE.name
RECORD = maze.A08 / 'tools/routes-a08.json'
LAYERS = ('F.Cu', 'B.Cu', 'In2.Cu')
DETACHED = []


def vector(point):
    return k.VECTOR2I(*(k.FromMM(v) for v in point))


def point(value):
    return k.ToMM(value.x), k.ToMM(value.y)


def pads(board):
    return {f'{fp.GetReference()}.{p.GetNumber()}': p for fp in board.GetFootprints() for p in fp.Pads()}


def endpoint(name, board, by_pad):
    if isinstance(name, list):
        x, y, *layers = name
        return (x, y), layers or list(LAYERS)
    pad = by_pad[name]
    return point(pad.GetPosition()), [layer for layer in LAYERS if pad.IsOnLayer(board.GetLayerID(layer))]


def add(board, net_name, items):
    net = board.FindNet(net_name)
    for item in items:
        if item[0] == 'V':
            via = k.PCB_VIA(board)
            via.SetPosition(vector(item[1]))
            via.SetViaType(k.VIATYPE_THROUGH)
            via.SetLayerPair(k.F_Cu, k.B_Cu)
            via.SetWidth(k.FromMM(item[2] if len(item) > 2 else 0.60))
            via.SetDrill(k.FromMM(0.30))
            copper = via
        else:
            _, layer, width, start, end = item
            if layer not in LAYERS:
                raise ValueError(f'Cannot add copper on {layer}')
            copper = k.PCB_TRACK(board)
            copper.SetLayer(board.GetLayerID(layer))
            copper.SetWidth(k.FromMM(width))
            copper.SetStart(vector(start))
            copper.SetEnd(vector(end))
        copper.SetNet(net)
        copper.SetLocked(True)
        board.Add(copper)


def propose(board, route, by_pad):
    net, first, last = route[:3]
    parameters = route[3] if len(route) > 3 else {}
    start, end = (endpoint(p, board, by_pad) for p in (first, last))
    if parameters.get('reverse'):
        start, end = end, start
    for p in (first, last):
        if isinstance(p, str) and by_pad[p].GetNetname() != net:
            raise ValueError(f'{p} is not on {net}')
    res = parameters.get('res', .10)
    maze.RES = res
    maze.SAFE = parameters.get('safe', .025)
    maze.VIA_R = parameters.get('via', .60) / 2
    width = parameters.get('width', .20)
    names = parameters.get('layers', list(LAYERS))
    margin = parameters.get('margin', 4.0)
    ox, oy = [a - res * math.ceil((a - min(a, b) + margin) / res) for a, b in zip(start[0], end[0])]
    box = ox, oy, max(start[0][0], end[0][0]) + margin, max(start[0][1], end[0][1]) + margin
    field = maze.build(board, net, box, names)
    path = maze.search(field, start, end, width / 2, names)
    if not path:
        print(f'OPEN {net}: {first} → {last}', flush=True)
        return None
    items = [['T', item[1], width, item[2:4], item[4:6]] if item[0] == 'T'
             else ['V', item[1:], 2 * maze.VIA_R]
             for item in maze.to_items(field, path, start, end)]
    print(f'{net}: {first} → {last}, {len(items)} objects', flush=True)
    return items


def netlist(schematic):
    """Export the staged schematic's XML netlist into the scratch folder; return comps and pin nets."""
    out = SCRATCH / 'netlist-staged.xml'
    subprocess.run([maze.CLI, 'sch', 'export', 'netlist', '--format', 'kicadxml', '-o', str(out), str(schematic)],
                   check=True, capture_output=True)
    tree = ET.parse(out)
    comps = {c.attrib['ref']: c for c in tree.findall('components/comp')}
    pin_nets = {(n.attrib['ref'], n.attrib['pin']): net.attrib['name']
                for net in tree.findall('nets/net') for n in net.findall('node')}
    return comps, pin_nets


def schematic_delta(board, edit):
    """Add the listed footprints and reassign the listed pads, from the regenerated schematic (guarded)."""
    add_refs = edit.get('add_parts', [])
    pad_edits = {ref: set(pins) for ref, pins in edit.get('pad_nets', {}).items()}
    if not add_refs and not pad_edits:
        return
    comps, pin_nets = netlist(WORK.with_suffix('.kicad_sch'))
    parts = {p['ref']: p for p in design()['parts']}
    footprints = {fp.GetReference(): fp for fp in board.GetFootprints()}
    declared = {(ref, pin) for ref, pins in pad_edits.items() for pin in pins}
    mismatched = []
    for ref, fp in footprints.items():
        if fp.GetAttributes() & k.FP_BOARD_ONLY:
            continue
        for pad in fp.Pads():
            want = pin_nets.get((ref, pad.GetNumber()), '')
            if pad.GetNetname() != want and (ref, pad.GetNumber()) not in declared:
                mismatched.append(f'{ref}.{pad.GetNumber()}: board {pad.GetNetname()!r}, schematic {want!r}')
    if mismatched:
        raise SystemExit('Pads outside the declared delta disagree with the schematic: ' + '; '.join(mismatched[:12]))
    nets = {}

    def net_of(name):
        if name not in nets:
            found = board.FindNet(name)
            if found is None:
                found = k.NETINFO_ITEM(board, name)
                board.Add(found)
            nets[name] = found
        return nets[name]

    for ref, pin in sorted(declared):
        pad = footprints[ref].FindPadByNumber(pin)
        want = pin_nets[(ref, pin)]
        if pad is None or pad.GetNetname() == want:
            raise SystemExit(f'Declared pad {ref}.{pin} does not change.')
        pad.SetNet(net_of(want))
    project_id = re.search(r'\(uuid "?([0-9a-f-]{36})"?\)', WORK.with_suffix('.kicad_sch').read_text(encoding='utf-8'))[1]
    for ref in add_refs:
        if ref in footprints or ref not in parts or ref not in comps:
            raise SystemExit(f'{ref} must be in the design and the schematic and absent from the board.')
        desc, comp = parts[ref], comps[ref]
        lib, name = comp.findtext('footprint').split(':')
        if lib != 'Neuronic':
            raise SystemExit(f'{ref}: footprint {lib}:{name} is not in the project library.')
        footprint = k.FootprintLoad(str(WORK.parent / 'Neuronic.pretty'), name)
        footprint.SetFPID(k.LIB_ID(lib, name))
        board.Add(footprint)
        x, y, angle = desc['pcb']
        footprint.SetPosition(vector((x, y)))
        if footprint.IsFlipped() != (desc.get('pcb_side') == 'B'):
            footprint.Flip(footprint.GetPosition(), False)
        footprint.SetOrientationDegrees(angle)
        footprint.SetReference(ref)
        footprint.SetValue(comp.findtext('value'))
        footprint.SetPath(k.KIID_PATH('/' + project_id + comp.find('sheetpath').attrib['tstamps']
                                      + comp.findtext('tstamps')))
        for field in comp.findall('fields/field'):
            if field.attrib['name'] in ('Candidate_MPN', 'Variant'):
                footprint.SetField(field.attrib['name'], field.text or '')
                footprint.GetField(field.attrib['name']).SetVisible(False)
        for pad in footprint.Pads():
            pad.SetNet(net_of(pin_nets.get((ref, pad.GetNumber()), '')))
        footprint.Reference().SetLayer(k.B_Fab if footprint.IsFlipped() else k.F_Fab)
        footprint.Value().SetVisible(False)
        print(f'added {ref} {lib}:{name} at {desc["pcb"]} side {desc.get("pcb_side", "F")}', flush=True)


def drc(board_path, *, refill, strict=True):
    suffix = 'refill' if refill else 'saved'
    report = SCRATCH / f'drc-{suffix}.json'
    if report.exists():
        report.unlink()
    extra = ['--refill-zones'] if refill else []
    subprocess.run([maze.CLI, 'pcb', 'drc', '--schematic-parity', '--severity-all', '--all-track-errors',
                    '--format', 'json', *extra, '-o', str(report), str(board_path)], check=True)
    data = json.loads(report.read_text(encoding='utf-8'))
    keys = ('violations', 'unconnected_items', 'schematic_parity')
    if data['source'] != board_path.name or (strict and any(data[key] for key in keys)):
        raise SystemExit(f'Guard refused import. Inspect {report}')
    return data


def cleanup():
    """Remove only DRC-identified dangling ends in the staged layout."""
    for _ in range(12):
        data = drc(WORK, refill=False, strict=False)
        dead = {v['items'][0]['uuid'] for v in data['violations']
                if v['type'] in ('track_dangling', 'via_dangling')}
        if not dead:
            return
        board = k.LoadBoard(str(WORK))
        for item in list(board.GetTracks()):
            if item.m_Uuid.AsString() in dead:
                board.Remove(item)
                DETACHED.append(item)
        board.BuildConnectivity()
        k.ZONE_FILLER(board).Fill(board.Zones())
        k.SaveBoard(str(WORK), board)
    raise SystemExit('Dangling-end cleanup did not converge. Inspect the staged DRC report.')


def stage():
    SCRATCH.mkdir(exist_ok=True)
    (SCRATCH / 'baseline.sha256').write_text(hashlib.sha256(BASE.read_bytes()).hexdigest(), encoding='ascii')
    shutil.copytree(BASE.parent, WORK.parent, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns('~*', '*.kicad_prl'))
    edit = json.loads(RECORD.read_text(encoding='utf-8'))
    board = k.LoadBoard(str(WORK))
    schematic_delta(board, edit)
    parts = {p['ref']: p for p in design()['parts']}
    for footprint in board.GetFootprints():
        ref = footprint.GetReference()
        if ref not in edit.get('placements', []):
            continue
        x, y, angle = parts[ref]['pcb']
        footprint.SetPosition(vector((x, y)))
        if footprint.IsFlipped() != (parts[ref].get('pcb_side') == 'B'):
            footprint.Flip(footprint.GetPosition(), False)
        footprint.SetOrientationDegrees(angle)
        footprint.Reference().SetPosition(footprint.GetPosition())
    remove_ids = set(edit['remove'])
    rename = edit.get('rename', {})
    for item in list(board.GetTracks()):
        uid = item.m_Uuid.AsString()
        if uid in remove_ids:
            board.Remove(item)
            DETACHED.append(item)
        elif uid in rename:
            item.SetNet(board.FindNet(rename[uid]))
    for net, items in edit.get('manual', []):
        add(board, net, items)
    found = []
    by_pad = pads(board)
    for route in edit['route']:
        items = propose(board, route, by_pad)
        if items is not None:
            add(board, route[0], items)
            found.append([route[0], items])
    board.BuildConnectivity()
    k.ZONE_FILLER(board).Fill(board.Zones())
    k.SaveBoard(str(WORK), board)
    (SCRATCH / 'routes-generated.json').write_text(json.dumps(found, indent=2) + '\n', encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('stage', 'clean', 'import'))
    parser.add_argument('--record', help='route record inside hardware-a0.8/tools (default routes-a08.json)')
    args = parser.parse_args()
    if args.record:
        global RECORD
        RECORD = (maze.A08 / args.record).resolve()
        if RECORD.parent != (maze.A08 / 'tools').resolve() or not RECORD.is_file():
            raise SystemExit('The record must be a file in hardware-a0.8/tools.')
    if args.action == 'stage':
        stage()
        return
    if args.action == 'clean':
        cleanup()
        return
    if hashlib.sha256(BASE.read_bytes()).hexdigest() != (SCRATCH / 'baseline.sha256').read_text(encoding='ascii'):
        raise SystemExit('Saved board changed after staging.')
    board = k.LoadBoard(str(WORK))
    if any(t.GetLayer() == k.In1_Cu and not isinstance(t, k.PCB_VIA) for t in board.GetTracks()):
        raise SystemExit('In1 must be an unbroken ground reference.')
    drc(WORK, refill=False)
    drc(WORK, refill=True)
    if hashlib.sha256(BASE.read_bytes()).hexdigest() != (SCRATCH / 'baseline.sha256').read_text(encoding='ascii'):
        raise SystemExit('Saved board changed while checking the staged layout.')
    shutil.copyfile(BASE, SCRATCH / 'pre-route.kicad_pcb')
    shutil.copyfile(WORK, BASE)


if __name__ == '__main__':
    main()
