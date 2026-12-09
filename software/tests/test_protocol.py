from neuronic_recorder.protocol import (
    PacketParser,
    crc16_ccitt_false,
    decode_signed_24,
    encode_packet,
)


def test_crc_ccitt_false_reference_vector():
    assert crc16_ccitt_false(b"123456789") == 0x29B1


def test_parser_recovers_with_correct_packet_and_counters():
    good = encode_packet(0x04, b"OK HELLO")
    damaged = bytearray(encode_packet(0x04, b"bad crc"))
    damaged[-1] ^= 0x01
    parser = PacketParser()
    assert parser.feed(b"\x00garbage" + good[:-1]) == []
    packets = parser.feed(good[-1:] + bytes(damaged) + good)
    assert [packet.payload for packet in packets] == [b"OK HELLO", b"OK HELLO"]
    assert parser.counters.crc_errors == 1
    assert parser.counters.resyncs >= 2
    assert parser.counters.bytes_discarded >= len(b"\x00garbage")


def test_signed_24_bit_boundaries():
    assert decode_signed_24(bytes.fromhex("7fffff")) == 8_388_607
    assert decode_signed_24(bytes.fromhex("800000")) == -8_388_608
    assert decode_signed_24(bytes.fromhex("ffffff")) == -1


def test_unknown_packet_type_is_counted():
    parser = PacketParser()
    assert parser.feed(encode_packet(0x77, b"future"))
    assert parser.counters.unknown_types == 1


# ---------------------------------------------------------------- protocol v3

from pathlib import Path  # noqa: E402

import pytest  # noqa: E402

from neuronic_recorder import goldens  # noqa: E402
from neuronic_recorder.protocol import (  # noqa: E402
    ADS1299_6_FRAME_BYTES,
    ADS1299_8_FRAME_BYTES,
    FLAG_GPIO2_LOW,
    FLAG_REF_FAULT,
    PROTOCOL_V1,
    PROTOCOL_V3,
    TYPE_DATA,
    VARIANT_A05,
    VARIANT_A07,
    DataPacket,
    MvddReport,
    RawFrame,
    RegDump,
    StatsV3,
    channel_numbers,
    decode_packet,
    encode_data_v3,
    encode_frame,
    encode_mvdd,
    encode_stats_v3,
    parse_data,
    parse_data_packet,
    parse_mvdd,
    parse_regdump,
    parse_stats,
    v3_max_frames,
)

GOLDEN_DIR = Path(__file__).resolve().parents[2] / "firmware" / "neuronic_p4" / "test_host" / "golden"


def test_v3_golden_fixtures_match_the_python_encoder():
    # The C host tests compare the firmware encoder against these same files.
    for name, packet in goldens.golden_packets().items():
        assert goldens.from_hex((GOLDEN_DIR / name).read_text()) == packet, name


@pytest.mark.parametrize(
    ("name", "variant", "bitmap", "count", "channels"),
    [
        ("data_v3_n1.hex", VARIANT_A07, 0x01, 2, tuple(range(1, 7))),
        ("data_v3_n2_gap.hex", VARIANT_A07, 0x05, 2, tuple(range(1, 7)) + tuple(range(13, 19))),
        ("data_v3_n3_full.hex", VARIANT_A07, 0x07, 13, tuple(range(1, 19))),
        ("data_v3_a05.hex", VARIANT_A05, 0x01, 1, tuple(range(1, 9))),
    ],
)
def test_v3_data_decodes_without_hello(name, variant, bitmap, count, channels):
    parser = PacketParser()  # fresh parser, no HELLO, no session state
    (packet,) = parser.feed(goldens.from_hex((GOLDEN_DIR / name).read_text()))
    assert packet.version == PROTOCOL_V3 and packet.packet_type == TYPE_DATA
    data = decode_packet(packet)
    assert isinstance(data, DataPacket)
    assert (data.session_id, data.epoch, data.variant, data.slot_bitmap) == (
        goldens.SESSION_ID,
        goldens.EPOCH,
        variant,
        bitmap,
    )
    assert len(data.frames) == count
    assert data.channel_numbers == channels
    expected = goldens.sample_frames(count, variant, bitmap)
    for frame, source in zip(data.frames, expected):
        assert frame.drdy_index == source.drdy_index
        assert frame.device_t_us == source.device_t_us
        assert frame.flags == source.flags
        assert frame.raw == source.raw  # raw device bytes survive unmodified
        assert frame.epoch == goldens.EPOCH
        assert len(frame.codes) == len(channels)
        assert len(frame.statuses) == len(data.slots)
    first = data.frames[0]
    if variant == VARIANT_A07:
        for status, slot in zip(first.statuses, data.slots):
            assert (status[2] >> 2) & 0x3 == slot  # slot code 01/10/11 in GPIOD4:3
        assert first.codes[1] == goldens.sample_code(0, 1, 1) < 0


def test_v3_payload_limits_and_malformed_headers():
    assert v3_max_frames(0x01, ADS1299_6_FRAME_BYTES) == 29
    assert v3_max_frames(0x03, ADS1299_6_FRAME_BYTES) == 18
    assert v3_max_frames(0x05, ADS1299_6_FRAME_BYTES) == 18
    assert v3_max_frames(0x07, ADS1299_6_FRAME_BYTES) == 13
    assert v3_max_frames(0x01, ADS1299_8_FRAME_BYTES) == 25
    frames = goldens.sample_frames(14, VARIANT_A07, 0x07)
    with pytest.raises(ValueError):
        encode_data_v3(1, 0, VARIANT_A07, 0x07, ADS1299_6_FRAME_BYTES, frames)
    payload = bytearray(encode_data_v3(1, 0, VARIANT_A07, 0x07, ADS1299_6_FRAME_BYTES, frames[:13]))
    assert len(payload) == 10 + 13 * 76 <= 1024
    for offset, value in ((6, 0x06), (6, 0x0F), (7, 27), (9, 0), (9, VARIANT_A05), (8, 0), (8, 14)):
        bad = bytearray(payload)
        bad[offset] = value
        with pytest.raises(ValueError):
            parse_data_packet(bytes(bad), PROTOCOL_V3)
    with pytest.raises(ValueError):
        parse_data_packet(bytes(payload[:-1]), PROTOCOL_V3)
    with pytest.raises(ValueError):
        encode_data_v3(1, 0, VARIANT_A07, 0x01, ADS1299_6_FRAME_BYTES, [RawFrame(0, 0, 0, b"\x00" * 20)])


def test_v1_data_still_decodes_and_v1_encoder_is_unchanged():
    payload = goldens.from_hex((GOLDEN_DIR / "data_one_frame.hex").read_text())
    (packet,) = PacketParser().feed(payload)
    assert packet.version == PROTOCOL_V1
    session, frames = parse_data(packet.payload, PROTOCOL_V1)
    assert session == 0x78563412 and len(frames) == 1
    assert frames[0].raw == bytes(range(27)) and len(frames[0].codes) == 8
    assert encode_frame(frames[0]) == packet.payload[6:]
    data = parse_data_packet(packet.payload)
    assert (data.variant, data.slot_bitmap, data.device_bytes) == (VARIANT_A05, 0x01, 27)


def test_v3_stats_regdump_mvdd_round_trip():
    stats = goldens.sample_stats()
    payload = encode_stats_v3(stats)
    assert len(payload) == 132
    decoded = parse_stats(payload)
    assert isinstance(decoded, StatsV3) and decoded == stats
    assert parse_stats(payload[:52]).session_id == stats.session_id  # v1 view still parses

    (packet,) = PacketParser().feed(goldens.from_hex((GOLDEN_DIR / "regdump_v3_slot2.hex").read_text()))
    dump = decode_packet(packet)
    assert isinstance(dump, RegDump) and (dump.slot, dump.epoch) == (2, goldens.EPOCH)
    assert parse_regdump(packet.payload) == (goldens.SESSION_ID, bytes(range(24)))

    report = goldens.sample_mvdd()
    decoded_report = parse_mvdd(encode_mvdd(report))
    assert isinstance(decoded_report, MvddReport) and decoded_report == report
    assert decoded_report.entries[2].avdd_code == -2 and decoded_report.phase_name == "START"


def test_channel_numbers_follow_interface_a07_slots():
    assert channel_numbers(VARIANT_A07, 0x01) == (1, 2, 3, 4, 5, 6)
    assert channel_numbers(VARIANT_A07, 0x03) == tuple(range(1, 13))
    assert channel_numbers(VARIANT_A07, 0x05)[6:] == (13, 14, 15, 16, 17, 18)
    assert channel_numbers(VARIANT_A05, 0x01) == tuple(range(1, 9))
    assert FLAG_GPIO2_LOW == 0x08 and FLAG_REF_FAULT == 0x80
