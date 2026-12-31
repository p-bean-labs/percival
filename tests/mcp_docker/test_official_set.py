"""Phase 3: official registration, lifecycle and isolated secret delivery."""

from __future__ import annotations

import json
import os
import stat
from pathlib import Path

import pytest

from nanobot.config.loader import load_config, save_config
from nanobot.mcp_docker import broker
from nanobot.mcp_docker.client import BrokerUnavailableError
from nanobot.mcp_docker.contracts import DockerAppMount
from nanobot.mcp_docker.official_set import (
    NOTES,
    authorize_official_secrets,
    composition_document,
    local_digest,
    migration_confirmation,
    registration_confirmation,
)
from nanobot.mcp_docker.service import DockerMcpService, DomainError
from nanobot.webui.settings_services import WebUISettingsConfig

NOTES_ID = NOTES.server_id
OTHER_PIN = NOTES.repository + ":0.1.4@sha256:" + "b" * 64


class OfficialBroker:
    def __init__(self) -> None:
        self.calls: list[tuple[str, str, dict]] = []
        self.owners = {}
        self.registered: set[str] = set()
        self.fail_update = False
        self.shutdown = {
            "observed": True, "graceful": True, "duringCall": True,
            "signal": "SIGTERM", "exitCode": 143,
        }

    def action(self, operation: str, server_id: str, data: dict) -> dict:
        self.calls.append((operation, server_id, data))
        if operation == "health":
            return {"ready": True, "minimumMountsSupported": True,
                    "supportedNetworks": ["none", "bridge"], "appMountsSupported": True,
                    "catalogAcquisitionSupported": False}
        if operation == "verify-local":
            return {"repositoryDigest": local_digest(data["reference"]), "platform": data["platform"],
                    "pulled": "false", "imageId": "sha256:" + "a" * 64}
        if operation == "inspect-owner":
            return {"container": self.owners.get(server_id, "absent")}
        if operation == "status":
            return {"registered": server_id in self.registered}
        if operation == "observe":
            return {"dockerObservation": "container-missing", "mcpConnectivity": "disconnected", "tools": []}
        if operation == "probe":
            if data.get("leave_running") is True and operation == "probe":
                return {"ok": True, "running": True, "tools": [data["tool"]], "shutdown": self.shutdown}
            return {"ok": True, "running": False, "tools": [data["tool"]], "shutdown": self.shutdown}
        if operation == "deactivate":
            return {"running": False, "tools": [], "shutdown": self.shutdown}
        if operation == "update-image" and self.fail_update:
            raise BrokerUnavailableError("offline")
        return {"running": False, "tools": []}


def _service(tmp_path: Path, broker_client: OfficialBroker | None = None) -> DockerMcpService:
    client = broker_client or OfficialBroker()
    return DockerMcpService(WebUISettingsConfig(tmp_path / "config.json"), client)


def _register(domain: DockerMcpService, revision: int = 0, installation_id: str | None = None) -> dict:
    confirmation = (migration_confirmation(revision) if installation_id is None
                    else registration_confirmation(installation_id, revision))
    return domain.register_official_set(
        expected_revision=revision,
        expected_confirmation=confirmation,
        composition=composition_document(),
        installation_id=installation_id,
    )


def test_schema_1_registration_migrates_without_starting_containers(tmp_path: Path) -> None:
    client = OfficialBroker()
    domain = _service(tmp_path, client)
    with pytest.raises(DomainError, match="official release"):
        domain.register_official_set(
            expected_revision=0, expected_confirmation=migration_confirmation(0),
            composition={"releaseId": "other"},
        )
    assert client.calls == []
    with pytest.raises(DomainError, match="confirmation"):
        domain.register_official_set(
            expected_revision=0, expected_confirmation="nope", composition=composition_document(),
        )
    assert load_config(tmp_path / "config.json").tools.mcp_docker.schema_version == 1

    registered = _register(domain)
    section = load_config(tmp_path / "config.json").tools.mcp_docker
    assert registered["status"] == "registered"
    assert section.schema_version == 2
    assert section.installation_id == registered["installationId"]
    assert section.official_release is not None
    assert section.official_release.bound_revision == registered["revision"]
    assert set(section.servers) == set(section.official_lifecycle)
    assert all(server.active is False and server.state == "installed" and server.tools == []
               for server in section.servers.values())
    assert all(call[0] not in {"install", "probe", "activate", "spawn"} for call in client.calls)
    serialized = json.loads((tmp_path / "config.json").read_text())
    assert "officialRelease" in serialized["tools"]["mcpDocker"]
    fresh = tmp_path / "fresh.json"
    save_config(load_config(fresh), fresh)
    assert "officialRelease" not in json.loads(fresh.read_text())["tools"]["mcpDocker"]
    backups = list((tmp_path / "mcp-docker" / "backups").iterdir())
    assert len(backups) == 1
    assert stat.S_IMODE((backups[0] / "config-v1.json").stat().st_mode) == 0o600


def test_conflicting_owner_is_preserved(tmp_path: Path) -> None:
    client = OfficialBroker()
    domain = _service(tmp_path, client)
    domain.act("install", {
        "server_id": NOTES_ID, "expected_revision": 0,
        "source": {"type": "local-image", "reference": "sha256:" + "c" * 64},
        "configuration": {"mounts": []},
    })
    with pytest.raises(DomainError, match="conflicts") as failure:
        _register(domain, revision=1)
    assert failure.value.status == 409
    section = load_config(tmp_path / "config.json").tools.mcp_docker
    assert section.schema_version == 1
    assert section.servers[NOTES_ID].source.type == "local-image"
    assert section.official_release is None


def test_lifecycle_keeps_the_last_test_apart_from_intent(tmp_path: Path) -> None:
    client = OfficialBroker()
    domain = _service(tmp_path, client)
    registered = _register(domain)
    listed = domain.list()["servers"][NOTES_ID]["lifecycle"]
    assert listed["status"] == "awaiting-configuration"
    assert listed["label"] == "Aguardando configuração"
    assert listed["intent"] == "unset"
    assert listed["lastTest"] == "untested"
    assert "source" not in json.dumps(listed)

    domain.configure_official(
        server_id=NOTES_ID, expected_revision=registered["revision"], expected_server_revision=0,
        expected_confirmation=NOTES_ID, data_source="/srv/notes-vault",
    )
    waiting = domain.list()["servers"][NOTES_ID]["lifecycle"]
    assert waiting["status"] == "awaiting-configuration"
    assert waiting["missing"] == []
    tested = domain.test_official(
        server_id=NOTES_ID, expected_revision=registered["revision"] + 1, expected_server_revision=1,
        expected_confirmation=NOTES_ID, publish=False,
    )
    assert tested["published"] is False
    ready_intent = domain.list()["servers"][NOTES_ID]["lifecycle"]
    assert ready_intent["lastTest"] == "passed"
    assert ready_intent["status"] == "awaiting-configuration"
    assert domain.config.load().tools.mcp_docker.servers[NOTES_ID].active is False

    domain.act("activate", {
        "server_id": NOTES_ID, "expected_revision": tested["revision"],
        "expected_server_revision": 2,
    })
    assert domain.list()["servers"][NOTES_ID]["lifecycle"]["status"] == "ready"
    domain.act("deactivate", {
        "server_id": NOTES_ID, "expected_revision": tested["revision"] + 1,
        "expected_server_revision": 3,
    })
    disabled = domain.list()["servers"][NOTES_ID]["lifecycle"]
    assert disabled["status"] == "disabled"
    assert disabled["label"] == "Desativado"
    assert disabled["lastTest"] == "passed"
    assert disabled["shutdown"]["graceful"] is True
    assert disabled["shutdown"]["duringCall"] is True
    saved = load_config(tmp_path / "config.json").tools.mcp_docker
    assert saved.servers[NOTES_ID].source.reference == local_digest(NOTES.acquisition)
    assert saved.servers[NOTES_ID].tools == []
    assert saved.configurations[NOTES_ID].app_mounts[0].source == "/srv/notes-vault"
    with pytest.raises(DomainError, match="test"):
        domain.act("activate", {
            "server_id": NOTES_ID, "expected_revision": tested["revision"] + 2,
            "expected_server_revision": 4,
        })


def test_secret_file_is_private_and_not_echoed(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    managed_root = tmp_path / "managed-secrets"
    monkeypatch.setenv("PERCIVAL_MANAGED_SECRET_ROOT", str(managed_root))
    monkeypatch.setenv("PERCIVAL_MANAGED_SECRET_PATH", str(managed_root))
    monkeypatch.setenv("PERCIVAL_BROKER_TOKEN_GID", str(os.getgid()))
    client = OfficialBroker()
    domain = _service(tmp_path, client)
    registered = _register(domain)
    secret = "synthetic-agentmail-key"
    with pytest.raises(DomainError, match="not allowed"):
        domain.store_official_secret(
            server_id=NOTES_ID, field="agentmail_api_key", value=secret,
            expected_revision=registered["revision"], expected_server_revision=0,
            expected_confirmation=f"secret:{NOTES_ID}:agentmail_api_key@{registered['revision']}",
        )
    stored = domain.store_official_secret(
        server_id="pblabs-percival-agentmail", field="agentmail_api_key", value=secret,
        expected_revision=registered["revision"], expected_server_revision=0,
        expected_confirmation=f"secret:pblabs-percival-agentmail:agentmail_api_key@{registered['revision']}",
    )
    assert secret not in json.dumps(stored)
    listed = json.dumps(domain.list())
    assert secret not in listed
    assert str(managed_root) not in listed
    audit = (tmp_path / "mcp-docker" / "audit.jsonl").read_text()
    assert secret not in audit
    secret_file = managed_root / "pblabs-percival-agentmail" / "agentmail_api_key"
    assert secret_file.read_text() == secret
    assert stat.S_IMODE(secret_file.stat().st_mode) == 0o444
    # The broker inspects the file as its own UID, so the directory is
    # traversable by the dedicated broker group and by nobody else.
    assert stat.S_IMODE(secret_file.parent.stat().st_mode) == 0o710
    assert secret_file.parent.stat().st_gid == os.getgid()
    assert stat.S_IMODE(managed_root.stat().st_mode) == 0o710
    host = load_config(tmp_path / "config.json").tools.mcp_docker.configurations["pblabs-percival-agentmail"]
    assert host.env["AGENTMAIL_API_KEY_FILE"].value == "/app/.secrets/agentmail_api_key"
    assert host.app_mounts[0].read_only is True
    assert host.app_mounts[0].source == str(secret_file)


def test_secret_delivery_refuses_an_unprovisioned_broker_group(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    managed_root = tmp_path / "managed-secrets"
    monkeypatch.setenv("PERCIVAL_MANAGED_SECRET_ROOT", str(managed_root))
    monkeypatch.setenv("PERCIVAL_MANAGED_SECRET_PATH", str(managed_root))
    monkeypatch.delenv("PERCIVAL_BROKER_TOKEN_GID", raising=False)
    domain = _service(tmp_path)
    registered = _register(domain)
    with pytest.raises(DomainError, match="not provisioned"):
        domain.store_official_secret(
            server_id="pblabs-percival-agentmail", field="agentmail_api_key", value="synthetic",
            expected_revision=registered["revision"], expected_server_revision=0,
            expected_confirmation=(
                f"secret:pblabs-percival-agentmail:agentmail_api_key@{registered['revision']}"
            ),
        )
    assert not managed_root.exists()
    section = load_config(tmp_path / "config.json").tools.mcp_docker
    assert section.configurations["pblabs-percival-agentmail"].app_mounts == []


def test_pin_replacement_deactivates_and_recovers_without_spawn(tmp_path: Path) -> None:
    client = OfficialBroker()
    client.registered.add(NOTES_ID)
    domain = _service(tmp_path, client)
    registered = _register(domain)
    config = load_config(tmp_path / "config.json")
    config.tools.mcp_docker.servers[NOTES_ID].source.reference = OTHER_PIN
    save_config(config, tmp_path / "config.json")
    replaced = _register(domain, registered["revision"], registered["installationId"])
    assert {"serverId": NOTES_ID, "change": "image-replacement"} in replaced["changes"]
    assert all(call[0] not in {"install", "probe", "activate"} for call in client.calls)
    assert any(call[0] == "deactivate" and call[1] == NOTES_ID for call in client.calls)
    saved = load_config(tmp_path / "config.json").tools.mcp_docker.servers[NOTES_ID]
    assert saved.source.reference == local_digest(NOTES.acquisition)
    assert saved.active is False

    config = load_config(tmp_path / "config.json")
    config.tools.mcp_docker.servers[NOTES_ID].source.reference = OTHER_PIN
    save_config(config, tmp_path / "config.json")
    client.fail_update = True
    with pytest.raises(BrokerUnavailableError):
        _register(domain, replaced["revision"], registered["installationId"])
    assert load_config(tmp_path / "config.json").tools.mcp_docker.servers[NOTES_ID].source.reference == OTHER_PIN


def test_verify_local_does_not_pull(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    reference = NOTES.acquisition
    policy = tmp_path / "policy.json"
    policy.write_text(json.dumps({
        "schema_version": 1,
        "allowed_repositories": [NOTES.repository],
        "allowed_platforms": ["linux/amd64"],
    }))
    os.chmod(policy, 0o444)
    monkeypatch.setenv("PERCIVAL_BROKER_POLICY_FILE", str(policy))
    calls: list[tuple[str, ...]] = []

    def docker(*args: str, timeout: int = 35) -> str:
        calls.append(args)
        if "RepoDigests" in args[3]:
            return "sha256:" + "d" * 64 + "|" + local_digest(reference) + "|"
        return "sha256:" + "d" * 64 + "|linux/amd64"

    monkeypatch.setattr(broker, "docker", docker)
    verified = broker._verify_local(reference, "linux/amd64")
    assert verified["pulled"] == "false"
    assert all(call[0] != "pull" for call in calls)

    os.chmod(policy, 0o644)
    policy.write_text(json.dumps({
        "schema_version": 1, "allowed_repositories": [], "allowed_platforms": ["linux/amd64"],
    }))
    os.chmod(policy, 0o444)
    monkeypatch.setattr(broker, "docker", lambda *_args, **_kwargs: (_ for _ in ()).throw(AssertionError("pulled")))
    with pytest.raises(broker.BrokerError, match="policy"):
        broker._verify_local(reference, "linux/amd64")


def test_verify_local_accepts_docker_hub_digest_without_registry_prefix(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    reference = NOTES.acquisition
    policy = tmp_path / "policy.json"
    policy.write_text(json.dumps({
        "schema_version": 1,
        "allowed_repositories": [NOTES.repository],
        "allowed_platforms": ["linux/amd64"],
    }))
    os.chmod(policy, 0o444)
    monkeypatch.setenv("PERCIVAL_BROKER_POLICY_FILE", str(policy))
    short = local_digest(reference).removeprefix("docker.io/")

    def docker(*args: str, timeout: int = 35) -> str:
        if "RepoDigests" in args[3]:
            return "sha256:" + "d" * 64 + "|" + short + "|"
        return "sha256:" + "d" * 64 + "|linux/amd64"

    monkeypatch.setattr(broker, "docker", docker)
    verified = broker._verify_local(reference, "linux/amd64")
    assert verified["repositoryDigest"] == local_digest(reference)
    assert verified["pulled"] == "false"


def test_shutdown_observes_exit_before_claiming_grace(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[str] = []
    running = {"value": True, "code": None}

    def docker(*_args: str, timeout: int = 35) -> str:
        calls.append(_args[0])
        if _args[0] == "kill":
            running["value"] = False
            running["code"] = 137
        return ""

    monkeypatch.setattr(broker, "docker", docker)
    monkeypatch.setattr(broker, "_call_in_progress", lambda _server: True)
    monkeypatch.setattr(broker, "_exit_observation", lambda _server: (running["value"], running["code"]))
    forced = broker.observe_shutdown(NOTES_ID)
    assert forced["duringCall"] is True
    assert forced["signal"] == "SIGKILL"
    assert forced["graceful"] is False
    assert calls == ["stop", "kill"]

    calls.clear()
    running["value"] = True

    def stopping(*_args: str, timeout: int = 35) -> str:
        calls.append(_args[0])
        if _args[0] == "stop":
            running["value"] = False
            running["code"] = 143
        return ""

    monkeypatch.setattr(broker, "docker", stopping)
    eof_timeouts: list[int] = []

    def close_stdin(_server_id: str, eof_timeout: int) -> None:
        calls.append("EOF")
        eof_timeouts.append(eof_timeout)
        running.update(value=False, code=0)

    monkeypatch.setattr(broker, "_send_stdin_eof", close_stdin)
    graceful = broker.observe_shutdown("pblabs-percival-khan-calendar")
    assert calls == ["EOF"]
    assert eof_timeouts == [15]
    assert graceful["signal"] == "EOF"
    assert graceful["graceful"] is True
    assert graceful["observed"] is True


def test_managed_secret_bind_is_refused_to_another_app(tmp_path: Path) -> None:
    source = "/srv/secrets/pblabs-percival-agentmail/agentmail_api_key"
    mirror = tmp_path / "srv/secrets/pblabs-percival-agentmail/agentmail_api_key"
    mirror.parent.mkdir(parents=True)
    mirror.write_text("synthetic")
    mirror.chmod(0o444)
    mount = DockerAppMount(
        source=source, target="/app/.secrets/agentmail_api_key", read_only=True, kind="secret",
    )
    authorize_official_secrets(
        "pblabs-percival-agentmail", [mount], host_root=tmp_path, secret_root="/srv/secrets",
    )
    foreign = DockerAppMount(
        source=source, target="/app/.secrets/inference_api_key", read_only=True, kind="secret",
    )
    with pytest.raises(ValueError, match="authenticated"):
        authorize_official_secrets(
            "pblabs-percival-deep-research", [foreign], host_root=tmp_path, secret_root="/srv/secrets",
        )
    mirror.chmod(0o644)
    with pytest.raises(ValueError, match="not writable"):
        authorize_official_secrets(
            "pblabs-percival-agentmail", [mount], host_root=tmp_path, secret_root="/srv/secrets",
        )
    operator = DockerAppMount(
        source="/home/operator/key", target="/app/.secrets/agentmail_api_key", read_only=True, kind="secret",
    )
    authorize_official_secrets(
        "pblabs-percival-agentmail", [operator], host_root=tmp_path, secret_root="/srv/secrets",
    )


def test_deep_research_accepts_only_declared_endpoint_and_retriever(tmp_path: Path) -> None:
    client = OfficialBroker()
    domain = _service(tmp_path, client)
    registered = _register(domain)
    server_id = "pblabs-percival-deep-research"
    with pytest.raises(DomainError, match="official profile"):
        domain.configure_official(
            server_id=server_id, expected_revision=registered["revision"],
            expected_server_revision=0, expected_confirmation=server_id,
            environment={"UNDECLARED": "value"},
        )
    configured = domain.configure_official(
        server_id=server_id, expected_revision=registered["revision"],
        expected_server_revision=0, expected_confirmation=server_id,
        environment={
            "INFERENCE_BASE_URL": "http://172.17.0.2:8765/v1",
            "RETRIEVER": "searx",
            "SEARX_URL": "http://172.17.0.2:8765",
            "PERCIVAL_RESEARCH_TIMEOUT_S": "12",
        },
    )
    assert configured["server"] == server_id
    host = load_config(tmp_path / "config.json").tools.mcp_docker.configurations[server_id]
    assert host.env["INFERENCE_BASE_URL"].value == "http://172.17.0.2:8765/v1"
    assert host.env["RETRIEVER"].value == "searx"
    assert host.env["SEARX_URL"].value == "http://172.17.0.2:8765"
    assert host.env["PERCIVAL_RESEARCH_TIMEOUT_S"].value == "12"
    # The declared default stays in place; the endpoint is optional.
    assert host.env["INFERENCE_LLM"].value == "openai:gpt-4o-mini"
    assert host.network == "bridge"


def test_exclude_restore_preserves_official_lifecycle(tmp_path: Path) -> None:
    domain = _service(tmp_path)
    registered = _register(domain)
    excluded = domain.act("exclude", {
        "server_id": NOTES_ID, "expected_revision": registered["revision"],
        "expected_server_revision": 0, "expected_confirmation": NOTES_ID,
    })
    section = load_config(tmp_path / "config.json").tools.mcp_docker
    assert NOTES_ID not in section.servers
    assert NOTES_ID not in section.official_lifecycle
    domain.restore_backup(Path(excluded["backup"]), excluded["revision"], NOTES_ID)
    section = load_config(tmp_path / "config.json").tools.mcp_docker
    assert NOTES_ID in section.servers
    assert section.official_lifecycle[NOTES_ID].intent == "unset"
