"""Identify RC3.1 sources and check one complete ESP32-S3 release artifact offline."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess

from check_rc31 import ROOT, ORDER, PCB, GUARD, MANIFEST, digest, need, release


SOURCES = ("hardware-a0.8", "firmware/neuronic_s3", "firmware/bench_pulser", "software", "build", "tools")
BUNDLED = ("flash_args", "neuronic_s3.bin", "neuronic_s3.elf", "bootloader/bootloader.bin",
           "partition_table/partition-table.bin")
RECORD = "rc31-build.json"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True, encoding="utf-8").strip()


def identity():
    release()
    commit = git("rev-parse", "HEAD")
    need(not git("status", "--porcelain", "--untracked-files=normal", "--", *SOURCES, "docs", ".github"),
         "Preserve changes and use a clean source checkout.")
    revision = git("describe", "--always", "--long", "--abbrev=12", "--match", "fw-s3-*")
    return {"schema": 1, "design": "A0.8 RC3.1", "hardware_qualification": "pending",
            "commit": commit, "git_trees": {name: git("rev-parse", f"{commit}:{name}") for name in SOURCES},
            "pcb_sha256": PCB, "order_archive_sha256": ORDER, "guard_sha256": GUARD,
            "fabrication_manifest_lf_sha256": MANIFEST,
            "bench_lf_sha256": digest(ROOT / "hardware-a0.8/BENCH.md", lf=True),
            "firmware_git": revision, "target": "esp32s3", "variant": "release", "esp_idf": "v5.5.7"}


def artifacts(folder, source):
    files = {}
    for name in BUNDLED:
        path = folder / name
        need(path.resolve().is_relative_to(folder.resolve()) and path.is_file() and path.stat().st_size,
             f"Missing or invalid release file {name}")
        files[name] = digest(path)
    app = (folder / "neuronic_s3.bin").read_bytes()
    need(source["firmware_git"].encode() in app and source["esp_idf"].encode() in app,
         "App revision or ESP-IDF differs from the checkout.")
    need(bytes.fromhex(files["neuronic_s3.elf"]) in app, "App and ELF differ.")
    args = (folder / "flash_args").read_text(encoding="utf-8").splitlines()
    need(args == ["--flash_mode dio --flash_freq 80m --flash_size 4MB",
                  "0x0 bootloader/bootloader.bin", "0x10000 neuronic_s3.bin",
                  "0x8000 partition_table/partition-table.bin"], "Unexpected flash layout.")
    return files


def generate(folder, source):
    info = (folder / "esp-idf/main/build_info.h").read_text(encoding="utf-8").splitlines()
    need(f'#define NEU_BUILD_GIT "{source["firmware_git"]}"' in info and "#define NEU_BUILD_DIRTY false" in info,
         "Unidentified, dirty or mismatched firmware.")
    sdk = (folder / "sdkconfig").read_text(encoding="utf-8").splitlines()
    need('CONFIG_IDF_TARGET="esp32s3"' in sdk and all(
        f"# CONFIG_NEU_{key} is not set" in sdk and f"CONFIG_NEU_{key}=y" not in sdk
        for key in ("DEBUG_BUILD", "QEMU")), "Need release configuration.")
    record = {**source, "files_sha256": artifacts(folder, source)}
    with (folder / RECORD).open("x", encoding="utf-8", newline="\n") as out:
        json.dump(record, out, sort_keys=True, indent=2)
        out.write("\n")


def verify(folder, source):
    saved = json.loads((folder / RECORD).read_text(encoding="utf-8"))
    need(saved == {**source, "files_sha256": artifacts(folder, source)},
         "Build record differs from this checkout or artifact.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("make", "check"))
    cli.add_argument("folder", type=Path, help="release build or expanded artifact directory")
    args = cli.parse_args()
    try:
        source = identity()
        if args.action == "make":
            generate(args.folder, source)
        verify(args.folder, source)
        print(f"RC3.1 release files match {source['commit']}. Hardware qualification pending.")
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        cli.error(str(error))
