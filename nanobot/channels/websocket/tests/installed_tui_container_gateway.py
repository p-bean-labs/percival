"""Disposable gateway fixture for the installed TUI container boundary test."""

import asyncio
import json
import signal
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

from nanobot.channels.websocket.runtime import WebSocketChannel, WebSocketConfig
from nanobot.security.workspace_access import WORKSPACE_SCOPE_METADATA_KEY
from nanobot.session.manager import SessionManager
from nanobot.webui.gateway_services import build_gateway_services

PASSWORD = "fixture-crimson-forest-2026"
CHAT_ID = "3d1e6b6f-b54e-4690-bc81-0ddbe0a446b4"


async def main() -> None:
    workspace = Path("/tmp/fixture-workspace")
    workspace.mkdir(exist_ok=True)
    sessions = SessionManager(workspace)
    session = sessions.get_or_create(f"websocket:{CHAT_ID}")
    session.metadata["title"] = "Mapped project fixture"
    session.metadata[WORKSPACE_SCOPE_METADATA_KEY] = {
        "project_path": "/home/nanobot/Work/project-example", "access_mode": "restricted",
    }
    session.add_message("user", "Fixture conversation")
    sessions.save(session)
    bus = MagicMock()

    async def receive(message):
        print("INBOUND " + json.dumps({
            "chat_id": message.chat_id,
            "project_path": message.metadata[WORKSPACE_SCOPE_METADATA_KEY]["project_path"],
            "project_content": Path(message.metadata[WORKSPACE_SCOPE_METADATA_KEY]["project_path"], "sample.txt").read_text(),
        }), flush=True)

    bus.publish_inbound = AsyncMock(side_effect=receive)
    cfg = {"enabled": True, "allowFrom": ["*"], "host": "127.0.0.1", "port": 0, "path": "/ws", "websocketRequiresToken": True}
    services = build_gateway_services(
        config=WebSocketConfig.model_validate(cfg), bus=bus, session_manager=sessions,
        static_dist_path=None, workspace_path=workspace, default_restrict_to_workspace=True,
        config_path=Path("/tmp/fixture-config/config.json"), runtime_model_name=None,
        runtime_surface="browser", runtime_capabilities_overrides=None,
    )
    services.access.credential.set_password(PASSWORD)
    channel = WebSocketChannel(cfg, bus, gateway=services)
    task = asyncio.create_task(channel.start())
    try:
        while not (channel._server and channel._server.sockets):
            await asyncio.sleep(0.02)
        print(f"PORT {channel._server.sockets[0].getsockname()[1]}", flush=True)
        stop = asyncio.Event()
        asyncio.get_running_loop().add_signal_handler(signal.SIGTERM, stop.set)
        await stop.wait()
    finally:
        await channel.stop()
        await task


if __name__ == "__main__":
    asyncio.run(main())
