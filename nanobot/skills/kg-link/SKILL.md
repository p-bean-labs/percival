---
name: kg-link
description: Choose semantic links between notes within Collective Memory or Acquired Knowledge.
---

# Link knowledge within a bundle

Identify the active bundle and read both endpoints when they exist. Use the
first relation that applies, in this order (D65):

1. `supersedes` means the origin replaces an obsolete target. Store it in
   frontmatter. Any archival is a separate decision.
2. `contradicts` means both notes retain value and their claims conflict.
   Store it in the note body.
3. `derived_from` records extraction, synthesis or specialization. Store it
   in frontmatter.
4. `related` records genuine context or navigation. Store it in the body.

Use links for real relationships, regardless of orphan or isolation counts.
Inspect per-edge results before retrying a batch. Earlier edges can succeed
before a later failure.

<!-- skill: cm-link -->
## Collective Memory

Read existing notes with `cm_notes_read(id)`. Call
`memory_link(from_id, to_id, relation)`. Forward references are supported.
`memory_batch_link` accepts `edges` or aligned `from_ids`, `to_ids` and
`relations` arrays. Archive a superseded note with `memory_forget` only
after a separate human decision.

<!-- skill: ak-link -->
## Acquired Knowledge

Confirm the origin is a Source or ExtractedNote in AK. Use `ak_source_list`
for metadata, `ak_source_read(source_id, chunk_index)` for a Source chunk and
`ak_source_search` to find notes by text. Forward targets must belong to the
same AK bundle. Keep lateral `related` and `contradicts` in the body's
`## Links` section. Extraction already creates `derived_from` to the Source.

Call `ak_note_link(from_id, to_id, relation)`, inspect `applied`, and use
`ak_note_batch_link` for multiple edges. A fresh derived graph, when needed
and authorized, is a separate operation covered by `kg-maintenance`.
