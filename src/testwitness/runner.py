"""Run explicitly configured checks without invoking a shell."""
from __future__ import annotations
import subprocess
import time
from pathlib import Path
from .models import CheckResult

def run_check(name: str, command: list[str], cwd: Path, timeout: int = 600) -> CheckResult:
    if not command:
        return CheckResult(name=name, status="skipped", reason="No command configured")
    started = time.monotonic()
    try:
        proc = subprocess.run(command, cwd=cwd, text=True, capture_output=True,
                              timeout=timeout, check=False)
        duration = time.monotonic() - started
        output = (proc.stdout + ("\n" + proc.stderr if proc.stderr else "")).strip()
        return CheckResult(name=name, status="passed" if proc.returncode == 0 else "failed",
                           command=command, exit_code=proc.returncode,
                           duration_seconds=round(duration, 3), output=output[-12000:])
    except subprocess.TimeoutExpired as exc:
        duration = time.monotonic() - started
        out = (exc.stdout or "")
        if isinstance(out, bytes): out = out.decode(errors="replace")
        return CheckResult(name=name, status="failed", command=command, exit_code=None,
                           duration_seconds=round(duration, 3), output=out[-12000:],
                           reason=f"Timed out after {timeout} seconds")
    except FileNotFoundError as exc:
        return CheckResult(name=name, status="not_run", command=command,
                           reason=f"Executable not found: {exc.filename}")
