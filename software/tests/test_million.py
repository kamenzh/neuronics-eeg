"""1,000,000 samples of two boards through the recorder, every value compared."""

import csv
import json

import numpy as np

from neuronic_recorder import proto4 as p
from neuronic_recorder.recorder import Capture

N, BLOCK, KEY = 1_000_000, 16, (0xAAAA0001, 1, 0)


def test_a_million_samples(tmp_path):
    chance = np.random.default_rng(20261224)
    codes = chance.integers(-(1 << 23), 1 << 23, (N, 12), dtype=np.int64)
    index = np.arange(N, dtype=np.uint64)
    t1 = index * 320000 + chance.integers(0, 9, N).astype(np.uint64)
    t2 = t1 + chance.integers(0, 100, N).astype(np.uint64)
    status = np.tile([0xC00007, 0xC0000B], (BLOCK, 1))
    c, waiting = Capture(tmp_path, say=lambda text: None), []
    c.feed(p.encode(p.BEGIN, 0, KEY, p.encode_fields(p.BEGIN, boards=3, gain=12, bias=255, sps=250)))
    for number, at in enumerate(range(0, N, BLOCK), 1):
        part = slice(at, at + BLOCK)
        waiting.append(p.encode(p.DATA, number, KEY, p.encode_data(
            3, 0, 12, 255, index[part], t1[part], t2[part], status, codes[part])))
        if len(waiting) == 200:
            c.feed(b"".join(waiting))
            waiting.clear()
    waiting.append(p.encode(p.END, number + 1, KEY, p.encode_fields(p.END, samples_read=N, samples_good=N, last_good=N - 1)))
    c.feed(b"".join(waiting))
    c.close()
    folder = c.folder / "bootAAAA0001_session1_epoch0"
    info = json.loads((folder / "recording.json").read_text())
    assert (info["transport_complete"], info["samples_stored"], info["samples_missing"]) == (True, N, 0)
    # This generator exercises the entire signed 24-bit range. Extreme codes are faithfully stored and flagged.
    near = np.flatnonzero(((codes <= -8388592) | (codes >= 8388592)).any(axis=1)).tolist()
    assert info["samples_near_rail"] == len(near) == 21
    assert info["quality_issues"] == ["near_rail"] and not info["signal_usable"]
    with (folder / "issues.csv").open(newline="") as handle:
        assert sorted({int(row["index"]) for row in csv.DictReader(handle)}) == near
    at = 0
    with (folder / "samples.csv").open(newline="") as handle:
        rows = csv.reader(handle)
        assert next(rows)[:5] == ["index", "ticks_base", "ticks_expansion", "status_base", "status_expansion"]
        while block := [row for _, row in zip(range(50000), rows)]:
            table, part = np.array(block), slice(at, at + len(block))
            assert (table[:, 0].astype(np.uint64) == index[part]).all()
            assert (table[:, 1].astype(np.uint64) == t1[part]).all() and (table[:, 2].astype(np.uint64) == t2[part]).all()
            assert (table[:, 3] == "C00007").all() and (table[:, 4] == "C0000B").all()
            assert (table[:, 5:].astype(np.int64) == codes[part]).all()
            at += len(block)
    assert at == N
