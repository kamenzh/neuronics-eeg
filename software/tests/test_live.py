"""The live view: what it shows, and that it can never slow the recorder."""

import json
import multiprocessing
import time

import numpy as np
import pytest

from neuronic_recorder import live, proto4 as p
from neuronic_recorder.device import Device
from neuronic_recorder.live import WINDOW_S, LiveView, Picture
from neuronic_recorder.sim4 import Simulator
from neuronic_recorder.transport import TcpTransport


def block(index, key=(1, 1, 0), synthetic=False, channels=12):
    index = np.asarray(index, np.int64)
    return key, synthetic, index, np.tile(index[:, None], (1, channels)).astype(float), "note"


def test_signs():
    picture = Picture()
    assert "BENCH ONLY" in picture.signs[0] and len(picture.signs) == 1
    picture.add(block([0], synthetic=True))
    assert "BENCH ONLY" in picture.signs[0] and "SYNTHETIC" in picture.signs[1]


def test_gaps_break_the_line_and_are_counted():
    picture = Picture()
    picture.add(block(range(10)))
    picture.add(block([10, 11, 15, 16]))
    picture.add(block([20]))
    assert (picture.gaps, picture.missing) == (2, 6)
    assert picture.gap_spans() == [(11, 15), (16, 20)]
    assert [picture.index[piece].tolist() for piece in picture.pieces()] == [list(range(12)), [15, 16], [20]]


def test_a_new_recording_starts_empty_and_old_samples_leave_the_window():
    picture = Picture()
    picture.add(block(range(100)))
    picture.add(block([0, 1], key=(1, 1, 1), channels=6))
    assert picture.index.tolist() == [0, 1] and picture.uv.shape == (2, 6) and picture.gaps == 0
    picture.add(block(range(2, 5000), key=(1, 1, 1), channels=6))
    assert len(picture.index) == WINDOW_S * 250 and picture.gaps == 0


def frozen_window(blocks):
    time.sleep(60)  # never takes a block


def test_a_frozen_window_costs_the_recorder_nothing(tmp_path):
    view = LiveView(frozen_window)
    with Simulator(speed=0) as sim:
        device = Device(lambda: TcpTransport("127.0.0.1", sim.port), tmp_path, lambda text: None, listener=view.show)
        key = device.start("SIM START")
        device.run(key, 60)
        end = device.stop(key)
        device.close()
    assert view.left_out > 0  # the queue was full
    recording = json.loads(next(device.capture.folder.glob("boot*/recording.json")).read_text())
    assert recording["samples_stored"] == end["samples_good"] >= 15000 and recording["samples_missing"] == 0
    longest, packet = 0.0, p.Reader().feed(p.encode(p.DATA, 0, key, b""))[0]
    content = p.Data(3, 0, 12, 255, np.arange(16), None, None, None, np.zeros((16, 12), int))
    for _ in range(300):
        began = time.perf_counter()
        view.show(packet, content)
        longest = max(longest, time.perf_counter() - began)
    assert longest < 0.05  # a full queue is not waited for
    began = time.monotonic()
    view.close()
    assert time.monotonic() - began < 5 and not view.open


def test_the_real_window_opens_and_takes_blocks():
    tkinter = pytest.importorskip("tkinter")
    try:
        tkinter.Tk().destroy()
    except tkinter.TclError:
        pytest.skip("this computer has no screen")
    view = LiveView()
    packet = p.Reader().feed(p.encode(p.DATA, 0, (1, 1, 0), b"", p.SYNTHETIC))[0]
    for n in list(range(20)) + list(range(25, 40)):
        index = np.arange(n * 16, n * 16 + 16)
        view.show(packet, p.Data(3, 0, 12, 255, index, None, None, None, p.synthetic_codes(index, 12)))
    deadline = time.monotonic() + 15
    while not view._blocks.empty() and time.monotonic() < deadline:
        time.sleep(0.05)
    assert view._blocks.empty() and view.open  # it has drawn them and is still alive
    time.sleep(0.3)
    assert view.open
    view.close()


def test_closing_the_window_is_noticed():
    view = LiveView(closes_at_once)
    deadline = time.monotonic() + 10
    while view.open and time.monotonic() < deadline:
        time.sleep(0.05)
    assert not view.open
    view.close()


def closes_at_once(blocks):
    pass


def test_window_lives_in_its_own_process():
    assert live.multiprocessing is multiprocessing and LiveView.__init__.__defaults__ == (live._window,)


def test_live_status_flags_survive_the_window_and_reset_on_new_epoch():
    picture = Picture()
    status = np.array([[0xC00006, 0xC0000B], [0xC00005, 0xC00007], [0xC00007, 0xC0000A]])
    picture.add((*block([0, 1, 2]), status, 2.0))
    assert picture.alerts == [1, 2] and picture.flagged == 2
    for reason in ("GPIO2 power-good low", "wrong slot", "near ADC rail"):
        assert reason in picture.warning
    picture.add(block(range(3, 1500)))
    assert not picture.alerts and "2 flagged samples" in picture.warning
    picture.add((*block([7, 8], key=(1, 1, 2), synthetic=True), np.full((2, 2), p.SYN), 1e5))
    assert not picture.warning and picture.missing == 7
