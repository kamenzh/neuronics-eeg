"""The bench program with a scripted person and a simulated board.

The simulator is told here to look like a real board (`pretend_real`), because PASS can only be tested then.
From the command line that is impossible, and test_app.py checks it.
"""

import dataclasses
import json
import re
import threading
import time

import numpy as np
import pytest

from neuronic_recorder import bench as bench_module, device as device_module, noise
from neuronic_recorder.bench import (FAIL, INVALID, NOT_DONE, PASS, SIMULATED, STEPS, Bench, StopStep, overall, read_number,
                                     step_verdict, yes_no)
from neuronic_recorder.limits import LIMITS, SAFETY
from neuronic_recorder.sim4 import Simulator
from neuronic_recorder.transport import TcpTransport

STEP = {step.id: step for step in STEPS}
UV = 4.5e6 / 12 / 8388608  # one code at gain 12
TABLE = np.random.default_rng(5).normal(0, 0.5 / (39.5 / 125) ** 0.5 / UV, (1 << 16, 12))  # 0.5 uV from 0.5 to 40 Hz

GOOD = [  # question -> reading, first match counts
    (r"C24 pad 1 at the end", "1,18"), (r"C42 pad 1, the left", "4.50 V"), (r"TP5 minus|TP6 minus|minus TP5", "0,05"),
    (r"TP5 of", "5,00"), (r"TP6 of", "3.30"), (r"TP8 of the \w+,", "3.3"), (r"Set the EEG supply to 8.0", "8.02"),
    (r"Set the EEG supply to 9.0", "8,98"), (r"last clock edge at", "3"), (r"fall of RUN_OK", "6.5"),
    (r"clock edge to CS high", "3.4"), (r"same chip", "2.5"), (r"between CS1", "1.2"), (r"DRDY edge", "4"),
    (r"R20 pad 1, the left", "2.52"), (r"height of the step", "-0.19"), (r"Overshoot", "4"), (r"quiet with", "2.1"),
    (r"back at half", "1.5"), (r"Room temp", "21"), (r"Instruments", "meter, 0.5 %"), (r"EEG supply \(Enter", "8.5 V, 100 mA"),
    (r"Remaining positive uncertainty", "0.01"),
    (r"Serial or physical label of the base", "B01"), (r"Serial or physical label of the expansion", "E01"),
    (r"at 10 and at 40", "no"), (r"\[yes / no", "yes"), (r"press Enter", ""),
]


class Person:
    """Answers questions and makes the faults that the program asks for.

    This person has a scope with two probes, as the steps say. So a picture shows two points and one event, and only
    while the board was recording. A question about anything else cannot be answered honestly and ends the test."""

    def __init__(self, sim, answers=()):
        self.sim, self.answers, self.asked, self.said = sim, [*answers, *GOOD], [], []
        self.probes, self.pictures = None, []
        self.make_fault = lambda: sim.fault(1, stuck=True)

    def look_at_the_scope(self, question):
        if placed := re.search(r"Probe 1 on (.+?), probe 2 on (.+?)(?: of the base)?,", question):
            assert self.sim.state == 0, "the board must sleep while the probes move"
            self.probes, self.pictures = placed.groups(), []
        wanted = None
        if pair := re.search("Largest corrected signed value of (.+) minus (.+), in V", question):
            wanted = pair.groups()
            assert self.probes == wanted, question
        elif signal := re.search("time from the fall of TP8 to the .+ at (TP[0-9]+)", question):
            wanted = signal[1]
            assert self.probes[0].startswith("TP8 of the ") and self.probes[1] == wanted, question
        if wanted:
            assert self.pictures == ["recording"], f"{question}: {self.pictures}"

    def ask(self, question):
        self.asked.append(question)
        self.look_at_the_scope(question)
        if re.search("Take the 100 ohm|EEG supply on again|wire back", question):
            self.sim.repair()
        if re.search("EEG supply off as well|wrong order on purpose", question):
            self.sim.power_cycle()
        for pattern, answer in self.answers:
            if re.search(pattern, question):
                return answer() if callable(answer) else answer
        raise AssertionError(f"nobody expected this question: {question}")

    def say(self, text):
        self.said.append(text)
        if "NOW:" in text:
            self.pictures.append("recording" if self.sim._recording else "not recording")
            if "host supply off" in text:
                self.sim._requests.append(self.sim._disconnect)
            else:
                self.make_fault()


def board_signal(sim):
    """0.5 uV of noise, a little offset, and 50 Hz that BIAS makes smaller."""
    def signal(index, channels):
        codes = TABLE[index % len(TABLE), :channels] + 200 * np.arange(channels)
        if sim.hum:
            size = sim.hum / 10 ** ((18 if channels == 6 else 15) / 20 * (sim.bias == 6))
            codes[:, 0] += size / UV * np.sin(2 * np.pi * 50 * index / 250 + 0.4)
        return np.rint(codes).astype(int)
    return signal


@pytest.fixture
def world(tmp_path, monkeypatch):
    """Gives a function that makes a bench with its board and person."""
    monkeypatch.setattr(device_module, "RETRY_S", 0.05)
    opened = []

    def make(setup="base", answers=(), speed=400, folder="b", hum=0, **more):
        sim = Simulator(boards=1 if setup == "base" else 2, speed=speed, **({"pretend_real": True} | more))
        sim.hum = hum
        if "signal" not in more:
            sim.signal = board_signal(sim)
        sim.__enter__()
        person = Person(sim, [*answers, (r"Current of the EEG supply", "45" if setup == "base" else "85")])
        bench = Bench(tmp_path / folder, "base | 1", setup, lambda: TcpTransport("127.0.0.1", sim.port), person.ask, person.say)
        opened.append((bench, sim))
        return bench, person, sim

    yield make
    for bench, sim in opened:
        bench.close()
        sim.__exit__()


def checks(bench, name, part=None):
    parts = bench.state["steps"][name]["parts"]
    return [c for key, content in parts.items() if part in (None, key) for c in content["checks"]]


def problems(bench, name):
    return [c for c in checks(bench, name) if c["verdict"] != PASS]


CASES = [(step.id, setup) for step in STEPS for setup in step.setups]


@pytest.mark.parametrize("step, setup", [c for c in CASES if c[0] not in ("G2", "G3", "G10")])
def test_a_good_board_passes(world, step, setup):
    bench, person, sim = world(setup, hum=300 if step == "G9" else 0)
    verdict = bench.run(STEP[step])
    name = step if len(STEP[step].setups) == 1 else f"{step} ({setup})"
    assert problems(bench, name) == [] and verdict == PASS
    said = "\n".join(person.said)
    assert "the boards have no isolation" in said and "Put all their grounds" in said and "No USB cable" in said
    for line in STEP[step].safety:
        assert f"(line {line})" in said
    for check in checks(bench, name):
        assert check["source"].startswith("BENCH.md line ") and check["quote"]
    report = (bench.folder / "report.md").read_text(encoding="utf-8")
    assert f"| {name} | PASS |" in report and "0000000" in report and "SIMULATED" not in report
    assert "base / 1" in report  # a | in the name does not break the table


@pytest.mark.parametrize("setup", ["base", "stack"])
def test_noise_steps_that_need_g1(world, setup):
    bench, person, sim = world(setup, speed=0)
    assert bench.run(STEP["G10"]) == INVALID
    assert "step G1" in checks(bench, f"G10 ({setup})")[-1]["note"]
    for step in ("G1", "G2", "G3", "G10"):
        assert bench.run(STEP[step]) == PASS, problems(bench, f"{step} ({setup})")
    first = bench.state["steps"][f"G1 ({setup})"]["attempt_id"]
    for name in ("G2", "G3", "G10"):
        result = bench.state["steps"][f"{name} ({setup})"]
        assert all(part["data"]["g1_attempt_id"] == first for part in result["parts"].values())
    assert bench.run(STEP["G1"]) == PASS
    assert bench.state["steps"][f"G1 ({setup})"]["attempt_id"] != first
    for name in ("G2", "G3", "G10"):
        result = bench.state["steps"][f"{name} ({setup})"]
        assert step_verdict(result) == INVALID and "G1" in result["stale"]
    assert bench.run(STEP["G10"]) == PASS
    latest = bench.state["steps"][f"G10 ({setup})"]
    assert latest["old_attempts"] and not latest.get("stale")
    parts = bench.state["steps"][f"G3 ({setup})"]["parts"]
    assert list(parts) == ["Wi-Fi off", "Wi-Fi idle", "Wi-Fi continuous", "Wi-Fi burst"]
    for part in parts.values():
        assert np.allclose(part["data"]["noise_uv"], 0.5, rtol=0.12)
    assert len(bench.state["steps"][f"G2 ({setup})"]["parts"]) == (6 if setup == "base" else 12)


# ---- never a PASS without a reading ----

@pytest.mark.parametrize("step, setup", [c for c in CASES if c[0] in ("C3", "C5.2", "E3", "E6", "F2", "F3", "F4", "G5", "G6", "G7", "G8")])
def test_missing_readings_are_never_pass(world, step, setup):
    bench, person, sim = world(setup, [(r"is every safety line", "yes"), (r"Enter = not", "")])
    assert bench.run(STEP[step]) == NOT_DONE
    name = step if len(STEP[step].setups) == 1 else f"{step} ({setup})"
    missing = [c for c in checks(bench, name) if c["value"] is None]
    assert missing and all(c["verdict"] == NOT_DONE for c in missing)
    assert "no reading" in (bench.folder / "report.md").read_text(encoding="utf-8")


def test_the_program_asks_again_after_rubbish(world):
    answers = iter(["rubbish", "4,5,6", "1e3", "nan", "inf", "0x10", "5 kg", "--4", "٤", "1,18 V"])
    bench, person, sim = world(answers=[(r"C24 pad 1 at", lambda: next(answers))])
    assert bench.run(STEP["C3"]) == PASS
    assert sum("not a number" in text for text in person.said) == 9
    assert checks(bench, "C3")[0]["value"] == 1.18


@pytest.mark.parametrize("step, question, answers", [
    ("C6", "last clock edge", ["-3", "0", "3"]), ("C6", "fall of RUN_OK", ["-6 us", "6"]), ("C3", "Current of", ["0", "-45", "45"]),
    ("G6", "Overshoot", ["-1", "0"])])
def test_readings_that_cannot_be_right_are_asked_again(world, step, question, answers):
    left = list(answers)
    bench, person, sim = world(answers=[(question, lambda: left.pop(0) if len(left) > 1 else left[0])])
    assert bench.run(STEP[step]) == PASS
    assert sum("cannot be right" in text for text in person.said) == len(answers) - 1


def test_e4_begins_only_with_the_right_voltage(world):
    left = ["7.9", "8.3", "8,05"]
    bench, person, sim = world("stack", [(r"supply to 8.0 V", lambda: left.pop(0) if len(left) > 1 else left[0]),
                                         (r"supply to 9.0 V", "")])
    assert bench.run(STEP["E4"]) == NOT_DONE
    parts = bench.state["steps"]["E4"]["parts"]
    assert [part["verdict"] for part in parts.values()] == [PASS] * 3 + [NOT_DONE]
    assert sum("Not right yet. It must be 8.0 to 8.1 V" in text for text in person.said) == 2
    assert len(parts["C4.1 registers at 9.0 V"]["checks"]) == 1  # no test at an unknown voltage


def test_no_at_the_safety_question_switches_nothing_on(world):
    bench, person, sim = world(answers=[(r"is every safety line", "no")])
    assert bench.run(STEP["C3"]) == NOT_DONE
    assert bench.device is None and sim.count["recordings"] == 0


def test_synthetic_is_never_pass(world):
    for number, more in enumerate((dict(pretend_real=False), dict())):
        bench, person, sim = world(folder=f"s{number}", **more)
        if not more:
            sim.hello_extra = {"firmware": "neuronic-simulator"}  # already the name alone is enough
        assert bench.run(STEP["C3"]) == SIMULATED
        assert not any(c["verdict"] == PASS for c in checks(bench, "C3"))
        assert not any(re.match(r" *PASS", text) for text in person.said)  # not on the screen either
        assert "proves nothing about hardware" in (bench.folder / "report.md").read_text(encoding="utf-8")


@pytest.mark.parametrize("step, setup", [("C5.2", "base"), ("C6", "base"), ("F1", "stack"), ("F2", "stack"), ("F3", "stack"), ("E8", "stack")])
def test_a_step_that_waits_for_a_fault_can_be_practised(world, monkeypatch, step, setup):
    monkeypatch.setattr(bench_module, "PERSON_S", 10)  # without the fault this test fails soon
    bench, person, sim = world(setup, pretend_real=False, faults=["stop"], speed=60)
    sim.stop_after_s = 60.0  # 1 s real at speed=60: avoids premature fault during 1-2 s starts on slow CI runners
    person.make_fault = sim.repair = sim.power_cycle = lambda: None  # only answers, the pretended device stops by itself
    assert bench.run(STEP[step]) == SIMULATED, [c for c in checks(bench, step) if c["verdict"] != SIMULATED]


def test_the_question_after_g7_and_the_registers_of_g5_name_their_own_limit(world):
    bench, person, sim = world("base")
    assert [bench.run(STEP[name]) for name in ("G5", "G7")] == [PASS, PASS], person.said[-12:]
    back = [c for c in checks(bench, "G7 (base)") if "1 nF off" in c["what"]]
    assert len(back) == 1 and back[0]["unit"] == "" and "%" not in back[0]["limit"] and "take the 1 nF off" in back[0]["quote"]
    assert [(c["value"], c["unit"], c["limit"]) for c in checks(bench, "G5 (base)") if c["what"].startswith("sense registers")] == [
        ("0x00 and 0x00", "", "no sense inputs")]


# ---- every kind of fault is found ----

@pytest.mark.parametrize("step, setup, question, answer", [
    ("C3", "base", "C24 pad 1", "1,1"), ("C3", "base", "C42 pad 1", "4.454"), ("C3", "base", "Current of", "53.1"),
    ("C6", "base", "last clock edge", "5.1"), ("C6", "base", "fall of RUN_OK", "11"), ("C6", "base", "Is TP9", "no"),
    ("C5.2", "base", "TP5 minus", "0.26"), ("C5.2", "base", "TP6 minus", "0,251"), ("E8", "stack", "minus TP5", "0.3"),
    ("E3", "stack", "Current of", "78"), ("E3", "stack", "TP5 of the exp", "4.891"),
    ("E6", "stack", "edge to CS high", "2,9"), ("E6", "stack", "same chip", "1.9"), ("E6", "stack", "CS1 high", "0.9"),
    ("E6", "stack", "DRDY edge", "2.9"), ("F1", "stack", "on both boards", "no"), ("F2", "stack", "still high", "no"),
    ("F3", "stack", "C20 pad 1", "0.26"), ("F4", "stack", "chip selects", "no"), ("F6", "stack", "below their", "no"),
    ("G5", "base", "R20 pad 1", "2.61"), ("G6", "stack", "height of the step", "0.185"), ("G6", "base", "Overshoot", "10.1"),
    ("G6", "base", "quiet with", "5.1"), ("G7", "base", "Overshoot", "26"), ("G8", "base", "to ground", "3.1"),
])
def test_a_reading_outside_the_limit_fails(world, step, setup, question, answer):
    # 4.891 V in E3 is inside 4.890 to 5.110 V, but 2.2 % away from what the chip measures itself
    bench, person, sim = world(setup, [(question, answer)])
    assert bench.run(STEP[step]) == FAIL
    name = step if len(STEP[step].setups) == 1 else f"{step} ({setup})"
    assert len([c for c in problems(bench, name) if c["verdict"] == FAIL]) == 1


def test_wrong_bit_on_spi_fails_and_says_where_to_look(world):
    bench, person, sim = world()
    sim.spi_wrong_bits = 1
    assert bench.run(STEP["C4"]) == FAIL
    assert list(bench.state["steps"]["C4"]["parts"]) == ["C4.1 registers"]  # stopped after the first error
    assert any("R153 pad 1" in text for text in person.said)


def changed(sim, change):
    """The board's samples go through `change(index, codes)`."""
    good = sim.signal
    sim.signal = lambda index, channels: change(index, good(index, channels))


@pytest.mark.parametrize("step, setup", [("C4", "base"), ("E7", "stack"), ("G1", "base")])
def test_a_repeated_frame_is_not_a_pass(world, step, setup):
    bench, person, sim = world(setup)
    good = sim.signal
    # sample 5000 is the frame of sample 4999 once more: no CRC and no status word can show that
    sim.signal = lambda index, channels: good(np.where(index == 5000, 4999, index), channels)
    assert bench.run(STEP[step]) == FAIL
    wrong = [c for c in problems(bench, step if step != "G1" else "G1 (base)") if c["verdict"] == FAIL]
    assert wrong[0]["what"].startswith("repeated frames") and wrong[0]["value"] == 1


@pytest.mark.parametrize("what", ["period", "skew", "status", "slot"])
def test_wrong_times_and_status_words(world, monkeypatch, what):
    from neuronic_recorder import sim4

    good = sim4.p.encode_data

    def bad(boards, mode, gain, bias, index, t1, t2, status, codes):
        hit = index == 200
        if what == "period":
            t1 = t1 + (index >= 200).astype(np.uint64) * np.uint64(39)  # 0.49 us: one clock too many
            t2 = t1 + np.uint64(4)
        if what == "skew":
            t2 = t2 + hit.astype(np.uint64) * np.uint64(119)
        if what == "status":
            status = status ^ (hit[:, None] * 0x800000)
        if what == "slot":
            status = status ^ (hit[:, None] * 0x000004)
        return good(boards, mode, gain, bias, index, t1, t2, status, codes)

    monkeypatch.setattr(sim4.p, "encode_data", bad)
    bench, person, sim = world("stack")
    bench.run(STEP["E5" if what == "skew" else "E7"])
    name = "E5" if what == "skew" else "E7"
    failed = [c["what"] for c in checks(bench, name) if c["verdict"] == FAIL]
    words = {"period": "largest difference", "skew": "largest distance", "status": "wrong status", "slot": "wrong status"}[what]
    assert failed and all(words in text for text in failed)


def test_missing_samples_make_noise_invalid_not_pass(world):
    bench, person, sim = world(faults=["gap"])
    assert bench.run(STEP["G1"]) == INVALID
    assert "samples are missing" in checks(bench, "G1 (base)")[-1]["note"]


def test_missing_samples_with_wifi_sending_fail(world):
    bench, person, sim = world("stack", faults=["gap"])
    assert bench.run(STEP["E7"]) == FAIL
    assert [c["what"] for c in checks(bench, "E7") if c["verdict"] == FAIL] == ["samples that did not arrive"]


@pytest.mark.parametrize("step, setup, verdict", [("C5.1", "base", INVALID), ("E5", "stack", INVALID), ("C4", "base", INVALID),
                                                  ("C3", "base", PASS), ("E6", "stack", PASS)])
def test_missing_samples_are_never_silent(world, step, setup, verdict):
    """INVALID where every sample counts. The other steps still pass, but the report says how many are missing."""
    bench, person, sim = world(setup, faults=["gap"])
    if step == "E6":  # the person needs a while, so that some blocks are lost
        person.answers.insert(0, ("clock edge to CS high", lambda: bench.device.wait_until(lambda: sim.count["samples_lost"]
                                                                                           or sim._mine["lost"], 5) and "3.4"))
    assert bench.run(STEP[step]) == verdict
    text = (bench.folder / "report.md").read_text(encoding="utf-8")
    assert re.search(r"[1-9][0-9]* samples did not arrive|samples that did not arrive \| [1-9]", text)


def test_a_lost_connection_is_no_fault_of_the_board(world):
    """E7 with Wi-Fi sending: FAIL would also throw away the good part with Wi-Fi off."""
    bench, person, sim = world("stack", queue_seconds=1)
    away = threading.Event()
    real = bench._connect

    def connect():
        if away.is_set():
            raise OSError("no network")
        return real()

    def say(text):
        person.said.append(text)
        if "Wi-Fi continuous for" in text:
            away.set()
            sim._requests.append(sim._disconnect)
            threading.Timer(0.3, away.clear).start()

    bench._connect, bench.say = connect, say
    assert bench.run(STEP["E7"]) == INVALID
    parts = bench.state["steps"]["E7"]["parts"]
    assert [part["verdict"] for part in parts.values()] == [PASS, INVALID]
    assert "the connection was lost" in checks(bench, "E7")[-1]["note"]


def test_a_connection_lost_after_the_pattern_is_no_fault_of_the_board(world, monkeypatch):
    """Between the end of the pattern and the end of the recording. Only the second look can see this."""
    bench, person, sim = world("stack")
    real = device_module.Device.stop

    def stop(device, key, command="STOP"):
        if any("Wi-Fi continuous for" in text for text in person.said):
            before = device.times_lost
            sim._requests.append(sim._disconnect)
            assert device.wait_until(lambda: device.times_lost != before, 5)
        return real(device, key, command)

    monkeypatch.setattr(device_module.Device, "stop", stop)
    assert bench.run(STEP["E7"]) == INVALID
    assert [part["verdict"] for part in bench.state["steps"]["E7"]["parts"].values()] == [PASS, INVALID]
    assert "the connection was lost" in checks(bench, "E7")[-1]["note"]


def test_whoever_joins_the_wifi_late_loses_nothing(world, monkeypatch):
    """After WIFI MODE OFF Windows may stay in another network until a person joins again."""
    monkeypatch.setattr(bench_module, "BACK_S", -9.5)
    bench, person, sim = world("stack")
    assert bench.run(STEP["G1"]) == PASS
    joined, real = threading.Event(), bench._connect

    def connect():
        if not joined.is_set():
            raise OSError("no network")
        return real()

    bench.device._connect = connect
    answered = bench.say

    def say(text):
        answered(text)
        if "JOIN ITS WI-FI AGAIN NOW" in text:
            joined.set()

    bench.say = say
    assert bench.run(dataclasses.replace(STEP["G3"], stack_parts=(), parts=STEP["G3"].parts[:1])) == PASS, person.said[-9:]
    assert sum("JOIN ITS WI-FI" in text for text in person.said) >= 1 and any("disappears" in text for text in person.said)
    assert not any("CONNECTION LOST" in text for text in person.said)  # the program itself has switched the radio off


def test_the_two_clocks_may_differ_a_little(world):
    """With an ADC clock that is 100 ppm slow, 10 minutes by the clock of the controller are only 149985 samples."""
    bench, person, sim = world()
    asked = []

    def record(seconds):
        asked.append(seconds)
        raise StopStep

    bench.record = record
    bench.run(dataclasses.replace(STEP["C4"], parts=STEP["C4"].parts[2:]))
    assert len(asked) == 1 and asked[0] * 250 * (1 - 100e-6) >= 150_000 + 5


def test_an_input_at_the_end_of_its_range_is_invalid(world):
    bench, person, sim = world()
    changed(sim, lambda index, codes: np.where(np.arange(6) == 2, 0x7FFFFF, codes))
    assert bench.run(STEP["G1"]) == INVALID and "end of its range" in checks(bench, "G1 (base)")[-1]["note"]


@pytest.mark.parametrize("factor, verdict", [(0.4, FAIL), (0.6, PASS), (1.8, PASS), (2.3, FAIL)])
def test_about_half_a_microvolt(world, factor, verdict):
    bench, person, sim = world()
    changed(sim, lambda index, codes: np.rint(TABLE[index % len(TABLE), :6] * factor).astype(int))
    assert bench.run(STEP["G1"]) == verdict


def test_bias_noise_more_than_10_percent_fails(world):
    bench, person, sim = world()
    assert bench.run(STEP["G1"]) == PASS
    changed(sim, lambda index, codes: np.rint(codes * [1, 1, 1, 1.2, 1, 1]).astype(int))
    assert bench.run(STEP["G10"]) == FAIL
    failed, = [c for c in checks(bench, "G10 (base)") if c["verdict"] == FAIL]
    assert failed["what"].startswith("channel 4") and failed["value"] == pytest.approx(20, abs=4)


def test_generator_off_makes_g9_invalid(world):
    bench, person, sim = world(hum=0)
    assert bench.run(STEP["G9"]) == INVALID and "generator" in checks(bench, "G9 (base)")[-1]["note"]


def test_queue_too_short_for_g3(world):
    bench, person, sim = world(queue_seconds=3)
    assert bench.run(STEP["G1"]) == PASS and bench.run(STEP["G3"]) == INVALID
    assert "queue_seconds" in checks(bench, "G3 (base)", "Wi-Fi off")[-1]["note"]


def test_a_board_fault_is_a_fail_with_its_explanation(world):
    bench, person, sim = world()
    sim.start_fault = 3
    assert bench.run(STEP["C3"]) == FAIL
    assert "RUN_OK_TIMEOUT" in checks(bench, "C3")[-1]["note"]


def test_wrong_cause_of_the_stop_fails(world):
    bench, person, sim = world(folder="separate-base")
    person.make_fault = lambda: sim.fault(44, 1, stuck=True)
    assert bench.run(STEP["C6"]) == FAIL
    assert [c["value"] for c in checks(bench, "C6") if c["verdict"] == FAIL] == [44]


def test_new_starts_that_succeed_are_recordings_of_their_own(world):
    """The person lets go of the resistor early: the board starts again by itself after a fault."""
    bench, person, sim = world("stack")
    person.make_fault = lambda: sim.fault(1)
    assert bench.run(STEP["F1"]) == PASS, problems(bench, "F1")
    keys = set(bench.device.capture.recordings)
    assert {key[2] for key in keys} == {0, 1} and len(keys) == 6  # two stops: the fault, the new start, the clean start


def test_no_connection_is_not_done(tmp_path, monkeypatch):
    def refuse():
        raise ConnectionRefusedError("nobody there")

    said = []
    bench = Bench(tmp_path, "b", "base", refuse, Person(None).ask, said.append)
    assert bench.run(STEP["C3"]) == NOT_DONE
    assert any("Run `doctor` with the same --tcp address" in text for text in said)
    assert "SIMULATED" not in (tmp_path / "report.md").read_text(encoding="utf-8")


def test_a_voltage_that_this_point_cannot_have_is_asked_again(world):
    """8.5 V at VCAP1 is the wrong point or 118 for 1.18. The plan has only a lower limit, so it would be a PASS."""
    typed = iter(["8.5", "118", "1.18"])
    bench, person, sim = world(answers=[("C24 pad 1 at the end", lambda: next(typed))])
    assert bench.run(STEP["C3"]) == PASS
    assert [c["value"] for c in checks(bench, "C3") if c["what"] == "VCAP1 at C24 pad 1"] == [1.18]
    assert sum("cannot be right" in text for text in person.said) == 2


def test_no_connection_at_the_end_is_not_silent(world, monkeypatch):
    """BIAS is on, the network is gone, the person types stop. The last words must not be "what is done is saved"."""
    monkeypatch.setattr(device_module, "BUSY_S", 0.5)
    bench, person, sim = world()

    def stop():
        assert sim.bias != 255
        sim._requests.append(lambda: (sim._disconnect(), sim._server.close()))
        bench.device.wait_until(lambda: not bench.device.connected, 5)
        return "stop"

    person.answers.insert(0, ("R20 pad 1, the left", stop))
    bench.run(STEP["G5"])
    assert any("SLEEP was not confirmed" in text and "Switch the EEG supply off now" in text for text in person.said[-3:])


def test_sense_inputs_must_be_off_with_0_pairs(world, monkeypatch):
    bench, person, sim = world()
    good = sim._registers

    def wrong(slot):
        registers = bytearray(good(slot))
        registers[0x0D] = registers[0x0E] = 0x01
        return bytes(registers)

    sim._registers = wrong
    assert bench.run(STEP["G5"]) == FAIL
    wrong_ones = [c for c in checks(bench, "G5 (base)") if c["verdict"] == FAIL]
    assert [c["what"] for c in wrong_ones] == ["sense registers with 0 pairs"]
    assert "0xEC" not in str(wrong_ones[0])  # the limit of CONFIG3 has nothing to do here


# ---- what only the real firmware showed (council, round 2) ----

class OneByOne:
    """Every packet arrives on its own, some milliseconds after the one before, as over real Wi-Fi."""

    def __init__(self, port):
        self._transport, self._waiting, self._chunk = TcpTransport("127.0.0.1", port), b"", None

    def __getattr__(self, name):
        return getattr(self._transport, name)

    def receive(self, timeout):
        while True:
            size = 8 + int.from_bytes(self._waiting[4:6], "little")
            if len(self._waiting) >= max(size, 6):
                packet, self._waiting = self._waiting[:size], self._waiting[size:]
                time.sleep(0.003)
                return dataclasses.replace(self._chunk, data=packet)
            self._chunk = self._transport.receive(timeout)
            self._waiting += self._chunk.data


@pytest.mark.parametrize("step, setup, parts", [("C3", "base", 1), ("E3", "stack", 1), ("C5.1", "base", 3), ("E8", "stack", 3),
                                                ("G5", "stack", 1), ("G6", "base", 2)])
def test_registers_are_never_read_too_early(world, step, setup, parts):
    """The board sends CONFIG after READY, so the program must not judge what has arrived at READY."""
    bench, person, sim = world(setup, speed=10 if step in ("C5.1", "E8") else 30)
    bench._connect = lambda: OneByOne(sim.port)
    bench.run(dataclasses.replace(STEP[step], parts=STEP[step].parts[:parts]))
    name = step if len(STEP[step].setups) == 1 else f"{step} ({setup})"
    assert problems(bench, name) == [] and len(bench.state["steps"][name]["parts"]) == parts


def test_sleep_waits_until_the_recording_has_ended(world):
    """The device answers SLEEP at once and refuses the next command until the last samples are out."""
    bench, person, sim = world(speed=0.1)
    bench.need_connection()
    device = bench.device
    sim._requests.append(lambda: (setattr(sim, "found", 1), sim._set_state(2)))  # READY without the 12 s of a start
    device.start()
    mark = device.mark()
    device._transport.send(b"SLEEP\nMODE NORMAL 12\n")  # without waiting
    assert device.wait(device_module.p.REPLY, 5, mark, lambda _, c: c["text"] == "ERR MODE STATE")
    device.wait_until(lambda: sim.state == 0, 2)
    sim._requests.append(lambda: sim._set_state(2))
    device.start()
    device.sleep()
    assert sim.state == 0
    device.command("MODE NORMAL 12")


@pytest.mark.parametrize("step, question", [("F4", "EEG supply off as well"), ("F6", "wrong order on purpose")])
def test_a_host_supply_that_was_never_off_is_not_a_pass(world, step, question):
    bench, person, sim = world("stack")
    sim.power_cycle = lambda: None
    assert bench.run(STEP[step]) == FAIL
    assert [c["what"] for c in checks(bench, step) if c["verdict"] == FAIL] == ["the controller has restarted"]


@pytest.mark.parametrize("step, question", [("G5", "R20 pad 1, the left"), ("G6", "quiet with"), ("G7", "Overshoot with 200"),
                                            ("G8", "to ground")])
def test_a_fault_while_the_person_reads_bias_is_not_a_pass(world, step, question):
    """The board starts again by itself up to READY, but with BIAS off. Then the scope shows nothing useful."""
    bench, person, sim = world()
    good = next(answer for pattern, answer in GOOD if re.search(pattern, question if step != "G8" else "back at half"))

    def slip():
        sim.fault(1)
        assert bench.device.wait_until(lambda: sim.count["faults"] and sim.state == 2, 10) and sim.bias == 255
        return good

    person.answers.insert(0, (question, slip))
    assert bench.run(STEP[step]) == FAIL
    assert "RUN_OK_FELL" in checks(bench, f"{step} (base)")[-1]["note"]


@pytest.mark.parametrize("step, record", [("G9", 1), ("G9", 2), ("G10", 1)])
def test_bias_that_went_off_makes_a_recording_unusable(world, step, record):
    bench, person, sim = world(hum=300 if step == "G9" else 0)
    assert step == "G9" or bench.run(STEP["G1"]) == PASS
    real, done = bench.record_60, []

    def record_60():
        uv = real()
        done.append(1)
        if len(done) == record:
            sim.bias = 1
        return uv

    bench.record_60 = record_60
    assert bench.run(STEP[step]) == INVALID
    assert "BIAS did not stay on" in checks(bench, f"{step} (base)")[-1]["note"]


def test_the_status_bit_in_config3_may_change(world):
    bench, person, sim = world()
    good, count = sim._registers, []

    def registers(slot):
        count.append(1)
        changed = bytearray(good(slot))
        changed[3] |= len(count) % 2  # bit 0: the chip sees BIAS as open or not
        return bytes(changed)

    sim._registers = registers
    assert bench.run(STEP["G8"]) == PASS and len(count) > 2


def test_the_meter_is_in_place_before_the_start(world):
    bench, person, sim = world()
    states = []
    person.answers.insert(0, ("Put the meter on C24 pad 1 of the base", lambda: states.append(sim.state) or ""))
    assert bench.run(STEP["C3"]) == PASS and states == [0]


@pytest.mark.parametrize("answer", ["stop", "26", "10"])
def test_the_stress_parts_of_g7_are_never_forgotten(world, answer):
    bench, person, sim = world(answers=[("Overshoot with 200", answer)])
    bench.run(STEP["G7"])
    assert any("DO NOT FORGET" in text and "1 nF off" in text for text in person.said)
    for step in ("G8", "G9", "G10"):
        assert any("1 nF of G7 is off" in line for line in STEP[step].connect)


def test_a_probe_that_makes_false_clocks_is_named(world):
    """E6 is measured with an ordinary probe on the clock. If the board stops because of it, the board is not bad."""
    bench, person, sim = world("stack")

    def slip():
        sim.fault(44)
        assert bench.device.wait_until(lambda: bench.device.ends, 10)
        return "3.4"

    person.answers.insert(0, ("clock edge to CS high", slip))
    assert bench.run(STEP["E6"]) == INVALID
    assert not any("same chip" in question for question in person.asked)  # it is said at once, not after all readings
    assert "fault 44" in checks(bench, "E6")[-1]["note"] and "TP17" in checks(bench, "E6")[-1]["note"]
    bench, person, sim = world(folder="separate-base")
    person.make_fault = lambda: sim.fault(44, 1, stuck=True)
    bench.run(STEP["C6"])
    assert "TP18" in next(c["note"] for c in checks(bench, "C6") if c["value"] == 44)


def test_two_probes_need_a_stand_or_a_helper(world):
    for step, setup in (("C5.2", "base"), ("C6", "base"), ("F1", "stack"), ("F3", "stack")):
        bench, person, sim = world(setup, folder=step)
        bench.run(STEP[step])
        assert sum("Two hands are not enough" in text for text in person.said) == (3 if step in ("C5.2", "F3") else 2)


# ---- stopping and going on ----

def test_a_step_can_be_stopped_and_taken_up_again(world):
    bench, person, sim = world(answers=[(r"Start 4:", "stop")])
    assert bench.run(STEP["C5.1"]) == NOT_DONE
    assert list(bench.state["steps"]["C5.1"]["parts"]) == ["start 1", "start 2", "start 3"]
    first = bench.state["steps"]["C5.1"]["parts"]["start 1"]
    # another day, a new program, the same folder
    bench, person, sim = world()
    assert bench.run(STEP["C5.1"]) == PASS
    assert bench.state["steps"]["C5.1"]["parts"]["start 1"] == first
    assert not any("Start 1:" in question for question in person.asked)
    assert "room temperature only" in (bench.folder / "report.md").read_text(encoding="utf-8")


def test_end_of_input_is_like_stop(world):
    def gone():
        raise EOFError

    bench, person, sim = world(answers=[(r"C24", gone)])
    assert bench.run(STEP["C3"]) == NOT_DONE


def test_another_firmware_in_the_middle_makes_the_step_invalid(world):
    bench, person, sim = world(answers=[(r"Start 4:", "stop")])
    bench.run(STEP["C5.1"])
    bench, person, sim = world()
    sim.hello_extra = {"git": "1111111"}
    assert bench.run(STEP["C5.1"]) == INVALID
    assert "firmware changed" in (bench.folder / "report.md").read_text(encoding="utf-8")


def test_after_a_fail_the_whole_step_starts_again_and_the_old_result_stays(world):
    bench, person, sim = world(answers=[(r"C42", "4.6")])
    assert bench.run(STEP["C3"]) == FAIL
    bench, person, sim = world()
    assert bench.run(STEP["C3"]) == PASS
    old, = bench.state["steps"]["C3"]["old_attempts"]
    assert old["verdict"] == FAIL and "Earlier attempts" in (bench.folder / "report.md").read_text(encoding="utf-8")


def test_report_names_everything(world):
    bench, person, sim = world()
    sim.hello_extra = {"dirty": True, "git": "abc1234", "build": "debug"}
    bench.run(STEP["C3"])
    report = (bench.folder / "report.md").read_text(encoding="utf-8")
    state = json.loads((bench.folder / "report.json").read_text(encoding="utf-8"))
    assert re.search(r"\| C3 \| PASS \| 20\d\d-\d\d-\d\dT[^|]+ \| abc1234 \| True \| debug \|", report)
    assert "BENCH.md line 294" in report and "| 4.455 to 4.545 V |" in report and "BENCH ONLY" in report
    assert "meter, 0.5 %" in report and state["bench_plan_sha256"] in report
    assert re.search(r"\| F6 \| NOT DONE \|", report)  # what was not done is in the table as well
    part = state["steps"]["C3"]["parts"]["start"]
    assert (part["git"], part["dirty"], part["build"]) == ("abc1234", True, "debug")


def test_bias_is_off_and_the_board_asleep_after_every_step(world):
    bench, person, sim = world()
    bench.run(STEP["G6"])
    assert sim.bias == 255 and sim.state == 0


# ---- small parts ----

def test_all_steps_of_the_task_are_there():
    assert [s.id for s in STEPS] == ["C3", "C4", "C5.1", "C5.2", "C6", *(f"E{n}" for n in range(3, 9)),
                                    *(f"F{n}" for n in range(1, 7)), *(f"G{n}" for n in range(1, 11))]
    for step in STEPS:
        assert step.connect and step.probe and step.does and {3, 29, 30, 35, 46, 49, 70} <= set(step.safety) <= set(SAFETY)


def test_every_limit_is_used():
    from pathlib import Path

    from neuronic_recorder import bench as module

    text = Path(module.__file__).read_text(encoding="utf-8")
    for key in LIMITS:
        prefix = key.rsplit("_", 1)[0] + "_"
        assert f'"{key}"' in text or f'"{prefix}' in text, key


@pytest.mark.parametrize("text, unit, value", [
    ("4,50", "V", 4.5), (" 4.50 ", "V", 4.5), ("-0,185", "V", -0.185), ("\u22120.185 V", "V", -0.185), ("+3", "us", 3),
    ("4.5V", "V", 4.5), ("12 mA", "mA", 12), ("", "V", None), ("4500 mV", "V", None), ("1.234.5", "V", None), ("1 000", "V", None),
    ("nan", "V", None), ("1e5", "V", None), ("drop table", "V", None), ("=1+1", "V", None), ("9" * 400, "V", None)])
def test_typed_numbers(text, unit, value):
    assert read_number(text, unit) == value


def test_typed_yes_and_no():
    assert [yes_no(t) for t in ("yes", " Y ", "NO", "n", "maybe", "", "да")] == [True, True, False, False, None, None, None]


def test_worst_verdict_counts():
    assert overall([]) == NOT_DONE and overall([PASS, PASS]) == PASS
    assert overall([PASS, SIMULATED]) == SIMULATED and overall([SIMULATED, NOT_DONE]) == NOT_DONE
    assert overall([NOT_DONE, INVALID]) == INVALID and overall([INVALID, FAIL, PASS]) == FAIL
    part = {"verdict": PASS, "git": "a", "dirty": False, "build": "release"}
    assert step_verdict({"all_parts": ["1", "2"], "parts": {"1": part}}) == NOT_DONE
    assert noise.START_CUT_S == 2


def test_failed_reference_cannot_pass_even_with_only_five_percent_increase(world, monkeypatch):
    bench, person, sim = world()
    from neuronic_recorder import noise
    numbers = iter((2., 2.1))
    monkeypatch.setattr(noise, "noise_uv", lambda x: np.full(6, next(numbers)))
    assert bench.run(STEP["G1"]) == FAIL
    assert bench.run(STEP["G10"]) == INVALID
    assert next(numbers) == 2.1  # stopped before exciting the circuit
    assert "step G1" in checks(bench, "G10 (base)")[-1]["note"]


def test_baseline_requires_same_context_firmware_and_channel_count(world):
    from neuronic_recorder.bench import Unusable

    bench, _, _ = world()
    assert bench.run(STEP["G1"]) == PASS
    result = bench.state["steps"]["G1 (base)"]
    part = result["parts"]["noise"]
    assert part["raw"]["end_byte_exclusive"] > part["raw"]["start_byte"]
    assert (bench.folder / part["raw"]["file"]).is_file()
    assert part["context"]["serials"] == {"base": "base | 1"}
    assert bench.base_noise().shape == (6,)
    corruptions = [
        (part, "git", "other"), (part, "build", "other"), (part, "dirty", not part["dirty"]),
        (part, "synthetic", True), (part, "firmware", "other"), (part, "verdict", NOT_DONE),
        (result, "attempt_id", "other"), (bench.state, "bench_plan_sha256", "other"),
        (bench.state["serials"], "base", "B99"), (bench.state["conditions"], "instruments", "another scope"),
        (bench.state, "visit_id", "visit2"),
    ]
    for bad in ([0.] * 6, [-1.] * 6, [.5] * 5, [.5] * 12, [float("nan")] * 6, [float("inf")] * 6,
                [.5, True, 1, 1, 1, 1], ["0.5"] * 6, [2.] * 6, None):
        corruptions.append((part["data"], "noise_uv", bad))
    for obj, key, bad in corruptions:
        old, obj[key] = obj[key], bad
        with pytest.raises(Unusable, match="G1"):
            bench.base_noise()
        obj[key] = old
    assert bench.base_noise().shape == (6,)
    bench.new_visit = True
    assert bench.run(STEP["G10"]) == INVALID
    assert bench.state["visit_id"] != part["context"]["visit_id"]


def test_board_alias_or_plan_change_never_overwrites_a_report(tmp_path):
    from neuronic_recorder.app import _folder_name

    assert _folder_name("A/B") == _folder_name("A:B")
    folder = tmp_path / _folder_name("A/B")
    a = Bench(folder, "A/B", "stack", None, base_id="B1", expansion_id="E1")
    a.save()
    path = folder / "report.json"
    old = path.read_bytes()
    with pytest.raises(ValueError):
        Bench(folder, "A:B", "stack", None)
    with pytest.raises(ValueError):
        Bench(folder, "A/B", "base", None)
    with pytest.raises(ValueError):
        Bench(folder, "A/B", "stack", None, expansion_id="E2")
    assert path.read_bytes() == old
    a.state["bench_plan_sha256"] = "old plan"
    a.save()
    with pytest.raises(ValueError, match="plan"):
        Bench(folder, "A/B", "stack", None)


@pytest.mark.parametrize("peak,error,expected", [("0.24", "0.02", FAIL), ("0.24", "0.01", PASS),
                                                 ("0.20", "", NOT_DONE), ("-0.1", "0.02", PASS)])
def test_corrected_peak_plus_error_and_probe_move(world, peak, error, expected):
    bench, person, _ = world(answers=[("TP5 minus", peak), ("Remaining positive uncertainty", error)])
    assert bench.run(STEP["C5.2"]) == expected
    part = next(iter(bench.state["steps"]["C5.2"]["parts"].values()))
    assert part["data"]["corrected_peak_v"] == float(peak)
    assert part["data"]["uncertainty_v"] == (float(error) if error else None)
    assert all("TP5 and TP6 are both below 0.1 V" in q for q in person.asked if "Probe 1 on" in q or "Take the probes off" in q)


def test_failed_power_good_stops_noise_even_with_valid_packet_crc(world, monkeypatch):
    from neuronic_recorder import sim4
    good = sim4.p.encode_data

    def bad(boards, mode, gain, bias, index, t1, t2, status, codes):
        status = status.copy()
        status[index == 660, 0] = 0xC00005
        return good(boards, mode, gain, bias, index, t1, t2, status, codes)

    monkeypatch.setattr(sim4.p, "encode_data", bad)
    bench, _, _ = world()
    assert bench.run(STEP["G1"]) == FAIL
    assert any("GPIO2" in c["note"] and c["verdict"] == FAIL for c in checks(bench, "G1 (base)"))
    assert bench.run(STEP["G10"]) == INVALID


def test_e7_preserves_health_without_turning_missing_fields_into_zero(world):
    bench, _, _ = world("stack")
    bench.need_connection()
    bench.capture_health()
    assert bench.data["health"]["flash_writes_refused"] == 0
    assert bench.data["health"]["heap_lowest"] is None
    assert bench.data["health_review"] == "incomplete"


def test_unconfirmed_shutdown_invalidates_otherwise_good_step(world, monkeypatch):
    bench, person, _ = world()
    bench.need_connection()
    def failed_sleep():
        raise device_module.NoAnswer("missing sleep reply")
    monkeypatch.setattr(bench.device, "sleep", failed_sleep)
    step = dataclasses.replace(STEP["C3"], parts=(("sample", lambda b: b._check("mock", PASS, 1)),))
    assert bench.run(step) == INVALID
    assert bench.state["steps"]["C3"]["shutdown_unconfirmed"]
    assert "Shutdown was not acknowledged" in (bench.folder / "report.md").read_text()
    assert any("SLEEP was not confirmed" in text for text in person.said)
