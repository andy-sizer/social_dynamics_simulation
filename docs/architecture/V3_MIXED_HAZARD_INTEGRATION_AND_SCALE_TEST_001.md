# V3 Mixed-Hazard Integration and Scale Test — Implementation Record 001

**Document ID:** V3-ENV-MIXED-SCALE-001  
**Version:** 0.2  
**Date:** 2 January 2027  
**Status:** Implemented in PR #141; Python CI and Ruff pass on the current PR head; scale benchmark artifact pending inspection  
**Integration target:** `v3.0.8`  
**Working branch:** `v3.0.8-mixed-hazard-integration-scale`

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

Run from the repository root:

```bash
python implementations/python/benchmarks/run_environmental_hazard_stress.py
```

Default matrix:
- square worlds: 16×16 and 32×32 cells;
- exclusive horizons: 1,000 and 5,000 ticks;
- 10 and 25 events per family (70 and 175 planned events);
- one repeat per case.

The benchmark exercises the real event backend, schedules the full plan, advances the run to its exclusive horizon, and retrieves complete runtime history. It reports:
- total wall-clock time;
- scheduling/start time;
- simulation advance time;
- complete-history observation time;
- ticks per second;
- Python `tracemalloc` peak bytes;
- process `ru_maxrss` high-water mark;
- planned event count and final history record count;
- Python/platform metadata and commit SHA.

The `ru_maxrss` field is a process-wide high-water mark, not an isolated per-case RSS measurement. Compare per-case `tracemalloc` peaks for Python allocation trends; use a separate-process profiling run when precise per-case RSS is needed. The benchmark deliberately records the time to retrieve complete history because repeated full-history materialisation may become a UI/replay bottleneck even when simulation advancement itself is fast.

The dedicated GitHub Actions workflow runs the default matrix and uploads a JSON artifact. Timing is descriptive and non-gating: no fixed wall-clock threshold is imposed across heterogeneous runners. Results must be compared on the same runner class and software environment.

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
- `ru_maxrss` is process-wide. A follow-up should isolate each case in a subprocess if the initial results show memory pressure or ambiguous RSS growth.
- The benchmark currently measures the complete-history observation path once at the end of each run. The normal event runner captures frames at event boundaries; a separate dense-boundary replay benchmark may be needed if that path becomes the dominant cost.
- No empirical performance figures are recorded in this document until the benchmark workflow completes on the implementation commit.

The immediate follow-up is to inspect actual test/benchmark results, correct integration defects found, and publish measured bottlenecks and limits. Only then decide whether targeted optimisations, improved UI affordances, history paging changes or additional process contracts are justified.

## 8. Related records

- [Seven Environmental Hazard Event Families and Unified UI](V3_SEVEN_ENVIRONMENTAL_HAZARD_EVENT_FAMILIES_AND_UI_IMPLEMENTATION_001.md)
- [Environmental Event Handler and Runner Implementation](V3_ENVIRONMENTAL_EVENT_RUNNER_IMPLEMENTATION_001.md)
- [Environmental Hazards and Extreme Events Review](../scientific/V3_ENVIRONMENTAL_HAZARDS_AND_EXTREME_EVENTS_REVIEW_001.md)
- [Issue #131 — Remaining storm event, forcing and validation work](https://github.com/andy-sizer/social_dynamics_simulation/issues/131)
