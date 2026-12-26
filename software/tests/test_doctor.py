"""doctor, the fault texts and the Wi-Fi setup."""

import json
from pathlib import Path
import re
import socket
import threading

import pytest

from neuronic_recorder import app, device as device_module, doctor, proto4 as p, protocol, wifi
from neuronic_recorder.device import BoardFault, Device, DeviceError, Refused
from neuronic_recorder.faults import FAULTS, detail_text, explain
from neuronic_recorder.sim4 import Simulator
from neuronic_recorder.simulator import FakeDevice
from neuronic_recorder.transport import SerialTransport, TcpTransport
from test_proto4 import FILES

PROTOCOL = (Path(__file__).resolve().parents[2] / "firmware" / "neuronic_s3" / "PROTOCOL.md").read_text(encoding="utf-8")


@pytest.fixture(autouse=True)
def quick(monkeypatch):
    monkeypatch.setattr(doctor, "LISTEN_S", 0.6)
    monkeypatch.setattr(doctor.listen, "__defaults__", (0.6,))
    monkeypatch.setattr(device_module, "ANSWER_S", 1.0)


def examine(connect, port=None, host="127.0.0.1", **more):
    said = []
    fine = doctor.run(connect, port, host, say=said.append, ports=lambda: ["COM7  test"], **more)
    return fine, "\n".join(said)


def failing(error):
    def connect():
        raise error
    return connect


def tcp(port):
    return lambda: TcpTransport("127.0.0.1", port)


# ---- the fault table ----

def test_every_fault_code_of_the_protocol_is_explained():
    section = PROTOCOL.split("## 5. Fault codes")[1].split("## 6.")[0]
    table = {int(code): name for code, name in re.findall(r"^\| (\d+) \| ([A-Z_]+) \|", section, re.M)}
    assert len(table) > 25 and table == {code: name for code, (name, _, _) in FAULTS.items()}
    for code, (_, meaning, look) in FAULTS.items():
        assert len(meaning) > 20 and len(look) > 20 and explain(code) in doctor.faults_text()


@pytest.mark.parametrize("code, detail, text", [
    (5, 2, "expansion"), (11, 0x013C, "base, chip number 0x3C"), (13, 0x02FF, "expansion, GPIO register 0xFF"),
    (20, 0x010533, "base, register 0x05, read 0x33"), (21, 0x0203AA, "expansion, register 0x03, refused 0xAA"),
    (10, 0, "byte read: 0x00"), (14, 1, "found: base"), (14, 3, "found: both boards"), (14, 0, "found: no board"), (43, 120, "1.50 us apart"),
    (44, (2 << 24) + 319961, "expansion, 3999.51 us instead of 4000"), (45, 3, "3 edges"), (40, 0, "not known which board"),
    (50, 0x0180, "base, status byte 0x80"), (22, 3, "both boards"), (30, 7, "detail 7"), (1, 0, ""), (11, 0xFFFFFFFF, "unknown")])
def test_details_of_faults(code, detail, text):
    assert detail_text(code, detail).startswith(text) and (text or detail_text(code, detail) == "")


def test_unknown_fault_code():
    assert "not in the list" in explain(999)


# ---- connection problems, each with its cure ----

@pytest.mark.parametrize("error, port, host, name", [
    (OSError("could not open port 'COM9': FileNotFoundError(2, 'The system cannot find the file specified.', None, 2)"), "COM9", None, "PORT NOT FOUND"),
    (OSError("could not open port 'COM4': PermissionError(13, 'Access is denied.', None, 5)"), "COM4", None, "PORT IN USE"),
    (ConnectionRefusedError(10061, "refused"), None, "127.0.0.1", "NOBODY LISTENS"),
    (PermissionError(13, "An attempt was made to access a socket in a way forbidden by its access permissions"), None, "127.0.0.1", "FIREWALL"),
    (TimeoutError("timed out"), None, "127.0.0.1", "FIREWALL"),
    (TimeoutError("timed out"), None, "203.0.113.7", "WI-FI NOT JOINED"),
    (OSError(10051, "unreachable network"), None, "203.0.113.7", "WI-FI NOT JOINED"),
    (socket.gaierror(11001, "getaddrinfo failed"), None, "nowhere.invalid", "ADDRESS UNKNOWN")])
def test_connection_errors(error, port, host, name):
    fine, text = examine(failing(error), port, host)
    assert not fine and f"PROBLEM: {name}." in text and doctor.PROBLEMS[name][1] in text
    assert ("COM7" in text) == bool(port)


def test_port_that_really_does_not_exist():
    pytest.importorskip("serial")
    fine, text = examine(lambda: SerialTransport("COM250"), "COM250", None)
    assert not fine and "PORT NOT FOUND" in text


class Speaker:
    """A TCP server that answers every connection with fixed bytes."""

    def __init__(self, data):
        self.data, self.server = data, socket.create_server(("127.0.0.1", 0))
        self.port = self.server.getsockname()[1]
        threading.Thread(target=self._run, daemon=True).start()

    def _run(self):
        self.clients = []
        try:
            while True:
                self.clients.append(self.server.accept()[0])
                self.clients[-1].sendall(self.data)
        except OSError:
            pass

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.server.close()


@pytest.mark.parametrize("data, name, words", [
    (b"", "NO DATA", ""), (b"ESP-ROM:esp32s3\r\nwaiting for download\r\n", "WRONG FIRMWARE", "waiting for download"),
    (protocol.encode_packet(protocol.TYPE_TEXT, b"OK"), "WRONG PROTOCOL", "version [1]")])
def test_what_comes_after_connecting(data, name, words):
    with Speaker(data) as speaker:
        fine, text = examine(tcp(speaker.port))
    assert not fine and f"PROBLEM: {name}." in text and words in text


def test_wrong_protocol_in_hello():
    with Simulator(speed=100) as sim:
        sim.hello_extra = {"protocol": 5}
        fine, text = examine(tcp(sim.port))
    assert not fine and "protocol 5" in text


def test_versions_in_one_stream():
    old = protocol.encode_packet(protocol.TYPE_TEXT, b"OK HELLO")
    assert doctor.versions(b"\xA5\x5Axx" + old + FILES["reply"] + b"\xA5") == {1, 4}
    assert doctor.versions(FILES["reply"][:-1]) == set()


def test_healthy_device():
    with Simulator(speed=100, pretend_real=True) as sim:
        fine, text = examine(tcp(sim.port))
        assert fine and "protocol 4" in text and "PROBLEM" not in text
        fine, text = examine(tcp(sim.port), wake=True)
        assert fine and "has passed its start" in text and sim.state == p.OFF


def test_a_board_that_is_still_on_is_started_again():
    """A window was closed during a recording, or WAKE was sent by hand. WAKE is only possible from OFF."""
    with Simulator(speed=100, pretend_real=True) as sim:
        device = Device(tcp(sim.port), say=lambda text: None)
        device.wake()
        device.close()
        assert sim.state == p.READY
        fine, text = examine(tcp(sim.port), wake=True)
        assert fine and "PROBLEM" not in text and "has passed its start" in text and sim.state == p.OFF


def test_a_refused_command_is_no_reason_to_flash_again(monkeypatch):
    def refuse(*_, **__):
        raise Refused("WAKE", "ERR WAKE STATE")

    monkeypatch.setattr(Device, "wake", refuse)
    with Simulator(speed=100) as sim:
        fine, text = examine(tcp(sim.port), wake=True)
    assert not fine and "PROBLEM: COMMAND REFUSED." in text and "ERR WAKE STATE" in text and "flash" not in text


def test_usb_is_never_advised_without_undocking_first():
    for name, (_, cure) in doctor.PROBLEMS.items():
        if re.search(r"`wifi |`send |USB cable", cure):
            assert doctor.UNDOCK in cure, name
    order = [doctor.UNDOCK.index(part) for part in ("EEG supply off", "host supply", "0.1 V", "out of the carrier", "connect USB")]
    assert order == sorted(order)
    assert FAULTS[14][2].endswith("only with both supplies off.")
    assert "base on top" in FAULTS[13][2]


@pytest.mark.parametrize("boards, ask, found", [(1, 2, "found: base"), (2, 1, "found: both boards")])
def test_simulator_names_the_boards_like_the_firmware(boards, ask, found):
    with Simulator(boards=boards, speed=100) as sim:
        device = Device(tcp(sim.port), say=lambda text: None)
        with pytest.raises(BoardFault) as fault:
            device.wake(ask)
        device.close()
    assert fault.value.code == 14 and detail_text(14, fault.value.detail) == found


def test_board_not_answering():
    with Simulator(speed=100) as sim:
        sim.start_fault = 3
        fine, text = examine(tcp(sim.port), wake=True)
        assert not fine and "PROBLEM: BOARD NOT ANSWERING." in text and "Is the EEG supply on?" in text
        fine, text = examine(tcp(sim.port))  # the stored fault is explained as well
        assert not fine and "RUN_OK_TIMEOUT" in text and "run doctor with --wake" in text


def test_a_repaired_board_is_good_at_once():
    """The fault stays stored until the next start. That must not keep `doctor --wake` from starting."""
    with Simulator(speed=100, boards=1) as sim:
        sim.start_fault = 3
        assert not examine(tcp(sim.port), wake=True)[0]
        sim.repair()  # the person switches the EEG supply on
        fine, text = examine(tcp(sim.port), wake=True)
        assert fine and "PROBLEM" not in text and "fault 3 is stored from before" in text and "the base alone" in text
        assert examine(tcp(sim.port))[0]


@pytest.mark.parametrize("problem, name, words", [("wrong password", "WRONG PASSWORD", "wifi show"),
                                                  ("network not found", "NETWORK NOT FOUND", "2.4 GHz")])
def test_the_module_cannot_join_its_network(problem, name, words):
    with Simulator(speed=100) as sim:
        sim.wifi_joined, sim.wifi_problem = "school", problem
        fine, text = examine(tcp(sim.port), port="COM7")  # over USB the Wi-Fi is what the person wants to repair
        assert not fine and f"PROBLEM: {name}." in text and words in text and "own access point Neuronic-SIM" in text
        # over Wi-Fi the computer is connected through the module's own network, so the test of the board must go on
        fine, text = examine(tcp(sim.port), wake=True)
        assert fine and "PROBLEM" not in text and f"could not join the network that is set: {problem}" in text
        assert "Starting the EEG board" in text
        sim.wifi_extra = {"state": "joining"}  # then this computer is connected in another way, and the problem is real
        assert not examine(tcp(sim.port), wake=True)[0]


def test_radio_does_not_start():
    with Simulator(speed=100, usb=True) as sim:
        sim.wifi_extra = {"works": False}
        fine, text = examine(tcp(sim.port))
    assert not fine and "PROBLEM: RADIO DOES NOT START." in text


def test_another_computer_has_the_module(monkeypatch):
    monkeypatch.setattr(device_module, "BUSY_S", 0.5)
    monkeypatch.setattr(device_module, "RETRY_S", 0.1)
    with Simulator(speed=100) as sim:
        first = Device(tcp(sim.port), say=lambda text: None)
        first.command("HELLO")
        fine, text = examine(tcp(sim.port))
        assert not fine and "PROBLEM: MODULE BUSY." in text
        assert first.command("STATS") == "STATS"  # the first one was not disturbed
        # it leaves while the second one waits: then the second one gets the module by itself
        monkeypatch.setattr(device_module, "BUSY_S", 10)
        threading.Timer(0.5, first.close).start()
        fine, text = examine(tcp(sim.port))
        assert fine and "own access point Neuronic-SIM" in text


def test_every_problem_has_a_cure_and_a_test():
    text = Path(__file__).read_text(encoding="utf-8")
    for name, (problem, cure) in doctor.PROBLEMS.items():
        assert name in text and len(problem) > 20 and len(cure) > 40


def test_port_list_and_fault_from_the_command_line(capsys):
    assert app.main(["doctor", "--fault", "3"]) == 0 and "RUN_OK_TIMEOUT" in capsys.readouterr().out
    assert app.main(["doctor", "--faults"]) == 0 and "INTERNAL" in capsys.readouterr().out
    assert app.main(["doctor"]) == 0 and "Serial ports" in capsys.readouterr().out


# ---- Wi-Fi ----

@pytest.mark.parametrize("state, text", [
    ({"state": "joined", "address": "10.0.0.5", "port": 5299}, "that was set over USB. Its address is 10.0.0.5, port 5299"),
    ({"state": "joining", "problem": "none"}, "joining a network."), ({"state": "off"}, "radio is off"), ({}, "says nothing"),
    ({"state": "joining", "problem": "network not found"}, "last problem: network not found"), ({"works": False}, "did not start")])
def test_state_of_the_wifi_in_words(state, text):
    assert text in wifi.words(state)


def test_join_command_escapes_quotes():
    assert wifi.join_command('my "net"', "back\\slash1") == 'WIFI JOIN "my \\"net\\"" "back\\\\slash1"'
    assert len(wifi.join_command('"' * 32, "\\" * 63).encode()) <= 255


@pytest.mark.parametrize("name, password", [("", "12345678"), ("x" * 33, "12345678"), ("я" * 17, "12345678"), ("net", "1234567"),
                                            ("net", "x" * 64), ("a\tb", "12345678"), ("net", "1234567\n8")])
def test_join_refuses_what_the_protocol_forbids(name, password):
    with pytest.raises(ValueError) as error:
        wifi.join_command(name, password)
    assert password not in str(error.value)


def test_wifi_setup_through_usb(monkeypatch, capsys, tmp_path):
    secret = 'p"ass\\word 77'
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("builtins.input", lambda question: "Мрежа 1")
    monkeypatch.setattr("getpass.getpass", lambda question: secret)
    with Simulator(speed=100, usb=True) as sim:
        monkeypatch.setattr(app, "SerialTransport", lambda port: TcpTransport("127.0.0.1", sim.port))
        assert app.main(["wifi", "show", "--port", "COM4"]) == 0
        assert "sim-only-password" in capsys.readouterr().out  # the only place where it may appear
        assert app.main(["wifi", "join", "--port", "COM4"]) == 0
        assert (sim.wifi_joined, sim.password) == ("Мрежа 1", secret)
        out = capsys.readouterr()
        assert secret not in out.out + out.err and "Мрежа 1" in out.out and "--tcp 10.0.0.5" in out.out
        assert app.main(["wifi", "status", "--port", "COM4"]) == 0 and app.main(["wifi", "ap", "--port", "COM4"]) == 0
        assert app.main(["send", f'WIFI JOIN "x" "{secret}"', "--port", "COM4"]) == 2  # would stay in the history of the console
        out = capsys.readouterr()
        assert secret not in out.out + out.err
    assert list(tmp_path.iterdir()) == []  # not one file


def test_passwords_never_get_into_a_recording_or_an_error(tmp_path):
    with Simulator(speed=100) as sim:  # over TCP the device refuses: that error must not repeat the password
        device = Device(tcp(sim.port), tmp_path, lambda text: None)
        for command in ('WIFI JOIN "net" "topsecret99"', "wifi show"):
            with pytest.raises(DeviceError) as error:
                device.command(command)
            assert "topsecret99" not in str(error.value)
        device.close()
        device = Device(tcp(sim.port), say=lambda text: None)
        with pytest.raises(DeviceError) as error:
            device.command('WIFI JOIN "net" "topsecret99"')
        assert "topsecret99" not in str(error.value) and "USB" in str(error.value)
        device.close()
    assert not any(b"topsecret99" in path.read_bytes() for path in tmp_path.rglob("*") if path.is_file())


def test_wifi_needs_usb(capsys):
    with pytest.raises(SystemExit):
        app.main(["wifi", "show", "--tcp", "127.0.0.1"])


# ---- the older protocol still works through the same start ----

def test_old_device_is_recognised(tmp_path, capsys):
    with FakeDevice(port=0) as old:
        address = f"127.0.0.1:{old.port}"
        assert app.main(["hello", "--tcp", address]) == 0
        assert json.loads(capsys.readouterr().out.split("assembly.")[1])["protocol"] == 1
        assert app.main(["record", "--tcp", address, "--duration", "0.3", "--out", str(tmp_path)]) == 0
        assert app.main(["live", "--tcp", address]) == 2
        assert app.main(["send", "STATS", "--tcp", address]) == 2
    folder, = tmp_path.iterdir()
    assert (folder / "frames.csv").exists() and (folder / "report.json").exists()
    assert app.main(["report", str(folder)]) == 0


def test_old_control_words_work_with_the_new_device_too(capsys):
    with Simulator(speed=100) as sim:
        address = f"127.0.0.1:{sim.port}"
        assert app.main(["mode", "test", "--tcp", address]) == 0 and "OK MODE" in capsys.readouterr().out
        assert app.main(["stats", "--tcp", address]) == 0 and "samples_read" in capsys.readouterr().out
        assert app.main(["hello", "--tcp", address]) == 0 and '"synthetic": true' in capsys.readouterr().out


@pytest.mark.parametrize("failed_call", [1, 2])
def test_doctor_never_reports_success_if_off_was_not_confirmed(monkeypatch, failed_call):
    original = Device.sleep
    calls = []

    def interrupted(self):
        calls.append(True)
        if len(calls) == failed_call:
            raise DeviceError("no response")
        original(self)

    monkeypatch.setattr(Device, "sleep", interrupted)
    with Simulator(speed=60) as sim:
        fine, text = examine(tcp(sim.port), wake=True)
    assert not fine and "SLEEP was not confirmed" in text
    assert "has passed its start" not in text and "EEG supply off now" in text
    assert ("Starting the EEG" in text) == (failed_call == 2)


def test_docked_operations_do_not_use_a_usb_port(monkeypatch, capsys):
    monkeypatch.setattr(app, "_open", lambda args: (lambda: type("USB", (), {"close": lambda self: None})(), None))
    for command in (["doctor", "--wake"], ["send", "  WAKE 2"], ["record"], ["live"]):
        assert app.main([*command, "--port", "COM250"]) != 0
        captured = capsys.readouterr()
        assert "USB" in captured.out + captured.err
