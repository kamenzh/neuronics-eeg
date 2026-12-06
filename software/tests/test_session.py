import csv
import json
from pathlib import Path

from neuronic_recorder.protocol import Frame, TYPE_DATA, encode_frame, encode_packet
from neuronic_recorder.session import build_report


def _frame(index, time_us, code=0):
    return Frame(index, time_us, 0, b"\xC0\x00\x00", (code,) * 8)


def _write_session(path: Path, counters: list[int]) -> None:
    path.mkdir()
    metadata = {
        "gain_per_channel": [12] * 8,
        "hello": {},
        "mode": "SHORT",
    }
    (path / "session.json").write_text(json.dumps(metadata), encoding="utf-8")
    frames = [_frame(index, position * 4000) for position, index in enumerate(counters)]
    payload = len(counters).to_bytes(4, "little") + bytes((len(frames), 0))
    payload += b"".join(encode_frame(frame) for frame in frames)
    (path / "stream.bin").write_bytes(encode_packet(TYPE_DATA, payload))
    with (path / "frames.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["drdy_index", "device_t_us", "host_arrival_ns", "flags", "status_hex"] + [f"ch{i}_code" for i in range(1, 9)])
        for position, frame in enumerate(frames):
            writer.writerow([frame.drdy_index, frame.device_t_us, 1_000_000_000 + position * 4_000_000, frame.flags, frame.status.hex(), *frame.codes])


def test_loss_accounting_handles_counter_wrap_duplicates_and_reordering(tmp_path):
    session = tmp_path / "session"
    _write_session(session, [0xFFFFFFFE, 0xFFFFFFFF, 2, 0, 0])

    report = build_report(session)
    loss = report["loss"]
    assert loss["expected"] == 5
    assert loss["received"] == 5
    assert loss["missing"] == 1
    assert loss["duplicates"] == 1
    assert loss["out_of_order"] == 1
    assert loss["gap_ranges"] == [{"first": 1, "last": 1}]


def test_report_is_recomputed_from_raw_stream_and_arrival_sidecar(tmp_path):
    session = tmp_path / "session"
    _write_session(session, [5, 6, 7, 8])
    live = build_report(session)
    persisted = json.loads((session / "report.json").read_text(encoding="utf-8"))
    assert persisted == live
    assert live["timing"]["device_inter_frame_delta_us"]["mean"] == 4000.0
    assert live["timing"]["host_arrival_offset_free_latency_us"]["mean"] == 0.0
