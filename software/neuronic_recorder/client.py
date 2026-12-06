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
    TYPE_REGDUMP,
    TYPE_STATS,
    TYPE_TEXT,
    Packet,
    PacketParser,
    parse_json_payload,
    parse_regdump,
    parse_stats,
)
from .session import SessionWriter, build_report, utc_now
from .transport import ReceivedChunk, Transport


def _session_from_packet(packet: Packet) -> int | None:
    if packet.packet_type == TYPE_DATA:
        from .protocol import parse_data

        return parse_data(packet.payload)[0]
    if packet.packet_type == TYPE_STATS:
        return parse_stats(packet.payload).session_id
    if packet.packet_type == TYPE_REGDUMP:
        return parse_regdump(packet.payload)[0]
    return None


class RecorderClient:
    def __init__(self, transport: Transport, out_root: Path = Path("data/sessions")) -> None:
        self.transport = transport
        self.out_root = Path(out_root)
        self.parser = PacketParser()
        self._packets: deque[tuple[Packet, ReceivedChunk]] = deque()
        self._unwritten = bytearray()
        self.session: SessionWriter | None = None
        self.hello: dict[str, Any] | None = None
        self.mode: str | None = None
        self.regdumps: list[dict[str, Any]] = []
        self.command_log: list[dict[str, Any]] = []
        self.recording_enabled = False

    def _receive_packet(self, timeout: float = 2.0) -> tuple[Packet, ReceivedChunk]:
        while not self._packets:
            chunk = self.transport.receive(timeout)
            if self.session is None:
                self._unwritten.extend(chunk.data)
            else:
                self.session.write_raw(chunk.data)
            self._packets.extend((packet, chunk) for packet in self.parser.feed(chunk.data))
        return self._packets.popleft()

    def _ensure_session(self, session_id: int) -> None:
        if self.session is not None:
            if self.session.session_id != session_id:
                raise ValueError(f"device session changed from {self.session.session_id:#x} to {session_id:#x}")
            return
        self.out_root.mkdir(parents=True, exist_ok=True)
        self.session = SessionWriter(
            self.out_root, session_id, self.hello, self.mode, self.regdumps, self.command_log
        )
        self.session.write_raw(bytes(self._unwritten))
        self._unwritten.clear()

    def _consume(self, packet: Packet, chunk: ReceivedChunk) -> None:
        if packet.packet_type == TYPE_HELLO:
            self.hello = parse_json_payload(packet.payload)
        if packet.packet_type == TYPE_REGDUMP:
            _, registers = parse_regdump(packet.payload)
            dump = {"captured_at_utc": chunk.wall_time_utc, "registers_hex": registers.hex()}
            self.regdumps.append(dump)
        session_id = _session_from_packet(packet)
        if session_id is not None and self.recording_enabled:
            self._ensure_session(session_id)
        if self.session:
            self.session.write_packet(packet.packet_type, packet.payload, chunk.monotonic_ns)

    def command(self, command: str, expected_type: int, timeout: float = 3.0) -> Packet:
        if "\n" in command or "\r" in command:
            raise ValueError("commands must be one ASCII line")
        command = command.strip()
        started = utc_now()
        entry: dict[str, Any] = {"command": command, "sent_at_utc": started}
        self.command_log.append(entry)
        self.transport.send(command.encode("ascii") + b"\n")
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            packet, chunk = self._receive_packet(max(0.01, deadline - time.monotonic()))
            self._consume(packet, chunk)
            if packet.packet_type == expected_type:
                if expected_type == TYPE_TEXT:
                    reply = packet.payload.decode("utf-8")
                    entry["reply"] = reply
                    entry["received_at_utc"] = chunk.wall_time_utc
                    if reply.startswith("ERR "):
                        raise RuntimeError(f"device rejected {command}: {reply}")
                    if not reply.startswith(f"OK {command.split()[0]}"):
                        raise RuntimeError(f"unexpected reply to {command}: {reply}")
                elif expected_type == TYPE_HELLO:
                    entry["reply"] = "HELLO"
                    entry["received_at_utc"] = chunk.wall_time_utc
                elif expected_type == TYPE_REGDUMP:
                    entry["reply"] = "REGDUMP"
                    entry["received_at_utc"] = chunk.wall_time_utc
                elif expected_type == TYPE_STATS:
                    entry["reply"] = "STATS"
                    entry["received_at_utc"] = chunk.wall_time_utc
                if self.session:
                    self.session.metadata["command_log"] = self.command_log
                    self.session.write_metadata()
                return packet
        raise TimeoutError(f"timed out waiting for response to {command}")

    def run_recording(self, mode: str, duration: float) -> Path:
        if duration <= 0:
            raise ValueError("duration must be greater than zero")
        mode = mode.upper()
        if mode not in {"TEST", "SHORT", "NORMAL", "MVDD"}:
            raise ValueError(f"unsupported mode {mode!r}")

        self.recording_enabled = True
        self.command("HELLO", TYPE_HELLO)
        self.command("WAKE", TYPE_TEXT)
        self.command(f"MODE {mode}", TYPE_TEXT)
        self.mode = mode
        self.command("REGDUMP", TYPE_REGDUMP)
        self.command("STATS", TYPE_STATS)
        self.command("START", TYPE_TEXT)
        if self.session is None:
            raise RuntimeError("device did not provide a session id in REGDUMP or STATS")
        self.session.metadata["mode"] = mode
        self.session.metadata["started_at_utc"] = utc_now()
        self.session.write_metadata()

        deadline = time.monotonic() + duration
        while time.monotonic() < deadline:
            try:
                packet, chunk = self._receive_packet(min(0.2, deadline - time.monotonic()))
            except TimeoutError:
                continue
            self._consume(packet, chunk)

        self.command("STOP", TYPE_TEXT, timeout=5.0)
        self.command("STATS", TYPE_STATS)
        self.session.metadata["stopped_at_utc"] = utc_now()
        self.session.close()
        build_report(self.session.path)
        return self.session.path

    def close(self) -> None:
        if self.session and not self.session.stream.closed:
            self.session.close()
        self.transport.close()


def control_command(transport: Transport, command: str) -> Packet:
    client = RecorderClient(transport)
    expected = {
        "HELLO": TYPE_HELLO,
        "REGDUMP": TYPE_REGDUMP,
        "STATS": TYPE_STATS,
    }.get(command.split()[0], TYPE_TEXT)
    try:
        packet = client.command(command, expected)
        return packet
    finally:
        client.close()


def packet_as_text(packet: Packet) -> str:
    if packet.packet_type == TYPE_HELLO:
        return json.dumps(parse_json_payload(packet.payload), indent=2, sort_keys=True)
    if packet.packet_type == TYPE_REGDUMP:
        session_id, registers = parse_regdump(packet.payload)
        return json.dumps({"session_id": session_id, "registers_hex": registers.hex()}, indent=2)
    if packet.packet_type == TYPE_STATS:
        return json.dumps(parse_stats(packet.payload).__dict__, indent=2, sort_keys=True)
    if packet.packet_type == TYPE_TEXT:
        return packet.payload.decode("utf-8")
    return f"packet type 0x{packet.packet_type:02x}, {len(packet.payload)} payload bytes"
