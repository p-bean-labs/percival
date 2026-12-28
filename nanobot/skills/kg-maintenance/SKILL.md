---
name: kg-maintenance
description: Diagnose Collective Memory and Acquired Knowledge readiness and rebuild a selected derived graph with authorization.
---

# Inspect and maintain knowledge bundles

Use the gateway's effective config, environment, user and mounts. Run
`nanobot kg readiness --json` for the effective mode, each bundle's state
and path, and the separate graph status. `nanobot kg doctor --json`
inspects both bundles and their graph artifacts. Pass `--config <path>`
and `--workspace <path>` immediately after `kg` when selecting a different
config or project. The native root comes from the bundle's environment
override, then the KG config, then the effective workspace.

A ready bundle can be empty or have a missing graph. Report a disabled,
absent, incomplete or inaccessible bundle as such. Inspect and reconcile
an incomplete layout before any initialization or rebuild. Provisioning,
repair and migration require their own authorization and a single writer
per bundle.

<!-- skill: cm-audit-health -->
## Inspect Collective Memory

Call `memory_stats(include_storage=False)` for notes, orphans, distributions,
inbox, recent writes, protection, cold notes, pending review and graph
health. The 50 most recent writes are ordered by mtime. Filter timestamps
locally for the session window. When present, `orphans`, `cold_count` and
`excluded_permanent` together account for disconnected notes. Some
orphans are legitimate.

Treat `pending_review_ids` and `flagged_by_kind` as a human review queue.
`memory_flag_for_review` needs an actual note ID. Respect human protection
and review decisions. `graph_health.last_build` is the artifact mtime.
Use either `memory_stats(include_storage=True)` or `memory_storage_stats()`
for storage. `memory_repo_maintenance()` defaults to dry-run. Inspect its
report before any authorized GC.

<!-- skill: ak-audit-health -->
## Inspect Acquired Knowledge

Use `ak_source_stats` to check `sources_total`, `extracted_total`,
`partially_atomized`, `orphan_extracted`, `laterally_isolated` and
`broken_file_path`. Compare `chunks_total` and `chunks_atomized` before
resuming extraction. An orphan extract has an invalid Source reference.
A laterally isolated note may still have a valid Source. Use
`ak_get_laterally_isolated_notes` for review candidates and link only where
justified. Investigate missing binaries in `sources/` and consult the
bundle's Git history before taking action. Keep cache and telemetry
separate from canonical notes and source backups.

<!-- skill: cm-rebuild-graph -->
## Rebuild the Collective Memory graph

`graph_neighbors`, `graph_shortest_path` and `memory_stats().graph_health`
inspect existing derived data. Note changes do not refresh it. Confirm the
selected root with `nanobot kg bundle path cm` using the same config and
workspace as the rebuild. If using `--bundle-root <parent-or-bundle>`,
pass it to both `bundle path cm` and `graph rebuild cm` and inspect that
root with `doctor`.

When a fresh graph is needed and writing there is authorized, run
`nanobot kg graph rebuild cm --json`. The deterministic builder locks
the bundle and atomically replaces `graphify-out/graph.json`. Review
`nodes`, `edges`, `edges_collapsed`, `edges_dangling` and `dangling_edges`
in the report. Investigate dangling targets before proposing new links.

<!-- skill: ak-rebuild-graph -->
## Rebuild the Acquired Knowledge graph

Inspect `ak_source_stats` or `ak_graph_neighbors` for read-only work. Source
and note changes do not refresh the graph. Confirm the selected root with
`nanobot kg bundle path ak` using the same config and workspace as the
rebuild. If using `--bundle-root <parent-or-bundle>`, pass it to both
`bundle path ak` and `graph rebuild ak` and inspect that root with `doctor`.

When a fresh graph is needed and writing there is authorized, run
`nanobot kg graph rebuild ak --json`. The deterministic builder locks
the bundle and atomically replaces `graphify-out/graph.json`. Review
`nodes`, `edges`, `edges_collapsed`, `edges_dangling` and `dangling_edges`
in the report. Investigate dangling targets before proposing new links.
