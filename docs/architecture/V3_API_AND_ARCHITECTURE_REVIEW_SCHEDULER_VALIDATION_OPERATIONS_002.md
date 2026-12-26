# V3 API and Architecture Review — Scheduler, Validation, CI, Benchmark and Operations 002

**Status:** Review proposal; not approved for implementation.
**Review branch:** `v3.0.3-api-contract-review`
**Baseline:** V3.0.2, reported released by the project owner.
**Scope:** Static review of the Python implementation, tests, benchmark harnesses and GitHub Actions workflows. No runtime execution was performed in this review pass.

## 1. Executive findings

This pass reviewed the scheduler runtime and all five adapters, the shared input validator, registry event adapters, H0 data layer, scheduler experiment/trace schema, sensitivity runner boundary, benchmark harness and CI workflows.

The most consequential issue is not an individual Python defect: **the current GitHub Actions branch filters do not consistently target the active V3.0.3 integration/review branches.** Several important checks target V3.0.1/V3.0.2 or historical task branches only. A green historical workflow therefore cannot be assumed to validate the current V3.0.3 review branch or a future V3.0.3 PR.

Other major findings:
- The scheduler backend protocol is too small to support lifecycle control, safe inspection, checkpoint/restore or live switching.
- The five adapters do not yet share a common horizon/boundary contract. Fixed-step uses integer ticks and completes half-open intervals; event/process/hybrid adapters expose inclusive horizons.
- All five registrations currently declare state export/import unsupported. The current capability booleans are not sufficient to describe directed transfer compatibility.
- Run objects and nested options/state are not deeply immutable or safely encapsulated. Public getters return live mutable run objects.
- Input validation is currently coupled to the V2 `Config` field set. It must not silently become the V3 configuration validator.
- Registry event adapters are pure transformations, not an event store or durable log. Their producer-local identity is good, but no coordinator, idempotent append, sink durability or cross-stream query-order contract exists.
- H0 remains an explicit-input descriptive ledger. It must not become an endogenous social mechanism by convenience.
- The benchmark harness correctly documents important comparability limitations, but the CI trigger gaps and artifact/provenance contract need attention.
- Development dependencies pin Ruff but do not include Hypothesis; Hypothesis appears in a focused workflow only. The project-wide test/dependency contract needs to say which jobs own property-based tests.

## 2. Review method and evidence limits

Files inspected include:
- `scheduler_runtime.py`, `scheduler_adapters.py`, the five scheduler adapter modules, and scheduler runtime tests;
- `input_validation.py`, `registry_event_adapters.py`, `collective_action_h0.py`, and corresponding tests;
- `scheduler_experiment.py`, scheduler benchmark scripts/tests, `sensitivity_runner.py`;
- `python-ci.yml`, `python-quality.yml`, common scheduler harness, comparative benchmark, registry-event and H0 workflows.

This is static source/configuration review. It does not claim tests passed, workflows ran, performance was measured, or any runtime property was experimentally established.

## 3. Scheduler runtime API contract proposal

### 3.1 Current implementation state

The current runtime provides:
- `RunConfig(scheduler_id, options)`;
- `SchedulerBackend.initialize(state)` and `advance_to(horizon)`;
- registry registration, default selection and backend construction;
- `SchedulerRuntime.create_run`, `get_run`, and `active_runs`.

The registry creates a separate backend per run. Scheduler selection at creation is already supported. The returned `SimulationRun` exposes its scheduler and state directly; `get_run` and `active_runs` return the same mutable objects held by the runtime. `RunConfig` wraps a shallow copy of options in a mapping proxy, but nested values remain mutable. Backend initialization occurs before the run is inserted; if initialization partially allocates resources and then raises, no cleanup protocol exists. The `SchedulerRegistration` dataclass also relies on annotations rather than normalising/validating all runtime values: a mutable set/list can be supplied for `capabilities` and remain mutable despite the declared `frozenset` type; the two transfer flags are not explicitly type-checked. Consequently the registry's supposedly descriptive registration metadata can be mutated or malformed after registration. The runtime does not validate that a configured default ID is registered at registry construction, nor does it expose a registration schema/version.

### 3.2 Proposed public interface

Keep the runtime facade scheduler-neutral. Proposed signatures (names are proposals, not existing methods):

```python
start_run(config: RunConfig, initial_state: ModelState) -> RunHandle
get_run_status(run_id: RunId) -> RunStatus
list_runs(filter: RunFilter | None = None) -> tuple[RunSummary, ...]
inspect_run(run_id: RunId) -> RunSnapshot
advance_run(run_id: RunId, target_time: ModelTime) -> RunSnapshot
pause_run(run_id: RunId) -> RunSnapshot
resume_run(run_id: RunId) -> RunSnapshot
stop_run(run_id: RunId, *, reason: str | None = None) -> RunSnapshot
restart_run(run_id: RunId, *, from_checkpoint: CheckpointId | None = None) -> RunHandle
checkpoint_run(run_id: RunId, *, label: str | None = None) -> CheckpointArtifact
restore_run(artifact: CheckpointArtifact, *, scheduler_id: str | None = None) -> RunHandle
apply_state_change(run_id: RunId, command: StateChangeCommand) -> StateChangeReceipt
switch_scheduler(run_id: RunId, target_scheduler_id: str) -> SchedulerSwitchReceipt
```

The backend protocol should grow through capability-specific subprotocols rather than forcing every adapter to implement unsupported features:
- `SchedulerBackend`: initialize, advance, current-time/status snapshot, close/abort;
- `PausableBackend`: pause/resume if native execution requires it;
- `CheckpointableBackend`: export/import versioned portable scheduler continuation state;
- `TransferSource` and `TransferTarget`: export/import a declared transfer representation;
- `InspectableBackend`: immutable diagnostics only.

A capability must be backed by a tested operation, not a descriptive flag alone.

### 3.3 Required invariants

1. The runtime owns run identity, lifecycle, authoritative model state and operation serialization.
2. A run is bound to one backend instance at a time.
3. No public inspection call returns a mutable backend, model state, queue or run object.
4. Each run's mutating operations are serialized. Concurrent reads return immutable snapshots.
5. A failed start leaves no registered run and closes/aborts any partially initialized backend.
6. A failed advance moves the run to a defined failed/paused state and records the failure; partial model mutation semantics must be explicit.
7. Model time is monotonic. A requested target earlier than current time is rejected.
8. A run operation has an operation ID and auditable start/end/result.
9. Run IDs are unique within the runtime; reproducibility must not depend on UUID values.
10. The default scheduler is a user-selectable configuration policy, not a benchmark winner. All five schedulers remain supported alternatives.

### 3.4 Lifecycle proposal

States: `CREATED`, `RUNNING`, `PAUSED`, `STOPPED`, `COMPLETED`, `FAILED`.

Allowed transitions:
- CREATED → RUNNING or FAILED;
- RUNNING → PAUSED, STOPPED, COMPLETED or FAILED;
- PAUSED → RUNNING, STOPPED or FAILED;
- STOPPED → restart only through an explicit restart operation;
- COMPLETED and FAILED are terminal unless an explicit restore/restart creates a new run.

Clarify whether `advance_run` automatically changes PAUSED to RUNNING (recommend no: require resume first). Define idempotency for repeated pause/stop calls and errors for invalid transitions.

### 3.5 Horizon/time contract

The adapters currently differ:
- fixed-step accepts integer horizons and runs the number of steps to the requested tick boundary; its documented interval semantics are half-open `[start, end)`;
- MASON-style event, SimPy-style process, Mesa hybrid and engine hybrid expose native `run_until`/environment semantics described as inclusive horizons;
- EngineHybrid recurring callbacks use interval-end semantics while other scheduler proxies include interval-start semantics (also documented in benchmark report generation).

Proposed neutral contract: model time is an exact, non-negative integer tick in the initial common runtime contract. The runtime target is a **boundary**; advancing from boundary t to boundary T executes model work in the explicitly specified interval policy and leaves the clock at T. Events at T must follow one uniform rule. Before permitting fractional time, define a common representation (e.g. rational/integer sub-ticks) and precision/rounding policy. Do not silently coerce floats or mix integer and float clocks.

The owner must decide whether the common semantic interval is `[t,T)` or `(t,T]`; do not derive the answer from native APIs. My proposal is `[t,T)` for interval-based model updates, with discrete events exactly at T processed only by the next advance, but this requires an explicit decision because existing event runners may process the endpoint.

### 3.6 Error and cleanup contract

Define typed errors: unknown run, invalid lifecycle transition, invalid target time, unsupported capability, backend initialization failure, backend advance failure, checkpoint incompatibility, transfer incompatibility, transfer validation failure, rollback failure, and concurrent-operation conflict.

Backend lifecycle should include `close()` and `abort(cause)`. Cleanup must be idempotent. If cleanup itself fails, preserve both primary and cleanup errors in the run diagnostic record. Never report a successful scheduler switch if source state was not preserved.

### 3.7 Associated tasks

- SCH-RUN-01: approve lifecycle and operation semantics.
- SCH-RUN-02: add immutable run handle/snapshot and remove mutable-object leakage.
- SCH-RUN-03: add per-run operation serialization and concurrent access tests.
- SCH-RUN-04: define common time/horizon and endpoint semantics.
- SCH-RUN-05: define backend close/abort and partial-initialization cleanup.
- SCH-RUN-06: define state-change command validation, safe points and audit receipts.
- SCH-RUN-07: implement runtime facade only after contract approval.

## 4. Common adapter contract and five scheduler review

### 4.1 Current state

The five adapters share only `initialize(state)` and `advance_to(horizon)`. They expose different diagnostic properties and native configuration options. Current adapter registration metadata reports state export/import as false for all five. Adapter factories and providers are Python callables and are not yet represented by a stable serializable configuration schema.

The adapters are:
- `fixed_step`: process provider returns processes; integer tick horizons;
- `mason_event`: event provider populates an event queue; inclusive native horizon;
- `simpy_process`: generator-process environment; suspended generator continuations are runtime objects;
- `mesa_hybrid_abm`: recurring staged processes and irregular events; configurable step size;
- `engine_hybrid`: positive-duration advancement plus discrete events; configurable integration step.

### 4.2 Proposed adapter contract

Every adapter declares:
- stable scheduler ID and adapter schema version;
- supported model-time domain and exact endpoint semantics;
- deterministic tie-break policy and event priority support;
- recurring/one-off activity, cancellation, rescheduling, process suspension and sparse-time capabilities;
- failure/exception behavior and whether the native engine is fail-stop;
- diagnostics snapshot fields;
- state export/import format and version, if actually implemented;
- supported operations and explicit unsupported-operation errors.

Adapter initialization must be transactional from the runtime's perspective: provider failure must not publish a half-initialized backend. Providers must not retain or mutate shared state outside their declared model-state interaction contract.

### 4.3 Important capability correction

A pair of booleans `supports_state_export` and `supports_state_import` is inadequate for live transfer. A source can export a format a target cannot interpret. Replace it with explicit format/capability declarations, including source/target versions and conversion semantics. Pairwise compatibility is directional: A→B need not imply B→A.

### 4.4 Live switching proposal

The product requirement remains that a user can switch scheduler during an active run. Do not promise universal switching before evidence exists. Define a safe-point protocol:
1. stop dispatch at a model-consistent boundary;
2. freeze operation ingress for that run;
3. capture authoritative model state, model clock, RNG state and scheduler continuation;
4. translate only through a declared versioned transfer format;
5. initialize target in isolation;
6. validate model-state hash, pending event/process semantics and next-observable-trace equivalence;
7. atomically publish target backend;
8. close source only after commit;
9. on any failure, discard target and resume source unchanged.

A SimPy-like generator suspended frame cannot be assumed portable or serializable. A transfer representation must reconstruct logical process state from explicit model data, or the relevant pair must report unsupported. Never use arbitrary pickle of live generator/runtime objects as a portable checkpoint format.

Test all 20 directed non-self pairs across the five schedulers. Each pair is classified SUPPORTED, UNSUPPORTED or NOT_ASSESSED. For supported pairs require deterministic trace equivalence over defined fixtures, RNG continuity, pending-event preservation and injected-failure rollback. This is a compatibility matrix, not a scheduler ranking.

Tasks:
- SCH-ADP-01 common adapter metadata schema;
- SCH-ADP-02 exact time/tie-break semantics for each adapter;
- SCH-ADP-03 provider lifecycle and failure isolation;
- SCH-SW-01 versioned transfer representation;
- SCH-SW-02 20-pair directed compatibility matrix;
- SCH-SW-03 deterministic continuation/rollback tests.

## 5. Shared input and configuration validation

### 5.1 Current state

`input_validation.py` provides side-effect-free integer/number checks and `validate_config`. The latter requires an exact field set corresponding to the V2 `Config` dataclass (population, households, camps, years, resources, demographics, seed, etc.). This strict schema guard is useful for V2, but it is not a V3 schema and should not be repurposed by widening the expected field set in place.

The validator currently returns `None` on success and raises `ValueError`. There is no public structured validation report, schema version, path-qualified issue list or separation between parsing/coercion and validation.

### 5.2 Proposed API

Keep V2 validator unchanged and frozen. Introduce versioned validators:
```python
validate_v2_config(config: V2Config) -> None
validate_v3_config(config: V3RunConfig) -> ValidationReport
validate_external_input(value: object, schema: InputSchema) -> ValidationReport
```

`ValidationReport` should be immutable and contain schema ID/version, success flag and ordered issues. Each issue contains path, stable error code, message, severity and optional offending value summary (never secret/raw sensitive payload). Parsing/coercion is a separate explicit operation; validation must not silently change values.

Validation phases:
1. shape/type validation;
2. field constraints;
3. cross-field constraints;
4. cross-reference integrity;
5. semantic/model preconditions;
6. scheduler-specific options validation after scheduler selection but before backend construction.

Unknown keys should be rejected by default unless a schema explicitly declares extension fields. Configuration data must be validated before model construction or random-number consumption.

Tasks:
- CFG-01 preserve V2 schema validator unchanged and add regression test;
- CFG-02 define V3 config schema and versioning;
- CFG-03 define structured error/report model;
- CFG-04 validate all program inputs and configuration files at boundary;
- CFG-05 add malformed, boundary, cross-field and property-based tests;
- CFG-06 verify invalid configuration consumes no RNG and creates no run.

## 6. RNG and reproducibility contract

### 6.1 Current evidence

The V2 sensitivity runner derives per-run seeds deterministically as `base_seed + run_index * 7919`. This is a V2-specific design and should remain unchanged within the frozen V2 boundary. The V3 runtime does not yet own a declared RNG service or include RNG state in run snapshots/checkpoints.

### 6.2 Proposal

Define a versioned RNG service owned by each run:
- explicit algorithm identifier and algorithm version;
- root seed supplied by user/config;
- named child streams derived deterministically from stable labels and indices (not process order, UUID, wall clock or Python hash randomisation);
- independent streams for demographic, resource, interaction, disease, warfare, migration and experimental mechanisms where relevant;
- state snapshot/restore with schema version;
- recorded seed provenance and stream derivation manifest.

No module should instantiate an unseeded global RNG. Every stochastic API accepts an injected stream or deterministic context. Scheduler switching must preserve RNG stream identity/state exactly. Parallel execution must not make random draws depend on worker scheduling.

Tasks:
- RNG-01 inventory all random sources in V3 modules/prototypes;
- RNG-02 approve algorithm and stream derivation scheme;
- RNG-03 add deterministic RNG context and injection;
- RNG-04 checkpoint/restore RNG state;
- RNG-05 test same-seed repeatability, independent streams, reordered scheduling and cross-language vectors.

## 7. Checkpoint, restore and recovery contract

### 7.1 Proposal

Checkpoint is a portable data artifact, not a dump of arbitrary Python object graphs. Required envelope:
- artifact schema ID/version;
- model schema/version and model-state payload;
- model clock and time-unit policy;
- RNG algorithm/version and all stream states;
- scheduler ID, adapter schema/version and optional logical continuation state;
- event/process continuation manifest with stable IDs and ordering keys;
- run/config provenance and source revision;
- integrity digest and creation metadata.

API:
```python
export_checkpoint(run_id: RunId) -> CheckpointArtifact
validate_checkpoint(artifact: CheckpointArtifact) -> ValidationReport
restore_checkpoint(artifact: CheckpointArtifact, scheduler_id: str | None = None) -> RunHandle
```

Restore must reject unknown schema versions, mismatched model versions without a declared migration, corrupt hashes and unsupported scheduler continuation. A checkpoint that restores model state but not scheduler continuation must be explicitly labelled model-only and must not claim exact continuation.

Tasks:
- CKPT-01 define artifact schema;
- CKPT-02 define exact vs model-only checkpoint classes;
- CKPT-03 implement validation and integrity;
- CKPT-04 implement model-state restore;
- CKPT-05 add scheduler continuation only where supported;
- CKPT-06 test deterministic future-trace equality and corruption/recovery.

## 8. Event catalogue, registry adapters and event-log service

### 8.1 Current state

`registry_event_adapters.py` maps group/party and relationship registry records into immutable event records. It preserves producer-local sequence and creates composite IDs `(run_id, producer_stream_id, sequence)`. Relationship direction is resolved from the matching episode snapshot. The adapters are pure; they do not mutate registries, persist records, allocate producer stream IDs, establish a cross-stream order or guarantee durable delivery.

### 8.2 Contract proposal

Keep the adapter pure and separate from the event service. Define:
```python
validate_event_record(record: EventRecord, catalogue: EventCatalogue) -> ValidationReport
append_event(record: EventRecord, *, idempotency_key: EventId) -> AppendReceipt
query_events(query: EventQuery, *, ordering: OrderingPolicy) -> EventPage
```

Event envelope fields:
- event ID: run + producer stream + producer sequence;
- event type ID and schema version;
- record class (state change, observation, measurement, diagnostic, experimental input);
- provenance kind and source reference;
- simulation time and unit;
- producer-local sequence;
- typed entity references;
- optional causal references;
- immutable payload.

Ordering:
- producer sequence is authoritative only within its producer stream;
- do not invent a global sequence or infer cross-producer causal order from equal timestamps;
- query ordering must explicitly select producer-local order, simulation-time display order with deterministic tie-break, or causal order where explicit causal links exist;
- equal simulation timestamps across independent streams are concurrent/undetermined absent causal evidence.

Durability:
- in-memory append and durable append are different guarantees;
- exactly-once delivery must not be claimed without durable idempotency/outbox semantics;
- source registry mutation and external sink write cannot be described as one atomic transaction unless a transactional boundary is implemented;
- define buffering, flush, close, crash recovery, duplicate handling and partial failure.

The prior V3.0.2 event-log scope/adapter approvals must be reconciled with this service proposal before implementation; this review does not supersede those owner decisions.

Tasks:
- EVT-01 inventory all event producers and event types;
- EVT-02 approve envelope/catalogue and schema evolution policy;
- EVT-03 allocate stable producer stream IDs per run;
- EVT-04 define append idempotency and durability class;
- EVT-05 define query ordering/pagination and filters;
- EVT-06 define failure/flush/close lifecycle and tests;
- EVT-07 integrate existing adapters without adding inferred events.

## 9. H0 collective-action boundary

The module docstring and data model explicitly define H0 as deterministic, explicit-input data: it stores and describes supplied records and does not infer interests, group formation, participation, coordination, contributions or outcomes, nor mutate simulation registries. The contract must preserve this.

Proposed public surface should remain pure construction/validation/summary/query over immutable scenario records. Do not introduce implicit actor/group inference, commitment fulfilment, unit conversion, missing-as-zero, or endogenous collective-action dynamics in H0.

Remaining decisions to resolve in the H0 contract:
- status vocabularies: opaque non-empty labels versus versioned enums per field;
- temporal intervals: whether start/end intervals are half-open and whether zero-duration records are legal;
- whether cross-record referential errors are fail-fast or aggregated in a report;
- whether unknown/unrecorded outcomes remain distinct from negative outcomes;
- whether commitment, contribution and distribution units can be compared (recommend only with an explicit conversion registry and declared dimensions).

Tasks:
- H0-API-01 approve status vocabulary and extension policy;
- H0-API-02 approve interval boundary and duration policy;
- H0-API-03 define validation report/error aggregation;
- H0-API-04 add boundary/property tests;
- H0-API-05 maintain strict explicit-input/no-inference regression tests.

## 10. Diagnostics, observability and provenance

### 10.1 Proposal

Separate scientific output from operational telemetry. Operational diagnostics must not alter model state, random draws, scheduler decisions or model time.

Per-run diagnostic snapshot should include:
- run ID, source revision, config schema/version and redacted config fingerprint;
- scheduler ID/adapter version and selected options;
- lifecycle state, model time and operation sequence;
- backend health/failure state;
- pending event/process counts only where the adapter can report them accurately;
- checkpoint and scheduler-switch history;
- error records and cleanup outcomes;
- timing/resource measurements labelled as operational metrics, never model outcomes.

Define structured logging with stable event codes, severity, timestamp domain (wall vs simulation), run ID and correlation/operation ID. Do not use wall-clock timestamps as simulation time. Do not log secrets or full sensitive configuration values.

Tasks:
- OBS-01 diagnostics schema;
- OBS-02 provenance manifest;
- OBS-03 structured logging/event codes;
- OBS-04 per-adapter health/queue diagnostics;
- OBS-05 test that diagnostics are observational and RNG-neutral.

## 11. Experiment, benchmark and result artefact contract

### 11.1 Current state

The scheduler experiment module defines scheduler profiles, scenarios, capabilities and ordered trace records. Comparative/scaling/stress scripts and tests exist. Workflow-generated report text already records important limitations, including proxy workloads rather than integrated social-model runs and different recurring callback boundary semantics. It also explicitly states that no aggregate scheduler ranking, winner or default change is inferred. Preserve that position.

### 11.2 Contract proposal

Separate:
- correctness/conformance tests;
- performance benchmarks;
- scientific experiments;
- sensitivity/factorial studies.

Every run artifact should include:
- experiment/benchmark schema version;
- source commit and dirty-tree status where available;
- exact prototype revisions;
- Python/runtime/OS/CPU metadata;
- config and scenario fingerprints;
- root seed and RNG algorithm/version;
- scheduler and adapter versions;
- warmups, repetitions, sample aggregation method;
- raw measurements and summary statistics;
- failure/omission records;
- comparability qualifications and unsupported cases.

Performance reports must describe each scheduler's performance and workload suitability without an aggregate winner or automatic default change. Do not compare unlike workloads or interval semantics without explicit qualification. Stress-test results from proxy workloads are not scientific-model validation.

Tasks:
- BENCH-01 approve artifact schema/provenance;
- BENCH-02 separate benchmark vs experiment metadata;
- BENCH-03 include all exact prototype revisions and environment;
- BENCH-04 add run-level correctness/conformance evidence;
- BENCH-05 publish raw and summary results with failure records;
- BENCH-06 enforce no-winner/no-default-change interpretation in report templates.

## 12. CI and dependency architecture — high-priority operational defect

### 12.1 Observed trigger mismatch

The active branches are `v3.0.3` and `v3.0.3-api-contract-review`, but several inspected workflow filters target older refs:
- `python-ci.yml` push branches include main, broad historical patterns and V3.0.1/V3.0.2, but not the exact V3.0.3 branches; pull-request target branches omit V3.0.3.
- `python-quality.yml` push/PR branch lists target main and V3.0.1/V3.0.2, not V3.0.3.
- `v3-scheduler-common-harness-ci.yml` PR targets V3.0.1/V3.0.2/main; push targets V3.0.2 and an older task branch.
- `v3-scheduler-comparative-benchmark-ci.yml` PR targets V3.0.2/main; push targets V3.0.2 and an older task branch.
- `v3-registry-event-adapters-ci.yml` PR targets V3.0.1/V3.0.2/main; push targets a historical V3.0.2 task branch.
- `v3-collective-action-h0-ci.yml` targets V3.0.1/main only.
- Some workflow files may have different branch patterns; the complete workflow set requires a systematic trigger audit.

This means CI may not run for a PR into `v3.0.3` unless a separate broad workflow happens to match. That is a release-control gap. A CI badge from V3.0.2 is not evidence that V3.0.3 passes.

### 12.2 Proposed CI contract

Create a shared CI policy:
- core Python test + compile job on every PR into `main` and the active integration branch;
- quality/lint/format job for every changed Python module/test;
- focused module workflows may remain, but their trigger filters must include the active integration branch and use consistent path filters;
- scheduler common harness must check out exact pinned prototype revisions and report them;
- benchmark execution should be scheduled/labelled separately from gating correctness tests where runtime is substantial;
- every required status check must be observable on the intended PR base;
- workflows must not be silently skipped because branch names drift.

Prefer a reusable workflow or a single central path/branch policy to avoid six independent stale lists. Avoid duplicating conflicting allow-lists.

### 12.3 Dependency issue

`requirements-dev.txt` currently pins Ruff but does not include Hypothesis. A focused H0 workflow installs Hypothesis explicitly. Decide whether property-based testing is a project-wide standard or a scoped test dependency. If project-wide, pin it in the development/test dependency set and install it in all relevant CI jobs. If scoped, declare optional test extras per module/workflow and document which properties are covered. The user's Linux environment has no network, so dependencies must be installed in CI or supplied through a reproducible offline wheel/cache strategy; CI must not assume Linux can fetch packages.

### 12.4 Coverage policy conflict

The general Python CI job enforces 100% line and branch coverage while explicitly excluding scheduler experiment/adapter tests and applies coverage to a limited set of modules. Focused V3 workflows use different thresholds (some 100%, H0 85%). This needs a version-scoped policy: frozen V2 coverage requirements must not accidentally become a V3 global gate, and V3 thresholds must be explicit per module/criticality. Report the measured coverage scope, not a single project-wide percentage when exclusions exist.

Tasks:
- CI-01 inventory every workflow's branch/path triggers and required checks;
- CI-02 add V3.0.3 integration and review branch coverage to the shared policy;
- CI-03 ensure PR workflows trigger on PR base branch V3.0.3;
- CI-04 standardise Python version/dependency installation and cache keys;
- CI-05 define Hypothesis dependency scope and pin;
- CI-06 define version/module-specific coverage policy;
- CI-07 test workflow trigger matching from representative paths/branches;
- CI-08 ensure benchmark jobs publish provenance/results without implying scientific validation.

## 13. CLI and user-facing controls

No dedicated CLI entry point was identified in the inspected Python source tree; current run control appears library/test/benchmark oriented. Do not create a user interface by exposing backend classes.

Proposed CLI/API separation:
- CLI parses input and validates schema;
- run service starts a run with explicit scheduler choice or documented default;
- run service supports status/inspect/advance/pause/resume/stop/checkpoint/restore/switch;
- outputs machine-readable JSON and human-readable summaries;
- errors use stable codes and non-zero exit statuses;
- scheduler choice and live-switch commands use scheduler IDs, not Python import paths;
- all five schedulers are presented as alternatives, with capability notes and no winner ranking.

Tasks:
- CLI-01 inventory intended user entry points and supported invocation contexts;
- CLI-02 approve command grammar and config-file schema;
- CLI-03 implement CLI over runtime facade, not directly over adapters;
- CLI-04 add end-to-end CLI tests including invalid config and recovery.

## 14. Cross-language conformance

Python-first/Rust-ready remains the design direction. Public model semantics must not depend on Python-only behavior:
- define canonical JSON/CBOR-like interchange schemas (format choice pending);
- integer IDs/time and stable enum/event IDs;
- deterministic RNG vectors and stream derivation;
- canonical ordering and float serialization/precision rules;
- versioned checkpoint/event/experiment schemas;
- language-neutral conformance fixtures with expected state/trace hashes;
- no pickle, Python object identity, generator frames or Python hash values in interchange formats.

Tasks:
- XLG-01 inventory Python-specific semantics in public APIs;
- XLG-02 approve neutral schema and numeric policy;
- XLG-03 publish deterministic fixtures and hashes;
- XLG-04 run equivalent fixtures in any future Rust implementation.

## 15. Scientific model/API boundary review

The following distinctions are mandatory:
- H0 explicit-input collective-action records are descriptive and non-causal;
- H1 affiliation remains an experimental mechanism, not an established explanation;
- evidence ledgers record observations/claims and do not themselves create social mechanisms;
- event logs record model/registry changes but must not become a hidden source of causal inference;
- disease, warfare, migration, demography and other mechanisms must be independently specified, parameterised and experimentally evaluated; do not imply inequality causes them without a separate hypothesis;
- resource abundance must be studied jointly with predictability, heterogeneity/concentration, monopolizability and mobility, including interactions (not one-factor-at-a-time as the only design);
- diagnostics and benchmark proxies must not be presented as scientific outcomes.

No scientific mechanism should be enabled merely because an API has a place to record it. Each mechanism requires a separate research design, causal assumptions, calibration/validation evidence and owner approval.

## 16. Consolidated task register and proposed dependencies

| ID | Work package | Depends on | Approval gate |
|---|---|---|---|
| SCH-RUN-01..07 | Runtime lifecycle, inspection, serialization, cleanup | Time contract | Runtime API approval |
| SCH-ADP-01..03 | Common adapter contract and per-adapter semantics | Runtime contract | Adapter contract approval |
| SCH-SW-01..03 | Checkpoint/transfer, 20 directed pairs, rollback | RNG + adapter + checkpoint contracts | Separate live-switch approval |
| CFG-01..06 | Versioned V3 validation | V3 config schema | Validation API approval |
| RNG-01..05 | RNG ownership and reproducibility | Model random-source inventory | RNG contract approval |
| CKPT-01..06 | Portable checkpoint/restore | Model schema + RNG + adapter contract | Checkpoint contract approval |
| EVT-01..07 | Catalogue, producer IDs, event service and durability | Existing V3.0.2 event approvals | Event service approval |
| H0-API-01..05 | H0 status, interval and validation refinements | Existing H0 contract | H0 addendum approval |
| OBS-01..05 | Diagnostics and provenance | Runtime lifecycle | Observability contract approval |
| BENCH-01..06 | Benchmark/experiment artifact schema | RNG + environment provenance | Benchmark contract approval |
| CI-01..08 | Workflow branch/dependency/coverage repair | Active branch policy | CI policy approval |
| CLI-01..04 | User controls | Runtime API + config validation | CLI contract approval |
| XLG-01..04 | Cross-language schemas and fixtures | Event/config/checkpoint/RNG contracts | Interchange contract approval |

## 17. Owner decisions required before implementation

1. Common time unit and interval/endpoint policy.
2. Run lifecycle transition/idempotency policy.
3. Whether runtime operations are synchronous only initially or require asynchronous execution.
4. Per-run concurrency model and operation conflict behavior.
5. V3 config schema ownership/versioning and validation report style.
6. RNG algorithm and stream derivation policy.
7. Checkpoint classes: model-only versus exact continuation.
8. Event sink durability target and whether initial release is in-memory only or durable.
9. Event query ordering policy; producer-local chronology remains authoritative.
10. H0 statuses and interval semantics.
11. Hypothesis dependency scope and V3 coverage thresholds.
12. CI required-check policy for V3.0.3.
13. Initial CLI scope and user entry point.
14. Language-neutral serialization format and numeric policy.

## 18. Explicit non-decisions and exclusions

- No scheduler is selected as the winner.
- No benchmark result changes the default scheduler automatically.
- All five schedulers remain supported alternatives.
- Users must be able to choose a scheduler at run start; live switching remains a required architectural capability, but is not yet implemented or proven safe.
- No universal scheduler-pair transfer is assumed.
- V2 source/config/behavior remains frozen; no V2 validator or sensitivity behavior changes are proposed.
- H0 remains explicit-input and descriptive.
- No H1 causal claim is promoted to established fact.
- No event chronology is invented across independent producer streams.
- No source implementation is changed by this review document.

## 19. Readiness assessment

| Area | Review status |
|---|---|
| Scheduler runtime | Proposal detailed; owner decisions required |
| Common adapters | Proposal detailed; endpoint semantics unresolved |
| Live switching | Architecture proposed; no transfer pair assessed as supported |
| V3 input validation | Proposal detailed; V3 schema not yet specified |
| RNG | Proposal detailed; source inventory still required |
| Checkpoint/restore | Proposal detailed; model schema and adapter continuation unresolved |
| Event catalogue/log | Adapter behavior reviewed; durable service contract unresolved |
| H0 | Existing boundary reaffirmed; narrow policy decisions remain |
| Diagnostics/provenance | Proposal detailed |
| Benchmarks | Existing qualifications preserved; artifact schema required |
| CI/dependencies | Trigger mismatch confirmed statically; repair required |
| CLI | Initial contract proposal; actual entry-point inventory remains |
| Cross-language | Proposal detailed; interchange decisions required |

**Overall status: not ready for implementation as one package.** Several work packages can become implementation-ready independently after their listed owner decisions. The highest-priority next step is to approve the shared time/lifecycle/config/RNG foundations and repair CI branch coverage before relying on any V3.0.3 PR checks.


### 12.5 Full workflow branch-filter inventory

A static pass over the workflow directory confirms this is broader than the six examples above:

| Workflow | Observed branch filters | V3.0.3 coverage |
|---|---|---|
| `python-ci.yml` | push includes main, `v3/**`, V3.0.1/V3.0.2 and legacy branches; PR includes main, V3.0.1/V3.0.2, `v3/**` | No exact V3.0.3 match |
| `python-quality.yml` | main, V3.0.1/V3.0.2 and legacy V3.0.2 adapter branch | No |
| `v3-affiliation-experiment-ci.yml` | push `v3/**`, V3.0.1 variants; PR main, V3.0.1, `v3/**` | No |
| `v3-affiliation-scenario-ci.yml` | main | No exact V3.0.3 match |
| `v3-collective-action-h0-ci.yml` | PR V3.0.1/main; push V3.0.1 | No |
| `v3-engine-hybrid-prototype-ci.yml` | PR V3.0.1/V3.0.2/main; push historical V3.0.2 prototype branch | No |
| `v3-fixed-step-abm-prototype-ci.yml` | PR V3.0.1/V3.0.2/main; push historical V3.0.2 prototype branch | No |
| `v3-interaction-evidence-ci.yml` | push `v3/**`, V3.0.1 variants; PR main, V3.0.1, `v3/**` | No exact V3.0.3 match |
| `v3-mason-event-scheduler-prototype-ci.yml` | PR V3.0.1/V3.0.2/main; push historical V3.0.2 prototype branch | No |
| `v3-mesa-hybrid-abm-prototype-ci.yml` | PR V3.0.1/V3.0.2/main; push historical V3.0.2 prototype branch | No |
| `v3-observation-measurement-ci.yml` | push `v3/**`, V3.0.1 variants; PR main, V3.0.1, `v3/**` | No exact V3.0.3 match |
| `v3-python-prototype.yml` | push `v3/**`, V3.0.1 variants; PR main, V3.0.1, `v3/**` | No exact V3.0.3 match |
| `v3-registry-event-adapters-ci.yml` | PR V3.0.1/V3.0.2/main; push historical V3.0.2 task branch | No |
| `v3-relationship-episode-ci.yml` | push `v3/**`, V3.0.1 variants; PR main, V3.0.1, `v3/**` | No exact V3.0.3 match |
| `v3-scheduler-common-harness-ci.yml` | PR V3.0.1/V3.0.2/main; push V3.0.2 and historical harness branch | No |
| `v3-scheduler-comparative-benchmark-ci.yml` | PR V3.0.2/main; push V3.0.2 and historical benchmark branch | No |
| `v2-benchmark.yml`, `v2_0_6-long-horizon-study.yml` | legacy work branches | Not V3 checks |
| `v3-runner-startup-diagnostic.yml` | no simple branch filter in inspected header | Trigger type requires separate inspection |
| `v3-simpy-process-des-prototype.yml` | file fetch returned 404 in this pass | Not assessed; path/content needs re-check |

The glob `v3/**` does not match branch names beginning `v3.0.3`; it is not a substitute for an explicit `v3.0.3` or `v3.0.3-*` filter. The review branch name `v3.0.3-api-contract-review` also needs explicit coverage if its PR/push checks are expected to run.

### 12.6 Branch protection and required checks

GitHub branch metadata reports `protected=false` for `main`, `v3.0.3` and `v3.0.3-api-contract-review`; required status-check contexts are empty and enforcement is off. This is not treated as a blocker or as a request to purchase a higher GitHub plan. It does mean CI is not enforced by GitHub at merge time. The project must therefore retain the agreed owner-controlled PR process: do not open a PR until the applicable checks have actually run and the results, limitations and risks are reviewed; the owner makes the merge decision. Do not treat missing/skipped checks as passing.


## 20. CI branch-filter remediation applied

Following the review finding, branch filters have been generalised in the V3 workflow set and the shared Python CI/quality workflows:
- `v3.*` covers dotted version branch names such as `v3.0.3`, `v3.0.3-api-contract-review` and future V3 patch/minor task branches;
- `v3/**` is retained for the older slash-style V3 namespace;
- `main` remains included for integration.

The V3 workflow files updated in this pass include affiliation experiment/scenario, H0, engine hybrid, fixed-step, interaction evidence, MASON event scheduler, Mesa hybrid, observation measurement, Python prototype, registry event adapters, relationship episodes, runner startup diagnostic, common scheduler harness and comparative benchmark, plus the shared Python CI and Python quality workflows. One separately listed SimPy workflow filename could not be fetched at the expected path and remains unverified; the repository workflow directory should be rechecked before declaring every V3 workflow covered.

**V4 migration reminder:** when the project moves to V4, replace/add the agreed `v4.*` and `v4/**` filters in these workflows and the central CI policy. Retain V3 patterns for as long as V3 maintenance is required. Also review version-specific path filters, test matrices, coverage gates and benchmark workflows at that transition.

These are committed workflow configuration changes, not verified CI execution. GitHub Actions has not been run as part of this static review.


### 20.1 Workflow execution verification

After the branch-filter changes, GitHub Actions reported successful push-triggered runs for 17 workflows on `v3.0.3-api-contract-review`, including Python CI, Python Code Quality, the scheduler prototype/harness/benchmark workflows, H0, registry event adapters, relationship episodes, interaction evidence, observation evidence and affiliation experiment. All 17 returned `completed/success`.

The affiliation-scenario workflow is pull-request-triggered only, so it did not produce a push run in this verification. Its branch filter was updated and read back; it still requires a PR event or manual execution if one is later added. The separately expected SimPy workflow filename could not be fetched from the workflow directory and is not included in the 17-run verification.

These are workflow execution results for the workflow-file commits on the review branch. They do not establish that every future PR path triggers every relevant workflow, nor do they prove that the entire V3 codebase is correct. The workflow runs were caused by changes to the workflow files themselves, and their focused test suites completed successfully.


### Affiliation-scenario push verification — 26 December 2026

The affiliation-scenario workflow now runs on both matching V3 branch pushes and pull requests. Push run 51916501747 completed successfully on the review branch. The workflow retains its focused 100% line/branch coverage check and compile step.
