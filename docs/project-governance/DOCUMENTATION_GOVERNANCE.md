# Documentation governance

**Status:** Current project-governance policy

## Authority and source of truth

The Git repository is the authoritative, version-controlled home for current project documentation, scientific decisions, specifications, plans, research reports, release records, source code, tests, and experiment definitions.

Historical records may describe earlier working archives or migration procedures. Those references are retained for provenance and do not establish current project authority or workflow.

## Change control

1. Make documentation changes on a dedicated branch, not directly on `main`.
2. Before creating or updating a branch, fetch and synchronise with the latest target branch.
3. Before opening a pull request, recheck the target branch and incorporate its latest changes; resolve conflicts explicitly.
4. Use pull requests for reviewable changes. Run applicable checks and inspect the resulting diff.
5. Merge only after checks pass and the change is approved by the project maintainer.
6. Record meaningful decisions with date, status, rationale, alternatives, source, and consequences.
7. Do not silently rewrite historical records. Correct stale status by adding a dated correction or superseding record, preserving the original evidence.
8. Never claim a document has been migrated or verified until its Git path and contents have been checked.

## Document status vocabulary

- **Approved:** explicitly accepted for use.
- **Provisional:** a working direction or hypothesis, not an implementation mandate.
- **Proposed:** awaiting decision or review.
- **Superseded:** replaced by a later record; retained for traceability.
- **Historical:** retained as evidence of prior work.
- **Frozen:** not to be changed except through an explicitly authorised successor process.

## Single-source rule

Edit the canonical Git copy of current controlled documents. Superseded or historical copies may be retained for provenance, but must be clearly labelled and must not be presented as current instructions.

## Migration and preservation principles

- Preserve source filenames, dates, authorship and provenance where known, and substantive historical content.
- Preserve historical records and version boundaries.
- Do not import duplicates blindly; compare against existing repository files.
- Do not commit large binary archives or raw result datasets without an explicit decision on size, reproducibility, licensing, and long-term storage. Prefer documented provenance and stable release artefacts where appropriate.
- Keep V1 and frozen V2 baselines immutable.
- Maintain an inventory mapping retained historical material to its Git location or disposition.

## Publication boundary

Public-facing documentation should describe the project, its scientific and software status, contribution process, and applicable licences. Private working tools, account-specific workflows, credentials, and temporary transfer paths are not part of the project's public interface.


## Active documentation storage decision — 28 December 2026

The project owner confirmed that GitHub is the authoritative persistent record for active V3 documentation. The ChatGPT Library is optional reference/archive storage and is not a required publication destination. Routine Library uploads and Library master-register synchronisation are therefore not project completion requirements.

The canonical Git copies of controlled documents and registers govern active work. Apply the change-control rules above: dedicated branch, synchronised base, review-ready pull request, applicable checks, and explicit owner approval before merge. See `GITHUB_AUTHORITATIVE_DOCUMENTATION_DECISION_2026-12-28.md`.
