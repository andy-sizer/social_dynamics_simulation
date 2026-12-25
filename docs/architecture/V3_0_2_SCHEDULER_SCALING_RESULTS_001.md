# V3.0.2 Scheduler Workload Scaling Results 001

**Status:** First validated Linux CI scaling run completed; cross-environment replication and process-RSS measurement remain outstanding.  
**Protocol:** `V3_0_2_SCHEDULER_SCALING_PROTOCOL_001.md`  
**Baseline:** V3.0.2; all five scheduler prototypes remain supported alternatives.

## Validated run

- Workflow run: `51783038218` — **success** (lint, benchmark contract tests, comparative and scaling benchmark execution, compile and artifact upload).
- Tested commit: `ebf066a6ef59e04695df39aaf1408f773012ab77`.
- Artifact: `scheduler-comparison-ebf066a6ef59e04695df39aaf1408f773012ab77`, ID `17847506932`.
- Artifact SHA-256: `933c8630c5952deaa7a35295e355f3bc9c6c00d094a68a48c0c4f386f8fe0d43`.
- Environment: CPython 3.13.18, Linux x86_64, Ubuntu 26.04 hosted runner, glibc 2.43.
- Eight workloads × five schedulers × seven timed repeats, plus one warmup per combination.
- The artifact was downloaded and inspected. It contains exactly eight workload records and exactly five unique scheduler summary records per workload. Each scheduler summary has seven raw wall-time samples. All callback totals match the workload contract.

The successful run followed two useful corrections: the report now stores one summary per scheduler and keeps the seven shuffled execution orders in a separate field; its contract test asserts the unique five-scheduler summary shape. A preceding run failed because the old test still expected a flattened order. That failed run's measurements were not accepted.

## Median results

Wall-time medians in milliseconds. These are workload-specific measurements of the complete adapter path, not isolated scheduler-core timings.

| Workload | Fixed step | MASON event | SimPy process | Mesa hybrid | Engine hybrid |
|---|---:|---:|---:|---:|---:|
| W01 small | 0.139 | 0.221 | 0.236 | 0.295 | 0.246 |
| W02 process scale | 0.257 | 1.045 | 0.703 | 1.350 | 0.366 |
| W03 large process | 0.947 | 5.673 | 4.220 | 7.587 | 1.160 |
| W04 horizon scale | 2.290 | 12.144 | 9.681 | 15.530 | 2.985 |
| W05 event dense | 4.600 | 16.476 | 20.455 | 18.966 | 11.961 |
| W06 event clustered | 2.531 | 13.985 | 17.754 | 16.408 | 9.809 |
| W07 cancellation/rescheduling | 2.649 | 11.043 | 10.549 | 12.793 | 6.055 |
| W08 sparse long horizon | 10.462 | 68.680 | 51.032 | 94.250 | 10.788 |

## Median peak Python-traced allocations

Peak `tracemalloc` values in KiB. These are Python-traced allocations within the timed scope; they are not total process RSS and do not cover every native allocation.

| Workload | Fixed step | MASON event | SimPy process | Mesa hybrid | Engine hybrid |
|---|---:|---:|---:|---:|---:|
| W01 small | 5.4 | 4.3 | 8.6 | 7.2 | 6.8 |
| W02 process scale | 12.9 | 11.3 | 15.6 | 15.6 | 15.2 |
| W03 large process | 47.4 | 56.3 | 64.1 | 60.0 | 55.8 |
| W04 horizon scale | 84.1 | 103.8 | 134.7 | 108.4 | 107.6 |
| W05 event dense | 128.1 | 285.7 | 671.0 | 282.1 | 285.1 |
| W06 event clustered | 118.6 | 276.2 | 661.6 | 272.6 | 271.7 |
| W07 cancellation/rescheduling | 77.1 | 136.7 | 268.1 | 138.1 | 137.2 |
| W08 sparse long horizon | 326.3 | 403.1 | 409.2 | 407.6 | 406.0 |

## Preliminary observations — not scheduler rankings

- Workload scale materially changes absolute cost. W08 performs 10,000 recurring activations per scheduler; its medians are substantially higher than W01's 20 activations.
- In these adapter implementations, the fixed-step path has the lowest median in the first seven workloads; Engine hybrid is close to fixed-step in W08. This is a description of these particular runs and mappings, not a general recommendation or a claim that either is the best scheduler.
- SimPy's generator-process representation has notably higher traced allocation peaks in the dense, clustered and cancellation/rescheduling cases. This is a useful profiling lead, not evidence of total process-memory use.
- Engine hybrid's interval-advance callback work and the other adapters' interval-start activations are count-matched but not timestamp-equivalent.
- The cancellation/rescheduling workload uses native event handles in MASON, Mesa hybrid and Engine hybrid. Fixed-step dispatches mapped callbacks at integer ticks; SimPy constructs retained timeout processes at their final target times. The operation costs are not equivalent.
- The dense and clustered event workloads differ in timestamp distribution, but both use the same callback totals. Their measured differences are workload/implementation observations, not a universal density law.

## Cross-runner replication and process RSS

A second CI study ran the same benchmark commit on two hosted Linux runner images.

- Workflow run: `51784049969` — both matrix jobs passed all lint, tests, benchmark, compile and artifact-upload steps.
- Tested commit: `9a20bad34b8171d5206a87e81ca24b2ad5252922`.
- Ubuntu 24.04 artifact: ID `17847888376`; SHA-256 `52dee74f1d40a544e0532a3196ac4f8ef298d7f96d659499056a1bdebba16ac1`.
- Ubuntu latest artifact: ID `17847164099`; SHA-256 `ebd422b6fc581a3553340984130c2f77a7890db6cadfbf3667953006685e0d60`.
- Both used CPython 3.13.18. Ubuntu 24.04 reported glibc 2.39 / GCC 13.3.0; Ubuntu latest reported glibc 2.43 / GCC 15.2.0.

### Runner timing variation

Across the 40 workload/scheduler median pairs, the Ubuntu 24.04 medians were 1.91× the Ubuntu latest medians (range 1.83×–2.07×) in this run. This is substantial host/runner variation. Do not compare absolute timing values across runner images as though the scheduler code alone caused the difference. Interpret each environment's within-run workload patterns separately; future repeats should quantify the stability of these ratios.

### Isolated process RSS

RSS was collected in three fresh child-process runs for every workload/scheduler pair. The shell launched each interpreter independently; the timing-runner process did not launch its own children, avoiding inheritance of its accumulated `ru_maxrss` high-water mark. Only the selected scheduler adapter was imported before the pre-workload baseline was captured.

Median incremental RSS high-water, aggregated across the five schedulers (KiB):

| Workload | Ubuntu 24.04 median / max | Ubuntu latest median / max |
|---|---:|---:|
| W01 small | 0 / 0 | 0 / 0 |
| W02 process scale | 0 / 0 | 0 / 0 |
| W03 large process | 0 / 0 | 0 / 0 |
| W04 horizon scale | 0 / 128 | 0 / 128 |
| W05 event dense | 256 / 768 | 256 / 768 |
| W06 event clustered | 256 / 768 | 256 / 768 |
| W07 cancellation/rescheduling | 128 / 256 | 128 / 384 |
| W08 sparse long horizon | 384 / 384 | 384 / 512 |

The absolute child-process high-water values were generally around 17–18 MiB. Incremental values are coarse (multiples of roughly 128 KiB on these runners), and small workloads often do not exceed the selected-adapter/interpreter baseline. Treat RSS as a coarse process-level envelope, not a precise per-object allocation measure. The more granular `tracemalloc` results remain useful for Python allocation profiling.

The earlier RSS experiment launched children from the timing process and was rejected because its `ru_maxrss` baseline was inherited from the parent's already-run workloads. Those values are not used here.

## Interpretation constraints

1. These are small synthetic contract workloads, not the full social-dynamics model.
2. Timed scope includes workload construction, scheduler setup, execution and callback counting.
3. Seven repeats on one hosted Linux runner are insufficient for stable cross-platform conclusions. Raw samples and standard deviations remain in the JSON artifact.
4. `tracemalloc` is not process RSS.
5. No aggregate score, global ranking, winner, or default-scheduler change is permitted.
6. The five schedulers remain supported alternatives; benchmarking characterises their trade-offs.

## Remaining work

1. Add a separately defined process-RSS measurement, preferably by running each case in an isolated child process so that process high-water memory is not contaminated by previous cases. Keep RSS measurement outside the primary wall-time measurement.
2. Replicate the scaling run on a second operating-system/runner environment and compare within-run variability before making cross-platform claims.
3. Extend workload coverage if profiling identifies important missing patterns, especially event churn with a genuinely equivalent operation mapping.
4. Update the project decision/register documentation only after the implementation and evidence are stable. Do not modify the master V3-DOC-007 register without a verified current version number.
