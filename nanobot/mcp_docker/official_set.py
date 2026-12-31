"""Official bundled MCP release accepted by the manager.

The installer delivers a composition. This module is the only set the manager
accepts for that operation. Pins are the phase-1 record, not catalog metadata.
A manifest cannot add an ID, change a digest or widen a secret destination.
"""

from __future__ import annotations

import hashlib
import json
import os
import stat
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from nanobot.mcp_docker.contracts import DockerAppMount, DockerEnvValue, DockerHostConfig

RELEASE_ID = "2026-12-31.plan18"
PLATFORM = "linux/amd64"
MANAGED_SECRET_ROOT_ENV = "PERCIVAL_MANAGED_SECRET_ROOT"
MANAGED_SECRET_PATH_ENV = "PERCIVAL_MANAGED_SECRET_PATH"
BROKER_TOKEN_GID_ENV = "PERCIVAL_BROKER_TOKEN_GID"
SECRET_MODE = 0o444
# The broker inspects a managed secret as its own UID, through the read-only
# host inventory. Owner-only directories would make that inspection impossible,
# so the directory is traversable by the dedicated broker group and by nobody
# else. The file itself stays world-readable inside a directory only the
# gateway owner and that group can traverse.
SECRET_DIR_MODE = 0o710

_LABELS = {
    "awaiting-configuration": "Aguardando configuração",
    "ready": "Pronto",
    "disabled": "Desativado",
    "problem": "Com problema",
}


@dataclass(frozen=True)
class OfficialSecret:
    """One declared secret file. The manager stores a reference, not a grant."""

    field: str
    environment: str
    target: str


@dataclass(frozen=True)
class OfficialServer:
    server_id: str
    stable_id: str
    repository: str
    acquisition: str
    network: str
    user: str
    data_target: str | None
    data_requirement: str | None
    secrets: tuple[OfficialSecret, ...]
    plain_env: tuple[tuple[str, str], ...]
    probe_tool: str
    eof_first: bool
    optional_env: tuple[str, ...] = ()


def _pin(repository: str, tag: str, digest: str) -> str:
    return f"{repository}:{tag}@sha256:{digest}"


NOTES = OfficialServer(
    server_id="pblabs-percival-notes",
    stable_id="pblabs.percival-notes",
    repository="docker.io/pbeanlabs/percival-notes-mcp",
    acquisition=_pin(
        "docker.io/pbeanlabs/percival-notes-mcp",
        "0.1.5",
        "ed0e0ff2b700254a0764b70e5b2519666417069b9e01de635d05cc1197ef624c",
    ),
    network="none",
    user="65532:65532",
    data_target="/vault",
    data_requirement="vault",
    secrets=(),
    plain_env=(),
    probe_tool="notes_get_status",
    eof_first=False,
)
KHAN = OfficialServer(
    server_id="pblabs-percival-khan-calendar",
    stable_id="pblabs.percival-khan-calendar",
    repository="docker.io/pbeanlabs/percival-khan-calendar",
    acquisition=_pin(
        "docker.io/pbeanlabs/percival-khan-calendar",
        "0.4.4",
        "7c6c90840714698bba2efd945c9770b41bc0c45d920fdf50ca991dc74fb1607e",
    ),
    network="none",
    user="1000:1000",
    data_target="/data",
    data_requirement="calendar-data",
    secrets=(),
    plain_env=(
        ("KHAN_WORKSPACE_DIR", "/data"),
        ("KHAN_ENABLE_LOCK", "true"),
        ("KHAN_DEFAULT_CALENDAR", "nanobot"),
        ("KHAN_TIMEZONE", "America/Sao_Paulo"),
    ),
    probe_tool="khan_get_status",
    eof_first=True,
)
AGENTMAIL = OfficialServer(
    server_id="pblabs-percival-agentmail",
    stable_id="pblabs.percival-agentmail",
    repository="docker.io/pbeanlabs/percival-agentmail-mcp",
    acquisition=_pin(
        "docker.io/pbeanlabs/percival-agentmail-mcp",
        "0.5.1",
        "addc49e7fd7b7e00937f7cccd49af2fa4d98aaa868337b8b1409b93b3d65c934",
    ),
    network="bridge",
    user="1000:1000",
    data_target=None,
    data_requirement=None,
    secrets=(
        OfficialSecret("agentmail_api_key", "AGENTMAIL_API_KEY_FILE", "/app/.secrets/agentmail_api_key"),
        OfficialSecret("agentmail_inbox_id", "AGENTMAIL_INBOX_ID_FILE", "/app/.secrets/agentmail_inbox_id"),
    ),
    plain_env=(),
    probe_tool="mail_get_status",
    eof_first=False,
)
DEEP_RESEARCH = OfficialServer(
    server_id="pblabs-percival-deep-research",
    stable_id="pblabs.percival-deep-research",
    repository="docker.io/pbeanlabs/percival-deep-research",
    acquisition=_pin(
        "docker.io/pbeanlabs/percival-deep-research",
        "3.1.2",
        "a5bc2bcbb1f8da32d16322d65a0f5541dd6a46672bd002aa0eed1b4c46af99cd",
    ),
    network="bridge",
    user="1000:1000",
    data_target=None,
    data_requirement=None,
    secrets=(OfficialSecret("inference_api_key", "INFERENCE_API_KEY_FILE", "/app/.secrets/inference_api_key"),),
    plain_env=(("INFERENCE_LLM", "openai:gpt-4o-mini"),),
    probe_tool="research_quick_search",
    eof_first=False,
    # The endpoint and the retriever are optional: the image defaults to the
    # public OpenAI endpoint and DuckDuckGo. A gateway or an isolated synthetic
    # service declares them here instead of widening the profile elsewhere.
    optional_env=(
        "INFERENCE_BASE_URL", "RETRIEVER", "SEARX_URL", "PERCIVAL_RESEARCH_TIMEOUT_S",
    ),
)

OFFICIAL_SERVERS: dict[str, OfficialServer] = {
    item.server_id: item for item in (NOTES, KHAN, AGENTMAIL, DEEP_RESEARCH)
}
EOF_FIRST = frozenset(item.server_id for item in OFFICIAL_SERVERS.values() if item.eof_first)


class OfficialSetError(ValueError):
    """The delivered composition is not the official release."""


def composition_document() -> dict[str, object]:
    return {
        "releaseId": RELEASE_ID,
        "platform": PLATFORM,
        "servers": [
            {
                "serverId": item.server_id,
                "stableId": item.stable_id,
                "acquisition": item.acquisition,
                "platform": PLATFORM,
            }
            for item in OFFICIAL_SERVERS.values()
        ],
    }


def local_digest(acquisition: str) -> str:
    """Docker RepoDigests omit the tag. Policy and spawn use that form."""
    repository, separator, digest = acquisition.partition("@")
    if not separator or not digest.startswith("sha256:"):
        raise OfficialSetError("official acquisition is not a digest pin")
    name = repository.rsplit(":", 1)[0]
    return f"{name}@{digest}"


def composition_sha256() -> str:
    raw = json.dumps(composition_document(), sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def migration_confirmation(revision: int) -> str:
    return f"official-migrate:{revision}:{composition_sha256()}"


def registration_confirmation(installation_id: str, revision: int) -> str:
    return f"official:{installation_id}@{revision}:{composition_sha256()}"


def validate_composition(value: object) -> None:
    """Accept only the exact official IDs and pins. Extra fields fail closed."""
    if value != composition_document():
        raise OfficialSetError("composition is not the official release")


def official_server(server_id: str) -> OfficialServer:
    try:
        return OFFICIAL_SERVERS[server_id]
    except KeyError as exc:
        raise OfficialSetError("server is not in the official release") from exc


def secret_for_field(server: OfficialServer, field: str) -> OfficialSecret:
    for item in server.secrets:
        if item.field == field:
            return item
    raise OfficialSetError("secret field is not allowed for this app")


def secret_for_target(server: OfficialServer, target: str) -> OfficialSecret | None:
    for item in server.secrets:
        if item.target == target:
            return item
    return None


def _inside(path: str, parent: str) -> bool:
    return path == parent or path.startswith(parent.rstrip("/") + "/")


def managed_secret_source(root: str, server_id: str, field: str) -> str:
    return f"{root.rstrip('/')}/{server_id}/{field}"


def authorize_official_secrets(
    server_id: str,
    mounts: list[DockerAppMount],
    *,
    host_root: Path,
    secret_root: str | None,
) -> None:
    """Allow only declared secret destinations, and only this app's managed files.

    A source under the managed root must be the individual file generated for
    this server and field. Another app, a directory, a symlink or a writable
    mode is refused. Operator files outside that root keep the existing
    read-only regular-file check.
    """
    official = OFFICIAL_SERVERS.get(server_id)
    declared = {item.target: item for item in official.secrets} if official else {}
    root = secret_root.rstrip("/") if secret_root else None
    for mount in mounts:
        if mount.kind != "secret":
            continue
        if not mount.read_only:
            raise ValueError("secret bind must be read-only")
        if official is not None and mount.target not in declared:
            raise ValueError("secret bind is not a declared destination")
        if root and (_inside(mount.source, root) or mount.source == root):
            expected_field = declared.get(mount.target).field if mount.target in declared else None
            expected = (
                managed_secret_source(root, server_id, expected_field)
                if expected_field is not None else None
            )
            if expected is None or mount.source != expected:
                raise ValueError("managed secret bind is not authenticated for this app")
            _assert_secret_mode(host_root, mount.source)


def _assert_secret_mode(host_root: Path, source: str) -> None:
    relative = PurePosixPath(source).relative_to("/")
    candidate = host_root.joinpath(*relative.parts)
    try:
        info = candidate.lstat()
    except OSError as exc:
        raise ValueError("managed secret file cannot be inspected") from exc
    if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode):
        raise ValueError("managed secret must be a regular file")
    if stat.S_IMODE(info.st_mode) != SECRET_MODE:
        raise ValueError("managed secret must be readable by the app user and not writable")


def missing_requirements(server: OfficialServer, host: DockerHostConfig) -> list[str]:
    missing: list[str] = []
    if server.data_requirement and server.data_target:
        data = next((item for item in host.app_mounts if item.target == server.data_target), None)
        if data is None or data.kind != "data" or data.read_only or not data.source:
            missing.append(server.data_requirement)
    by_target = {item.target: item for item in host.app_mounts}
    for secret in server.secrets:
        mount = by_target.get(secret.target)
        env = host.env.get(secret.environment)
        if (
            mount is None or mount.kind != "secret" or not mount.read_only or not mount.source
            or env is None or env.kind != "plain" or env.value != secret.target
        ):
            missing.append(secret.field.replace("_", "-"))
    return missing


def project_lifecycle(
    *,
    server_id: str,
    active: bool,
    state: str,
    server_revision: int,
    intent: str,
    last_test: str,
    last_test_revision: int | None,
    problem_code: str | None,
    missing: list[str],
    docker_observation: str,
    shutdown: dict[str, object] | None = None,
) -> dict[str, object]:
    """Combine persisted intent with observation. Omit values, paths and secrets."""
    needs_retest = last_test == "passed" and last_test_revision != server_revision
    observed_failure = (
        active and state == "running"
        and docker_observation in {"container-missing", "image-missing", "stopped"}
    )
    if intent == "disabled":
        status = "disabled"
    elif missing or last_test != "passed" or needs_retest or intent != "enabled":
        status = "problem" if last_test == "failed" or problem_code else "awaiting-configuration"
    elif observed_failure:
        status = "problem"
    else:
        status = "ready"
    if status == "ready" and observed_failure:
        status = "problem"
    projection: dict[str, object] = {
        "serverId": server_id,
        "status": status,
        "label": _LABELS[status],
        "intent": intent,
        "lastTest": last_test,
        "lastTestRevision": last_test_revision,
        "needsRetest": needs_retest,
        "missing": missing,
        "problemCode": problem_code if status == "problem" else None,
        "observationUnavailable": docker_observation == "unknown",
    }
    if shutdown:
        projection["shutdown"] = {
            "observed": shutdown.get("observed") is True,
            "graceful": shutdown.get("graceful") is True and shutdown.get("observed") is True,
            "duringCall": shutdown.get("duringCall") is True,
            "signal": shutdown.get("signal") if isinstance(shutdown.get("signal"), str) else None,
        }
    return projection


def host_for_registration(server: OfficialServer) -> DockerHostConfig:
    """Register without app data or secrets. The container is not started."""
    return DockerHostConfig(mounts=[], network=server.network, env={}, app_mounts=[])


def apply_data_source(server: OfficialServer, source: str) -> DockerHostConfig:
    if server.data_target is None:
        raise OfficialSetError("this app has no writable data bind")
    env = {
        name: DockerEnvValue(kind="plain", value=value)
        for name, value in server.plain_env
    }
    mount = DockerAppMount(source=source, target=server.data_target, read_only=False, kind="data")
    return DockerHostConfig(mounts=[], network=server.network, env=env, app_mounts=[mount])


def apply_secret_reference(
    server: OfficialServer, host: DockerHostConfig, field: str, source: str,
) -> DockerHostConfig:
    secret = secret_for_field(server, field)
    mounts = [item for item in host.app_mounts if item.target != secret.target]
    mounts.append(DockerAppMount(source=source, target=secret.target, read_only=True, kind="secret"))
    env = dict(host.env)
    env[secret.environment] = DockerEnvValue(kind="plain", value=secret.target)
    return host.model_copy(update={"mounts": [], "network": server.network, "env": env, "app_mounts": mounts})


def declared_env_names(server: OfficialServer) -> frozenset[str]:
    """Every environment variable the manager may set for this app."""
    return frozenset(name for name, _value in server.plain_env) | frozenset(server.optional_env)


def managed_secret_paths(server_id: str, field: str) -> tuple[Path, str]:
    """Return the file the manager writes and the host path the broker may bind.

    The managed root is a dedicated host directory, never the gateway state:
    the broker protects the state root as a control-plane path and refuses an
    app mount that reopens it. The gateway writes through its own bind of the
    same directory, so the two views stay one path.
    """
    host_root = os.environ.get(MANAGED_SECRET_ROOT_ENV, "").strip()
    local_root = os.environ.get(MANAGED_SECRET_PATH_ENV, "").strip()
    for value in (host_root, local_root):
        if not value.startswith("/") or ".." in value.split("/"):
            raise OfficialSetError("managed secret root is not provisioned")
    relative = PurePosixPath(server_id) / field
    return Path(local_root).joinpath(*relative.parts), str(PurePosixPath(host_root) / relative)


def provision_secret_directory(directory: Path) -> None:
    """Create one managed secret directory the broker can inspect.

    The broker runs as its own UID and reads the file through the host
    inventory, so the directory must be traversable by the dedicated broker
    group. A missing or unusable group fails closed instead of leaving a file
    the broker cannot authorize.
    """
    raw = os.environ.get(BROKER_TOKEN_GID_ENV, "").strip()
    try:
        gid = int(raw)
    except ValueError as exc:
        raise OfficialSetError("broker token group is not provisioned for secret delivery") from exc
    if gid < 1:
        raise OfficialSetError("broker token group is not provisioned for secret delivery")
    directory.mkdir(parents=True, exist_ok=True, mode=SECRET_DIR_MODE)
    os.chmod(directory, SECRET_DIR_MODE)
    try:
        os.chown(directory, -1, gid)
    except OSError as exc:
        raise OfficialSetError("gateway cannot grant the broker group access to managed secrets") from exc
    if directory.stat().st_gid != gid:
        raise OfficialSetError("broker group was not applied to the managed secret directory")
