"""Small offline challenge. Valid SIM bytes stay separate from post-decode fault exercises."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from . import proto4 as p
from .bench import ABOUT, FAIL, LIMITS, Bench, Unusable
from .dashboard import panel, render
from .offline import Epoch, json_text, require, sha256
from .recorder import Capture, Recording, replay

KEY = (0xDE000001, 1, 0)
N, BLOCK, OMIT = 2000, 16, 992
TICKS = 320000
CASES = (
    ("reference", "Known triangle", "Each simulated channel repeats a triangle at its channel number in hertz. "
     "CH10 has ten cycles per second. Every recovered code matches the independent formula."),
    ("drop", "Missing packet", "A whole packet is absent. The sample index jumps from 991 to 1008. "
     "The 16 missing samples account for 64 ms. Neither the trace nor the frequency estimate bridges the gap."),
    ("crc", "Corrupt packet", "One bit changed after the packet checksum was calculated. The decoder rejected the "
     "damaged bytes. The sample gap looks like a dropped packet, but the raw stream and CRC counter differ."),
    ("slot", "Wrong slot", "The expansion reports the base slot. The channel numbers cannot be trusted. "
     "Keep the original bytes and investigate the physical board identity before using the data."),
    ("power", "Power-good low", "The base status has GPIO2 low. GPIO1 is only the marker. All packets arrived, "
     "yet these samples cannot be accepted for a measurement."),
    ("rail", "Near the ADC rail", "CH9 reaches the minimum signed 24-bit code. It is stored exactly. "
     "Inspect the source and input range before interpreting amplitude or noise."),
    ("baseline", "Failed reference", "G1 failed at 2.00 µV RMS. Comparing 2.10 µV against it gives a small 5% "
     "increase, but an invalid reference cannot support G10. The program stops before starting the test."),
)


def _wire():
    yield p.encode(p.BEGIN, 0, KEY, p.encode_fields(p.BEGIN, boards=3, gain=12, bias=255, sps=250, hold_us=20000),
                   p.SYNTHETIC)
    for seq, start in enumerate(range(0, N, BLOCK), 1):
        ids = np.arange(start, start + BLOCK)
        base = 1284000 + TICKS * ids
        body = p.encode_data(3, 0, 12, 255, ids, base, base + 4, np.full((BLOCK, 2), p.SYN),
                             p.synthetic_codes(ids, 12))
        yield p.encode(p.DATA, seq, KEY, body, p.SYNTHETIC)
    yield p.encode(p.END, N // BLOCK + 1, KEY, p.encode_fields(
        p.END, end_ticks=1284000 + N * TICKS, samples_read=N, samples_good=N, last_good=N - 1), p.SYNTHETIC)


def _capture(out, kind, wire):
    frames = list(wire)
    i = 1 + OMIT // BLOCK
    if kind == "drop":
        del frames[i]
    if kind == "crc":
        changed = bytearray(frames[i])
        changed[100] ^= 1
        frames[i] = bytes(changed)
    capture = Capture(out / kind, say=lambda _: None)
    try:
        for frame in frames:
            capture.feed(frame)
    finally:
        capture.close()
    _, different = replay(capture.folder, out / kind / "replay", say=lambda _: None)
    require(not different, f"Replay differs from capture in {different}.")
    return Epoch(capture.recordings[KEY].path), capture.folder / "raw.bin"


def _overlay(out, kind, wire):
    # Every wire frame is a real protocol SIM frame. Status bytes and codes here
    # are injected AFTER decoding and are never given to the transport or board.
    reader = p.Reader()
    folder = out / kind
    folder.mkdir()
    packets = reader.feed(b"".join(wire)) + reader.finish()
    require(all(packet.synthetic for packet in packets), "Demo must be synthetic.")
    copy = Recording(folder, packets[0])
    copy.begin = p.decode(packets[0])
    for packet in packets[1:-1]:
        block = p.decode(packet)
        status, codes = block.status.copy(), block.codes.copy()
        if kind == "slot":
            status[(block.index >= 540) & (block.index <= 559), 1] = 0xC00007
        elif kind == "power":
            status[(block.index >= 1300) & (block.index <= 1324), 0] = 0xC00005
        elif kind == "rail":
            codes[block.index == 850, 8] = -(1 << 23)
        copy.add(block._replace(status=status, codes=codes))
    copy.end = p.decode(packets[-1])
    copy.finish({"synthetic": True, "source": "offline exercise only", "post_decode_injection": kind})
    return Epoch(copy.path)


def _failed_baseline(out):
    bench = Bench(out / "baseline", "DEMO", "stack", None, say=lambda _: None,
                  base_id="SIM-B", expansion_id="SIM-E")
    measured, proposed = 2., 2.1
    nominal = float(LIMITS["noise"].low)
    bench.judge("noise", "fictional G1", measured, nominal / ABOUT <= measured <= nominal * ABOUT)
    require(bench.checks[0]["verdict"] == FAIL, "The out-of-range G1 was accepted.")
    part = {"verdict": FAIL, "synthetic": True, "attempt_id": "exercise", "checks": bench.checks,
            "data": {"noise_uv": [measured] * 12}}
    bench.state["steps"]["G1 (stack)"] = {"attempt_id": "exercise", "all_parts": ["noise"], "parts": {"noise": part}}
    try:
        bench.bias_g10()
    except Unusable as error:
        require("G1" in str(error), "The exercise stopped for the wrong reason.")
        report = {"synthetic": True, "reference": part, "proposed_uV": proposed, "G10": "BLOCKED",
                  "reason": str(error)}
        (bench.folder / "challenge.json").write_text(json_text(report), encoding="utf-8")
        return report
    raise ValueError("A failed G1 was used as a noise reference.")


def _check(epoch, kind):
    rows = list(epoch.samples())
    index = np.array([s.index for s in rows])
    gap = kind in ("drop", "crc")
    expected = [n for n in range(N) if not gap or not OMIT <= n < OMIT + BLOCK]
    require(index.tolist() == expected, f"Unexpected indices in {kind}.")
    # Independent check of section DATA, including sign, channel order and timestamps.
    phase = (index[:, None] * np.arange(1, 13)) % 250
    wanted = (125 - np.abs(phase - 125) - 62) * 18
    if kind == "rail":
        wanted[850, 8] = -8388608
    require(np.array_equal(wanted, [s.codes for s in rows]), f"Codes differ in {kind}.")
    require(all(s.ticks == (1284000 + TICKS * s.index, 1284004 + TICKS * s.index) for s in rows),
            "Wrong timestamps.")
    m = epoch.info
    require(m["synthetic"] and not m["signal_usable"], "Simulation was classified as a measurement.")
    require(m["transport_complete"] == (not gap), "Incorrect transport verdict.")
    expected_issues = {"drop": ["sample_gaps", "lost_packets"], "crc": ["sample_gaps", "lost_packets"],
                       "slot": ["bad_status"], "power": ["bad_status"], "rail": ["near_rail"]}
    require(m["quality_issues"] == expected_issues.get(kind, []), f"Incorrect flags in {kind}.")
    require(m["status_error_words"]["slot"] == (20 if kind == "slot" else 0)
            and m["status_error_words"]["power_good_low"] == (25 if kind == "power" else 0)
            and m["samples_near_rail"] == int(kind == "rail"), "Incorrect status or rail counts.")


def demo(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=False)
    wire = list(_wire())
    cases, reports = [], []
    for kind, title, explanation in CASES:
        if kind in ("reference", "drop", "crc"):
            epoch, raw = _capture(out, kind, wire)
            source = "Raw SIM stream"
            reader = p.Reader()
            reader.feed(raw.read_bytes())
            reader.finish()
            crc = reader.crc_errors
            require(crc == int(kind == "crc"), "Unexpected CRC count.")
            origin = {"raw": raw.relative_to(out).as_posix(), "raw_sha256": sha256(raw), "replay_identical": True}
            if kind == "reference":
                reference = epoch
        elif kind == "baseline":
            epoch, source, crc = reference, "Reference + fictional G1 report", 0
            origin = {"benchmark": _failed_baseline(out)}
        else:
            epoch, source, crc = _overlay(out, kind, wire), "Post-decode exercise", 0
            origin = {"injected_after_decode": True}
        _check(epoch, kind)
        view = panel(epoch)
        if kind == "baseline":
            view["problems"] = ["failed_G1"]
            view["verdict"] = "SYNTHETIC. G10 BLOCKED · G1 failed. The reference waveform is unchanged."
        if kind != "reference":
            require(view["problems"], "Planted error went undetected.")
        cases.append({**view, "kind": kind, "title": title, "explanation": explanation, "source": source, "crc": crc})
        reports.append({"case": kind, "title": title, **origin, "crc_errors": crc, "issues": view["problems"],
                        "verdict": view["verdict"], "spans": view["spans"], "samples_checked": view["stored"],
                        "decoded": epoch.path.relative_to(out).as_posix()})
    result = {"synthetic": True, "notice": "No hardware. Original SIM packets and derived exercises are separate.",
              "cases": reports}
    (out / "results.json").write_text(json_text(result), encoding="utf-8")
    render(out, cases, challenge=True)
