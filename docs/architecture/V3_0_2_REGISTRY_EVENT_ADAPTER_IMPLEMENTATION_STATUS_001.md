# V3.0.2 Registry Event Adapter — Implementation Status

**Document ID:** V3-ARCH-EVENT-ADAPTER-IMPL-STATUS-001  
**Date:** 23 December 2026  
**Branch:** `v3.0.2-scheduler-s10-s14-ci-refresh`  
**Status:** Initial implementation committed; verification blocked by PR branch state

## Approved provisions

The user approved both adapter provisions on 23 December 2026:

1. The run coordinator supplies `run_id` and a distinct `producer_stream_id` for each registry instance. Adapters do not generate either identifier.
2. Relationship direction is read from the associated `RelationshipEpisode`; the existing relationship-event source API is unchanged.

The user's no-arbitrary-order rule remains in force: producer-local sequence is preserved, and no cross-stream sequence or chronology is introduced.

## Implementation added

- `implementations/python/src/registry_event_adapters.py`
  - `adapt_group_registry_events(...)`
  - `adapt_relationship_events(...)`
  - immutable structured event records and typed entity references;
  - composite identity `(run_id, producer_stream_id, producer_sequence)`;
  - stable event-type IDs for eight group/party transitions and two relationship transitions;
  - party activity retained from the source registry's `reason` field;
  - relationship evidence references retained from each relationship event, including end evidence;
  - relationship direction resolved from the matching episode snapshot;
  - explicit provenance labels: group/party provenance unknown; relationship provenance externally supplied;
  - unknown event types, missing episodes, mismatched episode identity and invalid producer sequences rejected.
- `implementations/python/tests/test_registry_event_adapters.py`
  - mapping, identity, direction, evidence, purity, immutability, caller context, sequence validation, source consistency and cross-stream non-ordering tests.
- `.github/workflows/v3-registry-event-adapters-ci.yml`
  - focused lint, format, pytest and compile checks.

No registry source API or scientific mechanism was changed. No storage, event selection, output UI, logging configuration or scheduler integration was implemented.

## Verification status

The focused workflow was created and triggered as GitHub Actions run **51371192477**. The run reports **failure**. The Python CI, Python Code Quality and other PR workflows triggered at the same head also reported failure. The GitHub connector returned no step summaries or retrievable job logs, so the failing step and cause could not be established from the available results. No test-pass claim is made.

The latest PR #59 inspection reports the PR open and draft, with `mergeable=false`. The branch therefore needs its merge state reconciled with the target before these CI results can be treated as a meaningful code verification. The adapter implementation has not been merged. No release or tag was created.

## Next verification steps

1. Reconcile the PR branch with the current target branch and confirm GitHub reports it mergeable.
2. Re-run the focused adapter workflow and inspect actual step results.
3. Resolve any lint, formatting, test or integration defects revealed by the run.
4. Read back the source and tests, and update the adapter contract and registers with verified results.

## Scope boundary

This is an initial adapter implementation, not a complete user event-log system. It does not imply that registry state changes are endogenous social processes, nor that all significant model events are yet represented.


## Follow-up verification work — 23 December 2026

Static review identified that the initial adapter source and tests were not formatted to the repository's Ruff formatter. Both files have now been reformatted, and the new adapter source/test paths have been added to the explicit allow-list in `.github/workflows/python-quality.yml`. The implementation semantics were not intentionally changed by this formatting pass.

The branch comparison against `v3.0.1` reports **218 commits ahead and 0 behind**. PR #59 currently reports `mergeable=true`. The GitHub Actions API has not yet returned workflow runs for the latest head `0f064a5a1ea6bf1f09e936e48679c8f1c6f93482`; combined status is empty. The earlier failures remain unexplained because job logs are unavailable. No fresh passing result is claimed.

The next verification gate remains a fresh focused adapter CI run, followed by the existing Python CI and quality workflows. If the workflows do not trigger on the latest commits, a repository-level Actions trigger/permissions issue must be investigated separately from adapter correctness.


## Latest CI attempt — 23 December 2026

A fresh set of workflows was observed on branch head `9ca0a3fc7d60dc140fbf715b9a4a8f41866811fe`:

| Workflow | Run | Reported result |
|---|---:|---|
| V3 Registry Event Adapter CI | 51377480662 | Failure |
| Python Code Quality | 51377480548 | Failure |
| Python CI | 51377480563 | Failure |
| V3 Collective Action H0 CI | 51377480567 | Failure |
| V3 Common Scheduler Scenario Harness CI | 51377480676 | Failure |

For each queried job, GitHub returned no step records (`steps=[]` or `steps=null`) and no usable log URL; downloading the job logs returned 404. This is consistent with a workflow/job startup or reporting failure, but the exact cause cannot be established. It is not evidence that the adapter tests themselves failed, and it is not evidence that they passed. No test result is inferred from these runs.

PR #59 remains open and draft, currently reports `mergeable=true`, and the branch is 221 commits ahead and zero behind `v3.0.1`. The source and test formatting corrections and quality allow-list update are committed. The implementation remains unverified until Actions provides job-step evidence or an independent test execution path is available.
