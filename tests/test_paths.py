from __future__ import annotations

from pathlib import Path

import pytest

from cli_golden_harness.paths import PathSafetyError, resolve_cwd_path, resolve_golden_path


def test_stdout_stderr_paths_cannot_escape_to_parent(tmp_path):
    with pytest.raises(PathSafetyError, match="must not contain"):
        resolve_golden_path(tmp_path, "../secret.txt", "stdout")


def test_stdout_stderr_paths_cannot_be_absolute(tmp_path):
    absolute = str(Path("/tmp/secret.txt"))

    with pytest.raises(PathSafetyError, match="not absolute"):
        resolve_golden_path(tmp_path, absolute, "stderr")


def test_cwd_path_resolves_inside_config_dir(tmp_path):
    subdir = tmp_path / "work"
    subdir.mkdir()

    assert resolve_cwd_path(tmp_path, "work") == subdir.resolve()


def test_cwd_cannot_escape_config_dir(tmp_path):
    with pytest.raises(PathSafetyError, match="inside"):
        resolve_cwd_path(tmp_path, "..")

