"""End-to-end tests: real C firmware core + board model over TCP vs real neuronic_recorder.

1. Record with 2 boards: survives a TCP connection cut AND a transient supply fault
   with automatic restart (epoch 0 -> epoch 1). Compares EVERY sample in every CSV
   against the exact ground truth produced by the board model, verifies EVERY gap in
   gaps.csv matches the exact samples/packets lost during the TCP cut, and verifies
   `replay` reproduces the files byte for byte.
2. Run guided `bench C3` with scripted answers against the real core + board model
   and verify that the report marks checks and overall verdict as SIMULATED.

Simulation only. Nothing here has run on real hardware.
"""

from __future__ import annotations

import csv
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

ADV_DIR = Path(__file__).resolve().parent
REPO_ROOT = ADV_DIR.parents[3]
SOFTWARE_DIR = REPO_ROOT / "software"
SERVER_EXE = ADV_DIR / "build" / ("e2e_server.exe" if os.name == "nt" else "e2e_server")


def _start_server(args: list[str]) -> tuple[subprocess.Popen, int]:
    assert SERVER_EXE.is_file(), f"Missing {SERVER_EXE}; compile e2e_server first"
    proc = subprocess.Popen(
        [str(SERVER_EXE), *args],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    assert proc.stdout is not None
    line = proc.stdout.readline().strip()
    assert line.startswith("PORT "), f"Unexpected server startup line: {line!r} (stderr: {proc.stderr.read() if proc.stderr else ''})"
    return proc, int(line.split()[1])


def _run_recorder(cli_args: list[str], stdin_text: str | None = None, timeout: float = 90.0) -> subprocess.CompletedProcess:
    env = {**os.environ, "PYTHONPATH": os.pathsep.join(filter(None, (str(SOFTWARE_DIR), os.environ.get("PYTHONPATH")))), "PYTHONIOENCODING": "utf-8"}
    return subprocess.run(
        [sys.executable, "-m", "neuronic_recorder", *cli_args],
        input=stdin_text,
        capture_output=True,
        text=True,
        env=env,
        timeout=timeout,
    )


def _parse_truth(path: Path):
    samples_by_epoch: dict[tuple[int, int], dict[int, tuple]] = {}
    dropped_samples_by_epoch: dict[tuple[int, int], set[int]] = {}
    sent_samples_by_epoch: dict[tuple[int, int], set[int]] = {}
    dropped_pkt_seqs: set[int] = set()
    ends: dict[tuple[int, int], dict] = {}
    violations = None

    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if not parts:
            continue
        tag = parts[0]
        if tag == "SAMPLE":
            session, epoch, idx = int(parts[1]), int(parts[2]), int(parts[3])
            t1, t2 = int(parts[4]), int(parts[5])
            st1, st2 = parts[6], parts[7]
            sent = int(parts[8])
            codes = tuple(int(x) for x in parts[9:])
            key = (session, epoch)
            samples_by_epoch.setdefault(key, {})[idx] = (t1, t2, st1, st2, codes)
            if sent:
                sent_samples_by_epoch.setdefault(key, set()).add(idx)
            else:
                dropped_samples_by_epoch.setdefault(key, set()).add(idx)
        elif tag == "PKT_DROP":
            dropped_pkt_seqs.add(int(parts[1]))
        elif tag == "END":
            session, epoch = int(parts[1]), int(parts[2])
            ends[(session, epoch)] = {
                "cause": int(parts[3]),
                "flags": int(parts[4]),
                "read": int(parts[5]),
                "good": int(parts[6]),
                "discarded": int(parts[7]),
                "lost": int(parts[8]),
            }
        elif tag == "VIOLATIONS":
            violations = int(parts[1])
    return samples_by_epoch, sent_samples_by_epoch, dropped_samples_by_epoch, dropped_pkt_seqs, ends, violations


def _ranges_to_set(rows: list[dict], kind: str) -> set[int]:
    out: set[int] = set()
    for row in rows:
        if row["kind"] == kind:
            first, last, count = int(row["first"]), int(row["last"]), int(row["count"])
            assert count == last - first + 1
            out.update(range(first, last + 1))
    return out


def test_e2e_record_cut_and_fault_restart(tmp_path: Path) -> None:
    truth_file = tmp_path / "truth.log"
    out_dir = tmp_path / "recordings"
    out_dir.mkdir()

    proc, port = _start_server([
        "--boards", "2",
        "--speed", "25",
        "--cut-after-samples", "200",
        "--fault-after-samples", "450",
        "--truth", str(truth_file),
        "--max-wall-s", "90",
    ])
    try:
        res = _run_recorder(
            ["record", "--tcp", f"127.0.0.1:{port}", "--boards", "2", "--duration", "20", "--out", str(out_dir)],
            timeout=60.0,
        )
    finally:
        try:
            proc.wait(timeout=15.0)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()

    assert res.returncode == 0, f"recorder failed (rc={res.returncode}):\nSTDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}"

    samples_by_epoch, sent_by_epoch, dropped_by_epoch, dropped_pkt_seqs, ends, violations = _parse_truth(truth_file)
    assert violations == 0, f"Board model recorded {violations} rule violations during e2e"
    assert len(ends) >= 2, f"Expected at least 2 recordings (epoch 0 fault + epoch 1 restart), got {ends}"

    # Find capture folder
    captures = [p for p in out_dir.iterdir() if p.is_dir()]
    assert len(captures) == 1
    cap = captures[0]

    # Verify host.jsonl recorded both connection lost and connected again
    host_events = [json.loads(line)["event"] for line in (cap / "host.jsonl").read_text(encoding="utf-8").splitlines()]
    assert "connection lost" in host_events, f"Expected connection lost in host.jsonl: {host_events}"
    assert "connected again" in host_events, f"Expected connected again in host.jsonl: {host_events}"
    assert host_events[-1] == "end"

    # Check both epoch folders exist and were never joined
    rec_dirs = sorted(p for p in cap.iterdir() if p.is_dir())
    assert len(rec_dirs) == 2, f"Expected 2 separate epoch folders, got {[p.name for p in rec_dirs]}"

    total_checked_samples = 0
    for rdir in rec_dirs:
        meta = json.loads((rdir / "recording.json").read_text(encoding="utf-8"))
        key = (meta["session"], meta["epoch"])
        assert key in samples_by_epoch, f"Unexpected recording key {key}"
        assert key in ends, f"Missing END truth for {key}"
        truth_map = samples_by_epoch[key]
        truth_sent = sent_by_epoch.get(key, set())
        truth_dropped = dropped_by_epoch.get(key, set())

        # Read every single sample in samples.csv and compare bit-for-bit with model truth
        csv_indices: set[int] = set()
        with (rdir / "samples.csv").open(encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                idx = int(row["index"])
                assert idx not in csv_indices, f"Duplicate sample index {idx} in {rdir.name}"
                csv_indices.add(idx)
                assert idx in truth_map, f"CSV sample {idx} not in model truth for {key}"
                exp_t1, exp_t2, exp_st1, exp_st2, exp_codes = truth_map[idx]
                assert int(row["ticks_base"]) == exp_t1
                assert int(row["ticks_expansion"]) == exp_t2
                assert row["status_base"] == exp_st1
                assert row["status_expansion"] == exp_st2
                got_codes = tuple(int(row[f"code_ch{c}"]) for c in range(1, 13))
                assert got_codes == exp_codes, f"Sample {idx} codes mismatch: {got_codes} != {exp_codes}"
                total_checked_samples += 1

        # Verify stored samples == exactly what was sent over TCP!
        assert csv_indices == truth_sent, (
            f"Epoch {key}: CSV has {len(csv_indices)} samples vs {len(truth_sent)} sent "
            f"(missing={len(truth_sent - csv_indices)}, extra={len(csv_indices - truth_sent)})"
        )

        # Verify gaps.csv matches exact lost samples!
        with (rdir / "gaps.csv").open(encoding="utf-8") as f:
            gap_rows = list(csv.DictReader(f))
        csv_sample_gaps = _ranges_to_set(gap_rows, "samples")
        expected_missing = set(range(ends[key]["good"])) - truth_sent
        assert csv_sample_gaps == expected_missing, (
            f"Epoch {key}: gaps.csv sample gaps ({len(csv_sample_gaps)}) != truly lost ({len(expected_missing)})"
        )
        assert meta["samples_stored"] == len(truth_sent)
        assert meta["samples_missing"] == len(expected_missing)
        assert meta["end"]["cause"] == ends[key]["cause"]

        if meta["epoch"] == 0:
            assert meta["end"]["cause"] == 1, "Epoch 0 should end with RUN_OK_FELL (cause=1)"
            assert len(truth_dropped) > 0, "Epoch 0 should have truly dropped samples from TCP cut"
            assert len(csv_sample_gaps) > 0, "Epoch 0 gaps.csv should record the TCP cut gap"
            csv_pkt_gaps = _ranges_to_set(gap_rows, "packets")
            assert len(csv_pkt_gaps) > 0, "Epoch 0 gaps.csv should record lost packet sequence numbers"
            assert csv_pkt_gaps.issubset(dropped_pkt_seqs), (
                f"CSV packet gaps {csv_pkt_gaps} not subset of truly dropped {dropped_pkt_seqs}"
            )
        else:
            assert meta["end"]["cause"] == 0, "Epoch 1 should end cleanly by STOP (cause=0)"
            assert len(csv_sample_gaps) == 0, "Epoch 1 should have zero gaps"
            assert len(csv_indices) >= 200, f"Epoch 1 should have >= 200 samples, got {len(csv_indices)}"

    assert total_checked_samples >= 600

    # Verify byte-for-byte replay from raw.bin
    replay_out = tmp_path / "replayed"
    rep = _run_recorder(["replay", str(cap), "--out", str(replay_out)], timeout=30.0)
    assert rep.returncode == 0, f"replay failed:\n{rep.stdout}\n{rep.stderr}"
    assert "byte for byte" in rep.stdout


def test_e2e_bench_c3_reports_simulated(tmp_path: Path) -> None:
    bench_out = tmp_path / "bench_reports"
    bench_out.mkdir()

    proc, port = _start_server([
        "--boards", "1",
        "--speed", "30",
        "--firmware-version", "0.1-simulator",
        "--max-wall-s", "90",
    ])
    # Scripted answers for bench C3 (base):
    # 1. Is everything connected like this? -> yes
    # 2. Room temperature -> 22 C
    # 3. Instruments -> sim
    # 4. EEG supply -> 8.5 V 100 mA
    # 5. Put the meter on C24 pad 1 -> Enter
    # 6. VCAP1 at C24 pad 1 -> 1.20
    # 7. VREFP at C42 pad 1 -> 4.50
    # 8. Current of the EEG supply -> 45.0
    answers = "\n".join([
        "yes",
        "22 C",
        "simulated",
        "8.5 V, 100 mA",
        "",
        "1.20",
        "4.50",
        "45.0",
    ]) + "\n"

    try:
        res = _run_recorder(
            ["bench", "C3", "--board", "sim-base", "--tcp", f"127.0.0.1:{port}", "--out", str(bench_out)],
            stdin_text=answers,
            timeout=60.0,
        )
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5.0)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()

    # bench returns 1 when verdict is SIMULATED (only PASS returns 0)
    report_dir = bench_out / "board_sim-base"
    report_json = report_dir / "report.json"
    report_md = report_dir / "report.md"
    assert report_json.is_file(), f"Missing report.json (rc={res.returncode})\nSTDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}"
    assert report_md.is_file()

    data = json.loads(report_json.read_text(encoding="utf-8"))
    md_text = report_md.read_text(encoding="utf-8")
    c3 = data["steps"]["C3"]
    part = c3["parts"]["start"]
    assert part["synthetic"] is True
    assert part["verdict"] == "SIMULATED", f"Expected SIMULATED verdict, got {part['verdict']}: {part['checks']}"
    assert all(c["verdict"] == "SIMULATED" for c in part["checks"]), f"Not all checks SIMULATED: {part['checks']}"
    assert "SIMULATED" in md_text
    assert "**SIMULATED:" in md_text
