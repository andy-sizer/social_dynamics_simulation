# V3-DOC-007 — Master Decision, Requirements and Document Register

**Project:** Social Dynamics Simulation  
**Document ID:** V3-DOC-007  
**Title:** Master Decision, Requirements and Document-Control Register  
**Version:** 0.44 (initial registry adapter contract recorded)  
**Status:** Controlled working baseline; confirmed decisions are authoritative records, while unverified material is explicitly marked  
**Issue date:** 22 December 2026  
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
8. Before upload, validate identifiers, links, paths, version numbers, and consistency across records.
9. After upload, read the exact Library copies back and compare them with the intended content.
10. Record publication status and verification date here.

## 9. End-of-discussion document-control gate

At the end of each substantive project discussion, perform and report the following:

- identify every new decision, changed requirement, correction, and unresolved question;
- update the decision ledger and affected project documents;
- update this register's document inventory, version, and change history;
- export Markdown masters;
- upload to the correct V3 Library folder;
- read back and verify each uploaded file;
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

The project-wide Git repository architecture is controlled by `PROJ-REPO-001`, recorded in this decision ledger and specified in `docs/architecture/REPOSITORY_ARCHITECTURE.md`. The Git repository is the authoritative home for source code, scientific documentation, decisions, requirements, evidence registers and project records. The ChatGPT Library is a transitional archive during the V2.0.7 migration; it is not an independent writable source of truth.

## 12. Version history

| Version | Date | Change |
|---|---|---|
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


## 16.13 Common scheduler scenario catalogue and trace schema — 23 December 2026

- **Document:** `docs/architecture/V3_0_2_COMMON_SCHEDULER_SCENARIOS_AND_TRACE_SCHEMA_001.md` (V3-ARCH-SCHED-HARNESS-001).
- **Implementation:** `implementations/python/src/scheduler_experiment.py`.
- **Tests:** `implementations/python/tests/test_scheduler_experiment.py`.
- **CI:** `.github/workflows/v3-scheduler-common-harness-ci.yml`.
- **Branch:** `v3.0.2-scheduler-common-scenarios-harness`; draft PR #57 targets `v3.0.1`.
- **Status:** Initial scenario catalogue, capability matrix and trace schema committed; CI pending. Executable adapters and shared workloads remain outstanding.

## 16.14 Public methods and results report — scheduler experiment — 23 December 2026

- **Document:** `docs/architecture/V3_0_2_SCHEDULER_EXPERIMENT_METHODS_AND_RESULTS_001.md` (V3-ARCH-SCHED-REPORT-001).
- **Purpose:** Living external-audience account of the five approaches, experimental method, implementation status, results, limitations and eventual decision rationale.
- **Status:** Updated to record all five initial prototypes and the common harness foundation. Prototypes 1–5 contract CI passed; harness CI pending. No comparative performance results or scheduler-selection decision.
- **Maintenance:** Update as each adapter, scenario and experiment is completed; distinguish planned work, measured results, observations and interpretation.


### Common harness foundation CI result — 23 December 2026

GitHub Actions run `51304183179` passed: lint, 12 contract tests and compilation. This verifies the scenario catalogue and trace schema only; executable adapters and shared workloads remain outstanding.


### S03 first executable adapter — 23 December 2026

Added native adapters for all five prototypes and an exact common observable trace test for same-time ordering. The common harness CI workflow now includes adapter tests. Latest CI run is pending; do not record S03 acceptance until it passes.


### S03 cross-scheduler CI result — 23 December 2026

GitHub Actions run `51305037049` passed: lint, 19 combined harness/adapter tests and compilation. The same-time ordering adapter ran against all five prototype branches and produced the common expected trace. Prototype 1's interval-boundary final time remains explicitly distinct from the other prototypes' final time. No performance comparison has been made.


### S02 irregular-event adapters — 23 December 2026

Added native adapters for Prototypes 2–5 using event times 0.5, 1.75 and 2.0. Prototype 1 is excluded rather than given an artificial polling/quantisation workaround. Combined CI pending; acceptance not yet recorded.


### S02 and S03 combined CI result — 23 December 2026

GitHub Actions run `51305410377` passed: lint, 24 combined catalogue/adapter tests and compilation. S03 passed across all five prototypes; S02 passed across Prototypes 2–5. No performance comparison has been conducted.


### S04 mixed regular/irregular adapters — 23 December 2026

Added a shared workload with regular observations at 0 and 1 and irregular events at 0.5 and 1.5 for Prototypes 2–5. Fixed-step is excluded because event times are off-grid. Combined CI pending; acceptance not yet recorded.


### S04 combined CI result — 23 December 2026

GitHub Actions run `51305974417` passed: lint, 29 combined catalogue/adapter tests and compilation. S03 passed across all five implementations; S02 and S04 passed across Prototypes 2–5. No performance measurements have been taken.


### S05 and S06 adapters — 23 December 2026

Added S05 cancellation/rescheduling adapters for Prototypes 2, 4 and 5, and S06 long-inactive-interval adapters for Prototypes 2–5. Fixed-step and unsupported process cancellation are explicitly excluded. Combined CI pending; acceptance not yet recorded.


### S05 and S06 CI result — 23 December 2026

GitHub Actions run `51306373704` passed: lint, 38 combined catalogue/adapter tests and compilation. S05 passed on Prototypes 2, 4 and 5; S06 passed on Prototypes 2–5. Engine-hybrid CI run `51306336726` also passed after sparse-interval handling was refined.


## 16.17 Additional common scenario adapters — S01 and S07–S09 — 23 December 2026

The common harness branch now includes native adapters and tests for:

- **S01 regular activity:** all five prototypes, with mapping notes preserving differing native semantics and P1's final interval boundary.
- **S07 multiple activity rates:** P2 and P3 only; native same-time ordering differences are preserved in scheduler-specific expected traces.
- **S08 process suspension/event waiting:** P3 only.
- **S09 positive-time advancement/zero-time events:** P5 only.

CI verification for this latest extension is pending. The previously verified S02–S06 harness run `51306373704` passed 38 combined tests. No performance benchmark or final evaluation criteria have been set. Unsupported capabilities remain explicit rather than being emulated by the shared harness.


## 16.18 Expanded scheduler harness verification and integration findings — 23 December 2026

The common scheduler harness branch now has a full expanded-suite result for S01–S09. GitHub Actions run `51308303608` passed Ruff lint, 58 combined catalogue/adapter tests and compilation on commit `05b55561e398b76085132c6e99c51b24995e99a5`. Scenario applicability: S01 and S03 across all five prototypes; S02 and S04 across P2–P5; S05 across P2/P4/P5; S06 across P2–P5; S07 across P2/P3; S08 on P3; S09 on P5.

The PR also triggered two repository-wide workflow failures requiring integration remediation: Python CI run `51308303650` failed during adapter-test collection because the generic test environment does not include prototype source paths; Python Code Quality run `51308303698` failed Ruff formatting on four new scheduler experiment files (the existing lint allow-list passed). Do not treat the overall PR as green until these are corrected and rerun. No performance benchmark, evaluation weights/thresholds, or scheduler selection has been introduced. PRs #52–#57 remain unmerged.


## 16.19 Repository-wide CI integration follow-up — 23 December 2026

The common harness integration issues were addressed. Scheduler adapter/catalogue tests are excluded from the generic V2 Python coverage job because their dedicated workflow checks out the five prototype source trees; the common harness remains responsible for those tests. Python CI run `51310745268` passed 497 tests with 100.00% line and branch coverage for its existing coverage target. Python Code Quality run `51310745267` passed Ruff lint and formatting; the formatted scheduler files were committed as `fba8fb66a1ad6e6c4d8ea0e592660d0a14a68df4`. Common harness run `51310745441` and H0 CI run `51310745370` also passed.

The temporary formatter auto-commit workflow was subsequently removed and strict read-only formatting checks restored in commit `8e115145810be816a80852247814676713e31e87`. GitHub marked subsequent bot-triggered PR workflow runs as `action_required`, so no fresh run on that exact workflow-restoration commit is claimed. The formatted files themselves passed `ruff format --check` in run `51310745267`. PR #57 remains draft/unmerged; no performance benchmark or scheduler-selection decision has been made.


## 16.20 Initial scheduler scenario semantic review — 23 December 2026

- **Document:** `docs/architecture/V3_0_2_SCHEDULER_SCENARIO_SEMANTIC_REVIEW_001.md` (V3-ARCH-SCHED-SEM-REVIEW-001).
- **Scope:** Source-and-test review of the S01–S09 adapters and the five prototype scheduler implementations.
- **Finding:** No correctness defect was identified in the reviewed scenario paths. This is not a general correctness certification; the review records important uncovered cases.
- **Coverage gaps:** Equal-priority/equal-stage tie-breaking, zero-time event chains, split run-horizon continuity, broader multi-rate behaviour, multiple event waiters/pre-triggered events, cancellation at callback lifecycle boundaries, and cross-prototype failure/recovery traces.
- **Candidate scenarios:** S10–S14 are proposed for deliberation only; no additional scenario implementation is approved by this review.
- **Status:** Initial semantic review completed. The next gate is deliberation on whether to add correctness scenarios before performance benchmarking. No scheduler, scorecard, weights, thresholds or winner has been selected.


## 16.21 Fresh full PR CI verification — 23 December 2026

Fresh GitHub Actions checks are all green on current PR #57 head `cf134e1af67a28bafd9a6f1dd43682c7c69b84b2`: common scheduler harness run `51311547728` — 58 passed; H0 contract run `51311547749` — 75 passed (95.35% coverage against its configured threshold); general Python CI run `51311547801` — 497 passed, 100.00% line and branch coverage for the existing V2 target; Python Code Quality run `51311547890` — Ruff lint and strict format check passed. The prior adapter import/test collection failure and scheduler Ruff formatting failure are resolved. The previous `action_required` status is superseded by successful runs on the current head. PR #57 remains draft/unmerged. No scheduler performance comparison or selection has occurred.


## 16.22 S10 and S14 scheduler correctness follow-up — 23 December 2026

Following review of the S01–S09 semantic coverage and the user's explicit approval, two additional correctness scenarios are being implemented before performance benchmarking.

- **S10 — Equal-priority/equal-stage tie-breaking:** all five scheduler prototypes are tested with equal priority/stage values and deliberately reversed registration/insertion order. Native secondary ordering is observed and preserved, not normalised.
- **S14 — Split run-horizon continuity:** all five prototypes are tested using one uninterrupted run to horizon 5 and two adjacent runs [0, 2] then [2, 5]. Observable trace, final time and accumulated state are compared. P5 internal interval segmentation is not compared; accumulated state and discrete-event observations are.
- **Implementation branch:** `v3.0.2-scheduler-s10-s14-ci-refresh`.
- **Pull request:** [#59 — V3.0.2 scheduler correctness scenarios S10 and S14](https://github.com/andy-sizer/social_dynamics_simulation/pull/59), draft and unmerged, targeting `v3.0.1`. PR #58 was closed and superseded.
- **Related documents:** `V3_0_2_SCHEDULER_EXPERIMENT_METHODS_AND_RESULTS_001.md` and `V3_0_2_SCHEDULER_SCENARIO_SEMANTIC_REVIEW_001.md`.

**Verification status at this update:** S10/S14 scenario tests passed in common harness run `51313260714`; H0 contract run `51313260866` and general Python CI run `51313260735` also passed. Code Quality run `51313260731` passed lint but failed strict formatting on three scheduler files. Formatting corrections have since been committed; fresh complete CI is pending. No performance benchmark, scorecard, evaluation weights/thresholds or scheduler winner is authorised by this work.


### 16.23 S10/S14 formatting correction and verification follow-up — 23 December 2026

The first replacement-PR CI on PR #59 found three scheduler files requiring Ruff formatting. The three files have now been updated with formatting-only changes on `v3.0.2-scheduler-s10-s14-ci-refresh`. The initial scenario, H0 and general Python test suites passed; a fresh full CI run is required to close the formatting issue. PR #59 remains draft and unmerged. No performance benchmark or scheduler-selection decision has been made.

### Scheduler evaluation direction — retain and switch among prototypes (23 December 2026)

The user raised the possibility of retaining all five scheduler prototypes and supporting selection at run start and potentially switching during a run, with breakpoint-like pause/inspect/resume controls. Record this as an evaluation consideration for V3.0.2 deliberation, not as an approved implementation requirement or a decision to retain all five. Evaluation should include a descriptive feature/capability assessment alongside empirical results. Mid-run migration would require a scheduler-neutral checkpoint/state-transfer contract and safe switching boundaries; S14 currently verifies split-horizon continuation within one scheduler only. No scoring weights, thresholds, scheduler choice, checkpoint contract or breakpoint implementation is approved. See the scheduler methods/results report and scheduler semantic review.


### 16.24 Scheduler correctness review and descriptive capability comparison — 23 December 2026

A bounded source review of the five prototypes and common scenario adapters S01–S10/S14 is recorded in `V3_0_2_SCHEDULER_SCENARIO_SEMANTIC_REVIEW_001.md`. No correctness defect was identified in the reviewed S10/S14 paths. S10 now includes a repeat-execution assertion; S14 compares uninterrupted and split-horizon traces, final time and accumulated state within each scheduler. These results do not establish checkpoint portability or cross-scheduler migration.

The methods/results report now contains a descriptive feature comparison of the five prototypes across time advancement, regular and irregular activity, ordering, cancellation/rescheduling, multiple rates, suspension/event waiting, sparse intervals, interval integration and run continuation. It is descriptive only: no score, weights, thresholds, performance ranking or retention decision has been made.

CI was fully green on commit `6a0a039e99cfc19252b85535bd068d6cfd89a7c1`. Subsequent S10 repeatability and workflow-cleanup commits have triggered fresh checks; the latest runs are still queued/in progress at this register update. PR #59 remains draft and unmerged. The next authorised sequence is to close the fresh CI verification, then design the pause/checkpoint/resume and cross-scheduler migration experiment before any performance benchmark.

### 16.25 S10 scope confirmation — 23 December 2026

The user confirmed that **S10 remains a scheduler-correctness test**. It is limited to observing and checking deterministic tie-breaking behaviour when activities share a scheduled time and equal priority/stage, including registration/insertion-order effects and repeatability. This does not establish or approve a general rule for simultaneous social decisions or interactions in the scientific model. Those semantics must be considered separately in the design of the relevant social mechanisms. No sequential, randomised, canonical, or collective-resolution policy is selected by S10.

### 16.26 Initial deliberation — simultaneous interaction resolution — 23 December 2026

The user raised whether equal-time, equal-priority simultaneous interactions might admit a limited set of resolution approaches that can be defined a priori. Initial discussion identified a provisional, non-exhaustive taxonomy: (1) independent/commutative actions; (2) sequential resolution; (3) randomised sequencing; (4) collective/batch resolution; (5) explicit rule-based resolution; and (6) deferred or finer-grained temporal resolution. These are not necessarily mutually exclusive, and the appropriate treatment depends on the substantive interaction and what simultaneity means at the model's temporal resolution. Equal scheduler timestamps alone do not establish genuine social simultaneity. This is a discussion aid only: no interaction-resolution framework, default, policy, or implementation has been approved. S10 remains strictly a scheduler-correctness test.


### 16.27 Refined deliberation — dimensions of simultaneous interaction — 23 December 2026

The initial six-item discussion list was refined because it mixed properties, temporal assumptions and resolution mechanisms. The current provisional analytical framework separates:

- **Temporal status:** known order; genuine concurrency at the chosen model resolution; unknown order; or reciprocal processes unfolding over an interval.
- **Dependency:** independent/commutative; dependent but jointly resolvable; order-sensitive; or reciprocal. Commutativity is a property to test, not a resolution mechanism.
- **Resolution mechanism:** deterministic sequential; seeded random sequential; batch/collective; rule/constraint-based; probabilistic joint allocation; or temporal refinement/deferral.

These dimensions can combine. Equal scheduler timestamps do not establish genuine concurrency. Each substantive interaction should eventually be assessed on its own temporal assumptions, dependencies, evidence and plausible resolution mechanisms; no universal rule is presumed.

**Status:** deliberation only. No exhaustive taxonomy, default, scientific rule, architecture, parameterisation or implementation is approved. S10 remains strictly a scheduler-correctness test. The detailed note is recorded in the scheduler methods/results report and semantic review; the decision register records the unresolved status.

### 16.28 Conceptual stress test — simultaneous interaction framework — 23 December 2026

Six contrasting examples were used to test the provisional framework: independent movement; households approaching a resource site; competing claims on a limited resource; reciprocal negotiation; group decision-making; and shared use of a capacity-constrained passage or meeting place.

The framework proved useful as an organising structure, but the test exposed refinements: (1) allow partial ordering rather than forcing a total event sequence; (2) represent overlapping duration-bearing interactions as well as point events; (3) treat dependency as state- and context-dependent; (4) separate execution mechanism from substantive allocation/decision rules; (5) distinguish concurrent individual inputs from a later collective outcome; and (6) keep fairness, efficiency, legitimacy and distributional consequences as evaluation criteria rather than scheduler mechanisms.

**Status:** initial conceptual stress test completed; framework remains provisional and non-exhaustive. The examples are not empirical validation. No universal policy, scientific mechanism, architecture, parameterisation or implementation is approved. S10 remains strictly a scheduler-correctness test. Detailed cases and analysis are recorded in the scheduler methods/results report and semantic review.


## 16.29 Conceptual stress test across organisational levels — 23 December 2026

The provisional simultaneous-interaction framework was examined at three organisational levels and across level boundaries. This was a conceptual examination, not empirical validation or implementation approval.

**Individual level:** Two individuals approach a scarce resource. Temporal status may be ordered, genuinely concurrent at model resolution, or unknown; attempts may overlap over an interval. Dependency is state-dependent: actions may be independent when resources are abundant and dependent when access is constrained. Candidate treatments include preserving known order, justified seeded random sequencing, joint resolution under an explicit substantive allocation rule, or representing a duration-bearing interaction such as negotiation.

**Group level:** Two groups approach a shared territory, resource or meeting place. The examination distinguishes processes within each group (individual inputs, communication, disagreement and formation of a group position) from the interaction between groups. A group must not automatically be treated as a unitary agent; apparent collective decisions may arise through different internal processes. Between-group interactions may be prolonged and overlapping rather than point events. Batch execution does not itself supply an allocation or negotiation rule.

**Population level:** Migration, diffusion and changes in population composition may emerge from many local events distributed across places and generations. These patterns should not automatically be represented as simultaneous population-wide decisions. Local processes, spatial/network dependencies and explicit higher-level transitions may coexist; any aggregate transition requires a stated justification and should not conceal the underlying mechanisms where those matter to the research question.

**Cross-level processes:** Individual actions may contribute to group states; group arrangements may alter individual opportunities; group migration, growth, dissolution and transmission may change population patterns; and population conditions may feed back into individual and group processes. Three operations must be distinguished: (1) interaction resolution, which handles dependent or concurrent actions; (2) aggregation, which maps lower-level states/actions to higher-level states/outcomes; and (3) disaggregation or feedback, through which higher-level conditions affect lower-level agents and processes. These operations may be coupled but are not interchangeable.

**Findings:** The three-dimensional framework (temporal status, dependency, resolution mechanism) remains useful across levels, but should be accompanied by explicit identification of the organisational level and participating units. Cross-level causal links, aggregation and feedback require separate representation. There is no basis for assigning one scheduler, time unit or universal resolution policy to each organisational level; organisational level and temporal process remain separate axes under V3-ARCH-TIME-001.

**Status:** Initial conceptual stress test completed. This is a provisional analytical refinement, not an exhaustive taxonomy, scientific rule, architecture decision, parameterisation or implementation approval. S10 remains strictly a scheduler-correctness test. No scheduler choice, scorecard, performance benchmark or PR merge is authorised by this discussion.


## 16.30 Conceptual examination — cross-level feedback, aggregation and emergence — 23 December 2026

The provisional interaction framework was extended to examine causal relationships across organisational levels. Three illustrative feedback patterns were considered: (1) individual contributions or actions shape a group arrangement, which changes individual incentives/opportunities and subsequent actions; (2) group movement, growth, splitting or dissolution changes population distribution/connectivity, which changes later group opportunities and trajectories; and (3) population redistribution or pressure changes individual conditions and responses, which alter group membership/organisation and contribute to later population patterns. These are conceptual examples, not claims that any particular mechanism is established or approved.

**Aggregation and emergence were distinguished.** Aggregation calculates a higher-level quantity from lower-level states (e.g. population totals, average household size, group resource totals or participation rates). Emergence concerns a pattern or property produced through interaction that may acquire causal effects of its own (e.g. persistent conventions, membership arrangements, alliances or authority structures). A proposed diagnostic question is: if a higher-level property were removed while current lower-level attributes were held fixed, could future behaviour or outcomes change? If so, the property may be causally consequential rather than merely descriptive. This is a diagnostic aid, not a universal formal definition of emergence.

Feedback may be delayed, asymmetric, reinforcing or self-correcting; it may cross more than two levels. A group arrangement can constrain individuals strongly while individual actions change the group only gradually. Population connectivity may change slowly while individual responses are rapid. Organisational level therefore does not determine process timescale or scheduler choice. Each level may contain multiple processes with different durations, frequencies and event structures, consistent with V3-ARCH-TIME-001.

A further architectural issue is causal and computational ordering: when higher-level properties are derived, when they become effective, and which lower-level processes can respond to them. Simultaneously updating mutually dependent levels without explicit semantics risks circular or order-dependent results. Future design work should distinguish upward effects, downward effects, aggregation, emergence and feedback, and specify update/observation semantics where these affect results.

**Status:** conceptual examination only. These distinctions are candidate analytical and architectural requirements for further deliberation, not an approved architecture, formal ontology, update algorithm, social mechanism or implementation. No scheduler choice, scorecard, performance benchmark or PR merge is authorised by this discussion.
\n\n## 16.25 Conceptual examination — kinship, reproduction, caregiving and intergenerational transmission (23 December 2026)\n\nThe discussion examines how social arrangements and inequalities may persist, change or disappear across generations. It distinguishes biological reproduction/descent from socially recognised kinship; reproduction from caregiving; relationships from obligations; transmission from inheritance; and formal entitlement from effective control. Biological relatedness alone does not determine co-residence, care, membership, cooperation, authority or inheritance. Kinship can support obligations and assistance, but relatives may compete; non-relatives may form durable social relationships.\n\nCaregiving may create relationships and obligations beyond biological parenthood while distributing burdens and opportunities unequally. Transmission may involve material resources, skills, knowledge, relationships, expectations, status, roles and authority; these need not share transfer rules. Inheritance can reproduce accumulated advantage, but rules may also constrain accumulation or distribute access. Transmission is selective and may be adapted, rejected, contested or disrupted by demographic, ecological, migratory or political change. Formal continuity does not guarantee continuity of practice.\n\nReproductive characteristics, caregiving arrangements, gender roles and political/economic authority are related but distinct. Matrilineal descent, matrilocal residence, caregiving contribution and female political authority must not be treated as equivalent.\n\n**Status:** conceptual examination only. No reproductive, gender, kinship, caregiving, inheritance, power or transmission mechanism; ontology; architecture; or implementation is approved.\n\n\n## 16.26 Conceptual examination — intergroup knowledge, practices and cultural transmission (23 December 2026)\n\nThe examination considers how knowledge, technologies, practices and social expectations move between groups and how they originate, spread, change or disappear. It distinguishes the spread of a practice from movement of its originating group; exposure from adoption; and transmission, retention, adoption, adaptation, diffusion and loss. Similarity between groups does not prove direct transmission; independent invention is possible.\n\nPotential channels include observation/imitation, teaching, shared activity, exchange/contact, migration and coercion. Receiving groups may reject, selectively adopt, adapt, combine, misunderstand or abandon practices. Factors potentially affecting spread include local usefulness, learning costs, trust, prestige, power/control, compatibility with existing arrangements and network structure. Contact does not guarantee adoption or convergence. Groups may exchange extensively while retaining distinct identities; networks may support both common practices and local variation.\n\nKnowledge can be broadly shared, selectively shared, restricted or spread beyond originators' control, with differing effects on power and inequality. Transmission can alter trust, exchange, dependence, bargaining, competition, conflict and alliances. Population size must be distinguished from number/frequency/quality of connections, distance, mobility and concentration of specialised knowledge. Vertical, horizontal and intergroup transmission may reinforce or undermine one another. Archaeological evidence of an artefact or technique does not by itself establish who transmitted it, whether migration occurred or how recipients understood it.\n\n**Status:** conceptual examination only. These dimensions are analytical questions, not an approved variable set, ontology, cultural mechanism, architecture or implementation. No scheduler or PR decision is made.\n

## 16.27 Conceptual examination — group identity, boundaries and belonging (23 December 2026)

The examination considers how groups are recognised, how membership and boundaries arise, and how belonging changes through contact and social evolution. Distinguish group existence, membership, organisation and identity. Potential foundations include recognised membership, repeated relationships, shared activities, obligations, rules, identity and external recognition; these need not coincide. Boundaries may be relational, cultural, rule-based, resource-based, authority-based or externally recognised.

Membership, participation, resource access, obligations, influence and personal identification are distinct. People may hold overlapping memberships; membership can be partial, disputed or recognised differently by insiders and outsiders. Group identity may support trust and collective action but can also enable exclusion, unequal obligations and conflict. Cohesion does not imply equality. Intergroup contact may result in exchange without assimilation, alliances, incorporation, overlapping ties, shared institutions, conflict or fragmentation. Group continuity should distinguish people, relationships, practices, rules/institutions, identity and external recognition. Membership control, ability to leave and ability to change arrangements internally are distinct.

**Status:** conceptual examination only. No group ontology, membership rule, identity variable, boundary mechanism, architecture or implementation is approved. No assumption is made that groups are exclusive, nested, internally homogeneous or necessarily cohesive.

## 16.28 Conceptual examination — group formation, splitting, merging and dissolution (23 December 2026)

The examination considers how groups emerge, grow, divide, combine, persist and disappear. Formation may involve contact, association, cooperation, repetition, recognition and organisation, but these are not a mandatory sequence. Membership growth differs from organisational development. Splitting may be voluntary, geographic, organisational or conflictual. Merging may create a new group, alliance, absorption or unequal incorporation; alliances do not necessarily erase separate membership or authority. Dissolution of organisation does not imply disappearance of people, relationships, practices or identity.

Distinguish membership change, relationship change, organisational change and identity change. Transitions may be gradual, reversible, overlapping and asynchronous; initiation, trigger, process, completion and after-effects need not coincide. Environmental harshness and scarcity have no predetermined effect on cohesion. Group transitions should not be inferred directly from indirect archaeological or historical indicators without qualification.

**Status:** conceptual examination only. No group lifecycle, transition mechanism, group ontology, parameter, architecture or implementation approved. No universal formation-growth-maturity-decline-death sequence is assumed.


## 16.25 Consolidated social-evolution research examinations — 23 December 2026

**Technical research synthesis:** `docs/architecture/V3_0_2_SOCIAL_EVOLUTION_RESEARCH_EXAMINATIONS_001.md`.

**Public explanation:** `docs/public/V3_0_2_SOCIAL_EVOLUTION_RESEARCH_EXAMINATIONS_EXPLAINED.md`.

The synthesis records 19 examinations spanning population, migration and geography; environment and resources; subsistence and technology; property; institutions and governance; communication and culture; demography and generations; collective action; hierarchy and inequality; political organisation; security and warfare; disease and disasters; settlement and infrastructure; exchange and money; justice; social transformation; archaeological evidence; validation; and experimental design.

**Status:** research-only consolidation. No new mechanism, ontology, parameter, scheduler, architecture or implementation approved. This record is separate from the scheduler correctness experiment and does not change PR #59's status. Public-facing explanation is maintained alongside the technical record, consistent with the project's documentation principle under discussion; this entry does not by itself approve a universal documentation governance policy.


## V3.0.2 integrated conceptual architecture review — 23 December 2026

**Technical record:** `docs/architecture/V3_0_2_INTEGRATED_CONCEPTUAL_ARCHITECTURE_REVIEW_001.md`.

**Public explanation:** `docs/public/V3_0_2_INTEGRATED_CONCEPTUAL_REVIEW_EXPLAINED.md`.

The five-phase synthesis covers candidate entities/relationships; processes/conditions; state changes and cross-level feedback; temporal organisation; and the distinction between externally specified inputs, endogenous mechanisms, emergent properties, derived outputs and unresolved hypotheses. It provides a provisional conceptual map and identifies later decisions without making them.

**Status:** research-only. No final ontology, architecture, mechanism, scheduler, parameter or implementation approved. Existing V3-ARCH-TIME-001 remains in force. No scheduler prototype PR merge or release is authorised by this entry.


## V3.0.2 logging and event observability requirement — 23 December 2026

**Technical proposal:** `docs/architecture/V3_0_2_LOGGING_OBSERVABILITY_REQUIREMENT_PROPOSAL_001.md`.

**Public explanation:** `docs/public/V3_0_2_LOGGING_REQUIREMENT_EXPLAINED.md`.

The user requires all significant simulation events to be loggable, configurable recording of all or a selected subset, and minimal performance impact when recording is disabled. The proposal treats logging as a cross-cutting architectural concern and records candidate event catalogue, structured records, selection, disabled-path performance, reproducibility and verification requirements.

**Status:** user requirement received and recorded for formalisation. No particular implementation, output format, buffering strategy or numerical performance threshold approved.


## 2026-12-23 — Logging architecture and acceptance proposal

| Document ID | Document | Status | Relationship |
|---|---|---|---|
| V3-ARCH-LOG-001 | `docs/architecture/V3_0_2_CROSS_CUTTING_LOGGING_ARCHITECTURE_AND_ACCEPTANCE_PROPOSAL_001.md` | Proposed architecture and acceptance framework; awaiting review | Refines the recorded user requirement V3-REQ-LOG-001; cross-cuts event/process, identity, time/scheduler, reproducibility, performance, testing and user output. |

Related records:
- `docs/architecture/V3_0_2_LOGGING_OBSERVABILITY_REQUIREMENT_PROPOSAL_001.md`
- `docs/public/V3_0_2_LOGGING_REQUIREMENT_EXPLAINED.md`

No implementation, scheduler, storage format, buffering policy, UI or numeric performance threshold is approved by these records.

## 2026-12-23 — Logging follow-on design and verification records

| Document ID | Document | Status | Relationship |
|---|---|---|---|
| V3-ARCH-EVENT-CATALOGUE-001 | `docs/architecture/V3_0_2_EVENT_CATALOGUE_CONTRACT_001.md` | Proposed contract | Defines significant-event criteria, catalogue schema, identifiers, provenance and coverage governance. |
| V3-ARCH-LOG-TIME-001 | `docs/architecture/V3_0_2_LOGGING_TIME_AND_ORDERING_INTEGRATION_001.md` | Proposed semantic integration | Connects event records to simulation time, scheduler order, observation/source time, concurrency and causal qualification. |
| V3-TEST-LOG-001 | `docs/architecture/V3_0_2_LOGGING_VERIFICATION_AND_BENCHMARK_PLAN_001.md` | Proposed test/benchmark plan | Defines correctness evidence and baseline/disabled/selective/all-enabled performance comparisons. |
| — | `docs/public/V3_0_2_USER_EVENT_LOG_EXPERIENCE_PROPOSAL_001.md` | Public-facing concept | Proposes recording presets, filters, user views and provenance/incomplete-log visibility. |

The records are linked to V3-REQ-LOG-001 and V3-ARCH-LOG-001. No implementation, UI, storage, buffering, scheduler or numeric overhead target is approved. The H0 explicit-input boundary is documented in the event catalogue contract.


## 2026-12-23 — Logging design consistency review

| Document ID | Document | Status | Relationship |
|---|---|---|---|
| V3-ARCH-LOG-REVIEW-001 | `docs/architecture/V3_0_2_LOGGING_DESIGN_CONSISTENCY_REVIEW_001.md` | Completed cross-document review; clarifications remain proposed | Records six consistency findings and clarifies record class versus provenance, recording selection versus display filters, catalogue coverage traceability, event multiplicity, recording time and the unresolved default. |

The review does not approve an event taxonomy, model mechanism, logging implementation, storage, buffering, UI, scheduler or numerical overhead threshold. The Git repository remains the canonical controlled V3 documentation source; the Library copy is not independently edited.

 
## 2026-12-23 — Initial event and evidence inventory

| Document ID | Document | Status | Relationship |
|---|---|---|---|
| V3-ARCH-EVENT-INVENTORY-001 | `docs/architecture/V3_0_2_INITIAL_EVENT_AND_EVIDENCE_INVENTORY_001.md` | Source-derived inventory for review | Classifies existing V3 Python source records as explicit registry transitions, supplied/observed evidence, derived observations or diagnostics; identifies no endogenous social-process event generator in the reviewed domain modules. |

The inventory is not a final event catalogue and does not approve any runtime event type, scientific mechanism, recording default, UI, storage or implementation.


## 2026-12-23 — Initial explicit registry event catalogue and ordering decision

| Document ID | Document | Status | Relationship |
|---|---|---|---|
| V3-ARCH-EVENT-CATALOGUE-INITIAL-001 | `docs/architecture/V3_0_2_INITIAL_EXPLICIT_REGISTRY_EVENT_CATALOGUE_PROPOSAL_001.md` | Proposed technical catalogue for the user-approved initial scope | Defines ten explicit group, party and relationship registry transitions, source mappings, typed references, payloads and source limitations. |
| V3-ARCH-EVENT-SOURCE-AUDIT-001 | `docs/architecture/V3_0_2_PYTHON_SOURCE_SCOPE_AUDIT_FOR_EVENT_CATALOGUE_001.md` | Source audit completed | Reviews all current Python source modules and distinguishes registry transitions from supplied evidence, derived observations, diagnostics and historical V2 tooling. |
| V3-ARCH-EVENT-ORDER-ID-001 | `docs/architecture/V3_0_2_INITIAL_EVENT_LOG_ORDERING_AND_IDENTITY_CONTRACT_001.md` | Ordering principle confirmed; identity details proposed | Records the user's no-arbitrary-order instruction. Same-tick cross-producer events remain unordered; producer-local sequences remain separate; presentation order is non-semantic. |
| V3-ARCH-EVENT-IMPLEMENTATION-READINESS-001 | `docs/architecture/V3_0_2_INITIAL_EVENT_LOG_IMPLEMENTATION_READINESS_REVIEW_001.md` | Review completed; implementation gates remain | Records source constraints, event identity and ordering readiness, provenance and payload caveats. |
| — | `docs/public/V3_0_2_FIRST_EVENT_LOG_EXPLAINED_001.md` | Public explanation | Explains the first event-history scope and distinction between explicit registry changes, supplied evidence and derived/diagnostic records. |
| V3-GOV-LOG-INITIAL-001 | `docs/project-governance/V3_0_2_EVENT_LOG_INITIAL_SCOPE_APPROVAL_ADDENDUM_001.md` | Governance record | Captures the user's approval of the initial scope direction. |

The user's no-arbitrary-order rule is also recorded as V3-LOG-ORDER-001 in V3-DEC-REG-001. No global sequence, scheduler, storage, UI, recording default or runtime logging implementation is approved. The source audit identified a source/API fidelity issue: `RelationshipEvent` does not carry the episode's `directed` flag, although the related `RelationshipEpisode` does. A future adapter must resolve it from the episode or seek a separate source/API change decision. Party activity is stored in `RegistryEvent.reason`.


## 2026-12-23 — Initial registry event adapter contract

| Document ID | Document | Status | Relationship |
|---|---|---|---|
| V3-ARCH-EVENT-ADAPTER-001 | `docs/architecture/V3_0_2_INITIAL_REGISTRY_EVENT_ADAPTER_CONTRACT_001.md` | Proposed pure adapter API contract; implementation not authorised | Defines translation of the ten approved-scope registry transitions into stable event records, caller-supplied run/stream identity, source field mappings, provenance, validation and non-arbitrary ordering. |

The adapter proposal keeps source registries unchanged and resolves relationship direction from the associated `RelationshipEpisode` record because the current `RelationshipEvent` does not carry the `directed` field. The alternative—extending the source event API—is explicitly left for review. The adapter does not select a storage sink, UI, scheduler, recording default or buffering policy.


## 2026-12-23 — Registry event adapter implementation and verification status

| Document ID | Document | Status | Relationship |
|---|---|---|---|
| V3-ARCH-EVENT-ADAPTER-IMPL-STATUS-001 | `docs/architecture/V3_0_2_REGISTRY_EVENT_ADAPTER_IMPLEMENTATION_STATUS_001.md` | Initial pure adapters and tests committed in PR #59; CI verification pending | Records the two user-approved adapter provisions, implementation files, source/API fidelity, no-arbitrary-order compliance and unresolved CI results. |
| V3-GOV-EVENT-ADAPTER-IMPL-001 | `docs/project-governance/V3_0_2_REGISTRY_EVENT_ADAPTER_APPROVAL_AND_STATUS_ADDENDUM_001.md` | Approval and implementation status recorded | Records caller-supplied run/stream identity and episode-based relationship direction, without authorising merge or release. |

Implementation paths: `implementations/python/src/registry_event_adapters.py` and `implementations/python/tests/test_registry_event_adapters.py`. The adapter files have been formatted and added to the Python quality allow-list. Earlier CI runs failed and their logs were unavailable; no passing result is claimed. PR #59 remains open/draft and unmerged. The Library copy is not independently updated.


**Latest verification correction — 23 December 2026:** Fresh runs on head `9ca0a3fc7d60dc140fbf715b9a4a8f41866811fe` reported failure across the adapter, Python quality, Python CI, H0 and scheduler workflows. Queried jobs exposed no step records and log downloads returned 404, so the failures cannot be attributed to adapter code and no passing tests are claimed. PR #59 remains open/draft and unmerged. See the implementation-status document for run IDs and details.
