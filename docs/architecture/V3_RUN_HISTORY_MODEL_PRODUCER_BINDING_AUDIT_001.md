# V3 Run-History Model Producer Binding Audit 001

**Project:** Social Dynamics Simulation  
**Document ID:** V3-RUN-HISTORY-BINDING-AUDIT-001  
**Date:** 27 December 2026  
**Status:** Producer codec and switch/checkpoint continuity integrated on v3.0.3; canonical scientific provider blocked by V3 specification  
**Branch:** `v3.0.3`  
**Format:** Markdown (authoritative)

## 1. Purpose

Determine whether V3 model event and observation producers are actually connected to the one append-only run history used by the scheduler runtime, rather than merely having recorder-binding hooks available.

This audit distinguishes:
- recorder infrastructure and producer-level support;
- runtime adapter context delivery;
- actual model/provider binding; and
- end-to-end evidence that all producers remain connected across scheduler switches.

## 2. Verified infrastructure

### 2.1 RunContext API

`implementations/python/src/scheduler_runtime.py` defines `RunContext.bind_history_to(*producers)`. It requires a run-scoped history recorder, validates that every supplied producer exposes `bind_history_recorder(recorder)`, and only then invokes the binders. This prevents a missing binder from causing partial binding during the validation phase.

The runtime creates a `RunHistory` and `RunHistoryRecorder` for each new run and supplies the context to the initial backend's `initialize()`. Checkpoint restoration and target-backend preparation during scheduler switching also construct a `RunContext` carrying the same logical run ID and the restored/staged history recorder.

### 2.2 Producer-level support

The current five dynamic V3 producer ledgers expose `bind_history_recorder()`:
- `GroupRegistry` — `social_groups.py`;
- `RelationshipEpisodeLedger` — `social_relationship_episodes.py`;
- `SocialInteractionEvidence` — `social_interaction_evidence.py`;
- `ObservationEvidenceLedger` — `social_observation_evidence.py`; and
- `AffiliationExperiment` — `social_affiliation_experiments.py`.

Their recorder hooks provide the mechanism for appending producer events/observations to the run history. This capability does not automatically bind an instance.

## 3. Model/provider wiring findings

The source tree contains the generic `RunContext.bind_history_to()` implementation, but the audit found no production source-module invocation of that method. Its observed invocations are in runtime tests, where a test backend explicitly binds its own producers.

The current runtime history tests demonstrate explicit binding for a `GroupRegistry`, `SocialInteractionEvidence`, and `AffiliationExperiment`. They also demonstrate a group producer continuing to append to the same run history across a generic scheduler switch. They do not establish one integrated runtime path binding all five producer types together.

The synthetic scenario builders `social_group_scenarios.build_scenario()` and `social_affiliation_scenarios.run_counterexample_scenarios()` construct standalone ledgers without a run context. That is acceptable for isolated deterministic fixtures, but any use of those ledgers inside a live run must bind them explicitly.

No single canonical V3 model-assembly/provider function was identified that constructs or receives all five ledgers and binds them to the run context. Scheduler adapters correctly receive the context, but adapter initialization alone does not prove that a provider uses it to bind every producer.

## 4. Evidence boundary and current status

| Layer | Finding | Status |
|---|---|---|
| RunHistory / RunHistoryRecorder runtime | One logical run history is created and passed through initialisation, restore and switch preparation. | Implemented |
| RunContext binding helper | Validates all producer binder methods before binding. | Implemented |
| Five dynamic producer ledgers | Each exposes a recorder-binding method. | Implemented |
| Runtime test binding | Explicit test binding exists for groups, interactions and affiliations; group continuity across a scheduler switch is tested. | Partially demonstrated |
| One integrated model/provider binding all five producers | No production source wiring identified in this audit. | NOT DEMONSTRATED |
| All-five-producer continuity across real scheduler switches | No integrated end-to-end evidence identified. | NOT DEMONSTRATED |

This finding does not establish that model events are currently lost in every execution. It establishes that the repository does not yet demonstrate a standard production wiring path that guarantees their inclusion.

## 5. Recommended next work

Before claiming complete V3 model-history integration:

1. Identify or define the authoritative V3 model-assembly/provider boundary that owns the five dynamic producer ledgers.
2. Bind all five through one `RunContext.bind_history_to(...)` call during backend initialisation, before model activity begins.
3. Make missing producer registration explicit. Do not silently omit a ledger or infer binding from recorder support.
4. Add an integration test that creates all five producers, emits at least one event/observation through each, and verifies all records appear in the same logical run history.
5. Extend the integration test across a scheduler switch and checkpoint/restore, verifying that every producer remains bound to the correct recorder and that history is continuous and append-only.
6. Include failure tests for incomplete producer inventories and failed binding/initialisation. The runtime must not report a fully instrumented run when a required producer is omitted.

The implementation should preserve the existing distinction that H0Ledger is static scenario input and registry_event_adapters is read-only; neither should be treated as a missing dynamic producer.

## 6. Decision and change-control boundary

This is an evidence audit and recommendation, not approval to invent a new model assembly API. The owning model/provider boundary must be identified before implementation. No source code or runtime behaviour was changed by this audit.

**Current conclusion:** recorder infrastructure and all five producer hooks exist, but complete production model/provider wiring and all-five-producer switch continuity are not yet demonstrated. Treat V3 run-history producer integration as an open engineering task, not a completed capability.


## 7. Integration implementation — 27 December 2026

The source audit identified that scheduler adapters already pass a `RunContext` to provider callbacks, but no single V3 model assembly/provider object owned and bound the complete dynamic producer inventory. The implementation therefore defines an explicit provider-facing boundary in `implementations/python/src/v3_model_history.py`:

- `V3ModelHistoryProducers` is a required typed bundle containing exactly the five dynamic producer roles: groups, relationships, interactions, observations and affiliations.
- Construction rejects missing/mistyped roles and rejects reusing one object across roles.
- `bind_v3_model_history_producers(run_context, producers)` is the provider-facing call. It delegates to `RunContext.bind_history_to()`, which validates all binder methods before applying the binding.
- Providers are required to invoke the binding during backend initialization, before emitting model activity. Target providers must bind their reconstructed producer bundle to the staged/restored run context after a scheduler switch or checkpoint restore.
- H0Ledger remains static scenario input; registry_event_adapters remains read-only and neither is included as a dynamic producer.

New tests in `implementations/python/tests/test_v3_model_history.py` cover complete inventory binding, all-five producer event/observation capture in one run history, missing recorder rejection without partial binding, type/inventory validation, and rebinding to a restored history while preserving the logical run ID and append-only sequence.

**Evidence boundary:** this defines and tests the provider contract, but the repository still has no canonical full V3 model provider/assembly implementation that constructs and owns all five ledgers. The new helper is not automatically invoked by existing scheduler adapters. No production model run or end-to-end scheduler-switch/checkpoint test has yet demonstrated the complete bundle through a live provider. Therefore full production wiring remains **NOT DEMONSTRATED** until an actual provider adopts this contract and end-to-end tests prove producer continuity across switch and restore. This implementation does not claim that gap is closed.


## 8. Runtime provider integration test and CI result — 27 December 2026

The contract test suite now includes a scheduler backend/provider integration test. The test passes the five-ledger bundle as the runtime's initial model state, binds it from the backend's `initialize(run_context)` method, emits through every producer during a runtime advancement, and verifies the records appear in the runtime's single logical run history.

Final code/test commit: `c30e61fb92d1f413f8902aeee5a1d838ff41938b`.
- Python CI run `52077464582`: 1,117 tests passed; source/test compilation passed; 100.00% line and branch coverage.
- Python Code Quality run `52077464598`: Ruff lint and formatting passed.
- V3 Collective Action H0 CI runs `52077310320` and `52077305458` passed on the adjacent documentation commits.

This establishes the provider binding contract and a runtime initialization/advancement path in tests. It does **not** yet establish integration into a canonical production V3 model provider (none currently exists in the source tree), nor all-five producer continuity through an actual scheduler switch and portable checkpoint/restore. Those remain explicit open requirements. The new test does not use a real V3 scientific model and is not full-model evidence.


## 9. PR #78 review handoff — 27 December 2026

The provider-binding contract increment is now in PR #78, “Define V3 model-history producer binding contract”, targeting `v3.0.3` from `v3.0.3-run-history-producer-integration`. PR head at opening: `632c2316594a7ad6c6a750ce45a2143c824f20b0`. PR URL: https://github.com/andy-sizer/social_dynamics_simulation/pull/78.

Branch-push validation passed: Python CI `52077464582` (1,117 tests, compilation, 100.00% line/branch coverage); Python Code Quality `52077464598`; H0 `52077685183` and `52077689866`. PR-event Python CI, Code Quality and H0 checks were queued when the handoff was recorded. PR #78 is open, unmerged and mergeable. Owner review is required before merge.

The PR scope is limited to the five-producer provider contract and its runtime-initialization test. It does not close canonical production model wiring or actual switch/checkpoint continuity. No merge has been performed.


## 10. Owner acceptance and scheduler-provider integration — 27 December 2026

The owner explicitly accepted the provider-binding contract on 27 December 2026. This accepts the contract; it does not authorise merging PR #78 or changing scheduler compatibility assessments.

The integration layer now includes:

- `V3ModelProviderState`, which keeps application model state and the mandatory five-ledger bundle together for the life of one logical run.
- `prepare_v3_model_provider_context()`, which validates the provider state, binds all five producers to the current run recorder, and creates the provider-facing context containing the application's model state.
- `history_aware_v3_provider()`, which guarantees binding occurs before the scheduler-specific provider is invoked.
- `build_v3_model_scheduler_registry()`, a model-specific five-scheduler registry factory that wraps all five provider functions. The generic scheduler registry factory remains available for non-V3/test uses.

The test suite parameterises the model-specific registry over all five scheduler adapters. For each adapter it verifies that the provider sees the original application-state payload, all five ledgers bind to that run's recorder, and records from all five producers appear in the same runtime run history after advancement.

This closes the missing automatic provider-initialisation binding path for the model-specific registry. It does not establish switch or checkpoint continuity: target-backend rebinding is designed into the same initialization wrapper, but an actual scheduler switch with a full V3 model state and a portable checkpoint codec for all five ledgers remain unimplemented/unproven. No canonical scientific V3 model/provider exists yet; this structural layer does not invent model mechanisms or parameters.

Latest code commit at documentation update: `daa3bb4232cc27868e45b641c62f468e1c961254`. Python Code Quality run `52079041368` was in progress at the time of this record; Python CI `52079041328`, Collective Action H0 `52079041315`, and Engine-Hybrid prototype CI `52079041376` were pending/in progress. Earlier intermediate formatting failures were corrected; only final-head results are authoritative.


## 11. Provider integration CI verification — 27 December 2026

The automatic provider-binding implementation at code commit `daa3bb4232cc27868e45b641c62f468e1c961254` passed:
- Python CI run `52079041328`: 1,126 tests passed; source/test compilation passed; 100.00% line and branch coverage.
- Python Code Quality run `52079041368`: Ruff lint and formatting passed.
- V3 Engine-Level Hybrid Prototype CI run `52079041376`: passed.
- V3 Collective Action H0 CI run `52079041315`: passed.

The latest documentation commit `e81342e16b8ea1ece0df3398df3aa3a9cbeb295f` passed H0 run `52079117393`. PR-event Code Quality run `52079121991`, Engine-Hybrid run `52079121984`, and H0 run `52079121987` passed on the PR head. PR-event Python CI run `52079122013` was still running when this entry was written; its completion remains to be verified.

PR #78 is open, unmerged, and mergeable. Owner accepted the binding contract; no merge has been performed. The implementation increment is validated for automatic binding across all five scheduler provider initializations. Actual scheduler-switch continuity and portable checkpoint/restore of the complete producer bundle remain outstanding, as does adoption by a canonical scientific V3 model provider.


## 12. Remaining integration work and V3 model boundary — 27 December 2026

A further source-tree audit was performed against PR #78 head `d988a3470a8cba93a37a3cbdfe56d1f07f8104a1`.

The following findings are verified:

- `implementations/python/src/v3_config.py` defines `V3ModelConfig` with an intentionally empty scientific parameter catalogue and rejects non-empty parameters with `no scientific V3 model parameters are registered yet`.
- `implementations/python/src/social_dynamics.py` is explicitly labelled Social Dynamics Simulation Version 2.0.4. It is not a V3 model and must not be repurposed as one.
- The source tree contains the five V3 evidence/data ledgers and the scheduler-provider binding wrapper, but no canonical V3 scientific model assembly/provider that defines the population, state transitions, model mechanisms or scientific parameter semantics.

Accordingly, the four follow-on technical requirements are tracked separately:

1. **Portable producer-state codec — OPEN.** A codec must round-trip the full authoritative state of each of the five ledgers, including identifiers/counters and active/closed records, without pickle or private-object introspection. The existing generic checkpoint codec registry is available, but no complete V3 producer codec has been implemented or verified.
2. **Actual scheduler-switch continuity — OPEN.** The current tests establish initial binding and recording, not all-five ledger state and recorder continuity across an actual supported scheduler switch.
3. **Checkpoint/restore continuity — OPEN.** The current rebinding test restores run history only; it does not reconstruct all five ledger states plus application state from a portable checkpoint and continue the same logical run.
4. **Canonical scientific V3 provider — BLOCKED BY MODEL SPECIFICATION.** Creating a structural assembly shell around the five evidence ledgers would not constitute a scientific model. Do not invent scientific state, mechanisms or parameters. The V3 scientific specification must define the model state and provider responsibilities before this item can be completed.

PR #78 remains open and unmerged. Its existing five-scheduler binding tests are still valid, but they do not satisfy the four requirements above. The latest PR-head checks on `d988a3470a8cba93a37a3cbdfe56d1f07f8104a1` passed: Python CI `52079276838`, Python Code Quality `52079276822`, V3 Engine-Level Hybrid Prototype CI `52079276806`, and V3 Collective Action H0 CI `52079276827`. No scheduler compatibility status, default or ranking is changed.


## 13. Portable producer state and end-to-end continuity — 27 December 2026

The three engineering follow-ons are implemented and verified on PR #78 head `c32539656434007c76cb8708a45c6fa1d4bd8dd2`.

### Portable state codec

Added `implementations/python/src/v3_model_state_codec.py` with codec component ID `sds.v3.model-provider-state` and schema `sds-v3-model-provider-state-v1`.

The codec round-trips JSON-compatible application state and the authoritative state of all five producer ledgers:

- Group registry: complete individual inventory plus ordered registry events. The explicit `GroupRegistry.individuals` read API preserves individuals registered before recorder binding, while event replay reconstructs group/party membership episodes and their identifier counters.
- Relationships: episode records and ordered start/end event history.
- Interactions: observation windows and interaction events.
- Observations: complete observation reports.
- Affiliations: opportunities and association observations.

Restoration uses public ledger mutation/read APIs and validates reconstructed records against the encoded state. The codec stores data only: no pickle, closures, native scheduler handles or private-object introspection. Run recorder objects are deliberately excluded because they are run-scoped resources; provider initialization rebinds every restored ledger to the current run recorder.

### Provider access and scheduler switching

- `RunContext.model_history_producers` exposes the bound V3 producer bundle to application scheduler providers without changing the application-state object supplied as `RunContext.simulation_state`.
- `build_v3_scheduler_registry` and `build_v3_model_scheduler_registry` accept an optional `mesa_callback_registry_factory`. This allows the V3 model registry to instantiate Mesa in portable process-state mode when an application supplies a callback registry; the generic default remains non-portable unless explicitly configured.
- End-to-end runtime tests exercise both currently supported directed profiles: fixed-step → Mesa and Mesa → fixed-step. They verify the same logical run ID, model-state continuation, RNG snapshot continuity, one append-only history with two scheduler segments, and continued recording from all five ledgers after the switch.

### Checkpoint/restore

An end-to-end runtime checkpoint test verifies:
- all five ledgers and application state are exported and reconstructed through `StateCodecRegistry`;
- portable scheduler process state is restored;
- the restored run retains the same logical run ID and exact pre-checkpoint history prefix;
- the RNG stream produces the same next value as the source run at the checkpoint boundary;
- all five restored producers are rebound to the restored run recorder and append further records after resume.

### Verification

On PR #78 head `c32539656434007c76cb8708a45c6fa1d4bd8dd2`:

- Python CI `52091948960`: 1,133 tests passed; source/test compilation passed; 100.00% line and branch coverage for the configured V2.0.5 coverage targets.
- Python Code Quality `52091948944`: Ruff lint and formatting passed.
- V3 Python Prototype CI `52091954852`: passed.
- V3 Registry Event Adapter CI `52091954802`: passed.
- V3 Engine-Level Hybrid Prototype CI `52091954834`: passed.
- V3 Collective Action H0 CI `52091954866`: passed.
- V3 RNG Descriptive Benchmark `52091954833`: passed.

### Remaining model boundary

The fourth item—canonical scientific V3 model/provider assembly—remains blocked. `V3ModelConfig` still has no registered scientific parameter catalogue and rejects non-empty scientific parameters; `social_dynamics.py` remains the frozen V2.0.4 model. The five ledgers are evidence/data infrastructure, not a scientific model. Do not invent model state transitions or reuse V2.0.4 to fill this gap.

PR #78 remains open and unmerged. No scheduler compatibility status, default, or ranking has changed.


## 14. PR #78 merge confirmation — 27 December 2026

The implementation described in section 13 was merged into `v3.0.3` by the repository owner through PR #78 at 2026-12-27T10:23:31Z. Merge commit: `a97f36efd2f3eae97409b5bbea3195c26bd787d5`. The PR development branch `v3.0.3-run-history-producer-integration` was deleted (GitHub branch lookup returned 404).

The codec, provider binding, all-five producer continuity across the two supported fixed-step/Mesa scheduler directions, and all-five producer checkpoint/restore continuation are now integrated in the repository baseline. Earlier statements in sections 1–12 describing these items as open/not demonstrated are historical findings from their respective audit stages; section 13 records their later verification and this section records their merge into the integration branch.

Post-merge CI on the merge commit: Python Code Quality `52094414251`, V3 Python Prototype `52094414258`, V3 Registry Event Adapter `52094414279`, V3 Engine-Level Hybrid Prototype `52094414276`, and V3 Collective Action H0 `52094414290` passed. Python CI `52094414319` passed: 1,133 tests passed in 49.16s; source/test compilation passed; configured line and branch coverage were both 100%.

The canonical scientific V3 model/provider is still not implemented. It remains blocked pending an approved scientific specification for model state, transition mechanisms and parameters. No scheduler compatibility/default/ranking changes were made by PR #78.


## 14. V3.0.4 scientific specification dependency — 27 December 2026

V3-SCI-SPEC-001 proposal 0.1 has been added on branch `v3.0.4`. It defines the proposed separation between authoritative model state, events, observations and derived measures, and requires the five producer ledgers to bind before model activity. It specifies that all five producer states participate in portable checkpoint/restore and scheduler switching, retaining one logical run identity and append-only history. The proposal does not define executable scientific transitions or parameter values; owner decisions SCI-01–SCI-14 remain pending. Therefore the existing codec/provider infrastructure remains an engineering seam, not a completed scientific provider. Implementation must wait for approval of the scientific ontology, initial mechanism set and parameter catalogue.
