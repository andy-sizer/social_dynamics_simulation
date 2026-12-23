# V3.0.2 Logging and Event Observability — User Requirement and Architecture Implications

**Provisional requirement ID:** V3-REQ-LOG-001  
**Date recorded:** 23 December 2026  
**Status:** User requirement received; candidate architectural requirement for formalisation. The user requirement is authoritative input, while detailed implementation choices and acceptance thresholds remain to be specified.

## 1. User requirement

The user states:

> The user should be able to see in a log all significant events or just a partially selected set of events that cover his interests. All significant events should be logged or at least loggable, i.e. it should be conditional whether or not to log an event. If logging is switched off, it should have minimal impact on performance.

This requirement has four essential parts:

1. Significant events must be identifiable by the model.
2. Every significant event must be capable of being logged.
3. Logging must be configurable so that all events or a selected subset can be recorded.
4. Disabled logging must impose minimal runtime overhead.

The phrase "all significant events" requires an explicit event catalogue or equivalent documented model contract. It must not mean only the events that happen to have been instrumented in one particular output implementation.

## 2. Proposed requirement interpretation

### LOG-01 — Event coverage

Every model-defined significant event must have a stable event identity/type and a documented meaning. It must be possible to enable recording of each such event type. New significant event types added to the model must be added to the catalogue and made loggable.

The catalogue should cover relevant model domains as they are introduced, potentially including demographic, household, relationship, group, resource/economic, spatial, institutional/political, cultural/transmission, environmental and disruptive events. This list is illustrative, not a decision that every domain or mechanism must be implemented.

### LOG-02 — Selective configuration

The user must be able to configure logging for all significant event types or a selected subset. Selection should support at least event type or event category. Further filters—such as organisational level, entity, location, severity or time interval—are candidate capabilities for evaluation.

A default configuration must be explicit and discoverable. The architecture should not silently imply that all events are recorded when only a subset is enabled.

### LOG-03 — Low overhead when disabled

When an event type is disabled, the event path should take a short, predictable fast path. It should avoid, wherever possible:
- constructing event payloads or allocating event objects;
- formatting strings or serialising data;
- acquiring logging locks or queueing work;
- file, network or console I/O;
- calculating expensive descriptive fields used only by the logger.

A simple enabled check may remain. The goal is minimal overhead, not a claim of mathematically zero overhead.

### LOG-04 — Separation of model semantics and recording

Whether an event is recorded must not change whether the event occurs, its ordering, its effects on model state, or the random-number stream used by the simulation. Logging is observational and must not become a hidden causal mechanism.

### LOG-05 — Event identity and interpretability

Recorded events should use a structured, versioned representation rather than relying only on free-form text. Candidate common fields include:
- event type and event schema version;
- simulation run identifier;
- simulation time or time interval;
- stable sequence/order information within the run;
- relevant organisational level;
- references to affected entities or relationships;
- event-specific structured payload;
- optional causal, parent-event or correlation references where supported.

The precise schema remains to be designed. Stable entity references and explicit time semantics are particularly important for multi-level, multi-timescale analysis.

### LOG-06 — Distinguish simulation events from software diagnostics

The architecture should distinguish:
- events in the simulated social or environmental world;
- model-state transitions and outcomes;
- software diagnostics, warnings, errors and invariant failures;
- performance or execution telemetry.

These may share infrastructure or output tools, but their meanings and filtering should remain distinguishable. A software warning must not be presented as an event that occurred in the simulated society.

### LOG-07 — Usable output

Users must be able to inspect recorded events in a human-readable form. Structured output should also be available or preservable for later analysis. The output should support filtering and should retain sufficient context to understand what happened, when, and to which model entities.

The user-facing interface, storage format, export formats and interactive viewer are not selected by this requirement note.

### LOG-08 — Ordering, reproducibility and failure behaviour

Recorded events should preserve a documented and reproducible ordering consistent with the model's temporal and scheduler semantics. Logging must not silently reorder events in a way that changes their interpretation. If buffered or asynchronous output is considered, flush, shutdown, error and data-loss behaviour must be specified. Logging must not alter stochastic results.

## 3. Candidate architecture

A central logging/observability service is recommended for evaluation, with event producers located at the model processes or state-transition boundaries that know when significant events occur.

Conceptual flow:

1. A model process reaches a significant event.
2. It consults a preconfigured event-type enablement mechanism.
3. If disabled, it returns through a low-cost path before constructing expensive event data.
4. If enabled, it creates or supplies a structured event record.
5. A configured sink or writer records the event.
6. User-facing tools and analysis workflows inspect or filter the resulting log.

Model code should not each implement its own file-writing, formatting or storage logic. A common interface should preserve event semantics and make coverage review possible.

### Lazy event construction

The enabled check should occur before expensive payload construction. The API should support lazy construction, a guard/context check, or an equivalent approach. A design that constructs a large event object and only then asks the logger to discard it would not satisfy the performance intent.

### Central configuration and sinks

Event enablement should be configured centrally, ideally with efficient precomputed category/type filters. The architecture may support multiple sinks (for example, readable text and structured records), but sink choice must not affect model outcomes. Whether output is synchronous, buffered or asynchronous remains open; each option has performance, ordering, memory and failure trade-offs.

### Event catalogue and coverage

The project should maintain a documented catalogue of significant event types, including stable identifiers, descriptions, source/process, relevant entity references and expected payload semantics. Tests or static checks should help detect event types without logging support. The catalogue should evolve alongside model mechanisms.

## 4. Performance implications and verification

The disabled path is a first-class performance requirement. It should be measured rather than assumed.

A future benchmark should compare at least:
- logging infrastructure absent or minimal baseline;
- logging configured but all event types disabled;
- selected event types enabled;
- all significant event types enabled.

The benchmark should use identical deterministic model inputs and compare model outcomes and random-number behaviour. It should measure runtime and, where practical, allocations and memory use. It should include both event-light and event-heavy scenarios and report distributions across repeats.

No numeric overhead threshold is set in this document. A threshold should be proposed after a representative baseline and measurement method are available, rather than invented without evidence.

## 5. Architectural consequences

Logging affects more than output formatting:

- **Event semantics:** significant events need stable definitions and points at which they are considered to have occurred.
- **State transitions:** some events correspond to transitions; others describe occurrences without a simple state transition.
- **Time and ordering:** event time, scheduler order, simultaneous events and delayed effects must be represented consistently.
- **Entity identity:** records need references to individuals, households, groups, locations, resources or institutions as applicable.
- **Causality:** links between triggering events and consequences may help analysis, but must not imply causality where it is unknown.
- **Reproducibility:** logging must not change RNG consumption or model outcomes.
- **Performance:** disabled logging must avoid expensive event construction and I/O.
- **Testing:** coverage, filtering, disabled-path overhead, ordering and output integrity require tests.
- **User experience:** users need understandable event descriptions and practical filtering, not just raw developer diagnostics.

Logging therefore belongs in the cross-cutting architecture and should be considered alongside the event model, scheduler, state-transition semantics, observability and output architecture.

## 6. Open design questions — no immediate user decision required

1. What minimum set of event categories and event types qualifies as significant in the first implemented model?
2. Should users configure event types only, or also entity, location, time, level and other filters?
3. Should the system provide separate event, diagnostic, metric and execution logs, or one interface with clearly separated channels?
4. Which structured storage and export formats best support human inspection and large-scale analysis?
5. Should logging configuration be fixed at run start, or may it be changed during a run?
6. What buffering strategy gives the best performance while preserving ordering and acceptable failure behaviour?
7. What quantitative disabled-path overhead is acceptable after baseline benchmarking?
8. How should log completeness be reported if output is interrupted or storage fails?

These questions can be answered through design research and prototype measurement. They do not prevent recording the user requirement now.

## 7. Acceptance criteria to develop

A future implementation proposal should include tests demonstrating that:
- every catalogue event type can be enabled;
- all-enabled mode records every occurrence of the catalogue's significant event types;
- selective mode records enabled types and excludes disabled types;
- disabled event types do not incur expensive payload construction or I/O;
- logging on and off produce equivalent model state, event ordering where applicable, and stochastic outcomes;
- event records identify run, simulation time, event type and affected entities sufficiently for interpretation;
- records can be filtered and inspected by a user;
- failures, buffering and shutdown behaviour are documented and tested;
- performance comparisons quantify disabled, selective and all-enabled modes.

## 8. Governance status

This document records a user requirement and its architectural implications. It is not yet a complete formal acceptance specification. The requirement should be carried into the V3.0.2 formal requirements and architecture proposal, with detailed acceptance thresholds and implementation choices developed through evidence and review.

No scheduler, storage format, user-interface technology, buffering strategy or logging implementation is selected here. No code change or release is authorised by this document.


## 9. Formal architecture and acceptance follow-on — 23 December 2026

The cross-cutting architecture and proposed acceptance framework are now recorded in:

- `docs/architecture/V3_0_2_CROSS_CUTTING_LOGGING_ARCHITECTURE_AND_ACCEPTANCE_PROPOSAL_001.md`
- Document ID: **V3-ARCH-LOG-001**.

That proposal decomposes the user requirement into LOG-01 through LOG-08, identifies architecture dependencies (including V3-ARCH-TIME-001), and sets out acceptance evidence and a benchmark protocol. It preserves the distinction between the user's core requirement and proposed refinements. No implementation choice or numeric overhead threshold is approved. The open decisions remain open.

## 10. Follow-on design records — 23 December 2026

The user-directed next steps have been developed into the following proposed contracts:

- Significant event catalogue: `docs/architecture/V3_0_2_EVENT_CATALOGUE_CONTRACT_001.md`.
- Time, ordering and concurrency integration: `docs/architecture/V3_0_2_LOGGING_TIME_AND_ORDERING_INTEGRATION_001.md`.
- User-facing log experience: `docs/public/V3_0_2_USER_EVENT_LOG_EXPERIENCE_PROPOSAL_001.md`.
- Verification and benchmark plan: `docs/architecture/V3_0_2_LOGGING_VERIFICATION_AND_BENCHMARK_PLAN_001.md`.

The catalogue work distinguishes endogenous occurrences from scenario-supplied records, derived observations and diagnostics. In particular, H0's coordination-event inputs remain explicit scenario evidence, not endogenous H0 behaviour. The time proposal distinguishes simulation/process time, scheduler/execution order, observation/recording time and source/evidence time. The verification plan separates semantic correctness from performance measurement and defers numeric overhead thresholds until baseline evidence exists.

These are proposals for review; no implementation or final UI/storage/scheduler decision is approved.


## Consistency review reference — 23 December 2026

The cross-document consistency review is recorded in `docs/architecture/V3_0_2_LOGGING_DESIGN_CONSISTENCY_REVIEW_001.md`. Its clarifications separate record class from provenance, recording selection from display filters, and process-to-catalogue coverage from producer-only coverage. They remain proposed refinements; no implementation decision is implied.

 
## Initial source inventory reference — 23 December 2026

The current V3 source-derived event/evidence inventory is recorded in `docs/architecture/V3_0_2_INITIAL_EVENT_AND_EVIDENCE_INVENTORY_001.md`. It distinguishes explicit registry state transitions, scenario-supplied/observed evidence, derived observations and diagnostics. It does not identify an endogenous social-process event generator in the reviewed V3 domain modules. This inventory does not approve a first catalogue or imply that H0 generates coordination behaviour.
