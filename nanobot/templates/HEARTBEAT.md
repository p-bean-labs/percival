# Percival Heartbeat

<!--
When gateway.heartbeat.enabled is true, the Percival gateway registers a
protected job that checks this file in the agent workspace.

Add one bullet per recurring check under Active Tasks. Name the project or
integration, the data to check, and the condition that warrants a notification.
Use gateway-visible paths for project files. Background runs have their own
scope, so include the project explicitly. Use scoped, read-only checks by
default and specify any authorized follow-up action in the task.

Use the tools available to the background turn, including connected Docker MCP
tools for external checks. Report a relevant access or capability failure as
such. The gateway skips an empty task list and evaluates completed runs before
sending notifications.

Remove completed or retired checks. Use the cron tool for explicit reminders
and scheduled actions that need their own cadence.
-->

## Active Tasks

<!-- Add recurring checks here. -->
