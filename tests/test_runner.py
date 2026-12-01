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
