"""Byte-exact packet definitions for the Neuronic bench recorder."""

from __future__ import annotations

from dataclasses import dataclass
import json
import struct
from typing import Iterable

SYNC = b"\xA5\x5A"
PROTOCOL_VERSION = 1
MAX_PAYLOAD = 1024
TYPE_DATA = 0x01
TYPE_STATS = 0x02
TYPE_REGDUMP = 0x03
TYPE_TEXT = 0x04
TYPE_HELLO = 0x05
KNOWN_TYPES = {TYPE_DATA, TYPE_STATS, TYPE_REGDUMP, TYPE_TEXT, TYPE_HELLO}
FRAME_SIZE = 40
FLAG_LATE = 1 << 0
FLAG_STATUS_BAD = 1 << 1
FLAG_QUEUE_RECOVERED = 1 << 2


def crc16_ccitt_false(data: bytes | bytearray | memoryview) -> int:
    """Return CRC-16/CCITT-FALSE (poly 0x1021, init 0xffff, xorout 0)."""
    crc = 0xFFFF
    for byte in data:
        crc ^= byte << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    return crc


def encode_packet(packet_type: int, payload: bytes = b"") -> bytes:
    if len(payload) > MAX_PAYLOAD:
        raise ValueError(f"payload exceeds {MAX_PAYLOAD} bytes")
    header = struct.pack("<BBH", PROTOCOL_VERSION, packet_type, len(payload))
    body = header + payload
    return SYNC + body + struct.pack("<H", crc16_ccitt_false(body))


def sign_extend_24(value: int) -> int:
    value &= 0xFFFFFF
    return value - 0x1000000 if value & 0x800000 else value


def decode_signed_24(data: bytes) -> int:
    if len(data) != 3:
        raise ValueError("a signed 24-bit value must contain exactly 3 bytes")
    return sign_extend_24(int.from_bytes(data, "big"))


@dataclass(frozen=True)
class Packet:
    packet_type: int
    payload: bytes


@dataclass(frozen=True)
class Frame:
    drdy_index: int
    device_t_us: int
    flags: int
    status: bytes
    codes: tuple[int, ...]


@dataclass(frozen=True)
class Stats:
    session_id: int
    uptime_us: int
    drdy_isr_count: int
    frames_read: int
    frames_sent: int
    queue_drops: int
    late_reads: int
    status_errors: int
    spi_errors: int
    tx_errors: int
    queue_depth: int
    queue_capacity: int
    battery_mv: int


@dataclass
class ParserCounters:
    crc_errors: int = 0
    resyncs: int = 0
    bytes_discarded: int = 0
    unknown_types: int = 0


class PacketParser:
    """Incremental parser that recovers from garbage and damaged packets."""

    def __init__(self) -> None:
        self._buffer = bytearray()
        self.counters = ParserCounters()

    def _discard(self, count: int) -> None:
        if count <= 0:
            return
        del self._buffer[:count]
        self.counters.bytes_discarded += count
        self.counters.resyncs += 1

    def feed(self, data: bytes) -> list[Packet]:
        self._buffer.extend(data)
        packets: list[Packet] = []
        while True:
            sync_at = self._buffer.find(SYNC)
            if sync_at < 0:
                keep = 1 if self._buffer.endswith(SYNC[:1]) else 0
                self._discard(len(self._buffer) - keep)
                break
            if sync_at:
                self._discard(sync_at)
            if len(self._buffer) < 6:
                break

            version, packet_type, payload_len = struct.unpack_from("<BBH", self._buffer, 2)
            if version != PROTOCOL_VERSION or payload_len > MAX_PAYLOAD:
                self._discard(1)
                continue
            packet_len = 8 + payload_len
            if len(self._buffer) < packet_len:
                break
            crc_at = 6 + payload_len
            expected_crc = struct.unpack_from("<H", self._buffer, crc_at)[0]
            actual_crc = crc16_ccitt_false(memoryview(self._buffer)[2:crc_at])
            if actual_crc != expected_crc:
                self.counters.crc_errors += 1
                self._discard(1)
                continue

            payload = bytes(self._buffer[6:crc_at])
            del self._buffer[:packet_len]
            if packet_type not in KNOWN_TYPES:
                self.counters.unknown_types += 1
            packets.append(Packet(packet_type, payload))
        return packets


def parse_data(payload: bytes) -> tuple[int, list[Frame]]:
    if len(payload) < 6:
        raise ValueError("DATA payload is shorter than its header")
    session_id, frame_count, reserved = struct.unpack_from("<IBB", payload)
    if not 1 <= frame_count <= 25:
        raise ValueError(f"invalid DATA frame_count {frame_count}")
    if reserved != 0:
        raise ValueError(f"DATA reserved byte must be zero, got {reserved}")
    expected_len = 6 + frame_count * FRAME_SIZE
    if len(payload) != expected_len:
        raise ValueError(f"DATA payload length {len(payload)} does not match {expected_len}")
    frames: list[Frame] = []
    offset = 6
    for _ in range(frame_count):
        drdy_index, device_t_us, flags = struct.unpack_from("<IQB", payload, offset)
        raw = payload[offset + 13 : offset + FRAME_SIZE]
        frames.append(
            Frame(
                drdy_index=drdy_index,
                device_t_us=device_t_us,
                flags=flags,
                status=raw[:3],
                codes=tuple(decode_signed_24(raw[i : i + 3]) for i in range(3, 27, 3)),
            )
        )
        offset += FRAME_SIZE
    return session_id, frames


def encode_frame(frame: Frame, raw_channels: Iterable[int] | None = None) -> bytes:
    codes = tuple(frame.codes if raw_channels is None else raw_channels)
    if len(frame.status) != 3 or len(codes) != 8:
        raise ValueError("FRAME requires 3 status bytes and 8 channel codes")
    if not 0 <= frame.drdy_index <= 0xFFFFFFFF or not 0 <= frame.device_t_us <= 0xFFFFFFFFFFFFFFFF:
        raise ValueError("FRAME counter or timestamp is out of range")
    raw = b"".join((int(code) & 0xFFFFFF).to_bytes(3, "big") for code in codes)
    return struct.pack("<IQB", frame.drdy_index, frame.device_t_us, frame.flags & 0xFF) + frame.status + raw


def parse_stats(payload: bytes) -> Stats:
    if len(payload) != 52:
        raise ValueError(f"STATS payload must be 52 bytes, got {len(payload)}")
    values = struct.unpack("<IQ8I HHi", payload)
    return Stats(*values)


def encode_stats(stats: Stats) -> bytes:
    return struct.pack(
        "<IQ8I HHi",
        stats.session_id,
        stats.uptime_us,
        stats.drdy_isr_count,
        stats.frames_read,
        stats.frames_sent,
        stats.queue_drops,
        stats.late_reads,
        stats.status_errors,
        stats.spi_errors,
        stats.tx_errors,
        stats.queue_depth,
        stats.queue_capacity,
        stats.battery_mv,
    )


def parse_regdump(payload: bytes) -> tuple[int, bytes]:
    if len(payload) != 29:
        raise ValueError(f"REGDUMP payload must be 29 bytes, got {len(payload)}")
    session_id, count = struct.unpack_from("<IB", payload)
    if count != 24:
        raise ValueError(f"REGDUMP register count must be 24, got {count}")
    return session_id, payload[5:]


def parse_json_payload(payload: bytes) -> dict:
    value = json.loads(payload.decode("utf-8"))
    if not isinstance(value, dict):
        raise ValueError("HELLO JSON must be an object")
    return value
