"""The command line, the README and what must not be in the repository."""

import json
from pathlib import Path
import re
import subprocess
import sys

import pytest

from neuronic_recorder import app
from neuronic_recorder.limits import LIMITS
from neuronic_recorder.session import REPO_ROOT
from neuronic_recorder.sim4 import Simulator

SOFTWARE = Path(__file__).resolve().parents[1]


def test_help_names_every_command_and_the_rule(capsys):
    with pytest.raises(SystemExit):
        app.main(["--help"])
    text = capsys.readouterr().out
    for command in ("record", "live", "replay", "bench", "doctor", "wifi", "send", "simulator"):
        assert re.search(rf"^    {command}\s+\S", text, re.M), command  # Python 3.11 starts a new line
    assert "No electrodes on people or animals" in text and "first steps, without any board" in text


@pytest.mark.parametrize("words, message", [
    (["bench", "C9", "--board", "x"], "no step C9"), (["bench", "C3"], "Give the board a name"),
    (["bench", "G1", "--board", "x"], "--setup"), (["bench", "C3", "--board", "x", "--setup", "stack"], "for the base"),
    (["bench", "C3", "E3", "--board", "x"], "one after another"), (["send", "HELLO", "--tcp", "a:b"], "not an address"),
    (["bench", "C3", "--board", "x", "--out", str(REPO_ROOT / "docs")], "stay out of Git"),
    (["simulator", "--fault", "nonsense"], "unknown fault"), (["replay", "nowhere"], "no raw.bin")])
def test_mistakes_get_a_plain_sentence(capsys, words, message):
    assert app.main(words) == 2 and message in capsys.readouterr().err


def test_list_of_steps(capsys):
    assert app.main(["bench"]) == 0
    text = capsys.readouterr().out
    assert all(f"  {name}" in text for name in ("C3", "C5.1", "E8", "F6", "G10")) and str(len(LIMITS)) in text


@pytest.mark.parametrize("board, folder", [
    ("base 1", "board_base 1"), ('a/b\\c:d*e?"<>|', "board_a_b_c_d_e"), ("CON", "board_CON"), ("...", "board__"),
    ("..\\..\\x", "board__.._x"), ("Платка 1.", "board_Платка 1")])
def test_board_names_become_safe_folders(board, folder):
    assert app._folder_name(board).startswith(folder) and not re.search(r'[<>:"/\\|?*]|[. ]$', app._folder_name(board))


def test_bench_from_the_command_line_can_never_pass(tmp_path, monkeypatch, capsys):
    from test_bench4 import Person

    with Simulator(boards=1, speed=300) as sim:  # exactly what `simulator` starts, only faster
        person = Person(sim, [("Current of", "45")])
        monkeypatch.setattr("builtins.input", person.ask)
        assert app.main(["bench", "C3", "--board", "my base", "--tcp", f"127.0.0.1:{sim.port}", "--out", str(tmp_path)]) == 1
    assert "C3: SIMULATED" in capsys.readouterr().out
    report = (tmp_path / "board_my base" / "report.md").read_text(encoding="utf-8")
    assert "| C3 | SIMULATED |" in report and "| PASS |" not in report
    assert "pretend_real" not in Path(app.__file__).read_text(encoding="utf-8")


def test_the_first_session_of_the_readme_works_as_it_stands(tmp_path, monkeypatch, capsys):
    """Every command line in its order. Only the port, the speed and the folder are different."""
    from test_bench4 import Person

    section = (SOFTWARE / "README.md").read_text(encoding="utf-8").split("## First session, without any board")[1].split("\n## ")[0]
    lines = [[a or b for a, b in re.findall(r'"([^"]*)"|(\S+)', line)]
             for line in re.findall(r"(?m)^ *python -m neuronic_recorder (.+)$", section)]
    assert [words[0] for words in lines] == ["simulator", "live", "record", "simulator", "bench"]
    sim = None
    try:
        for words in lines:
            if words[0] == "simulator":
                if sim:
                    sim.__exit__()
                options = app.build_parser().parse_args(words)
                sim = Simulator(boards=options.boards, speed=300).__enter__()
                monkeypatch.setattr("builtins.input", Person(sim, [("Current of", "45")]).ask)
            elif words[0] != "live":  # it needs a screen, see test_live.py
                words = [f"127.0.0.1:{sim.port}" if word == "127.0.0.1" else word for word in words]
                code = app.main([*words, "--out", str(tmp_path / words[0])])
                text = capsys.readouterr().out
                assert "SYNTHETIC" in text and code == 0 if words[0] == "record" else "C3: SIMULATED" in text, text
    finally:
        sim.__exit__()


def test_simulator_and_record_as_two_real_programs(tmp_path):
    device = subprocess.Popen([sys.executable, "-m", "neuronic_recorder", "simulator", "--listen", "0", "--speed", "30"],
                              cwd=SOFTWARE, stdout=subprocess.PIPE, text=True)
    try:
        port = next(re.search(r"127\.0\.0\.1:(\d+)", line)[1] for line in device.stdout if "Pretended" in line)
        result = subprocess.run([sys.executable, "-m", "neuronic_recorder", "record", "--tcp", f"127.0.0.1:{port}",
                                 "--duration", "3", "--out", str(tmp_path)], cwd=SOFTWARE, capture_output=True, text=True, timeout=60)
    finally:
        device.kill()
        device.wait()
        device.stdout.close()
    assert result.returncode == 0, result.stdout + result.stderr
    folder, = tmp_path.iterdir()
    assert json.loads((folder / "summary.json").read_text())["recordings"][0]["samples_missing"] == 0
    assert app.main(["replay", str(folder)]) == 0


def own_files():
    names = [*(SOFTWARE / "neuronic_recorder").glob("*.py"), *(SOFTWARE / "neuronic_recorder").glob("*.html"), *(SOFTWARE / "tests").rglob("*.py"),
             *(SOFTWARE / "tests" / "contract").glob("*"), *SOFTWARE.glob("*.md"), *SOFTWARE.glob("*.py")]
    return {path: path.read_text(encoding="utf-8") for path in names}


def test_nothing_private_in_the_repository():
    # The patterns are split so that this file does not find itself.
    patterns = [r"[A-Za-z]:[\\/]+" + "Users", r"/home" + r"/\w", r"[\w.]+@" + r"[\w-]+\.\w+", "One" + "Drive", r"\d+[.,]\d\d ?(EUR|USD|BGN|€)"]
    for path, text in own_files().items():
        for pattern in patterns:
            assert not re.search(pattern, text), f"{path.name}: {re.search(pattern, text)[0]}"


def test_readme_shows_only_commands_that_exist():
    text = (SOFTWARE / "README.md").read_text(encoding="utf-8")
    lines = re.findall(r"(?m)^ *python -m neuronic_recorder (.+)$", text)  # the lines of the code blocks
    assert len(lines) > 10
    parser = app.build_parser()
    for line in lines:
        words = [a or b for a, b in re.findall(r'"([^"]*)"|(\S+)', line.split("#")[0])]
        parser.parse_args(words)  # exits if a command or option is wrong
    assert "has never been built" in text and "No electrodes on people or animals" in text


@pytest.mark.parametrize("first", ["FAIL", "NOT DONE", "INVALID", "SIMULATED"])
def test_failed_step_does_not_prompt_for_the_next_step(tmp_path, monkeypatch, first):
    from neuronic_recorder.bench import Bench

    calls = []
    def pretend(bench, step, again):
        calls.append(step.id)
        return first

    monkeypatch.setattr(Bench, "run", pretend)
    assert app.main(["bench", "C3", "C4", "--board", "B", "--out", str(tmp_path)]) == 1
    assert calls == ["C3"]


@pytest.mark.parametrize("previous", [True, False])
def test_capture_shutdown_failure_is_visible_even_on_another_error(tmp_path, monkeypatch, capsys, previous):
    from types import SimpleNamespace
    closed = []

    class SilentDevice:
        def __init__(self, *args, **kwargs):
            self.capture = SimpleNamespace(folder=tmp_path)

        def sleep(self):
            raise app.NoAnswer("no reply")

        def close(self):
            closed.append(True)

    def perform(*args):
        if previous:
            raise app.SaveError("disk is full")

    monkeypatch.setattr(app, "Device", SilentDevice)
    monkeypatch.setattr(app, "_recording", perform)
    monkeypatch.setattr(app, "_open", lambda args: (None, None))
    assert app.main(["record", "--tcp", "localhost", "--out", str(tmp_path)]) == (3 if previous else 2)
    err = capsys.readouterr().err
    assert "SLEEP was not confirmed" in err and "EEG supply off now" in err
    assert ("disk is full" in err) == previous
    assert closed == [True]
