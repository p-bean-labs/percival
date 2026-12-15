import type { AppOptions, NanobotTui as NanobotTuiApp } from "./app"

if (process.argv.slice(2).join(" ") === "--render-mermaid") {
  const { runDiagramWorker } = await import("./rendering/mermaid/worker")
  await runDiagramWorker()
  process.exit(0)
}

// Initialize OpenTUI before the UI graph. A compiled async cycle otherwise
// exposes an uninitialized CliRenderer binding. The raster child exits above.
await import("@opentui/core")
const { NanobotTui, sessionExitMessage } = await import("./app")
const { loginWithPassword, promptInstancePassword } = await import("./client/instance-login")
const { desktopConnectionSource } = await import("./platform/desktop")

if (process.argv.slice(2).join(" ") === "--desktop-protocol") {
  process.stdout.write("1\n")
  process.exit(0)
}
const args = process.argv.slice(2)
let installedOrigin = ""
if (args[0] === "--installed-gateway") {
  try {
    if (args.length !== 2) throw new Error()
    const url = new URL(args[1] || "")
    if (url.protocol !== "http:" || !["127.0.0.1", "[::1]"].includes(url.hostname)
      || !url.port || url.username || url.password || url.pathname !== "/" || url.search || url.hash) throw new Error()
    installedOrigin = url.origin
  } catch {
    process.stderr.write("Invalid installed gateway address. Run percival through the installer-provided launcher.\n")
    process.exit(2)
  }
} else if (args.length) {
  process.stderr.write("Invalid TUI arguments. Run percival through the installer-provided launcher.\n")
  process.exit(2)
}
const desktop = installedOrigin ? undefined : desktopConnectionSource()

// Keep in sync with _TUI_DETACH_EXIT_CODE in nanobot/cli/tui_launcher.py.
const TUI_DETACH_EXIT_CODE = 90

function themePreference(): AppOptions["theme"] {
  const value = process.env.NANOBOT_TUI_THEME?.trim() || "auto"
  if (value === "auto" || value === "dark" || value === "light") return value
  throw new Error("NANOBOT_TUI_THEME must be auto, dark, or light")
}

const workspace = installedOrigin ? "" : process.env.NANOBOT_TUI_WORKSPACE?.trim() || ""
const bootstrapUrl = installedOrigin ? `${installedOrigin}/webui/bootstrap` : process.env.NANOBOT_TUI_BOOTSTRAP_URL?.trim() || ""
const loginUrl = installedOrigin ? `${installedOrigin}/auth/login` : process.env.NANOBOT_TUI_LOGIN_URL?.trim() || ""
const wsUrl = installedOrigin ? "" : process.env.NANOBOT_TUI_WS_URL?.trim() || ""
const healthUrl = installedOrigin ? "" : process.env.NANOBOT_TUI_HEALTH_URL?.trim() || ""
const gatewayStopCommand = process.env.NANOBOT_TUI_GATEWAY_STOP_COMMAND?.trim()
  || "nanobot gateway stop"
if (!desktop && !bootstrapUrl && !wsUrl) {
  throw new Error("NANOBOT_TUI_BOOTSTRAP_URL or NANOBOT_TUI_WS_URL is required")
}
let bootstrapSessionCookie = ""
if (!desktop && bootstrapUrl) {
  if (!loginUrl) throw new Error("NANOBOT_TUI_LOGIN_URL is required")
  let password = ""
  try {
    password = await promptInstancePassword()
    bootstrapSessionCookie = await loginWithPassword(loginUrl, password)
  } catch (error) {
    if (!installedOrigin) throw error
    const message = error instanceof Error ? error.message : "Could not connect to the gateway."
    process.stderr.write(`${message.includes("password is not initialized") ? "Instance password is not initialized. Complete or resume the Percival installation." : message}\n`)
    process.exit(1)
  } finally {
    password = ""
  }
}
const options: AppOptions = {
  ...(desktop ? { resolveConnection: desktop.resolve, desktopGatewayId: desktop.gatewayId } : bootstrapUrl
      ? {
        bootstrapUrl,
        bootstrapSessionCookie,
        healthUrl: healthUrl || undefined,
      }
    : { wsUrl }),
  installedGateway: Boolean(installedOrigin),
  apiUrl: installedOrigin || process.env.NANOBOT_TUI_API_URL?.trim() || "",
  apiToken: installedOrigin ? "" : process.env.NANOBOT_TUI_API_TOKEN?.trim() || "",
  chatId: installedOrigin ? undefined : process.env.NANOBOT_TUI_CHAT_ID?.trim() || undefined,
  model: process.env.NANOBOT_TUI_MODEL?.trim() || "unknown model",
  modelPreset: process.env.NANOBOT_TUI_MODEL_PRESET?.trim() || "default",
  workspace,
  version: process.env.NANOBOT_TUI_VERSION?.trim() || "dev",
  access: process.env.NANOBOT_TUI_ACCESS?.trim() || "workspace access",
  theme: themePreference(),
  onDetach: (chatId) => {
    process.exitCode = installedOrigin ? 0 : TUI_DETACH_EXIT_CODE
    process.stdout.write("Detached; the agent continues in the background.\n")
    if (installedOrigin) {
      process.stdout.write("Reconnect with percival and select your conversation with /sessions.\n")
      return
    }
    if (!desktop && chatId) process.stdout.write(sessionExitMessage(chatId))
    process.stdout.write(desktop ? "Desktop remains running. Reconnect with nanobot.\n" : `Stop it with: ${gatewayStopCommand}\n`)
  },
  onExit: (chatId) => {
    process.stdout.write(installedOrigin ? "Reconnect with percival and select your conversation with /sessions.\n" : desktop ? "Disconnected from Desktop; its backend remains running.\n" : sessionExitMessage(chatId))
  },
}

let app: NanobotTuiApp | undefined
let shuttingDown = false

const shutdown = (code = 0) => {
  if (shuttingDown) return
  shuttingDown = true
  app?.stop()
  process.exitCode = code
}

for (const signal of ["SIGHUP", "SIGINT", "SIGTERM"] as const) {
  process.once(signal, () => shutdown())
}
process.once("exit", () => app?.stop())
process.once("uncaughtException", (error) => {
  shutdown(1)
  process.stderr.write(installedOrigin ? "Percival terminal failed. Check the gateway and run percival again.\n" : desktop ? "Desktop terminal connection failed. No backend was started.\n" : `${error instanceof Error ? error.stack || error.message : String(error)}\n`)
})
process.once("unhandledRejection", (error) => {
  shutdown(1)
  process.stderr.write(installedOrigin ? "Percival terminal failed. Check the gateway and run percival again.\n" : desktop ? "Desktop terminal connection failed. No backend was started.\n" : `${error instanceof Error ? error.stack || error.message : String(error)}\n`)
})

try {
  app = await NanobotTui.create(options)
} catch (error) {
  const message = error instanceof Error ? error.message : String(error)
  if (message.includes("Failed to initialize OpenTUI render library") && message.includes("failed to map segment")) {
    process.stderr.write("The terminal library could not be loaded. Set TMPDIR to a writable directory that permits execution, then run percival again.\n")
    process.exit(1)
  }
  throw error
}
if (shuttingDown) app.stop()
else await app.start()
