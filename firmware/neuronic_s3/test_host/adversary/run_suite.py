#!/usr/bin/env python3
"""Unified runner for the Neuronic A0.8 adversarial test sets (`ci` and `nightly`).

Usage:
    python run_suite.py ci        # Under 2 minutes on a normal computer
    python run_suite.py nightly   # Full suite: >1M random steps, 24h endurance, e2e, 350 mutants

Runs at most 4 heavy processes concurrently. Exit code 0 only if every part passes.
Simulation only. Nothing here has run on real hardware.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
import sys
import time

ADV_DIR = Path(__file__).resolve().parent
BUILD_DIR = ADV_DIR / "build"
EXE = ".exe" if os.name == "nt" else ""


def _run(label: str, cmd: list[str], cwd: Path = ADV_DIR, timeout: float = 600.0) -> tuple[str, int, float, str]:
    t0 = time.monotonic()
    try:
        proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        dt = time.monotonic() - t0
        out = (proc.stdout + ("\n" + proc.stderr if proc.stderr else "")).strip()
        return label, proc.returncode, dt, out
    except subprocess.TimeoutExpired:
        return label, 124, time.monotonic() - t0, "TIMEOUT"


# Every bench step against the real core. The three parts together are the whole file.
_PARTS = "noise_steps or arrives", "E4 or E7 or C4"
BENCH = [(f"bench steps, real core, part {number}",
          [sys.executable, "-m", "pytest", "-q", "test_bench_real_core.py", "-k", which], 90.0)
         for number, which in enumerate((_PARTS[0], f"not ({_PARTS[0]}) and ({_PARTS[1]})", f"not ({' or '.join(_PARTS)})"), 1)]


def _run_parallel(tasks: list[tuple[str, list[str], float]], max_workers: int = 4) -> bool:
    ok = True
    with ThreadPoolExecutor(max_workers=min(4, max_workers)) as pool:
        futs = [pool.submit(_run, label, cmd, ADV_DIR, to) for label, cmd, to in tasks]
        for fut in futs:
            label, rc, dt, out = fut.result()
            status = "PASS" if rc == 0 else f"FAIL(rc={rc})"
            print(f"[{status}] {label} ({dt:.1f}s)", flush=True)
            if rc != 0:
                ok = False
                print(out, flush=True)
            elif out:
                # Print compact summary lines
                for line in out.splitlines():
                    if line.startswith(("ok ", "adversary_tests:", "mutate:", "===", "  total:", "  no_compile:", "  killed:", "  survived:", "=== ")):
                        print(f"    {line}", flush=True)
    return ok


def mutation_task(name: str, count: int, limit: int, timeout: float):
    """Retain the actual changed statements, including surviving cases on a passing run."""
    report = BUILD_DIR / f"mutations-{name}.json"
    report.unlink(missing_ok=True)
    label = f"mutate {name} ({count} mutants, seed 20261224)"
    args = [sys.executable, "mutate.py", "--seed", "20261224", "--count", str(count), "--jobs", "4",
            "--max-survivors", str(limit), "--json-out", str(report)]
    return label, args, timeout


def run_ci() -> int:
    t0 = time.monotonic()
    print("=== Neuronic A0.8 adversary: CI set ===", flush=True)
    ok = True

    # 1. Targeted tests
    ok &= _run_parallel([
        ("adversary_tests", [str(BUILD_DIR / f"adversary_tests{EXE}")], 30.0),
    ], max_workers=1)

    # 2. Random life (200k steps) + 4 parallel wrap slices of long_run (30 min each = 2h across all 32-bit wraps)
    ok &= _run_parallel([
        ("random_life (200k steps)", [str(BUILD_DIR / f"random_life{EXE}"), "--seed", "20261224", "--runs", "40", "--steps", "5000"], 60.0),
        ("long_run slice 0 (30m, 32-bit tick wrap)", [str(BUILD_DIR / f"long_run{EXE}"), "--slice", "0", "--seconds", "1800"], 60.0),
        ("long_run slice 1 (30m, 31-bit tick wrap)", [str(BUILD_DIR / f"long_run{EXE}"), "--slice", "1", "--seconds", "1800"], 60.0),
        ("long_run slice 2 (30m, 32-bit us wrap)", [str(BUILD_DIR / f"long_run{EXE}"), "--slice", "2", "--seconds", "1800"], 60.0),
    ], max_workers=4)

    ok &= _run_parallel([
        ("long_run slice 3 (30m, 32-bit ms wrap)", [str(BUILD_DIR / f"long_run{EXE}"), "--slice", "3", "--seconds", "1800"], 60.0),
        ("e2e + recorder adversary (pytest)", [sys.executable, "-m", "pytest", "-q", "test_e2e.py", "test_recorder_adversary.py"], 90.0),
        *BENCH,
    ], max_workers=4)

    # 3. Quick mutation smoke check across all 7 files (35 mutants, 4 workers)
    ok &= _run_parallel([
        mutation_task("sample", 35, 2, 240.0),
    ], max_workers=1)

    dt = time.monotonic() - t0
    print(f"=== CI set {'PASSED' if ok else 'FAILED'} in {dt:.1f} s ===", flush=True)
    return 0 if ok else 1


def run_nightly() -> int:
    t0 = time.monotonic()
    print("=== Neuronic A0.8 adversary: NIGHTLY set ===", flush=True)
    ok = True

    # 1. Targeted tests
    ok &= _run_parallel([
        ("adversary_tests", [str(BUILD_DIR / f"adversary_tests{EXE}")], 30.0),
    ], max_workers=1)

    # 2. Random life: 1,100,000 steps across 4 seeds in parallel
    ok &= _run_parallel([
        ("random_life seed=20261224 (300k steps)", [str(BUILD_DIR / f"random_life{EXE}"), "--seed", "20261224", "--runs", "60", "--steps", "5000"], 120.0),
        ("random_life seed=1337 (300k steps)", [str(BUILD_DIR / f"random_life{EXE}"), "--seed", "1337", "--runs", "60", "--steps", "5000"], 120.0),
        ("random_life seed=424242 (250k steps)", [str(BUILD_DIR / f"random_life{EXE}"), "--seed", "424242", "--runs", "50", "--steps", "5000"], 120.0),
        ("random_life seed=987654321 (250k steps)", [str(BUILD_DIR / f"random_life{EXE}"), "--seed", "987654321", "--runs", "50", "--steps", "5000"], 120.0),
    ], max_workers=4)

    # 3. Full 24-hour endurance recording: 4 slices x 6 hours (21600 s) in parallel
    ok &= _run_parallel([
        (f"long_run slice {s} (6h = 21600s)", [str(BUILD_DIR / f"long_run{EXE}"), "--slice", str(s), "--seconds", "21600"], 180.0)
        for s in range(4)
    ], max_workers=4)

    # 4. End-to-end TCP + real neuronic_recorder + bench SIMULATED + recorder adversary
    ok &= _run_parallel([
        ("e2e + recorder adversary (pytest)", [sys.executable, "-m", "pytest", "-q", "test_e2e.py", "test_recorder_adversary.py"], 120.0),
        *BENCH,
    ], max_workers=4)

    # 5. Full 350-mutant mutation check across all 7 core files (4 workers)
    ok &= _run_parallel([
        mutation_task("full", 350, 12, 1200.0),
    ], max_workers=1)

    dt = time.monotonic() - t0
    print(f"=== NIGHTLY set {'PASSED' if ok else 'FAILED'} in {dt:.1f} s ===", flush=True)
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser(description="Run Neuronic A0.8 adversarial test sets.")
    ap.add_argument("suite", choices=("ci", "nightly"))
    args = ap.parse_args()
    return run_ci() if args.suite == "ci" else run_nightly()


if __name__ == "__main__":
    sys.exit(main())
