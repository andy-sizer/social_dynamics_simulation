# Public Publication Readiness Audit

**Audit date:** 25 December 2026  
**Repository:** `andy-sizer/social_dynamics_simulation`  
**Audit status:** In progress; not publication-cleared  
**Visibility at audit:** Private

## 1. Decisions governing this audit

The project maintainer has decided to:

- preserve existing Git history, including existing commit email metadata; no history rewrite is authorised;
- accept the exposure of existing email metadata when the repository is made public;
- license the software openly under the Apache License, Version 2.0;
- accept the copyright attribution “Social Dynamics Simulation contributors” in the proposed licence;
- keep research documentation, datasets, generated outputs, images, and third-party materials outside the software licence unless separately licensed.

For future commits, configure Git to use the account's GitHub-provided private `noreply` address. This affects future commits only and does not remove existing metadata.

## 2. Repository and branch exposure

The repository remains private. The branch inventory returned 14 branches:

- `main`
- `publication/apache-2.0-software-license`
- `v3.0.1`
- `v3.0.1-collective-action-h0-implementation`
- `v3.0.2`
- `v3.0.2-anylogic-engine-hybrid-prototype`
- `v3.0.2-fixed-step-abm-prototype`
- `v3.0.2-mason-event-scheduler-prototype`
- `v3.0.2-mesa-hybrid-abm-prototype`
- `v3.0.2-research-and-governance-work`
- `v3.0.2-scheduler-common-scenarios-harness`
- `v3.0.2-scheduler-s10-s14-ci-refresh`
- `v3.0.2-scheduler-s10-s14-correctness`
- `v3.0.2-simpy-process-des-prototype`

A public visibility change exposes all branches, not just `main`.

At the audit snapshot, seven scheduler experiment pull requests remain open and unmerged: #52–#57 and #59. They contain the five independent scheduler prototypes, the common scenario harness, and additional correctness scenarios. These are legitimate ongoing research/engineering work, but they will be visible as work in progress.

The publication-readiness/licence pull request is #62. The only open issue identified in the current issue search is #61, which records that Actions jobs could not start under the exhausted private-repository compute allowance.

## 3. Credential and sensitive-file checks

The recursive Git tree was previously inspected for all 14 branches. All tree responses were complete (not truncated). No file paths matched the targeted credential/private-key patterns, including environment files, private keys, credential/secret/password/token files, backup files, or common private-key extensions.

The root `.gitignore` excludes common local environment and credential locations, including `.env`, `.envrc`, Python virtual environments, `.pypirc`, and Streamlit secrets.

Additional GitHub code searches against the default branch returned zero matches for these indicators: `ghp_`, `github_pat_`, `AKIA`, `BEGIN PRIVATE KEY`, `client_secret`, `api_key`, `password=`, `token=`, and `secret=`. These are targeted searches, not a general secret scanner, and GitHub code search covers the default branch rather than every branch.

**Critical limitation:** a dedicated Gitleaks/TruffleHog-style scan of every blob in every branch and the complete Git history has not been run. The GitHub connector did not expose the secret-scanning alerts endpoint, and the available execution environments do not have network access or an installed secret-scanning binary. The audit therefore cannot certify the absence of secrets in historical file contents, non-default branch contents, or all commit objects.

The full-history secret scan remains a hard publication gate. It must be run in a network-enabled environment with a dedicated scanner against the complete Git history and all refs. Any findings must be assessed and remediated; do not rewrite history without separate maintainer authorisation.

## 4. Commit metadata, authorship evidence, and rights

Existing commit metadata includes personal email addresses. The maintainer has explicitly accepted that exposure and instructed that Git history be preserved. No commits have been rewritten.

A paginated GitHub commit-history query returned 165 commits (100 on the first page and 65 on the second). All 165 commit-author records used the same author name and account-associated email; no additional commit author was identified in that history snapshot. This is useful provenance evidence, but Git metadata alone is not legal proof of copyright ownership or authority.

The maintainer approved the attribution wording “Social Dynamics Simulation contributors”. The project licence applies to the Simulation's own software source code and software-related configuration only. Third-party software, libraries, packages, and tools retain their own copyright and licence terms and are not relicensed by the project; any applicable notices must be preserved when components are redistributed. Research documentation, datasets, generated outputs, images, and other supporting materials remain outside the software licence unless separately licensed. The maintainer's rights/provenance confirmation therefore concerns the project's own software contributions and authority to license those contributions, not ownership of third-party dependencies.

Future commits should use the GitHub-provided private `noreply` address. This is a prospective privacy measure only.

## 5. GitHub Actions and workflow review

A static review of the 14 workflows on the latest scheduler development branch found:

- workflow permissions were read-only for repository contents;
- no `pull_request_target` or `workflow_run` triggers were identified;
- no explicit `secrets.NAME` references were identified;
- workflows use standard GitHub-hosted Ubuntu runners;
- third-party actions are limited to the official `actions/checkout@v4`, `actions/setup-python@v5`, and `actions/upload-artifact@v4` references.

The maintainer-facing decision for this publication cycle is to record immutable-SHA pinning as **post-publication hardening**, not a pre-publication gate. This is a conscious risk-based deferral: the reviewed workflows use only the three official Actions above, request read-only contents permissions, contain no explicit secret references, and do not use the higher-risk `pull_request_target` or `workflow_run` triggers. Version tags remain mutable, so pinning each action to a verified full commit SHA is still recommended and should be tracked as a follow-up hardening task. This decision is not a claim that tag pinning is equivalent to immutable pinning.

The review was static and did not constitute a complete supply-chain or dependency audit.

The private repository's free Actions compute allowance is exhausted. Recent jobs have failed before steps were available; this is not evidence of test failures and is not a passing result. No paid compute was used. Making the repository public may provide the standard public-repository hosted-runner allowance, but this has not been tested because visibility has not changed.

## 6. Historical pull-request and issue discussion review

Historical PR discussion timelines through #61 were queried, with PR #62 deliberately excluded for the maintainer's own review. The only substantive historical PR review entry returned was on PR #50. It records five groups of points: incomplete canonical ordering in nested collections; API contract and implementation-status disagreement; partial rather than complete test-matrix coverage; stale lifecycle approval language; and two smaller validation edge cases. It explicitly does not call for new causal mechanisms or changes to V1/V2. That review is historical project feedback, not a publication security finding.

The repository issue records found in the audit were #43, #45, #47, #60, and #61. Their comment histories returned no comments for #43, #45, #60, or #61; #47 had one short comment (“Not an issue”). Issue #61 records the exhausted Actions allowance and is not a test failure report.

No credential or personal-contact disclosures were identified in the returned historical PR/issue discussion material. This check covered the available returned timelines and issue comments; it is not a legal or security guarantee about every attachment or external link.

## 7. Licensing and project-facing documentation

PR #62 prepares:

- the Apache License, Version 2.0, for software source code and software-related configuration;
- `LICENSE-SCOPE.md`, separating software from research and supporting materials;
- a revised public README and documentation index;
- updated current governance/architecture statements that avoid describing private working tools as part of the public project interface;
- `CONTRIBUTING.md` and `SECURITY.md`.

The copyright attribution in `LICENSE` reads “Social Dynamics Simulation contributors”. The maintainer explicitly confirmed on 25 December 2026 that this wording is acceptable. No licence-file change was necessary. The licence remains proposed until PR #62 is merged.

Historical migration records are retained for provenance and may still mention earlier working tools or archive paths. They are not current public workflow instructions. This audit has not reviewed every historical document for unnecessary internal operational detail.

## 8. Remaining publication gates

The repository is **not yet cleared for public visibility**. Before changing visibility:

1. Run the dedicated secret scan across every branch and the full Git history in a network-enabled environment with Gitleaks, TruffleHog, or an equivalent tool. This is the principal technical blocker.
2. Complete the maintainer's rights/provenance confirmation that all software in the Apache-2.0 scope is original work the maintainer is authorised to license, or has compatible terms and required notices.
3. Maintainer review of PR #62 is complete: on 25 December 2026 the maintainer confirmed that the changes are acceptable, including the software/documentation/data licence boundary. This does not authorise merge, release, or public visibility.
4. Recheck the final repository state immediately before any visibility change.

Historical PR/issue discussion review is complete for the available returned material. The action-SHA decision is complete: immutable pinning is a post-publication hardening task, not a publication gate.

No repository visibility change, merge, release, branch deletion, or history rewrite was made as part of this audit.

## 9. Verification snapshot

- Default branch at audit start: `e4a048f9c8f12b38effb39f739b04639b9b43035`.
- Publication branch after the prior audit update: `e333bd51923a79f44710773cc0edee86c5c95f33`.
- The audit document is being updated on `publication/apache-2.0-software-license`; the current PR head is shown in live PR metadata.
- Licence and public-readiness changes are proposed in PR #62 and are not yet on `main`.
- This report is an audit snapshot, not a security certification or approval to make the repository public.


## Update — 25 December 2026: maintainer review, scanner workflow, and dependencies

- Maintainer review of PR #62 is complete. On 25 December 2026 the maintainer confirmed that the changes are acceptable, including the software/documentation/data licence boundary. This is not approval to merge, release, or make the repository public.
- A full-history Gitleaks workflow has been added on the separate branch `security/full-history-secret-scan` (commit `cef510fee607a63f5f8975d0616cc017abbb664c`). GitHub Actions run `51713476469` was created by the push and was still queued at the time of this update. No scan result exists yet; the secret-scan gate remains open.
- The workflow uses `actions/checkout@v6` with `fetch-depth: 0` and the MIT-licensed `gacts/gitleaks@v1` action. It must complete, and any findings must be triaged, before the gate can be cleared. Gitleaks scans Git history; removed secrets remain detectable in commit patches. See the upstream Gitleaks documentation for its Git scanning behaviour: https://github.com/gitleaks/gitleaks.
- The current `implementations/python/requirements.txt` lists `numpy`, `pandas`, `matplotlib`, `scipy`, `pytest`, `pytest-cov`, and `hypothesis`. These are third-party packages, not Python standard-library modules. The unpinned file mixes scientific packages and test tooling and does not capture transitive dependencies. Hypothesis declares MPL-2.0; NumPy/SciPy distributions may include additional bundled component notices. A resolved dependency inventory/SBOM is still needed to verify the precise distribution obligations.
- PR #62 remains open and unmerged; repository remains private. No history rewrite, release, or visibility change was performed.

## Current publication gates

1. Full-history secret scan: workflow run `51713476469` queued; wait for completion and review findings.
2. Maintainer rights/provenance confirmation that every source file in the Apache-2.0 software scope is original work the maintainer is authorised to license, or has compatible terms and required notices. This confirmation has not yet been given.
3. Final pre-visibility recheck after the preceding gates.

PR #62 maintainer review is complete and is no longer a remaining gate. The repository is not yet cleared for public visibility.


## Update — 25 December 2026: secret-scan workflow execution result

- Maintainer review of PR #62 is complete. The maintainer confirmed that the changes are acceptable, including the software/documentation/data licence boundary. This is not approval to merge, release, or make the repository public.
- A dedicated full-history Gitleaks workflow was added on branch `security/full-history-secret-scan` (commit `cef510fee607a63f5f8975d0616cc017abbb664c`).
- GitHub Actions run `51713476469` completed with conclusion `failure`. The job record contains no executed steps; the job-step query returned an empty list, and the log download was unavailable. Therefore, **the scanner did not produce a result**. This is not a clean scan and not evidence that secrets were found.
- The immediate failure is consistent with the previously documented exhausted private-repository Actions compute allowance, but the unavailable job logs prevent confirmation of the precise runner-side cause.
- The secret-scan gate remains open. Re-run the workflow when GitHub Actions compute is available, or run Gitleaks against a complete local clone with all refs fetched. The workflow uses `actions/checkout@v6` with `fetch-depth: 0` and the `gacts/gitleaks@v1` action.
- The current `implementations/python/requirements.txt` lists NumPy, pandas, Matplotlib, SciPy, pytest, pytest-cov, and Hypothesis. These are third-party packages, not standard-library modules. The file is unpinned and combines scientific packages with test tooling; transitive and bundled notices still need a resolved inventory. Hypothesis declares MPL-2.0; NumPy and SciPy distributions may include additional bundled component notices.

## Current publication gates

1. Complete and review the full-history secret scan. Run `51713476469` failed before any scanner step executed; no scan result is available.
2. Maintainer rights/provenance confirmation that every source file in the Apache-2.0 software scope is original work the maintainer is authorised to license, or has compatible terms and required notices. This confirmation has not yet been given.
3. Complete final pre-visibility recheck after the preceding gates.

PR #62 maintainer review is complete and is no longer a remaining gate. The repository remains private and is not cleared for public visibility.


## Update — 25 December 2026: explicit third-party software licence boundary

The maintainer proposed the conventional approach of licensing only the Simulation's own software and leaving third-party software subject to its respective licence agreements. This approach is accepted and reflected in `LICENSE-SCOPE.md`.

- Apache-2.0 applies to the Simulation's own software source code and software-related configuration.
- Third-party libraries, packages, tools, and components are not relicensed by the project. They remain under their own copyright, licence terms, and conditions.
- Where third-party components are redistributed, applicable licence texts, copyright notices, attribution requirements, and other required notices must be preserved.
- Research documentation, datasets, generated outputs, images, and other supporting materials remain outside the software licence unless separately licensed.
- The rights/provenance confirmation is limited to the Simulation's own software contributions and the maintainer's authority to license those contributions. It is not a claim of ownership over dependencies.
- The dependency list remains useful for software supply-chain transparency, but an exhaustive dependency SBOM/licence inventory is not a precondition to describing the project's own licence scope. Any actual redistribution obligations still need to be observed.

The secret-scan gate remains open: Actions run `51713476469` failed before scanner steps executed, so there is no full-history scan result. PR #62 remains open/unmerged and the repository remains private.


## Update — 25 December 2026: maintainer rights confirmation

The maintainer explicitly confirmed: “I have the authority to license the simulations software contributions.” This confirmation satisfies the maintainer rights/authority gate for the Simulation's own software contributions within the stated Apache-2.0 scope. It does not assert ownership of third-party dependencies, alter their licences, or remove the obligation to preserve applicable third-party notices when redistributing them.

The remaining publication gates are:
1. Complete and review the full-history secret scan. GitHub Actions run `51713476469` failed before scanner steps executed; no scan result exists.
2. Complete the final pre-visibility recheck after the secret-scan gate is cleared.

The repository remains private. PR #62 remains open and unmerged. This confirmation does not itself authorise merging, releasing, or changing repository visibility.


## Update — 25 December 2026: public visibility and full-history Gitleaks result

- The repository's visibility was changed to public by the maintainer and independently verified through GitHub repository metadata.
- Full-history Gitleaks workflow run [51713476469](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/51713476469) was successfully rerun after the initial attempt had failed before job startup.
- The workflow fetched all branches and tags with `actions/checkout` configured as `fetch-depth: 0`; its log shows the refs for all available branches and tags were fetched.
- Gitleaks 8.30.1 completed successfully: **914 commits scanned**, approximately **2.72 MB** scanned, and the scanner reported **“no leaks found”**. The job and scan step concluded successfully.
- This clears the dedicated Gitleaks full-history scan gate for the refs fetched in that run. It is not a guarantee against every possible secret or disclosure outside the scanned Git history; findings from other sources and any later commits require separate checks.
- No history rewrite, PR #62 merge, release, or branch deletion was performed. PR #62 remains open and unmerged pending final publication review.


## Update — 25 December 2026: final publication review after public visibility

This dated correction supersedes earlier snapshot statements in this report that the repository was private, that the Gitleaks scan was outstanding, or that the rights confirmation was outstanding. Those statements are retained above as historical audit evidence.

### Verified current repository state

- GitHub repository metadata confirms `visibility: public`, `private: false`, default branch `main`, and repository licence metadata `null`.
- The current branch inventory contains 14 branches. All are publicly exposed. The 7 scheduler experiment PRs (#52–#57 and #59) remain open draft PRs targeting `v3.0.2`; they are explicitly experimental and remain unmerged. PR #61 remains an open issue recording the earlier Actions allowance problem.
- No branch in the current branch inventory is protected. Branch protection/ruleset enforcement is therefore not active; this is a recommended operational hardening item, not a blocker to the repository's already-public state.
- PR #62 remains open, unmerged, and targets `main`. Its head is `b83cb86107950ebe916a5734f20cc5b25ac266d2`. Its changed files add the Apache-2.0 licence, licence-scope statement, revised README/docs index/governance/architecture text, contribution guidance, security policy, and this audit.

### Full-history secret scan

- Actions run [51713476469](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/51713476469) completed successfully after rerun.
- The log confirms `fetch-depth: 0`, fetching every branch and tag ref visible to the workflow at that time, followed by Gitleaks 8.30.1.
- Gitleaks reported **914 commits scanned**, approximately **2.72 MB** scanned, and **no leaks found**. The scan step and job concluded successfully.
- This clears the dedicated full-history Gitleaks gate for the refs fetched in that run. It does not certify files or commits added later, external attachments, or every possible disclosure outside Git history.

### Content, licence, and disclosure review

- The proposed `LICENSE` is the standard Apache License 2.0 text with the approved attribution “Social Dynamics Simulation contributors”.
- `LICENSE-SCOPE.md` clearly limits the project's Apache-2.0 grant to its own software source and software-related configuration; it preserves third-party licences/notices and excludes research documentation, datasets, generated outputs, images, and other supporting materials unless separately licensed.
- The revised README accurately distinguishes active V3 development from release readiness and scientific validation. Contribution and security guidance are present on the PR branch.
- The historical discussion review recorded above found no credential or personal-contact disclosures in the available returned PR/issue discussion material. Existing commit email metadata remains exposed by deliberate maintainer decision; history was not rewritten.
- The dependency manifest lists unpinned third-party packages (NumPy, pandas, Matplotlib, SciPy, pytest, pytest-cov, Hypothesis). No packages appear to be vendored in the reviewed root/implementation manifest, but this review did not resolve versions, enumerate transitive dependencies, or produce an SBOM. A version-resolved dependency/licence inventory and immutable-SHA action pinning remain recommended hardening, not findings that invalidate the stated licence boundary.

### Important default-branch distinction

- The current default branch `main` does **not** yet contain `LICENSE`, `LICENSE-SCOPE.md`, `CONTRIBUTING.md`, or `SECURITY.md`; GitHub reports repository licence metadata as `null`.
- The current `main` README still refers to the ChatGPT Library as a transitional archive and links to a migration inventory. The revised public-facing README on PR #62 removes that internal migration framing and accurately explains project status.
- Consequently, PR #62 is the remaining substantive publication-preparation change: until it is merged, the default branch has no project licence grant and continues to display the older README. The Apache-2.0 licence is proposed on the PR branch, not yet effective on `main`.

### Final review conclusion

The final review found no Gitleaks findings and no new disclosure issue in the material reviewed. The maintainer's rights confirmation, PR #62 review, and full-history Gitleaks check are complete. The repository is already public by maintainer decision. The remaining action is to merge PR #62 if the maintainer wishes the public default branch to carry the reviewed licence and current public-facing guidance. No merge, release, tag, branch deletion, history rewrite, or change to experimental PRs was performed during this review.


## Update — 25 December 2026: PR #62 merged into main

The maintainer explicitly authorised merging PR #62. GitHub confirmed the merge succeeded using a merge commit.

- PR: https://github.com/andy-sizer/social_dynamics_simulation/pull/62
- Merge commit: `27373ca5c343b783e64a6df080cf65882054318e`
- PR #62 is closed and merged into `main`.
- Verified on the default branch: `LICENSE`, `LICENSE-SCOPE.md`, `CONTRIBUTING.md`, `SECURITY.md`, and the revised `README.md` are present and readable.
- The Apache-2.0 scope remains limited to the project's own software source code and software-related configuration. Third-party components retain their own licences and required notices; research documentation, datasets, generated outputs, images, and other supporting materials are not automatically covered.
- No release or tag was created. No other PR was merged, no branch was deleted, and no Git history was rewritten.

This update supersedes the earlier statements in this audit that PR #62 remained open/unmerged and that the default branch lacked the reviewed licence and guidance files. Those statements remain above as historical snapshots.

## Update — 25 December 2026: retrying Actions after repository became public

The maintainer asked to rerun the previously failing Actions checks now that the repository is public.

- Reviewed the latest workflow runs for active scheduler S10/S14 CI-refresh PR #59. The two latest failed checks were attached to its current head commit `2d4f7895a39f6bf6bc61bd149a637ce610f50f85`:
  - V3 Registry Event Adapter CI, run `51538355215`.
  - V3 Common Scheduler Scenario Harness CI, run `51538355165`.
- Both failed attempts had empty job-step lists, consistent with failure before any test or lint step executed. These were runner-startup failures, not demonstrated code/test failures.
- Successfully requested reruns of the failed jobs only. Both runs are now on attempt 2 and were verified as `queued` at the time of this update. They have not yet completed; no passing/failing test result is available yet.
- Older failed runs also exist for earlier commits and other scheduler branches. They were not blindly rerun because they are tied to stale commits rather than the current heads of their open draft PRs. Reassess each current PR head and its latest checks before retrying additional workflows.
- No code, workflow definitions, PR state, branches, releases, or tags were changed by this retry operation.

This records the retry request only; the queued attempts must complete and their logs/results be inspected before treating the checks as passed.
## Update — 25 December 2026: results of the Actions retry

Both PR #59 checks completed on retry attempt 2. The runner successfully started, checked out the PR merge ref, installed Python/dependencies, and executed the workflows. The previous runner-startup blockage is no longer preventing these jobs from running.

- **V3 Common Scheduler Scenario Harness CI** — run `51538355165`, attempt 2: **success**. Lint, common harness contract tests, and compilation all passed.
- **V3 Registry Event Adapter CI** — run `51538355215`, attempt 2: **failure** due to formatting only. Ruff lint passed (`All checks passed!`), but `ruff format --check` reported that `implementations/python/src/registry_event_adapters.py` and `implementations/python/tests/test_registry_event_adapters.py` would be reformatted. The registry adapter contract tests and compile step were skipped and have not yet been evaluated by this run.
- This is a genuine formatting-check result, not a runner-startup/compute-allowance failure. No files were changed and no automatic formatting was applied.
- Follow-up: apply the repository's configured Ruff formatting to those two files, commit the change to PR #59's branch, then rerun its checks. Do not treat registry adapter tests as passed until they execute.


## Update — 25 December 2026: PR #59 Ruff corrections and CI verification

The maintainer authorised applying the Ruff formatting fixes to the existing PR #59 branch. The work was kept on `v3.0.2-scheduler-s10-s14-ci-refresh`; no separate PR was created.

### Formatting commits

- `6186b0f03cb6c486abff9b3b2cc30fbe18401959`: added the required blank line after the module docstring in `implementations/python/src/registry_event_adapters.py`.
- `a3bb5b0b1ab512860f6c970bdcd5b019be90fe5c`: removed an extra blank line in `implementations/python/tests/test_registry_event_adapters.py`.
- A subsequent Ruff format-diff run showed two additional line-wrap changes in the adapter source. They were applied in `f1390c0ae452395a16df947c5bbc784c6b3864ca`.
- A temporary diagnostic line was added to the adapter workflow solely to expose Ruff's exact diff, then removed in `0a6c06355dcb1312aedc36611621f30130ebcfa6`. The workflow was fetched again and verified to contain the original `ruff format --check` command and no diagnostic `ruff format --diff` line.

### Final CI results at PR head

The current PR #59 head is `0a6c06355dcb1312aedc36611621f30130ebcfa6`.

- V3 Registry Event Adapter CI, PR run [51721549547](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/51721549547): **success**. Ruff lint passed, Ruff formatting check passed, all **27 registry adapter contract test cases passed**, and source/test compilation passed.
- V3 Common Scheduler Scenario Harness CI, PR run [51721549581](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/51721549581): **success**. Lint passed, all **68 common scheduler harness/adapter tests passed**, and source/test compilation passed.
- The corresponding adapter push run [51721543474](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/51721543474) also completed successfully.
- Earlier intermediate attempts failed while the Ruff formatting corrections were incomplete; those failures were superseded by the successful final runs above.

### Review and merge status

- PR #59 remains **open, draft, unmerged, and mergeable**, targeting `v3.0.2`.
- The PR currently contains 45 changed files. No submitted PR reviews or inline review threads were returned by the review queries.
- The repository's general `python-ci.yml` and `python-quality.yml` workflows do not include `v3.0.2` in their pull-request base-branch filters. They therefore did not run for PR #59. The two dedicated scheduler/adapter workflows passed, but this is not equivalent to a full repository Python CI and quality run.
- Consequently, the targeted CI failures are resolved, but PR #59 is not yet declared ready to merge. The missing general-workflow coverage and the absence of an independent review remain to be addressed. No merge, release, tag, or branch deletion was performed.

## Documentation status — 25 December 2026

- GitHub audit: this update is being committed to `main`; verify the resulting commit and read-back before treating it as complete.
- PR #59: final targeted CI checks passed; remains draft/open/unmerged.
- Project Library: update the matching publication-readiness status record and verify its exact new file ID by read-back.


## Update — 25 December 2026: complete PR #59 CI coverage

The review of PR #59 identified that the general Python CI and Python Code Quality workflows did not include `v3.0.2` in their pull-request base-branch filters. The workflows were therefore not running for this PR, despite their V3 code/test allow-lists including the new scheduler and registry modules.

The filters were corrected on the existing PR branch:

- `19c7c97a5a35b5b6a81bb427f32f22502a2dc137`: add `v3.0.2` as a pull-request target for `.github/workflows/python-ci.yml`.
- `64df9c9582ff77ec2fb14bfb0397ea692ed2a344`: add `v3.0.2` as a pull-request target for `.github/workflows/python-quality.yml`.

All four relevant workflows then ran on the PR head and completed successfully:

- **Python CI**, run [51721811589](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/51721811589): **success**. All **524 tests passed**; the existing V2-targeted coverage gate reported **100.00% line coverage and 100.00% branch coverage**; Python source/test compilation passed; coverage artifacts uploaded successfully.
- **Python Code Quality**, run [51721811439](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/51721811439): **success**. Ruff lint and formatting checks passed for the configured V3 source/test allow-list and changed Python files.
- **V3 Registry Event Adapter CI**, run [51721811459](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/51721811459): **success**. Ruff lint/format, 27 registry adapter contract test cases, and compilation passed.
- **V3 Common Scheduler Scenario Harness CI**, run [51721811500](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/51721811500): **success**. Lint, 68 harness/adapter tests, and compilation passed.

### Current PR status

- Current PR #59 head: `64df9c9582ff77ec2fb14bfb0397ea692ed2a344`.
- PR #59 remains open, draft, unmerged, and mergeable, targeting `v3.0.2`.
- The review API still shows no submitted reviews or inline review threads.
- All four relevant automated workflows are green. The previous CI coverage gap has been corrected.
- No independent review has been supplied and the PR description still identifies this as a draft for correctness review. It has therefore not been converted to ready-for-review and has not been merged. No tag, release, branch deletion, or history rewrite was performed.

## Documentation status — 25 December 2026

- GitHub audit: this complete-CI update is being committed to `main`; verify the resulting commit and read-back.
- PR #59: all four relevant CI workflows pass at head `64df9c9582ff77ec2fb14bfb0397ea692ed2a344`; remains draft/open/unmerged pending review.
- Project Library: update and read back the corresponding status document using the exact new Library file ID.


## Documentation verification — 25 December 2026

- The audit update recording all four successful PR #59 workflows was committed to `main` as `49a8079b93458177137b96eee4c36a2624b91040` and read back from `main`; the file contains the current PR head, 524 passing Python tests, and 100% line/branch coverage.
- The Project Library status record was overwritten at its existing path and read back from the exact returned file ID `file_00000000d35c9206a1e9bae6d9ce9972`; the verified file contains 310 lines and records the same CI results and current PR status.


## Current GitHub integration status correction — 28 December 2026

This dated correction reconciles the earlier branch/PR inventory snapshots in this audit with subsequent GitHub merges. It does not change the licence scope or imply that the repository is undergoing a new public-visibility change.

- PR #62, the Apache-2.0 licence and public-guidance change, was merged into `main` on 25 December 2026 (merge commit `27373ca5c343b783e64a6df080cf65882054318e`). Current repository metadata confirms public visibility and Apache-2.0 licence metadata.
- Scheduler prototype/common-harness/runtime PRs #52–57 and #63–64, plus PR #59, were merged into `v3.0.2` on 25 December. The comparative benchmark/stress PR #65 was also merged into `v3.0.2`.
- PR #66 merged `main` into `v3.0.2`; the reconciled branch was validated on PR #67, and PR #67 merged `v3.0.2` into `main` on 25 December (merge commit `4203fe205a015481a2dbde89ed86df55aa3ba27f`). The final PR #67 head passed all 17 reported workflow runs before merge.
- Accordingly, earlier statements in this audit that PR #62 or PR #52–57/#59 remained open/unmerged are historical snapshots and are superseded by the merge records above.
- These scheduler merges did not select a scheduler winner or change the default. Integrated Social Dynamics Simulation stress remains distinct from the scheduler-engine proxy stress evidence.
- No tag or release was created by PR #62 or PR #67. The Apache-2.0 scope remains limited to project-owned software source and software-related configuration; third-party licences/notices remain applicable, and research documentation, datasets, generated outputs and images are not automatically covered.
