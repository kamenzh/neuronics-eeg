"""Byte-exact packet definitions for the Neuronic bench recorder.

Protocol v1 is the A0.5 milestone-1 format; protocol v3 carries the A0.7 stack (1-3
ADS1299-6 modules, 21-byte device frames) and A0.5 as one 27-byte device. The parser
accepts both versions and every DATA packet decodes on its own (firmware/PROTOCOL.md).
"""

from __future__ import annotations

from dataclasses import dataclass, field
import json
import struct
from typing import Iterable, Sequence

SYNC = b"\xA5\x5A"
PROTOCOL_V1 = 1
PROTOCOL_V3 = 3
SUPPORTED_VERSIONS = (PROTOCOL_V1, PROTOCOL_V3)
# Kept for callers that predate v3; encode_packet defaults to v1 so old fixtures and
# tools stay byte-identical. The firmware and the simulator emit v3.
PROTOCOL_VERSION = PROTOCOL_V1
MAX_PAYLOAD = 1024
TYPE_DATA = 0x01
TYPE_STATS = 0x02
TYPE_REGDUMP = 0x03
TYPE_TEXT = 0x04
TYPE_HELLO = 0x05
TYPE_MVDD = 0x06
KNOWN_TYPES = {TYPE_DATA, TYPE_STATS, TYPE_REGDUMP, TYPE_TEXT, TYPE_HELLO, TYPE_MVDD}

FRAME_SIZE = 40  # v1 frame: idx(4) + t_us(8) + flags(1) + 27 raw bytes
V1_DATA_MAX_FRAMES = 25
V3_DATA_HEADER = 10
V3_FRAME_HEADER = 13
ADS1299_8_FRAME_BYTES = 27
ADS1299_6_FRAME_BYTES = 21
VARIANT_A05 = 5
VARIANT_A07 = 7
VARIANT_NAMES = {VARIANT_A05: "A05", VARIANT_A07: "A07"}
CHANNELS_PER_A07_SLOT = 6

FLAG_LATE = 1 << 0
FLAG_STATUS_BAD = 1 << 1
FLAG_QUEUE_RECOVERED = 1 << 2
FLAG_GPIO2_LOW = 1 << 3
FLAG_SLOT_MISMATCH = 1 << 4
FLAG_MARK_DISAGREE = 1 << 5
FLAG_STALLED = 1 << 6
FLAG_REF_FAULT = 1 << 7
FLAG_NAMES = {
    FLAG_LATE: "late",
    FLAG_STATUS_BAD: "status_bad",
    FLAG_QUEUE_RECOVERED: "queue_recovered",
    FLAG_GPIO2_LOW: "gpio2_low",
    FLAG_SLOT_MISMATCH: "slot_mismatch",
    FLAG_MARK_DISAGREE: "mark_disagree",
    FLAG_STALLED: "stalled",
    FLAG_REF_FAULT: "ref_fault",
}

SESSION_AVDD_LOW = 0x01
SESSION_MVDD_FAILED = 0x02
SESSION_FAULTED = 0x04
SESSION_BENCH_INTERNAL_CLOCK = 0x08
SESSION_FLAG_NAMES = {
    SESSION_AVDD_LOW: "avdd_low",
    SESSION_MVDD_FAILED: "mvdd_failed",
    SESSION_FAULTED: "faulted",
    SESSION_BENCH_INTERNAL_CLOCK: "bench_internal_clock",
}

MVDD_AVDD_LOW = 0x01
MVDD_READ_FAILED = 0x02
MVDD_PHASES = {0: "INIT", 1: "START", 2: "STOP", 3: "RECOVERY"}
AVDD_MIN_MV = 4750


def crc16_ccitt_false(data: bytes | bytearray | memoryview) -> int:
    """Return CRC-16/CCITT-FALSE (poly 0x1021, init 0xffff, xorout 0)."""
    crc = 0xFFFF
    for byte in data:
        crc ^= byte << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    return crc


def encode_packet(packet_type: int, payload: bytes = b"", version: int = PROTOCOL_VERSION) -> bytes:
    if version not in SUPPORTED_VERSIONS:
        raise ValueError(f"unsupported protocol version {version}")
    if len(payload) > MAX_PAYLOAD:
        raise ValueError(f"payload exceeds {MAX_PAYLOAD} bytes")
    header = struct.pack("<BBH", version, packet_type, len(payload))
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
    version: int = PROTOCOL_V1


@dataclass(frozen=True)
class Frame:
    drdy_index: int
    device_t_us: int
    flags: int
    status: bytes  # status word of the first device
    codes: tuple[int, ...]  # all channels in slot order
    statuses: tuple[bytes, ...] = ()
    epoch: int = 0
    raw: bytes = b""  # device bytes exactly as received


@dataclass(frozen=True)
class RawFrame:
    """A frame to encode: raw holds N device frames back to back, unmodified."""

    drdy_index: int
    device_t_us: int
    flags: int
    raw: bytes


@dataclass(frozen=True)
class DataPacket:
    version: int
    session_id: int
    epoch: int
    variant: int
    slot_bitmap: int
    device_bytes: int
    frames: list[Frame] = field(default_factory=list)

    @property
    def slots(self) -> tuple[int, ...]:
        return slots_from_bitmap(self.slot_bitmap)

    @property
    def channel_numbers(self) -> tuple[int, ...]:
        return channel_numbers(self.variant, self.slot_bitmap)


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


@dataclass(frozen=True)
class StatsV3(Stats):
    epoch: int
    reinits: int
    drdy_timeouts: int
    period_anomalies: int
    frames_discarded: int
    recovery_attempts_failed: int
    variant: int
    slot_bitmap: int
    session_flags: int
    slot_status_bad: tuple[int, int, int]
    slot_mismatch: tuple[int, int, int]
    slot_gpio2_low: tuple[int, int, int]
    slot_stalled: tuple[int, int, int]
    mark_disagree: int
    ref_faults: int


@dataclass(frozen=True)
class RegDump:
    session_id: int
    epoch: int
    slot: int
    registers: bytes


@dataclass(frozen=True)
class MvddEntry:
    slot: int
    flags: int
    avdd_code: int
    dvdd_code: int
    avdd_mv: int
    dvdd_mv: int


@dataclass(frozen=True)
class MvddReport:
    session_id: int
    epoch: int
    phase: int
    frames_averaged: int
    entries: tuple[MvddEntry, ...]

    @property
    def phase_name(self) -> str:
        return MVDD_PHASES.get(self.phase, f"phase{self.phase}")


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
            if version not in SUPPORTED_VERSIONS or payload_len > MAX_PAYLOAD:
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
            packets.append(Packet(packet_type, payload, version))
        return packets


# ---------------------------------------------------------------- layout helpers


def slots_from_bitmap(slot_bitmap: int) -> tuple[int, ...]:
    return tuple(slot for slot in (1, 2, 3) if slot_bitmap & (1 << (slot - 1)))


def layout_valid(variant: int, slot_bitmap: int, device_bytes: int) -> bool:
    if variant == VARIANT_A05:
        return slot_bitmap == 0x01 and device_bytes == ADS1299_8_FRAME_BYTES
    if variant == VARIANT_A07:
        return bool(slot_bitmap & 0x01) and not slot_bitmap & ~0x07 and device_bytes == ADS1299_6_FRAME_BYTES
    return False


def channel_numbers(variant: int, slot_bitmap: int) -> tuple[int, ...]:
    """Global channel numbers in frame order: A0.7 slot s carries channels 6(s-1)+1..6s."""
    if variant == VARIANT_A05:
        return tuple(range(1, 9))
    return tuple(
        (slot - 1) * CHANNELS_PER_A07_SLOT + k + 1
        for slot in slots_from_bitmap(slot_bitmap)
        for k in range(CHANNELS_PER_A07_SLOT)
    )


def v3_frame_size(slot_bitmap: int, device_bytes: int) -> int:
    return V3_FRAME_HEADER + len(slots_from_bitmap(slot_bitmap)) * device_bytes


def v3_max_frames(slot_bitmap: int, device_bytes: int) -> int:
    return (MAX_PAYLOAD - V3_DATA_HEADER) // v3_frame_size(slot_bitmap, device_bytes)


def _frame_from_raw(index: int, t_us: int, flags: int, raw: bytes, device_bytes: int, epoch: int) -> Frame:
    statuses: list[bytes] = []
    codes: list[int] = []
    for start in range(0, len(raw), device_bytes):
        device = raw[start : start + device_bytes]
        statuses.append(device[:3])
        codes.extend(decode_signed_24(device[i : i + 3]) for i in range(3, device_bytes, 3))
    return Frame(
        drdy_index=index,
        device_t_us=t_us,
        flags=flags,
        status=statuses[0],
        codes=tuple(codes),
        statuses=tuple(statuses),
        epoch=epoch,
        raw=bytes(raw),
    )


# ---------------------------------------------------------------- DATA


def parse_data_packet(payload: bytes, version: int = PROTOCOL_V1) -> DataPacket:
    if version == PROTOCOL_V1:
        if len(payload) < 6:
            raise ValueError("DATA payload is shorter than its header")
        session_id, frame_count, reserved = struct.unpack_from("<IBB", payload)
        if not 1 <= frame_count <= V1_DATA_MAX_FRAMES:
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
            frames.append(_frame_from_raw(drdy_index, device_t_us, flags, raw, ADS1299_8_FRAME_BYTES, 0))
            offset += FRAME_SIZE
        return DataPacket(PROTOCOL_V1, session_id, 0, VARIANT_A05, 0x01, ADS1299_8_FRAME_BYTES, frames)
    if version != PROTOCOL_V3:
        raise ValueError(f"unsupported DATA version {version}")
    if len(payload) < V3_DATA_HEADER:
        raise ValueError("DATA payload is shorter than its header")
    session_id, epoch, slot_bitmap, device_bytes, frame_count, variant = struct.unpack_from("<IHBBBB", payload)
    if not layout_valid(variant, slot_bitmap, device_bytes):
        raise ValueError(
            f"invalid DATA layout variant={variant} slot_bitmap=0x{slot_bitmap:02x} device_bytes={device_bytes}"
        )
    if not 1 <= frame_count <= v3_max_frames(slot_bitmap, device_bytes):
        raise ValueError(f"invalid DATA frame_count {frame_count}")
    frame_size = v3_frame_size(slot_bitmap, device_bytes)
    expected_len = V3_DATA_HEADER + frame_count * frame_size
    if len(payload) != expected_len:
        raise ValueError(f"DATA payload length {len(payload)} does not match {expected_len}")
    frames = []
    offset = V3_DATA_HEADER
    for _ in range(frame_count):
        drdy_index, device_t_us, flags = struct.unpack_from("<IQB", payload, offset)
        raw = payload[offset + V3_FRAME_HEADER : offset + frame_size]
        frames.append(_frame_from_raw(drdy_index, device_t_us, flags, raw, device_bytes, epoch))
        offset += frame_size
    return DataPacket(PROTOCOL_V3, session_id, epoch, variant, slot_bitmap, device_bytes, frames)


def parse_data(payload: bytes, version: int = PROTOCOL_V1) -> tuple[int, list[Frame]]:
    packet = parse_data_packet(payload, version)
    return packet.session_id, packet.frames


def encode_data_v3(
    session_id: int,
    epoch: int,
    variant: int,
    slot_bitmap: int,
    device_bytes: int,
    frames: Sequence[RawFrame],
) -> bytes:
    if not layout_valid(variant, slot_bitmap, device_bytes):
        raise ValueError("invalid DATA layout")
    if not 1 <= len(frames) <= v3_max_frames(slot_bitmap, device_bytes):
        raise ValueError(f"{len(frames)} frames do not fit one DATA payload")
    raw_len = len(slots_from_bitmap(slot_bitmap)) * device_bytes
    out = bytearray(struct.pack("<IHBBBB", session_id, epoch, slot_bitmap, device_bytes, len(frames), variant))
    for frame in frames:
        if len(frame.raw) != raw_len:
            raise ValueError(f"frame raw length {len(frame.raw)} does not match {raw_len}")
        out += struct.pack("<IQB", frame.drdy_index, frame.device_t_us, frame.flags & 0xFF)
        out += frame.raw
    return bytes(out)


def encode_frame(frame: Frame, raw_channels: Iterable[int] | None = None) -> bytes:
    """Encode one v1 frame (A0.5, 8 channels)."""
    codes = tuple(frame.codes if raw_channels is None else raw_channels)
    if len(frame.status) != 3 or len(codes) != 8:
        raise ValueError("FRAME requires 3 status bytes and 8 channel codes")
    if not 0 <= frame.drdy_index <= 0xFFFFFFFF or not 0 <= frame.device_t_us <= 0xFFFFFFFFFFFFFFFF:
        raise ValueError("FRAME counter or timestamp is out of range")
    raw = b"".join((int(code) & 0xFFFFFF).to_bytes(3, "big") for code in codes)
    return struct.pack("<IQB", frame.drdy_index, frame.device_t_us, frame.flags & 0xFF) + frame.status + raw


def device_frame(status: bytes, codes: Sequence[int]) -> bytes:
    """Build one device frame (status + 24-bit big-endian codes)."""
    if len(status) != 3:
        raise ValueError("a status word is 3 bytes")
    return bytes(status) + b"".join((int(code) & 0xFFFFFF).to_bytes(3, "big") for code in codes)


# ---------------------------------------------------------------- STATS

_STATS_V1 = "<IQ8I HHi"
_STATS_V3_EXT = "<HH4IBBBB12I2I"


def parse_stats(payload: bytes) -> Stats:
    if len(payload) == 52:
        return Stats(*struct.unpack(_STATS_V1, payload))
    if len(payload) == 132:
        base = struct.unpack(_STATS_V1, payload[:52])
        ext = struct.unpack(_STATS_V3_EXT, payload[52:])
        (epoch, reinits, timeouts, anomalies, discarded, failed, variant, bitmap, flags, _reserved) = ext[:10]
        per_slot = ext[10:22]
        mark, ref = ext[22:24]
        return StatsV3(
            *base,
            epoch=epoch,
            reinits=reinits,
            drdy_timeouts=timeouts,
            period_anomalies=anomalies,
            frames_discarded=discarded,
            recovery_attempts_failed=failed,
            variant=variant,
            slot_bitmap=bitmap,
            session_flags=flags,
            slot_status_bad=tuple(per_slot[0:3]),
            slot_mismatch=tuple(per_slot[3:6]),
            slot_gpio2_low=tuple(per_slot[6:9]),
            slot_stalled=tuple(per_slot[9:12]),
            mark_disagree=mark,
            ref_faults=ref,
        )
    raise ValueError(f"STATS payload must be 52 (v1) or 132 (v3) bytes, got {len(payload)}")


def encode_stats(stats: Stats) -> bytes:
    return struct.pack(
        _STATS_V1,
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


def encode_stats_v3(stats: StatsV3) -> bytes:
    return encode_stats(stats) + struct.pack(
        _STATS_V3_EXT,
        stats.epoch,
        stats.reinits,
        stats.drdy_timeouts,
        stats.period_anomalies,
        stats.frames_discarded,
        stats.recovery_attempts_failed,
        stats.variant,
        stats.slot_bitmap,
        stats.session_flags,
        0,
        *stats.slot_status_bad,
        *stats.slot_mismatch,
        *stats.slot_gpio2_low,
        *stats.slot_stalled,
        stats.mark_disagree,
        stats.ref_faults,
    )


def session_flag_names(flags: int) -> list[str]:
    return [name for bit, name in SESSION_FLAG_NAMES.items() if flags & bit]


# ---------------------------------------------------------------- REGDUMP


def parse_regdump_full(payload: bytes) -> RegDump:
    if len(payload) == 29:
        session_id, count = struct.unpack_from("<IB", payload)
        if count != 24:
            raise ValueError(f"REGDUMP register count must be 24, got {count}")
        return RegDump(session_id, 0, 1, payload[5:])
    if len(payload) == 32:
        session_id, epoch, slot, count = struct.unpack_from("<IHBB", payload)
        if count != 24 or slot not in (1, 2, 3):
            raise ValueError(f"invalid v3 REGDUMP slot {slot} or count {count}")
        return RegDump(session_id, epoch, slot, payload[8:])
    raise ValueError(f"REGDUMP payload must be 29 (v1) or 32 (v3) bytes, got {len(payload)}")


def parse_regdump(payload: bytes) -> tuple[int, bytes]:
    dump = parse_regdump_full(payload)
    return dump.session_id, dump.registers


def encode_regdump_v3(session_id: int, epoch: int, slot: int, registers: bytes) -> bytes:
    if len(registers) != 24:
        raise ValueError("REGDUMP carries 24 registers")
    return struct.pack("<IHBB", session_id, epoch, slot, 24) + bytes(registers)


# ---------------------------------------------------------------- MVDD


def parse_mvdd(payload: bytes) -> MvddReport:
    if len(payload) < 9:
        raise ValueError("MVDD payload is shorter than its header")
    session_id, epoch, phase, frames_averaged, count = struct.unpack_from("<IHBBB", payload)
    if count > 3 or len(payload) != 9 + 14 * count:
        raise ValueError(f"MVDD payload length {len(payload)} does not match {count} entries")
    entries = tuple(
        MvddEntry(*struct.unpack_from("<BBiiHH", payload, 9 + 14 * index)) for index in range(count)
    )
    return MvddReport(session_id, epoch, phase, frames_averaged, entries)


def encode_mvdd(report: MvddReport) -> bytes:
    out = struct.pack(
        "<IHBBB", report.session_id, report.epoch, report.phase, report.frames_averaged, len(report.entries)
    )
    for entry in report.entries:
        out += struct.pack(
            "<BBiiHH", entry.slot, entry.flags, entry.avdd_code, entry.dvdd_code, entry.avdd_mv, entry.dvdd_mv
        )
    return out


def parse_json_payload(payload: bytes) -> dict:
    value = json.loads(payload.decode("utf-8"))
    if not isinstance(value, dict):
        raise ValueError("HELLO JSON must be an object")
    return value


def decode_packet(packet: Packet):
    """Decode any known packet into its dataclass (or text / dict)."""
    if packet.packet_type == TYPE_DATA:
        return parse_data_packet(packet.payload, packet.version)
    if packet.packet_type == TYPE_STATS:
        return parse_stats(packet.payload)
    if packet.packet_type == TYPE_REGDUMP:
        return parse_regdump_full(packet.payload)
    if packet.packet_type == TYPE_MVDD:
        return parse_mvdd(packet.payload)
    if packet.packet_type == TYPE_HELLO:
        return parse_json_payload(packet.payload)
    if packet.packet_type == TYPE_TEXT:
        return packet.payload.decode("utf-8")
    raise ValueError(f"unknown packet type 0x{packet.packet_type:02x}")
