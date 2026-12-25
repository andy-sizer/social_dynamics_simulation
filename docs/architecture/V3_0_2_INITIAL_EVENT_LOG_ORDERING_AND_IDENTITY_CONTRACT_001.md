# V3.0.2 Initial Event Log Ordering and Identity Contract Proposal

**Document ID:** V3-ARCH-EVENT-ORDER-ID-001  
**Date:** 23 December 2026  
**Status:** Proposed technical contract incorporating the user's explicit instruction not to impose arbitrary order. The semantic ordering rule is agreed; identity details remain proposed pending implementation review.

## 1. Confirmed ordering principle

The user explicitly agreed that the event log must not impose an arbitrary order on events whose relative order is not established by the model or its producers.

Therefore, records from different producer streams that share a simulation tick must remain **unordered relative to one another** unless the source supplies a defensible ordering relation. The logger, serializer, database, export and user interface must not convert storage order or a display sort into a claim about model chronology or causality.

## 2. Three separate concepts

The implementation must distinguish:

1. **Simulation time** — the model tick supplied to the registry operation.
2. **Producer-local sequence** — the append order recorded by one registry instance. This preserves the order in which that producer appended its records. It is not a cross-producer sequence and is not a causal explanation.
3. **Presentation order** — an optional stable arrangement for rendering rows. It has no semantic force and must not be exported as execution chronology.

No global execution sequence is available in the current two-registry source. Do not create one in the adapter.

## 3. Ordering rules

| Situation | Required treatment |
|---|---|
| Different ticks, same producer | Preserve tick order; producer sequence is also retained. |
| Same tick, same producer | Preserve producer-local sequence as append/execution order within that registry. Do not infer causality from it. |
| Different ticks, different producers | Simulation tick establishes temporal order at the model's stated tick resolution. |
| Same tick, different producers | Relative order is **not established**. Preserve both producer-local sequences independently. |
| Records with missing or incompatible time metadata | Mark temporal relation unknown; do not fill by sorting. |
| Storage or export requires a linear byte/row sequence | Treat it as serialization/presentation only; carry explicit temporal relation metadata so consumers cannot mistake it for model order. |

The two current streams are:
- group/party registry stream;
- relationship episode ledger stream.

Their sequence counters are independent. Equal tick plus different producer means no established relative order.

## 4. Identity proposal

The current producer records do not carry a run ID or globally unique producer-instance ID. Their sequence numbers restart when a registry instance is constructed. Entity and episode IDs also have producer/domain-specific scopes.

A safe future envelope therefore requires the caller/run context to provide:
- `run_id`: stable identifier for the simulation run;
- `producer_stream_id`: unique identifier for this producer instance within that run;
- `producer_sequence`: the source registry's existing sequence value.

Candidate event identity:

`(run_id, producer_stream_id, producer_sequence)`

This is a composite identity, not a global chronology. It allows two equal-tick records from separate streams to remain distinct without ordering them. Do not derive the producer stream ID from class name alone if more than one instance of that class can exist in a run.

If run context is not available, the adapter must either require it or mark the record identity as local/ephemeral. It must not invent a persistent globally unique ID or silently use a process-random UUID and then claim deterministic reproducibility.

## 5. Ordering and export contract

- Preserve source producer sequence unchanged.
- Do not renumber events after filtering; sequence gaps are legitimate and retain provenance.
- Do not merge the two producer sequences into one synthetic sequence.
- Do not sort in-place or mutate source event lists.
- If a view groups by tick, records within a tick from separate streams are displayed as an unordered set/group.
- A deterministic visual order may be used only as a rendering detail. The UI should label same-tick cross-stream records as unordered, and exports must retain that relation.
- A consumer that needs a total serialization order may choose one for file layout, but it must be explicitly marked as serialization order and never named execution order or causal order.

## 6. Tests

Add these cases to the event logging verification suite:

| Test | Expected evidence |
|---|---|
| ORD-01 | Same-tick records from different streams remain unordered in the semantic representation. |
| ORD-02 | Reversing input collection order does not create a different claimed temporal relation. |
| ORD-03 | Producer-local sequence is preserved within each stream, including sequence gaps after filtering. |
| ORD-04 | No global sequence is synthesized by adapters, sinks or UI models. |
| ORD-05 | A presentation-only stable sort is labelled and cannot be read back as execution chronology. |
| ID-01 | Same local sequence in different producer streams yields distinct composite event identities. |
| ID-02 | Reconstructing an adapter with same run/stream context preserves event identity. |
| ID-03 | Missing run/stream context is rejected or explicitly represented as local/ephemeral; it is not guessed. |
| ID-04 | Multiple instances of the same producer class in one run can be assigned distinct stream IDs. |

## 7. Boundaries

This contract does not choose a scheduler, establish a universal social interaction ordering policy, add a shared dispatcher, change model execution, or claim causality. It does not choose persistence technology or a display framework.

The ordering principle is user-approved. The composite identity is a technical proposal requiring review against the eventual run lifecycle and producer-instance management.
