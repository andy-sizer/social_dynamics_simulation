# Social Dynamics Simulation — Scheduler Stress-Test Implementation Status Update 02

**Date:** 25 December 2026  
**Repository:** `andy-sizer/social_dynamics_simulation`  
**Branch:** `v3.0.2-scheduler-comparative-benchmarks`  
**PR:** [#65](https://github.com/andy-sizer/social_dynamics_simulation/pull/65) — open, unmerged  
**PR head:** `7dc49f8d22e2c687790226e2dfc34db91cddbddd`  
**PR merge-test commit:** `75fa369a16d57b08a3085f52883e63319a38d717`

This update supersedes the previous status update where verification details differ. It records engineering implementation and CI evidence only. It makes no scientific decision and does not select a scheduler.

## Final verification — completed

The report-generation failure seen on the previous attempt was caused by the report generator expecting the obsolete `left_now` / `right_now` isolation schema. The current schema reports adapter outcomes under `isolation_check.adapters`. The workflow was corrected to accept the current adapter map while retaining compatibility with the legacy clock schema in commit `7dc49f8d22e2c687790226e2dfc34db91cddbddd`.

The corrected workflow completed successfully on both the branch-head push and the pull-request merge-test revision:

- **Branch-head benchmark CI:** run [51802910434](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/51802910434), commit `7dc49f8d22e2c687790226e2dfc34db91cddbddd` — both matrix jobs succeeded. Ubuntu 24.04 ran and published the stress report; Ubuntu latest completed comparative benchmark, scaling, RSS, lint, contract tests and compilation, with the stress-only report step intentionally skipped on that matrix leg.
- **PR benchmark CI:** run [51802914766](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/51802914766), PR merge-test commit `75fa369a16d57b08a3085f52883e63319a38d717` — both matrix jobs succeeded. Ubuntu 24.04 generated and uploaded the stress report; Ubuntu latest completed the comparative benchmark, scaling, RSS, lint, contract tests and compilation, with the stress-only report step intentionally skipped.
- **Python Code Quality:** run [51802914871](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/51802914871) — passed; Ruff lint and changed-file formatting passed.
- **Python CI:** run [51802914793](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/51802914793) — passed; full configured Python test suite, source/test compilation and coverage artifact upload passed.

## Stress artifact inspection

The final PR-run artifact `17856000488` was downloaded and inspected. Its SHA-256 digest from GitHub artifact metadata is `136c384365622a8125ef8ffc788848a4c707b76e67a7f8b905c7d8a360608ebd`.

- Stress JSON commit: `75fa369a16d57b08a3085f52883e63319a38d717`, matching the PR merge-test revision.
- **10 workload cases × 5 adapters = 50 scheduler runs.**
- **50 passed; 0 failed.**
- Independent-instance isolation passed for all five adapters: `fixed_step`, `mason_event`, `simpy_process`, `mesa_hybrid`, and `engine_hybrid`.
- The Markdown report and JSON agree on commit, case count, scheduler-run count, pass/fail totals and isolation results.
- The report includes the 10% and 50% activity-duty-cycle workloads and the deterministic clustered/bursty 10,000-event workload.

The branch-head artifact `17854802928` was also inspected. It reports the same 50/50 result and all-five-adapter isolation pass, with its JSON commit matching the branch head `7dc49f8d22e2c687790226e2dfc34db91cddbddd`.

The Ubuntu latest artifact is the comparative benchmark/scaling/RSS artifact; the stress runner is deliberately executed on Ubuntu 24.04 only. Its skipped stress-report step is therefore expected, not a failure.

## Interpretation and remaining qualifications

- These remain scheduler-engine proxy workloads, not integrated Social Dynamics Simulation model runs.
- Interaction fanout is deterministic arithmetic work, not a social-network interaction model.
- Activity duty cycle suppresses callback work on inactive ticks; it does not remove agents or suppress scheduler callback invocation.
- Lifecycle churn is an active/inactive callback classification proxy, not dynamic process registration/removal. Adapter lifecycle capabilities are not uniform.
- Isolation is sequential independent-instance isolation, not concurrent-thread or multi-process isolation.
- EngineHybrid recurring callbacks use interval-end semantics; other adapters use interval-start semantics. Equal callback counts do not imply timestamp equivalence.
- The opt-in large tier has not been run. The 50-run medium tier does not establish behaviour at 10,000 agents or 50,000+ agents / 100,000+ ticks.
- No aggregate scheduler ranking, winner, or default-scheduler change is inferred.
- Integrated-model stress remains a separate future gate until representative V3 social-model behaviour is connected to the scheduler adapters.

## Governance and status

- PR #65 remains open, mergeable, and unmerged. No merge, tag, release, branch deletion, or default-scheduler change was performed.
- All four relevant current-head workflows (benchmark CI, Python Code Quality, Python CI) are green; benchmark CI succeeded on both push and PR events.
- The report-generation failure is resolved and the final artifact has been inspected.
- This closes the implementation/report-publication verification round for the medium scheduler-engine proxy suite. It does **not** mark the broader stress protocol or integrated-model stress complete, and it is not permission to close or merge PR #65.
- The V3-DOC-007 master decision/register document has not been amended by this update.

---

**Migration note (28 December 2026):** Preserved as a dated V3.0.2 scheduler interpretation/verification record. It does not select a winning scheduler or alter the supported scheduler policy. Current protocol and results documents remain the canonical technical specifications; this record preserves the specific interpretation and final stress-test evidence from the Library.


## Historical PR status qualification — 28 December 2026

The PR #65 status statements above describe the state when this record was drafted. PR #65 was subsequently merged into `v3.0.2` at `2026-12-25T15:18:03Z`; the earlier “open/unmerged” wording is historical and superseded. This merge does not select a scheduler, change the default scheduler, or declare the broader integrated-model stress protocol complete. The benchmark interpretation and workload-specific trade-offs remain the relevant evidence; no global scheduler ranking or winner is implied.
