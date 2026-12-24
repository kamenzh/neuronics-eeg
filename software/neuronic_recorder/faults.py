"""Every fault code of PROTOCOL.md section 5 in plain words, with what to look at on the bench."""

from __future__ import annotations

_POWER = "Measure TP5 (4.890 to 5.110 V) and TP6 (3.224 to 3.376 V) on that board."
_CLOCK = "Look at R153 pad 1 and R144 pad 1. A probe on the clock lines can cause this itself."
_CABLE = "Check the ribbon: red stripe at pin 1 on both ends, not longer than 175 mm, both plugs fully in."
_PROGRAM = "This is an error in the firmware, not on the board. Keep the recording folder and report it."

# code: (name, what it means, what to look at)
FAULTS = {
    1: ("RUN_OK_FELL", "A supply or the clock on the board failed, or a wire came off.",
        "TP8 (print PG) and TP9 (print MOD) must be high. Then the RUN_OK wire from TP10 to JH2, then TP5 and TP6."),
    2: ("RUN_OK_LOW", "RUN_OK is low, but nobody saw it fall. The start of the fault is not known.",
        "The whole recording is invalid. Look at the RUN_OK wire for a loose contact, then TP8 and TP9."),
    3: ("RUN_OK_TIMEOUT", "The board did not report ready within 1 s.",
        "Is the EEG supply on? Is the RUN_OK wire in (TP10 to JH2)? One board alone also needs the wire from "
        "J18 hole 5 to hole 8. A stack must not have that wire."),
    4: ("RUN_OK_STUCK", "RUN_OK is high although the buffers are off.",
        "Look for a short at TP10 or JH2, or a RUN_OK wire on the wrong pin. Switch off before you touch it."),
    5: ("BOARD_POWER", "The supplies of one board left their range during a sample.", _POWER),
    6: ("BOARD_POWER_START", "The supplies of one board are out of range while starting.", _POWER),
    10: ("NO_ANSWER", "The ADC of the base does not answer.",
         _CABLE + " Then CS1, SCLK, MOSI and MISO in the continuity list, then the 5 V and 3.3 V rails."),
    11: ("WRONG_ID", "The chip that answers is not an ADS1299-6.",
         "With the base alone, start with --boards 1. Read the print on U1. " + _CABLE),
    12: ("ID_UNSTABLE", "Two reads of the chip number differ.", "With the base alone, start with --boards 1. " + _CABLE
         + " Then the ground wires of the carrier."),
    13: ("WRONG_SLOT", "The slot code does not fit the chip select line.",
         "Is the base on top and the expansion below it, on J18 and J19? Are CS1 and CS2 exchanged on the carrier?"),
    14: ("BOARD_COUNT", "Another number of boards than asked for, or than before the fault.",
         "The base alone was found: is the expansion fully on J18 and J19, and is its supply good? Both were found: you "
         "asked for the base alone. Ask for the stack, or take the expansion off. Join and separate the boards only "
         "with both supplies off."),
    15: ("GPIO_NOT_INPUT", "A GPIO of the chip is an output. It must be an input.",
         "Switch both supplies off and on again. If it comes back: " + _PROGRAM),
    20: ("READBACK", "A register reads back another value than was written.",
         "Stop and run bench step C4. " + _CLOCK),
    21: ("WRITE_REFUSED", "The firmware refused to write a forbidden register value.", _PROGRAM),
    22: ("SUPPLY_RANGE", "The board measured its own supplies and they are outside the limits.",
         "Measure TP5 and TP6 with a meter, then VREFP at C42 pad 1 of the base (4.455 to 4.545 V)."),
    30: ("SPI_ERROR", "The SPI driver of the controller reported an error.", _PROGRAM),
    31: ("READ_LATE", "Reading took too long, the next conversion was already there.", _PROGRAM),
    40: ("EDGE_MISSING", "The ADC gave no data-ready edge in time.",
         "Is a clock at TP2? Then the DRDY wire: TP3, U5, ribbon wire 7 (base) or 14 (expansion)."),
    41: ("EDGE_SECOND_MISSING", "Only one of the two ADCs gave a data-ready edge.",
         "Look at the board named in the detail: its clock at TP2 and its DRDY at TP3."),
    42: ("EDGE_EXTRA", "One data-ready edge too many.",
         "Usually noise on a DRDY line or a false clock. " + _CLOCK),
    43: ("SKEW", "The two ADCs were not ready at the same time.",
         "One of them lost or got a clock. " + _CLOCK),
    44: ("PERIOD", "The time between two samples was wrong, for example one clock too many or too few.", _CLOCK),
    45: ("EDGE_LOST", "The controller lost data-ready edges before it could read.", _PROGRAM),
    46: ("EDGE_AFTER_STOP", "The ADC goes on converting although START is low.",
         "Check the START line: ribbon wire 9, U5, R33."),
    50: ("STATUS_PREFIX", "A data word does not begin as an ADS1299 must begin.", _CABLE + " Then run bench step C4."),
    51: ("STATUS_SLOT", "The slot code changed while recording.", _CABLE + " Then run bench step C4."),
    60: ("INDEX_LIMIT", "The sample counter reached its end, after 198 days.", "Start a new recording."),
    61: ("INTERNAL", "The firmware found itself in an impossible state.", _PROGRAM),
}

BOARD = {0: "not known which board", 1: "base", 2: "expansion", 3: "both boards"}
_DETAIL_SLOT = {5, 6, 12, 22, 40, 41, 42, 46}
_DETAIL_SLOT_BYTE = {11: "chip number", 13: "GPIO register", 15: "GPIO register", 50: "status byte", 51: "status byte"}


def detail_text(code: int, detail: int) -> str:
    """The detail number of a fault in words, as PROTOCOL.md section 5 defines it."""
    if code in _DETAIL_SLOT:
        return BOARD.get(detail, f"board number {detail}")
    if code in _DETAIL_SLOT_BYTE:
        return f"{BOARD.get(detail >> 8, 'unknown board')}, {_DETAIL_SLOT_BYTE[code]} 0x{detail & 255:02X}"
    if code in (20, 21):
        kind = "read" if code == 20 else "refused"
        return f"{BOARD.get(detail >> 16, 'unknown board')}, register 0x{detail >> 8 & 255:02X}, {kind} 0x{detail & 255:02X}"
    if code == 10:
        return f"byte read: 0x{detail & 255:02X}"
    if code == 14:
        return f"found: {'no board' if detail == 0 else BOARD.get(detail, f'number {detail}')}"
    if code == 43:
        return f"{detail / 80:.2f} us apart"
    if code == 44:
        return f"{BOARD.get(detail >> 24, 'unknown board')}, {(detail & 0xFFFFFF) / 80:.2f} us instead of 4000"
    if code == 45:
        return f"{detail} edges"
    return f"detail {detail}" if detail else ""


def explain(code: int, detail: int | None = None) -> str:
    if code not in FAULTS:
        return f"Fault {code} is not in the list of this program. Is the firmware newer?"
    name, meaning, look = FAULTS[code]
    extra = detail_text(code, detail) if detail is not None else ""
    return f"Fault {code} {name}: {meaning}" + (f" ({extra})" if extra else "") + f"\n  What to look at: {look}"
