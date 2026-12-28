"""Read-only, printable view of one local bench report or finalized recorder epoch."""
from __future__ import annotations

import argparse
from collections import Counter
import html
import json
from itertools import islice
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "software"))
from neuronic_recorder import bench, proto4 as p  # noqa: E402
from neuronic_recorder.offline import Epoch, require, sha256  # noqa: E402


def esc(value):
    return html.escape("—" if value is None else str(value))


def table(headers, rows):
    heads = "".join(f"<th>{esc(h)}</th>" for h in headers)
    labels = [f' data-label="{esc(h)}"' if len(headers) > 2 else "" for h in headers]
    body = "".join("<tr>" + "".join(f"<td{attr}>{esc(v)}</td>" for attr, v in zip(labels, row, strict=True))
                   + "</tr>" for row in rows)
    kind = ' class="wide"' if len(headers) > 2 else ""
    return f"<div><table{kind}><thead><tr>{heads}</tr></thead><tbody>{body}</tbody></table></div>"


def page(title, note, content, digest):
    source = f"Input JSON SHA-256 · {esc(digest)}<br>" if digest else ""
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>{esc(title)}</title>
<style>
*{{box-sizing:border-box}} body{{max-width:1080px;margin:auto;padding:20px;font:16px/1.45 system-ui;color:#11343e}}
h1,h2,h3{{line-height:1.2}} h2{{margin:1.3em 0 .4em}} h3{{margin-bottom:.25em}}
p,td,footer{{overflow-wrap:anywhere}} aside{{padding:14px;background:#fff2da;border-left:5px solid #ae4c15}}
div{{overflow:auto}}table{{border-collapse:collapse;width:100%;font-size:.92em}}th,td{{text-align:left;
vertical-align:top;padding:7px;border-bottom:1px solid #bacfcd}}th{{background:#daeeee}}
tr:nth-child(even){{background:#f0f7f5}} footer{{margin-top:22px;font-size:.85em}}
figure{{margin:10px 0;break-inside:avoid}}svg{{width:100%;height:auto}}
@media screen and (max-width:680px){{
body{{padding:14px}}.wide,.wide tbody{{display:block}}.wide thead{{position:absolute;clip-path:inset(100%);width:1px}}
.wide tr{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));border-top:2px solid #78aaa6}}
.wide td{{font-variant-numeric:tabular-nums;padding:6px 9px}}.wide td::before{{display:block;content:attr(data-label);
font-size:.87em;color:#3c626a}}.wide td:first-child,.wide td:nth-child(4):nth-last-child(5){{grid-column:1/-1;
background:#daeeee;font-weight:bold}}.wide td:first-child::before,.wide td:nth-child(4):nth-last-child(5)::before{{
display:inline;margin-right:.65em}}figure{{overflow-x:auto}}svg{{min-width:630px}}}}
@media print{{body{{padding:0;font:10pt/1.25 Arial}}th,td{{padding:4px}}div{{overflow:visible}}
tr,h2,h3{{break-inside:avoid}}h2,h3{{break-after:avoid}}}}
</style>
<body><b>NEURONIC / PRIVATE BENCH REVIEW</b><h1>{esc(title)}</h1>
<aside>{esc(note)} Dummy loads only. This summary cannot authorize a build or a powered test.</aside>
{content}<footer>{source}Keep the original report, raw data, setup record and captures together.
No overall hardware verdict is assigned here.</footer></body></html>"""


def measurements(path: Path):
    """Reuse the recorder's own step order and verdict rules, including unfinished steps."""
    digest = sha256(path)
    state = json.loads(path.read_text(encoding="utf-8"))
    require(sha256(path) == digest, "The report changed while reading it.")
    require(state["bench_plan_sha256"] == bench.BENCH_SHA256, "Different bench plan. Use its matching tools.")
    setup = state["setup"]
    require(setup in ("base", "stack") and state["board"].strip(), "Missing board or setup.")
    steps = {(s.id if len(s.setups) == 1 else f"{s.id} ({setup})"): s for s in bench.STEPS if setup in s.setups}
    require(state["steps"].keys() <= steps.keys(), "Unknown step for this setup.")
    results, details = [], []
    simulated = False
    for name, step in steps.items():
        record = state["steps"].get(name)
        if record is None:
            results.append((name, step.title, bench.NOT_DONE, ""))
            continue
        required = [part for part, _ in step.parts_for(setup)]
        require(record["all_parts"] == required and record["parts"].keys() <= set(required),
                f"{name} has a different parts list.")
        notes = []
        if record.get("shutdown_unconfirmed"):
            notes.append("STOP · shutdown unconfirmed")
        if record.get("stale"):
            notes.append("Stale · " + str(record["stale"]))
        if bench.firmware_changed(record):
            notes.append("Firmware changed during the step")
        prior = record["old_attempts"]
        if prior:
            simulated |= any(part.get("synthetic") for a in prior for part in a["parts"].values())
            notes.append("Previous attempts · " + ", ".join(a["verdict"] for a in prior))
        for part in required:
            if part not in record["parts"]:
                notes.append("Pending · " + part)
                continue
            item = record["parts"][part]
            flags = [c["verdict"] for c in item["checks"]]
            require(set(flags) <= {bench.NOT_DONE, bench.FAIL, bench.PASS, bench.INVALID, bench.SIMULATED}
                    and type(item["synthetic"]) is bool and item["verdict"] == bench.overall(flags)
                    and not (item["synthetic"] and bench.PASS in flags), f"Invalid verdict in {name}")
            simulated |= item["synthetic"] or bench.SIMULATED in flags
            details.append(f"<h3>{esc(name)} · {esc(part)} · {esc(item['verdict'])}</h3>"
                           f"<p>{esc(item['date'])} · visit {esc(item['context']['visit_id'])} · "
                           f"firmware {esc(item['git'])} · build {esc(item['build'])} · dirty {esc(item['dirty'])}</p>")
            details.append(table(["Check", "Reading", "Unit", "Limit", "Source", "Result", "Note"],
                                 ([c[k] for k in ("what", "value", "unit", "limit", "source", "verdict", "note")]
                                  for c in item["checks"])))
        results.append((name, step.title, bench.step_verdict(record), " · ".join(notes)))
    note = "SIMULATED data present." if simulated else "Recorded outcomes only. Physical provenance is unverified."
    content = f"<p>Setup · {esc(setup)} · IDs {esc(state['serials'])}</p>"
    content += table(["Step", "Test", "Recorded result", "Attention"], results)
    content += "<h2>Conditions</h2>" + table(["Field", "Recorded value"], state["conditions"].items())
    return page(f"Bench record · {state['board']}", note, content + "".join(details), digest)


def spectrum(samples):
    """One-sided PSD of two-second, mean-removed blocks. No padding or interpolation."""
    x = np.asarray(samples, dtype=float)
    window = np.hanning(2 * p.SPS)
    power = np.abs(np.fft.rfft((x - x.mean(axis=0)) * window[:, None], axis=0)) ** 2
    power[1:-1] *= 2
    return power / (p.SPS * np.sum(window ** 2))


def spectra_plot(psd, unit):
    # Shared vertical scale, 0.5 Hz per bin. Display 1–60 Hz and mark 50 Hz.
    view = np.sqrt(psd[2:121])
    top = float(view.max())
    lines = []
    for i, series in enumerate(view.T):
        y = 55 + i * 49
        points = " ".join(f"{70 + j * 6},{y - v * 40 / (top or 1):.2f}" for j, v in enumerate(series))
        lines.append(f'<text x="0" y="{y - 10}">CH{i + 1}</text>'
                     f'<path d="M70 {y}h708" stroke="#bfd3cc"/>'
                     f'<polyline points="{points}" stroke="#086958" stroke-width="2" fill="none"/>')
    height = len(lines) * 49 + 40
    return (f'<figure><figcaption>Amplitude density · 1–60 Hz · shared maximum {top:.4g} {unit}/√Hz'
            f' · orange line at 50 Hz</figcaption><svg viewBox="0 0 810 {height}" role="img" '
            f'aria-label="Channel amplitude spectra with common scale"><path d="M658 8v{height - 37}" '
            f'stroke="#c8652c" stroke-dasharray="4 3"/>{"".join(lines)}'
            + "".join(f'<text x="{70 + (f - 1) * 12}" y="{height - 3}">{f}</text>' for f in (1, 10, 20, 30, 40, 50, 60))
            + "</svg></figure>")


class Timing:
    """Summarize DRDY ticks in one pass. Never form a period across a gap."""

    def __init__(self, boards):
        self.periods = {b: Counter() for b in boards}
        self.previous = None
        self.max_skew = None
        self.gapped = False

    def add(self, sample):
        if len(sample.ticks) == 2:
            skew = abs(sample.ticks[0] - sample.ticks[1])
            self.max_skew = max(self.max_skew or 0, skew)
        if self.previous is None:
            self.gapped = sample.index != 0
        elif sample.index == self.previous.index + 1:
            for hist, now, then in zip(self.periods.values(), sample.ticks, self.previous.ticks):
                hist[now - then] += 1
        else:
            self.gapped = True
        self.previous = sample

    @staticmethod
    def stats(hist):
        # Keep integer differences even when the absolute ticks exceed float precision.
        total = hist.total()
        ordered = sorted(hist)

        def at(index):
            for value in ordered:
                index -= hist[value]
                if index < 0:
                    return value

        factor = p.TICKS_PER_US
        middle = (at((total - 1) // 2) + at(total // 2)) / (2 * factor)
        low, high = ordered[0] / factor, ordered[-1] / factor
        return low, middle, high, max(middle - low, high - middle)

    def concerns(self):
        if self.gapped:
            yield "Missing sample indices"
        for name, hist in self.periods.items():
            if not hist:
                yield f"No adjacent samples for {name}"
                continue
            _, middle, _, worst = self.stats(hist)
            if abs(middle - float(bench.LIMITS["period"].low) * 1000) > bench.PERIOD_US:
                yield f"{name} median period outside recorder tolerance"
            if worst >= float(bench.LIMITS["short_period"].high) / 2:
                yield f"{name} period variation outside recorder tolerance"
        if self.max_skew is not None and not bench.LIMITS["skew"].holds(
                self.max_skew / p.TICKS_PER_US + bench.TIME_STAMP_US):
            yield "Board skew including timestamp uncertainty exceeds the bench limit"

    def html(self):
        rows = [(name, hist.total(), *(f"{v:.5f}" for v in self.stats(hist)))
                for name, hist in self.periods.items() if hist]
        view = "<h2>DRDY timing</h2>" + table(
            ["Board", "Adjacent pairs", "Min µs", "Median µs", "Max µs", "Worst from median µs"], rows)
        if self.max_skew is not None:
            view += (f"<p>Peak absolute skew {self.max_skew / p.TICKS_PER_US:.4f} µs"
                     f" plus {bench.TIME_STAMP_US} µs timestamp uncertainty.</p>")
        return view + "".join(f"<p>Review · {esc(issue)}</p>" for issue in self.concerns())


def recording(folder: Path):
    folder = folder.resolve()
    epoch = Epoch(folder)
    m = epoch.info
    synthetic = m["synthetic"]
    counters = ("samples_stored", "samples_missing", "packets_lost", "packets_rejected",
                "samples_with_status_errors", "samples_near_rail", "sequence_errors", "time_errors")
    require(all(type(m[k]) is int and m[k] >= 0 for k in counters), "Malformed epoch counters.")
    content = f"<p>Recorder verdict · {esc(m['verdict'])} · gain {esc(m['gain'])} · {p.SPS} Hz</p>"
    content += table(["Counter", "Total"], [(k.replace("_", " "), m[k]) for k in counters])
    content += f"<p>Mode · {esc(m['mode'])} · BIAS · {esc(m['bias'])} · session {esc(m['session'])} · epoch {esc(m['epoch'])}</p>"
    hello = m.get("hello") or {}
    content += (f"<p>Firmware · {esc(hello.get('firmware'))} · revision {esc(hello.get('git'))} · "
                f"build {esc(hello.get('build'))} · dirty {esc(hello.get('dirty'))}</p>")
    summary = folder.parent / "summary.json"
    if summary.is_file():
        capture = json.loads(summary.read_text(encoding="utf-8"))
        entries = [r for r in capture["recordings"] if r["folder"] == folder.name]
        require(len(entries) == 1 and all(entries[0][key] == m[key] for key in
                ("samples_stored", "samples_missing", "synthetic", "quality_issues", "verdict")),
                "Parent summary does not match the epoch.")
        keys = ("crc_errors", "bytes_without_packet", "restarts_seen")
        require(all(type(capture[k]) is int and capture[k] >= 0 for k in keys), "Invalid capture counters.")
        content += "<h2>Entire capture · may contain other epochs</h2>"
        content += table(["Counter", "Total"], [(k.replace("_", " "), capture[k]) for k in keys])
        content += "<p>Capture counters come from the parent summary. A gap alone does not establish a cause.</p>"
    else:
        content += "<p>Parent summary unavailable. CRC count unknown.</p>"
    blocked = (m["all_invalid"] or not m["transport_complete"] or bool(m["quality_issues"])
               or any(m[k] for k in counters[1:]))
    for filename in ("gaps.csv", "issues.csv"):
        first = list(islice(epoch.table_rows(filename), 10))
        if first:
            blocked = True
            content += f"<h2>{filename} · first {len(first)} rows</h2>" + table(first[0], (r.values() for r in first))
    count, previous, power, batch = 0, None, None, []
    unit = "codes" if synthetic else "nominal µV"
    scale = 1.0 if synthetic else m["uv_per_code"]
    timing = Timing(epoch.boards)
    for row in epoch.samples():
        timing.add(row)
        if previous is not None and row.index != previous + 1:
            blocked = True
        previous = row.index
        if any(abs(x) >= 2**23 - 16 for x in row.codes):
            blocked = True
        if not blocked:
            batch.append(row)
            if len(batch) == 2 * p.SPS:
                if p.status_faults(np.array([r.status for r in batch]), synthetic=synthetic).any():
                    blocked = True
                    continue
                psd = spectrum(np.array([r.codes for r in batch]) * scale)
                power = psd if power is None else power + psd
                count += 1
                batch.clear()
    if batch and p.status_faults(np.array([r.status for r in batch]), synthetic=synthetic).any():
        blocked = True
    epoch.check_hashes()
    require(sha256(folder / "recording.json") == epoch.doc_hash, "Recording changed during review.")
    content += timing.html()
    blocked |= any(timing.concerns())
    if blocked or not count:
        content += "<h2>Spectrum withheld</h2><p>" + esc(", ".join(m["quality_issues"]) or
                    ("Check transport, timing, counters and status." if blocked else "Need a full two-second block.")) + "</p>"
    else:
        psd = power / count
        content += f"<h2>{count} complete two-second blocks · {len(batch)} trailing samples excluded</h2>"
        content += spectra_plot(psd, unit)
        values = []
        for i, power_ch in enumerate(psd.T, 1):
            bands = [np.sqrt(0.5 * power_ch[lo:hi].sum()) for lo, hi in ((2, 81), (98, 103))]
            values.append((i, *(f"{v:.5g}" for v in bands)))
        content += table(["Channel", f"1–40 Hz RMS ({unit})", f"49–51 Hz RMS ({unit})"], values)
        content += ("<p>Mean removed per block, Hann window, averaged one-sided power density, 0.5 Hz bins. "
                    "Band edges included. Energy may include the input and interference. "
                    "Use the specified bench noise test for acceptance.</p>")
    return page("Synthetic exercise" if synthetic else "Recorder epoch",
                "SYNTHETIC · no hardware evidence." if synthetic else "Nominal scaling only. Verify setup and origin.",
                content, epoch.doc_hash)


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    source = cli.add_mutually_exclusive_group(required=True)
    source.add_argument("--bench", type=Path, help="report.json")
    source.add_argument("--epoch", type=Path, help="finalized boot folder")
    cli.add_argument("--out", type=Path, required=True, help="new private HTML file")
    args = cli.parse_args(argv)
    try:
        require(args.out.suffix.lower() == ".html", "Choose a new .html file.")
        body = measurements(args.bench) if args.bench else recording(args.epoch)
        with args.out.open("x", encoding="utf-8") as file:
            file.write(body)
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as error:
        cli.error(str(error))


if __name__ == "__main__":
    main()
