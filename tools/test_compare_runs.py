"""Protocol-4 synthetic recordings. No ports, lab equipment or private files."""
from dataclasses import replace
import json

import numpy as np
import pytest

import compare_runs as compare
from rehearse import exercise
from review_bench import Timing, recording
from neuronic_recorder.offline import Sample


def test_ticks_exact_across_blocks_and_large_start():
    for skew in (118, 119):
        t = Timing(["base", "expansion"])
        for i in range(501):
            base = 2**60 + i * 320000
            t.add(Sample(i, (base, base + skew), (), ()))
        assert t.stats(t.periods["base"]) == (4000, 4000, 4000, 0)
        assert bool(list(t.concerns())) == (skew == 119)
    t.add(Sample(509, (base + 2880000, base + 2880000), (), ()))
    assert t.periods["base"].total() == 500 and t.gapped


def test_comparison_replays_both_raw_files_and_labels_units(tmp_path):
    a = exercise(tmp_path, 1)
    b = exercise(tmp_path, 2)
    out = tmp_path / "report.html"
    cli = [str(a), str(b), "--out", str(out), "--setup", "<x>"]
    compare.main(cli)
    text = out.read_text(encoding="utf-8")
    assert "SYNTHETIC" in text and "nominal µV" not in text and "&lt;x&gt;" in text
    assert text.count("+0.00%") == 6 and text.count("<polyline") == 12
    with pytest.raises(SystemExit):
        compare.main(cli)
    saved = a / "recording.json"
    old = saved.read_bytes()
    doc = json.loads(old)
    doc["synthetic"] = False
    saved.write_text(json.dumps(doc), encoding="utf-8")
    with pytest.raises(ValueError, match="Replay differs"):
        compare.read_run(a)
    saved.write_bytes(old)
    raw = a.parent / "raw.bin"
    wire = bytearray(raw.read_bytes())
    wire[100] ^= 1
    raw.write_bytes(wire)
    with pytest.raises(ValueError, match="Replay differs"):
        compare.read_run(a)


def test_different_runs_and_units(tmp_path):
    run = compare.read_run(exercise(tmp_path, 1, 3))
    assert run.power.argmax(axis=0).tolist() == list(range(4, 49, 4))
    # Each channel samples 250 / gcd(250, frequency) equally spaced phases.
    stride = np.gcd(250, np.arange(1, 13))
    phases = 250 // stride
    means = stride * (phases ** 2 // 4) / phases
    np.testing.assert_allclose(run.offsets, (means - 62) * 18)
    assert run.timing.max_skew == 4 and len(run.rms) == 12
    with pytest.raises(ValueError, match="independent"):
        compare.comparison(run, run, "x")
    other = replace(run, raw="x", info=dict(run.info, tables_sha256={}))
    for key, value in (("boards", 1), ("synthetic", False), ("mode", "TEST"), ("bias", 1), ("gain", 6)):
        with pytest.raises(ValueError, match="Different"):
            compare.comparison(run, replace(other, info=dict(other.info, **{key: value})), "x")
    screen = compare.comparison(replace(run, rms=np.zeros(12)), other, "check")
    assert screen.count("undefined") == 12


@pytest.mark.parametrize("fault", [dict(drop=True), dict(shift=-39), dict(skew=119), dict(count=15499)])
def test_bad_repeat_is_never_compared(tmp_path, fault):
    folder = exercise(tmp_path, 2, 3, **fault)
    with pytest.raises(ValueError):
        compare.read_run(folder)
    if "count" not in fault:
        assert "Spectrum withheld" in recording(folder)


def test_release_metadata_and_readback_masks_in_memory():
    # A fixture for the validation function only. No non-synthetic recording is generated.
    image = bytearray(24)
    image[0:4] = [0x3D, 0x96, 0xC0, 0xE8]
    image[5:11] = [0x50] * 6
    image[20] = 0x7F
    hello = dict(synthetic=False, dirty=False, build="release", firmware="fixture", git="abc", protocol=4)
    cfg = dict(slot=1, registers=image.hex(" "))
    info = dict(hello=hello, boards=1, configs=[cfg], debug_build=False)
    compare.check_settings(info)
    for address, mask in [(0, 1), (1, 4), (2, 16), (3, 4), (4, 1), (5, 16), (13, 1), (20, 32), (23, 1)]:
        wrong = image.copy()
        wrong[address] ^= mask
        with pytest.raises(ValueError, match="readback"):
            compare.check_settings(dict(info, configs=[dict(cfg, registers=wrong.hex(" "))]))
    for change in (dict(dirty=True), dict(synthetic=True), dict(git="unknown"), dict(build="debug")):
        with pytest.raises(ValueError, match="HELLO"):
            compare.check_settings(dict(info, hello=dict(hello, **change)))
    with pytest.raises(ValueError, match="one CONFIG"):
        compare.check_settings(dict(info, boards=3))
    image[3] |= 1
    image[20] = 0xAF
    compare.check_settings(dict(info, boards=3, configs=[cfg, dict(slot=2, registers=image.hex(" "))]))
