"""Command-line entry point for the Neuronic bench recorder."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
import sys
import threading

from .client import RecorderClient, control_command, packet_as_text
from .protocol import PROTOCOL_V1, PROTOCOL_V3, TYPE_HELLO, TYPE_REGDUMP, TYPE_STATS, TYPE_TEXT, VARIANT_A05, VARIANT_A07
from .session import DEFAULT_SESSIONS_DIR, REPO_ROOT, build_report
from .simulator import FakeDevice, FaultInjection
from .transport import SerialTransport, TcpTransport


def _connection_options(parser: argparse.ArgumentParser) -> None:
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--port", help="serial port, for example COM4 (921600 baud)")
    group.add_argument("--tcp", metavar="HOST:PORT", help="TCP device endpoint, for example 192.0.2.10:5299")


def _transport(args: argparse.Namespace):
    if args.port:
        return SerialTransport(args.port)
    host, separator, port = args.tcp.rpartition(":")
    if not separator or not host:
        raise ValueError("--tcp must be HOST:PORT")
    return TcpTransport(host.strip("[]"), int(port))


def _checked_out_dir(path: Path) -> Path:
    """Refuse output folders inside the repository but outside its ignored data/ folder."""
    resolved = path.resolve()
    if resolved.is_relative_to(REPO_ROOT) and not resolved.is_relative_to(REPO_ROOT / "data"):
        raise ValueError(
            f"--out {path} is inside the repository but outside data/; recordings must stay out of Git"
        )
    return resolved


def _faults(args: argparse.Namespace) -> FaultInjection:
    return FaultInjection(
        drop_every=args.drop_every,
        duplicate_every=args.duplicate_every,
        reorder_every=args.reorder_every,
        crc_every=args.crc_every,
        garbage_every=args.garbage_every,
        late_every=args.late_every,
        status_bad_every=args.status_bad_every,
        queue_recovered_every=args.queue_recovered_every,
        initial_drdy_index=args.initial_drdy_index,
        epoch_break_every=args.epoch_break_every,
        gpio2_low_every=args.gpio2_low_every,
        slot_mismatch_every=args.slot_mismatch_every,
        mark_disagree_every=args.mark_disagree_every,
        stalled_every=args.stalled_every,
        ref_fault_every=args.ref_fault_every,
        avdd_low=args.avdd_low,
    )


def _device(args: argparse.Namespace, port: int) -> FakeDevice:
    variant = VARIANT_A05 if args.variant == "A05" else VARIANT_A07
    return FakeDevice(
        port=port,
        faults=_faults(args),
        protocol=args.protocol,
        variant=variant,
        slot_bitmap=int(args.slots, 0),
    )


def _print_packet(packet) -> None:
    print(packet_as_text(packet))


def _plot(session_dir: Path) -> None:
    try:
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise RuntimeError("plot requires matplotlib; install it with `python -m pip install matplotlib`") from exc
    with (session_dir / "frames.csv").open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    metadata = json.loads((session_dir / "session.json").read_text(encoding="utf-8"))
    report = json.loads((session_dir / "report.json").read_text(encoding="utf-8"))
    # Channel columns follow the session's slot map: 8 for A0.5, 6 per A0.7 module.
    channels = [name for name in (rows[0].keys() if rows else []) if name.startswith("ch") and name.endswith("_code")]
    if not channels:
        channels = [f"ch{number}_code" for number in range(1, 9)]
    figure, axes = plt.subplots(
        len(channels) + 1, 1, figsize=(12, 2 + 1.4 * len(channels)), sharex=True, constrained_layout=True
    )
    gains = metadata.get("gain_per_channel") or [None] * len(channels)
    if rows:
        t0 = int(rows[0]["device_t_us"])
        times = [(int(row["device_t_us"]) - t0) / 1e6 for row in rows]
        for position, column in enumerate(channels):
            gain = (gains[position] if position < len(gains) else None) or 1
            values = [int(row[column]) * (9.0 / gain) / (1 << 24) * 1e6 for row in rows]
            axes[position].plot(times, values, linewidth=0.6)
            axes[position].set_ylabel(f"CH{column[2:-5]}\nµV")
    loss = report["loss"]
    timing = report["timing"]
    flagged = {name: count for name, count in loss.get("flag_counts", {}).items() if count}
    axes[-1].text(
        0.01,
        0.65,
        f"received={loss['received']} missing={loss['missing']} duplicates={loss['duplicates']} "
        f"out_of_order={loss['out_of_order']} epochs={len(loss.get('epochs', [])) or 1} "
        f"epoch-break skips={loss.get('epoch_break_skipped_indices', 0)}\n"
        f"flags={flagged}\ndevice Δt (µs)={timing['device_inter_frame_delta_us']}",
        transform=axes[-1].transAxes,
        va="top",
    )
    axes[-1].set_axis_off()
    axes[-2].set_xlabel("Device time from first frame (s)")
    figure.suptitle("Neuronic bench recording — raw channel codes converted for display")
    plt.show()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m neuronic_recorder")
    commands = parser.add_subparsers(dest="action", required=True)

    for name in ("hello", "wake", "regdump", "stats", "sleep"):
        command = commands.add_parser(name)
        _connection_options(command)
    mode = commands.add_parser("mode")
    mode.add_argument("mode", choices=("TEST", "SHORT", "NORMAL", "MVDD"))
    _connection_options(mode)
    sclk = commands.add_parser("sclk")
    sclk.add_argument("hz", type=int)
    _connection_options(sclk)
    rate = commands.add_parser("rate")
    rate.add_argument("sps", type=int, choices=(250, 500, 1000))
    _connection_options(rate)

    record = commands.add_parser("record")
    record.add_argument("--mode", default="TEST", choices=("TEST", "SHORT", "NORMAL", "MVDD"))
    record.add_argument("--duration", type=float, default=60.0)
    record.add_argument("--rate", type=int, choices=(250, 500, 1000), default=None)
    record.add_argument("--out", type=Path, default=DEFAULT_SESSIONS_DIR)
    _connection_options(record)

    report = commands.add_parser("report")
    report.add_argument("session_dir", type=Path)
    plot = commands.add_parser("plot")
    plot.add_argument("session_dir", type=Path)

    simulate = commands.add_parser("simulate")
    run_mode = simulate.add_mutually_exclusive_group(required=True)
    run_mode.add_argument("--tcp-listen", type=int, metavar="PORT")
    run_mode.add_argument("--loopback", action="store_true")
    simulate.add_argument("--duration", type=float, default=2.0, help="loopback recording duration")
    simulate.add_argument("--protocol", type=int, choices=(PROTOCOL_V1, PROTOCOL_V3), default=PROTOCOL_V3)
    simulate.add_argument("--variant", choices=("A07", "A05"), default="A07")
    simulate.add_argument("--slots", default="0x07", help="A0.7 slot bitmap, for example 0x01, 0x03, 0x05 or 0x07")
    simulate.add_argument("--avdd-low", action="store_true")
    simulate.add_argument("--out", type=Path, default=DEFAULT_SESSIONS_DIR)
    for flag in (
        "drop_every", "duplicate_every", "reorder_every", "crc_every", "garbage_every",
        "late_every", "status_bad_every", "queue_recovered_every", "epoch_break_every",
        "gpio2_low_every", "slot_mismatch_every", "mark_disagree_every", "stalled_every", "ref_fault_every",
    ):
        simulate.add_argument("--" + flag.replace("_", "-"), type=int, default=0)
    simulate.add_argument("--initial-drdy-index", type=int, default=0)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    print("BENCH ONLY — do not connect a person to this unqualified assembly.")
    try:
        if args.action in {"report", "plot"}:
            if args.action == "report":
                print(json.dumps(build_report(args.session_dir), indent=2, sort_keys=True))
            else:
                _plot(args.session_dir)
            return 0
        if args.action == "simulate":
            if args.loopback:
                with _device(args, 0) as device:
                    transport = TcpTransport("127.0.0.1", device.port)
                    client = RecorderClient(transport, _checked_out_dir(args.out))
                    try:
                        session_path = client.run_recording("TEST", args.duration)
                        print(f"Session saved to {session_path.resolve()}")
                    finally:
                        client.close()
                return 0

            stop_event = threading.Event()
            device = _device(args, args.tcp_listen).start()
            print(f"Fake device listening on {device.host}:{device.port}; press Ctrl+C to stop.")
            if args.tcp_listen == 0:
                print(f"PORT={device.port}")
            try:
                while True:
                    stop_event.wait(1)
                    if device._server_error:
                        raise RuntimeError(f"simulator failed: {device._server_error}")
            except KeyboardInterrupt:
                pass
            finally:
                device.close()
            return 0

        if args.action == "record":
            out_dir = _checked_out_dir(args.out)
        transport = _transport(args)
        if args.action == "record":
            client = RecorderClient(transport, out_dir)
            try:
                path = client.run_recording(args.mode, args.duration, rate=args.rate)
                print(f"Session saved to {path.resolve()}")
            finally:
                client.close()
            return 0

        commands = {
            "hello": ("HELLO", TYPE_HELLO),
            "wake": ("WAKE", TYPE_TEXT),
            "mode": (f"MODE {args.mode}", TYPE_TEXT),
            "regdump": ("REGDUMP", TYPE_REGDUMP),
            "stats": ("STATS", TYPE_STATS),
            "sleep": ("SLEEP", TYPE_TEXT),
            "sclk": (f"SCLK {args.hz}", TYPE_TEXT),
            "rate": (f"RATE {getattr(args, 'sps', 0)}", TYPE_TEXT),
        }
        command, _ = commands[args.action]
        for packet in control_command(transport, command):
            _print_packet(packet)
        return 0
    except (OSError, RuntimeError, TimeoutError, ValueError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
