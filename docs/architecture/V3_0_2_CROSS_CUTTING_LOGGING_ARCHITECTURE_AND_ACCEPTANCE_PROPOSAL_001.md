# V3.0.2 Cross-Cutting Logging Architecture and Acceptance Proposal

**Document ID:** V3-ARCH-LOG-001  
**Related requirement:** V3-REQ-LOG-001  
**Date:** 23 December 2026  
**Status:** Proposed architecture and acceptance framework for review. The user's core requirement is recorded; this document does not approve a concrete implementation or close the open design questions.

## 1. Purpose

This proposal turns the recorded logging requirement into an architecture-level set of obligations and testable acceptance criteria. Logging is treated as a cross-cutting capability, not a developer-only diagnostic facility and not a feature owned by one model domain.

The user must be able to inspect all significant simulation events or a selected subset. Every significant event must be loggable, and disabling recording must have minimal performance impact.

## 2. Requirement decomposition

The following requirements are proposed for formal review. They refine V3-REQ-LOG-001 without assuming that all candidate model domains or mechanisms will be implemented.

| ID | Proposed obligation | Minimum evidence |
|---|---|---|
| LOG-01 | Every model-defined significant event has a stable, documented event type and is loggable. | Event catalogue and coverage test or equivalent automated check. |
| LOG-02 | Users can enable all significant event types or a selected subset. | Configuration tests for all-enabled, selective and disabled modes. |
| LOG-03 | Disabled event types use a low-cost path that avoids expensive event construction and output work. | Instrumented tests and comparative benchmarks. |
| LOG-04 | Recording choice does not alter event occurrence, model state, substantive ordering or stochastic outcomes. | Deterministic equivalence tests, including RNG-state/result checks. |
| LOG-05 | Enabled records are structured, versioned and interpretable in run/time/order/entity context. | Schema tests and representative user-readable records. |
| LOG-06 | Simulation events are distinguishable from diagnostics, errors and performance telemetry. | Channel/type separation tests and documentation. |
| LOG-07 | Users can inspect and filter logs; structured data remains available for analysis. | Usability demonstration and machine-readable export/readback tests. |
| LOG-08 | Ordering, buffering, shutdown and failure behaviour are explicit and tested. | Ordering and failure-injection tests; documented completeness status. |

These are proposed requirements, not yet accepted implementation specifications. LOG-07's minimum interface and LOG-08's buffering/failure policy require later design.

## 3. Cross-cutting architecture placement

Logging must be considered in each relevant architecture view:

- **Domain/process view:** event producers belong at the point where a model process can reliably identify that a significant occurrence has happened.
- **State-transition view:** not every event is a state transition, and not every state transition needs to be a user-visible significant event. The catalogue must state the relationship.
- **Identity view:** records refer to stable entity/relationship identifiers rather than relying on display names alone.
- **Temporal view:** simulation time, duration/interval, scheduler execution order and observation time must not be conflated. This is especially important under V3-ARCH-TIME-001 and the unresolved scheduler comparison.
- **Causality view:** optional causal/correlation links may be recorded where supported, but temporal succession must not be presented as proof of causation.
- **Reproducibility view:** logging must not consume model RNG streams or change model decisions, event scheduling or outcomes.
- **Performance view:** the disabled path must be measured separately from enabled output paths.
- **User/output view:** user-facing event history and developer diagnostics have different meanings and should remain distinguishable.
- **Testing view:** catalogue coverage, selection, equivalence, ordering, failure behaviour and overhead all need evidence.

A central event-recording interface is a candidate design. Event producers should not independently implement storage, formatting or output. The architecture should permit multiple sinks without making sink choice affect model semantics.

## 4. Event catalogue governance

The event catalogue should be a maintained model contract, not an informal list of whatever the current logger happens to emit.

Each catalogue entry should eventually define:
- stable event identifier and schema version;
- concise user-facing meaning;
- originating process or model boundary;
- whether it represents an occurrence, a state transition, or both;
- affected entity/relationship types;
- time and ordering semantics;
- required and optional payload fields;
- category and default recording policy;
- compatibility/deprecation expectations.

The catalogue must grow when new significant mechanisms are introduced. A significant event that has no recording path is a requirements defect. The catalogue must not imply that unimplemented mechanisms exist.

## 5. Performance and non-interference protocol

Benchmark at least four configurations using identical deterministic scenarios:
1. minimal baseline with recording infrastructure absent or bypassed;
2. infrastructure configured, all event types disabled;
3. selected event types enabled;
4. all catalogue event types enabled.

Include event-light and event-heavy scenarios and repeated runs. Measure wall-clock/runtime distributions and, where practical, allocations, peak memory and output volume. Report hardware/software context and workload size.

The initial objective is to quantify the disabled-path overhead and identify avoidable costs. Do not set an arbitrary numerical acceptance threshold before obtaining a representative baseline. After baseline evidence, propose a threshold for user review.

Correctness must be assessed independently of performance: logging enabled/disabled comparisons must preserve model state, substantive event ordering and stochastic outcomes. Logger failure must not silently change the simulated world. Whether a run can continue after an output failure, and how incomplete logs are marked, remain explicit design decisions.

## 6. Proposed acceptance evidence

Before the logging capability can be accepted, evidence should show:

1. Every catalogue entry can be enabled and produces the documented record when its event occurs.
2. All-enabled mode records every occurrence of all catalogue event types.
3. Selective mode records enabled event types and excludes disabled types.
4. Disabled types do not construct expensive payloads, format strings, serialise records, enqueue work or perform I/O.
5. Logging on/off comparisons produce equivalent model outcomes and do not change RNG consumption/results.
6. Event records identify run, event type, relevant simulation time/order and affected entities sufficiently for interpretation.
7. A user can inspect and filter the log without developer-only tooling.
8. Structured records can be read back and analysed; schema versioning is documented.
9. Ordering, buffering, shutdown, output errors and completeness reporting are tested.
10. Benchmarks compare disabled, selective and all-enabled modes and publish the measurement method and results.

A numerical disabled-overhead threshold is deliberately deferred until the baseline and representative workloads are measured.

## 7. Dependencies and boundaries

- **V3-ARCH-TIME-001:** logging depends on explicit time and ordering semantics but must not choose the scheduler.
- **Event and process architecture:** the catalogue depends on definitions of significant occurrences and process boundaries.
- **Entity/relationship identity:** stable references are needed for interpretable records.
- **Reproducibility/testing:** logger non-interference must be tested against model state and random-number behaviour.
- **User-facing outputs:** log inspection and filtering must be designed for non-developer users as well as analysis workflows.

This proposal does not select a scheduler, event-resolution policy, ontology, storage format, file format, database, UI technology, synchronous/asynchronous strategy, dynamic reconfiguration policy or numeric overhead target. It does not authorise implementation.

## 8. Decisions still open

The next design stage should resolve, with evidence where possible:
- minimum first-release catalogue and the rule for classifying a significant event;
- event-type/category filters versus additional entity, location, level and time filters;
- whether recording configuration can change during a run;
- separate output channels versus one interface with typed channels;
- storage/export formats and user inspection workflow;
- synchronous, buffered or asynchronous output and its failure semantics;
- a numerical disabled-path overhead target after baseline measurement.

These are not blockers to recording the requirement, but they are blockers to a complete implementation specification.

## 9. Governance

The user's core requirement is recorded. LOG-01 through LOG-08 are proposed refinements awaiting review. This document is a proposal for V3.0.2 architecture and acceptance planning, not an approved final architecture or implementation decision. No code change, scheduler selection, PR merge or release is authorised by this document.

## 10. Supporting design records — 23 December 2026

The next-step design work is recorded in four companion documents:

- `V3-ARCH-EVENT-CATALOGUE-001`: `docs/architecture/V3_0_2_EVENT_CATALOGUE_CONTRACT_001.md` — significance criteria, catalogue entry schema, identifier lifecycle, coverage governance and H0 input/evidence boundary.
- `V3-ARCH-LOG-TIME-001`: `docs/architecture/V3_0_2_LOGGING_TIME_AND_ORDERING_INTEGRATION_001.md` — process time, scheduler/execution order, observation/source time, intervals, concurrency and causal references.
- `docs/public/V3_0_2_USER_EVENT_LOG_EXPERIENCE_PROPOSAL_001.md` — user-facing recording presets, filters, views, provenance and incomplete-log visibility.
- `V3-TEST-LOG-001`: `docs/architecture/V3_0_2_LOGGING_VERIFICATION_AND_BENCHMARK_PLAN_001.md` — correctness matrix, six-layer test mapping, benchmark configurations and acceptance sequence.

The event catalogue contract explicitly recognises that H0's `CoordinationEventInput` is scenario-supplied evidence, not an endogenous event generated by H0. No endogenous event type is approved by that contract. These companion records do not select a scheduler, storage format, UI technology or numerical overhead threshold.

 
## 11. Clarifications from cross-document consistency review — 23 December 2026

Three refinements apply to the proposed LOG-01 through LOG-08 framework:

1. **Coverage evidence:** LOG-01 must be traceable from an inventory of model processes and significant state-transition boundaries to catalogue entries and producer-side recording paths. A catalogue generated only from implemented producers cannot reveal a significant process that was never instrumented.
2. **Record classification:** event occurrence, state transition, input/evidence, derived observation and diagnostic are record classes; model-generated, scenario-supplied, external, observed, inferred and derived-from-state describe provenance. Keep these dimensions separate in schemas and user views.
3. **Selection semantics:** recording selection is fixed for a run under the current proposal; display filters operate only on captured records. The user-facing interface must not suggest that a post-run filter can recover an event type that was not recorded.

The phrase "default recording policy" in the catalogue-field discussion is not a settled per-event default. No global or per-type default is approved. The run configuration must make the chosen recording selection explicit, and the initial default remains an open user decision.

These clarifications do not select storage, buffering, UI, scheduler or implementation.
