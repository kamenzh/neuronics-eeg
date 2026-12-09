"""Deterministic TCP fake device for bench-recorder development and tests.

By default it behaves like the A0.7 firmware: protocol v3, a stack of ADS1299-6 modules
(slot bitmap 0x07), MVDD reports at WAKE/START/STOP and after each recovery, one REGDUMP
per module, and injectable stack faults (epoch breaks and every per-frame flag). With
`protocol=1` it reproduces the A0.5 milestone-1 device byte for byte.
"""

from __future__ import annotations

from dataclasses import dataclass
import json
import math
import random
import socket
import struct
import threading
import time

from .protocol import (
    ADS1299_6_FRAME_BYTES,
    ADS1299_8_FRAME_BYTES,
    FLAG_GPIO2_LOW,
    FLAG_LATE,
    FLAG_MARK_DISAGREE,
    FLAG_QUEUE_RECOVERED,
    FLAG_REF_FAULT,
    FLAG_SLOT_MISMATCH,
    FLAG_STALLED,
    FLAG_STATUS_BAD,
    MVDD_AVDD_LOW,
    PROTOCOL_V1,
    PROTOCOL_V3,
    SESSION_AVDD_LOW,
    TYPE_DATA,
    TYPE_HELLO,
    TYPE_MVDD,
    TYPE_REGDUMP,
    TYPE_STATS,
    TYPE_TEXT,
    VARIANT_A05,
    VARIANT_A07,
    Frame,
    MvddEntry,
    MvddReport,
    RawFrame,
    Stats,
    StatsV3,
    device_frame,
    encode_data_v3,
    encode_frame,
    encode_mvdd,
    encode_packet,
    encode_regdump_v3,
    encode_stats,
    encode_stats_v3,
    slots_from_bitmap,
    v3_max_frames,
)

DEFAULT_SESSION_ID = 0x4E455552
DEVICE_CLOCK_HZ = 2_048_000
TEST_PEAK_V = 4.5 / 2400.0
DEVICE_SPS = 250
# MVDD levels for nominal rails (AVDD 5.0 V, AVSS 0 V, DVDD 3.3 V); see session.MVDD_EXPECTED_V.
MVDD_LEVELS_V = (2.5, 2.5, 0.825, 0.825, 2.5, 2.5, 2.5, 2.5)
MVDD_LEVELS_6_V = MVDD_LEVELS_V[:6]
A07_ID = 0x3D  # REV_ID 001, bit 4, DEV_ID 11, NU_CH 01 = ADS1299-6 (SBAS499C 9.6.1.1)
A05_ID = 0x3E
# Settling frames discarded at the start of every epoch, ceil(tSETTLE / tDR) = 5 at every
# rate, and the indices skipped at an epoch break: the held frame plus those five
# (firmware/A0_7_FIRMWARE.md).
SETTLE_FRAMES = 5
SCLK_MAX_HZ = 1_000_000  # firmware default cap until bench P-04 (CD-8)
EPOCH_BREAK_SKIPPED = 1 + SETTLE_FRAMES
BENCH_WARNING = "NEURONIC BENCH ONLY - NO BODY CONNECTION"


def read_budget_fits(devices: int, device_bytes: int, sclk_hz: int, rate_sps: int) -> bool:
    """The firmware's read-time model (firmware/A0_7_FIRMWARE.md §4): per device the SCLK
    time plus 7 us CS overhead plus 25 us software, plus 100 us wake latency and a 10 us
    guard, must fit half the sample period."""
    transfer = devices * -(-(8 * device_bytes * 1_000_000) // sclk_hz)
    total = transfer + devices * (7 + 25) + 100 + 10
    return total <= (1_000_000 // rate_sps) // 2


@dataclass
class FaultInjection:
    drop_every: int = 0
    duplicate_every: int = 0
    reorder_every: int = 0
    crc_every: int = 0
    garbage_every: int = 0
    late_every: int = 0
    status_bad_every: int = 0
    queue_recovered_every: int = 0
    initial_drdy_index: int = 0
    # v3 stack faults (counted in DRDY indices, like the others).
    epoch_break_every: int = 0  # DRDY timeout, recovery and a new epoch
    gpio2_low_every: int = 0
    slot_mismatch_every: int = 0
    mark_disagree_every: int = 0
    stalled_every: int = 0
    ref_fault_every: int = 0
    avdd_low: bool = False


class FakeDevice:
    def __init__(
        self,
        host: str = "127.0.0.1",
        port: int = 5299,
        faults: FaultInjection | None = None,
        session_id: int = DEFAULT_SESSION_ID,
        wake_delay_s: float = 0.2,
        protocol: int = PROTOCOL_V3,
        variant: int = VARIANT_A07,
        slot_bitmap: int = 0x07,
    ) -> None:
        if protocol not in (PROTOCOL_V1, PROTOCOL_V3):
            raise ValueError("protocol must be 1 or 3")
        if protocol == PROTOCOL_V1 and variant != VARIANT_A05:
            raise ValueError("protocol v1 carries only A0.5")
        self.protocol = protocol
        self.variant = variant
        self.slot_bitmap = 0x01 if variant == VARIANT_A05 else slot_bitmap
        self.slots = slots_from_bitmap(self.slot_bitmap)
        self.device_bytes = ADS1299_8_FRAME_BYTES if variant == VARIANT_A05 else ADS1299_6_FRAME_BYTES
        self.host = host
        self.requested_port = port
        self.faults = faults or FaultInjection()
        # Like the firmware: session ID 0 until the first START, then a new ID per START.
        self.session_id = 0
        self.next_session_id = session_id
        self.wake_delay_s = wake_delay_s
        self.awake = False
        self.data_packets_sent = 0
        self.server: socket.socket | None = None
        self.thread: threading.Thread | None = None
        self.stop_event = threading.Event()
        self.ready = threading.Event()
        self.port = port
        self.sent_bytes = bytearray()
        self._send_lock = threading.Lock()
        self.mode = "TEST"
        self.sclk_hz = 1_000_000
        self.sclk_max_hz = SCLK_MAX_HZ
        self.started = False
        self.frames_read = 0
        self.frames_sent = 0
        self.queue_drops = 0
        self.late_reads = 0
        self.status_errors = 0
        self.rate_sps = DEVICE_SPS
        self.epoch = 0
        self.reinits = 0
        self.drdy_timeouts = 0
        self.frames_discarded = 0
        self.session_flags = SESSION_AVDD_LOW if self.faults.avdd_low else 0
        self.slot_counts = {name: [0, 0, 0] for name in ("status_bad", "mismatch", "gpio2_low", "stalled")}
        self.mark_disagree = 0
        self.ref_faults = 0
        self._epoch_start_index = 0
        self._index_shift = 0
        self._time_shift_us = 0
        self._registers = bytearray(24)
        self._set_mode_registers()
        self._server_error: BaseException | None = None

    def _set_mode_registers(self) -> None:
        self._registers[:] = bytes(24)
        self._registers[0] = A05_ID if self.variant == VARIANT_A05 else A07_ID
        self._registers[1] = {250: 0x96, 500: 0x95, 1000: 0x94}[self.rate_sps]
        self._registers[2] = 0xD0 if self.mode == "TEST" else 0xC0
        self._registers[3] = 0xE8
        channel = {"TEST": 0x55, "SHORT": 0x51, "NORMAL": 0x50, "MVDD": 0x03}[self.mode]
        count = 8 if self.variant == VARIANT_A05 else 6  # CH7SET/CH8SET read 00h on the -6
        self._registers[5 : 5 + count] = bytes([channel] * count)
        self._registers[0x14] = 0x0F

    def _slot_registers(self, slot: int) -> bytes:
        registers = bytearray(self._registers)
        if self.variant == VARIANT_A07:
            # GPIOD4:3 = slot code, GPIOD2 = PG high, GPIOD1 = MARK low; GPIOC = inputs.
            registers[0x14] = (((slot << 2) | 0b10) << 4) | 0x0F
        return bytes(registers)

    def start(self) -> "FakeDevice":
        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server.bind((self.host, self.requested_port))
        self.server.listen(1)
        self.server.settimeout(0.1)
        self.port = int(self.server.getsockname()[1])
        self.thread = threading.Thread(target=self._serve, name="neuronic-fake-device", daemon=True)
        self.thread.start()
        if not self.ready.wait(timeout=2):
            raise TimeoutError("fake device did not start")
        return self

    def _send(self, client: socket.socket, payload: bytes) -> None:
        with self._send_lock:
            self.sent_bytes.extend(payload)
        client.sendall(payload)

    def _send_packet(self, client: socket.socket, packet_type: int, payload: bytes, packet_number: int) -> None:
        encoded = bytearray(encode_packet(packet_type, payload, version=self.protocol))
        # Faults are counted per DATA packet and never touch command replies, so the
        # command flow stays deterministic. packet_number is kept for callers.
        if packet_type == TYPE_DATA:
            self.data_packets_sent += 1
            count = self.data_packets_sent
            if self.faults.crc_every and count % self.faults.crc_every == 0:
                encoded[-1] ^= 0x80
            if self.faults.garbage_every and count % self.faults.garbage_every == 0:
                self._send(client, b"\x00\xFFgarbage\xA5")
        self._send(client, bytes(encoded))

    def _hello(self) -> bytes:
        if self.protocol == PROTOCOL_V1:
            hello = {
                "protocol": 1,
                "fw_version": "sim-1.0",
                "git_sha": "synthetic",
                "idf_version": "simulator",
                "board": "ESP32-P4-WIFI6-DB (simulated)",
                "afe": "ADS1299 (simulated)",
                "pins": {},
                "sclk_hz": self.sclk_hz,
                "vcap1_wait_ms": int(round(self.wake_delay_s * 1000)),
                "bench_only": True,
            }
        else:
            # Same fields as the A0.7 firmware HELLO (firmware/PROTOCOL.md).
            awake = self.awake
            hello = {
                "protocol": 3,
                "fw_version": "sim-3.0",
                "git_sha": "synthetic",
                "idf_version": "simulator",
                "board": "ESP32-P4-WIFI6-DB (simulated)",
                "state": "RUNNING" if self.started else ("READY" if awake else "OFF"),
                "variant": ({VARIANT_A05: "A05", VARIANT_A07: "A07"}[self.variant] if awake else None),
                "modules": len(self.slots) if awake else 0,
                "slot_bitmap": self.slot_bitmap if awake else 0,
                "slots": [
                    {"slot": slot, "id": f"0x{self._registers[0]:02X}", "rev_id": self._registers[0] >> 5}
                    for slot in self.slots
                ]
                if awake
                else [],
                "pins": {},
                "sclk_hz": self.sclk_hz,
                "sclk_max_hz": self.sclk_max_hz,
                "rate_sps": self.rate_sps,
                "vcap1_wait_ms": int(round(self.wake_delay_s * 1000)),
                "ref_settle_ms": 0,
                "startup_rule": "c-prime",
                "bench_internal_clock": False,
                "bias": "off",
                "lead_off": "off",
                "bench_only": True,
                "notice": BENCH_WARNING,
                "before_wake": "close SW1 (battery) before WAKE",
            }
        return json.dumps(hello, separators=(",", ":")).encode("utf-8")

    def _mvdd(self, phase: int) -> bytes:
        entries = []
        for slot in self.slots:
            low = self.faults.avdd_low and slot == self.slots[0]
            avdd_mv = 4700 if low else 5000
            entries.append(
                MvddEntry(
                    slot=slot,
                    flags=MVDD_AVDD_LOW if low else 0,
                    avdd_code=round(avdd_mv / 2000 / 4.5 * (1 << 23)),
                    dvdd_code=round(3.3 / 4 / 4.5 * (1 << 23)),
                    avdd_mv=avdd_mv,
                    dvdd_mv=3300,
                )
            )
        return encode_mvdd(MvddReport(self.session_id, self.epoch, phase, 16, tuple(entries)))

    def _stats(self, uptime_us: int) -> bytes:
        base = (
            self.session_id,
            uptime_us,
            self.frames_read & 0xFFFFFFFF,
            self.frames_read,
            self.frames_sent,
            self.queue_drops,
            self.late_reads,
            self.status_errors,
            0,
            0,
            0,
            128,
            -1,
        )
        if self.protocol == PROTOCOL_V1:
            return encode_stats(Stats(*base))
        return encode_stats_v3(
            StatsV3(
                *base,
                epoch=self.epoch,
                reinits=self.reinits,
                drdy_timeouts=self.drdy_timeouts,
                period_anomalies=0,
                frames_discarded=self.frames_discarded,
                recovery_attempts_failed=0,
                variant=self.variant,
                slot_bitmap=self.slot_bitmap,
                session_flags=self.session_flags,
                slot_status_bad=tuple(self.slot_counts["status_bad"]),
                slot_mismatch=tuple(self.slot_counts["mismatch"]),
                slot_gpio2_low=tuple(self.slot_counts["gpio2_low"]),
                slot_stalled=tuple(self.slot_counts["stalled"]),
                mark_disagree=self.mark_disagree,
                ref_faults=self.ref_faults,
            )
        )

    def _levels(self, uptime_us: int, count: int) -> tuple[tuple[float | None, ...], int]:
        if self.mode == "TEST":
            phase = int((uptime_us / 1_000_000.0) * (DEVICE_CLOCK_HZ / (1 << 21)) * 2) & 1
            return (TEST_PEAK_V if phase == 0 else -TEST_PEAK_V,) * count, 12
        if self.mode == "SHORT":
            return (0.0,) * count, 12
        if self.mode == "MVDD":
            return (MVDD_LEVELS_V if count == 8 else MVDD_LEVELS_6_V), 1
        return (0.00001 * math.sin(2 * math.pi * 10 * uptime_us / 1_000_000),) * count, 12

    def _raw_frame(self, index: int, uptime_us: int) -> RawFrame:
        """One v3 frame: N device frames exactly as the stack task would read them."""
        flags = 0
        f = self.faults

        def hit(every: int) -> bool:
            return bool(every) and index % every == 0

        if hit(f.late_every):
            flags |= FLAG_LATE
            self.late_reads += 1
        if hit(f.queue_recovered_every):
            flags |= FLAG_QUEUE_RECOVERED
        count = 8 if self.variant == VARIANT_A05 else 6
        levels, gain = self._levels(uptime_us, count)
        lsb = (2 * 4.5 / gain) / (1 << 24)
        mark = (index // 125) & 1  # a 1 Hz marker square wave, the same on every module
        last = self.slots[-1]
        raw = b""
        for slot in self.slots:
            rng = random.Random((index << 2) ^ slot ^ 0x5EED)
            codes = [int(round(level / lsb)) + rng.randint(-12, 12) for level in levels]
            if self.variant == VARIANT_A05:
                status = bytes((0xC0, 0x00, 0x00))
                if hit(f.status_bad_every):
                    status = bytes(3)
                    flags |= FLAG_STATUS_BAD
                    self.status_errors += 1
                    self.slot_counts["status_bad"][0] += 1
                raw += device_frame(status, codes)
                continue
            code, pg, slot_mark = slot, 1, mark
            if hit(f.status_bad_every) and slot == last:
                flags |= FLAG_STATUS_BAD
                self.status_errors += 1
                self.slot_counts["status_bad"][slot - 1] += 1
                raw += device_frame(bytes(3), codes)
                continue
            if hit(f.slot_mismatch_every) and slot == last:
                code = (slot % 3) + 1
                flags |= FLAG_SLOT_MISMATCH
                self.slot_counts["mismatch"][slot - 1] += 1
            if hit(f.gpio2_low_every) and slot == last:
                pg = 0
                flags |= FLAG_GPIO2_LOW
                self.slot_counts["gpio2_low"][slot - 1] += 1
            if hit(f.mark_disagree_every) and slot == last and len(self.slots) > 1:
                slot_mark ^= 1
                flags |= FLAG_MARK_DISAGREE
                self.mark_disagree += 1
            if hit(f.stalled_every) and slot == last and slot != 1:
                # A stalled expansion repeats its previous conversion.
                codes = [int(round(level / lsb)) for level in levels]
                flags |= FLAG_STALLED
                self.slot_counts["stalled"][slot - 1] += 1
            if hit(f.ref_fault_every):
                codes = [0x7FFFFF] * count  # every channel railed on every module
            nibble = (code << 2) | (pg << 1) | slot_mark
            raw += device_frame(bytes((0xC0, 0x00, nibble)), codes)
        if hit(f.ref_fault_every) and self.variant == VARIANT_A07:
            flags |= FLAG_REF_FAULT
            self.ref_faults += 1
        return RawFrame(index & 0xFFFFFFFF, uptime_us, flags, raw)

    def _frame(self, index: int, uptime_us: int) -> Frame:
        flags = 0
        if self.faults.late_every and index % self.faults.late_every == 0:
            flags |= FLAG_LATE
            self.late_reads += 1
        if self.faults.status_bad_every and index % self.faults.status_bad_every == 0:
            flags |= FLAG_STATUS_BAD
            self.status_errors += 1
        if self.faults.queue_recovered_every and index % self.faults.queue_recovered_every == 0:
            flags |= FLAG_QUEUE_RECOVERED
        if self.mode == "TEST":
            phase = int((uptime_us / 1_000_000.0) * (DEVICE_CLOCK_HZ / (1 << 21)) * 2) & 1
            voltage = TEST_PEAK_V if phase == 0 else -TEST_PEAK_V
            gain = 12
        elif self.mode == "SHORT":
            voltage, gain = 0.0, 12
        elif self.mode == "MVDD":
            voltage, gain = None, 1
        else:
            voltage, gain = 0.00001 * math.sin(2 * math.pi * 10 * uptime_us / 1_000_000), 12
        lsb = (2 * 4.5 / gain) / (1 << 24)
        rng = random.Random(index ^ 0x5EED)
        levels = MVDD_LEVELS_V if voltage is None else (voltage,) * 8
        codes = tuple(int(round(level / lsb)) + rng.randint(-12, 12) for level in levels)
        status = b"\xC0\x00\x00"
        if flags & FLAG_STATUS_BAD:
            status = b"\x00\x00\x00"
        return Frame(
            drdy_index=index & 0xFFFFFFFF,
            device_t_us=uptime_us,
            flags=flags,
            status=status,
            codes=codes,
        )

    def _emit_data_batch(
        self,
        client: socket.socket,
        start_index: int,
        batch_size: int,
        packet_number: int,
        started_at: float,
    ) -> None:
        if self.protocol == PROTOCOL_V3:
            self._emit_v3_batch(client, start_index, batch_size, packet_number, started_at)
            return
        records: list[Frame] = []
        for offset in range(batch_size):
            sequence = start_index + offset
            self.frames_read += 1
            uptime_us = int((sequence - self.faults.initial_drdy_index) * 1_000_000 / DEVICE_SPS)
            records.append(self._frame(sequence, uptime_us))
        if (
            self.faults.reorder_every
            and any(frame.drdy_index % self.faults.reorder_every == 0 for frame in records)
            and len(records) >= 2
        ):
            records[-2], records[-1] = records[-1], records[-2]
        if self.faults.drop_every:
            kept = []
            for record in records:
                if record.drdy_index and record.drdy_index % self.faults.drop_every == 0:
                    self.queue_drops += 1
                else:
                    kept.append(record)
            records = kept
        if self.faults.duplicate_every:
            duplicates: list[Frame] = []
            for record in records:
                duplicates.append(record)
                if record.drdy_index and record.drdy_index % self.faults.duplicate_every == 0:
                    duplicates.append(record)
            records = duplicates
        while records:
            batch, records = records[:25], records[25:]
            payload = struct.pack("<IBB", self.session_id, len(batch), 0)
            payload += b"".join(encode_frame(frame) for frame in batch)
            self.frames_sent += len(batch)
            self._send_packet(client, TYPE_DATA, payload, packet_number)
            packet_number += 1
        if int((time.monotonic() - started_at)) % 5 == 0 and start_index % 125 == 0:
            self._send_packet(
                client,
                TYPE_STATS,
                self._stats(int((time.monotonic() - started_at) * 1_000_000)),
                packet_number,
            )

    def _emit_v3_batch(
        self,
        client: socket.socket,
        start_index: int,
        batch_size: int,
        packet_number: int,
        started_at: float,
    ) -> None:
        """Emit DATA like the firmware: one packet never mixes epochs, faults per index."""
        f = self.faults
        pending: list[tuple[int, RawFrame]] = []
        for offset in range(batch_size):
            position = start_index + offset - f.initial_drdy_index  # DRDYs since START
            if f.epoch_break_every and position and position % f.epoch_break_every == 0:
                self._flush_v3(client, pending, packet_number)
                pending = []
                self._epoch_break(client, packet_number)
            index = (start_index + offset + self._index_shift) & 0xFFFFFFFF
            uptime_us = int(position * 1_000_000 / self.rate_sps) + self._time_shift_us
            self.frames_read += 1
            frame = self._raw_frame(index, uptime_us)
            if f.drop_every and index and index % f.drop_every == 0:
                self.queue_drops += 1
                continue
            pending.append((self.epoch, frame))
            if f.duplicate_every and index and index % f.duplicate_every == 0:
                pending.append((self.epoch, frame))
        if f.reorder_every and len(pending) >= 2 and any(fr.drdy_index % f.reorder_every == 0 for _, fr in pending):
            if pending[-2][0] == pending[-1][0]:
                pending[-2], pending[-1] = pending[-1], pending[-2]
        self._flush_v3(client, pending, packet_number)
        if int((time.monotonic() - started_at)) % 5 == 0 and start_index % 125 == 0:
            self._send_packet(
                client, TYPE_STATS, self._stats(int((time.monotonic() - started_at) * 1_000_000)), packet_number
            )

    def _flush_v3(self, client: socket.socket, pending: list[tuple[int, RawFrame]], packet_number: int) -> None:
        limit = v3_max_frames(self.slot_bitmap, self.device_bytes)
        while pending:
            epoch = pending[0][0]
            batch: list[RawFrame] = []
            while pending and pending[0][0] == epoch and len(batch) < limit:
                batch.append(pending.pop(0)[1])
            payload = encode_data_v3(
                self.session_id, epoch, self.variant, self.slot_bitmap, self.device_bytes, batch
            )
            self.frames_sent += len(batch)
            self._send_packet(client, TYPE_DATA, payload, packet_number)

    def _epoch_break(self, client: socket.socket, packet_number: int) -> None:
        """A DRDY timeout: end the epoch, discard, re-initialize all modules, new epoch."""
        self.drdy_timeouts += 1
        self.reinits += 1
        self.frames_discarded += EPOCH_BREAK_SKIPPED
        self._index_shift += EPOCH_BREAK_SKIPPED
        self._time_shift_us += 1_200_000  # 1 s hold plus re-initialization
        text = f"W neuronic: epoch {self.epoch} ended: DRDY timeout; recovering"
        self._send_packet(client, TYPE_TEXT, text.encode("utf-8"), packet_number)
        self.epoch += 1
        if self.protocol == PROTOCOL_V3 and self.variant == VARIANT_A07:
            self._send_packet(client, TYPE_MVDD, self._mvdd(3), packet_number)
        text = f"I neuronic: epoch {self.epoch} started after re-initialization"
        self._send_packet(client, TYPE_TEXT, text.encode("utf-8"), packet_number)

    def _handle_command(self, client: socket.socket, command: str, started_at: float, packet_num: int) -> None:
        parts = command.strip().split()
        if not parts:
            return
        name = parts[0]

        def reply(text: str) -> None:
            self._send_packet(client, TYPE_TEXT, text.encode("utf-8"), packet_num)

        def send_stats() -> None:
            uptime_us = int((time.monotonic() - started_at) * 1_000_000)
            self._send_packet(client, TYPE_STATS, self._stats(uptime_us), packet_num)

        def send_regdump() -> None:
            if self.protocol == PROTOCOL_V1:
                payload = struct.pack("<IB", self.session_id, 24) + bytes(self._registers)
                self._send_packet(client, TYPE_REGDUMP, payload, packet_num)
                return
            for slot in self.slots:
                payload = encode_regdump_v3(self.session_id, self.epoch, slot, self._slot_registers(slot))
                self._send_packet(client, TYPE_REGDUMP, payload, packet_num)

        def send_mvdd(phase: int) -> None:
            # Only A0.7 runs the MVDD check (the A0.5 has no supervisor rails to report).
            if self.protocol == PROTOCOL_V3 and self.variant == VARIANT_A07:
                self._send_packet(client, TYPE_MVDD, self._mvdd(phase), packet_num)

        def budget_fits(sclk_hz: int, rate_sps: int) -> bool:
            # Before WAKE the firmware budgets for the largest stack (N = 3, 21 bytes).
            if self.awake:
                return read_budget_fits(len(self.slots), self.device_bytes, sclk_hz, rate_sps)
            return read_budget_fits(3, ADS1299_6_FRAME_BYTES, sclk_hz, rate_sps)

        # Replies, ordering and state rules follow firmware/PROTOCOL.md.
        if name == "HELLO" and len(parts) == 1:
            self._send_packet(client, TYPE_HELLO, self._hello(), packet_num)
            reply("OK HELLO")
        elif name == "WAKE" and len(parts) == 1:
            if self.awake:
                reply("ERR WAKE BUSY")
                return
            reply("I (1000) neuronic: simulated ESP-IDF log line during WAKE")
            time.sleep(self.wake_delay_s)
            self.awake = True
            send_mvdd(0)
            send_regdump()
            if self.protocol == PROTOCOL_V3:
                name_ = "A05" if self.variant == VARIANT_A05 else "A07"
                reply(f"OK WAKE {name_} N={len(self.slots)} SLOTS=0x{self.slot_bitmap:02X}")
            else:
                reply("OK WAKE")
        elif name == "MODE" and len(parts) == 2 and parts[1] in {"TEST", "SHORT", "NORMAL", "MVDD"}:
            if not self.awake or self.started:
                reply("ERR MODE BUSY")
                return
            self.mode = parts[1]
            self._set_mode_registers()
            reply("OK MODE")
        elif name == "START" and len(parts) == 1:
            if not self.awake or self.started:
                reply("ERR START BUSY")
                return
            self.session_id = self.next_session_id & 0xFFFFFFFF
            self.next_session_id = (self.next_session_id + 1) & 0xFFFFFFFF
            self.frames_read = self.frames_sent = self.queue_drops = 0
            self.late_reads = self.status_errors = 0
            self.epoch = self.reinits = self.drdy_timeouts = self.frames_discarded = 0
            self.mark_disagree = self.ref_faults = 0
            self.slot_counts = {name: [0, 0, 0] for name in self.slot_counts}
            self.session_flags &= SESSION_AVDD_LOW
            self._time_shift_us = 0
            # Like the firmware, the first SETTLE_FRAMES conversions are read and discarded.
            self._index_shift = SETTLE_FRAMES if self.protocol == PROTOCOL_V3 else 0
            self.frames_discarded = self._index_shift
            send_mvdd(1)
            self.started = True
            reply("OK START")
        elif name == "STOP" and len(parts) == 1:
            if not self.started:
                reply("ERR STOP BUSY")
                return
            self.started = False
            send_mvdd(2)
            send_stats()
            reply("OK STOP")
        elif name == "SLEEP" and len(parts) == 1:
            if self.started:  # the firmware stops the session first, as STOP does
                self.started = False
                send_mvdd(2)
                send_stats()
            self.awake = False
            reply("OK SLEEP")
        elif name == "REGDUMP" and len(parts) == 1:
            if not self.awake or self.started:
                reply("ERR REGDUMP BUSY")
                return
            send_regdump()
            reply("OK REGDUMP")
        elif name == "STATS" and len(parts) == 1:
            send_stats()
            reply("OK STATS")
        elif name == "RATE" and len(parts) == 2 and parts[1] in {"250", "500", "1000"} and self.protocol == PROTOCOL_V3:
            # Any other value fails the firmware parser and gets a bare ERR (below).
            if self.started:
                reply("ERR RATE BUSY")
                return
            rate = int(parts[1])
            if not budget_fits(self.sclk_hz, rate):
                reply("ERR RATE BUDGET")
                return
            self.rate_sps = rate
            self._set_mode_registers()
            reply("OK RATE")
        elif name == "SCLK" and len(parts) == 2 and parts[1].isdigit() and 0 < int(parts[1]) <= 0xFFFFFFFF:
            sclk_hz = int(parts[1])
            if sclk_hz > self.sclk_max_hz:
                reply("ERR SCLK RANGE")
                return
            if self.started:
                reply("ERR SCLK BUSY")
                return
            if not budget_fits(sclk_hz, self.rate_sps):
                reply("ERR SCLK BUDGET")
                return
            self.sclk_hz = sclk_hz
            reply("OK SCLK")
        else:
            reply("ERR")

    def _serve_client(self, client: socket.socket) -> None:
        client.settimeout(0.02)
        started_at = time.monotonic()
        input_buffer = bytearray()
        next_index = self.faults.initial_drdy_index
        next_batch = time.monotonic()
        packet_number = 1
        try:
            self._send_packet(client, TYPE_HELLO, self._hello(), 0)  # the firmware greets on connect
            while not self.stop_event.is_set():
                try:
                    incoming = client.recv(4096)
                    if not incoming:
                        break
                    input_buffer.extend(incoming)
                    while b"\n" in input_buffer:
                        line, _, rest = input_buffer.partition(b"\n")
                        input_buffer = bytearray(rest)
                        self._handle_command(client, line.decode("ascii"), started_at, packet_number)
                        packet_number += 1
                        if self.started:
                            next_batch = time.monotonic()
                except socket.timeout:
                    pass
                now = time.monotonic()
                if self.started and now >= next_batch:
                    batch = max(1, self.rate_sps // 10)
                    self._emit_data_batch(client, next_index, batch, packet_number, started_at)
                    packet_number += 1
                    next_index += batch
                    next_batch = now + 0.1
        except (OSError, ConnectionError) as exc:
            if not self.stop_event.is_set():
                self._server_error = exc
        finally:
            self.started = False
            try:
                client.close()
            except OSError:
                pass

    def _serve(self) -> None:
        self.ready.set()
        assert self.server is not None
        while not self.stop_event.is_set():
            try:
                client, _ = self.server.accept()
            except socket.timeout:
                continue
            except OSError as exc:
                if not self.stop_event.is_set():
                    self._server_error = exc
                break
            self._serve_client(client)

    def close(self) -> None:
        self.stop_event.set()
        if self.server:
            self.server.close()
        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=1.5)

    def __enter__(self) -> "FakeDevice":
        return self.start()

    def __exit__(self, *_: object) -> None:
        self.close()


