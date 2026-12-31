"""Broker token file permission checks."""

from __future__ import annotations

import io
import json
import os
import urllib.error
from pathlib import Path

import pytest
from typer.testing import CliRunner

from nanobot.cli.mcp_docker_f1 import app
from nanobot.mcp_docker.client import BrokerClient, BrokerRejectedError, BrokerUnavailableError


def _write_token(path: Path, *, mode: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    path.write_text("t" * 64)
    os.chmod(path, mode)


@pytest.mark.parametrize("mode", [0o600, 0o640])
def test_broker_client_accepts_safe_token_modes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, mode: int
) -> None:
    token_path = tmp_path / "broker-token"
    _write_token(token_path, mode=mode)
    os.chmod(token_path.parent, 0o700)
    # Group-readable tokens must be owned by the dedicated broker-token group.
    user_gid = os.getgid()
    if mode & 0o040:
        monkeypatch.setenv("PERCIVAL_BROKER_TOKEN_GID", str(user_gid))
        token_path.chmod(mode)
    client = BrokerClient(token_path)
    assert client.token() == "t" * 64


@pytest.mark.parametrize(
    "mode",
    [
        0o604,  # others-readable
        0o620,  # group-writable
        0o624,  # group-writable and others-readable
        0o660,  # group-writable
        0o666,  # group-writable and others-writable
        0o040,  # group-readable but owner has no access (suspect)
        0o644,  # others-readable
    ],
)
def test_broker_client_rejects_unsafe_token_modes(tmp_path: Path, mode: int) -> None:
    token_path = tmp_path / "broker-token"
    _write_token(token_path, mode=mode)
    client = BrokerClient(token_path)
    with pytest.raises(BrokerUnavailableError):
        client.token()


def test_broker_client_rejects_short_or_missing_token(tmp_path: Path) -> None:
    token_path = tmp_path / "broker-token"
    _write_token(token_path, mode=0o600)
    token_path.write_text("short")
    client = BrokerClient(token_path)
    with pytest.raises(BrokerUnavailableError):
        client.token()


def test_group_mismatch_is_reported_before_network_attempt(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    token_path = tmp_path / "broker-token"
    _write_token(token_path, mode=0o640)
    monkeypatch.setenv("PERCIVAL_BROKER_TOKEN_GID", str(os.getgid() + 1))
    monkeypatch.setattr("urllib.request.build_opener", lambda *_args: pytest.fail("network contacted"))
    with pytest.raises(BrokerUnavailableError) as failure:
        BrokerClient(token_path).action("health", "broker", {})
    assert failure.value.reason == "token-permissions"


def test_missing_broker_is_transport_failure_after_valid_token(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    token_path = tmp_path / "broker-token"
    _write_token(token_path, mode=0o600)

    class OfflineOpener:
        def open(self, *_args: object, **_kwargs: object) -> object:
            raise urllib.error.URLError("connection refused")

    monkeypatch.setattr("urllib.request.build_opener", lambda *_args: OfflineOpener())
    with pytest.raises(BrokerUnavailableError) as failure:
        BrokerClient(token_path).action("health", "broker", {})
    assert failure.value.reason == "transport"
    assert "connection refused" not in str(failure.value)


def test_doctor_probes_health_without_modifying_instance(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    config_path = tmp_path / "config.json"
    token_path = tmp_path / "mcp-docker" / "broker-token"
    _write_token(token_path, mode=0o600)
    calls: list[tuple[str, str, dict]] = []

    def health(_client: BrokerClient, operation: str, server_id: str, data: dict) -> dict:
        calls.append((operation, server_id, data))
        return {"ready": True}

    monkeypatch.setattr(BrokerClient, "action", health)
    result = CliRunner().invoke(app, ["doctor", "--config", str(config_path)])
    assert result.exit_code == 0
    assert "broker ready" in result.output
    assert calls == [("health", "broker", {})]
    assert not config_path.exists()


@pytest.mark.parametrize(
    ("status", "expected_error"),
    [(400, BrokerRejectedError), (409, BrokerRejectedError), (503, BrokerUnavailableError)],
)
def test_broker_client_distinguishes_rejection_from_unavailability(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    status: int,
    expected_error: type[Exception],
) -> None:
    token_path = tmp_path / "broker-token"
    _write_token(token_path, mode=0o600)
    error = urllib.error.HTTPError(
        "http://127.0.0.1:18081/v1/reconcile",
        status,
        "broker response",
        None,
        io.BytesIO(json.dumps({"error": "state rejected"}).encode()),
    )

    class RejectingOpener:
        def open(self, *_args: object, **_kwargs: object) -> object:
            raise error

    monkeypatch.setattr("urllib.request.build_opener", lambda *_args, **_kwargs: RejectingOpener())
    with pytest.raises(expected_error) as caught:
        BrokerClient(token_path).action("reconcile", "weather", {})
    if isinstance(caught.value, BrokerRejectedError):
        assert caught.value.status_code == status

    missing = tmp_path / "missing-token"
    client = BrokerClient(missing)
    with pytest.raises(BrokerUnavailableError):
        client.token()


def _forbid_network(monkeypatch: pytest.MonkeyPatch) -> None:
    def _no_network(*_args: object, **_kwargs: object) -> object:
        pytest.fail("network contacted")

    monkeypatch.setattr("urllib.request.build_opener", _no_network)
    monkeypatch.setattr("urllib.request.urlopen", _no_network)


@pytest.mark.parametrize("mode", [0o600, 0o640])
def test_check_token_cli_accepts_valid_token_without_network(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, mode: int
) -> None:
    config_path = tmp_path / "config.json"
    token_path = tmp_path / "mcp-docker" / "broker-token"
    secret = "s3cr3t-" + "x" * 64
    token_path.parent.mkdir(parents=True, mode=0o700)
    token_path.write_text(secret)
    token_path.chmod(mode)
    if mode & 0o040:
        monkeypatch.setenv("PERCIVAL_BROKER_TOKEN_GID", str(os.getgid()))
    else:
        monkeypatch.delenv("PERCIVAL_BROKER_TOKEN_GID", raising=False)
    _forbid_network(monkeypatch)

    result = CliRunner().invoke(app, ["check-token", "--config", str(config_path), "--json"])

    assert result.exit_code == 0, result.output
    assert json.loads(result.output) == {"status": "ok", "token": str(token_path)}
    assert secret not in result.output
    assert not config_path.exists()


@pytest.mark.parametrize("configured_gid", [None, "other"])
def test_check_token_cli_refuses_group_token_with_other_gid(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, configured_gid: str | None
) -> None:
    if configured_gid is None and os.getgid() == 65532:
        pytest.skip("requires a primary GID different from the client fallback 65532")
    config_path = tmp_path / "config.json"
    token_path = tmp_path / "mcp-docker" / "broker-token"
    secret = "g" * 64
    token_path.parent.mkdir(parents=True, mode=0o700)
    token_path.write_text(secret)
    token_path.chmod(0o640)
    if configured_gid is None:
        # The distribution gateway leaves PERCIVAL_BROKER_TOKEN_GID unset, so
        # the client fallback 65532 applies instead of the host file's group.
        monkeypatch.delenv("PERCIVAL_BROKER_TOKEN_GID", raising=False)
    else:
        monkeypatch.setenv("PERCIVAL_BROKER_TOKEN_GID", str(os.getgid() + 1))
    _forbid_network(monkeypatch)

    result = CliRunner().invoke(app, ["check-token", "--config", str(config_path), "--json"])

    assert result.exit_code == 1, result.output
    assert json.loads(result.output) == {"status": "token-permissions", "token": str(token_path)}
    assert secret not in result.output
    assert not config_path.exists()


def test_check_token_cli_allows_missing_token_without_writing_state(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    state = tmp_path / "state"
    state.mkdir()
    config_path = state / "config.json"
    monkeypatch.delenv("PERCIVAL_BROKER_TOKEN_GID", raising=False)
    _forbid_network(monkeypatch)

    result = CliRunner().invoke(app, ["check-token", "--config", str(config_path), "--json"])

    assert result.exit_code == 0, result.output
    assert json.loads(result.output) == {
        "status": "token-missing",
        "token": str(state / "mcp-docker" / "broker-token"),
    }
    assert list(state.iterdir()) == []


@pytest.mark.skipif(os.geteuid() == 0, reason="root bypasses file read permissions")
def test_check_token_cli_refuses_unreadable_token(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    config_path = tmp_path / "config.json"
    token_path = tmp_path / "mcp-docker" / "broker-token"
    secret = "u" * 64
    token_path.parent.mkdir(parents=True, mode=0o700)
    token_path.write_text(secret)
    token_path.chmod(0o000)
    monkeypatch.delenv("PERCIVAL_BROKER_TOKEN_GID", raising=False)
    _forbid_network(monkeypatch)
    try:
        result = CliRunner().invoke(app, ["check-token", "--config", str(config_path), "--json"])
    finally:
        token_path.chmod(0o600)

    assert result.exit_code == 1, result.output
    assert json.loads(result.output)["status"] == "token-unreadable"
    assert secret not in result.output


def test_check_token_cli_refuses_non_utf8_token(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    config_path = tmp_path / "config.json"
    token_path = tmp_path / "mcp-docker" / "broker-token"
    token_path.parent.mkdir(parents=True, mode=0o700)
    token_path.write_bytes(b"\xff\xfe" * 32)
    token_path.chmod(0o600)
    monkeypatch.delenv("PERCIVAL_BROKER_TOKEN_GID", raising=False)
    _forbid_network(monkeypatch)

    result = CliRunner().invoke(app, ["check-token", "--config", str(config_path), "--json"])

    assert result.exit_code == 1, result.output
    assert json.loads(result.output)["status"] == "token-unreadable"


@pytest.mark.parametrize("content", ["", "short", "x" * 31])
def test_check_token_cli_refuses_invalid_token_content(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, content: str
) -> None:
    config_path = tmp_path / "config.json"
    token_path = tmp_path / "mcp-docker" / "broker-token"
    token_path.parent.mkdir(parents=True, mode=0o700)
    token_path.write_text(content)
    token_path.chmod(0o600)
    monkeypatch.delenv("PERCIVAL_BROKER_TOKEN_GID", raising=False)
    _forbid_network(monkeypatch)

    result = CliRunner().invoke(app, ["check-token", "--config", str(config_path), "--json"])

    assert result.exit_code == 1, result.output
    assert json.loads(result.output)["status"] == "token-invalid"
    if content:
        assert content not in result.output


def test_check_token_cli_uses_selected_config_parent_and_text_diagnosis(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    home = tmp_path / "home"
    default_token = home / ".percival" / "mcp-docker" / "broker-token"
    default_token.parent.mkdir(parents=True)
    default_token.write_text("d" * 64)
    default_token.chmod(0o600)
    monkeypatch.setenv("HOME", str(home))

    selected = tmp_path / "adopted"
    token_path = selected / "mcp-docker" / "broker-token"
    secret = "a" * 64
    token_path.parent.mkdir(parents=True)
    token_path.write_text(secret)
    token_path.chmod(0o640)
    monkeypatch.setenv("PERCIVAL_BROKER_TOKEN_GID", str(os.getgid() + 1))
    _forbid_network(monkeypatch)

    result = CliRunner().invoke(app, ["check-token", "--config", str(selected / "config.json")])

    assert result.exit_code == 1
    assert "token=token-permissions" in result.output
    assert str(token_path) in result.output
    assert secret not in result.output
    assert "d" * 64 not in result.output


def test_client_deadline_follows_the_broker_budget() -> None:
    """A client deadline below the broker's own budget turns a bounded call into a failure."""
    from nanobot.mcp_docker.client import _timeout_s

    # An AgentMail handshake may reach a provider for 120 s; the client must
    # not cancel the probe that contains it.
    assert _timeout_s("probe", "pblabs-percival-agentmail") == 120.0 + 180.0
    assert _timeout_s("activate", "pblabs-percival-deep-research") == 18.0 + 180.0
    assert _timeout_s("deactivate", "pblabs-percival-khan-calendar") == 15.0 + 60.0
    # Two Docker CLI inspections, each bounded by the broker at 35 s.
    assert _timeout_s("verify-local", "broker") == 90.0
    assert _timeout_s("acquire", "broker") == 330.0
    assert _timeout_s("status", "broker") == 30.0
