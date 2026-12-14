"""Project creation, scope handoff, and stale session selection."""

from __future__ import annotations

import asyncio
import os
import threading
from pathlib import Path

import pytest

from nanobot.agent.context import reflect_active_project
from nanobot.agent.hook import AgentHook, AgentHookContext
from nanobot.agent.projects import (
    ProjectCreateError,
    create_project_directory,
    validate_project_name,
)
from nanobot.agent.tools.base import Tool
from nanobot.agent.tools.create_project import CreateProjectTool
from nanobot.agent.tools.execution import execute_tool_calls
from nanobot.agent.tools.filesystem import WriteFileTool
from nanobot.agent.tools.registry import ToolRegistry
from nanobot.config.project_root import ProjectRoot
from nanobot.providers.base import ToolCallRequest
from nanobot.security.workspace_access import (
    WORKSPACE_SCOPE_METADATA_KEY,
    bind_workspace_scope,
    build_workspace_scope,
    current_workspace_scope,
    reset_workspace_scope,
    resolve_effective_workspace_scope,
)
from nanobot.session.manager import SessionManager


def test_project_name_rejects_paths_and_host_reserved_names() -> None:
    assert validate_project_name("orcamento") == "orcamento"
    for name in ("", " ", "a/b", r"a\b", "..", ".", "CON", "aux.txt", "n:ame", "fim."):
        with pytest.raises(ProjectCreateError):
            validate_project_name(name)
    with pytest.raises(ProjectCreateError):
        validate_project_name("x" * 65)


def test_create_is_atomic_and_preserves_occupants(tmp_path: Path) -> None:
    root = tmp_path / "Work"
    root.mkdir()
    (root / "arquivo").write_text("keep", encoding="utf-8")
    (root / "pasta").mkdir()
    (root / "link").symlink_to(root / "pasta")

    created = create_project_directory(root, "orcamento")
    assert created == (root / "orcamento").resolve()
    assert created.is_dir()

    for name in ("arquivo", "pasta", "link", "orcamento"):
        with pytest.raises(ProjectCreateError, match="already exists"):
            create_project_directory(root, name)
    assert (root / "arquivo").read_text(encoding="utf-8") == "keep"
    assert (root / "pasta").is_dir()
    assert (root / "link").is_symlink()


def test_only_one_racer_creates_the_directory(tmp_path: Path) -> None:
    root = tmp_path / "Work"
    root.mkdir()
    barrier = threading.Barrier(2)
    outcomes: list[str] = []

    def _race() -> None:
        barrier.wait()
        try:
            create_project_directory(root, "orcamento")
        except ProjectCreateError as exc:
            outcomes.append(exc.message)
        else:
            outcomes.append("created")

    threads = [threading.Thread(target=_race) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert outcomes.count("created") == 1
    assert any("already exists" in item for item in outcomes)
    assert (root / "orcamento").is_dir()


def test_replaced_root_does_not_select_or_keep_an_escaped_directory(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "Work"
    other = tmp_path / "other"
    root.mkdir()
    other.mkdir()
    real_mkdir = os.mkdir

    def _swap_after_create(name: str, mode: int = 0o777, *, dir_fd: int | None = None) -> None:
        real_mkdir(name, mode, dir_fd=dir_fd)
        moved = tmp_path / "Work.real"
        os.rename(root, moved)
        root.symlink_to(other, target_is_directory=True)

    monkeypatch.setattr(os, "mkdir", _swap_after_create)

    with pytest.raises(ProjectCreateError, match="changed"):
        create_project_directory(root, "orcamento")

    assert not (tmp_path / "Work.real" / "orcamento").exists()
    assert not (other / "orcamento").exists()
    assert root.is_symlink()


@pytest.mark.asyncio
async def test_creation_rebinds_scope_before_later_writes(tmp_path: Path) -> None:
    root = tmp_path / "Work"
    workspace = tmp_path / "workspace"
    root.mkdir()
    workspace.mkdir()
    seen: list[Path] = []

    class _WriteProbe(Tool):
        @property
        def name(self) -> str:
            return "write_file"

        @property
        def description(self) -> str:
            return "probe"

        @property
        def parameters(self) -> dict:
            return {"type": "object", "properties": {}}

        async def execute(self, **kwargs: object) -> str:
            scope = current_workspace_scope()
            assert scope is not None
            seen.append(scope.project_path)
            return "wrote"

    tool = CreateProjectTool(
        project_root=lambda: ProjectRoot(path=root.resolve()),
        session=None,
        sessions=None,
        persist=False,
    )
    registry = ToolRegistry()
    registry.register(tool)
    registry.register(_WriteProbe())
    initial = build_workspace_scope(workspace, "full", source_channel="websocket")
    token = bind_workspace_scope(initial)
    try:
        results, _events = await execute_tool_calls(
            registry,
            [
                ToolCallRequest(id="c1", name="create_project", arguments={"name": "orcamento"}),
                ToolCallRequest(id="w1", name="write_file", arguments={"path": "README.md"}),
            ],
            concurrent=True,
            external_lookup_counts={},
            workspace_violation_counts={},
            hook=AgentHook(),
            context=AgentHookContext(iteration=0, messages=[]),
        )
    finally:
        reset_workspace_scope(token)

    assert "Created project orcamento" in results[0]
    assert seen == [(root / "orcamento").resolve()]


@pytest.mark.asyncio
async def test_failed_creation_skips_dependent_writes(tmp_path: Path) -> None:
    root = tmp_path / "Work"
    workspace = tmp_path / "workspace"
    root.mkdir()
    workspace.mkdir()
    (root / "orcamento").mkdir()
    called = False

    class _WriteProbe(Tool):
        @property
        def name(self) -> str:
            return "write_file"

        @property
        def description(self) -> str:
            return "probe"

        @property
        def parameters(self) -> dict:
            return {"type": "object", "properties": {}}

        async def execute(self, **kwargs: object) -> str:
            nonlocal called
            called = True
            return "wrote"

    registry = ToolRegistry()
    registry.register(CreateProjectTool(
        project_root=lambda: ProjectRoot(path=root.resolve()),
        session=None,
        sessions=None,
        persist=False,
    ))
    registry.register(_WriteProbe())
    token = bind_workspace_scope(build_workspace_scope(workspace, "restricted"))
    try:
        results, events = await execute_tool_calls(
            registry,
            [
                ToolCallRequest(id="c1", name="create_project", arguments={"name": "orcamento"}),
                ToolCallRequest(id="w1", name="write_file", arguments={}),
                ToolCallRequest(id="e1", name="exec", arguments={"command": "true"}),
            ],
            concurrent=True,
            external_lookup_counts={},
            workspace_violation_counts={},
            hook=AgentHook(),
            context=AgentHookContext(iteration=0, messages=[]),
        )
    finally:
        reset_workspace_scope(token)

    assert events[0]["status"] == "error"
    assert called is False
    assert "Skipped because project creation failed" in results[1]
    assert "Skipped because project creation failed" in results[2]


@pytest.mark.asyncio
async def test_relative_write_uses_the_selected_project(tmp_path: Path) -> None:
    root = tmp_path / "Work"
    workspace = tmp_path / "workspace"
    root.mkdir()
    workspace.mkdir()
    writer = WriteFileTool(workspace=workspace, allowed_dir=workspace, restrict_to_workspace=True)
    registry = ToolRegistry()
    registry.register(CreateProjectTool(
        project_root=lambda: ProjectRoot(path=root.resolve()),
        session=None,
        sessions=None,
        persist=False,
    ))
    registry.register(writer)
    token = bind_workspace_scope(
        build_workspace_scope(workspace, "restricted", source_channel="websocket")
    )
    prompt = "You are here."
    prompts: list[str] = []

    def _reflect(scope: object) -> None:
        path = getattr(scope, "project_path")
        prompts.append(reflect_active_project(prompt, path))

    try:
        await execute_tool_calls(
            registry,
            [
                ToolCallRequest(id="c1", name="create_project", arguments={"name": "orcamento"}),
                ToolCallRequest(
                    id="w1",
                    name="write_file",
                    arguments={"path": "README.md", "content": "olá"},
                ),
            ],
            concurrent=True,
            external_lookup_counts={},
            workspace_violation_counts={},
            hook=AgentHook(),
            context=AgentHookContext(iteration=0, messages=[]),
            on_applied_workspace_scope=_reflect,
        )
    finally:
        reset_workspace_scope(token)

    written = root / "orcamento" / "README.md"
    assert written.read_text(encoding="utf-8") == "olá"
    assert not (workspace / "README.md").exists()
    assert f"Working directory: {written.parent.resolve()}" in prompts[0]


@pytest.mark.asyncio
async def test_another_turn_keeps_its_own_scope(tmp_path: Path) -> None:
    root = tmp_path / "Work"
    first = tmp_path / "one"
    second = tmp_path / "two"
    root.mkdir()
    first.mkdir()
    second.mkdir()
    seen: list[Path] = []

    async def _turn(path: Path, create: bool) -> None:
        token = bind_workspace_scope(build_workspace_scope(path, "restricted"))
        try:
            if create:
                registry = ToolRegistry()
                registry.register(CreateProjectTool(
                    project_root=lambda: ProjectRoot(path=root.resolve()),
                    session=None,
                    sessions=None,
                    persist=False,
                ))
                await execute_tool_calls(
                    registry,
                    [ToolCallRequest(id="c", name="create_project", arguments={"name": "novo"})],
                    concurrent=True,
                    external_lookup_counts={},
                    workspace_violation_counts={},
                    hook=AgentHook(),
                    context=AgentHookContext(iteration=0, messages=[]),
                )
            await asyncio.sleep(0.05)
            scope = current_workspace_scope()
            assert scope is not None
            seen.append(scope.project_path)
        finally:
            reset_workspace_scope(token)

    await asyncio.gather(_turn(first, True), _turn(second, False))
    assert (root / "novo").is_dir()
    assert second.resolve() in seen
    assert (root / "novo").resolve() in seen


def test_stale_message_does_not_replace_the_created_project(tmp_path: Path) -> None:
    workspace = tmp_path / "workspace"
    project = tmp_path / "Work" / "orcamento"
    workspace.mkdir()
    project.mkdir(parents=True)
    sessions = SessionManager(tmp_path / "sessions")
    session = sessions.get_or_create("websocket:topic")
    selected = build_workspace_scope(project, "restricted", source_channel="websocket")
    from nanobot.agent.projects import record_selected_project

    record_selected_project(session, selected)
    sessions.save(session)

    message = {
        WORKSPACE_SCOPE_METADATA_KEY: {
            "project_path": str(workspace),
            "access_mode": "restricted",
            "revision": 0,
        }
    }
    scope = resolve_effective_workspace_scope(
        message_metadata=message,
        session_metadata=session.metadata,
        default_workspace=workspace,
        default_restrict_to_workspace=True,
        source_channel="websocket",
    )
    assert scope.project_path == project.resolve()

    class _Message:
        channel = "websocket"
        metadata = message

    from nanobot.security.workspace_access import WorkspaceScopeResolver

    WorkspaceScopeResolver(workspace, True).persist_message_scope(session, _Message())
    assert session.metadata[WORKSPACE_SCOPE_METADATA_KEY]["project_path"] == str(project.resolve())
    reloaded = sessions.get_or_create("websocket:topic")
    # The in-memory selection survives until the next save. Reload from disk
    # still has the created project because the stale message was not saved.
    sessions.save(session)
    stored = sessions.read_session_metadata("websocket:topic")
    assert stored is not None
    assert stored["metadata"][WORKSPACE_SCOPE_METADATA_KEY]["project_path"] == str(project.resolve())
    assert reloaded.key == session.key


def test_create_project_is_offered_only_for_a_usable_scoped_turn(tmp_path: Path) -> None:
    from unittest.mock import MagicMock

    from nanobot.agent.loop import AgentLoop
    from nanobot.bus.queue import MessageBus
    from nanobot.config.schema import Config
    from nanobot.session.manager import SessionPolicy

    workspace = tmp_path / "workspace"
    root = tmp_path / "Work"
    workspace.mkdir()
    root.mkdir()
    config = Config.model_validate({
        "agents": {"defaults": {"workspace": str(workspace), "projectRoot": str(root)}},
    })
    provider = MagicMock()
    provider.get_default_model.return_value = "test-model"
    loop = AgentLoop(
        bus=MessageBus(),
        provider=provider,
        workspace=workspace,
        model="test-model",
        session_manager=SessionManager(tmp_path / "sessions"),
    )
    loop._project_config = config
    session = loop.sessions.get_or_create("websocket:topic")

    offered = loop._tools_for_turn(
        loop.tools,
        session=session,
        channel="websocket",
        chat_id="topic",
        persist=True,
    )
    cli = loop._tools_for_turn(
        loop.tools,
        session=session,
        channel="cli",
        chat_id="direct",
        persist=True,
    )
    session.policy = SessionPolicy(disabled_tools=frozenset({"create_project"}))
    disabled = loop._tools_for_turn(
        loop.tools,
        session=session,
        channel="websocket",
        chat_id="topic",
        persist=True,
    )
    loop._project_config = Config.model_validate({
        "agents": {"defaults": {"workspace": str(workspace)}},
    })
    missing = loop._tools_for_turn(
        loop.tools,
        session=SessionManager(tmp_path / "sessions-2").get_or_create("websocket:topic"),
        channel="websocket",
        chat_id="topic",
        persist=True,
    )

    assert offered.has("create_project")
    assert not cli.has("create_project")
    assert not disabled.has("create_project")
    assert not missing.has("create_project")
    assert not loop.tools.has("create_project")
