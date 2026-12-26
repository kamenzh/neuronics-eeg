"""A simulated A0.8 device that speaks protocol 4 over TCP. Written from PROTOCOL.md, for tests and practice.

Everything it sends is marked SYNTHETIC. The tests can switch that off with `pretend_real`, because the
rules for real data must be tested too. The command line cannot.
"""

from __future__ import annotations

from collections import deque
import json
import random
import re
import select
import socket
import threading
import time

import numpy as np

from . import proto4 as p

TICK_S = 0.04  # simulated time of one round of the main loop
MS = 80_000
FIRST_DRDY = 1_280_352
PERIOD = 320_000
FAULTS = {
    "drop": "one packet in 7 is lost on the way",
    "crc": "one packet in 7 arrives damaged",
    "cut": "every 60th packet is cut in the middle and the connection closes",
    "gap": "every 5th block of samples is lost before sending, as with a full queue",
    "restart": "RUN_OK falls after 2 s, the device starts again by itself",
    "stop": "RUN_OK falls 8 s after every start of a recording, to practise bench steps where a recording must stop",
    "invalid": "like restart, but nobody saw the start of the fault: ALL_INVALID",
    "flood": "a lot of LOG packets and rubbish between the packets",
    "silence": "the device says nothing more after 40 packets",
    "mix": "every 6th DATA packet has a wrong SYNTHETIC flag",
}
GAIN_BITS = {1: 0x00, 2: 0x10, 4: 0x20, 6: 0x30, 8: 0x40, 12: 0x50, 24: 0x60}


class Simulator:
    def __init__(self, port: int = 0, boards: int = 2, speed: float = 1.0, faults=(), usb: bool = False,
                 pretend_real: bool = False, signal=None, queue_seconds: float = 6.0, host: str = "127.0.0.1") -> None:
        """`speed` 100 = simulated time runs 100 times faster, 0 = as fast as possible.
        `signal(index, channels)` gives the codes of real-looking samples. `usb` allows the USB-only commands."""
        if set(faults) - set(FAULTS):
            raise ValueError(f"unknown fault, choose from {', '.join(FAULTS)}")
        self.boards = 1 if boards == 1 else 3
        self.speed, self.faults, self.usb, self.real = speed, set(faults), usb, pretend_real
        self.signal = signal or (lambda index, channels: np.zeros((len(index), channels), int))
        self.queue_seconds = queue_seconds
        self.stop_after_s = 8.0
        self.start_fault = 0  # the next starts end with this fault
        self.hello_extra: dict = {}
        self.spi_wrong_bits = 0
        self.sent = bytearray()  # everything that left the device
        self.password = "sim-only-password"
        self.wifi_joined = ""
        self.wifi_problem = ""  # why joining failed, for example "wrong password"
        self.wifi_extra: dict = {}
        self._refused: socket.socket | None = None
        self._server = socket.create_server((host, port))
        self.port = self._server.getsockname()[1]
        self._client: socket.socket | None = None
        self._input = b""
        self._requests: deque = deque()
        self._closing = threading.Event()
        self._chance = random.Random(4)  # the same losses in every run
        self._boot(0x51000001)
        self._thread = threading.Thread(target=self._main, name="neuronic-simulator", daemon=True)

    def __enter__(self) -> "Simulator":
        self._thread.start()
        return self

    def __exit__(self, *_) -> None:
        self._closing.set()
        self._thread.join(timeout=5)
        self._server.close()

    # ---- for tests, from another thread ----

    def fault(self, code: int = 1, detail: int = 0, stuck: bool = False) -> None:
        """A fault now. `stuck`: the cause stays, so the new starts fail too, until `repair`."""
        self._requests.append(lambda: self._break(code, detail, stuck))

    def repair(self) -> None:
        self._requests.append(lambda: setattr(self, "start_fault", 0))

    def power_cycle(self) -> None:
        """The controller loses its supply and starts again."""
        def cycle():
            self._disconnect()
            self._boot(self.boot_id + 1)
        self._requests.append(cycle)

    # ---- the device ----

    def _boot(self, boot_id: int) -> None:
        self.boot_id, self.session, self.epoch, self.seq = boot_id, 0, 0, 0
        self.now = 0  # ticks
        self.state, self.step, self.found = p.OFF, 0, 0
        self.mode, self.gain, self.bias, self.bias_code = 0, 12, p.BIAS_OFF, None
        self.wanted, self.restarts, self.restart_cause, self.last_fault = None, 0, 0, 0
        self.count = dict.fromkeys(("samples_read", "samples_good", "samples_discarded", "samples_lost",
                                    "run_ok_falls", "faults", "recordings", "commands_refused"), 0)
        self._agenda: list[tuple[int, object]] = []  # (ticks, function)
        self._queue: list[int] = []
        self._pending: deque = deque()  # packets that wait for a connection
        self._report = b""  # the last finished Wi-Fi pattern, every new connection gets it again
        self._radio_off = False
        self._pattern: tuple[str, int] | None = None  # the running Wi-Fi pattern: its name and its start
        self._next_stats = 0
        self._packets = self._blocks = 0
        self._recording = False

    @property
    def synthetic(self) -> bool:
        return self.state == p.SIM or not self.real

    @property
    def _alone(self) -> bool:
        """Nobody can hear the device, so packets and samples wait. The oldest are kept."""
        return self._radio_off or self._client is None

    def _at(self, ms: float, action) -> None:
        self._agenda.append((self.now + int(ms * MS), action))

    def _clear_agenda(self) -> None:
        """Forgets everything that was planned, except that the radio comes back."""
        self._agenda = [entry for entry in self._agenda if getattr(entry[1], "radio", False)]

    def _main(self) -> None:
        owed = 0.0  # short sleeps are not exact, so they are collected
        while not self._closing.is_set():
            while self._requests:
                self._requests.popleft()()
            self._connection()
            end = self.now + int(TICK_S * p.TICKS_PER_S)
            while due := [entry for entry in self._agenda if entry[0] <= end]:
                entry = min(due, key=lambda e: e[0])
                self._agenda.remove(entry)
                self.now = max(self.now, entry[0])
                entry[1]()
            self.now = end
            if self._recording:
                self._sample()
            if self._pattern and self._pattern[0] in ("continuous", "burst"):  # the module sends far more of these
                self._send(p.APP, b'{"filler":"xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"}')
            if self.now >= self._next_stats:
                self._next_stats = self.now + p.TICKS_PER_S
                self._stats()
            if "flood" in self.faults:
                for _ in range(20):
                    self._send(p.LOG, b"flood " * 160)
                    self._write(b"\xA5\x5A\x04\x01 rubbish \xA5\x5A" * 10)
            if self.speed:
                owed += TICK_S / self.speed
                if owed > 0.002:
                    time.sleep(owed)
                    owed = 0.0
            elif not self._recording:
                time.sleep(0.0005)
        self._disconnect()

    def _connection(self) -> None:
        if self._radio_off:  # the network of the module does not exist now
            if self._server.fileno() >= 0 and select.select([self._server], [], [], 0)[0]:
                self._server.accept()[0].close()
            return
        if self._client is None:
            if self._server.fileno() < 0:
                return
            if not select.select([self._server], [], [], 0)[0]:
                return
            self._client = self._server.accept()[0]
            self._client.settimeout(5)
            self._input = b""
            self._hello()
            while self._pending and self._client:
                self._transmit(*self._pending.popleft())
            if self._report:
                self._send(p.APP, self._report)
        try:
            while self._client and select.select([self._client], [], [], 0)[0]:
                data = self._client.recv(4096)
                if not data:
                    self._disconnect()
                    return
                self._input += data
        except OSError:
            self._disconnect()
            return
        if self._server.fileno() >= 0 and select.select([self._server], [], [], 0)[0]:  # a second computer
            other = self._server.accept()[0]
            other.sendall(p.encode(p.REPLY, 0, (self.boot_id, 0, 0), b"ERR ? BUSY"))
            other.shutdown(socket.SHUT_WR)  # closing at once would throw the answer away
            self._refused = other
        *lines, self._input = self._input.split(b"\n")
        for line in lines:
            if line.strip():
                self._command(line.strip().decode("utf-8", "replace"))

    def _disconnect(self) -> None:
        if self._client:
            self._client.close()
            self._client = None
            if self._pattern and self._pattern[0] != "off":  # no client, no traffic
                self._end_pattern()

    def _write(self, data: bytes) -> None:
        if self._client:
            try:
                self._client.sendall(data)
                self.sent += data
            except OSError:
                self._disconnect()

    def _send(self, kind: int, body: bytes) -> None:
        flags = p.SYNTHETIC if self.synthetic else 0
        if "mix" in self.faults and kind == p.DATA and self._blocks % 6 == 0:
            flags ^= p.SYNTHETIC
        packet = kind, (self.boot_id, self.session, self.epoch), body, flags
        if not self._alone:
            self._transmit(*packet)
        elif kind not in (p.STATS, p.LOG) and len(self._pending) < 500:
            self._pending.append(packet)

    def _transmit(self, kind: int, key: tuple[int, int, int], body: bytes, flags: int) -> None:
        packet = p.encode(kind, self.seq, key, body, flags)
        self.seq = (self.seq + 1) & p.NONE32
        self._packets += 1
        n = self._packets
        if "silence" in self.faults and n > 40 or "drop" in self.faults and self._chance.random() < 1 / 7:
            return
        if "crc" in self.faults and self._chance.random() < 1 / 7:
            packet = packet[:-1] + bytes([packet[-1] ^ 0x55])
        if "cut" in self.faults and n % 60 == 0:
            self._write(packet[: len(packet) // 2])
            self._disconnect()
            return
        self._write(packet)

    def _fields(self, kind: int, /, **fields) -> None:
        self._send(kind, p.encode_fields(kind, **fields))

    def _hello(self) -> None:
        self._send(p.HELLO, json.dumps({
            "protocol": 4, "firmware": "pretended" if self.real else "neuronic-simulator", "git": "0" * 7,
            "dirty": False, "build": "release", "reset_reason": "power", "boot_id": self.boot_id,
            "state": p.STATES[self.state], "boards": self.found, "sps": 250, "spi_hz": 1000000, "ticks_per_us": 80,
            "synthetic": self.synthetic, "hardware_tested": False, "notice": p.BENCH_ONLY,
            "queue_seconds": self.queue_seconds, **self.hello_extra}).encode())

    def _stats(self) -> None:
        self._fields(p.STATS, ticks=self.now, state=self.state, step=self.step, boards=self.found,
                     restarts=self.restarts, last_fault=self.last_fault, queue_size=int(self.queue_seconds * 250),
                     queue_waiting=len(self._queue), **self.count)

    def _set_state(self, state: int, step: int = 0, fault: int = 0, detail: int = 0, follows: bool = False,
                   normal_ms: int = 0) -> None:
        self.state, self.step = state, step
        self._fields(p.STATE, ticks=self.now, state=state, step=step, fault=fault, restarts=self.restarts,
                     restart_follows=follows, boards=self.found, detail=detail, normal_ms=normal_ms)

    def _registers(self, slot: int) -> bytes:
        mux = {"SHORT": 1, "TEST": 5, "SUPPLY": 3, "TEMP": 4}.get(p.MODES[self.mode], 0)
        registers = bytearray(24)
        registers[:4] = 0x3D, 0x96, 0xC0, 0xE8
        registers[5:11] = [GAIN_BITS[self.gain] | mux] * 6
        registers[0x14] = 0x7F if slot == 1 else 0xBF
        if slot == 1 and self.bias != p.BIAS_OFF:
            registers[3] = 0xEC
            registers[0x0D] = registers[0x0E] = (1 << self.bias) - 1
        return bytes(registers)

    def _config(self) -> None:
        for slot in (1, 2)[: 1 if self.found == 1 else 2]:
            self._fields(p.CONFIG, slot=slot, count=24, registers=self._registers(slot))

    def _supply(self, reason: int) -> None:
        code = {5: round(2.5 / 4.5 * 2**23), 3: round(3.3 / 4 / 4.5 * 2**23)}
        fields = {f"{board}_{c}": code[3 if c in (3, 4) else 5] for board in ("base", "expansion") for c in range(1, 7)}
        self._fields(p.SUPPLY, reason=reason, boards=self.found, averaged=16, base_5v_mv=5000, base_3v3_mv=3300,
                     expansion_5v_mv=5000, expansion_3v3_mv=3300, **fields)

    # ---- start sequence ----

    def _start_sequence(self, record: bool) -> None:
        self.bias = p.BIAS_OFF
        steps = [(1, 250), (2, 20), (3, 35), (4, 10000), (5, 1), (6, 5), (7, 1000), (8, 120), (9, 25)]

        def step(k: int) -> None:
            if k == len(steps):
                self.last_fault = 0
                self._set_state(p.READY)
                if record:
                    self._begin(self.restart_cause)
                else:
                    self._config()  # after READY, as the real core does it
                return
            number, duration = steps[k]
            self._set_state(p.STARTING, number, normal_ms=0 if number in (5, 6, 9) else duration)
            if number == 2 and self.start_fault:
                self._at(1000, lambda: self._break(self.start_fault, 0, True, record))
                return
            if number == 6:
                self.found = self.boards
                if self.wanted and self.wanted != (1 if self.boards == 1 else 2):
                    self._break(14, self.boards)
                    return
            if number == 8:
                self._supply(0)
            self._at(duration, lambda: step(k + 1))

        step(0)

    def _break(self, code: int, detail: int = 0, stuck: bool = False, record: bool = False) -> None:
        """A fault: everything safe, the recording ends, perhaps a new start."""
        record = record or self._recording
        self._clear_agenda()
        self.start_fault = 3 if stuck else 0
        self.last_fault = code
        self.bias = p.BIAS_OFF
        self.count["faults"] += 1
        self.count["run_ok_falls"] += code == 1
        if self._recording:
            self._end(code, detail)
        again = code in (1, 2, 3, 5, *range(30, 52)) and self.restarts < 3
        self._set_state(p.REST if again else p.LOCKED, fault=code, detail=detail, follows=again)
        if again:
            def restart():
                self.restarts += 1
                if record:
                    self.epoch += 1
                self.restart_cause = code
                self._start_sequence(record)
            self._at(260, restart)

    # ---- recording ----

    def _begin(self, cause: int = 0) -> None:
        self._t0 = self.now
        self._mine = dict.fromkeys(("read", "good", "lost"), 0)
        self._last_good = p.NONE32
        self._recording = True
        self._queue.clear()
        self.count["recordings"] += 1
        self._fields(p.BEGIN, ticks=self.now, boards=self.found, mode=self.mode, gain=self.gain, bias=self.bias,
                     sps=250, hold_us=20000, fault_before=cause)
        if self.state == p.READY:
            self._config()
            self._set_state(p.RUNNING)

    def _edge(self, index: int) -> int:
        return self._t0 + FIRST_DRDY + index * PERIOD

    def _sample(self) -> None:
        good = max(0, (self.now - 20 * MS - self._t0 - FIRST_DRDY) // PERIOD + 1)  # held back for 20 ms
        new = list(range(self._mine["good"], good))
        if new:
            self._mine["good"], self._last_good = good, new[-1]
            self._blocks += 1
            room = max(0, int(self.queue_seconds * 250) - len(self._queue))  # full: the newest are lost
            keep = [] if "gap" in self.faults and self._blocks % 5 == 0 else new[:room]
            self._mine["lost"] += len(new) - len(keep)
            self._queue += keep
        if not self._alone:
            self._send_samples()
        if {"restart", "invalid"} & self.faults and self.epoch == 0 and self._mine["good"] > 500:
            self._break(2 if "invalid" in self.faults else 1)
        if "stop" in self.faults and self.epoch == 0 and self._mine["good"] > int(self.stop_after_s * 250):
            self._break(1)

    def _send_samples(self) -> None:
        chips = 1 if self.found == 1 else 2
        largest = 30 if chips == 1 else 16
        while self._queue:
            index, self._queue = self._queue[:largest], self._queue[largest:]
            numbers = np.array(index, dtype=np.uint64)
            t1 = numbers * PERIOD + self._t0 + FIRST_DRDY
            if self.synthetic:
                codes, status = p.synthetic_codes(numbers, 6 * chips), [p.SYN] * chips
            else:
                codes, status = self.signal(numbers.astype(int), 6 * chips), [0xC00007, 0xC0000B][:chips]
            self._send(p.DATA, p.encode_data(self.found, self.mode, self.gain, self.bias, numbers, t1, t1 + 4,
                                             np.tile(status, (len(index), 1)), codes))

    def _read(self, at: int) -> int:
        """Samples that the ADC has finished at this time."""
        return max(0, (at - self._t0 - FIRST_DRDY) // PERIOD + 1)

    def _end(self, cause: int, detail: int = 0, at: int | None = None) -> None:
        self._recording = False
        self._send_samples()
        at = self.now if at is None else at
        read = self._read(at)
        good, lost = self._mine["good"], self._mine["lost"]
        self.count["samples_read"] += read
        self.count["samples_good"] += good
        self.count["samples_discarded"] += read - good
        self.count["samples_lost"] += lost
        self._fields(p.END, cause=cause, flags=int(cause == 2), start_ticks=self._t0, end_ticks=at,
                     samples_read=read, samples_good=good, samples_discarded=read - good, samples_lost=lost,
                     last_good=self._last_good, detail=detail)

    def _stop(self, then: int) -> None:
        """Ends a recording by command: START low, then END and the next state. As in the real core the answer to
        the command comes first, and the last samples have to become 20 ms old. Only the synthetic source ends at once."""
        if not self._recording:
            return
        self._then = then
        if self.state == p.STOPPING:
            return
        at = self.now

        def finish() -> None:
            read = self._read(at)
            new = list(range(self._mine["good"], read))
            room = max(0, int(self.queue_seconds * 250) - len(self._queue))
            self._queue += new[:room]
            self._mine["lost"] += len(new) - len(new[:room])
            self._mine["good"] = max(read, self._mine["good"])
            self._last_good = read - 1 if read else p.NONE32
            self._end(0, at=at)
            if self._then == p.OFF:
                self.bias = p.BIAS_OFF
            self._set_state(self._then)

        if self.state == p.SIM:
            finish()
            return
        self._set_state(p.STOPPING)
        self._at(20, finish)

    # ---- commands ----

    def _command(self, line: str) -> None:
        words = line.split()
        name = words[0]
        if name not in ("HELLO", "STATS") and words[:2] != ["BIAS", "ON"]:
            self.bias_code = None
        try:
            answer = self._do(words, line)
        except (KeyError, IndexError):
            answer = "ERR ? UNKNOWN"
        except ValueError:
            answer = f"ERR {name} RANGE"
        if answer.startswith("ERR"):
            self.count["commands_refused"] += 1
        self._send(p.REPLY, answer.encode())

    def _do(self, words: list[str], line: str) -> str:
        name = words[0]
        state = f"ERR {name} STATE"
        if name == "HELLO":
            self._hello()
        elif name == "STATS":
            self._stats()
        elif name == "WAKE":
            if self.state not in (p.OFF, p.LOCKED):
                return state
            self.wanted = int(words[1]) if len(words) > 1 else None
            if self.wanted not in (None, 1, 2):
                return "ERR WAKE RANGE"
            self.restarts, self.restart_cause = 0, 0
            self._start_sequence(record=False)
        elif name == "SLEEP":
            if self._recording:
                self._stop(p.OFF)
            else:
                self._clear_agenda()
                self.bias = p.BIAS_OFF
                self._set_state(p.OFF)
        elif name == "MODE":
            if self.state not in (p.OFF, p.READY, p.LOCKED):
                return state
            mode, gain = p.MODES.index(words[1]), int(words[2]) if len(words) > 2 else None
            if gain is None:
                gain = 1 if mode >= 3 else 12
            if gain not in p.GAINS or mode >= 3 and gain != 1:
                return "ERR MODE RANGE"
            self.mode, self.gain = mode, gain
            if self.state == p.READY:
                self._config()
        elif name == "START":
            if self.state != p.READY:
                return state
            self.session, self.epoch, self.restarts = self.session + 1, 0, 0
            self._begin()
        elif name == "STOP":
            self._stop(p.OFF if self.state == p.SIM else p.READY)
            if self.state == p.TESTING:
                self._clear_agenda()
                self._set_state(p.READY)
        elif name == "SIM":
            if words[1] == "STOP":
                self._stop(p.OFF)
                return "OK SIM STOP"
            if self.state != p.OFF:
                return state
            boards = int(words[2]) if len(words) > 2 else 2
            if boards not in (1, 2):
                return "ERR SIM RANGE"
            self.found = 1 if boards == 1 else 3
            self.session, self.epoch = self.session + 1, 0
            self._set_state(p.SIM)
            self._begin()
            return "OK SIM START"
        elif name in ("REGDUMP", "SUPPLY", "SPITEST", "BIAS"):
            if self.state != p.READY:
                return state
            if name in ("SUPPLY", "SPITEST") and self.bias != p.BIAS_OFF:
                return f"ERR {name} BIAS"
            if name == "REGDUMP":
                self._config()
            elif name == "SUPPLY":
                self._supply(1)
            elif name == "SPITEST":
                self._spitest(words[1:])
            else:
                return self._bias(words)
        elif name == "SELFTEST":
            if self.state != p.OFF:
                return state
            self._send(p.APP, b'{"selftest":"ok"}')
        elif name == "REBOOT":
            if self.state not in (p.OFF, p.LOCKED):
                return state
            self.power_cycle()
        elif name == "WIFI":
            return self._wifi(words, line)
        else:
            return "ERR ? UNKNOWN"
        return f"OK {name}"

    def _bias(self, words: list[str]) -> str:
        if words[1] == "OFF":
            self.bias = p.BIAS_OFF
            self._config()
            return "OK BIAS OFF"
        pairs = int(words[2])
        if pairs not in p.BIAS_VALUES[:-1]:
            return "ERR BIAS RANGE"
        if words[1] == "ARM":
            self.bias_code = pairs, 4711, self.now + 30 * p.TICKS_PER_S
            return f"OK BIAS ARM {pairs} CODE 4711"
        armed, self.bias_code = self.bias_code, None
        if words[1] != "ON" or not armed or armed[:2] != (pairs, int(words[3])) or self.now > armed[2]:
            return "ERR BIAS CODE"
        self.bias = pairs
        self._config()
        return f"OK BIAS ON {pairs}"

    def _spitest(self, words: list[str]) -> None:
        both = self.found == 3
        common = {"boards": self.found, "progress": 1}
        if words == ["ID"]:
            self._fields(p.SPITEST, kind=2, rounds=100, rounds_wanted=100, ids_falling_base=100, ids_normal_base=100,
                         ids_falling_expansion=100 * both, ids_normal_expansion=100 * both, **common)
            return
        wanted = int(words[0]) if words else 100000
        if not 1 <= wanted <= 1000000:
            raise ValueError
        self._set_state(p.TESTING)

        def finish():
            wrong = self.spi_wrong_bits
            self._fields(p.SPITEST, kind=1, rounds=wanted, rounds_wanted=wanted, bits_base=192 * wanted,
                         bits_expansion=192 * wanted * both, wrong_base=wrong, bad_rounds_base=int(wrong > 0),
                         error_slot=int(wrong > 0), error_register=5, error_expected=0x35, error_read=0x34, **common)
            self._set_state(p.READY)

        self._at(100, lambda: self._fields(p.SPITEST, kind=1, boards=self.found, rounds=wanted // 2, rounds_wanted=wanted))
        self._at(wanted * 0.25, finish)

    def _wifi(self, words: list[str], line: str) -> str:
        what = words[1]
        if what == "MODE":
            mode, seconds = words[2], int(words[3])
            if mode not in ("OFF", "IDLE", "CONTINUOUS", "BURST") or not 10 <= seconds <= 3600:
                return "ERR WIFI RANGE"
            self._at(20, lambda: self._radio(mode.lower(), seconds))
            return f"OK WIFI MODE {mode}"
        if what == "STATUS":
            own = not self.wifi_joined or bool(self.wifi_problem)
            state = {"mode": "normal", "network": "own" if own else "other", "state": "own" if own else "joined",
                     "own_name": "Neuronic-SIM", "address": "192.168.4.1" if own else "10.0.0.5", "port": p.TCP_PORT,
                     "works": True, "back_to_own": bool(self.wifi_problem), "problem": self.wifi_problem or "none"}
            if self.usb and self.wifi_joined:
                state["name"] = self.wifi_joined
            self._send(p.APP, json.dumps({"wifi": {**state, **self.wifi_extra}, "health": {"flash_writes_refused": 0}}).encode())
            return "OK WIFI STATUS"
        if not self.usb:
            return "ERR WIFI LINK"
        if what == "SHOW":
            return f'OK WIFI SHOW "Neuronic-SIM" "{self.password}"'
        if self.state != p.OFF:
            return "ERR WIFI STATE"
        if what == "AP":
            self.wifi_joined = self.wifi_problem = ""
            return "OK WIFI AP"
        found = re.fullmatch(r'WIFI JOIN "((?:[^"\\]|\\.)+)" "((?:[^"\\]|\\.)+)"', line)
        if what != "JOIN" or not found:
            return "ERR WIFI RANGE"
        self.wifi_joined, self.password = (re.sub(r"\\(.)", r"\1", text) for text in found.groups())
        return "OK WIFI JOIN"

    def _radio(self, mode: str, seconds: int) -> None:
        """BENCH G3: a traffic pattern for some time. "off" really holds everything back."""
        if self._pattern:
            self._end_pattern()
        if mode == "off":
            self._disconnect()
            self._radio_off = True
        else:
            self._send(p.APP, json.dumps({"wifi": {"mode": mode, "from_ticks": self.now}}).encode())
        mine = self._pattern = mode, self.now

        def end():
            if self._pattern is mine:  # it may have ended before
                self._end_pattern()

        end.radio = True  # type: ignore[attr-defined]
        self._at(seconds * 1000, end)

    def _end_pattern(self) -> None:
        (mode, start), self._pattern = self._pattern, None
        self._radio_off = False
        self._report = json.dumps({"wifi": {"mode": mode, "from_ticks": start, "to_ticks": self.now}}).encode()
        if not self._alone:
            self._send(p.APP, self._report)


def serve(simulator: Simulator) -> None:
    """Runs until Ctrl+C."""
    with simulator:
        while simulator._thread.is_alive():
            time.sleep(0.5)
    raise RuntimeError("the simulator has stopped")
