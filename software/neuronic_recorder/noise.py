"""Noise from 0.5 to 40 Hz in uV rms, for bench test G.

Method, the same for every step so that steps can be compared:

1. The first 2 s of a recording are thrown away (the caller does this with START_CUT_S).
2. The signal is cut into pieces of 4 s that overlap by half. Pieces never cross a gap and never join two recordings.
3. A straight line is taken away from each piece. That removes offset and slow drift. The line is fitted with the
   window of point 4 as weight, so that a strong 50 Hz hum cannot tilt it.
4. Each piece gets a Hann window and a Fourier transform. The powers of all pieces are averaged (Welch's method).
   The scale is chosen so that white noise of 1 uV rms gives 1 uV rms over the whole band up to 125 Hz.
5. The power from 0.5 to 40 Hz is added up. The two bins on the edges count half, so a sine exactly on an edge
   reads 3 dB low, and white noise is counted over exactly 39.5 Hz. The square root is the result.

There is no filter, so nothing has to settle and short pieces are treated like long ones.
"""

from __future__ import annotations

import numpy as np

BAND_HZ = (0.5, 40.0)
SPS = 250
PIECE = 4 * SPS  # 4 s: steps of 0.25 Hz
START_CUT_S = 2


def spectrum(uv: np.ndarray) -> tuple[np.ndarray, int]:
    """Mean power per bin of 0.25 Hz in uV^2, and the number of pieces. `uv` is samples x channels, without gaps."""
    uv = np.asarray(uv, dtype=float)
    if len(uv) < PIECE:
        raise ValueError(f"at least {PIECE} samples without a gap are needed, there are {len(uv)}")
    window = np.hanning(PIECE + 1)[:-1, None]
    ramp = (np.arange(PIECE)[:, None] - PIECE / 2) / PIECE  # zero where the window is highest
    total, starts = 0.0, range(0, len(uv) - PIECE + 1, PIECE // 2)
    for start in starts:
        piece = uv[start : start + PIECE]
        piece = piece - (window * piece).sum(axis=0) / window.sum()
        piece = piece - ramp * (window * ramp * piece).sum(axis=0) / (window * ramp**2).sum()
        total = total + np.abs(np.fft.rfft(piece * window, axis=0)) ** 2
    power = 2 * total / len(starts) / (PIECE * (window**2).sum())
    power[0] /= 2
    power[-1] /= 2
    return power, len(starts)


def band_power(power: np.ndarray, low: float, high: float) -> np.ndarray:
    """Power from `low` to `high` Hz in uV^2, bins on the edges count half."""
    frequency = np.arange(len(power)) * SPS / PIECE
    weight = ((frequency > low) & (frequency < high)) + 0.5 * np.isin(frequency, (low, high))
    return (power * weight[:, None]).sum(axis=0)


def noise_uv(uv: np.ndarray) -> np.ndarray:
    """uV rms from 0.5 to 40 Hz for each channel."""
    return np.sqrt(band_power(spectrum(uv)[0], *BAND_HZ))


def noise_of_blocks(blocks: list[np.ndarray]) -> np.ndarray:
    """The same for separate blocks. Their powers are averaged, the blocks are never joined into one signal."""
    parts = [spectrum(block) for block in blocks]
    pieces = sum(count for _, count in parts)
    return np.sqrt(band_power(sum(power * count for power, count in parts) / pieces, *BAND_HZ))


def common_share(uv: np.ndarray) -> float:
    """Part of the noise power that all channels have in common, 0 to 1: power of the mean / mean of the powers."""
    own = band_power(spectrum(uv)[0], *BAND_HZ).mean()
    common = band_power(spectrum(uv.mean(axis=1, keepdims=True))[0], *BAND_HZ)[0]
    return float(common / own) if own else 0.0


def reduction_db(before: np.ndarray, after: np.ndarray, frequency: float = 50.0) -> tuple[np.ndarray, np.ndarray]:
    """How much smaller a sine became, per channel, in dB. Also how far it stood above the noise before, in dB.

    The power is taken over 2 Hz around the sine, so a generator that is 0.5 Hz off does not matter.
    """
    def line(uv):
        power = spectrum(uv)[0]
        return (band_power(power, frequency - 1, frequency + 1),
                band_power(power, frequency - 4, frequency - 2) + 1e-12)

    (power_before, floor), (power_after, _) = line(before), line(after)
    return 10 * np.log10(power_before / (power_after + 1e-12)), 10 * np.log10(power_before / floor + 1e-12)
