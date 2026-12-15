import { expect, test } from "bun:test"
import { join } from "node:path"
import { fetchGatewayConnection } from "./connection"
import { loginWithPassword } from "./instance-login"
import { NanobotClient } from "./nanobot-client"

test("installed login and bootstrap keep credentials on the selected gateway", async () => {
  const requests: Array<{ path: string; cookie: string | null }> = []
  const server = Bun.serve({
    hostname: "127.0.0.1", port: 0,
    async fetch(request) {
      const url = new URL(request.url)
      requests.push({ path: url.pathname, cookie: request.headers.get("cookie") })
      if (url.pathname === "/auth/status") return Response.json({ configured: true })
      if (url.pathname === "/auth/login") {
        const body = await request.json() as { password: string }
        return body.password === "correct" ? Response.json({ session_id: "session-1" }) : new Response("", { status: 401 })
      }
      if (url.pathname === "/webui/bootstrap") return Response.json({
        ws_url: `ws://${url.host}/ws`, token: "socket-secret", api_token: "api-secret",
      })
      return new Response("", { status: 404 })
    },
  })
  const origin = `http://127.0.0.1:${server.port}`
  try {
    await expect(loginWithPassword(`${origin}/auth/login`, "wrong")).rejects.toThrow("Password refused")
    const cookie = await loginWithPassword(`${origin}/auth/login`, "correct")
    const connection = await fetchGatewayConnection(`${origin}/webui/bootstrap`, cookie, origin, "test", origin)
    expect(connection.wsUrl).toBe(`ws://127.0.0.1:${server.port}/ws?token=socket-secret&client_id=test`)
    expect(connection.apiUrl).toBe(origin)
    expect(requests.at(-1)).toEqual({ path: "/webui/bootstrap", cookie: "percival_session=session-1" })
  } finally { server.stop(true) }
})

test("installed bootstrap refuses a websocket on another origin before sending its token", async () => {
  const server = Bun.serve({ hostname: "127.0.0.1", port: 0, fetch: () => Response.json({
    ws_url: "ws://127.0.0.1:9/ws", token: "socket-secret", api_token: "api-secret",
  }) })
  const origin = `http://127.0.0.1:${server.port}`
  try {
    await expect(fetchGatewayConnection(`${origin}/webui/bootstrap`, "percival_session=session", origin, "test", origin))
      .rejects.toThrow("invalid ws_url")
  } finally { server.stop(true) }
})

test("installed transport creates a gateway-scoped chat and reconnects to it", async () => {
  const frames: Array<{ type: string; chat_id?: string; workspace_scope?: unknown }> = []
  let connections = 0
  const server = Bun.serve({
    hostname: "127.0.0.1", port: 0,
    fetch(request, server) {
      const url = new URL(request.url)
      if (url.pathname === "/webui/bootstrap") return Response.json({ ws_url: `ws://${url.host}/ws`, token: "ws-secret", api_token: "api-secret" })
      if (url.pathname === "/ws" && url.searchParams.get("token") === "ws-secret" && server.upgrade(request)) return
      return new Response("", { status: 401 })
    },
    websocket: {
      open(socket) { connections++; socket.send(JSON.stringify({ event: "ready", chat_id: "", client_id: "fixture" })) },
      message(socket, message) {
        const frame = JSON.parse(String(message)) as { type: string; chat_id?: string; workspace_scope?: unknown }
        frames.push(frame)
        if (frame.type === "new_chat") {
          socket.send(JSON.stringify({ event: "attached", chat_id: "gateway-chat" }))
          socket.close()
        }
      },
    },
  })
  const origin = `http://127.0.0.1:${server.port}`
  const client = new NanobotClient({
    resolveConnection: () => fetchGatewayConnection(`${origin}/webui/bootstrap`, "percival_session=session", origin, "test", origin),
    reconnectDelayMs: 5, onEvent: () => {}, onStatus: () => {},
  })
  try {
    client.connect()
    const deadline = Date.now() + 3000
    while (!frames.some((frame) => frame.type === "attach") && Date.now() < deadline) await Bun.sleep(10)
    expect(connections).toBeGreaterThanOrEqual(2)
    expect(frames[0]).toEqual({ type: "new_chat" })
    expect(frames).toContainEqual({ type: "attach", chat_id: "gateway-chat" })
  } finally { client.close(); server.stop(true) }
})

test("installed client refuses non-interactive input without exposing inherited credentials", async () => {
  const child = Bun.spawn(["bun", "src/index.ts", "--installed-gateway", "http://127.0.0.1:9"], {
    cwd: join(import.meta.dir, "../.."), stdin: "ignore", stdout: "pipe", stderr: "pipe",
    env: { ...process.env, NANOBOT_TUI_API_TOKEN: "inherited-secret" },
  })
  const [code, stdout, stderr] = await Promise.all([child.exited, new Response(child.stdout).text(), new Response(child.stderr).text()])
  expect(code).toBe(1)
  expect(stderr).toContain("interactive terminal")
  expect(stdout + stderr).not.toContain("inherited-secret")
})
