"""Every number the bench program judges with, in one place, each with its line in the bench plan.

`line` is the line of BENCH.md (A0.8 RC3.1) and `quote` the words that stand there. The numbers are kept as
text exactly as they are printed in the plan. software/tests/test_limits.py compares all of them with a copy
of that file, so a typing error here cannot survive.
"""

from __future__ import annotations

from dataclasses import dataclass

# SHA-256 of BENCH.md with LF line ends. The report names it, so it is clear which plan was used.
BENCH_SHA256 = "a694173cc673c4e7eacaa837042b144675c238b9183f97dcccc69abe315e0e7a"
_WORDS = {"no": 0.0, "three": 3.0, "ten": 10.0}


def number(text: str) -> float:
    """A number as the plan prints it: 4.455, +0.25, 100,000, 0x96, No, three."""
    plain = text.lower().replace(",", "")
    if plain in _WORDS:
        return _WORDS[plain]
    return float(int(plain, 16)) if plain.startswith("0x") else float(plain)


@dataclass(frozen=True)
class Limit:
    line: int
    quote: str
    low: str = ""
    high: str = ""
    unit: str = ""
    strict: bool = False  # the value must be above `low`, not equal

    def holds(self, value: float) -> bool:
        if self.low and (value < number(self.low) or self.strict and value == number(self.low)):
            return False
        return not self.high or value <= number(self.high)

    @property
    def text(self) -> str:
        if self.low == self.high:
            words = self.low
        elif self.low and self.high:
            words = f"{self.low} to {self.high}"
        else:
            words = f"above {self.low}" if self.strict else f"at least {self.low}" if self.low else f"at most {self.high}"
        return f"{words} {self.unit}".strip()

    @property
    def source(self) -> str:
        return f"BENCH.md line {self.line}"


def _exact(line: int, value: str, quote: str, unit: str = "") -> Limit:
    return Limit(line, quote, value, value, unit)


LIMITS = {
    # Supplies and rails
    "eeg_voltage": Limit(29, "8.0 to 9.0 V, normally 8.5 V", "8.0", "9.0", "V"),
    "tp5": Limit(62, "`TP5` leaves 4.890 to 5.110 V", "4.890", "5.110", "V"),
    "tp6": Limit(62, "`TP6` leaves 3.224 to 3.376 V", "3.224", "3.376", "V"),
    "tp8": Limit(336, "| `TP8` | above 3.0 V |", "3.0", "", "V", strict=True),
    # C3
    "vcap1": Limit(290, "Measure `C24` pad 1: above 1.1 V", "1.1", "", "V", strict=True),
    "chip_id": _exact(292, "0x1D", "ID register: `(ID & 0x1F) == 0x1D`"),
    "slot_base": _exact(292, "01", "`01` on the base"),
    "slot_expansion": _exact(292, "10", "`10` on the expansion"),
    "config1": _exact(293, "0x96", "CONFIG1 = 0x96"),
    "config3": _exact(293, "0xE8", "CONFIG3 = 0xE8 (internal reference on, BIAS off)"),
    "vref": Limit(294, "Measure `C42` pad 1: 4.455 to 4.545 V", "4.455", "4.545", "V"),
    "first_drdy": _exact(295, "16.0", "The first DRDY comes after 16.0 ms", "ms"),
    "current_base": Limit(295, "EEG current at most 53 mA", "", "53", "mA"),
    # C4
    "spi_rounds": Limit(301, "read all 24 registers, 100,000 times", "100,000", "", "rounds"),
    "spi_wrong_bits": Limit(301, "No wrong bit is allowed", "", "No", "wrong bits"),
    "spi_id": Limit(302, "Both should work at 1 MHz"),
    "status": _exact(303, "0xC", "Every status word must start with `C`, with a constant slot code"),
    "period": _exact(303, "4", "Every DRDY period must be 4 ms", "ms"),
    "short_period": Limit(303, "A period that is 0.49 us short means a false master clock", "", "0.49", "us"),
    "record_c4": Limit(303, "Record 10 minutes", "10", "", "minutes"),
    # C5, C6
    "starts": Limit(309, "20 starts, all complete, all values inside the limits", "20", "", "starts"),
    "adc_running": Limit(310, "Reverse voltage at switch-off with the ADC running"),
    "reverse": Limit(310, "Limit +0.25 V, including measuring error", "", "+0.25", "V"),
    "reverse_tp5": Limit(239, "| `TP5` minus `C20` pad 1 | +0.25 V |", "", "+0.25", "V"),
    "reverse_tp6": Limit(240, "| `TP6` minus `C22` pad 1 | +0.25 V |", "", "+0.25", "V"),
    "clock_stop": Limit(318, "| Clock at `TP18` | stops within 5 us |", "", "5", "us"),
    "run_ok_fall": Limit(319, "| `RUN_OK` at `TP10` | falls within 10 us |", "", "10", "us"),
    "tp9_low": Limit(320, "| `TP9` | low |"),
    "mark": Limit(321, "ends with a mark. Nothing from the disturbed time is kept"),
    "clean_start": Limit(323, "After the resistor is gone, a clean start must work"),
    "hold_back": Limit(404, "Hold each sample back for at least 16.05 ms before it counts as good", "16.05", "", "ms"),
    "repeated": Limit(406, "stale samples"),
    # E
    "current_stack": Limit(349, "79 to 93 mA while both run", "79", "93", "mA"),
    "supply_half": Limit(349, "must be half of `TP5` within 2 %", "", "2", "%"),
    "spi_low_voltage": _exact(350, "8.0", "once at 8.0 V", "V"),
    "spi_high_voltage": _exact(350, "9.0", "once at 9.0 V", "V"),
    "skew": Limit(351, "Both DRDY edges of a pair lie within 1.5 us, including the error of the time stamp", "", "1.5", "us"),
    "same_start": Limit(351, "Both chips get the same START edge"),
    "pause_cs_high": Limit(352, "At least 3 us from the last clock edge to CS high", "3", "", "us"),
    "pause_same_chip": Limit(352, "2 us CS high before the same chip is read again", "2", "", "us"),
    "pause_two_chips": Limit(352, "1 us between two chips", "1", "", "us"),
    "pause_drdy": Limit(352, "3 us of silence on both sides of DRDY", "3", "", "us"),
    "record_e7": Limit(353, "**Ten minutes** with Wi-Fi off, then with Wi-Fi sending", "Ten", "", "minutes"),
    "wrong_status": Limit(353, "No wrong status word", "", "No", "samples"),
    "missing_samples": Limit(353, "no missing sample", "", "no", "samples"),
    "run_ok_falls": Limit(353, "no fall of `RUN_OK`", "", "no", "falls"),
    "starts_stack": Limit(354, "**20 starts**, all complete", "20", "", "starts"),
    "rails_stack": Limit(354, "`TP5`, `TP6`, `TP8` and `TP9` right on both boards"),
    # F
    "f1_tp9": Limit(362, "Both `TP9` low"),
    "f1_run_ok": Limit(362, "`RUN_OK` falls within 10 us", "", "10", "us"),
    "f1_clock": Limit(362, "the clock at `TP2` stops within 5 us", "", "5", "us"),
    "f1_mark": Limit(362, "The recording ends with a mark. Nothing from the disturbed time is kept"),
    "f2_tp9": Limit(363, "only the base's own `TP9` goes low. `TP9` of the expansion stays high"),
    "f3_end": Limit(364, "`RUN_OK` falls, recording ends"),
    "f3_reverse": Limit(364, "Reverse voltages on the base at most +0.25 V", "", "+0.25", "V"),
    "f4_safe": Limit(365, "Buffers off, both chip selects high, no damage"),
    "f4_start": Limit(365, "After switching on, a clean start"),
    "f5_stop": Limit(366, 'The controller reports "not ready" and stops'),
    "f6_start": Limit(367, "No current limit, clean start"),
    "rest": Limit(371, "at least 250 ms of rest", "250", "", "ms"),
    "retries": Limit(371, "at most three automatic retries", "", "three", "new starts"),
    "never_same": Limit(371, "never the same recording"),
    # G
    "gain": _exact(377, "12", "Gain 12"),
    "record_g": Limit(377, "60 s per recording", "60", "", "s"),
    "noise": Limit(379, "About 0.5 uV rms is expected", "0.5", "0.5", "uV rms"),
    "note_g1": Limit(379, "Note noise, offset and the share that all channels have in common"),
    "note_g2": Limit(380, "in place of 10 kohm, one channel at a time"),
    "note_g3": Limit(381, "Compare with step 1"),
    "note_g4": Limit(382, "Compare noise and offset of equal channels"),
    "bias_config3": _exact(388, "0xEC", "CONFIG3 = 0xEC, no sense inputs"),
    "bias_middle": Limit(388, "`R20` pad 1 at half of `TP5`, within 0.1 V", "", "0.1", "V"),
    "sense_0": _exact(388, "no", "no sense inputs", "sense inputs"),
    "sense_1": _exact(389, "0x01", "(0x01, 0x03, 0x07, 0x3F in both sense registers)"),
    "sense_2": _exact(389, "0x03", "(0x01, 0x03, 0x07, 0x3F in both sense registers)"),
    "sense_3": _exact(389, "0x07", "(0x01, 0x03, 0x07, 0x3F in both sense registers)"),
    "sense_6": _exact(389, "0x3F", "(0x01, 0x03, 0x07, 0x3F in both sense registers)"),
    "bias_step": _exact(389, "-0.185", "Step about -0.185 V with 6 pairs, within 15 %", "V"),
    "bias_step_error": Limit(389, "Step about -0.185 V with 6 pairs, within 15 %", "", "15", "%"),
    "overshoot": Limit(389, "Overshoot at most 10 %", "", "10", "%"),
    "settle": Limit(389, "Quiet within 5 ms", "", "5", "ms"),
    "overshoot_stress": Limit(390, "Overshoot at most 25 %", "", "25", "%"),
    "stress_off": Limit(390, "**Afterwards** take the 1 nF off and put the 10 kohm back"),
    "recovery": Limit(391, "Back at half within 3 ms", "", "3", "ms"),
    "reduction_base": Limit(392, "16 to 21 dB less on one board", "16", "21", "dB"),
    "reduction_stack": Limit(392, "12 to 18 dB in the stack", "12", "18", "dB"),
    "noise_with_bias": Limit(393, "Not more than 10 % noisier than step 1", "", "10", "%"),
}

# Words before a sentence that is only a part of a table or a list in the plan
SAFETY_INTRO = {
    29: "EEG supply for one board | for the stack: ",
    30: "HOST lead at the carrier input only. Never apply 8.5 V directly to the module. ",
    61: "Stop at once, EEG supply first, then host supply, if ",
    65: "Stop at once if ",
    121: "The two 100 kohm resistors of the divider: ",
}

# Safety sentences of the plan that are shown before a step: line -> words
SAFETY = {
    3: "Electrodes stay off people and animals: the boards have no isolation.",
    29: "8.0 to 9.0 V, normally 8.5 V, limit **100 mA** | the same, limit **200 mA**",
    30: "8.5 V, limit 500 mA. The regulator on the carrier makes 5 V",
    32: "Do not go below 8.0 V.",
    33: "Do not raise a limit to make something work.",
    34: "Host supply on first, EEG supply second. Off in the opposite order.",
    35: "Use the supply manual to set and confirm the current limit and voltage for that output. "
        "Never improvise a short. If the limit cannot be confirmed, stop.",
    39: "A single board stands on its four 12 mm spacers on an insulating mat.",
    41: "Never clamp a stack. Never reach between its boards with a probe. "
        "On the expansion of a stack use only the points at the edges.",
    45: "Both supplies must float.",
    46: "Put **all** their grounds, also that of the pulse source, on **one** pin of one board: "
        "`TP1`, or `TP16` if `TP1` is out of reach.",
    47: "Never put a ground clip on a supply or signal pin. Never lift the protective earth of an instrument.",
    48: "To measure a voltage between two points, use two probes with both clips on ground, and subtract.",
    49: "No USB cable may be connected while the controller is docked.",
    53: "Never touch `VBAT` (`SW1` pin 2, `J18` holes 1 and 2) on a live board that has its `U1`.",
    55: "No ordinary 10:1 probe on `TP17`, `TP18`, `TP11`, `R123`, `R153` or `R144` while data is judged.",
    57: "Any signal you feed into a board is limited to 1 mA, and only while the 3.3 V of that board is on.",
    61: "the supply stays at its limit for more than one second, or a part gets warm",
    65: "BIAS rings or sits at 0 V or 5 V",
    70: "EEG supply off, host supply off. Wait until `TP5` and `TP6` read below 0.1 V. "
        "Only then touch cables, links, sockets or the stack.",
    121: "Never use them together with BIAS.",
    356: "Do not repeat interruptions on a stack with `U1` fitted. Do not loosen `J18` under power.",
    384: "Take the divider and the 1 uF off, put 100 pF from S to `TP1`, plug in the BIAS lead.",
    395: "If it rings without end or sits at a rail, switch BIAS off and stop.",
}
