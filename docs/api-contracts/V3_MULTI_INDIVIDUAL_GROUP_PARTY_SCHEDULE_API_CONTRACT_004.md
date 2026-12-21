# V3 Multi-individual Synthetic Group/Party Schedule API Contract — API-04

**Status:** Draft engineering contract; no scientific mechanism accepted.  
**Date:** 21 December 2026  
**Implementation:** `social_group_scenarios.py`, `social_group_schedule_diagnostics.py`

## 1. Purpose

API-04 specifies deterministic synthetic multi-individual schedules and descriptive party diagnostics. It extends the Phase 1 registry without changing the meaning of persistent group membership or temporary party participation.

## 2. Public interfaces

### `scenario_catalogue() -> tuple[str, ...]`

Returns five scenario IDs in stable order:
- `changing-parties-persistent-community`
- `sparse-party-participation`
- `cross-group-party-with-outsider`
- `persistent-affiliation-rare-party-overlap`
- `repeated-party-without-group`

No input, mutation, randomness, or external state.

### `build_scenario(scenario_id: str) -> GroupRegistry`

Builds a fresh in-memory registry from the named immutable plan. Invalid/blank/non-string IDs and unknown scenario IDs raise `ValueError`. Every call returns a distinct registry with deterministic identifiers, events and memberships. The builder uses only public registry operations.

### `party_size_series(registry, party_id, ticks) -> tuple[(tick, size), ...]`

Returns the active roster size at each requested tick in the caller's tick order. Unknown parties and invalid ticks raise `ValueError`. Empty tick input returns an empty tuple. Ticks must be non-negative integers (booleans excluded) and non-decreasing.

### `individual_party_presence(registry, individual_ids, ticks)`

Returns a stable tuple of `(individual_id, ((tick, present), ...))` records. Presence means membership in at least one recorded party at that tick. It does not mean social isolation when false. IDs must be non-empty strings and unique; invalid IDs/ticks raise `ValueError`. Unknown but syntactically valid individual IDs return false for every tick because the registry does not expose a public individual catalogue.

### `party_roster_turnover(registry, party_id, ticks)`

Returns immutable `RosterTurnover(from_tick, to_tick, jaccard_similarity)` records for adjacent requested ticks. Similarity is intersection/union of the two explicit rosters. It is 1.0 for identical non-empty rosters, 0.0 for disjoint rosters or one empty roster, and `None` only when both rosters are empty. Fewer than two ticks returns an empty tuple. Unknown party and invalid/descending ticks raise `ValueError`.

## 3. Invariants and state changes

- Persistent group memberships and temporary party memberships remain separate histories.
- Party creation/join/leave/closure never creates, closes or alters group membership.
- A person outside all recorded parties remains representable.
- Parties may contain members of different groups and people with no group membership.
- Repeated temporary party participation does not create persistent group membership.
- Scenario building is deterministic and creates a fresh registry on every call.
- Diagnostics are pure and do not mutate registry state.
- Roster and scenario order is deterministic.

## 4. API-01 verification

API-01 applies to public signatures, validation, deterministic outputs, errors, state changes and side effects. Resource accounting and RNG reproducibility are not applicable: these fixtures are deterministic data builders and diagnostics, not stochastic/resource-consuming mechanisms.

## 5. Scientific exclusions

These scenarios are stipulated structural counterexamples, not empirical representations of any species or population. Not being in a recorded party is not evidence of social isolation; missing observation is not a negative social interaction. Jaccard roster similarity is a transparent descriptive statistic, not a validated cohesion or affiliation measure. No group-boundary inference, fission, merger, causal mechanism or scientific threshold is implemented.

## 6. Test and CI requirements

The focused suite must verify each archetype, group/party separation, outsider and cross-group participation, time outside parties, deterministic rebuilds, roster size/turnover, validation and pure diagnostics. The dedicated V3 prototype CI must run the new tests and enforce 100% line and branch coverage for the new modules, alongside existing registry tests and repository regression checks.
