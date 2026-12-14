"""Create one project directory under the configured root and select it."""

from __future__ import annotations

import os
import stat
from pathlib import Path
from typing import Any, cast

from nanobot.security.workspace_access import (
    WORKSPACE_SCOPE_METADATA_KEY,
    WorkspaceScope,
    workspace_scope_revision,
)

_MAX_NAME_LENGTH = 64
_RESERVED_WINDOWS = frozenset(
    {
        "CON",
        "PRN",
        "AUX",
        "NUL",
        *(f"COM{index}" for index in range(1, 10)),
        *(f"LPT{index}" for index in range(1, 10)),
    }
)
_FORBIDDEN_CHARS = frozenset('<>:"|?*')


class ProjectCreateError(Exception):
    """A project name or directory operation was refused."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


def validate_project_name(value: object) -> str:
    """Accept one directory component that is safe on the supported hosts."""
    if not isinstance(value, str):
        raise ProjectCreateError("project name must be a string")
    if value == "" or value != value.strip():
        raise ProjectCreateError(
            "project name must be a non-empty name without leading or trailing whitespace"
        )
    if len(value) > _MAX_NAME_LENGTH:
        raise ProjectCreateError(
            f"project name must be at most {_MAX_NAME_LENGTH} characters"
        )
    if any(ord(char) < 32 for char in value):
        raise ProjectCreateError("project name contains unsupported control characters")
    if "/" in value or "\\" in value or value in {".", ".."}:
        raise ProjectCreateError(
            "project name must be a single directory name, without a path or traversal"
        )
    if any(char in _FORBIDDEN_CHARS for char in value) or value.endswith("."):
        raise ProjectCreateError(
            "project name contains characters that are invalid on a supported host"
        )
    stem = value.split(".", 1)[0].upper()
    if stem in _RESERVED_WINDOWS:
        raise ProjectCreateError(
            "project name is reserved on a supported host; choose another name"
        )
    return value


def create_project_directory(root: Path, name: str) -> Path:
    """Create ``root/name`` or raise without changing an existing occupant.

    The parent directory is opened first. A later replacement of that path
    does not retarget the new directory, and a child that is no longer inside
    the opened root is removed when it is the directory just created.
    """
    created: Path | None = None
    directory = _open_directory(root)
    try:
        try:
            os.mkdir(name, dir_fd=directory)
        except FileExistsError as exc:
            raise ProjectCreateError(
                f"'{name}' already exists in the project root. "
                "Open that project or choose another name. Nothing was changed."
            ) from exc
        except OSError as exc:
            raise ProjectCreateError(
                f"could not create project '{name}' in {root}: {exc.strerror or exc}"
            ) from exc
        try:
            _assert_child_remains(directory, root, name)
            created = (root / name).resolve(strict=False)
            if created.parent != root.resolve(strict=False):
                raise ProjectCreateError(
                    f"created project '{name}' is outside the project root"
                )
        except ProjectCreateError:
            _remove_created(directory, name)
            raise
    finally:
        os.close(directory)
    if created is None:
        raise ProjectCreateError(f"could not create project '{name}' in {root}")
    return created


def record_selected_project(session: object, scope: WorkspaceScope) -> WorkspaceScope:
    """Store ``scope`` at the next revision so an older selection cannot replace it."""
    metadata = getattr(session, "metadata", None)
    if not isinstance(metadata, dict):
        return scope
    metadata_dict = cast(dict[str, Any], metadata)
    current = metadata_dict.get(WORKSPACE_SCOPE_METADATA_KEY)
    selected = WorkspaceScope(
        project_path=scope.project_path,
        access_mode=scope.access_mode,
        restrict_to_workspace=scope.restrict_to_workspace,
        sandbox_status=scope.sandbox_status,
        source_channel=scope.source_channel,
        revision=workspace_scope_revision(current) + 1,
    )
    metadata_dict[WORKSPACE_SCOPE_METADATA_KEY] = selected.metadata()
    return selected


def _open_directory(root: Path) -> int:
    flags = os.O_RDONLY
    if hasattr(os, "O_DIRECTORY"):
        flags |= os.O_DIRECTORY
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    try:
        return os.open(root, flags)
    except OSError as exc:
        raise ProjectCreateError(
            f"project root is not an accessible directory: {root}"
        ) from exc


def _assert_child_remains(directory: int, root: Path, name: str) -> None:
    opened = os.fstat(directory)
    try:
        current = os.lstat(root)
        child = os.lstat(name, dir_fd=directory)
    except OSError as exc:
        raise ProjectCreateError(
            f"project root changed while creating '{name}'"
        ) from exc
    if (
        not stat.S_ISDIR(current.st_mode)
        or current.st_dev != opened.st_dev
        or current.st_ino != opened.st_ino
        or not stat.S_ISDIR(child.st_mode)
        or stat.S_ISLNK(child.st_mode)
    ):
        raise ProjectCreateError(
            f"project root changed while creating '{name}'"
        )


def _remove_created(directory: int, name: str) -> None:
    try:
        child = os.lstat(name, dir_fd=directory)
    except OSError:
        return
    if stat.S_ISDIR(child.st_mode) and not stat.S_ISLNK(child.st_mode):
        try:
            os.rmdir(name, dir_fd=directory)
        except OSError:
            return
