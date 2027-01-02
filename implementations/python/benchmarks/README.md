# Python Benchmarks

Python implementation-specific benchmark harnesses belong here. Shared benchmark definitions live in the top-level benchmarks directory.

## Run-owned RNG microbenchmark

Run from the repository root:

```bash
python implementations/python/benchmarks/benchmark_run_rng.py --draws 20000 --repeats 5 --seed 123456789
```

The harness reports median throughput and repeatability checks for:
- repeated draws from one already-resolved semantic stream;
- named-stream lookup plus a draw;
- creation/use of one stream per entity path;
- snapshot JSON serialization after materialising many streams.

Results include Python/platform metadata and a checksum for each case. This is a descriptive microbenchmark, not a CI timing gate, scientific-model benchmark, or scheduler ranking. Preserve the JSON output with the associated commit and environment when comparing later changes. The default run uses a fixed caller seed; OS entropy is not used.

The pull-request workflow `V3 RNG Descriptive Benchmark` runs the same harness with a fixed seed, 50,000 operations and five repeats. It uploads a 90-day JSON artifact. The workflow is deliberately non-gating: timing is descriptive and must not be used as a scheduler ranking or automatic optimisation trigger.

## Mixed environmental hazard integration and scale benchmark

Run from the repository root:

```bash
python implementations/python/benchmarks/run_environmental_hazard_stress.py
```

The deterministic workload uses the real terrain event backend and all seven
event families. The default matrix varies 16×16 and 32×32 synthetic worlds,
1,000 and 5,000 ticks, and 10 and 25 events per family. The report separates
scheduling/start, simulation advance and complete-history observation time,
and includes ticks/second, Python allocation peak and process RSS high-water
mark. RSS is process-wide rather than isolated per case; see
`docs/architecture/V3_MIXED_HAZARD_INTEGRATION_AND_SCALE_TEST_001.md` for
interpretation and limitations.

A non-gating GitHub Actions workflow runs this matrix and retains its JSON
artifact for 90 days. These are software performance measurements, not
physical hazard validation or a scheduler comparison.

## Isolated mixed-hazard memory and phase profile

Run from the repository root:

```bash
python implementations/python/benchmarks/run_environmental_hazard_isolated_profile.py
```

Each of the eight matrix configurations runs in a fresh child process, with
two repeats by default. This isolates the `ru_maxrss` high-water mark to one
configuration instead of accumulating it across the full matrix. The report
includes the pre-workload and post-workload high-water marks and their
difference, while retaining Python `tracemalloc` peaks. The RSS growth value
is a high-water-mark difference, not a sampled peak-RSS time series.

The phase timings separate event scheduling, backend start, simulation
advance and final complete-history observation. The combined schedule/start
value remains available for comparison with the earlier baseline. The
dedicated non-gating GitHub Actions workflow uploads the JSON report for 90
days. Compare results on equivalent runner classes; do not infer physical
hazard accuracy or change replay/checkpoint fidelity from these measurements.
