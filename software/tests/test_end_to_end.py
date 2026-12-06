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

    from neuronic_recorder.protocol import (
        TYPE_DATA,
        TYPE_HELLO,
        TYPE_REGDUMP,
        TYPE_STATS,
        TYPE_TEXT,
        PacketParser,
        parse_data,
        parse_json_payload,
        parse_regdump,
        parse_stats,
    )

    decoders = {
        TYPE_DATA: parse_data,
        TYPE_STATS: parse_stats,
        TYPE_REGDUMP: parse_regdump,
        TYPE_TEXT: lambda payload: payload.decode("utf-8"),
        TYPE_HELLO: parse_json_payload,
    }
    assert any(fixture.name == "stats_sample.hex" for fixture in fixtures)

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
            decoders[packet.packet_type](packet.payload)  # raises if the layout differs
