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
        crc_every=7,
        garbage_every=11,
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


def test_golden_packets_parse_when_fixtures_are_available():
    repo_root = Path(__file__).resolve().parents[2]
    fixtures = list((repo_root / "firmware" / "neuronic_p4" / "test_host" / "golden").glob("*.bin"))
    if not fixtures:
        import pytest

        pytest.skip("no firmware golden packet fixtures in this checkout")

    from neuronic_recorder.protocol import PacketParser

    for fixture in fixtures:
        parser = PacketParser()
        packets = parser.feed(fixture.read_bytes())
        assert packets, f"{fixture.name} contained no complete packets"
