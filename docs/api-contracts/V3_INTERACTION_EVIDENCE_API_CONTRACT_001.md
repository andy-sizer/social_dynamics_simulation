# API-05 — V3 Typed Interaction Evidence Contract 001

**Status:** Draft experimental data-layer contract; no accepted affiliation or relationship inference.
**Module:** `implementations/python/src/social_interaction_evidence.py`
**Scope:** tick-resolution, binary dyadic interaction observations with directed positive codes.

## Observation unit and temporal resolution

API-05 is deliberately a **binary tick-level observation ledger**, not a full event-frequency ledger. Its observation unit is one canonical undirected dyad in one model tick. Exactly one `ObservationWindow` may exist for that dyad/tick.

For each ordered actor/target pair, interaction type and tick, at most one event may be recorded. The event therefore means that at least one instance of that coded interaction was observed in that direction during the dyad/tick window. It does **not** represent an individual occurrence, duration, intensity, or count of repeated occurrences. Repeating the same coded interaction in the same direction during the same tick is intentionally rejected. Distinct interaction types and the reverse direction remain separately recordable.

This resolution is suitable only for tick-level presence/absence analysis. Research questions requiring repeated-event frequency, duration, intensity, multiple sessions within a tick, or event-level timing require a separately specified event-ledger API and must not interpret API-05 counts as event frequencies.

## Entities and records

- `ObservationWindow(pair, tick, complete)`: one observed dyad and tick. Pair identity is canonical and undirected. `complete=True` means the observation window was sufficiently complete for the protocol to interpret the absence of a coded event as “no coded event recorded in this window”; it does not mean no relationship exists. `complete=False` means a window was partial.
- `InteractionEvent(event_id, actor_id, target_id, tick, interaction_type)`: one binary positive code for an ordered actor/target/type/tick combination, with monotonically assigned ledger-local ID. Direction is preserved; pair aggregation is symmetric.
- `InteractionCount(pair, interaction_type, count)`: deterministic count of positive dyad/tick codes aggregated across the ledger. It is **not** a count of repeated behavioural occurrences, a rate, or a tie-strength estimate.

Interaction types are separate categorical streams: cooperation, care, conflict, avoidance, neutral association. No type is presumed positive, negative, affiliative, or equivalent across species without operational definitions.

## Public operations

| Operation | Contract |
|---|---|
| `record_window(first_id, second_id, tick, complete=False)` | Validate distinct non-empty IDs, non-negative integer tick, boolean completeness, and one window per canonical dyad/tick; append immutable window. |
| `record_interaction(actor_id, target_id, tick, interaction_type)` | Require valid distinct IDs, valid tick/type, and a previously recorded dyad/tick window. Reject duplicate same-direction/same-type code at same tick; allow distinct types and reverse-direction codes. Append immutable code. |
| `windows`, `events` | Return immutable tuple snapshots. |
| `counts()` | Return sorted undirected dyad/type counts of positive tick-level codes, retaining direction in the underlying records. Not an event-frequency or rate calculation. |
| `complete_windows_without_events()` | Return complete observation windows with no coded event of any type. Partial windows and missing windows are not returned. |

## Measurement and interpretation safeguards

1. No observation window means missing observation, not absence of interaction.
2. A partial window with no coded event means unknown/insufficient observation, not a negative observation.
3. A complete window with no coded event means only that no event from the current codebook was recorded in that window.
4. Multiple interaction types and reverse-direction codes can occur within one dyad/tick window; repeated same-direction/type occurrences are collapsed to one positive code by design.
5. Actor/target direction is retained; pair-level descriptive counts canonicalise dyad identity.
6. API-05 does not identify multiple observation sessions within a tick. It must not be used to compare session-level event frequencies.
7. Observer, method, protocol, sampling interval, effort, event-time uncertainty and independent-report disagreement are recorded separately by API-07 (`social_observation_evidence.py`). API-07 preserves this provenance but does not normalise rates, adjudicate disagreement, or establish observer reliability. Its reports are not silently merged into API-05 codes.
8. Any future event-rate analysis requires an explicitly justified exposure denominator, compatible effort units/protocols, a sampling design, and a separate reviewed analysis contract. API-05 `counts()` is not that rate.
9. Interaction codes do not create, close, or modify social groups, group memberships, parties, households, or settlements.
10. This API does not estimate tie strength, infer persistent relationships, infer community boundaries, or implement causal mechanisms.
11. Event IDs are ledger-local; persistence, cross-run IDs and temporal decay are deferred.

## API-01 applicability

Inputs, immutable outputs, append-only state changes, error paths, event provenance and atomic rejection are covered. Resource accounting and RNG are not applicable to this deterministic evidence ledger.

## Acceptance gate

Review the event codebook and observation completeness semantics before using the ledger in a scientific model. Property-based lifecycle tests and cross-module integration tests remain required before this API is considered stable. Any change from binary tick-level codes to repeated event records requires a separately versioned contract and migration/test plan.
