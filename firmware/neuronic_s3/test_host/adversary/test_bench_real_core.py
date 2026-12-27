"""The guided bench steps of the PC program against the REAL firmware core with the board model.

The simulator of the PC program is written by hand, so it can differ from the firmware. Council round 2 found that in this
way: it sent CONFIG before READY, the firmware sends it after. Here every step from C3 to G10 runs with the code that is
flashed (components/neuronic_core, components/neuronic_app/src/link.c), over TCP. `main/` and the radio are not in it.

Simulation only. Nothing here has run on real hardware.
"""

from __future__ import annotations

import dataclasses
import os
from pathlib import Path
import re
import subprocess
import sys

import pytest

ADV_DIR = Path(__file__).resolve().parent
SOFTWARE = ADV_DIR.parents[3] / "software"
SERVER = ADV_DIR / "build" / ("e2e_server.exe" if os.name == "nt" else "e2e_server")
sys.path[:0] = [str(SOFTWARE), str(SOFTWARE / "tests")]

from neuronic_recorder import device as device_module  # noqa: E402
from neuronic_recorder.bench import FAIL, PASS, Bench  # noqa: E402
from neuronic_recorder.device import Device  # noqa: E402
from neuronic_recorder.transport import TcpTransport  # noqa: E402
from test_bench4 import GOOD, STEP, OneByOne  # noqa: E402

BASE_FAILS, EXPANSION_FAILS, WIRE_OPEN, CHIP_GONE = 1, 2, 3, 15  # sim_fault_kind_t


class Person:
    """Answers with good readings and does to the board model what the program asks for."""

    def __init__(self, port: int, setup: str) -> None:
        self.port, self.said = port, []
        self.good = [*GOOD, (r"Current of the EEG supply", "45" if setup == "base" else "85")]
        self.bench: Bench | None = None

    def do(self, line: str) -> None:
        if self.bench.device:
            self.bench.device._transport.send(line.encode() + b"\n")

    def ask(self, question: str) -> str:
        if re.search("Take the 100 ohm|EEG supply on again|wire back", question):
            self.do("FAULT 0 0")
        if "wrong order on purpose" in question:
            self.do("POWER")
        for pattern, answer in self.good:
            if re.search(pattern, question):
                return answer() if callable(answer) else answer
        raise AssertionError(f"nobody expected this question: {question}")

    def say(self, text: str) -> None:
        self.said.append(text)
        if "NOW:" not in text:
            return
        if "host supply off" in text:
            self.do("POWER")
        elif "RUN_OK wire" in text:
            self.do(f"FAULT {WIRE_OPEN} 0")
        else:
            self.do(f"FAULT {EXPANSION_FAILS if 'TP8 of the expansion to' in text else BASE_FAILS} 0")


@pytest.fixture
def world(tmp_path, monkeypatch):
    monkeypatch.setattr(device_module, "RETRY_S", 0.05)
    opened = []

    def make(setup: str, speed: int, signal: str = "quiet", transport=None):
        server = subprocess.Popen([str(SERVER), "--boards", "1" if setup == "base" else "2", "--speed", str(speed), "--signal", signal,
                                   "--firmware-version", "0.1", "--max-wall-s", "100"], stdout=subprocess.PIPE, text=True)
        port = int(server.stdout.readline().split()[1])
        person = Person(port, setup)
        connect = (lambda: transport(port)) if transport else (lambda: TcpTransport("127.0.0.1", port))
        person.bench = Bench(tmp_path / f"{setup}{len(opened)}", "real core", setup, connect, person.ask, person.say)
        opened.append((person.bench, server))
        return person.bench, person

    yield make
    for bench, server in opened:
        try:
            bench.close()
        finally:
            server.kill()
            server.wait()
            server.stdout.close()


def run(bench: Bench, step: str, parts: int | None = None) -> None:
    bench.run(dataclasses.replace(STEP[step], parts=STEP[step].parts[:parts], stack_parts=()))
    name = step if len(STEP[step].setups) == 1 else f"{step} ({bench.setup})"
    done = bench.state["steps"][name]["parts"]
    wrong = [(part, c["what"], c["verdict"], c["value"], c["note"]) for part, content in done.items()
             for c in content["checks"] if c["verdict"] != PASS]
    assert not wrong and len(done) == len(STEP[step].parts[:parts])


# speed 100: one start takes 0.12 s, ten minutes 6 s
@pytest.mark.parametrize("setup, step", [
    ("base", "C3"), ("base", "C4"), ("base", "C5.1"), ("base", "C5.2"), ("base", "C6"),
    ("stack", "E3"), ("stack", "E4"), ("stack", "E5"), ("stack", "E6"), ("stack", "E7"), ("stack", "E8"),
    ("stack", "F1"), ("stack", "F2"), ("stack", "F3"), ("stack", "F4"), ("stack", "F5"), ("stack", "F6"), ("stack", "G4"),
    ("base", "G5"), ("stack", "G5"), ("base", "G6"), ("stack", "G6"), ("base", "G7"), ("stack", "G8")])
def test_a_good_board_passes(world, setup, step):
    bench, _ = world(setup, 100)
    run(bench, step)
    if step == "E7":
        parts = bench.state["steps"]["E7"]["parts"]
        assert len(parts) == 2
        for part in parts.values():
            assert part["data"]["health"]["flash_writes_refused"] == 0
            assert part["data"]["health"]["heap"] is None
            assert part["data"]["health_review"] == "incomplete"


@pytest.mark.parametrize("setup", ["base", "stack"])
def test_noise_steps(world, setup):
    bench, _ = world(setup, 100)
    for step in ("G1", "G2", "G3", "G10"):
        run(bench, step)


@pytest.mark.parametrize("setup", ["base", "stack"])
def test_g9_sees_that_bias_makes_50_hz_smaller(world, setup):
    bench, _ = world(setup, 100, signal="hum")
    run(bench, "G9")


@pytest.mark.parametrize("setup, step, question, answer", [
    ("base", "C3", "C24 pad 1 at", "1.18"), ("base", "C3", "C42 pad 1", "4.5"), ("stack", "E3", "TP5 of the exp", "5"),
    ("base", "C5.1", "TP6 of", "3.3"), ("stack", "E8", "Is TP9 of the exp", "yes")])
def test_a_short_fault_while_the_person_reads_is_not_silent(world, setup, step, question, answer):
    """The board starts again by itself, so all later checks are good. But a supply that fails is not."""
    bench, person = world(setup, 100)

    def slip():
        device = bench.device
        mark = device.mark()
        person.do(f"FAULT {BASE_FAILS} 100")
        assert device.wait(device_module.p.STATE, 10, mark, lambda _, c: c["fault"])
        assert device.wait(device_module.p.STATE, 10, mark, lambda _, c: c["state"] == device_module.p.READY)
        return answer

    person.good.insert(0, (question, slip))
    assert bench.run(dataclasses.replace(STEP[step], parts=STEP[step].parts[:1])) == FAIL
    assert "RUN_OK_FELL" in bench.state["steps"][step]["parts"][STEP[step].parts[0][0]]["checks"][-1]["note"]


@pytest.mark.parametrize("step, question, answer", [("C3", "C24 pad 1 at", "1.18"), ("G5", "R20 pad 1, the", "2.5")])
def test_a_chip_that_stops_answering_is_explained(world, step, question, answer):
    bench, person = world("base", 100)
    person.good.insert(0, (question, lambda: person.do(f"FAULT {CHIP_GONE} 0") or answer))
    assert bench.run(STEP[step]) == FAIL
    part, = bench.state["steps"][step if step == "C3" else "G5 (base)"]["parts"].values()
    assert part["checks"][-1]["what"] == "the board reported a fault" and part["checks"][-1]["value"] == 20
    assert len(part["checks"][-1]["note"]) > 60


def test_sleep_waits_for_the_end_of_the_recording(world):
    """At real speed: the core answers SLEEP at once, but needs up to 24 ms more and refuses MODE until then."""
    bench, person = world("base", 1)
    device = Device(bench._connect, say=lambda text: None)
    try:
        device.wake(1)
        device.start()
        device.sleep()
        device.command("MODE NORMAL 12")
    finally:
        device.close()


@pytest.mark.parametrize("setup, step, parts", [("base", "C3", 1), ("base", "C5.1", 4), ("stack", "E3", 1), ("stack", "E8", 4),
                                                ("base", "C6", 1), ("stack", "G6", 2)])
def test_every_packet_arrives_on_its_own(world, setup, step, parts):
    """Real Wi-Fi does not deliver READY and the packets after it in one piece."""
    bench, _ = world(setup, 10, transport=OneByOne)
    run(bench, step, parts)
