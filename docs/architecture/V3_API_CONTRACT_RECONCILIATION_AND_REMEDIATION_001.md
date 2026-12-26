# V3 API Contract Reconciliation and Remediation Proposals 001

**Status:** Static review completed for the listed V3 API contract family; remediation proposals are not owner-approved implementation changes.
**Review branch:** `v3.0.3-api-contract-review`
**Baseline:** V3.0.2 (released, as reported by project owner).
**Date:** 26 December 2026

## 1. Purpose and review boundary

This document reconciles the eight existing V3 API contract documents with the current Python source and test-module inventory. It identifies where the contract is useful, where the implementation is narrower or broader than its stated API, and what must be resolved before the contracts can be treated as stable.

Reviewed contracts:
- API-01 group registry;
- API-02 affiliation experiment;
- API-03 synthetic affiliation scenarios;
- API-04 multi-individual group/party schedule;
- API-05 typed interaction evidence;
- API-06 relationship episodes;
- API-07 observation/measurement evidence;
- H0 explicit-input collective-action ledger.

Source and test modules exist for each of these families. This is a static review; no tests were run in this pass. The contract files themselves frequently label details provisional. This document does not upgrade their approval status.

## 2. Cross-contract defects and required common rules

### 2.1 Identity namespaces

The modules use caller-supplied string IDs, local integer episode IDs, and event IDs. A string such as `"17"` can occur in multiple entity domains. Cross-ledger references must therefore carry an entity kind and identifier, not a bare untyped string where ambiguity is possible.

**Proposal:** define `EntityRef(kind, id, namespace, run_id?)`. Keep local APIs ergonomic if desired, but serialised/event/checkpoint forms use typed references. Define whether IDs are registry-local, run-local or globally stable. Never infer identity from equal strings across domains.

### 2.2 Time and interval conventions

The registry, relationship episodes, observation reports and H0 all use integer ticks and generally half-open intervals. Affiliation and interaction ledgers use point/tick records. Scheduler prototypes currently disagree about horizon endpoints.

**Proposal:** one V3 model-time type: non-negative integer tick in the initial contract, bool rejected. Every interval is `[start, end)`; end is exclusive. A point event at boundary T belongs to the interval beginning at T, not the interval ending at T. All interval overlap queries and observation-window joins use this same rule. If a future requirement needs sub-tick time, introduce a versioned time representation rather than floats silently.

### 2.3 Missingness and evidence

The evidence modules correctly distinguish missing, unknown, explicit absence and complete-empty observations. Their denominators are not interchangeable.

**Proposal:** every rate or proportion must declare its numerator, denominator, unit, sampling frame, missingness treatment and aggregation key in both API and output metadata. Do not expose a generic `confidence` or `evidence_strength` field that hides these choices.

### 2.4 Atomicity and immutability

The contracts promise failed operations leave ledgers unchanged. This must include sequence/ID counters, indexes and derived caches, not only visible record lists. Frozen dataclasses do not guarantee nested input containers are immutable or detached.

**Proposal:** validate and normalise all inputs into detached immutable values before committing one state transition. Stage new records, indexes and counters locally; publish together only after every check succeeds. Expose tuples/frozen records or immutable snapshots only. Add failure-injection tests at each validation/commit stage.

### 2.5 Ordering and concurrency

Several ledgers define local monotonic event sequence or creation order but no cross-ledger global order. Concurrent writers are not specified.

**Proposal:** each ledger instance is single-writer unless protected by a documented lock/transaction. Sequence allocation and append are one atomic critical section. Cross-producer ordering is producer-local; equal ticks across streams do not imply causal order. Queries must request an explicit order policy.

### 2.6 Validation and errors

The existing contracts mostly use `ValueError`; H0 and V3 configuration validation require richer cross-record diagnostics. The shared V2 validator must not be widened to become V3 validation.

**Proposal:** preserve V2 validator unchanged. For V3, use a stable error code and path, with fail-fast errors for single-operation methods and an ordered `ValidationReport` for whole-scenario/config validation. Validation never coerces input. Document exact exception classes and atomic failure semantics.

## 3. Contract-by-contract assessment

### API-01 — Group registry

**Assessment:** coherent first vertical slice; draft only. Explicit group and party affiliation is separate, with no inference. Half-open membership episodes and append-only local events are appropriate.

**Design flaws / proposals:**
- `add_individual` is setup-time registration without a tick or event. Keep this explicitly outside simulated demography; introduce a separate demographic lifecycle API if births/deaths/migration are modelled.
- Group and party membership IDs are separate local counters. Add typed namespaces to serialised references.
- Registry-wide event chronology currently rejects a tick regression across operations, while the broader event architecture proposes producer-local streams. Preserve the registry's own state-transition monotonicity if it is a deliberate registry invariant, but do not treat its sequence as global cross-producer order. Document this distinction.
- A query at a tick must use half-open interval semantics consistently.
- The contract's diagnostics extension belongs in a separately versioned diagnostics contract or a clearly identified optional module; do not make diagnostics a mandatory registry dependency.
- Concurrency is unspecified. Initial proposal: single-writer registry; concurrent mutation rejected or serialized, never interleaved.

**Tasks:** API01-R01 clarify registry-local chronology vs global event order; API01-R02 typed ID namespace; API01-R03 demography boundary contract; API01-R04 concurrency/atomicity tests; API01-R05 separate diagnostics API approval.

### API-02 — Affiliation experiment

**Assessment:** deterministic dyadic evidence ledger is appropriately separated from membership mutation. Missing observations and explicit negative observations are correctly distinguished.

**Design flaws / proposals:**
- `minimum_opportunities` is described as a minimum number of observed opportunities. Rename in a future version to `minimum_observations` or retain the old field with an explicit deprecation; do not change meaning silently.
- Association rate is conditional on observed opportunities, while coverage uses all opportunities. Every downstream result must retain both denominators.
- Canonical pair sorting currently depends on string ordering. This is deterministic but not necessarily culturally/numerically meaningful; define IDs as opaque code-point strings and never interpret order semantically.
- A one-observation threshold can produce unstable H1 screening. Keep H1 explicitly experimental; require sensitivity/uncertainty analysis before any scientific use.
- The contract does not establish temporal decay, opportunity comparability or sampling-effort correction. Those are separate future designs, not implicit improvements.

**Tasks:** API02-R01 resolve parameter naming; API02-R02 attach denominator metadata; API02-R03 property tests for missingness/coverage; API02-R04 empirical validity/sensitivity protocol before H1 use.

### API-03 — Synthetic affiliation scenarios

**Assessment:** valid deterministic counterexample fixtures, not empirical data.

**Design flaws / proposals:**
- The default H1 threshold is a fixture setting, not a recommended scientific threshold. Label it as a test constant and make report output say "stipulated scenario agreement", not accuracy.
- Scenario context signals and kinship are deliberately not inputs to H1. Preserve that separation.
- Dyadic scenarios cannot substantiate multi-person network or fission-fusion claims. API-04 is a separate structural fixture family.

**Tasks:** API03-R01 rename/document default threshold as test-only; API03-R02 add tests that context metadata cannot leak into policy inputs; API03-R03 retain explicit limitation in all generated reports.

### API-04 — Multi-individual group/party schedules

**Assessment:** useful deterministic structural fixtures and pure diagnostics; not a social mechanism.

**Design flaws / proposals:**
- `individual_party_presence` returns false for an unknown but syntactically valid individual because no public individual catalogue exists. This conflates "known individual absent from any party" with "unknown individual". Change to either expose `individual_exists`/individual IDs in the registry or return a tri-state result (present / absent / unknown individual). Recommended: expose a read-only individual ID snapshot and reject unknown IDs for this diagnostic.
- The Jaccard convention returns 0.0 when exactly one roster is empty and None when both are empty. This is defensible but must be named as a project-specific convention; standard Jaccard is undefined for empty union. Preserve the raw intersection/union counts in the result so downstream users can audit it.
- Caller tick order must be non-decreasing; document that repeated ticks are permitted or reject them consistently across all diagnostics.
- Synthetic scenario identifiers and roster ordering are fixture schemas; version them if persisted.

**Tasks:** API04-R01 resolve unknown-individual semantics; API04-R02 add intersection/union counts and document empty-set convention; API04-R03 standardise repeated-tick policy; API04-R04 version persisted fixture schemas.

### API-05 — Typed interaction evidence

**Assessment:** binary tick-level dyad/type coding is clear and intentionally not an event-frequency counter.

**Design flaws / proposals:**
- The window key currently appears to be dyad/tick while code records preserve direction/type. The contract must define whether one complete window applies symmetrically to both directions and all code types; otherwise directional observation effort is ambiguous.
- Complete-empty windows are codebook-relative. Persist the codebook/schema version with each window or ledger so later codebook changes do not reinterpret historical empty windows.
- The collapse of repeated same-direction/type occurrences to one positive code is a deliberate lossy measurement choice. Preserve it; if repeated acts are needed, create a separate event-count API with exposure denominators.
- Counts aggregate positive tick-level codes. Require callers to select a time range explicitly in any future aggregation method; avoid an unbounded count that is easily misinterpreted.

**Tasks:** API05-R01 define window directionality; API05-R02 version codebook; API05-R03 document lossy binary unit in every export; API05-R04 time-bounded aggregation API proposal.

### API-06 — Relationship episodes

**Assessment:** explicit assertion ledger is appropriately separated from interaction and affiliation evidence.

**Design flaws / proposals:**
- A single ledger-wide monotonic tick can prevent adding an episode whose start tick is earlier than the latest event even when it concerns an independent pair. Decide whether the intended invariant is global ledger chronology or per-episode/pair chronology. Recommendation: accept records in append order with explicit event time, require each episode start < end, and maintain a separate producer sequence; allow out-of-order source assertions only if the API names an explicit backfill mode. Do not silently weaken the current invariant.
- The current no-overlap rule for "identical relationship identity" must define identity exactly (directedness, endpoints, relationship type) and how reversed directed edges behave.
- External evidence_ref is opaque; require a provenance namespace/source system to avoid accidental collisions and permit later resolution.
- No uncertainty or competing claims are represented. Do not merge conflicting assertions into one episode; preserve separate sourced claims or add an adjudication layer later.

**Tasks:** API06-R01 approve chronology/backfill policy; API06-R02 specify identity key; API06-R03 typed provenance references; API06-R04 test overlap and direction edge cases.

### API-07 — Observation and measurement evidence

**Assessment:** good provenance-first design. It avoids reliability scoring and rate normalisation without a sampling design.

**Design flaws / proposals:**
- Comparability key currently includes dyad, construct, protocol, method and sampling interval. Decide whether observer identity, effort unit and uncertainty window must also match; effort may differ even where nominal intervals match.
- Pairwise observer agreement counts are not independent when many observers contribute multiple pairs. Do not treat those counts as independent sample size or infer reliability coefficients.
- Duplicate same-observer reports per comparison key prohibit repeated samples by the same observer. If repeat observations are needed, add an explicit replicate/session ID rather than weakening duplicate detection.
- The inclusive earliest/latest event-time uncertainty bounds sit inside a half-open sampling interval. Clarify that event-time bounds are discrete candidate ticks, and ensure latest < end_tick for a strict half-open interval; otherwise a boundary tick at end is outside the window.

**Tasks:** API07-R01 clarify time uncertainty boundary; API07-R02 decide comparability key and effort; API07-R03 add session/replicate identity if needed; API07-R04 property tests for conflicts and agreement counting.

### H0 — Explicit-input collective-action ledger

**Assessment:** conceptual boundary is strong; exact record schemas and operational conventions remain provisional.

**Design flaws / proposals:**
- Keep status labels opaque until a controlled vocabulary and transition policy are scientifically reviewed. Do not introduce institutional status assumptions as defaults.
- Adopt half-open intervals consistently; event-at-end belongs outside the episode unless explicitly modelled as a separate boundary event class.
- Whole-scenario validation should aggregate path-qualified errors deterministically; single-record append operations may fail fast.
- Commitment/contribution links remain declarative. Do not infer fulfilment or convert units.
- Every constructor path must detach and validate nested inputs; frozen outer records are insufficient if lists/dicts remain mutable.

**Tasks:** H0-R01 approve statuses/extension policy; H0-R02 approve interval/event boundaries; H0-R03 structured validation report; H0-R04 deep immutability/atomicity tests; H0-R05 preserve no-inference regression tests.

## 4. Additional design defects requiring independent contracts

1. **V3 configuration schema:** no single authoritative V3 run/config schema has been identified. Define a schema ID/version, unknown-field policy, cross-field constraints and scheduler-specific option validation. V2 remains untouched.
2. **Runtime lifecycle:** no complete public run-control contract. Adopt the proposal in the Scheduler/Operations review.
3. **RNG service:** define per-run ownership, named streams and deterministic derivation; never rely on Python hash or execution order.
4. **Checkpoint:** portable data artefact only; model-only and exact-continuation levels must be distinguished.
5. **Event log:** pure registry adapters do not constitute durable storage. Define idempotency, sink durability, crash recovery and query order before adding a service.
6. **Diagnostics:** operational telemetry must not change model state, RNG or scheduler choices.
7. **Experiment/benchmark artefacts:** separate proxy performance from scientific validation and preserve raw results/provenance.
8. **CLI:** build on the runtime facade, not backend implementation classes.
9. **Cross-language:** no pickle, generator frames, Python object identity or hash() in interchange contracts.
10. **CI:** workflow branch patterns must match active V3 branch naming; generalised patterns and V4 migration reminder are recorded separately.

## 5. Proposed implementation order after owner approval

1. Resolve shared identity, time, validation, atomicity and ordering rules.
2. Approve V3 configuration schema and RNG ownership.
3. Repair/verify CI branch filters and dependency policy.
4. Implement immutable registry/evidence API refinements where approved.
5. Implement runtime lifecycle and adapter common contract.
6. Implement checkpoint model-state support, then scheduler continuation only where proven.
7. Build event service only after durability/idempotency decision.
8. Implement live switching pair-by-pair only after deterministic continuation and rollback tests.
9. Add CLI and cross-language conformance fixtures after core APIs stabilise.

No step authorises a scientific mechanism or automatic scheduler ranking. All five schedulers remain supported alternatives. The user selects at run start and may switch during an active run once a compatible transfer path has been implemented and validated.

## 6. V4 migration reminder

**Required at the V4 transition:** update all CI branch filters and workflow documentation from the V3-specific `v3.*` / `v3/**` patterns to the agreed V4 pattern (for example `v4.*` and any V4 slash-style branch namespace). Also update this reminder, the central CI policy, path filters if versioned, and any version-specific test/coverage matrices. Do not remove V3 support prematurely while V3 maintenance continues.

## 7. Readiness conclusion

The existing eight contract families have been reviewed and their main design boundaries are retained. They are **not all implementation-ready**: API-04 unknown-individual semantics, API-05 window directionality/codebook versioning, API-06 chronology/identity, API-07 time uncertainty/comparability and H0 interval/status/validation choices require owner decisions. API-01/02/03 have narrower clarification and test tasks. The runtime/config/RNG/checkpoint/event/CI contracts are separate foundational work packages.

The review programme can be marked **reviewed to proposal level** for the identified public API families. It must not be marked approved or implemented. Implementation begins only after the owner approves each relevant contract and associated tasks.


## 8. Source-module inventory and remaining classification

The following inventory completes the classification pass over the Python source directory. "Public candidate" means a module whose functions/types are imported or used as an intended boundary and therefore needs a stable contract; it does not mean the API is already approved.

| Module | Classification | Review disposition |
|---|---|---|
| `social_dynamics.py` | Frozen V2 model implementation | Excluded from V3 redesign; preserve baseline and regression evidence |
| `input_validation.py` | Shared validation utility currently coupled to V2 schema | Preserve V2 behaviour; add separate V3 schema/report API |
| `sensitivity_runner.py` | V2 experiment runner | Frozen V2 boundary; no V3 API reuse without separate wrapper |
| `targeted_interactions.py` | V2.0.4 confirmatory experiment script | V2 research artefact; preserve provenance and avoid changing V2 assumptions |
| `fixed_step_abm.py` | V3 scheduler prototype/native engine | Experimental internal engine; adapter-facing contract required |
| `event_scheduler.py` | V3 event scheduler prototype/native engine | Experimental internal engine; adapter-facing contract required |
| `process_des.py` | V3 process DES prototype/native engine | Experimental internal engine; generator continuation is not portable |
| `hybrid_abm.py` | V3 hybrid scheduler prototype/native engine | Experimental internal engine; adapter-facing contract required |
| `engine_hybrid.py` | V3 hybrid scheduler prototype/native engine | Experimental internal engine; adapter-facing contract required |
| `*_scheduler_adapter.py` (five modules) | Public candidate adapter implementations | Must conform to common adapter contract and explicit capability schema |
| `scheduler_runtime.py` | Public candidate runtime facade | Needs lifecycle, encapsulation, operation serialization and cleanup contract |
| `scheduler_registry_factory.py` | Composition/factory API | Needs default selection validation, provider lifecycle and registration consistency contract |
| `scheduler_adapters.py` | Scenario/conformance harness | Test/experiment support API; distinguish it from runtime execution API |
| `scheduler_experiment.py` | Benchmark/trace schema and scenario catalogue | Needs schema versioning, numeric/time policy and provenance |
| `social_groups.py` | Public candidate group/party registry | API-01; clarifications/tasks above |
| `social_group_scenarios.py` | Deterministic synthetic fixture builder | API-04; unknown-ID and fixture-version decisions above |
| `social_group_diagnostics.py` | Descriptive diagnostics | Separate diagnostics API; no inference |
| `social_group_schedule_diagnostics.py` | Descriptive party/roster diagnostics | API-04; preserve pure/stateless behaviour |
| `social_affiliation_experiments.py` | Experimental dyadic evidence/screening | API-02; H1 remains experimental |
| `social_affiliation_scenarios.py` | Synthetic counterexample fixtures | API-03; not empirical validation |
| `social_interaction_evidence.py` | Typed binary tick-level evidence | API-05; codebook/window semantics above |
| `social_observation_evidence.py` | Observer/protocol provenance ledger | API-07; no reliability scoring |
| `social_relationship_episodes.py` | Explicit relationship assertion ledger | API-06; no relationship inference |
| `collective_action_h0.py` | Explicit-input collective-action data layer | H0; no endogenous process or inferred behaviour |
| `registry_event_adapters.py` | Pure event projection/adapters | Internal integration boundary; not a durable event store |

### Additional scheduler experiment schema defect

`scheduler_experiment.py` defines time as `int | float`, while other V3 ledgers predominantly use integer ticks and the runtime adapters expose differing endpoint semantics. Trace records also accept finite floating-point times. This is a public comparability hazard: equal-looking timestamps may have different precision and boundary meanings.

**Proposal:** keep the V3.0.2 benchmark artefacts immutable; for V3.0.3+ define a versioned trace schema with an explicit time-unit identifier and canonical integer tick/subtick representation. If fractional time is required, use an exact rational or integer sub-tick scale with explicit conversion and rounding rules. Do not retrofit the existing V3.0.2 trace data silently.

### Inventory limitations

The source directory README contains no API export policy or module stability declaration. Until one is approved, the project should treat only the documented contract surfaces as supported public APIs and mark native scheduler engines, providers, trace helpers and internal adapters experimental/internal. The test suite is broad but presence of a test file is not proof of complete behavioural coverage. Each module needs contract-linked test mapping and CI execution evidence before implementation readiness can be claimed.
