"""No browser, network or device needed for these exercise acceptance checks."""

import json
from pathlib import Path

import numpy as np
import pytest

from neuronic_recorder import app, demo, proto4 as p
from neuronic_recorder.dashboard import panel, render
from neuronic_recorder.offline import Epoch, sha256
from test_offline import example


def embedded(path: Path):
    html = (path / "index.html").read_text(encoding="utf-8")
    assert "default-src 'none'" in html and "<script src" not in html and "__SESSION__" not in html
    return json.loads(html.split('<script id="data" type="application/json">')[1].split("</script>")[0])


def test_classroom_challenge_is_reproducible_and_never_accepted_as_hardware(tmp_path):
    out = tmp_path / "school"
    assert app.main(["demo", "--out", str(out)]) == 0
    assert app.main(["demo", "--out", str(out)]) == 2
    report = json.loads((out / "results.json").read_text())
    assert report["synthetic"]
    cases = {item["case"]: item for item in report["cases"]}
    assert len(cases) == 7
    for name in ("reference", "drop", "crc"):
        case = cases[name]
        raw = out / case["raw"]
        assert sha256(raw) == case["raw_sha256"] and case["replay_identical"]
        reader = p.Reader()
        packets = reader.feed(raw.read_bytes()) + reader.finish()
        assert {packet.synthetic for packet in packets} == {True}
        assert reader.crc_errors == (1 if name == "crc" else 0)
        data = [p.decode(packet) for packet in packets if packet.kind == p.DATA]
        assert all(np.all(d.status == 0x53594E) for d in data)
        for d in data:
            for i, row in zip(d.index.tolist(), d.codes.tolist()):
                assert row == [(63 - abs((c * i) % 250 - 125)) * 18 for c in range(1, 13)]
    assert cases["reference"]["issues"] == []
    for name, case in cases.items():
        epoch = Epoch(out / case["decoded"])
        assert epoch.info["synthetic"] and not epoch.info["signal_usable"]
        assert case["samples_checked"] == (1984 if name in ("drop", "crc") else 2000)
        if name != "reference":
            assert case["issues"] and "COMPLETE" not in case["verdict"]
    data = embedded(out)
    assert data["challenge"]
    views = {v["kind"]: v for v in data["panels"]}
    freq = views["reference"]["spectrum"]
    assert freq["freq"][np.argmax(freq["amp"][9])] == 10.0
    for name in ("drop", "crc"):
        view = views[name]
        assert view["spans"] == [[992, 1007, "Missing samples", "gap"]]
        assert view["spectrum"]["last"] == 991 and view["spectrum"]["first"] == 0
        assert [row[0] for row in view["rows"][991:993]] == [991, 1008]
    assert views["slot"]["spans"][0][:2] == [540, 559]
    assert views["slot"]["rows"][540][2][1] == "C00007"
    assert views["power"]["spans"][0][:2] == [1300, 1324]
    assert views["power"]["rows"][1300][2][0] == "C00005"
    assert views["rail"]["rows"][850][3][8] == -(2**23)
    assert views["rail"]["spans"][0][:2] == [850, 850]
    assert cases["baseline"]["benchmark"]["G10"] == "BLOCKED"
    assert cases["baseline"]["benchmark"]["reference"]["verdict"] == "FAIL"
    assert views["baseline"]["problems"] == ["failed_G1"]


def test_comparison_keeps_origin_and_full_precision_ticks(tmp_path):
    a = example(tmp_path, 1)
    b = example(tmp_path, 3, synthetic=True)
    out = tmp_path / "side"
    assert app.main(["dashboard", str(a), "--compare", str(b), "--out", str(out)]) == 0
    data = embedded(out)
    assert not data["challenge"]
    p1, p2 = data["panels"]
    assert [p1["synthetic"], p2["synthetic"]] == [False, True]
    assert [p1["channels"], p2["channels"]] == [6, 12]
    assert p1["rows"][0][1] == [str(2**55 + 3)]
    assert p1["spectrum"] is None
    assert panel(Epoch(a), 3)["rows"][0][0] == 5
    with pytest.raises(ValueError, match="nonnegative"):
        panel(Epoch(a), -1)
    with pytest.raises(ValueError, match="window"):
        panel(Epoch(a), 99)


def test_empty_gap_window_is_visible(tmp_path, monkeypatch):
    from neuronic_recorder import dashboard
    monkeypatch.setattr(dashboard, "WINDOW", 2)
    result = panel(Epoch(example(tmp_path)), 3)
    assert not result["rows"] and result["spectrum"] is None
    assert result["spans"] == [[3, 4, "Missing samples", "gap"]]


def test_embedded_data_cannot_supply_html(tmp_path):
    value = "</script><img src=x>"
    render(tmp_path, [{"id": value}])
    assert value not in (tmp_path / "index.html").read_text(encoding="utf-8")
    assert embedded(tmp_path)["panels"][0]["id"] == value


def test_disagreeing_sim_flag_still_fails_before_board_status_analysis():
    packet = p.Reader().feed(list(demo._wire())[1])[0]
    with pytest.raises(ValueError, match="SYNTHETIC"):
        p.decode(packet._replace(flags=0))
