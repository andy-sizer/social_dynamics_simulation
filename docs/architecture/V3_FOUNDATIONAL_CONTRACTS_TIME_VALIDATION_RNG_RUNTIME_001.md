# V3 Foundational Contracts — Time, Validation, RNG and Runtime 001

**Status:** Consolidated foundational decision record; approval and implementation status are recorded per contract section. TIME, CFG/VAL, RUN and RNG decisions have since been owner-approved; implementation evidence is recorded per contract.  
**Review branch:** `v3.0.3-api-contract-review`  
**Baseline:** V3.0.2 released; V3.0.3 remains the integration line.  
**Date:** 26 December 2026

## 1. Purpose and implementation boundary

This document converts the foundational recommendations from the V3 review programme into a single decision packet. It specifies the dependencies that must be agreed before runtime implementation can be safely divided into engineering tasks:

1. canonical V3 model time and scheduler horizon semantics;
2. V3 configuration and validation, without changing the frozen V2 validator or V2 model;
3. run-owned deterministic random-number streams;
4. runtime lifecycle, operation serialization, immutable inspection and failure handling.

This is a contract proposal only. It does not authorize source changes, alter V2, select a preferred scheduler, or claim that live scheduler transfer is already safe. All five scheduler implementations remain supported alternatives. Scheduler selection at run creation and the architectural requirement for live switching remain in force.

## 2. Dependency order

| Order | Contract | Required inputs | Blocks |
|---|---|---|---|
| 1 | TIME-01 | Owner decision on tick and horizon boundary | Adapter contract, ledgers, traces, checkpoints |
| 2 | CFG-01 / VAL-01 | Version boundary and composition of model/runtime config | Run creation, CLI, experiment harness |
| 3 | RNG-01 | Algorithm/version and stream derivation decision | Reproducibility, checkpoint/restore, switching |
| 4 | RUN-01 | TIME-01, CFG-01, RNG-01 and adapter contract | Runtime implementation and user controls |

A contract may be approved independently only where its dependencies are explicitly accepted. Implementation should follow this order; no implementation should infer a missing policy from current prototype behaviour.

## Decision record — 26 December 2026
- **TIME-D1 — APPROVED:** integer ticks are the initial public V3 model-time domain. Public V3 time values are exact non-negative integers; booleans and floats are rejected. Fractional/sub-tick time, if later required, needs a separately versioned representation and must not be introduced through implicit float widening.
- **TIME-D2 — APPROVED:** all V3 time intervals use half-open boundaries `[start, end)`. The start is included and the end is excluded; a point event at tick `T` belongs to an interval beginning at `T`, not one ending at `T`. Adjacent intervals therefore do not double-count a boundary event.


- **TIME-D3 — APPROVED:** exclusive-horizon advancement. Advancing to target tick `T` processes scheduled work strictly earlier than `T`; work scheduled exactly at `T` remains pending for the next advancement. This approval applies to the proposed shared V3 scheduler contract and its conformance tests.
- **TIME-D4 — APPROVED (owner approval, 26 December 2026):** the initial public V3 API accepts validated integer tick parameters, using centralised validation. `ModelTime` and `TimeInterval` are not public value-object classes in the initial API. Shared internal helpers remain permissible, provided public signatures and serialized data retain the approved integer representation.
- **Remaining decisions at the time of this original record:** CFG/VAL and RUN were then pending; both have since been approved in their respective owner decision packets. RNG decisions remain pending. TIME-D1 through TIME-D4 are approved; implementation evidence is recorded separately.

## 3. TIME-01 — Canonical V3 time contract

### 3.1 Proposed public domain

Initial V3 model time is a non-negative integer tick. Python booleans are invalid even though `bool` subclasses `int`. Floating-point values, NaN, infinity, negative values and implicit unit conversions are rejected.

Public API parameters and returned model-time values use validated non-negative integers. Centralise validation in the shared tick validator; reject bool, floats, strings, negative values and implicit conversions. Do not expose `ModelTime` or `TimeInterval` as public value-object classes in the initial API. Internal helper types may be used privately if they do not leak into public signatures or serialized contracts. If a legitimate model requirement later needs sub-tick time, add a separately versioned representation (for example integer sub-ticks with a declared scale); do not silently widen this contract to floats.

### 3.2 Interval and event boundaries

- Every duration interval is half-open: `[start, end)`.
- A point event at tick `T` belongs to an interval beginning at `T`, not one ending at `T`.
- Adjacent intervals `[A, B)` and `[B, C)` neither overlap nor leave a gap.
- Zero-length intervals are invalid for duration records. Point events remain separate point records.
- Query APIs must state whether they accept an interval, a point tick, or both; no implicit inclusive-end interpretation.

### 3.3 Scheduler horizon proposal

Standardize adapter advancement as:

```python
advance_to(target_tick: int) -> AdvanceResult
```

The proposed semantics are exclusive-horizon advancement: process scheduled work with model time strictly earlier than `target`, then expose the run at boundary `target`. Work scheduled exactly at `target` remains pending for the next advancement. The target must not precede the current model time. Advancing to the current time is a valid no-op.

This makes advancement from `A` to `B` correspond to elapsed interval `[A, B)`, consistent with ledger and observation-window conventions. It is a proposed common contract, not a claim that current adapters already conform. Each adapter must prove that same-time ordering, cancellation, rescheduling and completion semantics can implement it.

### 3.4 Required result and errors

`AdvanceResult` should report the requested target, resulting model time, number of executed scheduler actions (not social events), whether the run is quiescent before the target, and any scheduler-specific diagnostic metadata in a namespaced extension. It must not expose mutable backend objects.

Reject invalid time values, backward advancement and unsupported scheduler states before mutating run state. A backend failure moves the run to `failed` with a structured failure record; the contract must state whether the backend can guarantee atomic advancement. Until that is proven, do not promise rollback of partially executed model events.

### 3.5 Acceptance tests

- bool, float, negative, non-finite and malformed values rejected;
- half-open interval adjacency, overlap and boundary-event properties;
- every adapter agrees on events before/at/after target boundary;
- same-time deterministic ordering and cancellation/rescheduling tests;
- no-op advancement at current time;
- backward advancement rejected without state change;
- cross-scheduler conformance fixtures use the same trace and boundary expectations.

### 3.6 Owner decision required

**TIME-D1:** approve integer tick as the initial V3 public time domain.  
**TIME-D2:** approve half-open intervals and point-event boundary rule.  
**TIME-D3:** approve exclusive-horizon `advance_to(T)` semantics (events at T remain pending).  
**TIME-D4 — APPROVED:** expose validated integer tick parameters in the initial public API, with centralised validation; do not expose public `ModelTime` / `TimeInterval` value classes.

## 4. VAL-01 / CFG-01 — V3 validation and configuration contract

### 4.1 Version boundary

- Preserve the frozen V2 `Config`, V2 validator and V2 model semantics unchanged.
- Introduce a distinct V3 configuration schema and validation entry point.
- V3 may compose a V2 model configuration as an explicitly versioned nested component only if the composition does not mutate or widen V2 behaviour.
- Runtime execution settings (scheduler choice, diagnostics, checkpoint policy, output settings) are distinct from scientific model parameters.

### 4.2 Proposed public types and operations

```python
@dataclass(frozen=True, slots=True)
class ValidationIssue:
    code: str
    path: str
    message: str

@dataclass(frozen=True, slots=True)
class ValidationReport:
    issues: tuple[ValidationIssue, ...]

    @property
    def is_valid(self) -> bool: ...

def validate_v3_config(raw: Mapping[str, object]) -> ValidationReport: ...
def parse_v3_config(raw: Mapping[str, object]) -> V3RunConfig: ...
```

The report is deterministic: issues are ordered by input traversal order with a documented stable tie-break for cross-field checks. Paths use a stable notation such as `model.resource_capacity` or `runtime.scheduler_id`. Error codes are stable machine-readable identifiers; messages are explanatory and may improve without changing codes.

Single-value and single-operation APIs fail fast with documented exception classes and stable codes. Whole-configuration/scenario validation returns all independent issues in a deterministic report. No public validator silently coerces values.

### 4.3 Validation rules

- Reject bool where integer or numeric values are expected.
- Reject unknown keys by default for versioned configuration; any extension namespace must be explicit.
- Reject NaN/infinity and invalid numeric ranges.
- Validate cross-field constraints and scheduler capability compatibility before run construction.
- Validate nested mappings/sequences recursively and detach caller-owned mutable containers into immutable canonical values.
- Configuration is deeply immutable after parsing; a frozen outer dataclass containing mutable nested dictionaries/lists is not sufficient.
- Validation must not allocate a run, consume RNG, instantiate a backend or mutate global registries.
- Failed validation leaves all application state unchanged.

### 4.4 Proposed configuration separation

`V3RunConfig` contains at least:
- `schema_version`;
- `model_config` (versioned scientific parameters);
- `runtime.scheduler_id` (optional; omission delegates to the declared registry default);
- `runtime.seed` (explicit root seed or explicit policy for generating one);
- `runtime.diagnostics` and `runtime.checkpoint_policy` (optional operational controls, each with its own schema/version).

The selected scheduler is an execution strategy, not a scientific model parameter. Changing it must not silently change model configuration, default parameters or benchmark interpretation.

### 4.5 Acceptance tests

- table-driven tests for every field domain, boundary and cross-field constraint;
- bool-as-int rejection, unknown-key policy, non-finite values and nested malformed data;
- stable issue codes, paths and deterministic issue order;
- deep immutability and detachment from caller-owned inputs;
- validation has no RNG/backend/run side effects;
- invalid configuration fails before run allocation;
- regression tests prove V2 config and validator behaviour unchanged.

### 4.6 Owner decisions required

**CFG-D1:** approve separate V3 schema and validator, with V2 unchanged.  
**CFG-D2:** approve strict unknown-key rejection by default.  
**CFG-D3:** approve model/runtime configuration separation.  
**CFG-D4:** decide whether V3 embeds a versioned V2 model config or defines a fully independent V3 model config.  
**VAL-D1:** approve stable issue codes and paths plus aggregate report for whole-config validation.  
**VAL-D2:** approve no-coercion and deep immutability rules.

## 5. RNG-01 — Run-owned deterministic random streams

### 5.1 Goals

Randomness is owned by each run and is reproducible independently of process-global state, wall-clock time, worker scheduling and Python's randomized hash implementation. V2 seed derivation remains unchanged.

### 5.2 Proposed API shape

```python
@dataclass(frozen=True, slots=True)
class RNGDescriptor:
    algorithm_id: str
    algorithm_version: str
    root_seed: int
    derivation_schema_version: str

class RunRandomStreams(Protocol):
    def stream(self, name: str, *indices: int) -> RandomStream: ...
    def snapshot(self) -> RNGSnapshot: ...
    def restore(self, snapshot: RNGSnapshot) -> None: ...
```

A stable label-and-index derivation creates independent named streams. Candidate stream labels include demography, resources, interaction, disease, warfare, migration and experimental mechanisms; labels are a registry/schema, not an assumption that every mechanism is implemented. Derivation must not depend on call order, object identity, UUID, wall-clock time, Python `hash()` or worker scheduling.

Every stochastic V3 API receives an injected stream or run context. No V3 model module may instantiate an unseeded global RNG. Stream state and derivation provenance are serializable through a versioned snapshot format. Restoring a snapshot must reproduce the same subsequent draws for the same algorithm/version.

### 5.3 Algorithm selection is deliberately open

The contract must identify a specific algorithm and version before implementation. A counter-based generator is a strong candidate for independent streams and parallel scheduling; however, selecting one without owner approval would prematurely constrain cross-language implementation and reproducibility. The review task is to compare candidate algorithms against:
- published specification and stable test vectors;
- Python/Rust/Julia availability or straightforward independent implementation;
- stream splitting and collision properties;
- deterministic parallel use;
- state snapshot/restore;
- performance and licensing.

### 5.4 Acceptance tests

- same descriptor and stream path produce identical sequences;
- different named paths are independent under defined test criteria;
- changing unrelated stream consumption does not alter another stream;
- results do not depend on worker completion order;
- snapshot/restore reproduces subsequent draws;
- test vectors are language-neutral and versioned;
- missing seed policy is explicit and recorded; no hidden entropy source.

### 5.5 RNG owner decisions — approved 26 December 2026

**RNG-D1:** approve per-run RNG ownership and mandatory injection.  
**RNG-D2:** approve deterministic named stream derivation, independent of call order.  
**RNG-D3:** choose the concrete algorithm/version after comparative review.  
**RNG-D4:** approve versioned RNG snapshots and language-neutral conformance vectors.  
**RNG-D5:** decide whether a root seed is mandatory for every run or whether an explicit entropy-generated seed is permitted and recorded before execution.

## 6. RUN-01 — Scheduler runtime lifecycle and operations

### 6.1 Ownership model

Separate three concerns:
1. **authoritative model state** — scientific state owned by the model;
2. **execution state** — scheduler queue, process continuation and adapter state;
3. **operational state** — lifecycle, errors, diagnostics and runtime metadata.

A scheduler adapter may own execution state but must not become the authority for unrelated model state. Runtime public APIs must not return live mutable run/backend references.

### 6.2 Lifecycle

Proposed states:

`created → running ↔ paused → stopped`  
`running → completed`  
`created/running/paused → failed`

Terminal states are `stopped`, `completed` and `failed`. Restart creates a new run from an explicit configuration/checkpoint; it does not silently reset an existing run. Whether a stopped run may be resumed is a policy decision; proposed default is no.

### 6.3 Proposed public operations

```python
start_run(config: V3RunConfig) -> RunHandle
pause_run(run_id: RunId) -> RunSnapshot
resume_run(run_id: RunId) -> RunSnapshot
stop_run(run_id: RunId) -> RunSnapshot
advance_run(run_id: RunId, target_tick: int) -> AdvanceResult
inspect_run(run_id: RunId) -> RunSnapshot
list_runs() -> tuple[RunSummary, ...]
```

Checkpoint, restore, state-edit and scheduler-switch operations remain separately contracted and must not be smuggled into these basic methods. `RunHandle`, `RunSnapshot` and `RunSummary` are immutable detached values containing IDs, lifecycle state, model time, selected scheduler ID, configuration/provenance references and structured diagnostics as appropriate. They must not expose backend objects, mutable model state, RNG internals or live references.

### 6.4 Serialization and concurrency

Initial contract: serialize all mutating operations per run. Concurrent read-only inspection may proceed only against an immutable published snapshot. Two concurrent mutating calls for one run must never interleave; either serialize in a documented FIFO order or reject the second with a stable busy/conflict error. Different runs may progress independently subject to adapter thread-safety declarations.

The runtime must define ownership and cleanup when backend construction or initialization partially fails. Resources acquired by a failed initialization are released in reverse acquisition order; cleanup errors are retained as secondary diagnostics and must not hide the primary failure.

### 6.5 Error and atomicity policy

- Invalid config fails before a run is registered.
- Duplicate/unknown run IDs and invalid lifecycle transitions return stable typed errors.
- Backend initialization failure leaves no apparently active run and performs best-effort cleanup.
- Advancement failure records the failure and transitions to `failed`; do not promise rollback of already executed model actions unless an adapter explicitly proves transactional advancement.
- Inspection never mutates the run and never leaks mutable references.
- Runtime shutdown/stop cleanup is idempotent.

### 6.6 Adapter contract dependency

The common adapter lifecycle contract has been implemented across all five schedulers: initialization, exclusive-horizon advancement, action counts, failure reporting, conservative quiescence/completion, cleanup and runtime ownership are exposed consistently. The runtime does not infer a capability from a scheduler's name or benchmark score. Python CI (776 tests), Code Quality, and applicable engine/Mesa scheduler workflows passed on the implementation branch.

### 6.7 Acceptance tests

- complete lifecycle transition matrix, including invalid transitions;
- one run's failure/state never corrupts another run;
- concurrent mutation serialization or deterministic conflict rejection;
- immutable snapshots remain unchanged after later run advancement;
- partial initialization failure and cleanup error injection;
- invalid config creates no registered run and consumes no RNG;
- adapter conformance for horizon and quiescence semantics;
- no mutable backend/state reference escapes through any public query.

### 6.8 Owner decisions required

**RUN-D1:** approve lifecycle states and terminal-state policy.  
**RUN-D2:** approve per-run mutation serialization and immutable detached snapshots.  
**RUN-D3:** approve cleanup ordering and failure semantics.  
**RUN-D4:** approve the proposed public operation set, with checkpoint/restore, state edits and switching specified separately.  
**RUN-D5:** decide FIFO serialization versus reject-while-busy for concurrent mutating calls.

## 7. Cross-cutting invariants

The following invariants apply across all four contracts:

1. V2 source and behaviour remain unchanged.
2. No scientific mechanism is inferred from infrastructure or evidence records.
3. Scheduler choice is operational; no scheduler is designated winner or silently promoted.
4. Determinism is explicit and testable; no hidden global RNG.
5. Validation precedes mutation and resource acquisition wherever possible.
6. Public snapshots/configuration are detached and immutable.
7. Every serialized artefact has a schema/version and provenance.
8. A failure must not be represented as successful completion or silently converted to an empty result.
9. Cross-language equivalence is defined by versioned fixtures and declared numeric tolerances, not by assuming identical library internals.
10. Live scheduler switching remains a required capability, but pairwise support is only claimed after safe-point transfer, state/RNG equivalence and rollback tests pass.

## 8. Implementation task sequence after approval

| Task | Scope | Exit evidence |
|---|---|---|
| FND-01 | Maintain shared integer tick validation and public integer-time signatures; no public time value classes | Unit/property tests; V3 ledger boundary tests |
| FND-02 | Specify and implement V3 config schema/parser/report | Schema tests; V2 unchanged regression |
| FND-03 | Select RNG algorithm and publish vectors | Decision record; independent implementation vectors |
| FND-04 | Implement run-owned stream derivation/injection | Determinism/isolation/property tests |
| FND-05 | Finalize common adapter contract for all five schedulers | Five-adapter conformance suite |
| FND-06 | Implement runtime lifecycle, serialization and snapshots | Lifecycle, failure-injection and concurrency tests |
| FND-07 | Integrate checkpoint and live-switch contracts | Separate approval and conformance matrix; not implied by FND-06 |

Each task is independently testable. Do not open a PR until the scoped implementation is review-ready, relevant CI has run, and limitations/risks are documented. Do not merge without explicit owner approval.

## 9. Decision record template

For each decision ID, record one of:
- **Approved** — exact proposal/version approved;
- **Approved with amendment** — amendment text recorded;
- **Deferred** — owner decision and dependency identified;
- **Rejected** — rationale and replacement direction recorded.

No silence, continued discussion or implementation convenience counts as approval.

## 10. Current readiness

This packet is a consolidated foundational decision record. TIME-D1 through TIME-D4, CFG/VAL, RNG-D1 through RNG-D5 and RUN-D1 through RUN-D8 are owner-approved. The V3 scientific parameter catalogue remains empty pending an approved scientific field specification. Full simulation checkpoint/restore, live scheduler switching, CLI/interchange and cross-language implementation remain separate work.


## Implementation status for approved time decisions — 26 December 2026

TIME-D1 (integer ticks), TIME-D2 (half-open intervals) and TIME-D3 (exclusive advancement horizon) have been implemented in the V3.0.3 review branch. Shared `validate_tick` validation, integer scheduler timestamps, `run_before(T)` operations, exclusive runtime adapter advancement, capability metadata and boundary tests are now present. H0 episode-linked point records at the exclusive end tick are rejected. See [V3 Time Contract Implementation 001](V3_TIME_CONTRACT_IMPLEMENTATION_001.md) and the [scheduler conformance audit](V3_SCHEDULER_EXCLUSIVE_HORIZON_CONFORMANCE_AUDIT_001.md).

TIME-D4 is approved: the initial public API uses validated integer tick parameters with centralised validation and no public `ModelTime` / `TimeInterval` value classes. The existing implementation's public representation is aligned with that decision. This does not approve or implement the remaining CFG/VAL, RNG or RUN contracts. Native inclusive methods are retained as legacy prototype compatibility operations; V3 runtime adapters use exclusive advancement only. Verification is recorded in the implementation note after GitHub Actions completes.


## Detailed CFG/VAL owner-decision package — 26 December 2026

The configuration and validation proposal in Section 4 is expanded into a source-informed six-decision package in [V3 Configuration and Input Validation — Owner Decision Packet 001](V3_CONFIG_VALIDATION_OWNER_DECISION_PACKET_001.md).

The detailed packet covers the V2/V3 compatibility boundary, separate model/runtime configuration, native V3 schema versus explicit V2 compatibility adapter, unknown-field policy, aggregate versus fail-fast validation, strict types/no coercion, deep immutability, side-effect freedom and acceptance tests.

**CFG-D1, CFG-D2, CFG-D3, CFG-D4, VAL-D1 and VAL-D2 remain pending owner approval.** No implementation is authorised by the packet.


## CFG/VAL owner decisions approved — 26 December 2026

The project owner explicitly approved all six recommendations in the [V3 Configuration and Input Validation — Owner Decision Packet 001](V3_CONFIG_VALIDATION_OWNER_DECISION_PACKET_001.md):

- CFG-D1 — separate versioned V3 schema and validation entry points; frozen V2 validation remains unchanged.
- CFG-D2 — reject unknown fields by default; extensions require an explicit namespace.
- CFG-D3 — separate scientific model configuration from operational runtime configuration.
- CFG-D4 — independent native V3 model schema; use an explicit, separately versioned V2 compatibility adapter only when required.
- VAL-D1 — deterministic aggregate reports for complete configurations; fail-fast for single-value and single-operation boundaries.
- VAL-D2 — strict types and ranges, no implicit coercion, detached inputs and deeply immutable parsed configuration.

**Status:** approved; implementation authorised within this scope. RNG, RUN, CLI and cross-language decisions remain deferred. Approval does not permit changes to frozen V2 behaviour. Implementation must be tested and reviewed on the current development branch; PR creation and merging remain subject to the established owner-approval workflow.


## CFG-T01 implementation status — 26 December 2026

The initial structural V3 configuration records are implemented in `implementations/python/src/v3_config.py`, with focused tests in `implementations/python/tests/test_v3_config.py`. The top-level config schema and model schema have independent version identifiers; scientific model parameters remain an empty, fail-closed catalogue until concrete fields are authorised by the scientific specification. Runtime currently contains only optional scheduler selection; omission delegates to the registry default, without changing the multi-scheduler requirement. A deterministic canonical JSON representation is provided.

This implementation supersedes the earlier illustrative field list in Section 4.4: no RNG seed field is included at this stage because root-seed/entropy policy remains part of the unapproved RNG contract. The initial V3 model record is structural only; raw-input parsing, stable aggregate validation reports and full unknown-field validation are the next tasks. The V2 validator and V2 source were not modified. CI verification is pending.


## CFG-T02 / VAL-T01 implementation status — 26 December 2026

The V3 configuration module now includes a strict raw-mapping parser and deterministic aggregate validation report. The parser rejects unknown fields at every defined schema level, requires explicit top-level and model schema versions, defaults omitted runtime configuration to an empty runtime record, and rejects explicit null/blank scheduler IDs. It returns an immutable typed record or raises a structured exception carrying the complete validation report.

The current scientific parameter catalogue remains empty; no scientific parameters have been invented. The initial stable issue-code set and focused tests are recorded in the CFG/VAL decision packet. CI verification for this increment is pending.


## CFG/VAL implementation completion — 26 December 2026

All six CFG/VAL decisions (CFG-D1–D4, VAL-D1–D2) are approved and the associated implementation tasks are complete on `v3.0.3-api-contract-review`.

- V3 has a distinct versioned schema/parser and immutable model/runtime configuration envelopes. V2 `Config`, `validate_config`, and model source remain unchanged.
- Unknown fields are rejected at each defined schema level; whole-config validation returns a deterministic immutable report; parsing returns a complete immutable config or raises a structured exception.
- Strict scalar validators reject bool/float/string coercion for integer fields, reject bool and non-finite/overflowing values for real fields, and enforce declared inclusive bounds.
- Runtime preflight resolves the selected/default scheduler against registry metadata without constructing a backend. All five supported scheduler identifiers are tested; no scheduler is ranked or selected as a winner.
- V2 regression, canonical JSON/version fixtures, property-based scalar validation and side-effect tests are included. Omitted scheduler selection stays omitted in canonical JSON; explicit null remains invalid.

**Important scope boundary:** the V3 scientific parameter catalogue is deliberately empty pending an approved scientific model field specification. No scientific field or default has been invented. The reusable scalar validation boundaries are implemented; field-specific and recursive nested-schema rules will be attached when concrete scientific fields are approved. The current side-effect tests establish no run creation, RNG consumption, backend factory call, registry mutation or output-directory creation during validation/preflight.

Final Python CI and Code Quality evidence is recorded in the CFG/VAL owner decision packet. The CI's 100% coverage threshold applies to the existing configured V2 coverage targets and is not a 100% V3-module coverage claim.

RNG decisions, checkpoint/restore, live scheduler switching, CLI/interchange and cross-language conformance remain separate, unapproved work. RUN-D1 through RUN-D8 have since been approved in the runtime lifecycle owner decision packet. No PR merge has occurred.


### Final CFG/VAL verification — 26 December 2026

- Python CI run `51916655951`: passed, 743 tests, compileall passed; configured V2 coverage targets 100.00% line and 100.00% branch coverage.
- Python Code Quality run `51916655913`: passed (Ruff lint and formatting).
- V3 Affiliation Scenario CI push run `51916501747`: passed, including focused 100% coverage and compile.
- The main Python CI coverage threshold does not include `v3_config.py`; the V3 module is covered by its dedicated tests rather than being represented by the V2 coverage percentage.

The approved CFG/VAL implementation is ready for PR review. The empty scientific parameter catalogue, runtime capability checks beyond scheduler registration, RNG and RUN policy, checkpoint/restore, live scheduler switching, CLI/interchange and cross-language conformance remain explicit boundaries or separate work.


### PR #68 integration verification — 26 December 2026

PR #68 is open for review against `v3.0.3`. All 16 PR-triggered workflows passed on head `f94eda798140b75cbf051504e20a7250915d589f`. The final Python CI run passed 743 tests, compilation and the configured V2 100% line/branch coverage threshold; Python Code Quality passed Ruff lint/format; the comparative benchmark matrix passed on both Ubuntu versions, including the medium stress report on ubuntu-24.04. All focused scheduler, affiliation, evidence, H0, relationship and registry-event checks passed.

The event scheduler source formatting corrections were included and its focused contract workflow passed. The PR remains unmerged pending project-owner review and approval.

### PR #68 merge confirmation — 26 December 2026

GitHub confirms PR #68 was merged by the project owner into `v3.0.3` on 26 December 2026. Merge commit: `28fe558203251bbc9f7cf3f98c9a384a35f8eb6d`. The review branch `v3.0.3-api-contract-review` was deleted after merge, as confirmed by the project owner. This supersedes earlier status statements in this document that described PR #68 as open or awaiting merge. The merge incorporates the approved TIME and CFG/VAL foundations and their recorded verification; it does not approve the separately deferred RNG, RUN, checkpoint/restore, live scheduler-switching, CLI/interchange or cross-language contracts.

## RUN-01 lifecycle owner decisions approved — 26 December 2026

The project owner explicitly accepted all eight recommendations in [V3.0.3 Runtime Lifecycle — Owner Decision Document 001](V3_0_3_RUNTIME_LIFECYCLE_OWNER_DECISION_001.md). RUN-D1 through RUN-D8 are approved without amendment, and implementation is authorised within that packet's scope and exclusions.

The approved contract defines the six-state lifecycle, distinct creation/start/advance operations, immutable detached snapshots, per-run reject-while-busy concurrency, adapter cleanup, terminal failure semantics, completion-versus-quiescence outcomes, and synchronous explicit advancement. This does not approve RNG algorithm/seed policy, checkpoint/restore, live scheduler switching, state editing, CLI/interchange or cross-language conformance.


## PR #69 merge confirmation — 26 December 2026

GitHub confirms PR #69 was merged by the project owner into `v3.0.3` on 26 December 2026. Merge commit: `18c79f878b86573051dede939675ab2faacca772`. The development branch `v3.0.3-runtime-lifecycle-decision` was deleted after merge, as confirmed by the project owner. This supersedes earlier statements in this document that no PR merge had occurred. RUN-D1 through RUN-D8 remain approved and their five-adapter lifecycle implementation is integrated. This merge does not approve RNG policy, full checkpoint/restore, live scheduler switching, state editing, CLI/interchange or cross-language conformance.

## RNG-01 owner-decision packet prepared — 26 December 2026

A dedicated proposal is available at [V3 RNG-01 — Run-Owned Deterministic Random Streams: Owner Decision Packet 001](V3_RNG_01_OWNER_DECISION_PACKET_001.md), on branch `v3.0.3-rng-01-owner-decision` from the verified `v3.0.3` merge baseline. It compares Philox4x64-10, Philox4x32-10, Threefry and PCG64DXSM, and recommends owner decisions RNG-D1 through RNG-D5. All five decisions remain proposed and unapproved. The packet does not authorise implementation or alter V2. RNG remains the next foundational contract; checkpoint/restore and live scheduler switching remain deferred.


## RNG-01 owner approval and initial implementation status — 26 December 2026

The project owner explicitly accepted all five recommendations in [V3 RNG-01 — Run-Owned Deterministic Random Streams: Owner Decision Packet 001](V3_RNG_01_OWNER_DECISION_PACKET_001.md), without amendment. RNG-D1 through RNG-D5 are approved and implementation is authorised within that packet's scope.

The approved normative generator is Philox4x64-10 with a 128-bit per-run root seed and derivation schema `v1`. Stable named streams use canonical semantic labels and explicit unsigned 64-bit index paths; stream identity excludes scheduler and worker ordering. Caller-supplied seeds are mandatory by default; OS entropy is permitted only through explicit selection and must be recorded before the first draw. Immutable versioned RNG snapshots and language-neutral exact vectors are required. These decisions do not approve full simulation checkpoint/restore or live scheduler switching.

The first pure-Python implementation slice is present in `implementations/python/src/run_rng.py`, with focused tests and versioned vectors in `implementations/python/tests/test_run_rng.py` and `implementations/python/tests/fixtures/v3_rng_vectors_v1.json`. GitHub Actions verification is pending. Runtime/model injection, run-manifest integration and performance benchmarking remain subsequent implementation tasks. V2 source and behaviour remain unchanged.


### RNG-01 verification checkpoint — 26 December 2026

Latest RNG implementation/test head: `1371c87239ff6c7ca2769cbc09b97eadcb973e05`. Ruff run `51949611746` passed. Python CI run `51949611773` was still in progress at this checkpoint. The preceding head `d645911bbf7ff80a2084e0b6d32326edc13fe157` passed Python CI run `51949476021` with 814 tests, compileall and 100.00% line/branch coverage for the configured V2 targets only. The latest pending run includes an additional duplicate-JSON-key rejection test. Do not claim the latest head verified until that run concludes.


### RNG-01 first-slice verification — 26 December 2026

The implementation/test commit `1371c87239ff6c7ca2769cbc09b97eadcb973e05` passed Python CI run `51949611773` (815 tests, compileall, artifact upload) and Python Code Quality run `51949611746` (Ruff lint/format). Workflow coverage was 100.00% line/branch for configured V2 targets only; this is not RNG-module coverage. The latest branch head after documentation-only commits is `ed83fe0d38da626a2f3eb3ae7a9a35f604498d78`; no source/test changed after the verified code commit. Runtime/model injection and run-manifest integration remain outstanding.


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



### Next foundational contract — checkpoint and restore proposal (26 December 2026)

After RNG-01 merged in PR #70, the next recommended foundational task is full simulation checkpoint/restore. The owner-decision packet is `V3_CHECKPOINT_RESTORE_OWNER_DECISION_PACKET_001.md` on branch `v3.0.3-checkpoint-restore-contract`.

The proposal distinguishes a detached runtime `RunSnapshot` from a resumable checkpoint and builds on the existing run-owned RNG snapshot. It requires complete model, scheduler, RNG and provenance continuation state, explicit versioned codecs, safe-point capture, fail-closed validation and atomic persistence. It does not assume any scheduler currently supports export/import: all five current registrations report those capabilities as false. The SimPy-style prototype's arbitrary generator frames require an explicit serialisable process-state design rather than Python frame serialisation.

**Status:** proposed for owner decision; no checkpoint/restore implementation has been changed or authorised. Cross-scheduler migration and live scheduler switching remain separate contracts.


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
