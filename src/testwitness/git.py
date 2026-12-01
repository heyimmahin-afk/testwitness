"""Small, shell-safe Git helpers."""
from __future__ import annotations
import subprocess
from pathlib import Path

class GitError(RuntimeError):
    pass

def git_output(args: list[str], cwd: Path) -> str:
    proc = subprocess.run(["git", *args], cwd=cwd, text=True, capture_output=True, check=False)
    if proc.returncode:
        raise GitError(proc.stderr.strip() or f"git {' '.join(args)} failed")
    return proc.stdout.strip()

def changed_files(cwd: Path, base: str, head: str = "HEAD") -> list[tuple[str, str]]:
    raw = git_output(["diff", "--name-status", "-z", f"{base}...{head}"], cwd)
    # --name-status -z emits status and path as NUL-delimited fields.
    parts = raw.split("\0") if raw else []
    result: list[tuple[str, str]] = []
    i = 0
    while i < len(parts):
        status = parts[i]
        i += 1
        if not status:
            continue
        if status.startswith(("R", "C")):
            old = parts[i] if i < len(parts) else ""
            new = parts[i + 1] if i + 1 < len(parts) else old
            i += 2
            result.append((new, "renamed"))
        else:
            path = parts[i] if i < len(parts) else ""
            i += 1
            result.append((path, {"A": "added", "D": "deleted", "M": "modified"}.get(status[:1], status)))
    return result
