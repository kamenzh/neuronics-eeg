"""One protocol 4 device: connection with reconnect, commands with their reply, and what it sent.

A thread of its own reads all the time and hands every byte to the capture first. So saving goes on
while a person reads a meter, and nothing that waits here can hold it up.
"""

from __future__ import annotations

from collections import defaultdict
import ctypes
from dataclasses import dataclass
import re
import sys
import threading
import time

import numpy as np

from . import proto4 as p
from .faults import explain
from .recorder import Capture

SILENCE_S = 5.0  # STATS come once per second, so this is a lost connection
RETRY_S = 1.0
START_TIMEOUT_S = 40.0  # a start takes about 11.5 s, with three new starts longer
ANSWER_S = 5.0
BUSY = "ERR ? BUSY"
BUSY_S = 12.0  # the module needs up to 10 s to notice that the computer before is gone
REPEATABLE = ("HELLO", "STATS", "STOP", "SLEEP", "MODE", "REGDUMP")  # doing it twice does no harm
SETTLE_S = 1.0  # after SLEEP a recording needs up to 24 ms to end
LATE_S = 10.0  # by the clock of the computer a recording may take this much longer
KEEP = 20000  # packets other than DATA that stay in memory

ERROR_WORDS = {
    "UNKNOWN": "the firmware does not know this command",
    "RANGE": "this value is not allowed",
    "STATE": "not possible in the present state",
    "BIAS": "switch BIAS off first",
    "CODE": "the second step of BIAS was wrong or came too late",
    "LINK": "not possible over this connection. Wi-Fi settings need USB",
    "STORE": "the module could not save the setting. Run `send SELFTEST` and look at settings_memory",
}


class DeviceError(Exception):
    """Something the user must read. Never contains a password."""


class NoAnswer(DeviceError):
    pass


class Busy(NoAnswer):
    def __init__(self) -> None:
        super().__init__("Another computer or another window controls the module.")


class NotSent(NoAnswer):
    pass


class Refused(DeviceError):
    def __init__(self, command: str, text: str) -> None:
        self.reason = (text.split() + ["", "", ""])[2] if text.startswith("ERR") else text
        words = ERROR_WORDS.get(text.split()[-1] if text.split() else "", "")
        super().__init__(f"The device refused {command}: {text}" + (f" ({words})" if words else ""))


class BoardFault(DeviceError):
    def __init__(self, code: int, detail: int) -> None:
        self.code, self.detail = code, detail
        super().__init__(explain(code, detail))


@dataclass
class Samples:
    """All samples of one recording that arrived, in order. Gaps show as jumps in `index`."""

    key: tuple[int, int, int]
    synthetic: bool
    begin: dict | None
    end: dict | None
    data: p.Data | None

    @property
    def uv(self) -> np.ndarray:
        return self.data.codes * p.uv_per_code(self.data.gain)


def shown(command: str) -> str:
    """The command without its password."""
    return "WIFI JOIN ..." if command.upper().startswith("WIFI JOIN") else command


def stay_awake() -> int:
    """Windows must not go to sleep during a long measurement. This ends by itself when the calling thread ends."""
    if sys.platform != "win32":
        return 0
    return ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)  # ES_CONTINUOUS | ES_SYSTEM_REQUIRED


class Device:
    def __init__(self, connect, folder=None, say=print, keep_data: bool = False, listener=None) -> None:
        """`connect` makes a new Transport. With `folder` everything is saved there."""
        self._connect, self._say, self._listener = connect, say, listener
        self._keep_data = keep_data
        self._changed = threading.Condition()
        self._log: list[tuple[int, p.Packet, dict]] = []
        self._log_first = 0  # number of the first packet in _log
        self._samples: dict[tuple, list[p.Data]] = defaultdict(list)
        self.begins: dict[tuple, dict] = {}
        self.ends: dict[tuple, dict] = {}
        self.started: dict[tuple, int] = {}  # ticks of the start of each recording
        self._last_log = ""
        self.hello: dict | None = None
        self.stats: dict | None = None
        self.last_data: tuple[tuple, int] | None = None  # key, ticks
        self.synthetic_seen = False
        self.boot_id: int | None = None
        self.failure: Exception | None = None
        self.connected = True
        self.times_lost = 0
        self._busy = False  # the module has said that another computer controls it
        self.quiet_until = 0.0
        self._closing = threading.Event()
        self._reader = p.Reader()
        self._transport = connect()  # errors of the first connection go to the caller
        self.capture = Capture(folder, self._store, say) if folder else None
        self._thread = threading.Thread(target=self._run, name="neuronic-device", daemon=True)
        self._thread.start()

    # ---- the reading thread ----

    def _run(self) -> None:
        stay_awake()
        heard = time.monotonic()
        try:
            while not self._closing.is_set():
                if self._transport is None and (self._closing.wait(RETRY_S) or not self._reconnect()):
                    if self.capture:
                        self.capture.save()
                    continue
                try:
                    chunk = self._transport.receive(0.2)
                except TimeoutError:
                    if self.capture:
                        self.capture.save()
                    if time.monotonic() > max(heard, self.quiet_until, self._connected_at) + SILENCE_S:
                        self._lost(f"nothing was received for {SILENCE_S:.0f} s")
                    continue
                except OSError as error:
                    self._lost(str(error))
                    continue
                heard = time.monotonic()
                if self.capture:
                    self.capture.feed(chunk.data)
                else:
                    for packet in self._reader.feed(chunk.data):
                        try:
                            self._store(packet, p.decode(packet))
                        except (ValueError, RecursionError):
                            pass
        except Exception as error:  # a dead thread must never look like a quiet device
            with self._changed:
                self.failure = error
                self._changed.notify_all()

    _connected_at = 0.0

    def _lost(self, why: str) -> None:
        if self._closing.is_set():
            return
        transport, self._transport = self._transport, None
        transport.close()
        if not self.connected:
            return  # a new connection that did not bring one packet
        self.connected = False
        self.times_lost += 1
        self._lost_at = time.monotonic()
        if not self._busy and time.monotonic() > self.quiet_until:
            self._say(f"CONNECTION LOST: {why}. If the board has power, it goes on recording. Trying again every second.")
        if self.capture:
            self.capture.note("connection lost", why=why)
        with self._changed:
            self._changed.notify_all()

    def _reconnect(self) -> bool:
        try:
            transport = self._connect()
        except OSError:
            return False
        try:
            transport.send(b"HELLO\n")
        except OSError:
            transport.close()
            return False
        self._transport = transport
        self._connected_at = time.monotonic()
        return True

    def _first_packets(self, busy: bool) -> None:
        """The first packet of a new connection tells whether the module takes this computer or sends it away."""
        if busy and not self._busy:
            self._say("Another computer or another window controls the module. Trying again every second.")
        self._busy = busy
        if busy or self.connected:
            return
        gone = time.monotonic() - self._lost_at
        self._say(f"CONNECTED AGAIN after {gone:.0f} s. The module keeps a few seconds of samples and sends them now. "
                  "If some did not fit, they are marked as a gap.")
        if self.capture:
            self.capture.note("connected again", seconds=round(gone, 1))
        with self._changed:
            self.connected = True
            self._changed.notify_all()

    def _store(self, packet: p.Packet, content) -> None:
        self._first_packets(packet.kind == p.REPLY and content["text"] == BUSY)
        if self._listener:
            self._listener(packet, content)
        if p.is_filler(packet):
            return
        with self._changed:
            self.synthetic_seen |= packet.synthetic
            self.boot_id = packet.boot_id
            if packet.kind == p.DATA:
                self.last_data = packet.key, int(content.t1[-1])
                self.started.setdefault(packet.key, int(content.t1[0]))  # if BEGIN was lost
                if self._keep_data:
                    self._samples[packet.key].append(content)
            elif packet.kind == p.LOG:
                if content["text"] != self._last_log:
                    self._last_log = content["text"]
                    self._say(f"Device: {content['text']}")
            elif packet.kind == p.STATS:
                self.stats = content
            else:
                if packet.kind == p.HELLO:
                    self.hello = content
                elif packet.kind == p.BEGIN:
                    self.begins[packet.key] = content
                    self.started[packet.key] = content["ticks"]
                elif packet.kind == p.END:
                    self.ends[packet.key] = content
                self._log.append((self._log_first + len(self._log), packet, content))
                if len(self._log) > KEEP:
                    del self._log[: KEEP // 2]
                    self._log_first += KEEP // 2
            self._changed.notify_all()

    # ---- for the program ----

    def mark(self) -> int:
        """Number of the next packet: `wait` looks only at packets from a mark on."""
        with self._changed:
            return self._log_first + len(self._log)

    def since(self, mark: int, kind: int) -> list[tuple[p.Packet, dict]]:
        with self._changed:
            return [(packet, content) for number, packet, content in self._log if number >= mark and packet.kind == kind]

    def wait_until(self, condition, timeout: float):
        """Returns the first true result of `condition`, or None. Raises if saving has failed."""
        deadline = time.monotonic() + timeout
        with self._changed:
            while True:
                if self.failure:
                    raise self.failure
                result = condition()
                if result:
                    return result
                left = deadline - time.monotonic()
                if left <= 0:
                    return None
                self._changed.wait(min(left, 0.5))

    def wait(self, kind: int, timeout: float, mark: int, accept=lambda packet, content: True):
        """First packet of this kind from `mark` on that `accept` takes: (packet, content), or None."""
        def look():
            for number, packet, content in self._log[max(0, look.next - self._log_first):]:
                look.next = number + 1
                if packet.kind == kind and accept(packet, content):
                    return packet, content
            return None

        look.next = mark
        return self.wait_until(look, timeout)

    def command(self, command: str) -> str:
        """Sends one line and returns the text after "OK ". If the answer is lost, harmless commands are repeated.
        A busy module has not taken the command, and a command that could not be sent never reached it, so then every
        command is repeated for a while."""
        left, busy_until = 3 if command.split()[0] in REPEATABLE else 1, time.monotonic() + BUSY_S
        while True:
            try:
                return self._command(command)
            except (Busy, NotSent):
                if time.monotonic() > busy_until:
                    raise
                time.sleep(RETRY_S)  # the reading thread needs a moment to notice a closed connection
            except NoAnswer:
                left -= 1
                if not left:
                    raise
            self.wait_until(lambda: self.connected, 3 * RETRY_S)

    def _command(self, command: str) -> str:
        if self.capture and command.upper().split()[:2] in (["WIFI", "JOIN"], ["WIFI", "SHOW"]):
            raise DeviceError("Wi-Fi passwords must not get into a recording. Use the command `wifi`.")
        first = command.split()[0]
        mark = self.mark()
        transport = self._transport
        if self.capture:
            self.capture.note("command", text=command)
        try:
            if transport is None:
                raise ConnectionError("not connected")
            transport.send(command.encode("utf-8") + b"\n")
        except OSError as error:
            replies = self.since(0, p.REPLY)
            if replies and replies[-1][1]["text"] == BUSY:
                raise Busy() from None  # it said so before this command, and then closed the connection
            raise NotSent(f"{shown(command)} could not be sent: {error}") from None
        found = self.wait(p.REPLY, ANSWER_S, mark,
                          lambda _, c: (c["text"].split() + ["", ""])[1] in (first, "?"))
        if not found:
            raise NoAnswer(f"The device did not answer {shown(command)} within {ANSWER_S:.0f} s. "
                           "Run `doctor` to find out why.")
        text = found[1]["text"]
        if text == BUSY:
            raise Busy()
        if fault := re.fullmatch(r"ERR .* FAULT (\d+)", text):  # the board failed during this command
            states = [c for _, c in self.since(mark, p.STATE) if c["fault"] == int(fault[1])]
            raise BoardFault(int(fault[1]), states[-1]["detail"] if states else 0)
        if not text.startswith("OK "):
            raise Refused(shown(command), text)
        return text[3:]

    def check_protocol(self) -> dict:
        self.command("HELLO")
        hello = self.hello or {}
        if hello.get("protocol") != p.VERSION:
            raise DeviceError(f"The device says protocol {hello.get('protocol')}, this program needs {p.VERSION}.")
        return hello

    def wake(self, boards: int | None = None, retry: bool = False) -> None:
        """Starts the board up to READY. A fault raises BoardFault. With `retry` only if the device gives up."""
        mark = self.mark()
        with self._changed:
            self.stats = None
        try:
            self.command("WAKE" if boards is None else f"WAKE {boards}")
        except NoAnswer:
            if not self.since(mark, p.STATE):
                raise
            # only the answer was lost, the board is starting
        steps = set()

        def decided(_, state):
            if state["state"] == p.STARTING and state["step"] not in steps:
                steps.add(state["step"])
                self._say(f"  Start step {state['step']} of 9"
                          + (f", takes {state['normal_ms'] / 1000:.1f} s" if state["normal_ms"] else ""))
            return state["state"] == p.READY or state["fault"] and not (retry and state["restart_follows"])

        seen = mark

        def outcome():
            nonlocal seen
            for number, packet, content in self._log[max(0, seen - self._log_first):]:
                seen = number + 1
                if packet.kind == p.STATE and decided(packet, content):
                    return packet, content
            # STATS says it too, if the STATE packet was lost
            return self.stats and self.stats["state"] == p.READY and (None, {"fault": 0})

        found = self.wait_until(outcome, START_TIMEOUT_S)
        if not found:
            raise NoAnswer("The board did not become ready in time.")
        if found[1]["fault"]:
            raise BoardFault(found[1]["fault"], found[1]["detail"])

    def sleep(self) -> None:
        """Everything off. The answer comes at once, but a recording needs a moment to end, and until then the device
        refuses the next command. So this waits until it says OFF."""
        mark = self.mark()
        self.command("SLEEP")
        self.wait(p.STATE, SETTLE_S, mark, lambda _, state: state["state"] == p.OFF)

    def start(self, command: str = "START") -> tuple[int, int, int]:
        """Begins a recording and returns its key."""
        known = set(self.started)
        lost = None
        try:
            self.command(command)
        except NoAnswer as error:
            lost = error  # perhaps only the answer was lost, then the recording shows it
        found = self.wait_until(lambda: [key for key in self.started if key not in known], 0 if lost else ANSWER_S)
        if lost and not found:
            raise lost
        if not found:
            raise NoAnswer("The device sent neither BEGIN nor samples.")
        return found[-1]

    def run(self, key: tuple[int, int, int], seconds: float) -> bool:
        """Waits until the recording is that long by the clock of the device. False if it ended before."""
        ticks = self.started[key] + seconds * p.TICKS_PER_S
        deadline = time.monotonic() + seconds + LATE_S

        def reached():
            if key in self.ends:
                return "ended"
            return self.last_data and self.last_data[0] == key and self.last_data[1] >= ticks

        while time.monotonic() < deadline:
            result = self.wait_until(reached, deadline - time.monotonic())
            if result:
                return result != "ended"
        return True  # no data any more, but the time is over. The gap is in the files

    def stop(self, key: tuple[int, int, int], command: str = "STOP") -> dict:
        self.command(command)
        end = self.wait_until(lambda: self.ends.get(key), 10.0)
        if not end:
            raise NoAnswer("The recording has no END packet, so it is incomplete.")
        return end

    def expect_silence(self, seconds: float) -> None:
        """The radio goes off on purpose: no alarm and no reconnect during this time."""
        self.quiet_until = time.monotonic() + seconds

    def samples(self, key: tuple[int, int, int]) -> Samples:
        with self._changed:
            blocks = list(self._samples.get(key, ()))
        data = None
        if blocks:
            data = p.Data(*blocks[0][:4], *(np.concatenate([b[i] for b in blocks]) if blocks[0][i] is not None else None
                                           for i in range(4, 9)))
        return Samples(key, self.synthetic_seen, self.begins.get(key), self.ends.get(key), data)

    def forget_samples(self) -> None:
        with self._changed:
            self._samples.clear()

    def close(self) -> None:
        self._closing.set()
        self._thread.join(timeout=10)
        if self._transport:
            self._transport.close()
        if self.capture:
            self.capture.close()
