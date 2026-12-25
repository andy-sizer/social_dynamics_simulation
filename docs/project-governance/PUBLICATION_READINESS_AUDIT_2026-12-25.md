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

The publication-readiness/licence pull request is #62. The only open issue identified in the current issue search is #61, which records that Actions jobs could not start under the exhausted private-repository compute allowance. No open PR reviews, inline review threads, or PR conversation comments were returned for #52–#57, #59, or #62. Issue #61 has no comments.

This audit did not inspect every comment and review on all closed historical pull requests and issues. That remains an outstanding check before publication.

## 3. Credential and sensitive-file checks

The recursive Git tree was inspected for all 14 branches. All tree responses were complete (not truncated). No file paths matched the targeted credential/private-key patterns, including environment files, private keys, credential/secret/password/token files, backup files, or common private-key extensions.

The root `.gitignore` excludes common local environment and credential locations, including `.env`, `.envrc`, Python virtual environments, `.pypirc`, and Streamlit secrets.

Earlier targeted code searches on the default branch for selected credential markers and known private-workflow strings returned no matches. These checks are useful but limited.

**Important limitation:** no dedicated Gitleaks/TruffleHog-style scan of every blob in every branch and the complete Git history has been completed. The audit therefore does not certify the absence of secrets in historical file contents or all commit objects.

## 4. Commit metadata and history

Existing commit metadata includes personal email addresses. The maintainer has explicitly accepted that exposure and instructed that Git history be preserved. No commits have been rewritten.

Future commits should use the GitHub-provided private `noreply` address. This is a prospective privacy measure only.

## 5. GitHub Actions and workflow review

A static review of the 14 workflows on the latest scheduler development branch found:

- workflow permissions were read-only for repository contents;
- no `pull_request_target` or `workflow_run` triggers were identified;
- no explicit `secrets.NAME` references were identified;
- workflows use standard GitHub-hosted Ubuntu runners;
- third-party actions are generally referenced by version tags (for example, `@v4`) rather than immutable commit SHAs.

Pinning external actions to verified immutable commit SHAs is recommended as a hardening improvement. The review was static and did not constitute a complete supply-chain or dependency audit.

The private repository's free Actions compute allowance is exhausted. Recent jobs have failed before steps were available; this is not evidence of test failures and is not a passing result. No paid compute was used. Making the repository public may provide the standard public-repository hosted-runner allowance, but this has not been tested because visibility has not changed.

## 6. Licensing and project-facing documentation

PR #62 prepares:

- the Apache License, Version 2.0, for software source code and software-related configuration;
- `LICENSE-SCOPE.md`, separating software from research and supporting materials;
- a revised public README and documentation index;
- updated current governance/architecture statements that avoid describing private working tools as part of the public project interface;
- `CONTRIBUTING.md` and `SECURITY.md`.

The copyright attribution in `LICENSE` reads “Social Dynamics Simulation contributors”. The maintainer explicitly confirmed on 25 December 2026 that this wording is acceptable. This confirmation resolves the wording question; it does not independently establish ownership or authority for every contribution included in the licensed scope. Rights to license all included code under Apache-2.0 must still be verified.

Historical migration records are retained for provenance and may still mention earlier working tools or archive paths. They are not current public workflow instructions. This audit has not reviewed every historical document for unnecessary internal operational detail.

## 7. Remaining publication gates

The repository is **not yet cleared for public visibility**. Before changing visibility:

1. Complete a dedicated secret scan across every branch and the full Git history; investigate and remediate any findings without rewriting history unless separately authorised.
2. Review closed historical pull-request and issue discussions for material that should not be public.
3. Verify rights to license all software included in the Apache-2.0 scope. The copyright wording itself has been approved.
4. Review and approve PR #62, including the software/documentation/data licence boundary.
5. Decide whether to pin third-party Actions to immutable commit SHAs before publication or record this as a post-publication hardening task.
6. Recheck the final repository state immediately before changing visibility.

No repository visibility change, merge, release, branch deletion, or history rewrite was made as part of this audit.

## 8. Verification snapshot

- Default branch at audit start: `e4a048f9c8f12b38effb39f739b04639b9b43035`.
- Initial publication branch commit before the audit record and final documentation updates: `b2bc7919e2ac69630aed26d46d873fb7e27baee5`. The current PR head is shown in the live PR metadata.
- Licence and public-readiness changes are proposed in PR #62 and are not yet on `main`.
- This report is an audit snapshot, not a security certification or approval to make the repository public.
