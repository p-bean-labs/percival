"""The state contract an image publishes, and the command that prints it."""

from __future__ import annotations

import json
from pathlib import Path
from typing import get_args

from typer.testing import CliRunner

from nanobot import __version__
from nanobot.access.credential import AccessCredential
from nanobot.cli.state import app
from nanobot.llm_usage.store import SCHEMA_VERSION as LLM_USAGE_SCHEMA_VERSION
from nanobot.mcp_docker.contracts import McpDockerConfig
from nanobot.session.manager import _RUNTIME_CHECKPOINT_VERSION
from nanobot.session.sqlite_store import SCHEMA_VERSION as SESSION_STORE_SCHEMA_VERSION
from nanobot.state_contract import (
    CONTRACT_ID,
    DURABLE_AREAS,
    SCHEMAS,
    STATE_SCHEMA_VERSION,
    VOLATILE_PATHS,
)
from nanobot.webui.session_list_index import _INDEX_VERSION
from nanobot.webui.sidebar_state import WEBUI_SIDEBAR_STATE_SCHEMA_VERSION
from nanobot.webui.transcript import WEBUI_TRANSCRIPT_SCHEMA_VERSION
from nanobot.webui.workspaces import WEBUI_WORKSPACE_STATE_SCHEMA_VERSION

runner = CliRunner()


def _schema(name: str) -> dict[str, object]:
    for entry in SCHEMAS:
        if entry["name"] == name:
            return dict(entry)
    raise AssertionError(f"schema {name} is not declared")


def test_declared_versions_match_the_modules_that_own_them() -> None:
    assert _schema("auth-verifier")["writes"] == [AccessCredential.schema_version]
    assert _schema("session-store")["writes"] == [SESSION_STORE_SCHEMA_VERSION]
    assert _schema("session-checkpoint")["writes"] == [_RUNTIME_CHECKPOINT_VERSION]
    assert _schema("webui-transcript")["writes"] == [WEBUI_TRANSCRIPT_SCHEMA_VERSION]
    assert _schema("webui-session-index")["writes"] == [_INDEX_VERSION]
    assert _schema("webui-sidebar-state")["writes"] == [WEBUI_SIDEBAR_STATE_SCHEMA_VERSION]
    assert _schema("webui-workspaces")["writes"] == [WEBUI_WORKSPACE_STATE_SCHEMA_VERSION]
    assert _schema("llm-usage")["writes"] == [LLM_USAGE_SCHEMA_VERSION]

    mcp_docker = _schema("mcp-docker-config")
    annotation = McpDockerConfig.model_fields["schema_version"].annotation
    assert mcp_docker["reads"] == list(get_args(annotation))


def test_every_schema_declares_an_area_that_is_durable() -> None:
    for entry in SCHEMAS:
        assert entry["area"] in DURABLE_AREAS, entry
        assert entry["reads"], entry
        assert entry["writes"], entry
        assert all(isinstance(version, int) and version >= 1 for version in entry["reads"])
        assert all(isinstance(version, int) and version >= 1 for version in entry["writes"])


def test_volatile_paths_never_name_a_durable_area() -> None:
    assert not set(VOLATILE_PATHS) & set(DURABLE_AREAS)
    assert "run" in VOLATILE_PATHS
    assert "*.lock" in VOLATILE_PATHS


def test_contract_json_is_one_stable_line() -> None:
    result = runner.invoke(app, ["contract", "--json"])

    assert result.exit_code == 0
    lines = result.stdout.strip().splitlines()
    assert len(lines) == 1
    payload = json.loads(lines[0])
    assert payload["contract"] == CONTRACT_ID
    assert payload["product_version"] == __version__
    assert payload["state_schema"] == STATE_SCHEMA_VERSION
    assert payload["durable_areas"] == list(DURABLE_AREAS)
    assert payload["volatile_paths"] == list(VOLATILE_PATHS)
    assert payload["schemas"] == [dict(entry) for entry in SCHEMAS]
    # The same command must answer byte for byte the same way twice.
    assert runner.invoke(app, ["contract", "--json"]).stdout == result.stdout


def test_contract_text_names_the_state_schema() -> None:
    result = runner.invoke(app, ["contract"])

    assert result.exit_code == 0
    assert f"contract={CONTRACT_ID}" in result.stdout
    assert f"state_schema={STATE_SCHEMA_VERSION}" in result.stdout


def test_reading_the_contract_creates_nothing(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))

    assert runner.invoke(app, ["contract", "--json"]).exit_code == 0
    assert runner.invoke(app, ["contract"]).exit_code == 0

    assert list(tmp_path.iterdir()) == []
