"""Packets of protocol 4: golden bytes, cuts at every place, random bytes, the rules for rejecting."""

import json
from pathlib import Path
import random
import runpy
import secrets
import struct

import numpy as np
import pytest

from neuronic_recorder import proto4 as p

GOLDEN = Path(__file__).resolve().parents[2] / "firmware" / "neuronic_s3" / "test_host" / "golden"
FILES = {path.stem: bytes.fromhex(path.read_text()) for path in GOLDEN.glob("*.hex")}
T0 = 0x0000000123456789
KEY = (0x1234ABCD, 7, 1)


def one(name):
    reader = p.Reader()
    packets = reader.feed(FILES[name])
    assert len(packets) == 1 and reader.finish() == [] and reader.skipped == 0
    return packets[0], p.decode(packets[0])


def data(index, boards=3, flags=0, mode=0, gain=12, bias=255, status=None, codes=None, key=KEY, seq=0, t0=T0):
    chips = 1 if boards == 1 else 2
    index = np.asarray(index)
    status = [0xC00007, 0xC0000B][:chips] if status is None else status
    codes = np.zeros((len(index), 6 * chips), int) if codes is None else codes
    times = t0 + index.astype(np.uint64) * 320000
    return p.encode(p.DATA, seq, key, p.encode_data(boards, mode, gain, bias, index, times, times + 4,
                                                   np.tile(status, (len(index), 1)), codes), flags)


def test_every_golden_file_is_known_to_these_tests():
    assert set(FILES) == {"data_one_board", "data_two_boards_gap", "data_two_boards_full", "data_synthetic", "stats",
                          "config", "reply", "hello", "supply", "state", "begin", "end_fault", "end_invalid", "spitest",
                          "log", "app"}
    # and the files are the ones their script writes
    assert FILES == {name: bytes(value) for name, value in runpy.run_path(str(GOLDEN / "make_golden.py"))["files"].items()}


def test_crc():
    assert p.crc16(b"123456789") == 0x29B1


def test_golden_data():
    packet, d = one("data_one_board")
    assert (packet.kind, packet.seq, packet.key, packet.flags) == (p.DATA, 0, KEY, 0)
    assert d[:4] == (1, 0, 12, 255) and d.t2 is None
    assert d.index.tolist() == [0, 1] and d.t1.tolist() == [T0, T0 + 320000]
    assert d.status.tolist() == [[0xC00007]] * 2
    assert d.codes.tolist() == [[f, -f, 0x7FFFFF, -0x800000, 0, -1] for f in (1000, 1001)]
    packet, d = one("data_two_boards_gap")
    assert d[:4] == (3, 1, 24, 6) and d.index.tolist() == [3, 4, 6]
    assert (d.t2 - d.t1).tolist() == [9] * 3 and d.status.tolist() == [[0xC00007, 0xC0000B]] * 3
    assert d.codes[:, [0, 6]].tolist() == [[3, -3], [4, -4], [6, -6]]
    packet, d = one("data_two_boards_full")
    assert packet.seq == 0xFFFFFFFF and len(d.index) == 16 and d.codes.shape == (16, 12)
    packet, d = one("data_synthetic")
    assert packet.synthetic and packet.epoch == 0 and (d.status == p.SYN).all()
    assert (d.codes == p.synthetic_codes([100, 101], 12)).all()


def test_golden_packets_with_fixed_layout():
    stats = one("stats")[1]
    assert list(stats.values()) == [T0, 3, 0, 3, 2, 43, *range(101, 121), 5, 1024, 77, 319990, 319991, 320010, 320011, 12, 33000]
    assert stats["samples_read"] == 101 and stats["marker_differs"] == 120 and stats["read_max"] == 33000
    config = one("config")[1]
    assert config["slot"] == 2 and config["registers"].startswith("3D 96 C0 E8 00 50") and config["registers"].split()[0x14] == "BF"
    supply = one("supply")[1]
    assert (supply["outside"], supply["base_1"], supply["base_3"], supply["base_5v_mv"], supply["expansion_1"],
            supply["expansion_5v_mv"], supply["expansion_3v3_mv"]) == (2, 4660338, 1537912, 5000, -1, 4000, 3299)
    assert one("state")[1] == {"ticks": T0, "state": 7, "step": 0, "fault": 1, "restarts": 2, "restart_follows": 1,
                               "boards": 3, "detail": 0x01020304, "normal_ms": 250}
    assert one("begin")[1] == {"ticks": T0, "boards": 3, "mode": 0, "gain": 12, "bias": 255, "sps": 250,
                               "hold_us": 20000, "fault_before": 44}
    assert one("end_fault")[1] == {
        "cause": 1, "flags": 0, "start_ticks": T0, "end_ticks": T0 + 80000000, "samples_read": 250, "samples_good": 244,
        "samples_discarded": 6, "samples_lost": 2, "last_good": 243, "detail": 0}
    assert one("end_invalid")[1]["flags"] == 1 and one("end_invalid")[1]["last_good"] == p.NONE32
    spi = one("spitest")[1]
    assert (spi["kind"], spi["progress"], spi["error_slot"], spi["bits_expansion"], spi["wrong_expansion"],
            spi["bad_rounds_expansion"], spi["error_round"], spi["error_register"], spi["error_expected"],
            spi["error_read"]) == (1, 1, 2, 19199999, 3, 2, 4711, 6, 0x35, 0x34)
    assert [spi[k] for k in ("ids_falling_base", "ids_falling_expansion", "ids_normal_base", "ids_normal_expansion")] == [100, 99, 98, 97]


def test_golden_text_packets():
    assert one("reply")[1] == {"text": "OK WAKE"} and one("log")[1] == {"text": "Not run on hardware"}
    assert one("hello")[1] == {"protocol": 4} and one("app")[1] == {"selftest": "ok"}


@pytest.mark.parametrize("name", ["stats", "supply", "state", "begin", "end_fault", "spitest"])
def test_simulator_writes_the_golden_bytes(name):
    packet, fields = one(name)
    assert p.encode(packet.kind, packet.seq, packet.key, p.encode_fields(packet.kind, **fields), packet.flags) == FILES[name]


@pytest.mark.parametrize("name", ["data_one_board", "data_two_boards_gap", "data_two_boards_full", "data_synthetic"])
def test_simulator_writes_the_golden_data(name):
    packet, d = one(name)
    body = p.encode_data(*d[:4], d.index, d.t1, d.t2, d.status, d.codes)
    assert p.encode(p.DATA, packet.seq, packet.key, body, packet.flags) == FILES[name]


STREAM = b"\xA5" + b"".join(b"\xA5\x5A\x04\x01" + data for data in FILES.values()) + b"\xA5\x5A\x04\x01\x00\x04rest"


def test_cut_at_every_byte_gives_the_same_packets():
    whole = p.Reader()
    expected = whole.feed(STREAM) + whole.finish()
    assert [e.kind for e in expected].count(p.DATA) == 4 and len(expected) == len(FILES)
    for cut in range(len(STREAM) + 1):
        reader = p.Reader()
        assert reader.feed(STREAM[:cut]) + reader.feed(STREAM[cut:]) + reader.finish() == expected
        assert (reader.skipped, reader.crc_errors, reader.tail) == (whole.skipped, whole.crc_errors, whole.tail)
    reader = p.Reader()
    assert [q for i in range(len(STREAM)) for q in reader.feed(STREAM[i : i + 1])] + reader.finish() == expected


def test_stream_that_ends_at_any_byte_keeps_every_complete_packet():
    ends, at = [], 1
    for content in FILES.values():
        at += 4 + len(content)
        ends.append(at)
    for cut in range(len(STREAM) + 1):
        reader = p.Reader()
        assert len(reader.feed(STREAM[:cut]) + reader.finish()) == sum(end <= cut for end in ends)


def test_one_wrong_bit_anywhere_loses_only_that_packet():
    good, bad = FILES["reply"], FILES["state"]
    for bit in range(len(bad) * 8):
        damaged = bytearray(bad)
        damaged[bit // 8] ^= 1 << bit % 8
        reader = p.Reader()
        packets = reader.feed(good + bytes(damaged) + good) + reader.finish()
        assert [q.kind for q in packets] == [p.REPLY, p.REPLY]


def test_random_bytes_never_break_the_reader():
    seed = secrets.randbits(32)
    print(f"seed {seed}")  # pytest shows it when the test fails
    chance = random.Random(seed)
    reader, found, sent = p.Reader(), 0, 0
    pieces = list(FILES.values())
    for _ in range(3000):
        if chance.random() < 0.3:
            reader.feed(b"\0" * 1100)  # so that no false header can hide the next packet
            found_before = found
            found += len(reader.feed(chance.choice(pieces)))
            sent += 1
            assert found == found_before + 1
        else:
            junk = chance.randbytes(chance.randrange(200)).replace(p.SYNC, b"\xA5\x5A\x04")
            found += len(reader.feed(junk))
    assert found >= sent


def test_random_content_with_a_good_crc_never_breaks_the_decoder():
    seed = secrets.randbits(32)
    print(f"seed {seed}")
    chance = random.Random(seed)
    for _ in range(20000):
        kind = chance.randrange(1, 13)
        body = chance.randbytes(chance.choice([0, 1, 24, 28, 44, 64, 68, 132, 12 + 33, 12 + 62, chance.randrange(1008)]))
        if kind == p.DATA and chance.random() < 0.8 and len(body) > 12:
            body = struct.pack("<BBBBHBBB3x", chance.choice([1, 3]), 21, 1, 80, 250, 0, 12, 255) + body[12:]
        packet, = p.Reader().feed(p.encode(kind, 0, KEY, body, chance.randrange(4)))
        try:
            p.decode(packet)
        except ValueError:
            pass


@pytest.mark.parametrize("change, words", [
    (dict(boards=2), "setting"), (dict(boards=0), "setting"), (dict(mode=5), "setting"), (dict(gain=3), "setting"),
    (dict(bias=4), "setting"),
])
def test_impossible_settings_are_rejected(change, words):
    head = dict(boards=3, mode=0, gain=12, bias=255) | change
    body = struct.pack("<BBBBHBBB3x", head["boards"], 21, 1, 80, 250, head["mode"], head["gain"], head["bias"]) + bytes(62)
    with pytest.raises(ValueError, match=words):
        p.decode(p.Reader().feed(p.encode(p.DATA, 0, KEY, body))[0])


@pytest.mark.parametrize("flags, status, good", [
    (p.SYNTHETIC, [p.SYN, p.SYN], True), (0, [0xC00007, 0xC0000B], True),
    (0, [p.SYN, p.SYN], False), (p.SYNTHETIC, [0xC00007, 0xC0000B], False),
    (0, [0xC00007, p.SYN], False), (p.SYNTHETIC, [p.SYN, 0xC0000B], False), (0, [0x500007, 0xC0000B], False)])
def test_synthetic_flag_and_status_bytes_must_agree(flags, status, good):
    packet, = p.Reader().feed(data([0, 1], flags=flags, status=status))
    if good:
        p.decode(packet)
    else:
        with pytest.raises(ValueError, match="SYN"):
            p.decode(packet)


def test_reserved_bytes_are_ignored_and_more_hello_keys_accepted():
    body = bytearray(FILES["begin"][22:-2])
    body[14:16] = b"\xFF\xFF"
    assert p.decode(p.Reader().feed(p.encode(p.BEGIN, 0, KEY, bytes(body)))[0]) == one("begin")[1]
    more = json.dumps({"protocol": 4, "new": [1, {"x": None}]}).encode()
    assert p.decode(p.Reader().feed(p.encode(p.HELLO, 0, KEY, more))[0])["new"]


def test_volts():
    assert p.uv_per_code(12) * 8388608 == pytest.approx(375000)
    assert p.uv_per_code(1) * 8388608 == pytest.approx(4.5e6)


def test_repeated_frames_are_counted_per_board():
    codes = np.arange(5 * 12).reshape(5, 12)
    codes[2, :6] = codes[1, :6]  # base repeats once
    codes[4, 6:] = codes[3, 6:]  # expansion repeats once
    codes[3, :5] = codes[2, :5]  # five of six channels are not a repeated frame

    def count(index=range(5), before=None, values=codes, **more):
        d = p.decode(p.Reader().feed(data(list(index), codes=values, **more))[0])
        return p.repeated_frames(d, before).tolist()

    assert count() == [1, 1]
    assert count(before=(-1, codes[0])) == [2, 2]  # also across two packets
    assert count(index=[0, 1, 5, 6, 7]) == [0, 1]  # after a gap it is not the sample before
    assert count(mode=1) == [0, 0]  # SHORT
    assert count(flags=p.SYNTHETIC, status=[p.SYN, p.SYN]) == [0, 0]
    ends = np.full((5, 12), 0x7FFFFF)
    ends[:, 6:] = -0x800000
    assert count(values=ends) == [0, 0]
    ends[:, 0] = 5
    assert count(values=ends) == [4, 0]
