"""Smoke the bundled CLI skills inside the final, read-only gateway image."""

import asyncio
import os
import shlex
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock

from nanobot.agent.loop import AgentLoop
from nanobot.agent.skills import SkillsLoader
from nanobot.agent.tools.registry import ToolRegistry
from nanobot.config.schema import Config

SUPPORTED = ("weather", "tmux", "github")


def check_requirements(skills: SkillsLoader) -> None:
    advertised = {entry["name"] for entry in skills.list_skills(filter_unavailable=False)}
    available = {entry["name"] for entry in skills.list_skills()}
    for name in SUPPORTED:
        requirements = skills.get_skill_requirements(name)
        assert name in available and requirements["bins"], (
            f"Required skill {name} unavailable or missing CLI metadata: {requirements}"
        )
        assert skills.build_explicit_skill_runtime_context(f"${name}"), name

    assert "summarize" in advertised and "summarize" not in available
    assert skills.get_skill_requirements("summarize")["missing_bins"] == ["summarize"]


async def smoke(workspace: Path) -> None:
    config = Config()
    config.agents.defaults.workspace = str(workspace)
    live_github = "--live-github" in sys.argv
    if live_github:
        assert os.environ.get("GH_TOKEN"), "Set GH_TOKEN to the dedicated test credential"
        config.tools.exec.allowed_env_keys = ["GH_TOKEN"]
    tools = ToolRegistry()
    provider = Mock()
    provider.get_default_model.return_value = "fixture-model"
    gateway = AgentLoop.from_config(config, tool_registry=tools, provider=provider)
    check_requirements(gateway.context.skills)

    async def execute(command: str | list[str]) -> str:
        if isinstance(command, list):
            command = shlex.join(command)
        result = await tools.execute("exec", {"command": command})
        assert result.rstrip().endswith("Exit code: 0"), result
        return result

    print(await execute(["dpkg-query", "-W", "curl", "tmux", "gh"]))
    for command in (["curl", "--version"], ["tmux", "-V"], ["gh", "--version"]):
        print(await execute(command))

    if "--live-weather" in sys.argv:
        result = await execute([
            "curl", "-fsS", "--max-time", "15",
            "https://api.open-meteo.com/v1/forecast?latitude=51.5&longitude=-0.12&current_weather=true",
        ])
    else:
        fixture = workspace / "weather.json"
        fixture.write_text('{"current_weather":{"temperature":12}}', encoding="utf-8")
        result = await execute(["curl", "-fsS", fixture.as_uri()])
    assert '"current_weather"' in result, result

    socket = shlex.quote(str(workspace / "tmux.sock"))
    tmux = f"tmux -S {socket}"
    await execute(f"""
        set -eu
        {tmux} -f /dev/null new -d -s percival -n shell
        trap '{tmux} kill-server' EXIT
        {tmux} send-keys -t percival:0.0 -- 'printf "%s%s\\n" percival- skill-ready' Enter
        for attempt in 1 2 3 4 5; do
            if {tmux} capture-pane -p -J -t percival:0.0 -S -200 | grep -Fx percival-skill-ready; then
                break
            fi
            sleep 1
        done
        {tmux} capture-pane -p -J -t percival:0.0 -S -200 | grep -Fx percival-skill-ready
    """)

    for command, flag in (
        (["pr", "checks"], "--repo"),
        (["run", "list"], "--limit"),
        (["run", "view"], "--log-failed"),
        (["api"], "--jq"),
        (["issue", "list"], "--json"),
    ):
        result = await execute(["gh", *command, "--help"])
        assert flag in result, result

    if live_github:
        result = await tools.execute(
            "exec", {"command": "gh api --hostname github.com --silent user 2>/dev/null"}
        )
        assert result.rstrip().endswith("Exit code: 0"), "GitHub authentication smoke failed"
        print("GitHub authentication smoke passed")


if __name__ == "__main__":
    assert os.geteuid() != 0
    assert os.environ["NANOBOT_RUNTIME_PACKAGE_INSTALL"] == "0"
    assert os.statvfs("/app").f_flag & os.ST_RDONLY, "Gateway root must be read-only"
    with TemporaryDirectory(prefix="skill-smoke-", dir="/tmp") as scratch:
        asyncio.run(smoke(Path(scratch)))
    print("Gateway CLI skill smoke passed")
