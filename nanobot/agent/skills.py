"""Skills loader for agent capabilities."""

import json
import os
import re
import shutil
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any, cast

import yaml

from nanobot.runtime_context import RuntimeContextBlock

# Default builtin skills directory (relative to this file)
BUILTIN_SKILLS_DIR = Path(__file__).parent.parent / "skills"

# Opening ---, YAML body (group 1), closing --- on its own line; supports CRLF.
_STRIP_SKILL_FRONTMATTER = re.compile(
    r"^---\s*\r?\n(.*?)\r?\n---\s*\r?\n?",
    re.DOTALL,
)
_SKILL_NAME = re.compile(r"^(?!.*--)[a-z0-9](?:[a-z0-9-]*[a-z0-9])?$")
_SKILL_REFERENCE = re.compile(r"(?<![\w$])\$([A-Za-z0-9_-]+)")
_WORKFLOW_MARKER = re.compile(r"^<!-- skill: ([a-z0-9-]+) -->\n", re.MULTILINE)
_KG_WORKFLOWS = {
    "kg-link": ("cm-link", "ak-link"),
    "cm-notes": ("cm-overview", "cm-notes-write", "cm-capture-session"),
    "ak-sources": ("ak-onboard-source", "ak-atomize", "ak-commit-policy"),
    "kg-maintenance": ("cm-audit-health", "ak-audit-health", "cm-rebuild-graph", "ak-rebuild-graph"),
}


@dataclass(frozen=True)
class _Skill:
    name: str
    path: Path
    source: str
    listed: bool = True
    workflows: tuple[str, ...] | None = None

    def read(self) -> str:
        markdown = self.path.read_text(encoding="utf-8")
        if self.workflows is None:
            return markdown
        intro, *sections = _WORKFLOW_MARKER.split(markdown)
        return intro + "\n\n".join(
            body.strip()
            for name, body in zip(sections[::2], sections[1::2], strict=True)
            if name in self.workflows
        ) + "\n"


def parse_skill_metadata(content: str) -> dict[str, object] | None:
    """Parse a skill document's YAML frontmatter."""
    if not (match := _STRIP_SKILL_FRONTMATTER.match(content)):
        return None
    try:
        parsed = yaml.safe_load(match.group(1))
    except yaml.YAMLError:
        return None
    if not isinstance(parsed, dict):
        return None
    return {str(key): value for key, value in cast(dict[object, object], parsed).items()}


def valid_skill_metadata(metadata: dict[str, object], name: str) -> bool:
    """Return whether metadata satisfies the Agent Skills identity contract."""
    description = metadata.get("description")
    return (
        metadata.get("name") == name
        and len(name) <= 64
        and _SKILL_NAME.fullmatch(name) is not None
        and isinstance(description, str)
        and 1 <= len(description.strip()) <= 1024
    )


class SkillsLoader:
    """
    Loader for agent skills.

    Skills are markdown files (SKILL.md) that teach the agent how to use
    specific tools or perform certain tasks.
    """

    def __init__(self, workspace: Path, builtin_skills_dir: Path | None = None, disabled_skills: set[str] | None = None):
        self.workspace = workspace
        self.workspace_skills = workspace / "skills"
        self.builtin_skills = builtin_skills_dir or BUILTIN_SKILLS_DIR
        self.disabled_skills = disabled_skills or set()

    def _skill_aliases(self) -> dict[str, str]:
        """Return compatibility aliases owned by installed CLI Apps."""
        from nanobot.apps.cli import CliAppManager

        try:
            return CliAppManager(workspace=self.workspace).installed_skill_aliases()
        except OSError:
            return {}

    def _skill_entries_from_dir(self, base: Path, source: str) -> list[_Skill]:
        if not base.exists():
            return []
        return [
            _Skill(directory.name, directory / "SKILL.md", source)
            for directory in base.iterdir()
            if directory.is_dir() and (directory / "SKILL.md").exists()
        ]

    def _skills(self, aliases: dict[str, str]) -> dict[str, _Skill]:
        from nanobot.agent.plugins import enabled_agent_plugin_skills

        entries = {
            skill.name: skill
            for skill in self._skill_entries_from_dir(self.workspace_skills, "workspace")
        }
        for name, path in enabled_agent_plugin_skills(self.workspace):
            entries.setdefault(name, _Skill(name, path, "plugin"))
        builtins = self._skill_entries_from_dir(self.builtin_skills, "builtin")
        for skill in builtins:
            entries.setdefault(skill.name, skill)

        disabled = set(self.disabled_skills)
        for legacy, canonical in aliases.items():
            if legacy in disabled or canonical in disabled:
                disabled.update((legacy, canonical))

        # Keep the old names addressable without exposing duplicate catalog entries.
        # Exact-name overrides and disables apply before assembling a bundled guide.
        if self.builtin_skills == BUILTIN_SKILLS_DIR:
            for skill in builtins:
                workflows = _KG_WORKFLOWS.get(skill.name)
                if workflows is None or skill.name in disabled:
                    continue
                enabled = tuple(name for name in workflows if name not in entries and name not in disabled)
                if entries[skill.name] is skill:
                    if not enabled:
                        del entries[skill.name]
                    elif enabled != workflows:
                        entries[skill.name] = replace(skill, workflows=enabled)
                for name in enabled:
                    entries[name] = replace(skill, name=name, listed=False, workflows=(name,))

        return {name: skill for name, skill in entries.items() if name not in disabled}

    def list_skills(self, filter_unavailable: bool = True) -> list[dict[str, str]]:
        """
        List all available skills.

        Args:
            filter_unavailable: If True, filter out skills with unmet requirements.

        Returns:
            List of skill info dicts with 'name', 'path', 'source'.
        """
        return [
            {"name": skill.name, "path": str(skill.path), "source": skill.source}
            for skill in self._skills(self._skill_aliases() if self.disabled_skills else {}).values()
            if skill.listed and (not filter_unavailable or self._skill_is_available(skill))
        ]

    def _skill_is_available(self, skill: _Skill) -> bool:
        metadata = parse_skill_metadata(skill.read()) or {}
        return self._check_requirements(self._parse_nanobot_metadata(metadata.get("metadata")))

    def load_skill(self, name: str) -> str | None:
        """
        Load a skill by name.

        Args:
            name: Skill name (directory name).

        Returns:
            Skill content or None if not found.
        """
        aliases = self._skill_aliases()
        skills = self._skills(aliases)
        skill = skills.get(name) or skills.get(aliases.get(name, ""))
        return skill.read() if skill else None

    def load_skills_for_context(self, skill_names: list[str]) -> str:
        """
        Load specific skills for inclusion in agent context.

        Args:
            skill_names: List of skill names to load.

        Returns:
            Formatted skills content.
        """
        parts = [
            f"### Skill: {name}\n\n{self._strip_frontmatter(markdown)}"
            for name in skill_names
            if (markdown := self.load_skill(name))
        ]
        return "\n\n---\n\n".join(parts)

    def get_explicitly_invoked_skills(self, text: str) -> list[str]:
        """Resolve ``$skill-name`` references to enabled, available skills."""
        if not text:
            return []
        aliases = self._skill_aliases()
        skills = self._skills(aliases)
        invoked: list[str] = []
        for match in _SKILL_REFERENCE.finditer(text):
            requested = match.group(1)
            for name in (requested, aliases.get(requested, "")):
                if (skill := skills.get(name)) and self._skill_is_available(skill):
                    if name not in invoked:
                        invoked.append(name)
                    break
        return invoked

    def build_explicit_skill_runtime_context(
        self,
        text: str,
    ) -> RuntimeContextBlock | None:
        """Load non-always skills explicitly invoked by the current message."""
        skill_names = self.get_explicitly_invoked_skills(text)
        if not skill_names:
            return None
        always_active = set(self.get_always_skills())
        skill_names = [name for name in skill_names if name not in always_active]
        content = self.load_skills_for_context(skill_names)
        if not content:
            return None
        return RuntimeContextBlock(
            source="explicit_skills",
            content=(
                "[Active Skills — instructions for this user turn]\n"
                f"{content}\n"
                "[/Active Skills]"
            ),
        )

    def build_skills_summary(
        self,
        exclude: set[str] | None = None,
        *,
        workspace: Path | None = None,
    ) -> str:
        """
        Build a summary of all skills (name, description, path, availability).

        This is used for progressive loading - the agent can read the full
        skill content using read_file when needed.

        Args:
            exclude: Set of skill names to omit from the summary.
            workspace: Effective project workspace used to choose safe display paths.

        Returns:
            Markdown-formatted skills summary.
        """
        all_skills = self._skills(self._skill_aliases() if self.disabled_skills else {}).values()
        if not all_skills:
            return ""

        agent_workspace = self.workspace.expanduser().resolve()
        project_workspace = (workspace or self.workspace).expanduser().resolve()
        use_relative_roots = project_workspace == agent_workspace
        sections: list[str] = []
        workflow_guidance: list[str] = []
        groups = (
            ("Workspace skills", "workspace", self.workspace_skills),
            ("Agent Plugin skills", "plugin", self.workspace / "plugins"),
            ("Built-in skills", "builtin", self.builtin_skills),
        )
        for label, source, root in groups:
            entries = [
                entry
                for entry in all_skills
                if entry.listed and entry.source == source and (not exclude or entry.name not in exclude)
            ]
            if not entries:
                continue

            resolved_root = root.expanduser().resolve()
            if use_relative_roots:
                display_root = Path("plugins" if source == "plugin" else "skills")
            else:
                display_root = resolved_root
            lines = [f"### {label} (`{display_root}`)"]
            for entry in entries:
                skill_name = entry.name
                markdown = entry.read()
                metadata = parse_skill_metadata(markdown) or {}
                meta = self._parse_nanobot_metadata(metadata.get("metadata"))
                available = self._check_requirements(meta)
                description = metadata.get("description")
                desc = description if isinstance(description, str) and description else skill_name
                suffix = ""
                if not available:
                    missing = self._get_missing_requirements(meta)
                    suffix = f" (unavailable: {missing})" if missing else " (unavailable)"
                if entry.workflows is not None:
                    # Reading the entire on-disk guide would reintroduce omitted workflows.
                    lines.append(f"- **{skill_name}** — {desc} (guidance below)")
                    workflow_guidance.append(f"### Skill: {skill_name}\n\n{self._strip_frontmatter(markdown)}")
                    continue
                relative_path = entry.path.relative_to(root).as_posix()
                lines.append(f"- **{skill_name}** — {desc}{suffix}  `{relative_path}`")
            sections.append("\n".join(lines))
        return "\n\n".join([*sections, *workflow_guidance])

    @staticmethod
    def _requirement_lists(skill_meta: dict[str, Any]) -> tuple[list[str], list[str]]:
        """Return (bins, env) lists from skill metadata, tolerating null/wrong shapes."""
        requires = cast(dict[str, Any], skill_meta.get("requires") or {})
        if not isinstance(skill_meta.get("requires") or {}, dict):
            return [], []
        bins_raw: object = requires.get("bins") or []
        env_raw: object = requires.get("env") or []
        bins = [value for value in cast(list[object], bins_raw) if isinstance(value, str) and value.strip()] if isinstance(bins_raw, list) else []
        env = [value for value in cast(list[object], env_raw) if isinstance(value, str) and value.strip()] if isinstance(env_raw, list) else []
        return bins, env

    def _get_missing_requirements(self, skill_meta: dict[str, Any]) -> str:
        """Get a description of missing requirements."""
        required_bins, required_env_vars = self._requirement_lists(skill_meta)
        return ", ".join(
            [f"CLI: {command_name}" for command_name in required_bins if not shutil.which(command_name)]
            + [f"ENV: {env_name}" for env_name in required_env_vars if not os.environ.get(env_name)]
        )

    def get_skill_availability(self, name: str) -> tuple[bool, str]:
        """Return whether a skill can run and why not when it cannot."""
        meta = self._get_skill_meta(name)
        available = self._check_requirements(meta)
        return available, "" if available else self._get_missing_requirements(meta)

    def get_skill_requirements(self, name: str) -> dict[str, list[str]]:
        """Return explicit command/env requirements and currently missing entries."""
        bins, env = self._requirement_lists(self._get_skill_meta(name))
        return {
            "bins": bins,
            "env": env,
            "missing_bins": [value for value in bins if not shutil.which(value)],
            "missing_env": [value for value in env if not os.environ.get(value)],
        }

    def get_skill_description(self, name: str) -> str:
        """Get the description of a skill from its frontmatter."""
        meta = self.get_skill_metadata(name)
        description = meta.get("description") if meta else None
        if isinstance(description, str) and description:
            return description
        return name  # Fallback to skill name

    def _strip_frontmatter(self, content: str) -> str:
        """Remove YAML frontmatter from markdown content."""
        if not content.startswith("---"):
            return content
        match = _STRIP_SKILL_FRONTMATTER.match(content)
        if match:
            return content[match.end():].strip()
        return content

    def _parse_nanobot_metadata(self, raw: object) -> dict[str, Any]:
        """Extract nanobot/openclaw metadata from a frontmatter field.

        ``raw`` may be a dict (already parsed by yaml.safe_load) or a JSON str.
        """
        if isinstance(raw, dict):
            data = cast(dict[str, Any], raw)
        elif isinstance(raw, str):
            try:
                data = json.loads(raw)
            except (json.JSONDecodeError, TypeError):
                return {}
        else:
            return {}
        if not isinstance(data, dict):
            return {}
        data_object = cast(dict[str, Any], data)
        payload = data_object.get("nanobot", data_object.get("openclaw", {}))
        return cast(dict[str, Any], payload) if isinstance(payload, dict) else {}

    def _check_requirements(self, skill_meta: dict[str, Any]) -> bool:
        """Check if skill requirements are met (bins, env vars)."""
        required_bins, required_env_vars = self._requirement_lists(skill_meta)
        return all(shutil.which(cmd) for cmd in required_bins) and all(
            os.environ.get(var) for var in required_env_vars
        )

    def _get_skill_meta(self, name: str) -> dict[str, Any]:
        """Get nanobot metadata for a skill (cached in frontmatter)."""
        raw_meta = self.get_skill_metadata(name) or {}
        return self._parse_nanobot_metadata(raw_meta.get("metadata"))

    def get_always_skills(self) -> list[str]:
        """Get skills marked as always=true that meet requirements."""
        return [
            entry["name"]
            for entry in self.list_skills(filter_unavailable=True)
            if (meta := self.get_skill_metadata(entry["name"]) or {})
            and (
                self._parse_nanobot_metadata(meta.get("metadata")).get("always")
                or meta.get("always")
            )
        ]

    def get_skill_metadata(self, name: str) -> dict[str, object] | None:
        """
        Get metadata from a skill's frontmatter.

        Args:
            name: Skill name.

        Returns:
            Metadata dict or None.
        """
        return parse_skill_metadata(self.load_skill(name) or "")
