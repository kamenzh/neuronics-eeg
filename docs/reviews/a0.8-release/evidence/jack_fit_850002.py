"""Read-only check (A0.8 RC1, 2026-12-15) of the Sinelink 850002 / 81000000040 drawing against the RC1 board.

Run with KiCad's python: the board is opened read-only and never saved.
"""
import math
import sys

import hashlib
import pcbnew

BOARD = sys.argv[1]
print("PCB SHA-256", hashlib.sha256(open(BOARD, "rb").read()).hexdigest())
b = pcbnew.LoadBoard(BOARD)
mm = pcbnew.ToMM

# Sinelink 850002 drawing values (mm). Face = tab-rear-edge-to-face 8 (no tol printed) + 10.15 - 0.6.
DWG = dict(pitch=(10.15, 0.30), tab_sp=(5.00, 0.20), tab_w=(1.20, 0.10), tab_t=(0.50, 0.05),
           pin=(1.50, 0.11, 0.0), body_w=(6.40, 0.30), nose_od=(6.30, 0.20), bore=(4.60, 0.20),
           protr=(4.0, 0.30), length=(19.0, 0.50), body_len=(15.0, 0.30), recess=(2.0, 0.50))
FACE_NOM = 10.15 - 0.60 + 8.0
FACE_TOL = 0.30 + 0.05 + 0.30  # pitch tol + half tab-width tol + assumed +/-0.3 on the untoleranced 8
# JLC plated hole tolerance (finished): round +0.13/-0.08, plated slot +/-0.15 (assumption from JLC capabilities page)
HOLE_MINUS, SLOT_MINUS = 0.08, 0.15

# Edge.Cuts geometry centre-lines (the bounding box includes the 0.05 mm line width)
xs, ys_ = [], []
for d in b.GetDrawings():
    if d.GetLayer() == pcbnew.Edge_Cuts:
        for pt in (d.GetStart(), d.GetEnd()):
            xs.append(mm(pt.x)); ys_.append(mm(pt.y))
ex0, ex1, ey0, ey1 = min(xs), max(xs), min(ys_), max(ys_)
print(f"board outline x {ex0:.3f}-{ex1:.3f} y {ey0:.3f}-{ey1:.3f}")

jacks = sorted([f for f in b.GetFootprints() if "Touchproof" in f.GetFPID().GetLibItemName().wx_str()],
               key=lambda f: f.GetPosition().y)
print(f"\n{len(jacks)} jack footprints")
pins = {}
for f in jacks:
    p = f.GetPosition()
    pads = []
    for pad in f.Pads():
        pp = pad.GetPosition()
        d = pad.GetDrillSize()
        s = pad.GetSize(pcbnew.F_Cu) if hasattr(pad, "GetSize") else None
        pads.append((pad.GetNumber(), mm(pp.x), mm(pp.y), mm(d.x), mm(d.y), mm(s.x), mm(s.y)))
    pins[f.GetReference()] = (mm(p.x), mm(p.y), f.GetOrientationDegrees(), f.GetLayerName(), pads,
                              f.GetFieldText("Value") if hasattr(f, "GetFieldText") else f.GetValue())
    print(f.GetReference(), f"pin ({mm(p.x):.3f},{mm(p.y):.3f}) rot {f.GetOrientationDegrees():.1f} {f.GetLayerName()} val {f.GetValue()}")
    for pd in pads:
        print("   pad", pd)

# Pitch
ys = [pins[r][1] for r in sorted(pins, key=lambda r: pins[r][1])]
print("\nY pitches:", [round(ys[i + 1] - ys[i], 3) for i in range(len(ys) - 1)])

# ---- Tab / slot / pin fit, worst case ----
print("\n== Hole fit (worst case) ==")
pin_max = 1.50 + 0.11
hole_min = 2.10 - HOLE_MINUS
print(f"signal pin max {pin_max:.2f} in Ø2.10 drill (finished min {hole_min:.2f}): radial play min {(hole_min - pin_max) / 2:.3f}")
slot_L, slot_W = 4.20 - SLOT_MINUS, 2.10 - SLOT_MINUS
tab_L, tab_T = 1.20 + 0.10, 0.50 + 0.05
print(f"tab max {tab_L:.2f} x {tab_T:.2f} in slot min {slot_L:.2f} x {slot_W:.2f}")
r = slot_W / 2
straight = (slot_L - slot_W) / 2  # half length of straight section
# Y play available to a centred-X tab
y_play = (slot_W - tab_T) / 2
print(f"  tab Y play each side {y_play:.3f}")
# X play with tab corners inside the round end, at dy = worst Y offset
dy_spacing = (5.08 - (5.00 - 0.20)) / 2  # max per-tab Y offset from slot centre from spacing tolerance
dy_spacing2 = ((5.00 + 0.20) - 5.08) / 2
dy = max(dy_spacing, dy_spacing2)
xc = math.sqrt(max(r * r - (dy + tab_T / 2) ** 2, 0))
x_play = straight + xc - tab_L / 2
print(f"  tab spacing 5.00±0.20 vs slots 5.08: per-tab Y offset ≤ {dy:.3f}; X play each side ≈ {x_play:.3f}")
pitch_err = max(abs(10.15 + 0.30 - 10.16), abs(10.15 - 0.30 - 10.16))
print(f"  signal-to-tab 10.15±0.30 vs 10.16: X offset ≤ {pitch_err:.3f} + pin play {(hole_min - pin_max) / 2:.3f}"
      f" = {pitch_err + (hole_min - pin_max) / 2:.3f} vs X play {x_play:.3f} -> {'FITS' if pitch_err + (hole_min - pin_max) / 2 < x_play else 'INTERFERES'}")
print(f"  Y: tab offset {dy:.3f} vs Y play {y_play:.3f} -> {'FITS' if dy < y_play else 'INTERFERES'}")
# Twist about the signal pin allowed by tab Y play (both tabs move the same way at radius ~10.15)
nom_y_play = (2.10 - 0.50) / 2
for label, play in (("worst", y_play - dy + (hole_min - pin_max) / 2), ("nominal", nom_y_play + (2.10 - 1.50) / 2)):
    th = math.degrees(math.asin(play / 10.15))
    print(f"  max twist ({label}) ≈ {th:.1f}° -> face lateral swing ±{FACE_NOM * math.sin(math.radians(th)):.2f} mm,"
          f" at 30 mm from pin ±{30 * math.sin(math.radians(th)):.2f} mm")

# ---- Face vs board edge ----
print("\n== Face vs board edge ==")
for ref, (x, y, rot, layer, pads, val) in pins.items():
    d_edge = x - ex0
    print(f"{ref}: pin-to-left-edge {d_edge:.3f}; face nominal at {FACE_NOM:.2f} -> overhang {FACE_NOM - d_edge:+.2f}"
          f" (range {FACE_NOM - FACE_TOL - d_edge:+.2f} .. {FACE_NOM + FACE_TOL - d_edge:+.2f})")
    break

# ---- Housing envelope vs other objects ----
print("\n== Objects inside the worst-case housing envelope ==")
half_w = (6.40 + 0.30) / 2 + 0.15  # + placement allowance
rear = 1.65 + 0.5  # rear bend cover radius + overall-length tolerance
body_rear = 17.55 - 15.0 - 0.3 - 0.3
for ref, (x, y, rot, layer, pads, val) in pins.items():
    x_front = x - (FACE_NOM + FACE_TOL)
    hits = []
    for f in b.GetFootprints():
        if f.GetReference() == ref:
            continue
        for pad in f.Pads():
            pp = pad.GetPosition()
            px, py = mm(pp.x), mm(pp.y)
            bb = pad.GetBoundingBox()
            bx0, by0, bx1, by1 = mm(bb.GetX()), mm(bb.GetY()), mm(bb.GetRight()), mm(bb.GetBottom())
            # body block from x - body_rear back to x_front, |dy| <= half_w
            if bx1 >= x_front and bx0 <= x - body_rear and by1 >= y - half_w and by0 <= y + half_w:
                hits.append(f"{f.GetReference()}.{pad.GetNumber()} pad ({px:.2f},{py:.2f})")
            # rear cover: circle radius `rear` around the pin, only +X side
            cx = min(max(x, bx0), bx1); cy = min(max(y, by0), by1)
            if bx1 >= x and math.hypot(cx - x, cy - y) < rear:
                hits.append(f"{f.GetReference()}.{pad.GetNumber()} pad near rear cover ({px:.2f},{py:.2f})")
    vias = 0
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA":
            vx, vy = mm(t.GetPosition().x), mm(t.GetPosition().y)
            if x_front <= vx <= x - body_rear and abs(vy - y) <= half_w:
                vias += 1
    print(f"{ref}: {', '.join(hits) if hits else 'no foreign pads under housing'}; vias under body: {vias}")

# ---- Mounting holes and hex hardware vs end jacks ----
print("\n== Mounting holes / standoff hex vs jacks ==")
HEX_R = 3.475  # conservative corner radius incl 0.30 allowance (A0.7 prefab handoff)
holes = [f for f in b.GetFootprints() if f.GetReference().startswith("H")]
for h in holes:
    hx, hy = mm(h.GetPosition().x), mm(h.GetPosition().y)
    for ref, (x, y, rot, layer, pads, val) in pins.items():
        # housing rectangle (worst case) x in [x-front, x+rear], y in [y-half_w, y+half_w]
        rx0, rx1 = x - (FACE_NOM + FACE_TOL), x + rear
        ry0, ry1 = y - half_w, y + half_w
        cx = min(max(hx, rx0), rx1); cy = min(max(hy, ry0), ry1)
        d = math.hypot(hx - cx, hy - cy)
        if d < 8:
            print(f"{h.GetReference()} ({hx:.2f},{hy:.2f}) vs {ref}: housing-to-hole-centre {d:.3f}"
                  f" -> hex clearance {d - HEX_R:+.3f}")

# ---- Adjacent housing gap ----
print("\n== Adjacent housings ==")
pitch = min(ys[i + 1] - ys[i] for i in range(len(ys) - 1))
print(f"min pitch {pitch:.3f}: body gap worst {pitch - (6.40 + 0.30) - 0.30:.2f} (incl ±0.15 placement each),"
      f" nose gap worst {pitch - (6.30 + 0.20) - 0.30:.2f}")
print(f"plug grip limit with aligned jacks: < {pitch - 0.40:.2f} mm (0.40 mm total clearance, as A0.7 envelope)")

# ---- Stack clearance ----
print("\n== Stack clearance (same XY on both boards) ==")
for gap_label, gap in (("nominal 12.0", 12.0), ("min 11.8", 11.8)):
    tail = 4.0 + 0.30 - 1.6 + 0.16  # tail below a min-thickness board
    top = 6.40 + 0.30
    print(f"standoff {gap_label}: lower jack top {top:.2f} + upper tail {tail:.2f} -> clearance {gap - top - tail:.2f}")
