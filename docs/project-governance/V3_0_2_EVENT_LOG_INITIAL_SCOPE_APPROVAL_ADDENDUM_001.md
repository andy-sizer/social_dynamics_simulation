# V3.0.2 Event-Log Initial Scope Approval — Governance Addendum

**Document ID:** V3-GOV-LOG-INITIAL-001  
**Date:** 23 December 2026  
**Status:** Records an explicit user-approved scope direction; technical details remain proposed.

## 1. User decision

The user explicitly agreed with the recommendation that the first user-facing event log include the explicit registry transitions already recorded by the V3 group/party registry and relationship-episode ledger.

This approval covers the initial scope direction:
- group created, member joined, member left, group dissolved;
- party created, party member joined, party member left, party closed;
- relationship episode started and ended.

## 2. Meaning and boundary

These are explicit registry state transitions. They are not approved as endogenous social-process mechanisms, nor do they explain why the represented group, membership or relationship came into existence or ended.

H0 scenario-supplied records, interaction/observation evidence, derived summaries and software diagnostics remain separately classified. In particular, H0 CoordinationEventInput is not reclassified as a model-generated event.

## 3. Technical status

The ten proposed stable catalogue IDs, producer mappings, payloads, identity constraints, producer-local ordering limitations and test cases are specified in:

- `docs/architecture/V3_0_2_INITIAL_EXPLICIT_REGISTRY_EVENT_CATALOGUE_PROPOSAL_001.md` (V3-ARCH-EVENT-CATALOGUE-INITIAL-001)
- `docs/public/V3_0_2_FIRST_EVENT_LOG_EXPLAINED_001.md`

The technical catalogue remains a proposal. The user has approved the scope direction, not the final schema, global event identity, cross-producer ordering solution, recording defaults, storage, buffering or implementation.

## 4. Next gate

Before implementation, complete technical review of:
1. event identity across runs and producer streams;
2. cross-producer same-tick ordering and display;
3. schema and provenance vocabulary compatibility;
4. producer adapter boundaries and failure semantics;
5. the recording configuration contract and disabled-path guarantees.

No code change, PR merge, scheduler choice or release is authorised by this addendum.

## 5. Document-control note

This addendum is intended to be incorporated into the Decision and Requirements Register and Master Document Register at their next controlled update. Until those register files are updated and read back, this addendum is the direct record of the user decision and the related proposal references.
