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


## Retry result and runner diagnostics — 23 December 2026

The five failed workflows above were rerun (attempt 2) on PR #59 head `3f1e168083e00956f88f9f5029e9fb6b08fb62d4`. All five retries again completed with **failure**:

| Workflow | Retry run | Job ID | Result |
|---|---:|---:|---|
| V3 Registry Event Adapter CI | 51377673580 | 158761041347 | Failure |
| Python Code Quality | 51377673579 | 158761057552 | Failure |
| Python CI | 51377673654 | 158761072864 | Failure |
| V3 Collective Action H0 CI | 51377673583 | 158761093534 | Failure |
| V3 Common Scheduler Scenario Harness CI | 51377673587 | 158761101004 | Failure |

The job records now expose a consistent pre-step failure pattern: each job has an empty `steps` array, `runner_id=0`, an empty runner name, and a runtime of approximately 7–8 seconds between start and completion. Check-run output contains no title, summary or text. The log-download endpoint returns 404. The check-run records each report one annotation, but the connector's available fetch interface did not expose the annotation payload.

**Interpretation:** the evidence points to a failure before a normal GitHub-hosted runner began executing workflow steps. It does not identify the underlying cause, and it does not establish a code, Ruff, pytest or workflow-command failure. The adapter remains unverified; no tests are claimed to have passed or failed at the test-step level.

PR #59 remains open, draft, mergeable and unmerged. No code changes, merge, tag or release were made in response to these infrastructure-level results. Further adapter integration is paused until actionable runner/annotation diagnostics or an independent execution path is available. The GitHub repository remains the canonical documentation source; the ChatGPT Library copy has not been updated because the prior Library upload attempts produced recurring errors.


## Follow-up CI inspection — 24 December 2026

A further inspection of PR #59 head `3bc18aedecf84a276ea63dcffc1428eb31c195ef` found five additional pull-request workflow runs:

| Workflow | Run | Job ID | Result |
|---|---:|---:|---|
| Python Code Quality | 51388822654 | 158777694855 | Failure |
| Python CI | 51388822301 | 158777693584 | Failure |
| V3 Common Scheduler Scenario Harness CI | 51388822435 | 158777694140 | Failure |
| V3 Registry Event Adapter CI | 51388822619 | 158777694781 | Failure |
| V3 Collective Action H0 CI | 51388822343 | 158777694547 | Failure |

All five job records again contain no step records, report `runner_id=0` and an empty runner name, and provide no job log URL. The registry adapter job ran from 17:01:09Z to 17:01:15Z (six seconds). The connector's generic GitHub fetch interface rejects the per-check-run annotations endpoint as unsupported, so the one-annotation payload cannot be inspected through the available connection. The run-level jobs endpoint itself is readable and confirms the empty-step/runner-zero state.

This repeats the pre-step failure signature from the previous attempts. It still does **not** establish the cause, and it is not evidence of a failing test or lint command. The adapter remains unverified and downstream event-log integration remains paused. No source changes, reruns, merges, tags or releases were made during this inspection.

**Action needed to unblock diagnosis:** inspect the failed **V3 Registry Event Adapter CI** check for PR #59 on GitHub and share the annotation/message shown for the failure (a screenshot or copied text is sufficient). The same can be done for one of the other failed checks if the adapter check has no useful annotation. This is the smallest piece of evidence the connected GitHub interface currently cannot retrieve.

PR #59 remains open, draft and unmerged. The repository status document is updated with this inspection; the ChatGPT Library copy remains not updated because previous upload attempts produced recurring errors.


## User-reported common-harness workflow display — 24 December 2026

The user reports that GitHub identifies the failure as occurring in `common-harness-ci.yml`, but the UI provides neither an error message nor a line number. In the current PR branch, the corresponding checked-in workflow is named `.github/workflows/v3-scheduler-common-harness-ci.yml`; a file literally named `.github/workflows/common-harness-ci.yml` is not present at this branch head. The workflow display label is **V3 Common Scheduler Scenario Harness CI**.

The workflow definition contains one job, `common-scheduler-harness`, configured for `ubuntu-latest`. Its steps are checkouts of the repository and five prototype branches, Python 3.13 setup, dependency installation, Ruff lint, pytest for the common harness/adapters, and compileall. The latest reported run for this workflow (run **51388822435**, job **158777694140**) had no step records, no runner assignment (`runner_id=0`, blank runner name), and no job log URL. Consequently, none of those declared workflow commands is shown to have started. A missing line number is consistent with failure before runner/step execution; it does not identify a YAML line or command as defective.

The workflow file was read directly from the PR branch and its contents are available for review. No obvious command-level error can be inferred from the empty-step job record. The exact GitHub-side failure remains unknown because the job annotation/message is not exposed by the connected interface and the user reports that the GitHub UI itself gives no detail. We should not alter the workflow speculatively. The next useful diagnostic would be a fresh, deliberately minimal workflow/job on the same branch (checkout only, no external prototype checkouts or dependencies) to determine whether runner provisioning works for this repository; that should be a separate diagnostic change, not mixed into the adapter implementation.

PR #59 remains open, draft, mergeable and unmerged at the time of this note. No code changes, workflow changes, merge, tag or release were made during this investigation. GitHub documentation updated and read back; the ChatGPT Library copy remains not updated due recurring upload errors.


## Minimal runner-startup diagnostic added — 24 December 2026

At the user's request, a separate minimal workflow was added at `.github/workflows/v3-runner-startup-diagnostic.yml` on this PR branch. It has two triggers: manual `workflow_dispatch`, and a push to this branch when this workflow file changes. Its single job uses `ubuntu-latest`, checks out only the repository with `actions/checkout@v4`, prints a success marker, and reports the Python version. It deliberately omits prototype checkouts, dependency installation, Ruff, pytest and project-specific commands.

The workflow file was committed as **`d08993afcac320ffb5411376b0cab35883cc9b9d`**. Immediate queries of GitHub Actions runs for that commit returned no runs for either `push` or `pull_request`. Therefore the diagnostic workflow is committed, but **its execution has not yet been observed**; no pass/fail conclusion is possible. The next step is to check whether GitHub creates the push-triggered run, or dispatch it manually if the connected GitHub actions interface exposes that operation.

This diagnostic does not modify the common scheduler harness workflow or adapter implementation. PR #59 remains open, draft and unmerged. No merge, tag or release was made.


## Minimal runner-startup diagnostic result — 24 December 2026

The push trigger did create **V3 Runner Startup Diagnostic** run **51397964202** for commit `d08993afcac320ffb5411376b0cab35883cc9b9d`. GitHub reports the run as **completed / failure**. Its only job, `runner-startup` (job **158809468725**), also reports failure, but the jobs endpoint returns `steps=null` and no job log URL. Thus neither the checkout step nor the success-marker/Python-version step is reported as having run.

This is a useful isolation result: the minimal workflow, containing only a hosted-runner job, one standard repository checkout, and a trivial shell command, fails with the same no-step/no-log signature as the larger workflows. The evidence therefore shifts the likely fault away from the common-harness workflow commands and project-specific dependency/prototype checkout steps, toward a GitHub Actions workflow/job startup or runner-provisioning problem affecting this repository. The exact GitHub-side cause remains unconfirmed; no failing command or YAML line can be identified from the available job record.

The diagnostic workflow itself is committed and read back successfully. PR #59 remains open, draft, mergeable and unmerged at the latest inspection. No adapter or scheduler source was changed, and no merge, tag or release was made. The adapter remains unverified because no test step has executed.


## Billing/quota hypothesis raised — 24 December 2026

The user asked whether the repeated GitHub Actions failures could be caused by exhausting the GitHub Free allowance. This is a plausible, unverified hypothesis because the repository is private and GitHub Free includes a finite monthly compute allowance for eligible private-repository hosted-runner usage. Current GitHub billing documentation expresses the Free allowance as **US$12 of included compute usage per month**; standard Linux runner usage is priced at US$0.006/minute, equivalent to approximately **2,000 Linux runner minutes** if all allowance were used only for that runner type. Eligible compute usage is shared with cloud sandbox compute/memory, and charges are assigned to the repository owner. If included usage is exhausted and there is no valid payment method or available budget, GitHub states that further usage is blocked. Standard hosted runners in public repositories are free. See GitHub Docs: Billing and usage (https://docs.github.com/en/actions/concepts/billing-and-usage), GitHub Actions billing (https://docs.github.com/en/billing/concepts/product-billing/github-actions), and GitHub plans (https://docs.github.com/en/get-started/learning-about-github/githubs-plans).

This hypothesis has **not** been confirmed from the account's billing data. The no-step/no-runner diagnostic failure is compatible with an Actions service/billing block but does not identify billing as the cause. The repository owner's billing page should be checked for current-period included compute usage, Actions usage, budget exhaustion, payment method status, and any billing/usage warning. If usage is not exhausted, investigate repository/org Actions policy, runner provisioning, or a GitHub service-side issue. Do not change repository visibility or enable paid overages merely as a diagnostic without the user's decision.

The minimal diagnostic workflow still reports failure with no steps or job logs (run 51397964202, job 158809468725). The adapter remains unverified. No source or workflow changes were made in this investigation. No merge, tag or release was made.


## Independent ChatGPT execution pilot — 24 December 2026

The user authorised attempts to execute tests outside GitHub Actions. A direct git clone from the ChatGPT container was attempted against the private repository and failed because that execution environment could not resolve github.com (DNS/network access unavailable). This reproduces the previously observed limitation of the Linux execution environment.

A connector-assisted alternative succeeded for a focused pilot. The GitHub connector retrieved the branch ref and recursive Git tree for commit f6c5cec8fe4baefd07812c47057f0b79f3c88458, and retrieved the adapter source, adapter test file, and the two source modules required by those tests. A fresh workspace was assembled at /mnt/data/sds-clean-workspace in the ChatGPT Python execution environment. The adapter implementation was materialised from the retrieved source. The two small dependency modules and test file were reconstructed from the corresponding retrieved GitHub file contents for this isolated run; therefore this was a connector-assisted source snapshot, not a byte-for-byte full repository checkout. No repository files were changed.

Executed:
- python -m pytest -q implementations/python/tests/test_registry_event_adapters.py — 10 passed in 0.08 seconds.
- python -m compileall -q implementations/python/src implementations/python/tests — passed for the four materialised Python files.

Environment: Python provided by the ChatGPT execution environment; pytest 9.0.2. Ruff was not installed, and installing dependencies from the network was not attempted because outbound network/DNS is unavailable. Thus Ruff lint/format checks were not run. No coverage claim is made. The unrelated spreadsheet-runtime warmup emitted a startup warning from the execution harness, but did not prevent pytest or compileall from completing successfully.

Conclusion: an independent, no-GitHub-Actions test path is feasible for focused tests. The first pilot passed all ten adapter contract tests and Python compilation. The remaining limitation is repository-scale materialisation: direct clone is blocked, while connector-based retrieval can fetch the Git tree and individual text files. A fuller test run requires assembling the complete Python source/test/configuration set from that pinned tree, preserving file contents exactly, and ensuring all declared dependencies are available. Until then, the result is a successful focused pilot, not a full Python-suite verification or a substitute for all CI checks.

No GitHub Actions runs were triggered by this pilot. No code, workflow, branch, PR, merge, tag or release was changed. PR #59 remains open/draft/unmerged as previously recorded.

## Current-head static review and acceptance status — 24 December 2026

Reviewed commit: `9755ffe8c7e32f23f7c790269baa76b888379cf6`.

- The current adapter source and test module were read back from GitHub.
- The test module contains 18 test functions and 27 cases by static enumeration.
- No definite source-mapping defect was identified in static review.
- Residual test recommendations: producer tick monotonicity, sequence gaps, multiple instances of one producer class with distinct stream IDs, and invalid relationship-path ticks.
- Repeated full-snapshot ingestion needs a future per-stream cursor or idempotent sink keyed by `(run_id, producer_stream_id, producer_sequence)`.
- The prior 10-test focused pilot passed on an earlier source snapshot only. It does not verify this expanded current head.
- Current-head adapter pytest, Ruff lint/format, compile checks and full regression have not been run. Actions failures exposed no runner assignment/steps; compute is exhausted and the Python execution environment was unavailable at last attempt.

**Conclusion:** static review complete; adapter acceptance remains pending execution verification. The adapter is not the complete configurable event logger. The integration boundary is proposed in `V3_0_2_EVENT_LOG_INTEGRATION_BOUNDARY_PROPOSAL_001.md`. No storage/UI/default policy or scheduler integration is selected.
