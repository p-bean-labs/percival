"""Installed TUI against the real gateway transport, on a POSIX terminal."""

import asyncio
import json
import os
import shutil
import signal
import struct
import subprocess
import uuid
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest
from loguru import logger

from nanobot.channels.websocket.runtime import WebSocketChannel, WebSocketConfig
from nanobot.security.workspace_access import WORKSPACE_SCOPE_METADATA_KEY, build_workspace_scope
from nanobot.session.manager import SessionManager
from nanobot.webui.gateway_services import build_gateway_services

if os.name == "posix":
    import fcntl
    import pty
    import termios

ROOT = Path(__file__).resolve().parents[4]
PASSWORD = "fixture-crimson-forest-2026"


class Terminal:
    def __init__(self, origin: str):
        self.master, self.slave = pty.openpty()
        fcntl.ioctl(self.slave, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 80, 0, 0))
        self.original = termios.tcgetattr(self.slave)
        self.output = bytearray()
        self.child = subprocess.Popen(
            [shutil.which("bun"), "src/index.ts", "--installed-gateway", origin],
            cwd=ROOT / "tui", stdin=self.slave, stdout=self.slave, stderr=self.slave,
            env={**os.environ, "NANOBOT_TUI_THEME": "dark", "TERM": "xterm-256color"},
            start_new_session=True,
        )
        os.set_blocking(self.master, False)

    async def until(self, value: bytes, timeout: float = 10) -> None:
        deadline = asyncio.get_running_loop().time() + timeout
        while value not in self.output and asyncio.get_running_loop().time() < deadline:
            try:
                self.output.extend(os.read(self.master, 65536))
            except BlockingIOError:
                pass
            await asyncio.sleep(0.02)
        assert value in self.output, f"missing {value!r} in terminal output: {bytes(self.output)[-2000:]!r}"

    def send(self, value: bytes) -> None:
        os.write(self.master, value)

    async def exited(self) -> int:
        for _ in range(500):
            if self.child.poll() is not None:
                return self.child.returncode
            await asyncio.sleep(0.02)
        raise AssertionError("terminal client did not exit")

    def close(self) -> None:
        if self.child.poll() is None:
            self.child.kill()
        self.child.wait()
        os.close(self.master)
        os.close(self.slave)

    def restored(self) -> bool:
        return termios.tcgetattr(self.slave) == self.original


@pytest.mark.skipif(
    os.name != "posix" or not shutil.which("bun") or not (ROOT / "tui/node_modules/@opentui/core").is_dir(),
    reason="requires POSIX, Bun and installed TUI dependencies",
)
@pytest.mark.asyncio
async def test_installed_terminal_against_gateway(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("nanobot.config.paths.get_data_dir", lambda: tmp_path)
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    sessions = SessionManager(workspace)
    bus = MagicMock()
    bus.publish_inbound = AsyncMock()
    cfg = {"enabled": True, "allowFrom": ["*"], "host": "127.0.0.1", "port": 0, "path": "/ws", "websocketRequiresToken": True}
    services = build_gateway_services(
        config=WebSocketConfig.model_validate(cfg), bus=bus, session_manager=sessions,
        static_dist_path=None, workspace_path=workspace, default_restrict_to_workspace=True,
        config_path=tmp_path / "config.json", runtime_model_name=None,
        runtime_surface="browser", runtime_capabilities_overrides=None,
    )
    services.access.credential.set_password(PASSWORD)
    issued_secrets: list[str] = []
    for name in ("issue_token", "issue_api_token"):
        original = getattr(services.tokens, name)

        def capture(*args, _original=original, **kwargs):
            token = _original(*args, **kwargs)
            issued_secrets.append(token)
            return token

        monkeypatch.setattr(services.tokens, name, capture)
    channel = WebSocketChannel(cfg, bus, gateway=services)
    task = asyncio.create_task(channel.start())
    terminals: list[Terminal] = []
    logs: list[str] = []
    log_sink = logger.add(lambda message: logs.append(str(message)))
    try:
        for _ in range(200):
            if channel._server and channel._server.sockets:
                break
            await asyncio.sleep(0.02)
        assert channel._server and channel._server.sockets
        port = channel._server.sockets[0].getsockname()[1]
        origin = f"http://127.0.0.1:{port}"

        wrong = Terminal(origin)
        terminals.append(wrong)
        await wrong.until(b"Instance password:")
        wrong.send(b"wrong-password\r")
        await wrong.until(b"Password refused")
        assert await wrong.exited() == 1
        assert wrong.restored()
        assert b"wrong-password" not in wrong.output

        cancelled = Terminal(origin)
        terminals.append(cancelled)
        await cancelled.until(b"Instance password:")
        os.kill(cancelled.child.pid, signal.SIGTERM)
        await cancelled.until(b"Login cancelled")
        assert await cancelled.exited() == 1
        assert cancelled.restored()

        client = Terminal(origin)
        terminals.append(client)
        await client.until(b"Instance password:")
        client.send(PASSWORD.encode() + b"\r")
        await client.until(b"\x1b[?1049h")
        for _ in range(300):
            if channel._subs:
                break
            await asyncio.sleep(0.02)
        assert channel._subs
        await asyncio.sleep(0.5)  # Allow the ready/new-chat exchange to finish.
        chat_id = next(reversed(channel._subs))
        project = tmp_path / "Work" / "project-example"
        project.mkdir(parents=True)
        (project / "sample.txt").write_text("project data", encoding="utf-8")
        session = sessions.get_or_create(f"websocket:{chat_id}")
        session.metadata["title"] = "Installed session example"
        scope = build_workspace_scope(project, "restricted", source_channel="websocket")
        services.workspaces.stage_scope(chat_id, scope)
        services.workspaces.persist_scope(chat_id, scope)
        session.add_message("user", "Existing conversation")
        sessions.save(session)
        await asyncio.sleep(0.5)  # Complete attach hydration before delivering the stream.
        await channel.send_delta(chat_id, "Response in progress", stream_id="fixture-stream")
        await client.until(b"Response in progress")
        client.send(b"/detach\r")
        await client.until(b"Reconnect with percival")
        assert await client.exited() == 0
        assert client.restored()
        assert PASSWORD.encode() not in client.output
        assert channel._server is not None

        # The gateway can complete the in-flight response after the TUI leaves.
        await channel.send_delta(chat_id, " finished", stream_id="fixture-stream", stream_end=True)
        resumed = Terminal(origin)
        terminals.append(resumed)
        await resumed.until(b"Instance password:")
        resumed.send(PASSWORD.encode() + b"\r")
        await resumed.until(b"\x1b[?1049h")
        for _ in range(300):
            if any(key != chat_id for key in channel._subs):
                break
            await asyncio.sleep(0.02)
        resumed.send(b"/sessions\r")
        await resumed.until(b"session example")
        resumed.send(b"\r")
        for _ in range(300):
            if channel._subs.get(chat_id):
                break
            await asyncio.sleep(0.02)
        assert channel._subs.get(chat_id)
        await resumed.until(b"Response in progress finished")
        assert str(services.workspaces.scope_for_session_key(f"websocket:{chat_id}").project_path) == str(project)
        assert (project / "sample.txt").read_text(encoding="utf-8") == "project data"
        resumed.send(b"Read the project file\r")
        for _ in range(300):
            if bus.publish_inbound.await_count:
                break
            await asyncio.sleep(0.02)
        assert bus.publish_inbound.await_count
        inbound = bus.publish_inbound.await_args.args[0]
        assert inbound.chat_id == chat_id
        assert inbound.metadata[WORKSPACE_SCOPE_METADATA_KEY]["project_path"] == str(project)
        resumed.send(b"/exit\r")
        await resumed.until(b"Reconnect with percival")
        assert await resumed.exited() == 0
        assert resumed.restored()
        assert PASSWORD.encode() not in resumed.output
        assert channel._server is not None

        interrupted = Terminal(origin)
        terminals.append(interrupted)
        await interrupted.until(b"Instance password:")
        interrupted.send(PASSWORD.encode() + b"\r")
        await interrupted.until(b"\x1b[?1049h")
        for _ in range(300):
            if channel._subs:
                break
            await asyncio.sleep(0.02)
        await asyncio.sleep(0.5)
        interrupted_chat = next(reversed(channel._subs))
        await channel.send_delta(interrupted_chat, "Still answering", stream_id="signal-stream")
        await interrupted.until(b"Still answering")
        os.kill(interrupted.child.pid, signal.SIGTERM)
        assert await interrupted.exited() == 0
        assert interrupted.restored()
        assert channel._server is not None
        await channel.send_delta(interrupted_chat, " completed", stream_id="signal-stream", stream_end=True)

        await channel.stop()
        await task
        unavailable = Terminal(origin)
        terminals.append(unavailable)
        await unavailable.until(b"Instance password:")
        unavailable.send(PASSWORD.encode() + b"\r")
        await unavailable.until(b"Gateway unavailable")
        assert await unavailable.exited() == 1
        assert unavailable.restored()
        assert PASSWORD.encode() not in unavailable.output
        assert PASSWORD not in "".join(logs)
        assert issued_secrets
        for secret in issued_secrets:
            assert secret not in "".join(logs)
            assert all(secret.encode() not in terminal.output for terminal in terminals)
    finally:
        for terminal in terminals:
            terminal.close()
        await channel.stop()
        await task
        logger.remove(log_sink)


@pytest.mark.skipif(
    os.name != "posix" or not os.environ.get("PERCIVAL_PTY_TEST_IMAGE") or not shutil.which("docker") or not shutil.which("bun"),
    reason="requires an explicitly selected local gateway image, Docker and Bun",
)
@pytest.mark.asyncio
async def test_installed_terminal_with_mapped_container_project(tmp_path: Path) -> None:
    project = tmp_path / "Work" / "project-example"
    project.mkdir(parents=True)
    (project / "sample.txt").write_text("host project content", encoding="utf-8")
    name = f"percival-pty-test-{uuid.uuid4().hex[:12]}"
    fixture = Path(__file__).with_name("installed_tui_container_gateway.py")
    container = subprocess.Popen(
        ["docker", "run", "--rm", "--name", name, "--network", "host",
         "--mount", f"type=bind,src={project.parent},dst=/home/nanobot/Work",
         "--mount", f"type=bind,src={fixture},dst=/fixture.py,readonly",
         "--entrypoint", "python", os.environ["PERCIVAL_PTY_TEST_IMAGE"], "-u", "/fixture.py"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    )
    terminal = None
    try:
        assert container.stdout is not None
        line = await asyncio.wait_for(asyncio.to_thread(container.stdout.readline), timeout=30)
        assert line.startswith("PORT "), line
        terminal = Terminal(f"http://127.0.0.1:{int(line.split()[1])}")
        await terminal.until(b"Instance password:")
        terminal.send(PASSWORD.encode() + b"\r")
        await terminal.until(b"\x1b[?1049h")
        await asyncio.sleep(0.8)
        terminal.send(b"/sessions\r")
        await terminal.until(b"Mapped project fixture")
        terminal.send(b"\r")
        await asyncio.sleep(0.5)
        terminal.send(b"Read the project file\r")
        line = await asyncio.wait_for(asyncio.to_thread(container.stdout.readline), timeout=10)
        assert line.startswith("INBOUND "), line
        received = json.loads(line.removeprefix("INBOUND "))
        assert received == {
            "chat_id": "3d1e6b6f-b54e-4690-bc81-0ddbe0a446b4",
            "project_path": "/home/nanobot/Work/project-example",
            "project_content": "host project content",
        }
        terminal.send(b"/exit\r")
        await terminal.until(b"Reconnect with percival")
        assert await terminal.exited() == 0
        assert terminal.restored()
        assert PASSWORD.encode() not in terminal.output
        assert container.poll() is None
    finally:
        if terminal:
            terminal.close()
        subprocess.run(["docker", "stop", "--time", "5", name], capture_output=True, check=False)
        container.wait(timeout=10)
