# V3.0.2 Scheduler Workload Scaling Results 001

**Status:** No validated measurements published yet.  
**Protocol:** `V3_0_2_SCHEDULER_SCALING_PROTOCOL_001.md`  
**Baseline:** V3.0.2; all five scheduler prototypes remain supported alternatives.

## Current state

The scaling runner defines eight parameterised workloads covering:
- recurring process counts of 1, 10 and 50;
- horizons of 20, 100, 200 and 1,000 ticks;
- one-off event volumes from 10 to 1,000;
- uniform, clustered and sparse event distributions;
- cancellation and rescheduling rates.

Every warmup and timed run checks the expected recurring activation and event callback totals. The report format retains raw nanosecond samples, repeat order, medians, means, standard deviations and Python-traced allocation peaks.

## Validation

The initial CI attempt, run `51770181199`, failed at Ruff lint before the test and benchmark steps. The findings were corrected in later commits. A successful CI run against the corrected current branch head has not yet been verified; therefore no timing or memory results are accepted or published in this report.

## Interpretation constraints

- The fixed-step adapter maps one-off events to callbacks dispatched at integer ticks; it has no native event queue.
- SimPy's prototype lacks native event-handle cancellation/rescheduling; the adapter constructs only retained timeout processes at their final target times.
- MASON, Mesa hybrid and Engine hybrid use their native cancellation/rescheduling handles.
- Engine hybrid recurring work is observed at interval ends, unlike interval-start mappings in the other adapters.
- The cancellation/rescheduling workload therefore does not represent equivalent native operation costs across all five prototypes.
- `tracemalloc` does not measure total process RSS or every native allocation.
- No aggregate score, ranking, global winner or default-scheduler change is permitted.

## Next steps

1. Obtain a successful CI run for the corrected runner and contract tests.
2. Inspect the generated JSON artifact and check every workload/scheduler callback count.
3. Add process RSS measurement if a reproducible approach is available.
4. Repeat on a second runner/environment.
5. Analyse workload-specific trade-offs and report variability and limitations.
