"""Command-line interface."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated, Any

import typer

from . import __version__
from .git import GitError, changed_files
from .models import ChangedFile, VerificationReport
from .report import write_html, write_json
from .runner import run_check

app = typer.Typer(no_args_is_help=True, help="Evidence-first verification for software changes.")


class ConfigError(ValueError):
    """Raised when configuration does not match the supported schema."""


def load_config(path: Path) -> dict[str, Any]:
    try:
        settings = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ConfigError(f"Could not read config: {exc}") from exc
    if not isinstance(settings, dict):
        raise ConfigError("Configuration root must be a JSON object")
    base = settings.get("base")
    if base is not None and (not isinstance(base, str) or not base.strip()):
        raise ConfigError("'base' must be a non-empty string when provided")
    checks = settings.get("checks", [])
    if not isinstance(checks, list):
        raise ConfigError("'checks' must be an array")
    for index, item in enumerate(checks):
        prefix = f"checks[{index}]"
        if not isinstance(item, dict):
            raise ConfigError(f"{prefix} must be an object")
        name = item.get("name", f"check-{index + 1}")
        if not isinstance(name, str) or not name.strip():
            raise ConfigError(f"{prefix}.name must be a non-empty string")
        command = item.get("command")
        if not isinstance(command, list) or not command or not all(
            isinstance(arg, str) and arg for arg in command
        ):
            raise ConfigError(f"{prefix}.command must be a non-empty array of non-empty strings")
        timeout = item.get("timeout", 600)
        if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or timeout <= 0:
            raise ConfigError(f"{prefix}.timeout must be a positive number")
    unknown = set(settings) - {"base", "checks"}
    if unknown:
        raise ConfigError(f"Unknown configuration key(s): {', '.join(sorted(unknown))}")
    return settings


@app.command()
def version() -> None:
    """Print the installed version."""
    typer.echo(f"testwitness {__version__}")


@app.command()
def verify(
    config: Annotated[
        Path, typer.Option("--config", "-c", help="Configuration file.")
    ] = Path("testwitness.json"),
    base: Annotated[
        str, typer.Option("--base", help="Base Git ref to compare against; overrides config.")
    ] = "",
    output: Annotated[
        Path, typer.Option("--output", "-o", help="Report directory.")
    ] = Path(".testwitness"),
) -> None:
    """Run configured checks and write machine- and human-readable evidence."""
    root = Path.cwd()
    try:
        settings = load_config(config)
    except ConfigError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(2) from exc

    report = VerificationReport(repository=str(root), base_ref=base or settings.get("base"), head_ref="HEAD")
    if report.base_ref:
        try:
            report.changed_files = [
                ChangedFile(path=path, status=status)
                for path, status in changed_files(root, report.base_ref)
            ]
        except GitError as exc:
            report.warnings.append(f"Changed-file analysis unavailable: {exc}")
    else:
        report.warnings.append("No base ref configured; changed-file analysis was not performed.")

    for item in settings.get("checks", []):
        report.checks.append(
            run_check(item.get("name", "unnamed"), item["command"], root, item.get("timeout", 600))
        )
    if not report.checks:
        report.warnings.append("No checks configured. No verification commands were executed.")

    try:
        output.mkdir(parents=True, exist_ok=True)
        write_json(report, output / "report.json")
        write_html(report, output / "report.html")
    except OSError as exc:
        typer.echo(f"Could not write report: {exc}", err=True)
        raise typer.Exit(2) from exc

    unsuccessful = sum(check.status != "passed" for check in report.checks)
    typer.echo(f"Report written to {output / 'report.html'}")
    typer.echo(f"Checks: {len(report.checks)} | not passed: {unsuccessful}")
    if not report.checks or unsuccessful:
        raise typer.Exit(1)


if __name__ == "__main__":
    app()
