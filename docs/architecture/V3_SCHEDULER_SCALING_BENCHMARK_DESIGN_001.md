# V3 Scheduler Scaling Benchmark Design 001

**Project:** Social Dynamics Simulation  
**Document ID:** V3-SCHEDULER-SCALING-BENCHMARK-DESIGN-001  
**Date:** 27 December 2026  
**Status:** Design assessment; Stage 2 implementation pending  
**Branch:** `v3.0.3-mason-fixed-step-event-contract-assessment`  
**Format:** Markdown (authoritative)

## 1. Purpose and constraints

Define the next benchmark increment after the V3.0.2 stage-one microbenchmark runner. The purpose is to characterise scaling, workload suitability, memory behaviour and trade-offs across the five supported scheduler alternatives:

- fixed-step;
- MASON event;
- SimPy process;
- Mesa hybrid; and
- EngineHybrid.

Benchmarking must not select a single winner, create a global scheduler ranking, change the default scheduler, or remove any supported alternative. The benchmark report must distinguish comparable common workloads from capability-specific workloads and must not force false semantic equivalence.

## 2. Current harness audit

The current runner, `implementations/python/benchmarks/run_scheduler_comparison.py`, already provides:
- correctness preflight using expected traces where defined and deterministic repeated-run digests;
- configurable warmups and repeated measurements;
- seeded per-repeat shuffled/interleaved scheduler order;
- raw wall-time samples and exact order metadata;
- median, mean, standard deviation, minimum and maximum;
- median `tracemalloc` peak allocation; and
- environment, commit, trace digest, mapping note and applicability metadata.

The current scenario runner functions in `scheduler_adapters.py` have no workload-size parameters. The workloads are compact, fixed-size contract fixtures. The memory metric is Python-traced allocation, not process RSS. The benchmark report explicitly states that these are adapter-level microbenchmarks, not integrated full social-model runs.

The common five-scheduler cohort currently consists of S01 regular activity, S03 same-time ordering, S10 equal-key tie-breaking, and S14 split-horizon continuity. Other scenarios are capability-specific and should remain separately labelled as applicable or not applicable.

## 3. Stage 2 workload design

### 3.1 Common comparable cohort

Parameterise the existing all-five-scheduler scenarios first:

| Scenario | Primary scaling axes | Comparability requirement |
|---|---|---|
| S01 regular activity | active process count; number of ticks; total logical activations | Same number of logical activations and same expected trace across all five |
| S03 same-time ordering | events/activations per tick; number of ticks; tie density | Same logical work and explicitly defined tie semantics |
| S10 equal-key tie-breaking | tie-group size; number of tie groups; total callbacks/activations | Same expected deterministic order and same total work |
| S14 split-horizon continuity | total ticks; split count; split placement; active process/event count | Continuous and segmented execution must match within each scheduler; common trace comparison only where semantics align |

Use logarithmically spaced workload sizes after a short pilot confirms that the largest case completes within the CI budget. Candidate pilot levels may be selected from small/medium/large powers of ten; final sizes must be justified by measured runtime and memory rather than chosen to create a scheduler winner.

### 3.2 Capability-specific workload families

Retain separate workloads for capabilities not natively shared by all five schedulers:

- irregular event timing and sparse/long inactive intervals;
- cancellation and rescheduling;
- multiple activity rates;
- process suspension and event waiting; and
- positive-time advancement with zero-time events.

Report each as a workload-family result for the schedulers that can express it. A not-applicable result is not a failure and must not be converted into a zero, penalty, or rank.

### 3.3 Workload equivalence

Each workload configuration must declare:
- a stable workload ID and schema version;
- process/agent count, event/activation count and model horizon as applicable;
- event-density and tie-density parameters where relevant;
- the intended logical operations and expected observable trace;
- scheduler applicability and any native mapping qualification; and
- a deterministic seed for generated work.

For the common cohort, all five adapters must execute the same logical work and pass the same expected-trace contract. Where native semantics prevent exact equivalence, split the comparison into a clearly identified capability-specific family rather than silently changing the workload.

## 4. Measurement method

Retain the existing seeded interleaving, warmups, repeated samples and raw per-trial output. Extend the report with:
- workload configuration and generated-work digest;
- operations/activations/events processed;
- throughput derived from a clearly defined work-unit count;
- scaling ratios and workload-size response curves;
- process peak RSS measured in an isolated child process per benchmark case, with platform/unit normalization documented; and
- the existing Python-traced allocation metric as a separate measure.

Process memory should not be inferred from a single long-lived runner's cumulative high-water mark across different cases. Use process isolation or an equivalently defensible per-case measurement method. Keep wall-time and memory measurement scopes explicit. Do not combine them into an arbitrary composite score.

Repeat the study on more than one runner/environment when practical. Record CPU/architecture, OS, Python implementation/version, dependency lock, commit SHA, warmups, repeats, order seed and exact trial order. Report distributions and outliers, not only medians.

## 5. Correctness and regression gates

Before timing each workload configuration:
1. validate input configuration and reject invalid values;
2. generate deterministic workload data from the declared seed;
3. run the applicable scheduler adapters and verify expected traces;
4. verify deterministic repeatability;
5. for S14, compare continuous and split execution within each scheduler; and
6. record explicit semantic exclusions.

Add property-based tests for workload generation, parameter boundaries, deterministic seed reproduction, trace preservation and split-horizon invariants. Keep performance thresholds out of correctness CI unless a separately justified regression threshold is approved.

## 6. Full-model benchmark boundary

The existing runner measures scheduler adapters and common trace recording, not a complete Social Dynamics Simulation model. A separate full-model workload should be introduced only after the model/provider assembly path is explicit and all required dynamic model producers are bound to the run-history recorder. The current producer-binding audit records that this integration is not yet demonstrated.

Do not treat adapter microbenchmarks as evidence of full-model performance, or infer scientific validity from either benchmark type.

## 7. Recommended implementation sequence

1. Parameterise the four common all-five scenarios while preserving current default fixture outputs.
2. Add configuration validation, stable workload IDs and deterministic generated-work digests.
3. Add scaling tests and expected-trace/property-based checks.
4. Add isolated per-case process-memory measurement.
5. Add capability-specific scaling families without forcing unsupported schedulers into them.
6. Run CI pilot sizes, inspect anomalies, then choose final workload levels.
7. Publish a separate V3.0.3 measurement report with raw artifacts, commit/environment provenance and limitations.

**Current disposition:** the benchmark design is ready for implementation planning. No source code, scheduler default, compatibility status or ranking was changed by this assessment.
