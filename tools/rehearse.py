"""Practice the first-build reports without hardware, network or serial access."""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np

from compare_runs import comparison, read_run
from neuronic_recorder import proto4 as p
from neuronic_recorder.recorder import Capture
from review_bench import recording


def exercise(root, session, boards=1, *, skew=4, drop=False, shift=0, count=15520):
    """Produce the protocol's exact SYN triangle. Faults affect delivery or ticks only."""
    key = (0xDE000001, session, 0)
    capture = Capture(root, say=lambda _: None)
    chips = 1 if boards == 1 else 2
    try:
        begin = p.encode_fields(p.BEGIN, boards=boards, gain=12, bias=p.BIAS_OFF, sps=p.SPS, hold_us=20000)
        capture.feed(p.encode(p.BEGIN, 0, key, begin, p.SYNTHETIC))
        for seq, start in enumerate(range(0, count, 16), 1):
            if drop and seq == 55:
                continue
            ids = np.arange(start, min(start + 16, count), dtype=np.int64)
            ticks = session * p.TICKS_PER_S + ids * (p.TICKS_PER_S // p.SPS) + shift * (ids == 801)
            frame = p.encode_data(boards, 0, 12, p.BIAS_OFF, ids, ticks, ticks + skew,
                                  np.full((len(ids), chips), p.SYN), p.synthetic_codes(ids, chips * 6))
            capture.feed(p.encode(p.DATA, seq, key, frame, p.SYNTHETIC))
        end = p.encode_fields(p.END, end_ticks=int(ticks[-1]) + 320000, samples_read=count,
                              samples_good=count, last_good=count - 1)
        capture.feed(p.encode(p.END, seq + 1, key, end, p.SYNTHETIC))
    finally:
        capture.close()
    return capture.recordings[key].path


def rehearse(out):
    out.mkdir(parents=True, exist_ok=False)
    for name, boards in (("base", 1), ("stack", 3)):
        first = exercise(out / name, 1, boards)
        repeat = exercise(out / name, 2, boards)
        view = comparison(read_run(first), read_run(repeat), f"SYN only · {name}")
        (out / f"{name}.html").write_text(view, encoding="utf-8")
    for name, fault in (("loss", dict(drop=True)), ("skew", dict(skew=121))):
        folder = exercise(out / name, 3, 3, count=2000, **fault)
        view = recording(folder)
        if "Spectrum withheld" not in view:
            raise ValueError(f"{name} fault missed")
        (out / f"{name}.html").write_text(view, encoding="utf-8")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("out", type=Path, help="new practice folder outside the repository and real visits")
    args = cli.parse_args()
    if args.out.resolve().is_relative_to(Path(__file__).resolve().parents[1]):
        cli.error("Choose a practice folder outside the repository.")
    rehearse(args.out)
    print("SYNTHETIC only. Open base.html, stack.html, loss.html and skew.html in", args.out)
