# API-03 — V3 Synthetic Affiliation Scenario Contract 001

**Status:** Draft diagnostic API contract.
**Module:** implementations/python/src/social_affiliation_scenarios.py
**Scope:** deterministic synthetic counterexamples for testing the limits of an association-only affiliation screen. No empirical inference and no group-membership mutation.

## 1. Public records

| Record | Fields | Contract |
|---|---|---|
| SyntheticPairScenario | scenario_id, description, association_by_opportunity, context_signals, kinship, persistent_affiliation_expected, expected_lesson | Frozen stipulated scenario definition |
| SyntheticScenarioResult | scenario, evidence, assessment, agrees_with_stipulated_affiliation | Frozen output combining stipulated conditions with policy result |

The scenario catalogue is deterministic, ordered, and returns six unique scenario IDs. Scenario conditions are annotations supplied by the fixture, not observed empirical data.

## 2. Public operations

| Operation | Inputs | Result | Side effects |
|---|---|---|---|
| counterexample_scenarios() | none | tuple of six SyntheticPairScenario records | none |
| run_counterexample_scenarios(policy=None) | optional RecurrentAssociationPolicy | tuple of six SyntheticScenarioResult records in catalogue order | builds private in-memory evidence ledgers; does not alter persistent group registry |

When no policy is supplied, the runner uses H1 with minimum_opportunities=3 and candidate_threshold=0.6. When a policy is supplied, it is used to assess every scenario. Scenario conditions remain unchanged by policy configuration.

## 3. Stipulated scenarios

1. Frequent incidental association without cooperation; affiliation absent.
2. Rare encounters with reciprocal cooperation; affiliation present.
3. Kinship with frequent association but no persistent affiliation.
4. Strong non-kin relationship with cooperation/care; affiliation present.
5. Persistent community tie with intermittent party co-participation; affiliation present.
6. Sparse social tie in a low-density network; affiliation present.

These are logical counterexamples, not claims about the frequency or typicality of real-world cases.

## 4. API-01 applicability

| Obligation | Treatment |
|---|---|
| Input validation | No external scenario inputs; optional policy is delegated to its validated implementation |
| Outputs | Frozen records and deterministic tuples |
| State changes | Only private ephemeral ledgers are constructed; no external state or group registry changes |
| Errors | Errors raised by a supplied policy propagate; no silent fallback |
| Resource accounting | Not applicable; no resource transactions |
| Event recording | Synthetic opportunities and observations are generated deterministically in memory |
| Seeded reproducibility | Not applicable; no RNG |

## 5. Invariants

- Scenario IDs are unique and order is stable.
- Scenario records and result records are immutable.
- Each scenario's association sequence maps to one opportunity per index/tick.
- Context signals and kinship annotations are not passed as evidence to H1.
- The comparison flag reports agreement with stipulated affiliation only; it is not empirical accuracy.
- The runner does not create, close, infer or mutate group memberships.

See AFF-SYN-001 through AFF-SYN-010 in the V3 test matrix. The dedicated CI workflow enforces 100% line and branch coverage for this module. The test gate validates implementation behaviour, not scientific validity.


## 6. Scope clarification

The fission-fusion and sparse-network entries are dyadic proxies, not multi-individual network simulations. They do not create parties, group membership intervals, party rosters, network density measures, or switching events. Their purpose is to expose a limitation of dyadic H1 screening. Structural tests require a separate multi-individual network/party fixture and contract.
