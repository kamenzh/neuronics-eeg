"""Re-read an extracted Neuronic A0.6 CAM package with Gerbonara (independent of KiCad).

usage: python verify_cam.py <extracted bare-board directory>
Checks the 9 X2 plots, layer order L1-L4, the closed 90 x 142 mm outline, every drill
class against the design, the 14 jack signal holes and 28 retention slots, the four
mounting holes, J11/J12/J17/SW1 hole positions against their F.Cu pads, ADC mask
openings, bleed-resistor nets, the J11 key pad and the absence of tracks on In1.Cu.
"""
import sys
from collections import Counter
from pathlib import Path

from gerbonara import ExcellonFile, GerberFile
from gerbonara.graphic_objects import Flash, Line

directory = Path(sys.argv[1])
layers = {p.stem.split('-', 1)[1]: GerberFile.open(p) for p in directory.glob('*.gbr')}
expected = {'F_Cu': 'Copper,L1,Top', 'In1_Cu': 'Copper,L2,Inr', 'In2_Cu': 'Copper,L3,Inr',
            'B_Cu': 'Copper,L4,Bot', 'F_Mask': 'Soldermask,Top', 'B_Mask': 'Soldermask,Bot',
            'F_Silkscreen': 'Legend,Top', 'B_Silkscreen': 'Legend,Bot', 'Edge_Cuts': 'Profile,NP'}
assert set(layers) == set(expected), sorted(layers)
for name, plot in layers.items():
    assert ','.join(plot.file_attrs['.FileFunction']) == expected[name], (name, plot.file_attrs['.FileFunction'])
    assert plot.file_attrs['.ProjectId'][-1] == 'A0.6', plot.file_attrs['.ProjectId']
    assert plot.file_attrs['.SameCoordinates'] == ('Original',)
    if name.endswith('_Cu'):
        assert any(obj.polarity_dark for obj in plot.objects)


def at(x, y):
    return (round(x, 3), round(y, 3))


edges = layers['Edge_Cuts'].objects
assert len(edges) == 4 and all(isinstance(e, Line) for e in edges)
corners = {(50, -51), (140, -51), (50, -193), (140, -193)}
assert Counter(at(*p) for e in edges for p in [(e.x1, e.y1), (e.x2, e.y2)]) == {p: 2 for p in corners}


def drills(plating):
    path = next(directory.glob(f'*-{plating}.drl'))
    assert f',{plating}' in path.read_text(), path
    return ExcellonFile.open(path).objects


plated = drills('PTH')
circles = [o for o in plated if isinstance(o, Flash)]
slots = [o for o in plated if isinstance(o, Line)]
assert len(circles) + len(slots) == len(plated)
by_size = Counter(round(o.aperture.diameter, 3) for o in circles)
vias = by_size.pop(0.3, 0)
assert by_size == {1.0: 2, 0.95: 3, 1.1: 16, 2.1: 14}, by_size
order = ['BIAS'] + [f'CH{i}' for i in range(6, 0, -1)] + ['REF'] + [f'CH{i}' for i in (12, 11, 10, 9, 8, 7)]
signals = {at(o.x, o.y) for o in circles if round(o.aperture.diameter, 3) == 2.1}
assert signals == {at(67.026, -(57 + 10 * i)) for i in range(len(order))}, sorted(signals)
assert len(slots) == 28
assert {at((s.x1 + s.x2) / 2, s.y1) for s in slots} == {at(x - 10.16, y + dy) for x, y in signals for dy in (-2.54, 2.54)}
for s in slots:
    assert s.y1 == s.y2 and round(s.aperture.diameter, 3) == 2.1 and round(abs(s.x1 - s.x2) + 2.1, 3) == 4.2
mounts = drills('NPTH')
assert len(mounts) == 4 and all(isinstance(p, Flash) and round(p.aperture.diameter, 3) == 2.7 for p in mounts)
assert {at(p.x, p.y) for p in mounts} == {(87, -56.5), (136, -55), (136, -189), (90, -189)}

pads = {}
for o in layers['F_Cu'].objects:
    if isinstance(o, Flash) and '.P' in o.attrs:
        pads[o.attrs['.P'][:2]] = o
for ref, size in [('J11', 1.1), ('SW1', 1.1), ('J12', 1.0), ('J17', 0.95)]:
    want = {at(p.x, p.y) for (r, n), p in pads.items() if r == ref}
    got = {at(o.x, o.y) for o in circles if round(o.aperture.diameter, 3) == size} & want
    assert want and got == want, (ref, sorted(want - got))
mask = {at(p.x, p.y): p for p in layers['F_Mask'].objects if isinstance(p, Flash) and p.polarity_dark}
for ref in ('U1', 'U6'):
    for pin in range(1, 65):
        p = pads[(ref, str(pin))]
        assert mask[at(p.x, p.y)].bounding_box() == p.bounding_box(), (ref, pin)
for ref, rail in [('R50', 'AVDD_5V'), ('R51', 'DVDD_3V3'), ('R52', 'AVDD_5V'), ('R53', 'AVDD_5V')]:
    assert pads[(ref, '1')].attrs['.N'] == (rail,) and pads[(ref, '2')].attrs['.N'] == ('GND',), ref
assert pads[('J11', '2')].attrs['.N'][0].startswith('unconnected-')
in1_tracks = [o for o in layers['In1_Cu'].objects if isinstance(o, Line) and o.polarity_dark and '.N' in o.attrs]
assert not in1_tracks, f'{len(in1_tracks)} tracks on In1'
counts = {n: sum(isinstance(o, Line) and o.polarity_dark for o in layers[n].objects) for n in ('F_Cu', 'In2_Cu', 'B_Cu')}
print(f'Verified 9 X2 plots (L1-L4, project A0.6), closed 90 x 142 mm outline, {len(circles)} plated round holes '
      f'({vias} vias), 28 plated slots, 4 nonplated holes, 14 jack positions, J11/SW1/J12/J17 holes on their pads, '
      f'128 ADC mask openings, R50-R53 nets, J11 key pad, no In1 tracks; track segments {counts}.')
