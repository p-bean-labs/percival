---
name: ak-sources
description: Ingest and deduplicate Acquired Knowledge sources, resume extraction by chunk, and preserve bundle backups.
---

# Acquired Knowledge sources

Use the authorized AK root and a single writer. If an expected bundle is
unavailable, follow `kg-maintenance` to confirm the active root and state.
Keep source IDs and chunk indexes with cited evidence.

<!-- skill: ak-onboard-source -->
## Ingest a source

Search likely title and author with `ak_source_search`, then call
`ak_source_ingest(src_path=...)` for an input you are authorized to read.
Access is subject to the active workspace policy. Record `source_id`,
`chunks_total`, `content_sha256` and `reused_existing`. Preview a chunk with
`ak_source_read(source_id, chunk_index=0)`.

For a batch, track the source ID for each input. SHA-256 deduplicates exact
files. Review similar titles and authors for semantic duplicates. Check
`ak_source_stats` and source metadata even when ingestion reuses a binary,
since extraction may still be incomplete. Document ingestion requires the
`markitdown` executable on the gateway. Image captions use the current
request's provider. Audio that the native tool cannot process returns
`unsupported_capability`.

<!-- skill: ak-atomize -->
## Resume extraction

Inspect `ak_source_list(kind="Source")` for `chunks_total` and
`chunks_atomized` and identify the missing indexes. Read each selected
chunk with `ak_source_read(source_id, chunk_index)`. For each useful chunk,
call `ak_note_write_extracted(source_id, chunk_index, title, body)` and
inspect `applied`. Repeating this operation leaves existing extracts intact.

Use `ak_source_search` to find up to three defensible lateral relationships
with notes from other Sources. Read enough to verify each relationship and
follow `kg-link`. Extraction already links to the original Source. Check
`ak_source_stats().partially_atomized` and report remaining indexes. A
deliberately sampled source may remain partially atomized.

<!-- skill: ak-commit-policy -->
## Preserve storage and backups

Keep binary payloads under `sources/` out of Git. A Git backup alone omits
those files. A complete backup preserves `notes/`, `sources/`,
`graphify-out/`, `.git/`, `log.md` and the archive. The AK layout uses no
legacy `_inbox/`. Keep paths and symlinks within the authorized workspace
and bundle. Use native mutations with their bundle lock and atomic file
replacement, and avoid concurrent manual edits.

For one-shot repair of legacy lateral links, inspect
`nanobot kg ak-migrate-lateral-links --json` on a verified copy before
adding an authorized `--apply`. Broken and cross-bundle targets are
reported and skipped. Preserve the source binaries throughout migration.
