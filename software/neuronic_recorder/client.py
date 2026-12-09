"""Command handling and bench recording orchestration."""

from __future__ import annotations

from collections import deque
import json
from pathlib import Path
import time
from typing import Any

from .protocol import (
    TYPE_DATA,
    TYPE_HELLO,
    TYPE_MVDD,
    TYPE_REGDUMP,
    TYPE_STATS,
    TYPE_TEXT,
    Packet,
    PacketParser,
    decode_packet,
    parse_data_packet,
    parse_json_payload,
    parse_mvdd,
    parse_regdump_full,
    parse_stats,
)
from .session import DEFAULT_SESSIONS_DIR, SessionWriter, build_report, mvdd_as_dict, utc_now
from .transport import ReceivedChunk, Transport

DEFAULT_COMMAND_TIMEOUT_S = 3.0
# STOP waits for the device to drain its acquisition and transmit queues.
COMMAND_TIMEOUTS_S = {"STOP": 12.0, "SLEEP": 12.0}
# WAKE replies only after start-up rule (c'): two VCAP1 waits (firmware default 3000 ms
# each), the identity reads, the 1 s reference settle, the MVDD check and the register
# dumps (firmware/A0_7_FIRMWARE.md).
DEFAULT_VCAP1_WAIT_MS = 3000
DEFAULT_REF_SETTLE_MS = 1000
WAKE_MARGIN_S = 4.0
SUPPORTED_RATES = (250, 500, 1000)
FIRST_DATA_TIMEOUT_S = 3.0


def classify_text_reply(command_name: str, text: str) -> str:
    """Return "ok", "error" or "log" for a TEXT packet received while waiting for a reply.

    The firmware sends ESP-IDF log lines as TEXT packets too, so only `OK <CMD>`,
    `ERR <CMD>` or a bare `ERR` count as the reply to `command_name`.
    """
    if text == "ERR" or text == f"ERR {command_name}" or text.startswith(f"ERR {command_name} "):
        return "error"
    if text == f"OK {command_name}" or text.startswith(f"OK {command_name} "):
        return "ok"
    return "log"


class RecorderClient:
    def __init__(self, transport: Transport, out_root: Path = DEFAULT_SESSIONS_DIR) -> None:
        self.transport = transport
        self.out_root = Path(out_root)
        self.parser = PacketParser()
        self._packets: deque[tuple[Packet, ReceivedChunk]] = deque()
        self._unwritten = bytearray()
        self.session: SessionWriter | None = None
        self.hello: dict[str, Any] | None = None
        self.mode: str | None = None
        self.regdumps: list[dict[str, Any]] = []
        self.mvdd_reports: list[dict[str, Any]] = []
        self.command_log: list[dict[str, Any]] = []
        self.device_text_log: list[dict[str, Any]] = []
        # Session IDs seen in STATS/REGDUMP before START. The firmware creates a new
        # session ID at START, so DATA carrying one of these IDs is a leftover from
        # an earlier session and must not open the recording.
        self.pre_start_session_ids: set[int] = set()
        self.awaiting_data = False
        self.recording_enabled = False
        self.last_reply_packets: list[Packet] = []
        self.hello_before_wake: dict[str, Any] | None = None

    def timeout_for(self, command: str) -> float:
        name = command.split()[0].upper()
        if name == "WAKE":
            def advertised(key: str, default: int) -> int:
                value = (self.hello or {}).get(key)
                if isinstance(value, (int, float)) and not isinstance(value, bool):
                    return max(default, int(value))
                return default

            wait_ms = 2 * advertised("vcap1_wait_ms", DEFAULT_VCAP1_WAIT_MS)
            wait_ms += advertised("ref_settle_ms", DEFAULT_REF_SETTLE_MS)
            return wait_ms / 1000.0 + WAKE_MARGIN_S
        return COMMAND_TIMEOUTS_S.get(name, DEFAULT_COMMAND_TIMEOUT_S)

    def _receive_packet(self, timeout: float = 2.0) -> tuple[Packet, ReceivedChunk]:
        while not self._packets:
            chunk = self.transport.receive(timeout)
            if self.session is None:
                self._unwritten.extend(chunk.data)
            else:
                self.session.write_raw(chunk.data)
            self._packets.extend((packet, chunk) for packet in self.parser.feed(chunk.data))
        return self._packets.popleft()

    def _open_session(self, session_id: int) -> None:
        self.out_root.mkdir(parents=True, exist_ok=True)
        self.session = SessionWriter(
            self.out_root, session_id, self.hello, self.mode, self.regdumps, self.command_log, self.mvdd_reports
        )
        self.session.metadata["device_text_log"] = self.device_text_log
        self.session.metadata["hello_before_wake"] = self.hello_before_wake
        self.session.metadata["pre_start_session_ids"] = sorted(self.pre_start_session_ids)
        self.session.write_raw(bytes(self._unwritten))
        self._unwritten.clear()
        self.session.write_metadata()

    def _consume(self, packet: Packet, chunk: ReceivedChunk) -> None:
        if packet.packet_type == TYPE_HELLO:
            self.hello = parse_json_payload(packet.payload)
        elif packet.packet_type == TYPE_TEXT:
            self.device_text_log.append(
                {"received_at_utc": chunk.wall_time_utc, "text": packet.payload.decode("utf-8", errors="replace")}
            )
        elif packet.packet_type == TYPE_REGDUMP:
            dump = parse_regdump_full(packet.payload)
            if self.session is None:
                self.regdumps.append(
                    {
                        "captured_at_utc": chunk.wall_time_utc,
                        "session_id": dump.session_id,
                        "epoch": dump.epoch,
                        "slot": dump.slot,
                        "registers_hex": dump.registers.hex(),
                    }
                )
                if not self.awaiting_data:
                    self.pre_start_session_ids.add(dump.session_id)
        elif packet.packet_type == TYPE_MVDD:
            report = parse_mvdd(packet.payload)
            if self.session is None:
                self.mvdd_reports.append({"received_at_utc": chunk.wall_time_utc, **mvdd_as_dict(report)})
                if not self.awaiting_data:
                    self.pre_start_session_ids.add(report.session_id)
        elif packet.packet_type == TYPE_STATS:
            # Once START is sent, periodic STATS may carry the new ID before the first DATA.
            if self.session is None and not self.awaiting_data:
                self.pre_start_session_ids.add(parse_stats(packet.payload).session_id)
        elif packet.packet_type == TYPE_DATA and self.session is None:
            session_id = parse_data_packet(packet.payload, packet.version).session_id
            if self.recording_enabled and self.awaiting_data and session_id not in self.pre_start_session_ids:
                self._open_session(session_id)
        if self.session:
            self.session.write_packet(packet.packet_type, packet.payload, chunk.monotonic_ns, packet.version)

    def command(self, command: str, expected_type: int, timeout: float | None = None) -> Packet:
        """Send one command and return its reply: the OK line for TEXT, otherwise the latest
        reply packet of `expected_type` (all of them are in `last_reply_packets`)."""
        return self.command_all(command, expected_type, timeout)[-1]

    def command_all(self, command: str, expected_type: int, timeout: float | None = None) -> list[Packet]:
        if "\n" in command or "\r" in command:
            raise ValueError("commands must be one ASCII line")
        command = command.strip()
        name = command.split()[0]
        if timeout is None:
            timeout = self.timeout_for(command)
        entry: dict[str, Any] = {"command": command, "sent_at_utc": utc_now()}
        self.command_log.append(entry)
        self.transport.send(command.encode("ascii") + b"\n")
        deadline = time.monotonic() + timeout
        # The firmware sends the data packets of a reply (HELLO, one REGDUMP per module,
        # STATS) before `OK <CMD>`, so the reply is complete only once both have arrived.
        # A periodic STATS can arrive in the same window, so every packet of the expected
        # type is kept and the latest one is the reply.
        expected: list[Packet] = []
        self.last_reply_packets = expected
        while time.monotonic() < deadline:
            try:
                packet, chunk = self._receive_packet(max(0.01, deadline - time.monotonic()))
            except TimeoutError:
                break
            self._consume(packet, chunk)
            if packet.packet_type == TYPE_TEXT:
                reply = packet.payload.decode("utf-8", errors="replace")
                kind = classify_text_reply(name, reply)
                if kind == "log":
                    continue
                entry["reply"] = reply
                entry["received_at_utc"] = chunk.wall_time_utc
                if kind == "error":
                    self._save_command_log()
                    raise RuntimeError(f"device rejected {command}: {reply}")
                if expected_type == TYPE_TEXT:
                    self._save_command_log()
                    return [packet]
                entry["packets"] = len(expected)
                self._save_command_log()
                if not expected:
                    # The payload was sent before the OK line, so it was lost (for example
                    # to a CRC error). Waiting longer cannot bring it back.
                    raise RuntimeError(f"{reply!r} arrived without its type 0x{expected_type:02x} packet")
                return expected
            if packet.packet_type == expected_type and expected_type != TYPE_TEXT:
                expected.append(packet)
        if expected:
            # Reply packets without their OK line: return them, but record the missing OK.
            entry["reply"] = f"type 0x{expected_type:02x} without OK {name}"
            self._save_command_log()
            return expected
        raise TimeoutError(f"timed out after {timeout:.1f} s waiting for the reply to {command}")

    def _save_command_log(self) -> None:
        if self.session:
            self.session.metadata["command_log"] = self.command_log
            self.session.write_metadata()

    def _wait_for_first_data(self) -> None:
        deadline = time.monotonic() + FIRST_DATA_TIMEOUT_S
        while self.session is None and time.monotonic() < deadline:
            try:
                packet, chunk = self._receive_packet(min(0.2, max(0.01, deadline - time.monotonic())))
            except TimeoutError:
                continue
            self._consume(packet, chunk)
        if self.session is None:
            raise RuntimeError(f"no DATA with a new session ID arrived within {FIRST_DATA_TIMEOUT_S:.0f} s of START")

    def run_recording(self, mode: str, duration: float, rate: int | None = None) -> Path:
        if duration <= 0:
            raise ValueError("duration must be greater than zero")
        mode = mode.upper()
        if mode not in {"TEST", "SHORT", "NORMAL", "MVDD"}:
            raise ValueError(f"unsupported mode {mode!r}")
        if rate is not None and rate not in SUPPORTED_RATES:
            raise ValueError(f"unsupported rate {rate!r}; use one of {SUPPORTED_RATES}")

        self.recording_enabled = True
        self.command("HELLO", TYPE_HELLO)  # advertised waits set the WAKE timeout
        self.hello_before_wake = self.hello
        # SLEEP first: the firmware refuses WAKE while already awake, and a fresh
        # power-down/reset gives every recording the same starting state.
        self.command("SLEEP", TYPE_TEXT)
        self.command("WAKE", TYPE_TEXT)
        if rate is not None:
            # The firmware refuses a rate whose stack read does not fit the budget.
            self.command(f"RATE {rate}", TYPE_TEXT)
        self.command(f"MODE {mode}", TYPE_TEXT)
        self.mode = mode
        # HELLO again after WAKE and RATE: session.json stores the woken variant, slots,
        # IDs and the rate actually used, not the pre-WAKE state.
        self.command("HELLO", TYPE_HELLO)
        self.command("REGDUMP", TYPE_REGDUMP)
        self.command("STATS", TYPE_STATS)
        self.awaiting_data = True
        self.command("START", TYPE_TEXT)
        try:
            self._wait_for_first_data()
            assert self.session is not None
            self.session.metadata["mode"] = mode
            self.session.metadata["started_at_utc"] = utc_now()
            self.session.write_metadata()

            deadline = time.monotonic() + duration
            while time.monotonic() < deadline:
                try:
                    packet, chunk = self._receive_packet(min(0.2, max(0.01, deadline - time.monotonic())))
                except TimeoutError:
                    continue
                self._consume(packet, chunk)
        except BaseException:
            try:
                self.command("STOP", TYPE_TEXT)
            except (OSError, RuntimeError, TimeoutError, ValueError):
                pass
            raise

        self.command("STOP", TYPE_TEXT)
        self.command("STATS", TYPE_STATS)
        self.session.metadata["stopped_at_utc"] = utc_now()
        try:
            # Leave the board in its boot state: IF_EN low and every J11 output low.
            self.command("SLEEP", TYPE_TEXT)
        except (OSError, RuntimeError, TimeoutError) as exc:
            self.session.metadata["final_sleep_error"] = str(exc)
        self.session.close()
        build_report(self.session.path)
        return self.session.path

    def close(self) -> None:
        if self.session and not self.session.stream.closed:
            self.session.close()
        self.transport.close()


def control_command(transport: Transport, command: str) -> list[Packet]:
    """Run one control command; REGDUMP returns one packet per module."""
    client = RecorderClient(transport)
    name = command.split()[0]
    expected = {
        "HELLO": TYPE_HELLO,
        "REGDUMP": TYPE_REGDUMP,
        "STATS": TYPE_STATS,
    }.get(name, TYPE_TEXT)
    try:
        packets = client.command_all(command, expected)
        return packets if name == "REGDUMP" else packets[-1:]
    finally:
        client.close()


def packet_as_text(packet: Packet) -> str:
    if packet.packet_type == TYPE_HELLO:
        return json.dumps(parse_json_payload(packet.payload), indent=2, sort_keys=True)
    if packet.packet_type == TYPE_REGDUMP:
        dump = decode_packet(packet)
        return json.dumps(
            {"session_id": dump.session_id, "epoch": dump.epoch, "slot": dump.slot, "registers_hex": dump.registers.hex()},
            indent=2,
        )
    if packet.packet_type == TYPE_STATS:
        return json.dumps(parse_stats(packet.payload).__dict__, indent=2, sort_keys=True)
    if packet.packet_type == TYPE_MVDD:
        return json.dumps(mvdd_as_dict(parse_mvdd(packet.payload)), indent=2, sort_keys=True)
    if packet.packet_type == TYPE_TEXT:
        return packet.payload.decode("utf-8")
    return f"packet type 0x{packet.packet_type:02x}, {len(packet.payload)} payload bytes"
