# V3.0.2 Logging Verification and Benchmark Plan

**Document ID:** V3-TEST-LOG-001  
**Related requirements:** V3-REQ-LOG-001, V3-ARCH-LOG-001, V3-ARCH-EVENT-CATALOGUE-001, V3-ARCH-LOG-TIME-001  
**Date:** 23 December 2026  
**Status:** Proposed verification plan; no implementation or numeric performance threshold approved.

## 1. Purpose

This plan defines the evidence needed to verify event coverage, selective recording, semantic non-interference, user inspectability, failure behaviour and disabled-path performance. It separates correctness evidence from performance measurements.

## 2. Test layers

The project-wide six-layer testing model remains applicable:

1. Unit tests for event enablement, lazy payload factories, schemas, filters and sinks.
2. API contract tests for public logging interfaces and catalogue contracts.
3. Property-based tests for event sequences, filter combinations, ordering metadata and schema invariants.
4. Integration tests connecting model producers, logger configuration, sinks and user-facing readback.
5. Regression tests preserving previously verified event records, selection semantics and output compatibility.
6. Statistical/reproducibility tests showing that logging configuration does not change stochastic outcomes across controlled seeds and repeated runs.

## 3. Correctness test matrix

| Test ID | Scenario | Expected evidence |
|---|---|---|
| LOG-T01 | Catalogue coverage | Every approved catalogue type has a producer mapping and recording path; unknown/unregistered significant types are detected. |
| LOG-T02 | All-enabled mode | Every occurrence of every approved type is recorded exactly as defined by its occurrence rule. |
| LOG-T03 | Selective mode | Enabled types are recorded; disabled types are absent; category selection expands to the intended type set. |
| LOG-T04 | All-disabled mode | No event payload factory, formatter, serializer, queue or sink write is invoked for disabled types. |
| LOG-T05 | Lazy construction | A deliberately expensive payload factory is not called when the type is disabled. |
| LOG-T06 | State equivalence | With identical inputs and seeds, logging on/off yields equivalent model states and substantive outcomes. |
| LOG-T07 | RNG non-interference | Logger operations do not consume or perturb model RNG streams; subsequent random draws/results match. |
| LOG-T08 | Ordering | Event time and execution sequence are deterministic where the model contract says they should be; no unsupported causal order is implied. |
| LOG-T09 | Temporal relation | Point, interval, same-time, concurrent, overlapping and unknown-order cases remain distinguishable. |
| LOG-T10 | Identity/provenance | Entity references are typed and resolvable; model-generated, input-supplied, external and derived records are distinguishable. |
| LOG-T11 | Schema evolution | Versioned records can be read according to declared compatibility/migration rules. |
| LOG-T12 | User filtering | User can select all, selected types/categories and no event recording; active selection is visible. |
| LOG-T13 | Readback/export | Structured records can be read back; human-readable view preserves meaning and provenance. |
| LOG-T14 | Output failure | Disk/stream failure, queue saturation and shutdown interruption are surfaced; completeness status is truthful. |
| LOG-T15 | Buffering/flush | Accepted records are flushed according to documented policy; shutdown and explicit flush semantics are tested. |
| LOG-T16 | Split-run continuity | Where checkpoint/resume is supported, event identity, time and ordering remain valid across run segments. Do not infer checkpoint support from scheduler S14. |

## 4. Benchmark design

Compare four configurations using identical model inputs and deterministic seeds:

A. Minimal baseline with event recording infrastructure absent or bypassed.  
B. Logger configured with all catalogue event types disabled.  
C. Selected event types enabled.  
D. All approved significant event types enabled.

Include:
- event-light scenarios with few significant occurrences;
- event-heavy scenarios with high event density;
- varied actor/entity counts and run horizons;
- short runs to expose fixed per-event/per-step overhead;
- long runs to expose accumulation, output volume and memory effects.

Use repeated runs and report distributions (not only one timing). Keep environment, Python/runtime versions, hardware, input sizes, seeds, catalogue version, filters and sink configuration fixed or recorded.

Measure:
- wall-clock runtime and throughput;
- peak memory and allocation counts where practical;
- number of event checks, payload constructions and records;
- bytes written and output volume;
- queue/buffer high-water marks if applicable;
- dropped/incomplete records and flush time.

Benchmark output should separate logger overhead from the cost of generating and serialising enabled records. Do not compare a no-output baseline to an all-enabled configuration without reporting output volume.

## 5. Disabled-path instrumentation

The disabled-path benchmark and tests must verify that a disabled event type returns before:
- event payload/object construction;
- expensive string formatting;
- serialization;
- lock acquisition or queue insertion;
- file, network or console I/O;
- logger-only calculations.

A small enablement lookup or branch may remain. The acceptance objective is minimal measured overhead, not zero overhead.

## 6. Reproducibility and equivalence

For deterministic scenarios, compare full relevant state snapshots and substantive event traces across logging modes. For stochastic scenarios, use identical seeds and compare RNG stream states or equivalent downstream random draws, not merely aggregate means. If the implementation uses separate logger randomness, that must be prohibited or isolated so it cannot affect model RNG streams.

A failure in logging must not silently mutate the model or change the next model decision. If the model continues after a logging failure, the run result must disclose incomplete event history. If it stops, the stop reason and final completeness state must be explicit.

## 7. Acceptance thresholds

No numeric disabled-path overhead threshold is set yet. First obtain representative baseline measurements and identify measurement noise and workload sensitivity. Then propose:
- a maximum median and/or percentile overhead for all-disabled logging;
- an allocation/memory criterion, if useful;
- separate thresholds for event-light and event-heavy workloads if justified.

The user must review the proposed threshold before it becomes an acceptance requirement. Thresholds must not be chosen to make an implementation pass after the results are known.

## 8. Reporting template

Every benchmark report should include:
- purpose and hypothesis;
- commit and software/environment versions;
- catalogue and configuration versions;
- scenario and workload definitions;
- input data and random seeds;
- repeat count and measurement method;
- raw results and summary distributions;
- memory/allocation and output-volume results;
- correctness/equivalence result;
- anomalies and limitations;
- interpretation kept separate from raw observations;
- acceptance threshold status (not set / proposed / accepted).

## 9. Execution sequence

1. Approve the event catalogue contract and define initial catalogue entries from actual model mechanisms.
2. Implement a minimal recording interface with lazy disabled-path checks.
3. Implement tests T01–T15 appropriate to the implemented scope.
4. Establish baseline workloads and benchmark harness.
5. Measure configurations A–D.
6. Propose numerical overhead thresholds from baseline evidence for user review.
7. Complete user-facing inspection/filtering and failure reporting acceptance.
8. Record results and update requirements, architecture and document registers.

No implementation is authorised by this plan. It defines what evidence a future implementation should provide.

 
## 10. Additional verification clarifications — 23 December 2026

The catalogue coverage check must be traceable to the model-process/state-transition inventory as well as to producer code. A producer-only inventory cannot detect a significant process that was never instrumented.

Add the following tests to the matrix:

| Test ID | Scenario | Expected evidence |
|---|---|---|
| LOG-T17 | Process-to-catalogue traceability | Every inventoried model process/state-transition boundary is mapped to applicable catalogue entries or explicitly reviewed as producing no significant event; unmapped additions are detected in review/CI. |
| LOG-T18 | Recording versus display filters | Post-run display filters can narrow captured records but cannot imply that unrecorded event types were captured or recover them. Run summary distinguishes recording selection from display filters. |
| LOG-T19 | Event multiplicity and identity | Each catalogue entry's one-to-one, one-to-many or grouped occurrence rule is tested; duplicate/retry behaviour follows its documented identity/idempotency contract. |

The event record model also distinguishes `record_class` (occurrence, state transition, input/evidence, derived observation or diagnostic) from `provenance_kind` (model-generated, scenario-supplied, external, observed, inferred or derived-from-state). These are separate dimensions and should be covered by schema and readback tests.


## 11. Initial registry catalogue ordering and identity tests — 23 December 2026

The user-approved no-arbitrary-order principle adds the following focused tests:

| Test ID | Scenario | Expected evidence |
|---|---|---|
| ORD-01 | Equal-tick records from separate producer streams | Relative order remains explicitly unknown/unordered. |
| ORD-02 | Collection order is reversed | No different temporal relation is inferred from input/container order. |
| ORD-03 | Producer-local sequence and filtering | Each stream's original sequence is retained; filtering does not renumber records. |
| ORD-04 | Adapter/sink/UI integration | No global execution sequence is synthesized. |
| ORD-05 | Presentation sorting | Any deterministic row order is explicitly non-semantic and not exported as chronology. |
| ID-01 | Same local sequence in two streams | Composite identities remain distinct. |
| ID-02 | Same run/stream context reconstructed | Event identity remains stable. |
| ID-03 | Missing run/stream context | Adapter requires context or marks identity local/ephemeral; it does not guess. |
| ID-04 | Multiple instances of one producer class | Producer stream IDs distinguish instances. |

Source-fidelity tests must also assert that relationship direction is resolved from the associated `RelationshipEpisode` (or later carried directly by a revised source event type), and that party-created activity is faithfully mapped from the source `RegistryEvent.reason` field. These are adapter contract tests, not permission to modify source APIs.
