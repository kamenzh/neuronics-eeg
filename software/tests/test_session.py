import csv
import json
from pathlib import Path

from neuronic_recorder.protocol import (
    TYPE_DATA,
    TYPE_REGDUMP,
    TYPE_STATS,
    Frame,
    Stats,
    encode_frame,
    encode_packet,
    encode_stats,
)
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


def test_reordered_first_frame_does_not_inflate_the_expected_count(tmp_path):
    session = tmp_path / "session"
    _write_session(session, [5, 4, 6])

    loss = build_report(session)["loss"]
    assert loss["first_drdy_index"] == 4
    assert loss["last_drdy_index"] == 6
    assert loss["expected"] == 3
    assert loss["missing"] == 0
    assert loss["out_of_order"] == 1


def _stats_packet(session_id, queue_drops):
    stats = Stats(session_id, 0, 0, 0, 0, queue_drops, 0, 0, 0, 0, 0, 512, -1)
    return encode_packet(TYPE_STATS, encode_stats(stats))


def _data_packet(session_id, indexes, code):
    frames = [Frame(index, position * 4000, 0, b"\xC0\x00\x00", (code,) * 8) for position, index in enumerate(indexes)]
    payload = session_id.to_bytes(4, "little") + bytes((len(frames), 0))
    return encode_packet(TYPE_DATA, payload + b"".join(encode_frame(frame) for frame in frames))


def test_report_follows_the_start_session_not_pre_start_or_leftover_ids(tmp_path):
    session = tmp_path / "session"
    session.mkdir()
    registers = bytearray(24)
    registers[0:4] = bytes((0x3E, 0x96, 0xC0, 0xE8))
    registers[5:13] = bytes([0x03] * 8)  # MVDD, gain 1
    mvdd_code = round(2.5 / (9.0 / (1 << 24)))
    stream = (
        encode_packet(TYPE_REGDUMP, (0).to_bytes(4, "little") + bytes([24]) + bytes(registers))
        + _stats_packet(0x11111111, 7)  # previous session, sent before START
        + _data_packet(0x11111111, [40, 41], 0)  # frames left over from that session
        + _data_packet(0x22222222, [1, 2, 3], mvdd_code)
        + _stats_packet(0x22222222, 2)
    )
    (session / "stream.bin").write_bytes(stream)

    report = build_report(session)
    assert report["session_id"] == 0x22222222
    assert report["loss"]["received"] == 3
    assert report["loss"]["other_session_data_frames"] == 2
    assert report["loss"]["device_queue_drops"] == 2
    assert report["device_last_stats"]["session_id"] == 0x22222222
    channel_1, channel_3 = report["signal_summary"][0], report["signal_summary"][2]
    assert channel_1["gain"] == 1
    assert channel_1["mvdd_expected_v"] == 2.5
    assert abs(channel_1["mvdd_measured_v"] - 2.5) < 1e-3
    assert channel_3["mvdd_expected_v"] == 0.825
