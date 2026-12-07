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
  python handroute_a06.py field REF NAME VALUE [NAME VALUE ...]  set footprint fields in one
                                    write, e.g. Value and Candidate_MPN
                                    (no copper change; keep the schematic field equal)
  python handroute_a06.py tidy-overlaps  delete track pieces that lie wholly inside another
                                    track of the same net and layer, and zero-length pieces
                                    (no electrical change; board review K, finding K-06)
  python handroute_a06.py silk-labels  add the test-point and power-jumper legend texts
                                    (SILK_LABELS below; finding K-07)
  python handroute_a06.py silk-refs [--redo]  put each F.Fab-only reference on F.SilkS where it
                                    fits cleanly and reads as its own part (finding K-08, R3-01);
                                    the rest stay on the drawing. --redo first removes the
                                    references an earlier silk-refs placed, then places again

A route may also rotate a footprint in place: ('ROT', REF, degrees). The reference and
value texts keep their board position and angle, and the tracks on the swapped pads are
declared in the same route, so the rotation and its re-route pass DRC together.

Sources of the geometry:
  biasinv_u1    A0.5 U1 pin 61 -> R20 route, copied verbatim (same coordinates in A0.6).
  avdd_u6_pins  Freerouting's A0.6 U1 route from AVDD pins 1-4 under the package to
                pin 59, shifted +70 mm in y to U6 (the clusters are identical, C1).
  biasinv_u6    A0.5's pin-61 escape shifted +70 mm, a via, then In2.Cu up the via-free
                column x = 89.8 mm to a via beside R58 pad 1 (architecture C3, review b
                F-05). A B.Cu GND pour under the In2 run is added by the zone step.
"""
import hashlib
import math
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


def rotate(ref, degrees):
    """Rotate one footprint about its own origin (pads move; texts keep their place)."""
    return [('ROT', ref, degrees)]


def jack_direct(net, y, rip):
    """Replace a router detour between a jack pad (x 67.026) and its first 100 kOhm
    resistor pad (x 70.0875) with the straight F.Cu link every other channel uses."""
    items = []
    for kind, *rest in rip:
        items += remove_via(net, rest[0]) if kind == 'V' else remove(net, kind, rest[0], rest[1])
    return items + seg(net, 'F.Cu', 0.2, (67.026, y), (70.0875, y))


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
    # Board review K-01: six electrode links left by the router as detours, each through a
    # via (CONTACT_9 a 15 mm loop). The jack pad and the resistor pad are 3.06 mm apart on one
    # row with nothing between them, so each becomes the straight F.Cu link of the other channels.
    'jack_inputs_direct': (
        jack_direct('CONTACT_3', 97.0, [
            ('F.Cu', (68.8217, 95.7342), (70.0875, 97.0)), ('F.Cu', (68.7345, 95.7342), (68.8217, 95.7342)),
            ('V', (68.7345, 95.7342)),
            ('B.Cu', (67.4687, 97.0), (68.7345, 95.7342)), ('B.Cu', (67.026, 97.0), (67.4687, 97.0))]) +
        jack_direct('CONTACT_8', 177.0, [
            ('F.Cu', (68.8155, 175.728), (70.0875, 177.0)), ('F.Cu', (68.7345, 175.728), (68.8155, 175.728)),
            ('V', (68.7345, 175.728)),
            ('B.Cu', (68.298, 175.728), (68.7345, 175.728)), ('B.Cu', (67.026, 177.0), (68.298, 175.728))]) +
        jack_direct('CONTACT_9', 167.0, [
            ('F.Cu', (71.5828, 168.4953), (75.4542, 168.4953)), ('F.Cu', (70.0875, 167.0), (71.5828, 168.4953)),
            ('V', (75.4542, 168.4953)),
            ('B.Cu', (73.9589, 167.0), (67.026, 167.0)), ('B.Cu', (75.4542, 168.4953), (73.9589, 167.0))]) +
        jack_direct('CONTACT_11', 147.0, [
            ('F.Cu', (68.7345, 148.2658), (68.8217, 148.2658)), ('F.Cu', (68.8217, 148.2658), (70.0875, 147.0)),
            ('V', (68.7345, 148.2658)),
            ('B.Cu', (67.026, 147.0), (68.2918, 148.2658)), ('B.Cu', (68.2918, 148.2658), (68.7345, 148.2658))]) +
        jack_direct('CONTACT_12', 137.0, [
            ('F.Cu', (69.0741, 134.9684), (70.0875, 135.9818)), ('F.Cu', (70.0875, 135.9818), (70.0875, 137.0)),
            ('V', (69.0741, 134.9684)),
            ('B.Cu', (69.0576, 134.9684), (69.0741, 134.9684)), ('B.Cu', (67.026, 137.0), (69.0576, 134.9684))]) +
        jack_direct('CONTACT_REF', 127.0, [
            ('F.Cu', (71.4016, 125.6859), (70.0875, 127.0)), ('F.Cu', (72.7466, 125.6859), (71.4016, 125.6859)),
            ('V', (72.7466, 125.6859)),
            ('B.Cu', (71.4325, 127.0), (72.7466, 125.6859)), ('B.Cu', (67.026, 127.0), (71.4325, 127.0))])),
    # Board review K-02: R21 and R22 were placed mirrored, so the bias chain looped round
    # both bodies (jack -> far pad of R22, near pad -> over the top -> far pad of R21). Turned
    # 180 degrees, the chain runs straight; BIASOUT joins its old 45-degree run, which already
    # passes through (75.9125, 61.8625).
    'bias_resistors_flip': (
        rotate('R21', 180) + rotate('R22', 180) +
        remove('CONTACT_BIAS', 'F.Cu', (68.0641, 58.0381), (67.026, 57.0)) +
        remove('CONTACT_BIAS', 'F.Cu', (70.8744, 58.0381), (68.0641, 58.0381)) +
        remove('CONTACT_BIAS', 'F.Cu', (71.9125, 57.0), (70.8744, 58.0381)) +
        remove('BIAS_LIMIT_MID', 'F.Cu', (70.0875, 57.0), (71.1229, 55.9646)) +
        remove('BIAS_LIMIT_MID', 'F.Cu', (74.8771, 55.9646), (75.9125, 57.0)) +
        remove('BIAS_LIMIT_MID', 'F.Cu', (71.1229, 55.9646), (74.8771, 55.9646)) +
        remove('BIASOUT', 'F.Cu', (74.0875, 60.0375), (74.0875, 57.0)) +
        remove('BIASOUT', 'F.Cu', (92.05, 78.0), (74.0875, 60.0375)) +
        seg('CONTACT_BIAS', 'F.Cu', 0.2, (67.026, 57.0), (70.0875, 57.0)) +
        seg('BIAS_LIMIT_MID', 'F.Cu', 0.2, (71.9125, 57.0), (74.0875, 57.0)) +
        seg('BIASOUT', 'F.Cu', 0.2, (75.9125, 57.0), (75.9125, 61.8625), (92.05, 78.0))),
    # Board review K-03: F1 was placed mirrored the same way; the battery feed crossed
    # under the fuse body to the far pad. Turned 180 degrees, J12 pin 1 reaches F1 pad 1
    # directly and F1 pad 2 faces D10's anode.
    'fuse_flip': (
        rotate('F1', 180) +
        remove('VBAT_RAW', 'F.Cu', (123.8625, 65.0), (118.8625, 60.0)) +
        remove('VBAT_RAW', 'F.Cu', (126.0, 65.0), (123.8625, 65.0)) +
        remove('VBAT_FUSED', 'F.Cu', (121.0925, 57.955), (123.1375, 60.0)) +
        remove('VBAT_FUSED', 'F.Cu', (114.0, 60.0), (116.045, 57.955)) +
        remove('VBAT_FUSED', 'F.Cu', (116.045, 57.955), (121.0925, 57.955)) +
        seg('VBAT_RAW', 'F.Cu', 0.25, (126.0, 65.0), (123.1375, 62.1375), (123.1375, 60.0)) +
        seg('VBAT_FUSED', 'F.Cu', 0.25, (114.0, 60.0), (118.8625, 60.0))),
}

# Board review K-07: legend for probing and power-up. The test points carried only TP1-TP6
# and SW1 (a jumper) only its reference. Each text sits left of its part, over tented copper.
SILK_LABELS = [
    ('GND', (134.4, 122.0)), ('ADS_CLK', (134.4, 126.0)), ('DRDY1', (134.4, 130.0)),
    ('DRDY2', (134.4, 134.0)), ('AVDD 5V', (134.4, 138.0)), ('DVDD 3V3', (134.4, 142.0)),
    ('PWR JUMPER', (102.3, 61.3)),
]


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


# Board review K-05: R141 was placed mirrored (BUF_ADS_CS2_N on the pad facing the ADC, the
# ADC-side net on the pad facing U7), so the buffer net looped over the part and the
# ADS_CS2_N via sat in the R141.2 pad (R2-02 exception). Turned 180 degrees, the buffer net
# runs 3.4 mm straight to U7.13 and ADS_CS2_N is re-routed from the left pad to U6 with four
# vias instead of six, none in a pad. The removals are the old copper of both nets from R141
# to the existing ADS_CS2_N stub at U6; the new copper is maze_a06.py's k_r141_buf (0.05 mm
# grid, the only F.Cu channel between C48 and U7) and k_r141_ads in handroutes-a06.json.
R141_RIP = [
    ('BUF_ADS_CS2_N', 'F.Cu', (114.0923, 117.2952), (115.4141, 117.2952)),
    ('BUF_ADS_CS2_N', 'F.Cu', (116.4435, 120.3), (117.1375, 120.3)),
    ('BUF_ADS_CS2_N', 'F.Cu', (113.0875, 118.3), (114.0923, 117.2952)),
    ('BUF_ADS_CS2_N', 'F.Cu', (115.4141, 117.2952), (116.0628, 117.9439)),
    ('BUF_ADS_CS2_N', 'F.Cu', (116.0628, 119.9193), (116.4435, 120.3)),
    ('BUF_ADS_CS2_N', 'F.Cu', (116.0628, 117.9439), (116.0628, 119.9193)),
    ('ADS_CS2_N', 'F.Cu', (114.9125, 118.3), (115.2625, 118.65)), ('ADS_CS2_N', (115.2625, 118.65)),
    ('ADS_CS2_N', 'B.Cu', (115.2625, 118.65), (115.2625, 130.05)), ('ADS_CS2_N', (115.2625, 130.05)),
    ('ADS_CS2_N', 'F.Cu', (115.2625, 130.05), (115.2625, 132.8)), ('ADS_CS2_N', (115.2625, 132.8)),
    ('ADS_CS2_N', 'B.Cu', (115.2625, 132.8), (115.2625, 136.95)), ('ADS_CS2_N', (115.2625, 136.95)),
    ('ADS_CS2_N', 'F.Cu', (115.2625, 136.95), (112.6625, 139.55)), ('ADS_CS2_N', (112.6625, 139.55)),
    ('ADS_CS2_N', 'B.Cu', (112.6625, 139.55), (112.6625, 154.9)),
    ('ADS_CS2_N', 'B.Cu', (112.6625, 154.9), (107.7125, 159.85)),
    ('ADS_CS2_N', 'B.Cu', (107.7125, 159.85), (107.7125, 162.1)),
    ('ADS_CS2_N', 'B.Cu', (107.7125, 162.1), (107.4125, 162.4)), ('ADS_CS2_N', (107.4125, 162.4)),
    ('ADS_CS2_N', 'F.Cu', (107.4125, 162.4), (107.6625, 162.65)),
]


def r141_flip():
    js = json_routes()
    items = rotate('R141', 180)
    for r in R141_RIP:
        items += remove_via(*r) if len(r) == 2 else remove(*r)
    return items + js['k_r141_buf'] + js['k_r141_ads']


ROUTES['r141_flip'] = r141_flip()

# Re-review R3-03: the SPI_SCLK via moved out of R41 pad 2 (K-04) kept only 0.069 mm from its
# drill edge to that pad's mask opening (pad_to_mask_clearance is 0). Widening the R41-R42 gap
# would push R42 into the ADS_CS1_N and BUF_SPI_MOSI runs above it, so the via moves up within
# the gap to 0.205 mm from R42.2 (other net): its drill edge is then 0.145 mm from the R41.2
# opening, as at R141 (0.150 mm).
ROUTES['r41_via_up'] = (
    remove('SPI_SCLK', 'F.Cu', (114.9559, 87.2811), (114.9559, 86.3811)) +
    remove('SPI_SCLK', 'B.Cu', (114.9559, 87.9811), (114.9559, 86.3811)) +
    remove_via('SPI_SCLK', (114.9559, 86.3811)) +
    via('SPI_SCLK', (114.9559, 86.305)) +
    seg('SPI_SCLK', 'F.Cu', 0.2, (114.9559, 87.2811), (114.9559, 86.305)) +
    seg('SPI_SCLK', 'B.Cu', 0.2, (114.9559, 87.9811), (114.9559, 86.305)))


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
        if item[0] == 'ROT':
            fp = b.FindFootprintByReference(item[1])
            if fp is None:
                raise SystemExit(f'No footprint {item[1]}')
            texts = [(t, t.GetPosition(), t.GetTextAngle()) for t in (fp.Reference(), fp.Value())]
            fp.Rotate(fp.GetPosition(), k.EDA_ANGLE(float(item[2]), k.DEGREES_T))
            for t, at, angle in texts:
                t.SetPosition(at); t.SetTextAngle(angle)
            continue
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


def contained_pieces(b):
    """Tracks lying wholly inside another track of the same net, layer and width or wider
    (collinear, both ends on it), plus zero-length tracks. Removing them changes no copper
    outline and no connection: every end they had lies inside the covering track."""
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
                if abs(cross) > 1000 * L2 ** 0.5:  # farther than 1 um from the line
                    return False
                s = ((v.x - p.x) * dx + (v.y - p.y) * dy) / L2
                return -1e-6 <= s <= 1 + 1e-6
            if on(a) and on(e):
                out.append(t)
                break
    return out


# Board review K-08: 154 of 193 footprints carried their reference only on F.Fab (the A0.5
# style), so the bare board showed no designator for any resistor, capacitor or clamp.
# silk-refs adds a '${REFERENCE}' text on F.SilkS to each such footprint where one fits
# cleanly, and leaves the rest to the assembly drawing. A label must keep 0.2 mm from every
# pad (0.25 mm in the search), 0.05 mm from every via ring, stay outside every other part's
# courtyard and off its own body outline (so it stays readable after assembly), keep 0.15 mm
# from other silkscreen and 0.6 mm inside the board edge. Size 0.8 x 1.0 mm, stroke 0.15 mm
# (JLCPCB's recorded minimum height, check_jlc_a06.py).
# Re-review R3-01: clearance alone let a label land midway between two parts in a column
# (C1 at 2.02 mm from C1 and 1.98 mm from C2). A label must now also read as its own part:
# the distance from its centre to its own pads' bounding box may be at most
# SILK_REF_ASSOC times the distance to any other footprint's pads, and the candidate with
# the clearest association is chosen.
SILK_REF_SIZE, SILK_REF_STROKE, SILK_REF_ASSOC = (0.8, 1.0), 0.15, 0.6


def pad_box(fp):
    bbs = [p.GetBoundingBox() for p in fp.Pads()]
    if not bbs:
        return None
    return (min(k.ToMM(q.GetLeft()) for q in bbs), min(k.ToMM(q.GetTop()) for q in bbs),
            max(k.ToMM(q.GetRight()) for q in bbs), max(k.ToMM(q.GetBottom()) for q in bbs))


def box_dist(c, r):
    return math.hypot(max(r[0] - c[0], 0.0, c[0] - r[2]), max(r[1] - c[1], 0.0, c[1] - r[3]))


def placed_silk_refs(b):
    """The '${REFERENCE}' F.SilkS texts that silk-refs added (footprint reference on F.Fab)."""
    return [(fp, g) for fp in b.GetFootprints() if fp.Reference().GetLayer() == k.F_Fab
            for g in fp.GraphicalItems()
            if isinstance(g, k.PCB_TEXT) and g.GetLayer() == k.F_SilkS and g.GetText() == '${REFERENCE}']


def silk_assoc(b):
    """(ratio, ref, own mm, nearest other ref, other mm) for every placed reference."""
    boxes = {fp.GetReference(): pad_box(fp) for fp in b.GetFootprints() if pad_box(fp)}
    rows = []
    for fp, g in placed_silk_refs(b):
        c = (k.ToMM(g.GetPosition().x), k.ToMM(g.GetPosition().y))
        own = box_dist(c, boxes[fp.GetReference()])
        other, oref = min((box_dist(c, bx), r) for r, bx in boxes.items() if r != fp.GetReference())
        rows.append((own / max(other, 1e-3), fp.GetReference(), own, oref, other))
    return sorted(rows, reverse=True)


def silk_refs(b, redo=False):
    def box(bb, grow=0.0):
        return (k.ToMM(bb.GetLeft()) - grow, k.ToMM(bb.GetTop()) - grow,
                k.ToMM(bb.GetRight()) + grow, k.ToMM(bb.GetBottom()) + grow)

    def hit(r, rects):
        return any(r[0] < q[2] and q[0] < r[2] and r[1] < q[3] and q[1] < r[3] for q in rects)

    if redo:
        old = placed_silk_refs(b)
        for fp, g in old:
            fp.Remove(g); GRAVE.append(g)
        print(f'silk-refs --redo: removed {len(old)} earlier references')
    boxes = {fp.GetReference(): pad_box(fp) for fp in b.GetFootprints() if pad_box(fp)}
    edge = box(b.GetBoardEdgesBoundingBox(), -0.6)
    pads, silk, yards, todo = [], [], {}, []
    for fp in b.GetFootprints():
        fp.BuildCourtyardCaches()
        cy = fp.GetCourtyard(k.F_CrtYd)
        if cy.OutlineCount():
            yards[fp.GetReference()] = box(cy.BBox())
        for p in fp.Pads():
            pads.append(box(p.GetBoundingBox(), 0.2))
        for g in fp.GraphicalItems():
            if g.GetLayer() == k.F_SilkS:
                silk.append(box(g.GetBoundingBox(), 0.15))
        for t in (fp.Reference(), fp.Value()):
            if t.GetLayer() == k.F_SilkS and t.IsVisible():
                silk.append(box(t.GetBoundingBox(), 0.15))
        if fp.Reference().GetLayer() == k.F_Fab and fp.GetReference()[0] != 'H' and not any(
                g.GetLayer() == k.F_SilkS and isinstance(g, k.PCB_TEXT) for g in fp.GraphicalItems()):
            todo.append(fp)
    for d in b.GetDrawings():
        if d.GetLayer() == k.F_SilkS:
            silk.append(box(d.GetBoundingBox(), 0.15))
    for v in b.GetTracks():  # legibility: no label printed across a tented via
        if isinstance(v, k.PCB_VIA):
            pads.append(box(v.GetBoundingBox(), 0.05))
    placed, skipped = [], []
    for fp in sorted(todo, key=lambda f: (f.GetPosition().x, f.GetPosition().y)):
        # The label may use its own courtyard margin but never the body (F.Fab outline), so
        # it stays readable once the part is fitted; other parts' courtyards stay excluded.
        fab = [box(g.GetBoundingBox()) for g in fp.GraphicalItems()
               if g.GetLayer() == k.F_Fab and isinstance(g, k.PCB_SHAPE)]
        marks = [box(g.GetBoundingBox()) for g in fp.GraphicalItems()
                 if g.GetLayer() == k.F_SilkS and isinstance(g, k.PCB_SHAPE)]
        part = [boxes[fp.GetReference()]] + fab + marks
        x0, y0 = min(q[0] for q in part), min(q[1] for q in part)
        x1, y1 = max(q[2] for q in part), max(q[3] for q in part)
        cx, cyy = (x0 + x1) / 2, (y0 + y1) / 2
        body = [(q[0] - 0.1, q[1] - 0.1, q[2] + 0.1, q[3] + 0.1) for q in fab]
        others = [q for r_, q in yards.items() if r_ != fp.GetReference()]
        t = k.PCB_TEXT(fp)
        t.SetText(fp.GetReference()); t.SetLayer(k.F_SilkS)
        t.SetTextSize(k.VECTOR2I(mm(SILK_REF_SIZE[0]), mm(SILK_REF_SIZE[1]))); t.SetTextThickness(mm(SILK_REF_STROKE))
        t.SetHorizJustify(k.GR_TEXT_H_ALIGN_CENTER); t.SetVertJustify(k.GR_TEXT_V_ALIGN_CENTER)
        t.SetKeepUpright(True)
        ref = fp.GetReference()
        cands = []
        for angle in (0.0, 90.0):
            t.SetTextAngle(k.EDA_ANGLE(angle, k.DEGREES_T)); t.SetPosition(pt((cx, cyy)))
            w, h = (lambda r: (r[2] - r[0], r[3] - r[1]))(box(t.GetBoundingBox()))
            g = 0.25  # 0.2 mm pad clearance plus a margin, so float rounding cannot touch a pad
            sides = [(cx, y0 - g - h / 2, 'x'), (cx, y1 + g + h / 2, 'x'),
                     (x1 + g + w / 2, cyy, 'y'), (x0 - g - w / 2, cyy, 'y')]
            for shift in (0.0, 0.5, -0.5, 1.0, -1.0):
                for sx, sy, axis in sides:
                    at = (sx + shift, sy) if axis == 'x' else (sx, sy + shift)
                    r = (at[0] - w / 2, at[1] - h / 2, at[0] + w / 2, at[1] + h / 2)
                    if r[0] < edge[0] or r[1] < edge[1] or r[2] > edge[2] or r[3] > edge[3]:
                        continue
                    if hit(r, pads) or hit(r, silk) or hit(r, others) or hit(r, body):
                        continue
                    own = box_dist(at, boxes[ref])
                    other = min(box_dist(at, bx) for q, bx in boxes.items() if q != ref)
                    ratio = own / max(other, 1e-3)
                    if ratio > SILK_REF_ASSOC:
                        continue
                    cands.append((ratio + 0.05 * abs(shift) + (0.02 if angle else 0.0), at, angle, r))
        if not cands:
            skipped.append(ref)
            continue
        _, at, angle, r = min(cands, key=lambda c: c[0])
        t.SetText('${REFERENCE}'); t.SetTextAngle(k.EDA_ANGLE(angle, k.DEGREES_T)); t.SetPosition(pt(at))
        fp.Add(t)
        silk.append((r[0] - 0.15, r[1] - 0.15, r[2] + 0.15, r[3] + 0.15))
        placed.append(fp.GetReference())
    print(f'silk-refs: {len(placed)} placed, {len(skipped)} left to the assembly drawing')
    print('  placed:', ' '.join(placed))
    print('  skipped:', ' '.join(skipped))
    return placed, skipped


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ('add', 'lock', 'unlock', 'list', 'guard-zone', 'dnp', 'silk-min',
                                                'field', 'tidy-overlaps', 'silk-labels', 'silk-refs'):
        raise SystemExit(__doc__)
    if sys.argv[1] == 'silk-refs':
        redo = sys.argv[2:] == ['--redo']
        if sys.argv[2:] not in ([], ['--redo']):
            raise SystemExit('silk-refs takes only --redo')

        def edit(b):
            silk_refs(b, redo)
            worst = silk_assoc(b)[:1]
            if worst and worst[0][0] > SILK_REF_ASSOC + 1e-9:
                raise SystemExit(f'Refusing: reference {worst[0][1]} reads as {worst[0][3]} ({worst[0]})')
            print(f'silk-refs: worst association ratio {worst[0][0]:.2f} ({worst[0][1]})' if worst else '')
        guarded_write(edit, 'silk-refs' + (' --redo' if redo else ''))
        return
    if sys.argv[1] == 'tidy-overlaps':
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
        return
    if sys.argv[1] == 'silk-labels':
        def edit(b):
            for d in b.GetDrawings():
                if isinstance(d, k.PCB_TEXT) and d.GetText() in {t for t, _ in SILK_LABELS} \
                        and d.GetLayer() == k.F_SilkS:
                    raise SystemExit(f'Label {d.GetText()} is already on the board')
            for text, (x, y) in SILK_LABELS:
                t = k.PCB_TEXT(b)
                t.SetText(text); t.SetLayer(k.F_SilkS); t.SetPosition(pt((x, y)))
                t.SetTextSize(k.VECTOR2I(mm(0.9), mm(1.0))); t.SetTextThickness(mm(0.15))  # JLC 1.0 mm
                t.SetHorizJustify(k.GR_TEXT_H_ALIGN_RIGHT); t.SetVertJustify(k.GR_TEXT_V_ALIGN_CENTER)
                b.Add(t)
            print('added', len(SILK_LABELS), 'silkscreen labels')
        guarded_write(edit, 'silk-labels')
        return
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
        if len(sys.argv) < 5 or len(sys.argv) % 2 == 0:
            raise SystemExit('field needs REF NAME VALUE [NAME VALUE ...]')
        ref, pairs = sys.argv[2], list(zip(sys.argv[3::2], sys.argv[4::2]))

        def edit(b):  # all pairs in one write, so schematic parity is judged on the result
            fp = b.FindFootprintByReference(ref)
            for name, value in pairs:
                if fp is None or not fp.HasField(name):
                    raise SystemExit(f'No field {name} on {ref}')
                print(ref, name, fp.GetFieldText(name), '->', value)
                fp.SetField(name, value)
        guarded_write(edit, f'field {ref} ' + ' '.join(n for n, _ in pairs))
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
