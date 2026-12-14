"""Create a named project under the configured root and select it."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Any

from nanobot.agent.projects import (
    ProjectCreateError,
    create_project_directory,
    record_selected_project,
    validate_project_name,
)
from nanobot.agent.tools.base import Tool, ToolResult
from nanobot.config.project_root import ProjectRoot
from nanobot.security.workspace_access import (
    WorkspaceScope,
    build_workspace_scope,
    current_workspace_scope,
)
from nanobot.session.manager import SessionManager


class CreateProjectTool(Tool):
    """Create one child of the project root and bind the current turn to it."""

    _plugin_discoverable = False

    def __init__(
        self,
        *,
        project_root: Callable[[], ProjectRoot],
        session: Any | None,
        sessions: SessionManager | None,
        persist: bool,
        publish_scope: Callable[[WorkspaceScope], Awaitable[None]] | None = None,
    ) -> None:
        self._project_root = project_root
        self._session = session
        self._sessions = sessions
        self._persist = persist
        self._publish_scope = publish_scope

    @property
    def name(self) -> str:
        return "create_project"

    @property
    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": (
                        "Directory name of the new project. "
                        "One path component, such as orcamento."
                    ),
                },
            },
            "required": ["name"],
        }

    @property
    def description(self) -> str:
        return (
            "Create a new project directory from a single name and select it "
            "for this conversation. Call this before writing files when the "
            "user asks for a new project without an existing path."
        )

    @property
    def exclusive(self) -> bool:
        return True

    async def execute(self, **kwargs: Any) -> ToolResult:
        try:
            name = validate_project_name(kwargs.get("name"))
        except ProjectCreateError as exc:
            return _failure(exc.message)
        root = self._project_root()
        if not root.available or root.path is None:
            return _failure(root.problem or "project root is not available")
        try:
            created = create_project_directory(root.path, name)
        except ProjectCreateError as exc:
            return _failure(exc.message)

        current = current_workspace_scope()
        access_mode = current.access_mode if current is not None else "restricted"
        source = current.source_channel if current is not None else None
        scope = build_workspace_scope(created, access_mode, source_channel=source)
        note = ""
        if self._session is not None:
            scope = record_selected_project(self._session, scope)
            if self._persist and self._sessions is not None:
                try:
                    self._sessions.save(self._session)
                except OSError as exc:
                    note = f" Saving the session failed: {exc.strerror or exc}"
        if self._publish_scope is not None:
            try:
                await self._publish_scope(scope)
            except Exception:
                note = f"{note} Publishing the session update failed."
        result = ToolResult(
            f"Created project {name} at {created}. "
            "This conversation now uses that project. "
            f"Write project files with the existing tools.{note}"
        )
        setattr(result, "applied_workspace_scope", scope)
        return result


def _failure(message: str) -> ToolResult:
    result = ToolResult.error(message)
    setattr(result, "failed_project_creation", True)
    return result
