# V3 Scheduler-Pair Compatibility — Owner Decision Packet 001

**Status:** D13 and D14 OWNER-APPROVED — implementation and CI verification in progress  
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

### Owner decision — approved 27 December 2026 (D13)

**Decision:** Alternative A approved. Portable event references are the required contract for any event-queue scheduler pair that claims live-switch compatibility.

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

### Owner decision — approved 27 December 2026 (D14)

**Decision:** Alternative A approved. The shared scheduler-neutral process/context protocol is required before fixed-step ↔ Mesa can be assessed for production support.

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

The source translators are now exposed through `build_restricted_scheduler_transfer_profiles()`, which returns four explicit directed profiles for the restricted fixed-step↔Mesa recurring-process and MASON↔Mesa event-only cases. The factory does not assess or enable any compatibility-matrix entry; the default runtime matrix remains NOT_ASSESSED until evidence is accepted. The MASON/Mesa probes now use callbacks that receive PortableEventRef, and fixed-step/Mesa probes use the shared process protocol.

Python CI run `52009462946` passed 1,023 tests, source/test compilation and 100.00% line/branch coverage under the existing CI gate. Python Code Quality run `52009462958` passed Ruff lint and formatting. These results validate the tested code paths; they do not close D13 or D14.
## 6. Subsequent integration verification

The run-history producer inventory has since been extended to five dynamic V3 ledgers: GroupRegistry, RelationshipEpisodeLedger, SocialInteractionEvidence, ObservationEvidenceLedger and AffiliationExperiment. Python CI 52010303565 passed 1,027 tests, compilation and 100.00% line/branch coverage; Python Code Quality 52010303551 passed; dedicated AffiliationExperiment CI 52010303597 passed 30 tests with 100.00% coverage and compilation. V3 Collective Action H0 CI 52009923576 also passed lint, H0 API/property tests, the non-gating scale benchmark and compilation. These results do not resolve D13 or D14.


## 7. Owner approval and implementation record — 27 December 2026

The project owner explicitly approved both recommendations and instructed implementation of all items.

### D13 — implemented API foundation

Implemented in `implementations/python/src/portable_scheduler_contracts.py` and integrated into `portable_mason_scheduler.py` and `portable_hybrid_abm.py`:

- `PortableEventRef` is a frozen, data-only identity containing the logical `run_id`, stable `event_id`, and `sds-portable-event-ref-v1` schema version. It contains no scheduler ID or native handle.
- Portable callbacks receive `PortableEventRef` and event time, never the native event handle.
- MASON exposes `schedule_portable_at`, `schedule_portable_every`, `cancel_portable`, and `reschedule_portable`.
- Mesa exposes `schedule_portable_at`, `cancel_portable`, and `reschedule_portable`.
- EngineHybrid exposes `schedule_portable_at`, `cancel_portable`, and `reschedule_portable`; its backend binds the logical run identity before model event providers execute.
- The SimPy logical-process continuation format already represents event identity and waiter relationships as stable event IDs and process IDs, rather than serializing native scheduler handles; its portable state protocol remains data-only.
- The event record carries `event_ref_protocol_version`; the event ID is preserved by the directed translators, so a model-held reference resolves against the new active segment.
- The runtime now supplies the stable logical run ID in `RunContext`; adapters bind it before invoking providers.
- The old native-handle and registered-callback methods remain for legacy/same-scheduler use. They are not sufficient evidence for a cross-scheduler pair; a pair translator rejects event records that lack the portable-reference protocol.

### D14 — implemented API foundation

Implemented in `portable_scheduler_contracts.py`, `fixed_step_abm.py`, and `hybrid_abm.py`:

- `SchedulerNeutralProcessContext` is the single context class, with canonical integer `tick` and `step_index`.
- `StepContext` and `HybridContext` are compatibility aliases to that class. The legacy `time` property and `HybridContext(time=...)` keyword remain supported.
- `SchedulerNeutralRecurringProcess` defines the shared step and versioned state export/import contract.
- A process must declare `process_protocol_version = "sds-recurring-process-v1"` before the fixed-step/Mesa translators will accept it.
- Fixed-step and Mesa portable state schemas are now v2 and record the process protocol version. v1 same-scheduler restore remains accepted for backward compatibility; v1 state is not eligible for cross-scheduler translation.

### Verification and remaining closure work

The restricted pair translators now require D13 portable event references and D14 process-protocol declarations. Property-based and deterministic pair tests exercise the APIs. New runtime integration tests cover both directions of MASON ↔ Mesa event-only transfer and fixed-step ↔ Mesa recurring-process transfer, including model-state preservation, RNG snapshot preservation, continuous run-history records, and injected target-initialization rollback.

The implementation branch has Python CI and Ruff/format checks running against successive commits. Earlier CI runs exposed defects in adapter compatibility, process-record translation, and formatting; those defects were corrected. The EngineHybrid portable event API and tests have now been added; its dedicated engine workflow and latest full CI/quality reruns are pending. Do not treat any pair as production-supported until the latest complete CI run passes and its evidence is read back. Until then, all 20 production matrix entries remain `NOT_ASSESSED`.

Approval of D13/D14 authorises the shared contracts and associated implementation. It does not automatically approve any compatibility pair, relax pair-specific restrictions, change a scheduler default, or rank schedulers.


### 7.1 Restricted profile factory and current CI result

Added `build_restricted_scheduler_transfer_profiles()` in `scheduler_pair_translators.py`. It returns exactly four directed profiles, each with explicit v2 source/target schemas, profile ID, translator and evidence references. The factory does not alter the compatibility matrix or enable any pair. Runtime tests deliberately assess the relevant matrix entries only inside isolated test runtimes to exercise the transaction path.

Python CI run `52032910768` passed **1,039 tests**, source/test compilation, and the existing 100% line/branch coverage gate. Python Code Quality run `52032910766` passed Ruff lint and formatting. Additional tests for all four directed target-initialization rollback paths and the production profile factory were then added; their current CI rerun is `52033369352` (Python CI) and `52033369363` (Code Quality), both in progress at this document update. The 20 production compatibility-matrix entries therefore remain NOT_ASSESSED pending those final runs and evidence review.


### 7.2 D13 extension to EngineHybrid

D13 has also been implemented in `PortableEngineHybrid` and `EngineHybridSchedulerBackend`:

- EngineHybrid one-off registered callbacks can be scheduled through `schedule_portable_at`; callbacks receive `PortableEventRef`.
- `cancel_portable` and `reschedule_portable` resolve the same run-scoped event identity in the active EngineHybrid segment.
- The portable engine state schema is now `engine-hybrid-continuation-v2`, with explicit event-reference protocol metadata. v1 same-scheduler restore remains accepted.
- EngineHybrid backend binds `RunContext.run_id` before event providers execute.
- Tests cover portable reference delivery, wrong-run rejection, state restoration and rescheduling. SimPy logical-process events already use stable event IDs and waiter process IDs in portable state, so no Python scheduler event-handle object is serialized there.

Python CI `52034045805` passed **1,062 tests**, compilation, and 100.00% line/branch coverage. The EngineHybrid-specific run at that commit passed its lint check and the general Code Quality run passed, but its dedicated format gate identified one remaining formatting issue in `portable_engine_hybrid.py`; that was corrected in commit `3e5763f`. Latest Python CI, Code Quality and dedicated EngineHybrid reruns are pending. This EngineHybrid API addition does not add EngineHybrid to the four restricted transfer profiles; no EngineHybrid cross-scheduler pair is claimed supported.

 
### 7.3 Final verification — D13/D14 implementation complete (27 December 2026)

Final CI on code commit e8e48cf0538e2a84c3403cd28a4955ad4d000ec4 passed:

- Python CI 52034651628: **1,063 tests passed**, source/test compilation passed, 100.00% line coverage and 100.00% branch coverage.
- Python Code Quality 52034651683: Ruff lint and formatting passed.
- EngineHybrid focused CI 52034651656: **40 tests passed**, lint, formatting and compilation passed.

This final run includes the EngineHybrid portable event-reference API and its legacy v1 same-scheduler restore test, plus the four restricted directed runtime transfer paths and their initialization/import/model/RNG/history failure-injection coverage. D13 and D14 implementation is complete within the approved scope.

The opt-in factory build_restricted_scheduler_switching() marks exactly four directed profiles SUPPORTED: fixed-step↔Mesa recurring-process under D14 and MASON↔Mesa one-off event-only under D13. The other 16 directed pairs remain NOT_ASSESSED. The default SchedulerRuntime matrix remains entirely NOT_ASSESSED unless an application explicitly supplies the opt-in profiles and matrix. No EngineHybrid cross-scheduler pair is enabled. No scheduler default, ranking or live-switch preference has changed.

### 7.4 Post-implementation API hardening — portable-reference ownership

A code review found that portable-reference validation in MASON, Mesa and EngineHybrid checked the logical run ID but did not verify that the referenced event had actually been created through the portable-reference API. A caller could therefore construct a PortableEventRef with a matching run ID and a native registered-event ID, then attempt cancellation or rescheduling through the portable API.

The three adapters now additionally require the event ID to be present in their active portable-reference identity set. Regression tests cover forged references against native registered events and assert that both cancellation and rescheduling are rejected. This is an in-scope D13 correctness hardening; it does not change pair eligibility or the four restricted opt-in profiles.

Verification for the regression fix is running on PR #73 at commit 673f6005e33f94e38b3f14910a5ee04f647a523c: Python CI, Python Code Quality, MASON event-scheduler CI, fixed-step CI, and registry-event adapter CI. At the time of this update, those checks are queued or in progress; no pass is claimed yet.

 
### 7.4 Review handoff — PR #73

Opened pull request #73 against v3.0.3: https://github.com/andy-sizer/social_dynamics_simulation/pull/73. GitHub reports the PR open and mergeable, with all 14 pull-request checks successful. The PR head is 787c322ec475b2515f1f757feea4fdee9da68e7b. Python CI 52036177243 passed 1,069 tests, compilation and 100.00% line/branch coverage; Python Code Quality 52036177150 passed; EngineHybrid focused CI 52036177163 passed 40 tests, lint, formatting and compilation. The PR is awaiting owner review; it has not been merged.

### Current verification and review status — 27 December 2026

The current development-branch head is `4971f020cb7e85a200efec1f19e02c545fe1f5d8`. Pull request #73 is open against `v3.0.3`, reports mergeable, and remains unmerged pending owner review. All 14 pull-request workflow runs associated with this head completed successfully. Python CI run `52036822868` passed 1,069 tests, source/test compilation, 100.00% line coverage and 100.00% branch coverage; Python Code Quality run `52036823017` passed Ruff lint and formatting. The focused fixed-step, MASON, Mesa, EngineHybrid, registry-event, group, relationship, interaction, observation, affiliation, RNG and H0 workflows also completed successfully.

This confirmation supersedes earlier entries in this document that describe checks as queued, in progress, or pending. The default runtime compatibility matrix remains entirely `NOT_ASSESSED`; the four restricted directed profiles are available only through explicit application opt-in, and the other 16 directed pairs remain `NOT_ASSESSED`. No merge or change to scheduler defaults has occurred.

### Post-merge confirmation — 27 December 2026

PR #73 was merged into `v3.0.3` at 2026-12-27 03:06:33 UTC. Merge commit: `308a9af148985eea91dcdd21f556acbdfad52174`. The associated development branch was deleted by the owner. The integration branch now points to the merge commit.

All 14 workflows triggered for the merge commit completed successfully. Python CI run `52048408875` passed 1,069 tests, source/test compilation and 100.00% line and branch coverage. Python Code Quality run `52048409082` passed. V3 Collective Action H0 CI run `52048408872` passed; the other focused V3 workflows (fixed-step, MASON, Mesa, EngineHybrid, registry event, relationship, interaction, observation and affiliation) also passed.

The merged implementation supports exactly four restricted directed scheduler-transfer profiles through explicit opt-in: fixed-step→Mesa, Mesa→fixed-step, MASON→Mesa and Mesa→MASON. The other 16 directed pairs remain `NOT_ASSESSED`. The default SchedulerRuntime compatibility matrix remains entirely `NOT_ASSESSED`; no scheduler default or ranking changed. These restrictions remain in force after merge.
