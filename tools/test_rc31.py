"""Faults that the public checks must catch, independent of the private guide generator."""

import csv
import io

import pytest

import check_rc31 as check
from interface_record_a08 import ARCHIVED, GUARD, LIVE, OLD, OLD_SUPPLY, SUPPLY, instruction_matches


@pytest.mark.parametrize("step, prerequisite", [
    ("carrier-37", "test-a-02"), ("base-B1-01", "test-a-03"), ("stack-1-04", "test-a-03"),
    ("base-A2-01", "cable-01"), ("expansion-A2-01", "tool-04"),
    ("base-A2-01", "test-a-03"), ("expansion-A2-01", "test-a-06"),
    ("test-a-03", "test-a-02"), ("test-a-06", "test-a-05"),
    ("test-a-05", "test-a-04b"), ("test-a-04", "tool-07"),
    ("base-A4-05", "base-A4-04b"), ("base-A5-01", "base-A4-12"),
    ("expansion-A4-08", "expansion-A4-07b"),
    ("base-4.1-01", "base-B7-01"), ("base-4.1-01", "base-A6-02"),
    ("expansion-4.1-01", "expansion-3.7-03"), ("expansion-4.1-01", "expansion-A5-02"),
    ("expansion-4.1-01", "practice-12"),
])
def test_dropped_gate(step, prerequisite):
    pages, worksheet = check.guide_inputs()
    anchor = f'<a id="{step}"></a>'
    page, = [name for name, text in pages.items() if anchor in text]
    before, after = pages[page].split(anchor)
    pages[page] = before + anchor + after.replace(f"#{prerequisite})", "#unrelated)", 1)
    with pytest.raises(ValueError, match=f"{step} lacks prerequisites"):
        check.check_guide(pages, worksheet)


@pytest.mark.parametrize("name, field, altered", [
    ("host-5v-off", "Good to", "less than 1 V"), ("C1-host-5v", "Black (-)", "socket L4"),
    ("scope-100us-tp6", "Good from", "0.20 V"),
    ("scope-1us-tp5", "Red (+)", "tip of probe 2"),
    ("eeg-lead-plus", "Good to", "less than 5 ohm"),
    ("supply-minus-earth-eeg", "Good from", "0 ohm"),
    ("base-A4-peak5-80", "Good to", "5.40 V"),
    ("expansion-A4-peak3-85L", "Black (-)", "TP2"),
    ("expansion-A3-rise", "Good from", "58 ms to 188 ms"),
    ("carrier-rh (12 of 12)", "Reading", "carrier-rh (11 of 12)"),
    ("stack-gap-4", "I read", "12 mm"),
    ("base-B4-clock", "Date", "2026-01-02"),
])
def test_worksheet_disagreement(name, field, altered):
    pages, worksheet = check.guide_inputs()
    rows = list(csv.DictReader(io.StringIO(worksheet)))
    row, = [r for r in rows if r["Reading"] == name]
    row[field] = altered
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=rows[0])
    writer.writeheader()
    writer.writerows(rows)
    with pytest.raises(ValueError):
        check.check_guide(pages, out.getvalue())


def test_same_error_in_both_outputs():
    pages, worksheet = check.guide_inputs()
    pages = {name: text.replace("0.27 V", "0.20 V") for name, text in pages.items()}
    with pytest.raises(ValueError, match="incorrect or missing reading"):
        check.check_guide(pages, worksheet.replace("0.27 V", "0.20 V"))


@pytest.mark.parametrize("altered", [OLD, GUARD.replace("L6", "L5"), GUARD.replace("must block", "may allow"),
                                     GUARD.replace("Remove the entire module before USB.", "")])
def test_guard_must_match_reviewed_instruction(tmp_path, altered):
    for relative in (ARCHIVED, LIVE):
        destination = tmp_path / relative
        destination.parent.mkdir(exist_ok=True, parents=True)
        destination.write_bytes((check.ROOT / relative).read_bytes())
    assert instruction_matches(tmp_path)
    live = tmp_path / LIVE
    live.write_text(live.read_text(encoding="utf-8").replace(GUARD, altered), encoding="utf-8")
    assert not instruction_matches(tmp_path)


@pytest.mark.parametrize("altered", [OLD_SUPPLY, SUPPLY.replace("8.5 V with", "5 V with"),
                                     SUPPLY.replace("500 mA", "1 A"), SUPPLY.replace("5 V at socket", "8.5 V at socket"),
                                     SUPPLY.replace("Never apply", "Apply")])
def test_host_input_is_distinct_from_module_rail(tmp_path, altered):
    for relative in (ARCHIVED, LIVE):
        destination = tmp_path / relative
        destination.parent.mkdir(exist_ok=True, parents=True)
        destination.write_bytes((check.ROOT / relative).read_bytes())
    live = tmp_path / LIVE
    live.write_text(live.read_text(encoding="utf-8").replace(SUPPLY, altered), encoding="utf-8")
    assert not instruction_matches(tmp_path)


@pytest.mark.parametrize("step, old, altered", [
    ("carrier-37", "Set the limit to 500 mA", "Set the limit to 200 mA"),
    ("test-a-06", "Check the limit as the manual says.", "Join the two leads of the supply."),
    ("base-A2-01", "Turn the voltage to 0 V.", "Leave it at 8.5 V."),
    ("expansion-A2-01", "Unplug all leads from this output.", "Continue."),
    ("base-B1-01", "Wrong reading: switch off at once (STOP).", "Wrong reading: switch off at once.\n- [ ] STOP."),
    ("base-C1-08", "Wait until L1 is below 0.1 V.", "Wait 1 second."),
    ("base-C1-09", "Check below 0.1 V across the resistor.", "Remove the resistor."),
    ("expansion-D2-01", "Sign and voltage only.", "This proves the current limit."),
    ("stack-1-05", "Push the 330 ohm resistor into L1 and L2.", "Insert the module."),
    ("stack-1-04", "Set the limit to 200 mA", "Set the limit to 500 mA"),
])
def test_bad_supply_procedure(step, old, altered):
    pages, worksheet = check.guide_inputs()
    anchor = f'<a id="{step}"></a>'
    page, = [name for name, text in pages.items() if anchor in text]
    before, after = pages[page].split(anchor)
    assert old in after.split('<a id="', 1)[0]
    pages[page] = before + anchor + after.replace(old, altered, 1)
    with pytest.raises(ValueError, match=step):
        check.check_guide(pages, worksheet)


def test_same_error_in_both_carrier_tables():
    pages, worksheet = check.guide_inputs()
    pages = {name: text.replace("4.75 V", "4.00 V") for name, text in pages.items()}
    with pytest.raises(ValueError, match="host-5v: incorrect"):
        check.check_guide(pages, worksheet.replace("4.75 V", "4.00 V"))


def test_current_guide():
    assert check.check_guide(*check.guide_inputs()) == 449


def test_printed_changes_and_reordering():
    csv_text = ("Step,Reading,Red (+),Black (-),Good from,Good to\n"
                "carrier-37,host-5v,socket L1,socket L2,4.75 V,5.25 V\n"
                "carrier-37,host-5v-off,socket L1,socket L2,no lower limit,less than 0.1 V\n")
    on = "carrier-37 host-5v socket L1 socket L2 4.75 V 5.25 V"
    off = "carrier-37 host-5v-off socket L1 socket L2 no lower limit less than 0.1 V"
    check.check_printed_rows(csv_text, [on, off.replace(" ", "\n")])
    for changed in ([off, on], [on], [on.replace("5.25", "5.5"), off], [on, off.replace("L2", "L6")]):
        with pytest.raises(ValueError, match="printed row"):
            check.check_printed_rows(csv_text, changed)


def test_mechanics_is_pinned_separately_from_release(tmp_path):
    from interface_record_a08 import MECHANICS, MECH_ARCHIVE, mechanics_match, release_path

    assert release_path(MECHANICS) == MECH_ARCHIVE
    active = tmp_path / MECHANICS
    active.parent.mkdir(parents=True)
    original = (check.ROOT / MECHANICS).read_text(encoding="utf-8")
    active.write_bytes(original.replace("\n", "\r\n").encode())
    assert mechanics_match(tmp_path)
    active.write_bytes((check.ROOT / MECH_ARCHIVE).read_bytes())
    assert not mechanics_match(tmp_path)
    active.write_text(original.replace('"tli": 7.0', '"tli": 6.0'), encoding="utf-8")
    assert not mechanics_match(tmp_path)


@pytest.mark.parametrize("warning", [
    "Plan six visits of six hours for Test A", "Never use `971100354`",
    "Use a separate long socket for practice", "R86 pulls CS high",
    "On each visit repeat this supply check with no board on the output",
    "All four studs must enter before the pins touch",
])
def test_preparation_warning_removed(warning):
    pages, worksheet = check.guide_inputs()
    altered = {name: text.replace(warning, "") for name, text in pages.items()}
    with pytest.raises(ValueError, match="lacks"):
        check.check_guide(altered, worksheet)


def test_generated_carrier_wires_in_windows_and_linux_checkouts():
    import carrier_a08 as carrier

    data = (carrier.HERE / "carrier_solder_list.csv").read_bytes()
    assert carrier.solder_list_matches(data)
    plain = data.replace(b"\r\n", b"\n")
    for copy in (plain, plain.replace(b"\n", b"\r\n")):
        assert carrier.solder_list_matches(copy)
        assert not carrier.solder_list_matches(copy.replace(b"bare", b"insulated", 1))
        assert not carrier.solder_list_matches(copy + b"\n")


@pytest.mark.parametrize("old, new", [
    ("usb_guard.stl,,", "usb_guard.stl,handmade,"),
    ("L6 key", "optional key"),
    ("971120324 (6 mm stud", "971120324 (8 mm stud"),
    ("971100324,,", "971100324,971100354,"),
])
def test_unqualified_mounting_alternative(old, new):
    text = (check.HW / "bom/extras-a08.csv").read_text(encoding="utf-8-sig")
    check.check_mounting(text)
    with pytest.raises(ValueError):
        check.check_mounting(text.replace(old, new))
