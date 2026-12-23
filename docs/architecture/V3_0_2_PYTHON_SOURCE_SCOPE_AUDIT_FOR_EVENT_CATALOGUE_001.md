# V3.0.2 Python Source Scope Audit for Initial Event Catalogue

**Document ID:** V3-ARCH-EVENT-SOURCE-AUDIT-001  
**Date:** 23 December 2026  
**Status:** Directory-level source audit supporting the initial catalogue; not a proof of all future model event coverage.

## 1. Purpose

Check the complete current `implementations/python/src/` directory on the reviewed branch to ensure the initial event inventory has not overlooked an additional V3 runtime event producer.

## 2. Directory inventory and classification

The directory contains the following source files (excluding README):

| Module | Scope / role | Event-catalogue treatment |
|---|---|---|
| `collective_action_h0.py` | V3 H0 explicit-input collective-action evidence ledger | Supplied records, not endogenous event emission. |
| `input_validation.py` | Shared validation utilities | Validation errors are diagnostics, not social events. |
| `scheduler_adapters.py` | Scheduler experiment adapters | Scheduler infrastructure, not social-process event production. |
| `scheduler_experiment.py` | Scheduler scenario/harness orchestration | Experiment infrastructure, not social-process event production. |
| `sensitivity_runner.py` | V2 sensitivity experiment runner | V2 experiment tooling; excluded from V3 event catalogue. |
| `social_affiliation_experiments.py` | V3 explicit affiliation evidence and candidate assessments | Supplied/observed evidence and derived assessments, not confirmed group membership transitions. |
| `social_affiliation_scenarios.py` | V3 synthetic evidence fixtures | Scenario/test fixtures, not runtime events. |
| `social_dynamics.py` | Historical V2.0.4 simulation source | Explicitly excluded from V3 event catalogue. Its demographic/resource processes are not V3 event producers. |
| `social_group_diagnostics.py` | V3 derived group/party diagnostics | Derived observations, not event occurrences. |
| `social_group_scenarios.py` | V3 deterministic group/party scenario fixtures | Scenario setup/fixtures, not endogenous event producers. |
| `social_group_schedule_diagnostics.py` | V3 derived party-schedule diagnostics | Derived observations, not event occurrences. |
| `social_groups.py` | V3 explicit group/party registry | Produces the eight explicit registry transitions proposed in V3-ARCH-EVENT-CATALOGUE-INITIAL-001. |
| `social_interaction_evidence.py` | V3 typed interaction evidence ledger | Supplied/observed evidence, not generated behaviour. |
| `social_observation_evidence.py` | V3 observation/provenance ledger | Observer reports and derived comparisons, not model events. |
| `social_relationship_episodes.py` | V3 explicit relationship episode ledger | Produces the two explicit registry transitions proposed in V3-ARCH-EVENT-CATALOGUE-INITIAL-001. |
| `targeted_interactions.py` | V2.0.4 targeted factorial experiment runner | Explicitly V2 experiment tooling; excluded from V3 event catalogue. |

## 3. Finding

Within the complete current Python source directory, the only V3 modules identified as directly appending lifecycle/state-transition event records are:
- `social_groups.py`, with eight group/party registry transition types;
- `social_relationship_episodes.py`, with relationship episode start/end transitions.

Other V3 domain modules store explicit inputs, observations, evidence, scenario fixtures or derived diagnostics. The V2.0.4 source and V2 targeted experiment runner are excluded.

This is stronger than the earlier focused module review because it accounts for every file in the current source directory. It still does not prove that every future model mechanism is represented, nor does it inspect every test helper, notebook, external dataset or future module. Catalogue coverage must continue to be checked against the model-process/state-transition inventory as V3 evolves.

## 4. Consequence

The ten entries proposed in V3-ARCH-EVENT-CATALOGUE-INITIAL-001 are a defensible first set of explicit V3 registry transitions from the current Python source. They are not a complete catalogue of all significant social events that a future V3 model may generate.

No new event type, scientific mechanism, scheduler, schema, implementation or release is approved by this audit.
