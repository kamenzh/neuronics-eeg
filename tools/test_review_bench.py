"""Read-only report tests. All recordings are generated in a temporary directory."""
import json

import numpy as np
import pytest

import review_bench as review
from neuronic_recorder import bench, demo


def test_spectrum_units_and_channel_order():
    t = np.arange(500) / 250
    signals = np.stack((10 + 3 * np.sin(2 * np.pi * 50 * t), np.cos(2 * np.pi * 9 * t)), axis=1)
    psd = review.spectrum(signals)
    assert psd.argmax(axis=0).tolist() == [100, 18]
    np.testing.assert_allclose(0.5 * psd.sum(axis=0), [4.5, 0.5], rtol=1e-5)
    assert np.all(review.spectrum(np.ones((500, 6))) == 0)


def test_reports_do_not_bridge_faults_or_overwrite(tmp_path):
    root = tmp_path / "demo"
    demo.demo(root)
    cases = json.loads((root / "results.json").read_text())["cases"]
    paths = {c["case"]: root / c["decoded"] for c in cases if c.get("decoded") and c["case"] != "baseline"}
    good = paths["reference"]
    out = tmp_path / "review.html"
    args = ["--epoch", str(good), "--out", str(out)]
    review.main(args)
    clean = out.read_text(encoding="utf-8")
    assert "SYNTHETIC" in clean and "4 complete" in clean and clean.count("<polyline") == 12
    assert "nominal µV" not in clean and "<script" not in clean
    with pytest.raises(SystemExit):
        review.main(args)
    assert clean == out.read_text(encoding="utf-8")
    for name in ("drop", "crc", "slot", "power", "rail"):
        report = review.recording(paths[name])
        assert "Spectrum withheld" in report and "<polyline" not in report
        if name in ("drop", "crc"):
            assert f"crc errors</td><td>{int(name == 'crc')}" in report
    summary = good.parent / "summary.json"
    summary.write_text('{"recordings":[]}', encoding="utf-8")
    with pytest.raises(ValueError, match="summary"):
        review.recording(good)
    summary.unlink()
    assert "CRC count unknown" in review.recording(good)
    with (good / "gaps.csv").open("a") as f:
        f.write("changed")
    with pytest.raises(ValueError):
        review.recording(good)


def test_bench_report_preserves_hold_and_rejects_bad_evidence(tmp_path):
    step = next(s for s in bench.STEPS if s.id == "C3")
    required = [part for part, _ in step.parts_for("base")]
    check = dict(what="test", value=42, unit="mV", limit="fixture", source="fixture",
                 verdict=bench.SIMULATED, note="<img src=x>")
    reading = dict(synthetic=True, verdict=bench.SIMULATED, context={"visit_id": "v1"},
                   date="day", git="abc", build="simulation", dirty=True, checks=[check])
    result = dict(all_parts=required, parts={required[0]: reading}, shutdown_unconfirmed=True,
                  old_attempts=[dict(verdict=bench.FAIL, parts={})])
    doc = dict(board="<script>", setup="base", steps={"C3": result}, serials={}, conditions={},
               bench_plan_sha256=bench.BENCH_SHA256)
    path = tmp_path / "report.json"

    def run():
        path.write_text(json.dumps(doc), encoding="utf-8")
        return review.measurements(path)

    view = run()
    assert "SIMULATED data present" in view and "shutdown unconfirmed" in view
    assert "Previous attempts · FAIL" in view and "NOT DONE" in view
    assert "&lt;script&gt;" in view and "<img" not in view and "42" in view
    for bad in (bench.PASS, "unexpected"):
        check["verdict"] = reading["verdict"] = bad
        with pytest.raises(ValueError, match="verdict"):
            run()
    doc["bench_plan_sha256"] = "old plan"
    with pytest.raises(ValueError, match="bench plan"):
        run()
