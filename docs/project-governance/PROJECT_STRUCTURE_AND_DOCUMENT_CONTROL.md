# Social Dynamics Simulation — Project Structure and Document Control

**Status:** Current controlled project-structure record  
**Supersedes:** Earlier project-structure records where their storage-authority statements conflict with the Git repository decision.

## 1. Project identity

The sole current project name is **Social Dynamics Simulation**. Use it in current documentation, folder labels, reports, metadata and correspondence.

Do not use former project titles as current names. Where an earlier title appears inside historical source or archived records and changing it would damage provenance, preserve the original content and describe the archive neutrally in current administrative material.

## 2. Current implementation scope

The maintained product and active development line is V3. Earlier V1 and V2 implementations are retired from the maintained repository tree: their executable source, tests, experiment runners, benchmarks, release-specific documentation and CI workflows are not supported or run by current CI. Earlier source remains recoverable from Git history, while original research datasets remain in the retained Library archive.

V3 schema and checkpoint compatibility identifiers that describe actual V3 input/output contracts are not historical model implementations and remain valid where required. The version-neutral historical research record is in docs/scientific-model/HISTORICAL_EXPLORATORY_RESEARCH_AND_DATASETS.md.

## 3. Canonical project structure

The Git repository `andy-sizer/social_dynamics_simulation` is the canonical version-controlled home for source, tests, benchmarks, experiments, scientific documentation, decisions, requirements and project records.

The current top-level structure is:

- `docs/project-governance/` — document control, decision registers, migration records and project governance.
- `docs/research-direction/` — research themes, provisional design notes and model-development direction.
- `docs/scientific-model/` — scientific specifications, evidence, diagnostics and experiment reports.
- `docs/architecture/` — software and model architecture.
- `docs/testing/` and `docs/api-contracts/` — test strategy, contracts and validation.
- `docs/release-notes/` and `docs/archive/` — release records and immutable historical material.
- `implementations/python/` — current Python implementation, tests and benchmarks.
- `implementations/rust/` and `implementations/julia/` — future implementation placeholders.
- `shared/`, `experiments/` and `benchmarks/` — shared configurations/test cases, reproducible studies and performance workloads.

The repository tree, not an older directory map, determines current paths.

## 4. Documentation policy

Markdown is the preferred authoritative documentation format. DOCX/PDF may be optional derivatives; RTF is not a master. A derivative must never silently supersede its Markdown source.

The [documentation index](../README.md) links to canonical current documents. The [V3 master register](V3-DOC-007_Master_Decision_Requirements_Document_Register.md) and [V3 decision/requirements ledger](V3-DEC-REG-001_Decision_and_Requirements_Register.md) retain their distinct functions.

## 5. Decision and publication control

For each substantive project discussion:

1. Identify new decisions, requirement changes, corrections and unresolved issues.
2. Record each material decision with a unique ID, date, status, rationale, source and affected documents.
3. Update the relevant decision register, master document register and affected documents.
4. Commit changes to Git on a working branch and submit a pull request.
5. Fetch and incorporate the latest target branch before review/merge; resolve conflicts and run relevant checks.
6. Immediately before merge, re-fetch the target branch and repeat synchronisation if it has advanced.
7. Verify the merge commit and update release/change records.

Never infer acceptance or invent missing decision details. Mark unknown provenance as unverified and leave it open.

## 6. Authority and archive policy

Git is the canonical current project record. Historical external archives may be retained for provenance and auditability, but they are not independent writable masters and do not override current Git documents, release tags, or merged decisions.

No historical archive item should be deleted merely because a Git counterpart has been created. Retention or retirement must follow an explicit disposition decision.

Historical status statements must remain identifiable as historical. Current release state is determined by verified Git commits, tags, GitHub Releases and current controlled documents.

## 7. Relationship to historical project organisation

Earlier project records grouped material beneath V1, V2, V3 and a project metadata area. The V3 document plan included numbered subject areas and separate documentation/source roots. Those structures remain part of the project's historical record, but do not define the current Git path map. Current Git locations are defined by the repository tree and its documentation index.


## 11. Retirement of earlier implementations — 2 January 2027

The project owner approved retiring V1/V2 from the maintained source space. The V3 integration tree now excludes their source packages, historical source snapshots, V2-specific tests, runners, benchmarks, experiment workflows and release-specific documentation. Git history is preserved; this is not a rewrite of prior commits. The compact version-neutral research record and dataset checksums remain in Git, while the original data archives remain in Library storage. This section supersedes earlier statements in this document that V2 code or tests remain part of the supported Python package.
