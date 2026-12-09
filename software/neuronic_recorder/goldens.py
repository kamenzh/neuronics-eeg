"""Protocol v3 golden packets, built only from the Python encoder.

`python -m neuronic_recorder.goldens <dir>` writes the fixtures that the C host tests
(firmware/neuronic_p4/test_host/test_core.c) compare against byte for byte, so the C
encoder and this independent encoder are checked against the same bytes. The Python tests
regenerate them and fail if the checked-in files drift.

The sample values follow one documented pattern so the C test can rebuild the same inputs:

- session 0x78563412, epoch 0x0102;
- frame k: DRDY index 1000 + k, t_us 0x0102030405060708 + 4000 k, flags FLAG_CYCLE[k % 10];
- device in slot s: status C0 00 ((code(s) << 2) | 0b10 | (k & 1)), code(1..3) = 01, 10, 11
  (A0.5: status C0 00 00);
- channel c of that device: ((k + 1) * 0x010203 * s + c * 0x111), negated when c is odd,
  as a 24-bit two's-complement big-endian value.
"""

from __future__ import annotations

import sys
from pathlib import Path

from .protocol import (
    ADS1299_6_FRAME_BYTES,
    ADS1299_8_FRAME_BYTES,
    MVDD_AVDD_LOW,
    MVDD_READ_FAILED,
    PROTOCOL_V3,
    TYPE_DATA,
    TYPE_MVDD,
    TYPE_REGDUMP,
    TYPE_STATS,
    VARIANT_A05,
    VARIANT_A07,
    MvddEntry,
    MvddReport,
    RawFrame,
    StatsV3,
    device_frame,
    encode_data_v3,
    encode_mvdd,
    encode_packet,
    encode_regdump_v3,
    encode_stats_v3,
    slots_from_bitmap,
    v3_max_frames,
)

SESSION_ID = 0x78563412
EPOCH = 0x0102
FIRST_INDEX = 1000
FIRST_T_US = 0x0102030405060708
PERIOD_US = 4000
FLAG_CYCLE = (0x00, 0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, 0xFF)


def sample_code(k: int, slot: int, channel: int) -> int:
    value = ((k + 1) * 0x010203 * slot + channel * 0x111) & 0x7FFFFF
    return -value if channel % 2 else value


def sample_raw(k: int, variant: int, slot_bitmap: int) -> bytes:
    if variant == VARIANT_A05:
        return device_frame(b"\xC0\x00\x00", [sample_code(k, 1, c) for c in range(8)])
    raw = b""
    for slot in slots_from_bitmap(slot_bitmap):
        nibble = (slot << 2) | 0b10 | (k & 1)
        raw += device_frame(bytes((0xC0, 0x00, nibble)), [sample_code(k, slot, c) for c in range(6)])
    return raw


def sample_frames(count: int, variant: int, slot_bitmap: int) -> list[RawFrame]:
    return [
        RawFrame(
            drdy_index=FIRST_INDEX + k,
            device_t_us=FIRST_T_US + PERIOD_US * k,
            flags=FLAG_CYCLE[k % len(FLAG_CYCLE)],
            raw=sample_raw(k, variant, slot_bitmap),
        )
        for k in range(count)
    ]


def data_packet(variant: int, slot_bitmap: int, count: int) -> bytes:
    device_bytes = ADS1299_8_FRAME_BYTES if variant == VARIANT_A05 else ADS1299_6_FRAME_BYTES
    payload = encode_data_v3(
        SESSION_ID, EPOCH, variant, slot_bitmap, device_bytes, sample_frames(count, variant, slot_bitmap)
    )
    return encode_packet(TYPE_DATA, payload, version=PROTOCOL_V3)


def sample_stats() -> StatsV3:
    return StatsV3(
        session_id=SESSION_ID,
        uptime_us=FIRST_T_US,
        drdy_isr_count=100000,
        frames_read=99990,
        frames_sent=99980,
        queue_drops=1,
        late_reads=2,
        status_errors=3,
        spi_errors=4,
        tx_errors=5,
        queue_depth=9,
        queue_capacity=1024,
        battery_mv=-1,
        epoch=EPOCH,
        reinits=0x0201,
        drdy_timeouts=6,
        period_anomalies=7,
        frames_discarded=8,
        recovery_attempts_failed=9,
        variant=VARIANT_A07,
        slot_bitmap=0x07,
        session_flags=0x09,
        slot_status_bad=(10, 11, 12),
        slot_mismatch=(13, 14, 15),
        slot_gpio2_low=(16, 17, 18),
        slot_stalled=(19, 20, 21),
        mark_disagree=22,
        ref_faults=0x01020304,
    )


def sample_mvdd() -> MvddReport:
    # AVDD 5.000 V and DVDD 3.300 V through the internal dividers (SBAS499C 9.3.1.1.4 p.21):
    # code = V / 4.5 * 2^23 (Table 9 p.38).
    return MvddReport(
        session_id=SESSION_ID,
        epoch=EPOCH,
        phase=1,
        frames_averaged=16,
        entries=(
            MvddEntry(slot=1, flags=0, avdd_code=4660337, dvdd_code=1537911, avdd_mv=5000, dvdd_mv=3300),
            MvddEntry(slot=2, flags=MVDD_AVDD_LOW, avdd_code=4380717, dvdd_code=1537911, avdd_mv=4700, dvdd_mv=3300),
            MvddEntry(slot=3, flags=MVDD_READ_FAILED, avdd_code=-2, dvdd_code=-3, avdd_mv=0, dvdd_mv=0),
        ),
    )


def golden_packets() -> dict[str, bytes]:
    max_n3 = v3_max_frames(0x07, ADS1299_6_FRAME_BYTES)
    return {
        "data_v3_n1.hex": data_packet(VARIANT_A07, 0x01, 2),
        "data_v3_n2_gap.hex": data_packet(VARIANT_A07, 0x05, 2),
        "data_v3_n3_full.hex": data_packet(VARIANT_A07, 0x07, max_n3),
        "data_v3_a05.hex": data_packet(VARIANT_A05, 0x01, 1),
        "stats_v3_sample.hex": encode_packet(TYPE_STATS, encode_stats_v3(sample_stats()), version=PROTOCOL_V3),
        "regdump_v3_slot2.hex": encode_packet(
            TYPE_REGDUMP, encode_regdump_v3(SESSION_ID, EPOCH, 2, bytes(range(24))), version=PROTOCOL_V3
        ),
        "mvdd_v3_sample.hex": encode_packet(TYPE_MVDD, encode_mvdd(sample_mvdd()), version=PROTOCOL_V3),
    }


def to_hex(data: bytes) -> str:
    lines = [" ".join(f"{byte:02X}" for byte in data[i : i + 16]) for i in range(0, len(data), 16)]
    return "\n".join(lines) + "\n"


def from_hex(text: str) -> bytes:
    return bytes.fromhex("".join(ch for ch in text if ch in "0123456789abcdefABCDEF"))


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).resolve().parents[2] / "firmware/neuronic_p4/test_host/golden"
    for name, packet in golden_packets().items():
        (out / name).write_text(to_hex(packet), encoding="ascii", newline="\n")
        print(f"{name}: {len(packet)} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
