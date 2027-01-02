# V3 Mixed-Hazard Integration and Scale Test — Implementation Record 001

**Document ID:** V3-ENV-MIXED-SCALE-001  
**Version:** 0.4  
**Date:** 2 January 2027  
**Status:** PR #141 and the isolated-process profiling increment merged; both original and isolated benchmark artifacts inspected and recorded.  
**Integration target:** `v3.0.8`

## 1. Purpose

Move the environmental event work from adding individual event families to proving that the integrated runtime and UI can author, execute, inspect and replay a complex mixed-hazard scenario, and measuring how runtime and memory respond as workload size grows.

The seven families are:
1. Typhoons / tropical cyclones (existing storm lifecycle handler).
2. River flooding.
3. Tsunamis.
4. Storm surge / coastal inundation.
5. Volcanic eruptions.
6. Earthquakes.
7. Wildfires.

This increment is an integration, usability and software-performance exercise. It is not a new physical hazard model or empirical validation programme.

## 2. Representation boundary

The cyclone uses the existing prescribed storm lifecycle and rainfall implementation. The other six families are typed, spatially explicit prescribed/observed event records. They preserve event identity, phase, supplied values, footprint and metadata in runtime history.

A mixed run demonstrates that these event contracts can coexist and be observed together. It does **not** demonstrate validated cyclone/coastal coupling, tsunami propagation, river hydraulics, volcanic transport, seismic wave propagation, wildfire spread or ecological consequences. Shared affected cells are deliberate integration stress, not evidence of physical interaction.

Scientific accuracy, calibration and independent physical validation remain deferred.

## 3. Deterministic stress scenario

The reusable builder is `social_dynamics_simulation.experiments.mixed_hazard_stress_scenario.build_mixed_hazard_plan`.

It produces a deterministic schedule with:
- all seven event families represented;
- a cyclone start, repeated intensity updates and end;
- repeated events for each of the other six families;
- events from all seven families at the initial tick;
- subsequent events distributed across the run horizon;
- deliberately overlapping spatial footprints;
- repeated volcanic product and wildfire lifecycle phases;
- explicit source IDs, units, earthquake intensity scale and affected cells.

The builder returns events in non-decreasing tick order, with stable same-tick insertion order. Its parameters control exclusive horizon, events per family and target grid dimensions. It rejects invalid scale inputs and respects the current backend horizon ceiling of 10,000 ticks.

The scenario is synthetic and intentionally adversarial. It is a software integration fixture, not an environmental reconstruction.

## 4. Integration coverage

The integration test executes the complete seven-family plan through:
- the generic `EnvironmentalEventRunner`;
- the `TerrainEnvironmentEventBackend`;
- a caller-supplied world grid;
- the existing immutable observation/history and replay-frame path.

It checks that every planned event ID appears in runtime history, all six prescribed hazard handlers and the cyclone handler are represented, and the final exclusive boundary is observed.

A second test submits the same complete plan through `RuntimeControlService`, then starts and advances the live runtime. This exercises the actual live command facade rather than only the backend.

The live scenario authoring page also includes a one-click **Load seven-family stress plan** preset. It loads 21 events (three per family) at ticks 0, 250 and 499 into the existing structured timeline and map-footprint preview. The user can inspect, edit, duplicate or remove the generated events before creating the run. The preset follows the same payload and event-order contract as the Python scenario builder configured for a 500-tick horizon and three events per family. Existing live UI tests continue to assert that all six hazard-family structured field groups and cyclone controls are present.

The first integration case is intentionally modest (40 ticks, four events per family) so it remains suitable for the normal test suite. It proves compatibility and ordering, not large-scale performance.

## 5. Performance and memory benchmark

Run the original descriptive baseline from the repository root:

```bash
python implementations/python/benchmarks/run_environmental_hazard_stress.py
```

Default matrix:
- square worlds: 16×16 and 32×32 cells;
- exclusive horizons: 1,000 and 5,000 ticks;
- 10 and 25 events per family (70 and 175 planned events);
- one repeat per case.

The original benchmark exercises the real event backend, schedules the full plan, advances the run to its exclusive horizon, and retrieves complete runtime history. It reports total wall-clock time, combined scheduling/start time, simulation advance time, complete-history observation time, ticks per second, Python `tracemalloc` peak bytes, process `ru_maxrss` high-water mark, planned event count, final history record count and environment metadata.

### 5.1 Recorded baseline

The dedicated GitHub Actions run completed successfully on commit `0f09536991e9080fe49ad162946b1a9a03010de3` using Python 3.13.18 on Linux x86-64. The run was a single repeat per case; figures below are observations, not statistical estimates.

| Grid | Horizon | Events/family | Planned events | Wall time (s) | Advance (s) | Schedule/start (s) | Ticks/s | Tracemalloc peak (MiB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 16×16 | 1,000 | 10 | 70 | 14.41 | 7.18 | 7.23 | 69.38 | 17.67 |
| 16×16 | 1,000 | 25 | 175 | 14.49 | 7.36 | 7.13 | 68.99 | 17.79 |
| 16×16 | 5,000 | 10 | 70 | 79.48 | 44.00 | 35.45 | 62.91 | 87.64 |
| 16×16 | 5,000 | 25 | 175 | 80.74 | 45.32 | 35.38 | 61.93 | 87.73 |
| 32×32 | 1,000 | 10 | 70 | 53.31 | 25.99 | 27.31 | 18.76 | 66.02 |
| 32×32 | 1,000 | 25 | 175 | 53.50 | 26.03 | 27.46 | 18.69 | 66.11 |
| 32×32 | 5,000 | 10 | 70 | 275.82 | 139.06 | 136.69 | 18.13 | 329.11 |
| 32×32 | 5,000 | 25 | 175 | 276.39 | 139.77 | 136.56 | 18.09 | 329.23 |

The complete-history observation call took approximately 0.004–0.066 seconds across the matrix. Final history record counts were 1,070/1,175 at 1,000 ticks and 5,070/5,175 at 5,000 ticks for 70/175 planned events respectively.

### 5.2 Interpretation

- **Duration dominates event-count variation in this matrix.** Increasing from 10 to 25 events per family adds 105 planned events but changes total wall time by only about 0.1–1.3 seconds in the corresponding cases. The current cost is therefore not primarily the dispatch of these additional hazard records.
- **Grid area is a major cost driver.** Moving from 16×16 to 32×32 cells (four times as many cells) increases wall time by approximately 3.7 times at 1,000 ticks and 3.5 times at 5,000 ticks. This is consistent with substantial per-tick spatial-process work.
- **Longer runs increase allocation substantially.** At 32×32, the measured Python allocation peak rises from about 66 MiB at 1,000 ticks to about 329 MiB at 5,000 ticks. At 16×16 it rises from about 18 MiB to about 88 MiB.
- **History materialisation is not the dominant measured phase here.** The single final complete-history observation call is small compared with schedule/start and advance. This does not measure repeated UI refreshes or event-boundary replay-frame capture.
- **The schedule/start phase is unexpectedly large.** It takes about half the measured total in the larger cases. This phase includes backend start and its initial process work; it must not be interpreted as pure event-plan scheduling cost.

### 5.3 RSS limitation and follow-up

The original benchmark process ran all eight cases sequentially. Its `ru_maxrss` high-water mark rose to approximately 1.58 GB by the final 32×32, 5,000-tick case. Because this is a process-wide high-water mark, it cannot be attributed to that case alone or compared as an isolated per-case RSS value. The per-case `tracemalloc` peaks are the more useful allocation series in this report, but they do not include every native allocation.

### 5.4 Isolated-process profile

The follow-up harness is:

```bash
python implementations/python/benchmarks/run_environmental_hazard_isolated_profile.py
```

It runs every matrix configuration in a fresh child process, with two repeats per case by default. Each child measures its own `ru_maxrss` before and after the workload. The report retains both high-water marks and their difference, alongside the Python allocation peak. This is an isolated per-configuration process high-water mark, not a sampled RSS time series; the absolute figure includes interpreter and import baseline, while the difference can understate transient allocations if the process high-water mark was already established during startup.

The phase timings separate event scheduling from backend start, while retaining the combined schedule/start value for comparison with the earlier baseline. Simulation advance and final complete-history observation remain separate. This should help identify whether the prior schedule/start cost is primarily event registration or initial backend/process execution.

The dedicated GitHub Actions run completed successfully on 2 January 2027 (run [53313884138](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53313884138), commit `236c55f5d0bac19bcea4d20bf8ba6ef3cfea9213`). Its JSON artifact (ID `18473686413`, SHA-256 `7b53a3cdb8fa4cd29591501e395feb7aa47ede5e743ea21c12b1498654aa918a`) was downloaded and inspected. The run used Python 3.13.18 on Linux x86-64, two repeats per case, and a fresh child process for each of the eight configurations.

#### 5.4.1 Isolated profile results

| Grid | Horizon | Events/family | Wall time (s) | Backend start (s) | Advance (s) | Schedule (s) | RSS high-water growth (MiB) | Tracemalloc peak (MiB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 16×16 | 1,000 | 10 | 14.34 | 7.09 | 7.25 | 0.005 | 95.42 | 17.65 |
| 16×16 | 1,000 | 25 | 14.45 | 7.11 | 7.32 | 0.014 | 95.79 | 17.74 |
| 16×16 | 5,000 | 10 | 79.04 | 35.18 | 43.81 | 0.005 | 441.09 | 87.61 |
| 16×16 | 5,000 | 25 | 79.74 | 35.20 | 44.48 | 0.014 | 441.26 | 87.70 |
| 32×32 | 1,000 | 10 | 52.99 | 27.22 | 25.76 | 0.006 | 378.85 | 66.00 |
| 32×32 | 1,000 | 25 | 52.96 | 27.21 | 25.73 | 0.014 | 379.13 | 66.09 |
| 32×32 | 5,000 | 10 | 273.53 | 136.42 | 137.04 | 0.006 | 1,479.16 | 329.12 |
| 32×32 | 5,000 | 25 | 273.67 | 136.23 | 137.37 | 0.014 | 1,479.50 | 329.21 |

RSS growth is the difference between the process high-water mark before and after the workload, converted from bytes to MiB. It is not a sampled time series. The high-water mark after the largest case was approximately 1.58 GB. Final history record counts were 1,070/1,175 at 1,000 ticks and 5,070/5,175 at 5,000 ticks for 70/175 planned events.

#### 5.4.2 Interpretation

- **Event registration is negligible in this matrix.** Scheduling takes about 5–14 milliseconds. Backend start, not event-plan scheduling, accounts for the large schedule/start phase in the earlier combined measurement.
- **Grid area and horizon dominate runtime and memory.** Doubling each grid dimension (four times the cells) increases wall time by roughly 3.7 times at 1,000 ticks and 3.5 times at 5,000 ticks. Increasing the horizon from 1,000 to 5,000 ticks increases runtime and memory substantially.
- **Event density remains a minor factor.** Increasing from 10 to 25 events per family adds 105 planned records but has little effect on wall time, RSS growth or Python allocation peaks in these cases.
- **RSS growth substantially exceeds Python-traced allocation.** This gap is especially large for 32×32 and 5,000 ticks. It indicates that `tracemalloc` alone is not an adequate memory measure for this workload, but does not by itself identify which native, allocator-retained or other process memory accounts for the difference.
- **Advance and backend start are both material.** At the largest configuration they each take about 136–137 seconds. This shifts the next profiling target from event scheduling to backend initialisation and per-tick spatial/runtime work.

The two-repeat measurements are descriptive, not statistical estimates. They do not establish performance on other runner classes, imported terrain, hydrological processes or population/social simulation. The benchmark's representation boundary in Section 2 remains in force: only the cyclone uses its existing storm lifecycle; the other six families are prescribed/observed event records.

### 5.5 Optimisation guardrails

The earlier baseline is sufficient to identify a material scaling concern, but not to diagnose its source. The next engineering step after inspecting the isolated profile is to:
1. repeat representative cases on equivalent runner classes if variability remains material;
2. profile retained per-tick state/history growth and distinguish required replay state from duplicate or reconstructible data;
3. preserve deterministic outputs, checkpoint/restore behaviour and full pre/post scheduler-switch history while evaluating any memory optimisation.

Do not reduce history fidelity, remove replay frames, or change checkpoint semantics solely to improve this benchmark. Any such trade-off needs an explicit contract and review.

## 6. Interpretation and failure classification

Record findings in four categories:
- **Works:** deterministic, supported behaviour with complete history and replay.
- **Awkward:** possible but requires excessive manual editing, JSON workarounds, repeated refreshes or confusing navigation.
- **Limited:** works only below a measured workload or with a stated configuration restriction.
- **Unsupported:** cannot be represented or executed under the current handler/process contract.

For each failure, identify whether it originates in event-plan validation, handler validation, same-tick dispatch, process execution, checkpoint/restore, history pagination, replay rendering, UI authoring or resource exhaustion. Do not mask an unsupported physical coupling by treating co-scheduled event records as coupled processes.

## 7. Current limitations and next evidence

- The benchmark uses a flat synthetic elevation grid. It varies grid dimensions, duration and event density, but does not yet benchmark complex imported terrain, hydrological process configurations or population/social simulation.
- The six non-cyclone hazard families are event-record handlers. Their dispatch cost and history growth are measured; their physical propagation costs do not exist in this representation.
- The isolated profile measures per-configuration process high-water marks, not a full RSS time series or native allocation attribution.
- The benchmark measures the complete-history observation path once at the end of each run. Repeated UI refreshes and dense event-boundary replay capture remain unmeasured.
- No physical hazard accuracy, calibration or empirical validation is implied by this software benchmark.

Storm scientific accuracy and independent hazard validation remain a separate deferred research track.

## 8. Related records

- [Seven Environmental Hazard Event Families and Unified UI](V3_SEVEN_ENVIRONMENTAL_HAZARD_EVENT_FAMILIES_AND_UI_IMPLEMENTATION_001.md)
- [Environmental Event Handler and Runner Implementation](V3_ENVIRONMENTAL_EVENT_RUNNER_IMPLEMENTATION_001.md)
- [Environmental Hazards and Extreme Events Review](../scientific/V3_ENVIRONMENTAL_HAZARDS_AND_EXTREME_EVENTS_REVIEW_001.md)
- [Issue #131 — Remaining storm event, forcing and validation work](https://github.com/andy-sizer/social_dynamics_simulation/issues/131)
