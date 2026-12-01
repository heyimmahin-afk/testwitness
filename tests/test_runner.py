import sys
from pathlib import Path

from testwitness.runner import run_check


def test_successful_command(tmp_path: Path):
    result = run_check("ok", [sys.executable, "-c", "print('verified')"], tmp_path)
    assert result.status == "passed"
    assert "verified" in result.output


def test_failed_command(tmp_path: Path):
    result = run_check("bad", [sys.executable, "-c", "raise SystemExit(7)"], tmp_path)
    assert result.status == "failed"
    assert result.exit_code == 7


def test_missing_executable(tmp_path: Path):
    result = run_check("missing", ["this-command-should-not-exist-xyz"], tmp_path)
    assert result.status == "not_run"


def test_timeout_is_failure(tmp_path: Path):
    result = run_check("slow", [sys.executable, "-c", "import time; time.sleep(2)"], tmp_path, 0.05)
    assert result.status == "failed"
    assert "Timed out" in result.reason


def test_invalid_timeout_is_not_run(tmp_path: Path):
    result = run_check("bad-timeout", [sys.executable, "-c", "pass"], tmp_path, 0)
    assert result.status == "not_run"


def test_empty_command_is_skipped(tmp_path: Path):
    assert run_check("empty", [], tmp_path).status == "skipped"
