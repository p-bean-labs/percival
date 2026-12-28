"""Packaged KG guidance and compatibility with existing workflow names."""

from pathlib import Path

import pytest
from typer.testing import CliRunner

from nanobot.agent.skills import SkillsLoader, valid_skill_metadata
from nanobot.cli.commands import app
from nanobot.webui.skills_api import webui_skills_payload

KG_SKILLS = ("kg-link", "cm-notes", "ak-sources", "kg-maintenance")
LEGACY_WORKFLOWS = (
    ("cm-link", "## Collective Memory"),
    ("ak-link", "## Acquired Knowledge"),
    ("cm-overview", "## Find and inspect notes"),
    ("cm-notes-write", "## Create or update a note"),
    ("cm-capture-session", "## Capture a session"),
    ("ak-onboard-source", "## Ingest a source"),
    ("ak-atomize", "## Resume extraction"),
    ("ak-commit-policy", "## Preserve storage and backups"),
    ("cm-audit-health", "## Inspect Collective Memory"),
    ("ak-audit-health", "## Inspect Acquired Knowledge"),
    ("cm-rebuild-graph", "## Rebuild the Collective Memory graph"),
    ("ak-rebuild-graph", "## Rebuild the Acquired Knowledge graph"),
)


def test_factory_catalog_lists_only_the_consolidated_guides(tmp_path: Path) -> None:
    entries = webui_skills_payload(tmp_path)["skills"]
    assert len(entries) == 16
    assert all(entry["source"] == "builtin" for entry in entries)
    names = {entry["name"] for entry in entries}
    assert {*KG_SKILLS, "memory"} <= names
    assert not names.intersection(name for name, _ in LEGACY_WORKFLOWS)


@pytest.mark.parametrize("name", KG_SKILLS)
def test_native_kg_skill_is_discovered_and_loadable(tmp_path: Path, name: str) -> None:
    loader = SkillsLoader(tmp_path)
    entry = next(s for s in loader.list_skills() if s["name"] == name)
    assert entry["source"] == "builtin"
    assert valid_skill_metadata(loader.get_skill_metadata(name) or {}, name)
    assert loader.load_skill(name)
    assert loader.load_skills_for_context([name]).startswith(f"### Skill: {name}")


@pytest.mark.parametrize(("name", "heading"), LEGACY_WORKFLOWS)
def test_legacy_invocation_loads_only_the_requested_workflow(tmp_path: Path, name: str, heading: str) -> None:
    context = SkillsLoader(tmp_path).build_explicit_skill_runtime_context(f"Use ${name}")
    assert context is not None
    assert {line for line in context.content.splitlines() if line.startswith("## ")} == {heading}


def test_partial_disable_applies_to_explicit_and_discovered_guidance(tmp_path: Path) -> None:
    loader = SkillsLoader(tmp_path, disabled_skills={"cm-notes-write"})
    assert loader.load_skill("cm-notes-write") is None
    context = loader.build_explicit_skill_runtime_context("$cm-notes-write $cm-notes $cm-capture-session")
    assert context is not None
    assert "## Create or update a note" not in context.content
    assert "### Skill: cm-capture-session" in context.content
    summary = loader.build_skills_summary()
    assert "## Capture a session" in summary
    assert "## Create or update a note" not in summary
    assert "cm-notes/SKILL.md" not in summary

    for disabled in ({"kg-link"}, {"cm-link", "ak-link"}):
        loader.disabled_skills = disabled
        assert not loader.get_explicitly_invoked_skills("$kg-link $cm-link $ak-link")
        assert "kg-link" not in {skill["name"] for skill in loader.list_skills()}


@pytest.mark.parametrize("name,kind", [("cm-rebuild-graph", "cm"), ("ak-rebuild-graph", "ak")])
def test_documented_native_graph_command_exists(tmp_path: Path, name: str, kind: str) -> None:
    guidance = SkillsLoader(tmp_path).load_skill(name)
    assert guidance and f"nanobot kg graph rebuild {kind} --json" in guidance
    runner = CliRunner()
    assert runner.invoke(app, ["kg", "graph", "rebuild", "--help"]).exit_code == 0
    assert runner.invoke(app, ["kg", "graph", "rebuild", kind, "--help"]).exit_code == 0
    assert runner.invoke(app, ["kg", "doctor", "--help"]).exit_code == 0
