"""The one start for everything: python -m neuronic_recorder <command>."""

from __future__ import annotations

import argparse
from collections import deque
import getpass
import json
from pathlib import Path
import re
import sys
import time

from . import cli as old_cli, device as device_module, doctor, proto4 as p, wifi
from .device import BoardFault, Device, DeviceError, NoAnswer
from .faults import explain
from .limits import LIMITS
from .recorder import SaveError, replay
from .session import REPO_ROOT
from .transport import SerialTransport, TcpTransport

HOME = "192.168.4.1"  # address of an ESP32 that is its own access point
OLD_ONLY = ("sclk", "report", "plot", "simulate")
OLD_CONTROL = ("hello", "wake", "mode", "regdump", "stats", "sleep")
EXAMPLES = f"""first steps, without any board:
  python -m neuronic_recorder simulator                      a pretended device (leave this window open)
  python -m neuronic_recorder live --tcp 127.0.0.1           look at it in a second window

with the module:
  python -m neuronic_recorder doctor --port COM4             what is wrong, and what to do
  python -m neuronic_recorder wifi show --port COM4          name and password of its Wi-Fi
  python -m neuronic_recorder record --tcp {HOME} --duration 60
  python -m neuronic_recorder bench C3 --tcp {HOME} --board "base 1"

older devices (protocol 1): record, hello, wake, mode, regdump, stats, sleep, sclk, report, plot, simulate.
{p.BENCH_ONLY}"""


def _connection(parser: argparse.ArgumentParser, usb: bool = True, tcp: bool = True) -> None:
    group = parser.add_mutually_exclusive_group(required=True)
    if usb:
        group.add_argument("--port", help="USB: the serial port, for example COM4. Only with the module out of the carrier")
    if tcp:
        group.add_argument("--tcp", metavar="ADDRESS", help=f"Wi-Fi: the address of the module, for example {HOME}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m neuronic_recorder", epilog=EXAMPLES, formatter_class=argparse.RawDescriptionHelpFormatter,
        description="Records, shows and tests the Neuronic A0.8 bench device.")
    commands = parser.add_subparsers(dest="action", required=True, metavar="COMMAND")

    def recording(name: str, text: str, duration: float | None) -> None:
        command = commands.add_parser(name, help=text, description=text)
        _connection(command)
        command.add_argument("--duration", type=float, default=duration, help="length in seconds")
        command.add_argument("--mode", choices=p.MODES + ("MVDD",), help="what the inputs measure (NORMAL if left out)")
        command.add_argument("--gain", type=int, choices=p.GAINS, help="amplification (12 if left out)")
        command.add_argument("--boards", type=int, choices=(1, 2), help="insist on 1 or 2 boards")
        command.add_argument("--synthetic", action="store_true", help="invented data from the module, no EEG board needed")
        command.add_argument("--out", type=Path, help="folder for the recordings (data/recordings if left out)")

    recording("record", "save a recording", 60.0)
    recording("live", "save a recording and show it in a window until the window is closed", None)
    command = commands.add_parser("replay", help="make the decoded files again from the raw bytes")
    command.add_argument("folder", type=Path, help="folder of a recording session, or its raw.bin")
    command.add_argument("--out", type=Path, help="new folder for the result")
    command = commands.add_parser("bench", help="guided bench tests C3 to G10 with a report")
    command.add_argument("steps", nargs="*", metavar="STEP", help="for example C3 or G1. Without a step: the list")
    command.add_argument("--board", help="name of the board, for example \"base 1\"")
    command.add_argument("--setup", choices=("base", "stack"), help="for G: the base alone or the stack")
    command.add_argument("--tcp", metavar="ADDRESS", default=HOME, help=f"address of the module ({HOME} if left out)")
    command.add_argument("--again", action="store_true", help="begin the step from the start")
    command.add_argument("--out", type=Path, help="folder for the reports (data/bench if left out)")
    command = commands.add_parser("doctor", help="find out what is wrong and what to do")
    group = command.add_mutually_exclusive_group()
    group.add_argument("--port", help="check a USB connection, for example COM4")
    group.add_argument("--tcp", metavar="ADDRESS", help=f"check a Wi-Fi connection, for example {HOME}")
    group.add_argument("--fault", type=int, metavar="CODE", help="explain one fault code")
    group.add_argument("--faults", action="store_true", help="explain all fault codes")
    command.add_argument("--wake", action="store_true", help="also start the EEG board")
    command = commands.add_parser("wifi", help="set up the Wi-Fi of the module over USB")
    command.add_argument("what", choices=("show", "join", "ap", "status"),
                         help="show name and password, join a network, open the own access point again, show the state")
    _connection(command, tcp=False)
    command = commands.add_parser("send", help="send one command of the protocol and show the answer")
    command.add_argument("text", help="for example \"STATS\"")
    _connection(command)
    command = commands.add_parser("simulator", help="a pretended device for practice, everything is SYNTHETIC")
    command.add_argument("--listen", type=int, default=p.TCP_PORT, metavar="PORT", help="TCP port (5299 if left out)")
    command.add_argument("--boards", type=int, choices=(1, 2), default=2)
    command.add_argument("--speed", type=float, default=1.0, help="10 = ten times faster than real time")
    command.add_argument("--fault", action="append", default=[], metavar="NAME", help="see --list-faults. Can be repeated")
    command.add_argument("--list-faults", action="store_true")
    for name in OLD_CONTROL:
        command = commands.add_parser(name)
        if name == "mode":
            command.add_argument("mode")
        _connection(command)
    return parser


# ---- connection ----

def _address(text: str) -> tuple[str, int]:
    host, _, port = text.rpartition(":") if ":" in text else (text, "", str(p.TCP_PORT))
    if not host or not port.isdigit():
        raise ValueError(f"{text!r} is not an address. Example: {HOME}")
    return host, int(port)


def _connector(args):
    if getattr(args, "port", None):
        return lambda: SerialTransport(args.port)
    host, port = _address(args.tcp)
    return lambda: TcpTransport(host, port)


class _Peeked:
    """A connection whose first bytes were already looked at. They are handed out again, none is lost."""

    def __init__(self, transport) -> None:
        self._transport = transport
        self._chunks: deque = deque()
        self.send, self.close = transport.send, transport.close

    def look(self) -> str | None:
        original = self._transport.receive

        class Keeping:
            send = self._transport.send

            @staticmethod
            def receive(timeout):
                self._chunks.append(original(timeout))
                return self._chunks[-1]

        data = doctor.listen(Keeping)
        return "old" if 1 in doctor.versions(data) else doctor.heard_problem(data)

    def receive(self, timeout: float):
        return self._chunks.popleft() if self._chunks else self._transport.receive(timeout)


def _open(args) -> tuple[object, str | None]:
    """First connection and what is wrong with it: None, "old" for protocol 1, or a name in doctor.PROBLEMS."""
    connect = _connector(args)
    port = getattr(args, "port", None)
    try:
        first = _Peeked(connect())
    except OSError as error:
        return None, doctor.connection_problem(error, port, None if port else _address(args.tcp)[0])
    try:
        problem = first.look()
    except OSError:
        problem = "NO DATA"
    if problem:
        first.close()
        return None, problem
    waiting = [first]
    return (lambda: waiting.pop() if waiting else connect()), None


def _need(args):
    connect, problem = _open(args)
    if problem:
        raise _Trouble("WRONG PROTOCOL" if problem == "old" else problem)
    return connect


class _Trouble(Exception):
    pass


# ---- commands ----

def _record(args, connect) -> int:
    if args.mode == "MVDD":
        raise ValueError("MVDD is a mode of the older protocol. Here it is called SUPPLY.")
    if args.duration is not None and not args.duration > 0:
        raise ValueError("the duration must be more than 0 seconds")
    out = old_cli._checked_out_dir(args.out or REPO_ROOT / "data" / "recordings")
    view = None
    if args.action == "live":
        from .live import LiveView

        view = LiveView()
    try:
        device = Device(connect, out, listener=view.show if view else None)
    except BaseException:
        if view:
            view.close()
        raise
    print(f"Everything is saved in {device.capture.folder}")
    try:
        _recording(device, args, view)
    finally:
        if view:
            view.close()
        try:
            device.command("SLEEP")
        except (DeviceError, SaveError):
            pass
        device.close()
        if view and view.left_out:
            print(f"The window left out {view.left_out} blocks because it was too slow. The files have them.")
    return 0


def _recording(device: Device, args, view) -> None:
    hello = device.check_protocol()
    print(f"Firmware {hello.get('firmware')}, git {hello.get('git')}, build {hello.get('build')}"
          + (", with changes that are not in Git" if hello.get("dirty") else ""))
    device.command("SLEEP")
    if args.synthetic:
        key, stop = device.start(f"SIM START {args.boards or 2}"), "SIM STOP"
    else:
        mode = args.mode or "NORMAL"
        device.command(f"MODE {mode}" + (f" {args.gain}" if args.gain else ""))
        print("Starting the board, about 12 s:")
        device.wake(args.boards, retry=True)
        key, stop = device.start(), "STOP"
        found = (device.begins.get(key) or {}).get("boards")
        print("Boards: " + ("base and expansion." if found == 3 else "the base alone."))
        if found == 1 and args.boards is None:
            print("Is an expansion fitted? Then its ADC does not answer. Try --boards 2, it tells you why.")
    if args.synthetic or hello.get("synthetic"):
        print("SYNTHETIC data. This is not a measurement.")
    length = float("inf") if args.duration is None else args.duration
    last_tick = device.started[key] + length * p.TICKS_PER_S
    deadline = time.monotonic() + length + device_module.LATE_S
    print("Recording. " + ("Close the window or press Ctrl+C to stop." if view else "Ctrl+C stops earlier."))

    def over() -> bool:
        ticks = device.last_data[1] if device.last_data and device.last_data[0] == key else 0
        return ticks >= last_tick or time.monotonic() > deadline or view is not None and not view.open

    try:
        while True:
            device.wait_until(lambda: key in device.ends or over(), float("inf"))
            if key not in device.ends:
                break
            end, mark = device.ends[key], device.mark()
            print(explain(end["cause"], end["detail"]) if end["cause"] else "The device ended the recording.")
            # After a fault the device may start again by itself. That is a new recording in its own folder.
            following = device.wait_until(
                lambda: [k for k in device.begins if k[:2] == key[:2] and k[2] > key[2]]
                or [c for _, c in device.since(0, p.STATE) if c["state"] in (p.LOCKED, p.OFF)
                    and c["ticks"] >= end["end_ticks"]], 90)
            if not following or isinstance(following[0], dict):
                raise DeviceError("The device does not start again by itself.")
            key = following[0]
            print("The device started again by itself. This is a new recording.")
    except KeyboardInterrupt:
        print("Stopping.")
    try:
        device.stop(key, stop)
    except NoAnswer as error:
        raise DeviceError(f"{error} The files are safe, but the board may still be running: "
                          "switch the EEG supply off, then the host supply.") from None


def _replay(args) -> int:
    out, different = replay(args.folder, args.out)
    print(f"Written: {out}")
    if different:
        print("These files are not the same as the ones made while recording:\n  " + "\n  ".join(different)
              + "\nIf the program was interrupted, the new ones are the complete ones.")
    else:
        print("All files are the same as the ones made while recording, byte for byte.")
    return 0


def _folder_name(board: str) -> str:
    """Windows allows neither these signs nor names like CON or a dot at the end."""
    return "board_" + (re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", board).strip(" .") or "_")


def _bench(args) -> int:
    from .bench import STEPS, Bench

    if not args.steps:
        print("Steps, in this order:")
        for step in STEPS:
            print(f"  {step.id:5} {step.title} ({' and '.join(step.setups)})")
        print(f"The limits come from the bench plan, {len(LIMITS)} in all, each with its line. Start one step with:\n"
              f'  python -m neuronic_recorder bench C3 --board "base 1" --tcp {HOME}')
        return 0
    steps = {step.id: step for step in STEPS}
    wanted = [text.upper() for text in args.steps]
    if unknown := [text for text in wanted if text not in steps]:
        raise ValueError(f"There is no step {', '.join(unknown)}. Run `bench` alone for the list.")
    if not (args.board or "").strip():
        raise ValueError('Give the board a name, for example --board "base 1". Every board has its own report.')
    setups = {}
    for name in wanted:
        possible = steps[name].setups
        setup = args.setup or possible[0]
        if len(possible) == 2 and not args.setup:
            raise ValueError(f"{name} is done with the base alone and again with the stack. Add --setup base or --setup stack.")
        if setup not in possible:
            raise ValueError(f"{name} is a test for the {possible[0]}, not for the {setup}.")
        setups[name] = setup
    if len(set(setups.values())) > 1:
        raise ValueError("Do the steps of the base and of the stack one after another, not in one call.")
    folder = old_cli._checked_out_dir(args.out or REPO_ROOT / "data" / "bench") / _folder_name(args.board)
    bench = Bench(folder, args.board.strip(), setups[wanted[0]], _connector(args), input)
    try:
        verdicts = {name: bench.run(steps[name], args.again) for name in wanted}
    finally:
        bench.close()
    print("\n".join(f"{name}: {verdict}" for name, verdict in verdicts.items()))
    return 0 if set(verdicts.values()) == {"PASS"} else 1


def _doctor(args) -> int:
    if args.fault is not None or args.faults:
        print(doctor.faults_text(args.fault))
        return 0
    if not args.port and not args.tcp:
        lines = doctor.serial_ports()
        print("Serial ports of this computer:" + "".join(f"\n  {line}" for line in lines or ["none"]))
        print(f"Now run doctor again with --port COM... (USB) or --tcp {HOME} (Wi-Fi).")
        return 0
    host = None if args.port else _address(args.tcp)[0]
    return 0 if doctor.run(_connector(args), args.port, host, args.wake) else 1


def _wifi(args) -> int:
    device = Device(_need(args))
    try:
        wifi.run(device, args.what, input, getpass.getpass)
    finally:
        device.close()
    return 0


def _send(args, connect=None) -> int:
    if args.text.upper().startswith("WIFI JOIN"):
        raise ValueError("Use `wifi join`. It asks for the password without showing it.")
    device = Device(connect or _need(args))
    try:
        mark = device.mark()
        print("OK " + device.command(args.text))
        for kind in (p.CONFIG, p.SUPPLY, p.APP):
            for _, content in device.since(mark, kind):
                print(p.NAMES[kind], json.dumps(content, indent=2))
        if args.text.upper() in ("HELLO", "STATS"):
            print(json.dumps(device.hello if args.text.upper() == "HELLO" else device.stats, indent=2))
    finally:
        device.close()
    return 0


def _simulator(args) -> int:
    from .sim4 import FAULTS, Simulator, serve

    if args.list_faults:
        print("\n".join(f"  {name:8} {text}" for name, text in FAULTS.items()))
        return 0
    simulator = Simulator(args.listen, args.boards, args.speed, args.fault)
    print(f"Pretended device on 127.0.0.1:{simulator.port}. Everything it sends is SYNTHETIC. Ctrl+C stops it.", flush=True)
    serve(simulator)
    return 0


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    for stream in (sys.stdout, sys.stderr):  # a Windows console may not know every letter of a path
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    if argv and argv[0] in OLD_ONLY:
        return old_cli.main(argv)
    args = build_parser().parse_args(argv)
    print(p.BENCH_ONLY)
    try:
        if args.action in ("record", "live", *OLD_CONTROL):
            connect, problem = _open(args)
            if problem == "old":
                if args.action == "live":
                    raise ValueError("The live view needs a device with protocol 4.")
                return old_cli.main(_old_arguments(args))
            if problem:
                raise _Trouble(problem)
            if args.action in OLD_CONTROL:
                args.text = " ".join([args.action, getattr(args, "mode", "")]).strip().upper()
                return _send(args, connect)
            return _record(args, connect)
        return {"replay": _replay, "bench": _bench, "doctor": _doctor, "wifi": _wifi, "send": _send,
                "simulator": _simulator}[args.action](args)
    except _Trouble as trouble:
        doctor.tell(str(trouble))
        return 2
    except KeyboardInterrupt:
        print("Stopped.")
        return 130
    except BoardFault as fault:
        print(fault)
        return 1
    except SaveError as error:
        print(f"NOT SAVED: {error}", file=sys.stderr)
        return 3
    except (DeviceError, OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2


def _old_arguments(args) -> list[str]:
    """The same command for the recorder of protocol 1."""
    result = [args.action] + ([args.mode] if args.action == "mode" else [])
    result += ["--port", args.port] if args.port else ["--tcp", "{}:{}".format(*_address(args.tcp))]
    if args.action == "record":
        result += ["--mode", args.mode or "TEST", "--duration", str(args.duration)]
        result += ["--out", str(args.out)] if args.out else []
    return result
