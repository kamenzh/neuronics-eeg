"""The connection and the `record` command against the simulator with its faults."""

import json
import re
import socket
import sys
import threading
import time

import pytest

from neuronic_recorder import app, device as device_module, proto4 as p
from neuronic_recorder.device import BoardFault, Device, DeviceError, NoAnswer, Refused
from neuronic_recorder.recorder import SaveError, replay
from neuronic_recorder.sim4 import FAULTS, Simulator
from neuronic_recorder.transport import TcpTransport


def connect(port):
    return lambda: TcpTransport("127.0.0.1", port)


def record(tmp_path, sim, *more, duration="4"):
    code = app.main(["record", "--tcp", f"127.0.0.1:{sim.port}", "--duration", duration, "--out", str(tmp_path / "a b я"), *more])
    folder, = (tmp_path / "a b я").iterdir()
    recordings = [json.loads(path.read_text()) for path in sorted(folder.glob("boot*/recording.json"))]
    return code, folder, recordings


def check_values(folder):
    """Every stored synthetic sample must follow the formula of the protocol."""
    count = 0
    for path in folder.glob("boot*/samples*.csv"):
        rows = [line.split(",") for line in path.read_text().splitlines()[1:]]
        for row in rows:
            assert row[3:5] == ["53594E", "53594E"]
            assert [int(v) for v in row[5:]] == p.synthetic_codes([int(row[0])], 12)[0].tolist()
        count += len(rows)
    return count


def test_clean_recording_through_tcp(tmp_path, capsys):
    with Simulator(speed=40) as sim:
        code, folder, (recording,) = record(tmp_path, sim)
        raw, sent = (folder / "raw.bin").read_bytes(), bytes(sim.sent)
    assert sent.startswith(raw)
    late = p.Reader()  # while the program closes, whole STATS packets may still leave the device. Nothing else may be missing
    assert {packet.kind for packet in late.feed(sent[len(raw):]) + late.finish()} <= {p.STATS} and late.skipped == 0
    assert code == 0 and recording["verdict"] == "SYNTHETIC, not a measurement. COMPLETE"
    assert check_values(folder) == recording["samples_stored"] >= 1000
    assert replay(folder, say=lambda text: None)[1] == []
    text = capsys.readouterr().out
    assert "BENCH ONLY" in text and "SYNTHETIC data. This is not a measurement." in text


def test_synthetic_source_needs_no_board(tmp_path):
    with Simulator(speed=40, pretend_real=True) as sim:  # like a real module: only SIM is marked
        code, folder, (recording,) = record(tmp_path, sim, "--synthetic")
        commands = [json.loads(line).get("text") for line in (folder / "host.jsonl").read_text().splitlines()]
    assert code == 0 and recording["synthetic"] and not any("WAKE" in (c or "") for c in commands)


def line_fault_on(monkeypatch, sim, fault, matches):
    """Apply the simulator's actual line fault only to the packets under test."""
    transmit = sim._transmit

    def send(kind, key, body, flags):
        if not matches(kind, body):
            return transmit(kind, key, body, flags)
        sim.faults.add(fault)
        try:
            transmit(kind, key, body, flags)
        finally:
            sim.faults.remove(fault)

    monkeypatch.setattr(sim, "_transmit", send)


@pytest.mark.parametrize("lost", [1, 3])
def test_lost_hello_reply_before_recording(tmp_path, monkeypatch, capsys, lost):
    replies = 0

    def lose_hello(kind, body):
        nonlocal replies
        if kind != p.REPLY or body != b"OK HELLO":
            return False
        replies += 1
        # doctor.listen sends a protocol probe before host.jsonl starts.
        # Lose that OK too, so it cannot satisfy a later recording request.
        return replies <= 1 + lost

    monkeypatch.setattr(device_module, "ANSWER_S", 1.0)
    sim = Simulator(speed=10)
    monkeypatch.setattr(sim._chance, "random", lambda: 0.0)  # drop every selected reply
    line_fault_on(monkeypatch, sim, "drop", lose_hello)
    with sim:
        code, folder, recordings = record(tmp_path, sim, "--synthetic", duration="1")
    commands = [json.loads(row).get("text") for row in (folder / "host.jsonl").read_text().splitlines()]
    assert replies - 1 == commands.count("HELLO") == min(lost + 1, 3)
    if lost == 3:
        assert code == 2 and "did not answer HELLO" in capsys.readouterr().err
        assert not recordings and not any("START" in (c or "") for c in commands)
        assert "SLEEP" in commands
    else:
        assert code == 0 and len(recordings) == 1
        assert commands.count("SIM START 2") == 1
        assert check_values(folder) == recordings[0]["samples_stored"] >= 250


@pytest.mark.parametrize("fault", ["drop", "crc", "gap", "flood", "mix", "cut"])
def test_faults_of_the_line_never_change_a_value(tmp_path, monkeypatch, fault):
    monkeypatch.setattr(device_module, "RETRY_S", 0.05)
    # Periodic STATS used to advance the random sequence during HELLO. Losing all
    # three replies prevented this test from exercising a single sample.
    scoped = fault in {"drop", "crc", "cut"}
    sim = Simulator(speed=40, faults=[] if scoped else [fault])
    if scoped:
        line_fault_on(monkeypatch, sim, fault, lambda kind, body: kind == p.DATA)
    with sim:
        code, folder, recordings = record(tmp_path, sim, "--synthetic", duration="8")
    assert len(recordings) == 1, f"{fault} never reached the sample test (exit {code})"
    recording, = recordings
    if fault in {"drop", "crc"}:
        summary = json.loads((folder / "summary.json").read_text())
        assert (summary["crc_errors"] > 0) == (fault == "crc")
        assert code == 0 and recording["end"] and not recording["transport_complete"]
    stored = check_values(folder)
    assert stored == recording["samples_stored"] > 500
    if fault == "flood":
        assert recording["samples_missing"] == 0 and "COMPLETE" in recording["verdict"]
    else:
        assert recording["samples_missing"] > 0 and "COMPLETE" != recording["verdict"].split(". ")[-1]
        gaps = (folder.glob("boot*/gaps.csv").__next__()).read_text().splitlines()[1:]
        assert sum(int(g.split(",")[3]) for g in gaps if g.startswith("samples")) == recording["samples_missing"]
    if recording["end"]:
        assert stored + recording["samples_missing"] == recording["end"]["samples_good"]
    if fault == "mix":
        assert recording["packets_rejected"] > 0
    assert replay(folder, say=lambda text: None)[1] == []


def test_automatic_new_start_is_a_new_recording(tmp_path, capsys):
    with Simulator(speed=60, faults=["restart"]) as sim:
        code, folder, recordings = record(tmp_path, sim, duration="20")
    assert code == 0 and [r["epoch"] for r in recordings] == [0, 1]
    assert recordings[0]["end"]["cause"] == 1 and recordings[1]["begin"]["fault_before"] == 1
    assert "RUN_OK_FELL" in recordings[0]["verdict"]
    assert "This is a new recording" in capsys.readouterr().out


def test_all_invalid(tmp_path):
    with Simulator(speed=60, faults=["invalid"]) as sim:
        code, folder, recordings = record(tmp_path, sim, duration="20")
    assert recordings[0]["all_invalid"] and not recordings[1]["all_invalid"]
    assert (folder / "boot51000001_session1_epoch0_SYNTHETIC" / "samples_SYNTHETIC_INVALID.csv").exists()


def test_silence_ends_with_a_message(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(device_module, "SILENCE_S", 0.4)
    monkeypatch.setattr(device_module, "ANSWER_S", 0.3)
    monkeypatch.setattr(device_module, "LATE_S", 0.0)
    monkeypatch.setattr(device_module, "BUSY_S", 1.0)
    monkeypatch.setattr(device_module, "RETRY_S", 0.2)
    with Simulator(speed=40, faults=["silence"]) as sim:
        code, folder, recordings = record(tmp_path, sim, "--synthetic", duration="3")
    out = capsys.readouterr()
    assert code == 2 and "CONNECTION LOST: nothing was received" in out.out and re.search("SIM STOP (could not be sent|within)|did not answer SIM STOP", out.err)
    assert "INCOMPLETE" in recordings[0]["verdict"]


def test_reconnect_goes_on_in_the_same_recording(tmp_path):
    said = []
    with Simulator(speed=5) as sim:
        device = Device(connect(sim.port), tmp_path, said.append)
        key = device.start("SIM START")
        device.run(key, 1)
        sim._requests.append(sim._disconnect)
        assert device.wait_until(lambda: not device.connected, 5)
        assert device.wait_until(lambda: device.connected, 5)
        device.run(key, 6)
        device.stop(key)
        device.close()
    assert len(device.capture.recordings) == 1
    assert any("CONNECTION LOST" in text for text in said) and any("CONNECTED AGAIN" in text for text in said)
    notes = (device.capture.folder / "host.jsonl").read_text()
    assert "connection lost" in notes and "connected again" in notes


def test_a_second_window_waits_quietly(monkeypatch):
    """It must not hammer the module, and it must not say "connected again" when it was only sent away."""
    monkeypatch.setattr(device_module, "RETRY_S", 0.2)
    said = []
    with Simulator(speed=20) as sim:
        first = Device(connect(sim.port), say=lambda text: None)
        first.command("HELLO")
        tries = []
        second = Device(lambda: tries.append(1) or connect(sim.port)(), say=said.append)
        time.sleep(1.5)
        assert 3 <= len(tries) <= 9 and not second.connected
        assert len(said) == 1 and "Another computer or another window" in said[0]
        first.close()
        assert second.wait_until(lambda: second.connected, 5) and second.command("STATS") == "STATS"
        assert len(said) == 2 and "CONNECTED AGAIN" in said[1]
        second.close()


def test_windows_does_not_fall_asleep_while_measuring():
    assert device_module.stay_awake() != 0 or sys.platform != "win32"  # 0 means that Windows has refused


def test_restart_of_the_controller_is_a_new_recording(tmp_path):
    with Simulator(speed=5) as sim:
        device = Device(connect(sim.port), tmp_path, lambda text: None)
        first = device.start("SIM START")
        device.run(first, 1)
        sim.power_cycle()
        assert device.wait_until(lambda: device.boot_id == first[0] + 1, 5)
        second = device.start("SIM START")
        device.run(second, 1)
        device.stop(second)
        device.close()
    assert second[1:] == first[1:] and second[0] != first[0] and len(device.capture.recordings) == 2


def test_a_dead_peer_never_blocks():
    with socket.create_server(("127.0.0.1", 0)) as server:  # accepts, but never says anything
        device = Device(connect(server.getsockname()[1]), say=lambda text: None)
        began = time.monotonic()
        with pytest.raises(NoAnswer, match="doctor"):
            device._command("START")
        assert time.monotonic() - began < device_module.ANSWER_S + 1
        device.close()
        assert time.monotonic() - began < device_module.ANSWER_S + 3


def test_saving_goes_on_while_a_person_thinks(tmp_path):
    with Simulator(speed=20) as sim:
        device = Device(connect(sim.port), tmp_path, lambda text: None)
        device.start("SIM START")
        size = device.capture.received
        time.sleep(0.5)  # the main thread does nothing, as at a question
        assert device.capture.received > size + 20_000
        device.close()


def test_full_disk_reaches_the_user(tmp_path, monkeypatch, capsys):
    from neuronic_recorder import recorder

    monkeypatch.setattr(recorder.Decoder, "flush", lambda self: (_ for _ in ()).throw(OSError(28, "No space left on device")))
    with Simulator(speed=40) as sim:
        code, _, _ = record(tmp_path, sim, "--synthetic", duration="60")
    assert code == 3 and "NOT SAVED" in capsys.readouterr().err


def test_wifi_filler_is_not_kept(tmp_path):
    """In BENCH E7 and G3 the module sends up to 2 MB of it per second."""
    with Simulator(speed=50) as sim:
        device = Device(lambda: TcpTransport("127.0.0.1", sim.port), tmp_path, say=lambda text: None)
        mark = device.mark()
        device.command("WIFI MODE CONTINUOUS 10")
        assert device.wait(p.APP, 10, mark, lambda _, c: "to_ticks" in c.get("wifi", {}))
        assert not [c for _, c in device.since(0, p.APP) if "filler" in c]
        device.close()
    raw, events = ((device.capture.folder / name).read_bytes() for name in ("raw.bin", "events.jsonl"))
    assert raw.count(b'{"filler"') > 100 and b"to_ticks" in events and b"filler" not in events


def test_errors_in_the_reading_thread_are_not_hidden(tmp_path):
    with Simulator(speed=20) as sim:
        device = Device(connect(sim.port), tmp_path, lambda text: None, listener=lambda *_: 1 / 0)
        with pytest.raises(ZeroDivisionError):
            device.command("HELLO")
        device.close()


def test_refused_commands_in_plain_words():
    with Simulator(speed=100) as sim:
        device = Device(connect(sim.port), say=lambda text: None)
        for command, words in (("START", "not possible in the present state"), ("NONSENSE", "does not know"),
                               ("MODE NORMAL 5", "not allowed"), ("WIFI SHOW", "need USB")):
            with pytest.raises(Refused, match=words):
                device.command(command)
        device.wake()
        device.command("BIAS ARM 6")
        with pytest.raises(Refused, match="second step"):
            device.command("BIAS ON 6 1")
        with pytest.raises(BoardFault) as fault:
            sim.fault(20, 0x010533)
            device.wait(p.STATE, 5, 0, lambda _, c: c["fault"])
            state = device.since(0, p.STATE)[-1][1]
            raise BoardFault(state["fault"], state["detail"])
        assert "READBACK" in str(fault.value) and "register 0x05, read 0x33" in str(fault.value)
        device.close()


def test_start_that_fails(tmp_path, capsys):
    with Simulator(speed=60) as sim:
        sim.start_fault = 3
        code, _, recordings = record(tmp_path, sim)
    text = capsys.readouterr().out
    assert code == 1 and not recordings and "RUN_OK_TIMEOUT" in text and "Is the EEG supply on?" in text


def test_wrong_board_count(tmp_path, capsys):
    with Simulator(speed=60, boards=1) as sim:
        code, _, _ = record(tmp_path, sim, "--boards", "2")
    assert code == 1 and "BOARD_COUNT" in capsys.readouterr().out


def test_one_board_has_six_channels(tmp_path):
    with Simulator(speed=60, boards=1) as sim:
        code, folder, (recording,) = record(tmp_path, sim)
    header = next(folder.glob("boot*/samples*.csv")).read_text().splitlines()[0]
    assert code == 0 and recording["boards"] == 1 and header.endswith("code_ch6") and "expansion" not in header


@pytest.mark.parametrize("seconds, cause", [(5, 0), (12, 1)])
def test_the_practice_fault_stops_only_a_recording_over_8_seconds(seconds, cause):
    with Simulator(speed=15, faults=["stop"]) as sim:
        device = Device(connect(sim.port), say=lambda text: None)
        try:
            device.wake(2)
            key = device.start()
            device.run(key, seconds)
            if not cause:
                device.stop(key)
            assert device.wait_until(lambda: key in device.ends, 10)
            end = device.ends[key]
        finally:
            device.close()
    assert end["cause"] == cause and (1240 < end["samples_read"] < 1700 if not cause else 1990 < end["samples_read"] < 2100)


def test_every_simulator_fault_is_tested_here():
    text = open(__file__, encoding="utf-8").read()
    assert all(re.search(f'"{name}"', text) for name in FAULTS)
