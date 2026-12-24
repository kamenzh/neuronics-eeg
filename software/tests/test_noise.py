"""The noise method against signals whose size is known."""

import numpy as np
import pytest

from neuronic_recorder import noise

T = np.arange(60 * 250) / 250


def sine(frequency, rms=1.0, phase=0.3):
    return rms * 2**0.5 * np.sin(2 * np.pi * frequency * T + phase)[:, None]


def white(rms, channels=6, seed=1):
    return np.random.default_rng(seed).normal(0, rms, (len(T), channels))


def test_white_noise_of_known_size():
    # 1 uV rms up to 125 Hz has sqrt(39.5 / 125) uV rms from 0.5 to 40 Hz. 60 s give about 1.5 % scatter.
    values = noise.noise_uv(white(1.0, 200))
    assert values.mean() == pytest.approx((39.5 / 125) ** 0.5, rel=0.005)
    assert values.std() / values.mean() < 0.02


def test_all_power_of_white_noise_is_counted():
    uv = white(3.0, 50)
    power = noise.spectrum(uv)[0]
    assert power.sum(axis=0).mean() == pytest.approx(9.0, rel=0.01)


@pytest.mark.parametrize("frequency", [1, 3.3, 10, 10.13, 25, 39])
def test_sine_inside_the_band_keeps_its_size(frequency):
    assert noise.noise_uv(sine(frequency, 2.0)) == pytest.approx(2.0, rel=0.01)


@pytest.mark.parametrize("frequency", [0.5, 40])
def test_sine_on_the_edge_is_3_db_down(frequency):
    assert noise.noise_uv(sine(frequency)) == pytest.approx(0.5**0.5, rel=0.03)


@pytest.mark.parametrize("frequency, most", [(41, 0.001), (45, 0.001), (50, 0.001), (100, 0.001), (0.05, 0.05), (0.1, 0.15)])
def test_sine_outside_the_band_disappears(frequency, most):
    assert noise.noise_uv(sine(frequency)) < most


def test_offset_and_drift_do_not_count():
    clean = white(0.89)
    dirty = clean + 187_000.0 + 50.0 * T[:, None]  # half of the range at gain 12, and 3 mV of drift in a minute
    assert noise.noise_uv(dirty) == pytest.approx(noise.noise_uv(clean), rel=1e-4)


def test_large_50_hz_does_not_leak_into_the_band():
    clean = white(0.89)
    assert noise.noise_uv(clean + sine(50, 1000)) == pytest.approx(noise.noise_uv(clean), rel=0.05)


def test_blocks_are_averaged_and_never_joined():
    uv = white(1.0, 100)
    blocks = [uv[at : at + 1000] + 1000 * n for n, at in enumerate(range(0, 15000, 1000))]  # every block has another offset
    assert noise.noise_of_blocks(blocks).mean() == pytest.approx((39.5 / 125) ** 0.5, rel=0.01)
    assert noise.noise_uv(np.concatenate(blocks)).mean() > 10  # what joining them would do
    assert noise.noise_of_blocks([uv]) == pytest.approx(noise.noise_uv(uv))


def test_blocks_count_by_their_length():
    quiet, loud = white(1.0, 50)[:1000], white(3.0, 50, 2)[:3000]  # 1 piece and 5 pieces
    expected = ((1 * 1 + 5 * 9) / 6 * 39.5 / 125) ** 0.5
    assert noise.noise_of_blocks([quiet, loud]).mean() == pytest.approx(expected, rel=0.03)


def test_too_short_is_refused():
    with pytest.raises(ValueError, match="1000 samples"):
        noise.noise_uv(np.zeros((999, 1)))


def test_common_share():
    own, common = white(1.0), white(1.0, 1, 2)
    assert noise.common_share(np.tile(common, 6)) == pytest.approx(1.0)
    assert noise.common_share(own) == pytest.approx(1 / 6, abs=0.02)
    assert noise.common_share(own + common) == pytest.approx((1 + 1 / 6) / 2, abs=0.03)


@pytest.mark.parametrize("db", [12, 16, 21, 30])
@pytest.mark.parametrize("frequency", [50, 49.6])
def test_reduction_of_50_hz_in_db(db, frequency):
    noise_floor = white(0.5, 1)
    before, after = sine(frequency, 100) + noise_floor, sine(frequency, 100 / 10 ** (db / 20)) + noise_floor
    reduction, above = noise.reduction_db(before, after)
    assert reduction[0] == pytest.approx(db, abs=0.1) and above[0] > 40


def test_reduction_sees_that_there_is_no_50_hz():
    assert noise.reduction_db(white(1.0, 1), white(1.0, 1, 2))[1][0] < 5
