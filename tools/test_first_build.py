"""Dry runs and deliberately inconsistent inputs for the private register and release bundle."""
import csv
import hashlib
import json

import pytest

import build_manifest as bundle
import first_build as book

SOURCE = dict(design="A0.8 RC3.1", commit="a" * 40, firmware_git="a" * 12,
              esp_idf="v5.5.7", pcb_sha256="b" * 64)


@pytest.fixture()
def register(tmp_path, monkeypatch):
    folder = tmp_path / "pair"
    monkeypatch.setattr(book, "identity", lambda: SOURCE)
    book.initialize(folder, "Bench <01>", "Bench 02")
    return folder


def put(folder, key, result, note):
    path = folder / "visits" / f"{key}-{result}.md"
    path.write_text(note, encoding="utf-8")
    book.add(folder, key, result, path.relative_to(folder), "Reviewer A", note)
    return path


def test_empty_dashboard_and_history(register):
    names = book.catalog()
    assert len(names) == 19
    assert all(state == "PENDING" for state in book.coverage([]).values())
    assert "Bench &lt;01&gt;" in book.report(register)
    with pytest.raises(FileExistsError):
        book.initialize(register, "one", "two")
    with pytest.raises(ValueError):
        book.initialize(register.parent / "bad", "one", "One")
    with pytest.raises(ValueError):
        book.private(bundle.ROOT / "lab")
    with pytest.raises(ValueError):
        put(register, "SAFETY", "PASS", "Never authorize human use")
    with pytest.raises(ValueError):
        put(register, "B-CS", "MEASURED", "Review")
    put(register, "B-CS", "FAIL", "Deferred <script>")
    put(register, "B-CS", "PASS", "Updated written decision")
    html = book.report(register)
    assert "B-CS · FAIL" in html and "B-CS · PASS" in html and "Deferred &lt;script&gt;" in html
    assert "<script>" not in html and "2 logged entries" in html
    out = register / "status.html"
    args = ["report", str(register), "--out", str(out)]
    book.main(args)
    with pytest.raises(SystemExit):
        book.main(args)


def test_dependency_order_and_retests():
    rows = []
    for key in book.REQUIRES:
        if key != "SAFETY":
            rows.append(dict(id=key, result="PASS"))
    result = book.coverage(rows)
    assert [k for k, v in result.items() if v != "PASS"] == ["SAFETY"]
    for change in ("FAIL", "PASS", "MEASURED"):
        stale = book.coverage(rows + [dict(id="B-A4", result=change)])
        for k in ("B-A", "B-B", "B-C", "B-G", "X-D", "S-G"):
            assert stale[k].startswith("REVIEW")
    pending = book.coverage([dict(id="X-A4", result="PASS")])
    assert "B-G" in pending["X-A4"] and pending["B-A4"] == "PENDING"


def test_reject_cross_board_reuse_and_tampering(register):
    proof = put(register, "B-A4", "PASS", "test note one")
    with pytest.raises(ValueError, match="independent"):
        put(register, "X-A4", "PASS", "test note one")
    with pytest.raises(ValueError, match="Already"):
        book.add(register, "B-A4", "PASS", proof, "reviewer", "duplicate")
    proof.write_text("changed", encoding="utf-8")
    with pytest.raises(ValueError, match="Evidence changed"):
        book.report(register)
    proof.write_text("test note one", encoding="utf-8")
    p = register / "build.json"
    p.write_text(p.read_text(encoding="utf-8").replace("Bench 02", "Bench 03"), encoding="utf-8")
    with pytest.raises(ValueError, match="Identity"):
        book.report(register)


@pytest.mark.parametrize("name", ["../findings.md", "practice.html", "recording.json", "raw.bin", "fake.md"])
def test_dont_take_raw_or_simulated_input(register, name):
    path = register / "visits" / name
    if not path.exists():
        path.write_text("SYNTHETIC · no hardware evidence.", encoding="utf-8")
    with pytest.raises(ValueError):
        book.add(register, "B-C", "PASS", path, "r", "accidental copy")
    assert not book.read_log(register)[1]


def fixture_bundle(path):
    for name in bundle.BUNDLED:
        target = path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(b"fixture")
    (path / "neuronic_s3.bin").write_bytes(b"aaaaaaaaaaaa v5.5.7" + hashlib.sha256(b"fixture").digest())
    (path / "flash_args").write_text("--flash_mode dio --flash_freq 80m --flash_size 4MB\n"
                                    "0x0 bootloader/bootloader.bin\n0x10000 neuronic_s3.bin\n"
                                    "0x8000 partition_table/partition-table.bin\n", encoding="utf-8")
    (path / "esp-idf/main").mkdir(parents=True)
    (path / "esp-idf/main/build_info.h").write_text(
        '#define NEU_BUILD_GIT "aaaaaaaaaaaa"\n#define NEU_BUILD_DIRTY false\n', encoding="utf-8")
    (path / "sdkconfig").write_text('CONFIG_IDF_TARGET="esp32s3"\n# CONFIG_NEU_DEBUG_BUILD is not set\n'
                                    '# CONFIG_NEU_QEMU is not set\n', encoding="utf-8")


@pytest.mark.parametrize("name", [*bundle.BUNDLED, bundle.RECORD])
def test_artifact_changes_and_wrong_source(tmp_path, name):
    fixture_bundle(tmp_path)
    bundle.generate(tmp_path, SOURCE)
    bundle.verify(tmp_path, SOURCE)
    with pytest.raises(FileExistsError):
        bundle.generate(tmp_path, SOURCE)
    with pytest.raises(ValueError):
        bundle.verify(tmp_path, dict(SOURCE, commit="c" * 40))
    with (tmp_path / name).open("ab") as out:
        out.write(b"altered")
    with pytest.raises(ValueError):
        bundle.verify(tmp_path, SOURCE)


@pytest.mark.parametrize("wrong", ["CONFIG_NEU_QEMU=y", "CONFIG_NEU_DEBUG_BUILD=y", "dirty", "stale"])
def test_reject_mixed_build(tmp_path, wrong):
    fixture_bundle(tmp_path)
    if wrong == "dirty":
        (tmp_path / "esp-idf/main/build_info.h").write_text("#define NEU_BUILD_DIRTY true")
    elif wrong == "stale":
        (tmp_path / "neuronic_s3.bin").write_bytes(b"aaaaaaaaaaaa v5.5.7")
    else:
        with (tmp_path / "sdkconfig").open("a") as out:
            out.write(wrong + "\n")
    with pytest.raises(ValueError):
        bundle.generate(tmp_path, SOURCE)
    assert not (tmp_path / bundle.RECORD).exists()


@pytest.mark.parametrize("role,high", [("slot1-base", "R83"), ("slot2", "R84"), ("standalone", "R83")])
def test_reviewed_startup_paths(role, high):
    hw = bundle.ROOT / "hardware-a0.8"
    design = json.loads((hw / "design-a08.json").read_text(encoding="utf-8"))
    nets = {row["ref"]: row["nets"] for row in design["parts"]}
    with (hw / f"bom/bom-a08-{role}.csv").open(encoding="utf-8-sig", newline="") as stream:
        bom = {r["Reference"]: r for r in csv.DictReader(stream)}
    for ref, pin, pull in (("R83", "45", "R39"), ("R84", "46", "R40")):
        assert bom[ref]["Fit"] == ("FIT" if ref == high else "DNP")
        assert bom[ref]["Value"] == "1k"
        assert nets[ref] == {"1": "DVDD_3V3", "2": nets["U1"][pin]}
        assert nets[pull] == {"1": nets["U1"][pin], "2": "GND"}
        assert (bom[pull]["Value"], bom[pull]["Fit"]) == ("10k", "FIT")
    assert nets["U1"]["39"] == nets["U15"]["1"] == nets["R150"]["2"] == "ADC_CS_N"
    assert nets["R86"] == {"1": "ADC_CS_N", "2": nets["U1"]["48"]} and nets["U1"]["48"] == "DVDD_3V3"
    assert (bom["R86"]["Value"], bom["R86"]["Fit"]) == ("2.7k", "FIT")
    for number, pin in zip([118, 119, 120, 121, 122, 123, 37], ["34", "35", "36", "37", "38", "40", "42"]):
        ref = f"R{number}"
        assert nets[ref] == {"1": nets["U1"][pin], "2": "GND"}
        assert (bom[ref]["Value"], bom[ref]["Fit"]) == ("36k", "FIT")
