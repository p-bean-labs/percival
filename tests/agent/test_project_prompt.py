"""Project-root prompt guidance and the distributed AGENTS.md copy."""

from pathlib import Path
from unittest.mock import MagicMock

from nanobot.agent.context import ContextBuilder, reflect_active_project
from nanobot.agent.loop import AgentLoop
from nanobot.bus.queue import MessageBus
from nanobot.config.schema import Config
from nanobot.session.manager import SessionManager
from nanobot.utils.helpers import load_bundled_template, sync_workspace_templates


def _loop(tmp_path: Path, root: Path | None) -> AgentLoop:
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    payload: dict[str, object] = {"agents": {"defaults": {"workspace": str(workspace)}}}
    if root is not None:
        defaults = payload["agents"]
        assert isinstance(defaults, dict)
        defaults["defaults"]["projectRoot"] = str(root)
    provider = MagicMock()
    provider.get_default_model.return_value = "test-model"
    loop = AgentLoop(
        bus=MessageBus(),
        provider=provider,
        workspace=workspace,
        model="test-model",
        session_manager=SessionManager(tmp_path / "sessions"),
    )
    loop._project_config = Config.model_validate(payload)
    return loop


def test_instruction_and_tool_follow_the_same_root(tmp_path: Path) -> None:
    root = tmp_path / "Work"
    root.mkdir()
    loop = _loop(tmp_path, root)
    session = loop.sessions.get_or_create("websocket:topic")
    offered = loop._tools_for_turn(
        loop.tools,
        session=session,
        channel="websocket",
        chat_id="topic",
        persist=True,
    )
    hidden = loop._tools_for_turn(
        loop.tools,
        session=session,
        channel="cli",
        chat_id="direct",
        persist=True,
    )

    announced = loop._announced_project_root(offered)
    assert announced == root.resolve()
    prompt = loop.context.build_system_prompt(project_root=announced)
    assert f"New projects are created under {root.resolve()}" in prompt
    assert "call create_project" in prompt
    assert "keep that selection" in prompt
    assert loop._announced_project_root(hidden) is None
    quiet = loop.context.build_system_prompt()
    assert "create_project" not in quiet
    assert str(root.resolve()) not in quiet


def test_scope_change_updates_the_active_directory(tmp_path: Path) -> None:
    root = tmp_path / "Work"
    project = root / "orcamento"
    root.mkdir()
    prompt = ContextBuilder(tmp_path / "workspace").build_system_prompt(project_root=root)
    updated = reflect_active_project(prompt, project)

    assert f"New projects are created under {root.resolve()}" in updated
    assert f"Working directory: {project.resolve()}" in updated
    assert "relative tool paths" in updated


def test_agents_template_preserves_installed_copies(tmp_path: Path) -> None:
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    template = load_bundled_template("AGENTS.md")
    assert template is not None
    assert "~/Work" in template
    assert "create_project" in template

    created = sync_workspace_templates(workspace, silent=True)
    assert "AGENTS.md" in created
    installed = (workspace / "AGENTS.md").read_text(encoding="utf-8")
    assert installed == template

    previous = template.replace("## Scheduled Reminders", "## Older Default\n\n## Scheduled Reminders")
    (workspace / "AGENTS.md").write_text(previous, encoding="utf-8")
    assert sync_workspace_templates(workspace, silent=True) == []
    assert (workspace / "AGENTS.md").read_text(encoding="utf-8") == previous

    custom = "Keep the billing layout.\n"
    (workspace / "AGENTS.md").write_text(custom, encoding="utf-8")
    assert sync_workspace_templates(workspace, silent=True) == []
    assert (workspace / "AGENTS.md").read_text(encoding="utf-8") == custom

    builder = ContextBuilder(workspace)
    assert builder._is_template_content(template, "AGENTS.md")
    assert not builder._is_template_content(previous, "AGENTS.md")
    current_prompt = builder.build_system_prompt(project_root=tmp_path / "Work")
    assert "Keep the billing layout." in current_prompt
    assert "call create_project" in current_prompt

    (workspace / "AGENTS.md").write_text(template, encoding="utf-8")
    skipped = builder.build_system_prompt(project_root=tmp_path / "Work")
    assert "Keep the billing layout." not in skipped
    assert "~/Work" not in skipped
    assert "call create_project" in skipped
    assert f"New projects are created under {(tmp_path / 'Work').resolve()}" in skipped
