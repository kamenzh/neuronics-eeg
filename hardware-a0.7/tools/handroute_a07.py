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
# Unblock U1.12 (EEG3): move EEG2's via south-east to (93.06, 102.45) (C90 rot=90 right edge is 92.525,
# U1 left pad edge is 93.598), freeing (92.9227, 101.266) for EEG3.
ROUTES['eeg2_via_south'] = (
    remove('EEG2', 'F.Cu', (92.9227, 101.266), (92.9227, 102.189)) +
    remove('EEG2', 'F.Cu', (92.9227, 102.189), (93.4836, 102.75)) +
    remove_via('EEG2', (92.9227, 101.266)) +
    remove('EEG2', 'In2.Cu', (92.9227, 103.362), (92.9227, 101.266)) +
    seg('EEG2', 'F.Cu', 0.2, (93.4836, 102.75), (93.36, 102.75), (93.06, 102.45)) +
    via('EEG2', (93.06, 102.45)) +
    seg('EEG2', 'In2.Cu', 0.2, (93.06, 102.45), (93.06, 103.2247), (92.9227, 103.362)))
ROUTES['eeg3_escape'] = (
    seg('EEG3', 'F.Cu', 0.15, (94.3375, 101.75), (93.4067, 101.75), (92.9227, 101.266)) +
    via('EEG3', (92.9227, 101.266)))
# Unblock U5.4 (HOST_ADS_PWDN_N): nudge HOST_3V3 corner 0.54 mm south and move HOST_ADS_START via
# from (125.5328, 110.7543) to (125.5328, 111.65), avoiding GND via (130.375, 112.05) on B.Cu.
ROUTES['u5_host_start_south'] = (
    remove('HOST_3V3', 'F.Cu', (124.816, 101.996), (124.816, 111.66)) +
    remove('HOST_3V3', 'F.Cu', (124.816, 111.66), (126.106, 112.95)) +
    seg('HOST_3V3', 'F.Cu', 0.25, (124.816, 101.996), (124.816, 112.2), (125.566, 112.95), (126.106, 112.95)) +
    remove('HOST_ADS_START', 'F.Cu', (125.5328, 110.9888), (126.194, 111.65)) +
    remove('HOST_ADS_START', 'F.Cu', (125.5328, 110.7543), (125.5328, 110.9888)) +
    remove_via('HOST_ADS_START', (125.5328, 110.7543)) +
    remove('HOST_ADS_START', 'B.Cu', (132.4057, 110.7543), (125.5328, 110.7543)) +
    seg('HOST_ADS_START', 'F.Cu', 0.2, (126.194, 111.65), (125.5328, 111.65)) +
    via('HOST_ADS_START', (125.5328, 111.65)) +
    seg('HOST_ADS_START', 'B.Cu', 0.2, (125.5328, 111.65), (128.8, 111.65), (129.6957, 110.7543), (132.4057, 110.7543)))
ROUTES['u5_pwdn_escape'] = (
    seg('HOST_ADS_PWDN_N', 'F.Cu', 0.2, (126.8625, 111.0), (125.7785, 111.0), (125.5328, 110.7543)) +
    via('HOST_ADS_PWDN_N', (125.5328, 110.7543)))
# Unblock U1 right side (pins 36, 38, 40, 42, 44): replace the SPI_MOSI F.Cu vertical wall at
# x = 106.987 with a B.Cu link from its existing via (104.4346, 105.6) to (115.619, 98.8874).
ROUTES['spi_mosi_unblock'] = (
    remove('SPI_MOSI', 'F.Cu', (106.441, 103.25), (106.987, 102.704)) +
    remove('SPI_MOSI', 'F.Cu', (106.987, 102.704), (106.987, 98.6998)) +
    remove_via('SPI_MOSI', (106.987, 98.6998)) +
    remove('SPI_MOSI', 'B.Cu', (106.987, 98.6998), (107.175, 98.8874)) +
    remove('SPI_MOSI', 'B.Cu', (107.175, 98.8874), (115.619, 98.8874)) +
    seg('SPI_MOSI', 'B.Cu', 0.2, (104.4346, 105.6), (104.4, 105.6), (105.1, 104.9), (113.1, 104.9),
        (113.2, 105.0), (113.7, 105.0), (116.8, 101.9), (116.8, 100.1), (115.7, 99.0), (115.619, 98.8874)))
# Escape U1.44 (GPIO2_PG) west under U1 to (102.6, 97.75), and U1.42 (GPIO1_MARK) east to the
# vacated SPI_MOSI via spot (106.987, 98.700).
ROUTES['u1_44_escape'] = (
    seg('GPIO2_PG', 'F.Cu', 0.15, (105.6625, 98.25), (104.55, 98.25), (104.05, 97.75), (102.6, 97.75)) +
    via('GPIO2_PG', (102.6, 97.75)))
ROUTES['u1_42_escape'] = (
    seg('GPIO1_MARK', 'F.Cu', 0.15, (105.6625, 99.25), (106.437, 99.25), (106.987, 98.7)) +
    via('GPIO1_MARK', (106.987, 98.7)))
# Unblock U1.36/38/40 east F.Cu corridor: drop GPIO3_SLOT at (110.2, 100.3) and remove its
# long F.Cu vertical wall along x = 108.396 / 106.330.
ROUTES['gpio3_unblock'] = (
    remove('GPIO3_SLOT', 'F.Cu', (108.3958, 100.8408), (108.922, 100.3146)) +
    remove('GPIO3_SLOT', 'F.Cu', (108.3958, 103.9251), (108.3958, 100.8408)) +
    remove('GPIO3_SLOT', 'F.Cu', (106.3303, 105.9906), (108.3958, 103.9251)) +
    remove('GPIO3_SLOT', 'F.Cu', (106.3303, 108.3789), (106.3303, 105.9906)) +
    remove('GPIO3_SLOT', 'F.Cu', (109.0873, 111.1359), (106.3303, 108.3789)) +
    remove('GPIO3_SLOT', 'F.Cu', (110.6108, 111.1359), (109.0873, 111.1359)) +
    seg('GPIO3_SLOT', 'F.Cu', 0.2, (108.922, 100.3146), (110.2, 100.3)) +
    via('GPIO3_SLOT', (110.2, 100.3)) +
    seg('GPIO3_SLOT', 'In2.Cu', 0.2, (110.2, 100.3), (110.2, 100.8), (113.1, 103.7), (113.8, 103.7), (114.9, 104.8)) +
    via('GPIO3_SLOT', (114.9, 104.8)) +
    seg('GPIO3_SLOT', 'B.Cu', 0.2, (114.9, 104.8), (115.5, 105.4), (115.5, 109.8)) +
    via('GPIO3_SLOT', (115.5, 109.8)) +
    seg('GPIO3_SLOT', 'In2.Cu', 0.2, (115.5, 109.8), (115.4, 109.8), (114.1, 111.1)) +
    via('GPIO3_SLOT', (114.1, 111.1)) +
    seg('GPIO3_SLOT', 'B.Cu', 0.2, (114.1, 111.1), (113.017, 111.1), (112.9814, 111.1359)))
# 0.15 mm F.Cu pad stubs for the remaining 0.5 mm-pitch U1 pins (36, 38, 40) to clear adjacent pads.
ROUTES['u1_36_stub'] = seg('ADS_RESET_N', 'F.Cu', 0.15, (105.6625, 102.25), (106.8, 102.25))
ROUTES['u1_38_stub'] = seg('ADS_START', 'F.Cu', 0.15, (105.6625, 101.25), (106.8, 101.25))
ROUTES['u1_40_escape'] = (
    seg('SPI_SCLK', 'F.Cu', 0.15, (105.6625, 100.25), (106.8, 100.25), (107.1, 100.55),
        (107.1, 100.85), (107.65, 101.4), (108.49, 101.4), (108.49, 103.3)) +
    via('SPI_SCLK', (108.49, 103.3)))
# Check 7: own AVDD_5V via within 2.0 mm of each bleed (R50.1, R52.1), not shared, joined on B.Cu.
ROUTES['c7_bleed_avdd_vias'] = (
    seg('AVDD_5V', 'F.Cu', 0.25, (116.5, 78.9125), (115.4, 78.9125)) +
    via('AVDD_5V', (115.4, 78.9125)) +
    seg('AVDD_5V', 'F.Cu', 0.25, (116.5, 81.2875), (115.4, 81.2875)) +
    via('AVDD_5V', (115.4, 81.2875)) +
    seg('AVDD_5V', 'B.Cu', 0.25, (115.4, 78.9125), (115.4, 81.2875)))
# Check 2: keep tracks on their own pad's half inside two-pin courtyards (C90, R84, R82, C92, R88, R74).
ROUTES['c2_c90_gnd'] = (
    remove('GND', 'F.Cu', (89.95, 101.0), (91.0, 101.0)) +
    remove_via('GND', (91.0, 101.0)) +
    seg('GND', 'F.Cu', 0.25, (89.95, 101.0), (89.95, 101.875), (89.475, 102.35)))
ROUTES['c2_r84_gpio4'] = (
    remove('GPIO4_SLOT', 'F.Cu', (113.912, 118.8), (112.6234, 120.0893)) +
    remove('GPIO4_SLOT', 'F.Cu', (113.9125, 118.8), (113.912, 118.8)) +
    seg('GPIO4_SLOT', 'F.Cu', 0.2, (113.9125, 118.8), (113.9125, 119.85), (113.6731, 120.0893), (112.6234, 120.0893)) +
    remove('GPIO4_SLOT', 'B.Cu', (107.3041, 119.1554), (111.9614, 119.1554)) +
    remove('GPIO4_SLOT', 'B.Cu', (111.9614, 119.1554), (112.806, 120.0)) +
    seg('GPIO4_SLOT', 'B.Cu', 0.2, (107.3041, 119.1554), (108.1487, 120.0), (112.806, 120.0)))
ROUTES['c2_r82_cs'] = (
    remove('ADS_CS_LOCAL_N', 'F.Cu', (109.288, 109.025), (111.112, 107.2)) +
    seg('ADS_CS_LOCAL_N', 'F.Cu', 0.2, (111.1125, 107.2), (111.1125, 108.25), (110.3375, 109.025), (109.288, 109.025)))
ROUTES['c2_c92_dvdd'] = (
    remove('DVDD_3V3', 'F.Cu', (105.647, 129.197), (104.05, 127.6)) +
    seg('DVDD_3V3', 'F.Cu', 0.25, (104.05, 127.6), (104.05, 128.7), (104.547, 129.197), (105.647, 129.197)))
ROUTES['c2_r88_drdy'] = (
    remove('ADS_DRDY_N', 'B.Cu', (117.0875, 117.5), (117.0875, 116.7)) +
    remove('ADS_DRDY_N', 'B.Cu', (117.0875, 116.7), (122.3875, 111.4)) +
    seg('ADS_DRDY_N', 'B.Cu', 0.2, (117.0875, 117.5), (117.1875, 117.6), (119.35, 117.6),
        (122.3875, 114.5625), (122.3875, 111.4)))
ROUTES['c2_r74_mark'] = (
    remove('MARK_IN', 'F.Cu', (96.9125, 61.4), (95.0343, 63.2782)) +
    seg('MARK_IN', 'F.Cu', 0.2, (96.9125, 61.4), (96.9125, 62.45), (96.0843, 63.2782), (95.0343, 63.2782)))
# Check 4: remove the remaining collinear overlap on STACK_PG (VBAT_RAW near-duplicate is removed by tidy-overlaps).
ROUTES['c4_overlaps'] = remove('STACK_PG', 'F.Cu', (109.8625, 134.85), (111.1625, 134.85))
# Check 2: keep ADS_CS_LOCAL_N between R82 and R86 courtyards (y = 108.70) and C90.2 GND on C4.2's half.
ROUTES['c2_r86_cs'] = (
    remove('ADS_CS_LOCAL_N', 'F.Cu', (111.1125, 107.2), (111.1125, 108.25)) +
    remove('ADS_CS_LOCAL_N', 'F.Cu', (111.1125, 108.25), (110.3375, 109.025)) +
    remove('ADS_CS_LOCAL_N', 'F.Cu', (110.3375, 109.025), (109.288, 109.025)) +
    seg('ADS_CS_LOCAL_N', 'F.Cu', 0.2, (111.1125, 107.2), (111.1125, 108.3), (110.7125, 108.7),
        (109.6125, 108.7), (109.288, 109.025)))
ROUTES['c2_c4_gnd'] = (
    remove('GND', 'F.Cu', (91.8, 100.25), (89.475, 102.35)) +
    seg('GND', 'F.Cu', 0.25, (91.8, 100.25), (90.7, 100.25), (89.95, 101.0)))
# Remaining 12 Check-2 courtyard clearances.
ROUTES['c2_clksel'] = (
    remove('CLKSEL', 'In2.Cu', (105.5581, 93.3544), (106.3659, 92.5466)) +
    remove('CLKSEL', 'In2.Cu', (106.3659, 92.5466), (106.3659, 86.9542)) +
    remove('CLKSEL', 'In2.Cu', (106.3659, 86.9542), (105.9669, 86.5552)) +
    seg('CLKSEL', 'In2.Cu', 0.2, (105.5581, 93.3544), (105.5581, 86.964), (105.9669, 86.5552)))
ROUTES['c2_r72_dvdd'] = (
    remove('DVDD_3V3', 'In2.Cu', (106.791, 67.3421), (106.791, 86.0211)) +
    remove('DVDD_3V3', 'In2.Cu', (106.791, 86.0211), (108.238, 87.4684)) +
    seg('DVDD_3V3', 'In2.Cu', 0.25, (106.791, 67.3421), (106.791, 83.25), (108.238, 84.697), (108.238, 87.4684)))
ROUTES['c2_r56_h3v3'] = (
    remove('HOST_3V3', 'F.Cu', (130.732, 122.668), (130.933, 122.467)) +
    remove('HOST_3V3', 'F.Cu', (130.732, 124.199), (130.732, 122.668)) +
    remove('HOST_3V3', 'F.Cu', (131.107, 124.575), (130.732, 124.199)) +
    seg('HOST_3V3', 'F.Cu', 0.25, (130.933, 122.467), (130.65, 122.467), (130.65, 124.575), (131.107, 124.575)))
ROUTES['c2_r80_csloc'] = (
    remove('ADS_CS_LOCAL_N', 'B.Cu', (101.5454, 101.6017), (110.0005, 101.6017)) +
    remove('ADS_CS_LOCAL_N', 'B.Cu', (110.0005, 101.6017), (110.9531, 100.6491)) +
    seg('ADS_CS_LOCAL_N', 'B.Cu', 0.2, (101.5454, 101.6017), (107.4, 101.6017),
        (108.3526, 100.6491), (110.9531, 100.6491)))
ROUTES['c2_r33_start'] = (
    remove('ADS_START', 'B.Cu', (103.7875, 137.3), (105.2875, 138.8)) +
    remove('ADS_START', 'B.Cu', (105.2875, 138.8), (105.2875, 140.1)) +
    remove_via('ADS_START', (105.2875, 140.1)) +
    remove('ADS_START', 'F.Cu', (105.2875, 140.1), (107.1875, 142.0)) +
    seg('ADS_START', 'B.Cu', 0.2, (103.7875, 137.3), (104.85, 138.3625), (104.85, 142.0), (107.1875, 142.0)))
ROUTES['c2_r75_mark'] = (
    remove('MARK_IN', 'B.Cu', (92.8591, 63.2782), (88.6913, 63.2782)) +
    remove('MARK_IN', 'B.Cu', (88.6913, 63.2782), (87.6394, 62.2263)) +
    seg('MARK_IN', 'B.Cu', 0.2, (92.8591, 63.2782), (91.9873, 64.15), (88.15, 64.15),
        (87.6394, 63.6394), (87.6394, 62.2263)))
ROUTES['c2_r34_sclk'] = (
    remove('SPI_SCLK', 'In2.Cu', (107.3, 140.8125), (107.7, 140.4125)) +
    remove('SPI_SCLK', 'In2.Cu', (107.7, 140.4125), (107.7, 138.8125)) +
    remove('SPI_SCLK', 'In2.Cu', (107.7, 138.8125), (107.1, 138.2125)) +
    seg('SPI_SCLK', 'In2.Cu', 0.2, (107.3, 140.8125), (107.3, 138.4125), (107.1, 138.2125)))
ROUTES['c2_r49_ifen'] = (
    remove('IF_EN', 'In2.Cu', (130.0953, 119.1554), (130.0953, 116.4696)) +
    remove('IF_EN', 'In2.Cu', (130.0953, 116.4696), (134.5679, 111.997)) +
    seg('IF_EN', 'In2.Cu', 0.2, (130.0953, 119.1554), (130.0953, 117.15), (132.9, 117.15),
        (134.5679, 115.4821), (134.5679, 111.997)))
ROUTES['c2_r35_mosi'] = (
    remove('SPI_MOSI', 'In2.Cu', (111.9346, 140.1), (109.4346, 137.6)) +
    seg('SPI_MOSI', 'In2.Cu', 0.2, (111.9346, 140.1), (111.9346, 138.1), (111.4346, 137.6), (109.4346, 137.6)))
ROUTES['c2_c30_gnd'] = (
    remove('GND', 'F.Cu', (96.1, 109.35), (97.375, 109.35)) +
    remove('GND', 'F.Cu', (97.375, 109.35), (97.1837, 108.8881)) +
    remove_via('GND', (97.1837, 108.8881)) +
    seg('GND', 'F.Cu', 0.25, (96.1, 109.35), (96.1, 108.5)) +
    via('GND', (96.1, 108.5)))
ROUTES['c2_c31_avdd'] = (
    remove('AVDD_5V', 'F.Cu', (94.9, 107.45), (95.2061, 108.1891)) +
    remove('AVDD_5V', 'B.Cu', (94.9, 107.45), (95.2061, 108.1891)) +
    remove('AVDD_5V', 'In2.Cu', (94.9, 107.45), (95.2061, 108.1891)) +
    remove_via('AVDD_5V', (95.2061, 108.1891)) +
    via('AVDD_5V', (94.9, 108.25)) +
    seg('AVDD_5V', 'B.Cu', 0.25, (94.9, 107.45), (94.9, 108.25)) +
    seg('AVDD_5V', 'In2.Cu', 0.25, (94.9, 107.45), (94.9, 108.25)))
ROUTES['c2_r76_mark'] = (
    remove('MARK', 'F.Cu', (112.5875, 95.6), (113.2875, 94.9)) +
    remove('MARK', 'F.Cu', (113.2875, 94.9), (113.3875, 94.9)) +
    remove_via('MARK', (113.3875, 94.9)) +
    remove('MARK', 'B.Cu', (113.3875, 94.9), (114.1875, 95.7)) +
    remove('MARK', 'B.Cu', (114.1875, 95.7), (114.1875, 96.9)) +
    via('MARK', (112.5875, 94.45)) +
    seg('MARK', 'B.Cu', 0.2, (112.5875, 94.45), (115.4, 94.45), (115.4, 95.6875), (114.1875, 96.9)))
ROUTES['c2_r76_mark_v2'] = (
    remove('MARK', 'B.Cu', (115.4, 94.45), (115.4, 95.6875)) +
    remove('MARK', 'B.Cu', (115.4, 95.6875), (114.1875, 96.9)) +
    seg('MARK', 'B.Cu', 0.15, (115.4, 94.45), (115.4, 96.05), (115.23, 96.22), (115.23, 96.6),
        (114.93, 96.9), (114.1875, 96.9)))
# Check 8: cross ADS_CS1_N In2.Cu perpendicularly (90 deg instead of 45 deg) to cut SPI_MOSI stacked run < 2.0 mm.
ROUTES['c8_mosi_perp'] = (
    remove('SPI_MOSI', 'B.Cu', (118.6346, 134.3), (116.8346, 132.5)) +
    seg('SPI_MOSI', 'B.Cu', 0.2, (118.6346, 134.3), (118.6346, 132.5), (116.8346, 132.5)))
ROUTES['c8_mosi_perp2'] = (
    remove('SPI_MOSI', 'B.Cu', (105.1, 104.9), (113.1, 104.9)) +
    seg('SPI_MOSI', 'B.Cu', 0.2, (105.1, 104.9), (110.8, 104.9), (111.6, 105.7), (111.8, 105.7),
        (112.6, 104.9), (113.1, 104.9)))
# M5 Gerber via-mask check: remove redundant REF_BUF via at (83.24, 122.7) beside J19.3 PTH pad
# (drill edge was 0.14 mm from J19.3 B_Mask opening) and connect B.Cu directly to J19.3 PTH.
ROUTES['m5_j19_ref_via_drop'] = (
    remove('REF_BUF', 'In2.Cu', (82.54, 122.0), (83.24, 122.7)) +
    remove_via('REF_BUF', (83.24, 122.7)) +
    remove('REF_BUF', 'B.Cu', (83.24, 122.7), (83.84, 123.3)) +
    seg('REF_BUF', 'B.Cu', 0.2, (82.54, 122.0), (83.84, 123.3)))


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
                tol = 1000 / L2 ** 0.5
                return -tol <= s <= 1 + tol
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
    elif cmd == 'tidy-short':
        def edit(b):
            tracks = [t for t in b.GetTracks() if t.GetClass() == 'PCB_TRACK']
            shorts = [t for t in tracks if t.GetLength() < mm(0.01)]
            for s in shorts:
                a, e = s.GetStart(), s.GetEnd()
                for t in tracks:
                    if t is s or t in shorts or t.GetNetCode() != s.GetNetCode() or t.GetLayer() != s.GetLayer():
                        continue
                    if close(t.GetStart(), e):
                        t.SetStart(a)
                    if close(t.GetEnd(), e):
                        t.SetEnd(a)
                print('  collapse', s.GetNetname(), b.GetLayerName(s.GetLayer()),
                      round(k.ToMM(s.GetLength()), 5),
                      (round(a.x / 1e6, 4), round(a.y / 1e6, 4)),
                      (round(e.x / 1e6, 4), round(e.y / 1e6, 4)))
                b.Remove(s); GRAVE.append(s)
            print('collapsed', len(shorts), 'segments shorter than 0.01 mm')
        guarded_write(edit, 'tidy-short')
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
