# V3.0.1 — Scientific Findings, Conclusions and Limitations 001

**Status:** Draft scientific close-out assessment; requires review and acceptance before V3.0.1 release closure  
**Assessment date:** 22 December 2026  
**Target release:** V3.0.1  
**Implementation under review:** PR #50 — deterministic explicit-input collective-action H0  
**Evidence baseline:** H0 implementation branch head `94d8b339f51cc3fd50e30aa801992d8a6c047c3e` (PR #50)

## 1. Purpose and status of this document

This document records the scientific contribution, evidence, limitations and defensible conclusions of the V3.0.1 development increment. It is intended to accompany the software release and to prevent engineering completion from being mistaken for scientific validation.

This is a draft assessment. It is not a claim that all release gates have been accepted, that PR #50 has been merged, or that the user has approved a release tag. V3.0.1 remains open pending review and acceptance.

## 2. Scientific scope

The V3.0.1 collective-action increment establishes an explicit-input representation for interest groups and bounded collective-action episodes. Its purpose is to provide a neutral, deterministic data layer in which supplied evidence can be validated, preserved, ordered and summarised without inventing behaviour or imposing a causal theory.

The implemented H0 representation covers:
- actors and interest groups;
- time-bounded memberships and claims;
- collective-action episodes and participation;
- commitments and delivered contributions;
- coordination events;
- outcomes and distribution records;
- descriptive counts and explicit distribution-coverage diagnostics.

This scope is distinct from the existing persistent SocialGroup and Party affiliation model. H0 is not a replacement for those concepts and must not mutate their registries.

### 2.1 Questions this increment can address

The H0 representation can answer descriptive questions about a supplied scenario, for example:
- Which interest groups, memberships, claims and episodes were explicitly recorded?
- Who was recorded as participating, and who was not?
- Were commitments recorded separately from contributions?
- What coordination events, outcomes and distribution records were supplied?
- Where is distributional information absent or explicitly unknown?

### 2.2 Questions this increment cannot answer

H0 does not explain:
- why a group forms, persists, changes or dissolves;
- why an actor joins, abstains, participates or withdraws;
- how shared interests, threats, scarcity, trust, reciprocity, norms or communication cause cooperation;
- how leadership, authority, hierarchy, rules, sanctions or institutions emerge;
- whether collective action succeeds under a particular environment;
- whether group formation or collective action changes inequality over time.

No such endogenous mechanism is implemented or tested by this release increment.

## 3. Method and evidence base

The evidence considered here consists of:
1. The accepted H0 conceptual design, API contract and test matrix associated with PR #49.
2. The deterministic Python H0 implementation and its unit, API-contract and property-based tests in PR #50.
3. Twelve stipulated synthetic representational scenarios mapped to focused test assertions.
4. A focused integration test that snapshots existing group/party, relationship, interaction-evidence and observation-evidence registries before and after H0 construction and summary generation.
5. GitHub Actions verification on the current PR head.
6. A non-gating scale benchmark for validation, ledger construction, summary generation and peak traced allocation.

The synthetic scenarios are constructed test inputs. They are not field observations, historical datasets, calibrated populations or empirical experiments. Their purpose is to check whether the data layer can preserve distinctions and counterexamples without making prohibited inferences.

No empirical dataset, parameter-estimation exercise, external validation sample, or long-horizon endogenous simulation was used in this assessment.

## 4. Results and engineering verification

At the evidence baseline recorded above, all three GitHub Actions workflows completed successfully:
- H0 CI run 50963710590: lint and formatting checks passed; 75 H0 tests passed; line/branch coverage was 95.35%; benchmark and compilation completed.
- Python Code Quality run 50963710621: passed.
- Repository Python CI run 50963710601: 497 tests passed in 45.93 seconds; compilation and coverage-artifact upload passed. The explicitly selected V2.0.5 modules had 100% line and branch coverage (719 statements and 272 branches).

The repository coverage result is not whole-repository coverage. A warning reports that `social_dynamics` was imported before measurement; the 100% figure applies only to the explicitly selected modules listed in the workflow.

### 4.1 H0 scale benchmark

The latest H0 CI benchmark used Python 3.13.18, three repetitions and the following deterministic synthetic input sizes:

| Actors | Input records | Validation median | Ledger-build median | Summary median | Peak traced allocation |
|---:|---:|---:|---:|---:|---:|
| 100 | 820 | 0.971 ms | 1.940 ms | 0.009 ms | 37,800 bytes |
| 1,000 | 8,200 | 9.781 ms | 26.936 ms | 0.038 ms | 382,128 bytes |
| 5,000 | 41,000 | 49.645 ms | 99.335 ms | 0.160 ms | 2,777,712 bytes |

These measurements describe the H0 data-processing layer on a hosted CI runner. They are not whole-model performance results, population forecasts, asymptotic proofs or evidence about social behaviour. The observed increase is broadly consistent with input-size scaling over these three tested sizes, but this small benchmark does not establish complexity bounds.

### 4.2 Coverage and integration limits

The focused H0 suite has 75 passing tests and 95.35% line/branch coverage. This is substantial implementation coverage, but it does not mean every semantic requirement or every possible input combination has been verified.

The current cross-module integration test checks that four existing V3 evidence/registry areas remain unchanged during H0 construction and summary generation. It is a useful boundary check, not proof of isolation from every present or future module.

The twelve synthetic scenarios have focused function-level assertions. A code-level assertion audit of all twelve stipulated synthetic scenario mappings is now complete. Two weak assertions were strengthened; the other ten mappings were reviewed. This is not empirical validation.

## 5. Scientific findings

The evidence supports the following bounded findings about the representation:

1. **Interest-group membership and episode participation are representationally distinct.** The H0 layer can preserve membership without participation and participation without membership.
2. **Persistent interest groups and ad hoc collective-action episodes can be represented independently.** A group can exist without an episode, and an episode can exist without a group link.
3. **Commitments and contributions are distinct records.** An explicit commitment link can be preserved, but the current implementation does not reconcile promised and delivered quantities.
4. **Outcomes and distributional effects are distinct.** A successful outcome does not establish equal distribution; missing or unknown distribution remains unknown rather than being converted to zero or equality.
5. **Overlapping groups and conflicting claims can be retained without automatic resolution.** The representation does not force consensus or a single group identity.
6. **The H0 construction path is deterministic and canonicalising.** Direct ledger construction and the builder use the same validation/canonicalisation boundary, and unordered collections are stored in defined canonical order.
7. **The tested H0 operations do not mutate the four existing V3 registries covered by the integration test.**

These are findings about what the representation and its tests can preserve. They are not findings that these patterns occur with any particular frequency in human societies, nor that any mechanism causes them.

## 6. Hypothesis assessment

| Scientific proposition | V3.0.1 assessment | Reason |
|---|---|---|
| Group formation is more likely when benefits of membership exceed risks or costs | Not tested | H0 has no endogenous formation or cost-benefit mechanism |
| Environmental harshness changes group emergence or cooperation | Not tested | No environmental exposure or endogenous response experiment was run |
| Reproductive and caregiving strategies affect group emergence or persistence | Research question only; not tested | No reproductive, caregiving or gender-related variables/mechanisms are implemented |
| Trust, reciprocity, norms, leadership or institutions affect collective action | Not tested | These mechanisms are explicitly outside H0 |
| Membership and participation are not equivalent | Representationally demonstrated | Synthetic inputs test that the records can vary independently; no empirical claim follows |
| Successful collective action implies equitable distribution | Not supported as a representational assumption | H0 keeps outcome and distribution records separate; no general empirical conclusion is drawn |

No causal hypothesis should be marked supported or rejected on the basis of these software tests. Where the table says “not tested”, that is a deliberate scope boundary, not a negative scientific result.

## 7. Assumptions, provisional conventions and unresolved semantics

The implementation currently applies the following conventions:
- non-negative integer ticks;
- positive-duration half-open intervals `[start_tick, end_tick)`, with null end denoting ongoing;
- coordination, outcome and distribution records may occur at the episode end tick;
- status, event, contribution and effect labels are opaque non-empty strings;
- actor IDs are explicitly declared in the scenario;
- numeric values retain explicit units, with no implicit conversion or cross-unit aggregation.

These conventions are implementation choices. In particular, positive-duration intervals are not yet an approved scientific rule. The accepted baseline does not define an episode status vocabulary or transition policy. Commitment-to-delivery arithmetic, partial-delivery allocation and multiple-delivery reconciliation are also unresolved.

The following matters therefore require explicit disposition at H0 acceptance:
1. Episode status/event transition consistency: defer until a controlled vocabulary and transition policy are separately justified and approved.
2. Quantitative commitment-to-delivery reconciliation: defer until the semantics of partial, multiple, disputed and late deliveries are defined.
3. Zero-duration interval meaning: retain the current rejection as a documented prototype constraint only, or revise it after a domain decision; do not describe it as a universal scientific rule.
4. Terminal-boundary event semantics: confirm the inclusive episode-end convention or revise it consistently across contract, implementation and tests.
5. Broader property-based and integration coverage: record the remaining scope honestly and decide whether the present coverage is sufficient for this bounded H0 release.

These are open contract and acceptance questions. They must not be resolved by silently introducing causal or institutional assumptions.

## 8. Limitations

The principal limitations are:
- no endogenous group emergence, persistence, dissolution or collective-action behaviour;
- no empirical calibration or external validation;
- no long-horizon or 1,000-year simulation experiment;
- no environmental, demographic, reproductive or caregiving mechanisms;
- no quantitative reconciliation of commitments and contributions;
- no approved status/event ontology or transition state machine;
- property-based coverage is targeted rather than exhaustive;
- integration isolation has been checked against four named registry/evidence areas, not every module;
- benchmark scope is the H0 data layer only;
- synthetic fixtures test representational safeguards, not social-science predictions.

Passing CI establishes that the tested software behaved as expected for the checked cases. It does not establish that the model is a valid representation of real social systems.

## 9. Conclusions

V3.0.1 establishes a deterministic, explicit-input foundation for representing interest groups and collective-action episodes within the wider Social Dynamics Simulation. Its scientific contribution is methodological and infrastructural: it provides a way to preserve distinctions among affiliation, participation, commitment, contribution, outcome and distribution without automatically imposing causal explanations or institutional assumptions.

The implementation and its tests demonstrate that the specified synthetic distinctions can be represented and that selected invariants and isolation boundaries are enforced. This is a useful foundation for subsequent scientific work because it makes the evidence structure explicit and reduces the risk of confusing missing information with negative evidence, membership with participation, promises with delivery, or success with equitable distribution.

V3.0.1 does **not** explain why groups emerge, why people cooperate, how collective action succeeds, or how inequality develops. It provides no empirical support for or against those theories. Such questions require separately specified mechanisms, operational definitions, data and experimental designs.

Accordingly, the defensible scientific conclusion is that V3.0.1 delivers a tested representational baseline, not a validated explanatory model of group emergence or collective action.

## 10. Recommended next scientific work

The next phase should preserve the distinction between this explicit-input baseline and explanatory mechanisms. Recommended research steps are:

1. Complete and approve H0's bounded contract decisions and record any accepted deferrals.
2. Define observable and falsifiable group-emergence and persistence hypotheses before implementing mechanisms.
3. Design controlled experiments that vary environmental harshness, predictability, resource distribution, exposure and mobility jointly rather than relying on one-factor-at-a-time tests.
4. Instrument a possible transition chain from shared exposure through recognition, communication, recruitment and organisation, while allowing competing pathways and non-formation.
5. Treat reproductive and caregiving strategies as a separate research question. Distinguish biological reproductive characteristics from socially defined gender roles; neither should be assumed to determine behaviour.
6. Add longer-horizon experiments only after endogenous mechanisms exist and their state transitions can be measured.
7. Keep empirical calibration, sensitivity analysis, reproducibility and alternative explanations explicit.

These are recommendations for research design, not authorisation to implement the mechanisms listed.

## 11. Release-gate status at drafting

| Gate | Status at this assessment |
|---|---|
| H0 implementation and current CI | Technically green on recorded PR head |
| Twelve synthetic scenarios | Focused assertions present; full expected-output/cross-scenario audit remains |
| Property-based coverage | Targeted coverage present; broader matrix remains incomplete |
| Cross-module isolation | Focused check across four registry/evidence areas; broader proof remains limited |
| Status/event semantics | Unresolved; explicit deferral required |
| Commitment/delivery reconciliation | Unresolved; explicit deferral required |
| Interval and terminal-boundary conventions | Provisional; explicit disposition required |
| Scientific conclusion | This draft exists; user review/acceptance required |
| PR #50 | Open, draft, not merged |
| V3.0.1 integration-branch CI after H0 merge | Not yet applicable |
| Frozen V1/V2 baseline check at final integration head | Required before closure |
| Release tag | User-controlled; not created |

V3.0.1 should not be described as closed until the H0 acceptance dispositions are agreed, PR #50 is merged, final integration-branch verification and frozen-baseline checks pass, and the governance/release records are complete. The user retains responsibility for creating the release tag and publishing the release after agreement that these conditions are met.

## 12. Evidence references

- H0 design: `docs/research-direction/V3_EXPLICIT_INPUT_COLLECTIVE_ACTION_BASELINE_H0_DESIGN_001.md`
- Collective-action research design: `docs/research-direction/V3_INTEREST_GROUPS_AND_COLLECTIVE_ACTION_RESEARCH_DESIGN_001.md`
- H0 API contract: `docs/api-contracts/V3_COLLECTIVE_ACTION_H0_API_CONTRACT_001.md`
- H0 test matrix: `docs/testing/V3_COLLECTIVE_ACTION_H0_TEST_MATRIX_001.md`
- H0 implementation status: `docs/testing/V3_COLLECTIVE_ACTION_H0_IMPLEMENTATION_STATUS_001.md`
- H0 source and tests: `implementations/python/src/collective_action_h0.py`, `implementations/python/tests/test_collective_action_h0.py`
- H0 benchmark: `implementations/python/benchmarks/benchmark_collective_action_h0.py`
- PR #50: https://github.com/andy-sizer/social_dynamics_simulation/pull/50
- H0 CI run: https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50963710590
- Python Code Quality run: https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50963710621
- Repository Python CI run: https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50963710601



## 16. Bounded release acceptance assessment — 22 December 2026

The user has explicitly approved the scientific boundary for V3.0.1: this is a bounded representational release, not an explanatory model release. H0 is assessed only as a deterministic explicit-input representation. Endogenous group formation, persistence, dissolution, mobilisation, cooperation, environmental response, reproductive/caregiving mechanisms, institutional emergence and causal explanations are outside this release and are not authorised by this boundary decision.

### 16.1 Disposition of unresolved H0 semantics

The following are explicitly deferred, not silently resolved:

1. **Episode status/event consistency:** deferred beyond V3.0.1. Labels remain opaque non-empty strings; no controlled vocabulary, state machine or semantic transition inference is introduced.
2. **Commitment-to-delivery reconciliation:** deferred beyond V3.0.1. An optional commitment reference is referential only and must match actor and episode; no promised-versus-delivered arithmetic, partial allocation or multiple-delivery reconciliation is inferred.
3. **Zero-duration intervals:** the implementation rejects them under its positive-duration half-open interval convention. This is retained as a prototype/API constraint for this release only, not accepted as a universal scientific or domain rule.
4. **Episode terminal-boundary records:** the implementation permits coordination, outcome and distribution records at the episode end tick. This remains a documented representation convention, not a general claim about the temporal ontology of collective action.
5. **Property-based coverage:** targeted generated properties are present for actor-ID canonicalisation, interval validity, terminal-boundary records, half-open contribution timing, unknown actor references, duplicate same-tick event sequences, typed contribution values/units, explicit zero distribution and unknown commitment references. This is bounded evidence, not exhaustive property coverage.
6. **Cross-module isolation:** the integration test verifies no mutation of the group/party, relationship, interaction-evidence and observation-evidence registries. It does not establish universal isolation from every current or future module.

The twelve stipulated synthetic scenarios have now had a code-level assertion audit. The two weak assertions previously identified were strengthened; the other ten mappings were reviewed. This closes the stated synthetic-scenario assertion audit, not empirical validation.

### 16.2 Latest exact-head verification

PR #50 head `94d8b339f51cc3fd50e30aa801992d8a6c047c3e` was freshly checked. All three workflows completed successfully:

- H0 CI run [50966228491](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50966228491): Ruff and formatting passed; **75 tests passed**; line/branch coverage **95.35%**; benchmark and compilation passed.
- Python Code Quality run [50966228518](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50966228518): passed.
- Repository Python CI run [50966228669](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/50966228669): **497 tests passed**; compilation and coverage artifact upload passed; explicitly selected V2.0.5 modules retained 100% line and branch coverage. The pre-import coverage warning remains; this is not whole-repository coverage.

Latest H0 benchmark (Python 3.13.18; three repetitions):

| Actors | Input records | Validation median | Ledger-build median | Summary median | Peak traced allocation |
|---:|---:|---:|---:|---:|---:|
| 100 | 820 | 0.746 ms | 1.469 ms | 0.007 ms | 37,800 bytes |
| 1,000 | 8,200 | 7.076 ms | 15.224 ms | 0.033 ms | 382,128 bytes |
| 5,000 | 41,000 | 40.323 ms | 85.538 ms | 0.135 ms | 2,777,712 bytes |

These are H0 data-layer measurements only, not whole-simulation performance or long-horizon results.

### 16.3 Current integration and release state

- PR #50 remains open, draft and unmerged; the user retains merge authority.
- The implementation branch is **124 commits ahead and zero behind** `v3.0.1`; merge base is `eb78b2ccf6193ef2da5556cac7a4b7d2ac909dfd`.
- The scientific conclusion document is a draft and has been refreshed against this evidence.
- Final integration-branch CI and frozen V1/V2 baseline checks remain required after PR #50 is merged.
- No release tag has been created. The user retains release/tagging authority.


## 14. Verification refresh for the completed close-out documentation — 22 December 2026

The documentation head `bdd8f4d2b49d9f64776a6ffd1d1211e26c01b3eb` passed H0 CI (run `50970480541`: 75 tests; 95.35% line/branch coverage; lint, format, benchmark and compilation passed), Python Code Quality (run `50970480635`) and repository Python CI (run `50970480668`: 497 tests in 26.44 seconds; 100% line/branch coverage for explicitly selected V2.0.5 modules only). The known pre-import coverage warning remains, and the 100% result is not whole-repository coverage.

The benchmark on that head measured validation/ledger-build/summary medians of 0.987/1.934/0.009 ms at 100 actors, 9.391/19.104/0.037 ms at 1,000 actors, and 52.571/101.159/0.165 ms at 5,000 actors. Peak traced allocation was 37,800, 382,128 and 2,777,712 bytes respectively. These measurements concern the H0 data layer only.

The user-approved V3.0.1 boundary remains representational. The scientific conclusion remains a draft pending user review; PR #50 remains draft and unmerged. Passing CI is engineering evidence, not empirical validation.


## 15. Final exact-head verification — 22 December 2026

The latest documentation head `fdfc0930f56595fe1266229143f80b6be4ff00be` passed H0 CI (run `50970777024`: 75 tests; 95.35% line/branch coverage; lint, format, benchmark and compilation passed), Python Code Quality (run `50970776897`) and repository Python CI (run `50970776983`: 497 tests in 26.80 seconds; 100% line/branch coverage for explicitly selected V2.0.5 modules only). The known pre-import coverage warning remains.

The latest benchmark measured validation/ledger-build/summary medians of 1.206/2.508/0.012 ms at 100 actors, 9.589/13.868/0.032 ms at 1,000 actors, and 39.772/76.382/0.133 ms at 5,000 actors. Peak traced allocations were 37,800, 382,128 and 2,777,712 bytes. These are H0 data-layer measurements only.

The approved scientific boundary remains representational. This conclusion is a draft for user review; it does not claim empirical or causal validation. PR #50 remains draft and unmerged.


## 16. Implementation integration — 22 December 2026

The H0 implementation was merged into the V3.0.1 integration branch by PR #50, merge commit `c2ee77f9e0738abad7cb8887fda41b444bea5bfd`. This confirms integration of the bounded deterministic explicit-input representation; it does not expand the scientific scope or establish empirical validity.

On the merge commit, H0 CI passed (75 tests; 95.35% line/branch coverage; benchmark and compilation passed) and Python Code Quality passed. Repository Python CI was still running at the time of this update. Final integration-branch verification and frozen V1/V2 baseline checks remain release gates.

The scientific findings and conclusions in this document remain a draft pending user review and acceptance. V3.0.1 is not yet declared closed; no release tag has been created.


## Final post-merge verification and baseline scope — 22 December 2026

PR #50 merge commit `c2ee77f9e0738abad7cb8887fda41b444bea5bfd` passed all post-merge checks:
- H0 CI run `50971318475`: 75 tests passed; 95.35% line/branch coverage; benchmark and compilation passed.
- Python Code Quality / Ruff run `50971318466`: passed.
- Repository Python CI run `50971318869`: 497 tests passed in 48.66 seconds; compilation and coverage-artifact upload passed; explicitly selected V2.0.5 modules retained 100% line and branch coverage. The known pre-import coverage warning remains; this is not whole-repository coverage.

The PR diff contains no V1 or V2 model-source changes. The repository Python CI provides V2 regression evidence as stated above. V1 source preservation is established by the changed-file comparison; this should not be described as an independent V1 test run.

The latest integration documentation head `659d799f5abd4bcfe7d7a5c063ccc5dd72af1093` also passed H0 CI run `50971546919` (75 tests; 95.35% line/branch coverage; lint, formatting, benchmark and compilation passed).

PR #50 is merged. V3.0.1 is not yet declared closed: the scientific conclusion remains draft pending user review, and the final release-record review remains. No V3.0.1 tag or release has been created; the user retains tagging and publication authority.
