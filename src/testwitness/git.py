"""Small, shell-safe Git helpers that preserve arbitrary path bytes."""
from __future__ import annotations

import subprocess
from pathlib import Path


class GitError(RuntimeError):
    """Raised when Git cannot produce the requested evidence."""


def git_output(args: list[str], cwd: Path) -> bytes:
    try:
        proc = subprocess.run(["git", *args], cwd=cwd, capture_output=True, check=False)
    except OSError as exc:
        raise GitError(f"Could not execute Git: {exc}") from exc
    if proc.returncode:
        detail = proc.stderr.decode("utf-8", errors="replace").strip()
        raise GitError(detail or f"git {' '.join(args)} failed")
    return proc.stdout


def changed_files(cwd: Path, base: str, head: str = "HEAD") -> list[tuple[str, str]]:
    raw = git_output(["diff", "--name-status", "-z", f"{base}...{head}"], cwd)
    # Never strip NUL-delimited data: filenames may begin or end with whitespace.
    parts = raw.split(b"\0")
    result: list[tuple[str, str]] = []
    index = 0
    while index < len(parts) and parts[index]:
        status = parts[index].decode("ascii", errors="replace")
        index += 1
        if status.startswith(("R", "C")):
            if index + 1 >= len(parts):
                raise GitError("Malformed rename/copy record from git diff")
            new_path = parts[index + 1]
            index += 2
            result.append((new_path.decode("utf-8", errors="surrogateescape"), "renamed"))
        else:
            if index >= len(parts):
                raise GitError("Malformed file record from git diff")
            path = parts[index]
            index += 1
            label = {"A": "added", "D": "deleted", "M": "modified", "T": "type_changed"}.get(
                status[:1], status
            )
            result.append((path.decode("utf-8", errors="surrogateescape"), label))
    return result
