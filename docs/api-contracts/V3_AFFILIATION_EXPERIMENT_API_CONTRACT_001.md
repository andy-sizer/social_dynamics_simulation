# API-02 — V3 Affiliation Experiment Contract 001

**Status:** Draft experimental API contract; H1 is not an accepted scientific mechanism.
**Module:** implementations/python/src/social_affiliation_experiments.py
**Scope:** deterministic dyadic encounter-opportunity and association evidence; replaceable assessment policies. No group-membership inference or mutation.

## 1. Public data records

| Record | Fields | Contract |
|---|---|---|
| EncounterOpportunity | pair, tick | Canonically ordered two-person dyad and non-negative integer tick |
| AssociationObservation | pair, tick, associated | Exactly one boolean observation for a previously recorded opportunity |
| PairEvidence | pair, opportunity_count, observation_count, association_count, association_rate, observation_coverage | Deterministic summary separating exposure, observed sample, positive observations and missingness |
| AffiliationAssessment | pair, score, candidate, rationale | Policy-specific dyadic assessment; never a group-membership command |

Records are frozen dataclasses. Pair identity is symmetric and canonicalised lexicographically.

## 2. Public operations

| Operation | Inputs | Result | Errors / side effects |
|---|---|---|---|
| AffiliationExperiment() | none | empty ledger | no external side effects |
| record_opportunity(first, second, tick) | distinct non-empty IDs; non-negative integer tick | None | ValueError for invalid IDs/tick or duplicate dyad/tick; appends one opportunity only on success |
| record_association(first, second, tick, associated=True) | existing same-dyad/same-tick opportunity; boolean associated | None | ValueError if no matching opportunity, duplicate observation, invalid IDs/tick or non-boolean; appends only on success |
| opportunities | none | immutable tuple snapshot | no mutation |
| observations | none | immutable tuple snapshot | no mutation |
| evidence() | none | sorted tuple of PairEvidence | deterministic; missing observations excluded from association-rate denominator |
| compare(policies) | ordered tuple of AffiliationPolicy implementations | ordered policy-name/assessment tuples | policy order and canonical pair order retained |

At most one opportunity and one association observation may be recorded for a dyad at a given tick. An opportunity without an observation is missing data; it is not silently classified as non-association. An explicit associated=False observation is a negative observation.

## 3. Evidence calculation

For each dyad:
- opportunity_count = all recorded encounter opportunities.
- observation_count = opportunities with an explicit true or false association observation.
- association_count = explicit positive association observations.
- association_rate = association_count / observation_count; it is None when observation_count is zero.
- observation_coverage = observation_count / opportunity_count.

Thus missing observations affect coverage, not the association rate. A zero-observation dyad has undefined association rate, not a zero rate. The current event API guarantees every observation matches exactly one opportunity.

## 4. Policy contract

An AffiliationPolicy exposes a stable name and assess(PairEvidence) -> AffiliationAssessment.

- H0 ExplicitMembershipBaseline always returns score 0 and candidate false. It makes no inference.
- H1 RecurrentAssociationPolicy validates a positive integer minimum_opportunities and a numeric threshold in [0, 1]. For backward-compatible naming, minimum_opportunities is the minimum number of *observed* opportunities required for screening. Below that minimum, score is zero and candidate false. With sufficient observations, score equals association_rate and candidate is true when the threshold is met. Zero observations cannot be assessed as zero association.

H1's score is a screening statistic, not a calibrated probability, validated social-tie strength, or group-membership inference. Its current specification omits temporal decay, sampling-effort correction, uncertainty and behaviour-type distinctions.

## 5. API-01 applicability

| Obligation | Treatment |
|---|---|
| Input validation | IDs, dyad identity, ticks, duplicate records, boolean observations and policy configuration validated |
| Outputs | Frozen records, immutable tuple snapshots, deterministic sorted evidence and policy results |
| State changes | Successful append-only ledger records; failed calls do not append |
| Errors | ValueError for invalid inputs and lifecycle constraints |
| Resource accounting | Not applicable; no resource transactions |
| Event recording | Opportunity and association records are the event ledger |
| Seeded reproducibility | Not applicable; deterministic and no RNG |

## 6. Invariants and tests

- A dyad contains two distinct, non-empty individual IDs.
- Pair ordering does not alter identity.
- Ticks are non-negative integers; booleans are rejected.
- Each dyad/tick has at most one opportunity and one association observation.
- An observation must refer to a recorded opportunity.
- Missing observation is distinct from observed non-association.
- Association rate uses observed opportunities only; coverage reports observed/opportunity ratio.
- Zero observations yield association_rate=None and coverage=0.0.
- Evidence and policy outputs are deterministic for a fixed ledger and policy configuration.
- Policy assessment never changes the persistent group registry.
- Failed operations leave ledger contents unchanged.

See AFF-UT-001 through AFF-UT-022 in the V3 test matrix. Property-based and empirical validation remain future work.
