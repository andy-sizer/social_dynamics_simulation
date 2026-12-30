# V3-DOC-007 — Master Decision, Requirements and Document Register

**Project:** Social Dynamics Simulation  
**Document ID:** V3-DOC-007  
**Title:** Master Decision, Requirements and Document-Control Register  
**Version:** 1.46 (V3.0.8 integration active)  
**Status:** Controlled working baseline; confirmed decisions are authoritative records, while unverified material is explicitly marked  
**Issue date:** 30 December 2026  
**Authority:** Project-level control document for V3  
**Authoritative format:** Markdown

## 1. Purpose and authority

This document is the central control index for Social Dynamics Simulation V3. It connects the decision register, requirements, design constraints, document inventory, change control, verification obligations, and publication workflow.

It replaces neither the scientific protocol nor technical specifications. Those documents define their own subject matter; this register records their controlling status, dependencies, and required updates.

This is the first controlled reconstruction. The original Library copy is retained as migration provenance. A V3-DOC-007 v0.3 working draft was previously reconstructed in conversation but was not approved, exported, or published. Its unverified contents are not silently treated as accepted decisions.

## 2. Source-of-truth rules

1. This Markdown file in the Git repository is the master control index for V3.
2. The separate **V3 Decision and Requirements Register** in the Git repository is the authoritative ledger of individual decisions and requirements.
3. A decision is accepted only where the decision ledger records it as `CONFIRMED` and gives a traceable source.
4. Proposed, unresolved, inferred, or unverified matters must never be presented as accepted.
5. If exact wording, identifier, date, rationale, or provenance cannot be recovered, mark the field `UNVERIFIED` and do not reconstruct it by guesswork.
6. V1 and V2 are protected historical/versioned lines. V3 work must not silently alter their source, outputs, or records.
7. Markdown is authoritative for V3 documentation. DOCX/PDF are optional derivatives; RTF is not the master format.
8. Every substantive change to a V3 document must update this register and the decision ledger where relevant.

## 3. Confirmed project controls

| Control ID | Control | Status | Evidence / qualification |
|---|---|---|---|
| PROJ-NAME-001 | The sole current project name is **Social Dynamics Simulation**. Current administrative and descriptive materials must not use former project titles. Historical source provenance may be preserved; administrative descriptions use neutral archive wording. | CONFIRMED | Explicit user instruction, 18 Dec 2026; recorded in `/social dynamics/PROJECT_STRUCTURE.md`. |
| V3-ORG-001 | Keep V1, V2, and V3 under the single `social dynamics` project root. | CONFIRMED | Project organisation decision, 17 Dec 2026. |
| V3-ORG-002 | Use `doc/` as the V3 documentation root. | CONFIRMED | Explicit project organisation decision, 17 Dec 2026. |
| V3-ORG-003 | Use `src/` as the V3 source-code root. | CONFIRMED | Explicit project organisation decision, 17 Dec 2026. |
| V3-DOC-001 | Markdown is the authoritative V3 documentation format; DOCX/PDF may be derivatives; RTF is not the master. | CONFIRMED | Explicit user approval, 17 Dec 2026. |
| PROJ-REPO-001 | Adopt the project-wide language-neutral GitHub repository architecture: Python first, Rust/Julia reserved; apply five principles and separate scientific model from implementation versioning. | CONFIRMED | Explicit user approval, 18 Dec 2026; details in `/social dynamics/REPOSITORY_ARCHITECTURE.md` and V3-DEC-REG-001. |

## 4. Confirmed design and engineering requirements

| ID | Requirement | Status | Provenance / implementation note |
|---|---|---|---|
| LOC-01 | Every Individual has an independent `Individual.location_id`. It is distinct from `Household.location_id` (usual/registered location) and `Camp.location_id` (current camp). These locations may differ during travel, hunting, trade, visits, or other movement. | ACCEPTED; implementation pending verification | Accepted 16 Dec 2026. LOC01–LOC08 tests are required. Exact original decision text is not reproduced here beyond the recovered requirement. |
| API-01 | Every public module interface must have an explicit contract and automated tests covering validation, outputs, state changes, errors, resource accounting, event recording, and seeded reproducibility. | ACCEPTED; implementation pending | Accepted requirement in V3 design context. Do not mark complete until interfaces and tests are inspected and pass. |
| G11 | G11 is a mandatory Phase 1 release gate. API-01 and G11 are mandatory; implementation and tests remain outstanding until demonstrated. | ACCEPTED; implementation pending | Accepted 16 Dec 2026. Preserve G11's original detailed wording only when recovered from its source record; do not invent omitted subclauses. |
| EXP-01 | Sensitivity and experimental work must use multifactorial factorial or fractional-factorial designs to estimate main effects and interactions; one-factor-at-a-time alone is insufficient. | ACCEPTED PROJECT REQUIREMENT | Explicit project decision. The design must document factors, levels, aliasing/resolution, replication, random seeds, analysis, and limitations. |
| EXP-02 | Resource abundance must be studied jointly with relevant interacting dimensions, including predictability, heterogeneity/concentration, monopolizability, mobility, and storage where implemented. | ACCEPTED DESIGN REQUIREMENT | Explicitly established in V3 experimental programme context. Do not treat unimplemented mechanisms as executable factors. |
| PRES-01 | Preserve V1 and V2 as distinct version histories; V3 is a separate development line. | CONFIRMED | Explicit project constraint. No silent modification or replacement of V1/V2 material. |

## 5. Experimental design controls

All experiment plans must:

- distinguish implemented factors from proposed mechanisms that do not yet exist in code;
- specify factor definitions, units, levels, plausible ranges, and evidence;
- state whether the design is full factorial, fractional factorial, screening, response-surface, or another justified design;
- identify estimable main effects and interactions, alias structure, and any confounding;
- use the simulation run, not annual observations, as the independent replication unit;
- specify replication, seed strategy, common-random-number use, and treatment of stochastic streams;
- retain exact configurations, source hashes, run-level outputs, manifests, logs, and analysis scripts;
- report effect sizes and uncertainty, multiplicity handling, and limitations;
- distinguish exploratory screening from confirmatory experiments;
- avoid Sobol or other variance-based indices unless the design, parameter distributions, dependence assumptions, and model domain justify them.

The illustrative six-factor/64-condition/30-replication example mentioned in prior planning is not a binding design or an approved run specification.

## 6. Requirements status and implementation gates

Accepted requirements do not become implemented merely by being recorded. Each implementation claim must cite source files, tests, and execution evidence.

| Requirement | Current controlled status |
|---|---|
| LOC-01 and LOC01–LOC08 tests | Accepted; implementation and test execution not verified by this register issue |
| API-01 interface contracts and automated tests | Accepted; implementation and test execution not verified |
| G11 Phase 1 release gate | Accepted; completion not verified |
| Multifactorial runner and analysis | Required; each version's implementation and validation must be separately evidenced |
| V1/V2 preservation | Ongoing invariant; verify before any operation that could affect those lines |

A failed or unrun test must be reported as failed or not run, never implied to have passed.

## 7. V3 document inventory and publication map

The eight numbered subject areas are retained as the planned document-control structure. Their folder presence does not prove that a document exists. On 18 December 2026 the folders were found empty before this repair; the two control documents below are the first records being published through this repair.

| Area | Intended contents | Library location | Status at issue |
|---|---|---|---|
| 00 Document Register | DOC-007, decision/requirements ledger, document inventory and change history | `V3/doc/00 Document Register/` | DOC-007 and decision ledger created in this repair |
| 01 Scientific Foundations | Literature review, evidence register, competing explanations, falsification tests | `V3/doc/01 Scientific Foundations/` | Folder retained; substantive documents not verified |
| 02 Preparatory Design | Research questions, scope, conceptual model, feature comparison | `V3/doc/02 Preparatory Design/` | Folder retained; substantive documents not verified |
| 03 Architecture and Modules | Architecture, module specifications, API contracts | `V3/doc/03 Architecture and Modules/` | Folder retained; substantive documents not verified |
| 04 Parameters and Experiments | Parameter register, factorial designs, sensitivity plans | `V3/doc/04 Parameters and Experiments/` | Folder retained; substantive documents not verified |
| 05 Validation and Testing | Test strategy, validation evidence, benchmark results | `V3/doc/05 Validation and Testing/` | Folder retained; substantive documents not verified |
| 06 Releases and Governance | Release gates, governance, change control, publication records | `V3/doc/06 Releases and Governance/` | Folder retained; substantive documents not verified |
| 07 Research References | Bibliography, source library, annotated references | `V3/doc/07 Research References/` | Folder retained; substantive documents not verified |

New API-06 controlled working documents are recorded in `V3/doc/02 Preparatory Design/` (relationship episode design note), `V3/doc/03 Architecture and Modules/` (API contract), and `V3/doc/05 Validation and Testing/` (test matrix). These are draft design/engineering artefacts, not accepted scientific relationship rules.

The `V3/src/` directory is reserved for source code. Documentation must not be stored there.

## 8. Change-control procedure

For every substantive project decision or document change:

1. Assign a unique stable ID before recording the decision.
2. Record the decision date, exact decision, status, rationale, source conversation or evidence, consequences, and affected documents.
3. Classify it as `CONFIRMED`, `PROPOSED`, `UNRESOLVED`, `REJECTED`, or `SUPERSEDED`.
4. Update the decision ledger and this master register in the same publication cycle.
5. Update every affected document's change history and cross-reference.
6. Preserve superseded entries; do not erase history.
7. If provenance is missing, mark `UNVERIFIED` and ask for evidence rather than infer.
8. Before publication, validate identifiers, links, paths, version numbers, and consistency across records.
9. Publish authoritative source/document changes to the GitHub repository through a reviewed branch and pull request; verify the exact committed files by reading them back from GitHub.
10. Record PR, commit, verification status and date here. Do not create duplicate ongoing status or control records in the ChatGPT Project Library.

## 9. End-of-discussion document-control gate

At the end of each substantive project discussion, perform and report the following:

- identify every new decision, changed requirement, correction, and unresolved question;
- update the decision ledger and affected project documents;
- update this register's document inventory, version, and change history;
- update the authoritative Markdown documents in the GitHub repository;
- publish changes through a branch and pull request, and read back the exact GitHub files to verify the committed content;
- do not update the ChatGPT Project Library as an ongoing documentation destination; it is migration source material only until migration/reconciliation is verified;
- report each item as `UPDATED AND VERIFIED`, `NOT UPDATED` with a reason, or `NOT APPLICABLE`;
- do not state that project documentation is up to date while any required update remains outstanding.

This is a mandatory workflow control, not an optional reminder.

## 10. Outstanding actions at issue

| Action ID | Action | Status |
|---|---|---|
| ACT-001 | Recover exact original source wording and full provenance for any decisions beyond the confirmed entries in the decision ledger. | OPEN; no inferred entries permitted |
| ACT-002 | Verify LOC01–LOC08 tests and API-01 contracts/tests against actual V3 source when available. | OPEN |
| ACT-003 | Verify G11 detailed release criteria against its original accepted source record. | OPEN |
| ACT-004 | Populate the remaining seven subject-area document sets from reviewed, approved source material. | OPEN |
| ACT-005 | Maintain this inventory and decision ledger on every substantive V3 change. | CONTINUOUS |

## 11. Project-wide software architecture cross-reference

The project-wide Git repository architecture is controlled by `PROJ-REPO-001`, recorded in this decision ledger and specified in `docs/architecture/REPOSITORY_ARCHITECTURE.md`. The Git repository is the sole authoritative home for source code, scientific documentation, decisions, requirements, evidence registers, project status and PR records. ChatGPT Project Library material is migration source material only until verified migration/reconciliation; it is not an ongoing documentation destination and must not be maintained as a duplicate status repository.

## 12. Version history

| Version | Date | Change |
|---|---|---|
| 0.41 | 27 Dec 2026 | Records V3-SWITCH-001 as a proposed owner decision packet, distinguishes the confirmed architectural requirement from unapproved API/transfer details, records the PR #72 checkpoint/restore merge, and updates PR #70 status. |
| 0.36 | 21 Dec 2026 | Adds draft API-01 contract and test matrix for H0, alongside the explicit-input baseline design; all remain proposals, with no implementation authorised. |
| 0.35 | 21 Dec 2026 | Records the merged interest-group/collective-action research design (PR #48; issue #47 closed) and adds a draft H0 explicit-input baseline design; no schema, causal mechanism or implementation is approved. |
| 0.34 | 21 Dec 2026 | Opens the interest-group and collective-action research-design workstream; adds a draft research design and records that no causal mechanism or institutional form is approved. |
| 0.28 | 21 Dec 2026 | Adopts Python coding standards (PEP 8/20/257/484/526/585/604), adds Ruff configuration, development requirements and focused quality CI. Verification pending on branch v3.0.1-python-standards. |
| 0.27 | 21 Dec 2026 | Adds API-06 explicit relationship episode ledger, draft contract/design note/test matrix and focused CI; 39 focused tests at 100% line/branch coverage and 390 repository tests passed. |
| 0.16 | 21 Dec 2026 | Records six synthetic counterexamples, deterministic H1 confusion outcomes, and 55 Phase 1 tests (22 registry/diagnostics + 21 affiliation + 12 scenario); final CI pending on latest test/document head. 
| 0.15 | 21 Dec 2026 | Adds six synthetic affiliation counterexamples, a deterministic scenario runner, focused CI, and AFF-SYN-001–010 matrix entries; verification pending. |
| 0.14 | 21 Dec 2026 | Updates the V3 test matrix to 43 total Phase 1 tests (22 registry/diagnostics plus 21 affiliation); all three CI workflows passed on code head ede8a363db2759ff984bb804ed381646da589fde. |
| 0.13 | 21 Dec 2026 | Records successful V3 registry CI, dedicated affiliation CI and repository Python CI on code head ede8a363db2759ff984bb804ed381646da589fde; 21 affiliation tests at 100% line/branch coverage; PR #41 remains draft/unmerged. |
| 0.11 | 21 Dec 2026 | Adds the replaceable affiliation experiment harness, dedicated focused CI, and AFF test matrix; CI evidence pending on the resulting PR head. |
| 0.10 | 21 Dec 2026 | Records successful V3 and repository Python CI runs on the latest PR head 37dcd7287de521c70c23528223e249181164e454; PR #41 remains draft and unmerged. |
| 0.9 | 21 Dec 2026 | Adds the candidate group-affiliation mechanism hypotheses document to the controlled V3 research workstream; all candidate mechanisms remain unapproved. |
| 0.8 | 21 Dec 2026 | Adds the API-01 applicability mapping, clarifies that resource accounting and seeded reproducibility are not applicable to the deterministic registry, and records registry-local membership episode IDs and event provenance. |
| 0.7 | 21 Dec 2026 | Records the first successful V3 prototype validation checkpoint: 22 tests, 100% line and branch coverage for the prototype modules, compile checks, and successful deterministic example execution at the documented commit. |
| 0.6 | 21 Dec 2026 | Records the Phase 1 group-foundation workstream, draft conceptual/lifecycle/API/test documents, and early Python prototype/diagnostics in draft PR #41. These are working proposals, not newly accepted scientific decisions. |
| 0.5 | 18 Dec 2026 | Records confirmed project-wide repository architecture decision PROJ-REPO-001 and cross-reference to the authoritative standalone design document. |
| 0.4 | 18 Dec 2026 | First Library-published controlled reconstruction. Establishes source-of-truth rules, confirmed requirements, document map, change-control and end-of-discussion publication gate. Prior v0.3 was an unpublished working draft and is not represented as approved. |

## 13. Git migration addendum — 20 December 2026

The source document was originally maintained in the ChatGPT Library. Under the V2.0.7 documentation-governance decision, this Git copy is the canonical controlled version. The Library copy is retained as historical migration provenance and must not be independently edited. This addendum supersedes any earlier statement in this document that placed authoritative project records in the Library.


## 14. V3 Phase 1 group-foundation workstream — 21 December 2026

The next V3 workstream is the design and early implementation of social-group foundations. Its priority is to represent how affiliations persist and change independently of temporary parties, households, kinship and location. The conceptual model and lifecycle semantics remain working proposals pending user review.

### 14.1 Controlled working documents

| Document | Location | Status |
|---|---|---|
| V3 Phase 1 Group Foundations Workplan | docs/research-direction/V3_PHASE_1_GROUP_FOUNDATION_WORKPLAN_2026-12-21.md | Working plan |
| Social Organisation Glossary and Boundary Specification | docs/research-direction/V3_SOCIAL_ORGANISATION_GLOSSARY_AND_BOUNDARIES_2026-12-21.md | Draft for review |
| Conceptual Entity–Relationship Model | docs/research-direction/V3_CONCEPTUAL_ENTITY_RELATIONSHIP_MODEL_2026-12-21.md | Working proposal |
| Group and Membership Lifecycle Rules | docs/research-direction/V3_GROUP_AND_MEMBERSHIP_LIFECYCLE_RULES_2026-12-21.md | Provisional operational proposal |
| Group Registry API Contract 001 | docs/api-contracts/V3_GROUP_REGISTRY_API_CONTRACT_001.md | Draft API-01 contract |
| Group Registry Test Matrix 001 | docs/testing/V3_GROUP_REGISTRY_TEST_MATRIX_001.md | Draft verification matrix |
| Candidate Group-Affiliation Mechanism Hypotheses | docs/research-direction/V3_GROUP_AFFILIATION_MECHANISM_HYPOTHESES_2026-12-21.md | Research hypotheses only; no mechanism approved |
| Affiliation Experiment Harness 001 | docs/research-direction/V3_AFFILIATION_EXPERIMENT_HARNESS_001.md | Experimental engineering probe; H1 unapproved |
| Affiliation Experiment API-02 Contract 001 | docs/api-contracts/V3_AFFILIATION_EXPERIMENT_API_CONTRACT_001.md | Draft API contract; verification pending |
| Synthetic Affiliation Counterexamples 001 | docs/research-direction/V3_SYNTHETIC_AFFILIATION_COUNTEREXAMPLES_001.md | Synthetic diagnostic suite; not empirical evidence |
| Synthetic Affiliation Scenario API-03 Contract 001 | docs/api-contracts/V3_SYNTHETIC_AFFILIATION_SCENARIO_API_CONTRACT_001.md | Draft diagnostic API contract; CI pending |
| Interest Groups and Collective Action Research Design 001 | docs/research-direction/V3_INTEREST_GROUPS_AND_COLLECTIVE_ACTION_RESEARCH_DESIGN_001.md | Draft research design; no causal mechanism approved |

### 14.2 Early implementation probe

The first executable vertical slice is an in-memory Python registry for individuals, persistent social groups, time-bounded group membership, temporary parties and party membership. A separate diagnostics module derives group-size histories, party composition/affiliation profiles and membership durations. Synthetic schedules test persistent community identity with changing parties, cross-group parties and participants without persistent group affiliation.

Source and tests:
- implementations/python/src/social_groups.py
- implementations/python/src/social_group_diagnostics.py
- implementations/python/tests/test_social_groups.py
- implementations/python/tests/test_social_group_diagnostics.py

The prototype is a design probe. It uses immutable records and stable membership-episode IDs carried by lifecycle events. It does not infer affiliation, implement fission/merger, or introduce demographic, ecological, reproductive, care, resource or inequality mechanisms. It does not change V2.0.6.

### 14.3 Review and release status

Draft PR #41 targets main. The conceptual schema, lifecycle rules, multiple-membership policy, and diagnostic interpretation remain subject to review. No new scientific decisions are marked CONFIRMED by this workstream. The decision ledger records the conceptual model and lifecycle as PROPOSED, simultaneous membership policy as UNRESOLVED, and automatic group inference/fission/merger as DEFERRED.

CI/test execution evidence must be recorded against the exact commit reviewed; draft status and successful engineering tests do not constitute scientific validation or approval to merge.


### 14.4 Engineering validation checkpoint — 21 December 2026

At code commit 1110268df7203d1dd33d2f876958f744fe68fe5c (the latest tested code revision before subsequent documentation-only updates), the V3 Python Prototype CI workflow completed successfully:
- 22 tests passed.
- Both prototype modules achieved 100% line and branch coverage.
- Source, tests and example compiled successfully.
- The deterministic example probe executed successfully.

This is engineering verification of the current data-layer prototype only. It is not scientific validation and does not make the draft entity model or lifecycle semantics accepted decisions. PR #41 remains a draft review item. The separate repository Python CI for the existing V2 modules is being monitored independently; V2.0.6 source and scientific rules remain unchanged.


### 14.5 API-01 applicability and membership identity

The draft contract now maps API-01 obligations explicitly. Input validation, outputs, state transitions, error behaviour and event recording are implemented and tested. Resource accounting and seeded reproducibility are marked not applicable because this deterministic registry has no resource transactions or RNG; any later addition must extend the contract and tests. Setup-time individual registration is not represented as a birth event.

Group-membership and party-membership episodes have separate monotonic integer IDs within a registry instance. Join/leave events retain those IDs, and diagnostics preserve the episode identity and observation interval. These are registry-local IDs; globally persistent identity across saved runs remains a later persistence design question.


### 14.6 Latest PR-head verification — 21 December 2026

The latest draft PR head at this checkpoint is 37dcd7287de521c70c23528223e249181164e454. Both workflows completed successfully on that exact head:
- V3 Python Prototype CI run 50721905305 — success.
- Repository Python CI run 50721905336 — success, including the existing V2 Python suite.

The latest completed V3 code validation remains code revision 1110268df7203d1dd33d2f876958f744fe68fe5c: 22 tests passed, 100% line and branch coverage for the two prototype modules, compilation passed, and the deterministic example ran successfully. The intervening commits to the verified PR head are documentation/register changes.

PR #41 remains open, draft, mergeable and unmerged. These checks verify the current engineering prototype and repository regression gate; they do not approve the scientific proposals or constitute empirical validation.


### 14.7 Replaceable affiliation experiment harness — 21 December 2026

A second early implementation increment adds an independent dyadic evidence ledger and replaceable policy interface:
- implementations/python/src/social_affiliation_experiments.py
- implementations/python/tests/test_social_affiliation_experiments.py
- docs/research-direction/V3_AFFILIATION_EXPERIMENT_HARNESS_001.md

Encounter opportunities and observed association (including observed non-association) are represented separately. H0 is a neutral explicit-membership baseline. H1 is a deliberately simple recurrent-association screening candidate using association observations divided by recorded opportunities, subject to a minimum opportunity count and configurable threshold. The same evidence can be assessed by multiple policies.

The harness does not infer persistent group membership or mutate the registry. H1 is not a probability of affiliation, validated social-tie measure, or accepted scientific mechanism. Its limitations include sampling effort, repeated observations per opportunity, temporal decay, missingness, directedness, interaction quality, spatial exposure and uncertainty. These issues are documented for subsequent research.

A dedicated V3 Affiliation Experiment CI workflow runs its focused tests, enforces 100% line and branch coverage for the new module, and compiles source/tests. The expanded test matrix records AFF-UT-001 through AFF-UT-014 and AFF-SCI-001 through AFF-SCI-003. CI evidence must be attached to the exact resulting PR head before this increment is described as verified.


### 14.8 API-02 and evidence-quality refinements — 21 December 2026

The affiliation experiment module now has a separate API-02 contract at docs/api-contracts/V3_AFFILIATION_EXPERIMENT_API_CONTRACT_001.md. It specifies public records and operations, validation, deterministic outputs, failure behaviour, API-01 applicability and explicit scientific exclusions.

Evidence cardinality is constrained: at most one opportunity and one association observation per canonical dyad per tick. An opportunity with no observation remains missing data; it is not treated as a negative association. An explicit false observation is retained as a negative. Invalid policy threshold types raise ValueError. The test matrix now includes AFF-UT-001 through AFF-UT-017 and AFF-SCI-001 through AFF-SCI-003.

A local isolated test run against the current module/test content completed 21 tests with 100% line and branch coverage. The GitHub V3 registry workflow passed on the code head; the dedicated affiliation CI and repository Python regression CI were still running at the time of this register update. Final status must be refreshed against the completed workflow runs.


### 14.9 Completed engineering verification — 21 December 2026

All three GitHub Actions workflows completed successfully against code head ede8a363db2759ff984bb804ed381646da589fde:
- V3 Python Prototype CI run 50723161731 — success.
- V3 Affiliation Experiment CI run 50723161729 — success.
- Repository Python CI run 50723161736 — success, including the existing repository Python regression suite.

The isolated focused affiliation test run also completed 21 tests with 100% line and branch coverage for social_affiliation_experiments.py. The complete Phase 1 suite now contains 43 tests: 22 registry/diagnostics tests and 21 affiliation-experiment tests. The dedicated CI enforces that same coverage threshold and compiles the module/tests. The V3 registry workflow passed its tests, compilation and deterministic example. The code verified by these workflows is unchanged by subsequent documentation-only commits.

PR #41 remains open, draft, mergeable and unmerged. Engineering checks are green; this does not approve the scientific H1 mechanism or the draft group model. The conceptual and scientific decisions remain subject to review.

 
### 14.10 Synthetic affiliation counterexamples — 21 December 2026

Added a deterministic scenario runner and six stipulated counterexamples covering frequent incidental association, rare cooperation, kinship without affiliation, strong non-kin relationship, fission-fusion party switching, and sparse social ties. The runner compares H1's dyadic association screen with separately stipulated scenario conditions; it does not feed context labels into H1 and does not change group membership.

The counterexamples intentionally expose likely false-positive and false-negative cases under the current association-only rule. They are software/scientific diagnostics, not empirical data or evidence about any particular species. A dedicated CI workflow enforces 100% line and branch coverage for the scenario runner. AFF-SYN-001–010 are added to the test matrix. Verification is pending against the resulting code head.

 
### 14.11 H1 counterexample results and test inventory — 21 December 2026

The scenario runner produces six deterministic diagnostics under the default H1 threshold: two false positives (frequent incidental association; kinship without persistent affiliation), one agreement (strong non-kin relationship), and three false negatives (rare cooperation; fission-fusion party switching; sparse meaningful tie). These outcomes demonstrate that the current association-only screen is too narrow to stand in for persistent affiliation. They do not establish empirical prevalence or validate alternative mechanisms.

The test matrix now inventories 55 Phase 1 tests: 22 group-registry/diagnostics, 21 affiliation-evidence, and 12 synthetic-counterexample tests. The scenario runner has a dedicated 100% line/branch coverage gate. Latest CI must be checked against the final code head after the test-name clarification and documentation updates.


### 14.12 API-03 scenario-runner contract — 21 December 2026

Added docs/api-contracts/V3_SYNTHETIC_AFFILIATION_SCENARIO_API_CONTRACT_001.md to satisfy API-01 documentation expectations for the public scenario catalogue and runner. The contract specifies immutable scenario/result records, deterministic order, stipulated scenario semantics, optional policy handling, no external state mutation, API-01 applicability and scientific limitations. AFF-SYN-011 is added as the contract conformance gate. CI is pending on the latest branch head.


### 14.13 Counterexample scope clarification — 21 December 2026

The fission-fusion and sparse-network scenarios are explicitly documented as dyadic proxies. They do not yet simulate multiple individuals, party rosters, group membership intervals, network density or switching events. A separate multi-individual network fixture remains future work. This prevents the scenario labels from overstating what the current code represents.


### 14.14 Completed synthetic counterexample verification — 21 December 2026

All four GitHub Actions workflows passed against source/test head ac02bd4ad5474b263d6430dc4b751c926dcb5bd8:
- V3 Python Prototype CI run 50723959447 — success.
- V3 Affiliation Experiment CI run 50723959376 — success.
- V3 Affiliation Scenario CI run 50723959399 — success; 12 tests passed, 100% line and branch coverage, compilation passed.
- Repository Python CI run 50723959386 — success, including repository regression tests.

The verified Phase 1 test inventory is 55 tests: 22 registry/diagnostics, 21 affiliation-evidence, and 12 synthetic counterexample tests. The latest PR head is later than the verified code head only because of documentation/register/PR-description changes; source and tests are unchanged. The fission-fusion and sparse-network cases are explicitly labelled dyadic proxies, not full structural simulations. No empirical validation is claimed.


### 14.15 Phase 2 multi-individual network and party workplan — 21 December 2026

Added `docs/research-direction/V3_PHASE_2_MULTI_INDIVIDUAL_NETWORK_WORKPLAN_001.md` on branch `v3/phase-2-multi-individual-network-design` (draft PR #42, stacked on Phase 1 PR #41). The workplan defines five multi-individual synthetic archetypes: persistent community with changing parties; sparse party participation and time alone; cross-group and outsider party participation; persistent affiliation with rare party overlap; and repeated party co-participation without persistent group membership.

The document specifies event semantics, candidate descriptive diagnostics, API/test/CI expectations, review gates and interpretation safeguards. An initial executable slice is committed: five deterministic multi-individual group/party schedule fixtures, party-size/presence/roster-turnover diagnostics, API-04, expanded test-matrix rows and an updated V3 prototype CI workflow. The focused workflow passed on code/test head `00d0b34f4047cfbc8847304fdadac4785df70020` (push run `50725157706`; PR run `50725164869`); subsequent head `dca3e8d7a3cb4fd3f121a49ac74764f7dde7c68f` contains documentation/register changes only. The workflow enforces 100% line and branch coverage across the four registry/diagnostic/fixture modules. This is a party-schedule slice, not a general social-tie network or empirical/scientific affiliation mechanism. Phase 1 PR #41 remains draft/unmerged; PR #42 is also draft/unmerged and depends on it. V2.0.6 remains unchanged.


## 14.16 Typed interaction evidence — 21 December 2026

Added API-05, a deterministic append-only dyadic interaction evidence ledger, design note, test matrix and dedicated CI workflow on the Phase 2 branch. The ledger records complete/partial observation windows and directed events in five separate codebook categories: cooperation, care, conflict, avoidance and neutral association. It preserves event direction while supporting descriptive undirected pair/type counts.

**Interpretation limits:** missing windows, partial windows and complete windows without coded events are distinct. A complete empty window means only that no event in the current codebook was recorded during that observation window. It does not mean no relationship exists. Events do not create or modify social groups, memberships or parties. No tie-strength score, affiliation inference, species calibration, causal mechanism, sampling-effort correction or observer-reliability model is accepted.

Focused CI passed on commit `866a732128ad5126979896482729454312ff98f6`: run `50726138023`, 32 tests passed, 100% line and branch coverage (80 statements, 20 branches), and source/test compilation passed. PR #41 was merged into `v3.0.1` by merge commit `5f43dd9b720c95d400634b119f6f005283f53b0f`; PR #42 was merged into `v3.0.1` by merge commit `e23db1893802dd10e1db149d4793aae5ef8e2a26`. V2.0.6 is unchanged.


**Phase 2 schedule verification:** V3 Python Prototype CI passed on code/test commit `866a732128ad5126979896482729454312ff98f6` (run `50726145769`): 44 tests passed, 100% line coverage (360 statements) and 100% branch coverage (110 branches) across the four registry/diagnostic/schedule modules; compilation and deterministic example passed.

**API-05 verification:** V3 Interaction Evidence CI passed on the same code/test commit (run `50726138023`): 32 tests passed, 100% line coverage (80 statements) and 100% branch coverage (20 branches); compilation passed. Commit `88b69a0e2707cac2be3205539e99c9910bf9db24` records the API-05 result; this register update records the Phase 2 schedule result. These are focused module-level checks, not a repository-wide regression run.


## 14.17 Missing-observation semantics in affiliation evidence — 21 December 2026

GitHub Issue #43 was implemented on development branch `v3.0.1-issue-43-observation-denominator`, based on integration head `e23db1893802dd10e1db149d4793aae5ef8e2a26`. The implementation separates total encounter opportunities, explicit observation count, positive association count, association rate and observation coverage. Association rate is calculated only over explicit observations; zero observations yield an undefined rate (`None`) and zero coverage. The H1 screening policy requires the configured minimum number of observed opportunities, not merely recorded opportunities. Missing observations therefore cannot be interpreted as negative evidence or satisfy the evidence threshold.

Updated API-02, the affiliation test matrix, the focused affiliation workflow and Python CI branch triggers. Added tests for mixed positive/negative/missing observations, zero observations, insufficient observed sample size and below-threshold association. Focused V3 Affiliation Experiment CI passed on development commit `d1968d922adc23b8a074089749f231e2b661bd79` (run `50742419317`), including the 100% line/branch coverage gate and compilation. Repository Python CI passed on the same commit (run `50742419381`). The development branch was merged into `v3.0.1` by two-parent merge commit `6fa40a8305921c5694cdaea2693f0c3ddbca044c`. Both post-merge checks passed: focused affiliation CI run `50742627528` and repository Python CI run `50742627463`. H1 remains an experimental screening hypothesis, not an empirically validated affiliation mechanism. V2.0.6 remains unchanged.

## 14.18 Lightweight priority issue-handling policy — 21 December 2026

The user confirmed a lightweight issue process appropriate to a single-developer project:

- Raise a GitHub issue when a substantive scientific, conceptual, methodological or other correctness defect is discovered, including defects that existing automated tests do not detect or cause tests to fail. Passing tests are not evidence that the model is scientifically correct.
- Such issues form a priority defect queue and preempt starting the next planned development task. Do not continue with the next task while a known priority issue remains unresolved.
- Address an issue promptly on a dedicated development branch created from the current integration branch (`v3.0.1`). Implement the correction, add or amend tests and documentation as appropriate, merge the latest integration branch into the issue branch if it has moved, and run relevant tests.
- Merge and push the verified issue branch directly into `v3.0.1` using the lightweight branch workflow. Do not create a task PR merely to process the issue.
- Resume the planned development sequence after the priority issue is resolved and integrated.
- Keep this process deliberately simple while there is one developer. Before opening the project to a wider development audience, review and upgrade the issue-management process (including triage, ownership, review and release controls as appropriate).

Issue #43 is the worked example: a scientific/methodological missing-observation denominator defect was tracked despite not being adequately caught by the prior tests, corrected on a dedicated branch, and merged into `v3.0.1` with focused and repository-wide CI passing. This policy supplements the lightweight Git workflow clarification; it does not alter the final phase-level PR from `v3.0.1` to `main`.


## 14.19 Explicit relationship episode ledger — 21 December 2026

Added API-06 as a representational data-layer prototype. The new `social_relationship_episodes.py` module stores externally supplied relationship assertions as immutable, evidence-referenced, half-open time-bounded episodes. It distinguishes directed from undirected identities, preserves start/end audit events, permits different relationship types to coexist, and prevents concurrent episodes with the same identity. It does not infer relationships from interactions, party co-presence, kinship or group membership, and it does not assign a universal valence or strength.

Added API-06 contract, design note, test matrix and a dedicated GitHub Actions workflow. The first full-repository run exposed two incorrect test expectations concerning immutable episode snapshots and half-open intervals; both tests were corrected before integration. The corrected focused workflow passed on commit `32e939d7928fb7c044a104b3153b9301df7c116d` (run `50745505937`): 39 tests passed, 100% line coverage (101 statements) and 100% branch coverage (24 branches), with compilation passing. Repository Python CI passed on the same commit (run `50745505753`): 390 tests passed, existing 100% line/branch coverage gates passed, and compilation passed.

The work remains a proposed engineering representation, not an accepted scientific relationship model. Evidence reliability, uncertainty, disagreement, sampling effort, observer effects, interval uncertainty and relationship-type ontology remain open research/design questions. Property-based and cross-module integration testing remain subsequent gates. V2.0.6 remains unchanged.


## 14.20 Observation measurement evidence — 21 December 2026

Added API-07 as an experimental measurement/provenance layer in `social_observation_evidence.py`. Each immutable report retains a canonical dyad, construct, explicit present/absent/unknown status, observer, method, protocol, half-open sampling window, source reference, optional effort value/unit, and optional event-time uncertainty interval.

The module surfaces conflicting present/absent reports for matching dyad/construct/protocol/method/window keys and reports pairwise agreement/disagreement counts across distinct observers. Unknown reports are excluded from positive/negative comparison. It does not calculate observer reliability coefficients, rank observers, adjudicate disagreement, normalise effort, infer relationships, or convert interaction records into relationship episodes. Event-time uncertainty is an interval, not a probability distribution.

The implementation is an early measurement-quality slice. Property-based and cross-module integration rows are specified in the test matrix but are not claimed as implemented. Focused CI will be used to verify the executable unit/API tests and full line/branch coverage before integration. The API contract and test matrix explicitly mark scientific calibration and empirical validity as outstanding.


## 14.21 Python coding standards — 21 December 2026

The user explicitly approved adoption and implementation of the Python coding standards. The adopted baseline is PEP 8 style, PEP 20 design philosophy, PEP 257 docstrings, PEP 484/526 annotations, and modern PEP 585/604 typing syntax, targeting Python 3.13.

Controlled implementation artefacts:

| Artefact | Repository path | Status |
|---|---|---|
| Python Coding Standards | docs/engineering/PYTHON_CODING_STANDARDS.md | Adopted; scope and workflow documented |
| Ruff configuration | pyproject.toml | Added; Python 3.13 target, 88-character line length, E4/E7/E9/F/I rules, formatter settings and explicit legacy exclusion |
| Development requirements | implementations/python/requirements-dev.txt | Added; Ruff pinned separately from runtime requirements |
| Python Code Quality workflow | .github/workflows/python-quality.yml | Added; checks an explicit allow-list of V3 modules and tests |

The first CI run exposed import-order issues and unused assignments. The first correction then widened the Ruff invocation to entire shared source/test directories, causing a second run to report 89 findings, predominantly in V2-specific code and tests. This was an incorrect scope expansion, not a reason to modify frozen V2 material.

The corrected policy is an explicit allow-list of current V3 modules and their associated V3 tests. V2 source, V2 runners, and V2 regression/validation tests are excluded. Any new V3 Python module or test must be added to the allow-list in the same change. The allow-list currently covers the group registry, group diagnostics/scenarios, affiliation, interaction evidence, observation evidence and relationship episode code/tests.

The V3 group-registry test import-order and formatting findings are corrected. Ruff lint and changed-file formatting passed on branch commit `225117b7a98680923ced2e626b0bb75cf68bcd5b` (Python Code Quality run `50754346650`). Full Python CI passed on the same commit (run `50754346627`), including the repository test suite, compilation and existing coverage gates. The formatter checks only changed V3 Python files; the lint workflow continues to use the explicit V3 allow-list. The coding-standard implementation was integrated into `v3.0.1` by merge commit `6499e62f4fc28f24d3fbc88c629dfd2f37f27b0c`. On the merged commit, Python Code Quality passed (run `50754615347`), repository-wide Python CI passed (run `50754615253`), and V3 Python Prototype CI passed (run `50754615294`). This engineering-governance change does not alter scientific model rules or runtime behaviour. V1/V2 source and scientific baselines remain unchanged.

This is an engineering-governance change only; it does not alter scientific model rules or runtime behaviour. V1/V2 source and scientific baselines remain unchanged.

## 15. Interest groups and collective action — 21 December 2026

The next V3 research-design workstream examines how actors organise around shared or overlapping stakes and undertake collective action. This is distinct from the existing persistent social-community and temporary-party registry. Interest groups, coalitions and collective-action episodes are not to be represented by overloading community membership records.

The working design is `docs/research-direction/V3_INTEREST_GROUPS_AND_COLLECTIVE_ACTION_RESEARCH_DESIGN_001.md`; its design PR #48 was merged into `v3.0.1` at `da18e2e3a636724baf7ba06e58df05e0adf026a8`, and tracking issue #47 is closed. It defines candidate concepts, competing hypotheses, process stages, diagnostics, synthetic counterexamples, experimental comparisons and unresolved design questions. It remains a draft: no causal mechanism, institutional form, leadership arrangement, hierarchy or enforcement system is approved or authorised for implementation.

The user has approved this as the next V3 development priority. Approval of the research workstream does not constitute approval of any specific mechanism. The next gate is review of entity boundaries and the explicit-input baseline (H0), followed by API-01 contracts and tests before any endogenous mechanism is implemented.

## 16. Explicit-input collective-action baseline (H0) — 21 December 2026

The interest-group and collective-action research design was integrated into `v3.0.1` by PR #48, merge commit `da18e2e3a636724baf7ba06e58df05e0adf026a8`. The associated tracking issue #47 is closed. This completes the design-documentation increment; it does not approve any candidate causal mechanism.

The next design increment is the explicit-input H0 control representation, documented in `docs/research-direction/V3_EXPLICIT_INPUT_COLLECTIVE_ACTION_BASELINE_H0_DESIGN_001.md`. H0 supplies organisation, claims, episodes, participation, commitments, contributions, coordination events and outcomes as scenario inputs. It does not infer group formation, mobilisation, participation, leadership, enforcement or success.

The H0 design, API contract and test matrix were reviewed and merged by the user in PR #49 (merge commit `b73fc0b1bdcf5e1f75ff106ff85188f1733de50d`). They now authorise implementation of the explicit-input H0 representation only. They do not authorise endogenous mechanisms or institutional/behavioural rules. A first deterministic Python implementation is under review in draft PR #50; its operational conventions and incomplete contract obligations are recorded in `docs/testing/V3_COLLECTIVE_ACTION_H0_IMPLEMENTATION_STATUS_001.md`.

### 16.1 Controlled working document

| Document | Repository path | Status |
|---|---|---|
| Explicit-Input Collective-Action Baseline H0 Design 001 | docs/research-direction/V3_EXPLICIT_INPUT_COLLECTIVE_ACTION_BASELINE_H0_DESIGN_001.md | Accepted H0 representation baseline for deterministic implementation; no endogenous mechanism approved |
| Collective-Action H0 API Contract 001 | docs/api-contracts/V3_COLLECTIVE_ACTION_H0_API_CONTRACT_001.md | Accepted implementation baseline; unresolved operational conventions remain documented |
| Collective-Action H0 Test Matrix 001 | docs/testing/V3_COLLECTIVE_ACTION_H0_TEST_MATRIX_001.md | Accepted verification baseline; implementation and verification in progress |

| Collective-Action H0 Implementation Status 001 | docs/testing/V3_COLLECTIVE_ACTION_H0_IMPLEMENTATION_STATUS_001.md | Tracks implementation scope, operational choices, verification evidence and outstanding obligations |

### 16.2 Initial deterministic implementation — PR #50

Draft PR #50, [Implement deterministic explicit-input collective-action H0](https://github.com/andy-sizer/social_dynamics_simulation/pull/50), is open against `v3.0.1` on branch `v3.0.1-collective-action-h0-implementation`. It adds the Python H0 data layer, immutable input records, validation, canonical ledger construction, descriptive summaries, focused tests and a dedicated CI workflow.

The implementation is deliberately a data representation only. It does not infer group formation, mobilisation, participation, coordination, leadership, enforcement or success; it does not create a resource pool or modify existing registries or V1/V2 state. The exact implementation choices and known incomplete test-matrix obligations are documented in `docs/testing/V3_COLLECTIVE_ACTION_H0_IMPLEMENTATION_STATUS_001.md`.

PR #50 remains a draft. CI must be reviewed on the final head commit before merge. Do not treat a successful focused test suite as completion of the full test matrix or as scientific validation.


### 16.3 Branch synchronization — PR #51 — 22 December 2026

PR #51, [Sync v3.0.1 into H0 implementation branch](https://github.com/andy-sizer/social_dynamics_simulation/pull/51), has been merged into `v3.0.1-collective-action-h0-implementation` using merge commit `32625e71fc6fe00221395d1d395684f36fef4da9`. The feature branch now contains the current `v3.0.1` integration tip and is reported as 104 commits ahead, zero behind.

PR #50 remains open and in draft against `v3.0.1`; it has not been merged. Its head is the PR #51 merge commit. Ruff, repository Python CI and H0 CI were running on that exact head at the time of this update. Promotion remains gated on those results and review of the documented incomplete H0 acceptance obligations. PR #51 completes only branch synchronization; it does not constitute acceptance of the H0 implementation.


**Verification refresh, 22 December 2026:** the exact documentation head `105841284413a28a37be066b6a1f800db41fa8a6` passed Ruff (run `50894691613`), H0 CI (run `50894691616`, 75 tests and 95.35% line/branch coverage) and repository Python CI (run `50894691684`, 497 tests and 100% line/branch coverage for the selected V2.0.5 modules). The current branch comparison after three follow-on documentation commits is 104 commits ahead and zero behind `v3.0.1`. PR #50 remains draft and unmerged.

### 16.4 Scientific findings, conclusions and limitations — 22 December 2026

A draft scientific close-out assessment has been added:

| Document | Repository path | Status |
|---|---|---|
| V3.0.1 Scientific Findings, Conclusions and Limitations 001 | docs/release/V3_0_1_SCIENTIFIC_FINDINGS_CONCLUSIONS_LIMITATIONS_001.md | Draft; user review and acceptance required before release closure |

The document distinguishes representational findings from causal or empirical findings. It concludes that H0 establishes a deterministic explicit-input baseline capable of preserving specified distinctions among interest-group membership, participation, commitments, contributions, outcomes and distribution. It does not explain group emergence or collective-action behaviour and does not validate a social-science theory.

The draft uses the exact current PR #50 head `63ba8c5b3d2eeb7fa199e715fce79939cbae688d` and records all three passing workflows, the 75-test H0 result, 95.35% H0 line/branch coverage, 497 repository tests, and the latest data-layer benchmark. Coverage scope and benchmark limitations are stated explicitly.

The H0 implementation-status document has been refreshed with the same evidence and a list of acceptance dispositions still required. No unresolved convention is marked as an accepted scientific rule. PR #50 remains draft and unmerged. The user retains final authority over release completion and tagging.


### 16.5 Final H0 verification refresh — 22 December 2026

The latest PR #50 head at this register update is `070a1b284ef488e8f85f56e4ec65bfa82f387df5`. All three workflows passed: H0 CI run `50964697594` (75 tests; 95.35% line/branch coverage), Python Code Quality run `50964697440`, and repository Python CI run `50964697439` (497 tests in 28.09 seconds; 100% line/branch coverage for explicitly selected V2.0.5 modules). The scientific conclusion draft and this register's close-out references are present. PR #50 remains draft and unmerged; the user retains release completion and tagging authority.


### 16.6 Synthetic-scenario assertion audit and final CI — 22 December 2026

The H0 test-matrix document now records completion of a code-level audit of all twelve stipulated synthetic scenario mappings. Two weak assertions were strengthened: H0-SYN-005 now validates the built ledger, and H0-SYN-009/H0-SYN-012 now verify that conflicting actor positions are preserved. The remaining ten scenario mappings were reviewed against their focused test functions. This is representational software verification, not empirical validation.

The strengthened test code on head `ad2e5723b46ef33907f757df1db78626cd96c56c` passed H0 CI (75 tests; 95.35% line/branch coverage), Python Code Quality, and repository Python CI (497 tests; 100% line/branch coverage for explicitly selected V2.0.5 modules). Broader property-based and integration limitations and unresolved H0 semantics remain open. PR #50 remains draft and unmerged.


### 16.7 Approved V3.0.1 boundary and refreshed close-out evidence — 22 December 2026

The user has approved V3.0.1 as a bounded representational release, not an explanatory model release. The authoritative decision is recorded as V3-REL-BOUNDARY-001 in V3-DEC-REG-001.

The scientific close-out assessment, H0 implementation status, test matrix and API contract have been refreshed. They now:
- record the latest PR #50 head and exact passing CI evidence;
- record completion of the code-level assertion audit for all twelve stipulated synthetic scenarios;
- describe the targeted property-based test families and four-registry integration isolation test without claiming exhaustive coverage;
- explicitly defer episode status/event transition semantics and quantitative commitment-to-delivery reconciliation;
- retain positive-duration intervals and episode-end terminal records as implementation conventions only, not universal scientific rules;
- distinguish the bounded H0 representational contribution from empirical or causal validation.

Latest PR #50 head at this update: `94d8b339f51cc3fd50e30aa801992d8a6c047c3e`. H0 CI run `50966228491` passed 75 tests with 95.35% line/branch coverage; Python Code Quality run `50966228518` passed; repository Python CI run `50966228669` passed 497 tests. The repository's 100% coverage gate applies to explicitly selected V2.0.5 modules, not the whole repository.

PR #50 remains open, draft and unmerged. The feature branch is 124 commits ahead and zero behind `v3.0.1` at the latest comparison. Final integration-branch CI and frozen V1/V2 baseline checks remain required after merge. No tag has been created; the user retains merge and release/tagging authority.


### 16.8 H0 implementation integrated — 22 December 2026

PR #50 was merged into `v3.0.1` at `c2ee77f9e0738abad7cb8887fda41b444bea5bfd`. The deterministic explicit-input H0 implementation and its design/API/test/implementation documentation are now integrated. This is not release closure.

H0 CI and Python Code Quality passed on the merge commit. Repository Python CI was running at this update. The scientific conclusion remains draft pending user review; final integration CI and frozen V1/V2 baseline checks remain required. No V3.0.1 tag or release has been created.


## Final post-merge verification and baseline scope — 22 December 2026

PR #50 merge commit `c2ee77f9e0738abad7cb8887fda41b444bea5bfd` passed all post-merge checks:
- H0 CI run `50971318475`: 75 tests passed; 95.35% line/branch coverage; benchmark and compilation passed.
- Python Code Quality / Ruff run `50971318466`: passed.
- Repository Python CI run `50971318869`: 497 tests passed in 48.66 seconds; compilation and coverage-artifact upload passed; explicitly selected V2.0.5 modules retained 100% line and branch coverage. The known pre-import coverage warning remains; this is not whole-repository coverage.

The PR diff contains no V1 or V2 model-source changes. The repository Python CI provides V2 regression evidence as stated above. V1 source preservation is established by the changed-file comparison; this should not be described as an independent V1 test run.

The latest integration documentation head `659d799f5abd4bcfe7d7a5c063ccc5dd72af1093` also passed H0 CI run `50971546919` (75 tests; 95.35% line/branch coverage; lint, formatting, benchmark and compilation passed).

PR #50 is merged. V3.0.1 is not yet declared closed: the scientific conclusion remains draft pending user review, and the final release-record review remains. No V3.0.1 tag or release has been created; the user retains tagging and publication authority.


## 16.9 Multi-level, multi-timescale architecture — approved V3.0.2 requirement — 22 December 2026

The user has approved **V3-ARCH-TIME-001** as an architectural requirement and included it in V3.0.2 scope. The authoritative decision is recorded in V3-DEC-REG-001.

The architecture must treat the following as independent dimensions:

1. **Organisational levels:** individuals, relationships, groups, communities, populations and wider social systems, with explicit and justified links among levels.
2. **Temporal processes:** interactions, individual life histories, relationship and group persistence, demographic change, cultural transmission, environmental change and longer-run social transformation. Each process must have an appropriate temporal representation; no organisational level is assigned one universal time unit or update frequency.

The design must explicitly specify process time units and temporal resolution, event timing and ordering, update schedules, cross-level coupling, aggregation/disaggregation, persistence across time, and how observations are recorded when processes operate at different rates. It must examine synchronisation, aliasing, missed or duplicated events, boundary effects, causal ordering, reproducibility and computational cost.

Fixed-step, event-driven and hybrid advancement are candidates for comparative evaluation. No one approach is selected by this requirement. Any optimisation that skips or batches updates must demonstrate that it does not materially change outcomes for the processes concerned, or quantify and disclose the approximation.

### Approved V3.0.2 research and design agenda

Before committing to a detailed implementation, conduct a focused comparative review of relevant precedents, including:

- Mathieu, Morvan and Picault (2018), “Multi-level agent-based simulations: Four design patterns” — explicit coupling between organisational levels and design patterns.
- Brugière, Nguyen-Ngoc and Drogoul (2022), “Handling multiple levels in agent-based models of complex socio-environmental systems: A comprehensive review” — terminology, coupling approaches and limitations.
- Sun et al. (2026), “Multi-level agent-based modelling of social-ecological systems: Bridging the gap between the micro and macro levels” — intermediate levels and micro–macro linkage.
- Silverman et al. (2013), “When Demography Met Social Simulation: A Tale of Two Modelling Approaches” — demographic and behavioural integration across individuals, households and populations.
- Fogarty, Creanza and Feldman (2013), “The role of cultural transmission in human demographic change: an age-structured model” — age structure and cultural/demographic feedback.
- ArchMatNet and relevant Paleolithic cultural-transmission/local-extinction models — spatial groups, camps, mobility, social networks, innovation, learning, exchange and archaeological-scale outputs.
- Nguyen, Howick and Megiddo (2024), “A framework for conceptualising hybrid system dynamics and agent-based simulation models” — hybrid simulation concepts and coupling.
- The social-protocell hypothesis simulation and the 2025 Neolithic expansion model — examples to assess reproductive/demographic, cultural, spatial and generational temporal treatment.

For each selected study, record: model purpose and domain; organisational levels and entities; temporal units and advancement mechanism; event scheduling and update order; cross-level coupling; demography and overlapping generations; cultural transmission and persistence; environmental feedback; spatial/mobility treatment; outputs and archaeological observables; uncertainty and validation; scaling/performance; assumptions and limitations; and what is conceptually reusable or inappropriate for SDS. Distinguish design precedent from empirical support and from a mechanism approved for SDS.

The review should compare at least fixed-step, event-driven and hybrid strategies, including conditions under which each is valid, sources of temporal artefact, reproducibility implications and performance trade-offs. Recommend a design only after the comparison.

### Scope boundaries

This requirement does not approve replaying a particular 65,000-year history, nor any specific starting date, calibration target or historical trajectory. It does not approve births, mortality, migration, reproductive strategies, gender roles, language, trade, warfare, institutions, cultural-learning rules or other substantive mechanisms merely because they appear in precedent models. Each mechanism remains subject to its own evidence review, operational definition and explicit approval. The multi-level/multi-timescale architecture is a structural requirement, not a causal theory.

### Expected V3.0.2 outputs

1. Annotated comparative literature matrix and evidence/reference register.
2. Organisational-level and cross-level coupling specification.
3. Temporal-process inventory with units, resolutions, event types, update rules and persistence semantics.
4. Comparative time-advancement assessment and justified recommendation.
5. Architecture diagrams and interface/data-flow specification.
6. Reproducibility, validation, temporal-resolution sensitivity and performance test plan.
7. Explicit list of unresolved choices and mechanisms requiring separate approval.

**Status:** Approved requirement and V3.0.2 scope item. Detailed architecture and implementation remain pending comparative review and subsequent design approval.

## 16.28 SW-D15 restricted MASON/fixed-step compatibility assessment — 29 December 2026

PR #96 is confirmed merged into `main` at `e08373e35dcebcdebdcf1116c794e6745239c4fa`. The next development work item scheduled in Section 16.27 has been carried out on branch `v3.0.4-swd15-mason-fixed-step-assessment`.

The SW-D15 review confirms both directed event-only paths and promotes them to `SUPPORTED` only through the explicit opt-in `build_restricted_scheduler_switching()` factory:

- `mason_event → fixed_step`: `mason-fixed-step-event-pump-v1`
- `fixed_step → mason_event`: `fixed-step-mason-event-pump-v1`

The fixed-step segment is restricted to exactly one `mason_event_pump` process (stage 0, registration order 0). Mixed fixed-step processes and non-portable or malformed event state are rejected. The other 12 directed pairs remain `NOT_ASSESSED`; the default `SchedulerRuntime` matrix remains `NOT_ASSESSED` for all 20 pairs. No scheduler default, ranking or automatic selection has changed.

The assessment found and fixed a lifecycle mismatch before promotion: an empty MASON queue reported `quiescent`, whereas the fixed-step event pump had been reported `active` because it remained registered. FixedStepABM now aggregates optional process lifecycle declarations. Legacy processes without a declaration remain active; the event pump reports active with pending events and quiescent when empty; completed is reported only when all processes explicitly declare completion. Queue emptiness alone does not imply model completion.

The validated code/test head is `9a980728bc9dce55dbf714044db33080e1564595`:
- Python CI `52366849729`: 1,251 tests passed; source/test compilation passed; 100.00% line and branch coverage.
- Python Code Quality `52366849721`: Ruff lint and formatting passed.
- V3 Fixed-Step ABM Prototype CI `52366849747`: passed.
- MASON event scheduler prototype CI from PR #77 `52068734028`: 61 contract tests passed; MASON scheduler source was unchanged in this assessment.

The scheduler-pair assessment register, lifecycle conformance document and decision register have been updated and read back. Documentation H0 CI run `52367338807` passed. The review-ready implementation is submitted in [PR #97](https://github.com/andy-sizer/social_dynamics_simulation/pull/97), open against `main` from `v3.0.4-swd15-mason-fixed-step-assessment`. PR #97 was merged to `main` at `d028bcb1278092907d9aa2e4c855df28fca58291`. The ChatGPT Project Library remains untouched.

## 47. Integrated terrain-to-river water accounting

**Status: IMPLEMENTED ON ACTIVE DEVELOPMENT BRANCH; VALIDATION PENDING.** Added `implementations/python/src/river_network_integration.py` and its focused tests. The sequence composes terrain D8 surface-runoff routing, unique D8-to-reach catchment attribution, explicit directed-network validation/topological ordering, reach-local storage/stage response, downstream transfer of actual reach outflow and terminal-export accounting.

Every reach requires explicit geometry, initial storage and caller-supplied outflow volume for the interval. Upstream outflow is transferred to the downstream reach once. Runoff not attributed to a declared reach remains explicitly unassigned. The whole-network balance is initial channel storage + assigned catchment runoff = final channel storage + terminal export, within floating-point tolerance.

This is an accounting integration, not a calibrated hydraulic model. No discharge, travel time, floodplain exchange, flood extent or sediment process is inferred. It is not yet registered with `EnvironmentalStepProcess` or exposed in the UI. The new source and test are added to the explicit Ruff allow-list. Final Python CI and Code Quality evidence must be recorded before review readiness. No PR or merge has occurred; no scientific validation is claimed.

Files: `implementations/python/src/river_network_integration.py`; `implementations/python/tests/test_river_network_integration.py`.

## 48. Successive-interval river continuation

**Status: IMPLEMENTED ON ACTIVE DEVELOPMENT BRANCH; VALIDATION PENDING.** `river_network_integration.py` now defines `RiverNetworkContinuationState` and `advance_river_network_interval`. The immutable continuation record carries an interval index and one reach-storage state per reach. Advancing an interval consumes the previous state and returns the next state together with the integrated terrain/catchment/network/channel accounting result. This supports explicit successive intervals, restart and deterministic replay without creating a second clock or scheduler.

Tests cover two intervals, storage carry-over, zero-runoff continuation, conservation and deterministic replay. This remains an explicit-input accounting API, not an environmental scheduler process; time-step duration and discharge/outflow physics remain caller responsibilities. Final CI/quality evidence is pending.

## 49. Integrated tributary confluence verification

Added a focused integration test in `test_river_network_integration.py` for two tributary reaches converging on one downstream reach. It verifies that each upstream explicit outflow is transferred once, that downstream inflow includes local catchment runoff plus both tributaries, and that final storage plus terminal export closes the whole-network balance. This is engineering test coverage only, not scientific validation. Final latest-head Python CI is pending; Ruff has passed on the preceding code head.

## 50. Integrated river accounting — engineering verification

**Status: IMPLEMENTED; PYTHON CI AND CODE QUALITY PASSED; PR PREPARATION READY.** Latest code head `b81e888d5fa7b0b14a5849b214d7a2e6536f9f1f` passed Python CI run `52379499879` (1,307 tests; source/test compilation passed; configured repository line and branch coverage 100.00%) and Python Code Quality run `52379499813` (Ruff lint and formatting passed). Coverage figures refer to the repository workflow's configured scope, not a per-new-module coverage assertion.

The implementation now covers explicit-input reach storage/stage response, directed network routing, local D8 runoff catchment attribution, the integrated terrain-to-river accounting sequence, restartable interval continuation and tributary confluence accounting. Whole-network conservation tests include internal transfers, final storage and terminal export. Unassigned runoff remains explicit.

The H0 documentation workflow on the latest documentation commit is the final pre-PR check. No PR has yet been opened. No scientific validation, calibrated discharge law, travel-time model, floodplain exchange or flood extent is claimed.

## 51. PR #98 — integrated terrain-to-river water accounting

**Status: OPEN; NOT MERGED.** Review PR [#98](https://github.com/andy-sizer/social_dynamics_simulation/pull/98) targets `main` from `v3.0.4-river-response-and-water-accounting`. PR head at opening: `30ef1fddbb154d7e2796b49b870fce2917833703`. The pre-PR Python CI (1,307 tests, compilation, configured 100% line/branch coverage), Ruff lint/formatting and H0 documentation workflow passed. PR-specific checks and review are pending. Do not treat this as merged or scientifically validated.

## 52. PR #98 — PR-wide verification passed

**Status: OPEN; UNMERGED; REVIEW READY.** Latest code-bearing commit `b57c0c8a2e2aad4ff4ddbe2c7eb07740d889648a`; later branch commits update only persistent project documentation. PR-triggered checks on the documentation-bearing PR head passed:
- Python CI `52380214473`: 1,307 tests; source/test compilation; configured repository line/branch coverage 100.00%.
- Python Code Quality `52380214565`: Ruff lint and changed-file formatting.
- V3 Collective Action H0 CI `52380214579`: API/property tests, non-gating scale benchmark and compilation.

The PR is [#98](https://github.com/andy-sizer/social_dynamics_simulation/pull/98), targeting `main`. It remains open and unmerged. No scientific validation is claimed. Do not merge without explicit user authorisation.

### Change history

| Date | Change | Status |
|---|---|---|
| 22 Dec 2026 | Adds V3-ARCH-TIME-001 and the approved V3.0.2 multi-level/multi-timescale architecture requirement, literature-review agenda, scope boundaries and expected outputs. | CONFIRMED |


## 16.10 Initial comparative review — V3.0.2 multi-level and multi-timescale architecture — 23 December 2026

The initial literature comparison and time-advancement assessment are recorded in `docs/architecture/V3_0_2_MULTILEVEL_MULTITIMESCALE_COMPARATIVE_REVIEW_001.md` (V3-ARCH-REVIEW-001).

The review covers multi-level ABM design patterns and reviews; demographic ABM; age-structured cultural transmission; ArchMatNet; Paleolithic local-extinction/cultural-diversity modelling; hybrid simulation conceptualisation; the social-protocell hypothesis simulation; and Neolithic expansion examples using generation-based and annual/overlapping-generation time.

The report compares fixed-step, event-driven and hybrid time advancement, and distinguishes process time, scheduler time and observation time. It deliberately selects no scheduler and approves no substantive social mechanism. A hybrid scheduler is identified only as a candidate for further deliberation; fixed-step and event-driven approaches remain open.

**Status:** Research steps 1 and 2 completed at an initial comparative level. User deliberation is the next gate. Detailed architecture, scheduler selection and implementation remain pending.


## 16.11 Time-advancement implementation comparison — 23 December 2026

The implementation-pattern comparison is recorded in `docs/architecture/V3_0_2_TIME_ADVANCEMENT_IMPLEMENTATION_COMPARISON_001.md` (V3-ARCH-IMPL-REVIEW-001).

The study examines:
- Mesa's Python ABM model-step/event-queue combination, including priorities, cancellation, event chaining and its own tick-versus-event benchmark;
- AnyLogic's engine-level time-step/event-step processing and synchronous/asynchronous/mixed agent execution;
- MASON's recurring and one-off event queue, explicit event ordering and warning about unstable equal-time/equal-order ties;
- SimPy's generator-based pure discrete-event execution;
- conventional fixed-step ABM activation patterns.

The comparison identifies a hybrid pattern as a promising candidate for SDS, not a selected design. It emphasises that event scheduling is not automatically faster; performance depends on the work removed, event density, active population, queue overhead and equivalent process semantics. It also identifies deterministic same-time ordering, event cancellation/invalidation, multi-rate scheduling, independent observation schedules and checkpoint/restart as matters requiring explicit design.

**Status:** Implementation-pattern study completed at an initial level. The user has expressed a preliminary belief that hybrid may ultimately be adopted, but no scheduler has been selected or approved. Deliberation remains the next gate. No code or social mechanism is authorised by this study.


## 16.12 Approved five-prototype scheduler experiment — V3.0.2 — 23 December 2026

The user has approved the V3.0.2 scheduler experiment recorded as **V3-ARCH-SCHED-EXP-001** in V3-DEC-REG-001. Five genuine experimental implementations are to be developed and studied in this order:

1. Conventional fixed-step ABM.
2. MASON-style event scheduler.
3. SimPy-style process-based discrete-event simulation.
4. Mesa-style hybrid ABM.
5. AnyLogic-style engine-level hybrid.

The order is the agreed easiest-to-most-difficult implementation sequence, not an advance ranking of scientific or engineering merit and not a commitment to adopt a framework verbatim.

The prototypes should use common scenario definitions, process descriptions, inputs and comparable outputs through a shared harness where feasible. Their scheduler implementations must remain independently inspectable. Intended process semantics and correctness must be established before performance results are interpreted.

The user explicitly declined to predefine final evaluation criteria at this stage. No weighted scorecard, thresholds or winner are approved. Results and observations are to be collected first, followed by a deliberation on their interpretation and the final evaluation criteria. The eventual outcome may be one or two complementary implementations if evidence supports that choice.

A technical report for both internal use and external readers is a required deliverable. It will describe the implementation approaches, actual prototype designs and assumptions, shared harness and scenarios, evaluation process, results, limitations and the reasoning for the eventual recommendation. It must distinguish planned work from completed work and measured findings from interpretation, and be maintained during the exercise.

**Status:** Workstream and sequence approved; implementation pending. No final scheduler, final evaluation scorecard, substantive social mechanism or historical simulation is approved by this decision.


### 16.12.1 Explicit confirmation — 23 December 2026

The user explicitly confirmed the four controls in V3-ARCH-SCHED-EXP-001 and the public-facing methods and results report. This ratifies the experimental protocol. It does not predefine final evaluation criteria, thresholds or a preferred implementation. Results are to be collected before final deliberation.


## 16.13 V3.0.2 integration branch and PR targeting — 24 December 2026

A dedicated V3.0.2 integration branch, `v3.0.2`, has been created from the `v3.0.1` integration tip. This corrects the previous arrangement in which V3.0.2 experimental pull requests incorrectly targeted `v3.0.1`.

The following pull requests now target `v3.0.2`:
- #52 — conventional fixed-step ABM scheduler.
- #53 — MASON-style event scheduler.
- #54 — SimPy-style process-based DES scheduler.
- #55 — Mesa-style hybrid ABM scheduler.
- #56 — AnyLogic-style engine-level hybrid scheduler.
- #57 — common scheduler scenario catalogue and trace schema.
- #59 — S10/S14 correctness scenarios and related scheduler follow-up.

All seven remain open and in draft. Their head branches remain independent. No PR was merged, no branch was deleted, and no scheduler was selected. Before integration, each PR still requires review against the new base, dependency/conflict assessment, and whatever verification is available. GitHub Actions compute is currently exhausted, so no new CI pass is implied by the retargeting.

**GitHub status:** branch creation and all seven PR base changes completed; PR base values verified as `v3.0.2`. The decision ledger and this master register are updated on the integration branch. **Library status:** not updated; the prior upload issue remains unresolved.


## 16.14 V3.0.2 pull-request integration readiness review — 24 December 2026

Added `docs/architecture/V3_0_2_PR_INTEGRATION_READINESS_REVIEW_001.md` (V3-ARCH-PR-INTEGRATION-001). A live GitHub comparison of PRs #52–#57 and #59 found all seven open/draft PRs two commits behind `v3.0.2` and reporting merge state `dirty`. The shared methods/results report and this master register are modified by all seven PRs. PRs #57 and #59 additionally overlap across the common harness, adapter implementation/tests, semantic review and workflow files.

The review recommends controlled task-branch reconciliation, shared-document consolidation, and coordinated treatment of #57/#59 before any merge. No task branch was updated, no conflict was resolved, no PR was merged, and no CI was run. GitHub Actions compute remains exhausted. The latest adapter correction's three new tests remain unexecuted.

**Status:** Review document added on `v3.0.2`; PR integration remains blocked pending conflict reconciliation and available verification. Library not updated.


## 16.15 Five scheduler prototype implementation records — 24 December 2026

The five approved scheduler approaches now each have an initial independent Python prototype, contract tests, and a dedicated workflow. Their historical successful CI results are:

| PR | Prototype | Workflow run | Contract tests |
|---|---|---:|---:|
| #52 | Conventional fixed-step ABM | 51299682661 | 12 |
| #53 | MASON-style event scheduler | 51302073728 | 22 |
| #54 | SimPy-style process DES | 51302591544 | 16 |
| #55 | Mesa-style hybrid ABM | 51302996892 | 9 |
| #56 | AnyLogic-style engine-level hybrid | 51303540191 | 10 |

These are prototype-specific contract tests and are not comparable quality or coverage scores. No runtime/memory benchmark or cross-scheduler performance result has been produced. No scheduler has been selected. The detailed public methods/results report is `docs/architecture/V3_0_2_SCHEDULER_EXPERIMENT_METHODS_AND_RESULTS_001.md` (V3-ARCH-SCHED-REPORT-001).

The prototype PRs remain open and draft. Their historical CI results apply only to the tested commits; they do not verify the later retargeting or branch reconciliation.

## 16.16 Common harness and S10/S14 follow-up — 24 December 2026

PR #57 contains the common scenario catalogue, trace schema, adapter/harness implementation, tests and CI integration. PR #59 adds S10 equal-time/equal-priority tie-breaking and S14 split-run continuity scenarios, together with subsequent event-log registry-adapter work. These two PRs overlap in the common harness source, tests, documentation and workflow files; they require coordinated integration as one evolving workstream.

The current registry-event adapter correction validates event ticks against associated relationship episode start/end ticks and rejects an end event attached to an active episode. Its three new negative tests have not yet been executed because GitHub Actions compute is exhausted and the Python execution allowance was unavailable at last attempt.

**Integration status:** PRs #52–#57 and #59 remain open, draft and unmerged, all targeting `v3.0.2`. All were reported `dirty` before controlled reconciliation. The consolidated report and this register now live on `v3.0.2`. No merge, scheduler choice, paid compute use or release is authorised by these records.


## 16.17 Scheduler PR branch reconciliation completed — 24 December 2026

Following the initial conflict assessment, all seven scheduler/event-logging PR heads have been reconciled with the `v3.0.2` integration base using explicit merge commits. The shared methods/results report was consolidated on `v3.0.2`; this register now records all five prototype-specific historical CI results and the #57/#59 relationship.

| PR | Reconciliation commit | Behind `v3.0.2` | GitHub merge state |
|---|---|---:|---|
| #52 | `c19e48d81b9c4cbef4473dbc3a0f3936a94b57bf` | 0 | clean |
| #53 | `cf4e006a8751e6cad775d62bf7992fb9f96f7d1d` | 0 | clean |
| #54 | `f3c7c6c6a91afe7dd2f4f1315a41c4751099d9b1` | 0 | clean |
| #55 | `a6fa09818f81a871b020fcf1382496240fc5ba6e` | 0 | clean |
| #56 | `5486ac0ca647b4e7339751b00c053491fd3661d1` | 0 | clean |
| #57 | `97e82f4c076b1f2f1fca03a1b4dd121c19d55eac` | 0 | clean |
| #59 | `35ca59286eca7d6ff44682e501ea932c5370ef0b` | 0 | clean |

PR #59's merge commit includes the reconciled #57 merge commit as an ancestor and retains the later #59 versions of overlapping harness code, tests, semantic review and Python quality workflow. The recommended merge order is #57 before #59. All seven PRs remain open, draft and unmerged. No branch was deleted and no scheduler was selected.

GitHub's clean mergeability result is not a test result. GitHub Actions compute is exhausted, and execution-based verification of the reconciled heads—particularly the latest registry-event adapter correction—remains outstanding. No paid compute was used.

**GitHub status:** reconciliation complete; all seven PRs verified clean and zero commits behind. No PR merged.  
**Library status:** not updated; prior upload problem unresolved.


## 16.18 Static review correction — Prototype 2 duplicate import — 24 December 2026

Static inspection of the reconciled MASON-style event scheduler branch found a duplicated `field` import in `implementations/python/src/event_scheduler.py`. The duplicate was introduced after the historical successful CI run 51302073728 (tested head `5e4ec39a195ba024b2b26058b4ae0fdf37ec838d`). It was corrected on the Prototype 2 branch in commit `f8f8bbeb6685a4426bda573a2ceeaa1e3dc590a9`.

The correction has not been linted or tested after the change because GitHub Actions compute is exhausted. The earlier CI pass does not verify the corrected branch head.

**Status:** Static correction committed; execution verification pending.


## 16.19 Registry event adapter static review and integration boundary — 24 December 2026

A source-level review of the current PR #59 head `9755ffe8c7e32f23f7c790269baa76b888379cf6` inspected the adapter, its 18 test functions (27 parametrically enumerated cases), both producer modules, the dedicated workflow and event-log contracts. No definite source-mapping defect was identified. The review preserves the ten-event approved initial scope and the user's no-arbitrary-order rule.

The current test source has not been executed at this head. A previous connector-assisted 10-test pilot applies only to an earlier source snapshot. GitHub Actions compute is exhausted and repeated failures, including the minimal startup diagnostic, exposed no runner assignment or executed steps. Current-head pytest, Ruff, compilation and full regression remain outstanding.

New records:
- `docs/architecture/V3_0_2_REGISTRY_EVENT_ADAPTER_STATIC_REVIEW_001.md` (V3-REV-EVENT-ADAPTER-001).
- `docs/architecture/V3_0_2_EVENT_LOG_INTEGRATION_BOUNDARY_PROPOSAL_001.md` (V3-ARCH-EVENT-LOG-INTEGRATION-001).
- `docs/architecture/V3_0_2_EVENT_LOG_ADAPTER_ACCEPTANCE_REVIEW_001.md` (V3-ACC-EVENT-ADAPTER-001).

The source-channel audit confirms that typed interaction observations, observer reports, H0 supplied coordination evidence, scheduler traces and derived diagnostics remain separate from the initial registry event history. No expansion of the approved event scope is made.

**Status:** static review complete; adapter execution acceptance pending; complete logging integration not implemented. PR #59 remains draft/open/unmerged. No scheduler, storage, UI, recording default or release is selected. GitHub Actions and Python execution constraints remain. Library copy not updated.


## 16.20 V3.0.3 runtime lifecycle merge and RNG-01 owner-decision packet — 26 December 2026

### Runtime lifecycle merge reconciliation

PR #69, **Implement V3 runtime lifecycle across all scheduler adapters**, was merged by the project owner into `v3.0.3` at merge commit `18c79f878b86573051dede939675ab2faacca772`. The development branch `v3.0.3-runtime-lifecycle-decision` was deleted after merge. The final PR-head checks passed: Python CI (776 tests and compileall), Python Code Quality, Engine Hybrid, Mesa Hybrid and MASON Event Scheduler. The earlier PR #69 entries describing it as open/unmerged are historical and superseded by this reconciliation. The merge does not imply that checkpoint/restore or live scheduler switching is implemented.

### RNG-01 decision packet

A new owner-decision proposal is recorded at `docs/architecture/V3_RNG_01_OWNER_DECISION_PACKET_001.md` (document ID `V3-RNG-01-ODP-001`). It is on branch `v3.0.3-rng-01-owner-decision`, created from the merged `v3.0.3` baseline. It compares Philox4x64-10, Philox4x32-10, Threefry and PCG64DXSM and recommends decisions RNG-D1 through RNG-D5 covering run ownership/injection, named stream derivation, algorithm/version, snapshots/conformance and seed policy.

**Historical status at packet preparation:** proposal prepared. Superseded by explicit owner approval on 26 December 2026: RNG-D1 through RNG-D5 were accepted without amendment and implementation is authorised within the packet's scope. The approved bit generator is Philox4x64-10; the 128-bit root seed and versioned derivation/snapshot formats are specified in the packet. V2 remains unchanged; full checkpoint/restore and live scheduler switching remain separate work.


### RNG-01 owner approval and initial implementation — 26 December 2026

The project owner accepted all five RNG-01 recommendations without amendment. The initial implementation slice is on `v3.0.3-rng-01-owner-decision`:
- pure-Python Philox4x64-10 core and deterministic named streams;
- 128-bit caller-seed default and explicit OS-entropy mode with provenance;
- immutable versioned RNG snapshots and canonical JSON restore;
- Random123 reference vector and project derivation vectors;
- focused tests for vectors, stream isolation, seed/path validation, snapshots, entropy provenance and counter exhaustion.

**Verification status:** implementation committed; GitHub Actions checks pending. Runtime/model injection and run-manifest integration are not yet complete. No V2 source changes. Full simulation checkpoint/restore and live scheduler switching remain separate milestones.


### RNG-01 verification checkpoint — 26 December 2026

Latest implementation head `1371c87239ff6c7ca2769cbc09b97eadcb973e05`: Ruff passed (run `51949611746`); Python CI run `51949611773` remained in progress. The previous head passed 814 tests and compileall; 100% line/branch coverage applies only to configured V2 targets. Final verification remains pending on the latest head.


### RNG-01 first-slice verification — 26 December 2026

The RNG core source/test commit `1371c87239ff6c7ca2769cbc09b97eadcb973e05` passed Python CI (run `51949611773`: 815 tests, compileall) and Python Code Quality (run `51949611746`: Ruff lint/format). The 100% line/branch coverage result is restricted to configured V2 targets and does not represent RNG module coverage. Later branch commits were documentation-only. Runtime/model injection and run-manifest integration remain outstanding.


### Runtime integration, configuration migration and benchmark baseline — 26 December 2026

The first RNG-01 implementation is now integrated into the run lifecycle:
- `RunConfig` requires an explicit unsigned 128-bit caller seed, or an explicit `os_entropy` policy. No implicit default seed is permitted.
- The runtime constructs a run-owned `RunContext` and injects it into all five scheduler adapter providers. The context exposes the original model state and the run-owned RNG.
- Cross-adapter tests verify that the same root seed and semantic stream path produce the same word under all five scheduler choices. Scheduler identity is not part of stream derivation.
- The runtime captures an immutable `RunManifest` before adapter initialization/first draw. It records scheduler and runtime schema identity, RNG algorithm/version, derivation schema, exact seed and origin, plus canonical V3 configuration and runtime fingerprints. `RunManifest.to_json()` provides canonical export; persistence to a user-selected filesystem location is intentionally not an implicit runtime side effect.
- Runtime config and run snapshot schema identifiers are now `runtime-config-v2` and `run-snapshot-v2`. The V3 configuration schema was advanced from v1 to v2 because the seed policy is now required. The JSON seed is a canonical unsigned decimal string to preserve all 128 bits across languages. The v1 fixture remains preserved and is explicitly rejected rather than silently migrated.
- A source audit found no process-global `random`/`numpy.random` use in the V3 implementation modules. Existing `numpy.random` use in the frozen V2 `social_dynamics.py` remains untouched; V2 source and behaviour are unchanged.
- V3 model stochastic call sites are not yet present in the current model modules. The run-context injection point is now available; future stochastic V3 operations must obtain randomness through `RunContext.rng`, not process-global RNGs.
- Added a descriptive, non-gating benchmark harness and pull-request workflow. It measures reused-stream draws, named-stream lookup, per-entity stream creation, and snapshot JSON serialization. It does not rank schedulers or impose timing thresholds.

#### Verification on PR head `c52ec8ca450afa7797293fb880b34456415a0eaf`

- Python CI run `51954792313`: **839 tests passed in 25.96s**, compileall passed, coverage artifact uploaded.
- Python Code Quality run `51954792249`: Ruff lint and formatting passed.
- Mesa adapter run `51954792239`: passed.
- Engine hybrid adapter run `51954792222`: passed.
- MASON event adapter run `51954792259`: passed.
- Collective Action H0 run `51954792268`: passed.
- RNG descriptive benchmark run `51954792263`: passed and uploaded artifact [v3-rng-benchmark-c52ec8ca450afa7797293fb880b34456415a0eaf](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/51954792263/artifacts/17915000335).

Benchmark baseline (GitHub-hosted Ubuntu 26.04, Python 3.13.18, 50,000 operations, five repeats, seed 123456789):
- Reused stream: median 0.3083 s, approximately 162,168 uint64 draws/s.
- Named-stream lookup plus draw: median 0.3889 s, approximately 128,570 operations/s.
- Per-entity stream creation plus draw: median 0.8022 s, approximately 62,331 operations/s.
- Snapshot JSON for 10,000 materialised streams: median 0.0388 s, approximately 257,520 streams/s.

These are machine- and load-dependent descriptive baselines, not optimisation targets or comparative scheduler results. The workflow stores raw samples, checksums, environment metadata and commit provenance in the artifact. The 100.00% line/branch coverage result above applies only to the repository's configured V2 coverage targets; it is not a claim of full coverage for the new RNG/runtime modules.

PR #70 was merged by the project owner into `v3.0.3` at `47ce785412583433bd2ebabe7952350ebec14aa3`. The project owner retains review and merge authority. Full simulation checkpoint/restore, live scheduler switching, and model-specific stochastic call sites remain separate follow-on work.


### Final PR-head verification — 26 December 2026

Verified against PR #70 head `22f54c28dd696294884c61148d0e4b830e201760`:
- All seven GitHub Actions checks completed successfully: Python CI, Python Code Quality/Ruff, Mesa-style hybrid adapter contract, engine-level hybrid adapter contract, MASON-style event scheduler contract, Collective Action H0 contract, and the non-gating RNG descriptive benchmark.
- Python CI reports **839 passed in 35.44s**, compileall passed, and the configured coverage gate reported 100.00% line and branch coverage for its configured V2 targets. The Python command explicitly excludes `tests/test_scheduler_experiment.py` and `tests/test_scheduler_adapters.py`; the separate adapter/contract workflows listed above passed. The coverage percentage is not a claim of 100% coverage for the new RNG/runtime modules.
- Ruff lint and formatting passed.
- The RNG benchmark completed with 50,000 operations and five repeats and uploaded artifact [v3-rng-benchmark-22f54c28dd696294884c61148d0e4b830e201760](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/51955085509/artifacts/17915200596). Reported approximate throughput: reused stream 304,820 draws/s; named-stream lookup plus draw 145,339 operations/s; per-entity stream creation plus draw 70,259 operations/s; materialised-stream snapshot JSON 183,856 operations/s. These are descriptive, machine-dependent measurements, not scheduler rankings or timing gates.
- PR #70 was merged by the project owner into `v3.0.3` at `47ce785412583433bd2ebabe7952350ebec14aa3`. The project owner retains review and merge authority. Full simulation checkpoint/restore, live scheduler switching, and future model-specific stochastic call-site adoption remain outside this completed implementation slice.



## New architecture proposal — V3 checkpoint and restore (26 December 2026)

- **Document ID:** V3-ARCH-CHECKPOINT-RESTORE-001
- **Title:** V3 Checkpoint and Restore — Owner Decision Packet 001
- **Location:** `docs/architecture/V3_CHECKPOINT_RESTORE_OWNER_DECISION_PACKET_001.md`
- **Branch:** `v3.0.3-checkpoint-restore-contract`
- **Status:** Proposed for owner decision; no implementation authorised.
- **Purpose:** Define exact safe-point checkpoint capture and same-scheduler restore, including model, scheduler, RNG, manifest, producer/input cursors, integrity, schema evolution and atomic persistence.
- **Dependencies:** merged runtime lifecycle (PR #69) and RNG-01 (PR #70).
- **Explicit boundary:** no cross-scheduler migration or live scheduler switching; those require a separate contract.


## 17. Live scheduler switching — proposed owner decision gate (27 December 2026)

The architectural requirement is confirmed: users choose a scheduler per run and must be able to switch schedulers during an active run. All five schedulers remain supported alternatives; no winner or benchmark-selected default is implied.

The detailed public API, safe-point semantics, transfer envelope, directed compatibility matrix, exact semantic fidelity, atomic commit/rollback, diagnostics and implementation sequence are **not yet approved**. They are consolidated in:

- **Document:** `V3.0.3 Live Scheduler Switching — Owner Decision Packet 001`
- **Document ID:** `V3-SWITCH-001`
- **Path:** `docs/architecture/V3_LIVE_SCHEDULER_SWITCH_OWNER_DECISION_PACKET_001.md`
- **Branch:** `v3.0.3-live-scheduler-switch-contract`
- **Status:** PROPOSED — owner decision required; no switching implementation authorised.

The packet proposes 11 independently reviewable decisions (SW-D1–SW-D11) and nine dependent implementation tasks (SW-T01–SW-T09). It requires assessment of all 20 directed non-self scheduler pairs and exact model-semantic continuation evidence before any pair is enabled. Unsupported pairs remain explicitly unsupported; the proposal does not require universal compatibility.

**Dependencies and status:** PR #69 (runtime lifecycle), PR #70 (RNG-01), and PR #72 (portable same-scheduler checkpoint/restore) are merged into `v3.0.3`. Same-scheduler checkpoint/restore does not establish cross-scheduler transfer.

No implementation, PR, merge or scheduler default change is authorised by this proposal. Owner approval is required before implementation.

**Document-control status:** the decision ledger records the confirmed architectural requirement separately from the pending detailed contract decisions. This master register and the V3 decision ledger were updated together on 27 December 2026.


### 17.1 Owner feedback — preserve logical run and complete history across scheduler switches (27 December 2026)

The live scheduler-switch owner decision packet was amended after owner feedback. It now distinguishes the logical simulation run from a scheduler adapter's live backend resources. A successful switch continues the same run under a new scheduler; only the obsolete backend resources may be disposed after commit. The ordered history across all scheduler segments, switch attempts/outcomes, and recorded model/event/observation history must remain available after run termination. Explicit history recording, persistence and retention semantics are required.

**Decision:** SW-D12 added to V3-SWITCH-001; pending owner approval. No implementation authorised. See docs/architecture/V3_LIVE_SCHEDULER_SWITCH_OWNER_DECISION_PACKET_001.md.


### 17.2 Owner approval and implementation start — live scheduler switching (27 December 2026)

Owner approval received for SW-D1 through SW-D12. The live scheduler-switch proposal is now approved for implementation within its stated scope. Implementation branch: `v3.0.3-live-scheduler-switch-implementation`. Initial source foundations include a versioned JSON-only scheduler transfer envelope, a 20-directed-pair matrix initializer with all pairs explicitly NOT_ASSESSED, and an append-only logical run-history component with integrity-checked JSON export/restore. These components have not yet been executed in CI. Runtime integration, full model-visible event/observation capture, adapter transfer support, pairwise compatibility evidence and end-to-end switch tests remain in progress. No PR has been opened; no scheduler pair is enabled; integration branch remains unchanged.


### 17.3 Scheduler switching Phase A foundations and verification (27 December 2026)

The approved implementation branch adds a portable transfer envelope (`sds-scheduler-transfer-v1`) that includes the complete integrity-checked run-history JSON and validates the history run ID against the logical run ID; an append-only `RunHistory` component for scheduler segments, model events, observations and switch attempts; and an evidence-gated compatibility matrix for all 20 directed non-self scheduler pairs. Focused tests and Ruff allow-list entries have been added. The compatibility matrix begins with every pair NOT_ASSESSED and cannot mark a pair supported without a feature profile and test evidence.

An intermediate implementation head (`2c9dcc28faff4d13fcf851b770c2d26a49609de6`) passed Python CI with 954 tests and passed Python Code Quality. Subsequent changes adding run-history embedding and compatibility-matrix code are undergoing fresh CI; latest-head verification is pending. Runtime integration, complete model-visible event/observation capture, scheduler-specific cross-import/export, two-phase runtime switching, pairwise equivalence and failure-injection tests remain outstanding. No pair is enabled, no PR opened, and the integration branch remains unchanged.


### 17.4 Atomic run-history persistence foundation (27 December 2026)

Added `run_history_store.py` and tests. `AtomicRunHistoryStore` atomically persists complete history snapshots, accepts only exact-prefix progression (therefore rejects truncation or rewriting of earlier records), reloads through integrity/schema validation, and exposes no delete operation. It uses hashed run-ID filenames and same-directory temporary-file replacement with fsync. It is not yet integrated into `SchedulerRuntime`; runtime-level serialization and persistence calls at run lifecycle/switch boundaries remain to be implemented. Ruff passed at intermediate head `b5f44821c26515bc3687be90eaf28be28542b750`; CI for the added store is pending on the current branch head.


### 17.5 Latest verification checkpoint and remaining integration work (27 December 2026)

At intermediate head `f80cb561fd8a87c7aa5fa52666e0e922f5bdd106`, Python Code Quality passed and Python CI reported 963 passed with one failed run-history ordering assertion. The expected test sequence was corrected to match the designed order (switch attempt while source segment is active, then source-segment close). Code Quality at `06ed3707fd9a036d7b02c8aeec69ca460f36f56f` failed only on formatting of that test; Ruff formatting was corrected at `71fa69f68f7c127d81a1a419a00fac13d5675dfa`. Python CI and Python Code Quality for `71fa69f68f7c127d81a1a419a00fac13d5675dfa` are queued at this update; latest-head success is not claimed.

The implementation is not yet PR-ready. Remaining work includes wiring the history object and persistence into `SchedulerRuntime`, ensuring complete model event/observation capture, preserving history through checkpoint/restore, implementing adapter transfer/export/import, assessing all 20 directed pairs, and adding exact continuation plus two-phase rollback/failure-injection tests. No scheduler pair is enabled and the integration branch is unchanged.

### 17.6 Runtime-owned run history integration (27 December 2026)

The implementation branch now integrates append-only RunHistory with newly created runtime runs. Scheduler segments are opened at creation and closed on stop, completion, initialization failure and advancement failure. Optional AtomicRunHistoryStore persistence is invoked at creation, explicit event/observation append and segment closure. Runtime methods expose explicit model-event and observation recording plus complete JSON history export. A focused test checks ordered records and persisted read-back.

The recorder is explicit rather than automatic: all model-visible transitions and observations still need their producers to call the recording API. Checkpoint schema v1 does not carry history; restore therefore does not invent a partial history and reports history unavailable unless continuity is added in a future compatible extension. Sidecar restore, checkpoint/history atomicity, full model-pipeline instrumentation, cross-scheduler transfer and switch transaction remain outstanding. The first quality failure (runtime constructor syntax) was corrected; latest CI remains queued/in progress and is not yet claimed as passing. No scheduler pair is enabled, no PR opened, and integration branch remains unchanged.

### 17.7 Checkpoint restore history sidecar continuity (27 December 2026)

The runtime restore API now accepts an optional explicit RunHistory sidecar. It validates logical run identity, active scheduler and that the latest history tick does not exceed the checkpoint tick, then makes a detached copy the restored run's history. A focused test covers history export, checkpoint restore with sidecar, continued recording and final closure. When no sidecar is supplied, the runtime reports history unavailable rather than claiming an incomplete history is complete. Checkpoint schema v1 remains unchanged: it does not embed history or atomically commit checkpoint and history; this is a separate sidecar workflow.

### 17.8 Runtime switch-request API foundation (27 December 2026)

A runtime-owned switch_scheduler request method now uses the existing per-run mutation gate and returns a detached versioned result. Same-scheduler requests return already_selected without rebuilding a backend or changing snapshot revision; unknown targets are rejected. For cross-scheduler requests the evidence matrix is consulted. All 20 pairs remain NOT_ASSESSED, so the runtime records the attempt in the continuous run history and returns not_assessed without touching the source or creating a target backend. Focused tests verify audit persistence and no backend mutation. This is not a working live-switch implementation: adapter transfer, two-phase commit/rollback, pairwise exact trace evidence and failure-injection remain outstanding. Formatting issues from the first switch API commit were corrected; latest CI is pending. No PR opened; integration branch unchanged.

### 17.9 Verification checkpoint — runtime history and switch request (27 December 2026)

Python Code Quality passed at b0038575ebba24b9b6883e92f401a8a205fa8850. Python CI passed at preceding implementation head 658bc83a530ecc7fc76fee19f6617ae3750055b6 with 968 tests passed. The later b0038575 commit adds a conservative guard preventing a switch when a restored run lacks a history sidecar; CI for that latest code commit is still in progress. V3 Collective Action H0 CI passed on the documentation-update commits. No PR has been opened; no pair is enabled and integration branch remains unchanged.

### 17.10 Checkpoint v2 and history instrumentation seam (27 December 2026)

Checkpoint schema `sds-checkpoint-v2` embeds the complete canonical run-history envelope with checkpoint integrity protection and validates logical run ID, active scheduler and tick. Restore uses embedded history without a separate sidecar. Explicit sidecars are accepted only if exactly equal to embedded history. Legacy v1 remains readable but carries no history.

The runtime now supplies a `RunHistoryRecorder` through `RunContext`; model/event producers can append typed events and observations with explicit ticks, and the runtime persists the history after each completed advance. The seam is ready for model instrumentation; producers still need to call it at their scientific event/observation points.

### 17.11 Directed scheduler transfer profile registry (27 December 2026)

Pair-specific transfer profiles now define source/target scheduler IDs, profile and state-schema IDs, a JSON-only state translator and evidence references. Translation detaches and validates source and target data. Runtime switch assessment now requires the profile identity and evidence set to match a SUPPORTED compatibility-matrix entry. No pair is enabled; target staging, model-state reconstruction, RNG validation, commit/rollback and exact pairwise trace tests remain outstanding. Python CI passed at `3faec5d31f1133beb36b411a4af2cf1c5e685979`; the Code Quality formatting-only failure was corrected at `f5fc6ec5b2717eba3c213d4e094de806d26b9518`, with latest-head verification pending.

### 17.12 Two-phase scheduler switch and provenance continuity (27 December 2026)

The runtime now implements a staged two-phase switch transaction for evidence-enabled directed pairs. It requires a matching `SUPPORTED` compatibility entry and transfer profile, source export/target import capabilities, and explicit model-state codecs/exporter/factory. It reconstructs a detached target model and RNG, translates source scheduler state, initializes/imports the target, validates target tick/status, unchanged model state and RNG, and transfer-envelope integrity, then persists a staged history transition before commit. On target preparation/validation failure, the target is closed and the source remains active; the failure is appended to history. Source cleanup failure after commit is explicit and terminal.

Run manifest v2 preserves initial and active scheduler IDs. Checkpoint v2 embeds complete history and restores a switched run under its existing logical run ID. Generic fake-adapter tests cover successful transfer, rollback on target model mutation, and checkpoint/restore after switching. They do not prove compatibility of any real scheduler pair. All 20 production directed pairs remain `NOT_ASSESSED` pending pair-specific translators, exact trace equivalence and failure-injection evidence. Python CI passed at `3f467e3dc02dc0c37f22b9b81d3f0bf7b30bbba8` with 976 tests; Code Quality passed at `638d90b2e7903598e7c6dfa711873194867b9fea`; latest-head Python CI remains in progress.

### 17.13 Production scheduler-pair assessment register (27 December 2026)

Added `docs/architecture/V3_SCHEDULER_SWITCH_PAIR_ASSESSMENT_001.md`, enumerating all 20 directed non-self production scheduler pairs with current status `NOT_ASSESSED` and pair-specific mapping gaps. The register explicitly distinguishes not-assessed from unsupported and sets out the evidence needed before any pair can be supported. It is not a scheduler ranking. Latest Python CI `51999307575` passed at `638d90b2e7903598e7c6dfa711873194867b9fea` (976 tests, compilation and coverage upload); Code Quality `51999307675` passed at the same head.

### 17.14 Scheduler-switch all-pairs gate and failure-injection verification (27 December 2026)

Tests now exercise every one of the 20 directed production pair requests and verify that `NOT_ASSESSED` pairs do not create a target backend or mutate the source run. Fake-adapter transaction tests cover successful commit and persisted history, checkpoint/restore after a switch, transfer evidence mismatch, target factory/init/import failure, target model mutation, target RNG consumption, target history mutation, and source cleanup failure after commit. No production pair is thereby enabled; all remain `NOT_ASSESSED` pending real pair-specific state translation and exact trace evidence.

Python CI `52000343432` passed at `48ba4e465393b9153aa4f37bb63cf17f62072b34` with 983 tests, compile and coverage upload. Python Code Quality `52000388696` passed at `e8dde90fcc607e99e14288240a49d02af0369156`; the Python CI run for that formatting-only head was in progress.

### 17.15 Final verification checkpoint (27 December 2026)

Python CI `52000388687` passed at code head `e8dde90fcc607e99e14288240a49d02af0369156` with 983 tests, compilation and coverage upload. Python Code Quality `52000388696` passed at the same code head. The latest branch commits after that code head are documentation updates only.

### Live scheduler switching — pair assessment update (27 December 2026)

The Mesa hybrid ↔ engine hybrid source-level contract comparison is recorded in docs/architecture/V3_SCHEDULER_SWITCH_PAIR_ASSESSMENT_001.md. Mesa recurring processes use point activations, stage priority and per-process step indices; engine time-advance processes operate over positive-duration half-open intervals and are called at event-induced interval splits and integration boundaries. The common event queue representation does not establish process continuation equivalence. Both directed pairs remain NOT_ASSESSED; no translator or pair enablement was added. The assessment identifies proof obligations for a possible restricted dual-protocol profile and does not establish impossibility.

H0 workflow run 52000638015 passed after the previous documentation commits. This confirms the H0 workflow only, not scheduler-switch semantics. The owner decision packet and decision register were updated to retain the same evidence boundary. No PR opened; no merge; integration branch unchanged.

### Mesa/engine semantic test evidence added (27 December 2026)

The scheduler-pair assessment now has an executable test module at `implementations/python/tests/test_hybrid_scheduler_pair_semantics.py`. It contains an aligned no-event baseline and four counterexamples: non-aligned horizon, event-split observation, integration-boundary event visibility, and same-time process ordering. The evidence confirms that dual-protocol process methods do not alone establish switch equivalence. The public runtime does not currently constrain horizon alignment, event placement/observability or cross-scheduler ordering, so both Mesa/engine directions remain `NOT_ASSESSED`; no transfer profile was added. CI result pending.

### Mesa/engine switched-trace test extension (27 December 2026)

The eight-test semantic suite now includes a test-only translation between actual portable Mesa and Engine state. A single-process event-free continuation matches an uninterrupted Mesa reference at aligned tick eight after switching at tick four. The restricted path rejects non-aligned tick two, while an explicitly unsafe test path demonstrates divergence. This narrow fixture is not a production transfer profile and does not establish multi-process, callback/event lifecycle, RNG or runtime transaction equivalence. Both production directions remain NOT_ASSESSED. Python Code Quality run 52006420024 passed; Python CI run 52006420079 is pending/in progress.

### Verification status correction

The previous Python CI attempt `52006420079` failed one non-aligned switched-trace test because the deliberately unsafe path still encountered an activation-alignment guard. The test-only fixture has been corrected and the restricted-path rejection is tested separately. Latest code commit `646e515e5629d5dff6f64f67a4da91aacb05f723`; Python Code Quality `52006619738` and Python CI `52006619742` are pending/in progress. H0 CI `52006567420` passed; no final Python test result is claimed yet.

### Final verification — switched scheduler semantic test addition

Python CI run `52006619742` passed: **991 tests**, compilation passed, and line/branch coverage both reported 100.00%. Python Code Quality run `52006619738` passed Ruff. The eight Mesa/Engine semantic tests are included. H0 run `52006730227` passed lint and H0 API/property tests; scale benchmark was still in progress at this update. No production pair was enabled; both Mesa/Engine directions remain NOT_ASSESSED.

### Fixed-step/Mesa candidate pair assessment (27 December 2026)

The fixed-step and Mesa hybrid scheduler contracts share point activations, integer ticks and stage/registration ordering. A test-only bidirectional translator and six tests were added for a unit-step, event-free two-process fixture; uninterrupted and switched traces match in both directions. Mesa→fixed refuses non-unit steps, pending events and prior event scheduling including cancelled events. No production transfer profile was registered and no matrix status changed because future event creation and full runtime/RNG/history equivalence remain unproven. Both production directions remain NOT_ASSESSED; CI pending.

### V3 model event/observation producer binding

`RunContext.bind_history_to(*producers)` now binds model ledgers to the run's append-only history recorder. Group/party and relationship lifecycle events, interaction observation windows, typed interaction observations and dyadic observation reports are captured. Binding is explicit and must be performed by the model/provider initializer for all relevant producers. The recorder is called before local ledger mutation. Tests added; CI pending. Complete history still depends on wiring every producer.

### Run-history producer continuity update

Timed individual additions now emit `INDIVIDUAL_ADDED`, with a mandatory tick whenever the group registry is history-bound. A runtime test verifies a bound producer records events before and after a generic scheduler switch into one continuous run history. Binding remains an explicit responsibility of each backend/model provider. Latest CI pending.

### Latest scheduler/history verification record

Added bidirectional 30-example Hypothesis trace-equivalence tests for the restricted fixed-step↔Mesa fixture and a runtime test for model-history producer continuity across a generic scheduler switch. Timed individual additions are recorded when a GroupRegistry is history-bound. Python CI `52008348505` passed 1,012 tests with 100.00% line/branch coverage and successful compilation; Python Code Quality `52008348543` passed; V3 Prototype CI `52008314146` passed 49 focused tests, compilation, deterministic probe and 100% coverage. No production scheduler pair is enabled; all 20 remain NOT_ASSESSED.

### Restricted scheduler-pair translator record

Added strict source translators and bidirectional 30-example Hypothesis trace tests for fixed-step↔Mesa unit-step/event-free process continuation and MASON↔Mesa one-off event-only queue continuation. Same-time ordering and cancellation/rescheduling are tested; recurring events/processes and non-portable callback payloads are rejected. Production transfer profiles remain disabled because scheduler-specific event handles lack a portable rebinding contract and production callback/process equivalence is not established. All 20 production directed pairs remain NOT_ASSESSED. Python CI `52009462946` passed 1,023 tests, compilation and 100.00% line/branch coverage; Python Code Quality `52009462958` passed Ruff.

### New owner decision packet — scheduler-pair compatibility

Added `docs/architecture/V3_SCHEDULER_PAIR_COMPATIBILITY_OWNER_DECISION_PACKET_001.md`. It requests owner decisions D13 (portable event references and scheduler-neutral callback handles) and D14 (shared scheduler-neutral recurring-process/context protocol for fixed-step and Mesa). Both are pending. No implementation or production pair enablement should proceed until approved; approval alone will not mark any pair supported.

### Affiliation evidence run-history integration

AffiliationExperiment now records encounter opportunities and association observations through RunHistoryRecorder, and RunContext binding tests include it. Dynamic producer inventory: GroupRegistry, RelationshipEpisodeLedger, SocialInteractionEvidence, ObservationEvidenceLedger and AffiliationExperiment. H0Ledger is static input; registry_event_adapters is read-only; V2 social_dynamics.py remains unchanged. Dedicated CI `52010303597`: 30 tests passed, 100% line/branch coverage and compilation; full Python CI pending.

### Final affiliation evidence history verification

Python CI `52010303565` passed 1,027 tests, compilation and 100.00% line/branch coverage; Python Code Quality `52010303551` passed; dedicated AffiliationExperiment CI `52010303597` passed 30 tests, compilation and 100% coverage. The five dynamic V3 producer ledgers now support recorder binding. H0Ledger is static scenario input; read-only event adapters do not produce events; V2 remains unchanged.

 
## 16. D13/D14 scheduler-pair contract decisions and implementation

The owner approved D13 and D14 on 27 December 2026:

- **SW-D13 — PortableEventRef:** data-only event identity (logical run ID, event ID, reference schema version); portable callbacks do not receive native scheduler handles; active adapters resolve portable cancel/reschedule operations.
- **SW-D14 — SchedulerNeutralRecurringProcess:** fixed-step and Mesa share a canonical tick/step-index context and versioned process-state contract.

The owner decision packet is `docs/architecture/V3_SCHEDULER_PAIR_COMPATIBILITY_OWNER_DECISION_PACKET_001.md`. Implementation is recorded in `portable_scheduler_contracts.py`, the MASON/Mesa portable schedulers, fixed-step/Mesa process contexts and state translators. State schemas advanced to v2 while same-scheduler v1 restore remains supported. Property-based and runtime tests cover both directions of MASON↔Mesa event-only and fixed-step↔Mesa recurring-process transfer, model/RNG/history preservation and target-initialization rollback.

**Verification status:** Python CI and Code Quality/format reruns are in progress after earlier integration failures were corrected. All 20 production compatibility entries remain NOT_ASSESSED until complete current runs pass and evidence is reviewed. No production pair is enabled by owner approval alone.


## 17. Restricted scheduler-pair support and EngineHybrid D13 extension

D13 PortableEventRef is now implemented in MASON, Mesa and EngineHybrid. MASON provides portable one-off/recurring event scheduling; Mesa and EngineHybrid provide portable one-off event scheduling; all three support portable cancellation/rescheduling. EngineHybrid portable state v2 retains same-scheduler v1 restore. SimPy logical-process state already persists stable event IDs and waiter IDs as data.

D14 is implemented through one shared SchedulerNeutralProcessContext and SchedulerNeutralRecurringProcess contract for fixed-step and Mesa. Four restricted directed profiles are available through build_restricted_scheduler_switching(): fixed-step↔Mesa recurring-process and MASON↔Mesa event-only. The opt-in matrix supports only those four; the remaining 16 are NOT_ASSESSED. The default SchedulerRuntime matrix remains entirely NOT_ASSESSED.

Python CI 52034045805 passed 1,062 tests, compilation and 100% line/branch coverage; EngineHybrid focused CI 52034497498 passed 40 tests, lint and compilation. Code Quality 52034497509 passed. A final EngineHybrid legacy-v1 restore test was added afterwards; current full CI and focused workflow reruns are pending.

 
## 18. Final D13/D14 implementation and verification status

D13 and D14 are implemented within approved scope. Portable event references cover MASON, Mesa and EngineHybrid; SimPy logical-process event/waiter state remains represented by stable data IDs. Fixed-step and Mesa share the recurring-process/context protocol. Four restricted directed pairs are supported through explicit opt-in; 16 remain NOT_ASSESSED. The default runtime matrix remains fully NOT_ASSESSED.

Final verification: Python CI 52034651628 passed 1,063 tests, compilation and 100.00% line/branch coverage; Python Code Quality 52034651683 passed; EngineHybrid focused CI 52034651656 passed 40 tests, lint, formatting and compilation.

## 19. D13 portable-reference ownership hardening

A review found that portable event-reference validation checked the run identity but did not check that the referenced event was created through the portable API. MASON, Mesa and EngineHybrid now require membership in the active portable-reference set before cancellation or rescheduling. Regression tests cover forged references targeting native registered events.

This hardening does not change the four restricted opt-in directed pairs, the 16 NOT_ASSESSED pairs, or the fully NOT_ASSESSED default runtime matrix. Verification is pending for PR #73 commit 673f6005e33f94e38b3f14910a5ee04f647a523c; Python CI, Code Quality, MASON, fixed-step and registry-event adapter checks were queued/in progress at this update.

 
## 19. PR #73 review handoff

The D13/D14 implementation is submitted in PR #73 against v3.0.3: https://github.com/andy-sizer/social_dynamics_simulation/pull/73. All required PR checks passed. Python CI 52036177243 passed 1,069 tests, compilation and 100.00% line/branch coverage; Python Code Quality 52036177150 passed; EngineHybrid focused CI 52036177163 passed 40 tests, lint, formatting and compilation. PR is open and mergeable, not merged; owner review/approval is pending.


## 20. Final PR check confirmation

PR #73 (head 9ce2813def3200895ae2ffa9c1afbf031811a749) is open, mergeable and unmerged. All required check runs completed successfully. Python CI 52036523158 passed 1,069 tests, compilation and 100.00% line/branch coverage; Python Code Quality passed; all focused V3 workflows passed. Owner review/approval is pending.

### Current verification and review status — 27 December 2026

The current development-branch head is `4971f020cb7e85a200efec1f19e02c545fe1f5d8`. Pull request #73 is open against `v3.0.3`, reports mergeable, and remains unmerged pending owner review. All 14 pull-request workflow runs associated with this head completed successfully. Python CI run `52036822868` passed 1,069 tests, source/test compilation, 100.00% line coverage and 100.00% branch coverage; Python Code Quality run `52036823017` passed Ruff lint and formatting. The focused fixed-step, MASON, Mesa, EngineHybrid, registry-event, group, relationship, interaction, observation, affiliation, RNG and H0 workflows also completed successfully.

This confirmation supersedes earlier entries in this document that describe checks as queued, in progress, or pending. The default runtime compatibility matrix remains entirely `NOT_ASSESSED`; the four restricted directed profiles are available only through explicit application opt-in, and the other 16 directed pairs remain `NOT_ASSESSED`. No merge or change to scheduler defaults has occurred.

### Post-merge confirmation — 27 December 2026

PR #73 was merged into `v3.0.3` at 2026-12-27 03:06:33 UTC. Merge commit: `308a9af148985eea91dcdd21f556acbdfad52174`. The associated development branch was deleted by the owner. The integration branch now points to the merge commit.

All 14 workflows triggered for the merge commit completed successfully. Python CI run `52048408875` passed 1,069 tests, source/test compilation and 100.00% line and branch coverage. Python Code Quality run `52048409082` passed. V3 Collective Action H0 CI run `52048408872` passed; the other focused V3 workflows (fixed-step, MASON, Mesa, EngineHybrid, registry event, relationship, interaction, observation and affiliation) also passed.

The merged implementation supports exactly four restricted directed scheduler-transfer profiles through explicit opt-in: fixed-step→Mesa, Mesa→fixed-step, MASON→Mesa and Mesa→MASON. The other 16 directed pairs remain `NOT_ASSESSED`. The default SchedulerRuntime compatibility matrix remains entirely `NOT_ASSESSED`; no scheduler default or ranking changed. These restrictions remain in force after merge.


## 20. Post-merge scheduler-pair assessment and restricted event-only profile — 27 December 2026

The scheduler-pair assessment register now records a fifth scheduler's bounded event-only transfer with EngineHybrid: MASON→EngineHybrid and EngineHybrid→MASON are supported only through explicit opt-in profiles for one-off portable callbacks and no EngineHybrid time-advance processes. Recurring MASON events and non-portable callback records are rejected. The opt-in profile count is six directed pairs; 14 directed pairs remain NOT_ASSESSED. The default SchedulerRuntime matrix remains entirely NOT_ASSESSED.

The pair assessment, translator, semantic tests and runtime transaction tests have been updated on development branch `v3.0.3-engine-mason-event-only-switch`. Python CI run `52049494838` passed 1,083 tests, compilation and the workflow's selected 100.00% line/branch coverage gate at code/test head `91d3c2420142cbb9162a0f82271c7b0fab76d074`; Python Code Quality run `52049494841` passed Ruff lint and formatting. The remaining 14 directed pairs are individually assessed in the pair-assessment register. PR #74 is now open against `v3.0.3`; no merge has occurred. The integration branch `v3.0.3` remains unchanged.


## 21. EngineHybrid–MASON pair verification and full remaining-pair assessment — 27 December 2026

The new D13 event-only transfer profile is implemented and tested bidirectionally. The six opt-in directed profiles are fixed-step↔Mesa, MASON↔Mesa and MASON↔EngineHybrid. The other 14 directed pairs remain NOT_ASSESSED; no pair is marked UNSUPPORTED. The default SchedulerRuntime compatibility matrix remains entirely NOT_ASSESSED and no scheduler default or ranking has changed.

Python CI run `52049494838` passed 1,083 tests and compilation at code/test head `91d3c2420142cbb9162a0f82271c7b0fab76d074`; the selected workflow coverage gate reported 100.00% line and branch coverage. Python Code Quality run `52049494841` passed Ruff lint and formatting. The assessment register contains the individual semantic gaps and proof obligations for all 14 remaining directed pairs, and identifies MASON↔fixed-step event-only as the next candidate for contract design—not as an approved or supported pair.

The code and controlled documents are on development branch `v3.0.3-engine-mason-event-only-switch`. The integration branch `v3.0.3` is unchanged. PR #74 is open, mergeable and unmerged; owner review/approval and merge remain outstanding.


## 22. PR #74 owner review handoff — 27 December 2026

PR #74, “Add restricted EngineHybrid–MASON event-only scheduler switching”, is open against `v3.0.3` from `v3.0.3-engine-mason-event-only-switch`. The PR is mergeable and unmerged. All PR checks passed on head `baea297fef86f866d3105681edf2bb71359eea12`:
- Python CI `52049862536`: 1,083 tests passed, compilation passed, selected workflow line/branch coverage gate 100.00% / 100.00%.
- Python Code Quality `52049862460`: Ruff lint and formatting passed.
- V3 Collective Action H0 CI `52049862515`: passed.

The six restricted directed profiles and the 14 remaining NOT_ASSESSED pairs are documented in the scheduler-pair assessment register. The default SchedulerRuntime matrix remains fully NOT_ASSESSED. Owner review/approval and merge are pending. No merge has been performed.


## 23. Final PR-head verification — PR #74 — 27 December 2026

Final PR head `c75fd74cc7dd4411e31fda40cfa590d63aa5ccd8` passed all workflows:
- Python CI `52050089736`: 1,083 tests passed; source/test compilation passed; selected workflow line/branch coverage gate 100.00% / 100.00%.
- Python Code Quality `52050089757`: Ruff lint and formatting passed.
- V3 Collective Action H0 CI `52050089754`: passed.

PR #74 remains open, mergeable and unmerged. The six restricted opt-in pairs remain fixed-step↔Mesa, MASON↔Mesa and MASON↔EngineHybrid; the other 14 directed pairs remain NOT_ASSESSED. The default runtime compatibility matrix remains entirely NOT_ASSESSED. Owner review/approval and merge remain outstanding.


## 24. PR #74 post-merge verification and next scheduler-pair assessment — 27 December 2026

PR #74, “Add restricted EngineHybrid–MASON event-only scheduler switching”, was merged by the owner into `v3.0.3` at 2026-12-27 05:29:21 UTC. Merge commit: `83bef4312c9355061ea34d8895767041cb880b8f`. The development branch was deleted by the owner.

All three workflows triggered on the merge commit completed successfully:
- Python CI run `52062952235`: passed.
- Python Code Quality run `52062952260`: passed.
- V3 Collective Action H0 CI run `52062952200`: passed.

The PR-head Python CI had already passed 1,083 tests, compilation and the selected 100.00% line/branch coverage gate; PR-head Code Quality and H0 checks also passed. The post-merge workflow run confirms integration on the merge commit.

The opt-in factory continues to expose six restricted directed profiles: fixed-step ↔ Mesa, MASON ↔ Mesa, and MASON ↔ EngineHybrid. The remaining 14 directed pairs remain `NOT_ASSESSED`; the default `SchedulerRuntime` compatibility matrix remains entirely `NOT_ASSESSED`. No scheduler default or ranking changed.

### New controlled assessment: MASON ↔ fixed-step event-only topology

The scheduler-pair assessment register now contains a source-level proposal for an event-only fixed-step topology. It requires exactly one D14 scheduler-neutral MASON event-pump process and prohibits other fixed-step model processes in a transferable segment. The pump would preserve the D13 portable event queue, callback bindings, integer tick clock, event order, cancellation/rescheduling, recurring-event state and exclusive-horizon semantics.

This is a **proposal only**. SW-D15 is recorded as PROPOSED in V3-DEC-REG-001. Explicit owner approval is required before implementation. Even after approval, each direction must independently pass exact trace, event lifecycle, RNG/history, checkpoint/restore and rollback evidence before it can be marked supported. Both directed pairs remain `NOT_ASSESSED`.

**Controlled-document updates in this change:** V3_SCHEDULER_SWITCH_PAIR_ASSESSMENT_001, V3-DEC-REG-001 (version 3.4), and V3-DOC-007 (version 0.52). No Library upload was attempted; the Git repository remains the authoritative V3 documentation location.


## 25. V3 run-history producer binding audit — 27 December 2026

Added controlled architecture record `docs/architecture/V3_RUN_HISTORY_MODEL_PRODUCER_BINDING_AUDIT_001.md`.

The audit confirms that the runtime creates and passes a run-scoped history recorder through initialisation, checkpoint restore and scheduler-switch target preparation; the five dynamic producer ledgers expose binding hooks; and `RunContext.bind_history_to()` validates producer binders before invoking them.

The audit did **not** identify a production source-module invocation of `bind_history_to()` or a canonical model/provider assembly function that binds all five producer ledgers. Existing runtime tests bind a subset explicitly and test group-history continuity across a generic scheduler switch. Complete all-five-producer wiring and continuity remain **NOT DEMONSTRATED**.

This is an open engineering gap. The next step is to identify the authoritative V3 model/provider assembly boundary, then bind all five producers there and add integrated before/after switch and checkpoint/restore tests. The audit does not approve inventing a new provider API. H0Ledger remains static input; registry_event_adapters remains read-only.

The decision register is updated to record this open requirement. No source code changed and no production history-completeness claim is made.


## 26. V3 scheduler scaling benchmark design — 27 December 2026

Added `docs/architecture/V3_SCHEDULER_SCALING_BENCHMARK_DESIGN_001.md` following review of the current stage-one runner, scenario adapters, protocol and initial results.

The design records the current harness strengths (correctness/repeatability checks, raw samples, seeded interleaving and traceability) and limitations (fixed-size workloads, Python-traced allocation rather than process RSS, and adapter-level rather than integrated full-model measurement). It defines Stage 2 around the four common all-five-scheduler scenarios, capability-specific workload families, deterministic parameterised workload configurations, scaling/throughput metrics, isolated per-case process memory, property-based correctness checks and multi-environment provenance.

Full-model performance benchmarking is explicitly dependent on identifying the model/provider assembly boundary and demonstrating all-five-producer run-history binding. The design does not select a scheduler winner, introduce ranking/default changes, or imply false semantic equivalence.

The decision register records the design as complete for planning; Stage 2 implementation remains pending. All five scheduler alternatives remain supported.


## 27. PR #75 owner review handoff — 27 December 2026

The documentation-only assessment package is submitted in [PR #75](https://github.com/andy-sizer/social_dynamics_simulation/pull/75) against `v3.0.3` from branch `v3.0.3-mason-fixed-step-event-contract-assessment`.

The PR includes the MASON ↔ fixed-step event-only contract proposal (SW-D15), the run-history producer binding audit, the Stage 2 scheduler scaling benchmark design, and updates to this register and V3-DEC-REG-001. Owner review is requested, especially approval or rejection of the SW-D15 topology. Approval would authorise bounded implementation only; no scheduler pair is enabled by this proposal.

The PR-head V3 Collective Action H0 CI run `52064489249` passed, including formatting/lint, H0 API/property tests, the non-gating scale benchmark and compilation. After merge, V3 Collective Action H0 CI run `52064911785` passed on merge commit `91a4780466c210e7bbda1fb52354b1a865434b43`. PR #75 was merged on 27 December 2026 at 05:48:51 UTC; the development branch was deleted by the owner. The merge commit is now the `v3.0.3` branch head.


## 28. PR #75 merge and post-merge verification — 27 December 2026

PR #75, “Record scheduler-pair, run-history and benchmark assessments”, was merged by the owner into `v3.0.3` at 2026-12-27 05:48:51 UTC. Merge commit: `91a4780466c210e7bbda1fb52354b1a865434b43`. The owner deleted the development branch `v3.0.3-mason-fixed-step-event-contract-assessment`. The current `v3.0.3` branch head was verified to equal the merge commit.

The PR-head V3 Collective Action H0 CI run `52064489249` passed. Post-merge H0 CI run `52064911785` also passed on the merge commit. No other workflow families were triggered by this documentation-only PR.

The merged documentation records:
- the proposed SW-D15 MASON ↔ fixed-step event-only event-pump topology; both directed pairs remain `NOT_ASSESSED`, and explicit owner decision remains required before implementation;
- the open run-history producer integration gap: no production assembly wiring of all five dynamic producers was demonstrated;
- the Stage 2 scheduler scaling benchmark design, with all five schedulers retained as alternatives and no winner/default/ranking change.

This register and V3-DEC-REG-001 are updated in the follow-on documentation-status change. No Library upload was attempted.


## 29. PR #76 merge and document verification — 27 December 2026

PR #76, “Record PR #75 merge and CI verification”, was merged by the owner at 06:08:44 UTC. Merge commit: `8ec342096a49340a8cca3100dc21b46b60147e62`; `v3.0.3` was verified at this head. The documentation H0 checks on the PR branch passed: `52067099062` and `52067104301`.

## 30. SW-D15 approval and bounded implementation — 27 December 2026

The owner approved SW-D15. Implementation is underway on `v3.0.3-mason-fixed-step-event-pump` and is limited to the single-process MASON event-pump topology, portable event references, integer tick intervals, exact exclusive-horizon semantics, recurring callbacks, stable queue restoration and fail-stop dispatch limit. The six previously reviewed directed pairs remain the only production opt-in supported pairs. SW-D15 candidate translators are tested in an isolated test harness; both MASON/fixed-step directions remain `NOT_ASSESSED` in production.

## 31. SW-D15 implementation review correction — 27 December 2026

Review found and corrected premature production exposure of the two SW-D15 candidates. They are no longer present in the production transfer-profile or opt-in switching factories. Candidate-only test wiring exercises both directions without changing product compatibility status. The new runtime test also exercises the per-tick dispatch limit and confirms the event exceeding the limit remains queued while both scheduler layers fail-stop. Final post-integration CI and semantic review remain pending. No PR is opened until all applicable checks pass and the branch is review-ready.

The run-history producer integration gap and Stage 2 scheduler scaling benchmark implementation remain separate open work items. No Library upload was attempted.


## 32. SW-D15 implementation verification and review handoff — 27 December 2026

The corrected SW-D15 candidate implementation passed Python CI at code/test commit `c1cefb3ad44498f0b8df9838ca3360bb1af33606`: 1,111 tests passed, source/test compilation passed, and both line and branch coverage were 100.00% (run `52068317046`). Python Code Quality run `52068317015` passed Ruff lint and formatting.

The implementation includes the fixed-step MASON event-pump process, strict bidirectional state translators, portable queue restoration, and candidate-only test harness. Production opt-in factories continue to expose only the six previously reviewed directed pairs. Both SW-D15 directions remain `NOT_ASSESSED` in production; the default runtime matrix remains entirely `NOT_ASSESSED`.

The test evidence covers uninterrupted-versus-switched trace equivalence, same-tick callback enqueue and priority/sequence order, recurring event state, portable cancellation/rescheduling, checkpoint/restore preserving the logical run ID and full event trace, mixed fixed-step process rejection, invalid state rejection, dispatch-limit fail-stop without dropping the queued event, and target-side-effect rollback.

This implementation branch is ready for owner review after V3 Collective Action H0 CI run `52068485571` passed on commit `87e1f06b60e7a726c9b49bc976e5cdb97c1d60f4`; H0 run `52068480934` also passed on the preceding decision-register commit. No PR has been opened yet. No merge has been performed. The run-history producer wiring gap and Stage 2 scheduler scaling benchmark remain separate open workstreams. No Library upload was attempted.


## 33. Final SW-D15 branch checks — 27 December 2026

The complete SW-D15 candidate implementation has passed all applicable branch checks:
- Python CI `52068317046` on code/test commit `c1cefb3ad44498f0b8df9838ca3360bb1af33606`: 1,111 tests passed, compilation passed, 100.00% line and branch coverage.
- Python Code Quality `52068317015` on the same code/test commit: Ruff lint and formatting passed.
- V3 Collective Action H0 CI `52068485571` on documentation commit `87e1f06b60e7a726c9b49bc976e5cdb97c1d60f4`: passed. H0 run `52068480934` on the preceding decision-register commit also passed.

The production factories still expose only six previously reviewed directed pairs. Both SW-D15 directions remain `NOT_ASSESSED` in production; candidate transfer is confined to the test harness. The default compatibility matrix remains entirely `NOT_ASSESSED`. The branch is ready for owner review. No merge has been performed and no Library upload was attempted.


## 34. PR #77 owner review handoff — 27 December 2026

PR #77, “Implement SW-D15 MASON–fixed-step event-pump candidate”, is open against `v3.0.3` from `v3.0.3-mason-fixed-step-event-pump`. PR head `480da976de5d12cded0795fe361444949847bc09` is based on integration head `8ec342096a49340a8cca3100dc21b46b60147e62`.

All PR-head workflows passed: Python CI `52068734022` (1,111 tests, compilation, 100.00% line/branch coverage); Python Code Quality `52068734046`; V3 Collective Action H0 CI `52068734032`; and V3 MASON-Style Event Scheduler Prototype CI `52068734028` (61 contract tests, lint/format and compilation). PR #77 is mergeable and awaits owner review. No merge has been performed.

The two SW-D15 directions remain `NOT_ASSESSED` in production and are candidate-only; production factories still expose only the six previously reviewed pairs. The default runtime compatibility matrix remains entirely `NOT_ASSESSED`. No Library upload was attempted.


## 35. PR #77 merge and branch cleanup — 27 December 2026

PR #77, “Implement SW-D15 MASON–fixed-step event-pump candidate”, was merged into `v3.0.3`. Merge commit: `b98bbe1a1d6860bdaabf7edf26d00d997a48a815`; the merge commit has the expected parents: prior integration head `8ec342096a49340a8cca3100dc21b46b60147e62` and PR head `82aeff1c3ee525146da7c7e853fd7534637be5ef`. The owner deleted the development branch `v3.0.3-mason-fixed-step-event-pump`; GitHub confirms it no longer exists. The `v3.0.3` integration branch now points to the merge commit.

Post-merge workflows on the merge commit: Python Code Quality `52069313296`, V3 MASON-Style Event Scheduler Prototype CI `52069313358`, and V3 Collective Action H0 CI `52069313479` passed. Python CI `52069313368` was still in progress when this record was prepared; its result is not yet confirmed.

The implementation is now integrated, but the two SW-D15 directions (MASON → fixed-step and fixed-step → MASON) remain `NOT_ASSESSED` in the production compatibility matrix. The implementation PR explicitly retained candidate-only status and did not add either direction to the production transfer-profile or opt-in switching factories. The six previously reviewed directed pairs remain unchanged; the default runtime compatibility matrix remains entirely `NOT_ASSESSED`. No scheduler default or ranking changed.

The run-history producer wiring gap and Stage 2 scheduler scaling benchmark implementation remain open workstreams. No Library upload was attempted.


## 36. V3 run-history producer binding contract — 27 December 2026

A provider-facing contract was added on branch `v3.0.3-run-history-producer-integration` in `implementations/python/src/v3_model_history.py`. The required typed `V3ModelHistoryProducers` bundle contains all five dynamic ledgers (groups, relationships, interactions, observations and affiliations), rejects incomplete/mistyped inventories, and binds them through `RunContext.bind_history_to()` using `bind_v3_model_history_producers()`. Tests cover all-five producer records in one logical history, missing-recorder rejection without partial binding, and re-binding to a restored history with the same run ID.

This is a defined provider contract and test seam, not yet proof of live production integration: the repository does not yet have a canonical full V3 model provider that constructs/owns all five ledgers and invokes the helper. No integrated scheduler-switch/checkpoint test using a live provider has yet passed. The production wiring gap therefore remains open and must not be reported as closed. H0Ledger remains static scenario input and registry_event_adapters remains read-only.

PR #78, “Define V3 model-history producer binding contract”, is open against `v3.0.3` from `v3.0.3-run-history-producer-integration` at head `632c2316594a7ad6c6a750ce45a2143c824f20b0`. Branch-push Python CI, Code Quality and H0 checks passed; PR-event checks were queued at handoff. PR #78 is unmerged and awaits owner review. No Library upload was attempted.


## 37. V3 producer binding runtime integration test — 27 December 2026

The V3 producer binding branch now tests the complete five-ledger inventory through a scheduler backend's `initialize(run_context)` provider boundary and a real `SchedulerRuntime` run advancement. All five producers append to the same logical run history. Final code/test commit `c30e61fb92d1f413f8902aeee5a1d838ff41938b` passed Python CI run `52077464582` (1,117 tests, compilation, 100.00% line/branch coverage) and Python Code Quality run `52077464598` (Ruff lint and formatting). H0 runs `52077310320` and `52077305458` passed on adjacent documentation commits.

The contract and runtime integration test are implemented, but no canonical full V3 model provider currently exists to adopt the contract, and continuity through actual scheduler switching plus portable checkpoint/restore remains unproven. These are still open integration requirements. No PR is opened until the full scoped change is review-ready. No Library upload was attempted.


## 38. PR #78 review handoff — 27 December 2026

PR #78, “Define V3 model-history producer binding contract”, is open against `v3.0.3` from `v3.0.3-run-history-producer-integration`. PR head at opening: `632c2316594a7ad6c6a750ce45a2143c824f20b0`. URL: https://github.com/andy-sizer/social_dynamics_simulation/pull/78.

Branch-push checks passed: Python CI `52077464582` (1,117 tests, compilation, 100.00% line and branch coverage); Python Code Quality `52077464598`; H0 `52077685183` and `52077689866`. PR-event Python CI, Code Quality and H0 checks were queued at the time of handoff. The PR is unmerged and requires owner review.

The PR establishes the provider-facing five-ledger binding contract and a runtime initialization/advancement test. Canonical full-model provider wiring and all-five continuity across actual scheduler switching and portable checkpoint/restore remain open. No Library upload was attempted.


## 39. Owner acceptance and V3 scheduler-provider binding — 27 December 2026

The owner accepted the V3 model-history producer binding contract. This is contract acceptance, not approval to merge PR #78.

The model-specific registry integration is implemented in `build_v3_model_scheduler_registry()`. It requires `V3ModelProviderState`, binds the complete five-ledger bundle to the current run recorder before invoking the selected scheduler provider, and exposes the contained application-state payload to that provider. The same initialization path is used by all five scheduler adapters. Tests exercise each adapter, verify the provider receives the application state, verify all five ledgers bind to the same recorder, and verify all five producer streams appear in one run history.

The generic `build_v3_scheduler_registry()` remains unchanged for generic/non-V3 use. This change does not add scientific model parameters or mechanisms and does not alter scheduler compatibility/defaults.

Switch continuity and portable checkpoint/restore for the complete V3 producer bundle remain outstanding. A canonical scientific V3 model provider is not yet present. Latest code commit: `daa3bb4232cc27868e45b641c62f468e1c961254`. Final-head Python Code Quality, Python CI, Collective Action H0 and Engine-Hybrid prototype CI were pending/in progress when this entry was prepared; only completed results will be recorded as passed. PR #78 remains open and unmerged.


## 40. V3 automatic provider-binding CI results — 27 December 2026

Code commit `daa3bb4232cc27868e45b641c62f468e1c961254` passed Python CI `52079041328`: 1,126 tests, source/test compilation, 100.00% line coverage and 100.00% branch coverage. Python Code Quality `52079041368`, Engine-Hybrid prototype CI `52079041376`, and Collective Action H0 `52079041315` passed.

The latest DOC-007 commit `e81342e16b8ea1ece0df3398df3aa3a9cbeb295f` passed H0 `52079117393`. PR-event Code Quality `52079121991`, Engine-Hybrid `52079121984`, and H0 `52079121987` passed on the PR head. PR-event Python CI `52079122013` remained in progress at the time of this update.

PR #78 remains open and unmerged. The owner accepted the provider-binding contract. Actual scheduler-switch continuity and portable checkpoint/restore for the full producer bundle remain open, as does adoption by a canonical scientific V3 model provider.


## 41. Remaining V3 producer-state integration requirements — 27 December 2026

A source-tree audit at PR #78 head `d988a3470a8cba93a37a3cbdfe56d1f07f8104a1` confirmed that the repository has no canonical V3 scientific model/provider. `v3_config.py` deliberately rejects non-empty scientific parameter sets, and `social_dynamics.py` is the V2.0.4 model. The five evidence ledgers and model-specific scheduler binding wrapper do not define the scientific model.

The remaining work is explicitly separated:
- portable, versioned, data-only export/import codec for the complete state of all five producer ledgers and application model state — **OPEN**;
- end-to-end all-five producer continuity across an actual supported scheduler switch — **OPEN**;
- end-to-end all-five producer and application-state continuity through portable checkpoint/restore and continued execution — **OPEN**;
- canonical scientific V3 model/provider assembly — **BLOCKED** until an approved scientific V3 specification defines the model state, mechanisms and parameters. Do not substitute the V2.0.4 model or invent these semantics.

PR #78 remains open, unmerged and mergeable. Latest PR-head checks on `d988a3470a8cba93a37a3cbdfe56d1f07f8104a1` all passed: Python CI `52079276838`, Python Code Quality `52079276822`, Engine-Hybrid prototype CI `52079276806`, and Collective Action H0 `52079276827`. These checks validate the existing binding increment only; they do not verify the four open requirements. No scheduler support matrix/default/ranking changed. Library copies have not been modified.


## 42. V3 producer codec and continuity verification — 27 December 2026

PR #78 head `c32539656434007c76cb8708a45c6fa1d4bd8dd2` now includes a versioned data-only codec for application state and all five V3 producer ledgers, end-to-end runtime continuity tests across both supported fixed-step/Mesa switch directions, and end-to-end checkpoint/restore continuation with the same run identity, RNG continuation and append-only history.

Verification on that head:
- Python CI `52091948960`: 1,133 passed, compilation passed, configured line/branch coverage 100.00%.
- Python Code Quality `52091948944`: passed.
- V3 Python Prototype `52091954852`, Registry Event Adapter `52091954802`, Engine-Level Hybrid `52091954834`, Collective Action H0 `52091954866`, and RNG Descriptive Benchmark `52091954833`: all passed.

The remaining canonical scientific V3 provider assembly is **BLOCKED** pending an approved scientific V3 model specification. The current V3 config has no scientific parameter catalogue; V2.0.4 remains frozen and is not to be reused as V3. PR #78 remains open and unmerged. No scheduler compatibility/default/ranking change. The six previously supported directed scheduler profiles remain unchanged.


## 43. PR #78 merge and producer integration closure — 27 December 2026

PR #78, “Integrate V3 model-history producers with scheduler providers”, was merged by the repository owner into `v3.0.3` at 2026-12-27T10:23:31Z. Merge commit: `a97f36efd2f3eae97409b5bbea3195c26bd787d5`. The merge parents are `212b8ef93d9de98a317b2f9b3bf51ac186a4eae6` (base) and `1520e817cc3142acdc429b5f3739269c0ed0162c` (PR head). The development branch `v3.0.3-run-history-producer-integration` was deleted; a GitHub branch lookup returned 404. The integration branch `v3.0.3` points to the merge commit.

The merged scope closes the engineering items recorded in section 42: the versioned data-only codec for application state and all five producer ledgers; all-five producer continuity across the two currently supported fixed-step/Mesa directions; and all-five producer continuity through checkpoint/restore with the same logical run ID, history prefix and RNG continuation. These are infrastructure/provider integration proofs, not a completed scientific V3 model.

Post-merge CI on the merge commit: Python Code Quality run `52094414251`, V3 Python Prototype CI `52094414258`, V3 Registry Event Adapter CI `52094414279`, V3 Engine-Level Hybrid Prototype CI `52094414276`, and V3 Collective Action H0 CI `52094414290` completed successfully. Python CI run `52094414319` passed: 1,133 tests passed in 49.16s; source/test compilation passed; configured line and branch coverage were both 100%.

The canonical scientific V3 model/provider remains **BLOCKED** pending an approved scientific specification defining authoritative model state, transition mechanisms and scientific parameter catalogue. Do not infer model semantics from the evidence ledgers or reuse frozen V2.0.4. No scheduler compatibility status, default, or ranking changes. PR #78 is merged; no open review action remains for that PR.


## 44. V3.0.3 engineering closure and V3.0.4 start — 27 December 2026

The V3.0.3 engineering exercise is treated as complete at integration commit `a97f36efd2f3eae97409b5bbea3195c26bd787d5`. Documentation closure PR #79, “Close V3.0.3 engineering baseline and record PR #78 integration”, was opened against `v3.0.3`: https://github.com/andy-sizer/social_dynamics_simulation/pull/79. It records the engineering closure and verified PR #78 merge/CI. PR #79 remains open and must not be merged without owner approval.

A separate branch `v3.0.4` was created from `v3.0.3` at exactly `a97f36efd2f3eae97409b5bbea3195c26bd787d5`. It is the clean starting point for the scientific phase; no scientific model code or assumptions have yet been added. V3.0.4 work begins with a decision-ready scientific specification, followed by implementation only after owner approval. V2.0.4 remains frozen and excluded as a source of invented V3 semantics.


## 45. Geography and environment design and compatibility records — 28 December 2026

The geography/environment design package has been migrated from the project Library into `docs/geography/`. These documents are controlled design and evidence records; their individual approval boundaries remain in force.

| Document ID | GitHub location | Controlled status |
|---|---|---|
| V3-GEO-ARCH-001 | [Geography and environment architecture](../geography/V3_GEOGRAPHY_ENVIRONMENT_ARCHITECTURE_DESIGN_001.md) | Proposed hybrid architecture; user-endorsed direction, not frozen |
| V3-GEO-SCHEMA-001 | [Canonical world schema and Stage A design](../geography/V3_GEOGRAPHY_CANONICAL_WORLD_SCHEMA_AND_STAGE_A_DESIGN_001.md) | Proposed schema/vertical slice; not implementation authorisation |
| V3-GEO-TECH-001 | [Python technology evaluation](../geography/V3_GEOGRAPHY_PYTHON_TECHNOLOGY_EVALUATION_001.md) | Candidate stack only; no permanent dependency pins approved |
| V3-GEO-REPO-001 | [Repository compatibility review](../geography/V3_GEO_REPOSITORY_COMPATIBILITY_REVIEW_001.md) | Read-only repository inspection record |
| V3-GEO-COMPAT-001 | [Compatibility spike report](../geography/V3_GEOGRAPHY_COMPATIBILITY_SPIKE_REPORT_001.md) | Linux/Python 3.13 compatibility evidence |
| V3-GEO-COMPAT-RESULTS-001 | [Compatibility results addendum](../geography/V3_GEOGRAPHY_COMPATIBILITY_SPIKE_RESULTS_ADDENDUM_001.md) | Final CI evidence for the scoped compatibility spike |

### Verified engineering status

- PR #82 (geospatial compatibility spike) merged into `v3.0.4` on 28 December 2026 at merge commit `26e13e4e4c84597868b8083703b8efaed10d454c`.
- The final spike head passed Python CI and Python Code Quality; 1,138 tests passed, with 100% line and branch coverage for the repository's configured coverage target. This evidence is limited to the tested Ubuntu 26.04 / CPython 3.13.18 environment and the operations in the spike.
- PR #85 corrected the Pyogrio runtime-reporting workflow and merged into PR #84's branch. PR #84 then merged into `v3.0.4` at `6f693131227b2d0c2cb89226942e48590c88338e`.
- The geospatial binary licence audit remains **NOT CLEARED** pending manual review of the complete transitive/native inventory, licence texts, GDAL details, approved GEOS/libgfortran exceptions and unresolved GPL-family or proprietary components.
- Candidate package versions remain compatibility-spike observations, not approved production pins. The compatibility result does not establish Windows, macOS, other Linux or Android support.

### Design and implementation boundary

The endorsed direction is a hybrid spatial representation combining raster surfaces, vector features, explicit networks/connectivity and independently positioned agents. The scenario editor is intended to support both procedural world generation and imported geographical data, with both routes producing the same canonical world representation. Geography and time-varying environmental state remain distinct. The environmental foundation must accommodate infrequent consequential hazards, including floods, typhoons/tropical cyclones, tsunamis and volcanic eruptions.

These are design directions, not a frozen technical specification or implemented scientific mechanisms. Stage A implementation, exact CRS/serialization choices, permanent dependency pins and platform support require separate decisions. Hazard occurrence must not be treated as an automatic social-collapse or inequality mechanism. Preserve LOC-01 and the distinct Individual, Household and Camp location identities.

V1 and V2 remain unchanged.


## 46. Migrated research and verification records — 28 December 2026

The following additional Library materials have been placed in GitHub with their original status qualifications preserved.

| Record | GitHub location | Status / interpretation |
|---|---|---|
| Group model design proposal, 21 Dec 2026 | [Research direction](../research-direction/GROUP_MODEL_DESIGN_PROPOSAL_2026-12-21.md) | Proposed conceptual architecture; not an approved implementation specification |
| Primate comparative sociality addendum, 21 Dec 2026 | [Research direction](../research-direction/PRIMATE_COMPARATIVE_SOCIALITY_ADDENDUM_2026-12-21.md) | Comparative research context; not a model mechanism |
| Group identity, transitions, intergroup cultural transmission, kinship/intergenerational transmission, and social-group discussion summary | [Research discussion records](../research-direction/discussions/README.md) | Historical conceptual discussion records; no group ontology, causal mechanism or implementation approved by these notes |
| Scheduler benchmark results interpretation, 25 Dec 2026 | [Scheduler interpretation](../architecture/SDS_SCHEDULER_RESULTS_INTERPRETATION_2026-12-25.md) | Dated interpretation of workload-specific benchmark evidence; no scheduler winner selected |
| Scheduler stress-test final implementation status, 25 Dec 2026 | [Stress-test status](../architecture/SDS_STRESS_TEST_IMPLEMENTATION_STATUS_2026-12-25_UPDATE_02.md) | Final dated verification snapshot with measurement and scope qualifications |
| Phase 1 synthetic affiliation counterexamples, 21 Dec 2026 | [Counterexample verification snapshot](../testing/V3_PHASE_1_SYNTHETIC_COUNTEREXAMPLES_FINAL_2026-12-21.md) | Historical software-verification evidence; not empirical validation or approval of endogenous group mechanisms |

The group discussion records are explicitly non-normative. The scheduler reports characterise workload-specific engineering measurements and do not select a winning scheduler or change the requirement to support alternative execution strategies. The Phase 1 report's old PR/branch state is historical; current source, tests and scientific boundaries are controlled by the current GitHub repository.

## 16.20 Geography/environment implementation and early UI — 28 December 2026

This section records engineering progress on the active geography/environment-first scenario branch. It does not add a new scientific mechanism, approve a production scheduler pairing, or authorise a merge.

### GitHub implementation and review status

- Repository: `andy-sizer/social_dynamics_simulation`.
- PR #94: https://github.com/andy-sizer/social_dynamics_simulation/pull/94
- Branch: `v3-geography-environment-first-scenario`.
- Current PR head: `a132d351a98725174b4334a63c83cbb5670ccca6`.
- Validated code head: `dbe3faba9c7ff6f6599e2ecb8c5a7927fe9495d4`; the two commits after this code head changed documentation only.
- State: open, draft, unmerged. No merge is authorised by this status record.

### Implemented engineering increments

- Dependency-free canonical regular-grid world, metric cell geometry, elevation raster, no-data handling and stable river/lake feature IDs.
- Environmental rasters for temperature, soil moisture and surface water, with cell-local rainfall, infiltration, runoff and explicit water-balance diagnostics.
- Deterministic moving storm forcing, portable storm lifecycle events through the existing MASON event adapter, and a recurring environmental process through the existing fixed-step adapter with checkpoint export/restore.
- Versioned immutable UI observation snapshots, selected-cell inspection and a self-contained HTML terrain/layer explorer. The explorer is read-only and does not implement a second simulation engine.
- Initial standalone D8 surface-runoff routing with distance-adjusted steepest-lower-neighbour selection, explicit cell-area conversion, accumulated volumes, interior sink retention, optional terminal boundary outlets, no-data barriers and water-volume accounting.

The D8 routing function has not yet been coupled to the recurring environmental process or UI snapshot. It is an experimental single-flow approximation, not calibrated hydrology. Depression filling/breaching, channel routing, river stage, flood extent and erosion remain unimplemented.

### Verification

- Python CI run `52302959277`: passed **1,191 tests** in 44.17 seconds; Python source and tests compiled successfully.
- Python Code Quality run `52302959204`: passed Ruff lint and formatting.
- The repository CI's 100.00% line/branch coverage report applies to its configured existing coverage targets. It is not a dedicated coverage claim for the new V3 geography, routing or UI modules.

### Scientific, scheduler and scope boundaries

- The directed production scheduler pair `mason_event -> fixed_step` remains `NOT_ASSESSED`. The storm event path and recurring fixed-step process are separately exercised; no continuous cross-scheduler transfer is claimed. No compatibility matrix entry or scheduler default was changed.
- Settlements, individuals, households, social exposure, movement/accessibility and social consequences remain deferred until a substantially broader terrain and environmental-event/process library has been implemented and exercised.
- The GIS binary/licensing audit remains deferred until the end of V3 and does not block substantive model development.
- V1 and V2 remain unchanged.

### Next implementation sequence

1. Integrate the standalone routing mechanism into the recurring environmental process with checkpoint/state and mass-balance tests.
2. Add river response and then flood evolution as separately testable mechanisms.
3. Broaden terrain and environmental events/processes, keeping the early UI in parallel and exposing only authoritative runtime observations and commands.
4. Produce scheduler-transfer evidence through the runtime-owned compatibility path; do not promote production compatibility without evidence and a separate decision.
5. Consider settlements/social exposure only after the environmental scope has become substantially broader.

### Change history

| Version | Date | Change |
|---|---|---|
| 0.74 | 28 Dec 2026 | Records PR #94 geography/environment, selected-cell UI, static explorer, standalone D8 runoff routing, exact CI evidence and retained scientific/scheduler boundaries. PR remains open, draft and unmerged. |

## 16.21 Optional runoff-routing integration — 28 December 2026

The standalone D8 routing mechanism is now available as an explicit opt-in within the recurring environmental process. This is an engineering increment, not a scientific validation or production hydrology approval.

- `EnvironmentalProcessConfig.route_runoff` defaults to `False`; routing is only activated by explicit scenario configuration.
- `boundary_cells_are_outlets` also defaults to `False`; boundary export is an explicit domain-boundary policy.
- When enabled, the process routes the current step's runoff using the world's elevation and cell-size metadata, then adds sink-retained water to its process-owned surface-water state.
- The updated surface-water raster is included in checkpoint continuation state. The last routing diagnostic is ephemeral and is cleared on restore.
- Routing-enabled process construction checks that environmental state preserves elevation no-data cells.
- Tests cover route-enabled processing, sink retention, boundary outlet handling, checkpoint round-trip and configuration validation.

Verification on code head `e481fe57751d2df449b60432e7b35a21e9e57ecd`:
- Python CI run `52304176055`: 1,194 tests passed in 30.69 seconds; compilation passed.
- Python Code Quality run `52304176060`: Ruff lint and formatting passed.
- The 100% line/branch coverage summary applies only to the repository's configured existing coverage targets, not dedicated coverage of the new V3 modules.

PR #94 remains open, draft and unmerged. The current PR head after this document-only update is `4a55ea1859fa3c572a3ea4113b3064e1fe83fbe4`; this commit changes the implementation plan only, with no source/test changes after the validated code head. The routing mechanism remains an experimental single-flow approximation. It is not calibrated hydrology and is not yet connected to river stage, flood extent or a separate UI routing observation. The directed production scheduler pair `mason_event -> fixed_step` remains `NOT_ASSESSED`; no scheduler compatibility status/default was changed. Settlements/social exposure remain deferred; the GIS binary/licensing audit remains deferred until the end of V3.

### Change history

| Version | Date | Change |
|---|---|---|
| 0.75 | 28 Dec 2026 | Records optional D8 routing integration in the recurring environmental process and successful 1,194-test CI / Ruff evidence. PR #94 remains draft and unmerged. |



## 16.22 PR #94 merge and runtime observation-history integration — 28 December 2026

### PR #94 closure

PR #94, `feat: begin first integrated geography-environment scenario`, was merged by the project owner on 28 December 2026.

- Merge commit: `e3ba260b0d11eb484ebdf1343c38bb97a4ddb20f`.
- The four workflows associated with the merge commit passed: Python CI, Python Code Quality, V3 Python Prototype CI and V3 Collective Action H0 CI.
- The merged branch may now be deleted; its code and history are preserved by the merge commit and closed PR.
- The production scheduler pair `mason_event -> fixed_step` remains `NOT_ASSESSED`. No compatibility matrix entry/default was changed.
- Settlements and social exposure remain deferred pending a substantially broader terrain/environment/event/process foundation. The GIS binary/licensing audit remains deferred until the end of V3.

### PR #95 runtime observation-history integration

A new development branch, `v3-runtime-observation-history-integration`, was created from `main`. Draft PR #95 is open and unmerged:

- PR: https://github.com/andy-sizer/social_dynamics_simulation/pull/95
- Current branch head after this register update: `64246b621d63ef857b857d69cd56c51b7efef7fe` (documentation-only commit after the code head below).
- Status: open, draft, unmerged. No merge is authorised.

Implemented in this increment:

- Runtime facade composes the existing `SchedulerRuntime`, fixed-step adapter and deterministic valley/storm environmental process.
- A thin process decorator delegates all model equations to `EnvironmentalStepProcess` and appends typed `ProcessObservation` records at interval-start ticks.
- A completed advance returns the runtime snapshot, an immutable environment snapshot at the resulting exclusive boundary tick, and a stable page of run-scoped event/process history.
- Event observations may be recorded at a completed safe point only when run ID and tick exactly match the runtime snapshot.
- Histories are isolated per run and have canonical JSON serialization/validated restoration.
- The process wrapper's continuation payload contains both delegated environmental state and observation history.
- Integration tests cover shared run/tick identity, interval-start process records, safe-point event validation, pause/resume, independent runs and typed history round-trip.

Time semantics are explicit: a process activation at tick `t` represents `[t,t+1)`; advancing to exclusive boundary `T` yields a current-state snapshot at `T`. The process observation history therefore contains activation ticks below the boundary, not a fabricated process activation at the boundary.

Known limits retained:

- Discrete storm lifecycle events are not yet automatically wired into this fixed-step run; safe-point event recording is currently an explicit integration seam.
- End-to-end `SchedulerRuntime` checkpoint/restore still needs a scenario-specific model-state codec/factory and is not claimed by this increment.
- The UI remains a read-only client; no HTTP transport, browser command channel or independent simulation clock is added.
- No scheduler-transfer compatibility claim is made; production compatibility remains unchanged.
- Settlements/social exposure remain deferred; the GIS audit remains deferred until the end of V3.

### Verification status

- Python Code Quality run `52335278928` on code head `b974203c4ff400571c1e390d4c351c1ba1b29645` passed Ruff lint and formatting.
- Python CI run `52335279150` on the same code head passed **1,225 tests** in 41.35 seconds; compilation passed; configured repository coverage reported 100.00% line and branch coverage.
- The 100% coverage summary is for the repository's configured existing coverage targets; it is not a dedicated coverage claim for the new terrain/environment observation module.
- The current PR head `b02f72deaf1e5792b4e85013da083b0e7d1f3efb` contains documentation-only register updates after the validated code head `b974203c4ff400571c1e390d4c351c1ba1b29645`.
- No V3 Python Prototype or Collective Action H0 run has been observed for PR #95. The focused Python CI and Code Quality checks are successful; no broader workflow success is implied.

### Change history

| Version | Date | Change |
|---|---|---|
| 0.76 | 28 Dec 2026 | Records owner merge of PR #94, four successful merge-commit workflows, and PR #95 runtime observation-history integration with exact branch/head/CI qualifications. |


## 16.23 Terrain/environment checkpoint and recovery integration — 28 December 2026

PR #95 adds scenario-specific checkpoint capture and restore using the existing runtime-owned checkpoint foundation. This extends runtime observation-history integration; it does not introduce a second checkpoint mechanism.

- The facade exposes `checkpoint_run(run_id)` and `restore_checkpoint(checkpoint)`.
- A versioned model-state codec records the deterministic demo scenario identity and its explicit runoff-routing/boundary-outlet options.
- The fixed-step scheduler export/import carries recurring-process continuation state, including storm state, soil/surface-water rasters, cumulative diagnostics and typed observation history.
- The runtime envelope carries scheduler state, RNG snapshot, run manifest/config fingerprint and run-level history.
- Restore rebuilds a fresh deterministic demo world, imports scheduler/process state, preserves the logical run ID, and returns the run paused. Explicit resume is required.
- Tests compare uninterrupted and split-run outcomes with runoff routing enabled, exercise portable checkpoint JSON round-trip, preserve routing options, and reject unsupported scenario identifiers.

The codec is specific to the versioned deterministic demo scenario; it is not a general arbitrary-world serialization format. Automatic storm lifecycle event production, UI checkpoint controls and scheduler-transfer compatibility are not included.

Implementation note: [V3 Terrain/Environment Checkpoint and Recovery Equivalence](../ui/V3_TERRAIN_ENVIRONMENT_CHECKPOINT_RECOVERY_EQUIVALENCE_001.md).

Verification completed on code head `00f8d0d3376c724341aba53a8be2cc3f9f1de41b`: Python CI run `52341046489` passed **1,228 tests** in 38.25 seconds and source/test compilation; Python Code Quality run `52341046713` passed Ruff lint and formatting; V3 Collective Action H0 CI run `52341046632` passed its focused tests, non-gating scale benchmark and compilation. The H0 workflow is adjacent verification only, not terrain/environment validation. No merge is authorised. The production scheduler pair `mason_event -> fixed_step` remains `NOT_ASSESSED`; no compatibility matrix entry/default has changed. Settlements/social exposure remain deferred. The GIS binary/licensing audit remains deferred until the end of V3.

### Change history

| Version | Date | Change |
|---|---|---|
| 0.77 | 28 Dec 2026 | Records runtime observation-history integration and scenario-specific checkpoint/recovery implementation submitted in PR #95; verification pending. |


### Verification update — 28 December 2026

The scenario checkpoint/recovery implementation and its expanded event-history equivalence test are verified on code head `00f8d0d3376c724341aba53a8be2cc3f9f1de41b`.

- Python CI `52341046489`: **1,228 tests passed** in 38.25 seconds; Python source and test compilation passed.
- Python Code Quality `52341046713`: Ruff lint and formatting passed.
- V3 Collective Action H0 CI `52341046632`: passed its focused tests, non-gating scale benchmark and compilation. This is not a terrain/environment validation result.
- The repository's configured coverage targets are not a dedicated coverage claim for the new V3 terrain/environment modules.

The checkpoint test compares an uninterrupted eight-step run with a run checkpointed at boundary 3, restored into a fresh facade, resumed and advanced to boundary 8. It includes runoff routing and a discrete event appended at the checkpoint boundary. Environment/raster values and typed event/process history match after normalising the distinct reference run IDs. Restore returns paused and explicit resume is required.

The production scheduler pair `mason_event -> fixed_step` remains `NOT_ASSESSED`; no compatibility matrix entry/default changed. Settlements/social exposure remain deferred. The GIS binary/licensing audit remains deferred until the end of V3. PR #95 remains open, draft and unmerged; no merge is authorised.

| Version | Date | Change |
|---|---|---|
| 0.78 | 28 Dec 2026 | Records CI-verified terrain checkpoint and recovery equivalence, exact test count and workflow IDs. |


## 16.24 Fixed-step storm lifecycle observation integration — 28 December 2026

PR #95 now automatically emits discrete storm lifecycle events into the same runtime-owned observation history as the recurring environmental water process.

The deterministic demo plan is versioned and currently contains:
- Tick 0: storm start, active before rainfall for interval `[0,1)`.
- Tick 3: intensity multiplier changes to 1.5 before interval `[3,4)`.
- Tick 7: storm end; rainfall forcing is zero during interval `[7,8)`.

The fixed-step scheduler remains the sole clock owner. The scenario wrapper dispatches due lifecycle transitions at the start of the corresponding fixed-step activation, records an `EventObservation`, updates effective storm forcing, delegates water/rainfall equations to the existing `EnvironmentalStepProcess`, then records a `ProcessObservation`. Inactive storm periods use an effective rainfall multiplier of zero while preserving configured lifecycle intensity for later transitions and diagnostics.

Checkpoint continuation schema is `terrain-observation-wrapper-v2`. It preserves delegated process state, observation history, lifecycle active state, next event index, configured intensity and event trace. Restore validates lifecycle continuation against the versioned scenario plan and verifies consistency with delegated storm process state. The model codec uses scenario identifier `deterministic-valley-storm-lifecycle-v1`.

Implementation note: [V3 Storm Lifecycle Runtime Observation Integration](../ui/V3_STORM_LIFECYCLE_RUNTIME_OBSERVATION_INTEGRATION_001.md). Checkpoint detail: [V3 Terrain/Environment Checkpoint and Recovery Equivalence](../ui/V3_TERRAIN_ENVIRONMENT_CHECKPOINT_RECOVERY_EQUIVALENCE_001.md).

### CI verification

Verified on code head `1caa44c5eb290509544070a01f7b36bf9343b3cf`:
- Python CI run `52342175032`: **1,229 tests passed** in 42.83 seconds; source/test compilation passed.
- Python Code Quality run `52342175030`: Ruff lint and formatting passed.
- V3 Collective Action H0 CI run `52342175040`: passed focused tests, non-gating scale benchmark and compilation. This is adjacent workflow evidence, not terrain/environment scientific validation.

### Limits and governance

The lifecycle plan is a deterministic demo fixture, not yet a general user-configurable event-plan API. Lifecycle dispatch is implemented within the existing fixed-step activation path. The separate portable MASON event queue/callback adapter is not integrated into this run; no cross-scheduler transfer or compatibility claim is made. The production scheduler pair `mason_event -> fixed_step` remains `NOT_ASSESSED`; no compatibility matrix entry/default has changed.

Settlements and social exposure remain deferred until a broader terrain/environment event range has been implemented and exercised. The GIS binary/licensing audit remains deferred until the end of V3. PR #95 remains open, draft and unmerged; no merge is authorised.

| Version | Date | Change |
|---|---|---|
| 0.79 | 28 Dec 2026 | Records fixed-step storm lifecycle event production, typed history integration, lifecycle checkpoint continuation and CI evidence. |


## 16.25 Latest PR #95 head verification — 29 December 2026

A fresh pull-request workflow set completed successfully against the current PR head `767b12ca18cb39f3669dce3274abc9baa4664212`. This head contains the already-verified implementation plus subsequent documentation updates.

- Python CI run `52342561783`: **1,229 tests passed** in 37.62 seconds.
- Python Code Quality run `52342561992`: Ruff lint and changed-file formatting passed.
- V3 Collective Action H0 CI run `52342561822`: H0 API/property tests, non-gating scale benchmark, formatting/lint and compilation passed. This is adjacent workflow evidence, not terrain/environment scientific validation.

PR #95 remains open, draft, mergeable and unmerged. No merge is authorised. The production scheduler pair `mason_event -> fixed_step` remains `NOT_ASSESSED`. Settlements/social exposure remain deferred; the GIS binary/licensing audit remains deferred until the end of V3.

| Version | Date | Change |
|---|---|---|
| 0.80 | 29 Dec 2026 | Records fresh successful workflow results on current PR #95 head. |


## 16.26 PR #95 merge and deterministic multi-step scenario runner — 29 December 2026

### PR #95 closure and reconciliation

PR #95, `feat: integrate terrain scenario with runtime observation history`, is **closed and merged**, not merely closed.

- Merge commit: `ca41e067fc2179793f27b97ece6a283e12c9de15`.
- The repository `main` branch is identical to that merge commit at the time of this update.
- The merged implementation includes automatic fixed-step storm lifecycle event observations, scenario-specific checkpoint/recovery continuation and run-scoped typed observation history.
- The prior `V3_RUNTIME_OBSERVATION_HISTORY_INTEGRATION_001.md` note was stale: it described storm lifecycle dispatch and end-to-end scenario checkpoint/recovery as future work. It has been corrected to version 0.2 and now reflects the merged implementation and its actual limits.

### Deterministic scenario runner — PR #96

A new branch `v3-deterministic-scenario-runner` was created from the PR #95 merge commit. Draft PR #96 is open and unmerged:

- PR: https://github.com/andy-sizer/social_dynamics_simulation/pull/96
- Head at publication: `973f301c358b0c308607c1ffa7fcb002708ba49f`.
- Status: open, draft, mergeable; CI results not yet returned by the GitHub workflow-run lookup. No merge is authorised.

Implemented on the branch:

- `DeterministicScenarioPlan` validates ordered exclusive tick boundaries, unsigned 128-bit RNG seed, runoff-routing options and bounded history limit.
- `run_deterministic_demo_scenario` orchestrates the existing `TerrainEnvironmentSimulation` facade, advances the runtime sequentially to each requested boundary and captures an immutable observation frame at each boundary.
- `ScenarioFrame` and `ScenarioResult` validate boundary/run identity and preserve ordered frames plus final typed history.
- The runner does not implement a second scheduler, clock, environmental process or model equation.
- Tests cover invalid plans, boundary sequencing, lifecycle event-before-process ordering, repeated-run observation equivalence after run-ID normalisation, supplied-runtime use, frame consistency and explicit history-truncation rejection.
- Python Code Quality's explicit V3 allow-list includes the new source and test modules.
- New design note: `docs/ui/V3_DETERMINISTIC_MULTI_STEP_SCENARIO_RUNNER_001.md`.

### Current validation and limits

- The runner implementation and tests are committed to the PR branch, but **CI is pending/unverified** in this register issue. Do not claim tests passed until workflow evidence is available.
- The scenario runner currently supports the deterministic valley/storm demo fixture only; it is not a general scenario DSL or arbitrary-world loader.
- The storm event plan remains a fixed demo fixture.
- Production scheduler compatibility `mason_event -> fixed_step` remains `NOT_ASSESSED`; no compatibility promotion or default change is made.
- Settlements/social exposure remain deferred until a substantially broader range of terrain and environmental events/processes has been implemented and exercised.
- GIS binary/licensing audit remains deferred until the end of V3.
- V1 and V2 remain unchanged.

### Source-of-truth and publication control

GitHub is the sole authoritative source for project code, status, decision registers, document registers, PR records and persistent project documentation. The ChatGPT Project Library is not updated as part of ongoing project maintenance.

### Change history

| Version | Date | Change |
|---|---|---|
| 0.81 | 29 Dec 2026 | Confirms PR #95 merge, corrects stale runtime integration note, records deterministic scenario runner PR #96 and its pending validation status, and aligns document-control workflow with GitHub-only source of truth. |


### Verification update — PR #96, 29 December 2026

The initial PR #96 workflow checks were retrieved:

- Python Code Quality run `52355901035`: **passed**. Ruff lint and changed-file formatting both completed successfully on the PR worktree containing the scenario runner source, tests and allow-list update.
- Python CI run `52355900996`: still **in progress** at the latest check; dependency installation completed and the full Python test step was running. Compilation and final test result were not yet available.
- The tested code tree includes the new runner and tests. Subsequent branch-head update `e77b41c87f4c7c2115cd1a7a3266c35ca169da13` changes documentation only; no scenario-runner source or test changes followed the tested tree.

PR #96 remains open, draft, mergeable and unmerged. Do not mark the runner validated until Python CI completes successfully.

| Version | Date | Change |
|---|---|---|
| 0.82 | 29 Dec 2026 | Records successful Ruff/formatting validation for PR #96 and the still-running Python CI test job. |


### PR #96 test correction and rerun — 29 December 2026

The first full Python CI run `52355900996` completed with **1,242 passed and 5 failed**. All five failures had the same cause: the runner requested a history page size of 10,000, while the existing `ObservationHistory.page` API enforces a maximum of 500. No unrelated test failure was reported in that run.

Correction committed to the PR branch:

- Runner plan validation now limits `history_limit` to 1–500, matching the runtime API.
- Invalid-input test now checks rejection above the supported maximum (501).
- Corrected PR head: `d394790f0b7639a8f66832642d37ac2160a1d6bc`.

Fresh workflows on the corrected head were observed as queued/in progress:

- Python CI: `52356191487`.
- Python Code Quality: `52356191492`.
- V3 Collective Action H0 CI: `52356191520` (adjacent H0 validation only, not terrain/environment validation).

The earlier Code Quality run `52355901035` passed. The corrected-head workflows must complete before the runner can be described as validated. PR #96 remains open, draft and unmerged.

| Version | Date | Change |
|---|---|---|
| 0.83 | 29 Dec 2026 | Records the first-run page-size integration failure, corrective change and fresh workflow IDs on the corrected PR #96 head. |


### PR #96 history-limit default correction — 29 December 2026

The first page-size correction lowered the validation maximum but left the dataclass default at 10,000. A subsequent GitHub read-back caught this inconsistency before merge. The default is now explicitly 500, and a regression test asserts that default.

- Corrected source commit: `3f92c6bcd4119ed41ced15e0604b471f13f84882`.
- Added default-value test commit: `0a91dba93182cd8f801ff0984bbad888b9996536`.
- Current corrected code/test head: `0a91dba93182cd8f801ff0984bbad888b9996536`.
- Fresh workflows: Python CI `52356352206` queued; Python Code Quality `52356352175` in progress; V3 Collective Action H0 CI `52356352465` in progress.
- Earlier code revision CI remains failed because the default was still too high. Do not use those failed runs as validation of the corrected head.

PR #96 remains open, draft, mergeable and unmerged. The runner is not yet validated; wait for the exact corrected-head Python CI and Code Quality results.

| Version | Date | Change |
|---|---|---|
| 0.84 | 29 Dec 2026 | Records the default-value inconsistency found on read-back, its correction and the fresh exact-head CI workflow IDs. |


### Corrected-head workflow update — PR #96, 29 December 2026

On corrected source/test head `0a91dba93182cd8f801ff0984bbad888b9996536`:

- Python Code Quality `52356352175`: **passed** Ruff lint and changed-file formatting.
- V3 Collective Action H0 CI `52356352465`: **passed** H0 API/property tests, non-gating scale benchmark, formatting/lint and compilation. This is adjacent verification only, not terrain/environment scientific validation.
- Python CI `52356352206`: **in progress** at the latest check; dependency installation was running and the full Python test step had not yet started.

The corrected runner default and maximum history page size are both 500, matching `ObservationHistory.page`; a regression test asserts the default. The source/test changes are committed; later changes to PR description and governance documentation do not alter those source/test files.

PR #96 remains open, draft, mergeable and unmerged. Full Python CI remains the outstanding validation gate. No merge is authorised.

| Version | Date | Change |
|---|---|---|
| 0.85 | 29 Dec 2026 | Records successful corrected-head Code Quality and adjacent H0 checks; full Python CI remains in progress. |


## 16.27 MASON event scheduler ↔ fixed-step assessment — next PR scheduled, 29 December 2026

### Clarification of the outstanding status

The outstanding item is not whether the standalone MASON-style event scheduler exists or whether its adapter has basic contract tests. Those are implemented and tested. The unresolved directed scheduler-switch compatibility is the SW-D15 event-only topology:

- `mason_event -> fixed_step`
- `fixed_step -> mason_event`

The MASON event scheduler's native exclusive-horizon operation and runtime adapter are already implemented. The V3 common runtime uses integer ticks and exclusive advancement; the legacy inclusive native API remains a standalone compatibility surface.

### Existing candidate implementation and evidence

PR #77, **“Implement SW-D15 MASON–fixed-step event-pump candidate”**, was merged into the V3.0.3 integration branch at merge commit `b98bbe1a1d6860bdaabf7edf26d00d997a48a815`. Its bounded candidate implementation is also present in the current repository source tree:

- A fixed-step event-pump recurring process, stage 0 and sole process in the restricted profile, owns the portable MASON event queue and dispatches events over each half-open tick interval.
- Bidirectional candidate translators preserve portable event queue records and reject any fixed-step process topology other than the single approved event pump.
- A fail-stop per-tick dispatch limit leaves over-limit work queued rather than silently dropping it.
- Candidate semantic/runtime tests cover translation, same-tick enqueue, equal-time priority ordering, recurring callbacks, cancellation/rescheduling, uninterrupted-versus-switched traces, run-history continuity, checkpoint/restore and target-side-effect rollback.
- PR #77 reported all four PR-head workflows passing on `82aeff1c3ee525146da7c7e853fd7534637be5ef`: Python CI (1,111 tests), Python Code Quality, V3 Collective Action H0 CI and MASON event scheduler prototype CI (61 contract tests).

### Why the status was not upgraded in PR #77

PR #77 deliberately implemented and tested the event-pump topology as a **candidate only**. The candidate translators were excluded from `build_restricted_scheduler_transfer_profiles()` and the opt-in production compatibility matrix. That separation corrected an earlier premature exposure of the candidate as SUPPORTED before its proof/review gate. The merge therefore integrated the implementation but did not promote either directed pair.

This status is distinct from the default runtime matrix: even after a restricted pair is accepted, the default `SchedulerRuntime` matrix remains `NOT_ASSESSED` unless an application explicitly opts into the evidence-backed restricted switching factory. No global scheduler default or general-purpose compatibility claim is intended.

### Decision: separate next PR, not PR #96

Do not add the production scheduler-pair promotion to PR #96. PR #96 is scoped to deterministic scenario orchestration and observation frames. The SW-D15 work changes runtime transfer-profile registration, compatibility evidence and production switch eligibility; combining them would make review and regression attribution unnecessarily difficult.

**Next PR work item (priority: immediately after PR #96): “Promote restricted SW-D15 MASON/fixed-step event-only compatibility, subject to evidence review.”**

Planned scope:

1. Audit the merged PR #77 candidate source, test harness and all recorded workflow evidence against the SW-D15 proof obligations; do not assume PR #77's candidate tests automatically satisfy production promotion.
2. Verify both directed paths at runtime safe points, including repeated switching, exact exclusive-boundary behaviour, same-time priority/insertion ordering, same-tick callback enqueue, recurrence, cancellation/rescheduling, empty-queue/quiescence, RNG and run-history continuity.
3. Verify checkpoint/restore after switching and failure injection for target construction, initialisation/import, model/RNG/history mutation and rollback/source preservation.
4. Confirm the fixed-step event pump is the only process in the restricted topology; reject mixed model processes and non-portable/fractional event state.
5. If all evidence is complete, add versioned restricted transfer profiles and mark both directed pairs `SUPPORTED` **only in the explicit opt-in compatibility factory**, with evidence references and a clear event-only feature profile. Keep the default runtime matrix unchanged.
6. If any proof obligation is missing, add the smallest necessary tests/fixes and keep the affected direction `NOT_ASSESSED`; do not infer support from the reverse direction.
7. Run full Python CI, Code Quality, MASON prototype CI and relevant runtime/scheduler workflows; record exact tested commit and workflow IDs.
8. Update the scheduler-pair assessment register, decision register and this master document through the next reviewed PR.

**Promotion is conditional, not pre-authorised:** this work item authorises assessment and preparation. The status may be upgraded only when the evidence and review gate is satisfied. No scheduler default, ranking, or general mixed-process compatibility is changed.

### Change history

| Version | Date | Change |
|---|---|---|
| 0.86 | 29 Dec 2026 | Clarifies the distinction between the MASON scheduler implementation and SW-D15 directed transfer compatibility; records PR #77 candidate implementation/evidence, explains why production status remained NOT_ASSESSED, and schedules formal promotion assessment as the next PR after PR #96. |
| 0.87 | 29 Dec 2026 | Records the completed SW-D15 assessment, the fixed-step quiescence parity correction, promotion of both restricted event-only directions to SUPPORTED in the explicit opt-in factory, full verification evidence, and unchanged default matrix. |
| 0.88 | 29 Dec 2026 | Records PR #97 creation after final documentation readback and H0 verification; confirms the PR is open/unmerged and awaits owner review. |
| 0.89 | 29 Dec 2026 | Removes a stale PR-head hash from the handoff, records the final documentation H0 run, and confirms the open/unmerged review state. |


## 45. River-reach response implementation status — 29 December 2026

PR #97 is merged. Its SW-D15 promotion remains restricted to the two event-only MASON/fixed-step directions in the explicit opt-in factory; the default runtime compatibility matrix is unchanged.

The next V3 environmental increment is being developed on `v3.0.4-river-response-and-water-accounting`. The first code slice adds a standalone explicit-input river-reach storage/stage function and tests:

- immutable reach geometry/state/result records;
- reach-local water continuity using explicit inflow and outflow volumes;
- stage derived from a rectangular/trapezoidal prismatic cross-section;
- bankfull exceedance reported as a channel diagnostic only.

This is not yet coupled to D8 accumulated runoff or the recurring environmental process. It does not infer discharge, propagate flow through a reach network, or calculate flood extent. An isolated focused execution of the exact module/test contents passed 24 tests and Python compilation passed. Ruff was unavailable in that isolated environment; repository Python CI and Code Quality remain pending. This is software-level evidence only, not scientific validation. No PR has been opened; follow the late-PR workflow after implementation, tests and applicable CI are complete.

The authoritative detailed implementation record is in [V3 First Integrated Geography–Environment Scenario — Implementation Plan 001](../geography/V3_FIRST_INTEGRATED_GEOGRAPHY_ENVIRONMENT_SCENARIO_IMPLEMENTATION_PLAN_001.md), Section 19.

### Change history

| Version | Date | Change |
|---|---|---|
| 0.90 | 29 Dec 2026 | Records PR #97 merge and the initial, standalone river-reach storage/stage engineering increment; explicitly marks validation and hydrological coupling as pending. |
| 0.91 | 29 Dec 2026 | Records the 24-test focused local execution and compilation result, while keeping repository CI, Code Quality and scientific validation explicitly pending. |


## 46. Directed river-network implementation status — 29 December 2026

The active branch `v3.0.4-river-response-and-water-accounting` now contains a second, separately bounded hydrology increment: explicit directed reach-network accounting.

- `RiverReachLink` supports one downstream link per reach and multiple upstream tributaries at confluences.
- `CatchmentRunoff` provides explicit catchment volume inputs with disjoint source-cell membership, preventing overlapping catchment inputs from counting the same source cell twice.
- The network is validated as acyclic and routed in deterministic topological order.
- Every terminal reach exports its accumulated input; the network reports a whole-system input/export balance.
- Focused tests cover confluences, disconnected components, zero input, overlap/duplicate rejection, invalid references, cycles and invalid values.

This module deliberately does not convert D8 accumulated volumes into catchment inputs. D8 accumulation is a diagnostic at every cell, not a set of independent contributions to sum along the river. Catchment delineation and a defensible mapping from terrain/runoff cells to unique reach-entry volumes remain open engineering work. The new network router is instantaneous and zero-storage; it is not a hydraulic model and is not integrated into the environmental process.

The code/test head is `299f23ce0b7f19c80010c1630381733b2e3651be`. Python CI run `52373928984` and Python Code Quality run `52373929076` were queued for that head; final results remain pending. No PR has been opened and no merge has occurred. The implementation is not scientifically validated.

The detailed implementation record is in [the geography–environment implementation plan](../geography/V3_FIRST_INTEGRATED_GEOGRAPHY_ENVIRONMENT_SCENARIO_IMPLEMENTATION_PLAN_001.md), Section 20.

### Change history

| Version | Date | Change |
|---|---|---|
| 0.92 | 29 Dec 2026 | Records explicit directed river-network topology, disjoint catchment source-cell attribution, confluence routing and pending CI/quality validation. |


### Verification addendum — river network increment

The Python CI run on pre-format code head `299f23ce0b7f19c80010a4ca151554896c2b0e41` completed with **1,286 tests passed**, source/test compilation passed, and configured line/branch coverage each at 100.00%. The Ruff formatting failure identified on that head was corrected in commit `e73693da6a9bccf375b8e2f7ee1c2fcef06642b9`. The explicit Ruff allow-list was extended to include the reach-response and reach-network modules and both test files. Python Code Quality run `52374173262` on commit `8cfbb72f9ebc2d76e020a4ca151554896c2b0e41` passed. Python CI run `52374076172` for the formatted code head was in progress at the time of this update; confirm its completion before review readiness.

| Version | Date | Change |
|---|---|---|
| 0.93 | 29 Dec 2026 | Records the 1,286-test Python CI result on pre-format code, formatting correction, explicit Ruff allow-list expansion and successful Code Quality run; final formatted-head Python CI remains to be confirmed. |


## 47. D8-to-river catchment delineation — 29 December 2026

The active V3.0.4 hydrology branch now includes a first explicit partition from local D8 runoff to river-reach catchments.

`delineate_river_catchments` follows each source cell's D8 downstream links to the first declared river-reach cell and assigns the local runoff volume to that reach's catchment. Catchment source-cell membership is unique and non-overlapping. Cells that do not reach a declared river cell remain explicitly unassigned with their runoff volume reported. The function consumes local runoff depths, not accumulated D8 volumes.

This provides a defensible input-preparation mechanism for the directed reach network, but it does not infer the reach graph, discharge, travel time or hydraulic response. It is not yet integrated into the environmental process.

Files: `implementations/python/src/river_catchment_delineation.py` and `implementations/python/tests/test_river_catchment_delineation.py`. The explicit Ruff allow-list has been extended to include this module and its tests.

Python CI run `52374778925` and Code Quality run `52374778995` are running against code head `e824c2e0240cf06b12026220357d52b1998782a3`. Prior formatting-only failures have been corrected and final verification is pending. No PR or merge has occurred; no scientific validation is claimed.

### Change history

| Version | Date | Change |
|---|---|---|
| 1.01 | 29 Dec 2026 | Clarifies latest validated code commit and records PR #98 open/unmerged with PR-wide checks passed. |

## 48. V3.0.4 scientific specification proposal — 27 December 2026

Added `docs/scientific/V3_SCIENTIFIC_MODEL_SPECIFICATION_001.md` (V3-SCI-SPEC-001), version 0.1, on branch `v3.0.4`. It is a decision-ready proposal, not an approved scientific model. It defines candidate ontology/state domains, demography, geography/ecology/resources, social organisation, relationships/evidence, exchange, property/institutions, culture/technology, inequality measurement, B9 experimental design, parameter governance, API-01, reproducibility and implementation gates. Fourteen bounded owner decisions (SCI-01–SCI-14) are explicitly pending. No mechanism or numerical parameter is authorised for implementation by this proposal. V2.0.4 remains frozen and is not reused. The canonical scientific provider remains blocked pending owner decisions and a sourced parameter catalogue.


## 49. V3.0.4 scientific scoping review 001 — 27 December 2026

Added `docs/scientific/V3_SCIENTIFIC_SCOPING_REVIEW_001.md` (V3-SCI-SCOPE-001), version 0.1, on branch `v3.0.4`. The review establishes the next scientific scoping step: centre the model on emergence, persistence, transformation and breakdown of social organisation, with inequality treated as a major but non-exclusive outcome domain. It separates individual, kinship, group, household, camp, party, network and regional levels; identifies group identity versus membership continuity as a core specification problem; and synthesises initial empirical/theoretical literature relevant to social networks, co-residence, ecological constraints, wealth transmission and cultural learning.

The review is explicitly **PROPOSED** and non-exhaustive. It recommends revision of V3-SCI-SPEC-001 before SCI-01–SCI-14 are submitted for owner decisions. It does not approve mechanisms, numerical parameters, reproductive strategies, sex/gender categories, group identity rules or implementation. The five history producers and V3.0.3 runtime infrastructure remain enabling engineering components, not scientific model semantics.

The document is indexed in `docs/README.md`. V3-DEC-REG-001 section 43 records the proposal boundary. No scientific source code, configuration schema, scheduler compatibility/default/status, or release tag was changed.


## 50. V3 scientific specification proposal 001 revision 0.2 — 27 December 2026

Revised `docs/scientific/V3_SCIENTIFIC_MODEL_SPECIFICATION_001.md` to version 0.2 following the initial scoping review. The specification now centres social organisation and its emergence, persistence, transformation and breakdown, with inequality as a major but non-exclusive outcome domain. It distinguishes group identity from membership continuity and records the candidate initial mixed-group composition dimensions separately.

V3-SCI-SPEC-001 remains **PROPOSED**; SCI-01–SCI-14 remain awaiting owner decision. The review and revision do not approve scientific mechanisms, parameter values, reproductive strategies, sex/gender categories, group identity rules or implementation. The canonical scientific provider remains blocked pending owner approval and a sourced parameter catalogue. V3-SCI-SCOPE-001 and V3-SCI-SPEC-001 are indexed in `docs/README.md`.


## 51. V3 social-organisation outcome and initial group-composition refinement — 27 December 2026

V3-SCI-SPEC-001 version 0.2 now includes candidate social-organisation and stability outcomes alongside multidimensional inequality measures. It distinguishes population stability from group/social-system stability and identifies group formation, fission, merger, dissolution, membership turnover, structural continuity, network persistence, mobility and post-disturbance adaptation as separate candidate measures.

V3-SCI-SCOPE-001 now gives a distinct minimal group-and-kinship foundation in the proposed scoping sequence. The initial mixed-group composition hypothesis is explicitly decomposed into prevalence of mixed groups and non-relative share within mixed groups. Both documents remain proposals; no scientific mechanisms, parameters or implementation are approved. V3-DEC-REG-001 section 45 records the status.


## 52. V3 candidate hypotheses and B9 factor structure — 27 December 2026

V3-SCI-SCOPE-001 is now version 0.2 and includes candidate, non-directional hypotheses for kin composition, non-kin integration, group identity and membership turnover, demography/reproduction, ecology/resources, cooperation/organisation and institutions/power. It proposes candidate B9 factor families and primary outcome families, with explicit interaction testing and no presumption of effect direction.

V3-SCI-SPEC-001 version 0.2 now specifies independent candidate initial-composition factors (prevalence of mixed groups; non-relative share within mixed groups) and includes social-organisation outcomes in the B9 programme alongside demographic and multidimensional inequality outcomes. All remain proposals; no numeric ranges, parameter values or implementation are approved. V3-DEC-REG-001 section 46 records the status.


## 53. V3 foundational environmental and geographical systems scoping — 27 December 2026

Added and indexed `docs/scientific/V3_FOUNDATIONAL_ENVIRONMENTAL_AND_GEOGRAPHICAL_SYSTEMS_001.md` (V3-SCI-ENV-001), version 0.1. The paper defines the physical and biological environment as a foundational context for all population, demographic, social, economic and cultural processes, with reciprocal human–environment feedback.

The scope explicitly separates geography/geology and spatial structure, hydrology, meteorology/weather, climate/palaeoclimate, ecology/biological systems and resource fields. It covers causal interactions, spatial and temporal scale, variability and disturbance, human niche construction, candidate experimental factors and interactions, environmental diagnostics, evidence provenance, uncertainty, modelling strategy and open scientific decisions.

V3-SCI-SCOPE-001 and V3-SCI-SPEC-001 were updated to incorporate this foundational domain. All material remains proposed. No environmental dataset, resolution, parameter, mechanism, model state or implementation is approved. No source code or runtime behaviour changed.


## 54. V3 geography, geology, terrain and hydrology review — 27 December 2026

Added and indexed `docs/scientific/V3_GEOGRAPHY_GEOLOGY_TERRAIN_HYDROLOGY_REVIEW_001.md` (V3-SCI-GEO-001), version 0.1. The review develops the physical landscape and water-system foundations, including terrain, landforms, geological substrate, soils, surface water, groundwater, movement and landscape connectivity, palaeogeographic reconstruction, evidence and uncertainty, candidate research questions and representation alternatives.

V3-SCI-ENV-001 is updated to link the detailed review; V3-SCI-SCOPE-001 and V3-SCI-SPEC-001 are also updated. All content remains proposed research material. No spatial topology, resolution, environmental data, parameter, hydrological solver, movement-cost function or implementation is approved.


## 55. V3 environmental hazards and extreme events review — 27 December 2026

Added and indexed `docs/scientific/V3_ENVIRONMENTAL_HAZARDS_AND_EXTREME_EVENTS_REVIEW_001.md` (V3-SCI-HAZ-001), version 0.1. The review establishes infrequent but consequential environmental hazards as a required scientific capability. It covers hazard families, occurrence and rarity, event footprints and physical processes, exposure, vulnerability, coping capacity, environmental and social impacts, recovery, compound/cascading events, experiments, diagnostics, validation and uncertainty.

V3-SCI-ENV-001, V3-SCI-GEO-001, V3-SCI-SCOPE-001 and V3-SCI-SPEC-001 were updated to incorporate and cross-reference this scope. All changes remain proposed. No hazard priority, event frequency, magnitude distribution, physical solver, impact function, dataset, parameter or implementation is approved.


## 56. Owner review of scientific specification and paired-gifting amendment — 27 December 2026

The owner endorsed the overall analytical breakdown and structure of V3-SCI-SPEC-001 as a reasonable reflection of prior project discussions, subject to adding paired gifting to the exchange domain. The specification is updated to version 0.6. Paired gifting is represented distinctly from unilateral gifts, other reciprocity and negotiated trade, with the possible transition toward more formalised trading treated as a testable hypothesis rather than an assumed evolutionary sequence.

This endorsement approves the specification framework as the basis for detailed decisions; it does not blanket-approve each candidate mechanism, parameter, first-release inclusion or implementation. SCI-01–SCI-14 remain subject to their specific approval requirements. In particular, SCI-07 now explicitly includes the decision whether paired gifting is in the first scientific implementation. No source code or runtime behaviour changed.


## 57. SCI-06 owner approval recorded — 27 December 2026

V3 scientific specification version 0.7 records SCI-06 as approved. The owner confirmed the distinction between model state, events, observations and derived measures, and the requirement that all five model-history producer ledgers bind to the active run-history recorder before model activity begins. No additional scientific mechanisms, parameter values or first-release inclusions are authorised by this decision. SCI-03 and SCI-05 remain deferred; other decisions SCI-07–SCI-14 remain pending.


## 58. SCI-05 social-group taxonomy research review — 27 December 2026

Added docs/scientific/V3_SOCIAL_GROUP_TAXONOMY_REVIEW_001.md (V3-SCI-GROUP-TAX-001), version 0.1. The review responds to the owner's SCI-05 clarification: social group types are formally defined analytical units usable both for initial scenario specification and for recognition of groups emerging during a run; individuals may belong to multiple groups simultaneously; the final taxonomy is deferred pending research.

The review synthesises anthropology, kinship studies, household archaeology and hunter-gatherer social-organisation research. It recommends a multi-axis ontology distinguishing kinship/descent, family/domestic alliances, households, residential aggregations, activity groups, cooperative groups, corporate/institutional groups and wider identity formations. It records key distinctions and cautions against inferring groups from co-location or shared attributes alone. It proposes type-specific definitions, initialisation and recognition criteria, dynamic membership and lifecycle provenance.

V3-SCI-SPEC-001 is updated to version 0.8 and links this research. SCI-05 remains under discussion; the review approves no final taxonomy, first-release inclusion, emergence algorithm, threshold or implementation. SCI-06 and SCI-07 are recorded as agreed; SCI-03 remains under discussion. No scientific source code or runtime behaviour changed.


## 59. Owner decision status SCI-01–SCI-07 — 27 December 2026

The scientific specification records SCI-01 APPROVED, SCI-02 APPROVED and SCI-04 APPROVED. SCI-03 is DEFERRED; the owner distinguishes occurrence of disease/warfare from social responses to those events as separate mechanisms. SCI-05 remains DEFERRED/UNDER DISCUSSION pending a literature-grounded group taxonomy; owner principles for initialisation, emergence recognition and overlapping memberships are recorded in V3-SCI-GROUP-TAX-001. SCI-06 and SCI-07 are recorded as agreed, including paired gifting as a distinct exchange concept. First-release inclusion of paired gifting remains unresolved.

V3-SCI-SPEC-001 is version 0.9. No complete group taxonomy, emergence algorithm, numerical threshold, first-release mechanism set or scientific source-code implementation is authorised by these records.


## 60. SCI-05 literature review expanded — second research tranche

V3-SCI-GROUP-TAX-001 updated to version 0.2 with further research on kinship/descent, household archaeology, hunter-gatherer residential and activity groups, social identity, corporate organisation and group formation. The review strengthens the multi-axis approach and recommends a comparative terminology matrix as the next research deliverable.

The review does not settle the taxonomy or approve implementation. SCI-05 remains under research and owner discussion. No source code or runtime behaviour changed.


## 61. SCI-05 comparative terminology matrix completed

Added `docs/scientific/V3_SOCIAL_GROUP_TERMINOLOGY_MATRIX_001.md` (V3-SCI-GROUP-MATRIX-001), version 0.1, and advanced the supporting taxonomy research review V3-SCI-GROUP-TAX-001 to version 0.3. The matrix compares candidate terms and distinguishes relations, networks, categories/affiliations, spatial/activity aggregations and corporate/institutional groups.

The research recommends a layered ontology with type-specific definitions, but this remains a proposal for owner review. SCI-05 remains open; no final taxonomy or implementation decision is recorded. No source code or runtime behaviour changed.


## 62. SCI-05 terminology research expanded: tribe, nation and confederacy

Expanded V3-SCI-GROUP-MATRIX-001 to version 0.2 and V3-SCI-GROUP-TAX-001 to version 0.4 to address “tribe”, “Tribal Nation”, “nation”, “people” and “confederacy/alliance”. The research finds no universal taboo or universal preferred term. “Tribe” remains a formal legal/administrative term in some jurisdictions and part of some communities' chosen names, while also carrying colonial and sometimes pejorative associations; “nation” may foreground sovereignty but is not a universal replacement. The specific community's self-designation and context take precedence.

The Sioux Nation / Oceti Sakowin example is used to distinguish peoplehood/identity, constituent communities and governments, alliance/confederacy arrangements, and external historical/legal labels. The matrix now records a proposed terminology policy and additional authoritative references. SCI-05 remains open; no final taxonomy, first-release type or implementation is approved. No source code or runtime behaviour changed.


## 63. SCI-05 regional terminology research: Europe, Africa and Australia

Expanded V3-SCI-GROUP-MATRIX-001 to version 0.3 and V3-SCI-GROUP-TAX-001 to version 0.5. The research compares ancient/early medieval European ethnonyms and political formations; African precolonial identities and institutions alongside colonial classification and codification; and Aboriginal and Torres Strait Islander terminology, self-identification and overlapping connections to Nation, clan, family, community, island, language and Country.

The cross-regional conclusion is that “tribe” is not universally forbidden, but its precision and associations vary; “nation” is not a universal neutral substitute. The project should prefer documented self-designations and distinguish identity, kinship, language, residence, territory, governance, alliances and external labels. SCI-05 remains open; no final taxonomy or implementation is approved. No source code changed.


## 64. Geospatial technology policy and decision records — 28 December 2026

| Document ID | Document | Status | Control / next action |
|---|---|---|---|
| V3-TECH-GEO-001 | `docs/architecture/V3_GEOGRAPHICAL_TECHNOLOGY_AND_COMPATIBILITY_POLICY_001.md` | OWNER-APPROVED POLICY; verification pending | Controls licensing, platform, Python support, dependency roles, import formats, spatial accuracy, validation and benchmark requirements. |
| V3-TECH-GEO-AUDIT-001 | `docs/architecture/V3_BINARY_GEOPATIAL_DEPENDENCY_LICENCE_AUDIT_001.md` | PRELIMINARY EVIDENCE REVIEW — NOT CLEARED | Public licence/release evidence reconciled; exact wheel archives, hashes, native dependency manifests, GDAL driver/build manifests and full transitive resolution remain outstanding. Do not finalise production dependencies until exit criteria are met. |
| V3-GOV-DOC-STORE-001 | `docs/project-governance/GITHUB_AUTHORITATIVE_DOCUMENTATION_DECISION_2026-12-28.md` | CONFIRMED | GitHub is authoritative for active V3 records; Library updates are not required. |

The geospatial policy records owner-approved decisions from 28 December 2026. The binary licence audit has a preliminary evidence report, but is not cleared pending exact artifact-level verification. The Python matrix, import/accuracy tests, performance baselines and any subsequent implementation authorisation remain outstanding.

## 65. Documentation storage authority — 28 December 2026

GitHub is the authoritative persistent store for active V3 project documentation. ChatGPT Library is optional reference/archive storage and is not a required publication destination. The current Git versions of this register and V3-DEC-REG-001 govern where older Library copies differ.

## 66. Main-to-V3.0.4 integration synchronisation — 29 December 2026

`main` was integrated into `v3.0.4` at merge commit `ff5f7c92efdade6e19ab5efe6a7a7d2b65ceafbb` with `v3.0.4` as first parent and the pre-merge `main` head as second parent. No change was made to `main`.

The merge retained the one-sided work from both branches and manually reconciled the four overlapping documentation files. The combined tree and two-parent ancestry were verified before the integration branch was advanced with a non-force expected-SHA update. GitHub Actions checks were triggered on the merge commit; final results remain pending this record's initial publication.

## 67. Main-to-V3.0.4 integration verification closed — 29 December 2026

All five workflows triggered by merge commit `ff5f7c92efdade6e19ab5efe6a7a7d2b65ceafbb` passed: Python CI, Ruff/Python Code Quality, fixed-step contract, group registry and H0 contract. The documentation-only merge-record commit also passed its H0 workflow. No scientific validation beyond the stated engineering checks is implied.

## 68. Deterministic scenario timeline replay prototype — 29 December 2026

| Document ID | Document | Status | Control / next action |
|---|---|---|---|
| V3-UI-TIMELINE-001 | `docs/ui/V3_SCENARIO_TIMELINE_REPLAY_001.md` | IMPLEMENTED PROTOTYPE; MERGED AND CI VERIFIED | Self-contained replay of deterministic scenario frames, with recorded-time navigation, event timeline and separate process activity. Python CI (1,317 tests; 100.00% line/branch coverage reported) and Python Code Quality/Ruff passed on task-branch commit `051bc3be501627e8324ef3c6794a038f673d096a`. The task was merged into `v3.0.4` at two-parent merge commit `22f5d9ee808ba169b64c433de91e2d6bb8431a7c` and PR #99 is merged at that commit. All four integration-commit workflows passed: Python CI `52388895875`, Python Code Quality `52388895597`, V3 Python Prototype CI `52388895611`, and H0 CI `52388895615`; Python CI reported 1,317 tests and 100.00% line/branch coverage. Live runtime commands remain a later increment. |

Implementation: `implementations/python/src/ui_scenario_timeline.py`; example: `implementations/python/examples/render_scenario_timeline.py`; tests: `implementations/python/tests/test_ui_scenario_timeline.py`. The document is indexed in `docs/README.md`. The replay payload includes both world origins, and the previous formatting failure was corrected before the successful CI run. The task is merged into the integration branch; only the live runtime command adapter remains in the next UI increment.

## 69. UI-2 live runtime-control adapter prototype — 29 December 2026

| Document ID | Document | Status | Control / next action |
|---|---|---|---|
| V3-UI-LIVE-CONTROL-001 | `docs/ui/V3_LIVE_RUNTIME_CONTROL_ADAPTER_001.md` | IMPLEMENTED PROTOTYPE; MERGED AND CI VERIFIED | Loopback-only browser controls delegate create/start/pause/resume/advance/stop to the existing terrain/environment runtime. Tick plus runtime revision guard stale commands; responses carry immutable runtime views. No second clock or browser-side model mutation. |

Implementation: `implementations/python/src/ui_runtime_control.py`; browser client: `implementations/python/src/ui_live_scenario.py`; example: `implementations/python/examples/serve_live_scenario.py`; tests: `implementations/python/tests/test_ui_runtime_control.py`. The API is standard-library HTTP on loopback only. Runs are process-memory-only, the first UI restores the latest run, history is limited to 500 records per response, and continuous play, reset, persistent storage, history pagination and remote access are not implemented. Task-branch and integration Python CI each passed 1,326 tests with 100.00% line/branch coverage; Python Code Quality/Ruff, V3 Python Prototype and H0 passed on both heads. Integration merge commit `0f45ca9f0df277cd525f38f48f5917b36d4e8b7d` preserves both parent histories. GitHub associates PR #100 with this merge because its task head is an ancestor; the actual integration was a direct two-parent merge.


## 70. UI-3 run selection and history pagination — 29 December 2026

| Document ID | Document | Status | Control / next action |
|---|---|---|---|
| V3-UI-LIVE-CONTROL-001 | docs/ui/V3_LIVE_RUNTIME_CONTROL_ADAPTER_001.md | IMPLEMENTED PROTOTYPE; MERGED AND CI VERIFIED | Run selector exposes every run retained by the local process. Explicit history pagination uses the append-stable observation cursor; pages contain up to 500 records. No persistence or remote access. |

Implementation: implementations/python/src/ui_runtime_control.py, implementations/python/src/ui_live_scenario.py; tests: implementations/python/tests/test_ui_runtime_control.py.

Task-branch Python CI 52409982558 passed (1,329 tests; 100.00% line coverage); Code Quality/Ruff 52409982668 and H0 52409982733 passed. Integration commit f4babde7e936efde69a288624b9c96e9fbd7bf5f preserves both parents (prior integration 293f851b53929eb3ccf4eb1d4894f3ed22d8a699; task head 8f542f6410c8c45445563b85ad4a6e2e1d712945). Integration Python CI 52410189807 passed (1,329 tests; 100.00% line coverage), Code Quality 52410189699 and H0 52410189783 passed. PR #101 is closed; GitHub's merged association reflects task-head ancestry, while the actual integration used a direct two-parent merge. No history rewrite; main unchanged.


## 71. River-channel and floodplain storage evolution — 29 December 2026

| Document ID | Document | Status | Control / next action |
|---|---|---|---|
| V3-RIVER-FLOOD-001 | `docs/geography/V3_RIVER_FLOODPLAIN_STORAGE_EXCHANGE_001.md` | IMPLEMENTED PROTOTYPE; MERGED AND TASK-BRANCH CI VERIFIED | Bankfull channel storage is partitioned into in-channel and overbank volume; overbank water is stored across an explicit connected floodplain cell set using elevation-based equal-level inundation. Fixed-step stage-30 process preserves state through checkpoint export/import. |

Implementation: `implementations/python/src/river_floodplain_exchange.py`, `implementations/python/src/river_floodplain_process.py`; tests: `implementations/python/tests/test_river_floodplain_exchange.py`, `implementations/python/tests/test_river_floodplain_process.py`.

Task head `62e68869e73f4a348ff5aa40a49d3ff28537a09c): Python CI `52415881854` passed 1,351 tests; Python Code Quality/Ruff `52415881858` passed. Integration commit `30bdfab17ff16e8d397678e947a3dc59b5662061` preserves both parents (prior integration `c13c5fb905de822c46beae0bdaed30d52bcfa473`; task head `62e68869e73f4a348ff5aa40a49d3ff28537a09c`). PR #103 is associated with the direct merge because its head is an ancestor; PR merge action was not used. PR #102 was closed unmerged. No history rewrite. Remaining: derive forcing from rainfall/D8 catchments and expose floodplain state through observations/UI; scientific calibration is not claimed.


## 72. River/floodplain integration-wide verification correction — 29 December 2026

| Document ID | Document | Status | Control / next action |
|---|---|---|---|
| V3-RIVER-FLOOD-001 | `docs/geography/V3_RIVER_FLOODPLAIN_STORAGE_EXCHANGE_001.md` | IMPLEMENTED PROTOTYPE; MERGED; INTEGRATION CI VERIFIED | One Ruff formatting difference found on the first full integration diff was corrected in a forward-only follow-up branch. The final integration Ruff check passed. |

Integration Python CI on `30bdfab17ff16e8d397678e947a3dc59b5662061` passed 1,351 tests (`52416100199`). Initial integration Ruff `52416100227` failed on one formatting difference. Correction branch head `cdc782023405c7a45aa5229d36bdfbdea2ee9ba7` passed Python CI `52416300599` (1,351 tests) and Ruff `52416300624`. Direct two-parent correction merge `d6bfcc03afb6e3c4d270270faf6c967c6600e903` preserves first parent `a9d979302939802304c157654f28ed54a554e040` and second parent `cdc782023405c7a45aa5229d36bdfbdea2ee9ba7`; final integration Ruff `52416534389` passed. PR #104 is closed/associated with this merge by task-head ancestry; PR merge action was not used. No history rewrite. H0 verification of the prior documentation commit `a9d979302939802304c157654f28ed54a554e040` passed (`52416223884`); this register update is subject to its own H0 run.


## 73. Rainfall-to-river-to-floodplain coupling and UI observation extension — 29 December 2026

| Document ID | Document | Status | Control / next action |
|---|---|---|---|
| V3-RIVER-FLOOD-001 | `docs/geography/V3_RIVER_FLOODPLAIN_STORAGE_EXCHANGE_001.md` | IMPLEMENTED; MERGED; INTEGRATION CI VERIFIED | Stage-20 rainfall runoff feeds stage-30 D8 catchment/river/floodplain coupling. Depth and extent are available in the common environment snapshot; per-tick floodplain cell locations and volume diagnostics are in process history. |

Implementation: `implementations/python/src/rainfall_river_floodplain_process.py`, `geography_world.py`, `terrain_environment_simulation.py`, `ui_observation_contracts.py`, `ui_runtime_control.py`, `ui_live_scenario.py`; tests in `test_terrain_environment_simulation.py` and `test_ui_runtime_control.py`.

Task head `8a7e7967c58df3f8312fa6bb69feee0931f9def2`: Python CI `52438859093` passed 1,355 tests, 100.00% line and branch coverage; Ruff `52438853979` passed. Direct two-parent integration merge `240bb3cecac4df08534195c60c50587b6870dd5c`; integration Python CI `52439121662` passed 1,355 tests, 100.00% line and branch coverage; Ruff `52439121466` passed. PR #105 was closed/associated with the direct merge by ancestry, not the PR merge action. No history rewrite.

## 74. Task-branch cleanup readiness review — 29 December 2026

A comparison of all repository branches against `v3.0.4` found ten non-main branches with zero commits ahead of integration. Their branch references can be deleted without losing commit history: `docs/library-to-github-migration`, `v3-swd15-mason-fixed-step-compatibility-assessment`, `v3.0.4-fix-pyogrio-runtime-audit`, `v3.0.4-rainfall-river-floodplain-coupling`, `v3.0.4-river-flood-evolution`, `v3.0.4-river-floodplain-format-fix`, `v3.0.4-swd15-mason-fixed-step-compatibility-assessment`, `v3.0.4-ui-live-runtime-controls`, `v3.0.4-ui-run-history-navigation`, and `v3.0.4-ui-timeline-controls`.

Retain `docs/library-migration-issue-86` pending reconciliation: it contains 35 commits not reachable from `v3.0.4`. Retain `main` and `v3.0.4`. No branches were deleted; cleanup awaits explicit user direction.


## 75. Multi-reach river/floodplain recession exercise — 29 December 2026

| Document ID | Document | Status | Control / next action |
|---|---|---|---|
| V3-RIVER-FLOOD-001 | docs/geography/V3_RIVER_FLOODPLAIN_STORAGE_EXCHANGE_001.md | TASK-BRANCH IMPLEMENTATION; PYTHON CI AND RUFF VERIFIED; INTEGRATION PENDING | Built-in scenario now exercises two tributary reaches converging on a main reach, explicit non-zero reach outflow and floodplain drainage during a bounded post-accumulation interval, and per-tick channel/floodplain diagnostics. |

Implementation: implementations/python/src/terrain_environment_simulation.py; tests: implementations/python/tests/test_terrain_environment_simulation.py. Task branch v3.0.4-river-floodplain-recession-network, head 9e1a33d3fdb51e5f4c7ed5ce8ff1454cc741cbd3, passed Python CI 52459498804 and Python Code Quality/Ruff 52459498800. The prior formatting-only Ruff failure was corrected forward. This task branch has not yet been merged into v3.0.4; H0 documentation verification for this register update remains pending. No scientific calibration or predictive claim is made.


### Integration verification update

Final corrected task head 32131a6b4d4656384c0eba11b39553b68a7551af passed Python CI 52460036083 and Ruff 52460036059. The first integration merge e5a5a7f48b32586482f593f32c21e4384c9f4ffd passed Python CI 52459882637 but its integration-wide Ruff check 52459882624 found two formatting-only test lines. The forward correction was integrated by second two-parent merge 676004887964226306aa57f56832c00a745a7dc3; final integration Python CI 52460282961 and Ruff 52460282968 passed. H0 run 52459882621 passed on the first integrated documentation tree; final documentation/governance H0 run 52460492587 passed on commit 1bd1202250d00fca47c736bb1bcb7e5c154baec8. PR #106 is closed/marked merged due task-head ancestry, not by the PR merge action. No history rewrite. Main unchanged.


## 76. River/floodplain reference and sensitivity test extension — 29 December 2026

| Document ID | Document | Status | Control / next action |
|---|---|---|---|
| V3-RIVER-FLOOD-001 | `docs/geography/V3_RIVER_FLOODPLAIN_STORAGE_EXCHANGE_001.md` | IMPLEMENTED; MERGED; INTEGRATION CI VERIFIED | Deterministic reference/sensitivity cases cover rainfall magnitude and spatial pattern, two-tributary convergence, channel width/bankfull partition, explicit channel outflow and floodplain drainage. Internal accounting balances close; no empirical calibration or predictive validity is claimed. |
| V3-GEO-ENV-SCENARIO-001 | `docs/geography/V3_FIRST_INTEGRATED_GEOGRAPHY_ENVIRONMENT_SCENARIO_IMPLEMENTATION_PLAN_001.md` | ACTIVE IMPLEMENTATION PLAN | Records the next validation gate: broader terrain/network geometries, storm timing/spatial patterns and suitable externally documented reference cases. |

Test file: `implementations/python/tests/test_river_floodplain_reference_sensitivity.py`. Task head `029b78ec21a19ed7b272669dc2a595899133655b`: Python CI `52462441197` passed 1,366 tests with 100.00% line/branch coverage; Ruff `52462441260` passed. Direct two-parent integration merge `7119af75123db41255df376fcad587f9ae46c9b8`; integration Python CI `52462734406` passed 1,366 tests with 100.00% line/branch coverage; Ruff `52462734409` passed. A non-failing coverage warning was recorded. PR #107 closed by task-head ancestry; no PR merge action or history rewrite. Main unchanged.

## 77. Phase 3.0.4 branch cleanup completion — 29 December 2026

The post-cleanup repository check confirmed that the previously identified safe-to-delete branches had been removed. The retained long-lived references were `main`, `v3.0.4`, and `docs/library-migration-issue-86`; the latter remains preserved pending reconciliation of its unique commits. The sensitivity-test task branch was subsequently created and integrated by direct two-parent merge `7119af75123db41255df376fcad587f9ae46c9b8`; its reference remains present pending later cleanup. No change to `main`.


## 78. Landscape erosion, sediment connectivity and coastal-change readiness — 29 December 2026

| Document ID | Document | Status | Control / next action |
|---|---|---|---|
| V3-SCI-LAND-EROSION-001 | `docs/geography/V3_LANDSCAPE_EROSION_SEDIMENT_AND_COASTAL_CHANGE_READINESS_001.md` | RECORDED FOR FUTURE ARCHITECTURAL READINESS; NOT AN IMPLEMENTATION REQUIREMENT | Distinguishes terrestrial erosion, river sediment transport, coastal geomorphic change, coastal vegetation loss, nearshore ecological exposure and downstream reef/fishery effects. Records modular interfaces and conservation/provenance requirements. Revisit only when a specific future scenario prioritises these processes. |

This record does not change the current V3 implementation scope and does not authorise erosion, sediment, coastal, vegetation, reef or fisheries implementation.

## 79. Soil-water seasonal forcing and continuing soil-water losses — 29 December 2026

| Document ID | Document | Status | Control / next action |
|---|---|---|---|
| V3-RIVER-FLOOD-001 | docs/geography/V3_RIVER_FLOODPLAIN_STORAGE_EXCHANGE_001.md | INTEGRATED AND VERIFIED IN v3.0.4 | Existing soil-moisture storage supports explicit per-tick ET and deep-percolation demand rasters, bounded actual losses, water-balance accounting and checkpoint-preserved forcing schedules. PR #108 merge commit 137aad1dc0b24bf9f7d40c49ad41df1bbe766713; post-integration Python CI 52473432817, Ruff 52473432785 and H0 52473432788 passed. |
| V3-GEO-ENV-SCENARIO-001 | docs/geography/V3_FIRST_INTEGRATED_GEOGRAPHY_ENVIRONMENT_SCENARIO_IMPLEMENTATION_PLAN_001.md | ACTIVE IMPLEMENTATION PLAN | Records seasonal antecedent wetting/drying capability and limitations; spatial soil properties, climate-derived ET, groundwater and a UI forcing editor remain future work. |

Implementation: implementations/python/src/environment_state.py, implementations/python/src/environment_step_process.py, implementations/python/src/terrain_environment_simulation.py. Tests: implementations/python/tests/test_environment_state.py.

Task branch v3.0.4-soil-moisture-seasonal-water-balance, code head 2d497a4198ac2d7ed3a0762011a7637c6e7dc982: Python CI 52467363640 passed 1,369 tests; Ruff 52467363584 passed. Integrated by PR #108 at 137aad1dc0b24bf9f7d40c49ad41df1bbe766713; post-integration Python CI 52473432817, Ruff 52473432785 and H0 52473432788 passed. Earlier task failures were corrected forward; no history rewrite.


## 80. Post-integration validation before pull-request creation — 29 December 2026

| Document ID | Document | Status | Control / next action |
|---|---|---|---|
| V3-DEC-REG-001 | `docs/project-governance/V3-DEC-REG-001_Decision_and_Requirements_Register.md` | ACCEPTED METHODOLOGY REQUIREMENT (section 82) | The exact merged development/integration source must pass required tests, CI and quality gates before the review PR is opened. Re-run affected gates after integration-branch movement or fixes; retain failure/correction history. |
| V3-API-ARCH-REVIEW-001 | `docs/project-governance/V3_API_AND_ARCHITECTURE_REVIEW_PROGRAMME_001.md` | UPDATED OPERATIONAL PROCEDURE | Defines task-branch validation, integration, post-merge validation, failure correction, SHA evidence and revalidation when concurrent contributions change the combined source. |

This requirement applies to single- and multi-contributor workflows. Task-branch checks alone do not establish that the combined development source is ready for review. A PR must not be opened/presented as review-ready until the applicable gates pass on the exact integration candidate SHA.


## 81. Spatial soil capacity and infiltration properties — 29 December 2026

| Document ID | Document | Status | Control / next action |
|---|---|---|---|
| V3-RIVER-FLOOD-001 | `docs/geography/V3_RIVER_FLOODPLAIN_STORAGE_EXCHANGE_001.md` | ACTIVE IMPLEMENTATION EXTENSION | Optional per-cell soil-water capacity and per-interval infiltration-capacity rasters are being added while scalar defaults remain supported. |
| V3-GEO-ENV-SCENARIO-001 | `docs/geography/V3_FIRST_INTEGRATED_GEOGRAPHY_ENVIRONMENT_SCENARIO_IMPLEMENTATION_PLAN_001.md` | ACTIVE IMPLEMENTATION PLAN | Records the spatial-property increment and its scientific limits. Climate-derived ET/percolation and groundwater remain separate future work. |

Branch `v3.0.4-spatial-soil-properties`. Task Python CI 52475546014, Ruff 52475545958 and H0 52475254691 passed. Integration commit c40268c3990960e90c18101587fe82763fefdb8e passed Python CI 52475349003 and H0 52475349072 but its Ruff gate failed on excess blank-line spacing in the added test module. The correction was committed forward as 3f6cda7abab90412a79e7cd75e4fb17eeb1543cc and merged by second two-parent merge 62ecf041188749b937b9074b1c338c8c6af4f040. Integration Ruff 52475669413 passed; Python CI 52475669493 was still running when this register update was authored. The final merged SHA must pass Python CI before review.


## 82. Spatial soil-property scenario and UI inspection — 29 December 2026

| Document ID | Document | Status | Control / next action |
|---|---|---|---|
| V3-UI-LIVE-CONTROL-001 | docs/ui/V3_LIVE_RUNTIME_CONTROL_ADAPTER_001.md | IMPLEMENTED ON TASK BRANCH | Built-in spatial_soil scenario, property-layer selection and selected-cell inspection added; arbitrary raster editing/import remains out of scope. |
| V3-UI-CONTRACT-001 | docs/ui/V3_SIMULATOR_OBSERVATION_AND_CONTROL_CONTRACT_001.md | EXTENDED | Snapshot contract distinguishes static infiltration/storage capacity properties from dynamic soil-moisture state. |
| V3-GEO-ENV-SCENARIO-001 | docs/geography/V3_FIRST_INTEGRATED_GEOGRAPHY_ENVIRONMENT_SCENARIO_IMPLEMENTATION_PLAN_001.md | IMPLEMENTED ON TASK BRANCH | Records the two-zone illustrative scenario, model interaction, checkpoint behaviour and scientific limits. |

Implementation branch: v3.0.4-ui-spatial-soil-properties. Task Python CI 52477731414 passed 1,378 tests with 100.00% line and branch coverage; Ruff 52477731508 and H0 52477880122 passed. Integrated into v3.0.4 by two-parent merge 7b9a22a0135dd8afa044123404c54d745bd5e7a5. On that exact merged SHA, Python CI 52478162138 passed 1,378 tests with 100.00% line and branch coverage; Ruff 52478162083 and H0 52478162299 passed. Earlier formatting failures were corrected forward; history remains intact. main remains unchanged. PR #109 (v3.0.4 → main) was opened for review on 29 December 2026; GitHub reports it clean/mergeable. It remains open and unmerged.


## 83. V3.0.5 promotion and development-branch cleanup — 30 December 2026

| Document ID | Document | Status | Control / next action |
|---|---|---|---|
| V3.0.5-BASELINE-001 | `docs/project-governance/V3.0.5_INTEGRATION_BASELINE_001.md` | PROMOTED TO MAIN | PR #110 is merged at `bd03303c2abb076524491f86f85358f80029f47c`. |
| V3-SCI-HAZ-001 / V3.0.5 geographic provenance | `docs/geography/V3.0.5_GEOGRAPHIC_DATA_SOURCES_AND_IMPORT_PROVENANCE_001.md` | FOLLOW-UP INVESTIGATION TRACKED | Priority-Flood drainage over-connection is tracked by open Issue #111; Priority-Flood remains experimental and is not the V3 default. |

The project owner reports that all V3.0.5 development branches have been deleted. A fresh V3.0.6 integration branch was created from the then-current `main` head `406f225cd92a97e2ecd61bb9cbb4effaf55a76c9`. This records the current project state; no V3.0.5 branch deletion was performed by this work.

## 84. V3.0.6 live storm and water conditions observability — 30 December 2026

| Document ID | Document | Status | Control / next action |
|---|---|---|---|
| V3.0.6-BASELINE-001 | `docs/project-governance/V3.0.6_INTEGRATION_BASELINE_001.md` | PROMOTED TO MAIN | PR #112 merged at `5a38bbd485f08730a1f8484c0d86db15e607f40a`. |
| V3-UI-REQ-001 | `docs/ui/V3_NON_DEVELOPER_SIMULATOR_INTERFACE_EARLY_REQUIREMENTS_001.md` | UI-3 OBSERVABILITY EXTENDED | Runtime-backed storm and water conditions panel added; no new environmental equations or browser-owned state. |
| V3-UI-LIVE-CONTROL-001 | `docs/ui/V3_LIVE_RUNTIME_CONTROL_ADAPTER_001.md` | IMPLEMENTED PROTOTYPE | Panel displays storm lifecycle, movement and available process diagnostics with explicit interval semantics and unavailable handling. |

Task branch `v3.0.6-live-storm-observability` was integrated into `v3.0.6` by genuine two-parent merge `e6cf5f0d37155752235ad03f89fe1a416f426ca1`. PR #112 was subsequently merged into `main` by the project owner at `5a38bbd485f08730a1f8484c0d86db15e607f40a`. The project owner reports that the `v3.0.6` branch has since been deleted. This section supersedes the earlier statement that PR #112 remained open and unmerged. No source history was rewritten.

## 85. V3.0.7 storm spatial and temporal validation — 30 December 2026

| Document ID | Document | Status | Control / next action |
|---|---|---|---|
| V3.0.7-BASELINE-001 | `docs/project-governance/V3.0.7_INTEGRATION_BASELINE_001.md` | ACTIVE INTEGRATION BASELINE | V3.0.7 starts from main at PR #112 merge commit `5a38bbd485f08730a1f8484c0d86db15e607f40a`. |
| V3-STORM-VALIDATION-001 | `docs/geography/V3_STORM_SPATIAL_TEMPORAL_VALIDATION_001.md` | IMPLEMENTED TEST INCREMENT | Synthetic invariants cover directional tracks, radial rainfall, intensity scaling, movement, translation and zero-intensity forcing; no meteorological validity claim. |
| V3-GEO-ENV-SCENARIO-001 | `docs/geography/V3_FIRST_INTEGRATED_GEOGRAPHY_ENVIRONMENT_SCENARIO_IMPLEMENTATION_PLAN_001.md` | ACTIVE IMPLEMENTATION PLAN UPDATED | Section 21 records the storm validation matrix and the next coupled terrain/environment validation gate. |

Task branch `v3.0.7-storm-spatial-validation` was integrated into `v3.0.7` by genuine two-parent merge `36b3d2339c963183ba2a4e17feb680bf965510d2` (first parent `5a38bbd485f08730a1f8484c0d86db15e607f40a`, second parent `26520d7e327117bb4f7e78dee89480e6d4ed8e8f`). Task code commit `5478c1928b27ebc984364ef22fda0eebe9ed763d` passed Python CI `52592438093` with 1,495 tests, compileall and 100.00% configured line/branch coverage; Python Code Quality `52592438011` passed Ruff lint and formatting. An additional finite/non-negative rainfall invariant was committed on integration as `5f959c9972725c2d84a52b54a8fc75331b8f10ab`. Python CI `52592764936` completed successfully with 1,496 tests passed, compileall passed, and 100.00% configured line/branch coverage (one non-failing warning); Python Code Quality `52592764981` completed successfully with Ruff lint and formatting passed.

No production equation or runtime process changed. The test increment does not establish meteorological realism, calibration, forecast skill, or terrain-dependent rainfall. The task branch remains present. No PR to `main` has been opened and no branch deletion has been performed by this work.


## 86. V3 environmental hazard-family scope clarification — 30 December 2026

| Document ID | Document | Status | Control / next action |
|---|---|---|---|
| V3-GEO-ENV-SCENARIO-001 | `docs/geography/V3_FIRST_INTEGRATED_GEOGRAPHY_ENVIRONMENT_SCENARIO_IMPLEMENTATION_PLAN_001.md` | SCOPE CLARIFICATION RECORDED | Section 22 distinguishes V3-wide scientific/architectural scope from implemented and committed hazard-family increments. |

The clarification records that tropical cyclones (including typhoons and hurricanes) fall within the storm family, while the current implementation remains simplified moving-centre/radial-rainfall forcing. It identifies floods/river-floodplain response and drought as V3 implementation-line candidates; volcanic activity and tsunamis as V3 hazard-review families; and earthquakes as a relevant geophysical candidate without a committed implementation increment. It explicitly avoids promising a complete physical model for every hazard family within V3. Implementation priority, fidelity and validation gates remain staged decisions. Settlements/social exposure remain deferred pending broader terrain/environment coverage.

The clarification was committed on integration branch `v3.0.7` at `f0a6f4269b0c16c3f706c1f84520ca5c0a90beb8`. It does not alter source code, test results, scheduler behaviour, or the current PR/branch state.


## 87. Multi-scale environmental scope and Toba benchmark — 30 December 2026

| Document ID | Document | Status | Control / next action |
|---|---|---|---|
| V3-SCI-HAZ-001 | docs/scientific/V3_ENVIRONMENTAL_HAZARDS_AND_EXTREME_EVENTS_REVIEW_001.md | SCIENTIFIC SCOPE EXTENDED | Section 8 records multi-scale hazards, long-horizon consequences, uncertainty and the Toba benchmark. |
| V3-GEO-ENV-SCENARIO-001 | docs/geography/V3_FIRST_INTEGRATED_GEOGRAPHY_ENVIRONMENT_SCENARIO_IMPLEMENTATION_PLAN_001.md | CROSS-VERSION DIRECTION RECORDED | Section 23 records multi-scale and multi-rate simulation, coupled environmental/social causal chains and staged delivery. |

The discussion establishes that the scientific programme should encompass the full range of environmental and geophysical processes and the spatial/temporal scales at which they operate. A Toba-scale supereruption is a candidate architectural benchmark, not a V3 release commitment and not a presupposition of global catastrophe or human bottleneck. The term “V7” was mentioned as a possible longer-horizon programme label; no version boundary was inferred or approved by this documentation update. The current V3 vertical slice remains staged and narrower.

These documentation-only changes were committed on v3.0.7; no source code or tests were changed.

## 88. Tambora 1815 benchmark correction and multi-scale implications — 30 December 2026

The previous section 87 recorded a Lake Toba benchmark because the example was initially misunderstood. The project owner clarified that the intended example was Mount Tambora's 1815 eruption. References in the V3 environmental hazards review and integrated geography/environment implementation plan have been corrected accordingly. Section 87's description of multi-scale scope remains applicable, but its illustrative benchmark is now Tambora 1815.

Tambora is selected as a historically documented, multi-scale volcanic/climate/social benchmark. It offers evidence from documentary records, early instrumental observations, climate reconstructions, proxies and modelling, while retaining important uncertainty and regional heterogeneity. The intended process chain spans local eruption impacts, atmospheric aerosol transport, climate variability, hydrological/ecological responses, agriculture and resources, and differentiated social consequences. This is an architectural/scientific benchmark, not a commitment to implement a comprehensive global climate model in the current V3 vertical slice.

The user's reference to V7 was also corrected: it was a typo for V3. No V7 programme or release target is established by this discussion. The intended scope is V3 scientific consideration of these environmental processes and scales, with implementation staged according to evidence, architecture and validation readiness.

Documentation-only update on v3.0.7; no source code or tests changed. No PR opened, no merge to main, and no branch deleted.


## 89. Python package architecture decision — 30 December 2026

| Document ID | Document | Status | Control / next action |
|---|---|---|---|
| V3-PY-PKG-001 | `docs/architecture/V3_PYTHON_PACKAGE_ARCHITECTURE_AND_MIGRATION_001.md` | APPROVED DIRECTION; MIGRATION NOT STARTED | Establish a responsibility/dependency inventory and refine the package map before moving source modules. |
| V3.0.7-BASELINE-001 | `docs/project-governance/V3.0.7_INTEGRATION_BASELINE_001.md` | BASELINE UPDATED | Records the package decision and confirms that no source files were moved by the decision record. |

The project owner approved reorganising the growing Python source from a flat module layout into a logically structured `social_dynamics_simulation` package, sooner rather than later. The initial target structure is deliberately provisional until the current modules, dependencies, import surfaces, packaging configuration and test discovery are audited. Migration is to proceed in coherent, behaviour-preserving stages with full verification against exact integration commits. No history rewrite, source relocation, or production-code change is authorised or claimed by this documentation-only increment.


## 90. Python source inventory and dependency audit — 30 December 2026

| Document ID | Document | Status | Control / next action |
|---|---|---|---|
| V3-PY-PKG-AUDIT-001 | `docs/architecture/V3_PYTHON_SOURCE_MODULE_INVENTORY_AND_DEPENDENCY_AUDIT_001.md` | INITIAL INVENTORY COMPLETE; DEEPER AUDIT IN PROGRESS | Complete dynamic-import, public API, side-effect, dependency-boundary and packaging review before source relocation. |
| V3-PY-PKG-001 | `docs/architecture/V3_PYTHON_PACKAGE_ARCHITECTURE_AND_MIGRATION_001.md` | APPROVED DIRECTION; REFINED BY AUDIT | Refine package map with legacy V2, observability/process contracts and application composition boundaries. |

The audit examined the 77 source modules, 91 Python test modules, examples, benchmarks, dependency declarations and relevant CI workflows at baseline SHA `31ede18e4de5eda9510b089f5aead705d658efb5`. It identifies direct import dependencies and workflow path/coverage/allow-list coupling. It is explicitly a first-pass static audit and does not claim dynamic-import completeness or absence of runtime cycles. No source files were moved.


## 91. Dynamic loading and frozen V2 compatibility findings — 30 December 2026

V3-PY-PKG-AUDIT-001 was extended to record path-based V2 model loading and existing top-level public import names used by V2 API tests and benchmarks. V3-PY-PKG-001 now requires treating the V2 model and experiment runners as a coherent migration unit, preserving the V2 model implementation/behaviour and maintaining thin tested top-level compatibility facades if the canonical implementations move into `legacy/v2`. This is an explicit frozen-V2 compatibility exception, not permission for duplicate implementations.

| Document ID | Document | Status |
|---|---|---|
| V3-PY-PKG-AUDIT-001 | `docs/architecture/V3_PYTHON_SOURCE_MODULE_INVENTORY_AND_DEPENDENCY_AUDIT_001.md` | Version 0.2 — dynamic loading and V2 import findings added |
| V3-PY-PKG-001 | `docs/architecture/V3_PYTHON_PACKAGE_ARCHITECTURE_AND_MIGRATION_001.md` | Updated compatibility rule and acceptance criteria |


## 92. Python test import inventory and baseline verification — 30 December 2026

V3-PY-PKG-AUDIT-001 version 0.3 now records direct imports from all 91 Python test modules and pre-migration CI evidence. Python CI run 52610561098 passed 1,496 tests with one non-failing warning and 100.00% configured line/branch coverage; Python Code Quality run 52610561116 passed Ruff lint and formatting; V3 Collective Action H0 run 52611876159 passed its H0 test, lint, benchmark and compile steps. These results apply to the existing flat source tree and do not represent package-migration verification.


## 93. Confirmed Python core contract extraction targets — 30 December 2026

V3-PY-PKG-AUDIT-001 version 0.4 records two dependency inversions confirmed by direct type inspection: the scheduler-neutral process context currently aliased by `fixed_step_abm.StepContext` should be canonically owned by `core/process_contracts`; shared `EventObservation` and `ProcessObservation` records currently housed in `ui_observation_contracts` should be canonically owned by `core/observability`. Preserve compatibility re-exports and test dataclass, JSON and schema behaviour during migration.


## 94. First Python package source migration increment — 30 December 2026

V3-PY-PKG-AUDIT-001 and V3-PY-PKG-001 now record the first source migration increment on `v3.0.7-python-package-architecture`: package root/core foundations; canonical scheduler-neutral process contracts in `core/process_contracts`; compatibility re-exports from `portable_scheduler_contracts`; dedicated contract tests; and Ruff workflow coverage for nested package files. Automated verification is pending and is not represented as passed. The broader dependency, dynamic import, side-effect, packaging and API audit continues.


## 95. Python package contract extraction and dependency inversion — 30 December 2026

The package-architecture task branch now contains the `social_dynamics_simulation` package root and `core` foundation, with canonical process contracts in `core/process_contracts` and shared event/process observations in `core/observability`. Compatibility exports remain in the existing flat modules; environmental/river processes and observation history now import the canonical core contracts directly. The branch currently contains 77 remaining flat source modules, four package Python files and 93 test modules.

Python CI run 52615060396 on `94962f8e020112972d5d991e8098a27172f87f4d` passed 1,508 tests, compileall and 100.00% configured line/branch coverage (one non-failing warning); Python Code Quality run 52615060434 passed Ruff lint and formatting. The later direct-import cleanup is subject to its own exact-SHA verification. V3-PY-PKG-AUDIT-001 is version 0.5 and V3-PY-PKG-001 is version 0.2. The task branch remains separate; no PR or merge to integration/main has occurred.


## 96. Canonical Python package migration implemented — 30 December 2026

V3-PY-PKG-001 version 0.3 and V3-PY-PKG-AUDIT-001 version 0.6 now record the broad source relocation on `v3.0.7-python-package-architecture`. The package tree contains 77 canonical Python modules and 33 package initialisers; 77 original top-level paths remain as compatibility facades/re-exports; 112 Python test modules are present. V2.0.4 model and experiment modules are grouped under `legacy/v2` with tested top-level compatibility facades. Examples and benchmarks have been updated to canonical imports where applicable.

The task branch remains separate. Python Code Quality passed on `3afe85f387476c0677e3049ddecfa271b7fb8ac3`; Python CI was still in progress on that SHA. Scheduler comparative benchmark CI passed on `e9f9d420a249b9d0b73ed46614de5ca78b1f7302`; V3 Python Prototype CI passed on an earlier candidate. No all-gates/single-SHA verification claim is made. Implementation-local packaging metadata and editable-install verification remain open pending a decision. No PR or merge to integration/main has occurred. The documentation records the three water-process moves that did not receive distinct rename commits; no Git history rewriting will be used.


## 97. Python package architecture integration review — 30 December 2026

| Document ID | Document | Status | Control / next action |
|---|---|---|---|
| V3-PY-PKG-001 | `docs/architecture/V3_PYTHON_PACKAGE_ARCHITECTURE_AND_MIGRATION_001.md` | MERGED INTO v3.0.7 BY PR #113 | Review the full accumulated change against `v3.0.7`; preserve Git history; complete current-head CI and review before integration. |
| V3-PY-PKG-AUDIT-001 | `docs/architecture/V3_PYTHON_SOURCE_MODULE_INVENTORY_AND_DEPENDENCY_AUDIT_001.md` | PACKAGE / STATIC V3-V2 BOUNDARY EVIDENCE RECORDED | Retain the distinction between static source-import verification and broader runtime-coupling assurance; complete outstanding optional-dependency and deferred licensing checks. |
| V3.0.7-BASELINE-001 | `docs/project-governance/V3.0.7_INTEGRATION_BASELINE_001.md` | MIGRATION MERGED VIA PR #113 | Target branch and review state recorded. |

The owner confirmed `v3.0.7` as the integration target. PR [#113](https://github.com/andy-sizer/social_dynamics_simulation/pull/113) is open from `v3.0.7-python-package-architecture`; comparison shows 293 commits ahead and zero behind. It contains 260 changed files and the complete accumulated branch history. It is not merged. Python CI and Code Quality passed on code SHA `dbfa18a`; the branch head subsequently advanced to `ad25a16` with documentation-only commits. Current-head PR checks remain to be confirmed. No history rewrite or merge has occurred.



## 98. Canonical-only Python package migration and final audit status — 30 December 2026

| Document ID | Document | Current status | Control / next action |
|---|---|---|---|
| V3-PY-PKG-001 | `docs/architecture/V3_PYTHON_PACKAGE_ARCHITECTURE_AND_MIGRATION_001.md` | Canonical-only package surface implemented; final audit in progress | Historical compatibility-facade statements are superseded by section 25. Complete final source/test/documentation review and exact-head CI before review. |
| V3-PY-PKG-AUDIT-001 | `docs/architecture/V3_PYTHON_SOURCE_MODULE_INVENTORY_AND_DEPENDENCY_AUDIT_001.md` | 27 workflow files audited; canonical paths corrected | Complete changed-file stale-reference and behavioural coverage review; verify wheel/sdist archive checks and required workflows. |
| V3.0.7-BASELINE-001 | `docs/project-governance/V3.0.7_INTEGRATION_BASELINE_001.md` | PR #113 merged into v3.0.7 at 4aa5497; readiness correction superseded | PR was opened prematurely. Do not treat as review-ready until all gates pass on the same exact head. |

The canonical-only decision removes all 77 historical top-level source modules and their packaging declaration while preserving frozen V2 implementation under `social_dynamics_simulation.legacy.v2`. The current source tree has 110 Python files under `src`, no top-level source modules and 95 test modules. All 27 workflow YAML files have been checked for missing source paths and embedded imports from the removed top-level namespace; identified references have been corrected. Ruff targets were deduplicated and the negative canonical-only import test added. Wheel and sdist content assertions are now in Python CI.

PR #113 was created before the final cleanup audit was completed; this was premature. The PR was subsequently merged into v3.0.7 at 4aa5497e3bc2a978b58acb8765f8c1e923f81e19. Its 18 applicable merge-head check runs completed successfully. The earlier premature-PR warning is retained as a historical process note; the PR is no longer open.



## 99. Full-file import audit and exact-head verification status — 30 December 2026

The package migration's full-file audit has now inspected all 110 canonical package source files and all 100 changed Python test/example/benchmark/experiment files. Stale flat-module imports found in V3 configuration, scheduler scenarios/adapters, group diagnostics, UI observation contracts, scheduler stress benchmarking and associated tests were corrected. A Scheduler Comparative Benchmark CI collection failure caused by stale `engine_hybrid` imports was traced to the scheduler scenario harness and corrected. The V2.0.6 study's canonical model path and affected workflow coverage/compile targets were also corrected. Duplicate scheduler workflow targets were removed.

The final package-migration merge head is `4aa5497e3bc2a978b58acb8765f8c1e923f81e19`. All 18 applicable check runs on that exact merge head completed successfully, including Python CI and Python Code Quality. PR #113 is merged into v3.0.7. The subsequent storm work is recorded in the newer V3-STORM-VALIDATION-001 and V3-SCI-IMERG-001 records.


## 100. Haiyan IMERG observation validation record — 30 December 2026

| Document ID | Document | Status | Control / next action |
|---|---|---|---|
| V3-SCI-IMERG-001 | `docs/geography/V3_HAIYAN_IMERG_GRANULE_VALIDATION_001.md` | Actual NASA GPM IMERG V07B granule inspected; source checksum and storm-centred statistics recorded | Use as observation-ingestion evidence only; complete geographic remapping and matched model comparison before claiming empirical rainfall validation. |
| V3-STORM-VALIDATION-001 | `docs/geography/V3_STORM_SPATIAL_TEMPORAL_VALIDATION_001.md` | Storm coupling, cyclone parser and IMERG adapter status reconciled with actual granule evidence | Retain synthetic invariants separately from empirical observations; direct NOAA CSV ingestion remains outstanding. |

The real IMERG source file is user-supplied and is not copied into the repository. The source checksum is recorded in V3-SCI-IMERG-001. Python CI and Code Quality passed on the unchanged source/test candidate recorded there; the observation report and status-register updates are documentation-only.


## 101. V3.0.8 integration branch established — 30 December 2026

PR [#114](https://github.com/andy-sizer/social_dynamics_simulation/pull/114), integrating V3.0.7 into `main`, was merged by the repository owner. GitHub records merge commit `0621ac1ef2e71d60c081e20d086a43220c0e6e4a`; the `main` branch points to that commit.

A new `v3.0.8` integration branch was created from `main` at that exact commit. The branch head was verified to equal `main` at creation. This establishes the clean integration starting point for the next V3 increment; it does not imply that V3.0.8 is a release or that any new implementation work has begun.

The V3.0.7 engineering increment, including the storm-related work and NASA IMERG observation-ingestion evidence, is now part of `main` through PR #114. The remaining empirical validation boundaries recorded in section 100 remain open scientific work. Future development should proceed on task branches and be integrated into `v3.0.8`, with an integration-to-`main` PR only when the accumulated increment is verified and review-ready.


## 102. V3.0.8 proposed work programme — 30 December 2026

This section records the proposed engineering/scientific work programme for the new integration increment. It is a planning baseline, not evidence that implementation has begun or that every item is authorised as a production model change. Existing confirmed decisions, scientific boundaries and acceptance criteria continue to govern each task.

### Priority 1 — storm and Haiyan empirical validation

1. **Complete direct IBTrACS ingestion.** Obtain a direct NOAA/NCEI IBTrACS v04r01 source or explicitly bounded Haiyan subset; record source URL, retrieval metadata and checksum; parse the complete selected best-track series; retain agency and track-type separation, source coordinates, timestamps, wind averaging periods and missing values; compare parser output with the source records.
2. **Geographically register the IMERG observation.** Define the target SDS terrain-grid geographic transform and coordinate reference system; document and implement remapping from the IMERG 0.1-degree grid. Compare nearest-cell and area-weighted methods at the actual target resolution; retain source quality/error fields and no-data semantics.
3. **Run a matched Haiyan comparison.** Align UTC observation bounds with integer model ticks and their duration; run a documented model configuration; retain observed and simulated rainfall as separate fields; compare spatial and temporal patterns and report uncertainty/quality limitations. Do not tune against or claim reproduction from a single high-rainfall pixel.
4. **Improve storm structure only where evidence supports it.** Assess the limitations of the current radial rainfall field and investigate asymmetric/track-relative rainfall structure against the observed record. Keep any candidate model separate until tests and evidence support it.
5. **Keep coastal hazards bounded.** Wind-field, storm surge, waves, bathymetry and compound coastal flooding are not silently included in the current storm validation. Scope them separately before implementation.

Acceptance boundary: empirical rainfall validation is not complete until a geographically registered observation and a matched model run have been compared with documented temporal alignment and uncertainty. Synthetic invariants remain a separate evidence class.

### Priority 2 — terrain, drainage and hydrology

1. **Resolve open issue #111 — Priority-Flood drainage over-connection.** Diagnose the contributing-area/channel-candidate expansion under bounded filling; isolate depression filling, flat routing, outlet placement, no-data boundaries and D8 tie-breaking.
2. **Use controlled synthetic terrain first.** Add or extend known-drainage cases to test pits, flats, enclosed basins, multiple outlets, boundaries and nodata. Preserve raw D8 and current bounded/unbounded Priority-Flood results as reproducible baselines.
3. **Compare conditioning alternatives.** Evaluate carefully specified breaching or hybrid conditioning against the same diagnostics; compare topology, directed links, basin partitioning and outlet assignment, not nearest-cell proximity alone.
4. **Test resolution and terrain sensitivity where feasible.** Keep Copernicus GLO-30 DSM limitations explicit; do not interpret derived drainage as observed ground-truth hydrology.
5. **Do not promote Priority-Flood to the V3 default or select a fill-depth default** from the current evidence. Any default change requires separate scientific justification and review.

### Priority 3 — integrated geography and environmental forcing

1. Continue the implementation-level integration of geography and environmental systems into the simulator's common spatial representation, supporting both imported and procedural terrain through the same representation.
2. Ensure the physical environment distinguishes geography/spatial structure, meteorology/weather, climate variability, ecology/biological systems, and resource distribution, accessibility and regeneration.
3. Extend terrain-linked environmental processes only where the spatial and temporal contracts are explicit and tested. Storm rainfall, runoff, rivers and floodplains should use the same registered terrain/grid semantics.
4. Establish the interfaces needed to represent and propagate rare consequential hazards, including typhoons, floods, tsunamis and volcanic events, while separating physical event occurrence/propagation from exposure, vulnerability, social response and recovery.
5. Do not imply that hazard frequencies, magnitudes, calibrated inundation or compound coastal processes are already approved or validated. These require explicit evidence and model contracts.

### Priority 4 — scientific foundations and verification (deferred to V4)

The user has explicitly deferred this entire workstream to V4. It is **out of scope for V3.0.8** and must not be treated as an active V3.0.8 task. The scientific questions listed here remain research context only; no V3.0.8 implementation, design expansion or verification activity is authorised by this programme.

The general engineering controls that apply to all V3.0.8 work remain in force: preserve package boundaries and optional-dependency isolation; run repository-pinned Ruff lint and format checks on changed Python files before commits; use GitHub Actions for broader exact-head verification; keep V1/V2 frozen; preserve Git history; avoid redundant PRs and CI dispatches; and integrate task branches into `v3.0.8` only after independent verification.

### Planning status

The only explicitly open GitHub issue located for this programme is [#111, Priority-Flood drainage over-connection](https://github.com/andy-sizer/social_dynamics_simulation/issues/111). The remaining items above are carried-forward work identified in the storm validation, Haiyan observation and scientific/environmental scoping records; they are not represented as pre-existing GitHub issues or as completed tasks. No new feature-tracking issues are created by this planning record.


## 103. V3.0.8 scope confirmation — 30 December 2026

The user confirmed that the scientific foundations and verification workstream previously listed as Priority 4 in section 102 is deferred to V4. It is excluded from V3.0.8 scope. V3.0.8 continues with the three remaining workstreams only: (1) storm/Haiyan empirical validation; (2) terrain, drainage and hydrology, including issue #111; and (3) integrated geography and environmental forcing. General engineering quality controls remain applicable to all three. No V4 scientific-foundations work is to be pulled into V3.0.8 under the heading of verification.



## 104. V3.0.8 drainage investigation commenced — 30 December 2026

The user confirmed that scientific foundations and verification are deferred to V4; the V3.0.8 programme is limited to storm/Haiyan empirical validation, terrain/drainage/hydrology, and integrated geography/environmental forcing. A separate task branch, `v3.0.8-drainage-investigation`, was created from the current V3.0.8 integration branch. Its initial investigation note is `docs/geography/V3_PRIORITY_FLOOD_OVER_CONNECTION_INVESTIGATION_001.md` (V3-SCI-PF-INV-001 v0.1).

Initial source inspection identified a plausible mechanism in `priority_flood_condition_d8`: after fill-depth-limited propagation stops, the remaining 8-connected valid component is seeded from one lowest cell and routed using a parent tree. This may merge multiple internal minima into one basin where the component was isolated by the fill cap rather than by no-data. This is a hypothesis, not a demonstrated cause of the regional results. Existing tests cover a single blocked pit/floor but not multiple minima within one depth-limited remainder.

No production source was changed, no algorithm/default was altered, no tests were run, and no GitHub Actions workflow was dispatched in this initial investigation increment. Next step is controlled synthetic graph diagnostics before proposing a routing change. The storm/Haiyan and integrated geography workstreams remain open and are not represented as completed.



## 105. V3.0.8 storm/Haiyan source ingestion work commenced — 30 December 2026

A separate task branch, `v3.0.8-storm-haiyan-validation`, has been created from the current integration baseline. New controlled note `docs/geography/V3_HAIYAN_DIRECT_IBTRACS_INGESTION_PLAN_001.md` (V3-SCI-IBTRACS-001 v0.1) records the official NOAA/NCEI v04r01 CSV directory, the Western Pacific basin file appropriate for Haiyan, the published file size/date, the current parser contract, and the required source checksum, storm-only extraction and row-level comparison procedure. The official WP CSV is approximately 115 MB; direct retrieval attempts in this environment failed. No checksum, full-track parse or empirical parser validation is claimed. Next step is a single manually dispatched GitHub Actions ingestion workflow, subject to checking the current job queue first.

## 106. V3.0.8 common geography/environment runtime gap identified — 30 December 2026

A separate task branch, `v3.0.8-geography-environment-integration`, has been created from the current integration baseline. New controlled note `docs/geography/V3.0.8_GEOGRAPHY_ENVIRONMENT_RUNTIME_GAP_ANALYSIS_001.md` (V3-GEO-ENV-GAP-001 v0.1) records that the canonical `World` representation, procedural demo-world builders and optional GeoTIFF-to-`GridSpec` importer already exist. The missing integration is a general runtime entry point for a supplied `World`: the current facade creates only fixed demo scenarios, and the river/floodplain configuration uses hard-coded demo cell locations and schedules. The next implementation increment is an explicit-world runtime creation path with declared storm/environment configuration and optional validated river topology. No production source changes or tests are claimed in this gap-analysis increment.



## 107. V3.0.8 task-branch publication checkpoint — 30 December 2026

The three task branches and their initial documentation commits are:

| Workstream | Branch | Initial documentation commit | Controlled note |
|---|---|---|---|
| Terrain/drainage/hydrology | `v3.0.8-drainage-investigation` | `8d9963630ea8685fa9e5ed87506969e07d4ed821` | V3-SCI-PF-INV-001 v0.1 |
| Storm/Haiyan validation | `v3.0.8-storm-haiyan-validation` | `b43b79555a61062cb4f0431011d97b41bde93386` | V3-SCI-IBTRACS-001 v0.1 |
| Geography/environment integration | `v3.0.8-geography-environment-integration` | `c0e046fc02d09efcde809a295385d91b0954afa2` | V3-GEO-ENV-GAP-001 v0.1 |

These are separate task branches; they have not been merged into `v3.0.8`, and no PRs have been opened. The integration register itself was updated at commit `c0be8555a5caa7d40c96e9067079ff6ad105d125`. All three workstreams are active, but this checkpoint contains documentation/source inspection only: no production Python implementation changes, no local tests and no GitHub Actions runs. The next work must move from gap identification into targeted code/tests and independent verification. Before the drainage task branch is prepared for integration, merge the later integration-register commit through a transparent merge commit rather than rewriting branch history.



## 108. Direct Haiyan IBTrACS validation harness added — 30 December 2026

The storm task branch `v3.0.8-storm-haiyan-validation` now includes `implementations/python/scripts/validate_haiyan_ibtracs_source.py` and the manual-only workflow `.github/workflows/v3-haiyan-ibtracs-ingestion.yml`. The workflow downloads the official NOAA/NCEI Western Pacific v04r01 CSV, extracts SID `2013306N07162` while preserving the two CSV header rows, parses USA and WMO tracks separately, performs row-level comparisons for coordinates and available intensity/pressure/radius values after unit conversion, and retains a compact source-provenance report and storm-only subset as an artifact. It is intentionally not part of automatic CI because the source file is approximately 115 MB. The workflow has not yet been dispatched; no parser result is claimed. One V3 Collective Action H0 job was in progress at the time of the queue check, so dispatch is deferred until it completes and the job queue is checked again.



## 109. Haiyan ingestion code and initial CI checkpoint — 30 December 2026

On `v3.0.8-storm-haiyan-validation`, the source comparison script was committed at `455ae53d4e35f2c48c48335f40e47c64e67a757e`, the manual ingestion workflow at `db835f1f0cd5f3f68590cc306f15936b9e20b330`, and the updated ingestion procedure note at `079d09cb0b33ec1d3d87f532a28a07306e9bf693`. Read-back verification confirmed the script, workflow and note exist on the task branch. Python CI was automatically triggered by the script push and is currently in progress as run [52729437529](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52729437529) on exact source SHA `455ae53d4e35f2c48c48335f40e47c64e67a757e`; dependency installation is still running. The separate manual NOAA ingestion workflow has not been dispatched. Do not report code verification or parser success until the relevant checks complete.



## 110. V3.0.8 workstream execution checkpoint — 30 December 2026

The V3.0.8 scope remains limited to storm/Haiyan empirical validation, terrain/drainage/hydrology, and integrated geography/environmental forcing. The user explicitly deferred scientific foundations and verification to V4; that workstream is excluded from V3.0.8.

### Terrain/drainage implementation

The task branch `v3.0.8-drainage-investigation` reproduced the suspected bounded Priority-Flood sink-merging defect using a synthetic 7×7 raster: two distinct local minima connected by a passable saddle were reduced to one reported depth-limited root. The red regression run reported 1,586 passed and one expected new regression failure. The implementation was corrected to seed one root per connected equal-height local-minimum plateau in a depth-limited remainder, while preserving the existing single-root treatment for genuinely closed no-data-separated components. Exact source commit `fec335ef20e2e0b64d7a0d3b91c70cd8c4e7969d` passed repository-pinned Ruff lint/format and full Python CI (**1,587 passed**, including package build/install, compile and V2.0.6 smoke checks). The correction is verified against synthetic tests only; it is not yet approved as a V3 default and issue #111 remains open pending regional comparison.

The existing expanded Copernicus/HydroRIVERS workflow has been enabled for the drainage task branch and is running as [Actions run 52733831763](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52733831763), triggered by commit `ce97b48712b5a77d300e93df9117d167d31f5b18`. Download of the available nine-tile Copernicus window and HydroRIVERS Asia archive has succeeded; the 660×660 500 m comparison step is still in progress. The workflow compares raw D8, unbounded Priority-Flood and bounded 25/50/100/250 m variants. No regional outcome is yet claimed.

### Storm/Haiyan validation

The task branch `v3.0.8-storm-haiyan-validation` contains the direct NOAA/NCEI IBTrACS source comparison script and a manual-only workflow. The script commit `455ae53d4e35f2c48c48335f40e47c64e67a757e` passed full Python CI. The large official Western Pacific CSV download and row-by-row USA/WMO comparison have not been executed. The connected GitHub toolset available in this session exposes workflow-run inspection but no workflow-dispatch operation; this is the current execution limitation. A push-triggered one-off run may be enabled on the storm task branch after the regional drainage workflow completes, to preserve serial Actions usage.

### Integrated geography/environment forcing

The task branch `v3.0.8-geography-environment-integration` contains the initial gap analysis only. The canonical `World` model, procedural builders and GeoTIFF importer already exist; the outstanding gap is a general runtime creation path for an arbitrary supplied world, with explicit storm/environment configuration and checkpoint-safe reconstruction. No production source implementation has yet been committed on this branch.

### Integration status

The three task branches remain separate; no PRs have been opened and no task branch has been merged into `v3.0.8`. The drainage branch is ahead of and behind the integration branch because integration-register commits were made after its branch point; preserve this divergence and use a transparent merge/PR rather than rewriting history. No V3.0.8 default algorithm change is approved. The next actions are to inspect the regional workflow result, then execute the Haiyan source workflow, and implement/test the arbitrary-world runtime path. General Ruff/format and full CI gates remain mandatory for Python changes.



## 111. V3.0.8 unified test architecture and environmental coverage plan — 30 December 2026

The user approved scheduling a unified Python test-driver architecture as the fourth V3.0.8 work item, after the three active workstreams: storm/Haiyan empirical validation; terrain, drainage and hydrology; and integrated geography/environmental forcing. This is an approved engineering-plan decision, not an implementation claim.

The test architecture is to provide one explicit top-level Python driver (proposed location: `tools/run_tests.py`) that registers all current test suites through explicit suite-registration functions and invokes pytest once with the combined selection. Suite-registration functions contribute test paths/arguments; they must not independently call `pytest.main()` repeatedly in the same process. The default command must run all registered suites, with optional targeted-suite and listing modes where useful. Normal pytest tests and direct pytest invocation remain supported. The driver must propagate collection/test failures as a non-zero exit status and clearly report which registered suites are included.

Ruff lint and format remain separate repository-pinned quality gates, run on changed Python files before commits. Mypy is not included as a mandatory gate unless and until its scope and configuration are separately agreed. GitHub Actions should use the same central driver for the full functional/regression test run, while retaining distinct quality-check stages where appropriate.

After the four work items are complete, V3.0.8 will extend environmental/weather-event feature coverage, initially including tornadoes, earthquakes and drought, followed by other justified event types. Each new feature must register its tests in the central driver. This plan does not itself approve particular physical hazard models, event-frequency assumptions, calibration claims or scientific foundations; those require their own scoped design and evidence. Scientific foundations and verification remain deferred to V4.

Status: approved for scheduling; not yet implemented. No test-driver source, test-suite migration, workflow change, or feature implementation is claimed in this entry.


## 112. Regional drainage comparison and Haiyan workflow execution checkpoint — 30 December 2026

The expanded regional Copernicus/HydroRIVERS workflow completed successfully as Actions run [52733831763](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52733831763) on `v3.0.8-drainage-investigation` at `ce97b48712b5a77d300e93df9117d167d31f5b18`. Six Copernicus GLO-30 tiles were available from the requested 3×3 window; three nominal tiles were unavailable. The report artifact was retained. Across the report's analysis windows, raw D8 maximum contributing area was 130.25 km², bounded Priority-Flood maxima were 45,920.75–57,684.25 km², and unbounded Priority-Flood reached 62,365.25 km². Candidate counts remained highly method/window dependent and exceeded 150,000 in some conditioned report strata. The run confirms that bounded filling does not eliminate the regional network-expansion warning. It does not establish hydrological accuracy or identify a single cause; HydroRIVERS is derived reference data and Copernicus GLO-30 is a DSM. Issue #111 remains open; no Priority-Flood default or fill-depth choice is approved. The drainage investigation note now records the result and limitations.

The previously queued V3 Collective Action H0 job (Actions run [52734071223](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52734071223)) also completed successfully. These two completed runs were checked before attempting the large Haiyan source ingestion.

On `v3.0.8-storm-haiyan-validation`, the NOAA/NCEI IBTrACS ingestion workflow was amended to retain manual dispatch and add a push trigger restricted to that task branch. Trigger change commit: `d402f4a33e28c76a92addb9934e2e7ab9bb3b37c`; the procedure note was updated at `7d42187986730e12ece181c6d4a89294589bcfd7`. The commit-associated workflow-run query returned no run for either commit at the time of this checkpoint. Therefore the official CSV download, checksum, Haiyan subset extraction and row-by-row parser comparison remain unexecuted and unverified. Do not claim empirical ingestion success; investigate the missing trigger/run before making another workflow change or submitting another push.

The unified test-driver architecture remains scheduled as V3.0.8 work item four, after storm/Haiyan, drainage/hydrology and geography/environment integration. It is approved for scheduling but not implemented. Environmental/weather coverage expansion (including tornadoes, earthquakes and drought) follows the test-driver work. Scientific foundations and verification remain deferred to V4.


## 113. V3.0.8 — Haiyan source ingestion verified; IMERG remapping prototype independently tested (30 December 2026)

**Status:** NOAA IBTrACS source ingestion is complete and integrated into `v3.0.8`. IMERG nearest-cell and polygon-overlap area-weighted remapping are implemented and pass independent Python CI and Ruff quality checks on the task branch. Matched storm-model comparison and asymmetric-rainfall implementation remain open.

### 113.1 NOAA/NCEI IBTrACS direct ingestion

The completed task branch `v3.0.8-storm-haiyan-validation` (head `7d42187986730e12ece181c6d4a89294589bcfd7`) was integrated into `v3.0.8` by merge commit `e0f52966b98ccfbdfd8791ba9a76cda0200ed3f9`. The merge preserves the integration and task-branch histories as separate parents.

The controlled GitHub Actions ingestion run [52741205503](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52741205503) completed successfully:

- Official source: NOAA/NCEI IBTrACS v04r01 Western Pacific CSV.
- Source size: 114,745,451 bytes.
- Source SHA-256: `39ab172fed56358977e8c41dcdaf15496a1941efb6c41c11064ecae9a8841571`.
- Haiyan SID: `2013306N07162`.
- Extracted storm subset: 39,951 bytes; SHA-256 `2a1d488ef05d69a8812a953571b19e4fd70092bc4e840bb4749f0c19c6cfe524`.
- The parser compared the USA and WMO series independently: 73 USA observations and 75 WMO observations. Both series contain MAIN track records. Agency-specific positions, winds, pressures, RMW and missing values remain separate; the row-level source comparisons passed.
- Artifact `18237470118` retains the compact Haiyan subset and JSON provenance report for 30 days. The full 115 MB basin CSV is not committed to the repository.

This verifies source ingestion and parser consistency with the selected CSV. It does not establish meteorological accuracy or reproduce the storm in the simulator.

### 113.2 IMERG remapping task branch

The separate task branch `v3.0.8-imerg-terrain-remapping` is at `f7878d67f32e28b7da915a055147e9fe58accfe5`. It adds:
- Explicit nearest-source-cell mapping to a projected model grid.
- Polygon-overlap area-weighted mapping using projected source-cell footprints and a spatial index.
- A separate target-cell coverage fraction, so partial valid coverage is not silently interpreted as zero rainfall.
- A reproducible validation-report script and an end-to-end synthetic-granule smoke test.

On the actual Haiyan IMERG granule, an independent comparison on a 23×23, 10 km UTM 53N engineering grid produced:

| Measure | Nearest source cell | Area weighted |
|---|---:|---:|
| Valid target cells | 484 | 529 |
| Mean interval depth | 2.908 mm | 2.807 mm |
| Maximum interval depth | 26.055 mm | 18.224 mm |

Area-weighted target coverage averaged 0.921: 441 cells had full coverage, 88 partial coverage and none had zero coverage. Across the 484 cells valid under both methods, the absolute-difference MAE was 0.349 mm, RMSE 0.919 mm and maximum difference 9.339 mm.

The comparison is a resampling diagnostic, not a terrain-coupled storm-model validation. The target grid is a projected engineering grid, not an imported DEM. Area-weighted values are means over valid overlap area; no strict rainfall-volume conservation is claimed, and neither method is selected as a universal default.

The task branch passed [Python CI run 52749545598](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52749545598): 1,592 tests passed, with 100% line and branch coverage. [Python Code Quality run 52749545670](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52749545670) also passed.

### 113.3 Remaining V3.0.8 work and sequence

1. Complete the matched Haiyan storm-model versus IMERG comparison on a common grid. The current remapping prototype alone does not complete this validation.
2. Implement asymmetric rainfall. Scientific literature indicates that vertical wind shear is a major control; inner-core rainfall and outer-rainband convection can have different shear-relative maxima. A motion-only universal quadrant bias would therefore be an inadequate scientific assumption. The environmental-shear input source and first implementation scope remain to be decided before that feature is coded.
3. Complete the remaining agreed storm work. Wind-field, storm-surge, wave, bathymetry and compound coastal-flood modelling remain separately scoped rather than silently included in the present rainfall implementation.
4. The unified top-level Python test driver remains scheduled as V3.0.8 work item four, after the remaining storm work. Broader tornado, earthquake, drought and other environmental/weather coverage follows that architecture.

The drainage investigation and geography/environment integration workstreams remain active. No integration-to-main PR is being requested at this checkpoint; the V3.0.8 integration branch remains the working integration target. This section supersedes the earlier checkpoint's statement that direct NOAA ingestion had not yet executed.


## 114. Haiyan workflow trigger diagnosis superseded by successful ingestion (30 December 2026)

This entry corrects the interim diagnosis recorded immediately before the successful Haiyan ingestion run was confirmed. The earlier suggestion that the push trigger had not fired was based on an incomplete workflow-run query and is superseded by the verified evidence in Section 113.

The NOAA/NCEI IBTrACS ingestion workflow did execute successfully on `v3.0.8-storm-haiyan-validation` as Actions run [52741205503](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52741205503), and its retained artifact [18237470118](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52741205503) contains the Haiyan subset and provenance report. Section 113 records the exact source checksum, subset checksum, USA/WMO observation counts and row-level comparison outcome. No change to `main` was required to execute the push-triggered workflow.

The proposal for a separate PR to `main` is withdrawn and remains unnecessary. The successful ingestion result is the controlling record; no further trigger repair is required for this workflow. Subsequent work should proceed with the matched Haiyan storm-model/IMERG comparison and other outstanding V3.0.8 tasks.


## 115. Haiyan IMERG remapping and storm-track motion integration PR — 30 December 2026

The independently tested task branch `v3.0.8-imerg-terrain-remapping` is proposed for integration through PR [#115](https://github.com/andy-sizer/social_dynamics_simulation/pull/115), targeting `v3.0.8` (not `main`). The PR contains 25 commits and 17 changed files. It adds projected-grid IMERG nearest-cell and polygon-overlap area-weighted remapping, explicit valid-coverage reporting and provenance, a reproducible validation script and synthetic end-to-end tests, plus IBTrACS agency-specific storm translation metadata and grid-velocity conversion.

The latest branch head is `ecbe62d7215f208bd576a362acddda696eed0bfb`. Python CI run [52752656068](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52752656068) and Python Code Quality run [52752656130](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52752656130) both completed successfully. The earlier remapping checkpoint also passed 1,592 tests with 100% line and branch coverage (run 52749545598), with its quality workflow passing (run 52749545670). The PR was checked after creation and GitHub reports it mergeable with a clean merge state.

This PR integrates validated remapping and track-motion infrastructure only. It does not claim that the simulator reproduces Haiyan rainfall or that either remapping method is a universal default. The matched terrain-coupled model-versus-IMERG comparison remains outstanding. PR #115 is open and awaits the user's merge approval; no merge has been performed.
