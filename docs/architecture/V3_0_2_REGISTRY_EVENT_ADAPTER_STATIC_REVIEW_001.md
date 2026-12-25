# V3.0.2 Registry Event Adapter Static Review

**Document ID:** V3-REV-EVENT-ADAPTER-001  
**Review date:** 24 December 2026  
**Reviewed commit:** `9755ffe8c7e32f23f7c790269baa76b888379cf6`  
**Branch:** `v3.0.2-scheduler-s10-s14-ci-refresh`  
**Review type:** Source and test inspection only; no code execution.

## 1. Scope

Reviewed the adapter implementation, its complete test module, both producer modules, the dedicated workflow, the initial event catalogue, ordering/identity contract and implementation-readiness record. The review does not certify runtime behaviour and does not authorise a merge or release.

## 2. Source fidelity findings

The adapter maps the eight group/party registry event values and the two relationship lifecycle event values to the ten approved catalogue identifiers. It preserves the source event sequence, source tick, entity identifiers, membership identifiers, party activity and relationship evidence reference.

Relationship direction is correctly obtained from the associated `RelationshipEpisode`, because `RelationshipEvent` does not carry a direction field. For relationship end events, the adapter retains `RelationshipEvent.evidence_ref`; it does not substitute the episode snapshot's current evidence reference, which is replaced when the episode closes.

The adapter creates immutable records and does not mutate source registries, generate social events, consume random numbers, or impose a global sequence. The identity tuple is `(run_id, producer_stream_id, producer_sequence)`; the run and stream identifiers are supplied by the caller.

## 3. Test review

The current test module contains **18 test functions**, including three parametrised functions. The parametrisations cover 3 context combinations, 5 invalid sequence values and 4 invalid tick values, giving **27 pytest cases by static enumeration**. This is a count of test definitions, not an execution result.

The tests cover:
- all eight group/party event mappings and local sequence preservation;
- relationship start/end mapping, direction and end-event evidence;
- purity and immutable output;
- required caller context;
- duplicate/non-increasing and invalid producer sequences;
- invalid group-event ticks;
- missing, duplicate and mismatched relationship episodes;
- unsupported event types;
- start/end tick agreement and active-episode end rejection;
- empty input, multiple episodes and entity-reference preservation;
- equal-tick records from distinct streams without a global sequence.

## 4. Static findings and residual risks

No definite mapping or source-fidelity defect was identified in the reviewed paths. The following are verification/hardening items, not confirmed defects:

1. **Producer tick monotonicity:** both source registries reject a tick earlier than the previous event, but the adapter itself does not independently reject a manually constructed event sequence whose ticks move backwards. Consider an adapter-level invariant test if adapters are intended to accept untrusted or reconstructed records rather than only registry-produced snapshots.
2. **Sequence gaps:** the adapter correctly permits strictly increasing, non-contiguous sequence values, but a dedicated test should protect this behaviour because filtering or incremental extraction can legitimately create gaps.
3. **Independent same-class instances:** composite identity depends on the caller assigning distinct stream IDs. The current tests demonstrate distinct producer classes, but do not demonstrate two instances of the same registry class with the same run ID and distinct stream IDs.
4. **Relationship invalid ticks:** the shared record builder rejects invalid ticks for both adapters, while explicit parametrised invalid-tick tests currently exercise the group path only. A relationship-path regression test would make the contract clearer.
5. **Repeated snapshots and ingestion:** the current functions adapt the supplied sequence in full. A future coordinator must not repeatedly append the same full snapshot to a sink. It needs a per-stream cursor or idempotent de-duplication by composite event identity.
6. **Stream-ID lifecycle:** uniqueness and persistence across checkpoint/recovery are caller/run-coordinator responsibilities and are not yet implemented or tested.

These items should be addressed or explicitly accepted before the adapter is treated as fully verified. They do not justify inventing cross-stream order or changing the registry source API.

## 5. Workflow and execution status

The dedicated workflow installs pytest and Ruff, runs lint/format checks, runs the focused adapter test module and compiles the adapter source/test file. The workflow definition is structurally straightforward on static inspection.

At the reviewed head, the expanded test module has **not** been executed. Previous GitHub Actions failures exposed no runner assignment and no step records; the minimal runner-startup diagnostic had the same signature. GitHub Actions compute is exhausted. A prior connector-assisted execution pilot passed an earlier 10-test snapshot, but that result does not verify this later 27-case test definition or the current head. Ruff has not been run against this reviewed head.

## 6. Review conclusion

**Static source review: no confirmed blocking defect found.**  
**Execution verification: outstanding.**  
**Acceptance: not granted.**

The next verification pass should include the residual cases above, current adapter tests, related producer tests, common scheduler harness tests, repository Python tests, Ruff lint/format and compilation. Preserve the distinction between a static review, a focused historical pilot and execution of the current commit.
