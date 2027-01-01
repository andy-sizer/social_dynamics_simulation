# Git branch synchronisation and pull-request policy

**Status:** Mandatory project workflow policy  
**Origin:** Corrective action recorded during V2.0.6 development, 20 December 2026  
**Applies to:** All development, experiment, review, maintenance and documentation branches.

## Required sequence

A feature branch must incorporate the latest target branch before its pull request is treated as ready to merge. The pre-review validation gate in `CONTRIBUTING.md` also applies: relevant checks must be run and pass before human review is requested.

1. Fetch the latest target/base branch from GitHub.
2. Pull the target/base branch into the working feature branch (merge or rebase according to the branch's established workflow; this project has used merge commits).
3. Resolve conflicts on the feature branch. Preserve intended changes from both sides and inspect the resulting diff.
4. Run the relevant tests and checks on the synchronised branch. For documentation-only changes, inspect the diff and record clearly whether CI ran.
5. Complete the **pre-review validation gate**: run applicable automated checks against the proposed branch head, fix failures, and rerun affected checks. Do not request human review or mark the PR ready until checks pass. If a PR is needed to trigger CI, keep it in draft during validation.
6. Open the pull request for review, or mark the validation draft ready, only after the relevant checks have passed. Record the checked commit SHA and outcomes.
7. Immediately before merging, fetch the target branch again. If it has advanced since the branch was synchronised, pull the new target into the feature branch, resolve conflicts, re-run relevant checks and re-inspect the diff. Any change that invalidates earlier check results requires those checks to be rerun before review resumes.
8. Verify the merge result, merge commit and resulting target-branch head.

## Important safeguards

- GitHub's `mergeable=true` flag is not proof that the feature branch contains the latest target-branch history.
- A successful CI run on an earlier feature-branch head is not proof that the latest synchronised head passed.
- A passing check applies only to the commit and scope actually checked. Do not carry forward a result after relevant changes without rerunning it.
- If CI is not triggered (for example, because a documentation-only change does not match workflow path filters), state that explicitly. Do not describe absent checks as passed.
- Record the target branch name and SHA incorporated, the feature-branch SHA checked, and the relevant CI outcome.
- Do not merge when the current target SHA and the PR's base/synchronisation evidence have not been rechecked.
- Do not treat a draft PR as having received human review. It is a validation mechanism only until checks pass and the PR is marked ready.

## V2.0.6 corrective-action origin

During the V2.0.6 long-horizon experiment work, a feature PR was opened without first incorporating the latest development-branch changes. The project owner identified the omission and required a synchronisation PR before the experiment PR proceeded. The branch was synchronised, the experiment work was subsequently merged into the V2.0.6 development line, and V2.0.6 was later released to `main`.

The incident is retained as the reason for this mandatory gate. The historical Library note describing the intermediate PR state is not current release status; the final V2.0.6 release record and Git history are authoritative.

## Operational checklist

- [ ] Latest target branch fetched.
- [ ] Latest target branch merged/pulled into feature branch.
- [ ] Conflicts resolved and diff inspected.
- [ ] Relevant automated checks run on the proposed branch head.
- [ ] Failures corrected and affected checks rerun.
- [ ] Checks pass before human review is requested, or the non-applicability/explicit exception is recorded.
- [ ] Checked feature-branch SHA and results recorded.
- [ ] Target branch fetched again immediately before merge.
- [ ] No newer target commits remain to be incorporated.
- [ ] Merge result and target-branch head verified.


## Active branch topology and branch lifecycle

The default repository topology is exactly three active branches:

- `main`: released/stable history.
- The current integration branch: the active version line (for V3.0.8, `v3.0.8`). Completed development work is integrated here. The normal release pull request is from this integration branch to `main`.
- The current development branch: the sole active implementation/experiment branch for that version (for V3.0.8, `v3.0.8-development`). It is created from the current integration head and is merged into integration when its work is ready.

This is the default, not a ban on temporary branches. A temporary branch is permitted only where a concrete technical reason makes it useful; its owner is the person/agent who created it, who remains responsible for its lifecycle and status.

### Mandatory pre-creation inspection

Before creating any branch:

1. List the repository branches and identify `main`, the current integration branch and the current development branch.
2. Inspect open pull requests and compare candidate branch heads with their intended base. Determine whether existing development work should be completed and merged before another development branch is created.
3. Reuse the current development branch whenever possible. Do not create a parallel branch merely to separate tasks that can be sequenced on the current development branch.
4. If a current development branch has completed useful work, bring it into integration through the normal reviewed process before creating its successor. If it is obsolete, document why and retire it when repository tooling permits.
5. Do not infer that a branch is disposable from its age, name or divergence alone. Inspect its unique commits and files first.

### Mandatory branch lifecycle and tidying

- A development branch is merged into integration when its work is complete and validated.
- A temporary branch is deleted when its experiment is finished and its useful results have been incorporated or explicitly rejected.
- If a branch must be retained, record a clear status note in the repository identifying its purpose, current state, unique useful content, relationship to integration, and exact future use or reason it is retained.
- The creator is responsible for merging, deleting or documenting branches they create. Do not leave unexplained branches for the project owner to interpret or clean up.
- After each integration, audit the branch set and restore the default three-branch topology as far as repository permissions and available tooling permit.
- If deletion is unavailable, do not silently abandon the branch: record the limitation, branch head, disposition and required cleanup action in the branch-status register.

### V3.0.8 initial branch roles

- Integration: `v3.0.8`.
- Development: `v3.0.8-development`.
- Stable: `main`.

This policy is mandatory for all subsequent SDS versions unless the project owner explicitly changes it.
