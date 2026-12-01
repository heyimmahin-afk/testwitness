"""Command-line interface."""
from __future__ import annotations
import json
from pathlib import Path
import typer
from . import __version__
from .git import GitError, changed_files
from .models import ChangedFile, VerificationReport
from .report import write_html, write_json
from .runner import run_check

app = typer.Typer(no_args_is_help=True, help="Evidence-first verification for software changes.")

@app.command()
def version() -> None:
    """Print the installed version."""
    typer.echo(f"testwitness {__version__}")

@app.command()
def verify(
    config: Path = typer.Option(Path("testwitness.json"), "--config", "-c", help="Configuration file."),
    base: str = typer.Option("", "--base", help="Base Git ref to compare against; overrides config."),
    output: Path = typer.Option(Path(".testwitness"), "--output", "-o", help="Report directory."),
) -> None:
    """Run configured checks and write machine- and human-readable evidence."""
    root = Path.cwd()
    if not config.exists():
        typer.echo(f"Configuration not found: {config}", err=True)
        raise typer.Exit(2)
    try:
        settings = json.loads(config.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        typer.echo(f"Could not read config: {exc}", err=True)
        raise typer.Exit(2)
    report = VerificationReport(repository=str(root), base_ref=base or settings.get("base"), head_ref="HEAD")
    if report.base_ref:
        try:
            report.changed_files = [ChangedFile(path=p, status=s) for p,s in changed_files(root, report.base_ref)]
        except GitError as exc:
            report.warnings.append(f"Changed-file analysis unavailable: {exc}")
    else:
        report.warnings.append("No base ref configured; changed-file analysis was not performed.")
    checks = settings.get("checks", [])
    for item in checks:
        name = str(item.get("name", "unnamed"))
        command = item.get("command", [])
        if not isinstance(command, list) or not all(isinstance(x, str) for x in command):
            report.checks.append(run_check(name, [], root))
            report.checks[-1].status = "not_run"
            report.checks[-1].reason = "Command must be an array of strings"
            continue
        report.checks.append(run_check(name, command, root, int(item.get("timeout", 600))))
    if not checks:
        report.warnings.append("No checks configured. No verification commands were executed.")
    output.mkdir(parents=True, exist_ok=True)
    write_json(report, output / "report.json")
    write_html(report, output / "report.html")
    failed = sum(c.status in ("failed", "not_run") for c in report.checks)
    typer.echo(f"Report written to {output / 'report.html'}")
    typer.echo(f"Checks: {len(report.checks)} | failures/not-run: {failed}")
    if failed:
        raise typer.Exit(1)

if __name__ == "__main__":
    app()
