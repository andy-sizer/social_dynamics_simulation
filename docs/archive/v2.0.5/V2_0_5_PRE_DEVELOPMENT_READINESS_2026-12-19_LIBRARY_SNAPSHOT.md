# Archived Library snapshot: V2.0.5 pre-development readiness

**Archive purpose:** Preserve the original Library record as historical evidence.  
**Status:** Historical snapshot; not a current release or readiness statement.  
**Supersession:** Later Git release records, tags, tests and current project decisions take precedence. Preserve the source text below without rewriting its historical claims.

---

# V2.0.5 Pre-Development Readiness

**Project:** Social Dynamics Simulation  
**Prepared:** 19 December 2026  
**Status:** Preparation record; V2.0.5 model scope remains to be agreed.  
**Location:** `/social dynamics/V2/V2.0.5/`

## 1. Governing version boundary

V2.0.4 is frozen and closed to model changes. Its source, tests, experiment outputs, manifests, analysis and release records must remain preserved. V2.0.5 is the next model version and must be developed separately.

The current V2.0.4 repository merge commit is `f3af834a0f46f137d572e22b5e9e8d96129ea994`. The formal `v2.0.4` tag/GitHub Release has not yet been confirmed. The intended sequence is:

1. Confirm that the complete V2.0.4 source baseline is on `main` and that CI passed.
2. Create `v2.0.4` at the agreed baseline commit and verify the tag points to that exact commit.
3. Create `work/v2.0.5` from the exact tagged commit.
4. Make all V2.0.5 changes on that branch, using pull requests for integration into `main`.

Do not start model changes on `main`, and do not modify the V2.0.4 tag or source baseline.

## 2. Immediate engineering prerequisite

The Python CI workflow must include `work/**` in its push branch filter so that pushes to `work/v2.0.5` trigger tests. It should also trigger when the workflow file itself changes and use a version-neutral test-step label. These changes are in [GitHub PR #2](https://github.com/andy-sizer/social_dynamics_simulation/pull/2). Its updated Python CI run #23 (ID `50483142947`) has passed; PR #2 remains open and mergeable, pending review and merge before relying on the updated workflow.

The PR description for PR #1 recorded repository branch protection as disabled. Verify the setting. If it cannot be enabled under the current GitHub plan, retain pull requests as the required project process and explicitly recognise that GitHub is not technically enforcing it.

## 3. V2.0.5 scope gate

The precise V2.0.5 model scope is not established by this preparation record. Before implementation, create an agreed scope and requirements baseline that identifies:

- the problem or limitation being addressed;
- the proposed model mechanism or engineering change;
- why it belongs in V2.0.5 rather than a later version;
- affected entities, state variables, processes, parameters and outputs;
- expected behavioural consequences and plausible alternatives;
- acceptance criteria and tests;
- experiment design and statistical/reproducibility requirements;
- exclusions, dependencies and risks.

No model feature is assumed or authorised merely because it appears in an earlier research discussion. Record each approved change with a unique ID, date, rationale, source, affected modules and tests.

## 4. Required six-layer testing model

Every applicable V2.0.5 change should be covered by the following testing layers:

1. **Unit tests:** verify individual functions, methods and calculations.
2. **API contract tests:** verify module interfaces, input validation, outputs, state changes, errors, resource accounting, event recording and seeded reproducibility.
3. **Property-based tests:** test invariants and general properties across generated configurations and states.
4. **Integration tests:** verify interactions between modules and complete model workflows.
5. **Regression tests:** protect previously accepted behaviour and known bug fixes, including V2.0.4 baseline behaviour where applicable.
6. **Statistical and reproducibility tests:** verify seeded repeatability, distributional properties, experiment outputs and statistical behaviour within pre-specified tolerances.

The six layers are complementary. Passing unit tests alone is not sufficient evidence of model correctness.

## 5. Additional engineering controls

The V2.0.5 design should explicitly address:

- **Model invariants:** define invariants for population, households, resources, ownership/accounting, and other relevant state; test them automatically.
- **Random-number management:** define random-number generator ownership, seed derivation, stream separation and reproducibility rules.
- **Checkpoint and recovery engineering:** specify atomic checkpoint writes, integrity checks, compatibility/fingerprinting, interruption handling and deterministic resume behaviour.
- **Configuration validation:** reject invalid, contradictory or unsupported parameter combinations before a run starts.
- **Diagnostics and observability:** provide clear run manifests, progress/status reporting, structured failure records and useful diagnostics.
- **Seeded reproducibility:** ensure identical code, configuration and seed produce repeatable results, and record enough provenance to reproduce each experiment.

These controls should be designed into the implementation and API contracts, not added only after a failure occurs.

## 6. Scientific and experimental continuity

V2.0.4 findings should inform V2.0.5 without being overstated:

- Common-random-number analyses must preserve seed-block pairing where the design uses shared random streams.
- Orthogonal-array screening results remain exploratory for interactions that are aliased by the design.
- The V2.0.4 targeted interaction findings cover only the three selected pairs and three tested backgrounds; they do not establish all possible interactions.
- Statistical significance must be interpreted with effect size, uncertainty, model assumptions and substantive meaning.
- Internal simulation verification is not external empirical validation.

Any new V2.0.5 experiment must have a prospective protocol, pre-specified outcomes and analysis plan, reproducible seeds, and retained manifests/results.

## 7. Performance and implementation discipline

Keep Python as the initial implementation. Profile representative workloads before considering a performance rewrite. Keep scientific correctness tests separate from performance benchmarks. If another language is later justified, it must implement the same scientific specification and pass shared conformance tests; language migration is not itself a model-version change.

## 8. Documentation and change control

Markdown is the authoritative project documentation format. Maintain a concise V2.0.5 decision/requirements register and keep it synchronized with the code and tests. The Project Library remains the authoritative home for project decisions, scientific protocols and evidence registers; GitHub is the working home for source code, technical documentation, tests, benchmarks and reproducible experiment assets.

## 9. Readiness checklist

- [ ] V2.0.4 `main` baseline inspected and confirmed complete.
- [ ] Formal `v2.0.4` tag created and verified at the agreed baseline commit.
- [x] CI correction in PR #2 passed its GitHub Actions check (run #23).
- [ ] PR #2 reviewed and merged.
- [ ] Branch-protection status checked and recorded.
- [ ] `work/v2.0.5` created from the exact V2.0.4 tag.
- [ ] V2.0.5 scope and exclusions approved.
- [ ] Requirements and acceptance criteria recorded.
- [ ] Six-layer test plan and engineering controls mapped to the scope.
- [ ] Experimental protocol and statistical analysis plan approved before runs.
- [ ] No V2.0.4 source, tests, results or evidence altered.

**Current readiness:** not yet ready for V2.0.5 model implementation. PR #2 CI has passed, but the PR still needs review and merge. The remaining gates are PR #2 merge, V2.0.4 tag verification, and agreement of V2.0.5 scope.


## PR #2 CI update — 19 December 2026

The revised workflow was exercised successfully in GitHub Actions run #23 (ID `50483142947`). Dependency installation, the Python test suite and source compilation all completed successfully. PR #2 remains open and mergeable; it has not been merged.
