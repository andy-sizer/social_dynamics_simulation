# V3.0.2 Scheduler Workload Scaling Results 001

**Status:** Parameterised scaling and isolated RSS collection validated on two hosted Ubuntu runner images. Additional independent runner repeats are still desirable.  
**Protocol:** `V3_0_2_SCHEDULER_SCALING_PROTOCOL_001.md`  
**Baseline:** V3.0.2; all five scheduler prototypes remain supported alternatives.

## Latest validated run

- Workflow run: `51784381410` — both matrix jobs passed lint, contract tests, comparative/scaling execution, isolated RSS collection, compile and artifact upload.
- Tested implementation commit: `9a836b71dfbf0a2cd79bcde7d85c77cfe186ffc5`.
- Ubuntu 24.04 artifact: ID `17847689930`; SHA-256 `28d25f9e4901702af2add578742bfc6ec3b90cef504cbe9a9695c7e6834a2c15`.
- Ubuntu latest artifact: ID `17848181475`; SHA-256 `6ae261e7a80ad2773a2870f84a95e4a02fff88a0fcb2eddfb530e64749010353`.
- Both used CPython 3.13.18. Ubuntu 24.04 reported glibc 2.39 / GCC 13.3.0; Ubuntu latest reported glibc 2.43 / GCC 15.2.0.
- Eight workloads × five schedulers × seven timed repeats, plus one warmup per combination. RSS has three fresh-process samples per workload/scheduler combination.
- Both artifacts were downloaded and inspected. Each has eight workload records and five unique scheduler summaries per workload, seven raw wall-time samples per summary, three RSS samples per summary, and the expected callback counts.

The W08 definition was corrected before this latest accepted run: it is now an event-only workload with zero recurring processes, a 1,000-tick horizon and 20 sparse events. The fixed-step adapter uses a dedicated per-tick event-pump process that performs no model activation; the other adapters have only one-off events and can advance between them. Earlier W08 values with ten recurring processes are superseded and must not be used.

## Median wall time

Milliseconds, from the Ubuntu latest runner in the latest validated run. Timed scope includes workload construction, scheduler setup, execution and callback counting.

| Workload | Fixed step | MASON event | SimPy process | Mesa hybrid | Engine hybrid |
|---|---:|---:|---:|---:|---:|
| W01 small | 0.128 | 0.203 | 0.202 | 0.268 | 0.224 |
| W02 process scale | 0.225 | 0.953 | 0.620 | 1.160 | 0.336 |
| W03 large process | 0.862 | 5.184 | 3.727 | 6.672 | 1.053 |
| W04 horizon scale | 2.084 | 11.077 | 8.501 | 13.623 | 2.717 |
| W05 event dense | 4.299 | 15.055 | 18.333 | 16.901 | 10.941 |
| W06 event clustered | 2.329 | 12.668 | 15.663 | 14.511 | 8.969 |
| W07 cancellation/rescheduling | 2.442 | 9.957 | 9.201 | 11.342 | 5.540 |
| W08 sparse event-only long horizon | 3.113 | 0.233 | 0.281 | 0.281 | 0.324 |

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

For the latest corrected workload set, Ubuntu 24.04 median times were 0.90× Ubuntu latest across the 40 workload/scheduler pairs (range 0.86×–0.93×). A preceding matrix run, before the W08 correction, showed the opposite direction at approximately 1.91×. The reversal between consecutive runs demonstrates substantial hosted-runner/host variability. These ratios are not evidence of a stable Ubuntu-version performance effect. Use each runner's within-run workload patterns, and obtain more independent repeats before making cross-environment timing claims.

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
