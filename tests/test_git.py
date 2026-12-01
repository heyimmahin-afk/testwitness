import subprocess
from pathlib import Path

from testwitness.git import changed_files


def git(cwd: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


def setup_repo(path: Path) -> None:
    git(path, "init", "-q")
    git(path, "config", "user.email", "tests@example.com")
    git(path, "config", "user.name", "Test")


def test_changed_files_preserves_whitespace_and_rename(tmp_path: Path):
    setup_repo(tmp_path)
    (tmp_path / "base.txt").write_text("base")
    (tmp_path / "rename me.txt").write_text("old")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-qm", "base")
    git(tmp_path, "branch", "base")
    (tmp_path / " leading.txt").write_text("leading")
    (tmp_path / "trailing.txt ").write_text("trailing")
    (tmp_path / "rename me.txt").rename(tmp_path / "renamed.txt")
    (tmp_path / "base.txt").write_text("changed")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-qm", "changes")

    changes = changed_files(tmp_path, "base")
    assert (" leading.txt", "added") in changes
    assert ("trailing.txt ", "added") in changes
    assert ("base.txt", "modified") in changes
    assert ("renamed.txt", "renamed") in changes


def test_deleted_file_is_reported(tmp_path: Path):
    setup_repo(tmp_path)
    (tmp_path / "gone.txt").write_text("gone")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-qm", "base")
    git(tmp_path, "branch", "base")
    (tmp_path / "gone.txt").unlink()
    git(tmp_path, "commit", "-qam", "delete")
    assert ("gone.txt", "deleted") in changed_files(tmp_path, "base")
