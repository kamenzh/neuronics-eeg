"""Offline tests. Generated windows only, with no network or EEG files."""
from dataclasses import replace
import json

import numpy as np
import pytest

import baseline as b


def generated(seed):
    rng = np.random.default_rng(seed)
    y = np.tile([0, 1, 0, 2, 0, 0], 72)
    run = np.repeat(np.arange(6), 72)
    n = len(y)
    waves = rng.normal(size=(n, 6, 8))
    return b.Windows(run, y, np.zeros(n, bool), rng.normal(size=(n, 12)) + .2 * y[:, None],
                     rng.uniform(size=n), rng.normal(size=(n, 2)), waves @ waves.transpose(0, 2, 1))


@pytest.mark.parametrize("spatial", [False, True])
def test_holdout_days_do_not_set_decisions(spatial):
    training, held = generated(31), generated(32)
    model = b.fit(training, spatial)
    report = b.evaluate(model, held)
    assert report["fit_windows"] == 288 and report["calibration_idle"] == 96
    assert np.sum(report["confusion"], axis=1).tolist() == [288, 72, 72]
    # Changing every evaluation label changes the score sheet rows only.
    swapped = b.evaluate(model, replace(held, y=np.array([0, 2, 1])[held.y]))
    assert swapped["confusion"] == [report["confusion"][i] for i in [0, 2, 1]]
    assert swapped["forced_choice"] == [report["forced_choice"][i] for i in [0, 2, 1]]
    # Eye signals and ground truth artifact tags play no part in predictions.
    noisy = b.evaluate(model, replace(held, artifact=~held.artifact, eog_span=held.eog_span * 1e6))
    for k in ("confusion", "forced_choice", "vetoed_task", "vetoed_idle"):
        assert noisy[k] == report[k]
    assert b.metrics([noisy])["unflagged_accuracy"] is None
    assert b.metrics([noisy])["eog_screened_accuracy"] is None
    # Calibration is pre-cue-only. All task data from runs 5 and 6 can change.
    other = (training.run >= 4) & (training.y > 0)
    changed = generated(31)
    for x in (changed.eeg, changed.quality, changed.eog_span, changed.covariance):
        x[other] *= 10000
    assert b.evaluate(b.fit(changed, spatial), held) == report


def test_fit_rejects_bad_splits():
    training = generated(99)
    for damaged in (replace(training, artifact=training.y == 1), replace(training, run=training.run // 2)):
        with pytest.raises(ValueError, match="split"):
            b.fit(damaged, True)


def test_timing_and_channel_isolation():
    # Build one complete run once. Sample 1 in the .mat file is array row 0.
    x = np.zeros((48 * 1450, 25), dtype=np.float32)
    run = dict(trial=np.arange(48) * 1450 + 1, X=x, fs=250, y=np.tile([1, 2, 3, 4], 12),
               artifacts=np.zeros(48, int), classes=["left hand", "right hand", "feet", "tongue"])
    x[49, 1], x[50, 1], x[449, 1], x[450, 1] = -100, -3, 7, 100
    x[1049, 17], x[1050, 17], x[1449, 17] = 100, -2, 3
    x[:, 0] = np.arange(len(x))
    x[55, 24] = 1234
    windows = b.extract([run] * 6)
    assert windows.quality[:2, 0].tolist() == [10, 5]
    assert windows.eog_span[:2].tolist() == [1234, 0]
    assert windows.eeg.shape == (432, 12)
    assert windows.y[:6].tolist() == [0, 1, 0, 2, 0, 0]
    assert np.bincount(windows.run).tolist() == [72] * 6
    x[100, 1] = np.nan
    with pytest.raises(ValueError, match="nonfinite"):
        b.extract([run] * 6)
    for damage in ({"fs": 200}, {"X": x[:, :-1]}, {"y": np.ones(48, int)},
                   {"trial": np.zeros(48, int)}, {"artifacts": np.full(48, 2)}):
        with pytest.raises(ValueError, match="unexpected"):
            b.extract([{**run, **damage}] * 6)
    with pytest.raises(ValueError, match="six"):
        b.extract([run] * 5)


def test_refuse_unreviewed_bytes_and_duplicate_pairs(tmp_path, monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("unverified file opened or unexpected network request")
    monkeypatch.setattr(b, "loadmat", forbidden)
    monkeypatch.setattr(b, "urlopen", forbidden)
    (tmp_path / "A01T.mat").write_bytes(b"bad")
    with pytest.raises(ValueError, match="different"):
        b.benchmark(tmp_path, [1])
    with pytest.raises(ValueError, match="unique"):
        b.benchmark(tmp_path, [1, 1])
    with pytest.raises(ValueError, match="outside"):
        b.benchmark(b.HERE, [1], True)


def test_published_metrics_are_consistent():
    saved = json.loads((b.HERE / "results.json").read_text())
    assert saved["pairs"] == 9
    for name in ("spectral", "exploratory_csp"):
        r = saved[name]
        m = np.array(r["confusion"])
        assert m.sum(axis=1).tolist() == [2592, 648, 648]
        assert r["forced_accuracy"] == pytest.approx(np.trace(r["forced_confusion"]) / 1296)
        assert r["correct_command_rate"] == pytest.approx((m[1, 1] + m[2, 2]) / 1296)
        assert r["correct_command_rate"] + r["wrong_command_rate"] + r["abstention_rate"] == pytest.approx(1)
        assert r["false_commands_per_idle_proxy_minute"] == pytest.approx(m[0, 1:].sum() / 69.12)


def test_paired_sensitivity_keeps_people_together():
    def case(name, left, idle):
        return {"pair": name, "confusion": [[288 - idle, idle, 0], [72 - left, left, 0], [72, 0, 0]]}

    first = [case("a", 0, 0), case("b", 36, 8)]
    second = [case("b", 36, 0), case("a", 72, 0)]
    comparison = b.paired_sensitivity(first, second)
    assert comparison == b.paired_sensitivity(first, second[::-1])
    correct = comparison["correct_command_pp"]
    assert correct["mean_delta"] == 25
    assert correct["participants_lower_equal_higher"] == [0, 1, 1]
    assert correct["omit_one_range"] == correct["bootstrap_percentile_95"] == [0, 50]
    assert comparison["false_per_proxy_minute"]["mean_delta"] == pytest.approx(-4 / 7.68)
    assert comparison["wrong_command_pp"]["omit_one_range"] == [0, 0]
    for broken in ([], second[:1], second[:1] * 2, [second[0], case("c", 1, 3)],
                   [second[0], case("a", 73, 0)]):
        with pytest.raises(ValueError):
            b.paired_sensitivity(first, broken)


def test_published_paired_differences():
    saved = json.loads((b.HERE / "results.json").read_text())
    first, second = saved["spectral"], saved["exploratory_csp"]
    for column, metric, scale in (("correct_command_pp", "correct_command_rate", 100),
                                  ("wrong_command_pp", "wrong_command_rate", 100),
                                  ("false_per_proxy_minute", "false_commands_per_idle_proxy_minute", 1)):
        stats = saved["spatial_minus_spectral"][column]
        assert sum(stats["participants_lower_equal_higher"]) == 9
        assert stats["mean_delta"] == pytest.approx(scale * (second[metric] - first[metric]))
        lo, hi = stats["omit_one_range"]
        assert lo <= stats["mean_delta"] <= hi
