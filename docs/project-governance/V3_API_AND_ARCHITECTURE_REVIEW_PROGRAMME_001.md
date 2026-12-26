# V3 API and Architecture Review Programme — Contract Readiness Register

**Status:** Active review programme; assessments are provisional until owner approval  
**Review branch:** `v3.0.3-api-contract-review`  
**Integration branch:** `v3.0.3`  
**Baseline:** V3.0.2 released; V3.0.3 integration baseline at `4203fe205a015481a2dbde89ed86df55aa3ba27f`  
**Date:** 25 December 2026

## 1. Purpose

This register defines the complete review scope needed to bring the V3 software architecture and public interfaces to the point where each has a reviewable API contract and an implementation task plan. It is not an approval of any proposed contract and does not authorise implementation.

The review is broader than scheduler runtime control. It covers existing public Python modules, draft API contracts, scientific-domain boundaries, cross-cutting infrastructure, reproducibility, testing, and operational interfaces. Existing prototypes remain evidence to inspect, not automatic specifications.

## 2. Contract-readiness status vocabulary

- **Existing draft — review required:** a contract exists but has not passed cross-contract consistency and implementation-readiness review.
- **Proposal required:** public behaviour exists or is intended, but no complete contract has been found.
- **Conditional:** an interface can be specified, but a scientific or policy choice must be approved before implementation.
- **Ready for owner decision:** a complete proposal will define signatures, schemas, invariants, validation, errors, state effects, ordering/concurrency and acceptance tests. “Ready” does not mean approved.
- **Approved:** only after explicit project-owner approval is recorded.
- **Implemented / verified:** only after code, tests and CI evidence are checked against the approved contract.

No item in this register is marked approved merely because a draft or prototype exists.

## 3. Existing API contract inventory

| Area | Existing contract / implementation | Preliminary disposition |
|---|---|---|
| Group and party registry | `V3_GROUP_REGISTRY_API_CONTRACT_001.md`; `social_groups.py` | Existing draft — review lifecycle, identity, event atomicity, temporal ordering, concurrency and entity references |
| Affiliation experiment | `V3_AFFILIATION_EXPERIMENT_API_CONTRACT_001.md`; `social_affiliation_experiments.py` | Existing experimental draft — keep H1 explicitly unvalidated; review evidence denominators, policy versioning and missingness |
| Synthetic affiliation scenarios | `V3_SYNTHETIC_AFFILIATION_SCENARIO_API_CONTRACT_001.md`; `social_affiliation_scenarios.py` | Existing draft — review scenario schema, provenance, expected outcomes and separation from scientific inference |
| Typed interaction evidence | `V3_INTERACTION_EVIDENCE_API_CONTRACT_001.md`; `social_interaction_evidence.py` | Existing draft — review directedness, completeness semantics, event identity, duplicate policy and time-window coverage |
| Observation and measurement | `V3_OBSERVATION_MEASUREMENT_API_CONTRACT_001.md`; `social_observation_evidence.py` | Existing draft — review sampling effort, uncertainty bounds, comparability keys, missingness and conflict summaries |
| Relationship episodes | `V3_RELATIONSHIP_EPISODE_API_CONTRACT_001.md`; `social_relationship_episodes.py` | Existing draft — review directed/undirected identity, overlapping episodes, temporal closure, provenance and event ordering |
| Explicit-input collective action H0 | `V3_COLLECTIVE_ACTION_H0_API_CONTRACT_001.md`; `collective_action_h0.py` | Existing draft — review field completeness, controlled vocabularies, interval/event boundaries, cross-record constraints and immutable construction |
| Multi-individual group-party schedule | `V3_MULTI_INDIVIDUAL_GROUP_PARTY_SCHEDULE_API_CONTRACT_004.md` | Existing draft — review cross-entity schedule semantics and reconcile with group/party registry lifecycle |
| Group registry API | `V3_GROUP_REGISTRY_API_CONTRACT_001.md` | Existing draft — reconcile with schedule, H0, relationship and event-ledger contracts |
| Scheduler runtime | `V3_0_3_RUNTIME_LIFECYCLE_OWNER_DECISION_001.md` and `V3_0_3_SCHEDULER_ADAPTER_LIFECYCLE_CONFORMANCE_001.md` | RUN-D1..D8 approved; implementation across runtime and all five adapters in CI verification; checkpoint/restore and live switching remain separate contracts |

The API-contract folder README establishes that these documents govern public interfaces, behavioural contracts, validation, errors and conformance tests. The review must therefore reconcile contract prose with actual implementation and test behaviour; no contract is complete while its tests or neighbouring contracts contradict it.

## 4. Additional public interfaces requiring contracts or explicit exclusion

The following source modules and boundaries must be reviewed. An interface may be classified as internal/private, but that classification must be explicit and justified rather than accidental.

### 4.1 Runtime and scheduler execution
- `scheduler_runtime.py`: run creation, run advancement, lifecycle, immutable inspection, run listing, operation serialization, failure handling.
- `scheduler_registry_factory.py`: supported scheduler catalogue, provider injection, default selection, registry construction and validation.
- Five adapter modules: provider protocol, initialization, advance semantics, model-state ownership, cleanup, diagnostics and declared capabilities.
- Native scheduler prototypes: common time/horizon semantics, event ordering, completion/quiescence, cancellation and failure behaviour.
- `process_des.py`: process lifecycle, event ownership, external event triggering, deadlock/quiescence, failure and checkpoint limitations.
- `scheduler_experiment.py` and `scheduler_adapters.py`: experimental harness API, scenario semantics, trace schema and separation from production runtime APIs.

### 4.2 Social-domain ledgers and evidence
- `social_groups.py`: group/party identity and membership lifecycle.
- `social_affiliation_experiments.py` and `social_affiliation_scenarios.py`: opportunity/evidence/policy boundary and synthetic data generation.
- `social_interaction_evidence.py`: directed typed events and observation windows.
- `social_observation_evidence.py`: observer/method/protocol provenance, uncertain event time and report conflicts.
- `social_relationship_episodes.py`: externally supplied relationship assertions and lifecycle.
- `collective_action_h0.py`: explicit scenario ledger, with no endogenous behavioural mechanism.
- `social_group_diagnostics.py`, `social_group_scenarios.py`, and `social_group_schedule_diagnostics.py`: diagnostics and scenario APIs, including read-only guarantees.

### 4.3 Shared infrastructure and public tooling
- `input_validation.py`: supported value domains, exception taxonomy, aggregation versus fail-fast, nested structures and schema evolution.
- `registry_event_adapters.py`: event identity, schema version, producer sequence, provenance, event-type catalogue and deterministic adaptation.
- Event catalogue and future event-log sink: distinguish local producer order from global chronology; define persistence, deduplication, replay and schema evolution before implementing a unified log.
- Model/configuration boundary: preserve V2 frozen model semantics; specify V3 configuration separately rather than modifying V2 APIs.
- RNG and reproducibility: seed ownership, named streams, deterministic scheduler tie-breaks, checkpoint state and cross-implementation conformance.
- Checkpoint/restore: versioned data format, compatibility, integrity, provenance and recovery guarantees.
- Diagnostics/observability: typed diagnostics, metrics, logs, traces, correlation IDs, error provenance and retention.
- Experiment/benchmark interfaces: workload schema, seed blocks, output schemas, provenance, incomplete-run handling and statistical reporting.
- CLI and user-facing run controls: config validation, scheduler selection, runtime switching, output destinations and exit/error contract.
- Shared cross-language conformance fixtures: language-neutral input/output formats, numeric tolerances and reproducibility scope.

## 5. Cross-contract design rules to apply everywhere

1. **Identity:** distinguish entity IDs, episode IDs, event IDs, producer-local sequence IDs and run IDs. State each uniqueness scope and whether IDs are caller-supplied or generated.
2. **Time:** define unit, integer/continuous domain, inclusivity, half-open intervals, same-time ordering, monotonicity and boundary-event rules. Do not assume every scheduler or social ledger has identical time semantics without evidence.
3. **Missingness:** distinguish absent record, explicit negative, unknown, incomplete sampling and not applicable. Never turn missing evidence into a zero or a negative observation.
4. **Directionality:** state whether pair identity is ordered, canonical undirected, or represented by separate directed observations. Do not lose actor/target direction in summary keys.
5. **Provenance:** preserve source, observer, method, protocol, producer, version and transformation history where relevant.
6. **Mutation:** state append-only versus mutable state, transaction atomicity, snapshot immutability and whether returned objects are detached.
7. **Validation:** validate all public inputs before state mutation; reject booleans where integer/numeric values are intended; define cross-field and cross-record constraints.
8. **Errors:** define exception/result types, stable error codes where useful, offending field/record context and atomicity after failure.
9. **Determinism:** define stable ordering and reproducibility scope; avoid relying on dictionary insertion order or caller list order unless expressly part of the contract.
10. **Concurrency:** specify thread/process ownership, operation serialization and safe external event ingress. A lock on a registry does not imply thread safety for the underlying ledger or scheduler.
11. **Versioning:** version schemas and serialized artefacts; define forward/backward compatibility and unknown-field policy.
12. **Scientific neutrality:** data structures must not quietly implement a scientific hypothesis. Explicit-input H0, evidence ledgers and experimental H1 remain distinct.
13. **Scheduler neutrality:** all five scheduler alternatives remain supported. No benchmark winner, global ranking, or silent default change. Users select at run start and live switching remains a required capability, subject to safe pair-specific support.
14. **Testing:** every public operation needs contract tests; stateful APIs need transition/property tests; integrations need cross-ledger tests; statistical claims need reproducible study protocols and uncertainty reporting.

## 6. Initial high-priority review findings

### 6.1 Scheduler runtime — high priority, owner-approved implementation complete and CI-verified

The initial audit identified live mutable `SimulationRun` exposure, missing runtime-owned advancement, absent per-run mutation protection and incomplete cleanup/completion semantics. These gaps have been addressed in the current implementation: public APIs return immutable detached snapshots, mutations are serialized per run with `RUN_BUSY`, all five adapters implement the lifecycle protocol, and process-DES enforces thread affinity, reverse-order cleanup and live-waiter quiescence. Python CI (776 tests), Code Quality, and applicable scheduler workflows have passed; see `V3_0_3_SCHEDULER_ADAPTER_LIFECYCLE_CONFORMANCE_001.md`.

### 6.2 Registry/event chronology — high priority

The group and relationship registries maintain their own append-only event sequences and reject local time regression. The event adapter preserves producer-local sequence and stamps run/stream identity, but explicitly does not establish chronology between producer streams. A global event log must not sort solely by tick or concatenate producer streams and pretend that this yields causal order. A global ordering policy needs a model-level causal/phase/priority contract, or the event log must preserve only partial order and producer-local order.

### 6.3 Evidence ledgers — high priority

Interaction windows, affiliation opportunities, observation reports and relationship episodes represent different evidence constructs. Their denominators, completeness, directionality, uncertainty and missingness must not be collapsed into a generic “social tie” API. Cross-ledger integration should use explicit typed references and transformations, with no implicit inference.

### 6.4 H0 collective action — high priority

H0 is a data-preservation and descriptive-summary layer. It must not infer interests, participation, coordination, contribution fulfilment, group formation or outcome causation. Its schema and temporal conventions need reconciliation with the group registry and event catalogue before implementation promotion.

### 6.5 Configuration and validation — high priority

The V3 shared validator and the V2 model's strict Config validator serve different versioned model boundaries. The review must specify whether V3 run configuration composes a V2 model configuration or defines a new model schema; it must not accidentally expand or mutate the frozen V2 public API.

## 7. Required contract deliverables

Each reviewed area must produce one of:
- a complete API contract ready for owner approval;
- a revised contract plus a short decision record for unresolved choices;
- an explicit internal/private interface declaration;
- a documented deferral with dependencies and acceptance criteria.

A complete contract must include:
1. status, module and scope;
2. public types and field schemas;
3. public operations and signatures;
4. preconditions and validation;
5. success results and deterministic ordering;
6. state changes and atomicity;
7. errors and failure recovery;
8. time, identity, missingness and provenance semantics where applicable;
9. concurrency and lifecycle semantics where applicable;
10. invariants and property-based test obligations;
11. integration and regression tests;
12. versioning and compatibility;
13. explicit exclusions and unresolved decisions.

## 8. Proposed work packages and dependency order

| Package | Deliverable | Depends on |
|---|---|---|
| WP-01 | Scheduler runtime API contract and lifecycle state machine | Runtime and adapter review |
| WP-02 | Common scheduler adapter/provider contract and time semantics | WP-01; five adapter inspections |
| WP-03 | Checkpoint/restore format and capability contract | Model-state ownership; RNG contract |
| WP-04 | Safe live scheduler-switch protocol and 20 directed pair matrix | WP-02, WP-03, deterministic trace semantics |
| WP-05 | Group/party registry contract reconciliation | Existing group and schedule contracts |
| WP-06 | Unified evidence semantics and per-ledger contract revisions | Affiliation, interaction, observation, relationship contracts |
| WP-07 | H0 collective-action contract finalisation | WP-05, WP-06, event/time semantics |
| WP-08 | Event catalogue, producer adapter and log contract | Registry contracts; chronology policy |
| WP-09 | Shared input/configuration validation contract | Model/version boundary and schema inventory |
| WP-10 | Diagnostics, logging, tracing and run provenance contracts | WP-01, WP-08, WP-09 |
| WP-11 | Experiment, benchmark and result-artifact contracts | WP-02, WP-09, reproducibility policy |
| WP-12 | CLI and user-facing control contract | WP-01, WP-09, WP-10 |
| WP-13 | Shared cross-language conformance contract | Scientific model specification and stable data schemas |

The packages may be reviewed in parallel where dependencies allow, but implementation should not start for a package until its public contract and acceptance criteria are approved.

## 9. Review exit criteria

The review programme is ready for implementation planning when:
- every public source module is classified as public API, internal implementation detail, or experimental-only;
- every public API has an owner-reviewable contract;
- all cross-contract conflicts are resolved or explicitly recorded as decisions;
- scientific hypotheses are separated from data representation and infrastructure;
- task dependencies, acceptance tests and CI requirements are identified;
- no unresolved decision is hidden inside a source-code default.

This register does not claim that the full review is complete. It establishes the inventory, common review rules, priority findings and work-package sequence.

## 10. Explicit project constraints

- V2.0.2 and other historical releases remain immutable; V2.0.4 and V2.0.7 release history is not rewritten by V3 work.
- V3.0.2 is released and serves as the current scheduler-prototype baseline.
- V3.0.3 is the integration branch; development/review branches are scoped and named by task.
- All five scheduler prototypes remain supported alternatives; no winner is selected.
- Runtime scheduler selection is available at run creation; live scheduler switching is a required architectural capability but is not claimed safe for any pair until proven.
- Pull requests are opened only when review-ready; merge requires explicit owner approval.


## Review progress update — 26 December 2026

A further static implementation/API/CI review has been completed and recorded in:

- `docs/architecture/V3_API_AND_ARCHITECTURE_REVIEW_SCHEDULER_VALIDATION_OPERATIONS_002.md`

The review covers the runtime and all five scheduler adapters; time/horizon semantics; lifecycle, cleanup and immutable inspection; directed scheduler transfer and checkpoint proposals; V3 input validation; RNG ownership; event catalogue/service boundaries; H0 policy decisions; diagnostics/provenance; benchmark artefacts; CLI controls; cross-language conformance; and a static audit of all listed GitHub Actions workflow branch filters.

**High-priority operational finding:** the inspected workflow branch filters generally target V3.0.1/V3.0.2 and do not match the active V3.0.3 integration or review branch. GitHub metadata also reports no branch protection or required status checks on main, v3.0.3 or the review branch. The detailed document defines a repair task set and retains the owner-controlled PR/merge policy; no protection-plan or paid-plan change is assumed.

This is a static review only. No tests or workflows are claimed to have passed. No source code was changed. The review proposals are not approved implementation contracts until the owner decides the open items.

The review programme remains open. Work packages are not marked complete merely because a proposal document exists.


## Review programme closure — proposal-level review completed

**Date:** 26 December 2026  
**Status:** Review programme completed to API-contract/proposal level; owner approval and implementation remain outstanding.

The following review outputs now exist:
- `V3_API_IMPLEMENTATION_READINESS_AUDIT_001.md`
- `V3_API_AND_ARCHITECTURE_REVIEW_SCHEDULER_VALIDATION_OPERATIONS_002.md`
- `V3_CROSS_DOMAIN_API_REVIEW_EVIDENCE_REGISTRY_EVENTS_001.md`
- `V3_API_CONTRACT_RECONCILIATION_AND_REMEDIATION_001.md`
- `V3_SCHEDULER_RUNTIME_CONTROL_API_REVIEW_001.md`
- `V3_SCHEDULER_RUNTIME_CONTROL_IMPLEMENTATION_GAP_REVIEW_001.md`

All eight existing domain contract families have been reviewed to proposal level. The additional runtime, adapter, validation, RNG, checkpoint, event-service, diagnostics, benchmark, CI, CLI and cross-language areas have also been given proposed contracts, dependencies and task IDs. Public modules have been inventoried from the current Python source tree and corresponding tests/workflows have been inspected where available.

**Closure means:** the identified review areas have a documented assessment, proposed remediation or explicit unresolved decision, and associated tasks. It does not mean all contracts are approved, all design decisions are settled, or implementation is ready as one package. The remaining owner decisions and task dependencies are recorded in the review documents. No source implementation changes are implied by this closure.

### CI branch convention and V4 reminder

V3 workflows now use generalised branch filters `v3.*` for dotted version branches (including versioned task/review branches) and retain `v3/**` for slash-style V3 branches. General Python CI and quality workflows include `v3.*` as well. This avoids editing branch filters for every V3 patch/minor branch.

**At the V4 transition, update these filters to the agreed V4 equivalents (e.g. `v4.*` and `v4/**`), central CI documentation/policy, path filters and version-specific test/coverage matrices.** Keep V3 filters while V3 branches remain supported.

### Remaining owner approval gates

1. Shared time/interval and scheduler endpoint semantics.
2. Runtime lifecycle, concurrency and failure cleanup.
3. V3 config schema and structured validation — owner-approved and implementation completed; see the CFG/VAL decision packet for verification evidence and the explicit empty-scientific-schema limitation.
4. RNG algorithm/stream derivation.
5. Checkpoint fidelity levels and schema.
6. Event service ordering, durability and idempotency.
7. H0 statuses/intervals and validation aggregation.
8. API-04 unknown-individual result semantics.
9. API-05 observation-window directionality and codebook versioning.
10. API-06 chronology/backfill and identity semantics.
11. API-07 uncertainty-window and observer-comparability rules.
12. CI dependency/coverage policy and workflow-trigger verification.
13. CLI scope and language-neutral interchange/numeric policy.

The review branch remains a review branch. Do not open a PR until implementation work is separately approved and the relevant tests/checks run successfully. The owner retains merge authority.


### CI remediation execution result

The generalised branch filters were committed on the review branch. GitHub Actions subsequently reported 17/17 triggered push workflows completed successfully, including the shared Python CI and quality workflows and the focused V3 workflows. The affiliation-scenario workflow was subsequently updated to run on V3 branch pushes as well as pull requests; push run 51916501747 completed successfully. One separately expected SimPy workflow filename could not be fetched and remains outside this verification. See the scheduler/operations review for the workflow-by-workflow result and limitations.


## Foundational contract decision packet — 26 December 2026

A consolidated owner-decision proposal has been added:

- `docs/architecture/V3_FOUNDATIONAL_CONTRACTS_TIME_VALIDATION_RNG_RUNTIME_001.md`

It specifies four dependency-ordered foundations: TIME-01 canonical integer ticks, half-open intervals and exclusive scheduler horizons; VAL-01/CFG-01 separate V3 validation/configuration while preserving V2; RNG-01 run-owned deterministic named streams with algorithm choice still open; and RUN-01 lifecycle, per-run operation serialization, immutable snapshots and cleanup/failure behaviour.

**Readiness:** ready for owner decision, not approved. No source code has been changed and no implementation is authorised by this proposal. The owner decision IDs and unresolved alternatives are recorded in the contract packet. Implementation order is time, configuration/validation, RNG, common adapter contract, then runtime. Checkpoint/restore and live scheduler switching remain separately contracted work and are not implicitly approved.


## Owner decision and follow-on audit — 26 December 2026

- **TIME-D3 approved:** the common V3 adapter/runtime horizon is exclusive. Advancing to T processes scheduled work strictly before T and leaves work exactly at T pending.
- The approval is recorded in `V3_FOUNDATIONAL_CONTRACTS_TIME_VALIDATION_RNG_RUNTIME_001.md`. TIME-D1, TIME-D2 and TIME-D4 remain pending; no other foundational contract decisions are implied.
- Source-level inspection found current native inclusive semantics in the MASON, Mesa-style hybrid, engine-hybrid and custom process-DES prototypes; the fixed-step adapter's step-count mapping is already consistent with an exclusive boundary. All five require exact-boundary conformance coverage. The detailed gap and proposed TIME-T01 remediation are in `V3_SCHEDULER_EXCLUSIVE_HORIZON_CONFORMANCE_AUDIT_001.md`.
- **Implementation status:** not started. This is a source-level review, not an execution test. Native inclusive methods should remain backward compatible while adapters are normalised through explicit exclusive operations; do not subtract an arbitrary epsilon.


## Second time-domain decision — 26 December 2026

- **TIME-D1 approved:** integer ticks are the initial public V3 model-time domain. Public V3 times and advancement targets are exact non-negative integers; bool and float inputs are rejected. Fractional/sub-tick model time requires a separately versioned representation.
- The scheduler conformance audit now distinguishes internal numerical solver substeps from public model time. Internal substeps may remain an implementation detail only if they do not leak fractional model timestamps or schedule public events at fractional times; any genuine sub-tick model chronology requires a separate versioned decision.
- **TIME-D2 and TIME-D4 remain pending.** The exclusive horizon (TIME-D3) and integer public time domain (TIME-D1) are approved; no other time or foundational policy is implied.


## Third time-domain decision — 26 December 2026

- **TIME-D2 approved:** all V3 time intervals use half-open boundaries `[start, end)`; start included, end excluded. A point event at tick `T` belongs to the interval starting at `T`, not the interval ending at `T`.
- TIME-D1 (integer public ticks), TIME-D2 (half-open intervals), and TIME-D3 (exclusive advancement horizon) are now approved. TIME-D4 (public time value objects versus validated integer tick parameters) remains pending.
- This approval is a contract decision, not implementation evidence. Scheduler native APIs and adapters still require conformance changes and exact-boundary tests as detailed in the scheduler audit.


## Time-contract implementation progress — 26 December 2026

Implementation of approved TIME-D1, TIME-D2 and TIME-D3 is recorded in [V3 Time Contract Implementation 001](../architecture/V3_TIME_CONTRACT_IMPLEMENTATION_001.md).

- Shared integer tick validation is in place; all five runtime adapters expose integer `advance_to(T)` and use exclusive target semantics.
- Event-capable native schedulers now provide `run_before(T)`; fixed-step advancement already executes the half-open tick range. Native inclusive methods remain legacy prototype operations and are not used by runtime adapters.
- H0 point records at an episode's exclusive end are now rejected. Existing group, relationship and observation interval queries were checked against the half-open convention.
- New boundary and validation tests were added; adapter and scheduler workload tests were updated. The scaling benchmark workload now uses integer ticks and exclusive horizons.
- GitHub Actions Python CI passed on commit `b39baf1753137188b7d5dbc3f9e28fdbbe0f912b` (702 tests passed in that run). Python Code Quality passed on the final source/test commit `57cb69c20733aea1c470d780574edccc46f69cd8`. The common scheduler scenario harness also passed on that commit. Engine-hybrid and Mesa-hybrid focused workflows passed on subsequent source commits; H0 focused CI passed before the final endpoint correction, which is covered by the full passing Python suite.
- This is implementation progress, not closure of TIME-D4, CFG/VAL, RNG or RUN decisions. No source implementation is approved beyond the three time decisions; no PR has been opened or merged.

- **V3 Scheduler Comparative Benchmark CI:** passed on both ubuntu-latest and ubuntu-24.04; correctness/repeatability tests, repeated comparative benchmark, compilation and artifact upload passed. Stress-results report generation also passed on ubuntu-24.04. No scheduler winner is selected from these results; the benchmark remains a characterization exercise.


## Fourth time-domain decision — 26 December 2026

- **TIME-D4 approved by the project owner:** the initial public V3 API uses validated integer tick parameters with centralised validation. Public `ModelTime` and `TimeInterval` value-object classes are not included in the initial API.
- Together with TIME-D1 (integer ticks), TIME-D2 (half-open intervals) and TIME-D3 (exclusive advancement), all four foundational time decisions are now approved.
- The implementation already uses the approved integer representation through the shared `validate_tick` validator and integer scheduler/runtime signatures. No new source-code change was needed for TIME-D4; the foundational contract and implementation records have been reconciled to this decision.
- This approval does not approve CFG/VAL, RNG, RUN, checkpoint/restore, or live scheduler-switching contracts. No PR has been opened and no merge has been performed.


## CFG/VAL owner decision packet prepared — 26 December 2026

A source-informed owner-decision package is now available:

- `docs/architecture/V3_CONFIG_VALIDATION_OWNER_DECISION_PACKET_001.md`

The packet records the source-level boundary between the frozen V2 `Config` / `validate_config` path and the current scheduler runtime `RunConfig`. It proposes a distinct versioned V3 schema and parser, separation of scientific model configuration from operational runtime configuration, deterministic aggregate validation reports, strict type/range handling, rejection of unknown fields by default, deep immutability, and side-effect-free validation.

Six owner decisions are presented:
- CFG-D1 — separate V3 schema and validation entry point; V2 unchanged.
- CFG-D2 — reject unknown fields by default, with explicit extension namespace only.
- CFG-D3 — separate model and runtime configuration.
- CFG-D4 — independent native V3 model schema, with an explicit V2 adapter only where comparison requires it.
- VAL-D1 — aggregate deterministic reports for whole configurations; fail-fast for single-value/single-operation boundaries.
- VAL-D2 — strict types, no implicit coercion, detached inputs and deeply immutable parsed configuration.

**Status at preparation:** ready for owner decision. **Subsequent owner decision (26 December 2026): all six CFG/VAL decisions approved and implementation authorised.** The decision packet and foundational contracts now record that approval. No source files or tests were changed as part of the approval-recording update; no PR was opened and no merge was performed. The README index includes the decision packet.


## CFG/VAL owner approval recorded — 26 December 2026

The project owner approved all six recommendations in CFG-D1 through CFG-D4 and VAL-D1 through VAL-D2. The decision packet and foundational contracts record the approval.

**Implementation is authorised** within the approved scope: separate versioned V3 schema/parser, strict unknown-field policy, model/runtime separation, independent native V3 schema, deterministic aggregate whole-configuration validation, strict non-coercing types and deeply immutable parsed values. Frozen V2 validation and model behaviour must remain unchanged.

The next work is implementation planning against the packet's task/acceptance matrix, followed by source changes and CI verification. No PR has been opened and no merge has been performed. RNG remains pending; RUN-D1 through RUN-D8 have since been approved as recorded in the runtime lifecycle approval section.


## CFG-T01 progress — 26 December 2026

The first approved CFG/VAL implementation task has begun on `v3.0.3-api-contract-review`.

- Added `implementations/python/src/v3_config.py` with separate versioned `V3RunConfig`, `V3ModelConfig` and `V3RuntimeConfig` records.
- Added `implementations/python/tests/test_v3_config.py` for schema versions, model/runtime separation, fail-closed empty scientific parameter catalogue, optional scheduler selection and canonical JSON.
- Added both files to the explicit Python Code Quality workflow allow-list.
- Updated the CFG/VAL decision packet and foundational contract with the implementation boundary.

The scientific parameter catalogue is intentionally empty pending the approved scientific specification. The initial runtime record contains only optional scheduler selection; RNG seed policy and other operational options remain deferred. The V2 validator and V2 source have not been modified.

**Status:** CFG-T01 implemented and verified. Final-source Python CI passed with 708 tests, 100% line and branch coverage for the configured V2 coverage targets, and compileall passed. Python Code Quality (Ruff lint/format) also passed. CFG-T02 and VAL-T01 through VAL-T07 remain outstanding. No PR or merge.


### CFG-T01 verification status

CFG-T01 is now fully verified: final-source Python CI passed with 708 tests, 100% line and branch coverage for the configured V2 coverage targets, and compileall passed; Python Code Quality passed. Detailed evidence and commit references are in the CFG/VAL decision packet.


## CFG-T02 / VAL-T01 progress — 26 December 2026

Implemented on the review branch: strict V3 raw-configuration parsing, immutable aggregate validation report, structured parse exception, schema-version checks, deterministic unknown-field reporting and documented omission defaults. The focused test suite has been expanded. The scientific model parameter catalogue remains intentionally empty pending scientific approval.

**Verification:** Python Code Quality has passed for the parser source commit; final Python CI and the subsequent test-file formatting/verification runs are still pending. Do not mark CFG-T02 / VAL-T01 closed until both workflows pass on the final source/test commit. No PR or merge.


### CFG-T02 / VAL-T01 verification update

CFG-T02 and VAL-T01 are now implemented and verified on the latest source/test commit. Python Code Quality and Python CI passed; Python CI reported 721 tests passed, 100% line and branch coverage for the configured V2 coverage targets, and compileall passed. The detailed commit and run evidence is recorded in the CFG/VAL decision packet.


### CFG-T02 / VAL-T01 closed

The V3 configuration parser and deterministic aggregate validation report are implemented and verified. Final Python CI: 721 tests passed; configured V2 line and branch coverage each 100%; compileall passed. Python Code Quality passed. The implementation remains on the development branch; no PR or merge has been performed.


## VAL-T03 progress — 26 December 2026

Added a test proving parsed configuration is detached from caller-owned input and its current model/runtime records are immutable. The model parameter mapping is currently empty by design; recursive handling for future nested scientific fields must be extended when those fields enter the approved schema. Latest test formatting correction has been committed; its Python CI and Code Quality runs are pending.


## CFG/VAL implementation completion — 26 December 2026

The owner-approved CFG-D1 through CFG-D4 and VAL-D1 through VAL-D2 implementation package has been completed on `v3.0.3-api-contract-review`.

| Task | Status | Evidence |
|---|---|---|
| CFG-T01 | Implemented and verified | Versioned V3 model/runtime/run configuration records |
| CFG-T02 | Implemented and verified | Strict parser, defaults and unknown-field rejection |
| VAL-T01 | Implemented and verified | Stable issue codes/paths and deterministic aggregate report |
| VAL-T02 | Implemented; tests added | Exact-integer and finite-real fail-fast validators, ranges, property-based tests |
| VAL-T03 | Implemented and verified | Detached input and immutable parsed configuration tests |
| VAL-T04 | Implemented; tests added | Pure scheduler registry preflight for all five supported IDs; no backend creation |
| VAL-T05 | Implemented; tests added | V2 Config/validator regression; V2 source files unchanged |
| CFG-T06 | Implemented; tests added | Versioned JSON fixtures and canonical round-trip/rejection tests |
| VAL-T07 | Implemented; tests added | No run creation, RNG use, factory construction, registry mutation or output-directory side effects |

**Scientific-schema limitation:** the native V3 scientific parameter catalogue remains intentionally empty because the approved scientific field specification has not yet supplied concrete parameters. Strict numeric scalar helpers are implemented and tested, but no model field or numeric default has been invented. Nested scientific-field validation must be extended alongside any future approved nested fields.

The implementation record and exact scope/deferred boundaries are in `V3_CONFIG_VALIDATION_OWNER_DECISION_PACKET_001.md`. Final Python CI and Code Quality results are recorded in the verification follow-up. This completion does not approve RNG, runtime lifecycle, checkpoint/restore, live scheduler switching, CLI/interchange or cross-language contracts.

The branch remains unmerged. PR preparation follows final CI verification; merge remains subject to explicit owner approval.


### Final verification and PR readiness — 26 December 2026

- **Python CI:** run `51916655951` passed on code/test commit `afaffd7020e307e9f573b2c9a7d5c11be027b9e0`; 743 tests passed, compileall passed, and configured V2 line/branch coverage was 100% / 100%.
- **Python Code Quality:** run `51916655913` passed; Ruff lint and formatting checks succeeded.
- **V3 Affiliation Scenario CI:** push run `51916501747` passed, including its focused 100% line/branch coverage and compile checks. The workflow now runs on matching V3 pushes and pull requests.
- Earlier remediation evidence remains: 17/17 triggered push workflows passed; common scheduler scenario harness and comparative scheduler benchmark workflows passed. The separately expected SimPy workflow remains unverified.

The CFG/VAL package is implementation-complete and verified within its approved scope. The current scientific parameter catalogue remains empty pending scientific field approval; no model parameters or defaults were invented. V2 source remains unchanged. The branch is ready for a review-ready PR to `v3.0.3`; merge remains reserved to the project owner.


### PR #68 final integration status — 26 December 2026

PR #68 is open from `v3.0.3-api-contract-review` into `v3.0.3`. At final head `f94eda798140b75cbf051504e20a7250915d589f`, all 16 PR-triggered workflows passed:

- Python CI: run `51916975867`, 743 tests passed, compileall passed, configured V2 coverage targets 100% line and branch.
- Python Code Quality: run `51916975937`, Ruff lint and formatting passed.
- Comparative scheduler benchmark: run `51916975928`, both Ubuntu matrix jobs passed, including repeated comparative and scaling runs, RSS measurements and the ubuntu-24.04 medium stress report.
- All scheduler prototype, common harness, affiliation, H0, evidence, relationship and registry-event workflows passed. Full run IDs are recorded in the CFG/VAL owner decision packet.

The earlier PR-triggered formatting failures in `event_scheduler.py`, `fixed_step_scheduler_adapter.py` and `process_des.py` were corrected. The final MASON-style event scheduler contract workflow then passed.

The PR is review-ready; it is **not merged**. No scheduler winner/default change is proposed. V2 remains untouched. The scientific V3 parameter catalogue and other deferred contracts remain as documented.

### PR #68 merge confirmation — 26 December 2026

GitHub confirms PR #68 was merged by the project owner into `v3.0.3` on 26 December 2026. Merge commit: `28fe558203251bbc9f7cf3f98c9a384a35f8eb6d`. The review branch `v3.0.3-api-contract-review` was deleted after merge, as confirmed by the project owner. This supersedes earlier status statements in this document that described PR #68 as open or awaiting merge. The merge incorporates the approved TIME and CFG/VAL foundations and their recorded verification; it does not approve the separately deferred RNG, RUN, checkpoint/restore, live scheduler-switching, CLI/interchange or cross-language contracts.

## Runtime lifecycle owner-decision package — 26 December 2026

Following the merge of PR #68, the next contract-first work item is the basic V3 runtime lifecycle. A dedicated owner-decision document has been prepared:

- [V3.0.3 Runtime Lifecycle — Owner Decision Document 001](../architecture/V3_0_3_RUNTIME_LIFECYCLE_OWNER_DECISION_001.md)

The package is on branch `v3.0.3-runtime-lifecycle-decision`, created from `v3.0.3` at baseline `9bca547ccdba175aa9cebc730b8e03b7108696cb`. It proposes eight decisions covering lifecycle states/transitions, create/start/advance separation, immutable snapshots, per-run concurrency, cleanup, failure semantics, completion versus quiescence, and synchronous explicit advancement.

**Historical status at preparation:** proposal ready for owner decision. Superseded by the owner approval recorded immediately below; RUN-D1 through RUN-D8 are approved and implementation is authorised on `v3.0.3-runtime-lifecycle-decision`. The runtime-owned state machine, detached snapshots, per-run mutation guard, and lifecycle surface for all five adapters are now committed. Process-DES quiescence, cleanup and thread-affinity handling are included. Full CI verification has since passed on the implementation branch. RNG policy, checkpoint/restore, live scheduler switching, state editing, CLI/interchange and cross-language conformance remain separate contracts.

### Runtime lifecycle owner approval — 26 December 2026

The project owner explicitly accepted all eight recommendations in [V3.0.3 Runtime Lifecycle — Owner Decision Document 001](../architecture/V3_0_3_RUNTIME_LIFECYCLE_OWNER_DECISION_001.md): RUN-D1 through RUN-D8 are approved without amendment. The runtime-owned lifecycle and five-adapter conformance implementation are present and CI-verified on branch `v3.0.3-runtime-lifecycle-decision` (Python CI: 776 tests passed; Code Quality and applicable scheduler workflows passed).

The approved policy includes six lifecycle states, distinct create/start/advance operations, immutable detached snapshots, per-run reject-while-busy concurrency (`RUN_BUSY`), explicit cleanup, terminal failure semantics without an unsupported rollback promise, completion/quiescence distinction, and synchronous explicit advancement. Checkpoint/restore, live scheduler switching, RNG policy, state editing, CLI/interchange and cross-language conformance remain separate work and are not approved by this decision.


### Runtime lifecycle PR #69 — 26 December 2026

The approved runtime lifecycle implementation and five-adapter conformance work has been submitted in [PR #69](https://github.com/andy-sizer/social_dynamics_simulation/pull/69), from `v3.0.3-runtime-lifecycle-decision` into `v3.0.3`. GitHub reports the PR open and mergeable with a clean merge state. It is unmerged; project-owner review and approval are required before merge. The PR records 776 passing Python tests, compileall, Ruff lint/format, and passing Engine and Mesa workflow evidence. Coverage qualifications and deferred RNG, checkpoint/restore, live scheduler switching, CLI/interchange and cross-language work are stated in the PR description.


### PR #69 check remediation — 26 December 2026

The initial PR check failure was isolated to Ruff formatting in `scheduler_runtime.py`; lint and the other workflow checks were not failing. The formatting-only correction was committed as `42663fca116d07bf3a2518ce01b1e06752d62621`. The subsequent PR-triggered Python CI (776 tests and compileall), Python Code Quality, Engine Hybrid, Mesa Hybrid and MASON Event Scheduler workflows all passed (run IDs `51938700253`, `51938700252`, `51938700289`, `51938700266`, and `51938700299` respectively). PR #69 remains open and unmerged pending project-owner review.


## PR #69 merge confirmation — 26 December 2026

GitHub confirms PR #69 was merged into `v3.0.3` by the project owner on 26 December 2026. Merge commit: `18c79f878b86573051dede939675ab2faacca772`. The development branch `v3.0.3-runtime-lifecycle-decision` was deleted after merge. This supersedes the earlier PR #69 entries in this register that described the PR as open and unmerged. All five PR workflows passed on the final PR head; the merged runtime lifecycle is now part of the integration baseline. No merge was performed by the assistant.

## RNG-01 owner-decision packet prepared — 26 December 2026

The next foundational review item is RNG-01. The proposal [V3 RNG-01 — Run-Owned Deterministic Random Streams: Owner Decision Packet 001](../architecture/V3_RNG_01_OWNER_DECISION_PACKET_001.md) is prepared on `v3.0.3-rng-01-owner-decision`, based on the merged `v3.0.3` baseline. It compares Philox4x64-10, Philox4x32-10, Threefry and PCG64DXSM, and presents recommendations for RNG-D1 through RNG-D5. Status is **ready for owner decision; not approved; no implementation authorised**. Checkpoint/restore and live scheduler switching remain separate future contracts.


## RNG-01 owner approval and implementation — 26 December 2026

The project owner explicitly accepted all five recommendations in [V3 RNG-01 — Run-Owned Deterministic Random Streams: Owner Decision Packet 001](../architecture/V3_RNG_01_OWNER_DECISION_PACKET_001.md), without amendment. RNG-D1 through RNG-D5 are approved: per-run ownership/injection; deterministic named streams; Philox4x64-10 with derivation schema v1; immutable versioned snapshots and language-neutral vectors; and mandatory caller-supplied 128-bit seed by default with explicitly requested, recorded OS entropy mode.

The first implementation slice is committed on `v3.0.3-rng-01-owner-decision`: `run_rng.py`, `test_run_rng.py` and `v3_rng_vectors_v1.json`. It implements the pure-Python bit generator, path derivation, raw 64-bit stream access, seed provenance, snapshot serialization and restore validation. Focused tests cover the Random123 known-answer vector, project vectors, stream isolation, snapshot continuation, invalid inputs, entropy provenance and counter exhaustion.

**Status:** implementation slice committed; GitHub Actions verification pending. The current slice does not yet wire the RNG into runtime/model stochastic call sites or the run manifest. Those are follow-on tasks. V2 remains unchanged; full simulation checkpoint/restore and live scheduler switching remain separate.


### RNG-01 verification checkpoint — 26 December 2026

Latest implementation/test head `1371c87239ff6c7ca2769cbc09b97eadcb973e05`: Ruff passed (run `51949611746`); Python CI run `51949611773` remained in progress. The preceding head passed 814 tests and compileall, with coverage qualified to configured V2 targets only. Final verification is not complete until the latest Python CI run concludes successfully. PR #70 remains draft/open/unmerged.


### RNG-01 first-slice verification — 26 December 2026

The initial RNG core source/test commit `1371c87239ff6c7ca2769cbc09b97eadcb973e05` passed Python CI run `51949611773` (815 tests and compileall) and Python Code Quality run `51949611746` (Ruff lint and formatting). Coverage qualification: 100% applies only to configured V2 coverage targets, not the RNG module. Documentation-only commits followed; runtime/model injection and run-manifest integration remain outstanding.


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



## V3 checkpoint and restore review item — 26 December 2026

The next foundational review item after merged RNG-01 (PR #70) is full simulation checkpoint/restore. Owner-decision packet: `docs/architecture/V3_CHECKPOINT_RESTORE_OWNER_DECISION_PACKET_001.md`, branch `v3.0.3-checkpoint-restore-contract`.

The proposal is grounded in the current runtime and scheduler adapters. The runtime has a run-owned model/RNG context, manifest, mutation lock and lifecycle boundary, but the five scheduler registrations currently advertise state export/import as unsupported. A detached `RunSnapshot` is not a resumable checkpoint. Scheduler continuation requires native queue/time/counter state and explicit model-process state. Arbitrary Python generator frames and callback closures must not be serialised.

**Review status:** CR-01 through CR-09 are proposed for owner decision. Implementation is not authorised until the owner approves or amends the contract. Targeted scope is exact same-scheduler restore at safe points; live scheduler switching/cross-scheduler migration remains separate. The packet defines staged all-scheduler support, truthful capability reporting, a verification programme and review-ready PR requirements.


## Implementation update — Phase 1 foundation (26 December 2026)

CR-01 through CR-09 were explicitly approved by the project owner. Phase 1 implementation is underway on branch `v3.0.3-checkpoint-phase1`, based on the approved contract branch.

Implemented so far:
- `implementations/python/src/checkpointing.py`: immutable detached checkpoint envelope, schema `sds-v3-checkpoint-v1`, canonical JSON encoding, SHA-256 integrity verification, strict field/version/duplicate-key/non-finite-number/size validation, 128 MiB maximum envelope, and atomic local-file storage with temporary-file verification before publication. No pickle or executable deserialisation.
- `SchedulerRuntime.create_checkpoint`: safe-point capture under the per-run mutation lock; requires a live backend, explicit registration export/import capability, backend state export protocol and explicit model state codec. It checks that export did not consume RNG state.
- `SchedulerRuntime.restore_checkpoint`: strict model/scheduler/config/manifest/RNG provenance validation, staged model/RNG reconstruction, scheduler restore without calling normal initialisation, no-draw check, tick consistency check, and publish-after-success. Restored runs are paused and retain the logical run ID.
- `recovery_provenance`: records a distinct recovery-instance ID and source checkpoint ID.
- Tests cover canonical round trips, detached payloads, digest corruption, duplicate keys, non-finite values, schema validation, atomic storage, unsupported schedulers, mutation-lock safe points, RNG no-draw behaviour, restoration and recovery provenance.

Current limitation: **none of the five production scheduler adapters has been enabled for checkpoint export/import yet**; their registrations still advertise both capabilities as false. This is intentional and prevents unsupported checkpoints being offered. Scheduler-specific queue/process continuation codecs and full all-scheduler split-run equivalence remain subsequent implementation work. Producer cursors and external-input cursors currently have empty payloads because those integrations are not yet attached to the runtime.

CI on the branch has exposed test-fixture issues which are being corrected. The latest observed Python Code Quality run passed Ruff lint and formatting; Python CI is still running on the then-current head. This is not yet a review-ready implementation PR.


### Fixed-step scheduler checkpoint support — 26 December 2026

The fixed-step scheduler is now the first production prototype with an explicit checkpoint protocol:
- `FixedStepABM` exports/restores its tick, started state, registration order and process identities.
- Every registered process must provide a stable `checkpoint_process_id`, `checkpoint_state_schema_version`, `export_checkpoint_state()` and `restore_checkpoint_state(payload)`. Missing process codecs fail closed as unsupported.
- The fixed-step backend rebuilds process objects from the restored model state using its process provider, then imports scheduler/process continuation state without stepping or invoking model callbacks. The provider must be a pure reconstruction factory; runtime checks that it does not consume RNG state.
- A split-run equivalence test compares uninterrupted execution with checkpoint/restore/continue and reaches the same model count and tick.

Verification on implementation commit `cc387561c26b67298d732b79d005bdd6c8544c55`:
- Python CI: **864 passed in 33.56s**, compileall passed, and the configured coverage gate reported 100.00% line and branch coverage for its configured targets (not a claim of 100% coverage for checkpoint modules).
- Python Code Quality/Ruff passed.
- V3 Fixed-Step ABM Prototype CI passed (lint, formatting, tests and compile).

The other four production schedulers (MASON event, Mesa hybrid, engine hybrid and SimPy process DES) remain checkpoint-disabled pending their own explicit event/process continuation codecs. Producer cursors and external-input cursors remain empty until those integrations are attached.
