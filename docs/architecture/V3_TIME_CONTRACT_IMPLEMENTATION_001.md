# V3 Time Contract Implementation 001

**Status:** Implemented on the V3.0.3 API review branch; GitHub Actions verification in progress.  
**Decision basis:** TIME-D1, TIME-D2, TIME-D3 and TIME-D4, approved 26 December 2026.  
**Scope:** V3 Python runtime, scheduler prototypes/adapters, time-bearing evidence ledgers and current-branch scheduler workload harness. V1/V2 and released historical V3.0.2 artefacts are not modified.

## 1. Approved contract

- **TIME-D1 — integer ticks:** public V3 model times are non-negative integer ticks. Booleans, floats, strings and negative values are rejected; no implicit rounding or truncation.
- **TIME-D2 — half-open intervals:** every V3 interval is `[start, end)`. The start is included and the end excluded. A point event at tick `T` belongs to an interval beginning at `T`, not one ending at `T`.
- **TIME-D3 — exclusive advancement:** advancing to target `T` executes scheduled work strictly earlier than `T`; work at `T` remains pending. The public clock advances to `T`.

- **TIME-D4 — validated integer API:** the initial public V3 API accepts validated integer tick parameters using centralised validation. Public `ModelTime` and `TimeInterval` value-object classes are not part of the initial API.

The existing implementation is aligned with all four approved time decisions. Shared `validate_tick` is the central public-boundary validator; time parameters and returned model-time values remain integers. No additional runtime change is required for TIME-D4.

## 2. Implementation changes

### 2.1 Canonical validation

Added `implementations/python/src/model_time.py` with `validate_tick`, the shared public-boundary validator. All five runtime adapters use it before advancing. The scheduler runtime protocol now declares an integer horizon.

Native event schedulers and the scheduler-neutral trace recorder now validate integer ticks and reject bool, float, negative and other non-integer values. Mesa-style step size and engine-hybrid integration step are integer ticks in the current public prototype API.

### 2.2 Exclusive advancement

Added `run_before(T)` to the MASON-style event scheduler, Mesa-style hybrid scheduler, engine-hybrid scheduler and generator-process environment. Each operation leaves scheduled work at exactly `T` pending and advances the clock to `T`.

All five V3 runtime adapters now implement exclusive `advance_to(T)`:
- Fixed-step ABM executes process activations for ticks in `[current_tick, T)`.
- The four event-capable adapters delegate to their native `run_before(T)` operation.

The old native `run_until(T)` / `run(until=T)` inclusive methods remain as legacy prototype operations for compatibility with the historical standalone scheduler APIs. The V3 runtime adapters do not call them. They must not be used as substitutes for the V3 runtime `advance_to` contract.

### 2.3 Half-open interval alignment

- Engine-hybrid `AdvanceContext` explicitly represents `[start_time, end_time)`.
- Fixed-step process documentation continues to define activation at tick `t` as activity over `[t, t+1)`.
- Group membership, party membership, relationship episodes and observation sample windows already used half-open membership/query rules; these were audited for consistency.
- H0 participation intervals remain half-open. Coordination events, outcomes and distribution records associated with an episode now reject a point record at the episode's exclusive `end_tick`. A record at that tick belongs to a subsequent interval, if one exists.

### 2.4 Scheduler workload and trace alignment

The current-branch scheduler scenario catalogue and scaling workload generator now use integer event times. The scaling harness uses exclusive horizons for the event-capable schedulers, matching the fixed-step interval convention. The common scheduler scenario catalogue remains a legacy native-prototype compatibility harness and continues to exercise inclusive native methods; it is not the runtime `advance_to` contract. Fractional benchmark inputs were replaced with integer-grid equivalents; this changes current-branch workload definitions and requires fresh benchmark runs. It does not rewrite or reinterpret previously published V3.0.2 benchmark artefacts.

### 2.5 Capability metadata

All five scheduler registrations and static scheduler comparison profiles now advertise integer model time, exclusive horizon and half-open interval support. These are contract declarations, not proof of transfer/checkpoint support or scheduler equivalence.

## 3. Tests added or revised

Added `test_time_contract.py` covering:
- integer tick validation, including bool/float/negative rejection;
- exact-target event retention and subsequent execution;
- half-open fixed-step advancement;
- exclusive boundaries for event, hybrid, engine and process schedulers;
- rejection of fractional runtime adapter horizons.

Updated adapter tests to assert that work at the target remains pending. Updated H0 boundary property tests to assert that point records at an episode's exclusive end are rejected. Updated scheduler prototype and benchmark scenario tests for integer ticks.

## 4. Compatibility and limitations

- No V1/V2 source or frozen V2.0.4 baseline is changed.
- No historical V3.0.2 release artefact or published result is rewritten.
- Native inclusive methods remain only for legacy prototype compatibility; the V3 runtime contract is the adapter's exclusive `advance_to`.
- Integer integration steps are currently enforced for Mesa/engine prototypes. Fractional internal solver substeps are not exposed by this implementation; a future solver-specific internal representation can be added without changing public model ticks.
- No checkpoint/restore, live scheduler transfer, cross-language conformance or scheduler equivalence is established by these changes.
- Benchmark results must be regenerated against the integer-tick workload definitions before drawing performance conclusions.

## 5. Verification record

Verification is performed through GitHub Actions because the local Linux execution environment does not have network access or the required development dependencies.

Verified on code commit `57cb69c20733aea1c470d780574edccc46f69cd8` (the current source/test tree; later commits in the branch updated documentation only):

- **Python CI:** passed; **702 tests passed** in 33.74 seconds; source/test compilation also passed.
- **Python Code Quality:** passed, including Ruff lint and formatting checks for the newly added time-contract code and tests.
- **V3 Common Scheduler Scenario Harness CI:** passed.
- **V3 Engine-Level Hybrid Prototype CI:** passed on `e165551ccdc837546dd0aadd98a984f5956bbe04`.
- **V3 Mesa-Style Hybrid ABM Prototype CI:** passed on `235ab00673d45cce2560c9df4004cfe6b2f780eb`.
- **V3 Collective Action H0 CI:** passed on `013c168dc7ed6b7a060e21c097420b6781b1c3c8`; the subsequent exclusive-end distribution-record correction is covered by the passing 702-test Python CI run.
- **V3 Scheduler Comparative Benchmark CI:** the ubuntu-latest job passed correctness/repeatability tests, comparative benchmark, compilation and report upload. The ubuntu-24.04 repeated comparative benchmark, compilation, stress-results report generation and artifact upload also passed. The ubuntu-latest run passed the same correctness/repeatability and comparative benchmark steps; stress report generation is configured only for ubuntu-24.04.

Earlier intermediate CI failures were corrected; the final source/test commit above has passing Python CI, Code Quality and common-harness checks. A green workflow is evidence for the checks it actually executes, not proof of whole-model scientific correctness.
