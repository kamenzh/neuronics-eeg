"""Writes the golden packets from PROTOCOL.md. Independent of the C code on purpose.

    python make_golden.py           write the files
    python make_golden.py --check   fail if a file differs

The values are invented. They are not measurements.
"""
import struct
import sys
from pathlib import Path

HERE = Path(__file__).parent
BOOT = 0x1234ABCD
SYNTHETIC = 1


def crc16(data):
    crc = 0xFFFF
    for byte in data:
        crc ^= byte << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    return crc


assert crc16(b"123456789") == 0x29B1


def packet(kind, seq, body, session=7, epoch=1, flags=0):
    payload = struct.pack("<IIBBHI", seq, BOOT, flags, 0, epoch, session) + body
    head = struct.pack("<BBH", 4, kind, len(payload))
    return b"\xA5\x5A" + head + payload + struct.pack("<H", crc16(head + payload))


def raw(status, first):
    codes = [first, -first, 0x7FFFFF, -0x800000, 0, -1]
    return bytes(status) + b"".join((c & 0xFFFFFF).to_bytes(3, "big") for c in codes)


def synthetic(index, board):
    out = b"SYN"
    for channel in range(6 * board + 1, 6 * board + 7):
        p = index * channel % 250
        v = p if p < 125 else 250 - p
        out += (((v - 62) * 18) & 0xFFFFFF).to_bytes(3, "big")
    return out


def data_head(boards, count, mode=0, gain=12, bias=255):
    return struct.pack("<BBBBHBBB3x", boards, 21, count, 80, 250, mode, gain, bias)


BASE, EXPANSION = (0xC0, 0x00, 0x07), (0xC0, 0x00, 0x0B)
T0 = 0x0000000123456789

files = {
    "data_one_board": packet(1, 0, data_head(1, 2) + b"".join(
        struct.pack("<IQ", i, T0 + i * 320000) + raw(BASE, 1000 + i) for i in range(2))),
    # index 5 is missing: a gap inside one packet
    "data_two_boards_gap": packet(1, 1, data_head(3, 3, mode=1, gain=24, bias=6) + b"".join(
        struct.pack("<IQQ", i, T0 + i * 320000, T0 + i * 320000 + 9) + raw(BASE, i) + raw(EXPANSION, -i)
        for i in (3, 4, 6))),
    "data_two_boards_full": packet(1, 0xFFFFFFFF, data_head(3, 16) + b"".join(
        struct.pack("<IQQ", i, T0 + i * 320000, T0 + i * 320000 - 3) + raw(BASE, i) + raw(EXPANSION, i)
        for i in range(16))),
    "data_synthetic": packet(1, 2, data_head(3, 2) + b"".join(
        struct.pack("<IQQ", i, i * 320000, i * 320000 + 4) + synthetic(i, 0) + synthetic(i, 1)
        for i in (100, 101)), epoch=0, flags=SYNTHETIC),
    "stats": packet(2, 3, struct.pack(
        "<QBBBBHH20I3I2I2III", T0, 3, 0, 3, 2, 43, 0, *range(101, 121), 5, 1024, 77,
        319990, 319991, 320010, 320011, 12, 33000)),
    "config": packet(3, 4, struct.pack("<BBH", 2, 24, 0) + bytes.fromhex(
        "3D 96 C0 E8 00 50 50 50 50 50 50 00 00 00 00 00 00 00 00 00 BF 00 00 00")),
    "reply": packet(4, 5, b"OK WAKE"),
    "hello": packet(5, 6, b'{"protocol":4}', session=0, epoch=0),
    "supply": packet(6, 7, struct.pack("<BBBB6iHH6iHHI", 0, 3, 16, 2,
        4660338, 4660338, 1537912, 1537912, 4660338, 4660338, 5000, 3300,
        -1, 2, -3, 4, -5, 6, 4000, 3299, 0)),
    "state": packet(7, 8, struct.pack("<QBBHBBBBII", T0, 7, 0, 1, 2, 1, 3, 0, 0x01020304, 250)),
    "begin": packet(8, 9, struct.pack("<QBBBBHHIHH", T0, 3, 0, 12, 255, 250, 0, 20000, 44, 0)),
    "end_fault": packet(9, 10, struct.pack("<HBBQQ6I", 1, 0, 0, T0, T0 + 80000000,
        250, 244, 6, 2, 243, 0)),
    "end_invalid": packet(9, 11, struct.pack("<HBBQQ6I", 2, 1, 0, T0, T0 + 80000000,
        5, 0, 5, 0, 0xFFFFFFFF, 0)),
    "spitest": packet(10, 12, struct.pack("<BBBBII2Q2I2IIBBBB2I2I", 1, 3, 1, 2, 100000, 100000,
        19200000, 19199999, 0, 3, 0, 2, 4711, 6, 0x35, 0x34, 0, 100, 99, 98, 97)),
    "log": packet(11, 13, "Not run on hardware".encode()),
    "app": packet(12, 14, b'{"selftest":"ok"}'),
}


def text(data):
    return "\n".join(data[i:i + 16].hex(" ").upper() for i in range(0, len(data), 16)) + "\n"


def main():
    bad = []
    for name, data in files.items():
        path = HERE / f"{name}.hex"
        if "--check" in sys.argv:
            if not path.exists() or path.read_text().split() != text(data).split():
                bad.append(name)
        else:
            path.write_text(text(data), newline="\n")
    print("different: " + ", ".join(bad) if bad else f"{len(files)} golden packets")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
