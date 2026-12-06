import pytest

from neuronic_recorder.client import RecorderClient, classify_text_reply
from neuronic_recorder.session import DEFAULT_SESSIONS_DIR, REPO_ROOT


class _UnusedTransport:
    def send(self, data):
        raise AssertionError("transport not used")

    def receive(self, timeout):
        raise TimeoutError

    def close(self):
        pass


def test_wake_timeout_covers_the_vcap1_wait():
    client = RecorderClient(_UnusedTransport())
    assert client.timeout_for("WAKE") >= 3.0 + 3.0  # firmware default wait is 3000 ms
    client.hello = {"vcap1_wait_ms": 5000}
    assert client.timeout_for("WAKE") >= 5.0 + 3.0
    client.hello = {"vcap1_wait_ms": 100}  # never shorter than the firmware default
    assert client.timeout_for("WAKE") >= 6.0
    assert client.timeout_for("STOP") > 10.0
    assert client.timeout_for("MODE TEST") == 3.0


@pytest.mark.parametrize(
    ("command", "text", "kind"),
    [
        ("WAKE", "OK WAKE", "ok"),
        ("MODE", "OK MODE", "ok"),
        ("MODE", "OK MODE TEST", "ok"),
        ("WAKE", "ERR WAKE ID", "error"),
        ("START", "ERR", "error"),
        ("WAKE", "OK HELLO", "log"),
        ("WAKE", "ERR WIFI CONNECT", "log"),
        ("WAKE", "I (1234) neuronic: NEURONIC A0.5 BENCH ONLY - NO BODY CONNECTION\n", "log"),
        ("STOP", "OK STOPPED", "log"),
    ],
)
def test_text_reply_classification(command, text, kind):
    assert classify_text_reply(command, text) == kind


def test_default_output_is_the_ignored_repository_data_folder():
    assert DEFAULT_SESSIONS_DIR == REPO_ROOT / "data" / "sessions"
    assert (REPO_ROOT / "AGENTS.md").exists()
    assert "data/*" in (REPO_ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()


def test_cli_refuses_output_folders_that_git_would_track(tmp_path):
    from neuronic_recorder.cli import _checked_out_dir

    with pytest.raises(ValueError):
        _checked_out_dir(REPO_ROOT / "software" / "data" / "sessions")
    assert _checked_out_dir(tmp_path) == tmp_path.resolve()
    assert _checked_out_dir(DEFAULT_SESSIONS_DIR) == DEFAULT_SESSIONS_DIR.resolve()
