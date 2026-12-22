# API-01 — V3 Explicit-Input Collective-Action H0 Contract 001

**Status:** Draft API under implementation review; PR #49 accepted the conceptual H0 baseline, but exact fields, signatures and unresolved operational conventions remain provisional  
**Proposed module:** `implementations/python/src/collective_action_h0.py`  
**Design source:** `docs/research-direction/V3_EXPLICIT_INPUT_COLLECTIVE_ACTION_BASELINE_H0_DESIGN_001.md`  
**Scope:** Validate, preserve and describe scenario-supplied interest-group and collective-action records. No endogenous behaviour.

## 1. Contract purpose

This contract proposes a deterministic data-layer boundary for H0. It does not implement or infer group formation, interests, mobilisation, participation, coordination, contributions or outcomes. It must remain possible to replace this representation without changing the scientific meaning of the input scenario.

The proposed module is separate from `social_groups.py`. The existing registry remains responsible for persistent SocialGroup and Party affiliation. H0 records interest-group organisation and bounded collective-action episodes; it must not mutate the group/party registry.

All names and signatures below remain provisional. PR #49 accepted the conceptual H0 boundary as the basis for implementation; this contract and the implementation choices must be reconciled before the prototype is promoted.

## 2. Proposed immutable input records

The minimum proposed record families are:

| Record | Candidate fields | Notes |
|---|---|---|
| ActorRef | actor_id | Reference to an existing Individual or declared external actor; initial policy is individual-only |
| InterestGroupInput | group_id, description, provenance | Explicitly supplied identity; no formation rule |
| InterestMembershipInput | membership_id, group_id, actor_id, start_tick, end_tick, provenance | Half-open interval candidate; independent of participation |
| InterestClaimInput | claim_id, group_id, description, actor positions/support, valid interval, provenance | Actor-level position is optional and must not be inferred |
| EpisodeInput | episode_id, objective, issue_ref, related_group_ids, start_tick, end_tick, declared_status, provenance | Ad hoc episodes may have no group reference |
| ParticipationInput | episode_id, actor_id, participation_status, role_label, start_tick, end_tick, provenance | Explicit record; membership is not a precondition |
| CommitmentInput | commitment_id, episode_id, actor_id, description, expected_value, unit, due_tick, status, provenance | Promise/intent only; not delivery |
| ContributionInput | contribution_id, episode_id, actor_id, contribution_type, value, unit, tick, delivery_status, provenance, optional commitment_id | Typed; incompatible units remain separate; an explicit commitment link must resolve to the same actor and episode; no fulfilment is inferred |
| CoordinationEventInput | event_id, episode_id, sequence, tick, event_type, actor_ids, details, provenance | Explicitly ordered event history |
| OutcomeInput | episode_id, outcome_status, objective_result, tick, evidence_ref | Kept separate from distribution |
| DistributionInput | episode_id, stakeholder_id, effect_type, value, unit, status, tick, provenance | Missing/unknown effects are not zero |

The final record fields, optionality and whether any records should be combined remain unresolved. The table is a conceptual minimum, not a schema commitment.

## 3. Proposed public operations

| Operation | Proposed contract |
|---|---|
| `validate_scenario(scenario)` | Validate types, identifiers, references, intervals and ordering. Validate status vocabularies or status/event consistency only where a vocabulary and policy have been approved; until then, labels remain opaque non-empty strings and those semantic checks remain open. Return a deterministic validation result or raise the documented validation exception. No mutation. |
| `build_h0_ledger(scenario)` | Accept a valid scenario and return an immutable, normalised ledger preserving all supplied records and provenance. Reject invalid input before constructing a partial result. |
| `summarise_h0(ledger)` | Return deterministic descriptive counts and coverage diagnostics only. No causal or behavioural inference. |
| Read-only record properties | Return immutable snapshots in documented deterministic order. Caller mutation must not alter the ledger. |

The API may instead use a single constructor plus pure validation/summary functions. Exact signatures are open until reviewed.

## 4. Validation and semantic requirements

### 4.1 Identifiers and references

- IDs are non-empty strings and unique within their declared record namespace.
- Cross-record references must resolve.
- Reuse of an actor ID across distinct record types is expected; entity-type namespaces must not be conflated.
- An episode may reference zero, one or several interest groups.
- An actor may participate without membership in any related interest group.
- A member may have no participation record for an episode.
- Initial H0 scope is individual actors only. Organisational membership is deferred.

### 4.2 Time

- Model time is a non-negative integer tick; booleans are invalid.
- Candidate intervals are half-open `[start_tick, end_tick)`; null end denotes active.
- End tick must be strictly after start tick. The current prototype applies this positive-duration rule to every interval-bearing record (membership, claim, episode and participation); zero-duration intervals are rejected. This is a provisional representation choice pending review before promotion, not an accepted domain rule.
- Event ticks must be within the declared episode interval, subject to a documented rule for boundary events.
- Same-tick events require explicit sequence ordering. Input array order alone is not an accepted implicit order unless the contract expressly adopts it.

### 4.3 Episode status and events

- A formal consistency check between declared episode status and supplied event history is deferred: the accepted baseline does not define a controlled status vocabulary or transition policy.
- Until that policy is separately approved, status and event labels are opaque non-empty strings; H0 validates their representation and timing only, not semantic agreement.
- Missing intermediate events do not prove that a stage occurred.
- An episode can terminate before execution.
- A failed or withdrawn episode remains in the ledger.
- H0 does not assign reasons for failure, non-participation or non-delivery unless supplied as explicit scenario data.

The exact status vocabulary and transition constraints remain open. The contract must not hard-code an institutional or behavioural sequence that excludes legitimate variation.

### 4.4 Commitments, contributions and distribution

- Commitments and delivered contributions are distinct record types.
- A contribution may explicitly reference one commitment; if supplied, the reference must resolve and match the same actor and episode.
- The link is declarative only. H0 does not infer fulfilment, reconcile promised and delivered quantities, or allocate partial delivery across commitments.
- Partial, absent, disputed and unknown delivery statuses remain distinguishable.
- Quantified contributions require a value and declared unit; non-quantified contributions may be qualitative.
- No implicit unit conversion or cross-type summation.
- Distribution records distinguish zero, positive, negative and unknown only where the input supports those distinctions.
- Missing distribution records are not evidence of equal distribution or no effect.
- No parallel resource pool or household balance is created.

### 4.5 Determinism and mutation

- Validation and summaries are deterministic for identical input.
- No random-number generator is accepted or used by H0.
- Input objects are not mutated.
- Every public `H0Ledger` construction path validates its scenario and stores a detached, canonically ordered snapshot; direct construction must not bypass validation or ordering.
- The immutable ledger is not affected by later caller mutation of input containers.
- Invalid construction leaves no externally visible partial ledger.
- Output ordering is explicitly defined for every collection.
- Serialization and cross-run ID policy are outside this first contract unless required by a reviewed use case.

## 5. Error contract

The final implementation must document and test:
- invalid types and malformed identifiers;
- duplicate IDs;
- unresolved references;
- invalid intervals and event ordering;
- unknown status/type values where a controlled vocabulary has been approved; otherwise malformed/empty labels;
- inconsistent episode status/event history only after a controlled vocabulary and transition policy have been approved;
- incompatible or missing contribution units;
- invalid distribution values;
- attempted mutation of immutable outputs.

Errors should identify the offending record/field and fail before returning a partial ledger. Whether all validation errors are collected or the first error is raised is an open API decision.

## 6. API-01 applicability

| API-01 concern | H0 treatment |
|---|---|
| Input validation | Required for every record and cross-reference |
| Outputs | Immutable records and deterministic descriptive summaries |
| State changes | No mutation of simulation state or existing registries; construction returns a new ledger |
| Error behaviour | Explicit validation exception/result; no partial result on invalid input |
| Resource accounting | No resource balance changes; typed contributions are descriptive records only |
| Event recording | Explicit supplied coordination/event records; H0 does not generate behavioural events |
| Seeded reproducibility | Not applicable to deterministic H0 data handling; any later stochastic mechanism must define its own RNG contract |

## 7. Integration boundaries

- `social_groups.py`: read-only references to Individual IDs if available; no writes to SocialGroup, GroupMembership, Party or PartyMembership.
- Relationship and interaction ledgers: may be referenced as provenance in future, but must not be used to infer interests or participation.
- Observation evidence: may support provenance/coverage; it is not an episode or contribution ledger.
- Resource accounting: no V3 resource API is assumed by this contract. Any future material contribution or transfer integration requires a separate ownership decision and explicit API boundary.
- Existing V2 model code is not a substitute for a V3 resource-accounting contract and must not be modified to support H0.

## 8. Acceptance gates

Before promotion of this prototype into the integration branch:
1. Confirm that the implementation remains within the H0 conceptual boundaries accepted through PR #49.
2. Review the provisional record families, fields and individual-actor scope.
3. Resolve or explicitly defer status/event consistency and interval-boundary semantics.
4. Approve the exact public API and error policy.
5. Complete the applicable test-matrix obligations, or explicitly record which remain deferred.
6. Verify read-only integration boundaries and that no V1/V2 source or frozen behaviour is affected.

The current PR #50 prototype is under review against these gates. Passing CI for the implemented slice does not mean the full API contract or test matrix is complete. Passing software tests does not establish empirical validity of any collective-action theory.


## 9. V3.0.1 acceptance disposition — 22 December 2026

The user has approved the V3.0.1 scientific boundary as a bounded deterministic explicit-input representation. The following contract matters are explicitly deferred beyond this release and are not implicit approvals of domain rules:

- Episode status/event consistency: no controlled vocabulary or transition state machine is defined; labels remain opaque non-empty strings.
- Commitment-to-delivery reconciliation: an optional commitment link is referential only and must resolve to the same actor and episode. Partial-delivery allocation, multiple deliveries and quantitative reconciliation remain outside scope.
- Zero-duration intervals: the current implementation rejects them under its positive-duration half-open interval convention. This is a prototype constraint only, not a universal scientific rule.
- Terminal-boundary records: coordination, outcome and distribution records may be placed at the episode end tick. This is a representation convention only.

Targeted property-based and integration coverage is documented in the test matrix. Passing tests establish only the specified software properties and do not validate causal or empirical claims.
