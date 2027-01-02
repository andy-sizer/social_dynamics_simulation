# Social Dynamics Simulation V3 — Decision and Requirements Register

**Document ID:** V3-DEC-REG-001  
**Version:** 6.32  
**Issue date:** 30 December 2026  
**Status:** Authoritative ledger of decisions whose status and provenance are supported by recovered project records  
**Location:** `docs/project-governance/V3-DEC-REG-001_Decision_and_Requirements_Register.md`  
**Format:** Markdown (authoritative)

## 1. Purpose and rules

This register is the authoritative ledger for V3 decisions and requirements. It is separate from V3-DOC-007, which controls the wider document inventory, dependencies, publication process, and project-wide document status.

A record is not accepted merely because it appears in a prior assistant-generated draft. Each entry must have a traceable user decision or approved project source. Where exact wording or provenance cannot be recovered, the entry is explicitly qualified. Unknown details remain unknown; they are not filled by inference.

### Status vocabulary

- **CONFIRMED** — explicitly accepted or instructed by the user.
- **ACCEPTED / IMPLEMENTATION PENDING** — requirement accepted; code/tests not yet verified.
- **PROPOSED** — suggested, not accepted.
- **UNRESOLVED** — requires a decision or evidence.
- **SUPERSEDED** — replaced by a later decision; retained for history.
- **REJECTED** — explicitly declined.
- **UNVERIFIED** — prior record indicates a decision may exist, but its source wording or provenance is insufficient to certify it.

## 2. Confirmed decisions and requirements

| ID | Date | Decision / requirement | Status | Rationale and consequences | Source / provenance | Affected documents |
|---|---|---|---|---|---|---|
| PROJ-NAME-001 | 18 Dec 2026 | Use **Social Dynamics Simulation** as the sole current project name. Remove former project-title wording from current administrative and descriptive material. Preserve historical source/code content only where changing it would corrupt provenance; describe such material neutrally as an earlier or historical archive. | CONFIRMED | Prevents inconsistent naming while preserving historical provenance. | Explicit user instruction, 18 Dec 2026; entered in project structure record. | PROJECT_STRUCTURE.md; V3-DOC-007; all current project documentation and metadata |
| V3-ORG-001 | 17 Dec 2026 | Keep V1, V2, and V3 under one `/social dynamics/` project root. | CONFIRMED | Maintains one project identity while preserving separate version lines. | Explicit project organisation decision, 17 Dec 2026. | PROJECT_STRUCTURE.md; folder structure; V3-DOC-007 |
| V3-ORG-002 | 17 Dec 2026 | Use `doc/` as the V3 documentation directory. | CONFIRMED | Concise, conventional documentation directory. | Explicit user decision, 17 Dec 2026. | V3 folder structure; V3-DOC-007 |
| V3-ORG-003 | 17 Dec 2026 | Use `src/` as the V3 source-code directory. | CONFIRMED | Keeps source code separate from documentation. | Explicit user decision, 17 Dec 2026. | V3 folder structure; V3-DOC-007 |
| V3-DOC-001 | 17 Dec 2026 | Markdown is the authoritative documentation format for V3. DOCX and PDF may be generated as optional derivatives; RTF is not the master format. | CONFIRMED | Keeps documentation portable, diffable, and suitable for version control. | Explicit user approval, 17 Dec 2026. | V3-DOC-007; all V3 documentation |
| PROJ-REPO-001 | 18 Dec 2026 | Adopt the language-neutral GitHub repository layout in `REPOSITORY_ARCHITECTURE.md`. Start with Python; reserve Rust and Julia placeholders rather than creating premature implementations. Apply five principles: (1) one scientific specification, multiple implementations; (2) shared conformance tests; (3) performance benchmarking separate from scientific correctness; (4) language-specific dependency management; (5) add languages only when justified by profiling, deployment needs, or clear scientific/computational benefit. Keep scientific model releases distinct from language-specific implementation releases. | CONFIRMED | Organises the repository around the model rather than one language, supports future implementation comparison, and avoids premature parallel maintenance. GitHub is the authoritative home for source code, research documentation and project decisions. The ChatGPT Library is a transitional archive during the V2.0.7 migration. | Explicit user approval, 18 Dec 2026, in the GitHub migration and repository architecture discussion. | `REPOSITORY_ARCHITECTURE.md`; `PROJECT_STRUCTURE.md`; V2/V3 software governance; GitHub README and repository layout |
| LOC-01 | 16 Dec 2026 | Give each Individual an independent `Individual.location_id`, distinct from `Household.location_id` (usual/registered location) and `Camp.location_id` (current camp). The three locations may differ during travel, hunting, trade, visits, and other movement. Require LOC01–LOC08 tests. | ACCEPTED / IMPLEMENTATION PENDING | Prevents individual movement from being incorrectly constrained to household or camp location. Implementation and tests must be demonstrated before completion is claimed. | Accepted 16 Dec 2026; recovered project decision summary. Original detailed text should be retained if recovered. | V3 architecture, entity/location model, API contracts, tests, research protocol |
| API-01 | 16 Dec 2026 (accepted requirement; exact original timestamp to be verified) | Every public module interface must have a contract and automated tests covering validation, outputs, state changes, errors, resource accounting, event recording, and seeded reproducibility. | ACCEPTED / IMPLEMENTATION PENDING | Makes module behaviour explicit and testable; all public interfaces must satisfy the contract before release. | Recovered project decision summary; detailed wording should be checked against original source record. | Architecture/module specifications, source interfaces, test suite, release gates |
| G11 | 16 Dec 2026 | G11 is a mandatory Phase 1 release gate. API-01 and G11 are mandatory; implementation and tests remain outstanding until verified. | ACCEPTED / IMPLEMENTATION PENDING | Prevents Phase 1 acceptance without the required interface contracts and release controls. Full original G11 wording must be recovered before detailed subcriteria are asserted. | Accepted 16 Dec 2026; recovered project decision summary. | Phase 1 plan, validation/test plan, release governance, V3-DOC-007 |
| EXP-01 | 17 Dec 2026 (exact decision date to be checked against source conversation) | Use multifactorial factorial or fractional-factorial experiments to estimate main effects and interactions. One-factor-at-a-time experiments alone are insufficient for the main sensitivity programme. | CONFIRMED PROJECT REQUIREMENT | Enables interaction analysis and avoids interpreting isolated one-factor effects as a complete sensitivity assessment. | Explicit correction and acceptance in V3 experimental programme discussions. | Scientific protocol, parameter register, sensitivity runner, analysis plan |
| EXP-02 | 17 Dec 2026 (exact decision date to be checked against source conversation) | Study resource abundance jointly with interacting factors where implemented, including predictability, heterogeneity/concentration, monopolizability, mobility, and storage-related conditions. | CONFIRMED DESIGN REQUIREMENT | Resource abundance cannot be interpreted independently of ecological and social conditions that alter access, concentration, and buffering. | Explicit project experimental-design requirement. Factor implementation must be checked before scheduling runs. | Scientific protocol, parameter register, experimental runner, analysis |
| V3-PY-STD-001 | 21 Dec 2026 | Adopt PEP 8 style and PEP 20 design principles, supplemented by PEP 257 docstrings, PEP 484/526 annotations and PEP 585/604 typing syntax. Use Ruff for linting, import sorting and formatting, with automated CI enforcement for V3 Python code. Because V2 and V3 currently share Python source/test directories, the CI gate uses an explicit allow-list of V3 modules and tests; new V3 files must be added to that list. V2 runners and regression/validation tests remain outside the gate to preserve the frozen baseline. | CONFIRMED | Establishes a consistent, readable, testable Python engineering baseline while preserving frozen V1/V2 source. Static type-checker enforcement is deferred pending a defined policy. | Explicit user approval, 21 Dec 2026, in the Python coding standards discussion. | docs/engineering/PYTHON_CODING_STANDARDS.md; pyproject.toml; implementations/python/requirements-dev.txt; .github/workflows/python-quality.yml; V3-DOC-007 |
| V3-PRIORITY-IGCA-001 | 21 Dec 2026 | Prioritise research design for interest groups and collective action as the next V3 development workstream. This authorises conceptual research and design only; it does not approve any causal mechanism, data schema, institution, leadership form, hierarchy, enforcement system or implementation. | CONFIRMED — workstream priority only | Separates organised pursuit of shared/overlapping stakes and collective action from persistent community affiliation and temporary parties; requires competing hypotheses and falsification before implementation. | Explicit user approval, 21 Dec 2026, in the Social Dynamics Simulation project discussion; detailed working design in `docs/research-direction/V3_INTEREST_GROUPS_AND_COLLECTIVE_ACTION_RESEARCH_DESIGN_001.md`. | V3-DOC-007; V3 interest-group research design; future glossary, API contracts, tests and experiments |
| V3-H0-BASELINE-001 | 21 Dec 2026 | Accept the explicit-input collective-action H0 design, API contract and test matrix as the baseline for a deterministic representational implementation. H0 may validate, preserve and describe scenario-supplied interest-group and collective-action records only; it must not infer endogenous behaviour or introduce institutions, leadership, hierarchy, enforcement or a resource pool. | ACCEPTED / IMPLEMENTATION IN PROGRESS | Establishes a neutral control representation while keeping causal explanations separate and separately gated. | User review and merge of PR #49 into `v3.0.1`, merge commit `b73fc0b1bdcf5e1f75ff106ff85188f1733de50d`, 21 Dec 2026. | H0 design, API contract, test matrix, `collective_action_h0.py`, focused tests, V3-DOC-007 |


| V3-ARCH-TIME-001 | 22 Dec 2026 | Adopt a multi-level, multi-timescale simulation architecture as an approved architectural requirement and include it in V3.0.2 scope. Organisational levels and temporal processes are independent dimensions: the architecture must represent explicit relationships among individual, relational, group, community, population and wider-system levels, while allowing processes at any level to operate over appropriate timescales. Do not assign one fixed timescale to each organisational level. Evaluate fixed-step, event-driven and hybrid time advancement against process semantics, coupling, numerical/measurement effects, reproducibility and performance before selecting an implementation. | CONFIRMED — ARCHITECTURAL REQUIREMENT; V3.0.2 SCOPE | Prevents conflation of organisational scale with temporal scale and supports credible modelling of interactions, life histories, group persistence, demographic change, cultural transmission and environmental change over long horizons. The requirement governs architecture and design evaluation; it does not approve particular social mechanisms, historical replay, parameter values or implementation choices. | Explicit user approval, 22 Dec 2026, following discussion of multi-level/multi-timescale precedents and approval of a focused comparative literature agenda. | V3.0.2 scope; architecture overview; temporal model/time-advancement design; entity/level model; event and process scheduling; experiment/reproducibility design; performance and validation plans; V3-DOC-007 |
| V3-H0-SYNC-001 | 22 Dec 2026 | Synchronise the H0 implementation branch with the current `v3.0.1` integration branch before considering PR #50 for promotion. | COMPLETED — PR #51 merged | Preserves the approved integration-branch research-design additions in the H0 feature branch without merging the H0 implementation itself. | PR #51 merged using merge commit `32625e71fc6fe00221395d1d395684f36fef4da9`; current comparison is 104 commits ahead, zero behind. | H0 implementation status; PR #50 verification and promotion gate |
| PRES-01 | 16–17 Dec 2026 (exact initial acceptance date to be verified) | Preserve V1 and V2 as distinct version histories; develop V3 separately. Do not silently alter or overwrite V1/V2 material during V3 work. | CONFIRMED | Protects reproducibility, provenance, and comparability across model generations. | Explicit project constraint, repeatedly confirmed in project discussions. | Project structure, source control, archive policy, V3-DOC-007 |

## 3. Explicitly not accepted / not yet established

The following topics have appeared in planning discussions, but the recovered record does not establish formal acceptance as implemented V3 mechanisms. They must not be recorded as confirmed design decisions until the original decision or a new explicit approval is available.

| Topic | Current status | Rule |
|---|---|---|
| Disaster mechanisms such as famine, earthquake, drought, epidemic, or other shocks | UNRESOLVED as a V3 implementation decision | Treat as research/scenario proposals until separately specified and accepted. A sensitivity runner cannot simulate mechanisms absent from the model. |
| Demographic mechanisms including births, deaths, disease, warfare, and migration | Proposed design scope; exact acceptance status not verified here | Do not claim implemented or fully approved from this register alone. |
| Interest groups and collective action | Research/design workstream approved as the next V3 priority; no causal mechanism or implementation approved | The priority is confirmed by V3-PRIORITY-IGCA-001. Candidate mechanisms, schemas and institutional forms remain proposals pending separate review and approval. |
| Endogenous collective-action mechanisms (H1+) | PROPOSED / NOT APPROVED | H0 approval authorises only explicit-input representation. Group formation, mobilisation, participation, coordination, leadership, hierarchy, enforcement, resource pooling and success mechanisms require separate research, decisions and approval. |
| Any additional entries referred to in an unpublished V3-DOC-007 v0.3 draft as “nine V3 design decisions” | UNVERIFIED | Exact nine identifiers and source wording were not recovered. No guessed entries are inserted. |
| V3 social-group / party entity model and separation from household, kinship, location and encounter | PROPOSED — working conceptual model, 21 Dec 2026 | Review the entity/relationship proposal; do not treat its schema or cardinalities as accepted until explicitly approved. |
| V3 group and membership lifecycle rules, including half-open intervals and explicit join/leave events | PROPOSED — prototype contract, 21 Dec 2026 | The Python vertical slice is an engineering probe. Its event ordering and lifecycle constraints require review before becoming scientific rules. |
| Multiple simultaneous persistent-group memberships | UNRESOLVED | The prototype can represent them; scenario-level social theory and policy remain open. |
| Automatic group inference, fission and merger mechanisms | DEFERRED / PROPOSED | Not implemented in the first vertical slice. Require separate evidence, operational definitions and explicit approval. |
| Candidate group-affiliation mechanisms (recurrent association, cooperation, care, collective defence, ecology and kinship as a signal) | PROPOSED research hypotheses, 21 Dec 2026 | Compare alternatives; do not implement or describe any as accepted causal mechanism without separate review and approval. |

## 4. Required fields for every future entry

Every new decision or requirement must include:

1. Unique stable ID.
2. Decision date (and acceptance date if different).
3. Exact decision or requirement wording.
4. Status using the vocabulary in Section 1.
5. Rationale and expected consequences.
6. Source conversation, user instruction, approved document, or evidence reference.
7. Affected documents, modules, interfaces, tests, and experiments.
8. Implementation status and verification evidence, where applicable.
9. Supersedes / superseded-by links, if applicable.
10. Register update date and editor/change record.

If any required provenance field is unavailable, record `UNVERIFIED` and leave the matter open. Never invent a date, rationale, source, or acceptance.

## 5. Change log

| Version | Date | Change |
|---|---|---|
| 2.3 | 22 Dec 2026 | Adds confirmed architectural requirement V3-ARCH-TIME-001: independent organisational-level and temporal-process dimensions, multi-timescale support, and comparative evaluation of fixed-step, event-driven and hybrid advancement; includes it in V3.0.2 scope. |
|---|---|---|
| 2.0 | 21 Dec 2026 | Records user approval of the H0 design/API/test baseline through merged PR #49; authorises deterministic explicit-input representation implementation only. Endogenous mechanisms remain unapproved; initial implementation is under review in PR #50. |
| 1.8 | 21 Dec 2026 | Adds H0 as a PROPOSED explicit-input representation design only; records the H0 design note and keeps all schemas, APIs, mechanisms and implementation unapproved. |
| 1.7 | 21 Dec 2026 | Records V3-PRIORITY-IGCA-001: the interest-group and collective-action research workstream is the next V3 priority; no mechanism or implementation is thereby approved. |
| 1.6 | 21 Dec 2026 | Records direct integration of V3-PY-STD-001 into `v3.0.1` and successful post-merge Python Code Quality, repository-wide Python CI and V3 Python Prototype CI on merge commit `6499e62f4fc28f24d3fbc88c629dfd2f37f27b0c`. |
| 1.5 | 21 Dec 2026 | Records implementation and CI verification of V3-PY-STD-001: Ruff lint, changed-file formatting and full Python CI passed on the same V3 standards branch commit. |
| 1.3 | 21 Dec 2026 | Adds candidate group-affiliation mechanisms as research hypotheses only; no causal mechanism is approved. |
| 1.2 | 21 Dec 2026 | Records the V3 group/party conceptual model and lifecycle rules as proposals, explicitly leaves concurrent group-membership policy unresolved, and records automatic inference/fission/merger as deferred. No new scientific decision is marked confirmed. |
| 1.1 | 18 Dec 2026 | Adds confirmed project-wide decision PROJ-REPO-001 for the GitHub multi-implementation repository architecture. |
| 1.0 | 18 Dec 2026 | First Library-published authoritative ledger. Carries forward confirmed decisions and requirements supported by recovered project records; explicitly quarantines unverified or merely proposed topics. |

## 6. Open register-maintenance actions

| Action ID | Action | Status |
|---|---|---|
| REG-ACT-001 | Recover original decision records for any additional decisions previously described as the “nine V3 design decisions”; add only after exact provenance is verified. | OPEN |
| REG-ACT-002 | Recover exact original API-01 and G11 wording and attach source references. | OPEN |
| REG-ACT-003 | Verify exact acceptance dates for EXP-01, EXP-02, and PRES-01 against source conversations. | OPEN |
| REG-ACT-004 | For each proposed V3 mechanism, record a separate accepted/rejected/unresolved decision before implementation. | OPEN |
| REG-ACT-005 | Update V3-DOC-007 and affected technical documents whenever this register changes. | CONTINUOUS |

## 7. Git migration addendum — 20 December 2026

This Git copy is the canonical controlled decision ledger under the V2.0.7 documentation-governance workstream. The Library copy is retained as historical provenance and is not to be independently edited. Any prior statement that the Library remains authoritative for research and project decisions is superseded.


## 8. V3.0.1 scientific close-out record — 22 December 2026

A draft scientific findings/conclusions/limitations document has been added at `docs/release/V3_0_1_SCIENTIFIC_FINDINGS_CONCLUSIONS_LIMITATIONS_001.md`. It is a draft assessment, not a new accepted scientific decision. It records the bounded contribution of H0 as a deterministic explicit-input representation and explicitly states that no endogenous group-emergence or collective-action theory has been tested or empirically validated by V3.0.1.

The document records the current PR #50 CI evidence (75 H0 tests, 95.35% H0 line/branch coverage; 497 repository tests; 100% coverage for explicitly selected V2.0.5 modules) and the latest H0 data-layer benchmark. These figures are scoped to the named tests/modules and must not be represented as whole-repository coverage or whole-simulation performance.

No unresolved H0 convention is promoted to a scientific rule by this documentation update. Episode status/event consistency, quantitative commitment-to-delivery reconciliation, zero-duration interval meaning, and the terminal-boundary event convention remain subject to explicit acceptance or deferral. Broader property-based and integration coverage limitations remain visible.

**Status:** DRAFT / USER REVIEW REQUIRED. This entry does not mark V3.0.1 complete, approve PR #50 for merge, or authorise a release tag.


## 9. Change log addition

| Version | Date | Change |
|---|---|---|
| 2.1 | 22 Dec 2026 | Adds a draft scientific close-out record for V3.0.1, with evidence scope and unresolved H0 acceptance dispositions. No new scientific mechanism or convention is accepted by this update. |


### Latest verification refresh — 22 December 2026

On latest PR #50 head `070a1b284ef488e8f85f56e4ec65bfa82f387df5`, H0 CI run `50964697594` passed (75 tests; 95.35% line/branch coverage), Python Code Quality run `50964697440` passed, and repository Python CI run `50964697439` passed (497 tests in 28.09 seconds; 100% line/branch coverage for explicitly selected V2.0.5 modules). These figures do not establish whole-repository coverage or scientific validity. PR #50 remains draft and unmerged.


## 10. V3.0.1 scientific release boundary — 22 December 2026

| ID | Date | Decision / requirement | Status | Rationale and consequences | Source / provenance | Affected documents |
|---|---|---|---|---|---|---|
| V3-REL-BOUNDARY-001 | 22 Dec 2026 | V3.0.1 is a bounded representational release. Its collective-action H0 contribution is a deterministic explicit-input representation and must not be presented as an explanatory model of group emergence, cooperation, collective action or inequality. Endogenous formation/persistence/dissolution, environmental response, reproductive/caregiving mechanisms, institutional emergence and causal mechanisms remain outside V3.0.1 and require separate research, design and approval. | CONFIRMED | Prevents the release from making scientific claims beyond its implementation and evidence. H0 is assessed on representation, deterministic validation, explicit missingness and bounded isolation; no empirical or causal validation is claimed. | Explicit user approval of the V3.0.1 boundary in the project discussion, 22 Dec 2026. | Scientific conclusion; H0 design/API/test matrix/implementation status; V3-DOC-007; release checklist |

This decision approves the release boundary only. It does not approve the provisional H0 interval or terminal-boundary conventions as general scientific rules, nor does it approve a status/event ontology or commitment-delivery reconciliation. Those matters are explicitly deferred or retained as implementation conventions only, as documented in the H0 API contract and scientific conclusion.

### Latest evidence — 22 December 2026

PR #50 head `94d8b339f51cc3fd50e30aa801992d8a6c047c3e` passed H0 CI run `50966228491` (75 tests; 95.35% line/branch coverage), Python Code Quality run `50966228518`, and repository Python CI run `50966228669` (497 tests; 100% coverage for explicitly selected V2.0.5 modules only). These results do not establish whole-repository coverage or scientific validity. PR #50 remains draft and unmerged.

| Version | Date | Change |
|---|---|---|
| 2.2 | 22 Dec 2026 | Records confirmed V3.0.1 bounded scientific release boundary and clarifies that unresolved H0 operational conventions remain deferred rather than accepted as scientific rules. |


## 11. H0 implementation integration — 22 December 2026

PR #50 was merged into `v3.0.1` at `c2ee77f9e0738abad7cb8887fda41b444bea5bfd`. This implements the previously confirmed V3-REL-BOUNDARY-001 as a deterministic explicit-input representation only. The merge does not authorise endogenous group formation, environmental response, reproductive/caregiving mechanisms, institutions or other causal mechanisms.

H0 CI passed on the merge commit (75 tests; 95.35% line/branch coverage), and Python Code Quality passed. Repository Python CI was running at the time of this entry. Final integration verification and frozen V1/V2 baseline checks remain release gates. The scientific conclusion remains draft pending user review; no release tag has been created.


## Final post-merge verification and baseline scope — 22 December 2026

PR #50 merge commit `c2ee77f9e0738abad7cb8887fda41b444bea5bfd` passed all post-merge checks:
- H0 CI run `50971318475`: 75 tests passed; 95.35% line/branch coverage; benchmark and compilation passed.
- Python Code Quality / Ruff run `50971318466`: passed.
- Repository Python CI run `50971318869`: 497 tests passed in 48.66 seconds; compilation and coverage-artifact upload passed; explicitly selected V2.0.5 modules retained 100% line and branch coverage. The known pre-import coverage warning remains; this is not whole-repository coverage.

The PR diff contains no V1 or V2 model-source changes. The repository Python CI provides V2 regression evidence as stated above. V1 source preservation is established by the changed-file comparison; this should not be described as an independent V1 test run.

The latest integration documentation head `659d799f5abd4bcfe7d7a5c063ccc5dd72af1093` also passed H0 CI run `50971546919` (75 tests; 95.35% line/branch coverage; lint, formatting, benchmark and compilation passed).

PR #50 is merged. V3.0.1 is not yet declared closed: the scientific conclusion remains draft pending user review, and the final release-record review remains. No V3.0.1 tag or release has been created; the user retains tagging and publication authority.


## 12. V3.0.2 scheduler prototype experiment — 23 December 2026

| ID | Date | Decision / requirement | Status | Rationale and consequences | Source / provenance | Affected documents |
|---|---|---|---|---|---|---|
| V3-ARCH-SCHED-EXP-001 | 23 Dec 2026 | Implement and study five scheduler prototypes in this order: (1) conventional fixed-step ABM; (2) MASON-style event scheduler; (3) SimPy-style process-based discrete-event simulation; (4) Mesa-style hybrid ABM; (5) AnyLogic-style engine-level hybrid. Use common scenarios, process definitions, comparable outputs and a shared experimental harness where feasible, while keeping scheduler implementations independently inspectable. Establish correctness and intended process semantics before interpreting performance. Maintain an external-audience technical report describing implementations and the evaluation process. Do not predefine final evaluation criteria, weights, thresholds or a winner; collect results first and deliberate afterwards. One or two final implementations may be selected if the evidence supports that outcome. | CONFIRMED — V3.0.2 EXPERIMENTAL WORKSTREAM; IMPLEMENTATION PENDING | Enables empirical comparison without prejudging the result. Common experimental conditions support comparability; independent implementations avoid a shared abstraction masking material differences. A later decision will interpret the evidence and determine whether one or two implementations are warranted. | Explicit user approval, 23 Dec 2026, in the scheduler implementation comparison discussion. | V3.0.2 architecture research agenda; scheduler experiment protocol/report; shared harness and scenario definitions; prototype implementations and tests; V3-DOC-007; later architecture decision |
 
This approval does not select a final scheduler, approve a final evaluation scorecard, define thresholds, or approve any substantive social mechanism. The five-prototype order is an agreed work sequence, not an adoption ranking. The technical report is a required deliverable and must distinguish methods, observations, measurements and interpretations.


**Confirmation — 23 Dec 2026:** User explicitly confirmed all four experimental controls and the public-facing methods and results report as a required deliverable. The existing decision is ratified; final evaluation criteria remain deferred until results have been collected.


## 13. Simultaneous interaction semantics — deliberation record — 23 December 2026

**Status: UNRESOLVED / DELIBERATION ONLY. No requirement or scientific rule approved.**

The initial discussion list was refined because it combined three different dimensions:

1. **Temporal status:** known temporal order; genuine concurrency at the chosen model resolution; unknown order; or reciprocal processes unfolding over an interval.
2. **Dependency:** independent/commutative; dependent but jointly resolvable; order-sensitive; or reciprocal. Commutativity is a property to test, not a resolution mechanism.
3. **Resolution mechanism:** deterministic sequential; seeded random sequential; batch/collective; rule/constraint-based; probabilistic joint allocation; or temporal refinement/deferral.

These dimensions may combine. A batch process may apply explicit rules; randomisation may be limited to equally eligible outcomes. Equal scheduler timestamps do not establish genuine social simultaneity.

For each substantive interaction, future design work should define the interaction and state changes, establish temporal status, assess dependencies and order sensitivity, identify plausible mechanisms and their evidence/assumptions, and compare alternatives where evidence does not identify a unique treatment.

This record does not establish an exhaustive taxonomy, a universal default, a model architecture, parameterisation, or implementation. S10 remains strictly a scheduler-correctness test and does not decide social-interaction semantics.

**Affected documents:** scheduler experiment methods/results report; scheduler scenario semantic review; V3-DOC-007.

## 14. Conceptual stress test of simultaneous interaction framework — 23 December 2026

**Status: REVIEW FINDINGS RECORDED; FRAMEWORK REMAINS PROVISIONAL. No scientific rule or implementation approved.**

Six contrasting situations were considered: independent movement; households approaching a resource site; competing claims on a limited resource; reciprocal negotiation; group decision-making; and shared use of a capacity-constrained passage or meeting place.

The test supports retaining the three analytical dimensions—temporal status, dependency and resolution mechanism—but identifies six refinements:

1. Allow partial ordering rather than forcing every event into a total sequence.
2. Represent overlapping, duration-bearing interactions as well as point events.
3. Assess dependency against the current state and constraints; it may change as resources or capacity change.
4. Separate the execution mechanism (for example, batch processing) from the substantive rule that determines an outcome.
5. Distinguish concurrent individual inputs from a later collective aggregation/decision.
6. Keep fairness, efficiency, legitimacy and distributional consequences as evaluation criteria, not scheduler mechanisms.

The examples are conceptual probes, not empirical evidence. The framework is useful but not yet a final or exhaustive taxonomy. No default, universal interaction rule, architecture, parameterisation or implementation is approved. S10 remains a scheduler-correctness test only.

**Affected documents:** scheduler methods/results report; scheduler scenario semantic review; V3-DOC-007.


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
\n\n## Conceptual examination record — kinship and intergenerational transmission (23 December 2026)\n\nRecorded as research discussion, not an approved decision. Analytical distinctions: biological descent vs socially recognised kinship; reproduction vs caregiving; relationship vs obligation; transmission vs inheritance; formal entitlement vs effective control. Potential transmission includes resources, knowledge, relationships, expectations, status, roles and authority, which may follow different rules. Kinship does not guarantee cooperation; non-kin relationships may be durable. Caregiving can generate obligations beyond biological parenthood and distribute burdens unequally. Inheritance may reproduce advantage or be constrained by collective rules; transmission may be selective, contested, adapted or disrupted. Reproductive characteristics, caregiving, gender roles and political/economic authority must not be conflated.\n\n**Decision status:** no mechanism, category, rule, model ontology, architecture or implementation approved. Further research and deliberation required.\n\n\n## Conceptual examination record — intergroup knowledge and cultural transmission (23 December 2026)\n\nRecorded as research discussion, not an approved decision. Distinguish spread of practices from migration of their originators; exposure from adoption; transmission, retention, adoption, adaptation, diffusion and loss; cultural similarity from proof of direct contact; and population size from connectivity. Potential channels include observation, teaching, shared activity, exchange, migration and coercion. Receiving groups may reject, selectively adopt, adapt, combine or abandon practices. Factors include local usefulness, learning costs, trust, prestige, power/control, compatibility and network structure. Knowledge may redistribute or reinforce power and inequality depending on access and control. Transmission may occur vertically, horizontally and between groups. Evidence of material presence does not necessarily reveal the social transmission process.\n\n**Decision status:** no cultural mechanism, model variable set, ontology, architecture or implementation approved. Further research and deliberation required.\n

## Conceptual examination record — group identity, boundaries and belonging (23 December 2026)

Recorded as research discussion, not an approved decision. Distinguish group existence, membership, organisation and identity; and distinguish recognised membership, participation, access, obligations, influence and personal identification. Membership may be overlapping, partial, disputed or recognised differently by insiders and outsiders. Boundaries may be maintained through relationships, practices, rules, resources, authority or external recognition. Group identity may support trust and collective action while also enabling exclusion, unequal obligations and conflict; cohesion does not establish equality. Intergroup contact can produce exchange without assimilation, alliances, incorporation, shared institutions, conflict or fragmentation. Group continuity may concern people, relationships, practices, rules, identity or external recognition, which can change independently.

**Decision status:** no group ontology, membership rule, identity variable, boundary mechanism, architecture or implementation approved. Further research and deliberation required.

## Conceptual examination record — group formation, splitting, merging and dissolution (23 December 2026)

Recorded as research discussion, not an approved decision. Group formation may involve contact, association, cooperation, repeated association, recognition and organisation, without a mandatory sequence. Membership growth differs from organisational development. Splitting may be voluntary, geographic, organisational or conflictual; merging may create a new group, alliance, absorption or unequal incorporation. Alliances need not erase separate membership or authority. Dissolution of organisation does not necessarily erase people, relationships, practices or identity. Distinguish membership, relationship, organisational and identity change; transition initiation, trigger, process, completion and after-effects may occur at different times. Transitions can be gradual, reversible, overlapping and asynchronous. Scarcity and harshness have no predetermined effect on cohesion. Archaeological and historical indicators are indirect.

**Decision status:** no group lifecycle, transition mechanism, group ontology, parameter, architecture or implementation approved. No universal formation-growth-maturity-decline-death sequence is assumed.


## Research examination consolidation — 23 December 2026

Recorded a consolidated research synthesis covering 19 subjects: (1) population, migration, geography and connectivity; (2) environment, resources, risk and resilience; (3) subsistence, technology, labour and economic organisation; (4) property, access rights, ownership and control; (5) rules, norms, institutions, governance and legitimacy; (6) communication, language, symbols and shared meaning; (7) learning, innovation and cultural evolution; (8) demography, life courses, caregiving and generations; (9) collective action, trust and cooperation; (10) differentiation, hierarchy, stratification and dependency; (11) political organisation and state formation; (12) security, violence, warfare and defence; (13) disease, epidemics, disasters and population shocks; (14) settlement and infrastructure; (15) trade, exchange, money and debt; (16) dispute resolution and justice; (17) social transformation and reversals; (18) archaeological evidence and validation; and (19) experimental design and causal interpretation.

**Decision status:** research synthesis only. No mechanism, entity ontology, parameter, scheduler, architecture or implementation approved. The detailed technical record and public explanation are linked from the master document register.


## Integrated conceptual architecture review — five phases — 23 December 2026

Recorded completion of the five-phase conceptual review: (1) candidate entities and relationships; (2) processes and conditions; (3) state changes and cross-level feedback; (4) temporal organisation; and (5) emergent, externally specified, derived and uncertain features. The synthesis distinguishes individuals, households, relationships, groups, populations, places, resources, knowledge/practices, rules/institutions, organisations/roles, events and conditions without fixing a software ontology. It distinguishes process time, scheduler time and observation time; aggregation from emergence; and upward, downward, lateral and cross-level feedback.

**Technical record:** `docs/architecture/V3_0_2_INTEGRATED_CONCEPTUAL_ARCHITECTURE_REVIEW_001.md`.

**Public explanation:** `docs/public/V3_0_2_INTEGRATED_CONCEPTUAL_REVIEW_EXPLAINED.md`.

**Status:** research synthesis and provisional conceptual framework only. No final ontology, software architecture, social mechanism, scheduler, parameter set or implementation approved. Existing V3-ARCH-TIME-001 remains unchanged. This review does not change the status of scheduler prototype PRs or authorise a merge or release.


## User requirement received — configurable event logging — 23 December 2026

**Provisional requirement:** V3-REQ-LOG-001. The user requires that all significant simulation events be loggable; users can record all such events or a selected subset; recording is conditional/configurable; and disabled logging has minimal performance impact.

**Detailed architectural proposal:** `docs/architecture/V3_0_2_LOGGING_OBSERVABILITY_REQUIREMENT_PROPOSAL_001.md`.

**Public explanation:** `docs/public/V3_0_2_LOGGING_REQUIREMENT_EXPLAINED.md`.

This is a cross-cutting concern affecting event definitions, scheduler/time semantics, entity identity, reproducibility, performance and user-facing outputs. The proposal recommends structured event records, a documented event catalogue, central configuration and a disabled fast path. Logging must not alter simulation outcomes or random-number behaviour. The event catalogue, filtering dimensions, storage/output, buffering, interface and quantitative performance target remain open.

**Status:** user requirement recorded for formal requirements/architecture work; detailed acceptance criteria and implementation remain pending. No specific technology or implementation is approved.


## V3-REQ-LOG-001 — Significant-event logging and observability

**Recorded:** 23 December 2026  
**Status:** Core user requirement received and recorded. Detailed refinements LOG-01–LOG-08 are proposed for review, not yet accepted as a complete implementation specification.

**User requirement:** The user should be able to inspect a log of all significant simulation events or a selected subset; every significant event should be loggable; recording should be configurable; disabled logging should have minimal performance impact.

**Proposed architecture:** V3-ARCH-LOG-001, `docs/architecture/V3_0_2_CROSS_CUTTING_LOGGING_ARCHITECTURE_AND_ACCEPTANCE_PROPOSAL_001.md`.

**Proposed requirement dimensions:** catalogue coverage; selective configuration; low-cost disabled path; non-interference with model semantics/RNG; structured identity/time/order/entity context; separation of simulation events from diagnostics; user inspection and structured analysis; explicit ordering/buffering/failure behaviour.

**Dependencies:** event/process definitions, entity identity, time and scheduler semantics (V3-ARCH-TIME-001), reproducibility, performance and testing.

**Open:** initial event catalogue and significance rule; filters; runtime reconfiguration; channel separation; storage/export and UI; buffering/failure policy; numeric disabled-overhead threshold after baseline measurement.

**Decision boundary:** this entry does not approve an implementation, scheduler, storage technology, UI, numeric threshold or code change.

## V3 logging follow-on proposals — 23 December 2026

The recorded user requirement V3-REQ-LOG-001 is supported by the following proposals. They remain proposed and do not elevate unresolved implementation choices to confirmed decisions.

| ID | Record | Status |
|---|---|---|
| V3-ARCH-EVENT-CATALOGUE-001 | `docs/architecture/V3_0_2_EVENT_CATALOGUE_CONTRACT_001.md` | Proposed event significance, catalogue schema, stable identifiers and coverage/change-control contract. |
| V3-ARCH-LOG-TIME-001 | `docs/architecture/V3_0_2_LOGGING_TIME_AND_ORDERING_INTEGRATION_001.md` | Proposed integration of simulation time, execution order, observation/source time, concurrency and causal references. |
| V3-TEST-LOG-001 | `docs/architecture/V3_0_2_LOGGING_VERIFICATION_AND_BENCHMARK_PLAN_001.md` | Proposed correctness matrix and performance benchmark protocol. |
| — | `docs/public/V3_0_2_USER_EVENT_LOG_EXPERIENCE_PROPOSAL_001.md` | Public-facing interaction concept for all/selected/none recording, filters and views. |

**H0 qualification:** H0's `CoordinationEventInput` is supplied scenario evidence, not an event generated endogenously by H0. The current event catalogue contract approves no endogenous runtime event type.

The proposals do not select a UI, storage/export format, buffering strategy, scheduler or numerical overhead threshold. Those remain unresolved.


## V3-ARCH-LOG-REVIEW-001 — Logging design consistency review

**Recorded:** 23 December 2026  
**Status:** REVIEW COMPLETED; clarifications are proposed, not accepted implementation decisions.

**Review record:** `docs/architecture/V3_0_2_LOGGING_DESIGN_CONSISTENCY_REVIEW_001.md`.

The review identified and documented six consistency points: separate record class from provenance; add optional recording time; distinguish run-time recording selection from post-run display filters; trace catalogue coverage to a model-process/state-transition inventory; define event multiplicity and duplicate/retry semantics; and avoid implying an approved default recording policy. Corresponding clarifications were appended to the relevant logging proposals and verification plan.

**Governance boundary:** V3-REQ-LOG-001 remains the user's authoritative requirement. The logging architecture, catalogue, time integration, user experience and test plan remain proposals. No runtime event type, model mechanism, implementation, storage/UI technology, scheduler, PR merge or release is approved by this review.

 
## V3-ARCH-EVENT-INVENTORY-001 — Initial event and evidence inventory

**Recorded:** 23 December 2026  
**Status:** SOURCE REVIEW COMPLETED; proposed catalogue scope remains unresolved.

**Record:** `docs/architecture/V3_0_2_INITIAL_EVENT_AND_EVIDENCE_INVENTORY_001.md`.

The source review distinguishes explicit registry state transitions, externally supplied relationship/interaction evidence, H0 scenario inputs, derived observations/assessments and software diagnostics. No endogenous social-process event generator was identified in the reviewed V3 domain modules. Existing registry event strings are not yet approved stable catalogue identifiers. H0 coordination-event inputs remain scenario-supplied evidence.

No event taxonomy, recording default, user-interface arrangement or implementation is approved by this inventory.


## V3-LOG-CATALOGUE-001 — Initial user-facing event-log scope

**Recorded:** 23 December 2026  
**Status:** CONFIRMED — initial scope direction; technical catalogue/schema remains subject to review.

The user explicitly approved including the ten existing explicit registry transitions in the first user-facing event history:
- group created, member joined, member left, group dissolved;
- party created, party member joined, party member left, party closed;
- relationship episode started and ended.

These records must be labelled explicit registry state changes, not endogenous social-behaviour events. H0 supplied evidence, observations, derived summaries and diagnostics remain separately classified.

**Technical records:**  
- `docs/architecture/V3_0_2_INITIAL_EXPLICIT_REGISTRY_EVENT_CATALOGUE_PROPOSAL_001.md` (V3-ARCH-EVENT-CATALOGUE-INITIAL-001)  
- `docs/architecture/V3_0_2_PYTHON_SOURCE_SCOPE_AUDIT_FOR_EVENT_CATALOGUE_001.md` (V3-ARCH-EVENT-SOURCE-AUDIT-001)  
- `docs/public/V3_0_2_FIRST_EVENT_LOG_EXPLAINED_001.md`

Approval covers scope direction only. It does not approve the final schema, run/stream identity contract, storage, UI, recording defaults or runtime implementation.

## V3-LOG-ORDER-001 — Do not impose arbitrary event order

**Recorded:** 23 December 2026  
**Status:** CONFIRMED — semantic ordering principle.

The user explicitly instructed that the event log must not impose an arbitrary order. Events at the same simulation tick from different producer streams remain unordered relative to each other unless the model/source establishes a defensible relation. Preserve producer-local sequence separately. Any stable order required for rendering or serialization is presentation/serialization metadata only and must not be represented as model chronology, execution order or causality.

**Technical record:** `docs/architecture/V3_0_2_INITIAL_EVENT_LOG_ORDERING_AND_IDENTITY_CONTRACT_001.md` (V3-ARCH-EVENT-ORDER-ID-001).

This decision does not select a scheduler, add a global sequence, or define a universal social-interaction ordering policy.

## Change log addendum — 23 December 2026

| Version | Date | Change |
|---|---|---|
| 2.4 | 23 Dec 2026 | Records confirmed initial event-log scope and the user's explicit no-arbitrary-order rule. Technical schema, event identity details and implementation remain gated. |


## V3-ARCH-EVENT-ADAPTER-IMPL-STATUS-001 — Initial adapter implementation status

**Recorded:** 23 December 2026  
**Status:** IMPLEMENTED IN PR BRANCH; VERIFICATION PENDING.

The user approved the adapter provisions: caller-supplied `run_id` and distinct `producer_stream_id` per registry instance; relationship direction resolved from the associated `RelationshipEpisode` without changing the source API. The initial pure adapters and contract tests are now committed in PR #59:
- `implementations/python/src/registry_event_adapters.py`
- `implementations/python/tests/test_registry_event_adapters.py`
- `.github/workflows/v3-registry-event-adapters-ci.yml`

The adapter retains producer-local sequence and does not impose cross-stream order. Formatting has been corrected and the adapter files added to the Python quality workflow allow-list. Earlier CI runs failed, but job logs were unavailable; no passing test claim is made. Latest branch comparison is 218 commits ahead and zero behind `v3.0.1`; PR #59 remains open/draft and is not merged. No logging storage/UI or scheduler integration is implemented.

**Implementation status record:** `docs/architecture/V3_0_2_REGISTRY_EVENT_ADAPTER_IMPLEMENTATION_STATUS_001.md`.


## V3-ARCH-EVENT-ADAPTER-IMPL-STATUS-001 — Latest CI status correction (23 December 2026)

Fresh Actions runs on head `9ca0a3fc7d60dc140fbf715b9a4a8f41866811fe` reported failure for the focused adapter workflow (51377480662), Python Code Quality (51377480548), Python CI (51377480563), H0 CI (51377480567) and scheduler harness CI (51377480676). The queried jobs exposed no step records and their logs could not be retrieved (404). Therefore the failures cannot be attributed to adapter source/tests; neither can any tests be claimed as passed. The exact cause remains an Actions startup/reporting issue or otherwise unresolved. PR #59 remains open/draft, mergeable, unmerged; no release was made.


## V3-REV-EVENT-ADAPTER-001 — Current-head adapter source review (24 December 2026)

Static review of adapter commit `9755ffe8c7e32f23f7c790269baa76b888379cf6` found no definite source-mapping defect. The ten approved event mappings preserve producer-local sequence, source ticks, entity/membership references, party activity, relationship direction from the episode, and relationship event evidence. The adapter does not mutate registries or synthesize cross-stream order.

The current test source contains 18 functions / 27 parametrically enumerated cases. This is not an execution result. The earlier 10-test pilot applied to an earlier source snapshot only. Current-head tests, Ruff and compilation remain unverified. The review recommends additional tests for per-producer tick monotonicity, sequence gaps, distinct stream IDs for multiple instances of the same producer class, and relationship-path invalid ticks.

**Record:** `docs/architecture/V3_0_2_REGISTRY_EVENT_ADAPTER_STATIC_REVIEW_001.md`.  
**Acceptance record:** `docs/architecture/V3_0_2_EVENT_LOG_ADAPTER_ACCEPTANCE_REVIEW_001.md`.  
**Status:** source review complete; execution acceptance pending.

## V3-ARCH-EVENT-LOG-INTEGRATION-001 — Event-log integration boundary proposal (24 December 2026)

A proposed logical boundary now separates run context, producer registration, pure adapters, recording-selection gate, sink and reader/presentation responsibilities. It addresses producer identity lifecycle, incremental ingestion/retry, same-tick cross-stream non-ordering, disabled-path requirements, channel separation and sink failure/flush semantics.

The proposal does not select storage, serialization, UI, scheduler, default recording policy, buffering implementation or numeric overhead threshold. The ten-event initial registry scope and the user's no-arbitrary-order rule remain unchanged.

**Record:** `docs/architecture/V3_0_2_EVENT_LOG_INTEGRATION_BOUNDARY_PROPOSAL_001.md`.  
**Status:** proposal for later deliberation; no additional implementation authorised.


## Change log addendum — 24 December 2026

| Version | Date | Change |
|---|---|---|
| 2.5 | 24 Dec 2026 | Adds current-head adapter static review, execution-acceptance boundary, refined source-channel classification and proposed event-log integration responsibilities. No new implementation or technology decision approved. |


## V3-RNG-01-ODP-001 — Run-owned deterministic random streams (26 December 2026)

**Status:** OWNER-APPROVED on 26 December 2026; RNG-D1 through RNG-D5 approved without amendment.

The owner-decision packet [V3 RNG-01 — Run-Owned Deterministic Random Streams: Owner Decision Packet 001](../architecture/V3_RNG_01_OWNER_DECISION_PACKET_001.md) proposes five decisions:
- RNG-D1: per-run ownership and injection into all stochastic V3 operations;
- RNG-D2: deterministic named streams derived from stable semantic labels and explicit integer index paths;
- RNG-D3: Philox4x64-10 as the initial normative bit generator with a versioned V3 derivation schema;
- RNG-D4: immutable versioned RNG snapshots and language-neutral conformance vectors;
- RNG-D5: caller-supplied seed by default; explicitly requested entropy mode with the generated 128-bit seed recorded before the first draw.

The project owner explicitly accepted all five recommendations without amendment: Philox4x64-10; per-run ownership and injection; call-order-independent named semantic streams; immutable versioned RNG snapshots and language-neutral vectors; caller-supplied unsigned 128-bit seed by default with explicit, recorded OS entropy mode. Implementation is authorised within the packet's scope. V2 remains unchanged. Full simulation checkpoint/restore and live scheduler switching are separate contracts.

## V3 runtime lifecycle merge confirmation — 26 December 2026

PR #69 was merged by the project owner into `v3.0.3` at `18c79f878b86573051dede939675ab2faacca772`; its development branch was deleted. This supersedes the earlier open/unmerged PR status in the review programme. RUN-D1 through RUN-D8 remain approved. The merge does not approve RNG-D1 through RNG-D5.


## V3-RNG-01-ODP-001 — Owner approval and initial implementation (26 December 2026)

**RNG-D1 through RNG-D5 are APPROVED without amendment.** The exact accepted decisions and canonical derivation/snapshot encodings are recorded in [V3 RNG-01 Owner Decision Packet 001](../architecture/V3_RNG_01_OWNER_DECISION_PACKET_001.md).

The initial pure-Python implementation is committed on `v3.0.3-rng-01-owner-decision`:
- `implementations/python/src/run_rng.py` — Philox4x64-10, per-run named streams, explicit seed provenance, immutable snapshots and restore.
- `implementations/python/tests/test_run_rng.py` — conformance, isolation, validation, snapshot/restore and entropy tests.
- `implementations/python/tests/fixtures/v3_rng_vectors_v1.json` — reference and project vectors.

**Verification:** GitHub Actions pending. Runtime/model injection, run-manifest integration and performance benchmarking remain follow-on implementation tasks. No V2 changes; no full simulation checkpoint/restore or live scheduler switching is included.


### RNG-01 verification checkpoint — 26 December 2026

Latest head `1371c87239ff6c7ca2769cbc09b97eadcb973e05`: Ruff run `51949611746` passed; Python CI run `51949611773` remained in progress. The preceding head passed 814 tests and compileall, with 100% coverage only for configured V2 targets. The latest pending run includes duplicate-JSON-key rejection coverage. PR #70 remains draft and unmerged.


### RNG-01 first-slice verification — 26 December 2026

Implementation/test commit `1371c87239ff6c7ca2769cbc09b97eadcb973e05`: Python CI `51949611773` passed (815 tests, compileall); Python Code Quality `51949611746` passed (Ruff lint/format). Coverage is 100% only for configured V2 targets, not the RNG module. Subsequent branch commits changed documentation only. Runtime/model injection and run-manifest integration remain follow-on work.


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

PR #70 remains open and unmerged. The project owner retains review and merge authority. Full simulation checkpoint/restore, live scheduler switching, and model-specific stochastic call sites remain separate follow-on work.


### Final PR-head verification — 26 December 2026

Verified against PR #70 head `22f54c28dd696294884c61148d0e4b830e201760`:
- All seven GitHub Actions checks completed successfully: Python CI, Python Code Quality/Ruff, Mesa-style hybrid adapter contract, engine-level hybrid adapter contract, MASON-style event scheduler contract, Collective Action H0 contract, and the non-gating RNG descriptive benchmark.
- Python CI reports **839 passed in 35.44s**, compileall passed, and the configured coverage gate reported 100.00% line and branch coverage for its configured V2 targets. The Python command explicitly excludes `tests/test_scheduler_experiment.py` and `tests/test_scheduler_adapters.py`; the separate adapter/contract workflows listed above passed. The coverage percentage is not a claim of 100% coverage for the new RNG/runtime modules.
- Ruff lint and formatting passed.
- The RNG benchmark completed with 50,000 operations and five repeats and uploaded artifact [v3-rng-benchmark-22f54c28dd696294884c61148d0e4b830e201760](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/51955085509/artifacts/17915200596). Reported approximate throughput: reused stream 304,820 draws/s; named-stream lookup plus draw 145,339 operations/s; per-entity stream creation plus draw 70,259 operations/s; materialised-stream snapshot JSON 183,856 operations/s. These are descriptive, machine-dependent measurements, not scheduler rankings or timing gates.
- PR #70 remains open, draft, and unmerged. The project owner retains review and merge authority. Full simulation checkpoint/restore, live scheduler switching, and future model-specific stochastic call-site adoption remain outside this completed implementation slice.



## V3 checkpoint and restore contract proposed — 26 December 2026

Following the owner-confirmed merge of PR #70 (RNG-01) into `v3.0.3`, the next recommended foundational work is full simulation checkpoint/restore. The owner-decision packet is `docs/architecture/V3_CHECKPOINT_RESTORE_OWNER_DECISION_PACKET_001.md` (V3-ARCH-CHECKPOINT-RESTORE-001), prepared on branch `v3.0.3-checkpoint-restore-contract` from the merged baseline.

The packet proposes CR-01 through CR-09: exact same-scheduler continuation; safe-point-only capture at completed advancement boundaries; complete model/scheduler/RNG/provenance state; explicit versioned state codecs with no pickle; same-scheduler restore only in this scope; explicit serialisable process-state protocols; fail-closed validation and provenance; atomic local-file persistence behind a storage boundary; and independently versioned schemas. It includes a five-scheduler capability assessment, staged implementation plan and verification programme.

**Status: proposed; owner decisions requested; implementation not authorised.** The current five scheduler registrations all report state export/import unsupported. Arbitrary Python generator continuations are not portably serialisable; the proposal recommends explicit process state machines rather than generator-frame serialisation. Live scheduler switching and cross-scheduler migration remain separate work.


## V3 checkpoint/restore implementation progress — 26 December 2026

The owner approved CR-01 through CR-09. Implementation has begun on branch `v3.0.3-checkpoint-restore-foundation`, based on the merged `v3.0.3` baseline. The initial code slice adds `implementations/python/src/checkpointing.py` (versioned canonical JSON envelope, SHA-256 integrity validation, strict field/state validation, and atomic file persistence) and `implementations/python/tests/test_checkpointing.py` (round-trip, tamper, schema, duplicate-key, invalid-state and storage tests).

The first Ruff run identified formatting only in the new test file; that correction was pushed. At the latest check, Python tests and Ruff were queued for commit `cc23a0d701b062189965b6394a26c673a78f553a`. No test pass is claimed yet. Runtime capture/restore integration, scheduler state codecs, per-scheduler continuation support, and exact uninterrupted-versus-restored equivalence tests remain outstanding. No PR has been opened; the work will be submitted only when independently tested and review-ready.


### Checkpoint/restore foundation progress — explicit component codecs

Added `StateCodecRegistry` to `implementations/python/src/checkpointing.py`. Codecs are registered under stable component IDs and explicit schema versions; encoding requires an exact component set, and decoding fails closed for missing/extra components, malformed records, or incompatible schema versions. Added focused tests for round-trip, duplicate registrations, exact component sets and schema mismatch. This remains a codec infrastructure layer only: it does not imply that model state or any scheduler adapter is yet exportable/importable. Runtime capture/restore and scheduler continuation remain outstanding. CI must pass on the final branch head before this work is considered verified.


### Checkpoint/restore — first scheduler-specific state-transfer slice (26 December 2026)

Implemented explicit state export/import for the fixed-step scheduler prototype:
- FixedStepABM.export_state() exports a versioned, JSON-compatible scheduler record containing the tick, started/failed flags and ordered process identity/stage/registration metadata. It rejects export during execution or after failure.
- FixedStepABM.import_state() validates the schema, tick and exact re-registered process identity/order before restoring the tick and closing registration.
- FixedStepSchedulerBackend exposes these operations and its registration now accurately advertises export/import support.
- Added adapter tests for exact tick continuation using freshly re-registered processes, process-registration mismatch rejection, failed-scheduler export rejection and capability reporting.

This is scheduler-owned state only. It does not serialise process objects or authoritative model state. The process provider must rebuild compatible processes from separately restored model state; explicit model codecs and runtime-level checkpoint/restore are still required before an end-to-end run can be checkpointed or restored. The other four scheduler adapters remain unsupported. No claim of full checkpoint/restore capability is made.

Verification at the time of this record: the prior codec-foundation head 0a7490310fb67c690f785e5b204799aff1bb4ae3 passed its H0 contract workflow. On implementation head 104a6818fd9129da2f45f5644cf1a874100a1c21, GitHub Actions test and ruff checks were still in progress; no pass is claimed for this new slice. No PR has been opened and no merge has occurred.


### Checkpoint/restore — runtime capture and fixed-step restore integration (26 December 2026)

The checkpoint foundation now includes runtime-level capture and restore operations:
- `SchedulerRuntime.checkpoint_run()` captures only while a run is running or paused and holds the per-run mutation lock, so capture cannot overlap a runtime advancement. It requires the selected scheduler registration to advertise export support, requires a callable backend exporter, checks the runtime/backend tick agreement, and encodes the exact named model-component set through `StateCodecRegistry`.
- Captured envelope content includes explicit model component payloads, scheduler state, canonical RNG snapshot and run manifest/config fingerprint. The existing `AtomicCheckpointStore` provides the portable file persistence boundary.
- `SchedulerRuntime.restore_checkpoint()` validates the scheduler selection, config fingerprint, run manifest and RNG descriptor; decodes model components through registered codecs; rebuilds application model state through a caller-supplied factory; initializes a fresh backend; imports scheduler state; checks the restored tick; and publishes the restored run in `paused` state. The caller must explicitly resume it.
- Added runtime tests for supported/unsupported capture and incomplete codec sets, plus a fixed-step end-to-end test comparing restored continuation with an uninterrupted run and checking the next RNG word for exact continuation. Added a configuration-mismatch rejection test.

The fixed-step adapter is currently the only scheduler declaring both state export and import. The other four adapters remain fail-closed and cannot yet be restored. Application model state remains application-owned: each model must provide explicit codecs and a state reconstruction factory. The restore API intentionally does not use pickle or serialize executable process objects.

Verification: Ruff lint passed on commit `b5120e14d17b8cec79a615329107925e64427f9b`, but its changed-file format check identified one extra blank line in the fixed-step restore test; that was corrected in commit `f7a8f47d064cc1c6ed5e26549a166b1e970136b7`, whose Ruff check passed. The full Python test workflow on that head was still running at the time this record was written. No full-suite pass is claimed until that workflow completes. No PR has been opened and no merge has occurred.


### Checkpoint/restore — versioned process codecs and hardened runtime restore (26 December 2026)

The fixed-step continuation contract has been tightened beyond scheduler registration identity. Every fixed-step process must now provide `export_state()`, `import_state()` and a non-empty `state_schema_version`. The scheduler records each process's versioned JSON-compatible state together with its identity, stage and registration order. Export fails closed if any process lacks this explicit contract or returns invalid state. Restore validates the complete process set and schema versions before applying process state. Tests cover process-owned state continuation, missing codecs, schema mismatch and malformed registration metadata.

Runtime capture now requires both export and import to be declared by the scheduler registration and both methods to exist on the backend; a checkpoint cannot be created for a scheduler that cannot restore it. Runtime restore checks the selected scheduler is registered and import-capable before invoking the model-state factory. It validates canonical duplicate-free run-manifest JSON, the configuration fingerprint, RNG snapshot/manifest agreement, and RNG seed origin/root seed against the supplied configuration. A successful restore is registered under the original run ID in `paused` state; the caller explicitly resumes it. Restore rejects duplicate run IDs and closes a partially initialized backend on failure.

Verification on commit `e0e4e7e04acbcca5cc8dc1b8fe0c7ec49c4a281f`: GitHub Actions Ruff passed; the full Python test suite passed **870 tests**, with **100.00% line coverage and 100.00% branch coverage**. The subsequent runtime hardening and unregistered-scheduler test are committed on the current branch head `4a6d63fe7d10edc1d61b6035ad9274a15f0191c3`; its Ruff and test workflows were queued at the time of this record, so their results are not yet claimed. The prior 870-test pass does not include those latest commits.

The fixed-step scheduler is the only scheduler currently declaring checkpoint export/import. Its process providers must implement the explicit per-process state contract. The SimPy generator scheduler and the other event/hybrid adapters remain unsupported until their event/process continuations can be represented portably without serialising Python callbacks or generator frames. Runtime-level capture/restore is therefore integrated but currently usable only with the fixed-step adapter and compatible model codecs. No PR has been opened and no merge has occurred.


### Checkpoint/restore verification update — 26 December 2026

The current implementation branch head `e2ecb6c657fa7e33e045206da096776138bd8284` has now passed both GitHub Actions checks: Ruff lint/format and the complete Python test workflow. The workflow reports **872 passed**, **100.00% line coverage**, and **100.00% branch coverage**. This includes the OS-entropy checkpoint test, which verifies restoration of the generated root seed and exact next-word continuation, as well as the versioned fixed-step process state and runtime restore validation tests.

The decision register was read back after its previous update; this entry records the completed verification. The current branch remains `v3.0.3-checkpoint-restore-foundation`, based on `v3.0.3`. A repository query confirmed no pull request exists for this branch. No PR has been opened and no merge has occurred; the implementation is still limited to the fixed-step scheduler plus explicit application model codecs. Other scheduler adapters remain unsupported for checkpoint/restore.

### Checkpoint/restore — cross-scheduler capability matrix and next design gate (26 December 2026)

Added `implementations/python/tests/test_checkpoint_scheduler_capabilities.py`. The new parameterised checks assert the declared checkpoint export/import capability for all five scheduler registrations and verify that the runtime registry exposes those capabilities accurately without changing the default scheduler or ranking the alternatives.

The verified declarations are:
- Fixed-step: export and import supported.
- SimPy process, MASON event, Mesa hybrid ABM, and engine hybrid: export and import not supported.

Commit: `59bc5ee9ea6cbcf3e5bc75cd83442276e9ff4b30`. GitHub Actions Python Code Quality run `51975394802` was queued at the time of this update; test and lint success is not yet claimed.

**Decision required before extending the four unsupported adapters:** an adapter-specific portable continuation design must define how pending events/processes are represented without serialising executable callbacks or Python generator frames. The design needs to settle stable event/process identifiers, callback/provider re-registration and compatibility validation, per-process state schemas, pending-event ordering and cancellation/rescheduling state, and the boundary between scheduler-owned and model-owned state. This would add or materially refine public continuation contracts beyond the already-approved fixed-step implementation slice. No such API or adapter implementation will be introduced until a concrete proposal is presented and approved.

While that decision is pending, implementation can continue on independent validation: capability declaration tests, fail-closed runtime behaviour for unsupported adapters, fixed-step restore negative-path coverage, and documentation/CI verification. No PR has been opened and no merge has occurred.

### Checkpoint/restore — unsupported-adapter fail-closed tests and CI correction (26 December 2026)

Expanded `test_checkpoint_scheduler_capabilities.py` to exercise the runtime boundary, not just metadata: each of the four adapters that does not declare both export and import support is now instantiated and started, and `SchedulerRuntime.checkpoint_run()` must reject capture with `ADAPTER_CONTRACT` before attempting model-state encoding.

The first run exposed a test-harness mistake: scheduler capability enumeration belongs to `SchedulerRegistry`, not `SchedulerRuntime`. The same run also identified a Ruff formatting issue after the additional parameterised test was appended. Both were corrected. The failed runs are retained as useful validation evidence; they are not represented as passing checks.

Current branch head: `8edc61ffadea6e201e7f79e3be510b56de097e42`. GitHub Actions Python CI run `51975632436` and Python Code Quality run `51975632434` were queued/in progress at the time of this entry. No passing result is claimed until both finish on the current code. The earlier capability-matrix run on `59bc5ee9ea6cbcf3e5bc75cd83442276e9ff4b30` passed Python Code Quality; its Python CI failed because of the incorrect test-harness API reference, which has since been corrected.

No production runtime or scheduler implementation was changed in this slice. No PR has been opened and no merge has occurred.

### Checkpoint/restore — capability test API and formatting corrections (26 December 2026)

The capability enumeration test now reads from `SchedulerRegistry.available_schedulers()`, the actual public registry API. The four fail-closed runtime tests also pass in the full Python CI run on the preceding code head `8edc61ffadea6e201e7f79e3be510b56de097e42`: **882 tests passed**, with **100% statement/branch coverage for the configured coverage scope**, and Python source/test compilation passed. That run included the correct registry API call; its Ruff formatting check still identified one extra/missing blank-line formatting issue.

The spacing was corrected in commit `649ae3ff66fc410186aff3bc534b650fbd01581c`. Python Code Quality run `51975755500` passed on that exact code head. Python CI run `51975755498` was still running at the time of this record; the 882-test result from `8edc61f` is evidence for the same functional code but is not substituted for the final-head run. The current branch head at this point is `649ae3ff66fc410186aff3bc534b650fbd01581c`.

The previous entry's statement that the head was `8edc61f` and both checks were pending is historical and superseded by this update. The portable event/process continuation design decision remains outstanding as recorded above. No PR has been opened and no merge has occurred.

### Checkpoint/restore — final capability-test verification (26 December 2026)

Final verification has completed on implementation commit `649ae3ff66fc410186aff3bc534b650fbd01581c`:
- Python CI run `51975755498`: **success**.
- Python Code Quality / Ruff run `51975755500`: **success**.
- The Python CI job completed tests, compilation and coverage upload. The preceding functional run on `8edc61f` reported **882 passed** and 100% statement/branch coverage in the configured scope; the final code-head run also passed.
- The documentation-only decision-register update is recorded separately from the verified implementation commit.

The active branch remains `v3.0.3-checkpoint-restore-foundation`; there is still no PR and no merge. The only currently checkpoint-capable adapter is fixed-step. The four unsupported adapters are now covered by explicit capability-declaration and fail-closed runtime tests. Portable continuation design and owner approval are still required before implementing checkpoint support for those four adapters.

### Checkpoint/restore — restore failure cleanup and duplicate identity validation (26 December 2026)

Added two runtime-level regression tests in `implementations/python/tests/test_scheduler_runtime.py`:
- If scheduler-state import raises during restore, the partially initialized backend is closed and no run is published into the target runtime.
- If the checkpoint run ID is already present in the target runtime identity map, the newly initialized restore backend is closed and the existing record is not replaced.

The test suite passed with **884 tests** and 100% statement/branch coverage in the configured scope on functional commit `8e103519853367b2ee39f6a6232372634df3cdb4` (Python CI run `51977312059`). That commit's Ruff check exposed a remaining formatting issue in the second test setup; the setup was reformatted in commit `093f6d50e682c6a866db5f1eb18182f610de9802`. Ruff / Python Code Quality passed on that latest implementation commit (run `51977407785`). Its Python CI run `51977407807` was still in progress when this entry was written. Therefore the 884-test result is verified for the immediately preceding functional code, while final-head Python CI is pending.

No production runtime changes were required. No new public API or scheduler contract was introduced. No PR has been opened and no merge has occurred. The portable continuation design decision for the four unsupported schedulers remains outstanding.

### Checkpoint/restore — final verification of restore-cleanup tests (26 December 2026)

Final implementation commit `093f6d50e682c6a866db5f1eb18182f610de9802` passed:
- Python CI run `51977407807`: **success**, **884 passed**, 100% statement/branch coverage in the configured scope, source/test compilation and coverage artifact upload completed.
- Python Code Quality / Ruff run `51977407785`: **success**.

The subsequent decision-register-only commit records this completed verification. The new tests cover partial-backend cleanup after import failure and preservation of an existing runtime record when a duplicate checkpoint run ID is rejected. The implementation branch still has no PR and no merge. The separate portable-continuation design and approval gate for the four unsupported adapters remains open.

### Checkpoint/restore — scheduler tick mismatch rejection (26 December 2026)

Added a further restore regression test: when a backend accepts the scheduler-state import call but reports a tick different from the checkpoint envelope, restore must reject it, close the partially initialized backend, and leave no run published under the checkpoint ID.

Verification on implementation commit `f4c4580aa346f453e3a4ff660a1634ee17a1f7e3`:
- Python CI run `51977754421`: **success**, **885 passed**, 100% statement/branch coverage in the configured scope, compilation and coverage upload completed.
- Python Code Quality / Ruff run `51977754221`: **success**.

The preceding run on `396f60938be3a40f148cad92a277da4302b58ee5` also passed 885 tests; its only failure was Ruff's requested module-level blank-line formatting, corrected in `f4c4580`. The tick-mismatch regression itself was included in the passing 885-test run. No production code or public contract changed. The four-adapter portable continuation design remains a separate approval gate.


## Checkpoint/restore validation follow-up — 2026-12-26

The approved CR-01–CR-09 implementation remains within its approved scope. This follow-up adds regression coverage only; it introduces no new public API or scheduler-state contract.

- Runtime restore must reject and clean up a backend that reports `failed=True` after scheduler-state import, without publishing a run.
- Runtime restore must reject a backend that lacks callable `import_state()`, even if its registration declares import support; the partially constructed backend is closed and no run is published.
- Fixed-step restore validates the complete process-record set before invoking any process importer. A malformed later process record must leave all earlier process-owned state untouched.
- These tests are committed on `v3.0.3-checkpoint-restore-foundation`; GitHub Actions Python CI, Ruff and the fixed-step scheduler workflow were queued at the time of this register update. Results must be checked before review-readiness is claimed.

No additional owner decision is needed for these regression tests. The outstanding owner decision remains the design of portable, versioned event/process continuation state for SimPy process, MASON event, Mesa hybrid ABM and engine hybrid schedulers. No implementation of those new public contracts is authorised until that proposal is presented and approved.


### Final CI verification for the 2026-12-26 follow-up

The regression-test and formatting changes are verified on code commit `9948817587db86e3d78641bcf9e137f7cc880ad3`:

- Python CI run `51979714247`: success; 888 tests passed; configured coverage scope reports 100% line and 100% branch coverage; compilation and coverage artifact upload succeeded.
- Python Code Quality run `51979714248`: success; Ruff lint and formatting checks passed.
- Fixed-Step ABM workflow run `51979714258`: success; Ruff lint/format, 17 fixed-step contract tests and compilation passed.

The branch remains a development branch. No pull request was opened and no merge was performed. The only pending owner decision is the separate portable event/process continuation-state contract for the four currently unsupported schedulers.


### Atomic checkpoint-store failure-path validation — 2026-12-26

A further no-contract-change test pass covers failure handling in `AtomicCheckpointStore`:

- The success-path temporary-file assertion now matches hidden same-directory temporary files (the store deliberately prefixes them with a dot).
- If `os.replace` fails, the previous checkpoint remains readable and the temporary file is removed.
- If file `fsync` fails before replacement, the previous checkpoint remains readable and the temporary file is removed.

Verification on code commit `07b00076b8a2e8298a973f79d21c7f33e2465e5c`:
- Python CI run `51980060698`: success; 890 tests passed; configured coverage scope reports 100% line and branch coverage; compilation and coverage upload succeeded.
- Python Code Quality run `51980060713`: success; Ruff lint and formatting checks passed.

These additions are tests only. They do not change the checkpoint-store implementation or introduce a new public contract.

### Checkpoint JSON object-key validation — 27 December 2026

A further validation audit identified a portability hazard: Python's JSON encoder silently converts non-string dictionary keys (for example, integer and boolean keys) into strings. That can alter the identity of model or scheduler state during checkpoint serialisation while still producing valid JSON and a matching integrity digest.

The approved explicit-JSON checkpoint boundary now rejects non-string object keys recursively, including keys nested inside lists. The same rule is enforced for fixed-step process state on both export and import. Regression tests cover checkpoint model state, nested codec payloads, fixed-step process export, and fixed-step process import; the import test confirms rejection occurs before process state or scheduler lifecycle state is mutated.

Implementation commits:
- 5acb7ce59b61348bc918518575e7227a7f7a5064 — checkpoint envelope and codec validation.
- dade5ceb91a3474706e7f3fe0c49cb968a38ed1a — checkpoint/codec regression tests.
- bd7428605b02b0de095bfdd53668dbca8fce6a44 and 0c0cbabdfa82b6c1406d29578e60803be6b94a7d — fixed-step validation implementation.
- e8aeb392ae8b58e41679626efd3f2a21f0d872ca — fixed-step regression tests.
- de987770f9e67f355e46cdb729e4d07184e46a29 and bcfe6e5042a923f162bf420fb83d8ec6c8d63c22 — formatting corrections.

Final verification on branch head 552cc92bddc0aab69669529b603a259ceda2fdab:
- Python CI run 51980823296: success; 896 tests passed; configured coverage scope reports 100.00% line and branch coverage; compilation and coverage artifact upload succeeded.
- Python Code Quality run 51980823212: success; Ruff lint and formatting passed.
- Fixed-Step ABM workflow run 51980823211: success; formatting/lint, fixed-step contract tests, and compilation passed.

The first attempts exposed formatting-only failures in the new files; these were corrected and the final-head workflows above passed. No new public API was added. The fixed-step scheduler remains the only scheduler adapter declaring checkpoint export/import. The portable event/process continuation design for SimPy, MASON, Mesa hybrid, and engine hybrid remains an owner-approval gate. No PR has been opened and no merge has occurred.
### Portable scheduler continuation-state design — owner approval received 27 December 2026

The owner has approved proceeding with the portable continuation-state design previously identified as an approval gate. The approved direction is recorded in `docs/architecture/V3_PORTABLE_SCHEDULER_CONTINUATION_STATE_CONTRACT_001.md`.

The contract requires stable process/event identities, a versioned callback registry and JSON payloads, preservation of deterministic queue ordering and pending-event lifecycle (including cancellation/rescheduling), and scheduler-specific process state. SimPy generator frames remain explicitly non-serialisable: checkpoint support must use a logical-process protocol and registered factories, while arbitrary generator providers remain unsupported.

Implementation began with a shared callback registry and tests in `implementations/python/src/callback_registry.py` and `implementations/python/tests/test_callback_registry.py`. This is a foundation only; no scheduler adapter has yet been enabled for checkpoint export/import by this work. Capability flags must remain false until each adapter passes exact-continuation and failure-path tests.

All five schedulers remain supported alternatives. This approval does not select a preferred scheduler, change the default, or authorise live scheduler switching. Same-scheduler restore remains the rule.

### Portable MASON event-queue foundation — 27 December 2026

Implemented the first scheduler-specific slice of the approved portable continuation design in `implementations/python/src/portable_mason_scheduler.py`, with focused tests in `implementations/python/tests/test_portable_mason_scheduler.py`.

The new `PortableMasonEventScheduler` subclasses the existing deterministic event scheduler and adds registry-bound one-off and recurring event scheduling. Its versioned export records model time, next event and insertion-sequence counters, and each pending event's stable ID, scheduled time, priority, insertion sequence, generation, recurring interval, and callback ID/schema/payload. Restore validates the complete event set and resolves every callback factory before constructing the new scheduler; it rebuilds the heap from logical records rather than serialising heap internals. Export fails closed if any pending event was scheduled through the legacy arbitrary-callable API. Rescheduling retains the registered callback binding; cancellation removes the pending binding.

The new tests cover deterministic order and trace continuation, recurring events, rescheduling metadata, cancellation, unregistered callbacks, duplicate identities/sequences, invalid counters, past-due records, and unknown callback identities.

CI configuration now includes the new portable scheduler and callback-registry files in the MASON-specific workflow and the Python Ruff allow-list. This is an implementation foundation, not yet adapter-level checkpoint capability: `MasonEventSchedulerBackend` and its registry still advertise export/import as unsupported. The adapter integration and runtime exact-continuation tests remain outstanding, and no capability flag is to be enabled until those pass.

The implementation commit is `36cbe1f6985ef4d178dba8382f46c9f7753ea5c0`. CI has not yet been verified on this new head. No PR has been opened and no merge has occurred.


### Portable MASON event-queue foundation — verification and corrections (27 December 2026)

The first MASON portable-queue test run exposed an incorrect assertion in the test itself: it compared the restored suffix with the uninterrupted run's entire trace, including the event already executed before the checkpoint. The test now captures the pre-checkpoint prefix and verifies that the uninterrupted trace equals that prefix plus the restored continuation suffix. This is the correct exact-continuation comparison.

The initial implementation checks also exposed one unused import and Ruff formatting differences. These were corrected. The earlier failed runs are retained as validation history; they are not treated as successful checks.

Verification on implementation commit `241d383e7c3c4ad61b71edbda48aa45082bf8cc0`:
- Python Code Quality / Ruff run `51984976951`: success; V3 lint and changed-file formatting passed.
- V3 MASON event scheduler workflow run `51984976930`: success; lint, formatting, focused event/callback/portable-queue tests, and compilation passed.
- Python CI run `51984910711` on immediately preceding functional commit `2acae615b2427ac385d661890a6170478ddeabea`: success; all tests and source/test compilation passed. That commit contained the same functional test correction; the subsequent `241d383` change only applied Ruff's requested line wrapping to two test calls.
- Python CI run `51984976956` for exact head `241d383` was still in progress when this entry was written. Its final-head result is therefore not claimed.

The portable MASON scheduler remains a standalone scheduler-level implementation. The runtime adapter has not yet been integrated with it, and the MASON registration continues to declare checkpoint export/import unsupported. No scheduler capability has been enabled. The next integration step must address run-scoped callback-factory binding so restored callbacks act on the correct run's model state; exact runtime-level continuation tests must pass before capability flags can change.

All five scheduler prototypes remain supported alternatives; no default, ranking, or live-switching decision has changed. No PR has been opened and no merge has occurred.


### Final Python CI result for portable MASON queue foundation — 27 December 2026

The exact implementation commit `241d383e7c3c4ad61b71edbda48aa45082bf8cc0` has now completed Python CI successfully: run `51984976956` passed **913 tests**, source/test compilation, and coverage artifact upload. This closes the pending result recorded above. Together with the successful Ruff run `51984976951` and MASON-specific workflow `51984976930`, all three required CI workflows passed on the exact implementation commit. The subsequent decision-register-only commit does not change implementation code.


### Portable scheduler continuation — MASON, Mesa hybrid, and engine hybrid verified (27 December 2026)

The approved portable continuation design has now been implemented for three of the four previously unsupported scheduler adapters. The shared callback registry and each adapter's portable mode are run-scoped; callback factories bind to the current run's model state. Portable modes accept registered callback IDs, schema versions and JSON-compatible payloads only. They reject arbitrary Python callbacks. The legacy provider modes retain their existing behaviour and continue to advertise checkpoint export/import as unsupported.

**MASON event scheduler**
- Added `PortableMasonEventScheduler` with versioned logical event records, preserving event identity, time, priority, insertion sequence, generation, recurring interval, and registered callback binding.
- Queue reconstruction uses logical event records, not serialised heap internals.
- Runtime exact-continuation tests compare uninterrupted runs with checkpoint/restore at split ticks 1, 2 and 3.
- MASON workflow `51987430008`: success, 60 focused tests passed.
- Full Python CI run `51987430001`: success, 926 tests passed.

**Mesa hybrid ABM scheduler**
- Added `PortableHybridABM` with stable process identity/name, stage, registration order, process step index, versioned process-owned state and next activation time/priority/sequence/generation.
- Registered irregular events share the callback-registry record format. Restore validates the complete process set and callback factories before importing process state and rebuilding the combined queue.
- Runtime exact-continuation tests cover split ticks 1, 2 and 3.
- Mesa workflow `51987827701`: success, 25 focused tests passed.
- Full Python CI run `51987827563`: success, 926 tests passed.

**Engine hybrid scheduler**
- Added `PortableEngineHybrid` with stable time-advance process identity/order, versioned process-owned state, model time, integration step, next integration boundary and registered pending-event records.
- Restore validates the integration configuration, all process records and callback factories before restoring process state and rebuilding the event queue.
- Runtime exact-continuation tests cover split ticks 1, 2, 3 and 4, including event-time splitting between integration boundaries.
- Engine workflow `51988669944`: success, 40 focused tests passed.

**Combined verification on the current implementation line**
- Python CI run `51988639522`: success, **934 tests passed**, source/test compilation and coverage upload succeeded.
- Python Code Quality run `51988639529`: success; Ruff lint and formatting passed.
- Engine-specific workflow `51988669944`: success; lint, formatting, focused tests and compilation passed.

Capability reporting is conditional. Each adapter advertises export/import support only when configured with its portable callback-registry factory; legacy callback-provider modes remain unsupported. Mesa and engine portable initialization also verifies that each registered process implements the versioned state export/import protocol. This keeps capability claims tied to the actual portable mode rather than enabling them for arbitrary legacy providers.

**Still outstanding:** SimPy's logical-process protocol. Generator frames remain non-serialisable; ordinary arbitrary-generator execution remains available but checkpoint capability must stay false until the explicit protocol and exact-continuation tests are complete.

The five schedulers remain supported alternatives. No scheduler ranking, default change, or live switching has been introduced. Restore continues with the same scheduler. The current branch remains a development branch; no PR has been opened and no merge has occurred.


### Portable scheduler continuation — SimPy logical-process protocol completed (27 December 2026)

The approved checkpoint/restore implementation sequence has now reached the SimPy adapter. The four non-fixed-step adapters have portable modes, while the fixed-step adapter already supports explicit process-state export/import. All five scheduler prototypes therefore have a checkpoint-capable path, subject to the capability conditions below.

**SimPy logical-process implementation**
- Added `implementations/python/src/logical_process_des.py` with `LogicalProcessFactoryRegistry`, the explicit `LogicalProcess` state-machine protocol, `ProcessComplete`, and `LogicalProcessEnvironment`.
- Stable process IDs and process-type IDs are separate. Factories are registered by process type and factory schema version, and receive the run context, environment, process ID and portable factory payload.
- Process state is versioned and exported/imported through explicit methods. A logical process resumes with a value and current tick, then returns a timeout, event wait, or completion result.
- The environment records runnable/timeout/event-wait/completed suspension state, timeout wake times, queue sequences, resume payloads, event IDs, triggered values, and ordered waiter IDs.
- Restore cross-validates process suspensions against event waiter order, checks provider process definitions and factory schemas, stages event records for factory rebinding, and publishes restored process/queue state only after factory construction and process-state import succeed.
- Generator frames, closures and arbitrary callables are never serialised. Existing generator-based SimPy-style execution remains available but advertises checkpoint export/import as unsupported.
- Adapter capability flags are enabled only when a run-scoped logical-process factory registry is configured.

**SimPy verification**
- SimPy-specific workflow `51990338347`: success; 42 focused tests passed, including multiple checkpoint split points, timeout suspension, event waiting, triggered event state/value, resume payloads and deterministic waiter order.
- Python Code Quality `51990338361`: success; Ruff lint and formatting passed.
- Python CI `51990338362`: success; **941 tests passed**, source/test compilation and coverage upload succeeded.

**Overall checkpoint/restore status**
- Fixed-step: explicit process state export/import supported; processes must implement the versioned state protocol.
- MASON: portable registered callback mode supports event queue export/import; legacy arbitrary-callback mode remains unsupported.
- Mesa hybrid: portable registered callback mode supports process/event state; processes must implement the versioned process-state protocol.
- Engine hybrid: portable registered callback mode supports process/event state and integration-boundary continuation; processes must implement the versioned process-state protocol.
- SimPy: portable logical-process factory mode supports process/event continuation; legacy generator mode remains unsupported.

All five schedulers remain supported alternatives. Restore continues with the same scheduler. No scheduler ranking, default change or live switching has been introduced. The development branch remains unmerged and no PR has been opened.


## 16. Live scheduler switching — architectural requirement and proposed contract (27 December 2026)

### Confirmed architectural requirement

The project requirement is that all five scheduler prototypes remain supported alternatives, users can select a scheduler when creating a run, and users can switch the scheduler of an active run. Scheduler selection is per run; the architecture must not select a winner or silently change the configured default. This records the architectural requirement only; it does not approve the detailed API, transfer protocol, pair compatibility, or implementation.

**Status:** CONFIRMED — ARCHITECTURAL REQUIREMENT; detailed contract and implementation pending.  
**Affected documents:** scheduler runtime architecture; adapter contracts; transfer schema; pairwise compatibility matrix; API and conformance tests; V3-DOC-007.

### Proposed owner decision packet

- **Document ID:** V3-SWITCH-001
- **Title:** V3.0.3 Live Scheduler Switching — Owner Decision Packet 001
- **Location:** `docs/architecture/V3_LIVE_SCHEDULER_SWITCH_OWNER_DECISION_PACKET_001.md`
- **Branch:** `v3.0.3-live-scheduler-switch-contract`
- **Status:** PROPOSED — owner decision required; no switching implementation authorised.
- **Purpose:** Define runtime-owned switching API, safe-point semantics, versioned transfer envelope, RNG/model-state continuity, directed 20-pair capability matrix, two-phase atomic transfer, failure semantics, acceptance tests and implementation tasks.
- **Dependencies:** merged runtime lifecycle (PR #69), RNG-01 (PR #70), and portable same-scheduler checkpoint/restore (PR #72).
- **Boundary:** same-scheduler checkpoint/restore does not imply cross-scheduler transfer. No source/target pair is declared supported by this proposal.

### Owner decisions outstanding

SW-D1 through SW-D11 in V3-SWITCH-001 remain PENDING. They cover API shape, safe-point and concurrency rules, model/RNG continuity, transfer format, directed capability mapping, exact semantic fidelity, two-phase commit/rollback, lifecycle-state handling, SimPy generator limits, audit/diagnostics, and gated implementation. No code changes are authorised until the owner approves the relevant decisions.

### Checkpoint/restore integration status correction

PR #72 was merged by the project owner into `v3.0.3` at `59e29b78ef3a7957cebfa6e0a9812f78bf050aee`; its feature branch was deleted. The portable continuation implementation supports same-scheduler restore conditionally across all five scheduler paths. This does not enable live switching. The next decision gate is V3-SWITCH-001.


### Owner feedback — scheduler-switch history continuity (27 December 2026)

The project owner raised an objection to disposal of the old run when a scheduler switch occurs, noting that the whole run history should remain available at the end. The contract interpretation is that switching changes the scheduler executing the **same logical run**; it does not terminate, replace, fork, or delete that run.

The live scheduler-switch decision packet has therefore been amended to add SW-D12 (pending owner approval): preserve one stable run identity and the complete ordered run history across all scheduler execution segments, make that history available for inspection/export after termination, and dispose only of obsolete live backend resources after the target scheduler is committed. The run history must include segment boundaries and scheduler identities, all switch attempts/outcomes, and the model/event/observation history captured by the run recorder. Recording and retention semantics must be explicit; an audit log alone must not be represented as the full simulation history.

**Status:** OWNER CONCERN INCORPORATED INTO PROPOSAL; SW-D12 PENDING. No switching implementation authorised.


### Owner approval — live scheduler switching (27 December 2026)

The project owner explicitly approved all twelve decisions SW-D1 through SW-D12 in `V3_LIVE_SCHEDULER_SWITCH_OWNER_DECISION_PACKET_001.md`. This authorises implementation within the approved scope: runtime-owned switching at safe points, pair-specific evidence-based compatibility, portable data-only transfer, atomic target publication, source preservation before commit, same-logical-run continuity, and complete append-only run history available after termination. Only obsolete live backend resources may be disposed after successful commit. No scheduler ranking/default change is authorised. The owner retains PR review and merge authority.

**Implementation branch:** `v3.0.3-live-scheduler-switch-implementation` (created from the approved decision packet). Initial engineering foundations added: JSON-only `SchedulerTransferEnvelope`, all-20-pair `NOT_ASSESSED` matrix initializer, and append-only `RunHistory` records with integrity-checked export/restore. These are foundational components only; runtime integration, model event/observation capture, pairwise adapters, and exact continuation tests remain outstanding. No pair is enabled.


### Live scheduler switching — Phase A engineering foundations (27 December 2026)

Following owner approval of SW-D1–SW-D12, the implementation branch now contains:
- `implementations/python/src/scheduler_transfer.py`: versioned `sds-scheduler-transfer-v1` data-only transfer envelope, strict field/schema validation, canonical JSON, duplicate-key rejection, SHA-256 integrity check, source/target schema/profile identifiers, and embedded integrity-checked run-history JSON whose run ID must match the transfer run ID. It contains no executable scheduler objects or native handles.
- `implementations/python/src/run_history.py`: append-only, stable-run-ID history records for scheduler segment starts/ends, model events, observations and switch attempts; non-decreasing tick and segment-state validation; canonical JSON export/restore with integrity and sequence checks.
- `implementations/python/src/scheduler_switch_compatibility.py`: complete 20-directed-pair matrix; supported status requires a declared feature profile and test evidence; unsupported status requires a specific reason; unassessed cells cannot carry claims.
- Corresponding focused tests and additions to the Python Code Quality Ruff allow-list.

**Verification:** the Python CI run at intermediate head `2c9dcc28faff4d13fcf851b770c2d26a49609de6` passed 954 tests; Python Code Quality passed at that head. Later additions to transfer-history binding and the 20-pair compatibility model have newer workflows still running or queued; no claim is made that the current branch head is fully verified. No runtime switch operation is yet implemented, no scheduler pair is enabled, and full event/observation capture through the live runtime/model adapters remains outstanding.


### Run-history persistence foundation (27 December 2026)

Added `implementations/python/src/run_history_store.py` (`AtomicRunHistoryStore`) and focused tests. The store writes complete history snapshots using a same-directory temporary file, flush/fsync and atomic replacement; it verifies the previous record sequence is an exact prefix of the new sequence, rejects history replacement/truncation, reloads through the history integrity/schema validator, uses a hashed run-ID filename, and provides no delete operation. Runtime integration must serialize writes per run and invoke persistence at the required lifecycle/switch points. The component is a persistence primitive, not yet wired into `SchedulerRuntime` or the model event pipeline.

**Current verification boundary:** Python Code Quality/Ruff passed at intermediate head `b5f44821c26515bc3687be90eaf28be28542b750` after the switch-history sequencing validation. New store module/tests are undergoing CI at later heads; latest-head result pending. No full switch runtime implementation or pair capability is enabled.


### Latest verification checkpoint — scheduler switching foundations (27 December 2026)

- Python Code Quality passed at intermediate head `f80cb561fd8a87c7aa5fa52666e0e922f5bdd106`, including the transfer, run-history, compatibility-matrix and atomic history-store source/test files then present in the Ruff allow-list.
- Python CI at `f80cb561fd8a87c7aa5fa52666e0e922f5bdd106` reported **963 passed, 1 failed**. The sole failure was the expected ordering assertion in the new run-history segment/switch test; implementation ordering was correct (switch attempt is recorded while the source segment is active, then the source segment closes). The assertion was corrected.
- Python Code Quality at `06ed3707fd9a036d7b02c8aeec69ca460f36f56f` failed only because the updated run-history test needed Ruff formatting. Formatting was corrected in `71fa69f68f7c127d81a1a419a00fac13d5675dfa`.
- At the time of this register update, Python CI and Python Code Quality for `71fa69f68f7c127d81a1a419a00fac13d5675dfa` are queued; no latest-head pass is claimed.

The current branch is intentionally not PR-ready: runtime wiring, complete model event/observation capture, checkpoint/history continuity, scheduler adapter transfer, all-pair assessment, two-phase switch transaction and exact cross-scheduler continuation/failure-injection tests remain outstanding.

### Runtime history integration — implementation checkpoint (27 December 2026)

SchedulerRuntime now owns a RunHistory for each newly created run. It opens/closes scheduler segments at lifecycle boundaries, exposes explicit record_model_event, record_observation and run_history_json operations, and optionally persists full snapshots through AtomicRunHistoryStore while holding the per-run mutation gate. A focused runtime-history test covers ordered event/observation recording, stop closure, JSON round-trip and persistence read-back.

This is not yet automatic capture of every model transition: model/event/observation producers must call the explicit recorder operations. Checkpoint schema v1 does not include history; runs restored from those checkpoints deliberately report history unavailable rather than fabricate a partial record. Sidecar history restore, checkpoint/history atomicity, automatic model-pipeline instrumentation, adapter transfer and actual scheduler switching remain outstanding. No compatibility pair is enabled. The initial Code Quality failure was a syntax error in the runtime constructor and was corrected; subsequent CI is queued/in progress, so no pass is claimed.

### Checkpoint restore — explicit history sidecar continuity (27 December 2026)

`restore_checkpoint` now accepts an optional RunHistory sidecar, validates run ID, active scheduler and tick against the checkpoint, reloads it into a detached runtime-owned history, and continues recording after restore. A focused test verifies export → checkpoint → restore-with-sidecar → continued observation → stop while retaining the original logical run ID and earlier records. Without a sidecar, history remains unavailable by design. Checkpoint schema v1 remains unchanged and does not embed or atomically persist the history; the sidecar must be exported and supplied separately.

### Runtime switch-request API foundation (27 December 2026)

SchedulerRuntime now exposes switch_scheduler under the per-run mutation gate with a detached versioned SchedulerSwitchResult. Same-scheduler requests return already_selected without backend recreation or revision change. Unknown targets are rejected. Directed compatibility is checked against the evidence matrix; every pair remains NOT_ASSESSED, so no scheduler is switched. Each valid attempt is appended to the same run's history and optionally persisted. Focused tests verify that an unassessed request is auditable and leaves both backends untouched. This is an API/audit foundation only: no cross-scheduler transfer, two-phase commit/rollback or supported pair is implemented. Ruff formatting issues identified on the first API commit were corrected; current CI is pending.

### Latest CI checkpoint — runtime history and switch request (27 December 2026)

Python Code Quality passed at b0038575ebba24b9b6883e92f401a8a205fa8850. Python CI passed at preceding implementation head 658bc83a530ecc7fc76fee19f6617ae3750055b6 with 968 tests passed. The subsequent b0038575 change adds a guard preventing switches when a restored run lacks its required history sidecar; its Python CI run remains in progress. V3 Collective Action H0 CI passed on the latest documentation commits. No latest-head Python CI pass is claimed yet.

### Checkpoint v2, history recorder and directed transfer profiles (27 December 2026)

Checkpoint schema `sds-checkpoint-v2` embeds complete canonical run history and validates integrity, schema, run ID, active scheduler and history tick against the checkpoint. Restore now recovers history automatically. Optional sidecar history must exactly match the embedded history. Legacy v1 checkpoints remain readable but have no history, so their restored runs still cannot claim complete history unless a valid sidecar is supplied.

`RunContext.history_recorder` exposes synchronous model-facing event/observation append methods with explicit ticks. The runtime persists accumulated records after completed advances. Model/event producers must call these methods; capture is not inferred automatically from arbitrary model internals.

Added a directed scheduler transfer profile registry. Each profile defines a specific source-to-target scheduler-state translator, state schema identifiers and evidence references. Translation operates on detached JSON state and validates output. The runtime now requires a supported matrix assessment to match a registered profile's identity/evidence. This does not enable any pair or complete the switch transaction; model-state clone/reconstruction, target staging, RNG checks, atomic commit/rollback and exact semantic equivalence tests remain outstanding.

Python CI passed at `3faec5d31f1133beb36b411a4af2cf1c5e685979`. Code Quality at that commit failed only on formatting of the runtime-history test; formatting was corrected at `f5fc6ec5b2717eba3c213d4e094de806d26b9518`. Latest-head verification remains pending.

### Two-phase scheduler switch implementation and run-manifest v2 (27 December 2026)

`SchedulerRuntime.switch_scheduler` now contains a staged two-phase transaction. It requires a `SUPPORTED` directed matrix entry, matching transfer profile/evidence, source state-export and target state-import capability, and explicit model codecs/exporter/factory. The model factory reconstructs a detached target model; target RNG is cloned from the source snapshot. The target backend is initialized and imports translated scheduler state; target tick/status, exact encoded model state, RNG snapshot and transfer envelope are validated before commit. The runtime stages and persists the complete switch history (attempt, source segment end, target segment start) before replacing the active runtime context/backend. Preparation/validation failure closes the target and preserves the source backend/model/RNG; cleanup failure after commit is explicit and terminal.

Run manifest v2 records both initial and active scheduler IDs. Checkpoint v2 embeds full run history and restores it automatically, allowing checkpoint/restore after a scheduler change under the same logical run ID. Generic transaction tests with fake adapters cover successful transfer, target-mutation rollback and post-switch checkpoint/restore. These are transaction-mechanics tests, not production pair compatibility evidence. All 20 real scheduler pairs remain `NOT_ASSESSED`; each needs its own adapter-state mapping, exact trace equivalence and failure-injection evidence.

Python CI passed at `3f467e3dc02dc0c37f22b9b81d3f0bf7b30bbba8` (976 tests); Python Code Quality passed at `638d90b2e7903598e7c6dfa711873194867b9fea`. Latest-head Python CI is still in progress.

### Production pair assessment register and latest CI (27 December 2026)

The new architecture register `V3_SCHEDULER_SWITCH_PAIR_ASSESSMENT_001.md` enumerates all 20 directed production scheduler pairs, their current `NOT_ASSESSED` status and the principal state/time/process/event mapping gaps. It is an assessment worklist, not a ranking or a declaration of incompatibility. Python CI run `51999307575` passed at `638d90b2e7903598e7c6dfa711873194867b9fea` with 976 tests; compilation and coverage upload passed. Python Code Quality run `51999307675` also passed at that code head.

### Expanded scheduler-switch failure-injection and pair-gate tests (27 December 2026)

A runtime test now exercises all 20 directed production scheduler pairs and confirms every unassessed request is rejected without target factory creation or source scheduler mutation. Fake-adapter transaction tests cover successful commit with persistent full history, checkpoint/restore after switching, transfer evidence mismatch, target factory/init/import failures, target model mutation, target RNG consumption, target history mutation, and source cleanup failure after commit. These are transaction-mechanics tests, not production pair compatibility evidence; all 20 real pairs remain `NOT_ASSESSED`.

Python CI run `52000343432` passed with 983 tests, compilation and coverage upload. Python Code Quality run `52000388696` passed. CI for the subsequent formatting-only head was still in progress.

### Final verification checkpoint (27 December 2026)

Python CI run `52000388687` passed at code head `e8dde90fcc607e99e14288240a49d02af0369156` with 983 tests, source/test compilation and coverage upload. Python Code Quality run `52000388696` passed at the same code head.

## Scheduler switching — Mesa/engine pair assessment update (27 December 2026)

A source-level comparison of the Mesa hybrid and engine hybrid portable continuation contracts found that they share an irregular-event queue concept but have materially different recurring-process semantics. Mesa uses point activations with stage priority, step index and explicit next activation. Engine uses positive-duration half-open interval advancement, invoking time-advance processes at event-induced interval splits and integration boundaries, before discrete callbacks at shared boundaries. Equal step-size and integration-step values do not establish equivalence.

The two directed pairs (mesa_hybrid_abm → engine_hybrid and engine_hybrid → mesa_hybrid_abm) remain NOT_ASSESSED. No generic translator or production transfer profile was added. The finding is not proof of impossibility and does not justify UNSUPPORTED; a restricted dual-protocol profile would require independently specified model semantics and exact trace equivalence around event splitting, boundary events, same-time ordering, priorities and non-unit steps. All other pair statuses remain unchanged.

V3 Collective Action H0 CI run 52000638015 completed successfully, including formatting/lint, H0 API/property tests, scale benchmark and compilation. This is not scheduler-pair evidence. No PR has been opened and the integration branch remains unchanged.

## Scheduler switching — executable Mesa/engine semantic probes (27 December 2026)

Added `implementations/python/tests/test_hybrid_scheduler_pair_semantics.py` with a dual-protocol fixture and five cases. The aligned no-event baseline matches at an aligned tick-eight safe point. Counterexamples show divergence at a non-aligned tick-five safe point, at an event inside an integration interval, at an integration-boundary event when Mesa stage priority precedes the event, and when Mesa stage order differs from Engine registration order. The result is that a dual-protocol process is not sufficient: event visibility, activation phase, horizon alignment and ordering need explicit model/API constraints. No such constraints are currently specified in the public runtime contract. Both directed Mesa/engine pairs remain `NOT_ASSESSED`; no translator or runtime gate change was made. CI is pending.

## Scheduler switching — Mesa/engine switched trace evidence (27 December 2026)

The semantic suite now includes a test-only translator between the actual portable Mesa and Engine scheduler state formats. In the narrowly constrained one-process, no-pending-event fixture, an uninterrupted Mesa run and a Mesa→Engine continuation agree at aligned tick eight after switching at tick four. The restricted translation rejects non-aligned tick two; bypassing that guard in a separate unsafe test produces a different state at tick four (four versus six). Eight tests now cover aligned baseline/switch, non-aligned rejection/divergence, non-aligned horizon, event-split observation, boundary event visibility and process ordering.

This is not a production transfer profile. Multiple processes, callback creation, event sequence/cancellation/rescheduling, RNG and runtime transaction equivalence remain unproven. Both Mesa/Engine production directions remain NOT_ASSESSED. Python Code Quality run 52006420024 passed; Python CI run 52006420079 remains pending/in progress.

### Verification correction — Mesa/engine semantic suite

Python CI run `52006420079` failed one non-aligned switched-trace test because the unsafe comparison still encountered an activation-alignment guard. The test fixture now bypasses that guard only for the explicitly unsafe counterexample; the restricted translator rejection is asserted separately. Latest code commit `646e515e5629d5dff6f64f67a4da91aacb05f723`. Python Code Quality `52006619738` and Python CI `52006619742` remain pending/in progress. H0 CI `52006567420` passed. No final Python test pass is claimed.

### Final verification — Mesa/engine semantic suite

Python CI run `52006619742` passed with **991 tests**, successful source/test compilation, and 100.00% line and branch coverage under the existing gate. Python Code Quality run `52006619738` passed. The eight Mesa/Engine semantic probes are included. H0 run `52006730227` passed lint and H0 API/property tests; the non-gating scale benchmark remained in progress at this update. This is test-suite evidence only; both production Mesa/Engine directions remain NOT_ASSESSED.

## Scheduler switching — fixed-step/Mesa candidate pair (27 December 2026)

A source-level comparison found that fixed-step and Mesa hybrid share point-activation process semantics, integer ticks and stage-then-registration ordering. Added a test-only bidirectional translator plus six tests. The event-free unit-step fixture reproduces uninterrupted traces in both directions, including two processes registered in an order different from stage order. Mesa→fixed translation rejects non-unit step size, pending events, and event scheduling history (including a cancelled event) using a recurring-process-only sequence-count invariant. This is not production enablement: no transfer profile or matrix status changed, and the public process contract does not guarantee event-free continuation after switching. Runtime transaction, RNG and full history equivalence remain to be proven. Both production pairs remain NOT_ASSESSED; CI pending.

## Run-history producer integration (27 December 2026)

Added `RunContext.bind_history_to(*producers)` and recorder support in four V3 ledgers. Group/party registry and relationship lifecycle changes emit model-event records; interaction windows, typed interaction observations and dyadic observation reports emit observation records. History is appended before local ledger mutation. Binding remains explicit: model/provider initialization must bind every relevant ledger; no automatic recursive model-state discovery is performed. Tests cover binding, capture and failure handling; CI pending. This advances, but does not yet prove, complete capture of every model event/observation source.

### Run-history producer completeness — timed individual registration and segment continuity

`GroupRegistry.add_individual` now accepts a tick and records `INDIVIDUAL_ADDED`; when history recording is bound, a tick is mandatory. A runtime test binds the group registry in source and target backend initialization, records events on each side of a generic successful switch, and verifies that the continuous run history retains both. This demonstrates explicit producer binding across a backend replacement, not automatic capture of every model producer or production pair compatibility. Latest CI pending.

### Scheduler switching and run-history verification update (27 December 2026)

The fixed-step↔Mesa test-only translator now has bidirectional Hypothesis trace-equivalence tests (30 examples per direction), varying process counts, stage assignments including same-stage ordering, switch ticks and final horizons. A runtime integration test confirms an explicitly bound GroupRegistry producer appends events before and after a generic two-phase scheduler switch into one continuous run history. Recorder-bound `GroupRegistry.add_individual` requires a tick and emits `INDIVIDUAL_ADDED`.

Python CI `52008348505`: 1,012 tests passed, compilation passed, 100.00% line/branch coverage. Python Code Quality `52008348543`: passed. V3 Prototype CI `52008314146`: 49 focused tests passed, compilation and deterministic probe passed, 100% coverage. The pair translator remains test-only; all 20 production directed pairs remain NOT_ASSESSED.

### Scheduler pair translator progress — 27 December 2026

Added four schema-checked source translators for two restricted candidate pairs: fixed-step↔Mesa (unit step, event-free, activation-aligned recurring processes) and MASON↔Mesa (one-off event-only queues; recurring MASON events and Mesa processes rejected). Added bidirectional Hypothesis trace tests with 30 examples per direction for each pair, plus deterministic tests for equal-time ordering, cancellation/rescheduling and strict callback/state payload validation.

No production pair was enabled. The event-handle classes differ across MASON and Mesa and there is no portable handle/reference rebinding contract; callbacks that depend on scheduler-specific handles are not covered. The fixed-step/Mesa process-neutrality contract also remains unproven for production providers. All 20 directed pairs remain NOT_ASSESSED. Python CI `52009462946`: 1,023 tests passed, compile passed, 100.00% line/branch coverage. Python Code Quality `52009462958`: passed.

### Open owner decisions — production scheduler-pair contracts (27 December 2026)

Created `docs/architecture/V3_SCHEDULER_PAIR_COMPATIBILITY_OWNER_DECISION_PACKET_001.md` for two decisions required before production pair support can be claimed:
- **D13:** adopt a scheduler-neutral, data-only `PortableEventRef` and callback contract so model-held event references, cancellation and rescheduling survive adapter replacement; native handles remain adapter-private.
- **D14:** adopt one shared recurring-process/context protocol for fixed-step and Mesa, with stable process identity, integer tick/step index, versioned process state and no adapter-private scheduler dependency.

Both recommendations are pending owner approval. They also gate the preliminary fixed-step ↔ MASON recurring-event candidate, where MASON would need to invoke scheduler-neutral processes through registered callbacks. No implementation of these new contracts or production pair enablement is authorised until the decisions are approved. Approval would authorise the contracts only; each directed pair would still require exact runtime and trace evidence. All 20 production pairs remain NOT_ASSESSED.

### Run-history producer inventory — affiliation evidence

Added recorder binding to AffiliationExperiment for encounter-opportunity and association observations; each is appended to run history before local evidence mutation. The five dynamic producer ledgers now covered are GroupRegistry, RelationshipEpisodeLedger, SocialInteractionEvidence, ObservationEvidenceLedger and AffiliationExperiment. H0Ledger is an immutable scenario-input snapshot, not a dynamic producer; registry_event_adapters is read-only; V2 social_dynamics.py was not changed. Dedicated CI `52010303597` passed 30 tests, 100% line/branch coverage and compilation. Full Python CI pending at update time.

### Final CI verification — dynamic model-history producers

Python CI `52010303565`: **1,027 tests passed**, compilation passed, 100.00% line/branch coverage. Python Code Quality `52010303551`: passed Ruff. Dedicated AffiliationExperiment CI `52010303597`: 30 tests passed, compilation passed, 100.00% line/branch coverage. Five dynamic V3 producer ledgers support RunHistoryRecorder binding; H0Ledger is static scenario input and V2 social_dynamics.py remains untouched.

 
## 11. Scheduler-pair contract decisions — D13 and D14 (27 December 2026)

| ID | Date | Decision | Status | Rationale and consequences | Source / provenance |
|---|---|---|---|---|---|
| SW-D13 | 27 Dec 2026 | Adopt a scheduler-neutral, data-only `PortableEventRef` containing logical run ID, stable event ID and a reference schema version. Portable callbacks receive this reference, not native adapter handles. Scheduler adapters resolve it for cancellation/rescheduling in the active segment. | CONFIRMED; implemented; six restricted directed profiles pass runtime tests | Native handles carry adapter ownership and cannot be transferred safely. Portable references preserve identity across a directed transfer while keeping native handles private to adapters. Legacy APIs may remain for non-switchable paths but do not establish pair compatibility. | Explicit owner approval, 27 Dec 2026, in response to V3_SCHEDULER_PAIR_COMPATIBILITY_OWNER_DECISION_PACKET_001.md. |
| SW-D14 | 27 Dec 2026 | Adopt one shared scheduler-neutral recurring-process/context protocol for fixed-step and Mesa, with canonical integer tick, step index, stable process identity, versioned JSON process state and no adapter-private scheduler dependency. | CONFIRMED; implemented and verified | Prevents process semantics from depending on concrete scheduler context types. Both adapters use SchedulerNeutralProcessContext; cross-scheduler translation requires the explicit protocol version marker. | Explicit owner approval, 27 Dec 2026, in response to V3_SCHEDULER_PAIR_COMPATIBILITY_OWNER_DECISION_PACKET_001.md. |

Implementation includes portable event APIs in MASON, Mesa and EngineHybrid; SimPy logical-process state already uses stable event and waiter IDs. Fixed-step and Mesa share the versioned recurring-process/context protocol. The explicit opt-in factory build_restricted_scheduler_switching() marks exactly six directed profiles SUPPORTED: fixed-step↔Mesa recurring-process, MASON↔Mesa event-only, and MASON↔EngineHybrid event-only. The other 14 remain NOT_ASSESSED, and the default runtime matrix remains fully NOT_ASSESSED. Runtime tests cover successful transfers and target initialization/import/model/RNG/history failure rollback. Python CI 52034045805 passed 1,062 tests, compilation and 100% line/branch coverage; Code Quality 52034497509 passed; EngineHybrid focused CI 52034497498 passed 40 tests, lint and compilation. An additional EngineHybrid v1 legacy-restore test is awaiting final CI reruns.

 
### Final verification and implementation status — SW-D13 / SW-D14

Implementation is complete within the approved scope. D13 portable event references cover MASON, Mesa and EngineHybrid; SimPy logical-process state already persists event IDs and waiter IDs as portable data. D14 provides the shared fixed-step/Mesa process context and protocol. Six directed restricted pairs are supported through the explicit opt-in factory; the other 14 remain NOT_ASSESSED. Default SchedulerRuntime compatibility remains fully NOT_ASSESSED.

Final CI: Python CI 52034651628 passed 1,063 tests, compilation, 100.00% line/branch coverage; Python Code Quality 52034651683 passed; EngineHybrid focused CI 52034651656 passed 40 tests, lint, formatting and compilation.

### D13 implementation hardening — portable event-reference ownership (27 December 2026)

A post-implementation review identified that run-ID validation alone allowed a forged same-run PortableEventRef to address a native registered-event ID. MASON, Mesa and EngineHybrid now require the event ID to belong to the active portable-reference set before cancellation or rescheduling. Regression tests cover forged references against native registered events. This change strengthens D13 encapsulation without changing the supported-pair set or enabling any additional pair.

Verification is pending for PR #73 commit 673f6005e33f94e38b3f14910a5ee04f647a523c: Python CI, Python Code Quality, MASON, fixed-step and registry-event adapter workflows were queued or in progress at document update.

 
### Review status — D13/D14

Implementation is submitted for owner review in PR #73 against v3.0.3. All required PR checks passed. Python CI: 1,069 tests, compilation, 100% line/branch coverage; Code Quality and EngineHybrid focused CI passed. PR is open and unmerged; no production merge has been performed.


### Final PR check confirmation

PR #73 head 9ce2813def3200895ae2ffa9c1afbf031811a749 is open, mergeable and unmerged. All required PR check runs completed successfully. Python CI run 52036523158 passed 1,069 tests, compilation and 100.00% line/branch coverage; Python Code Quality passed; all focused V3 workflows passed. No merge was performed.

### Current verification and review status — 27 December 2026

The current development-branch head is `4971f020cb7e85a200efec1f19e02c545fe1f5d8`. Pull request #73 is open against `v3.0.3`, reports mergeable, and remains unmerged pending owner review. All 14 pull-request workflow runs associated with this head completed successfully. Python CI run `52036822868` passed 1,069 tests, source/test compilation, 100.00% line coverage and 100.00% branch coverage; Python Code Quality run `52036823017` passed Ruff lint and formatting. The focused fixed-step, MASON, Mesa, EngineHybrid, registry-event, group, relationship, interaction, observation, affiliation, RNG and H0 workflows also completed successfully.

This confirmation supersedes earlier entries in this document that describe checks as queued, in progress, or pending. The default runtime compatibility matrix remains entirely `NOT_ASSESSED`; the four restricted directed profiles are available only through explicit application opt-in, and the other 16 directed pairs remain `NOT_ASSESSED`. No merge or change to scheduler defaults has occurred.

### Post-merge confirmation — 27 December 2026

PR #73 was merged into `v3.0.3` at 2026-12-27 03:06:33 UTC. Merge commit: `308a9af148985eea91dcdd21f556acbdfad52174`. The associated development branch was deleted by the owner. The integration branch now points to the merge commit.

All 14 workflows triggered for the merge commit completed successfully. Python CI run `52048408875` passed 1,069 tests, source/test compilation and 100.00% line and branch coverage. Python Code Quality run `52048409082` passed. V3 Collective Action H0 CI run `52048408872` passed; the other focused V3 workflows (fixed-step, MASON, Mesa, EngineHybrid, registry event, relationship, interaction, observation and affiliation) also passed.

The merged implementation supports exactly four restricted directed scheduler-transfer profiles through explicit opt-in: fixed-step→Mesa, Mesa→fixed-step, MASON→Mesa and Mesa→MASON. The other 16 directed pairs remain `NOT_ASSESSED`. The default SchedulerRuntime compatibility matrix remains entirely `NOT_ASSESSED`; no scheduler default or ranking changed. These restrictions remain in force after merge.


## 21. Restricted EngineHybrid–MASON event-only transfer implementation — 27 December 2026

The existing confirmed D13 portable-event contract supports a narrowly bounded EngineHybrid↔MASON event-only profile. The profile is restricted to one-off registered callbacks using PortableEventRef, JSON callback bindings and preserved event ordering/counters. EngineHybrid time-advance processes and MASON recurring events are excluded. The implementation does not establish general compatibility and does not change scheduler defaults. The opt-in compatibility matrix now contains six directed profiles; the default runtime matrix remains entirely NOT_ASSESSED, and the remaining 14 directed pairs remain NOT_ASSESSED.

Semantic and runtime tests are added for exact switched-trace equivalence, cancellation/rescheduling, event ordering, portable callback requirements, rollback, RNG preservation and continuous run history. CI verification is pending at the time of this entry. This is an implementation record under previously approved D13, not a new owner decision.


### Final verification — EngineHybrid↔MASON event-only profile and remaining-pair assessment (27 December 2026)

The EngineHybrid↔MASON D13 event-only profile is implemented in both directions. It preserves one-off portable callback events, run-scoped event references, callback bindings, event identity, time/priority/insertion ordering, generation and queue counters. It rejects MASON recurring events, EngineHybrid time-advance processes and non-portable callbacks. The opt-in matrix now supports six directed pairs; 14 remain NOT_ASSESSED; the default SchedulerRuntime matrix remains entirely NOT_ASSESSED.

Python CI run `52049494838` passed on code/test head `91d3c2420142cbb9162a0f82271c7b0fab76d074`: **1,083 tests passed**, source/test compilation passed, and the workflow's selected line/branch coverage gate reported 100.00%/100.00%. Python Code Quality run `52049494841` passed Ruff lint and formatting. An earlier first attempt exposed one test-fixture safe-point setup error; that was corrected and the final run passed. The 14 remaining directed pairs are individually assessed in the pair-assessment register. No additional pair was enabled.


### Owner review handoff — PR #74 (27 December 2026)

The EngineHybrid↔MASON event-only implementation and 14-pair assessment are submitted in [PR #74](https://github.com/andy-sizer/social_dynamics_simulation/pull/74) against `v3.0.3`. The PR is open, mergeable, and unmerged. All three PR workflows passed on head `baea297fef86f866d3105681edf2bb71359eea12`: Python CI run `52049862536` passed **1,083 tests**, compilation and the selected 100.00% line/branch coverage gate; Python Code Quality run `52049862460` passed Ruff lint and formatting; V3 Collective Action H0 CI run `52049862515` passed. Owner review/approval and merge remain outstanding.


### Final PR-head verification — PR #74 (27 December 2026)

PR #74 head `c75fd74cc7dd4411e31fda40cfa590d63aa5ccd8` passed all three workflows: Python CI `52050089736` (1,083 tests, compilation, selected 100.00% line/branch coverage gate), Python Code Quality `52050089757` (Ruff lint and formatting), and V3 Collective Action H0 CI `52050089754`. PR #74 remains open, mergeable and unmerged. Owner review/approval remains outstanding.


## 22. MASON ↔ fixed-step event-only transfer candidate — 27 December 2026

**Status: PROPOSED — owner decision required; implementation not yet authorised.**

The source-level assessment in `docs/architecture/V3_SCHEDULER_SWITCH_PAIR_ASSESSMENT_001.md` proposes a restricted event-only topology for both MASON → fixed-step and fixed-step → MASON:

- fixed-step contains exactly one D14 scheduler-neutral recurring process: a portable MASON event-pump process;
- no other fixed-step model processes may coexist in a transferable segment;
- the pump owns the D13 portable callback registry and complete portable MASON event queue state;
- at integer tick `t`, the pump dispatches events strictly before `t + 1`, preserving MASON's `(time, priority, insertion sequence)` order and exclusive-horizon semantics;
- one-off and recurring registered callbacks are eligible only when all event state and callback bindings are portable; native handles and non-portable callbacks are excluded;
- switches occur only at safe points where the event-queue clock equals the fixed-step next-tick boundary; and
- callback/model history, RNG state, logical run identity, rollback and checkpoint continuity remain mandatory proof obligations.

**Proposed decision ID:** SW-D15 — Event-only MASON/fixed-step event-pump topology.

**Decision requested:** approve or reject the hard event-only topology restriction (exactly one event-pump process and no other fixed-step processes). Approval would authorise implementation of the bounded contract only; it would not mark either directed pair supported. Each direction must independently pass exact uninterrupted-versus-switched traces, event lifecycle and recurring-event tests, RNG/history preservation, checkpoint/restore, and runtime rollback tests before any compatibility status changes.

Until explicit owner approval and complete evidence, both directed pairs remain `NOT_ASSESSED`; the default SchedulerRuntime matrix remains entirely `NOT_ASSESSED`. No scheduler default or ranking changes.


## 23. V3 run-history producer wiring audit — 27 December 2026

**Status: OPEN ENGINEERING GAP — evidence audit complete; implementation boundary not yet identified.**

The source audit is recorded in `docs/architecture/V3_RUN_HISTORY_MODEL_PRODUCER_BINDING_AUDIT_001.md`.

The runtime creates and propagates one `RunHistoryRecorder` through initial backend initialisation, checkpoint restoration and scheduler-switch target preparation. `RunContext.bind_history_to()` and recorder-binding hooks exist for all five dynamic producer ledgers: GroupRegistry, RelationshipEpisodeLedger, SocialInteractionEvidence, ObservationEvidenceLedger and AffiliationExperiment.

However, no production source-module invocation of `bind_history_to()` or canonical model/provider assembly function binding all five ledgers was identified. Existing runtime tests explicitly bind a subset and demonstrate group-producer continuity across a generic scheduler switch; they do not demonstrate all-five-producer continuity in one integrated model run.

**Requirement:** identify the authoritative V3 model/provider boundary, bind all five dynamic producers before model activity, and add an integrated test proving each producer records into the same logical run history before and after scheduler switching and checkpoint/restore. H0Ledger remains static scenario input; registry_event_adapters remains read-only.

No implementation API is assumed or approved by this audit. The task remains open until the model/provider ownership boundary is identified and end-to-end evidence passes.


## 24. V3 scheduler scaling benchmark design — 27 December 2026

**Status: DESIGN ASSESSMENT COMPLETE — Stage 2 implementation pending.**

The design is recorded in `docs/architecture/V3_SCHEDULER_SCALING_BENCHMARK_DESIGN_001.md`.

The current stage-one runner retains correctness/repeatability checks, raw timed samples, seeded interleaving and Python-traced allocation. Its workloads are fixed-size, its memory measure is not process RSS, and it measures scheduler adapters rather than full integrated model runs.

Stage 2 will parameterise the four common all-five-scheduler scenarios (S01, S03, S10 and S14), preserve capability-specific families separately, add deterministic workload configurations/digests, scaling and throughput measures, property-based correctness checks, and isolated per-case process peak RSS. Full-model benchmarking is gated on explicit model/provider assembly and demonstrated run-history producer binding.

All five schedulers remain supported alternatives. The work does not select a winner, create a ranking, alter defaults or imply cross-scheduler semantic equivalence where the workload contracts differ.


### PR #75 merge confirmation — 27 December 2026

PR #75, containing the SW-D15 MASON/fixed-step event-pump proposal, run-history producer binding audit and Stage 2 scheduler scaling benchmark design, was merged by the owner into `v3.0.3` at 05:48:51 UTC. Merge commit: `91a4780466c210e7bbda1fb52354b1a865434b43`. The development branch was deleted. Post-merge V3 Collective Action H0 CI run `52064911785` passed.

No owner decision on SW-D15 is implied by merging the documentation proposal. Both directed MASON ↔ fixed-step pairs remain `NOT_ASSESSED`; the proposed event-only topology still requires explicit approval before implementation. The run-history producer binding gap and Stage 2 benchmark implementation remain open as recorded above.


## 25. SW-D15 owner approval and bounded implementation — 27 December 2026

The owner explicitly approved SW-D15. Implementation is authorised only for the event-only topology: exactly one D14 `mason_event_pump` process in a fixed-step segment (stage 0, registration order 0), no other fixed-step processes, portable D13 callback bindings, integer ticks, exclusive-horizon dispatch using `run_before(t + 1)`, recurring and one-off portable events, preserved queue identity/counters, and fail-stop dispatch-limit behaviour.

The implementation is on `v3.0.3-mason-fixed-step-event-pump`. It includes the pump process, bidirectional candidate translators, portable queue restoration, and semantic/runtime tests. This approval authorises implementation only; it does not approve either directed scheduler pair for production support.

## 26. PR #76 merge confirmation — 27 December 2026

PR #76, “Record PR #75 merge and CI verification”, was merged by the owner at 06:08:44 UTC. Merge commit: `8ec342096a49340a8cca3100dc21b46b60147e62`. The `v3.0.3` branch head was verified at that commit. Documentation H0 CI runs `52067099062` and `52067104301` completed successfully on the two updated document commits before integration.

## 27. SW-D15 production compatibility gate correction — 27 December 2026

A review found that the initial implementation added the two SW-D15 candidates to the production opt-in factory and marked them `SUPPORTED` before all proof obligations and owner review were complete. This was premature. The production profile and opt-in factories now retain only the six previously reviewed directed pairs. SW-D15 translators and runtime tests remain available in a test-only candidate harness; both MASON/fixed-step directions remain `NOT_ASSESSED` in production until proof, CI and owner review are complete. The default compatibility matrix remains entirely `NOT_ASSESSED`; no scheduler default or ranking changes.


## 28. SW-D15 implementation verification — 27 December 2026

The corrected candidate implementation passed final source/test verification at code/test commit `c1cefb3ad44498f0b8df9838ca3360bb1af33606`:
- Python CI run `52068317046`: 1,111 tests passed; source/test compilation passed; line coverage 100.00%; branch coverage 100.00%.
- Python Code Quality run `52068317015`: Ruff lint and formatting passed.

The tests cover both candidate directions, exact uninterrupted-versus-switched traces, same-tick enqueue and ordering, recurrence generation and interval, cancellation/rescheduling, checkpoint/restore with preserved logical run identity and full trace, mixed-process rejection, malformed/non-integer state rejection, dispatch-limit fail-stop with the over-limit event retained, and target-preparation rollback including model/RNG/history side effects.

Production transfer-profile and opt-in factories contain only the six previously reviewed directed pairs. The two SW-D15 directions remain `NOT_ASSESSED` in production; candidate switching is isolated to test-only harness wiring. The default compatibility matrix remains entirely `NOT_ASSESSED`. V3 Collective Action H0 CI run `52068485571` passed on the documentation commit `87e1f06b60e7a726c9b49bc976e5cdb97c1d60f4`, which includes the complete source/test implementation. The earlier decision-register documentation commit's H0 run `52068480934` also passed. Owner review remains outstanding.


## 29. SW-D15 H0 verification — 27 December 2026

V3 Collective Action H0 CI run `52068485571` passed on commit `87e1f06b60e7a726c9b49bc976e5cdb97c1d60f4`; H0 run `52068480934` also passed on the preceding decision-register commit. These runs include the final SW-D15 source/test implementation. Together with Python CI `52068317046` (1,111 tests, compilation, 100.00% line/branch coverage) and Python Code Quality `52068317015` (Ruff lint/format), all applicable branch checks have passed. The implementation is ready for owner review; no merge has been performed.


## 30. PR #77 owner review handoff — 27 December 2026

PR #77, “Implement SW-D15 MASON–fixed-step event-pump candidate”, was opened against `v3.0.3` at 06:25:33 UTC from branch `v3.0.3-mason-fixed-step-event-pump`. PR head: `480da976de5d12cded0795fe361444949847bc09`; base head: `8ec342096a49340a8cca3100dc21b46b60147e62`.

All four PR-head workflows passed:
- Python CI `52068734022`: 1,111 tests, compilation, 100.00% line and branch coverage.
- Python Code Quality `52068734046`: Ruff lint and formatting.
- V3 Collective Action H0 CI `52068734032`: passed.
- V3 MASON-Style Event Scheduler Prototype CI `52068734028`: 61 contract tests, lint/format and compilation passed.

PR #77 is open and mergeable. No merge has been performed. The two SW-D15 directions remain `NOT_ASSESSED` in production; the implementation is candidate-only pending owner review. The six previously reviewed production opt-in pairs and the entirely `NOT_ASSESSED` default matrix are unchanged.


## 31. PR #77 merge confirmation — 27 December 2026

PR #77, “Implement SW-D15 MASON–fixed-step event-pump candidate”, was merged into `v3.0.3` at merge commit `b98bbe1a1d6860bdaabf7edf26d00d997a48a815`. The merge commit has first parent `8ec342096a49340a8cca3100dc21b46b60147e62` (the prior integration head) and second parent `82aeff1c3ee525146da7c7e853fd7534637be5ef` (the PR head). The owner deleted development branch `v3.0.3-mason-fixed-step-event-pump`; GitHub returned 404 when the deleted branch was queried. The integration branch now points to the merge commit.

The merged candidate implements the owner-approved SW-D15 bounded event-pump topology and associated semantic/runtime tests. Merge does not confer production scheduler-pair support: MASON → fixed-step and fixed-step → MASON remain `NOT_ASSESSED` in production. The candidate translators remain excluded from production transfer-profile and opt-in switching factories. The six previously reviewed directed pairs remain the only production opt-in supported pairs, and the default runtime compatibility matrix remains entirely `NOT_ASSESSED`. No scheduler default or ranking changed.

Post-merge workflows: Python Code Quality `52069313296`, V3 MASON-Style Event Scheduler Prototype CI `52069313358`, and V3 Collective Action H0 CI `52069313479` passed. Python CI `52069313368` was still in progress at the time of this record; completion is not yet confirmed.

The separate run-history producer binding gap and Stage 2 scheduler scaling benchmark implementation remain open.


## 32. V3 run-history producer binding contract — 27 December 2026

The provider-facing integration contract has been implemented on development branch `v3.0.3-run-history-producer-integration` in `implementations/python/src/v3_model_history.py`. The required `V3ModelHistoryProducers` bundle names all five dynamic producer roles and binds them through the run-scoped `RunContext`. Contract tests cover all-five event/observation capture, missing-recorder rejection before partial binding, inventory/type validation and rebinding to a restored history while preserving logical run identity.

This implementation resolves the previously undefined provider-facing binding contract, but does not yet establish production integration. No canonical full V3 model provider currently constructs/owns the five ledgers and calls the helper, and no live-provider end-to-end switch/checkpoint continuity test has yet been completed. The integration requirement remains open until those pieces are implemented and verified. No H0/static or read-only registry component is added to the dynamic producer inventory.


## 33. V3 producer binding runtime test and verification — 27 December 2026

A scheduler backend/provider integration test now passes the complete five-ledger bundle through the runtime's `RunContext` at backend initialization, records activity through all five producers during a runtime advancement, and verifies that every record is appended to the same logical run history.

Final code/test commit `c30e61fb92d1f413f8902aeee5a1d838ff41938b` passed Python CI `52077464582`: 1,117 tests, source/test compilation, 100.00% line coverage and 100.00% branch coverage. Python Code Quality `52077464598` passed Ruff lint and formatting. H0 runs `52077310320` and `52077305458` passed on adjacent documentation commits.

The work defines and tests the provider-facing contract but does not close production integration: there is no canonical full V3 model provider in the current source tree, and all-five producer continuity across an actual scheduler switch and portable checkpoint/restore remains unproven. Those remain required before claiming full model-history integration.


## 34. PR #78 — V3 producer binding contract review — 27 December 2026

PR #78, “Define V3 model-history producer binding contract”, is open against `v3.0.3` from `v3.0.3-run-history-producer-integration`, head `632c2316594a7ad6c6a750ce45a2143c824f20b0`. Branch-push validation passed: Python CI `52077464582` (1,117 tests, compilation, 100.00% line/branch coverage), Python Code Quality `52077464598`, and H0 `52077685183` / `52077689866`. PR-event checks were queued at handoff. PR is unmerged and awaits owner review.

The public contract is review-ready, but it does not close full production model integration. Canonical V3 model/provider assembly and actual scheduler-switch plus portable checkpoint/restore continuity remain unproven and require follow-on work. Do not mark the run-history integration requirement complete on the basis of this PR alone.


## 35. V3 provider-binding acceptance and automatic scheduler integration — 27 December 2026

The owner accepted the V3 model-history producer binding contract. Acceptance authorises implementation within scope but is not merge approval for PR #78.

A model-specific `build_v3_model_scheduler_registry()` now wraps all five scheduler provider callbacks. Its `V3ModelProviderState` explicitly carries application state plus the required five dynamic producer ledgers. On backend initialisation the wrapper binds the complete bundle to the current run history before exposing the application-state payload to the provider. This path applies to fixed-step, MASON, SimPy, Mesa and EngineHybrid providers. Tests cover each adapter and assert that all five producer types append into one run history.

The generic registry factory is unchanged. No scientific mechanisms or model parameters are invented. Full production model assembly is still absent; actual scheduler-switch continuity and portable checkpoint/restore of the complete producer bundle remain to be implemented and proven. PR #78 remains open and unmerged. Latest code commit `daa3bb4232cc27868e45b641c62f468e1c961254`; final-head CI was pending/in progress at this documentation update.


## 36. V3 provider integration verification — 27 December 2026

Automatic five-scheduler provider binding at code commit `daa3bb4232cc27868e45b641c62f468e1c961254` passed Python CI `52079041328` (1,126 tests; compilation; 100.00% line and branch coverage), Python Code Quality `52079041368`, Engine-Hybrid prototype CI `52079041376`, and Collective Action H0 `52079041315`.

The latest DOC-007 commit `e81342e16b8ea1ece0df3398df3aa3a9cbeb295f` passed H0 `52079117393`. PR-event Code Quality `52079121991`, Engine-Hybrid `52079121984`, and H0 `52079121987` passed. PR-event Python CI `52079122013` was still in progress at this update. PR #78 remains open and unmerged; owner acceptance of the contract is recorded.

The remaining technical gaps are actual scheduler-switch continuity, portable checkpoint/restore for the five-ledger bundle, and a canonical V3 scientific model/provider that adopts the integration boundary.


## 37. V3 producer-state continuity and scientific-model dependency — 27 December 2026

A further audit of the source tree at PR #78 head `d988a3470a8cba93a37a3cbdfe56d1f07f8104a1` confirms that `V3ModelConfig` in `v3_config.py` intentionally rejects non-empty scientific parameters and that `social_dynamics.py` is the V2.0.4 model. There is no canonical scientific V3 model/provider implementation in the current source tree.

The four follow-on requirements are therefore recorded as:
- **OPEN:** versioned data-only codec for complete five-ledger state and application model state;
- **OPEN:** actual supported scheduler-switch continuity test for all five producer states and one logical run history;
- **OPEN:** portable checkpoint/restore and continued execution proving application state, all five ledgers, recorder bindings, RNG and logical run identity;
- **BLOCKED:** canonical scientific V3 model/provider assembly until an approved V3 scientific specification defines the model state, mechanisms and parameter catalogue.

This is not a rejection of the previously accepted provider-binding contract. It is a boundary against treating the five evidence ledgers as a complete scientific model or reusing frozen V2.0.4 code as V3. No new scientific assumptions are accepted by this entry. PR #78 remains open and unmerged. Latest PR-head Python CI `52079276838`, Code Quality `52079276822`, Engine-Hybrid CI `52079276806`, and Collective Action H0 `52079276827` all passed; those runs validate the current provider-binding increment, not the four follow-on requirements. No scheduler compatibility/default/ranking changes.


## 38. V3 producer-state codec and continuity evidence — 27 December 2026

The accepted V3 producer-binding contract is now extended by a verified, versioned, data-only state codec and runtime continuity proofs on PR #78 head `c32539656434007c76cb8708a45c6fa1d4bd8dd2`.

- **Verified:** codec round-trip of application state and all five producer ledgers, including individual inventory, event/episode history and identifier continuity; recorder resources are rebound after restore.
- **Verified:** all-five producer recording continues across both supported fixed-step → Mesa and Mesa → fixed-step transfers, retaining one logical run ID, RNG state, scheduler segments and append-only run history.
- **Verified:** runtime checkpoint/restore reconstructs application state, scheduler process state and all five ledgers; resumes the same run with identical history prefix and RNG stream continuation, then appends further producer records.
- **Verified:** Python CI `52091948960` (1,133 passed, compile passed, configured line/branch coverage 100.00%); Python Code Quality `52091948944`; V3 Python Prototype `52091954852`; Registry Event Adapter `52091954802`; Engine-Level Hybrid `52091954834`; Collective Action H0 `52091954866`; RNG Descriptive Benchmark `52091954833` — all successful.

**Still blocked:** canonical scientific V3 model/provider assembly. `V3ModelConfig` has no scientific parameter catalogue and `social_dynamics.py` remains frozen V2.0.4. An approved V3 scientific specification must define authoritative model state, transition mechanisms and parameters before this can be completed. No scientific semantics are inferred from the five evidence ledgers.

PR #78 remains open and unmerged. The optional Mesa callback-registry factory enables portable process state when explicitly supplied; it does not change default scheduler selection or the compatibility matrix. No support status or ranking changes.


## 39. PR #78 merge confirmation — 27 December 2026

PR #78, “Integrate V3 model-history producers with scheduler providers”, was merged into `v3.0.3` at 2026-12-27T10:23:31Z. Merge commit: `a97f36efd2f3eae97409b5bbea3195c26bd787d5`; first parent `212b8ef93d9de98a317b2f9b3bf51ac186a4eae6`, second parent `1520e817cc3142acdc429b5f3739269c0ed0162c`. The development branch `v3.0.3-run-history-producer-integration` was deleted and the integration branch now points to the merge commit.

The merged implementation includes the accepted five-producer binding contract and scheduler-provider integration, versioned data-only state codec, end-to-end all-five producer continuity across fixed-step ↔ Mesa transfers, and all-five producer continuity through portable checkpoint/restore. It preserves one logical run identity, append-only run history and RNG continuity. These engineering capabilities are now integrated; the canonical scientific V3 model/provider is still **BLOCKED** pending owner approval of a scientific specification. The merge does not alter scheduler support statuses/defaults/rankings.

Post-merge workflows completed successfully: Python Code Quality `52094414251`, V3 Python Prototype `52094414258`, V3 Registry Event Adapter `52094414279`, V3 Engine-Level Hybrid Prototype `52094414276`, and V3 Collective Action H0 `52094414290`. Python CI `52094414319` passed: 1,133 tests passed in 49.16s; source/test compilation passed; configured line and branch coverage were both 100%. No Library upload was performed; Git is the canonical controlled source under the project migration decision.


## 40. V3.0.3 engineering closure and V3.0.4 branch — 27 December 2026

V3.0.3 is designated the completed engineering baseline at commit `a97f36efd2f3eae97409b5bbea3195c26bd787d5`. Documentation closure PR #79, “Close V3.0.3 engineering baseline and record PR #78 integration”, is open against `v3.0.3`: https://github.com/andy-sizer/social_dynamics_simulation/pull/79. It is not merged; owner approval is required before merge.

The new `v3.0.4` branch has been created from `v3.0.3` at the same baseline commit `a97f36efd2f3eae97409b5bbea3195c26bd787d5`. It is reserved for scientific specification and model development. No scientific mechanisms or parameters are approved merely by creating the branch. Prepare a decision-ready specification first; implementation follows explicit owner approval. V2.0.4 remains frozen and is not to be reused as a V3 model.


## 41. Geography and environment design directions — 28 December 2026

| ID | Decision / requirement | Status | Rationale and boundary | Source / affected records |
|---|---|---|---|---|
| V3-GEO-DIRECTION-001 | Develop V3 geography using a hybrid representation: raster surfaces for spatially distributed fields, vector features for identifiable geometries, explicit networks where connectivity matters, and independently positioned agents. Distinguish durable physical geography from time-varying environmental state. | CONFIRMED DESIGN DIRECTION; technical specification remains open | The representation should express spatial heterogeneity and environmental constraints without encoding predetermined social outcomes. It must preserve LOC-01 and keep Individual, Household and Camp location identities distinct. | Explicit user endorsement in the V3 geography design discussion, 28 Dec 2026; V3-GEO-ARCH-001 and V3-GEO-SCHEMA-001. |
| V3-GEO-SCENARIO-001 | Support both procedurally generated geographical environments and environments created from imported geographical data. Both authoring routes should produce the same canonical hybrid spatial representation so that the resulting worlds can be edited and simulated consistently. | CONFIRMED DESIGN DIRECTION; implementation details open | Avoids incompatible scenario types or separate simulation pathways. Generator algorithms, import formats, CRS, serialization and editor implementation remain open. | Explicit user endorsement in the scenario-editor discussion, 28 Dec 2026; V3-GEO-ARCH-001 and V3-GEO-SCHEMA-001. |
| V3-GEO-HAZ-001 | The environmental foundation must accommodate infrequent but consequential hazards, including floods, typhoons/tropical cyclones, tsunamis and volcanic eruptions. | CONFIRMED ARCHITECTURAL REQUIREMENT; mechanisms and timing open | Hazard occurrence, exposure, vulnerability and consequences must remain distinct. Do not encode an event as automatic social collapse or inequality. Detailed event models and implementation stages remain open. | Explicit user requirement, 27 Dec 2026; V3-GEO-ARCH-001. |

These entries approve research and architecture direction only. They do not approve a complete scientific environmental model, Stage A implementation, permanent GIS dependencies, package pins, a platform matrix, a CRS, a serialization format or a V3 release. The compatibility spike is engineering evidence for one Linux/Python environment, not scientific or cross-platform validation.


## 42. Historical V3.0.1 branch governance decision — 21 December 2026

| ID | Decision / requirement | Status | Provenance and current interpretation |
|---|---|---|---|
| V3-ORG-004 | For the V3.0.1 release cycle, use `v3.0.1` as the development/integration branch; create discrete task branches from its current head and integrate completed, verified work back into it; keep `main` as the stable release line; merge the completed V3.0.1 scope into `main` only after release gates pass. Ordinary task PRs must not target `main`; stacked task PRs are exceptional and require a real dependency. | SUPERSEDED FOR THE SPECIFIC V3.0.1 BRANCH NAMES; HISTORICAL DECISION RETAINED | Explicit user instruction, 21 Dec 2026, preserved in the Library amendment V3_ORG_004_REGISTER_AMENDMENT_2026-12-21.md. The specific `v3.0.1` branch arrangement was later superseded by the V3.0.3 engineering closure and V3.0.4 scientific-work branch recorded in Sections 39–40 and V3-DOC-007 Section 44. The general separation of task development, integration and stable release remains reflected in current Git branch synchronisation and documentation-governance policies. Do not apply the obsolete `v3.0.1` branch name to current work. |

This entry preserves the historical user decision and its scope without reviving an obsolete branch topology. Current branch names and release boundaries are governed by the latest repository state and current governance documents.

## 43. SW-D15 evidence assessment and opt-in compatibility promotion — 29 December 2026

**Status: PROMOTED WITHIN RESTRICTED OPT-IN SCOPE.** Following the owner-approved SW-D15 topology and a fresh audit of the merged PR #77 implementation, both directed event-only pairs are now marked `SUPPORTED` in the explicit opt-in `build_restricted_scheduler_switching()` factory:

- `mason_event → fixed_step`: `mason-fixed-step-event-pump-v1`
- `fixed_step → mason_event`: `fixed-step-mason-event-pump-v1`

The restriction is unchanged: the fixed-step segment must contain exactly one stage-0, registration-order-0 `mason_event_pump` process. Mixed fixed-step model processes, non-portable callback/event state, fractional/non-integer time, failed scheduler state and malformed pump state are rejected. This is not general compatibility between MASON callbacks and arbitrary fixed-step processes.

The evidence audit confirmed both directions at runtime safe points, exclusive half-open tick boundaries, same-time priority/insertion ordering, same-tick callback enqueue, recurring callbacks, cancellation/rescheduling, repeated switching against uninterrupted traces, checkpoint/restore with the same logical run identity, RNG continuity, run-history continuity and source-preserving target-failure rollback. The fail-stop per-tick dispatch guard retains the event that exceeds its limit.

One lifecycle gap was found and corrected before promotion. MASON reports `quiescent` when its event queue is empty; the fixed-step adapter previously reported `active` solely because the event-pump process remained registered. FixedStepABM now aggregates optional process lifecycle declarations: ordinary processes without an explicit declaration remain active; the event pump reports active while events are pending and quiescent when the queue is empty; the scheduler reports completed only when all registered processes explicitly report completed. Queue emptiness alone never implies model completion.

**Verification at code/test head `9a980728bc9dce55dbf714044db33080e1564595`:**
- Python CI run `52366849729`: **1,251 tests passed**, source/test compilation passed, line coverage 100.00%, branch coverage 100.00%.
- Python Code Quality run `52366849721`: Ruff lint and formatting passed.
- V3 Fixed-Step ABM Prototype CI run `52366849747`: passed.
- MASON-style event scheduler contract CI run `52068734028` from PR #77: 61 contract tests passed; the MASON scheduler implementation itself was unchanged in this assessment.

The production opt-in factory now contains eight restricted directed profiles; the remaining 12 directed pairs remain `NOT_ASSESSED`. The default `SchedulerRuntime` matrix remains entirely `NOT_ASSESSED`. No scheduler default, ranking, or automatic selection changed. The completed work is submitted in [PR #97](https://github.com/andy-sizer/social_dynamics_simulation/pull/97), open against `main` from `v3.0.4-swd15-mason-fixed-step-assessment`. PR #97 was merged to `main` at `d028bcb1278092907d9aa2e4c855df28fca58291`.


## 44. River-reach response engineering increment — 29 December 2026

**Status: IMPLEMENTATION IN PROGRESS; VALIDATION PENDING.** The current V3.0.4 development branch introduces an explicit-input, reach-local water-storage and stage-response mechanism. This records implementation scope, not approval of a calibrated river model or a scientific claim.

The initial contract is deliberately bounded:

- Reach geometry is explicit: length, bottom width, side-slope ratio and bankfull depth.
- Reach continuation state is stored water volume.
- Each update receives explicit inflow and outflow volumes and enforces non-negative finite inputs and water continuity.
- Water depth is derived from the prismatic cross-section geometry; bankfull exceedance is reported separately.
- Outflow is not inferred. No rating curve, travel-time model, reach-network propagation, D8 runoff coupling or flood extent is claimed.

Implementation: `implementations/python/src/river_channel_response.py` and `implementations/python/tests/test_river_channel_response.py` on branch `v3.0.4-river-response-and-water-accounting`.

This engineering slice does not change the environmental process defaults, scheduler, or UI. It is not yet integrated into `EnvironmentalStepProcess`. A focused isolated execution of the exact module/test contents passed 24 tests and Python compilation passed. Ruff was unavailable in that isolated environment; repository Python CI and Code Quality remain pending. Tests and applicable CI must pass before the increment is considered complete. Any later decision to add flow physics, network coupling or floodplain exchange requires explicit scientific specification and verification; it must not be inferred from this storage/stage function.


## 45. Explicit river-network topology and catchment attribution — 29 December 2026

**Status: IMPLEMENTED; CI AND QUALITY VALIDATION PENDING.** The active river-response branch adds an explicit directed river-reach network accounting primitive.

The contract supports one downstream reach per reach and any number of upstream tributaries, including confluences. Each catchment contributes one explicitly supplied runoff volume at one named reach outlet. Catchment IDs must be unique and source-cell memberships disjoint; reach references must resolve and the network must be acyclic. A deterministic topological pass propagates each contribution once, and terminal reach exports must balance total catchment input.

This is intentionally not yet coupled to D8 accumulation. D8 accumulated runoff values at successive cells are not independent inputs and must not be summed. Catchment delineation and unique mapping of routed terrain runoff to reach-entry volumes remain unresolved. The current network propagation is instantaneous and zero-storage; no discharge, travel-time, hydraulic stage, floodplain exchange or flood extent is inferred.

Implementation: `implementations/python/src/river_reach_network.py`; tests: `implementations/python/tests/test_river_reach_network.py`. The 11 focused test cases cover confluence accounting, disconnected components, empty input, catchment overlap/identity, invalid references, cycles and invalid volume/cell values.

Python CI run `52373928984` and Python Code Quality run `52373929076` were queued on code head `299f23ce0b7f19c80010c1630381733b2e3651be`; their outcomes must be confirmed before validation is claimed. No PR has been opened and no merge has occurred. This is engineering evidence only, not scientific validation.


### Verification addendum — 29 December 2026

The initial Python CI run on code head `299f23ce0b7f19c80010a4ca151554896c2b0e41` passed **1,286 tests** and source/test compilation; configured line and branch coverage were each reported as 100.00%. Ruff initially reported two formatting differences in the new network source. They were corrected in `e73693da6a9bccf375b8e2f7ee1c2fcef06642b9`. The explicit Ruff allow-list was extended to cover `river_channel_response.py`, `river_reach_network.py` and their test files. Code Quality run `52374173262` passed on `8cfbb72f9ebc2d76e020a4ca151554896c2b0e41`. Formatted-head Python CI run `52374076172` remained in progress at this update; final validation status is not yet closed.


## 46. D8 runoff-to-river catchment attribution — 29 December 2026

**Status: IMPLEMENTED; FINAL CI AND QUALITY VALIDATION PENDING.** A new dependency-free delineation function partitions local runoff-depth cells into non-overlapping river-reach catchments.

Each valid runoff cell follows its D8 downstream links until the first declared river-reach cell is encountered. The source cell and its local runoff volume are assigned once to that reach's catchment. Reach-cell sets must be disjoint; downstream links must be valid and in bounds; D8 paths must be acyclic. Cells that do not reach a declared river cell remain explicitly unassigned with their volume reported. The function consumes local runoff depths, not accumulated D8 diagnostics.

Implementation: `implementations/python/src/river_catchment_delineation.py`; tests: `implementations/python/tests/test_river_catchment_delineation.py`. The explicit Ruff allow-list includes this module and test. Python CI run `52374778925` and Code Quality run `52374778995` are pending on code head `e824c2e0240cf06b12026220357d52b1998782a3`. Earlier formatting-only failures have been corrected; final results remain to be confirmed.

This does not infer reach topology, discharge, travel time, channel stage or flood extent. It is not integrated into the environmental process and is not scientifically validated.


## 47. Integrated terrain-to-river accounting boundary — 29 December 2026

**Status: ENGINEERING IMPLEMENTATION ADDED; VALIDATION PENDING.** The active V3.0.4 river branch now contains an orchestration function that composes local terrain runoff routing, unique D8 catchment attribution, directed reach-network processing, reach storage/stage response and terminal export accounting.

The accounting contract is sequential: a reach receives local catchment runoff plus the actual outflow of its upstream reaches; each reach's caller-supplied outflow is applied once and passed downstream once; only terminal outflow leaves the network. Initial and final reach storage are included in the whole-network balance. Runoff that does not reach a declared river remains explicitly unassigned.

**Boundary:** every reach outflow is an explicit caller input. The implementation does not infer discharge, travel time, floodplain exchange, flood extent, sediment transport or a calibrated hydraulic process. It is not yet connected to the recurring environmental process or UI, and it does not establish scientific validity. Python CI and Code Quality results remain the gate before PR preparation. No scheduler status/default, environmental process default or scientific parameter is changed.


## 48. River interval continuation contract — 29 December 2026

**Status: IMPLEMENTED; VALIDATION PENDING.** The integrated river accounting module now provides an immutable continuation record containing a schema version, integer interval index and complete reach-storage state. A single interval advance consumes this state and returns the next state plus the interval accounting result. Repeating the same interval from the same state and inputs is deterministic; the caller controls sequencing and persistence.

This contract does not introduce a new clock or scheduler. It does not prescribe interval duration or infer discharge/outflow. Environmental-process registration remains a later integration gate, after the explicit-input accounting API and its tests are validated. No scheduler defaults, scheduler compatibility assessments or scientific parameters are changed.


## 49. Integrated tributary confluence verification — 29 December 2026

**Status: TEST ADDED; FINAL CI PENDING.** A two-tributary integration test verifies that explicit outflows from both upstream reaches enter their shared downstream reach exactly once, together with that reach's local catchment runoff. It checks downstream inflow, final storage, terminal export and whole-network conservation.

This is verification of the implemented accounting contract only. It does not validate a physical discharge law, travel time, hydraulic response or flood extent.


## 50. River accounting engineering verification — 29 December 2026

**Status: ENGINEERING CHECKS PASSED; PR PREPARATION READY.** Code head `b81e888d5fa7b0b14a5849b214d7a2e6536f9f1f` passed Python CI run `52379499879` (1,307 tests; source/test compilation passed; configured repository line and branch coverage 100.00%) and Python Code Quality run `52379499813` (Ruff lint and formatting passed). The coverage figures are the repository workflow's configured scope and are not a per-module coverage assertion.

The verified contract composes terrain D8 runoff routing, unique source-cell catchment attribution, explicit directed reach-network routing, reach storage/stage response, successive-interval continuation and tributary confluence accounting. Each reach outflow remains an explicit caller input and is transferred downstream exactly once. The integrated balance includes initial storage, assigned catchment runoff, final storage and terminal export; unassigned runoff is reported separately.

The latest documentation/governance workflow is the remaining pre-PR check. This is engineering verification, not scientific validation. No discharge law, travel-time model, floodplain exchange or flood extent is inferred. No scheduler status/default is changed.


## 51. PR #98 submission status — 29 December 2026

**Status: OPEN; NOT MERGED.** The integrated terrain-to-river accounting increment has been submitted as [PR #98](https://github.com/andy-sizer/social_dynamics_simulation/pull/98), targeting `main` from `v3.0.4-river-response-and-water-accounting`. Head at opening: `30ef1fddbb154d7e2796b49b870fce2917833703`. Pre-PR Python CI, Ruff and H0 documentation verification passed. PR-specific checks and review remain pending.

This is an engineering implementation and accounting contract only. No scientific validation is claimed. No scheduler default or compatibility status is changed. Do not merge without explicit user authorisation.


## 52. PR #98 verification status — 29 December 2026

**Status: OPEN; UNMERGED; ALL PR-WIDE CHECKS PASSED.** Latest code-bearing commit `b57c0c8a2e2aad4ff4ddbe2c7eb07740d889648a` passed Python CI `52380214473` (1,307 tests, compilation, configured repository line/branch coverage 100.00%), Python Code Quality `52380214565` (Ruff lint and changed-file formatting), and V3 Collective Action H0 CI `52380214579` (API/property tests, scale benchmark and compilation).

The review PR is [#98](https://github.com/andy-sizer/social_dynamics_simulation/pull/98) targeting `main`; subsequent branch commits after the code-bearing commit are documentation-only and the final PR head also passed all three workflows. No merge has occurred. Engineering checks do not constitute scientific validation. No scheduler default or compatibility status has changed.

## 53. Scientific specification proposal 001 — 27 December 2026

Added `docs/scientific/V3_SCIENTIFIC_MODEL_SPECIFICATION_001.md` on `v3.0.4`, status PROPOSED. SCI-01 through SCI-14 are awaiting owner decision. The proposal carries forward accepted V3 direction: general social-evolution rather than fixed historical replay; multi-level/multi-timescale architecture; 2D geography; distinct household/camp/party/group/network concepts; distinct transfer types; API-01 contracts; multidimensional inequality measures; and B9 multifactorial/fractional-factorial analysis with interactions. It makes no scientific mechanism or numerical parameter an approved implementation requirement. Disease and warfare are explicitly optional experimental mechanisms, not presumed causes of inequality. The canonical provider remains blocked pending owner approval of the scientific ontology, initial mechanism set and parameter catalogue. No code implementation has been authorised by the proposal itself.


## 54. V3 scientific scoping review 001 — 27 December 2026

Added `docs/scientific/V3_SCIENTIFIC_SCOPING_REVIEW_001.md` on branch `v3.0.4`. The review reconciles the V3 scientific specification proposal with the established research direction: the primary research subject is the emergence, persistence, transformation and breakdown of social organisation; inequality is a major outcome domain, not the sole explanatory target.

The review develops candidate distinctions among individuals, kinship networks, social groups, households, camps, parties, relationships and regions; separates group identity from membership continuity; and identifies demographic/reproductive processes, group formation/reorganisation, social networks, ecology/resources, cooperation, institutions, culture and multidimensional inequality as interacting research domains. It includes an initial, non-exhaustive literature synthesis and recommends revising V3-SCI-SPEC-001 before requesting owner decisions SCI-01–SCI-14.

This is a **PROPOSED scoping synthesis**, not a new owner decision. It does not approve any scientific mechanism, demographic category, reproductive strategy, group identity rule, parameter or implementation. In particular, reproductive strategy and any associated sex/gender modelling remain research questions only. The canonical scientific provider remains blocked pending explicit owner decisions and a sourced parameter catalogue.


## 55. V3 scientific specification proposal 001 revision 0.2 — 27 December 2026

Revised `docs/scientific/V3_SCIENTIFIC_MODEL_SPECIFICATION_001.md` to version 0.2 following V3-SCI-SCOPE-001. The explanatory purpose now centres social organisation and its emergence, persistence, transformation and breakdown; inequality is retained as a major, multidimensional outcome domain. The proposal adds group identity versus membership continuity, candidate social-organisation outcome measures, and explicit research-only status for reproductive-strategy questions.

The proposal also records the earlier candidate hypothesis that initial groups may be predominantly kin-based with a smaller proportion of mixed groups. If approved for experimentation, two factors must be kept separate: prevalence of mixed groups and non-relative share within mixed groups. This is not an approved initial condition or parameter.

SCI-01 through SCI-14 remain **UNRESOLVED / awaiting owner decision**. The revision does not authorise mechanisms, numerical values, reproductive strategies, sex/gender categories, group identity rules or implementation. Canonical scientific provider assembly remains blocked.


## 56. V3 social-organisation outcome and initial group-composition refinement — 27 December 2026

Further refined V3-SCI-SPEC-001 version 0.2 and V3-SCI-SCOPE-001 version 0.1. The scientific specification now defines candidate social-organisation/stability measures alongside inequality measures: group formation, fission, merger and dissolution; group size/composition; membership turnover; structural continuity; network persistence; residential mobility; and recovery/adaptation/reorganisation after disturbance. Population stability is explicitly not a proxy for social or group stability.

The scoping sequence now includes a distinct minimal group-and-kinship foundation before broader group/network mechanisms. The initial composition hypothesis remains experimental only, with prevalence of mixed groups and non-relative share within mixed groups treated as separate factors. No new owner decision or implementation approval is implied.


## 57. V3 candidate hypotheses and B9 factor structure — 27 December 2026

V3-SCI-SCOPE-001 is revised to version 0.2 with a proposed hypothesis set covering kin composition, non-kin integration, group identity/membership turnover, demography/reproduction, ecology/resource interactions, cooperation/organisation and institutions/power. The review also identifies candidate B9 factor families and primary outcome families. Hypotheses have no assumed directional effects; competing explanations, conditional effects and null results remain admissible.

V3-SCI-SPEC-001 version 0.2 now includes independent candidate factors for prevalence of mixed groups and non-relative share within mixed groups, and identifies social-organisation outcomes for B9 alongside demographic and multidimensional inequality outcomes. All factors and mechanisms remain proposed pending owner decisions. No numeric ranges or parameter values are approved; no scientific implementation is authorised.


## 58. V3 foundational environmental and geographical systems — 27 December 2026

Added V3-SCI-ENV-001, “V3 Foundational Environmental and Geographical Systems — Scientific Scoping Paper 001”, version 0.1, and indexed it in `docs/README.md`. The paper establishes the physical and biological environment as a foundational context for population, demographic, social, economic and cultural processes, with reciprocal human–environment feedback.

The proposed environmental ontology explicitly distinguishes geography/geology and spatial structure; hydrology; meteorology and weather; climate and palaeoclimate; ecology and biological systems; and spatially and temporally distributed resource fields. It sets out multi-scale spatial and temporal requirements, environmental variability and disturbance, human niche construction, candidate B9 factor families and interactions, diagnostics, evidence provenance and uncertainty requirements, and open scientific questions.

V3-SCI-SCOPE-001 and V3-SCI-SPEC-001 are updated to incorporate this foundational environmental domain. All changes are **PROPOSED** scoping/specification material. No environmental mechanism, dataset, spatial or temporal resolution, parameter value, model state, implementation or scientific provider is approved. The environmental foundation is recorded as a core V3.0.4 scientific priority. No source code, configuration schema, scheduler behaviour, compatibility/default/status, or release tag was changed.


## 59. V3 geography, geology, terrain and hydrology scientific review — 27 December 2026

Added V3-SCI-GEO-001, “V3 Geography, Geology, Terrain and Hydrology — Scientific Review 001”, version 0.1, and indexed it in `docs/README.md`. The review develops the physical landscape and water-system foundations, distinguishing relatively persistent spatial structure from slowly changing and episodic processes. It covers landforms and terrain, geological substrate and soils, surface water, groundwater, hydrology, landscape connectivity and movement, palaeogeographic reconstruction, candidate hypotheses and diagnostics, representation alternatives, and evidence uncertainty.

V3-SCI-ENV-001 is updated to link the detailed review (version 0.2); V3-SCI-SCOPE-001 is updated to version 0.4; and V3-SCI-SPEC-001 is updated to version 0.4. All changes remain proposed scientific scoping/review material. No region, historical period, spatial topology, resolution, data source, terrain-cost function, hydrological solver, parameter or implementation is approved. No source code or runtime behaviour changed.


## 60. V3 environmental hazards and extreme events scientific review — 27 December 2026

Added V3-SCI-HAZ-001, “V3 Environmental Hazards and Extreme Events — Scientific Review 001”, version 0.1, and indexed it in `docs/README.md`. The review establishes infrequent but consequential environmental hazards as a required scientific capability. It covers geological/geophysical, hydrological/oceanographic, meteorological/climatological and ecological/environmental hazards, including tsunamis, tropical cyclones/typhoons, floods, volcanic eruptions, earthquakes, landslides, droughts and wildfires.

The review separates hazard source and occurrence, physical propagation and footprint, exposure, vulnerability, coping/response capacity, impacts and recovery. It considers event frequency and clustering, compound/cascading hazards, long-term landscape and ecological transformation, social and demographic consequences, experimental design and validation. V3-SCI-ENV-001 is updated to version 0.3; V3-SCI-GEO-001 to version 0.2; V3-SCI-SCOPE-001 to version 0.5; V3-SCI-SPEC-001 to version 0.5.

All changes remain proposed scientific scope/review material. No event rate, magnitude distribution, hazard solver, vulnerability or impact function, recovery mechanism, dataset, parameter or implementation is approved. No source code or runtime behaviour changed.


## 61. Owner endorsement of scientific specification framework and paired gifting — 27 December 2026

The owner endorsed the overall analytical breakdown and structure of V3-SCI-SPEC-001 as a reasonable reflection of prior discussions, subject to amendment for paired gifting. This endorsement accepts the specification as a working scientific framework; it does not constitute blanket approval of all candidate mechanisms, parameter values, first-release scope or implementation. The specific decisions SCI-01–SCI-14 remain individually open unless separately confirmed.

The owner identified paired gifting as a distinct transfer phenomenon omitted from the exchange section. V3-SCI-SPEC-001 is updated to version 0.6. Paired gifting is distinguished from unilateral gifting, generalized reciprocity, balanced reciprocity and negotiated trade. A possible pathway from paired gifting toward more formalised trading is recorded as a research hypothesis, not a universal sequence or assumed causal progression. Whether paired gifting enters the first implementation remains a specific SCI-07 / SCI-14 decision. No code or runtime behaviour is authorised by this endorsement.


## 62. SCI-06 approved — 27 December 2026

The owner approved SCI-06: maintain a clear distinction between model state, events, observations and derived measures, and require all five V3 model-history producer ledgers to bind to the active run-history recorder before model activity begins. This ratifies the existing producer-binding and run-history architecture as a requirement for the scientific model. It does not approve further scientific mechanisms, numerical parameters or first-release scope. SCI-01, SCI-02 and SCI-04 were also confirmed approved in the same decision discussion; SCI-03 and SCI-05 remain deferred.


## 63. SCI-05 social-group principles and literature review — 27 December 2026

The owner clarified that formally defined social-group types must support both initial scenario instantiation and recognition of groups emerging during a run. Individuals may hold multiple simultaneous group memberships. The complete taxonomy is deferred pending scientific research; SCI-05 remains under discussion and is not blanket-approved.

Added V3-SCI-GROUP-TAX-001, a first-pass literature review. Its preliminary conclusion is to use a multi-axis analytical ontology, not a single flat or exclusive hierarchy. Kinship relations, kindreds, descent groups, family/domestic alliances, households, residential aggregations, activity groups, cooperative groups, corporate/institutional groups and wider identity formations have distinct organising principles and should not be conflated. Family is not synonymous with household; residence is not synonymous with social membership; residential groups and activity groups may have different compositions. Group recognition during a run should be type-specific and evidence-based, not inferred solely from proximity, common attributes or a network cluster.

The review recommends common type definitions for initialisation and emergence, dynamic membership, explicit lifecycle/provenance for formation, persistence, fission, merger and dissolution, and a distinction between recognised groups and mere categories or candidate clusters. It is a research proposal only: no complete taxonomy, first-release inclusion, formation algorithm, numerical threshold or implementation is approved. SCI-03 remains under discussion with disease/warfare occurrence separated from social response; SCI-06 and SCI-07 are recorded as agreed.


## 64. Owner decision status SCI-01–SCI-07 — 27 December 2026

Record the owner's explicit positions:
- SCI-01 — APPROVED.
- SCI-02 — APPROVED.
- SCI-03 — DEFERRED. The owner separates occurrence of disease and warfare as event mechanisms from social responses to disease and warfare as distinct mechanisms. First-release inclusion and detailed mechanisms remain unresolved.
- SCI-04 — APPROVED.
- SCI-05 — DEFERRED / UNDER DISCUSSION. The owner requires formally defined group types to support both scenario initialisation and in-run emergence recognition, and confirms simultaneous membership in multiple groups. Final taxonomy follows scientific research; see V3-SCI-GROUP-TAX-001.
- SCI-06 — AGREED: distinguish model state, events, observations and derived measures; bind all five producer ledgers to the run-history recorder before model activity.
- SCI-07 — AGREED: keep sharing, unilateral gifting, paired gifting, reciprocity, barter, negotiated trade, credit/debt, accounting and money analytically distinct. Whether paired gifting is included in the first implementation remains open.

SCI-05 agreement is limited to the stated principles; it does not approve the final taxonomy, type-specific emergence algorithms, thresholds or first-release group types. SCI-06/07 agreement does not authorise unrelated mechanisms or numerical parameters.


## 65. SCI-05 literature review expanded — second research tranche

V3-SCI-GROUP-TAX-001 advanced to version 0.2. The second research tranche adds comparative kinship/descent, household archaeology, residential versus activity-group evidence, social identity and group-formation research.

Key findings: kin relations and descent-group membership require separate representations; family, household, house and residence are not interchangeable; residential and foraging/activity groups may have distinct and fluid membership; social identity, relational ties and corporate organisation are separate dimensions; and proposed group-formation mechanisms should be treated as competing hypotheses rather than universal rules. The review recommends a comparative terminology matrix before the taxonomy is finalised.

SCI-05 remains under research and discussion. No final taxonomy, first-release type set, emergence criteria, threshold or implementation has been approved.





## 66. SCI-05 comparative terminology matrix completed

Added V3-SCI-GROUP-MATRIX-001, version 0.1, and advanced V3-SCI-GROUP-TAX-001 to version 0.3. The matrix compares relations, networks, categories/affiliations, spatial/activity aggregations and corporate/institutional groups, including candidate terms for kinship, descent, family, household, residence, activity, cooperation, institutions and wider identity.

The principal research recommendation is a layered ontology with type-specific definitions, rather than one flat taxonomy. The matrix distinguishes broad overlapping memberships from possible type-specific exclusivity under particular descent rules. It also separates social identity from coordinated collective action, and residence from household/domestic functions.

This is research synthesis only. SCI-05 remains open; no final taxonomy, API schema, first-release type set, emergence algorithm, numeric threshold or implementation is approved.


## 67. SCI-05 terminology research: tribe, nation and confederacy

The owner identified “tribe” and “nation” as missing from the SCI-05 group terminology analysis, including the Sioux Nation example. The research matrix V3-SCI-GROUP-MATRIX-001 advances to version 0.2 and the supporting review V3-SCI-GROUP-TAX-001 to version 0.4.

Research distinguishes tribe, Tribal Nation, nation, people and confederacy/alliance. There is no universal taboo or universal preference: “tribe” remains a legal/administrative term in some contexts and part of some communities' self-designations, while also carrying colonial and sometimes pejorative associations. “Nation” can indicate sovereignty/political organisation but must not be imposed as a generic replacement. Community self-designation and context take precedence.

The Sioux Nation / Oceti Sakowin example requires separating shared peoplehood, constituent communities/governments, alliance arrangements and external legal/historical labels. This is a research conclusion, not owner approval of final taxonomy or implementation. SCI-05 remains open.


## 68. SCI-05 regional terminology research: Europe, Africa and Australia

The owner asked whether terminology sensitivities around “tribe” and “nation” also apply to earlier European peoples and to African and Australian peoples. The research matrix V3-SCI-GROUP-MATRIX-001 advances to version 0.3; V3-SCI-GROUP-TAX-001 advances to version 0.5.

Findings: in ancient/early medieval Europe, “tribe” remains a conventional historical label but may obscure shifting identities, outsider ethnonyms and political formations. In African studies, “tribe” is especially contested as a default because colonial administration sometimes fixed fluid affiliations into territorial/ethnic/administrative units; however, precolonial identities and institutions were not simply invented by colonialism. In Australia, guidance stresses specificity and the diversity of Aboriginal and Torres Strait Islander peoples, with local preferences varying; overlapping affiliations to Nation, clan, family, community, island, language and Country must be representable.

The common methodological rule is to privilege documented self-designation and context, while keeping identity, kinship, language, residence, territory, governance, alliances and external labels distinct. “Tribe” is not universally taboo; “nation” is not a universal neutral replacement. This is research synthesis, not owner approval of a final taxonomy or implementation. SCI-05 remains open.


## Geospatial technology and compatibility decisions — 28 December 2026

The owner completed an interactive review and explicitly confirmed the following policy decisions. Full rationale, scope, verification gates and outstanding work are recorded in `docs/architecture/V3_GEOGRAPHICAL_TECHNOLOGY_AND_COMPATIBILITY_POLICY_001.md` (V3-TECH-GEO-001).

| ID | Confirmed decision | Status |
|---|---|---|
| GEO-LIC-001 | Prefer MIT, BSD and Apache dependencies. Audit transitive and bundled native components. LGPL requires a specific owner-approved exception; GPL-family dependencies are excluded wherever practicable and require separate consideration. | CONFIRMED |
| GEO-LIC-002 | Approve the specific Shapely/GEOS LGPL exception for the source-first Linux installation model, with licence inventory and reassessment if distribution changes. No blanket LGPL approval. | CONFIRMED — SPECIFIC EXCEPTION |
| GEO-LIC-003 | Require a binary dependency licence audit of selected Linux wheels and bundled native components before finalising the production dependency stack. | CONFIRMED |
| GEO-PLAT-001 | Linux only is officially supported initially; Ubuntu LTS is the reference CI/development environment. Windows and macOS are outside the initial support guarantee. | CONFIRMED |
| GEO-INST-001 | Use pip and standard Python virtual environments as the primary installation route; Conda/Mamba are optional alternatives. | CONFIRMED |
| GEO-NATIVE-001 | Prefer published Python wheels; document system-managed GDAL/GEOS/PROJ as a specialist fallback. Test actual combinations for interoperability. | CONFIRMED |
| GEO-PY-001 | Official CPython support is 3.12–3.14; 3.13 is primary CI; 3.15 is experimental. | CONFIRMED |
| GEO-CI-001 | Run full geospatial integration/regression tests on 3.12 and 3.14; complete applicable suite and benchmarks on 3.13; non-blocking experimental checks on 3.15. | CONFIRMED |
| GEO-DEP-001 | Use compatible version ranges for project installation and a fully resolved pinned environment for CI/release validation; schedule compatibility checks. | CONFIRMED |
| GEO-DEP-002 | GeoPandas is optional; core simulation execution must not require it without a demonstrated architectural need. | CONFIRMED |
| GEO-IMP-001 | Minimum import target: GeoTIFF, GeoPackage, CRS identification/transformation and validated import with useful errors; Shapefile and GeoJSON where practical. | CONFIRMED |
| GEO-DATA-001 | Use synthetic data for routine tests; track source, licence, attribution, version/date and modifications for real geographical test datasets in a separate provenance/licence register. | CONFIRMED |
| GEO-CRS-001 | Require explicit CRS; never guess silently; handle axis order, units, vertical metadata and transformation provenance; use suitable projected coordinates for local distance/area. | CONFIRMED |
| GEO-VEC-001 | Validate vector geometries; never silently repair; preserve originals and record explicit repair method/outcome. | CONFIRMED |
| GEO-RAST-001 | Preserve raster data/metadata; require explicit grid-combination rules; use and record data-appropriate resampling; never silently replace NoData. | CONFIRMED |
| GEO-SPAT-001 | Preserve source precision; use double precision for continuous agent positions; keep individual, household and camp locations distinct; do not snap agents to raster centres; test tolerances. | CONFIRMED |
| GEO-BENCH-001 | Benchmark small, medium and large datasets across import/validation, memory, raster/vector queries, CRS transforms, spatial operations and scaling; measure before setting thresholds. | CONFIRMED |

**Implementation boundary:** These decisions establish policy and compatibility targets. They do not establish that the selected wheel contents have passed the licence audit, that the full Python matrix has passed, that performance targets have been achieved, or that Stage A implementation is authorised.

## Documentation authority decision — 28 December 2026

The owner confirmed GitHub as the authoritative persistent record for active V3 documentation. ChatGPT Library copies are optional reference/archive material and are not a required publication destination. See `docs/project-governance/GITHUB_AUTHORITATIVE_DOCUMENTATION_DECISION_2026-12-28.md`.


## Initial Linux architecture and NumPy wheel exception — 28 December 2026

| ID | Confirmed decision | Status |
|---|---|---|
| GEO-ARCH-001 | Linux x86_64 is the initial officially supported architecture and the target for the first binary wheel licence audit and reference installation validation. ARM64 and other architectures require separate assessment before support is claimed. | CONFIRMED |
| GEO-LIC-004 | Approve a specific, narrowly scoped exception for the standard NumPy Linux wheel's `libgfortran` component under GPL-3.0-with-GCC-exception. This is not blanket GPL-family approval; verify the exact selected wheel contents and notices, and separately review any other restricted component. | CONFIRMED — SPECIFIC EXCEPTION |

The NumPy exception does not clear a distinct LGPL component such as `libquadmath`, should one be present in the selected wheel. The actual wheel manifest and licence notices remain subject to verification. These decisions do not complete the binary dependency audit or authorise implementation/release. Full policy: `docs/architecture/V3_GEOGRAPHICAL_TECHNOLOGY_AND_COMPATIBILITY_POLICY_001.md`, Section 15.


## Binary geospatial dependency licence audit status — 28 December 2026

Added `docs/architecture/V3_BINARY_GEOPATIAL_DEPENDENCY_LICENCE_AUDIT_001.md` (V3-TECH-GEO-AUDIT-001, v0.1) and indexed it in `docs/README.md`. The report reconciles published package licences, release packaging notes and upstream dependency licence statements for the compatibility-spike versions, records the approved Shapely/GEOS and NumPy/libgfortran exceptions, and defines artifact-level exit criteria.

**Status: PRELIMINARY EVIDENCE REVIEW — NOT CLEARED.** Exact Linux x86_64 wheel archives and hashes, full ELF/native dependency manifests, wheel notice inventories, GDAL build/driver manifests and complete transitive package resolution have not yet been inspected and reconciled. Public release documentation does not substitute for that evidence. No unapproved GPL-family or proprietary component was affirmatively identified in the sources reviewed, but absence has not been proven. The report must not be represented as a completed audit or as approval to finalise production dependencies.

## 69. Main-to-V3.0.4 integration synchronisation — 29 December 2026

The `main` integration changes were merged into `v3.0.4` by a genuine two-parent merge commit, `ff5f7c92efdade6e19ab5efe6a7a7d2b65ceafbb`. The first parent is the pre-merge `v3.0.4` head `cb3446d45ef8b3a0ef6de98ad101c0367f01b8c8`; the second parent is the pre-merge `main` head `ea5c82035d3a43d7a26899a524b6e695585fea37`. `main` was not changed.

The merge used the common ancestor `3f9b38dca358a9d6a51a9ef51b155686043b92a2` and a three-way tree reconciliation. All one-sided `main` changes were carried into the `v3.0.4` tree. Four independently modified documents were reconciled manually: `docs/README.md`, `docs/project-governance/DOCUMENTATION_GOVERNANCE.md`, this decision register, and V3-DOC-007. Both branches' substantive records were retained; colliding appended register section numbers were renumbered, and a duplicated identical SCI-05 entry was removed. The resulting tree was read back and checked against the expected union of path, object SHA, mode and type entries.

The merge commit was verified to have the exact original branch heads as ordered parents. `v3.0.4` was advanced using a non-force expected-SHA ref update. GitHub Actions checks were triggered on the merge commit; their final outcomes are to be recorded after completion. This synchronisation was performed directly on the integration branch, without a PR, consistent with the owner's instruction that this branch-to-branch synchronisation did not require a PR.

## 70. Main-to-V3.0.4 integration verification closed — 29 December 2026

All five GitHub Actions checks triggered by merge commit `ff5f7c92efdade6e19ab5efe6a7a7d2b65ceafbb` completed successfully:

- Python CI — passed.
- Ruff / Python Code Quality — passed.
- Fixed-step contract — passed.
- Group registry — passed.
- H0 contract — passed.

The documentation-only follow-up commit `a66db93b4273bcbf25621dcc6f38734c9e6df442` also passed its H0 documentation/contract workflow. The merge is therefore CI-verified for the workflows triggered on these commits. This does not constitute a new scientific validation claim; existing scientific and engineering status boundaries remain unchanged.

## 71. Deterministic scenario timeline replay prototype — 29 December 2026

**Status: IMPLEMENTED PROTOTYPE; MERGED AND CI VERIFIED.** A self-contained HTML replay renderer has been added at `implementations/python/src/ui_scenario_timeline.py`, with an example entry point at `implementations/python/examples/render_scenario_timeline.py` and focused tests at `implementations/python/tests/test_ui_scenario_timeline.py`.

The renderer consumes the deterministic scenario runner's immutable frames and complete typed history. It provides recorded-frame slider, previous/next and play/pause navigation; layer selection; selected-cell inspection; clickable discrete-event entries; and a separate process-activity list. It validates run/tick identity, consistent world descriptors and complete history, and escapes embedded JSON against script termination.

This is a presentation/replay increment only. It does not issue live runtime commands, change simulation state or introduce a second clock. A local runtime command adapter remains the next UI-control step. The replay payload includes the world’s north–south origin so cell coordinates are correctly derived. No environmental equations, scheduler compatibility/default, scientific parameters, settlements or social exposure are changed.

Verification on task-branch commit `051bc3be501627e8324ef3c6794a038f673d096a`: Python CI run `52388195338` passed (1,317 tests; 100.00% line and branch coverage reported); Python Code Quality run `52388195154` passed, including Ruff lint and formatting. The branch was integrated into `v3.0.4` by two-parent merge commit `22f5d9ee808ba169b64c433de91e2d6bb8431a7c`, with original integration head `15f6225155ea2806ed8a44cb85d807b365899573` as first parent and task-branch head `2945b6f6734499ad44658fe2066420080e8c55d6` as second parent. All four workflows on the integration merge commit passed: Python CI run `52388895875` (1,317 tests; 100.00% line and branch coverage), Python Code Quality `52388895597`, V3 Python Prototype CI `52388895611`, and H0 CI `52388895615`. PR #99 was marked merged at the same merge commit. The task-branch and integration histories are preserved; no history was rewritten. An earlier formatting failure was corrected before the successful run.


## 72. UI-2 live runtime-control adapter prototype — 29 December 2026

**Status: IMPLEMENTED PROTOTYPE; MERGED AND CI VERIFIED.** A loopback-only local HTTP command adapter and browser interface have been added in `implementations/python/src/ui_runtime_control.py` and `implementations/python/src/ui_live_scenario.py`. The example entry point is `implementations/python/examples/serve_live_scenario.py`; focused tests are in `implementations/python/tests/test_ui_runtime_control.py`.

The interface creates a deterministic demo run and exposes explicit start, pause, resume, advance-to-exclusive-tick and stop commands. It delegates all state transitions and advancement to `TerrainEnvironmentSimulation`. Each command carries an expected tick and runtime revision; stale requests are rejected and the response includes the actual immutable run/environment/history view. Recent request IDs are protected by a bounded process-local idempotency cache. The browser renders runtime responses and does not own a simulation clock.

The local server binds only to loopback, validates Host and Origin, accepts JSON command bodies only, applies a 16 KiB body limit and sends no CORS permission. Runs and retry records are process-memory-only. The UI currently restores the latest run, returns up to 500 history records and offers explicit advancement only; persistent storage, history pagination, continuous play, reset, editable scenario configuration and remote access remain unimplemented. No scientific equations, hazard mechanisms, scheduler compatibility/defaults, settlement model or social exposure are changed. Detailed interface and security boundaries are in `docs/ui/V3_LIVE_RUNTIME_CONTROL_ADAPTER_001.md`. Task-branch and integration Python CI each passed 1,326 tests with 100.00% line and branch coverage; Code Quality/Ruff, V3 Python Prototype and H0 passed on both heads. Integration merge commit `0f45ca9f0df277cd525f38f48f5917b36d4e8b7d` has first parent `7c2b47a8226a5bb2b1a7710ec32a96e13baf4f56` and second parent `7737f6e749321e3218b9fa7304a2a90c50649f6c`. GitHub associates PR #100 with this merge because its head is an ancestor; the integration itself was performed directly with a two-parent commit. `main` remains unchanged.


## 73. UI-3 run selection and history pagination — 29 December 2026

**Status: IMPLEMENTED PROTOTYPE; MERGED AND CI VERIFIED.** The local UI now exposes all runs retained by the server process through an explicit run selector. It supports loading older event/process history through the existing append-stable ObservationHistory cursor, preserving the cursor's pinned snapshot while records are appended later. The server accepts a single validated cursor query parameter on GET /api/runs/{run_id}; each page remains capped at 500 records. The browser merges pages by stable sequence and refreshes from the latest page after runtime commands. No durable persistence, remote access, new clock, or scientific/environmental model change was introduced.

Implementation: implementations/python/src/ui_runtime_control.py and implementations/python/src/ui_live_scenario.py; tests: implementations/python/tests/test_ui_runtime_control.py; specification: docs/ui/V3_LIVE_RUNTIME_CONTROL_ADAPTER_001.md version 0.4.

Task head 8f542f6410c8c45445563b85ad4a6e2e1d712945: Python CI 52409982558 passed (1,329 tests; 100.00% line coverage); Python Code Quality/Ruff 52409982668 and H0 CI 52409982733 passed. Integration merge commit f4babde7e936efde69a288624b9c96e9fbd7bf5f has first parent 293f851b53929eb3ccf4eb1d4894f3ed22d8a699 and second parent task head 8f542f6410c8c45445563b85ad4a6e2e1d712945. All three integration workflows passed: Python CI 52410189807 (1,329 tests; 100.00% line coverage), Python Code Quality 52410189699, and H0 CI 52410189783. PR #101 is closed and GitHub associates it with this merge because the task head is an ancestor; integration was a direct two-parent merge, not the PR merge action. No history was rewritten. main remains unchanged.


## 74. River-channel and floodplain storage evolution — 29 December 2026

**Status: IMPLEMENTED PROTOTYPE; MERGED INTO V3.0.4; TASK-BRANCH CI VERIFIED.** The new `river_floodplain_exchange.py` mechanism calculates trapezoidal channel bankfull storage, partitions channel storage into in-channel and overbank volumes, and distributes explicit overbank volume across a declared connected floodplain cell set using an elevation-based equal-water-level storage approximation. The `river_floodplain_process.py` adapter runs at fixed-step stage 30, consumes explicit per-tick channel inflow/outflow and floodplain drainage schedules, requires consecutive ticks beginning at zero, and supports process checkpoint export/import.

The mechanism is conservative in water volume and preserves no-data outside the declared floodplain cells. It is a bathtub-style storage approximation, not a hydraulic inundation solver. It does not infer discharge, flood-wave travel time, velocity, barriers, infiltration, sediment transport or channel migration. The per-tick forcing remains explicit input; deriving channel inflows from the rainfall/D8 catchment pipeline and publishing floodplain state through observation/history/UI remain outstanding integration work. Settlement, individual, household, social exposure and accessibility models remain deferred.

Implementation: `implementations/python/src/river_floodplain_exchange.py`, `implementations/python/src/river_floodplain_process.py`. Tests: `implementations/python/tests/test_river_floodplain_exchange.py`, `implementations/python/tests/test_river_floodplain_process.py`. Specification: `docs/geography/V3_RIVER_FLOODPLAIN_STORAGE_EXCHANGE_001.md`; implementation plan: `docs/geography/V3_FIRST_INTEGRATED_GEOGRAPHY_ENVIRONMENT_SCENARIO_IMPLEMENTATION_PLAN_001.md`.

Task head `62e68869e73f4a348ff5aa40a49d3ff28537a09c): Python CI run `52415881854` passed 1,351 tests; Python Code Quality/Ruff run `52415881858` passed. Integration merge commit `30bdfab17ff16e8d397678e947a3dc59b5662061` has first parent `c13c5fb905de822c46beae0bdaed30d52bcfa473` and second parent `62e68869e73f4a348ff5aa40a49d3ff28537a09c`. PR #103 was associated with the direct merge because the task head is an ancestor; the PR merge action was not used. PR #102 was closed unmerged as a superseded validation harness. No history was rewritten.


## 75. River/floodplain integration-wide verification correction — 29 December 2026

**Status: CORRECTED FORWARD; FINAL INTEGRATION CODE QUALITY VERIFIED.** The river/floodplain prototype was integrated at `30bdfab17ff16e8d397678e947a3dc59b5662061`. Python CI on that integration commit passed 1,351 tests (run `52416100199`), but integration-wide Code Quality run `52416100227` found a Ruff formatting difference in `river_floodplain_exchange.py` that was outside the final task-branch push-diff formatting check. The source was corrected in a separate forward-only commit on `v3.0.4-river-floodplain-format-fix`; its Python CI run `52416300599` passed 1,351 tests and Ruff run `52416300624` passed. The correction was merged directly into `v3.0.4` at two-parent merge commit `d6bfcc03afb6e3c4d270270faf6c967c6600e903` (parents `a9d979302939802304c157654f28ed54a554e040` and `cdc782023405c7a45aa5229d36bdfbdea2ee9ba7`). Final integration Ruff run `52416534389` passed. PR #104 was associated with the direct merge because its head is an ancestor; the PR merge action was not used. No history was rewritten. This correction does not change the scientific mechanism or its stated limitations.


## 76. Rainfall-to-river-to-floodplain coupling and UI observation extension — 29 December 2026

**Status: IMPLEMENTED; MERGED INTO V3.0.4; TASK AND INTEGRATION CI VERIFIED.** The stage-20 environmental rainfall/runoff process now feeds a stage-30 `RainfallRiverFloodplainStepProcess`. The coupling uses the existing D8 runoff and river catchment accounting path to derive assigned reach inflows from same-tick local runoff. Explicit per-reach outflow and floodplain drainage schedules remain scenario inputs. Bankfull exceedance is partitioned into overbank volume and transferred into the existing elevation-based floodplain storage approximation.

The common environment snapshot publishes `floodplain_water_depth` and `floodplain_inundation_extent` rasters. Per-tick process history includes assigned/unassigned runoff, river/floodplain volume residuals, overbank volume, floodplain storage, maximum depth and inundated cell coordinates. Checkpoints preserve reach storage and floodplain depth. The local UI offers a built-in rainfall–river–floodplain scenario.

The built-in terrain is a deterministic synthetic valley with deliberately lowered floodplain benches. The built-in forcing uses zero channel outflow and zero floodplain drainage to isolate accumulation. These are explicit demonstration assumptions, not calibrated hydrology. No hydraulic solver, dynamic discharge law, velocity, travel time, floodplain infiltration, sediment transport or channel migration is claimed.

Implementation: `implementations/python/src/rainfall_river_floodplain_process.py`, `geography_world.py`, `terrain_environment_simulation.py`, `ui_observation_contracts.py`, `ui_runtime_control.py`, `ui_live_scenario.py`; tests in `test_terrain_environment_simulation.py` and `test_ui_runtime_control.py`.

Task head `8a7e7967c58df3f8312fa6bb69feee0931f9def2`: Python CI `52438859093` passed 1,355 tests with 100.00% line and branch coverage; Ruff `52438853979` passed. Integration merge `240bb3cecac4df08534195c60c50587b6870dd5c`: Python CI `52439121662` passed 1,355 tests with 100.00% line and branch coverage; Ruff `52439121466` passed. PR #105 was closed/associated with the direct two-parent merge because its task head became an ancestor; the PR merge action was not used. No history was rewritten.

## 77. Task-branch cleanup readiness review — 29 December 2026

The branch comparison against `v3.0.4` after merge commit `240bb3cecac4df08534195c60c50587b6870dd5c` found ten non-main task/documentation branches with zero commits ahead of integration. Their tips are ancestors of `v3.0.4` and their branch references can be deleted without losing commits:

- `docs/library-to-github-migration`
- `v3-swd15-mason-fixed-step-compatibility-assessment`
- `v3.0.4-fix-pyogrio-runtime-audit`
- `v3.0.4-rainfall-river-floodplain-coupling`
- `v3.0.4-river-flood-evolution`
- `v3.0.4-river-floodplain-format-fix`
- `v3.0.4-swd15-mason-fixed-step-compatibility-assessment`
- `v3.0.4-ui-live-runtime-controls`
- `v3.0.4-ui-run-history-navigation`
- `v3.0.4-ui-timeline-controls`

Do **not** delete `docs/library-migration-issue-86` yet: it has 35 commits ahead of `v3.0.4` not reachable from integration and requires content/history reconciliation before deletion. Keep `main` and `v3.0.4`. No branch was deleted as part of this review; cleanup awaits explicit user direction.


## 78. Multi-reach river/floodplain recession exercise — 29 December 2026

**Status: IMPLEMENTED ON TASK BRANCH; PYTHON CI AND RUFF VERIFIED; INTEGRATION PENDING.** The built-in rainfall–river–floodplain scenario now contains north and south tributary reaches converging on a main reach. Existing D8 catchment attribution assigns local runoff to the first declared reach encountered, and the existing directed-network accounting transfers upstream outflow to the downstream reach once.

The scenario includes a short explicit post-accumulation interval with non-zero outflow at all three reaches and non-zero floodplain drainage, followed by zero scheduled forcing. Per-tick history diagnostics now include total channel storage, total channel outflow and configured floodplain drainage volume. Tests exercise non-zero outflow/drainage, a decrease in floodplain storage during the post-peak interval, volume balance and checkpoint continuation.

Task branch v3.0.4-river-floodplain-recession-network, head 9e1a33d3fdb51e5f4c7ed5ce8ff1454cc741cbd3: Python CI run 52459498804 passed; Python Code Quality/Ruff run 52459498800 passed. An earlier formatting-only failure was corrected forward before the final successful Ruff run. The task branch has not yet been integrated into v3.0.4; no mainline change is claimed.

This remains a simplified catchment/channel/floodplain storage prototype. Geometry and forcing are illustrative scenario inputs, not measured hydrological data. No calibrated or predictive flood model is claimed.


### Integration and verification update

The final corrected task head 32131a6b4d4656384c0eba11b39553b68a7551af passed Python CI 52460036083 and Ruff 52460036059. First integration merge e5a5a7f48b32586482f593f32c21e4384c9f4ffd passed Python CI 52459882637; integration Ruff 52459882624 found two formatting-only lines in the changed test. The correction was made forward and integrated at second two-parent merge 676004887964226306aa57f56832c00a745a7dc3. Final integration Python CI 52460282961 and Ruff 52460282968 passed. H0 run 52459882621 passed on the first integrated documentation tree; final documentation/governance H0 run 52460492587 passed on commit 1bd1202250d00fca47c736bb1bcb7e5c154baec8. PR #106 is closed/marked merged through ancestry; the direct merge, not the PR merge action, performed integration. No history rewrite; main unchanged.


## 79. River/floodplain deterministic reference and sensitivity tests — 29 December 2026

**Status: IMPLEMENTED; MERGED INTO v3.0.4; TASK AND INTEGRATION CI VERIFIED.**

The new test module `implementations/python/tests/test_river_floodplain_reference_sensitivity.py` exercises:
- rainfall magnitude and spatial patterns against a monotonic terrain reference case;
- separate runoff attribution from two tributaries converging on a main reach;
- channel-width/bankfull storage sensitivity;
- explicit channel outflow sensitivity;
- floodplain drainage sensitivity;
- river-network and floodplain water-balance closure.

Task branch `v3.0.4-river-floodplain-sensitivity-reference-tests`, final head `029b78ec21a19ed7b272669dc2a595899133655b`, passed Python CI `52462441197` with 1,366 tests and 100.00% line/branch coverage; Ruff `52462441260` passed. Direct two-parent integration merge `7119af75123db41255df376fcad587f9ae46c9b8` has first parent `b9d5c3fb6643f661ddfba570f758f8b57d11bf2b` and second parent `029b78ec21a19ed7b272669dc2a595899133655b`. Integration Python CI `52462734406` passed 1,366 tests with 100.00% line/branch coverage; Ruff `52462734409` passed. One non-failing coverage warning reported that the pre-existing `social_dynamics` module was imported but not measured.

The first task Ruff check failed only on formatting. The formatting was corrected in forward commit `029b78ec21a19ed7b272669dc2a595899133655b`; no history was rewritten. PR #107 closed/marked merged because the task head became an ancestor after the direct merge; the PR merge action was not used. Main remains unchanged.

These tests establish internal accounting/reference behavior only. They are not external hydrological validation, empirical calibration, or evidence of predictive flood accuracy.

## 80. Phase 3.0.4 branch cleanup completion — 29 December 2026

Following the user's confirmation that branch cleanup was complete, the repository branch list was checked. At the post-cleanup check, the retained long-lived references were `main`, `v3.0.4`, and `docs/library-migration-issue-86`. The latter remains a hold because its 35 commits were not reachable from `v3.0.4` and require reconciliation before deletion.

The current task subsequently created `v3.0.4-river-floodplain-sensitivity-reference-tests`; it has now been integrated into `v3.0.4` by merge commit `7119af75123db41255df376fcad587f9ae46c9b8`. Its branch reference remains present pending any later branch cleanup decision. No further branch was deleted as part of this work.


## 81. Landscape erosion, sediment connectivity and coastal-change readiness — 29 December 2026

**Status: RECORDED FOR FUTURE ARCHITECTURAL READINESS; NOT APPROVED FOR CURRENT IMPLEMENTATION.**

Added `docs/geography/V3_LANDSCAPE_EROSION_SEDIMENT_AND_COASTAL_CHANGE_READINESS_001.md` (V3-SCI-LAND-EROSION-001, v0.1).

The note distinguishes:
- terrestrial soil erosion and hillslope sediment mobilisation;
- river sediment transport, deposition and remobilisation;
- coastal geomorphic change and shoreline erosion;
- coastal vegetation loss/degradation as a distinct driver affecting sediment retention, substrate stability, hydrodynamic attenuation and habitat;
- downstream nearshore exposure, coral-reef/ecosystem response, fisheries and human livelihood effects.

It records a modular future architecture based on shared spatial representation, separate typed stores/states, explicit sediment flux contracts and budgets, optional process modules, versioned terrain changes and downstream exposure interfaces. Ecological and fishery outcomes must not be hard-wired as direct universal functions of erosion volume.

No erosion, sediment, coastal, vegetation, reef or fisheries process is authorised or implemented by this record. Current V3 rainfall–runoff–river–floodplain work remains a water-storage/accounting prototype. This is an architectural foresight record only.

## 82. Soil-water losses and seasonal antecedent-moisture forcing — 29 December 2026

**Status: INTEGRATED INTO v3.0.4; POST-INTEGRATION PYTHON CI, RUFF AND H0 VERIFIED.**

The existing environmental state already represents soil-water storage as a raster in millimetres and constrains infiltration by remaining storage capacity. The accepted implementation extension adds optional per-interval evapotranspiration-demand and deep-percolation-demand rasters. Actual losses cannot exceed available soil water. The deterministic update order is rainfall infiltration, surface overflow/runoff, actual evapotranspiration, then actual deep percolation. The water-balance equation explicitly accounts for both losses. The recurring process accepts tick-indexed forcing schedules and preserves them in checkpoint state.

This enables antecedent wetting/drying and seasonal forcing experiments without introducing an independent soil store. The demand rasters are explicit scenario inputs; they are not generated by a climate/vegetation model. Deep percolation leaves the modelled soil store but is not yet received by a groundwater state. Soil capacity and infiltration capacity remain scalar parameters; spatial soil properties and volumetric water content are not implemented.

Implementation files:
- implementations/python/src/environment_state.py
- implementations/python/src/environment_step_process.py
- implementations/python/src/terrain_environment_simulation.py

Tests: implementations/python/tests/test_environment_state.py, including bounded soil-water losses, four-interval wetting/drying and checkpoint restoration of forcing schedules.

Task branch v3.0.4-soil-moisture-seasonal-water-balance, final code head 2d497a4198ac2d7ed3a0762011a7637c6e7dc982: Python CI 52467363640 passed 1,369 tests; Ruff 52467363584 passed. The initial task CI attempts found a missing pair of result fields and a pre-existing UI timeline label assertion; both were corrected forward. A formatting-only Ruff failure was also corrected forward. No history was rewritten. Integration and integration CI remain pending.


## 82. Validate the integrated development source before opening a pull request — 29 December 2026

**Status: ACCEPTED METHODOLOGY REQUIREMENT.**

Following integration of a task branch into the active development/integration branch, the resulting merged source must pass the applicable required test, CI and code-quality gates before the review pull request is opened. Task-branch success is necessary but not sufficient: the merged tree is a distinct candidate source state and can expose conflicts or interactions with previously integrated contributions.

The required evidence is tied to the exact integration commit SHA. If the integration branch advances, or a fix is made after a failure, affected gates must be rerun against the resulting combined/corrected SHA. Failures and corrections remain visible in Git history. Only after the merged development source has passed may the increment be presented as review-ready in a PR.

This requirement applies to both single-contributor and multi-contributor operation. Concurrent contributions increase the likelihood of integration-only regressions and make this gate essential. The PR is a review mechanism, not a substitute for post-integration validation.

Operational sequence and checks are recorded in `docs/project-governance/V3_API_AND_ARCHITECTURE_REVIEW_PROGRAMME_001.md`, section “Post-integration validation before pull-request creation”.


**Integration record:** methodology documentation merged to `v3.0.4` by two-parent commit `af5ac7ed7894805446d1a41f4bf3f8b1afdbfdd9`. This was a documentation-only change; the H0 documentation/governance workflow is the applicable verification gate. No source-code or full Python-suite result is implied by this record.


## 83. Spatial soil capacity and infiltration properties — 29 December 2026

**Status: IMPLEMENTED, MERGED INTO v3.0.4 AND POST-MERGE VERIFIED.**

The accepted next increment adds optional spatial rasters for soil-water storage capacity and infiltration capacity per model interval. These are cell-wise properties, not additional water stores. Existing scalar capacities remain backward-compatible fallbacks. The soil-water update applies the cell-specific limits to infiltration and remaining storage capacity, retains the existing conservative water balance, and preserves no-data semantics. This does not introduce soil taxonomy, pedotransfer functions, hydraulic conductivity, groundwater, climate-derived evapotranspiration or a calibrated soil model.

Implementation branch: `v3.0.4-spatial-soil-properties`. Current implementation includes validation and application in `environment_state.py` and `environment_step_process.py`, with unit and process-level tests in `test_environment_state.py`. The latest corrected task commit is `b04ab477629cbc4535c5478a05fea2e80f9cdabd`; Ruff run 52474994262 passed. Python CI run 52474994249 was still in progress at the time of this record. Do not integrate or open a review PR until task checks pass, then validate the exact merged integration SHA before opening the PR.


## 84. Spatial soil-property scenario and UI inspection — 29 December 2026

**Status: IMPLEMENTED, INTEGRATED INTO v3.0.4 AND POST-MERGE VERIFIED.**

The built-in simulator UI now offers a spatial_soil scenario that exercises the existing optional cell-wise soil-water capacity and infiltration-capacity rasters. It uses the existing runtime and environmental process, publishes the property rasters through the immutable environment observation contract, and exposes them through the existing layer selector and selected-cell panel. The two-zone values are illustrative: infiltration capacity 0.5/4.0 mm per model tick interval and soil-water storage capacity 3.0/12.0 mm. They are not measured or inferred soil properties.

The scenario identifier is checkpointed so restore reconstructs the same deterministic configuration. Tests cover API scenario selection, visible property layers, differing soil-water accumulation under symmetric rainfall and checkpoint continuation. No new model clock, scheduler, soil ontology, groundwater, soil hydraulic inference, climate-derived forcing, erosion, sediment, coastal processes or social exposure are introduced. Arbitrary raster editing/import remains future work.

Implementation branch: v3.0.4-ui-spatial-soil-properties. Source commits: 59d6037155b9067cfb8fef2f607212eee70b010e (implementation), 89ff914470a9420ec2696eacb2aa7007735d53d2 (formatting correction), 65a83d2c8ac57faead049cc456a5cc31ca8ca4b6 (Ruff correction) and a892f8cd5b02b3f822d6706d6573d62c74520ef8 (unit explanation and HTTP UI assertion). Final task Python CI 52477731414 passed 1,378 tests with 100.00% line and branch coverage; Ruff 52477731508 passed; H0 52477880122 passed on the documentation update. The earlier Ruff formatting failures were corrected in forward commits 89ff914470a9420ec2696eacb2aa7007735d53d2 and 65a83d2c8ac57faead049cc456a5cc31ca8ca4b6; no history was rewritten. Integrated into v3.0.4 by two-parent merge 7b9a22a0135dd8afa044123404c54d745bd5e7a5 (first parent a4318f4991f5fc8a7990005b502f168e2eadf82d; second parent ff18191e27135ad741cf0f59b3b053605abf4dd2). Post-integration Python CI 52478162138 passed 1,378 tests with 100.00% line and branch coverage; Ruff 52478162083 and H0 52478162299 passed. The task-branch formatting failures and forward corrections remain in Git history. main remains unchanged. Integration-to-main review PR #109 was opened on 29 December 2026: https://github.com/andy-sizer/social_dynamics_simulation/pull/109. The PR is open, targets main from v3.0.4, and GitHub reports mergeable_state=clean. It has not been merged.


## V3-PY-PKG-001 — Python package architecture and early reorganisation

**Date:** 30 December 2026  
**Status:** CONFIRMED  
**Decision:** Reorganise the growing Python implementation into a logically structured `social_dynamics_simulation` package under `implementations/python/src/`. Do not continue expanding the flat source-module layout. Perform the migration incrementally, preserving behaviour, tests, deterministic results, checkpoint semantics and Git history.

**Rationale:** The existing source directory contains more than 70 modules across several distinct responsibilities. Continuing to add modules at one flat level will make navigation, dependency control, maintenance and developer onboarding increasingly difficult. The cost of restructuring is worth paying early, before further growth increases migration complexity.

**Constraints:** The initial package layout is a target for refinement, not a rigid taxonomy. Complete a module-responsibility/dependency/public-import audit before moving files. Keep foundational contracts independent of domain packages; separate data ingestion from simulation physics; keep UI interaction behind runtime contracts; avoid circular imports and permanent compatibility shims. Move coherent groups and verify each integration increment. Do not rewrite history.

**Affected document:** `docs/architecture/V3_PYTHON_PACKAGE_ARCHITECTURE_AND_MIGRATION_001.md`.  
**Implementation status:** Canonical package migration implemented on `v3.0.7-python-package-architecture`: 77 canonical modules and 33 package initialisers are present, with 77 top-level compatibility facades/re-exports and 112 test modules. Frozen V2 modules are grouped under `legacy/v2`; examples/benchmarks use canonical imports where appropriate. Python CI was still running on source/test candidate `525392c1801ff5f8c2bb31eb52c7db1a05365ed2`; Python Code Quality was queued on later head `64d74b12bf9d3ec98287dbf17a374007111dbe72` after the Ruff exclusion was adjusted to keep frozen V2 implementation files unchanged. Scheduler comparative benchmark CI passed on `e9f9d420a249b9d0b73ed46614de5ca78b1f7302`. Packaging metadata/editable-install verification remains pending a separate packaging decision. No PR or merge to integration/main has occurred. The three coupled river/floodplain process moves made in one tree commit rather than distinct rename commits are explicitly documented; Git history will not be rewritten.  
**Provenance:** Explicit owner approval in the Social Dynamics Simulation discussion, 30 December 2026.


## 97. Python package architecture integration target and review status — 30 December 2026

The project owner confirmed that `v3.0.7` is the integration target for `v3.0.7-python-package-architecture`. Comparison confirms the task branch is a direct descendant of the target (293 commits ahead, zero behind). Pull request [#113](https://github.com/andy-sizer/social_dynamics_simulation/pull/113) is open against `v3.0.7` for review; it has not been merged. The PR includes the complete accumulated branch history (260 changed files), not merely the final packaging increment. Preserve all history; do not rewrite or cosmetically consolidate it.

Verification recorded for code SHA `dbfa18afa299f4f56744aaff67e19efba826cc4f`: Python CI run `52674742630` passed (1,570 tests, compileall, package build/install smoke tests and 100.00% configured line/branch coverage); Python Code Quality run `52674742641` passed. The current PR head is `ad25a163f2645acd16ae516345a4219d9332138f`, reached by documentation-only commits after the tested code SHA. Current-head PR workflow results are not yet available. Do not merge until PR review and required current-head checks are complete.

The V3/V2 boundary evidence is specifically a static source-import guard over canonical V3 package sources. It is not a universal proof against all indirect runtime coupling. Optional dependency compatibility and the deferred geospatial licensing audit remain follow-up work.



## 98. Canonical-only Python package surface and PR readiness correction — 30 December 2026

The project owner withdrew the previous proposal to retain top-level V2 compatibility facades. All current consumers are project-controlled; the sole supported import namespace is `social_dynamics_simulation.*`. Frozen V2 implementation and behaviour remain under `social_dynamics_simulation.legacy.v2`, without top-level aliases. The 77 flat source facades and setuptools `py-modules` declaration have been removed.

A static tree audit confirms 110 Python source files under `implementations/python/src`, no top-level Python source modules, and 95 Python test modules. All 27 workflow YAML files have been audited for source paths and embedded Python imports; stale paths/imports found in geography, scheduler, social and V2 study workflows have been migrated to canonical package paths. The Ruff allow-list was deduplicated and now includes the new canonical-only regression test. Python CI now checks the actual wheel and source distribution for top-level Python modules and canonical package presence.

PR #113 was opened before this final cleanup and consistency audit was complete. That was premature; its open state does not imply review readiness. The PR body and architecture/inventory records have been corrected accordingly. Current-head Python CI and Python Code Quality remain queued, so the new workflow and archive checks are implemented but not yet verified. No merge is authorised or implied. The outstanding gate is a broader review of changed source/test/docs references, behavioural coverage after facade-test removal, and successful required workflows on one exact final head.



## 99. Full-file canonical import audit and exact-head CI status — 30 December 2026

The follow-up audit inspected all 110 canonical package source files and all 100 changed Python test/example/benchmark/experiment files. It found and corrected stale flat-module imports in V3 configuration, scheduler scenarios/adapters, group diagnostics, UI observation contracts, scheduler stress benchmarking and affected tests. A Scheduler Comparative Benchmark CI test-collection failure caused by an `engine_hybrid` import was traced to stale scenario-harness imports and corrected. The V2.0.6 study's model path was also corrected to the canonical V2 package path. Workflow coverage and compile targets were reconciled with canonical modules, and duplicate scheduler-workflow targets were removed.

At exact branch/PR head `f3b97a26f4c7e5ed4fe6539f91bb585c25bca807`, GitHub Actions has 18 applicable PR workflow runs queued, including Python CI and Python Code Quality. None has yet completed; queued is not passed. PR #113 remains open and unmerged. It was opened prematurely before the final audit, and it is not yet review-ready. Full-suite, coverage, build/install, Ruff and applicable dedicated workflow success must be confirmed on one exact final head before review.


## 99. Retire V1/V2 from the maintained source tree — 2 January 2027

**Status:** CONFIRMED by explicit project-owner approval. The maintained product source, tests, runners, benchmarks, CI workflows and release-specific documentation are V3-only. Earlier V1/V2 source is removed from the current repository tree, not erased from Git history. Historical research findings, limitations and exact data-archive provenance are retained in the version-neutral scientific record. Original datasets remain in the retained Library archive and are not duplicated in Git. V3 schema/checkpoint compatibility identifiers are preserved where they form part of actual V3 contracts.
