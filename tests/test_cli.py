import json
from pathlib import Path

from typer.testing import CliRunner

from testwitness.cli import app

runner = CliRunner()


def test_no_checks_returns_nonzero_and_writes_report(tmp_path: Path, monkeypatch):
    config = tmp_path / "config.json"
    config.write_text(json.dumps({"checks": []}))
    monkeypatch.chdir(tmp_path)
    result = runner.invoke(
        app, ["verify", "--config", str(config), "--output", str(tmp_path / "out")]
    )
    assert result.exit_code == 1
    assert "No checks configured" in (tmp_path / "out" / "report.json").read_text()


def test_invalid_config_returns_config_error(tmp_path: Path):
    config = tmp_path / "config.json"
    config.write_text(json.dumps({"checks": [{"name": "broken", "command": "pytest"}]}))
    result = runner.invoke(
        app, ["verify", "--config", str(config), "--output", str(tmp_path / "out")]
    )
    assert result.exit_code == 2
    assert "command must be" in result.output


def test_passing_check_returns_zero(tmp_path: Path, monkeypatch):
    import sys

    config = tmp_path / "config.json"
    config.write_text(
        json.dumps({"checks": [{"name": "pass", "command": [sys.executable, "-c", "pass"]}]})
    )
    monkeypatch.chdir(tmp_path)
    result = runner.invoke(
        app, ["verify", "--config", str(config), "--output", str(tmp_path / "out")]
    )
    assert result.exit_code == 0


def test_failed_check_returns_one(tmp_path: Path, monkeypatch):
    import sys

    config = tmp_path / "config.json"
    config.write_text(
        json.dumps(
            {"checks": [{"name": "fail", "command": [sys.executable, "-c", "raise SystemExit(4)"]}]}
        )
    )
    monkeypatch.chdir(tmp_path)
    result = runner.invoke(
        app, ["verify", "--config", str(config), "--output", str(tmp_path / "out")]
    )
    assert result.exit_code == 1
