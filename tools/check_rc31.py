#!/usr/bin/env python3
"""Read-only checks on the public RC3.1 files. No private guide generator or KiCad is needed."""

from __future__ import annotations

import argparse
import csv
from functools import lru_cache
import hashlib
import html
import io
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit
import zipfile

ROOT = Path(__file__).resolve().parents[1]
HW = ROOT / "hardware-a0.8"
sys.path.insert(0, str(HW / "tools"))
from interface_record_a08 import instruction_matches, mechanics_match, release_path  # noqa: E402

MANIFEST = "315d95b3f1b3caf0be698e4008ea908cdf5326bae1a1cfc686222b26fc37e3b0"
ORDER = "c76ffd67cea6ecd7bd49c536ffac586f8062190922e51d09be7cc5cd3492c330"
GUARD = "89bb47e8f475bf98ae70b6ebc66c6976d5130fe1074bc7e515231b4030ce07b0"
PCB = "cc795d9a6389738389ecd7b0104839cd12cadcba756ae59caafa39eb8fb63e03"


def need(ok, explanation):
    if not ok:
        raise ValueError(explanation)


def digest(path, *, lf=False):
    data = path.read_bytes()
    return hashlib.sha256(data.replace(b"\r\n", b"\n") if lf else data).hexdigest()


def check_mounting(text):
    rows = list(csv.DictReader(io.StringIO(text)))

    def part(code):
        found = [r for r in rows if r["Order code"] == code]
        need(len(found) == 1, f"Expected exactly one {code} row")
        return found[0]

    guard = part("usb_guard.stl")
    need(not guard["Also possible"].strip() and "3D print" in guard["Item"]
         and "L6 key" in guard["Note"] and "both directions" in guard["Note"], "USB exclusion changed")
    foot, spacer = part("971100324"), part("971120354")
    need("6 mm stud" in foot["Item"] and not foot["Also possible"].strip()
         and "971120324 (6 mm stud" in spacer["Also possible"]
         and not any("971100354" in r[k] for r in rows for k in ("Order code", "Also possible")),
         "Stack mounting choices changed")


def release():
    folder = HW / "fabrication/A0.8"
    source = folder / "manifest.json"
    need(digest(source, lf=True) == MANIFEST, "Historical fabrication manifest changed")
    m = json.loads(source.read_text(encoding="utf-8"))
    need(m["pcb_exact_sha256"] == digest(HW / "kicad/neuronic_a08.kicad_pcb") == PCB, "PCB bytes changed")
    need(len(m["source_sha256"]) == 51, "Expected 51 release inputs")
    for name, value in m["source_sha256"].items():
        need(digest(ROOT / release_path(name), lf=True) == value, f"Release input changed: {name}")
    need(instruction_matches(ROOT), "Only the reviewed HOST supply and printed guard instructions may differ")
    need(mechanics_match(ROOT), "Active mechanical inputs differ from the reviewed drawings")
    check_mounting((HW / "bom/extras-a08.csv").read_text(encoding="utf-8-sig"))
    need(digest(HW / "harness/usb_guard.stl") == GUARD, "Guard geometry changed")
    order = HW / "fabrication/order/Neuronic-A0.8-RC3.1-brain-print-bare-board.zip"
    need(digest(order) == ORDER, "Order archive changed")
    with zipfile.ZipFile(order) as z:
        need(len(z.namelist()) == 12 and z.testzip() is None, "Damaged order archive")
    for name, value in m["archives"].items():
        path = folder / name
        need(digest(path) == value, f"Archive changed: {name}")
        expected = m["assembly_files" if "hand-assembly" in name else "cam_files"]
        with zipfile.ZipFile(path) as z:
            need(sorted(z.namelist()) == sorted(expected), f"Wrong inventory or duplicate in {name}")
            for item, wanted in expected.items():
                need(hashlib.sha256(z.read(item)).hexdigest() == wanted, f"Mismatch: {name}/{item}")
    print("Release: 51 inputs, active mechanical, supply and USB guard records, PCB and three archives verified")


def check_paper(rows, sections):
    """Match every worksheet entry to its actual probe pair and limits in the public instructions."""
    grouped = {f"carrier-rh ({i} of 12)" for i in range(1, 13)}
    need(grouped <= {row["Reading"] for row in rows}, "Missing individual carrier resistor")
    levels = (("7.6 V", "58 ms", "131 ms"), ("8 V", "62 ms", "145 ms"),
              ("8.4 V", "67 ms", "160 ms"), ("9 V", "74 ms", "188 ms"))
    for row in rows:
        key = "carrier-rh" if row["Reading"] in grouped else row["Reading"]
        body = sections[row["Step"]]
        matching = [line for line in body.splitlines() if line.startswith(f"| `{key}` |")]
        need(len(matching) == 1, f"{key}: expected one table entry")
        cells = [cell.strip().split("<br>")[0].replace("`", "") for cell in matching[0].strip("|").split("|")]
        red, black, low, high = (row[k] for k in ("Red (+)", "Black (-)", "Good from", "Good to"))
        if key in ("base-A3-rise", "expansion-A3-rise"):
            for level, lower, upper in levels:
                need(f"| {level} | {lower} | {upper} |" in body and f"{level}: {lower} to {upper}" in low,
                     f"{key}: missing rise limits at {level}")
            low = high = "see the lines below"
        if row["Kind"] == "yes or no":
            expected = [key, f"{red}: {black}".rstrip(": "), low, ""]
        else:
            expected = [key, red, black, low, high, ""]
        need(cells == expected, f"{key}: different probes or limits in CSV and Markdown")


def check_supplies(sections, needs, says):
    """Match the isolated resistor check to BENCH section 2, before a PCB is connected."""
    outputs = {
        "carrier-37": 500, "base-C1-08": 500, "stack-1-05": 500,
        "test-a-06": 100, "base-A2-01": 100, "expansion-A2-01": 100,
        "base-B1-01": 100, "base-C1-09": 100, "expansion-D2-01": 100, "stack-1-04": 200,
    }
    for step, limit in outputs.items():
        name = "host" if limit == 500 else "EEG"
        needs(step, "test-a-02", "test-a-03")
        if limit == 500 or step == "test-a-06":
            says(step, f"**Power on:** {name.upper()} 8.5 V, limit {limit} mA")
        else:
            says(step, f"**Resistor only.** Check the separate EEG output at 8.5 V, limit {limit} mA.",
                 "Keep the board disconnected for this check.", "Switch off and verify below 0.1 V before wiring.")
        steps = [line[6:] for line in sections[step].splitlines() if line.startswith("- [ ] ")]
        start = f"Switch the {name} supply off."
        expected = [start, "Check for less than 0.1 V at the output.", "Unplug all leads from this output.",
                    f"Set the limit to {limit} mA by the supply manual.", "Check the limit as the manual says.",
                    "Stop if you cannot check it. Never join plus to minus.", "Set 8.5 V.",
                    "Check the output is off and below 0.1 V.", "Clip 330 ohm, 0.5 W across this output only.",
                    "Switch only this output on.", "Measure on the resistor, red on plus: +8.5 V. Sign and voltage only.",
                    "Wrong reading: switch off at once (STOP)."]
        if step.endswith("-A2-01"):
            expected.append("Turn the voltage to 0 V.")
        expected += ["Switch the output off.", "Check below 0.1 V across the resistor.", "Take the resistor off when cool."]
        need(start in steps, f"{step}: supply must start off")
        index = steps.index(start)
        need(steps[index:index + len(expected)] == expected, f"{step}: incorrect supply limit or resistor sequence")
        need(not re.search(r"Join (?:its|the) two leads|Separate the leads", sections[step], re.I),
             f"{step}: supply leads joined")
        if limit == 500:
            later = steps[index + len(expected):]
            need(later[0].startswith("Push the 330 ohm resistor into ") and "L1 and L2" in later[0],
                 f"{step}: load the empty sockets before switching on")
            off = "Wait for the second reading." if step == "carrier-37" else "Wait until L1 is below 0.1 V."
            need(later[-3:] == [off, "Take the resistor out.", "Unplug the host lead."],
                 f"{step}: check the carrier output before removing the load")


def check_guide(pages, csv_text):
    """Independent expectations taken from the bench plan, including both ADC installation paths."""
    sections, deps, paths = {}, {}, {}
    for page, text in pages.items():
        for name, part in re.findall(r'<a id="([^"]+)"></a>(.*?)(?=<a id="|\Z)', text, re.S):
            need(name not in sections, f"Duplicate step anchor {name}")
            sections[name], paths[name] = part, page
            deps[name] = {dep for line in part.splitlines() if "These steps must be done and good:" in line
                          for dep in re.findall(r"\]\([^)]*#([\w.-]+)\)", line)}

    def needs(step, *previous):
        missing = set(previous) - deps.get(step, set())
        need(step in sections and not missing, f"{step} lacks prerequisites {sorted(missing)}")

    def says(step, *phrases):
        for phrase in phrases:
            need(phrase in sections.get(step, ""), f"{step} lacks {phrase!r}")

    needs("test-a-03", "test-a-02")
    needs("test-a-04", "tool-06", "tool-07")
    needs("test-a-04b", "test-a-04")
    needs("test-a-05", "test-a-04b")
    needs("test-a-06", "tool-03", "tool-05", "test-a-03", "test-a-05")
    says("test-a-02", "The manual says that the outputs float, or that they are isolated.")
    says("test-a-03", "Never remove protective earth")
    says("test-a-05", "Every pulse appears, each time, with both settings.", "Save four pictures with the settings.")
    says("tool-04", "Diode test, red on the plug, black on the clip", "The other way round: open",
         "The black wire reads below 1 ohm")
    need("On each visit repeat the table, supplies, scope and interrupter checks before Test A."
         in pages["09a-test-a-setup.md"], "Test A setup must be repeated each visit")
    check_supplies(sections, needs, says)
    says("prep-06", "Plan six visits of six hours for Test A")
    says("check-parts-05", "Never use `971100354`", "6 mm studs on `971120324` or 8 mm studs on `971120354`",
         "The 10 mm feet must have 6 mm studs.")
    says("base-6.3-01", "Use a separate long socket for practice")
    for board in ("base", "expansion"):
        says(f"{board}-A2-01", "On each visit repeat this supply check with no board on the output")
        says(f"{board}-4.1-01", "R86 pulls CS high", "Keep the bag closed until a qualified reviewer clears this in writing")
    for step in ("expansion-6.3-03", "stack-1-02"):
        says(step, "All four studs must enter before the pins touch")
    rows = list(csv.DictReader(io.StringIO(csv_text)))
    table = {r["Reading"]: r for r in rows}
    need(len(rows) == len(table), "Duplicate reading ID")
    for row in rows:
        need(not row["I read"] and not row["Date"], "Recorded measurements in the public worksheet")
        need(paths.get(row["Step"]) == row["Page"], f"Missing or misplaced step for {row['Reading']}")

    check_paper(rows, sections)

    def reading(name, step, low, high, red=None):
        row = table.get(name, {})
        need((row.get("Step"), row.get("Good from"), row.get("Good to")) == (step, low, high),
             f"{name}: incorrect or missing reading, step or limits")
        need(red is None or row["Red (+)"] == red, f"{name}: wrong measurement point")

    for name, step in (("host-5v", "carrier-37"), ("C1-host-5v", "base-C1-08"), ("stack-1-host-5v", "stack-1-05")):
        reading(name, step, "4.75 V", "5.25 V", "socket L1")
        need(table[name]["Black (-)"] == "socket L2", f"{name}: wrong host return")
    reading("host-5v-off", "carrier-37", "no lower limit", "less than 0.1 V", "socket L1")
    need(table["host-5v-off"]["Black (-)"] == "socket L2", "Wrong host return after switch-off")
    for contact in ("plus", "minus"):
        reading(f"eeg-lead-{contact}", "cable-01", "no lower limit", "less than 1 ohm")
    reading("eeg-lead-open", "cable-01", "open: the meter shows no value", "")
    for pair in ("minus-minus", "minus-earth-eeg", "minus-earth-host"):
        reading(f"supply-{pair}", "test-a-03", "more than 1 Mohm", "open (OL)")
    for tip, probe in ((5, 1), (6, 2)):
        for width, setting in ((1, 1), (100, 20)):
            reading(f"scope-{width}us-tp{tip}", "test-a-05", "0.27 V", "0.33 V",
                    f"tip of probe {probe}, {width} us at {setting} ms per division")

    sequence = ("A2-01 A2-02 A2-03 A3-01 A3-02 A3-03 A3-04 A4-01 A4-02 A4-03 A4-04 A4-04b "
                "A4-05 A4-06 A4-07 A4-07b A4-08 A4-09 A4-10 A4-11 A4-12 A5-01 A5-01b A5-02 A6-01 A6-02").split()
    for board, lead, cold, first, before_chip in (
        ("base", "cable-01", "1.5-06", "A1-02", ("base-B7-01",)),
        ("expansion", "tool-04", "1.5-03", "A1-01", ("expansion-9a-01", "expansion-3.7-03")),
    ):
        needs(f"{board}-A2-01", f"{board}-{cold}", f"{board}-{first}", lead, "test-a-03", "test-a-06")
        # BENCH A4.8 simulates an expansion coming into contact with the powered base.
        chain = sequence if board == "base" else [s for s in sequence if s != "A4-12"]
        for a, b in zip(chain, chain[1:]):
            needs(f"{board}-{b}", f"{board}-{a}")
        needs(f"{board}-4.1-01", f"{board}-A5-02", f"{board}-A6-02", "practice-08", "practice-12", *before_chip)
        for sweep, supply in enumerate(("80", "85", "90", "80L", "85L", "90L"), 5):
            for rail, pin, low, high in ((5, "TP5", "4.890 V", "5.25 V"), (3, "TP6", "3.224 V", "3.60 V")):
                reading(f"{board}-A4-peak{rail}-{supply}", f"{board}-A4-{sweep:02}", low, high, pin)
    need(len(rows) == 449, f"{len(rows)} paper entries, expected 438 readings including a 12-resistor group")
    return len(rows)


def check_printed_rows(csv_text, pages):
    """Match the printed rows to the same checked CSV in order, ignoring line wraps."""
    sheet = "".join("".join(page.split()) for page in pages)
    columns = ("Step", "Reading", "Red (+)", "Black (-)", "Good from", "Good to")
    offset = 0
    for row in csv.DictReader(io.StringIO(csv_text)):
        text = "".join("".join(row[k].split()) for k in columns)
        index = sheet.find(text, offset)
        need(index >= 0, f"{row['Reading']}: printed row missing, changed or out of order")
        offset = index + len(text)


def check_printed(csv_text):
    import pymupdf

    with pymupdf.open(ROOT / "build/record/record-sheet.pdf") as sheet:
        check_printed_rows(csv_text, (p.get_text() for p in sheet))
    expected = [
        ("Daily bench card", "330 ohm, 0.5 W", "TP5 peak >5.25 V", "TP6 peak >3.60 V"),
        ("Supply and scope evidence", "0.27-0.33 V", "100 us", ">1 Mohm or OL"),
        ("Sockets, stack and USB guard", "11.46-12.34 mm", "36/36", "L6 key"),
        ("Reverse-voltage worksheet", "TP5 and TP6 each below 0.1 V", "above +0.25 V"),
        ("RUN_OK to IF_EN", "at least 20 times", "run_ok_off_ns"),
        ("Recovery and post-E7 evidence", "flash_writes_refused", "run_ok_off_longest_ns"),
    ]
    with pymupdf.open(ROOT / "docs/LAB_CARDS.pdf") as cards:
        need(len(cards) == len(expected), "Wrong number of lab worksheets")
        for i, phrases in enumerate(expected):
            page = " ".join(cards[i].get_text().split())
            for phrase in (*phrases, "DUMMY LOADS ONLY", "NO PERSON OR ANIMAL", "NO USB WHILE DOCKED"):
                need(phrase in page, f"Worksheet {i + 1} lacks {phrase}")
    print("Print: every CSV reading, probe and limit appears in order, six lab cards checked")


def guide_inputs():
    root = ROOT / "build"
    return ({p.name: p.read_text(encoding="utf-8") for p in root.glob("*.md")},
            (root / "record/readings.csv").read_text(encoding="utf-8-sig"))


@lru_cache(None)
def anchors(document):
    text = document.read_text(encoding="utf-8")
    ids = set(re.findall(r'<a\s+(?:name|id)="([^"]+)"', text))
    for title in re.findall(r"^#+[ \t]+(.+)$", text, re.M):
        title = re.sub(r"\[(.*?)\]\([^)]*\)", r"\1", title)
        ids.add(re.sub(r"[^\w -]", "", title.strip().lower()).replace(" ", "-"))
    return ids


def links():
    docs = [ROOT / p for p in ("README.md", "AGENTS.md", "docs/CONTEXT.md", "docs/STATUS.md", "docs/DECISIONS.md",
                                "docs/FIRST_BUILD.md", "docs/ADC_STARTUP.md", "docs/VALIDATION.md", "docs/BUILD_REPORT.md",
                                "docs/README.md", "docs/START_HERE.md", "experiments/README.md", "data/README.md",
                                "ml/README.md", "software/README.md", "firmware/neuronic_s3/README.md",
                                "firmware/neuronic_s3/test_host/adversary/README.md")]
    docs += list((ROOT / "build").rglob("*.md")) + list(HW.glob("*.md")) + list((HW / "harness").glob("*.md"))
    checked, broken = set(), []
    for doc in docs:
        text = re.sub(r"```.*?```", "", doc.read_text(encoding="utf-8"), flags=re.S)
        for url in re.findall(r"\]\(([^)\n]+)\)|(?:href|src)=\"([^\"]+)\"", text):
            raw = html.unescape(url[0] or url[1])
            target = urlsplit(raw)
            if target.scheme in ("https", "http", "mailto"):
                continue
            path = (doc.parent / unquote(target.path)).resolve() if target.path else doc
            key = path, unquote(target.fragment)
            if key in checked:
                continue
            checked.add(key)
            if (not path.is_relative_to(ROOT) or not path.exists()
                    or (key[1] and path.suffix == ".md" and key[1].lower() not in {a.lower() for a in anchors(path)})):
                broken.append(f"{doc.relative_to(ROOT)} -> {raw}")
    need(not broken, "Missing local links:\n" + "\n".join(broken[:25]))
    print(f"Links: {len(checked)} local targets in {len(docs)} current documents")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="also check printed worksheets with PyMuPDF")
    options = parser.parse_args()
    release()
    links()
    pages, csv_text = guide_inputs()
    count = check_guide(pages, csv_text)
    if options.pdf:
        check_printed(csv_text)
    print(f"Assembly: both Test A and U1 paths, cable, isolation, scope and sweeps, {count} paper entries")
