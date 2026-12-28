"""Gateway project discovery: eligible directories, bounded listing, revalidation."""

from __future__ import annotations

import os
from collections.abc import Callable
from pathlib import Path

import pytest

from nanobot.config.project_root import ProjectRoot, resolve_project_root
from nanobot.config.schema import Config
from nanobot.security.workspace_access import WorkspaceScopeError
from nanobot.session.manager import SessionManager
from nanobot.webui.project_discovery import MAX_PROJECT_PAGE_SIZE
from nanobot.webui.workspaces import WebUIWorkspaceController


def _root_resolver(tmp_path: Path, root: Path | None) -> Callable[[], ProjectRoot]:
    defaults: dict[str, object] = {"workspace": str(tmp_path / "workspace")}
    if root is not None:
        defaults["projectRoot"] = str(root)
    config = Config(**{"agents": {"defaults": defaults}})
    config.bind_source_path(tmp_path / "state" / "config.json")
    return lambda: resolve_project_root(config)


def _controller(
    tmp_path: Path,
    root: Path | None,
    *,
    sessions: SessionManager | None = None,
) -> WebUIWorkspaceController:
    default = tmp_path / "workspace"
    default.mkdir(exist_ok=True)
    return WebUIWorkspaceController(
        session_manager=sessions,
        default_workspace=default,
        default_restrict_to_workspace=True,
        project_root=_root_resolver(tmp_path, root),
    )


def _choice(root: str | Path, name: str, *, access_mode: str = "restricted") -> dict[str, object]:
    return {
        "workspace_scope": {
            "project_path": str(Path(root) / name),
            "access_mode": access_mode,
            "discovery": {"root": str(root), "name": name},
        }
    }


def test_listing_returns_only_real_immediate_directories(tmp_path: Path) -> None:
    root = tmp_path / "Work"
    root.mkdir()
    (root / "alpha").mkdir()
    (root / "Beta").mkdir()
    (root / "alpha" / "nested").mkdir()
    (root / "notes.txt").write_text("x", encoding="utf-8")
    outside = tmp_path / "outside"
    outside.mkdir()
    os.symlink(outside, root / "linked")
    sessions = SessionManager(tmp_path / "sessions")

    payload = _controller(tmp_path, root, sessions=sessions).discover_projects()

    assert payload["status"] == "ok"
    assert payload["root"] == str(root.resolve())
    assert [item["name"] for item in payload["projects"]] == ["alpha", "Beta"]
    assert [item["path"] for item in payload["projects"]] == [
        str(root.resolve() / "alpha"),
        str(root.resolve() / "Beta"),
    ]
    assert payload["truncated"] is False
    assert payload["next_offset"] is None
    assert sessions.list_sessions() == []


def test_listing_is_bounded_and_pages(tmp_path: Path) -> None:
    root = tmp_path / "Work"
    root.mkdir()
    for index in range(5):
        (root / f"p{index}").mkdir()
    controller = _controller(tmp_path, root)

    first = controller.discover_projects(limit=2)
    second = controller.discover_projects(limit=2, offset=first["next_offset"])
    last = controller.discover_projects(limit=2, offset=4)
    clamped = controller.discover_projects(limit=MAX_PROJECT_PAGE_SIZE * 10)

    assert [item["name"] for item in first["projects"]] == ["p0", "p1"]
    assert first["total"] == 5
    assert first["truncated"] is True
    assert first["next_offset"] == 2
    assert [item["name"] for item in second["projects"]] == ["p2", "p3"]
    assert [item["name"] for item in last["projects"]] == ["p4"]
    assert last["truncated"] is False
    assert last["next_offset"] is None
    assert clamped["limit"] == MAX_PROJECT_PAGE_SIZE


def test_valid_root_without_projects_is_an_empty_listing(tmp_path: Path) -> None:
    root = tmp_path / "Work"
    root.mkdir()

    payload = _controller(tmp_path, root).discover_projects()

    assert payload["status"] == "ok"
    assert payload["projects"] == []
    assert payload["total"] == 0
    assert payload["truncated"] is False


def test_disabled_root_reports_no_projects_and_no_path(tmp_path: Path) -> None:
    payload = _controller(tmp_path, None).discover_projects()

    assert payload["status"] == "disabled"
    assert payload["root"] is None
    assert payload["projects"] == []


def test_missing_root_is_reported_as_missing(tmp_path: Path) -> None:
    payload = _controller(tmp_path, tmp_path / "absent").discover_projects()

    assert payload["status"] == "missing"
    assert payload["root"] is None
    assert payload["projects"] == []


def test_invalid_root_is_reported_without_a_path(tmp_path: Path) -> None:
    root = tmp_path / "not-a-directory"
    root.write_text("x", encoding="utf-8")

    payload = _controller(tmp_path, root).discover_projects()

    assert payload["status"] == "invalid"
    assert payload["root"] is None
    assert payload["projects"] == []
    assert payload["detail"]


def test_inaccessible_root_is_reported_as_inaccessible(tmp_path: Path) -> None:
    if os.geteuid() == 0:
        pytest.skip("the root user can read a mode 000 directory")
    root = tmp_path / "Work"
    root.mkdir()
    controller = _controller(tmp_path, root)
    root.chmod(0)
    try:
        payload = controller.discover_projects()
    finally:
        root.chmod(0o700)

    assert payload["status"] == "inaccessible"
    assert payload["root"] is None
    assert payload["projects"] == []


def test_discovery_choice_requires_selection_authorization_before_reading_the_root(
    tmp_path: Path,
) -> None:
    root = tmp_path / "Work"
    root.mkdir()
    (root / "alpha").mkdir()

    def fail() -> ProjectRoot:
        raise AssertionError("the root must not be read without selection authorization")

    default = tmp_path / "workspace"
    default.mkdir()
    controller = WebUIWorkspaceController(
        session_manager=None,
        default_workspace=default,
        default_restrict_to_workspace=True,
        project_root=fail,
    )

    with pytest.raises(WorkspaceScopeError) as rejected:
        controller.scope_for_new_chat(
            _choice(root.resolve(), "alpha"),
            can_change_project=False,
            can_use_full_access=False,
        )

    assert rejected.value.status == 403


def test_eligible_choice_keeps_the_requested_access_mode(tmp_path: Path) -> None:
    root = tmp_path / "Work"
    root.mkdir()
    (root / "alpha").mkdir()
    controller = _controller(tmp_path, root)

    scope = controller.scope_for_new_chat(
        _choice(root.resolve(), "alpha"),
        can_change_project=True,
        can_use_full_access=False,
    )

    assert scope.project_path == (root / "alpha").resolve()
    assert scope.access_mode == "restricted"


def test_full_access_policy_still_applies_to_a_discovered_choice(tmp_path: Path) -> None:
    root = tmp_path / "Work"
    root.mkdir()
    (root / "alpha").mkdir()
    controller = _controller(tmp_path, root)

    with pytest.raises(WorkspaceScopeError, match="full workspace access is unavailable"):
        controller.scope_for_new_chat(
            _choice(root.resolve(), "alpha", access_mode="full"),
            can_change_project=True,
            can_use_full_access=False,
        )


def test_folder_removed_between_listing_and_selection_is_rejected(tmp_path: Path) -> None:
    root = tmp_path / "Work"
    root.mkdir()
    (root / "alpha").mkdir()
    controller = _controller(tmp_path, root)
    listed = controller.discover_projects()
    (root / "alpha").rmdir()

    with pytest.raises(WorkspaceScopeError) as rejected:
        controller.scope_for_new_chat(
            _choice(listed["root"], "alpha"),
            can_change_project=True,
            can_use_full_access=True,
        )

    assert rejected.value.status == 409
    assert "reopen the project list" in rejected.value.message


def test_folder_replaced_by_a_link_is_rejected(tmp_path: Path) -> None:
    root = tmp_path / "Work"
    root.mkdir()
    (root / "alpha").mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    controller = _controller(tmp_path, root)
    listed = controller.discover_projects()
    (root / "alpha").rmdir()
    os.symlink(outside, root / "alpha")

    with pytest.raises(WorkspaceScopeError) as rejected:
        controller.scope_for_new_chat(
            _choice(listed["root"], "alpha"),
            can_change_project=True,
            can_use_full_access=True,
        )

    assert rejected.value.status == 409


def test_changed_root_invalidates_the_listed_choice(tmp_path: Path) -> None:
    first = tmp_path / "Work"
    first.mkdir()
    (first / "alpha").mkdir()
    second = tmp_path / "Other"
    second.mkdir()
    (second / "alpha").mkdir()
    configs = [_config_for(tmp_path, first), _config_for(tmp_path, second)]
    current = [0]
    default = tmp_path / "workspace"
    default.mkdir()
    controller = WebUIWorkspaceController(
        session_manager=None,
        default_workspace=default,
        default_restrict_to_workspace=True,
        project_root=lambda: resolve_project_root(configs[current[0]]),
    )
    listed = controller.discover_projects()
    current[0] = 1

    with pytest.raises(WorkspaceScopeError, match="project root changed"):
        controller.scope_for_new_chat(
            _choice(listed["root"], "alpha"),
            can_change_project=True,
            can_use_full_access=True,
        )


@pytest.mark.parametrize("name", ["..", "../outside", "alpha/nested", "alpha\\nested", "alpha\x00"])
def test_discovery_name_cannot_leave_the_listed_root(tmp_path: Path, name: str) -> None:
    root = tmp_path / "Work"
    root.mkdir()
    (root / "alpha").mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    sessions = SessionManager(tmp_path / "sessions")
    controller = _controller(tmp_path, root, sessions=sessions)

    with pytest.raises(WorkspaceScopeError) as rejected:
        controller.scope_for_new_chat(
            {
                "workspace_scope": {
                    "project_path": str(outside),
                    "access_mode": "restricted",
                    "discovery": {"root": str(root.resolve()), "name": name},
                }
            },
            can_change_project=True,
            can_use_full_access=True,
        )

    assert rejected.value.status == 400
    assert sessions.list_sessions() == []


def test_marker_path_must_match_the_listed_child(tmp_path: Path) -> None:
    root = tmp_path / "Work"
    root.mkdir()
    (root / "alpha").mkdir()
    (root / "beta").mkdir()
    controller = _controller(tmp_path, root)
    envelope = {
        "workspace_scope": {
            "project_path": str(root / "beta"),
            "access_mode": "restricted",
            "discovery": {"root": str(root.resolve()), "name": "alpha"},
        }
    }

    with pytest.raises(WorkspaceScopeError) as rejected:
        controller.scope_for_new_chat(
            envelope,
            can_change_project=True,
            can_use_full_access=True,
        )

    assert rejected.value.status == 400


def test_staged_choice_is_revalidated_before_the_first_message(tmp_path: Path) -> None:
    root = tmp_path / "Work"
    root.mkdir()
    (root / "alpha").mkdir()
    sessions = SessionManager(tmp_path / "sessions")
    controller = _controller(tmp_path, root, sessions=sessions)
    listed = controller.discover_projects()
    scope = controller.scope_for_new_chat(
        _choice(listed["root"], "alpha"),
        can_change_project=True,
        can_use_full_access=True,
        chat_id="draft-chat",
    )
    controller.stage_scope("draft-chat", scope)
    (root / "alpha").rmdir()

    with pytest.raises(WorkspaceScopeError) as rejected:
        controller.scope_for_message(
            {},
            chat_id="draft-chat",
            chat_running=False,
            can_change_project=True,
            can_use_full_access=True,
        )

    assert rejected.value.status == 409
    assert sessions.list_sessions() == []


def test_bound_sessions_keep_the_current_contract(tmp_path: Path) -> None:
    root = tmp_path / "Work"
    root.mkdir()
    (root / "alpha").mkdir()
    sessions = SessionManager(tmp_path / "sessions")
    controller = _controller(tmp_path, root, sessions=sessions)
    scope = controller.scope_for_new_chat(
        _choice(root.resolve(), "alpha"),
        can_change_project=True,
        can_use_full_access=True,
        chat_id="bound-chat",
    )
    controller.stage_scope("bound-chat", scope)
    controller.persist_scope("bound-chat", scope)
    (root / "alpha").rmdir()

    resolved = controller.scope_for_message(
        {},
        chat_id="bound-chat",
        chat_running=False,
        can_change_project=True,
        can_use_full_access=True,
    )

    assert resolved.project_path == (tmp_path / "workspace").resolve()


def _config_for(tmp_path: Path, root: Path) -> Config:
    config = Config(
        **{
            "agents": {
                "defaults": {
                    "workspace": str(tmp_path / "workspace"),
                    "projectRoot": str(root),
                }
            }
        }
    )
    config.bind_source_path(tmp_path / "state" / "config.json")
    return config
