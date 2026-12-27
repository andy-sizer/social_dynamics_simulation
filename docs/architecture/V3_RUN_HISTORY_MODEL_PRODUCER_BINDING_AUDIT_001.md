# V3 Run-History Model Producer Binding Audit 001

**Project:** Social Dynamics Simulation  
**Document ID:** V3-RUN-HISTORY-BINDING-AUDIT-001  
**Date:** 27 December 2026  
**Status:** Source audit complete; model/provider integration remains incomplete or unverified  
**Branch:** `v3.0.3-mason-fixed-step-event-contract-assessment`  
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
