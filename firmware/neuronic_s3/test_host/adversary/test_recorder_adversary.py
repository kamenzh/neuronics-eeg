"""Adversarial unit tests for the PC recorder (software/neuronic_recorder).

Checks edge cases derived from PROTOCOL.md, SPEC.md and BENCH.md.
Real bugs found in the PC program are marked xfail with clear names and reproducers.
Simulation only. Nothing here has run on real hardware.
"""

from __future__ import annotations

from pathlib import Path
import sys
from unittest.mock import MagicMock

import numpy as np
import pytest

ADV_DIR = Path(__file__).resolve().parent
REPO_ROOT = ADV_DIR.parents[3]
SOFTWARE_DIR = REPO_ROOT / "software"
if str(SOFTWARE_DIR) not in sys.path:
    sys.path.insert(0, str(SOFTWARE_DIR))

from neuronic_recorder import bench as bench_mod, proto4 as p
from neuronic_recorder.device import Samples


@pytest.mark.xfail(strict=True, reason="Bug in bench.py:275 start_c3() crashes with TypeError when BEGIN packet was lost (samples.begin is None)")
def test_xfail_bench_start_c3_crashes_when_begin_packet_lost(tmp_path: Path) -> None:
    """device.py:181 allows recordings to continue when BEGIN is lost (samples.begin=None),
    but bench.py:275 unconditionally indexes samples.begin['ticks'], crashing with TypeError
    instead of marking first_drdy as INVALID / NOT DONE."""
    b = bench_mod.Bench(tmp_path / "board_x", "x", "base", connect=lambda: None, ask=lambda _: "1.2", say=lambda *_: None)
    b.device = MagicMock()
    b.device.mark.return_value = 0
    b.device.since.return_value = []
    b.wake = lambda: None
    b.reading = lambda *a, **kw: 1.2
    b.check_registers = lambda *a, **kw: None
    b.check_periods = lambda *a, **kw: None

    # Construct a Samples object with begin=None (as happens when BEGIN packet is dropped over Wi-Fi)
    data = p.Data(
        boards=1,
        mode=0,
        gain=12,
        bias=255,
        index=np.array([0, 1, 2], dtype=np.uint32),
        t1=np.array([1000000, 1320000, 1640000], dtype=np.uint64),
        t2=None,
        status=np.full((3, 1), 0xC00007, dtype=np.int32),
        codes=np.zeros((3, 6), dtype=np.int32),
    )
    b.record = lambda *a, **kw: Samples(key=(1, 1, 0), synthetic=False, begin=None, end={"cause": 0}, data=data)

    # Should mark first_drdy INVALID/NOT DONE cleanly, NOT crash with TypeError!
    b.start_c3()
    assert any(c["verdict"] in (bench_mod.INVALID, bench_mod.NOT_DONE) for c in b.checks)


@pytest.mark.xfail(strict=True, reason="Bug in bench.py:600 ten_minutes_wifi() divides by zero when only 1 sample arrived")
def test_xfail_bench_e7_divides_by_zero_on_single_sample(tmp_path: Path) -> None:
    """In E7 (Wi-Fi off), if only 1 sample arrived in samples.data, index[-1] - index[0] == 0
    causes ZeroDivisionError at bench.py:600 instead of Unusable/INVALID."""
    b = bench_mod.Bench(tmp_path / "board_y", "y", "stack", connect=lambda: None, ask=lambda _: "", say=lambda *_: None)
    b.device = MagicMock()
    b.wake = lambda: None
    b.counters = lambda: {k: 0 for k in bench_mod.ERROR_COUNTERS}
    b.wifi_window = lambda mode, secs: (1000, 1000 + secs * p.TICKS_PER_S)

    data = p.Data(
        boards=3,
        mode=0,
        gain=12,
        bias=255,
        index=np.array([0], dtype=np.uint32),
        t1=np.array([2000000], dtype=np.uint64),
        t2=np.array([2000000], dtype=np.uint64),
        status=np.array([[0xC00007, 0xC0000B]], dtype=np.int32),
        codes=np.zeros((1, 12), dtype=np.int32),
    )

    def fake_record(secs, during=None):
        if during:
            during((1, 1, 0))
        return Samples(
            key=(1, 1, 0),
            synthetic=False,
            begin={"ticks": 1000},
            end={"cause": 0, "end_ticks": 48_000_000_000, "samples_read": 1, "last_good": 0},
            data=data,
        )

    b.record = fake_record
    # Should raise Unusable or record INVALID/NOT DONE, NOT crash with ZeroDivisionError!
    try:
        b.ten_minutes_wifi("OFF")
    except bench_mod.Unusable:
        pass
