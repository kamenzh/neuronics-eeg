"""Deterministic TCP fake device for bench-recorder development and tests."""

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
    FLAG_LATE,
    FLAG_QUEUE_RECOVERED,
    FLAG_STATUS_BAD,
    TYPE_DATA,
    TYPE_HELLO,
    TYPE_REGDUMP,
    TYPE_STATS,
    TYPE_TEXT,
    Frame,
    Stats,
    encode_frame,
    encode_packet,
    encode_stats,
)

DEFAULT_SESSION_ID = 0x4E455552
DEVICE_CLOCK_HZ = 2_048_000
TEST_PEAK_V = 4.5 / 2400.0
DEVICE_SPS = 250
# MVDD levels for nominal rails (AVDD 5.0 V, AVSS 0 V, DVDD 3.3 V); see session.MVDD_EXPECTED_V.
MVDD_LEVELS_V = (2.5, 2.5, 0.825, 0.825, 2.5, 2.5, 2.5, 2.5)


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


class FakeDevice:
    def __init__(
        self,
        host: str = "127.0.0.1",
        port: int = 5299,
        faults: FaultInjection | None = None,
        session_id: int = DEFAULT_SESSION_ID,
        wake_delay_s: float = 0.2,
    ) -> None:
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
        self.started = False
        self.frames_read = 0
        self.frames_sent = 0
        self.queue_drops = 0
        self.late_reads = 0
        self.status_errors = 0
        self._registers = bytearray(24)
        self._set_mode_registers()
        self._server_error: BaseException | None = None

    def _set_mode_registers(self) -> None:
        self._registers[:] = bytes(24)
        self._registers[0] = 0x3E
        self._registers[1] = 0x96
        self._registers[2] = 0xD0 if self.mode == "TEST" else 0xC0
        self._registers[3] = 0xE8
        channel = {"TEST": 0x55, "SHORT": 0x51, "NORMAL": 0x50, "MVDD": 0x03}[self.mode]
        self._registers[5:13] = bytes([channel] * 8)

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
        encoded = bytearray(encode_packet(packet_type, payload))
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
        return json.dumps(
            {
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
            },
            separators=(",", ":"),
        ).encode("utf-8")

    def _stats(self, uptime_us: int) -> bytes:
        return encode_stats(
            Stats(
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
        )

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
            payload = struct.pack("<IB", self.session_id, 24) + bytes(self._registers)
            self._send_packet(client, TYPE_REGDUMP, payload, packet_num)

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
            send_regdump()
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
            self.started = True
            reply("OK START")
        elif name == "STOP" and len(parts) == 1:
            if not self.started:
                reply("ERR STOP BUSY")
                return
            self.started = False
            send_stats()
            reply("OK STOP")
        elif name == "SLEEP" and len(parts) == 1:
            if self.started:
                self.started = False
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
        elif name == "SCLK" and len(parts) == 2 and parts[1].isdigit() and 0 < int(parts[1]) <= 4_000_000:
            if self.started:
                reply("ERR SCLK BUSY")
                return
            self.sclk_hz = int(parts[1])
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
                    self._emit_data_batch(client, next_index, 25, packet_number, started_at)
                    packet_number += 1
                    next_index += 25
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


