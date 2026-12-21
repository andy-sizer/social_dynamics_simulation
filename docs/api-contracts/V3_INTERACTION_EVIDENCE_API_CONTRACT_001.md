# API-05 — V3 Typed Interaction Evidence Contract 001

**Status:** Draft experimental data-layer contract; no accepted affiliation or relationship inference.
**Module:** `implementations/python/src/social_interaction_evidence.py`
**Scope:** time-stamped observation windows and directed dyadic interaction events.

## Entities and records

- `ObservationWindow(pair, tick, complete)`: one observed dyad and tick. Pair identity is canonical and undirected. `complete=True` means the observation window was sufficiently complete for the protocol to interpret the absence of a coded event as “no coded event recorded in this window”; it does not mean no relationship exists. `complete=False` means a window was partial.
- `InteractionEvent(event_id, actor_id, target_id, tick, interaction_type)`: directed event with monotonically assigned ledger-local ID. Direction is preserved; pair aggregation is symmetric.
- `InteractionCount(pair, interaction_type, count)`: deterministic descriptive count, not a tie-strength estimate.

Interaction types are separate categorical streams: cooperation, care, conflict, avoidance, neutral association. No type is presumed positive, negative, affiliative, or equivalent across species without operational definitions.

## Public operations

| Operation | Contract |
|---|---|
| `record_window(first_id, second_id, tick, complete=False)` | Validate distinct non-empty IDs, non-negative integer tick, boolean completeness, and one window per canonical dyad/tick; append immutable window. |
| `record_interaction(actor_id, target_id, tick, interaction_type)` | Require valid distinct IDs, valid tick/type, and a previously recorded dyad/tick window. Reject duplicate same-direction/same-type event at same tick; allow distinct types and reverse-direction events. Append immutable event. |
| `windows`, `events` | Return immutable tuple snapshots. |
| `counts()` | Return sorted undirected dyad/type counts, retaining event direction in the underlying event ledger. |
| `complete_windows_without_events()` | Return complete observation windows with no coded event of any type. Partial windows and missing windows are not returned. |

## Measurement and interpretation safeguards

1. No observation window means missing observation, not absence of interaction.
2. A partial window with no coded event means unknown/insufficient observation, not a negative observation.
3. A complete window with no coded event means only that no event from the current codebook was recorded in that window.
4. Multiple interaction types can occur within one dyad/tick window.
5. Actor/target direction is retained; pair-level descriptive counts canonicalise dyad identity.
6. Interaction events do not create, close, or modify social groups, group memberships, parties, households, or settlements.
7. This API does not estimate tie strength, infer persistent relationships, infer community boundaries, or implement causal mechanisms.
8. Event IDs are ledger-local; persistence, cross-run IDs, observer reliability, exposure correction and temporal decay are deferred.

## API-01 applicability

Inputs, immutable outputs, append-only state changes, error paths, event provenance and atomic rejection are covered. Resource accounting and RNG are not applicable to this deterministic evidence ledger.

## Acceptance gate

Review the event codebook and observation completeness semantics before using the ledger in a scientific model. Add observer/sampling metadata and explicit reliability/effort treatment before estimating comparative interaction rates. Property-based lifecycle tests and cross-module integration tests remain required before this API is considered stable.
