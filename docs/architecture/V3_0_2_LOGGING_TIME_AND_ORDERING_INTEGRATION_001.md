# V3.0.2 Logging, Time and Ordering Integration

**Document ID:** V3-ARCH-LOG-TIME-001  
**Related requirements:** V3-REQ-LOG-001, V3-ARCH-TIME-001, V3-ARCH-LOG-001  
**Date:** 23 December 2026  
**Status:** Proposed semantic contract for review; no scheduler or universal event-resolution rule is selected.

## 1. Purpose

A useful event log must explain not only what occurred, but when, in what temporal relationship to other occurrences, and at what point the model recognised or recorded it. This proposal connects logging to the multi-level, multi-timescale requirement without allowing logging to determine scheduler choice.

## 2. Time concepts that must remain distinct

| Concept | Meaning | Logging treatment |
|---|---|---|
| Simulation/process time | Time in the represented world, including point times and durations. | Required event time or interval, with units and boundary convention. |
| Scheduler/execution time | The order and execution context in which the implementation processes work. | Record a stable sequence/order token where necessary to disambiguate execution; do not present it as social time. |
| Observation/recording time | When an observer, logger or output sink captures or writes a record. | Optional metadata; never substitute for simulation time. |

A fourth concept may be needed for externally supplied data: **source/evidence time**, the time claimed by the input or source. It must be distinguished from the time the model imports, observes or processes that evidence.

## 3. Point events and duration-bearing processes

A catalogue event may be:
- a point occurrence at a specified simulation time;
- the start or completion of a duration-bearing process;
- an interval observation or condition that applies over a stated interval;
- a transition whose effective time differs from the time it is detected or recorded.

Start and completion should be separate event types where they have distinct meanings and consequences. A process that remains active over an interval should not be represented only by repeated point events unless repetition is itself meaningful. The catalogue must state whether interval endpoints are inclusive or exclusive and how zero-duration cases are represented.

## 4. Ordering and concurrency

A log should preserve a reproducible ordering without claiming more temporal knowledge than the model has.

Distinguish:
1. **Known temporal precedence:** one occurrence is known to precede another in simulation time.
2. **Same model time, ordered execution:** events share a simulation-time value but the scheduler executes them in a documented sequence.
3. **Concurrent at model resolution:** the model treats events as concurrent or jointly resolved.
4. **Unknown relative order:** evidence does not establish which occurrence came first.
5. **Reciprocal/overlapping process:** two or more processes influence one another over an interval.

The log should not turn cases 3–5 into an arbitrary total causal order merely because records must be serialised. A sequence number can describe deterministic recording/execution order while a separate temporal-relation field preserves concurrency or uncertainty.

For events at the same simulation time, retain the scheduler's documented ordering key and distinguish it from any substantive model rule. S10 is a scheduler correctness test of equal-priority/equal-stage tie handling; it does not establish a universal social interaction policy.

## 5. Candidate event record envelope

The following envelope is proposed for design, not yet a selected wire/storage schema:

| Field | Meaning |
|---|---|
| run_id | Unique simulation run. |
| event_type_id | Stable catalogue identifier. |
| schema_version | Payload schema version. |
| simulation_time | Point time, if applicable. |
| simulation_interval | Start/end and endpoint convention, if applicable. |
| time_unit | Explicit model time unit/resolution. |
| execution_sequence | Stable ordering token within a run when needed. |
| temporal_relation | Known-before, same-time-ordered, concurrent, unknown or overlapping, where supported. |
| organisational_level | Relevant level(s), without inferring that one level owns the event. |
| entity_refs | Typed stable IDs for affected entities and relationships. |
| provenance_kind | Model-generated, scenario-supplied, externally specified, observed or inferred. |
| source_time | Source/evidence time when applicable. |
| causal_refs | Optional trigger/parent/consequence links, only when supported. |
| payload | Event-specific structured content. |

Not every field is mandatory for every event. The catalogue defines required fields. Unknown values must be explicitly absent/unknown rather than guessed.

## 6. Causality and cross-level interpretation

Temporal order is not proof of causation. Causal references should be included only where a model mechanism or evidence source supports them. A group-level outcome may be related to individual contributions without asserting that every contribution was a necessary or sufficient cause. Likewise, an aggregate observation should not be represented as an event caused by lower-level activity unless the model defines that relationship.

Event records should allow multiple organisational levels and typed references where an occurrence crosses levels. They must not collapse Individual, Household, Group, Population, Camp or Location identities into one generic identifier space.

## 7. Logging non-interference

Adding sequence metadata, filtering or output must not:
- alter the scheduler's event selection or ordering;
- create or suppress a model event;
- advance simulation time;
- consume model random numbers;
- change state-transition or aggregation timing;
- convert an unresolved temporal relation into a substantive model decision.

Any logger-specific sequence counter must be observational and must not feed back into model decisions. If event IDs or ordering tokens are generated, they must be deterministic under the same run and configuration, or explicitly identified as recording metadata.

## 8. Implications for scheduler comparison

The five scheduler prototypes must remain independently implemented. The logging layer should consume documented event/time metadata from each implementation, not wrap all prototypes in a hidden common scheduler. Cross-prototype comparison should preserve native semantic differences and identify where a common representation is lossy.

S10/S14 remain correctness tests; they do not choose a scheduler. Performance benchmarking and scheduler evaluation criteria remain separate work.

## 9. Tests implied by this proposal

- Point and interval event records preserve their declared time semantics.
- Same-time ordering metadata is deterministic and does not imply causal precedence.
- Concurrent, unknown and overlapping relations remain distinguishable.
- Split-run continuity does not alter event time/order records (where the scheduler contract promises continuity).
- Logging does not change scheduler traces, model state or RNG outcomes.
- Source/evidence time is not confused with simulation or recording time.
- Cross-level entity references preserve type and identity.
- Missing/unknown time and causal fields remain explicit.

## 10. Governance

This is a proposed semantic integration. It does not choose a scheduler, time unit, tie-breaking policy for substantive social interactions, storage schema or implementation. V3-ARCH-TIME-001 remains in force.

 
## 11. Clarification from cross-document consistency review — 23 December 2026

The proposed record envelope should include an optional `recorded_at` (observation/recording timestamp) when capture time is meaningful and available. It must remain distinct from `simulation_time`, `simulation_interval`, `source_time` and `execution_sequence`. It is not required for every record, and it must not be used as a substitute for model time.

The envelope should also carry the catalogue's separate `record_class` and `provenance_kind` values. This preserves the distinction between an occurrence, a supplied evidence record, a derived observation and a diagnostic, while separately identifying where the information came from. A derived observation may have model-state provenance without being a model-generated occurrence.


## 12. Explicit no-arbitrary-order decision — 23 December 2026

The user has explicitly agreed that no arbitrary order should be imposed. For equal-tick records from distinct producer streams, the relative order is **not established**. Preserve producer-local sequence values separately; do not synthesize a global execution sequence. A storage or UI layer may use a deterministic presentation-only arrangement if required, but must label it as presentation/serialization order and preserve the unordered semantic relation in the record and export. This is not a scheduler or social-interaction resolution rule.

The initial two producer streams are the group/party registry and relationship episode ledger. Their independent sequence counters do not establish a cross-stream order.
