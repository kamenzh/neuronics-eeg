"""Append-only session files and stream-derived loss/timing/signal reports.

Handles protocol v1 (A0.5, 8 channels) and v3 (A0.7 stacks of 1-3 ADS1299-6 modules, or
A0.5 as one 27-byte device). The report is always recomputed from stream.bin.
"""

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
    FLAG_NAMES,
    PROTOCOL_V1,
    TYPE_DATA,
    TYPE_MVDD,
    TYPE_REGDUMP,
    TYPE_STATS,
    VARIANT_A05,
    VARIANT_A07,
    VARIANT_NAMES,
    DataPacket,
    MvddReport,
    PacketParser,
    StatsV3,
    parse_data_packet,
    parse_mvdd,
    parse_regdump_full,
    parse_stats,
    session_flag_names,
)

GAIN_BY_CODE = {0: 1, 1: 2, 2: 4, 3: 6, 4: 8, 5: 12, 6: 24}
VREF_V = 4.5
NOMINAL_SPS = 250.0
NOMINAL_PERIOD_US = 1_000_000.0 / NOMINAL_SPS
ADC_FULL_SCALE = 1 << 23
ASSUMED_ADC_FCLK_HZ = 2_048_000.0
# CONFIG1 DR[2:0] -> (SPS, tCLK periods per conversion), SBAS499C Table 13 p.46.
RATE_BY_DR = {0b110: (250, 8192), 0b101: (500, 4096), 0b100: (1000, 2048)}
# Recordings go to the repository's ignored data/ folder whatever the working
# directory is. data/* in .gitignore is anchored at the repository root.
REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SESSIONS_DIR = REPO_ROOT / "data" / "sessions"
# MVDD (MUX = 011, gain 1): channels 1, 2, 5-8 read (AVDD + AVSS) / 2 and channels
# 3-4 read DVDD / 4 (SBAS499C 9.3.1.1.4 p.21). Nominal rails: AVDD 5.0 V, AVSS 0 V, DVDD 3.3 V.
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


def gains_from_registers(registers: bytes | None, channels: int = 8) -> list[int | None]:
    if registers is None or len(registers) != 24:
        return [None] * channels
    return [GAIN_BY_CODE.get((registers[5 + channel] >> 4) & 0x07) for channel in range(channels)]


def device_channels(variant: int) -> int:
    return 8 if variant == VARIANT_A05 else 6


def gains_for_layout(variant: int, slots: tuple[int, ...], registers_by_slot: dict[int, bytes]) -> list[int | None]:
    gains: list[int | None] = []
    for slot in slots:
        gains += gains_from_registers(registers_by_slot.get(slot), device_channels(variant))
    return gains


def _lsb(gains: list[int | None]) -> list[float | None]:
    return [None if gain is None else (2 * VREF_V / gain) / (1 << 24) for gain in gains]


def _layout(packet: DataPacket) -> tuple[int, int, int]:
    return packet.variant, packet.slot_bitmap, packet.device_bytes


def _layout_dict(packet: DataPacket) -> dict[str, Any]:
    return {
        "variant": VARIANT_NAMES.get(packet.variant, str(packet.variant)),
        "variant_code": packet.variant,
        "slot_bitmap": packet.slot_bitmap,
        "slots": list(packet.slots),
        "modules": len(packet.slots),
        "device_bytes": packet.device_bytes,
        "channels": list(packet.channel_numbers),
    }


def mvdd_as_dict(report: MvddReport) -> dict[str, Any]:
    return {
        "session_id": report.session_id,
        "epoch": report.epoch,
        "phase": report.phase_name,
        "frames_averaged": report.frames_averaged,
        "entries": [asdict(entry) for entry in report.entries],
    }


class SessionWriter:
    def __init__(
        self,
        out_root: Path,
        session_id: int,
        hello: dict[str, Any] | None,
        mode: str | None,
        regdumps: list[dict[str, Any]],
        command_log: list[dict[str, Any]],
        mvdd_reports: list[dict[str, Any]] | None = None,
    ) -> None:
        self.session_id = session_id
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
        self.path = out_root / f"{timestamp}_{session_id:08x}"
        self.path.mkdir(parents=True, exist_ok=False)
        self.stream = (self.path / "stream.bin").open("ab")
        self.frames_file = (self.path / "frames.csv").open("w", newline="", encoding="utf-8")
        self.frames = csv.writer(self.frames_file)
        self.layout: tuple[int, int, int] | None = None  # set by the first DATA packet
        self.stats_file = (self.path / "stats.csv").open("w", newline="", encoding="utf-8")
        self.stats = csv.writer(self.stats_file)
        self.stats.writerow(
            [
                "session_id", "uptime_us", "drdy_isr_count", "frames_read", "frames_sent",
                "queue_drops", "late_reads", "status_errors", "spi_errors", "tx_errors",
                "queue_depth", "queue_capacity", "battery_mv",
                "epoch", "reinits", "drdy_timeouts", "period_anomalies", "frames_discarded",
                "recovery_attempts_failed", "session_flags",
            ]
        )
        # The latest dump per slot before START is the configuration of record.
        self.registers_by_slot: dict[int, bytes] = {}
        for dump in regdumps:
            self.registers_by_slot[int(dump.get("slot", 1))] = bytes.fromhex(dump["registers_hex"])
        first_gains = gains_from_registers(self.registers_by_slot.get(1))
        self.metadata: dict[str, Any] = {
            "session_id": session_id,
            "hello": hello,
            "register_dumps": regdumps,
            "mvdd_reports": list(mvdd_reports or []),
            "mode": mode,
            "protocol_version": None,
            "stack": None,
            "channel_numbers": None,
            "gain_per_channel": first_gains,
            "vref_v": VREF_V,
            "lsb_v_per_code_per_channel": _lsb(first_gains),
            "sclk_hz": (hello or {}).get("sclk_hz"),
            "host_os": platform.platform(),
            "python": sys.version,
            "recorder_git_sha": _git_sha(),
            "recorder_worktree_dirty": _git_dirty(),
            "started_at_utc": None,
            "stopped_at_utc": None,
            "command_log": command_log,
            "other_session_data_packets": 0,
            "layout_mismatch_data_packets": 0,
            "bench_only": True,
        }
        self.write_metadata()

    def write_metadata(self) -> None:
        (self.path / "session.json").write_text(
            json.dumps(self.metadata, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )

    def write_raw(self, data: bytes) -> None:
        self.stream.write(data)

    def _update_gains(self) -> None:
        if self.layout is None:
            gains = gains_from_registers(self.registers_by_slot.get(1))
        else:
            variant, slot_bitmap, _ = self.layout
            slots = tuple(slot for slot in (1, 2, 3) if slot_bitmap & (1 << (slot - 1)))
            gains = gains_for_layout(variant, slots, self.registers_by_slot)
        self.metadata["gain_per_channel"] = gains
        self.metadata["lsb_v_per_code_per_channel"] = _lsb(gains)

    def _start_frames(self, packet: DataPacket) -> None:
        self.layout = _layout(packet)
        self.metadata["protocol_version"] = packet.version
        self.metadata["stack"] = _layout_dict(packet)
        self.metadata["channel_numbers"] = list(packet.channel_numbers)
        self.frames.writerow(
            ["drdy_index", "device_t_us", "host_arrival_ns", "flags", "status_hex", "epoch"]
            + [f"ch{number}_code" for number in packet.channel_numbers]
        )
        self._update_gains()
        self.write_metadata()

    def write_packet(
        self, packet_type: int, payload: bytes, host_arrival_ns: int, version: int = PROTOCOL_V1
    ) -> None:
        if packet_type == TYPE_DATA:
            packet = parse_data_packet(payload, version)
            if packet.session_id != self.session_id:
                # Kept verbatim in stream.bin and counted, but not mixed into frames.csv.
                self.metadata["other_session_data_packets"] += 1
                return
            if self.layout is None:
                self._start_frames(packet)
            elif _layout(packet) != self.layout:
                # The slot map is fixed at WAKE, so this cannot happen within one session;
                # if it does, the bytes stay in stream.bin and the report counts them.
                self.metadata["layout_mismatch_data_packets"] += 1
                return
            for frame in packet.frames:
                self.frames.writerow(
                    [
                        frame.drdy_index,
                        frame.device_t_us,
                        host_arrival_ns,
                        frame.flags,
                        b"".join(frame.statuses).hex(),
                        frame.epoch,
                    ]
                    + list(frame.codes)
                )
        elif packet_type == TYPE_STATS:
            # STATS before START carries ID 0 or the previous session's ID; stats.csv
            # keeps the session_id column, so every packet is written.
            stats = parse_stats(payload)
            extra: list[Any] = [""] * 7
            if isinstance(stats, StatsV3):
                extra = [
                    stats.epoch, stats.reinits, stats.drdy_timeouts, stats.period_anomalies,
                    stats.frames_discarded, stats.recovery_attempts_failed, stats.session_flags,
                ]
            self.stats.writerow(
                [
                    stats.session_id, stats.uptime_us, stats.drdy_isr_count, stats.frames_read,
                    stats.frames_sent, stats.queue_drops, stats.late_reads, stats.status_errors,
                    stats.spi_errors, stats.tx_errors, stats.queue_depth, stats.queue_capacity,
                    stats.battery_mv,
                ]
                + extra
            )
        elif packet_type == TYPE_REGDUMP:
            dump = parse_regdump_full(payload)
            self.registers_by_slot[dump.slot] = dump.registers
            self._update_gains()
            self.write_metadata()
        elif packet_type == TYPE_MVDD:
            self.metadata["mvdd_reports"].append(mvdd_as_dict(parse_mvdd(payload)))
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


def _ranges(offsets: set[int], origin: int, start: int = 0) -> list[dict[str, int]]:
    result: list[dict[str, int]] = []
    expected_offset = start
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


def _flag_counts(frames: list[Any]) -> dict[str, int]:
    return {name: sum(bool(frame.flags & bit) for frame in frames) for bit, name in FLAG_NAMES.items()}


def _mvdd_expected(variant: int, channel_in_device: int) -> float:
    if variant == VARIANT_A07:
        return (2.5, 2.5, 0.825, 0.825, 2.5, 2.5)[channel_in_device]
    return MVDD_EXPECTED_V[channel_in_device]


def _loss(
    frames: list[Any], session_stats: list[Any], other: int, mismatched: int
) -> tuple[dict, list[int]]:
    counters = [frame.drdy_index for frame in frames]
    v3_stats = [stats for stats in session_stats if isinstance(stats, StatsV3)]
    common = {
        "device_queue_drops": max((stats.queue_drops for stats in session_stats), default=None),
        # Settling frames at START and at every epoch start, plus each held frame dropped
        # at an epoch break, as counted by the firmware. Indices skipped at epoch breaks
        # beyond these were lost in transport or never read.
        "device_frames_discarded": max((stats.frames_discarded for stats in v3_stats), default=None),
        "other_session_data_frames": other,
        "layout_mismatch_frames": mismatched,
    }
    flag_counts = _flag_counts(frames)
    if not counters:
        return (
            {
                "first_drdy_index": None, "last_drdy_index": None, "expected": 0, "received": 0,
                "missing": 0, "duplicates": 0, "out_of_order": 0, "gap_ranges": [],
                "late": 0, "status_bad": 0, "queue_recovered": 0, "flag_counts": flag_counts,
                "epochs": [], "epoch_breaks": [], "epoch_break_skipped_indices": 0,
                **common,
            },
            [],
        )
    # Signed u32 distance from the first arrival, so u32 wrap and a reordered
    # first frame both resolve to the earliest DRDY index received.
    deltas = [((counter - counters[0] + 0x80000000) & 0xFFFFFFFF) - 0x80000000 for counter in counters]
    base = min(deltas)
    offsets = [delta - base for delta in deltas]
    origin = (counters[0] + base) & 0xFFFFFFFF
    unique_offsets = set(offsets)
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

    # DRDY indices continue across epochs. The frames between two epochs (the held frame
    # and the settling frames, firmware/A0_7_FIRMWARE.md) are discarded on purpose, so
    # they are reported as epoch-break skips, not as transport loss.
    by_epoch: dict[int, set[int]] = {}
    received_by_epoch: dict[int, int] = {}
    for frame, offset in zip(frames, offsets):
        by_epoch.setdefault(frame.epoch, set()).add(offset)
        received_by_epoch[frame.epoch] = received_by_epoch.get(frame.epoch, 0) + 1
    epochs: list[dict[str, Any]] = []
    epoch_breaks: list[dict[str, int]] = []
    gap_ranges: list[dict[str, int]] = []
    previous: tuple[int, int] | None = None
    for epoch in sorted(by_epoch):
        epoch_offsets = by_epoch[epoch]
        first, last = min(epoch_offsets), max(epoch_offsets)
        epoch_gaps = _ranges(epoch_offsets, origin, first)
        gap_ranges += epoch_gaps
        epochs.append(
            {
                "epoch": epoch,
                "first_drdy_index": (origin + first) & 0xFFFFFFFF,
                "last_drdy_index": (origin + last) & 0xFFFFFFFF,
                "expected": last - first + 1,
                "received": received_by_epoch[epoch],
                "missing": (last - first + 1) - len(epoch_offsets),
                "gap_ranges": epoch_gaps,
            }
        )
        if previous is not None:
            epoch_breaks.append(
                {
                    "from_epoch": previous[0],
                    "to_epoch": epoch,
                    "last_drdy_index_before": (origin + previous[1]) & 0xFFFFFFFF,
                    "first_drdy_index_after": (origin + first) & 0xFFFFFFFF,
                    "skipped_indices": max(0, first - previous[1] - 1),
                }
            )
        previous = (epoch, last)
    loss = {
        "first_drdy_index": origin,
        "last_drdy_index": (origin + max(unique_offsets)) & 0xFFFFFFFF,
        "expected": sum(entry["expected"] for entry in epochs),
        "received": len(counters),
        "missing": sum(entry["missing"] for entry in epochs),
        "duplicates": len(counters) - len(unique_offsets),
        "out_of_order": out_of_order,
        "gap_ranges": gap_ranges,
        "late": flag_counts["late"],
        "status_bad": flag_counts["status_bad"],
        "queue_recovered": flag_counts["queue_recovered"],
        "flag_counts": flag_counts,
        "epochs": epochs,
        "epoch_breaks": epoch_breaks,
        "epoch_break_skipped_indices": sum(entry["skipped_indices"] for entry in epoch_breaks),
        **common,
    }
    return loss, offsets


def build_report(session_dir: Path) -> dict[str, Any]:
    session_dir = Path(session_dir)
    metadata_path = session_dir / "session.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8")) if metadata_path.exists() else {}
    stream = (session_dir / "stream.bin").read_bytes()
    parser = PacketParser()
    packets = parser.feed(stream)
    data_packets: list[tuple[int, DataPacket]] = []
    all_stats: list[Any] = []
    regdumps: list[tuple[int, Any]] = []
    mvdd_reports: list[MvddReport] = []
    for position, packet in enumerate(packets):
        if packet.packet_type == TYPE_DATA:
            data_packets.append((position, parse_data_packet(packet.payload, packet.version)))
        elif packet.packet_type == TYPE_STATS:
            all_stats.append(parse_stats(packet.payload))
        elif packet.packet_type == TYPE_REGDUMP:
            regdumps.append((position, parse_regdump_full(packet.payload)))
        elif packet.packet_type == TYPE_MVDD:
            mvdd_reports.append(parse_mvdd(packet.payload))

    # The firmware creates a new session ID at START and its frame queue is FIFO, so
    # the recorded session is the one in the last DATA packet. STATS and REGDUMP sent
    # before START carry ID 0 or the previous session's ID.
    session_id: int | None = data_packets[-1][1].session_id if data_packets else None
    session_packets = [(position, data) for position, data in data_packets if data.session_id == session_id]
    layout_packet = session_packets[0][1] if session_packets else None
    layout = _layout(layout_packet) if layout_packet else None
    frames: list[Any] = [frame for _, data in session_packets if _layout(data) == layout for frame in data.frames]
    mismatched = sum(len(data.frames) for _, data in session_packets if _layout(data) != layout)
    other_session_frames = sum(len(data.frames) for _, data in data_packets if data.session_id != session_id)
    first_data_position = session_packets[0][0] if session_packets else None
    # The configuration is the last register dump per slot before the session's first DATA.
    registers_by_slot: dict[int, bytes] = {}
    for position, dump in regdumps:
        if first_data_position is None or position < first_data_position:
            registers_by_slot[dump.slot] = dump.registers
    if not registers_by_slot and regdumps:
        registers_by_slot[regdumps[-1][1].slot] = regdumps[-1][1].registers
    session_stats = [stats for stats in all_stats if stats.session_id == session_id]

    variant = layout_packet.variant if layout_packet else VARIANT_A05
    slots = layout_packet.slots if layout_packet else (1,)
    numbers = layout_packet.channel_numbers if layout_packet else tuple(range(1, 9))
    per_device = device_channels(variant)

    rows = _read_frames_csv(session_dir)
    loss, offsets = _loss(frames, session_stats, other_session_frames, mismatched)

    ordered_frames = [item for _, item in sorted(zip(offsets, frames), key=lambda pair: pair[0])]
    distinct: list[Any] = []
    seen: set[int] = set()
    for frame in ordered_frames:
        if frame.drdy_index not in seen:
            distinct.append(frame)
            seen.add(frame.drdy_index)

    first_registers = registers_by_slot.get(1)
    config1 = first_registers[1] if first_registers is not None else 0x96
    sps, tclk_per_sample = RATE_BY_DR.get(config1 & 0x07, (int(NOMINAL_SPS), 8192))
    period_us = 1_000_000.0 / sps
    # Device deltas within an epoch only: the recovery gap between epochs is not a period.
    dt_us = np.asarray(
        [float(b.device_t_us - a.device_t_us) for a, b in zip(distinct, distinct[1:]) if a.epoch == b.epoch],
        dtype=float,
    )
    outside = np.logical_or(dt_us < period_us * 0.9, dt_us > period_us * 1.1) if len(dt_us) else []
    timing: dict[str, Any] = {
        "nominal_sps": sps,
        "device_inter_frame_delta_us": _summary(dt_us),
        "device_inter_frame_outside_10_percent_fraction": (float(np.mean(outside)) if len(dt_us) else None),
    }
    # One output period is 8192/4096/2048 ADC clock cycles at 250/500/1000 SPS
    # (SBAS499C Table 13 p.46), so the device timestamps estimate the ADC clock frequency.
    in_band = dt_us[np.logical_not(outside)] if len(dt_us) else np.array([])
    timing["estimated_adc_fclk_hz"] = (
        float(tclk_per_sample * 1_000_000.0 / np.median(in_band)) if len(in_band) else None
    )
    timing["estimated_adc_fclk_note"] = (
        f"{tclk_per_sample} / median in-band device period within epochs; assumes P4 timer accuracy"
    )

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
        device_elapsed_us = np.asarray([frame.device_t_us - frames[0].device_t_us for frame in frames])
        timing["host_arrival_offset_free_latency_us"] = _summary(host_elapsed_us - device_elapsed_us)
        timing["host_arrival_timestamp_source"] = "frames.csv; relative to first frame, clocks are not synchronized"
    else:
        timing["host_arrival_offset_free_latency_us"] = None
        timing["host_arrival_timestamp_source"] = "unavailable from stream.bin; capture-side timestamps are required"

    if registers_by_slot:
        gains = gains_for_layout(variant, slots, registers_by_slot)
    else:
        gains = metadata.get("gain_per_channel") or [None] * len(numbers)
    mode_by_mux = {5: "TEST", 1: "SHORT", 0: "NORMAL", 3: "MVDD"}
    mode = (
        mode_by_mux.get(first_registers[5] & 0x07, metadata.get("mode"))
        if first_registers is not None
        else metadata.get("mode")
    )
    signal: list[dict[str, Any]] = []
    for position, number in enumerate(numbers):
        codes = np.asarray([frame.codes[position] for frame in distinct], dtype=float)
        gain = gains[position] if position < len(gains) else None
        entry: dict[str, Any] = {"channel": number, "gain": gain, "sample_count": len(codes)}
        if variant == VARIANT_A07:
            entry["slot"] = slots[position // per_device]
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
                entry["mvdd_expected_v"] = _mvdd_expected(variant, position % per_device)
                entry["mvdd_measured_v"] = float(np.mean(volts))
            if mode == "TEST":
                expected_amplitude_v = VREF_V / 2400.0
                entry["test_signal_peak_amplitude_mv"] = float((np.max(volts) - np.min(volts)) / 2 * 1000)
                entry["test_signal_expected_peak_amplitude_mv"] = expected_amplitude_v * 1000
                channel_times = np.asarray([frame.device_t_us for frame in distinct], dtype=float)
                entry["test_signal_frequency_hz"] = _square_frequency(channel_times, volts)
                entry["test_signal_assumed_fclk_hz"] = ASSUMED_ADC_FCLK_HZ
                entry["test_signal_expected_frequency_hz"] = ASSUMED_ADC_FCLK_HZ / (1 << 21)
        else:
            entry.update({"clipping_count": 0, "dc_mean_uv": None, "rms_ac_uv": None, "rms_noise_uv": None})
        signal.append(entry)

    last_stats = session_stats[-1] if session_stats else None
    device_session: dict[str, Any] | None = None
    if isinstance(last_stats, StatsV3):
        device_session = {
            "session_flags": session_flag_names(last_stats.session_flags),
            "session_flags_raw": last_stats.session_flags,
            "last_epoch": last_stats.epoch,
            "reinits": last_stats.reinits,
            "drdy_timeouts": last_stats.drdy_timeouts,
            "period_anomalies": last_stats.period_anomalies,
            "frames_discarded": last_stats.frames_discarded,
            "recovery_attempts_failed": last_stats.recovery_attempts_failed,
            "needs_review": bool(last_stats.session_flags & ~0x08) or last_stats.reinits > 0,
        }

    report: dict[str, Any] = {
        "bench_only": True,
        "session_id": session_id if session_id is not None else (metadata.get("hello") or {}).get("session_id"),
        "protocol_version": layout_packet.version if layout_packet else None,
        "stack": _layout_dict(layout_packet) if layout_packet else None,
        "packet_parser": {
            "crc_errors": parser.counters.crc_errors,
            "resyncs": parser.counters.resyncs,
            "bytes_discarded": parser.counters.bytes_discarded,
            "unknown_types": parser.counters.unknown_types,
        },
        "loss": loss,
        "device_last_stats": asdict(last_stats) if last_stats else None,
        "device_session": device_session,
        "mvdd": [mvdd_as_dict(entry) for entry in mvdd_reports],
        "timing": timing,
        "signal_summary": signal,
    }
    # Round-trip through JSON so the returned report equals the persisted one exactly.
    report = json.loads(json.dumps(report, sort_keys=True))
    (session_dir / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return report
