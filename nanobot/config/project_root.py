"""Effective project root seen by the gateway."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from nanobot.config.schema import Config

ProjectRootStatus = Literal["available", "disabled", "missing", "invalid", "inaccessible"]


@dataclass(frozen=True)
class ProjectRoot:
    """A disabled root, a usable directory, or a configuration/access problem.

    Tool registration, the system prompt and destination resolution must all
    use this result. A later disappearance of the directory is an error of the
    operation that calls ``resolve_project_root`` again.

    ``status`` classifies the resolution so a caller can tell a disabled root
    from a missing, invalid or inaccessible one. ``available`` stays the
    authority for usability: a result built directly without a status carries
    the default and is never usable because it has no path.
    """

    path: Path | None = None
    problem: str | None = None
    status: ProjectRootStatus = "disabled"

    @property
    def available(self) -> bool:
        return self.path is not None and self.problem is None


def resolve_project_root(config: Config) -> ProjectRoot:
    """Validate the configured root against the filesystem the process sees."""
    configured = config.configured_project_root()
    if not configured:
        return ProjectRoot(status="disabled")
    candidate = Path(configured).expanduser().resolve(strict=False)
    if not candidate.exists():
        return ProjectRoot(
            problem=f"project root does not exist: {candidate}",
            status="missing",
        )
    if not candidate.is_dir():
        return ProjectRoot(
            problem=f"project root is not a directory: {candidate}",
            status="invalid",
        )
    if not _accessible(candidate):
        return ProjectRoot(
            problem=f"project root is not accessible to this process: {candidate}",
            status="inaccessible",
        )
    boundaries = _boundaries(config)
    for kind, boundary in boundaries:
        if _overlaps(candidate, boundary):
            return ProjectRoot(
                problem=f"project root overlaps the {kind} tree: {candidate}",
                status="invalid",
            )
    return ProjectRoot(path=candidate, status="available")


def _accessible(path: Path) -> bool:
    if not os.access(path, os.R_OK | os.W_OK | os.X_OK):
        return False
    try:
        next(path.iterdir(), None)
    except OSError:
        return False
    return True


def _boundaries(config: Config) -> list[tuple[str, Path]]:
    found = [("operational workspace", config.workspace_path)]
    state = config.runtime_data_dir
    if state is not None:
        found.append(("state", state))
    return found


def _overlaps(candidate: Path, boundary: Path) -> bool:
    left = candidate.resolve(strict=False)
    right = boundary.expanduser().resolve(strict=False)
    return left == right or left in right.parents or right in left.parents
