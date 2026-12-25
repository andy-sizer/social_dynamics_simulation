# V3.0.2 Parameterised Scheduler Workload Scaling Protocol 001

**Status:** Implemented and validated on Ubuntu 24.04 and Ubuntu 26.04 hosted runner images, including isolated RSS sampling.  
**Baseline:** V3.0.2 comparative scheduler adapters.  
**Purpose:** Characterise workload-dependent performance and memory behaviour across all five supported scheduler prototypes. This protocol does not select a winning scheduler or change the default.

## Workload dimensions

The scaling runner defines eight deterministic workloads:

| Workload | Processes | Horizon | One-off events | Distribution / operation |
|---|---:|---:|---:|---|
| W01 small | 1 | 20 | 10 | Uniform |
| W02 process scale | 10 | 20 | 10 | Uniform |
| W03 large process | 50 | 20 | 10 | Uniform |
| W04 horizon scale | 10 | 200 | 100 | Uniform |
| W05 event dense | 10 | 100 | 1,000 | Uniform |
| W06 event clustered | 10 | 100 | 1,000 | Clustered |
| W07 cancellation/rescheduling | 10 | 100 | 500 | 25% cancelled; 25% of remaining events rescheduled |
| W08 sparse long horizon | 0 | 1,000 | 20 | Sparse, event-only |

Event timestamps are deterministic and integer-valued so that the engine-hybrid integration grid is not accidentally fragmented by fractional event times. Event densities may create same-time events. The workload definitions are identical for every scheduler.

## Correctness contract

Every warmup and timed execution checks:
- recurring activation count = process count × horizon;
- event callback count = event count less cancelled events;
- callback totals are retained with every scheduler measurement;
- any count mismatch fails the run.

The fixed-step prototype has no native one-off event queue; when recurring processes exist, the scaling adapter dispatches retained one-off callbacks from the first registered process at their integer tick. For the event-only W08 workload, it uses a dedicated per-tick event-pump process that performs no model activation, exposing the fixed-step scan cost during otherwise inactive intervals. SimPy's current process prototype has no native event-handle cancellation/rescheduling API; the adapter filters cancelled events and creates the rescheduled timeout at its final target. MASON, Mesa hybrid and Engine hybrid use their native event handle APIs. These mappings are disclosed and must not be mistaken for equivalent operation costs.

## Timing and memory

- Wall time: `time.perf_counter_ns`.
- Python allocations: `tracemalloc` peak Python-traced allocations. This is not total process RSS and does not include all native allocations.
- Process memory: isolated child-process `resource.getrusage(RUSAGE_SELF).ru_maxrss` high-water samples. Each scheduler/workload sample runs in a fresh process; the report records pre-workload and post-workload high-water values and their non-negative difference. Linux KiB and macOS byte units are converted to bytes. RSS includes interpreter/import baseline and must not be added to `tracemalloc`.
- Timed scope includes workload construction, scheduler setup, execution and callback counting.
- One warmup and seven timed repeats by default. Process RSS is sampled separately in three fresh child processes per scheduler/workload by default; these subprocess runs are outside the primary wall-time measurement.
- Timed runs are interleaved by repeat round using a seeded scheduler-order shuffle; raw nanosecond samples and exact per-round order are retained.
- The runner environment, Python version, platform and processor are recorded.

## Semantic qualifications

The callback-count contract is deliberately narrower than trace equivalence. Fixed-step and most process adapters observe recurring work at interval starts; Engine hybrid invokes time-advance processes over positive intervals and records recurring work at interval ends. This is an explicit temporal mapping difference. Event timestamps are kept on integer boundaries to avoid event-induced interval splitting in the Engine hybrid adapter. Results therefore describe the specified workload mappings, not universal semantic equivalence.

The fixed-step event dispatch and SimPy cancellation/rescheduling mapping do not measure native event-queue operations. W08 has zero recurring activations and tests sparse events over a long horizon; fixed-step must still inspect every tick, while event-driven adapters can advance between event times. Workload W07 is useful for observing the complete adapter path but cannot be interpreted as a like-for-like native cancellation benchmark across all five prototypes.

## Interpretation rules

1. Report each workload separately; do not collapse results into one score.
2. Compare callback counts before interpreting elapsed time.
3. Treat tiny workloads as setup-dominated.
4. Inspect raw samples, dispersion and run order, not only medians.
5. Treat `tracemalloc` as Python allocation evidence, not process memory.
6. Do not rank schedulers globally, select a winner, or change the default based on this study.
7. Repeat on additional environments before making broad performance claims.

## Next work

- Repeat on additional runner instances to quantify host-to-host variation within each Ubuntu image.
- Consider a separate macOS or Windows port only if cross-platform scheduler support becomes a project requirement; the current validated matrix isolates two Linux runner images.
- Extend workload coverage only when a concrete missing pattern or profiling question is identified.
- Analyse workload-specific trade-offs and update the results report.
