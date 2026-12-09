import json
from pathlib import Path

from neuronic_recorder.client import RecorderClient
from neuronic_recorder.session import build_report
from neuronic_recorder.simulator import FakeDevice, FaultInjection
from neuronic_recorder.transport import TcpTransport


def test_tcp_simulator_record_preserves_stream_and_report_recomputes(tmp_path):
    faults = FaultInjection(
        drop_every=13,
        duplicate_every=17,
        reorder_every=19,
        crc_every=3,
        garbage_every=4,
        late_every=9,
        status_bad_every=23,
        queue_recovered_every=29,
        initial_drdy_index=0xFFFFFFD0,
    )
    with FakeDevice(port=0, faults=faults) as device:
        client = RecorderClient(TcpTransport("127.0.0.1", device.port), tmp_path / "sessions")
        try:
            session_dir = client.run_recording("TEST", 0.35)
        finally:
            client.close()

        assert (session_dir / "stream.bin").read_bytes() == bytes(device.sent_bytes)
        live_report = json.loads((session_dir / "report.json").read_text(encoding="utf-8"))
        assert build_report(session_dir) == live_report
        metadata_path = session_dir / "session.json"
        metadata = metadata_path.read_bytes()
        metadata_path.unlink()
        assert build_report(session_dir) == live_report
        metadata_path.write_bytes(metadata)
        assert live_report["bench_only"] is True
        assert live_report["loss"]["received"] > 0
        assert live_report["loss"]["missing"] > 0
        assert live_report["loss"]["duplicates"] > 0
        assert live_report["loss"]["device_queue_drops"] > 0
        assert live_report["packet_parser"]["crc_errors"] > 0
        assert live_report["loss"]["late"] > 0
        assert live_report["loss"]["status_bad"] > 0

        # Firmware semantics: ID 0 before START, a new ID at START, logs as TEXT.
        session_metadata = json.loads(metadata)
        assert live_report["session_id"] == device.session_id != 0
        assert session_metadata["session_id"] == device.session_id
        assert 0 in session_metadata["pre_start_session_ids"]
        assert any("simulated ESP-IDF log line" in line["text"] for line in session_metadata["device_text_log"])
        commands = [entry["command"] for entry in session_metadata["command_log"]]
        assert commands[:3] == ["HELLO", "SLEEP", "WAKE"]
        assert commands[-1] == "SLEEP"
        assert live_report["device_last_stats"]["session_id"] == device.session_id
        assert live_report["signal_summary"][0]["rms_noise_uv"] is None  # TEST mode


def test_golden_packets_parse_when_fixtures_are_available():
    repo_root = Path(__file__).resolve().parents[2]
    golden = repo_root / "firmware" / "neuronic_p4" / "test_host" / "golden"
    fixtures = list(golden.glob("*.bin")) + list(golden.glob("*.hex"))
    if not fixtures:
        import pytest

        pytest.skip("no firmware golden packet fixtures in this checkout")

    from neuronic_recorder.protocol import PROTOCOL_V1, PROTOCOL_V3, PacketParser, decode_packet

    assert any(fixture.name == "stats_sample.hex" for fixture in fixtures)
    assert any(fixture.name == "data_v3_n3_full.hex" for fixture in fixtures)

    for fixture in fixtures:
        parser = PacketParser()
        if fixture.suffix == ".hex":
            data = bytes.fromhex("".join(ch for ch in fixture.read_text() if ch in "0123456789abcdefABCDEF"))
        else:
            data = fixture.read_bytes()
        packets = parser.feed(data)
        assert parser.counters.crc_errors == 0
        assert packets, f"{fixture.name} contained no complete packets"
        for packet in packets:
            assert packet.version in (PROTOCOL_V1, PROTOCOL_V3)
            decode_packet(packet)  # dispatches on type and version; raises if the layout differs


# ---------------------------------------------------------------- protocol v3 stacks

import csv  # noqa: E402

import pytest  # noqa: E402

from neuronic_recorder.protocol import PROTOCOL_V1, PROTOCOL_V3, VARIANT_A05  # noqa: E402


def _record(tmp_path, device, mode="TEST", duration=0.35, rate=None):
    client = RecorderClient(TcpTransport("127.0.0.1", device.port), tmp_path / "sessions")
    try:
        return client.run_recording(mode, duration, rate=rate)
    finally:
        client.close()


def test_v3_stack_epochs_flags_and_configuration_reach_the_session(tmp_path):
    faults = FaultInjection(
        epoch_break_every=40,
        gpio2_low_every=11,
        slot_mismatch_every=13,
        mark_disagree_every=17,
        stalled_every=19,
        ref_fault_every=23,
        status_bad_every=29,
        late_every=31,
    )
    with FakeDevice(port=0, faults=faults) as device:
        session_dir = _record(tmp_path, device, duration=0.6)
        assert (session_dir / "stream.bin").read_bytes() == bytes(device.sent_bytes)
        breaks = device.reinits

    report = json.loads((session_dir / "report.json").read_text(encoding="utf-8"))
    assert build_report(session_dir) == report
    assert report["protocol_version"] == PROTOCOL_V3
    assert report["stack"]["variant"] == "A07" and report["stack"]["slots"] == [1, 2, 3]
    assert [entry["channel"] for entry in report["signal_summary"]] == list(range(1, 19))
    assert [entry["slot"] for entry in report["signal_summary"]][::6] == [1, 2, 3]

    loss = report["loss"]
    assert breaks >= 1 and len(loss["epochs"]) == breaks + 1
    # Frames discarded between epochs are reported apart from transport loss.
    assert loss["epoch_break_skipped_indices"] == 6 * breaks
    assert all(entry["skipped_indices"] == 6 for entry in loss["epoch_breaks"])
    for name in ("gpio2_low", "slot_mismatch", "mark_disagree", "stalled", "ref_fault", "status_bad", "late"):
        assert loss["flag_counts"][name] > 0, name
    assert report["device_session"]["reinits"] == breaks
    assert loss["device_frames_discarded"] == 5 + 6 * breaks  # START settle + each break
    assert loss["missing"] == 0 and report["packet_parser"]["crc_errors"] == 0
    assert report["device_session"]["needs_review"] is True
    phases = [entry["phase"] for entry in report["mvdd"]]
    assert phases[:2] == ["INIT", "START"] and phases[-1] == "STOP" and "RECOVERY" in phases

    metadata = json.loads((session_dir / "session.json").read_text(encoding="utf-8"))
    assert metadata["protocol_version"] == PROTOCOL_V3
    assert metadata["stack"]["slot_bitmap"] == 0x07
    assert sorted(dump["slot"] for dump in metadata["register_dumps"][-3:]) == [1, 2, 3]
    assert {entry["phase"] for entry in metadata["mvdd_reports"]} >= {"INIT", "START", "RECOVERY", "STOP"}
    assert metadata["hello"]["startup_rule"] == "c-prime" and metadata["hello"]["bench_only"] is True
    assert len(metadata["gain_per_channel"]) == 18


def test_v3_gap_stack_uses_interface_channel_numbers(tmp_path):
    with FakeDevice(port=0, slot_bitmap=0x05) as device:
        session_dir = _record(tmp_path, device, mode="MVDD", duration=0.3)
    with (session_dir / "frames.csv").open(newline="", encoding="utf-8") as handle:
        header = next(csv.reader(handle))
    assert header[6:] == [f"ch{n}_code" for n in (1, 2, 3, 4, 5, 6, 13, 14, 15, 16, 17, 18)]
    report = json.loads((session_dir / "report.json").read_text(encoding="utf-8"))
    assert report["loss"]["missing"] == 0 and report["loss"]["epochs"][0]["epoch"] == 0
    summary = {entry["channel"]: entry for entry in report["signal_summary"]}
    assert summary[3]["mvdd_expected_v"] == 0.825 and summary[15]["mvdd_expected_v"] == 0.825
    assert summary[13]["mvdd_expected_v"] == 2.5
    assert abs(summary[13]["mvdd_measured_v"] - 2.5) < 1e-3


def test_v3_avdd_low_is_a_session_flag_and_an_mvdd_entry_flag(tmp_path):
    with FakeDevice(port=0, slot_bitmap=0x01, faults=FaultInjection(avdd_low=True)) as device:
        session_dir = _record(tmp_path, device, duration=0.25)
    report = json.loads((session_dir / "report.json").read_text(encoding="utf-8"))
    assert "avdd_low" in report["device_session"]["session_flags"]
    assert report["mvdd"][0]["entries"][0]["flags"] & 0x01
    assert report["mvdd"][0]["entries"][0]["avdd_mv"] < 4750


def test_v3_rate_is_refused_when_the_stack_read_does_not_fit(tmp_path):
    from neuronic_recorder.simulator import read_budget_fits

    # Same numbers as the C budget table in firmware/A0_7_FIRMWARE.md §4.
    assert read_budget_fits(3, 21, 1_000_000, 250) and read_budget_fits(3, 21, 1_000_000, 500)
    assert not read_budget_fits(3, 21, 1_000_000, 1000) and not read_budget_fits(2, 21, 1_000_000, 1000)
    assert read_budget_fits(1, 21, 1_000_000, 1000) and read_budget_fits(3, 21, 2_000_000, 1000)
    assert read_budget_fits(1, 27, 1_000_000, 1000)
    with FakeDevice(port=0) as device:
        with pytest.raises(RuntimeError, match="ERR RATE BUDGET"):
            _record(tmp_path, device, rate=1000)
    with FakeDevice(port=0, slot_bitmap=0x01) as device:
        session_dir = _record(tmp_path, device, rate=1000, duration=0.3)
    report = json.loads((session_dir / "report.json").read_text(encoding="utf-8"))
    assert report["timing"]["nominal_sps"] == 1000
    assert abs(report["timing"]["device_inter_frame_delta_us"]["mean"] - 1000.0) < 1.0


@pytest.mark.parametrize("protocol", [PROTOCOL_V1, PROTOCOL_V3])
def test_a05_records_on_v1_and_on_v3(tmp_path, protocol):
    with FakeDevice(port=0, protocol=protocol, variant=VARIANT_A05) as device:
        session_dir = _record(tmp_path, device, mode="MVDD", duration=0.3)
    report = json.loads((session_dir / "report.json").read_text(encoding="utf-8"))
    assert report["protocol_version"] == protocol
    assert report["stack"]["variant"] == "A05" and report["stack"]["device_bytes"] == 27
    assert [entry["channel"] for entry in report["signal_summary"]] == list(range(1, 9))
    assert report["signal_summary"][2]["mvdd_expected_v"] == 0.825
    assert report["loss"]["received"] > 0 and report["loss"]["missing"] == 0
