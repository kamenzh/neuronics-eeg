"""Bind the active carrier and mechanical inputs separately from the immutable RC3.1 record."""

import hashlib
from pathlib import Path

LIVE = "hardware-a0.8/interface-a08.json"
ARCHIVED = "hardware-a0.8/validation/release-sources/interface-a08.json"
OLD = "25 mm brass post and blocked GPIO3 socket hole"
GUARD = ("Printed USB guard (harness/usb_guard.stl) and keyed socket L6. Docking must block USB insertion. "
         "An inserted USB plug must block docking. Remove the entire module before USB.")
OLD_SUPPLY = "Own floating 5.0 V bench supply on the carrier, 500 mA limit."
SUPPLY = ("Separate floating HOST supply at the carrier lead only, 8.5 V with a 500 mA limit. "
          "UH1 regulates this to 5 V at socket L1 relative to L2. Never apply 8.5 V to the module.")
CURRENT_SHA256 = "e51151a5580db8c1dec4f18c9bd0daa60e86c585ffe1b9ac2d70644812d24c5b"


MECHANICS = "hardware-a0.8/mechanics-a08.json"
MECH_ARCHIVE = "hardware-a0.8/validation/release-sources/mechanics-a08.json"
MECH_SHA256 = "63a68e06bcaab26d663bf390ee7ed08fbf76ebbda6460d082ff51fbfebd56101"


def mechanics_match(root: Path) -> bool:
    data = (root / MECHANICS).read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest() == MECH_SHA256


def release_path(name):
    """Resolve the immutable inputs, including the two files with newer working versions."""
    return {LIVE: ARCHIVED, MECHANICS: MECH_ARCHIVE}.get(name, name)


def instruction_matches(root: Path) -> bool:
    before = (root / ARCHIVED).read_text(encoding="utf-8")
    after = (root / LIVE).read_text(encoding="utf-8")
    return (before.count(OLD) == before.count(OLD_SUPPLY) == 1
            and before.replace(OLD, GUARD).replace(OLD_SUPPLY, SUPPLY) == after
            and hashlib.sha256(after.encode()).hexdigest() == CURRENT_SHA256)
