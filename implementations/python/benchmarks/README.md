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
