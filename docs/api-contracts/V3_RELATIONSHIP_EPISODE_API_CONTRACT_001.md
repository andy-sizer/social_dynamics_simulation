# API-06 — V3 Explicit Relationship Episode Ledger Contract 001

**Status:** Draft engineering contract; no relationship-inference mechanism is accepted.  
**Module:** `implementations/python/src/social_relationship_episodes.py`  
**Date:** 21 December 2026

## 1. Purpose and boundary

API-06 records externally supplied, evidence-referenced relationship assertions as time-bounded episodes. It separates a temporally extended relationship claim from the interaction events that may support, contradict, or contextualise it.

The ledger does **not** infer a relationship from interaction frequency, party co-presence, group membership, kinship, or any score. It does not decide whether a relationship is socially meaningful, positive, negative, reciprocal, or causal. Relationship types are caller-supplied labels, not a universal codebook.

## 2. Data contract

| Record | Fields | Meaning |
|---|---|---|
| `RelationshipEpisode` | episode_id, source_id, target_id, relationship_type, directed, start_tick, end_tick, evidence_ref | Immutable assertion with half-open interval |
| `RelationshipEvent` | sequence, event_type, tick, episode_id, source_id, target_id, relationship_type, evidence_ref | Append-only start/end audit event |

Undirected episodes canonicalise the pair lexicographically. Directed episodes preserve source and target order. Directionality is explicit; it must not be inferred from relationship type. Different relationship types may coexist for the same pair. Multiple episodes of the same identity may occur sequentially but not concurrently.

The `evidence_ref` is a non-empty external provenance reference. It may identify a source record, dataset row, field note, or another controlled evidence item. The ledger does not validate the external reference or claim that it is reliable.

## 3. Public operations

| Operation | Contract |
|---|---|
| `RelationshipEpisodeLedger()` | Create an empty independent ledger. |
| `start_episode(source_id, target_id, relationship_type, start_tick, evidence_ref, directed=False)` | Validate identifiers, type, tick and direction; create an immutable active episode and append a start event. |
| `end_episode(episode_id, end_tick, evidence_ref)` | Close an active episode at a strictly later tick and append an end event. |
| `episodes`, `events` | Return immutable tuple snapshots. |
| `active_at(tick)` | Return episodes active at the requested tick in episode-ID order. |
| `history_for(individual_id)` | Return all episodes in which the individual appears as source or target, in creation order. |

## 4. Invariants and failure behaviour

- Individual identifiers and relationship type are non-empty strings; self-relationships are rejected.
- Ticks are non-negative integers; booleans are rejected.
- `directed` must be a boolean.
- Episode IDs and event sequence numbers are positive, monotonically assigned integers.
- Intervals are half-open `[start_tick, end_tick)`; end must be strictly later than start.
- Undirected pair identity is symmetric; directed identity preserves order.
- An identical relationship identity cannot have two active episodes at once.
- Different relationship types and reverse directed relationships may coexist.
- Ledger event time cannot regress.
- Every start/end operation has an evidence reference; the reference is retained in the episode/event record.
- Rejected operations leave episodes, counters and event history unchanged.
- The ledger does not mutate the group registry or interaction evidence ledger.

## 5. Scientific and measurement limitations

This API is a provenance-preserving container, not a validated measurement model. It does not represent uncertainty, confidence, observer reliability, exposure/sampling effort, disagreement among sources, inferred start/end bounds, or missingness. Its tick precision is whatever the caller supplies. These matters require an explicit measurement design before comparative or causal analysis.

An external evidence reference is not proof of validity. The project must later define source provenance, source quality and adjudication rules before combining conflicting assertions.

## 6. Test obligations

See `V3_RELATIONSHIP_EPISODE_TEST_MATRIX_001.md`. Required layers include API validation, lifecycle boundaries, immutable outputs, atomic rejection, directed/undirected identity, history queries, and regression separation from groups and interaction events. Property-based generation of episode sequences and cross-module integration remain subsequent gates.
