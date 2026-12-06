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
