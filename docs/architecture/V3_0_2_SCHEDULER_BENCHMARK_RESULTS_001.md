# V3.0.2 Scheduler Comparative Benchmark — Initial Results

**Status:** Exploratory first-pass measurements; scaling study not yet performed  
**Benchmark commit:** `62d69638b684568eb563856caa9f0d408bbad00b`  
**GitHub Actions run:** [51761290872](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/51761290872)  
**Artifact:** `scheduler-comparison-62d69638b684568eb563856caa9f0d408bbad00b` (artifact ID `17839181156`)  
**Run date:** 25 December 2026

## 1. Execution and verification

The repeated benchmark workflow completed successfully. Ruff lint, correctness/repeatability tests, the full repeated benchmark run, compilation and report upload all passed.

- Python: CPython 3.13.18
- Runner: GitHub-hosted Linux x86_64, Ubuntu/glibc 2.43
- Warmups: 3 per measurement
- Timed repetitions: 15 per measurement
- Scenarios: 11 (S01–S10 and S14)
- Applicable scheduler/scenario measurements: 44, with 15 timed repetitions each (660 timed invocations)
- Exclusions: 11 not-applicable scheduler/scenario combinations, retained in the JSON report
- Timing: `time.perf_counter_ns`
- Memory: median peak Python-traced allocation via `tracemalloc`; not total process RSS

Before timing, each applicable case was checked against its expected trace where defined and against a second deterministic run. S14 was also checked for continuous-versus-split horizon trace continuity. The complete JSON report is retained as the workflow artifact above, including environment, commit, trace digests, mapping notes, summary statistics and all applicability statuses.

## 2. Median wall time

Milliseconds per complete scenario-adapter invocation. The timed scope includes scheduler construction, scheduling/process setup, execution and common trace recording. These are harness-level microbenchmarks, not isolated scheduler-core timings.

| Scenario | Fixed-step | MASON event | SimPy process | Mesa hybrid | Engine hybrid |
|---|---:|---:|---:|---:|---:|
| S01 Regular activity | 0.0650 | 0.0584 | 0.0519 | 0.1004 | 0.0755 |
| S02 Irregular event timing | — | 0.0621 | 0.0570 | 0.0750 | 0.0780 |
| S03 Same-time ordering | 0.0718 | 0.0613 | 0.0631 | 0.0760 | 0.0721 |
| S04 Mixed regular/irregular | — | 0.0809 | 0.0727 | 0.1350 | 0.1266 |
| S05 Cancellation/rescheduling | — | 0.0560 | — | 0.0658 | 0.0747 |
| S06 Long inactive interval | — | 0.0452 | 0.0421 | 0.0552 | 0.0565 |
| S07 Multiple activity rates | — | 0.1285 | 0.1092 | — | — |
| S08 Process suspension/event waiting | — | — | 0.0533 | — | — |
| S09 Positive-time/zero-time events | — | — | — | — | 0.1378 |
| S10 Equal-key tie-breaking | 0.0739 | 0.0622 | 0.0588 | 0.1226 | 0.0722 |
| S14 Continuous horizon | 0.1089 | 0.1260 | 0.0926 | 0.1585 | 0.1763 |
| S14 Split horizon | 0.1115 | 0.1286 | 0.0936 | 0.1631 | 0.1798 |

`—` means not applicable under the current prototype's native capability profile; it is not a failed measurement.

## 3. Trace and semantic checks

- S01, S02, S03, S04, S05, S06 and S10 produced matching common trace digests across the schedulers applicable to each scenario.
- S07 produced scheduler-specific traces, as intended, because native same-time ordering differs between the event-queue and generator-process approaches. Both were checked against their own expected traces.
- S08 and S09 are capability-specific scenarios and passed their expected-trace checks.
- S14 continuous and split-horizon runs produced matching traces within each scheduler. Engine-hybrid emits a different trace digest and six records rather than seven because its interval-advancement observations are segmented differently; its adapter explicitly states that interval callback segmentation is not compared. Do not treat this as a cross-scheduler semantic equivalence result.
- Final clock values are not always identical even where activation traces match. For example, fixed-step completes an interval and reports its boundary time (S01: 3; S03: 1), while event schedulers stop at the event horizon (S01: 2; S03: 0). These are documented time-horizon conventions, not interchangeable measurements.

## 4. Preliminary observations (not a ranking)

1. The medians for these tiny workloads mostly fall between approximately 0.04 and 0.18 ms. At this scale, setup, Python dispatch, trace recording and host scheduling noise are a substantial part of the measured cost.
2. No single approach is consistently fastest across the different applicable workload families. That is expected for a heterogeneous set of scheduler semantics and is not evidence for selecting a winner.
3. The long-inactive-interval case (S06) has low measured times for all four event-capable approaches, but this is only two events separated by a long model-time gap. It does not establish scaling performance at realistic event counts or densities.
4. The Mesa and engine-hybrid adapters have additional hybrid orchestration work in several scenarios. These measurements do not isolate that overhead from scenario setup or trace recording.
5. Median Python-traced peaks in the run ranged from approximately 1.24 KiB to 5.20 KiB. These tiny figures exclude much of interpreter baseline memory and are not process-memory comparisons.

## 5. Measurement anomalies and threats to validity

- Fixed-step S01 had a median of 0.0650 ms but a maximum of 2.932 ms (about 45 times its median); its standard deviation was 0.739 ms. This strongly suggests a host/runtime outlier. The median is shown, but the mean is not representative.
- Fixed-step S14 split-horizon had a median of 0.1115 ms and a maximum of 0.684 ms (about 6.1 times its median). This is another outlier.
- The current runner executes scheduler cases in a fixed order and reports summary statistics rather than retaining each individual timed sample in the JSON. The next measurement revision should preserve per-trial samples and interleave or randomise scheduler order with a recorded deterministic order seed.
- The runner uses one GitHub-hosted machine class and does not pin CPU frequency, isolate the process, or report process RSS. Cross-runner comparisons should not be inferred.
- Workloads are compact and mostly have only 2–8 trace records. They are contract-sized workloads, not representative production simulations.

## 6. Conclusions and next work

This first pass demonstrates that the common harness can run, verify and time all currently applicable scenario/scheduler pairs, and retain a machine-readable report. It does **not** establish a scheduler winner, a robust performance ranking, or scientific validity.

The next benchmark increment should:

1. retain raw per-trial samples and deterministic case-order metadata;
2. use interleaved or seeded-randomised scheduler execution to reduce order bias;
3. add parameterised workload sizes for process counts, event counts, recurring activity, event density, cancellation/rescheduling rates and long inactive intervals;
4. record process RSS or another clearly defined process-memory measure alongside Python-traced allocations;
5. repeat on more than one runner/environment and examine run-to-run variability;
6. only then assess scaling curves and workload-specific trade-offs.

All five schedulers remain supported alternatives. No aggregate score, weighting, ranking, default change or scheduler-selection decision is made by this report. Live scheduler switching and state export/import remain unimplemented.


## 7. Measurement-runner revision — 25 December 2026

The original results above remain the historical baseline run and its measurements. The runner has since been revised to address the sampling limitations identified in Section 5:

- Every timed wall-clock sample is now retained in `trial_wall_ns` (nanoseconds).
- Applicable schedulers are interleaved within each scenario's repeat rounds; each round uses a seeded shuffle.
- The report records the order seed and the exact `trial_order_by_repeat` sequence.
- A test verifies raw sample retention and reproducibility of the order sequence for a fixed seed.

Validation: GitHub Actions run [51763899107](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/51763899107) completed successfully. Ruff lint, benchmark correctness/repeatability tests, the full repeated benchmark, compilation and artifact upload all passed. The report artifact is `scheduler-comparison-0ac3239f5383bb20421c965d29ad1d89bff01741` (artifact ID `17839762823`; SHA-256 `4d521e6d2ba7791bde6f0a983aa47115c185fc90a0541202955a36217f9164a6`).

This revision improves trial-level auditability and reduces systematic fixed-order bias. It does not remove host noise, establish production-scale performance, or provide process RSS. The earlier median table is not silently replaced by this new run; new figures must be extracted and analysed as a distinct measurement set. Workload scaling, process-memory measurement and multi-environment repetition remain outstanding.
