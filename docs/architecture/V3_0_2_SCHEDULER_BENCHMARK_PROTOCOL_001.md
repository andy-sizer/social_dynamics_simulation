# V3.0.2 Comparative Scheduler Benchmark Protocol

**Status:** Stage-one harness and first repeated run completed; scaling study pending  
**Baseline:** `v3.0.2` at merge commit `75c392b73ec71f990aaaac279daf617fe7e6ee9b`  
**Work branch:** `v3.0.2-scheduler-comparative-benchmarks`

## Purpose and interpretation

This work measures the five supported scheduler implementations under the existing common scenario adapters. It is an engineering comparison of execution strategies, not a scientific validation of the social-dynamics model. It must not select a single winning scheduler. The default scheduler remains configurable, all five remain selectable at run creation, and live scheduler switching remains a separate unimplemented architectural requirement.

## Stage 1: common-scenario microbenchmarks

The runner is `implementations/python/benchmarks/run_scheduler_comparison.py`. It exercises the existing scenario adapters without rewriting their native implementations:

| Scenario | Workload | Applicable schedulers |
|---|---|---|
| S01 | Regular activity | All five |
| S02 | Irregular event timing | MASON, SimPy, Mesa, engine hybrid |
| S03 | Same-time ordering | All five |
| S04 | Mixed regular and irregular activity | MASON, SimPy, Mesa, engine hybrid |
| S05 | Cancellation and rescheduling | MASON, Mesa, engine hybrid |
| S06 | Long inactive interval | MASON, SimPy, Mesa, engine hybrid |
| S07 | Multiple activity rates | MASON, SimPy |
| S08 | Process suspension and event waiting | SimPy |
| S09 | Positive-time advancement and zero-time events | Engine hybrid |
| S10 | Equal-key tie-breaking | All five |
| S14 | Split-horizon continuity | All five; continuous and split runs |

Capability-based exclusions are reported as not applicable, not as failed or slow results. Native mapping notes are retained with each measurement. Scenarios with different native semantics are not silently forced into a false equivalence.

Before timing, the runner checks expected traces where an expected trace is defined and checks deterministic repeated-run trace digests. S14 also compares continuous and split-horizon traces. The timed scope is the complete adapter invocation: scheduler setup, execution, callbacks/processes and common trace recording. It is therefore a harness-level end-to-end microbenchmark, not an isolated scheduler-core benchmark.

Each case receives configurable warmups and repeated measurements. For each scenario and repeat round, the applicable schedulers are interleaved in a seeded shuffled order. The report records the order seed, exact scheduler order per repeat, and every raw wall-time sample in nanoseconds, as well as median, mean, standard deviation, minimum and maximum wall time; median Python-traced peak allocation; final model time; trace length and digest; mapping notes; Python/runtime/platform details; and commit SHA. The order can be reproduced with `--order-seed`; the default seed is `20261225`. `tracemalloc` is not total process RSS and may omit native allocations.

Default execution:

```bash
PYTHONPATH=implementations/python/src python implementations/python/benchmarks/run_scheduler_comparison.py --repeats 15 --warmups 3 --output scheduler-comparison.json
```

## Stage 2: scale and workload-density studies

Stage 1 uses the fixed-size workloads already implemented in the common harness. Its measurement loop now retains raw samples and interleaves scheduler runs in a reproducible seeded order; this reduces systematic ordering bias but does not eliminate host noise or make sub-millisecond workloads production-representative. It does not yet establish population/event-count scaling. The next benchmark increment should add parameterised workload generators and measure at multiple sizes, including:

- regular activation counts and process counts;
- irregular event counts and event-density distributions;
- mixed recurring/irregular workloads;
- cancellation/rescheduling rates;
- long sparse intervals;
- multiple temporal rates;
- memory growth as queued and active work increases.

The parameterised workloads must preserve equivalent work and intended semantics across applicable schedulers. Where a scheduler cannot natively express a workload, the exclusion or any explicit alternative mapping must be reported, not concealed.

## Stage 3: interpretation

Correctness and semantic comparability precede performance interpretation. Reports must distinguish raw measurements, observed behaviour, interpretation and recommendations. Record anomalies, run-to-run variation, environment details and limitations. Do not introduce an aggregate score, arbitrary weights, pass thresholds or scheduler ranking without a separate evidence-based discussion. Benchmarking characterises suitability and trade-offs; it does not remove any supported scheduler.

## Current limitations

- Stage 1 times complete scenario adapters, including common trace recording and setup overhead.
- Current scenarios are compact contract workloads; they are not yet parameterised for population or event-count scaling.
- Python `tracemalloc` is not process RSS or total native-memory use.
- Stage-one repeated results are recorded separately in `V3_0_2_SCHEDULER_BENCHMARK_RESULTS_001.md`; retain the exact workflow artifact, commit and environment with each result.
- The harness measures scheduler-engine prototypes, not integrated full social-model runs.
- Live switching, state transfer, asynchronous execution and full AnyLogic compatibility are not implemented by this work.

## Change log

| Date | Update |
|---|---|
| 25 Dec 2026 | Opened the comparative benchmark implementation branch from the merged V3.0.2 baseline; added stage-one runner, correctness/reproducibility tests and repeated CI benchmark artifact. |\n| 25 Dec 2026 | Completed the first 15-repeat stage-one run (44 applicable measurements); recorded medians, semantic qualifications, timing outliers and threats to validity in the companion results report. |\n| 25 Dec 2026 | Added raw per-trial wall-time samples, per-scenario interleaved seeded scheduler ordering, recorded order seed/order arrays, and a reproducibility test. CI validation is pending; workload scaling and process-memory measurement remain outstanding. |
