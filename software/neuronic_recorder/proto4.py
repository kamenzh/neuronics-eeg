"""Protocol version 4: packets of the A0.8 board. Written from firmware/neuronic_s3/PROTOCOL.md."""

from __future__ import annotations

from binascii import crc_hqx  # CRC-16 with polynomial 0x1021, the one the protocol asks for
import json
import struct
from typing import NamedTuple

import numpy as np

SYNC = b"\xA5\x5A"
VERSION = 4
PAYLOAD_MIN, PAYLOAD_MAX = 16, 1024
TCP_PORT = 5299
SPS = 250
TICKS_PER_US = 80
TICKS_PER_S = 80_000_000
SYNTHETIC, DEBUG_BUILD = 1, 2
NONE32 = 0xFFFFFFFF
BENCH_ONLY = "BENCH ONLY. No electrodes on people or animals: the boards have no isolation."

DATA, STATS, CONFIG, REPLY, HELLO, SUPPLY, STATE, BEGIN, END, SPITEST, LOG, APP = range(1, 13)
NAMES = {
    DATA: "DATA", STATS: "STATS", CONFIG: "CONFIG", REPLY: "REPLY", HELLO: "HELLO", SUPPLY: "SUPPLY",
    STATE: "STATE", BEGIN: "BEGIN", END: "END", SPITEST: "SPITEST", LOG: "LOG", APP: "APP",
}
STATES = ("OFF", "STARTING", "READY", "RUNNING", "STOPPING", "TESTING", "MEASURING", "REST", "LOCKED", "SIM")
OFF, STARTING, READY, RUNNING, STOPPING, TESTING, MEASURING, REST, LOCKED, SIM = range(10)
MODES = ("NORMAL", "SHORT", "TEST", "SUPPLY", "TEMP")
GAINS = (1, 2, 4, 6, 8, 12, 24)
BIAS_OFF = 255
BIAS_VALUES = (0, 1, 2, 3, 6, BIAS_OFF)
SYN = 0x53594E  # "SYN", status bytes of every synthetic frame

_COMMON = struct.Struct("<IIBBHI")

# name -> struct format of the part after the common 16 bytes, and the field names in order.
# A name that starts with "_" is a reserved field: sent as 0, ignored when read.
_LAYOUT = {
    STATS: ("<QBBBBHH20I3I2I2III", (
        "ticks", "state", "step", "boards", "restarts", "last_fault", "_",
        "samples_read", "samples_good", "samples_discarded", "edges_lost", "samples_lost",
        "samples_unsent", "control_lost", "reads_late", "edges_missing", "edges_extra",
        "skew_errors", "period_errors", "status_errors", "power_faults", "run_ok_falls",
        "spi_errors", "faults", "recordings", "commands_refused", "marker_differs",
        "queue_waiting", "queue_size", "queue_highest", "period_min_base", "period_min_expansion",
        "period_max_base", "period_max_expansion", "skew_max", "read_max")),
    CONFIG: ("<BBH24s", ("slot", "count", "_", "registers")),
    SUPPLY: ("<BBBB6iHH6iHHI", (
        "reason", "boards", "averaged", "outside",
        *(f"base_{c}" for c in range(1, 7)), "base_5v_mv", "base_3v3_mv",
        *(f"expansion_{c}" for c in range(1, 7)), "expansion_5v_mv", "expansion_3v3_mv", "_")),
    STATE: ("<QBBHBBBBII", (
        "ticks", "state", "step", "fault", "restarts", "restart_follows", "boards", "_", "detail", "normal_ms")),
    BEGIN: ("<QBBBBHHIHH", (
        "ticks", "boards", "mode", "gain", "bias", "sps", "_", "hold_us", "fault_before", "_2")),
    END: ("<HBBQQ6I", (
        "cause", "flags", "_", "start_ticks", "end_ticks", "samples_read", "samples_good",
        "samples_discarded", "samples_lost", "last_good", "detail")),
    SPITEST: ("<BBBBII2Q2I2IIBBBB2I2I", (
        "kind", "boards", "progress", "error_slot", "rounds", "rounds_wanted",
        "bits_base", "bits_expansion", "wrong_base", "wrong_expansion",
        "bad_rounds_base", "bad_rounds_expansion", "error_round", "error_register", "error_expected",
        "error_read", "_", "ids_falling_base", "ids_falling_expansion", "ids_normal_base", "ids_normal_expansion")),
}

_FRAME = {
    1: np.dtype([("index", "<u4"), ("t1", "<u8"), ("raw", "u1", (1, 7, 3))]),
    3: np.dtype([("index", "<u4"), ("t1", "<u8"), ("t2", "<u8"), ("raw", "u1", (2, 7, 3))]),
}
_FRAMES_MAX = {1: 30, 3: 16}
_DATA_HEAD = struct.Struct("<BBBBHBBB3x")


class Packet(NamedTuple):
    kind: int
    seq: int
    boot_id: int
    flags: int
    epoch: int
    session: int
    body: bytes  # payload after the common part
    offset: int  # place of the sync in the stream
    skipped: int  # bytes that belonged to no good packet, directly before this one

    @property
    def key(self) -> tuple[int, int, int]:
        """One recording = one key."""
        return self.boot_id, self.session, self.epoch

    @property
    def synthetic(self) -> bool:
        return bool(self.flags & SYNTHETIC)


class Data(NamedTuple):
    boards: int
    mode: int
    gain: int
    bias: int
    index: np.ndarray
    t1: np.ndarray
    t2: np.ndarray | None
    status: np.ndarray  # samples x boards, 24 bits
    codes: np.ndarray  # samples x channels


def crc16(data) -> int:
    return crc_hqx(data, 0xFFFF)


def uv_per_code(gain: int) -> float:
    return 4.5e6 / gain / 8388608


class Reader:
    """Finds packets in a byte stream. The result does not depend on how the stream is cut."""

    def __init__(self) -> None:
        self._buffer = bytearray()
        self._offset = 0  # stream position of the first byte in the buffer
        self._run = 0  # bytes skipped since the last good packet
        self.skipped = 0
        self.crc_errors = 0

    def feed(self, data: bytes) -> list[Packet]:
        self._buffer += data
        return self._scan(final=False)

    def finish(self) -> list[Packet]:
        """The stream has ended: a packet that was only begun is skipped."""
        return self._scan(final=True)

    @property
    def tail(self) -> int:
        return self._run

    def _scan(self, final: bool) -> list[Packet]:
        buffer, size, at, done, packets = self._buffer, len(self._buffer), 0, 0, []
        while True:
            found = buffer.find(SYNC, at)
            if found < 0:
                at = size - (not final and buffer.endswith(SYNC[:1]) and size > at)
                break
            at = found
            if size - at < 6:
                if not final:
                    break
                at += 1
                continue
            version, kind, length = struct.unpack_from("<BBH", buffer, at + 2)
            if version != VERSION or not PAYLOAD_MIN <= length <= PAYLOAD_MAX:
                at += 1
                continue
            end = at + 8 + length
            if end > size:
                if not final:
                    break
                at += 1
                continue
            body = bytes(buffer[at + 2 : end - 2])
            if crc16(body) != buffer[end - 2] | buffer[end - 1] << 8:
                self.crc_errors += 1
                at += 1
                continue
            seq, boot_id, flags, _, epoch, session = _COMMON.unpack_from(body, 4)
            self._run += at - done
            packets.append(Packet(kind, seq, boot_id, flags, epoch, session, body[20:], self._offset + at, self._run))
            self.skipped += at - done
            self._run = 0
            at = done = end
        self._run += at - done
        self.skipped += at - done
        del buffer[:at]
        self._offset += at
        return packets


def is_filler(packet: Packet) -> bool:
    """Only there to keep the radio busy during a Wi-Fi pattern, up to 2 MB per second."""
    return packet.kind == APP and packet.body.startswith(b'{"filler"')


def decode(packet: Packet):
    """Data for DATA, a dict for everything else. ValueError if the packet breaks the protocol."""
    kind, body = packet.kind, packet.body
    if kind == DATA:
        return _decode_data(packet)
    if kind in (REPLY, LOG):
        return {"text": body.decode("utf-8")}
    if kind in (HELLO, APP):
        value = json.loads(body.decode("utf-8"))
        if not isinstance(value, dict):
            raise ValueError("the JSON text is not an object")
        return value
    if kind not in _LAYOUT:
        raise ValueError(f"unknown packet type {kind}")
    layout, names = _LAYOUT[kind]
    if len(body) != struct.calcsize(layout):
        raise ValueError(f"{NAMES[kind]} has {len(body) + 16} bytes instead of {struct.calcsize(layout) + 16}")
    fields = {n: v for n, v in zip(names, struct.unpack(layout, body)) if not n.startswith("_")}
    if kind == CONFIG:
        if fields["count"] != 24 or fields["slot"] not in (1, 2):
            raise ValueError("CONFIG with a wrong slot or register count")
        fields["registers"] = fields["registers"].hex(" ").upper()
    if kind == BEGIN:
        _check_setting(fields["boards"], fields["mode"], fields["gain"], fields["bias"])
    return fields


def _check_setting(boards: int, mode: int, gain: int, bias: int) -> None:
    if boards not in _FRAME or mode >= len(MODES) or gain not in GAINS or bias not in BIAS_VALUES:
        raise ValueError(f"impossible setting: boards {boards}, mode {mode}, gain {gain}, BIAS {bias}")


def _decode_data(packet: Packet) -> Data:
    body = packet.body
    if len(body) < _DATA_HEAD.size:
        raise ValueError("DATA is too short")
    boards, chip_bytes, count, ticks, sps, mode, gain, bias = _DATA_HEAD.unpack_from(body)
    _check_setting(boards, mode, gain, bias)
    if chip_bytes != 21 or ticks != TICKS_PER_US or sps != SPS:
        raise ValueError(f"DATA with {chip_bytes} bytes per chip, {ticks} ticks per us, {sps} samples per second")
    if not 1 <= count <= _FRAMES_MAX[boards] or len(body) != _DATA_HEAD.size + count * _FRAME[boards].itemsize:
        raise ValueError(f"DATA with {count} frames has the wrong length")
    frames = np.frombuffer(body, _FRAME[boards], offset=_DATA_HEAD.size)
    raw = frames["raw"]
    words = raw[..., 0].astype(np.int32) << 16 | raw[..., 1].astype(np.int32) << 8 | raw[..., 2]
    status, codes = words[:, :, 0], words[:, :, 1:].reshape(count, -1)
    # "If the flag and the status bytes disagree, reject the packet." A real frame never starts with 5.
    if packet.synthetic and not (status == SYN).all():
        raise ValueError("flag SYNTHETIC, but the status bytes are not SYN")
    if not packet.synthetic and (status >> 20 == 5).any():
        raise ValueError("status bytes SYN, but no flag SYNTHETIC")
    return Data(boards, mode, gain, bias, frames["index"], frames["t1"],
                frames["t2"] if boards == 3 else None, status, codes - ((codes & 0x800000) << 1))


def end_consistent(end: dict) -> bool:
    """PROTOCOL section END. Lost frames count as good, but were never sent."""
    good = end["samples_good"]
    return (end["samples_read"] == good + end["samples_discarded"] and end["samples_lost"] <= good
            and end["last_good"] == (good - 1 if good else NONE32))


BAD_PREFIX, BAD_SLOT, LOW_POWER = 1, 2, 4


def status_faults(status: np.ndarray, *, synthetic: bool = False) -> np.ndarray:
    """One bit mask per sample and ADC. GPIO1 is an event marker, GPIO2 must stay high."""
    if status.ndim != 2 or status.shape[1] not in (1, 2):
        raise ValueError("one or two status words per sample required")
    slots = [1, 2][:status.shape[1]]
    flags = (((status >> 20) != 0xC).astype(np.uint8) * BAD_PREFIX
             | ((status >> 2 & 3) != slots).astype(np.uint8) * BAD_SLOT
             | ((status & 2) == 0).astype(np.uint8) * LOW_POWER)
    if synthetic:
        flags[status == SYN] = 0  # only the explicit simulator sentinel bypasses the ADS checks
    return flags


def repeated_frames(data: Data, before: tuple[int, np.ndarray] | None = None) -> np.ndarray:
    """How often each board sent the same six codes twice in a row.

    The ADS1299 sends no checksum, so neither the firmware nor a CRC can see that it repeated a frame.
    `before` is index and codes of the sample directly before this block. Shorted inputs and synthetic data
    may repeat, and so may a board with every channel at the end of its range: these are not counted.
    """
    boards = data.status.shape[1]
    if data.mode == MODES.index("SHORT") or data.status[0, 0] == SYN:
        return np.zeros(boards, int)
    index, codes = data.index.astype(np.int64), data.codes
    if before:
        index, codes = np.concatenate([[before[0]], index]), np.concatenate([before[1][None], codes])
    frames = codes.reshape(len(codes), boards, 6)
    at_end = ((frames == 0x7FFFFF) | (frames == -0x800000)).all(axis=2)
    same = (frames[1:] == frames[:-1]).all(axis=2) & (np.diff(index) == 1)[:, None] & ~at_end[1:]
    return same.sum(axis=0)


# ---- Writing packets: only the simulator and the tests need it ----

def encode(kind: int, seq: int, key: tuple[int, int, int], body: bytes, flags: int = 0) -> bytes:
    boot_id, session, epoch = key
    payload = _COMMON.pack(seq, boot_id, flags, 0, epoch, session) + body
    head = struct.pack("<BBH", VERSION, kind, len(payload)) + payload
    return SYNC + head + struct.pack("<H", crc16(head))


def encode_fields(kind: int, /, **fields) -> bytes:
    """Body of a packet with a fixed layout. Fields that are not given are 0."""
    layout, names = _LAYOUT[kind]
    unknown = set(fields) - set(names)
    if unknown:
        raise TypeError(f"{NAMES[kind]} has no field {unknown}")
    return struct.pack(layout, *(fields.get(name, 0) for name in names))


def encode_data(boards: int, mode: int, gain: int, bias: int, index, t1, t2, status, codes) -> bytes:
    """`status` and `codes` as in Data."""
    frames = np.zeros(len(index), _FRAME[boards])
    frames["index"], frames["t1"] = index, t1
    if boards == 3:
        frames["t2"] = t2
    chips = 1 if boards == 1 else 2
    words = np.concatenate([np.asarray(status).reshape(-1, chips, 1),
                            np.asarray(codes).reshape(-1, chips, 6)], axis=2) & 0xFFFFFF
    frames["raw"] = np.stack([words >> 16, words >> 8 & 255, words & 255], axis=3)
    return _DATA_HEAD.pack(boards, 21, len(index), TICKS_PER_US, SPS, mode, gain, bias) + frames.tobytes()


def synthetic_codes(index, channels: int) -> np.ndarray:
    """The triangle of PROTOCOL.md: channel c has c Hz and about 50 uV at gain 12."""
    p = np.asarray(index, dtype=np.int64)[:, None] * np.arange(1, channels + 1) % 250
    return (np.where(p < 125, p, 250 - p) - 62) * 18
