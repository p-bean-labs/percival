/** Authenticate a native TUI process without exporting the human password. */
export async function loginWithPassword(loginUrl: string, password: string): Promise<string> {
  let statusResponse: Response | null = null
  try {
    const statusUrl = new URL("/auth/status", loginUrl).toString()
    statusResponse = await fetch(statusUrl, { cache: "no-store", redirect: "error" })
  } catch {
    // Login below reports the actionable connection failure.
  }
  if (statusResponse?.ok) {
    let status: unknown = null
    try {
      status = await statusResponse.json()
    } catch {
      // Login below reports malformed/unsupported status responses.
    }
    if (status && typeof status === "object" && "configured" in status
      && (status as { configured?: unknown }).configured === false) {
      throw new Error("instance password is not initialized; run `nanobot auth init` on the gateway host")
    }
  }
  let response: Response
  try {
    response = await fetch(loginUrl, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ password }),
      cache: "no-store",
      redirect: "error",
    })
  } catch {
    throw new Error("Gateway unavailable. Check that the installed Percival gateway is running, then try again.")
  }
  if (!response.ok) {
    if (response.status === 401 || response.status === 403) throw new Error("Password refused. Check the instance password and try again.")
    throw new Error(`Gateway login failed (HTTP ${response.status}). Check the installation and try again.`)
  }
  let payload: unknown
  try {
    payload = await response.json()
  } catch {
    throw new Error("gateway login response is invalid")
  }
  if (!payload || typeof payload !== "object" || !("session_id" in payload)) {
    throw new Error("gateway login response is invalid")
  }
  const sessionId = (payload as { session_id?: unknown }).session_id
  if (typeof sessionId !== "string" || !/^[A-Za-z0-9_-]+$/u.test(sessionId)) {
    throw new Error("gateway login response is invalid")
  }
  return `percival_session=${sessionId}`
}

/** Read a password without terminal echo before the renderer enters raw mode. */
export async function promptInstancePassword(): Promise<string> {
  const input = process.stdin
  if (!input.isTTY || !process.stdout.isTTY) {
    throw new Error("Instance password requires an interactive terminal. Open a terminal or connect with SSH using a TTY, then run percival again.")
  }
  const wasRaw = input.isRaw
  input.setRawMode(true)
  input.setEncoding("utf8")
  input.resume()
  process.stdout.write("Instance password: ")

  return await new Promise<string>((resolve, reject) => {
    let value = ""
    let settled = false
    const finish = (error?: Error) => {
      if (settled) return
      settled = true
      input.off("data", onData)
      for (const signal of signals) process.off(signal, onSignal)
      input.setRawMode(wasRaw)
      input.pause()
      process.stdout.write("\n")
      if (error) reject(error)
      else resolve(value)
    }
    const signals = ["SIGHUP", "SIGINT", "SIGTERM"] as const
    const onSignal = () => finish(new Error("Login cancelled."))
    for (const signal of signals) process.once(signal, onSignal)
    const onData = (chunk: string | Buffer) => {
      const text = typeof chunk === "string" ? chunk : chunk.toString("utf8")
      for (const character of text) {
        if (character === "\u0003") {
          finish(new Error("login cancelled"))
          return
        }
        if (character === "\r" || character === "\n") {
          finish()
          return
        }
        if (character === "\u007f" || character === "\b") {
          value = Array.from(value).slice(0, -1).join("")
        } else if (character === "\u0015") {
          value = ""
        } else if (character >= " ") {
          value += character
        }
      }
    }
    input.on("data", onData)
  })
}
