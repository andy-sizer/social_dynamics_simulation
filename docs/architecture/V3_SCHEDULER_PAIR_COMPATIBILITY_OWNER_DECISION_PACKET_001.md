# V3 Scheduler-Pair Compatibility — Owner Decision Packet 001

**Status:** Open — owner decisions required before any production scheduler-pair profile is enabled  
**Date:** 27 December 2026  
**Scope:** Cross-scheduler event references and recurring-process neutrality  
**Related records:** `V3_SCHEDULER_SWITCH_PAIR_ASSESSMENT_001.md`; `V3_LIVE_SCHEDULER_SWITCH_OWNER_DECISION_PACKET_001.md`

## 1. Why this packet is needed

Two restricted candidate pairs now have source-level state translators and bidirectional trace tests:

- fixed-step ↔ Mesa hybrid, restricted to unit-step, event-free recurring processes;
- MASON event scheduler ↔ Mesa hybrid, restricted to one-off event-only queues.

The probes demonstrate queue/state mapping under bounded fixtures. They do not establish production compatibility. The remaining blockers are architectural contracts, not simply missing field mappings:

1. MASON and Mesa expose different native event-handle classes. Model state or callbacks may retain, cancel or reschedule those handles.
2. Fixed-step and Mesa recurring processes receive different context classes. Existing public process contracts do not prohibit scheduler-specific assumptions or access.
3. Callback factories can be recreated from stable IDs and payloads, but their behaviour may depend on the receiving scheduler's native handle type.

No production pair has been enabled. All 20 directed pairs remain `NOT_ASSESSED`.

## 2. Decision D13 — portable event-reference contract

### Problem

Native event handles are scheduler-owned objects. They contain owner identity and cannot be transferred as ordinary JSON state. A state translator can preserve an event's ID and queue record while still leaving model-held handles and callback-held references unusable after the switch.

### Recommended approach

Introduce a scheduler-neutral `PortableEventRef` with a stable, data-only identity (run ID, event ID, and reference schema version). Model code and portable callbacks retain this reference rather than a native adapter handle. Scheduler adapters resolve it against the active scheduler segment for cancellation/rescheduling. Native handles remain private to an adapter and are never serialized or exposed as portable model state.

The callback contract should receive the portable reference and event time, not a scheduler-specific handle. Callback factories must be registered by stable callback ID/schema and must not depend on native adapter types.

### Alternatives

- **A — portable reference API (recommended):** stable cross-adapter event identity and scheduler-neutral cancel/reschedule operations.
- **B — adapter-specific rehydration:** preserve native handle references in model state and rebuild them after target import. This couples model codecs to every scheduler pair and complicates transactional target preparation.
- **C — no external handle references:** allow only callbacks that ignore handles and prohibit model-held references. This is difficult to enforce and is not a sound general production contract.

### Owner decision requested

Approve or reject Alternative A as the required contract for any event-queue scheduler pair that claims live-switch compatibility.

## 3. Decision D14 — scheduler-neutral recurring-process contract

### Problem

The fixed-step scheduler supplies `StepContext(tick, step_index)`; Mesa supplies `HybridContext(time, step_index)`. Their execution ordering is similar, but the public protocols do not establish that every process is independent of the concrete context class or scheduler-specific facilities.

### Recommended approach

Define one shared scheduler-neutral process protocol and context:

- stable process identity, name and integer stage;
- a shared context exposing the canonical integer tick and step index;
- a single recurring-step invocation contract;
- versioned JSON-compatible process-owned state export/import;
- no dependency on adapter-private scheduler objects or scheduler-specific capabilities.

Both fixed-step and Mesa adapters should invoke this same protocol. A production pair profile must additionally prove stage/registration ordering, tick boundaries, activation sequence, state restoration and uninterrupted-versus-switched traces.

### Alternatives

- **A — shared process/context protocol (recommended):** one public process contract used by both adapters.
- **B — per-pair wrappers:** retain existing process interfaces and adapt them separately. This increases pair-specific code and risks subtly different process semantics.
- **C — declare process neutrality by convention:** rely on providers not to use scheduler-specific features. This is not sufficiently enforceable for a production compatibility claim.

### Owner decision requested

Approve or reject Alternative A as the required recurring-process contract before fixed-step ↔ Mesa can be assessed for production support.

## 4. Conditions for closing these decisions

After owner approval:

1. Specify the public protocols and versioned data records.
2. Implement the shared API and adapter integration.
3. Add API-contract and property-based tests for handle identity, cancellation, rescheduling, callback recreation and process invocation.
4. Add full runtime transaction tests, including model state, RNG, run history and rollback.
5. Re-run uninterrupted-versus-switched trace tests.
6. Update the compatibility matrix only when all relevant evidence passes.

Approval of these recommendations would authorise implementation of the contracts, not automatic enablement of either scheduler pair. The D13/D14 contract work also gates the preliminary fixed-step ↔ MASON recurring-event candidate: MASON would need to invoke the same scheduler-neutral process protocol through registered callbacks, with portable event references. Pair support still requires separate evidence.

## 5. Current implementation and verification boundary

The source translators in `implementations/python/src/scheduler_pair_translators.py` remain deliberately unregistered. The event-only MASON/Mesa probes use callbacks that ignore native handles. The fixed-step/Mesa probes use a dual-context fixture and do not prove that all production process providers meet a shared protocol.

Python CI run `52009462946` passed 1,023 tests, source/test compilation and 100.00% line/branch coverage under the existing CI gate. Python Code Quality run `52009462958` passed Ruff lint and formatting. These results validate the tested code paths; they do not close D13 or D14.
## 6. Subsequent integration verification

The run-history producer inventory has since been extended to five dynamic V3 ledgers: GroupRegistry, RelationshipEpisodeLedger, SocialInteractionEvidence, ObservationEvidenceLedger and AffiliationExperiment. Python CI 52010303565 passed 1,027 tests, compilation and 100.00% line/branch coverage; Python Code Quality 52010303551 passed; dedicated AffiliationExperiment CI 52010303597 passed 30 tests with 100.00% coverage and compilation. V3 Collective Action H0 CI 52009923576 also passed lint, H0 API/property tests, the non-gating scale benchmark and compilation. These results do not resolve D13 or D14.
