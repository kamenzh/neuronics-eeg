"""Read one finalized protocol-4 epoch, or export its integer tables to a new directory.

The tables are deliberately small in scope. This is a lossless bench interchange, not a BIDS writer.
"""

from __future__ import annotations

import csv
import hashlib
from itertools import zip_longest
import json
from pathlib import Path
from typing import NamedTuple

from . import proto4 as p


def sha256(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def json_text(value) -> str:
    return json.dumps(value, ensure_ascii=True, indent=2, allow_nan=False, sort_keys=True) + "\n"


def require(condition, reason: str) -> None:
    if not condition:
        raise ValueError(reason)


class Sample(NamedTuple):
    index: int
    ticks: tuple[int, ...]
    status: tuple[int, ...]
    codes: tuple[int, ...]


class Epoch:
    """Only the fixed file names and column order emitted by Recording. No paths from metadata."""

    def __init__(self, path: Path):
        self.path = Path(path)
        doc = self.path / "recording.json"
        if not doc.is_file():
            raise ValueError("Choose one boot... folder containing recording.json. Run replay first if needed.")
        self.info = m = json.loads(doc.read_text(encoding="utf-8"))
        require(isinstance(m, dict) and isinstance(m.get("tables_sha256"), dict),
                "Use replay on the original raw.bin to create a current recording.json in a new folder.")
        try:
            require(type(m["boards"]) is int and m["boards"] in (1, 3) and type(m["gain"]) is int
                    and m["gain"] in p.GAINS and m["mode"] in p.MODES, "Unknown board, mode or gain.")
            require(m["samples_per_second"] == p.SPS and m["ticks_per_us"] == p.TICKS_PER_US
                    and m["uv_per_code"] == p.uv_per_code(m["gain"]), "Unexpected scaling or timebase.")
            require(type(m["synthetic"]) is bool and type(m["all_invalid"]) is bool
                    and type(m["transport_complete"]) is bool and type(m["signal_usable"]) is bool
                    and isinstance(m["quality_issues"], list) and all(isinstance(s, str) for s in m["quality_issues"])
                    and m["signal_usable"] == (not m["synthetic"] and not m["quality_issues"])
                    and (not m["signal_usable"] or (m["transport_complete"] and not m["all_invalid"])),
                    "Inconsistent origin or quality flags.")
            require(type(m["samples_stored"]) is int and m["samples_stored"] > 0,
                    "No stored samples to review.")
            self.boards = ("base",) if m["boards"] == 1 else ("base", "expansion")
            self.channels = tuple(f"code_ch{i + 1}" for i in range(len(self.boards) * 6))
            self.header = ["index", *(f"ticks_{b}" for b in self.boards), *(f"status_{b}" for b in self.boards),
                           *self.channels]
            self.table = "samples" + "_SYNTHETIC" * m["synthetic"] + "_INVALID" * m["all_invalid"] + ".csv"
            require(set(m["tables_sha256"]) == {self.table, "issues.csv", "gaps.csv", "stats.csv"},
                    "Recording table list does not match the flags.")
            self.check_hashes()
        except (KeyError, TypeError) as error:
            raise ValueError(f"Incomplete recording metadata ({error}). Recreate it from raw.bin.") from error
        self.doc_hash = sha256(doc)

    def check_hashes(self) -> None:
        for name, digest in self.info["tables_sha256"].items():
            require(sha256(self.path / name) == digest, f"{name} changed. Preserve it and replay raw.bin separately.")

    def samples(self):
        size = len(self.boards)
        count, last = 0, -1
        with (self.path / self.table).open(encoding="utf-8", newline="") as stream:
            rows = csv.reader(stream)
            require(next(rows, None) == self.header, "Unexpected channel order or header.")
            for row in rows:
                require(len(row) == len(self.header), "Wrong sample column count.")
                pos = int(row[0])
                ticks = tuple(map(int, row[1:1 + size]))
                status = tuple(int(word, 16) for word in row[1 + size:1 + size * 2])
                codes = tuple(map(int, row[1 + size * 2:]))
                require(last < pos <= p.NONE32 and all(0 <= t < 2**64 for t in ticks)
                        and all(0 <= x < 2**24 for x in status)
                        and all(-2**23 <= x < 2**23 for x in codes), f"Invalid row at sample {pos}.")
                require(self.info["synthetic"] or p.SYN not in status, "Unlabeled simulator row.")
                count, last = count + 1, pos
                yield Sample(pos, ticks, status, codes)
        require(count == self.info["samples_stored"], "Row count differs from recording.json.")

    def table_rows(self, name):
        with (self.path / name).open(encoding="utf-8", newline="") as stream:
            yield from csv.DictReader(stream)


def _events(epoch: Epoch):
    """Report observed changes. An unknown marker level cannot produce an edge."""
    yield ["event", "board", "first_index", "last_index", "observed_ticks", "level"]
    previous, levels = -1, {}
    missing = 0
    for sample in epoch.samples():
        if sample.index != previous + 1:
            yield ["missing_samples", "", previous + 1, sample.index - 1, "", ""]
            missing += sample.index - previous - 1
            levels.clear()
        previous = sample.index
        for i, (board, word) in enumerate(zip(epoch.boards, sample.status)):
            if word >> 20 != 12 or (word >> 2 & 3) != i + 1 or not word & 2:
                levels.pop(board, None)
                continue
            level = word & 1
            if board in levels and levels[board] != level:
                yield ["marker_change", board, sample.index, sample.index, sample.ticks[i], level]
            levels[board] = level
    end = epoch.info["end"]
    if end and end["last_good"] != p.NONE32 and end["last_good"] > previous:
        yield ["missing_samples", "", previous + 1, end["last_good"], "", ""]
        missing += end["last_good"] - previous
    require(missing == epoch.info["samples_missing"], "Missing sample count differs from recording.json.")


def _channels(epoch: Epoch):
    yield ["column", "board", "adc_input", "stored_unit", "nominal_uV_per_code", "gain"]
    for i, channel in enumerate(epoch.channels):
        yield [channel, epoch.boards[i // 6], i % 6 + 1, "signed_count", epoch.info["uv_per_code"], epoch.info["gain"]]


def _tables(epoch: Epoch):
    yield "channels.tsv", _channels(epoch)
    yield "events.tsv", _events(epoch)
    for src, out in ((epoch.table, "samples.tsv"), ("issues.csv", "issues.tsv"), ("gaps.csv", "gaps.tsv"),
                     ("stats.csv", "stats.tsv")):
        with (epoch.path / src).open(encoding="utf-8", newline="") as stream:
            yield out, csv.reader(stream)


def _metadata(epoch: Epoch):
    keys = ("boot_id", "session", "epoch", "gain", "mode", "bias", "boards", "samples_per_second", "ticks_per_us",
            "uv_per_code", "begin", "end", "configs", "synthetic", "debug_build", "all_invalid", "quality_issues",
            "transport_complete", "signal_usable", "samples_stored", "samples_missing", "tables_sha256", "verdict")
    try:
        meta = {k: epoch.info[k] for k in keys}
    except KeyError as error:
        raise ValueError(f"Missing recording metadata {error}.") from error
    return {**meta, "format": "Neuronic v4 bench TSV 1", "notice": p.BENCH_ONLY,
            "source_recording_sha256": epoch.doc_hash, "status_format": "unsigned 24-bit hexadecimal",
            "ticks": "Integer DRDY ticks per board. A marker change is first observed here, never timed between samples.",
            "marker": "GPIO1. No edge inferred at a gap, across unknown status or at the first sample.",
            "units": "Multiply each signed ADC count by nominal uV per code. No calibration or filtering.",
            "gaps": "Inclusive. Packet sequence numbers and sample indices have distinct namespaces."}


def verify_export(epoch: Epoch, out: Path) -> None:
    """Parse each TSV independently. Compare every field, including integer timestamps, against the source."""
    require(json.loads((out / "session.json").read_text(encoding="utf-8")) == _metadata(epoch),
            "session.json differs from its source.")
    for name, expected in _tables(epoch):
        with (out / name).open(encoding="utf-8", newline="") as stream:
            actual = csv.reader(stream, delimiter="\t")
            for number, (a, b) in enumerate(zip_longest(expected, actual), 1):
                require(a is not None and b == list(map(str, a)), f"{name} row {number} differs from source.")
    require(epoch.doc_hash == sha256(epoch.path / "recording.json"), "Recording metadata changed during verification.")
    epoch.check_hashes()


def export(epoch: Epoch, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=False)
    for name, rows in _tables(epoch):
        with (out / name).open("x", encoding="utf-8", newline="") as stream:
            csv.writer(stream, delimiter="\t", lineterminator="\n").writerows(rows)
    with (out / "session.json").open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(json_text(_metadata(epoch)))
    verify_export(epoch, out)
