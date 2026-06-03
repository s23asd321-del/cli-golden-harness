from __future__ import annotations

import textwrap

import pytest

from cli_golden_harness.config import ConfigError, load_config


def write_config(tmp_path, body: str):
    (tmp_path / "golden").mkdir()
    (tmp_path / "golden" / "out.txt").write_text("hello\n", encoding="utf-8")
    (tmp_path / "golden" / "err.txt").write_text("", encoding="utf-8")
    config = tmp_path / "golden.toml"
    config.write_text(textwrap.dedent(body), encoding="utf-8")
    return config


def valid_config_body(command='["python", "-c", "print(1)"]') -> str:
    return f"""
    version = 1
    name = "suite"

    [defaults]
    timeout = 5
    cwd = "."

    [[cases]]
    name = "case-one"
    command = {command}
    expected_exit_code = 0
    stdout = "golden/out.txt"
    stderr = "golden/err.txt"
    """


def test_golden_toml_loads(tmp_path):
    config = write_config(tmp_path, valid_config_body())

    suite = load_config(config)

    assert suite.version == 1
    assert suite.cases[0].name == "case-one"


def test_command_must_be_list_of_strings(tmp_path):
    config = write_config(tmp_path, valid_config_body(command='["python", 1]'))

    with pytest.raises(ConfigError, match="command"):
        load_config(config)


def test_command_string_is_config_error(tmp_path):
    config = write_config(tmp_path, valid_config_body(command='"python -c print(1)"'))

    with pytest.raises(ConfigError, match="not a shell string"):
        load_config(config)


def test_version_must_be_one(tmp_path):
    config = write_config(tmp_path, valid_config_body().replace("version = 1", "version = 2"))

    with pytest.raises(ConfigError, match="version must be 1"):
        load_config(config)


def test_cwd_resolves_relative_to_config_dir(tmp_path):
    (tmp_path / "subdir").mkdir()
    config = write_config(tmp_path, valid_config_body().replace('cwd = "."', 'cwd = "subdir"'))

    suite = load_config(config)

    assert suite.default_cwd == (tmp_path / "subdir").resolve()

