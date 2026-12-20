# Documentation governance

**Effective from:** V2.0.7 documentation migration (proposed; becomes operational when this PR is merged).

## Authority and source of truth

The Git repository is the intended authoritative, version-controlled home for project documentation, scientific decisions, specifications, plans, research reports, release records, source code, tests and experiment definitions.

The ChatGPT Library is a transitional source/archive during migration. It is not to be treated as an independent writable master once a document has been migrated and verified in Git.

## Change control

1. Make documentation changes on a dedicated branch, not directly on `main`.
2. Before creating or updating a branch, fetch/synchronise with the latest target branch.
3. Before opening a PR, recheck the target branch and incorporate its latest changes; resolve conflicts explicitly.
4. Use pull requests for reviewable changes. Run applicable checks and inspect the resulting diff.
5. Merge only after checks pass and the change is approved.
6. Record meaningful decisions with date, status, rationale, alternatives and consequences.
7. Do not silently rewrite historical records. Correct stale status by adding a dated correction or superseding record, preserving the original evidence.
8. Never claim a document has migrated until its Git path and contents have been verified.

## Document status vocabulary

- **Approved:** explicitly accepted for use.
- **Provisional:** a working direction or hypothesis, not an implementation mandate.
- **Proposed:** awaiting decision or review.
- **Superseded:** replaced by a later record; retained for traceability.
- **Historical:** retained as evidence of prior work.
- **Frozen:** not to be changed except through an explicitly authorised successor process.

## Single-source rule

After a document has been migrated and verified, edit its Git copy only. Do not independently edit the Library copy. If a correction is needed during transition, make it in Git and record the Library copy as stale or archived until retirement.

## Migration principles

- Preserve source filenames, dates, authorship/provenance where known, and substantive content.
- Preserve historical records and version boundaries.
- Do not import duplicates blindly; compare against existing repository files.
- Do not commit large binary archives or raw result datasets without an explicit decision on size, reproducibility, licensing and long-term storage. Prefer documented provenance and stable release artifacts where appropriate.
- Keep V1 and frozen V2 baselines immutable.
- Maintain an inventory mapping each Library item to its Git destination or disposition.

## Operational limitation

The migration is staged. Until the migration audit is complete and approved, the Library remains the archive of record for items not yet transferred. This governance note does not imply that all Library content has already migrated.
