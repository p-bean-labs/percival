"""Tests for the instance-password CLI, including the automation output."""

from __future__ import annotations

import json
from pathlib import Path

from typer.testing import CliRunner

from nanobot.access.credential import AccessCredential
from nanobot.cli.auth import app

runner = CliRunner()

_PASSWORD = "x" * 17


def _verifier_path(config: Path) -> Path:
    return config.expanduser().resolve(strict=False).parent / "auth" / "verifier.json"


def _status_json(config: Path) -> dict[str, str]:
    result = runner.invoke(app, ["status", "--config", str(config), "--json"])
    assert result.exit_code == 0
    lines = result.stdout.strip().splitlines()
    assert len(lines) == 1
    payload = json.loads(lines[0])
    assert isinstance(payload, dict)
    return payload


def test_status_json_reports_absent_verifier(tmp_path: Path) -> None:
    config = tmp_path / "config.json"

    payload = _status_json(config)

    assert payload == {"state": "absent", "verifier": str(_verifier_path(config))}

    text = runner.invoke(app, ["status", "--config", str(config)])
    assert text.exit_code == 0
    assert text.stdout.strip() == "No Percival instance password is configured yet. Run `auth init`."


def test_status_json_reports_usable_verifier(tmp_path: Path) -> None:
    config = tmp_path / "config.json"
    AccessCredential(tmp_path).set_password(_PASSWORD)

    payload = _status_json(config)

    assert payload == {"state": "usable", "verifier": str(_verifier_path(config))}

    text = runner.invoke(app, ["status", "--config", str(config)])
    assert text.exit_code == 0
    assert text.stdout.strip() == "Percival instance password is configured."


def test_status_json_reports_unusable_corrupted_verifier(tmp_path: Path) -> None:
    config = tmp_path / "config.json"
    credential = AccessCredential(tmp_path)
    credential.set_password(_PASSWORD)
    credential.path.write_text("not-json", encoding="utf-8")

    payload = _status_json(config)

    assert payload == {"state": "unusable", "verifier": str(_verifier_path(config))}

    text = runner.invoke(app, ["status", "--config", str(config)])
    assert text.exit_code == 0
    assert text.stdout.strip() == "Percival instance password is configured."
