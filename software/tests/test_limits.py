"""Every number of the bench program against a copy of the bench plan."""

import hashlib
from pathlib import Path
import re

import pytest

from neuronic_recorder.limits import BENCH_SHA256, LIMITS, SAFETY, number

TEXT = (Path(__file__).parent / "contract" / "BENCH.md").read_text(encoding="utf-8")  # any line ends become LF
LINES = TEXT.split("\n")
NUMBER = re.compile(r"0x[0-9A-Fa-f]+|[+-]?\d[\d,]*\.?\d*|\b(?:No|no|three|Ten)\b|(?<=`)C(?=`)")


def test_copy_of_the_plan_is_the_one_named_in_the_program():
    assert hashlib.sha256(TEXT.encode()).hexdigest() == BENCH_SHA256


@pytest.mark.parametrize("key", LIMITS)
def test_limit_stands_in_the_plan(key):
    limit = LIMITS[key]
    assert limit.quote in LINES[limit.line - 1]
    printed = [text.rstrip(",.") for text in NUMBER.findall(limit.quote)]
    if key == "status":  # the plan writes the hexadecimal digit alone
        assert printed == ["C"] and limit.low == limit.high == "0xC"
        return
    for value in {limit.low, limit.high} - {""}:
        assert value in printed, f"{value} is not in {printed}"
    if limit.unit in ("V", "mA", "us", "ms", "%", "dB", "s", "uV rms", "minutes"):
        shown = limit.high or limit.low
        assert re.search(re.escape(shown) + r"\s*" + re.escape(limit.unit) + r"\b|" + re.escape(shown)
                         + r"(\*\*)?\s*" + re.escape(limit.unit), limit.quote), limit.quote


@pytest.mark.parametrize("line", SAFETY)
def test_safety_sentence_stands_in_the_plan(line):
    assert SAFETY[line] in LINES[line - 1]


def test_numbers_as_the_plan_prints_them():
    assert [number(t) for t in ("100,000", "+0.25", "0x96", "No", "three", "Ten", "-0.185", "01")] == [
        100000, 0.25, 0x96, 0, 3, 10, -0.185, 1]


def test_edges_of_limits():
    assert LIMITS["vref"].holds(4.455) and LIMITS["vref"].holds(4.545)
    assert not LIMITS["vref"].holds(4.4549) and not LIMITS["vref"].holds(4.5451)
    assert not LIMITS["vcap1"].holds(1.1) and LIMITS["vcap1"].holds(1.101)  # "above 1.1 V"
    assert LIMITS["spi_wrong_bits"].holds(0) and not LIMITS["spi_wrong_bits"].holds(1)


def test_the_active_contract_matches_the_published_bench_plan():
    actual = Path(__file__).resolve().parents[2] / "hardware-a0.8" / "BENCH.md"
    assert actual.read_text(encoding="utf-8") == TEXT
