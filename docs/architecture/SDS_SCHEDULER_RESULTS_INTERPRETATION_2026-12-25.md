# V3.0.2 Scheduler Benchmark Interpretation Addendum — 2026-12-25

## Scope
This addendum records the interpretation discussed after PR #65's comparative scheduler and workload-scaling benchmark was prepared. It does not change benchmark measurements, scheduler implementations, supported scheduler status, or the default scheduler.

## Validation status
The latest PR checks reported green for benchmark CI on Ubuntu 24.04 and Ubuntu latest, Python CI, and Ruff/repository formatting. The previously identified formatting failure was corrected. W08 was corrected to an event-only workload (zero recurring processes, 1,000-tick horizon, 20 sparse events). The earlier RSS method that inherited the timing process's high-water mark was rejected and replaced with fresh-process measurements. Callback totals in the inspected PR artifacts matched expected counts.

This is not proof that no untested defect exists. Remaining limitations include synthetic workloads, only two hosted Linux runner images, coarse process RSS resolution, and non-equivalent operation mappings for some adapters.

## Interpreting polling and time advancement
A fixed-step scheduler advances through each tick and checks for work at each step. An event-driven scheduler can advance directly to the next scheduled event when no recurring activity requires intermediate ticks. A hybrid scheduler combines regular activity with event scheduling. W08 isolates this difference: it has zero recurring processes and 20 sparse events over a 1,000-tick horizon. The fixed-step adapter uses a per-tick event pump; event-driven adapters can advance between event times.

The Engine hybrid adapter records recurring activity at interval ends; the other adapters record at interval starts. Matching callback counts therefore do not imply identical timestamps or full temporal equivalence.

## Empirical workload-specific observations
- Fixed-step: fastest in W01–W07 in the measured run; weakest in W08 because it scans the full horizon. No native one-off event queue in this prototype; benchmark dispatch uses an event pump.
- MASON event: strong sparse-event performance and native cancellation/rescheduling handles; recurring process/horizon workloads were slower than fixed-step and Engine hybrid in these measurements.
- SimPy process: competitive in small and some process/horizon workloads; supports process waiting/suspension; highest Python-traced peaks in W05/W06 (about 671/662 KiB); current adapter lacks native event-handle cancellation/rescheduling.
- Mesa hybrid: combines recurring activity and events and performs well on W08; highest elapsed times in W01–W07 in this synthetic suite, indicating overhead worth profiling rather than a general inferiority claim.
- Engine hybrid: close to fixed-step in W02–W04 and reasonable in W08; slower than fixed-step in W05–W07; interval-end temporal convention must be considered.

## Decision
Do not create a global scheduler ranking, aggregate score, or winner. Retain all five as supported alternatives and retain the existing fixed-step default pending representative full-model workload evidence. Benchmarking characterises workload-specific performance and trade-offs; it does not select a scheduler.

## Remaining qualifications
The measurements include workload construction, scheduler setup, execution and callback counting. They are not isolated scheduler-core timings or full Social Dynamics Simulation performance. Further independent runner repeats would improve estimates of host variability. No code changes or merges are authorised by this interpretive note.

---

**Migration note (28 December 2026):** Preserved as a dated V3.0.2 scheduler interpretation/verification record. It does not select a winning scheduler or alter the supported scheduler policy. Current protocol and results documents remain the canonical technical specifications; this record preserves the specific interpretation and final stress-test evidence from the Library.


## Historical PR status qualification — 28 December 2026

The PR #65 status statements above describe the state when this record was drafted. PR #65 was subsequently merged into `v3.0.2` at `2026-12-25T15:18:03Z`; the earlier “open/unmerged” wording is historical and superseded. This merge does not select a scheduler, change the default scheduler, or declare the broader integrated-model stress protocol complete. The benchmark interpretation and workload-specific trade-offs remain the relevant evidence; no global scheduler ranking or winner is implied.
