#!/usr/bin/env python3
"""Draw the Neuronic A0.5 whole-system block diagram as SVG, plus a PNG when a renderer is available.

The values are typed in by hand from hardware/validation/neuronic.net.xml (A0.5, hardware 77c3dc5),
firmware/PROTOCOL.md, the milestone-1 firmware defaults and docs/CONTROLLER_AND_ELECTRODES.md.
Nothing here reads the CAD, so update this file when those sources change. The exact
EEG-board schematic is in hardware/validation/schematics/ (tools/render_previews.py).

Usage: python tools/render_system_diagram.py [OUT.svg [OUT.png]]
Default output: docs/diagrams/neuronic-system-a0.5.svg and .png.
PNG export uses PyMuPDF (pip install pymupdf) or Inkscape. Dashes are drawn as
segments because MuPDF's SVG renderer ignores stroke-dasharray.
"""
import html
import math
import shutil
import subprocess
import sys
from pathlib import Path

W, H = 2400, 1660
FONT = "Helvetica, Arial, sans-serif"
MONO = "Courier New, Courier, monospace"
INK = "#111827"
MUTED = "#4b5563"
ANALOG = "#1d4ed8"
DIGITAL = "#047857"
POWER = "#b91c1c"
GROUND = "#374151"
HOST = "#7c3aed"
out = []


def esc(s):
    return html.escape(s, quote=False)


def text(x, y, s, size=14, weight="normal", color=INK, anchor="start", family=FONT):
    out.append(
        f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
        f'fill="{color}" text-anchor="{anchor}">{esc(s)}</text>'
    )


def lines(x, y, items, size=13, gap=None, **kw):
    gap = gap or round(size * 1.45)
    for i, s in enumerate(items):
        text(x, y + i * gap, s, size=size, **kw)
    return y + len(items) * gap


def dline(points, color, sw=2.5, dash=10, gap=7):
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        length = math.hypot(x2 - x1, y2 - y1)
        if not length:
            continue
        ux, uy = (x2 - x1) / length, (y2 - y1) / length
        s = 0.0
        while s < length:
            e = min(s + dash, length)
            out.append(
                f'<line x1="{x1 + ux * s:.1f}" y1="{y1 + uy * s:.1f}" x2="{x1 + ux * e:.1f}" '
                f'y2="{y1 + uy * e:.1f}" stroke="{color}" stroke-width="{sw}"/>'
            )
            s += dash + gap


def line(points, color, sw=2.5, dashed=False):
    if dashed:
        dline(points, color, sw)
        return
    pts = " ".join(f"{x},{y}" for x, y in points)
    out.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linejoin="round"/>')


def head(tip, frm, color, size=12):
    (x2, y2), (x1, y1) = tip, frm
    length = math.hypot(x2 - x1, y2 - y1) or 1
    ux, uy = (x2 - x1) / length, (y2 - y1) / length
    bx, by = x2 - ux * size, y2 - uy * size
    px, py = -uy * size * 0.5, ux * size * 0.5
    out.append(
        f'<polygon points="{x2:.1f},{y2:.1f} {bx + px:.1f},{by + py:.1f} {bx - px:.1f},{by - py:.1f}" fill="{color}"/>'
    )


def arrow(points, color, sw=2.5, dashed=False, end=True, start=False):
    line(points, color, sw, dashed)
    if end:
        head(points[-1], points[-2], color)
    if start:
        head(points[0], points[1], color)


def box(x, y, w, h, fill="#ffffff", stroke=INK, sw=2, rx=10, dashed=False):
    if dashed:
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="none"/>')
        dline([(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)], stroke, sw, dash=12, gap=8)
    else:
        out.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
        )


def node(x, y, color):
    out.append(f'<circle cx="{x}" cy="{y}" r="4.5" fill="{color}"/>')


def resistor(x, y, ref, value, color=ANALOG, w=80):
    """Horizontal resistor centred vertically on y, left edge x."""
    box(x, y - 11, w, 22, fill="#ffffff", stroke=color, sw=2, rx=3)
    text(x + w / 2, y - 17, ref, size=13, weight="bold", anchor="middle")
    text(x + w / 2, y + 28, value, size=13, anchor="middle", color=MUTED)


def ground(x, y):
    for i, half in enumerate((14, 9, 4)):
        out.append(
            f'<line x1="{x - half}" y1="{y + i * 5}" x2="{x + half}" y2="{y + i * 5}" stroke="{GROUND}" stroke-width="2.2"/>'
        )


def cap_to_ground(x, y, label, value):
    line([(x, y), (x, y + 32)], ANALOG)
    for yy in (y + 32, y + 40):
        out.append(f'<line x1="{x - 15}" y1="{yy}" x2="{x + 15}" y2="{yy}" stroke="{ANALOG}" stroke-width="3"/>')
    line([(x, y + 40), (x, y + 64)], GROUND, 2.2)
    ground(x, y + 64)
    text(x + 22, y + 34, label, size=13, weight="bold")
    text(x + 22, y + 52, value, size=13, color=MUTED)


def clamp(x, y, ref):
    """Diode-clamp box centred on x with its bottom edge at y."""
    box(x - 62, y - 40, 124, 40, fill="#ffffff", stroke=ANALOG, sw=2, rx=4)
    text(x, y - 23, f"{ref} BAV199", size=13, weight="bold", anchor="middle")
    text(x, y - 7, "clamp to AVDD / GND", size=11, anchor="middle", color=MUTED)


def jack(x, y, label, color=ANALOG):
    box(x, y - 13, 44, 26, fill="#ffffff", stroke=color, sw=2, rx=6)
    out.append(f'<circle cx="{x + 22}" cy="{y}" r="6" fill="none" stroke="{color}" stroke-width="2"/>')
    text(x + 54, y - 6, label, size=13, weight="bold")  # sits above its wire


# ---------------------------------------------------------------- canvas, title, legend
out.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')
text(24, 46, "Neuronic A0.5 — complete system, bench configuration", size=30, weight="bold")
text(24, 76, "Solid = as designed in the saved A0.5 KiCad netlist (hardware 77c3dc5).  "
     "Dashed = selected or proposed, not yet built or verified.", size=15, color=MUTED)
legend = [(ANALOG, "analog signal"), (DIGITAL, "digital / SPI"), (POWER, "power"), (GROUND, "ground"), (HOST, "host link")]
lx = 24
for color, label in legend:
    line([(lx, 101), (lx + 34, 101)], color, 4)
    text(lx + 42, 106, label, size=13)
    lx += 42 + len(label) * 7.4 + 34
dline([(lx, 101), (lx + 34, 101)], INK, 3, dash=8, gap=5)
text(lx + 42, 106, "proposed / pending", size=13)

box(1880, 18, 500, 74, fill="#fee2e2", stroke=POWER, sw=3, rx=10)
text(2130, 48, "BENCH ONLY — DO NOT CONNECT A PERSON", size=19, weight="bold", color=POWER, anchor="middle")
text(2130, 74, "No galvanic isolation · bias drive and lead-off stay off", size=14, color=POWER, anchor="middle")

# ---------------------------------------------------------------- column A: electrodes and battery
box(20, 130, 290, 880, fill="#f8fafc", stroke="#64748b")
text(36, 160, "Electrodes & jacks", size=18, weight="bold")
lines(36, 182, ["10 × P1 36619 touch-proof", "(DIN 42802) right-angle jacks"], size=13, color=MUTED)
CH_Y = [235 + 38 * i for i in range(8)]
for i, y in enumerate(CH_Y):
    jack(36, y, f"J{i + 1}  CH{i + 1}")
    line([(80, y), (318, y)], ANALOG, 2)
line([(318, CH_Y[0]), (318, CH_Y[-1])], ANALOG, 3)
arrow([(318, 300), (355, 300)], ANALOG, 5)
text(146, 556, "CONTACT_1 … CONTACT_8", size=12, color=MUTED)
lines(36, 592, ["Jack pitch 8.20 mm: check that", "neighbouring plugs fit (pending)"], size=12, gap=17,
      color=MUTED)
REF_Y, BIAS_Y = 690, 930
jack(36, REF_Y, "J9  REF")
text(36, REF_Y + 32, "shared measurement reference", size=12, color=MUTED)
arrow([(80, REF_Y), (355, REF_Y)], ANALOG, 2.5)
jack(36, BIAS_Y, "J10  BIAS")
text(36, BIAS_Y + 32, "driven output (off in firmware)", size=12, color=MUTED)
arrow([(355, BIAS_Y), (80, BIAS_Y)], ANALOG, 2.5)
lines(36, 790, ["Leads: off-board electrode set.", "Keep electrodes OFF people", "on this assembly."], size=13,
      color=POWER)

box(20, 1040, 290, 240, fill="#fff7ed", stroke=POWER, sw=2)
text(36, 1070, "Battery pack", size=18, weight="bold")
lines(36, 1096, ["6 × AA alkaline", "9 V nominal", "7.2–10.2 V (design assumption)", "J12.1 = +, J12.2 = −"], size=14)
lines(36, 1196, ["No automatic undervoltage cutoff.", "7.2 V pack → ≈ 6.17 V at the LDO", "input with a warm PTC (calc.)"],
      size=12, gap=17, color=MUTED)
arrow([(310, 1130), (375, 1130)], POWER, 3)

# ---------------------------------------------------------------- EEG board outline
box(330, 116, 1170, 1180, fill="#fbfdff", stroke="#0f172a", sw=3, rx=16)
text(350, 146, "Neuronic A0.5 EEG board — 88 × 90 mm, 4 layers (In1.Cu continuous GND), hand-assembled",
     size=18, weight="bold")

# Input protection (x8)
box(355, 160, 460, 400, fill="#eff6ff", stroke=ANALOG)
text(370, 186, "Input protection + filter — ×8 (CH n shown)", size=16, weight="bold")
CY = 300
line([(355, CY), (410, CY)], ANALOG)
resistor(410, CY, "R(2n−1)", "100 kΩ")
line([(490, CY), (560, CY)], ANALOG)
node(525, CY, ANALOG)
text(525, CY - 22, "INPUT_RMID_n", size=11, anchor="middle", color=MUTED)
resistor(560, CY, "R(2n)", "100 kΩ")
arrow([(640, CY), (850, CY)], ANALOG, 2.5)
node(700, CY, ANALOG)
text(770, CY - 8, "EEGn", size=13, weight="bold")
line([(700, CY), (700, 252)], ANALOG)
clamp(700, 252, "D(n)")
cap_to_ground(700, CY, "C(n)", "470 pF C0G")
lines(370, 420, [
    "n = 1…8:  J(n) → R(2n−1) → R(2n) → EEGn → U1 INnP",
    "CH1: J1 → R1 → R2 → EEG1 → U1 pin 16",
    "CH8: J8 → R15 → R16 → EEG8 → U1 pin 2",
    "Clamps sit at the ADC pin (EEGn). 200 kΩ series",
    "limits fault current; with 470 pF ≈ 1.7 kHz pole (calc.)",
], size=13)

# REF path
box(355, 580, 460, 230, fill="#eff6ff", stroke=ANALOG)
text(370, 606, "REF path — shared negative input", size=16, weight="bold")
line([(355, REF_Y), (410, REF_Y)], ANALOG)
resistor(410, REF_Y, "R17", "100 kΩ")
line([(490, REF_Y), (560, REF_Y)], ANALOG)
node(525, REF_Y, ANALOG)
text(525, REF_Y - 22, "INPUT_RMID_9", size=11, anchor="middle", color=MUTED)
resistor(560, REF_Y, "R18", "100 kΩ")
arrow([(640, REF_Y), (850, REF_Y)], ANALOG, 2.5)
node(700, REF_Y, ANALOG)
text(712, REF_Y - 8, "REF_FILTERED", size=13, weight="bold")
line([(700, REF_Y), (700, 668)], ANALOG)
clamp(700, 668, "D9")
cap_to_ground(700, REF_Y, "C9", "330 pF C0G")
lines(370, 760, ["→ U1 IN1N…IN8N (pins 1, 3 … 15)", "SRB1 / SRB2 not used"], size=13)

# BIAS drive
box(355, 830, 460, 180, fill="#eff6ff", stroke=ANALOG)
text(370, 856, "BIAS drive output (off in milestone-1 firmware)", size=15, weight="bold")
line([(850, BIAS_Y), (780, BIAS_Y)], ANALOG)
resistor(700, BIAS_Y, "R21", "499 kΩ")
line([(700, BIAS_Y), (640, BIAS_Y)], ANALOG)
node(670, BIAS_Y, ANALOG)
text(670, BIAS_Y - 22, "BIAS_LIMIT_MID", size=11, anchor="middle", color=MUTED)
resistor(560, BIAS_Y, "R22", "499 kΩ")
line([(560, BIAS_Y), (355, BIAS_Y)], ANALOG)
text(372, BIAS_Y - 10, "CONTACT_BIAS", size=12, color=MUTED)
lines(370, 982, ["R20 1 MΩ ∥ C10 1.5 nF: BIASOUT (63) ↔ BIASINV (61)",
                 "BIASIN (62) = GND · BIASREF (60) not connected"], size=12)

# U1
box(850, 160, 280, 850, fill="#eef2ff", stroke="#3730a3", sw=2.5)
text(866, 192, "U1  ADS1299IPAG", size=20, weight="bold")
lines(866, 216, ["8-ch 24-bit ΔΣ ADC + PGA", "gain 12 · 250 SPS · TQFP-64"], size=13, color=MUTED)
sections = [
    ("Inputs", ["IN1P…IN8P ← EEG1…EEG8", "   (pins 16, 14 … 2)", "IN1N…IN8N ← REF_FILTERED"]),
    ("Reference & caps", ["VREFP (24): internal 4.5 V", "   C29 + C42 22 µF, C30 100 nF", "VREFN (25) = GND",
                          "VCAP1 (28): C24 100 µF tant.", "   → ≈ 3 s startup wait", "VCAP2 C25 1 µF · VCAP4 C28 1 µF",
                          "VCAP3 C26 1 µF + C27 100 nF"]),
    ("Clock", ["CLKSEL (52) ↑ R36 10 kΩ:", "   internal 2.048 MHz oscillator"]),
    ("Supplies", ["AVDD ×6 = AVDD_5V · AVSS = GND", "DVDD (48, 50) = DVDD_3V3"]),
    ("Digital (to U4/U5)", ["DIN 34 · DOUT 43 · SCLK 40", "CS 39 · DRDY 47 · START 38", "RESET 36 · PWDN 35",
                            "GPIO1–4: 10 kΩ pull-downs R37–R40", "DAISY_IN = GND"]),
    ("Output frame", ["3 status + 8 × 24-bit = 27 bytes", "every DRDY (4 ms at 250 SPS)"]),
    ("MODE command (CHnSET)", ["TEST 0x55 · SHORT 0x51 · NORMAL 0x50", "(gain 12) · MVDD 0x03 (gain 1)",
                               "CONFIG3 0xE8: bias buffer off"]),
]
y = 266
for title, body in sections:
    text(866, y, title, size=14, weight="bold", color="#3730a3")
    y = lines(866, y + 20, body, size=13) + 10
text(860, BIAS_Y + 5, "BIASOUT (63)", size=12, weight="bold", color=ANALOG)  # after the U1 fill

# Interface buffers
box(1170, 160, 255, 570, fill="#ecfdf5", stroke=DIGITAL)
text(1184, 190, "U4 + U5  TXU0304 ×2", size=17, weight="bold")
lines(1184, 212, ["3.3 V interface buffers,", "off by default"], size=13)
text(1184, 254, "(no galvanic isolation)", size=13, color=POWER)
box(1182, 300, 231, 152, fill="#ffffff", stroke=DIGITAL, sw=1.5, rx=6)
text(1192, 322, "U4", size=14, weight="bold")
lines(1192, 344, ["SCLK, MOSI, CS_N → ADC", "MISO → host", "33 Ω series: R41 R42 R43,", "R47 (MISO, host side)",
                  "10 kΩ pull-downs: R34 R35 R30"], size=12, gap=21)
box(1182, 462, 231, 152, fill="#ffffff", stroke=DIGITAL, sw=1.5, rx=6)
text(1192, 484, "U5", size=14, weight="bold")
lines(1192, 506, ["RESET_N, START, PWDN_N → ADC", "DRDY_N → host", "33 Ω series: R44 R45 R46,",
                  "R48 (DRDY, host side)", "10 kΩ pull-downs: R31 R33 R32"], size=12, gap=21)
lines(1184, 640, ["OE = IF_EN, R49 10 kΩ pull-down:", "outputs stay off until the host", "drives IF_EN high",
                  "VCCA = HOST_3V3 (C43 C44 100 nF)", "VCCB = DVDD_3V3 (C45 C46 100 nF)"], size=12, gap=17)
arrow([(1170, 340), (1130, 340)], DIGITAL)
arrow([(1130, 410), (1170, 410)], DIGITAL)
arrow([(1170, 505), (1130, 505)], DIGITAL)
arrow([(1130, 575), (1170, 575)], DIGITAL)

# Power
box(355, 1040, 1115, 240, fill="#fef2f2", stroke=POWER)
text(370, 1068, "Power (EEG board only)", size=17, weight="bold")
PY = 1130
chain = [(375, 140, "J12  JST-XH", "1 VBAT_RAW · 2 GND"), (545, 120, "F1  PTC", "140 mA hold"),
         (695, 120, "D10  SS14", "reverse polarity"), (845, 120, "SW1  POWER", "off-board switch")]
for x, w, title, sub in chain:
    box(x, PY - 28, w, 56, fill="#ffffff", stroke=POWER, sw=2, rx=6)
    text(x + w / 2, PY - 5, title, size=13, weight="bold", anchor="middle")
    text(x + w / 2, PY + 15, sub, size=12, anchor="middle", color=MUTED)
for x1, x2, label in ((515, 545, ""), (665, 695, "VBAT_FUSED"), (815, 845, "VBAT_DIODE")):
    arrow([(x1, PY), (x2, PY)], POWER, 2.5)
    if label:
        text((x1 + x2) / 2, PY + 46, label, size=11, anchor="middle", color=MUTED)
line([(965, PY), (1010, PY)], POWER, 3)
node(1010, PY, POWER)
text(987, PY - 8, "VBAT", size=12, weight="bold", anchor="middle")
line([(1010, PY), (1010, 1094), (1060, 1094)], POWER, 3)
line([(1010, PY), (1010, 1204), (1060, 1204)], POWER, 3)
for yy, ref, part, rail in ((1094, "U2", "TPS7A2450", "LDO → AVDD_5V"), (1204, "U3", "TPS7A2433", "LDO → DVDD_3V3")):
    box(1060, yy - 25, 160, 50, fill="#ffffff", stroke=POWER, sw=2, rx=6)
    text(1140, yy - 5, f"{ref}  {part}", size=13, weight="bold", anchor="middle")
    text(1140, yy + 15, rail, size=12, anchor="middle", color=MUTED)
    arrow([(1220, yy), (1250, yy)], POWER, 2.5)
lines(1256, 1086, ["AVDD_5V → U1 analog", "C21 4.7 µF · C31–C36 1 µF", "C37 10 µF · C38 100 nF",
                   "R50 + R52 499 Ω bleed"], size=12, gap=17)
lines(1256, 1196, ["DVDD_3V3 → U1 digital, U4/U5", "C23 4.7 µF · C39 C40 1 µF", "C41 100 nF · R51 1 kΩ bleed"],
      size=12, gap=17)
lines(372, 1206, ["VBAT: C20 + C22 4.7 µF 25 V · U2/U3 EN tied to VBAT · SW1 is a 2-pin header"], size=13)
lines(372, 1236, ["The controller is NOT powered from this board:", "it needs its own protected branch (pending)."],
      size=13, color=POWER, weight="bold")
arrow([(990, 1040), (990, 1010)], POWER, 3)
arrow([(1300, 1040), (1300, 730)], POWER, 3)
text(1308, 900, "DVDD_3V3", size=12, color=POWER)
text(998, 1032, "AVDD / DVDD", size=11, color=POWER)

# J11 connector, straddling the board edge
J11_PINS = [("1", "GND", GROUND), ("2", "KEY (no wire)", MUTED), ("3", "SCLK", DIGITAL), ("4", "MOSI", DIGITAL),
            ("5", "MISO", DIGITAL), ("6", "CS_N", DIGITAL), ("7", "DRDY_N", DIGITAL), ("8", "RESET_N", DIGITAL),
            ("9", "START", DIGITAL), ("10", "PWDN_N", DIGITAL), ("11", "HOST_3V3", POWER), ("12", "IF_EN", DIGITAL)]
PIN_Y = [250 + 38 * i for i in range(12)]
box(1460, 160, 140, 570, fill="#f1f5f9", stroke="#0f172a", sw=2.5)
text(1472, 190, "J11", size=20, weight="bold")
lines(1472, 210, ["2×6, 2.54 mm", "3.3 V I/O only"], size=12, color=MUTED, gap=16)
for (num, name, color), yy in zip(J11_PINS, PIN_Y):
    box(1470, yy - 10, 20, 20, fill="#ffffff", stroke=color, sw=2, rx=2)
    text(1480, yy + 5, num, size=10, weight="bold", anchor="middle")
    text(1498, yy + 5, name, size=13, weight="bold" if name != "KEY (no wire)" else "normal", color=color)
for yy, color, to_right in ((PIN_Y[2], DIGITAL, False), (PIN_Y[3], DIGITAL, False), (PIN_Y[4], DIGITAL, True),
                            (PIN_Y[5], DIGITAL, False), (PIN_Y[6], DIGITAL, True), (PIN_Y[7], DIGITAL, False),
                            (PIN_Y[8], DIGITAL, False), (PIN_Y[9], DIGITAL, False), (PIN_Y[11], DIGITAL, False)):
    if to_right:
        arrow([(1425, yy), (1468, yy)], color, 2)
    else:
        arrow([(1468, yy), (1425, yy)], color, 2)
arrow([(1468, PIN_Y[10]), (1425, PIN_Y[10])], POWER, 2)

# ---------------------------------------------------------------- harness and controller (proposed)
text(1650, 226, "12-way harness", size=12, anchor="middle", color=MUTED)
text(1650, 240, "pin 2 keyed", size=12, anchor="middle", color=MUTED)
for (num, name, color), yy in zip(J11_PINS, PIN_Y):
    if num == "2":
        continue
    dline([(1600, yy), (1700, yy)], color, 2, dash=8, gap=5)
text(1650, 712, "(pending)", size=12, anchor="middle", color=MUTED)

box(1700, 120, 380, 890, fill="#faf5ff", stroke=HOST, sw=2.5, dashed=True)
text(1716, 150, "Waveshare ESP32-P4-WIFI6-DB", size=18, weight="bold")
text(1716, 172, "selected 2026-12-06 · wiring proposed", size=13, color=MUTED)
box(1712, 196, 356, 494, fill="#ffffff", stroke=HOST, sw=1.5, rx=6)
text(1724, 220, "J11 map = firmware Kconfig defaults", size=13, weight="bold", color=HOST)
GPIO = ["GND", "—", "GPIO20  SPI SCLK", "GPIO21  SPI MOSI", "GPIO22  SPI MISO", "GPIO23  CS_N (manual)",
        "GPIO28  DRDY_N (falling-edge ISR)", "GPIO29  RESET_N", "GPIO30  START", "GPIO31  PWDN_N",
        "ESP_3V3 (header pin 36)", "GPIO32  IF_EN (boot: low)"]
for label, yy in zip(GPIO, PIN_Y):
    if label.startswith("GPIO"):
        gpio, function = label.split("  ", 1)
        text(1724, yy + 5, gpio, size=13, weight="bold", color=HOST)
        text(1786, yy + 5, function, size=13)
    else:
        text(1724, yy + 5, label, size=13)
lines(1716, 724, ["ESP32-P4 — firmware/neuronic_p4"], size=14, weight="bold")
lines(1716, 746, ["ESP-IDF 5.5.6 · prints BENCH ONLY at boot", "DRDY ISR: index + timestamp",
                  "acquire task: 27-byte SPI read (mode 1)", "512-frame ring → DATA packets of 10"], size=13, gap=20)
text(1716, 836, "UART0 TX 37 / RX 38 · 921600 baud", size=13, weight="bold", color=HOST)
lines(1716, 870, ["ESP32-C5 Wi-Fi 6 — ESP-Hosted"], size=14, weight="bold")
text(1716, 890, "SDIO GPIO14–19 · TCP :5299 (off by default)", size=13, color=HOST)
lines(1716, 914, ["Board-used, avoid: 6 C5 wake · 54 C5 reset ·", "14–19 C5 SDIO · 7–8 I²C · 9–13 I²S · 24–27 USB ·",
                  "34–38 strapping · 39–48 SD bank · 53 PA"], size=12, gap=16, color=MUTED)
lines(1716, 966, ["Power: own protected branch — pending", "(not from the EEG board)"], size=13, gap=18,
      color=POWER, weight="bold")

# ---------------------------------------------------------------- PC recorder
box(2120, 120, 260, 890, fill="#f5f3ff", stroke=HOST, sw=2.5)
text(2134, 150, "PC recorder", size=18, weight="bold")
lines(2134, 172, ["software/neuronic_recorder", "Python · testable with simulator"], size=13, color=MUTED)
text(2134, 226, "Commands", size=14, weight="bold", color=HOST)
lines(2134, 246, ["record · report · plot", "simulate (fake device)"], size=13)
text(2134, 300, "record sequence", size=14, weight="bold", color=HOST)
lines(2134, 320, ["HELLO → SLEEP → WAKE", "→ MODE → REGDUMP → STATS", "→ START … STOP → STATS", "→ SLEEP (boot state)"],
      size=13)
text(2134, 420, "Session folder", size=14, weight="bold", color=HOST)
text(2134, 440, "data/sessions/<UTC>_<id>/", size=12, family=MONO)
lines(2134, 462, ["stream.bin — every byte", "frames.csv — raw signed codes", "stats.csv — device counters",
                  "session.json — config, logs", "report.json — loss/timing/signal"], size=13)
lines(2134, 580, ["data/ is git-ignored: recordings", "stay private, never in Git"], size=13, color=POWER)
text(2134, 650, "Never fills gaps: missing,", size=13)
text(2134, 669, "duplicate and late frames", size=13)
text(2134, 688, "are counted and listed.", size=13)
text(2134, 726, "report.json checks", size=14, weight="bold", color=HOST)
lines(2134, 746, ["missing · duplicate · late", "CRC errors · resyncs", "DRDY timing · est. ADC clock",
                  "per-channel DC / RMS / MVDD"], size=13)
text(2134, 855, "programming / bench tests only", size=12, color=MUTED)
lines(2134, 909, ["future battery-only recording path,", "after the body-use review"], size=12, gap=16, color=MUTED)
lines(2134, 960, ["Run from software/:", "python -m neuronic_recorder", "record --mode TEST --port COM4"], size=12,
      gap=16, color=MUTED)
text(2134, 836, "USB-UART (COM port)", size=13, weight="bold", color=HOST)
text(2134, 890, "Wi-Fi TCP :5299 (optional)", size=13, weight="bold", color=HOST)
arrow([(2080, 830), (2120, 830)], HOST, 3, dashed=True, start=True)
arrow([(2080, 884), (2120, 884)], HOST, 3, dashed=True, start=True)

# ---------------------------------------------------------------- bottom band
box(20, 1310, 900, 310, fill="#f8fafc", stroke="#64748b")
text(36, 1340, "Wire protocol v1 (firmware/PROTOCOL.md) — little-endian", size=16, weight="bold")
fields = [("A5 5A", "sync", 110), ("01", "version", 90), ("type", "1 byte", 90), ("len", "u16", 90),
          ("payload", "≤ 1024 bytes", 250), ("CRC-16", "CCITT-FALSE", 130)]
fx = 36
for label, sub, w in fields:
    box(fx, 1356, w, 40, fill="#ffffff", stroke=DIGITAL, sw=2, rx=3)
    text(fx + w / 2, 1382, label, size=14, weight="bold", anchor="middle", family=MONO)
    text(fx + w / 2, 1414, sub, size=12, anchor="middle", color=MUTED)
    fx += w + 6
lines(36, 1446, [
    "DATA 0x01: session_id u32, count 1–25, then 40-byte frames",
    "frame: drdy_index u32 · t_us u64 · flags u8 · 27 raw ADC bytes, never altered",
    "flags: LATE · STATUS_BAD · QUEUE_RECOVERED;  new session_id at every START",
    "STATS 0x02 (52 B) · REGDUMP 0x03 (29 B) · TEXT 0x04 (replies + logs) · HELLO 0x05 (JSON)",
    "CRC covers version … payload;  commands are ASCII lines (HELLO, WAKE, MODE …)",
], size=13, gap=19)

box(940, 1310, 440, 310, fill="#f8fafc", stroke="#64748b")
text(956, 1340, "Data rates (calculated)", size=16, weight="bold")
lines(956, 1370, [
    "250 SPS × 27 B = 6,750 B/s raw ADC data",
    "DATA ×10 frames ≈ 41.4 B/frame ≈ 10.4 kB/s",
    "UART 921600 baud ≈ 92 kB/s → ≈ 11 % used",
    "Ring: 512 frames ≈ 2.05 s of buffering",
    "VCAP1 100 µF → WAKE waits 3 s (estimate)",
    "ADC LSB at gain 12 ≈ 44.7 nV",
], size=13, gap=21)

box(1400, 1310, 980, 310, fill="#fef2f2", stroke=POWER, sw=3)
text(1416, 1340, "Safety — bench only (AGENTS.md, docs/CONTROLLER_AND_ELECTRODES.md)", size=16, weight="bold",
     color=POWER)
lines(1416, 1372, [
    "• No galvanic isolation: the buffers share ground with the controller, its USB port and the PC.",
    "• Never connect a person to this unqualified assembly; test with electrodes disconnected.",
    "• Carrier rule: all controller power, ground and signals disconnect before USB can mate,",
    "  and a connected USB plug must block docking.",
    "• Milestone-1 firmware keeps BIAS drive and lead-off disabled; no command enables them.",
    "• Start with IF_EN low (buffers off), then WAKE → reset → register readback.",
    "• Pending: controller carrier and power branch, whole-system fault/leakage review,",
    "  bench measurements (noise, CMRR, startup, timing).",
], size=14, gap=28)

text(24, 1648, "Sources: hardware/validation/neuronic.net.xml (A0.5, hardware 77c3dc5) · firmware/PROTOCOL.md · "
     "firmware Kconfig defaults · docs/CONTROLLER_AND_ELECTRODES.md · TI SBAS499C.  Generated 2026-12-06.",
     size=12, color=MUTED)

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">\n'
       + "\n".join(out) + "\n</svg>\n")
ROOT = Path(__file__).resolve().parents[1]
svg_path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs" / "diagrams" / "neuronic-system-a0.5.svg"
png_path = Path(sys.argv[2]) if len(sys.argv) > 2 else svg_path.with_suffix(".png")
svg_path.parent.mkdir(parents=True, exist_ok=True)
svg_path.write_text(svg, encoding="utf-8", newline="\n")
try:
    import pymupdf
except ImportError:
    pymupdf = None
if pymupdf is not None:
    pymupdf.open(str(svg_path))[0].get_pixmap(matrix=pymupdf.Matrix(1.25, 1.25)).save(str(png_path))
elif shutil.which("inkscape"):
    subprocess.run(["inkscape", str(svg_path), "--export-type=png", f"--export-width={round(W * 1.25)}",
                    "--export-filename=" + str(png_path)], check=True)
else:
    print("PNG skipped: install PyMuPDF (pip install pymupdf) or Inkscape")
    png_path = None
print("wrote", svg_path, png_path or "")
