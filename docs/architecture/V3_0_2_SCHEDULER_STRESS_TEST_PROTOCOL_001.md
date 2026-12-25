# V3.0.2 Scheduler Stress-Test Protocol 001

**Status:** Protocol proposed for implementation; stress results not yet available.  
**Baseline:** V3.0.2 five-scheduler adapter set and comparative benchmark PR #65.  
**Purpose:** Extend the comparative study beyond small synthetic workloads to determine scaling limits, failure modes, resource use and workload-specific trade-offs. This protocol does not select a winning scheduler or change the default.

## 1. Scope and interpretation

The study has two distinct tracks:

1. **Scheduler-engine stress:** controlled workloads that exercise scheduler queues, recurring activations, event dispatch, process lifecycle and callback orchestration. Agent-like processes are workload proxies; these tests are not full social-model simulations.
2. **Integrated model stress:** representative Social Dynamics Simulation scenarios using the actual model state and behaviour once the relevant V3 model components are available and stable. Results must identify the exact model revision and configuration.

Do not describe scheduler-engine proxy results as full-model performance. If an integrated scenario cannot yet be run by all five adapters under equivalent semantics, report the capability gap and do not force a misleading comparison.

## 2. Dimensions to vary

Stress runs must cover each dimension independently and selected combined cases:

- **Population / process count:** number of registered agent-like processes, including inactive agents where the adapter supports them.
- **Simulated duration:** number of scheduler ticks / time horizon, separately from wall-clock runtime.
- **Activity rate:** proportion of population activated per tick; include low, medium, high and bursty activity.
- **Event load:** event count, events per simulated time unit, sparse/uniform/clustered/bursty distributions, same-time collisions, recurring events and cancellation/rescheduling.
- **Temporal heterogeneity:** multiple recurring rates and irregular schedules; do not assume every agent acts every tick.
- **Interaction complexity:** callback work scaling with number of contacts, groups or neighbours; include bounded fan-out and dense-interaction cases.
- **Lifecycle and population change:** agent creation/removal, household/group membership changes, and churn. Separate lifecycle overhead from scheduler dispatch overhead.
- **Scenario complexity:** combinations of regular activity, irregular events, interactions, resource contention, migration, births/deaths and shocks. Include recovery periods after shocks.
- **Concurrency / isolation:** multiple independent runs, each with its own scheduler instance; test sequential and concurrent runs where the execution environment supports reliable measurement.

## 3. Tiered workload envelope

These are initial target tiers, not promises that every scheduler will complete every case. The implementation must expose command-line/configuration overrides and record any case skipped or stopped by a resource guard.

| Tier | Agent/process population | Simulated horizon | Purpose |
|---|---:|---:|---|
| Smoke | 100 | 1,000 ticks | Routine CI correctness and regression |
| Medium | 1,000 | 10,000 ticks | Routine scaling and memory trend |
| Large | 10,000 | 10,000–100,000 ticks | Scheduled/manual stress; identify scaling limits |
| Extreme | 50,000+ | 100,000+ ticks | Opt-in, resource-bounded exploration |

The test matrix must not blindly execute the Cartesian product of every dimension. Use a declared design: single-dimension sweeps, pairwise combinations, and a smaller set of explicitly justified compound scenarios. Record the design and all parameter values in each report.

For population scaling, hold activity rate, event rate and horizon constant while changing population. For duration scaling, hold population and per-tick activity/event rates constant while changing horizon. For event scaling, hold population and horizon constant while changing event density. This isolates the source of growth before combined stress is attempted.

## 4. Required scenario families

At minimum:

1. **Population sweep:** increasing agent counts at fixed activity and event rates.
2. **Long-duration sweep:** increasing horizons, including long inactive intervals.
3. **Activity sweep:** low/medium/high active fractions and burst activation.
4. **Event pressure:** sparse, uniform, clustered, same-time and burst event queues.
5. **Mixed temporal model:** several recurring rates plus irregular events.
6. **Interaction pressure:** bounded and dense contact/fan-out patterns, with callback work cost separately parameterised.
7. **Lifecycle churn:** repeated agent registration/removal and group membership changes.
8. **Compound social scenario:** recurring agent behaviour, interactions, resource contention, migration or population change, and one or more shocks followed by recovery.
9. **Run isolation:** several independent simulations in parallel, ensuring scheduler state and event queues do not leak between runs.

Where the current V3 model does not yet implement a mechanism, use a clearly labelled scheduler proxy or mark the integrated scenario as blocked; do not invent a model implementation solely to make scheduler results appear comparable.

## 5. Correctness and semantic gates

Every stress case must validate before its timing is accepted:

- expected and observed activation/event counts;
- stable deterministic results under a fixed seed where determinism is expected;
- event ordering and same-time tie-breaking;
- no lost or duplicated callbacks;
- no stale callbacks after cancellation/removal;
- no cross-run state leakage;
- final simulation time and temporal convention;
- scheduler-specific capability exclusions and mapping differences.

A matching callback total alone is insufficient. Where exact trace equivalence is not supported, define and test the narrower invariant, disclose the difference, and avoid claiming full semantic equivalence.

Engine hybrid's interval-end convention must remain explicit. Fixed-step's event-pump mapping and SimPy's current cancellation/rescheduling mapping must remain disclosed; they are not native-equivalent operations.

## 6. Measurements

Record per scheduler, workload and repeat:

- wall-clock duration, raw samples, median, p95 where sample count supports it, dispersion and throughput;
- peak Python-traced allocations and isolated process RSS as separate measures;
- CPU time where reliably available;
- callback counts, event queue / process counts and maximum queue depth where observable;
- time spent in setup versus execution where instrumentation can separate them without distorting the primary timing;
- peak population and active population;
- failure, timeout, memory-limit or early-stop outcome;
- environment, Python/runtime version, OS/kernel, CPU and memory limits, source commit, configuration and random seed.

Do not add tracemalloc and RSS together. Do not infer total memory from tracemalloc. Treat sub-millisecond and small-case results as setup-dominated.

Report scaling curves and workload-specific comparisons. Do not create a single aggregate score or scheduler winner.

## 7. Resource guards and execution policy

- Routine CI runs only smoke and selected medium cases with explicit time and memory budgets.
- Large and extreme cases run as opt-in/manual CI jobs or on a suitably provisioned runner.
- Apply per-case wall-time and memory guards. A guard-triggered stop is a recorded outcome, not a successful completion.
- Keep each scheduler/workload trial isolated when measuring process RSS.
- Avoid unbounded allocations, accidental quadratic materialisation and enormous trace retention. Provide a trace-light stress mode with correctness counters/digests, while retaining detailed traces for smaller semantic tests.
- Use deterministic seeds and retain full configuration. Randomised workloads must be reproducible.
- Benchmark scheduler order must be interleaved or seeded-randomised; raw samples and order must be retained.

## 8. Analysis and completion criteria

This work is not complete until:

1. all five adapters have been exercised on the common scheduler-engine stress cases, with capability-based exclusions documented;
2. correctness gates pass at smoke and medium tiers;
3. at least one large population case and one long-duration case have been attempted for every applicable adapter, with completion or resource-guard outcomes recorded;
4. event, activity and interaction pressure have each been varied independently;
5. at least two compound scenarios have been exercised, including one population/lifecycle or shock/recovery scenario;
6. memory and wall-time results are available with raw samples and environment provenance;
7. failures, limits and scaling anomalies have been investigated and either fixed or explicitly accepted with rationale;
8. a results report explains trade-offs without selecting a universal winner;
9. the PR has passing CI and is ready for user review.

Integrated-model stress is a separate completion gate: it can only be claimed once representative V3 social-model behaviour is available and exercised. If the model is not ready, the scheduler-engine stress phase may be reported complete, but the broader claim of full Social Dynamics Simulation performance validation must remain open.

## 9. Decision policy

The five schedulers remain supported alternatives. The existing default remains unchanged. Benchmark evidence informs workload-specific selection, implementation priorities and future optimisation; it does not select a global winner. Live scheduler switching remains a separate architectural capability and is not proven by these stress tests.
