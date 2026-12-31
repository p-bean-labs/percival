"""Broker-owned runtime profile for managed MCP containers.

These controls are not catalog fields. A manifest cannot turn off the
read-only root, replace the private ``/tmp`` or raise the process ceiling.
Official deadlines are keyed by the internal ``server_id`` the installer
assigns. Any other server keeps the conservative defaults. Widening access
or raising a ceiling requires deployment policy, not a catalog edit.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

# Qualified distribution Engine. Other 29.x remain fixture-only.
DISTRIBUTION_ENGINE = "29.10.1"
# Docker CLI pinned in Dockerfile.mcp-broker. The gate still accepts 27.x and 29.x.
BROKER_DOCKER_CLIENT = "29.9.2"

PRIVATE_TMPFS_TARGET = "/tmp"
PRIVATE_TMPFS_SPEC = "rw,noexec,nosuid,nodev,size=64m"
DEFAULT_PIDS_LIMIT = 256
PIDS_LIMIT_ENV = "PERCIVAL_MCP_PIDS_LIMIT"
DEFAULT_STOP_TIMEOUT_S = 10
DEFAULT_STARTUP_TIMEOUT_S = 18
# Wrapper budget for one tool call, above the broker's own 150 s request
# deadline. Deep Research's documented runtime reaches 120 s (30 s queue plus a
# 90 s worker), so the wrapper must not cancel it first.
DEEP_RESEARCH_TOOL_TIMEOUT_S = 180
# The bundled id the installer assigns, plus the id an existing installation
# already uses for the same app.
DEEP_RESEARCH_IDS = frozenset({"pblabs-percival-deep-research", "deep-research"})


class RuntimeProfileError(ValueError):
    """The broker process ceiling is not a usable positive integer."""


@dataclass(frozen=True)
class OfficialRuntimeProfile:
    """Deadlines and identity for one official bundled server.

    ``startup_timeout_s`` is the ``initialize`` budget. ``stop_timeout_s`` is
    both the EOF window for an EOF-first app and the SIGTERM grace passed to
    ``docker stop --time``.
    """

    user: str
    startup_timeout_s: int
    stop_timeout_s: int


# Values are the phase-1 contract, not a new measurement. AgentMail's
# initialize budget is above the 92.53 s observed against an unresponsive
# provider. Notes and Khan stay inside the 18 s short-method default.
OFFICIAL_PROFILES: dict[str, OfficialRuntimeProfile] = {
    "pblabs-percival-notes": OfficialRuntimeProfile("65532:65532", 18, 15),
    "pblabs-percival-khan-calendar": OfficialRuntimeProfile("1000:1000", 18, 15),
    "pblabs-percival-agentmail": OfficialRuntimeProfile("1000:1000", 120, 10),
    "pblabs-percival-deep-research": OfficialRuntimeProfile("1000:1000", 18, 15),
}


def load_pids_limit(value: str | None = None) -> int:
    """Read the process ceiling from deployment policy.

    An absent value keeps the built-in ceiling. A non-positive or non-integer
    value is rejected instead of being clamped.
    """
    raw = value if value is not None else os.environ.get(PIDS_LIMIT_ENV, "")
    if not raw.strip():
        return DEFAULT_PIDS_LIMIT
    try:
        limit = int(raw)
    except ValueError as exc:
        raise RuntimeProfileError("broker process ceiling is not an integer") from exc
    if limit < 1:
        raise RuntimeProfileError("broker process ceiling must be positive")
    return limit


def official_profile(server_id: str) -> OfficialRuntimeProfile | None:
    return OFFICIAL_PROFILES.get(server_id)


def runtime_user(server_id: str) -> str | None:
    profile = official_profile(server_id)
    return None if profile is None else profile.user


def startup_timeout_s(server_id: str) -> int:
    profile = official_profile(server_id)
    return DEFAULT_STARTUP_TIMEOUT_S if profile is None else profile.startup_timeout_s


def stop_timeout_s(server_id: str) -> int:
    profile = official_profile(server_id)
    return DEFAULT_STOP_TIMEOUT_S if profile is None else profile.stop_timeout_s


def tool_timeout_s(server_id: str) -> int | None:
    """Return the wrapper budget for one tool call, or ``None`` for the default.

    The broker allows a 150 s ``tools/call``. A wrapper that cancels earlier
    turns a bounded broker deadline into a client-side failure, so the app that
    needs the whole budget declares it here instead of in the agent layer.
    """
    return DEEP_RESEARCH_TOOL_TIMEOUT_S if server_id in DEEP_RESEARCH_IDS else None
