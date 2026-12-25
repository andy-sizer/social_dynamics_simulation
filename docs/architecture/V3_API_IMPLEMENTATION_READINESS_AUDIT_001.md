# V3 API Implementation-Readiness Audit 001

**Status:** Review findings and owner-decision proposals; not approved.
**Baseline:** V3.0.2 released (owner-reported); review branch `v3.0.3-api-contract-review`.
**Scope:** Static comparison of selected existing contracts, Python source and tests. No runtime execution is claimed.

## 1. Executive result

The existing API contracts provide useful boundaries, but none of the reviewed families should yet be treated as a universally stable V3 public API. The most important remaining work is contract reconciliation, not adding behaviour.

| Area | Current assessment | Gate before implementation/promotion |
|---|---|---|
| Group/party registry API-01 | Conditional; source largely follows draft | Resolve chronology ownership, tick semantics, validation gaps and demographic integration boundary |
| Affiliation experiment API-02 | Conditional experimental API | Preserve observed-vs-missing denominator; add property/integration tests and explicit experimental status |
| Interaction evidence API-05 | Conditional measurement API | Keep binary tick-window unit; do not reinterpret counts as event frequencies |
| Observation measurement API-07 | Conditional provenance API | Resolve sampling-window comparison policy and test duplicate/overlap cases |
| Relationship episodes API-06 | Conditional assertion ledger | Align episode identity, chronology and evidence provenance with shared event envelope |
| Collective-action H0 | Conceptual boundary accepted; exact API provisional | Finalise status/boundary/error aggregation decisions and prove immutable constructor boundary |
| Shared input validation | Existing V2-oriented helper, not a general V3 contract | Split versioned configuration schemas and establish validation entry points |
| Scheduler runtime | Incomplete runtime API | Define lifecycle, safe-point execution, immutable inspection, operation serialization and failure cleanup |

## 2. Source-to-contract findings

### 2.1 Group and party registry

The source module is `implementations/python/src/social_groups.py`; the contract is `docs/api-contracts/V3_GROUP_REGISTRY_API_CONTRACT_001.md`.

Confirmed alignment:
- Frozen record dataclasses and tuple snapshots.
- Explicit group and party membership episodes are separate.
- Half-open membership queries use start-inclusive/end-exclusive logic.
- Membership identifiers are registry-local monotonic counters.
- Failed validation generally precedes mutation; successful transitions append registry events.

Material contract issue:
- `GroupRegistry._check_event_tick` enforces non-decreasing ticks across the single registry-wide event list. The cross-domain event review proposes producer-local chronology and rejects arbitrary total ordering across producers. These are different models. Decide whether this registry is one producer stream (then document its stream identity and local monotonicity) or whether the registry must permit independently ordered producer streams. Do not silently remove chronology checks without replacing their intended invariant.

Additional gaps:
- `add_individual` is setup registration with no tick/event; this remains unsuitable as a demographic birth/entry event.
- Optional `reason` and `activity` values are not consistently validated as optional text.
- `create_party` records activity in the event's `reason` field, conflating generic event metadata.
- `dissolve_group` and `close_party` rely on membership intervals and active records but cross-ledger demographic effects are deliberately absent.
- The current registry has no run ID or producer-stream ID; local membership IDs cannot be treated as globally unique.

**Proposed contract amendment:** Keep registry-local sequence numbers, add an explicit registry/producer-stream identity supplied by the run coordinator when integrated, and map registry events to the shared envelope at the adapter boundary. Preserve the registry's own event ordering only within that stream. Add field-specific optional-text validation. Do not introduce death, migration, household transfer or automatic group closure here without a separate demographic integration contract.

### 2.2 Affiliation experiment API-02

The draft cleanly separates encounter opportunities, observations, missingness and policy assessment. The critical denominator rule is correct: association rate is calculated over explicit observations, while coverage is observations/opportunities; no observations means undefined rate, not zero.

**Proposed contract status:** Retain as experimental screening infrastructure only. H1 remains an unvalidated hypothesis; the API must not mutate group membership or be described as a group-formation model.

Required follow-up:
- Property tests for dyad canonicalisation, duplicate opportunity/observation rejection, missing-vs-negative semantics and deterministic summaries.
- Explicitly document whether the same dyad may have repeated observations across different ticks (current design: yes).
- Keep minimum-opportunities semantics tied to observed opportunities, as currently specified.
- Do not add confidence, decay, effort correction or probabilistic interpretation without a separate scientific/measurement design.

### 2.3 Interaction API-05 and observation API-07

The two contracts correctly avoid silently merging independent observer reports into binary interaction codes.

API-05 is a binary presence code per dyad/tick/type/direction. A count is a count of positive tick-level codes, not repeated behavioural acts. This is a strong and necessary measurement boundary.

API-07 preserves observer, method, protocol, interval, effort and uncertainty metadata. It does not calculate rates or reliability coefficients. Its comparison key is intentionally restrictive.

**Open contract decision:** Exact interval matching is conservative but may discard legitimate partially overlapping observations. Keep exact matching as the current default unless an explicit overlap/aggregation method is approved. If a future analysis pools overlapping windows, it must define exposure, overlap correction, independence and missingness rather than simply broadening the comparison key.

Required follow-up:
- API-05 tests for complete-empty vs partial-empty vs no-window, directionality, multiple types and duplicate same-type code.
- API-07 tests for repeated observer reports, different protocols/methods, interval boundaries, effort-unit mismatch, uncertainty bounds and unknown reports.
- A cross-module test must verify that API-07 reports do not automatically create API-05 interaction events.

### 2.4 Relationship API-06

The contract appropriately treats relationships as externally supplied, evidence-referenced assertions, not inferred from interactions or group co-presence. Directionality is explicit and identity may differ by directedness/type.

**Required reconciliation:** The relationship ledger's own event sequence and chronology must be mapped into the shared producer-stream event envelope. Its evidence reference must remain a provenance pointer, not be interpreted as a verified source. The adapter must reject references to missing episodes and preserve the episode's explicit directedness; it must not infer directedness from event labels.

Add property tests for canonical undirected identity, directed reverse-pair distinction, sequential non-overlapping episodes, half-open boundaries and atomic failure.

### 2.5 Collective-action H0

The source and draft maintain the important H0 boundary: caller-supplied descriptive records, no endogenous interest formation, mobilisation, participation, coordination, fulfilment or resource mutation.

The contract still correctly labels exact fields and semantics provisional. Before promotion, decide:
1. Controlled status vocabularies versus opaque non-empty labels, per record family.
2. Whether episode-boundary events are allowed at the exclusive end tick (the current source checks appear inclusive at the end for event/outcome/distribution membership in the episode interval, which conflicts with a half-open interval unless explicitly treated as terminal boundary records).
3. Whether validation returns all errors or fails on the first error.
4. Whether zero-duration intervals remain invalid for every interval-bearing record.
5. Whether direct ledger construction always validates, detaches and canonicalises input.

**Important boundary issue:** If an event at `end_tick` is intended to represent termination, define it as a terminal boundary event with an explicit exception. Otherwise apply half-open interval containment consistently (`start <= t < end`). Do not leave this implicit.

Keep H0 deterministic and descriptive. Do not make it a behavioural engine or a source of automatic registry mutations.

## 3. Shared input/configuration validation

The current `implementations/python/src/input_validation.py` is specifically coupled to a V2 `Config` schema: it hard-codes an exact set of V2 field names and validates population/resource/demographic parameters. This is useful as a strict V2 guard, but it is not a version-neutral validator and must not be silently reused as the V3 configuration contract.

**Proposal:**
- Preserve the existing V2 validation behaviour unchanged.
- Introduce separately named V3 schema validators (and explicit schema/version identifiers) rather than expanding one exact-field list to cover both model generations.
- Validate raw external input before constructing domain state; then validate cross-field constraints on the typed config.
- Return field-path-specific errors with stable error codes; choose aggregate versus fail-fast semantics once and apply consistently.
- Reject booleans where numeric values are expected; reject NaN/infinity; define integer/float coercion explicitly.
- Freeze or defensively copy nested configuration values, not only the outer mapping.
- Keep scheduler-specific options separate from scientific/model parameters.
- Add tests for unknown/missing keys, nested mutation after validation, version mismatch, non-finite values, bool-as-int, cross-field constraints and no partial construction.

Candidate public surface (proposal only):
- `parse_config(raw: Mapping[str, object], *, schema_version: str) -> ConfigValidationResult`
- `validate_v2_config(config) -> None` (existing compatibility boundary)
- `validate_v3_config(config) -> None`
- `validate_run_config(model_config, execution_config) -> None`

The exact return/error shape is an owner decision. This proposal does not authorise V2 changes.

## 4. Scheduler runtime contract implications

Static source review confirms:
- `RunConfig` selects a scheduler at run creation and the registry resolves the configured default.
- Each run receives a separately constructed backend.
- The backend protocol currently requires only `initialize` and `advance_to`.
- `get_run` returns the live mutable `SimulationRun`; `active_runs` returns a tuple containing those same live objects.
- `RunConfig.options` is only shallowly protected by `MappingProxyType(dict(...))`; nested values may remain mutable.
- Backend initialization occurs before the run is registered; cleanup after partial initialization is unspecified.
- Run IDs use `uuid4`; this is an operational identifier and must not be confused with model RNG or deterministic event identity.
- No runtime execution method or lifecycle/pause/resume/stop/checkpoint/switch contract is currently implemented in this module.

**Proposal:** Adopt the scheduler-runtime review's separated authoritative model state, execution state and operational state. Public inspection must return immutable snapshots, never backend/state object references. Define per-run operation serialization and safe-point semantics before implementing active-run controls. Backend construction/initialization failure must leave no registered run and must invoke a documented cleanup hook where available. Preserve the requirement that all five schedulers remain selectable alternatives; no benchmark winner is selected.

Live switching remains a required architectural capability, but no pair is declared safe until export/import, pending-event/process continuation, RNG state, same-time ordering, deterministic future-trace equivalence and rollback are tested for that directed pair.

## 5. Consolidated implementation tasks

| ID | Task | Acceptance evidence |
|---|---|---|
| API-REV-T01 | Reconcile registry chronology and producer identity | Approved contract amendment; tests for per-stream order and cross-stream independence |
| API-REV-T02 | Validate optional registry metadata consistently | Unit/property tests; no state/event mutation on rejection |
| API-REV-T03 | Complete API-02 property/integration tests | Missing-vs-negative, canonical dyads, policy determinism; H1 remains experimental |
| API-REV-T04 | Complete API-05/API-07 measurement test matrix | Window completeness, observer provenance, overlap policy and no implicit conversion |
| API-REV-T05 | Align API-06 with common event envelope | Directedness and evidence-reference integrity tests |
| API-REV-T06 | Resolve H0 time-boundary and validation policy | Explicit status/interval/error decisions; immutable constructor tests |
| API-REV-T07 | Split V2 and V3 configuration validation | V2 regression suite unchanged; V3 schema and version tests |
| API-REV-T08 | Define immutable/deep-frozen run configuration | Nested mutation tests and serialisation contract |
| API-REV-T09 | Define scheduler lifecycle/inspection/concurrency API | Contract tests for all lifecycle states, safe points and isolation |
| API-REV-T10 | Define backend failure cleanup and run identity metadata | Fault-injection tests; run ID separated from RNG/event IDs |
| API-REV-T11 | Define checkpoint and restore data schema | Versioned round-trip, integrity and deterministic continuation tests |
| API-REV-T12 | Define directed scheduler transfer matrix | All 20 directed non-self pairs classified; only verified pairs enabled |

## 6. Review limitations and next work

This is a static source/contract review, not a test run. The current execution environment's lack of network access and missing optional test packages mean no claim is made that pytest, Hypothesis, Ruff or CI passed. The next review tranche should inspect the remaining public modules and workflows: scheduler factory and each adapter, event catalogue/log adapters, diagnostics, experiment/benchmark harnesses, CLI/user controls, RNG ownership, and cross-language conformance.

## 7. Approval record

No proposal in this document is approved by publication. Owner approval must be explicit and scoped to the relevant contract sections. Implementation remains blocked on those decisions. V2 remains frozen and unchanged.
