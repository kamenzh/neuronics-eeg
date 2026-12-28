"""Private comparison of two independent recorder runs under the G1 setup."""
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from review_bench import Timing, bench, esc, p, page, table
from neuronic_recorder import noise, recorder
from neuronic_recorder.offline import Epoch, require, sha256


@dataclass
class Run:
    info: dict
    raw: str
    document: str
    timing: Timing
    rms: np.ndarray
    line: np.ndarray
    offsets: np.ndarray
    share: float
    power: np.ndarray


def read_run(folder: Path) -> Run:
    """Compare every decoded file against a new replay, then analyze only that replay."""
    folder = folder.resolve()
    raw = folder.parent / "raw.bin"
    digest = sha256(raw)
    with TemporaryDirectory() as temp:
        replay, changed = recorder.replay(raw, Path(temp) / "decoded", say=lambda _: None)
        require(not changed, "Replay differs from saved files. Check " + ", ".join(changed[:3]))
        require(digest == sha256(raw), "Raw bytes changed while replaying.")
        summary = json.loads((replay / "summary.json").read_text(encoding="utf-8"))
        require(not any(summary[k] for k in ("bytes_without_packet", "crc_errors", "rejected",
                                              "unknown_type", "packets_lost", "restarts_seen")),
                "Loss, rejected bytes or restart in the capture. Review it separately.")
        require(any(row["folder"] == folder.name for row in summary["recordings"]), "Epoch absent from replay.")
        epoch = Epoch(replay / folder.name)
        require(epoch.doc_hash == sha256(folder / "recording.json"), "Epoch metadata changed.")
        return analyze(epoch, digest)


def check_settings(m):
    """Check the readbacks for the G1 setup using the masks in neuronic_core/src/regs.c."""
    hello = m.get("hello") or {}
    require(hello.get("synthetic") is False and hello.get("dirty") is False
            and hello.get("build") == "release" and hello.get("protocol") == p.VERSION
            and hello.get("git") not in (None, "", "unknown") and hello.get("firmware")
            and "simulator" not in str(hello["firmware"]).lower() and not m["debug_build"],
            "Need matching, identified release firmware and HELLO for a hardware comparison.")
    slots = [1] if m["boards"] == 1 else [1, 2]
    require(sorted(c["slot"] for c in m["configs"]) == slots, "Need one CONFIG readback per board.")
    for config in m["configs"]:
        slot = config["slot"]
        data = bytes.fromhex(config["registers"])
        require(len(data) == 24 and data[0] & 0x1F == 0x1D and data[1:3] == bytes([0x96, 0xC0])
                and data[3] & 0xFE == 0xE8 and data[4] == 0 and data[5:11] == bytes([0x50] * 6)
                and data[13:18] == bytes(5) and data[20] & 0xEF == (0x6F if slot == 1 else 0xAF)
                and data[21:] == bytes(3), f"Unexpected ADC readback for slot {slot}.")


def analyze(epoch, digest):
    m = epoch.info
    require(m["transport_complete"] and not m["all_invalid"] and not m["quality_issues"],
            "Check the epoch report for missing data or signal faults.")
    require(m["mode"] == "NORMAL" and m["gain"] == 12 and m["bias"] == "off",
            "Use the normal inputs at gain 12 with BIAS off for both runs.")
    if not m["synthetic"]:
        check_settings(m)
    first = noise.START_CUT_S * p.SPS
    length = int(bench.LIMITS["record_g"].low) * p.SPS
    require(m["samples_stored"] >= first + length, "Need 60 s after the initial 2 s.")
    timing = Timing(epoch.boards)
    block = np.empty((length, len(epoch.channels)))
    for row in epoch.samples():
        timing.add(row)
        if first <= row.index < first + length:
            block[row.index - first] = row.codes
    require(not any(timing.concerns()), "Timing or continuity issue. Inspect the epoch report.")
    if not m["synthetic"]:
        block *= m["uv_per_code"]
    power, _ = noise.spectrum(block)
    rms = np.sqrt(noise.band_power(power, *noise.BAND_HZ))
    line = np.sqrt(noise.band_power(power, 49, 51))
    return Run(m, digest, epoch.doc_hash, timing, rms, line, block.mean(axis=0),
               noise.common_share(block), power)


def chart(a, b, unit):
    """Amplitude density on the same axis for both captures and every channel."""
    values = np.sqrt(np.stack([a.power, b.power])[:, 2:241, :] * noise.PIECE / noise.SPS)
    top = float(values.max())
    height = 60 * len(a.rms) + 32
    lines = [f'<path d="M{60 + (f - 0.5) * 12} 0v{height - 26}" stroke="{color}" stroke-dasharray="3 4"/>'
             f'<text x="{60 + (f - 0.5) * 12}" y="{height - 6}" text-anchor="middle">{f}</text>'
             for f, color in [(0.5, "#bed2cf"), (10, "#bed2cf"), (20, "#bed2cf"), (30, "#bed2cf"),
                              (40, "#bed2cf"), (50, "#864800"), (60, "#bed2cf")]]
    for i in range(len(a.rms)):
        y = 60 * i + 54
        lines.append(f'<text x="0" y="{y - 10}">CH{i + 1}</text><path d="M60 {y}h714" stroke="#bfd3cc"/>')
        for series, ink, pattern in zip(values, ("#075f71", "#bc4410"), ("", ' stroke-dasharray="4 2"')):
            points = " ".join(f"{60 + j * 3},{y - v * 49 / (top or 1):.2f}" for j, v in enumerate(series[:, i]))
            lines.append(f'<polyline points="{points}" stroke="{ink}" stroke-width="1.7" fill="none"{pattern}/>')
    return (f'<figure><figcaption>0.5–60 Hz · shared maximum {top:.4g} {unit}/√Hz · '
            'solid teal A · dashed orange B · vertical marker at 50 Hz</figcaption>'
            f'<svg viewBox="0 0 806 {height}" role="img" aria-label="Amplitude density by channel">'
            f'{"".join(lines)}</svg></figure>')


def comparison(a, b, setup):
    require(a.raw != b.raw and a.info["tables_sha256"] != b.info["tables_sha256"],
            "Choose independent recordings. A duplicate cannot demonstrate repeatability.")
    require(all(a.info[k] == b.info[k] for k in ("boards", "synthetic", "mode", "gain", "bias")),
            "Different board counts, origins or settings.")
    synthetic = a.info["synthetic"]
    if not synthetic:
        require({c["slot"]: c["registers"][:2] for c in a.info["configs"]}
                == {c["slot"]: c["registers"][:2] for c in b.info["configs"]},
                "ADC revisions differ.")
        require(all(a.info["hello"][k] == b.info["hello"][k] for k in bench.RUNTIME_FIELDS),
                "Firmware identities differ.")
    unit = "codes" if synthetic else "nominal µV"
    note = "SYNTHETIC · no hardware evidence." if synthetic else "Check identity and fixture against the visit notes."
    text = (f"<p>Operator’s setup label · {esc(setup)} · {len(a.rms)} channels · 250 samples/s · gain 12 · BIAS off</p>"
            "<p>Use two separate recordings with the same dummy source. Check the physical board, "
            "resistors, divider and radio state manually. A clean replay cannot confirm them.</p>"
            f"<h2>Channel comparison · {unit}</h2>")
    rows = []
    for i, (x, y) in enumerate(zip(a.rms, b.rms)):
        delta = f"{100 * (y / x - 1):+.2f}%" if x > 0 else "undefined"
        rows.append((i + 1, f"{x:.5g}", f"{y:.5g}", delta, f"{a.line[i]:.5g}", f"{b.line[i]:.5g}",
                     f"{a.offsets[i]:.5g}", f"{b.offsets[i]:.5g}"))
    text += table(["CH", "A RMS", "B RMS", "Change", "A 50 Hz", "B 50 Hz", "A offset", "B offset"], rows)
    text += (f"<p>Common share of band power · A {a.share:.2%} · B {b.share:.2%}.</p>"
             "<p>After 2 s, use exactly 60 s. Offsets are means. The recorder’s Test G method uses detrended "
             "four-second Hann windows with half overlap and half-weighted edge bins. RMS covers 0.5–40 Hz. "
             "The 49–51 Hz column includes any signal there. This comparison assigns no G1 or G10 verdict.</p>")
    text += chart(a, b, unit)
    for label, run in zip("AB", (a, b)):
        hello = run.info.get("hello") or {}
        text += (f"<h2>Run {label} · raw replay matched</h2>"
                 f"<p>{run.info['samples_stored']} samples · 0 missing · 0 lost packets · 0 CRC errors. "
                 f"Revision {esc(hello.get('git'))} · session {esc(run.info['session'])} · "
                 f"epoch {esc(run.info['epoch'])}</p>"
                 f"<p>Raw SHA-256 · {run.raw}<br>Epoch JSON SHA-256 · {run.document}</p>" + run.timing.html())
    return page("Reconnect comparison", note, text, None)


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("first", type=Path, help="first boot folder with raw.bin in its parent")
    cli.add_argument("repeat", type=Path, help="second boot folder after reconnecting")
    cli.add_argument("--setup", required=True, help="private board and fixture reference")
    cli.add_argument("--out", type=Path, required=True, help="new private HTML file")
    args = cli.parse_args(argv)
    try:
        require(args.out.suffix.lower() == ".html" and args.setup.strip(), "Need a setup label and a new .html file.")
        body = comparison(read_run(args.first), read_run(args.repeat), args.setup)
        with args.out.open("x", encoding="utf-8") as file:
            file.write(body)
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as error:
        cli.error(str(error))


if __name__ == "__main__":
    main()
