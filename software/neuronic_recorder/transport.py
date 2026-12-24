"""Serial and TCP transports with arrival-stamped reader threads."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import queue
import socket
import threading
import time
from typing import Protocol


@dataclass(frozen=True)
class ReceivedChunk:
    data: bytes
    monotonic_ns: int
    wall_time_utc: str


class Transport(Protocol):
    def send(self, data: bytes) -> None: ...

    def receive(self, timeout: float) -> ReceivedChunk: ...

    def close(self) -> None: ...


class _ReaderTransport:
    def __init__(self) -> None:
        # Bounded (16 MB at 4096 bytes each): a device that floods the computer is slowed down by the
        # connection and counts its own losses, instead of filling the memory of the computer.
        self._received: queue.Queue[ReceivedChunk | Exception] = queue.Queue(maxsize=4096)
        self._send_lock = threading.Lock()
        self._closed = threading.Event()
        self._reader = threading.Thread(target=self._read_loop, name="neuronic-transport-reader", daemon=True)

    def _read_bytes(self) -> bytes:
        raise NotImplementedError

    def _put(self, event: ReceivedChunk | Exception) -> None:
        while not self._closed.is_set():
            try:
                self._received.put(event, timeout=0.2)
                return
            except queue.Full:
                pass

    def _read_loop(self) -> None:
        try:
            while not self._closed.is_set():
                data = self._read_bytes()
                if not data:
                    continue
                self._put(
                    ReceivedChunk(
                        data=data,
                        monotonic_ns=time.monotonic_ns(),
                        wall_time_utc=datetime.now(timezone.utc).isoformat(),
                    )
                )
        except Exception as exc:
            if not self._closed.is_set():
                self._put(exc)

    def receive(self, timeout: float) -> ReceivedChunk:
        try:
            event = self._received.get(timeout=timeout)
        except queue.Empty as exc:
            raise TimeoutError("timed out waiting for device data") from exc
        if isinstance(event, Exception):
            raise ConnectionError(f"transport reader failed: {event}") from event
        return event

    def close(self) -> None:
        self._closed.set()
        self._close_io()
        if self._reader.is_alive():
            self._reader.join(timeout=1.0)

    def _close_io(self) -> None:
        raise NotImplementedError


class TcpTransport(_ReaderTransport):
    def __init__(self, host: str, port: int, connect_timeout: float = 5.0) -> None:
        super().__init__()
        self._socket = socket.create_connection((host, port), timeout=connect_timeout)
        self._socket.settimeout(0.1)
        self._reader.start()

    def _read_bytes(self) -> bytes:
        try:
            data = self._socket.recv(4096)
        except socket.timeout:
            return b""
        if not data:
            raise ConnectionError("TCP peer closed the connection")
        return data

    def send(self, data: bytes) -> None:
        with self._send_lock:
            self._socket.sendall(data)

    def _close_io(self) -> None:
        try:
            self._socket.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        self._socket.close()


class SerialTransport(_ReaderTransport):
    def __init__(self, port: str, baudrate: int = 921600) -> None:
        super().__init__()
        try:
            import serial
        except ImportError as exc:
            raise RuntimeError("pyserial is required for serial transport; install software/requirements.txt") from exc
        self._serial = serial.Serial()
        self._serial.port = port
        self._serial.baudrate = baudrate
        self._serial.timeout = 0.1
        self._serial.write_timeout = 2.0
        # Deassert DTR and RTS before opening so the board's USB-UART auto-reset /
        # boot-strap transistors are not pulsed when the port opens.
        self._serial.dtr = False
        self._serial.rts = False
        self._serial.open()
        self._reader.start()

    def _read_bytes(self) -> bytes:
        return self._serial.read(4096)

    def send(self, data: bytes) -> None:
        with self._send_lock:
            self._serial.write(data)

    def _close_io(self) -> None:
        self._serial.close()
