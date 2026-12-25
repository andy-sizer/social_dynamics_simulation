# V3.0.2 Scheduler Scenario Semantic Review

**Document ID:** V3-ARCH-SCHED-SEM-REVIEW-001  
**Status:** Initial review completed; S10/S14 implementation authorised. Their scenario tests passed on PR #59; final repository-wide quality verification is pending.
**Date:** 23 December 2026  
**Canonical repository:** `andy-sizer/social_dynamics_simulation`  
**Related work:** V3-ARCH-SCHED-EXP-001, V3-ARCH-SCHED-HARNESS-001, V3-ARCH-SCHED-REPORT-001

## 1. Purpose and review boundary

This review examines whether the common S01–S09 adapters exercise the intended native scheduler behaviour and whether their expected traces preserve meaningful differences rather than manufacturing equivalence.

This is a source-and-test review, not a formal proof, independent implementation audit, performance comparison, or scientific model validation. It covers the scenario adapters and the five prototype implementations as inspected on 23 December 2026. The review does not select a scheduler or set evaluation weights, thresholds, or a scorecard.

## 2. Current scenario execution evidence

The expanded common harness passed GitHub Actions run `51308303608` with 58 combined catalogue/adapter tests. A later run `51310745441` also passed. The common workflow checks out each prototype branch independently and executes the adapters against those actual implementations.

| Scenario | Native applicability | Behaviour checked | Semantic qualification |
|---|---|---|---|
| S01 Regular activity | P1–P5 | Three observations at times 0, 1, 2 | P1 completes interval [2,3) and ends at boundary 3; P2 uses recurrence; P3 uses generator timeouts; P4 uses recurring activation; P5 uses one-off callbacks on a regular grid. |
| S02 Irregular event timing | P2–P5 | Events at 0.5, 1.75, 2.0 | P1 is excluded rather than quantising or polling off-grid events. |
| S03 Same-time ordering | P1–P5 | Three tasks at time zero | P1 uses distinct stages; P2/P4/P5 use distinct priorities; P3 uses process insertion order. |
| S04 Mixed regular/irregular activity | P2–P5 | Regular activity at 0 and 1; irregular events at 0.5 and 1.5 | P5 models regular state advancement over intervals; the other implementations use recurring events/process activations. |
| S05 Cancellation/rescheduling | P2, P4, P5 | Cancel one pending event and move another earlier | P1/P3 are excluded because their current public APIs do not expose native cancellation/rescheduling. |
| S06 Long inactive interval | P2–P5 | Events at 0.5 and 1000 | P1 is excluded from sparse-event comparison; this is a trace test, not a performance measurement. |
| S07 Multiple activity rates | P2, P3 | Independent one-unit and two-unit activities | P2's explicit priorities put fast before slow at shared times; P3's event insertion order produces slow before fast at t=2 and t=4. |
| S08 Process suspension/event waiting | P3 | Timeout suspension followed by event wait and value delivery | The event is triggered at the same model time as the timeout resumption; this is not an asynchronous external-input test. |
| S09 Positive-time advancement/zero-time events | P5 | An accumulator advances over intervals split by events at 0.5 and 1.0 | The event at the integration boundary executes after advancement to that boundary. This does not test numerical integration accuracy. |

## 3. Findings

### 3.1 Strengths of the current mapping

1. **Capability exclusions are honest.** The fixed-step prototype is not given artificial off-grid event polling. P1/P3 are not presented as supporting native cancellation. P1/P4/P5 are not presented as supporting independent native recurring process rates in S07.
2. **Native time-boundary differences remain visible.** P1's tick interval and final boundary are not collapsed into the event schedulers' final-time convention.
3. **Scheduler-specific tie behaviour is retained where it is observed.** S07 has scheduler-specific expected traces rather than forcing P2 and P3 to produce the same same-time order.
4. **S09 separates elapsed-time advancement from discrete event execution.** The trace records each positive-duration interval and the exact event time.
5. **Adapters use public APIs.** The common layer records observations; it does not implement replacement queues or hidden scheduler state.

### 3.2 Important limitations of the current coverage

The 58 passing tests establish the listed traces and contract checks, but they do not exhaust the semantics of the schedulers.

- **Equal-priority tie-breaking is not tested by S03.** P2/P4/P5 use distinct priorities, so S03 tests priority ordering but not insertion-sequence ordering among equal-priority events. P1 uses distinct stages, so its registration-order secondary key is not exercised either.
- **S01 does not compare recurring-event APIs on P5.** P5 uses three one-off callbacks at regular times. This is documented and valid as a regular-activity workload, but it is not evidence that P5 has a recurring-event convenience API.
- **S05 is a narrow lifecycle test.** It tests cancellation and rescheduling of pending one-off events, not cancellation of recurring events, cancellation/rescheduling from inside a callback, or stale-handle behaviour in a shared cross-prototype scenario.
- **S06 is a sparse trace test only.** Two events separated by a long gap demonstrate the observable wake-up times. They do not measure skipped scheduler work, queue complexity, memory, or runtime scaling.
- **S07 covers only two rates and one interval ratio.** It does not establish behaviour for many rates, non-integer ratios, coincident recurrence boundaries, or changes to rates during execution.
- **S08 has one waiter and a same-time trigger.** It does not cover multiple waiters, an event triggered before a process begins waiting, repeated event-trigger attempts, or event delivery across multiple processes.
- **S09 is not a numerical solver validation.** The accumulator is a trace instrument. It does not test integration error, stability, adaptive step sizes, or a continuous differential equation.
- **Zero-time event chains are not covered.** The current event-driven implementations can process events scheduled at the current time. A chain that schedules further zero-time events could have significant termination and ordering implications.
- **Failure and recovery semantics are not compared at the common-scenario level.** Each prototype has fail-stop contract tests, but the common trace layer does not compare partial traces, state after failure, restart, or recovery.

No correctness defect was identified in the S01–S09 traces during this initial review. That statement is limited to the reviewed paths and the current passing tests; it is not a general correctness certification.

## 4. Candidate follow-up correctness scenarios

The following table records the original candidate set and its current disposition:

| Candidate | Purpose | Potential applicability |
|---|---|---|
| S10 Equal-priority / equal-stage tie-breaking | Test the secondary ordering rule when priority or stage is equal; distinguish stable insertion/registration order from any random or unstable tie behaviour. | All five, with native mapping. **Approved and implemented; scenario tests passed on PR #59.** |
| S11 Zero-time event chains | Test same-time scheduling from callbacks/processes, termination, ordering, and whether newly scheduled same-time work is processed in the current run. | P2–P5 initially; P1 may be inapplicable. |
| S12 Event cancellation/rescheduling at lifecycle boundaries | Test self-cancellation, rescheduling from a callback, stale handles, and cancellation after execution. | P2/P4/P5, with native API differences. |
| S13 Multiple event waiters and pre-triggered event | Test event fan-out, event values, and waiting after an event has already fired. | P3. |
| S14 Split run-horizon continuity | Run the same workload as one continuous horizon and as several adjacent horizons; compare trace and final state. | All five where equivalent semantics can be defined. **Approved and implemented; CI pending.** |

A separate candidate is a failure-injection scenario that compares what can safely be observed after a process or callback fails. It should not assume that partial state can be rolled back where the implementation cannot do so.

## 5. Implications for the next stage

The current S01–S09 baseline is suitable for moving into a focused correctness-coverage deliberation, but not yet a sufficient basis for a broad performance ranking. At minimum, the review recommends considering S10 and S14 before benchmarking because tie-breaking and run-horizon partitioning can affect reproducibility and long-run results.

If additional scenarios are adopted, their expected semantics and capability exclusions should be agreed before implementation. Performance comparisons should use identical scenario definitions and inputs where possible, record native mapping differences, and avoid comparing a scheduler's unsupported capability with an artificial emulation in another.

## 6. Decision status

- The five-prototype scheduler experiment remains approved.
- S01–S09 have passed the current common-harness CI.
- This review does not approve any additional scenario implementation.
- No scheduler has been selected.
- No evaluation scorecard, weights, thresholds, or winner have been set.
- No performance benchmark has yet been run.
- PRs #52–#57 remain unmerged; the user retains merge/release authority.

## 7. Change log

| Date | Update |
|---|---|
| 23 Dec 2026 | Initial source-and-test semantic review of S01–S09; recorded coverage strengths, limitations, and candidate follow-up scenarios. |


## 7. Follow-up correctness work — S10 and S14 — 23 December 2026

The user authorised implementation of S10 and S14 as the next correctness stage before performance benchmarking.

- **S10:** Three activities are deliberately registered/scheduled in reverse order while all priorities or stages are equal. All five prototypes are exercised. The expected trace preserves each native secondary ordering rule rather than imposing a common sequence.
- **S14:** Each prototype runs the same workload either continuously to time 5 or in adjacent horizons [0, 2] and [2, 5]. Tests compare observable traces, final time and accumulated state. For P5, internal interval callback segmentation is intentionally excluded; accumulated state and discrete-event observations are compared.
- **Implementation:** Draft PR #59, branch `v3.0.2-scheduler-s10-s14-ci-refresh`. PR #58 was closed and superseded.
- **Verification:** Full PR CI has been triggered; results are pending. No correctness acceptance is claimed until CI completes.
- **Remaining gaps:** S11 zero-time event chains, S12 lifecycle-boundary cancellation/rescheduling, S13 multiple waiters/pre-triggered events, and failure/recovery semantics remain unimplemented and unauthorised by this two-scenario approval.

The S10/S14 work does not introduce a benchmark, evaluation scorecard, thresholds or scheduler selection. It extends specific correctness coverage only.


### Verification update — 23 December 2026

PR #59 common scheduler harness run `51313260714` passed, including the S10 and S14 adapter tests across all five prototypes. H0 contract run `51313260866` and general Python CI run `51313260735` also passed. Code Quality run `51313260731` passed Ruff lint but identified formatting in three scheduler files; formatting corrections have been committed and a fresh complete CI run is pending. No performance benchmark or scheduler-selection decision has been made.

## Additional evaluation consideration — breakpoints and scheduler switching (23 December 2026)

The user has raised the possibility of retaining all five scheduler prototypes and allowing scheduler selection at run start and potentially during a run. This is a design/evaluation consideration, not yet an implementation approval.

The current S14 test checks split-horizon continuity while remaining inside the same scheduler. It does not test pause/checkpoint/resume across scheduler implementations. A genuine mid-run switch would require a defined safe point and a portable representation of all state needed to continue: model time and state, pending events/processes, recurrence and ordering information, cancellation status, suspended process state and RNG state. Process-generator continuation may be particularly difficult to export and reconstruct. The five prototypes must not be assumed to be hot-swappable merely because their adapters share a trace schema.

A later experiment should distinguish pause/resume within one scheduler from migration between schedulers, and should examine breakpoint triggers (time, named event/phase, or model predicate), inspection, deterministic continuation, and unsupported migration cases. No scheduler-neutral checkpoint contract or breakpoint mechanism is approved by this note.


## Correctness review of S01–S10 and S14 — 23 December 2026

A source-level review was completed against the five prototype implementations and the common adapters. The review checked native time boundaries, ordering keys, supported/unsupported capability declarations, cancellation/rescheduling mappings, and the S10/S14 scenario logic.

### Findings

- **No correctness defect was identified in the reviewed S10 or S14 execution paths.** This is a bounded source review, not a general certification of the prototypes.
- S10 supplies equal stages/priorities and reverses registration/insertion order. The resulting native secondary ordering is registration sequence for P1, insertion sequence for P2/P3/P4/P5. The expected trace is therefore reversed task order. A repeat-execution assertion has now been added so S10 checks repeatability as well as the observed order.
- S14 compares uninterrupted and split-horizon runs within each scheduler. It checks trace equality, final model time, and accumulated state. The accumulated-state expectations differ by design: P1 executes five half-open fixed ticks over [0,5), P2/P3/P4 use six observations at times 0 through 5, and P5 accumulates five units of positive elapsed time. These are not cross-scheduler equivalence claims.
- The shared trace is an observation interface; it does not make internal scheduler states or process representations interchangeable.
- S14 does not test serialization, checkpoint portability, pause/restore in a fresh process, or migration between schedulers. Those remain a separate experiment.

### Residual limitations

- S10's present workload tests one equal-stage/equal-priority ordering pattern; it does not exhaustively test large tie groups, dynamically inserted same-time events, or ordering after cancellation/rescheduling.
- S11–S13 (zero-time event chains, lifecycle-boundary cancellation/rescheduling, and multiple/pre-triggered event waiters) remain outside the approved implementation scope.
- Failure/recovery and checkpoint semantics are not comprehensively compared by S01–S10/S14.
- CI passing establishes the tested contracts, not universal scheduler correctness.

### Verification

Before the repeatability assertion was added, PR #59 had fresh green checks on commit `6a0a039e99cfc19252b85535bd068d6cfd89a7c1`: common harness 58 tests, H0 75 tests, general Python CI 497 tests, and Python Code Quality (Ruff lint and format). The repeatability assertion and removal of the temporary Ruff diagnostic command are newer changes; their fresh CI is pending. PR #59 remains draft and unmerged.

### S10 interpretation boundary — 23 December 2026

The user confirmed that S10 is to remain a **scheduler-correctness test**. It verifies observable tie-breaking behaviour under equal-time, equal-priority/equal-stage conditions and checks repeatability; it is not a scientific-model decision. The scheduler's execution order must not silently determine how genuinely simultaneous social decisions or interactions are represented. Such model semantics (sequential, stochastic, collective, or another justified treatment) require separate scientific design and approval. S10 does not establish that registration order is fair, realistic, or the appropriate universal rule.


### Further deliberation — dimensions of simultaneous interaction — 23 December 2026

The earlier provisional list of six approaches mixed properties, temporal assumptions and mechanisms. For clearer future design work, distinguish:

- **Temporal status:** known order; genuine concurrency at the chosen resolution; unknown order; or a reciprocal process unfolding over an interval.
- **Dependency:** independent/commutative; dependent but jointly resolvable; order-sensitive; or reciprocal. Commutativity is a property to test, not a mechanism.
- **Resolution mechanism:** deterministic sequence; seeded random sequence; batch/collective resolution; explicit rule/constraint; probabilistic joint allocation; or temporal refinement/deferral.

These dimensions are not mutually exclusive. A batch resolution may apply a rule, and randomisation may be used only among equally eligible outcomes. A shared scheduler timestamp alone cannot establish genuine concurrency. Each interaction type must state its temporal resolution, dependencies and rationale for any selected mechanism.

This is a conceptual framework for continued deliberation, not a complete taxonomy or accepted model policy. No universal resolution rule or implementation is approved. S10 remains a scheduler-correctness test only.

### Conceptual stress test of the simultaneity framework — 23 December 2026

Six contrasting situations were used to test the provisional three-axis framework: independent movement; households approaching a resource site; competing claims on a limited resource; reciprocal negotiation; group decision-making; and two groups sharing a capacity-constrained passage or meeting place.

The framework classified these cases usefully, but the test exposed refinements required before it can become a design checklist:

- Permit **partial ordering**: some events can have known precedence while others remain concurrent or unordered; a total sequence should not be forced.
- Represent **overlapping intervals** as well as point events. Negotiation, occupancy and other interactions may persist and overlap without sharing identical start/end times.
- Treat dependency as **state- and context-dependent**. Actions that are independent when resources are abundant may become order-sensitive when capacity or remaining stock is constrained.
- Separate **execution mechanism** from **substantive resolution rule**. Batch execution alone does not determine allocation; it may require an explicit rule, probability model, negotiation process or constraint.
- Distinguish **concurrent individual inputs** from a subsequent collective decision or aggregation event.
- Keep evaluation criteria such as fairness, efficiency, legitimacy and distributional effects separate from scheduler mechanisms.

This is an initial conceptual stress test, not empirical validation. It suggests that the framework is useful but not yet a final or exhaustive taxonomy. No universal interaction policy or implementation is approved. S10 remains strictly a scheduler-correctness test.


## 16.29 Conceptual stress test across organisational levels — 23 December 2026

The provisional simultaneous-interaction framework was examined at three organisational levels and across level boundaries. This was a conceptual examination, not empirical validation or implementation approval.

**Individual level:** Two individuals approach a scarce resource. Temporal status may be ordered, genuinely concurrent at model resolution, or unknown; attempts may overlap over an interval. Dependency is state-dependent: actions may be independent when resources are abundant and dependent when access is constrained. Candidate treatments include preserving known order, justified seeded random sequencing, joint resolution under an explicit substantive allocation rule, or representing a duration-bearing interaction such as negotiation.

**Group level:** Two groups approach a shared territory, resource or meeting place. The examination distinguishes processes within each group (individual inputs, communication, disagreement and formation of a group position) from the interaction between groups. A group must not automatically be treated as a unitary agent; apparent collective decisions may arise through different internal processes. Between-group interactions may be prolonged and overlapping rather than point events. Batch execution does not itself supply an allocation or negotiation rule.

**Population level:** Migration, diffusion and changes in population composition may emerge from many local events distributed across places and generations. These patterns should not automatically be represented as simultaneous population-wide decisions. Local processes, spatial/network dependencies and explicit higher-level transitions may coexist; any aggregate transition requires a stated justification and should not conceal the underlying mechanisms where those matter to the research question.

**Cross-level processes:** Individual actions may contribute to group states; group arrangements may alter individual opportunities; group migration, growth, dissolution and transmission may change population patterns; and population conditions may feed back into individual and group processes. Three operations must be distinguished: (1) interaction resolution, which handles dependent or concurrent actions; (2) aggregation, which maps lower-level states/actions to higher-level states/outcomes; and (3) disaggregation or feedback, through which higher-level conditions affect lower-level agents and processes. These operations may be coupled but are not interchangeable.

**Findings:** The three-dimensional framework (temporal status, dependency, resolution mechanism) remains useful across levels, but should be accompanied by explicit identification of the organisational level and participating units. Cross-level causal links, aggregation and feedback require separate representation. There is no basis for assigning one scheduler, time unit or universal resolution policy to each organisational level; organisational level and temporal process remain separate axes under V3-ARCH-TIME-001.

**Status:** Initial conceptual stress test completed. This is a provisional analytical refinement, not an exhaustive taxonomy, scientific rule, architecture decision, parameterisation or implementation approval. S10 remains strictly a scheduler-correctness test. No scheduler choice, scorecard, performance benchmark or PR merge is authorised by this discussion.


## 16.30 Conceptual examination — cross-level feedback, aggregation and emergence — 23 December 2026

The provisional interaction framework was extended to examine causal relationships across organisational levels. Three illustrative feedback patterns were considered: (1) individual contributions or actions shape a group arrangement, which changes individual incentives/opportunities and subsequent actions; (2) group movement, growth, splitting or dissolution changes population distribution/connectivity, which changes later group opportunities and trajectories; and (3) population redistribution or pressure changes individual conditions and responses, which alter group membership/organisation and contribute to later population patterns. These are conceptual examples, not claims that any particular mechanism is established or approved.

**Aggregation and emergence were distinguished.** Aggregation calculates a higher-level quantity from lower-level states (e.g. population totals, average household size, group resource totals or participation rates). Emergence concerns a pattern or property produced through interaction that may acquire causal effects of its own (e.g. persistent conventions, membership arrangements, alliances or authority structures). A proposed diagnostic question is: if a higher-level property were removed while current lower-level attributes were held fixed, could future behaviour or outcomes change? If so, the property may be causally consequential rather than merely descriptive. This is a diagnostic aid, not a universal formal definition of emergence.

Feedback may be delayed, asymmetric, reinforcing or self-correcting; it may cross more than two levels. A group arrangement can constrain individuals strongly while individual actions change the group only gradually. Population connectivity may change slowly while individual responses are rapid. Organisational level therefore does not determine process timescale or scheduler choice. Each level may contain multiple processes with different durations, frequencies and event structures, consistent with V3-ARCH-TIME-001.

A further architectural issue is causal and computational ordering: when higher-level properties are derived, when they become effective, and which lower-level processes can respond to them. Simultaneously updating mutually dependent levels without explicit semantics risks circular or order-dependent results. Future design work should distinguish upward effects, downward effects, aggregation, emergence and feedback, and specify update/observation semantics where these affect results.

**Status:** conceptual examination only. These distinctions are candidate analytical and architectural requirements for further deliberation, not an approved architecture, formal ontology, update algorithm, social mechanism or implementation. No scheduler choice, scorecard, performance benchmark or PR merge is authorised by this discussion.
\n\n## Conceptual examination — intergenerational transmission and social continuity (23 December 2026)\n\nThe review distinguishes biological descent from socially recognised kinship; reproduction from caregiving; relationships from obligations; transmission from inheritance; and entitlement from effective control. Kinship may support assistance and obligations but does not guarantee cooperation. Non-relatives may form durable social ties. Caregiving can create relationships beyond biological parenthood and distribute burdens and opportunities unevenly.\n\nPotentially transmitted items include material resources, knowledge and skills, relationships, expectations, status, roles and authority. These need not share the same transfer rules. Inheritance may reproduce inequality where resource control and decision power are transferred, but alternative rules may restrict accumulation or distribute access. Transmission may be selective, contested, adapted, rejected or disrupted. Formal continuity does not guarantee continuity of actual practice.\n\nThe review also cautions against conflating reproductive characteristics, caregiving arrangements, gender roles and political/economic authority. These are related research topics, not interchangeable variables.\n\n**Status:** conceptual review only; no social mechanism, inheritance rule, gender/reproductive category, ontology, architecture or implementation approved.\n\n\n## Conceptual examination — intergroup transmission and adoption\n\nThe review distinguishes transmission, retention, adoption, adaptation, diffusion and loss. It also distinguishes exposure from adoption, spread of a practice from movement of its originating group, and cultural similarity from evidence of direct transmission. Independent invention remains possible.\n\nPotential channels include observation/imitation, teaching, shared activity, exchange/contact, migration and coercion. Receiving groups may reject, selectively adopt, adapt, combine, misunderstand or abandon practices. Spread may depend on local usefulness, learning costs, trust, prestige, power/control, compatibility and network structure. Contact does not guarantee adoption or cultural convergence.\n\nKnowledge can be broadly shared, selectively shared, restricted or spread beyond its originators' control, with different effects on power and inequality. Population size is distinct from connectivity, contact frequency/quality, mobility and concentration of specialised knowledge. Intergenerational, within-generation and intergroup pathways may reinforce or undermine one another. Archaeological presence of an artefact or technique does not by itself identify the transmission process.\n\n**Status:** conceptual review only; no cultural transmission mechanism, variable set, ontology, architecture or implementation approved.\n

## Conceptual examination — group identity, boundaries and belonging

The review distinguishes group existence, membership, organisation and identity. Membership, participation, access to resources, obligations, influence and personal identification are not interchangeable. People may have overlapping memberships; membership may be partial, disputed or recognised differently by insiders and outsiders. Boundaries may arise through social recognition, relationships, shared practices, rules, resource access, authority or external classification.

Group identity can support trust and collective action while also enabling exclusion, unequal obligations, restricted access and conflict. Cohesion does not imply equality. Contact between groups may produce exchange without assimilation, alliances, incorporation, overlapping ties, shared institutions, conflict or fragmentation. Group continuity should distinguish people, relationships, practices, rules/institutions, identity and external recognition. Membership control and the ability to leave are distinct from the ability to change arrangements internally.

**Status:** conceptual review only; no group ontology, membership rule, identity variable, boundary mechanism, architecture or implementation approved.

## Conceptual examination — group formation, splitting, merging and dissolution

Group transitions should not be assumed to follow a fixed lifecycle. Formation may involve contact, association, cooperation, repetition, recognition and organisation, but these need not occur in a universal order. Growth in membership differs from organisational development. Splitting may be voluntary, geographic, organisational or conflictual; merging may create a new group, an alliance, absorption or unequal incorporation. Alliances do not necessarily erase separate membership. Dissolution of organisation does not entail disappearance of people, relationships, practices or identity.

Distinguish membership, relationship, organisational and identity change. Transitions may be gradual, reversible, overlapping and asynchronous; initiation, trigger, process, completion and after-effects need not coincide. Scarcity and environmental harshness have no predetermined effect on cohesion. Evidence of settlement change, material similarity or exchange is indirect and does not alone establish group identity or transition.

**Status:** conceptual examination only; no group lifecycle, transition mechanism, group ontology, parameter, architecture or implementation approved.


## Consolidated research examinations — 23 December 2026

A new consolidated cross-domain research synthesis is recorded in `docs/architecture/V3_0_2_SOCIAL_EVOLUTION_RESEARCH_EXAMINATIONS_001.md`; a public-facing explanation is recorded in `docs/public/V3_0_2_SOCIAL_EVOLUTION_RESEARCH_EXAMINATIONS_EXPLAINED.md`. The scope spans population and geography; resources and environment; subsistence, technology and labour; property; institutions and governance; communication and culture; demography; collective action; inequality and hierarchy; political organisation; security and shocks; settlement; exchange; justice; historical transformation; evidence and validation; and experimental design.

The synthesis reinforces the need to distinguish levels and units, multiple temporal processes, aggregate and emergent properties, cross-level feedback, evidence and interpretation, and proposed mechanisms from approved decisions. It does not extend scheduler scenarios S01–S14 or change their correctness status.

**Status:** conceptual research only; no new scheduler behaviour, scientific mechanism, model ontology, parameter or implementation approved.
