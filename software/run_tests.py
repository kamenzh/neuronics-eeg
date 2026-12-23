"""Runs all tests of the PC program in several processes at the same time.

    python run_tests.py
"""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time


def main() -> int:
    parts = max(1, min(8, (os.cpu_count() or 2) * 2 // 3))
    here, began = Path(__file__).parent, time.monotonic()
    with tempfile.TemporaryDirectory() as folder:
        running = []
        for number in range(1, parts + 1):
            output = open(Path(folder) / f"{number}.txt", "w+", encoding="utf-8", errors="replace")
            running.append((output, subprocess.Popen(
                [sys.executable, "-m", "pytest", "-q", "--part", f"{number}/{parts}", *sys.argv[1:]],
                cwd=here, stdout=output, stderr=subprocess.STDOUT, env={**os.environ, "PYTHONIOENCODING": "utf-8"})))
        failed = 0
        for number, (output, process) in enumerate(running, 1):
            failed += process.wait() != 0
            output.seek(0)
            text = output.read()
            output.close()
            print(f"part {number} of {parts}: {text.strip().splitlines()[-1] if not process.returncode else text}")
    print(f"{'FAILED' if failed else 'all parts passed'}, {time.monotonic() - began:.0f} s")
    return int(failed > 0)


if __name__ == "__main__":
    sys.exit(main())
