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


# ---------------------------------------------------------------- review c620c59 fixes


def _command_lines(device, commands):
    """Send raw command lines to the simulator; return (type, payload) of every packet."""
    import time

    from neuronic_recorder.protocol import TYPE_TEXT, PacketParser

    transport = TcpTransport("127.0.0.1", device.port)
    parser = PacketParser()
    packets = []
    try:
        for line in commands:
            transport.send(line.encode("ascii") + b"\n")
            name = line.split()[0]
            deadline = time.monotonic() + 5.0
            done = False
            while not done and time.monotonic() < deadline:
                try:
                    chunk = transport.receive(0.5)
                except TimeoutError:
                    continue
                for packet in parser.feed(chunk.data):
                    packets.append((line, packet.packet_type, packet.payload))
                    text = packet.payload.decode("utf-8", errors="replace") if packet.packet_type == TYPE_TEXT else ""
                    if text == "ERR" or text.startswith(f"OK {name}") or text.startswith(f"ERR {name}"):
                        done = True
            assert done, f"no reply to {line}"
    finally:
        transport.close()
    return packets


def _replies(packets):
    from neuronic_recorder.protocol import TYPE_TEXT

    return [p[2].decode() for p in packets if p[1] == TYPE_TEXT and p[2][:2] in (b"OK", b"ER")]


def test_session_json_stores_the_hello_after_wake_and_rate(tmp_path):
    # F-06: the session HELLO is the woken one, with the rate actually used.
    with FakeDevice(port=0, slot_bitmap=0x01) as device:
        session_dir = _record(tmp_path, device, rate=500, duration=0.3)
    metadata = json.loads((session_dir / "session.json").read_text(encoding="utf-8"))
    hello = metadata["hello"]
    assert hello["variant"] == "A07" and hello["slot_bitmap"] == 0x01 and hello["rate_sps"] == 500
    assert [slot["slot"] for slot in hello["slots"]] == [1]
    assert metadata["hello_before_wake"]["variant"] is None
    commands = [entry["command"] for entry in metadata["command_log"]]
    assert commands.index("HELLO", 1) > commands.index("RATE 500") > commands.index("WAKE")


def test_regdump_control_command_returns_every_module(tmp_path):
    from neuronic_recorder.client import control_command
    from neuronic_recorder.protocol import TYPE_REGDUMP, decode_packet

    with FakeDevice(port=0, slot_bitmap=0x07) as device:
        assert control_command(TcpTransport("127.0.0.1", device.port), "WAKE")
        packets = control_command(TcpTransport("127.0.0.1", device.port), "REGDUMP")
    assert [packet.packet_type for packet in packets] == [TYPE_REGDUMP] * 3
    assert [decode_packet(packet).slot for packet in packets] == [1, 2, 3]


class _ScriptedTransport:
    """Replies to every command with the given packets (bytes), once."""

    def __init__(self, replies):
        self.replies = list(replies)
        self.sent = []

    def send(self, data):
        self.sent.append(data)

    def receive(self, timeout):
        from neuronic_recorder.transport import ReceivedChunk

        if not self.replies:
            raise TimeoutError
        return ReceivedChunk(self.replies.pop(0), 0, "2026-01-01T00:00:00Z")

    def close(self):
        pass


def test_ok_without_its_payload_fails_at_once_and_latest_stats_wins():
    import time

    from neuronic_recorder.protocol import TYPE_STATS, TYPE_TEXT, Stats, encode_packet, encode_stats, parse_stats

    client = RecorderClient(_ScriptedTransport([encode_packet(TYPE_TEXT, b"OK STATS")]))
    started = time.monotonic()
    with pytest.raises(RuntimeError, match="without its type 0x"):
        client.command("STATS", TYPE_STATS, timeout=5.0)
    assert time.monotonic() - started < 1.0

    def stats(session_id):
        return encode_packet(TYPE_STATS, encode_stats(Stats(session_id, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1)))

    # A periodic STATS that arrived first must not shadow the reply sent just before OK.
    client = RecorderClient(_ScriptedTransport([stats(1), stats(2), encode_packet(TYPE_TEXT, b"OK STATS")]))
    packet = client.command("STATS", TYPE_STATS)
    assert parse_stats(packet.payload).session_id == 2 and len(client.last_reply_packets) == 2


def test_simulator_follows_protocol_for_sclk_rate_mvdd_and_sleep():
    # F-09: SCLK cap and budget, RATE before WAKE, no A0.5 MVDD, MVDD STOP on SLEEP.
    from neuronic_recorder.protocol import TYPE_MVDD, parse_mvdd

    with FakeDevice(port=0, slot_bitmap=0x07) as device:
        packets = _command_lines(device, [
            "SCLK 2000000", "SCLK 0", "RATE 2000", "RATE 1000", "RATE 500",
            "WAKE", "MODE TEST", "START", "SLEEP",
        ])
    assert _replies(packets) == [
        "ERR SCLK RANGE", "ERR", "ERR", "ERR RATE BUDGET", "OK RATE",
        "OK WAKE A07 N=3 SLOTS=0x07", "OK MODE", "OK START", "OK SLEEP",
    ]
    sleep_mvdd = [parse_mvdd(p[2]).phase for p in packets if p[0] == "SLEEP" and p[1] == TYPE_MVDD]
    assert sleep_mvdd == [2]

    with FakeDevice(port=0, variant=VARIANT_A05) as device:
        packets = _command_lines(device, ["WAKE", "MODE TEST", "START", "STOP"])
    assert not [p for p in packets if p[1] == TYPE_MVDD]

    with FakeDevice(port=0, slot_bitmap=0x07) as device:
        packets = _command_lines(device, ["WAKE", "MODE TEST", "RATE 500", "SCLK 500000"])
    assert _replies(packets)[-1] == "ERR SCLK BUDGET"  # N=3 at 0.5 MHz does not fit 500 SPS
