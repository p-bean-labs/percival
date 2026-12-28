"""Discover eligible project directories under the effective gateway project root.

The listing is a read-only view of the root's immediate children. It creates no
project record, reads no file content and never leaves the root: entries are
classified from ``DirEntry`` metadata, symlinks are excluded before any path is
resolved, and only directory names are returned.

A choice that came from this listing carries the root it was listed from and
the child name. The gateway revalidates that pair before it normalizes the path
into a workspace scope, so a root that changed or a folder that was removed or
replaced by a link fails with an actionable error instead of silently
selecting another scope.
"""

from __future__ import annotations

import os
import stat
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

from nanobot.config.project_root import ProjectRoot
from nanobot.security.workspace_access import WorkspaceScopeError

PROJECT_DISCOVERY_SCHEMA_VERSION = 1
DISCOVERY_MARKER_KEY = "discovery"
DEFAULT_PROJECT_PAGE_SIZE = 50
MAX_PROJECT_PAGE_SIZE = 200
MAX_SCANNED_ENTRIES = 5_000


@dataclass(frozen=True)
class DiscoveredChoice:
    """One list-originated selection: the listed root and the child name."""

    root: str
    name: str


def discovery_payload(
    *,
    status: str,
    detail: str | None,
    root: Path | None,
    projects: list[dict[str, str]],
    total: int,
    offset: int,
    limit: int,
    truncated: bool,
    next_offset: int | None,
) -> dict[str, Any]:
    """Build the bounded listing contract consumed by the project selector."""
    return {
        "schema_version": PROJECT_DISCOVERY_SCHEMA_VERSION,
        "status": status,
        "detail": detail,
        "root": str(root) if root is not None else None,
        "projects": projects,
        "total": total,
        "offset": offset,
        "limit": limit,
        "truncated": truncated,
        "next_offset": next_offset,
    }


def discover_projects(
    root: ProjectRoot,
    *,
    limit: int = DEFAULT_PROJECT_PAGE_SIZE,
    offset: int = 0,
) -> dict[str, Any]:
    """Return one bounded page of the root's eligible immediate directories.

    The caller must have authorized project selection before calling this: the
    payload carries the root path and the effective diagnostic.
    """
    page_size = min(max(limit, 1), MAX_PROJECT_PAGE_SIZE)
    start = max(offset, 0)
    if not root.available or root.path is None:
        return discovery_payload(
            status=root.status,
            detail=root.problem,
            root=None,
            projects=[],
            total=0,
            offset=start,
            limit=page_size,
            truncated=False,
            next_offset=None,
        )
    try:
        names, scan_truncated = _eligible_names(root.path)
    except OSError as exc:
        return discovery_payload(
            status="inaccessible",
            detail=f"project root cannot be listed: {exc.strerror or exc}",
            root=None,
            projects=[],
            total=0,
            offset=start,
            limit=page_size,
            truncated=False,
            next_offset=None,
        )
    page = names[start : start + page_size]
    consumed = start + len(page)
    remaining = len(names) - consumed
    return discovery_payload(
        status="ok",
        detail=None,
        root=root.path,
        projects=[{"name": name, "path": str(root.path / name)} for name in page],
        total=len(names),
        offset=start,
        limit=page_size,
        truncated=scan_truncated or remaining > 0,
        next_offset=consumed if remaining > 0 else None,
    )


def parse_discovery_choice(raw: object) -> DiscoveredChoice | None:
    """Read the optional list-originated marker from a workspace scope payload."""
    if not isinstance(raw, dict):
        return None
    marker = cast(dict[str, Any], raw).get(DISCOVERY_MARKER_KEY)
    if marker is None:
        return None
    if not isinstance(marker, dict):
        raise WorkspaceScopeError("workspace_scope.discovery must be an object")
    marker_data = cast(dict[str, Any], marker)
    listed_root = marker_data.get("root")
    name = marker_data.get("name")
    if not isinstance(listed_root, str) or not listed_root.strip():
        raise WorkspaceScopeError("workspace_scope.discovery requires the listed root")
    if not isinstance(name, str) or not name:
        raise WorkspaceScopeError("workspace_scope.discovery requires the project name")
    if name in {".", ".."} or any(char in name for char in ("/", "\\", "\0")):
        raise WorkspaceScopeError(
            "workspace_scope.discovery name must be a single directory name"
        )
    return DiscoveredChoice(root=listed_root, name=name)


def revalidate_choice(root: ProjectRoot, choice: DiscoveredChoice) -> Path:
    """Return the still-eligible child path, or raise an actionable error."""
    if not root.available or root.path is None:
        raise WorkspaceScopeError(
            "the project root is no longer available; reopen the project list",
            status=409,
        )
    if str(root.path) != choice.root:
        raise WorkspaceScopeError(
            "the project root changed; reopen the project list and select again",
            status=409,
        )
    return _eligible_child(root.path, choice.name)


def _eligible_names(root: Path) -> tuple[list[str], bool]:
    """Return sorted eligible child names and whether the scan hit its cap."""
    names: list[str] = []
    scanned = 0
    with os.scandir(root) as entries:
        for entry in entries:
            scanned += 1
            if scanned > MAX_SCANNED_ENTRIES:
                return _sorted_names(names), True
            if _is_eligible_directory(entry):
                names.append(entry.name)
    return _sorted_names(names), False


def _is_eligible_directory(entry: os.DirEntry[str]) -> bool:
    """Accept a real immediate directory and refuse links and unreadable entries."""
    try:
        if entry.is_symlink():
            return False
        return entry.is_dir(follow_symlinks=False)
    except OSError:
        return False


def _sorted_names(names: list[str]) -> list[str]:
    return sorted(names, key=lambda name: (name.casefold(), name))


def _eligible_child(root: Path, name: str) -> Path:
    """Confirm the child is still a real directory of the same root."""
    flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0)
    try:
        directory = os.open(root, flags)
    except OSError as exc:
        raise WorkspaceScopeError(
            "the project root is no longer an accessible directory; "
            "reopen the project list",
            status=409,
        ) from exc
    try:
        opened = os.fstat(directory)
        try:
            current = os.lstat(root)
            child = os.lstat(name, dir_fd=directory)
        except OSError as exc:
            raise WorkspaceScopeError(
                "the selected project folder no longer exists; reopen the project list",
                status=409,
            ) from exc
        if (
            not stat.S_ISDIR(current.st_mode)
            or current.st_dev != opened.st_dev
            or current.st_ino != opened.st_ino
        ):
            raise WorkspaceScopeError(
                "the project root changed; reopen the project list and select again",
                status=409,
            )
        if stat.S_ISLNK(child.st_mode) or not stat.S_ISDIR(child.st_mode):
            raise WorkspaceScopeError(
                "the selected project folder is no longer an eligible directory; "
                "reopen the project list",
                status=409,
            )
        return root / name
    finally:
        os.close(directory)
