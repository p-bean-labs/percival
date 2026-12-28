---
name: cm-notes
description: Find and maintain Collective Memory notes, reconcile hash-checked edits, and capture useful session context.
---

# Collective Memory notes

Use the tools exposed to the current session and one writer per bundle.
Native tools operate on the resolved CM root. For a legacy MCP-only setup,
use the configured server's tools. If the expected bundle is unavailable,
check its path and readiness with `kg-maintenance` before creating notes.

<!-- skill: cm-overview -->
## Find and inspect notes

`cm_notes_search(query)` searches literally and case-insensitively without
ripgrep. Read plausible matches with `cm_notes_read(id)`. Use `cm_note_history`
to inspect the Git history. Use `kg-link` for relationships and
`kg-maintenance` for health, graph and storage checks.

`memory_aging_candidates` proposes candidates. `memory_set_lifecycle` and
`memory_flag_for_review` change policy. `memory_set_protected` and
`memory_resolve_review` require a human decision. Use `asset_get_path`
to resolve an existing asset path.

<!-- skill: cm-notes-write -->
## Create or update a note

1. Search for duplicates with `cm_notes_search` and read candidates with
   `cm_notes_read`.
2. Re-read an existing note immediately before editing. For a frontmatter-only
   patch, pass the returned `body_hash` as `expected_body_hash`. To edit the
   body or the whole note, pass `content_hash` as `expected_content_hash`.
   On a CAS mismatch, re-read and reconcile the changes before retrying.
3. Send the applicable fields to `cm_notes_write` (`id`, `body`,
   `frontmatter_patch`, expected hash and `reason`). A new note has no
   prior hash. Verify the returned frontmatter for the supported patch.
4. Link only when a real relationship exists. Use `kg-link` to choose it.

`cm_memory_enrich` proposes summary, tags and supersedes with the provider,
model and generation settings for the current turn. It edits frontmatter
using body-hash CAS. Without an active runtime it reports
`runtime_unavailable` without writing. Inspect `written`, `skipped` or
`error` before considering a retry.

<!-- skill: cm-capture-session -->
## Capture a session

Review notes created or updated during the session and identify missing
context. Use `memory_link` for genuine relationships. Call `memory_stats()`
once for `orphans` and
`untriaged_inbox`. Standalone notes can be legitimate.

Check asset paths before attaching with `memory_attach`. Keep drafts tagged
in `notes/` until there is a human decision to archive. Present candidates
for review. Use `memory_forget` to move an approved note to `_archive/`.
