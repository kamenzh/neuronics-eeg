"""Hand-computed examples for units, ordering, marker levels, gaps and long device ticks."""

import csv
import json

import numpy as np
import pytest

from neuronic_recorder import app, proto4 as p
from neuronic_recorder.offline import Epoch, export, verify_export
from neuronic_recorder.recorder import Capture


def example(parent, boards=3, synthetic=False, invalid=False):
    key, flags = (0x1234, 17, 0), int(synthetic)
    capture = Capture(parent, say=lambda _: None)
    chips = 1 if boards == 1 else 2
    index = np.array([0, 1, 2, 5, 6, 7])
    status = np.array([[0xC00006 + m, 0xC0000B - m] for m in (0, 1, 1, 0, 1, 0)])[:, :chips]
    status[4, 0] = 0xC00005  # bad power. Neither incoming nor outgoing marker transition is trustworthy.
    codes = np.arange(6 * chips * 6).reshape(6, chips * 6) - 17
    codes[0, :3] = [-8388608, 8388607, -1]
    if synthetic:
        codes, status[:] = p.synthetic_codes(index, chips * 6), p.SYN
    ticks = index.astype(np.uint64) * 320000 + 2**55 + 3
    begin = p.encode_fields(p.BEGIN, boards=boards, gain=12, bias=255, sps=250, ticks=2**55)
    data = p.encode_data(boards, 0, 12, 255, index, ticks, ticks + 4, status, codes)
    end = p.encode_fields(p.END, samples_read=9, samples_good=9, samples_lost=3, last_good=8, flags=int(invalid))
    for seq, (kind, body) in enumerate(((p.BEGIN, begin), (p.DATA, data), (p.END, end))):
        capture.feed(p.encode(kind, seq, key, body, flags))
    capture.close()
    return next(capture.folder.glob("boot*"))


def rows(out, name):
    with (out / name).open(newline="", encoding="utf-8") as file:
        return list(csv.reader(file, delimiter="\t"))


@pytest.mark.parametrize("boards", [1, 3])
@pytest.mark.parametrize("synthetic,invalid", [(False, False), (False, True), (True, False)])
def test_export_exact_tables_and_marker_timing(tmp_path, boards, synthetic, invalid):
    path = example(tmp_path, boards, synthetic, invalid)
    out = tmp_path / "tables"
    assert app.main(["export", str(path), "--out", str(out)]) == 0
    assert app.main(["verify-export", str(path), "--out", str(out)]) == 0
    assert app.main(["export", str(path), "--out", str(out)]) == 2  # cannot replace
    assert app.main(["verify-export", str(path), "--out", str(out)]) == 0
    info = json.loads((out / "session.json").read_text())
    assert info["synthetic"] is synthetic and info["all_invalid"] is invalid and not info["signal_usable"]
    channels = rows(out, "channels.tsv")[1:]
    width = 6 if boards == 1 else 12
    assert len(channels) == width
    for i, ch in enumerate(channels):
        assert ch[:4] == [f"code_ch{i + 1}", "base" if i < 6 else "expansion", str(i % 6 + 1), "signed_count"]
        assert float(ch[4]) == 4500000 / 12 / (1 << 23) and ch[5] == "12"
    samples = rows(out, "samples.tsv")
    assert [int(r[0]) for r in samples[1:]] == [0, 1, 2, 5, 6, 7]
    assert samples[1][1] == str(2**55 + 3)
    assert samples[0][-width:] == [c[0] for c in channels]
    if not synthetic:
        assert samples[1][-width:][:3] == ["-8388608", "8388607", "-1"]
        assert samples[2][-width:] == [str(i + width - 17) for i in range(width)]
    events = rows(out, "events.tsv")[1:]
    assert [row[2:4] for row in events if row[0] == "missing_samples"] == [["3", "4"], ["8", "8"]]
    expected = [] if synthetic else [["marker_change", "base", "1", "1", str(2**55 + 320003), "1"]]
    if not synthetic and boards == 3:
        expected.extend([["marker_change", "expansion", str(i), str(i), str(2**55 + i * 320000 + 7), level]
                         for i, level in [(1, "0"), (6, "0"), (7, "1")]])
    assert [r for r in events if r[0] == "marker_change"] == expected


@pytest.mark.parametrize("name,before,after", [
    ("samples.tsv", "code_ch1\tcode_ch2", "code_ch2\tcode_ch1"),
    ("samples.tsv", "-8388608", "8388608"),
    ("channels.tsv", "signed_count", "uV"),
    ("events.tsv", str(2**55 + 320003), str(2**55 + 320004)),
    ("events.tsv", "3\t4", "3\t5"),
    ("gaps.tsv", "samples", "packets"),
    ("issues.tsv", "C00005", "C00007"),
    ("session.json", '"synthetic": false', '"synthetic": true'),
])
def test_export_damage_is_detected(tmp_path, name, before, after):
    epoch, out = Epoch(example(tmp_path)), tmp_path / "tables"
    export(epoch, out)
    path = out / name
    raw = path.read_text()
    assert before in raw
    path.write_text(raw.replace(before, after, 1))
    with pytest.raises(ValueError, match=name):
        verify_export(epoch, out)


@pytest.mark.parametrize("name", ["samples.csv", "stats.csv", "issues.csv", "gaps.csv"])
def test_source_changed_after_capture(tmp_path, name):
    source = example(tmp_path)
    path = source / name
    path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="changed"):
        Epoch(source)


def test_no_arbitrary_paths_from_json(tmp_path):
    source = example(tmp_path)
    path = source / "recording.json"
    meta = json.loads(path.read_text())
    meta["tables_sha256"]["../../test"] = "0" * 64
    path.write_text(json.dumps(meta))
    with pytest.raises(ValueError, match="table list"):
        Epoch(source)
