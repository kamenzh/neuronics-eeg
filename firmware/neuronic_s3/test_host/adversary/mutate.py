#!/usr/bin/env python3
"""Mutation tester for Neuronic A0.8 firmware core (components/neuronic_core/src/*.c).

Generates single-site mutations spread across all core .c files (chosen by a printed
seed):
  - comparison turned (== <-> !=, < <-> >=, <= <-> >) or off-by-one (< <-> <=, > <-> >=)
  - logical operator swapped (&& <-> ||)
  - numeric/hex constant changed (+1, -1, 0 <-> 1)
  - statement function call removed
  - if condition forced false / true (removing the guarded branch or guard)

Precompiles unmodified object files once in a temporary directory, compiles only the
mutated .c file per mutant, and runs the full existing host suite plus adversarial tests
with per-test timeouts and at most 4 workers in parallel. Never modifies repository files.

Simulation only. Nothing here has run on real hardware.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
import json
import os
from pathlib import Path
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time

ADV_DIR = Path(__file__).resolve().parent
HOST_DIR = ADV_DIR.parent
CORE_DIR = HOST_DIR.parent / "components" / "neuronic_core"
CORE_SRC_DIR = CORE_DIR / "src"
CORE_INC_DIR = CORE_DIR / "include"
SIM_DIR = HOST_DIR / "sim"
APP_DIR = HOST_DIR.parent / "components" / "neuronic_app"

EXE = ".exe" if os.name == "nt" else ""


@dataclass(frozen=True)
class Mutant:
    mid: int
    rel_file: str
    line_no: int
    kind: str
    original: str
    mutated: str


def _strip_comments_and_strings(line: str) -> list[tuple[int, int]]:
    """Return list of (start, end) character spans in `line` that are code (outside strings/comments)."""
    spans: list[tuple[int, int]] = []
    i, n = 0, len(line)
    cur_start: int | None = None
    in_str: str | None = None
    while i < n:
        ch = line[i]
        if in_str is not None:
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == in_str:
                in_str = None
            i += 1
            continue
        if ch == "/" and i + 1 < n and line[i + 1] == "/":
            break
        if ch == "/" and i + 1 < n and line[i + 1] == "*":
            if cur_start is not None:
                spans.append((cur_start, i))
                cur_start = None
            end = line.find("*/", i + 2)
            if end < 0:
                break
            i = end + 2
            continue
        if ch in ('"', "'"):
            if cur_start is not None:
                spans.append((cur_start, i))
                cur_start = None
            in_str = ch
            i += 1
            continue
        if cur_start is None:
            cur_start = i
        i += 1
    if cur_start is not None:
        spans.append((cur_start, i))
    return spans


def _in_spans(pos: int, spans: list[tuple[int, int]]) -> bool:
    return any(s <= pos < e for s, e in spans)


def discover_candidates(src_path: Path) -> list[tuple[int, str, str, str]]:
    """Find all candidate single-line mutations in a C file: (line_no, kind, orig, mutated)."""
    lines = src_path.read_text(encoding="utf-8").splitlines()
    candidates: list[tuple[int, str, str, str]] = []
    in_block_comment = False

    for idx, line in enumerate(lines, 1):
        stripped = line.strip()
        if in_block_comment:
            if "*/" in stripped:
                in_block_comment = False
            continue
        if stripped.startswith("/*"):
            if "*/" not in stripped:
                in_block_comment = True
            continue
        if not stripped or stripped.startswith("//") or stripped.startswith("#"):
            continue
        if "_Static_assert" in stripped or stripped.startswith("typedef ") or stripped.startswith("struct "):
            continue
        if stripped.startswith("enum ") or stripped.startswith("static const ") or stripped.startswith("const "):
            # Still allow constants inside lookup tables only carefully; skip type/table headers
            if "{" in stripped or "=" not in stripped:
                continue

        spans = _strip_comments_and_strings(line)
        if not spans:
            continue

        # 1. Comparison turned or off-by-one
        for m in re.finditer(r"(==|!=|<=|>=|<|>)", line):
            op = m.group(1)
            pos = m.start()
            if not _in_spans(pos, spans):
                continue
            # Avoid ->, <<, >>, <<= , >>=
            if op in ("<", ">"):
                prev_c = line[pos - 1] if pos > 0 else ""
                next_c = line[pos + 1] if pos + 1 < len(line) else ""
                if op == ">" and prev_c == "-":
                    continue
                if prev_c == op or next_c == op or next_c == "=":
                    continue
            replacements: list[tuple[str, str]] = []
            if op == "==":
                replacements = [("cmp_flip", "!=")]
            elif op == "!=":
                replacements = [("cmp_flip", "==")]
            elif op == "<":
                replacements = [("cmp_off1", "<="), ("cmp_flip", ">=")]
            elif op == "<=":
                replacements = [("cmp_off1", "<"), ("cmp_flip", ">")]
            elif op == ">":
                replacements = [("cmp_off1", ">="), ("cmp_flip", "<=")]
            elif op == ">=":
                replacements = [("cmp_off1", ">"), ("cmp_flip", "<")]
            for kind, rep in replacements:
                mut = line[:pos] + rep + line[m.end():]
                candidates.append((idx, kind, line, mut))

        # 2. Logical && <-> ||
        for m in re.finditer(r"(&&|\|\|)", line):
            pos = m.start()
            if not _in_spans(pos, spans):
                continue
            rep = "||" if m.group(1) == "&&" else "&&"
            mut = line[:pos] + rep + line[m.end():]
            candidates.append((idx, "logic_swap", line, mut))

        # 3. Numeric / hex constant changed
        for m in re.finditer(r"\b(0x[0-9A-Fa-f]+|[0-9]+)([uUlL]*)\b", line):
            pos = m.start()
            if not _in_spans(pos, spans):
                continue
            # Skip case labels (changing case label causes duplicate case compile errors often,
            # though still valid to test occasionally; skip array sizes in declarations)
            prefix = line[:pos].rstrip()
            if prefix.endswith("[") or prefix.endswith("case"):
                continue
            raw_num, suf = m.group(1), m.group(2)
            val = int(raw_num, 16) if raw_num.lower().startswith("0x") else int(raw_num, 10)
            if raw_num.lower().startswith("0x"):
                new_val = (val ^ 1) if val != 0 else 1
                rep = f"0x{new_val:X}{suf}"
            else:
                new_val = 1 if val == 0 else (0 if val == 1 else val + 1)
                rep = f"{new_val}{suf}"
            mut = line[:pos] + rep + line[m.end():]
            candidates.append((idx, "const_change", line, mut))

        # 4. If-line removed (condition forced false, or forced true)
        m_if = re.match(r"^(\s*(?:}\s*else\s+)?if\s*)\((.+)\)(\s*\{?\s*)$", line)
        if m_if and "else if" not in m_if.group(1):
            # Force branch never taken
            mut_false = f"{m_if.group(1)}(0){m_if.group(3)}"
            candidates.append((idx, "if_false", line, mut_false))
            # Force branch always taken
            mut_true = f"{m_if.group(1)}(1){m_if.group(3)}"
            candidates.append((idx, "if_true", line, mut_true))

        # 5. Standalone function call statement removed
        m_call = re.match(r"^(\s*)(?:\(void\)\s*)?([A-Za-z_][A-Za-z0-9_]*\s*\([^;]*\))\s*;\s*$", line)
        if m_call:
            fname = m_call.group(2).split("(")[0].strip()
            if fname not in ("return", "if", "while", "for", "switch", "sizeof"):
                mut_rm = f"{m_call.group(1)}((void)0);"
                candidates.append((idx, "call_remove", line, mut_rm))

    return candidates


def select_mutants(count: int, seed: int) -> list[Mutant]:
    """Deterministically pick `count` mutants spread across all core src/*.c files."""
    rng = random.Random(seed)
    c_files = sorted(CORE_SRC_DIR.glob("*.c"))
    per_file: dict[str, list[tuple[int, str, str, str]]] = {}
    for p in c_files:
        cands = discover_candidates(p)
        rng.shuffle(cands)
        per_file[p.name] = cands

    # Proportional allocation with guaranteed minimum per file so every file gets good coverage
    total_cands = sum(len(v) for v in per_file.values())
    selected: list[Mutant] = []
    # First round-robin across all files & mutation kinds
    used_idx = {name: 0 for name in per_file}
    file_names = list(per_file.keys())
    mid = 1
    while len(selected) < count:
        progressed = False
        for name in file_names:
            if len(selected) >= count:
                break
            cands = per_file[name]
            if used_idx[name] < len(cands):
                line_no, kind, orig, mut = cands[used_idx[name]]
                used_idx[name] += 1
                selected.append(Mutant(mid, name, line_no, kind, orig, mut))
                mid += 1
                progressed = True
        if not progressed:
            break
    if len(selected) < count:
        print(f"Note: only {len(selected)} unique candidates available (requested {count}, total={total_cands})")
    return selected


def _gcc_env() -> dict[str, str]:
    return dict(os.environ)


def _run(cmd: list[str], cwd: Path, env: dict[str, str], timeout: float) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, timeout=timeout)
        return p.returncode, (p.stdout + "\n" + p.stderr).strip()
    except subprocess.TimeoutExpired:
        return -999, "TIMEOUT"


def precompile_objects(work: Path, env: dict[str, str]) -> dict[str, Path]:
    """Compile all unmodified core, sim, unit-test and adversary object files once."""
    obj_dir = work / "obj"
    obj_dir.mkdir(parents=True, exist_ok=True)
    objs: dict[str, Path] = {}

    common_flags = ["gcc", "-std=c11", "-Wall", "-Wextra", "-Werror", "-O2", f"-I{CORE_INC_DIR}", f"-I{CORE_SRC_DIR}"]
    ub_flags = ["gcc", "-std=c11", "-Wall", "-Wextra", "-Werror", "-O1", "-g",
                "-fsanitize=undefined", "-fsanitize-undefined-trap-on-error",
                f"-I{CORE_INC_DIR}", f"-I{CORE_SRC_DIR}"]

    # Core .c files (O2 and UBSan)
    for cfile in sorted(CORE_SRC_DIR.glob("*.c")):
        o_fast = obj_dir / f"core_{cfile.stem}.o"
        rc, out = _run([*common_flags, "-c", str(cfile), "-o", str(o_fast)], work, env, 30)
        if rc != 0:
            raise RuntimeError(f"Precompile failed for {cfile}: {out}")
        objs[f"core:{cfile.name}"] = o_fast

        o_ub = obj_dir / f"core_ub_{cfile.stem}.o"
        rc, out = _run([*ub_flags, "-c", str(cfile), "-o", str(o_ub)], work, env, 30)
        if rc != 0:
            raise RuntimeError(f"UBSan precompile failed for {cfile}: {out}")
        objs[f"core_ub:{cfile.name}"] = o_ub

    # Existing unit test harnesses (O2 and UBSan)
    for src in (*(c for c in sorted(HOST_DIR.glob("*.c")) if c.name != "test_stack.c"), *sorted(APP_DIR.glob("src/*.c"))):
        name = src.name
        o_f = obj_dir / f"host_{src.stem}.o"
        rc, out = _run([*common_flags, f"-I{HOST_DIR}", f"-I{APP_DIR / 'include'}", "-c", str(src), "-o", str(o_f)], work, env, 30)
        if rc != 0:
            raise RuntimeError(f"Precompile failed for {src}: {out}")
        objs[f"host:{name}"] = o_f

        o_u = obj_dir / f"host_ub_{src.stem}.o"
        rc, out = _run([*ub_flags, f"-I{HOST_DIR}", f"-I{APP_DIR / 'include'}", "-c", str(src), "-o", str(o_u)], work, env, 30)
        if rc != 0:
            raise RuntimeError(f"UBSan precompile failed for {src}: {out}")
        objs[f"host_ub:{name}"] = o_u

    # Board simulator + stack test + adversary tests
    sim_o = obj_dir / "sim_board.o"
    rc, out = _run([*common_flags, "-c", str(SIM_DIR / "sim_board.c"), "-o", str(sim_o)], work, env, 30)
    if rc != 0:
        raise RuntimeError(f"Precompile failed for sim_board.c: {out}")
    objs["sim"] = sim_o

    stack_o = obj_dir / "test_stack.o"
    rc, out = _run([*common_flags, f"-I{HOST_DIR}", "-c", str(HOST_DIR / "test_stack.c"), "-o", str(stack_o)], work, env, 30)
    if rc != 0:
        raise RuntimeError(f"Precompile failed for test_stack.c: {out}")
    objs["stack"] = stack_o

    rl_o = obj_dir / "random_life.o"
    rc, out = _run([*common_flags, f"-I{ADV_DIR}", "-c", str(ADV_DIR / "random_life.c"), "-o", str(rl_o)], work, env, 30)
    if rc != 0:
        raise RuntimeError(f"Precompile failed for random_life.c: {out}")
    objs["random_life"] = rl_o

    adv_src = ADV_DIR / "adversary_tests.c"
    if adv_src.is_file():
        adv_o = obj_dir / "adversary_tests.o"
        rc, out = _run([*common_flags, f"-I{ADV_DIR}", "-c", str(adv_src), "-o", str(adv_o)], work, env, 30)
        if rc != 0:
            raise RuntimeError(f"Precompile failed for adversary_tests.c: {out}")
        objs["adversary_tests"] = adv_o

    return objs


ALL_FAST_TESTS = [
    "regs", "protocol", "command", "stream", "start", "identity", "no_board", "one_board",
    "recording", "disturbances", "slow_task", "restarts", "bias", "bench", "sim",
    "commands", "run_ok_everywhere", "limits",
]

FAST_FIRST = {
    "regs.c": ["regs"],
    "protocol.c": ["protocol"],
    "command.c": ["command", "commands"],
    "stream.c": ["stream"],
    "board.c": ["start", "identity", "no_board", "one_board", "bench"],
    "sampling.c": ["recording", "disturbances", "slow_task"],
    "core.c": ["start", "recording", "restarts", "bias", "bench", "sim", "commands", "disturbances"],
}


def _link(cmd: list[str], cwd: Path, env: dict[str, str]) -> None:
    """What compiles must also link. If not, this tool misses a file, and that must never look like a result."""
    rc, out = _run(cmd, cwd, env, 60)
    if rc != 0:
        raise RuntimeError(f"Link failed: {out[-1500:]}")


def check_unchanged(work: Path, objs: dict[str, Path], env: dict[str, str], timeout_s: float, jobs: int) -> None:
    """The unchanged core must pass every stage. Otherwise every mistake would count as found."""
    same = []
    for number, cfile in enumerate(sorted(CORE_SRC_DIR.glob("*.c"))):
        line = cfile.read_text(encoding="utf-8").splitlines()[0]
        same.append(Mutant(-1 - number, cfile.name, 1, "unchanged", line, line))
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        for result in pool.map(lambda m: eval_mutant(m, work, objs, env, timeout_s), same):
            if result["status"] != "survived":
                raise RuntimeError(f"The unchanged {result['mutant'].rel_file} does not pass: {result}")
    print(f"mutate: the unchanged core passes every stage ({len(same)} files)", flush=True)


def eval_mutant(mutant: Mutant, work: Path, objs: dict[str, Path], env: dict[str, str], timeout_s: float) -> dict:
    """Compile and test one mutant in an isolated subdirectory."""
    mdir = work / f"m_{mutant.mid}"
    mdir.mkdir(parents=True, exist_ok=True)
    try:
        orig_path = CORE_SRC_DIR / mutant.rel_file
        lines = orig_path.read_text(encoding="utf-8").splitlines()
        lines[mutant.line_no - 1] = mutant.mutated
        mut_c = mdir / mutant.rel_file
        mut_c.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")

        # Compile mutated file (-Wall -Wextra -Werror so warnings/broken code count as no_compile)
        mut_o = mdir / "mut.o"
        rc, _ = _run(
            ["gcc", "-std=c11", "-Wall", "-Wextra", "-Werror", "-O2",
             f"-I{CORE_INC_DIR}", f"-I{CORE_SRC_DIR}", "-c", str(mut_c), "-o", str(mut_o)],
            mdir, env, 20,
        )
        if rc != 0:
            return {"mutant": mutant, "status": "no_compile", "killed_by": "compile"}

        core_objs = [mut_o if name == f"core:{mutant.rel_file}" else path
                     for name, path in objs.items() if name.startswith("core:")]

        # Stage 1a: Targeted fast unit tests for this file (kills ~80% in <0.2s)
        fast_exe = mdir / f"fast{EXE}"
        host_objs = [path for name, path in objs.items() if name.startswith("host:")]
        _link(["gcc", "-O2", *[str(p) for p in core_objs], *[str(p) for p in host_objs],
                      "-o", str(fast_exe), "-pthread"], mdir, env)
        first_tests = FAST_FIRST.get(mutant.rel_file, [])
        if first_tests:
            rc, _ = _run([str(fast_exe), *first_tests], HOST_DIR, env, timeout_s)
            if rc != 0:
                return {"mutant": mutant, "status": "killed", "killed_by": "timeout:fast" if rc == -999 else "fast"}

        # Stage 1b: Remaining host unit tests (except slowest 'limits' until after cheap tests)
        rest_fast = [t for t in ALL_FAST_TESTS if t not in first_tests and t != "limits"]
        if rest_fast:
            rc, _ = _run([str(fast_exe), *rest_fast], HOST_DIR, env, timeout_s)
            if rc != 0:
                return {"mutant": mutant, "status": "killed", "killed_by": "timeout:fast" if rc == -999 else "fast"}

        # Stage 2: Our targeted adversary tests (very fast, ~0.1s)
        if "adversary_tests" in objs:
            adv_exe = mdir / f"adv{EXE}"
            _link(["gcc", "-O2", *[str(p) for p in core_objs], str(objs["sim"]), str(objs["adversary_tests"]),
                          "-o", str(adv_exe), "-lm"], mdir, env)
            rc, _ = _run([str(adv_exe)], ADV_DIR, env, timeout_s)
            if rc != 0:
                return {"mutant": mutant, "status": "killed", "killed_by": "timeout:adv" if rc == -999 else "adv"}

        # Stage 1c: Slowest unit test 'limits' (1.7s)
        rc, _ = _run([str(fast_exe), "limits"], HOST_DIR, env, timeout_s)
        if rc != 0:
            return {"mutant": mutant, "status": "killed", "killed_by": "timeout:limits" if rc == -999 else "fast:limits"}

        # Stage 3: Existing stack test against independent board model (20 moments/fault)
        stack_exe = mdir / f"stack{EXE}"
        _link(["gcc", "-O2", *[str(p) for p in core_objs], str(objs["sim"]), str(objs["stack"]),
                      "-o", str(stack_exe), "-lm"], mdir, env)
        rc, _ = _run([str(stack_exe), "20", "1"], HOST_DIR, env, timeout_s)
        if rc != 0:
            return {"mutant": mutant, "status": "killed", "killed_by": "timeout:stack" if rc == -999 else "stack"}

        # Stage 4: Our random_life adversary
        rl_exe = mdir / f"rl{EXE}"
        _link(["gcc", "-O2", *[str(p) for p in core_objs], str(objs["sim"]), str(objs["random_life"]),
                      "-o", str(rl_exe), "-lm"], mdir, env)
        rc, _ = _run([str(rl_exe), "--seed", "20261224", "--runs", "6", "--steps", "1500"], ADV_DIR, env, timeout_s)
        if rc != 0:
            return {"mutant": mutant, "status": "killed", "killed_by": "timeout:rl" if rc == -999 else "random_life"}

        # Stage 5: UBSan checked unit tests
        mut_ub_o = mdir / "mut_ub.o"
        rc, _ = _run(
            ["gcc", "-std=c11", "-Wall", "-Wextra", "-Werror", "-O1", "-g",
             "-fsanitize=undefined", "-fsanitize-undefined-trap-on-error",
             f"-I{CORE_INC_DIR}", f"-I{CORE_SRC_DIR}", "-c", str(mut_c), "-o", str(mut_ub_o)],
            mdir, env, 20,
        )
        if rc == 0:
            ub_core = [mut_ub_o if name == f"core_ub:{mutant.rel_file}" else path
                       for name, path in objs.items() if name.startswith("core_ub:")]
            ub_host = [path for name, path in objs.items() if name.startswith("host_ub:")]
            ub_exe = mdir / f"checked{EXE}"
            _link(["gcc", "-O1", "-fsanitize=undefined", "-fsanitize-undefined-trap-on-error",
                          *[str(p) for p in ub_core], *[str(p) for p in ub_host],
                          "-o", str(ub_exe), "-pthread"], mdir, env)
            rc, _ = _run([str(ub_exe)], HOST_DIR, env, timeout_s * 2.0)
            if rc != 0:
                return {"mutant": mutant, "status": "killed", "killed_by": "timeout:ubsan" if rc == -999 else "ubsan"}

        return {"mutant": mutant, "status": "survived", "killed_by": ""}
    finally:
        shutil.rmtree(mdir, ignore_errors=True)


def main() -> int:
    ap = argparse.ArgumentParser(description="Mutation test Neuronic A0.8 firmware core.")
    ap.add_argument("--seed", type=int, default=20261224, help="PRNG seed for selecting mutations")
    ap.add_argument("--count", type=int, default=320, help="Number of mutations to run (>= 300 for full run)")
    ap.add_argument("--jobs", type=int, default=4, help="Parallel workers (capped at 4)")
    ap.add_argument("--timeout", type=float, default=15.0, help="Per-test timeout in seconds")
    ap.add_argument("--json-out", type=Path, help="Optional JSON report path")
    ap.add_argument("--survivors-from", type=Path, help="Re-evaluate only survivors listed in a previous JSON report")
    ap.add_argument("--ids", type=str, help="Comma-separated mutant IDs to run (e.g. 188,232,258)")
    ap.add_argument("--max-survivors", type=int, default=-1, help="Exit non-zero if survivors exceed this limit")
    args = ap.parse_args()

    jobs = max(1, min(4, args.jobs))
    t0 = time.monotonic()
    mutants = select_mutants(args.count, args.seed)
    if args.survivors_from:
        prev = json.loads(args.survivors_from.read_text(encoding="utf-8"))
        keep_ids = {int(s["id"]) for s in prev["survivors"]}
        mutants = [m for m in mutants if m.mid in keep_ids]
    if args.ids:
        keep_ids = {int(x.strip()) for x in args.ids.split(",") if x.strip()}
        mutants = [m for m in mutants if m.mid in keep_ids]
    print(f"mutate: seed={args.seed}, selected={len(mutants)} mutants across "
          f"{len({m.rel_file for m in mutants})} files, jobs={jobs}, timeout={args.timeout}s", flush=True)

    env = _gcc_env()
    with tempfile.TemporaryDirectory(prefix="neu_mutate_") as tmp:
        work = Path(tmp)
        objs = precompile_objects(work, env)
        check_unchanged(work, objs, env, args.timeout, jobs)
        results: list[dict] = []
        with ThreadPoolExecutor(max_workers=jobs) as pool:
            futs = [pool.submit(eval_mutant, m, work, objs, env, args.timeout) for m in mutants]
            done_cnt = 0
            for fut in as_completed(futs):
                results.append(fut.result())
                done_cnt += 1
                if done_cnt % 50 == 0 or done_cnt == len(mutants):
                    k = sum(1 for r in results if r["status"] == "killed")
                    s = sum(1 for r in results if r["status"] == "survived")
                    nc = sum(1 for r in results if r["status"] == "no_compile")
                    print(f"  progress: {done_cnt}/{len(mutants)} ({time.monotonic()-t0:.1f}s) "
                          f"killed={k} survived={s} no_compile={nc}", flush=True)

    results.sort(key=lambda r: r["mutant"].mid)
    no_compile = [r for r in results if r["status"] == "no_compile"]
    killed = [r for r in results if r["status"] == "killed"]
    survived = [r for r in results if r["status"] == "survived"]
    compiled = len(killed) + len(survived)
    score = (100.0 * len(killed) / compiled) if compiled else 0.0

    # Per-file and per-stage breakdown
    by_file: dict[str, dict[str, int]] = {}
    by_stage: dict[str, int] = {}
    for r in results:
        fn = r["mutant"].rel_file
        bucket = by_file.setdefault(fn, {"total": 0, "no_compile": 0, "killed": 0, "survived": 0})
        bucket["total"] += 1
        bucket[r["status"]] += 1
        if r["status"] == "killed":
            by_stage[r["killed_by"]] = by_stage.get(r["killed_by"], 0) + 1

    elapsed = time.monotonic() - t0
    print(f"\n=== Mutation summary (seed={args.seed}, {elapsed:.1f} s) ===")
    print(f"  total:      {len(results)}")
    print(f"  no_compile: {len(no_compile)}")
    print(f"  killed:     {len(killed)} ({score:.1f}% of {compiled} compiled)")
    print(f"  survived:   {len(survived)}")
    print("  killed by:  " + ", ".join(f"{k}={v}" for k, v in sorted(by_stage.items())))
    print("  per file:")
    for fn in sorted(by_file):
        b = by_file[fn]
        print(f"    {fn:14s}: total={b['total']:3d}  no_compile={b['no_compile']:3d}  "
              f"killed={b['killed']:3d}  survived={b['survived']:3d}")

    if survived:
        print(f"\n=== Survivors ({len(survived)}) ===")
        for r in survived:
            m: Mutant = r["mutant"]
            print(f"  #{m.mid:3d} {m.rel_file}:{m.line_no} [{m.kind}]")
            print(f"      - {m.original.strip()}")
            print(f"      + {m.mutated.strip()}")

    if args.json_out:
        payload = {
            "seed": args.seed,
            "elapsed_s": round(elapsed, 2),
            "total": len(results),
            "no_compile": len(no_compile),
            "killed": len(killed),
            "survived": len(survived),
            "score_pct": round(score, 2),
            "by_file": by_file,
            "by_stage": by_stage,
            "survivors": [
                {
                    "id": r["mutant"].mid,
                    "file": r["mutant"].rel_file,
                    "line": r["mutant"].line_no,
                    "kind": r["mutant"].kind,
                    "original": r["mutant"].original.strip(),
                    "mutated": r["mutant"].mutated.strip(),
                }
                for r in survived
            ],
        }
        args.json_out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    if compiled * 2 < len(results) or not results:
        print("FAILED: fewer than half of the mistakes could be tested")
        return 1
    if args.max_survivors >= 0 and len(survived) > args.max_survivors:
        print(f"FAILED: more than {args.max_survivors} survivors")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
