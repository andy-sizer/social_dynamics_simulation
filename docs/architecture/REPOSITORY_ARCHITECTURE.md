# Social Dynamics Simulation — Software Repository Architecture

**Document ID:** PROJ-REPO-001  
**Status:** Confirmed and adopted  
**Original approval:** 18 December 2026  
**Current repository authority:** Git repository `andy-sizer/social_dynamics_simulation`

## 1. Purpose and authority

The repository is organised around the scientific model and its reproducible software artefacts, not around a single programming language. Python is the initial implementation. Rust and Julia remain possible future implementations; their presence as placeholders is not a commitment to build them before a demonstrated need.

Git is the canonical, version-controlled home for current software, technical documentation, scientific decisions, requirements, evidence registers, and project-control records. Historical migration records may describe earlier external working archives; those records are retained for provenance and do not override current Git documents, release tags, or merged decisions.

## 2. Governing principles

1. **One scientific specification, multiple implementations.** The model's scientific rules are specified independently of programming language. A language port must implement the same approved rules unless a separately approved scientific change is made.
2. **Shared conformance tests.** Common test cases and expected behaviours are maintained independently of language-specific unit tests. Each implementation must demonstrate conformance to the shared model contract.
3. **Performance benchmarking is separate from scientific correctness.** Benchmarks measure runtime, memory use, throughput and scaling. Passing a benchmark does not establish scientific validity; passing scientific tests does not establish performance.
4. **Language-specific dependency management.** Each implementation manages its own toolchain and dependencies (`requirements.txt`, `pyproject.toml`, `Cargo.toml`, `Project.toml`, as appropriate).
5. **Add languages only when justified.** Python is the starting implementation. Rust or Julia should be added only when profiling, deployment needs, maintainability, or a clear scientific/computational benefit justifies the cost.

## 3. Adopted repository structure

```text
social_dynamics_simulation/
├── README.md
├── .github/
│   └── workflows/
├── docs/
│   ├── project-governance/
│   ├── research-direction/
│   ├── scientific-model/
│   ├── architecture/
│   ├── testing/
│   ├── api-contracts/
│   ├── release-notes/
│   └── archive/
├── implementations/
│   ├── python/
│   │   ├── src/
│   │   ├── tests/
│   │   └── benchmarks/
│   ├── rust/
│   └── julia/
├── shared/
│   ├── configurations/
│   ├── test-cases/
│   └── reference-results/
├── experiments/
│   ├── designs/
│   ├── results/
│   └── analysis/
└── benchmarks/
    ├── workloads/
    └── reports/
```

This is the current logical organisation. Actual files and workflows in Git are authoritative; examples in historical records may show earlier layouts.

Rust and Julia directories begin as brief placeholders. Do not create empty projects, dependencies or speculative code until there is a justified need.

## 4. Model and implementation versioning

Keep three concepts distinct:

- **Scientific model release:** the approved model specification and rules, as specified by the current V3 scientific model.
- **Implementation:** the language-specific realisation of that model, e.g. Python.
- **Implementation release/build:** a specific tested and reproducible software release of that implementation.

A future Rust or Julia implementation of a model release must target the same scientific specification and pass shared conformance tests. A change to scientific assumptions requires its own model decision and version change; it must not be hidden inside a language port.

## 5. Version control and release workflow

- `main` contains approved stable material.
- Create a working branch for each bounded development or migration task.
- Before opening or merging a PR, fetch and incorporate the latest target branch; resolve conflicts, inspect the diff and run relevant checks. Re-fetch the target immediately before merge. The mandatory procedure is in [Git branch synchronisation policy](../project-governance/GIT_BRANCH_SYNCHRONISATION_POLICY.md).
- Use immutable release tags for the current V3 model release and publish GitHub Releases against verified tags.
- Preserve frozen model releases unchanged. New model work starts from an explicitly selected baseline and a separate branch.
- Keep the workflow deliberately simple; do not introduce permanent integration branches without a demonstrated need.

## 6. Documentation and project records

Markdown is the preferred authoritative format for project documentation. DOCX/PDF may be derivatives, but must not silently supersede a controlled Markdown master.

Current documents, decisions, requirements, evidence and project-control records are indexed from [docs/README.md](../README.md). Each material decision should have a unique identifier, date, status, rationale, source and affected-document references. Superseded records remain in `docs/archive/` with their historical status made explicit.

## 7. Acceptance checks for future implementations

A second implementation is not considered equivalent merely because it runs. It must:

- identify the exact scientific model specification and release it implements;
- pass shared conformance cases, including edge cases and resource/accounting invariants;
- demonstrate seeded/reproducible behaviour to the extent defined by the model contract;
- report numerical or stochastic differences and accepted tolerances;
- provide independent performance measurements under shared benchmark workloads.

## 8. Decision record

**PROJ-REPO-001 — CONFIRMED, 18 December 2026.** Adopt the language-neutral, multi-implementation repository architecture. Start with Python; reserve Rust and Julia placeholders; apply the five governing principles and separate scientific model releases from implementation releases.

**Provenance:** Explicit user approval in the Social Dynamics Simulation discussion on 18 December 2026.

## 9. Change history

| Version | Date | Change |
|---|---|---|
| 1.0 | 18 Dec 2026 | Initial approved repository architecture and five governing principles. |
| 1.1 | 20 Dec 2026 | Reconciles the original project architecture with the actual Git repository, makes Git the canonical home for project records, and adds the mandatory branch-synchronisation and documentation-control workflow. |
| 1.2 | 25 Dec 2026 | Clarifies the public-facing authority statement and distinguishes current project workflow from historical migration records. |


## 9. Retired implementation lines — 2 January 2027

V1/V2 are no longer maintained implementation lines in this repository. The maintained product source, tests, benchmarks and release records target V3. Earlier source remains recoverable from Git history; historical scientific findings and dataset provenance are summarised in docs/scientific-model/HISTORICAL_EXPLORATORY_RESEARCH_AND_DATASETS.md. V3 schema/version compatibility identifiers remain only where they are part of an actual V3 data contract.
