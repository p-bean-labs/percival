"""Readiness and filesystem capabilities for native OKF bundles."""

from __future__ import annotations

import os
import re
import stat
from pathlib import Path
from typing import Literal

from dulwich.refs import Ref, check_ref_format

from nanobot.agent.kg.roots import BundleKind
from nanobot.agent.kg.vendor.okf_bundle_core.paths import (
    ACQUIRED_KNOWLEDGE,
    COLLECTIVE_MEMORY,
    PathEscapeError,
)

LAYOUTS = {"cm": COLLECTIVE_MEMORY, "ak": ACQUIRED_KNOWLEDGE}
INIT_MARKER = ".percival-init-in-progress"
BundleProblem = Literal["absent", "incomplete", "inaccessible"]
BundleState = Literal["absent", "incomplete", "inaccessible", "ready", "disabled"]


class BundleReadinessError(Exception):
    def __init__(self, kind: BundleKind, root: Path, state: BundleProblem, detail: str):
        self.state: BundleProblem = state
        self.code = "bundle_uninitialized" if state == "absent" else f"bundle_{state}"
        guidance = {
            "absent": f"Confirm the workspace and run nanobot kg bundle init {kind} there.",
            "incomplete": "Inspect and back up the existing bundle before reconciling its layout.",
            "inaccessible": "Check the gateway user's access to the bundle and its mount.",
        }
        super().__init__(f"{self.code} ({kind} at {root}): {detail}. {guidance[state]}")


def check_no_symlink_components(root: Path, path: Path) -> None:
    """Reject redirection of a bundle operation, including internal symlinks."""
    try:
        parts = path.relative_to(root).parts
    except ValueError as exc:
        raise PathEscapeError(str(path)) from exc
    current = root
    for part in parts:
        if part == "..":
            raise PathEscapeError(str(path))
        current /= part
        if current.is_symlink():
            raise PathEscapeError(str(current))


def _require_access(path: Path, mode: int) -> None:
    effective_ids = os.access in os.supports_effective_ids
    if not os.access(path, mode, effective_ids=effective_ids):
        raise PermissionError(f"required access denied: {path}")


def _check_component(path: Path, *, directory: bool, write: bool, optional: bool = False) -> bool:
    try:
        mode = path.lstat().st_mode
    except FileNotFoundError:
        if optional:
            return False
        raise
    if stat.S_ISLNK(mode):
        raise PathEscapeError(str(path))
    if not (stat.S_ISDIR(mode) if directory else stat.S_ISREG(mode)):
        raise ValueError(f"expected {'a directory' if directory else 'a regular file'} at {path}")
    access = os.R_OK | (os.X_OK if directory else 0) | (os.W_OK if write else 0)
    _require_access(path, access)
    return True


def require_bundle(root: Path, kind: BundleKind, *, write: bool = False) -> None:
    """Require notes and a local Git layout after the caller has authorized the root."""
    layout = LAYOUTS[kind]
    try:
        if not _check_component(root, directory=True, write=write, optional=True):
            raise BundleReadinessError(kind, root, "absent", "bundle directory is missing")
        if _check_component(root / INIT_MARKER, directory=False, write=False, optional=True):
            raise ValueError("bundle initialization was interrupted or is in progress")
        _check_component(root / layout.notes_dir, directory=True, write=write)
        git = root / ".git"
        for directory in (git, git / "objects", git / "refs"):
            _check_component(directory, directory=True, write=write)
        head = git / "HEAD"
        _check_component(head, directory=False, write=False)
        with head.open("rb") as stream:
            ref = stream.read(1024).rstrip(b"\r\n")
        if not re.fullmatch(rb"[0-9a-f]{40}", ref) and not (
            ref.startswith(b"ref: refs/") and check_ref_format(Ref(ref[5:]))
        ):
            raise ValueError(f"invalid Git HEAD at {head}")
        if write:
            for name in (layout.lock_file, ".gitignore", "log.md"):
                _check_component(root / name, directory=False, write=True, optional=True)
    except (FileNotFoundError, NotADirectoryError, ValueError) as exc:
        raise BundleReadinessError(kind, root, "incomplete", str(exc)) from exc
    except OSError as exc:
        raise BundleReadinessError(kind, root, "inaccessible", str(exc)) from exc


def require_writable_directory(root: Path, kind: BundleKind, path: Path) -> None:
    """Check an operation's optional output directory or its nearest existing parent."""
    check_no_symlink_components(root, path)
    try:
        while not _check_component(path, directory=True, write=True, optional=path != root):
            path = path.parent
    except FileNotFoundError as exc:
        raise BundleReadinessError(kind, root, "absent", str(exc)) from exc
    except (NotADirectoryError, ValueError) as exc:
        raise BundleReadinessError(kind, root, "incomplete", str(exc)) from exc
    except OSError as exc:
        raise BundleReadinessError(kind, root, "inaccessible", str(exc)) from exc
