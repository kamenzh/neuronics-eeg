"""Self-contained offline review. Only the selected window is embedded in the HTML."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from . import proto4 as p
from .offline import Epoch, require

WINDOW = 8 * p.SPS


def _spectrum(rows, scale, blocked):
    """Longest uninterrupted good interval in the displayed window, without padding or interpolation."""
    usable = [r for r in rows if r.index not in blocked]
    if not usable:
        return None
    ids = np.asarray([r.index for r in usable], np.int64)
    pieces = np.split(np.arange(len(ids)), 1 + np.flatnonzero(np.diff(ids) != 1))
    part = max(pieces, key=len)
    if len(part) < p.SPS:
        return None
    x = np.asarray([usable[i].codes for i in part]) * scale
    x -= x.mean(axis=0)
    w = np.hanning(len(x))
    freq = np.fft.rfftfreq(len(x), 1 / p.SPS)
    keep = (freq >= 1) & (freq <= 60)
    amps = 2 * np.abs(np.fft.rfft(x * w[:, None], axis=0)[keep]) / w.sum()
    return {"first": int(ids[part[0]]), "last": int(ids[part[-1]]), "freq": freq[keep].round(4).tolist(),
            "amp": amps.T.round(6).tolist(), "rms": np.sqrt((x * x).mean(axis=0)).round(6).tolist()}


def _spans(epoch, rows, first, last):
    """Intervals have inclusive indices and actual stored evidence, even when the fault lasts one sample."""
    spans = []
    for gap in epoch.table_rows("gaps.csv"):
        if gap["kind"] == "samples":
            a, b = int(gap["first"]), int(gap["last"])
            if b >= first and a <= last:
                spans.append([a, b, "Missing samples", "gap"])
    blocked, recent = set(), {}
    for item in epoch.table_rows("issues.csv"):
        i = int(item["index"])
        if i < first or i > last:
            continue
        board, mask = item["board"], int(item["near_rail_mask"])
        offset = 1 if board == "base" else 7
        problems = [why for key, why in (("slot_error", "Wrong slot"), ("power_good_low", "GPIO2 power-good low"),
                                         ("prefix_error", "Wrong status prefix")) if int(item[key])]
        problems += [f"CH{offset + c} near ADC rail" for c in range(6) if mask & 1 << c]
        for message in problems:
            text = f"{message} · {board}"
            blocked.add(i)
            if text in recent and recent[text][1] == i - 1:
                recent[text][1] = i
            else:
                recent[text] = [i, i, text, "fault"]
                spans.append(recent[text])
    for a, b in zip(rows, rows[1:]):
        if any(current <= old for old, current in zip(a.ticks, b.ticks)):
            spans.append([b.index, b.index, "Timestamp did not advance", "fault"])
            blocked.add(b.index)
    return sorted(spans), blocked


def panel(epoch: Epoch, first=0):
    m = epoch.info
    require(type(first) is int and 0 <= first <= p.NONE32, "Choose a nonnegative sample index.")
    last = first + WINDOW - 1
    rows = []
    for row in epoch.samples():
        if row.index > last:
            break
        if row.index >= first:
            rows.append(row)
    spans, blocked = _spans(epoch, rows, first, last)
    require(rows or spans, "The selected window has no samples or recorded gaps. Choose another --start-index.")
    require(all(key in m for key in ("boot_id", "session", "epoch", "verdict", "samples_missing", "packets_lost",
                                    "samples_with_status_errors", "samples_near_rail")),
            "Missing recorder summary. Replay the original bytes.")
    # Keep u64 capture ticks as text so a browser cannot round them to 53 bits.
    identity = f"{m['boot_id']} / {m['session']}.{m['epoch']}"
    return {"id": identity, "first": first, "last": last, "scale": m["uv_per_code"],
            "gain": m["gain"], "mode": m["mode"], "synthetic": m["synthetic"], "channels": len(epoch.channels),
            "verdict": m["verdict"], "problems": m["quality_issues"], "spans": spans,
            "delivery": m["transport_complete"], "stored": m["samples_stored"], "missing": m["samples_missing"],
            "lost": m["packets_lost"], "badStatus": m["samples_with_status_errors"], "rail": m["samples_near_rail"],
            "spectrum": None if m["all_invalid"] or "setting_mismatch" in m["quality_issues"]
            else _spectrum(rows, m["uv_per_code"], blocked),
            "rows": [[r.index, [str(t) for t in r.ticks], [f"{v:06X}" for v in r.status], r.codes] for r in rows]}


def render(out: Path, panels: list, challenge=False) -> None:
    data = json.dumps({"panels": panels, "challenge": challenge, "sps": p.SPS}, ensure_ascii=True,
                      allow_nan=False, separators=(",", ":")).replace("<", "\\u003c")
    html = Path(__file__).with_name("dashboard.html").read_text(encoding="utf-8")
    with (out / "index.html").open("x", encoding="utf-8", newline="\n") as file:
        file.write(html.replace("__SESSION__", data))


def dashboard(epochs: list[Epoch], out: Path, start_index=0) -> None:
    panels = [panel(epoch, start_index) for epoch in epochs]
    out.mkdir(parents=True, exist_ok=False)
    render(out, panels)
