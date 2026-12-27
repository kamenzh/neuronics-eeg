"""Saving and replay for protocol 4, with section 7 of PROTOCOL.md line by line."""

import csv
import errno
import json
from pathlib import Path
import random
import secrets
import subprocess
import sys
import time

import numpy as np
import pytest

from neuronic_recorder import proto4 as p, recorder
from neuronic_recorder.recorder import Capture, SaveError, replay
from test_proto4 import FILES, data as any_data

SOFTWARE = Path(__file__).resolve().parents[1]
K = (0xAAAA0001, 1, 0)


def data(index, key=K, **more):
    return any_data(index, key=key, **more)


def packet(kind, seq, key=K, wire_flags=0, /, **fields):
    return p.encode(kind, seq, key, p.encode_fields(kind, **fields), wire_flags)


def begin(seq, key=K, flags=0):
    return packet(p.BEGIN, seq, key, flags, boards=3, gain=12, bias=255, sps=250, hold_us=20000)


def end(seq, key=K, good=0, lost=0, cause=0, invalid=0, flags=0):
    return packet(p.END, seq, key, flags, cause=cause, flags=invalid, samples_read=good, samples_good=good,
                  samples_lost=lost, last_good=good - 1 if good else p.NONE32)


def capture(tmp_path, *chunks, close=True):
    c = Capture(tmp_path, say=lambda text: None)
    for chunk in chunks:
        c.feed(chunk)
    if close:
        c.close()
    return c


def folders(c):
    return sorted(path.name for path in c.folder.iterdir() if path.is_dir())


def read(c, name, file="recording.json"):
    path = c.folder / name / file
    return json.loads(path.read_text()) if file.endswith("json") else list(csv.DictReader(path.open(newline="")))


def events(c, kind=None):
    lines = [json.loads(line) for line in (c.folder / "events.jsonl").read_text().splitlines()]
    return [line for line in lines if kind in (None, line["type"])]


NAME = "bootAAAA0001_session1_epoch0"


# ---- section 7 ----

def test_7_1_every_byte_is_saved_before_it_is_decoded(tmp_path, monkeypatch):
    c = Capture(tmp_path, say=lambda text: None)
    order = []
    monkeypatch.setattr(c._decoder, "feed", lambda chunk: order.append((c.folder / "raw.bin").read_bytes()))
    c.feed(b"rubbish")
    c.feed(FILES["hello"])
    assert order == [b"rubbish", b"rubbish" + FILES["hello"]]  # it was on the disk when decoding began


def test_7_1_raw_file_keeps_rubbish_and_damaged_packets(tmp_path):
    stream = b"\x00\xA5" + FILES["hello"] + FILES["reply"][:-1] + b"\xFF" + FILES["log"]
    c = capture(tmp_path, stream)
    assert (c.folder / "raw.bin").read_bytes() == stream


def test_7_2_new_folder_for_each_boot_session_and_epoch(tmp_path):
    keys = [(1, 1, 0), (1, 1, 1), (1, 2, 0), (2, 1, 0)]
    c = capture(tmp_path, *(chunk for n, key in enumerate(keys) for chunk in
                            (begin(3 * n, key), data([0, 1], key=key, seq=3 * n + 1, codes=np.arange(24).reshape(2, 12)),
                             end(3 * n + 2, key, good=2))))
    assert folders(c) == ["boot00000001_session1_epoch0", "boot00000001_session1_epoch1",
                          "boot00000001_session2_epoch0", "boot00000002_session1_epoch0"]
    for name in folders(c):
        assert [row["index"] for row in read(c, name, "samples.csv")] == ["0", "1"]
        assert read(c, name)["verdict"].startswith("COMPLETE")


def test_7_2_a_recording_that_was_left_is_never_continued(tmp_path):
    other = (K[0], 2, 0)
    c = capture(tmp_path, begin(0), data([0], seq=1), begin(2, other), data([1], seq=3), end(4, other))
    assert len(read(c, NAME, "samples.csv")) == 1 and read(c, NAME)["verdict"].startswith("INCOMPLETE")
    assert events(c, "REJECTED")[0]["data"]["reason"] == "this recording has already ended"


def test_7_3_gaps_in_index_and_packet_seq(tmp_path):
    c = capture(tmp_path, begin(0), data([2, 3, 7], seq=1), data([8, 9], seq=4), end(5, good=12, lost=2))
    rows = [tuple(row.values()) for row in read(c, NAME, "gaps.csv")]
    assert rows == [("samples", "0", "1", "2"), ("samples", "4", "6", "3"), ("packets", "2", "3", "2"),
                    ("samples", "10", "11", "2")]
    info = read(c, NAME)
    assert (info["samples_stored"], info["samples_missing"], info["packets_lost"]) == (5, 7, 2)
    assert info["verdict"].startswith("WITH GAPS")


def test_7_3_packet_numbers_may_wrap_but_not_go_back(tmp_path):
    c = capture(tmp_path, begin(p.NONE32 - 1), data([0], seq=p.NONE32), data([1], seq=0), data([2], seq=0), end(1, good=3))
    assert read(c, NAME)["packets_lost"] == 0 and len(events(c, "SEQ_BACK")) == 1
    c = capture(tmp_path, begin(p.NONE32), data([0], seq=2), end(3, good=1))
    assert read(c, NAME)["packets_lost"] == 2


def test_7_4_all_invalid_marks_the_whole_recording(tmp_path):
    c = capture(tmp_path, begin(0), data([0, 1], seq=1), end(2, good=2, cause=2, invalid=1))
    info = read(c, NAME)
    assert info["all_invalid"] and info["verdict"].startswith("INVALID")
    assert not (c.folder / NAME / "samples.csv").exists()
    assert (c.folder / NAME / "samples_INVALID.csv").exists()


def test_7_5_synthetic_is_marked_in_every_name_and_a_wrong_mix_is_rejected(tmp_path):
    syn = dict(flags=p.SYNTHETIC, status=[p.SYN, p.SYN])
    c = capture(tmp_path, begin(0, flags=1), data([0], seq=1, **syn), data([1], seq=2, status=[p.SYN, p.SYN]),
                data([2], seq=3, flags=1), data([3], seq=4), data([4], seq=5, **syn), end(6, good=5, flags=1))
    assert folders(c) == [NAME + "_SYNTHETIC"]
    rows = read(c, NAME + "_SYNTHETIC", "samples_SYNTHETIC.csv")
    assert [row["index"] for row in rows] == ["0", "4"]
    assert [e["data"]["reason"].split(",")[0] for e in events(c, "REJECTED")] == [
        "status bytes SYN", "flag SYNTHETIC", "SYNTHETIC changed inside a recording"]
    info = read(c, NAME + "_SYNTHETIC")
    assert info["synthetic"] and info["verdict"].startswith("SYNTHETIC, not a measurement")
    assert info["packets_rejected"] == 3 and info["samples_missing"] == 3


# ---- what is written ----

def test_recording_has_configuration_counters_and_end(tmp_path):
    registers = bytes(range(24))
    hello = p.encode(p.HELLO, 0, (K[0], 0, 0), b'{"protocol":4,"git":"abc"}')
    c = capture(tmp_path, hello, packet(p.CONFIG, 1, (K[0], 9, 0), slot=1, count=24, registers=bytes(24)),
                packet(p.CONFIG, 2, slot=1, count=24, registers=registers), begin(3),
                packet(p.CONFIG, 4, slot=2, count=24, registers=registers), data([0], seq=5),
                packet(p.STATS, 6, samples_read=77), packet(p.STATS, 7, samples_read=78), end(8, good=1, cause=44),
                packet(p.STATS, 9, samples_read=79))
    assert folders(c) == [NAME]  # the CONFIG of session 9 is not a recording
    info = read(c, NAME)
    assert [config["slot"] for config in info["configs"]] == [1, 2]
    assert info["hello"]["git"] == "abc" and info["end"]["cause"] == 44 and "44 PERIOD" in info["verdict"]
    assert info["uv_per_code"] == pytest.approx(0.04470348)
    assert [row["samples_read"] for row in read(c, NAME, "stats.csv")] == ["77", "78"]
    assert [e["data"]["samples_read"] for e in events(c, "STATS")] == [77, 78, 79]
    assert "BENCH ONLY" in info["notice"]


def test_raw_codes_and_status_are_stored_unchanged(tmp_path):
    codes = np.array([[-0x800000, 0x7FFFFF, -1, 0, 1, 2, 3, 4, 5, 6, 7, 8]])
    c = capture(tmp_path, data([5], codes=codes, status=[0xC12347, 0xC0000B]))
    row, = read(c, NAME, "samples.csv")
    assert [int(row[f"code_ch{n}"]) for n in range(1, 13)] == codes[0].tolist()
    assert (row["status_base"], row["status_expansion"]) == ("C12347", "C0000B")
    assert int(row["ticks_expansion"]) - int(row["ticks_base"]) == 4


def test_status_errors_and_repeated_frames_are_counted(tmp_path):
    codes = np.arange(48).reshape(4, 12)
    codes[2:, :6] = codes[1, :6]
    c = capture(tmp_path, begin(0), data([0, 1], seq=1, codes=codes[:2]), data([2, 3], seq=2, codes=codes[2:]),
                data([4], seq=3, status=[0xC00007, 0xC00007]), data([5], seq=4, status=[0x800007, 0xC0000B]), end(5, good=6))
    info = read(c, NAME)
    # samples 2 and 3 repeat over the edge of a packet, sample 5 repeats the zeros of sample 4 on both boards
    assert info["repeated_frames"] == {"base": 3, "expansion": 1}
    assert info["samples_with_status_errors"] == 2
    assert "2 samples have a wrong status word" in info["verdict"] and "4 repeated frames" in info["verdict"]
    assert json.loads((c.folder / "summary.json").read_text())["recordings"][0]["repeated_frames"]["base"] == 3


@pytest.mark.parametrize("second, reason", [
    (dict(index=[1]), "go back"), (dict(index=[0]), "go back"), (dict(index=[5, 5]), "go back"),
    (dict(index=[2], gain=24), "changed"), (dict(index=[2], boards=1), "changed"), (dict(index=[2], bias=0), "changed")])
def test_impossible_order_is_rejected_and_noted(tmp_path, second, reason):
    second = dict(second)
    c = capture(tmp_path, begin(0), data([0, 1], seq=1), data(second.pop("index"), seq=2, **second), end(3, good=2))
    assert reason in events(c, "REJECTED")[0]["data"]["reason"]
    assert read(c, NAME)["samples_stored"] == 2 and read(c, NAME)["packets_rejected"] == 1


def test_a_wifi_password_never_reaches_a_decoded_file(tmp_path):
    c = capture(tmp_path, p.encode(p.REPLY, 0, K, b'OK WIFI SHOW "Neuronic" "topsecret99"'))
    for path in c.folder.rglob("*"):
        assert path.name == "raw.bin" or path.is_dir() or b"topsecret99" not in path.read_bytes()
    assert events(c, "REPLY")


def test_unknown_types_are_skipped_without_an_error(tmp_path):
    c = capture(tmp_path, begin(0), p.encode(0x77, 1, K, b"later"), data([0], seq=2), end(3, good=1))
    assert read(c, NAME)["verdict"] == "COMPLETE" and len(events(c, "UNKNOWN_TYPE")) == 1


# ---- replay ----

def full_stream(chance):
    """A mixed stream with every kind of trouble."""
    parts, seq = [FILES["hello"], b"boot text\r\n"], 0
    for session in range(1, 6):
        key, index = (K[0], session, 0), 0
        parts.append(begin(seq, key))
        for _ in range(30):
            seq += chance.choice([1, 1, 1, 1, 3])
            index += chance.choice([0, 0, 0, 7])
            piece = data(range(index, index + 10), key=key, seq=seq)
            index += 10
            if chance.random() < 0.1:
                piece = piece[:-1] + b"\x00"
            if chance.random() < 0.1:
                piece = piece[: chance.randrange(len(piece))]
            parts.append(piece + chance.randbytes(chance.choice([0, 0, 5])))
        seq += 1
        if session != 3:
            parts.append(end(seq, key, good=index + 3, cause=2 * (session == 4), invalid=session == 4))
        seq += 1
        parts.append(packet(p.STATS, seq, key))
        seq += 1
    return b"".join(parts) + b"\xA5\x5A\x04\x01\x00\x04 not complete"


def test_replay_makes_the_same_files_byte_for_byte_however_the_stream_was_cut(tmp_path):
    seed = secrets.randbits(32)
    print(f"seed {seed}")
    chance = random.Random(seed)
    stream = full_stream(chance)
    c, at = Capture(tmp_path / "живо и здраво", say=lambda text: None), 0
    while at < len(stream):
        size = chance.randrange(1, 700)
        c.feed(stream[at : at + size])
        at += size
    c.close()
    out, different = replay(c.folder, say=lambda text: None)
    assert different == []
    made = {path.relative_to(out) for path in out.rglob("*") if path.is_file()}
    live = {path.relative_to(c.folder) for path in c.folder.rglob("*") if path.is_file() and out not in path.parents}
    assert live - made == {Path("raw.bin"), Path("host.jsonl")} and len(made) > 15
    with pytest.raises(FileExistsError, match="Nothing is overwritten"):
        replay(c.folder)


# ---- trouble while saving ----

class BadDisk:
    """Takes `room` bytes, a few at a time, then the disk is full."""

    def __init__(self, file, room):
        self.file, self.room = file, room

    def write(self, block):
        if not self.room:
            raise OSError(errno.ENOSPC, "No space left on device")
        size = min(len(block), 100, self.room)
        self.room -= size
        return self.file.write(block[:size])

    def __getattr__(self, name):
        return getattr(self.file, name)


def test_full_disk_stops_with_a_clear_message_and_keeps_what_was_written(tmp_path):
    c = Capture(tmp_path, say=lambda text: None)
    c._raw = BadDisk(c._raw, 1500)
    stream = begin(0) + b"".join(data(range(n * 10, n * 10 + 10), seq=n + 1) for n in range(10))
    with pytest.raises(SaveError) as caught:
        c.feed(stream)
    assert "No space left" in str(caught.value) and "1500 bytes" in str(caught.value) and "replay" in str(caught.value)
    c.close()  # nothing more to say, and no second error
    assert (c.folder / "raw.bin").read_bytes() == stream[:1500]
    out, _ = replay(c.folder, say=lambda text: None)
    assert "INCOMPLETE" in json.loads((out / "summary.json").read_text())["recordings"][0]["verdict"]


def test_full_disk_for_the_decoded_files_is_noticed_too(tmp_path, monkeypatch):
    c = capture(tmp_path, begin(0), close=False)

    def full(*_):
        raise OSError(errno.ENOSPC, "No space left on device")

    monkeypatch.setattr(c._decoder, "flush", full)
    with pytest.raises(SaveError, match="No space left"):
        c.save(now=True)


def test_everything_reaches_the_disk_at_least_every_second(tmp_path, monkeypatch):
    synced = []
    monkeypatch.setattr(recorder.os, "fsync", lambda number: synced.append(time.monotonic()))
    c, began = capture(tmp_path, begin(0), close=False), time.monotonic()
    while time.monotonic() < began + 1.6:
        c.save()  # the reading thread calls this at least five times per second, also without data
        time.sleep(0.05)
    assert max(b - a for a, b in zip([began] + synced, synced)) < 1.0


def test_killed_program_keeps_all_bytes_and_replay_repairs_the_rest(tmp_path):
    program = f"""
import sys, time; sys.path[:0] = [{str(SOFTWARE)!r}, {str(SOFTWARE / 'tests')!r}]
from pathlib import Path
from test_recorder4 import *
c = Capture(Path({str(tmp_path)!r}), say=lambda text: None)
c.feed(begin(0))
n = 0
while True:
    c.feed(data(range(n * 10, n * 10 + 10), seq=n + 1)); n += 1
    if n == 200: print("go", flush=True)
    time.sleep(0.001)
"""
    process = subprocess.Popen([sys.executable, "-c", program], stdout=subprocess.PIPE, text=True)
    assert process.stdout.readline() == "go\n"
    process.kill()
    process.wait()
    process.stdout.close()
    folder, = tmp_path.iterdir()
    assert '"event": "end"' not in (folder / "host.jsonl").read_text()  # so one can see that it was interrupted
    out, different = replay(folder, say=lambda text: None)
    summary = json.loads((out / "summary.json").read_text())["recordings"][0]
    assert summary["samples_stored"] >= 2000 and summary["samples_missing"] == 0
    assert summary["verdict"].startswith("INCOMPLETE") and different


def test_two_captures_in_the_same_second_get_two_folders(tmp_path):
    assert len({capture(tmp_path, b"").folder for _ in range(3)}) == 3


@pytest.mark.parametrize("name", ["with blanks in it", "Записи на Камъка", "数据 µV & (1)"])
def test_windows_paths(tmp_path, name):
    c = capture(tmp_path / name, begin(0), data([0], seq=1), end(2, good=1))
    assert read(c, NAME)["samples_stored"] == 1 and replay(c.folder, say=lambda text: None)[1] == []


def test_busy_reply_is_not_part_of_the_row(tmp_path):
    busy = p.encode(p.REPLY, 0, K, b"ERR ? BUSY")
    c = capture(tmp_path, busy, p.encode(p.REPLY, 500, K, b"OK HELLO"), busy, p.encode(p.REPLY, 501, K, b"OK STATS"))
    assert not events(c, "PACKETS_LOST") and not events(c, "SEQ_BACK")


@pytest.mark.parametrize("base, other, good, low", [
    (0xC00007, 0xC0000B, True, 0), (0xC00006, 0xC0000A, True, 0),
    (0xC00005, 0xC0000B, False, 1), (0xC00004, 0xC0000A, False, 1),
    (0xC00007, 0xC00009, False, 1), (0xC00006, 0xC00008, False, 1),
    (0xC00005, 0xC00008, False, 2), (0xC0000B, 0xC0000B, False, 0),
])
def test_power_good_is_independent_of_marker_and_delivery(tmp_path, base, other, good, low):
    c = capture(tmp_path, begin(0), data([0], seq=1, status=[base, other]), end(2, good=1))
    info = read(c, NAME)
    summary = json.loads((c.folder / "summary.json").read_text())["recordings"][0]
    for item in (info, summary):
        assert item["transport_complete"] is True
        assert item["signal_usable"] is good
        assert item["status_error_words"]["power_good_low"] == low
        assert ("bad_status" in item["quality_issues"]) != good
    assert int(read(c, NAME, "samples.csv")[0]["status_base"], 16) == base
    issues = read(c, NAME, "issues.csv")
    assert sum(int(row["power_good_low"]) for row in issues) == low
    assert all(int(row["index"]) == 0 for row in issues)
    if not good:
        assert info["verdict"].startswith("INVALID SIGNAL")


def test_saturation_is_retained_and_marked(tmp_path):
    codes = np.zeros((1, 12), dtype=np.int32)
    codes[0, 8] = -2**23
    c = capture(tmp_path, begin(0), data([0], seq=1, codes=codes), end(2, good=1))
    info = read(c, NAME)
    assert not info["signal_usable"] and info["samples_near_rail"] == 1
    row, = read(c, NAME, "issues.csv")
    assert row["board"] == "expansion" and int(row["near_rail_mask"]) == 4
    assert int(read(c, NAME, "samples.csv")[0]["code_ch9"]) == -2**23


@pytest.mark.parametrize("defect,stream", [
    ("no_begin", [data([0], seq=1), end(2, good=1)]),
    ("no_samples", [begin(0), end(1)]),
    ("repeated_frames", [begin(0), data([0, 1], seq=1), end(2, good=2)]),
    ("fault_end", [begin(0), data([0], seq=1), end(2, good=1, cause=44)]),
    ("device_loss", [begin(0), data([0], seq=1), end(2, good=1, lost=1)]),
    ("inconsistent_counts", [begin(0), data([0], seq=1), end(2)]),
    ("bad_sequence", [begin(1), data([0], seq=1), end(2, good=1)]),
    ("rejected_packets", [begin(0), begin(1), data([0], seq=2), end(3, good=1)]),
    ("setting_mismatch", [begin(0), data([0], seq=1, gain=24), end(2, good=1)]),
    ("timestamps_not_increasing", [begin(0), data([0], seq=1), data([1], seq=2, t0=0), end(3, good=2)]),
])
def test_review_faults_never_look_clean(tmp_path, defect, stream):
    c = capture(tmp_path, *stream)
    info = read(c, NAME)
    assert defect in info["quality_issues"]
    assert not info["signal_usable"] and not info["verdict"].startswith("COMPLETE")
    assert replay(c.folder, say=lambda text: None)[1] == []
