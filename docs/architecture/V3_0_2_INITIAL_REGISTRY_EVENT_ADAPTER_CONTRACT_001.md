# V3.0.2 Initial Registry Event Adapter Contract Proposal

**Document ID:** V3-ARCH-EVENT-ADAPTER-001  
**Date:** 23 December 2026  
**Status:** Proposed API contract for review. No implementation is authorised by this document.

## 1. Purpose and boundary

Define a thin, pure adapter boundary that translates the two existing registry event record types into the stable initial event catalogue. The adapter is a translation layer only. It must not:
- create or infer social events;
- change registry state or source records;
- impose cross-producer ordering;
- create a global sequence;
- write to storage, queues, files, databases or UI;
- apply recording-selection policy;
- consume model random numbers;
- mutate source event sequences or renumber filtered records.

Recording selection and output sinks belong to a separate logging service. This adapter should be independently unit-testable without a storage or UI choice.

## 2. Proposed inputs

### 2.1 Group/party adapter

Conceptual operation:

`adapt_group_registry_events(events, *, run_id, producer_stream_id, time_unit)`

Inputs:
- immutable snapshot/sequence of `RegistryEvent` records;
- caller-supplied non-empty `run_id`;
- caller-supplied non-empty `producer_stream_id`, unique for this GroupRegistry instance within the run;
- explicit `time_unit` from run/model configuration.

### 2.2 Relationship adapter

Conceptual operation:

`adapt_relationship_events(events, episodes, *, run_id, producer_stream_id, time_unit)`

Inputs:
- immutable snapshot/sequence of `RelationshipEvent` records;
- associated `RelationshipEpisode` records from the same ledger, indexed by `episode_id`;
- caller-supplied non-empty `run_id`;
- caller-supplied non-empty `producer_stream_id`, unique for this RelationshipEpisodeLedger instance within the run;
- explicit `time_unit` from run/model configuration.

The relationship adapter needs the episode snapshot because the current `RelationshipEvent` does not carry `directed`. It should validate that each event's episode ID resolves to a matching episode and obtain `directed` from that episode. It must not infer directedness from source/target ordering. If the episode is missing or mismatched, fail clearly rather than emit a partially false record.

The source APIs currently do not expose a run context. Requiring context as adapter arguments avoids inventing it. A future run coordinator may own these IDs; no such coordinator is assumed here.

## 3. Output envelope

Proposed immutable logical record:

| Field | Contract |
|---|---|
| `event_id` | Composite tuple `(run_id, producer_stream_id, producer_sequence)`. |
| `run_id` | Required caller-supplied run identifier. |
| `producer_stream_id` | Required caller-supplied producer-instance identifier. |
| `producer_sequence` | Copied unchanged from source event sequence. |
| `event_type_id` | One of the ten stable IDs in V3-ARCH-EVENT-CATALOGUE-INITIAL-001. |
| `schema_version` | Explicit initial schema version; exact version string remains to be assigned. |
| `record_class` | `state_transition`. |
| `provenance_kind` | `external` for relationship assertions as documented by their source module; `unknown` for group/party operations unless caller context provides a verified origin. |
| `producer_operation` | Registry method identifier corresponding to the event type. |
| `simulation_time` | Source event tick, copied without conversion. |
| `time_unit` | Required run/model configuration value, copied without inference. |
| `entity_refs` | Typed references for the event's affected entities/episode/membership. |
| `payload` | Event-specific structured values, preserving source meaning. |

No recording timestamp is required by this adapter. No global execution sequence or cross-stream ordering field is generated.

## 4. Exact field mappings

### Group and party registry

- Source `RegistryEvent.sequence` → `producer_sequence`.
- `RegistryEvent.tick` → `simulation_time`.
- `individual_id`, `group_id`, `party_id`, `membership_id`, `party_membership_id` → corresponding typed references where present.
- `reason` on group membership join/leave → payload `reason`.
- `reason` on `PARTY_CREATED` → payload `activity` (because `create_party` writes activity into this source field).
- `producer_operation` is mapped from the source event type to the corresponding method: create_group, join_group, leave_group, dissolve_group, create_party, join_party, leave_party or close_party.

The adapter must not add an individual reference to group creation/dissolution or party creation/closure when the source event does not carry one.

### Relationship episode ledger

- Source `RelationshipEvent.sequence` → `producer_sequence`.
- `tick` → `simulation_time`.
- `episode_id`, `source_id`, `target_id` → typed references using the existing source field identities.
- `relationship_type` and `evidence_ref` → payload.
- `directed` → resolve from the associated `RelationshipEpisode` using `episode_id`.
- `producer_operation` → start_episode or end_episode according to the source event type.
- Provenance is external, consistent with the relationship ledger's source-module contract; the specific evidence reference must remain intact.

For an end event, preserve the evidence reference on the `RelationshipEvent`, which is the evidence supplied to the end operation. Do not substitute the episode's original start evidence.

## 5. Identity and ordering

- `event_id` is composite identity, not chronology.
- Preserve producer sequence exactly, including gaps in a later filtered stream.
- Do not compare sequence values across producer streams.
- Do not combine adapter outputs into a semantically ordered list.
- A consumer may group by simulation tick. Same-tick records from distinct producer streams remain an unordered set.
- Any physical iteration order in a Python tuple/list, serialized file or UI is non-semantic. Consumers must not interpret it as cross-producer execution order.
- The adapter must not assign a synthetic global sequence.

## 6. Validation and failure

Reject invalid/missing run ID, stream ID or time unit. Reject unknown source event types. Reject non-positive/invalid producer sequence or negative/non-integer ticks if the source contract has been bypassed. For relationship records, reject missing or mismatched episode references. Never silently drop an event or fabricate missing fields.

The adapter should be deterministic and side-effect-free for the same source snapshots and context. It should not deduplicate distinct source events. It should not catch and suppress validation errors.

## 7. Verification

- One-to-one mapping: one source event produces exactly one output record.
- Mapping exhaustiveness: all ten source event types map exactly once; unknown types fail.
- Payload fidelity: optional reasons, party activity, evidence references and entity IDs are preserved.
- Relationship direction: taken from the matching episode, including ended episodes.
- Provenance: relationship external; group/party unknown unless verified caller metadata is available.
- Identity: same local sequence in separate streams yields distinct composite IDs.
- Determinism: repeated adaptation of identical inputs/context produces equal records.
- Non-mutation: source snapshots remain unchanged.
- Ordering: no cross-producer ordering is added; producer-local sequence is unchanged.
- Filtering: adapter itself does not filter or renumber; selection is a separate concern.

## 8. Open implementation questions

1. What run-ID format and lifecycle will the run coordinator own?
2. What producer-stream ID format/lifecycle will distinguish multiple registry instances in one run?
3. What exact schema-version identifier and typed-reference representation will be used?
4. Should the relationship source event dataclass be extended to carry `directed`, or is the read-only episode lookup accepted as the adapter contract?
5. Is the current `time_unit` available in the relevant run configuration, and which module owns it?

The recommendation is to retain the source API unchanged initially and resolve direction through the associated episode record. This avoids changing a public data type merely to make the adapter self-contained. If the user prefers event records to be independently self-contained, the source API extension can be considered separately.

## 9. Governance

This is a proposed adapter contract. It is not an implementation approval and does not choose storage, buffering, UI, scheduler, recording defaults or a numeric performance threshold.
