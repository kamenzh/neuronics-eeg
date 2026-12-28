"""Private RC3.1 first-build register. Transcribe reviewed evidence without controlling a board."""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
from html import escape
import json
from pathlib import Path
import subprocess

from build_manifest import ROOT, RECORD, identity, need, verify


# Dependencies describe evidence coverage, never the detailed order of bench operations.
REQUIRES = {
    "LAB": [],
    "USB": [],
    "B-IN": [],
    "B-CS": [],
    "B-A4": ["LAB","B-IN"],
    "B-A": ["B-A4"],
    "B-B": ["B-A"],
    "B-C": ["B-B","B-CS","USB"],
    "B-G": ["B-C"],
    "X-IN": [],
    "X-CS": [],
    "X-A4": ["LAB","X-IN","B-G"],
    "X-A": ["X-A4"],
    "X-D": ["X-A","X-CS"],
    "FIT": [],
    "S-E": ["X-D","FIT","B-G","USB"],
    "S-F": ["S-E"],
    "S-G": ["S-F"],
    "SAFETY": [],
}


def catalog():
    public = (ROOT / "docs/VALIDATION.md").read_text(encoding="utf-8")
    rows = [tuple(cell.strip() for cell in line.strip("|").split("|"))
            for line in public.splitlines() if line.startswith("| ") and line.split()[1] in REQUIRES]
    need([r[0] for r in rows] == list(REQUIRES) and all(len(r) == 5 for r in rows),
         "Dashboard and private register disagree.")
    return {key: (scope, title, kind) for key, scope, title, kind, _ in rows}


def checksum(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def private(folder):
    root = folder.resolve()
    need(not root.is_relative_to(ROOT) and not any((d / ".git").exists() for d in (root, *root.parents)),
         "Keep private evidence outside Git.")
    return root


def initialize(folder, base, expansion, bundle=None):
    need(base.strip() and expansion.strip() and base.strip().casefold() != expansion.strip().casefold(),
         "Reserve two distinct board labels.")
    source = identity()
    if bundle:
        verify(bundle, source)
        source = json.loads((bundle / RECORD).read_text(encoding="utf-8"))
    folder = private(folder)
    folder.mkdir(parents=True, exist_ok=False)
    (folder / "visits").mkdir()
    record = dict(base=base.strip(), expansion=expansion.strip(), source=source)
    (folder / "build.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    (folder / "attempts.jsonl").touch(exist_ok=False)
    (folder / "findings.md").write_text((ROOT / "docs/BUILD_REPORT.md").read_text(encoding="utf-8"),
                                       encoding="utf-8")


def evidence(folder, relative):
    path = (folder / relative).resolve()
    visits = folder / "visits"
    need(visits.resolve() == visits and path.is_relative_to(visits) and path.is_file() and path.stat().st_size,
         "Use a nonempty, local evidence file inside visits.")
    return path


def review_file(path):
    # The register indexes human findings. Raw captures and generated summaries belong beside them.
    need(path.suffix.lower() not in {".bin", ".html", ".json", ".jsonl", ".csv", ".tsv"},
         "Use the reviewed decision or visit note. Keep machine output as supporting evidence.")
    if path.suffix.lower() in {".txt", ".md"}:
        text = path.read_text(encoding="utf-8-sig").strip()
        need(text and not text.startswith(("{", "[", "<!doctype")) and
             not any(flag in text for flag in ("SYNTHETIC ·", "SIMULATED data present", "Blank template ·")),
             "Expected a completed visit note, not practice output or an empty form.")
    return checksum(path)


def read_log(folder):
    info = folder / "build.json"
    register = json.loads(info.read_text(encoding="utf-8"))
    need(register["source"]["design"] == "A0.8 RC3.1", "Unexpected revision.")
    log = folder / "attempts.jsonl"
    need(all(p.resolve() == p and p.is_file() for p in (info, log)), "Keep the original register files together.")
    entries = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
    binding = checksum(info)
    for row in entries:
        need(row["build"] == binding, "Identity changed. Restore the original and separate other board pairs.")
        need(row["id"] in REQUIRES and row["id"] != "SAFETY" and row["result"] in ("PASS", "FAIL", "MEASURED"),
             "Unexpected entry.")
        need(all(str(row[k]).strip() for k in ("date", "note", "reviewer", "file")), "Incomplete entry.")
        need(row["sha256"] == review_file(evidence(folder, row["file"])),
             f"Evidence changed for {row['id']}. Preserve both copies and review.")
    return register, entries


def coverage(entries):
    latest = {row["id"]: (i, row["result"]) for i, row in enumerate(entries)}
    states = {}
    for key, deps in REQUIRES.items():
        i, result = latest.get(key, (-1, "PENDING"))
        if result == "PASS":
            missing = [d for d in deps if states[d] != "PASS" or latest[d][0] >= i]
            if missing:
                result = "REVIEW · " + ", ".join(missing)
        states[key] = result
    return states


def add(folder, key, result, filename, reviewer, note):
    _, entries = read_log(folder)
    need(key in REQUIRES and key != "SAFETY", "Whole-system safety is outside this register.")
    need(result in ("PASS", "FAIL", "MEASURED") and reviewer.strip() and note.strip(), "Incomplete record.")
    need(not (key.endswith("-CS") and result == "MEASURED"), "A written decision is required for startup.")
    path = evidence(folder, filename)
    name = path.relative_to(folder).as_posix()
    row = dict(id=key, result=result, file=name, sha256=review_file(path), reviewer=reviewer, note=note,
               date=datetime.now().astimezone().isoformat(timespec="seconds"), build=checksum(folder / "build.json"))
    need(not any(old["id"] == key and old["sha256"] == row["sha256"] for old in entries),
         "Already recorded for this item. Preserve a new attempt separately.")
    if key in {"B-A4", "X-A4", "B-A", "X-A"}:
        need(not any(old["id"][1:] == key[1:] and old["sha256"] == row["sha256"] for old in entries),
             "Use independent Test A records for the two boards.")
    with (folder / "attempts.jsonl").open("a", encoding="utf-8", newline="\n") as out:
        out.write(json.dumps(row) + "\n")


def report(folder):
    register, entries = read_log(folder)
    states = coverage(entries)
    rows = []
    for key, (scope, title, kind) in catalog().items():
        value = states[key]
        cls = "warn" if value == "FAIL" or value.startswith("REVIEW") else value.lower()
        rows.append(f'<tr><td>{key}</td><td>{escape(scope)}</td><td>{escape(title)}</td>'
                    f'<td>{escape(kind)}</td><td class="{cls}">{escape(value)}</td></tr>')
    history = []
    for i, row in enumerate(entries, 1):
        history.append(f'<article><b>{i} · {row["id"]} · {row["result"]}</b> · {escape(row["date"])}'
                       f' · {escape(row["reviewer"])}<p>{escape(row["note"])}</p>'
                       f'<small>{escape(row["file"])}<br>SHA-256 · {escape(row["sha256"])}</small></article>')
    src = register["source"]
    assets = "Five release files indexed" if "files_sha256" in src else "Sources only · binary identity pending"
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>RC3.1 · Private first build</title><style>
*{{box-sizing:border-box}}body{{margin:0 auto;padding:24px;max-width:1080px;color:#14353d;
font:16px/1.45 system-ui;overflow-wrap:anywhere}}h1,h2{{line-height:1.12}}header{{border-top:6px solid #00665c}}
strong{{color:#00665c}}aside,.warn{{background:#fff1df;color:#722e0e}}aside,article{{padding:14px}}
section{{overflow:auto}}table{{width:100%;border-collapse:collapse;font-size:.92em}}th,td{{padding:8px;
text-align:left;border-bottom:1px solid #c8d6d6}}th{{background:#e5efee}}td:last-child{{font-weight:bold}}
.pending{{color:#546774}}.pass{{background:#e4f2ee}}.measured{{background:#e2eefc}}
article{{border-left:3px solid #14776c;margin-bottom:12px;background:#f4f8f7}}
@media(max-width:680px){{body{{padding:14px}}thead{{display:none}}tr{{display:block;border-top:1px solid #aec5c4;
padding:10px 0}}td{{display:inline-block;border:0;padding:4px}}td:nth-child(3){{display:block}}td:nth-child(4)::before{{content:"Preparation · "}}
td:last-child{{display:block}}td:last-child::before{{content:"Outcome · "}}}}
@media print{{body{{font:10pt/1.25 Arial;padding:0}}section{{overflow:visible}}td,th{{padding:4px}}
tr,article{{break-inside:avoid}}h2{{break-after:avoid}}}}
</style><body><header><p><strong>NEURONIC / PRIVATE · RC3.1</strong></p><h1>First hardware validation</h1>
<p>Reserved IDs · Base {escape(register['base'])} · Expansion {escape(register['expansion'])}</p></header>
<aside><b>Dummy sources only. Keep people and animals disconnected.</b> Use the full assembly and bench instructions.
Before U1, require the written startup decision and full Test A including A4 for that board, plus Test B on the base.
Confirm the visit setup and all previous prerequisites. A snapshot grants no permission to proceed.</aside>
<h2>Evidence by board</h2><p>{len(entries)} logged entries · {list(states.values()).count("PENDING")} pending ·
{sum(x == "FAIL" or x.startswith("REVIEW") for x in states.values())} failed or flagged for review</p>
<p>The last column transcribes human decisions. REVIEW marks missing or newer prerequisites.
Check the originals and prior failures. Never repeat an empty-board test after installing U1.</p>
<section><table><thead><tr><th>ID</th><th>Scope</th><th>Review item</th><th>Before delivery</th>
<th>Recorded outcome</th></tr></thead><tbody>{''.join(rows)}</tbody></table></section>
<h2>Build identity</h2><p>{assets} · {escape(src['esp_idf'])} · firmware {escape(src['firmware_git'])}
<br>Source commit · {escape(src['commit'])}<br>PCB SHA-256 · {escape(src['pcb_sha256'])}
<br>Register SHA-256 · {checksum(folder / "build.json")}<br>Attempt log SHA-256 · {checksum(folder / "attempts.jsonl")}</p>
<h2>Attempt history</h2>{''.join(history) or '<p>No observations entered.</p>'}
<p>Keep findings.md, capture originals and the checked backup with the register. Never publish this report.</p>
</body></html>"""


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cmd = cli.add_subparsers(dest="action", required=True)
    init = cmd.add_parser("init", help="reserve labels and open a new register outside Git")
    init.add_argument("folder", type=Path)
    init.add_argument("--base", required=True)
    init.add_argument("--expansion", required=True)
    init.add_argument("--bundle", type=Path, help="directory with checked ESP32 release files")
    log = cmd.add_parser("record", help="append one manually reviewed decision from an actual visit")
    log.add_argument("folder", type=Path)
    log.add_argument("key", choices=list(REQUIRES)[:-1])
    log.add_argument("result", choices=("MEASURED", "PASS", "FAIL"))
    log.add_argument("--file", required=True, help="new reviewed record inside visits, relative to register")
    log.add_argument("--reviewer", required=True)
    log.add_argument("--note", required=True, help="visit ID, conditions and findings or corrections")
    view = cmd.add_parser("report", help="check the evidence files and save a new private dashboard")
    view.add_argument("folder", type=Path)
    view.add_argument("--out", type=Path, required=True)
    args = cli.parse_args(argv)
    try:
        folder = private(args.folder)
        if args.action == "init":
            initialize(folder, args.base, args.expansion, args.bundle)
        elif args.action == "record":
            add(folder, args.key, args.result, args.file, args.reviewer, args.note)
        else:
            out = private(args.out)
            need(out.suffix.lower() == ".html", "Choose a new .html file outside Git.")
            page = report(folder)
            with out.open("x", encoding="utf-8") as file:
                file.write(page)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.CalledProcessError) as error:
        cli.error(str(error))


if __name__ == "__main__":
    main()
