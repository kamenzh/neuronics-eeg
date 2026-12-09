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


def test_wake_timeout_covers_start_up_rule_c_prime():
    # Rule (c'): a VCAP1 wait before the first reset, a second one from that reset,
    # then the 1 s reference settle and the MVDD check (firmware/A0_7_FIRMWARE.md).
    client = RecorderClient(_UnusedTransport())
    assert client.timeout_for("WAKE") >= 2 * 3.0 + 1.0 + 3.0
    client.hello = {"protocol": 3, "vcap1_wait_ms": 4000, "ref_settle_ms": 1500}
    assert client.timeout_for("WAKE") >= 2 * 4.0 + 1.5 + 3.0


def test_record_refuses_unsupported_rates_before_sending_anything():
    client = RecorderClient(_UnusedTransport())
    with pytest.raises(ValueError):
        client.run_recording("TEST", 1.0, rate=333)


def test_cli_loopback_simulates_a_v3_stack(tmp_path):
    from neuronic_recorder.cli import main

    out = tmp_path / "sessions"
    assert main(["simulate", "--loopback", "--duration", "0.3", "--out", str(out), "--slots", "0x03",
                 "--epoch-break-every", "30", "--gpio2-low-every", "7"]) == 0
    (session,) = out.iterdir()
    import json

    report = json.loads((session / "report.json").read_text(encoding="utf-8"))
    assert report["stack"]["slots"] == [1, 2]
    assert report["loss"]["flag_counts"]["gpio2_low"] > 0
