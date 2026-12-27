# V3 Cross-Domain API Review — Evidence, Registry and Event Contracts

**Status:** Technical review and contract proposals; owner approval required  
**Review branch:** v3.0.3-api-contract-review  
**Integration branch:** v3.0.3  
**Date:** 25 December 2026

## 1. Scope

This review connects the group/party registry, affiliation experiment, typed interaction evidence, observation/measurement evidence, relationship episodes, explicit-input collective-action H0, registry-event adapters and event-catalogue proposals. It identifies boundary conflicts and contract requirements. It does not approve scientific affiliation mechanisms, endogenous collective action, a global chronology, or an event-log implementation.

## 2. Domain boundaries

| Concept | What it records | What it does not establish |
|---|---|---|
| Group membership | Explicit time-bounded affiliation to a persistent group | Kinship, residence, interaction or inferred group formation |
| Party membership | Explicit participation in a temporary association | Persistent group membership |
| Affiliation opportunity | Opportunity to observe dyadic association | Actual interaction or relationship |
| Association observation | Explicit positive/negative observation for an opportunity | Calibrated tie strength or membership |
| Typed interaction | Coded directed action within an observation window | Persistent tie or behavioural frequency |
| Observation report | Source report, including unknown/conflict and sampling provenance | Ground truth or observer reliability |
| Relationship episode | External assertion of directed/undirected relationship over an interval | Inference from interaction, co-presence or affiliation |
| H0 collective-action input | Scenario-supplied organisation, participation, commitments, contributions, coordination and outcomes | Endogenous formation, mobilisation, fulfilment or causation |
| Registry event | Producer's explicit state transition | Complete account of every occurrence or global causal order |
| Derived summary | Calculation over source records | New historical event or independent evidence |

Integrations must use typed references and explicit transformations, not shared mutable objects or implicit inference.

## 3. Findings and contract amendments

### EVD-01 — Evidence denominators are construct-specific (high)

Affiliation opportunities, interaction windows and observer reports have different denominators. Association rate uses observed opportunities; coverage uses all opportunities. Interaction evidence has complete/partial windows and binary per-dyad/tick/type coding. Observation reports have observer and protocol comparability constraints.

**Requirement:** Every rate/count names numerator, denominator, unit, sampling frame, missingness rule and aggregation key. Do not merge constructs into one generic exposure measure or expose rates with undefined denominators.

### EVD-02 — Interaction API is a binary coding ledger, not an event-frequency counter (high)

The interaction contract and tests specify one code per directed actor/target/type/tick. Repeated same-code observations are rejected; reverse direction or another type is distinct. A counts result therefore counts coded dyad/tick/type positives, not repeated behavioural acts.

**Requirement:** Retain explicit binary semantics unless a separate frequency API is designed. Name summary fields to prevent interpretation as act counts. A frequency API must define event identity, multiplicity, observer overlap and retry semantics.

### EVD-03 — Completeness semantics need precise query behaviour (high)

No event in a partial window is unknown; no event in a complete window means only that no interaction of the coded types was recorded. Missing, partial and complete-empty are distinct states.

**Requirement:** Query and summary APIs retain completeness. Define overlapping windows and multiple-window aggregation. Never convert absence in a partial window into a negative.

### EVD-04 — Observation comparability is narrower than pair equality (high)

Observation summaries group by pair, construct, protocol, method and sample interval. Reports carry observer identity, effort and event-time uncertainty.

**Requirement:** Define comparability, duplicate-report identity, repeated-observer policy, effort units, overlapping samples and uncertainty-bound inclusivity. Do not calculate observer reliability or exposure-normalised rates without a separately approved statistical model.

### REG-01 — Registry chronology is producer-local (high)

Group and relationship registries have independent event sequences and reject time regression within their own ledgers. The adapter preserves producer-local sequence and does not create cross-stream chronology.

**Requirement:** Same-tick events from different streams remain unordered unless an explicit model-supplied causal/phase relation exists. Storage and presentation sorting is not chronology.

### REG-02 — Event identity requires run and producer-instance scope (high)

The adapter's composite identity is (run_id, producer_stream_id, producer_sequence). Sequence counters restart with new producer instances; class name alone is not a unique stream identity.

**Requirement:** A run coordinator allocates stable producer-stream IDs per producer instance. If context is unavailable, identity is explicitly local/ephemeral. Do not use an unseeded random UUID while claiming deterministic identity.

### REG-03 — Relationship adaptation needs matching episode data (medium)

Relationship events do not carry the directed flag. The adapter needs the matching episode snapshot to obtain it.

**Requirement:** Accept consistent immutable event/episode snapshots from the same ledger. Missing or mismatched references fail atomically. Directedness is copied, never inferred from endpoint order.

### REG-04 — Source transition atomicity differs from downstream delivery durability (high)

Registry operations must leave state, event history and ID counters unchanged on rejection. That does not guarantee exactly-once delivery to an external sink.

**Requirement:** Specify source transition atomicity separately from sink durability. If retry is required, define an outbox and idempotency key. Never claim exactly-once delivery without durable idempotency.

### H0-01 — H0 is a supplied-data ledger, not an endogenous process (high)

H0 records scenario-supplied data. It must not infer interests, participation, coordination, fulfilment, group formation or mutate the persistent group registry/resources.

**Requirement:** Keep deterministic immutable construction, detached input snapshots and explicit provenance. Any endogenous mechanism is a separate module and scientific decision.

### H0-02 — Status vocabularies and event boundaries remain provisional (high)

The H0 draft leaves status labels opaque pending controlled vocabularies. It also leaves boundary-event and interval-duration conventions requiring decisions.

**Requirement:** Decide opaque labels versus enumerations per field; whether an event at interval start is allowed; whether an event at exclusive end is rejected; positive-duration rules per record type; and aggregate-all versus fail-fast validation. Do not impose one state machine across record families.

### H0-03 — Contribution and distribution arithmetic must not be inferred (high)

Commitments and contributions are separate. A contribution's optional commitment reference does not establish fulfilment. Units are not implicitly converted; unknown distribution is not zero.

**Requirement:** Preserve declared values/units; reject non-finite numbers and booleans; do not aggregate incompatible units or infer fulfilment/partial allocation.

### GROUP-01 — Group and party lifecycle is coherent but operationally incomplete (medium)

The design distinguishes persistent groups from temporary parties, allows concurrent group memberships, and prohibits implicit changes from location, household or interaction. Death, migration and demographic integration are deferred.

**Requirement:** Keep demographic effects outside the initial registry contract. Add a later integration contract for death, migration, adoption and household transfer. Decide whether registry tick monotonicity is local or coordinated by the run command stream.

### XDOM-01 — Cross-ledger references need typed namespaces (high)

Raw string IDs may identify individuals, groups, parties, episodes, observers or external stakeholders depending on field.

**Requirement:** Preserve simple external IDs if useful, but every cross-ledger reference declares entity type and namespace and resolves against the correct registry/snapshot.

## 4. Proposed event envelope and chronology contract

Retain the existing rule that no arbitrary cross-producer order is imposed.

- simulation_time is the source model tick with explicit unit.
- producer_sequence is local to one producer stream.
- recorded_at, if present, is wall-clock recording time.
- source_time, if present, is evidence/source time.
- Same-tick events from different streams are unordered unless an explicit relation is supplied.
- Causal references are optional and only recorded when supported.
- Storage/UI sorting is presentation or serialization order, never execution chronology.

| Field | Requirement |
|---|---|
| event_id | Composite (run_id, producer_stream_id, producer_sequence) |
| run_id | Required owning run |
| producer_stream_id | Stable identity for producer instance within run |
| producer_sequence | Positive, increasing within stream; source value preserved |
| event_type_id | Stable namespaced catalogue ID |
| schema_version | Payload schema version |
| record_class | Occurrence, state transition, input/evidence, derived observation, diagnostic or operational |
| provenance_kind | Model-generated, scenario-supplied, external, observed, derived or diagnostic |
| simulation_time / time_unit | Conditional; copied without implicit conversion |
| source_time | Conditional evidence time with own precision/unit |
| recorded_at | Optional wall-clock time, clearly distinguished |
| entity_refs | Typed entity references |
| causal_refs | Optional explicit causal/trigger/parent relations |
| payload | Typed, versioned event-specific data |

Candidate service operations: validate_event_record(record, catalogue); append_record(record) with idempotency by event identity; query_records(run_id, filters, explicit_order_policy); flush/close only after sink durability is decided. Recording selection is run configuration; display filters cannot recover unrecorded types. No global recording default is assumed.

## 5. Decisions required before implementation readiness

1. Can interaction windows overlap for the same dyad? If yes, how do events map to windows?
2. Are observation reports comparable only on exact sample interval, or is an overlap rule justified?
3. Which H0 fields retain opaque status labels, and which need controlled vocabularies?
4. Confirm half-open interval and event-boundary rules for every H0 record family.
5. Should validation collect all independent issues or fail on the first?
6. Does a run coordinator serialize registry commands and own same-tick order, or does each registry reject tick regression?
7. Is an in-memory event log sufficient initially, or is durable runtime persistence required?
8. What capture default applies to a new run? No default is currently approved.
9. Which actually implemented mechanisms qualify for the initial significant-event inventory?
10. Which ledgers may reference external/non-individual actors, and how are namespaces declared?

## 6. Candidate implementation tasks after approval

- EVD-T01: Document interaction summaries as coded positives, not behavioural frequency; add denominator tests.
- EVD-T02: Finalise observation comparability and effort units; add overlap, repeated-observer and uncertainty-boundary tests.
- REG-T01: Add run-owned producer-stream ID allocation and persistence.
- REG-T02: Define typed event envelope, catalogue schema version, payload validation and entity-reference validation.
- REG-T03: Add outbox/idempotency only after delivery durability is decided.
- H0-T01: Finalise status vocabularies and interval/event boundaries; reconcile contract and test matrix.
- H0-T02: Enforce detached deep immutability and numeric/unit validation on every construction path.
- GROUP-T01: Add property-based lifecycle and cross-ledger reference tests; preserve no-inference boundaries.
- XDOM-T01: Define typed entity references and namespace validation without forcing every ledger into one generic schema.
- LOG-T01: Build source-producer-to-catalogue inventory, marking entries implemented/proposed/deferred.
- LOG-T02: Specify append/query/durability API after owner decisions.

## 7. Explicit non-decisions

No relationship or affiliation inference is approved. H1 remains experimental; H0 remains explicit-input only. No global total event order or causality is invented. No recording default, storage technology or UI is selected. An event sink must not change model state, scheduler choice, ordering or RNG outcomes. This is a review proposal, not implementation authorisation.
