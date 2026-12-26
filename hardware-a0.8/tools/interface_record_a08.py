"""Bind the one post-release instruction correction separately from the immutable RC3.1 record."""

import hashlib
from pathlib import Path

LIVE = "hardware-a0.8/interface-a08.json"
ARCHIVED = "hardware-a0.8/validation/release-sources/interface-a08.json"
OLD = "25 mm brass post and blocked GPIO3 socket hole"
GUARD = ("Printed USB guard (harness/usb_guard.stl) and keyed socket L6. Docking must block USB insertion. "
         "An inserted USB plug must block docking. Remove the entire module before USB.")
CURRENT_SHA256 = "c7e8595961d3634283ba2a74c704d019d0ede87afb0300b2c49a3da4d02dc515"


def release_path(name):
    """The historical interface is stored verbatim. All other paths remain as listed."""
    return ARCHIVED if name == LIVE else name


def instruction_matches(root: Path) -> bool:
    before = (root / ARCHIVED).read_text(encoding="utf-8")
    after = (root / LIVE).read_text(encoding="utf-8")
    return (before.count(OLD) == 1 and before.replace(OLD, GUARD) == after
            and hashlib.sha256(after.encode()).hexdigest() == CURRENT_SHA256)
