"""Project root configuration, installer override and runtime resolution."""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest
from typer.testing import CliRunner

from nanobot.cli.commands import app
from nanobot.config.loader import PROJECT_ROOT_ENV, load_config, save_config
from nanobot.config.project_root import resolve_project_root
from nanobot.config.schema import Config


def _write(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload), encoding="utf-8")


def test_model_validate_keeps_the_file_value_when_the_installer_env_is_set(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv(PROJECT_ROOT_ENV, str(tmp_path / "injected"))
    config = Config.model_validate(
        {"agents": {"defaults": {"projectRoot": str(tmp_path / "from-file")}}}
    )
    assert config.agents.defaults.project_root == str(tmp_path / "from-file")
    assert config.configured_project_root() == str(tmp_path / "from-file")


def test_existing_config_uses_the_installer_override_without_rewriting_the_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    config_path = tmp_path / "config.json"
    file_root = tmp_path / "from-file"
    injected = tmp_path / "Work"
    payload = {
        "agents": {
            "defaults": {
                "workspace": str(tmp_path / "workspace"),
                "projectRoot": str(file_root),
            }
        }
    }
    _write(config_path, payload)
    before = config_path.read_bytes()
    monkeypatch.setenv(PROJECT_ROOT_ENV, str(injected))

    config = load_config(config_path)

    assert config.agents.defaults.project_root == str(file_root)
    assert config.configured_project_root() == str(injected)
    assert config.workspace_path == Path(tmp_path / "workspace")
    assert config_path.read_bytes() == before
    save_config(config, config_path)
    saved = json.loads(config_path.read_text(encoding="utf-8"))
    assert saved["agents"]["defaults"]["projectRoot"] == str(file_root)


def test_legacy_config_and_blank_override_leave_the_root_disabled(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    config_path = tmp_path / "config.json"
    workspace = tmp_path / "workspace"
    _write(config_path, {"agents": {"defaults": {"workspace": str(workspace)}}})
    monkeypatch.setenv(PROJECT_ROOT_ENV, "  ")

    config = load_config(config_path)

    assert config.agents.defaults.project_root is None
    assert config.configured_project_root() is None
    assert resolve_project_root(config).available is False
    assert resolve_project_root(config).problem is None
    assert config.workspace_path == workspace


def test_explicit_null_disables_the_root(tmp_path: Path) -> None:
    config = Config.model_validate(
        {"agents": {"defaults": {"workspace": str(tmp_path / "workspace"), "projectRoot": None}}}
    )
    config.bind_source_path(tmp_path / "config.json")
    assert resolve_project_root(config).path is None


def test_resolve_accepts_an_existing_directory_outside_state_and_workspace(tmp_path: Path) -> None:
    state = tmp_path / "state"
    workspace = state / "workspace"
    root = tmp_path / "Work"
    workspace.mkdir(parents=True)
    root.mkdir()
    config = Config.model_validate(
        {"agents": {"defaults": {"workspace": str(workspace), "projectRoot": str(root)}}}
    )
    config.bind_source_path(state / "config.json")

    resolved = resolve_project_root(config)

    assert resolved.available
    assert resolved.path == root.resolve()
    assert config.workspace_path == workspace


@pytest.mark.parametrize(
    "placement",
    ["missing", "file", "workspace", "inside-workspace", "state", "parent-of-state"],
)
def test_resolve_reports_configuration_and_access_problems(tmp_path: Path, placement: str) -> None:
    state = tmp_path / "state"
    workspace = state / "workspace"
    workspace.mkdir(parents=True)
    if placement == "missing":
        root = tmp_path / "missing"
    elif placement == "file":
        root = tmp_path / "not-a-dir"
        root.write_text("x", encoding="utf-8")
    elif placement == "workspace":
        root = workspace
    elif placement == "inside-workspace":
        root = workspace / "nested"
        root.mkdir()
    elif placement == "state":
        root = state
    else:
        root = tmp_path
    config = Config.model_validate(
        {"agents": {"defaults": {"workspace": str(workspace), "projectRoot": str(root)}}}
    )
    config.bind_source_path(state / "config.json")

    resolved = resolve_project_root(config)

    assert resolved.available is False
    assert resolved.problem
    assert "project root" in resolved.problem


def test_resolve_reports_a_directory_the_process_cannot_use(tmp_path: Path) -> None:
    if os.geteuid() == 0:
        pytest.skip("the root user can read a mode 000 directory")
    state = tmp_path / "state"
    workspace = state / "workspace"
    root = tmp_path / "Work"
    workspace.mkdir(parents=True)
    root.mkdir()
    root.chmod(0)
    config = Config.model_validate(
        {"agents": {"defaults": {"workspace": str(workspace), "projectRoot": str(root)}}}
    )
    config.bind_source_path(state / "config.json")
    try:
        resolved = resolve_project_root(config)
    finally:
        root.chmod(0o700)

    assert resolved.problem is not None
    assert "not accessible" in resolved.problem


def test_a_root_that_disappears_fails_the_next_resolution(tmp_path: Path) -> None:
    state = tmp_path / "state"
    workspace = state / "workspace"
    root = tmp_path / "Work"
    workspace.mkdir(parents=True)
    root.mkdir()
    config = Config.model_validate(
        {"agents": {"defaults": {"workspace": str(workspace), "projectRoot": str(root)}}}
    )
    config.bind_source_path(state / "config.json")
    assert resolve_project_root(config).available
    root.rmdir()

    resolved = resolve_project_root(config)

    assert resolved.available is False
    assert resolved.problem is not None
    assert "does not exist" in resolved.problem


def test_adopted_config_keeps_workspace_sync_and_onboard_on_the_state_workspace(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    state = tmp_path / "state"
    workspace = state / "workspace"
    root = tmp_path / "Work"
    state.mkdir()
    root.mkdir()
    config_path = state / "config.json"
    payload = {"agents": {"defaults": {"workspace": str(workspace)}}}
    _write(config_path, payload)
    before = config_path.read_bytes()
    monkeypatch.setenv(PROJECT_ROOT_ENV, str(root))
    monkeypatch.setattr("nanobot.cli.commands._onboard_plugins", lambda _path: None)

    sync = CliRunner().invoke(app, ["workspace", "sync", "--config", str(config_path)])

    assert sync.exit_code == 0, sync.output
    assert f"workspace={workspace}" in sync.output
    assert config_path.read_bytes() == before
    assert (workspace / "AGENTS.md").is_file()

    onboard = CliRunner().invoke(app, ["onboard", "--refresh", "--config", str(config_path)])

    assert onboard.exit_code == 0, onboard.output
    assert f"workspace={workspace}" in onboard.output
    saved = json.loads(config_path.read_text(encoding="utf-8"))
    assert saved["agents"]["defaults"]["workspace"] == str(workspace)
    assert "projectRoot" not in saved["agents"]["defaults"]
    assert str(root) not in config_path.read_text(encoding="utf-8")
