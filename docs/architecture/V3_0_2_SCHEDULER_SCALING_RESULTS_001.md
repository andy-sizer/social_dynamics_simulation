# V3.0.2 Scheduler Workload Scaling Results 001

**Status:** Parameterised scaling and isolated RSS collection validated on two hosted Ubuntu runner images. Additional independent runner repeats are still desirable.  
**Protocol:** `V3_0_2_SCHEDULER_SCALING_PROTOCOL_001.md`  
**Baseline:** V3.0.2; all five scheduler prototypes remain supported alternatives.

## Latest validated run

- Workflow run: `51784484218` — both matrix jobs passed lint, contract tests, comparative/scaling execution, isolated RSS collection, compile and artifact upload.
- Tested implementation commit: `95286bc19d7a9c493e118352de896aeb0a1693b3`.
- Ubuntu 24.04 artifact: ID `17847617775`; SHA-256 `3b6b906b6e377b1c95ad59b4cf67149d37566e6eca531cb1d2d0cf3f51283009`.
- Ubuntu latest artifact: ID `17847363458`; SHA-256 `363e9b8708c92413c7c9961f70e0ed4c531e29005c7637b391f9f8419986861b`.
- Both used CPython 3.13.18. Ubuntu 24.04 reported glibc 2.39 / GCC 13.3.0; Ubuntu latest reported glibc 2.43 / GCC 15.2.0.
- Eight workloads × five schedulers × seven timed repeats, plus one warmup per combination. RSS has three fresh-process samples per workload/scheduler combination.
- Both artifacts were downloaded and inspected. Each has eight workload records and five unique scheduler summaries per workload, seven raw wall-time samples per summary, three RSS samples per summary, and the expected callback counts.

The W08 definition was corrected before this latest accepted run: it is now an event-only workload with zero recurring processes, a 1,000-tick horizon and 20 sparse events. The fixed-step adapter uses a dedicated per-tick event-pump process that performs no model activation; the other adapters have only one-off events and can advance between them. Earlier W08 values with ten recurring processes are superseded and must not be used.

## Median wall time

Milliseconds, from the Ubuntu latest runner in the latest validated run. Timed scope includes workload construction, scheduler setup, execution and callback counting.

| Workload | Fixed step | MASON event | SimPy process | Mesa hybrid | Engine hybrid |
|---|---:|---:|---:|---:|---:|
| W01 small | 0.139 | 0.221 | 0.215 | 0.287 | 0.237 |
| W02 process scale | 0.240 | 0.989 | 0.647 | 1.247 | 0.343 |
| W03 large process | 1.014 | 5.879 | 4.066 | 7.479 | 1.284 |
| W04 horizon scale | 2.184 | 11.680 | 9.027 | 14.554 | 2.878 |
| W05 event dense | 4.565 | 15.871 | 19.576 | 17.977 | 11.626 |
| W06 event clustered | 2.443 | 13.299 | 16.653 | 15.446 | 9.615 |
| W07 cancellation/rescheduling | 2.566 | 10.497 | 9.876 | 12.076 | 5.865 |
| W08 sparse event-only long horizon | 3.264 | 0.244 | 0.297 | 0.285 | 0.347 |

## Median peak Python-traced allocations

KiB, from the same Ubuntu latest run. These are Python-traced allocations within the timed scope; they are not total process RSS and do not cover every native allocation.

| Workload | Fixed step | MASON event | SimPy process | Mesa hybrid | Engine hybrid |
|---|---:|---:|---:|---:|---:|
| W01 small | 5.4 | 4.3 | 8.3 | 7.2 | 6.7 |
| W02 process scale | 12.9 | 11.3 | 15.6 | 15.6 | 15.2 |
| W03 large process | 47.4 | 56.3 | 64.2 | 60.0 | 55.8 |
| W04 horizon scale | 84.1 | 103.8 | 134.7 | 108.4 | 107.6 |
| W05 event dense | 128.1 | 285.7 | 671.0 | 282.1 | 285.1 |
| W06 event clustered | 118.6 | 276.2 | 661.6 | 272.6 | 271.7 |
| W07 cancellation/rescheduling | 77.1 | 136.7 | 268.1 | 138.1 | 137.2 |
| W08 sparse event-only long horizon | 9.0 | 6.7 | 14.1 | 9.8 | 9.5 |

## Isolated process RSS

RSS uses `resource.getrusage(RUSAGE_SELF).ru_maxrss` in three fresh Python processes per scheduler/workload. A Bash parent launches each interpreter independently, avoiding inheritance of the timing-runner's accumulated high-water mark. Only the selected scheduler adapter is imported before the pre-workload baseline is captured. Linux KiB are converted to bytes.

Median incremental RSS high-water, aggregated across the five schedulers (KiB):

| Workload | Ubuntu 24.04 median / max | Ubuntu latest median / max |
|---|---:|---:|
| W01 small | 0 / 0 | 0 / 0 |
| W02 process scale | 0 / 0 | 0 / 0 |
| W03 large process | 0 / 0 | 0 / 0 |
| W04 horizon scale | 128 / 128 | 0 / 128 |
| W05 event dense | 256 / 768 | 256 / 768 |
| W06 event clustered | 256 / 768 | 256 / 768 |
| W07 cancellation/rescheduling | 128 / 256 | 128 / 256 |
| W08 sparse event-only long horizon | 0 / 0 | 0 / 0 |

Absolute process high-water values are generally around 17–18 MiB. Incremental RSS is coarse (roughly 128 KiB steps on these runners), and small workloads may not exceed the interpreter/selected-adapter baseline. Treat it as a process-level envelope, not a precise allocation measure. The more granular `tracemalloc` data remains useful for Python allocation profiling.

An earlier RSS attempt launched children from the timing process and inherited the parent's accumulated `ru_maxrss`; those figures were rejected and are not used here.

## Cross-runner timing variability

For the latest corrected workload set, Ubuntu 24.04 median times were 0.84× Ubuntu latest across the 40 workload/scheduler pairs (range 0.73×–0.89×) in the latest run. A preceding matrix run on different hosted instances showed the opposite direction at approximately 1.91×. The reversal between consecutive runs demonstrates substantial hosted-runner/host variability. These ratios are not evidence of a stable Ubuntu-version performance effect. Use each runner's within-run workload patterns, and obtain more independent repeats before making cross-environment timing claims.

## Preliminary workload observations — not scheduler rankings

- W01–W07 show how adapter cost changes as recurring process counts, horizons, event volumes and event distributions increase.
- W05/W06 show notably higher Python-traced allocations for the SimPy generator-process adapter in these synthetic event-heavy workloads; this is a profiling lead, not a total-memory conclusion.
- W08 now isolates long inactive intervals. The fixed-step adapter still scans the full horizon, while event-driven adapters advance between the 20 sparse events. This is a specific workload trade-off, not a general scheduler recommendation.
- The cancellation/rescheduling workload uses native event handles in MASON, Mesa hybrid and Engine hybrid. Fixed-step dispatches mapped callbacks at integer ticks; SimPy constructs retained timeout processes at their final target times. Operation costs are not equivalent.
- Engine hybrid recurring activity is observed at interval ends; the other adapters use interval-start mappings. Callback totals match, but timestamps are not identical.

## Interpretation constraints

1. These are small synthetic contract workloads, not the full social-dynamics model.
2. Timing includes workload construction, scheduler setup, execution and callback counting.
3. Seven repeats on hosted runners are insufficient for stable cross-platform conclusions. Raw samples and standard deviations remain in the JSON artifacts.
4. `tracemalloc` and isolated process RSS measure different things and must not be added together.
5. Do not collapse results into an aggregate score or global ranking.
6. Do not select a winning scheduler or change the default. All five remain supported alternatives.

## Remaining work

1. Obtain additional independent runner repeats if stronger estimates of host variability are needed.
2. Extend workload coverage only when a concrete missing pattern or profiling question is identified.
3. Consider a separate macOS or Windows port only if cross-platform scheduler support becomes a project requirement; the current validated matrix compares two Linux runner images.
4. Complete the project documentation/register update only after final review. Do not modify the master V3-DOC-007 register without a verified current version number.
