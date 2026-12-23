# V3.0.2 Initial Explicit Registry Event Catalogue Proposal

**Document ID:** V3-ARCH-EVENT-CATALOGUE-INITIAL-001  
**Date:** 23 December 2026  
**Status:** User-approved scope direction; proposed catalogue entries and schemas remain subject to technical review. No runtime logging implementation is authorised by this document.

## 1. Authority and scope

The user agreed that the first user-facing event log should include the explicit registry transitions currently recorded by the V3 group/party registry and relationship-episode ledger. This document translates that scope decision into a conservative initial catalogue proposal.

The approval is limited to making these explicit registry transitions eligible for the first event-history view. It does not approve:
- endogenous group formation, membership choice, relationship formation or dissolution mechanisms;
- automatic inference from observations or H0 evidence;
- any scheduler, global ordering rule, storage format, UI technology, buffering strategy or recording default;
- an assumption that a registry operation explains why a social arrangement arose.

The primary event-history view should label these entries **Explicit registry state change**. It must not label them as model-generated social behaviour.

## 2. Catalogue design rules

1. A successful operation that appends one registry event produces one corresponding catalogue occurrence.
2. A rejected/failed operation produces no successful state-transition event. Validation/error diagnostics, if later exposed, belong to a separate diagnostic channel.
3. Each catalogue type has a stable semantic identifier independent of the current Python enum/string spelling.
4. The existing implementation string is retained as a source mapping, not treated as the public identifier.
5. Entity references remain typed: individual, group, party, group membership, party membership and relationship episode are distinct.
6. A record's class, provenance and producer operation are separate:
   - `record_class = state_transition`
   - `provenance_kind` identifies who/what supplied the operation or assertion (for example scenario-supplied, external or unknown); it must not be guessed from the fact that a registry method appended the record.
   - `producer_operation` identifies the registry method that wrote the transition (for example `GroupRegistry.join_group`).
   - `producer_operation` is not a provenance category and does not imply endogenous behaviour.
7. The event time is the operation's supplied model tick. The registry's sequence is a producer-local recording order, not a universal cross-ledger order or causal claim.
8. One successful operation currently maps to exactly one registry event. No batching or event fan-out is implied.
9. Payloads must preserve optional reason/activity/evidence fields without interpreting their meaning beyond the source contract.
10. Catalogue coverage must be checked against the process/state-transition inventory, not only against existing producer code.

## 3. Initial catalogue entries

The stable identifiers below are proposed. They intentionally do not reuse implementation strings as the long-term public identity.

| Proposed event_type_id | Existing source value | Producer operation | Required typed references | Additional payload | Interpretation |
|---|---|---|---|---|---|
| `sds.registry.group.created` | `GROUP_CREATED` | `GroupRegistry.create_group` | group_id | — | Explicit creation of a group registry record. Not endogenous group emergence. |
| `sds.registry.group.member_joined` | `MEMBER_JOINED` | `GroupRegistry.join_group` | individual_id, group_id, membership_id | optional reason | Explicit opening of a group-membership interval. Not an inferred recruitment process. |
| `sds.registry.group.member_left` | `MEMBER_LEFT` | `GroupRegistry.leave_group` | individual_id, group_id, membership_id | optional reason | Explicit closure of a group-membership interval. Not an explanation of departure. |
| `sds.registry.group.dissolved` | `GROUP_DISSOLVED` | `GroupRegistry.dissolve_group` | group_id | — | Registry status changed to dissolved after the API's active-membership check. Does not establish disappearance of people, relationships, practices or identity. |
| `sds.registry.party.created` | `PARTY_CREATED` | `GroupRegistry.create_party` | party_id | optional activity (stored in the source event's `reason` field) | Explicit creation of a temporary party registry record. |
| `sds.registry.party.member_joined` | `PARTY_MEMBER_JOINED` | `GroupRegistry.join_party` | individual_id, party_id, party_membership_id | — | Explicit opening of party membership. |
| `sds.registry.party.member_left` | `PARTY_MEMBER_LEFT` | `GroupRegistry.leave_party` | individual_id, party_id, party_membership_id | — | Explicit closure of party membership. |
| `sds.registry.party.closed` | `PARTY_CLOSED` | `GroupRegistry.close_party` | party_id | — | Explicit closure of the party registry record after the API's active-participant check. |
| `sds.registry.relationship.started` | `RELATIONSHIP_STARTED` | `RelationshipEpisodeLedger.start_episode` | episode_id, source_id, target_id | relationship_type, evidence_ref; `directed` requires episode lookup because it is not copied into `RelationshipEvent` | External relationship assertion entered into the ledger. Not inferred relationship formation. |
| `sds.registry.relationship.ended` | `RELATIONSHIP_ENDED` | `RelationshipEpisodeLedger.end_episode` | episode_id, source_id, target_id | relationship_type, evidence_ref supplied to the end operation; `directed` requires episode lookup because it is not copied into `RelationshipEvent` | External relationship assertion closed in the ledger. Not an endogenous dissolution mechanism. |

The first eight entries originate in `social_groups.py`; the final two originate in `social_relationship_episodes.py`. Their current implementation source strings and producer methods were verified against the branch source on 23 December 2026.

## 4. Proposed common envelope and producer-specific sequence

The common event envelope should reuse the fields proposed in V3-ARCH-LOG-TIME-001. For this initial catalogue, the following are expected:

- `event_type_id`
- `schema_version`
- `record_class`
- `provenance_kind`
- `simulation_time` (the supplied non-negative integer tick)
- `time_unit` (must be supplied by run/model configuration; not inferred here)
- `producer_id` or equivalent producer-stream identifier
- `producer_operation` (registry method identifier)
- `producer_sequence`
- typed `entity_refs`
- event-specific payload

A run identifier and recording timestamp may be supplied by a future run/logging context. They are not currently supplied by these two registries and must not be fabricated by the catalogue adapter.

The group/party registry has one sequence across its group and party records. The relationship ledger has a separate sequence. Therefore:
- sequence values are comparable only within their own producer stream;
- equal-tick events from the two ledgers have no established relative execution order in the current source;
- a user-facing view may sort by tick and then display producer-local order, but must label cross-stream ties as unresolved or use a stable presentation-only tie-break that is not described as model chronology;
- a future unified event dispatcher could supply a global sequence, but adding one is a separate architecture/implementation decision.

## 5. Occurrence identity, multiplicity and retries

The current ledgers append exactly one record for each successful event-producing API operation. Their sequence is monotonic within a ledger instance. Relationship episode IDs are ledger-local integers; group and party membership IDs are separate counters; group and party IDs are supplied by callers.

A future logger must not assume these values are globally unique across runs or producer instances. A candidate record identity is a composite of run identity, producer-stream identity and producer-local sequence, but this remains a proposal until run and stream identity semantics are specified.

The current APIs are in-memory and do not define distributed retry/idempotency behaviour. The logger must not silently deduplicate two distinct successful operations merely because their payloads look alike. Nor should it claim retry safety that the producer does not provide.

## 6. User-facing presentation

The first event-history view should include these ten types as a distinct **Explicit registry state change** category, subject to the run's selected recording configuration.

Recommended display distinctions:
- group creation / dissolution;
- group membership joined / left;
- party created / closed;
- party membership joined / left;
- relationship episode started / ended.

Each entry should show its explicit-operation classification, producer operation and known provenance. Where the source of the operation is not available, provenance must be shown as unknown rather than inferred. Relationship records should expose the evidence reference. Optional reasons and party activity should be displayed as supplied text, not interpreted as causal explanations.

The evidence, derived-observation and software-diagnostic channels remain separate and must not be silently mixed into this category. The H0 `CoordinationEventInput` remains scenario-supplied evidence, not an event emitted by an H0 mechanism.

## 7. Tests specific to this initial catalogue

Add the following catalogue-specific cases to the general LOG-T01–T19 plan:

| Test | Expected evidence |
|---|---|
| REG-E01 | Each of the ten successful producer operations emits exactly one corresponding catalogue type. |
| REG-E02 | Every failed/rejected operation emits no successful state-transition record. |
| REG-E03 | Payload and typed entity references faithfully match the registry record, including optional fields. |
| REG-E04 | Registry group/party sequence is preserved within that producer stream. |
| REG-E05 | Relationship-ledger sequence is preserved within its separate producer stream. |
| REG-E06 | Equal-tick records across the two producer streams are not assigned a false global order. |
| REG-E07 | Group dissolution and party closure preserve their source preconditions and do not create inferred membership-leave events. |
| REG-E08 | Relationship start/end records preserve directedness, relationship type and the evidence reference applicable to that operation. |
| REG-E09 | Repeated legitimate operations across different entities/episodes remain distinct; no payload-based accidental deduplication occurs. |
| REG-E10 | User-facing output clearly labels these as explicit registry transitions, not endogenous social behaviour. |

## 8. Source limitations and unresolved decisions

This catalogue is limited to the two reviewed producers. It does not establish that the full V3 model-process inventory is complete or that these are the only significant events in future model versions.

Before implementation, the project still needs to settle:
1. the run/producer-stream identity and event-ID contract;
2. how the user-facing view presents unresolved cross-producer same-tick ordering;
3. whether evidence records and derived observations appear in adjacent views or a common interface;
4. the default recording mode and whether selection can change during a run;
5. storage, export, buffering, flush, shutdown and failure semantics;
6. the final event schema and compatibility policy;
7. disabled-path overhead acceptance after baseline measurement.

No numerical performance threshold is proposed here.

## 9. Governance

This document records the user's approval of the **scope direction** for the initial user-facing event history and proposes the first ten catalogue entries. It does not itself authorise code changes. Implementation should begin only after the catalogue schema, producer adapter boundary, event identity and cross-producer ordering treatment are reviewed and approved.



## 10. Provenance clarification

The registry operation is the producer of the record, but it is not necessarily the origin of the information that caused the operation. For example, a scenario loader may call `join_group` using a scenario-supplied membership assertion; an external data import may call `start_episode` using an evidence reference. The catalogue adapter must preserve this distinction. If the caller/origin metadata is unavailable, it must report unknown provenance rather than label the record model-generated. The producer operation belongs in a separate field.


## 11. Source-record fidelity corrections — 23 December 2026

The source-level adapter mapping has been checked against the actual dataclasses:

- The relationship event field is named `episode_id`, not `relationship_episode_id`; endpoint fields are `source_id` and `target_id`, not `source_individual_id` and `target_individual_id`.
- `RelationshipEvent` does not itself carry `directed`. The corresponding `RelationshipEpisode` does. A read-only adapter can resolve direction by episode ID from the same ledger snapshot, but this creates a dependency on the episode record being available. Alternatively, the producer event dataclass could be extended to carry direction; that would be a source/API change requiring its own contract and tests. Do not claim direction is directly present in the current event record.
- Party activity is written into `RegistryEvent.reason` by `create_party`; the adapter should expose it as an activity field for the party-created catalogue event while retaining the source-field mapping.
- The current relationship ledger docstring explicitly says relationship assertions are supplied by an external process or dataset. That supports external provenance for these records, subject to retaining the actual evidence reference. Group/party operation origin is not carried in `RegistryEvent`; provenance must be unknown unless caller context is supplied.

These corrections supersede any inconsistent field names or claims in the earlier table. They do not change the ten approved scope entries.

## 12. Ordering decision

The user has explicitly agreed that no arbitrary order is to be imposed. Same-tick events from different producer streams remain unordered relative to each other. Producer-local sequence is retained only within its own stream. Any stable row ordering used for display or serialization is presentation/serialization metadata, not model chronology. See `V3-ARCH-EVENT-ORDER-ID-001`.
