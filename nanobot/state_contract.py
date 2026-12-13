"""The state contract this image publishes for the instance state directory.

The installer asks a target image for this contract before it swaps one image
for another, and decides from it whether the swap is safe for the data on
disk. The contract is pure data: reading it never touches the state
directory, never reads the configuration and never creates a directory.

The sub-schema versions below mirror the versions the product writes on disk.
``tests/test_state_contract.py`` asserts each one against the module that owns
it, so a change in a schema version cannot drift from this declaration.
"""

from __future__ import annotations

from typing import TypedDict

CONTRACT_ID = "pblabs-state-contract/v1"

#: Version of the state directory layout as a whole. A target image that
#: declares a higher ``state_schema`` may migrate data on first start; a
#: lower one cannot read what this image wrote.
STATE_SCHEMA_VERSION = 1


class SchemaEntry(TypedDict):
    """One named on-disk schema, with the versions this image reads and writes."""

    name: str
    area: str
    reads: list[int]
    writes: list[int]


#: Durable areas of the state directory. A backup carries all of them.
DURABLE_AREAS: tuple[str, ...] = (
    "config.json",
    "auth",
    "sessions",
    "workspace",
    "webui",
    "cron",
    "cli-apps",
    "media",
    "history",
    "llm_usage.sqlite3",
)

#: Paths a backup does not carry: caches, process state, logs and advisory
#: lock files. A restored ``run/gateway.json`` would claim a gateway that is
#: not running, and a stale lock file would outlive the process that held it.
VOLATILE_PATHS: tuple[str, ...] = (
    "cache",
    "run",
    "logs",
    "*.lock",
)

SCHEMAS: tuple[SchemaEntry, ...] = (
    {
        "name": "config",
        "area": "config.json",
        "reads": [1],
        "writes": [1],
    },
    {
        "name": "auth-verifier",
        "area": "auth",
        "reads": [1],
        "writes": [1],
    },
    {
        "name": "session-store",
        "area": "sessions",
        "reads": [1],
        "writes": [1],
    },
    {
        "name": "session-checkpoint",
        "area": "sessions",
        "reads": [1],
        "writes": [1],
    },
    {
        "name": "webui-transcript",
        "area": "webui",
        "reads": [3],
        "writes": [3],
    },
    {
        "name": "webui-session-index",
        "area": "webui",
        "reads": [8],
        "writes": [8],
    },
    {
        "name": "webui-sidebar-state",
        "area": "webui",
        "reads": [1],
        "writes": [1],
    },
    {
        "name": "webui-workspaces",
        "area": "webui",
        "reads": [1],
        "writes": [1],
    },
    {
        "name": "llm-usage",
        "area": "llm_usage.sqlite3",
        "reads": [1],
        "writes": [1],
    },
    {
        "name": "cron",
        "area": "cron",
        "reads": [1],
        "writes": [1],
    },
    {
        "name": "triggers",
        "area": "workspace",
        "reads": [1],
        "writes": [1],
    },
    {
        "name": "cli-apps",
        "area": "cli-apps",
        "reads": [1],
        "writes": [1],
    },
    {
        # Schema 1 is the historical serialized shape; schema 2 is only
        # written by an explicit, backed-up migration, so this image reads
        # both and writes 2.
        "name": "mcp-docker-config",
        "area": "config.json",
        "reads": [1, 2],
        "writes": [2],
    },
)


def contract_payload(product_version: str) -> dict[str, object]:
    """Return the contract as a JSON-serializable mapping.

    ``product_version`` is passed in so this module stays free of imports
    that could read the state directory or the configuration.
    """
    return {
        "contract": CONTRACT_ID,
        "product_version": product_version,
        "state_schema": STATE_SCHEMA_VERSION,
        "schemas": [dict(entry) for entry in SCHEMAS],
        "durable_areas": list(DURABLE_AREAS),
        "volatile_paths": list(VOLATILE_PATHS),
    }


__all__ = [
    "CONTRACT_ID",
    "DURABLE_AREAS",
    "SCHEMAS",
    "STATE_SCHEMA_VERSION",
    "VOLATILE_PATHS",
    "SchemaEntry",
    "contract_payload",
]
