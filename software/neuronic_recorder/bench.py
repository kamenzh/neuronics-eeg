"""Guided bench tests C3 to G10 for the A0.8 boards. The numbers come from limits.py, the steps from BENCH.md.

A step has parts. Every part is saved as soon as it is done, so a step can be stopped and taken up again.
A part is a list of checks. A check is PASS, FAIL, NOT DONE, INVALID, or SIMULATED instead of PASS.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from uuid import uuid4
import json
import os
from pathlib import Path
import re

import numpy as np

from . import noise, proto4 as p
from .device import BoardFault, Device, DeviceError, NoAnswer, Refused, Samples
from .limits import BENCH_SHA256, LIMITS, SAFETY, SAFETY_INTRO

PASS, FAIL, NOT_DONE, INVALID, SIMULATED = "PASS", "FAIL", "NOT DONE", "INVALID", "SIMULATED"
PERSON_S = 300  # how long the program waits for something a person does
BACK_S = 30  # after a Wi-Fi pattern Windows gets this long before the program asks for help
ERROR_COUNTERS = ("edges_lost", "reads_late", "edges_missing", "edges_extra", "skew_errors", "period_errors",
                  "status_errors", "power_faults", "run_ok_falls", "spi_errors", "faults")
# Tolerances where the plan gives a number but none for this case. They are decisions of this program.
FIRST_DRDY_MS = 0.05  # the plan prints 16.0, so the last digit counts
PERIOD_US = 1.0  # both crystals together, 250 ppm
VOLTAGE_V = 0.1  # setting of the supply in E4
ABOUT = 2.0  # "about 0.5 uV": from half to double
TWO_HANDS = ("  Two hands are not enough here. Hold the probes with stands, or ask a second person for the supply and the "
             "keyboard.")
FALSE_CLOCKS = ("An ordinary probe at a clock pin (TP17, TP18, TP11) can cause false clocks, and then the board stops by itself. "
                "Take the probe off and look whether it still happens")
TIME_STAMP_US = 0.025  # one tick of 12.5 ns for each of the two edges


class StopStep(Exception):
    """The person typed "stop"."""


class Unusable(Exception):
    """The measurement cannot be judged, for example because samples are missing."""


def read_number(text: str, unit: str) -> float | None:
    """A typed reading. Decimal comma or point, the unit may follow. None if it is not a number."""
    text = text.strip().replace("\u2212", "-")
    if unit and text.lower().endswith(unit.lower()):
        text = text[: -len(unit)].rstrip()
    return float(text.replace(",", ".")) if re.fullmatch(r"[+-]?[0-9]{1,9}([.,][0-9]{1,9})?", text) else None


def yes_no(text: str) -> bool | None:
    return {"yes": True, "y": True, "no": False, "n": False}.get(text.strip().lower())


def overall(verdicts: list[str]) -> str:
    """The worst one counts. Nothing at all is NOT DONE."""
    for verdict in (FAIL, INVALID, NOT_DONE, SIMULATED):
        if verdict in verdicts:
            return verdict
    return PASS if verdicts else NOT_DONE


@dataclass(frozen=True)
class Step:
    id: str
    title: str
    setups: tuple[str, ...]
    connect: tuple[str, ...]
    probe: str
    does: str
    safety: tuple[int, ...]
    parts: tuple[tuple[str, object], ...] = field(repr=False)
    stack_parts: tuple[tuple[str, object], ...] = field(repr=False, default=())  # in addition, only for the stack

    def parts_for(self, setup: str) -> tuple:
        return self.parts + (self.stack_parts if setup == "stack" else ())


RUNTIME_FIELDS = ("firmware", "git", "dirty", "build")
DEPENDENT_NOISE = ("G2", "G3", "G10")


class Bench:
    def __init__(self, folder: Path, board: str, setup: str, connect, ask=input, say=print,
                 *, base_id: str | None = None, expansion_id: str | None = None, new_visit: bool = False) -> None:
        self.folder, self.setup, self._connect = Path(folder), setup, connect
        self.ask_line, self.say = ask, say
        board = board.strip()
        if not board or setup not in ("base", "stack") or (setup == "base" and expansion_id is not None):
            raise ValueError("Choose a board name and a valid base or stack setup.")
        self.boards = 1 if setup == "base" else 2
        self.folder.mkdir(parents=True, exist_ok=True)
        self._file = self.folder / "report.json"
        if self._file.exists():
            self.state = json.loads(self._file.read_text(encoding="utf-8"))
            if self.state.get("board") != board or self.state.get("setup") != setup:
                raise ValueError("This folder belongs to a different board or setup, or lacks IDs. Keep it and use a new --board name.")
            if self.state.get("bench_plan_sha256") != BENCH_SHA256:
                raise ValueError("The bench plan changed. Preserve the old report and choose a new --out folder.")
        else:
            self.state = {"notice": p.BENCH_ONLY, "board": board, "bench_plan_sha256": BENCH_SHA256,
                          "setup": setup, "serials": {}, "conditions": {}, "steps": {}}
        serials = self.state["serials"]
        for key, value in (("base", base_id), ("expansion", expansion_id)):
            if value is not None:
                if not value.strip() or serials.get(key, value.strip()) != value.strip():
                    raise ValueError(f"{key} ID does not match the report. Choose a separate folder.")
                serials[key] = value.strip()
        if setup == "base":
            serials.setdefault("base", board)
        self.new_visit = new_visit
        self.device: Device | None = None
        self.hello: dict = {}
        self.checks: list[dict] = []
        self.data: dict = {}
        self._awake_since = 0  # number of the first packet after the last start

    # ---- questions ----

    def _line(self, question: str) -> str:
        try:
            answer = self.ask_line(question)
        except EOFError:
            raise StopStep from None
        if answer.strip().lower() == "stop":
            raise StopStep
        return answer

    def enter(self, text: str) -> None:
        self._line(f"  {text}\n  Then press Enter: ")

    def ask_number(self, question: str, unit: str, most: float = float("inf")) -> float | None:
        while True:
            text = self._line(f"  {question}, in {unit} (Enter = not measured): ")
            if not text.strip():
                return None
            value = read_number(text, unit)
            if value is not None:
                if unit in ("us", "ms", "mA") and value <= 0 or unit == "%" and value < 0 or value > most:
                    self.say(f"    {value:g} {unit} cannot be right. Measure again, or press Enter alone.")
                    continue
                self.say(f"    read as {value:g} {unit}")
                return value
            self.say(f"    This is not a number. Example: 4,50 or 4.50. The unit is {unit}.")

    def ask_yes(self, question: str) -> bool | None:
        while True:
            text = self._line(f"  {question} [yes / no, Enter = not checked]: ")
            if not text.strip():
                return None
            answer = yes_no(text)
            if answer is not None:
                return answer
            self.say("    Please type yes or no.")

    # ---- checks ----

    def _check(self, what: str, verdict: str, value, unit: str = "", limit: str = "", source: str = "",
               quote: str = "", note: str = "") -> None:
        if isinstance(value, float):
            value = float(f"{value:.6g}")
        if verdict == PASS and self.hello and self.is_synthetic():
            verdict = SIMULATED
        self.checks.append({"what": what, "verdict": verdict, "value": value, "unit": unit, "limit": limit,
                            "source": source, "quote": quote, "note": note})
        self.say(f"    {verdict:8} {what}: {'no reading' if value is None else value} {unit}"
                 + (f"  (limit {limit}, {source})" if source else "") + (f"  {note}" if note else ""))

    def judge(self, key: str, what: str, value, holds: bool | None = None, note: str = "", unit: str | None = None,
              shown=None) -> None:
        """Compares with the plan. No value is never a PASS. `holds` replaces the comparison where the plan has
        words or a number that needs a tolerance. `unit` replaces the unit of the plan behind the value."""
        limit = LIMITS[key]
        if value is None or isinstance(value, float) and not np.isfinite(value):
            verdict, value = NOT_DONE, None
        else:
            verdict = PASS if (limit.holds(value) if holds is None else holds) else FAIL
        self._check(what, verdict, value if shown is None or value is None else shown,
                    limit.unit if unit is None else unit,
                    limit.text or "as in the plan", limit.source, limit.quote, note)

    def reading(self, key: str, question: str, what: str = "", most: float = float("inf")) -> float | None:
        """`most`: more than this is not possible at that point, so the probe or the typing is wrong."""
        value = self.ask_number(question, LIMITS[key].unit, most)
        self.judge(key, what or question, value)
        return value

    def seen(self, key: str, question: str) -> None:
        """A yes/no question where yes is right."""
        answer = self.ask_yes(question)
        self.judge(key, question, None if answer is None else {True: "yes", False: "no"}[answer], holds=answer is True)

    def noted(self, key: str, what: str, value, unit: str, note: str = "") -> None:
        """A value the plan wants written down without a limit."""
        limit = LIMITS[key]
        self._check(what, NOT_DONE if value is None else PASS, value, unit, "none, only noted", limit.source,
                    limit.quote, note)

    # ---- the device ----

    def switch_off_and(self, change: str) -> None:
        """Changes on cables only without power, BENCH.md line 70."""
        self.make_safe()
        self.say("  Switch off: EEG supply first, then the host supply. Wait until TP5 and TP6 are below 0.1 V.")
        self.enter(change + " Then host supply on, EEG supply on.")
        self.need_connection()

    def need_connection(self) -> None:
        if self.device is None:
            self.say("  Connecting to the board ...")
            self.device = Device(self._connect, self.folder / "raw", self.say, keep_data=True)
        for _ in range(PERSON_S // 10):
            if self.device.wait_until(lambda: self.device.connected, 10):
                try:
                    self.hello = self.device.check_protocol()
                    return
                except NoAnswer:
                    continue  # the connection was already dead, the next round has a new one
            self.say("  Still no connection. Is the host supply on, and this computer in the Wi-Fi of the board?")
        raise NoAnswer("No connection to the board.")

    def make_safe(self) -> None:
        """Continue to operator actions only after confirmed SLEEP."""
        if self.device:
            try:
                self.device.sleep()
            except (DeviceError, OSError) as error:
                self.say(f"  SLEEP was not confirmed: {error}\n  Stop. Switch the EEG supply off now, then the host supply."
                         " Verify TP5 and TP6 below 0.1 V. Do not reconnect until the failure has been reviewed.")
                raise

    def wake(self) -> None:
        self.device.sleep()
        self.device.forget_samples()
        self.device.command("MODE NORMAL 12")
        self.say("  The program starts the board, about 12 s:")
        self.device.wake(self.boards)
        self._awake_since = self.device.mark()

    def no_fault(self) -> None:
        """After a short fault the board starts again by itself while the person still reads. That must not stay silent."""
        for _, state in self.device.since(self._awake_since, p.STATE):
            if state["fault"]:
                raise BoardFault(state["fault"], state["detail"])

    def counters(self) -> dict:
        self.device.command("STATS")
        return dict(self.device.stats)

    def record(self, seconds: float, during=None, complete: bool = True) -> Samples:
        """One recording that must end by command. A fault raises BoardFault. `complete`: every sample is needed."""
        key = self.device.start()
        if during:
            during(key)
        self.device.run(key, seconds)
        end = self.device.ends.get(key) or self.device.stop(key)
        if end["cause"]:
            raise BoardFault(end["cause"], end["detail"])
        samples = self.device.samples(key)
        if samples.data is None:
            raise Unusable("not one sample arrived")
        if end["flags"] & 1:
            raise Unusable("END invalidated the entire recording")
        if (not p.end_consistent(end) or len(samples.data.index) > end["samples_good"] - end["samples_lost"]
                or samples.data.index[-1] >= end["samples_good"]):
            raise Unusable("END counts disagree with the samples. Keep raw.bin and review the recording")
        if (not samples.begin or samples.begin["sps"] != p.SPS or
                tuple(samples.begin[k] for k in ("boards", "mode", "gain", "bias")) != samples.data[:4]):
            raise Unusable("missing BEGIN or the recording settings changed")
        if any(t is not None and np.any(t[1:] <= t[:-1]) for t in (samples.data.t1, samples.data.t2)):
            raise Unusable("sample timestamps did not increase")
        if p.status_faults(samples.data.status, synthetic=samples.synthetic).any():
            self.check_status(samples)
            raise Unusable("bad ADC status, slot or GPIO2 power-good. Keep the raw file and check the supplies")
        lost = self.missing(samples)
        if lost and complete:
            raise Unusable(f"{lost} samples did not arrive. Go nearer to the board or use a free Wi-Fi channel, then repeat")
        return samples

    def mention_missing(self, samples: Samples) -> None:
        """For steps that do not need every sample: the report must say it all the same."""
        if lost := self.missing(samples):
            self._check("samples that did not arrive", PASS, lost, "samples", "none, only noted",
                        note="this step does not need them")

    def read_registers(self) -> dict[int, bytes]:
        """The board reads its registers now. Their packets come before the answer, so none can be late."""
        mark = self.device.mark()
        self.device.command("REGDUMP")
        return {c["slot"]: bytes.fromhex(c["registers"]) for _, c in self.device.since(mark, p.CONFIG)}

    # ---- C3 and the parts that other steps use too ----

    def check_registers(self, configs: dict[int, bytes]) -> None:
        for slot in range(1, self.boards + 1):
            name, registers = ("base", "expansion")[slot - 1], configs.get(slot)
            if registers is None:
                self.judge("chip_id", f"ID register, {name}", None)
                continue
            chip, code = registers[0] & 0x1F, int(f"{registers[0x14] >> 6:02b}")
            self.judge("chip_id", f"ID register & 0x1F, {name}", chip, shown=f"0x{chip:02X}")
            self.judge("slot_" + name, f"slot code, {name}", code, shown=f"{code:02d}")
            self.judge("config1", f"CONFIG1, {name}", registers[1], shown=f"0x{registers[1]:02X}")
            self.judge("config3", f"CONFIG3, {name}", registers[3] & 0xFE, shown=f"0x{registers[3]:02X}",
                       note="bit 0 can only be read and is not judged")

    def start_checked(self) -> None:
        """Start as in C3 with the register values."""
        self.wake()
        self.check_registers(self.read_registers())

    def clean_start(self, key: str, before: tuple | None = None) -> None:
        self.wake()
        samples = self.record(2)
        self.judge(key, "clean start with a new recording", "yes", holds=True)
        if before:
            self.judge("never_same", "number of the new recording differs", "yes" if samples.key != before else "no",
                       holds=samples.key != before)

    def start_c3(self) -> None:
        self.enter("Put the meter on C24 pad 1 of the base and keep it there. Note its value when start step 4 ends, "
                   "about 10 s after you press Enter.")
        self.wake()
        self.reading("vcap1", "C24 pad 1 at the end of the 10 s", "VCAP1 at C24 pad 1", most=5.5)
        self.check_registers(self.read_registers())
        self.reading("vref", "C42 pad 1, the left pad", "VREFP at C42 pad 1")
        self.no_fault()
        key = "current_base" if self.boards == 1 else "current_stack"

        def current(_):
            self.reading(key, "The board is recording now. Current of the EEG supply")

        samples = self.record(5, current, complete=False)
        self.mention_missing(samples)
        if samples.data.index[0] == 0 and samples.begin:
            first = (int(samples.data.t1[0]) - samples.begin["ticks"]) / 80_000
            limit = float(LIMITS["first_drdy"].low)
            self.judge("first_drdy", "time from START to the first DRDY", first, abs(first - limit) <= FIRST_DRDY_MS,
                       f"the program allows {FIRST_DRDY_MS} ms, because the plan prints one digit")
        else:
            self._check("time from START to the first DRDY", INVALID, None, "ms", note="sample 0 or the BEGIN packet did not arrive")
        self.check_periods(samples)

    # ---- samples ----

    def check_status(self, samples: Samples, key: str = "status") -> None:
        status = samples.data.status
        flags = p.status_faults(status, synthetic=samples.synthetic)
        wrong = int(flags.any(axis=1).sum())
        low = int(((flags & p.LOW_POWER) != 0).any(axis=1).sum())
        self.judge(key, "samples with a wrong status word or slot code", wrong, wrong == 0,
                   f"of {len(status)}, GPIO2 power-good low on {low}", "samples")

    def check_periods(self, samples: Samples) -> None:
        data = samples.data
        for name, times in (("base", data.t1), ("expansion", data.t2)):
            if times is None:
                continue
            periods = (np.diff(times.astype(np.int64))[np.diff(data.index.astype(np.int64)) == 1]) / 80
            if not len(periods):
                self.judge("period", f"DRDY period, {name}", None)
                continue
            middle = float(np.median(periods))
            nominal = float(LIMITS["period"].low) * 1000
            self.judge("period", f"DRDY period, {name}", middle / 1000, abs(middle - nominal) <= PERIOD_US,
                       f"the program allows {PERIOD_US} us for the two crystals")
            worst = float(np.abs(periods - middle).max())
            half = float(LIMITS["short_period"].high) / 2
            self.judge("short_period", f"largest difference from the usual period, {name}", worst, worst < half,
                       f"must be below half of it, {half} us")

    def check_repeated(self, samples: Samples) -> None:
        """The ADC sends no checksum, so only the computer can see a frame that came twice."""
        for name, count in zip(("base", "expansion"), p.repeated_frames(samples.data).tolist()):
            self.judge("repeated", f"repeated frames, {name}", count, count == 0, unit="frames")

    @staticmethod
    def missing(samples: Samples) -> int:
        end = samples.end
        sent = end["last_good"] + 1 if end["last_good"] != p.NONE32 else 0
        return sent - len(samples.data.index)

    def check_counters(self, before: dict) -> None:
        after = self.counters()
        rises = {name: after[name] - before[name] for name in ERROR_COUNTERS if after[name] != before[name]}
        self.judge("run_ok_falls", "falls of RUN_OK counted by the device", rises.pop("run_ok_falls", 0))
        self.judge("missing_samples", "other errors counted by the device", sum(rises.values()),
                   note=", ".join(f"{k} {v}" for k, v in rises.items()), unit="errors")

    # ---- C4 and E4 ----

    def set_voltage(self, key: str) -> bool:
        """Asks until the voltage is right. False if it was not measured, then the test does not begin."""
        target = float(LIMITS[key].low)
        while True:
            value = self.ask_number(f"Set the EEG supply to {target} V, not below 8.0 V. Voltage at the supply", "V")
            right = value is not None and abs(value - target) <= VOLTAGE_V and LIMITS["eeg_voltage"].holds(value)
            if right or value is None:
                self.judge(key, f"EEG supply for this part ({target} V)", value, right,
                           f"the program allows {VOLTAGE_V} V, but never less than 8.0 or more than 9.0 V")
                return right
            self.say(f"    Not right yet. It must be {max(8.0, target - VOLTAGE_V):.1f} to {min(9.0, target + VOLTAGE_V):.1f} V.")

    def _spitest(self, command: str, kind: int) -> dict:
        mark, seen = self.device.mark(), 0
        self.device.command(command)
        while True:  # a packet comes every 1000 rounds
            packets = self.device.wait_until(lambda: self.device.since(mark, p.SPITEST)[seen:], 30)
            if not packets:
                raise NoAnswer("The SPI test does not go on.")
            seen += len(packets)
            result = packets[-1][1]
            if result["progress"] == 3:
                fault = self.device.wait(p.STATE, 5, mark, lambda _, c: c["fault"])
                if fault:
                    raise BoardFault(fault[1]["fault"], fault[1]["detail"])
            if result["progress"]:
                if result["kind"] != kind:
                    raise Unusable("the device sent the result of another test")
                return result
            self.say(f"    {result['rounds']} of {result['rounds_wanted']} rounds")

    def spi_registers(self) -> None:
        self.wake()
        result = self._spitest(f"SPITEST {int(LIMITS['spi_rounds'].low.replace(',', ''))}", 1)
        if result["progress"] != 1:
            raise Unusable("the SPI test did not run to its end")
        self.judge("spi_rounds", "rounds done", result["rounds"])
        for name in ("base", "expansion")[: self.boards]:
            if not result[f"bits_{name}"]:
                self.judge("spi_wrong_bits", f"wrong bits, {name}", None)
                continue
            self.judge("spi_wrong_bits", f"wrong bits, {name}", result[f"wrong_{name}"],
                       note=f"of {result[f'bits_{name}']} bits")
        if result["error_slot"]:
            self.say("    Stop here. Look at R153 pad 1 and R144 pad 1 (BENCH.md line 305).")

    def spi_id(self) -> None:
        self.wake()
        result = self._spitest("SPITEST ID", 2)
        for name in ("base", "expansion")[: self.boards]:
            for point, words in (("falling", "sampled at the falling edge"), ("normal", "sampled half a clock later, the normal point")):
                good = result[f"ids_{point}_{name}"]
                self.judge("spi_id", f"right IDs, {name}, {words}", good, good == result["rounds_wanted"] > 0,
                           f"of {result['rounds_wanted']}", "reads")

    def ten_minutes(self) -> None:
        self.wake()
        before = self.counters()
        self.say("  Recording for 10 minutes ...")
        samples = self.record(float(LIMITS["record_c4"].low) * 60 + 1)  # 1 s more, because the two clocks differ a little
        self.judge("record_c4", "length of the recording", len(samples.data.index) / 250 / 60)
        self.check_status(samples)
        self.check_repeated(samples)
        self.check_periods(samples)
        self.check_counters(before)

    # ---- C5.1 and E8 ----

    def one_start(self, number: int) -> None:
        if number > 1:
            self.make_safe()
        self.enter(f"Start {number}: EEG supply off, wait until TP5 and TP6 are both below 0.1 V, EEG supply on again.")
        mark = self.device.mark()
        self.start_checked()
        self.record(1)
        supply = self.device.since(mark, p.SUPPLY)
        key = "starts" if self.boards == 1 else "starts_stack"
        self.judge(key, f"start {number} complete", "yes", holds=True)
        outside = supply[-1][1]["outside"] if supply else None
        self.judge(key, "supplies as the board measures them, inside the limits of the firmware",
                   None if outside is None else "no" if outside else "yes", outside == 0)
        if number in (1, int(LIMITS[key].low)):
            for name in ("base", "expansion")[: self.boards]:
                self.reading("tp5", f"TP5 of the {name}")
                self.reading("tp6", f"TP6 of the {name}")
                if self.boards == 2:
                    self.reading("tp8", f"TP8 of the {name}")
                    self.seen("rails_stack", f"Is TP9 of the {name} high?")
        self.no_fault()

    def temperature(self) -> None:
        answer = self.ask_yes("Did you repeat the 20 starts at 10 and at 40 degrees C as well?")
        limit = LIMITS["starts"]
        self._check("temperature", PASS, "10 and 40 degrees C" if answer else "room temperature only", "",
                    "none, only noted", limit.source, limit.quote)

    def supply_off(self, first: str, second: str, key: str, end_key: str) -> None:
        """One switch-off while the ADC runs, for one pair of points: a scope has only two probes."""
        self.make_safe()
        self.say(TWO_HANDS)
        self.enter("Host stays on. Switch the EEG supply off. Check TP5 and TP6 are both below 0.1 V."
                   " With both clips on TP1, put both tips on TP5. Switch only the EEG supply on again."
                   " Save the signed zero difference with the same scope settings.")
        self.enter(f"EEG supply off, wait until TP5 and TP6 are both below 0.1 V. Probe 1 on {first}, probe 2 on {second}, both on the "
                   f"base, both clips on the same ground pin. Scope: one single picture, trigger on the fall of {first}. "
                   "Then EEG supply on again.")
        self.wait_for_stop("arm the scope, then switch the EEG supply off. Host supply stays on.", (1,), end_key)
        self.say("  Leave the host on. Keep the EEG supply off until TP5 and TP6 are both below 0.1 V."
                 " Subtract the measured zero offset. Save the trace. Include the remaining instrument and probe error.")
        peak = self.ask_number(f"Largest corrected signed value of {first} minus {second}", "V")
        error = self.ask_number("Remaining positive uncertainty bound (Enter if unknown)", "V")
        while error is not None and error <= 0:
            self.say("  Use a positive error bound. An unknown bound cannot establish a pass.")
            error = self.ask_number("Remaining positive uncertainty bound (Enter if unknown)", "V")
        self.data.update(corrected_peak_v=peak, uncertainty_v=error)
        # Input is decimal to nine places. Do not turn exactly 0.25 V into a failure through binary roundoff.
        upper = None if peak is None or error is None else float(Decimal(str(peak)) + Decimal(str(error)))
        self.judge(key, f"Upper bound of {first} minus {second}", upper,
                   note=f"corrected peak {peak} V, remaining error {error} V")
        self.device.sleep()

    def start_after_supply_off(self) -> None:
        self.enter("EEG supply off, wait until TP5 and TP6 are both below 0.1 V. Take the probes off. Then EEG supply on again.")
        self.clean_start("clean_start")

    # ---- C6, F1 to F5: the recording must stop ----

    def wait_for_stop(self, action: str, causes: tuple[int, ...], key: str = "mark") -> tuple[int, int, int]:
        """The person makes a fault while the board records. Returns the key of that recording."""
        self.wake()
        recording = self.device.start()
        self.device.run(recording, 3)
        if recording in self.device.ends:
            raise BoardFault(self.device.ends[recording]["cause"], self.device.ends[recording]["detail"])
        self.say(f"  The board is recording. NOW: {action}")
        self.device.wait_until(lambda: recording in self.device.ends, PERSON_S)
        end = self.device.ends.get(recording)
        if not end:
            raise NoAnswer("The recording did not end within 5 minutes.")
        self.judge(key, "cause in the end mark", end["cause"], end["cause"] in causes,
                   f"expected {' or '.join(map(str, causes))}"
                   + (f". {FALSE_CLOCKS}" if end["cause"] not in (0, 1, 2, *causes) else ""), "fault code")
        samples = self.device.samples(recording)
        if end["flags"] & 1:
            self.judge(key, "what is kept", "nothing, the whole recording is marked as bad", holds=True)
        elif samples.data is None or samples.data.index[-1] != end["last_good"]:
            raise Unusable("the last samples before the fault did not arrive")
        else:
            self.check_status(samples)
            self.mention_missing(samples)
            kept = (end["end_ticks"] - int(samples.data.t1[-1])) / 80_000
            self.judge("hold_back", "time between the last kept sample and the fault", kept)
        return recording

    def check_rest(self, recording: tuple[int, int, int]) -> None:
        """BENCH.md line 371, from the STATE packets."""
        def states():
            all_states = [c for q, c in self.device.since(0, p.STATE) if q.boot_id == recording[0]]
            return [c for c in all_states if c["ticks"] >= self.device.ends[recording]["end_ticks"]]

        self.say("  Leave everything as it is for a moment. The program watches the automatic new starts.")
        done = self.device.wait_until(
            lambda: [c for c in states() if c["state"] in (p.LOCKED, p.OFF, p.RUNNING)], 60)
        tries = [c for c in states() if c["state"] == p.STARTING and c["step"] == 2]
        if not done or not tries:
            self.judge("rest", "rest after the fault", None)
        else:
            self.judge("rest", "rest after the fault", (tries[0]["ticks"] - self.device.ends[recording]["end_ticks"]) / 80_000)
        self.judge("retries", "automatic new starts", max((c["restarts"] for c in states()), default=None))
        self.device.sleep()

    def stop_test(self, at: str, signal: str, mark: str, key: str, tp9: tuple[tuple[str, str], ...] = ()) -> None:
        """One stop with one signal: "One probe on TP8, the other on the signal", BENCH.md line 314."""
        self.make_safe()
        self.say(TWO_HANDS)
        self.enter(f"Probe 1 on TP8 of the {at}, probe 2 on {signal} of the base, both clips on the same ground pin. "
                   "Scope: one single picture, trigger on the fall of TP8.")
        recording = self.wait_for_stop(f"arm the scope, then connect TP8 of the {at} to TP1 of the {at} through 100 ohm. "
                                       "Leave the resistor connected.", (1,), mark)
        self.check_rest(recording)
        self.reading(key, f"Scope: time from the fall of TP8 to the "
                          f"{'fall of RUN_OK at TP10' if signal == 'TP10' else f'last clock edge at {signal}'}")
        for limit, question in tp9:
            self.seen(limit, question)
        self.enter("Take the 100 ohm resistor away.")
        self.clean_start("clean_start", recording)

    def stop_f4(self) -> None:
        self.wake()
        recording = self.device.start()
        self.device.run(recording, 3)
        boot = self.device.boot_id
        self.say("  The board is recording. NOW: switch the host supply off. The EEG supply stays on.")
        if not self.device.wait_until(lambda: not self.device.connected, PERSON_S):
            raise NoAnswer("The connection is still there. Was the host supply really off?")
        self.seen("f4_safe", "Are all buffers off (U4, U5, U7 outputs at their resting levels)?")
        self.seen("f4_safe", "Are both chip selects high after the buffers (CS1 and CS2)?")
        self.seen("f4_safe", "Is the board free of damage: normal current, nothing warm?")
        self.enter("EEG supply off as well, wait until TP5 and TP6 are both below 0.1 V. Then host supply on, EEG supply on.")
        self.need_connection()
        self.has_restarted("f4_start", boot)
        self.clean_start("f4_start", recording)

    def has_restarted(self, key: str, boot: int) -> None:
        """Only then the host supply was really off."""
        self.judge(key, "the controller has restarted", "yes" if self.device.boot_id != boot else "no",
                   self.device.boot_id != boot)

    def stop_f5(self) -> None:
        recording = self.wait_for_stop("pull the RUN_OK wire off TP10.", (1,), "f5_stop")
        self.device.sleep()
        try:
            self.device.wake(self.boards)
            self.judge("f5_stop", 'start without the wire: "not ready"', "the board started", holds=False)
        except BoardFault as fault:
            self.judge("f5_stop", 'start without the wire: "not ready"', f"fault {fault.code}", fault.code == 3)
        self.switch_off_and("Put the RUN_OK wire back on TP10.")
        self.clean_start("clean_start", recording)

    def order_f6(self) -> None:
        self.make_safe()
        boot = self.device.boot_id
        self.say("  Switch off: EEG supply first, then the host supply. Wait until TP5 and TP6 are below 0.1 V.")
        self.enter("Now the wrong order on purpose: EEG supply on first, then the host supply.")
        self.need_connection()
        self.has_restarted("f6_start", boot)
        self.seen("f6_start", "Did both supplies stay below their current limit?")
        self.clean_start("f6_start")

    # ---- E ----

    def start_e3(self) -> None:
        self.start_c3()
        mark = self.device.mark()
        self.device.command("SUPPLY")
        found = self.device.wait(p.SUPPLY, 10, mark)
        for name in ("base", "expansion"):
            tp5 = self.reading("tp5", f"TP5 of the {name}")
            if not found or not tp5:
                self.judge("supply_half", f"channel 1 against half of TP5, {name}", None)
                continue
            volts = found[1][f"{name}_1"] * p.uv_per_code(1) / 1e6
            error = 100 * (volts / (tp5 / 2) - 1)
            self.judge("supply_half", f"channel 1 against half of TP5, {name}", error, abs(error) <= 2.0,
                       f"channel 1 reads {volts:.4f} V")
        self.no_fault()

    def timing_e5(self) -> None:
        self.wake()
        samples = self.record(60)
        skew = np.abs(samples.data.t1.astype(np.int64) - samples.data.t2.astype(np.int64)) / 80
        self.judge("skew", "largest distance of the two edges, with the error of the time stamp",
                   float(skew.max()) + TIME_STAMP_US, note=f"{TIME_STAMP_US} us of it is the error")
        if samples.data.index[0] == 0:
            self.judge("same_start", "distance of the first two edges after START", float(skew[0]),
                       LIMITS["skew"].holds(float(skew[0]) + TIME_STAMP_US), unit="us")
        else:
            self.judge("same_start", "distance of the first two edges after START", None)

    def pauses_e6(self) -> None:
        self.wake()

        def read(recording):
            self.say("  The board is recording. This recording is not judged, so an ordinary probe is allowed.")
            for key, question in (
                    ("pause_cs_high", "Shortest time from the last clock edge to CS high"),
                    ("pause_same_chip", "Shortest time CS stays high before the same chip is read again"),
                    ("pause_two_chips", "Shortest time between CS1 high and CS2 low"),
                    ("pause_drdy", "Shortest time without a clock edge before or after a DRDY edge")):
                self.reading(key, question)
                if end := self.device.ends.get(recording):
                    raise Unusable(f"the recording ended by itself with fault {end['cause']} while you measured. "
                                   f"{FALSE_CLOCKS}, then repeat")

        self.mention_missing(self.record(2, read, complete=False))

    def ten_minutes_wifi(self, mode: str) -> None:
        minutes = float(LIMITS["record_e7"].low.lower().replace("ten", "10"))
        self.wake()
        before = self.counters()
        window: list[tuple[int, int]] = []

        breaks = self.device.times_lost

        def check_connection() -> None:
            if mode != "OFF" and self.device.times_lost != breaks:  # the module ends the pattern then
                raise Unusable("the connection was lost, so the 10 minutes with Wi-Fi sending are not complete. That says "
                               "nothing about the board. Repeat")

        def during(_):
            window.append(self.wifi_window(mode, int(minutes * 60)))
            check_connection()

        samples = self.record(minutes * 60, during, complete=False)
        check_connection()
        length = (window[0][1] - window[0][0]) / p.TICKS_PER_S / 60
        self.judge("record_e7", f"time with Wi-Fi {mode.lower()}", length)
        self.check_status(samples, "wrong_status")
        self.check_repeated(samples)
        self.check_periods(samples)
        end = samples.end
        index, times = samples.data.index.tolist(), samples.data.t1.tolist()
        if len(index) < 2:
            raise Unusable("fewer than two samples arrived")
        period = (times[-1] - times[0]) / (index[-1] - index[0])
        first = times[0] - index[0] * period
        expected = int((end["end_ticks"] - first) // period) + 1
        self.judge("missing_samples", "samples the ADC made but the controller did not read",
                   expected - end["samples_read"], abs(expected - end["samples_read"]) <= 1,
                   "calculated from the length and the period, 1 is allowed for rounding")
        lost = self.missing(samples)
        if mode == "OFF":
            self.say(f"    {lost} samples did not fit into the queue while the radio was off. That is expected, "
                     "the device has counted every fault itself.")
        else:
            self.judge("missing_samples", "samples that did not arrive", lost)
        self.check_counters(before)

        self.capture_health()

    def capture_health(self) -> None:
        """Save hardware counters for review. Counters alone cannot establish memory margins."""
        mark = self.device.mark()
        self.device.command("WIFI STATUS")
        packet = self.device.wait(p.APP, 2, mark, lambda _, fields: isinstance(fields.get("health"), dict))
        fields = packet[1]["health"] if packet else {}
        expected = ("heap", "heap_lowest", "heap_block", "stack_sampling", "stack_connection",
                    "edge_late_ticks", "flash_writes_refused", "run_ok_off_ns", "run_ok_off_longest_ns")
        self.data["health"] = {name: fields.get(name) for name in expected}
        missing = [name for name in expected if fields.get(name) is None]
        self.data["health_review"] = "incomplete" if missing else "pending hardware review"
        if missing:
            self.say("  Pending hardware evidence. WIFI STATUS omitted " + ", ".join(missing))
        else:
            self.say("  Saved memory and timing counters. Review margins on the hardware worksheet.")
        if fields.get("flash_writes_refused"):
            self._check("writes attempted with the board on", FAIL, fields["flash_writes_refused"],
                        source="PROTOCOL.md, health", limit="0")

    # ---- Wi-Fi patterns ----

    def wifi_window(self, mode: str, seconds: int) -> tuple[int, int]:
        """Switches a traffic pattern on and waits until it is over. Returns its real start and end in ticks."""
        def over(_, content: dict) -> bool:
            wifi = content.get("wifi")
            return (isinstance(wifi, dict) and wifi.get("mode") == mode.lower() and "to_ticks" in wifi
                    and wifi["from_ticks"] != self.last_window)

        mark = self.device.mark()
        if mode == "OFF":
            self.device.expect_silence(seconds + BACK_S)
        self.device.command(f"WIFI MODE {mode} {seconds}")
        self.say(f"  Wi-Fi {mode.lower()} for {seconds} s ..." + (
            " The Wi-Fi of the board disappears and comes back. If Windows does not join it again, do it by hand."
            if mode == "OFF" else ""))
        found = self.device.wait(p.APP, seconds + BACK_S, mark, over)
        if mode == "OFF":
            self.device.expect_silence(0)
        if not found:  # the report waits in the module, so nothing is lost yet
            self.say("  The board has not reported back. JOIN ITS WI-FI AGAIN NOW. The program waits up to 5 minutes, and "
                     "nothing is lost.")
            found = self.device.wait(p.APP, PERSON_S, mark, over)
        if not found:
            raise Unusable("the device did not report when the Wi-Fi pattern began and ended")
        self.last_window = found[1]["wifi"]["from_ticks"]  # a new connection gets the last report once more
        return int(self.last_window), int(found[1]["wifi"]["to_ticks"])

    last_window: int | None = None

    def quiet_blocks(self, mode: str) -> list[np.ndarray]:
        """SPEC C4b: only samples fully inside the pattern, short blocks until 60 s are there, never joined."""
        self.wake()
        wanted, blocks, have = float(LIMITS["record_g"].low) * 250, [], 0
        seconds, repeated = 10 if mode == "OFF" else 65, np.zeros(self.boards, int)
        if mode == "OFF" and self.hello.get("queue_seconds", 0) * 250 < noise.PIECE:
            raise Unusable("the queue of the device (queue_seconds in HELLO) is shorter than the 4 s that one block needs")
        for _ in range(40):
            window: list[tuple[int, int]] = []

            def during(key):
                self.device.run(key, noise.START_CUT_S)
                window.append(self.wifi_window(mode, seconds))

            samples = self.record(noise.START_CUT_S, during, complete=False)
            # a sample is made from the 16.05 ms before its edge, all of it must lie inside
            low, high = window[0][0] + float(LIMITS["hold_back"].low) * 80_000, window[0][1]
            times = samples.data.t1.astype(np.int64)
            inside = np.flatnonzero((times >= low) & (times <= high))
            # every stretch without a gap is a block of its own
            repeated += p.repeated_frames(samples.data)
            for block in np.split(inside, np.flatnonzero(np.diff(samples.data.index[inside].astype(np.int64)) != 1) + 1):
                if len(block) >= noise.PIECE:
                    blocks.append(self.usable(samples, block))
                    have += len(block)
            self.device.forget_samples()
            self.say(f"    {have / 250:.0f} of 60 s collected")
            if have >= wanted:
                for name, count in zip(("base", "expansion"), repeated.tolist()):
                    self.judge("repeated", f"repeated frames, {name}", count, count == 0, unit="frames")
                return blocks
            if not blocks:
                raise Unusable("the queue of the device is shorter than the 4 s that one block needs")
        raise Unusable("60 s could not be collected")

    # ---- G ----

    @staticmethod
    def usable(samples: Samples, rows=slice(None)) -> np.ndarray:
        if (np.abs(samples.data.codes[rows]) >= 2**23 - 16).any():
            raise Unusable("an input is at the end of its range. Is the dummy source connected and its divider right?")
        return samples.uv[rows]

    def record_60(self) -> np.ndarray:
        """60 s without a gap in uV. The first 2 s are cut off."""
        seconds = float(LIMITS["record_g"].low)
        samples = self.record(seconds + noise.START_CUT_S + 0.1, complete=False)
        cut = noise.START_CUT_S * 250
        length = int(seconds * 250)
        index = samples.data.index
        rows = np.flatnonzero((index >= cut) & (index < cut + length))
        if len(rows) != length:
            raise Unusable(f"{length - len(rows)} of {length} samples are missing. Noise needs 60 s without a gap")
        self.check_repeated(samples)
        self.judge("gain", "gain", samples.data.gain)
        self.judge("record_g", "length that is used", len(rows) / 250)
        return self.usable(samples, rows)

    def keep_noise(self, name: str, values: np.ndarray) -> list[float]:
        self.data[name] = [round(float(v), 5) for v in values]
        return self.data[name]

    def context(self) -> dict:
        """Freeze the measurement conditions. A report can span several visits."""
        return {"board": self.state["board"], "setup": self.setup, "serials": dict(self.state["serials"]),
                "visit_id": self.state.get("visit_id"), "conditions": dict(self.state["conditions"]),
                "bench_plan_sha256": self.state["bench_plan_sha256"]}

    def base_noise(self) -> np.ndarray:
        """Accept only a passing G1 for this apparatus, visit, firmware and bench plan."""
        result = self.state["steps"].get(f"G1 ({self.setup})", {})
        part = result.get("parts", {}).get("noise", {})
        synthetic = self.is_synthetic()
        expected = SIMULATED if synthetic else PASS
        attempt = result.get("attempt_id")
        if (not attempt or part.get("attempt_id") != attempt or part.get("synthetic") is not synthetic
                or part.get("verdict") != expected or step_verdict(result) != expected
                or not part.get("checks") or any(c["verdict"] != expected for c in part["checks"])):
            raise Unusable(f"step G1 must have a successful {self.setup} result of the same kind first")
        ctx = self.context()
        if (ctx["bench_plan_sha256"] != BENCH_SHA256 or not ctx["visit_id"] or part.get("context") != ctx
                or any(not ctx["conditions"].get(k) for k in ("room temperature", "instruments", "EEG supply"))
                or any(not ctx["serials"].get(k) for k in ("base", "expansion")[:self.boards])
                or len(set(ctx["serials"].values())) != self.boards
                or any(self.hello.get(k) is None or self.hello[k] != part.get(k) for k in RUNTIME_FIELDS)):
            raise Unusable("step G1 belongs to a different board, visit, conditions, firmware or plan. Repeat G1")
        values = part.get("data", {}).get("noise_uv")
        if (not isinstance(values, list) or len(values) != self.boards * 6
                or any(type(v) not in (int, float) or not np.isfinite(v) or v <= 0 for v in values)):
            raise Unusable("step G1 has missing or invalid per-channel noise values. Repeat G1")
        nominal = float(LIMITS["noise"].low)
        if any(not nominal / ABOUT <= v <= nominal * ABOUT for v in values):
            raise Unusable("step G1 values are outside its accepted noise range. Repeat G1")
        self.data["g1_attempt_id"] = attempt
        return np.asarray(values, dtype=float)

    def noise_g1(self) -> None:
        self.wake()
        uv = self.record_60()
        expected = float(LIMITS["noise"].low)
        for channel, value in enumerate(self.keep_noise("noise_uv", noise.noise_uv(uv)), 1):
            self.judge("noise", f"noise of channel {channel}", value, expected / ABOUT <= value <= expected * ABOUT,
                       f'the plan says "about", the program allows {expected / ABOUT} to {expected * ABOUT} uV')
        for channel, value in enumerate(self.keep_noise("offset_uv", uv.mean(axis=0)), 1):
            self.noted("note_g1", f"offset of channel {channel}", value, "uV")
        self.noted("note_g1", "share of the noise power that all channels have in common",
                   100 * noise.common_share(uv), "%")

    def noise_g2(self, channel: int) -> None:
        base = self.base_noise()
        self.switch_off_and(f"200 kohm in place of 10 kohm in the lead of channel {channel}. All others 10 kohm.")
        self.wake()
        value = self.keep_noise("noise_uv", noise.noise_uv(self.record_60()))[channel - 1]
        self.noted("note_g2", f"noise of channel {channel} with 200 kohm", value, "uV rms",
                   f"{value / base[channel - 1]:.2f} times step G1")

    def noise_g3(self, mode: str) -> None:
        base = self.base_noise()
        values = self.keep_noise("noise_uv", noise.noise_of_blocks(self.quiet_blocks(mode)))
        for channel, value in enumerate(values, 1):
            self.noted("note_g3", f"noise of channel {channel}, Wi-Fi {mode.lower()}", value, "uV rms",
                       f"{value / base[channel - 1]:.2f} times step G1")

    def compare_g4(self) -> None:
        self.wake()
        uv = self.record_60()
        rms, offset = noise.noise_uv(uv), uv.mean(axis=0)
        self.keep_noise("noise_uv", rms)
        for c in range(6):
            self.noted("note_g4", f"noise, channel {c + 7} against channel {c + 1}", float(rms[c + 6] / rms[c]), "times",
                       f"{rms[c]:.3f} and {rms[c + 6]:.3f} uV rms")
            self.noted("note_g4", f"offset, channel {c + 7} minus channel {c + 1}", float(offset[c + 6] - offset[c]), "uV")

    def bias(self, pairs: int) -> None:
        """BIAS on with its two steps, then the registers are read back and judged."""
        answer = self.device.command(f"BIAS ARM {pairs}")
        code = re.search(r"CODE (\d+)", answer)
        if not code:
            raise NoAnswer("The device gave no code for BIAS.")
        self.device.command(f"BIAS ON {pairs} {code[1]}")
        registers = self.read_registers()
        self._bias_set = self.bias_settings(registers)
        base = registers.get(1)
        config3 = None if base is None else base[3] & 0xFE
        self.judge("bias_config3", f"CONFIG3 of the base with {pairs} pairs", config3, shown=base and f"0x{base[3]:02X}")
        if base:
            both = base[0x0D] if base[0x0D] == base[0x0E] else -1
            self.judge(f"sense_{pairs}", f"sense registers with {pairs} pairs", both, unit="",
                       shown=f"0x{base[0x0D]:02X} and 0x{base[0x0E]:02X}")
        if 2 in registers:
            self.judge("config3", "CONFIG3 of the expansion: BIAS stays off", registers[2][3] & 0xFE,
                       shown=f"0x{registers[2][3]:02X}")
        self.say("  BIAS is ON. If it rings or sits at 0 V or 5 V: EEG supply off at once.")

    @staticmethod
    def bias_settings(registers: dict[int, bytes]) -> dict[int, tuple[int, int, int]]:
        """CONFIG3 and the sense registers. Bit 0 of CONFIG3 is a measurement of the chip and may change."""
        return {slot: (r[3] & 0xFE, r[0x0D], r[0x0E]) for slot, r in registers.items()}

    def bias_stayed_on(self) -> None:
        """After a fault the board starts again by itself, but with BIAS off. Readings from then on say nothing."""
        self.no_fault()
        if self.bias_settings(self.read_registers()) != self._bias_set:
            raise Unusable("BIAS did not stay on during the measurement. Repeat")

    def bias_g5(self) -> None:
        self.wake()
        self.bias(0)
        tp5 = self.reading("tp5", "TP5 of the base")
        middle = self.ask_number("R20 pad 1, the left pad", "V")
        difference = None if tp5 is None or middle is None else abs(middle - tp5 / 2)
        self.judge("bias_middle", "distance of R20 pad 1 from half of TP5", difference,
                   note="" if middle is None else f"R20 reads {middle:g} V")
        self.bias_stayed_on()

    def bias_g6(self, pairs: int) -> None:
        self.wake()
        self.bias(pairs)
        if pairs == 6:
            step = self.ask_number("Scope at R20 pad 1: height of the step, with its sign", "V")
            expected = float(LIMITS["bias_step"].low)
            error = None if step is None else 100 * abs(step / expected - 1)
            self.judge("bias_step_error", f"step at R20 against {expected} V", error,
                       note="" if step is None else f"step {step:g} V")
        self.reading("overshoot", f"Overshoot with {pairs} pairs")
        self.reading("settle", f"Time until it is quiet with {pairs} pairs")
        if self.checks[-1]["verdict"] == FAIL or self.checks[-2]["verdict"] == FAIL:
            self.say("    Above 10 % overshoot: fit R20 = 150 kohm and repeat from G6. If it rings without end or sits "
                     "at a rail: BIAS off and stop (BENCH.md line 395).")
        self.bias_stayed_on()

    def bias_g7(self) -> None:
        try:
            self.wake()
            self.bias(6)
            self.reading("overshoot_stress", "Overshoot with 200 kohm and 1 nF")
            self.bias_stayed_on()
        finally:  # also after "stop" and after a fault
            self.say("  DO NOT FORGET, also if you stop here: with the supplies off take the 1 nF off and put the 10 kohm back "
                     "for REF and BIAS.")
        self.switch_off_and("Take the 1 nF off. Put the 10 kohm back for REF and BIAS.")
        self.seen("stress_off", "Is the 1 nF off and are both 10 kohm resistors back?")

    def bias_g8(self) -> None:
        self.wake()
        self.bias(6)
        for rail in ("5 V", "ground"):
            self.reading("recovery", f"S pulled to {rail} through 10 kohm, then released: time until R20 is back at half")
        self.bias_stayed_on()

    def bias_g9(self) -> None:
        self.wake()
        self.bias(0)
        before = self.record_60()
        self.bias_stayed_on()
        self.bias(6)
        after = self.record_60()
        self.bias_stayed_on()
        reduction, above = noise.reduction_db(before, after)
        if above[0] < 20:  # dB above the noise beside it, a clear line
            raise Unusable("channel 1 shows no clear 50 Hz with 0 pairs. Is the generator on and set to a sine?")
        self.keep_noise("reduction_db", reduction)
        self.judge("reduction_" + self.setup, "50 Hz on channel 1, 6 pairs against 0 pairs", float(reduction[0]),
                   note="less by")

    def bias_g10(self) -> None:
        base = self.base_noise()
        self.wake()
        self.bias(6)
        values = self.keep_noise("noise_uv", noise.noise_uv(self.record_60()))
        self.bias_stayed_on()
        for channel, value in enumerate(values, 1):
            self.judge("noise_with_bias", f"channel {channel} against step G1", 100 * (value / float(base[channel - 1]) - 1),
                       note=f"{value:.3f} and {base[channel - 1]:.3f} uV rms")

    # ---- running and saving ----

    def is_synthetic(self) -> bool:
        return bool(self.device is None or self.device.synthetic_seen or self.hello.get("synthetic") is not False
                    or "simulator" in str(self.hello.get("firmware", "")).lower())

    def save(self) -> None:
        temporary = self.folder / "report.json.tmp"
        temporary.write_text(json.dumps(self.state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        os.replace(temporary, self._file)
        (self.folder / "report.md").write_text(markdown(self.state), encoding="utf-8", newline="\n")

    def conditions(self) -> None:
        """Start a new visit after a change of date or equipment. Never infer the two stack serials."""
        serials = self.state["serials"]
        for key in ("base", "expansion")[:self.boards]:
            if not serials.get(key):
                serials[key] = self._line(f"  Serial or physical label of the {key} board: ").strip()
                if not serials[key]:
                    raise StopStep("Board ID required")
        if serials["base"] == serials.get("expansion"):
            raise ValueError("Use distinct physical IDs for the base and expansion.")
        today = datetime.now().astimezone().date().isoformat()
        if self.new_visit or self.state.get("visit_date") != today:
            self.state.update(visit_date=today, visit_id=uuid4().hex, conditions={})
            self.new_visit = False
        for name, question in (("room temperature", "Room temperature"),
                               ("instruments", "Instruments, settings, fixture and accuracy or the settings filename"),
                               ("EEG supply", "Voltage and current limit of the EEG supply")):
            if not self.state["conditions"].get(name):
                answer = self._line(f"  {question} (Enter = stop): ").strip()
                if not answer:
                    self.say("  Record the conditions before measuring.")
                    raise StopStep("Missing measurement conditions")
                self.state["conditions"][name] = answer

    def begin_attempt(self, result: dict, step: Step, again: bool) -> None:
        previous = step_verdict(result)
        if result["parts"] and (again or result.get("shutdown_unconfirmed") or previous in (FAIL, PASS, SIMULATED, INVALID)
                                or any(v.get("context") != self.context() for v in result["parts"].values())):
            result["old_attempts"].append({"verdict": previous, "parts": result["parts"],
                                           "attempt_id": result.get("attempt_id"), "reason": result.pop("stale", ""),
                                           "shutdown_unconfirmed": bool(result.get("shutdown_unconfirmed"))})
            result["parts"] = {}
        if result["parts"]:
            return
        result.pop("shutdown_unconfirmed", None)
        result["attempt_id"] = uuid4().hex
        if step.id == "G1":
            for name in DEPENDENT_NOISE:
                other = self.state["steps"].get(f"{name} ({self.setup})")
                if other and other["parts"]:
                    other["stale"] = "G1 was repeated. Repeat this step with the new reference."

    def run(self, step: Step, again: bool = False) -> str:
        """Runs what is still missing of a step. Returns its verdict."""
        name = step.id if len(step.setups) == 1 else f"{step.id} ({self.setup})"
        result = self.state["steps"].setdefault(name, {"title": step.title, "all_parts": [], "parts": {}, "old_attempts": []})
        parts = step.parts_for(self.setup)
        result["all_parts"] = [part for part, _ in parts]
        previous = self.state.get("conditions", {})
        if previous and not self.new_visit:
            self.say(f"  Saved visit {self.state.get('visit_date')}, boards {self.state['serials']}: {previous}")
            self.say("  If instruments, fixtures or conditions changed, stop and run again with --new-visit.")
        self.say(f"\n=== {name}: {step.title}\n\nConnect:")
        for line in step.connect:
            self.say(f"  - {line}")
        self.say(f"Probe: {step.probe}\nThe program: {step.does}\n\nSafety (BENCH.md):")
        for line in step.safety:
            self.say(f"  - {SAFETY_INTRO.get(line, '')}{SAFETY[line].replace('**', '').replace('`', '')} (line {line})")
        self.say('\nType "stop" at any question to go on another day. Enter alone means: not measured.')
        try:
            if not self.ask_yes("Is everything connected like this, and is every safety line true?"):
                self.say("  Then nothing is switched on. The step is NOT DONE.")
                return NOT_DONE
            self.conditions()
            self.begin_attempt(result, step, again)
            self.save()
            for part, function in parts:
                old = result["parts"].get(part)
                if old and old["verdict"] in (PASS, SIMULATED):
                    self.say(f"  {part}: already done")
                    continue
                if old:
                    result["old_attempts"].append({"verdict": old["verdict"], "parts": {part: old}})
                self.run_part(result, part, function)
                if result["parts"][part]["verdict"] not in (PASS, SIMULATED) or firmware_changed(result):
                    self.say("  Stop here. Review the result and correct the cause before continuing.")
                    break
        except StopStep:
            self.say("  Stopped. What is done is saved. Start the same step again to go on.")
            return NOT_DONE
        finally:
            try:
                self.make_safe()
            except (DeviceError, OSError):
                # A disconnected device has not acknowledged IF_EN low. Never green-light a next step.
                if result["parts"]:
                    result["shutdown_unconfirmed"] = True
                    self.save()
        verdict = step_verdict(result)
        self.say(f"=== {name}: {verdict}. Report: {self.folder / 'report.md'}")
        return verdict

    def run_part(self, result: dict, part: str, function) -> None:
        self.say(f"\n  --- {part}")
        self.checks, self.data = [], {}
        self.hello = {}
        raw_start = self.device.capture.received if self.device and self.device.capture else 0
        try:
            self.need_connection()
            self.device.synthetic_seen = False
            function(self)
        except StopStep:
            raise
        except BoardFault as fault:
            self._check("the board reported a fault", FAIL, fault.code, "fault code", note=str(fault).replace("\n", " "))
        except (Unusable, ValueError) as error:
            self._check("the measurement cannot be used", INVALID, None, note=str(error))
        except Refused as error:
            self._check("the device refused a command", INVALID, None, note=str(error))
        except OSError as error:
            self.say("  No connection. Run `doctor` with the same --tcp address, it finds the cause. "
                     "In your own network `bench` needs --tcp with the address of the module.")
            self._check("the connection to the board", NOT_DONE, None, note=str(error))
        except DeviceError as error:
            self._check("the connection to the board", NOT_DONE, None, note=str(error))
        synthetic = bool(self.hello) and self.is_synthetic()  # without HELLO nothing was measured
        for check in self.checks:
            if synthetic and check["verdict"] == PASS:
                check["verdict"] = SIMULATED
        result["parts"][part] = {
            "verdict": overall([check["verdict"] for check in self.checks]),
            "date": datetime.now().astimezone().isoformat(timespec="seconds"),
            "synthetic": synthetic,
            "attempt_id": result["attempt_id"], "context": self.context(),
            "raw": self.raw_span(raw_start),
            **{name: self.hello.get(name) for name in RUNTIME_FIELDS},
            "checks": self.checks, "data": self.data}
        self.save()

    def raw_span(self, start: int) -> dict | None:
        capture = self.device.capture if self.device else None
        if not capture:
            return None
        return {"file": (capture.folder / "raw.bin").relative_to(self.folder).as_posix(),
                "start_byte": start, "end_byte_exclusive": capture.received}

    def close(self) -> None:
        if self.device:
            self.device.close()


def firmware_changed(result: dict) -> bool:
    """Parts of one step that ran on different firmware do not belong together."""
    return len({tuple(part.get(k) for k in (*RUNTIME_FIELDS, "synthetic"))
                for part in result["parts"].values() if part.get("git")}) > 1


def step_verdict(result: dict) -> str:
    parts = result["parts"]
    if result.get("shutdown_unconfirmed"):
        prior = overall([part["verdict"] for part in parts.values()])
        return prior if prior in (FAIL, NOT_DONE) else INVALID
    if result.get("stale") or firmware_changed(result):
        return INVALID
    return overall([parts[name]["verdict"] if name in parts else NOT_DONE for name in result["all_parts"]])


# ---- report ----

def _cell(value) -> str:
    text = "no reading" if value is None else str(value)
    return re.sub(r"\s+", " ", text).replace("|", "/").replace("<", "&lt;")


def markdown(state: dict) -> str:
    results = state["steps"]
    lines = [f"# Bench report: {_cell(state['board'])}", "", f"**{p.BENCH_ONLY}**", ""]
    if any(part["synthetic"] for result in results.values() for part in result["parts"].values()):
        lines += ["**SIMULATED: this report contains data that did not come from a board. It proves nothing about "
                  "hardware.**", ""]
    lines += [f"Limits from BENCH.md, SHA-256 `{state['bench_plan_sha256']}`.", ""]
    lines += [f"Setup: {_cell(state['setup'])}. Board IDs: {_cell(state['serials'])}.", ""]
    lines += [f"- {name}: {_cell(value) or 'not written down'}" for name, value in state["conditions"].items()]
    lines += ["", "| Step | Verdict | Date | Firmware git | Dirty | Build |", "| --- | --- | --- | --- | --- | --- |"]
    names = [s.id if len(s.setups) == 1 else f"{s.id} ({setup})" for s in STEPS for setup in s.setups]
    for name in names:
        result = results.get(name)
        parts = list(result["parts"].values()) if result else []
        last = parts[-1] if parts else {}
        lines.append(f"| {name} | {step_verdict(result) if result else NOT_DONE} | "
                     + " | ".join(_cell(last.get(k)) if parts else "" for k in ("date", "git", "dirty", "build")) + " |")
    for name in names:
        if name not in results:
            continue
        result = results[name]
        lines += ["", f"## {name}: {result['title']}", "", f"Verdict: **{step_verdict(result)}**"]
        if result.get("shutdown_unconfirmed"):
            lines += ["", "**STOP** · Shutdown was not acknowledged. Check both rails and the failure before retrying."]
        if result.get("stale"):
            lines += ["", f"**Stale** · {result['stale']}"]
        if firmware_changed(result):
            lines += ["", "The firmware changed in the middle of this step. Repeat it."]
        for part, content in result["parts"].items():
            lines += ["", f"### {part}: {content['verdict']}", "",
                      f"{content['date']}, firmware {_cell(content['firmware'])}, git {_cell(content['git'])}, "
                      f"dirty {_cell(content['dirty'])}, build {_cell(content['build'])}", "",
                      f"Attempt `{content['attempt_id']}`. Visit `{content['context']['visit_id']}`.",
                      f"Conditions: {_cell(content['context']['conditions'])}. Raw: {_cell(content['raw'])}.",
                      *([f"Health ({content['data']['health_review']}): {_cell(content['data']['health'])}."]
                        if "health" in content["data"] else []),
                      *([f"G1 reference `{content['data']['g1_attempt_id']}`."] if content['data'].get('g1_attempt_id') else []), "",
                      "| Check | Value | Limit | Source | Verdict | Note |", "| --- | --- | --- | --- | --- | --- |"]
            lines += [f"| {_cell(c['what'])} | {_cell(c['value'])} {c['unit']} | {_cell(c['limit'])} | {c['source']} | "
                      f"{c['verdict']} | {_cell(c['note'])} |" for c in content["checks"]]
        missing = [part for part in result["all_parts"] if part not in result["parts"]]
        if missing:
            lines += ["", f"Not done yet: {', '.join(missing)}"]
        if result["old_attempts"]:
            lines += ["", "Earlier attempts, kept in report.json: "
                      + ", ".join(attempt["verdict"] for attempt in result["old_attempts"])]
    return "\n".join(lines) + "\n"


# ---- the steps ----

_POWER = (3, 29, 30, 32, 33, 34, 35, 45, 46, 47, 49, 53, 61, 70)
_ONE = _POWER + (39,)
_STACK = _POWER + (41, 356)
_BIAS = (57, 65, 121, 384, 395)
_BASE_WIRING = ("Base on its spacers. Module in the carrier, ribbon and RUN_OK wire in, EEG lead in J12.",
                "Wire from J18 hole 5 to hole 8 is in.",
                "Dummy source on J1 to J6, J9 and J10, with its divider (two 100 kohm and 1 uF). BIAS is off.")
_STACK_WIRING = ("Base and expansion joined. The wire from J18 hole 5 to hole 8 is OUT.",
                 "Module in the carrier, ribbon and RUN_OK wire in, EEG lead in J12 of the base.",
                 "Dummy source with 12 leads to both boards, with its divider. BIAS is off.")
_G_WIRING = ("Base alone: wire from J18 hole 5 to hole 8 in. Stack: wire out, 12 leads.",
             "Dummy source with 10 kohm in every lead, inside its metal box, box on TP1.",
             "Divider (two 100 kohm to TP5 and TP1) and 1 uF on S. BIAS is off.")
_NO_STRESS = "The 1 nF of G7 is off, 10 kohm for REF and BIAS."
_BIAS_WIRING = ("Divider and 1 uF are OFF. 100 pF from S to TP1. The BIAS lead is in J10.",
                "Generator ground on the same ground pin as the scope.")


def _part(method, *arguments):
    return lambda bench: method(bench, *arguments)


def _spi_parts(voltages=("",)) -> tuple:
    parts = []
    for key in voltages:
        name = {"spi_low_voltage": " at 8.0 V", "spi_high_voltage": " at 9.0 V"}.get(key, "")

        def with_voltage(function, key=key):
            def run(bench):
                if not key or bench.set_voltage(key):
                    function(bench)
            return run

        parts += [("C4.1 registers" + name, with_voltage(Bench.spi_registers)),
                  ("C4.2 chip number" + name, with_voltage(Bench.spi_id)),
                  ("C4.3 ten minutes" + name, with_voltage(Bench.ten_minutes))]
    return tuple(parts)


def _supply_off_parts(end: str, *limits: str) -> tuple:
    pairs = (("TP5", "C20 pad 1"), ("TP6", "C22 pad 1"), ("C42 pad 1", "TP5"))
    return (*((f"{first} minus {second}", _part(Bench.supply_off, first, second, limit, end))
              for (first, second), limit in zip(pairs, limits, strict=True)), ("clean start", Bench.start_after_supply_off))


def _stop_parts(at: str, clock: str, mark: str, clock_limit: str, run_ok_limit: str, *tp9: tuple[str, str]) -> tuple:
    return (("clock", _part(Bench.stop_test, at, clock, mark, clock_limit)),
            ("RUN_OK", _part(Bench.stop_test, at, "TP10", mark, run_ok_limit, tp9)))


_REVERSE = _supply_off_parts("adc_running", "reverse_tp5", "reverse_tp6", "reverse")
_STARTS = tuple((f"start {n}", _part(Bench.one_start, n)) for n in range(1, 21))
_BOTH = ("base", "stack")

STEPS = (
    Step("C3", "Start of the base", ("base",), _BASE_WIRING,
         "Voltmeter at C24 pad 1 and later at C42 pad 1. Ammeter of the EEG supply.",
         "starts the board, checks chip number, slot code, registers and the time of the first samples.",
         _ONE, (("start", Bench.start_c3),)),
    Step("C4", "SPI at 1 MHz, base", ("base",), _BASE_WIRING, "None. No probe on the clock lines.",
         "tests the registers 100,000 times, reads the chip number at both sampling points, records 10 minutes.",
         _ONE + (55,), _spi_parts()),
    Step("C5.1", "20 starts of the base", ("base",), _BASE_WIRING, "Voltmeter at TP5 and TP6.",
         "starts the board 20 times and checks each start. You switch the EEG supply off and on each time.",
         _ONE, _STARTS + (("temperature", Bench.temperature),)),
    Step("C5.2", "Reverse voltages at switch-off, base", ("base",), _BASE_WIRING,
         "Two scope probes on the base: TP5 and C20 pad 1, then TP6 and C22 pad 1, then C42 pad 1 (the left pad) and TP5.",
         "records while you switch the EEG supply off, once for each pair of points.", _ONE + (48,), _REVERSE),
    Step("C6", "Stop while recording, base", ("base",),
         _BASE_WIRING + ("100 ohm resistor with a clip on TP1, ready for TP8.",),
         "Scope: TP8 and TP18, then in a second stop TP8 and TP10. Voltmeter at TP9. An ordinary probe at TP18 is allowed here.",
         "records, looks for the end mark, checks what was kept, the rest time and a clean new start. Twice.",
         _ONE + (57,), _stop_parts("base", "TP18", "mark", "clock_stop", "run_ok_fall",
                                   ("tp9_low", "Is TP9 low now, with the resistor connected?"))),
    Step("E3", "Start of the stack", ("stack",), _STACK_WIRING,
         "Voltmeter at C24 pad 1, C42 pad 1 of the base and TP5 of both boards. Ammeter of the EEG supply.",
         "starts both chips, checks slot codes 01 and 10, lets each chip measure its own 5 V supply.",
         _STACK, (("start", Bench.start_e3),)),
    Step("E4", "SPI of both chips at 8.0 V and 9.0 V", ("stack",), _STACK_WIRING,
         "Voltmeter at the EEG supply. No probe on the clock lines.",
         "does all of C4 for each chip at both voltages.",
         _STACK + (55,), _spi_parts(("spi_low_voltage", "spi_high_voltage"))),
    Step("E5", "Equal timing of both chips", ("stack",), _STACK_WIRING, "None.",
         "records 60 s and compares the time stamps of both DRDY edges.", _STACK + (55,), (("timing", Bench.timing_e5),)),
    Step("E6", "SPI pauses", ("stack",), _STACK_WIRING,
         "Scope on the top of the base: SPI clock at TP17, DRDY at TP3, chip selects at the module side of the carrier "
         "(CS1 at RH5, CS2 at RH11).",
         "records so that the pauses can be measured. It cannot see them itself.", _STACK, (("pauses", Bench.pauses_e6),)),
    Step("E7", "Ten minutes with Wi-Fi off and with Wi-Fi sending", ("stack",), _STACK_WIRING, "None.",
         "records twice and checks the counters of the device, the status words and the periods.",
         _STACK + (55,), (("Wi-Fi off", _part(Bench.ten_minutes_wifi, "OFF")),
                          ("Wi-Fi sending", _part(Bench.ten_minutes_wifi, "CONTINUOUS")))),
    Step("E8", "20 starts of the stack", ("stack",), _STACK_WIRING,
         "Voltmeter at TP5, TP6, TP8 and TP9 of both boards. At the end two scope probes on the base, as in C5.2.",
         "starts the stack 20 times and checks each start. You switch the EEG supply off and on each time. Then it records "
         "while you switch off, once for each pair of points.",
         _STACK + (48,), _STARTS + _REVERSE),
    Step("F1", "Common stop from the expansion", ("stack",),
         _STACK_WIRING + ("100 ohm resistor with a clip on TP1 of the expansion, ready for TP8 of the expansion.",),
         "Scope: TP8 of the expansion and TP2 of the base, then in a second stop TP8 of the expansion and TP10 of the base. "
         "Voltmeter at both TP9.",
         "records, looks for the end mark, checks what was kept, the rest time and a clean new start. Twice.",
         _STACK + (57,), _stop_parts("expansion", "TP2", "f1_mark", "f1_clock", "f1_run_ok",
                                     ("f1_tp9", "Is TP9 low on both boards now, with the resistor connected?"))),
    Step("F2", "Common stop from the base", ("stack",),
         _STACK_WIRING + ("100 ohm resistor with a clip on TP1 of the base, ready for TP8 of the base.",),
         "Scope: TP8 and TP2 of the base, then in a second stop TP8 and TP10. Voltmeter at both TP9.",
         "the same as F1.", _STACK + (57,),
         _stop_parts("base", "TP2", "f1_mark", "f1_clock", "f1_run_ok",
                     ("f2_tp9", "Is TP9 of the base low now, with the resistor connected?"),
                     ("f2_tp9", "Is TP9 of the expansion still high now?"))),
    Step("F3", "EEG supply off while recording", ("stack",), _STACK_WIRING,
         "Two scope probes on the base: TP5 and C20 pad 1, then TP6 and C22 pad 1, then C42 pad 1 (the left pad) and TP5.",
         "records while you switch off, once for each pair of points, and looks for the end mark.", _STACK + (48,),
         _supply_off_parts("f3_end", "f3_reverse", "f3_reverse", "f3_reverse")),
    Step("F4", "Host supply off while recording", ("stack",), _STACK_WIRING,
         "Voltmeter at the outputs of the buffers U4, U5 and U7 of the base.",
         "notices the lost connection, waits for the controller and checks a clean start.",
         _STACK, (("host off", Bench.stop_f4),)),
    Step("F5", "RUN_OK wire pulled", ("stack",), _STACK_WIRING, "None. Only the single wire at TP10 is pulled.",
         "checks that the recording ends and that the board then reports not ready.",
         _STACK, (("wire off", Bench.stop_f5),)),
    Step("F6", "Wrong order of the supplies", ("stack",), _STACK_WIRING, "Look at the current of both supplies.",
         "checks a clean start afterwards.", _STACK, (("wrong order", Bench.order_f6),)),
    Step("G1", "Noise with the inputs at S", _BOTH, _G_WIRING, "None.",
         "records 60 s, calculates noise from 0.5 to 40 Hz, offset and the common share.",
         _POWER + (55,), (("noise", Bench.noise_g1),)),
    Step("G2", "Noise with 200 kohm, one channel at a time", _BOTH, _G_WIRING, "None.",
         "records 60 s for each channel and compares with G1.", _POWER + (55,),
         tuple((f"channel {c}", _part(Bench.noise_g2, c)) for c in range(1, 7)),
         tuple((f"channel {c}", _part(Bench.noise_g2, c)) for c in range(7, 13))),
    Step("G3", "Noise with four kinds of Wi-Fi traffic", _BOTH, _G_WIRING, "None.",
         "changes the traffic, collects 60 s for each kind and compares with G1. With the radio off it collects "
         "short blocks, because the board can only keep a few seconds.", _POWER + (55,),
         tuple((f"Wi-Fi {m.lower()}", _part(Bench.noise_g3, m)) for m in ("OFF", "IDLE", "CONTINUOUS", "BURST"))),
    Step("G4", "Base against expansion", ("stack",), _STACK_WIRING, "None.",
         "records 60 s and compares equal channels.", _STACK + (55,), (("compare", Bench.compare_g4),)),
    Step("G5", "BIAS on without sense inputs", _BOTH, _BIAS_WIRING + ("Generator off.",),
         "Voltmeter at R20 pad 1 and TP5 of the base.", "switches BIAS on in two steps and reads the registers back.",
         _POWER + _BIAS, (("rest level", Bench.bias_g5),)),
    Step("G6", "BIAS step with 1, 2, 3 and 6 pairs", _BOTH,
         _BIAS_WIRING + ("Generator: 5 Hz square wave, 2 V peak to peak, through 10 Mohm into S.",),
         "Scope at R20 pad 1.", "switches the sense pairs and reads the registers back.", _POWER + _BIAS,
         tuple((f"{n} pairs", _part(Bench.bias_g6, n)) for n in (1, 2, 3, 6))),
    Step("G7", "BIAS stress", _BOTH,
         _BIAS_WIRING + ("Generator as in G6. 200 kohm for REF and BIAS, 1 nF from J10 to ground.",),
         "Scope at R20 pad 1.", "switches BIAS on with 6 pairs.", _POWER + _BIAS, (("stress", Bench.bias_g7),)),
    Step("G8", "BIAS recovery", _BOTH, _BIAS_WIRING + (_NO_STRESS, "10 kohm, ready to pull S to 5 V and then to ground."),
         "Scope at R20 pad 1.", "switches BIAS on with 6 pairs.", _POWER + _BIAS, (("recovery", Bench.bias_g8),)),
    Step("G9", "50 Hz with and without BIAS", _BOTH,
         _BIAS_WIRING + (_NO_STRESS, "Generator: 50 Hz sine, 2 V peak to peak, through 10 Mohm into S. 200 kohm on channel 1."),
         "None.", "records with 0 and with 6 pairs and gives the reduction in dB.", _POWER + _BIAS + (55,),
         (("50 Hz", Bench.bias_g9),)),
    Step("G10", "Noise with BIAS on", _BOTH, _BIAS_WIRING + (_NO_STRESS, "Generator off. 10 kohm in every lead again."), "None.",
         "records 60 s with 6 pairs and compares with G1.", _POWER + _BIAS + (55,), (("noise", Bench.bias_g10),)),
)
