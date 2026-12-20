# Archived Library snapshot: V2.0.5 version-control decision

**Archive purpose:** Preserve the original Library record as historical evidence.  
**Status:** Historical snapshot; not a current release or readiness statement.  
**Supersession:** Later Git release records, tags, tests and current project decisions take precedence. Preserve the source text below without rewriting its historical claims.

---

# V2 version-control decision — 2026-12-18

## V2.0.5-VER-001 — Freeze V2.0.4; next model version is V2.0.5

- **Date:** 2026-12-18
- **Status:** Approved; controlling version decision
- **Decision:** V2.0.4 is closed to further model changes. The next model version will be V2.0.5. All new model changes must be made in a separate V2.0.5 working branch/package and must not be applied to, or represented as part of, V2.0.4.
- **Baseline rule:** Preserve V2.0.4 source, tests, experiment outputs, reports and release package unchanged as the frozen reference baseline. Preserve V1 and all earlier V2 releases unchanged as well.
- **Scope clarification:** This decision closes V2.0.4 to model changes. Any proposed correction to V2.0.4 itself must be treated as a separately authorised maintenance exception, not silently folded into the release. New model development belongs in V2.0.5.
- **Rationale:** Maintain reproducible release boundaries and prevent post-release changes from invalidating the V2.0.4 evidence.
- **Source conversation:** User instruction in Social Dynamics Simulation project conversation, 2026-12-18: “The next version will be 2.0.5. Two point 2.0.4 is closed for changes to the model.”
- **Affected artefacts:** V2 release governance; V2.0.4 release status and decision history; future V2.0.5 source, tests, experiment plan and documentation.

## Required handling for future work

1. Treat the published V2.0.4 source package and its evidence archive as immutable inputs.
2. Create V2.0.5 as a separate version; do not overwrite V2.0.4 files.
3. Record each V2.0.5 model change with an identifier, date, rationale, source, affected modules and tests.
4. Where a V2.0.5 change is based on V2.0.4 findings, cite the relevant V2.0.4 report and preserve the distinction between prior evidence and new results.

## Repository and release-baseline implementation decisions — 2026-12-18

### V2.0.4 baseline publication sequence

- **Status:** Approved workflow; execution pending until source and required runtime data are committed and verified.
- **Repository:** `https://github.com/andy-sizer/social_dynamics_simulation` (GitHub account: `andy-sizer`).
- **Baseline source:** Add the complete V2.0.4 execution environment to `main`, including the Python implementation, supporting modules, tests, runtime configuration/data files, and dependency specification required to reproduce the release.
- **Evidence distinction:** Preserve the V2.0.4 experiment evidence archive and reports as immutable baseline evidence. Include reproducibility-critical inputs/reference data in the repository; do not indiscriminately commit bulky generated outputs where a stable archive or release asset is more appropriate. Record exactly what is included and where.
- **Release boundary:** Once the complete source tree and required data are committed and verified on `main`, create the immutable `v2.0.4` release tag/release at that exact commit. Do not tag the current repository-structure-only commit as V2.0.4.
- **Engineering branch:** Create `work/v2.0.5` from the exact V2.0.4 release commit. All V2.0.5 engineering changes take place on that branch; V2.0.4 remains frozen.
- **Verification:** Before declaring the baseline ready, inspect the committed tree, install declared dependencies in a clean environment where feasible, run the V2.0.4 test suite, and record test outcomes and any environment limitations. Verify the tag and branch point to the intended commit.

### Language-neutral repository architecture

The repository structure adopted for the project is language-neutral, even though Python is the initial implementation. Rust and Julia directories are placeholders for possible future implementations, not commitments to implement either language now. The five governing principles are:

1. Maintain one scientific specification with the possibility of multiple language implementations.
2. Use shared conformance tests to check that implementations satisfy the same scientific and behavioural contracts.
3. Keep performance benchmarking distinct from scientific correctness testing.
4. Keep dependency management specific to each implementation language.
5. Introduce another implementation language only when there is a demonstrated justification.

The repository separates scientific/design documentation, language-specific implementations, shared configurations and test cases, experiments, and benchmark workloads/reports. The Project Library remains the authoritative home for project decisions and governance records; GitHub is the working home for source code, technical documentation, tests, benchmarks, and reproducible experiment assets.

### Current repository state and release status

- The language-neutral directory structure and architecture guidance were committed to `main` in commit `71c455d6cf52a54d23dc4b072c3ef19d70adbcc6`.
- That commit establishes repository scaffolding only. It is **not** the V2.0.4 source baseline and must not be tagged as the V2.0.4 release.
- The V2.0.4 source package and experiment evidence archive are present in the Project Library. Their contents still need to be inspected and incorporated/linked appropriately before the release sequence above can be completed.
- Until the source/data commit, V2.0.4 tag, and `work/v2.0.5` branch are independently verified, report them as pending rather than published.
