"""Append-only session files and stream-derived loss/timing/signal reports."""

from __future__ import annotations

import csv
from dataclasses import asdict
from datetime import datetime, timezone
import json
import platform
from pathlib import Path
import subprocess
import sys
from typing import Any

import numpy as np

from .protocol import (
    FLAG_LATE,
    FLAG_QUEUE_RECOVERED,
    FLAG_STATUS_BAD,
    TYPE_DATA,
    TYPE_REGDUMP,
    TYPE_STATS,
    PacketParser,
    parse_data,
    parse_regdump,
    parse_stats,
)

GAIN_BY_CODE = {0: 1, 1: 2, 2: 4, 3: 6, 4: 8, 5: 12, 6: 24}
VREF_V = 4.5
NOMINAL_SPS = 250.0
NOMINAL_PERIOD_US = 1_000_000.0 / NOMINAL_SPS
ADC_FULL_SCALE = 1 << 23
ASSUMED_ADC_FCLK_HZ = 2_048_000.0
# Recordings go to the repository's ignored data/ folder whatever the working
# directory is. data/* in .gitignore is anchored at the repository root.
REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SESSIONS_DIR = REPO_ROOT / "data" / "sessions"
# MVDD (MUX = 011, gain 1): channels 1, 2, 5-8 read (AVDD + AVSS) / 2 and channels
# 3-4 read DVDD / 4 (SBAS499C). Nominal rails: AVDD 5.0 V, AVSS 0 V, DVDD 3.3 V.
MVDD_EXPECTED_V = (2.5, 2.5, 0.825, 0.825, 2.5, 2.5, 2.5, 2.5)


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _git_sha() -> str:
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
            timeout=2,
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return "unavailable"


def _git_dirty() -> bool | None:
    try:
        result = subprocess.run(
            ["git", "status", "--porcelain"],
            check=True,
            capture_output=True,
            text=True,
            timeout=2,
        )
        return bool(result.stdout.strip())
    except (OSError, subprocess.SubprocessError):
        return None


def gains_from_registers(registers: bytes | None) -> list[int | None]:
    if registers is None or len(registers) != 24:
        return [None] * 8
    return [GAIN_BY_CODE.get((registers[5 + channel] >> 4) & 0x07) for channel in range(8)]


class SessionWriter:
    def __init__(
        self,
        out_root: Path,
        session_id: int,
        hello: dict[str, Any] | None,
        mode: str | None,
        regdumps: list[dict[str, Any]],
        command_log: list[dict[str, Any]],
    ) -> None:
        self.session_id = session_id
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
        self.path = out_root / f"{timestamp}_{session_id:08x}"
        self.path.mkdir(parents=True, exist_ok=False)
        self.stream = (self.path / "stream.bin").open("ab")
        self.frames_file = (self.path / "frames.csv").open("w", newline="", encoding="utf-8")
        self.frames = csv.writer(self.frames_file)
        self.frames.writerow(
            ["drdy_index", "device_t_us", "host_arrival_ns", "flags", "status_hex"]
            + [f"ch{i}_code" for i in range(1, 9)]
        )
        self.stats_file = (self.path / "stats.csv").open("w", newline="", encoding="utf-8")
        self.stats = csv.writer(self.stats_file)
        self.stats.writerow(
            [
                "session_id", "uptime_us", "drdy_isr_count", "frames_read", "frames_sent",
                "queue_drops", "late_reads", "status_errors", "spi_errors", "tx_errors",
                "queue_depth", "queue_capacity", "battery_mv",
            ]
        )
        first_registers = bytes.fromhex(regdumps[-1]["registers_hex"]) if regdumps else None
        gains = gains_from_registers(first_registers)
        self.metadata: dict[str, Any] = {
            "session_id": session_id,
            "hello": hello,
            "register_dumps": regdumps,
            "mode": mode,
            "gain_per_channel": gains,
            "vref_v": VREF_V,
            "lsb_v_per_code_per_channel": [
                None if gain is None else (2 * VREF_V / gain) / (1 << 24) for gain in gains
            ],
            "sclk_hz": (hello or {}).get("sclk_hz"),
            "host_os": platform.platform(),
            "python": sys.version,
            "recorder_git_sha": _git_sha(),
            "recorder_worktree_dirty": _git_dirty(),
            "started_at_utc": None,
            "stopped_at_utc": None,
            "command_log": command_log,
            "other_session_data_packets": 0,
            "bench_only": True,
        }
        self.write_metadata()

    def write_metadata(self) -> None:
        (self.path / "session.json").write_text(
            json.dumps(self.metadata, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )

    def write_raw(self, data: bytes) -> None:
        self.stream.write(data)

    def write_packet(self, packet_type: int, payload: bytes, host_arrival_ns: int) -> None:
        if packet_type == TYPE_DATA:
            packet_session_id, frames = parse_data(payload)
            if packet_session_id != self.session_id:
                # Kept verbatim in stream.bin and counted, but not mixed into frames.csv.
                self.metadata["other_session_data_packets"] += 1
                return
            for frame in frames:
                self.frames.writerow(
                    [frame.drdy_index, frame.device_t_us, host_arrival_ns, frame.flags, frame.status.hex()]
                    + list(frame.codes)
                )
        elif packet_type == TYPE_STATS:
            # STATS before START carries ID 0 or the previous session's ID; stats.csv
            # keeps the session_id column, so every packet is written.
            stats = parse_stats(payload)
            self.stats.writerow(
                [
                    stats.session_id, stats.uptime_us, stats.drdy_isr_count, stats.frames_read,
                    stats.frames_sent, stats.queue_drops, stats.late_reads, stats.status_errors,
                    stats.spi_errors, stats.tx_errors, stats.queue_depth, stats.queue_capacity,
                    stats.battery_mv,
                ]
            )
        elif packet_type == TYPE_REGDUMP:
            _, registers = parse_regdump(payload)
            self.metadata["gain_per_channel"] = gains_from_registers(registers)
            self.metadata["lsb_v_per_code_per_channel"] = [
                None if gain is None else (2 * VREF_V / gain) / (1 << 24)
                for gain in self.metadata["gain_per_channel"]
            ]
            self.write_metadata()

    def close(self) -> None:
        self.stream.flush()
        self.stream.close()
        self.frames_file.flush()
        self.frames_file.close()
        self.stats_file.flush()
        self.stats_file.close()
        self.write_metadata()


def _read_frames_csv(path: Path) -> list[dict[str, str]]:
    frames_path = path / "frames.csv"
    if not frames_path.exists():
        return []
    with frames_path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _ranges(offsets: set[int], origin: int) -> list[dict[str, int]]:
    result: list[dict[str, int]] = []
    expected_offset = 0
    for offset in sorted(offsets):
        if offset > expected_offset:
            result.append(
                {
                    "first": (origin + expected_offset) & 0xFFFFFFFF,
                    "last": (origin + offset - 1) & 0xFFFFFFFF,
                }
            )
        expected_offset = offset + 1
    return result


def _summary(values: list[float] | np.ndarray) -> dict[str, float] | None:
    array = np.asarray(values, dtype=float)
    if not len(array):
        return None
    return {
        "mean": float(np.mean(array)),
        "std": float(np.std(array)),
        "min": float(np.min(array)),
        "max": float(np.max(array)),
    }


def _square_frequency(times_us: np.ndarray, values: np.ndarray) -> float | None:
    if len(values) < 3 or len(times_us) != len(values):
        return None
    threshold = float((np.max(values) + np.min(values)) / 2)
    crossings: list[float] = []
    for i in range(1, len(values)):
        if values[i - 1] < threshold <= values[i]:
            crossings.append(float(times_us[i]))
    if len(crossings) < 2:
        return None
    periods = np.diff(crossings)
    periods = periods[periods > 0]
    return None if not len(periods) else float(1_000_000.0 / np.mean(periods))


def build_report(session_dir: Path) -> dict[str, Any]:
    session_dir = Path(session_dir)
    metadata_path = session_dir / "session.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8")) if metadata_path.exists() else {}
    stream = (session_dir / "stream.bin").read_bytes()
    parser = PacketParser()
    packets = parser.feed(stream)
    data_packets: list[tuple[int, int, list[Any]]] = []
    all_stats: list[Any] = []
    regdumps: list[tuple[int, bytes]] = []
    for position, packet in enumerate(packets):
        if packet.packet_type == TYPE_DATA:
            packet_session_id, packet_frames = parse_data(packet.payload)
            data_packets.append((position, packet_session_id, packet_frames))
        elif packet.packet_type == TYPE_STATS:
            all_stats.append(parse_stats(packet.payload))
        elif packet.packet_type == TYPE_REGDUMP:
            regdumps.append((position, parse_regdump(packet.payload)[1]))

    # The firmware creates a new session ID at START and its frame queue is FIFO, so
    # the recorded session is the one in the last DATA packet. STATS and REGDUMP sent
    # before START carry ID 0 or the previous session's ID.
    session_id: int | None = data_packets[-1][1] if data_packets else None
    frames: list[tuple[int, Any]] = [
        (packet_session_id, frame)
        for _, packet_session_id, packet_frames in data_packets
        if packet_session_id == session_id
        for frame in packet_frames
    ]
    other_session_frames = sum(
        len(packet_frames) for _, packet_session_id, packet_frames in data_packets if packet_session_id != session_id
    )
    first_data_position = next(
        (position for position, packet_session_id, _ in data_packets if packet_session_id == session_id), None
    )
    # The configuration is the last register dump before the session's first DATA.
    dumps_before_data = [
        registers for position, registers in regdumps if first_data_position is None or position < first_data_position
    ]
    stream_registers: bytes | None = (
        dumps_before_data[-1] if dumps_before_data else (regdumps[-1][1] if regdumps else None)
    )
    session_stats = [stats for stats in all_stats if stats.session_id == session_id]
    stats_queue_drops = [stats.queue_drops for stats in session_stats]

    rows = _read_frames_csv(session_dir)
    counters = [frame.drdy_index for _, frame in frames]
    offsets: list[int] = []
    if counters:
        # Signed u32 distance from the first arrival, so u32 wrap and a reordered
        # first frame both resolve to the earliest DRDY index received.
        deltas = [((counter - counters[0] + 0x80000000) & 0xFFFFFFFF) - 0x80000000 for counter in counters]
        base = min(deltas)
        offsets = [delta - base for delta in deltas]
        origin = (counters[0] + base) & 0xFFFFFFFF
        unique_offsets = set(offsets)
        expected = max(unique_offsets) + 1
        gap_ranges = _ranges(unique_offsets, origin)
        previous_max = -1
        out_of_order = 0
        seen_offsets: set[int] = set()
        for offset in offsets:
            if offset in seen_offsets:
                continue
            if offset < previous_max:
                out_of_order += 1
            seen_offsets.add(offset)
            previous_max = max(previous_max, offset)
        loss = {
            "first_drdy_index": origin,
            "last_drdy_index": (origin + expected - 1) & 0xFFFFFFFF,
            "expected": expected,
            "received": len(counters),
            "missing": expected - len(unique_offsets),
            "duplicates": len(counters) - len(unique_offsets),
            "out_of_order": out_of_order,
            "gap_ranges": gap_ranges,
            "late": sum(bool(frame.flags & FLAG_LATE) for _, frame in frames),
            "status_bad": sum(bool(frame.flags & FLAG_STATUS_BAD) for _, frame in frames),
            "queue_recovered": sum(bool(frame.flags & FLAG_QUEUE_RECOVERED) for _, frame in frames),
            "device_queue_drops": max(stats_queue_drops, default=None),
            "other_session_data_frames": other_session_frames,
        }
    else:
        loss = {
            "first_drdy_index": None, "last_drdy_index": None, "expected": 0, "received": 0,
            "missing": 0, "duplicates": 0, "out_of_order": 0, "gap_ranges": [],
            "late": 0, "status_bad": 0, "queue_recovered": 0,
            "device_queue_drops": max(stats_queue_drops, default=None),
            "other_session_data_frames": other_session_frames,
        }

    ordered_frames = [
        item
        for _, item in sorted(
            zip(offsets, [frame for _, frame in frames]), key=lambda pair: pair[0]
        )
    ]
    distinct: list[Any] = []
    seen: set[int] = set()
    for frame in ordered_frames:
        if frame.drdy_index not in seen:
            distinct.append(frame)
            seen.add(frame.drdy_index)
    dt_us = np.diff([frame.device_t_us for frame in distinct]).astype(float) if len(distinct) > 1 else np.array([])
    outside = np.logical_or(dt_us < NOMINAL_PERIOD_US * 0.9, dt_us > NOMINAL_PERIOD_US * 1.1) if len(dt_us) else []
    timing: dict[str, Any] = {
        "device_inter_frame_delta_us": _summary(dt_us),
        "device_inter_frame_outside_10_percent_fraction": (
            float(np.mean(outside)) if len(dt_us) else None
        ),
    }
    # At 250 SPS (CONFIG1 DR = 110) one output period is 8192 ADC clock cycles, so the
    # device timestamps give an estimate of the internal oscillator frequency.
    in_band = dt_us[np.logical_not(outside)] if len(dt_us) else np.array([])
    timing["estimated_adc_fclk_hz"] = float(8192 * 1_000_000.0 / np.median(in_band)) if len(in_band) else None
    timing["estimated_adc_fclk_note"] = "8192 / median in-band device period; assumes 250 SPS and P4 timer accuracy"

    arrivals: list[int] = []
    if len(rows) == len(frames):
        try:
            arrivals = [int(row["host_arrival_ns"]) for row in rows]
        except (KeyError, ValueError):
            arrivals = []
    elif rows:
        raise ValueError("frames.csv row count does not match DATA frames in stream.bin")
    if len(arrivals) == len(frames) and frames:
        # Without a shared device/host clock, only offset-free arrival delay is measurable.
        host_elapsed_us = (np.asarray(arrivals, dtype=np.int64) - arrivals[0]) / 1000.0
        device_elapsed_us = np.asarray([frame.device_t_us - frames[0][1].device_t_us for _, frame in frames])
        timing["host_arrival_offset_free_latency_us"] = _summary(host_elapsed_us - device_elapsed_us)
        timing["host_arrival_timestamp_source"] = "frames.csv; relative to first frame, clocks are not synchronized"
    else:
        timing["host_arrival_offset_free_latency_us"] = None
        timing["host_arrival_timestamp_source"] = "unavailable from stream.bin; capture-side timestamps are required"

    gains = gains_from_registers(stream_registers) if stream_registers is not None else metadata.get(
        "gain_per_channel", [None] * 8
    )
    mode_by_mux = {5: "TEST", 1: "SHORT", 0: "NORMAL", 3: "MVDD"}
    mode = (
        mode_by_mux.get(stream_registers[5] & 0x07, metadata.get("mode"))
        if stream_registers is not None
        else metadata.get("mode")
    )
    signal: list[dict[str, Any]] = []
    for channel in range(8):
        codes = np.asarray([frame.codes[channel] for frame in distinct], dtype=float)
        gain = gains[channel] if channel < len(gains) else None
        entry: dict[str, Any] = {"channel": channel + 1, "gain": gain, "sample_count": len(codes)}
        if gain and len(codes):
            volts = codes * (2 * VREF_V / gain) / (1 << 24)
            centered = volts - np.mean(volts)
            entry.update(
                {
                    "clipping_count": int(np.count_nonzero(np.abs(codes) >= ADC_FULL_SCALE - 16)),
                    "dc_mean_uv": float(np.mean(volts) * 1_000_000),
                    "rms_ac_uv": float(np.sqrt(np.mean(centered**2)) * 1_000_000),
                    # In TEST mode the AC content is the square wave, not noise.
                    "rms_noise_uv": None if mode == "TEST" else float(np.sqrt(np.mean(centered**2)) * 1_000_000),
                }
            )
            if mode == "MVDD":
                entry["mvdd_expected_v"] = MVDD_EXPECTED_V[channel]
                entry["mvdd_measured_v"] = float(np.mean(volts))
            if mode == "TEST":
                expected_amplitude_v = VREF_V / 2400.0
                entry["test_signal_peak_amplitude_mv"] = float(
                    (np.max(volts) - np.min(volts)) / 2 * 1000
                )
                entry["test_signal_expected_peak_amplitude_mv"] = expected_amplitude_v * 1000
                channel_times = np.asarray([frame.device_t_us for frame in distinct], dtype=float)
                channel_volts = np.asarray(
                    [
                        frame.codes[channel] * (2 * VREF_V / gain) / (1 << 24)
                        for frame in distinct
                    ],
                    dtype=float,
                )
                entry["test_signal_frequency_hz"] = _square_frequency(channel_times, channel_volts)
                entry["test_signal_assumed_fclk_hz"] = ASSUMED_ADC_FCLK_HZ
                entry["test_signal_expected_frequency_hz"] = ASSUMED_ADC_FCLK_HZ / (1 << 21)
        else:
            entry.update({"clipping_count": 0, "dc_mean_uv": None, "rms_ac_uv": None, "rms_noise_uv": None})
        signal.append(entry)

    report: dict[str, Any] = {
        "bench_only": True,
        "session_id": session_id if session_id is not None else (metadata.get("hello") or {}).get("session_id"),
        "packet_parser": {
            "crc_errors": parser.counters.crc_errors,
            "resyncs": parser.counters.resyncs,
            "bytes_discarded": parser.counters.bytes_discarded,
            "unknown_types": parser.counters.unknown_types,
        },
        "loss": loss,
        "device_last_stats": asdict(session_stats[-1]) if session_stats else None,
        "timing": timing,
        "signal_summary": signal,
    }
    (session_dir / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return report
