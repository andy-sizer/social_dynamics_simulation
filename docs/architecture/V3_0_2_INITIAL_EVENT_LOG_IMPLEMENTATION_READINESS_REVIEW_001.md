# V3.0.2 Initial Event Log — Implementation Readiness Review

**Document ID:** V3-ARCH-EVENT-IMPLEMENTATION-READINESS-001  
**Date:** 23 December 2026  
**Status:** Design review; implementation remains gated.

## 1. Current position

The user has approved inclusion of the ten existing explicit registry transitions in the first user-facing event history. The source audit confirms that the two registry modules are the only current V3 Python source modules identified as appending lifecycle/state-transition event records. The other V3 modules in the source directory hold inputs, evidence, scenarios or derived diagnostics; V2.0.4 modules are excluded.

The proposed catalogue is therefore sufficiently grounded to proceed to technical contract review. It is not yet an implementation-ready logging architecture.

## 2. Readiness assessment

| Area | Current position | Gate |
|---|---|---|
| Initial event scope | User-approved: eight group/party and two relationship transitions | Satisfied for scope direction |
| Semantic classification | Explicit registry state transition, not endogenous social behaviour | Proposed wording should be confirmed in final schema |
| Producer mapping | Exact methods and current event strings verified | Satisfied for initial source mapping |
| Payload content | Source fields identified | Final schema/version policy required |
| Event identity | Producer-local sequences exist; run/stream identity does not | Unresolved |
| Cross-producer ordering | Separate sequences; same-tick cross-stream order is unknown | User-facing ordering policy required |
| Provenance | Source registry operation and external relationship evidence identified | Final vocabulary and field mapping required |
| Recording selection | All/selected/none requirement defined conceptually | Configuration API/default unresolved |
| Disabled path | Lazy/no-output requirement and tests proposed | Implementation and benchmark evidence required |
| Output durability | Failure, buffering, flush and incomplete-log concepts documented | Sink policy unresolved |
| User inspection | First view scope proposed | Interface and export design unresolved |
| Verification | LOG-T01–T19 plus REG-E01–E10 proposed | Tests not implemented |

## 3. Important source-level constraints

### 3.1 Registry stream ordering

The group/party registry has one sequence shared by its group and party records. The relationship episode ledger has a separate sequence. Both store simulation ticks, but the current code has no shared sequence across the two producers.

The logger must not manufacture a global chronology from these independent counters. A global order would require a new shared dispatcher/clock or another explicit ordering mechanism and could affect architecture and scheduler integration.

### 3.2 Event identity

The registry sequence is only unique within a registry instance. Relationship episode IDs and membership IDs are ledger-local counters. None is guaranteed to be unique across runs or producer instances.

A composite identity based on run ID, producer-stream ID and producer-local sequence is a reasonable candidate, but the run/stream lifecycle and persistence rules need definition before this can be treated as a contract.

### 3.3 Event semantics

- `GROUP_CREATED` records an explicit registry operation; it is not a group-emergence mechanism.
- `GROUP_DISSOLVED` is permitted only after the current API's active-membership check. It does not imply that associated people or relationships disappear.
- Party creation/closure and membership transitions have analogous registry-level meaning.
- Relationship start/end entries record externally supplied relationship assertions with evidence references; they do not infer relationships from interactions, co-presence, kinship or group membership.
- The relationship end record carries the evidence reference supplied to the end operation, replacing the episode snapshot's previous evidence reference. The event adapter must preserve the event record's evidence reference, not silently substitute the start evidence.

## 4. Recommended next design decision

**Recommendation:** Do not add a global ordering mechanism solely to make the first log appear totally ordered. For events from different producer streams at the same simulation tick:
- show the shared simulation tick;
- preserve each producer's local sequence;
- explicitly label their relative order as **not established**;
- if the interface requires a deterministic visual sort, use a stable presentation-only tie-break (for example, event type ID) and disclose that it is not model chronology.

This is faithful to the source and avoids making a display requirement into a scientific or scheduler rule.

## 5. Implementation boundary

The next safe engineering step, after the ordering and identity contracts are accepted, is a thin adapter layer that converts the two existing registry event records into the stable catalogue envelope. It should not modify the registries' social semantics or introduce a global scheduler.

The adapter can be tested against producer records without yet choosing a persistent storage technology or final UI. However, the user-facing run configuration, disabled-path semantics and output failure policy must be specified before claiming the complete user logging requirement has been implemented.

No code is changed by this review. No logging implementation, schema, storage, buffering, scheduler or PR merge is authorised here.
 

## 6. User ordering decision and refined readiness — 23 December 2026

The user explicitly agreed that the event log must not impose arbitrary order. Same-tick events from different producer streams remain unordered relative to each other. Producer-local sequence is retained within each registry stream only. A deterministic presentation/serialization order, if needed, is non-semantic and must never be represented as model chronology. The detailed proposal is V3-ARCH-EVENT-ORDER-ID-001.

The source mapping review also identified two important fidelity points:
- `RelationshipEvent` exposes `episode_id`, `source_id`, `target_id`, `relationship_type` and `evidence_ref`, but does not carry `directed`. Direction is available on the associated `RelationshipEpisode`; an adapter must resolve it from that record or the producer event API must be extended. The latter is a code/API change requiring a separate decision.
- Party activity is stored in `RegistryEvent.reason` by `create_party`. The adapter should map it to the catalogue's activity field without losing the source-field mapping.

The ordering principle is now settled. Event identity remains proposed as a composite of run ID, producer-stream ID and producer-local sequence; run and producer-stream lifecycle semantics still need approval. No global sequence should be added merely to facilitate display.

## 7. Adapter hardening correction — 24 December 2026

The first registry-event adapter implementation was hardened following static review. Relationship-event adaptation now validates the event tick against the associated episode boundary:
- `RELATIONSHIP_STARTED` must match `RelationshipEpisode.start_tick`.
- `RELATIONSHIP_ENDED` must match `RelationshipEpisode.end_tick`.
- An end event is rejected when the associated episode remains active (`end_tick is None`).

Three regression tests were added for mismatched start time, mismatched end time and an end event attached to an active episode. These checks validate consistency between the supplied event and episode records; they do not add a new social mechanism or alter the relationship ledger API.

The source and test changes were committed to `v3.0.2-scheduler-s10-s14-ci-refresh`. GitHub read-back confirmed both updated files and their new blob hashes. Execution of the expanded tests and Ruff checks remains pending because the ChatGPT Python execution allowance is exhausted and the repository's GitHub Actions compute allowance has been exhausted. No test pass is claimed for this correction. The adapter remains unmerged in the existing draft PR; no release or scheduler selection is implied.


## 8. Current-head static review and event-log integration boundary — 24 December 2026

The current adapter and test files were read back from commit `9755ffe8c7e32f23f7c790269baa76b888379cf6`. Static review found no definite mapping/source-fidelity defect. The current test file has 18 test functions and 27 cases by static enumeration; it has not been executed at this head. The prior 10-test connector-assisted pilot was an earlier source snapshot and does not verify this version.

The review identifies additional tests for producer tick monotonicity, sequence gaps, two instances of the same producer class with distinct stream IDs, and relationship-path invalid ticks. It also identifies a future coordinator requirement: avoid duplicate ingestion when adapters are called on repeated full snapshots, using per-stream acknowledged cursors or idempotent composite event identities.

The integration boundary proposal is `docs/architecture/V3_0_2_EVENT_LOG_INTEGRATION_BOUNDARY_PROPOSAL_001.md` (V3-ARCH-EVENT-LOG-INTEGRATION-001). It separates run context, producer registration, pure adapters, selection gate, sink and presentation responsibilities. It does not choose storage, UI, scheduler or recording defaults.

A refined source-channel classification confirms that `social_interaction_evidence.py`, `social_observation_evidence.py`, H0 scenario inputs and scheduler experiment traces are separate evidence/observation/diagnostic channels, not additional members of the initial ten-event registry catalogue.

**Status:** source review complete; execution acceptance and full event-log integration remain pending.
