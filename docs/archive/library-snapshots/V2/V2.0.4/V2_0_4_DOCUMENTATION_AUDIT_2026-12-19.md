# Archived Library snapshot: V2_0_4_DOCUMENTATION_AUDIT_2026-12-19.md

**Original Library path:** `/social dynamics/V2/V2.0.4/V2_0_4_DOCUMENTATION_AUDIT_2026-12-19.md`  
**Status:** Historical snapshot; later Git records supersede old status claims. Former project title normalised.

---

# V2.0.4 Documentation Audit

**Project:** Social Dynamics Simulation  
**Audit date:** 19 December 2026  
**Scope:** V2.0.4 release and control documentation, Library records, and the merged GitHub repository state.  
**Audit status:** Review completed; documentation reconciliation partly implemented. No V2.0.4 model source, tests, experiment outputs or scientific conclusions were altered.

## 1. Executive conclusion

The V2.0.4 scientific and experimental record is substantial and internally coherent on its main methods and results. The five-step statistical/sensitivity programme, paired common-random-number analysis, orthogonal-array aliasing qualification, targeted 3x3 follow-up experiments, and stated limitations are documented consistently across the analysis report, test report, README, and the twelve retrospective control records.

The main documentation problem is not missing scientific content. It is that several administrative and repository-status records pre-date the successful source transfer, GitHub Actions run, and merge of pull request #1. They therefore describe a repository state that is no longer current. These historical records should be retained as dated evidence, with a new current-status record added rather than silently rewriting their historical statements.

## 2. Verified current engineering facts

- Repository: `andy-sizer/social_dynamics_simulation`.
- Pull request #1, `Introduce PR-based repository workflow`, is closed and merged.
- Merge commit: `f3af834a0f46f137d572e22b5e9e8d96129ea994`.
- PR head commit containing the V2.0.4 source additions: `d3ebb969217053bf687b088a3d8922b407306274`.
- GitHub Actions Python CI run #21, run ID `50480521370`, completed with conclusion `success` against the PR head commit.
- The ten transferred V2.0.4 files are present on `main`; the three principal Python source files were read back from GitHub and their blob hashes match the previously verified source hashes:
  - `social_dynamics.py`: `b23baf16ddb790f568d8f76354afa58688ff6d51`
  - `sensitivity_runner.py`: `c045bdafb37a1dfdfd03be70e3b9123285c1b89c`
  - `targeted_interactions.py`: `d44d32c552b8942e12982c33667942748a77ceb0`
- The local V2.0.4 test suite previously passed 23 tests; Python compilation passed. The GitHub Actions workflow runs pytest and compileall; run #21 passed.
- The pull request description still contains an earlier statement that source files were not present and that the PR was process scaffolding only. That description was stale by the time the completed PR was merged; preserve it as the submitted PR description, but do not use it as the current repository status.

**Not confirmed by this audit:** the existence and target commit of a `v2.0.4` Git tag/GitHub Release, and the existence of the `work/v2.0.5` branch. Do not describe either as completed until independently checked.

## 3. Scientific and experimental documentation findings

### Sound and consistent content

- The V2.0.4 scope is consistently described as statistical/sensitivity work, not a new disaster-mechanism release.
- The three experiment totals agree: preliminary 135/135, full screening 810/810, targeted interactions 2,430/2,430, all reported with zero failures.
- The paired seed-block method is correctly distinguished from treating OA-row runs as independent.
- The 27-row, 12-factor orthogonal array is correctly qualified as a screening design: the main-effects model has rank 25, while the all-pairs model has 289 columns and rank 27.
- The three selected 3x3 interaction pairs, three backgrounds, 30 common seed blocks, four orthogonal contrasts, and within-family Holm adjustment are described consistently.
- The reports appropriately state that these are conditional model results and do not establish external empirical validity or test every possible interaction.
- The retrospective control records explicitly distinguish reconstructed records from contemporaneous records that were not recovered. This is good provenance practice and should be retained.

### Corrections or clarifications needed

1. **Release wording:** the V2.0.4 README in GitHub still says “release candidate” and “verification package prepared”. It should be updated to say that the source baseline has been merged to `main` and CI passed, while separately stating whether the formal tag/release has or has not been created.
2. **Source filenames:** the older Library copy of `README_V2_0_4.md` lists versioned Python filenames. The current GitHub tree uses the agreed unversioned filenames under `implementations/python/src/` and `implementations/python/tests/`. Update the Library README copy to match the current repository layout, while preserving the original source ZIP as immutable historical input.
3. **Test-report distinction:** the original test report records the local 23-test result on Python 3.13.5. Add a separate CI verification entry for GitHub Actions run #21; do not conflate the local test execution with the hosted CI execution.
4. **Release acceptance:** the acceptance record should be supplemented with the merged PR, merge commit, successful CI run, and the outstanding tag/release verification. Do not invent a named signatory or claim independent review.
5. **Repository status:** the 18–19 December repository execution-status records and the V2.0.5 version-control decision contain earlier “not transferred / not merged / pending” statements. Retain those documents as dated history and supersede their current-state conclusions with a dated status addendum.
6. **Document register:** add the current repository-status addendum and this audit report to the register when reconciliation is complete.

## 4. Engineering workflow issue to resolve before V2.0.5

The current `.github/workflows/python-ci.yml` push trigger includes `main`, `bootstrap/**`, `development/**`, and `v2/**`. The agreed V2.0.5 development branch name is `work/v2.0.5`, which is not matched by those push-branch patterns. Pull requests targeting `main` are covered, but ordinary pushes to `work/v2.0.5` would not trigger the push workflow.

Before V2.0.5 development starts, amend the push trigger to include `work/**` (or use an explicitly agreed broader branch policy). Also consider changing the step label “Run V2.0.4 tests” to the neutral “Run Python tests”, so the workflow remains correctly labelled for subsequent versions. This is a CI configuration correction, not a V2.0.4 model change.

The repository branch-protection setting was recorded as disabled in the PR description. It should be checked and, if the available GitHub plan permits, enabled before treating PR-only changes as technically enforced. Until then, the PR-based workflow is a team/project convention, not an enforced repository rule.

## 5. Document-by-document audit disposition

| Document group | Audit finding | Disposition |
|---|---|---|
| 01 Scope and objectives | Consistent with frozen V2.0.4 scope | Retain; no substantive change |
| 02 Plan and milestones | Retrospective reconstruction; correctly marks unrecovered schedule/owners | Retain; no substantive change |
| 03 Requirements and traceability | Honest reconstruction, not a false original baseline | Retain; add repository traceability after release status is verified |
| 04 Experiment protocol | Consistent with reported design and run totals | Retain |
| 05 Statistical analysis plan | Consistent with analysis report | Retain |
| 06 Risk and issue register | Appropriate retrospective risks and limitations | Retain; close only the repository-publication risk with evidence |
| 07 Change/configuration control | Freeze decision is correct; lacks final Git commit/CI identity | Supplement with current repository identity |
| 08 Test and QA plan | Local 23-test and experiment totals correct; hosted CI not recorded | Supplement with CI run #21 |
| 09 Release acceptance/sign-off | Correctly avoids fabricated sign-off; repository merge/CI absent | Supplement; tag/release still to verify |
| 10 Document register | Library publication evidence is recorded; repository status not current | Update after addenda are published |
| 11 Provenance and evidence | Scientific evidence lineage is useful; source/repository identity incomplete | Supplement with GitHub paths and verified blob hashes |
| 12 Outstanding actions/lessons | Scientific qualifications remain relevant; repository publication action is now complete | Update disposition; keep empirical validation and further research as open future work |
| README_V2_0_4.md | Scientific content sound; old filenames and candidate status | Revise Library copy and GitHub copy consistently |
| TEST_REPORT_V2_0_4.md | Local test report is accurate for its execution | Add separate hosted CI record |
| V2_0_4_ANALYSIS_REPORT.md | Findings and qualifications are internally consistent | Retain; no change to scientific conclusions |
| V2.0.4 release status | Accurate for 18 December, but not current after merge | Preserve and supersede with current-status addendum |
| V2.0.5 version-control decision | Freeze and next-version decision remain controlling; implementation status is stale | Preserve decision; append implementation-status update |

## 6. Recommended reconciliation sequence

1. Publish a dated repository/release-status addendum recording PR #1 merge, merge commit, CI run #21 success, source paths and verified blob hashes. Explicitly mark tag/release status as pending verification.
2. Revise the V2.0.4 README in the Library and GitHub to use the current unversioned source filenames and accurate release wording.
3. Add a CI verification section to the test/QA and release acceptance records, retaining the original local test result as a separate item.
4. Update the document register, provenance register, risk register, and outstanding-actions record to point to the new addendum and close only the completed repository-transfer/CI tasks.
5. Correct the CI branch trigger for `work/v2.0.5` before creating or using that branch.
6. Only after the V2.0.4 release tag/Release and its target commit have been verified should the V2.0.5 working branch be created from that exact baseline.

## 7. Preservation rules

- Do not alter V2.0.4 model source, tests, experiment outputs, manifests, or scientific conclusions as part of documentation reconciliation.
- Do not delete the dated 18–19 December status records; they are evidence of the sequence of work and earlier blockers.
- Keep the original source and experiment evidence archives immutable.
- Use unversioned filenames for active source modules; preserve historical source versions through Git history, tags and releases.
- Markdown remains the authoritative format for project documentation.

## 8. Audit conclusion

The V2.0.4 scientific record is fit to carry forward. The administrative record needs a small, controlled reconciliation, not a rewrite. The most important pre-V2.0.5 action is to correct the CI push trigger for `work/v2.0.5` and establish the exact V2.0.4 tag/commit boundary. No V2.0.4 model-code changes are recommended.


## 9. Reconciliation work completed after the audit

The following actions have since been carried out:

- Published this audit report and the current V2.0.4 repository/release-status addendum in the V2.0.4 Library folder; both were read back and verified.
- Updated the Library copy of `README_V2_0_4.md` to reflect the merged source baseline, successful CI, active unversioned source filenames and current repository paths; read-back verified.
- Updated Library records 07 (change/configuration), 08 (QA), 09 (release acceptance), 10 (document register), 11 (provenance) and 12 (outstanding actions) with current repository and CI evidence; all revised files were read back and verified.
- Published `GITHUB_FILE_TRANSFER_PROCEDURE_2026-12-19.md`, recording the agreed default hash-verified transfer process for text files and the byte-preserving safeguard for binary files.
- Published `V2_0_5_PRE_DEVELOPMENT_READINESS.md` in the V2.0.5 folder. It records the version boundary, six-layer testing model, engineering controls and scope gate.
- Opened GitHub PR [#2](https://github.com/andy-sizer/social_dynamics_simulation/pull/2) with GitHub README/test-report updates and the CI trigger correction for `work/**`. GitHub Actions run #23 (ID `50483142947`) passed all steps, including dependency installation, pytest and compileall. PR #2 remains open and mergeable; it has not been merged.

## 10. Remaining gates

1. Review and merge PR #2.
2. Create and verify the formal `v2.0.4` tag/GitHub Release at the agreed baseline commit.
3. Create `work/v2.0.5` from that exact tagged commit.
4. Agree the substantive V2.0.5 model scope, requirements and acceptance criteria before implementation.
5. Verify repository branch-protection settings; the PR #1 description recorded protection as disabled.

The scientific content of V2.0.4 remains frozen. The audit and reconciliation have changed only documentation and the CI workflow proposal on an unmerged branch.