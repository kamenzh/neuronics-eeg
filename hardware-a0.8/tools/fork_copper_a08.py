#!/usr/bin/env python3
"""Apply the schematic delta to the exact saved A0.7 copy, once, in A0.8.

Run with KiCad Python after generating the schema and exporting its XML netlist.
The SHA guard makes this an initial migration only. Subsequent routing uses
the A0.8 DRC guard. No earlier PCB is opened for writing.
"""
import hashlib
import re
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

import pcbnew as k

from a08_common import A08, design

BOARD = A08 / 'kicad/neuronic_a08.kicad_pcb'
NETLIST = A08 / 'validation/neuronic_a08.net.xml'
BASELINE = 'c1a52891d954868db3de07a4ae4deaf2bd387a4e2c2626c8358b5c2d2a10303c'
REUSE = {'U12': 'U10'}
RENAMED = {
    'ADS_CS3_N': 'DRDY2_STACK_N',
    'HOST_ADS_CS3_N': 'HOST_ADS_DRDY2_N',
    'STACK_PG': 'MODULE_OK',
}


def vector(x, y):
    return k.VECTOR2I(k.FromMM(x), k.FromMM(y))


def key(point):
    return point.x, point.y


def prune(board, tracks, changed, surviving):
    """Prune dead ends from removed or reassigned pads, keeping usable trunks."""
    at = defaultdict(set)
    ends = {}
    dead = []
    for index, track in enumerate(tracks):
        net = track.GetNetname()
        if not net:
            dead.append(track)
            continue
        end_keys = {key(track.GetStart()), key(track.GetEnd())}
        ends[index] = end_keys
        for end in end_keys:
            at[net, end].add(index)
    for net, old_position, layers in changed:
        coordinate = key(old_position)
        pending = [coordinate]
        while pending:
            end = pending.pop()
            joints = at[net, end]
            if not joints or len(joints) > 1:
                continue
            index = next(iter(joints))
            track = tracks[index]
            if end == coordinate and track.GetLayer() not in layers:
                continue
            point = k.VECTOR2I(*end)
            if any(p.IsOnLayer(track.GetLayer()) and p.HitTest(point) for p in surviving[net]):
                continue
            if net == 'GND' and isinstance(track, k.PCB_VIA):
                continue
            dead.append(track)
            for other in ends[index]:
                at[net, other].remove(index)
                if other != end:
                    pending.append(other)
    for track in dead:
        board.Remove(track)
    return dead


def main():
    if hashlib.sha256(BOARD.read_bytes()).hexdigest() != BASELINE:
        raise SystemExit('Initial migration requires the exact A0.7 copy in hardware-a0.8/kicad.')
    board = k.LoadBoard(str(BOARD))
    spec = design()
    schematic = ET.parse(NETLIST)
    comps = {c.attrib['ref']: c for c in schematic.findall('components/comp')}
    pin_nets = {(n.attrib['ref'], n.attrib['pin']): net.attrib['name']
                for net in schematic.findall('nets/net') for n in net.findall('node')}
    pcb_nets = {n.GetNetname(): n for n in board.GetNetsByNetcode().values()}
    wanted_nets = set(pin_nets.values())
    for name in sorted(wanted_nets - pcb_nets.keys()):
        net = k.NETINFO_ITEM(board, name)
        board.Add(net)
        pcb_nets[name] = net
    tracked = []
    for track in board.GetTracks():
        name = RENAMED.get(track.GetNetname(), track.GetNetname())
        track.SetNet(pcb_nets[name] if name in wanted_nets else pcb_nets[''])
        tracked.append(track)

    definitions = {p['ref']: p for p in spec['parts']}
    project_id = re.search(r'\(uuid "?([0-9a-f-]{36})"?\)',
                           BOARD.with_suffix('.kicad_sch').read_text(encoding='utf-8'))[1]
    changed = []
    placed = {}
    surviving = defaultdict(list)
    removed = []

    def update(footprint, ref):
        desc, comp = definitions[ref], comps[ref]
        x, y, angle = desc['pcb']
        footprint.SetPosition(vector(x, y))
        if footprint.IsFlipped() != (desc.get('pcb_side') == 'B'):
            footprint.Flip(footprint.GetPosition(), False)
        footprint.SetOrientationDegrees(angle)
        footprint.SetReference(ref)
        footprint.SetValue(comp.findtext('value'))
        footprint.SetPath(k.KIID_PATH('/' + project_id + comp.find('sheetpath').attrib['tstamps']
                                      + comp.findtext('tstamps')))
        for f in comp.findall('fields/field'):
            if f.attrib['name'] in ('Candidate_MPN', 'Variant'):
                footprint.SetField(f.attrib['name'], f.text or '')
                footprint.GetField(f.attrib['name']).SetVisible(False)
        for pad in footprint.Pads():
            net = pin_nets.get((ref, pad.GetNumber()), '')
            pad.SetNet(pcb_nets[net])
            if net:
                surviving[net].append(pad)
        placed[ref] = footprint

    for footprint in list(board.GetFootprints()):
        old_ref = footprint.GetReference()
        if footprint.GetAttributes() & k.FP_BOARD_ONLY:
            continue
        ref = REUSE.get(old_ref, old_ref)
        old_pads = [(p.GetNumber(), p.GetNetname(), p.GetPosition(), set(p.GetLayerSet().Seq()))
                    for p in footprint.Pads()]
        exists = ref in definitions and old_ref != 'U10'
        if exists:
            update(footprint, ref)
        else:
            board.Remove(footprint)
            removed.append(footprint)
        new_pads = {p.GetNumber(): p for p in footprint.Pads()} if exists else {}
        for pin, old_net, old_xy, layers in old_pads:
            name = RENAMED.get(old_net, old_net)
            current = new_pads.get(pin)
            if name in wanted_nets and (current is None or current.GetNetname() != name
                                        or current.GetPosition() != old_xy):
                changed.append((name, old_xy, layers))

    for ref in sorted(definitions.keys() - placed.keys()):
        lib, name = comps[ref].findtext('footprint').split(':')
        footprint = k.FootprintLoad(str(BOARD.parent / 'Neuronic.pretty'), name)
        footprint.SetFPID(k.LIB_ID(lib, name))
        board.Add(footprint)
        update(footprint, ref)
        footprint.Reference().SetLayer(k.B_Fab if footprint.IsFlipped() else k.F_Fab)
        footprint.Value().SetVisible(False)

    silk = {'NEURONIC A0.7 / BENCH ONLY': 'NEURONIC A0.8 / BENCH ONLY',
            'SLOT [ ]1 [ ]2 [ ]3': 'SLOT [ ]1 [ ]2', 'SPG': 'MOD'}
    for graphic in list(board.GetDrawings()):
        if not isinstance(graphic, k.PCB_TEXT):
            continue
        label = graphic.GetText()
        if label in {'3', 'R82', 'R83+R84', 'J20', 'SKIP 2', 'SKIP 3'}:
            board.Remove(graphic)
            removed.append(graphic)
        elif label in silk:
            graphic.SetText(silk[label])

    for ref in ('R107', 'R112', 'R114', 'R142'):
        footprint = placed[ref]
        footprint.Reference().SetPosition(footprint.GetPosition())
        footprint.Reference().SetLayer(k.B_Fab if footprint.IsFlipped() else k.F_Fab)
    title = board.GetTitleBlock()
    title.SetTitle('Neuronic A0.8, six-channel base and expansion')
    title.SetRevision('A0.8')
    title.SetDate('2026-12-13')
    title.SetComment(1, 'Routed candidate based on the saved A0.7 board.')
    board.SetTitleBlock(title)

    discarded = prune(board, tracked, changed, surviving)
    board.BuildConnectivity()
    k.ZONE_FILLER(board).Fill(board.Zones())
    candidate = BOARD.with_suffix('.candidate')
    k.SaveBoard(str(candidate), board)
    candidate.replace(BOARD)
    print(f'Applied the A0.8 schematic delta. Removed {len(removed)} footprints or labels '
          f'and {len(discarded)} obsolete copper objects.')


if __name__ == '__main__':
    main()
