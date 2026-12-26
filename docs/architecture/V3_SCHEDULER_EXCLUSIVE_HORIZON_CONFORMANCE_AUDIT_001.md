# V3 Scheduler Exclusive-Horizon Conformance Audit 001

**Status:** Implementation-gap audit following owner approval of TIME-D3  
**Date:** 26 December 2026  
**Review branch:** `v3.0.3-api-contract-review`  
**Decision source:** `V3_FOUNDATIONAL_CONTRACTS_TIME_VALIDATION_RNG_RUNTIME_001.md`

## 1. Decision now binding on the proposed V3 common contract

The project owner approved TIME-D3: advancing a run to target tick/time `T` processes scheduled work strictly earlier than `T`; work scheduled exactly at `T` remains pending. This audit translates that approved boundary rule into an adapter conformance requirement.

This does not imply that all native schedulers already implement it. It does not approve integer ticks (TIME-D1), half-open interval policy (TIME-D2), or the public representation (TIME-D4). Existing prototype APIs may continue to have their current semantics until a separately approved implementation change is made.

## 2. Source audit findings

The five adapters are located under `implementations/python/src/`. The current adapter methods do not yet provide one common horizon meaning.

| Scheduler | Adapter/native behaviour found | Exclusive-horizon status |
|---|---|---|
| Fixed-step ABM | Adapter validates integer horizon and calls native `run(horizon - current_tick)`; native `run(steps)` executes that many global ticks and advances the boundary. This naturally executes ticks before the resulting boundary. | Closest existing match; still needs shared contract tests and explicit adapter documentation. |
| MASON-style event scheduler | Native `EventScheduler.run_until(t)` is documented to execute all events due at or before `t`; adapter delegates directly. | Conflicts: inclusive. |
| Mesa-style hybrid ABM | Native `HybridABM.run_until(t)` is documented inclusive; adapter delegates directly and registration advertises `inclusive_horizon`. | Conflicts: inclusive. |
| Engine-level hybrid | Native `EngineHybrid.run_until(t)` processes the horizon inclusively; adapter delegates directly and registration advertises `inclusive_horizon`. | Conflicts: inclusive. |
| SimPy-style process DES | Project's own `process_des.Environment.run(until=t)` is explicitly documented to include events at `t`; adapter delegates directly. Its adapter test is named `test_adapter_advances_to_absolute_inclusive_horizon`. | Conflicts: inclusive. |

The adapter tests reinforce that inclusive semantics are intentional in the current prototypes: MASON and SimPy tests use an event/process at the exact horizon; Mesa and Engine tests exercise boundary activations/events. Existing benchmark scenarios also describe several native horizons as inclusive. These are current implementation facts, not the future common contract.

## 3. Required remediation

### 3.1 Do not emulate exclusivity by subtracting an arbitrary epsilon

An adapter must not implement `T - 1`, `T - epsilon` or a floating-point predecessor as a general solution. TIME-D1 and TIME-D4 remain pending, and the current prototypes accept continuous numeric time in several places. An epsilon can skip legitimate events, depend on numeric scale, or fail for large/small values.

### 3.2 Add an explicit native exclusive-boundary operation

Preferred proposal: each native scheduler exposes a clearly named operation such as `run_before(T)` (or a shared explicit `inclusive=False` parameter if API consistency and backwards compatibility can be maintained). The operation must:
- execute all work with scheduled time strictly less than `T`;
- leave work at exactly `T` pending, including recurring activations and process resumptions;
- advance the observable clock to boundary `T` without executing its pending work;
- preserve cancellation, rescheduling and same-time insertion/priority ordering;
- support a no-op when target equals current boundary;
- reject backward advancement before mutation;
- preserve existing native inclusive methods for prototype compatibility unless their own API change is separately approved.

For fixed-step ABM, retain step-count advancement but define its adapter mapping to the same exclusive boundary and add a conformance test at the exact target.

### 3.3 Process DES special attention

The project's `Environment` is a custom process DES, not an assumption that upstream SimPy semantics apply. Its current documented inclusive behaviour and adapter tests must be treated as authoritative for the code in this repository. Implementing `run_before(T)` must ensure a process scheduled to resume at exactly `T` remains suspended and its event remains pending. A generator must not be resumed and then rewound.

### 3.4 Adapter-level contract

After native methods exist, all five adapters should expose the same public operation:

```python
advance_to(target: ModelTime) -> AdvanceResult
```

The adapter owns translation from the common exclusive horizon to native scheduler mechanics. Runtime callers must not need to know which scheduler uses inclusive or exclusive native primitives.

## 4. Mandatory conformance test matrix

For every scheduler, use an equivalent fixture with work scheduled at `T-1`, `T`, and `T+1` (and where continuous time remains supported, values immediately before/at/after T that are exactly representable). After `advance_to(T)`:
- the `T-1` work has executed;
- the `T` and `T+1` work remain pending;
- the observable clock equals `T`;
- a subsequent advancement to `T+1` executes the work at `T`, but not at `T+1`;
- repeated advancement to `T` is a no-op;
- same-time ordering is preserved when the pending boundary work later executes.

Additional cases:
- recurring process/activation exactly at T;
- process timeout/resumption exactly at T;
- event cancellation/rescheduling across T;
- target equals current time;
- backward target rejection without state mutation;
- split-run equivalence: `advance_to(B); advance_to(C)` equals `advance_to(C)` for the same initial state and `A < B < C`;
- failure injection before and after a boundary event, with no false claim of rollback.

The common harness must assert exact traces, final clock and pending-event state. A test that checks only the final clock is insufficient.

## 5. Capability metadata and documentation

Remove or replace `inclusive_horizon` as an adapter capability once the common adapter contract owns the horizon convention. Native inclusive capability may remain as internal diagnostic metadata, but it must not leak as a user-selectable semantic difference. The fixed-step adapter's integer-only restriction is a separate TIME-D1 issue and must not be silently generalized before that decision.

Update scenario descriptions and benchmark artefacts so they distinguish:
- native scheduler API boundary semantics;
- common adapter contract semantics;
- historical benchmark results collected under the old semantics.

Do not rewrite historical V3.0.2 artefacts. Any new comparison that changes horizon semantics must carry a new trace schema/protocol version and record the adapter contract version.

## 6. Implementation task

**TIME-T01 — Exclusive horizon conformance**

1. Add exact-boundary regression tests for all five adapters before changing implementation.
2. Add native exclusive operations while preserving legacy inclusive methods.
3. Route each adapter through the native exclusive operation (fixed-step mapping documented).
4. Remove misleading adapter-level inclusive capability declarations.
5. Add shared contract/property tests and split-run equivalence.
6. Update scenario/benchmark protocol documentation and trace provenance.
7. Run each scheduler workflow and the common harness; report unsupported cases explicitly.

**Exit criteria:** all five adapters pass the same exact-boundary trace tests; legacy native methods retain their documented behaviour; V2 and V3.0.2 artefacts remain unchanged; CI evidence is recorded. No scheduler is ranked or removed.

## 7. Open questions and limits

- TIME-D1 (integer tick domain), TIME-D2 (half-open ledger intervals), and TIME-D4 (public time representation) remain owner decisions.
- Native method naming and backward-compatibility approach need final API review.
- This is a source-level audit of current repository code and tests, not an execution test. No code or tests were changed/run for this audit.
- The audit does not prove live scheduler switching, checkpoint fidelity, or cross-language equivalence.


## Follow-on decision — integer public time domain

- **TIME-D1 — APPROVED:** integer ticks are the initial public V3 model-time domain. Public V3 model times and scheduler advancement targets are exact non-negative integers; booleans and floats are rejected. Fractional/sub-tick model time requires a separately versioned representation and must not enter through implicit float coercion.
- This decision does not require every numerical integration substep to be an event or public model-time value. An adapter may use internal numerical substeps only if they are explicitly scoped as solver mechanics, do not expose fractional model timestamps or schedule public model events at fractional times, and preserve the integer public clock and exclusive-boundary contract. If a model mechanism genuinely requires sub-tick event chronology, it is a separate versioned design decision.
- The current Mesa-style and engine-hybrid prototypes accept continuous numeric time; their public adapter boundary must therefore be normalised to integer ticks. Any fractional integration-step setting needs an explicit classification: internal solver step (permitted only under the rule above) or model-time interval (not permitted under the initial TIME-D1 contract). It must not be silently rounded or truncated.


## Follow-on decision — half-open intervals

- **TIME-D2 — APPROVED:** all V3 time intervals use half-open boundaries `[start, end)`. The start is included and the end is excluded; a point event at tick `T` belongs to an interval beginning at `T`, not one ending at `T`. Adjacent intervals do not double-count boundary events.
- Together with TIME-D1 (integer public ticks) and TIME-D3 (exclusive advancement horizon), this establishes a consistent public boundary convention. Advancing to `T` processes work strictly before `T`, leaves work at `T` pending, and sets the public clock to `T`.


## Implementation status — 26 December 2026

The approved D1/D2/D3 contract has now been implemented in the current V3.0.3 review branch:

- All five runtime adapters expose integer `advance_to(T)` and enforce non-negative integer targets.
- MASON event, Mesa hybrid, engine hybrid and process-DES native schedulers implement `run_before(T)`; fixed-step execution already runs ticks in `[current_tick, T)`.
- The four event-capable runtime adapters call `run_before(T)`, not the legacy inclusive `run_until(T)` / `run(until=T)` methods. Work at exactly T remains queued or suspended; the adapter clock reaches T.
- Native event timestamps and recurring intervals are integer ticks. Mesa step size and engine integration step are integer ticks in the current public prototype surface.
- Runtime registration metadata and static scheduler profiles advertise integer model time, exclusive horizons and half-open intervals.
- Exact-boundary tests cover target retention and subsequent execution across all five scheduler strategies. The current scheduler scaling workload now uses integer event times and exclusive horizons.

The legacy inclusive native methods remain available only for compatibility with the standalone prototype interface and older direct callers. They are not the V3 runtime advancement contract. No arbitrary epsilon or rewind is used.

See [V3 Time Contract Implementation 001](V3_TIME_CONTRACT_IMPLEMENTATION_001.md) for the full change inventory, domain-ledger effects and verification record. Live switching, checkpoint fidelity and cross-language equivalence remain unproven and are outside these three time decisions.
