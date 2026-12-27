# Percival Project Instructions

Use this file to record project conventions, important paths, and verification
commands. Percival reads it from the selected project. The agent's profile,
conversation history, and Dream memory live in its own workspace.

## Projects

The standard Docker installation keeps projects in `~/Work` on the host. Use
the gateway-visible **Project Root** and `create_project` when offered for a
new project. For existing work, use the selected directory for relative paths.
Keep project files with that project, including its own `AGENTS.md`.

## Knowledge and integrations

- Use Collective Memory (CM) for durable project notes and decisions, and
  Acquired Knowledge (AK) for sources and evidence linked to their source
  chunks. Follow the CM and AK skills listed in the session. The active
  workspace and configured bundle roots determine which notes and sources the
  tools see.
- Prefer authorized Docker MCP tools for external integrations when available.
  Manage those servers in **MCP containers**. Record any project-specific
  integration requirements here, with tool names and scope.

## Scheduling

- Follow the cron skill for reminders and scheduled actions. Use the `cron`
  tool to manage those jobs. Ordinary jobs normally deliver results to their
  originating chat or session.
- Use the agent workspace's `HEARTBEAT.md` for recurring checks that should only
  notify on an actionable result.
- If the user asks for a reminder, schedule it through `cron`. A memory entry
  alone cannot trigger a notification.
