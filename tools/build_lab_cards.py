"""Rebuild the six blank A4 lab worksheets using Python and ReportLab. No measurements are shipped."""
from pathlib import Path
import sys

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas

PAGE_W, PAGE_H = A4
LEFT, RIGHT = 32, PAGE_W - 32
W = RIGHT - LEFT
INK, TEAL, RED = "#142E43", "#006D68", "#962D22"
EDGE, PALE, LIGHT, WHITE = "#8DA4B2", "#EBF4F5", "#F5F7F9", "#FFFFFF"
SANS, BOLD, MONO = "Helvetica", "Helvetica-Bold", "Courier"


def text(x, y, msg, size=10, face=SANS, colour=INK, width=None):
    if width is None:
        width = RIGHT - x
    length = stringWidth(msg, face, size)
    if length > width + .05:
        raise ValueError(f"{length - width:.1f} pt too wide at y={y}: {msg}")
    c.setFillColor(HexColor(colour))
    c.setFont(face, size)
    c.drawString(x, PAGE_H - y, msg)


def rect(x, top, w, height, colour=EDGE, fill=None):
    c.setLineWidth(.55)
    c.setStrokeColor(HexColor(colour))
    c.setFillColor(HexColor(fill or WHITE))
    c.rect(x, PAGE_H - top - height, w, height, fill=bool(fill), stroke=True)


def rule(x, y, end):
    c.setLineWidth(.55)
    c.setStrokeColor(HexColor(EDGE))
    c.line(x, PAGE_H - y, end, PAGE_H - y)


def fields(y, *labels):
    width = W / len(labels)
    for i, label in enumerate(labels):
        x = LEFT + i * width
        text(x, y, label, 9.5, BOLD, TEAL, width - 10)
        rule(x, y + 20, x + width - 10)


def title(page, group, name, subtitle):
    rect(LEFT, 24, 6, 48, TEAL, TEAL)
    text(LEFT + 16, 33, "NEURONIC     /     A0.8 RC3.1     /     " + group.upper(), 9.8, BOLD, TEAL)
    text(RIGHT - 45, 33, f"{page:02d} / 06", 10, MONO)
    text(LEFT + 16, 58, name, 22, BOLD)
    text(LEFT + 16, 75, subtitle, 10.1)
    fields(100, "Date / visit", "Base ID", "Expansion ID if used", "Operator / review")


def label(y, title):
    rect(LEFT, y - 14, W, 20, INK, INK)
    text(LEFT + 7, y, title, 10.6, BOLD, WHITE)


def tick(y, msg):
    rect(LEFT + 2, y - 9, 10, 10, TEAL)
    text(LEFT + 20, y, msg, 10)


def note(y, lines):
    for line in lines:
        text(LEFT + 2, y, line, 10.1)
        y += 14


def danger(y, lines):
    rect(LEFT, y, W, 15 + len(lines) * 14, RED, "#FFF3EF")
    for i, line in enumerate(lines):
        text(LEFT + 9, y + 17 + 14 * i, line, 10, BOLD if i == 0 else SANS, RED, W - 18)


def grid(y, headings, widths, rows, height=23, size=9.4):
    assert len(headings) == len(widths)
    scale = W / sum(widths)
    for i, row in enumerate([headings] + rows):
        assert len(row) == len(headings)
        x = LEFT
        for word, units in zip(row, widths):
            w = units * scale
            rect(x, y, w, height, EDGE, PALE if i == 0 else WHITE if i % 2 else LIGHT)
            text(x + 4, y + height / 2 + size * .34, word, size, BOLD if i == 0 else SANS, TEAL if i == 0 else INK, w - 7)
            x += w
        y += height


def close(source):
    rule(LEFT, 791, RIGHT)
    text(LEFT, 805, "DUMMY LOADS ONLY    /    NO PERSON OR ANIMAL    /    NO USB WHILE DOCKED", 9.3, BOLD, RED)
    text(LEFT, 820, source + "   |   Use the full procedure. A blank entry stays pending.", 8.6)
    c.showPage()


def visit():
    title(1, "Start and stop", "Daily bench card", "Print one per visit. Begin a new card after changing the setup. Record the failure before restarting.")
    fields(145, "Last confirmed step / board", "Next permitted step", "Folder / guide export")
    fields(184, "Instrument IDs + accuracy file", "Room temperature", "Software + firmware revision")
    label(232, "01   Starting state")
    tick(257, "Outputs off. Confirm the board, fitted parts, U1 state, shunts, ribbon, dummy and module program.")
    tick(279, "Use a dry insulating mat. No body connections. Guard and key in place. USB only on the bare module.")
    tick(301, "Check the output manual and cold readings again. Keep protective earth connected. See sheet 02.")
    tick(323, "Confirm the current limit per manual. Use 330 ohm, 0.5 W to check voltage and polarity only.")
    tick(345, "Restore the last verified wiring and scope settings with outputs off. Resolve every earlier STOP first.")
    fields(370, "Host setting / limit", "EEG setting / limit", "Starting state / wiring photo")
    label(419, "02   Limits during the step")
    note(445, [
        "Follow the step for which outputs are used. Normal on order is host then EEG. Normal off is EEG then host.",
        "The EEG limit is 100 mA for one board or 200 mA for a stack. The host limit is 500 mA.",
        "Quiet operation requires TP5 4.890-5.110 V, TP6 3.224-3.376 V and reference 1.2444-1.2556 V.",
        "On a board, use the specified single TP1 for all grounds. Use two probes and subtraction for a difference.",
    ])
    danger(501, [
        "STOP for heat, current limiting over 1 s, bad quiet rails, failed contacts, wrong ID, register or slot.",
        "Also stop for BIAS ringing or pinned to a rail, TP5 peak >5.25 V, TP6 peak >3.60 V or reverse >+0.25 V.",
        "Include measurement error. Switch EEG off first, then host. Keep the failed trace and investigate.",
    ])
    label(593, "03   Safe handover")
    tick(618, "Finish one complete step. Never leave a sweep running. Record any interrupted part as incomplete.")
    tick(640, "For shutdown turn the generator off, stop conversions, set IF_EN low, then turn EEG off and host off.")
    tick(662, "Move cables only after TP5 and TP6 are each below 0.1 V. Store the board and label every loose lead.")
    tick(684, "Export the guide and copy report, raw data, scope files, settings and photos outside Git. Verify copies.")
    fields(709, "TP5 / TP6 after shutdown", "Last passed step / open STOP", "Next permitted action")
    fields(750, "Raw + scope filenames", "Report + backup location", "Next visit / review")
    close("BENCH sections 1-3 and the matching build step")


def setup():
    title(2, "Lab readiness", "Supply and scope evidence", "Use the manual and all three cold checks. A high resistance alone cannot establish floating outputs.")
    fields(145, "Supply manual / isolation page", "Output IDs", "Meter ID / range")
    label(196, "01   Supplies off, leads removed, meter on resistance")
    grid(214, ["Points", "Reading + unit / OL", "Required", "Result"], [202, 125, 115, 65],
         [[pair, "", ">1 Mohm or OL", ""] for pair in ("EEG minus to host minus", "EEG minus to protective earth", "Host minus to protective earth")], 26)
    danger(330, [
        "STOP on an unclear manual, a reading at or below 1 Mohm, or unexpected continuity.",
        "Never lift protective earth or improvise a short. Confirm each current limit using the supply manual.",
        "Switch off and verify below 0.1 V before wiring or removing a load. Use BENCH section 2.",
    ])
    label(401, "02   Test A only   /   Both channels enabled, peak detect on, infinite persistence")
    fields(427, "Scope / probes / attenuation", "Memory + sample rate", "Trigger input / level")
    grid(463, ["Probe", "Pulse", "Time per div", "Height (V)", "All 10?", "Trace / settings file"],
         [55, 62, 92, 83, 68, 151], [[str(i), pulse, time, "", "", ""] for i in (1, 2)
                                       for pulse, time in (("1 us", "1 ms"), ("100 us", "20 ms"))], 25)
    note(613, [
        "In Test A, move the trigger with the probe. Each of the four heights must be 0.27-0.33 V.",
        "Every pulse must appear. Repeat the checks if memory, acquisition mode, probes or equipment change.",
        "Use the verified settings again for the peak sweeps. Without EXT TRIG, follow the two-pass instructions.",
    ])
    fields(671, "Interrupter evidence file", "Correct lead / load checks", "Test A setup released by")
    label(720, "03   Reserve enough lab time")
    note(745, [
        "The original estimate is 20 h including one setup. Four 6 h visits leave little room for repeating setup.",
        "Reserve six shorter blocks plus contingency. Verify setup each time. Do the six-channel base first.",
    ])
    close("BENCH sections 2-3, HARNESS section 4 and Test A setup steps 02-06")


def physical():
    title(3, "Mechanical evidence", "Sockets, stack and USB guard", "Unpowered checks only. Keep the real cable disconnected from a computer. Never force a plug or board.")
    fields(145, "Flatness / selected boards", "Spacer and foot part numbers", "Reference photos")
    label(192, "01   Before using the only long sockets")
    tick(217, "Dry fit both rows. A bare gauge slides freely across all 36 pins. Confirm clean outer 6 mm of each pin.")
    tick(239, "Use separate practice stock for solder trials. Hold the build if the only parts available are the final pair.")
    tick(261, "Use a contact fixture that can isolate each position. Parallel nets can conceal one bad contact.")
    fields(284, "Practice sample / result", "Fixture / method / limits", "Evidence location")
    label(333, "02   Five unpowered mating cycles   /   Repeat a full contact check every cycle")
    grid(349, ["Cycle", "J18 good / 24", "J19 good / 12", "Contact map / failures", "Review"],
         [54, 106, 106, 190, 64], [[str(i), "", "", "", ""] for i in range(1, 6)], 24)
    note(514, ["Attach per-pin results. Require 36/36 every time. A two-point stack continuity test cannot substitute."])
    fields(538, "J18 end A (mm)", "J18 end B (mm)", "J19 end A (mm)", "J19 end B (mm)")
    note(583, ["Require 11.46-12.34 mm at each location beside the sockets. Check flatness, lift and screw bottoming."])
    label(614, "03   Physical USB exclusion   /   Actual guard, L6 key, module and cable")
    tick(638, "With the module docked the unplugged USB cable cannot mate. Verify with all carrier power removed.")
    tick(660, "With the cable in the module, socket contact is blocked. Follow the paper witness test in HARNESS.")
    tick(682, "No obstruction, loose fastener or reversed fit. Confirm complete power, signal and ground disconnection.")
    danger(701, ["STOP if either exclusion test fails or contact evidence is incomplete. Keep the carrier unpowered."])
    fields(756, "V-08 result / hold", "V-09 + USB-01 result / hold", "V-10 result / hold")
    close("VERIFICATION V-08 to V-10, ASSEMBLY and HARNESS part E")


def reverse():
    title(4, "C5.2 / E8 / F3", "Reverse-voltage worksheet", "Use a fresh sheet for each test. Measure the base only. Enter signed peaks and positive uncertainty in volts.")
    fields(145, "Step / attempt", "Scope and probe IDs", "Error budget / file")
    label(191, "01   Prepare with the full guide and the recorder prompt")
    tick(215, "Use stands or a second operator. Keep both ground clips on the same TP1 of the base.")
    tick(237, "Match probe settings. Use DC coupling. Check clipping, baseline and the Math sign, probe 1 minus 2.")
    tick(259, "Measure the zero difference with both tips on TP5 as instructed. Save the settings and zero trace.")
    danger(280, [
        "Keep the host on only for the specified measurement. Before every probe move turn the EEG supply off.",
        "Check TP5 and TP6 each below 0.1 V. Never reach between boards or disturb the ribbon with power on.",
        "Full shutdown is different. Stop the source, stop conversions, IF_EN low, EEG off, host off. Verify rails.",
    ])
    label(367, "02   One switch-off capture for each ordered pair")
    grid(383, ["Probe 1", "Probe 2", "Peak", "Zero", "Corrected", "Error +", "Upper", "Result"],
         [76, 80, 57, 57, 77, 62, 58, 60],
         [["TP5", "C20 pad 1", "", "", "", "", "", ""], ["TP6", "C22 pad 1", "", "", "", "", "", ""],
          ["C42 pad 1", "TP5", "", "", "", "", "", ""]], 32)
    note(536, [
        "Corrected = measured signed peak minus signed zero. Upper = corrected peak plus remaining error.",
        "Use an uncertainty bound appropriate to both channels, probes, settings and measurement method.",
        "Enter the corrected peak and positive bound separately in the recorder. Avoid adding the bound twice.",
    ])
    danger(587, [
        "STOP for an unknown bound or any upper value above +0.25 V.",
        "Example only. A corrected +0.24 V with 0.02 V remaining uncertainty gives +0.26 V. It fails.",
    ])
    fields(658, "TP5 / C20 capture", "TP6 / C22 capture", "C42 / TP5 capture")
    fields(708, "Cause and repair if needed", "New attempt ID", "Independent review")
    fields(754, "Raw file + report", "Evidence completeness", "Next permitted step")
    close("BENCH A5, C5.2, E8, F3 and PC recorder")


def delay():
    title(5, "Firmware holds", "RUN_OK to IF_EN", "Separate from TP8-to-clock in C6. Print one per setup and load. This sheet never authorizes a live fault.")
    fields(145, "Base / stack", "Radio load / SPITEST", "Scope / firmware revision")
    note(191, [
        "Use the reviewed HARDWARE_ONLY procedure after the matching C6 or F checks. Two 10:1 probes.",
        "Carrier ribbon-side legs: CH1 RH1 at 14/8, CH2 RH10 at 14/17. Both clips to the single base TP1.",
        "Trigger CH1 falling at 1.65 V. Single shot, 500 ns/div. Measure falling 0.8 V to falling 0.8 V.",
        "Use the prescribed TP8 test through 100 ohm. Never substitute pulling RUN_OK. Save traces and LOG.",
        "Repeat at least 20 times per board setup and load. Record reported run_ok_off_ns separately.",
    ])
    grid(269, ["Run", "Scope (ns)", "Reported (ns)", "Trace and log file", "Notes / anomaly"],
         [37, 80, 96, 188, 130], [[f"{i:02d}", "", "", "", ""] for i in range(1, 21)], 18)
    fields(670, "Longest measured (ns)", "Reported longest (ns)", "Review / unresolved evidence")
    danger(714, [
        "Design goal below 2 us. Investigate missed goals or missing traces. Above 5 us escalate with evidence.",
        "The internal timer omits external paths. Keep the hardware check pending until captures are reviewed.",
    ])
    close("Firmware HARDWARE_ONLY and PROTOCOL health, BENCH C6 and F")


def health():
    title(6, "Firmware holds", "Recovery and post-E7 evidence", "Save the raw report and settings with this sheet. Record actual behavior even when an automatic test passes.")
    fields(145, "Firmware git / build / dirty", "Recorder revision", "Report and raw folder")
    label(193, "01   After each E7 pattern   /   Record the health fields in bytes except where marked")
    grid(210, ["WIFI STATUS / health", "Radio off, after return", "Continuous, after load", "Notes / file"],
         [159, 122, 129, 114], [[name, "", "", ""] for name in (
             "heap", "heap_lowest", "heap_block", "stack_sampling", "stack_connection", "edge_late_ticks (ticks)",
             "flash_writes_refused (count)", "run_ok_off_longest_ns (ns)")], 22)
    note(430, [
        "Save the reported minimums and largest block. Keep absent fields pending. Review memory margins.",
        "flash_writes_refused must be zero. Check the original packet log for faults and the restart reason.",
    ])
    label(482, "02   Separate hardware checks   /   Record IDs before and after each run")
    grid(498, ["Check", "Observed / duration", "Loss + recovery", "Trace / report"],
         [174, 135, 115, 105], [[item, "", "", ""] for item in (
             "G3 radio off / reconnect", "Actual range / rate", "Wrong credentials / recovery",
             "USB loss on bare module", "Host-first loss under F4", "Reset reason / safe restart")], 24)
    danger(686, [
        "No credentials in the report. USB tests require the detached bare module. Keep deliberate hangs pending.",
        "A watchdog test needs a separate reviewed build. No ordinary reboot or emulator run clears that item.",
    ])
    fields(756, "Outstanding holds", "Responsible reviewer", "Retest / next safe action")
    close("Firmware HARDWARE_ONLY, PROTOCOL health and BENCH E7, F, G3")


def build(target):
    global c
    c = Canvas(str(target), pagesize=A4, invariant=True, pageCompression=1)
    c.setTitle("Neuronic A0.8 RC3.1 | Bench worksheets")
    c.setAuthor("Neuronic")
    for draw in (visit, setup, physical, reverse, delay, health):
        draw()
    c.save()


if __name__ == "__main__":
    build(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "docs" / "LAB_CARDS.pdf")
