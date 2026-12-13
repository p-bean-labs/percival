"""The state contract an image publishes for the instance state directory.

The installer reads this command from a target image before a swap. The
command answers from constants only: it never reads the state directory or
the configuration, and it never creates a directory.
"""

from __future__ import annotations

import json

import typer

from nanobot import __version__
from nanobot.state_contract import (
    CONTRACT_ID,
    SCHEMAS,
    STATE_SCHEMA_VERSION,
    contract_payload,
)

app = typer.Typer(help="Percival instance state contract")


@app.callback()
def state() -> None:
    """State contract commands.

    The callback keeps ``state`` a command group: without it, Typer collapses
    a single-command app and ``nanobot state contract`` stops working.
    """


@app.command("contract")
def contract(
    json_output: bool = typer.Option(False, "--json", help="Machine-readable result"),
) -> None:
    """Print the state contract this image publishes.

    ``--json`` prints one line with the contract id, the product version, the
    state schema version, the schemas this image reads and writes, the durable
    areas of the state directory and the volatile paths a backup does not
    carry. The exit code is 0.
    """
    if json_output:
        typer.echo(json.dumps(contract_payload(__version__), sort_keys=True))
        return
    typer.echo(f"contract={CONTRACT_ID} product_version={__version__}")
    typer.echo(f"state_schema={STATE_SCHEMA_VERSION}")
    for entry in SCHEMAS:
        reads = ",".join(str(version) for version in entry["reads"])
        writes = ",".join(str(version) for version in entry["writes"])
        typer.echo(f"schema={entry['name']} area={entry['area']} reads={reads} writes={writes}")


__all__ = ["app"]
